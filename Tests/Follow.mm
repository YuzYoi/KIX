// CPU-only lens checks against the same indexed geometry used by Metal.
#import "World/Follow.hpp"
#include <chrono>
#include <cstdio>
#include <stdexcept>

namespace {
using V=simd_float3;
using D=simd_double3;
using Camera=kix::Follow;
// Keep the expected eye independent of Follow's conditional offset.
constexpr double lowEye=kix::player::eyeHeight, inset=.060;
constexpr double stature=kix::player::modelHeight;
using Timer=std::chrono::steady_clock;
struct Surface {
    uint32_t first=0,count=0,base=0;
    int train=-1,lift=-1,door=0,traffic=-1;
    V center{},extent{};
    bool small=false,glass=false;
    struct Placement { simd_float4 offset; };
    std::vector<Placement> instances;
    size_t offset(size_t i) const { return i*(small?2:4); }
};

void check(bool pass,const char* reason) {
    if (!pass) throw std::runtime_error(reason);
}
double elapsed(Timer::time_point t) {
    return std::chrono::duration<double,std::micro>(Timer::now()-t).count();
}
D eye(World::Eye v) { return {v.x,v.z,-v.y}; }
D feet(Pose p) { return {p.x,p.z,-p.y}; }
bool embodied(const World& w) {
    return w.showPlayer && !w.inTower() && w.follow<0 && w.zoom==1;
}
D firstEye(const World& w) {
    if (!embodied(w)) return eye(w.eye());
    // In renderer axes the fixed optical offset points along (sin,0,-cos).
    return feet(w.pose)+D{inset*sin(w.pose.yaw),lowEye,-inset*cos(w.pose.yaw)};
}
bool atEye(const World& w,const Camera::View& v) {
    if (!embodied(w)) return simd_all(eye(v.eye)==eye(w.eye()));
    // A fused multiply-add can differ by one ULP from the vector form.
    return simd_distance(eye(v.eye),firstEye(w))<1.e-12;
}
bool first(const World& w,const Camera::View& v) {
    return !v.thirdPerson && v.opacity==1 && !v.settling && v.lens==1 &&
        v.yaw==w.pose.yaw && v.pitch==w.pose.pitch && atEye(w,v);
}
struct Projection {
    D forward,up,right;
    Projection(const Camera::View& v,double aspect) {
        double s=sin(v.yaw),c=cos(v.yaw),a=sin(v.pitch),b=cos(v.pitch);
        double t=aspect<1.3?std::min(.92,.67*1.3/aspect):.67;
        t/=v.lens;
        forward={s*b,a,-c*b};
        up=D{-s*a,b,c*a}*t;
        right=D{c,0,s}*(t*aspect);
    }
};
void framed(const World& w,const Camera::View& v,double aspect) {
    check(v.yaw==w.pose.yaw && std::isfinite(v.pitch),"Unexpected camera angle");
    check(std::isfinite(v.lens) && v.lens>=1 && v.lens<=8.1,"Invalid follow lens");
    check(v.opacity>=0 && v.opacity<=1,"Invalid opacity");
    check(v.settling || v.opacity==1,"A settled camera left a translucent body");
    if (!v.thirdPerson && !v.settling) check(first(w,v),"Fallback changed the optical centre");
    D offset=eye(v.eye)-feet(w.pose);
    check(offset.y>=.54 && offset.y<5.,"Unsafe camera height");
    if (!v.thirdPerson || !v.opacity) return;
    Projection p(v,aspect);
    D right=simd_normalize(p.right), facing={sin(v.yaw),0,-cos(v.yaw)};
    // Relative to standing height, allow 34.8% for a running toe in any
    // direction, 5.6% for moving hair and 2.5% below the soles for roll.
    for (double x:{-.348,.348}) for (double d:{-.348,.348}) for (double z:{-.025,1.056}) {
        D point=stature*(right*x+facing*d+D{0,z,0})-offset;
        double depth=simd_dot(point,p.forward);
        check(depth>.055,"Near plane entered the avatar");
        double u=simd_dot(point,p.right)/simd_length_squared(p.right)/depth;
        double t=simd_dot(point,p.up)/simd_length_squared(p.up)/depth;
        check(std::abs(u)<.985 && std::abs(t)<.985,"Cropped hair or shoes");
    }
}

void synthetic() {
    World w(@{@"walk":@[@[@-20,@-20,@20,@20,@0]],@"spots":@[@[@"s",@"s",@0,@0,@0,@0,@0]]});
    struct Vertex { float x,y,z,pad[3]; };
    static_assert(sizeof(Vertex)==24);
    // One ordinary 32-bit floor and a translated 16-bit obstacle in one
    // buffer. Use a nonzero first index and base vertex, as in the app.
    Vertex points[7]={ {-20,0,-20,{}},{20,0,-20,{}},{0,0,20,{}} };
    struct { uint32_t floor[3]; uint16_t quad[6]; } indices={{0,1,2},{0,1,2,2,3,0}};
    std::vector<Surface> surfaces(2);
    auto& floor=surfaces[0]; auto& mesh=surfaces[1];
    floor.count=3; floor.extent={20,0,20}; floor.instances.push_back({{0,0,0,120}});
    mesh.first=6; mesh.count=6; mesh.base=3; mesh.small=true; mesh.glass=true;
    V shift={51,3,-19};
    mesh.instances.push_back({simd_make_float4(shift,100)});
    Camera camera;
    auto plane=[&](V a,V b,V c,V d){
        V low=a,high=a;
        int i=3;
        for (V v:{a,b,c,d}) {
            low=simd_min(low,v); high=simd_max(high,v);
            v-=shift;
            points[i++]={v.x,v.y,v.z,{}};
        }
        mesh.center=(low+high)*.5f-shift; mesh.extent=(high-low)*.5f;
        camera.build(surfaces,points,&indices);
    };
    auto wall=[&](float z){ plane(V{-4,0,z},V{4,0,z},V{4,4,z},V{-4,4,z}); };
    auto tick=[&](bool reset=false,double aspect=1.6){
        w.clock+=1./60.;
        auto v=camera.update(w,true,aspect,reset);
        framed(w,v,aspect);
        return v;
    };
    wall(12);
    w.showPlayer=false;
    check(first(w,camera.update(w,false,1.6)),"First person changed while disabled");
    w.showPlayer=true;
    w.thirdPerson=true;
    check(first(w,camera.update(w,false,1.6)),"Avatar optical centre not applied");
    // A low barrier intersects this shorter boom below an adult eye.
    plane(V{-.8f,.65f,.68f},V{.8f,.65f,.68f},V{.8f,.89f,.68f},V{-.8f,.89f,.68f});
    check(first(w,tick(true)),"Missed a low queue rail");
    // When facing up a 30-degree slope the camera hangs over clear space.
    // The hip guard must not treat the path itself as an obstruction.
    w.pose.yaw=M_PI;
    plane(V{-3,-1.732f,-3},V{3,-1.732f,-3},V{3,1.732f,3},V{-3,1.732f,3});
    check(tick(true).thirdPerson,"Clear uphill view rejected by the floor");
    w.pose={};
    wall(12);
    // Check the actual display convention (positive Y down). In an open
    // corridor the centre of attention must be above the avatar's head.
    double topMin=1,topMax=0,bottomMin=1,bottomMax=0;
    for (int yaw:{0,90,-90,180}) for (int pitch:{-7,0,4,5,7,18}) {
        w.pose.yaw=yaw*M_PI/180;
        w.pose.pitch=pitch*M_PI/180;
        auto v=tick(true);
        D dir={sin(w.pose.yaw),0,-cos(w.pose.yaw)};
        D toBody=feet(w.pose)-eye(v.eye);
        check(v.thirdPerson && simd_dot(dir,toBody)>0 && v.pitch<0,"Wrong camera axis");
        Projection frustum(v,1.6);
        auto row=[&](double along,double up) {
            D point=toBody+along*dir+D{0,up,0};
            return .5-.5*simd_dot(point,frustum.up)/simd_length_squared(frustum.up)/simd_dot(point,frustum.forward);
        };
        // Bind-pose crown and back edge of the shoe soles.
        double top=row(0,stature), bottom=row(-.056,.004);
        check(top>.35 && top<.44 && bottom>.77 && bottom<.84,"Avatar framing margins");
        check(bottom-top>.35 && bottom-top<.39,"Avatar height outside useful range");
        topMin=std::min(top,topMin); topMax=std::max(top,topMax);
        bottomMin=std::min(bottom,bottomMin); bottomMax=std::max(bottom,bottomMax);
    }
    std::printf("Follow: model %.3f m, crown %.1f–%.1f%%, heels %.1f–%.1f%%\n",
        kix::player::modelHeight,100*topMin,100*topMax,100*bottomMin,100*bottomMax);
    w.pose={};
    for (double aspect:{.45,.8,1.,1.6,21./9.}) for (int pitch=-15;pitch<=15;++pitch) {
        w.pose.pitch=.1*pitch;
        auto v=tick(true,aspect);
        check(v.thirdPerson && v.opacity==1,"Open space did not give a full view");
    }
    for (double aspect:{.5,.85,1.,1.6,21./9.}) for (int pitch=-15;pitch<=15;pitch++) {
        w.pose.pitch=.1*pitch;
        for (int k=0;k<57;k++) {
            wall(.25f+.05f*k);
            auto v=tick(true,aspect);
            check(v.thirdPerson || first(w,v),"A compressed view never settled");
        }
    }
    wall(12);
    w.pose={};
    auto open=tick(true);
    float pane=float(.8*-open.eye.y+.12);
    wall(pane);
    auto tight=tick(true);
    check(tight.thirdPerson && tight.eye.y>open.eye.y+.10 && tight.eye.y<.70*open.eye.y,"Narrow space failed to compress");
    check(tight.eye.y> -pane+.09,"Compressed lens intersects glass");
    wall(float(-open.eye.y*.52));
    check(first(w,tick()),"Glass wall was crossed");
    w.pose.yaw=M_PI;
    double last=-firstEye(w).z;
    for (int i=0;i<72;i++) {
        auto v=tick();
        check(v.eye.y>=last && v.eye.y-last<.30,"Unstable lens release");
        // Vertical and horizontal travel must start together. Dropping the
        // forward eye offset at the first non-zero frame would pop by 6 cm.
        double f=(v.eye.z-lowEye)/(open.eye.z-lowEye);
        check(std::abs(v.eye.y-std::lerp(-inset,-open.eye.y,f))<1e-6,"Discontinuous offset during release");
        if (i<6) check(atEye(w,v),"Railing gap flicker");
        auto paused=camera.update(w,true,1.6);
        check(simd_all(eye(paused.eye)==eye(v.eye)) && paused.pitch==v.pitch &&
              paused.opacity==v.opacity && paused.lens==v.lens && paused.thirdPerson==v.thirdPerson,"Paused camera drift");
        last=v.eye.y;
    }
    check(last> -open.eye.y-.01,"Camera failed to resume third person");
    // Start and stop with no input impulse. No world-space camera drift
    // or pitching on a change of walking speed or heading.
    for (int i=0;i<120;i++) {
        if (i<60) w.pose.x+=.012;
        auto v=tick();
        check(std::abs(v.eye.y-w.pose.y-last)<.0001 && std::abs(v.pitch-open.pitch)<.0001,
              "Camera kicked on start or stop");
    }
    w.pose.x=0;
    w.pose.yaw=0;
    check(tick().eye.y>.52*open.eye.y+.09,"Immediate occlusion did not retract lens");
    w.pose.x=10;
    auto arrived=tick();
    check(arrived.opacity==1 && arrived.thirdPerson,"Teleport retained old contact");
    w.pose={};
    plane(V{.059f,.65f,1},V{.062f,.65f,1},V{.062f,1.65f,1},V{.059f,1.65f,1});
    check(first(w,tick(true)),"Missed 3 mm off-axis brace");
    // Cross the lens at mid-boom for this rig, preserving the 2 cm width.
    float braceY=float(std::lerp(firstEye(w).y,open.eye.z,(1.+inset)/(inset-open.eye.y)));
    plane(V{-.8f,braceY-1,1},V{-.78f,braceY-1,1},V{.82f,braceY+1,1},V{.8f,braceY+1,1});
    check(first(w,tick(true)),"Missed diagonal brace");
    constexpr float side=.29f;
    constexpr float shoulder=kix::player::shoulderHeight,hip=kix::player::hipHeight;
    float hairZ=kix::player::modelHeight-.5f*kix::player::headHeight;
    float hairX=.5f*kix::player::headWidth+.02f;
    plane(V{hairX,hairZ,-1},V{hairX,hairZ+.15f,-1},V{hairX,hairZ+.15f,1},V{hairX,hairZ,1});
    check(first(w,tick(true)),"Grazing contact with the head not detected");
    plane(V{side,shoulder,-1},V{side,shoulder+.05f,-1},V{side,shoulder+.05f,1},V{side,shoulder,1});
    check(first(w,tick(true)),"Shoulder contact not detected");
    plane(V{.26f,hip,-1},V{.26f,hip+.03f,-1},V{.26f,hip+.03f,1},V{.26f,hip,1});
    check(first(w,tick(true)),"Sleeve contact not detected");
    w.pose.pitch=-.82;
    constexpr float lid=kix::player::modelHeight*1.25f;
    plane(V{-3,lid,-2},V{3,lid,-2},V{3,lid,3},V{-3,lid,3});
    check(first(w,tick(true)),"Low ceiling crossed");
    w.pose={};
    plane(V{-2,.1f,0},V{2,.1f,0},V{2,2.1f,3},V{-2,2.1f,3});
    check(first(w,tick(true)),"Ramp crossed");
    // The first stair nosing reaches the sleeve's bounding ellipsoid
    // but stays below the local ramp envelope. A rail at hip height does not.
    World stairs(@{@"walk":@[@[@-3,@-4,@3,@-3,@-1.732],@[@-3,@3,@3,@4,@1.732]],
                   @"ramp":@[@[@0,@-3,@-1.732,@0,@3,@1.732,@1.35,@.49]],
                   @"spots":@[@[@"s",@"s",@0,@0,@0,@0,@0]]});
    stairs.showPlayer=stairs.thirdPerson=true;
    check(stairs.footing().slopeY>.57,"Missing stair fixture");
    plane(V{-.6f,.236f,-.19f},V{.6f,.236f,-.19f},V{.6f,.236f,-.48f},V{-.6f,.236f,-.48f});
    check(camera.update(stairs,true,1.6,true).thirdPerson,"A tread blocked the uphill view");
    plane(V{.26f,hip,-.06f},V{.26f,hip+.04f,-.06f},V{.26f,hip+.04f,.06f},V{.26f,hip,.06f});
    check(first(stairs,camera.update(stairs,true,1.6,true)),"Missed the rail on a slope");

    // Pan past a narrow post behind the visitor at 120 degrees per second.
    // Bound each frame's travel and tilt independently of the refresh rate.
    plane(V{-.09f,0,.52f},V{.09f,0,.52f},V{.09f,2,.52f},V{-.09f,2,.52f});
    for (int hz:{30,60,120}) for (int dir:{-1,1}) {
        Camera::View prior{};
        bool blocked=false;
        for (int i=-hz;i<=2*hz;i++) {
            w.pose.yaw=dir*std::min(i,hz)*(2*M_PI/3)/hz;
            w.clock+=1./hz;
            auto v=camera.update(w,true,1.6,i==-hz);
            framed(w,v,1.6);
            if (i>-hz) {
                check(simd_distance(eye(v.eye),eye(prior.eye))*hz<13.,"Camera snapped at a post");
                check(std::abs(v.pitch-prior.pitch)*hz<6.8,"Excessive tilt at a post");
            }
            double dx=std::max(0.,std::abs(v.eye.x)-.09);
            check(std::hypot(dx,v.eye.y+.52)>.055,"Lens entered the post");
            if (!i) check(v.eye.y>-.52+.055,"Orbit crossed the post");
            blocked|=!v.thirdPerson;
            prior=v;
        }
        check(blocked && prior.thirdPerson && !prior.settling,"Orbit did not release");
    }
    w.pose={};
    // Orbit around a pillar corner. A 1 cm variation across the release
    // threshold must not repeatedly flip between camera modes.
    plane(V{-.23f,0,1},V{.23f,0,1},V{.23f,3,1},V{-.23f,3,1});
    for (int i=0;i<960;i++) {
        w.pose.x=.18*std::sin(.025*i);
        w.pose.yaw=.024*i;
        w.pose.pitch=.85*std::sin(.047*i);
        auto v=tick(i==0);
        D origin=firstEye(w),line=eye(v.eye)-origin;
        if (line.z>=1-origin.z) check(std::abs(origin.x+line.x*((1-origin.z)/line.z))>.23,"Pillar crossed on orbit");
    }
    w.pose={};
    plane(V{side,.4f,-1},V{side,2,-1},V{side,2,1},V{side,.4f,1});
    check(first(w,tick(true)),"Side contact did not cancel orbit");
    constexpr double clearance=.317; // shoulder guard including its release margin
    w.pose.x=side-clearance-.005;
    check(tick(true).thirdPerson,"Clear side of the corner never opened");
    w.pose.x=side-clearance+.005;
    check(first(w,tick(true)),"Obstructed side of the corner opened");
    for (int i=0;i<120;i++) {
        w.pose.x=side-clearance+(i%2?.005:-.005);
        check(!tick().thirdPerson,"Rapid mode changes at a corner");
    }
    w.pose={};
    wall(12);
    for (bool avatar:{false,true}) for (int i=0;i<=80;i++) {
        w.showPlayer=avatar;
        w.pose.pitch=-1.535*i/80;
        w.pose.yaw+=.075;
        check(first(w,camera.update(w,false,1.6)),"Looking down shifted the first-person lens");
    }
    w.pose={};
    // Walk backwards into glass, then away. A full release must land on the
    // low eye without oscillation, even when a frame spans more than one tick.
    for (int hz:{30,60,120}) for (double aspect:{.5,1.6,21./9.}) for (double pitch:{-1.5,0.,1.5}) {
        w.pose.pitch=pitch;
        wall(3);
        check(tick(true,aspect).thirdPerson,"Approach started compressed");
        for (int frame=0;frame<4*hz;frame++) {
            double t=double(frame+1)/hz;
            double distance=std::clamp(std::abs(t-2.)*2.8-1.,.36,3.);
            w.pose.y=distance-3.;
            w.clock+=1./hz;
            auto v=camera.update(w,true,aspect);
            framed(w,v,aspect);
            check(v.eye.y>-3.+.055,"Moving camera entered glass");
            if (t>=2. && t<=2.25) check(first(w,v),"Glass did not restore the low eye");
            if (frame+1==4*hz) check(v.thirdPerson && !v.settling,"Camera failed to settle after opening");
        }
    }
    w.pose={};
    // Framing is independent of the tower binoculars. Check the delivered
    // lens at every frame, including a paused frame in mid-transition.
    check(w.canFrame() && w.framing==1 && w.zoom==1,"Follow not at default framing");
    for (int hz:{30,60,120}) for (double aspect:{.5,1.,1.6,21./9.}) {
        wall(12);
        auto wide=tick(true,aspect);
        check(wide.thirdPerson && wide.lens==1,"Default follow lens changed");
        for (double factor:{4.,.2}) {
            w.magnify(factor);
            check(w.zoom==1 && w.framing==(factor>1?2.4:1.),"Follow magnification leaked into zoom");
            for (int frame=0;frame<hz*2;frame++) {
                w.clock+=1./hz;
                auto v=camera.update(w,true,aspect);
                framed(w,v,aspect);
                check(v.thirdPerson && v.opacity==1,"Lost avatar during a clear zoom");
                auto pause=camera.update(w,true,aspect);
                check(pause.lens==v.lens && pause.pitch==v.pitch && simd_all(eye(pause.eye)==eye(v.eye)),
                      "Paused follow zoom drifted");
                if (frame+1==hz*2) {
                    check(!v.settling,"Follow framing never settled");
                    if (factor>1) check(v.lens>1 && v.eye.y<wide.eye.y,"Portrait lens did not engage");
                    else check(v.lens==1 && simd_distance(eye(v.eye),eye(wide.eye))<1e-6,"Framing reset drifted");
                }
            }
        }
    }
    w.magnify(2.4);
    for (double aspect:{.5,1.,1.6,21./9.}) for (double pitch:{-1.5,0.,1.5}) {
        w.pose.pitch=pitch;
        bool released=false;
        for (int k=0;k<85;k++) {
            double distance=.28+.05*k;
            wall(float(distance));
            auto v=tick(true,aspect);
            check(v.eye.y> -distance+.055,"Portrait camera crossed the glass");
            check(!released || v.thirdPerson,"Receding glass triggered another fallback");
            released=v.thirdPerson;
            if (k==0) check(first(w,v),"Portrait mode lost the low eye at a wall");
            if (k==84) check(v.thirdPerson && v.lens>1,"Portrait mode stayed compressed");
        }
    }
    w.pose={};
    wall(3);
    for (int i=0;i<=300;i++) {
        w.pose.y=-2.64*std::clamp((120.-std::abs(i-150))*.0125,0.,1.);
        w.framing=1.7+.7*std::cos(i*.053);
        auto v=tick(i==0);
        check(v.eye.y>-3+.055,"Changing the portrait lens crossed the wall");
        if(i==150) check(!v.thirdPerson && atEye(w,v),"Moving zoom missed a forced low eye");
        if(i==300) check(v.thirdPerson && v.opacity==1,"Moving zoom did not reopen");
    }
    // Reproduce the wall behind the domestic arrivals viewpoint. The
    // compressed boom still has room to frame the whole standing traveller.
    wall(1.37f);
    w.pose.pitch=3*M_PI/180.;
    for (double aspect:{1.6,21./9.}) for (int i=0;i<=240;i++) {
        w.framing=1.+.7*(1.-std::cos(i*M_PI/60.));
        auto v=tick(i==0,aspect);
        check(v.eye.y>-1.37+.055,"Zoom crossed the arrivals wall");
        check(v.thirdPerson && v.opacity==1,"Zoom lost a clear view by the arrivals wall");
    }
    w.reset();
    check(w.framing==1 && w.zoom==1,"Reset retained magnification");
    w.pose={};
    w.pose.z=60;
    check(first(w,tick()),"Tower optical centre changed");
    w.pose.z=0; w.zoom=2;
    check(first(w,tick()),"Zoom changed by follow camera");
    w.zoom=1; w.follow=0;
    check(first(w,tick()),"Aircraft tracking changed the optical centre");
    w.follow=-1;
    check(first(w,camera.update(w,false,1.6)),"Low first-person lens not restored");
    std::puts("Follow: both eye heights, 30/60/120 Hz, synthetic glass, 16/32-bit offsets, braces, side, slopes, low ceiling, zoom, teleport, start/stop and pause passed");
}

V readPosition(const uint8_t* data,uint32_t index) {
    V p{};
    std::memcpy(&p,data+size_t(index)*24,12);
    return p;
}
std::vector<Surface> load(NSDictionary* scene,const uint8_t* vertices,const uint32_t* indices) {
    std::vector<Surface> surfaces;
    for (NSDictionary* g in scene[@"surfaces"]) {
        Surface m;
        NSString* name=g[@"name"];
        if ([name hasPrefix:@"traffic."]) m.traffic=0;
        if ([name hasPrefix:@"train_"]) m.train=([name hasPrefix:@"train_n"]?0:1)+([name containsString:@"_tip"]?2:0);
        if ([name hasPrefix:@"lift."]) m.lift=[name hasPrefix:@"lift.car"]?0:1;
        m.door=[name hasSuffix:@"left"]?-1:[name hasSuffix:@"right"]?1:0;
        m.glass=[g[@"glass"] boolValue];
        m.first=[g[@"first"] unsignedIntValue]; m.count=[g[@"count"] unsignedIntValue];
        check(m.count%3==0 && m.count>0 && size_t(m.first)+m.count<=[scene[@"indices"] unsignedLongLongValue],"Invalid surface bounds");
        uint32_t count=[scene[@"vertices"] unsignedIntValue];
        V low={INFINITY,INFINITY,INFINITY},high=-low;
        for (uint32_t j=0;j<m.count;j++) {
            auto id=indices[m.first+j];
            check(id<count,"Invalid vertex");
            V p=readPosition(vertices,id);
            low=simd_min(low,p); high=simd_max(high,p);
        }
        m.center=(low+high)*.5f; m.extent=(high-low)*.5f;
        for (NSArray* p in g[@"instances"])
            m.instances.push_back({{[p[0] floatValue],[p[1] floatValue],[p[2] floatValue],[p[3] floatValue]}});
        surfaces.push_back(std::move(m));
    }
    return surfaces;
}

struct Triangle {
    V a,b,c;
    bool glass;
    // Independent double precision ray/triangle oracle, scoped to the
    // static, loaded mesh. Locate obstacles by eye-to-lens segments.
    bool hit(D from,D to) const {
        D u=__builtin_convertvector(b-a,D),v=__builtin_convertvector(c-a,D);
        D d=to-from,p=simd_cross(d,v),s=from-__builtin_convertvector(a,D);
        double det=simd_dot(p,u);
        if (std::abs(det)<1e-10) return false;
        double x=simd_dot(p,s)/det;
        if (x<0 || x>1) return false;
        D q=simd_cross(s,u);
        double y=simd_dot(d,q)/det;
        if (y<0 || x+y>1) return false;
        double t=simd_dot(v,q)/det;
        return t>0 && t<=1.;
    }
};

void real(NSString* dir) {
    auto data=[NSData dataWithContentsOfFile:[dir stringByAppendingPathComponent:@"KIX.json"]];
    auto mesh=[NSData dataWithContentsOfFile:[dir stringByAppendingPathComponent:@"KIX.mesh"]
                                     options:NSDataReadingMappedIfSafe error:nil];
    check(data && mesh,"Expected directory containing KIX.json and KIX.mesh");
    NSDictionary* scene=[NSJSONSerialization JSONObjectWithData:data options:0 error:nil];
    size_t vb=[scene[@"vertices"] unsignedLongLongValue]*24;
    check(scene && vb+[scene[@"indices"] unsignedLongLongValue]*4==mesh.length,"Invalid mesh file");
    auto vertices=static_cast<const uint8_t*>(mesh.bytes);
    auto indices=reinterpret_cast<const uint32_t*>(vertices+vb);
    auto surfaces=load(scene,vertices,indices);
    World w(scene);
    Camera camera;
    auto start=Timer::now();
    camera.build(surfaces,vertices,indices);
    double buildTime=elapsed(start);
    size_t initial=camera.bytes();
    Camera freeCamera;
    freeCamera.build(std::vector<Surface>{},vertices,indices);
    std::vector<Pose> cases;
    for (const auto& spot:w.spots) if (spot.pose.z<40) cases.push_back(spot.pose);
    size_t spots=cases.size(),oblique=0;
    for (NSArray* r in scene[@"ramp"]) {
        auto at=[&](int i){return [r[i] doubleValue];};
        double dx=at(3)-at(0),dy=at(4)-at(1);
        Pose p{(at(0)+at(3))*.5,(at(1)+at(4))*.5,(at(2)+at(5))*.5,atan2(dx,dy),0};
        check(w.valid(p),"Invalid ramp test location");
        cases.push_back(p);
        oblique+=std::abs(dx)>.01 && std::abs(dy)>.01;
    }
    check(!cases.empty(),"No real camera locations");
    size_t visible=0,blocked=0,glass=0,rays=0,spotViews=0,down=0;
    std::vector<double> cost,cold;
    std::vector<Triangle> nearby;
    auto gather=[&](Pose pose){
        nearby.clear();
        V center=__builtin_convertvector(feet(pose),V)+V{0,1.6f,0};
        for (const auto& g:surfaces) {
            if (g.train>=0 || g.traffic>=0 || g.lift>=0) continue;
            for (auto item:g.instances) {
                V shift=item.offset.xyz;
                if (simd_any(simd_abs(g.center+shift-center)>g.extent+4.5f)) continue;
                for (uint32_t j=0;j<g.count;j+=3) {
                    auto ix=indices+g.first+j;
                    V a=readPosition(vertices,ix[0])+shift, b=readPosition(vertices,ix[1])+shift, c=readPosition(vertices,ix[2])+shift;
                    if (simd_any((simd_min(a,simd_min(b,c))>center+4.5f) | (simd_max(a,simd_max(b,c))<center-4.5f))) continue;
                    nearby.push_back({a,b,c,g.glass});
                }
            }
        }
    };
    for (size_t i=0;i<cases.size();i++) {
        w.pose=cases[i];
        check(w.valid(w.pose),"Invalid real test spot");
        w.showPlayer=false;
        check(first(w,camera.update(w,false,1.6)),"View leaked while disabled");
        gather(w.pose);
        // Both eye heights. Check the low lens's forward offset as well as
        // all four near-plane corners against the actual static triangles.
        for (bool avatar:{false,true}) for (int q=0;q<4;q++) for (double pitch:{-1.535,-1.20,-.70}) {
            w.showPlayer=avatar;
            w.pose.yaw=cases[i].yaw+q*M_PI/2;
            w.pose.pitch=pitch;
            auto v=camera.update(w,false,1.6);
            check(first(w,v),"Downward view changed in first person");
            Projection p(v,1.6);
            D from=eye(v.eye);
            if (avatar) for (auto& tri:nearby)
                check(!tri.hit(feet(w.pose)+D{0,lowEye,0},from),"Forward eye offset penetrated a surface");
            for (int side:{-1,1}) for (int up:{-1,1}) {
                D corner=from+(p.forward+p.right*side+p.up*up)*.055;
                for (auto& tri:nearby)
                    check(!tri.hit(from,corner),"First-person near plane intersects a surface");
                down++;
            }
        }
        // Both instantaneous camera resets and continuous orbits. In the
        // latter, the spring must be safe during every intermediate frame.
        w.showPlayer=true;
        w.thirdPerson=true;
        constexpr int orbits=96;
        for (int k=0;k<32+orbits+24;k++) {
            const int portrait=k-(32+orbits);
            if (portrait<0) {
                w.framing=1;
                w.pose.yaw=cases[i].yaw+(k<32?k*M_PI/8:(k-32)*2*M_PI/orbits);
                w.pose.pitch=k<16?0.:(k<32?(k%2?-.66:.50):std::clamp(cases[i].pitch+std::sin((k-32)*.17),-1.53,1.53));
            } else {
                // Add a full sweep at maximum framing and a continuous
                // near/far pass without replacing any of the default views.
                w.framing=portrait<12?2.4:1.+.7*(1+std::cos((portrait-12)*M_PI/6));
                w.pose.yaw=cases[i].yaw+portrait*M_PI/6;
                w.pose.pitch=portrait<12?0.:1.3*std::sin(portrait*.52);
            }
            w.clock+=1./60.;
            const double aspect=k<16 || k>=32?1.6:(k%2?.68:2.33);
            auto t0=Timer::now();
            auto v=camera.update(w,true,aspect,k<=32 || (portrait>=0 && portrait<12));
            (k?cost:cold).push_back(elapsed(t0));
            framed(w,v,aspect);
            if (portrait<0) check(v.lens==1,"Framing leaked into normal movement");
            if (i<spots && k==32) spotViews+=v.thirdPerson && v.opacity>0;
            D from=firstEye(w),lens=eye(v.eye);
            D freeEye=eye(freeCamera.update(w,true,aspect,true).eye);
            bool screen=false,window=false,displaced=!atEye(w,v);
            bool probe=k<16 || (portrait>=0 && portrait<12);
            Projection p(v,aspect);
            for (auto& tri:nearby) {
                if (probe && tri.hit(from,freeEye)) { screen=true; window|=tri.glass; }
                if (displaced) check(!tri.hit(from,lens),"Camera crossed an actual triangle");
                // Keep checking the near rectangle when a wall or railing
                // forces a settled first-person eye in the middle of a turn.
                for (int s:{-1,1}) for (int up:{-1,1})
                    check(!tri.hit(from,lens+(p.forward+p.right*s+p.up*up)*.055),"Near plane crossed a triangle");
            }
            rays+=displaced?5:4;
            visible+=v.thirdPerson && v.opacity>0;
            if (probe && screen) {
                check(!v.thirdPerson || simd_length(lens-from)<simd_length(freeEye-from)-.02,"Missed an actual occluder");
                blocked++; glass+=window;
            }
        }
    }

    // Exercise the two independent signs from the actual 4F jump targets.
    // Their centres and clear apertures come from departures.counter_faces.
    if (scene[@"counterViews"]) {
        constexpr double focus=2.1745;
        size_t count=0,following=0;
        for (int i=0;i<224;i++) {
            check(w.warpCounter(i) && w.valid(w.pose),"Missing check-in approach");
            check(w.framing==1 && w.zoom==1,"Counter inherited magnification");
            gather(w.pose);
            const double pitch=w.pose.pitch;
            const double lift=1.65+focus*std::tan(pitch);
            w.pose.pitch=Camera::aim(pitch,focus);
            D forward={sin(w.pose.yaw),0,-cos(w.pose.yaw)};
            D right={cos(w.pose.yaw),0,sin(w.pose.yaw)};
            D desk=feet(w.pose)+forward*focus;
            double side=(i%28<14?-1.:1.)*(i%2?-1.:1.);
            for (double aspect:{.55,1.,1.6,21./9.}) for (bool request:{false,true}) {
                w.thirdPerson=request;
                auto v=camera.update(w,request,aspect,true);
                framed(w,v,aspect);
                if (!request) {
                    check(first(w,v),"First-person counter changed mode");
                    check(std::abs(lowEye+(focus-inset)*std::tan(v.pitch)-lift)<1e-6,"Counter aim drifted");
                }
                following+=v.thirdPerson;
                D from=eye(v.eye);
                Projection p(v,aspect);
                for (bool plate:{false,true}) {
                    D centre=plate?desk+forward*.0165+right*(.797*side)+D{0,2.465,0}:desk+D{0,2.309,0};
                    check(std::any_of(nearby.begin(),nearby.end(),[&](const Triangle& tri) {
                        return tri.hit(centre-.0008*forward,centre+.0008*forward);
                    }),"Expected counter sign face not found");
                    for (int x:{-1,0,1}) for (int y:{-1,0,1}) {
                        D point=centre+x*(plate?.162:.4615)*right+D{0,y*(plate?.100:.254),0};
                        D dir=point-from;
                        double z=simd_dot(dir,p.forward);
                        double u=simd_dot(dir,p.right)/simd_length_squared(p.right)/z;
                        double t=simd_dot(dir,p.up)/simd_length_squared(p.up)/z;
                        check(z>.055 && std::abs(u)<.985 && std::abs(t)<.92,"Counter sign cropped");
                        if (v.thirdPerson) check(t>.2,"Counter sign hidden by avatar");
                        // Stop just before the sign face, inside its trim.
                        D sample=centre+.98*(point-centre)-.0008*forward;
                        for (auto& tri:nearby) if (tri.hit(from,sample)) {
                            std::fprintf(stderr,"Follow: %c%d, %s, aspect %.2f, third %d\n",
                                'A'+i/28,1+i%28,plate?"number":"screen",aspect,v.thirdPerson);
                            throw std::runtime_error("Counter sign obscured");
                        }
                        count++;
                    }
                }
            }
        }
        check(following>0,"Check-in never opened the follow camera");
        std::printf("Follow: 224 counters, %zu clear sightlines, %zu follow views\n",count,following);
    }
    auto stats=[](auto& measurements,double percentile){
        std::sort(measurements.begin(),measurements.end());
        return measurements[size_t((measurements.size()-1)*percentile)];
    };
    std::printf("Follow: %zu spots (%zu open) + %zu ramps (%zu oblique), %zu/%zu third person, %zu wall rays (%zu glass), %zu lens + %zu downward segments clear\n",
        spots,spotViews,cases.size()-spots,oblique,visible,cold.size()+cost.size(),blocked,glass,rays,down);
    std::printf("Follow: build %.3f ms, memory %.2f -> %.2f MiB, first per visit P95 %.3f ms, update CPU P50/P95/P99 %.3f / %.3f / %.3f ms\n",
        buildTime/1000,initial/1048576.,camera.bytes()/1048576.,stats(cold,.95)/1000,
        stats(cost,.5)/1000,stats(cost,.95)/1000,stats(cost,.99)/1000);
    check(visible && blocked && glass,"Insufficient real exposure and occlusion coverage");
}
} // namespace

int main(int argc,char** argv) {
    @autoreleasepool {
        try {
            synthetic();
            if (argc<2) real(@"Assets/Cooked");
            for (int i=1;i<argc;i++) real([NSString stringWithUTF8String:argv[i]]);
        } catch (const std::exception& e) {
            std::fprintf(stderr,"Follow: %s\n",e.what());
            return 1;
        }
    }
    return 0;
}
