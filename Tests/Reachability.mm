// Offline test, from the project root:
// xcrun clang++ -std=c++20 -O3 -fobjc-arc -I Source Tests/Reachability.mm Source/World/World.mm -framework Foundation -o build/walkcheck
// build/walkcheck KIX.app/Contents/Resources/KIX.json --routes Tests/Routes --ui [--require key] [--fine] [*.paths.json ...]
// Paths are named polylines of [x,y,z] foot positions in metres. A fourth
// element names a destination that must still exist here. All spots are
// discovered. Repeat --require to also catch removal of other destinations.
// --ui requires a successful named walk for each spot, gate, desk and window.
// Unmarked fragments under 0.01 m² are reported but do not fail the run.
#import "World/World.hpp"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <map>
#include <set>
#include <stdexcept>

namespace {
using namespace std;
constexpr double tick=1./120;
string location(Pose p){
    char text[128];
    snprintf(text,sizeof text,"(%.4f, %.4f, %.4f)",p.x,p.y,p.z);
    return text;
}
void check(bool ok,string message){if(!ok)throw runtime_error(message);}
NSDictionary *readFile(const char *name){
    NSData *data=[NSData dataWithContentsOfFile:@(name)];
    NSError *error=nil;
    id value=data?[NSJSONSerialization JSONObjectWithData:data options:0 error:&error]:nil;
    check([value isKindOfClass:NSDictionary.class] && [value count],
          string(name)+": "+(error?error.localizedDescription.UTF8String:"expected nonempty JSON object"));
    return value;
}
double num(NSArray *a,int i){
    if(![a isKindOfClass:NSArray.class] || i>=int(a.count) ||
       ![a[i] isKindOfClass:NSNumber.class] || CFGetTypeID((__bridge CFTypeRef)a[i])==CFBooleanGetTypeID() ||
       !isfinite([a[i] doubleValue]))
        throw runtime_error("Missing or invalid coordinate");
    return [a[i] doubleValue];
}
Pose point(NSArray* a,int i=0){return {num(a,i),num(a,i+1),num(a,i+2)};}
bool same(Pose a,Pose b){return hypot(a.x-b.x,a.y-b.y)<1e-5 && abs(a.z-b.z)<.001;}

// One analog input per physics step. Counteract the local walkway velocity
// through the controls. Only the start of each walk uses direct placement.
struct Driver {
    World player;
    long steps=0;
    explicit Driver(const World &w):player(w){}
    bool advance(double x,double y){
        auto ground=player.footing();
        // A float input rounded outwards can overshoot the exact 25 cm
        // clearance boundary by a nanometre. Approach it from the inside.
        double dx=((x-player.pose.x)*(1.-1e-6)/tick-ground.beltX)/5.4;
        double dy=((y-player.pose.y)*(1.-1e-6)/tick-ground.beltY)/5.4;
        if(hypot(dx,dy)>1.)return false;
        player.update(tick,{.forward=float(dy),.right=float(dx),.fast=true});
        return hypot(player.pose.x-x,player.pose.y-y)<1e-5;
    }
    bool one(Pose a,Pose b){
        player.pose={a.x,a.y,a.z};
        return advance(b.x,b.y) && same(player.pose,b);
    }
    bool adjacent(Pose a,Pose b){
        return abs(a.z-b.z)<.046 && one(a,b) && one(b,a);
    }
    void replay(const string &name,vector<Pose> path){
        check(path.size()>1,name+": need two or more points");
        check(any_of(path.begin()+1,path.end(),[&](Pose p){return !same(path.front(),p);}),
              name+": stationary route");
        for(size_t i=0;i<path.size();i++)
            check(player.valid(path[i]),name+": invalid waypoint ["+to_string(i)+"] "+location(path[i]));
        for(int turn=0;turn<2;turn++){
            const string label=name+(turn?" reverse":" forward");
            auto origin=path.front();
            player.pose={origin.x,origin.y,origin.z};
            for(size_t i=1;i<path.size();i++){
                Pose a=path[i-1],b=path[i];
                int n=max(1,int(ceil(hypot(b.x-a.x,b.y-a.y)*36)));
                for(int j=1;j<=n;j++){
                    const double t=double(j)/n;
                    ++steps;
                    if(!advance(lerp(a.x,b.x,t),lerp(a.y,b.y,t)) || !player.valid(player.pose) ||
                       (j==n && !same(player.pose,b))){
                        const size_t start=turn?path.size()-i:i-1;
                        throw runtime_error(label+" ["+to_string(start)+"] "+location(a)+" -> ["+
                            to_string(turn?start-1:start+1)+"] "+location(b)+" blocked at "+location(player.pose));
                    }
                }
            }
            reverse(path.begin(),path.end());
        }
    }
};

struct Plane {
    double l,b,r,t,z,sx=0,sy=0;
    double x0=0,y0=0,x1=0,y1=0,half=0;
    double h(double x,double y) const{return z+(x-l)*sx+(y-b)*sy;}
    pair<double,double> interval(double y) const{
        if(!half)return {l,r};
        // At a fixed y, intersect the two local end planes (dot product)
        // with the side rails (cross product). Never fill the bounding box.
        double u=x1-x0,v=y1-y0;
        double a=x0-(y-y0)*v/u,c=x1-(y-y1)*v/u;
        double mid=x0+(y-y0)*u/v,span=half*hypot(u,v)/abs(v);
        return {max({l,min(a,c),mid-span}),min({r,max(a,c),mid+span})};
    }
};
struct Run {
    int l,r,id;
    double z,slope;
    double h(int col)const{return z+(col-l)*slope;}
};

// One node per contiguous row interval, not per cell. The 1/30 m pitch is
// smaller than a single sprint tick even against the current moving walks.
// Keep floors separate at equal x,y. Across rows and seams require a real
// two-way physics step, including at both toes of every inclined surface.
struct Survey {
    World w;
    Driver driver;
    int scale,first=0;
    vector<vector<Run>> rows;
    vector<int> parent;
    long samples=0;
    int failures=0,paths=0;
    struct Pin {int id; Pose p;};
    map<string,Pin> pins;
    map<string,int> spots;
    map<string,vector<string>> menu;
    set<string> walked;
    map<int,string> arrivalPlatforms;
    int root(int i){
        while(parent[i]!=i){parent[i]=parent[parent[i]];i=parent[i];}
        return i;
    }
    void join(int a,int b){
        a=root(a); b=root(b);
        parent[max(a,b)]=min(a,b);
    }
    double coord(int i)const{return (i+.5)/scale;}
    int start(double x)const{return int(ceil(x*scale-.5));}
    Pose at(const Run &r,int col,int row)const{return {coord(col),coord(row),r.h(col)};}

    void scan(NSDictionary* scene){
        vector<Plane> planes;
        for(NSArray *a in scene[@"walk"])
            planes.push_back({num(a,0),num(a,1),num(a,2),num(a,3),num(a,4)});
        for(NSArray *a in scene[@"ramp"]){
            Pose p=point(a),q=point(a,3);
            double u=q.x-p.x,v=q.y-p.y,len=hypot(u,v),half=num(a,6)*.5;
            check(abs(q.z-p.z)<=.600001*len &&
                  abs(num(a,7))+1./(scale*tick)<5.4,"Ramp exceeds sampling limits at "+location(p));
            if(u && v){
                double rx=half*abs(v)/len,ry=half*abs(u)/len;
                double l=min(p.x,q.x)-rx,b=min(p.y,q.y)-ry;
                double sx=(q.z-p.z)*u/(len*len),sy=(q.z-p.z)*v/(len*len);
                planes.push_back({l,b,max(p.x,q.x)+rx,max(p.y,q.y)+ry,
                                  p.z+(l-p.x)*sx+(b-p.y)*sy,sx,sy,p.x,p.y,q.x,q.y,half});
                continue;
            }
            double ex=v?half:0,ey=u?half:0;
            if(q.x<p.x||q.y<p.y)swap(p,q);
            planes.push_back({p.x-ex,p.y-ey,q.x+ex,q.y+ey,p.z,
                              ex?0:(q.z-p.z)/(q.x-p.x),ey?0:(q.z-p.z)/(q.y-p.y)});
        }
        check(!planes.empty(),"No walk surfaces");
        double low=2000,high=-2000;
        for(auto &p:planes){
            check(p.l<p.r && p.b<p.t && p.l>=-2000 && p.r<=2000 && p.b>=-2000 && p.t<=2000,
                  "Bad floor extent at "+location({p.l,p.b,p.z}));
            low=min(low,p.b); high=max(high,p.t);
        }
        first=start(low);
        rows.resize(start(high)-first);
        vector<long> valid(planes.size());
        vector<Run> raw;
        for(int row=first;row<first+int(rows.size());row++){
            const double y=coord(row);
            raw.clear();
            for(size_t n=0;n<planes.size();n++){
                const auto &p=planes[n];
                if(y<p.b || y>=p.t)continue;
                auto [left,right]=p.interval(y);
                if(left>=right)continue;
                const int l=start(left),end=start(right);
                samples+=end-l;
                bool inside=false;
                for(int x=l;x<end;x++){
                    double z=p.h(coord(x),y);
                    bool ok=w.valid({coord(x),y,z});
                    if(ok){
                        if(!inside)raw.push_back({x,x,-1,z,p.sx/scale});
                        raw.back().r=x;
                        valid[n]++;
                    }
                    inside=ok;
                }
            }
            auto &now=rows[row-first];
            sort(raw.begin(),raw.end(),[](auto &a,auto &b){return a.l<b.l;});
            // Overlapping walk rectangles and level conveyors share cells.
            for(auto &r:raw){
                auto it=find_if(now.begin(),now.end(),[&](const Run &q){
                    return r.l<=q.r && abs(r.slope-q.slope)<1e-10 && abs(r.z-q.h(r.l))<1e-7;
                });
                if(it!=now.end()){it->r=max(it->r,r.r);continue;}
                r.id=int(parent.size());parent.push_back(r.id);now.push_back(r);
            }
            for(const auto &a:now){
                for(const auto &b:now)if(b.r+1==a.l && driver.adjacent(at(b,b.r,row),at(a,a.l,row)))
                    join(a.id,b.id);
                if(row==first)continue;
                for(const auto &b:rows[row-first-1]){
                    if(b.l>a.r)break;
                    int l=max(a.l,b.l),r=min(a.r,b.r);
                    if(r<l || root(a.id)==root(b.id))continue;
                    // If the gradients differ, test the closest height match.
                    int x=(l+r)/2;
                    if(abs(a.slope-b.slope)>1e-9)
                        x=l+int(round(clamp((b.h(l)-a.h(l))/(a.slope-b.slope),0.,double(r-l))));
                    if(driver.adjacent(at(a,x,row),at(b,x,row-1)))join(a.id,b.id);
                }
            }
        }
        // Omit the thin outline strips of circular landings from this
        // advisory. Closed equipment rooms can have fully blocked slabs.
        for(size_t n=0;n<planes.size();n++)if(!valid[n]){
            auto &p=planes[n];
            if(min(p.r-p.l,p.t-p.b)>.5)
                printf("Fully blocked surface %zu at %s\n",n,location({p.l,p.b,p.z}).c_str());
        }
    }

    int pin(const string &key,Pose p){
        check(w.valid(p),key+": invalid foot position "+location(p));
        int x=int(floor(p.x*scale)),y=int(floor(p.y*scale));
        // A real foot position can link two runs near a rounded corner.
        // Require a physics step both ways for each such link, even if
        // the route already reaches the first sample.
        int id=-1;
        for(int row=max(first,y-1);row<=min(first+int(rows.size())-1,y+1);row++){
            for(const Run &r:rows[row-first]){
                int col=clamp(x,r.l,r.r);
                if(abs(col-x)<=1 && driver.adjacent(p,at(r,col,row))){
                    if(id<0)id=r.id;
                    else join(id,r.id);
                }
            }
        }
        check(id>=0,key+": cannot step onto sampled floor at "+location(p));
        check(pins.emplace(key,Pin{id,p}).second,"Duplicate check point "+key);
        return id;
    }
    // These express pairs must already share a continuous walking network.
    // Check both doors and their outward views without adding a graph edge.
    void passengerLifts(NSArray *pairs){
        for(NSArray *a in pairs){
            check([a isKindOfClass:NSArray.class] && a.count==4 && [a[0] isKindOfClass:NSString.class],
                  "Bad passenger lift description");
            string key=string([a[0] UTF8String])+"/lift/";
            Pose end[2];
            int floor[2];
            for(int i:{0,1}){
                NSArray *slot=a[i+2];
                Pose p=point(slot);
                p.yaw=num(slot,3)*M_PI/180;
                p.pitch=num(slot,4)*M_PI/180;
                end[i]=p;
                string label=key+to_string(i);
                floor[i]=pin(label,p);
                route(label,{p,{p.x+.4*sin(p.yaw),p.y+.4*cos(p.yaw),p.z}});
            }
            check(root(floor[0])==root(floor[1]),key+" no walking connection between "+
                  location(end[0])+" and "+location(end[1]));
            for(int i:{0,1}){
                World car=w;
                string label=key+to_string(i)+" at "+location(end[i]);
                car.pose=end[i];
                check(!car.atPassengerLift(),label+": active facing away");
                car.update(tick,{.yaw=float(M_PI)});
                check(car.atPassengerLift() && !car.action().empty(),label+": cannot enter facing door");
                car.interact();
                Pose q=end[1-i];
                check(same(car.pose,q) && abs(remainder(car.pose.yaw-q.yaw,2*M_PI))<1e-6 &&
                      abs(car.pose.pitch-q.pitch)<1e-6 && !car.atPassengerLift(),
                      label+": wrong exit or facing at "+location(car.pose)+", expected "+location(q));
                car.interact();
                check(same(car.pose,q) && !car.riding() && !car.inLift(),label+": bounced back from exit");
            }
        }
        if(pairs.count)printf("Passenger lifts: %zu directed trips verified.\n",2*size_t(pairs.count));
    }
    void transport(NSDictionary *scene){
        passengerLifts(scene[@"elevators"]);
        if(NSArray *a=scene[@"lift"]){
            double y=scene[@"liftLobby"]?num(scene[@"liftLobby"],0):1.4;
            int floors[4];
            for(int i=0;i<4;i++)floors[i]=pin("lift"+to_string(i+1),{num(a,0),y,num(a,i+2)});
            for(int i=0;i<4;i++)for(int j=0;j<4;j++)if(i!=j){
                World car=w;
                car.pose={num(a,0),y,num(a,i+2)};
                check(car.liftFloor()==i+1 && car.callLift(j+1),"Cannot call lift at "+location(car.pose));
                for(int k=0;k<6000 && car.inLift();k++)car.update(tick,{});
                check(car.liftFloor()==j+1 && same(car.pose,{num(a,0),y,num(a,j+2)}),
                      "Lift failed to reach "+to_string(j+1)+"F");
            }
            for(int i=1;i<4;i++)join(floors[0],floors[i]);
            printf("Lift: 12 directed trips verified.\n");
        }
        if(!scene[@"shuttle"])return;
        auto &rail=w.rail;
        int trips=0,arrivals=0;
        NSArray *offsets=scene[@"shuttle"][@"arrivalOffsets"];
        for(int door=0;door<=int(offsets.count);door++){
            const double offset=door?num(offsets,door-1):0;
            for(int side:{-1,1})for(int line:{0,1}){
                auto stop=[&](int i){
                    return Pose{side*(rail.stops[i]+offset),rail.platformY[line],rail.z};
                };
                string label=string(door?"inbound":"outbound")+to_string(door)
                             +(side<0?"-north-":"-south-")+to_string(line+1);
                int main=pin(label+"-main",stop(0)),wing=pin(label+"-wing",stop(line+1));
                for(int i:{line+1,0}){
                    World car=w;
                    car.pose=stop(i);
                    check(car.platform()==i && car.line()==line,label+": bad platform at "+location(car.pose));
                    car.interact();
                    if(i==0 && door){
                        check(!car.riding(),label+": boarded an exit-only arrivals car");
                        continue;
                    }
                    check(car.riding(),label+": cannot board at "+location(car.pose));
                    for(int k=0;k<24000 && car.riding();k++)car.update(tick,{});
                    check(!car.riding() && car.valid(car.pose) && same(car.pose,stop(i?0:line+1)),
                          label+": wrong stop at "+location(car.pose));
                    if(door)++arrivals;else ++trips;
                }
                // Do not union train stops. Departure platforms need a walking
                // route, arrivals only get a directed edge towards the hall.
                if(door){
                    string key=string("wingin_")+(side<0?"n_":"s_")+(line?"tip":"mid");
                    if(spots.contains(key))check(root(spots.at(key))==root(wing),key+": cut off from "+label);
                    if(root(main)==root(spots.at("station")))arrivalPlatforms.emplace(wing,key);
                }
            }
        }
        printf("Shuttle: %d departure trips, %d exit-only arrivals trips verified.\n",trips,arrivals);
    }

    bool route(string name,vector<Pose> points){
        try{
            driver.replay(name,points);
            // A gap exactly one player wide may fit between two sample
            // columns. Accept the edge only after walking it in both
            // directions and stepping onto a sampled floor at every turn.
            vector<int> nodes;
            for(size_t i=0;i<points.size();i++)
                nodes.push_back(pin("path/"+name+"/"+to_string(i),points[i]));
            for(int id:nodes)join(nodes.front(),id);
            ++paths;
            return true;
        }catch(const exception &e){fprintf(stderr,"%s\n",e.what());++failures;}
        return false;
    }
    void polyline(const string &key,NSArray *path){
        check([path isKindOfClass:NSArray.class],key+": expected a list of points");
        vector<Pose> points;
        vector<string> names;
        for(NSArray *a in path){
            try{
                check([a isKindOfClass:NSArray.class] && (a.count==3 || a.count==4),
                      "expected [x,y,z] or [x,y,z,spot]");
                Pose p=point(a);
                if(a.count==4){
                    check([a[3] isKindOfClass:NSString.class],"expected spot name");
                    string spot=[a[3] UTF8String];
                    check(!spot.starts_with("path/") && pins.contains(spot),"missing spot "+spot+" at "+location(p));
                    Pose here=pins.at(spot).p;
                    check(same(p,here),spot+" moved from "+location(p)+" to "+location(here));
                    names.push_back(spot);
                }
                points.push_back(p);
            }catch(const exception &e){
                throw runtime_error(key+" ["+to_string(points.size())+"]: "+e.what());
            }
        }
        // Coordinates alone are ambiguous. Only credit the named locations
        // after a real walk reaches every waypoint in both directions.
        if(route(key,points))walked.insert(names.begin(),names.end());
    }
    void pathsFile(const string &path){
        NSDictionary *routes=readFile(path.c_str());
        int before=paths;
        for(NSString *name in [routes.allKeys sortedArrayUsingSelector:@selector(compare:)]){
            string key=string([@(path.c_str()) lastPathComponent].UTF8String)+"/"+name.UTF8String;
            try{
                check(name.length,key+": expected a route name");
                polyline(key,routes[name]);
            }catch(const runtime_error &e){
                // One stale marker must not hide failures on other routes.
                fprintf(stderr,"%s\n",e.what());
                ++failures;
            }
        }
        printf("%s: %d/%zu routes walked both ways.\n",path.c_str(),paths-before,size_t(routes.count));
    }
    int destination(const string &type,const string &key){
        menu[type].push_back(key);
        return pin(key,w.pose);
    }
    void checkMenu(){
        for(auto &[type,keys]:menu){
            size_t count=0;
            for(auto &key:keys){
                if(walked.contains(key)){++count;continue;}
                fprintf(stderr,"Missing bidirectional UI route for %s %s at %s\n",
                        type.c_str(),key.c_str(),location(pins.at(key).p).c_str());
                ++failures;
            }
            printf("UI %s: %zu/%zu reached by name.\n",type.c_str(),count,keys.size());
        }
    }
    Survey(NSDictionary *scene,int pitch):w(scene),driver(w),scale(pitch){
        scan(scene);
        for(int i=0;i<int(w.spots.size());i++){
            const auto &s=w.spots[i];
            check(!spots.contains(s.key),"Duplicate spot "+s.key);
            w.warp(i);
            check(same(s.pose,w.pose) && s.pose.yaw==w.pose.yaw && s.pose.pitch==w.pose.pitch,
                  s.key+": wrong menu position or facing");
            spots[s.key]=destination("spot",s.key);
        }
        check(spots.contains("station"),"Missing station spot");
        if(scene[@"towerOrigin"])check(spots.contains("tower"),"Missing observation tower spot");
        // Walking access at both ends is required independently. A free
        // shuttle ride must never reconnect two disconnected walking areas.
        if(NSDictionary *bus=scene[@"bus"])for(NSString *side in @[@"aero",@"t2"]){
            string prefix=string(side.UTF8String)+"/bus/";
            pin(prefix+"drop",point(bus[side][@"drop"]));
            int n=0;
            for(NSArray *a in bus[side][@"board"])pin(prefix+to_string(++n),point(a));
        }
        for(NSDictionary *bridge in scene[@"winginBridges"]){
            string label="bridge/"+to_string([bridge[@"gate"] intValue])+"/";
            int previous=-1;
            for(NSString *field in @[@"sill",@"elbow",@"entry",@"top"]){
                string key=label+field.UTF8String;
                int id=pin(key,point(bridge[field]));
                check(previous<0 || root(previous)==root(id),key+": broken walk from aircraft");
                previous=id;
            }
        }
        // Query menu destinations to obtain exact poses. Warping never
        // creates an edge in the independent survey.
        for(int n=1;w.warpGate(n);n++){
            destination("gate","gate/"+to_string(n));
            if(w.atWindow(n))destination("window","window/"+to_string(n));
        }
        for(int n=0;w.warpCounter(n);n++)
            destination("desk","desk/"+string([scene[@"counterViews"][n][0] UTF8String]));
        int i=0;
        for(NSArray *a in scene[@"ramp"]){
            Pose p=point(a),q=point(a,3);
            // Enter from, and continue across, the flat approaches. A gap at
            // either end must be caught even if another ramp still works.
            string name="ramp/"+to_string(i++);
            double len=hypot(q.x-p.x,q.y-p.y),u=(q.x-p.x)/len,v=(q.y-p.y)/len;
            Pose mid{(p.x+q.x)/2,(p.y+q.y)/2,(p.z+q.z)/2};
            route(name,{{p.x-.32*u,p.y-.32*v,p.z},p,mid,q,{q.x+.32*u,q.y+.32*v,q.z}});
            // Match both components of the grade and moving surface reported
            // to the character controller, including on oblique jet bridges.
            driver.player.pose=mid;
            auto ground=driver.player.footing();
            double grade=(q.z-p.z)/len,speed=num(a,7);
            check(hypot(ground.slopeX-grade*u,ground.slopeY-grade*v)<1e-6 &&
                  hypot(ground.beltX-speed*u,ground.beltY-speed*v)<1e-6,
                  name+": wrong slope or belt velocity at "+location(mid));
            // Check both sides of the oblique bridge within 6 cm of the
            // disc limit. Landings can turn immediately past the end cuts.
            double edge=num(a,6)*.5-.31;
            if(u && v && edge>0 && len>.2)for(int side:{-1,1}){
                auto lane=[&](double t){
                    return Pose{p.x+t*u-side*edge*v,p.y+t*v+side*edge*u,lerp(p.z,q.z,t/len)};
                };
                route(name+(side<0?"/right":"/left"),{lane(.1),lane(len-.1)});
            }
        }
        if(!w.retailRoute.empty())route("retail",w.retailRoute);
        if(!w.retailCross.empty())route("retail-cross",w.retailCross);
        for(NSString *key in @[@"domesticRoute",@"aeroRoute"])
            if(scene[key])polyline(key.UTF8String,scene[key]);
        transport(scene);
    }
    int report(){
        map<string,int> hubs{{"T1",root(spots.at("station"))}};
        auto group=[](const string &s){return s.starts_with("t2")?"T2":s=="tower"?"tower":"T1";};
        for(auto &s:w.spots)hubs.emplace(group(s.key),root(spots.at(s.key)));
        map<int,long> sizes;
        map<int,Pose> example;
        for(size_t y=0;y<rows.size();y++)for(auto &r:rows[y]){
            int k=root(r.id);
            sizes[k]+=r.r-r.l+1;
            example.emplace(k,at(r,(r.r+r.l)/2,first+int(y)));
        }
        set<int> anchored;
        for(auto &[key,k]:hubs){
            check(anchored.insert(k).second,"Unexpected walking connection to "+key);
            printf("%s: component %d, %.2f m²\n",key.c_str(),k,double(sizes.at(k))/(scale*scale));
        }
        map<string,int> missing;
        int reached=0;
        map<int,string> incoming;
        for(auto &[id,key]:arrivalPlatforms)incoming.emplace(root(id),key);
        for(auto &[k,key]:incoming){
            if(anchored.insert(k).second)printf("%s → T1: component %d, %.2f m²\n",
                    key.c_str(),k,double(sizes.at(k))/(scale*scale));
        }
        for(auto &[name,pin]:pins){
            int k=root(pin.id);
            bool any=name.starts_with("path/");
            bool arrival=(name.starts_with("inbound")&&name.ends_with("-wing")) ||
                         (name.starts_with("wingin_")&&(name.ends_with("_mid")||name.ends_with("_tip")));
            if(k==hubs.at(group(name)) || (any && anchored.contains(k)) || (arrival && incoming.contains(k))){
                ++reached;continue;
            }
            auto type=name.substr(0,name.find('/'));
            if(++missing[type]<=3)
                fprintf(stderr,"Unreachable %s at %s: component %d lacks route to %s\n",name.c_str(),
                        location(pin.p).c_str(),k,group(name));
            ++failures;
        }
        for(auto &[type,n]:missing)if(n>3)fprintf(stderr,"%s: %d more unreachable points\n",type.c_str(),n-3);
        for(auto &[k,n]:sizes)if(!anchored.contains(k)){
            double area=double(n)/(scale*scale);
            // Report tiny unmarked clearance artefacts separately. A named
            // point is always an error, even on a single isolated sample.
            fprintf(stderr,"%s component %d: %.4f m² near %s\n",
                    area>=.01?"Disconnected":"Sub-footprint sliver",k,area,location(example.at(k)).c_str());
            if(area>=.01)++failures;
        }
        printf("Reachability: %ld samples at %d/m, %zu spots, %d/%zu pins, %d bidirectional paths, "
               "%ld route ticks, %d failures.\n",samples,scale,spots.size(),reached,pins.size(),paths,driver.steps,failures);
        return failures?1:0;
    }
};
}
int main(int argc,const char **argv){@autoreleasepool{
    try{
        int pitch=30;
        bool ui=false;
        vector<string> paths;
        vector<string> required;
        for(int i=2;i<argc;i++){
            string arg=argv[i];
            if(arg=="--fine")pitch=50;
            else if(arg=="--ui")ui=true;
            else if(arg=="--require" && i+1<argc)required.emplace_back(argv[++i]);
            else if(arg=="--routes" && i+1<argc){
                NSString *dir=@(argv[++i]);
                NSError *error=nil;
                NSArray *files=[NSFileManager.defaultManager contentsOfDirectoryAtPath:dir error:&error];
                if(!files)throw runtime_error(error.localizedDescription.UTF8String);
                auto before=paths.size();
                for(NSString *name in [files sortedArrayUsingSelector:@selector(compare:)])
                    if([name hasSuffix:@".paths.json"])
                        paths.emplace_back([dir stringByAppendingPathComponent:name].UTF8String);
                check(paths.size()>before,string(dir.UTF8String)+": no *.paths.json files");
            }
            else if(arg.starts_with("--"))throw runtime_error("Invalid option: "+arg);
            else paths.push_back(argv[i]);
        }
        Survey survey(readFile(argc>1?argv[1]:"KIX.app/Contents/Resources/KIX.json"),pitch);
        for(auto &key:required)check(survey.spots.contains(key),"Missing required spot: "+key);
        for(auto &path:paths)survey.pathsFile(path);
        if(ui)survey.checkMenu();
        return survey.report();
    }catch(const exception &e){
        fprintf(stderr,"Reachability: %s\n",e.what());
        return 1;
    }
}}
