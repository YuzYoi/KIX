// Offscreen acceptance tool. Compile only through retake.py in its scratch
// bundle. Including the renderer here exposes its internal frame() to this
// translation unit for an exact optical check without an app-only test API.
#import "Renderer/Renderer.mm"

double kixProcessStart; // Normally supplied by the app's main.mm.

namespace {
void saveRegion(id<MTLTexture> texture, int top, int height, NSString *path) {
    const int width = int(texture.width);
    NSBitmapImageRep *rep = [[NSBitmapImageRep alloc] initWithBitmapDataPlanes:nil
        pixelsWide:width pixelsHigh:height bitsPerSample:8 samplesPerPixel:4
        hasAlpha:YES isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace
        bytesPerRow:width*4 bitsPerPixel:32];
    auto bytes = rep.bitmapData;
    if (!bytes) throw std::runtime_error("Missing CPU readback storage");
    [texture getBytes:bytes bytesPerRow:width*4
        fromRegion:MTLRegionMake2D(0,top,width,height) mipmapLevel:0];
    for (int i=0; i<width*height*4; i+=4) {
        std::swap(bytes[i],bytes[i+2]); // BGRA to RGBA. No display adjustment.
        bytes[i+3]=255;
    }
    rep=[rep bitmapImageRepByRetaggingWithColorSpace:NSColorSpace.sRGBColorSpace];
    NSData *png=[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
    if (![png writeToFile:path atomically:YES]) throw std::runtime_error("Cannot write capture");
}
}

int main(int argc,const char **argv) {
    kixProcessStart=CACurrentMediaTime();
    @autoreleasepool {
        try {
            if (argc!=8) throw std::runtime_error("Expected path x y width height top cropHeight");
            const double x=std::stod(argv[2]),y=std::stod(argv[3]);
            const int width=std::stoi(argv[4]),height=std::stoi(argv[5]);
            const int top=std::stoi(argv[6]),crop=std::stoi(argv[7]);
            if (!std::isfinite(x) || !std::isfinite(y) || width<1 || width>4096 ||
                height<1 || height>4096 || crop<1 || crop>height || top<0 || top>height-crop)
                throw std::runtime_error("Invalid camera or crop");
            NSDictionary *scene=loadScene();
            World world(scene);
            world.pose={x,y,0.,0.,0.}; // 4F feet, level +Y. Keep simulation time fixed.
            if (!world.valid(world.pose))
                throw std::runtime_error("Fitted 4F position is not walkable. No camera relocation attempted");
            auto device=MTLCreateSystemDefaultDevice();
            if (!device) throw std::runtime_error("Metal device unavailable");
            Renderer renderer(device,scene);
            renderer.quality=2;
            auto camera=frame(world,width,height,false,renderer.quality);
            const double fx=width/(2.*camera.right.w),fy=height/(2.*camera.up.w);
            if (std::abs(camera.eye.y-1.65)>.0001 || std::abs(fx-fy)>.001)
                throw std::runtime_error("Unexpected eye height or pixel aspect");
            auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                width:width height:height mipmapped:NO];
            desc.storageMode=MTLStorageModeShared;
            desc.usage=MTLTextureUsageRenderTarget;
            auto output=[device newTextureWithDescriptor:desc];
            if (!output) throw std::runtime_error("Metal output texture unavailable");
            constexpr int frames=16;
            for (int i=0;i<frames;++i) @autoreleasepool {
                auto buffer=renderer.draw(world,output);
                [buffer waitUntilCompleted];
                check(buffer.status==MTLCommandBufferStatusCompleted && !buffer.error,buffer.error,
                      "Metal draw did not complete");
            }
            const auto &s=renderer.stats;
            if (s.width!=width || s.height!=height || !s.draws || !s.triangles)
                throw std::runtime_error("Empty or non-native render");
            saveRegion(output,top,crop,@(argv[1]));
            NSDictionary *meta=@{@"device":device.name,@"frames":@(frames),@"valid":@YES,
                @"fx":@(fx),@"fy":@(fy),@"width":@(s.width),@"height":@(s.height),
                @"quality":@(renderer.quality),@"bias":@(renderer.exposureBias),
                @"draws":@(s.draws),@"triangles":@(s.triangles),@"rejected":@(s.rejected)};
            NSData *json=[NSJSONSerialization dataWithJSONObject:meta options:0 error:nullptr];
            if (!json) throw std::runtime_error("Cannot serialize optical metadata");
            printf("RETAKE %s\n",[[NSString alloc] initWithData:json encoding:NSUTF8StringEncoding].UTF8String);
            return 0;
        } catch (const std::exception &e) {
            fprintf(stderr,"KIX retake failed. %s\n",e.what());
            return 1;
        }
    }
}
