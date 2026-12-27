// Operate the actual AppKit panel in an unordered window, including all the
// flight-number layout thresholds between the smallest safe area and 550 pt.
#import "App/Flights.hpp"
#import "App/Glass.hpp"
#include <cmath>
#include <cstdio>
#include <initializer_list>

@protocol GateLabel
- (NSString *)displayedFlight;
@end

namespace {
void check(bool ok,const char *reason,NSView *v=nil) {
    if(ok)return;
    fprintf(stderr,"controls: %s (%s)\n",reason,NSStringFromRect(v.frame).UTF8String);
    exit(1);
}
void send(NSControl *button) {
    check([button sendAction:button.action to:button.target],"unhandled action",button);
}
void verify(NSDictionary *scene) {
    auto *window=[[NSWindow alloc] initWithContentRect:NSMakeRect(-5000,-5000,900,560)
        styleMask:NSWindowStyleMaskBorderless backing:NSBackingStoreBuffered defer:NO];
    __block NSInteger selected=0;
    KIXFlights *flights=[[KIXFlights alloc] initWithFrame:NSMakeRect(0,0,800,510) scene:scene
        jump:^(NSInteger gate){selected=gate;} close:^{}];
    [window.contentView addSubview:flights];
    NSGlassEffectView *glass=(NSGlassEffectView *)flights.subviews.firstObject;
    check([glass isKindOfClass:NSGlassEffectView.class],"panel lost glass");
    check([glass.appearance.name isEqual:NSAppearanceNameAqua],"flight glass must stay light");
    NSView *face=nil;
    for(NSView *v in glass.contentView.subviews)
        if([v.accessibilityIdentifier isEqual:@"KIXFlightFace"])face=v;
    check(face!=nil,"flight content bypassed glass backing");
    NSGlassEffectView *sheet=(NSGlassEffectView *)flights.subviews.lastObject;
    NSView *deck=nil;
    for(NSView *v in sheet.contentView.subviews)
        if([v.accessibilityIdentifier isEqual:@"KIXFlightDeck"])deck=v;
    check(deck&&[sheet.appearance.name isEqual:NSAppearanceNameAqua],"results bypass light glass");
    NSSegmentedControl *mode=nil;
    NSSearchField *search=nil;
    NSTextField *summary=nil;
    NSButton *alternative=nil;
    NSView *results=nil;
    NSMutableArray<KIXGlassButton<GateLabel> *> *buttons=[NSMutableArray array];
    NSMutableDictionary *assigned=[NSMutableDictionary dictionary];
    for(NSDictionary *e in scene[@"flights"][@"departures"])
        if([e[@"gate"] isKindOfClass:NSNumber.class])assigned[e[@"gate"]]=e[@"flight"];
    for(NSView *item in [face.subviews arrayByAddingObjectsFromArray:deck.subviews]){
        if([item isKindOfClass:NSSegmentedControl.class] && [item.accessibilityLabel isEqual:@"查找范围"])
            mode=(NSSegmentedControl *)item;
        if([item isKindOfClass:NSSearchField.class])search=(NSSearchField *)item;
        if([item.accessibilityIdentifier isEqual:@"flightResults"])results=item;
        if([item.accessibilityIdentifier isEqual:@"flightSummary"])summary=(NSTextField *)item;
        if([item.accessibilityIdentifier isEqual:@"matchingFlights"])alternative=(NSButton *)item;
        for(NSView *child in item.subviews)
            if([child respondsToSelector:@selector(displayedFlight)])
                [buttons addObject:(KIXGlassButton<GateLabel> *)child];
    }
    check(mode && search && results && buttons.count==38 && assigned.count==17,"missing controls or records");
    auto count=[&]{return [results.accessibilityValue integerValue];};
    check(mode.segmentCount==4 && count()==21,"departure rail");
    check(summary && alternative && alternative.hidden,"aircraft summary and empty state");
    auto find=[&](NSString *key) -> NSControl * {
        [flights layoutSubtreeIfNeeded];
        NSMutableArray<NSView *> *queue=[NSMutableArray arrayWithObject:flights];
        while(queue.count){
            NSView *v=queue.lastObject;
            [queue removeLastObject];
            if([v.accessibilityIdentifier isEqual:key])return (NSControl *)v;
            [queue addObjectsFromArray:v.subviews];
        }
        fprintf(stderr,"missing %s\n",key.UTF8String);
        exit(1);
    };
    auto press=[&](NSString *key) {
        NSControl *v=find(key);
        check(!v.hiddenOrHasHiddenAncestor && v.enabled,"inactive control",v);
        NSPoint p=NSMakePoint(NSMidX(v.bounds),NSMidY(v.bounds));
        check([flights hitTest:[flights.superview convertPoint:p fromView:v]]==v,"unreachable control",v);
        send(v);
    };
    auto segment=[&](NSSegmentedControl *control,NSInteger index){
        [flights layoutSubtreeIfNeeded];
        NSPoint p=NSMakePoint((index+.5)*NSWidth(control.bounds)/control.segmentCount,NSMidY(control.bounds));
        NSPoint q=[control convertPoint:p toView:nil];
        auto event=[&](NSEventType type){
            return [NSEvent mouseEventWithType:type location:q modifierFlags:0 timestamp:0
                windowNumber:window.windowNumber context:nil eventNumber:1 clickCount:1 pressure:1];
        };
        [control mouseDown:event(NSEventTypeLeftMouseDown)];
        [control mouseUp:event(NSEventTypeLeftMouseUp)];
        check(control.selectedSegment==index,"tab click missed drawn label",control);
    };
    auto key=[&](NSControl *v,unsigned short code) {
        [v keyDown:[NSEvent keyEventWithType:NSEventTypeKeyDown location:NSZeroPoint modifierFlags:0
            timestamp:0 windowNumber:window.windowNumber context:nil characters:@"" charactersIgnoringModifiers:@""
            isARepeat:NO keyCode:code]];
    };
    NSControl *jump=find(@"flightJump");
    check([jump.accessibilityLabel containsString:@"18"],"initial gate button");
    press(@"flight.MU516");
    check([jump.accessibilityLabel containsString:@"32"],"timeline selection did not update action");
    send(search);
    press(@"flightJump");
    check(selected==32,"delayed search changed selection");
    key(find(@"flight.MU516"),124);
    key(find(@"flight.UO687"),36);
    check(selected==5,"keyboard moved to a stale gate");
    press(@"flightNext");
    check([find(@"flight.PR411") accessibilityLabel].length>0,"missing second flight group");
    press(@"flightPrevious");
    check([flights activateSelection]&&selected==5,"previous group did not retain column");
    check(find(@"flightLocation").hidden&&find(@"flightCarrier").hidden,"redundant filter row");
    press(@"flightFilters");
    press(@"flightLocation");
    check(find(@"flightJump").hidden&&![flights activateSelection],"picker kept hidden destination active");
    press(@"flightFacet.TPE");
    check(count()==4 && [flights activateSelection] && selected==18,"Taipei filter");
    press(@"flight.CX565");
    check(find(@"flightJump").hidden&&![flights activateSelection],"missing gate kept prior flight");
    press(@"flightLocation");
    check(count()==21,"clear destination filter");
    press(@"flightLocation");
    auto command=[&](SEL cmd) {
        return [search.delegate control:search textView:(NSTextView *)search.currentEditor doCommandBySelector:cmd];
    };
    selected=0;
    check(command(@selector(moveDown:)) && command(@selector(insertNewline:)) && !selected &&
          count()==1 && [summary.stringValue containsString:@"CZ390"],"keyboard picker activated hidden flight");
    press(@"flightLocation");
    check(command(@selector(moveDown:)) && command(@selector(insertNewline:)) && selected==32,
          "search field navigation targeted wrong flight");
    press(@"flightCarrier");
    press(@"flightFacet.TW");
    check(count()==2,"airline filter");
    press(@"flightCarrier");
    press(@"flightCarrier");
    search.stringValue=@"PR411"; send(search);
    check(find(@"flightFacets").hidden && [flights activateSelection] && selected==23,"search under open selector");
    search.stringValue=@"";
    segment(mode,1);
    check(count()==26 && find(@"flightJump").hidden,"arrivals must never expose a jump");
    NSSegmentedControl *arrival=nil,*departure=nil,*counter=nil;
    for(NSView *v in face.subviews)if([v isKindOfClass:NSSegmentedControl.class]){
        if([v.accessibilityLabel isEqual:@"到达航线"])arrival=(NSSegmentedControl *)v;
        if([v.accessibilityLabel isEqual:@"出发登机口"])departure=(NSSegmentedControl *)v;
        if([v.accessibilityLabel isEqual:@"值机服务"])counter=(NSSegmentedControl *)v;
    }
    check(arrival&&departure&&counter,"missing flight scopes");
    press(@"flightFilters");
    segment(arrival,2);check(count()==7,"domestic arrivals");
    segment(arrival,1);check(count()==19,"international arrivals");
    segment(arrival,0);segment(mode,0);
    press(@"flightFilters");
    segment(departure,1);check(count()==17,"departure gate scope");
    search.stringValue=@"CX565";send(search);
    check(!alternative.hidden&&count()==0,"gate filter omitted recovery path");
    press(@"matchingFlights");
    check(count()==1 && departure.selectedSegment==0 && ![flights activateSelection],"clear gate scope");
    search.stringValue=@"ANA";
    send(search);
    check(!alternative.hidden && count()==0 && alternative.tag==1 &&
          ![flights activateSelection],"an arrival-only airline must not acquire a stand");
    send(alternative);
    check(mode.selectedSegment==1 && alternative.hidden && [search.stringValue isEqual:@"ANA"],
          "switching to the matching arrivals lost the query");
    for(NSString *query in @[@"NH93",@"全日空",@"ANA",@"All Nippon Airways",@"全日本空輸",
                             @"JA610A",@"JA-610A",@"B763",@"767-300ER"]){
        search.stringValue=query;
        send(search);
        check(count()==1 && [summary.stringValue containsString:@"JA610A"] &&
              [summary.stringValue containsString:@"767-300ER"] &&
              [summary.stringValue containsString:@"仅航班记录"] && ![flights activateSelection],
              "ANA aircraft identity or availability");
    }
    for(NSString *group in @[@"departures",@"international",@"domestic"]){
        bool depart=[group isEqual:@"departures"];
        mode.selectedSegment=depart?0:1;
        send(mode);
        for(NSDictionary *row in scene[@"flights"][group]){
            NSString *flight=row[@"flight"];
            NSDictionary *parked=scene[@"fleet"][[row[@"gate"] description]];
            NSDictionary *air=scene[@"traffic"][flight];
            NSString *reg=(parked?:air?:row)[@"reg"];
            NSString *kind=parked?@"机位停靠":air?(depart?@"起飞演示":@"降落演示"):@"仅航班记录";
            search.stringValue=flight;
            send(search);
            if(!reg.length || ![summary.stringValue containsString:reg] ||
               ![summary.stringValue containsString:kind] || count()!=1){
                fprintf(stderr,"%s: %s (%ld rows)\n",flight.UTF8String,summary.stringValue.UTF8String,
                        (long)count());
                check(false,"flight matched wrong aircraft, service or mode");
            }
            if(!parked)check(![flights activateSelection],"inferred a gate from a repeated registration");
        }
    }
    search.stringValue=@"";
    send(search);
    check(count()==26 && ![flights activateSelection],"arrival linked to unrelated gate");
    mode.selectedSegment=2;
    send(mode);
    [flights layoutSubtreeIfNeeded];
    check(!buttons.firstObject.superview.hidden && results.hidden,"gate grid visibility");
    for(int w : {560,643,799,800,860,900})for(int h=275;h<=550;++h)@autoreleasepool{
        [flights setFrameSize:NSMakeSize(w,h)];
        [flights layoutSubtreeIfNeeded];
        check(!NSIntersectsRect(glass.frame,sheet.frame)&&NSContainsRect(flights.bounds,sheet.frame)&&NSContainsRect(flights.bounds,glass.frame),"glass bodies overlap");
        for(KIXGlassButton<GateLabel> *b in buttons){
            check(b.enabled && !b.hidden && NSContainsRect(b.superview.bounds,b.frame),"hidden gate",b);
            NSRect cap=b.highlightBounds;
            check(NSWidth(cap)>=NSHeight(cap) && NSHeight(cap)>=(h<344?23:33) &&
                  NSEqualRects(b.focusRingMaskBounds,cap),"wrong highlight or focus ring",b);
            NSString *code=assigned[@(b.tag)], *visible=b.displayedFlight;
            check(code ? [visible isEqual:code] && [b.accessibilityLabel containsString:code]
                       : !visible.length,"missing or stale flight label",b);
            for(KIXGlassButton *other in buttons)
                if(other.tag>b.tag)check(!NSIntersectsRect(b.frame,other.frame),"overlapping targets",b);
            NSPoint center=NSMakePoint(NSMidX(b.frame),NSMidY(b.frame));
            check([flights hitTest:[flights.superview convertPoint:center fromView:b.superview]]==b,"unreachable hit target",b);
        }
    }
    for(KIXGlassButton *b in buttons){
        send(b);
        selected=0;
        check([flights activateSelection] && selected==b.tag,"wrong gate destination",b);
    }
    for(NSNumber *gate in assigned){
        search.stringValue=assigned[gate];
        selected=0;
        check([flights activateSelection] && selected==gate.integerValue,"stale search match");
    }
    search.stringValue=@"KIX00000";
    check(![flights activateSelection],"empty search keeps an old selection");
    __block NSInteger deskIndex=-1;
    __block NSString *label=nil;
    flights.visitCounter=^(NSInteger index,NSString *name){deskIndex=index;label=name;};
    mode.selectedSegment=0;
    search.stringValue=@"E18";
    send(mode);
    check(!alternative.hidden && alternative.tag==3 && count()==0 &&
          ![flights activateSelection],"do not confuse E18 with a departure");
    send(alternative);
    check(mode.selectedSegment==3 && [flights activateSelection] && deskIndex==129 &&
          [label isEqual:@"E18"],"switch to check-in from a desk ID");
    search.stringValue=@"";
    send(search);
    [flights layoutSubtreeIfNeeded];
    check(mode.segmentCount==4 && count()==224 && !results.hidden &&
          !NSIntersectsRect(mode.frame,search.frame),"incomplete desk directory");
    NSButton *forward=(NSButton *)find(@"flightJump");
    check(summary.hidden && !summary.stringValue.length,"redundant check-in footnote");
    for(NSSize size:{NSMakeSize(560,275),NSMakeSize(560,386),NSMakeSize(896,275),NSMakeSize(900,550)})
    for(NSInteger i=0;i<224;i++)@autoreleasepool{
        if(!i)[flights setFrameSize:size];
        if(i%28==0){
            NSString *key=[NSString stringWithFormat:@"island.%c",int('A'+i/28)];
            NSControl *pin=find(key);
            check(NSContainsRect(pin.superview.bounds,pin.frame) && NSHeight(pin.frame)>=35 &&
                  NSWidth(pin.frame)>=38,"island control clips",pin);
            if(i){
                NSString *prior=[NSString stringWithFormat:@"island.%c",int('A'-1+i/28)];
                check(NSMaxX(find(prior).frame)<=NSMinX(pin.frame)+.01,"islands collide",pin);
            }
            press(key);
        }
        NSString *code=[NSString stringWithFormat:@"%c%ld",int('A'+i/28),1+i%28];
        press([@"desk." stringByAppendingString:code]);
        deskIndex=-1;
        press(@"flightJump");
        check([forward.title isEqual:[@"前往 " stringByAppendingString:code]] &&
              [forward.accessibilityLabel hasSuffix:[code stringByAppendingString:@" 柜台"]] &&
              NSContainsRect(deck.bounds,forward.frame),"counter button lost destination or overflowed",forward);
        check(deskIndex==i && [label isEqual:code],"wrong physical counter branch");
    }
    for(NSSize size:{NSMakeSize(560,275),NSMakeSize(560,386),NSMakeSize(640,331),
                     NSMakeSize(792,408),NSMakeSize(896,275),NSMakeSize(900,550)}) {
        [flights setFrameSize:size];
        search.stringValue=@"ANA";send(search);
        NSControl *filter=find(@"flightFilters");
        NSControl *d11=find(@"desk.D11"),*d16=find(@"desk.D16");
        check(count()==9 && counter.hidden && find(@"flightCarrier").hidden &&
              !NSIntersectsRect(mode.frame,search.frame) && !NSIntersectsRect(search.frame,filter.frame) &&
              NSContainsRect(deck.bounds,forward.frame),"crowded ANA panel");
        check(NSMinY(d16.frame)>NSMidY(d11.frame) && NSMidX(d11.frame)==NSMidX(find(@"desk.D25").frame) && NSMidX(d11.frame)>NSMidX(d16.frame),
              "service rows do not align");
        int shown=0;
        for(NSView *v in d11.superview.subviews){
            if(v.hidden || [v.accessibilityIdentifier hasPrefix:@"island."])continue;
            check([v.accessibilityIdentifier hasPrefix:@"desk."] &&
                  NSContainsRect(v.superview.bounds,v.frame) && NSHeight(v.frame)>=30,
                  "unrelated island or clipped desk",v);
            for(NSView *k in v.superview.subviews)
                if(k!=v&&!k.hidden)check(NSWidth(NSIntersectionRect(k.frame,v.frame))<.01,
                    "overlapping filtered desks",v);
            if(((NSButton *)v).enabled)shown++;
        }
        check(shown==9,"extra or missing desks");
        for(NSString *code in @[@"D11",@"D12",@"D13",@"D14",@"D16",@"D19",@"D21",@"D24",@"D27"]){
            press([@"desk." stringByAppendingString:code]);
            check([flights activateSelection]&&[label isEqual:code],"wrong ANA shortcut");
        }
        press(@"desk.D11");key(d11,125);
        check([flights activateSelection]&&[label isEqual:@"D24"],"missing closest physical auto selection");
        key(find(@"desk.D24"),126);
        check([flights activateSelection]&&[label isEqual:@"D11"],"missing vertical manual selection");
        auto header=[search convertRect:search.bounds toView:flights];
        search.stringValue=@"D11";send(search);
        [flights layoutSubtreeIfNeeded];
        check([d11 isHiddenOrHasHiddenAncestor] && !forward.hidden &&
              NSContainsRect(deck.bounds,forward.frame)&&NSEqualRects([search convertRect:search.bounds toView:flights],header),
              "single-result clutter or moving entry field");
        press(@"flightFilters");press(@"flightCarrier");
        [flights layoutSubtreeIfNeeded];
        check(results.hidden && ![flights activateSelection],"filters allowed a hidden counter jump");
        press(@"flightFilters");
        check([flights activateSelection] && [label isEqual:@"D11"],"drawer failed to restore desk");
    }
    search.stringValue=@"";send(search);
    press(@"flightFilters");
    segment(counter,2);check(count()==32,"self-service scope");
    segment(counter,1);check(count()==192,"staffed scope");
    segment(counter,0);
    press(@"flightLocation");press(@"flightFacet.E");
    check(count()==28,"check-in island filter");
    press(@"flightLocation");
    press(@"flightCarrier");press(@"flightFacet.NH");
    check(count()==9,"shared desk carrier filter");
    press(@"flightCarrier");
    check(count()==224,"clear desk carrier filter");
    for(int i=0;i<224;i++){
        NSString *code=[NSString stringWithFormat:@"%c%d",'A'+i/28,1+i%28];
        search.stringValue=code;
        deskIndex=-1;
        selected=0;
        check([flights activateSelection] && count()==1 && deskIndex==i &&
              !selected && [label isEqual:code],"wrong check-in desk or gate");
    }
    for(NSString *test in @[@"D12",@"d-12",@"D 12",@"Ｄ１２",@"D12号柜台",@"全日空 公务舱",@"ANA D12",@"全日空 商務艙",@"NH Business Class",@"ANA ビジネスクラス"]){
        search.stringValue=test;
        check([flights activateSelection] && [label isEqual:@"D12"] && count()==1,
              "desk aliases lost exact selection");
    }
    for(NSString *test in @[@"ANA Diamond",@"全日空 钻石会员",@"NH ダイヤモンド"]){
        search.stringValue=test;
        check([flights activateSelection] && [label isEqual:@"D11"] && count()==1,
              "ANA Diamond desk identity");
    }
    for(NSString *bad in @[@"D00",@"G29",@"X21",@"Gate 12",@"登机口12",@"#",@"E18 ANA"]){
        search.stringValue=bad;
        check(![flights activateSelection] && count()==0,"invalid desk retained a jump target");
    }
    for(NSArray *pair in @[@[@"D",@28],@[@"H",@28],@[@"G12",@1],@[@"SBD",@32],
                            @[@"自助托运",@32],@[@"人工柜台",@192],@[@"熄屏",@124],
                            @[@"中国国航",@3],@[@"CA",@3],@[@"国航 航班与目的地",@2],
                            @[@"NH",@9],@[@"ANA",@9],@[@"全日空",@9],@[@"国泰",@7],
                            @[@"新航",@5],@[@"Asiana Airlines",@5],@[@"Singapore Airlines",@5],@[@"国泰 头等舱",@2]]){
        search.stringValue=pair[0];
        send(search);
        if(count()!=[pair[1] integerValue]){
            fprintf(stderr,"%s returned %ld\n",[pair[0] UTF8String],(long)count());
            check(false,"wrong desk group or carrier");
        }
    }
    mode.selectedSegment=2;
    search.stringValue=@"G12";
    send(mode);
    selected=0;
    check([flights activateSelection] && selected==12,"G12 should still find gate 12 on gates tab");
    mode.selectedSegment=0;
    search.stringValue=@"CZ390";
    send(mode);
    selected=0;
    check([flights activateSelection] && selected==20,"counter search leaked into departure results");
    // Additional keyboard and layout checks for the two-piece sign.
    int boards=0,manual=0,composition=0;
    for(NSSize size:{NSMakeSize(560,275),NSMakeSize(560,364),NSMakeSize(640,331),
                     NSMakeSize(792,408),NSMakeSize(896,275),NSMakeSize(900,550)}) {
        [flights setFrameSize:size];
        search.stringValue=@"";
        segment(mode,3);
        [flights focusSearch];
        NSTextView *editor=(NSTextView *)search.currentEditor;
        check(editor!=nil&&window.firstResponder==editor,"search did not acquire field editor");
        [editor insertText:@"全日空" replacementRange:NSMakeRange(0,editor.string.length)];
        [flights layoutSubtreeIfNeeded];
        check(count()==9&&[search.stringValue isEqual:@"全日空"],"real editor did not dispatch Chinese input");
        [flights focusSearch];
        check(editor.selectedRange.location==0 && editor.selectedRange.length==3,"Find action missed the existing query");
        [editor setMarkedText:@"D11" selectedRange:NSMakeRange(3,0) replacementRange:NSMakeRange(0,3)];
        deskIndex=-1;
        check(editor.hasMarkedText && ![flights activateSelection] &&
              !command(@selector(moveDown:))&&!command(@selector(insertNewline:))&&deskIndex==-1,
              "composition activated an unfinished candidate");
        [editor insertText:@"全日空" replacementRange:editor.markedRange];
        check(!editor.hasMarkedText&&count()==9,"commit lost search");
        check(command(@selector(moveDown:))&&command(@selector(insertNewline:))&&[label isEqual:@"D12"],
              "arrow/return after IME commit failed");
        [editor insertText:@"D11" replacementRange:NSMakeRange(0,editor.string.length)];
        check(count()==1&&command(@selector(insertNewline:))&&[label isEqual:@"D11"],"typed commit failed");
        [editor insertText:@"" replacementRange:NSMakeRange(0,editor.string.length)];
        check(count()==224,"clearing field left a filter");
        composition++;
        [window makeFirstResponder:nil];
        for(int expanded:{0,1}){
            if(expanded)press(@"flightFilters");
            for(NSString *query in @[@"",@"ANA",@"全日空",@"中国国航",@"自助托运",@"NH Business Class",@"D99"]){
                search.stringValue=query;send(search);
                [flights layoutSubtreeIfNeeded];
                check(!NSIntersectsRect(glass.frame,sheet.frame)&&NSContainsRect(flights.bounds,sheet.frame)&&NSContainsRect(flights.bounds,glass.frame),"layer overlap on filtered check-in");
                if(!NSContainsRect(sheet.bounds,deck.frame))fprintf(stderr,"sheet=%s inner=%s face=%s size=%s expanded=%d query=%s\n",NSStringFromRect(sheet.bounds).UTF8String,NSStringFromRect(sheet.contentView.bounds).UTF8String,NSStringFromRect(deck.frame).UTF8String,NSStringFromSize(size).UTF8String,expanded,query.UTF8String);
                check([sheet.contentView.subviews containsObject:deck]&&NSContainsRect(sheet.bounds,deck.frame),"body outside result pane",deck);
                check(NSContainsRect(face.bounds,search.frame)&&!NSIntersectsRect(search.frame,mode.frame),"search overflow");
                NSArray *visible=face.subviews;
                for(NSControl *v in visible){
                    if(v.hidden)continue;
                    check(NSContainsRect(face.bounds,v.frame),"header overflow",v);
                    for(NSControl *u in visible)if(u!=v&&!u.hidden)
                        check(!NSIntersectsRect(v.frame,u.frame),"header controls overlap",v);
                }
                boards++;
                if(!count()){
                    check(forward.hidden&&![flights activateSelection],"bad desk jumped");
                    continue;
                }
                if(count()==1)continue;
                NSControl *chosen=nil;
                int labels=0,pins=0,enabled=0;
                NSControl *first=nil;
                for(NSView *group in results.subviews)for(NSButton *b in group.subviews){
                    if([b isHiddenOrHasHiddenAncestor])continue;
                    check(NSContainsRect(group.bounds,b.frame),"hit area outside directory",b);
                    if([b.accessibilityIdentifier hasPrefix:@"island."]){pins++;continue;}
                    check([b.accessibilityIdentifier hasPrefix:@"desk."],"unexpected visible control",b);
                    check(NSWidth(b.frame)>=35&&NSHeight(b.frame)>=29.99,"physical target too small",b);
                    if(b.enabled)enabled++;
                    if(b.accessibilitySelected)chosen=b;
                    if(!first)first=b;
                    labels++;manual++;
                }
                check(labels==28&&pins==8&&chosen&&enabled,"physical context disappeared");
                if([query isEqual:@"ANA"]||[query isEqual:@"全日空"]){
                    check(enabled==9,"ANA enabled count differs from visible contacts");
                    NSRect pin=find(@"island.D").frame;
                    check(NSMinY(first.frame)-NSMaxY(pin)>=4.99,"desktop touch targets abut the map",first);
                    key(find(@"desk.D11"),125);
                    key(find(@"desk.D24"),126);
                    check([flights activateSelection]&&[label isEqual:@"D11"],"physical keyboard return missed closest slot");
                }
            }
            if(expanded)press(@"flightFilters");
        }
    }
    printf("Split panel: %d editor composition paths, %d filtered layouts and %d physical desk frames\n",composition,boards,manual);
    check(!window.visible,"control test registered a visible window");
    printf("Flight board: native tabs, timeline clicks, key navigation, grouping, filters, scope recovery\n");
    printf("Check-in: 4 × 8 island selectors, 6 × 9 filtered ANA hits, 4 × 224 physical button hits + 224 typed targets, explicit G12, mixed CJK, service/airline filters and return to gate\n");
    printf("AppKit: 1656 layouts, 62928 gate hit targets, 38 jumps, 17 stand lookups, 47 aircraft records, 9 ANA queries\n");
}
}
int main(int argc,const char **argv) {
    @autoreleasepool{
        if(argc!=2)return 2;
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
        NSData *data=[NSData dataWithContentsOfFile:@(argv[1])];
        check(data.length,"missing KIX.json");
        verify([NSJSONSerialization JSONObjectWithData:data options:0 error:nil]);
    }
    return 0;
}
