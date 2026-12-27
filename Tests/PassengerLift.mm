// Standalone navigation and foot support checks. No Metal or AppKit session.
#import "World/World.hpp"
#include <cmath>
#include <cstdio>
#include <stdexcept>

namespace {
constexpr double rad=M_PI/180.,tick=1./120.;
void check(bool ok,const char *message){
    if(!ok)throw std::runtime_error(message);
}
Pose marker(NSArray *a){
    return {[a[0] doubleValue],[a[1] doubleValue],[a[2] doubleValue],
            [a[3] doubleValue]*rad,[a[4] doubleValue]*rad};
}
bool same(Pose a,Pose b){
    return a.x==b.x && a.y==b.y && a.z==b.z && a.yaw==b.yaw && a.pitch==b.pitch;
}
void inactive(World& w){
    Pose before=w.pose;
    check(!w.atPassengerLift() && w.action().empty(),"unintended passenger call");
    w.interact();
    check(same(before,w.pose) && !w.riding() && !w.inLift(),"unexpected transfer");
}
void ride(World& w,Pose from,Pose to,NSString *title){
    w.pose=from;
    check(w.valid(from) && w.valid(to),"invalid lobby");
    inactive(w);
    w.pose.yaw+=M_PI_2;
    inactive(w);
    w.pose.yaw+=M_PI_2;
    int floor=to.z<-16?1:to.z<-9?2:to.z<-2?3:4;
    check(w.atPassengerLift() && w.action()=="乘电梯到 "+std::to_string(floor)+"F · "+title.UTF8String,
          "wrong lift prompt or destination floor");
    check(w.liftFloor()==-1 && !w.busDestination() && w.platform()==-1,"overlapping transit");
    const double before=w.clock;
    const bool camera=w.thirdPerson;
    w.interact();
    check(same(w.pose,to) && w.clock==before && w.thirdPerson==camera,"wrong exit or camera");
    inactive(w);
    w.update(.08,{.forward=1});
    check(w.valid(w.pose) && !same(w.pose,to),"cannot walk out of lobby");
    w.reset();
    check(same(w.pose,to),"lost landing checkpoint");
    w.update(tick,{.yaw=float(M_PI)});
    check(w.atPassengerLift(),"return trip unavailable after turning");
    w.interact();
    check(same(w.pose,from),"wrong return lobby");
    inactive(w);
}
void support(World& w,NSArray *ramps,bool fixture){
    unsigned checked=0,moving=0,oblique=0;
    auto close=[](double a,double b){return std::abs(a-b)<1e-8;};
    for(NSArray *a in ramps){
        auto value=[&](int i){return [a[i] doubleValue];};
        double dx=value(3)-value(0),dy=value(4)-value(1),dz=value(5)-value(2);
        double len=std::hypot(dx,dy),speed=value(7);
        // Probe both sides of the passenger lane. On oblique bridges the
        // longitudinal coordinate, not world x or y, defines foot height.
        double margin=value(6)*.5-.251;
        for(double side:{-margin,0.,margin})for(double s:{.25,.5,.75}){
            Pose p={value(0)+dx*s+side*dy/len,value(1)+dy*s-side*dx/len,value(2)+dz*s};
            if(!w.valid(p) && !fixture)continue; // some strips are not public walking lanes
            check(w.valid(p),"invalid ramp fixture");
            w.pose=p;
            const auto f=w.footing();
            check(close(f.slopeX,dx*dz/(len*len)) && close(f.slopeY,dy*dz/(len*len)) &&
                  close(f.beltX,dx*speed/len) && close(f.beltY,dy*speed/len),"incorrect foot gradient or speed");
            w.update(tick,{});
            check(close(w.pose.x-p.x,f.beltX*tick) && close(w.pose.y-p.y,f.beltY*tick) &&
                  close(w.pose.z-p.z,dz*speed*tick/len),
                  "belt disagrees with player displacement");
            if(fixture){
                w.pose.z+=.5;
                auto none=w.footing();
                check(!none.slopeX && !none.slopeY && !none.beltX && !none.beltY,"wrong support height");
            }
            checked++;moving+=speed!=0;oblique+=dx && dy;
        }
    }
    if(fixture)check(checked==27 && moving==18 && oblique==9,"missing support fixture");
    std::printf("Footing: %u samples, %u moving, %u oblique\n",checked,moving,oblique);
}
void fixtures(){
    NSArray *a=@[@0,@0,@(-18.6),@0,@0],*b=@[@0,@0,@(-11.7),@180,@0];
    NSArray *pair=@[@"test",@"测试",a,b];
    NSMutableDictionary *scene=[@{
        @"walk":@[@[@(-3),@(-3),@3,@3,@(-18.6)],@[@(-3),@(-3),@3,@3,@(-11.7)],
                  @[@(-3),@(-3),@3,@3,@(-4.8)]],
        @"spots":@[@[@"start",@"start",@0,@0,@(-18.6),@0,@0]],
        @"ramp":@[@[@(-5),@(-8),@(-11.7),@(-8),@(-4),@(-10.7),@1.5,@0],
                  @[@(-4),@7,@(-11.7),@8,@7,@(-11.7),@1.65,@(-.47)],
                  @[@5,@(-8),@(-18.6),@5,@4,@(-11.7),@1.5,@.49]]
    } mutableCopy];
    World old(scene);
    old.pose.yaw=M_PI;
    inactive(old);
    support(old,scene[@"ramp"],true);
    scene[@"elevators"]=@[pair];
    World w(scene);
    w.pose={0,1.201,-18.6,M_PI};
    inactive(w);
    w.update(tick,{.forward=1});
    check(w.atPassengerLift(),"walking approach failed");
    w.pose.y=1.2;
    check(w.atPassengerLift(),"exact boundary excluded");
    w.pose.pitch=1.4;
    inactive(w);
    w.pose={0,-1.1,-18.6,M_PI};
    inactive(w); // behind the door
    // An arrivals lift skips the public level. Its two doors can face
    // different ways, and the same footprint at 2F must not give a prompt.
    NSArray *c=@[@1,@0,@(-4.8),@90,@(-3)];
    scene[@"elevators"]=@[@[@"arrival",@"到达",a,c]];
    World arrival(scene);
    ride(arrival,marker(c),marker(a),@"到达");
    ride(arrival,marker(a),marker(c),@"到达");
    arrival.pose={0,0,-11.7,M_PI};
    inactive(arrival);
    // Two neighbouring doors can be in reach at once. The ambiguous
    // viewpoint cannot pick either one based on their metadata order.
    NSArray *adjacent=@[@"adjacent",@"相邻",@[@1.5,@0,@(-18.6),@0,@0],c];
    for(NSArray *rows in @[@[pair,adjacent],@[adjacent,pair]]){
        scene[@"elevators"]=rows;
        World neighbours(scene);
        neighbours.pose={.75,0,-18.6,M_PI};
        inactive(neighbours);
        ride(neighbours,marker(a),marker(b),@"测试");
        ride(neighbours,marker(adjacent[2]),marker(c),@"相邻");
    }
    scene[@"elevators"]=@[pair];
    scene[@"block"]=@[@[@(-1),@.70,@1,@.71,@(-18.6)]];
    World fenced(scene);
    fenced.pose={0,1.1,-18.6,M_PI};
    check(fenced.valid(fenced.pose),"invalid wall fixture");
    inactive(fenced);
    auto reject=[&](NSArray *rows){
        scene[@"elevators"]=rows;
        try{World bad(scene);}catch(const std::runtime_error&){return;}
        throw std::runtime_error("malformed or conflicting elevator accepted");
    };
    reject(@[pair,pair]);
    reject(@[pair,@[@"other",@"重叠",a,b]]);
    reject(@[@[@"same",@"同层",a,a]]);
    reject(@[@[@"short",@"短坐标",@[@0],b]]);
    reject(@[@[@"bad",@"无效",@[@(NAN),@0,@(-18.6),@0,@0],b]]);
    reject(@[@[@"outside",@"越界",@[@24,@0,@(-18.6),@0,@0],b]]);
    scene[@"block"]=@[@[@(-1),@.47,@1,@.49,@(-18.6)]];
    reject(@[pair]); // valid standing point, but the exit is blocked
}
void run(NSDictionary *scene){
    fixtures();
    World w(scene);
    NSArray *lifts=scene[@"elevators"];
    check(lifts.count>0,"no passenger elevators exported");
    for(NSArray *pair in lifts){
        try{
            for(bool third:{false,true})for(int i=0;i<2;i++){
                w.thirdPerson=third;
                ride(w,marker(pair[2+i]),marker(pair[3-i]),pair[1]);
            }
        }catch(const std::exception& e){
            throw std::runtime_error(std::string([pair[0] UTF8String])+": "+e.what());
        }
    }
    support(w,scene[@"ramp"],false);
    std::printf("Passenger lifts: %lu pairs, %lu round trips, both cameras and legacy OK\n",
                (unsigned long)lifts.count,(unsigned long)lifts.count*4);
}
}
int main(int argc,char **argv){
    @autoreleasepool {
        try{
            check(argc==2,"usage: passengerlift-tests KIX.json");
            NSData *raw=[NSData dataWithContentsOfFile:@(argv[1])];
            check(raw!=nil,"cannot read scene");
            run([NSJSONSerialization JSONObjectWithData:raw options:0 error:nullptr]);
        }catch(const std::exception& e){
            std::fprintf(stderr,"Passenger lift: %s\n",e.what());return 1;
        }
    }
    return 0;
}
