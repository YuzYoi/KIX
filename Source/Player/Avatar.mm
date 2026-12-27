#import "Avatar.hpp"
#include "Rig.hpp"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <stdexcept>

namespace kix {
namespace {
using namespace player;
using V4=simd_float4;
struct Placement {
    V4 origin;         // renderer XYZ and third-person flag
    V4 axes;           // cos, sin, local floor slopes along right and forward
    V4 left, right;    // heels above floor, left.w = opacity, right.w = self shadow enabled
    V4 leftToe, rightToe;
    V4 head;           // animated head centre and horizontal radius
    V4 heights;        // hips, shoulders, half head height, eye level at rest
    V4 scale;          // garment scale in XYZ and total height
    V4 iris[2];        // centre and reciprocal radii of each moving iris, bind XZ
};
static_assert(sizeof(Placement)==176 && sizeof(Rig::skin)<4096);
static_assert(offsetof(Vertex,normal)==12 && offsetof(Vertex,color)==24 &&
              offsetof(Vertex,joints)==28 && offsetof(Vertex,weights)==32 &&
              offsetof(Vertex,material)==36);

void require(bool ok, const char* reason, NSError* error=nil){
    if(!ok)throw std::runtime_error(error?error.localizedDescription.UTF8String:reason);
}

// Reject a truncated or mismatched build before its indices or joint numbers
// can be used as GPU addresses. The buffer is a private copy of NASA.bin.
struct Mesh {
    id<MTLBuffer> data;
    Header info{};
    V4 iris[2]{};
    NSUInteger offset=0;
    void load(id<MTLDevice> d, NSString* name){
        NSError* err=nil;
        NSData* file=[NSData dataWithContentsOfFile:name options:NSDataReadingMappedIfSafe error:&err];
        require(file.length>=sizeof(info),"Missing NASA mesh header",err);
        memcpy(&info,file.bytes,sizeof(info));
        require(!memcmp(info.magic,"NASA",4) && info.version==1 && info.reserved==0 &&
                info.vertexStride==sizeof(Vertex) && info.jointCount==jointCount &&
                info.vertexCount && info.bodyCount && info.indexCount>info.bodyCount &&
                !(info.indexCount%3) && !(info.bodyCount%3),"Invalid NASA mesh layout");
        offset=sizeof(Vertex)*info.vertexCount;
        NSUInteger bytes=offset+sizeof(uint32_t)*info.indexCount;
        require(file.length==sizeof(info)+bytes && bytes<=d.maxBufferLength,"Invalid NASA mesh size");
        data=[d newBufferWithBytes:static_cast<const uint8_t*>(file.bytes)+sizeof(info)
                          length:bytes options:MTLResourceStorageModeShared];
        require(data!=nil,"Cannot allocate NASA mesh");
        data.label=@"NASA skinned geometry";
        auto v=static_cast<Vertex*>(data.contents);
        using V2=simd_float2;
        V2 low[2]={{5,5},{5,5}},high[2]={{-5,-5},{-5,-5}};
        for(unsigned i=0;i<info.vertexCount;++i){
            auto& a=v[i];
            unsigned sum=0;
            for(int j=0;j<4;++j){
                require(a.joints[j]<jointCount,"Invalid NASA joint");
                sum+=a.weights[j];
            }
            float n2=0;
            for(int j=0;j<3;++j){
                require(std::abs(a.position[j])<4.f,"Invalid NASA vertex");
                n2+=a.normal[j]*a.normal[j];
            }
            require(n2>.25f && n2<2.f && sum==255 && a.material[0]<=7 &&
                    a.color[3]==255,"Invalid NASA surface");
            if(a.material[0]!=2)a.material[3]=0;
            if(a.material[0]==3 && (a.joints[0]==28 || a.joints[0]==29)){
                unsigned j=a.joints[0]-28;
                V2 p={a.position[0],a.position[2]};
                low[j]=simd_min(low[j],p);
                high[j]=simd_max(high[j],p);
            }
        }
        for(int j=0;j<2;j++){
            if(simd_all(high[j]>low[j]+.001f)){
                iris[j].xy=(low[j]+high[j])*.5f;
                iris[j].zw=2.f/(high[j]-low[j]);
            }
        }
        // Hair stores its direction in the fourth byte. Other materials
        // reuse it for the head mask when the follow camera hits a wall.
        auto index=reinterpret_cast<const uint32_t*>(v+info.vertexCount);
        for(unsigned i=0;i<info.indexCount;++i){
            require(index[i]<info.vertexCount,"Invalid NASA index");
            if(i>=info.bodyCount && v[index[i]].material[0]!=2)v[index[i]].material[3]=1;
        }
    }
};

struct Pipelines {
    id<MTLRenderPipelineState> surface, contact;
    void build(id<MTLDevice> d, id<MTLLibrary> lib, unsigned samples){
        auto values=[MTLFunctionConstantValues new];
        bool tags=samples>1;
        [values setConstantValue:&tags type:MTLDataTypeBool atIndex:0];
        auto make=[&](NSString* vs, NSString* fs, bool multiply){
            NSError* error=nil;
            auto desc=[MTLRenderPipelineDescriptor new];
            desc.label=fs;
            desc.rasterSampleCount=samples;
            desc.depthAttachmentPixelFormat=MTLPixelFormatDepth32Float;
            desc.vertexFunction=[lib newFunctionWithName:vs];
            desc.fragmentFunction=[lib newFunctionWithName:fs constantValues:values error:&error];
            require(desc.vertexFunction && desc.fragmentFunction,"Missing NASA shader",error);
            auto c=desc.colorAttachments[0];
            c.pixelFormat=MTLPixelFormatRG11B10Float;
            if(multiply){
                // Single-source destination modulation. Attachment 1 holds
                // an independent R8 motion label, never a second blend input.
                c.blendingEnabled=YES;
                c.sourceRGBBlendFactor=MTLBlendFactorZero;
                c.destinationRGBBlendFactor=MTLBlendFactorSourceColor;
            }
            if(tags)desc.colorAttachments[1].pixelFormat=MTLPixelFormatR8Unorm;
            auto pso=[d newRenderPipelineStateWithDescriptor:desc error:&error];
            require(pso!=nil,"Cannot create NASA pipeline",error);
            return pso;
        };
        surface=make(@"avatarVertex",@"avatarSurface",false);
        contact=make(@"contactVertex",@"avatarContact",true);
    }
};
} // namespace

struct Avatar::State {
    Mesh mesh;
    player::Rig rig;
    Pipelines single, multi;
    id<MTLDepthStencilState> writeZ, testZ, sunZ;
    id<MTLRenderPipelineState> caster;
    id<MTLTexture> shadow;
    Placement placement{};
    bool prepared=false;
    bool update(const AvatarPose&);
};
Avatar::Avatar()=default;
Avatar::~Avatar()=default;

void Avatar::load(id<MTLDevice> device, unsigned samples, NSString* shader, NSString* mesh){
    require(device && (samples==1 || samples==4) && [device supportsTextureSampleCount:samples],
            "Unsupported NASA sample count");
    auto next=std::make_unique<State>();
    next->mesh.load(device,mesh);
    NSError* error=nil;
    NSString* code=[NSString stringWithContentsOfFile:shader encoding:NSUTF8StringEncoding error:&error];
    require(code.length,"Missing Player.metal",error);
    auto lib=[device newLibraryWithSource:code options:nil error:&error];
    require(lib!=nil,"Cannot compile Player.metal",error);
    next->single.build(device,lib,1);
    if(samples>1)next->multi.build(device,lib,samples);
    auto z=[MTLDepthStencilDescriptor new];
    z.depthCompareFunction=MTLCompareFunctionGreater;
    z.depthWriteEnabled=NO;
    next->testZ=[device newDepthStencilStateWithDescriptor:z];
    z.depthWriteEnabled=YES;
    next->writeZ=[device newDepthStencilStateWithDescriptor:z];
    z.depthCompareFunction=MTLCompareFunctionLess;
    next->sunZ=[device newDepthStencilStateWithDescriptor:z];
    require(next->testZ && next->writeZ && next->sunZ,"Cannot create NASA depth states");

    // The same command queue consumes this depth field before the next
    // frame overwrites it. No colour target, MSAA or CPU copy is needed.
    auto map=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:MTLPixelFormatDepth16Unorm
                                 width:512 height:512 mipmapped:NO];
    map.usage=MTLTextureUsageShaderRead|MTLTextureUsageRenderTarget;
    map.storageMode=MTLStorageModePrivate;
    next->shadow=[device newTextureWithDescriptor:map];
    require(next->shadow!=nil,"Cannot allocate NASA shadow depth");
    next->shadow.label=@"NASA local sun depth";
    auto caster=[MTLRenderPipelineDescriptor new];
    caster.label=@"NASA local occluders";
    caster.depthAttachmentPixelFormat=map.pixelFormat;
    caster.vertexFunction=[lib newFunctionWithName:@"avatarCaster"];
    require(caster.vertexFunction!=nil,"Missing NASA caster shader");
    next->caster=[device newRenderPipelineStateWithDescriptor:caster error:&error];
    require(next->caster!=nil,"Cannot create NASA occlusion pipeline",error);
    state=std::move(next);
}

bool Avatar::State::update(const AvatarPose& p){
    // The tower places a moving telephoto lens, not a walking eye.
    if(p.z>40.)return false;
    player::Motion motion{};
    motion.x=p.x; motion.y=p.y; motion.z=p.z;
    motion.yaw=p.yaw; motion.pitch=p.pitch; motion.time=p.time;
    motion.carried=p.carried; motion.reset=p.reset;
    motion.slopeX=p.slopeX; motion.slopeY=p.slopeY;
    motion.beltX=p.beltX; motion.beltY=p.beltY;
    motion.firstPerson=!p.thirdPerson;
    motion.eyeYaw=p.eyeYaw; motion.eyePitch=p.eyePitch;
    motion.facingLens=p.thirdPerson && p.facingLens;
    rig.update(motion);
    // Keep gait phase continuous across the cull and first/third person
    // switches. Looking towards the horizon costs no render commands.
    if(!(p.opacity>0.f) || (!p.thirdPerson && p.pitch>-.15))return false;

    float c=std::cos(p.yaw),sn=std::sin(p.yaw);
    float dx=c*p.slopeX-sn*p.slopeY, dy=sn*p.slopeX+c*p.slopeY;
    auto foot=[&](simd_float3 f){
        return V4{f.x,f.y,std::max(0.f,f.z-dx*f.x-dy*f.y),0.f};
    };
    // The tread in legs.py runs from -51 to +54 mm about a rest
    // contact at +12 mm. Let the rear shadow follow the heel-strike
    // pad while its soft centre stays inboard. The forefoot rolls on
    // a second bone and flares laterally by nine millimetres.
    auto shoe=[&](simd_float3 f,int j,float side,V4& heel,V4& toe){
        auto heelAxis=rig.skin[j].columns[1].xyz;
        auto toeAxis=rig.skin[j+1].columns[1].xyz;
        auto out=rig.skin[j+1].columns[0].xyz;
        heel=foot(f-.044f*heelAxis);
        heel.z=std::min(heel.z,foot(f-.063f*heelAxis).z);
        auto ball=f+.042f*heelAxis;
        toe=foot(ball+.005f*toeAxis+.009f*side*out);
        toe.z=std::min(toe.z,foot(ball).z);
    };
    constexpr float halfHead=.5f*player::headHeight;
    Placement model={{float(p.x),float(p.z),-float(p.y),p.thirdPerson?1.f:0.f},
                     {c,sn,dx,dy},{},{},{},{},{},
                     {player::hipHeight,player::shoulderHeight,halfHead,player::eyeHeight},
                     simd_make_float4(player::modelBodyScaleXYZ,player::modelHeight),
                     {mesh.iris[0],mesh.iris[1]}};
    model.head=simd_mul(rig.skin[4],V4{0,.009f,player::modelHeight-halfHead,1.f});
    model.head.w=.5f*player::headWidth;
    shoe(rig.leftFoot,11,-1.f,model.left,model.leftToe);
    shoe(rig.rightFoot,7,1.f,model.right,model.rightToe);
    model.left.w=std::min(p.opacity,1.f);
    placement=model;
    return true;
}

void Avatar::prepare(id<MTLCommandBuffer> cmd,const AvatarPose& p){
    require(state && cmd,"NASA prepare before load");
    auto& s=*state;
    s.prepared=true;
    s.placement.left.w=0.f;
    if(!s.update(p))return;
    s.placement.right.w=1.f;
    auto pass=[MTLRenderPassDescriptor renderPassDescriptor];
    auto depth=pass.depthAttachment;
    depth.texture=s.shadow;
    depth.loadAction=MTLLoadActionClear;
    depth.clearDepth=1.;
    depth.storeAction=MTLStoreActionStore;
    auto enc=[cmd renderCommandEncoderWithDescriptor:pass];
    enc.label=@"NASA self shadow";
    [enc setDepthStencilState:s.sunZ];
    [enc setRenderPipelineState:s.caster];
    [enc setVertexBytes:&s.placement length:sizeof(s.placement) atIndex:8];
    [enc setVertexBuffer:s.mesh.data offset:0 atIndex:9];
    [enc setVertexBytes:s.rig.skin.data() length:sizeof(s.rig.skin) atIndex:10];
    [enc drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:s.mesh.info.indexCount
                     indexType:MTLIndexTypeUInt32 indexBuffer:s.mesh.data indexBufferOffset:s.mesh.offset];
    [enc endEncoding];
}

Avatar::Counts Avatar::draw(id<MTLRenderCommandEncoder> enc, const AvatarPose& p, bool ms){
    require(state && enc,"NASA draw before load");
    auto& s=*state;
    auto& pipe=ms?s.multi:s.single;
    require(pipe.surface!=nil,"NASA draw with unconfigured sample count");
    bool prepared=s.prepared;
    s.prepared=false;
    if(prepared ? s.placement.left.w<=0.f : !s.update(p))return {};
    const auto& model=s.placement;
    [enc setFragmentTexture:s.shadow atIndex:31];
    [enc setVertexBytes:&model length:sizeof(model) atIndex:8];
    [enc setFragmentBytes:&model length:sizeof(model) atIndex:8];
    [enc setVertexBytes:s.rig.skin.data() length:sizeof(s.rig.skin) atIndex:10];
    [enc setRenderPipelineState:pipe.contact];
    [enc setDepthStencilState:s.testZ];
    [enc drawPrimitives:MTLPrimitiveTypeTriangleStrip vertexStart:0 vertexCount:4];
    [enc setRenderPipelineState:pipe.surface];
    [enc setDepthStencilState:s.writeZ];
    [enc setVertexBuffer:s.mesh.data offset:0 atIndex:9];
    unsigned count=p.thirdPerson?s.mesh.info.indexCount:s.mesh.info.bodyCount;
    [enc drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:count indexType:MTLIndexTypeUInt32
                   indexBuffer:s.mesh.data indexBufferOffset:s.mesh.offset];
    return {2u+unsigned(prepared),2+count/3+(prepared?s.mesh.info.indexCount/3:0)};
}
} // namespace kix
