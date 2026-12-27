// Test the label a walker sees, not just the name at the menu waypoint.
#import "World/World.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <stdexcept>
#include <string_view>

namespace {
using namespace std;
constexpr double first=-18.6,second=-11.7,third=-4.8;
unsigned probes=0,steps=0;
[[noreturn]] void fail(const World& w,string message){
    auto p=w.pose;
    throw runtime_error(message+" at ("+to_string(p.x)+", "+to_string(p.y)+", "+to_string(p.z)+")");
}
void expect(const World& w,string_view token,string_view alternative={}){
    if(!w.valid(w.pose))fail(w,"not walkable");
    string label=w.location();
    if(label.find(token)==string::npos && (alternative.empty() || label.find(alternative)==string::npos))
        fail(w,label+" instead of "+string(token));
    ++probes;
}
void probe(World& w,Pose p,string_view token){
    w.pose=p;
    expect(w,token);
}
// Follow a straight segment in both directions, including every physics
// step. Compensate for belt speed using the player's own local footing.
void walk(World& w,Pose a,Pose b,string_view token,string_view alternative={}){
    for(int reverse:{0,1}){
        if(reverse)swap(a,b);
        w.pose=a;
        int n=int(ceil(hypot(b.x-a.x,b.y-a.y)/.025));
        for(int i=1;i<=n;i++){
            double t=double(i)/n;
            Pose q{lerp(a.x,b.x,t),lerp(a.y,b.y,t),lerp(a.z,b.z,t)};
            auto f=w.footing();
            double u=(q.x-w.pose.x)*120-f.beltX,v=(q.y-w.pose.y)*120-f.beltY;
            w.update(1./120.,{.forward=float(v/5.4),.right=float(u/5.4),.fast=true});
            if(hypot(q.x-w.pose.x,q.y-w.pose.y,q.z-w.pose.z)>.00001)fail(w,"route blocked");
            if(i<n)expect(w,token,alternative);
            ++steps;
        }
    }
}
void check(World& w,NSDictionary *data){
    for(size_t i=0;i<w.spots.size();i++){
        w.warp(int(i));
        expect(w,w.spots[i].name);
        if(w.location()!=w.spots[i].name)fail(w,"menu and location disagree");
    }
    for(unsigned i=1;i<=[data[@"gateViews"] count];i++){
        if(!w.warpGate(i))fail(w,"missing gate");
        expect(w,"2F · "+to_string(i)+" 号登机口");
    }
    for(unsigned i=0;i<[data[@"counterViews"] count];i++){
        if(!w.warpCounter(i))fail(w,"missing counter");
        expect(w,"4F");
    }
    if(!data[@"districts"])return;
    for(NSArray *row in data[@"elevators"]){
        for(int i:{2,3}){
            NSArray *p=row[i];
            Pose at{[p[0] doubleValue],[p[1] doubleValue],[p[2] doubleValue]};
            probe(w,at,[row[1] UTF8String]);
            expect(w,at.z==first?"1F":at.z==second?"2F":"3F");
        }
    }
    for(NSArray *r in data[@"internationalBusGates"]){
        auto x=[r[1] doubleValue],y=[r[2] doubleValue];
        probe(w,{x,y-2.1,first},"1F · 国际巴士登机口 "+to_string([r[0] intValue]));
    }
    probe(w,{-408,99.9,second},"2F");
    probe(w,{-182.4,99.9,second},"2F");
    walk(w,{-388.8,91.56,second},{-395.1,91.56,-15.15},"1F ↔ 2F · 国际巴士");
    walk(w,{-395.1,91.56,-15.15},{-396.9,91.56,-15.15},"1F ↔ 2F · 国际巴士");
    walk(w,{-396.9,91.56,-15.15},{-403.2,91.56,first},"1F ↔ 2F · 国际巴士");
    // T2 shares an apron path. It is separated from three nearby halls.
    for(NSDictionary *gate in data[@"t2Gates"]){
        NSArray *center=gate[@"center"];
        auto id=string([[gate[@"gate"] description] UTF8String]);
        double x=[center[0] doubleValue],y=[center[1] doubleValue];
        if(x==438)x+=2.8;
        else if(x==882)x-=2.8;
        else if(id=="302")y-=2.8;
        else y+=2.8;
        probe(w,{x,y,first},"T2 · "+id+" 号登机口");
    }
    walk(w,{443,-1086,first},{877,-1086,first},"步行登机廊","号登机口");
    walk(w,{781,-1054,first},{856,-1054,first},"步行登机廊");
    walk(w,{509,-993.5,first},{509,-974.5,first},"入境通道");
    probe(w,{524,-1008,first},"出境免税区");
    probe(w,{548,-1005,first},"出境检查");
    probe(w,{688,-1018.98,first},"楼前回程");
    probe(w,{761,-925,first},"国内值机");
    probe(w,{835.5,-1015,first},"国内行李提取");
    probe(w,{524,-934,first},"国际行李提取");
    probe(w,{524,-922,first+5.},"入境检查");
    // Both the public concourse and transfer lanes run beside secure areas.
    walk(w,{-47.455,87,third},{-47.455,70,third},"国际转机检查");
    probe(w,{-73.85,38.68,second},"国际转机通道");
    for(double x:{-79.2,43.2})
        walk(w,{x,29.89769885555,first},{x,53.8,third},"国际到达 · 层间通道");
    probe(w,{-79.2,25.9,first},"行李提取");
    probe(w,{-3.6,26.8,first},"行李提取");
    walk(w,{228.2,63.236,first},{269.9,63.236,first},"巴士登机口");
    probe(w,{349.24,40,second},"2F · 国内贵宾厅入口");
    walk(w,{345.8,40,second},{333.848849427775,40,third},"国内贵宾厅 · 层间通道");
    walk(w,{.95,64.31,second},{.95,76.261150572225,third},"国际贵宾厅 · 层间通道");
    probe(w,{-23.76,6.45,second},"2F · 公共扶梯厅");
    walk(w,{-26.8,6.45,second},{-38.404740411,6.45,-5},"2F ↔ 3F · 公共扶梯");
    walk(w,{-26.8,6.45,-5},{-35.460254038,6.45,0},"3F ↔ 4F · 公共扶梯");
    probe(w,{-49.8675,-22.5,-5.85},"2F ↔ 4F · 中庭扶梯");
    probe(w,{14.4,-11,0},"4F · 中庭连桥");
    probe(w,{57.5,24.93,second},"美食街");
    if(any_of(w.spots.begin(),w.spots.end(),[](const auto& s){return s.key=="foodClinic";}))
        probe(w,{-127.3,18.441,second},"诊所");
    probe(w,{-34.65,-69.32,-18.32},"1F");
    probe(w,{-11.35,-35.1,.12},"下客区");
    probe(w,{-1.76,-60.45,.1605},"送客车道");
}
}
int main(int argc,char **argv){
    @autoreleasepool{
        try{
            if(argc!=2)throw std::runtime_error("usage: location-tests KIX.json");
            NSData *raw=[NSData dataWithContentsOfFile:@(argv[1])];
            if(!raw)throw std::runtime_error("missing navigation scene");
            NSDictionary *scene=[NSJSONSerialization JSONObjectWithData:raw options:0 error:nullptr];
            World w(scene);
            check(w,scene);
            std::printf("Location: %zu destinations, %u labels, %u walking steps\n",w.spots.size(),probes,steps);
        }catch(const std::exception& e){
            std::fprintf(stderr,"Location: %s\n",e.what());return 1;
        }
    }
}
