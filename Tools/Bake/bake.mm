// KIX offline static irradiance and contact shading. See Tools/Bake/bake.sh.
// Only the bake uses hardware ray queries. The app samples directional light, surface atlases and a byte
// per vertex, so there are no per-frame acceleration structures or ray passes.
#import <Metal/Metal.h>
#include <algorithm>
#include <cmath>
#include <chrono>
#include <cstdint>
#include <simd/simd.h>
#include <vector>

namespace {
using V=simd_float3;
using F=simd_float4;
struct Vertex {
    float x,y,z;
    int8_t nx,ny,nz;
    uint8_t kind,red,green,blue,alpha;
    uint16_t uv[2];
    V point() const {return {x,y,z};}
};
struct Probe { F point,normal; };
struct Facet {
    uint8_t r,g,b,k;
    int8_t nx,ny,nz,pad;
};
static_assert(sizeof(Vertex)==24&&sizeof(Probe)==32&&sizeof(Facet)==8);
static auto start=std::chrono::steady_clock::now();
double elapsed(){
    return std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
}
void require(bool ok,const char *reason,NSError *e=nil){
    if(!ok){
        fprintf(stderr,"Bake failed: %s %s\n",reason,e?e.localizedDescription.UTF8String:"");
        std::exit(1);
    }
}

struct Scene {
    std::vector<V> triangles;
    std::vector<Facet> facets;
    std::vector<Probe> points;
    std::vector<unsigned> ids;
    std::vector<uint8_t> visibility;
    Scene(NSString* dir,bool needProbes){
        NSError *error=nil;
        NSData *mesh=[NSData dataWithContentsOfFile:[dir stringByAppendingPathComponent:@"KIX.mesh"]];
        NSData *manifest=[NSData dataWithContentsOfFile:[dir stringByAppendingPathComponent:@"KIX.json"]];
        require(mesh&&manifest,"KIX.mesh or KIX.json missing");
        NSDictionary *scene=[NSJSONSerialization JSONObjectWithData:manifest options:0 error:&error];
        require([scene[@"version"] intValue]==1,"Unsupported cooked mesh",error);
        size_t nv=[scene[@"vertices"] unsignedIntegerValue],ni=[scene[@"indices"] unsignedIntegerValue];
        require(nv>0 && ni>0 && mesh.length==nv*sizeof(Vertex)+ni*4,"Bad buffer size");
        auto vertices=static_cast<const Vertex*>(mesh.bytes);
        auto indices=reinterpret_cast<const uint32_t*>(vertices+nv);
        if(needProbes)visibility.resize(nv,255);
        std::vector<V> inset(visibility.size());
        std::vector<float> edges(visibility.size());
        std::vector<int> uses(visibility.size());
        std::vector<unsigned> unique;
        triangles.reserve(ni*4);
        facets.reserve(ni*2);
        if(needProbes)points.reserve(nv*4);
        for(NSDictionary *g in scene[@"surfaces"]){
            if([g[@"glass"] boolValue] || ([g[@"name"] hasPrefix:@"island.t1."] && ![g[@"name"] isEqual:@"island.t1.kerb"]) || [g[@"name"] hasPrefix:@"traffic."] || [g[@"name"] hasPrefix:@"train_"] || [g[@"name"] hasPrefix:@"lift."])continue;
            size_t first=[g[@"first"] unsignedIntegerValue],count=[g[@"count"] unsignedIntegerValue];
            require(first+count<=ni && count%3==0,"Bad surface range");
            size_t before=triangles.size(),firstFacet=facets.size();
            unique.clear();
            for(size_t i=first;i<first+count;i+=3){
                const uint32_t* idx=indices+i;
                require(idx[0]<nv&&idx[1]<nv&&idx[2]<nv,"Vertex out of range");
                auto& v=vertices[idx[0]];
                if((v.kind&15)==3||(v.kind&15)==10||(v.kind&15)==11)continue;
                V p[3]={v.point(),vertices[idx[1]].point(),vertices[idx[2]].point()};
                V n=simd_cross(p[1]-p[0],p[2]-p[0]);
                if(simd_length_squared(n)<1e-14f)continue;
                n=simd_normalize(n)*127;
                facets.push_back({v.red,v.green,v.blue,uint8_t(v.kind&15),int8_t(n.x),int8_t(n.y),int8_t(n.z),0});
                if(!needProbes){
                    triangles.insert(triangles.end(),p,p+3);
                    continue;
                }
                // One footprint for the entire triangle. Per-corner edge lengths
                // would give the diagonal vertices of a quad a different gain.
                float span=std::max({simd_length(p[1]-p[0]),simd_length(p[2]-p[0]),simd_length(p[2]-p[1])});
                for(int j=0;j<3;++j){
                    triangles.push_back(p[j]);
                    unsigned id=idx[j];
                    if(uses[id]++==0)unique.push_back(id);
                    V a=p[(j+1)%3]-p[j],b=p[(j+2)%3]-p[j];
                    inset[id]+=(a+b)/3.f;
                    edges[id]=std::max(edges[id],span);
                }
            }
            size_t end=triangles.size();
            // Reuse one vertex attribute across instances by averaging ALL
            // placements, avoiding an arbitrary first-instance lighting bias.
            // Triangles are local-space templates until all copies have been
            // emitted. Use the first actual placement for the template itself.
            NSArray* placements=g[@"instances"];
            require(placements.count>0,"No instances in surface");
            V firstShift={};
            size_t ordinal=0;
            for(NSArray *inst in placements){
                require(inst.count>=3,"Truncated instance transform");
                V shift={[inst[0] floatValue],[inst[1] floatValue],[inst[2] floatValue]};
                if(ordinal++==0)firstShift=shift;
                else{
                    for(size_t k=before;k<end;++k)triangles.push_back(triangles[k]+shift);
                    for(size_t k=0;k<(end-before)/3;++k){
                        Facet f=facets[firstFacet+k];
                        facets.push_back(f);
                    }
                }
                for(unsigned id:unique){
                    const Vertex& v=vertices[id];
                    if((v.kind&15)==2 || (v.kind&15)==8 || (v.kind&15)==9)continue;
                    // Large quads do not have interior samples. Limit their AO,
                    // otherwise a dark endpoint incorrectly shades a whole hall.
                    float strength=std::clamp(.98f/std::max(.001f,edges[id]),0.f,1.f);
                    if(edges[id]>13 || strength<.08f)continue;
                    if(v.kind==5)strength*=.52f;
                    V normal={float(v.nx),float(v.ny),float(v.nz)};
                    if(simd_length_squared(normal)<1)continue;
                    normal=simd_normalize(normal);
                    V tangent=inset[id]/float(uses[id]);
                    tangent-=normal*simd_dot(normal,tangent);
                    tangent*=std::min(.35f,.046f/std::max(.001f,simd_length(tangent)));
                    V p=v.point()+shift+normal*.009f+tangent;
                    points.push_back({simd_make_float4(p,1),simd_make_float4(normal,strength)});
                    ids.push_back(id);
                }
            }
            if(simd_length_squared(firstShift)>0)
                for(size_t k=before;k<end;++k)triangles[k]+=firstShift;
        }
        require(!triangles.empty()&&triangles.size()==facets.size()*3&&
                (!needProbes||!points.empty()),"Empty geometry");
    }
};

void submit(id<MTLCommandBuffer> b){
    [b commit];[b waitUntilCompleted];
    require(b.status==MTLCommandBufferStatusCompleted,"GPU command",b.error);
}
template<class T>
id<MTLBuffer> upload(id<MTLDevice> dev,const std::vector<T>& data){
    auto buffer=[dev newBufferWithBytes:data.data() length:data.size()*sizeof(T) options:MTLResourceStorageModeShared];
    require(buffer!=nil,"Buffer upload");
    return buffer;
}
void save(NSData *data,NSString *directory,NSString *name){
    NSError *e=nil;
    bool ok=[data writeToFile:[directory stringByAppendingPathComponent:name] options:NSDataWritingAtomic error:&e];
    require(ok,"Cannot write lighting data",e);
}
constexpr int X=768,Y=256,Z=44;
}

int main(int argc, const char **argv){
    @autoreleasepool{
        setbuf(stdout,nullptr);
        NSString* in=argc>1?@(argv[1]):@"Assets/Cooked";
        NSString* out=argc>2?@(argv[2]):in;
        bool draft=false,aoOnly=false,apronOnly=false;
        for(int i=3;i<argc;++i){
            if(!strcmp(argv[i],"--draft"))draft=true;
            if(!strcmp(argv[i],"--ao-only"))aoOnly=true;
            if(!strcmp(argv[i],"--apron-only"))apronOnly=true;
        }
        require(!aoOnly||!apronOnly,"Choose either --ao-only or --apron-only");
        NSError *err=nil;
        auto dev=MTLCreateSystemDefaultDevice();
        require(dev.supportsRaytracing,"Requires a Metal ray-tracing device for baking");
        auto queue=[dev newCommandQueue];
        NSString* source=[NSString stringWithContentsOfFile:@"Tools/Bake/Lighting.metal" encoding:NSUTF8StringEncoding error:&err];
        require(source!=nil,"Run from project root",err);
        auto lib=[dev newLibraryWithSource:source options:nil error:&err];
        require(lib!=nil,"Offline shader compilation",err);
        auto pipeline=[&](NSString* function){
            NSError* e=nil;
            auto state=[dev newComputePipelineStateWithFunction:[lib newFunctionWithName:function] error:&e];
            require(state!=nil,"Compute pipeline",e);
            return state;
        };
        Scene scene(in,!apronOnly);
        printf("Bake %s: %zu static triangles, %zu probe instances, %.2fs\n",dev.name.UTF8String,scene.facets.size(),scene.points.size(),elapsed());
        auto geo=[MTLAccelerationStructureTriangleGeometryDescriptor descriptor];
        geo.vertexBuffer=upload(dev,scene.triangles);
        // After upload the detached triangle stream is no longer needed.
        std::vector<V>().swap(scene.triangles);
        geo.vertexFormat=MTLAttributeFormatFloat3;
        geo.vertexStride=sizeof(V);
        geo.triangleCount=scene.facets.size();
        geo.opaque=YES;
        auto descriptor=[MTLPrimitiveAccelerationStructureDescriptor descriptor];
        descriptor.geometryDescriptors=@[geo];
        auto sizes=[dev accelerationStructureSizesWithDescriptor:descriptor];
        auto accel=[dev newAccelerationStructureWithSize:sizes.accelerationStructureSize];
        auto scratch=[dev newBufferWithLength:sizes.buildScratchBufferSize options:MTLResourceStorageModePrivate];
        require(accel&&scratch,"BVH allocation");
        auto cmd=[queue commandBuffer];
        auto builder=[cmd accelerationStructureCommandEncoder];
        [builder buildAccelerationStructure:accel descriptor:descriptor scratchBuffer:scratch scratchBufferOffset:0];
        [builder endEncoding];
        submit(cmd);
        scratch=nil;
        geo.vertexBuffer=nil;
        printf("Built %.1f MiB acceleration structure, %.2fs\n",double(sizes.accelerationStructureSize)/1048576.,elapsed());
        if(!aoOnly)@autoreleasepool {
            double begin=elapsed();
            auto apron=pipeline(@"apron");
            auto cleanApron=pipeline(@"cleanApron");
            constexpr NSUInteger w=7680,h=3072,rows=32,bytes=w*h*2;
            auto raw=[dev newBufferWithLength:bytes options:MTLResourceStorageModePrivate];
            auto atlas=[dev newBufferWithLength:bytes options:MTLResourceStorageModeShared];
            require(raw&&atlas,"Apron map allocation");
            for(unsigned y=0;y<h;y+=rows)@autoreleasepool{
                simd_uint2 params={y,draft?48u:160u};
                auto b=[queue commandBuffer];
                auto e=[b computeCommandEncoder];
                [e setComputePipelineState:apron];
                [e setBuffer:raw offset:0 atIndex:0];
                [e setBytes:&params length:sizeof(params) atIndex:1];
                [e setAccelerationStructure:accel atBufferIndex:2];
                [e dispatchThreads:MTLSizeMake(w,rows,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)];
                [e endEncoding];submit(b);
            }
            auto b=[queue commandBuffer];
            auto e=[b computeCommandEncoder];
            [e setComputePipelineState:cleanApron];
            [e setBuffer:raw offset:0 atIndex:0];
            [e setBuffer:atlas offset:0 atIndex:1];
            [e dispatchThreads:MTLSizeMake(w,h,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];
            [e endEncoding];submit(b);
            save([NSData dataWithBytesNoCopy:atlas.contents length:bytes freeWhenDone:NO],out,@"Apron.bin");
            printf("Apron sky & sun 7680x3072 RG8 %s, %.2fs (%.2fs total)\n",
                   draft?"draft":"final",elapsed()-begin,elapsed());
        }
        if(apronOnly)return 0;

        auto trace=pipeline(@"ao");
        auto light=pipeline(@"bounce");
        auto filter=pipeline(@"smoothVolume");
        auto floorMap=pipeline(@"ground");
        auto ribs=pipeline(@"canopy");
        auto clean=pipeline(@"cleanFloor");
        auto input=upload(dev,scene.points);
        auto output=[dev newBufferWithLength:scene.points.size()*sizeof(float) options:MTLResourceStorageModeShared];
        require(output!=nil,"Contact output");
        constexpr size_t chunk=131072;
        for(size_t i=0;i<scene.points.size();i+=chunk)@autoreleasepool{
            auto b=[queue commandBuffer];
            auto e=[b computeCommandEncoder];
            [e setComputePipelineState:trace];
            [e setBuffer:input offset:i*sizeof(Probe) atIndex:0];
            [e setBuffer:output offset:i*sizeof(float) atIndex:1];
            [e setAccelerationStructure:accel atBufferIndex:2];
            [e dispatchThreads:MTLSizeMake(std::min(chunk,scene.points.size()-i),1,1)
                    threadsPerThreadgroup:MTLSizeMake(128,1,1)];
            [e endEncoding];
            submit(b);
        }
        auto values=static_cast<const float*>(output.contents);
        std::vector<float> energy(scene.visibility.size());
        std::vector<int> count(energy.size());
        for(size_t i=0;i<scene.points.size();i++){
            energy[scene.ids[i]]+=values[i];
            count[scene.ids[i]]++;
        }
        for(size_t i=0;i<count.size();i++)if(count[i]){
            float visibility=1.f-.63f*std::pow(std::clamp(energy[i]/count[i],0.f,1.f),1.13f);
            scene.visibility[i]=uint8_t(std::round(visibility*255));
        }
        save([NSData dataWithBytes:scene.visibility.data() length:scene.visibility.size()],out,@"AO.bin");
        printf("AO %zu unique vertices in %.2fs\n",count.size(),elapsed());
        if(aoOnly)return 0;
        auto faces=upload(dev,scene.facets);
        NSData* lighting=[NSData dataWithContentsOfFile:[in stringByAppendingPathComponent:@"Lights.bin"]];
        if(!lighting)lighting=[NSMutableData dataWithLength:16]; // Small test scenes omit fixtures.
        require(lighting.length>=16,"Truncated fixture grid");
        auto header=static_cast<const uint32_t*>(lighting.bytes);
        size_t numLights=header[0],numBins=header[1],numIndices=header[2];
        constexpr size_t terminalBins=216*5*38, bothBins=terminalBins+60*5*40, aeroBins=bothBins+24*5*14;
        require((numBins==terminalBins || numBins==bothBins || numBins==aeroBins ||
                 (!numLights && !numBins && !numIndices)) &&
                lighting.length==16+numLights*32+numBins*8+numIndices*4,"Invalid fixture grid");
        auto table=header+4+numLights*8;
        for(size_t i=0;i<numBins*2;i+=2)
            require(size_t(table[i])+table[i+1]<=numIndices,"Invalid source range");
        for(size_t i=0;i<numIndices;i++)
            require(table[2*numBins+i]<numLights,"Invalid fixture reference");
        auto sourceGrid=[dev newBufferWithBytes:lighting.bytes length:lighting.length options:MTLResourceStorageModeShared];
        require(sourceGrid!=nil,"Fixture grid upload");
        printf("Lights %zu area emitters, %zu references\n",numLights,numIndices);


        auto sheetDesc=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatRGBA8Unorm
                                                                        width:1024 height:3072 mipmapped:NO];
        sheetDesc.storageMode=MTLStorageModeShared;
        sheetDesc.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
        auto sheet=[dev newTextureWithDescriptor:sheetDesc];
        require(sheet!=nil,"Canopy map allocation");
        for(unsigned y=0;y<3072;y+=256)@autoreleasepool{
            auto b=[queue commandBuffer];
            auto e=[b computeCommandEncoder];
            [e setComputePipelineState:ribs];
            [e setBuffer:faces offset:0 atIndex:0];
            [e setBytes:&y length:sizeof(y) atIndex:1];
            [e setAccelerationStructure:accel atBufferIndex:2];
            [e setTexture:sheet atIndex:0];
            [e dispatchThreads:MTLSizeMake(1024,256,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)];
            [e endEncoding];submit(b);
        }
        auto canopyData=[NSMutableData dataWithLength:1024*3072*4];
        [sheet getBytes:canopyData.mutableBytes bytesPerRow:1024*4 fromRegion:MTLRegionMake2D(0,0,1024,3072) mipmapLevel:0];
        save(canopyData,out,@"Canopy.bin");
        printf("PTFE/liner map 1024x3072, %.2fs\n",elapsed());
        auto tex=[MTLTextureDescriptor new];
        tex.textureType=MTLTextureType3D;
        tex.pixelFormat=MTLPixelFormatRGBA8Unorm;
        tex.width=X;tex.height=Y;tex.depth=Z;
        tex.storageMode=MTLStorageModeShared;
        tex.usage=MTLTextureUsageShaderRead|MTLTextureUsageShaderWrite;
        id<MTLTexture> volumes[]={[dev newTextureWithDescriptor:tex],[dev newTextureWithDescriptor:tex]};
        id<MTLTexture> moments[]={[dev newTextureWithDescriptor:tex],[dev newTextureWithDescriptor:tex]};
        require(volumes[0]&&volumes[1]&&moments[0]&&moments[1],"Irradiance textures");
        constexpr unsigned samples[]={96,224,480},quick[]={24,48,96};
        constexpr unsigned passes=sizeof(samples)/sizeof(*samples);
        for(unsigned pass=0;pass<passes;pass++){
            for(unsigned z=0;z<Z;z+=2)@autoreleasepool {
                auto b=[queue commandBuffer];
                auto e=[b computeCommandEncoder];
                [e setComputePipelineState:light];
                simd_uint4 params={z,pass,draft?quick[pass]:samples[pass],0};
                [e setBuffer:faces offset:0 atIndex:0];
                [e setBytes:&params length:sizeof(params) atIndex:1];
                [e setAccelerationStructure:accel atBufferIndex:2];
                [e setBuffer:sourceGrid offset:0 atIndex:4];
                [e setTexture:volumes[(pass+1)%2] atIndex:0];
                [e setTexture:volumes[pass%2] atIndex:1];
                [e setTexture:moments[(pass+1)%2] atIndex:2];
                [e setTexture:moments[pass%2] atIndex:3];
                [e setTexture:sheet atIndex:4];
                [e dispatchThreads:MTLSizeMake(X,Y,2) threadsPerThreadgroup:MTLSizeMake(8,8,1)];
                [e endEncoding];submit(b);
            }
            printf("Directional transport %u/%u in %.2fs\n",pass+1,passes,elapsed());
        }
        cmd=[queue commandBuffer];
        auto smooth=[cmd computeCommandEncoder];
        [smooth setComputePipelineState:filter];
        [smooth setTexture:volumes[(passes-1)%2] atIndex:0];
        [smooth setTexture:volumes[passes%2] atIndex:1];
        [smooth setTexture:moments[(passes-1)%2] atIndex:2];
        [smooth setTexture:moments[passes%2] atIndex:3];
        [smooth dispatchThreads:MTLSizeMake(X,Y,Z) threadsPerThreadgroup:MTLSizeMake(8,8,1)];
        [smooth endEncoding];submit(cmd);
        auto volumeData=[NSMutableData dataWithLength:X*Y*Z*4];
        auto writeVolume=[&](id<MTLTexture> t,NSString* name){
            [t getBytes:volumeData.mutableBytes bytesPerRow:X*4 bytesPerImage:X*Y*4
                fromRegion:MTLRegionMake3D(0,0,0,X,Y,Z) mipmapLevel:0 slice:0];
            save(volumeData,out,name);
        };
        writeVolume(volumes[passes%2],@"GI.bin");writeVolume(moments[passes%2],@"Moment.bin");
        printf("GI + direction %dx%dx%d, %.2fs\n",X,Y,Z,elapsed());
        // Ground.bin and Sun.bin share the old 2048 rows plus the
        // quarter-metre tiles for the new floors. Keep dispatch strips whole.
        constexpr unsigned floorRows=2560;
        static_assert(floorRows%32==0);
        auto floorBytes=[dev newBufferWithLength:8192*floorRows*4 options:MTLResourceStorageModeShared];
        auto temp=[dev newBufferWithLength:floorBytes.length options:MTLResourceStorageModePrivate];
        auto sunlight=[dev newBufferWithLength:8192*floorRows options:MTLResourceStorageModeShared];
        require(floorBytes&&temp&&sunlight,"Ground map allocation");
        for(unsigned y=0;y<floorRows;y+=32)@autoreleasepool {
            simd_uint2 params={y,draft?48u:256u};
            auto b=[queue commandBuffer];
            auto e=[b computeCommandEncoder];
            [e setComputePipelineState:floorMap];
            [e setBuffer:floorBytes offset:0 atIndex:0];
            [e setBytes:&params length:sizeof(params) atIndex:1];
            [e setAccelerationStructure:accel atBufferIndex:2];
            [e setBuffer:faces offset:0 atIndex:3];
            [e setBuffer:sourceGrid offset:0 atIndex:4];
            [e setBuffer:sunlight offset:0 atIndex:5];
            [e setTexture:volumes[passes%2] atIndex:0];
            [e setTexture:moments[passes%2] atIndex:1];
            [e setTexture:sheet atIndex:2];
            [e dispatchThreads:MTLSizeMake(8192,32,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)];
            [e endEncoding];submit(b);
        }
        for(unsigned n=1;n<=2;n++){
            auto b=[queue commandBuffer];
            auto e=[b computeCommandEncoder];
            [e setComputePipelineState:clean];
            [e setBuffer:n==1?floorBytes:temp offset:0 atIndex:0];
            [e setBuffer:n==1?temp:floorBytes offset:0 atIndex:1];
            [e setBytes:&n length:sizeof(n) atIndex:2];
            [e dispatchThreads:MTLSizeMake(8192,floorRows,1) threadsPerThreadgroup:MTLSizeMake(16,16,1)];
            [e endEncoding];submit(b);
        }
        save([NSData dataWithBytes:floorBytes.contents length:floorBytes.length],out,@"Ground.bin");
        save([NSData dataWithBytes:sunlight.contents length:sunlight.length],out,@"Sun.bin");
        printf("Surface irradiance & contact 8192x%u RGBA8, direct solar R8, %.2fs\n",floorRows,elapsed());
        NSData* layout=[NSData dataWithContentsOfFile:[in stringByAppendingPathComponent:@"Layout.bin"]];
        if(layout){
            require(layout.length>=16,"Missing chart header");
            auto h=static_cast<const uint32_t*>(layout.bytes);
            uint32_t w=h[0],height=h[1],n=h[2];
            require(w==8192 && height>0 && height<=4096 && height%256==0 && n>0 && layout.length==16+64ull*n,
                    "Unsupported chart layout");
            size_t bytes=size_t(w)*height*4;
            auto ids=[dev newBufferWithLength:bytes options:MTLResourceStorageModeShared];
            auto fields=[dev newBufferWithBytes:h+4 length:64ull*n options:MTLResourceStorageModeShared];
            auto raw=[dev newBufferWithLength:bytes options:MTLResourceStorageModePrivate];
            auto filtered=[dev newBufferWithLength:bytes options:MTLResourceStorageModeShared];
            require(ids&&fields&&raw&&filtered,"Chart allocation failed");
            auto owner=static_cast<uint32_t*>(ids.contents);
            std::fill(owner,owner+size_t(w)*height,0);
            for(uint32_t i=0;i<n;i++){
                auto rect=h+4+16*i+12;
                unsigned x=rect[0],y=rect[1],rw=rect[2],rh=rect[3];
                require(x<w && y<height && rw>=2 && rh>=2 && rw<=w-x && rh<=height-y,"Atlas rectangle exceeds sheet");
                for(unsigned j=0;j<rh;j++){
                    auto row=owner+x+w*(y+j);
                    for(unsigned k=0;k<rw;k++){
                        require(row[k]==0,"Overlapping atlas rectangles");
                        row[k]=i+1;
                    }
                }
            }
            auto panels=pipeline(@"bakePanels");
            auto denoise=pipeline(@"cleanPanels");
            for(uint32_t y=0;y<height;y+=32)@autoreleasepool{
                simd_uint2 params={y,draft?32u:192u};
                auto b=[queue commandBuffer];
                auto e=[b computeCommandEncoder];
                [e setComputePipelineState:panels];
                [e setBuffer:faces offset:0 atIndex:0];
                [e setBytes:&params length:sizeof(params) atIndex:1];
                [e setAccelerationStructure:accel atBufferIndex:2];
                [e setBuffer:fields offset:0 atIndex:3];
                [e setBuffer:sourceGrid offset:0 atIndex:4];
                [e setBuffer:ids offset:0 atIndex:5];
                [e setBuffer:raw offset:0 atIndex:6];
                [e setTexture:volumes[passes%2] atIndex:0];
                [e setTexture:moments[passes%2] atIndex:1];
                [e setTexture:sheet atIndex:2];
                [e dispatchThreads:MTLSizeMake(8192,32,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)];
                [e endEncoding];submit(b);
            }
            auto cb=[queue commandBuffer];
            auto simple=[cb computeCommandEncoder];
            [simple setComputePipelineState:denoise];
            [simple setBuffer:raw offset:0 atIndex:0];
            [simple setBuffer:filtered offset:0 atIndex:1];
            [simple setBuffer:ids offset:0 atIndex:2];
            [simple setBytes:&height length:sizeof(height) atIndex:3];
            [simple dispatchThreads:MTLSizeMake(w,height,1) threadsPerThreadgroup:MTLSizeMake(8,8,1)];
            [simple endEncoding];submit(cb);
            save([NSData dataWithBytesNoCopy:filtered.contents length:bytes freeWhenDone:NO],out,@"Panels.bin");
            printf("Static panels %u charts, %ux%u RGBA8, %.2fs total\n",n,w,height,elapsed());
        }
    }
}
