// A real-time cut of the native simulation. The previews change only the camera
// framing and edit points; no UI, time compression, substitute meshes or audio.
#import "Renderer/Renderer.hpp"
#import "World/Walkthrough.hpp"
#include "App/Movement.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <numbers>
#include <span>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

double kixProcessStart=0;
namespace {
constexpr int hz=60;
constexpr double dt=1./hz,rad=M_PI/180.;
enum class Track { Guide, Floor, Elevator, Train, Window, Flight, Approach };
struct Mark {
    Track kind;
    double at=0; // guide Y, lift trip seconds or northbound train X
    Pose pose{};
    int target=0;
    double zoom=1.;
};
constexpr Mark guideAt(double y){return {Track::Guide,y};}
constexpr Mark floorAt(double x,double y,double z){return {Track::Floor,0,{x,y,z}};}
constexpr Mark island(char letter,double dx,double y){
    return {Track::Floor,0,{dx,y,0},letter-'A'+1};
}
constexpr Mark liftAt(double t){return {Track::Elevator,t};}
constexpr Mark trainAt(double x){return {Track::Train,x};}
constexpr Mark window(int gate){return {Track::Window,0,{},gate};}
constexpr Mark tracking(int i,double phase,double zoom){return {Track::Flight,phase,{},i,zoom};}
struct Shot {
    const char *title;
    int seconds;
    Mark mark;
    double vx,vy; // world-space m/s, excluding the moving tread or vehicle
    double yaw0,pitch0,yaw1,pitch1;
    double hold=0; // seconds to read the sign after both the walk and the pan settle
    double framing=1.; // in-game follow framing, independent of aircraft zoom
};

// Start 5.15 m beyond the upper comb plate of the 30-degree arrivals escalator.
constexpr auto descent=floorAt(-17.35,-24.4,-11.7-5.15/std::numbers::sqrt3);

// The guide gives a reproducible cue point, including the position of the train.
// The architectural cut uses a deliberate 1.4 m/s pace for reading signs.
// Angles remain unwrapped through north so a small pan never turns into a spin.
constexpr Shot airportShots[]={
    {"关西机场站",       4, guideAt(-131.2),                   0, 1.36,   21,  2,  -5,  2},
    {"车站 · T1 方向",          4, guideAt(-98.1),                   0, 1.34,    9,  2,  22,  4},
    {"E 连廊 · 夏日提灯",   8, guideAt(-85.2),                   0, 1.37,    4,  3,  15, 16},
    {"连桥下的接驳车道",    4, guideAt(-65.4),                   0, 1.16,   31, -3,  72, -8},
    {"回望关西机场站",     6, floorAt(5.15,-46.7,-11.7),     .0, -.84, -146,  9,-172, 11,.7},
    {"1 号航站楼入口",    5, guideAt(-42.2),                   0, 1.37,    7,  6,  -2,  3},
    {"Canyon 中庭",      5, floorAt(7.2,-15.8,-11.7),           0, 1.28,   69,  3,  91, 19},
    {"下行扶梯",         3, descent,                           -.98, 0,  -93,-20, -105, -9},
    {"一楼国际到达",      4, floorAt(10.85,-10.36,-18.6),    -.22, 1.10,  -15,  9, -29,  4},
    {"玻璃电梯",         3, liftAt(1.12),                      0,    0,  180,  5, 153,  0},
    {"穿过中庭",         6, liftAt(5.58),                      0,    0,  104,  3,  93,-12},
    {"三楼回廊",         4, liftAt(16.2),                   -.56, 1.03,  -48, -2, -66,  2},
    {"四楼扶梯上口",      4, floorAt(-34.,-22.5,0),                    1.12, 0,   63, 20,  42, 11},
    {"中庭俯瞰",         4, floorAt(-12.78,-10.12,0),         0,    0,   81,-17,  94, 10},
    {"屋架支座",         3, floorAt(10.48,2.15,0),           .43,  .86, -128,-13,-134,  8},
    {"国际出发大厅",      5, floorAt(7.11,4.15,0),                  .042, 1.35,    0, 21,   0, 11},
    {"值机柜台",         3, island('D',4.61,19.75),             0,  .49,  -60, -2, -89, -6},
    {"国际出发口",        3, floorAt(0,43.5,0),                 -.19, 1.17,   -6,  4,   1,  1},
    {"三楼出境审查",      3, floorAt(-63.85,53.01,-4.8),                    0, -.91,  178, -6, 186,  0},
    {"国际商业区",        5, floorAt(-16.4,99.14,-11.7),    -1.21,    0,  -109,  2,-151,  0},
    {"Wing Shuttle 月台",3, floorAt(-155.1,90.625,-4.8),   -1.10, -.42, -141,  3,-165,  2},
    {"Wing Shuttle 北翼",4, trainAt(-193.2),                   0,    0,  -36,  1,  -6,  1},
    {"北翼候机厅",        4, floorAt(-714.4,101.71,-11.7),  -1.27,    0,  -87, 10, -66,  4},
    {"20 号登机口",      4, floorAt(-52.8,100.37,-11.7),        .4,  .95,   39, 12,  16,  2},
    {"20 号机位 · CZ390",4, window(20),                         0,    0,   -5, -2,  3,  1},
    {"北翼 · 13 号机位",  4, window(13),                         0,    0,   -3, -1,  2, -2},
    {"南翼 · 32 号机位",  4, window(32),                         0,    0,   -3,  1,  3, -2},
    {"塔台观景层",        4, floorAt(498,-156.93,60.15),         0,    0,  -18, -8,  7, -6},
    {"LJ251 · 进近",      5, tracking(3,-22.,42.),               0,    0,    0,  0,  0,  0},
    {"JL894 · 接地",      7, tracking(4,-3.,44.),                0,    0,    0,  0,  0,  0},
    {"VN334 · 减速",      5, tracking(5,14.,41.),                0,    0,    0,  0,  0,  0},
    {"ZE916 · 滑行",      5, tracking(1,-54.,40.),               0,    0,    0,  0,  0,  0},
    {"HO1620 · 离地",     7, tracking(0,-3.,32.),                0,    0,    0,  0,  0,  0},
    {"CX565 · 收轮爬升",   9, tracking(2,1.,18.),                0,    0,    0,  0,  0,  0}
};

// 4F only. Stay at the standard eye height and focal length, even in the
// narrow lane between a baggage belt and the queue rail. Desk numbers and
// centre lines follow the counter views in Headless.mm.
constexpr Shot deskShots[]={
    // title                s   start (metres)               vx    vy     yaw/pitch       hold
    {"四楼国际出发大厅",      4, floorAt(7.20,  7.65,0),       0, 1.27,    0, 16,   0,  6},
    {"E 岛 · 航司指引",      3, island('E',-6.28,11.67),     .56,  .75,   39, 11,  35, 16, .45},
    {"E 岛 · 自助与人工服务", 3, island('E',0.69,14.26),    -.34,  .53,  -13, 11,  -1, 18, .75},
    {"A 岛 · 航司选择",      3, island('A',0,14.71),   .242, .442,    0,-23,   0,-30, .85},
    {"D 岛 · 自助值机",      3, island('D',7.19,15.54),    -.38,  .35,  -43, -6, -51,-21, .70},
    {"D 岛 · 行李托运区",    3, island('D',4.54,24.27),       0, 1.06,  -25,  5, -58, -3},
    {"自助托运机",           3, island('D',3.41,27.24),    -.13,  .13,  -78,-14, -91,-33, .80},
    {"D19 · 自助托运行李",   3, island('D',3.43,25.91),    -.13, -.21,  -97, 12, -90, 37, .85},
    {"JAL GLOBAL CLUB · D7",   3, island('D',-3.37,28.34),    .09,  .29,   63, 17,  90, 37, .85},
    {"全日空 · 商务舱与经济舱",3, island('D',-4.68,38.21),   .26,  .22,   75,  6,  90, 18, .85},
    {"全日空 ANA · D12",    3, island('D',-3.38,37.04),     .09,  .35,   75, 21,  89, 34, .80},
    {"中国国际航空 · F15",    3, island('F',3.38,18.95),   -.10, -.165,-103, 15, -90, 37, .90},
    {"国航 CA858 · F20 与 F21",3, island('F',4.72,27.55),  -.28,  .45,  -67,  7, -90, 18, .95},
    {"吉祥航空 · G11 与 G12",3, island('G',-4.484,36.855), .16,  .08,   90, 13,  92, 15, .75},
    {"E 岛 · 值机长廊",      3, island('E',4.55,19.02),       0, 1.17,  -20,  4, -36,  1},
    {"行李秤与柜面",         2, island('E',3.41,23.97),    -.13,  .07,  -86,-26, -98,-37, .50},
    {"国泰航空 · E18 与 E19",4, island('E',4.85,23.95),    -.18,  .38,  -71,  7, -90, 12,1.20}
};
constexpr int lengthInSeconds(std::span<const Shot> shots){
    int total=0;
    for(const auto& shot:shots)total+=shot.seconds;
    return total;
}
static_assert(lengthInSeconds(airportShots)==155);
static_assert(lengthInSeconds(deskShots)==52);

// Use the same edit for route checks, chapter keyframes and pixel output.
constexpr Shot approachShot[]={
    {"关西机场站 · E 连桥 · T1",69,{Track::Approach},0,0,0,0,0,0},
};
// Recorded with the same W / Shift response as the window. A held
// camera turn at the end of a walk shows the character from the front.
constexpr Shot playerShots[]={
    {"NASA · 关西机场站",  9,floorAt(0,-137.7,-11.7),0,0,0, 3, 169,8,4.3,1.45},
    {"站前广场 · 回望站名",  3,{Track::Approach,0,{-5.07,-67.2,-11.7},0,1.8},0,0,161.7,23.49,161.7,23.49,3},
    {"D 连桥 · 自然光",     7,floorAt(-7.8,-55.8,-11.7),0,0,0,3,153,3,3.3,1.7},
    {"进入 T1",          6,floorAt(6.2,-35.1,-11.7),0,0,0,2,0,10,.35},
    {"代入 NASA",        5,floorAt(7.2,4.3,0),0,0,0,-76,0,11,1.2},
    {"国际出发大厅",       8,floorAt(7.2,4.3,0),0,0,0,5,-194,9,4.5,1.48},
    {"NASA · 加油与挥手", 11,floorAt(7.11,4.018,0),0,0,0,0,165,0,11,2.4},
};
// Reuse the in-game boom and steering. A full turn at eye level shows
// how the fringe, gaze and self shadow read from both sides in fixed light.
constexpr Shot orbitShots[]={
    {"关西机场站 · 环视",  12,floorAt(0,-124.1,-11.7),0,0,0,5,360,5,12,2.25},
    {"连桥 · 环视",       12,floorAt(-7.8,-54.4,-11.7),0,0,0,0,-360,0,12,2.4},
    {"出发大厅 · 环视",    12,floorAt(7.11,4.018,0),0,0,0,0,360,0,12,2.4},
};
bool enabled(const char *name){
    const char *flag=std::getenv(name);
    return flag && std::string_view(flag)=="1";
}
const bool desks=enabled("KIX_REEL_DESKS"),approach=enabled("KIX_REEL_STATION");
const bool orbit=enabled("KIX_REEL_ORBIT"),player=orbit||enabled("KIX_REEL_PLAYER");
const std::span<const Shot> shots=orbit ? std::span<const Shot>{orbitShots}
                               : player ? std::span<const Shot>{playerShots}
                               : approach ? std::span<const Shot>{approachShot}
                               : desks ? std::span<const Shot>{deskShots}
                                       : std::span<const Shot>{airportShots};
const int reelSeconds=lengthInSeconds(shots);
void chapters(){
    int t=0;
    std::puts(player?";FFMETADATA1\ntitle=KIX · NASA"
                   :approach?";FFMETADATA1\ntitle=KIX · 关西机场站到 T1"
                   :desks?";FFMETADATA1\ntitle=KIX · T1 四楼国际值机大厅"
                   :";FFMETADATA1\ntitle=KIX · 关西国际机场 T1");
    for(const auto& shot:shots){
        std::printf("[CHAPTER]\nTIMEBASE=1/1000\nSTART=%d\nEND=%d\ntitle=%s\n",
                    t*1000,(t+shot.seconds)*1000,shot.title);
        t+=shot.seconds;
    }
}
void demand(bool ok,const char *message){
    if(!ok)throw std::runtime_error(message);
}
double smooth(double t){
    t=std::clamp(t,0.,1.);
    return t*t*(3.-2.*t);
}

// Run one uninterrupted 1F -> 3F lift trip. Its door timing, boarding, vertical
// acceleration and walk to the exit all come from World::moveLift.
World prepareLift(NSDictionary *scene){
    NSArray* l=scene[@"lift"];
    demand(l.count==6,"This reel requires the four-stop Canyon lift");
    World w(scene);
    NSArray *lobby=scene[@"liftLobby"];
    w.pose={[l[0] doubleValue],lobby?[lobby[0] doubleValue]:1.4,[l[5] doubleValue],M_PI,0};
    demand(w.callLift(1),"Cannot call the lift to prepare the 1F shot");
    for(int i=0;i<30*hz&&w.inLift();++i)w.update(dt,{});
    demand(w.liftFloor()==1&&w.callLift(3,true),"Lift did not board on level 1");
    return w;
}

template<class Sample> void sequence(NSDictionary* scene,Sample sample,bool diagnostics){
    World guide(scene);
    if(player){
        for(auto& shot:shots){
            World w=guide;
            w.showPlayer=shot.mark.kind!=Track::Approach;
            w.thirdPerson=w.showPlayer && shot.pitch0>-45;
            w.zoom=shot.mark.zoom;
            w.pose=shot.mark.pose;
            w.pose.yaw=shot.yaw0*rad;
            w.pose.pitch=shot.pitch0*rad;
            if(w.thirdPerson)w.magnify(shot.framing);
            kix::Movement m;
            const double stop=shot.seconds-shot.hold;
            for(int i=0;i<shot.seconds*hz;i++)@autoreleasepool{
                demand(w.valid(w.pose),"Player camera left the walking surface");
                sample(w,i);
                const double t=i*dt;
                const double pan=orbit ? t/shot.seconds : w.thirdPerson&&stop==0 ? smooth(t/1.55) :
                    w.thirdPerson?smooth((t-stop)/(shot.hold*.84)):smooth((t-.7)/2.9);
                Input in{};
                in.yaw=float(std::lerp(shot.yaw0,shot.yaw1,pan)*rad-w.pose.yaw);
                in.pitch=float(std::lerp(shot.pitch0,shot.pitch1,pan)*rad-w.pose.pitch);
                in.forward=t>=.28&&t<stop?1:0;
                in.fast=w.thirdPerson && t>1.7 && t<stop-.65;
                in.pace=float(m.stride(dt,in.forward,0,in.fast));
                Pose before=w.pose;
                w.update(dt,in);
                demand(!in.forward || std::hypot(w.pose.x-before.x,w.pose.y-before.y)>=dt*in.pace-1e-5,
                       "Keyboard route hit a fixture");
            }
            if(diagnostics)std::fprintf(stderr,"%s -> %.2f, %.2f, %.2f\n",shot.title,w.pose.x,w.pose.y,w.pose.z);
        }
        return;
    }
    if(approach){
        // Uncut: the same camera and simulated time as pressing G in the app.
        Walkthrough route;
        route.begin(guide);
        for(int i=0;i<reelSeconds*hz;++i) @autoreleasepool{
            demand(route.running && !route.failed && guide.valid(guide.pose),"Station guide left the walkable deck");
            if(diagnostics && !(i%120)) std::fprintf(stderr,"%4.1fs  %7.2f %7.2f  %7.2f°\n",
                                                    i*dt,guide.pose.x,guide.pose.y,guide.pose.yaw/rad);
            sample(guide,i);
            route.advance(guide,dt);
        }
        demand(guide.pose.y> -26 && guide.pose.y<0,"Station guide did not end in T1");
        return;
    }
    World elevator=desks?guide:prepareLift(scene);
    const double doorY=desks?0:[scene[@"lift"][1] doubleValue]+.58;
    Walkthrough route;
    if(!desks)route.begin(guide);
    int liftFrame=0,timeline=0;
    for(const auto& shot:shots) @autoreleasepool{
        const Mark& cue=shot.mark;
        if(diagnostics)std::fprintf(stderr,"%02d:%02d  %-24s  ",timeline/60,timeline%60,shot.title);
        // Use the first crossing of each physical landmark. A shorter or longer
        // approach leaves the framing of the following shots unchanged.
        if(cue.kind==Track::Guide||cue.kind==Track::Train){
            auto reached=[&]{
                if(cue.kind==Track::Train)return guide.riding()&&guide.trainX[0]<=cue.at;
                return guide.pose.y>=cue.at;
            };
            while(!reached()){
                demand(route.running&&!route.failed,"Guided tour stopped before cue");
                route.advance(guide,dt);
            }
            // One guide tick at 5.4 m/s or one northbound train tick at 30 km/h.
            const bool rail=cue.kind==Track::Train;
            const double overshoot=rail?cue.at-guide.trainX[0]:guide.pose.y-cue.at;
            demand(overshoot<=(rail?30./3.6:5.4)*dt+.001,"Guide passed cue before its shot");
        }else if(cue.kind==Track::Elevator){
            const int target=int(std::lround(cue.at*hz));
            demand(target>=liftFrame,"Out-of-order elevator cue");
            while(liftFrame<target){elevator.update(dt,{});++liftFrame;}
        }
        World w=cue.kind==Track::Elevator?elevator:guide;
        if(cue.kind==Track::Floor){
            w.warp(0); // discard any in-progress shuttle state before the cut
            w.pose=cue.pose;
            if(cue.target){
                int a=(cue.target-1)*28;
                demand(w.warpCounter(a),"Missing first counter");
                double x=w.pose.x;
                demand(w.warpCounter(a+14),"Missing opposite counter");
                x=(x+w.pose.x)*.5;
                w.pose=cue.pose;
                w.pose.x+=x;
            }
        }
        if(cue.kind==Track::Window)demand(w.atWindow(cue.target),"Unavailable stand lens");
        if(cue.kind==Track::Flight) {
            demand(w.watch(cue.target,cue.at),"Unavailable flight");
            w.magnify(cue.zoom/w.zoom);
        }
        const Pose reference=cue.kind==Track::Window ? w.pose : Pose{};
        if(diagnostics)std::fprintf(stderr,"(%7.2f,%7.2f,%7.2f)  ",w.pose.x,w.pose.y,w.pose.z);
        demand(w.riding()==(cue.kind==Track::Train),"Shuttle cue missed train");
        if(cue.kind==Track::Elevator&&(shot.vx!=0||shot.vy!=0))
            demand(!w.inLift()&&w.liftFloor()==3,"Public arcade cue before 3F arrival");
        const double speed=std::hypot(shot.vx,shot.vy);
        demand(speed<=1.4,"Insert exceeds ordinary walking speed");
        const int count=shot.seconds*hz;
        const double movingFrames=count-1-shot.hold*hz;
        demand(movingFrames>0,"Shot too short for reading hold");
        for(int i=0;i<count;++i) @autoreleasepool{
            const double u=smooth(double(i)/movingFrames);
            if(cue.kind==Track::Flight) {
                demand(w.follow==cue.target && w.inTower(),"Lost tower tracking");
            } else {
                w.pose.yaw=reference.yaw+rad*std::lerp(shot.yaw0,shot.yaw1,u);
                w.pose.pitch=reference.pitch+rad*std::lerp(shot.pitch0,shot.pitch1,u);
            }
            Pose a=w.pose;
            if(cue.kind==Track::Train)demand(w.riding(),"Shuttle trip ended during the shot");
            if(cue.kind==Track::Elevator&&speed==0)demand(w.inLift(),"Lift trip ended during the shot");
            if(w.inLift()){
                demand(std::abs(w.pose.z-w.liftZ)<.001,"Lift passenger left the moving cabin");
                if(std::abs(a.y-doorY)<.22)demand(w.liftDoors>.99,"Lift doors closed across the capture path");
            }else if(w.riding()){
                demand(std::abs(a.x-w.trainX[0])<.001&&std::abs(a.y-w.rail.trainY[0])<.01,"Passenger left train");
            }else demand(w.valid(a),"Unwalkable camera position");
            sample(w,i);
            // Ease into the opening walk and settle on a still final sightline.
            double envelope=1.;
            if(timeline==0)envelope=smooth(i*dt/.7);
            if(shot.hold>0)envelope*=smooth((movingFrames-i)*dt/.82);
            else if(timeline+shot.seconds==reelSeconds)envelope=smooth((count-i)*dt/1.15);
            Input in{};
            const double c=std::cos(a.yaw),s=std::sin(a.yaw);
            in.forward=float((shot.vx*s+shot.vy*c)*envelope/1.4);
            in.right=float((shot.vx*c-shot.vy*s)*envelope/1.4);
            w.update(dt,in);
            if(speed>0){
                double along=((w.pose.x-a.x)*shot.vx+(w.pose.y-a.y)*shot.vy)/(speed*dt);
                demand(along>=speed*envelope-.001,"Walking camera collided with a fixture");
            }
        }
        if(cue.kind==Track::Elevator){elevator=w;liftFrame+=count;}
        if(diagnostics)std::fprintf(stderr,"-> (%7.2f,%7.2f,%7.2f)\n",w.pose.x,w.pose.y,w.pose.z);
        timeline+=shot.seconds;
    }
    if(diagnostics)std::fprintf(stderr,"Checked %zu cuts, %d simulation frames, %d seconds\n",
                               std::size(shots),timeline*hz,timeline);
}

void film(NSDictionary *scene, int width, int fps) {
    const int height=width*5/8;
    id<MTLDevice> device=MTLCreateSystemDefaultDevice();
    demand(device!=nil,"Metal is unavailable");
    Renderer renderer(device,scene);
    renderer.quality=2;
    auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                                                              width:width height:height mipmapped:NO];
    desc.storageMode=MTLStorageModeShared;
    desc.usage=MTLTextureUsageRenderTarget;
    struct Slot {id<MTLTexture> frame; id<MTLCommandBuffer> command;};
    std::array<Slot,3> ring{};
    for(auto& slot:ring){
        slot.frame=[device newTextureWithDescriptor:desc];
        demand(slot.frame!=nil,"Cannot allocate output frame");
    }
    std::vector<uint8_t> pixels(size_t(width)*height*4);
    int queued=0, written=0;
    auto writeNext=[&]{
        Slot& s=ring[written%ring.size()];
        [s.command waitUntilCompleted];
        demand(s.command.status==MTLCommandBufferStatusCompleted,"Metal render failed");
        [s.frame getBytes:pixels.data() bytesPerRow:width*4 fromRegion:MTLRegionMake2D(0,0,width,height) mipmapLevel:0];
        demand(std::fwrite(pixels.data(),1,pixels.size(),stdout)==pixels.size(),"Cannot write frame");
        s.command=nil;
        ++written;
    };

    sequence(scene,[&](const World& w,int frame){
        if(frame%(hz/fps))return;
        if(queued-written==int(ring.size()))writeNext();
        Slot& s=ring[queued%ring.size()];
        // Run one full eight-sample temporal jitter cycle at the new viewpoint
        // before recording. Nothing from this pre-roll advances the simulation.
        if(!frame)renderer.resetHistory();
        if(!frame){
            double deadline=CACurrentMediaTime()+6.;
            while(!renderer.prepare(w,true)){
                demand(CACurrentMediaTime()<deadline,"Missing high-resolution page");
                [NSThread sleepForTimeInterval:.001];
            }
        }
        if(!frame)for(int i=0;i<8;i++){
            auto cmd=renderer.draw(w,s.frame);
            [cmd waitUntilCompleted];
            demand(cmd.status==MTLCommandBufferStatusCompleted,"Metal history warm-up failed");
        }
        s.command=renderer.draw(w,s.frame);
        ++queued;
    },true);
    while(written<queued)writeNext();
    demand(written==reelSeconds*fps && !std::fflush(stdout),"Incomplete video stream");
    std::fprintf(stderr,"Rendered %d frames, %.1f seconds at %d fps\n",written,double(written)/fps,fps);
}
}

int main(int argc,const char **argv) {
    @autoreleasepool {
        if(argc==2 && std::string(argv[1])=="--duration"){
            std::printf("%d\n",reelSeconds);
            return 0;
        }
        if(argc==2 && std::string(argv[1])=="--chapters"){
            chapters();
            return 0;
        }
        try {
            kixProcessStart=CACurrentMediaTime();
            if(argc==2 && std::string(argv[1])=="--check"){
                sequence(loadScene(),[](const World&,int){},true);
                return 0;
            }
            demand(argc==3,"Usage: KIX width fps | --duration | --chapters | --check");
            const int width=std::atoi(argv[1]), fps=std::atoi(argv[2]);
            demand(width>=320 && width<=3840 && width%16==0,"Width must be a multiple of 16 from 320 to 3840");
            demand(fps>0 && hz%fps==0,"FPS must divide 60");
            film(loadScene(),width,fps);
            return 0;
        } catch(const std::exception& e){
            std::fprintf(stderr,"Reel failed: %s\n",e.what());
            return 1;
        }
    }
}
