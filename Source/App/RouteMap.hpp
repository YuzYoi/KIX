#pragma once
#import <AppKit/AppKit.h>

// Optional train state before each update: -1 off, 0 main, 1 midway,
// 2 terminal. Offset is the signed X distance from the train reference.
// Both plans take metres at foot level (+Y towards the apron) and radians
// clockwise from +Y. Only the full-size plan can jump. It always uses the
// original scene.spots index. The host owns the panel, transition and close
// control. The top-right 64-by-64 points remain available to that control.
@interface KIXRouteMap : NSView
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene jump:(void (^)(NSInteger index))handler;
- (void)setAvatarEnabled:(BOOL)enabled; // Default NO. Uses the supplied NASA sprite when available.
- (void)setTileDirectory:(NSURL *)directory; // Optional directory containing index.json.
- (void)setTrainDestination:(NSInteger)destination offset:(double)offset;
- (void)updateX:(double)x y:(double)y z:(double)z yaw:(double)yaw;
- (void)followPlayer;
// If the host intercepts key events before AppKit, route map keys here
// while visible. Returns NO for unrelated keyboard and menu shortcuts.
- (BOOL)handleMapKey:(NSEvent *)event;
@end

// Circular inset. The host owns placement, glass surround and location label.
// Every press inside the circle opens the full map. The jump argument is
// retained solely for source compatibility and is never called by this view.
// The preferred diameter is 208 pt. Pass a 168–230 pt square if overriding it.
// NSZeroSize means the available HUD rectangle cannot hold the minimum circle.
@interface KIXMiniMap : NSView
+ (NSSize)preferredSizeForAvailableSize:(NSSize)size;
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene jump:(void (^)(NSInteger index))handler;
- (void)setAvatarEnabled:(BOOL)enabled; // Default NO. Uses the supplied NASA sprite when available.
- (void)setTileDirectory:(NSURL *)directory;
- (void)setTrainDestination:(NSInteger)destination offset:(double)offset;
- (void)updateX:(double)x y:(double)y z:(double)z yaw:(double)yaw;
// Pure lookup even when hidden. 0 = tower, 1–4 = T1/rail, 5 = T2 1F, 6 = T2 2F.
- (NSInteger)levelAtX:(double)x y:(double)y z:(double)z;
@property(nonatomic,copy) void (^openMap)(void);
@end
