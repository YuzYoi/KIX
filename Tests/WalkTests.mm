// Run via KIX --test. Set KIX_WALK_REPLAY=trip:42 or fuzz:123 for a single seed.
#import "World/World.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>

namespace {
constexpr double L2=-11.7, L4=0, platformZ=-4.8, R=.25;
constexpr double stops[]={158.4,432,748.8};
constexpr int stressCount=10000, tripCount=1000;

// Fixed integer generator so failure traces can be replayed across library versions.
struct Generator {
    uint32_t state;
    unsigned next() {
        state ^= state << 13; state ^= state >> 17; state ^= state << 5;
        return state;
    }
    double uniform(double a,double b) { return a+(b-a)*(next()/4294967296.); }
};
struct Rect { double x,y,u,v,z; };
struct Run { double x,y,z,dx,dy,dz,w,speed; };
double value(NSArray *a,int i) { return [a[i] doubleValue]; }

// An independent brute-force check against the entire cooked collision set.
// Does not share cell lookup, ramp selection, or clearance code with World.
struct Geometry {
    std::vector<Rect> walk, block;
    std::vector<Run> ramp;
    explicit Geometry(NSDictionary *scene) {
        for (NSString *group in @[@"walk",@"block"]) {
            auto &dst=[group isEqual:@"walk"]?walk:block;
            for (NSArray *a in scene[group])
                dst.push_back({value(a,0), value(a,1), value(a,2), value(a,3), value(a,4)});
        }
        for (NSArray *a in scene[@"ramp"]) {
            double x=value(a,0),y=value(a,1),z=value(a,2);
            ramp.push_back({x,y,z,value(a,3)-x,value(a,4)-y,value(a,5)-z,value(a,6),value(a,7)});
        }
        if (walk.empty() || block.empty() || ramp.empty()) throw std::runtime_error("Missing collision data");
    }
    bool supported(double x,double y,double z,double tolerance) const {
        for (auto &f:walk)
            if (x>=f.x && x<=f.u && y>=f.y && y<=f.v && std::abs(z-f.z)<tolerance) return true;
        for (auto &r:ramp) {
            double t=((x-r.x)*r.dx+(y-r.y)*r.dy)/(r.dx*r.dx+r.dy*r.dy);
            if (t>=0 && t<=1 && std::abs(z-r.z-r.dz*t)<tolerance &&
                std::hypot(x-r.x-r.dx*t,y-r.y-r.dy*t)<r.w*.5+1e-8) return true;
        }
        return false;
    }
    bool clear(Pose p) const {
        if (!supported(p.x,p.y,p.z,.001)) return false;
        for (auto &r:block) {
            if (p.x<r.x-R || p.x>r.u+R || p.y<r.y-R || p.y>r.v+R || std::abs(p.z-r.z)>.24) continue;
            const double dx=std::max({0.,r.x-p.x,p.x-r.u}),dy=std::max({0.,r.y-p.y,p.y-r.v});
            if (dx*dx+dy*dy<R*R-1e-8) return false;
        }
        return supported(p.x+R,p.y,p.z,.18) && supported(p.x-R,p.y,p.z,.18) &&
               supported(p.x,p.y-R,p.z,.18) && supported(p.x,p.y+R,p.z,.18);
    }
};
struct Failure { const char *problem; Pose pose; int segment; };

struct Trial {
    World world;
    Generator rng;
    int segment=0;
    Trial(const World &start,int seed) : world(start),rng{0xC0A5E001u+unsigned(seed)} {}
    void require(bool ok,const char *problem) const {
        if (!ok) throw Failure{problem,world.pose,segment};
    }
    void step(double dt,Input input) {
        const Pose p=world.pose;
        const double clock=world.clock;
        world.update(dt,input);
        const Pose q=world.pose;
        const double elapsed=world.clock-clock;
        require(std::abs(elapsed-std::min(dt,.08))<.00834,"bad update cadence");
        require(world.valid(q),"invalid foot position");
        require(std::hypot(q.x-p.x,q.y-p.y)<=(input.fast?6.1:2.1)*elapsed+1e-6,"movement discontinuity");
        require(std::abs(q.z-p.z)<=3.6*elapsed+.05,"floor discontinuity");
        require(std::abs(q.pitch)<M_PI/2,"inverted camera");
    }
    void fuzz(const Geometry &g,int seed) {
        // Initialise only once, then drive the same controls as the app. Bias
        // starting points to columns, narrow edges, ramp lips and belt rails.
        if (seed%4==0) world.warp(rng.next()%world.spots.size());
        else {
            bool found=false;
            for (int i=0;i<128 && !found;i++) {
                Pose p;
                if (seed%4==1) {
                    auto &r=g.ramp[rng.next()%g.ramp.size()];
                    double t=(rng.next()%2)?rng.uniform(0,1):rng.next()%2;
                    double d=rng.uniform(-.5*r.w+R,.5*r.w-R);
                    p={r.x+r.dx*t+(r.dx?0:d),r.y+r.dy*t+(r.dy?0:d),r.z+r.dz*t};
                } else {
                    bool wall=seed%4==2;
                    auto &pool=wall?g.block:g.walk;
                    auto &b=pool[rng.next()%pool.size()];
                    p={rng.uniform(b.x,b.u),rng.uniform(b.y,b.v),b.z};
                    double margin=rng.uniform(.25001,.54)*(wall?-1:1);
                    if (rng.next()%2) p.x=(rng.next()%2)?b.x+margin:b.u-margin;
                    else p.y=(rng.next()%2)?b.y+margin:b.v-margin;
                }
                if (world.valid(p)) {world.pose=p; found=true;}
            }
            require(found,"missing fuzz origin");
        }
        require(g.clear(world.pose),"blocked seed origin");
        constexpr double times[]={1./240,1./120,1./60,1./30,.075,.25};
        Input in{};
        for (segment=1;segment<=48;segment++) {
            if (segment%8==1) {
                in.forward=int(rng.next()%3)-1;
                in.right=int(rng.next()%3)-1;
                in.fast=rng.next()%3!=0;
                in.yaw=rng.uniform(-M_PI,M_PI);
                in.pitch=rng.uniform(-3.2,3.2);
            } else {
                in.yaw=rng.uniform(-.09,.09);
                in.pitch=rng.uniform(-.07,.07);
            }
            step(times[rng.next()%std::size(times)],in);
            require(g.clear(world.pose),"independent clearance");
        }
    }

    // No pose writes or jumps on through trips. Steer toward each target
    // using the same movement axes and timing accumulator as the player.
    void go(double x,double y,double z) {
        ++segment;
        const int direction=rng.next()%4;
        constexpr float axes[]={1,0,-1,0};
        int stale=0;
        double prev=1e6;
        for (int frame=0;frame<2400;frame++) {
            Pose p=world.pose;
            double d=std::hypot(x-p.x,y-p.y);
            if (d<.105) {require(std::abs(p.z-z)<.08,"wrong floor");return;}
            stale=(d<prev-1e-4)?0:stale+1;
            require(stale<24,"obstructed route");
            prev=d;
            Input in{};
            in.forward=axes[direction]; in.right=axes[(direction+3)%4];
            in.fast=d>1.0;
            in.yaw=std::remainder(std::atan2(x-p.x,y-p.y)-direction*M_PI_2-p.yaw,2*M_PI);
            step((4+rng.next()%6)/120.,in);
        }
        require(false,"walk timeout");
    }
    void ride(int side,int from,int to,bool skip=false) {
        ++segment;
        const int line=std::max(from,to)-1;
        const int track=(side>0)+line*2;
        Input turn;
        turn.yaw=(to>from?side:-side)*M_PI_2-world.pose.yaw;
        step(1./120,turn);
        require(world.platform()==from && world.line()==line && !world.action().empty(),"cannot board");
        const Pose entry=world.pose;
        world.interact();
        require(world.occupiedTrain()==track,"boarding failed");
        require(world.pose.x==entry.x && world.pose.y==entry.y,"teleported during boarding");
        double last=world.trainX[track];
        bool closed=false;
        for (int i=0;i<1180 && world.riding();i++) {
            Input in{1,-1,.003f,.001f,true};
            if (std::abs(last-side*stops[to])<1) in={}; // release controls before stepping off
            const Pose before=world.pose;
            world.update(.075,in);
            double x=world.trainX[track],door=world.doors[track];
            require(std::abs(x-last)<=.626 && (x-last)*(to-from)*side>=-1e-6,"train motion");
            require(std::hypot(world.pose.x-before.x,world.pose.y-before.y)<=.626,"passenger discontinuity");
            // One update spans nine physics ticks and can include both the
            // final part of braking and the first part of opening the door.
            bool atStop=std::abs(x-side*stops[from])<1e-6 || std::abs(x-side*stops[to])<1e-6;
            require(door>=0 && door<=1 && (door<1e-5 || atStop),"open door on track");
            if (door<1e-5) closed=true;
            if (door<1-1e-6 || !atStop)
                require(std::abs(world.pose.x-x)<1e-4 && std::abs(world.pose.y-world.rail.trainY[line])<1e-4,"rider drift");
            if (skip && closed && world.riding()) world.interact();
            last=x;
        }
        require(closed && !world.riding() && world.platform()==to && world.valid(world.pose) &&
                std::abs(world.pose.x-side*stops[to])<.01 && world.doors[track]>.999,"bad arrival");
    }
    void travel(int sign,int stop,bool up){
        const double base=sign*stops[stop],lower=base-18*sign;
        if(up){
            go(lower,99.14,L2);
            go(lower,world.rail.stairY,L2);
            go(base,world.rail.stairY,platformZ);
        }else{
            go(base,world.rail.stairY,platformZ);
            go(lower,world.rail.stairY,L2);
            go(lower,99.14,L2);
        }
    }
    void trip(int seed) {
        const int side=(seed%2)?1:-1;
        const Pose origin=world.pose;
        require(origin.y< -96 && !world.riding(),"station origin");
        auto lane=[&](){return 6.31+rng.uniform(-.6,.6);};
        const double crossing=side*7.2;
        go(rng.uniform(-.5,.5),-91,L2);
        go(side*lane(),-87.52,L2);
        go(side*lane(),-39.,L2);
        go(crossing,-32.1,L2);
        // D/E to C/F via the concourse; turn around at a different entrance.
        go(crossing,2.10,L2);
        go(side*64.8,2.10,L2);
        go(side*64.8,-23.45-side*.95,L2);
        go(side*37.40,-23.45-side*.95,L4);
        go(side*37.40,-20.82,L4);
        go(side*14.4,-20.82,L4);
        go(side*14.4,5.46,L4);
        go(rng.uniform(-.40,.40),5.46,L4);
        go(rng.uniform(-.40,.40),42.4,L4);
        // Landside entrance at x=0, airside threshold at x=-59.4.
        const int branch=(seed&2)?1:-1;
        const double stair=branch*64.8, passport=branch*18.;
        go(0,45.,L4);
        go(0,74.7,L4);
        go(stair+.95,74.7,L4);
        go(stair+.95,31.8,platformZ);
        go(passport,31.8,platformZ);
        go(passport,13.6,platformZ);
        go(-65.75,13.6,platformZ);
        go(-65.75,38.8,L2);
        go(-59.4,38.8,L2);
        for(auto& p:world.retailRoute)go(p.x,p.y,L2);
        if(seed%4<2){
            go(-79.2,87.81,L2);
            for(auto& p:world.retailCross)go(p.x,p.y,L2);
            go(7.2,87.81,L2);
        }
        go(7.2,99.14,L2);
        travel(side,0,true);
        for(int j:{0,1}){
            const int route=(j+(seed/2))%2, stop=1+route;
            go(side*stops[0],world.rail.platformY[route],platformZ);
            ride(side,0,stop);
            travel(side,stop,false);
            go(side*stops[stop],99.14,L2);
            travel(side,stop,true);
            go(side*stops[stop],world.rail.platformY[route],platformZ);
            ride(side,stop,0);
        }
        travel(side,0,false);
        go(7.2,99.14,L2);
        for(auto it=world.retailRoute.rbegin();it!=world.retailRoute.rend();++it)go(it->x,it->y,L2);
        // Choose the opposite bank and reverse every change in level.
        go(-59.4,38.8,L2);
        go(-63.85,38.8,L2);
        go(-63.85,13.6,platformZ);
        go(-passport,13.6,platformZ);
        go(-passport,31.8,platformZ);
        go(-stair-.95,31.8,platformZ);
        go(-stair-.95,74.7,L4);
        go(0,74.7,L4);
        go(0,45.,L4);
        go(0,5.46,L4);
        go(-side*14.4,5.46,L4);
        go(-side*14.4,-20.82,L4);
        go(-side*37.40,-20.82,L4);
        go(-side*37.40,-23.45-side*.95,L4);
        go(-side*64.8,-23.45-side*.95,L2);
        go(-side*64.8,-32.1,L2);
        go(-crossing,-32.1,L2);
        go(-side*lane(),-39,L2);
        go(-side*lane(),-88.6,L2);
        go(0,-93.,L2);
        go(origin.x,origin.y,origin.z);
    }
};

void testLift(const World &base,const Geometry &g,NSDictionary *scene) {
    auto require=[](bool ok,const char *why){
        if(!ok)throw std::runtime_error(std::string("Glass lift: ")+why);
    };
    World w=base;
    NSArray *data=scene[@"lift"],*lobby=scene[@"liftLobby"];
    require(w.liftFloor()<0 && !w.callLift(3),"called away from a landing");
    if(!data){
        w.pose={16.85,1.4,L4};
        require(w.liftFloor()<0 && !w.callLift(1),"legacy scene advertised a lift");
        return;
    }
    const double x=value(data,0),y=value(data,1);
    const double center=lobby?value(lobby,0):1.40,nearY=lobby?value(lobby,1):.35;
    const double farY=lobby?value(lobby,2):2.75,half=lobby?value(lobby,3):1.25;
    auto level=[=](int floor){return value(data,floor+1);};
    for(int from=1;from<=4;from++){
        const double z=level(from);
        w=base;
        for(Pose p:std::array<Pose,5>{{{x-half-.001,center,z},{x+half+.001,center,z},
                                      {x,nearY-.001,z},{x,farY+.001,z},{x,center,z+.05}}}){
            w.pose=p;
            require(w.liftFloor()<0 && !w.callLift(1+(from%4)),"call from outside lobby");
        }
        // Check the prompt against an independent sweep of the approach.
        // The stand itself can be clear while a 4F strut cuts off the path.
        auto checkApproach=[&](double dx,double v,int samples){
            w.pose={x+dx,v,z};
            bool clear=std::abs(dx)<=half && v>=nearY && v<=farY;
            for(int i=0;i<=samples && clear;i++){
                double s=double(i)/samples;
                clear=g.clear({std::lerp(w.pose.x,x,s),std::lerp(v,center,s),z});
            }
            require((w.liftFloor()==from)==clear,"prompt disagrees with approach clearance");
            if(!clear)require(!w.callLift(1+(from%4)),"boarding through an obstacle");
        };
        for(double u:{-.9,-.45,0.,.45,.9})for(double v:{nearY+.06,center,farY-.06})
            checkApproach(u*half,v,256);
        if(lobby && from==4){
            // Previously failed between two 4 cm samples at a truss corner.
            checkApproach(.322690386,1.784040057,4096);
            checkApproach(.223814183,.626549449,4096);
            checkApproach(.136517493,-.399673244,4096);
        }
        for(bool fast:{false,true}){
            double outside=farY+.15;
            w.pose={x,outside,z,M_PI};
            require(g.clear(w.pose) && w.liftFloor()<0,"gallery entrance");
            for(int i=0;i<300;i++)w.update(1./60.,{.forward=1,.fast=fast});
            require(w.valid(w.pose) && w.pose.y>=nearY-1e-6 && w.pose.y<nearY+.05 &&
                    !w.valid({x,y,z}),"walked into shaft or stopped before the door");
            require(w.liftFloor()==from,"lost call prompt while approaching the door");
            for(int i=0;i<300 && w.pose.y<center;i++)w.update(1./60.,{.forward=-1,.fast=fast});
            require(w.pose.y>=center && w.liftFloor()==from,"could not back away from door");
            for(int i=0;i<300 && w.pose.y<outside;i++)w.update(1./60.,{.forward=-1,.fast=fast});
            require(w.pose.y>=outside && w.liftFloor()<0 && g.clear(w.pose),"blocked gallery return");
        }
        for(int to=1;to<=4;to++){
            w=base;
            // On the top floor approach from the left of the diagonal
            // truss or from the right at the sill.
            double dx=(to%2?1:-1)*(half-.05);
            double startY=(from%2 || (lobby && from==4 && dx>0))?nearY+.07:farY-.07;
            w.pose={x+dx,startY,z,(to-1)*M_PI_2,.34};
            require(w.liftFloor()==from && !w.action().empty() && g.clear(w.pose),"lobby unavailable");
            require(!w.callLift(from) && !w.callLift(0) && !w.callLift(5),"invalid destination");
            if(from==to)continue;
            require(w.callLift(to) && !w.callLift(to) && !w.riding(),"call conflict");
            const double goal=level(to),dt=to%2?1./60.:.073;
            bool boarded=false,exited=false,travelling=false,looked=false;
            double yaw=0,pitch=0;
            for(int i=0;w.inLift() && i*dt<35;i++){
                Pose p=w.pose;
                double clock=w.clock,car=w.liftZ,door=w.liftDoors;
                Input input{.forward=1,.right=-1,.fast=true};
                if(from==1 && travelling && !looked)input.yaw=.37f;
                w.update(dt,input);
                Pose q=w.pose;
                double elapsed=w.clock-clock;
                require(std::hypot(q.x-p.x,q.y-p.y)<=elapsed*2.1+1e-6 &&
                        std::abs(q.z-p.z)<=elapsed*3.2+1e-6 &&
                        std::abs(w.liftZ-car)<=elapsed*3.2+1e-6,"discontinuous motion");
                require(std::abs(w.liftDoors-door)<=elapsed*1.84+1e-6 &&
                        w.liftDoors>=0 && w.liftDoors<=1,"door motion");
                if(w.liftDoors>0)require(w.liftZ==z || w.liftZ==goal,"doors open in flight");
                if(q.y>=nearY)require(g.clear(q) && w.valid(q),"obstructed lobby path");
                // The two door tracks are 635 and 523 mm from the cabin point.
                // Cover both plus the disc, from the lobby lip to the cabin.
                if(q.y<nearY-.02 && q.y>y+.24){
                    require(std::abs(q.x-x)<1e-6 && w.liftDoors==1 && q.z==w.liftZ,
                            "missed open doorway");
                    if(q.z==z)boarded=true;
                    if(q.z==goal)exited=true;
                }
                if(q.z!=z && q.z!=goal){
                    require(boarded && w.liftDoors==0 && q.z==w.liftZ && std::abs(q.x-x)<1e-6 &&
                            std::abs(q.y-y)<1e-6 && (q.z-p.z)*(to-from)>=0,"rider detached");
                    travelling=true;
                }
                if(input.yaw){yaw=q.yaw;pitch=q.pitch;looked=true;}
                if(looked)require(q.yaw==yaw && q.pitch==pitch,"manual view overridden");
                if(!input.yaw)require(std::abs(std::remainder(q.yaw-p.yaw,2*M_PI))<=elapsed*2.7+1e-6,
                                      "abrupt automatic turn");
            }
            require(boarded && travelling && exited && w.liftDoors==0 && w.liftFloor()==to &&
                    w.liftZ==goal && g.clear(w.pose) && std::abs(w.pose.y-center)<1e-7,"alighting");
            w.update(.08,{.right=1});w.reset();
            require(w.liftFloor()==to && w.pose.x==x && w.pose.y==center,"lost arrival checkpoint");
            if(lobby){
                for(int i=0;i<300 && w.pose.y<2.15;i++){
                    Pose p=w.pose;
                    w.update(1./60.,{.forward=1});
                    require(std::hypot(p.x-w.pose.x,p.y-w.pose.y)>1.399/60.,"exit view clips a railing");
                }
                require(w.pose.y>=2.15 && g.clear(w.pose),"exit view leads into a railing");
            }
        }
    }
    // Branch a single journey at each critical phase, including both times
    // the camera actually crosses the sill.
    w=base;
    w.pose={x,center,level(1)};
    require(w.callLift(4,true),"interruption setup");
    std::array<bool,8> checked{};
    for(int i=0;i<35*60 && w.inLift();i++){
        w.update(1./60.,{});
        const bool origin=w.pose.z==level(1),destination=w.pose.z==level(4);
        const bool outside=w.pose.y>center-.5,threshold=std::abs(w.pose.y-y-.58)<.02,cabin=w.pose.y<y+.4;
        const bool sliding=w.liftDoors>.25 && w.liftDoors<.75;
        const bool phase[]={origin && outside && w.liftZ!=w.pose.z,origin && outside && sliding,
                            origin && threshold,origin && cabin && sliding,!origin && !destination,
                            destination && cabin && sliding,destination && threshold,destination && outside && sliding};
        for(size_t j=0;j<checked.size();j++)if(phase[j] && !checked[j]){
            checked[j]=true;
            for(int mode=0;mode<3;mode++){
                World interrupted=w;
                if(mode==0)interrupted.interact();
                else if(mode==1)interrupted.reset();
                else interrupted.warp(0);
                require(!interrupted.inLift() && interrupted.liftDoors==0 && g.clear(interrupted.pose) &&
                        interrupted.valid(interrupted.pose) && interrupted.liftZ==level(mode==0?4:1) &&
                        (mode==2 || (interrupted.pose.x==x && interrupted.pose.y==center)) &&
                        interrupted.liftFloor()==(mode==0?4:mode==1?1:-1),"unsafe interruption");
            }
        }
    }
    require(std::all_of(checked.begin(),checked.end(),[](bool ok){return ok;}),"untested lift phase");
    // Walk from the station via the 2F gallery to both 1F escalators, then
    // return to the lift on foot. Exercise all four movement-key orientations.
    for(int seed=1;seed<=24;seed++){
        Trial trial(base,seed);
        try {
            const int sign=seed&1?1:-1;
            trial.go(0,-91.,L2);
            trial.go(sign*6.2,-87.8,L2);
            trial.go(sign*6.2,-39.,L2);
            trial.go(sign*7.2,-33,L2);
            trial.go(sign*7.2,-23.45+sign*.95,L2);
            trial.go(sign*26.8,-23.45+sign*.95,level(1));
            trial.go(sign*26.8,-23.45-sign*.95,level(1));
            trial.go(sign*7.2,-23.45-sign*.95,L2);
            trial.go(sign*7.2,2.15,L2);
            trial.go(x,2.15,L2);
            trial.go(x,center,L2);
            require(trial.world.callLift(1),"escalator route missed lift");
            trial.world.interact();
            trial.go(x,2.30,level(1));
            trial.go(11.08,2.30,level(1));
            trial.go(11.08,-8.55,level(1));
            trial.go(11.08,2.30,level(1));
            trial.go(x,2.30,level(1));
            trial.go(x,center,level(1));
            require(trial.world.callLift(3),"arrival hall missed lift");
            trial.world.interact();
            trial.go(x,2.15,level(3));
            trial.go(x,center,level(3));
            require(trial.world.callLift(2),"gallery return missed lift");
        } catch(Failure f) {
            throw std::runtime_error("Arrival escalators "+std::to_string(seed)+": "+f.problem+
                " at "+std::to_string(f.pose.x)+","+std::to_string(f.pose.y)+","+std::to_string(f.pose.z));
        }
    }
    std::printf("Lift: 12 floor pairs, 24 interruptions, 24 station/arrival escalator round trips\n");
}

void testCanyon(const World &base,const Geometry &g,NSDictionary *scene){
    // D/E do not lead straight to the international hall. Verify every
    // station bridge through its own wall opening and on to the gallery.
    int count=0;
    constexpr double axes[]={-122.4,-79.2,-64.8,-7.2,7.2,64.8,79.2,122.4,
                             -129.6,-72.,-14.4,14.4,72.,129.6};
    for(double x:axes){
        bool lower=count<8;
        double z=lower?L2:L4;
        Trial trial(base,++count);
        World &w=trial.world;
        try {
            w.pose={x,2.15,z,M_PI};
            trial.require(w.valid(w.pose) && g.clear(w.pose),"blocked gallery");
            trial.go(x,-11.,z);
            for(double side:{-1.,1.}){
                trial.go(x+side*1.8,-11.,z);
                for(int j=0;j<3;j++)trial.step(.05,{.right=float(side),.yaw=float(-w.pose.yaw),.fast=true});
                double lateral=side*(w.pose.x-x);
                constexpr double collar=2.20-.132-R;
                trial.require(g.clear(w.pose) && lateral>collar-5.4/120.-1e-6 &&
                              lateral<=collar+1e-6,"bridge handrail");
                Trial edge(base,count);
                auto &rail=edge.world;
                const double u=x+side*(collar-.0001);
                rail.pose={u,-4.,z};
                edge.require(rail.valid(rail.pose) && g.clear(rail.pose) &&
                             !rail.valid({x+side*(collar+.0001),-11.,z}),"bridge clear width");
                // 6*27 strides at walking speed = 6*7 strides at sprint.
                int times=lower?8:6;
                for(int j=0;j<times*27;j++)edge.step(.05,{.forward=-1});
                edge.require(std::abs(rail.pose.y+4.+times*1.89)<1e-6 && g.clear(rail.pose),"snag walking by rail");
                for(int j=0;j<times*7;j++)edge.step(.05,{.forward=1,.fast=true});
                edge.require(std::abs(rail.pose.y+4.)<1e-6 && g.clear(rail.pose),"snag running by rail");
                trial.go(x,-11.,z);
            }
            if(lower){
                trial.go(x,-32.1,L2);
                const double lane=std::abs(x)==7.2?std::copysign(6.2,x):x;
                trial.go(lane,-39,L2);
                trial.go(lane,-86.7,L2);
                trial.go(lane,-39,L2);
                trial.go(x,-32.1,L2);
            }else{
                trial.go(x,-26.15,z);
                for(int j=0;j<10;j++)trial.step(.05,{.forward=1,.yaw=float(M_PI-w.pose.yaw),.fast=true});
                // The new 4F curb is walkable behind the glazing. A sprint
                // must stop on the inside of its gasket, within one substep.
                constexpr double wall=-26.782, stop=wall+R, step=5.4/120.;
                auto across=w.pose;
                across.y-=step+1e-5;
                trial.require(w.pose.y>=stop-1e-6 && w.pose.y<stop+step+1e-6 &&
                              g.clear(w.pose) && !w.valid(across) && !g.clear(across),"west edge");
            }
            trial.go(x,-11.,z);
            trial.go(x,2.15,z);
        } catch(Failure f){
            throw std::runtime_error("Canyon bridge at x="+std::to_string(x)+": "+f.problem+
                " at "+std::to_string(f.pose.x)+","+std::to_string(f.pose.y)+","+std::to_string(f.pose.z));
        }
    }
    // Every pair must work from the exterior door, including the outer
    // B and G escalators not used by the central station-to-gate route.
    int flights=0;
    for(int side:{-1,1})for(int out:{-1,1})for(int seed=1;seed<=8;seed++){
        Trial trial(base,seed);
        const double door=side*(out==1?79.2:64.8);
        const double top=side*(out==1?106.6:37.4);
        const double up=-23.45+side*out*.95, down=-23.45-side*out*.95;
        try{
            trial.world.pose={door,-39,L2};
            trial.go(door,up,L2);
            trial.go(top,up,L4);
            trial.go(top,-20.82,L4);
            trial.go(top,down,L4);
            trial.go(door,down,L2);
            trial.go(door,-39,L2);
            ++flights;
        }catch(Failure f){
            throw std::runtime_error("Escalator from door at x="+std::to_string(door)+": "+f.problem+
                " at "+std::to_string(f.pose.x)+","+std::to_string(f.pose.y)+","+std::to_string(f.pose.z));
        }
    }
    std::printf("Canyon: %d street–4F escalator round trips\n",flights);
    // Walk the length of both galleries in each direction, maintaining
    // the same heading while backing up, then return to the lift on foot.
    NSArray *lift=scene[@"lift"];
    double x=value(lift,0),center=value(scene[@"liftLobby"],0);
    for(int floor:{2,3}){
        Trial trial(base,count+floor);
        World &w=trial.world;
        double z=value(lift,floor+1);
        try {
            w.pose={x,2.15,z,M_PI_2};
            for(float axis:{1.f,-1.f}){
                for(int j=0;j<1500 && axis*w.pose.x<142.75;j++)
                    trial.step(.05,{.forward=axis,.fast=true});
                trial.require(axis*w.pose.x>=142.75 && g.clear(w.pose),"blocked long gallery");
            }
            trial.go(x,2.15,z);
            trial.go(x,center,z);
            trial.require(w.liftFloor()==floor && w.callLift(5-floor),"gallery missed landing");
        } catch(Failure f){
            throw std::runtime_error("Canyon gallery "+std::to_string(floor)+": "+f.problem+
                " at "+std::to_string(f.pose.x)+","+std::to_string(f.pose.y));
        }
    }
    std::printf("Canyon: %d side bridge round trips, %d handrail round trips, both galleries in both directions\n",
                count,count*2);
}

void testObservation(const World& start,const Geometry& geometry,NSDictionary* scene){
    if(!scene[@"fleet"] || !scene[@"traffic"])return;
    auto require=[](bool ok,const char* why){if(!ok)throw std::runtime_error(why);};
    World w=start;
    int stands=0;
    // A stale window camera used to abort separate capture tools when the
    // wing layout changed. Reject bad calibration before a renderer exists.
    if([scene[@"gateLayout"] count]){
        for(id bad in @[@[@0,@0,@99,@0,@0],@[@0],@[@0,@0,NSNull.null,@0,@0]]){
            NSMutableDictionary* copy=[scene mutableCopy];
            NSMutableArray* gates=[scene[@"gateLayout"] mutableCopy];
            NSMutableDictionary* first=[gates[0] mutableCopy];
            first[@"window"]=bad;
            gates[0]=first;
            copy[@"gateLayout"]=gates;
            bool rejected=false;
            try{World invalid(copy);}catch(const std::runtime_error&){rejected=true;}
            require(rejected,"invalid aircraft window reached renderer");
        }
    }
    for(int i=1;i<=38;i++){
        NSArray* nose=scene[@"fleet"][[@(i) stringValue]][@"nose"];
        require(w.atWindow(i)==bool(nose),"window without its aircraft");
        if(!nose)continue;
        require(w.nearestAircraft()==i && w.canZoom() && !w.inTower() && w.follow<0,"incorrect window selection");
        const auto at=w.pose;
        for(double x:{-.07,0.,.07})for(double y:{-.07,0.,.07}){
            Pose p{at.x+x,at.y+y,L2};
            require(w.valid(p)&&geometry.clear(p),"insufficient clearance at a stand");
        }
        // Find a physical path around the seats in each local waiting area.
        // Fixed offsets fail for landside gates and the two fanned ends.
        World desk=start;require(desk.warpGate(i),"missing gate");
        const auto end=desk.pose;
        // Cover both endpoints plus the same detour allowance on each side.
        // A clear viewing window can be several bays away from its gate.
        constexpr double pitch=.20;
        constexpr int pad=115;
        const int gx=int(std::round((end.x-at.x)/pitch)),gy=int(std::round((end.y-at.y)/pitch));
        const int width=2*pad+1+std::abs(gx),height=2*pad+1+std::abs(gy);
        const int ox=pad-std::min(0,gx),oy=pad-std::min(0,gy);
        std::vector<bool> seen(width*height);
        std::vector<int> queue={oy*width+ox};
        seen[queue.front()]=true;
        bool reached=false;
        for(size_t j=0;j<queue.size()&&!reached;j++){
            int u=queue[j],x=u%width,y=u/width;
            double px=at.x+(x-ox)*pitch,py=at.y+(y-oy)*pitch;
            if(std::hypot(px-end.x,py-end.y)<.16){
                reached=true;
                for(int k=1;k<=10;k++)if(!w.valid({std::lerp(px,end.x,k*.1),std::lerp(py,end.y,k*.1),L2})){
                    reached=false;break;
                }
                if(reached)break;
            }
            if(x==0 || x==width-1 || y==0 || y==height-1)continue;
            for(int delta:{1,-1,width,-width}){
                int v=u+delta;
                if(seen[v])continue;
                double dx=(delta%width)*.02,dy=(delta/width)*.02;
                bool clear=true;
                for(int k=1;k<=10;k++)if(!w.valid({px+k*dx,py+k*dy,L2})){clear=false;break;}
                if(clear){seen[v]=true;queue.push_back(v);}
            }
        }
        if(!reached)throw std::runtime_error("No route to aircraft at gate "+std::to_string(i));
        w.magnify(100);
        require(w.zoom==8,"window maximum");
        w.magnify(-2); w.magnify(NAN); w.magnify(INFINITY);
        require(w.zoom==8,"invalid zoom");
        w.magnify(.0001);
        require(w.zoom==1,"window minimum");
        stands++;
    }
    require(stands==17 && !w.atWindow(-1) && !w.atWindow(39),"stand roster");
    for(int i=0;i<int(kix::Traffic::count);i++){
        require(w.watch(i) && w.inTower() && w.follow==i && w.zoom>1 && geometry.clear(w.pose),"tower observation");
        w.magnify(100);
        require(w.zoom==48,"tower maximum");
        const auto eye=w.pose;
        for(int j=0;j<1200;j++){
            w.update(1./60.,{});
            auto m=w.traffic.sample(i,w.clock);
            double dx=m.x-w.pose.x,dy=m.y-w.pose.y;
            double err=std::remainder(std::atan2(dx,dy)-w.pose.yaw,2*M_PI);
            require(m.visible && w.follow==i && std::abs(err)<.02 && std::isfinite(w.pose.pitch) &&
                    w.pose.x==eye.x && w.pose.y==eye.y && w.pose.z==eye.z,"tracking drift");
        }
        w.update(1./60.,{.yaw=.01});
        require(w.follow==-1,"manual look failed to release tracked aircraft");
        w.reset();
        require(w.zoom==1 && w.follow==-1,"reset retained tracking");
    }
    require(!w.watch(-1)&&!w.watch(6)&&!w.watch(0,INFINITY)&&!w.watch(3,NAN)&&
            !w.watch(3,1.e200)&&!w.watch(0,-1.e200),"invalid cue");
    w.warp(0);w.magnify(8.);
    require(!w.canZoom() && w.zoom==1 && w.follow==-1,"zoom escaped observation areas");
    std::printf("Observation: 17 stand routes at 2 cm, 153 clearances, 6 tracks x 1200 frames, manual override\n");
}

void testBoarding(const World& base){
    auto require=[](bool ok,const char* why){
        if(!ok)throw std::runtime_error(std::string("Shuttle: ")+why);
    };
    int cases=0;
    for(int side:{-1,1})for(int line:{0,1})for(int stop:{0,line+1})
        for(float dir:{-1.f,1.f})for(double extent:{2.05,5.54}){
            World w=base;
            int track=2*line+(side>0);
            const double car=w.rail.trainY[line],y=car+extent*(line?-1:1);
            const double x=side*stops[stop];
            // Sprint across the edge of the prompt, then keep holding the key.
            w.pose={x-dir*2.78,y,platformZ};
            require(w.valid(w.pose)&&w.platform()<0,"approach blocked");
            Input held{.right=dir,.fast=true};
            w.update(.05,held);
            require(w.platform()==stop && !w.action().empty(),"lost prompt when running");
            const Pose entry=w.pose;
            w.interact();
            require(w.occupiedTrain()==track&&w.pose.x==entry.x&&w.pose.y==entry.y,"jumped through screen");
            bool crossed=false;
            for(int frame=1;frame<=540;frame++){
                Pose p=w.pose;
                w.update(1./60,held);
                require(w.riding()&&std::hypot(p.x-w.pose.x,p.y-w.pose.y)<.14,"discontinuous boarding");
                double dy=std::abs(w.pose.y-car);
                if(dy>.000001){
                    require(w.trainX[track]==x&&w.doors[track]==1.,"train departed while boarding");
                    if(dy<1.99)require(std::abs(w.pose.x-x)<=.80,"outside open doorway");
                    if(dy<1.60 && dy>1.10)crossed=true;
                }
                if(frame==1){
                    World skipped=w;
                    skipped.interact();
                    require(!skipped.riding()&&skipped.platform()>=0&&skipped.platform()!=stop&&
                            skipped.valid(skipped.pose)&&skipped.doors[track]==1.,"skip during approach");
                }
                if(frame==270 || frame==540)
                    require(crossed && std::abs(w.pose.y-car)<1.e-6 && w.pose.x==w.trainX[track] &&
                            w.trainX[track]!=x && w.doors[track]==0,"missed preview ride");
            }
            cases++;
        }
    std::printf("Shuttle: %d running approaches, boarding skips and 4.5 / 9 s ride checks\n",cases);
}
}

void walkTests(NSDictionary *scene) {
    const World start(scene);
    const Geometry g(scene);
    testLift(start,g,scene);
    testBoarding(start);
    testObservation(start,g,scene);
    if(scene[@"lift"] && scene[@"liftLobby"])testCanyon(start,g,scene);
    if([scene[@"gateViews"] count]){
        auto require=[](bool ok,const char *problem){if(!ok)throw std::runtime_error(problem);};
        World at=start;
        require(!at.warpGate(0)&&!at.warpGate(-1)&&!at.warpGate(39),"undefined gate jump");
        for(int i=1;i<=38;i++){
            require(at.warpGate(i)&&at.valid(at.pose)&&g.clear(at.pose),"invalid gate jump");
            Pose first=at.pose;
            // Approach each desk on foot from the through aisle. A successful
            // warp alone can also land on an isolated patch behind a barrier.
            Trial walk(start,137+i);
            walk.world.pose={first.x,99.14,L2};
            try{
                walk.require(walk.world.valid(walk.world.pose),"missing aisle");
                walk.go(first.x,first.y,first.z);
                walk.go(first.x,99.14,L2);
            }catch(Failure f){
                throw std::runtime_error("Gate "+std::to_string(i)+": "+f.problem+
                    " at "+std::to_string(f.pose.x)+","+std::to_string(f.pose.y));
            }
            at.update(.08,{1,1,.8,.2,true});
            at.reset();
            require(first.x==at.pose.x&&first.y==at.pose.y&&first.z==at.pose.z,"gate reset");
        }
    }
    if(scene[@"counterViews"]){
        World at=start;
        if(at.warpCounter(-1) || at.warpCounter(224))throw std::runtime_error("Out-of-range counter accepted");
        for(int i=0;i<224;i++){
            if(!at.warpCounter(i) || !at.valid(at.pose) || !g.clear(at.pose) || at.pose.z!=0)
                throw std::runtime_error("Unsafe check-in viewpoint");
            const Pose p=at.pose;
            at.update(.15,{1,0,.4,.2,true});
            at.reset();
            if(!g.clear(at.pose) || at.pose.x!=p.x || at.pose.y!=p.y ||
               at.pose.yaw!=p.yaw || at.pose.pitch!=p.pitch || at.follow!=-1 || at.zoom!=1)
                throw std::runtime_error("Counter reset lost the viewing direction");
        }
        // Invalid hardware tokens or null carrier IDs can otherwise fail in
        // AppKit only after a visitor opens the check-in tab.
        auto rejectDirectory=[&](int index,int field,id value){
            NSMutableDictionary *copy=[scene mutableCopy];
            NSMutableArray *desks=[scene[@"counterViews"] mutableCopy];
            NSMutableArray *entry=[desks[index] mutableCopy];
            entry[field]=value;
            desks[index]=entry;
            copy[@"counterViews"]=desks;
            try { World invalid(copy); } catch(const std::runtime_error &) {return;}
            throw std::runtime_error("Damaged counter entry was accepted");
        };
        rejectDirectory(0,1,@"bad");
        rejectDirectory(0,3,@[NSNull.null]);
        rejectDirectory(0,3,@[@"NH"]);
        rejectDirectory(0,2,@[@0,@0,@0,@0,@(NAN)]);
        rejectDirectory(0,2,@[@0,@0,@0,@0,@YES]);
        std::puts("Counters: 224 passenger viewpoints and resets, 5 invalid entries refused");
    }
    const char *replay=std::getenv("KIX_WALK_REPLAY");
    int failures=0, fuzz=0, trips=0;
    FILE *log=nullptr;
    for (int i=0;i<int(start.spots.size());i++) {
        World world=start;
        world.warp(i);
        if (!world.valid(world.pose) || !g.clear(world.pose) || world.location().empty())
            throw std::runtime_error("Invalid spot: "+start.spots[i].key);
        world.update(.08,{1,1,.4,.2,true});
        world.reset();
        const Pose p=world.pose, q=start.spots[i].pose;
        if (!world.valid(p) || p.x!=q.x || p.y!=q.y || p.z!=q.z)
            throw std::runtime_error("Reset mismatch: "+start.spots[i].key);
        if (world.platform()==0) {
            Trial quick(world,1);
            try {quick.ride(world.pose.x>0?1:-1,0,1,true);}
            catch (Failure f) {throw std::runtime_error(std::string("Manual arrival: ")+f.problem);}
            const int side=world.pose.x>0;
            world.interact();
            for(int j=0;j<270;j++)world.update(1./60.,{});
            if(!world.riding() || world.doors[side]>0)throw std::runtime_error("Departure lost");
            world.warp(0);
            if(world.riding() || world.doors[side]<1 ||
               std::abs(std::abs(world.trainX[side])-stops[0])>.0001)
                throw std::runtime_error("Warp left an open train between stations");
        }
    }
    for (auto &r:g.ramp) {
        World world=start;
        world.pose={r.x+r.dx*.5,r.y+r.dy*.5,r.z+r.dz*.5};
        const Pose p=world.pose;
        for (int j=0;j<20;j++) world.update(.05,{});
        const Pose q=world.pose;
        const double travel=((q.x-p.x)*r.dx+(q.y-p.y)*r.dy)/std::hypot(r.dx,r.dy);
        if (!world.valid(q) || std::abs(travel-r.speed)>1e-6)
            throw std::runtime_error("Wrong conveyor direction or speed at x="+std::to_string(p.x));
    }
    for (bool trip:{false,true}) {
        for (int seed=1;seed<=(trip?tripCount:stressCount);seed++) {
            std::string id=(trip?"trip:":"fuzz:")+std::to_string(seed);
            if (replay && *replay && id!=replay) continue;
            try {
                Trial t(start,seed);
                if (trip) {t.trip(seed);trips++;}
                else {t.fuzz(g,seed);fuzz++;}
            } catch (Failure f) {
                failures++;
                if (!log) log=std::fopen("walk-failures.tsv","a");
                auto report=[&](FILE *out) {
                    std::fprintf(out,"%s\t%d\t%s\t%.7f\t%.7f\t%.7f\n",id.c_str(),f.segment,
                                f.problem,f.pose.x,f.pose.y,f.pose.z);
                };
                if (failures<=12) report(stdout);
                if (log) report(log);
            }
        }
    }
    if (log) std::fclose(log);
    std::printf("World: %zu spots, %d fuzz, %d station round trips, %d rides, %d failures\n",
                 start.spots.size(),fuzz,trips,4*trips,failures);
    if (failures || fuzz+trips==0)
        throw std::runtime_error(failures?"Walk regression, see failing seeds":"Unknown KIX_WALK_REPLAY seed");
}
