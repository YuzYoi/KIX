#import "Walkthrough.hpp"
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace {
constexpr double rad=M_PI/180.;
float turn(double angle,double dt){
    auto d=std::remainder(angle,2*M_PI);
    return float(std::clamp(d*(1-std::exp(-2.1*dt)),-dt*1.17,dt*1.17));
}
}
void Walkthrough::begin(World& w){
    w.warp(0);
    *this={};
    // The D/E bridges end on the lower gallery. Reach the departure level
    // from C along the inside of the Canyon and come back via F outside.
    route={
    {0,-124,2.15,-45,4},{0,-106,2.45,19,5},{0,-94,2.36,0,3},
    {4.85,-88.10,2.05,36,7},{6.10,-80,1.92,12,2},{6.16,-62,2.55,3,3},
    {6.14,-44,2.32,-21,6},{5.5,-40,1.7,-126,9},
    {5.5,-40,1,-171,9,2.3},{5.5,-40,1,-278,4,1.3},
    {7.2,-34,1.68,8,8},{7.2,-25.2,1.65,-3,3},{7.2,-14.,1.84,-50,11},
    {7.2,-10,1.52,-92,4,1.8},{7.2,2.07,1.92,-14,2},
    {-13.,2.07,2.5,-115,11},{-47.,2.07,3.1,-74,2},{-64.8,2.07,2.74,-149,0},
    {-64.8,-13,1.98,-165,9},{-64.8,-22.5,1.83,-235,3},
    {-62,-22.5,1.48,90,18},{-38.1,-22.5,1.13,86,20},
    {-37.6,-20.82,1.75,29,12},{-14.4,-20.82,2.32,79,5},
    {-14.4,-10.,1.97,10,23},{-14.4,-6.,1.68,49,8,1.3},
    {-14.4,5.8,2.1,3,9},{-12.5,12,1.95,16,8},{-12.5,20,2.02,-46,2},
    {-12.5,31,2.03,-54,5},{-12.5,39,2.14,-16,19},{-12.5,44,2.03,58,9},
    {0,45.,1.8,0,5},{0,48.6,1.5,-3,-4},{0,53.,1.8,5,9},
    {0,65.,2.0,10,2},{0,73.8,2.4,-47,6},{-7.2,74.7,2.35,-86,4},
    {-42.,74.7,3.1,-103,4},{-60.,74.7,2.6,-112,6},{-63.85,74.7,1.78,-169,-4},
    {-63.85,67.6,1.8,-180,-8},{-63.85,55.,1.18,-180,-17},
    {-63.85,37.,2.22,-174,5},{-63.85,31.8,1.64,-233,2},
    {-42.,31.8,2.8,98,1},{-22.,31.8,2.45,121,2},{-18.,31.8,1.55,163,4},
    {-18.,19.,1.72,180,0},{-18.,13.6,1.82,-115,4},
    {-45.,13.6,2.73,-85,3},{-65.75,13.6,2.55,-47,1},
    {-65.75,15.5,1.35,-3,-5},{-65.75,30.8,1.33,0,-17},
    {-65.75,37.8,1.7,49,8},{-59.4,38.8,1.65,90,4},
    };
    // Follow the centre line exported with the retail fixtures, including
    // the bends in the walk-through shop, both outbound and inbound.
    auto shop=[&](bool back){
        const auto& path=w.retailRoute;
        for(size_t j=1;j<path.size();j++){
            Pose a=path[back?path.size()-j:j-1],b=path[back?path.size()-j-1:j];
            route.push_back({b.x,b.y,back?2.75:2.08,atan2(b.x-a.x,b.y-a.y)/rad,back?3.:6.});
        }
    };
    shop(false);
    const auto& r=w.rail;
    route.insert(route.end(),{
    {7.2,99.14,1.93,12,8},{-36,99.14,3.05,-95,3},
    {-50.4,99.14,2.,-33,5},{-50.4,99.14,1,12,6,2.},
    {-118,99.14,3.24,-83,3},{-140.4,99.14,2.35,-120,3},
    {-140.4,r.stairY,1.74,-161,4},{-r.stops[0],r.stairY,1.61,-90,17},
    {-r.stops[0],r.platformY[0],1.26,-180,7,.65,true},
    {-r.stops[1],r.platformY[0],1,88,1,1.9,true},
    {-r.stops[0],r.stairY,1.52,35,2},{-140.4,r.stairY,1.92,91,-14},
    {-140.4,99.14,1.99,13,4},{7.2,99.14,3.67,79,1},{7.2,87.81,2.18,167,1}});
    shop(true);
    route.insert(route.end(),{
    {-59.4,38.8,2.38,-88,4},{-63.85,38.8,1.93,-153,0},
    {-63.85,31.,1.77,180,13},{-63.85,13.6,1.42,179,13},
    {-57.6,13.6,1.98,96,5},{14.,13.6,3.5,84,1},{18.,13.6,1.72,37,5},
    {18.,31.8,1.99,3,0},{24.,31.8,2.01,71,1},{63.85,31.8,3.41,80,2},
    {63.85,54.,2.66,-5,6},{63.85,70.,1.47,0,19},{63.85,74.7,1.5,-61,8},
    {12.,74.7,3.6,-101,4},{0,74.7,2.16,-138,3},{0,55.,2.01,179,-2},
    {0,45.,1.78,180,7},

    {0,32,2.14,193,12},{0,10,2.55,169,6},{0,5.4,1.78,129,8},
    {14.4,5.4,2.3,131,9},{14.4,-20.82,2.6,191,7},
    {37.38,-20.82,2.65,103,4},{37.38,-22.5,1.67,141,6},
    {39.,-22.5,1.48,95,-14},{62.8,-22.5,1.22,90,-15},
    {64.8,-22.5,1.65,150,4},{64.8,-32.36,2.25,196,7},
    {33.,-32.36,3.6,255,5},{7.2,-32.36,3.3,209,6},{5.62,-38.1,1.92,187,8},
    {5.62,-55,2.14,185,11},{5.62,-72,2.41,178,8},{5.62,-89,2.4,184,8},
    {0,-94.6,2.17,212,8},{0,-105.3,2.05,202,3},{0,-123,2.88,161,1},
    {w.pose.x,w.pose.y,2.94,180,6,1.5}});
    running=true;
}
void Walkthrough::advance(World& w,double dt){
    if(!running)return;
    dt=std::clamp(dt,0.,.08);
    Input in{};
    if(w.riding()){
        ridingTime+=dt;
        in.yaw=turn(.69*std::sin(ridingTime*.31)-w.pose.yaw,dt);
        in.pitch=turn(-.04-w.pose.pitch,dt);
        w.update(dt,in);
        return;
    }
    const Way& a=route[index];
    double dx=a.x-w.pose.x,dy=a.y-w.pose.y,dist=std::hypot(dx,dy);
    in.yaw=turn(a.yaw*rad-w.pose.yaw,dt);
    in.pitch=turn(a.pitch*rad-w.pose.pitch,dt);
    if(dist<.11 || started){
        started=true;
        pause+=dt;
        w.update(dt,in);
        if(pause<a.hold)return;
        if(a.train){
            w.interact();
            if(!w.riding()){failed=true;stop();return;}
        }
        if(++index>=std::size(route))stop();
        ridingTime=pause=stalled=0;
        previous=1e9;
        started=false;
    }else{
        if(dist>=previous-.0001)stalled+=dt;
        else stalled=0;
        previous=dist;
        if(stalled>1.5){
            fprintf(stderr,"Route stopped near point %zu (%.3f %.3f %.3f)\n",index,w.pose.x,w.pose.y,w.pose.z);
            failed=true;
            stop();
            return;
        }
        auto speed=std::min(a.speed,.72+dist*1.5);
        double yaw=w.pose.yaw+in.yaw;
        in.fast=true;
        in.forward=float((dx*sin(yaw)+dy*cos(yaw))*speed/(5.4*dist));
        in.right=float((dx*cos(yaw)-dy*sin(yaw))*speed/(5.4*dist));
        w.update(dt,in);
    }
}
void testWalkthrough(NSDictionary* scene){
    for(double dt:{1./24,1./60,1./120,.079}){
        World w(scene);
        Walkthrough tour;
        tour.begin(w);
        double dragged=0;
        while(tour.running && w.clock<1050){
            auto before=w.pose;
            bool vehicle=w.riding();
            tour.advance(w,dt);
            double walked=std::hypot(w.pose.x-before.x,w.pose.y-before.y);
            if(!vehicle && !w.riding() && walked>1.e-6 && walked<.53*dt)
                dragged+=dt;
            else dragged=0;
            if(dragged>.45)throw std::runtime_error("Guide dragging along a wall at "+
                std::to_string(w.pose.x)+","+std::to_string(w.pose.y)+","+std::to_string(w.pose.z));
            if(!w.riding()&&!w.valid(w.pose))throw std::runtime_error("Unsupported tour pose");
        }
        if(tour.failed||tour.running||std::hypot(w.pose.x-w.spots[0].pose.x,w.pose.y-w.spots[0].pose.y)>.20)throw std::runtime_error("Tour did not return to station");
        printf("Guided round trip: %.1fs (dt=%.4f)\n",w.clock,dt);
    }
}
