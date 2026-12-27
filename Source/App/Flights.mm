#import "Flights.hpp"
#import "Glass.hpp"
#include <algorithm>
#include <cmath>

// The panel is an offline view of the same snapshot as the terminal LCDs.
// A displayed historical assignment and a usable viewpoint are distinct.
namespace {
enum Segment : NSInteger { Departures, Arrivals, Gates, Counters };
enum FilterReset : NSInteger { ClearScope=-1, ClearFacet=-2, ClearFilters=-3 };

NSArray<NSString *> *scopeLabels(NSInteger mode) {
    if (mode==Arrivals) return @[@"全部",@"国际",@"国内"];
    if (mode==Counters) return @[@"全部",@"人工",@"自助托运"];
    return @[@"全部",@"可前往"];
}
NSString *string(id value) { return [value isKindOfClass:NSString.class] ? value : @""; }
NSInteger number(id value) {
    if (![value isKindOfClass:NSNumber.class] || CFGetTypeID((__bridge CFTypeRef)value)==CFBooleanGetTypeID())
        return 0;
    double g=[value doubleValue];
    return g>=1 && g<=38 && std::floor(g)==g ? (NSInteger)g : 0;
}
NSString *zone(NSInteger gate) { return gate<=14 ? @"北翼" : gate<=26 ? @"主楼" : @"南翼"; }
NSString *formatted(NSInteger n) { return [NSString stringWithFormat:@"%ld",(long)n]; }
NSString *orDash(NSString *s) { return s.length ? s : @"—"; }

NSString *compact(NSString *s) {
    static NSCharacterSet *punctuation=NSCharacterSet.alphanumericCharacterSet.invertedSet;
    return [[s componentsSeparatedByCharactersInSet:punctuation] componentsJoinedByString:@""].uppercaseString;
}
NSString *aliases(NSString *code) {
    // The first localized carrier name also labels a check-in position.
    // Departure and arrival boards keep the exact names in the flight log.
    static NSDictionary *terms=@{
        @"CI":@"中华航空 华航", @"MU":@"中国东方航空 东航", @"UO":@"香港快运航空 港快运",
        @"TW":@"德威航空", @"HX":@"香港航空 港航", @"WE":@"帕拉塔航空",
        @"JX":@"星宇航空", @"PR":@"菲律宾航空 菲航", @"ZH":@"深圳航空 深航",
        @"GK":@"捷星日本 日本捷星", @"VJ":@"越捷航空", @"TR":@"酷航", @"BX":@"釜山航空",
        @"SC":@"山东航空 山航", @"HO":@"吉祥航空", @"CZ":@"中国南方航空 南航",
        @"ZE":@"易斯达航空", @"LJ":@"真航空", @"CX":@"国泰航空",
        @"OZ":@"韩亚航空 韩亚", @"SQ":@"新加坡航空 新航",
        @"CA":@"中国国际航空 中国国航 国航", @"NH":@"全日空 全日本空输 全日本空輸",
        @"JL":@"日本航空 日航", @"VN":@"越南航空 越航", @"NU":@"日本越洋航空",
        @"TPE":@"桃园 Taoyuan", @"PVG":@"Pudong", @"ICN":@"Incheon",
        @"CAN":@"白云 Baiyun", @"SIN":@"樟宜 Changi", @"PUS":@"金海 Gimhae",
        @"CTS":@"新千岁 New Chitose", @"OKA":@"Naha"
    };
    return terms[code] ?: @"";
}

NSString *counterCarrier(NSString *code,NSString *fallback) {
    NSString *local=[aliases(code) componentsSeparatedByString:@" "].firstObject;
    return local.length?local:fallback;
}

// Desk IDs and gate numbers are separate namespaces. In particular G12
// means a desk on island G only when searching the check-in directory.
NSString *counterToken(NSString *token) {
    static NSRegularExpression *ident=[NSRegularExpression regularExpressionWithPattern:
        @"^([A-H]?)([0-9]{0,3})$" options:0 error:nil];
    NSString *s=compact(token);
    if (!s.length) return nil;
    NSTextCheckingResult *m=[ident firstMatchInString:s options:0 range:NSMakeRange(0,s.length)];
    if (!m) return nil;
    NSString *island=[s substringWithRange:[m rangeAtIndex:1]];
    NSString *n=[s substringWithRange:[m rangeAtIndex:2]];
    return [NSString stringWithFormat:@" %@%@ ",island,n.length ? formatted(n.integerValue) : @""];
}

// Gate filters use exact integers: "Gate 2" must not also match 20 or CI153.
// Unqualified longer numbers are useful as flight-number suffixes.
struct Query {
    NSArray<NSString *> *words;
    NSInteger gate=0;
    Query(NSString *input,NSInteger mode,NSDictionary<NSString *,NSString *> *codes) {
        static NSLocale *locale=[NSLocale localeWithLocaleIdentifier:@"en_US_POSIX"];
        NSString *text=[[input stringByFoldingWithOptions:NSWidthInsensitiveSearch|NSDiacriticInsensitiveSearch
                                                 locale:locale] uppercaseStringWithLocale:locale];
        if (![text canBeConvertedToEncoding:NSASCIIStringEncoding])
            text=[text stringByApplyingTransform:@"Traditional-Simplified" reverse:NO] ?: text;
        if (mode==Counters) {
            for (NSString *part in @[@"值机柜台",@"值机岛",@"柜台",@"柜号",@"号",@"岛"])
                text=[text stringByReplacingOccurrencesOfString:part withString:@""];
            text=[text stringByReplacingOccurrencesOfString:@"商务舱" withString:@"公务舱"];
            NSString *exact=counterToken(text) ?: codes[compact(text)];
            if (exact) {words=@[exact];return;}
            NSMutableArray *parts=[NSMutableArray array];
            for (NSString *part in [text componentsSeparatedByCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet]) {
                NSString *term=compact(part);
                if (term.length) [parts addObject:counterToken(term) ?: codes[term] ?: term];
            }
            if (!parts.count && compact(input).length==0 && input.length) gate=-1;
            words=parts;
            return;
        }
        static NSRegularExpression *explicitGate=[NSRegularExpression regularExpressionWithPattern:
            @"(?:登机口|登机门|GATE|\\bG)\\s*([0-9]{1,2})(?![0-9])(?:号)?|"
             "(?<![0-9])([0-9]{1,2})\\s*(?:号登机口|号口|号门|号|口|GATE)"
            options:0 error:nil];
        NSTextCheckingResult *m=[explicitGate firstMatchInString:text options:0 range:NSMakeRange(0,text.length)];
        if (m) {
            NSRange r=[m rangeAtIndex:1];
            if (r.location==NSNotFound) r=[m rangeAtIndex:2];
            gate=[text substringWithRange:r].integerValue;
            if (gate==0 || gate>38) gate=-1;
            text=[text stringByReplacingCharactersInRange:m.range withString:@" "];
        }
        text=[text stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
        for (NSString *suffix in @[@" INTERNATIONAL AIRPORT",@" AIRPORT",@"国际机场",@"机场"]) {
            if (text.length>suffix.length && [text hasSuffix:suffix]) {
                text=[text substringToIndex:text.length-suffix.length];
                break;
            }
        }
        // "Air China" (CA) and "China Airlines" (CI) share both English
        // tokens. Give a full carrier or airport name precedence.
        NSString *exact=codes[compact(text)];
        if (exact) { words=@[exact]; return; }
        NSMutableArray *terms=[NSMutableArray array];
        for (NSString *token in [text componentsSeparatedByCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet]) {
            NSString *term=compact(token);
            // Resolve short aliases first so 东航 only finds China Eastern
            // even though the same characters occur inside 山东航空.
            if (mode==Gates && ([term isEqual:@"NORTH"] || [term isEqual:@"SOUTH"] || [term isEqual:@"MAIN"]))
                term=[NSString stringWithFormat:@" %@ ",term];
            if (term.length) [terms addObject:codes[term] ?: term];
        }
        if (!gate && mode!=Arrivals && terms.count==1) {
            NSString *s=terms.firstObject;
            if (s.length<=2 && (mode==Gates || s.integerValue<=38) &&
                [s rangeOfCharacterFromSet:NSCharacterSet.decimalDigitCharacterSet.invertedSet].location==NSNotFound) {
                gate=s.integerValue;
                if (gate==0 || gate>38) gate=-1;
                [terms removeAllObjects];
            }
        }
        // An unsupported symbol must not silently select the first flight.
        if (!terms.count && !gate && text.length) gate=-1;
        words=terms;
    }
    bool matches(NSString *search,NSInteger value) const {
        if (gate && gate!=value) return false;
        for (NSString *word in words) if (![search containsString:word]) return false;
        return true;
    }
};
}

@interface KIXFlightEntry : NSObject
@property(nonatomic,readonly,copy) NSString *flight,*carrier,*city,*airport,*english,*counter;
@property(nonatomic,readonly,copy) NSString *scheduled,*estimate,*actual,*state,*status,*search;
@property(nonatomic,readonly,copy) NSString *aircraft;
@property(nonatomic,readonly) NSInteger gate;
@property(nonatomic,readonly) BOOL domestic;
@property(nonatomic,readonly) NSInteger counterIndex;
@property(nonatomic) NSInteger screenIndex;
@property(nonatomic,readonly,copy) NSString *island,*deskType,*deskBrands;
@property(nonatomic,readonly,copy) NSArray<NSString *> *brands;
- (instancetype)initWithCounter:(NSArray *)view index:(NSInteger)index carriers:(NSDictionary *)names;
- (instancetype)initWithRow:(NSDictionary *)row group:(NSString *)group scene:(NSDictionary *)scene;
@end

@implementation KIXFlightEntry
- (instancetype)initWithCounter:(NSArray *)view index:(NSInteger)index carriers:(NSDictionary *)names {
    if (!(self=[super init])) return nil;
    _counter=string(view[0]);
    _counterIndex=index;
    _island=[_counter substringToIndex:1];
    NSString *hardware=string(view[1]);
    BOOL automatic=[hardware hasPrefix:@"dep_lcd_desk_SBD_"];
    _state=[hardware isEqual:@"dep_lcd_off"] ? @"off" : automatic ? @"auto" : @"staff";
    _deskType=automatic ? @"自助托运" : @"人工柜台";
    NSString *token=[hardware substringFromIndex:[@"dep_lcd_" length]];
    NSString *detail=[token componentsSeparatedByString:@"_"].lastObject;
    static NSDictionary *content=@{
        @"off":@"熄屏", @"first":@"头等舱", @"business":@"公务舱", @"economy":@"经济舱",
        @"diamond":@"钻石会员", @"club":@"JAL Global Club", @"sky":@"SkyBoss", @"assist":@"特别协助",
        @"welcome":@"欢迎画面", @"bag":@"仅限托运", @"route":@"航班与目的地",
        @"timetable":@"出发时刻", @"notice":@"电池提示", @"scan":@"出口指引",
        @"return":@"出口指引", @"insert":@"行李须知", @"kix":@"机场标识",
        @"C":@"自助托运", @"D":@"可用航司", @"E":@"可用航司", @"CZ":@"经济舱",
        @"NH":@"经济舱", @"JL":@"国际值机"
    };
    _status=content[detail] ?: @"航司标识";
    NSArray<NSString *> *codes=view[3];
    _brands=[codes copy];
    _deskBrands=[codes componentsJoinedByString:@" · "];
    _carrier=codes.count==1 ? (names[codes[0]] ?: codes[0]) : codes.count ? @"多家航司" : automatic ? @"关西机场" : @"—";
    NSInteger n=[[_counter substringFromIndex:1] integerValue];
    NSMutableString *terms=[NSMutableString stringWithFormat:@" %@ %@ %ld %@ %@ %@ ",
                            _counter,_island,(long)n,_deskType,_status,automatic?@"SBD":@""];
    static NSDictionary *cabins=@{@"钻石会员":@"DIAMOND ダイヤモンド 鑽石會員",
                                   @"头等舱":@"FIRST CLASS ファーストクラス",
                                   @"公务舱":@"BUSINESS CLASS ビジネスクラス",
                                   @"经济舱":@"ECONOMY CLASS エコノミークラス"};
    if (cabins[_status]) [terms appendFormat:@"%@ ",cabins[_status]];
    for (NSString *code in codes) {
        NSString *name=names[code];
        [terms appendFormat:@"%@ %@ %@ ",code,compact(name ?: @""),aliases(code)];
    }
    _search=terms.uppercaseString;
    return self;
}
- (instancetype)initWithRow:(NSDictionary *)row group:(NSString *)group scene:(NSDictionary *)scene {
    if (!(self=[super init])) return nil;
    NSDictionary *log=scene[@"flights"];
    _flight=string(row[@"flight"]);
    NSString *prefix=[_flight substringToIndex:std::min<NSUInteger>(_flight.length,2)];
    _carrier=string(log[@"carriers"][prefix]);
    _brands=@[prefix];
    _airport=string(row[@"airport"]);
    NSArray *names=log[@"airports"][_airport];
    _city=names.count>=3 ? names[2] : _airport;
    _english=names.count>=2 ? names[1] : @"";
    _domestic=[group isEqual:@"domestic"];
    BOOL departure=[group isEqual:@"departures"];
    _gate=departure ? number(row[@"gate"]) : 0;
    _counter=string(row[@"counter"]);
    _scheduled=string(row[@"scheduled"]);
    _estimate=string(row[@"estimated"]);
    _actual=string(row[@"actual"]);
    _state=string(row[@"status"]);
    static NSDictionary *states=@{@"closed":@"登机结束",@"final":@"最后召集",
                                   @"gate":@"前往登机口",@"delayed":@"延误"};
    _status=states[_state] ?: @"";
    // Two services can share a registration. Only a flight-number match
    // establishes that this particular service is present in the 3D scene.
    NSDictionary *parked=_gate ? scene[@"fleet"][formatted(_gate)] : nil;
    if (![parked[@"flight"] isEqual:_flight]) parked=nil;
    NSDictionary *moving=scene[@"traffic"][_flight];
    NSDictionary *plane=parked ?: moving ?: row;
    NSString *model=string(plane[@"model"]), *reg=string(plane[@"reg"]);
    static NSDictionary *types=@{@"A21N":@"A321neo",@"A332":@"A330-200",@"A333":@"A330-300",
        @"A359":@"A350-900",@"A35K":@"A350-1000",@"B738":@"737-800",@"B38M":@"737 MAX 8",
        @"B763":@"767-300ER",@"B773":@"777-300",@"B788":@"787-8",@"B789":@"787-9"};
    NSString *type=types[model] ?: model;
    NSString *view=parked ? @"机位停靠" : moving ? (departure ? @"起飞演示" : @"降落演示") : @"仅航班记录";
    _aircraft=(type.length && reg.length) ? [NSString stringWithFormat:@"%@   %@   ·   %@",type,reg,view] : view;
    _search=[@[_flight,prefix,_airport,compact(_carrier),compact(_english),[_city stringByAppendingString:@"机场"],
               names.count ? compact(names[0]) : @"", aliases(prefix),aliases(_airport),_status,
               model,compact(type),compact(reg),
               _domestic ? @"国内 DOMESTIC" : @"国际 INTERNATIONAL"] componentsJoinedByString:@" "].uppercaseString;
    return self;
}
@end

namespace {
// The host supplies the live glass and the accessibility backdrop. Keep
// labels independent of the terminal colours moving behind the material.
NSColor *ink(unsigned rgb,CGFloat alpha=1) {
    return [NSColor colorWithSRGBRed:(rgb>>16)/255. green:((rgb>>8)&255)/255.
                                blue:(rgb&255)/255. alpha:alpha];
}
NSColor *ice(){return glass::ice();}
NSColor *navy(){return ink(0x102335);}
NSColor *secondaryInk(){return ink(NSWorkspace.sharedWorkspace.accessibilityDisplayShouldIncreaseContrast?0x152F48:0x415467);}
NSColor *amber(){return ink(0x874609);}
NSColor *frost(CGFloat alpha){return [NSColor.whiteColor colorWithAlphaComponent:alpha];}
NSColor *wash(NSColor *color,CGFloat opacity){return [color colorWithAlphaComponent:opacity];}
NSBezierPath *roundBox(NSRect rect,CGFloat radius) {
    return [NSBezierPath bezierPathWithRoundedRect:rect xRadius:radius yRadius:radius];
}
void stroke(NSBezierPath *path,NSColor *color,CGFloat width=1) {
    path.lineWidth=width;
    [color setStroke];[path stroke];
}
void fill(NSBezierPath *path,NSColor *color){[color setFill];[path fill];}
void line(CGFloat x,CGFloat y,CGFloat u,CGFloat v,NSColor *ink,CGFloat width=.5) {
    NSBezierPath *p=[NSBezierPath bezierPath];
    [p moveToPoint:{x,y}];[p lineToPoint:{u,v}];
    stroke(p,ink,width);
}
void dot(CGFloat x,CGFloat y,CGFloat r,NSColor *ink) {
    fill([NSBezierPath bezierPathWithOvalInRect:NSMakeRect(x-r,y-r,2*r,2*r)],ink);
}
void glow(CGFloat x,CGFloat y,CGFloat radius,NSColor *light) {
    auto gradient=[[NSGradient alloc] initWithStartingColor:light endingColor:wash(light,0)];
    [gradient drawFromCenter:{x,y} radius:0 toCenter:{x,y} radius:radius options:0];
}
void glyph(NSString *symbol,CGFloat x,CGFloat y,CGFloat size,NSColor *ink) {
    auto conf=[NSImageSymbolConfiguration configurationWithPaletteColors:@[ink]];
    NSImage *image=[glass::symbol(symbol,size) imageWithSymbolConfiguration:conf];
    CGFloat scale=size/std::max({image.size.width,image.size.height,1.});
    CGFloat w=image.size.width*scale,h=image.size.height*scale;
    [image drawInRect:NSMakeRect(x-w*.5,y-h*.5,w,h) fromRect:NSZeroRect
        operation:NSCompositingOperationSourceOver fraction:1 respectFlipped:YES hints:nil];
}
// Draw about an optical centre. Size Latin names to the available span,
// keeping the airport code and key navigation targets visible at 560 pt.
CGFloat word(NSString *value,CGFloat x,CGFloat y,CGFloat size,NSColor *color,
             CGFloat weight=NSFontWeightMedium,CGFloat limit=1000,CGFloat anchor=0,CGFloat tracking=0) {
    if (!value.length || limit<=0) return 0;
    auto font=[NSFont monospacedDigitSystemFontOfSize:size weight:weight];
    auto attrs=@{NSFontAttributeName:font,NSForegroundColorAttributeName:color,NSKernAttributeName:@(tracking)};
    NSSize s=[value sizeWithAttributes:attrs];
    if (s.width>limit) {
        CGFloat scale=limit/s.width;
        font=[NSFont monospacedDigitSystemFontOfSize:size*scale weight:weight];
        attrs=@{NSFontAttributeName:font,NSForegroundColorAttributeName:color,NSKernAttributeName:@(tracking*scale)};
        s=[value sizeWithAttributes:attrs];
    }
    [value drawAtPoint:{round((x-s.width*anchor)*2)*.5,round((y-s.height*.5)*2)*.5} withAttributes:attrs];
    return s.width;
}
void centre(NSString *s,CGFloat x,CGFloat y,CGFloat size,NSColor *c,CGFloat weight,CGFloat limit,CGFloat tracking=0) {
    word(s,x,y,size,c,weight,limit,.5,tracking);
}
NSColor *stateInk(KIXFlightEntry *e) {
    if ([e.state isEqual:@"final"])return amber();
    if ([e.state isEqual:@"delayed"])return ink(0xA82D20);
    if ([e.state isEqual:@"gate"]||[e.state isEqual:@"auto"])return ice();
    return secondaryInk();
}
// Small livery accents, not carrier identity data. The flight number and
// carrier name remain visible independently of colour.
NSColor *brand(NSString *code) {
    static NSDictionary *tones=@{
        @"CI":@0xFF94B4,@"MU":@0xFF5569,@"UO":@0xB390FA,@"TW":@0xFF6468,
        @"HX":@0xFF6D59,@"WE":@0x56B9F6,@"JX":@0xE0AF76,@"PR":@0xF2B845,
        @"ZH":@0xF5A84D,@"GK":@0xFF8D49,@"VJ":@0xFF7058,@"TR":@0xFFE245,
        @"BX":@0x46C7FF,@"SC":@0xFFB960,@"HO":@0xCA93D8,@"CZ":@0x59CEFC,
        @"ZE":@0xFF5D56,@"LJ":@0xC2DF50,@"CX":@0x46CFBF,@"CA":@0xFF5B52,
        @"NH":@0x68B5FF,@"JL":@0xFF6473,@"NU":@0xFF6473,@"VN":@0x54D7DE,
        @"SQ":@0xFFD575,@"OZ":@0xF6776B};
    NSNumber *rgb=code?tones[code]:nil;
    return rgb?ink(rgb.unsignedIntValue):ice();
}
NSColor *brandText(NSString *code) {
    if(NSWorkspace.sharedWorkspace.accessibilityDisplayShouldIncreaseContrast)return navy();
    return [brand(code) blendedColorWithFraction:.70 ofColor:navy()];
}
// Hover and click reactions should be immediate. Cross-fade the label or
// screen for one short interval on release, with no artificial loading delay.
void transition(NSView *view) {
    if (!view.window.visible || !view.layer || view.hidden ||
        NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion) return;
    CATransition *fade=[CATransition animation];
    fade.type=kCATransitionFade;
    fade.duration=.16;
    fade.timingFunction=[CAMediaTimingFunction functionWithName:kCAMediaTimingFunctionEaseOut];
    [view.layer addAnimation:fade forKey:@"flightChange"];
}
// Terminal mark, from the project's AppIcon.icon master.
void airportMark(CGFloat x,CGFloat y,CGFloat width) {
    [NSGraphicsContext saveGraphicsState];
    auto t=[NSAffineTransform transform];
    [t translateXBy:x yBy:y-width*.155];
    [t scaleBy:width/87.31];[t concat];
    auto leaf=^(NSPoint end,NSColor *color){
        auto p=[NSBezierPath bezierPath];
        [p moveToPoint:{5.95,12}];[p lineToPoint:end];
        p.lineCapStyle=NSLineCapStyleRound;
        stroke(p,color,11.88);
    };
    leaf({13.53,21.15},ink(0xEB008B));
    leaf({16.18,5.95},ink(0x00BFF2));
    dot(5.95,12,5.95,ink(0x07185C));dot(5.95,12,3.67,NSColor.whiteColor);
    auto letters=^(const NSPoint *pts,NSUInteger count){
        NSBezierPath *p=[NSBezierPath bezierPath];
        [p moveToPoint:pts[0]];
        for(NSUInteger i=1;i<count;i++)[p lineToPoint:pts[i]];
        [p closePath];fill(p,ink(0x07185C));
    };
    const NSPoint k[]={{30,25.86},{30,1.82},{35.35,1.82},{35.35,11.64},{37.62,11.64},{43,1.82},
        {48.84,1.82},{41.76,13.64},{49.61,25.86},{43.53,25.86},{37.62,15.98},{35.35,15.98},{35.35,25.86}};
    const NSPoint cross[]={{75.42,9.83},{80.3,1.82},{86.54,1.82},{78.72,13.34},{87.31,25.86},
        {80.96,25.86},{75.49,17.08},{70.21,25.86},{63.97,25.86},{72.21,13.54},{64.23,1.82},{70.55,1.82}};
    letters(k,std::size(k));letters(cross,std::size(cross));
    [ink(0x07185C) setFill];NSRectFill(NSMakeRect(54,1.82,5.38,24.04));
    [NSGraphicsContext restoreGraphicsState];
}
void skyline(CGFloat w,CGFloat h);
} // namespace

@interface KIXBoardPlane : NSView
@end
@implementation KIXBoardPlane
- (BOOL)isFlipped {return YES;}
@end
// Only the bezel is drawn on the glass. AppKit still owns the
// magnifier, editing rect, clear button, marked text and AX roles.
@interface KIXFindCell : NSSearchFieldCell
@end
@implementation KIXFindCell
- (void)drawWithFrame:(NSRect)frame inView:(NSView *)view {
    [super drawInteriorWithFrame:frame inView:view];
}
@end
@interface KIXFindField : NSSearchField
@end
@implementation KIXFindField
+ (Class)cellClass {return KIXFindCell.class;}
@end

@interface KIXBoardBacking : KIXBoardPlane
@property(nonatomic) CGFloat header,apron;
@property(nonatomic) NSRect search;
@property(nonatomic) BOOL editing;
@end
@implementation KIXBoardBacking
- (void)drawRect:(NSRect)dirty {
    NSRect r=NSInsetRect(self.bounds,8,8);
    CGFloat w=NSWidth(self.bounds);
    if(self.apron>0){
        [NSGraphicsContext saveGraphicsState];
        [roundBox(r,26) addClip];
        auto t=[NSAffineTransform transform];
        CGFloat height=std::min(NSHeight(r)*.55,std::max(80.,NSHeight(r)-152.));
        [t translateXBy:8 yBy:self.apron-height];[t concat];
        skyline(NSWidth(r),height);
        [NSGraphicsContext restoreGraphicsState];
    }
    if(self.header<=0)return;
    airportMark(w<640?25:34,8+self.header*.5,w<640?46:56);
    auto field=glass::capsule(NSInsetRect(self.search,0,-.5));
    fill(field,frost(_editing?.98:.74));
    stroke(field,_editing?wash(ice(),.58):frost(.88),_editing?1.:.75);
}
@end

namespace {
// A low-contrast skyline below the route. The roof trusses, glazed tower
// cab and approach lights use the same proportions at all display scales.
void skyline(CGFloat w,CGFloat h) {
    [NSGraphicsContext saveGraphicsState];
    auto t=[NSAffineTransform transform];
    [t scaleXBy:w/840. yBy:h/242.];[t concat];
    // Let the edges of the illustration dissolve into the live backdrop.
    auto paint=^(NSBezierPath *shape,NSColor *colour) {
        CGFloat end=NSMaxX(shape.bounds);
        NSColor *clear=wash(colour,0);
        auto gradient=[[NSGradient alloc] initWithColorsAndLocations:
            clear,0.,colour,45./end,colour,1.-45./end,end>800?clear:colour,1.,nil];
        [gradient drawInBezierPath:shape angle:0];
    };
    for (int band=0;band<2;band++) {
        auto ridge=[NSBezierPath bezierPath];
        [ridge moveToPoint:{0,242}];
        for(int i=0;i<=84;i++){
            double y=201+band*13-7*sin(.18*i+band)-4*cos(.43*i-.5*band)-1.45*cos(1.27*i+band*2);
            [ridge lineToPoint:{i*10.,y}];
        }
        [ridge lineToPoint:{840,242}];[ridge closePath];
        paint(ridge,ink(band?0x4DA6D3:0x91CFE8,band?.14:.20));
    }
    auto base=ink(0x509BC1,.25);
    paint([NSBezierPath bezierPathWithRect:NSMakeRect(0,232,840,10)],base);
    auto roof=[NSBezierPath bezierPath];
    [roof moveToPoint:{0,210}];
    [roof curveToPoint:{280,222} controlPoint1:{74,179} controlPoint2:{152,218}];
    [roof curveToPoint:{549,224} controlPoint1:{360,225} controlPoint2:{433,210}];
    stroke(roof,frost(.63),1.3);
    [roof lineToPoint:{549,232}];[roof lineToPoint:{0,232}];[roof closePath];paint(roof,base);
    for(int i=0;i<52;i++) {
        double x=i*10.+3;
        double y=224-21*exp(-pow((x-62)/85.,2))-3.5*exp(-pow((x-432)/90.,2));
        double opacity=std::min(x/45.,1.);
        line(x,y,x,232,frost(.55*opacity),.75);
        line(x+1,y+2,x+8,y+2,ink(0x3986AD,.24*opacity),1);
        if(i%4!=0)line(x+2,229,x+(i%3?5:8),229,frost(.72*opacity),1);
    }
    [NSGraphicsContext saveGraphicsState];
    auto cabin=[NSAffineTransform transform];
    [cabin translateXBy:52 yBy:0];[cabin concat];
    auto tower=[NSBezierPath bezierPath];
    const NSPoint pts[]={{499,229},{499,194},{496,190},{496,187},{491,185},
        {488,174},{486,173},{494,170},{500,169},{500,167},{508,167},{508,169},
        {514,170},{522,173},{520,174},{517,185},{512,187},{512,190},{509,194},{509,229}};
    [tower moveToPoint:pts[0]];
    for (size_t i=1;i<std::size(pts);i++)[tower lineToPoint:pts[i]];
    auto blue=ink(0x3787B8,.58);
    [tower closePath];fill(tower,blue);
    line(504,167,504,154,blue,1.6);
    line(497,168,497,161,blue,1.2);
    line(512,168,512,159,blue,1);
    line(491,176,517,176,frost(.76),2);
    for(int i=0;i<5;i++)line(492+i*5,181,495+i*5,181,ink(0xECFAFF,.80),1.6);
    dot(504,154,1.35,ink(0xFF6948));glow(504,154,6,ink(0xFF8675,.42));
    [NSGraphicsContext restoreGraphicsState];
    for(int i=1;i<45;i++){
        double x=19*i-2,r=i%4?.65:1;
        double opacity=std::min({x/45.,(840.-x)/45.,1.});
        dot(x,236,r,frost(.94*opacity));
        if(i%4==0)glow(x,236,5,frost(.68*opacity));
    }
    [NSGraphicsContext restoreGraphicsState];
}
void route(CGFloat x,CGFloat end,CGFloat y,CGFloat rise,CGFloat size) {
    auto arc=[NSBezierPath bezierPath];
    CGFloat center=(x+end)*.5;
    auto half=^(BOOL right){
        CGFloat radius=(end-x)*.5;
        [arc removeAllPoints];
        [arc moveToPoint:{right?end:x,y}];
        [arc curveToPoint:{center,y-rise} controlPoint1:{center+(right?.70:-.70)*radius,y-rise*.70}
            controlPoint2:{center+(right?.32:-.32)*radius,y-rise}];
    };
    half(NO);stroke(arc,frost(.72),3.8);stroke(arc,ice(),1.55);
    half(YES);CGFloat dash[]={3,5};[arc setLineDash:dash count:2 phase:0];stroke(arc,wash(ice(),.73),1.3);
    for(CGFloat px:{x,end}){
        glow(px,y,13,frost(.72));
        dot(px,y,4,ice());dot(px,y,2,NSColor.whiteColor);
    }
    glow(center,y-rise,36,frost(.66));
    dot(center,y-rise,size*.66,frost(.78));
    dot(center,y-rise,size*.60,ice());
    glyph(@"airplane",center,y-rise,size,NSColor.whiteColor);
}
}
@interface KIXAirDisplay : KIXBoardPlane
@property(nonatomic,strong) KIXFlightEntry *entry;
@property(nonatomic,strong) NSImage *screens;
@property(nonatomic) NSInteger mode;
@property(nonatomic) CGFloat divider;
@end

@implementation KIXAirDisplay
- (void)drawRect:(NSRect)dirty {
    auto e=self.entry;
    if(!e)return;
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds),right=_divider;
    BOOL arrival=_mode==Arrivals, desk=_mode==Counters;
    CGFloat room=std::clamp((h-118.)/110.,0.,1.);
    CGFloat scale=std::min((w-198)/590.,.60+room*.4);
    CGFloat x=std::round(right*.163),end=right-x,mid=right*.5,center=(w+right)*.5;
    [NSGraphicsContext saveGraphicsState];
    [NSBezierPath clipRect:self.bounds];
    if(!desk) line(w*.037,h-1,w*.963,h-1,wash(navy(),.12));
    [NSGraphicsContext restoreGraphicsState];

    if(desk){
        // Read the display in the same order as a sign at the check-in island.
        const CGFloat left=round(w*.034),cy=round(h*.5)-1;
        // At 560 pt this maps each 224 × 124 sprite to one Retina
        // sample per source pixel, preserving the real fine print.
        const CGFloat width=round(std::min({143.,w*.206,h*1.14}));
        const CGFloat height=round(width*124./224.);
        NSInteger n=e.screenIndex;
        BOOL show=n>=0 && _screens && n<NSInteger(_screens.size.height/124)*8;
        CGFloat start=left;
        if(show) {
            NSRect tv=NSMakeRect(left,round(cy-height*.5),width,height);
            auto bezel=roundBox(tv,std::min(8.,height*.10));
            [NSGraphicsContext saveGraphicsState];
            auto shadow=[NSShadow new];
            shadow.shadowOffset={0,-.5};
            shadow.shadowBlurRadius=2.;
            shadow.shadowColor=wash(navy(),.055);
            [shadow set];fill(bezel,NSColor.whiteColor);
            [NSGraphicsContext restoreGraphicsState];
            [NSGraphicsContext saveGraphicsState];
            [bezel addClip];
            NSRect sprite=NSMakeRect(224*(n%8),_screens.size.height-124*(n/8+1),224,124);
            NSRect source=width==112?sprite:NSInsetRect(sprite,.5,.5);
            [_screens drawInRect:tv fromRect:source operation:NSCompositingOperationSourceOver
                         fraction:1 respectFlipped:YES hints:nil];
            stroke(bezel,wash(navy(),.10),1.);
            [NSGraphicsContext restoreGraphicsState];
            start=NSMaxX(tv)+w*.038;
        }
        CGFloat scale=std::min({h*.59,w*.102,76.});
        CGFloat info=start,limit=right-info-9;
        BOOL off=[e.state isEqual:@"off"], shared=e.brands.count>1;
        NSString *name=off?e.deskType:shared?e.deskBrands:e.carrier;
        if(e.brands.count==1)name=counterCarrier(e.brands.firstObject,name);
        NSString *service=off?@"熄屏":shared?e.deskType:e.status;
        if([service isEqual:@"航司标识"]||[service isEqual:@"欢迎画面"]||
           [service isEqual:@"航班与目的地"]||[service isEqual:@"出发时刻"])service=e.deskType;
        if(!off&&![service isEqual:e.deskType])service=[NSString stringWithFormat:@"%@  ·  %@",e.deskType,service];
        CGFloat dy=std::clamp(scale*.24,10.,16.);
        word(name,info,cy-dy,std::clamp(scale*(shared?.303:.365),15.,24.),navy(),NSFontWeightMedium,limit);
        word([@"4F  ·  " stringByAppendingString:service],info,cy+dy,std::clamp(scale*.242,12.,15.),
             secondaryInk(),NSFontWeightRegular,limit);
        return;
    }
    CGFloat inset=std::max<CGFloat>(16.,right*.05),fy=round(h*.16);
    NSColor *tone=brand(e.brands.firstObject);
    CGFloat title=16+7*room;
    auto sash=[NSBezierPath bezierPath];
    auto height=title*.71;
    [sash moveToPoint:{inset,fy+height*.5}];
    [sash lineToPoint:{inset+height*.46,fy-height*.5}];
    [sash lineToPoint:{inset+height*.96,fy-height*.5}];
    [sash lineToPoint:{inset+height*.67,fy+height*.5}];
    [sash closePath];fill(sash,tone);
    CGFloat tx=inset+height+7;
    CGFloat idWidth=word(e.flight,tx,fy,title,navy(),NSFontWeightBold,113,0,.3);
    CGFloat nameX=tx+idWidth+10;
    CGFloat statusWidth=h<162&&!arrival?119:90;
    NSString *status=arrival?(e.domestic?@"国内到达":@"国际到达"):e.status;
    if(h<162&&!arrival&&e.gate&&e.counter.length)status=[NSString stringWithFormat:@"%@ 岛值机%@%@",e.counter,status.length?@"   ·   ":@"",status];
    word(e.carrier,nameX,fy,12+3*room,secondaryInk(),NSFontWeightMedium,
         right-inset-nameX-(status.length?statusWidth+8:0));
    word(status,right-inset,fy,12+2*room,stateInk(e),NSFontWeightSemibold,statusWidth,1);

    CGFloat cy=round(h*.46),size=std::min(60.*scale,h*.31),range=std::min(right*.303,size*2.6);
    CGFloat halfGap=range*.50+9;
    route(x+halfGap,end-halfGap,cy,18*room+5,19+10*room);
    for(int side=0;side<2;side++){
        BOOL local=side==int(arrival);
        CGFloat px=side?end:x;
        centre(local?@"KIX":e.airport,px,cy,size,navy(),NSFontWeightBold,range,1.2);
        NSString *name=local?@"大阪关西":e.city;
        NSString *english=local?@"Osaka":e.english;
        if(w>685&&room>.31&&english.length)name=[NSString stringWithFormat:@"%@  %@",name,english];
        centre(name,px,cy+size*.72,12+3*room,secondaryInk(),NSFontWeightMedium,right*.287);
    }
    CGFloat dy=cy+size*.75;
    NSString *time=[@"计划  " stringByAppendingString:orDash(e.scheduled)];
    centre(time,mid,dy-(e.estimate.length?8:0),12+3*room,secondaryInk(),NSFontWeightMedium,right*.298);
    if (e.estimate.length)centre([@"预计  " stringByAppendingString:e.estimate],mid,dy+10,
        12+3*room,amber(),NSFontWeightSemibold,right*.298);

    CGFloat sideWidth=w-right-12;
    if (arrival) {
        centre(@"实际到达   ARRIVAL",center,h*.26,11+1.5*room,secondaryInk(),NSFontWeightMedium,sideWidth,.75);
        centre(orDash(e.actual),center,h*.523,25+17*room,ice(),NSFontWeightSemibold,sideWidth);
        centre(e.actual.length?@"日本当地时间  JST":@"实际时间未记录",center,h*.755,11+room,secondaryInk(),NSFontWeightMedium,sideWidth);
        return;
    }
    BOOL assigned=e.gate>0;
    CGFloat signH=h*.60;
    if(!assigned) {
        glyph(@"airplane.departure",center,h*.25,std::min(35.,h*.2),secondaryInk());
        centre(@"登机口未记录",center,h*.48,14+2*room,navy(),NSFontWeightSemibold,sideWidth);
        centre([e.counter stringByAppendingString:@" 岛值机"],center,h*.73,12+room,secondaryInk(),NSFontWeightMedium,sideWidth);
        return;
    }
    centre(@"登机口   GATE",center,signH*.24,11+1.5*room,secondaryInk(),NSFontWeightMedium,sideWidth,1.3);
    glow(center,signH*.67,std::min((w-right)*.48,signH*.57),frost(.34));
    centre(formatted(e.gate),center,signH*.635,std::min(signH*.66,78.),ice(),NSFontWeightBold,sideWidth,-1.);
    if (h>=162) {
        NSString *g=[NSString stringWithFormat:@"2F %@  ·  %@ 岛值机",zone(e.gate),e.counter];
        centre(g,center,h*.65,11.5+room,navy(),NSFontWeightMedium,sideWidth);
    }
}
@end

// Keep native segment roles and mark the current tab with a line
// that remains perceptible independently of colour.
@interface KIXBoardTabs : NSSegmentedControl
@property(nonatomic) BOOL navigation;
@end
@implementation KIXBoardTabs {
    NSInteger _hover,_down;
    BOOL _tracking;
}
- (BOOL)isFlipped {return YES;}
- (BOOL)wantsUpdateLayer {return NO;}
- (instancetype)initWithFrame:(NSRect)r {
    if(!(self=[super initWithFrame:r]))return nil;
    _hover=_down=-1;
    self.focusRingType=NSFocusRingTypeExterior;
    [self addTrackingArea:[[NSTrackingArea alloc] initWithRect:NSZeroRect options:NSTrackingActiveInKeyWindow|
        NSTrackingInVisibleRect|NSTrackingMouseMoved|NSTrackingMouseEnteredAndExited owner:self userInfo:nil]];
    return self;
}
- (NSInteger)indexAt:(NSEvent *)event {
    NSPoint p=[self convertPoint:event.locationInWindow fromView:nil];
    return NSPointInRect(p,self.bounds)?NSInteger(p.x*self.segmentCount/NSWidth(self.bounds)):-1;
}
- (void)mouseMoved:(NSEvent *)event {
    NSInteger next=[self indexAt:event];
    if(next!=_hover){_hover=next;self.needsDisplay=YES;}
}
- (void)mouseEntered:(NSEvent *)event {[self mouseMoved:event];}
- (void)mouseExited:(NSEvent *)event {_hover=-1;self.needsDisplay=YES;}
- (void)mouseDown:(NSEvent *)event {
    _down=[self indexAt:event];_tracking=YES;
    self.needsDisplay=YES;
}
- (void)mouseDragged:(NSEvent *)event {[self mouseMoved:event];}
- (void)mouseUp:(NSEvent *)event {
    NSInteger next=[self indexAt:event];
    BOOL accept=self.enabled&&_tracking&&next>=0&&next==_down&&[self isEnabledForSegment:next];
    _tracking=NO;_down=-1;self.needsDisplay=YES;
    if (accept) {
        transition(self);
        self.selectedSegment=next;
        [self sendAction:self.action to:self.target];
    }
}
- (void)viewDidHide {_hover=_down=-1;_tracking=NO;[super viewDidHide];}
- (void)drawRect:(NSRect)dirty {
    CGFloat w=NSWidth(self.bounds)/self.segmentCount,h=NSHeight(self.bounds);
    BOOL wide=w>=71;
    for(NSInteger i=0;i<self.segmentCount;i++){
        BOOL current=i==self.selectedSegment,hot=i==_hover,down=_tracking&&_down==i;
        CGFloat mid=w*(i+.5), y=round(h*.5)+(down?1:0);
        NSColor *color=![self isEnabledForSegment:i]?wash(secondaryInk(),.4):current?ice():hot?navy():secondaryInk();
        NSString *title=[self labelForSegment:i];
        CGFloat size=_navigation?(wide?15:13):12.5;
        if(hot||down) {
            CGFloat height=std::min(h-4,_navigation?33.:25.);
            fill(glass::capsule(NSMakeRect(i*w+1,(h-height)*.5,w-2,height)),frost(down?.32:.61));
        }
        if(current){
            CGFloat len=_navigation?size*1.8:19;
            fill(roundBox(NSMakeRect(mid-len*.5,_navigation?y+size*.92:h-2,len,2),1.),ink(0x0078DE));
        }
        centre(title,mid,y,size,current?ink(0x005BB2):color,
               current?NSFontWeightSemibold:NSFontWeightMedium,w-5);
    }
}
@end

@class KIXBoardButton;
@interface KIXFlights () <NSSearchFieldDelegate>
- (void)moveBy:(NSInteger)step;
- (void)moveVertically:(NSInteger)direction;
- (void)moveFromOption:(KIXBoardButton *)button dx:(NSInteger)x dy:(NSInteger)y;
@end
namespace { enum ButtonKind { Filters, Toggle, Option, Stop, Gate, Island, Desk, Forward, More, Direction, Close }; }

@interface KIXBoardButton : KIXGlassButton
@property(nonatomic,weak) KIXFlights *owner;
@property(nonatomic,copy) NSString *code,*detail;
@property(nonatomic,strong) KIXFlightEntry *entry;
@property(nonatomic) ButtonKind style;
@property(nonatomic) BOOL chosen,expanded;
@property(nonatomic,readonly) BOOL doubleClick;
@end
@implementation KIXBoardButton
- (BOOL)isFlipped {return YES;}
- (NSRect)highlightBounds {return NSInsetRect(self.bounds,1,1);}
- (void)drawFocusRingMask {
    if (_style==Forward||_style==More) [glass::capsule(self.highlightBounds) fill];
    else [roundBox(self.highlightBounds,8) fill];
}
- (void)resetCursorRects {if(self.enabled)[self addCursorRect:self.bounds cursor:NSCursor.pointingHandCursor];}
- (void)mouseDown:(NSEvent *)event {
    _doubleClick=event.clickCount==2;
    [super mouseDown:event];
    _doubleClick=NO;
}
- (void)keyDown:(NSEvent *)event {
    if(_style==Option) {
        switch(event.keyCode){
            case 123:[_owner moveFromOption:self dx:-1 dy:0];return;
            case 124:[_owner moveFromOption:self dx:1 dy:0];return;
            case 125:[_owner moveFromOption:self dx:0 dy:1];return;
            case 126:[_owner moveFromOption:self dx:0 dy:-1];return;
        }
    }
    if(_style==Gate||_style==Stop||_style==Desk) {
        switch(event.keyCode){
            case 123:[_owner moveBy:-1];return;
            case 124:[_owner moveBy:1];return;
            case 125:[_owner moveVertically:1];return;
            case 126:[_owner moveVertically:-1];return;
            case 36:case 76:
                if(!event.isARepeat&&self.enabled) {
                    if(!self.chosen)[self sendAction:self.action to:self.target];
                    [_owner activateSelection];
                }
                return;
        }
    }
    if(event.keyCode==36||event.keyCode==76) {
        if(!event.isARepeat)[self performClick:nil];
        return;
    }
    [super keyDown:event];
}
- (void)drawRect:(NSRect)dirty {
    NSRect r=self.highlightBounds;
    BOOL active=self.enabled,down=active&&self.highlighted,hot=active&&(self.hovered||down);
    CGFloat mid=NSMidX(r),w=NSWidth(r),h=NSHeight(r),y=NSMidY(r)+(down?1:0);
    NSColor *accent=ice();
    NSColor *fg=active?(_chosen||hot?accent:navy()):wash(secondaryInk(),.54);
    NSColor *sub=active?secondaryInk():wash(secondaryInk(),.48);
    if(_style==Forward&&_entry.island.length) {
        if(!active)return;
        CGFloat radius=std::min(h*.373,w*.119)-(down?2:0);
        CGFloat cx=NSMaxX(r)-radius-1;
        CGFloat drift=hot&&!down&&!NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion?1.:0.;
        NSColor *action=ink(down?0x004B9A:hot?0x0561CB:0x066DE1);
        auto p=[NSBezierPath bezierPathWithOvalInRect:NSMakeRect(cx-radius,y-radius,radius*2,radius*2)];
        fill(p,action);stroke(p,frost(.62),.8);
        glyph(@"arrow.up.right",cx+drift,y-drift,radius*.91,NSColor.whiteColor);
        // Reserve a readable verb even for broad codes such as G20.
        CGFloat size=std::min(h*.906,w*.268);
        CGFloat end=cx-radius-w*.083;
        auto face=[NSFont systemFontOfSize:size weight:NSFontWeightMedium];
        auto attrs=@{NSFontAttributeName:face,NSForegroundColorAttributeName:hot?action:navy(),NSKernAttributeName:@(-size*.018)};
        NSSize sz=[_entry.counter sizeWithAttributes:attrs];
        CGFloat x=round(end-sz.width);
        [_entry.counter drawAtPoint:{x,round(y-sz.height*.5)-1} withAttributes:attrs];
        word(@"前往",x-w*.044,y,std::clamp(size*.247,12.,15.),secondaryInk(),NSFontWeightMedium,x-w*.056,1.);
        glass::focusContrast(p,YES);
        return;
    }
    if(_style==Forward||_style==More) {
        if(!active)return;
        CGFloat drop=hot&&!down&&!NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion?1.5:0;
        auto shape=glass::capsule(NSInsetRect(r,down?1.5:0,down?1.:0));
        fill(shape,down?wash(ice(),.16):hot?frost(.93):frost(.65));
        stroke(shape,hot?wash(ice(),.40):frost(.94),1);
        BOOL flight=_style==Forward&&_entry!=nil;
        CGFloat size=flight?std::min(17.,h*.37):h>33?14:12.5;
        NSString *label=flight?@"前往":self.title;
        CGFloat total=std::min(w-14,[label sizeWithAttributes:@{NSFontAttributeName:
            [NSFont systemFontOfSize:size weight:NSFontWeightSemibold]}].width+size*1.82);
        CGFloat end=mid+total*.5;
        centre(label,mid-size*.90,y,size,accent,NSFontWeightSemibold,total-size*1.71);
        auto arrow=[NSBezierPath bezierPath];
        CGFloat cx=end-size*.6+drop,half=size*.47;
        [arrow moveToPoint:{cx-half*1.25,y}];[arrow lineToPoint:{cx+half,y}];
        [arrow moveToPoint:{cx,y-half}];[arrow lineToPoint:{cx+half,y}];[arrow lineToPoint:{cx,y+half}];
        arrow.lineJoinStyle=NSLineJoinStyleMiter;
        stroke(arrow,accent,size*.18);
        glass::focusContrast(shape,YES);
        return;
    }
    if(_style==Filters){
        if(hot||_expanded)fill(glass::capsule(r),down?wash(ice(),.14):frost(.74));
        glyph(@"slider.horizontal.3",mid,y,18.5,fg);
        if(_chosen)dot(w-3,y-8,2.5,ice());
        return;
    }
    if(_style==Close||_style==Direction){
        if(active&&(_style==Direction||hot)) {
            auto p=glass::capsule(NSInsetRect(r,0,(h-w)*.5));
            fill(p,down?wash(ice(),.13):frost(hot?.70:.35));
            stroke(p,hot?wash(ice(),.32):frost(.81),.85);
        }
        glyph(_style==Close?@"xmark":self.tag<0?@"chevron.left":@"chevron.right",
            mid,y,14,active?fg:wash(sub,.62));
        return;
    }
    if(_style==Stop) {
        CGFloat ty=round(h*.41),x=NSWidth(self.bounds);
        if(hot||_chosen) {
            [NSGraphicsContext saveGraphicsState];
            [NSBezierPath clipRect:self.bounds];
            glow(mid,ty,std::min(w*.49,h*.40),down?wash(ice(),.18):frost(_chosen?.82:.52));
            [NSGraphicsContext restoreGraphicsState];
        }
        line(0,ty,x,ty,wash(ice(),.24),1);
        if (_chosen)line(x*.18,ty,x*.82,ty,ice(),1.5);
        dot(mid,ty,_chosen?6.2:4,NSColor.whiteColor);
        dot(mid,ty,_chosen?4.8:hot?3.5:2.5,_chosen?ice():stateInk(_entry));
        if(_chosen)dot(mid,ty,1.8,NSColor.whiteColor);
        // The arrival rail is sorted by actual time. A missing observation
        // must remain distinct from the scheduled arrival.
        NSString *time=_entry.actual.length?_entry.actual:_entry.scheduled;
        if(!_entry.counter.length&&!_entry.actual.length)time=[@"计划 " stringByAppendingString:orDash(time)];
        centre(time,mid,h*.20+(down?1:0),h>80?14:12,_chosen?ice():secondaryInk(),NSFontWeightSemibold,w-6);
        if (h>=62) {
            centre(_entry.city,mid,h*.63+(down?1:0),h>80?15:13,fg,NSFontWeightSemibold,w-5);
            centre(_entry.flight,mid,h*.861+(down?1:0),h>80?12:11,_chosen?ice():secondaryInk(),NSFontWeightMedium,w-5,.5);
        }else{
            NSString *s=[NSString stringWithFormat:@"%@  %@",_entry.airport,_entry.flight];
            centre(s,mid,h*.743,11.5,fg,NSFontWeightSemibold,w-6);
        }
        return;
    }
    if(_style==Toggle){
        if(hot||_chosen||_expanded)fill(glass::capsule(r),down?wash(ice(),.13):frost(_chosen||_expanded?.67:.38));
        centre(self.title,mid-8,y,12.5,fg,NSFontWeightMedium,w-23);
        glyph(_chosen?@"xmark":_expanded?@"chevron.up":@"chevron.down",w-11,y,_chosen?9:10,fg);
        return;
    }
    if(_style==Island){
        BOOL marker=h>=56;
        CGFloat radius=std::min({17.,w*.36,(h-(marker?23:11))*.5})+(down?-1.:hot?1.:0.);
        if(marker)y-=std::min(h*.095,6.);
        if(_chosen&&marker) {
            glow(mid,y+4,radius*1.8,wash(accent,.37));
            dot(mid,y+radius+6.5,3.75,NSColor.whiteColor);
            dot(mid,y+radius+6.5,2.5,ice());
        }
        dot(mid,y+1.,radius+1,wash(navy(),.08));
        dot(mid,y,radius+1.2,frost(active?.90:.65));
        dot(mid,y,radius,_chosen?ink(0x086DD9):hot?ink(0xC6EEFF):frost(.88));
        centre(self.title,mid,y,radius*1.03,_chosen?NSColor.whiteColor:
               active?fg:wash(secondaryInk(),.75),NSFontWeightSemibold,2*radius);
        return;
    }
    if(_style==Desk) {
        const BOOL on=_chosen&&active;
        CGFloat ty=std::round(h>=38 ? h*.362 : h*.5)+down;
        const CGFloat back=std::min({h>=38?h*.588:h*.83,32.,w*.805});
        NSRect band=NSMakeRect(2+down,ty-back*.5,w-2.-2*down,back);
        auto p=glass::capsule(band);
        if(on||hot){
            fill(p,on?ink(down?0x075B9F:0x086DD9):frost(.7));
            stroke(p,frost(.85),.75);
        }
        NSColor *text=active?fg:wash(secondaryInk(),NSWorkspace.sharedWorkspace.accessibilityDisplayShouldIncreaseContrast?.83:.59);
        centre(self.title,mid,ty,w<38?12.5:15.,on?NSColor.whiteColor:text,
               active?NSFontWeightSemibold:NSFontWeightRegular,w-4);
        return;
    }
    if(hot||_chosen) {
        CGFloat inset=_style==Gate?std::clamp((h-33)*.3,0.,6.):0;
        NSRect slot=NSInsetRect(r,down?1:0,inset+(down?1:0));
        auto p=roundBox(slot,std::min(12.,h*.36));
        fill(p,down?wash(accent,.12):frost(_chosen?.76:.47));
        stroke(p,_chosen?wash(accent,.67):frost(.87),_chosen?1.25:.8);
    }
    if(_style==Option){
        if(h>=47){
            CGFloat width=word(_code,14,y-11,17,_code.length==2?brandText(_code):ice(),NSFontWeightSemibold,w-46,0,1);
            word(_detail,21+width,y-10,11.5,sub,NSFontWeightRegular,w-width-23);
            word(self.title,14,y+10,13.5,fg,NSFontWeightMedium,w-20);
            return;
        }
        CGFloat trailing=44;
        if(_code.length==2){
            dot(10,y,3,brand(_code));
            word(self.title,19,y,13,fg,NSFontWeightMedium,w-trailing-15);
        } else {
            word(self.title,10,y,13,fg,NSFontWeightSemibold,w-trailing-8);
        }
        word(_detail,w-9,y,11.5,sub,NSFontWeightMedium,trailing-11,1);
        return;
    }
    NSString *caption=_detail;
    if(_style==Gate && caption.length && h<33){
        centre([NSString stringWithFormat:@"%@ %@",self.title,caption],mid,y,12,fg,NSFontWeightSemibold,w-2);
        return;
    }
    BOOL show=caption.length&&h>=32;
    centre(self.title,mid,y-(show?6:0),_style==Gate?17:w<38?12.5:14.5,
           _style==Gate&&caption.length&&active?ice():fg,NSFontWeightSemibold,w-4);
    if(show) {
        NSColor *legend=_chosen?accent:sub;
        centre(caption,mid,y+9,11,legend,NSFontWeightMedium,w-3);
    }
}
@end

@interface KIXGateButton : KIXBoardButton
- (NSString *)displayedFlight;
@end
@implementation KIXGateButton
- (NSString *)displayedFlight{return self.detail;}
@end

// All hit targets stay native buttons, including those over the floor cut.
static CGFloat planHeight(CGFloat h) {
    return std::max(35.,std::min({h*.41,h-65.,106.}));
}
@interface KIXCounterDiagram : KIXBoardPlane
@property(nonatomic,strong) NSImage *hall;
@property(nonatomic,copy) NSArray<KIXBoardButton *> *desks;
@end
@implementation KIXCounterDiagram
- (void)drawRect:(NSRect)dirty {
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds);
    CGFloat bar=planHeight(h),pad=w*.03;
    NSRect plan=NSMakeRect(pad,2,w-2*pad,bar-4);
    auto path=roundBox(plan,std::min(17.,bar*.23));
    [NSGraphicsContext saveGraphicsState];
    [path addClip];
    fill(path,frost(.38));
    if(_hall){
        CGFloat height=NSWidth(plan)*40/288;
        NSRect full=NSMakeRect(pad,NSMidY(plan)-height*.5,NSWidth(plan),height);
        [_hall drawInRect:full fromRect:NSZeroRect operation:NSCompositingOperationSourceOver
                 fraction:.89 respectFlipped:YES hints:nil];
    }
    [NSGraphicsContext restoreGraphicsState];
    stroke(path,frost(.85),1);
    // The number of each physical position remains explicit. Label
    // contiguous services only once. Leave gaps where the match ends.
    if(_desks.count!=28)return;
    if(NSHeight(_desks[0].frame)<40){
        CGFloat y=round(NSMaxY(_desks[0].frame));
        line(pad+5,y,w-pad-5,y,wash(navy(),.14));
        return;
    }
    for(NSInteger side=0;side<2;side++){
        for(NSInteger i=side*14;i<(side+1)*14;){
            auto first=_desks[i++];
            if(!first.detail.length)continue;
            while(i<(side+1)*14&&[_desks[i].detail isEqual:first.detail])i++;
            auto last=_desks[i-1];
            CGFloat lo=NSMinX(first.frame)+7,hi=NSMaxX(last.frame)-7;
            BOOL group=first!=last;
            CGFloat cy=round(NSMinY(first.frame)+NSHeight(first.frame)*.807);
            NSString *label=first.detail;
            if(group&&[label isEqual:@"自助"])label=@"自助托运";
            CGFloat middle=(lo+hi)*.5;
            CGFloat half=word(label,middle,cy,w<640?10.5:11.5,secondaryInk(),NSFontWeightMedium,hi-lo,.5,.1)*.5;
            if(group&&half+11<(hi-lo)*.5) {
                line(lo,cy,middle-half-7,cy,wash(secondaryInk(),.38),.65);
                line(middle+half+7,cy,hi,cy,wash(secondaryInk(),.38),.65);
            }
        }
    }
}
@end
@interface KIXGateDiagram : KIXBoardPlane
@end
@implementation KIXGateDiagram
- (void)drawRect:(NSRect)dirty {
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds);
    CGFloat left=54,right=w;
    NSInteger n=3;
    for(NSInteger z=0;z<n;z++){
        CGFloat mid=round(h*(z+.5)/n);
        NSInteger count=z?6:7;
        CGFloat unit=(right-left)/count;
        CGFloat x=left+unit*.5,end=right-unit*.5;
        line(left-14,mid,end,mid,wash(ice(),.13),.8);
        dot(left-14,mid,2.25,wash(ice(),.56));
        glow(left-14,mid,11,wash(ice(),.25));
        for (NSInteger i=0;i<count;i++) {
            CGFloat dx=x+i*unit;
            dot(dx,mid,2.2,frost(.84));
            dot(dx,mid,1.6,wash(ice(),.38));
        }
        if(z>0) {
            CGFloat y=round(h*z/n);
            line(0,y,w,y,wash(secondaryInk(),.13),.7);
        }
    }
}
@end

@implementation KIXFlights {
    NSGlassEffectView *_surface;
    NSGlassEffectView *_sheet;
    KIXBoardBacking *_body;
    KIXBoardBacking *_face;
    NSTextField *_stamp,*_summary,*_empty;
    KIXBoardTabs *_mode,*_departure,*_arrival,*_counter;
    NSSearchField *_search;
    KIXBoardButton *_dismiss,*_filters,*_otherList,*_go,*_location,*_airline,*_previous,*_next;
    KIXAirDisplay *_display;
    KIXBoardPlane *_grid,*_results,*_strip,*_options;
    KIXCounterDiagram *_floor;
    CGFloat _islandX[8];
    BOOL _loadingPlan;
    NSScrollView *_picker;
    NSArray<KIXBoardButton *> *_stops,*_islands,*_desks;
    NSArray<NSTextField *> *_zones;
    NSArray<KIXGateButton *> *_buttons;
    NSIndexSet *_available,*_matches;
    NSArray<KIXFlightEntry *> *_departures,*_arrivals,*_counters,*_rows;
    NSDictionary<NSNumber *,KIXFlightEntry *> *_assigned;
    NSDictionary<NSString *,NSString *> *_codes,*_carrierNames;
    NSCountedSet<NSString *> *_counts;
    NSString *_facet,*_departStamp,*_arrivalStamp,*_lastQuery;
    BOOL _byCarrier;
    NSInteger _gate,_selected,_lastMode,_lastScope,_perPage;
    NSInteger _optionIndex,_optionColumns;
    CGFloat _wheel;
    void (^_jump)(NSInteger);
    void (^_close)(void);
}
- (KIXBoardButton *)button:(NSView *)view kind:(ButtonKind)kind title:(NSString *)name
                         action:(SEL)action {
    auto b=[[KIXBoardButton alloc] initWithFrame:NSZeroRect];
    b.style=kind;b.title=name;b.accessibilityLabel=name;
    b.owner=self;b.target=self;b.action=action;
    [view addSubview:b];
    return b;
}
- (KIXBoardTabs *)tabs:(NSArray<NSString *> *)labels title:(NSString *)title primary:(BOOL)main {
    auto s=[[KIXBoardTabs alloc] initWithFrame:NSZeroRect];
    s.navigation=main;
    s.segmentCount=labels.count;
    s.trackingMode=NSSegmentSwitchTrackingSelectOne;
    for(NSUInteger i=0;i<labels.count;i++)[s setLabel:labels[i] forSegment:i];
    s.accessibilityLabel=title;s.selectedSegment=0;
    s.target=self;s.action=main?@selector(changedMode:):@selector(filter:);
    [_face addSubview:s];
    return s;
}
- (KIXBoardTabs *)scope {
    return _mode.selectedSegment==Counters?_counter:_mode.selectedSegment==Arrivals?_arrival:_departure;
}

- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene
                         jump:(void (^)(NSInteger))handler close:(void (^)(void))dismiss {
    if (!(self=[super initWithFrame:r])) return nil;
    _jump=[handler copy];_close=[dismiss copy];
    _surface=glass::ink(self,NSWidth(r),58,29,.76,NO);
    _sheet=glass::ink(self,NSWidth(r),NSHeight(r)-68,31,.92,NO);
    _body=[[KIXBoardBacking alloc] initWithFrame:_sheet.contentView.bounds];
    _body.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
    _body.accessibilityIdentifier=@"KIXFlightDeck";
    [_sheet.contentView addSubview:_body];
    _face=[[KIXBoardBacking alloc] initWithFrame:_surface.contentView.bounds];
    _face.autoresizingMask=NSViewWidthSizable|NSViewHeightSizable;
    _face.accessibilityIdentifier=@"KIXFlightFace";
    [_surface.contentView addSubview:_face];
    _mode=[self tabs:@[@"出发",@"到达",@"登机口",@"值机"] title:@"查找范围" primary:YES];
    // Let the native field reserve its own magnifier, text and clear
    // button insets, including while the shared field editor is active.
    _search=[[KIXFindField alloc] initWithFrame:NSMakeRect(0,0,180,30)];
    _search.delegate=self;_search.target=self;_search.action=@selector(filter:);
    _search.sendsSearchStringImmediately=YES;
    _search.sendsWholeSearchString=NO;
    _search.focusRingType=NSFocusRingTypeNone;
    _search.controlSize=NSControlSizeLarge;
    _search.font=[NSFont systemFontOfSize:13];
    _search.textColor=navy();
    _search.accessibilityLabel=@"查找航班、航司、机型、机号、机场、登机口或值机柜台";
    [_face addSubview:_search];
    _dismiss=[self button:_face kind:Close title:@"关闭航班查找 (Esc)" action:@selector(dismiss:)];
    _dismiss.toolTip=_dismiss.title;
    _filters=[self button:_face kind:Filters title:@"筛选" action:@selector(toggleFilters:)];
    _filters.accessibilityIdentifier=@"flightFilters";
    _filters.toolTip=@"筛选";
    _departure=[self tabs:scopeLabels(Departures) title:@"出发登机口" primary:NO];
    _arrival=[self tabs:scopeLabels(Arrivals) title:@"到达航线" primary:NO];
    _counter=[self tabs:scopeLabels(Counters) title:@"值机服务" primary:NO];
    _location=[self button:_face kind:Toggle title:@"目的地" action:@selector(toggle:)];
    _location.accessibilityIdentifier=@"flightLocation";
    _airline=[self button:_face kind:Toggle title:@"航司" action:@selector(toggle:)];
    _airline.accessibilityIdentifier=@"flightCarrier";

    _results=[[KIXBoardPlane alloc] initWithFrame:NSZeroRect];
    _results.accessibilityIdentifier=@"flightResults";
    _results.accessibilityRole=NSAccessibilityGroupRole;
    [_body addSubview:_results];
    _display=[[KIXAirDisplay alloc] initWithFrame:NSZeroRect];
    [self readScene:scene];
    [_mode setEnabled:_counters.count>0 forSegment:Counters];
    _display.wantsLayer=YES;
    _display.accessibilityHelp=@"可用上下键切换航班或柜位";
    [_display setAccessibilityElement:YES];
    _display.accessibilityRole=NSAccessibilityStaticTextRole;
    _display.accessibilityIdentifier=@"flightDisplay";
    [_results addSubview:_display];
    _strip=[[KIXBoardPlane alloc] initWithFrame:NSZeroRect];
    _strip.accessibilityLabel=@"切换航班";
    _strip.accessibilityHelp=@"上下键或滚动可连续选择，双击或按回车前往登机口";
    [_results addSubview:_strip];
    NSMutableArray *stops=[NSMutableArray array];
    for(NSInteger i=0;i<7;i++) {
        auto b=[self button:_strip kind:Stop title:@"" action:@selector(choose:)];
        [stops addObject:b];
    }
    _stops=stops;
    _previous=[self button:_strip kind:Direction title:@"上一组航班" action:@selector(page:)];
    _next=[self button:_strip kind:Direction title:@"下一组航班" action:@selector(page:)];
    _previous.tag=-1;_next.tag=1;
    _previous.accessibilityIdentifier=@"flightPrevious";
    _next.accessibilityIdentifier=@"flightNext";

    _floor=[[KIXCounterDiagram alloc] initWithFrame:NSZeroRect];
    _floor.accessibilityLabel=@"四楼值机岛";
    [_results addSubview:_floor];
    NSMutableArray *islands=[NSMutableArray array],*desks=[NSMutableArray array];
    for(NSInteger i=0;i<8;i++) {
        auto b=[self button:_floor kind:Island title:[NSString stringWithFormat:@"%c",int('A'+i)]
                        action:@selector(island:)];
        b.accessibilityIdentifier=[@"island." stringByAppendingString:b.title];
        [islands addObject:b];
    }
    for(NSInteger i=0;i<28;i++)[desks addObject:[self button:_floor kind:Desk title:@"" action:@selector(choose:)]];
    _islands=islands;_desks=desks;_floor.desks=desks;
    [self createGrid:_body];
    _empty=glass::text(_body,NSZeroRect,@"",15,NSFontWeightMedium);
    _empty.alignment=NSTextAlignmentCenter;_empty.textColor=secondaryInk();
    _otherList=[self button:_body kind:More title:@"" action:@selector(showOtherList:)];
    _otherList.accessibilityIdentifier=@"matchingFlights";
    _go=[self button:_body kind:Forward title:@"" action:@selector(activate:)];
    _go.accessibilityIdentifier=@"flightJump";
    _go.wantsLayer=YES;
    _summary=glass::text(_body,NSZeroRect,@"",12,NSFontWeightMedium);
    _summary.accessibilityIdentifier=@"flightSummary";
    _stamp=glass::text(_body,NSZeroRect,@"",11.5);
    _stamp.alignment=NSTextAlignmentRight;
    _stamp.textColor=_summary.textColor=secondaryInk();

    _picker=[[NSScrollView alloc] initWithFrame:NSZeroRect];
    _picker.drawsBackground=NO;
    _picker.borderType=NSNoBorder;
    _picker.hasVerticalScroller=YES;_picker.autohidesScrollers=YES;
    _picker.automaticallyAdjustsContentInsets=NO;
    _picker.hidden=YES;
    _picker.accessibilityIdentifier=@"flightFacets";
    _picker.accessibilityHelp=@"使用上下键选择，按回车应用筛选";
    _options=[[KIXBoardPlane alloc] initWithFrame:NSZeroRect];
    _picker.documentView=_options;
    [_body addSubview:_picker];
    [self changedMode:nil];
    return self;
}

- (void)readScene:(NSDictionary *)scene {
    NSDictionary *log=scene[@"flights"];
    NSMutableDictionary *codes=[NSMutableDictionary dictionary];
    // Common-use bag drop screens can show carriers outside the FIDS time window.
    NSMutableDictionary *carriers=[@{@"SQ":@"Singapore Airlines",@"OZ":@"Asiana Airlines"} mutableCopy];
    [carriers addEntriesFromDictionary:log[@"carriers"]];
    for (NSString *prefix in carriers) {
        NSString *exact=[NSString stringWithFormat:@" %@ ",prefix];
        codes[prefix]=codes[compact(carriers[prefix])]=exact;
        for (NSString *name in [aliases(prefix) componentsSeparatedByString:@" "])
            if (name.length) codes[compact(name)]=exact;
    }
    if (codes[@"NH"]) codes[@"ALLNIPPONAIRWAYS"]=codes[@"NH"];
    for (NSString *airport in log[@"airports"]) {
        NSString *exact=[NSString stringWithFormat:@" %@ ",airport];
        codes[airport]=exact;
        for (NSString *name in log[@"airports"][airport])
            if (name.length) codes[compact(name)]=exact;
    }
    _codes=[codes copy];
    _carrierNames=[carriers copy];
    NSMutableIndexSet *available=[NSMutableIndexSet indexSet];
    for (NSArray *v in scene[@"gateViews"]) {
        if (![v isKindOfClass:NSArray.class] || v.count<6) continue;
        NSInteger gate=number(v[0]);
        if (gate) [available addIndex:gate];
    }
    _available=[available copy];
    NSMutableArray *outbound=[NSMutableArray array],*inbound=[NSMutableArray array];
    NSMutableDictionary *assigned=[NSMutableDictionary dictionary];
    for (NSString *group in @[@"departures",@"international",@"domestic"]) {
        for (NSDictionary *row in log[group]) {
            KIXFlightEntry *e=[[KIXFlightEntry alloc] initWithRow:row group:group scene:scene];
            if ([group isEqual:@"departures"]) {
                [outbound addObject:e];
                if (e.gate) assigned[@(e.gate)]=e;
            } else [inbound addObject:e];
        }
    }
    NSMutableArray *desks=[NSMutableArray array];
    NSMutableDictionary<NSString *,NSNumber *> *screens=[NSMutableDictionary dictionary];
    for (NSArray *view in scene[@"counterViews"]) {
        KIXFlightEntry *e=[[KIXFlightEntry alloc] initWithCounter:view index:desks.count carriers:carriers];
        NSString *art=string(view[1]);
        e.screenIndex=-1;
        if([art hasPrefix:@"dep_lcd_desk_"]) {
            if(!screens[art])screens[art]=@(screens.count);
            e.screenIndex=screens[art].integerValue;
        }
        [desks addObject:e];
    }
    // Opposite-bank camera pairs give the centre of each check-in island.
    // Hall.jpg spans -144 to +144 metres, facing towards the apron.
    NSArray *raw=scene[@"counterViews"];
    for(int i=0;i<8;i++) {
        _islandX[i]=(i+.5)/8.;
        if(raw.count==224){
            double axis=([raw[i*28][2][0] doubleValue]+[raw[i*28+14][2][0] doubleValue])*.5;
            if (std::abs(axis)<144) _islandX[i]=.5+axis/288.;
        }
    }
    _counters=[desks copy];
    _assigned=[assigned copy];
    _departures=[outbound copy];
    _arrivals=[inbound sortedArrayUsingComparator:^NSComparisonResult(KIXFlightEntry *a,KIXFlightEntry *b) {
        NSString *u=a.actual.length ? a.actual : a.scheduled;
        return [u compare:b.actual.length ? b.actual : b.scheduled];
    }];
    NSString *day=[string(log[@"date"]) stringByReplacingOccurrencesOfString:@"-" withString:@"."];
    _departStamp=[NSString stringWithFormat:@"%@   %@ JST",day,string(log[@"asOf"])];
    _arrivalStamp=[NSString stringWithFormat:@"%@   ·   国际 %@ JST",day,string(log[@"arrivalLogAsOf"])];
}

- (NSArray<KIXFlightEntry *> *)entries {
    switch (_mode.selectedSegment) {
        case Arrivals: return _arrivals;
        case Counters: return _counters;
        case Departures: return _departures;
        default: return @[];
    }
}
- (void)createGrid:(NSView *)root {
    _grid=[[KIXGateDiagram alloc] initWithFrame:NSZeroRect];
    [root addSubview:_grid];
    NSMutableArray *buttons=[NSMutableArray array],*zones=[NSMutableArray array];
    for (NSInteger gate=1;gate<=38;gate++) {
        if (gate==1 || gate==15 || gate==27) {
            [zones addObject:glass::text(_grid,NSZeroRect,zone(gate),13,NSFontWeightMedium)];
            [zones addObject:glass::text(_grid,NSZeroRect,gate==1?@"1–14":gate==15?@"15–26":@"27–38",
                                        11,NSFontWeightRegular,YES)];
        }
        KIXFlightEntry *entry=_assigned[@(gate)];
        KIXGateButton *b=[[KIXGateButton alloc] initWithFrame:NSZeroRect];
        b.owner=self;
        b.style=Gate;
        b.tag=gate;
        b.title=formatted(gate);
        b.detail=entry.flight;
        b.target=self;
        b.action=@selector(chooseGate:);
        b.accessibilityLabel=[NSString stringWithFormat:@"%@  ·  %@ 号登机口  ·  %@",zone(gate),b.title,
            entry ? [NSString stringWithFormat:@"%@  %@",entry.flight,entry.city] : @"无航班记录"];
        b.toolTip=b.accessibilityLabel;
        [_grid addSubview:b];
        [buttons addObject:b];
    }
    _buttons=[buttons copy];
    _zones=[zones copy];
    for(NSInteger i=0;i<6;i++)_zones[i].textColor=i%2?secondaryInk():ice();
}

- (NSArray<NSString *> *)facetKeys:(KIXFlightEntry *)entry {
    if (_byCarrier) return entry.brands;
    return @[_mode.selectedSegment==Counters ? entry.island : entry.airport];
}
- (void)toggleFilters:(KIXBoardButton *)button {
    button.expanded=!button.expanded;
    button.accessibilityExpanded=button.expanded;
    if(!button.expanded&&!_picker.hidden){
        _picker.hidden=YES;
        [self updateOptions];
        [self refreshSelection];
    }
    self.needsLayout=YES;
}
- (void)toggle:(KIXBoardButton *)b {
    BOOL next=b==_airline, same=_byCarrier==next;
    if(same&&_facet) {
        _facet=nil;_picker.hidden=YES;
    } else {
        _picker.hidden=same&&!_picker.hidden;
        _byCarrier=next;_facet=nil;
    }
    _lastQuery=nil;
    [self filter:nil];
    [_options scrollPoint:NSZeroPoint];
    [self focusSearch];
}
- (void)selectFacet:(KIXBoardButton *)sender {
    _facet=sender.code;
    _picker.hidden=YES;_lastQuery=nil;
    [self filter:nil];
    [self focusSearch];
}
- (void)updateOptions {
    BOOL desk=_mode.selectedSegment==Counters;
    if (!_counts.count)_picker.hidden=YES;
    NSString *base=desk?@"值机岛":_mode.selectedSegment==Arrivals?@"始发地":@"目的地";
    NSMutableDictionary *names=[NSMutableDictionary dictionary];
    if(_byCarrier){
        for(NSString *code in _carrierNames){
            NSString *title=_carrierNames[code];
            names[code]=desk?counterCarrier(code,title):title;
        }
    }
    else for(KIXFlightEntry *e in [self entries]) {
        if(desk)names[e.island]=[e.island stringByAppendingString:@" 岛"];
        else names[e.airport]=e.city;
    }
    for(KIXBoardButton *b in @[_location,_airline]){
        BOOL on=(b==_airline)==_byCarrier;
        BOOL clear=on&&_facet;
        b.chosen=clear;
        b.enabled=_counts.count||clear;
        b.expanded=on&&!_picker.hidden;
        b.accessibilityExpanded=b.expanded;
        b.title=clear?names[_facet]:(b==_airline?@"航司":base);
        b.toolTip=b.accessibilityLabel=clear?[@"移除筛选 · " stringByAppendingString:b.title]:
            [NSString stringWithFormat:@"%@%@",on&&!_picker.hidden?@"收起":@"选择",b.title];
        b.needsDisplay=YES;
    }
    if(_picker.hidden)return;
    _optionIndex=-1;
    for(NSView *b in _options.subviews.copy)[b removeFromSuperview];
    NSArray *keys=[_counts.allObjects sortedArrayUsingSelector:@selector(compare:)];
    for(NSString *code in keys){
        KIXBoardButton *b=[self button:_options kind:Option title:names[code]?:code action:@selector(selectFacet:)];
        b.code=code;
        b.detail=[formatted([_counts countForObject:code]) stringByAppendingString:desk?@" 席":@" 班"];
        b.accessibilityIdentifier=[@"flightFacet." stringByAppendingString:code];
        b.accessibilityLabel=b.toolTip=[NSString stringWithFormat:@"%@  %@  %@",b.title,code,b.detail];
    }
    _picker.accessibilityLabel=_byCarrier&&desk?@"航司，含共用柜位":_byCarrier?@"航司":base;
    transition(_options);
}

- (void)layoutGrid {
    CGFloat group=NSHeight(_grid.frame)/3,left=54;
    for (NSInteger z=0;z<3;z++) {
        CGFloat mid=round(group*(z+.5));
        _zones[2*z].frame=NSMakeRect(3,mid-16,48,18);
        _zones[2*z+1].frame=NSMakeRect(3,mid+1,48,16);
        NSInteger cols=z?6:7;
        CGFloat width=(NSWidth(_grid.bounds)-left)/cols;
        for(NSInteger i=0;i<2*cols;i++) {
            auto b=_buttons[(z==0?0:z==1?14:26)+i];
            CGFloat x=left+width*(i%cols),y=group*(z+.5*(i/cols));
            CGFloat bh=std::min(floor(width)-4,floor(group*.5)-1);
            b.frame=NSMakeRect(round(x)+2,round(y+(group*.5-bh)*.5),floor(width)-4,bh);
        }
    }
}
- (void)layoutStrip {
    CGFloat w=NSWidth(_strip.bounds),h=NSHeight(_strip.bounds);
    _perPage=std::clamp<NSInteger>(NSInteger(w/112),4,7);
    NSInteger start=(_selected/_perPage)*_perPage;
    NSInteger shown=std::min<NSInteger>(_perPage,NSInteger(_rows.count)-start);
    BOOL arrows=NSInteger(_rows.count)>_perPage;
    _previous.hidden=_next.hidden=!arrows;
    _previous.frame=NSMakeRect(14,round((h-32)*.5),32,32);
    _next.frame=NSMakeRect(w-46,round((h-32)*.5),32,32);
    _previous.enabled=start>0;_next.enabled=start+shown<NSInteger(_rows.count);
    CGFloat width=std::min(153.,(w-94)/std::max<NSInteger>(shown,1)),left=(w-width*shown)*.5;
    for (NSInteger i=0;i<NSInteger(_stops.count);i++) {
        auto b=_stops[i];
        b.hidden=i>=shown;
        if(b.hidden)continue;
        b.tag=start+i;b.entry=_rows[b.tag];b.chosen=b.tag==_selected;
        b.frame=NSMakeRect(round(left+i*width),0,round(left+(i+1)*width)-round(left+i*width),h);
        b.accessibilitySelected=b.chosen;
        b.accessibilityIdentifier=[@"flight." stringByAppendingString:b.entry.flight];
        b.accessibilityLabel=b.toolTip=[self describe:b.entry];
        b.needsDisplay=YES;
    }
}
- (void)layoutDesks {
    CGFloat w=NSWidth(_floor.bounds),h=NSHeight(_floor.bounds);
    CGFloat bar=planHeight(h),pad=w*.03,span=w-2*pad;
    NSString *island=_rows[_selected].island;
    NSInteger numbers[28];std::fill_n(numbers,28,-1);
    int count[8]={};
    for(NSInteger j=0;j<NSInteger(_rows.count);j++){
        auto item=_rows[j];
        NSInteger key=[item.island characterAtIndex:0]-'A';
        if(key>=0&&key<8)count[key]++;
        if([item.island isEqual:island]){
            NSInteger idNumber=[item.counter substringFromIndex:1].integerValue;
            if(idNumber>=1&&idNumber<=28)numbers[idNumber-1]=j;
        }
    }
    for(NSInteger i=0;i<8;i++){
        auto b=_islands[i];
        b.chosen=[b.title isEqual:island];b.enabled=count[i]>0;
        b.accessibilitySelected=b.chosen;
        b.accessibilityLabel=[NSString stringWithFormat:@"%@ 岛，%d 个柜位",b.title,count[i]];
        b.frame=NSMakeRect(pad+(_islandX[i]-.048)*span,0,.096*span,bar);
        b.needsDisplay=YES;
    }
    CGFloat gap=std::clamp((h-bar-60)*.24,5.,12.);
    CGFloat width=span/14.,row=std::min(64.,(h-bar-gap)*.5);
    gap+=std::max(0.,(h-bar-gap-row*2)*.5);
    for(NSInteger i=0;i<28;i++){
        auto b=_desks[i];
        b.tag=numbers[i];b.enabled=b.tag>=0;b.chosen=_selected==b.tag;
        b.entry=b.enabled?_rows[b.tag]:nil;
        b.title=[island stringByAppendingString:formatted(i+1)];
        b.detail=b.entry.brands.count==1?b.entry.brands.firstObject:
            [b.entry.state isEqual:@"auto"]?@"自助":@"";
        b.accessibilityIdentifier=[@"desk." stringByAppendingString:b.title];
        b.accessibilitySelected=b.chosen;
        b.accessibilityLabel=b.toolTip=b.enabled?[self describe:b.entry]:b.title;
        CGFloat y=bar+gap+(i/14)*row;
        b.frame=NSMakeRect(pad+i%14*width,y,width,std::min(row,h-y));
        b.needsDisplay=YES;
    }
}

- (void)layout {
    [super layout];
    CGFloat w=NSWidth(self.bounds),h=NSHeight(self.bounds);
    BOOL grid=_mode.selectedSegment==Gates,desk=_mode.selectedSegment==Counters;
    BOOL open=!_picker.hidden,empty=!grid&&!_rows.count;
    CGFloat room=std::clamp((h-285.)/160.,0.,1.),header=round(37+15*room);
    BOOL expand=!grid&&_filters.expanded;
    CGFloat controls=expand?round(32+12*room):0,top=25+header+controls;
    // Keep the search field stationary while typing. Collapse only the
    // lower edge of the glass when no directory or chooser is needed.
    if(!open&&desk&&_rows.count==1)
        h=std::min(h,round(top+std::clamp(w*.23,120.,174.)+18));
    // Separate native lenses let the airport show through the gap.
    CGFloat nav=15+header+controls;
    _surface.frame=NSMakeRect(0,NSHeight(self.bounds)-nav,w,nav);
    _surface.cornerRadius=std::min(31.,nav*.5);
    _sheet.frame=NSMakeRect(0,NSHeight(self.bounds)-h,w,h-top);
    CGFloat deckHeight=h-top;
    CGFloat x=w<640?84:110,mw=std::clamp(w*.40,209.,325.),cy=8+header*.5;
    _mode.frame=NSMakeRect(x,8,mw,header);
    CGFloat filterWidth=grid?0:40;
    CGFloat fieldEnd=w-54-filterWidth;
    CGFloat fieldWidth=std::min(247.,fieldEnd-x-mw-14);
    _face.header=header;
    _face.search=NSMakeRect(fieldEnd-fieldWidth,cy-15,fieldWidth,30);
    _face.needsDisplay=YES;
    _search.frame=_face.search;
    _filters.frame=NSMakeRect(fieldEnd+4,cy-16,filterWidth,32);
    _dismiss.frame=NSMakeRect(w-49,cy-16,32,32);
    _location.hidden=_airline.hidden=!expand;
    _departure.hidden=!expand||_mode.selectedSegment!=Departures;
    _arrival.hidden=!expand||_mode.selectedSegment!=Arrivals;
    _counter.hidden=!expand||!desk;
    _filters.chosen=!grid&&(_facet.length||self.scope.selectedSegment>0);
    _filters.needsDisplay=YES;
    CGFloat bottom=deckHeight-8-(grid?38+10*room:desk?9+6*room:30+8*room);
    if(!open&&desk&&_rows.count==1)bottom=deckHeight;
    CGFloat content=bottom,width=w-16;
    _body.apron=empty?bottom:0;
    _body.needsDisplay=YES;
    CGFloat fy=nav-controls*.5-6;
    CGFloat lh=_location.chosen?98:82;
    _location.frame=NSMakeRect(20,fy-14,lh,28);
    _airline.frame=NSMakeRect(24+lh,fy-14,_airline.chosen?162:72,28);
    CGFloat sw=_mode.selectedSegment==Departures?177:desk?258:227;
    self.scope.frame=NSMakeRect(w-25-sw,fy-14,sw,28);
    // Six rows must keep their focus masks even on the smallest board.
    CGFloat pad=std::clamp((bottom-6*(h<344?26.:36.))*.5,3.,14.);
    _grid.frame=NSMakeRect(22,pad,w-44,bottom-2*pad);
    _grid.needsDisplay=YES;
    _results.frame=NSMakeRect(8,0,width,content);
    _results.hidden=grid||empty||open;
    _floor.hidden=!desk;_strip.hidden=desk||_rows.count<2;
    _go.hidden=_mode.selectedSegment==Arrivals||empty||open||!_go.enabled;
    if(grid){
        [self layoutGrid];
        _go.frame=NSMakeRect(w-195,bottom+2,170,36+6*room);
    }else if(!_results.hidden){
        CGFloat rail=_strip.hidden?0:std::min(content*.337,96.);
        BOOL single=desk&&_rows.count==1;
        _floor.hidden=!desk||single;
        CGFloat panel=desk?(single?content:std::clamp(content*.374,62.,151.)):content-rail;
        CGFloat side=desk?std::clamp(width*.427,225.,314.):std::clamp(width*.245,149.,218.);
        _display.divider=width-side;
        _display.frame=NSMakeRect(0,0,width,panel);
        _display.needsDisplay=YES;
        CGFloat ah=desk?std::clamp(panel*.716,49.,85.):std::clamp(panel*.24,32.,44.);
        CGFloat aw=desk?std::clamp(width*.39,204.,283.):std::min(side-18,106.);
        CGFloat actionY=desk?panel*.5-ah*.5:panel-ah-(panel>162?panel*.073:5);
        _go.frame=NSMakeRect(8+width-(desk?width*.034+aw:(side+aw)*.5),actionY,aw,ah);
        if(desk&&!single){
            _floor.frame=NSMakeRect(0,panel,width,content-panel);
            [self layoutDesks];
            _floor.needsDisplay=YES;
        }else if(!_strip.hidden) {
            _strip.frame=NSMakeRect(0,panel,width,rail);
            [self layoutStrip];
        }
    }
    CGFloat foot=round((bottom+deckHeight-8)*.5);
    _summary.frame=NSMakeRect(25,foot-9,grid?w-226:desk?w*.44:w*.454,20);
    _stamp.frame=NSMakeRect(w*.5-8,foot-9,w*.5-17,20);
    _summary.font=[NSFont systemFontOfSize:w<660?10.5:12 weight:NSFontWeightMedium];
    _stamp.font=[NSFont systemFontOfSize:w<660?10:11.5];
    CGFloat emptyY=content*.5-12;
    _empty.frame=NSMakeRect(28,emptyY-(_otherList.hidden?10:33),w-56,21);
    _otherList.frame=NSMakeRect(w*.5-104,emptyY,208,36);
    if(open) {
        _picker.frame=NSMakeRect(22,10,w-44,content-16);
        CGFloat fw=_picker.contentSize.width;
        NSInteger cols=_byCarrier?std::clamp<NSInteger>(fw/174,3,4):std::clamp<NSInteger>(fw/125,4,6);
        _optionColumns=cols;
        NSInteger count=(_options.subviews.count+cols-1)/cols;
        CGFloat slot=std::clamp(_picker.contentSize.height/std::max<NSInteger>(count,1),31.,84.);
        CGFloat offset=std::max(0.,(_picker.contentSize.height-count*slot)*.39);
        _options.frame=NSMakeRect(0,0,fw,slot*count+offset);
        if(content-slot*count-offset>h*.19)_body.apron=bottom;
        NSInteger i=0;
        for(NSView *v in _options.subviews){
            v.frame=NSMakeRect((i%cols)*fw/cols+1,(i/cols)*slot+1+offset,fw/cols-2,slot-2);i++;
        }
    }
}
- (void)changedMode:(id)sender {
    NSInteger mode=_mode.selectedSegment;
    BOOL incoming=mode==Arrivals,grid=mode==Gates,desk=mode==Counters;
    if(desk && !_loadingPlan) {
        _loadingPlan=YES;
        __weak KIXFlights *weakSelf=self;
        NSBundle *bundle=NSBundle.mainBundle;
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED,0),^{
            NSURL *plan=[bundle URLForResource:@"Hall" withExtension:@"jpg" subdirectory:@"MapTiles"];
            NSURL *faces=[bundle URLForResource:@"Desks" withExtension:@"png"];
            NSImage *hall=plan?[[NSImage alloc] initWithContentsOfURL:plan]:nil;
            NSImage *screens=faces?[[NSImage alloc] initWithContentsOfURL:faces]:nil;
            dispatch_async(dispatch_get_main_queue(),^{
                KIXFlights *owner=weakSelf;
                if(!owner)return;
                owner->_floor.hall=hall;
                owner->_display.screens=screens;
                owner->_floor.needsDisplay=owner->_display.needsDisplay=YES;
            });
        });
    }
    _filters.expanded=NO;
    _filters.accessibilityExpanded=NO;
    _stamp.stringValue=incoming?_arrivalStamp:_departStamp;
    _stamp.hidden=grid||desk;
    _summary.hidden=desk;
    NSString *placeholder=desk?@"柜号或航司":grid?@"登机口或航司":@"航班或航司";
    _search.placeholderAttributedString=[[NSAttributedString alloc] initWithString:placeholder
        attributes:@{NSForegroundColorAttributeName:secondaryInk(),NSFontAttributeName:[NSFont systemFontOfSize:12]}];
    _grid.hidden=!grid;
    _picker.hidden=YES;
    _filters.hidden=grid;
    _display.mode=mode;
    _results.accessibilityLabel=desk ? @"四楼值机柜台" : incoming ? @"到达历史记录" : @"出发历史记录";
    _byCarrier=NO;_facet=nil;
    _lastQuery=nil;
    [self filter:nil];
    if(sender){
        [self.window makeFirstResponder:_search];
        [_search.currentEditor setSelectedRange:NSMakeRange(_search.stringValue.length,0)];
    }
}
- (void)controlTextDidBeginEditing:(NSNotification *)obj {
    _face.editing=YES;_face.needsDisplay=YES;
}
- (void)controlTextDidEndEditing:(NSNotification *)obj {
    _face.editing=NO;_face.needsDisplay=YES;
}
- (void)showOtherList:(id)sender {
    if (_otherList.hidden) return;
    if (_otherList.tag<0) {
        if (_otherList.tag!=ClearFacet) self.scope.selectedSegment=0;
        if (_otherList.tag!=ClearScope) _facet=nil;
        _lastQuery=nil;
        [self filter:nil];
        [self focusSearch];
        return;
    }
    _mode.selectedSegment=_otherList.tag;
    if (_otherList.tag==Arrivals) _arrival.selectedSegment=0;
    else if (_otherList.tag==Counters) _counter.selectedSegment=0;
    else _departure.selectedSegment=0;
    [self changedMode:sender];
}
- (void)controlTextDidChange:(NSNotification *)note {
    if (note.object==_search) [self filter:nil];
}
- (void)filter:(id)sender {
    NSInteger mode=_mode.selectedSegment;
    KIXBoardTabs *_scope=self.scope;
    // NSSearchField also sends an action on a delay. Never let a second
    // notification reset a row the user already chose with the arrow keys.
    if (_lastMode==mode && _lastScope==self.scope.selectedSegment &&
        [_lastQuery isEqual:_search.stringValue]) return;
    if(_lastQuery&&![_lastQuery isEqual:_search.stringValue])_picker.hidden=YES;
    _lastQuery=[_search.stringValue copy];
    _lastMode=mode;
    _lastScope=self.scope.selectedSegment;
    Query q(_lastQuery,mode,_codes);
    BOOL found=NO, outsideScope=NO, outsideFacet=NO;
    if (mode==Gates) {
        NSMutableIndexSet *matches=[NSMutableIndexSet indexSet];
        for (KIXGateButton *b in _buttons) {
            NSInteger gate=b.tag;
            NSString *area=gate<=14?@"北翼 NORTH WING":gate<=26?@"主楼 MAIN TERMINAL":@"南翼 SOUTH WING";
            NSString *search=[NSString stringWithFormat:@"%@ %@",area,_assigned[@(gate)].search ?: @""];
            b.enabled=[_available containsIndex:gate] && q.matches(search,gate);
            if (b.enabled) [matches addIndex:gate];
        }
        _matches=[matches copy];
        if (![_matches containsIndex:_gate]) _gate=_matches.count ? (NSInteger)_matches.firstIndex : 0;
    } else {
        NSMutableArray *rows=[NSMutableArray array];
        NSUInteger totals[]={0,0,0};
        NSCountedSet *counts=[NSCountedSet set];
        for (KIXFlightEntry *e in [self entries]) {
            if (!q.matches(e.search,e.gate)) continue;
            found=YES;
            NSArray *codes=[self facetKeys:e];
            BOOL selected=!_facet || [codes containsObject:_facet];
            // The header counts apply the active filter. Each option count
            // instead applies the scope, so a different option stays selectable.
            NSInteger bucket;
            if (mode==Arrivals) bucket=e.domestic?2:1;
            else if (mode==Counters) bucket=[e.state isEqual:@"auto"]?2:1;
            else bucket=e.gate && [_available containsIndex:e.gate]?1:2;
            if (selected) { totals[0]++; totals[bucket]++; }
            if (self.scope.selectedSegment && self.scope.selectedSegment!=bucket) {
                outsideScope|=selected;
                continue;
            }
            for (NSString *code in codes) [counts addObject:code];
            if (selected) [rows addObject:e];
            else outsideFacet=YES;
        }
        NSArray *labels=scopeLabels(mode);
        for (NSInteger i=0;i<_scope.segmentCount;i++)
            [_scope setLabel:[NSString stringWithFormat:@"%@ %ld",labels[i],(long)totals[i]] forSegment:i];
        _rows=[rows copy];
        _counts=counts;
        _selected=_rows.count?0:-1;
    }
    _empty.hidden=mode==Gates || _rows.count>0;
    _otherList.hidden=YES;
    if (!_empty.hidden) {
        // Answer a carrier search even if it only has an arrival (e.g. ANA).
        // Do not change tabs, reinterpret a gate or jump to a parking stand.
        _empty.stringValue=mode==Counters ? @"没有匹配的值机柜台" : mode==Departures ? @"没有匹配的出发航班" : @"没有匹配的到达航班";
        if (found) {
            _otherList.title=outsideScope ? @"显示全部范围" : @"移除当前筛选";
            _otherList.tag=outsideScope ? ClearScope : outsideFacet ? ClearFacet : ClearFilters;
            _otherList.hidden=NO;
        } else if (mode!=Counters && !q.gate && q.words.count) {
            NSInteger next=mode==Arrivals ? Departures : Arrivals;
            NSInteger total=0;
            for (KIXFlightEntry *e in (next==Arrivals ? _arrivals : _departures))
                if (q.matches(e.search,e.gate)) total++;
            if (total) {
                _otherList.title=[NSString stringWithFormat:@"查看%@航班（%ld）",next==Arrivals?@"到达":@"出发",(long)total];
                _otherList.tag=next;
                _otherList.hidden=NO;
            } else if (q.words.count==1 && _carrierNames[compact(q.words.firstObject)]) {
                // Some carriers only occur on a shared bag-drop screen.
                NSString *brand=compact(q.words.firstObject);
                for (KIXFlightEntry *e in _counters) if ([e.brands containsObject:brand]) total++;
                if (total) {
                    _otherList.title=[NSString stringWithFormat:@"查看值机柜台（%ld）",(long)total];
                    _otherList.tag=Counters;
                    _otherList.hidden=NO;
                }
            } else if(counterToken(_lastQuery)) {
                NSString *target=counterToken(_lastQuery);
                for (KIXFlightEntry *e in _counters) {
                    if(![target isEqual:counterToken(e.counter)])continue;
                    _otherList.title=[NSString stringWithFormat:@"查看 %@ 值机柜台",e.counter];
                    _otherList.tag=Counters;
                    _otherList.hidden=NO;
                    break;
                }
            }
        }
    }
    [self updateOptions];
    [self refreshSelection];
}

- (NSInteger)selectedGate {
    if (_mode.selectedSegment==Gates) return [_matches containsIndex:_gate] ? _gate : 0;
    NSInteger row=_selected;
    if (_mode.selectedSegment!=Departures || row<0 || (NSUInteger)row>=_rows.count) return 0;
    NSInteger gate=_rows[row].gate;
    return gate && [_available containsIndex:gate] ? gate : 0;
}

- (KIXFlightEntry *)selectedCounter {
    NSInteger i=_selected;
    if(_mode.selectedSegment!=Counters || i<0 || (NSUInteger)i>=_rows.count || !_rows[i].island.length)return nil;
    return _rows[i];
}
- (NSString *)describe:(KIXFlightEntry *)e {
    if (e.island.length) return [NSString stringWithFormat:@"%@，%@，%@，%@，%@",
        e.counter,e.carrier,e.deskBrands,e.deskType,e.status];
    NSString *schedule=[@"计划 " stringByAppendingString:orDash(e.scheduled)];
    if(e.estimate.length)schedule=[schedule stringByAppendingFormat:@"，预计 %@",e.estimate];
    NSString *location=_mode.selectedSegment==Arrivals?
        [NSString stringWithFormat:@"%@，实际 %@",e.domestic?@"国内到达":@"国际到达",orDash(e.actual)]:
        [NSString stringWithFormat:@"%@ 岛，%@，%@",e.counter,e.gate?[formatted(e.gate) stringByAppendingString:@" 号登机口"]:@"门号未记录",e.status];
    return [NSString stringWithFormat:@"%@，%@，%@，%@，%@，%@，%@，%@",
            e.flight,e.carrier,e.city,e.english,e.airport,schedule,location,e.aircraft];
}
- (void)refreshSelection {
    NSInteger gate=[self selectedGate];
    BOOL grid=_mode.selectedSegment==Gates,desk=_mode.selectedSegment==Counters;
    KIXFlightEntry *entry=!grid&&_selected>=0&&NSUInteger(_selected)<_rows.count?_rows[_selected]:nil;
    if (_display.entry!=entry)transition(_display);
    if (_display.entry!=entry||grid)transition(_go);
    _display.entry=entry;
    _display.accessibilityLabel=entry?[self describe:entry]:@"";
    _display.needsDisplay=YES;
    _results.accessibilityValue=formatted(_rows.count);
    _go.entry=entry;
    _go.enabled=desk?entry&&self.visitCounter:gate&&_jump;
    _go.toolTip=_go.enabled?@"双击或按回车前往":nil;
    _go.title=desk&&entry?[NSString stringWithFormat:@"前往 %@",entry.counter]:
        gate?[NSString stringWithFormat:@"前往 %ld 号口",(long)gate]:@"";
    _go.accessibilityLabel=desk&&entry?[_go.title stringByAppendingString:@" 柜台"]:
        gate?[NSString stringWithFormat:@"前往 %ld 号登机口",(long)gate]:@"";
    _otherList.accessibilityLabel=_otherList.title;
    if(grid) {
        for(KIXGateButton *b in _buttons){
            b.chosen=b.tag==gate;
            b.accessibilitySelected=b.chosen;
            b.needsDisplay=YES;
        }
        KIXFlightEntry *a=_assigned[@(gate)];
        NSString *detail=a?[NSString stringWithFormat:@"%@  %@",a.flight,a.city]:@"无航班记录";
        _summary.stringValue=gate?[NSString stringWithFormat:@"2F %@   ·   %@   ·   %ld 个登机口",
            zone(gate),detail,(long)_matches.count]:@"没有匹配的登机口";
    }else if(!desk){
        _summary.stringValue=entry?[NSString stringWithFormat:@"%@   ·   %@",entry.flight,entry.aircraft]:@"";
    }
    if(desk||!_picker.hidden)_summary.stringValue=@"";
    _summary.toolTip=_summary.stringValue;_stamp.toolTip=_stamp.stringValue;
    self.needsLayout=YES;
}
- (void)choose:(KIXBoardButton *)b {
    if(!b.enabled||b.tag<0||NSUInteger(b.tag)>=_rows.count)return;
    _selected=b.tag;
    [self refreshSelection];
    if(b.doubleClick)[self activateSelection];
    else [self.window makeFirstResponder:b];
}
- (void)island:(KIXBoardButton *)b {
    for(NSInteger i=0;i<NSInteger(_rows.count);i++)if([_rows[i].island isEqual:b.title]){
        _selected=i;
        transition(_floor);
        [self refreshSelection];
        break;
    }
}
- (void)page:(KIXBoardButton *)b {
    transition(_strip);
    [self moveBy:b.tag*_perPage];
}
// Keep the field editor active while cycling through choices so typing
// always edits the query. A confirmation here applies only the filter.
- (void)moveFacet:(NSInteger)step {
    [self layoutSubtreeIfNeeded];
    NSInteger count=NSInteger(_options.subviews.count);
    if(_picker.hidden||!count)return;
    NSInteger next=_optionIndex<0?(step<0?count-1:0):
        std::clamp<NSInteger>(_optionIndex+step,0,count-1);
    for(NSInteger i=0;i<count;i++){
        auto b=(KIXBoardButton *)_options.subviews[i];
        b.chosen=next==i;
        b.accessibilitySelected=b.chosen;
        b.needsDisplay=YES;
    }
    _optionIndex=next;
    NSView *target=_options.subviews[next];
    [_options scrollRectToVisible:target.frame];
    if([self.window.firstResponder isKindOfClass:KIXBoardButton.class])
        [self.window makeFirstResponder:target];
}
- (void)moveFromOption:(KIXBoardButton *)button dx:(NSInteger)x dy:(NSInteger)y {
    NSUInteger i=[_options.subviews indexOfObjectIdenticalTo:button];
    if(i==NSNotFound)return;
    _optionIndex=NSInteger(i);
    [self moveFacet:x+y*_optionColumns];
}
- (BOOL)activateSelection {
    if ([(NSTextView *)_search.currentEditor hasMarkedText]) return NO;
    [self filter:nil];
    if(!_picker.hidden){
        if(_optionIndex>=0&&_optionIndex<NSInteger(_options.subviews.count))
            [self selectFacet:(KIXBoardButton *)_options.subviews[_optionIndex]];
        return NO;
    }
    if(_mode.selectedSegment==Counters) {
        KIXFlightEntry *e=[self selectedCounter];
        if (!e || !self.visitCounter) return NO;
        self.visitCounter(e.counterIndex,e.counter);
        return YES;
    }
    NSInteger gate=[self selectedGate];
    if (!gate || !_jump) return NO;
    _jump(gate);
    return YES;
}
- (void)activate:(id)sender { [self activateSelection]; }
- (void)dismiss:(id)sender { if (_close) _close(); }
- (void)chooseGate:(KIXGateButton *)b {
    if (_mode.selectedSegment!=Gates || ![_matches containsIndex:b.tag]) return;
    _gate=b.tag;
    [self refreshSelection];
    if (b.doubleClick) [self activateSelection];
    else [self.window makeFirstResponder:b];
}

- (void)focusSearch {
    [self.window makeFirstResponder:_search];
    [_search selectText:nil];
}
- (void)moveBy:(NSInteger)step {
    if(!_picker.hidden){[self moveFacet:step];return;}
    if (_mode.selectedSegment==Gates) {
        NSUInteger next=step>0?[_matches indexGreaterThanIndex:_gate]:[_matches indexLessThanIndex:_gate];
        if(next==NSNotFound||!next)return;
        _gate=next;
        [self refreshSelection];
        if([self.window.firstResponder isKindOfClass:KIXGateButton.class])
            [self.window makeFirstResponder:_buttons[_gate-1]];
    }else if(_rows.count) {
        _selected=std::clamp<NSInteger>(_selected+step,0,_rows.count-1);
        [self refreshSelection];
        if([self.window.firstResponder isKindOfClass:KIXBoardButton.class]){
            [self layoutSubtreeIfNeeded];
            for(KIXBoardButton *b in (_mode.selectedSegment==Counters?_desks:_stops))
                if(!b.hidden&&b.chosen){[self.window makeFirstResponder:b];break;}
        }
    }
}
- (void)moveVertically:(NSInteger)direction {
    if(_mode.selectedSegment!=Gates) {
        if(_mode.selectedSegment==Counters){
            auto e=[self selectedCounter];
            [self layoutSubtreeIfNeeded];
            if(_floor.hidden)return;
            for(KIXBoardButton *b in _desks)if(!b.hidden&&b.entry==e) {
                KIXBoardButton *choice=nil;
                CGFloat nearest=CGFLOAT_MAX;
                for(KIXBoardButton *k in _desks){
                    if(k.hidden||!k.enabled||(NSMidY(k.frame)-NSMidY(b.frame))*direction<=0)continue;
                    CGFloat dist=std::abs(NSMidX(b.frame)-NSMidX(k.frame));
                    if(dist<nearest){nearest=dist;choice=k;}
                }
                if(choice){[self choose:choice];return;}
                break;
            }
        }
        [self moveBy:direction];return;
    }
    if(!_gate)return;
    NSRect current=_buttons[_gate-1].frame;
    CGFloat closest=CGFLOAT_MAX;
    KIXGateButton *next=nil;
    for(KIXGateButton *b in _buttons) {
        CGFloat dy=NSMidY(b.frame)-NSMidY(current);
        if(!b.enabled||direction*dy<=0)continue;
        CGFloat d=std::abs(dy)*NSWidth(_grid.bounds)+std::abs(NSMidX(current)-NSMidX(b.frame));
        if(d<closest){closest=d;next=b;}
    }
    if(next)[self chooseGate:next];
}
- (void)scrollWheel:(NSEvent *)event {
    if(!_picker.hidden)return;
    if(event.momentumPhase!=NSEventPhaseNone)return;
    if(event.phase&NSEventPhaseBegan)_wheel=0;
    CGFloat x=event.scrollingDeltaX,y=event.scrollingDeltaY;
    CGFloat delta=std::abs(x)>std::abs(y)?x:y;
    _wheel+=delta;
    if(delta&&(!event.hasPreciseScrollingDeltas||std::abs(_wheel)>24)){
        [self moveBy:_wheel<0?1:-1];_wheel=0;
    }
}
- (BOOL)control:(NSControl *)control textView:(NSTextView *)editor doCommandBySelector:(SEL)command {
    // Leave candidate navigation and confirmation to the active input method.
    if (control!=_search || editor.hasMarkedText) return NO;
    if (command==@selector(moveUp:) || command==@selector(moveDown:)) {
        [self moveBy:command==@selector(moveUp:)?-1:1];
        return YES;
    }
    if (command==@selector(insertNewline:) || command==@selector(insertNewlineIgnoringFieldEditor:)) {
        [self activateSelection];
        return YES;
    }
    return NO;
}
@end
