#import "Glass.hpp"
#include <algorithm>
#include <cmath>

namespace {
void glyph(NSImage *symbol, NSPoint center, NSColor *color, CGFloat edge) {
    if (!symbol) return;
    auto config=[NSImageSymbolConfiguration configurationWithPaletteColors:@[color]];
    NSImage *image=[symbol imageWithSymbolConfiguration:config];
    CGFloat scale=edge/std::max({1., image.size.width, image.size.height});
    CGFloat w=scale*image.size.width,h=scale*image.size.height;
    [image drawInRect:NSMakeRect(center.x-w*.5,center.y-h*.5,w,h) fromRect:NSZeroRect
            operation:NSCompositingOperationSourceOver fraction:1 respectFlipped:YES hints:nil];
}
}

// Let AppKit refract the live scene. Keep a light neutral wash inside the
// glass and a narrow, directional reflection along its rim. Neither depends
// on the game frame rate.
@interface KIXGlassBacking : NSView
@property(nonatomic,weak) NSGlassEffectView *host;
@property(nonatomic) CGFloat strength;
@property(nonatomic) BOOL dial;
@end
@implementation KIXGlassBacking {
    BOOL _over;
}
- (void)mouseEntered:(NSEvent *)e { _over=YES; self.needsDisplay=YES; }
- (void)mouseExited:(NSEvent *)e { _over=NO; self.needsDisplay=YES; }
- (void)viewDidHide { [super viewDidHide]; _over=NO; self.needsDisplay=YES; }
- (void)drawRect:(NSRect)dirty {
    NSRect bounds=self.bounds;
    const CGFloat r=std::min({NSWidth(bounds)*.5,NSHeight(bounds)*.5,self.host.cornerRadius});
    const BOOL solid=NSWorkspace.sharedWorkspace.accessibilityDisplayShouldReduceTransparency;
    const BOOL bold=NSWorkspace.sharedWorkspace.accessibilityDisplayShouldIncreaseContrast;
    const CGFloat a=solid?1:bold?.86:(_dial?.32:std::clamp(.38+.36*_strength,.45,.75));
    auto glass=[NSBezierPath bezierPathWithRoundedRect:bounds xRadius:r yRadius:r];
    NSColor *frost=[NSColor colorWithSRGBRed:.94 green:.976 blue:1 alpha:a];
    NSColor *light=[NSColor.whiteColor colorWithAlphaComponent:std::min(1.,a+.17)];
    auto tint=[[NSGradient alloc] initWithColorsAndLocations:
        light,0.,frost,.21,[NSColor.whiteColor colorWithAlphaComponent:a],.68,light,1.,nil];
    [tint drawInBezierPath:glass angle:96];
    auto edge=[NSBezierPath bezierPathWithRoundedRect:NSInsetRect(bounds,.52,.52)
                                             xRadius:r-.52 yRadius:r-.52];
    edge.lineWidth=1;
    [(bold?glass::ice(.84):[NSColor.whiteColor colorWithAlphaComponent:_over?.92:.48]) setStroke];
    [edge stroke];
    // A directional glint follows the upper lip even in inactive windows.
    [NSGraphicsContext saveGraphicsState];
    auto context=NSGraphicsContext.currentContext.CGContext;
    CGContextAddPath(context,edge.CGPath);
    CGContextSetLineWidth(context,1.1);
    CGContextReplacePathWithStrokedPath(context);
    CGContextClip(context);
    NSColor *shine=NSColor.whiteColor;
    auto sheen=[[NSGradient alloc] initWithColorsAndLocations:
        shine,0.,NSColor.clearColor,.24,NSColor.clearColor,.50,shine,.85,shine,1.,nil];
    [sheen drawInRect:bounds angle:119];
    [NSGraphicsContext restoreGraphicsState];
    if(_dial){
        auto rim=[NSBezierPath bezierPathWithOvalInRect:NSInsetRect(bounds,7.45,7.45)];
        [[NSColor.whiteColor colorWithAlphaComponent:_over?.94:.65] setStroke];
        rim.lineWidth=_over?2:1;
        [rim stroke];
    }
}
@end

NSGlassEffectView *glass::ink(NSView *parent,CGFloat w,CGFloat h,CGFloat radius,
                              CGFloat strength,BOOL interactive) {
    auto panel=surface(parent,w,h,radius,interactive);
    panel.style=NSGlassEffectViewStyleClear;
    auto back=[[KIXGlassBacking alloc] initWithFrame:panel.bounds];
    back.host=panel;
    back.strength=strength;
    back.dial=w==h && radius>60;
    if(back.dial) [back addTrackingArea:[[NSTrackingArea alloc] initWithRect:NSZeroRect
        options:NSTrackingMouseEnteredAndExited|NSTrackingActiveInKeyWindow|NSTrackingInVisibleRect
        owner:back userInfo:nil]];
    panel.contentView=back;
    return panel;
}

@implementation KIXGlassButton
- (instancetype)initWithFrame:(NSRect)frame {
    if (!(self=[super initWithFrame:frame])) return nil;
    self.bordered=NO;
    self.showsBorderOnlyWhileMouseInside=NO;
    self.focusRingType=NSFocusRingTypeExterior;
    [self setButtonType:NSButtonTypeMomentaryChange];
    [self addTrackingArea:[[NSTrackingArea alloc] initWithRect:NSZeroRect
        options:NSTrackingMouseEnteredAndExited|NSTrackingActiveInKeyWindow|NSTrackingInVisibleRect
        owner:self userInfo:nil]];
    return self;
}
- (void)setAccessibilityLabel:(NSString *)label {
    [super setAccessibilityLabel:label];
    // AppKit may expose the NSButtonCell as the VoiceOver node.
    [self.cell setAccessibilityLabel:label];
}
- (void)viewDidMoveToWindow {
    [super viewDidMoveToWindow];
    _hovered=NO;
}
- (void)viewDidHide { [super viewDidHide]; _hovered=NO; self.needsDisplay=YES; }
- (void)mouseEntered:(NSEvent *)event { _hovered=YES; self.needsDisplay=YES; }
- (void)mouseExited:(NSEvent *)event { _hovered=NO; self.needsDisplay=YES; }
- (NSRect)highlightBounds {
    NSRect r=NSInsetRect(self.bounds,2,2);
    if (NSWidth(r)<NSHeight(r)) r=NSInsetRect(r,0,(NSHeight(r)-NSWidth(r))*.5);
    return r;
}
- (NSRect)focusRingMaskBounds { return self.highlightBounds; }
- (void)drawFocusRingMask { [glass::capsule(self.highlightBounds) fill]; }
- (CGFloat)titleAllowance {
    CGFloat gap=self.image ? 24 : 0;
    return MAX(0.,NSWidth(self.highlightBounds)-gap-(_trailingSymbol?25:0)-(self.image?24:12));
}
- (void)drawRect:(NSRect)dirty {
    NSRect rect=self.highlightBounds;
    const BOOL down=self.highlighted, hot=(_hovered||down) && self.enabled;
    const BOOL contrast=NSWorkspace.sharedWorkspace.accessibilityDisplayShouldIncreaseContrast;
    NSColor *primary=self.enabled ? NSColor.labelColor : NSColor.disabledControlTextColor;
    NSColor *secondary=self.enabled ? [primary colorWithAlphaComponent:contrast?.92:.78] : primary;
    if (_prominent) {
        NSColor *accent=[NSColor.systemBlueColor blendedColorWithFraction:
                          down?.37:contrast?.32:hot?.23:.27 ofColor:NSColor.blackColor];
        [accent setFill];
        [glass::capsule(rect) fill];
        primary=NSColor.whiteColor;
    } else if (hot) {
        // One restrained, appearance-aware response over the existing live glass.
        NSBezierPath *outline=glass::capsule(rect);
        [[NSColor.controlAccentColor colorWithAlphaComponent:down?.18:.092] setFill];
        [outline fill];
        glass::focusContrast(outline,YES);
    }
    CGFloat mid=NSMidY(rect);
    if (self.title.length==0) {
        glyph(self.image,{NSMidX(rect),mid},hot?primary:secondary,NSHeight(rect)<28?15:19);
        return;
    }
    NSFont *font=self.font ?: [NSFont systemFontOfSize:13 weight:NSFontWeightMedium];
    NSMutableParagraphStyle *style=[NSMutableParagraphStyle new];
    style.lineBreakMode=NSLineBreakByTruncatingTail;
    NSDictionary *attrs=@{NSFontAttributeName:font,NSForegroundColorAttributeName:primary,
                           NSParagraphStyleAttributeName:style};
    NSSize size=[self.title sizeWithAttributes:attrs];
    CGFloat width=MIN(ceil(size.width),self.titleAllowance);
    CGFloat leading=self.image?24:0, trailing=_trailingSymbol?25:0;
    CGFloat x=round(NSMidX(rect)-(width+leading+trailing)*.5);
    if (self.image)
        glyph(self.image,{x+9,mid},self.enabled && !_prominent ? glass::ice() : primary,20);
    [self.title drawInRect:NSMakeRect(x+leading,round(mid-size.height*.5),width,ceil(size.height))
               withAttributes:attrs];
    if (_trailingSymbol) glyph(_trailingSymbol,{NSMaxX(rect)-17,mid},hot?primary:secondary,13);
}
@end

@implementation KIXMenuCommand
- (void)drawFocusRingMask {
    [[NSBezierPath bezierPathWithRoundedRect:self.highlightBounds xRadius:18 yRadius:18] fill];
}
- (void)drawRect:(NSRect)dirty {
    const BOOL down=self.highlighted, hot=down||self.hovered;
    NSRect r=self.highlightBounds;
    if(down)r=NSInsetRect(r,1.3,1.3);
    auto path=[NSBezierPath bezierPathWithRoundedRect:r xRadius:18 yRadius:18];
    [(hot?glass::ice(down?.18:.085):[NSColor.whiteColor colorWithAlphaComponent:.26]) setFill];
    [path fill];
    if(hot){[glass::ice(.42) setStroke];path.lineWidth=1;[path stroke];}
    const CGFloat x=NSMidX(r);
    glyph(self.image,{x,NSMinY(r)+25},glass::ice(),down?21:hot?25:23);
    auto line=[&](NSString* title,CGFloat y,CGFloat size,NSFontWeight w,NSColor *color){
        NSDictionary *a=@{NSFontAttributeName:[NSFont systemFontOfSize:size weight:w],
                          NSForegroundColorAttributeName:color};
        auto sz=[title sizeWithAttributes:a];
        [title drawAtPoint:{round(x-sz.width*.5),round(y-sz.height*.5)} withAttributes:a];
    };
    line(self.title,NSMaxY(r)-32,13,NSFontWeightSemibold,NSColor.labelColor);
    line(_shortcut,NSMaxY(r)-14,10.5,NSFontWeightMedium,[NSColor.labelColor colorWithAlphaComponent:.68]);
}
@end
