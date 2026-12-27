// xcrun clang++ -std=c++20 -O3 -fobjc-arc -I Source Tests/Atlas.mm -framework Foundation \
//     -framework Metal -framework MetalKit -framework CoreGraphics -framework ImageIO -lcompression -o build/atlas-tests
// Run without arguments for generated fixtures or pass a cooked split-atlas directory.
#include "Renderer/Atlas.hpp"
#import <CoreGraphics/CoreGraphics.h>
#import <ImageIO/ImageIO.h>
#include <mach/mach.h>
#include <sys/resource.h>
#include <algorithm>
#include <cstdio>
#include <random>
#include <string>
#include <thread>
#include <vector>

namespace {
using namespace std::chrono_literals;
using Clock=std::chrono::steady_clock;
using Bytes=std::vector<uint8_t>;
using Texture=id<MTLTexture>;
using Mask=kix::Atlas::Mask;
constexpr unsigned pages=kix::Atlas::pageCount;
constexpr Mask all=kix::Atlas::fullMask;
static_assert(pages==16&&all==0xffff);
using Slots=std::array<Texture,pages>;
constexpr unsigned width=32*pages,height=18;
void check(bool ok,const char* reason){if(!ok)throw std::runtime_error(reason);}
double ms(Clock::time_point start){
    return std::chrono::duration<double,std::milli>(Clock::now()-start).count();
}
double mib(uint64_t n){return double(n)/(1024*1024);}
double cpu(){
    rusage usage{};
    check(!getrusage(RUSAGE_SELF,&usage),"Cannot query process CPU");
    return 1000.*(usage.ru_utime.tv_sec+usage.ru_stime.tv_sec)+
           0.001*(usage.ru_utime.tv_usec+usage.ru_stime.tv_usec);
}
void footprint(){
    task_vm_info_data_t vm{};
    mach_msg_type_number_t count=TASK_VM_INFO_COUNT;
    if(task_info(mach_task_self(),TASK_VM_INFO,(task_info_t)&vm,&count)==KERN_SUCCESS)
        printf("Physical footprint now %.2f MiB, peak %.2f MiB\n",mib(vm.phys_footprint),
               mib(vm.ledger_phys_footprint_peak));
}

struct Fixtures {
    NSString* root;
    Fixtures(){
        root=[NSTemporaryDirectory() stringByAppendingPathComponent:NSUUID.UUID.UUIDString];
        check([NSFileManager.defaultManager createDirectoryAtPath:root
            withIntermediateDirectories:NO attributes:nil error:nullptr],"Cannot create test directory");
    }
    ~Fixtures(){[NSFileManager.defaultManager removeItemAtPath:root error:nullptr];}
    NSString* path(NSString* name){return [root stringByAppendingPathComponent:name];}
    void png(unsigned page,bool small){
        const unsigned w=(page==7?4:512+page*32)/(small?4:1);
        const unsigned h=(page==7?4:256+page*16)/(small?4:1);
        Bytes pixels(w*h*4);
        for(unsigned y=0;y<h;y++)for(unsigned x=0;x<w;x++){
            auto p=&pixels[(y*w+x)*4];
            p[0]=uint8_t(19+page*19+((x^y)&63));
            p[1]=uint8_t(30+150*small+((x/4+y/3)&63));
            p[2]=uint8_t(x*13+y*11+page*5);
            p[3]=255;
        }
        auto color=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        auto provider=CGDataProviderCreateWithData(nullptr,pixels.data(),pixels.size(),nullptr);
        auto img=CGImageCreate(w,h,8,32,w*4,color,kCGImageAlphaLast,provider,nullptr,false,kCGRenderingIntentDefault);
        auto file=[NSString stringWithFormat:small?@"Signs%u.small.png":@"Signs%u.png",page];
        auto url=[NSURL fileURLWithPath:path(file)];
        auto out=CGImageDestinationCreateWithURL((__bridge CFURLRef)url,CFSTR("public.png"),1,nullptr);
        check(img&&out,"Cannot create atlas fixture");
        CGImageDestinationAddImage(out,img,nullptr);
        bool ok=CGImageDestinationFinalize(out);
        CFRelease(out);CGImageRelease(img);CGDataProviderRelease(provider);CGColorSpaceRelease(color);
        check(ok,"Cannot save fixture");
    }
    void move(NSString* a,NSString* b){
        check([NSFileManager.defaultManager moveItemAtPath:path(a) toPath:path(b) error:nullptr],
              "Cannot update atlas fixture");
    }
};

struct Renderer {
    id<MTLDevice> device;
    id<MTLCommandQueue> queue;
    id<MTLRenderPipelineState> pipeline;
    Texture target;
    std::vector<double> bindTimes;
    Renderer(id<MTLDevice> d):device(d){
        const char* code=R"MSL(
            #include <metal_stdlib>
            using namespace metal;
            vertex float4 vert(uint i [[vertex_id]]){
                return float4(float2((i<<1)&2,i&2)*2.f-1.f,0,1);
            }
            fragment half4 probe(float4 p [[position]],array<texture2d<half>,16> pages [[texture(14)]]){
                uint page=uint(p.x)&15u, y=uint(p.y);
                texture2d<half> t=pages[page];
                uint w=t.get_width(),h=t.get_height(),m=t.get_num_mip_levels();
                if(y==0)return half4(w%256u,w/256u,h%256u,h/256u)/255.h;
                if(y==1)return half4(half(m)/255.h,0,0,1);
                // Fourteen levels cover 8192 px. Use the two remaining rows
                // for exact edge texels and both sides of each 8 MiB upload.
                if(y>=16){
                    uint k=uint(p.x)/16u, rows=(8u<<20)/(4u*w);
                    uint line=y==16?((k&1u)?h-1u:0u):min(h-1u,(k/2u+1u)*rows-(k&1u));
                    return t.read(uint2(k*(w-1u)/31u,line));
                }
                constexpr sampler s(coord::normalized,filter::linear,mip_filter::linear,max_anisotropy(4));
                float2 uv=fract(float2(float(uint(p.x)/16u)*.03125f+.013f,p.x*.0719f+.019f));
                return t.sample(s,uv,level(float(min(y-2,m-1))));
            })MSL";
        NSError* err=nil;
        auto lib=[device newLibraryWithSource:@(code) options:nil error:&err];
        if(!lib)throw std::runtime_error(err.localizedDescription.UTF8String);
        auto desc=[MTLRenderPipelineDescriptor new];
        desc.vertexFunction=[lib newFunctionWithName:@"vert"];
        desc.fragmentFunction=[lib newFunctionWithName:@"probe"];
        desc.colorAttachments[0].pixelFormat=MTLPixelFormatRGBA8Unorm;
        pipeline=[device newRenderPipelineStateWithDescriptor:desc error:&err];
        if(!pipeline)throw std::runtime_error(err.localizedDescription.UTF8String);
        queue=[device newCommandQueue];
        auto td=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                      width:width height:height mipmapped:NO];
        td.usage=MTLTextureUsageRenderTarget;td.storageMode=MTLStorageModeShared;
        target=[device newTextureWithDescriptor:td];
        check(target&&queue,"No sampling target");
    }
    Bytes draw(kix::Atlas* atlas,const Slots* ref=nullptr,bool dropBeforeCommit=false){
        @autoreleasepool{
            auto cmd=[queue commandBuffer];
            auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
            pass.colorAttachments[0].texture=target;
            pass.colorAttachments[0].storeAction=MTLStoreActionStore;
            auto enc=[cmd renderCommandEncoderWithDescriptor:pass];
            [enc setRenderPipelineState:pipeline];
            if(atlas){
                auto t=Clock::now();
                atlas->bind(enc,14);
                bindTimes.push_back(ms(t)*1e3);
            }else for(unsigned i=0;i<pages;i++)[enc setFragmentTexture:(*ref)[i] atIndex:14+i];
            [enc drawPrimitives:MTLPrimitiveTypeTriangle vertexStart:0 vertexCount:3];
            [enc endEncoding];
            if(dropBeforeCommit)*atlas=kix::Atlas{};
            [cmd commit];[cmd waitUntilCompleted];
            if(cmd.error)throw std::runtime_error(cmd.error.localizedDescription.UTF8String);
            Bytes result(width*height*4);
            [target getBytes:result.data() bytesPerRow:width*4 fromRegion:MTLRegionMake2D(0,0,width,height)
                 mipmapLevel:0];
            return result;
        }
    }
    Bytes reference(NSString* root,Mask high,bool legacy=false){
        @autoreleasepool{
            auto loader=[[MTKTextureLoader alloc]initWithDevice:device];
            Slots list{};
            for(unsigned i=0;i<pages;i++){
                if(legacy&&i){list[i]=list[0];continue;}
                auto file=legacy?@"Signs.png":[NSString stringWithFormat:high&(1u<<i)?
                    @"Signs%u.png":@"Signs%u.small.png",i];
                auto url=[NSURL fileURLWithPath:[root stringByAppendingPathComponent:file]];
                auto source=CGImageSourceCreateWithURL((__bridge CFURLRef)url,nullptr);
                check(source,"Cannot read independent PNG reference");
                NSDictionary* info=CFBridgingRelease(CGImageSourceCopyPropertiesAtIndex(source,0,nullptr));
                CFRelease(source);
                bool mips=[info[(__bridge NSString*)kCGImagePropertyPixelWidth] unsignedIntValue]>1||
                          [info[(__bridge NSString*)kCGImagePropertyPixelHeight] unsignedIntValue]>1;
                list[i]=[loader newTextureWithContentsOfURL:url options:@{MTKTextureLoaderOptionSRGB:@NO,
                    MTKTextureLoaderOptionGenerateMipmaps:@(mips),
                    MTKTextureLoaderOptionTextureUsage:@(MTLTextureUsageShaderRead)} error:nullptr];
                check(list[i],"Independent reference texture missing");
            }
            return draw(nullptr,&list);
        }
    }
};

void settle(kix::Atlas& atlas,Mask mask){
    auto start=Clock::now();
    do{
        atlas.request(mask);
        if(!atlas.pending())return;
        std::this_thread::sleep_for(500us);
    }while(ms(start)<8000);
    throw std::runtime_error("Atlas did not settle");
}

// A bad final strip must leave the preview visible even when earlier strips
// were already copied to Metal. Build a small standalone v4 fixture using
// raw pages so this test needs neither the cook pipeline nor a second binary.
void packedFaults(Renderer& renderer){
    namespace p=kix::pack;
    Fixtures f;
    auto path=f.path(@"KIX.pack");
    p::Header h{};
    memcpy(h.signature,p::magic,sizeof p::magic);
    h.stride=p::pageSize;
    constexpr size_t start=p::firstRegional-pages;
    constexpr uint32_t largeWidth=1024,largeHeight=4353;
    size_t bytes=0,blocks=0;
    for(size_t i=0;i<p::count;i++){
        h.sizes[i]=i<start?1:(i==p::count-1?8+largeWidth*largeHeight*4:12);
        bytes+=h.sizes[i];
        blocks+=p::pages(h.sizes[i]);
    }
    const size_t prefix=sizeof h+blocks*sizeof(p::Page);
    auto data=[NSMutableData dataWithLength:prefix+bytes];
    auto raw=static_cast<uint8_t*>(data.mutableBytes);
    size_t cursor=prefix,directory=sizeof h;
    for(size_t i=0;i<p::count;i++){
        if(i>=start){
            uint32_t width=i==p::count-1?largeWidth:(i==p::count-2?4097:1);
            uint32_t height=i==p::count-1?largeHeight:1;
            memcpy(raw+cursor,&width,4);memcpy(raw+cursor+4,&height,4);
            memset(raw+cursor+8,int(4*i),h.sizes[i]-8);
        }
        for(size_t n=h.sizes[i];n;){
            auto size=std::min(n,p::pageSize);
            auto crc=p::crc(raw+cursor,size);
            p::Page page{uint32_t(size),crc,crc};
            memcpy(raw+directory,&page,sizeof page);
            directory+=sizeof page;
            n-=size;cursor+=size;
        }
    }
    memcpy(raw,&h,sizeof h);
    auto skip=offsetof(p::Header,sizes);
    h.checksum=p::crc(raw+skip,prefix-skip);
    memcpy(raw,&h,sizeof h);
    raw[cursor-1]^=1;
    check([data writeToFile:path atomically:YES],"Cannot create damaged atlas fixture");
    kix::Atlas atlas;
    auto pack=std::make_shared<kix::Pack>(path);
    atlas.open(renderer.device,f.root,false,pack);
    auto preview=renderer.draw(&atlas);
    settle(atlas,0x8000);
    check(atlas.failed()==0x8000&&[atlas.error() containsString:@"Signs15.bin"]&&
          [atlas.error() containsString:@"page"]&&
          renderer.draw(&atlas)==preview,"Partial upload displaced a valid preview");
    settle(atlas,0x4100);
    check(atlas.failed()==0x4000&&atlas.resident()==0x0101&&
          [atlas.error() containsString:@"Signs14.bin"]&&[atlas.error() containsString:@"dimensions"],
          "Broken dimensions blocked an unrelated sheet");
    auto mixed=renderer.draw(&atlas);
    check(mixed!=preview,"Valid high sheet not published");
    bool rejected=false;
    try{atlas.open(renderer.device,f.root,true,pack);}catch(const std::runtime_error&){rejected=true;}
    check(rejected&&renderer.draw(&atlas)==mixed,"Failed eager reload displaced an active atlas");
    puts("Packed 1x1 fallback, invalid dimensions, late strip failure and atomic reopen passed");
}

void faults(Renderer& renderer){
    Fixtures f;
    for(unsigned i=0;i<pages;i++){f.png(i,false);if(i)f.png(i,true);}
    auto device=renderer.device;
    kix::Atlas atlas;
    atlas.open(device,f.root,false);
    auto preview=renderer.reference(f.root,1);
    check(renderer.draw(&atlas)==preview,"Initial preview mismatch");
    f.move(@"Signs15.png",@"hidden.png");
    bool rejected=false;
    try{atlas.open(device,f.root,true);}catch(const std::runtime_error&){rejected=true;}
    check(rejected&&renderer.draw(&atlas)==preview,"Failed reopen destroyed a valid atlas");
    settle(atlas,0x8000);
    check(atlas.failed()==0x8000&&[atlas.error() containsString:@"Signs15.png"]&&
          renderer.draw(&atlas)==preview,"Missing high page lost its fallback or diagnostic");
    check([[NSData dataWithBytes:"bad" length:3] writeToFile:f.path(@"Signs15.png") atomically:YES],
          "Cannot corrupt page for retry test");
    atlas.request(0);settle(atlas,0x8000);
    check(atlas.failed()==0x8000&&renderer.draw(&atlas)==preview,"Damaged PNG lost its fallback");
    f.move(@"Signs15.png",@"damaged.png");
    f.move(@"hidden.png",@"Signs15.png");
    atlas.request(0);settle(atlas,0x8000);
    check(atlas.resident()==0x8001&&!atlas.error(),"Re-entry did not retry failed page");
    check(renderer.draw(&atlas)==renderer.reference(f.root,0x8001),"Mixed mip or slot mismatch");
    atlas.request(0x02);
    check(!atlas.failed()&&atlas.pending()==2,"Queued page mask mismatch");
    atlas.trim();
    check(atlas.resident()==1,"trim retained inactive texture");
    std::this_thread::sleep_for(20ms);
    check(renderer.draw(&atlas)==preview&&atlas.pending()==2,
          "Asynchronous worker changed an in-flight render snapshot");
    settle(atlas,0x02);
    atlas.trim();
    check(atlas.resident()==3,"trim dropped active page");
    f.move(@"Signs12.small.png",@"missing.png");
    rejected=false;
    try{atlas.open(device,f.root,false);}catch(const std::runtime_error&){rejected=true;}
    check(rejected&&atlas.resident()==3,"Missing preview left an incomplete atlas");
    f.move(@"missing.png",@"Signs12.small.png");
    f.move(@"Signs0.png",@"Signs.png");
    atlas.open(device,f.root,false);
    auto legacy=renderer.reference(f.root,1,true);
    atlas.request(all);atlas.trim();
    check(atlas.resident()==1&&!atlas.pending()&&renderer.draw(&atlas,nullptr,true)==legacy,
          "Legacy texture or command-buffer retention failed");
    f.move(@"Signs.png",@"Signs0.png");
    for(int round=0;round<32;round++)@autoreleasepool{
        kix::Atlas old;
        old.open(device,f.root,false);
        old.request(all);
        if(round%3==0)std::this_thread::sleep_for(150us);
    }
    atlas.open(device,f.root,false);
    settle(atlas,0x8000);
    check(atlas.resident()==0x8001&&!atlas.failed(),"Old jobs contaminated a new atlas");
    puts("Fallback, missing page, retry, pressure trim, legacy and 32 in-flight destructions passed");
}

void times(const char* label,std::vector<double>& samples){
    std::sort(samples.begin(),samples.end());
    auto at=[&](double f){return samples[size_t((samples.size()-1)*f)];};
    printf("%s %zu calls, microseconds p50 %.3f, p95 %.3f, p99 %.3f, max %.3f\n",
           label,samples.size(),at(.50),at(.95),at(.99),samples.back());
}

void compareSlots(const Bytes& result,Mask live,const Bytes& high,const Bytes& preview,unsigned step){
    for(size_t j=0;j<result.size();j++){
        bool hd=live&(1u<<((j/4)%pages));
        if(result[j]!=(hd?high[j]:preview[j]))
            throw std::runtime_error("Mixed page mismatch at replay "+std::to_string(step));
    }
}

void walk(Renderer& renderer,kix::Atlas& atlas,const Bytes& high,const Bytes& preview){
    // Follow the split from cook.sign_page. Force pressure at every boundary.
    constexpr auto visit=[](std::initializer_list<unsigned> banks){
        Mask mask=1;
        for(auto page:banks)mask|=1u<<page;
        return mask;
    };
    constexpr Mask route[]={
        visit({1}),visit({1,2}),visit({2}),visit({2,3,12}),visit({3,12}), // station to desks
        visit({3,4}),visit({4}),visit({4,11}),visit({4,5,11,15}),visit({4,5,15}),
        visit({5,14,15}),visit({5,15}),visit({6,15}),visit({6,13,15}),  // gates to domestic
        visit({9,15}),visit({8,9}),visit({7,8}),visit({2,7}),visit({2}), // arrival and reclaim
        visit({10}),visit({10,13}),visit({14,15}),visit({1}),visit({5,14,15}),visit({1})};
    std::vector<double> trimTimes,latencies;
    unsigned step=0;
    for(Mask mask:route)@autoreleasepool{
        auto start=Clock::now();
        atlas.request(mask);
        auto beforeTrim=Clock::now();
        atlas.trim();
        trimTimes.push_back(ms(beforeTrim)*1e3);
        check(!(atlas.resident()&~mask),"Trim kept an unrequested page");
        compareSlots(renderer.draw(&atlas),atlas.resident(),high,preview,step);
        settle(atlas,mask);
        latencies.push_back(ms(start));
        check(atlas.resident()==mask&&!atlas.failed(),"Walk did not settle on the selected pages");
        compareSlots(renderer.draw(&atlas),mask,high,preview,step++);
    }
    times("pressure trim",trimTimes);
    std::sort(latencies.begin(),latencies.end());
    printf("Walk %u stops including preview readback, HD ready p50 %.2f ms, max %.2f ms\n",
           step,latencies[latencies.size()/2],latencies.back());
}

void run(Renderer& renderer,NSString* root,std::shared_ptr<const kix::Pack> archive={}){
    kix::Atlas atlas;
    double cpuStart=cpu();
    auto start=Clock::now();
    atlas.open(renderer.device,root,false,archive);
    double open=ms(start);
    double openCPU=cpu()-cpuStart;
    auto base=atlas.bytes();
    check(atlas.resident()==1&&!atlas.pending(),"Unexpected initial residency");
    auto preview=renderer.draw(&atlas);
    const uint64_t initial=renderer.device.currentAllocatedSize;
    printf("Preview %.2f MiB, open %.2f ms, process CPU %.2f ms\n",mib(base),open,openCPU);
    footprint();
    start=Clock::now();
    settle(atlas,0x02);
    printf("Station HD in %.2f ms, now %.2f MiB\n",ms(start),mib(atlas.bytes()));
    check(atlas.resident()==3&&!atlas.failed(),"Station HD unavailable");
    atlas.request(all);
    atlas.request(0x8000);
    atlas.trim();
    settle(atlas,0x8000);atlas.trim();
    check(atlas.resident()==0x8001&&!atlas.failed(),"Rapid warp retained superseded pages");
    start=Clock::now();
    settle(atlas,all&~1u);
    auto full=atlas.bytes();
    check(atlas.resident()==all&&!atlas.failed()&&full>base,"Full load unavailable");
    printf("Remaining HD in %.2f ms, preview + all HD %.2f MiB\n",ms(start),mib(full));
    auto high=renderer.draw(&atlas);
    const uint64_t loaded=renderer.device.currentAllocatedSize;
    footprint();

    atlas.request(0);atlas.request(all);
    check(!atlas.pending()&&atlas.resident()==all,"Immediate return reloaded HD");
    start=Clock::now();
    double evict=0;
    do {
        auto before=Clock::now();
        atlas.request(0x02);
        evict=ms(before);
        if(atlas.resident()!=all)break;
        std::this_thread::sleep_for(5ms);
    }while(ms(start)<5000);
    double release=ms(start);
    check(atlas.resident()==3&&release>=2990,"Timed release did not preserve active page");
    atlas.request(0);atlas.trim();
    check(atlas.resident()==1&&atlas.bytes()==base,"Inactive atlas memory retained");
    printf("Release %.1f ms (request %.3f ms), trimmed to %.2f MiB\n",release,evict,mib(atlas.bytes()));
    start=Clock::now();
    while(renderer.device.currentAllocatedSize>initial+1024*1024&&ms(start)<2000)
        std::this_thread::sleep_for(250us);
    const uint64_t freed=renderer.device.currentAllocatedSize;
    printf("Metal allocations %.2f -> %.2f -> %.2f MiB, asynchronous release %.2f ms\n",
           mib(initial),mib(loaded),mib(freed),ms(start));
    check(freed<=initial+1024*1024,"Metal allocations failed to return to preview budget");
    footprint();
    walk(renderer,atlas,high,preview);

    // Replay changes of mind between and during decodes. Every sampled slot
    // must exactly match either its preview or its own complete HD mip chain.
    std::mt19937 random(19641216);
    std::vector<double> requests;
    for(int i=0;i<10000;i++){
        auto mask=Mask(random());
        start=Clock::now();
        atlas.request(mask,Mask(random()));
        if(i%7==0)atlas.request(mask,atlas.pending());
        requests.push_back(ms(start)*1e3);
        if(i%5==0)atlas.trim();
        Mask live=atlas.resident();
        check((live&1)&&!(live&atlas.pending())&&!atlas.failed(),"Inconsistent mask");
        check((mask&~live)==atlas.pending(),"Missing request");
        if(i%127==0)compareSlots(renderer.draw(&atlas),live,high,preview,i);
    }
    settle(atlas,0x8424);
    atlas.trim();
    check(atlas.resident()==0x8425&&!atlas.failed(),"Last request lost under churn");
    times("request",requests);
    times("bind",renderer.bindTimes);
    footprint();
    atlas=kix::Atlas{};
    cpuStart=cpu();
    start=Clock::now();
    atlas.open(renderer.device,root,true,archive);
    printf("Eager %.2f MiB, open %.2f ms, process CPU %.2f ms\n",mib(atlas.bytes()),ms(start),cpu()-cpuStart);
    atlas.request(0);atlas.trim();
    check(atlas.resident()==all&&!atlas.pending()&&renderer.draw(&atlas)==high,"Eager mismatch");
    atlas=kix::Atlas{};
    check(renderer.reference(root,1)==preview&&renderer.reference(root,all)==high,
          "Absolute MSL colour, size or mip mismatch");
    puts("Sixteen-slot Metal readback, all tested mips and 10,000 requests passed");
}
} // namespace

int main(int argc,char**argv){
    @autoreleasepool{
        try {
            check(argc<=3,"Usage: atlas-tests [split atlas directory [KIX.pack]]");
            auto device=MTLCreateSystemDefaultDevice();
            check(device,"Metal unavailable");
            Renderer renderer(device);
            if(argc==3)run(renderer,@(argv[1]),std::make_shared<kix::Pack>(@(argv[2])));
            else if(argc==2)run(renderer,@(argv[1]));
            else {
                Fixtures f;
                for(unsigned i=0;i<pages;i++){f.png(i,false);if(i)f.png(i,true);}
                run(renderer,f.root);
                faults(renderer);
                packedFaults(renderer);
            }
            return 0;
        }catch(const std::exception& e){
            fprintf(stderr,"atlas-tests: %s\n",e.what());
            return 1;
        }
    }
}
