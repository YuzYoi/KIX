// xcrun clang++ -std=c++20 -O3 -fobjc-arc -I Source Tools/Pack/main.mm \
//     -framework Foundation -lcompression -o build/kix-pack
// build/kix-pack Assets/Cooked build/KIX.pack
#include "Renderer/Pack.hpp"
#include <cstdio>
#include <filesystem>

namespace {
using namespace kix::pack;

void predict(Filter filter,const Byte* src,Byte* dst,size_t n){
    if(filter==Filter::stride24){
        size_t lead=std::min(n,size_t(24));
        memcpy(dst,src,lead);
        for(size_t i=lead;i<n;i++)dst[i]=src[i]-src[i-24];
        return;
    }
    const size_t pixels=n/4;
    for(size_t i=0;i<pixels;i++){
        Byte d[4];
        for(int c=0;c<4;c++)d[c]=src[4*i+c]-(i?src[4*i+c-4]:0);
        if(filter==Filter::green){d[0]-=d[1];d[2]-=d[1];}
        for(int c=0;c<4;c++)dst[c*pixels+i]=d[c];
    }
    for(size_t j=4*pixels;j<n;j++)dst[j]=src[j];
}

NSData* source(NSString* root,size_t i){
    NSString* path=[root stringByAppendingPathComponent:@(resources[i].name)];
    NSData* input=[NSData dataWithContentsOfFile:path options:NSDataReadingMappedAlways error:nullptr];
    if(!input.length||input.length>maxResource)
        throw std::runtime_error("Missing, empty or oversized file: "+std::string(path.fileSystemRepresentation));
    return input;
}

void write(NSData* data,NSString* path){
    NSError *error=nil;
    if(![data writeToFile:path options:NSDataWritingAtomic error:&error])
        throw std::runtime_error(error.localizedDescription.UTF8String);
}

void create(NSString* root,NSString* path){
    Header h{};
    memcpy(h.signature,magic,sizeof magic);
    h.stride=pageSize;
    size_t total=0,pageCount=0;
    const auto output=path.fileSystemRepresentation;
    bool exists=std::filesystem::exists(output);
    for(size_t i=0;i<count;i++)@autoreleasepool{
        NSString* input=[root stringByAppendingPathComponent:@(resources[i].name)];
        if(exists&&std::filesystem::equivalent(input.fileSystemRepresentation,output))
            throw std::runtime_error("Cannot replace a cooked input with KIX.pack");
        h.sizes[i]=source(root,i).length;
        total+=h.sizes[i];pageCount+=pages(h.sizes[i]);
        if(total>maxTotal)throw std::runtime_error("Package exceeds size limit");
    }
    // Restrict temporary encoding space to a small batch. Never retain all raw
    // assets in RAM. File order and bytes are independent of scheduling order.
    std::vector<Page> pagesOut(pageCount);
    size_t firstPage=0,startupBytes=0;
    NSMutableData* archive=[NSMutableData dataWithLength:sizeof h+pageCount*sizeof(Page)];
    constexpr size_t batch=48;
    auto scratch=std::make_unique_for_overwrite<Byte[]>(batch*pageSize);
    auto *bytes=scratch.get();
    for(size_t i=0;i<count;i++)@autoreleasepool{
        NSData* data=source(root,i);
        if(data.length!=h.sizes[i])throw std::runtime_error("Asset changed during packaging");
        const auto* base=static_cast<const Byte*>(data.bytes);
        const size_t size=data.length,start=archive.length;
        if(i==firstRegional)startupBytes=start;
        const auto filter=resources[i].filter;
        for(size_t j=0;j<pages(size);j+=batch){
            auto *rows=pagesOut.data()+firstPage+j;
            size_t m=std::min(batch,pages(size)-j);
            dispatch_apply(m,DISPATCH_APPLY_AUTO,^(size_t k){
                size_t off=pageSize*(j+k),len=std::min(pageSize,size-off);
                const auto *src=base+off;
                auto *dst=bytes+k*pageSize;
                std::unique_ptr<Byte[]> tmp;
                if(filter!=Filter::none){
                    tmp.reset(new(std::nothrow) Byte[len]);
                    if(!tmp)return;
                    predict(filter,src,tmp.get(),len);
                }
                size_t encoded=compression_encode_buffer(dst,len,tmp?tmp.get():src,len,nullptr,COMPRESSION_LZFSE);
                if(!encoded||encoded>=len){
                    memcpy(dst,src,len);
                    encoded=len;
                }
                rows[k]={uint32_t(encoded),crc(dst,encoded),crc(src,len)};
            });
            for(size_t k=0;k<m;k++){
                if(!rows[k].bytes)throw std::runtime_error("Out of memory encoding KIX.pack");
                [archive appendBytes:bytes+k*pageSize length:rows[k].bytes];
            }
        }
        firstPage+=pages(size);
        printf("%-17s %10zu -> %9zu   %4zu pages\n",resources[i].name,size,size_t(archive.length-start),pages(size));
    }
    auto *dst=static_cast<Byte*>(archive.mutableBytes);
    memcpy(dst+sizeof h,pagesOut.data(),pageCount*sizeof(Page));
    memcpy(dst,&h,sizeof h);
    constexpr auto first=offsetof(Header,sizes);
    h.checksum=crc(dst+first,sizeof h-first+pageCount*sizeof(Page));
    memcpy(dst,&h,sizeof h);
    write(archive,path);
    printf("KIX.pack v%u: %zu resources, %zu startup bytes, %u on-demand sheets\n",
           unsigned(magic[7]),count,startupBytes,atlasPages-1);
    printf("KIX.pack %zu -> %zu bytes (%.1f%%), %zu pages of %zu KiB\n",
           total,size_t(archive.length),archive.length*100./total,pageCount,pageSize/1024);
}

void verify(NSString* path,NSString* root){
    kix::Pack archive(path);
    size_t total=0,chunk=16*pageSize;
    auto buf=std::make_unique_for_overwrite<Byte[]>(chunk);
    for(size_t i=0;i<count;i++)@autoreleasepool{
        NSData *data=source(root,i);
        const auto *src=static_cast<const Byte*>(data.bytes);
        const auto name=resources[i].name;
        if(archive.size(name)!=data.length)throw std::runtime_error("Pack size mismatch: "+std::string(name));
        for(size_t offset=0;offset<data.length;offset+=chunk){
            size_t n=std::min(chunk,size_t(data.length)-offset);
            archive.read(name,buf.get(),n,offset);
            if(memcmp(src+offset,buf.get(),n))throw std::runtime_error("Pack data mismatch: "+std::string(name));
        }
        total+=data.length;
    }
    printf("Verified %zu resources, %zu identical bytes\n",count,total);
}
}

int main(int argc,char** argv){
    @autoreleasepool{
        try {
            if(argc==3)create(@(argv[1]),@(argv[2]));
            else if(argc==4&&!strcmp(argv[1],"--verify"))verify(@(argv[2]),@(argv[3]));
            else if(argc==5&&!strcmp(argv[1],"--extract")){
                if(std::filesystem::exists(argv[4])&&std::filesystem::equivalent(argv[2],argv[4]))
                    throw std::runtime_error("Cannot replace the source pack");
                write(kix::Pack(@(argv[2])).data(argv[3]),@(argv[4]));
            }else{
                fprintf(stderr,"Usage: kix-pack <Cooked/> <KIX.pack>\n"
                    "       kix-pack --verify <KIX.pack> <Cooked/>\n"
                    "       kix-pack --extract <KIX.pack> <resource> <destination>\n");
                return 2;
            }
            return 0;
        }catch(const std::exception& e){
            fprintf(stderr,"kix-pack: %s\n",e.what());
            return 1;
        }
    }
}
