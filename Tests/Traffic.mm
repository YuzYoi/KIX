// CPU regression for the actual packed geometry and the Metal pose buffer.
// Pass the cooked directory. Runways.py separately checks tyre / pavement contact.
#import "World/World.hpp"
#include "Renderer/AirTransforms.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using T=kix::Traffic;
using kix::AirTransforms;
using kix::Rigid;
using V=simd_float3;
constexpr int hz=120,frames=int(T::loop*hz);
constexpr double dt=1./hz;
static_assert(T::slots==24 && T::count==6 && frames==73440);

// Persist enough context to replay the failed sample.
int flight=-1,part=0,tick=0;
double fold=-1;
void check(bool ok,const char* why){
    if(!ok)throw std::runtime_error(why);
}
struct Vertex { float x,y,z; uint8_t attributes[12]; };
static_assert(sizeof(Vertex)==24);
struct Mesh {
    std::vector<V> vertices;
    V lo{},hi{};
};
using Fleet=std::array<Mesh,T::slots>;
V vec(NSArray* a){
    check(a.count>=3,"missing coordinates");
    return {[a[0] floatValue],[a[1] floatValue],[a[2] floatValue]};
}
Fleet meshes(NSDictionary* scene,NSData* data){
    Fleet fleet;
    size_t nv=[scene[@"vertices"] unsignedIntegerValue],ni=[scene[@"indices"] unsignedIntegerValue];
    check(nv>0&&nv<=data.length/24 && ni>0&&ni<=(data.length-nv*24)/4 &&
          nv*24+ni*4==data.length,"invalid KIX.mesh length");
    auto vertices=static_cast<const Vertex*>(data.bytes);
    auto indices=reinterpret_cast<const uint32_t*>(vertices+nv);
    uint32_t loaded=0;
    for(NSDictionary* g in scene[@"surfaces"]){
        NSString* key=g[@"name"];
        int slot=AirTransforms::slot(key.UTF8String);
        if(![key hasPrefix:@"traffic."]){check(slot==-1,"ordinary surface assigned a flight");continue;}
        check(slot>=0 && slot<int(T::slots) && !(loaded&(1u<<slot)),"unrecognized or duplicate traffic slot");
        loaded|=1u<<slot;
        flight=slot/4;part=slot%4;
        const auto name="traffic."+std::string(T::flights[flight])+"."+std::string(T::parts[part]);
        check(name==key.UTF8String && ![g[@"glass"] boolValue],"wrong aircraft part");
        NSArray* inst=g[@"instances"];
        check(inst.count==1 && simd_length(vec(inst[0]))<1e-6,"aircraft already transformed");
        size_t begin=[g[@"first"] unsignedIntegerValue],count=[g[@"count"] unsignedIntegerValue];
        check(begin<=ni && count>0 && count%3==0 && count<=ni-begin,"invalid triangle range");
        auto& mesh=fleet[slot];
        mesh.lo=vec(g[@"lo"]);mesh.hi=vec(g[@"hi"]);
        V lo=mesh.hi,hi=mesh.lo;
        std::set<std::array<float,3>> unique;
        for(size_t j=begin;j<begin+count;j++){
            check(indices[j]<nv,"vertex out of bounds");
            auto& v=vertices[indices[j]];
            V p={v.x,v.y,v.z};
            check(std::isfinite(v.x+v.y+v.z),"nonfinite geometry");
            if(!part || unique.insert({v.x,v.y,v.z}).second)mesh.vertices.push_back(p);
            lo=simd_min(lo,p);hi=simd_max(hi,p);
        }
        check(simd_length(lo-mesh.lo)+simd_length(hi-mesh.hi)<.0001,"incorrect local bounds");
    }
    check(loaded==(1u<<T::slots)-1 && [scene[@"traffic"] count]==T::count,"incomplete traffic set");
    for(auto key:{"","traffic","traffic.HO1620","traffic.HO1620.","traffic.ZE916.GearL",
                  "traffic.HO1620.body.1","xtraffic.CX565.body","traffic.JL89.gearN","traffic..gearR"})
        check(AirTransforms::slot(key)==-1,"malformed slot accepted");
    return fleet;
}

// Vertical intersections with the actual aircraft skin. Only project triangles
// over the wheel wells. A box alone would miss braces breaking through the wing.
struct Skin {
    struct Face { V a,b,c; float inv; };
    std::vector<Face> faces;
    Skin(const Mesh& body,const T::Jet& j){
        for(size_t i=0;i<body.vertices.size();i+=3){
            V a=body.vertices[i],b=body.vertices[i+1],c=body.vertices[i+2];
            V lo=simd_min(a,simd_min(b,c)),hi=simd_max(a,simd_max(b,c));
            if(lo.x>j.track/2+1.5 || hi.x< -j.track/2-1.5 || hi.z< -2.5 ||
               (lo.z>2.5&&hi.z<j.wheelbase-1.) || lo.z>j.wheelbase+4.2)continue;
            b-=a;c-=a;
            float det=b.x*c.z-c.x*b.z;
            if(std::abs(det)>1e-7f)faces.push_back({a,b,c,1.f/det});
        }
    }
    std::pair<float,float> limits(V p) const{
        float low=100,high=-100;
        for(auto& f:faces){
            V d=p-f.a;
            float u=(d.x*f.c.z-d.z*f.c.x)*f.inv;
            float v=(f.b.x*d.z-f.b.z*d.x)*f.inv;
            if(u< -1e-5f || v< -1e-5f || u+v>1.00001f)continue;
            float y=f.a.y+u*f.b.y+v*f.c.y;
            low=std::min(low,y);high=std::max(high,y);
        }
        return {low,high};
    }
};
V local(const Rigid& r,V p){
    V d=p-r.origin.xyz;
    return {simd_dot(d,r.port.xyz),simd_dot(d,r.up.xyz),simd_dot(d,r.nose.xyz)};
}
void rigid(const Rigid& r){
    V x=r.port.xyz,y=r.up.xyz,z=r.nose.xyz;
    check(r.port.w==0&&r.up.w==0&&r.nose.w==0&&r.origin.w==1 &&
          std::abs(simd_length_squared(x)-1)+std::abs(simd_length_squared(y)-1)+
          std::abs(simd_dot(x,y))+simd_length(simd_cross(x,y)-z)<2e-6f,"non-rigid or mirrored pose");
}

// A contact edge excludes offset drag braces from the axle measurement.
// Positive local X is port and +Z points forward.
V axle(const Mesh& m,const T::Jet& j){
    V lo=m.hi,hi=m.lo;
    int contacts=0;
    for(V p:m.vertices)if(std::abs(p.y)<.0001f){
        lo=simd_min(lo,p);hi=simd_max(hi,p);contacts++;
    }
    bool nose=part==1;
    float x=nose?0:float(j.track*.5)*(part==2?1:-1);
    float z=nose?float(j.wheelbase):0;
    check(contacts>=4 && std::abs(m.lo.y)<.0001f && std::abs((hi.x+lo.x)/2-x)<.001 &&
          std::abs((hi.z+lo.z)/2-z)<.001 && (nose||std::abs(hi.z-j.rear)<.001),"wrong wheel contact or side");
    return {x,nose?(j.wide()?.523f:.431f):float(j.wheel),z};
}
void folding(const Fleet& fleet,const T::Jet& j){
    const auto& body=fleet[4*flight];
    check(std::abs(body.hi.z-j.main)<.002 && std::abs(body.hi.z-body.lo.z-j.length)<.002 &&
          std::abs(body.hi.x-body.lo.x-j.span)<.002,"wrong airframe datum, length or span");
    Skin skin(body,j);
    float top=100,stowed=100,side=100;
    // Test all six rigs, even those currently assigned to arrivals only.
    T::Motion m={};
    m.x=1532.;m.y=-1055.;m.pitch=.213;m.heading=1.34;
    Rigid plane=Rigid::airframe(m);
    for(part=1;part<4;part++){
        auto& gear=fleet[flight*4+part];
        V hub=axle(gear,j);
        V hinge={0,j.wide()?3.87f:2.50f,float(j.wheelbase)};
        V last=hub;
        for(int k=0;k<=500;k++){
            float r=k/500.f;
            fold=r;
            Rigid fit=plane.wheel(j,part,r);
            rigid(fit);
            V p=local(plane,fit.point(hub));
            check(simd_length(p-last)<.05,"discontinuous gear travel");
            if(part==1){
                check(simd_length(plane.point(hinge)-fit.point(hinge))<.001 &&
                      p.z>=last.z-.001 && std::abs(p.x)<.001,"nose strut drift or reversed fold");
            }else{
                check(std::abs(p.x)<=std::abs(last.x)+.001 && std::abs(p.z)<.001 &&
                      simd_dot(plane.up.xyz,fit.port.xyz)*hub.x<=.001,"main wheels fold outwards");
            }
            check(p.y>=last.y-.001,"wheel moves down while retracting");
            last=p;
            bool attached=false;
            for(auto v:gear.vertices){
                V q=local(plane,fit.point(v));
                auto [low,high]=skin.limits(q);
                if(part!=1)side=std::min(side,part==2?q.x:-q.x);
                top=std::min(top,high-q.y);
                if(r>=.95f)stowed=std::min(stowed,q.y-low);
                attached|=q.y>=low;
            }
            check(attached,"detached gear assembly");
            check(top>.01,"brace through upper wing skin");
            check(side>.01,"main gear crossed centreline");
            check(stowed>.01,"gear still exposed at draw cutoff");
        }
    }
    part=0;fold=-1;
    std::printf("%s wing clearance %.3f m, stowed depth %.3f m, centreline %.3f m\n",
                T::flights[flight].data(),top,stowed,side);
}

struct Track {
    T::Motion prev{};
    int enter=0,exit=0,hideGear=0,rotations=0,cuts=0;
    double fadeIn=0,fadeOut=0,peakSpeed=0,peakPitch=0;
    float gap=100;
};
void advance(Track& a,const T::Motion& m,const T::Jet& j){
    const auto& p=a.prev;
    check(std::isfinite(m.phase+m.x+m.y+m.z+m.heading+m.speed+m.opacity+m.agl+m.pitch+m.retract) &&
          m.agl>=0 && m.speed>=8.99 && m.speed<=100.01 && m.pitch>=0 && m.pitch<14*T::rad &&
          m.retract>=0 && m.retract<=1 && m.opacity>=0 && m.opacity<=1 &&
          (m.visible||m.opacity==0),"invalid flight state");
    check(std::abs(m.opacity-p.opacity)<=.151*dt,"hard visibility change");
    bool wrap=m.phase<p.phase;
    check(std::abs(m.phase+(wrap?T::loop:0)-p.phase-dt)<1e-9,"phase skipped a tick");
    if(wrap){
        a.cuts++;
        check(!p.visible && !m.visible,"cycle jump on screen");
        return;
    }
    check(m.phase<0 ? m.opacity>=p.opacity : (p.phase<0 || m.opacity<=p.opacity),"interior visibility dip");
    if(p.visible!=m.visible){
        check(std::max(m.opacity,p.opacity)<.000003,"plane popped into or out of view");
        if(m.visible){a.enter++;a.fadeIn=m.phase;}
        else {a.exit++;a.fadeOut=p.phase;}
    }
    double dx=(m.x-p.x)*hz,dy=(m.y-p.y)*hz,angle=(m.heading+p.heading)/2;
    double speed=(m.speed+p.speed)/2;
    check(std::hypot(dx-speed*cos(angle),dy-speed*sin(angle))<.002 &&
          std::abs(m.z-p.z)<16*dt && std::abs(m.speed-p.speed)<2.01*dt &&
          std::abs(m.pitch-p.pitch)<3.5*T::rad*dt && std::abs(m.heading-p.heading)<.181*dt &&
          std::abs(m.retract-p.retract)<.232*dt,"trajectory discontinuity");
    bool arriving=T::landing(flight);
    if(arriving)check(m.retract==0 && m.agl<=p.agl,"arrival climbed or retracted gear");
    else check(m.agl>=p.agl && m.retract>=p.retract && (m.retract==0 || m.agl>0),"early/reversed retraction");
    if(std::abs(m.phase)<1e-9){
        a.rotations++;
        check(m.agl==0 && m.opacity==1 && m.retract==0 &&
              std::abs(m.pitch-(arriving?4.9*T::rad:j.maxPitch))<1e-8 &&
              std::abs(m.speed-(arriving?(j.wide()?74.:70.):(j.wide()?78.:73.)))<.001,
              "touchdown or rotation datum");
    }
    if(m.visible){
        a.peakSpeed=std::max(a.peakSpeed,m.speed);
        a.peakPitch=std::max(a.peakPitch,m.pitch/T::rad);
    }
}
float clearance(const Mesh& mesh,const Rigid& pose){
    float low=100;
    for(V p:mesh.vertices)low=std::min(low,pose.point(p).y-float(T::ground));
    return low;
}
void drawPose(Track& a,const Fleet& fleet,const AirTransforms& transforms,const T::Motion& m,const T::Jet& j){
    int base=flight*4;
    auto mask=(transforms.visible>>base)&15u;
    check(transforms.opacity[flight]==float(m.opacity) && (mask!=0)==m.visible,"visibility buffer disagrees with motion");
    if(!mask)return;
    check(mask==(m.retract>.956?1u:15u),"missing or stale landing gear");
    if(mask==1 && a.prev.retract<=.956){
        a.hideGear++;
        check(a.prev.visible && a.prev.retract>=.95,"removed gear before reaching bay");
    }
    const Rigid& body=transforms.pose[base];
    V nose={float(cos(m.heading)*cos(m.pitch)),float(sin(m.pitch)),float(-sin(m.heading)*cos(m.pitch))};
    V port={float(-sin(m.heading)),0,float(-cos(m.heading))};
    V origin={float(m.x),float(m.z),float(-m.y)};
    check(simd_length(body.nose.xyz-nose)+simd_length(body.port.xyz-port)<1e-6 &&
          simd_length(body.origin.xyz-origin)<.001,"airframe axis or translation");
    for(part=0;part<4;part++)if(mask&(1u<<part)){
        auto& pose=transforms.pose[base+part];
        rigid(pose);
        if(!a.prev.visible || (m.heading>0 && m.heading<T::pi) || (m.retract>0 && part)){
            V half=(fleet[base+part].hi-fleet[base+part].lo)*.5f;
            V extent=pose.extent(half),exact={};
            for(int mask=0;mask<8;mask++){
                V corner={mask&1?half.x:-half.x,mask&2?half.y:-half.y,mask&4?half.z:-half.z};
                exact=simd_max(exact,simd_abs(pose.vector(corner)));
            }
            check(simd_length(exact-extent)<.00002,"aircraft culling bounds");
        }
        if(part){
            auto wanted=body.wheel(j,part,float(m.retract));
            check(simd_length(pose.origin-wanted.origin)<.001 &&
                  simd_length(pose.port-wanted.port)+simd_length(pose.up-wanted.up)<1e-6,"wrong wheel pose slot");
        }
        // Static taxi legs repeat an upright pose. Check the real underside
        // throughout rotation/flare, including the last contact of the rear axle.
        if(m.agl<5 && (m.pitch>0 || !a.prev.visible || a.prev.pitch>0)){
            float h=clearance(fleet[base+part],pose);
            if(!part)a.gap=std::min(a.gap,h);
            check(h>=-.0001 && (part<2||m.agl>0||h<.009),"airframe strike or main tyres floating");
        }
    }
}
void replay(World& world,const Fleet& fleet,std::array<Track,T::count>& tracks){
    auto& t=world.traffic;
    AirTransforms poses;
    double separation=1e6;
    for(flight=0;flight<int(T::count);flight++)tracks[flight].prev=t.sample(flight,-dt);
    for(tick=0;tick<frames;tick++){
        double clock=double(tick)/hz;
        poses.update(t,clock);
        check((poses.visible>>T::slots)==0,"extra part bits");
        for(flight=0;flight<int(T::count);flight++){
            part=0;
            auto& a=tracks[flight];
            auto& j=t.jets[flight];
            auto m=t.sample(flight,clock);
            check(std::abs(T::phase(flight,clock+T::loop)-m.phase)<1e-9,"cycle drift");
            advance(a,m,j);
            drawPose(a,fleet,poses,m,j);
            for(int k=0;k<flight;k++)if(m.visible && tracks[k].prev.visible){
                auto& p=tracks[k].prev;
                separation=std::min(separation,std::hypot(m.x-p.x,m.y-p.y));
            }
            a.prev=m;
        }
    }
    check(separation>150,"aircraft paths overlap");
    poses.update({},0);
    check(!poses.visible && poses.opacity==decltype(poses.opacity){},"stale poses without traffic");
    std::printf("%zu flights, %d ticks @ %d Hz, minimum separation %.1f m\n",T::count,frames,hz,separation);
}

V optical(const World& w){
    auto e=w.eye();
    return {float(e.x),float(e.z),float(-e.y)};
}

// Trace the central ray against the cooked window surfaces. A pane must be
// present beyond the near plane. A frame hit is a failure on either side of it.
struct Windows {
    struct Face { V a,b,c;bool glass; };
    std::vector<Face> faces[2];
    Windows(NSDictionary* scene,NSData* mesh){
        NSArray* origin=scene[@"towerOrigin"];
        check(origin.count==3,"tower origin");
        const float split=-[origin[1] floatValue];
        auto v=static_cast<const Vertex*>(mesh.bytes);
        auto idx=reinterpret_cast<const uint32_t*>(v+[scene[@"vertices"] unsignedIntegerValue]);
        for(NSDictionary* g in scene[@"surfaces"]){
            if(![g[@"name"] isEqual:@"island.atc.windows"])continue;
            size_t base=[g[@"first"] unsignedIntegerValue],count=[g[@"count"] unsignedIntegerValue];
            check(base+count<=[scene[@"indices"] unsignedIntegerValue] && count%3==0,"window triangle range");
            auto point=[&](size_t n){
                check(idx[n]<[scene[@"vertices"] unsignedIntegerValue],"window vertex range");
                auto p=v[idx[n]];
                return V{p.x,p.y,p.z};
            };
            for(NSArray* instance in g[@"instances"]){
                V offset=vec(instance);
                for(size_t i=base;i<base+count;i+=3){
                    V a=point(i)+offset,b=point(i+1)+offset,c=point(i+2)+offset;
                    // Both objectives look through the two opposite long windows.
                    for(int end:{0,1}){
                        if(end?std::max({a.z,b.z,c.z})<split:std::min({a.z,b.z,c.z})>split)continue;
                        faces[end].push_back({a,b-a,c-a,bool([g[@"glass"] boolValue])});
                    }
                }
            }
        }
    }
    void trace(V eye,V dir) const{
        bool through=false;
        for(const auto& f:faces[T::landing(flight)]){
            V d=eye-f.a,p=simd_cross(dir,f.c);
            float det=simd_dot(f.b,p);
            if(std::abs(det)<1e-9f)continue;
            float u=simd_dot(d,p)/det;
            if(u<0||u>1)continue;
            V q=simd_cross(d,f.b);
            float v=simd_dot(dir,q)/det;
            if(v<0||u+v>1)continue;
            float depth=simd_dot(f.c,q)/det;
            if(depth<=0)continue;
            check(f.glass,"aircraft hidden by a tower mullion");
            check(depth>.055f,"glass clipped by camera");
            through=true;
        }
        check(through,"lens outside the observation gallery");
    }
};
void tracking(World w,const Windows& windows,const std::array<Track,T::count>& tracks){
    int samples=0;
    for(flight=0;flight<int(T::count);flight++){
        const auto& a=tracks[flight];
        check(w.watch(flight,a.fadeIn),"could not begin tower track");
        Pose feet=w.pose;
        check(w.valid(feet),"tower standing position");
        auto& j=w.traffic.jets[flight];
        int last=int(std::lround((a.fadeOut-a.fadeIn)*hz));
        V prev=optical(w);
        for(tick=0;tick<=last;tick++){
            if(tick)w.update(dt,{});
            auto m=w.traffic.sample(flight,w.clock);
            check(m.visible && w.follow==flight && w.pose.x==feet.x && w.pose.y==feet.y && w.pose.z==feet.z,
                  "tracking moved the observer or dropped a visible flight");
            V eye=optical(w);
            check(simd_length(eye-prev)<.00021f,"lens jumped between panes");
            prev=eye;
            float y=w.pose.yaw,p=w.pose.pitch;
            V dir={sinf(y)*cosf(p),sinf(p),-cosf(y)*cosf(p)};
            V target=Rigid::airframe(m).point({0,j.wide()?5.73f:3.81f,float(j.main-j.length*.47)});
            check(simd_length(simd_normalize(target-eye)-dir)<1e-5f,"tracking axis missed aircraft");
            windows.trace(eye,dir);
            ++samples;
            if(m.phase>=-35 && m.phase<=50){
                V right={cosf(y),0,sinf(y)},up=simd_cross(right,dir);
                for(float dx:{-1.6f,1.6f})for(float dy:{-1.f,1.f})
                    windows.trace(eye,dir+(dx*right+dy*up)*float(.67/w.zoom));
                samples+=4;
            }
        }
    }
    std::printf("Tower: %d tracking rays through real glass, zero obstructed\n",samples);
}
void manualLens(World w,const Windows& windows){
    flight=2;tick=0;
    check(w.watch(flight,24.),"widebody cue");
    for(int n=0;n<1200;n++)w.update(dt,{});
    check(w.zoom>11 && w.zoom<17,"airborne zoom ramp");
    w.magnify(1.25);
    double manual=w.zoom;
    for(int n=0;n<1200;n++)w.update(dt,{});
    check(w.follow==flight && w.zoom==manual,"automatic zoom overrode manual choice");
    // At 98 s the glass is nearly edge-on. The lower left corner of a
    // 21:9 image used to lose the pane at 9.75x (48 mm instead of 55 mm).
    check(w.watch(flight,98.),"grazing angle cue");
    w.magnify(9.75/w.zoom);
    float y=w.pose.yaw,p=w.pose.pitch;
    V dir={sinf(y)*cosf(p),sinf(p),-cosf(y)*cosf(p)},right={cosf(y),0,sinf(y)};
    windows.trace(optical(w),dir-(right*(21.f/9)+simd_cross(right,dir))*float(.67/w.zoom));
    for(double t:{0.,98.}){
        check(w.watch(flight,t),"release cue");
        w.magnify(100.);
        check(w.zoom==48,"tower maximum zoom");
        w.magnify(1./48.);
        check(w.zoom==1 && w.follow==flight,"wide angle interrupted tracking");
        w.magnify(17.);
        V last=optical(w);
        V normal={float(w.pose.x),float(w.pose.z+1.65),float(-w.pose.y)};
        for(tick=0;tick<48;tick++){
            w.update(dt,{.yaw=.01f});
            V now=optical(w);
            check(w.follow==-1 && w.zoom==17 && simd_length(now-last)<.06 &&
                  simd_length(now-normal)<=simd_length(last-normal)+.0001f,"manual release jumped");
            last=now;
        }
        check(simd_length(last-normal)<.0001f,"did not return to standing eye");
    }
}

// Intersect the lens axis with the cockpit, using each type's approximate
// windscreen station. Offsets are in airframe space, including the rear bays
// and the angled stands. A safe eye position on its own does not test framing.
void standLenses(World w,NSDictionary* scene){
    int seen=0;
    for(NSString* gate in scene[@"fleet"]){
        NSDictionary* stand=scene[@"fleet"][gate];
        NSArray* nose=stand[@"nose"];
        check(w.watch(2,98.) && w.atWindow(gate.intValue) && w.follow<0,"tower lens retained at stand");
        auto p=w.pose;
        auto e=w.eye();
        check(e.x==p.x && e.y==p.y && e.z==p.z+1.65 && w.valid(p),"stand eye off walking surface");
        NSString *model=stand[@"model"];
        double aft=2.45, target=4.52;
        if([model hasPrefix:@"A33"]){aft=3.;target=6.25;}
        else if([model hasPrefix:@"A35"]){aft=3.3;target=6.95;}
        else if([model hasPrefix:@"B73"] || [model hasPrefix:@"B38"]){aft=2.2;target=3.99;}
        else if([model hasPrefix:@"B78"]){aft=2.9;target=6.3;}
        double a=[stand[@"heading"] doubleValue],c=cos(a),s=sin(a);
        double x=e.x-[nose[0] doubleValue],y=e.y-[nose[1] doubleValue];
        double delta=p.yaw+a;
        check(cos(delta)>0,"parked lens faces away from flight deck");
        double d=(aft+s*x-c*y)/cos(delta);
        double offset=c*x+s*y+d*sin(delta);
        double h=e.z+d*tan(p.pitch)-[nose[2] doubleValue];
        check(d>0 && std::abs(offset)<.75 && std::abs(h-target)<.18 &&
              w.zoom>=2 && w.zoom<=3.2,"parked flight deck outside focus");
        ++seen;
    }
    check(seen==17,"stand view count");
}


// Recreate both visibility boundaries with the real tracking camera, including
// LJ251 at +419.41 s. Project the actual silhouette before static occlusion to
// quantify how large an abrupt cut would appear at 1584x990.
float boundary(World& w,const Mesh& body,double phase,bool entering){
    check(w.watch(flight,phase) && w.follow==flight,"could not cue last visible aircraft");
    auto m=w.traffic.sample(flight,w.clock);
    check(m.visible && m.opacity<.000003 && std::abs(m.phase-phase)<1e-9,"unfaded cue");
    auto pose=Rigid::airframe(m);
    float s=sin(w.pose.yaw),c=cos(w.pose.yaw),a=sin(w.pose.pitch),b=cos(w.pose.pitch);
    V eye=optical(w),front={s*b,a,-c*b},right={c,0,s};
    float lo=1e5,hi=-1e5;
    for(auto v:body.vertices){
        V d=pose.point(v)-eye;
        float depth=simd_dot(d,front);
        check(depth>0 && depth<14000,"invalid tracking depth");
        float px=simd_dot(d,right)*float(990*w.zoom/1.34)/depth;
        lo=std::min(lo,px);hi=std::max(hi,px);
    }
    check(lo<0 && hi>0,"aircraft not centred");
    bool taxi=entering!=T::landing(flight);
    double sign=entering?1:-1;
    if(taxi){
        auto half=w.traffic.sample(flight,w.clock+sign*5);
        check(std::abs(half.opacity-.5)<.002,"missing ten-second taxi fade");
    }
    check(w.traffic.sample(flight,w.clock+sign*(taxi?10:36)).opacity>.999,"incomplete fade");
    if(!entering){
        w.update(dt,{});
        check(w.follow==-1 && !w.traffic.sample(flight,w.clock).visible,"tracking persisted into hidden path");
    }
    return hi-lo;
}
void cameras(World& world,const Fleet& fleet,const std::array<Track,T::count>& tracks){
    part=0;
    for(flight=0;flight<int(T::count);flight++){
        auto& a=tracks[flight];
        bool arrival=T::landing(flight);
        check(a.enter==1 && a.exit==1 && a.cuts==1 && a.rotations==1 && a.hideGear==int(!arrival),
              "missing or repeated loop event");
        check(a.gap>.02 && a.gap<5 && a.peakSpeed>=(arrival?70:94) &&
              std::abs(a.peakPitch-(arrival?4.9:13.))<.001,"flight envelope");
        float in=boundary(world,fleet[flight*4],a.fadeIn,true);
        float out=boundary(world,fleet[flight*4],a.fadeOut,false);
        std::printf("%s peak %.1f m/s, %.1f deg, belly %.3f m, faded edges %.3f/%.3f s (%.0f/%.0f px)\n",
                    T::flights[flight].data(),a.peakSpeed,a.peakPitch,a.gap,a.fadeIn,a.fadeOut,in,out);
    }
}
void run(NSString* folder){
    NSData* json=[NSData dataWithContentsOfFile:[folder stringByAppendingPathComponent:@"KIX.json"]];
    NSData* mesh=[NSData dataWithContentsOfFile:[folder stringByAppendingPathComponent:@"KIX.mesh"]
                                     options:NSDataReadingMappedIfSafe error:nil];
    check(json&&mesh,"need KIX.json and KIX.mesh in cooked directory");
    NSDictionary* scene=[NSJSONSerialization JSONObjectWithData:json options:0 error:nil];
    check([scene isKindOfClass:NSDictionary.class],"invalid KIX.json");
    World world(scene);
    check(world.traffic.ready,"no flight metadata");
    auto fleet=meshes(scene,mesh);
    for(flight=0;flight<int(T::count);flight++)folding(fleet,world.traffic.jets[flight]);
    std::array<Track,T::count> tracks{};
    replay(world,fleet,tracks);
    Windows windows(scene,mesh);
    tracking(world,windows,tracks);
    manualLens(world,windows);
    standLenses(world,scene);
    cameras(world,fleet,tracks);
}
}
int main(int argc,char** argv){
    @autoreleasepool {
        try{
            check(argc==2,"usage: traffic-tests <cooked-directory>");
            run(@(argv[1]));
        }catch(const std::exception& e){
            fprintf(stderr,"traffic: flight %d part %d tick %d (%.6f s), fold %.3f: %s\n",
                    flight,part,tick,tick*dt,fold,e.what());
            return 1;
        }
    }
}
