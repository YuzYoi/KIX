#pragma once
#import <MetalKit/MetalKit.h>
#include "Pack.hpp"
#include <array>
#include <atomic>
#include <bit>
#include <chrono>
#include <memory>
#include <mutex>
#include <stdexcept>

namespace kix {
// All public methods run on the render thread. Call request() once at the
// start of each frame. Every pass, including mirrors, binds the same snapshot.
// Standard Metal command buffers retain encoded textures through GPU completion.
class Atlas {
public:
    using Mask=uint16_t;
    static constexpr unsigned pageCount=pack::atlasPages;
    static constexpr Mask fullMask=UINT16_MAX;
    static_assert(pageCount==std::bit_width(fullMask));

private:
    using Texture=id<MTLTexture>;
    using Textures=std::array<Texture,pageCount>;
    using Errors=std::array<NSString*,pageCount>;
    using Clock=std::chrono::steady_clock;

    // Full and preview sheets are lossless, page-addressable BGRA8. The
    // upload queue belongs to the atlas, never to the interactive renderer.
    struct Source {
        std::shared_ptr<const Pack> pack;
        id<MTLCommandQueue> queue=nil;
        Texture upload(unsigned i,bool small,NSString** reason,bool (^cancelled)()=nil) const {
            NSString* file=[NSString stringWithFormat:small?@"Signs%u.small.bin":@"Signs%u.bin",i];
            try{
                const char* name=file.UTF8String;
                uint32_t size[2];
                pack->read(name,size,sizeof size);
                size_t w=size[0],h=size[1];
                if(!w||!h||w>4096||h>8192||w*h*4+sizeof size!=pack->size(name))
                    throw std::runtime_error("Invalid artwork dimensions");
                auto device=queue.device;
                auto desc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatBGRA8Unorm
                      width:w height:h mipmapped:YES];
                desc.storageMode=MTLStorageModePrivate;
                desc.usage=MTLTextureUsageShaderRead;
                auto texture=[device newTextureWithDescriptor:desc];
                if(!texture)throw std::runtime_error("Cannot allocate the artwork texture");
                texture.label=file;

                // Fill the next strip while Metal copies the previous one.
                // Bound staging, even if two large sheets open concurrently.
                // The render thread sees only completed, fully mipmapped pages.
                constexpr size_t stripBytes=8u<<20;
                const size_t stride=w*4,rows=std::min(h,stripBytes/stride);
                id<MTLBuffer> staging[2]{};
                id<MTLCommandBuffer> copies[2]{};
                auto finish=[](id<MTLCommandBuffer> cmd){
                    if(!cmd)return;
                    [cmd waitUntilCompleted];
                    if(cmd.status!=MTLCommandBufferStatusCompleted)
                        throw std::runtime_error("Cannot upload artwork");
                };
                for(size_t y=0,slot=0;y<h;y+=rows,slot^=1)@autoreleasepool{
                    if(cancelled&&cancelled()){
                        for(auto cmd:copies)finish(cmd);
                        return nil;
                    }
                    finish(copies[slot]);
                    size_t lines=std::min(h-y,rows),bytes=lines*stride;
                    if(!staging[slot]){
                        staging[slot]=[device newBufferWithLength:bytes options:MTLResourceStorageModeShared];
                        if(!staging[slot])throw std::runtime_error("No texture staging memory");
                    }
                    pack->read(name,staging[slot].contents,bytes,sizeof size+y*stride);
                    auto cmd=[queue commandBuffer];
                    auto blit=[cmd blitCommandEncoder];
                    if(!blit)throw std::runtime_error("Cannot encode artwork upload");
                    [blit copyFromBuffer:staging[slot] sourceOffset:0 sourceBytesPerRow:stride sourceBytesPerImage:bytes
                      sourceSize:MTLSizeMake(w,lines,1) toTexture:texture destinationSlice:0 destinationLevel:0
                      destinationOrigin:MTLOriginMake(0,y,0)];
                    if(y+lines==h&&texture.mipmapLevelCount>1)[blit generateMipmapsForTexture:texture];
                    [blit endEncoding];
                    copies[slot]=cmd;
                    [cmd commit];
                }
                for(auto cmd:copies)finish(cmd);
                return texture;
            }catch(const std::exception& e){
                *reason=[NSString stringWithFormat:@"%@ — %s",file,e.what()];
                return nil;
            }
        }
    };

    struct Mailbox {
        Source source;
        std::mutex mutex;
        std::atomic_bool changed{false},pressure{false};
        NSString* root;
        id<MTLDevice> device;
        Textures ready{};
        Errors errors{};
        Mask mask=1,queued=0,loading=0,urgent=0;
        bool scheduled=false;
    };
    struct View {
        Textures small{},high{};
        Errors errors{};
        Mask current=1,resident=1,failed=0,urgent=0;
        std::array<Clock::time_point,pageCount> keepUntil{};
        std::shared_ptr<Mailbox> jobs;
        dispatch_source_t pressure=nil;
        ~View(){
            if(pressure)dispatch_source_cancel(pressure);
        }
    };
    std::unique_ptr<View> view_;

    static NSString* filename(unsigned i,bool small=false){
        return [NSString stringWithFormat:small?@"Signs%u.small.png":@"Signs%u.png",i];
    }
    static Texture load(MTKTextureLoader* loader,NSString* root,NSString* file,NSString** reason){
        auto url=[NSURL fileURLWithPath:[root stringByAppendingPathComponent:file]];
        NSError *error=nil;
        NSData* png=[NSData dataWithContentsOfURL:url options:NSDataReadingMappedIfSafe error:&error];
        // MTKTextureLoader otherwise encodes an invalid mip blit for a 1x1
        // placeholder. PNG's IHDR stores width and height in big-endian order.
        constexpr uint8_t unit[]={0,0,0,1,0,0,0,1};
        bool single=png.length>=24&&!memcmp(static_cast<const uint8_t*>(png.bytes)+16,unit,sizeof unit);
        Texture texture=png?[loader newTextureWithData:png
            options:@{MTKTextureLoaderOptionSRGB:@NO,MTKTextureLoaderOptionGenerateMipmaps:@(!single),
                      MTKTextureLoaderOptionTextureUsage:@(MTLTextureUsageShaderRead)} error:&error]:nil;
        if(!texture||texture.textureType!=MTLTextureType2D){
            *reason=[NSString stringWithFormat:@"%@ — %@",file,error?error.localizedDescription:@"Invalid atlas"];
            return nil;
        }
        texture.label=file;
        return texture;
    }

    // Coalesce pending masks instead of enqueueing a decode per visit. The
    // serial queue bounds in-flight memory even across rapid scene reopens.
    static void drain(std::weak_ptr<Mailbox> owner){
        // The loader may hold a large upload buffer. Reuse it for adjacent
        // requests, then give it up as soon as the queue is drained.
        MTKTextureLoader* loader=nil;
        for(;;)@autoreleasepool{
            auto box=owner.lock();
            if(!box)return;
            unsigned i;
            {
                std::lock_guard lock(box->mutex);
                if(!box->queued){box->scheduled=false;return;}
                Mask first=box->queued&box->urgent;
                i=std::countr_zero(first?first:box->queued);
                box->loading=Mask(1u<<i);
                box->queued&=~box->loading;
            }
            Source source=box->source;
            if(!source.pack&&!loader)loader=[[MTKTextureLoader alloc] initWithDevice:box->device];
            NSString* root=box->root;
            box.reset(); // An old job cannot keep the atlas alive during I/O.
            NSString* reason=nil;
            // Abandon a superseded upload at the next strip. Metal retains
            // previously committed copies until they finish. If the user comes
            // back during cancellation, a nil result is queued again next frame.
            auto texture=source.pack?source.upload(i,false,&reason,^{
                auto live=owner.lock();
                if(!live)return true;
                std::lock_guard lock(live->mutex);
                return !(live->mask&live->loading);
            }):load(loader,root,filename(i),&reason);
            box=owner.lock();
            if(!box)return;
            std::lock_guard lock(box->mutex);
            if(box->mask&box->loading){
                box->ready[i]=texture;
                box->errors[i]=reason;
                box->changed.store(true,std::memory_order_release);
            }
            box->loading=0;
        }
    }
    static void schedule(std::weak_ptr<Mailbox> owner){
        static dispatch_queue_t queue=dispatch_queue_create("local.starry.kix.atlas",
            dispatch_queue_attr_make_with_qos_class(DISPATCH_QUEUE_SERIAL,QOS_CLASS_USER_INITIATED,0));
        dispatch_async(queue,^{drain(owner);});
    }

    // The final Metal release can unmap tens of MiB. Give up ownership on a
    // utility queue, independent of decoding or the renderer's frame budget.
    static void retire(Texture __strong& page){
        __block Texture retired=page;
        page=nil;
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_UTILITY,0),^{retired=nil;});
    }

    static void releaseUnused(View& v,Clock::time_point now,bool trim){
        Mask inactive=v.resident&~v.current;
        for(unsigned i=1;i<pageCount;i++)if((inactive&(1u<<i))&&(trim||v.keepUntil[i]<=now)){
            retire(v.high[i]);
            v.resident&=~(1u<<i);
        }
    }

public:
    void open(id<MTLDevice> device,NSString* resources,bool eager,std::shared_ptr<const Pack> archive={}){
        if(!device||!resources.length)throw std::runtime_error("Missing atlas device or directory");
        auto next=std::make_unique<View>();
        Source source{archive,archive?[device newCommandQueue]:nil};
        if(archive&&!source.queue)throw std::runtime_error("Cannot create artwork upload queue");
        bool legacy=!archive&&![NSFileManager.defaultManager fileExistsAtPath:
            [resources stringByAppendingPathComponent:filename(0)]];
        // Overlap decoding the shared sheet with the previews. Each loader
        // has its own queue. Never throw through a libdispatch callback.
        Errors errors{};
        std::atomic<unsigned> ticket{0};
        auto decode=[&]{
            MTKTextureLoader* reader=archive?nil:[[MTKTextureLoader alloc] initWithDevice:device];
            for(;;)@autoreleasepool{
                unsigned slot=ticket.fetch_add(1,std::memory_order_relaxed);
                if(slot>=(legacy?1u:pageCount))return;
                bool small=!eager&&slot!=0;
                unsigned i=slot;
                NSString* file=legacy?@"Signs.png":filename(i,small);
                NSString* reason=nil;
                (small?next->small:next->high)[i]=archive?source.upload(i,small,&reason):load(reader,resources,file,&reason);
                errors[slot]=reason;
            }
        };
        if(legacy)decode();
        else dispatch_apply(2,DISPATCH_APPLY_AUTO,^(size_t){decode();});
        for(auto error:errors)if(error)throw std::runtime_error(error.UTF8String);
        if(!legacy&&eager)next->resident=next->current=fullMask;
        if(!legacy&&!eager){
            auto box=next->jobs=std::make_shared<Mailbox>();
            box->source=source;
            box->root=[resources copy];
            box->device=device;
            next->pressure=dispatch_source_create(DISPATCH_SOURCE_TYPE_MEMORYPRESSURE,0,
                DISPATCH_MEMORYPRESSURE_WARN|DISPATCH_MEMORYPRESSURE_CRITICAL,
                dispatch_get_global_queue(QOS_CLASS_UTILITY,0));
            if(next->pressure){
                std::weak_ptr<Mailbox> owner=box;
                dispatch_source_set_event_handler(next->pressure,^{
                    if(auto pending=owner.lock())pending->pressure.store(true,std::memory_order_release);
                });
                dispatch_resume(next->pressure);
            }
        }
        view_=std::move(next);
    }

    void request(Mask mask,Mask urgent=0){
        if(!view_||!view_->jobs)return;
        auto& v=*view_;
        auto& box=*v.jobs;
        mask|=1;
        bool trimNow=box.pressure.exchange(false,std::memory_order_acquire);
        // An approaching user can make a pending page urgent without
        // entering a new region (for example by zooming at a window).
        urgent&=mask;
        bool changed=mask!=v.current || ((urgent^v.urgent)&pending());
        v.urgent=urgent;
        if(!changed&&!box.changed.load(std::memory_order_acquire)){
            if(v.resident&~mask)releaseUnused(v,Clock::now(),trimNow);
            return;
        }
        auto now=Clock::now();
        for(unsigned i=1;i<pageCount;i++)if((v.current&~mask)&(1u<<i))
            v.keepUntil[i]=now+std::chrono::seconds(3);
        v.current=mask;
        releaseUnused(v,now,trimNow);

        bool submit=false;
        {
            // The worker never holds this lock during I/O, decode or mip creation.
            std::lock_guard lock(box.mutex);
            box.mask=mask;
            box.urgent=urgent;
            box.changed.store(false,std::memory_order_relaxed);
            for(unsigned i=1;i<pageCount;i++){
                Mask bit=Mask(1u<<i);
                if(!(bit&mask)){
                    // Leaving and re-entering allows a failed page to retry.
                    v.failed&=~bit;
                    v.errors[i]=nil;
                    if(box.ready[i])retire(box.ready[i]);
                }else if(box.ready[i]){
                    v.high[i]=box.ready[i];
                    v.resident|=bit;
                }else if(box.errors[i]){
                    v.errors[i]=box.errors[i];
                    v.failed|=bit;
                }
                box.ready[i]=nil;
                box.errors[i]=nil;
            }
            box.queued=mask&~(v.resident|box.loading|v.failed);
            if(box.queued&&!box.scheduled)submit=box.scheduled=true;
        }
        if(submit)schedule(v.jobs);
    }

    void bind(id<MTLRenderCommandEncoder> encoder,NSUInteger base) const {
        if(!view_)throw std::runtime_error("Atlas is not open");
        __unsafe_unretained Texture slots[pageCount];
        const auto& v=*view_;
        for(unsigned i=0;i<pageCount;i++)
            slots[i]=v.high[i]?v.high[i]:(v.small[i]?v.small[i]:v.high[0]);
        [encoder setFragmentTextures:slots withRange:NSMakeRange(base,pageCount)];
    }
    void trim(){if(view_&&view_->jobs)releaseUnused(*view_,Clock::now(),true);}
    Mask resident() const {return view_?view_->resident:0;}
    Mask failed() const {return view_?view_->failed:0;}
    Mask pending() const {return view_?view_->current&~(view_->resident|view_->failed):0;}
    NSString* error() const {
        if(!failed())return nil;
        return view_->errors[std::countr_zero(view_->failed)];
    }
    // Allocated texture bytes in the current render snapshot, including previews.
    uint64_t bytes() const {
        uint64_t n=0;
        if(view_)for(unsigned i=0;i<pageCount;i++)
            n+=view_->small[i].allocatedSize+view_->high[i].allocatedSize;
        return n;
    }
};
} // namespace kix
