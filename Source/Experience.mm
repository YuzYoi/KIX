#import "Experience.hpp"
#import "Renderer/Renderer.hpp"
#import "Audio/Ambience.hpp"
#import "World/Walkthrough.hpp"
#if !KIX_FIRST_PERSON_ONLY
#include "World/Follow.hpp"
#endif
#include <algorithm>
#include <cmath>
#include <stdexcept>

struct Experience::Core {
    NSDictionary *metadata;
    World world;
    Renderer renderer;
    Ambience ambience;
    Walkthrough guide;
    bool moved(bool ok,[[maybe_unused]] double focus=0.){
        if(!ok)return false;
#if !KIX_FIRST_PERSON_ONLY
        // Map destinations are framed from a 1.65 m eye. Keep the same
        // target when jumping to a counter or a sign at the pet's height.
        // Never correct angles during free look or in an optical instrument.
        if(focus>0 && world.showPlayer && !world.inTower()
           && world.zoom==1 && world.follow<0){
            auto& pitch=world.pose.pitch;
            pitch=kix::Follow::aim(pitch,focus);
        }
#endif
        renderer.prepare(world);
        return true;
    }
    Core(id<MTLDevice> device,NSDictionary* scene):metadata(scene),world(scene),renderer(device,scene),ambience(scene){}
};
Experience::Experience(MTKView *view):p(std::make_unique<Core>(view.device,loadScene())) {}
Experience::~Experience()=default;
#ifdef KIX_WINDOW_PIXELS
// AppKit can suspend drawables for the hidden test window. Render its exact
// current pose and aspect ratio once, using the same Metal renderer.
NSImage *Experience::preview(MTKView *view,NSSize pixels){
    auto w=NSUInteger(pixels.width),h=NSUInteger(pixels.height);
    auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                            width:w height:h mipmapped:NO];
    desc.storageMode=MTLStorageModeShared;
    desc.usage=MTLTextureUsageRenderTarget;
    auto tex=[view.device newTextureWithDescriptor:desc];
    if(!tex)return nil;
    const auto deadline=CACurrentMediaTime()+5.;
    while(!p->renderer.prepare(p->world,true)){
        if(CACurrentMediaTime()>deadline)return nil;
        [NSThread sleepForTimeInterval:.001];
    }
    p->renderer.resetHistory();
    for(int i=0;i<12;i++)@autoreleasepool{
        auto command=p->renderer.draw(p->world,tex);
        [command waitUntilCompleted];
        if(command.status!=MTLCommandBufferStatusCompleted)return nil;
    }
    auto color=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    auto context=CGBitmapContextCreate(nullptr,w,h,8,4*w,color,
                                      CGBitmapInfo(kCGImageAlphaNoneSkipFirst)|kCGBitmapByteOrder32Little);
    CGColorSpaceRelease(color);
    if(!context)return nil;
    [tex getBytes:CGBitmapContextGetData(context) bytesPerRow:4*w
       fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
    CGImageRef image=CGBitmapContextCreateImage(context);
    NSImage *out=[[NSImage alloc] initWithCGImage:image size:view.bounds.size];
    CGImageRelease(image);
    CGContextRelease(context);
    return out;
}
#endif
bool Experience::draw(MTKView *view,double dt,Input input){
    double request=CACurrentMediaTime();
    auto drawable=view.currentDrawable;
    auto output=drawable.texture;
    if(!output || !output.width || !output.height)return false;
    double frameStart=CACurrentMediaTime();
    if(input.yaw || input.pitch || input.forward || input.right)p->guide.stop();
    if(touring())p->guide.advance(p->world,dt);
    else p->world.update(dt,input);
    p->ambience.update(p->world,dt);
    p->renderer.draw(p->world,output,drawable,frameStart,frameStart-request);
    return true;
}
NSString* Experience::location() const {return @(p->world.location().c_str());}
int Experience::count()const{return (int)p->world.spots.size();}
NSString* Experience::name(int i)const{return @(p->world.spots.at(i).name.c_str());}
NSDictionary* Experience::scene()const{return p->metadata;}
const Pose& Experience::pose()const{return p->world.pose;}
bool Experience::sound(bool on){return p->ambience.enabled(on);}
bool Experience::soundReady()const{return p->ambience.ready();}
bool Experience::soundFailed()const{return p->ambience.failed();}
int Experience::trainDestination()const{return p->world.riding()?p->world.trainDestination():-1;}
double Experience::trainOffset()const{return p->world.riding()?p->world.trainOffset():0.;}
void Experience::tour(bool on){if(on)p->guide.begin(p->world);else p->guide.stop();}
bool Experience::touring()const{return p->guide.running;}
bool Experience::tourFailed()const{return p->guide.failed;}
void Experience::warp(int i){
    if(i<0||i>=count())return;
    tour(false);
    p->world.warp(i);
    // The high sightlines across a hall need less lift than a nearby kiosk.
    p->moved(true,5.+24.*std::max(0.,p->world.pose.pitch));
}
bool Experience::warpGate(int gate){tour(false);return p->moved(p->world.warpGate(gate),12.);}
bool Experience::warpCounter(int index){tour(false);return p->moved(p->world.warpCounter(index),2.1745);}
bool Experience::watch(int flight){tour(false);return p->moved(p->world.watch(flight));}
bool Experience::window(int gate){tour(false);return p->moved(p->world.atWindow(gate?gate:p->world.nearestAircraft()));}
bool Experience::canZoom()const{return p->world.canZoom();}
#if !KIX_FIRST_PERSON_ONLY
void Experience::thirdPerson(bool enabled){
    p->world.thirdPerson=enabled;
    if(!enabled)p->world.framing=1;
}
void Experience::showPlayer(bool enabled){p->world.showPlayer=enabled;}
#endif
bool Experience::inTower()const{return p->world.inTower();}
int Experience::following()const{return p->world.follow;}
double Experience::zoom()const{return p->world.canFrame()?p->world.framing:p->world.zoom;}
void Experience::magnify(double ratio){tour(false);p->world.magnify(ratio);}
void Experience::reset(){tour(false);p->world.reset();}
void Experience::quality(int i){p->renderer.quality=std::clamp(i,0,2);}
void Experience::exposure(float stops){p->renderer.exposureBias=std::clamp(stops,-1.25f,1.25f);}
float Experience::exposure()const{return p->renderer.exposureBias;}
Stats Experience::stats()const{return p->renderer.stats;}
NSString* Experience::action()const{
    if(touring()&&!p->world.riding())return nil;
    auto msg=p->world.action();
    return msg.empty()?nil:@(msg.c_str());
}
bool Experience::inLift()const{return p->world.inLift();}
int Experience::liftFloor()const{return touring()?-1:p->world.liftFloor();}
bool Experience::callLift(int floor,bool manualLook){
    return !touring() && p->world.callLift(floor,manualLook);
}
int Experience::busDestination()const{return touring()?0:p->world.busDestination();}
void Experience::interact(){
    bool transfer=busDestination()!=0 || p->world.atPassengerLift();
    p->world.interact();
    if(transfer)p->renderer.prepare(p->world);
}
