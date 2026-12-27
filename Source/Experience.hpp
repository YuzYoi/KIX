#pragma once
#import <MetalKit/MetalKit.h>
#include <memory>

struct Input {
    float forward = 0, right = 0, yaw = 0, pitch = 0; // deltas in radians, right/up
    bool fast = false;
    float pace = 0; // keyboard m/s; zero uses calibrated analog replay rates
};
struct Stats {
    float gpuMS = 0, cpuMS = 0, fps = 0;
    int width = 0, height = 0, draws = 0;
    unsigned triangles = 0, rejected = 0;
};
struct Pose;
class Experience {
    struct Core;
    std::unique_ptr<Core> p;
public:
    explicit Experience(MTKView*);
    ~Experience();
    bool draw(MTKView*, double dt, Input);
#ifdef KIX_WINDOW_PIXELS
    NSImage *preview(MTKView*,NSSize);
#endif
    NSString* location() const;
    int count() const;
    NSString* name(int i) const;
    NSDictionary* scene() const;
    const Pose& pose() const;
    void warp(int i);
    bool warpGate(int gate);
    bool warpCounter(int index);
    bool watch(int flight);
    bool window(int gate);
    bool canZoom() const;
#if !KIX_FIRST_PERSON_ONLY
    void thirdPerson(bool enabled);
    void showPlayer(bool enabled);
#endif
    bool inTower() const;
    int following() const;
    double zoom() const;
    void magnify(double ratio);
    void reset();
    void quality(int i); // 0 fast, 1 balanced (default), 2 native
    void exposure(float stops);
    float exposure() const;
    Stats stats() const;
    bool sound(bool on);
    bool soundReady() const;
    bool soundFailed() const;
    int trainDestination() const;
    int busDestination() const;
    double trainOffset() const;
    void tour(bool on);
    bool touring() const;
    bool tourFailed() const;
    NSString* action() const; // nil when unavailable
    bool inLift() const;
    int liftFloor() const;
    bool callLift(int floor,bool manualLook=false);
    void interact();
};
int runHeadless(int argc, const char** argv);
