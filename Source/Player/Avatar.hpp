#pragma once

#import <Metal/Metal.h>
#include <memory>

namespace kix {
// Blender metres at the soles. A positive yaw turns from +Y towards +X.
// Use the body's yaw, even if the following camera is looking elsewhere.
struct AvatarPose {
    double x=0, y=0, z=0, yaw=0, pitch=0, time=0;
    bool thirdPerson=false, carried=false, reset=false;
    double slopeX=0, slopeY=0; // dz/dx and dz/dy in the same world axes
    float opacity=1.f;        // visibility of this camera's mesh during a switch
    double beltX=0, beltY=0;  // moving walkway velocity in metres per second
    double eyeYaw=0, eyePitch=0; // lens bearing, in radians right/up from the face
    bool facingLens=false;       // idle glance eligible in the front view
};

class Avatar {
    struct State;
    std::unique_ptr<State> state;
public:
    struct Counts { unsigned draws=0, triangles=0; };
    Avatar();
    ~Avatar();
    void load(id<MTLDevice> device, unsigned samples, NSString* shader, NSString* mesh);
    // Before starting the main colour encoder, on the same command buffer.
    // Stages one pose and its sun depth map. Pass the same pose to draw.
    void prepare(id<MTLCommandBuffer> command, const AvatarPose& pose);

    // The body-free visit skips this call, including contact shadows.
    // Set reset on re-entry. Opacity zero keeps the gait clock advancing
    // during a camera transition without issuing any render commands.
    // Main eye only, between opaque and glass. Retains the scene's Frame
    // binding at 1 in both stages, room boxes at fragment buffer 3 and
    // shadow/GI/reflection textures at 1, 3, 6, 8, 9. Counts include prepare.
    // Changes PSO, depth state, buffers 8..10 and fragment texture 31.
    // The next layer sets its own PSO and depth state as usual.
    Counts draw(id<MTLRenderCommandEncoder> encoder, const AvatarPose& pose, bool ms);
};
} // namespace kix
