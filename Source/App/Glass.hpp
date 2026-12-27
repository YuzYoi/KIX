#pragma once
#include <algorithm>
#import <AppKit/AppKit.h>
#import <QuartzCore/QuartzCore.h>

// The button stays native for keyboard, tracking, target/action and VoiceOver.
// A continuous capsule occupies the full content height even for short labels.
@interface KIXGlassButton : NSButton
@property(nonatomic,strong) NSImage *trailingSymbol;
@property(nonatomic,readonly) BOOL hovered;
@property(nonatomic) BOOL prominent;
- (NSRect)highlightBounds;
- (CGFloat)titleAllowance;
@end

// Use AppKit's live, contrast-adaptive material over the Metal layer. The
// controls live in contentView so they retain normal VoiceOver + key behaviour.
namespace glass {
inline NSGlassEffectView *surface(NSView *parent, CGFloat width, CGFloat height,
                                  CGFloat radius, BOOL interactive = YES) {
    NSGlassEffectView *layer = [[NSGlassEffectView alloc] initWithFrame:NSMakeRect(0,0,width,height)];
    layer.cornerRadius = radius;
    layer.appearance=[NSAppearance appearanceNamed:NSAppearanceNameAqua];
    layer.style = NSGlassEffectViewStyleRegular;
    if (@available(macOS 27.0,*)) layer.effectIsInteractive = interactive;
    layer.contentView = [[NSView alloc] initWithFrame:layer.bounds];
    [parent addSubview:layer];
    return layer;
}
inline NSTextField *text(NSView *parent, NSRect frame, NSString *value, CGFloat size,
                         NSFontWeight weight = NSFontWeightRegular, BOOL secondary = NO) {
    NSTextField *label = [NSTextField labelWithString:value];
    label.frame = frame;
    label.font = [NSFont systemFontOfSize:size weight:weight];
    label.textColor = secondary ? NSColor.secondaryLabelColor : NSColor.labelColor;
    label.lineBreakMode = NSLineBreakByTruncatingTail;
    label.maximumNumberOfLines = 1;
    [parent addSubview:label];
    return label;
}
inline NSImage *symbol(NSString *name, CGFloat size = 15) {
    auto config = [NSImageSymbolConfiguration configurationWithPointSize:size weight:NSFontWeightMedium];
    return [[NSImage imageWithSystemSymbolName:name accessibilityDescription:nil]
             imageWithSymbolConfiguration:config];
}
inline NSBezierPath *capsule(NSRect r) {
    const CGFloat radius=MIN(NSWidth(r),NSHeight(r))*.5;
    return [NSBezierPath bezierPathWithRoundedRect:r xRadius:radius yRadius:radius];
}
inline void focusContrast(NSBezierPath *path,BOOL active) {
    if(!active || !NSWorkspace.sharedWorkspace.accessibilityDisplayShouldIncreaseContrast)return;
    [NSColor.controlAccentColor setStroke];
    path.lineWidth=1;
    [path stroke];
}
inline KIXGlassButton *button(NSView *parent, NSRect frame, NSString *hint,
                        NSString *glyph, id owner, SEL action) {
    KIXGlassButton *b = [[KIXGlassButton alloc] initWithFrame:frame];
    b.title = @"";
    b.image = symbol(glyph);
    b.imagePosition = NSImageOnly;
    b.target = owner;
    b.action = action;
    b.toolTip = hint;
    b.accessibilityLabel = hint;
    [parent addSubview:b];
    return b;
}
inline NSButton *pill(NSView *parent, NSRect frame, NSString *name, NSString *glyph,
                      id owner, SEL action) {
    NSButton *b = [NSButton buttonWithTitle:name image:symbol(glyph,14) target:owner action:action];
    b.bezelStyle = NSBezelStyleGlass;
    b.borderShape = NSControlBorderShapeCapsule;
    b.controlSize = NSControlSizeLarge;
    b.imageHugsTitle = YES;
    b.frame = frame;
    [parent addSubview:b];
    return b;
}
inline void separator(NSView *parent, NSRect frame) {
    NSBox *line = [[NSBox alloc] initWithFrame:frame];
    line.boxType = NSBoxSeparator;
    [parent addSubview:line];
}
inline void show(NSView *view, BOOL visible, BOOL animate = YES) {
    const CGFloat alpha = visible ? 1 : 0;
    if (view.alphaValue == alpha && view.hidden == !visible) return;
    if (!animate || NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion) {
        view.alphaValue = alpha;
        view.hidden = !visible;
        return;
    }
    if (visible) view.hidden = NO;
    [NSAnimationContext runAnimationGroup:^(NSAnimationContext *context) {
        context.duration = 0.18;
        context.timingFunction = [CAMediaTimingFunction functionWithName:kCAMediaTimingFunctionEaseOut];
        view.animator.alphaValue = alpha;
    } completionHandler:^{
        if (!visible && view.alphaValue == 0) view.hidden = YES;
    }];
}
}

// Labelled commands for the expanded game menu. The underlying controls
// remain NSButtons, including their accessibility and keyboard activation.
@interface KIXMenuCommand : KIXGlassButton
@property(nonatomic,copy) NSString *shortcut;
@end

namespace glass {
inline NSColor *ice(CGFloat alpha=1) {
    return [NSColor colorWithSRGBRed:0 green:.40 blue:.66 alpha:alpha];
}
NSGlassEffectView *ink(NSView *parent,CGFloat w,CGFloat h,CGFloat radius,
                       CGFloat strength=.42,BOOL interactive=YES);
// Animate an inset or a menu from its actual on-screen control. Only the
// presentation layer moves; hit targets and the scene never change scale.
inline void expand(NSView *panel,NSView *origin,BOOL open) {
    if (NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceMotion ||
        !panel.layer || NSIsEmptyRect(origin.frame)) {
        show(panel,open,NO);
        return;
    }
    NSPoint p=NSMakePoint(NSMidX(origin.frame),NSMidY(origin.frame));
    CGFloat dx=p.x-NSMidX(panel.frame),dy=p.y-NSMidY(panel.frame);
    CGFloat scale=std::clamp<CGFloat>(NSWidth(origin.frame)/NSWidth(panel.frame),.12,.50);
    auto small=CATransform3DScale(CATransform3DMakeTranslation(dx,dy,0),scale,scale,1);
    auto current=panel.layer.presentationLayer;
    auto start=panel.hidden?small:(current?current.transform:CATransform3DIdentity);
    auto transform=[CABasicAnimation animationWithKeyPath:@"transform"];
    transform.fromValue=[NSValue valueWithCATransform3D:start];
    transform.toValue=[NSValue valueWithCATransform3D:open?CATransform3DIdentity:small];
    transform.duration=open?.28:.18;
    transform.timingFunction=open ? [CAMediaTimingFunction functionWithControlPoints:.18 :.87 :.27 :1] :
        [CAMediaTimingFunction functionWithControlPoints:.46 :.02 :.82 :.42];
    show(panel,open);
    [panel.layer addAnimation:transform forKey:@"expand"];
}
}
