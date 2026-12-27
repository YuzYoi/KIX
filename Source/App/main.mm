#import "Glass.hpp"
#import "Movement.hpp"
#import "RouteMap.hpp"
#import "Flights.hpp"
#import "../Experience.hpp"
#import "../World/World.hpp"
#import <Carbon/Carbon.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstring>
#include <stdexcept>

using namespace glass;
#ifdef KIX_WINDOW_PIXELS
void saveOwnWindow(NSWindow*,NSString*);
#endif

double kixProcessStart;

namespace {
constexpr std::array<unsigned short,10> digits = {kVK_ANSI_1, kVK_ANSI_2, kVK_ANSI_3,
    kVK_ANSI_4, kVK_ANSI_5, kVK_ANSI_6, kVK_ANSI_7, kVK_ANSI_8, kVK_ANSI_9, kVK_ANSI_0};
constexpr std::array<unsigned short,8> movement = {kVK_ANSI_W,kVK_ANSI_S,kVK_ANSI_A,
    kVK_ANSI_D,kVK_LeftArrow,kVK_RightArrow,kVK_UpArrow,kVK_DownArrow};
constexpr auto systemMods = NSEventModifierFlagCommand | NSEventModifierFlagControl | NSEventModifierFlagOption;
NSString *const title = @"KIX · 关西国际机场";
// The full-size Metal layer extends behind system chrome. Convert the top
// screen strip to a window-local overlap, even with an auto-hiding menu bar.
// The window safe area can already contain the same strip. Intersect it once.
NSRect hudArea(NSRect bounds, NSRect safe, NSRect onScreen, NSRect screen,
               CGFloat strip, bool fullscreen) {
    if (NSIsEmptyRect(safe)) safe=bounds;
    safe=NSIntersectionRect(bounds,safe);
    if (NSIsEmptyRect(screen) || NSIsEmptyRect(onScreen)) return safe;
    CGFloat hidden=NSMaxY(onScreen)-(NSMaxY(screen)-strip);
    if (!fullscreen && !NSIntersectsRect(onScreen,screen)) hidden=0;
    if (fullscreen && NSHeight(onScreen)>=NSHeight(screen)-1) hidden=strip;
    bounds.size.height-=std::clamp<CGFloat>(ceil(hidden),0,strip);
    return NSIntersectionRect(bounds,safe);
}
}

@class KIXController;
@interface KIXWindow : NSWindow
@property (nonatomic,weak) KIXController *controller;
@end

@interface KIXController : NSObject <NSApplicationDelegate,NSWindowDelegate,MTKViewDelegate>
- (BOOL)consume:(NSEvent *)event;
- (void)syncMapShortcut;
@end

@implementation KIXWindow
- (BOOL)makeFirstResponder:(NSResponder *)responder {
    BOOL result=[super makeFirstResponder:responder];
    if(result)[self.controller syncMapShortcut];
    return result;
}
- (void)sendEvent:(NSEvent *)event {
    // Only intercept navigation keys. AppKit always dispatches the title bar,
    // traffic lights, native controls and pointer tracking to their real targets.
    if ((event.type == NSEventTypeKeyDown || event.type == NSEventTypeKeyUp) &&
        self.isKeyWindow && [self.controller consume:event]) return;
    [super sendEvent:event];
}
@end

@interface KIXSceneView : MTKView
@property (nonatomic,weak) KIXController *controller;
@end
@implementation KIXSceneView
- (void)mouseDown:(NSEvent *)e { [self.controller consume:e]; }
- (void)mouseDragged:(NSEvent *)e { [self.controller consume:e]; }
- (void)mouseUp:(NSEvent *)e { [self.controller consume:e]; }
- (void)rightMouseDown:(NSEvent *)e { [self.controller consume:e]; }
- (void)rightMouseDragged:(NSEvent *)e { [self.controller consume:e]; }
- (void)rightMouseUp:(NSEvent *)e { [self.controller consume:e]; }
- (void)scrollWheel:(NSEvent *)e { if (![self.controller consume:e]) [super scrollWheel:e]; }
- (void)magnifyWithEvent:(NSEvent *)e { if (![self.controller consume:e]) [super magnifyWithEvent:e]; }
@end

@implementation KIXController {
    KIXWindow *_window;
    KIXSceneView *_scene;
    std::unique_ptr<Experience> _world;
    NSGlassEffectView *_tools, *_settings, *_help, *_telemetry, *_tip;
    NSGlassEffectView *_mapPanel, *_lens, *_dial, *_badge, *_hub;
    KIXGlassButton *_menuButton;
#if !KIX_FIRST_PERSON_ONLY
    KIXMenuCommand *_camera;
    BOOL _thirdPerson, _firstBody;
#endif
    NSGlassEffectView *_popup;
    KIXGlassButton *_observation, *_power;
    KIXRouteMap *_map;
    KIXMiniMap *_mini;
    KIXFlights *_flights;
    NSMenuItem *_mapShortcut;
    KIXGlassButton *_place, *_tour;
    NSButton *_action;
    NSTextField *_metrics, *_message;
    NSSegmentedControl *_quality;
#if !KIX_FIRST_PERSON_ONLY
    NSSegmentedControl *_perspective;
#endif
    NSSwitch *_stats, *_sound;
    NSSlider *_sensitivity, *_brightness;
    NSTextField *_stops, *_audioState, *_gain;
    NSArray<NSMenuItem *> *_places;
    NSMenu *_spy, *_stands;
    std::array<bool,128> _keys;
    float _yaw, _pitch;
    kix::Movement _motion;
    int _drag; // 0 idle, 1 primary, 2 secondary. Never detach or warp the pointer.
    BOOL _hidden, _mapOpen, _flightsOpen, _selectingLift, _closing, _launchFrame;
    unsigned _sleeping;
    double _lastFrame, _nextRefresh, _nextMapFrame, _tipEnd;
    NSString *_uiTest;
    double _playtest;
    BOOL _holdView;
    CADisplayLink *_testLink;
    double _testStart;
    BOOL _returned;
    int _testLocation, _fixedLocation;
}

- (void)applicationDidFinishLaunching:(NSNotification *)note {
    NSArray<NSString *> *args = NSProcessInfo.processInfo.arguments;
    if (args.count > 1 && [args[1] isEqual:@"--ui-test"])
        _uiTest = args.count > 2 ? args[2] : @"";
    if (args.count > 1 && [args[1] isEqual:@"--playtest"]) {
        _playtest = args.count > 2 ? std::clamp(args[2].doubleValue, 2.0, 3600.0) : 45;
        _holdView=[args containsObject:@"--hold"];
        _fixedLocation = args.count > 4 ? args[4].intValue : -1;
    }
    BOOL testing = _uiTest || _playtest;
    BOOL closeTest = _uiTest && [args containsObject:@"--titled-close"];
    NSScreen *screen = NSScreen.mainScreen;
    if(!screen){ fprintf(stderr,"KIX requires an active display\n"); exit(1); }
    NSRect size = screen.visibleFrame;
    size.size.width = std::min<CGFloat>(1260, std::floor(size.size.width * .88));
    size.size.height = std::min<CGFloat>(820, std::floor(size.size.height * .86));
    NSWindowStyleMask style = NSWindowStyleMaskTitled | NSWindowStyleMaskClosable |
        NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable | NSWindowStyleMaskFullSizeContentView;
    if (testing) {
        if (!closeTest) style = NSWindowStyleMaskBorderless;
        size = _uiTest && ![args containsObject:@"--screen-layout"] ?
            NSMakeRect(-5000, -5000, 1200, 760) : screen.frame;
    }
    _window = [[KIXWindow alloc] initWithContentRect:size styleMask:style
                                            backing:NSBackingStoreBuffered defer:NO screen:screen];
    if(_uiTest && [args containsObject:@"--dark"])
        _window.appearance=[NSAppearance appearanceNamed:NSAppearanceNameDarkAqua];
    _window.delegate = self;
    _window.controller = self;
    _window.releasedWhenClosed = NO;
    _window.title = title;
    _window.titleVisibility = NSWindowTitleHidden;
    _window.titlebarAppearsTransparent = YES;
    _window.tabbingMode = NSWindowTabbingModeDisallowed;
    _window.minSize = NSMakeSize(680,480);
    _window.collectionBehavior = NSWindowCollectionBehaviorFullScreenPrimary;
    _window.backgroundColor = NSColor.blackColor;
    NSView *root = _window.contentView;
    root.wantsLayer = YES;
    try {
        id<MTLDevice> device = MTLCreateSystemDefaultDevice();
        if (!device) throw std::runtime_error("无法创建 Metal 设备");
        _scene = [[KIXSceneView alloc] initWithFrame:root.bounds device:device];
        _scene.controller = self;
        _scene.autoresizingMask = NSViewWidthSizable | NSViewHeightSizable;
        _scene.colorPixelFormat = MTLPixelFormatBGRA8Unorm;
        _scene.colorspace = NSColorSpace.sRGBColorSpace.CGColorSpace;
        _scene.framebufferOnly = YES;
        _scene.preferredFramesPerSecond = 60;
        _scene.paused = YES;
        CAMetalLayer *swapchain = (CAMetalLayer *)_scene.layer;
        swapchain.allowsNextDrawableTimeout = YES;
        if ([args containsObject:@"--double-buffer"]) swapchain.maximumDrawableCount = 2;
        if (_playtest) fprintf(stderr,"Drawable count %lu, synchronized %d\n",
                             (unsigned long)swapchain.maximumDrawableCount,swapchain.displaySyncEnabled);
        [root addSubview:_scene];
        @try {
            _world = std::make_unique<Experience>(_scene);
        } @catch (NSException *error) {
            throw std::runtime_error(error.description.UTF8String);
        }
    } catch (const std::exception& ex) {
        fprintf(stderr,"KIX startup: %s\n", ex.what());
        if (!testing) {
            NSAlert *alert = [[NSAlert alloc] init];
            alert.messageText = @"无法打开机场场景";
            alert.informativeText = @(ex.what()) ?: @"请检查应用资源。";
            [alert runModal];
        }
        exit(1);
    }
    _scene.delegate = self;
    [self makeControls];
#if !KIX_FIRST_PERSON_ONLY
    if (!testing) [self restorePlayerView];
    else if ([args containsObject:@"--body"]) [self setPlayerView:1];
    else if (_playtest && [args containsObject:@"--third"]) [self setPlayerView:2];
#endif
    [self makeMenus];
    [self layoutHUD];
    [self refresh:0];
    if (testing) {
        // No activation, global input, desktop capture or screen-recording permission.
        _window.hasShadow = NO;
        _window.ignoresMouseEvents = YES;
        _window.level = CGWindowLevelForKey(kCGDesktopWindowLevelKey) - 1;
        [_window orderBack:nil];
        [_window displayIfNeeded];
        if (closeTest) [self performSelector:@selector(testClose) withObject:nil afterDelay:.15];
        else if (_uiTest) [self performSelector:@selector(testUI) withObject:nil afterDelay:0.35];
        else {
            int quality = args.count > 3 ? args[3].intValue : 1;
            if (_fixedLocation >= _world->count() || _fixedLocation < -3 || quality < 0 || quality > 2) {
                fprintf(stderr,"Usage: --playtest seconds [quality 0..2] [location, -1 carousel, -2 walkthrough or -3 six flights]\n");
                exit(2);
            }
            _quality.selectedSegment = quality;
            [self quality:nil];
            fprintf(stderr,"Playtest %.1fs, drawable %.0fx%.0f, quality %d\n",_playtest,
                    _scene.drawableSize.width,_scene.drawableSize.height,quality);
            fprintf(stderr,"Display %.0fx%.0f points, %.1fx, max %ld Hz, requested 60 Hz, OS %s\n",
                    screen.frame.size.width,screen.frame.size.height,screen.backingScaleFactor,
                    (long)screen.maximumFramesPerSecond,NSProcessInfo.processInfo.operatingSystemVersionString.UTF8String);
            _testLocation = -1;
            if (_fixedLocation == -2) _world->tour(true);
            _testLink = [screen displayLinkWithTarget:self selector:@selector(testFrame:)];
            if(!_testLink){ fprintf(stderr,"Playtest display link unavailable\n"); exit(1); }
            _testLink.preferredFrameRateRange = CAFrameRateRangeMake(60,60,60);
            [_testLink addToRunLoop:NSRunLoop.mainRunLoop forMode:NSRunLoopCommonModes];
        }
    } else {
        NSNotificationCenter *center=NSWorkspace.sharedWorkspace.notificationCenter;
        for(NSNotificationName name in @[NSWorkspaceWillSleepNotification,NSWorkspaceScreensDidSleepNotification,
                                       NSWorkspaceDidWakeNotification,NSWorkspaceScreensDidWakeNotification])
            [center addObserver:self selector:@selector(powerChanged:) name:name object:nil];
        [self tip:@"WASD 移动　拖动或双指滑动环视　M 地图"];
        [_window center];
        [_window makeKeyAndOrderFront:nil];
        // Draw a first frame even when launched in the background. Leave
        // activation to Launch Services so open -g respects the active app.
        _launchFrame=YES;
        [_scene draw];
        _launchFrame=NO;
        [self resumeIfVisible];
    }
}

- (void)makeControls {
    NSView *root = _window.contentView;
    // Leave the view of the terminal open. The dial is the map control.
    _tools=ink(root,96,44,22);
    _menuButton=button(_tools.contentView,NSMakeRect(2,2,92,40),@"漫游菜单 (Esc)",@"line.3.horizontal",self,@selector(menu:));
    _menuButton.title=@"菜单";
    _menuButton.font=[NSFont systemFontOfSize:14 weight:NSFontWeightSemibold];
    _menuButton.imagePosition=NSImageLeft;
    _hub=ink(root,344,218,30,.60);
    auto entry=[&](int i,NSString *name,NSString *key,NSString *glyph,SEL action){
        NSRect frame=NSMakeRect(12+107*(i%3),110-98*(i/3),106,96);
#if KIX_FIRST_PERSON_ONLY
        if (i>=3) frame.origin.x=65.5+107*(i-3);
#endif
        auto b=[[KIXMenuCommand alloc] initWithFrame:frame];
        b.title=name;b.shortcut=key;b.image=symbol(glyph,21);
        b.target=self;b.action=action;b.imagePosition=NSImageAbove;
        b.accessibilityLabel=name;b.toolTip=[NSString stringWithFormat:@"%@  (%@)",name,key];
        [_hub.contentView addSubview:b];
        return b;
    };
    entry(0,@"机场地图",@"M",@"map.fill",@selector(map:));
    entry(1,@"查航班",@"⌘ F",@"airplane",@selector(flights:));
    _tour=entry(2,@"自动导览",@"G",@"play.fill",@selector(guide:));
#if !KIX_FIRST_PERSON_ONLY
    _camera=entry(3,@"跟随 NASA",@"V",@"figure.walk",@selector(camera:));
    entry(4,@"显示与控制",@"⌘ ,",@"slider.horizontal.3",@selector(settings:));
    entry(5,@"操作说明",@"?",@"gamecontroller.fill",@selector(help:));
#else
    entry(3,@"显示与控制",@"⌘ ,",@"slider.horizontal.3",@selector(settings:));
    entry(4,@"操作说明",@"?",@"gamecontroller.fill",@selector(help:));
#endif
    _dial=ink(root,224,224,112,.24);
    _badge=ink(root,188,38,19,.50);
    _place=button(_badge.contentView,NSMakeRect(1,1,186,36),@"机场地图与传送点 (M)",@"map.fill",self,@selector(map:));
    _place.font=[NSFont systemFontOfSize:12.5 weight:NSFontWeightSemibold];
    _place.imagePosition=NSImageLeft;
    _place.trailingSymbol=symbol(@"arrow.up.left.and.arrow.down.right",11);
    _place.autoresizingMask=NSViewWidthSizable;
    _place.title=@"机场地图";
    __weak KIXController *owner=self;
    void (^jump)(NSInteger)=^(NSInteger index) {
        KIXController *ctl=owner;
        if(ctl && index>=0 && (NSUInteger)index<ctl->_places.count) [ctl jump:ctl->_places[index]];
    };
    _mini=[[KIXMiniMap alloc] initWithFrame:NSMakeRect(8,8,208,208) scene:_world->scene() jump:jump];
    _mini.openMap=^{ [owner map:nil]; };
    [_dial.contentView addSubview:_mini];
    _action = pill(root,NSMakeRect(0,0,210,44),@"互动",@"hand.tap",self,@selector(interact:));
    _action.hidden = YES;
    _lens=ink(root,414,48,24);
    NSView *lens=_lens.contentView;
    _observation=button(lens,NSMakeRect(4,4,170,40),@"选择观机位置和航班",@"binoculars",self,@selector(observations:));
    _observation.imagePosition=NSImageLeft;
    _observation.trailingSymbol=symbol(@"chevron.down",12);
    _observation.imageHugsTitle=YES;
    _observation.font=[NSFont systemFontOfSize:12 weight:NSFontWeightSemibold];
    separator(lens,NSMakeRect(178,12,1,24));
    button(lens,NSMakeRect(183,4,40,40),@"塔台起飞演示 (T)",@"airplane.departure",self,@selector(takeoff:));
    button(lens,NSMakeRect(223,4,40,40),@"塔台降落演示 (L)",@"airplane.arrival",self,@selector(land:));
    separator(lens,NSMakeRect(267,12,1,24));
    button(lens,NSMakeRect(272,4,40,40),@"缩小 (−)",@"minus",self,@selector(zoomOut:));
    _power=button(lens,NSMakeRect(312,4,58,40),@"恢复 1× 视野",@"1.circle",self,@selector(actualSize:));
    _power.image=nil;
    _power.imagePosition=NSNoImage;
    _power.font=[NSFont monospacedDigitSystemFontOfSize:12 weight:NSFontWeightMedium];
    button(lens,NSMakeRect(370,4,40,40),@"放大 (+)",@"plus",self,@selector(zoomIn:));
    show(_lens,NO,NO);
    _tip = ink(root,328,40,20,.45,NO);
    _message = text(_tip.contentView,NSMakeRect(8,10,312,20),@"",13,NSFontWeightMedium);
    _message.alignment = NSTextAlignmentCenter;
    _telemetry = ink(root,455,35,17.5,.53,NO);
    _metrics = text(_telemetry.contentView,NSMakeRect(10,8,435,19),@"",12);
    _metrics.font = [NSFont monospacedDigitSystemFontOfSize:12 weight:NSFontWeightMedium];
    _metrics.alignment = NSTextAlignmentCenter;
#if KIX_FIRST_PERSON_ONLY
    constexpr CGFloat pickerHeight=0;
#else
    constexpr CGFloat pickerHeight=42;
#endif
    _settings=ink(root,344,295+pickerHeight,28,.63);
    NSView *prefs=_settings.contentView;
    text(prefs,NSMakeRect(22,247+pickerHeight,210,28),@"显示与控制",18,NSFontWeightSemibold);
    button(prefs,NSMakeRect(294,242+pickerHeight,34,34),@"关闭设置 (Esc)",@"xmark",self,@selector(settings:));
#if !KIX_FIRST_PERSON_ONLY
    _perspective=[NSSegmentedControl segmentedControlWithLabels:@[@"无角色",@"代入 NASA",@"跟随 NASA"]
                         trackingMode:NSSegmentSwitchTrackingSelectOne target:self action:@selector(perspective:)];
    _perspective.frame=NSMakeRect(20,246,304,32);
    _perspective.segmentDistribution=NSSegmentDistributionFillEqually;
    _perspective.borderShape=NSControlBorderShapeCapsule;
    _perspective.selectedSegment=0;
    _perspective.accessibilityLabel=@"人物与视角";
    [_perspective setToolTip:@"第一人称，隐藏人物、影子和地图头像" forSegment:0];
    [_perspective setToolTip:@"第一人称，可低头看见自己" forSegment:1];
    [_perspective setToolTip:@"第三人称，跟随 NASA 行走 (V)" forSegment:2];
    [prefs addSubview:_perspective];
#endif
    _quality=[NSSegmentedControl segmentedControlWithLabels:@[@"流畅",@"均衡",@"原生"]
                        trackingMode:NSSegmentSwitchTrackingSelectOne target:self action:@selector(quality:)];
    _quality.frame=NSMakeRect(20,204,304,32);
    _quality.segmentDistribution=NSSegmentDistributionFillEqually;
    _quality.borderShape=NSControlBorderShapeCapsule;
    _quality.selectedSegment=1;
    _quality.accessibilityLabel=@"画面精度";
    _quality.toolTip=@"画面精度　目标 60 帧 / 秒";
    [prefs addSubview:_quality];
    auto slider=[&](CGFloat y,NSString *name,double value,double lo,double hi,SEL action){
        text(prefs,NSMakeRect(23,y,84,21),name,13);
        auto v=[NSSlider sliderWithValue:value minValue:lo maxValue:hi target:self action:action];
        v.continuous=YES;
        v.frame=NSMakeRect(151,y-2,140,26);
        v.accessibilityLabel=name;
        [prefs addSubview:v];
        return v;
    };
    auto readout=[&](CGFloat y,NSString *value) {
        auto t=text(prefs,NSMakeRect(94,y,51,20),value,11,NSFontWeightMedium,YES);
        t.alignment=NSTextAlignmentRight;
        t.font=[NSFont monospacedDigitSystemFontOfSize:11 weight:NSFontWeightMedium];
        return t;
    };
    _brightness=slider(164,@"画面亮度",0,-1.25,1.25,@selector(brightness:));
    _brightness.toolTip=@"在自动曝光基础上调整亮度";
    _stops=readout(164,@"自动");
    button(prefs,NSMakeRect(296,160,30,30),@"恢复自动曝光",@"arrow.counterclockwise",self,@selector(brightness:));
    double saved=[NSUserDefaults.standardUserDefaults doubleForKey:@"LookSensitivity"];
    _sensitivity=slider(126,@"环视速度",saved>0?std::clamp(saved,.2,2.):1.,.2,2.,@selector(sensitivity:));
    _gain=readout(126,[NSString stringWithFormat:@"%.0f%%",100*_sensitivity.doubleValue]);
    button(prefs,NSMakeRect(296,122,30,30),@"恢复默认环视速度",@"arrow.counterclockwise",self,@selector(sensitivity:));
    separator(prefs,NSMakeRect(23,108,298,1));
    auto toggle=[&](CGFloat y,NSString *name,SEL action) {
        text(prefs,NSMakeRect(23,y,135,21),name,13);
        auto ctrl=[[NSSwitch alloc]initWithFrame:NSMakeRect(280,y-3,42,26)];
        ctrl.accessibilityLabel=name;
        ctrl.target=self;
        ctrl.action=action;
        [prefs addSubview:ctrl];
        return ctrl;
    };
    _stats=toggle(70,@"性能数据　F",@selector(stats:));
    _sound=toggle(28,@"脚步与环境音",@selector(sound:));
    _audioState=text(prefs,NSMakeRect(152,28,120,21),@"",11,NSFontWeightMedium,YES);
    _audioState.alignment=NSTextAlignmentRight;
    _help=ink(root,372,338,28,.63);
    NSView *help=_help.contentView;
    text(help,NSMakeRect(22,289,210,28),@"漫游操作",18,NSFontWeightSemibold);
    button(help,NSMakeRect(322,284,34,34),@"关闭帮助 (Esc)",@"xmark",self,@selector(help:));
    NSArray *commands=@[
        @[@"移动与加速",@"W A S D　按住 ⇧ 加速"],
        @[@"环视",@"双指滑动、拖动或方向键"],
#if !KIX_FIRST_PERSON_ONLY
        @[@"切换视角",@"V　第一人称 / 跟随 NASA"],
#endif
        @[@"地图与传送",@"M 或 Tab　点击地图上的点"],
        @[@"航班与值机柜台",@"⌘ F"],
        @[@"乘车与楼层",@"E"],
        @[@"自动导览 / 复位",@"G  /  R"],
        @[@"窗边观机与变焦",@"J　捏合或按 +、−"],
        @[@"塔台起飞 / 降落",@"T  /  L　再按切换航班"],
        @[@"隐藏界面 / 返回",@"H  /  Esc"],
        @[@"关闭窗口 / 退出",@"⌘ W  /  ⌘ Q"]
    ];
    CGFloat row=256;
    const CGFloat spacing=240./(commands.count-1);
    for (NSArray *pair in commands) {
        text(help,NSMakeRect(23,row,124,21),pair[0],13);
        auto value=text(help,NSMakeRect(146,row,202,21),pair[1],13,NSFontWeightMedium,YES);
        value.alignment=NSTextAlignmentRight;
        row-=spacing;
    }
    _mapPanel=ink(root,630,382,34,.34,NO);
    NSView *plan=_mapPanel.contentView;
    _map=[[KIXRouteMap alloc]initWithFrame:NSInsetRect(plan.bounds,8,8) scene:_world->scene() jump:jump];
    _map.autoresizingMask=NSViewHeightSizable | NSViewWidthSizable;
    _map.wantsLayer=YES;
    _map.layer.cornerRadius=26;_map.layer.cornerCurve=kCACornerCurveContinuous;
    _map.layer.masksToBounds=YES;
    [plan addSubview:_map];
    auto exit=ink(plan,36,36,18,.58);
    [exit setFrameOrigin:NSMakePoint(NSWidth(plan.bounds)-58,NSHeight(plan.bounds)-58)];
    exit.autoresizingMask=NSViewMinXMargin|NSViewMinYMargin;
    button(exit.contentView,exit.bounds,@"关闭地图 (Esc)",@"xmark",self,@selector(map:));
    _flights=[[KIXFlights alloc] initWithFrame:NSMakeRect(0,0,620,410) scene:_world->scene()
        jump:^(NSInteger gate){
            KIXController *ctl=owner;
            if(ctl && ctl->_world->warpGate((int)gate)){
                [ctl clearInput];
                [ctl closePanels];
                [ctl tip:[NSString stringWithFormat:@"已到达 %ld 号登机口",(long)gate]];
            }
        } close:^{ [owner closePanels]; }];
    _flights.visitCounter=^(NSInteger index,NSString *label) {
        KIXController *ctl=owner;
        if(ctl && ctl->_world->warpCounter((int)index)){
            [ctl clearInput];
            [ctl closePanels];
            [ctl tip:[NSString stringWithFormat:@"4F  ·  %@ 值机柜台",label]];
        }
    };
    [root addSubview:_flights];
    show(_flights,NO,NO);
    for (NSView *v in @[_settings,_help,_tip,_telemetry,_mapPanel,_hub]) show(v,NO,NO);
}

- (void)layoutHUD {
    if (!_tools || !_mapPanel) return;
    NSView *root=_window.contentView;
    NSScreen *screen=_window.screen?:NSScreen.mainScreen;
    NSRect onScreen=[_window convertRectToScreen:[root convertRect:root.bounds toView:nil]];
    CGFloat strip=std::max({screen.safeAreaInsets.top,NSStatusBar.systemStatusBar.thickness,
                            NSMaxY(screen.frame)-NSMaxY(screen.visibleFrame)});
    NSRect safe=root.safeAreaRect;
    if (!NSIsEmptyRect(_window.contentLayoutRect))
        safe=NSIntersectionRect(safe,[root convertRect:_window.contentLayoutRect fromView:nil]);
    BOOL fullscreen=(_window.styleMask&NSWindowStyleMaskFullScreen)!=0;
    NSRect frame=hudArea(root.bounds,safe,onScreen,screen.frame,strip,fullscreen);
    [self layoutHUDInRect:frame];
}
- (void)layoutHUDInRect:(NSRect)frame {
    CGFloat width=NSWidth(frame),height=NSHeight(frame);
    CGFloat pad=width<830 || height<520 ? 12:18;
    CGFloat top=NSMaxY(frame)-pad,edge=NSMaxX(frame)-pad,left=NSMinX(frame)+pad;
    CGFloat mid=floor(NSMidX(frame)),bottom=NSMinY(frame)+pad;
    [_tools setFrameOrigin:NSMakePoint(edge-NSWidth(_tools.frame),top-NSHeight(_tools.frame))];
    auto centered=[&](NSView *panel,CGFloat w,CGFloat h) {
        panel.frame=NSMakeRect(floor(mid-w/2),floor(NSMidY(frame)-h/2),w,h);
    };
    centered(_flights,std::clamp<CGFloat>(floor(width*.79),560,792),std::clamp<CGFloat>(floor(height*.76),275,408));
    centered(_mapPanel,std::clamp<CGFloat>(floor(width-2*pad),630,1240),
             std::clamp<CGFloat>(floor(height-2*pad),382,820));
    for(NSView *panel in @[_settings,_help,_hub])
        [panel setFrameOrigin:NSMakePoint(edge-NSWidth(panel.frame),NSMinY(_tools.frame)-10-NSHeight(panel.frame))];
    CGFloat space=std::clamp<CGFloat>(floor(std::min(width*.19,height*.29)),168,208);
    NSSize size=[KIXMiniMap preferredSizeForAvailableSize:NSMakeSize(space,space)];
    CGFloat d=size.width+16;
    _dial.frame=NSMakeRect(left,bottom+44,d,d);
    _dial.cornerRadius=d/2;
    _mini.frame=NSMakeRect(8,8,size.width,size.height);
    _badge.frame=NSMakeRect(left+(d-188)/2,bottom,188,38);
    CGFloat metricsWidth=std::min<CGFloat>(455,NSMinX(_tools.frame)-left-12);
    _telemetry.frame=NSMakeRect(left,top-41,metricsWidth,35);
    _metrics.frame=NSMakeRect(10,8,metricsWidth-20,19);
    // A narrow window can show either an action or a lens controller to
    // the right of the map. Extra-wide interaction text moves above it.
    for(NSView *panel in @[_tip,_action,_lens]){
        CGFloat w=NSWidth(panel.frame);
        CGFloat x=std::max<CGFloat>(floor(mid-w/2),NSMaxX(_dial.frame)+12);
        CGFloat y=bottom;
        if(x+w>edge){x=floor(mid-w/2);y=NSMaxY(_dial.frame)+12;}
        [panel setFrameOrigin:NSMakePoint(x,y)];
    }
}

- (NSMenuItem *)add:(NSMenu *)menu label:(NSString *)name selector:(SEL)selector key:(NSString *)key {
    NSMenuItem *item = [menu addItemWithTitle:name action:selector keyEquivalent:key];
    item.target = self;
    return item;
}

- (void)about:(id)sender {
    NSString *note=@"关西国际机场漫游 · 非官方重建\n航班取自 2026 年 8 月 13 日的历史记录。\n柜位、机位、地景与起降轨迹含模拟内容。\n\n车站、岛体及远山由日本国土地理院地图资料重绘，远景距离有压缩。\n全国最新写真　最適化ベクトルタイル　DEM10B 标高瓦片\n公共数据使用条款";
    NSMutableParagraphStyle *style=[NSMutableParagraphStyle new];
    style.alignment=NSTextAlignmentCenter;
    style.lineSpacing=2;
    auto credits=[[NSMutableAttributedString alloc] initWithString:note attributes:@{
        NSFontAttributeName:[NSFont systemFontOfSize:11],
        NSParagraphStyleAttributeName:style,NSForegroundColorAttributeName:NSColor.labelColor}];
    [credits addAttribute:NSLinkAttributeName value:[NSURL URLWithString:@"https://maps.gsi.go.jp/development/ichiran.html"]
                     range:[note rangeOfString:@"全国最新写真"]];
    [credits addAttribute:NSLinkAttributeName value:[NSURL URLWithString:@"https://maps.gsi.go.jp/development/vt.html"]
                     range:[note rangeOfString:@"最適化ベクトルタイル"]];
    [credits addAttribute:NSLinkAttributeName value:[NSURL URLWithString:@"https://maps.gsi.go.jp/development/demtile.html"]
                     range:[note rangeOfString:@"标高瓦片" options:NSBackwardsSearch]];
    [credits addAttribute:NSLinkAttributeName value:[NSURL URLWithString:@"https://www.gsi.go.jp/kikakuchousei/kikakuchousei40182.html"]
                     range:[note rangeOfString:@"公共数据使用条款"]];
    [NSApp orderFrontStandardAboutPanelWithOptions:@{NSAboutPanelOptionCredits:credits}];
}
- (void)makeMenus {
    NSMenu *main = [[NSMenu alloc] initWithTitle:@"KIX"];
    auto group = ^NSMenu *(NSString *name) {
        NSMenuItem *item = [main addItemWithTitle:name action:NULL keyEquivalent:@""];
        item.submenu = [[NSMenu alloc] initWithTitle:name];
        return item.submenu;
    };
    NSMenu *app = group(@"KIX");
    [self add:app label:@"关于 KIX" selector:@selector(about:) key:@""];
    [app addItem:NSMenuItem.separatorItem];
    [self add:app label:@"显示与控制…" selector:@selector(settings:) key:@","];
    [app addItemWithTitle:@"隐藏 KIX" action:@selector(hide:) keyEquivalent:@"h"];
    [app addItem:NSMenuItem.separatorItem];
    [app addItemWithTitle:@"退出 KIX" action:@selector(terminate:) keyEquivalent:@"q"];
    NSMenu *view = group(@"漫游");
    [self add:view label:@"开始漫游" selector:@selector(start:) key:@"\r"];
    [self add:view label:@"从车站开始或停止导览" selector:@selector(guide:) key:@"g"];
    _mapShortcut=[self add:view label:@"机场导览图" selector:@selector(map:) key:@"\t"];
    _mapShortcut.keyEquivalentModifierMask=0;
    [self add:view label:@"航班、登机口与值机柜台…" selector:@selector(flights:) key:@"f"];
    [self add:view label:@"复位" selector:@selector(reset:) key:@"r"];
    [self add:view label:@"显示或隐藏界面" selector:@selector(toggle:) key:@"."];
    [self add:view label:@"切换全屏" selector:@selector(fullscreen:) key:@"f"].keyEquivalentModifierMask =
        NSEventModifierFlagCommand | NSEventModifierFlagControl;
    // Keep numeric shortcuts stable. Group other destinations by floor
    // in the system menu, without changing their indices in scene.spots.
    NSMenu *places=group(@"地点");
    [self add:places label:@"在地图中选择…" selector:@selector(map:) key:@""];
    [places addItem:NSMenuItem.separatorItem];
    NSArray *titles=@[@"塔台",@"T1 · 1F",@"T1 · 2F 与车站",@"T1 · 3F",@"T1 · 4F",@"T2 · 1F",@"T2 · 2F"];
    NSMutableDictionary<NSNumber*,NSMenu*> *floors=[NSMutableDictionary dictionary];
    NSMutableArray<NSMenuItem*> *items=[NSMutableArray array];
    NSArray *spots=_world->scene()[@"spots"];
    for (int i=0;i<_world->count();i++) {
        NSString *key=i<10?[NSString stringWithFormat:@"%d",(i+1)%10]:@"";
        NSArray *p=spots[i];
        NSInteger floor=[_mini levelAtX:[p[2] doubleValue] y:[p[3] doubleValue] z:[p[4] doubleValue]];
        NSMenu *parent=places;
        if(i>=10){
            parent=floors[@(floor)];
            if(!parent)floors[@(floor)]=parent=[[NSMenu alloc]initWithTitle:titles[floor]];
        }
        NSMenuItem *item=[self add:parent label:_world->name(i) selector:@selector(jump:) key:key];
        item.tag=i;
        item.keyEquivalentModifierMask=0;
        [items addObject:item];
    }
    _places=items.copy;
    if(floors.count)[places addItem:NSMenuItem.separatorItem];
    for (int i : {1,2,3,4,5,6,0})if(NSMenu *sub=floors[@(i)])
        [places addItemWithTitle:sub.title action:NULL keyEquivalent:@""].submenu=sub;
    _spy=group(@"观机");
    [self add:_spy label:@"到附近窗边看飞机    J" selector:@selector(windowSeat:) key:@""].tag=0;
    NSMenuItem *parked=[_spy addItemWithTitle:@"选择停机位" action:NULL keyEquivalent:@""];
    _stands=[[NSMenu alloc] initWithTitle:parked.title];
    parked.submenu=_stands;
    NSDictionary *fleet=_world->scene()[@"fleet"];
    for(int gate=1;gate<=38;gate++){
        NSDictionary *plane=fleet[[@(gate) stringValue]];
        if(!plane)continue;
        NSString *label=[NSString stringWithFormat:@"%02d  ·  %@    %@     %@",gate,plane[@"flight"],plane[@"model"],plane[@"reg"]];
        [self add:_stands label:label selector:@selector(windowSeat:) key:@""].tag=gate;
    }
    for(int i=0;i<int(kix::Traffic::count);i++){
        if(i%3==0){
            [_spy addItem:NSMenuItem.separatorItem];
            [_spy addItem:[NSMenuItem sectionHeaderWithTitle:i==0?@"A 跑道  ·  起飞演示    T":@"B 跑道  ·  降落演示    L"]];
        }
        NSString *flight=@(kix::Traffic::flights[i].data());
        NSString *model=_world->scene()[@"traffic"][flight][@"model"];
        NSString *name=[NSString stringWithFormat:@"%@   %@    %@",flight,model?:@"",kix::Traffic::landing(i)?@"24R":@"24L"];
        auto item=[self add:_spy label:name selector:@selector(watchFlight:) key:@""];
        item.tag=i;
        item.image=symbol(kix::Traffic::landing(i)?@"airplane.arrival":@"airplane.departure",13);
    }
    [_spy addItem:NSMenuItem.separatorItem];
    [self add:_spy label:@"放大" selector:@selector(zoomIn:) key:@"="];
    [self add:_spy label:@"缩小" selector:@selector(zoomOut:) key:@"-"];
    [self add:_spy label:@"恢复 1× 视野" selector:@selector(actualSize:) key:@"0"];
    NSMenu *window = group(@"窗口");
    [window addItemWithTitle:@"最小化" action:@selector(performMiniaturize:) keyEquivalent:@"m"];
    [window addItemWithTitle:@"缩放" action:@selector(performZoom:) keyEquivalent:@""];
    [window addItemWithTitle:@"关闭" action:@selector(performClose:) keyEquivalent:@"w"];
    [self add:group(@"帮助") label:@"漫游操作" selector:@selector(help:) key:@"?"];
    NSApp.mainMenu = main;
    NSApp.windowsMenu = window;
}

- (void)clearInput {
    _keys.fill(false);
    _motion={};
    _drag = 0;
    _yaw = _pitch = 0;
}
- (void)closePanels {
    show(_settings,NO); show(_help,NO);
    if(_popup==_hub)expand(_hub,_tools,NO);
    _popup=nil;
    if(_mapOpen || [_window.firstResponder isKindOfClass:NSControl.class])[_window makeFirstResponder:nil];
    [self syncMapShortcut];
    if(_flightsOpen){
        _flightsOpen=NO;
        [_window makeFirstResponder:nil];
        [self navigationKeys:YES];
        show(_flights,NO);
        [self updateControls];
    }
    if(_mapOpen) {
        _mapOpen=NO;
        expand(_mapPanel,_dial,NO);
        [self updateControls];
    }
}
- (void)updateControls {
    [self syncMapShortcut];
    show(_tools,!_hidden && !_mapOpen && !_flightsOpen);
    show(_dial,!_hidden && !_mapOpen && !_flightsOpen);
    show(_badge,!_hidden && !_mapOpen && !_flightsOpen);
    show(_telemetry,!_hidden && !_mapOpen && !_flightsOpen && _stats.state == NSControlStateValueOn);
    [self layoutHUD];
    [self refresh:CACurrentMediaTime()];
}
- (void)tip:(NSString *)tip {
    _message.stringValue = tip;
    _tipEnd = CACurrentMediaTime() + 3;
    _nextRefresh = 0;
}
- (void)start:(id)sender {
    [self clearInput];
    [self closePanels];
    _world->tour(false);
    [self tip:@"WASD 移动　⇧ 加速　拖动或双指滑动环视"];
    [self updateControls];
}
- (void)guide:(id)sender {
    [self clearInput];
    [self closePanels];
    bool on=!_world->touring();
    _world->tour(on);
    if(on)[self tip:@"自动导览中　按 G 停止，移动可随时接管"];
    else _tipEnd=0;
    [self updateControls];
}
- (void)sound:(id)sender {
    BOOL request=_sound.state==NSControlStateValueOn;
    _world->sound(request);
    _nextRefresh=0;
}
- (void)menu:(id)sender {
    BOOL open=_popup!=_hub;
    [self clearInput];
    [self closePanels];
    _hidden=NO;
    if(open){_popup=_hub;expand(_hub,_tools,YES);}
    [self updateControls];
}
#if !KIX_FIRST_PERSON_ONLY
- (void)restorePlayerView {
    auto defaults=NSUserDefaults.standardUserDefaults;
    _firstBody=[defaults boolForKey:@"ShowBody"];
    // View zero is an explicit choice. Only a fresh install starts in follow.
    id saved=[defaults objectForKey:@"PlayerView"];
    NSInteger view=[saved isKindOfClass:NSNumber.class] ? [saved integerValue] : 2;
    [self setPlayerView:view>=0 && view<=2 ? view : 2];
}
- (void)setPlayerView:(NSInteger)view {
    _thirdPerson=view==2;
    if(!_thirdPerson)_firstBody=view==1;
    _perspective.selectedSegment=view;
    _world->showPlayer(view!=0);
    _world->thirdPerson(_thirdPerson);
    [_map setAvatarEnabled:view!=0];
    [_mini setAvatarEnabled:view!=0];
    _camera.title=_thirdPerson?@"第一人称":@"跟随 NASA";
    _camera.image=symbol(_thirdPerson?@"eye.fill":@"figure.walk",21);
    _camera.accessibilityLabel=_camera.title;
    _camera.toolTip=[_camera.title stringByAppendingString:@"  (V)"];
}
- (void)perspective:(id)sender {
    [self clearInput];
    [self setPlayerView:_perspective.selectedSegment];
    if (!_uiTest && !_playtest) {
        auto defaults=NSUserDefaults.standardUserDefaults;
        [defaults setInteger:_perspective.selectedSegment forKey:@"PlayerView"];
        [defaults setBool:_firstBody forKey:@"ShowBody"];
    }
    [self updateControls];
}
- (void)camera:(id)sender {
    [self closePanels];
    _perspective.selectedSegment=_thirdPerson ? (_firstBody?1:0) : 2;
    [self perspective:_perspective];
    [self tip:_thirdPerson?@"跟随 NASA　双指开合调远近　V 返回":@"第一人称　按 V 跟随 NASA"];
    [self updateControls];
}
#endif
- (void)settings:(id)sender {
    [self clearInput];
    if(_mapOpen || _flightsOpen || _popup==_hub)[self closePanels];
    _hidden = NO;
    show(_help,NO);
    _popup=_popup==_settings ? nil : _settings;
    show(_settings,_popup==_settings);
    [self updateControls];
}
- (void)help:(id)sender {
    [self clearInput];
    if(_mapOpen || _flightsOpen || _popup==_hub)[self closePanels];
    _hidden = NO;
    show(_settings,NO);
    _popup=_popup==_help ? nil : _help;
    show(_help,_popup==_help);
    [self updateControls];
}
- (BOOL)tabNavigates {
    return _flightsOpen || (!_hidden &&
        ([_window.firstResponder isKindOfClass:NSControl.class] ||
         _popup!=nil));
}
- (void)syncMapShortcut {
    NSString *key=[self tabNavigates]?@"":@"\t";
    if(_mapShortcut && ![_mapShortcut.keyEquivalent isEqual:key])_mapShortcut.keyEquivalent=key;
}
- (void)navigationKeys:(BOOL)enabled {
    // Plain digits and Tab must reach AppKit's field editor during search.
    [self syncMapShortcut];
    for(NSMenuItem *item in _places)if(item.tag<10)
        item.keyEquivalent=enabled?[NSString stringWithFormat:@"%ld",(long)(item.tag+1)%10]:@"";
}
- (void)flights:(id)sender {
    if(!_flightsOpen){
        [self clearInput];
        [self closePanels];
        _hidden=NO;
        _flightsOpen=YES;
        [self navigationKeys:NO];
        [self updateControls];
        show(_flights,YES);
    }
    [_flights focusSearch];
}
- (void)map:(id)sender {
    if(_mapOpen){[self closePanels];return;}
    [self clearInput];
    [self closePanels];
    _mapOpen=YES;
    _hidden=NO;
    [self updateControls];
    [_map followPlayer];
    expand(_mapPanel,_dial,YES);
}
- (BOOL)canAdjustZoom {
#if !KIX_FIRST_PERSON_ONLY
    if(_thirdPerson) return YES;
#endif
    return _world->canZoom();
}
- (void)fullscreen:(id)sender {
    [self closePanels];
    [self clearInput];
    [_window toggleFullScreen:sender];
}
- (void)reset:(id)sender {
    [self closePanels];
    [self clearInput];
    _world->reset();
    _nextRefresh = 0;
}
- (void)jump:(NSMenuItem *)sender {
    [self closePanels];
    [self clearInput];
    _world->warp((int)sender.tag);
    [self tip:_world->name((int)sender.tag)];
    _nextRefresh = 0;
}
- (void)observations:(id)sender {
    [self clearInput];
    [self closePanels];
    NSMenu *popup=[_spy copy];
    [popup popUpMenuPositioningItem:nil atLocation:NSMakePoint(0,NSHeight(_lens.bounds)+8+popup.size.height) inView:_lens];
}
- (void)watchIndex:(int)i {
    [self clearInput];
    [self closePanels];
    if(!_world->watch(i)){[self tip:@"塔台观景暂不可用"];return;}
    _tipEnd=0;
    _nextRefresh=0;
}
- (void)watchFlight:(NSMenuItem *)sender { [self watchIndex:int(sender.tag)]; }
- (void)takeoff:(id)sender {
    int last=_world->following();
    [self watchIndex:last>=0&&last<3?(last+1)%3:0];
}
- (void)land:(id)sender {
    int last=_world->following();
    [self watchIndex:last>=3?3+(last-2)%3:3];
}
- (void)windowSeat:(NSMenuItem *)sender {
    [self clearInput];
    [self closePanels];
    if(!_world->window(int(sender.tag))){[self tip:@"此处暂无停机位"];return;}
    _tipEnd=0;
    _nextRefresh=0;
}
- (void)zoomBy:(double)ratio {
    if(![self canAdjustZoom]){[self tip:@"按 J 到窗边，或按 T、L 去塔台观机"];return;}
    _world->magnify(ratio);
    _nextRefresh=0;
}
- (void)zoomIn:(id)sender { [self zoomBy:1.25]; }
- (void)zoomOut:(id)sender { [self zoomBy:.8]; }
- (void)actualSize:(id)sender { [self zoomBy:1./_world->zoom()]; }

- (void)sensitivity:(id)sender {
    if(sender!=_sensitivity)_sensitivity.doubleValue=1;
    _gain.stringValue=[NSString stringWithFormat:@"%.0f%%",100*_sensitivity.doubleValue];
    if (!_uiTest && !_playtest)
        [NSUserDefaults.standardUserDefaults setDouble:_sensitivity.doubleValue forKey:@"LookSensitivity"];
}
- (void)quality:(id)sender {
    _world->quality((int)_quality.selectedSegment);
}
- (void)brightness:(id)sender {
    float offset=sender==_brightness ? _brightness.floatValue : 0;
    if (std::abs(offset)<.035f) offset=0;
    _world->exposure(offset);
    _brightness.floatValue=_world->exposure();
    _stops.stringValue=offset ? [NSString stringWithFormat:@"%+.2f EV",_world->exposure()] : @"自动";
    _brightness.accessibilityValueDescription=_stops.stringValue;
}
- (void)toggle:(id)sender {
    [self closePanels];
    _hidden = !_hidden;
    [self updateControls];
}
- (void)stats:(id)sender {
    if (sender != _stats) _stats.state = _stats.state ? NSControlStateValueOff : NSControlStateValueOn;
    [self updateControls];
}
- (NSMenu *)liftMenu {
    int here = _world->liftFloor();
    if (here < 1) return nil;
    NSMenu *menu = [[NSMenu alloc] initWithTitle:@"中庭玻璃电梯"];
    menu.autoenablesItems = NO;
    menu.minimumWidth = 210;
    [menu addItem:[NSMenuItem sectionHeaderWithTitle:menu.title]];
    NSArray *names = @[@"国际到达大厅", @"中庭与连廊", @"中庭回廊", @"国际出发大厅"];
    NSArray *symbols = @[@"airplane.arrival", @"tram", @"bag", @"airplane.departure"];
    for (int floor=4; floor>=1; floor--) {
        NSString *label = [NSString stringWithFormat:@"%dF　%@", floor, names[floor-1]];
        NSMenuItem *item = [self add:menu label:label selector:@selector(selectFloor:) key:@""];
        item.image = symbol(symbols[floor-1],14);
        item.tag = floor;
        item.enabled = floor != here;
        if (floor == here) item.state = NSControlStateValueOn;
    }
    return menu;
}
- (void)selectFloor:(NSMenuItem *)sender {
    if (!sender.enabled) return;
    if (!_world->callLift((int)sender.tag, NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion))
        [self tip:@"请靠近电梯门再试"];
    _nextRefresh = 0;
}
- (void)chooseFloor:(NSMenu *)menu {
    [self clearInput];
    [self closePanels];
    _tipEnd = 0;
    [self updateControls];
    // Stop movement while AppKit runs its own menu tracking loop. If the
    // window loses focus or Esc cancels, leave the pointer released.
    _selectingLift = YES;
    _scene.paused = YES;
    NSSize size = menu.size;
    NSPoint anchor = NSMakePoint(floor(NSMidX(_action.frame)-size.width*.5),NSMaxY(_action.frame)+size.height+8);
    @try {
        [menu popUpMenuPositioningItem:nil atLocation:anchor inView:_window.contentView];
    } @finally {
        _selectingLift = NO;
        [self clearInput];
        [self resumeIfVisible];
    }
}
- (void)interact:(id)sender {
    if (_selectingLift || !_world->action().length) return;
    NSMenu *menu = [self liftMenu];
    if (menu) [self chooseFloor:menu];
    else {
        int bus=_world->busDestination();
        [self clearInput];
        _world->interact();
        if(bus)[self tip:bus==2 ? @"到达 T2 · 国内线楼前" : @"到达 Aeroplaza · 1F 下客区"];
    }
    _nextRefresh = 0;
}

- (BOOL)consume:(NSEvent *)event {
    if (!_world || _closing || _selectingLift) return NO;
    BOOL key = event.type==NSEventTypeKeyDown || event.type==NSEventTypeKeyUp;
    if (!key) {
        if(event.type==NSEventTypeLeftMouseUp || event.type==NSEventTypeRightMouseUp) {
            if(_drag!=(event.type==NSEventTypeLeftMouseUp?1:2))return NO;
            _drag=0;
            return YES;
        }
        // Full-size content extends underneath the frame view. A drag may
        // cross that boundary or start over a panel. Neither moves the camera.
        NSPoint pos=event.locationInWindow;
        if(!NSPointInRect(pos,_window.contentLayoutRect) ||
           [_window.contentView hitTest:pos]!=_scene) {
            _drag=0;
            return NO;
        }
    }
    if (!_uiTest && !_playtest) {
        if(!NSApp.isActive || !_window.isKeyWindow || !_window.isVisible || _window.isMiniaturized) return NO;
        // An actual foreground input supersedes an unmatched sleep event.
        if((_scene.paused || _sleeping) &&
           ((event.type==NSEventTypeKeyDown && !event.isARepeat) ||
            event.type==NSEventTypeLeftMouseDown || event.type==NSEventTypeRightMouseDown ||
            (event.type==NSEventTypeScrollWheel && event.momentumPhase==NSEventPhaseNone &&
             !(event.phase & (NSEventPhaseEnded|NSEventPhaseCancelled))))) {
            _sleeping=0;
            [self resumeIfVisible];
        }
        if(_scene.paused || _sleeping) return NO;
    }
    if(_flightsOpen){
        if(event.type==NSEventTypeKeyDown && event.keyCode==kVK_Escape){
            id editor=_window.firstResponder;
            if([editor respondsToSelector:@selector(hasMarkedText)] && [editor hasMarkedText])return NO;
            [self closePanels];
            return YES;
        }
        if(event.type==NSEventTypeLeftMouseDown){
            [self closePanels];
            return YES;
        }
        return NO;
    }
    switch (event.type) {
        case NSEventTypeKeyDown:
        case NSEventTypeKeyUp: {
            unsigned short code = event.keyCode;
            BOOL down = event.type == NSEventTypeKeyDown;
            if (down && (event.modifierFlags & systemMods)) return NO;
            if (_mapOpen && [_map handleMapKey:event]) return YES;
            if (down && code==kVK_Tab && [self tabNavigates]) {
                if(event.modifierFlags & NSEventModifierFlagShift)[_window selectPreviousKeyView:nil];
                else [_window selectNextKeyView:nil];
                return YES;
            }
            if (_popup==_settings && [_window.firstResponder isKindOfClass:NSControl.class] &&
                code >= kVK_LeftArrow && code <= kVK_UpArrow && !_keys[code]) return NO;
            if (std::find(movement.begin(),movement.end(),code) != movement.end()) {
                if (_mapOpen || _popup) {
                    _keys[code]=false;
                    return YES;
                }
                if (!down || !event.isARepeat) _keys[code] = down;
                return YES;
            }
            if (!down) return NO;
            if(code==kVK_ANSI_Equal || code==kVK_ANSI_KeypadPlus){[self zoomIn:nil];return YES;}
            if(code==kVK_ANSI_Minus || code==kVK_ANSI_KeypadMinus){[self zoomOut:nil];return YES;}
            if (event.isARepeat) return YES;
            auto number = std::find(digits.begin(),digits.end(),code);
            if (number != digits.end() && NSUInteger(number-digits.begin()) < _places.count) {
                [self jump:_places[number-digits.begin()]];
                return YES;
            }
            switch (code) {
                case kVK_Escape:
                    if (_drag) [self clearInput];
                    else if (_popup || _mapOpen) [self closePanels];
                    else if (_world->touring()) [self guide:nil];
                    else if (_hidden) [self toggle:nil];
                    else if (_world->inLift()) [self reset:nil];
                    else [self menu:nil];
                    break;
#if !KIX_FIRST_PERSON_ONLY
                case kVK_ANSI_V: [self camera:nil]; break;
#endif
                case kVK_ANSI_T: [self takeoff:nil]; break;
                case kVK_ANSI_L: [self land:nil]; break;
                case kVK_ANSI_J: [self windowSeat:nil]; break;
                case kVK_ANSI_G: [self guide:nil]; break;
                case kVK_ANSI_R: [self reset:nil]; break;
                case kVK_ANSI_M:
                case kVK_Tab: [self map:nil]; break;
                case kVK_ANSI_H: [self toggle:nil]; break;
                case kVK_ANSI_F: [self stats:nil]; break;
                case kVK_ANSI_E: [self interact:nil]; break;
                case kVK_ANSI_Slash: [self help:nil]; break;
                default: return NO;
            }
            return YES;
        }
        case NSEventTypeLeftMouseDown:
        case NSEventTypeRightMouseDown:
            if (_popup || _mapOpen) {
                [self closePanels];
                return YES;
            }
            if(event.modifierFlags & systemMods) return NO;
            [_window makeFirstResponder:nil];
            _drag=event.type==NSEventTypeLeftMouseDown?1:2;
            return YES;
        case NSEventTypeMagnify:
            if([self canAdjustZoom] && !_mapOpen && !_popup){
                [self zoomBy:std::exp(1.5*std::clamp(double(event.magnification),-.5,.5))];
                return YES;
            }
            break;
        case NSEventTypeScrollWheel:
            if (!_mapOpen && !_popup &&
                !(event.modifierFlags & systemMods) && event.momentumPhase==NSEventPhaseNone &&
                !(event.phase & (NSEventPhaseEnded|NSEventPhaseCancelled))) {
                // Reverse both axes of precise two-finger input locally.
                // Ticked wheels retain their old direction. Ignore momentum.
                float gain = (event.hasPreciseScrollingDeltas ? kix::Movement::pad : kix::Movement::wheel) * _sensitivity.floatValue;
                _yaw += gain * event.scrollingDeltaX;
                _pitch += gain * kix::Movement::vertical * event.scrollingDeltaY;
                return YES;
            }
            break;
        case NSEventTypeLeftMouseDragged:
        case NSEventTypeRightMouseDragged:
            if (_drag==(event.type==NSEventTypeLeftMouseDragged?1:2)) {
                const float gain = kix::Movement::drag * _sensitivity.floatValue;
                _yaw += gain * event.deltaX;
                _pitch -= gain * kix::Movement::vertical * event.deltaY;
                return YES;
            }
            break;
        default: break;
    }
    return NO;
}

- (Input)input:(double)dt {
    Input input;
    input.forward = int(_keys[kVK_ANSI_W])-int(_keys[kVK_ANSI_S]);
    input.right = int(_keys[kVK_ANSI_D])-int(_keys[kVK_ANSI_A]);
    input.yaw = _yaw + dt * 1.55 * (int(_keys[kVK_RightArrow])-int(_keys[kVK_LeftArrow]));
    input.pitch = _pitch + dt * 1.1 * (int(_keys[kVK_UpArrow])-int(_keys[kVK_DownArrow]));
    bool quick = (NSEvent.modifierFlags & NSEventModifierFlagShift) != 0;
    double speed=_motion.stride(dt,input.forward,input.right,quick);
    input.pace=static_cast<float>(speed);
    input.fast=quick;
    return input;
}

- (void)refresh:(double)now {
    _nextRefresh = now + .18;
    if (_tour.tag != int(_world->touring())) {
        _tour.tag=int(_world->touring());
        _tour.title=_tour.tag?@"停止导览":@"自动导览";
        _tour.image=symbol(_tour.tag?@"stop.fill":@"play.fill");
        _tour.toolTip=_tour.tag?@"停止自动导览 (G)":@"从车站自动导览 (G)";
        _tour.accessibilityLabel=_tour.toolTip;
    }
    if(!_settings.hidden){
        BOOL on=_sound.state==NSControlStateValueOn;
        _audioState.stringValue=!on?@"" : _world->soundReady()?@"已开启" :
            (_world->soundFailed()?@"设备未就绪，重试中":@"正在连接…");
    }
    NSString *location=_world->location();
    if(![_place.toolTip isEqual:location]){
        _place.toolTip=location;
        NSString *shortName=location;
        NSDictionary *style=@{NSFontAttributeName:_place.font};
        while(shortName.length && ceil([shortName sizeWithAttributes:style].width)>_place.titleAllowance){
            NSRange last=[shortName rangeOfComposedCharacterSequenceAtIndex:shortName.length-1];
            if(last.location==0){shortName=@"地图";break;}
            shortName=[shortName substringToIndex:last.location];
            NSString *trim=[shortName stringByAppendingString:@"…"];
            if(ceil([trim sizeWithAttributes:style].width)<=_place.titleAllowance){shortName=trim;break;}
        }
        _place.title=shortName.length?shortName:@"机场地图";
        _place.accessibilityLabel=[NSString stringWithFormat:@"打开地图 (M)，当前位置 %@",location];
        for(NSMenuItem *item in _places)
            item.state=[item.title isEqual:location]?NSControlStateValueOn:NSControlStateValueOff;
    }
    NSString *action = _world->action();
    if (action.length) {
        NSString *prompt = [action stringByAppendingString:@"  (E)"];
        if (![_action.title isEqual:prompt]) {
            _action.title = prompt;
            _action.image = symbol(_world->busDestination() ? @"bus.fill" :
                                   (_world->liftFloor()>0 || [action containsString:@"电梯"]) ? @"arrow.up.and.down.square" :
                                   _world->inLift() ? @"forward.end.fill" : @"hand.tap",14);
            _action.accessibilityLabel = prompt;
            [_action setFrameSize:NSMakeSize(std::clamp<CGFloat>(_action.intrinsicContentSize.width+20,160,560),44)];
            [self layoutHUD];
        }
    }
    [self updatePosition:now];
    BOOL clear = !_hidden && !_mapOpen && !_flightsOpen && !_popup;
    show(_action,clear && action.length);
    show(_tip,clear && !action.length && now < _tipEnd);
    BOOL optics=clear && !_world->touring() && _world->canZoom() && !action.length && now>=_tipEnd;
    if(optics){
        int i=_world->following();
        _observation.title=i>=0?[NSString stringWithFormat:@"%@ · 演示",@(kix::Traffic::flights[i].data())]:
            (_world->inTower()?@"塔台观景":@"窗边观机");
        _observation.accessibilityLabel=[@"选择航班，" stringByAppendingString:_observation.title];
        _power.title=[NSString stringWithFormat:@"%.1f×",_world->zoom()];
        _power.accessibilityLabel=[_power.title stringByAppendingString:@"，恢复一倍视野"];
    }
    show(_lens,optics);
    if (!_telemetry.hidden) {
        Stats s = _world->stats();
        NSString *summary = [NSString stringWithFormat:@"%.0f fps    GPU %.1f ms    CPU %.1f ms    %d × %d",
                             s.fps, s.gpuMS, s.cpuMS, s.width,s.height];
        _metrics.stringValue = NSWidth(_telemetry.frame)<342 ?
            [NSString stringWithFormat:@"%.0f fps    GPU %.1f ms    CPU %.1f ms",s.fps,s.gpuMS,s.cpuMS] :
            NSWidth(_telemetry.frame)<400 ? summary :
            [summary stringByAppendingFormat:@"    %d 次绘制",s.draws];
    }
}

- (void)updatePosition:(double)now {
    if (_hidden || _flightsOpen) return;
    const Pose& p=_world->pose();
    id view=_mapOpen?(id)_map:(id)_mini;
    [view setTrainDestination:_world->trainDestination() offset:_world->trainOffset()];
    [view updateX:p.x y:p.y z:p.z yaw:p.yaw];
    _nextMapFrame=now+1./24.;
}

- (void)drawInMTKView:(MTKView *)view {
    if (!_world || _closing || _sleeping || _selectingLift || NSIsEmptyRect(view.bounds)) return;
    if (view.paused && !_launchFrame && !_playtest && !_uiTest) return;
    double now = CACurrentMediaTime();
    double dt = _lastFrame ? std::clamp(now-_lastFrame,0.,.08) : 1./60.;
    _lastFrame = now;
    Input input = [self input:dt];
    if (_playtest && _fixedLocation==-3) {
        double t=std::max(0.,now-_testStart);
        int index=std::min(5,int(t*6./_playtest));
        if(index!=_testLocation){
            _testLocation=index;
            if(!_world->watch(index)){fprintf(stderr,"Invalid tower camera %d\n",index);exit(4);}
            fprintf(stderr,"Playtest %.2fs  %s at %.1fx\n",t,kix::Traffic::flights[index].data(),_world->zoom());
        }
        input={};
    } else if (_playtest && _fixedLocation != -2) {
        double t = now - _testStart;
        int count = std::max(1,_world->count());
        int index = _fixedLocation >= 0 ? _fixedLocation : int(t * count / _playtest) % count;
        if (index != _testLocation) {
            _testLocation = index;
            _world->warp(index);
            fprintf(stderr,"Playtest %.2fs  %s\n",t,_world->name(index).UTF8String);
        }
        input.yaw = dt * .78;
        input.pitch = dt * .42 * std::cos(t*1.6);
        input.forward = .75;
        input.fast = false;
        input.pace=kix::Movement::walk;
        if(_holdView)input={};
    }
    try {
        if (_world->draw(view,dt,input)) _yaw = _pitch = 0;
    } catch(const std::exception &e) {
        fprintf(stderr,"KIX draw: %s\n",e.what());
        if(_uiTest || _playtest) exit(3);
        [self pauseRendering];
        _closing=YES;
        NSString *details=@(e.what());
        dispatch_async(dispatch_get_main_queue(),^{
            NSAlert *alert=[NSAlert new];
            alert.messageText=@"无法继续绘制场景";
            alert.informativeText=details ?: @"请重新打开 KIX。";
            [alert runModal];
            [NSApp terminate:nil];
        });
        return;
    }
    if (now >= _nextRefresh) [self refresh:now];
    else if (now>=_nextMapFrame) [self updatePosition:now];
}
- (void)mtkView:(MTKView *)view drawableSizeWillChange:(CGSize)size { _nextRefresh = 0; }
- (void)windowDidResize:(NSNotification *)note { [self layoutHUD]; }
- (void)windowDidMove:(NSNotification *)note { [self layoutHUD]; }
- (void)windowDidChangeScreen:(NSNotification *)note { [self layoutHUD]; [self resumeIfVisible]; }
- (void)windowDidChangeBackingProperties:(NSNotification *)note { [self layoutHUD]; }
- (void)applicationDidChangeScreenParameters:(NSNotification *)note { [self layoutHUD]; }
- (void)windowDidEnterFullScreen:(NSNotification *)note { [self layoutHUD]; [self resumeIfVisible]; }
- (void)windowDidExitFullScreen:(NSNotification *)note { [self layoutHUD]; [self resumeIfVisible]; }
- (void)windowDidEndLiveResize:(NSNotification *)note { [self resumeIfVisible]; }
- (void)windowWillMiniaturize:(NSNotification *)note { [self pauseRendering]; }
- (void)windowDidDeminiaturize:(NSNotification *)note { [self resumeIfVisible]; }
- (void)applicationDidUnhide:(NSNotification *)note { [self resumeIfVisible]; }
- (void)pauseRendering {
    [self clearInput];
    _scene.paused=YES;
    _lastFrame=0;
    if(_world)_world->sound(false);
}
- (void)powerChanged:(NSNotification *)notification {
    NSString *name=notification.name;
    if([name isEqual:NSWorkspaceWillSleepNotification])_sleeping|=1u;
    if([name isEqual:NSWorkspaceScreensDidSleepNotification])_sleeping|=2u;
    if([name isEqual:NSWorkspaceDidWakeNotification])_sleeping&=~1u;
    if([name isEqual:NSWorkspaceScreensDidWakeNotification])_sleeping&=~2u;
    if(_sleeping)[self pauseRendering];
    else [self resumeIfVisible];
}
- (void)resumeIfVisible {
    if (!_scene || !_world || _closing || _sleeping || _playtest || _uiTest || _selectingLift) return;
    BOOL playable = NSApp.isActive && !NSApp.isHidden && _window.isKeyWindow &&
                    _window.isVisible && !_window.isMiniaturized &&
                    (_window.occlusionState & NSWindowOcclusionStateVisible);
    if (!playable) [self clearInput];
    if (_scene.paused == playable) {
        _lastFrame = 0;
        _scene.paused = !playable;
        if (_sound.state==NSControlStateValueOn)_world->sound(playable);
    }
}
- (void)windowDidChangeOcclusionState:(NSNotification *)note { [self resumeIfVisible]; }
- (void)windowDidBecomeKey:(NSNotification *)note { [self resumeIfVisible]; }
- (void)applicationDidBecomeActive:(NSNotification *)note { [self resumeIfVisible]; }
- (void)windowDidResignKey:(NSNotification *)note { [self pauseRendering]; }
- (void)applicationWillResignActive:(NSNotification *)note { [self pauseRendering]; }
- (void)windowWillEnterFullScreen:(NSNotification *)note { [self clearInput]; }
- (void)windowWillExitFullScreen:(NSNotification *)note { [self clearInput]; }
- (void)windowWillClose:(NSNotification *)note { _closing=YES; [self pauseRendering]; }
- (BOOL)applicationShouldTerminateAfterLastWindowClosed:(NSApplication *)sender { return YES; }
- (void)applicationWillTerminate:(NSNotification *)note {
    if (_uiTest && [NSProcessInfo.processInfo.arguments containsObject:@"--titled-close"]) {
        if (!_closing) { fprintf(stderr,"Close bypassed window delegate\n"); exit(2); }
        fprintf(stderr,"Window closed via AppKit, terminating\n");
    }
    _closing=YES;
    [NSWorkspace.sharedWorkspace.notificationCenter removeObserver:self];
    [self pauseRendering];
    [_testLink invalidate];
    _testLink=nil;
    _scene.paused = YES;
    _scene.delegate = nil;
    _scene.controller = nil;
    _window.controller = nil;
    _world.reset();
}

- (void)testFrame:(CADisplayLink *)link {
    if (_closing || !_world || link!=_testLink) return;
    if (!_testStart) _testStart = CACurrentMediaTime();
    if (CACurrentMediaTime() - _testStart >= _playtest) {
        [link invalidate];
        _testLink=nil;
        if(_fixedLocation==-2 && _playtest>=930 && !_returned){
            fprintf(stderr,"Tour did not return in time\n"); exit(4);
        }
        // Let the compositor return the final presented timestamps before
        // summarizing. No simulation or additional frames during the drain.
        [NSApp performSelector:@selector(terminate:) withObject:nil afterDelay:.15];
        return;
    }
    [_scene draw];
    if (_world->tourFailed()) { fprintf(stderr,"Guided walk failed\n");exit(4); }
    if (_fixedLocation==-2 && !_returned && !_world->touring()) {
        const Pose& p=_world->pose();
        NSArray *origin=_world->scene()[@"spots"][0];
        _returned=std::hypot(p.x-[origin[2] doubleValue],p.y-[origin[3] doubleValue])<=.2 &&
                  std::abs(p.z-[origin[4] doubleValue])<.01;
        if(!_returned){ fprintf(stderr,"Tour ended outside station\n"); exit(4); }
        fprintf(stderr,"Guided return to station %.3f s\n",CACurrentMediaTime()-_testStart);
    }
}

- (void)testClose {
    // Exercise the real title bar and termination path behind the desktop.
    // No global events, cursor motion, or interaction with other windows.
    NSArray *args=NSProcessInfo.processInfo.arguments;
    if([args containsObject:@"--search"]) [self flights:nil];
    if([args containsObject:@"--plan"]) [self map:nil];
    [_scene draw];
    NSButton *close=[_window standardWindowButton:NSWindowCloseButton];
    if(!close.enabled || !close.window) { fprintf(stderr,"Missing close button\n"); exit(2); }
    if([args containsObject:@"--perform-close"]) [_window performClose:nil];
    else [close performClick:nil];
    dispatch_after(dispatch_time(DISPATCH_TIME_NOW,3*NSEC_PER_SEC),dispatch_get_main_queue(),^{
        fprintf(stderr,"Application remained alive after close\n"); exit(2);
    });
}

- (void)testUI {
    auto require = [](bool success, const char *reason) {
        if (!success) {
            fprintf(stderr,"UI test failed: %s\n",reason);
            exit(2);
        }
    };
    [_scene draw];
    require(_places.count == NSUInteger(_world->count()) && _world->count()>0,"location menu");
    NSMenuItem *liftStop = nil;
    for (NSMenuItem *item in _places) {
        [self jump:item];
        [self refresh:0];
        require(_place.title.length && _place.toolTip.length && item.title.length,"empty destination");
        const Pose& here=_world->pose();
        NSInteger level=[_mini levelAtX:here.x y:here.y z:here.z];
        require(level>=0 && level<=6 && (level!=0 || _world->inTower()),"mini-map floor");
        require(ceil([_place.title sizeWithAttributes:@{NSFontAttributeName:_place.font}].width)<=_place.titleAllowance,
                "map label clipped");
        if (_world->liftFloor()==3) liftStop=item;
    }
    if (_world->scene()[@"lift"]) {
        require(liftStop!=nil,"3F lift shortcut");
        [self jump:liftStop];
        for (int floor : {4,1,2,3}) {
            [self refresh:0];
            require([_action.title containsString:@"选择楼层"] &&
                    NSWidth(_action.frame)>=_action.intrinsicContentSize.width,"floor prompt");
            NSMenu *picker = [self liftMenu];
            require(picker.numberOfItems==5 && picker.itemArray.firstObject.sectionHeader,
                    "floor picker structure");
            for (int i=1;i<=4;i++) {
                NSMenuItem *item = [picker itemWithTag:i];
                BOOL current = _world->liftFloor()==i;
                require(item && item.image && item.enabled!=current &&
                        item.state==(current?NSControlStateValueOn:NSControlStateValueOff),"floor item");
                if (current) {
                    [self selectFloor:item];
                    require(_world->liftFloor()==i,"same-floor handling");
                }
            }
            [picker performActionForItemAtIndex:[picker indexOfItemWithTag:floor]];
            require(![self liftMenu] && _world->action().length,"floor selection");
            [self refresh:0];
            require([_action.title containsString:[NSString stringWithFormat:@"%dF",floor]],"ride prompt");
            [self interact:nil];
            require(_world->liftFloor()==floor,"skip elevator ride");
        }
        for (auto key : std::array<unsigned short,3>{kVK_ANSI_R,kVK_Escape,kVK_ANSI_G}) {
            [self selectFloor:[[self liftMenu] itemWithTag:1]];
            require(_world->inLift(),"interruption setup");
            auto event = [NSEvent keyEventWithType:NSEventTypeKeyDown location:NSZeroPoint modifierFlags:0
                                         timestamp:0 windowNumber:_window.windowNumber context:nil
                                        characters:@"" charactersIgnoringModifiers:@"" isARepeat:NO keyCode:key];
            require([self consume:event] && !_world->inLift(),"interrupt elevator");
            if (key==kVK_ANSI_G) {
                require(_world->touring(),"guide from elevator");
                [self jump:liftStop];
            }
            require(_world->liftFloor()==3,"reset mid-ride");
        }
        [self selectFloor:[[self liftMenu] itemWithTag:4]];
    }
    [self jump:_places.firstObject];
    require(![self liftMenu],"floor picker outside lobby");
    [self reset:nil];
    [self guide:nil];
    require(_world->touring(),"tour did not start");
    [self guide:nil];
    require(!_world->touring(),"tour did not stop");
    _tipEnd=0;
    for (auto key : movement) {
        for (auto type : {NSEventTypeKeyDown,NSEventTypeKeyUp}) {
            auto event = [NSEvent keyEventWithType:type location:NSZeroPoint modifierFlags:0
                                       timestamp:0 windowNumber:_window.windowNumber context:nil
                                      characters:@"a" charactersIgnoringModifiers:@"a" isARepeat:NO keyCode:key];
            require([self consume:event] && _keys[key] == (type == NSEventTypeKeyDown),"held movement key");
        }
    }
    [self stats:nil];
    [self settings:nil];
    for (int i : {0,2,1}) {
        _quality.selectedSegment = i;
        [self quality:nil];
    }
    for (float offset : {-1.25f,1.25f,.015f,.6f}) {
        _brightness.floatValue=offset;
        [self brightness:_brightness];
        require(std::abs(_world->exposure()-(std::abs(offset)<.035f?0.f:offset))<.001f,"exposure offset");
    }
    [self brightness:nil];
    require(_world->exposure()==0 && [_stops.stringValue isEqual:@"自动"],"exposure reset");
    for (NSSize size : {NSMakeSize(680,480),NSMakeSize(1200,760),NSMakeSize(1512,982)}) {
        [_window setContentSize:size];
        auto bounds=_window.contentView.bounds;
        for (CGFloat reserved : {0.,22.,32.,33.,44.}) {
            NSRect simulated=bounds;
            simulated.size.height-=reserved;
            for (auto current : {bounds,simulated}) {
                auto safe=hudArea(bounds,current,bounds,bounds,reserved,true);
                require(NSEqualRects(safe,simulated),"menu bar excluded exactly once");
                [self layoutHUDInRect:safe];
                require(NSMaxY(_tools.frame)<NSMaxY(safe) && NSMaxY(_telemetry.frame)<NSMaxY(safe),
                        "top controls overlap the menu bar");
                for (NSView *v in @[_settings,_help,_hub,_tools,_dial,_badge,_telemetry,_tip,_action,_lens,_mapPanel,_flights])
                    require(NSContainsRect(safe,v.frame),"HUD escapes safe area");
                require(!NSIntersectsRect(_settings.frame,_dial.frame) &&
                    !NSIntersectsRect(_settings.frame,_tools.frame) && !NSIntersectsRect(_lens.frame,_dial.frame),"HUD panels overlap");
            }
            NSRect below=NSOffsetRect(bounds,0,-reserved);
            require(NSEqualRects(hudArea(bounds,bounds,below,bounds,reserved,false),bounds),
                    "window below the menu bar should have no extra inset");
        }
        [self layoutHUD];
        [_window.contentView layoutSubtreeIfNeeded];
        for (NSView *v in @[_settings,_help,_hub,_tools,_dial,_badge,_telemetry,_tip,_action,_lens,_mapPanel,_flights]) {
            require(NSContainsRect(_window.contentView.bounds,v.frame),"HUD clipping");
        }
        require(!NSIntersectsRect(_help.frame,_dial.frame),"help and dock overlap");
        require(!NSIntersectsRect(_settings.frame,_dial.frame),"settings and dock overlap");
        require(!NSIntersectsRect(_telemetry.frame,_tools.frame) &&
                !NSIntersectsRect(_telemetry.frame,_help.frame),"telemetry overlap");
        NSView *root = _window.contentView;
        NSPoint center = NSMakePoint(size.width * .33, size.height * .50);
        require([root hitTest:center] == _scene,"3D viewport hit target");
        NSPoint pin = [_place convertPoint:NSMakePoint(35,20) toView:root];
        require([root hitTest:pin] == _place,"location button hit target");
        NSPoint mapInset=NSMakePoint(NSMidX(_dial.frame),NSMidY(_dial.frame));
        require(!NSIsEmptyRect(_mini.frame) && [[root hitTest:mapInset] isDescendantOf:_mini],
                "mini-map not interactive");
        for(NSGlassEffectView *surface in @[_tools,_badge,_lens,_settings,_mapPanel,_help,_hub,_dial,_tip,_telemetry]){
            require([surface.appearance.name isEqual:NSAppearanceNameAqua],"HUD glass must stay light");
            for(NSView *v in surface.contentView.subviews)if([v isKindOfClass:KIXGlassButton.class]){
                KIXGlassButton *b=(KIXGlassButton *)v;
                NSRect r=b.highlightBounds;
                auto cap=glass::capsule(r);
                require(NSContainsRect(surface.contentView.bounds,b.frame) && !b.isBordered &&
                    NSHeight(r)>=26 && NSWidth(r)>=NSHeight(r) && NSEqualRects(b.focusRingMaskBounds,r) &&
                    [cap containsPoint:NSMakePoint(NSMidX(r),NSMidY(r))] &&
                    ![cap containsPoint:NSMakePoint(NSMinX(r)+1,NSMinY(r)+1)],"button geometry or focus mask");
                for(NSView *other in surface.contentView.subviews)
                    if(other!=b && [other isKindOfClass:KIXGlassButton.class])
                        require(!NSIntersectsRect(other.frame,b.frame),"overlapping control hit regions");
            }
        }
    }
    if([NSProcessInfo.processInfo.arguments containsObject:@"--screen-layout"]){
        NSScreen *s=NSScreen.mainScreen;
        [_window setFrame:s.frame display:NO];
        [self layoutHUD];
        const double edge=NSMaxY(_window.contentView.bounds)-NSMaxY(_tools.frame);
        const double strip=std::max(s.safeAreaInsets.top,NSMaxY(s.frame)-NSMaxY(s.visibleFrame));
        fprintf(stderr,"HUD display %.0fx%.0f pt, menu %.0f pt, toolbar top %.0f pt, clearance %.0f pt\n",
                NSWidth(s.frame),NSHeight(s.frame),strip,edge,edge-strip);
        require(edge>=strip+6,"actual display menu overlap");
    } else {
        BOOL compact=[NSProcessInfo.processInfo.arguments containsObject:@"--compact"];
        [_window setContentSize:compact?NSMakeSize(680,480):NSMakeSize(1200,760)];
        [self layoutHUD];
    }
    [self map:nil];
    require(_mapOpen && NSContainsRect(_mapPanel.contentView.bounds,_map.frame),"floor map failed");
    [self jump:_places.firstObject];
    require(!_mapOpen,"map did not close on navigation");
    [self flights:nil];
    require(_flightsOpen && _places.firstObject.keyEquivalent.length==0,"flight search steals number keys");
    require(NSContainsRect(_window.contentView.bounds,_flights.frame),"flight search layout");
    if([_world->scene()[@"gateViews"] count]){
        require([_flights activateSelection] && !_flightsOpen,"boarding gate navigation");
        require([_world->location() containsString:@"登机口"],"gate location");
    }
    [self closePanels];
    require(_places.firstObject.keyEquivalent.length==1 && _mapShortcut.keyEquivalent.length==1,"navigation keys not restored");
    require(_stands.numberOfItems==17 && [_stands itemWithTag:20],"occupied stand menu");
    for(NSMenuItem *item in _stands.itemArray){
        require(![item.title containsString:@"(null)"],"missing aircraft metadata");
        [self windowSeat:item];
        require(_world->canZoom() && !_world->inTower() && _world->following()<0 &&
                _world->zoom()>=2 && _world->zoom()<=3.2,"window seat");
        [self zoomBy:100];
        require(_world->zoom()==8,"window zoom limit");
        [self actualSize:nil];
        require(std::abs(_world->zoom()-1.)<1.e-6,"window zoom reset");
    }
    require(!_world->window(39) && !_world->watch(-1) && !_world->watch(6),"invalid flight or window accepted");
    auto keyDown=[&](unsigned short virtualKey){
        return [NSEvent keyEventWithType:NSEventTypeKeyDown location:NSZeroPoint modifierFlags:0
            timestamp:0 windowNumber:_window.windowNumber context:nil
            characters:@"" charactersIgnoringModifiers:@"" isARepeat:NO keyCode:virtualKey];
    };
    require([_window makeFirstResponder:_place],"place focus");
    require(!_mapShortcut.keyEquivalent.length && [self consume:keyDown(kVK_Tab)] && !_mapOpen,"Tab stole control focus");
    [_window makeFirstResponder:nil];
    require(_mapShortcut.keyEquivalent.length==1,"Tab map shortcut not restored");
    for(int i=0;i<6;i++){
        require([self consume:keyDown(i<3?kVK_ANSI_T:kVK_ANSI_L)],"takeoff / landing shortcut");
        require(_world->inTower() && _world->following()==i && _world->zoom()>10,"tower camera target");
        [self zoomBy:100];
        require(_world->zoom()==48,"tower zoom limit");
        [self refresh:CACurrentMediaTime()];
        for(KIXGlassButton *b in @[_observation,_power])
            require(b.title.length && ceil([b.title sizeWithAttributes:@{NSFontAttributeName:b.font}].width)<=b.titleAllowance,
                    "lens label overflow");
        [self zoomOut:nil];
        require(std::abs(_world->zoom()-38.4)<1.e-5,"tower zoom out");
        [self zoomIn:nil];
        [self actualSize:nil];
        require(_world->zoom()==1 && _world->following()==i,"zoom stopped following");
    }
    require([self consume:keyDown(kVK_ANSI_J)] && !_world->inTower() && _world->canZoom() &&
             _world->following()==-1,"nearest stand from tower");
    [self flights:nil];
    for(unsigned short k:{kVK_ANSI_J,kVK_ANSI_T,kVK_ANSI_L,kVK_ANSI_Minus,kVK_ANSI_Equal})
        require(![self consume:keyDown(k)] && _flightsOpen,"observations interrupt flight search");
    [self closePanels];
    [self jump:_places.firstObject];
    require(!_world->canZoom() && _world->zoom()==1 && _world->following()<0,"station retained binoculars");
    NSSegmentedControl *choice=nil;
    NSSearchField *query=nil;
    NSView *face=nil;
    for(NSView *pane in _flights.subviews)if([pane isKindOfClass:NSGlassEffectView.class])
        for(NSView *v in ((NSGlassEffectView *)pane).contentView.subviews)
            if([v.accessibilityIdentifier isEqual:@"KIXFlightFace"])face=v;
    for(NSView *v in face.subviews){
            if([v isKindOfClass:NSSegmentedControl.class] && [v.accessibilityLabel isEqual:@"查找范围"])
                choice=(NSSegmentedControl *)v;
            if([v isKindOfClass:NSSearchField.class])query=(NSSearchField *)v;
    }
    auto selectArea=[&](NSInteger segment,NSString *term){
        [self flights:nil];
        query.stringValue=term;
        choice.selectedSegment=segment;
        [choice sendAction:choice.action to:choice.target];
        [_flights layoutSubtreeIfNeeded];
    };
    if([_world->scene()[@"counterViews"] count]){
        require(query && choice && choice.segmentCount==4,"missing check-in controls");
        selectArea(3,@"E18");
        require([_flights activateSelection] && !_flightsOpen && std::abs(_world->pose().x-26.145)<.001 &&
            std::abs(_world->pose().y-24.193)<.001 && _world->pose().z==0,"4F counter jump");
        require(_places.firstObject.keyEquivalent.length==1,"numbers after check-in search");
        [self jump:_places.firstObject];
        selectArea(0,@"");
        [self closePanels];
    }
    _stats.state=NSControlStateValueOff;
    [self updateControls];
    NSArray *args=NSProcessInfo.processInfo.arguments;
    NSUInteger selected=[args indexOfObject:@"--spot"];
    if(selected!=NSNotFound && selected+1<args.count){
        NSArray *spots=_world->scene()[@"spots"];
        NSUInteger i=[spots indexOfObjectPassingTest:^BOOL(NSArray *spot,NSUInteger,BOOL *) {
            return [spot[0] isEqual:args[selected+1]];
        }];
        require(i<_places.count,"unknown preview spot");
        [self jump:_places[i]];
    }
#if !KIX_FIRST_PERSON_ONLY
    if([args containsObject:@"--third"])[self camera:nil];
#endif
    if([args containsObject:@"--counters"])selectArea(3,@"E");
    else if([args containsObject:@"--ana"])selectArea(3,@"ANA");
    else if([args containsObject:@"--ca"])selectArea(3,@"国航");
    else if([args containsObject:@"--shared"])selectArea(3,@"D16");
    else if([args containsObject:@"--gates"])selectArea(2,@"");
    else if([args containsObject:@"--flights"])[self flights:nil];
    else if([args containsObject:@"--arriving"])selectArea(1,@"");
    else if([args containsObject:@"--map"])[self map:nil];
    else if([args containsObject:@"--lens"])[self takeoff:nil];
    else if([args containsObject:@"--hub"])[self menu:nil];
    else if([args containsObject:@"--help"])[self help:nil];
    else if([args containsObject:@"--hud"]){[self closePanels];_tipEnd=0;}
    else [self settings:nil];
    [self refresh:CACurrentMediaTime()];
#ifdef KIX_WINDOW_PIXELS
    if([args containsObject:@"--own-window"]){
        if([args containsObject:@"--screen-layout"])exit(2);
        NSView *root=_window.contentView;
        [_window center];
        [_window orderBack:nil];
        [_window.contentView layoutSubtreeIfNeeded];
        NSImageView *image=[[NSImageView alloc]initWithFrame:root.bounds];
        image.image=_world->preview(_scene,[root convertRectToBacking:root.bounds].size);
        if(!image.image){fprintf(stderr,"KIX offscreen frame unavailable\n");exit(3);}
        [root addSubview:image positioned:NSWindowAbove relativeTo:_scene];
    }
#endif
    [self performSelector:@selector(saveUITest) withObject:nil afterDelay:.42];
}

- (void)saveUITest {
    if (_uiTest.length) {
        NSView *root = _window.contentView;
        NSArray *args=NSProcessInfo.processInfo.arguments;
        BOOL pressed=[args containsObject:@"--pressed"];
        if(pressed || [args containsObject:@"--hover"]){
            for(KIXGlassButton *b in @[_place,_tour,_observation]){
                if(pressed)[b highlight:YES];
                else [b mouseEntered:[NSEvent enterExitEventWithType:NSEventTypeMouseEntered
                    location:NSZeroPoint modifierFlags:0 timestamp:0 windowNumber:_window.windowNumber
                    context:nil eventNumber:1 trackingNumber:1 userData:nil]];
            }
        }
#ifdef KIX_WINDOW_PIXELS
        if([args containsObject:@"--own-window"]){saveOwnWindow(_window,_uiTest);return;}
#endif
        // AppKit's offscreen bitmap cache includes hidden glass layers on
        // some systems. Only snapshot the active controls for layout QA.
        for (NSView *view in root.subviews.copy)
            if (view.hidden || view.alphaValue<=0 || view == _scene) [view removeFromSuperview];
        NSBitmapImageRep *rep = [root bitmapImageRepForCachingDisplayInRect:root.bounds];
        [root cacheDisplayInRect:root.bounds toBitmapImageRep:rep];
        NSData *png = [rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
        if (![png writeToFile:_uiTest atomically:YES]) {
            fprintf(stderr,"Could not write UI snapshot\n"); exit(3);
        }
    }
    fprintf(stderr,"UI test passed, %ld destinations, 17 stands, 6 tower cameras, layouts 680x480, 1200x760 and 1512x982, 30 inset cases\n",
            (long)_places.count);
    [NSApp terminate:nil];
}
@end

int main(int argc, const char **argv) {
    kixProcessStart=CACurrentMediaTime();
    @autoreleasepool {
        if (argc>1 && (!strcmp(argv[1],"--benchmark") || !strcmp(argv[1],"--capture") ||
                       !strcmp(argv[1],"--test"))) {
            @try {
                return runHeadless(argc,argv);
            } @catch (NSException *error) {
                fprintf(stderr,"KIX: %s\n",error.description.UTF8String);
                return 1;
            }
        }
        BOOL testing = argc>1 && (!strcmp(argv[1],"--ui-test") || !strcmp(argv[1],"--playtest"));
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:testing ? NSApplicationActivationPolicyAccessory :
                                             NSApplicationActivationPolicyRegular];
        __attribute__((objc_precise_lifetime)) KIXController *controller = [KIXController new];
        NSApp.delegate = controller;
        [NSApp run];
    }
    return 0;
}
