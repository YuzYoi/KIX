#import "Renderer.hpp"
#include "Pack.hpp"
#if !KIX_FIRST_PERSON_ONLY
#include "Player/Avatar.hpp"
#include "Player/Facing.hpp"
#include "World/Follow.hpp"
#endif
#include "Spatial.hpp"
#include "Atlas.hpp"
#include "AirTransforms.hpp"
#include <future>
#include <atomic>
#include <array>
#include <bit>
#include <mutex>
#include <algorithm>
#include <stdexcept>
#include <cmath>
#include <mach/mach.h>
#include <map>

namespace {
using V=simd_float3;
using V4=simd_float4;
struct Frame {
    V4 eye,right,up,forward,floor,flags,jitter,deck,runwayA,runwayB,site;
};
// Local reflection volumes in the same Y-up frame as the mesh. The last
// component gives the repeat distance along a long concourse, if applicable.
struct Room { V4 eye,low,high; };
const Room rooms[]={
    {{0,-10.05,127.5,0},{-7.5,-11.7,96,0},{7.5,-6.48,159,0}}, // station
    {{6.18,-10.05,67.365,15.6},{4.65,-11.7,27,0},{10.95,-7.88,95.6,0}},
    {{7.2,-9,13,28.8},{-27,-18.6,-4,0},{38,7.7,27,0}}, // lower Canyon
    {{-7.2,1.65,18,28.8},{-33,-18.6,-6,0},{23,7.7,27,0}},
    {{7.2,1.65,-26,14.4},{-20,0,-49,0},{34,14,3,0}}, // hall
    {{7.2,-9.55,-94,28.8},{-21,-11.7,-113,0},{35,-7,-79,0}},
    {{4.8,-10,-103,43.2},{-30,-11.7,-113,0},{38,-2,-96,0}},
    {{-718,-10,-102,43.2},{-758,-11.7,-113,0},{-680,-3,-81,0}},
    {{-158.4,-3.15,-90.35,14.4},{-181,-4.8,-99,0},{-138,.25,-80,0}},
    {{6.25,-3.15,-61,0},{-7.2,-4.8,-66,0},{21.6,-1.15,-59,0}},
    // Apron reflections exclude the aircraft itself. Project the sample
    // onto the terminal facade or concrete using the actual pixel height.
    {{7.2,-13.2,-137,43.2},{-18,-18.75,-210,0},{33,6,-111.4,0}},
    {{-727.2,-13.2,-136,43.2},{-754,-18.75,-210,0},{-701,2,-111.4,0}}
};
V4 row(V v,float w){return simd_make_float4(v,w);}
struct Surface {
    uint32_t first,count,farFirst=0,farCount=0,base=0;
    MTLIndexType indexType=MTLIndexTypeUInt32;
    size_t offset(size_t index) const {return index*(indexType==MTLIndexTypeUInt16?2:4);}
    float chord=0;
    int train=-1,door=0,lift=-1;
    V center,extent;
    int traffic=-1;
    uint32_t sweepStart=0,sweepCount=0;
    bool glass,exterior=false,overlook=false,aircraft=false,steps=false;
    bool landInterior=false, airInterior=false, hallCeiling=false, apron=false;
    struct Placement {V4 offset;int32_t chart;};
    std::vector<Placement> instances;

    // Test contiguous pieces of long, dense, rigid surfaces only. Keep source
    // triangle order and parent LOD. Shared placements reuse these local boxes.
    struct Piece {V center,extent;uint32_t start,count;};
    std::vector<Piece> pieces;
    static constexpr uint32_t block=224*3; // index count, always whole triangles
    void split(const uint32_t* indices,const uint8_t* vertices){
        if(glass||steps||train>=0||lift>=0||traffic>=0||farCount||aircraft||
           count<2500*3||simd_reduce_max(extent)<16)return;
        pieces.reserve(1+(count-1)/block);
        for(uint32_t start=0;start<count;){
            uint32_t n=std::min(block,count-start);
            V low=simd_make_float3(INFINITY,INFINITY,INFINITY),high=-low;
            for(uint32_t j=0;j<n;j++){
                V p{};
                memcpy(&p,vertices+size_t(indices[start+j])*24,12);
                low=simd_min(low,p);
                high=simd_max(high,p);
            }
            pieces.push_back({(low+high)*.5f,(high-low)*.5f,start,n});
            start+=n;
        }
    }
};

// 1..24 are aircraft body / wheel groups. Remaining slots describe trains,
// doors, elevator cars and moving treads. A static pixel costs one zero byte.
// Each row maps a camera-relative current point back into the previous
// view. Evaluating world transforms per vertex would duplicate this for
// the whole static terminal, and cause drift across the large apron.
struct MotionTable {
    static constexpr unsigned slots=60;
    static_assert(192+slots<=256,"R8 motion coverage overflow");
    struct Affine { V4 x,y,z; };
    std::array<Affine,slots> old{};
    std::array<V,slots> lastShift{};
    kix::AirTransforms previous{};
    static unsigned id(const Surface& g){
        if(g.train>=0)return (g.train<2?25:54)+3*(g.train%2)+(g.door+1);
        if(g.lift>=0)return 31+3*g.lift+(g.door+1);
        return 0;
    }
    static V shift(const World& w,unsigned index,const std::array<double,4>& floors){
        if(index<31 || index>=54){
            int k=int(index)-(index<31?25:54);
            int track=(index<31?0:2)+k/3;
            double origin=w.rail.stops[0]*(track%2?1.:-1.);
            return V{float(w.trainX[track]-origin+(k%3-1)*w.doors[track]*1.10),0,0};
        }
        int lift=(index-31)/3,door=int((index-31)%3)-1;
        bool opening=!lift||std::abs(w.liftZ-floors[lift-1])<.01;
        return V{opening?float(door*w.liftDoors*.63):0.f,lift?0.f:float(w.liftZ),0};
    }
    void update(const kix::AirTransforms& current,const Frame& cam,const Frame& prior,
                const World& world,const std::array<double,4>& floors){
        const V translation=cam.eye.xyz-prior.eye.xyz;
        auto linear=[&](unsigned i,V delta){
            const V t=translation+delta;
            old[i]={{1,0,0,t.x},{0,1,0,t.y},{0,0,1,t.z}};
        };
        for(size_t i=0;i<kix::Traffic::slots;i++){
            old[1+i]={};
            if(!(current.visible&previous.visible&(1u<<i)))continue;
            const auto& a=current.pose[i];
            const auto& b=previous.pose[i];
            if(simd_distance(a.origin.xyz,b.origin.xyz)>14.f)continue; // cue discontinuity
            const V origin=a.origin.xyz-cam.eye.xyz;
            const V offset=b.origin.xyz-prior.eye.xyz;
            auto axis=[&](unsigned k){
                V r=a.port.xyz*b.port[k]+a.up.xyz*b.up[k]+a.nose.xyz*b.nose[k];
                return row(r,offset[k]-simd_dot(r,origin));
            };
            old[1+i]={axis(0),axis(1),axis(2)};
        }
        for(unsigned i=25;i<slots;++i){
            if(i>=46&&i<54)continue;
            const V now=shift(world,i,floors);
            const V delta=lastShift[i]-now;
            if(simd_length_squared(delta)>1.f)old[i]={};
            else linear(i,delta);
            lastShift[i]=now;
        }
        for(unsigned i=46;i<54;++i){
            float step=(i&1?-.49f:.49f)*std::clamp(cam.eye.w-prior.eye.w,0.f,.10f);
            float undo=i&2?-step:step; // 46: +Y, 48: -Y, 50: +X, 52: -X
            linear(i,V{i>=50?undo:0.f,-step*.57735f,i<50?-undo:0.f});
        }
        previous=current;
    }
};
static_assert(sizeof(MotionTable::old)<4096);

NSString* resource(NSString* name){
    NSString* path=[NSBundle.mainBundle.resourcePath stringByAppendingPathComponent:name];
    if(![NSFileManager.defaultManager fileExistsAtPath:path])
        throw std::runtime_error(std::string("Missing resource: ")+name.UTF8String);
    return path;
}
void check(bool ok, NSError* err,const char* message){
    if(!ok) throw std::runtime_error(err?err.localizedDescription.UTF8String:message);
}
uint32_t meshCount(NSNumber* value){
    check([value isKindOfClass:NSNumber.class] && value.doubleValue==value.unsignedIntValue,
          nil,"Invalid mesh index field");
    return value.unsignedIntValue;
}
V vec(NSArray* a,NSUInteger count=3){
    check([a isKindOfClass:NSArray.class] && a.count==count,nil,"Invalid mesh vector length");
    for(NSUInteger i=0;i<count;++i)
        check([a[i] isKindOfClass:NSNumber.class] && std::isfinite([a[i] floatValue]),nil,"Invalid mesh coordinate");
    return V{[a[0] floatValue],[a[1] floatValue],[a[2] floatValue]};
}
// XZ centre and half extent in the plane (x-.51*y,z-.32*y).
// A zero extent selects T1's permanent near and wide cascades.
constexpr V4 islands={685,490,2320,1460};
V4 siteFor(float x,float y,float z){
    if(y>40.f)return islands;
    if(z<=145.f)return {};
    if(x>=416.f && x<=896.f && z>=816.f && z<=1104.f)return {664,964,240,160};
    if(x>=-56.f && x<=124.f && z<=284.f)return {36,223,140,102.5f};
    return islands;
}
#if !KIX_FIRST_PERSON_ONLY
using CameraView=kix::Follow::View;
#else
struct CameraView {
    World::Eye eye;
    double yaw,pitch;
    static constexpr float lens=1;
    static constexpr bool settling=false;
};
#endif
Frame frame(const World& w,float width,float height,bool mirror,int quality,
            const CameraView* camera=nullptr) {
    auto& p=w.pose;
    const double yaw=camera?camera->yaw:p.yaw,pitch=camera?camera->pitch:p.pitch;
    float s=sin(yaw),c=cos(yaw),a=sin(pitch),b=cos(pitch);
    float z=p.z;
    float aspect=width/height, t=.67f;
    if(aspect<1.3f)t=std::min(.92f,t*1.3f/aspect);
    t/=float(w.zoom);
    if(camera)t/=camera->lens;
    const auto eye=camera?camera->eye:w.eye();
    auto strip=[](World::Runway r){return V4{r.x,-r.y,r.length*.5f,0};};
    return {{float(eye.x),float(mirror?2.*p.z-eye.z:eye.z),-float(eye.y),float(fmod(w.clock,3600.))},
            {c,0,s,t*aspect},{-s*a,b,c*a,t},{s*b,a,-c*b,.055f},
            {z,mirror?1.f:0.f,1/width,1/height},{0,!mirror&&quality>0?1.f:0.f,quality>0?1.f:0.f,0},{},
            {float(w.tower.x),float(w.tower.z),-float(w.tower.y),0},strip(w.runways[0]),strip(w.runways[1]),
            siteFor(float(eye.x),float(eye.z),-float(eye.y))};
}
struct Visibility {
    V eye,front;
    V planes[5];
    Visibility(Frame cam){
        eye=cam.eye.xyz;
        front=cam.forward.xyz;
        planes[0]=front;
        planes[1]=front*cam.right.w+cam.right.xyz;
        planes[2]=front*cam.right.w-cam.right.xyz;
        planes[3]=front*cam.up.w+cam.up.xyz;
        planes[4]=front*cam.up.w-cam.up.xyz;
    }
    bool sees(V center,V extent,float far) const {
        V d=center-eye;
        V nearest=simd_max(simd_abs(d)-extent,0.f);
        if(simd_length_squared(nearest)>far*far)return false;
        for(auto n:planes)if(simd_dot(d,n)+simd_dot(extent,simd_abs(n))<-.1f)return false;
        return true;
    }
};

// An occluder is a pair of triangles that fully closes a rectangle in
// the exported scene. Only select ranges actually drawn by this pass.
struct Rectangle {
    V center,extent;
    float range;
    int axis;
    size_t group;
};
struct Occlusion {
    struct Wedge {
        int a,u,v;
        float sign,dist,weight;
        simd_float2 lo,hi;
    };
    std::array<Wedge,40> active;
    unsigned count=0;
    V eye;
    template<class Visible>
    void select(const std::vector<Rectangle>& panels,const Visibility& vis,Visible&& visible,float floor,bool reflected){
        eye=vis.eye;
        float threshold=0;
        for(auto& r:panels){
            if(reflected && r.center.y-r.extent.y<floor+.02f)continue;
            V to=r.center-eye;
            int a=r.axis, u=(a+1)%3,v=(a+2)%3;
            float d=std::abs(to[a]);
            if(d<.16f || d>90.f)continue;
            V nearest=simd_max(simd_abs(to)-r.extent,0.f);
            float n2=simd_length_squared(nearest);
            float range=reflected?std::min(72.f,r.range):r.range;
            if(n2>std::min(8100.f,range*range))continue;
            float weight=r.extent[u]*r.extent[v]*d/(std::max(d,.6f)*(.08f+n2));
            if(weight<=threshold || !visible(r.group) || !vis.sees(r.center,r.extent,range))continue;
            simd_float2 h={r.extent[u]-.003f,r.extent[v]-.003f},p={to[u],to[v]};
            Wedge candidate={a,u,v,std::copysign(1.f,to[a]),d,weight,(p-h)/d,(p+h)/d};
            // Suppress the reverse side of the same concrete slab.
            bool duplicate=false;
            for(unsigned i=0;i<count;i++){
                auto& f=active[i];
                if(f.a==a && f.sign==candidate.sign &&
                   simd_distance_squared(f.lo,candidate.lo)+simd_distance_squared(f.hi,candidate.hi)<.0016f){
                    duplicate=true;break;
                }
            }
            if(duplicate)continue;
            auto n=std::min(count,unsigned(active.size()-1));
            while(n && active[n-1].weight<weight){active[n]=active[n-1];--n;}
            active[n]=candidate;
            count=std::min(unsigned(active.size()),count+1);
            if(count==active.size())threshold=active.back().weight;
        }
    }
    bool hides(V center,V halfWidth) const {
        if(!count)return false;
        V t=center-eye;
        V e=halfWidth+.035f;
        for(unsigned i=0;i<count;i++){
            auto& f=active[i];
            float d=f.sign*t[f.a],r=e[f.a];
            if(d-r<=f.dist+.01f)continue;
            // Minimum distance to each side plane over the entire box.
            // Every corner needs to be strictly behind all five planes.
            simd_float2 p={t[f.u],t[f.v]}, h={e[f.u],e[f.v]};
            auto low=(p-f.lo*d)-(h+simd_abs(f.lo)*r);
            auto high=(f.hi*d-p)-(h+simd_abs(f.hi)*r);
            if(simd_all(simd_min(low,high)>0.f))return true;
        }
        return false;
    }
};


id<MTLTexture> target(id<MTLDevice> d,int width,int height,bool depth=false,bool pyramid=false){
    auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:depth?MTLPixelFormatDepth32Float:MTLPixelFormatRG11B10Float width:width height:height mipmapped:NO];
    if(pyramid)desc.mipmapLevelCount=std::min(4,int(std::log2(std::max(width,height)))+1);
    desc.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
    desc.storageMode=MTLStorageModePrivate;
    auto tex=[d newTextureWithDescriptor:desc];
    check(tex!=nil,nil,"Metal render target allocation failed");
    return tex;
}
struct Metrics{
    std::mutex lock;
    std::vector<double> times, gpu, cpu, acquisition;
    struct Step {
        double began=0, drawable=0, gpuStart=0, gpuEnd=0, displayed=0;
        bool callback=false;
    };
    std::vector<Step> steps;
    size_t record(double begin,double wait){
        if(!trace)return 0;
        std::lock_guard guard(lock);
        steps.push_back({begin-wait,begin});
        acquisition.push_back(wait*1000);
        return steps.size()-1;
    }
    std::map<std::string,std::vector<double>> zones;
    double lastGPU=0,rate=0;
    bool trace=false;
    bool immediate=false;
    uint64_t memory=0;
    double started=0;
    void done(double begin,double end,const std::string& zone,size_t serial){
        std::lock_guard guard(lock);
        double t=(end-begin)*1000;
        if(trace){steps[serial].gpuStart=begin;steps[serial].gpuEnd=end;}
        if(t>0){
            lastGPU=lastGPU==0?t:lastGPU*.94+t*.06;
            if(trace){gpu.push_back(t);zones[zone].push_back(t);}
        }
    }
    void presented(double t,size_t serial){
        std::lock_guard guard(lock);
        if(trace){
            steps[serial].displayed=t;
            steps[serial].callback=true;
        }
        if(t<=0)return;
        times.push_back(t);
        if(times.size()>=31){
            auto delta=t-times[times.size()-31];
            if(delta>0)rate=30/delta;
            if(!trace&&times.size()>120)times.erase(times.begin(),times.begin()+90);
        }
    }
    void summary(){
        std::lock_guard guard(lock);
        std::sort(times.begin(),times.end());
        auto print=[](const char* name,std::vector<double> seq){
            if(seq.empty())return;
            std::sort(seq.begin(),seq.end());
            printf("%s n=%zu p50=%.3f p95=%.3f p99=%.3f max=%.3f ms\n",name,seq.size(),seq[seq.size()/2],
                   seq[seq.size()*95/100],seq[seq.size()*99/100],seq.back());
        };
        if(times.size()>1){
            std::vector<double> t;
            int misses=0;
            for(size_t i=1;i<times.size();i++){
                double gap=1000*(times[i]-times[i-1]);
                if(gap>33.5)misses++;
                t.push_back(gap);
            }
            if(started>0)printf("Main to first presentation %.3f s\n",times.front()-started);
            printf("Presented mean %.3f fps, %d intervals >33.5ms\n",t.size()/(times.back()-times.front()),misses);
            print("Present",t);
        }
        if(!steps.empty() && [NSProcessInfo.processInfo.arguments containsObject:@"--playtest"]){
            // Keep both missing callbacks and discarded drawables visible.
            // Never reconstruct a presentation from GPU completion time.
            int discarded=0,missing=0,reported=0;
            std::vector<double> pipeline,queueDelay,compose;
            size_t first=steps.size(),prev=0;
            double last=0;
            for(size_t i=0;i<steps.size();i++){
                const Step& f=steps[i];
                if(!f.callback){missing++;continue;}
                if(f.displayed<=0){discarded++;continue;}
                if(first==steps.size())first=i;
                // CACurrentMediaTime and the drawable callback both use host
                // time. This includes waiting for the drawable, not hardware
                // input sampling, display scan-out or the LCD response.
                pipeline.push_back((f.displayed-f.began)*1000.);
                if(f.gpuEnd>=f.gpuStart && f.gpuStart>0){
                    queueDelay.push_back((f.gpuStart-f.drawable)*1000.);
                    compose.push_back((f.displayed-f.gpuEnd)*1000.);
                }
                if(last>0 && f.displayed-last>.024 &&
                   (reported++<20 || f.displayed-last>.0335)){
                    // The compositor can discard a sequence of completed
                    // frames. Diagnose adjacent submissions inside the span
                    // without subtracting any time from the measured stall.
                    double dispatch=0,wait=0,gpuWork=0,finish=0;
                    size_t discardedInSpan=0,completed=0;
                    for(size_t j=prev+1;j<=i;j++){
                        const auto &a=steps[j-1], &b=steps[j];
                        dispatch=std::max(dispatch,b.began-a.began);
                        wait=std::max(wait,b.drawable-b.began);
                        if(b.callback && b.displayed<=0)discardedInSpan++;
                        if(b.gpuStart>0 && b.gpuEnd>=b.gpuStart){
                            completed++;
                            gpuWork=std::max(gpuWork,b.gpuEnd-b.gpuStart);
                            if(a.gpuEnd>0)finish=std::max(finish,b.gpuEnd-a.gpuEnd);
                        }
                    }
                    printf("Long interval %.3f ms at %.3fs: frames %zu..%zu, discarded %zu, GPU timestamps %zu/%zu, max CPU dispatch gap %.3f, drawable %.3f, GPU work %.3f, GPU finish gap %.3f, compose %.3f ms\n",
                           (f.displayed-last)*1e3,f.displayed-started,prev,i,discardedInSpan,completed,i-prev,
                           dispatch*1e3,wait*1e3,gpuWork*1e3,finish*1e3,(f.displayed-f.gpuEnd)*1e3);
                }
                last=f.displayed;prev=i;
            }
            printf("Drawable events: submitted %zu, discarded %d, no callback %d, intervals >24ms %d\n",
                   steps.size(),discarded,missing,reported);
            // Account for discarded drawables outside the measured sequence.
            // Keep launch latency and the compositor drain separate from the
            // interval covered by successive requests for drawable frames.
            if(first<steps.size()){
                printf("Presentation bounds: leading %zu, trailing %zu, head %.3f ms, tail %.3f ms, span %.3f ms\n",
                       first,steps.size()-1-prev,(steps[first].began-steps.front().began)*1e3,
                       (steps.back().began-steps[prev].began)*1e3,(steps.back().began-steps.front().began)*1e3);
            }
            print("Drawable acquisition",acquisition);
            print("Update to GPU start",queueDelay);
            print("GPU end to presentation",compose);
            print("Frame request to presentation",pipeline);
        }
        for(const auto& loc:zones)print(("Zone GPU "+loc.first).c_str(),loc.second);
        print("CPU update + submission",cpu);
        print("GPU",gpu);
        task_vm_info_data_t info{};
        mach_msg_type_number_t count=TASK_VM_INFO_COUNT;
        if (task_info(mach_task_self(),TASK_VM_INFO,(task_info_t)&info,&count)==KERN_SUCCESS)
            printf("Metal peak %.1f MiB; physical footprint peak %.1f MiB (now %.1f MiB)\n",
                   memory/1048576.,info.ledger_phys_footprint_peak/1048576.,info.phys_footprint/1048576.);
        fflush(stdout);
    }
};
}

NSDictionary* loadScene(){
    NSError *error=nil;
    NSData* data=[NSData dataWithContentsOfFile:resource(@"KIX.json")];
    check(data!=nil,nil,"Missing KIX.json");
    NSDictionary* dict=[NSJSONSerialization JSONObjectWithData:data options:0 error:&error];
    check([dict isKindOfClass:NSDictionary.class] && [dict[@"version"] isKindOfClass:NSNumber.class] &&
          [dict[@"version"] intValue]==1 && [dict[@"surfaces"] isKindOfClass:NSArray.class] &&
          [dict[@"steps"] isKindOfClass:NSDictionary.class],error,"Unknown KIX asset format");
    return dict;
}
struct Renderer::State {
    id<MTLDevice> device;
    id<MTLCommandQueue> queue;
    id<MTLBuffer> vertices,indices,edges,uvTable,exposure;
    id<MTLComputePipelineState> photometer;
    struct ArtArea {V center,extent;};
    std::array<std::vector<ArtArea>,16> artwork;
    kix::Atlas atlas;
#if !KIX_FIRST_PERSON_ONLY
    kix::Avatar avatar;
    kix::Facing facing;
    kix::Follow boom;
    bool previousThird=false, previousShow=false;
#endif
    CameraView camera{};
    id<MTLRenderPipelineState> replayImage;
    uint16_t lastBanks=0,failedBanks=0,requested=0,displayed=0;
    id<MTLTexture> finishMap,skyMap,irradiance,moment,ground,materials,canopy,glow,smoothGlow,shadeMap,wideShade,siteShade,color,depth,reflection,reflDepth,stub;
    id<MTLRenderPipelineState> sky,opaque,glass,resolve,glare,diffuseBloom,shadow;
    id<MTLDepthStencilState> solidZ,glassZ,sunZ,skyZ;
    std::vector<Surface> surfaces;
    kix::Spatial spatial;
    kix::AirTransforms flight;
    MotionTable motion;
    // Only the resolved colour leaves the GPU tile in the reflection pass.
    // Reuse the same pipelines in both passes; the unused velocity attachment
    // has no backing store and no resolve in a reflection.
    struct Coverage { id<MTLTexture> color,depth,motion; } mainTile,mirrorTile;
    id<MTLTexture> tags[2]={nil,nil};
    id<MTLTexture> flightDepth;
    id<MTLRenderPipelineState> flightShadow;
    std::vector<size_t> trafficGroups;
    std::array<V4,kix::Traffic::count> casters{};
    V4 cachedSite{};
    bool useSpatial=true, useZoneCull=true;
    std::vector<Rectangle> occlusion;
    bool scissorMirror=true, showGlass=true;
    unsigned triangles=0,rejected=0;
    std::shared_ptr<Metrics> metrics=std::make_shared<Metrics>();
    id<MTLTexture> localLight,emptyCube,panels,solar,apronLight;
    id<MTLRenderPipelineState> msSky,msGlass,msSolid,moving,msMoving;
    unsigned sampleCount=1;
    id<MTLTexture> past[2]={nil,nil};
    Frame prior{};
    uint32_t phase=0;
    int draws=0;
    std::array<double,4> landings{};
    // Once the camera settles, test conservative volumes for *all*
    // positions of the steps and runway traffic against the real opaque
    // depth buffers. Never block a frame waiting for the GPU. The other
    // moving objects (trams and lifts) are driven by the ride state.
    bool allowRest=true,resting=false,inspect=false;
    unsigned quietFrames=0;
    size_t reused=0;
    id<MTLBuffer> hulls;
    size_t treadCount=0,motionCount=0;
    id<MTLBuffer> visibility;
    id<MTLCommandBuffer> probeCmd=nil;
    id<MTLRenderPipelineState> probeSingle,probeMS;
    // Idle third-person still advances the rig, its shadow, and TAA every frame.
    // The crop is in unjittered screen UVs. No valid crop means a normal frame.
    static constexpr unsigned probeBegin=144,probePhases=8;
    static constexpr float guard=44;
    V4 active{};
    std::array<double,10> parked{};
#if !KIX_FIRST_PERSON_ONLY
    Pose lastFeet{};
    double lastTick=0;
    V4 avatarArea(const World& w,const Frame& cam)const{
        V feet=V{float(w.pose.x),float(w.pose.z),-float(w.pose.y)}-cam.eye.xyz;
        V ahead{cam.right.z,0,-cam.right.x};
        V4 uv{1,1,0,0};
        constexpr float height=kix::player::modelHeight;
        // Bound all idle poses, including the raised fist. On level ground
        // contactVertex encloses [0,-sun*height] padded by .35 on both rig
        // axes. Half the diagonal plus sqrt(2)*.36 also covers either
        // planted shoe. Expand the regular 16-gon by sec(pi/16).
        V cast=V{-.51f,0,-.32f}*(.5f*height);
        for(int plane=0;plane<3;++plane){
            V center=feet+V{0,plane==0?-.02f:plane==1?height+.16f:.008f,0};
            float radius=std::max(.43f,.5f*kix::player::headWidth+.16f);
            if(plane==2){center+=cast;radius=simd_length(cast)+.52f;}
            for(int i=0;i<16;++i){
                float a=i*float(M_PI/8);
                V p=center+(cam.right.xyz*std::cos(a)+ahead*std::sin(a))*(radius*1.02f);
                float z=simd_dot(cam.forward.xyz,p);
                if(z<=cam.forward.w)return {};
                float x=.5f+.5f*simd_dot(cam.right.xyz,p)/(z*cam.right.w);
                float y=.5f-.5f*simd_dot(cam.up.xyz,p)/(z*cam.up.w);
                uv={std::min(uv.x,x),std::min(uv.y,y),std::max(uv.z,x),std::max(uv.w,y)};
            }
        }
        // Allow one filter radius for changes the player causes in adjacent
        // pixels, another for the reads those pixels need. Depth <=31 px,
        // bloom <=25+1.81 plus two linear taps on the 1/5-size chain.
        uv=simd_clamp(uv+cam.floor.zwzw*V4{-guard,-guard,guard,guard},0.f,1.f);
        float area=(uv.z-uv.x)*(uv.w-uv.y);
        return uv.z>uv.x && uv.w>uv.y && area<.65f?uv:V4{};
    }
#endif
    MTLScissorRect crop(id<MTLTexture> dst,float pad)const{
        V4 edge=active+V4{-pad,-pad,pad,pad}/
                       V4{float(color.width),float(color.height),float(color.width),float(color.height)};
        edge=simd_clamp(edge,0.f,1.f)*V4{float(dst.width),float(dst.height),float(dst.width),float(dst.height)};
        NSUInteger x=NSUInteger(edge.x),y=NSUInteger(edge.y);
        return {x,y,NSUInteger(std::ceil(edge.z))-x,NSUInteger(std::ceil(edge.w))-y};
    }
    bool still(const World& w,const Frame& cam){
#if !KIX_FIRST_PERSON_ONLY
        const bool avatar=w.showPlayer && w.thirdPerson;
        const bool idle=avatar && camera.thirdPerson && camera.opacity==1 && cam.flags.z>0 && sampleCount>1 &&
                        w.zoom==1 && w.follow<0 && w.framing==1 && std::min(color.width,color.height)>=320 &&
                        w.pose.x==lastFeet.x && w.pose.y==lastFeet.y && w.pose.z==lastFeet.z &&
                        w.pose.yaw==lastFeet.yaw && w.pose.pitch==lastFeet.pitch &&
                        w.clock>=lastTick && w.clock-lastTick<=.25;
        const bool bodyMoves=avatar?!idle:(w.showPlayer&&(camera.thirdPerson||w.pose.pitch<=-.15));
        lastFeet=w.pose;
        lastTick=w.clock;
#else
        constexpr bool avatar=false,bodyMoves=false;
#endif
        const std::array<double,10> cars={w.liftZ,w.liftDoors,w.trainX[0],w.trainX[1],w.trainX[2],w.trainX[3],
                                         w.doors[0],w.doors[1],w.doors[2],w.doors[3]};
        bool moved=cars!=parked;
        parked=cars;
        if(camera.settling||bodyMoves||moved||!allowRest||!phase||w.pose.y>=76.||w.inTower()||w.inLift()||w.riding()||
           lastBanks!=displayed||atlas.pending()||prior.jitter.w!=cam.jitter.w||
           !simd_all(cam.eye.xyz==prior.eye.xyz)||!simd_all(cam.forward==prior.forward)||
           !simd_all(cam.right==prior.right)||!simd_all(cam.up==prior.up)){
            quietFrames=0;resting=false;probeCmd=nil;active={};
        }
        // Check every jitter phase before reusing any part of the scene.
        ++quietFrames;
        inspect=quietFrames>=probeBegin && quietFrames<probeBegin+(avatar?probePhases:1u);
        if(probeCmd && quietFrames>=(avatar?181u:180u) && probeCmd.status==MTLCommandBufferStatusCompleted){
            // Reserve byte offset zero for switching visibility queries off.
            const auto *bits=static_cast<const uint64_t*>(visibility.contents)+1;
            probeCmd=nil;
            if(std::none_of(bits,bits+2*probePhases,[](uint64_t x){return x!=0;})){
                if(!avatar)return true;
#if !KIX_FIRST_PERSON_ONLY
                auto foot=w.footing();
                if(!foot.beltX&&!foot.beltY&&!foot.slopeX&&!foot.slopeY)active=avatarArea(w,cam);
#endif
            }
        }
        return false;
    }
    void replay(id<MTLCommandBuffer> cmd,id<MTLTexture> output){
        auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
        auto c=pass.colorAttachments[0];
        c.texture=output;
        c.loadAction=MTLLoadActionDontCare;
        c.storeAction=MTLStoreActionStore;
        auto enc=[cmd renderCommandEncoderWithDescriptor:pass];
        enc.label=@"Converged static view";
        [enc setRenderPipelineState:replayImage];
        [enc setFragmentTexture:past[phase%2] atIndex:0];
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [enc endEncoding];
        draws=triangles=1;
        reused++;
    }
    State(id<MTLDevice> d, NSDictionary* scene):device(d){
        queue=[d newCommandQueue];
        NSArray* args=NSProcessInfo.processInfo.arguments;
        // Diagnostic depth comparison reads the full, unprocessed HDR target.
        allowRest=![args containsObject:@"--no-rest"]&&![args containsObject:@"--depth-test"];
        metrics->immediate=[args containsObject:@"--display-link-only"];
        metrics->trace=[args containsObject:@"--playtest"]||[args containsObject:@"--benchmark"];
        if(metrics->trace) {
            extern double kixProcessStart;
            metrics->started=kixProcessStart;
        }
        NSError* error=nil;
        double uploadStart=CACurrentMediaTime();
        kix::Pack pack;
        pack.prefetchScene();
        const size_t nv=meshCount(scene[@"vertices"]),ni=meshCount(scene[@"indices"]);
        const size_t vb=nv*24,ib=ni*4;
        check(nv&&ni&&vb+ib==pack.size("KIX.mesh")&&
              pack.size("Edges.bin")==vb/3&&pack.size("AO.bin")==nv,nil,"Inconsistent geometry resource sizes");
        auto buffer=[&](size_t bytes){
            id<MTLBuffer> b=[d newBufferWithLength:bytes options:MTLResourceStorageModeShared];
            check(b!=nil,nil,"Mesh buffer allocation failed");
            return b;
        };
        vertices=buffer(vb);indices=buffer(ib);edges=buffer(vb/3);
        pack.read("KIX.mesh",vertices.contents,vb);
        pack.read("KIX.mesh",indices.contents,ib,vb);
        pack.read("Edges.bin",edges.contents,vb/3);
        uint32_t header[4]{};
        pack.read("PanelUV.bin",header,sizeof header);
        size_t instanceCount=header[2],numUV=header[3],current=0;
        check(header[0]==8192&&header[1]>0&&header[1]<=4096&&numUV&&
              pack.size("PanelUV.bin")==sizeof header+(instanceCount+numUV)*4,nil,"Surface lighting metadata mismatch");
        std::vector<int32_t> chart(instanceCount);
        pack.read("PanelUV.bin",chart.data(),instanceCount*4,sizeof header);
        uvTable=buffer(numUV*4);
        {
            // No commands can read the UV buffer until prime(). Borrow it for
            // AO, then two disjoint upload lanes, before writing its final data.
            constexpr size_t chunk=2u<<20;
            const size_t required=std::max(2*chunk,nv);
            std::vector<uint8_t> fallback;
            if(uvTable.length<required)fallback.resize(required);
            auto scratch=fallback.empty()?static_cast<uint8_t*>(uvTable.contents):fallback.data();
            pack.read("AO.bin",scratch,nv);
            auto dst=static_cast<uint8_t*>(vertices.contents);
            for(size_t i=0;i<nv;i++)dst[24*i+19]=scratch[i];
            struct Map {
                const char* name;
                id<MTLTexture> __strong *output;
                size_t w,h,count,bytes;
                bool mip,volume;
            };
            const Map maps[]={
                {"Panels.bin",&panels,header[0],header[1],1,4,false,false},
                {"Ground.bin",&ground,8192,2560,1,4,false,false},
                {"GI.bin",&irradiance,768,256,44,4,false,true},
                {"Moment.bin",&moment,768,256,44,4,false,true},
                {"Materials.bin",&materials,1024,1024,6,4,true,false},
                {"Canopy.bin",&canopy,1024,3072,1,4,true,false},
                {"Sun.bin",&solar,8192,2560,1,1,false,false},
                {"Apron.bin",&apronLight,7680,3072,1,2,true,false}
            };
            std::atomic_size_t next{0};
            auto upload=[&](size_t lane){
                auto bytes=scratch+lane*chunk;
                for(;;)@autoreleasepool{
                    const size_t i=next.fetch_add(1);
                    if(i>=std::size(maps))return;
                    const auto& t=maps[i];
                    const size_t row=t.w*t.bytes,plane=row*t.h;
                    check(pack.size(t.name)==plane*t.count,nil,"Lighting texture dimensions mismatch");
                    auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:
                        (t.bytes==1?MTLPixelFormatR8Unorm:t.bytes==2?MTLPixelFormatRG8Unorm:MTLPixelFormatRGBA8Unorm)
                        width:t.w height:t.h mipmapped:t.mip];
                    if(t.volume){desc.textureType=MTLTextureType3D;desc.depth=t.count;}
                    else if(t.count>1){desc.textureType=MTLTextureType2DArray;desc.arrayLength=t.count;}
                    desc.usage=MTLTextureUsageShaderRead;
                    desc.storageMode=MTLStorageModeShared;
                    auto tex=[d newTextureWithDescriptor:desc];
                    check(tex!=nil,nil,"Surface map allocation failed");
                    tex.label=[NSString stringWithUTF8String:t.name];
                    const size_t slices=t.volume?1:t.count,units=t.volume?t.count:t.h;
                    const size_t stride=t.volume?plane:row,batch=chunk/stride;
                    check(batch>0,nil,"Texture exceeds staging capacity");
                    for(size_t s=0;s<slices;s++)for(size_t y=0;y<units;y+=batch){
                        size_t n=std::min(batch,units-y);
                        pack.read(t.name,bytes,n*stride,s*plane+y*stride);
                        auto region=t.volume?MTLRegionMake3D(0,0,y,t.w,t.h,n):MTLRegionMake2D(0,y,t.w,n);
                        [tex replaceRegion:region mipmapLevel:0 slice:s withBytes:bytes
                               bytesPerRow:row bytesPerImage:t.volume?plane:n*row];
                    }
                    *t.output=tex;
                }
            };
            auto other=std::async(std::launch::async,upload,1);
            upload(0);
            other.get();
        }
        pack.read("PanelUV.bin",uvTable.contents,numUV*4,sizeof header+instanceCount*4);
        if(metrics->trace)printf("Packed scene upload %.2f ms\n",(CACurrentMediaTime()-uploadStart)*1e3);
        std::vector<ArtArea> steps;
        NSArray* lift=scene[@"lift"];
        if(lift.count>=6)for(size_t i=0;i<4;++i)landings[i]=[lift[i+2] doubleValue];
        useSpatial=![args containsObject:@"--no-spatial"];
        useZoneCull=![args containsObject:@"--no-zone-cull"];
        const auto positions=static_cast<const uint8_t*>(vertices.contents);
        const auto sourceIndices=static_cast<const uint32_t*>(indices.contents);
        size_t packedBytes=0;
        uint32_t trafficParts=0;
        for(NSDictionary* g in scene[@"surfaces"]){
            Surface a;
            check([g isKindOfClass:NSDictionary.class] && [g[@"name"] isKindOfClass:NSString.class] &&
                  [g[@"instances"] isKindOfClass:NSArray.class] && [g[@"glass"] isKindOfClass:NSNumber.class],
                  nil,"Invalid mesh batch");
            a.first=meshCount(g[@"first"]);a.count=meshCount(g[@"count"]);
            V lower=vec(g[@"lo"]),upper=vec(g[@"hi"]);
            check(simd_all(lower<=upper),nil,"Invalid mesh bounds");
            a.center=(lower+upper)*.5f;
            a.extent=(upper-lower)*.5f;
            a.glass=[g[@"glass"] boolValue];
            NSString* key=g[@"name"];
            a.landInterior=[key hasPrefix:@"station."] && ![key isEqualToString:@"station.site"] && ![key isEqualToString:@"station.skygate"];
            a.airInterior=[key hasPrefix:@"air_"] || [key hasPrefix:@"wing."] || [key hasPrefix:@"retail."];
            a.apron=[key hasPrefix:@"island.apron."]||[key hasPrefix:@"fleet."];
            if([key hasPrefix:@"traffic."]){
                a.traffic=kix::AirTransforms::slot(key.UTF8String);
                check(a.traffic>=0&&a.traffic<24&&!a.glass&&!(trafficParts&(1u<<a.traffic)),nil,"Invalid aircraft part");
                trafficParts|=1u<<a.traffic;
                trafficGroups.push_back(surfaces.size());
            }
            a.aircraft=[key hasPrefix:@"fleet."]||[key hasPrefix:@"island.apron.jet20"]||[key hasPrefix:@"island.apron.cabin20"];
            a.overlook=[key hasPrefix:@"island.t1."] && ![key isEqual:@"island.t1.kerb"];
            a.exterior=[key hasPrefix:@"island.land.bend."] || [key hasPrefix:@"air_shell_"] || [key hasPrefix:@"air_end_"] ||
                [key hasPrefix:@"air_station_"] || [key hasPrefix:@"air_track_"] ||
                [key hasPrefix:@"Hall "] || [key isEqual:@"Main truss"] ||
                [key isEqual:@"Canyon grid"] || [key isEqual:@"Canyon decks"] ||
                [key isEqual:@"can.daylight"] || [key isEqual:@"transfer.hall_wall"] ||
                [key isEqual:@"station.shell"] || [key isEqual:@"station.deck"] ||
                [key isEqual:@"station.road.wings"] || [key isEqual:@"station.roads"] ||
                [key isEqual:@"island.apron.jet20"] || [key hasPrefix:@"island.apron.paving."] || [key isEqual:@"island.apron.service"] ||
                [key isEqual:@"island.apron.infield"] ||
                ([key hasPrefix:@"island.apron.bridge."] && ![key hasSuffix:@".close"]);
            a.hallCeiling=[key hasPrefix:@"dep."] || [key hasPrefix:@"Bearing "] || [key isEqualToString:@"Main truss"] || [key isEqualToString:@"Silk diffusers"] ||
                [key isEqualToString:@"Queue belts"] || [key isEqualToString:@"Check-in island"] ||
                [key isEqualToString:@"Kinetic pennants"] || [key hasPrefix:@"Zone "];
            if([key hasPrefix:@"train_"]){
                a.train=([key hasPrefix:@"train_n"]?0:1)+([key containsString:@"_tip"]?2:0);
                a.door=[key hasSuffix:@"left"]?-1:[key hasSuffix:@"right"]?1:0;
            }
            if([key hasPrefix:@"lift."]){
                a.lift=[key hasPrefix:@"lift.car"]?0:int([[key componentsSeparatedByString:@"."][2] intValue]);
                check(a.lift>=0 && a.lift<=4 && lift.count==6,nil,"Missing lift landing");
                a.door=[key hasSuffix:@".left"]?-1:[key hasSuffix:@".right"]?1:0;
            }
            check(a.count&&a.count%3==0&&size_t(a.first)+a.count<=ib/4,nil,"Invalid triangle batch");
            if(g[@"farCount"]||g[@"farFirst"]){
                a.farFirst=meshCount(g[@"farFirst"]);
                a.farCount=meshCount(g[@"farCount"]);
                check([g[@"chord"] isKindOfClass:NSNumber.class],nil,"Invalid reduced index range");
                a.chord=[g[@"chord"] floatValue];
                check(a.farCount && a.farCount%3==0 && a.farCount<a.count &&
                      size_t(a.farFirst)+a.farCount<=ib/4 && a.chord>0 && std::isfinite(a.chord),
                      nil,"Invalid reduced index range");
            }
            uint32_t lo=UINT32_MAX,hi=0;
            auto bounds=[&](uint32_t start,uint32_t n){
                for(size_t i=0;i<n;i++){
                    const uint32_t v=sourceIndices[start+i];
                    lo=std::min(lo,v);
                    hi=std::max(hi,v);
                }
            };
            bounds(a.first,a.count);
            if(a.farCount)bounds(a.farFirst,a.farCount);
            check(hi<nv,nil,"Mesh index out of range");
            if(hi-lo<UINT16_MAX){
                a.indexType=MTLIndexTypeUInt16;
                a.base=lo;
            }
            packedBytes+=(a.offset(size_t(a.count)+a.farCount)+3)&~size_t(3);
            for(NSArray *p in g[@"instances"]){
                check(current<instanceCount,nil,"Missing instance in surface atlas");
                int32_t delta=chart[current++];
                if(delta!=INT32_MIN){
                    check(int64_t(lo)+delta>=0 && int64_t(hi)+delta<int64_t(numUV),nil,"Invalid panel lookup");
                }
                auto at=vec(p,4);
                a.instances.push_back({row(at,[p[3] floatValue]),delta});
            }
            if(a.train<0 && a.lift<0)for(NSArray* bounds in g[@"art"]){
                check(bounds.count==3,nil,"Missing artwork bounds");
                unsigned bank=[bounds[0] unsignedIntValue];
                V low=vec(bounds[1]),high=vec(bounds[2]);
                check(bank>0&&bank<artwork.size()&&simd_all(low<=high),nil,"Invalid artwork region");
                for(auto& item:a.instances)
                    artwork[bank].push_back({(low+high)*.5f+item.offset.xyz,(high-low)*.5f});
            }
            // Early packages stored a Boolean here. Such a package can
            // still be drawn, but cannot prove that the image is static.
            NSArray* swept=g[@"treads"];
            a.steps=!a.glass && scene[@"steps"][key]!=nil;
            if(![swept isKindOfClass:NSArray.class])swept=nil;
            if(a.steps && !swept.count)allowRest=false;
            if(swept.count){
                a.sweepStart=uint32_t(steps.size());
                a.sweepCount=uint32_t(swept.count);
                for(auto& p:a.instances)for(NSArray* pair in swept){
                    check(a.steps && [pair isKindOfClass:NSArray.class] && pair.count==2,
                          nil,"Invalid moving step bounds");
                    V low=vec(pair[0]),high=vec(pair[1]);
                    check(simd_all(low<=high),nil,"Reversed moving step bounds");
                    steps.push_back({(low+high)*.5f+p.offset.xyz,(high-low)*.5f});
                }
            }
            if(useSpatial)a.split(sourceIndices+a.first,positions);
            surfaces.emplace_back(std::move(a));
        }
        for(unsigned i=1;i<artwork.size();i++)
            check(!artwork[i].empty(),nil,"Missing artwork coverage. Rebuild the scene.");
        check(current==instanceCount,nil,"Unexpected lighting instance count");
        check(!scene[@"traffic"]||trafficParts==((1u<<kix::Traffic::slots)-1u),nil,"Incomplete traffic geometry");
        // Narrow per batch, preserving vertex_id through baseVertex. Both
        // LODs keep the same corner data and per-instance lighting charts.
        // Aliased ranges in older scenes may be cheaper in the original form.
        if(useSpatial && packedBytes && packedBytes<ib && packedBytes<=UINT32_MAX){
            auto small=buffer(packedBytes);
            auto dst=static_cast<uint8_t*>(small.contents);
            size_t at=0;
            for(auto& g:surfaces){
                auto copy=[&](uint32_t& first,uint32_t n){
                    if(g.indexType==MTLIndexTypeUInt16){
                        auto out=reinterpret_cast<uint16_t*>(dst+at);
                        for(size_t i=0;i<n;i++)out[i]=uint16_t(sourceIndices[first+i]-g.base);
                    }else memcpy(dst+at,sourceIndices+first,g.offset(n));
                    first=uint32_t(at/g.offset(1));
                    at+=g.offset(n);
                };
                copy(g.first,g.count);
                if(g.farCount)copy(g.farFirst,g.farCount);
                at=(at+3)&~size_t(3);
            }
            indices=small;
        }else for(auto& g:surfaces){g.indexType=MTLIndexTypeUInt32;g.base=0;}
#if !KIX_FIRST_PERSON_ONLY
        boom.build(surfaces,vertices.contents,indices.contents);
#endif
        spatial.build(surfaces,[](const Surface& g){return g.train>=0||g.lift>=0||g.traffic>=0;});
        if(metrics->trace)printf("Spatial index %.1f KiB\n",spatial.bytes()/1024.);
        scissorMirror=![args containsObject:@"--no-scissor"];
        showGlass=![args containsObject:@"--no-glass"];
        if(![args containsObject:@"--no-occlusion"]){
            for(NSArray* o in scene[@"occlusion"]){
                check(o.count==8,nil,"Truncated occluder");
                size_t g=[o[0] unsignedIntegerValue],i=[o[1] unsignedIntegerValue];
                int a=[o[2] intValue],u=(a+1)%3,v=(a+2)%3;
                check(a>=0&&a<3&&g<surfaces.size()&&i<surfaces[g].instances.size(),nil,"Invalid occluder");
                V lo={},hi={};
                lo[a]=hi[a]=[o[3] floatValue];
                lo[u]=[o[4] floatValue];lo[v]=[o[5] floatValue];
                hi[u]=[o[6] floatValue];hi[v]=[o[7] floatValue];
                occlusion.push_back({(lo+hi)*.5f,(hi-lo)*.5f,surfaces[g].instances[i].offset.w,a,g});
            }
        }
        MTKTextureLoader *loader=[[MTKTextureLoader alloc]initWithDevice:d];
        bool live=[args containsObject:@"--playtest"] || [args containsObject:@"--ui-test"] ||
                  ((args.count<=1 || [args[1] hasPrefix:@"-psn_"]) && [NSBundle.mainBundle.bundleIdentifier isEqual:@"local.starry.kix"]);
        bool eager=[args containsObject:@"--eager"]||(!live&&![args containsObject:@"--stream"]);
        atlas.open(d,NSBundle.mainBundle.resourcePath,eager,std::make_shared<kix::Pack>(std::move(pack)));
        if(live)atlas.request(3); // First view faces JR. Decode while building pipelines.
        finishMap=[loader newTextureWithContentsOfURL:[NSURL fileURLWithPath:resource(@"Finish.png")]
               options:@{MTKTextureLoaderOptionSRGB:@NO, MTKTextureLoaderOptionGenerateMipmaps:@YES,
                         MTKTextureLoaderOptionTextureUsage:@(MTLTextureUsageShaderRead)} error:&error];
        check(finishMap!=nil,error,"Surface texture unavailable");
        skyMap=[loader newTextureWithContentsOfURL:[NSURL fileURLWithPath:resource(@"Sky.png")]
               options:@{MTKTextureLoaderOptionSRGB:@NO,
                         MTKTextureLoaderOptionTextureUsage:@(MTLTextureUsageShaderRead)} error:&error];
        check(skyMap!=nil,error,"Sky unavailable");
        NSString *src=[NSString stringWithContentsOfFile:resource(@"Terminal.metal") encoding:NSUTF8StringEncoding error:&error];
        auto options=[MTLCompileOptions new];
        const bool compare=[args containsObject:@"--capture"]&&[args containsObject:@"--depth-test"];
        options.preprocessorMacros=@{@"MOTION_SLOTS":@(MotionTable::slots),@"COMPARE_DEPTH":@(int(compare))};
        id<MTLLibrary> lib=[d newLibraryWithSource:src options:options error:&error];
        check(lib!=nil,error,"MSL compilation failed");
        photometer=[d newComputePipelineStateWithFunction:[lib newFunctionWithName:@"meter"] error:&error];
        exposure=[d newBufferWithLength:2*sizeof(float) options:MTLResourceStorageModePrivate];
        check(photometer!=nil&&exposure!=nil&&photometer.maxTotalThreadsPerThreadgroup>=512,error,"Exposure metering unavailable");
        auto pipe=[&](NSString* vs, NSString* fs,bool depth,bool blend,unsigned samples=1){
            auto desc=[MTLRenderPipelineDescriptor new];
            desc.label=fs?fs:vs;
            desc.rasterSampleCount=samples;
            desc.vertexFunction=[lib newFunctionWithName:vs];
            if(fs){
                if([fs isEqualToString:@"shade"]||[fs isEqualToString:@"flightPaint"]){
                    auto values=[MTLFunctionConstantValues new];
                    bool writeTag=samples>1;
                    [values setConstantValue:&writeTag type:MTLDataTypeBool atIndex:0];
                    desc.fragmentFunction=[lib newFunctionWithName:fs constantValues:values error:&error];
                    check(desc.fragmentFunction!=nil,error,"Material pass unavailable");
                }else desc.fragmentFunction=[lib newFunctionWithName:fs];
                if(samples>1){
                    desc.colorAttachments[1].pixelFormat=MTLPixelFormatR8Unorm;
                    if(blend||[fs isEqualToString:@"skyFragment"])desc.colorAttachments[1].writeMask=MTLColorWriteMaskNone;
                }
                auto c=desc.colorAttachments[0];
                c.pixelFormat=([fs isEqualToString:@"resolve"]||[fs isEqualToString:@"replay"])?MTLPixelFormatBGRA8Unorm:MTLPixelFormatRG11B10Float;
                if([fs isEqualToString:@"resolve"])desc.colorAttachments[1].pixelFormat=MTLPixelFormatBGRA8Unorm;
                // glazing reads the tile in the fragment stage. Dual-source
                // blending cannot be combined with the motion attachment.
            }
            if([vs isEqualToString:@"inspectMotion"]){
                desc.colorAttachments[0].pixelFormat=MTLPixelFormatRG11B10Float;
                desc.colorAttachments[0].writeMask=MTLColorWriteMaskNone;
                if(samples>1){
                    desc.colorAttachments[1].pixelFormat=MTLPixelFormatR8Unorm;
                    desc.colorAttachments[1].writeMask=MTLColorWriteMaskNone;
                }
            }
            if(depth)desc.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
            NSError* e=nil;
            auto pso=[d newRenderPipelineStateWithDescriptor:desc error:&e];
            check(pso!=nil,e,"Cannot build Metal pipeline");
            return pso;
        };
        sky=pipe(@"fullscreen",@"skyFragment",true,false);
        opaque=pipe(@"surface",@"shade",true,false);
        moving=pipe(@"surface",@"flightPaint",true,false);
        glass=pipe(@"surface",@"glazing",true,true);
        if([d supportsTextureSampleCount:4] && ![args containsObject:@"--single-sample"]){
            sampleCount=4;
            msSky=pipe(@"fullscreen",@"skyFragment",true,false,sampleCount);
            msSolid=pipe(@"surface",@"shade",true,false,sampleCount);
            msMoving=pipe(@"surface",@"flightPaint",true,false,sampleCount);
            msGlass=pipe(@"surface",@"glazing",true,true,sampleCount);
        }
#if !KIX_FIRST_PERSON_ONLY
        avatar.load(d,sampleCount,resource(@"Player.metal"),resource(@"NASA.bin"));
#endif
        shadow=pipe(@"sunVertex",nil,true,false);
        flightShadow=pipe(@"flightVertex",nil,true,false);
        flightDepth=target(d,1536,1024,true);
        glare=pipe(@"fullscreen",@"glare",false,false);
        diffuseBloom=pipe(@"fullscreen",@"diffuseBloom",false,false);
        resolve=pipe(@"fullscreen",@"resolve",false,false);
        replayImage=pipe(@"fullscreen",@"replay",false,false);
        probeSingle=pipe(@"inspectMotion",nil,true,false);
        if(sampleCount>1)probeMS=pipe(@"inspectMotion",nil,true,false,sampleCount);
        auto zd=[MTLDepthStencilDescriptor new];
        zd.depthCompareFunction=MTLCompareFunctionGreater;
        zd.depthWriteEnabled=YES;
        // Offscreen only. Swap which opaque fragment wins an exact depth
        // tie. The glass and shadow rules must be identical for both shots.
        if(compare && [args containsObject:@"--depth-last"])
            zd.depthCompareFunction=MTLCompareFunctionGreaterEqual;
        solidZ=[d newDepthStencilStateWithDescriptor:zd];
        zd.depthCompareFunction=MTLCompareFunctionGreater;
        zd.depthWriteEnabled=NO;
        glassZ=[d newDepthStencilStateWithDescriptor:zd];
        zd.depthCompareFunction=MTLCompareFunctionEqual;
        skyZ=[d newDepthStencilStateWithDescriptor:zd];
        zd.depthWriteEnabled=YES;
        zd.depthCompareFunction=MTLCompareFunctionLess;
        sunZ=[d newDepthStencilStateWithDescriptor:zd];
        shadeMap=target(d,4096,4096,true);
        wideShade=target(d,8192,2048,true);
        siteShade=target(d,2048,2048,true);
        stub=target(d,1,1);
        World world(scene);
        if(allowRest&&!steps.empty())collectPaths(world,steps);
        else allowRest=false;
        prime(world);
    }
    // Distances to actual printed faces, including instanced signs. The
    // all-direction margin buys several seconds at running speed without
    // cycling pages when the camera turns. Heights distinguish stacked floors.
    uint16_t demand(const World& world,uint16_t& urgent) const {
        if(world.inTower()){urgent=1u<<15;return 0xc001;}
        const auto eye=world.eye();
        const V origin={float(eye.x),float(eye.z),-float(eye.y)};
        constexpr float radii[]={0,36,31,29,27,36,33,30,32,34,35,24,22,39,155,164};
        uint16_t mask=1;
        for(unsigned i=1;i<artwork.size();i++){
            bool jet=i>=14;
            if(jet&&world.pose.y<64.)continue;
            float r=radii[i]*(jet?float(world.zoom):1.f),nearest=r*r;
            for(auto& a:artwork[i]){
                V gap=simd_max(simd_abs(origin-a.center)-a.extent,0.f);
                if(!jet)gap.y*=4.5f;
                nearest=std::min(nearest,simd_length_squared(gap));
                if(nearest<144)break;
            }
            uint16_t bit=uint16_t(1u<<i);
            if(nearest<r*r)mask|=bit;
            if(nearest<144 || (jet&&nearest<r*r&&world.zoom>1.2))urgent|=bit;
        }
        if(world.riding())mask|=1u<<(world.arrivalCar()?9:5);
        if(world.pose.y>75.)mask|=1u<<15; // aircraft can move into the view
        return mask;
    }
    void stream(const World& world){
        uint16_t urgent=0,mask=demand(world,urgent);
        atlas.request(mask,urgent);
        if(lastBanks!=atlas.resident()||mask!=requested){
            // Retain adjacent areas for a quick return. Under heavy churn,
            // trim only inactive HD, never the requested set or its previews.
            if((atlas.resident()&~mask)&&atlas.bytes()>(270u<<20))atlas.trim();
            lastBanks=atlas.resident();
            requested=mask;
            if(metrics->trace)printf("Sign banks wanted=0x%02x ready=0x%02x pending=0x%02x textures=%.2f MiB frame=%u\n",
                   mask,lastBanks,atlas.pending(),atlas.bytes()/1048576.,phase);
        }
        if(failedBanks!=atlas.failed()){
            failedBanks=atlas.failed();
            if(failedBanks)fprintf(stderr,"Using preview artwork. %s\n",atlas.error().UTF8String);
        }
    }
    void resize(int w,int h){
        if(color.width==NSUInteger(w)&&color.height==NSUInteger(h))return;
        // Do not keep a partially resized set valid if allocation fails.
        color=nil;
        // Rough surfaces are band limited. At Retina resolutions use a
        // third-size colour surface with 4x coverage rather than resolving
        // each narrow strip light to a single all-or-nothing sample.
        int step=(h>=864 && sampleCount>1)?3:2;
        int mw=std::max(1,w/step),mh=std::max(1,h/step);
        if(sampleCount>1){
            auto attachment=[&](MTLPixelFormat fmt,int x,int y){
                auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:fmt width:x height:y mipmapped:NO];
                desc.textureType=MTLTextureType2DMultisample;
                desc.sampleCount=sampleCount;
                desc.usage=MTLTextureUsageRenderTarget;
                desc.storageMode=MTLStorageModeMemoryless;
                auto t=[device newTextureWithDescriptor:desc];
                check(t!=nil,nil,"Multisample attachments unavailable");
                return t;
            };
            auto buffers=[&](int x,int y){
                return Coverage{attachment(MTLPixelFormatRG11B10Float,x,y),
                                attachment(MTLPixelFormatDepth32Float,x,y),
                                attachment(MTLPixelFormatR8Unorm,x,y)};
            };
            mainTile=buffers(w,h);
            mirrorTile=buffers(mw,mh);
        }
        auto mask=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatR8Unorm
                      width:sampleCount>1?w:1 height:sampleCount>1?h:1 mipmapped:NO];
        mask.storageMode=MTLStorageModePrivate;
        mask.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
        for(auto& t:tags){
            t=[device newTextureWithDescriptor:mask];
            check(t!=nil,nil,"Motion ID attachment unavailable");
        }
        depth=target(device,w,h,true);
        glow=target(device,std::max(1,w/5),std::max(1,h/5));
        smoothGlow=target(device,std::max(1,w/5),std::max(1,h/5));
        reflection=target(device,mw,mh,false,true);
        reflDepth=sampleCount>1?mirrorTile.depth:target(device,mw,mh,true);
        color=target(device,w,h);
    }
    void history(int w,int h){
        if(past[0].width==NSUInteger(w)&&past[0].height==NSUInteger(h))return;
        auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm width:w height:h mipmapped:NO];
        desc.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
        desc.storageMode=MTLStorageModePrivate;
        id<MTLTexture> first=[device newTextureWithDescriptor:desc];
        id<MTLTexture> second=[device newTextureWithDescriptor:desc];
        check(first!=nil && second!=nil,nil,"Temporal history allocation failed");
        past[0]=first;
        past[1]=second;
        phase=0;
    }
    void projectTraffic(id<MTLCommandBuffer> cmd,const World& w,const Frame& cam){
        const Visibility vis(cam);
        casters.fill(V4{});
        if(!flight.visible||(!w.inTower() && w.pose.y<76.))return;
        bool any=false;
        for(size_t i=0;i<casters.size();i++){
            if(!(flight.visible&(1u<<(4*i))))continue;
            V p=flight.pose[4*i].origin.xyz;
            float radius=w.traffic.jets[i].wide()?59.f:34.f;
            auto extent=V{radius,25.f,radius};
            V floor=p;
            float agl=p.y-float(kix::Traffic::ground);
            floor-=V{.51f,1,.32f}*agl;
            if(!vis.sees(p,extent,14000.f)&&(agl>230.f||!vis.sees(floor,extent,14000.f)))continue;
            casters[i]=row(p,radius);
            any=true;
        }
        if(!any)return;
        auto desc=[MTLRenderPassDescriptor renderPassDescriptor];
        desc.depthAttachment.texture=flightDepth;
        desc.depthAttachment.loadAction=MTLLoadActionClear;
        desc.depthAttachment.clearDepth=1.;
        desc.depthAttachment.storeAction=MTLStoreActionStore;
        auto enc=[cmd renderCommandEncoderWithDescriptor:desc];
        enc.label=@"Moving aircraft shadows";
        [enc setRenderPipelineState:flightShadow];
        [enc setDepthStencilState:sunZ];
        [enc setVertexBuffer:vertices offset:0 atIndex:0];
        [enc setVertexBytes:casters.data() length:sizeof(casters) atIndex:3];
        [enc setVertexBytes:flight.pose.data() length:sizeof(flight.pose) atIndex:6];
        for(auto i:trafficGroups){
            const auto& g=surfaces[i];
            uint32_t slot=uint32_t(g.traffic);
            if(!(flight.visible&(1u<<slot)) || casters[slot/4].w==0)continue;
            [enc setVertexBytes:&slot length:sizeof(slot) atIndex:2];
            [enc drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:g.count indexType:g.indexType
                           indexBuffer:indices indexBufferOffset:g.offset(g.first) instanceCount:1 baseVertex:g.base baseInstance:0];
            draws++;
            triangles+=g.count/3;
        }
        [enc endEncoding];
    }
    void pass(id<MTLCommandBuffer> cmd,const World& world,const Frame& cam,id<MTLTexture> dst,id<MTLTexture> z,int face=-1){
        bool sun=!dst, mirror=cam.floor.y>.5f,probe=face>=0;
        auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
        if(!sun){
            auto c=pass.colorAttachments[0];
            c.texture=dst;
            if(probe)c.slice=face;
            c.loadAction=MTLLoadActionDontCare;
            c.storeAction=MTLStoreActionStore;
        }
        pass.depthAttachment.texture=z;
        pass.depthAttachment.loadAction=MTLLoadActionClear;
        pass.depthAttachment.storeAction=(mirror||probe)?MTLStoreActionDontCare:MTLStoreActionStore;
        pass.depthAttachment.clearDepth=sun?1:0;
        bool ms=sampleCount>1 && !sun && !probe && cam.flags.z>.5f;
        if(ms){
            auto& tile=mirror?mirrorTile:mainTile;
            auto colorOut=pass.colorAttachments[0];
            colorOut.texture=tile.color;
            colorOut.resolveTexture=dst;
            colorOut.storeAction=MTLStoreActionMultisampleResolve;
            pass.depthAttachment.texture=tile.depth;
            auto tag=pass.colorAttachments[1];
            tag.texture=tile.motion;
            if(mirror){
                tag.loadAction=MTLLoadActionDontCare;
                tag.storeAction=MTLStoreActionDontCare;
            }else{
                tag.resolveTexture=tags[phase%2];
                tag.loadAction=MTLLoadActionClear;
                tag.clearColor=MTLClearColorMake(0,0,0,0);
                tag.storeAction=MTLStoreActionMultisampleResolve;
                pass.depthAttachment.resolveTexture=z;
                pass.depthAttachment.depthResolveFilter=MTLMultisampleDepthResolveFilterMax;
                pass.depthAttachment.storeAction=MTLStoreActionMultisampleResolve;
            }
        }
#if !KIX_FIRST_PERSON_ONLY
        // One rig sample feeds the self shadow and the main camera. Map
        // probes, floor mirrors and telephoto cameras have no visible body.
        const bool drawPlayer=world.showPlayer && !sun && !mirror && !probe &&
                              world.zoom==1 && world.follow<0 && !world.inTower();
        kix::AvatarPose pose;
        if(drawPlayer){
            const auto& p=world.pose;
            const auto foot=world.footing();
            const double heading=facing.update(p.x,p.y,p.yaw,world.clock,foot.beltX,foot.beltY,
                                               camera.thirdPerson,!phase);
            // Pitch orbits the player in follow mode. Looking down
            // at the apron must not lower the character's head.
            pose={p.x,p.y,p.z,heading,camera.thirdPerson?0.:p.pitch,world.clock,
                camera.thirdPerson,world.riding()||world.inLift(),!phase,
                foot.slopeX,foot.slopeY,camera.opacity,foot.beltX,foot.beltY};
            if(camera.thirdPerson && camera.opacity>.95f){
                auto sight=kix::Facing::lens(heading,camera.eye.x-p.x,camera.eye.y-p.y,
                    camera.eye.z-p.z-kix::player::pupilHeight,kix::player::pupilForward);
                pose.eyeYaw=sight.yaw;
                pose.eyePitch=sight.pitch;
                pose.facingLens=sight.visible;
            }
            avatar.prepare(cmd,pose);
        }
#endif
        if(inspect&&!sun&&!probe)pass.visibilityResultBuffer=visibility;
        id<MTLRenderCommandEncoder> enc=[cmd renderCommandEncoderWithDescriptor:pass];
        enc.label=sun?@"Sun":mirror?@"Polished floor":@"Terminal";
        [enc setVertexBuffer:vertices offset:0 atIndex:0];
        [enc setVertexBytes:&cam length:sizeof(cam) atIndex:1];
        if(!sun){
            [enc setVertexBuffer:edges offset:0 atIndex:4];
            [enc setVertexBuffer:uvTable offset:0 atIndex:5];
            [enc setVertexBytes:flight.pose.data() length:sizeof(flight.pose) atIndex:6];
            [enc setFragmentTexture:panels atIndex:12];
            [enc setFragmentTexture:solar atIndex:13];
            [enc setFragmentTexture:apronLight atIndex:30];
            [enc setFragmentTexture:flightDepth atIndex:0];
            [enc setFragmentBytes:casters.data() length:sizeof(casters) atIndex:4];
            [enc setFragmentBytes:flight.opacity.data() length:sizeof(flight.opacity) atIndex:5];
            [enc setFragmentBytes:&cam length:sizeof(cam) atIndex:1];
            atlas.bind(enc,14);
            [enc setFragmentTexture:(cam.site.z>0.f?siteShade:shadeMap) atIndex:1];
            [enc setFragmentTexture:irradiance atIndex:3];
            [enc setFragmentTexture:finishMap atIndex:4];
            [enc setFragmentTexture:ground atIndex:5];
            [enc setFragmentTexture:wideShade atIndex:6];
            [enc setFragmentTexture:skyMap atIndex:7];
            [enc setFragmentBytes:rooms length:sizeof(rooms) atIndex:3];
            [enc setFragmentTexture:probe?emptyCube:localLight atIndex:8];
            [enc setFragmentTexture:moment atIndex:9];
            [enc setFragmentTexture:canopy atIndex:10];
            [enc setFragmentTexture:materials atIndex:11];
            [enc setFragmentTexture:mirror||cam.flags.y==0?stub:reflection atIndex:2];
        }
        Visibility vis(cam);
        if(mirror&&scissorMirror){
            // The inverted reflection camera samples from the top of the
            // image down to its horizon. Leave room for the widest blur tap.
            float horizon=.5f+.5f*cam.forward.y/(std::max(.0001f,cam.up.y)*cam.up.w);
            NSUInteger h=NSUInteger(std::min(double(dst.height),std::ceil(double(dst.height)*std::max(0.f,horizon))+64.));
            [enc setScissorRect:MTLScissorRect{0,0,dst.width,h}];
        }
        const bool tower=world.inTower()&&!sun&&!probe;
        auto nearby=spatial.select(cam.eye.xyz,mirror,sun||!useSpatial||tower);
        auto visible=[&](const Surface& g){
            if(tower || !useZoneCull)return true;
            if(world.pose.y>80 && world.pose.z< -6. && (g.hallCeiling||g.landInterior))return false;
            if(world.pose.y<9 && (g.airInterior||g.apron) && std::abs(world.pose.x)<130)return false;
            return !(world.pose.y<-75 && world.pose.z< -10 && g.hallCeiling);
        };
        Occlusion reject;
        if(!sun&&!probe&&!occlusion.empty())
            reject.select(occlusion,vis,[&](size_t g){return visible(surfaces[g]);},cam.floor.x,mirror);
        if(active.z>0 && !mirror && !sun && !probe){
            // Cull against a slightly wider box than the raster scissor.
            [enc setScissorRect:crop(dst,guard)];
            V4 limits=active+cam.floor.zwzw*V4{-1,-1,1,1}*(guard+4);
            V4 margin=simd_min(1.f,(limits-.5f)*V4{-2,-2,2,2});
            vis.planes[1]=vis.front*(cam.right.w*margin.x)+cam.right.xyz;
            vis.planes[2]=vis.front*(cam.right.w*margin.z)-cam.right.xyz;
            vis.planes[3]=vis.front*(cam.up.w*margin.w)+cam.up.xyz;
            vis.planes[4]=vis.front*(cam.up.w*margin.y)-cam.up.xyz;
        }
        // Query complete travel envelopes only for step installations
        // actually submitted in this pass. The mirror has its own clip,
        // range and interior set. Aircraft may enter later, so retain all.
        struct Sweep { size_t begin,end; };
        std::vector<Sweep> sweeps;
        auto include=[&](size_t start,size_t count){
            if(!sweeps.empty() && sweeps.back().end==start)sweeps.back().end+=count;
            else sweeps.push_back({start,start+count});
        };
        uint32_t motionGroup=0;
        if(!sun)[enc setVertexBytes:&motionGroup length:sizeof(motionGroup) atIndex:7];
        for(int layer=0;layer<=(showGlass&&!sun&&!mirror&&!probe);layer++){
            [enc setRenderPipelineState:sun?shadow:ms?(layer?msGlass:msSolid):(layer?glass:opaque)];
            [enc setDepthStencilState:sun?sunZ:layer?glassZ:solidZ];
            bool movingBatch=false;
            for(auto& g:surfaces){
                if(face>=60 && g.aircraft)continue;
                if(g.glass!=layer || (g.overlook&&!tower&&!(sun&&cam.flags.w>1.5f)))continue;
                if((sun||probe)&&(g.train>=0||g.lift>=0))continue;
                if(g.traffic>=0 && (sun||probe||mirror||!(flight.visible&(1u<<g.traffic))))continue;
                // Decks and opaque transition walls delimit the two level-2 wings.
                // Keep the connecting flight and its walls visible on either side.
                if(!sun && !visible(g))continue;
                std::array<V4,240> placements;
                unsigned count=0;
                uint32_t first=g.first,n=g.count;
                auto submit=[&]{
                    if(!count)return;
                    if(ms && motionGroup!=MotionTable::id(g)){
                        motionGroup=MotionTable::id(g);
                        [enc setVertexBytes:&motionGroup length:sizeof(motionGroup) atIndex:7];
                    }
                    if((g.traffic>=0)!=movingBatch){
                        movingBatch=g.traffic>=0;
                        [enc setRenderPipelineState:movingBatch?(ms?msMoving:moving):(ms?msSolid:opaque)];
                    }
                    [enc setVertexBytes:placements.data() length:count*sizeof(V4) atIndex:2];
                    [enc drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:n indexType:g.indexType
                        indexBuffer:indices indexBufferOffset:g.offset(first) instanceCount:count baseVertex:g.base baseInstance:0];
                    triangles+=count*n/3;
                    count=0;
                    draws++;
                };
                for(auto i:nearby.instances(size_t(&g-surfaces.data()))){
                    const auto& item=g.instances[i];
                    V4 placement=item.offset;
                    if(unsigned id=MotionTable::id(g))placement.xyz+=MotionTable::shift(world,id,landings);
                    if(g.traffic>=0){
                        const auto& matrix=flight.pose[g.traffic];
                        auto center=matrix.point(g.center),extent=matrix.extent(g.extent);
                        if(!vis.sees(center,extent,14000.f))continue;
                        if(reject.hides(center,extent)){rejected++;continue;}
                        // Reserved indices just above the no-chart sentinel.
                        placement={0,0,0,std::bit_cast<float>(INT32_MIN+1+g.traffic)};
                        placements[count++]=placement;
                        continue;
                    }
                    V center=g.center+placement.xyz;
                    if(sun){
                        if(cam.flags.w==0 && (abs(center.x)-g.extent.x>165||abs(center.z)-g.extent.z>165))continue;
                        if(cam.flags.w>1.5f && cam.site.z<islands.z){
                            // Bound the entire translated box, including high
                            // casters whose footprint lies outside the crop.
                            if(std::abs(center.x-.51f*center.y-cam.site.x)>cam.site.z+g.extent.x+.51f*g.extent.y+.25f ||
                               std::abs(center.z-.32f*center.y-cam.site.y)>cam.site.w+g.extent.z+.32f*g.extent.y+.25f)continue;
                        }
                    }else{
                        if(mirror&&center.y+g.extent.y<cam.floor.x)continue;
                        float range=mirror?std::min(72.f,placement.w):placement.w;
                        if(tower&&g.exterior)range=std::max(range,2300.f);
                        if(!vis.sees(center,g.extent,range))continue;
                        // Keep instanced glazing in its original batches. A different
                        // batch can move the last few bits of tile colour feedback.
                        if((!g.glass||g.instances.size()==1)&&reject.hides(center,g.extent)){rejected++;continue;}
                    }
                    if(inspect&&g.sweepCount&&!sun&&!probe)
                        include(g.sweepStart+i*g.sweepCount,g.sweepCount);
                    placement.w=std::bit_cast<float>(item.chart);
                    auto add=[&](uint32_t start,uint32_t size){
                        if(first!=start||n!=size){submit();first=start;n=size;}
                        placements[count++]=placement;
                        if(count==placements.size())submit();
                    };
                    if(ms&&!g.pieces.empty()){
                        // The far edge needs the largest world-space jitter margin.
                        const float depth=simd_dot(cam.forward.xyz,center-cam.eye.xyz)
                                         +simd_dot(simd_abs(cam.forward.xyz),g.extent);
                        const float pad=.01f+std::max(0.f,depth)*std::max(
                            std::abs(2*cam.jitter.x*cam.right.w),std::abs(2*cam.jitter.y*cam.up.w));
                        uint32_t start=0,end=0;
                        for(const auto& p:g.pieces){
                            V c=p.center+placement.xyz,h=p.extent+pad;
                            if(mirror&&c.y+h.y<cam.floor.x)continue;
                            if(!vis.sees(c,h,INFINITY)||reject.hides(c,h))continue;
                            // Bridge short gaps to avoid a Metal call per piece.
                            if(!end||p.start-end>=6*Surface::block){
                                if(end)add(g.first+start,end-start);
                                start=p.start;
                            }
                            end=p.start+p.count;
                        }
                        if(end)add(g.first+start,end-start);
                        continue;
                    }
                    if(g.farCount){
                        // Shared normals and lighting. Switch index lists only if
                        // the chord error projects to less than half a pixel,
                        // even at the closest depth of the entire instance.
                        float depth=simd_dot(cam.forward.xyz,center-cam.eye.xyz)
                                   -simd_dot(simd_abs(cam.forward.xyz),g.extent);
                        bool reduce=sun||g.chord<depth*cam.up.w*cam.floor.w;
                        if(reduce){add(g.farFirst,g.farCount);continue;}
                    }
                    add(g.first,g.count);
                }
                submit();
            }
            if(!layer && !sun){
                // Probe against the terminal, before a raised hand can hide a tread.
                if(inspect&&!probe&&(!mirror||!sweeps.empty())){
                    if(!mirror)include(treadCount,motionCount-treadCount);
                    [enc setRenderPipelineState:ms?probeMS:probeSingle];
                    [enc setDepthStencilState:glassZ];
                    [enc setCullMode:MTLCullModeNone];
                    size_t index=1+2*(quietFrames-probeBegin)+size_t(mirror);
                    [enc setVisibilityResultMode:MTLVisibilityResultModeBoolean offset:index*sizeof(uint64_t)];
                    for(auto [first,last]:sweeps){
                        [enc setVertexBuffer:hulls offset:first*sizeof(ArtArea) atIndex:0];
                        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:36 instanceCount:last-first];
                        draws++;
                        triangles+=12*(last-first);
                    }
                    [enc setVisibilityResultMode:MTLVisibilityResultModeDisabled offset:0];
                    [enc setVertexBuffer:vertices offset:0 atIndex:0];
                }
#if !KIX_FIRST_PERSON_ONLY
                if(drawPlayer){
                    auto stats=avatar.draw(enc,pose,ms);
                    draws+=stats.draws;
                    triangles+=stats.triangles;
                }
#endif
                [enc setRenderPipelineState:ms?msSky:sky];
                [enc setDepthStencilState:skyZ];
                [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
            }
        }
        [enc endEncoding];
    }
    // The shared command queue orders this write before both colour passes,
    // and after any older frame still reading a different region of siteShade.
    void ensureSite(id<MTLCommandBuffer> cmd,const World& w,Frame cam){
        if(cam.site.z<=0.f || simd_all(cam.site==cachedSite))return;
        cam.flags.w=2.f;
        cam.floor.y=0.f;
        pass(cmd,w,cam,nil,siteShade);
        cachedSite=cam.site;
    }
    void render(id<MTLCommandBuffer> cmd,const World& w,Frame cam,id<MTLTexture> output,
                int quality,int width,int height,bool retain){
        if(inspect){
            // Clear all view/mirror pairs once on this queue. The final
            // fence also covers phases where the mirror pass was skipped.
            if(quietFrames==probeBegin){
                auto clear=[cmd blitCommandEncoder];
                [clear fillBuffer:visibility range:NSMakeRange(0,visibility.length) value:0];
                [clear endEncoding];
            }
            probeCmd=cmd;
        }
        if(quality>0 && sampleCount>1){
            cam.flags.w=1.f;
            motion.update(flight,cam,prior,w,landings);
        }
        ensureSite(cmd,w,cam);
        projectTraffic(cmd,w,cam);
        // No level floor can reflect into the lens when the view only sees above
        // the horizon, or when the camera is midway along a sloping conveyor.
        bool level=std::abs(w.pose.z)<.12 || std::abs(w.pose.z+4.8)<.12 || std::abs(w.pose.z+11.7)<.12 ||
                   std::abs(w.pose.z+5)<.12 || std::abs(w.pose.z+18.6)<.12;
        if(!level || camera.pitch>=atan(cam.up.w))cam.flags.y=0;
        if(cam.flags.y>0 && active.z==0){
            Frame mirror=frame(w,width,height,true,quality,&camera);
            mirror.forward.y*=-1;
            mirror.up.x*=-1;
            mirror.up.z*=-1;
            pass(cmd,w,mirror,reflection,reflDepth);
            if(reflection.mipmapLevelCount>1){
                auto blit=[cmd blitCommandEncoder];
                [blit generateMipmapsForTexture:reflection];
                [blit endEncoding];
            }
        }
        pass(cmd,w,cam,color,depth);
        // The outer history is already exposed. Meter only on a full HDR frame.
        if(active.z==0){
            auto meter=[cmd computeCommandEncoder];
            meter.label=@"Eye adaptation";
            [meter setComputePipelineState:photometer];
            [meter setTexture:color atIndex:0];
            [meter setBuffer:exposure offset:0 atIndex:0];
            [meter setBytes:&cam length:sizeof(cam) atIndex:1];
            [meter dispatchThreadgroups:MTLSizeMake(1,1,1) threadsPerThreadgroup:MTLSizeMake(512,1,1)];
            [meter endEncoding];
        }
        auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
        auto c=pass.colorAttachments[0];
        c.texture=glow;
        c.loadAction=MTLLoadActionDontCare;c.storeAction=MTLStoreActionStore;
        auto haze=[cmd renderCommandEncoderWithDescriptor:pass];
        if(active.z>0)[haze setScissorRect:crop(glow,38)];
        [haze setRenderPipelineState:glare];
        [haze setFragmentTexture:color atIndex:0];
        [haze setFragmentBytes:&cam length:sizeof(cam) atIndex:1];
        [haze drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [haze endEncoding];
        c.texture=smoothGlow;
        auto soft=[cmd renderCommandEncoderWithDescriptor:pass];
        if(active.z>0)[soft setScissorRect:crop(smoothGlow,8)];
        [soft setRenderPipelineState:diffuseBloom];
        [soft setFragmentTexture:glow atIndex:0];
        [soft setFragmentBytes:&cam length:sizeof(cam) atIndex:1];
        [soft drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [soft endEncoding];
        c.texture=output;c.loadAction=MTLLoadActionDontCare;c.storeAction=MTLStoreActionStore;
        pass.colorAttachments[1].texture=past[phase%2];
        pass.colorAttachments[1].loadAction=MTLLoadActionDontCare;
        pass.colorAttachments[1].storeAction=MTLStoreActionStore;
        auto enc=[cmd renderCommandEncoderWithDescriptor:pass];
        enc.label=@"Ambient and temporal AA";
        [enc setRenderPipelineState:resolve];
        // Suppress old, lower-detail paint only where incoming artwork changes
        // the image. Preserve accumulated subpixel coverage across the floor.
        if(cam.flags.x>0 && cam.flags.w>0 && (lastBanks&~displayed))cam.flags.w=2.f;
        // Once the eye has adapted, store the exact display colour in the
        // unused half of the history pair. Keep the other half untouched.
        if(retain){
            cam.flags.y=2;
            resting=true;
        }
        displayed=lastBanks;
        [enc setFragmentBytes:&cam length:sizeof(cam) atIndex:1];
        [enc setFragmentBytes:&active length:sizeof(active) atIndex:5];
        [enc setFragmentBuffer:exposure offset:0 atIndex:3];
        [enc setFragmentTexture:color atIndex:0];
        [enc setFragmentTexture:depth atIndex:1];
        [enc setFragmentTexture:smoothGlow atIndex:2];
        [enc setFragmentTexture:past[(phase+1)%2] atIndex:3];
        [enc setFragmentTexture:tags[phase%2] atIndex:4];
        [enc setFragmentTexture:tags[(phase+1)%2] atIndex:5];
        [enc setFragmentBytes:motion.old.data() length:sizeof(motion.old) atIndex:4];
        [enc setFragmentBytes:&prior length:sizeof(Frame) atIndex:2];
        if(!resting){prior=cam;++phase;}
        [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
        [enc endEncoding];
    }
    void collectPaths(const World& w,const std::vector<ArtArea>& steps){
        using T=kix::Traffic;
        // A wholly ground-level segment cannot contain retracted wheels.
        // Bound the actual model height and longitudinal reach even at
        // full pitch (13 deg). Three extra metres cover gear pivot lift
        // and the 1/8-second interval at rotation or touchdown.
        float groundHeight=0;
        for(auto i:trafficGroups){
            const auto& part=surfaces[i];
            groundHeight=std::max(groundHeight,part.center.y+part.extent.y+
                                .23f*(std::abs(part.center.z)+part.extent.z)+3.f);
        }
        auto boxes=steps;
        treadCount=boxes.size();
        // Project the entire flight envelope even while all aircraft are
        // behind the camera. Each 0.25 s sample covers a half interval at
        // <105 m/s plus the most distant point from the main gear.
        for(unsigned jet=0;jet<T::count;jet++){
            V low{INFINITY,INFINITY,INFINITY},high=-low;
            for(int i=0;i<=int(T::loop*4);i++){
                auto at=T::at(w.traffic.jets[jet],T::landing(jet),T::firstPhase(jet)+i*.25);
                if(at.visible){
                    V p{float(at.x),float(T::ground+at.agl),-float(at.y)};
                    low=simd_min(low,p);high=simd_max(high,p);
                }
                if((i%32==0||i==int(T::loop*4)) && high.x>=low.x){
                    V margin{76,76,76};
                    if(high.y==float(T::ground) && groundHeight>0)margin.y=groundHeight;
                    boxes.push_back({(low+high)*.5f,(high-low)*.5f+margin});
                    low={INFINITY,INFINITY,INFINITY};high=-low;
                }
            }
        }
        motionCount=boxes.size();
        hulls=[device newBufferWithBytes:boxes.data() length:boxes.size()*sizeof(ArtArea)
                              options:MTLResourceStorageModeShared];
        visibility=[device newBufferWithLength:(1+2*probePhases)*sizeof(uint64_t) options:MTLResourceStorageModeShared];
        allowRest=hulls && visibility && motionCount>treadCount;
    }
    void prime(World& w){
        // Cache the sun maps and captures once. No geometry rasterization for
        // those two effects on subsequent frames, even when warping between areas.
        constexpr int size=256;
        auto cube=[&](int n,int width){
            auto desc=[MTLTextureDescriptor textureCubeDescriptorWithPixelFormat:MTLPixelFormatRG11B10Float
                                                                      size:width mipmapped:width>1];
            desc.textureType=MTLTextureTypeCubeArray;
            desc.arrayLength=n;
            desc.storageMode=MTLStorageModePrivate;
            desc.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
            auto t=[device newTextureWithDescriptor:desc];
            check(t!=nil,nil,"Reflection array unavailable");
            return t;
        };
        localLight=cube(int(std::size(rooms)),size);
        emptyCube=cube(1,1);
        auto z=target(device,size,size,true);
        Frame cam=frame(w,size,size,false,0);
        auto b=[queue commandBuffer];
        auto filter=[b blitCommandEncoder];
        [filter generateMipmapsForTexture:materials];
        [filter generateMipmapsForTexture:canopy];
        [filter generateMipmapsForTexture:apronLight];
        [filter endEncoding];
        pass(b,w,cam,nil,shadeMap);
        cam.flags.w=1;
        pass(b,w,cam,nil,wideShade);
        cam.site=islands;
        ensureSite(b,w,cam);
        V fronts[]={{1,0,0},{-1,0,0},{0,1,0},{0,-1,0},{0,0,1},{0,0,-1}};
        V rights[]={{0,0,-1},{0,0,1},{1,0,0},{1,0,0},{1,0,0},{-1,0,0}};
        V ups[]={{0,1,0},{0,1,0},{0,0,-1},{0,0,1},{0,1,0},{0,1,0}};
        int face=0;
        for(const auto& r:rooms){
            w.pose={r.eye.x,-r.eye.z,r.eye.y-1.65,0,0};
            cam=frame(w,size,size,false,0);
            ensureSite(b,w,cam);
            for(int i=0;i<6;i++){
                cam.forward=row(fronts[i],.068f);
                cam.right=row(rights[i],1);
                cam.up=row(ups[i],1);
                pass(b,w,cam,localLight,z,face++);
            }
        }
        auto mip=[b blitCommandEncoder];
        [mip generateMipmapsForTexture:localLight];
        [mip endEncoding];
        [b commit];
        [b waitUntilCompleted];
        check(!b.error,b.error,"Metal lighting preparation failed");
    }
};

Renderer::Renderer(id<MTLDevice> device, NSDictionary* scene):s(std::make_unique<State>(device,scene)){}
void Renderer::resetHistory(){s->phase=0;}
bool Renderer::prepare(const World& w,bool trim){
    s->stream(w);
    if(trim)s->atlas.trim();
    return !(s->atlas.pending()|s->atlas.failed());
}
// Offscreen test readback. Never used by the interactive render loop.
static id<MTLBuffer> readback(id<MTLTexture> source,id<MTLCommandQueue> queue,NSUInteger& stride){
    NSUInteger w=source.width,h=source.height;
    stride=(stride+255)&~NSUInteger(255);
    auto staging=[source.device newBufferWithLength:stride*h options:MTLResourceStorageModeShared];
    check(staging!=nil,nil,"Cannot allocate readback buffer");
    auto cmd=[queue commandBuffer];
    auto blit=[cmd blitCommandEncoder];
    [blit copyFromTexture:source sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
               sourceSize:MTLSizeMake(w,h,1) toBuffer:staging destinationOffset:0
    destinationBytesPerRow:stride destinationBytesPerImage:stride*h];
    [blit endEncoding];
    [cmd commit];[cmd waitUntilCompleted];
    check(cmd.status==MTLCommandBufferStatusCompleted,cmd.error,"Capture readback failed");
    return staging;
}
NSData *Renderer::motionLabels(int& w,int& h) const {
    if(!s->phase || !quality || s->sampleCount<=1)return nil;
    id<MTLTexture> source=s->tags[(s->phase+1)%2];
    w=int(source.width); h=int(source.height);
    NSUInteger stride=w;
    auto staging=readback(source,s->queue,stride);
    NSMutableData *values=[NSMutableData dataWithLength:source.width*h];
    auto dst=static_cast<unsigned char *>(values.mutableBytes);
    auto src=static_cast<const unsigned char *>(staging.contents);
    for(int y=0;y<h;y++)memcpy(dst+size_t(y)*w,src+size_t(y)*stride,w);
    return values;
}
NSData *Renderer::floorMask(int width,int height) const {
    // Include lower levels seen through atrium balustrades. No replacement
    // shader or second draw: recover height from the frame under test.
    const auto& c=s->prior;
    const int w=int(s->depth.width),h=int(s->depth.height);
    NSUInteger stride=w*sizeof(float);
    auto staging=readback(s->depth,s->queue,stride);
    NSMutableData *values=[NSMutableData dataWithLength:size_t(width)*height];
    auto dst=static_cast<uint8_t*>(values.mutableBytes);
    for(int y=0;y<height;y++){
        int j=int((y+.5)*h/height);
        auto row=reinterpret_cast<const float*>(static_cast<const uint8_t*>(staging.contents)+stride*j);
        float dy=c.forward.y+c.up.y*c.up.w*(1.f+2.f*c.jitter.y-(2*j+1.f)/h);
        for(int x=0;x<width;x++){
            float z=row[int((x+.5)*w/width)];
            float level=c.eye.y+dy*c.forward.w/std::max(z,1e-6f);
            bool floor=std::abs(level-c.floor.x)<.021f;
            for(float h:{-18.6f,-11.7f,-5.f,-4.8f,0.f})floor|=std::abs(level-h)<.021f;
            *dst++=z>0.f&&floor?255:0;
        }
    }
    return values;
}
void Renderer::finish(){
    auto b=[s->queue commandBuffer];
    [b commit];[b waitUntilCompleted];
}
void Renderer::report(){
    if(s->metrics->trace)printf("Converged frames reused %zu\n",s->reused);
    s->metrics->summary();
}
Renderer::~Renderer(){
    // Regular command buffers retain their own Metal resources. Completion
    // and presentation blocks own Metrics, never State. Do not drain the GPU
    // on the interactive AppKit termination path.
    if([NSProcessInfo.processInfo.arguments containsObject:@"--playtest"]){
        finish();
        report();
    }
}

id<MTLCommandBuffer> Renderer::draw(const World& w,id<MTLTexture> output,id<CAMetalDrawable> present,double frameStart,double drawableWait){
    double start=frameStart>0?frameStart:CACurrentMediaTime();
    float scale=quality==2?1:quality==1?.75f:.55f;
    int width=std::max(1,int(output.width*scale)),height=std::max(1,int(output.height*scale));
    bool resized=s->color.width!=NSUInteger(width)||s->color.height!=NSUInteger(height);
    s->stream(w);
    s->flight.update(w.traffic,w.clock);
    s->resize(width,height);
    s->history(int(output.width),int(output.height));
    if(resized)s->phase=0;
    auto cmd=[s->queue commandBuffer];
    s->draws=s->triangles=s->rejected=0;
#if !KIX_FIRST_PERSON_ONLY
    // Navigation, prompts, audio and map use the traveller's feet. Only
    // visibility, floor reflection and the view transform use the boom.
    const bool toggle=s->previousThird!=w.thirdPerson || s->previousShow!=w.showPlayer;
    s->previousThird=w.thirdPerson;
    s->previousShow=w.showPlayer;
    s->camera=s->boom.update(w,w.showPlayer && w.thirdPerson,double(width)/height,!s->phase || toggle);
    if(toggle)s->phase=0;
#else
    s->camera={w.eye(),w.pose.yaw,w.pose.pitch};
#endif
    Frame cam=frame(w,width,height,false,quality,&s->camera);
    static constexpr float pattern[][2]={{0,-.16667f},{-.25f,.16667f},{.25f,-.38889f},{-.375f,-.05556f},
                                        {.125f,.27778f},{-.125f,-.27778f},{.375f,.05556f},{-.4375f,.38889f}};
    if(s->phase && simd_all(cam.site==s->prior.site) && simd_distance(cam.eye.xyz,s->prior.eye.xyz)<.85f &&
       std::abs(cam.up.w-s->prior.up.w)<.00001f && simd_dot(cam.forward.xyz,s->prior.forward.xyz)>.8f){
        if(quality>0){
            cam.flags.x=w.follow>=0?.32f:.805f;
            cam.jitter={pattern[s->phase%8][0]/width,pattern[s->phase%8][1]/height,0,0};
        }
        cam.jitter.z=std::clamp(cam.eye.w-s->prior.eye.w,0.f,.10f);
    }else cam.jitter.z=-1;
#if !KIX_FIRST_PERSON_ONLY
    if(w.showPlayer && s->sampleCount==1 && (s->camera.thirdPerson||w.pose.pitch<-.15)){
        cam.flags.x=0;
        cam.jitter.xy=simd_float2{};
    }
#endif
    cam.jitter.w=exposureBias;
    bool retain=s->still(w,cam);
    if(s->resting)s->replay(cmd,output);
    else s->render(cmd,w,cam,output,quality,width,height,retain);
    auto metrics=s->metrics;
    size_t serial=metrics->record(start,drawableWait);
    if(metrics->trace && !serial)
        printf("Renderer %s, output %lux%lu, internal %dx%d, MSAA %u, mirror %lux%lu, fixed scale %.2f\n",
               s->device.name.UTF8String,(unsigned long)output.width,(unsigned long)output.height,width,height,quality?s->sampleCount:1,
               (unsigned long)s->reflection.width,(unsigned long)s->reflection.height,scale);
    const std::string zone=metrics->trace?w.location():std::string{};
    [cmd addCompletedHandler:^(id<MTLCommandBuffer> b){
        if(b.error)NSLog(@"Metal: %@",b.error);
        metrics->done(b.GPUStartTime,b.GPUEndTime,zone,serial);
    }];
    if(present){
        [present addPresentedHandler:^(id<MTLDrawable> d){metrics->presented(d.presentedTime,serial);}];
        if(metrics->immediate)[cmd presentDrawable:present];
        else {
            // Pace from the start of this 60 Hz frame request.
            // Include the drawable wait so a late swap-chain slot cannot
            // shift the entire sequence back by another refresh.
            const double requested = start - drawableWait;
            [cmd presentDrawable:present atTime:requested + 1.25 / 60.];
        }
    }
    [cmd commit];
    double cpu=(CACurrentMediaTime()-start)*1000;
    std::lock_guard guard(metrics->lock);
    if(metrics->trace){
        metrics->cpu.push_back(cpu);
        metrics->memory=std::max<uint64_t>(metrics->memory,s->device.currentAllocatedSize);
    }
    stats={float(metrics->lastGPU),float(stats.cpuMS*.94+cpu*.06),float(metrics->rate),width,height,s->draws,s->triangles,s->rejected};
    return cmd;
}
