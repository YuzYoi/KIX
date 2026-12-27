// CPU-only regression for the two kerbs. The model has no drivable bus.
#import "World/World.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <stdexcept>

namespace {
void require(bool ok,const char *why){
    if(!ok)throw std::runtime_error(why);
}
Pose spot(const World& w,const char *key){
    for(auto& s:w.spots)if(s.key==key)return s.pose;
    throw std::runtime_error(std::string("Missing stop: ")+key);
}
bool same(Pose a,Pose b){
    return a.x==b.x && a.y==b.y && a.z==b.z && a.yaw==b.yaw && a.pitch==b.pitch;
}
void inactive(World& w){
    const auto p=w.pose;
    require(!w.busDestination() && w.action().empty(),"unexpected prompt");
    w.interact();
    require(same(p,w.pose) && !w.inLift() && !w.riding(),"unexpected transfer");
}
void board(World& w,int target,Pose drop){
    const auto message=w.action();
    require(w.busDestination()==target && message.find("跳过车程")!=std::string::npos &&
            message.find(target==1?"Aeroplaza":"T2")!=std::string::npos,"incorrect bus prompt");
    const auto before=w.clock;
    w.interact();
    require(w.clock==before && same(w.pose,drop) && w.valid(w.pose),"wrong bus landing");
    inactive(w); // held E cannot return from the set-down
    w.update(.08,{.forward=1});
    require(!same(w.pose,drop) && w.valid(w.pose),"cannot leave bus stop");
    w.reset();
    require(same(w.pose,drop),"lost drop-off checkpoint");
}
void walk(World& w,double x,double y){
    // Steer with normal player input, including the last fractional step.
    const double s=std::sin(w.pose.yaw),c=std::cos(w.pose.yaw);
    int budget=int(std::ceil(std::hypot(x-w.pose.x,y-w.pose.y)/.045))+2;
    while(budget--){
        double dx=x-w.pose.x,dy=y-w.pose.y,d=std::hypot(dx,dy);
        if(d<1e-6)return;
        double den=std::max(.045,d);
        w.update(1./120.,{.forward=float((s*dx+c*dy)/den),.right=float((c*dx-s*dy)/den),.fast=true});
        require(w.valid(w.pose),"left walking surface between bus stops");
    }
    throw std::runtime_error("blocked route between bus stops");
}
void run(NSDictionary *scene){
    World w(scene);
    const double radius=[scene[@"bus"][@"radius"] doubleValue];
    require(std::abs(radius-1.3)<1e-8,"missing or oversized bus zone");
    const Pose aero=spot(w,"aeroBus"),checkin=spot(w,"t2ReturnD"),arrivals=spot(w,"t2ReturnE");
    const Pose drops[]={spot(w,"aeroReturn"),spot(w,"t2Shuttle")};
    auto rear=[](Pose p){p.y-=6.017;return p;}; // Citaro G model door centres
    const Pose pickups[]={aero,rear(aero),checkin,arrivals,rear(arrivals)};
    int probes=0;
    for(int i=0;i<5;i++){
        const Pose at=pickups[i];
        const int target=i<2?2:1;
        const Pose drop=drops[target-1];
        w.pose=at;
        board(w,target,drop);
        for(int k=0;k<64;k++)for(double offset:{-.001,0.,.001}){
            w.pose=at;
            w.pose.x+=(radius+offset)*std::cos(k*M_PI/32);
            w.pose.y+=(radius+offset)*std::sin(k*M_PI/32);
            if(offset>0 || !w.valid(w.pose))inactive(w);
            else require(w.busDestination()==target,"gap at open door");
            probes++;
        }
        // Enter from the pavement at ordinary and fast walking speeds.
        for(bool fast:{false,true}){
            w.pose=at;
            w.pose.x-=(radius+.17)*std::sin(at.yaw);
            w.pose.y-=(radius+.17)*std::cos(at.yaw);
            require(w.valid(w.pose),"approach starts off pavement");
            inactive(w);
            for(int tick=0;tick<120 && !w.busDestination();tick++)
                w.update(1./120.,{.forward=1,.fast=fast});
            require(w.valid(w.pose),"walked off kerb");
            board(w,target,drop);
        }
    }
    for(auto p:{aero,arrivals}){
        w.pose=p;w.pose.y+=6.015;inactive(w); // chained driver's door
        w.pose=p;w.pose.y-=3.;inactive(w);    // gap between doors
    }
    // Six continuous round trips. No warp, reset or direct placement between
    // set-down and the next boarding. Follow the L-shaped pavement around P5.
    w.pose=drops[0];
    for(int i=0;i<2;i++)for(int j=2;j<5;j++){
        walk(w,93.5,w.pose.y);
        walk(w,93.5,pickups[i].y);
        walk(w,pickups[i].x,pickups[i].y);
        w.interact();
        require(same(w.pose,drops[1]),"missed T2 set-down");
        walk(w,746.5,w.pose.y);
        walk(w,746.5,-1019.5);
        double turn=j==2?checkin.x:595.5;
        walk(w,turn,-1019.5);
        walk(w,turn,pickups[j].y);
        walk(w,pickups[j].x,pickups[j].y);
        w.interact();
        require(same(w.pose,drops[0]),"missed Aeroplaza set-down");
    }
    // A 10 mm barrier separates two individually valid standing positions.
    NSMutableDictionary *test=[scene mutableCopy];
    const auto [x,y,z,yaw,pitch]=arrivals;
    NSArray *rail=@[@(x-.61),@(y-1),@(x-.60),@(y+1),@(z)];
    test[@"block"]=[scene[@"block"] arrayByAddingObject:rail];
    World fenced(test);
    fenced.pose={x-1.,y,z};
    require(fenced.valid(fenced.pose) && fenced.valid(arrivals),"invalid fence fixture");
    inactive(fenced);
    // A post clips the disc by 0.5 mm halfway between the 4 cm samples.
    // A little sideways clearance must make the very same approach work.
    NSArray *post=@[@(x-.581),@(y+.2495),@(x-.579),@(y+.3),@(z)];
    test[@"block"]=[scene[@"block"] arrayByAddingObject:post];
    World corner(test);
    corner.pose={x-1.,y,z};
    inactive(corner);
    corner.pose.y-=.01;
    require(corner.busDestination()==1,"false obstruction beside post");
    test[@"block"]=scene[@"block"];
    test[@"walk"]=[scene[@"walk"] arrayByAddingObject:@[@(x-1),@(y-1),@(x+1),@(y+1),@(z+4)]];
    World upstairs(test);
    upstairs.pose={x,y,z+4};
    require(upstairs.valid(upstairs.pose),"invalid upper floor fixture");
    inactive(upstairs);
    // Packages predating T2 must remain loadable without enabling E.
    [test removeObjectForKey:@"bus"];
    World old(test);
    for(auto p:pickups){old.pose=p;inactive(old);}
    require(old.spots.size()==w.spots.size(),"lost an existing destination");
    auto reject=[&](NSDictionary *bad){
        test[@"bus"]=bad;
        try{World broken(test);}catch(const std::runtime_error&){return;}
        throw std::runtime_error("accepted malformed bus connection");
    };
    NSMutableDictionary *bus=[scene[@"bus"] mutableCopy];
    bus[@"radius"]=@3;reject(bus);
    bus[@"radius"]=@(radius);
    NSMutableDictionary *station=[bus[@"t2"] mutableCopy];
    bus[@"t2"]=station;
    station[@"drop"]=@[@(x),@(y),@(z),@(yaw),@(pitch)];reject(bus);
    station[@"drop"]=scene[@"bus"][@"aero"][@"drop"];reject(bus);
    station[@"drop"]=@[@(NAN),@(y),@(z),@0,@0];reject(bus);
    station[@"drop"]=scene[@"bus"][@"t2"][@"drop"];
    station[@"board"]=@[];reject(bus);
    std::printf("Bus: 5 boarding points, 15 single transfers, 6 round trips, %d edge probes, barriers and legacy OK\n",probes);
}
}

int main(int argc,char **argv){
    @autoreleasepool {
        try{
            require(argc==2,"usage: bus-tests KIX.json");
            NSData *data=[NSData dataWithContentsOfFile:@(argv[1])];
            require(data!=nil,"cannot read scene");
            run([NSJSONSerialization JSONObjectWithData:data options:0 error:nullptr]);
        }catch(const std::exception& e){
            std::fprintf(stderr,"Bus: %s\n",e.what());return 1;
        }
    }
    return 0;
}
