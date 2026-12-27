// Build with the same options as Tools/Pack/main.mm. Pass KIX.pack and the
// cooked directory. The stress test logs deterministic replay seeds on failure.
#include "Renderer/Pack.hpp"
#include <cstdio>
#include <random>

namespace {
using namespace kix::pack;
using Bytes=std::vector<Byte>;

void require(bool ok,const char* what){
    if(!ok)throw std::runtime_error(what);
}
template<class Action> void reject(Action action,const char* what){
    try {action();}
    catch(const std::runtime_error&){return;}
    throw std::runtime_error(std::string("Accepted invalid ")+what);
}

// Independent small fixtures. Permit an adversary to recompute both encoded
// and directory checksums: a short or overlong decode must still be rejected.
struct Sample {
    Header h{};
    std::array<Page,count> rows{};
    Bytes payload;
    explicit Sample(size_t expanded=1024){
        memcpy(h.signature,magic,sizeof magic);
        h.stride=pageSize;
        Bytes plain(std::max<size_t>(1024,expanded),0);
        payload.resize(1024);
        size_t len=compression_encode_buffer(payload.data(),payload.size(),plain.data(),expanded,
                                             nullptr,COMPRESSION_LZFSE);
        require(len>0&&len<1024,"Cannot encode fixture");
        payload.resize(len);
        h.sizes[0]=1024;
        rows[0]={uint32_t(len),crc(payload.data(),len),crc(plain.data(),1024)};
        for(size_t i=1;i<count;i++){
            Byte b=Byte(i);
            payload.push_back(b);
            h.sizes[i]=1;
            rows[i]={1,crc(&b,1),crc(&b,1)};
        }
    }
    Bytes serialize(){
        const size_t skip=offsetof(Header,sizes),prefix=sizeof h+sizeof rows;
        Bytes data(prefix+payload.size());
        memcpy(data.data(),&h,sizeof h);
        memcpy(data.data()+sizeof h,rows.data(),sizeof rows);
        memcpy(data.data()+prefix,payload.data(),payload.size());
        h.checksum=crc(data.data()+skip,prefix-skip);
        memcpy(data.data(),&h,sizeof h);
        return data;
    }
};

void corruptions(){
    static_assert(count==43&&atlasPages==16&&firstRegional==28&&magic[7]==4);
    for(unsigned i=1;i<atlasPages;i++){
        std::string page="Signs"+std::to_string(i);
        require(resources[firstRegional-atlasPages+i].name==page+".small.bin" &&
                resources[firstRegional+i-1].name==page+".bin","Atlas manifest order or page missing");
    }
    require(crc("123456789",9)==0xcbf43926u,"Unexpected CRC32");
    NSString* path=[NSTemporaryDirectory() stringByAppendingPathComponent:NSUUID.UUID.UUIDString];
    auto write=[&](const Bytes& bytes){
        require([[NSData dataWithBytes:bytes.data() length:bytes.size()] writeToFile:path atomically:YES],
                "Cannot create temporary pack fixture");
    };
    auto bad=[&](Bytes bytes,const char* why){
        write(bytes);
        reject([&]{kix::Pack(path).data("KIX.mesh");},why);
    };
    @try{
        reject([&]{kix::Pack missing(path);},"missing package");
        reject([&]{kix::Pack folder(NSTemporaryDirectory());},"directory");
        reject([&]{kix::Pack device(@"/dev/zero");},"device");
        auto good=Sample{}.serialize();
        write(good);
        kix::Pack(path).prefetchAll(); // background hint outlives this temporary
        kix::Pack(path).prefetchScene();
        kix::Pack original(path);
        reject([&]{original.size("Signs0.small.bin");},"base page preview");
        reject([&]{original.size("Signs16.bin");},"out-of-range atlas sheet");
        auto mesh=original.data("KIX.mesh");
        require(mesh.length==1024&&!memcmp(mesh.bytes,Bytes(1024).data(),1024),"Invalid fixture");
        for(size_t i=1;i<count;i++){
            Byte b=0;original.read(resources[i].name,&b,1);
            require(b==i,"Raw page mismatch");
        }
        for(size_t n:{size_t(0),sizeof(Header)-1,sizeof(Header),sizeof(Header)+sizeof(Page),good.size()-1})
            bad(Bytes(good.begin(),good.begin()+n),"truncated file");
        auto bytes=good;bytes.push_back(42);bad(bytes,"unindexed tail");
        for(size_t i:{size_t(0),offsetof(Header,checksum),sizeof(Header),sizeof(Header)+count*sizeof(Page)}){
            bytes=good;bytes[i]^=1;bad(bytes,"bit flip");
        }
        Sample s;
        s.h.signature[7]=3;bad(s.serialize(),"eight-slot package version");
        s=Sample{};
        s.h.stride=1;bad(s.serialize(),"page size");
        s=Sample{};s.h.sizes[0]=UINT64_MAX;bad(s.serialize(),"huge asset");
        s.h.sizes[0]=0;bad(s.serialize(),"empty asset");
        s=Sample{};s.rows[0].bytes=UINT32_MAX;bad(s.serialize(),"page overflow");
        s.rows[0].bytes=0;bad(s.serialize(),"empty page");
        s=Sample{};s.rows[0].decodedCRC^=1;bad(s.serialize(),"decoded checksum");
        s=Sample{};s.payload[0]^=128;
        s.rows[0].encodedCRC=crc(s.payload.data(),s.rows[0].bytes);
        bad(s.serialize(),"damaged LZFSE data");
        bad(Sample(1025).serialize(),"overlong compressed stream");
        s=Sample{};--s.h.sizes[0];bad(s.serialize(),"declared length smaller than output");
        s.h.sizes[0]=1025;bad(s.serialize(),"short compressed stream");
        // Replacing a bundle atomically must not invalidate an existing map.
        require(original.data("KIX.mesh").length==1024,"Old mapping lost");
        bytes=good;bytes.back()^=1;write(bytes);
        kix::Pack other(path);
        require(other.data("KIX.mesh").length==1024,"Read touched unrelated page");
        reject([&]{other.data(resources[count-1].name);},"corrupt distant resource");
    }@finally{
        [NSFileManager.defaultManager removeItemAtPath:path error:nullptr];
    }
    puts("Pack corruption, stale mapping, range and raw-page tests passed");
}

void compare(NSString* path,NSString* root){
    kix::Pack archive(path);
    constexpr auto mesh="KIX.mesh";
    auto size=archive.size(mesh);
    Byte byte=123;
    archive.read(mesh,nullptr,0,size);
    archive.prefetch(mesh,0,size);
    archive.prefetch(mesh);
    size_t tail=std::min(size,size_t(4096));
    archive.prefetch(mesh,tail,size-tail);
    reject([&]{archive.prefetch(mesh,1,size);},"out-of-range prefetch");
    reject([&]{archive.prefetch(mesh,SIZE_MAX,1);},"prefetch overflow");
    reject([&]{archive.read(mesh,&byte,1,size);},"read at EOF");
    reject([&]{archive.read(mesh,&byte,SIZE_MAX,1);},"range overflow");
    reject([&]{archive.read(mesh,&byte,0,SIZE_MAX);},"offset overflow");
    reject([&]{archive.read(mesh,nullptr,1);},"null destination");
    reject([&]{archive.data("../KIX.mesh");},"path traversal");
    require(byte==123,"Invalid read wrote data");
    NSMutableArray<NSData*>* data=[NSMutableArray new];
    size_t total=0;
    for(auto file:resources)@autoreleasepool{
        NSString* p=[root stringByAppendingPathComponent:@(file.name)];
        NSData* original=[NSData dataWithContentsOfFile:p options:NSDataReadingMappedAlways error:nullptr];
        require(original&&archive.size(file.name)==original.length,"Unexpected source size");
        require([archive.data(file.name) isEqualToData:original],"Resource data mismatch");
        [data addObject:original];
        total+=original.length;
    }
    printf("Pack comparison: %zu resources, %zu bytes identical\n",count,total);
    constexpr unsigned trials=10000,lanes=6;
    std::atomic_uint failed{trials};
    auto* failure=&failed;
    auto* reader=&archive;
    dispatch_apply(lanes,DISPATCH_APPLY_AUTO,^(size_t lane){
        Bytes region(3*pageSize+64);
        for(unsigned seed=unsigned(lane);seed<trials;seed+=lanes){
            std::mt19937_64 random(0x4b495850+seed);
            auto index=random()%count;
            auto name=resources[index].name;
            NSData *original=data[index];
            const auto* expected=static_cast<const Byte*>(original.bytes);
            size_t n=original.length;
            size_t limit=seed%5==0?3*pageSize:(seed%5==1?pageSize:4096);
            size_t len=random()%(std::min(n,limit)+1);
            size_t offset=random()%(n-len+1);
            if(seed%11==1)offset=0;
            if(seed%11==2)offset=n-len;
            if(seed%11==3&&n>=len+pageSize)offset=pageSize-1;
            std::fill_n(region.data(),32,0xbd);
            std::fill_n(region.data()+32+len,32,0xbd);
            try{
                reader->read(name,region.data()+32,len,offset);
                require(!memcmp(expected+offset,region.data()+32,len),"Range mismatch");
                for(int i=0;i<32;i++)
                    require(region[i]==0xbd&&region[i+32+len]==0xbd,"Range boundary overwritten");
            }catch(const std::exception& e){
                fprintf(stderr,"Seed %u %s offset %zu len %zu: %s\n",seed,name,offset,len,e.what());
                *failure=seed;break;
            }
        }
    });
    require(failed==trials,"Random range test failed");
    printf("Pack concurrent replay: %u ranges, %u clients, no mismatches\n",trials,lanes);
}
}

int main(int argc,char** argv){
    @autoreleasepool{
        try{
            require(argc==3,"Usage: pack-tests <KIX.pack> <Cooked/>");
            corruptions();
            compare(@(argv[1]),@(argv[2]));
            return 0;
        }catch(const std::exception& e){
            fprintf(stderr,"pack-tests: %s\n",e.what());
            return 1;
        }
    }
}
