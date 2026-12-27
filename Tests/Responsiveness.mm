// Standalone ObjC++ target. Link AppKit, Foundation, CoreGraphics, QuartzCore,
// MetalKit and Metal with ARC and -ISource. Do not link KIX objects.
// The controller and all event routing come from the production translation
// unit. The window is never ordered, no event is posted, and no app is run.
#import "App/Glass.hpp"
#import "App/RouteMap.hpp"
#import "App/Flights.hpp"
#import "Experience.hpp"
#import "World/World.hpp"
#import <Carbon/Carbon.h>
#import <objc/runtime.h>
#include <cstdio>

namespace {
unsigned passed,failed,captures;
void check(bool ok, const char* label) {
    if(ok)++passed;
    else { ++failed; fprintf(stderr,"FAIL %s\n",label); }
}
}

// Stop *after* the production KIXWindow has routed an event to super. Letting
// AppKit track a button here would wait for an actual mouse-up from the OS.
@interface KIXTestEventSink : NSWindow
@property(nonatomic) BOOL forwarded,focused,lit,mini,displayed;
- (BOOL)ordered;
@end
@implementation KIXTestEventSink
- (void)sendEvent:(NSEvent *)event { self.forwarded=YES; }
- (BOOL)isKeyWindow {return self.focused;}
- (BOOL)isVisible {return self.displayed;}
- (BOOL)ordered {return [super isVisible];}
- (BOOL)isMiniaturized {return self.mini;}
- (NSWindowOcclusionState)occlusionState {return self.lit?NSWindowOcclusionStateVisible:0;}
- (void)disableCursorRects { ++captures; }
- (void)enableCursorRects {}
@end
@interface KIXTestInputApplication : NSApplication
@property(nonatomic) BOOL engaged,concealed;
@end
@implementation KIXTestInputApplication
- (BOOL)isActive {return self.engaged;}
- (BOOL)isHidden {return self.concealed;}
@end
@interface KIXTestCursorSink : NSObject
@end
@implementation KIXTestCursorSink
+ (void)hide {++captures;}
+ (void)unhide {}
@end

// Shadow defaults only in the included controller. A fresh in-memory domain
// exercises normal reads and writes without looking up any player's settings.
static NSMutableDictionary<NSString *,NSNumber *> *settings;
static NSString *observedKey(NSString *key) {
#if KIX_FIRST_PERSON_ONLY
    check(![key isEqual:@"PlayerView"] && ![key isEqual:@"ShowBody"],
          "first-person trial accessed a character preference");
#endif
    return key;
}
@interface KIXTestDefaults : NSObject
+ (instancetype)standardUserDefaults;
@end
@implementation KIXTestDefaults
+ (instancetype)standardUserDefaults {static auto store=[KIXTestDefaults new];return store;}
- (double)doubleForKey:(NSString *)key {return settings[observedKey(key)].doubleValue;}
- (void)setDouble:(double)value forKey:(NSString *)key {settings[observedKey(key)]=@(value);}
- (NSInteger)integerForKey:(NSString *)key {return settings[observedKey(key)].integerValue;}
- (void)setInteger:(NSInteger)value forKey:(NSString *)key {settings[observedKey(key)]=@(value);}
- (BOOL)boolForKey:(NSString *)key {return settings[observedKey(key)].boolValue;}
- (void)setBool:(BOOL)value forKey:(NSString *)key {settings[observedKey(key)]=@(value);}
- (id)objectForKey:(NSString *)key {return settings[observedKey(key)];}
@end

// Protection even when running this test against the pre-fix implementation.
#define CGAssociateMouseAndMouseCursorPosition(v) ((v)?kCGErrorSuccess:(++captures,kCGErrorSuccess))
#define NSCursor KIXTestCursorSink
#define NSWindow KIXTestEventSink
#define NSUserDefaults KIXTestDefaults
#define main KIXUnusedEntryPoint
#import "App/main.mm"
#undef main
#undef NSUserDefaults
#undef NSWindow
#undef NSCursor
#undef CGAssociateMouseAndMouseCursorPosition

// The only scene result these tests need is acceptance of a frame. Avoid
// loading the airport, initializing the GPU, or connecting to an audio device.
static unsigned renders;
static bool acceptsFrame=true;
static Input lastInput;
static double lastDT;
static Pose testPose;
static int destination=-1,warped=-1;
static bool thirdPersonView=false,guided=false;
static bool showBody=false,miniAvatar=false,planAvatar=false;
static unsigned viewSwitches;
static NSString *testLocation=@"关西机场站";
static double offset=0;
static bool audioRequested=false, audioAvailable=false, audioError=false;
struct Experience::Core {};
Experience::Experience(MTKView *) {}
Experience::~Experience()=default;
bool Experience::draw(MTKView*,double dt,Input in){++renders;lastDT=dt;lastInput=in;return acceptsFrame;}
bool Experience::sound(bool on){audioRequested=on;return on;}
bool Experience::soundReady() const{return audioRequested && audioAvailable;}
bool Experience::soundFailed() const{return audioRequested && audioError;}
int Experience::trainDestination() const{return destination;}
double Experience::trainOffset() const{return offset;}
NSString* Experience::location() const{return testLocation;}
int Experience::count() const{return 0;}
NSString* Experience::name(int) const{return @"";}
NSDictionary* Experience::scene() const{return @{};}
const Pose& Experience::pose() const{return testPose;}
void Experience::warp(int index){warped=index;}
bool Experience::warpGate(int){return false;}
bool Experience::warpCounter(int){return false;}
bool Experience::watch(int){return false;}
bool Experience::window(int){return false;}
bool Experience::canZoom() const{return false;}
#if !KIX_FIRST_PERSON_ONLY
void Experience::thirdPerson(bool enabled){thirdPersonView=enabled;++viewSwitches;}
void Experience::showPlayer(bool enabled){showBody=enabled;}
#endif
bool Experience::inTower() const{return false;}
int Experience::following() const{return -1;}
double Experience::zoom() const{return 1;}
void Experience::magnify(double){}
void Experience::reset(){}
void Experience::quality(int){}
void Experience::exposure(float){}
float Experience::exposure() const{return 0;}
Stats Experience::stats() const{return {};}
void Experience::tour(bool on){guided=on;}
bool Experience::touring() const{return guided;}
bool Experience::tourFailed() const{return false;}
NSString* Experience::action() const{return nil;}
int Experience::busDestination() const{return 0;}
bool Experience::inLift() const{return false;}
int Experience::liftFloor() const{return -1;}
bool Experience::callLift(int,bool){return false;}
void Experience::interact(){}
int runHeadless(int,const char**){return 2;}

#import "App/Glass.mm"

// Keep the real HUD and controller. Map spies record update order and which
// canvas receives train state. Flights and map rendering have separate tests.
struct MapFeed {
    NSUInteger updates=0,follows=0;
    bool pending=false;
    NSInteger station=-1;
    double distance=0;
    Pose pose{};
    void train(NSInteger stop,double x){
        check(!pending,"map received train state twice before a position");
        pending=true;station=stop;distance=x;
    }
    void position(double x,double y,double z,double yaw){
        check(pending,"map received position before train state");
        pending=false;pose={x,y,z,yaw,0};++updates;
    }
    bool current() const {
        return updates>0 && !pending && station==destination && distance==offset &&
               pose.x==testPose.x && pose.y==testPose.y && pose.z==testPose.z && pose.yaw==testPose.yaw;
    }
};
static MapFeed miniFeed,planFeed;
using ActivatePin=void (^)(NSInteger);
@interface KIXRouteMap ()
@property(nonatomic,copy) ActivatePin tap;
@property(nonatomic) NSUInteger keyPresses,keyReleases;
@end
@implementation KIXMiniMap
+ (NSSize)preferredSizeForAvailableSize:(NSSize)s {
    CGFloat d=std::min({208.,floor(s.width),floor(s.height)});
    return d>=168 ? NSMakeSize(d,d) : NSZeroSize;
}
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene jump:(ActivatePin)handler {
    // The compact plan deliberately ignores the legacy jump callback.
    return [super initWithFrame:r];
}
- (NSView *)hitTest:(NSPoint)p {
    auto q=[self convertPoint:p fromView:self.superview];
    if(std::hypot(q.x-NSMidX(self.bounds),q.y-NSMidY(self.bounds))>NSWidth(self.bounds)*.5)return nil;
    return [super hitTest:p];
}
- (void)setTileDirectory:(NSURL *)url {}
- (void)setAvatarEnabled:(BOOL)enabled {miniAvatar=enabled;}
- (NSInteger)levelAtX:(double)x y:(double)y z:(double)z {return 2;}
- (void)setTrainDestination:(NSInteger)d offset:(double)x {miniFeed.train(d,x);}
- (void)updateX:(double)x y:(double)y z:(double)z yaw:(double)yaw {
#if KIX_FIRST_PERSON_ONLY
    check(!miniAvatar && yaw==testPose.yaw,"mini map lost first-person direction arrow");
#endif
    miniFeed.position(x,y,z,yaw);
}
@end
@implementation KIXRouteMap
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene jump:(ActivatePin)handler {
    if((self=[super initWithFrame:r]))self.tap=handler;
    return self;
}
- (void)setTrainDestination:(NSInteger)d offset:(double)x {planFeed.train(d,x);}
- (void)updateX:(double)x y:(double)y z:(double)z yaw:(double)yaw {
#if KIX_FIRST_PERSON_ONLY
    check(!planAvatar && yaw==testPose.yaw,"plan map lost first-person direction arrow");
#endif
    planFeed.position(x,y,z,yaw);
}
- (void)followPlayer {++planFeed.follows;}
- (void)setAvatarEnabled:(BOOL)enabled {planAvatar=enabled;}
- (void)setTileDirectory:(NSURL *)url {}
- (BOOL)acceptsFirstResponder {return YES;}
- (BOOL)handleMapKey:(NSEvent *)e {
    if(e.modifierFlags & (NSEventModifierFlagCommand|NSEventModifierFlagControl|NSEventModifierFlagOption))return NO;
    switch(e.keyCode) {
        case kVK_UpArrow: case kVK_LeftArrow: case kVK_RightArrow: case kVK_DownArrow:
        case kVK_ANSI_LeftBracket: case kVK_ANSI_RightBracket:
        case kVK_ANSI_Equal: case kVK_ANSI_Minus:
        case kVK_Return: case kVK_Space: break;
        default:return NO;
    }
    if(e.type==NSEventTypeKeyDown)++self.keyPresses;
    else if(e.type==NSEventTypeKeyUp)++self.keyReleases;
    else return NO;
    return YES;
}
@end
@implementation KIXFlights
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene jump:(ActivatePin)handler close:(void (^)(void))dismiss {
    return [super initWithFrame:r];
}
- (void)focusSearch {}
- (BOOL)activateSelection {return NO;}
@end

// Native event methods, no Metal device or display link.
@interface KIXTestSceneView : KIXSceneView
@property(nonatomic) BOOL stopped;
@end
@implementation KIXTestSceneView
- (BOOL)isPaused {return self.stopped;}
- (void)setPaused:(BOOL)value {self.stopped=value;}
- (void)disableDrawing {[super setPaused:YES];}
@end

// NSEvent exposes no public factory for trackpad phase, momentum, and
// direction. These local events are passed only to the controller.
@interface KIXTestMotion : NSObject
@property(nonatomic) NSPoint locationInWindow;
@property(nonatomic) NSEventType type;
@property(nonatomic) CGFloat deltaX,deltaY,scrollingDeltaX,scrollingDeltaY;
@property(nonatomic) BOOL hasPreciseScrollingDeltas,isDirectionInvertedFromDevice;
@property(nonatomic) NSEventPhase phase,momentumPhase;
@property(nonatomic) NSEventModifierFlags modifierFlags;
@property(nonatomic) NSInteger buttonNumber;
@property(nonatomic,weak) NSWindow* window;
@end
@implementation KIXTestMotion @end

// Test Escape while the search editor is composing, without invoking an IME.
@interface KIXTestComposer : NSView
@property(nonatomic) BOOL composing;
@end
@implementation KIXTestComposer
- (BOOL)acceptsFirstResponder {return YES;}
- (BOOL)hasMarkedText {return self.composing;}
@end

// The nested menu callback is simulated. The production code still enters
// its pause and cleanup paths, including cancellation and exceptional exit.
@interface KIXTestLiftPicker : NSMenu
@property(nonatomic,copy) void (^duringMenu)(void);
@end
@implementation KIXTestLiftPicker
- (BOOL)popUpMenuPositioningItem:(NSMenuItem *)item atLocation:(NSPoint)pt inView:(NSView *)view {
    self.duringMenu();
    return NO;
}
@end

// Send directly to the controller's own window. Nothing enters the system queue.
static bool keyEvent(KIXWindow *window,unsigned short code,BOOL down,BOOL repeat=NO,NSEventModifierFlags mods=0){
    NSString *text=@"";
    switch(code) {
        case kVK_ANSI_Q:text=@"q";break;
        case kVK_ANSI_W:text=@"w";break;
        case kVK_ANSI_A:text=@"a";break;
        case kVK_ANSI_S:text=@"s";break;
        case kVK_ANSI_D:text=@"d";break;
        case kVK_ANSI_M:text=@"m";break;
        case kVK_ANSI_V:text=@"v";break;
        case kVK_ANSI_G:text=@"g";break;
        case kVK_ANSI_1:text=@"1";break;
        case kVK_ANSI_2:text=@"2";break;
        case kVK_Tab:text=@"\t";break;
        case kVK_Return:text=@"\r";break;
        case kVK_Space:text=@" ";break;
        case kVK_Escape:text=@"\x1b";break;
        case kVK_ANSI_LeftBracket:text=@"[";break;
        case kVK_ANSI_RightBracket:text=@"]";break;
        case kVK_ANSI_Equal:text=@"=";break;
        case kVK_ANSI_Minus:text=@"-";break;
        case kVK_UpArrow:text=@"\uf700";break;
        case kVK_DownArrow:text=@"\uf701";break;
        case kVK_LeftArrow:text=@"\uf702";break;
        case kVK_RightArrow:text=@"\uf703";break;
    }
    window.forwarded=NO;
    [window sendEvent:[NSEvent keyEventWithType:down?NSEventTypeKeyDown:NSEventTypeKeyUp location:NSZeroPoint
        modifierFlags:mods timestamp:CACurrentMediaTime() windowNumber:window.windowNumber context:nil
        characters:text charactersIgnoringModifiers:text isARepeat:repeat keyCode:code]];
    return !window.forwarded;
}

// AppKit completes glass fade-outs on the main run loop. Wait only for the
// outgoing layer, with a bound, before testing what is underneath it.
static void awaitDismissal(NSView *view) {
    const double deadline=CACurrentMediaTime()+.8;
    while(!view.hidden && CACurrentMediaTime()<deadline)
        [NSRunLoop.currentRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:.01]];
    check(view.hidden && !view.alphaValue,"panel did not finish dismissing");
}

// VoiceOver reads the exposed element, often an NSButtonCell. Its label
// must not fall back to the (possibly unrelated) SF Symbol description.
static bool matchingName(KIXGlassButton *button){
    id item=NSAccessibilityUnignoredDescendant(button);
    return button.accessibilityLabel.length && [[item accessibilityLabel] isEqual:button.accessibilityLabel];
}
static unsigned checkNames(NSGlassEffectView *panel){
    unsigned count=0;
    for(NSView *v in panel.contentView.subviews){
        if([v isKindOfClass:KIXGlassButton.class]){
            auto button=(KIXGlassButton *)v;
            check(matchingName(button),"AX button name differs from the controller label");
            ++count;
        }else if([v isKindOfClass:NSGlassEffectView.class])count+=checkNames((NSGlassEffectView *)v);
    }
    return count;
}

@implementation KIXController (CheckInput)
- (void)checkBlockedInput {
    // Check between down and up. Testing only after release would conceal
    // transient movement, especially when switching from a held walk key.
    auto stationary=[&](){
        auto i=[self input:1./60.];
        return !i.forward&&!i.right&&!i.yaw&&!i.pitch&&!i.pace&&!_drag;
    };
    check(stationary(),"opening a panel did not clear input");
    for(auto code:movement){
        keyEvent(_window,code,YES);
        check(stationary()&&!_keys[code],"player moved behind a panel");
        keyEvent(_window,code,YES,YES);
        check(stationary()&&!_keys[code],"movement repeated behind a panel");
        keyEvent(_window,code,NO);
    }
    NSPoint outside=NSMakePoint(4,NSMidY(_window.contentLayoutRect));
    check([_window.contentView hitTest:outside]==_scene,"no exposed scene beside overlay");
    KIXTestMotion *wheel=[KIXTestMotion new];
    wheel.window=_window;wheel.type=NSEventTypeScrollWheel;wheel.locationInWindow=outside;
    wheel.scrollingDeltaX=7;wheel.scrollingDeltaY=-3;wheel.phase=NSEventPhaseChanged;
    wheel.hasPreciseScrollingDeltas=YES;
    [self consume:(id)wheel];
    check(stationary(),"trackpad turned player behind overlay");
    check(!keyEvent(_window,kVK_ANSI_Q,YES,NO,NSEventModifierFlagCommand)&&
          !keyEvent(_window,kVK_ANSI_W,YES,NO,NSEventModifierFlagCommand),"overlay swallowed system shortcut");
}

- (void)checkCameraModes {
#if KIX_FIRST_PERSON_ONLY
    check(!class_getInstanceVariable(self.class,"_perspective") &&
          !class_getInstanceVariable(self.class,"_camera"),"character controls retained in first-person trial");
    for(NSString *name in @[@"perspective:",@"camera:",@"restorePlayerView",@"setPlayerView:"])
        check(![self respondsToSelector:NSSelectorFromString(name)],"character action still exposed");
    for(NSView *v in _settings.contentView.subviews)
        if([v isKindOfClass:NSSegmentedControl.class])
            check(v==_quality,"unexpected perspective picker in settings");
    check(_quality && _quality.superview==_settings.contentView,"missing quality picker");
    [self closePanels];
#else
    NSSegmentedControl *picker=_perspective;
    check(picker && picker.segmentCount==3 && picker.target==self && picker.action==@selector(perspective:) &&
          picker.accessibilityLabel.length,
          "display settings missing three camera choices");
    if(!picker || picker.segmentCount!=3)return;
    [self layoutHUD];
    [_window.contentView layoutSubtreeIfNeeded];
    NSPoint middle=[picker convertPoint:NSMakePoint(NSMidX(picker.bounds),NSMidY(picker.bounds)) toView:nil];
    check(NSContainsRect(_settings.contentView.bounds,picker.frame) && !NSIntersectsRect(picker.frame,_quality.frame) &&
          [[_window.contentView hitTest:middle] isDescendantOf:picker],"unreachable camera selector");
    bool returnWithBody=false;
    auto expect=[&](NSInteger mode){
        if(mode!=2)returnWithBody=mode==1;
        check(picker.selectedSegment==mode,"camera control disagrees with active view");
        check(thirdPersonView==(mode==2),"wrong camera distance");
        check(showBody==(mode!=0),"wrong first-person body state");
        check(miniAvatar==(mode!=0)&&planAvatar==miniAvatar,"mini-map and full map avatar mismatch");
        check(matchingName(_camera),"camera label not updated after view change");
        check([settings[@"PlayerView"] isEqual:@(mode)] && [settings[@"ShowBody"] isEqual:@(returnWithBody)],
              "stored view lost the return mode");
    };
    auto select=[&](NSInteger mode){
        if(_popup!=_settings)[self settings:nil];
        picker.selectedSegment=mode;
        check([picker sendAction:picker.action to:picker.target],"view picker action failed");
        expect(mode);
    };
    auto toggle=[&](NSInteger mode){
        check(keyEvent(_window,kVK_ANSI_V,YES),"view shortcut not handled");
        expect(mode);
        auto calls=viewSwitches;
        keyEvent(_window,kVK_ANSI_V,YES,YES);
        keyEvent(_window,kVK_ANSI_V,NO);
        check(calls==viewSwitches,"held V repeated camera change");
        expect(mode);
    };
    NSMutableSet *labels=[NSMutableSet set];
    for(NSInteger i=0;i<3;++i){
        NSString *name=[picker labelForSegment:i];
        if(name.length && [picker toolTipForSegment:i].length)[labels addObject:name];
    }
    check(labels.count==3,"indistinguishable camera choices");
    expect(0);
    for(NSInteger first:{1,0}){
        select(first);
        [self closePanels];
        toggle(2);
        toggle(first);
        // Showing either map, warping or resuming must preserve the choice.
        [self map:nil];expect(first);
        _map.tap(0);expect(first);
        select(2);
        [self closePanels];
        [self pauseRendering];[self resumeIfVisible];expect(2);
        toggle(first);
    }
    select(1);select(0);
    [self closePanels];
    toggle(2);toggle(0);

    // Neither UI snapshots nor scripted playthroughs should persist an
    // override. Exercise both guards with different in-memory settings.
    NSDictionary *before=[settings copy];
    for(BOOL replay:{YES,NO}){
        _uiTest=replay?nil:@"temporary";_playtest=replay?1:0;
        picker.selectedSegment=replay?2:1;
        [self perspective:picker];
        check(showBody&&miniAvatar&&planAvatar&&thirdPersonView==bool(replay)&&[before isEqual:settings],
              "temporary view override leaked into preferences");
        _uiTest=nil;_playtest=0;
        [self setPlayerView:0];
        expect(0);
    }
#endif
}

- (void)checkHUD {
    NSMenuItem *first=[NSMenuItem new],*second=[NSMenuItem new];
    first.title=@"关西机场站";first.tag=0;
    second.title=@"登机口";second.tag=17;
    _places=@[first,second];_mapShortcut=[NSMenuItem new];
    testLocation=first.title;
    miniFeed={};planFeed={};
    destination=-1;offset=0;warped=-1;
    testPose={12.5,-34.75,-11.7,.9,0};
    [self updateControls];
    NSView *root=_window.contentView;
    auto center=[](NSView *view){
        return [view convertPoint:NSMakePoint(NSMidX(view.bounds),NSMidY(view.bounds)) toView:nil];
    };
    auto activate=[](NSButton *b){return [b sendAction:b.action to:b.target];};
    [root layoutSubtreeIfNeeded];
    unsigned names=0;
    for(NSGlassEffectView *v in @[_tools,_badge,_hub,_settings,_help,_mapPanel,_lens])names+=checkNames(v);
#if KIX_FIRST_PERSON_ONLY
    check(names>=18,"missing accessible controls");
#else
    check(names>=19,"missing accessible controls");
#endif
    check([_place.title isEqual:first.title] && _place.action==@selector(map:) && _place.target==self &&
          [_place isDescendantOf:_badge],"map badge missing or not wired to map:");
    check([_place.toolTip isEqual:first.title] && first.state==NSControlStateValueOn &&
          [_place.accessibilityLabel containsString:first.title],"current location missing");
    testLocation=@"第一航站楼 · 国际到达行李提取区 · 南翼联络桥";
    [self refresh:CACurrentMediaTime()];
    check([_place.title hasSuffix:@"…"] && [_place.toolTip isEqual:testLocation] &&
          matchingName(_place) && [_place.accessibilityLabel containsString:testLocation] &&
          ceil([_place.title sizeWithAttributes:@{NSFontAttributeName:_place.font}].width)<=_place.titleAllowance,
          "truncated location lost its full accessible name or overflowed");
    testLocation=first.title;
    [self refresh:CACurrentMediaTime()];
    check(matchingName(_place)&&[_place.accessibilityLabel containsString:first.title],"AX name retained previous location");
    // One layout pass must suffice even if live glass has not resized its
    // content view yet. Verify both limits and a layout between them.
    for(NSSize size:{NSMakeSize(680,440),NSMakeSize(1260,820),NSMakeSize(980,650)}){
        [self layoutHUDInRect:NSMakeRect(0,0,size.width,size.height)];
        check(NSEqualRects(_mini.frame,NSInsetRect(_dial.bounds,8,8)),"mini-map used previous glass size");
        [root layoutSubtreeIfNeeded];
    }
    [self layoutHUD];
    [root layoutSubtreeIfNeeded];
    check([root hitTest:center(_place)]==_place && [root hitTest:center(_menuButton)]==_menuButton,
          "badge or menu button unreachable");
    check(NSContainsRect(_window.contentLayoutRect,_dial.frame) && NSContainsRect(_window.contentLayoutRect,_badge.frame)
          && !NSIntersectsRect(_dial.frame,_badge.frame) && !NSIntersectsRect(_dial.frame,_settings.frame)
          && !NSIntersectsRect(_dial.frame,_hub.frame),"mini-map conflicts with controls");
    auto d=NSWidth(_mini.frame);
    check(d>=168 && d<=208 && d==NSHeight(_mini.frame) && _dial.cornerRadius*2==NSWidth(_dial.frame)
          && NSHeight(_dial.frame)==NSWidth(_dial.frame) && _mini.superview==_dial.contentView
          && NSEqualRects(_mini.frame,NSInsetRect(_dial.contentView.bounds,8,8)),"circular mini-map fit");
    check(miniFeed.current()&&!planFeed.updates,"initial mini-map feed");
    NSPoint inside=center(_mini);
    check([root hitTest:inside]==_mini,"mini-map did not receive hits");
    check([root hitTest:[_mini convertPoint:NSMakePoint(2,2) toView:nil]]!=_mini,"mini-map swallowed outside corner");
    auto mapClick=[NSEvent mouseEventWithType:NSEventTypeLeftMouseDown location:inside modifierFlags:0
        timestamp:CACurrentMediaTime() windowNumber:_window.windowNumber context:nil eventNumber:1 clickCount:1 pressure:1];
    check(![self consume:mapClick]&&!_drag,"mini-map armed scene drag");
    check(_mini.openMap&&_map.tap,"map actions missing");
    if(!_mini.openMap||!_map.tap)return;
    check(keyEvent(_window,kVK_ANSI_W,YES)&&_keys[kVK_ANSI_W],"walk before map");
    destination=2;offset=133.75;testPose.x=114;
    auto count=miniFeed.updates;
    _mini.openMap();
    check(_mapOpen&&planFeed.follows==1&&planFeed.current()&&count==miniFeed.updates,"open map lost train or position");
    [self checkBlockedInput];
    awaitDismissal(_dial);
    check(warped==-1&&!_dial.alphaValue&&!_badge.alphaValue&&!_tools.alphaValue,"inset warped or stayed visible");
    _map.tap(-1);_map.tap(_places.count);
    check(_mapOpen&&warped==-1,"map accepted invalid anchor");
    check(_map.keyPresses==8&&_map.keyReleases==4,"map did not receive arrow down/repeat/up");
    constexpr unsigned short planKeys[]={kVK_ANSI_LeftBracket,kVK_ANSI_RightBracket,kVK_ANSI_Equal,kVK_ANSI_Minus,
                                         kVK_Return,kVK_Space};
    for(auto code:planKeys){
        auto down=_map.keyPresses,up=_map.keyReleases;
        check(keyEvent(_window,code,YES)&&keyEvent(_window,code,NO)&&
              _map.keyPresses==down+1&&_map.keyReleases==up+1,"map key not routed to visible plan");
    }
    check(_mapOpen&&warped==-1,"map navigation leaked to world");
    destination=1;offset=.5;testPose.y=9;
#if KIX_FIRST_PERSON_ONLY
    testPose.yaw=-1.25;
#endif
    [self updatePosition:39];
    check(planFeed.current()&&count==miniFeed.updates,"midway station lost");
    destination=0;offset=-70.5;testPose.x=42;
    [self updatePosition:40];
    check(planFeed.current()&&count==miniFeed.updates,"return trip reached wrong map");
    check(_nextMapFrame>40 && _nextMapFrame<=40.1,"map update did not schedule a bounded interval");
    _map.tap(1);
    check(!_mapOpen&&warped==second.tag,"full map jump ignored anchor tag");
    check(activate(_place)&&_mapOpen&&planFeed.follows==2,"badge map action did not re-center");
    _map.tap(0);
    check(!_mapOpen&&warped==first.tag,"full map jump did not dismiss panel");
    awaitDismissal(_mapPanel);
    auto arrows=_map.keyPresses;
    check(keyEvent(_window,kVK_RightArrow,YES)&&_keys[kVK_RightArrow]&&_map.keyPresses==arrows,
          "closed map intercepted camera key");
    keyEvent(_window,kVK_RightArrow,NO);
    // Reopen before the first dismissal animation completes.
    for(int i=0;i<2;++i){
        check(keyEvent(_window,kVK_ANSI_M,YES)&&_mapOpen,"map shortcut");
        check(keyEvent(_window,kVK_Escape,YES)&&!_mapOpen,"Escape failed to close map");
    }
    awaitDismissal(_mapPanel);
    check(keyEvent(_window,kVK_ANSI_2,YES)&&warped==second.tag,"numeric shortcut lost anchor tag");
    destination=-1;offset=0;testPose.x=1;
#if KIX_FIRST_PERSON_ONLY
    testPose.yaw=2.75;
#endif
    [self updatePosition:50];
    check(miniFeed.current(),"train state survived alighting");
    count=miniFeed.updates;
    _nextRefresh=_nextMapFrame=CACurrentMediaTime()+20;
    [self drawInMTKView:_scene];
    check(miniFeed.updates==count,"map refreshed on every draw");
    _nextMapFrame=0;
    [self drawInMTKView:_scene];
    check(miniFeed.updates==count+1 && _nextMapFrame>0,"map did not refresh between text updates");
    [self toggle:nil];
    count=miniFeed.updates;
    [self updatePosition:60];
    check(_hidden&&count==miniFeed.updates,"hidden HUD consumed position");
    [self toggle:nil];
    [self flights:nil];
    count=miniFeed.updates;
    [self updatePosition:70];
    check(_flightsOpen&&count==miniFeed.updates,"flight search did not suspend map updates");
    [self checkBlockedInput];
    check(!keyEvent(_window,kVK_ANSI_V,YES)&&!thirdPersonView,"typing V in search toggled camera");
    [self closePanels];
    awaitDismissal(_flights);

    // Menu controls must remain ordinary accessible AppKit hit targets.
    check(_menuButton.action==@selector(menu:) && _menuButton.target==self &&
          _menuButton.accessibilityLabel.length && [_menuButton isDescendantOf:_tools],"menu entry missing");
    check(keyEvent(_window,kVK_ANSI_W,YES)&&_keys[kVK_ANSI_W],"walk before menu");
    check(activate(_menuButton)&&!_hub.hidden&&[self tabNavigates]&&!_mapShortcut.keyEquivalent.length,
          "menu did not reserve Tab for controls");
    [self checkBlockedInput];
    [root layoutSubtreeIfNeeded];
    NSMutableSet *seen=[NSMutableSet set];
    for(NSView *v in _hub.contentView.subviews){
        if(![v isKindOfClass:KIXMenuCommand.class])continue;
        auto command=(KIXMenuCommand *)v;
#if KIX_FIRST_PERSON_ONLY
        check(![seen containsObject:NSStringFromSelector(command.action)],"duplicate first-person menu command");
        check(![command.title containsString:@"NASA"] && ![command.shortcut.uppercaseString isEqual:@"V"],
              "character command visible in first-person trial");
#endif
        check(command.enabled && command.target==self && command.action && [self respondsToSelector:command.action],
              "menu command disconnected");
        // AppKit may expose the button cell instead of the host NSButton.
        id item=NSAccessibilityUnignoredDescendant(command);
        check(command.shortcut.length && command.title.length && matchingName(command) &&
              [[item accessibilityRole] isEqual:NSAccessibilityButtonRole] && [item isAccessibilityEnabled] &&
              [[item accessibilityTitle] isEqual:command.title] && [item respondsToSelector:@selector(accessibilityPerformPress)],
              "menu command missing accessible button, name or shortcut");
        check(NSContainsRect(_hub.contentView.bounds,command.frame) && [root hitTest:center(command)]==command,
              "unreachable menu command");
        if(command.action)[seen addObject:NSStringFromSelector(command.action)];
    }
#if KIX_FIRST_PERSON_ONLY
    check([seen isEqualToSet:[NSSet setWithArray:@[@"map:",@"flights:",@"guide:",@"settings:",@"help:"]]],
          "unexpected first-person menu actions");
    [self closePanels];
    awaitDismissal(_hub);
    check(!keyEvent(_window,kVK_ANSI_V,YES,NO,NSEventModifierFlagCommand),"paste intercepted");
    check(!keyEvent(_window,kVK_ANSI_V,YES),"V still handled in first-person trial");
    keyEvent(_window,kVK_ANSI_V,YES,YES);
    keyEvent(_window,kVK_ANSI_V,NO);
    check(!viewSwitches&&!thirdPersonView&&!showBody&&!miniAvatar&&!planAvatar,
          "V changed first-person view or map arrows");
#else
    check([seen isEqualToSet:[NSSet setWithArray:@[@"map:",@"flights:",@"guide:",@"camera:",@"settings:",@"help:"]]],
          "missing menu action");
    NSString *followTitle=_camera.title;
    viewSwitches=0;
    // Check the resulting action. An unordered window may report NO even
    // after its NSButtonCell has synchronously dispatched the target.
    [NSAccessibilityUnignoredDescendant(_camera) accessibilityPerformPress];
    check(thirdPersonView&&showBody&&miniAvatar&&planAvatar&&viewSwitches==1&&[_camera.shortcut isEqual:@"V"],
          "menu camera did not switch to third person");
    check(![_camera.title isEqual:followTitle]&&[_camera.accessibilityLabel isEqual:_camera.title]&&matchingName(_camera),
          "camera accessible action stale");
    awaitDismissal(_hub);
    check(!keyEvent(_window,kVK_ANSI_V,YES,NO,NSEventModifierFlagCommand)&&viewSwitches==1,"paste toggled camera");
    check(keyEvent(_window,kVK_ANSI_V,YES)&&!thirdPersonView&&viewSwitches==2&&
          [_camera.title isEqual:followTitle]&&[_camera.accessibilityLabel isEqual:followTitle]&&matchingName(_camera),
          "V did not restore camera");
    keyEvent(_window,kVK_ANSI_V,YES,YES);
    keyEvent(_window,kVK_ANSI_V,NO);
    check(viewSwitches==2&&!thirdPersonView&&!showBody&&!miniAvatar&&!planAvatar,"held V changed restored view");
#endif
    NSString *guideName=_tour.accessibilityLabel;
    check(keyEvent(_window,kVK_ANSI_G,YES)&&guided&&matchingName(_tour)&&![_tour.accessibilityLabel isEqual:guideName],
          "AX tour label did not switch to stop");
    check(keyEvent(_window,kVK_Escape,YES)&&!guided&&matchingName(_tour)&&[_tour.accessibilityLabel isEqual:guideName],
          "Escape did not restore guide action");
    check(keyEvent(_window,kVK_Escape,YES)&&!_hub.hidden&&[self tabNavigates],"Escape failed to open menu");
    check(keyEvent(_window,kVK_Escape,YES)&&![self tabNavigates],"second Escape failed to close menu");
    awaitDismissal(_hub);
    check([_mapShortcut.keyEquivalent isEqual:@"\t"]&&keyEvent(_window,kVK_Tab,YES)&&_mapOpen,
          "Tab map shortcut not restored");
    [self closePanels];
    [self help:nil];
    [self checkBlockedInput];
    [self closePanels];

    // Use normal controller actions against the in-memory preference store.
    [self settings:nil];
    check(!_settings.hidden,"settings did not open");
    [self checkBlockedInput];
    _sensitivity.doubleValue=.5;
    [self sensitivity:_sensitivity];
    check([_gain.stringValue isEqual:@"50%"]&&settings[@"LookSensitivity"].doubleValue==.5,
          "sensitivity readout or isolated preference lost slider value");
    [self sensitivity:nil];
    check(_sensitivity.doubleValue==1&&[_gain.stringValue isEqual:@"100%"],"sensitivity reset");
    _sound.state=NSControlStateValueOn;
    [self sound:_sound];
    auto audioLabel=[&](NSString *label){
        [self refresh:CACurrentMediaTime()];
        check([_audioState.stringValue isEqual:label],"wrong asynchronous audio state");
    };
    check(audioRequested,"sound switch did not request startup");
    audioLabel(@"正在连接…");
    audioError=true;
    audioLabel(@"设备未就绪，重试中");
    check(!_scene.paused&&_sound.state==NSControlStateValueOn,"audio failure blocked interaction");
    audioAvailable=true;audioError=false;
    audioLabel(@"已开启");
    [self pauseRendering];
    check(!audioRequested,"audio still active after pause");
    [self resumeIfVisible];
    check(audioRequested,"audio preference lost on resume");
    _sound.state=NSControlStateValueOff;
    [self sound:_sound];
    audioLabel(@"");
    check(!audioRequested,"sound switch did not stop audio");
    audioAvailable=false;
    awaitDismissal(_mapPanel);
    awaitDismissal(_help);
    [self checkCameraModes];
}

- (void)exercise:(int)width {
    settings=[NSMutableDictionary dictionary];
#if KIX_FIRST_PERSON_ONLY
    settings[@"PlayerView"]=@2;
    settings[@"ShowBody"]=@YES;
    viewSwitches=0;
#endif
    showBody=miniAvatar=planAvatar=thirdPersonView=false;
    KIXTestInputApplication *app=(KIXTestInputApplication*)NSApp;
    app.engaged=YES;
    constexpr auto mask=NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable|
        NSWindowStyleMaskResizable|NSWindowStyleMaskFullSizeContentView;
    _window=[[KIXWindow alloc] initWithContentRect:NSMakeRect(-12000,-12000,width,640) styleMask:mask
                                        backing:NSBackingStoreBuffered defer:NO];
    _window.releasedWhenClosed=NO;
    _window.titleVisibility=NSWindowTitleHidden;
    _window.titlebarAppearsTransparent=YES;
    _window.focused=YES;
    _window.lit=YES;
    _window.contentView.wantsLayer=YES;
    KIXTestSceneView *scene=[[KIXTestSceneView alloc] initWithFrame:_window.contentView.bounds device:nil];
    [scene disableDrawing];
    scene.controller=self;
    _scene=scene;
    _window.displayed=YES;
    [_window.contentView addSubview:_scene];
    [_window.contentView.superview layoutSubtreeIfNeeded];
    _world=std::make_unique<Experience>(nil);
    _window.controller=self;
    // Match the production lifecycle. The first refresh measures the label
    // with the badge's actual font and reads the live sensitivity control.
    testLocation=@"登机口";
    [self makeControls];
    check(_sensitivity.doubleValue==1,"default sensitivity inherited player settings");
#if !KIX_FIRST_PERSON_ONLY
    check(_perspective.selectedSegment==0&&!settings.count,"first run did not default to no character");
    [settings removeObjectForKey:@"PlayerView"];
    [self restorePlayerView];
    check(thirdPersonView && showBody && miniAvatar && planAvatar && !settings[@"PlayerView"],
          "fresh start does not show NASA or changed saved preferences");
    for (auto mode:{2,1,0}) {
        settings[@"PlayerView"]=@(mode);
        [self restorePlayerView];
        check(thirdPersonView==(mode==2) && showBody==(mode!=0) && _perspective.selectedSegment==mode,
              "stored camera choice lost on reopen");
    }
#endif
    [_window.contentView.superview layoutSubtreeIfNeeded];
    [self updateControls];
    check(!thirdPersonView&&!showBody&&!miniAvatar&&!planAvatar,"new session showed a character by default");
    // Keep incidental frame tests independent of wall-clock HUD deadlines.
    // checkHUD separately drives the map and text refresh clocks.
    _nextMapFrame=_nextRefresh=CACurrentMediaTime()+60;
    auto note=[&](NSNotificationName name,id who=nil){
        return [NSNotification notificationWithName:name object:who?:_window];
    };
    auto send=[&](NSEvent *e){
        _window.forwarded=NO;
        [_window sendEvent:e];
        return !_window.forwarded;
    };
    auto mouse=[&](NSEventType type,NSPoint pt){
        return [NSEvent mouseEventWithType:type location:pt modifierFlags:0 timestamp:CACurrentMediaTime()
                               windowNumber:_window.windowNumber context:nil eventNumber:1 clickCount:1 pressure:1.];
    };
    auto click=[&](NSEventType type,NSPoint pt){
        auto e=mouse(type,pt);
        switch(type) {
            case NSEventTypeLeftMouseDown:[scene mouseDown:e];break;
            case NSEventTypeLeftMouseUp:[scene mouseUp:e];break;
            case NSEventTypeRightMouseDown:[scene rightMouseDown:e];break;
            case NSEventTypeRightMouseUp:[scene rightMouseUp:e];break;
            default:break;
        }
    };
    auto key=[&](unsigned short code,BOOL down,BOOL repeat=NO,NSEventModifierFlags mods=0){
        return keyEvent(_window,code,down,repeat,mods);
    };
    auto motion=[&](NSEventType type,NSPoint pt,BOOL precise=YES,NSEventPhase momentum=NSEventPhaseNone,
                    NSEventPhase phase=NSEventPhaseChanged,NSEventModifierFlags modifiers=0){
        KIXTestMotion *e=[KIXTestMotion new];
        e.type=type; e.window=_window; e.locationInWindow=pt;
        e.deltaX=e.scrollingDeltaX=4;
        e.deltaY=e.scrollingDeltaY=3;
        e.buttonNumber=type==NSEventTypeRightMouseDragged;
        e.hasPreciseScrollingDeltas=e.isDirectionInvertedFromDevice=precise;
        e.phase=precise?phase:NSEventPhaseNone;
        e.modifierFlags=modifiers;
        e.momentumPhase=momentum;
        if(type==NSEventTypeRightMouseDragged)[scene rightMouseDragged:(id)e];
        else if(type==NSEventTypeLeftMouseDragged)[scene mouseDragged:(id)e];
        else if(type==NSEventTypeScrollWheel)[scene scrollWheel:(id)e];
        else [self consume:(id)e];
    };
    auto look=[&](){return _yaw!=0 || _pitch!=0;};
    NSPoint center=NSMakePoint(width*.5,300);

    // First launch in background is the sole intentional paused draw.
    scene.paused=YES;
    _launchFrame=YES;
    app.engaged=NO;
    auto initial=renders;
    [self drawInMTKView:scene];
    _launchFrame=NO;
    [self drawInMTKView:scene];
    check(renders==initial+1,"background launch did not draw exactly once");
    app.engaged=YES;
    [self applicationDidBecomeActive:note(NSApplicationDidBecomeActiveNotification,app)];
    check(!scene.paused,"activation did not start rendering");

    // Real standardWindowButton frames under the full-size content layer.
    for(int p=0;p<3;++p){
        for(NSWindowButton key:{NSWindowCloseButton,NSWindowMiniaturizeButton,NSWindowZoomButton}){
            _flightsOpen=p==1;
            _mapOpen=p==2;
            NSButton *b=[_window standardWindowButton:key];
            check(b && !NSIsEmptyRect(b.bounds),"standard window button missing");
            NSPoint pt=[b convertPoint:NSMakePoint(NSMidX(b.bounds),NSMidY(b.bounds)) toView:nil];
            auto e=mouse(NSEventTypeLeftMouseDown,pt);
            check(!send(e),"title button mouse down was swallowed");
            check(![self consume:e]&&!_drag,"title button entered scene drag");
            check(_flightsOpen==(p==1)&&_mapOpen==(p==2),"title click dismissed an overlay");
            check(!send(mouse(NSEventTypeLeftMouseUp,pt)),"title button mouse up swallowed");
        }
        check(!key(kVK_ANSI_Q,YES,NO,NSEventModifierFlagCommand),"command Q");
        check(!key(kVK_ANSI_W,YES,NO,NSEventModifierFlagCommand),"command W");
    }
    _flightsOpen=_mapOpen=NO;

    // Exercise the scene's native mouse handlers against an actual HUD view.
    NSButton *control=[[NSButton alloc] initWithFrame:NSMakeRect(60,202,156,56)];
    [_window.contentView addSubview:control];
    NSPoint hud=NSMakePoint(90,225);
    check([_window.contentView hitTest:hud]==control,"control hit test");
    auto testDrag=[&](NSEventType down,NSEventType drag,NSEventType up,int which){
        click(down,hud);
        motion(drag,center);
        check(!_drag&&!look(),"HUD started a drag");
        click(down,center);
        check(_drag==which,"scene did not arm correct drag");
        motion(which==1?NSEventTypeRightMouseDragged:NSEventTypeLeftMouseDragged,center);
        check(!look(),"mismatched drag");
        motion(drag,center);
        check(_yaw>0&&_pitch<0&&_yaw<.0029f*4&&-_pitch<.0029f*3,"drag direction/gain");
        click(up,center);
        check(!_drag,"mouse-up did not disarm drag");
        [self clearInput];
        for(NSPoint boundary : {hud,NSMakePoint(-2,300),NSMakePoint(330,639)}) {
            click(down,center);
            motion(drag,boundary);
            motion(drag,center);
            check(!_drag&&!look(),"drag survived leaving scene");
            click(up,boundary);
        }
        click(down,center);
        key(kVK_Escape,YES);
        check(!_drag&&!look(),"Escape did not cancel drag");
    };
    testDrag(NSEventTypeLeftMouseDown,NSEventTypeLeftMouseDragged,NSEventTypeLeftMouseUp,1);
    testDrag(NSEventTypeRightMouseDown,NSEventTypeRightMouseDragged,NSEventTypeRightMouseUp,2);
    motion(NSEventTypeScrollWheel,hud);
    check(!look(),"control scrolled scene");

    // The first click outside an overlay dismisses it without starting a drag.
    for(int p=0;p<2;++p) {
        click(NSEventTypeLeftMouseDown,center);
        if(p)[self flights:nil];else [self map:nil];
        motion(NSEventTypeLeftMouseDragged,center);
        motion(NSEventTypeScrollWheel,center);
        check(!_drag&&!look()&&(_mapOpen||_flightsOpen),"panel leaked input");
        click(NSEventTypeLeftMouseDown,NSMakePoint(4,300));
        check(!_drag&&!_mapOpen&&!_flightsOpen,"dismissing panel armed a drag");
    }
    KIXTestComposer *editor=[[KIXTestComposer alloc] initWithFrame:NSMakeRect(32,32,110,30)];
    [_window.contentView addSubview:editor];
    [self flights:nil];
    check([_window makeFirstResponder:editor],"focus search composer");
    check(!key(kVK_ANSI_W,YES)&&!_keys[kVK_ANSI_W],"typing W moved the player");
    editor.composing=YES;
    check(!key(kVK_Escape,YES)&&_flightsOpen,"first Escape interrupted composition");
    editor.composing=NO;
    check(key(kVK_Escape,YES)&&!_flightsOpen,"second Escape did not dismiss search");
    [editor removeFromSuperview];
    awaitDismissal(_flights);

    // A click cannot detach or hide the pointer. Test pointer and wheel
    // directions at default sensitivity relative to the old, excessive gains.
    click(NSEventTypeLeftMouseDown,center);
    click(NSEventTypeLeftMouseUp,center);
    motion(NSEventTypeMouseMoved,center);
    check(!captures,"scene click captured or hid pointer");
    check(!look(),"mouse moved after click changed camera");
    [self clearInput];
    motion(NSEventTypeRightMouseDragged,center);
    check(!look(),"orphan right drag");
    motion(NSEventTypeScrollWheel,center);
    printf("width=%d delta(4,3) precise yaw=%.5f pitch=%.5f capture calls=%u\n",width,_yaw,_pitch,captures);
    check(_yaw>0&&_yaw<.0032f*4&&_pitch>0&&_pitch<.0032f*3,"precise scroll direction/gain");

    // A busy swapchain can reject several frame requests in succession.
    _nextMapFrame=_nextRefresh=CACurrentMediaTime()+60;
    acceptsFrame=false;
    float firstYaw=_yaw,firstPitch=_pitch;
    for(int i=0;i<3;++i)[self drawInMTKView:_scene];
    check(_yaw==firstYaw&&_pitch==firstPitch,"skipped frames lost input");
    acceptsFrame=true;
    [self drawInMTKView:_scene];
    check(lastInput.yaw==firstYaw&&lastInput.pitch==firstPitch&&!look(),"first successful frame failed to consume input");
    [self drawInMTKView:_scene];
    check(!lastInput.yaw&&!lastInput.pitch,"same delta applied twice");
    [self clearInput];
    motion(NSEventTypeScrollWheel,center,YES,NSEventPhaseChanged);
    motion(NSEventTypeScrollWheel,center,YES,NSEventPhaseNone,NSEventPhaseEnded);
    motion(NSEventTypeScrollWheel,center,YES,NSEventPhaseNone,NSEventPhaseCancelled);
    motion(NSEventTypeScrollWheel,center,YES,NSEventPhaseNone,NSEventPhaseChanged,NSEventModifierFlagCommand);
    check(!look(),"momentum/ended/canceled/modified gesture moved camera");
    motion(NSEventTypeScrollWheel,center,NO);
    check(_yaw<0&&_pitch<0,"plain wheel sign");
    [self clearInput];

    // Re-entering from another app should never resurrect an old key or drag.
    key(kVK_ANSI_W,YES);
    key(kVK_ANSI_W,YES,YES);
    check(_keys[kVK_ANSI_W],"W did not move");
    click(NSEventTypeLeftMouseDown,center);
    _window.focused=NO;
    [self windowDidResignKey:note(NSWindowDidResignKeyNotification)];
    check(_scene.paused&&!_keys[kVK_ANSI_W]&&!_drag,"resign key did not pause / release");
    motion(NSEventTypeScrollWheel,center);
    check(!look(),"unfocused precise scroll accumulated");
    _window.focused=YES;
    [self windowDidBecomeKey:note(NSWindowDidBecomeKeyNotification)];
    key(kVK_ANSI_W,YES,YES);
    check(!_keys[kVK_ANSI_W],"orphan W repeat after focus");
    [self drawInMTKView:_scene];
    check(std::abs(lastDT-1./60.)<1.e-5&&!lastInput.yaw&&!lastInput.pitch&&!lastInput.forward,
          "first resumed frame retained input/time");
    key(kVK_ANSI_W,NO);
    _window.mini=YES;
    [self windowWillMiniaturize:note(NSWindowWillMiniaturizeNotification)];
    key(kVK_ANSI_W,YES);
    check(_scene.paused&&!_keys[kVK_ANSI_W],"minimized window accepted input");
    _window.mini=NO;
    [self windowDidDeminiaturize:note(NSWindowDidDeminiaturizeNotification)];
    check(!_scene.paused,"deminiaturization stranded the view");
    _window.lit=NO;
    [self windowDidChangeOcclusionState:note(NSWindowDidChangeOcclusionStateNotification)];
    unsigned first=renders;
    [self drawInMTKView:_scene];
    check(_scene.paused&&first==renders,"obscured late frame reached renderer");
    _window.lit=YES;
    [self windowDidChangeOcclusionState:note(NSWindowDidChangeOcclusionStateNotification)];
    check(!_scene.paused,"became visible");

    auto power=[&](NSString *name){
        [self powerChanged:[NSNotification notificationWithName:name object:nil]];
    };
    power(NSWorkspaceScreensDidSleepNotification);
    power(NSWorkspaceWillSleepNotification);
    check(_scene.paused,"system sleep");
    power(NSWorkspaceDidWakeNotification);
    power(NSWorkspaceScreensDidWakeNotification);
    check(!_scene.paused,"system wake");
    // A display wake can be missed after switching screens. Only deliberate
    // foreground input can recover this case. Momentum and repeats must not.
    power(NSWorkspaceScreensDidSleepNotification);
    key(kVK_ANSI_W,YES,YES);
    motion(NSEventTypeScrollWheel,center,YES,NSEventPhaseChanged);
    check(_scene.paused&&!look(),"stale input resumed sleeping view");
    key(kVK_ANSI_W,YES);
    check(!_scene.paused&&_keys[kVK_ANSI_W],"fresh input did not recover missed wake");
    key(kVK_ANSI_W,NO);

    // Each flag alone, then every possible combination, must keep the
    // renderer asleep. The first mask also exercises the zero-fault case.
    for(int faults=0;faults<64;++faults) {
        app.engaged=!(faults&1); app.concealed=bool(faults&2);
        _window.focused=!(faults&4); _window.displayed=!(faults&8);
        _window.mini=bool(faults&16); _window.lit=!(faults&32);
        [self resumeIfVisible];
        check(_scene.paused==(faults!=0),"foreground predicate");
        if(faults){
            motion(NSEventTypeScrollWheel,center);
            click(NSEventTypeRightMouseDown,center);
            key(kVK_ANSI_W,YES);
            check(_scene.paused&&!look()&&!_drag&&!_keys[kVK_ANSI_W],"background activity");
        }
    }
    app.engaged=YES;app.concealed=NO;
    _window.focused=YES;_window.displayed=YES;_window.mini=NO;_window.lit=YES;
    [self windowDidChangeScreen:note(NSWindowDidChangeScreenNotification)];
    check(!_scene.paused,"screen change failed to resume");

    for(BOOL interrupt:{NO,YES}){
        KIXTestLiftPicker *picker=[KIXTestLiftPicker new];
        picker.duringMenu=^{
            check(self->_selectingLift && scene.paused,"menu did not pause rendering");
            unsigned before=renders;
            [self drawInMTKView:scene];
            check(before==renders,"late frame during menu reached renderer");
            if(interrupt)@throw [NSException exceptionWithName:@"canceled" reason:nil userInfo:nil];
        };
        @try {[self chooseFloor:picker];}
        @catch(NSException *e){if(![e.name isEqual:@"canceled"])@throw;}
        check(!_scene.paused&&!_selectingLift,"menu dismissal left the app paused");
    }

    // The foreground notifications can arrive in any order, particularly
    // after a display change. Nothing runs before the final condition.
    std::array<int,3> order{0,1,2};
    do {
        key(kVK_ANSI_W,YES);
        click(NSEventTypeRightMouseDown,center);
        app.engaged=_window.focused=_window.lit=NO;
        [self applicationWillResignActive:note(NSApplicationWillResignActiveNotification,app)];
        check(!_keys[kVK_ANSI_W]&&!_drag&&scene.paused,"deactivation retained input");
        for(int i=0;i<3;i++){
            switch(order[i]){
                case 0:
                    app.engaged=YES;
                    [self applicationDidBecomeActive:note(NSApplicationDidBecomeActiveNotification,app)];
                    break;
                case 1:
                    _window.focused=YES;
                    [self windowDidBecomeKey:note(NSWindowDidBecomeKeyNotification)];
                    break;
                case 2:
                    _window.lit=YES;
                    [self windowDidChangeOcclusionState:note(NSWindowDidChangeOcclusionStateNotification)];
                    break;
            }
            check(scene.paused==(i<2),"notification order changed foreground state");
        }
    } while(std::next_permutation(order.begin(),order.end()));

    // A drag must not survive a transition even when the view remains key.
    for(bool enter:{true,false}){
        click(NSEventTypeLeftMouseDown,center);
        if(enter) [self windowWillEnterFullScreen:note(NSWindowWillEnterFullScreenNotification)];
        else [self windowWillExitFullScreen:note(NSWindowWillExitFullScreenNotification)];
        check(!_drag,"drag survived a fullscreen transition");
        if(enter) [self windowDidEnterFullScreen:note(NSWindowDidEnterFullScreenNotification)];
        else [self windowDidExitFullScreen:note(NSWindowDidExitFullScreenNotification)];
        check(!scene.paused,"fullscreen transition did not resume");
    }

    [control removeFromSuperview];
    [self checkHUD];
    _sound.state=NSControlStateValueOn;
    [self sound:_sound];
    check(audioRequested,"shutdown audio fixture");

    // Dispatch AppKit's close action on this never-ordered window. The
    // delegate should enter its terminal state before any late events.
    _window.delegate=self;
    NSButton *closeButton=[_window standardWindowButton:NSWindowCloseButton];
    check(closeButton.enabled,"native close button disabled");
    if(closeButton.enabled)[_window performClose:nil];
    check(_closing,"native performClose did not dispatch windowWillClose");
    _window.delegate=nil;
    [self applicationDidBecomeActive:note(NSApplicationDidBecomeActiveNotification,app)];
    first=renders;
    [self drawInMTKView:_scene];
    check(_scene.paused&&first==renders,"late draw after close");
    check(!audioRequested,"audio restarted after close");
    check([self applicationShouldTerminateAfterLastWindowClosed:NSApp],"last window did not request termination");
    [self applicationWillTerminate:note(NSApplicationWillTerminateNotification,app)];
    check(!_world&&!scene.controller&&!_window.controller,"termination kept a live controller");
    [self drawInMTKView:scene];
    check(first==renders,"late frame after teardown");
    check(!captures,"unwanted pointer capture or cursor hiding");
#if KIX_FIRST_PERSON_ONLY
    check(!viewSwitches&&!thirdPersonView&&!showBody&&!miniAvatar&&!planAvatar,
          "character or map avatar enabled during trial");
    check([settings[@"PlayerView"] isEqual:@2] && [settings[@"ShowBody"] isEqual:@YES],
          "trial modified saved character preferences");
#endif
    check(!_window.ordered,"window ordered");
    _window.displayed=NO;
}
@end

int main(){
    @autoreleasepool {
        @try {
            [KIXTestInputApplication sharedApplication];
            [NSApp setActivationPolicy:NSApplicationActivationPolicyProhibited];
            if(NSApp.activationPolicy!=NSApplicationActivationPolicyProhibited){
                fprintf(stderr,"Test requires a background-only application\n");
                return 2;
            }
            for(int width : {680,900,1260}) @autoreleasepool {
                [[KIXController new] exercise:width];
            }
        } @catch(NSException *e) {
            fprintf(stderr,"Test exception: %s\n",e.reason.UTF8String); return 2;
        }
        printf("%u passed, %u failed, no window ordered or events posted\n",passed,failed);
        return failed?1:0;
    }
}
