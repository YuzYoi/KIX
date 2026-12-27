#pragma once
#import "World/World.hpp"
#include <simd/simd.h>
#include <string>
#include <vector>
#include <memory>

NSDictionary *loadScene();
class Renderer {
    struct State;
    std::unique_ptr<State> s;
public:
    Renderer(id<MTLDevice> device, NSDictionary *scene);
    ~Renderer();
    Stats stats;
    int quality=1;
    float exposureBias=0;
    id<MTLCommandBuffer> draw(const World&,id<MTLTexture> output,id<CAMetalDrawable> present=nil,double frameStart=0,double drawableWait=0);
    // Enqueue near-field assets without blocking. Only capture tests poll for completion.
    bool prepare(const World&,bool trim=false);
    void resetHistory();
    NSData *motionLabels(int &width,int &height) const;
    NSData *floorMask(int width,int height) const;
    void finish();
    void report();
};
