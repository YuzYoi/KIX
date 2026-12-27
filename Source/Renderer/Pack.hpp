#pragma once
// KIX.pack is a little-endian, immutable macOS bundle resource. One directory
// is resident. Each independently checksummed page can be decoded directly into
// the caller's upload buffer without materializing any of its neighbours.
#import <Foundation/Foundation.h>
#include <compression.h>
#include <dispatch/dispatch.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <unistd.h>
#include <algorithm>
#include <array>
#include <atomic>
#include <bit>
#include <cstring>
#include <memory>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>
#if defined(__arm64__)
#include <arm_acle.h>
#include <arm_neon.h>
#endif

namespace kix {
namespace pack {
using Byte = uint8_t;
enum class Filter { none, stride24, rgba, green };
struct Resource { const char *name; Filter filter; };
// This is the entire runtime binary manifest, in disk order. Changing this
// order or a predictor requires a format version bump. Never include bake inputs.
inline constexpr Resource resources[] = {
    {"KIX.mesh",Filter::stride24}, {"Edges.bin",Filter::none},
    {"AO.bin",Filter::none},       {"GI.bin",Filter::green},
    {"Moment.bin",Filter::rgba},   {"Ground.bin",Filter::rgba},
    {"Sun.bin",Filter::none},      {"Canopy.bin",Filter::rgba},
    {"Materials.bin",Filter::rgba},{"PanelUV.bin",Filter::stride24},
    {"Panels.bin",Filter::green},  {"Apron.bin",Filter::none},
    // BGRA8, packed independently. Startup stops before the first regional HD sheet.
    {"Signs0.bin",Filter::none}, {"Signs1.small.bin",Filter::none},
    {"Signs2.small.bin",Filter::none}, {"Signs3.small.bin",Filter::none},
    {"Signs4.small.bin",Filter::none}, {"Signs5.small.bin",Filter::none},
    {"Signs6.small.bin",Filter::none}, {"Signs7.small.bin",Filter::none},
    {"Signs8.small.bin",Filter::none}, {"Signs9.small.bin",Filter::none},
    {"Signs10.small.bin",Filter::none},{"Signs11.small.bin",Filter::none},
    {"Signs12.small.bin",Filter::none},{"Signs13.small.bin",Filter::none},
    {"Signs14.small.bin",Filter::none},{"Signs15.small.bin",Filter::none},
    {"Signs1.bin",Filter::none}, {"Signs2.bin",Filter::none},
    {"Signs3.bin",Filter::none}, {"Signs4.bin",Filter::none},
    {"Signs5.bin",Filter::none}, {"Signs6.bin",Filter::none},
    {"Signs7.bin",Filter::none}, {"Signs8.bin",Filter::none},
    {"Signs9.bin",Filter::none}, {"Signs10.bin",Filter::none},
    {"Signs11.bin",Filter::none},{"Signs12.bin",Filter::none},
    {"Signs13.bin",Filter::none},{"Signs14.bin",Filter::none},
    {"Signs15.bin",Filter::none}
};
constexpr unsigned atlasPages=16;
constexpr size_t count=std::size(resources), pageSize=256*1024;
constexpr size_t firstRegional=count-(atlasPages-1);
static_assert(std::string_view(resources[firstRegional-atlasPages].name)=="Signs0.bin" &&
              std::string_view(resources[firstRegional].name)=="Signs1.bin");
constexpr size_t maxResource=512u<<20, maxTotal=2u<<30;
constexpr char magic[8]={'K','I','X','P','A','C','K',4};
struct Header {
    char signature[8];
    uint32_t stride, checksum;
    uint64_t sizes[count];
};
struct Page {
    uint32_t bytes, encodedCRC, decodedCRC;
};
static_assert(std::endian::native==std::endian::little && sizeof(size_t)==8);
static_assert(sizeof(Header)==16+count*8 && offsetof(Header,sizes)==16 && sizeof(Page)==12);
inline size_t pages(size_t n){return (n+pageSize-1)/pageSize;}

// Use trusted bundle resources. CRC-32 checks the compressed bytes for
// corruption before decoding, then checks the reconstructed data.
inline uint32_t crc(const void* ptr,size_t n){
    const auto* in=static_cast<const Byte*>(ptr);
    uint32_t c=~0u;
#if defined(__arm64__)
    while(n>=8){
        uint64_t x;
        memcpy(&x,in,8);
        c=__crc32d(c,x);
        in+=8;n-=8;
    }
    while(n--)c=__crc32b(c,*in++);
#else
    while(n--){
        c^=*in++;
        for(int i=0;i<8;i++)c=(c>>1)^(0xedb88320u&-(c&1u));
    }
#endif
    return ~c;
}

// A stride of 24 matches vertex records and six-index quads. Light maps use
// four independent byte planes with optional red/blue residuals against green.
// Each predictor resets at the page boundary, including mid-row boundaries.
inline void reconstruct(Filter filter,const Byte* src,Byte* dst,size_t n){
    if(filter==Filter::none){memcpy(dst,src,n);return;}
    if(filter==Filter::stride24){
        size_t lead=std::min(n,size_t(24));
        memcpy(dst,src,lead);
        for(size_t i=lead;i<n;i++)dst[i]=src[i]+dst[i-24];
        return;
    }
    size_t pixels=n/4,i=0;
    bool green=filter==Filter::green;
    Byte previous[4]={};
#if defined(__arm64__)
    uint8x16x4_t carry{};
    const auto zero=vdupq_n_u8(0);
    for(;i+16<=pixels;i+=16){
        uint8x16x4_t v;
        for(int c=0;c<4;c++)v.val[c]=vld1q_u8(src+i+c*pixels);
        if(green){
            v.val[0]=vaddq_u8(v.val[0],v.val[1]);
            v.val[2]=vaddq_u8(v.val[2],v.val[1]);
        }
        // Parallel inclusive prefix sum of sixteen modulo-256 differences.
        for(int c=0;c<4;c++){
            auto x=v.val[c];
            x=vaddq_u8(x,vextq_u8(zero,x,15));
            x=vaddq_u8(x,vextq_u8(zero,x,14));
            x=vaddq_u8(x,vextq_u8(zero,x,12));
            x=vaddq_u8(x,vextq_u8(zero,x,8));
            v.val[c]=vaddq_u8(x,carry.val[c]);
            carry.val[c]=vdupq_laneq_u8(v.val[c],15);
        }
        vst4q_u8(dst+4*i,v);
    }
    if(i)memcpy(previous,dst+4*i-4,4);
#endif
    for(;i<pixels;i++)for(int c=0;c<4;c++){
        Byte d=src[i+c*pixels];
        if(green&&(c==0||c==2))d+=src[i+pixels];
        dst[4*i+c]=previous[c]+=d;
    }
    for(size_t j=pixels*4;j<n;j++)dst[j]=src[j];
}
} // namespace pack

class Pack {
    struct File {size_t first,bytes;};
    struct Block {size_t offset;pack::Page page;};
    NSData *mapping_;
    std::array<File,pack::count> files_;
    std::vector<Block> blocks_;
    static size_t lookup(std::string_view name){
        for(size_t i=0;i<pack::count;i++)if(name==pack::resources[i].name)return i;
        throw std::runtime_error("Unknown KIX.pack resource: "+std::string(name));
    }
    static void checkRange(File file,size_t offset,size_t length,std::string_view name){
        if(offset>file.bytes||length>file.bytes-offset)
            throw std::runtime_error("KIX.pack range out of bounds: "+std::string(name));
    }
    void advise(size_t first,size_t end) const {
        // Retain only the immutable mapping, never the calling Pack or a
        // destination. A hint is optional and may be ignored by the OS.
        NSData* data=mapping_;
        dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED,0),^{
            size_t mask=size_t(getpagesize())-1;
            auto* base=static_cast<const pack::Byte*>(data.bytes);
            if(uintptr_t(base)&mask)return;
            constexpr size_t batch=4u<<20;
            for(size_t i=first&~mask;i<end;i+=batch)
                madvise(const_cast<pack::Byte*>(base+i),std::min(batch,end-i),MADV_WILLNEED);
        });
    }

public:
    Pack():Pack([NSBundle.mainBundle.resourcePath stringByAppendingPathComponent:@"KIX.pack"]){}
    explicit Pack(NSString *path) {
        using namespace pack;
        // Reject non-files and impossible sizes before requesting any mapping.
        struct stat st{};
        constexpr size_t limit=maxTotal+sizeof(Header)+(maxTotal/pageSize+count)*sizeof(Page);
        if(!path.length||stat(path.fileSystemRepresentation,&st)||!S_ISREG(st.st_mode)||
           st.st_size<off_t(sizeof(Header))||st.st_size>off_t(limit))
            throw std::runtime_error("KIX.pack missing or invalid file size");
        mapping_=[[NSData alloc] initWithContentsOfFile:path options:NSDataReadingMappedAlways error:nullptr];
        size_t size=mapping_.length;
        if(size!=size_t(st.st_size))throw std::runtime_error("Cannot map KIX.pack or file changed");
        const Byte *base=static_cast<const Byte*>(mapping_.bytes);
        Header h;
        memcpy(&h,base,sizeof h);
        if(memcmp(h.signature,magic,sizeof magic)||h.stride!=pageSize)
            throw std::runtime_error("Unsupported KIX.pack version");
        size_t n=0,total=0;
        for(size_t i=0;i<count;i++){
            size_t len=h.sizes[i];
            if(!len||len>maxResource||len>maxTotal-total)
                throw std::runtime_error("KIX.pack resource size out of bounds");
            files_[i]={n,len};
            n+=pages(len);total+=len;
        }
        size_t offset=sizeof h+n*sizeof(Page), first=offsetof(Header,sizes);
        if(offset>size||crc(base+first,offset-first)!=h.checksum)
            throw std::runtime_error("Invalid KIX.pack directory");
        blocks_.reserve(n);
        for(auto f:files_)for(size_t left=f.bytes;left;){
            Page p;
            memcpy(&p,base+sizeof h+blocks_.size()*sizeof p,sizeof p);
            size_t len=std::min(pageSize,left);
            if(!p.bytes||p.bytes>len||p.bytes>size-offset)
                throw std::runtime_error("Invalid KIX.pack page length");
            blocks_.push_back({offset,p});
            offset+=p.bytes;left-=len;
        }
        if(offset!=size)throw std::runtime_error("KIX.pack has unindexed bytes");
    }
    size_t size(std::string_view name) const {return files_[lookup(name)].bytes;}

    // Hint only the compressed pages that intersect the chosen range. This
    // leaves decompression and memory residency to the reader and OS.
    // Reserve prefetchAll for a full-scene upload.
    void prefetch(std::string_view name,size_t length,size_t offset=0) const {
        auto f=files_[lookup(name)];
        checkRange(f,offset,length,name);
        if(!length)return;
        auto& first=blocks_[f.first+offset/pack::pageSize];
        auto& last=blocks_[f.first+pack::pages(offset+length)-1];
        advise(first.offset,last.offset+last.page.bytes);
    }
    void prefetch(std::string_view name) const {prefetch(name,size(name));}
    void prefetchAll() const {advise(0,mapping_.length);}
    void prefetchScene() const {advise(0,blocks_[files_[pack::firstRegional].first].offset);}

    // Synchronous and safe for concurrent reads to distinct destinations.
    // Any error invalidates this entire requested range. Discard it on throw.
    void read(std::string_view name,void* dst,size_t length,size_t offset=0) const {
        using namespace pack;
        const size_t index=lookup(name);
        const auto f=files_[index];
        checkRange(f,offset,length,name);
        if(!dst&&length)throw std::runtime_error("Missing KIX.pack destination: "+std::string(name));
        if(!length)return;
        const size_t start=offset/pageSize,end=pages(offset+length);
        const auto filter=resources[index].filter;
        const auto* base=static_cast<const Byte*>(mapping_.bytes);
        auto* out=static_cast<Byte*>(dst);
        std::atomic_size_t next{start},bad{end};
        auto worker=[&]{
            // One extra byte distinguishes a corrupt overlong stream from an
            // exact fit (compression_decode_buffer otherwise returns the cap).
            std::unique_ptr<Byte[]> tmp,partial;
            while(bad.load(std::memory_order_relaxed)==end){
                size_t i=next.fetch_add(1,std::memory_order_relaxed);
                if(i>=end)return;
                const auto& b=blocks_[f.first+i];
                const auto& p=b.page;
                const Byte *src=base+b.offset;
                const size_t pos=i*pageSize,n=std::min(pageSize,f.bytes-pos);
                const size_t first=std::max(pos,offset),len=std::min(pos+n,offset+length)-first;
                if(crc(src,p.bytes)!=p.encodedCRC){bad=i;return;}
                Byte* target=out+(first-offset);
                if(n==p.bytes){
                    if(p.encodedCRC!=p.decodedCRC){bad=i;return;}
                    memcpy(target,src+(first-pos),len);
                    continue;
                }
                if(!tmp)tmp.reset(new(std::nothrow) Byte[pageSize+1]);
                if(!tmp||compression_decode_buffer(tmp.get(),n+1,src,p.bytes,nullptr,COMPRESSION_LZFSE)!=n){
                    bad=i;return;
                }
                if(filter==Filter::none){
                    if(crc(tmp.get(),n)!=p.decodedCRC){bad=i;return;}
                    memcpy(target,tmp.get()+(first-pos),len);
                    continue;
                }
                if(len!=n){
                    if(!partial)partial.reset(new(std::nothrow) Byte[pageSize]);
                    if(!partial){bad=i;return;}
                    target=partial.get();
                }
                reconstruct(filter,tmp.get(),target,n);
                if(crc(target,n)!=p.decodedCRC){bad=i;return;}
                if(len!=n)memcpy(out+(first-offset),target+(first-pos),len);
            }
        };
        if(end==start+1)worker();
        else dispatch_apply(std::min<size_t>(end-start,10),DISPATCH_APPLY_AUTO,^(size_t){worker();});
        if(bad!=end)throw std::runtime_error("Cannot decode "+std::string(name)+" page "+std::to_string(bad));
    }

    NSData* data(std::string_view name) const {
        NSMutableData* result=[[NSMutableData alloc] initWithLength:size(name)];
        if(!result)throw std::runtime_error("Cannot allocate KIX.pack resource");
        read(name,result.mutableBytes,result.length);
        return result;
    }
};
} // namespace kix
