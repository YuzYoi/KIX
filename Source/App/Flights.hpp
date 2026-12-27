#pragma once
#import <AppKit/AppKit.h>

// A self-contained glass panel. The host owns visibility, Escape, and the
// actual change of viewpoint. The callback receives a one-based gate number
// from the scene's gateViews, never a row index or a missing assignment.
@interface KIXFlights : NSView
- (instancetype)initWithFrame:(NSRect)r scene:(NSDictionary *)scene
                         jump:(void (^)(NSInteger gate))handler close:(void (^)(void))dismiss;
// Distinct, zero-based index into the photographed counter directory.
// Never infer a check-in position from a gate or a flight number.
@property(nonatomic,copy) void (^visitCounter)(NSInteger index,NSString *name);
- (void)focusSearch;
- (BOOL)activateSelection;
@end
