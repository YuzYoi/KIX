// CPU-only. The fixture reader uses the same Foundation number conversion as Renderer.
// xcrun clang++ -O3 -std=c++20 -I Source -x objective-c++ -fobjc-arc Tests/Spatial.cpp -framework Foundation -o /tmp/kix-spatial
// /tmp/kix-spatial Assets/Cooked/KIX.json
#import <Foundation/Foundation.h>
#include "Renderer/Spatial.hpp"
#include <chrono>
#include <cstdio>
#include <random>
#include <string>

namespace {
using V=simd_float3;
using Clock=std::chrono::steady_clock;
struct Placement { simd_float4 offset; int chart; };
struct Surface {
    V center{},extent{};
    bool moving=false,glass=false;
    unsigned mask=0;
    std::vector<Placement> instances;
};
struct Pose { float x,y,z,yaw,pitch; };
struct Scene {
    std::vector<Surface> groups;
    std::vector<Pose> spots;
    size_t count=0;
};
constexpr auto dynamic=[](const Surface& s){return s.moving;};
void require(bool ok,const char* message){
    if(!ok)throw std::runtime_error(message);
}
Scene load(const char* file){
    auto data=[NSData dataWithContentsOfFile:[NSString stringWithUTF8String:file]];
    require(data!=nil,"Missing KIX.json");
    NSDictionary* d=[NSJSONSerialization JSONObjectWithData:data options:0 error:nil];
    Scene scene;
    auto vec=[](NSArray* a){return V{[a[0] floatValue],[a[1] floatValue],[a[2] floatValue]};};
    for(NSDictionary* g in d[@"surfaces"]){
        Surface s;
        const V a=vec(g[@"lo"]),b=vec(g[@"hi"]);
        s.center=(a+b)*.5f;
        s.extent=(b-a)*.5f;
        s.glass=[g[@"glass"] boolValue];
        NSString* k=g[@"name"];
        s.moving=[k hasPrefix:@"train_"] || [k hasPrefix:@"lift."] || [k hasPrefix:@"traffic."];
        if([k hasPrefix:@"station."] && ![k isEqual:@"station.site"] && ![k isEqual:@"station.skygate"])s.mask|=1;
        if([k hasPrefix:@"air_"] || [k hasPrefix:@"wing."] || [k hasPrefix:@"retail."] || [k hasPrefix:@"island.apron."] || [k hasPrefix:@"fleet."])s.mask|=2;
        if([k hasPrefix:@"dep."] || [k hasPrefix:@"Bearing "] || [k hasPrefix:@"Zone "] ||
           [k isEqual:@"Main truss"] || [k isEqual:@"Silk diffusers"] || [k isEqual:@"Queue belts"] ||
           [k isEqual:@"Check-in island"] || [k isEqual:@"Kinetic pennants"])s.mask|=4;
        for(NSArray* p in g[@"instances"]){
            s.instances.push_back({simd_make_float4(vec(p),[p[3] floatValue]),int(++scene.count)});
        }
        scene.groups.push_back(std::move(s));
    }
    constexpr float deg=M_PI/180.;
    for(NSArray* p in d[@"spots"])scene.spots.push_back({[p[2] floatValue],[p[3] floatValue],
        [p[4] floatValue],[p[5] floatValue]*deg,[p[6] floatValue]*deg});
    require(scene.count && !scene.spots.empty(),"Incomplete spatial fixture");
    return scene;
}

// The brute-force reference never consults an index, including for visibility
// of moving objects, glass, the reflected floor and the elevated camera.
struct Camera {
    V eye,planes[5];
    unsigned mask=0;
    float floor;
    bool mirror,extended;
    Camera(Pose p,bool reflected=false,bool tower=false,float aspect=1.54f):
        floor(p.z),mirror(reflected),extended(tower){
        const float s=std::sin(p.yaw),c=std::cos(p.yaw),a=std::sin(p.pitch),b=std::cos(p.pitch);
        eye={p.x,p.z+(mirror?-1.65f:1.65f),-p.y};
        const float t=aspect<1.3f?std::min(.92f,.67f*1.3f/aspect):.67f;
        V front={s*b,a,-c*b},right={c,0,s},up={-s*a,b,c*a};
        // Renderer::draw reflects the vertical basis after building the frame.
        if(mirror){front.y*=-1;up.x*=-1;up.z*=-1;}
        planes[0]=front;
        planes[1]=front*(t*aspect)+right;
        planes[2]=front*(t*aspect)-right;
        planes[3]=front*t+up;
        planes[4]=front*t-up;
        if(p.y>80 && p.z< -6)mask|=5;
        if(p.y<9 && std::abs(p.x)<130)mask|=2;
        if(p.y< -75 && p.z< -10)mask|=4;
    }
    bool inRange(V d,V e,float r) const {
        if(extended)r=std::max(r,2048.f); // deliberately exceed every terminal-scale cutoff
        if(mirror)r=std::min(72.f,r);
        V n=simd_max(simd_abs(d)-e,0.f);
        return !(simd_length_squared(n)>r*r);
    }
    bool sees(V center,V e,float r) const {
        if(mirror && center.y+e.y<floor)return false;
        V d=center-eye;
        if(!inRange(d,e,r))return false;
        for(auto p:planes)if(simd_dot(d,p)+simd_dot(e,simd_abs(p))<-.1f)return false;
        return true;
    }
};

template<bool indexed>
uint64_t draw(const Scene& scene,kix::Spatial& index,const Camera& cam){
    auto view=index.select(cam.eye,cam.mirror,!indexed || cam.extended);
    uint64_t hash=0;
    for(int layer=0;layer<=!cam.mirror;layer++){
        for(size_t g=0;g<scene.groups.size();g++){
            auto& s=scene.groups[g];
            if(s.glass!=layer || (s.mask&cam.mask))continue;
            auto visit=[&](const Placement& p){
                if(cam.sees(s.center+p.offset.xyz,s.extent,p.offset.w))hash=hash*65599+p.chart;
            };
            if constexpr(indexed){
                for(auto i:view.instances(g))visit(s.instances[i]);
            }else{
                for(auto& p:s.instances)visit(p);
            }
        }
    }
    return hash;
}

struct Audit {
    std::vector<uint64_t> prefetch;
    size_t views=0,transitions=0,checks=0;
    size_t check(const Scene& scene,kix::Spatial& index,const Camera& cam) {
        const auto v=index.select(cam.eye,cam.mirror,cam.extended);
        ++views;
        transitions+=v.changed;
        prefetch.clear();
        v.eachStatic([&](uint32_t g,uint32_t i){prefetch.push_back((uint64_t(g)<<32)|i);});
        size_t candidates=0,read=0;
        for(size_t g=0;g<scene.groups.size();g++){
            const auto& s=scene.groups[g];
            const auto row=v.instances(g);
            size_t j=0;
            for(size_t i=0;i<s.instances.size();i++){
                ++checks;
                auto p=s.instances[i].offset;
                if(j<row.size() && row[j]==i){
                    if(!s.moving){
                        require(read<prefetch.size() && prefetch[read++]==((uint64_t(g)<<32)|i),
                                "Static prefetch order disagrees with drawing");
                    }
                    ++j;
                }else if(s.moving || cam.extended || cam.inRange(s.center+p.xyz-cam.eye,s.extent,p.w)){
                    std::fprintf(stderr,"miss: view %zu eye=(%g,%g,%g), group=%zu instance=%zu mirror=%d\n",
                                 views,cam.eye.x,cam.eye.y,cam.eye.z,g,i,cam.mirror);
                    throw std::runtime_error("False negative in conservative distance query");
                }
            }
            require(j==row.size(),"Out-of-order or duplicate instance");
            candidates+=j;
        }
        require(read==prefetch.size(),"Unexpected prefetch candidate");
        require(draw<false>(scene,index,cam)==draw<true>(scene,index,cam),"Visibility or draw order changed");
        require(!index.select(cam.eye,cam.mirror,cam.extended).changed,"Repeated view invalidated the cache");
        return candidates;
    }
};


void edges(Audit& audit){
    kix::Spatial index;
    Scene fixture;
    index.build(fixture.groups,dynamic);
    Camera c({0,0,0,0,0});
    require(audit.check(fixture,index,c)==0,"Empty scene produced a candidate");
    for(int n:{1,0,63,64,65,434,0,1}){
        Surface s;
        s.moving=n==1;
        s.extent={.5f,.125f,.25f};
        for(int i=0;i<n;i++)s.instances.push_back({{float(i*16),0,0,i%2?71.5f:127.5f},int(++fixture.count)});
        fixture.groups.push_back(std::move(s));
        index.build(fixture.groups,dynamic);
        audit.check(fixture,index,c);
    }
    for(bool m:{false,true})for(float x:{-896.f,-128.f,-72.f,0.f,16.f,72.f,128.f,896.f,5000.f})
        for(float p:{std::nextafter(x,-INFINITY),x,std::nextafter(x,INFINITY)}){
            Camera edge({0,0,0,0,0},m);
            edge.eye={p,0,0};
            audit.check(fixture,index,edge);
        }
    c.eye={0,0,0};
    index.select(c.eye,false);
    require(!index.select({15.99f,3.99f,7.99f},false).changed,"Unnecessary cell change");
    require(index.select({16.f,0.f,0.f},false).changed,"Missed cell change");
    require(!index.select({-800.f,0.f,0.f},false,true).changed,"Bypass evicted normal view");
    index.select({-800.f,0.f,0.f},true);
    require(!index.select({16.f,0.f,0.f},false).changed,"Mirror evicted normal view");
    auto all=index.select({0,0,0},false,true);
    for(size_t i=0;i<fixture.groups.size();i++)
        require(all.instances(i).size()==fixture.groups[i].instances.size(),"Sun pass lost an instance");
}

void bench(const char* label,const Scene& s,kix::Spatial& index,Audit& audit,const std::vector<Camera>& path){
    size_t candidates=0,changes=audit.transitions;
    for(const auto& c:path)candidates+=audit.check(s,index,c);
    auto run=[&]<bool indexed>(){
        uint64_t sum=0;
        const auto begin=Clock::now();
        for(auto& c:path)sum+=draw<indexed>(s,index,c);
        return std::pair{std::chrono::duration<double,std::micro>(Clock::now()-begin).count()/path.size(),sum};
    };
    std::array<double,9> brute{},fast{};
    for(int i=0;i<10;i++){
        std::pair<double,uint64_t> a,b;
        if(i&1){a=run.operator()<false>();b=run.operator()<true>();}
        else {b=run.operator()<true>();a=run.operator()<false>();}
        require(a.second==b.second,"Benchmark visibility mismatch");
        if(i){brute[i-1]=a.first;fast[i-1]=b.first;}
    }
    std::sort(brute.begin(),brute.end());
    std::sort(fast.begin(),fast.end());
    double avg=double(candidates)/path.size();
    std::printf("%-16s views=%4zu cells=%4zu candidates=%7.1f (%5.1f%%) CPU median us/view %7.3f -> %7.3f (%+.1f%%)\n",
                label,path.size(),audit.transitions-changes,avg,100.*avg/s.count,brute[4],fast[4],100*(fast[4]/brute[4]-1));
}

void test(const Scene& scene){
    Audit audit;
    edges(audit);
    kix::Spatial index;
    const auto start=Clock::now();
    index.build(scene.groups,dynamic);
    const double buildMS=std::chrono::duration<double,std::milli>(Clock::now()-start).count();
    const size_t bytes=index.bytes();
    std::printf("Spatial: %zu groups, %zu instances, %zu spots, %zu bytes, %.3f ms build\n",
                scene.groups.size(),scene.count,scene.spots.size(),bytes,buildMS);
    std::vector<Camera> main,mirror,lift,stress,tower,probes;
    for(auto p:scene.spots){
        std::printf("Spot (%7.2f,%7.2f,%6.2f): main %zu mirror %zu\n",p.x,p.y,p.z,
                    audit.check(scene,index,Camera(p)),audit.check(scene,index,Camera(p,true)));
        for(int i=0;i<64;i++){
            p.yaw+=.09817477f;
            main.emplace_back(p);
            mirror.emplace_back(p,true);
        }
        for(float pitch:{-1.5707963f,0.f,1.5707963f})for(int yaw=0;yaw<4;yaw++){
            p.pitch=pitch;p.yaw=yaw*1.5707963f;
            probes.emplace_back(p,false,false,1.f);
        }
    }
    for(int i=0;i<=372;i++){
        Pose p{18.2f,-3.f,-18.6f+.05f*i,.04f*i,.1f};
        lift.emplace_back(p);
        lift.emplace_back(p,true);
    }
    for(int i=0;i<256;i++)tower.emplace_back(Pose{500,-150,60,.02454369f*i,-.5f},false,true);
    std::mt19937 rng(0x4b4958);
    auto between=[&](float low,float high){return std::uniform_real_distribution<float>(low,high)(rng);};
    for(int i=0;i<1024;i++){
        Pose p{between(-896,896),between(-128,128),between(-19,12),between(-3.14,3.14),between(-1.55,1.55)};
        stress.emplace_back(p,i&1,false,between(.6f,2.8f));
    }
    // T2 occupies the positive scene-Z side. Exercise both decks, both passes
    // and both sides of the old and proposed last-cell transitions.
    std::vector<Camera> t2, t2Mirror;
    for(int i=0;i<512;i++){
        Pose p{between(435,886),between(-1096,-818),i%5 ? -18.6f : -13.6f,between(-3.14,3.14),between(-1,1)};
        t2.emplace_back(p);
        t2Mirror.emplace_back(p,true);
    }
    for(float u:{128.f,768.f,816.f,880.f,960.f,1088.f,1152.f})
        for(float v:{std::nextafter(u,-INFINITY),u,std::nextafter(u,INFINITY)})
            for(bool m:{false,true})audit.check(scene,index,Camera({744.f,-v,-18.6f,0.f,0.f},m));
    bench("T2 main",scene,index,audit,t2);
    bench("T2 mirror",scene,index,audit,t2Mirror);
    bench("ordinary main",scene,index,audit,main);
    bench("ordinary mirror",scene,index,audit,mirror);
    bench("lift both",scene,index,audit,lift);
    bench("probe turns",scene,index,audit,probes);
    bench("tower bypass",scene,index,audit,tower);
    bench("random jumps",scene,index,audit,stress);
    for(auto& c:tower){c.extended=false;audit.check(scene,index,c);}
    for(float z:{-18.6f,-11.7f,-5.f,0.f,60.f})for(int x=-896;x<=896;x+=32)
        for(int y=-144;y<=144;y+=16)for(bool mirror:{false,true})
            audit.check(scene,index,Camera({float(x),float(y),z,between(-3,3),between(-1,1)},mirror));
    for(int i=0;i<1024;i++){
        Camera c({0,0,0,0,0},i&1);
        c.eye={between(-25000,25000),between(-500,500),between(-25000,25000)};
        audit.check(scene,index,c);
    }
    require(index.bytes()==bytes,"Query grew its backing storage");
    std::printf("Spatial: %zu views, %zu instance checks, no omissions, duplicates or order changes\n",
                audit.views,audit.checks);
}
}

int main(int argc,char** argv){@autoreleasepool{
    try{
        test(load(argc>1?argv[1]:"Assets/Cooked/KIX.json"));
        return 0;
    }catch(const std::exception& e){
        std::fprintf(stderr,"Spatial: %s\n",e.what());
        return 1;
    }
}}
