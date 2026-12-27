#pragma once

// Shared offscreen fixtures. No dependency on the app bundle or a live window.
#import "Player/Avatar.hpp"
#include "Player/Rig.hpp"
#include "Player/Facing.hpp"
#import <CoreGraphics/CoreGraphics.h>
#import <ImageIO/ImageIO.h>
#include <simd/simd.h>
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdio>
#include <stdexcept>
#include <vector>

namespace {
using Texture=id<MTLTexture>;
using V=simd_float3;
using V4=simd_float4;
using Pose=kix::AvatarPose;
constexpr float H=kix::player::modelHeight,E=kix::player::eyeHeight;
constexpr float cameraScale=H/1.09f;
constexpr float headCentre=H-.5f*kix::player::headHeight;
constexpr float bodyZ=kix::player::modelBodyScaleXYZ[2];
void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
void checkError(NSError* e){if(e)throw std::runtime_error(e.localizedDescription.UTF8String);}

struct View {
    V4 eye, right, up, forward, floor, flags, jitter;
    V4 deck, runwayA, runwayB, site;
};
struct Camera {
    unsigned w=512,h=320;
    float yaw=0, pitch=-.335f, range=1.69f*cameraScale;
    float eye=kix::player::eyeHeight, offset=.060f, aim=.59f*cameraScale, lead=0, zoom=1;
    bool checkHeadShadow=false,prepareShadow=true,studio=false;
    View view(const Pose& p) const {
        float aspect=float(w)/h, t=aspect<1.3f?std::min(.92f,.871f/aspect):.67f;
        t/=zoom;
        float c=std::cos(yaw),s=std::sin(yaw),a=std::sin(pitch),b=std::cos(pitch);
        V forward={s*b,a,-c*b};
        V boom={s*std::cos(pitch-lead),std::sin(pitch-lead),-c*std::cos(pitch-lead)};
        V center={float(p.x),float(p.z),float(-p.y)};
        V origin=p.thirdPerson?center+V{0,aim,0}-boom*range:center+V{s*offset,eye,-c*offset};
        V4 site={};
        if(origin.z>145.f){
            if(origin.x>=416 && origin.x<=896 && origin.z>=816 && origin.z<=1104)
                site={664,964,240,160};
            else if(origin.x>=-56 && origin.x<=124 && origin.z<=284)
                site={36,223,140,102.5f};
            else site={685,490,2320,1460};
        }
        return {simd_make_float4(origin,float(p.time)),{c,0,s,t*aspect},{-s*a,b,c*a,t},
                simd_make_float4(forward,.055f),{center.y,0,1.f/w,1.f/h},{},{},{},{},{},site};
    }
};
V unpack(uint32_t word){
    auto decode=[](uint16_t h){return float(std::bit_cast<_Float16>(h));};
    return {decode((word&2047u)<<4),decode(((word>>11)&2047u)<<4),decode((word>>22)<<5)};
}
// Keep the same film curve as Terminal.metal. Fixed exposure makes indoor
// and sunlit light fixtures comparable, without adaptation or post effects.
uint8_t film(float c){
    float v=c*1.312f*1.30f;
    float x=std::sqrt(std::clamp(v*(1.56f*v+.266f)/(v*(1.56f*v+.972f)+.305f),0.f,1.f));
    x+=1.06f*(x-.464f)*x*(1.f-x);
    return uint8_t(std::lround(std::clamp(x,0.f,1.f)*255));
}
void png(NSString* path,const std::vector<uint8_t>& rgb,unsigned w,unsigned h){
    auto cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    auto bytes=CGDataProviderCreateWithData(nullptr,rgb.data(),rgb.size(),nullptr);
    auto image=CGImageCreate(w,h,8,32,w*4,cs,kCGImageAlphaNoneSkipLast,bytes,nullptr,false,kCGRenderingIntentDefault);
    auto file=CGImageDestinationCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:path],CFSTR("public.png"),1,nullptr);
    check(image && file,"Cannot create avatar preview");
    CGImageDestinationAddImage(file,image,nullptr);
    bool saved=CGImageDestinationFinalize(file);
    CFRelease(file);CGImageRelease(image);CGDataProviderRelease(bytes);CGColorSpaceRelease(cs);
    check(saved,"Cannot write avatar preview");
}
struct Stage {
    id<MTLDevice> d;
    id<MTLCommandQueue> queue;
    kix::Avatar avatar;
    Texture gi, moment, studioGI, studioKey, shadow[2], rooms;
    kix::player::Header header{};
    NSString* output=nil;
    bool ms=false;
    void bindRooms(id<MTLRenderCommandEncoder> enc){
        // Neutral room volumes and a brighter ceiling. The live pass
        // supplies the airport cube array and true per-room boundaries.
        std::array<V4,30> boxes{};
        for(unsigned i=0;i<10;i++){
            boxes[3*i+1]={-1300,-40,-1300,0};
            boxes[3*i+2]={1300,40,1300,0};
        }
        [enc setFragmentBytes:boxes.data() length:sizeof(boxes) atIndex:3];
        [enc setFragmentTexture:rooms atIndex:8];
    }
    Texture texture(MTLPixelFormat format,unsigned w,unsigned h,bool multi=false){
        auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:format width:w height:h mipmapped:NO];
        desc.storageMode=MTLStorageModePrivate;
        desc.usage=MTLTextureUsageRenderTarget|MTLTextureUsageShaderRead;
        if(multi){desc.textureType=MTLTextureType2DMultisample;desc.sampleCount=4;}
        auto t=[d newTextureWithDescriptor:desc];
        check(t!=nil,"Cannot allocate avatar target");
        return t;
    }
    Texture volume(NSString* cooked,NSString* name,std::array<uint8_t,4> uniform){
        unsigned w=cooked?768:1,h=cooked?256:1,n=cooked?44:1;
        NSData* file=nil;
        if(cooked){
            file=[NSData dataWithContentsOfFile:[cooked stringByAppendingPathComponent:name]
                        options:NSDataReadingMappedIfSafe error:nullptr];
            check(file.length==w*h*n*4,"Missing GI or Moment volume");
        }
        auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                        width:w height:h mipmapped:NO];
        desc.textureType=MTLTextureType3D;desc.depth=n;
        desc.storageMode=MTLStorageModeShared;desc.usage=MTLTextureUsageShaderRead;
        auto t=[d newTextureWithDescriptor:desc];
        check(t!=nil,"Cannot allocate avatar light volume");
        [t replaceRegion:MTLRegionMake3D(0,0,0,w,h,n) mipmapLevel:0 slice:0
               withBytes:(file?file.bytes:uniform.data()) bytesPerRow:w*4 bytesPerImage:w*h*4];
        return t;
    }
    // A small artificial awning covers the character only under the local
    // projection. A constant clear depth cannot catch an accidental switch
    // from an Aeroplaza or T2 map to the full-island coordinates.
    Texture awning(id<MTLCommandBuffer> cmd,const View& v,Pose p){
        constexpr unsigned n=64;
        auto shade=texture(MTLPixelFormatDepth32Float,n,n);
        auto src=[d newBufferWithLength:n*n*sizeof(float) options:MTLResourceStorageModeShared];
        check(src!=nil,"Cannot allocate projected shadow fixture");
        double u=.5+.5*(p.x-.51*(p.z+.55)-v.site.x)/v.site.z;
        double w=.5-.5*(-p.y-.32*(p.z+.55)-v.site.y)/v.site.w;
        for(unsigned y=0;y<n;++y)for(unsigned x=0;x<n;++x){
            bool covered=std::abs(x+.5-n*u)<2. && std::abs(y+.5-n*w)<2.;
            static_cast<float*>(src.contents)[y*n+x]=covered?0.f:1.f;
        }
        auto blit=[cmd blitCommandEncoder];
        [blit copyFromBuffer:src sourceOffset:0 sourceBytesPerRow:n*sizeof(float)
              sourceBytesPerImage:n*n*sizeof(float) sourceSize:MTLSizeMake(n,n,1)
              toTexture:shade destinationSlice:0 destinationLevel:0 destinationOrigin:MTLOriginMake(0,0,0)];
        [blit endEncoding];
        return shade;
    }
    void setup(NSString* shader,NSString* mesh,NSString* cooked,NSString* folder){
        d=MTLCreateSystemDefaultDevice();
        check(d!=nil,"No Metal device for avatar regression");
        output=folder;
        if(folder)check([NSFileManager.defaultManager createDirectoryAtPath:folder
            withIntermediateDirectories:YES attributes:nil error:nullptr],"Cannot make preview directory");
        queue=[d newCommandQueue];
        ms=[d supportsTextureSampleCount:4];
        avatar.load(d,ms?4:1,shader,mesh);
        auto data=[NSData dataWithContentsOfFile:mesh options:NSDataReadingMappedIfSafe error:nullptr];
        [data getBytes:&header length:sizeof(header)];
        gi=volume(cooked,@"GI.bin",{83,82,80,90});
        moment=volume(cooked,@"Moment.bin",{146,167,121,143});
        studioGI=volume(nil,nil,{93,90,95,81});
        studioKey=volume(nil,nil,{161,150,98,131});
        auto cube=[MTLTextureDescriptor textureCubeDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                                        size:1 mipmapped:NO];
        cube.textureType=MTLTextureTypeCubeArray;
        cube.arrayLength=10;
        cube.storageMode=MTLStorageModeShared;
        cube.usage=MTLTextureUsageShaderRead;
        rooms=[d newTextureWithDescriptor:cube];
        check(rooms!=nil,"Cannot allocate room fixture");
        for(int i=0;i<60;i++){
            uint8_t y=i%6==2?168:i%6==3?42:84;
            uint8_t pixel[]={y,y,uint8_t(y+8),255};
            [rooms replaceRegion:MTLRegionMake2D(0,0,1,1) mipmapLevel:0 slice:i
                       withBytes:pixel bytesPerRow:4 bytesPerImage:4];
        }
        auto cmd=[queue commandBuffer];
        for(int i=0;i<2;++i){
            shadow[i]=texture(MTLPixelFormatDepth32Float,8,8);
            auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
            pass.depthAttachment.texture=shadow[i];
            pass.depthAttachment.clearDepth=i;
            pass.depthAttachment.loadAction=MTLLoadActionClear;
            pass.depthAttachment.storeAction=MTLStoreActionStore;
            [[cmd renderCommandEncoderWithDescriptor:pass] endEncoding];
        }
        [cmd commit];[cmd waitUntilCompleted];checkError(cmd.error);
        fprintf(stderr,"%s, %s GI, %s\n",d.name.UTF8String,cooked?"cooked":"uniform",ms?"1x + 4x":"1x");
    }

    struct Frame {
        kix::Avatar::Counts counts;
        id<MTLBuffer> rgb, z, code;
        V background;
        View view;
        double milliseconds;
    };
    Frame render(Pose p,Camera camera,bool multi,bool sun=false,uint8_t behind=0,bool blocked=false){
        if(!p.thirdPerson)p.pitch=camera.pitch;
        auto view=camera.view(p);
        auto cmd=[queue commandBuffer];
        auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
        const unsigned w=camera.w,h=camera.h;
        auto set=[&](MTLRenderPassAttachmentDescriptor* a,MTLPixelFormat format){
            auto resolved=texture(format,w,h);
            a.loadAction=MTLLoadActionClear;
            if(multi){
                a.texture=texture(format,w,h,true);
                a.resolveTexture=resolved;
                a.storeAction=MTLStoreActionMultisampleResolve;
            }else{
                a.texture=resolved;
                a.storeAction=MTLStoreActionStore;
            }
            return resolved;
        };
        auto color=set(pass.colorAttachments[0],MTLPixelFormatRG11B10Float);
        // A separate flat, neutral sweep only for sheet comparisons.
        // Values are representable in the scene's RG11B10F target.
        V background=camera.studio?V{1.75f,1.40625f,2.375f}:V{.25f,.25f,.25f};
        pass.colorAttachments[0].clearColor=MTLClearColorMake(background.x,background.y,background.z,1);
        auto depth=set(pass.depthAttachment,MTLPixelFormatDepth32Float);
        pass.depthAttachment.clearDepth=blocked?1:0;
        Texture tag=nil;
        if(multi){
            tag=set(pass.colorAttachments[1],MTLPixelFormatR8Unorm);
            pass.colorAttachments[1].clearColor=MTLClearColorMake(behind/255.,0,0,0);
            pass.depthAttachment.depthResolveFilter=MTLMultisampleDepthResolveFilterMax;
        }
        bool local=view.site.z>0 && view.site.z<1000;
        Texture shade=local && !sun?awning(cmd,view,p):shadow[sun];
        if(camera.prepareShadow)avatar.prepare(cmd,p);
        auto enc=[cmd renderCommandEncoderWithDescriptor:pass];
        bindRooms(enc);
        [enc setVertexBytes:&view length:sizeof(view) atIndex:1];
        [enc setFragmentBytes:&view length:sizeof(view) atIndex:1];
        [enc setFragmentTexture:shade atIndex:1];
        [enc setFragmentTexture:shadow[sun||local] atIndex:6];
        // Known left-front illumination isolates the material response
        // from the spatially varying hall probes. The shader is identical.
        Texture ambient=camera.studio?studioGI:gi;
        Texture direction=camera.studio?studioKey:moment;
        [enc setFragmentTexture:ambient atIndex:3];
        [enc setFragmentTexture:direction atIndex:9];
        auto counts=avatar.draw(enc,p,multi);
        [enc endEncoding];
        auto copy=[cmd blitCommandEncoder];
        auto read=[&](Texture t,unsigned bytes){
            NSUInteger pitch=(w*bytes+255)&~255u;
            auto buffer=[d newBufferWithLength:pitch*h options:MTLResourceStorageModeShared];
            check(buffer!=nil,"Cannot allocate avatar staging buffer");
            [copy copyFromTexture:t sourceSlice:0 sourceLevel:0 sourceOrigin:MTLOriginMake(0,0,0)
                 sourceSize:MTLSizeMake(w,h,1) toBuffer:buffer destinationOffset:0
                 destinationBytesPerRow:pitch destinationBytesPerImage:h*pitch];
            return buffer;
        };
        auto rgb=read(color,4),z=read(depth,4);
        auto code=multi?read(tag,1):nil;
        [copy endEncoding];
        [cmd commit];[cmd waitUntilCompleted];checkError(cmd.error);
        return {counts,rgb,z,code,background,view,1000.*(cmd.GPUEndTime-cmd.GPUStartTime)};
    }
};
} // namespace
