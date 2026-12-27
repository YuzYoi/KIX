#pragma once
// Foot-level coordinates, in the same metric frame as World::Pose. The
// flipped plan points up the terminal's +Y axis, not towards true north.
// Flight directions and room uses follow the operator's plans. Doorways,
// islands and the limits of each accessible area come from this scene.
#include <algorithm>
#include <array>
#include <cmath>
#include <vector>

namespace kix::plan {

constexpr int island=0, t2=5, mezzanine=6, levelCount=7;
constexpr double first=-18.6, second=-11.7, third=-4.8, fourth=0;
constexpr double siteGround=-18.85;
struct Point {
    double x=0,y=0;
    double distance(Point b) const { return std::hypot(x-b.x,y-b.y); }
};
struct Position {
    Point p;
    double z=0,yaw=0;
};
struct Box {
    double x=0,y=0,u=0,v=0;
    double width() const { return u-x; }
    double height() const { return v-y; }
    Point center() const { return {(x+u)*.5,(y+v)*.5}; }
    bool contains(Point p,double pad=0) const {
        return p.x>=x-pad && p.x<=u+pad && p.y>=y-pad && p.y<=v+pad;
    }
    void include(Point p) {
        x=std::min(x,p.x); y=std::min(y,p.y); u=std::max(u,p.x); v=std::max(v,p.y);
    }
    void includeBox(Box b) { include({b.x,b.y}); include({b.u,b.v}); }
};

// T2 lies across the channel. The channel, not a guessed "far enough
// from the station" threshold, separates it from the T1 pickup stairs.
inline int levelAt(double z) {
    if(z>40)return island;
    if(z<(first+second)*.5)return 1;
    if(z<(second+third)*.5)return 2;
    return z<(third+fourth)*.5 ? 3 : 4;
}
struct Ramp {
    Point a,b;
    double z,endZ,width,speed;
    int from,to;
    // Match World::Grid. A boarding bridge can be diagonal. Its bounding
    // rectangle is for culling only, never evidence of support at a point.
    double length=a.distance(b);
    Point axis={(b.x-a.x)/length,(b.y-a.y)/length};
    Box bounds() const {
        double dx=std::abs(axis.y)*width*.5, dy=std::abs(axis.x)*width*.5;
        return {std::min(a.x,b.x)-dx,std::min(a.y,b.y)-dy,
                std::max(a.x,b.x)+dx,std::max(a.y,b.y)+dy};
    }
    double progress(Point p) const {
        return ((p.x-a.x)*axis.x+(p.y-a.y)*axis.y)/length;
    }
    bool covers(Point p) const {
        double t=progress(p);
        return t>=-1e-9 && t<=1+1e-9 &&
               std::abs((p.x-a.x)*axis.y-(p.y-a.y)*axis.x)<=width*.5+1e-9;
    }
    bool onSurface(Position at) const {
        return covers(at.p) &&
               std::abs(at.z-std::lerp(z,endZ,progress(at.p)))<.05;
    }
};
struct Rail {
    std::array<double,3> stops{};
    std::array<double,2> trainY{};
    double z=third,stairY=0,offset=0;
    bool valid() const { return stops[0]>0 && stops[0]<stops[1] && stops[1]<stops[2]; }
    int branch(Position at) const {
        const double x=std::abs(at.p.x);
        if(!valid() || std::abs(at.z-z)>.05 || x<stops[0]+std::min(0.,offset)-.3)return -1;
        for(int i=0;i<2;i++)
            if(std::abs(at.p.y-trainY[i])<.42 && x<=stops[i+1]+std::max(0.,offset)+.3)return i;
        return -1;
    }
};
struct Floors {
    Rail rail;
    double channel=-556;
    std::vector<Ramp> ramps;
    // Aircraft sills (some at -16.04) belong to a continuous 2F bridge.
    // Do not send a passenger to the bus gates on 1F for part of the slope.
    // Only classify existing surfaces in the exported link's height range.
    struct Bridge { Box bounds; double low; int gate; };
    std::vector<Bridge> bridges;
    int bridgeAt(Point p,double z) const {
        if(z>second+.05)return 0;
        for(const auto &b:bridges)
            if(z>=b.low-.05 && b.bounds.contains(p,4.))return b.gate;
        return 0;
    }
    int flat(Point p,double z) const {
        if(p.y<channel)return z> -16.1 ? mezzanine : t2;
        int f=levelAt(z);
        return f==1 && bridgeAt(p,z)?2:f;
    }
    int level(Position at) const {
        // A 2F–4F Canyon escalator and the 3F–1F arrivals transfer skip
        // the intermediate floor. Do not reclassify people above/below it.
        for(const auto &r:ramps)if(r.from!=r.to && r.onSurface(at))
            return r.progress(at.p)<.5 ? r.from : r.to;
        return flat(at.p,at.z);
    }
};
struct Projection {
    Point center;
    double scale=1;
    // Points and logical pixels share this single inverse during hit testing,
    // dragging, magnification and cached map drawing.
    Point project(Point p) const {return {(p.x-center.x)*scale,(center.y-p.y)*scale};}
    Point unproject(Point q) const {return {center.x+q.x/scale,center.y-q.y/scale};}
    void zoom(double newScale,Point pivot) {
        Point fixed=unproject(pivot);
        scale=newScale;
        center={fixed.x-pivot.x/scale,fixed.y+pivot.y/scale};
    }
};
} // namespace kix::plan
