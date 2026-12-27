#import "Renderer/Renderer.hpp"
#import "Renderer/Pack.hpp"
#import "Audio/Ambience.hpp"
#import "World/Walkthrough.hpp"
#include <algorithm>
#include <CommonCrypto/CommonDigest.h>
#include <stdexcept>

void geometryTests(NSDictionary*,NSData*);
void walkTests(NSDictionary *scene);
namespace {
// Compare every BGRA byte without writing thousands of full-resolution images.
// Three adjacent samples per second exercise both camera cuts and temporal jitter.
void tourSweep(World& w,Renderer& r,id<MTLTexture> tex,NSString* folder,bool turn){
    const NSUInteger width=tex.width,height=tex.height;
    std::vector<uint8_t> pixels(width*height*4);
    auto out=[NSMutableData data];
    Walkthrough tour;
    tour.begin(w);
    for(uint32_t tick=0;tour.running&&tick<63000;tick++)@autoreleasepool {
        tour.advance(w,1./60.);
        if(tick%60>=3)continue;
        const Pose saved=w.pose;
        if(turn){
            w.pose.yaw+=2.99*sin(.023*tick);
            w.pose.pitch=.82*sin(.016*tick);
        }
        auto cmd=r.draw(w,tex);
        [cmd waitUntilCompleted];
        if(cmd.status!=MTLCommandBufferStatusCompleted)throw std::runtime_error("Tour render failed");
        [tex getBytes:pixels.data() bytesPerRow:width*4 fromRegion:MTLRegionMake2D(0,0,width,height) mipmapLevel:0];
        uint8_t digest[CC_SHA256_DIGEST_LENGTH];
        CC_SHA256(pixels.data(),CC_LONG(pixels.size()),digest);
        uint32_t counts[]={tick,uint32_t(r.stats.draws),r.stats.triangles};
        [out appendBytes:counts length:sizeof counts];
        [out appendBytes:digest length:sizeof digest];
        w.pose=saved;
    }
    if(tour.failed||tour.running)throw std::runtime_error("Incomplete visibility sweep");
    NSString* path=[folder stringByAppendingPathComponent:(turn?@"turn.bin":@"tour.bin")];
    if(![out writeToFile:path atomically:YES])throw std::runtime_error("Cannot save sweep");
}

// Hold world time (including the trams and apron) fixed. Record one jitter
// cycle at rest, then turn through the same view in subpixel increments.
// Uncompressed luma keeps the test small and avoids timing the PNG encoder.
void floorStudy(World& world,Renderer& r,id<MTLTexture> tex,NSString* path){
    const Pose saved=world.pose;
    const int w=int(tex.width),h=int(tex.height);
    const double step=.67/h;
    auto out=[NSMutableData dataWithLength:size_t(17)*w*h];
    auto frame=[NSMutableData dataWithLength:4*w*h];
    auto dst=static_cast<uint8_t*>(out.mutableBytes);
    auto src=static_cast<uint8_t*>(frame.mutableBytes);
    world.pose.pitch=-.47;
    r.resetHistory();
    for(int i=-24;i<16;i++)@autoreleasepool{
        if(i>=8)world.pose.yaw+=step;
        auto cmd=r.draw(world,tex);
        if(i<0 && i%3!=0)continue;
        [cmd waitUntilCompleted];
        if(cmd.error)throw std::runtime_error(cmd.error.localizedDescription.UTF8String);
        if(i<0)continue;
        if(i==0){
            NSData* mask=r.floorMask(w,h);
            memcpy(dst,mask.bytes,mask.length);
            dst+=mask.length;
        }
        [tex getBytes:src bytesPerRow:w*4 fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
        for(int j=0;j<w*h;j++)
            *dst++=uint8_t((19u*src[4*j]+183u*src[4*j+1]+54u*src[4*j+2]+128u)>>8);
    }
    if(![out writeToFile:path atomically:YES])throw std::runtime_error("Floor sequence write failed");
    world.pose=saved;
    r.resetHistory();
}

void save(id<MTLTexture> tex,NSString *file){
    int w=int(tex.width),h=int(tex.height);
    NSBitmapImageRep *rep=[[NSBitmapImageRep alloc] initWithBitmapDataPlanes:nil pixelsWide:w pixelsHigh:h
        bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace
        bytesPerRow:w*4 bitsPerPixel:32];
    unsigned char *pixels=rep.bitmapData;
    [tex getBytes:pixels bytesPerRow:w*4 fromRegion:MTLRegionMake2D(0,0,w,h) mipmapLevel:0];
    for(int i=0;i<w*h*4;i+=4){std::swap(pixels[i],pixels[i+2]);pixels[i+3]=255;}
    rep=[rep bitmapImageRepByRetaggingWithColorSpace:NSColorSpace.sRGBColorSpace];
    NSData* data=[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
    if(![data writeToFile:file atomically:YES])throw std::runtime_error("Cannot save capture");
}
// In the reference run skip the quiet period. The first frame after
// waking must match a render that never touched either history buffer.
void reuseStudy(World world,Renderer& r,id<MTLTexture> tex,NSString* folder,NSString* key){
    const bool skip=[NSProcessInfo.processInfo.arguments containsObject:@"--no-rest"];
    const auto profile=r.quality;
    const float ev=r.exposureBias;
    const double start=world.clock;
    int replayed=0;
    r.resetHistory();
    for(int i=0;i<=196;i++)@autoreleasepool{
        if(skip && i>=179 && i<196)continue;
        world.clock=start+i/60.;
        if(i==196){
            if([key isEqual:@"hall"])r.exposureBias+=.6f;
            else if([key isEqual:@"security"])world.pose.x+=.04;
            else if([key isEqual:@"arrivals"])r.quality=(profile+1)%3;
            else world.pose.yaw+=.1;
        }
        auto cmd=r.draw(world,tex);
        bool cached=r.stats.draws==1;
        if(cached && (i<180||i==196))throw std::runtime_error("Stale cached frame");
        replayed+=cached;
        if(i<179 && i%3)continue;
        [cmd waitUntilCompleted];
        if(cmd.error)throw std::runtime_error(cmd.error.localizedDescription.UTF8String);
        if(i==179||i>=195){
            NSString* suffix=i==179?@"-held.png":i==195?@"-last.png":@"-resume.png";
            save(tex,[folder stringByAppendingPathComponent:[key stringByAppendingString:suffix]]);
        }
    }
    printf("Reused %s %d\n",key.UTF8String,replayed);
    r.quality=profile;
    r.exposureBias=ev;
    r.resetHistory();
}
}
int runHeadless(int argc,const char** argv){
    @autoreleasepool{
        try{
            NSDictionary *scene=loadScene();
            if(!strcmp(argv[1],"--test")){geometryTests(scene,kix::Pack().data("KIX.mesh"));
                testWalkthrough(scene);ambienceTests(scene);walkTests(scene);return 0;}
            bool capture=!strcmp(argv[1],"--capture");
            auto d=MTLCreateSystemDefaultDevice();
            if(!d)throw std::runtime_error("Metal device unavailable");
            World world(scene);
#if !KIX_FIRST_PERSON_ONLY
            world.thirdPerson=[NSProcessInfo.processInfo.arguments containsObject:@"--third"];
            world.showPlayer=world.thirdPerson || [NSProcessInfo.processInfo.arguments containsObject:@"--body"];
#endif
            Renderer r(d,scene);
            int q=argc>3?std::clamp(atoi(argv[3]),0,2):1;
            r.quality=q;
            int w=capture?(argc>4?atoi(argv[4]):1440):3024,h=capture?w*5/8:1964;
            if(w<64 || w>8192)throw std::runtime_error("Invalid offscreen width");
            auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm width:w height:h mipmapped:NO];
            desc.storageMode=MTLStorageModeShared;
            desc.usage=MTLTextureUsageRenderTarget;
            id<MTLTexture> tex=[d newTextureWithDescriptor:desc];
            if(!tex)throw std::runtime_error("Cannot allocate capture surface");
            printf("%s %dx%d profile=%d\n",d.name.UTF8String,w,h,q);
            int total=int(world.spots.size());
            if(capture){
                NSString *folder=argc>2?@(argv[2]):@".";
                [NSFileManager.defaultManager createDirectoryAtPath:folder withIntermediateDirectories:YES attributes:nil error:nullptr];
                if(argc>5&&!strcmp(argv[5],"--sweep")){
                    tourSweep(world,r,tex,folder,[NSProcessInfo.processInfo.arguments containsObject:@"--turn"]);
                    r.finish();
                    return 0;
                }
                bool custom=argc>5 && argv[5][0]=='@';
                NSArray *wanted=!custom && argc>5?[@(argv[5]) componentsSeparatedByString:@","]:nil;
                bool temporal=[NSProcessInfo.processInfo.arguments containsObject:@"--temporal"];
                bool settled=[NSProcessInfo.processInfo.arguments containsObject:@"--settle"];
                bool tiles=[NSProcessInfo.processInfo.arguments containsObject:@"--tiles"];
                bool depth=[NSProcessInfo.processInfo.arguments containsObject:@"--depth-test"];
                if(depth)printf("Depth test: %s opaque winner\n",
                    [NSProcessInfo.processInfo.arguments containsObject:@"--depth-last"]?"last":"first");
                auto render=[&](NSString* key){
                    if(wanted && ![wanted containsObject:key])return;
                    if(settled){
                        double start=CACurrentMediaTime();
                        while(!r.prepare(world,true)){
                            if(CACurrentMediaTime()-start>4.)throw std::runtime_error("Artwork did not finish loading");
                            [NSThread sleepForTimeInterval:.00025];
                        }
                        printf("Artwork %s %.3f ms\n",key.UTF8String,(CACurrentMediaTime()-start)*1000.);
                        r.resetHistory();
                    }
                    if([NSProcessInfo.processInfo.arguments containsObject:@"--reuse-study"]){
                        reuseStudy(world,r,tex,folder,key);
                        return;
                    }
                    if(tiles){
                        floorStudy(world,r,tex,[folder stringByAppendingPathComponent:[key stringByAppendingString:@".luma"]]);
                        return;
                    }
                    if(depth)r.resetHistory();
                    for(int sample=0;sample<(depth?0:12);sample++){auto b=r.draw(world,tex); if(sample%3==2)[b waitUntilCompleted];}
                    auto cmd=r.draw(world,tex);
                    [cmd waitUntilCompleted];
                    if(cmd.error)throw std::runtime_error(cmd.error.localizedDescription.UTF8String);
                    save(tex,[folder stringByAppendingPathComponent:[key stringByAppendingString:@".png"]]);
                    printf("%s %.3fms %d draws %u triangles %u occluded\n",key.UTF8String,(cmd.GPUEndTime-cmd.GPUStartTime)*1000,r.stats.draws,r.stats.triangles,r.stats.rejected);
                    if(temporal){
                        // Identical final optics, simulation clock and exposure.
                        // Change only the camera trajectory and the AA phase.
                        const auto target=world.pose;
                        for(int cycle=0;cycle<4;cycle++){
                            const int length=cycle==0?4:16;
                            for(int i=length-1;i>=0;--i)@autoreleasepool {
                                world.pose=target;
                                if(cycle==1)world.pose.yaw-=i*.006;
                                if(cycle==2)world.pose.yaw+=i*.018;
                                if(cycle==3){
                                    world.pose.x-=i*.017*sin(target.yaw);
                                    world.pose.y-=i*.017*cos(target.yaw);
                                }
                                auto frame=r.draw(world,tex);
                                if(i%3==0){
                                    [frame waitUntilCompleted];
                                    if(frame.error)throw std::runtime_error(frame.error.localizedDescription.UTF8String);
                                }
                            }
                            NSString *file=[NSString stringWithFormat:@"%@-%d.png",key,cycle];
                            save(tex,[folder stringByAppendingPathComponent:file]);
                        }
                        world.pose=target;
                    }
                };
                // Use the exact executable and data under test for ad-hoc views.
                // No temporary .app, stale object files or separate exception path.
                if(custom){
                    NSData *data=[NSData dataWithContentsOfFile:@(argv[5]+1)];
                    NSDictionary *views=data?[NSJSONSerialization JSONObjectWithData:data options:0 error:nil]:nil;
                    if(![views isKindOfClass:NSDictionary.class] || !views.count)
                        throw std::runtime_error("Expected @file.json with named camera arrays");
                    NSCharacterSet *unsafe=[[NSCharacterSet characterSetWithCharactersInString:
                        @"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"] invertedSet];
                    for(NSString* name in [views.allKeys sortedArrayUsingSelector:@selector(compare:)])@autoreleasepool{
                        NSArray* v=views[name];
                        if(!name.length || [name rangeOfCharacterFromSet:unsafe].location!=NSNotFound ||
                           ![v isKindOfClass:NSArray.class] || (v.count!=5 && v.count!=6))
                            throw std::runtime_error("Invalid view name or dimensions");
                        for(NSNumber* n in v)
                            if(![n isKindOfClass:NSNumber.class] || !std::isfinite(n.doubleValue))
                                throw std::runtime_error("Invalid camera value");
                        Pose p{[v[0] doubleValue],[v[1] doubleValue],[v[2] doubleValue],[v[3] doubleValue],[v[4] doubleValue]};
                        double zoom=v.count==6?[v[5] doubleValue]:1.;
                        if(!world.valid(p) || zoom<1 || zoom>48 || std::abs(p.pitch)>1.54)
                            throw std::runtime_error("Invalid camera at "+std::string(name.UTF8String));
                        world.pose=p;
                        world.zoom=zoom;
                        r.resetHistory();
                        render(name);
                    }
                    return 0;
                }
                for(int i=0;i<total;i++)@autoreleasepool{
                    world.warp(i);
                    render(@(world.spots[i].key.c_str()));
                }
                if(wanted&&world.traffic.ready){
                    const auto saved=world;
                    for(int i=0;i<int(kix::Traffic::count);i++){
                        bool arrival=kix::Traffic::landing(i);
                        // Reproduce the same frame after a real 60 Hz approach
                        // and at rest. The rolling case must not settle on a
                        // frozen pose. Use the user's maximum zoom for both.
                        for(NSString* part in @[@"side",@"nose",@"tail"]){
                            for(bool rolling:{false,true}){
                                NSString* key=[NSString stringWithFormat:@"%@%@%d",part,rolling?@"Move":@"Still",i+1];
                                if(![wanted containsObject:key])continue;
                                double t=arrival?16.7:2.54;
                                double distance=[part isEqual:@"nose"]?.391:[part isEqual:@"tail"]?-.368:0.;
                                // Same number of phases as render() and a fresh exposure
                                // estimate, independent of which poses the caller requests.
                                constexpr int lead=12;
                                r.resetHistory();
                                world=saved;
                                if(!world.watch(i,t-lead/60.))throw std::runtime_error("Long-lens cue unavailable");
                                world.zoom=48.;
                                for(int n=0;n<=lead;n++)@autoreleasepool{
                                    if(n>0)world.update(1./60.,{});
                                    if(distance!=0.){
                                        auto m=world.traffic.sample(i,world.clock);
                                        const auto& jet=world.traffic.jets[i];
                                        double offset=distance*jet.length;
                                        const auto eye=world.eye();
                                        double x=m.x+offset*cos(m.pitch)-eye.x,y=m.y-eye.y;
                                        double height=jet.wide()?5.66:3.78;
                                        if(distance<0.)height*=1.61;
                                        world.pose.yaw=atan2(x,y);
                                        world.pose.pitch=atan2(m.z+height+offset*sin(m.pitch)-eye.z,hypot(x,y));
                                    }
                                    if(!rolling)continue;
                                    auto b=r.draw(world,tex);
                                    if(n%3==2||n==lead)[b waitUntilCompleted];
                                    if(b.error)throw std::runtime_error(b.error.localizedDescription.UTF8String);
                                }
                                if(rolling){
                                    save(tex,[folder stringByAppendingPathComponent:[key stringByAppendingString:@".png"]]);
                                    printf("%s rolling at 48x\n",key.UTF8String);
                                    if([NSProcessInfo.processInfo.arguments containsObject:@"--motion-probe"]){
                                        int mw=0,mh=0;
                                        NSData *labels=r.motionLabels(mw,mh);
                                        if(!labels)throw std::runtime_error("No motion attachment in this profile");
                                        NSString *prefix=[folder stringByAppendingPathComponent:key];
                                        auto pgm=[NSMutableData dataWithData:[[NSString stringWithFormat:
                                            @"P5\n%d %d\n255\n",mw,mh] dataUsingEncoding:NSASCIIStringEncoding]];
                                        [pgm appendData:labels];
                                        if(![pgm writeToFile:[prefix stringByAppendingPathExtension:@"pgm"] atomically:YES])
                                            throw std::runtime_error("Cannot save motion labels");
                                        // Freeze this exact instant. The exposure meter holds its last
                                        // value for dt=0. Three full jitter periods preserve the phase.
                                        for(int phase=0;phase<24;phase++)@autoreleasepool{
                                            auto b=r.draw(world,tex);
                                            if(phase%3==2)[b waitUntilCompleted];
                                            if(b.error)throw std::runtime_error(b.error.localizedDescription.UTF8String);
                                        }
                                        save(tex,[prefix stringByAppendingString:@"-settled.png"]);
                                    }
                                }else render(key);
                                world=saved;
                            }
                        }
                        using Stage=std::pair<const char*,double>;
                        const double finish=kix::Traffic::endRoll(world.traffic.jets[i])+
                            (kix::Traffic::turnLength(true)+2918.)/kix::Traffic::taxi;
                        const double start=kix::Traffic::startRoll(world.traffic.jets[i])-
                            (kix::Traffic::turnLength(false)+3066.8)/kix::Traffic::taxi;
                        for(auto [name,t]:std::array<Stage,11>{{
                            {arrival?"approach":"taxi",arrival?-21.:-49.},
                            {arrival?"flare":"roll",arrival?-2.4:-10.},
                            {arrival?"touchdown":"rotate",0.},
                            {arrival?"arrival":"takeoff",3.1},
                            {arrival?"brake":"climb",10.},
                            {arrival?"turn":"airborne",arrival?78.:21.},
                            {arrival?"exiting":"retract",arrival?105.:6.26},
                            {arrival?"service":"wheels",arrival?280.:7.6},
                            {arrival?"taxiEnd":"taxiStart",arrival?finish-10.:start+10.},
                            {arrival?"taxiHalf":"taxiBuild",arrival?finish-5.:start+5.},
                            {arrival?"taxiGone":"taxiEdge",arrival?finish-.01:start+.01}
                        }}){
                            NSString* key=[NSString stringWithFormat:@"%s%zu",name,i%3+1ul];
                            if(![wanted containsObject:key])continue;
                            if(!world.watch(i,t))throw std::runtime_error("Traffic cue unavailable");
                            render(key);
                        }
                    }
                    for(NSString* number in scene[@"fleet"]){
                        NSString* key=[NSString stringWithFormat:@"spot%02d",number.intValue];
                        NSString* close=[NSString stringWithFormat:@"cockpit%02d",number.intValue];
                        if(![wanted containsObject:key]&&![wanted containsObject:close])continue;
                        if(!world.atWindow(number.intValue))throw std::runtime_error("Window cue unavailable");
                        r.resetHistory();
                        render(key);
                        if([wanted containsObject:close]){
                            world.magnify(32.);
                            if(world.zoom!=8.)throw std::runtime_error("Window zoom unavailable");
                            r.resetHistory();
                            render(close);
                        }
                    }
                    world=saved;
                }
                const auto& deck=world.tower;
                if(wanted)for(auto& [key,pose,zoom] : std::vector<std::tuple<NSString*,Pose,double>>{
                    {@"towerA",{deck.x,deck.y+4.1,deck.z,0,-.09599},2.5},
                    {@"towerB",{deck.x,deck.y-4.1,deck.z,M_PI,-.08727},2.5},
                    {@"towerHall",{deck.x-2.702,deck.y-3.716,deck.z,.5585,-.0611},1},
                    {@"towerT1",{deck.x-2.31,deck.y+3.72,deck.z,-1.13446,-.22689},1},
                    {@"towerZoom",{deck.x-2.31,deck.y+3.72,deck.z,-1.0177,-.1284},6}
                }){
                    if(![wanted containsObject:key])continue;
                    if(!world.valid(pose))throw std::runtime_error("Invalid tower view: "+std::string(key.UTF8String));
                    world.pose=pose;world.zoom=zoom;render(key);world.zoom=1;
                }
                if([wanted containsObject:@"apronCZ390"]){
                    auto before=world;
                    if(!world.atWindow(20))throw std::runtime_error("Gate 20 window unavailable");
                    world.zoom=1;
                    render(@"apronCZ390");
                    world=before;
                }
                // Additional glass diagnostics requested by name. Use standing
                // positions supported by the same floor and collision data.
                if(wanted)for(auto& [key,pose] : std::vector<std::pair<NSString*,Pose>>{
                    {@"airGalleryEast",{10.12,82.45,-11.7,1.570796,0.066}},
                    {@"jrGable",{5.28,-65,-11.7,-2.846,0.221}},
                    {@"jrSky",{-5.16,-63.4,-11.7,2.834,0.289}},
                    {@"jrDaylight",{5.25,-40,-11.7,-2.97,0.14}},
                    {@"jrFacade",{0,-35.8,-11.7,3.141592653589793,0.116}},
                    {@"jrRoute",{5.57,-85,-11.7,0.035,0.06}},
                    {@"t1Entry",{6.36,-41,-11.7,0.02,0.165}},
                    {@"jrDE",{5.19,-59.33,-11.7,-0.165,0.134}},
                    {@"jrFace2",{-5.14,-49.22,-11.7,2.9225926535897933,0.142}},
                    {@"jrNear",{5.13,-74.2,-11.7,-2.68,0.23}},
                    {@"jrWide",{0.17,-90.2,-11.7,0,0.12}},
                    {@"jrTunnel",{-1.25,-118.8,-11.7,0.1,0.085}},
                    {@"jrBlade",{-6.6,-78,-11.7,3.12,0.272}},
                    {@"jrLanterns",{6.57,-85.23,-11.7,0.04,0.067}},
                    {@"linkPane",{6.38,-31,-11.7,0.62,-0.04}},
                    {@"linkOblique",{3.3,-29.11,-11.7,1.27,-0.06}},
                    {@"skylight",{14.4,-14.62,0,1.4,.89}},
                    {@"upperPane",{-15.88,-15.32,0,-1.5,-.13}},
                    {@"upperOblique",{-15.88,-15.32,0,-.37,-.08}},
                    {@"lowerPane",{7.61,-14.14,-11.7,-1.54,-0.042}},
                    {@"lowerOblique",{7.61,-14.14,-11.7,-0.44,-0.06}},
                    {@"shopGlass",{23.65,88.17,-11.7,3.14159,-.045}},
                    {@"apronPane",{18.,109.6,-11.7,-.032,-.10}},
                    {@"apronOblique",{18.,109.6,-11.7,-1.19,-.10}},
                    {@"gatePole",{-50.6,101.75,-11.7,1.42,0.272}},
                    {@"gateProfile",{-48.8,100.7,-11.7,0.86,0.39}},
                    {@"gateFromBench",{-43.6,101.4,-11.7,-1.3,0.28}},
                    {@"gateWalk",{-52.8,100.37,-11.7,1.16,0.21}},
                    {@"gatePhoto",{-50.65,99.53,-11.7,1.57,0.107}},
                    {@"gateCross",{12.42,101.24,-11.7,M_PI,.497}},
                    {@"gateCrossBack",{12.42,93.73,-11.7,0,.467}},
                    {@"airGallery",{-10.12,82.45,-11.7,-1.570796,0.066}},
                    {@"wingNorthMap",{-396,95.4,-11.7,M_PI,.076}},
                    {@"wingSouthLine",{576.,99,-11.7,1.98,.022}},
                    {@"gateDesk",{-50.4,105.9,-11.7,0,0.35}},
                    {@"departureBoard",{2.42,11.35,0,0,.0}},
                    {@"departureBoardRight",{3.072,11.69,0,0,0}},
                    {@"concourseBoard",{29.68,90.88,-11.7,M_PI,-.171}},
                    {@"arrivalBoard",{12.483,1.175,-18.6,0,.164}},
                    {@"domesticBoard",{131.517,1.175,-18.6,0,0.164}},
                    {@"trainGlass",{-161.3,89.3,-4.8,3.13,-.015}}}){
                    if(![wanted containsObject:key])continue;
                    if(!world.valid(pose))throw std::runtime_error("Invalid diagnostic camera: "+std::string(key.UTF8String));
                    world.pose=pose;render(key);
                }
                // Derive the island centre from the opposite customer positions.
                auto bank=[&](int i) {
                    NSArray *views=scene[@"counterViews"];
                    return ([views[i*28][2][0] doubleValue]+[views[i*28+14][2][0] doubleValue])*.5;
                };
                // Match the check-in numbering from the road to security.
                // Use the queue aisle, the normal 1.65 m eye and no zoom.
                if(wanted){
                    auto checkView=[&](NSString *key,Pose p){
                        if(![wanted containsObject:key])return;
                        if(!world.valid(p))throw std::runtime_error("Invalid counter camera: "+std::string(key.UTF8String));
                        world.pose=p;render(key);
                    };
                    for(int i=0;i<224;i++){
                        NSString *key=[NSString stringWithFormat:@"check%c%02d",'A'+i/28,1+i%28];
                        if(![wanted containsObject:key])continue;
                        if(!world.warpCounter(i))throw std::runtime_error("Missing counter viewpoint");
                        render(key);
                    }
                    checkView(@"pairE",{bank(4)+4.545,24.8571429,0,-M_PI_2,.168});
                    checkView(@"pairD",{bank(3)+4.545,28.285714,0,-M_PI_2,.125});
                    checkView(@"pairCA",{bank(5)+4.545,28.285714,0,-M_PI_2,.168});
                    checkView(@"headerCA",{bank(5)+5.2,14.99,0,-.8726646,.60});
                    checkView(@"headerANA",{bank(3)-5.2,14.99,0,.8726646,.60});
                    checkView(@"headerBag",{bank(3)+4.1,15.91,0,-.8726646,.80});
                    checkView(@"pairANA",{bank(3)-4.545,38.5714286,0,M_PI_2,.155});
                    checkView(@"checkRow",{bank(4)+4.545,19.02,0,-.37,.069});
                    checkView(@"checkSide",{bank(4)-4.545,31.83,0,.47,.053});
                    checkView(@"towerD",{bank(3)+5.19,13.32,0,-.62,.295});
                    checkView(@"towerE",{bank(4)-5.19,13.32,0,.62,.295});
                    checkView(@"deskC",{bank(2),14.84,0,0,.235});
                    checkView(@"deskD",{bank(3),14.84,0,0,.235});
                    checkView(@"deskE",{bank(4),14.84,0,0,.235});
                    checkView(@"kioskA",{bank(0),14.71,0,0,-.43});
                    checkView(@"kioskBlue",{bank(0)+0.4,15.48,0,0,-.52});
                    checkView(@"kioskAngle",{bank(0)-1.31,14.69,0,.685,-.37});
                    checkView(@"kioskC",{bank(2)-3.69,14.91,0,0,-.32});
                    checkView(@"kioskD",{bank(3)+7.17,16.19,0,-.96,-.245});
                    checkView(@"kioskE",{bank(4)-7.17,16.32,0,.96,-.245});
                    checkView(@"middleRow",{0.,14.65,0,0,-.08});
                    checkView(@"dropD",{bank(3)+3.37,27.51,0,-M_PI_2,-.395});
                    checkView(@"scaleE",{bank(4)+3.38,24.193,0,-M_PI_2,-.48});
                    checkView(@"lineE",{bank(4)+6.44,24.81,0,-M_PI_2,-.112});
                    checkView(@"lineG",{bank(6)-4.545,36.59,0,M_PI_2,-.505});
                    checkView(@"lineIn",{bank(4)+4.545,24.8571429,0,-M_PI_2,-.68});
                    checkView(@"pairB",{bank(1)-4.545,21.4285714,0,M_PI_2,.172});
                }
                // Stand windows are actual walking positions. The other
                // lenses inspect the airframe from non-navigable airside.
                if(wanted)for(NSString* number in scene[@"fleet"]){
                    NSDictionary* jet=scene[@"fleet"][number];
                    NSArray* nose=jet[@"nose"];
                    double x=[nose[0] doubleValue],y=[nose[1] doubleValue],z=[nose[2] doubleValue];
                    double l=[jet[@"length"] doubleValue],span=[jet[@"span"] doubleValue];
                    double main=[jet[@"main"] doubleValue],base=[jet[@"wheelbase"] doubleValue];
                    bool wide=span>45.;
                    double axis=wide?5.65:3.83;
                    const double a=[jet[@"heading"] doubleValue],c=cos(a),s=sin(a);
                    auto lens=[&](NSString* mode,double dx,double dy,double height,
                                    double aimX,double aimY,double aimHeight){
                        NSString* key=[NSString stringWithFormat:@"%@%02d",mode,number.intValue];
                        if(![wanted containsObject:key])return;
                        Pose pose{x+c*dx-s*dy,y+s*dx+c*dy,z+height-1.65,atan2(aimX-dx,aimY-dy)-a,
                                  atan2(aimHeight-height,hypot(aimX-dx,aimY-dy))};

                        world.pose=pose;render(key);
                    };
                    NSString *window=[NSString stringWithFormat:@"window%02d",number.intValue];
                    if([wanted containsObject:window]){
                        auto saved=world;
                        if(!world.atWindow(number.intValue))throw std::runtime_error("Window unavailable");
                        world.zoom=1.;
                        render(window);
                        world=saved;
                    }
                    lens(@"jet",-15.1,-12.65,8.3,0,9.,axis+.76);
                    lens(@"visor",wide?-7.8:-5.7,-3.2,axis+1.94,0,2.2,axis+.39);
                    lens(@"gear",-3.21,main-base+.68,1.27,0,main-base,1.12);
                    lens(@"flank",-.64*l,.481*l,7.,0,.47*l,axis+.9);
                    lens(@"aerial",-.16*l,.42*l,span*.81,0,.45*l,3.8);
                }
                if(wanted)for(NSArray *gate in scene[@"gateViews"]){
                    for(int side:{-1,1}){
                        NSString *pole=[NSString stringWithFormat:@"pole%@%02d",side<0?@"L":@"R",[gate[0] intValue]];
                        if(![wanted containsObject:pole])continue;
                        NSArray* lens=scene[@"gateLayout"][[gate[0] intValue]-1][side<0?@"sign":@"signBack"];
                        Pose at{[lens[0] doubleValue],[lens[1] doubleValue],[lens[2] doubleValue],
                                [lens[3] doubleValue],[lens[4] doubleValue]};
                        if(!world.valid(at))throw std::runtime_error("Invalid pole view: "+std::string(pole.UTF8String));
                        world.pose=at;render(pole);
                    }
                    NSString *key=[NSString stringWithFormat:@"desk%02d",[gate[0] intValue]];
                    if(![wanted containsObject:key])continue;
                    Pose pose={[gate[1] doubleValue],[gate[2] doubleValue],[gate[3] doubleValue],
                               [gate[4] doubleValue],[gate[5] doubleValue]};
                    if(!world.valid(pose))throw std::runtime_error("Invalid stand: "+std::string(key.UTF8String));
                    world.pose=pose;render(key);
                }
                for(auto& [key,pose] : std::vector<std::pair<NSString*,Pose>>{
                    {@"crossing",{7.2,-53,-11.7,0,.1}},
                    {@"up",{64.8,-24.4,-11.7,-1.570796,0.31}},
                    {@"stair",{50,-24.4,-5.9265,-1.570796,0.26}},
                    {@"northView",{12,-2.39,0,-1.94,-.29}},
                    {@"axis",{7.2,17,0,0,.22}},
                    {@"island",{7.2,45,0,3.45,.13}},
                    {@"ceiling",{7.2,36,0,1.37,.99}},
                    {@"runway",{18.0,109.6,-11.7,-.321,-.12}},
                    {@"return",{7.2,-5,-11.7,3.14159,.13}}}){
                    if(!world.valid(pose))throw std::runtime_error("Invalid route lens: "+std::string(key.UTF8String));
                    world.pose=pose;render(key);
                }
                if(NSArray* lift=scene[@"lift"]){
                    double x=[lift[0] doubleValue];
                    NSArray *lobby=scene[@"liftLobby"];
                    double lobbyY=lobby?[lobby[0] doubleValue]:1.4;
                    world.liftZ=0;
                    world.pose={x,lobbyY,0,M_PI,.015};
                    if(!world.callLift(1))throw std::runtime_error("Capture: missing public lift");
                    render(@"liftLanding");
                    for(int i=0;i<138;++i)world.update(1./60,{});
                    render(@"liftOpen");
                    for(int i=0;i<423;++i)world.update(1./60,{});
                    render(@"liftTravel");
                    world.interact();
                    if(world.inLift())throw std::runtime_error("Capture: did not arrive");
                    render(@"liftExit");
                    for(auto& [name,view] : std::vector<std::pair<NSString*,Pose>>{
                        {@"arrivalsStair",{-26.868,-22.5,-18.6,1.57,0.25}},
                        {@"northExit",{-122.4,-11.0,-18.6,0,.1}},
                        {@"roofBearing",{11.76,4.73,0,-2.30,.18}},
                        {@"checkIn",{bank(3)+4.61,20.11,0,-1.23,-.11}},
                        {@"ticketHall",{-1.1,-132,-11.7,1.14,0.085}},
                        {@"gallery",{x,lobby?.85:1.40,-5.,-1.84,.015}},
                        {@"concourse",{23.2,100.45,-11.7,1.79,.13}},
                        {@"dutyFree",{-2.604,60.864,-11.7,-0.85,0.063}},
                        {@"stationGates",{1.2,-140.05,-11.7,-1.05,0.012}},
                        {@"underGlass",{lobby?-15.1:-8.2,-10.6,0,-1.56,.25}},
                        {@"bridgeHall",{-7.2,-19.2,0,0,0}},
                        {@"nearBridge",{7.2,-18.9,-11.7,0,0.16}},
                        {@"bay",{7.2,11.25,0,.08,.27}},
                        {@"bearingDetail",{10.48,2.15,0,-2.26,-.16}}}){
                        if(!world.valid(view))throw std::runtime_error("Invalid walking view: "+std::string(name.UTF8String));
                        world.pose=view;render(name);
                    }
                }
                world.pose={-158.4,88.8,-4.8,0,0};world.interact();
                for(int i=0;i<540;i++)world.update(1./60,{});
                render(@"ride");
                if(wanted){
                    world.pose.yaw=0;world.pose.pitch=-.06;render(@"trainPane");
                    world.pose.yaw=1.025;render(@"trainOblique");
                }
            }else{
                int frames=argc>2?std::clamp(atoi(argv[2]),total,100000):total*36;
                int last=-1;
                double start=CACurrentMediaTime();
                // Cap queued commands to three in addition to the currently encoding frame.
                id<MTLCommandBuffer> pending[3]={nil,nil,nil};
                for(int i=0;i<frames;i++)@autoreleasepool{
                    int idx=i*total/frames;
                    if(idx!=last){world.warp(idx);last=idx;}
                    world.update(1./60.,{.forward=.25,.yaw=6.2831853f*total/frames});
                    [pending[i%3] waitUntilCompleted];
                    pending[i%3]=r.draw(world,tex);
                }
                r.finish();
                printf("Offscreen throughput %.1f fps\n",frames/(CACurrentMediaTime()-start));
                r.report();
            }
            return 0;
        }catch(const std::exception& e){fprintf(stderr,"KIX: %s\n",e.what());return 1;}
    }
}
