#import "World.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <stdexcept>
#include <string_view>
#include <unordered_map>
#include <unordered_set>

namespace {
// The GLB supplies both stop distances and the two facing platform edges.
// Artwork destinations, collision, animation and interaction must agree.
static World::Shuttle readShuttle(NSDictionary* object) {
    auto expect=[](bool ok){
        if(!ok)throw std::runtime_error("Invalid Wing Shuttle geometry");
    };
    auto number=[&](NSNumber* n){
        expect([n isKindOfClass:NSNumber.class] && std::isfinite(n.doubleValue));
        return n.doubleValue;
    };
    auto array=[&](NSArray* values,auto& target){
        expect([values isKindOfClass:NSArray.class] && values.count==target.size());
        for(size_t i=0;i<target.size();i++)target[i]=number(values[i]);
    };
    World::Shuttle s;
    expect([object isKindOfClass:NSDictionary.class]);
    array(object[@"stops"],s.stops);
    array(object[@"trainY"],s.trainY);
    array(object[@"platformY"],s.platformY);
    array(object[@"approachY"],s.approachY);
    s.halfX=number(object[@"triggerHalfX"]);
    s.stairY=number(object[@"stairY"]);
    s.z=number(object[@"z"]);
    NSArray* zones=object[@"triggerY"];
    expect([zones isKindOfClass:NSArray.class] && zones.count==2);
    for(int i=0;i<2;i++){
        std::array<double,2> range;
        array(zones[i],range);
        s.low[i]=range[0];s.high[i]=range[1];
        expect(s.low[i]<s.approachY[i] && s.approachY[i]<s.high[i] &&
               s.low[i]<s.platformY[i] && s.platformY[i]<s.high[i] &&
               (i?s.trainY[i]>s.high[i]:s.trainY[i]<s.low[i]));
    }
    expect(s.stops[0]>0 && s.stops[1]>s.stops[0]+32 && s.stops[2]>s.stops[1]+32 &&
           s.stops[2]<900 && s.high[0]<=s.stairY && s.low[1]>=s.stairY && s.halfX>0 && s.halfX<=3.);
    // The two arrivals cars lie towards the main building. Their boarding
    // strips flank the departure stairs and do not extend across the stairs.
    NSArray *offsets=object[@"arrivalOffsets"], *arrivals=object[@"arrivalTriggerY"];
    if(offsets || arrivals){
        array(offsets,s.arrivalOffsets);
        expect([arrivals isKindOfClass:NSArray.class] && arrivals.count==2);
        double previous=0;
        for(double dx:s.arrivalOffsets){
            // All three door zones must be disjoint within the 28.15 m train.
            expect(dx<=previous-2*s.halfX && dx-s.halfX>=-28.15 && s.stops[0]+dx>s.halfX);
            previous=dx;
        }
        for(int i=0;i<2;i++){
            std::array<double,2> range;
            array(arrivals[i],range);
            s.arrivalLow[i]=range[0];s.arrivalHigh[i]=range[1];
            expect(s.low[i]<=range[0] && range[1]<=s.high[i] &&
                   range[0]<s.approachY[i] && s.approachY[i]<range[1] &&
                   range[0]<s.platformY[i] && s.platformY[i]<range[1]);
        }
    }
    return s;
}

constexpr double R=.25, step=1./120, rad=M_PI/180;
constexpr double passengerRadius=1.2;
int passengerFloor(double z){
    if(std::abs(z+18.6)<.001)return 1;
    if(std::abs(z+11.7)<.001)return 2;
    if(std::abs(z+5.)<.001 || std::abs(z+4.8)<.001)return 3; // landside, airside
    if(std::abs(z)<.001)return 4;
    return 0;
}
double ease(double t) {
    t=std::clamp(t,0.,1.);
    return t*t*(3.-2.*t);
}
struct LiftLobby {
    // Before the recessed lobbies were modelled the lift met the gallery.
    double center=1.4,nearY=.35,farY=2.75,half=1.25;
    bool contains(double dx,double y) const {
        return std::abs(dx)<=half+1e-8 && y>=nearY-1e-8 && y<=farY+1e-8;
    }
    double exitYaw(int floor) const {
        if(center>=0)return (floor==3?82:floor==4?-52:-82)*rad;
        // Frame the arrivals pillar or the opening between the departure
        // trusses. On 2F/3F keep the forward path inside the short rails
        // until the foot disc clears the gallery edge at y = -0.8.
        if(floor==1)return -38*rad;
        if(floor==4)return -23*rad;
        return -std::min(34*rad,std::atan2(half-R,std::max(0.,-.8-center)+R));
    }
};
void checkLiftData(NSArray *data,NSUInteger count){
    if(![data isKindOfClass:NSArray.class] || data.count!=count)
        throw std::runtime_error("Invalid lift metadata");
    for(id item in data)if(![item isKindOfClass:NSNumber.class] ||
                         !std::isfinite([item doubleValue]) || std::abs([item doubleValue])>2000)
        throw std::runtime_error("Invalid lift coordinate");
}
struct Bounds2 {
    double l,b,r,t,z;
    unsigned district=0;
    bool covers(double x,double y,double d=0) const {
        return x>=l+d && x<=r-d && y>=b+d && y<=t-d;
    }
    bool grazesCorner(Pose p,double x,double y) const {
        // A swept disc can just graze the rounded edge of a collision
        // rectangle between two walk samples. Test the closest point on
        // the alignment segment to each corner, including diagonal braces.
        double dx=x-p.x,dy=y-p.y,len2=dx*dx+dy*dy;
        if(len2==0 || std::abs(p.z-z)>.24)return false;
        for(double u:{l,r})for(double v:{b,t}){
            double along=(u-p.x)*dx+(v-p.y)*dy;
            if(along<=0 || along>=len2)continue; // endpoints checked separately
            double cross=(u-p.x)*dy-(v-p.y)*dx;
            if(cross*cross<R*R*len2)return true;
        }
        return false;
    }
};
struct Ramp {
    Bounds2 area;
    double x,y,dx,dy,length,halfWidth,slope,speed;
    bool oblique() const {return dx && dy;}
    double along(double u,double v) const {return (u-x)*dx+(v-y)*dy;}
    double across(double u,double v) const {return (u-x)*dy-(v-y)*dx;}
    bool clearSides(double u,double v,double inset) const {
        if(!oblique())return dx ? v>=area.b+inset && v<=area.t-inset
                                : u>=area.l+inset && u<=area.r-inset;
        return std::abs(across(u,v))<=halfWidth-inset+1e-9;
    }
    bool covers(double u,double v,double inset=0) const {
        if(!area.covers(u,v,inset))return false;
        if(!oblique())return true;
        // The cell index holds an axis-aligned box. Only the actual bridge
        // strip supplies support, including at floor and ramp joins.
        double t=along(u,v);
        return t>=inset-1e-9 && t<=length-inset+1e-9 && clearSides(u,v,inset);
    }
    double elevation(double u,double v) const {
        return area.z+along(u,v)*slope;
    }
};
struct Cell {
    std::vector<Bounds2> floors, solids;
    std::vector<Ramp> ramps;
    std::vector<unsigned> landmarks;
};
int key(int a,int b){return a*4096+b;}
int tile(double x){return int(std::floor(x/10));}
double num(NSArray *a,int i){return [a[i] doubleValue];}
}

struct World::Grid {
    std::unordered_map<int,Cell> cells;
    struct Landmark {
        double x,y,z,radius,depth;
        std::string_view area; // empty for a menu destination or lift landing
        std::string label;
    };
    std::vector<Landmark> landmarks;
    void mark(const Pose& p,double radius,double depth,std::string_view area,std::string label){
        if(!std::isfinite(p.x+p.y+p.z) || std::abs(p.x)>2000 || std::abs(p.y)>2000)return;
        unsigned id=unsigned(landmarks.size());
        landmarks.push_back({p.x,p.y,p.z,radius,depth,area,std::move(label)});
        // The navigation grid is already complete. A sign's range must not
        // allocate empty cells on the apron or outside the terminal.
        for(int x=tile(p.x-radius);x<=tile(p.x+radius);++x)
            for(int y=tile(p.y-depth);y<=tile(p.y+depth);++y)
                if(auto it=cells.find(key(x,y));it!=cells.end())it->second.landmarks.push_back(id);
    }
    // Spot names take precedence at jumps. Gate signs only apply on their
    // own deck, even when a ramp or another terminal sits in the same tile.
    const std::string* nearby(Pose at,std::string_view area)const{
        const Landmark *best=nullptr;
        double closest=0.;
        for(unsigned i:cell(at.x,at.y).landmarks){
            const auto& m=landmarks[i];
            const bool spot=m.area.empty();
            if(!spot && area!=m.area && !(area.empty() && m.area=="airside"))continue;
            if(std::abs(at.z-m.z)>=(spot?.06:.001) || std::abs(at.y-m.y)>m.depth)continue;
            const double u=at.x-m.x,v=at.y-m.y,d=u*u+v*v;
            if(d>=m.radius*m.radius)continue;
            if(spot)return &m.label;
            if(!best || d<closest){closest=d;best=&m;}
        }
        return best?&best->label:nullptr;
    }
    std::vector<std::string> districts{""};
    std::string_view district(Pose at) const {
        const Cell& c=cell(at.x,at.y);
        for(const auto& r:c.ramps)
            if(r.area.district && r.covers(at.x,at.y) &&
               std::abs(r.elevation(at.x,at.y)-at.z)<.03)return districts[r.area.district];
        for(auto i=c.floors.rbegin();i!=c.floors.rend();++i)
            if(i->district && i->covers(at.x,at.y) && std::abs(i->z-at.z)<.03)return districts[i->district];
        return {};
    }
    struct BusStation { std::vector<Pose> board; Pose drop; };
    std::array<BusStation,2> bus; // Aeroplaza, T2
    double busRadius=0;
    std::vector<PassengerLanding> passengerLandings;
    bool hasLift=false;
    double liftX=0,liftY=0;
    LiftLobby lobby;
    std::vector<Bounds2> lobbyBlocks;
    std::array<double,4> levels{};
    template<class F> void insert(Bounds2 r,F f){
        for(int i=tile(r.l-.5);i<=tile(r.r+.5);i++)
            for(int j=tile(r.b-.5);j<=tile(r.t+.5);j++) f(cells[key(i,j)]);
    }
    explicit Grid(NSDictionary* d) {
        if(NSArray *data=d[@"lift"]){
            checkLiftData(data,6);
            liftX=num(data,0);
            liftY=num(data,1);
            if(NSArray *a=d[@"liftLobby"]){
                checkLiftData(a,4);
                lobby={num(a,0),num(a,1),num(a,2),num(a,3)};
            }
            if(lobby.half<=R || liftY+R>=lobby.nearY ||
               lobby.nearY>=lobby.center || lobby.center>=lobby.farY)
                throw std::runtime_error("Invalid lift lobby bounds");
            for(int i=0;i<4;i++){
                levels[i]=num(data,2+i);
                if(i && levels[i]<=levels[i-1])
                    throw std::runtime_error("Invalid lift landing");
                // Leave the approach clear and stop the foot disc at the
                // call zone, including where the shaft is recessed.
                Bounds2 sill{liftX-lobby.half,liftY,liftX+lobby.half,lobby.nearY-R,levels[i]};
                insert(sill,[&](Cell& c){c.solids.push_back(sill);});
            }
            hasLift=true;
        }
        // Identify stacked concourses by the supporting surface, not an
        // XY bounding rectangle that also covers floors above and below.
        std::vector<unsigned> districtForWalk([d[@"walk"] count]),districtForRamp([d[@"ramp"] count]);
        for(NSArray *entry in d[@"districts"]){
            if(![entry isKindOfClass:NSArray.class]||entry.count!=5||![entry[0] isKindOfClass:NSString.class])
                throw std::runtime_error("Invalid district");
            auto assign=[&](auto& ids,int offset){
                for(int k=offset;k<=offset+1;k++)
                    if(![entry[k] isKindOfClass:NSNumber.class])
                        throw std::runtime_error("Invalid district range");
                NSUInteger a=[entry[offset] unsignedIntegerValue], b=[entry[offset+1] unsignedIntegerValue];
                if(a>b||b>ids.size())throw std::runtime_error("Invalid district range");
                std::fill(ids.begin()+a,ids.begin()+b,unsigned(districts.size()));
            };
            assign(districtForWalk,1);assign(districtForRamp,3);
            districts.emplace_back([entry[0] UTF8String]);
        }
        size_t walkIndex=0,rampIndex=0;
        for(NSString* type in @[@"walk",@"block"]){
            bool floor=[type isEqualToString:@"walk"];
            for(NSArray *a in d[type]){
                Bounds2 r{num(a,0),num(a,1),num(a,2),num(a,3),num(a,4)};
                if(floor)r.district=districtForWalk[walkIndex++];
                insert(r,[&](Cell& c){(floor?c.floors:c.solids).push_back(r);});
                if(hasLift && !floor && r.r>=liftX-lobby.half-R && r.l<=liftX+lobby.half+R &&
                   r.t>=lobby.nearY-R && r.b<=lobby.farY+R)lobbyBlocks.push_back(r);
            }
        }
        for(NSArray *a in d[@"ramp"]){
            if(![a isKindOfClass:NSArray.class] || a.count!=8)
                throw std::runtime_error("Invalid walk surface");
            for(id n in a)if(![n isKindOfClass:NSNumber.class] ||
                            !std::isfinite([n doubleValue]) || std::abs([n doubleValue])>2000)
                throw std::runtime_error("Invalid walk coordinate");
            double x=num(a,0),y=num(a,1),z=num(a,2),u=num(a,3),v=num(a,4);
            double dx=u-x,dy=v-y,w=num(a,6)*.5,len=hypot(dx,dy),speed=num(a,7);
            if(len<=0 || w<=R || (dx && dy && speed))throw std::runtime_error("Invalid walk surface");
            const double rx=w*std::abs(dy/len),ry=w*std::abs(dx/len);
            Bounds2 area{std::min(x,u)-rx,std::min(y,v)-ry,std::max(x,u)+rx,std::max(y,v)+ry,z};
            area.district=districtForRamp[rampIndex++];
            Ramp ramp{area,x,y,dx/len,dy/len,len,w,(num(a,5)-z)/len,speed};
            insert(area,[&](Cell& c){c.ramps.push_back(ramp);});
        }
    }
    const Cell& cell(double x,double y) const {
        static const Cell empty;
        auto i=cells.find(key(tile(x),tile(y)));
        return i==cells.end()?empty:i->second;
    }
    const Ramp* support(Pose at) const {
        for(const auto& a:cell(at.x,at.y).ramps)
            if(a.covers(at.x,at.y) && std::abs(a.elevation(at.x,at.y)-at.z)<.03)return &a;
        return nullptr;
    }

    // At most 5.4 cm per physics step. A ramp takes priority over the lower
    // floor in the same footprint. Side entry is barred by the landing rails.
    bool sample(double x,double y,double &h) const {
        const Cell& c=cell(x,y);
        bool found=false,interior=false;
        for(auto& ramp:c.ramps){
            if(!ramp.covers(x,y))continue;
            double height=ramp.elevation(x,y);
            if(fabs(h-height)>.046){
                if(height>h && height-h<2.32) return false;
                continue;
            }
            if((ramp.slope!=0 || ramp.oblique()) && !ramp.clearSides(x,y,R))return false;
            h=height;
            found=true;
            interior=ramp.covers(x,y,R);
            break;
        }
        if(!found)for(auto& f:c.floors)if(f.covers(x,y)&&fabs(h-f.z)<.046){
            found=true;
            interior=f.covers(x,y,R);
            h=f.z;
            break;
        }
        if(!found)return false;
        for(auto& s:c.solids){
            if(fabs(s.z-h)>.24 || !s.covers(x,y,-R))continue;
            double dx=x-std::clamp(x,s.l,s.r),dy=y-std::clamp(y,s.b,s.t);
            if(dx*dx+dy*dy<R*R)return false;
        }
        if(interior)return true;
        // Sample the foot disc on either side of seams, allowing one riser.
        for(int i=0;i<8;i++){
            static constexpr double unit[8]={1,.70710678,0,-.70710678,-1,-.70710678,0,.70710678};
            double u=x+unit[i]*R,v=y+unit[(i+2)&7]*R;
            bool ok=false;
            for(auto& f:c.floors)if(f.covers(u,v)&&fabs(h-f.z)<.18){ok=true;break;}
            if(!ok)for(auto& a:c.ramps)if(a.covers(u,v)&&fabs(a.elevation(u,v)-h)<.18){ok=true;break;}
            if(!ok)return false;
        }
        return true;
    }
};

World::World(NSDictionary* scene):grid(std::make_shared<Grid>(scene)) {
    if(NSArray *origin=scene[@"towerOrigin"]){
        if(![origin isKindOfClass:NSArray.class] || origin.count!=3)
            throw std::runtime_error("Invalid tower dimensions");
        tower={num(origin,0),num(origin,1),num(origin,2)};
        if(!valid({tower.x,tower.y+3.07,tower.z}) || !valid({tower.x,tower.y-4.10,tower.z}))
            throw std::runtime_error("Invalid tower survey");
    }
    if(NSArray *field=scene[@"airfield"]){
        if(![field isKindOfClass:NSArray.class]||field.count!=2)
            throw std::runtime_error("Missing second runway");
        for(int i=0;i<2;i++){
            NSArray* strip=field[i];
            if(![strip isKindOfClass:NSArray.class] || strip.count!=2 ||
               ![strip[0] isKindOfClass:NSArray.class] || [strip[0] count]!=4)
                throw std::runtime_error("Invalid runway survey");
            runways[i]={float(num(strip[0],0)),float(num(strip[0],1)),float(num(strip[0],2))};
        }
    }
    if(NSDictionary* plaza=scene[@"retail"]){
        auto readPath=[&](NSArray* a,std::vector<Pose>& path){
            if(![a isKindOfClass:NSArray.class] || a.count<2 || a.count>256)
                throw std::runtime_error("Invalid retail route");
            for(NSArray* v in a){
                if(![v isKindOfClass:NSArray.class] || v.count!=2)
                    throw std::runtime_error("Invalid retail point");
                Pose p={num(v,0),num(v,1),-11.7};
                if(!valid(p))throw std::runtime_error("Unreachable retail route");
                path.push_back(p);
            }
        };
        readPath(plaza[@"route"],retailRoute);
        readPath(plaza[@"cross"],retailCross);
    }
    if(scene[@"shuttle"]){
        rail=readShuttle(scene[@"shuttle"]);
        for(int i=0;i<4;i++)trainX[i]=(i%2?1.:-1.)*rail.stops[0];
        for(double offset:rail.arrivalOffsets)if(offset)
            for(int side:{-1,1})for(int branch:{0,1})for(int stop:{0,branch+1}){
                double x=side*(rail.stops[stop]+offset);
                if(!valid({x,rail.platformY[branch],rail.z}) || !valid({x,rail.approachY[branch],rail.z}))
                    throw std::runtime_error("Unreachable Wing Shuttle arrivals door");
            }
    }
    NSArray* layoutTable=scene[@"gateLayout"];
    if((layoutTable && ![layoutTable isKindOfClass:NSArray.class]) || layoutTable.count!=[scene[@"gateViews"] count])
        throw std::runtime_error("Missing gate geometry");
    for(NSArray* a in scene[@"spots"]){
        spots.push_back({[a[0] UTF8String],[a[1] UTF8String],
                         {num(a,2),num(a,3),num(a,4),num(a,5)*rad,num(a,6)*rad}});
        grid->mark(spots.back().pose,1.1,1.1,{},spots.back().name);
    }
    if(scene[@"bus"])loadBus(scene[@"bus"]);
    for(NSArray* a in scene[@"gateViews"]){
        if(a.count!=6 || [a[0] unsignedIntegerValue]!=gateViews.size()+1)
            throw std::runtime_error("Invalid boarding gate order");
        Pose at={num(a,1),num(a,2),num(a,3),num(a,4),num(a,5)};
        if(!valid(at))throw std::runtime_error("Invalid boarding gate location");
        gateViews.push_back(at);
        grid->mark(at,17.8,9.,"airside","2F · "+std::to_string(gateViews.size())+" 号登机口");
    }
    // Other gate directories use the sign or door centre, not an eye pose.
    // Older scenes may omit these optional sets entirely.
    auto gates=[&](NSString *key,std::string_view area,double radius){
        NSArray *entries=scene[key];
        if(![entries isKindOfClass:NSArray.class])return;
        for(id entry in entries){
            const bool bus=area=="busgate";
            if(![entry isKindOfClass:bus?NSArray.class:NSDictionary.class])continue;
            NSArray *p=bus?entry:entry[@"center"];
            if(![p isKindOfClass:NSArray.class] || p.count!=(bus?4:3))continue;
            id number=bus?p[0]:entry[@"gate"];
            if(![number isKindOfClass:NSNumber.class] && ![number isKindOfClass:NSString.class])continue;
            int i=bus?1:0;
            if(![p[i] isKindOfClass:NSNumber.class] || ![p[i+1] isKindOfClass:NSNumber.class] ||
               ![p[i+2] isKindOfClass:NSNumber.class])continue;
            Pose at={num(p,i),num(p,i+1),num(p,i+2)};
            std::string n=[[number description] UTF8String];
            if(area=="t2")grid->mark(at,radius,radius,area,"T2 · "+n+" 号登机口");
            else if(bus)grid->mark(at,radius,radius,area,"1F · 国际巴士登机口 "+n);
            else grid->mark(at,radius,radius,area,(at.z< -16?"1F · 国内巴士登机口 ":"2F · 国内登机口 ")+n);
        }
    };
    gates(@"internationalBusGates","busgate",5.5);
    gates(@"domesticGates","domestic",5.5);
    gates(@"t2Gates","t2",6.5);
    if(NSArray *views=scene[@"counterViews"]){
        if(![views isKindOfClass:NSArray.class] || views.count!=8*28)
            throw std::runtime_error("Expected 224 counter locations");
        counterViews.reserve(views.count);
        for(NSArray *v in views){
            const int i=int(counterViews.size());
            NSString *expected=[NSString stringWithFormat:@"%c%d",'A'+i/28,1+i%28];
            if(![v isKindOfClass:NSArray.class] || v.count!=4 || ![expected isEqual:v[0]] || ![v[3] isKindOfClass:NSArray.class] ||
               ![v[1] isKindOfClass:NSString.class] || ![v[2] isKindOfClass:NSArray.class] || [v[2] count]!=5)
                throw std::runtime_error("Invalid check-in directory");
            NSString *tile=v[1];
            NSArray *codes=v[3];
            const bool off=[tile isEqual:@"dep_lcd_off"];
            const bool autoBag=[tile hasPrefix:@"dep_lcd_desk_SBD_"];
            const bool desk=[tile hasPrefix:@"dep_lcd_desk_"];
            if((!off && !desk) || (off && codes.count) || (autoBag && codes.count>4) ||
               (!off && !autoBag && codes.count!=1))
                throw std::runtime_error("Invalid counter display");
            for(NSString *code in codes){
                if(![code isKindOfClass:NSString.class] || code.length!=2 ||
                   (!autoBag && (![scene[@"flights"][@"carriers"][code] isKindOfClass:NSString.class] ||
                     ![tile hasPrefix:[@"dep_lcd_desk_" stringByAppendingString:code]])))
                    throw std::runtime_error("Invalid counter carrier");
            }
            NSArray *a=v[2];
            for(id value in a)if(![value isKindOfClass:NSNumber.class] ||
                CFGetTypeID((__bridge CFTypeRef)value)==CFBooleanGetTypeID() || !std::isfinite([value doubleValue]))
                throw std::runtime_error("Invalid counter viewpoint");
            Pose at={num(a,0),num(a,1),num(a,2),num(a,3),num(a,4)};
            if(at.z!=0 || !valid(at))throw std::runtime_error("Unreachable counter "+std::string(expected.UTF8String));
            counterViews.push_back(at);
        }
    }
    if(NSDictionary* movements=scene[@"traffic"]){
        for(size_t i=0;i<kix::Traffic::count;i++){
            NSString* key=@(kix::Traffic::flights[i].data());
            NSDictionary* fields=movements[key];
            auto value=[&](NSString* field,double low,double high){
                NSNumber* n=fields[field];
                if(![n isKindOfClass:NSNumber.class] || !(n.doubleValue>=low && n.doubleValue<=high))
                    throw std::runtime_error("Invalid traffic geometry: "+std::string(key.UTF8String)+"/"+field.UTF8String);
                return n.doubleValue;
            };
            auto& jet=traffic.jets[i];
            jet={value(@"length",20,90),value(@"span",25,85),value(@"main",10,49),
                 value(@"wheelbase",8,42),value(@"track",4,16),value(@"radius",.26,1.5),
                 value(@"rearAxle",0,3),value(@"groundPitch",3,13)*rad};
            if(jet.wheelbase>=jet.main || jet.main>=jet.length)
                throw std::runtime_error("Invalid main gear pivot");
        }
        traffic.ready=true;
    }
    if(NSDictionary* stands=scene[@"fleet"]){
        // A centred doorway may be equidistant from two occupied stands.
        // Resolve ties in gate order, independent of NSDictionary hashing.
        for(NSString* gate in [stands.allKeys sortedArrayUsingComparator:^NSComparisonResult(NSString* a,NSString* b){
            return [a compare:b options:NSNumericSearch];
        }]){
            NSDictionary* info=stands[gate];
            NSArray* nose=info[@"nose"];
            if(![nose isKindOfClass:NSArray.class] || nose.count!=3 || gate.intValue<1 ||
               gate.intValue>int(gateViews.size()) || ![gate isEqual:[@(gate.intValue) stringValue]])
                throw std::runtime_error("Invalid aircraft stand");
            for(id coord in nose)if(![coord isKindOfClass:NSNumber.class]||!std::isfinite([coord doubleValue])||
                                      std::abs([coord doubleValue])>2000)
                throw std::runtime_error("Invalid parked aircraft position");
            NSDictionary *layout=layoutTable[gate.intValue-1];
            if(![layout isKindOfClass:NSDictionary.class] || ![layout[@"gate"] isKindOfClass:NSNumber.class])
                throw std::runtime_error("Invalid aircraft window geometry");
            NSArray *v=layout[@"window"];
            if([layout[@"gate"] intValue]!=gate.intValue || ![v isKindOfClass:NSArray.class] || v.count!=5)
                throw std::runtime_error("Missing aircraft window pose");
            for(NSNumber *n in v)if(![n isKindOfClass:NSNumber.class] || !std::isfinite(n.doubleValue))
                throw std::runtime_error("Invalid aircraft window coordinates");
            Pose view{num(v,0),num(v,1),num(v,2),num(v,3),num(v,4)};
            if(!valid(view))throw std::runtime_error("Unreachable aircraft view "+std::string(gate.UTF8String));
            windows.push_back({gate.intValue,view});
        }
    }
    if(spots.empty()) throw std::runtime_error("Scene contains no start locations");
    if(grid->hasLift)liftZ=grid->levels.back();
    if(scene[@"elevators"]){
        loadPassengerLifts(scene[@"elevators"]);
        // Lift exits can share the public platform of a different gate.
        // The nearest sign must not rename the destination at that door.
        for(NSArray *row in scene[@"elevators"]){
            std::string title=[row[1] UTF8String];
            for(int i:{2,3}){
                NSArray *a=row[i];
                Pose p{num(a,0),num(a,1),num(a,2)};
                grid->mark(p,1.,1.,{},std::to_string(passengerFloor(p.z))+"F · "+title);
            }
        }
    }
    warp(0);
}
void World::warp(int i){
    if(i<0 || i>=int(spots.size()))return;
    jump(spots[i].pose);
}
bool World::warpGate(int gate){
    if(gate<1 || size_t(gate)>gateViews.size())return false;
    jump(gateViews[gate-1]);
    return true;
}
bool World::warpCounter(int index){
    if(index<0 || size_t(index)>=counterViews.size())return false;
    jump(counterViews[index]);
    return true;
}
int World::nearestAircraft()const{
    if(windows.empty())return 0;
    if(inTower()||pose.y<79.||riding())return 20;
    int nearest=0;
    double best=1e6;
    for(auto& w:windows){
        double distance=std::hypot(pose.x-w.second.x,pose.y-w.second.y);
        if(distance<best){best=distance;nearest=w.first;}
    }
    return nearest;
}
bool World::atWindow(int gate){
    for(auto& w:windows)if(w.first==gate){
        jump(w.second);
        zoom=gate==24?2.:gate==18?2.23:gate==1||gate==13||gate==32?2.5:2.88;
        return true;
    }
    return false;
}
namespace {
constexpr double returnTime=.32;
// The gallery rail carries the objective above its reading shelf. Its slide
// stays behind the inclined glazing and within a single central pane.
World::Eye objective(World::Eye deck,bool landing,double t,double zoom){
    // Pull back at low power so even the wide field clears the glazing.
    double relief=.045*ease(2.-zoom);
    if(landing)return {deck.x+1.,deck.y-5.35+relief,deck.z+1.20};
    double slide=ease((t-50.)/48.)*ease((zoom-1.)/12.);
    return {deck.x-1.34-.53*slide,deck.y+5.36+.073*slide-relief,deck.z+1.18};
}
}
World::Eye World::eye() const {
    Eye normal={pose.x,pose.y,pose.z+1.65};
    if(!inTower())return normal;
    if(follow>=0)return lens.centre;
    if(clock>=lens.returnUntil)return normal;
    double f=ease((lens.returnUntil-clock)/returnTime);
    Eye p={std::lerp(normal.x,lens.centre.x,f),std::lerp(normal.y,lens.centre.y,f),
           std::lerp(normal.z,lens.centre.z,f)};
    // Keep the near rectangle inside the inclined pane during a manual
    // turn. Bound its projected width and height through 21:9 and portrait.
    constexpr double slope=.654/2.26;
    double side=lens.centre.y>tower.y?1.:-1.;
    double forward=side*cos(pose.yaw)*cos(pose.pitch)-slope*sin(pose.pitch);
    double up=-side*cos(pose.yaw)*sin(pose.pitch)-slope*cos(pose.pitch);
    double near=.056*std::max(0.,forward+(1.57*std::abs(sin(pose.yaw))+.92*std::abs(up))/zoom);
    double gap=5.345+slope*(p.z-tower.z-.84)-side*(p.y-tower.y);
    if(gap<near)p.y-=side*(near-gap);
    return p;
}
void World::releaseTarget(){
    if(follow<0)return;
    follow=-1;
    lens.returnUntil=clock+returnTime;
}
void World::aim(){
    if(follow<0)return;
    auto m=traffic.sample(follow,clock);
    if(!m.visible||!inTower()){releaseTarget();return;}
    const auto& jet=traffic.jets[follow];
    bool landing=kix::Traffic::landing(follow);
    if(lens.autoZoom>0){
        // A manual change (including a direct diagnostic setting) takes over.
        if(zoom!=lens.autoZoom)lens.autoZoom=0;
        else zoom=lens.autoZoom=11.+6.*ease((m.phase-24.)/16.);
    }
    lens.centre=objective(tower,landing,m.phase,zoom);
    auto e=eye();
    double along=jet.main-jet.length*.47;
    double h=jet.wide()?5.73:3.81;
    double shift=along*cos(m.pitch)-h*sin(m.pitch);
    double dx=m.x+shift*cos(m.heading)-e.x,dy=m.y+shift*sin(m.heading)-e.y;
    double dz=m.z+along*sin(m.pitch)+h*cos(m.pitch)-e.z;
    pose.yaw=atan2(dx,dy);
    pose.pitch=atan2(dz,hypot(dx,dy));
}
bool World::watch(int i,double t){
    if(!traffic.ready || i<0 || size_t(i)>=kix::Traffic::count || !std::isfinite(t))return false;
    const bool landing=kix::Traffic::landing(i);
    const double first=kix::Traffic::firstPhase(i);
    if(t<first||t>=first+kix::Traffic::loop)return false;
    if(!kix::Traffic::at(traffic.jets[i],landing,t).visible)return false;
    Pose window={tower.x+(landing?1.:-1.34),tower.y+(landing?-4.33:4.33),tower.z,landing?M_PI:0.,-.09};
    if(!valid(window))return false;
    jump(window);
    follow=i;
    traffic.cue(i,clock,t);
    bool wide=traffic.jets[i].wide();
    zoom=landing?(wide?26.:39.):(wide?11.:17.);
    if(!landing&&wide)lens.autoZoom=zoom;
    aim();
    return true;
}
void World::magnify(double factor){
    if(factor<=0||!std::isfinite(factor))return;
    if(canFrame()){
        framing=std::clamp(framing*factor,1.,2.4);
        return;
    }
    if(!canZoom())return;
    zoom=std::clamp(zoom*factor,1.,inTower()?48.:8.);
    if(follow>=0){lens.autoZoom=0;aim();}
}
void World::jump(Pose p){
    follow=-1;zoom=framing=1;lens={};
    if(inLift())finishLift(true);
    if(riding())trainX[track]=(track%2?1:-1)*rail.stops[departure];
    pose=safe=p;
    track=-1;
    std::fill_n(doors,4,1.);
    remaining=0;
    if(int stop=platform();stop>=0)summon(stop);
    if(liftFloor()>0)liftZ=pose.z;
}
void World::reset(){
    follow=-1;zoom=framing=1;lens={};
    if(inLift())finishLift(true);
    if(riding())interact();
    pose=safe;
    remaining=0;
}
bool World::valid(Pose at)const{
    if(!std::isfinite(at.x+at.y+at.z+at.yaw+at.pitch)||fabs(at.x)>2000||fabs(at.y)>2000)return false;
    double h=at.z;
    return grid->sample(at.x,at.y,h)&&fabs(at.z-h)<.001;
}
bool World::place(double x,double y){
    double z=pose.z;
    if(!grid->sample(x,y,z))return false;
    pose.x=x;pose.y=y;pose.z=z;
    return true;
}
void World::update(double dt, Input in){
    if(in.yaw||in.pitch||in.forward||in.right)releaseTarget();
    if(inLift()){
        if(in.yaw||in.pitch)lift.manualLook=true;
        in.forward=in.right=0;
    }else if(riding()){
        if(in.yaw||in.pitch)train.manualLook=true;
        in.forward=in.right=0;
    }
    pose.yaw=std::remainder(pose.yaw+in.yaw/zoom,2*M_PI);
    pose.pitch=std::clamp(pose.pitch+in.pitch/zoom,-1.535,1.535);
    remaining+=std::clamp(dt,0.,.08);
    while(remaining+1e-12>=step){tick(step,in);remaining-=step;}
    if(!canZoom())zoom=1;
    if(framing!=1 && !canFrame())framing=1;
    if(follow>=0)aim();
}
World::Footing World::footing()const{
    if(riding() || inLift())return {};
    if(const Ramp *a=grid->support(pose))
        return {a->slope*a->dx,a->slope*a->dy,a->speed*a->dx,a->speed*a->dy};
    return {};
}
void World::tick(double dt,Input in){
    clock+=dt;
    if(inLift()){moveLift(dt);return;}
    if(riding()){moveTrain(dt);return;}
    const double pace=in.pace>0 ? std::min(5.4f,in.pace) : (in.fast?5.4:1.4);
    double vel=pace/std::max(1.f,hypot(in.forward,in.right));
    double s=sin(pose.yaw),c=cos(pose.yaw);
    double dx=vel*(s*in.forward+c*in.right),dy=vel*(c*in.forward-s*in.right);
    const Ramp *bridge=nullptr;
    if(const Ramp *a=grid->support(pose)){
        if(a->oblique())bridge=a;
        dx+=a->dx*a->speed;dy+=a->dy*a->speed;
    }
    if(dx||dy){
        double u=pose.x+dx*dt,v=pose.y+dy*dt;
        if(!place(u,v)){
            // Along an oblique handrail even a shallow approach may block
            // both world axes. Keep the bridge-parallel part of the step.
            bool slid=false;
            if(bridge && !bridge->clearSides(u,v,R)){
                double d=bridge->across(u,v),limit=bridge->halfWidth-R;
                double excess=d-std::copysign(limit,d);
                slid=place(u-excess*bridge->dy,v+excess*bridge->dx);
            }
            if(!slid){
                if(dx)place(u,pose.y);
                if(dy)place(pose.x,v);
            }
        }
        // The arrivals gallery wraps around the buffer 26 m beyond each
        // remote stop. Park the train before it comes into view in the turn.
        const double gallery=rail.arrivalOffsets[0]?rail.trainY[0]-7.:rail.low[0];
        if(rail.halfX>0 && fabs(pose.z-rail.z)<.01 && pose.y>=gallery){
            for(int i=0;i<3;i++)
                if(fabs(fabs(pose.x)-rail.stops[i])<18.-rail.arrivalOffsets.back())summon(i);
        }
    }
}
int World::liftFloor()const{
    if(!grid->hasLift || riding() || inLift() ||
       !grid->lobby.contains(pose.x-grid->liftX,pose.y) || !valid(pose))return -1;
    // Only advertise E where the whole approach is clear. A traveller can
    // be inside the call rectangle on the far side of a diagonal support.
    for(int i=0;i<4;i++)if(std::abs(pose.z-grid->levels[i])<.001){
        const double x=grid->liftX,y=grid->lobby.center;
        for(const auto &block:grid->lobbyBlocks)if(block.grazesCorner(pose,x,y))return -1;
        int steps=std::max(1,int(std::ceil(std::hypot(x-pose.x,y-pose.y)/.04)));
        for(int j=1;j<=steps;j++){
            double s=double(j)/steps;
            if(!valid({std::lerp(pose.x,x,s),std::lerp(pose.y,y,s),pose.z}))return -1;
        }
        return i+1;
    }
    return -1;
}
bool World::callLift(int floor,bool manualLook){
    int from=liftFloor();
    if(from<0 || floor<1 || floor>4 || from==floor)return false;
    const double y=grid->lobby.center;
    if(!valid({grid->liftX,y,grid->levels[floor-1]}))return false;
    // Cubic easing peaks at 1.5 times the mean walking speed. Give the
    // camera time to turn even if called from immediately in front of the doors.
    auto seconds=[](double d){return std::max(1.45,d/1.37);};
    pose.z=grid->levels[from-1];
    lift={pose,liftZ,0,seconds(std::hypot(pose.x-grid->liftX,pose.y-y)),
          seconds(y-grid->liftY),floor,manualLook};
    return true;
}
void World::finishLift(bool cancel){
    liftZ=cancel?lift.entry.z:grid->levels[lift.floor-1];
    liftDoors=0;
    safe={grid->liftX,grid->lobby.center,liftZ,cancel?M_PI:grid->lobby.exitYaw(lift.floor),0};
    pose=lift.manualLook&&!cancel?Pose{safe.x,safe.y,safe.z,pose.yaw,pose.pitch}:safe;
    lift={};
}
void World::moveLift(double dt){
    // Entry and exit use the same fixed, centre-line path. The shaft always
    // remains solid for free walking. Both sets of doors share this timeline.
    constexpr double door=.82;
    const double walk=lift.crossing,align=lift.approach;
    auto duration=[](double dz){return std::max(3.2,1.6+std::abs(dz)*.405);};
    const Pose& entry=lift.entry;
    const double goal=grid->levels[lift.floor-1],t=lift.time+=dt;
    const double pickup=lift.parked==entry.z?align:std::max(align,duration(lift.parked-entry.z));
    const double enter=pickup+door,inside=enter+walk,depart=inside+door;
    const double arrive=depart+duration(goal-entry.z),leave=arrive+door,outside=leave+walk;
    if(t>=outside+door){finishLift(false);return;}
    auto phase=[t](double begin,double end){return ease((t-begin)/(end-begin));};
    const double aligned=phase(0,align),boarded=phase(enter,inside),alighted=phase(leave,outside);
    liftDoors=phase(pickup,enter)-phase(inside,depart)+phase(arrive,leave)-phase(outside,outside+door);
    liftZ=t<pickup?std::lerp(lift.parked,entry.z,phase(0,pickup))
                  :std::lerp(entry.z,goal,phase(depart,arrive));
    pose.x=std::lerp(entry.x,grid->liftX,aligned);
    pose.y=std::lerp(std::lerp(entry.y,grid->lobby.center,aligned),grid->liftY,boarded-alighted);
    pose.z=t<pickup?entry.z:liftZ;
    if(!lift.manualLook){
        // Keep the landing number in view, then turn to the unobstructed
        // south window. Player look input disables this for the rest of the trip.
        double yaw=M_PI+std::remainder(entry.yaw-M_PI,2*M_PI)*(1.-phase(0,std::min(align+door,2.25)));
        yaw=std::lerp(yaw,104*rad,phase(enter+walk*.62,depart));
        yaw=std::lerp(yaw,0.,phase(arrive-1.04,leave));
        pose.yaw=std::remainder(std::lerp(yaw,grid->lobby.exitYaw(lift.floor),phase(leave+walk*.55,outside+door)),2*M_PI);
        pose.pitch=std::lerp(entry.pitch,.13,aligned)*(1.-phase(enter-.08,enter+walk*.35))
                   -.115*(phase(inside,depart)-phase(arrive-1.04,leave));
    }
}
void World::moveTrain(double dt){
    // Keep the train stationary and fully open until the passenger clears
    // the door. The existing 30 km/h run and four-second ramps follow.
    constexpr double speed=30/3.6, accel=4., door=.8, exitTime=1.54;
    const double a=rail.stops[departure],b=rail.stops[destination],side=track%2?1.:-1.;
    const int branch=track/2;
    const double trainY=rail.trainY[branch],platformY=rail.platformY[branch];
    const double now=train.time+=dt,alignedAt=train.setback+train.align,inside=alignedAt+train.cross;
    const double travel=std::abs(b-a)/speed+accel,depart=inside+door;
    const double arrive=depart+travel,leave=arrive+door;
    const double t=std::clamp(now-depart,0.,travel);
    double meters=t<accel?.5*speed*t*t/accel:speed*(t-accel*.5);
    if(t>travel-accel)meters=std::abs(b-a)-.5*speed*(travel-t)*(travel-t)/accel;
    trainX[track]=side*(a+std::copysign(meters,b-a));
    doors[track]=1.-ease((now-inside)/door)+ease((now-arrive)/door);

    const Pose &entry=train.entry;
    const double y=train.align?rail.approachY[branch]:entry.y;
    const double aligned=ease((now-train.setback)/(train.align?train.align:train.cross));
    const double boarded=ease((now-alignedAt)/train.cross);
    pose.x=std::lerp(entry.x,trainX[track]+train.offset,aligned);
    const double away=train.setback?ease(now/train.setback):aligned;
    pose.y=std::lerp(std::lerp(entry.y,y,away),trainY,boarded)
          +(platformY-trainY)*ease((now-leave)/exitTime);
    if(!train.manualLook){
        double view=branch?M_PI:0.;
        if(train.offset){
            // Look forward through the end window. In the middle car aim
            // at the forward pane of door_leaf, clear of the centre seal.
            view=train.offset==side*rail.arrivalOffsets.back() ? -side*M_PI_2
                 :std::atan2(-side*.546,branch?-1.151:1.151);
        }
        pose.yaw=view+std::remainder(entry.yaw-view,2*M_PI)*(1.-ease((now-inside)/2.1));
        // Face the immigration corridor when stepping off beside the stair screen.
        if(train.offset)pose.yaw+=std::remainder(-side*M_PI_2-view,2*M_PI)*ease((now-leave)/exitTime);
        pose.pitch=entry.pitch*(1.-boarded);
    }
    if(now>=leave+exitTime)interact();
}
void World::summon(int stop){
    // Only a train assigned to this platform can wait here. A tip-bound
    // train passes the midway stop on its own, completely separate track.
    for(int route=0;route<2;route++)
        if(!stop||stop==route+1)trainX[2*route+(pose.x>0)]=std::copysign(rail.stops[stop],pose.x);
}
int World::line()const{
    if(!riding() && fabs(pose.z-rail.z)<.05 && rail.halfX>0)
        for(int i=0;i<2;i++)if(pose.y>=rail.low[i] && pose.y<=rail.high[i])return i;
    return -1;
}
World::ShuttleDoor World::shuttleDoor()const{
    int route=line();
    if(route<0)return {};
    for(int i:{0,route+1}){
        const double dx=fabs(pose.x)-rail.stops[i];
        if(fabs(dx)<rail.halfX)return {i,route,0};
        if(pose.y<rail.arrivalLow[route] || pose.y>rail.arrivalHigh[route])continue;
        for(double offset:rail.arrivalOffsets)
            if(offset && fabs(dx-offset)<rail.halfX && valid(pose))
                return {i,route,pose.x>0?offset:-offset};
    }
    return {};
}
int World::platform()const{return shuttleDoor().stop;}
int World::trainDestination()const{return riding()?destination:shuttleDoor().target();}
double World::trainOffset()const{return riding()?train.offset:shuttleDoor().offset;}
void World::loadBus(NSDictionary *data){
    auto expect=[](bool ok){
        if(!ok)throw std::runtime_error("Invalid free bus transfer");
    };
    auto number=[&](NSNumber *n){
        expect([n isKindOfClass:NSNumber.class] && std::isfinite(n.doubleValue));
        return n.doubleValue;
    };
    auto point=[&](NSArray *a,bool drop){
        expect([a isKindOfClass:NSArray.class] && a.count==(drop?5u:3u));
        Pose p{number(a[0]),number(a[1]),number(a[2])};
        if(drop){
            p.yaw=number(a[3])*rad;
            p.pitch=number(a[4])*rad;
            expect(std::abs(p.pitch)<=1.535);
        }
        expect(valid(p));
        return p;
    };
    expect([data isKindOfClass:NSDictionary.class]);
    const double radius=grid->busRadius=number(data[@"radius"]);
    expect(radius>0 && radius<=1.5);
    std::vector<Pose> points;
    for(int i=0;i<2;i++){
        NSDictionary *station=data[i?@"t2":@"aero"];
        expect([station isKindOfClass:NSDictionary.class]);
        auto& stop=grid->bus[i];
        stop.drop=point(station[@"drop"],true);
        // A valid pavement on the wrong side of the island is not a valid
        // destination. Keep the arrival camera in sync with the map pin.
        expect(std::any_of(spots.begin(),spots.end(),[&](const Spot& s){
            const Pose& p=s.pose;
            return s.key==(i?"t2Shuttle":"aeroReturn") && p.x==stop.drop.x && p.y==stop.drop.y &&
                   p.z==stop.drop.z && p.yaw==stop.drop.yaw && p.pitch==stop.drop.pitch;
        }));
        points.push_back(stop.drop);
        NSArray *board=station[@"board"];
        expect([board isKindOfClass:NSArray.class] && board.count==(i?3u:2u));
        for(NSArray *a in board){
            auto p=point(a,false);
            expect(std::abs(p.z-stop.drop.z)<.001);
            stop.board.push_back(p);
            points.push_back(p);
        }
    }
    // A set-down must never double as a pick-up, even with E held down.
    for(size_t i=0;i<points.size();i++)for(size_t j=0;j<i;j++)
        expect(std::hypot(points[i].x-points[j].x,points[i].y-points[j].y)>2*radius);
}
// A 4 cm walk sample catches barriers. Test the swept disc against corners
// as well, since a post can just graze the disc between two samples.
bool World::clearApproach(Pose from,Pose to)const{
    if(std::abs(from.z-to.z)>=.001 || !valid(from))return false;
    double dx=to.x-from.x,dy=to.y-from.y;
    int steps=std::max(1,int(std::ceil(std::hypot(dx,dy)/.04)));
    const Cell *previous=nullptr;
    for(int j=1;j<=steps;j++){
        const double t=double(j)/steps,x=from.x+t*dx,y=from.y+t*dy;
        if(!valid({x,y,from.z}))return false;
        const Cell& cell=grid->cell(x,y);
        if(&cell==previous)continue;
        previous=&cell;
        for(const auto& block:cell.solids)
            if(block.grazesCorner(from,to.x,to.y))return false;
    }
    return true;
}
int World::busDestination()const{
    const double radius=grid->busRadius;
    if(!radius || riding() || inLift())return 0;
    for(int i=0;i<2;i++)for(const auto& at:grid->bus[i].board){
        double dx=at.x-pose.x,dy=at.y-pose.y;
        if(dx*dx+dy*dy<=radius*radius+1e-9 && clearApproach(pose,at))return 2-i;
    }
    return 0;
}
void World::loadPassengerLifts(NSArray *lifts){
    // [id, title, [x,y,z,yaw,pitch], [x,y,z,yaw,pitch]]. Feet in metres
    // about 1 m in front of the closed doors. Both poses face OUT, degrees.
    if(![lifts isKindOfClass:NSArray.class])throw std::runtime_error("Invalid passenger lifts");
    std::unordered_set<std::string> keys;
    for(NSArray *pair in lifts){
        if(![pair isKindOfClass:NSArray.class] || pair.count!=4 ||
           ![pair[0] isKindOfClass:NSString.class] || ![pair[0] length] ||
           ![pair[1] isKindOfClass:NSString.class] || ![pair[1] length])
            throw std::runtime_error("Invalid passenger lift entry");
        std::string name=[pair[0] UTF8String],title=[pair[1] UTF8String];
        auto expect=[&](bool ok){
            if(!ok)throw std::runtime_error("Invalid passenger lift: "+name);
        };
        expect(keys.insert(name).second);
        Pose ends[2];
        for(int i=0;i<2;i++){
            NSArray *a=pair[2+i];
            checkLiftData(a,5);
            ends[i]={num(a,0),num(a,1),num(a,2),num(a,3)*rad,num(a,4)*rad};
            expect(passengerFloor(ends[i].z) && std::abs(ends[i].pitch)<=1.535);
        }
        expect(passengerFloor(ends[0].z)!=passengerFloor(ends[1].z));
        for(int i=0;i<2;i++){
            Pose at=ends[i],exit=ends[1-i];
            const double nx=std::sin(at.yaw),ny=std::cos(at.yaw);
            expect(clearApproach(at,{at.x+.4*nx,at.y+.4*ny,at.z}));
            // Neither landing may be an automatic second transfer. The
            // original lift, Wing Shuttle and bus retain their own actions.
            pose=at;
            expect(liftFloor()<0 && platform()<0 && !busDestination());
            for(const auto& other:grid->passengerLandings)
                if(std::abs(other.at.z-at.z)<.001)
                    expect(std::hypot(other.at.x-at.x,other.at.y-at.y)>passengerRadius);
            grid->passengerLandings.push_back({at,exit,nx,ny,
                "乘电梯到 "+std::to_string(passengerFloor(exit.z))+"F · "+title});
        }
    }
}
const World::PassengerLanding* World::passengerLanding()const{
    if(inLift() || riding())return nullptr;
    const PassengerLanding *choice=nullptr;
    for(const auto& door:grid->passengerLandings){
        const double dx=pose.x-door.at.x,dy=pose.y-door.at.y;
        if(std::abs(pose.z-door.at.z)>=.001 || dx*dx+dy*dy>passengerRadius*passengerRadius+1e-9)continue;
        // Aim at the door itself, including when passing the call panel
        // from the side. Facing the lobby on arrival makes held E harmless.
        const double u=dx+door.nx,v=dy+door.ny;
        const double sx=std::sin(pose.yaw),sy=std::cos(pose.yaw);
        if(sx*door.nx+sy*door.ny>-.5 || u*door.nx+v*door.ny<=0 ||
           -(sx*u+sy*v)*std::cos(pose.pitch)<.70710678*std::hypot(u,v))continue;
        if(!clearApproach(pose,door.at))continue;
        if(choice || platform()>=0 || liftFloor()>0 || busDestination())return nullptr;
        choice=&door;
    }
    return choice;
}
std::string World::action()const{
    if(inLift()){
        const char* prompt=(pose.z==lift.entry.z && pose.z!=liftZ)?"等候电梯 · 直达 ":"直接到 ";
        return prompt+std::to_string(lift.floor)+"F";
    }
    if(liftFloor()>0)return "电梯 · 选择楼层";
    if(riding())return "直接到站";
    const auto door=shuttleDoor();
    if(door.target()<0){
        switch(busDestination()){
            case 1: return "免费巴士 → Aeroplaza · 跳过车程";
            case 2: return "免费巴士 → T2 · 跳过车程";
        }
        if(auto landing=passengerLanding())return landing->prompt;
        return {};
    }
    if(door.offset)return "乘车去主楼 · 入境审查";
    return door.stop?"乘车返回主楼":door.branch?"直达翼端站":"乘车去中间站";
}
void World::interact(){
    if(inLift()){finishLift(false);return;}
    if(riding()){
        const int side=track%2?1:-1;
        trainX[track]=side*rail.stops[destination];
        pose.x=trainX[track]+train.offset;
        pose.y=rail.platformY[track/2];
        if(!train.manualLook){pose.yaw=train.offset?-side*M_PI_2:track>=2?M_PI:0.;pose.pitch=0;}
        doors[track]=1;
        safe=pose;
        track=-1;
    }else if(auto door=shuttleDoor();door.target()>=0){
        departure=door.stop;
        const int branch=door.branch;
        destination=door.target();
        track=2*branch+(pose.x>0);
        const double trainY=rail.trainY[branch];
        trainX[track]=std::copysign(rail.stops[departure],pose.x);
        // Keep the wide E zone when running past a stop. Outside the clear
        // doorway, first walk parallel to the glass on the platform side.
        // A centred approach can proceed straight into the open car.
        const double dx=pose.x-(trainX[track]+door.offset);
        const bool align=std::abs(dx)>.80;
        const double y=align?rail.approachY[branch]:pose.y;
        constexpr double pace=2.7; // eased peak 4.05 m/s, below a sprint
        // Against the arrival screen, a diagonal shortcut can graze the
        // projecting jamb. Step clear of its corner before moving along X.
        const bool nearScreen=door.offset && std::abs(pose.y-trainY)<std::abs(y-trainY);
        const double setback=nearScreen?std::abs(pose.y-y)/pace:0.;
        train={pose,0.,setback,align?std::hypot(dx,setback?0.:pose.y-y)/pace:0.,
               std::hypot(align?0.:dx,y-trainY)/pace,door.offset};
    }else if(int stop=busDestination()){
        jump(grid->bus[stop-1].drop);
    }else if(auto landing=passengerLanding()){
        jump(landing->exit);
    }
}
bool World::nearApron()const{
    if(riding()||inLift())return false;
    if(pose.y>-75. && pose.y<30.)return false;
    auto area=grid->district(pose);
    if(area=="t2")return pose.x<501 || pose.x>833;
    if(area=="domestic")return pose.z < -10 && pose.x>266 && pose.y>41.;
    if(area=="lounge"||area=="card")return pose.y>86;
    if(area=="jetways"||area=="wingin")return true;
    return pose.z< -10. && (pose.y>98. || (std::abs(pose.x)>404. && pose.y>86.));
}
std::string World::location()const{
    if(inLift())return "玻璃电梯 → "+std::to_string(lift.floor)+"F";
    if(riding())return track%2?"Wing Shuttle · 南翼":"Wing Shuttle · 北翼";
    if(pose.z>40)return "塔台观景";
    const auto area=grid->district(pose);
    if(const auto *name=grid->nearby(pose,area))return *name;
    const double x=pose.x,y=pose.y,z=pose.z,ax=std::abs(x);
    const bool first=z<=-18.599, second=std::abs(z+11.7)<.001, third=std::abs(z+4.8)<.001;
    if(area=="aeroplaza"){
        if(y>-205.6)return "2F · Aeroplaza 连廊";
        if(!first && !second)return "Aeroplaza · 层间通道";
        if(first && x>78.)return y< -232.?"1F · Aeroplaza 下车区":"1F · T2 接驳站";
        return first?"1F · Aeroplaza":"2F · Aeroplaza";
    }
    if(area=="t2"){
        // The apron path wraps both buildings. The west return feeds
        // passport control, bypassing the international departure shops.
        if(!first)return std::abs(z+13.6)<.001?"T2 · 入境检查":"T2 · 入境通道";
        if(x>=448 && x<=516 && y>=-997 && y<=-969.5)return "T2 · 入境通道";
        if(x<462 || x>=851 || y<=-1063 || (x>=774 && y<=-1049) ||
           (x>=840 && y>=-949 && y<=-943))return "T2 · 步行登机廊";
        if(x>=750){
            if(y<=-995){
                if(x>=797 && y<=-1006.1)return "T2 · 国内行李提取";
                return "T2 · 国内到达";
            }
            if(x>=790)return y>=-921 && y<=-900 && x<=816?"T2 · 国内安检":"T2 · 国内候机";
            return y< -973?"T2 · 国内航站楼":"T2 · 国内值机";
        }
        if(x>=588){
            if(x<=735 && y<=-1022)return "T2 · 国际值机";
            if(x<601 && y>=-949 && y<=-925)return "T2 · 国际到达口前回程";
            if(y<=-1015 && x>=683 && x<=719)return "T2 · 国际值机楼前回程";
            if(x>=743 && y>=-979 && y<=-957)return "T2 · 国内楼前下车区";
            return "T2 · 公共通道";
        }
        if(y>=-974)return x>=564?"T2 · 国际到达":"T2 · 国际行李提取";
        if(x>=574 && y>=-1038.5)return "T2 · 国际公共通道";
        if(x>=527 && y>=-1022)return "T2 · 出境检查";
        if(x>=482 && x<527 && y>=-1037)return "T2 · 出境免税区";
        return "T2 · 国际候机";
    }
    if(area=="busgate"){
        if(first)return "1F · 国际巴士候机厅";
        if(second)return "2F · 国际巴士候机厅入口";
        return "1F ↔ 2F · 国际巴士登机口";
    }
    if(area=="domestic"){
        if(first)return x>200?"1F · 国内线巴士登机口":"1F · 国内线行李提取";
        if(!second)return "国内线 · 层间通道";
        if(x>=374.4)return "2F · 国内线候机厅";
        if(x>=316.8 && y<73.8)return "2F · 国内线商业区";
        if(x>=216 && y>=68.9)return "2F · 国内线巴士候机厅入口";
        if(x>=162)return "2F · 国内线指廊";
        if(x>=144.36 && y>=51.25)return "2F · 国内线到达";
        if(y>=38)return "2F · 国内线出发";
        return y>=18 || x>=115.2?"2F · 国内线安检":"2F · 国内线值机";
    }
    if(area=="reclaim"){
        if(y>54.8)return "1F · 国际到达电梯厅";
        if(y>=24.)return "1F · 国际行李提取";
        return y<5.1?"1F · 国际到达出口":"1F · 海关检查";
    }
    if(area=="ingress"){
        // Transfer passengers stay on the narrow inner corridor, clear of
        // the passport desks and the lift from 3F to international reclaim.
        const bool transfer=(x>=-50.4 && x<=-40.8 && y<=94.5) ||
            (x>=-75.6 && x< -50.4 && y<=65.8 && (x<=-70.2 || y>=63.7));
        if(first)return "1F · 国际行李提取";
        // The long 3F to 1F descent crosses the height of 2F without
        // stopping. Only the transfer and gate approaches land at 2F.
        if(second && transfer)return "2F · 国际转机通道";
        if(second && y>99.7)return "2F · 国际到达";
        if(!third)return transfer?"国际转机 · 层间通道":"国际到达 · 层间通道";
        if(transfer)return x>=-50.4?"3F · 国际转机检查":"3F · 国际转机通道";
        if(y>=94.5)return "3F · 本馆到达连廊";
        if(y<65.8){
            if(x< -82.8 || x>=46.8)return "3F · 到达免税店";
            return "3F · 行李提取下行口";
        }
        if(ax>108.)return "3F · 国际到达连廊";
        return y>74?"3F · 入境审查":"3F · 国际到达";
    }
    if(area=="jetways")return "国际到达 · 登机桥";
    if(third && (area=="wingin" || area=="airside") && y>=86.5 &&
       (area=="wingin" || trainOffset()!=0))
        return x<0?"3F · 北翼到达列车站":"3F · 南翼到达列车站";
    if(area=="wingin"){
        if(!third && !second)return "国际到达 · 层间通道";
        return x<0?"北翼 · 国际到达":"南翼 · 国际到达";
    }
    if(area=="lounge"){
        if(x>214.){
            if(second)return "2F · 国内贵宾厅入口";
            return third?"3F · 国内线贵宾厅 KANSAI":"国内贵宾厅 · 层间通道";
        }
        return x>=8 && y>=75.5?"3F · KIX Lounge Premium":"3F · KIX Lounge Kansai";
    }
    if(area=="amenities"){
        if(second)return "2F · 公共扶梯厅";
        if(z< -5.001)return "2F ↔ 3F · 公共扶梯";
        if(z<=-4.999)return x>=-43.2 && x<=-21.6?"3F · 公共扶梯厅":"3F · 公共服务区";
        if(z<-.001)return "3F ↔ 4F · 公共扶梯";
        return x>120?"4F · CIQ 宣传室":"4F · 公共扶梯厅";
    }
    if(area=="food"){
        if(x<0)return y>16.6 && x< -125.5?"2F · 关西机场诊所":"2F · 北侧公共服务区";
        return "2F · 美食街";
    }
    if(area=="curb"){
        if(z>=-.001){
            if(y<=-57.06)return "4F · 送客车道安全岛";
            if(y< -36.96)return "4F · 送客车道过街通道";
            return y<=-33.2?"4F · 空港巴士下客区":"4F · 国际出发入口";
        }
        if(second)return "2F · 站前连廊";
        if(z> -18.31)return "站前连廊 · 巴士站楼梯";
        if(y<=-66.53)return "1F · 一般车接送区";
        if(y<=-51.05 && y>=-55.36)return "1F · 出租车乘车点";
        if(y< -43.53)return "1F · 过街通道";
        return y<=-35.55?"1F · 机场巴士站":"1F · 到达大厅外";
    }
    if(area=="card"){
        if(second)return x<0?"2F · 北侧信用卡贵宾厅入口":"2F · 南侧会员贵宾厅入口";
        if(!third)return "贵宾厅 · 层间通道";
        return x<0?"3F · NORTH LOUNGE":"3F · SOUTH LOUNGE";
    }
    if(area=="retail"){
        if(third)return "3F · 国际贵宾厅入口";
        if(!second)return "国际贵宾厅 · 层间通道";
        if(y>=54 && y<=64.31 && ax<=3.)return "2F · 国际贵宾厅入口";
        return y<54?"2F · 免税店":"2F · 国际商业区";
    }
    if(area=="airside" && !third && !second)return "翼楼列车站 · 层间通道";
    if(y>=80){
        if(third)return x<0?"3F · 北翼列车站":"3F · 南翼列车站";
        if(ax>144)return x<0?"2F · 北翼候机厅":"2F · 南翼候机厅";
        return y>98?"2F · 登机口":"2F · 国际商业区";
    }
    if(area=="terminal"){
        if(y>=3.65 && x>=-43.2 && x<=-21.6)return "2F · 公共扶梯厅";
        if(z> -11.699 && z<-.001)return "2F ↔ 4F · 中庭扶梯";
        if(z>=-.001)return y<=-17.1?"4F · 国际出发入口":"4F · 中庭连桥";
        if(y<-.8)return y<=-20.01?"2F · 连廊入口":"2F · 中庭连桥";
    }
    if(y< -83.7)return "关西机场站";
    if(y< -37.){
        if(z<=-18.319)return "1F · 一般车接送区";
        if(z< -11.701)return "站前连廊 · 接送区楼梯";
        return "2F · 站前连廊";
    }
    if(y< -27.)return "2F · 连廊入口";
    if(first)return x>=108?"1F · 国内线到达大厅":"1F · 国际到达大厅";
    if(z< -11.701)return "1F ↔ 2F · 到达扶梯";
    if(grid->hasLift && grid->lobby.contains(x-grid->liftX,y)){
        if(std::abs(z-grid->levels[2])<.01)return "3F · 中庭回廊";
        if(std::abs(z-grid->levels[3])<.01)return "4F · 国际出发大厅";
    }
    if(y>=-.8 && y<=4 && std::abs(z+5)<.01)return "3F · 中庭回廊";
    if(y>=-.8 && y<=4 && second && ax>24)return "2F · 主楼走廊";
    if(y<0 || (second&&y<6))return "Canyon · 中庭";
    if(second)return y<53?"2F · 免税店":"2F · 国际商业区";
    if(z<-.001)return third?"3F · 出境审查":"出境通道";
    if(y>42.5 && (ax<9||y>=48.6))return "4F · 国际出发口";
    return "4F · 国际出发大厅";
}
