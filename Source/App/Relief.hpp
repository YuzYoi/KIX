#pragma once
#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>

// One per map view. Main thread only. The directory points to MapTiles itself,
// or nil for the bundled MapTiles. Capture the view weakly in invalidate and
// discard any cached background before repainting. All disk I/O and decoding
// run off the UI thread, including the initial manifest load.
@interface KIXRelief : NSObject
- (instancetype _Nonnull)initWithDirectory:(NSURL * _Nullable)directory
                       invalidate:(void (^ _Nullable)(void))invalidate;
// Available with the first manifest callback. Older tile sets default to NO.
@property(nonatomic,readonly) BOOL lightPalette;
// The caller clips/rotates a flipped AppKit context. The world rectangle's
// minimum X, maximum Y maps to rect's top left. Units are metres, points, and
// backing pixels per point respectively. 0 island, 1-4 T1, 5/6 T2 1F/2F.
// NO leaves the context untouched. Use the existing vector fallback then.
- (BOOL)drawInContext:(CGContextRef _Nonnull)context
                level:(NSInteger)level
                world:(CGRect)world
                 rect:(CGRect)rect
              backing:(CGFloat)backing;
@end
