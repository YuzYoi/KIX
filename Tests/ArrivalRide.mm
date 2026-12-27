// Standalone CPU regression. Pass the cooked KIX.json or the identical
// walk / block / ramp / spots / shuttle subsets from the geometry generator.
#import "World/World.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <stdexcept>

namespace {
void require(bool ok,const char *why){
    if(!ok)throw std::runtime_error(why);
}
constexpr double dt=1./120.;
bool equal(double a,double b){return std::abs(a-b)<1.e-7;}

// The reference door of a train stays at the original departure stop. Both
// arrivals doors travel *with* that train and discharge into the main hall.
void ride(World w,int side,int branch,double offset,int approach){
    const auto &r=w.rail;
    const int track=2*branch+(side>0),from=branch+1;
    const double a=side*r.stops[from],b=side*r.stops[0],dx=side*offset;
    const double car=r.trainY[branch],platform=r.platformY[branch];
    const double y=approach<0?r.approachY[branch]:platform;
    w.pose={a+dx-approach*(r.halfX+.18),y,r.z};
    if(approach){
        require(w.valid(w.pose) && w.platform()==-1,"blocked running approach");
        w.update(.05,{.right=float(approach),.fast=true});
    }
    require(w.valid(w.pose) && w.platform()==from && w.line()==branch &&
            w.arrivalCar() && w.trainDestination()==0 && !w.action().empty(),"missing arrival prompt");
    const Pose entry=w.pose;
    w.interact();
    require(w.pose.x==entry.x && w.pose.y==entry.y && w.occupiedTrain()==track,"boarding jump");
    const bool manual=approach<0;
    auto landed=[&](World &v){
        require(!v.riding() && v.platform()==0 && v.arrivalCar() && v.valid(v.pose) &&
                equal(v.trainX[track],b) && equal(v.pose.x,b+dx) &&
                equal(v.pose.y,platform) && v.doors[track]==1.,"incorrect main landing");
        require(v.trainDestination()==-1 && v.action().empty(),"reverse boarding prompt");
        v.interact();
        require(!v.riding(),"reverse boarding from immigration");
        require(equal(v.pose.yaw,manual?.375:-side*M_PI_2) &&
                equal(v.pose.pitch,manual?.125:0.),"lost exit direction or manual look");
    };

    // Copy the running simulation once per phase. Interrupting the trip must
    // not strand the rider on a rail, leave a train mid-air, or open the doors
    // between stations. Keep driving the original continuously at 120 Hz.
    bool checked[5]{};
    for(int i=0;i<120*90 && w.riding();i++){
        const double last=w.trainX[track];
        const Pose before=w.pose;
        Input input{};
        if(manual && !i){input.yaw=.375f;input.pitch=.125f;}
        if(std::abs(last-b)>1)input.forward=1;
        w.update(dt,input);
        const double x=w.trainX[track],openness=w.doors[track];
        require(std::hypot(before.x-w.pose.x,before.y-w.pose.y)<=.07 &&
                (x-last)*side<=1.e-7 && std::abs(x-last)<=.07,"discontinuous travel");
        if(!w.riding())break;
        require(w.occupiedTrain()==track && w.trainDestination()==0 && w.arrivalCar() &&
                equal(w.trainOffset(),dx),"passenger switched cars");
        require(openness>=0 && openness<=1 && (equal(x,a)||equal(x,b)||!openness),
                "door open between stations");
        if(openness<1)require(equal(w.pose.x,x+dx) && equal(w.pose.y,car),"passenger drift");
        if(!manual && offset==r.arrivalOffsets.back() && std::abs(x-a)>30)
            require(equal(w.pose.yaw,-side*M_PI_2),"front window turned away from the terminal");
        if(!manual && offset==r.arrivalOffsets.front() && std::abs(x-a)>30 && std::abs(x-b)>1){
            const double angle=w.pose.yaw;
            require((branch?-1:1)*std::cos(angle)>0 && equal(std::tan(angle)*(branch?-1.151:1.151),-side*.546),
                    "middle car view aimed at the door seal");
        }
        if(std::abs(w.pose.y-car)<1.99)
            require(std::abs(w.pose.x-x-dx)<=.80001,"missed clear doorway");
        const int phase=equal(x,a)?(openness==1?0:1):equal(x,b)?(openness==1?4:3):2;
        if(!checked[phase]){
            checked[phase]=true;
            World skipped=w,reset=w,warped=w;
            skipped.interact();landed(skipped);
            reset.reset();landed(reset);
            warped.warp(0);
            require(!warped.riding() && warped.valid(warped.pose) && warped.doors[track]==1 &&
                    (equal(warped.trainX[track],a)||equal(warped.trainX[track],b)),"interrupted warp");
        }
    }
    for(bool reached:checked)require(reached,"missing ride phase");
    landed(w);
    // Walk towards immigration past the end of the original departure
    // stairwell. A cross-rail left in the old location would trap the rider.
    w.pose.yaw=-side*M_PI_2;
    for(int i=0;i<500 && std::abs(w.pose.x)>r.stops[0]-21;i++){
        const double previous=w.pose.x;
        w.update(dt,{.forward=1,.fast=true});
        require(w.valid(w.pose) && (previous-w.pose.x)*side>.0449 &&
                equal(w.pose.z,r.z) && w.action().empty(),"blocked exit towards immigration");
    }
    require(std::abs(w.pose.x)<=r.stops[0]-21,"could not clear the platform");
}

// A diagonal from just outside a door post can cut the corner even though
// both the starting point and the final alignment point are legal.
void jamb(World w,int side,int branch,double offset,int edge){
    const auto &r=w.rail;
    double car=r.trainY[branch],x=side*(r.stops[branch+1]+offset);
    w.pose={x+edge*1.4,car+(branch?-1.944:1.944),r.z};
    require(w.valid(w.pose) && w.arrivalCar(),"missing approach beside the door post");
    w.interact();
    for(int i=0;i<240 && w.riding();i++){
        const Pose p=w.pose;
        w.update(dt,{});
        require(std::hypot(w.pose.x-p.x,w.pose.y-p.y)<4.051*dt,"snapped past a door post");
        if(std::abs(w.pose.y-car)<1.76){
            require(std::abs(w.pose.x-x)<=.8,"missed the opening");
            return;
        }
        require(w.valid(w.pose),"grazed the door post");
    }
    throw std::runtime_error("stuck beside a door post");
}

// Rotate a bridge over a lower deck. Its bounding box crosses several
// grid cells and must neither grant support nor seal off the floor below.
void bridge(double dx,double dy,double rise){
    const double x=13.5*dx,y=13.5*dy,z=-11.7;
    auto pad=[](double x,double y,double z){
        return @[@(x-1.6),@(y-1.6),@(x+1.6),@(y+1.6),@(z)];
    };
    auto model=[&](double speed){
        return World(@{@"walk":@[pad(-x,-y,z),pad(x,y,z+rise),@[@(-40),@(-40),@40,@40,@(-12.3)]],
                       @"ramp":@[@[@(-x),@(-y),@(z),@(x),@(y),@(z+rise),@1.8,@(speed)]],
                       @"spots":@[@[@"sill",@"Sill",@(-x),@(-y),@(z),@0,@0]]});
    };
    World w=model(0);
    for(int sign:{-1,1}){
        auto side=[&](double d,double height){return w.valid({-sign*dy*d,sign*dx*d,height});};
        require(side(.65,z+rise/2) && !side(.6501,z+rise/2),"incorrect perpendicular clearance");
        require(!side(1.7,z+rise/2) && side(1.7,-12.3) && !side(0,-12.3),"bridge shadow footprint");
        w.pose={-sign*14.4*dx,-sign*14.4*dy,z+(sign<0?rise:0.),std::atan2(sign*dx,sign*dy)};
        for(int i=1;i<=640;i++){
            w.update(dt,{.forward=1,.fast=true});
            const double s=sign*(.045*i-14.4);
            require(w.valid(w.pose) && equal(w.pose.x,s*dx) && equal(w.pose.y,s*dy) &&
                    equal(w.pose.z,z+rise*std::clamp((s+13.5)/27.,0.,1.)),"broken bridge join");
        }
        // Hold the key at a shallow angle to each rail. Checking only a
        // centreline path misses the case where both world axes jam.
        w.pose={-5*dx,-5*dy,z+rise*8.5/27.,std::atan2(dx,dy)+sign*.33};
        for(int i=1;i<=300;i++){
            w.update(dt,{.forward=1,.fast=true});
            require(w.valid(w.pose) && equal(dx*w.pose.x+dy*w.pose.y,-5+.045*i*std::cos(.33)),
                    "stalled beside a diagonal rail");
        }
    }
    try{model(.6);}catch(const std::runtime_error&){return;}
    throw std::runtime_error("diagonal belt accepted");
}

void run(NSDictionary *scene){
    for(double dx:{-.6,.6})for(double dy:{-.8,.8})for(double rise:{0.,1.2})bridge(dx,dy,rise);
    World base(scene);
    const auto &r=base.rail;
    require(r.arrivalOffsets[0]<0 && r.arrivalOffsets[1]<r.arrivalOffsets[0],"missing arrivals cars");
    for(int side:{-1,1})for(int branch:{0,1}){
        World w=base;
        const int track=2*branch+(side>0);
        w.pose={side*(r.stops[branch+1]+26.025),r.trainY[0]-2.5,r.z};
        require(w.valid(w.pose),"missing turn around the buffer");
        w.update(dt,{.forward=1});
        require(w.action().empty() && equal(w.trainX[track],side*r.stops[branch+1]),
                "train not waiting at the gallery entrance");
        for(int i=0;i<4;i++)if(i!=track)
            require(w.trainX[i]==base.trainX[i],"summoned the wrong shuttle");
    }
    for(int side:{-1,1})for(int branch:{0,1})for(double offset:r.arrivalOffsets){
        for(int approach:{-1,0,1})ride(base,side,branch,offset,approach);
        for(int edge:{-1,1})jamb(base,side,branch,offset,edge);
        // Expresses pass the intermediate station without serving it.
        World wrong=base;
        wrong.pose={side*(r.stops[2-branch]+offset),r.platformY[branch],r.z};
        require(wrong.platform()==-1 && wrong.action().empty(),"train on wrong line");
        wrong.interact();
        require(!wrong.riding(),"inactive platform boarded");
    }
    NSMutableDictionary *copy=[scene mutableCopy];
    NSMutableDictionary *rail=[scene[@"shuttle"] mutableCopy];
    copy[@"shuttle"]=rail;
    auto reject=[&](NSString *key,id value){
        id original=rail[key];
        rail[key]=value;
        try{World bad(copy);}catch(const std::runtime_error&){rail[key]=original;return;}
        throw std::runtime_error("damaged arrival geometry accepted");
    };
    reject(@"arrivalOffsets",@[@(-9.45),@(-9.45)]);
    reject(@"arrivalOffsets",@[@(-9.45)]);
    reject(@"arrivalOffsets",@[@(-9.45),@(NAN)]);
    reject(@"arrivalOffsets",@[@(-9.45),@(-40.)]);
    reject(@"arrivalTriggerY",@[@[@0,@1],@[@2,@3]]);
    reject(@"arrivalTriggerY",nil);
    [rail removeObjectsForKeys:@[@"arrivalOffsets",@"arrivalTriggerY"]];
    World legacy(copy);
    legacy.pose={r.stops[1]+r.arrivalOffsets[0],r.platformY[0],r.z};
    require(legacy.platform()==-1 && !legacy.arrivalCar(),"legacy phantom boarding");
    legacy.pose.x=r.stops[1];
    require(legacy.platform()==1 && legacy.trainDestination()==0,"lost departure shuttle");
    std::puts("Arrivals: 24 rides x 5 interruptions, 16 door corners, 16 diagonal crossings; legacy OK");
}
}

int main(int argc,char** argv){
    @autoreleasepool {
        try{
            require(argc==2,"usage: arrival-ride-tests KIX.json");
            NSData *raw=[NSData dataWithContentsOfFile:@(argv[1])];
            require(raw!=nil,"cannot read scene");
            run([NSJSONSerialization JSONObjectWithData:raw options:0 error:nullptr]);
        }catch(const std::exception &e){
            std::fprintf(stderr,"Arrival shuttle: %s\n",e.what());return 1;
        }
    }
    return 0;
}
