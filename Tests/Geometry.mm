// Regression check against the rendered meshes, independent of the authored
// walk/block rectangles. Units here are metres in the Blender coordinate frame.
#import "World/World.hpp"
#include <simd/simd.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <map>
#include <stdexcept>
#include <vector>

namespace {
using Point3 = simd_double3;
using Triangle = std::array<Point3,3>;
constexpr double spacing=.08, floorTolerance=.06;
constexpr double shin=.21, head=1.85; // allow visible step noses; eye height + 20 cm
constexpr double bodyRadius=.25, shoulder=.248; // World foot radius, 2 mm contact margin

struct PackedVertex {
    float x, z, minusY;
    uint8_t attributes[12];
    Point3 unpack() const { return Point3{x,-minusY,z}; }
};
static_assert(sizeof(PackedVertex)==24);

struct Region {
    Point3 lo,hi;
    bool overlaps(const Point3& l,const Point3& h) const {
        return l.x<=hi.x && l.y<=hi.y && h.x>=lo.x && h.y>=lo.y;
    }
};

struct Plane : Region {
    Point3 origin, gradient;
    Point3 along{}, across{};
    double run=0, halfWidth=0;
    bool manual=false;
    bool oblique() const { return along.x!=0 && along.y!=0; }
    bool localGrid() const { return oblique() || (manual && halfWidth-bodyRadius<spacing*.5); }
    bool shoulders(bool wing) const { return manual || (wing && gradient.x!=0); }
    double tolerance() const {
        // Even a full foot radius of travel over a shallow access incline
        // changes its elevation by less than the slab tolerance.
        return oblique() || simd_length(gradient)*bodyRadius<=floorTolerance ? floorTolerance:shin;
    }
    double height(Point3 p) const { return origin.z+simd_dot(gradient,p-origin); }
    // A diagonal bridge owns only its strip, not the two large wedges on
    // either side of its bounding box. Keep the support grid in bridge metres.
    Point3 local(Point3 p) const {
        return {simd_dot(along,p-origin),simd_dot(across,p-origin),p.z};
    }
    bool contains(Point3 p) const {
        if(!oblique())return overlaps(p,p);
        Point3 q=local(p);
        return q.x>=-1e-9 && q.x<=run+1e-9 && std::abs(q.y)<=halfWidth+1e-9;
    }
};

// Project opaque triangles near a floor or its idealized incline to a support
// grid. A missing deck would otherwise pass tests against walk metadata alone.
struct Level {
    Region extent;
    std::vector<Region> patches;
    int columns=0, rows=0;
    std::vector<bool> covered;
    int xIndex(double x) const { return int(std::lround((x-extent.lo.x)/spacing)); }
    int yIndex(double y) const { return int(std::lround((y-extent.lo.y)/spacing)); }
    void allocate() {
        columns=2+xIndex(extent.hi.x);
        rows=2+yIndex(extent.hi.y);
        covered.resize(size_t(columns)*rows);
    }
    void raster(const Triangle& t,const Point3& l,const Point3& h,
                const std::array<double,3>& gap,double tolerance) {
        const Point3 a=t[1]-t[0], b=t[2]-t[0];
        const double det=a.x*b.y-a.y*b.x;
        if(std::abs(det)<1e-10)return;
        // At a landing only one end of a long sloped triangle may support the
        // flat patch. Check the actual height under each foot in that case.
        // Never treat a near-vertical wall crossing the floor as a walkway.
        const bool partial=std::any_of(gap.begin(),gap.end(),[&](double v){return std::abs(v)>tolerance;});
        if(partial && simd_length(simd_cross(a,b).xy)>.6001*std::abs(det))return;
        // Float GLB positions and double walk limits can differ by several
        // micrometres at a wing landing. Use a world-space tolerance of 0.1 mm.
        const double d=.0001/std::abs(det);
        const double eu=d*simd_length(b.xy), ev=d*simd_length(a.xy);
        const double ew=d*simd_length(b.xy-a.xy);
        const int startX=std::max(0,xIndex(l.x)),endX=std::min(columns-1,xIndex(h.x));
        const int startY=std::max(0,yIndex(l.y)),endY=std::min(rows-1,yIndex(h.y));
        for(int j=startY;j<=endY;j++)for(int i=startX;i<=endX;i++) {
            const double u=extent.lo.x+i*spacing-t[0].x,v=extent.lo.y+j*spacing-t[0].y;
            const double s=(u*b.y-v*b.x)/det, q=(v*a.x-u*a.y)/det;
            if(s< -eu || q< -ev || s+q>1+ew)continue;
            if(partial && std::abs(gap[0]+s*(gap[1]-gap[0])+q*(gap[2]-gap[0]))>tolerance)continue;
            covered[size_t(j)*columns+i]=true;
        }
    }
};

struct Failure {
    size_t count=0;
    Point3 first{};
    void record(Point3 p) { if(!count++) first=p; }
};

struct Probe {
    World world;
    std::vector<simd_double2> boarding;
    bool escalator=false, portal=false, platform=false;
    bool trim=false, landing=false, wing=false;
    size_t jambSamples=0, soffitSamples=0, manualSamples=0, landingSamples=0;
    double doorShift=0;
    size_t portalSamples=0;
    std::vector<Level> levels;
    std::vector<Plane> planes;
    std::map<std::string,Failure> failures;
    size_t triangles=0,clearance=0,support=0;

    // Replay both edges of the E zone. Subdivide discontinuities too, so a
    // jump from platform to car cannot step over a thin pane between ticks.
    void board(int index,int route,float side) {
        World w=world;
        w.warp(index);
        for(int i=0;i<55;i++)w.update(1./120,{.right=side,.yaw=float(-w.pose.yaw),.fast=true});
        for(int i=0;i<390;i++)w.update(1./120,{.forward=route?1.f:-1.f});
        if(w.platform()!=0 || w.line()!=route)throw std::runtime_error("Missing side approach to shuttle");
        Pose p=w.pose;
        w.interact();
        for(int i=0;i<420 && w.riding();i++) {
            auto q=w.pose;
            int n=std::max(1,int(std::ceil(std::hypot(q.x-p.x,q.y-p.y)/.03)));
            for(int j=1;j<=n;j++)
                boarding.push_back(simd_double2{std::lerp(p.x,q.x,double(j)/n),std::lerp(p.y,q.y,double(j)/n)});
            // Sample the last alignment tick before inspecting the door.
            if(std::abs(q.y-w.rail.trainY[route])<1e-6)return;
            if(w.doors[route*2]<1.)break;
            p=q;
            w.update(1./120,{});
        }
        throw std::runtime_error("Door closed before boarding");
    }
    // Keep the full useful width of the two-way stair and both landings.
    // A smaller patch must not hide an overhang by making it unreachable.
    void traverse(Point3 p,Point3 q) const {
        for(double dy:{-.949,0.,.949})for(bool fast:{false,true}){
            World w=world;
            const float sign=q.x>p.x?1.f:-1.f;
            w.pose={p.x-.8*sign,p.y+dy,p.z};
            if(!w.valid(w.pose))throw std::runtime_error("Blocked shuttle stair approach");
            for(int i=0;i<320 && (w.pose.x-q.x)*sign<.8;i++)
                w.update(.05,{.right=sign,.fast=fast});
            if((w.pose.x-q.x)*sign<.8 || std::abs(w.pose.z-q.z)>.001 || !w.valid(w.pose))
                throw std::runtime_error("Blocked shuttle stair or landing");
        }
    }
    explicit Probe(NSDictionary *scene) : world(scene) {
        for(int i=0;i<int(world.spots.size());i++)if(world.spots[i].key=="shuttle")
            for(int route:{0,1})for(float side:{-1.f,1.f})board(i,route,side);
        // Separate the two islands at shared floor heights. Otherwise an 8 cm
        // grid extends across the channel and changes T1's sampling origin.
        std::map<std::pair<double,bool>,Level> flat;
        for(NSArray *patch in scene[@"walk"]) {
            const double z=[patch[4] doubleValue];
            Region r{{[patch[0] doubleValue],[patch[1] doubleValue],z},
                     {[patch[2] doubleValue],[patch[3] doubleValue],z}};
            auto& l=flat[{z,r.hi.y< -500.}];
            if(l.patches.empty())l.extent=r;
            else {
                l.extent.lo=simd_min(l.extent.lo,r.lo);
                l.extent.hi=simd_max(l.extent.hi,r.hi);
            }
            l.patches.push_back(r);
        }
        for(auto& [z,l]:flat) {
            planes.push_back({l.extent,l.extent.lo,{}});
            levels.push_back(std::move(l));
        }
        for(NSArray *a in scene[@"ramp"]) {
            Point3 p{[a[0] doubleValue],[a[1] doubleValue],[a[2] doubleValue]};
            Point3 q{[a[3] doubleValue],[a[4] doubleValue],[a[5] doubleValue]};
            if(scene[@"shuttle"] && p.z!=q.z && p.y==world.rail.stairY && p.y==q.y){
                traverse(p,q);traverse(q,p);
            }
            const Point3 d=q-p;
            const double w=[a[6] doubleValue]*.5;
            const double run=std::hypot(d.x,d.y);
            const Point3 along={d.x/run,d.y/run,0},across={along.y,-along.x,0};
            const Point3 halfWidth=simd_abs(across)*w;
            Region r{simd_min(p,q)-halfWidth,simd_max(p,q)+halfWidth};
            planes.push_back({r,p,along*(d.z/run),along,across,run,w,[a[7] doubleValue]==0});
            if(planes.back().localGrid()){
                // Anchor a row on the centreline even if the walkable width
                // after subtracting two body radii is below the grid pitch.
                const double span=std::ceil(w/spacing)*spacing;
                r={{0,-span,r.lo.z},{run,span,r.hi.z}};
            }
            levels.push_back(Level{r,{r},0,0,{}});
        }
        for(auto& l:levels)l.allocate();
    }

    // Slice each triangle parallel to the floor or stair slope, clipped between
    // shin and head height. Thin rails and mullions can fall between grid points,
    // so sample along the actual intersection line, including both ends.
    void slice(const Triangle& t,const Plane& f,const char* name) {
        double heights[3];
        for(int j=0;j<3;j++) heights[j]=t[j].z-f.height(t[j]);
        auto [low,high]=std::minmax_element(heights,heights+3);
        const double a=std::max(shin,*low),b=std::min(head,*high);
        if(a>b)return;
        auto probeLine=[&](Point3 u,Point3 v) {
            int steps=std::max(1,int(std::ceil(simd_length(v-u)/spacing)));
            for(int i=0;i<=steps;i++){
                const Point3 p=u+(v-u)*(double(i)/steps);
                // An overhanging mezzanine may end just outside a sloped
                // walking patch. Test both shoulders before clipping to it.
                if(f.shoulders(wing))for(double offset:{-shoulder,shoulder}){
                    // In a narrow tube both full offsets can fall outside the
                    // centre strip. Check the nearest permitted offset too.
                    const double reach=std::max(0.,f.halfWidth-bodyRadius-1e-9);
                    if(reach<shoulder){
                        const double side=simd_dot(f.across,p-f.origin);
                        offset=std::clamp(side+offset,-reach,reach)-side;
                        if(std::abs(offset)>shoulder+1e-9)continue;
                    }
                    Point3 feet=p+offset*f.across;
                    if(!f.contains(feet))continue;
                    feet.z=f.height(feet);
                    if(wing && !f.manual && f.gradient.x!=0)++soffitSamples;
                    if(f.manual)++manualSamples;
                    if(world.valid({feet.x,feet.y,feet.z}))failures[name].record(p);
                }
                if(!f.contains(p))continue;
                ++clearance;
                if(world.valid(Pose{p.x,p.y,f.height(p),0,0})) failures[name].record(p);
                // Probe the whole grip, its collars and both ends. A body
                // can approach a post diagonally from the cross aisle.
                if(f.lo.z==f.hi.z && (trim || landing ||
                   (platform && f.lo.z==world.rail.z && std::abs(p.y-world.rail.stairY)<=2.625))){
                    static const auto offsets=[]{
                        std::array<simd_double2,16> ring;
                        for(size_t j=0;j<ring.size();j++){
                            const double a=j*M_PI/8;
                            ring[j]=simd_double2{.248*std::cos(a),.248*std::sin(a)};
                        }
                        return ring;
                    }();
                    if(landing)++landingSamples;
                    else ++jambSamples;
                    for(auto offset:offsets){
                        if(world.valid({p.x+offset.x,p.y+offset.y,f.lo.z})){
                            failures[name].record(p);
                            break;
                        }
                    }
                }
                // The newel is wider than the centre rail. Probe both sides
                // at body radius against the actual skirt and return geometry.
                if(escalator)for(double offset:{-.248,.248}){
                    const bool across=std::abs(f.gradient.x)>0.;
                    if(world.valid({p.x+(across?0.:offset),p.y+(across?offset:0.),f.height(p)}))
                        failures[name].record(p);
                }
                // Pillars project beyond both the screen face and its end.
                // Probe the platform-facing half-disc, including its corners.
                const int route=p.y>world.rail.stairY;
                const double inward=route?-1.:1.;
                const double edge=inward*(p.y-world.rail.trainY[route]);
                if(platform && f.lo.z==world.rail.z && f.hi.z==f.lo.z && edge>=1.45 && edge<1.8)
                    for(int j=0;j<=8;j++){
                        double a=j*M_PI/8;
                        if(world.valid({p.x+.248*std::cos(a),p.y+inward*.248*std::sin(a),f.lo.z})){
                            failures[name].record(p);
                            break;
                        }
                    }
                if(portal && f.lo.z==world.rail.z && f.hi.z==f.lo.z && edge<2.55 &&
                   std::abs(p.x+doorShift+world.rail.stops[0])<3.) {
                    ++portalSamples;
                    simd_double2 panel{p.x+doorShift,p.y};
                    for(auto person:boarding)if(simd_length_squared(panel-person)<.248*.248){
                        failures[name].record(p);
                        break;
                    }
                }
            }
        };
        if(*high-*low<1e-9) {
            for(int j=0;j<3;j++)probeLine(t[j],(t[(j+1)%3]+t[(j+2)%3])*.5);
            return;
        }
        for(double fraction:{.02,.50,.98}) {
            double h=a+(b-a)*fraction;
            Point3 ends[2];
            int n=0;
            for(int i=0;i<3;i++) {
                const int j=(i+1)%3;
                if((heights[i]>h)==(heights[j]>h)) continue;
                const double k=(h-heights[i])/(heights[j]-heights[i]);
                ends[n++]=t[i]+(t[j]-t[i])*k;
            }
            if(n==2)probeLine(ends[0],ends[1]);
        }
    }
    void inspect(const Triangle& t,bool glass,const char* name) {
        ++triangles;
        const Point3 l=simd_min(t[0],simd_min(t[1],t[2])), h=simd_max(t[0],simd_max(t[1],t[2]));
        for(size_t i=0;i<planes.size();i++) {
            auto& f=planes[i];
            if(l.z>f.hi.z+head || h.z<f.lo.z-shin)continue;
            const Point3 margin=f.shoulders(wing) ? simd_abs(f.across)*shoulder : Point3{};
            if(!f.overlaps(l-margin,h+margin))continue;
            if(!glass && l.z<=f.hi.z+shin){
                // Flat slabs sit within 6 cm. The carrier is continuous while
                // each step tread can differ from the slope by up to a riser.
                const double tol=f.tolerance();
                const std::array<double,3> gap={t[0].z-f.height(t[0]),t[1].z-f.height(t[1]),t[2].z-f.height(t[2])};
                auto [low,high]=std::minmax_element(gap.begin(),gap.end());
                if(*low<=tol && *high>=-tol){
                    if(f.localGrid()){
                        Triangle local{f.local(t[0]),f.local(t[1]),f.local(t[2])};
                        levels[i].raster(local,simd_min(local[0],simd_min(local[1],local[2])),
                                              simd_max(local[0],simd_max(local[1],local[2])),gap,tol);
                    }else levels[i].raster(t,l,h,gap,tol);
                }
            }
            if(h.z>=f.lo.z+shin)slice(t,f,name);
        }
    }
    void verify() {
        size_t manualRuns=0,manualSupport=0;
        for(size_t layer=0;layer<levels.size();layer++) for(auto patch:levels[layer].patches) {
            const auto& l=levels[layer];
            const auto& f=planes[layer];
            const size_t before=support;
            for(int j=l.yIndex(patch.lo.y);j<=l.yIndex(patch.hi.y);j++)
                for(int i=l.xIndex(patch.lo.x);i<=l.xIndex(patch.hi.x);i++) {
                    Point3 p{l.extent.lo.x+i*spacing,l.extent.lo.y+j*spacing,0};
                    if(f.localGrid()){
                        p=f.origin+p.x*f.along+p.y*f.across;
                        if(!f.contains(p))continue;
                    }
                    p.z=f.height(p);
                    if(!world.valid(Pose{p.x,p.y,p.z,0,0}))continue;
                    ++support;
                    if(!l.covered[size_t(j)*l.columns+i])failures["Missing floor"].record(p);
                }
            // A completely obstructed bridge must not pass just because
            // World::valid rejected every sample on that layer.
            if(f.manual){
                ++manualRuns;
                manualSupport+=support-before;
                if(before==support)failures["Unusable walk ramp"].record(f.origin);
            }
        }
        printf("Geometry: %zu instanced triangles, %zu clearance probes, %zu floor probes\n",
               triangles,clearance,support);
        for(auto& [name,fail]:failures)
            fprintf(stderr,"Geometry: %s, %zu hits, first (%.3f, %.3f, %.3f) m\n",
                    name.c_str(),fail.count,fail.first.x,fail.first.y,fail.first.z);
        printf("Geometry: %zu trim samples, %zu stair shoulder probes\n",jambSamples,soffitSamples);
        printf("Geometry: %zu unpowered runs, %zu floor and %zu shoulder probes\n",
               manualRuns,manualSupport,manualSamples);
        printf("Geometry: %zu landing trim probes\n",landingSamples);
        if(!boarding.empty()&&(!jambSamples||!soffitSamples))
            throw std::runtime_error("Missing bridge or stair clearance samples");
        if(!failures.empty() || !support || !clearance)
            throw std::runtime_error("Walkable surface disagrees with rendered mesh");
        if(!boarding.empty()&&!portalSamples)throw std::runtime_error("Missing boarding geometry");
    }
};
}

void geometryTests(NSDictionary *scene,NSData *mesh) {
    const size_t nv=[scene[@"vertices"] unsignedIntegerValue],ni=[scene[@"indices"] unsignedIntegerValue];
    if(mesh.length!=nv*sizeof(PackedVertex)+ni*sizeof(uint32_t))
        throw std::runtime_error("Unexpected cooked mesh size");
    const auto* verts=static_cast<const PackedVertex*>(mesh.bytes);
    const auto* indices=reinterpret_cast<const uint32_t*>(verts+nv);
    Probe test(scene);
    for(NSDictionary *surface in scene[@"surfaces"]) {
        const size_t first=[surface[@"first"] unsignedIntegerValue],count=[surface[@"count"] unsignedIntegerValue];
        if(count%3 || first>ni || count>ni-first)throw std::runtime_error("Invalid mesh range");
        const bool glass=[surface[@"glass"] boolValue];
        NSString *key=surface[@"name"];
        if([key hasPrefix:@"traffic."])continue; // local aircraft coordinates
        const char* name=key.UTF8String;
        test.escalator=scene[@"steps"][key]!=nil ||
                       [key isEqual:@"transfer.to2"] || [key isEqual:@"transfer.to3"];
        test.wing=[key hasPrefix:@"air_shell_"];
        test.trim=[key hasPrefix:@"Canyon links "] || [key isEqual:@"can.bridge.fittings"] ||
                  [key isEqual:@"can.lift.landings"] || [key isEqual:@"Entry and bridge"] ||
                  [key isEqual:@"can.bridge.inserts"] || [key isEqual:@"can.crossing.fittings"] ||
                  [key hasPrefix:@"can.arcade."] || [key isEqual:@"Hall interior"] ||
                  [key isEqual:@"Hall ends"] ||
                  [key isEqual:@"transfer.hall"] || [key isEqual:@"transfer.central"] ||
                  [key isEqual:@"transfer.exit"] || [key isEqual:@"transfer.hall_wall"];
        // The sloping strip ends at the platform. Keep probing its grab rails,
        // the hinged bridge jambs and pillar corners on the level approaches.
        test.landing=[key hasPrefix:@"t2.arr.ramp."] || [key hasPrefix:@"t2.arr.stair."] ||
                     [key hasPrefix:@"wingin.flights."] || [key hasPrefix:@"wingin.bridge."] ||
                     [key hasPrefix:@"aero.steps."] || [key hasPrefix:@"curb.stairs."] || [key hasPrefix:@"ingress.well."] ||
                     [key hasPrefix:@"ingress.central."];
        test.platform=[key hasPrefix:@"air_station_"];
        test.portal=test.platform || [key hasPrefix:@"train_n"];
        // Renderer::pass translates the fully open north car doors by ±1.10 m.
        test.doorShift=[key hasSuffix:@"_left"]?-1.10:[key hasSuffix:@"_right"]?1.10:0.;
        for(NSArray *pos in surface[@"instances"]) {
            Point3 translation{[pos[0] doubleValue],-[pos[2] doubleValue],[pos[1] doubleValue]};
            for(size_t i=first;i<first+count;i+=3) {
                Triangle t;
                for(int j=0;j<3;j++) {
                    if(indices[i+j]>=nv)throw std::runtime_error("Invalid mesh index");
                    t[j]=verts[indices[i+j]].unpack()+translation;
                }
                test.inspect(t,glass,name);
            }
        }
    }
    test.verify();
}
