#import "RouteMap.hpp"
#import "Glass.hpp"
#import "Relief.hpp"
#if !KIX_FIRST_PERSON_ONLY
#import <ImageIO/ImageIO.h>
#endif
#import "RoutePlan.hpp"
#include <memory>

// Registration and evidence for the 13 Aug 2026 visit
// • https://www.kansai-airport.or.jp/en/map is a live guide, not an archive.
//   https://www.kansai-airports.co.jp/news/j-260602-pressrelease-t1renovation_phase4/
//   confirms the north/south extensions of the international shopping area.
// • https://www.ana.co.jp/en/jp/guide/prepare/airport-guide/international/kix/
//   References/04_Station/ANA_International/{01_jalt_47,02_jalt_27}.png and
//   References/03_Renovation/02_T1_Phase1.pdf pp.4–5 establish connections,
//   not distances. Gate numbers come from gateLayout, including shared gates.
// • https://www.jr-odekake.net/station/img/premises/0622602.pdf and
//   https://www.nankai.co.jp/traffic/station/kansaiairport.html (also local
//   04_Station/Rail/01_nankai00.jpg) identify gate order and operator colours.
// • https://www.kansai-airport.or.jp/en/access/t2 connects Aeroplaza and T2 by
//   bus. No invented footpath or Wing Shuttle crosses the water.
//   https://www.nankaibus.jp/airport/kanku_02/ lists separate return stops.
//   https://www.kansai-airport.or.jp/faq/10556 places these in front of
//   international check-in and international arrivals, not at the drop-off.
// • https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf#page=3
//   labels the T2 international quarantine/immigration mezzanine 2F.
//   https://www.flypeach.com/en/lm/ai/airports/airportguide_domestic/kix
//   cross-checks the 2026 domestic hall. Its operational diagram is rotated
//   relative to this fixed world frame and is not used for metre offsets.
// Geometry uses the same metres, approximate GSI shoreline, paths and collision
// rectangles as the walkthrough. See Tools/Blender/{station_grid,terminal,
// control}.py. Outer shells, text offsets and the tower gallery are illustrative.
// This is a visitor map of the simulation, not an as-built or operational plan.
namespace {
using namespace kix::plan;
using XY = kix::plan::Point;
using Route = std::vector<XY>;

double num(NSArray *a,NSUInteger i) { return i<a.count ? [a[i] doubleValue] : 0.; }
XY point(NSArray *a,NSUInteger i=0) { return {num(a,i),num(a,i+1)}; }
double distance(NSPoint a,NSPoint b) { return std::hypot(a.x-b.x,a.y-b.y); }
NSPoint middle(NSRect r) { return NSMakePoint(NSMidX(r),NSMidY(r)); }
NSRect centered(NSPoint p,CGFloat w,CGFloat h) { return NSMakeRect(p.x-w*.5,p.y-h*.5,w,h); }
NSString *levelName(int level) {
    return @[@"全岛",@"1F",@"2F",@"3F",@"4F",@"T2 1F",@"T2 2F"][level];
}
NSString *placeName(NSString *name) {
    for(NSString *prefix in @[@"1F · ",@"2F · ",@"3F · ",@"4F · ",@"T1 · ",@"T2 · "])
        if([name hasPrefix:prefix])return [name substringFromIndex:prefix.length];
    return name;
}
NSString *englishName(NSString *key) {
    static NSDictionary *names=@{
        @"curbTickets":@"Bus Tickets", @"curbBus":@"Airport Bus", @"curbTaxi":@"Taxi Stand",
        @"curbDropoff":@"Bus Drop-off", @"curbCars4":@"Departures Drop-off",
        @"foodStreet":@"Tasty Street", @"foodDining":@"Shared Dining Area",
        @"foodSouth":@"Tasty Street · South", @"foodNorth":@"North Dining Area",
        @"foodClinic":@"Kansai Airport Clinic",
        @"busgateEntry":@"To Bus Gates 101–103", @"busgateMain":@"To Bus Gates 104–105",
        @"busgateHall":@"International Bus Gates", @"busgateCoach":@"Gate 102 · Nankai Bus",
        @"busgate103":@"Bus Gate 103", @"busgate105":@"Bus Gate 105",
        @"wingNorthMid":@"North Midway · Duty Free", @"wingSouthMid":@"South Midway · Duty Free",
        @"wingNorthEnd":@"North Wing Tip · Duty Free", @"wingSouthEnd":@"South Wing Tip · Duty Free",
        // The route ID predates final gate registration. The operator lists
        // gates 16 and 19: https://www.kansai-airport.or.jp/taxonomy/term/4756
        @"wingPrayer15":@"Gate 16 · Prayer Room", @"wingPrayer19":@"Gate 19 · Prayer Room",
        @"wingKids28":@"Gate 28 · Kids’ Area",
        @"cardNorthAccess":@"North Lounge Access", @"cardSouthAccess":@"South Lounge Access",
        @"cardNorth":@"North Lounge", @"cardSouth":@"South Lounge",
        @"station":@"Kansai-airport Station", @"bridge":@"T1 Link Bridge",
        @"aeroBridge":@"Aeroplaza Bridge", @"aeroBus":@"Free Bus to T2", @"aeroReturn":@"From T2 · Drop-off",
        @"carsBusView":@"Airport Bus Overlook", @"carsTaxiView":@"Taxi Overlook",
        @"carsPickup":@"Pick-up Area Stairs",
        @"canyon":@"Canyon Atrium", @"hall":@"International Departures",
        @"overlook":@"Canyon Overlook", @"security":@"International Security",
        @"shops":@"International Shops", @"gate20":@"Gate 20",
        @"north":@"North Wing", @"south":@"South Wing",
        @"shuttle":@"North Wing Shuttle", @"arrivals":@"International Arrivals",
        @"arcade":@"Canyon Gallery", @"tower":@"Tower Gallery",
        @"loungePlaza":@"International Lounges", @"loungeDomestic":@"Domestic Lounge KANSAI",
        @"loungeKansai":@"KIX Lounge Kansai", @"loungePremium":@"KIX Lounge Premium",
        @"serviceEscalators":@"Public Escalators", @"serviceFamily":@"Baby Care · North",
        @"serviceWaiting":@"Special Waiting Room", @"serviceMeeting":@"Group Meeting Room",
        @"servicePrayer":@"Prayer Room", @"serviceSouth":@"South Services", @"serviceCIQ":@"CIQ PR Room",
        @"t2Shuttle":@"Shuttle Drop-off", @"t2Domestic":@"Domestic Check-in",
        @"t2ReturnD":@"Bus to T1 · Check-in", @"t2ReturnE":@"Bus to T1 · Arrivals",
        @"t2Lounge":@"Domestic Gates", @"t2DomesticBags":@"Domestic Baggage Claim",
        @"t2International":@"International Check-in", @"t2DutyFree":@"Departure Duty Free",
        @"t2Gate":@"Boarding Walkway", @"t2Border":@"Immigration",
        @"t2Bags":@"International Baggage Claim", @"t2Arrivals":@"International Arrivals",
        @"domDrop":@"Domestic Bag Drop", @"domWalk":@"Domestic Walkway",
        @"domBus":@"Domestic Bus Gates", @"domEnd":@"Domestic Gate 38",
        @"ingressCentral":@"Main Arrivals Corridor",
        @"domCheckin":@"Domestic Check-in", @"domSecurity":@"Domestic Security",
        @"domMarket":@"Domestic Shops", @"domGate":@"Domestic Gates",
        @"domArrival":@"Domestic Arrivals", @"domBags":@"Domestic Baggage Claim",
        @"ingressNorth":@"North Arrivals Corridor", @"ingressSouth":@"South Arrivals Corridor",
        @"entryQuarantine":@"Quarantine", @"entryImmigration":@"Immigration",
        @"entryDfs":@"Arrivals Duty Free", @"entryTransfer":@"International Transfers",
        @"entryReclaim":@"To Baggage Claim",
        @"reclaimNorth":@"Baggage Claim · North", @"reclaimSouth":@"Baggage Claim · South",
        @"quarantineDesk":@"Animal & Plant Quarantine",
        @"customsNorth":@"Customs · North", @"customsSouth":@"Customs · South",
        @"wingin_n_gate":@"North Boarding Bridge", @"wingin_s_gate":@"South Boarding Bridge",
        @"wingin_n_gallery":@"North Arrivals Walkway", @"wingin_s_gallery":@"South Arrivals Walkway",
        @"wingin_n_main":@"North Arrivals · Main", @"wingin_s_main":@"South Arrivals · Main",
        @"wingin_n_mid":@"North Arrivals · Midway", @"wingin_s_mid":@"South Arrivals · Midway",
        @"wingin_n_tip":@"North Arrivals · Wing Tip", @"wingin_s_tip":@"South Arrivals · Wing Tip"
    };
    if(names[key])return names[key];
    // Preserve newly added key names without assuming a fixed directory size.
    NSString *words=[key stringByReplacingOccurrencesOfString:@"_" withString:@" "];
    words=[words stringByReplacingOccurrencesOfString:@"([a-z0-9])([A-Z])" withString:@"$1 $2"
         options:NSRegularExpressionSearch range:NSMakeRange(0,words.length)];
    return words.capitalizedString;
}
struct Spot {
    XY p;
    NSString *key,*name,*english,*floor;
    NSInteger index;
    int level;
};
enum class LabelType { room,gate,checkin,door,lift,ramp,jr,nankai,rail,retail };
struct Landmark {
    XY p;
    NSString *name;
    LabelType kind;
};
struct Sheet {
    std::vector<Box> walk,blocks;
    std::vector<Landmark> marks;
    std::vector<Route> guides;
    Box extent{};
    NSBezierPath *outline=nil;
    void add(XY p,NSString *s,LabelType type=LabelType::room){ marks.push_back({p,s,type}); }
    void finish(const Floors &floors,int level) {
        // Normalising once removes seams where adjacent walk rectangles meet.
        // Filling/stroking individual rectangles made every doorway look closed.
        auto path=CGPathCreateMutable();
        bool empty=true;
        for(auto b:walk){
            if(empty)extent=b;else extent.includeBox(b);
            empty=false;
            CGPathAddRect(path,nullptr,CGRectMake(b.x,b.y,b.width(),b.height()));
        }
        // Walkable, unpowered bridge links need their own true-width outline.
        for(const auto &r:floors.ramps)if(!r.speed && r.from==level && r.to==level){
            double dx=-r.axis.y*r.width*.5,dy=r.axis.x*r.width*.5;
            CGPoint corners[]={{r.a.x-dx,r.a.y-dy},{r.b.x-dx,r.b.y-dy},
                               {r.b.x+dx,r.b.y+dy},{r.a.x+dx,r.a.y+dy}};
            CGPathAddLines(path,nullptr,corners,4);
            CGPathCloseSubpath(path);
            if(empty)extent=r.bounds();else extent.includeBox(r.bounds());
            empty=false;
        }
        if(empty){CGPathRelease(path);return;}
        auto merged=CGPathCreateCopyByNormalizing(path,false);
        outline=[NSBezierPath bezierPathWithCGPath:merged?:path];
        if(merged)CGPathRelease(merged);
        CGPathRelease(path);
    }
};
struct Atlas {
    Floors floors;
    std::array<Sheet,levelCount> sheets;
    std::vector<Spot> spots;
    struct BusDoor { XY p; double z; NSInteger destination; };
    std::vector<BusDoor> busDoors;
    std::vector<XY> busGates;
    double busRadius=0;
    NSDictionary *site,*station;
    NSArray *field,*links;
    double north=-836,south=836;
    bool hasT2=false;
    NSInteger index(NSString *key) const {
        for(auto &s:spots)if([s.key isEqual:key])return s.index;
        return -1;
    }
    NSInteger busDestination(Position at) const {
        for(auto &d:busDoors)if(std::abs(d.z-at.z)<.05&&d.p.distance(at.p)<=busRadius)
            return d.destination;
        return -1;
    }
    explicit Atlas(NSDictionary *scene) {
        site=scene[@"siteMap"];station=scene[@"stationPlan"]; field=scene[@"airfield"];links=scene[@"taxiLinks"];
        NSArray *channel=site[@"channel"];
        if(channel.count>=4)floors.channel=(num(channel,2)+num(channel,3))*.5;
        NSDictionary *shuttle=scene[@"shuttle"];
        auto &rail=floors.rail;
        if([shuttle[@"stops"] count]==3 && [shuttle[@"trainY"] count]==2){
            for(int i=0;i<3;i++)rail.stops[i]=num(shuttle[@"stops"],i);
            for(int i=0;i<2;i++)rail.trainY[i]=num(shuttle[@"trainY"],i);
            rail.z=[shuttle[@"z"] doubleValue]; rail.stairY=[shuttle[@"stairY"] doubleValue];
            for(NSNumber *value in shuttle[@"arrivalOffsets"])
                if(std::abs(value.doubleValue)>std::abs(rail.offset))rail.offset=value.doubleValue;
        }
        for(NSDictionary *b in scene[@"winginBridges"]){
            NSArray *sill=b[@"sill"],*elbow=b[@"elbow"],*entry=b[@"entry"];
            if(sill.count<3||elbow.count<3||entry.count<3)continue;
            XY p=point(sill);
            Box limit={p.x,p.y,p.x,p.y};limit.include(point(elbow));limit.include(point(entry));
            floors.bridges.push_back({limit,std::min(num(sill,2),num(elbow,2)),[b[@"gate"] intValue]});
            sheets[2].add(point(elbow),[NSString stringWithFormat:@"G%@ · 廊桥",b[@"gate"]]);
        }
        for(NSArray *a in scene[@"ramp"])if(a.count>=7){
            XY p=point(a),q=point(a,3);
            if(p.distance(q)<.001||num(a,6)<=0)continue;
            const double z=num(a,2),endZ=num(a,5);
            floors.ramps.push_back({p,q,z,endZ,num(a,6),num(a,7),floors.flat(p,z),floors.flat(q,endZ)});
        }
        for(NSString *key in @[@"walk",@"block"])for(NSArray *a in scene[key])if(a.count>=5){
            Box b={num(a,0),num(a,1),num(a,2),num(a,3)};
            if(b.width()<=0 || b.height()<=0)continue;
            auto &sheet=sheets[floors.flat(b.center(),num(a,4))];
            ([key isEqual:@"walk"] ? sheet.walk : sheet.blocks).push_back(b);
        }
        for(int i=0;i<levelCount;i++)sheets[i].finish(floors,i);
        sheets[island].extent={-1850,-1903,3556,995};
        for(NSArray *ring in site[@"shore"])for(NSArray *v in ring)sheets[island].extent.include(point(v));
        if(!sheets[2].walk.empty()){ north=sheets[2].extent.x;south=sheets[2].extent.u; }
        if(sheets[t2].walk.empty())sheets[t2].extent={440,-1075,862,-820};
        hasT2=!sheets[t2].walk.empty();
        NSInteger i=0;
        for(NSArray *a in scene[@"spots"]){
            XY p=point(a,2);
            int level=floors.level({p,num(a,4)});
            NSString *floor=level==island ? [NSString stringWithFormat:@"%.0f m",num(a,4)-siteGround] :
                            levelName(level);
            NSString *title=placeName(a[1]);
            if([a[0] isEqual:@"canyon"])title=@"中庭";
            if([a[0] isEqual:@"t2Shuttle"])title=@"国内楼前下车";
            if([a[0] isEqual:@"t2ReturnD"])title=@"D 门 · 回 T1";
            if([a[0] isEqual:@"t2ReturnE"])title=@"E 门 · 回 T1";
            if([a[0] isEqual:@"loungeKansai"])title=@"KIX 国际贵宾厅";
            if([a[0] isEqual:@"loungePremium"])title=@"KIX 尊享贵宾厅";
            if([a[0] isEqual:@"cardNorthAccess"])title=@"北贵宾厅入口";
            if([a[0] isEqual:@"cardSouthAccess"])title=@"南贵宾厅入口";
            if([a[0] isEqual:@"cardNorth"])title=@"北信用卡贵宾厅";
            if([a[0] isEqual:@"cardSouth"])title=@"南信用卡贵宾厅";
            if([a[0] isEqual:@"loungeDomestic"])title=@"国内线贵宾厅";
            NSString *en=englishName(a[0]);
            if([a[0] hasSuffix:@"_gate"])if(int gate=floors.bridgeAt(p,num(a,4))){
                title=[NSString stringWithFormat:@"%@翼 %d 号廊桥",p.x<0?@"北":@"南",gate];
                en=[NSString stringWithFormat:@"Gate %d Arrivals Bridge",gate];
            }
            spots.push_back({p,a[0],title,en,floor,i++,level});
            hasT2|=level>=t2;
        }
        if(rail.valid())for(double side:{-1.,1.})for(int j=0;j<3;j++){
            NSString *name=@[@"本馆站 · Main",@"中间站 · Midway",@"先端站 · Tip"][j];
            sheets[3].add({side*rail.stops[j],rail.stairY},name,LabelType::rail);
        }
        if([scene[@"lift"] count]>=6)for(int f=1;f<=4;f++)
            sheets[f].add(point(scene[@"lift"]),@"电梯 · 1–4F",LabelType::lift);
        // Passenger lifts use the actual landing on each level, which may
        // be on opposite sides of the shaft. An adjacent pair shares a
        // caption. These are landmarks, never independent teleport points.
        for(NSArray *car in scene[@"elevators"])if(car.count==4){
            for(int j:{2,3}){
                NSArray *a=car[j],*b=car[5-j];
                if(a.count<3||b.count<3)continue;
                auto door=point(a);
                int from=floors.flat(door,num(a,2)),to=floors.flat(point(b),num(b,2));
                auto &sheet=sheets[from];
                if(std::any_of(sheet.marks.begin(),sheet.marks.end(),[&](const Landmark &m){
                    return m.kind==LabelType::lift&&m.p.distance(door)<4;
                }))continue;
                sheet.add(door,[NSString stringWithFormat:@"电梯 %@ %@",to>from?@"↑":@"↓",levelName(to)],LabelType::lift);
            }
        }
        if([station[@"gateY"] count]>=2 && [station[@"ticketY"] count]>=2){
            for(int j=0;j<2;j++){
                LabelType type=j?LabelType::nankai:LabelType::jr;
                sheets[2].add({[station[@"gateX"] doubleValue],num(station[@"gateY"],j)},
                              j?@"南海 · Nankai":@"JR · 检票口",type);
                sheets[2].add({[station[@"ticketX"] doubleValue],num(station[@"ticketY"],j)},
                              j?@"南海售票":@"JR 售票",type);
            }
            sheets[2].add({7.2,[station[@"eave"] doubleValue]},@"站前广场 · Plaza");
            sheets[2].add({7.2,[station[@"entrance"] doubleValue]},@"T1 入口");
        }
        // Only the exported boarding doors get a connection. The domestic
        // drop-off and the Aeroplaza return kerb are never boarding stops.
        NSDictionary *bus=scene[@"bus"];
        busRadius=[bus[@"radius"] doubleValue];
        if(busRadius>0)for(NSString *side in @[@"aero",@"t2"]){
            auto destination=index([side isEqual:@"aero"]?@"t2Shuttle":@"aeroReturn");
            if(destination<0)continue;
            for(NSArray *a in bus[side][@"board"])if(a.count>=3)
                busDoors.push_back({point(a),num(a,2),destination});
        }
        if(hasT2 && index(@"t2Shuttle")>=0){
            // Doors A–E from t2_shell.DOORS. The kerbs are registered to
            // this scene's reconstruction, not surveyed stop coordinates.
            if(index(@"t2ReturnD")<0)sheets[t2].add({705,-1016.4},@"回 T1 · Bus");
            if(index(@"t2ReturnE")<0)sheets[t2].add({598.6,-934},@"回 T1 · Bus");
            constexpr XY doors[]={{750,-925},{750,-986},{735,-1032},{688,-1022},{588,-925}};
            for(int d=0;d<5;d++)sheets[t2].add(doors[d],@[@"A",@"B",@"C",@"D",@"E"][d],LabelType::door);
        }
        if(index(@"aeroBus")>=0&&index(@"aeroReturn")<0)sheets[1].add({94.45,-239.5},@"下车处 · From T2");
        for(NSString *key in @[@"gateLayout",@"domesticGates",@"t2Gates"])for(NSDictionary *gate in scene[key]){
            NSArray *a=gate[@"center"];
            if(a.count<2)continue;
            int floor=a.count>=3?floors.flat(point(a),num(a,2)):2;
            sheets[floor].add(point(a),[NSString stringWithFormat:@"G%@",gate[@"gate"]],LabelType::gate);
        }
        // The international bus stands on level 1 are below the 2F wing,
        // not on the curbside shuttle route. Read their actual glass line.
        for(NSArray *a in scene[@"internationalBusGates"])if(a.count>=4){
            XY p=point(a,1);busGates.push_back(p);
            sheets[floors.flat(p,num(a,3))].add(p,[NSString stringWithFormat:@"G%@",a[0]],LabelType::gate);
        }
        for(NSArray *a in scene[@"baggageBelts"])if(a.count>=4){
            XY p=point(a,1);
            sheets[floors.flat(p,num(a,3))].add(p,[NSString stringWithFormat:@"行李 %@",a[0]],LabelType::gate);
        }
        // Each change of level is drawn with the actual ramp from scene.ramp.
        // Keeping the adjacent landing on its own floor avoids drawing a
        // flat walk through the open air beside Aeroplaza's outdoor staircase.
        for(NSString *key in @[@"domesticRoute",@"aeroRoute"]){
            Route path;
            int previous=-1;
            for(NSArray *a in scene[key])if(a.count>=3){
                int floor=floors.flat(point(a),num(a,2));
                if(floor!=previous){
                    if(path.size()>1)sheets[previous].guides.push_back(std::move(path));
                    path.clear();previous=floor;
                }
                path.push_back(point(a));
            }
            if(path.size()>1)sheets[previous].guides.push_back(std::move(path));
        }
        NSArray *desks=scene[@"counterViews"];
        for(NSUInteger i=0;i+27<desks.count;i+=28){
            XY a=point(desks[i][2]),b=point(desks[i+27][2]);
            sheets[4].add({(a.x+b.x)*.5,(a.y+b.y)*.5},[desks[i][0] substringToIndex:1],LabelType::checkin);
        }
        // One caption for a pair of side-by-side escalators. This also handles
        // future transfers whose two endpoints are not on adjacent floors.
        for(auto &r:floors.ramps)if(r.from!=r.to){
            XY p=r.bounds().center();
            for(int f:{r.from,r.to}){
                auto &s=sheets[f];
                if(std::any_of(s.marks.begin(),s.marks.end(),[p](const Landmark &m){
                    return m.kind==LabelType::ramp && p.distance(m.p)<4.;
                }))continue;
                s.add(p,[NSString stringWithFormat:@"↕ %@",levelName(f==r.from?r.to:r.from)],LabelType::ramp);
            }
        }
        // Secondary orientation cues. These are fitted to the actual door,
        // sign and aisle centres in arrivals.py, immigration.py, plaza.py,
        // retail.py and shops_plan.py, not individual leased areas on a
        // schematic PDF. Never draw a gate or ride trigger from these labels.
        if(index(@"arrivals")>=0){
            sheets[1].add({-79.2,3.4},@"北到达口 · North");
            sheets[1].add({7.2,3.4},@"南到达口 · South");
            sheets[1].add({136.8,3.4},@"国内到达口 · Domestic");
        }
        if(index(@"security")>=0){
            sheets[4].add({0,59.4},@"安检 · Security");
            sheets[3].add({0,22.2},@"出境审查 · Passport Control");
        }
        if(index(@"shops")>=0){
            sheets[2].add({-32,47.2},@"KIX DUTY FREE");
            sheets[2].add({-79.2,65},@"北商区 · North Plaza");
            sheets[2].add({79.2,65},@"南商区 · South Plaza");
            sheets[2].add({-28,56.8},@"CHANEL",LabelType::retail);
            sheets[2].add({22.2,56.8},@"HERMÈS",LabelType::retail);
            sheets[2].add({-63.1,56.8},@"PRADA",LabelType::retail);
            sheets[2].add({49.75,56.8},@"GUCCI",LabelType::retail);
            sheets[2].add({-93.6,82.5},@"UNIQLO",LabelType::retail);
            sheets[2].add({21.6,82.5},@"Café Dior",LabelType::retail);
        }
        // Outbound leg of Source/World/Walkthrough.mm. Use its actual bends,
        // including the E bridge (the centre of D/E is open air). Stops on
        // different floors are never joined by a made-up straight shortcut.
        if(index(@"station")>=0 && index(@"hall")>=0 && index(@"security")>=0){
            sheets[2].guides.push_back({spots[index(@"station")].p,{0,-94},{4.85,-88.10},{6.10,-80},
                {6.16,-62},{6.14,-44},{5.5,-40},{7.2,-34},{7.2,2.07},{-64.8,2.07},{-64.8,-22.5},{-60,-22.5}});
            sheets[4].guides.push_back({{-39.735,-22.5},{-38.1,-22.5},{-37.6,-20.82},{-14.4,-20.82},
                {-14.4,5.8},{-12.5,12},{-12.5,44},{0,45},{0,73.8},{-7.2,74.7},{-63.85,74.7},{-63.85,65.3}});
            sheets[3].guides.push_back({{-63.85,56.986},{-63.85,31.8},{-18,31.8},{-18,13.6},{-65.75,13.6},{-65.75,17.249}});
            Route path={{-65.75,29.2},{-65.75,37.8}};
            for(NSArray *v in scene[@"retail"][@"route"])path.push_back(point(v));
            if(path.size()>2 && rail.valid()){
                path.insert(path.end(),{{7.2,99.14},{-140.4,99.14},{-140.4,rail.stairY},{-142.4,rail.stairY}});
                sheets[2].guides.push_back(std::move(path));
            }
        }
        // Joints of the tested routes in t2_{curb,
        // domestic,international}.py. No interpolation through the queue
        // rails or across the channel. Room offsets are model fits.
        if(index(@"t2Domestic")>=0)sheets[5].guides.push_back({
            {744.4,-969},{747.82,-969},{747.82,-925},{751,-925},{761,-925},{761,-934.8},
            {761,-942},{769,-942},{769,-949},{769,-960.8},{776,-960.8},{776,-955.3},
            {783.35,-955.3},{783.35,-924},{780,-924},{780,-910.5},{819,-910.5},{819,-916},
            {822,-916},{822,-946},{841,-946}});
        if(index(@"t2International")>=0)sheets[5].guides.push_back({
            {744.4,-969},{747.82,-969},{747.82,-1014},{747.82,-1018.98},{741.67,-1018.98},{741.67,-1032},
            {735,-1032},{722,-1034},{688,-1034},{670.4,-1034},{665,-1034},{634,-1034},
            {580,-1034},{580,-1005},{548,-1005},{548,-1010},{527,-1010},{524,-1010},
            {522,-1010},{516,-1016},{508,-1018},{504,-1012},{506,-1006},{501,-1002.6},
            {494,-1006},{492,-1015.5},{496,-1028},{503,-1037},{503,-1047},{519,-1047},
            {519,-1063}});
        if(index(@"t2ReturnE")>=0)sheets[5].guides.push_back({
            {588,-925},{594.3,-925},{594.3,-934},{598.6,-934}});
    }
};
NSColor *rgb(uint32_t color) {
    return [NSColor colorWithSRGBRed:((color>>16)&255)/255. green:((color>>8)&255)/255. blue:(color&255)/255. alpha:1];
}
NSColor *tint(NSColor *color,CGFloat a) {return [color colorWithAlphaComponent:a];}
// RJBB AD 2.12: 24L / 24R true bearings 231.00° and 230.98°.
// https://nagodede.github.io/aip/japan/documents/RJBB_full.pdf#page=11
// control.py maps both to +X, so +Y is roughly 141°. This also agrees
// with the GSI registration. True north is not the North Wing direction.
constexpr CGFloat northAngle=-141*M_PI/180.;
// Keep the map on the same light material as glass::ink in both system
// appearances. The host refracts the live scene. Only the registered
// terrain admits that light, never the labels, cursor or avatar.
struct Palette {
    bool contrast=NSWorkspace.sharedWorkspace.accessibilityDisplayShouldIncreaseContrast;
    bool solidGlass=contrast||NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceTransparency;
    NSColor *ground=rgb(0xDDECF4),*shell=rgb(0xC9DDE8),*floor=rgb(0xFFF9EF),
            *edge=rgb(0x8DAFBE),*solid=rgb(0xADBFCA),*sea=rgb(0xB9DFF4),*land=rgb(0xEDF5F7),
            *ink=rgb(contrast?0x04182B:0x102E44),*quiet=rgb(contrast?0x132D41:0x31536D),
            *blue=rgb(0x0088DB),*anchor=glass::ice(),*route=rgb(0x008783),*transfer=rgb(0xC57A1C),
            *rail=rgb(0x285C93),*jr=rgb(0x046797),*nankai=rgb(0xAC3A18),
            *shade=rgb(0x134C71),*gold=rgb(0x80450D),*paper=NSColor.whiteColor;
    CGFloat opacity(CGFloat a) const {return solidGlass?1.:a;}
};
void fill(NSRect r,NSColor *c,CGFloat radius=0) {
    if(NSIsEmptyRect(r))return;
    [c setFill];
    if(radius>0)[[NSBezierPath bezierPathWithRoundedRect:r xRadius:radius yRadius:radius] fill];
    else NSRectFillUsingOperation(r,NSCompositingOperationSourceOver);
}
void dot(NSPoint p,CGFloat r,NSColor *c) {
    [c setFill];[[NSBezierPath bezierPathWithOvalInRect:centered(p,r*2,r*2)] fill];
}
void stroke(NSBezierPath *path,NSColor *c,CGFloat width) {
    [c setStroke];path.lineWidth=width;
    path.lineCapStyle=NSLineCapStyleRound;path.lineJoinStyle=NSLineJoinStyleRound;[path stroke];
}
void line(NSPoint p,NSPoint q,NSColor *c,CGFloat width=1) {
    NSBezierPath *path=[NSBezierPath bezierPath];
    [path moveToPoint:p];[path lineToPoint:q];stroke(path,c,width);
}
void arrow(NSPoint p,double yaw,CGFloat edge,NSColor *color) {
    auto at=[=](double x,double y) -> NSPoint {
        return {p.x+edge*(x*std::cos(yaw)+y*std::sin(yaw)),
                p.y+edge*(x*std::sin(yaw)-y*std::cos(yaw))};
    };
    auto path=[NSBezierPath bezierPath];
    [path moveToPoint:at(0,1)];[path lineToPoint:at(.75,-.69)];[path lineToPoint:at(0,-.36)];
    [path lineToPoint:at(-.75,-.69)];[path closePath];[color setFill];[path fill];
}
void symbol(NSImage *image,NSPoint p,CGFloat size,NSColor *c) {
    if(!image)return;
    auto config=[NSImageSymbolConfiguration configurationWithPaletteColors:@[c]];
    image=[image imageWithSymbolConfiguration:config];
    double k=size/std::max({image.size.width,image.size.height,1.});
    [image drawInRect:centered(p,k*image.size.width,k*image.size.height) fromRect:NSZeroRect
             operation:NSCompositingOperationSourceOver fraction:1 respectFlipped:YES hints:nil];
}
NSSize measure(NSString *s,CGFloat size,NSFontWeight weight) {
    static NSCache<NSArray *,NSValue *> *metrics=[](){
        auto c=[NSCache new];c.countLimit=512;return c;
    }();
    if(!s.length)return NSZeroSize;
    NSArray *key=@[s,@(size),@(weight)];
    NSValue *boxed=[metrics objectForKey:key];
    if(boxed)return boxed.sizeValue;
    NSSize measured=[s sizeWithAttributes:@{NSFontAttributeName:[NSFont systemFontOfSize:size weight:weight]}];
    [metrics setObject:[NSValue valueWithSize:measured] forKey:key];
    return measured;
}
void text(NSString *s,NSRect r,CGFloat size,NSFontWeight weight,NSColor *c,
          NSTextAlignment align=NSTextAlignmentCenter,bool halo=false) {
    if(!s.length || NSIsEmptyRect(r))return;
    auto style=[NSMutableParagraphStyle new];style.alignment=align;style.lineBreakMode=NSLineBreakByTruncatingTail;
    NSDictionary *attrs=@{NSFontAttributeName:[NSFont systemFontOfSize:size weight:weight],
                          NSForegroundColorAttributeName:c,NSParagraphStyleAttributeName:style};
    const CGFloat h=ceil([s sizeWithAttributes:attrs].height);
    NSRect box=NSMakeRect(r.origin.x,round(NSMidY(r)-h*.5),r.size.width,h);
    if(halo){
        // Centre-line cartographic halo, drawn behind the original glyphs.
        // It follows each stroke over tiles without adding opaque label boxes.
        NSMutableDictionary *outline=attrs.mutableCopy;
        outline[NSStrokeColorAttributeName]=tint(NSColor.whiteColor,.91);
        outline[NSStrokeWidthAttributeName]=@15;
        [s drawInRect:box withAttributes:outline];
    }
    [s drawInRect:box withAttributes:attrs];
}
struct Viewport {
    Projection pose;
    NSRect frame;
    NSPoint operator()(XY p) const {
        auto q=pose.project(p);
        return {NSMidX(frame)+q.x,NSMidY(frame)+q.y};
    }
    NSRect rect(Box b) const {
        return {(*this)({b.x,b.v}),{b.width()*pose.scale,b.height()*pose.scale}};
    }
    NSRect footprint(NSArray *a) const {
        NSPoint c=(*this)(point(a));
        return centered(c,num(a,2)*pose.scale,num(a,3)*pose.scale);
    }
};
void castShadow(NSColor *color,double radius,double y=0){
    auto value=[NSShadow new];value.shadowColor=color;value.shadowBlurRadius=radius;
    value.shadowOffset=NSMakeSize(0,-y);[value set];
}
void ring(NSPoint p,double radius,NSColor *color,CGFloat width=1){
    stroke([NSBezierPath bezierPathWithOvalInRect:centered(p,2*radius,2*radius)],color,width);
}
void guidedPath(const Route &route,const Viewport &v,const Palette &c,bool mini) {
    if(route.size()<2)return;
    NSBezierPath *path=[NSBezierPath bezierPath];
    [path moveToPoint:v(route.front())];
    for(size_t j=1;j<route.size();++j)[path lineToPoint:v(route[j])];
    stroke(path,tint(c.paper,.93),mini?2.8:4.4);
    stroke(path,tint(c.route,.92),mini?1.2:2.0);
    double next=mini?16:23;
    for(size_t j=1;j<route.size();++j){
        NSPoint a=v(route[j-1]),b=v(route[j]);
        double len=distance(a,b);
        while(next<len){
            if(next>2 && next<len-2){
                NSPoint p={std::lerp(a.x,b.x,next/len),std::lerp(a.y,b.y,next/len)};
                if(NSPointInRect(p,v.frame)){
                    double yaw=std::atan2(b.x-a.x,a.y-b.y);
                    arrow(p,yaw,mini?4.3:5.9,c.paper);arrow(p,yaw,mini?3.2:4.55,c.route);
                }
            }
            next+=mini?24:38;
        }
        next-=len;
    }
}
void drawIsland(const Atlas &data,const Viewport &v,const Palette &c) {
    const auto &site=data.site;
    auto runwayLine=[&](XY a,XY b,NSColor *color,double width){line(v(a),v(b),color,width);};
    fill(v.frame,c.sea);
    for(NSArray *ring in site[@"shore"]){
        NSBezierPath *shape=[NSBezierPath bezierPath];
        for(NSArray *a in ring){
            NSPoint p=v(point(a));
            if(shape.empty)[shape moveToPoint:p];else [shape lineToPoint:p];
        }
        [shape closePath];[c.land setFill];[shape fill];stroke(shape,c.edge,.9);
    }
    NSArray *road=site[@"causeway"],*channel=site[@"channel"];
    for(NSUInteger i=1;i<road.count;i++)runwayLine(point(road[i-1]),point(road[i]),c.edge,2);
    for(NSNumber *x in site[@"links"])
        runwayLine({x.doubleValue,num(channel,2)},{x.doubleValue,num(channel,3)},c.edge,3);
    for(NSArray *a in site[@"sheds"])fill(v.footprint(a),c.edge,.8);
    for(NSArray *a in site[@"t2"])fill(v.footprint(a),c.rail,.6);
    for(NSUInteger i=0;i<data.field.count;i++){
        NSArray *strip=data.field[i],*a=strip[0],*joins=strip[1];
        double x=num(a,0),y=num(a,1),start=x-num(a,2)*.5,end=x+num(a,2)*.5,parallel=num(a,3);
        runwayLine({start+30,parallel},{end-30,parallel},c.edge,2.5);
        for(NSNumber *u in joins[0])runwayLine({u.doubleValue,y},{u.doubleValue,parallel},c.edge,1.8);
        for(NSArray *e in joins[1])runwayLine({num(e,0),y},{num(e,1),parallel},c.edge,1.6);
        if(i<data.links.count)for(NSNumber *u in data.links[i][2])
            runwayLine({u.doubleValue,parallel},{u.doubleValue,num(data.links[i],1)},c.edge,1.4);
        auto r=v.rect({start,y-30,end,y+30});
        r=centered(middle(r),NSWidth(r),std::max(2.6,NSHeight(r)));
        fill(r,c.quiet,.8);
        for(int side:{-1,1})for(int j=1;j<=3;j++){
            double u=(side<0?NSMinX(r):NSMaxX(r))-side*1.5*j;
            line({u,NSMinY(r)+.6},{u,NSMaxY(r)-.6},c.floor,.8);
        }
        NSBezierPath *stripe=[NSBezierPath bezierPath];
        CGFloat dash[]={3.6,4.8};[stripe setLineDash:dash count:2 phase:0];
        [stripe moveToPoint:v({start+122,y})];[stripe lineToPoint:v({end-122,y})];stroke(stripe,c.floor,.8);
    }
    fill(v.rect({data.north,80,data.south,110.43}),c.rail,1);
    fill(v.rect({-159,-27,159,82.8}),c.rail,1);
    fill(v.rect({-99,-159,99,-96}),c.edge,.6);
}
void floorGeometry(const Atlas &data,int level,const Viewport &v,const Palette &c) {
    if(level==island){drawIsland(data,v,c);return;}
    fill(v.frame,c.ground);
    const auto &sheet=data.sheets[level];
    const double k=v.pose.scale;
    // Muted context denotes the building envelope, never a walk surface.
    if(level>=t2){
        for(NSArray *a in data.site[@"t2"])fill(v.footprint(a),c.shell,2);
    }else{
        fill(v.rect({-144,-27,144,82.8}),c.shell,2);
        if(level==2 || level==3)fill(v.rect({data.north,80,data.south,110.43}),c.shell,2);
        if(level<3 && [data.station[@"public"] count]>=2){
            NSArray *y=data.station[@"public"];
            double rear=num(y,0),front=num(y,1),mid=(front+rear)*.5;
            fill(v.rect({-99,rear,99,front}),c.shell,2);
            // station.ticketing_hall(): the paid side and the two stair
            // wells are behind the gate line. Only the 15 m public aisle
            // receives the walkable fill below. Colours match the gates.
            if(level==2){
                fill(v.rect({-39,rear,27,front}),c.solid,1);
                for(int i=0;i<2;i++){
                    auto color=i?c.nankai:c.jr;
                    double y=mid+(i?6.65:-7.73);
                    fill(v.rect({-38.7,i?mid:rear+.3,-7.5,i?front-.3:mid}),tint(color,.09));
                    fill(v.rect({-32.52,y-1.89,-19.86,y+1.89}),tint(color,.35),1);
                    if(k>1.45)for(int j=0;j<7;j++){
                        double x=-31.6+1.8*j;
                        line(v({x,y-1.7}),v({x,y+1.7}),tint(c.ink,.68),.7);
                    }
                }
                line(v({-38.7,mid+.04}),v({-7.5,mid+.04}),tint(c.edge,.7),.9);
                if(k>1.5)for(double x:{-33.55,-25.15,-16.75,-8.49,8.58,16.98})
                    for(double dy:{24.6,16.7,.3,-16.4,-24.75})dot(v({x,mid+dy}),std::min(2.,.5*k),c.edge);
            }
        }
    }
    [NSGraphicsContext saveGraphicsState];
    NSAffineTransform *matrix=[NSAffineTransform transform];
    auto o=v({0,0});matrix.transformStruct={k,0,0,-k,o.x,o.y};[matrix concat];
    [NSGraphicsContext saveGraphicsState];
    castShadow(tint(c.shade,.32),8,4);
    stroke(sheet.outline,tint(c.edge,.72),2.2/k);
    [NSGraphicsContext restoreGraphicsState];
    [c.floor setFill];[sheet.outline fill];
    [sheet.outline addClip];
    // Warm passenger floors, cool service and road areas. The silhouette
    // remains exactly the union of the exported traversable footprints.
    fill(NSMakeRect(-144,-37,288,148),tint(c.gold,.18));
    if(level==2)fill(NSMakeRect(28.8,4,620,72),tint(c.rail,.14));
    if(level>=t2)fill(NSMakeRect(449,-1065,422,235),tint(c.gold,.17));
    // Geometry is cached at the display scale. Small fixtures are culled
    // before building a path to avoid turning a zoomed-out concourse grey.
    NSBezierPath *solid=[NSBezierPath bezierPath];
    for(auto b:sheet.blocks){
        if(std::max(b.width(),b.height())*k<1.5 || !NSIntersectsRect(v.rect(b),v.frame))continue;
        [solid appendBezierPathWithRect:NSMakeRect(b.x,b.y,std::max(.6/k,b.width()),std::max(.6/k,b.height()))];
    }
    [c.solid setFill];[solid fill];
    if(k>=2.4)stroke(solid,tint(c.edge,.64),.54/k);
    [NSGraphicsContext restoreGraphicsState];
    if(level==2 && [data.station[@"gateY"] count]>=2){
        for(int i=0;i<2;i++)for(NSString *side in @[@"gate",@"ticket"]){
            const double x=[data.station[[side stringByAppendingString:@"X"]] doubleValue];
            const double y=num(data.station[[side stringByAppendingString:@"Y"]],i);
            line(v({x,y-4.8}),v({x,y+4.8}),i?c.nankai:c.jr,std::clamp(k,2.,5.));
        }
    }
}
void drawFloor(const Atlas &data,int level,const Viewport &v,const Palette &c,bool mini,
               KIXRelief *relief,CGFloat backing) {
    const auto &rail=data.floors.rail;
    const double k=v.pose.scale;
    const double w=NSWidth(v.frame)/k,h=NSHeight(v.frame)/k;
    auto p=v.pose.center;
    CGRect world=CGRectMake(p.x-w*.5,p.y-h*.5,w,h);
    fill(v.frame,c.ground);
    [NSGraphicsContext saveGraphicsState];
    BOOL rendered=[relief drawInContext:NSGraphicsContext.currentContext.CGContext level:level
                                  world:world rect:v.frame backing:backing];
    [NSGraphicsContext restoreGraphicsState];
    if(!rendered)floorGeometry(data,level,v,c);
    else if(!relief.lightPalette){
        // Older MapTiles use a night palette. Lift the dark floor before
        // drawing wayfinding so line weights and glints are unaffected.
        auto ctx=NSGraphicsContext.currentContext.CGContext;
        CGContextSaveGState(ctx);
        CGContextSetBlendMode(ctx,kCGBlendModeScreen);
        CGContextSetRGBFillColor(ctx,.61,.693,.753,1);
        CGContextFillRect(ctx,v.frame);
        CGContextRestoreGState(ctx);
    }
    if(level==island)return;
    const auto &sheet=data.sheets[level];
    if(level==3 && rail.valid())for(double side:{-1.,1.})for(int i=0;i<2;i++){
        // Main ↔ Midway and Main ↔ Wing Tip are separate services.
        // https://www.kansai-airport.or.jp/faq/651 and /faq/656.
        const double y=rail.trainY[i];
        auto a=v({side*rail.stops[0],y}),b=v({side*rail.stops[i+1],y});
        line(a,b,tint(c.rail,.68),2.2);
        for(NSPoint p:{a,b}){dot(p,3.8,c.rail);dot(p,1.95,c.floor);}
    }
    for(const auto &r:data.floors.ramps)if(r.from==level || r.to==level){
        NSRect box=v.rect(r.bounds());
        if(!NSIntersectsRect(v.frame,box))continue;
        NSPoint a=v(r.a),b=v(r.b);
        if(!r.speed && r.from==r.to){
            if(level==2 && r.z!=r.endZ && distance(a,b)>13 &&
               data.floors.bridgeAt(r.bounds().center(),(r.z+r.endZ)*.5)){
                if(r.z>r.endZ)std::swap(a,b);
                arrow(middle(box),std::atan2(b.x-a.x,a.y-b.y),mini?3.8:5,c.route);
            }
            continue;
        }
        if(r.speed<0)std::swap(a,b);
        const bool walkway=r.z==r.endZ;
        double width=std::clamp(k*r.width,1.7,mini?4.5:6.);
        line(a,b,walkway?tint(c.transfer,.48):c.transfer,width);
        if(distance(a,b)>9 && r.speed!=0 && width>=3.2){
            const auto angle=std::atan2(b.x-a.x,a.y-b.y);
            for(double t=.25;t<.95;t+=.5)
                arrow({std::lerp(a.x,b.x,t),std::lerp(a.y,b.y,t)},angle,std::min(4.,width*.55),c.ink);
        }
    }
    if(k>=.52)for(auto &route:sheet.guides)guidedPath(route,v,c,mini);
}

// One overscanned patch per view, in world metres. AppKit composites the
// large patch in its own backing layer while dragging or magnifying. The
// circular inset uses a small opaque bitmap so the round clip is exact even
// on a print or snapshot context. Neither path rerasterises on yaw changes.
struct Tile {
    Viewport source{};
    double density=1;
    int level=-1;
    CGImageRef raster=nullptr;
    Tile()=default;
    Tile(const Tile &)=delete;
    Tile &operator=(const Tile &)=delete;
    void invalidate(){if(raster)CGImageRelease(raster);raster=nullptr;level=-1;}
    ~Tile(){invalidate();}
    bool prepare(const Viewport &v,int f,CGFloat backing,bool mini,NSRect &rect) {
        double pad=mini?58:std::clamp(.14*NSWidth(v.frame),85.,162.);
        NSSize size={std::ceil(NSWidth(v.frame)+pad*2),std::ceil(NSHeight(v.frame)+pad*2)};
        double ratio=v.pose.scale/source.pose.scale;
        auto delta=v.pose.project(source.pose.center);
        bool fits=std::abs(delta.x)*2+NSWidth(v.frame)+1<=size.width*ratio&&
                  std::abs(delta.y)*2+NSHeight(v.frame)+1<=size.height*ratio;
        bool fresh=level!=f||!NSEqualSizes(size,source.frame.size)||density!=backing||
                   !fits||std::abs(ratio-1)>.10;
        if(fresh){
            invalidate();level=f;density=backing;source={v.pose,{NSZeroPoint,size}};
            delta={};ratio=1;
        }
        auto q=middle(v.frame);
        rect=centered({q.x+delta.x,q.y+delta.y},size.width*ratio,size.height*ratio);
        rect.origin.x=round(rect.origin.x*density)/density;
        rect.origin.y=round(rect.origin.y*density)/density;
        return fresh;
    }
    void inset(const Atlas &atlas,int f,const Viewport &v,const Palette &c,CGFloat backing,KIXRelief *relief) {
        NSRect rect;
        prepare(v,f,backing,true,rect);
        if(!raster){
            size_t w=std::ceil(NSWidth(source.frame)*backing),h=std::ceil(NSHeight(source.frame)*backing);
            auto space=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
            auto bits=CGBitmapContextCreate(nullptr,w,h,8,0,space,
                kCGBitmapByteOrder32Little|CGBitmapInfo(kCGImageAlphaNoneSkipFirst));
            CGColorSpaceRelease(space);
            if(bits){
                [NSGraphicsContext saveGraphicsState];
                NSGraphicsContext.currentContext=[NSGraphicsContext graphicsContextWithCGContext:bits flipped:NO];
                CGContextTranslateCTM(bits,0,h);
                CGContextScaleCTM(bits,backing,-backing);
                drawFloor(atlas,level,source,c,true,relief,backing);
                [NSGraphicsContext restoreGraphicsState];
                raster=CGBitmapContextCreateImage(bits);
                CGContextRelease(bits);
            }
            if(!raster){drawFloor(atlas,level,v,c,true,relief,backing);return;}
        }
        auto ctx=NSGraphicsContext.currentContext.CGContext;
        CGContextSaveGState(ctx);
        CGContextTranslateCTM(ctx,NSMinX(rect),NSMaxY(rect));
        CGContextScaleCTM(ctx,1,-1);
        CGContextSetInterpolationQuality(ctx,source.pose.scale==v.pose.scale?kCGInterpolationNone:kCGInterpolationLow);
        CGContextSetBlendMode(ctx,kCGBlendModeNormal);
        CGContextSetAlpha(ctx,c.opacity(.80));
        CGContextDrawImage(ctx,{CGPointZero,rect.size},raster);
        CGContextRestoreGState(ctx);
    }
};
#if !KIX_FIRST_PERSON_ONLY
// Decode the user's 8 x 11 NASA WebP once, away from the render loop. A
// lazy CGImage crop can decode the source again on the first step of every
// pose. Materialise just the idle pose and the two walking strips instead.
NSArray *readCharacter(NSURL *url) {
    auto source=CGImageSourceCreateWithURL((__bridge CFURLRef)url,nullptr);
    if(!source)return nil;
    NSDictionary *info=CFBridgingRelease(CGImageSourceCopyPropertiesAtIndex(source,0,nullptr));
    bool valid=[info[(__bridge NSString *)kCGImagePropertyPixelWidth] integerValue]==192*8&&
               [info[(__bridge NSString *)kCGImagePropertyPixelHeight] integerValue]==208*11;
    NSDictionary *options=@{(__bridge NSString *)kCGImageSourceShouldCacheImmediately:@YES};
    auto sheet=valid?CGImageSourceCreateImageAtIndex(source,0,(__bridge CFDictionaryRef)options):nullptr;
    CFRelease(source);
    if(!sheet)return nil;
    auto space=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    auto strip=CGBitmapContextCreate(nullptr,96*8,104*3,8,0,space,
        kCGBitmapByteOrder32Little|CGBitmapInfo(kCGImageAlphaPremultipliedFirst));
    CGColorSpaceRelease(space);
    if(!strip){CGImageRelease(sheet);return nil;}
    // ImageIO can defer WebP decoding even with ShouldCacheImmediately.
    // One draw before cropping guarantees one decode for all 17 cells.
    CGContextSetInterpolationQuality(strip,kCGInterpolationHigh);
    CGContextDrawImage(strip,CGRectMake(0,-104*8,96*8,104*11),sheet);
    CGImageRelease(sheet);
    auto pixels=CGBitmapContextCreateImage(strip);
    CGContextRelease(strip);
    if(!pixels)return nil;
    auto result=[NSMutableArray arrayWithCapacity:17];
    for(int i=0;i<17;i++){
        int cell=i?7+i:0;
        auto part=CGImageCreateWithImageInRect(pixels,CGRectMake(cell%8*96,cell/8*104,96,104));
        if(!part)break;
        [result addObject:CFBridgingRelease(part)];
    }
    CGImageRelease(pixels);
    return result.count==17?result.copy:nil;
}
NSArray *nasaFrames(NSView *observer=nil){
    // Called on the main thread by both views. Nothing is retained by the
    // loader while a panel is closed, and an older bundle still has an arrow.
    static dispatch_once_t once;
    static NSArray *frames=nil;
    static NSHashTable<NSView *> *waiting=nil;
    dispatch_once(&once,^{
        NSURL *url=[NSBundle.mainBundle URLForResource:@"NASA" withExtension:@"webp"];
        if(!url)return;
        waiting=[NSHashTable weakObjectsHashTable];
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED,0),^{ @autoreleasepool {
            NSArray *images=readCharacter(url);
            dispatch_async(dispatch_get_main_queue(),^{
                frames=images;
                for(NSView *v in waiting)v.needsDisplay=YES;
                waiting=nil;
            });
        }});
    });
    if(observer)[waiting addObject:observer];
    return frames;
}
#endif
// Compass and beacons stay at physical point sizes over any tile scale.
void position(NSPoint p,double yaw,NSColor *blue,bool mini,[[maybe_unused]] int frame,[[maybe_unused]] bool avatar) {
    CGFloat radius=mini?54:67;
    auto cone=[NSBezierPath bezierPath];
    double a=yaw*180/M_PI-90;
    [cone moveToPoint:p];[cone appendBezierPathWithArcWithCenter:p radius:radius startAngle:a-34 endAngle:a+34];
    [cone closePath];[NSGraphicsContext saveGraphicsState];[cone addClip];
    NSGradient *glow=[[NSGradient alloc] initWithStartingColor:tint(blue,.49) endingColor:tint(blue,.015)];
    [glow drawFromCenter:p radius:5 toCenter:p radius:radius options:NSGradientDrawsBeforeStartingLocation];
    [NSGraphicsContext restoreGraphicsState];
    NSPoint tip=p;
    CGFloat size=mini?12.5:16;
#if !KIX_FIRST_PERSON_ONLY
    NSArray *frames=avatar?nasaFrames():nil;
    if(frames.count){
        double d=mini?18:22;
        [NSGraphicsContext saveGraphicsState];castShadow(glass::ice(.44),6,1.5);
        dot(p,d,tint(NSColor.whiteColor,.97));
        ring(p,d+.4,glass::ice(),1.5);
        ring(p,d-1.4,rgb(0xB9EBFF),1.4);
        [NSGraphicsContext restoreGraphicsState];
        auto artwork=(__bridge CGImageRef)frames[frame];
        auto ctx=NSGraphicsContext.currentContext.CGContext;
        double h=d*1.97,w=h*192/208;
        CGContextSaveGState(ctx);
        CGContextTranslateCTM(ctx,p.x-w*.5,p.y+h*.5);
        CGContextScaleCTM(ctx,1,-1);
        CGContextSetInterpolationQuality(ctx,kCGInterpolationLow);
        CGContextDrawImage(ctx,CGRectMake(0,0,w,h),artwork);
        CGContextRestoreGState(ctx);
        tip={p.x+(d+5)*sin(yaw),p.y-(d+5)*cos(yaw)};
        size=8.4;
    }
#endif
    [NSGraphicsContext saveGraphicsState];castShadow(glass::ice(.5),5,1);
    arrow(tip,yaw,size+3.2,glass::ice());
    [NSGraphicsContext restoreGraphicsState];
    arrow(tip,yaw,size+1.65,rgb(0x7DDEFF));arrow(tip,yaw,size,NSColor.whiteColor);
}
NSBezierPath *diamond(NSPoint p,double r) {
    auto shape=[NSBezierPath bezierPath];
    [shape moveToPoint:{p.x,p.y-r}];[shape lineToPoint:{p.x+.84*r,p.y}];
    [shape lineToPoint:{p.x,p.y+r}];[shape lineToPoint:{p.x-.84*r,p.y}];
    [shape closePath];return shape;
}
// Small, immutable labels and beacons travel across the screen as a unit.
// AppKit caches at the effective backing scale. Snap only the draw origin,
// leaving hit testing, routes and the registered floor in metre coordinates.
void stamp(NSArray *key,NSRect r,BOOL (^draw)(NSRect)){
    static NSCache<NSArray *,NSImage *> *cache=[](){
        auto c=[NSCache new];c.countLimit=320;c.totalCostLimit=6*1024*1024;return c;
    }();
    NSImage *image=[cache objectForKey:key];
    if(!image){
        image=[NSImage imageWithSize:r.size flipped:YES drawingHandler:draw];
        image.cacheMode=NSImageCacheAlways;
        [cache setObject:image forKey:key cost:ceil(NSWidth(r)*NSHeight(r)*16)];
    }
    auto t=CGContextGetCTM(NSGraphicsContext.currentContext.CGContext);
    if(t.a&&t.d&&!t.b&&!t.c){
        r.origin.x=(round(t.a*r.origin.x+t.tx)-t.tx)/t.a;
        r.origin.y=(round(t.d*r.origin.y+t.ty)-t.ty)/t.d;
    }
    [image drawInRect:r fromRect:NSZeroRect operation:NSCompositingOperationSourceOver fraction:1 respectFlipped:YES hints:nil];
}
void drawBeacon(NSPoint p,const Palette &c,bool mini,bool hot,size_t count){
    double d=mini?4.4:hot?11.5:count>1?10.5:8.0;
    auto base=NSMakePoint(p.x,p.y+(mini?3:10));
    if(!mini){
        [NSGraphicsContext saveGraphicsState];castShadow(tint(c.anchor,.30),hot?7:4,1);
        auto halo=[NSBezierPath bezierPathWithOvalInRect:centered(base,hot?24:16,hot?9:5.7)];
        [tint(c.paper,.54) setFill];[halo fill];stroke(halo,tint(c.anchor,.78),1);
        [NSGraphicsContext restoreGraphicsState];
        line(p,base,tint(c.anchor,.92),1.2);
    }
    auto shape=diamond(p,d);
    [NSGraphicsContext saveGraphicsState];
    castShadow(tint(c.anchor,.45),mini?2:3,1.5);
    [c.paper setFill];[shape fill];
    [NSGraphicsContext restoreGraphicsState];
    auto gem=[[NSGradient alloc]initWithStartingColor:rgb(hot?0x5BD6FF:0x67CAFA)
                                        endingColor:rgb(hot?0x004EA8:0x0065B2)];
    [gem drawInBezierPath:shape angle:90];
    stroke(shape,c.paper,mini?1.2:1.65);
    stroke(diamond(p,d+(mini?.6:.8)),tint(c.anchor,.78),mini?.65:.9);
    if(!mini&&count>1){
        [tint(c.paper,.93) setFill];[diamond(p,d-1.6) fill];
        text([NSString stringWithFormat:@"%zu",count],centered(p,19,14),count>=10?9:11,NSFontWeightBold,c.ink);
    }else {
        [c.paper setFill];[diamond(p,d*.41) fill];
    }
    if(hot){ring(p,16,tint(c.anchor,.7),1);ring(p,19,tint(c.anchor,.3),1);}
}
void beacon(NSPoint p,const Palette &c,bool mini,bool hot,size_t count){
    CGFloat side=mini?20:hot?62:46;
    Palette colors=c;
    stamp(@[@(mini),@(hot),@(count),c.ink],centered(p,side,side),^BOOL(NSRect box){
        drawBeacon(middle(box),colors,mini,hot,count);return YES;
    });
}
void lettering(NSString *string,NSRect r,CGFloat size,NSFontWeight weight,NSColor *color,NSTextAlignment align=NSTextAlignmentCenter){
    if(!string.length)return;
    NSArray *key=@[string,@(NSWidth(r)),@(NSHeight(r)),@(size),@(weight),color,@(align)];
    stamp(key,NSInsetRect(r,-6,-6),^BOOL(NSRect box){
        text(string,NSInsetRect(box,6,6),size,weight,color,align,true);
        return YES;
    });
}
enum class Action { jump,cluster,floor,fit,here,plus,minus,region };
struct Target {
    Action action;
    NSInteger index;
    NSRect rect;
    NSString *label;
    std::vector<NSInteger> members{};
    bool operator==(const Target &b) const {
        return b.action==action&&b.index==index&&b.members==members&&NSEqualRects(rect,b.rect);
    }
    bool matches(Action a,NSInteger i) const{return a==action&&i==index;}
};
struct Group {
    NSPoint p;
    std::vector<NSInteger> members;
};
struct Layout {
    NSRect frame;
    bool mini;
    std::vector<NSRect> used;
    bool fits(NSRect r,double pad=0) const {
        if(!NSContainsRect(frame,r))return false;
        if(mini){
            double dx=std::abs(NSMidX(r)-NSMidX(frame))+NSWidth(r)*.5;
            double dy=std::abs(NSMidY(r)-NSMidY(frame))+NSHeight(r)*.5;
            if(std::hypot(dx,dy)>NSWidth(frame)*.5-2)return false;
        }
        for(auto b:used)if(NSIntersectsRect(b,NSInsetRect(r,-pad,-pad)))return false;
        return true;
    }
    bool take(NSRect r,double pad=2){
        if(!fits(r,pad))return false;
        used.push_back(r);return true;
    }
};
// A displaced marker can originate behind a floor switch or another pin.
// Clip the leader against occupied areas. Never draw a second actionable dot
// on top of a control. The last reservation is the new marker or tooltip.
void leader(NSPoint from,NSPoint to,const Layout &layout,const Palette &c,bool endpoint) {
    auto ctx=NSGraphicsContext.currentContext.CGContext;
    NSRect clip=NSInsetRect(NSMakeRect(std::min(from.x,to.x),std::min(from.y,to.y),
              std::abs(to.x-from.x),std::abs(to.y-from.y)),-3,-3);
    CGContextSaveGState(ctx);
    CGContextClipToRect(ctx,clip);
    for(size_t i=0;i+1<layout.used.size();++i){
        auto b=NSInsetRect(layout.used[i],-1,-1);
        if(!NSIntersectsRect(clip,b))continue;
        CGContextBeginPath(ctx);CGContextAddRect(ctx,clip);CGContextAddRect(ctx,b);CGContextEOClip(ctx);
    }
    line(from,to,tint(c.anchor,.61),1);
    if(endpoint)dot(from,2,c.anchor);
    CGContextRestoreGState(ctx);
}
// Reserve a single tooltip before placing any names. Try directly above
// the diamond first, then the nearest free pocket among neighbouring pins.
NSRect callout(Layout &layout,NSPoint p,double width,double height) {
    auto f=layout.frame;
    if(width>NSWidth(f)||height>NSHeight(f))return NSZeroRect;
    double x0=NSMinX(f)+width*.5,x1=NSMaxX(f)-width*.5;
    double y0=NSMinY(f)+height*.5,y1=NSMaxY(f)-height*.5;
    NSRect best=NSZeroRect;
    double score=INFINITY;
    auto consider=[&](double x,double y){
        NSPoint q={std::clamp(x,x0,x1),std::clamp(y,y0,y1)};
        double d=distance(q,p)+(q.y>p.y?8:0);
        if(d>=score)return;
        NSRect r=centered(q,width,height);
        if(layout.fits(r,3)){score=d;best=r;}
    };
    for(double i:{-1.,1.}){
        for(double shift:{0.,.24,-.24,.44,-.44})consider(p.x+shift*width,p.y+i*(height*.5+23));
        consider(p.x+i*(width*.5+22),p.y);
    }
    if(NSIsEmptyRect(best)){
        // At a dense junction the closest legal position may have both
        // axes offset. Only the active pin pays for this second pass.
        for(double y=y0;y<=y1+8;y+=8)for(double x=x0;x<=x1+10;x+=10)consider(x,y);
    }
    if(!NSIsEmptyRect(best))layout.used.push_back(best);
    return best;
}
// Translucent map controls sit over the terrain. Their edges and colours
// are drawn in points, independent of the map scale and display density.
void surface(NSRect box,double radius,const Palette &c,bool active,bool hot,bool prompt=false) {
    auto shape=[NSBezierPath bezierPathWithRoundedRect:box xRadius:radius yRadius:radius];
    CGFloat a=c.opacity(prompt?.95:hot?.94:active?.90:.78);
    [NSGraphicsContext saveGraphicsState];castShadow(tint(c.shade,hot?.24:.16),6,2);
    [tint(active?rgb(0xBAE9FF):c.paper,a) setFill];[shape fill];
    [NSGraphicsContext restoreGraphicsState];
    NSColor *sky=active?rgb(0x59BEFF):rgb(0xD6EDFF);
    auto wash=[[NSGradient alloc]initWithStartingColor:tint(c.paper,.42)
                                           endingColor:tint(sky,active?.35:.23)];
    [wash drawInBezierPath:shape angle:90];
    stroke(shape,c.contrast||active||hot?tint(c.anchor,active?1:.74):tint(c.paper,.92),active?1.5:1);
}
void compass(NSRect r,const Palette &c,bool mini) {
    NSPoint p=mini?middle(r):NSMakePoint(NSMinX(r)+36,NSMaxY(r)-42);
    CGFloat radius=mini?NSWidth(r)*.5-5:17;
    auto dial=[=](double a,double length){return NSMakePoint(p.x+sin(a)*length,p.y-cos(a)*length);};
    if(!mini)surface(centered(p,44,44),22,c,false,false);
    if(mini)ring(p,radius+3,tint(c.paper,.76),1);
    int steps=mini?72:24;
    for(int i=0;i<steps;++i){
        double a=northAngle+i*2*M_PI/steps;
        bool major=i%(steps/4)==0;
        auto tail=dial(a,radius-(major?6:i%3==0?4:2));
        auto tip=dial(a,radius);
        if(mini)line(tail,tip,tint(c.paper,major?.75:.46),major?2.6:1.6);
        line(tail,tip,tint(i?c.ink:c.anchor,major?.96:c.contrast?.86:.57),major?1.45:.75);
    }
    auto north=dial(northAngle,mini?radius-16:12);
    if(mini)lettering(@"N",centered(north,16,15),10.5,NSFontWeightBold,c.ink);
    else{
        arrow(dial(northAngle,5),northAngle,8,c.anchor);
        arrow(dial(northAngle,-5),northAngle+M_PI,8,tint(c.quiet,.45));
        lettering(@"N",centered(dial(northAngle,30),15,15),10.5,NSFontWeightBold,c.ink);
    }
}
void ruler(NSRect r,CGFloat k,const Palette &c){
    double step=1;
    for(double value:{.5,1.,2.,5.,10.,20.,50.,100.,200.,500.,1000.,2000.,5000.})
        if(value*k<83)step=value;
    double x=NSMinX(r)+75,y=NSMaxY(r)-27;
    auto label=step>=1000?[NSString stringWithFormat:@"%g km",step*.001]:[NSString stringWithFormat:@"%g m",step];
    [NSGraphicsContext saveGraphicsState];castShadow(c.paper,2);
    line({x,y},{x+k*step,y},c.ink,1.25);
    for(double t:{0.,.5,1.})line({x+k*step*t,y},{x+k*step*t,y-(t==.5?2.5:4.)},c.ink,1);
    lettering(label,NSMakeRect(x,y-21,89,16),10.5,NSFontWeightSemibold,c.ink,NSTextAlignmentLeft);
    [NSGraphicsContext restoreGraphicsState];
}
void annotate(const Landmark &m,NSPoint p,CGFloat scale,Layout &layout,const Palette &c){
    if(!NSPointInRect(p,layout.frame))return;
    bool mini=layout.mini;
    bool gate=m.kind==LabelType::gate,desk=m.kind==LabelType::checkin||m.kind==LabelType::door;
    bool operatorGate=m.kind==LabelType::jr||m.kind==LabelType::nankai;
    bool transfer=m.kind==LabelType::ramp||m.kind==LabelType::lift;
    if(mini&&!gate&&!desk&&!operatorGate&&!transfer)return;
    if((gate&&scale<1.05)||(desk&&scale<1.0)||(transfer&&scale<(mini?3.1:2.35))||
       (m.kind==LabelType::retail&&scale<3.4)||(m.kind==LabelType::room&&scale<1.15))return;
    auto color=m.kind==LabelType::jr?c.jr:m.kind==LabelType::nankai?c.nankai:
               transfer?c.gold:m.kind==LabelType::rail?c.rail:c.ink;
    NSString *name=m.name;
    if(operatorGate){
        if(m.p.x>0&&mini)return;
        if(mini)name=m.kind==LabelType::jr?@"JR":@"南海";
        if(!mini&&scale<1.1&&m.p.x>0)return;
    }
    double size=mini?9.6:gate||desk?11:11.6;
    double width=ceil(measure(name,size,NSFontWeightSemibold).width)+6,h=mini?13:17;
    if(operatorGate)p.x+=(m.p.x<0?-1:1)*(width*.5+8);
    if(m.kind==LabelType::rail)p.y-=21;
    auto b=centered(p,width,h);
    if(!layout.take(b,mini?3:6))return;
    if(desk||transfer)fill(b,tint(c.paper,c.opacity(transfer?.86:.79)),4);
    lettering(name,b,size,NSFontWeightSemibold,color);
}
} // namespace

@interface KIXPlanAXButton : NSAccessibilityElement
@property(nonatomic) NSRect localRect;
@property(nonatomic,copy) BOOL (^trigger)(void);
@end
@implementation KIXPlanAXButton
- (NSRect)accessibilityFrame {
    NSView *parent=self.accessibilityParent;
    return parent.window?NSAccessibilityFrameInView(parent,self.localRect):NSZeroRect;
}
- (NSPoint)accessibilityActivationPoint {return middle(self.accessibilityFrame);}
- (BOOL)accessibilityPerformPress{return self.accessibilityEnabled&&self.trigger&&self.trigger();}
@end
@interface KIXPlanHeading : NSView
- (void)setAvatarEnabled:(BOOL)enabled;
- (void)showAt:(NSPoint)p yaw:(double)yaw inRect:(NSRect)clip color:(NSColor *)color mini:(BOOL)mini step:(int)step;
@end
@implementation KIXPlanHeading {
    NSPoint _point;
    NSColor *_blue;
    double _yaw;
    BOOL _mini,_avatarEnabled;
    int _step;
}
- (BOOL)isFlipped{return YES;}
- (BOOL)isAccessibilityElement{return NO;}
- (NSView *)hitTest:(NSPoint)p{return nil;}
- (void)showAt:(NSPoint)p yaw:(double)yaw inRect:(NSRect)clip color:(NSColor *)color mini:(BOOL)mini step:(int)step {
    CGFloat edge=mini?114:140;
    auto box=NSIntersectionRect(NSIntegralRect(centered(p,edge,edge)),clip);
    self.hidden=NSIsEmptyRect(box);
    if(self.hidden)return;
    NSPoint local={p.x-box.origin.x,p.y-box.origin.y};
    bool repaint=_step!=step||_yaw!=yaw||_blue!=color||!NSEqualPoints(local,_point)||!NSEqualSizes(self.frame.size,box.size);
    if(!NSEqualRects(self.frame,box))self.frame=box;
    _step=step;_point=local;_blue=color;_mini=mini;_yaw=yaw;
    if(repaint)self.needsDisplay=YES;
}
- (void)setAvatarEnabled:(BOOL)enabled {
#if !KIX_FIRST_PERSON_ONLY
    if(_avatarEnabled==enabled)return;
    _avatarEnabled=enabled;
    if(enabled)nasaFrames(self);
    self.needsDisplay=YES;
#endif
}
- (void)drawRect:(NSRect)dirty {position(_point,_yaw,_blue,_mini,_step,_avatarEnabled);}
@end

// Passive drawing layers leave all pointer and accessibility events to the map.
@interface KIXPlanLayerView : NSView
@property(nonatomic,copy) void (^paint)(void);
@end
@implementation KIXPlanLayerView
- (BOOL)isFlipped{return YES;}
- (BOOL)isAccessibilityElement{return NO;}
- (NSView *)hitTest:(NSPoint)p{return nil;}
- (void)drawRect:(NSRect)dirty {if(self.paint)self.paint();}
@end

@interface KIXPlanCanvas : NSView
- (instancetype)initWithFrame:(NSRect)frame scene:(NSDictionary *)scene compact:(BOOL)mini jump:(void (^)(NSInteger))jump;
- (const Atlas &)atlas;
- (void)receive:(Position)at;
- (void)setAvatarEnabled:(BOOL)enabled;
- (void)setTrainDestination:(NSInteger)destination offset:(double)offset;
- (void)setTileDirectory:(NSURL *)url;
- (void)follow;
- (void)selectLevel:(int)level;
- (void)locate:(NSInteger)index;
- (BOOL)handleMapKey:(NSEvent *)event;
@property(nonatomic,readonly) KIXPlanLayerView *terrain;
@property(nonatomic,readonly) int level;
@property(nonatomic,readonly) int currentLevel;
@property(nonatomic,readonly) BOOL following;
@property(nonatomic,copy) void (^openMap)(void);
@end

@implementation KIXPlanCanvas {
    std::unique_ptr<Atlas> _data;
    std::unique_ptr<Palette> _colors;
    KIXRelief *_relief;
    KIXPlanHeading *_heading;
    KIXPlanLayerView *_controls;
    int _controlLevel;
    BOOL _controlFollow;
    Tile _tile;
    BOOL _mini,_dragging,_fit,_ready,_pressed,_knownTrain,_avatarEnabled;
    int _branch,_destination,_motion,_step;
    double _offset;
#if !KIX_FIRST_PERSON_ONLY
    double _stride,_lastSample;
#endif
    Position _at;
    Projection _manual;
    NSPoint _down,_last;
    std::vector<Target> _targets;
    std::vector<NSInteger> _expanded;
    void (^_jump)(NSInteger);
    NSInteger _focus;
    Target _pressedTarget,_hover;
    BOOL _hovering,_announceFocus;
    NSTrackingArea *_tracking;
    NSDictionary<NSString *,NSImage *> *_symbols;
    NSArray<KIXPlanAXButton *> *_axItems;
}
- (BOOL)isFlipped{return YES;}
- (const Atlas &)atlas{return *_data;}
- (instancetype)initWithFrame:(NSRect)frame scene:(NSDictionary *)scene compact:(BOOL)mini jump:(void (^)(NSInteger))jump {
    if(!(self=[super initWithFrame:frame]))return nil;
    _mini=mini;if(!mini)_jump=[jump copy];
    _data=std::make_unique<Atlas>(scene);
    _colors=std::make_unique<Palette>();
    _following=YES;_focus=-1;_branch=-1;_destination=-1;
    [NSWorkspace.sharedWorkspace.notificationCenter addObserver:self selector:@selector(displayChanged:)
        name:NSWorkspaceAccessibilityDisplayOptionsDidChangeNotification object:nil];
    self.wantsLayer=YES;self.clipsToBounds=YES;
    _heading=[[KIXPlanHeading alloc]initWithFrame:NSZeroRect];
    _heading.wantsLayer=YES;_heading.clipsToBounds=YES;[self addSubview:_heading];
    _controls=[[KIXPlanLayerView alloc]initWithFrame:self.bounds];
    _controls.wantsLayer=YES;_controls.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
    __weak KIXPlanCanvas *owner=self;
    _controls.paint=^{[owner drawControls];};
    [self addSubview:_controls];
    if(!mini){
        _terrain=[[KIXPlanLayerView alloc]initWithFrame:self.bounds];
        _terrain.wantsLayer=YES;_terrain.alphaValue=_colors->opacity(.90);
        _terrain.layerContentsRedrawPolicy=NSViewLayerContentsRedrawOnSetNeedsDisplay;
        _terrain.layerContentsPlacement=NSViewLayerContentsPlacementScaleAxesIndependently;
        _terrain.paint=^{[owner drawTerrain];};
        NSMutableDictionary *icons=[NSMutableDictionary dictionary];
        for(NSString *key in @[@"location.fill",@"viewfinder",@"plus",@"minus",@"chevron.left",@"chevron.right"]){
            NSImage *i=[NSImage imageWithSystemSymbolName:key accessibilityDescription:nil];
            if(i)icons[key]=i;
        }
        _symbols=icons.copy;
    }
    [self setTileDirectory:nil];
    self.accessibilityLabel=mini?@"展开机场地图 · Open airport map":@"机场导览图 · Airport map";
    self.accessibilityHelp=mini?@"点击展开 · Click to open":@"方向键选择，Shift 左右逐点浏览，回车传送，方括号换层，加减键缩放 · Arrows to select, Shift-arrows to cycle, Return to travel, brackets to change floors, plus and minus to zoom";
    NSArray *a=[scene[@"spots"] firstObject];
    [self receive:{point(a,2),num(a,4),num(a,5)*M_PI/180}];
    return self;
}
- (void)setAvatarEnabled:(BOOL)enabled {
#if !KIX_FIRST_PERSON_ONLY
    if(_avatarEnabled==enabled)return;
    _avatarEnabled=enabled;_step=0;_stride=0;
    [_heading setAvatarEnabled:enabled];
    [self invalidatePlan];
#endif
}
- (void)setTileDirectory:(NSURL *)url {
    __weak KIXPlanCanvas *owner=self;
    _relief=[[KIXRelief alloc]initWithDirectory:url invalidate:^{[owner tileImagesChanged];}];
    [self tileImagesChanged];
}
- (void)tileImagesChanged {
    _tile.invalidate();
    if(_mini)self.needsDisplay=YES;
    else [self syncTerrain];
}
- (void)syncTerrain {
    if(!_ready||_mini||NSIsEmptyRect(self.bounds))return;
    NSRect frame;
    bool refresh=_tile.prepare({[self projection],self.bounds},_level,
        std::max(1.,self.window.backingScaleFactor),false,frame);
    if(!NSEqualRects(_terrain.frame,frame))_terrain.frame=frame;
    if(refresh)_terrain.needsDisplay=YES;
}
- (void)drawTerrain {
    if(!_ready||_tile.level<0||NSIsEmptyRect(_terrain.bounds))return;
    auto p=_tile.source.pose;
    p.scale*=NSWidth(_terrain.bounds)/NSWidth(_tile.source.frame);
    drawFloor(*_data,_tile.level,{p,_terrain.bounds},*_colors,false,_relief,_tile.density);
}
- (void)displayChanged:(NSNotification *)notification {
    _colors=std::make_unique<Palette>();
    _terrain.alphaValue=_colors->opacity(.90);
    _controls.needsDisplay=YES;self.needsDisplay=YES;
    [self syncHeading];[self tileImagesChanged];
}
- (void)viewDidChangeEffectiveAppearance {
    [super viewDidChangeEffectiveAppearance];
    [self displayChanged:nil];
}
- (void)viewDidChangeBackingProperties {[super viewDidChangeBackingProperties];[self tileImagesChanged];}
- (void)layout {[super layout];[self syncHeading];}
- (void)setFrameSize:(NSSize)size {
    if(NSEqualSizes(size,self.frame.size))return;
    [super setFrameSize:size];
    if(_ready)[self invalidatePlan];
}
- (void)setTrainDestination:(NSInteger)d offset:(double)offset {
    if(d<0||d>2)d=-1;
    if(!std::isfinite(offset)||d<0)offset=0;
    if(_knownTrain&&d==_destination&&offset==_offset)return;
    _knownTrain=YES;_destination=int(d);_offset=offset;
    _branch=d<0?-1:_data->floors.rail.branch(_at);
    [self syncHeading];self.needsDisplay=YES;
}
- (Projection)fitProjection {
    Box b=_data->sheets[_level].extent;
    double pad=_mini?16:58;
    double scale=std::min((NSWidth(self.bounds)-pad*2)/std::max(1.,b.width()),
                          (NSHeight(self.bounds)-pad*2)/std::max(1.,b.height()));
    return {b.center(),std::max(.001,scale)};
}
- (Projection)projection {
    if(_fit||(_following&&_level==island))return [self fitProjection];
    if(!_following)return _manual;
    XY center=_at.p;
    double span=_mini?75:159;
    auto smooth=[](double t){t=std::clamp(t,0.,1.);return t*t*(3-2*t);};
    if(_level==1){
        // The 1F satellite bus lounges only span a few dozen metres.
        // Use their exported door centres, not a fixed wing coordinate.
        double nearest=INFINITY;
        for(auto gate:_data->busGates)nearest=std::min(nearest,center.distance(gate));
        span=std::lerp(span,_mini?52.:87.,smooth((43.-nearest)/19.));
    }
    if(_level==4)span=_mini?87:183;
    if(_level==2){
        double station=smooth((-center.y-45)/72)*smooth((center.y+216)/62);
        if(!_mini)span=std::lerp(span,252.,station);
        if(!_mini)center.y+=station*std::clamp(-center.y-103.,0.,38.);
        if(_data->floors.bridgeAt(_at.p,_at.z)){
            double t=smooth((80.-center.y)/39.);
            span=std::lerp(span,_mini?109.:137.,t);
            if(!_mini)center.y+=t*31.;
        }
    }
    if(_level==3)span=std::lerp(span,_mini?58.:120.,smooth((25.-center.y)/15));
    if(_level==2||_level==3){
        double wing=smooth((center.y-65.)/25.);
        span=std::lerp(span,_mini?66.:117.,wing);
    }
    if(_level==t2)span=_mini?88:186;
    if(_level==mezzanine)span=_mini?55:104;
    return {center,std::max(.1,NSHeight(self.bounds)/span)};
}
- (void)syncHeading {
    if(_ready&&!_mini){
        [self syncTerrain];
        if(_controlLevel!=_level||_controlFollow!=_following){
            _controlLevel=_level;_controlFollow=_following;
            _controls.needsDisplay=YES;
        }
    }
    if(!_ready||(_level!=island&&_currentLevel!=_level)){_heading.hidden=YES;return;}
    auto p=Viewport{[self projection],self.bounds}(_at.p);
    if(!NSPointInRect(p,self.bounds)){_heading.hidden=YES;return;}
    [_heading showAt:p yaw:_at.yaw inRect:self.bounds color:_colors->blue mini:_mini step:_step];
}
- (void)receive:(Position)at {
    if(!std::isfinite(at.p.x)||!std::isfinite(at.p.y)||!std::isfinite(at.z)||!std::isfinite(at.yaw))return;
#if !KIX_FIRST_PERSON_ONLY
    double now=CACurrentMediaTime(),delta=now-_lastSample;
    _lastSample=now;
#endif
    bool still=_ready&&at.p.x==_at.p.x&&at.p.y==_at.p.y&&at.z==_at.z;
    if(still&&at.yaw==_at.yaw&&!_step)return;
    int previousBranch=_branch;
    if(!still){
        int previousLevel=_level;
        _currentLevel=_data->floors.level(at);
        _branch=_knownTrain&&_destination<0?-1:_data->floors.rail.branch(at);
        if(_branch<0||_branch!=previousBranch)_motion=0;
        else if(std::abs(at.p.x-_at.p.x)>.001)_motion=at.p.x>_at.p.x?1:-1;
        if(_following)_level=_currentLevel;
        if(previousLevel!=_level){_targets.clear();_axItems=nil;_hovering=NO;}
    }
#if !KIX_FIRST_PERSON_ONLY
    double x=at.p.x-_at.p.x,y=at.p.y-_at.p.y;
    // Match World::tick's belt velocity. Standing on an escalator must not
    // cycle the legs. Only the pose advances, never the map anchor itself.
    if(_avatarEnabled&&!still&&delta>0&&delta<.25)for(const auto &r:_data->floors.ramps){
        if(!r.speed||!r.onSurface(_at)||!r.covers(at.p))continue;
        x-=r.axis.x*r.speed*delta;y-=r.axis.y*r.speed*delta;
        if(std::hypot(x,y)<.009+.14*std::abs(r.speed)*delta)x=y=0;
        break;
    }
    double d=std::hypot(x,y);
    if(_avatarEnabled&&_ready&&_branch<0&&d>.001&&d<1.4&&!NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion){
        _stride=std::fmod(_stride+d,1.44);
        double lateral=std::abs(x)>.12*d?x/d:std::sin(at.yaw);
        bool right=std::abs(lateral)>.04?lateral>0:_step<9;
        _step=(right?1:9)+(int((_stride+1e-8)/.18)%8);
    }else _step=0;
#endif
    _at=at;_ready=YES;[self syncHeading];
    if(!still)self.needsDisplay=YES;
}
- (void)invalidatePlan {
    if(_hovering)_controls.needsDisplay=YES;
    _expanded.clear();_targets.clear();_axItems=nil;_hovering=NO;[self syncHeading];self.needsDisplay=YES;
}
- (void)follow {
    _following=YES;_focus=-1;_fit=NO;_level=_currentLevel;[self invalidatePlan];
}
- (void)fit {_following=NO;_focus=-1;_fit=YES;[self invalidatePlan];}
- (int)floorCount {
    if(!_data->hasT2)return 5;
    return !_data->sheets[mezzanine].walk.empty()||_data->index(@"t2Border")>=0?7:6;
}
- (void)selectLevel:(int)level {
    if(level<0||level>=[self floorCount])return;
    _level=level;
    if(level==2||level==3){
        _focus=-1;_following=NO;_fit=NO;
        _manual={{0,level==2?-45.:49.},std::max(.1,std::min((NSWidth(self.bounds)-95)/377.,(NSHeight(self.bounds)-94)/(level==2?335.:152.)))};
        [self invalidatePlan];
    }else [self fit];
}
- (void)locate:(NSInteger)index {
    if(index<0||index>=(NSInteger)_data->spots.size())return;
    const Spot &s=_data->spots[index];
    _level=s.level;_focus=index;_following=NO;_fit=_level==island;
    _announceFocus=YES;
    _manual={s.p,NSHeight(self.bounds)/102.};
    [self invalidatePlan];
}
- (void)applyProjection:(Projection)p {
    auto fit=[self fitProjection];_following=NO;_focus=-1;_fit=p.scale<=fit.scale+.00001;
    if(!_fit){
        auto b=_data->sheets[_level].extent;
        p.center.x=std::clamp(p.center.x,b.x,b.u);p.center.y=std::clamp(p.center.y,b.y,b.v);_manual=p;
    }
    [self invalidatePlan];
}
- (void)zoom:(double)factor at:(NSPoint)p {
    auto projection=[self projection];auto mid=middle(self.bounds);double low=[self fitProjection].scale;
    projection.zoom(std::clamp(projection.scale*factor,low,std::max(low,_level==island?1.:35.)),{p.x-mid.x,p.y-mid.y});
    [self applyProjection:projection];
}
- (void)panX:(double)x y:(double)y {
    auto p=[self projection];p.center.x-=x/p.scale;p.center.y+=y/p.scale;[self applyProjection:p];
}
- (BOOL)hot:(Action)action index:(NSInteger)i {
    return (_hovering&&_hover.matches(action,i))||(action==Action::jump&&_focus==i&&!_hovering);
}
- (void)buttons:(Layout *)layout colors:(const Palette &)c {
    double x=18;
    for(int i=0;i<[self floorCount];++i){
        NSString *title=levelName(i);
        double w=i>=t2?61:i==island?53:42;
        if(i==t2)x+=8;
        NSRect r=NSMakeRect(x,17,w,30);
        x+=w+6;
        if(layout){
            NSString *name=[NSString stringWithFormat:@"显示 %@ · %@",title,i?@"Floor":@"Airport islands"];
            _targets.push_back({Action::floor,i,r,name});layout->used.push_back(NSInsetRect(r,-3,-4));
            continue;
        }
        bool active=i==_level,hot=[self hot:Action::floor index:i];
        surface(r,15,c,active,hot);
        text(title,r,12,active?NSFontWeightBold:NSFontWeightSemibold,active?rgb(0x004877):c.ink);
    }
    if(layout)layout->used.push_back(NSMakeRect(NSWidth(self.bounds)-65,0,65,65));
    auto tool=[&](Action action,double x,double y,NSString *key,NSString *title){
        NSPoint p={x,y};
        if(layout){
            NSRect box=centered(p,35,35);
            _targets.push_back({action,-1,box,title});layout->used.push_back(NSInsetRect(box,-3,-3));return;
        }
        bool hot=[self hot:action index:-1],active=action==Action::here&&_following;
        surface(centered(p,35,35),17.5,c,active,hot);
        symbol(_symbols[key],p,15,active||hot?c.anchor:c.ink);
    };
    double right=NSWidth(self.bounds)-35,bottom=NSHeight(self.bounds)-36;
    tool(Action::here,right-49,bottom,@"location.fill",@"回到当前位置 · Follow");
    tool(Action::fit,right-92,bottom,@"viewfinder",@"查看整层 · Fit");
    tool(Action::minus,right,bottom,@"minus",@"缩小 · Zoom out");
    tool(Action::plus,right,bottom-43,@"plus",@"放大 · Zoom in");
    if(layout)layout->used.push_back(NSMakeRect(0,bottom-37,168,73));
}
- (void)drawControls {
    if(!_ready||NSWidth(self.bounds)<80||NSHeight(self.bounds)<80)return;
    const auto &c=*_colors;
    NSRect r=self.bounds;
    if(!_mini){
        auto fade=[[NSGradient alloc]initWithStartingColor:tint(c.paper,.32) endingColor:tint(c.paper,0)];
        for(int j=0;j<2;j++)
            [fade drawInRect:NSMakeRect(0,j?NSHeight(r)-75:0,NSWidth(r),75) angle:j?-90:90];
        [self buttons:nullptr colors:c];
    }
    compass(r,c,_mini);
}
- (void)regions:(const Viewport &)v layout:(Layout &)layout colors:(const Palette &)c {
    if(_level!=2&&_level!=3)return;
    for(int side:{-1,1}){
        bool main=side*v.pose.center.x< -140;
        XY at={main?0.:side*680.,main?25.:94.};
        if((v(at).x-NSMidX(v.frame))*side<NSWidth(v.frame)*.5-5)continue;
        NSString *label=main?@"主楼 T1":side<0?@"北翼 North":@"南翼 South";
        double x=side<0?66:NSWidth(v.frame)-66;
        double y=std::clamp(v(at).y,93.,std::max(93.,NSHeight(v.frame)-127));
        NSRect r=centered({x,y},105,30);
        if(!layout.take(r,4))continue;
        NSInteger code=main?0:side;
        bool hot=[self hot:Action::region index:code];
        lettering(label,centered({x-side*5,y},86,20),11.5,NSFontWeightMedium,hot?c.anchor:c.ink);
        symbol(_symbols[side<0?@"chevron.left":@"chevron.right"],{x+side*41,y},11,c.anchor);
        _targets.push_back({Action::region,code,r,[@"查看 · View " stringByAppendingString:label]});
    }
}
- (void)drawGuide:(const Viewport &)v layout:(Layout &)layout colors:(const Palette &)c {
    if(_branch>=0&&_level==3){
        double side=_at.p.x<0?-1:1;
        int dir=_destination>=0?(_destination==0?-side:side):_motion;
        if(!dir)return;
        auto &rail=_data->floors.rail;
        double end=rail.stops[side*dir>0?_branch+1:0];
        auto p=v(_at.p);
        NSString *name=side*dir<0?@"本馆":_branch?@"先端":@"中间";
        auto label=[NSString stringWithFormat:@"%@ %.0f m",name,std::abs(std::abs(_at.p.x-_offset)-end)];
        NSRect r=centered({p.x,p.y-(_mini?43:55)},96,20);
        if(layout.take(r))lettering(label,r,_mini?10:12,NSFontWeightSemibold,c.ink);
        for(int j=0;j<(_mini?2:5);j++)arrow({p.x+dir*(43.+j*21),p.y},dir*M_PI*.5,4.7,c.anchor);
    }
    auto dest=_data->busDestination(_at);
    if(dest>=0&&_currentLevel==_level){
        NSPoint p=v(_at.p);NSRect r=centered({p.x,p.y+49},_mini?78:126,20);
        if(layout.take(r))lettering(_data->spots[dest].level==t2?@"Bus → T2":@"Bus → T1",r,
                                    _mini?10.5:12,NSFontWeightSemibold,c.ink);
    }
}
- (void)drawPins:(const Viewport &)v layout:(Layout &)layout colors:(const Palette &)c {
    auto here=v(_at.p);
    bool player=(_level==_currentLevel||_level==island)&&NSPointInRect(here,v.frame);
    std::vector<Group> groups;
    auto separate=[&](NSInteger index){
        return _focus==index||std::find(_expanded.begin(),_expanded.end(),index)!=_expanded.end();
    };
    auto include=[&](const Spot &s){
        if(_level==island){
            if(![s.key isEqual:@"north"]&&![s.key isEqual:@"south"]&&![s.key isEqual:@"hall"]&&
               ![s.key isEqual:@"t2Shuttle"]&&s.level!=island)return;
        }else if(s.level!=_level)return;
        auto p=v(s.p);
        if(!NSPointInRect(p,v.frame))return;
        if(player&&distance(here,p)<.25&&!separate(s.index))return;
        if(_mini){
            if(layout.take(centered(p,11,11),3))beacon(p,c,true,false,1);
            return;
        }
        p.y-=10;
        // After opening a group, its members stay separate. A near neighbour
        // just outside the group must never swallow the selected destination.
        if(v.pose.scale<34.99&&!separate(s.index))for(auto &g:groups){
            if(separate(g.members.front())||distance(p,g.p)>=28)continue;
            double n=g.members.size();g.p={(g.p.x*n+p.x)/(n+1),(g.p.y*n+p.y)/(n+1)};
            g.members.push_back(s.index);return;
        }
        groups.push_back({p,{s.index}});
    };
    if(_focus>=0)include(_data->spots[_focus]);
    for(auto i:_expanded)if(i!=_focus)include(_data->spots[i]);
    for(auto &s:_data->spots)if(!separate(s.index))include(s);
    if(_mini)return;
    struct Caption {NSPoint p;NSInteger index;bool hot,cluster;size_t count;};
    std::vector<Caption> captions;
    for(auto &g:groups){
        auto index=g.members.front();
        const auto &s=_data->spots[index];
        bool cluster=g.members.size()>1;
        Action action=cluster?Action::cluster:Action::jump;
        bool hot=[self hot:action index:index];
        NSPoint p=g.p;
        NSRect hit=centered(p,26,26);
        if(!layout.take(hit,2)){
            bool found=false;
            auto repel=player&&distance(here,p)<52?here:middle(v.frame);
            double angle=atan2(p.y-repel.y,p.x-repel.x);
            // Within the densest group, the last anchor can be in the
            // second ring around the target. Search the nearer slots first.
            int count=separate(index)?96:48;
            for(int j=0;j<count;++j){
                double a=angle+(j%16)*M_PI*.125,d=19+14*(j/16);
                NSPoint q={g.p.x+d*cos(a),g.p.y+d*sin(a)};
                hit=centered(q,26,26);
                if(!layout.take(hit,2))continue;
                NSPoint origin={g.p.x,g.p.y+10};
                leader(origin,{q.x,q.y+10},layout,c,true);
                p=q;found=true;break;
            }
            if(!found)continue;
        }
        beacon(p,c,false,hot,g.members.size());
        NSString *label=cluster?[NSString stringWithFormat:@"展开 %zu 个地点 · Zoom to places",g.members.size()]:
            [NSString stringWithFormat:@"传送至 %@ · %@ · %@",s.floor,s.name,s.english];
        _targets.push_back({action,index,hit,label,g.members});
        captions.push_back({p,index,hot,cluster,g.members.size()});
    }
    // One hover label at a time, reserved before any map lettering.
    for(auto &item:captions)if(item.hot){
        const auto &s=_data->spots[item.index];
        NSString *name=item.cluster?[NSString stringWithFormat:@"%@等 %zu 处",s.name,item.count]:s.name;
        NSString *detail=item.cluster?@"点击放大 · Zoom in":
            [NSString stringWithFormat:@"%@   ·   点击传送",s.floor];
        NSString *en=s.english;
        double width=std::clamp(std::ceil(std::max({measure(name,13,NSFontWeightSemibold).width,
             measure(en,11,NSFontWeightMedium).width,measure(detail,11,NSFontWeightMedium).width}))+26,125.,255.);
        auto b=callout(layout,item.p,width,65);
        if(NSIsEmptyRect(b))break;
        auto q=middle(b);
        auto e=NSMakePoint(std::clamp(item.p.x,NSMinX(b)+10,NSMaxX(b)-10),
                           std::clamp(item.p.y,NSMinY(b),NSMaxY(b)));
        if(item.p.y>=NSMinY(b)&&item.p.y<=NSMaxY(b))
            e.x=item.p.x<q.x?NSMinX(b):NSMaxX(b);
        double gap=distance(e,item.p);
        if(gap>17)leader({std::lerp(item.p.x,e.x,14/gap),std::lerp(item.p.y,e.y,14/gap)},e,layout,c,false);
        surface(b,12,c,false,false,true);
        text(name,centered({q.x,NSMinY(b)+15},width-12,18),13,NSFontWeightSemibold,c.ink);
        if(en.length)text(en,centered({q.x,q.y-1},width-12,15),11,NSFontWeightMedium,c.quiet);
        text(detail,centered({q.x,NSMaxY(b)-14},width-12,16),11,NSFontWeightMedium,c.anchor);
        break;
    }
    int budget=std::max(3,int(NSWidth(v.frame)/105.));
    for(auto &item:captions){
        if(item.hot||(item.cluster&&!_fit&&v.pose.scale>1.5)||budget<=0)continue;
        const auto &s=_data->spots[item.index];
        NSString *name=s.name,*en=s.english;
        // Overview labels identify a group by one real landmark. Where the
        // locations are all one transport interchange, use its public name.
        if(item.cluster){
            if([s.key isEqual:@"aeroBus"]){name=@"T2 接驳巴士";en=@"T2 Shuttle";}
            if([s.key isEqual:@"carsPickup"]){name=@"地面交通";en=@"Ground Transport";}
            if([s.key isEqual:@"curbTickets"]){name=@"机场巴士";en=@"Airport Bus";}
            if([s.key isEqual:@"busgateHall"]){name=@"巴士登机口";en=@"Bus Gates 101–103";}
        }
        if(_level==island){
            name=[s.key isEqual:@"hall"]?@"T1":s.level==t2?@"T2":s.level==island?@"塔台":s.p.x<0?@"北翼":@"南翼";
            en=@"";
        }
        double w=ceil(std::max(measure(name,12.5,NSFontWeightSemibold).width,measure(en,10.5,NSFontWeightMedium).width))+6;
        double h=en.length?32:19;
        for(int side:{1,-1,2,-2}){
            bool horizontal=std::abs(side)==1;
            NSPoint p=horizontal?NSMakePoint(item.p.x+side*(w*.5+20),item.p.y+2):
                NSMakePoint(item.p.x,item.p.y-(side/2)*(h*.5+20));
            if(!layout.take(centered(p,w,h),4))continue;
            auto align=!horizontal?NSTextAlignmentCenter:side>0?NSTextAlignmentLeft:NSTextAlignmentRight;
            lettering(name,centered({p.x,p.y-(en.length?7:0)},w,17),12.5,NSFontWeightSemibold,c.ink,align);
            if(en.length)lettering(en,centered({p.x,p.y+8},w,14),10.5,NSFontWeightMedium,c.quiet,align);
            --budget;break;
        }
    }
}
- (void)drawRect:(NSRect)dirty {
    if(!_ready||NSWidth(self.bounds)<80||NSHeight(self.bounds)<80)return;
    const Palette &c=*_colors;NSRect r=self.bounds;
    Viewport v={[self projection],r};
    auto old=std::move(_targets);_targets.clear();
    [NSGraphicsContext saveGraphicsState];
    if(_mini)[[NSBezierPath bezierPathWithOvalInRect:r] addClip];
    else [NSBezierPath clipRect:r];
    if(_mini)_tile.inset(*_data,_level,v,c,std::max(1.,self.window.backingScaleFactor),_relief);
    Layout layout={NSInsetRect(r,_mini?11:7,_mini?11:7),bool(_mini),{}};
    if(_mini){
        auto center=middle(r);
        CGFloat radius=NSWidth(r)*.5-21;
        layout.used.push_back(centered({center.x+radius*sin(northAngle),center.y-radius*cos(northAngle)},16,15));
    }
    if(!_mini){[self buttons:&layout colors:c];ruler(r,v.pose.scale,c);}
    if((_level==_currentLevel||_level==island)&&NSPointInRect(v(_at.p),r)){
        CGFloat d=_avatarEnabled?(_mini?46:53):(_mini?33:41);
        layout.used.push_back(centered(v(_at.p),d,d));
    }
    [self drawGuide:v layout:layout colors:c];
    if(!_mini)[self regions:v layout:layout colors:c];
    [self drawPins:v layout:layout colors:c];
    if(_level!=island)for(auto &m:_data->sheets[_level].marks)annotate(m,v(m.p),v.pose.scale,layout,c);
    else if(!_mini)for(NSUInteger i=0;i<_data->field.count;i++){
        auto p=v(point(_data->field[i][0]));p.y+=i?17:-17;
        auto b=centered(p,151,18);
        if(layout.take(b))lettering(i?@"24R    B · 4,000 m    06L":@"24L    A · 3,500 m    06R",b,11,NSFontWeightMedium,c.ink);
    }
    [NSGraphicsContext restoreGraphicsState];
    if(!_mini&&old!=_targets){
        if(_hovering){
            bool present=std::any_of(_targets.begin(),_targets.end(),[&](auto &t){return t.matches(_hover.action,_hover.index);});
            if(!present)_hovering=NO;
        }
        _axItems=nil;
        [self.window invalidateCursorRectsForView:self];
    }
    if(_announceFocus){
        _announceFocus=NO;
        if(_focus>=0&&self.window.isKeyWindow&&NSWorkspace.sharedWorkspace.voiceOverEnabled)
            NSAccessibilityPostNotification(self.accessibilityFocusedUIElement,NSAccessibilityFocusedUIElementChangedNotification);
    }
}
- (const Target *)targetAt:(NSPoint)p {
    for(auto &t:_targets)if(NSPointInRect(p,t.rect))return &t;
    return nullptr;
}
- (BOOL)performTarget:(const Target &)target {
    // Changing floor or projection invalidates the target vector immediately.
    Target t=target;
    switch(t.action){
        case Action::jump:
            if(!_jump||_mini)return NO;
            _jump(t.index);break;
        case Action::cluster:{
            if(t.members.empty())return NO;
            auto center=_data->spots[t.index].p;
            Box b={center.x,center.y,center.x,center.y};
            double minSpacing=INFINITY;
            for(auto i:t.members){
                auto p=_data->spots[i].p;b.include(p);
                for(auto j:t.members)if(i<j)minSpacing=std::min(minSpacing,p.distance(_data->spots[j].p));
            }
            auto projection=[self projection];
            double scale=std::min({35.,(NSWidth(self.bounds)-126)/std::max(1.,b.width()),
                                    (NSHeight(self.bounds)-168)/std::max(1.,b.height())});
            projection.center=b.center();
            projection.scale=std::min(scale,std::max(projection.scale*2.8,46./std::max(.1,minSpacing)));
            [self applyProjection:projection];_expanded=std::move(t.members);break;
        }
        case Action::floor:[self selectLevel:int(t.index)];break;
        case Action::here:[self follow];break;
        case Action::fit:[self fit];break;
        case Action::plus:case Action::minus:
            [self zoom:t.action==Action::plus?1.65:1./1.65 at:middle(self.bounds)];break;
        case Action::region:
            if(!t.index)[self selectLevel:_level];
            else [self applyProjection:{{t.index*680.,94},NSHeight(self.bounds)/160.}];
            break;
    }
    return YES;
}
- (void)updateTrackingAreas {
    [super updateTrackingAreas];
    if(_mini)return;
    if(_tracking)[self removeTrackingArea:_tracking];
    _tracking=[[NSTrackingArea alloc]initWithRect:NSZeroRect options:NSTrackingInVisibleRect|
        NSTrackingActiveInKeyWindow|NSTrackingMouseMoved|NSTrackingMouseEnteredAndExited owner:self userInfo:nil];
    [self addTrackingArea:_tracking];
}
- (void)resetCursorRects {
    if(_mini){
        // The glass ring belongs to the host. Keep the hand cursor inside
        // the same circle as the hit test, even on a rectangular HUD slot.
        double radius=NSWidth(self.bounds)*.5;
        for(double y=1;y<2*radius;y+=2){
            double half=std::sqrt(std::max(0.,radius*radius-(y-radius)*(y-radius)));
            [self addCursorRect:NSMakeRect(radius-half,y-1,half*2,2) cursor:NSCursor.pointingHandCursor];
        }
        return;
    }
    for(auto &t:_targets)[self addCursorRect:t.rect cursor:NSCursor.pointingHandCursor];
}
- (void)mouseMoved:(NSEvent *)e {
    if(_mini||_dragging)return;
    auto t=[self targetAt:[self convertPoint:e.locationInWindow fromView:nil]];
    if(t&&_hovering&&_hover==*t)return;
    if(!t&&!_hovering)return;
    auto control=[](const Target &t){return t.action>=Action::floor&&t.action<=Action::minus;};
    if((_hovering&&control(_hover))||(t&&control(*t)))_controls.needsDisplay=YES;
    _hovering=t!=nullptr;if(t)_hover=*t;
    self.needsDisplay=YES;
}
- (void)mouseEntered:(NSEvent *)e {[self mouseMoved:e];}
- (void)mouseExited:(NSEvent *)e {
    if(_hovering){_hovering=NO;_controls.needsDisplay=YES;self.needsDisplay=YES;}
}
- (void)mouseDown:(NSEvent *)e {
    NSPoint p=[self convertPoint:e.locationInWindow fromView:nil];
    if(_mini&&distance(p,middle(self.bounds))>NSWidth(self.bounds)*.5)return;
    _down=_last=p;_pressed=YES;_dragging=NO;
    auto t=[self targetAt:p];_pressedTarget=t?*t:Target{};
    if(!_mini)[self.window makeFirstResponder:self.superview];
}
- (void)mouseDragged:(NSEvent *)e {
    if(_mini||!_pressed)return;
    auto p=[self convertPoint:e.locationInWindow fromView:nil];
    if(!_dragging&&distance(p,_down)<4)return;
    _dragging=YES;if(self.window.isKeyWindow)[NSCursor.closedHandCursor set];
    [self panX:p.x-_last.x y:p.y-_last.y];_last=p;
}
- (void)mouseUp:(NSEvent *)e {
    if(!_pressed)return;
    _pressed=NO;
    auto p=[self convertPoint:e.locationInWindow fromView:nil];
    if(_dragging){_dragging=NO;if(self.window.isKeyWindow)[NSCursor.arrowCursor set];return;}
    if(_mini){
        if(distance(p,middle(self.bounds))<=NSWidth(self.bounds)*.5&&_openMap)_openMap();
        return;
    }
    auto t=[self targetAt:p];
    if(t&&_pressedTarget.matches(t->action,t->index)&&_pressedTarget.members==t->members&&
       distance(p,_down)<5)[self performTarget:*t];
}
- (void)scrollWheel:(NSEvent *)e {
    if(_mini)return;
    if(e.hasPreciseScrollingDeltas&&!(e.modifierFlags&NSEventModifierFlagOption))
        [self panX:e.scrollingDeltaX y:e.scrollingDeltaY];
    else [self zoom:std::exp(std::clamp(e.scrollingDeltaY*.12,-.6,.6))
                   at:[self convertPoint:e.locationInWindow fromView:nil]];
}
- (void)magnifyWithEvent:(NSEvent *)e {
    if(!_mini)[self zoom:std::exp(e.magnification) at:[self convertPoint:e.locationInWindow fromView:nil]];
}
// A spatial search is convenient for adjacent check-in islands. Shift-arrow
// supplies a deterministic pass through every place, including a hidden
// member of a cluster or an anchor exactly behind the current character.
- (void)cycle:(int)step {
    NSInteger count=(NSInteger)_data->spots.size();
    NSInteger index=_focus<0?(step>0?count-1:0):_focus;
    for(NSInteger i=0;i<count;++i){
        index=(index+step+count)%count;
        if(_data->spots[index].level==_level){[self locate:index];return;}
    }
}
- (void)focusX:(int)x y:(int)y {
    XY origin=_focus>=0?_data->spots[_focus].p:[self projection].center;
    double best=INFINITY;
    NSInteger found=-1;
    for(auto &s:_data->spots){
        if(s.index==_focus||s.level!=_level)continue;
        double dx=s.p.x-origin.x,dy=s.p.y-origin.y;
        double along=x*dx+y*dy,cross=std::abs(x*dy-y*dx);
        double score=along>0?along+cross*2.5:1e6+along+cross*2.5;
        if(score<best){best=score;found=s.index;}
    }
    if(found>=0)[self locate:found];
}
- (BOOL)handleMapKey:(NSEvent *)e {
    if(_mini||(e.type!=NSEventTypeKeyDown&&e.type!=NSEventTypeKeyUp)||
       e.modifierFlags&(NSEventModifierFlagCommand|NSEventModifierFlagControl|NSEventModifierFlagOption))return NO;
    bool down=e.type==NSEventTypeKeyDown;
    switch(e.keyCode){
        case 123:case 124:case 125:case 126:
            if(!down)break;
            if(e.modifierFlags&NSEventModifierFlagShift)[self cycle:e.keyCode==123||e.keyCode==126?-1:1];
            else [self focusX:(e.keyCode==123?-1:e.keyCode==124?1:0) y:(e.keyCode==125?-1:e.keyCode==126?1:0)];
            break;
        case 33:case 30:
            if(down)[self selectLevel:(_level+[self floorCount]+(e.keyCode==33?-1:1))%[self floorCount]];
            break;
        case 24:case 69:case 27:case 78:
            if(down)[self zoom:(e.keyCode==24||e.keyCode==69?1.5:1./1.5) at:middle(self.bounds)];
            break;
        case 36:case 76:case 49:
            if(down&&!e.isARepeat){
                if(_hovering)[self performTarget:_hover];
                else if(_focus>=0&&_jump)_jump(_focus);
                else [self focusX:0 y:1];
            }
            break;
        default:return NO;
    }
    return YES;
}
- (BOOL)isAccessibilityElement{return YES;}
- (NSAccessibilityRole)accessibilityRole{return _mini?NSAccessibilityButtonRole:NSAccessibilityGroupRole;}
- (id)accessibilityValue {
    if(!_ready)return nil;
    const Spot *near=nullptr;double best=INFINITY;
    for(auto &s:_data->spots)if(s.level==_currentLevel&&s.p.distance(_at.p)<best){
        near=&s;best=s.p.distance(_at.p);
    }
    if(!_mini||!near)return levelName(_level);
    return [NSString stringWithFormat:@"%@ · %@ · %@",levelName(_level),near->name,near->english];
}
- (BOOL)accessibilityPerformPress {
    if(!_mini||!_openMap||self.hiddenOrHasHiddenAncestor)return NO;
    _openMap();return YES;
}
- (BOOL)pressIfCurrent:(Action)action index:(NSInteger)index {
    if(!self.window||self.hiddenOrHasHiddenAncestor)return NO;
    for(auto &t:_targets)if(t.matches(action,index))return [self performTarget:t];
    return NO;
}
- (NSArray *)accessibilityChildren {
    if(_mini)return @[];
    if(!_axItems){
        NSMutableArray *items=[NSMutableArray array];
        __weak KIXPlanCanvas *owner=self;
        for(auto &t:_targets){
            KIXPlanAXButton *b=[KIXPlanAXButton new];
            b.accessibilityParent=self;b.accessibilityRole=NSAccessibilityButtonRole;
            b.accessibilityEnabled=YES;b.localRect=t.rect;b.accessibilityLabel=t.label;
            auto action=t.action;auto index=t.index;
            b.accessibilityIdentifier=[NSString stringWithFormat:@"map.%d.%ld",int(action),long(index)];
            if(action==Action::floor)b.accessibilitySelected=index==_level;
            b.trigger=^BOOL{return [owner pressIfCurrent:action index:index];};
            [items addObject:b];
        }
        _axItems=items.copy;
    }
    return _axItems;
}
- (id)accessibilityFocusedUIElement {
    if(_focus>=0)for(size_t i=0;i<_targets.size();i++)
        if(_targets[i].matches(Action::jump,_focus))return self.accessibilityChildren[i];
    return self;
}
- (NSArray *)accessibilityVisibleChildren{return self.accessibilityChildren;}
- (NSArray *)accessibilityChildrenInNavigationOrder{return self.accessibilityChildren;}
- (id)accessibilityHitTest:(NSPoint)p {
    for(KIXPlanAXButton *b in self.accessibilityChildren)if(NSPointInRect(p,b.accessibilityFrame))return b;
    return self;
}
@end

@implementation KIXRouteMap {
    KIXPlanCanvas *_plan;
}
- (BOOL)isFlipped{return YES;}
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene jump:(void (^)(NSInteger))handler {
    if(!(self=[super initWithFrame:r]))return nil;
    self.wantsLayer=YES;self.clipsToBounds=YES;
    _plan=[[KIXPlanCanvas alloc]initWithFrame:self.bounds scene:scene compact:NO jump:handler];
    [self addSubview:_plan.terrain];
    _plan.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
    [self addSubview:_plan];return self;
}
- (void)setAvatarEnabled:(BOOL)enabled {
#if !KIX_FIRST_PERSON_ONLY
    [_plan setAvatarEnabled:enabled];
#endif
}
- (void)setTileDirectory:(NSURL *)url {[_plan setTileDirectory:url];}
- (void)setTrainDestination:(NSInteger)destination offset:(double)offset {[_plan setTrainDestination:destination offset:offset];}
- (void)updateX:(double)x y:(double)y z:(double)z yaw:(double)yaw {[_plan receive:{{x,y},z,yaw}];}
- (void)followPlayer {[_plan follow];}
- (BOOL)acceptsFirstResponder{return YES;}
- (BOOL)handleMapKey:(NSEvent *)e{return [_plan handleMapKey:e];}
- (void)keyDown:(NSEvent *)e {if(![self handleMapKey:e])[super keyDown:e];}
@end

@implementation KIXMiniMap {
    KIXPlanCanvas *_plan;
}
+ (NSSize)preferredSizeForAvailableSize:(NSSize)size {
    CGFloat d=std::min({208.,floor(size.width),floor(size.height)});
    return d>=168?NSMakeSize(d,d):NSZeroSize;
}
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene jump:(void (^)(NSInteger))handler {
    if(!(self=[super initWithFrame:r]))return nil;
    _plan=[[KIXPlanCanvas alloc]initWithFrame:self.bounds scene:scene compact:YES jump:nil];
    [self addSubview:_plan];self.needsLayout=YES;return self;
}
- (void)layout {
    [super layout];CGFloat d=std::min(NSWidth(self.bounds),NSHeight(self.bounds));
    _plan.frame=centered(middle(self.bounds),d,d);
    _plan.layer.cornerRadius=d*.5;_plan.layer.masksToBounds=YES;
}
- (NSView *)hitTest:(NSPoint)p {
    auto q=[self convertPoint:p fromView:self.superview];
    if(distance(q,middle(self.bounds))>std::min(NSWidth(self.bounds),NSHeight(self.bounds))*.5)return nil;
    return [super hitTest:p];
}
- (void)setAvatarEnabled:(BOOL)enabled {
#if !KIX_FIRST_PERSON_ONLY
    [_plan setAvatarEnabled:enabled];
#endif
}
- (void)setTileDirectory:(NSURL *)url {[_plan setTileDirectory:url];}
- (void)setOpenMap:(void (^)(void))openMap {_plan.openMap=openMap;}
- (void (^)(void))openMap {return _plan.openMap;}
- (NSInteger)levelAtX:(double)x y:(double)y z:(double)z {return _plan.atlas.floors.level({{x,y},z});}
- (void)setTrainDestination:(NSInteger)destination offset:(double)offset {[_plan setTrainDestination:destination offset:offset];}
- (void)updateX:(double)x y:(double)y z:(double)z yaw:(double)yaw {[_plan receive:{{x,y},z,yaw}];}
@end
