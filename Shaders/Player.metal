#include <metal_stdlib>
using namespace metal;

// The supplied NASA.webp, xk.PNG, three-quarter portrait and eight-view sheet
// guide the character's colours, materials and expression.
// The room photos constrain the overhead fill and contact softness.
// Surface roughness, reflectance and light sizes are artistic estimates.
// References/04_Station/Approach/02_nkh_6.jpg
// https://www.nankai.co.jp/sites/default/files/2026-01/machi_KansaiAirportTerminal.jpg
// References/03_Renovation/KIX_Phase4_Opened/04_phase4_5.jpg
// https://prtimes.jp/main/html/rd/p/000000391.000045236.html
// Compiled separately from Terminal.metal. Mirror Frame up to site.
struct View {
    float4 eye, right, up, forward, floor, flags, jitter;
    float4 deck, runwayA, runwayB, site;
};
struct Placement {
    float4 origin, axes, left, right, leftToe, rightToe, head, heights, scale;
    float4 iris[2];
};
struct SkinVertex {
    packed_float3 p, n;
    uchar4 color, joints, weights, material;
};
static_assert(sizeof(SkinVertex)==40,"NASA.bin v1 vertex stride");
enum Fabric : uint { Cloth, Skin, Hair, Iris, Ink, Glint, Sole, MetalTrim };

float3 toScene(float3 p, float2 cs){
    // Blender +Y forward, then Rz(-yaw), then (X,Z,-Y).
    return float3(dot(p.xy,cs),p.z,p.x*cs.y-p.y*cs.x);
}
float4 project(float3 r, constant View& cam){
    float4 p=float4(dot(r,cam.right.xyz)/cam.right.w,dot(r,cam.up.xyz)/cam.up.w,
                    cam.forward.w,dot(r,cam.forward.xyz));
    p.xy+=cam.jitter.xy*float2(2,-2)*p.w;
    return p;
}

constant bool withLabels [[function_constant(0)]];
struct Tint {
    half4 color [[color(0)]];
    half tag [[color(1),function_constant(withLabels)]];
    uint mask [[sample_mask]];
};
// A hand may overlap a train, not just static scenery. At least one of four
// samples labelled 4 gives a resolved byte in [1,192] for ANY other samples,
// including 255. Terminal.resolve rejects that interval as non-rigid edges.
constant half deforming=4.h/255.h;

// Same coverage through every layer of the hair and eyes. Independent alpha
// per triangle would make a half-hidden head opaque where the layers overlap.
uint coverage(float a, float2 pixel){
    if(a>=1.f)return 0xffffffffu;
    float2 cell=floor(pixel);
    float noise=fract(52.982f*fract(dot(cell,float2(.06711056f,.00583715f))));
    if(!withLabels)return a>noise?1u:0u;
    uint n=uint(a*4.f+noise);
    uint start=(uint(cell.x)+3u*uint(cell.y))&3u;
    uint bits=((1u<<n)-1u)<<start;
    return (bits|(bits>>4u))&15u;
}

constant float2 ray=float2(.51f,.32f);
float4x4 skinMatrix(SkinVertex v,constant float4x4* palette){
    float4 w=float4(v.weights)/255.f;
    float4x4 m=palette[v.joints.x]*w.x;
    if(v.weights.y)m+=palette[v.joints.y]*w.y;
    if(v.weights.z)m+=palette[v.joints.z]*w.z;
    if(v.weights.w)m+=palette[v.joints.w]*w.w;
    return m;
}

// Orthographic projection in the character's neighbourhood, aligned with
// the terminal's sun. Work in metres relative to the feet, including at T2.
float3 casterPoint(float3 local,float height){
    float2 plane=local.xz+(.5f*height-local.y)*ray;
    return float3(plane/.71f,(1.38f-local.y)/1.72f);
}
vertex float4 avatarCaster(uint i [[vertex_id]],constant Placement& model [[buffer(8)]],
                            device const SkinVertex* vertices [[buffer(9)]],
                            constant float4x4* palette [[buffer(10)]]){
    SkinVertex v=vertices[i];
    float3 p=(skinMatrix(v,palette)*float4(float3(v.p),1)).xyz;
    return float4(casterPoint(toScene(p,model.axes.xy),model.scale.w),1.f);
}

struct Surface {
    float4 position [[position]];
    float3 local [[centroid_perspective]];
    float3 rest [[centroid_perspective]];
    half3 normal [[centroid_perspective]];
    half3 detail [[centroid_perspective]]; // hair tangent or moving cornea coordinates
    half3 chart [[centroid_perspective]];  // circular cross-section and height, or skin scatter
    half3 base [[centroid_perspective]];
    half2 finish [[centroid_perspective]];
    uint kind [[flat]];
    float alpha [[flat]];
};

// Dynamic proximity fills in contacts that cannot be baked in the bind
// pose. Evaluate the blocked part of the receiving hemisphere at vertices.
// An ellipsoid covers the jaw and cheek, a capsule follows the forearm.
float blocked(float3 n,float3 delta,float radius){
    float d=sqrt(max(1.e-8f,dot(delta,delta)));
    float facing=saturate(.27f+.83f*dot(n,delta)/d);
    return facing*(1.f-smoothstep(.82f,1.92f,d/radius));
}
float sleeveBlock(float3 p,float3 n,float3 elbow,float3 wrist,float r){
    float3 v=wrist-elbow;
    float t=saturate(dot(p-elbow,v)/max(.00001f,dot(v,v)));
    return blocked(n,elbow+t*v-p,r);
}

vertex Surface avatarVertex(uint i [[vertex_id]], constant View& cam [[buffer(1)]],
                            constant Placement& model [[buffer(8)]],
                            device const SkinVertex* vertices [[buffer(9)]],
                            constant float4x4* palette [[buffer(10)]]){
    SkinVertex v=vertices[i];
    float4x4 skin=skinMatrix(v,palette);
    float3 rest=float3(v.p),p=(skin*float4(rest,1.f)).xyz;
    float3 local=toScene(p,model.axes.xy);
    // Cofactors handle non-uniform scales on eyelids and flexible joints.
    float3 x=skin[0].xyz,y=skin[1].xyz,z=skin[2].xyz;
    float3 n=float3x3(cross(y,z),cross(z,x),cross(x,y))*float3(v.n);
    n*=rsqrt(max(dot(n,n),1.e-15f));
    uint k=v.material.x;
    float3 tangent=0.f;
    float3 chart=0.f;
    float3 eye=cam.eye.xyz-model.origin.xyz;
    float headZ=1.f+(rest.z-model.scale.w)*.5f/model.heights.z;
    if(k==Hair){
        // Decode the root-to-tip angle in the bind normal's tangent plane
        // before skinning. Averaging angles across a seam would reverse it.
        float3 a=normalize(float3(v.n));
        float3 u=normalize(cross(abs(a.z)<.9f?float3(0,0,1):float3(0,1,0),a));
        float3 b=cross(a,u);
        float phi=(float(v.material.w)-1.f)*(2.f*M_PI_F/255.f);
        float3 t=v.material.w?u*cos(phi)+b*sin(phi):-b;
        tangent=toScene(float3x3(x,y,z)*t,model.axes.xy);
        // Interpolate a unit circle across the last and first vertices
        // of each section. A linear angle would leave a stripe at the seam.
        float a0=(2.f*M_PI_F/255.f)*float(v.material.y);
        chart=float3(cos(a0),sin(a0),saturate(headZ));
    }else if(k==Skin && v.material.w){
        // The sculpt's shallow nose bridge needs a wider diffuse lobe
        // than the cheek. Fit in bind space so the tint follows a nod.
        float2 d=float2(rest.x,headZ-.212f)/float2(.013f,.026f);
        chart.x=exp2(-dot(d,d))*smoothstep(.12f,.16f,rest.y);
        // Separate the exposed neck and lip fold from the broad cheeks.
        // These masks deform with the head, including during a blink.
        chart.y=smoothstep(-.23f,-.12f,headZ)*(1.f-smoothstep(.02f,.13f,headZ))*
                (1.f-smoothstep(.054f,.10f,length(rest.xy)));
        // The mouth was sculpted as part of the cheek. Follow its bind
        // coordinates through a smile, and reduce the cavity return when
        // the upper and lower rows meet. See face._lip and Rig.expression.
        float mouthU=abs(rest.x)/.028f;
        chart.z=(1.f-smoothstep(.99f,1.14f,mouthU))*
                (1.f-smoothstep(.064f,.081f,abs(headZ-.102f)))*smoothstep(.09f,.12f,rest.y);
        if(chart.z>.001f){
            float opening=1.f-saturate(length(palette[32][3].xyz-palette[4][3].xyz)/.0828f);
            tangent=float3(smoothstep(.48f,1.f,mouthU),smoothstep(.114f,.165f,headZ),opening);
        }
    }else if(k==Cloth && rest.z>.82f*model.heights.x){
        float3 jaw=model.head.xyz-p;
        jaw.z-=.012f;
        jaw.xy*=float2(.92f,.95f);
        chart.x=blocked(n,jaw,.175f);
        uint j=v.joints.x;
        bool sleeve=j>=13 && j<=18;
        // Chart Z separates the gathered waistband from a moving cuff
        // crossing it. The top welt follows the shell as a knee lifts.
        if(!sleeve){
            float ht=rest.z/model.scale.z;
            float band=1.f-smoothstep(.0015f,.011f,abs(ht-.3585f));
            chart.z=1.f+band;
        }
        float side=rest.x>0.f?1.f:-1.f;
        if(!sleeve){
            uint k0=side>0.f?14:17;
            float3 e=float3(side*.153f,0,.489f)*model.scale.xyz;
            float3 w=float3(side*.149f,.040f,.363f)*model.scale.xyz;
            float3 h=float3(side*.149f,.063f,.311f)*model.scale.xyz;
            float3 elbow=(palette[k0]*float4(e,1)).xyz;
            float3 wrist=(palette[k0+1]*float4(w,1)).xyz;
            float3 palm=(palette[k0+1]*float4(h,1)).xyz;
            chart.y=max(sleeveBlock(p,n,elbow,wrist,.050f),
                        sleeveBlock(p,n,wrist,palm,.038f));
        }else{
            float3 hip=(palette[0]*float4(0,0,model.heights.x,1)).xyz;
            float3 chest=(palette[2]*float4(0,0,model.heights.y-.052f,1)).xyz;
            chart.y=sleeveBlock(p,n,hip,chest,.094f);
        }
    }else if(k==Iris && v.joints.x==4){
        // The upper eyelid rolls forward as the eyes close. Carry its
        // curved contact on the white of the eye through a partial blink.
        uint j=rest.x>0.f?0:1;
        float4 iris=model.iris[j];
        float2 coord=(rest.xz-iris.xy)*iris.zw;
        coord.x=abs(coord.x)*.5f;
        float closed=saturate(length(palette[26+j][3].xyz-palette[4][3].xyz)/.243f);
        chart.xy=float2(coord.x,coord.y+.28f*coord.x*coord.x+.82f*closed);
        // The outer canthus is lower than the inside of the lid.
        chart.z=smoothstep(.007f,.042f,abs(rest.x)-abs(iris.x));
    }else if(k==Iris && (v.joints.x==28 || v.joints.x==29)){
        // Express the viewer and overhead source in the turning eye's
        // tangent plane. A finite ceiling panel stays visible as the pupil
        // rotates, with parallax across the two curved corneas.
        float4 iris=model.iris[v.joints.x-28];
        float3 u=toScene(normalize(x),model.axes.xy);
        float3 b=toScene(normalize(z),model.axes.xy);
        float3 view=normalize(eye-local);
        float3 sun=normalize(float3(ray.x,1.f,ray.y));
        float2 shift=.33f*float2(dot(view,u),dot(view,b))+.10f*float2(dot(sun,u),dot(sun,b));
        chart.xy=(rest.xz-iris.xy)*iris.zw;
        tangent=float3(chart.xy-shift,iris.z>0.f?1.f:0.f);
    }
    float alpha=model.left.w;
    if(model.origin.w<.5f){
        // Draw the collar behind the eye without detaching the shoes.
        // Keep the original world position for lighting and self-shadow.
        bool4 forearm=(v.joints==14)|(v.joints==15)|(v.joints==17)|(v.joints==18)|(v.joints>=44);
        float arm=dot(float4(v.weights)/255.f,select(float4(0),float4(1),forearm));
        float t=saturate((rest.z-.093f*model.scale.z)/(model.heights.y-.145f*model.scale.z));
        float chest=t*t*(3.f-2.f*t);
        float along=dot(eye.xz,float2(model.axes.y,-model.axes.x));
        float behind=.275f*model.scale.y+.25f*model.scale.z*max(0.f,cam.up.w-.67f)-along;
        float elbow=smoothstep(.359f,.503f,rest.z/model.scale.z);
        p.y+=mix(-behind*chest,-.056f*model.scale.y-.22f*behind*elbow,arm);
    }else if(k==Hair || v.material.w){
        float distance=length(eye-toScene(model.head.xyz,model.axes.xy));
        alpha*=smoothstep(1.21f*model.head.w+.05f,1.57f*model.head.w+.12f,distance);
    }
    float4 clip=project(toScene(p,model.axes.xy)-eye,cam);
    if(alpha<=0.f)clip=float4(0,0,2,1);
    float3 srgb=float3(v.color.rgb)/255.f;
    float3 base=select(powr((srgb+.055f)/1.055f,float3(2.4f)),srgb/12.92f,srgb<=.04045f);
    return {clip,local,rest,half3(toScene(n,model.axes.xy)),half3(tangent),half3(chart),half3(base),
            half2(v.material.yz)/255.h,k,alpha};
}

// Same trilinear cells as Tools/Bake/Lighting.metal and Terminal.gridUV.
// XYZ here are renderer axes. T2 occupies two overlapping halves of the
// atlas. Unlike the tiled ground lightmap this field follows visitors in Z.
float4 lightCell(float3 p){
    float3 u;
    float weight;
    bool t2=p.z>=816.f && p.z<=1104.f && p.x>=416.f && p.x<=896.f && p.y<2.f;
    bool aero=p.z>=160.f && p.z<=284.f && p.x>=-56.f && p.x<=124.f && p.y<2.f;
    if(t2 || aero){
        float side;
        if(t2){
            bool east=p.x>=656.f;
            u=float3(1.f+(p.x-(east?656.f:416.f))*.625f,112.f+(p.z-816.f)*.5f,20.f+p.y);
            u=clamp(u,float3(.5f,112.5f,.5f),float3(151.5f,255.5f,21.5f));
            if(east)u.z+=22.f;
            side=min(min(p.x-416.f,896.f-p.x),min(p.z-816.f,1104.f-p.z));
        }else{
            u=float3(624.f+(p.x+56.f)*.8f,144.f+(p.z-144.f)*.8f,20.f+p.y);
            u=clamp(u,float3(624.5f,144.5f,.5f),float3(767.5f,255.5f,21.5f));
            side=min(min(p.x+56.f,124.f-p.x),284.f-p.z);
        }
        weight=min(side*.15f,min(.8f*(20.f+p.y),.33f*(2.f-p.y)));
    }else{
        float x=clamp(p.x,-224.f,224.f);
        u=float3(384.f+x+(p.x-x)*.25f,128.f+p.z-.5f*max(p.z-84.f,0.f),20.f+p.y);
        if(u.x<152.5f && u.y>111.5f)u.x=153.5f;
        if(u.x>623.5f && u.y>143.5f && u.z<22.5f)u.x=622.5f;
        bool inside=(abs(p.x)<166.f && p.z> -57.f && p.z< -3.f) ||
                    (p.x>264.f && p.x<308.f && p.z> -68.f && p.z< -31.f) ||
                    (p.z> -112.f && p.z< -80.f &&
                    ((p.x> -448.f && p.x< -320.f)||(p.x> -192.f && p.x< -104.f)));
        float low=(20.f+p.y)*(inside?5.f:1.f);
        weight=.15f*min(864.f-abs(p.x),min(min(128.f+p.z,172.f-p.z),min(24.f-p.y,low)));
    }
    return float4(u/float3(768,256,44),saturate(weight));
}

constexpr sampler linearEdge(coord::normalized,filter::linear,address::clamp_to_edge);
constexpr sampler solarDepth(coord::normalized,filter::linear,address::clamp_to_edge,
                             compare_func::less_equal);

float2 sunInRig(float2 cs){
    return float2(dot(ray,cs),ray.x*cs.y-ray.y*cs.x);
}
half pcf(depth2d<float> depth, float2 plane, float ref){
    float2 uv=plane*float2(.5f,-.5f)+.5f;
    float2 pitch=1.f/float2(depth.get_width(),depth.get_height());
    float2 a=pitch*float2(.695f,.25f),b=pitch*float2(-.25f,.695f);
    return half(.25f*(depth.sample_compare(solarDepth,uv-a,ref)+depth.sample_compare(solarDepth,uv+a,ref)
                     +depth.sample_compare(solarDepth,uv-b,ref)+depth.sample_compare(solarDepth,uv+b,ref)));
}
half visibility(depth2d<float> light, depth2d<float> wide, float3 p, float4 site){
    float2 plane=p.xz-p.y*ray;
    float2 uv=plane/144.f;
    float2 outer=(plane+float2(0,65))/float2(900,225);
    float ref=(52.f-p.y)/105.f;
    float d=max(abs(uv.x),abs(uv.y)),farD=max(abs(outer.x),abs(outer.y));
    // Matches the encoder's siteShade/near shade selection. A moving
    // character is absent from the static depth maps, so no normal push is
    // needed to prevent self-shadow acne on hair tips.
    if(site.z>0.f){
        float2 local=(plane-site.xy)/site.zw;
        float edge=max(abs(local.x),abs(local.y));
        float2 st=local*float2(.5f,-.5f)+.5f;
        float depth=(79.f-p.y)/112.f;
        if(site.z<1000.f){
            // T2 and Aeroplaza use the same texture at different scales.
            half nearV=edge<.998f?half(light.sample_compare(solarDepth,st,depth-.00036f)):1.h;
            if(edge<.973f)return nearV;
            half farV=farD<.96f?pcf(wide,outer,ref-.0011f):1.h;
            return mix(nearV,farV,half(smoothstep(.973f,.998f,edge)));
        }
        if(farD<.96f)return pcf(wide,outer,ref-.0011f);
        if(edge>1.f)return 1.h;
        return half(light.sample_compare(solarDepth,st,depth-.002f));
    }
    half nearV=d<1.f?pcf(light,uv,ref-.00047f):1.h;
    if(d<=.916f)return nearV;
    half farV=farD>=1.f?1.h:mix(pcf(wide,outer,ref-.0011f),1.h,half(smoothstep(.962f,1.f,farD)));
    return mix(nearV,farV,half(smoothstep(.916f,1.f,d)));
}
half skylight(float3 p){
    // Same historical Canyon transmission as the scene bake, not a new
    // field measurement. https://doi.org/10.2150/jieij1980.79.3_116
    float2 hit=p.xz+(8.04f-p.y)*ray;
    return p.y<8.04f && abs(hit.x)<202.f && hit.y>0.f && hit.y<26.8f?.4h:1.h;
}

// A small disk in the same sun projection as avatarCaster. Correct each
// comparison for the receiving tangent plane. The blocker distance gives
// a tighter penumbra at the eyelids than under the fringe or the chin.
constexpr sampler nearestDepth(coord::normalized,filter::nearest,address::clamp_to_edge);
constant float2 disk[]={
    float2(.09f,.29f),float2(-.35f,-.14f),float2(.49f,-.28f),float2(-.24f,.57f),
    float2(-.32f,-.68f),float2(.59f,.56f),float2(-.91f,.13f),float2(.90f,-.35f)};
half selfVisibility(depth2d<float> depth,float3 p,float3 n,float height){
    float3 mapped=casterPoint(p+.0025f*n,height);
    if(max(abs(mapped.x),abs(mapped.y))>.992f)return 1.h;
    float2 uv=mapped.xy*float2(.5f,-.5f)+.5f;
    float gap=max(0.f,mapped.z-depth.sample(nearestDepth,uv));
    float radius=.0048f+min(.016f,.15f*gap);
    float2 gradient=n.xz/max(.45f,dot(n,float3(ray.x,1,ray.y)));
    float acc=0;
    for(uint i=0;i<8;i++){
        float2 off=radius*disk[i];
        float ref=mapped.z+(dot(gradient,off)-.0018f)/1.72f;
        acc+=depth.sample_compare(solarDepth,uv+off*float2(1,-1)/1.42f,ref);
    }
    return half(acc*.125f);
}

// Match the terminal's box-projected reflection volumes. Sample a blurred
// mip for the hair sheen and a low mip for the curved, wet cornea.
struct Room { float4 eye,low,high; };
constexpr sampler roomLens(coord::normalized,filter::linear,mip_filter::linear);
half3 roomLight(float3 p,float3 r,float lod,constant Room* rooms,
                texturecube_array<half> cubes,half3 fallback){
    if(p.z>159.f || p.z< -117.f || (p.z>27.f && p.z<96.f && p.y> -8.46f))return fallback;
    uint id=p.z>95.6f?0:p.z>27.f?1:p.z>0.f?(p.y< -4.f?2:3):
            p.z> -49.f?4:p.z> -80.f?9:p.y> -6.f?8:abs(p.x)>144.f?7:p.z< -99.f?6:5;
    const Room room=rooms[id];
    if(room.eye.w>0.f)p.x-=room.eye.w*round((p.x-room.eye.x)/room.eye.w);
    float3 start=clamp(p,room.low.xyz+.02f,room.high.xyz-.02f);
    float3 bound=select(room.low.xyz,room.high.xyz,r>0.f);
    float3 t=abs(bound-start)/max(abs(r),float3(.0001f));
    float3 dir=start+r*min(min(t.x,t.y),t.z)-room.eye.xyz;
    half3 c=cubes.sample(roomLens,dir,id,level(lod)).rgb;
    return mix(fallback,min(half3(5.h),c),half(.73f*(1.f-smoothstep(.1f,3.f,length(p-start)))));
}
half power5(half x){half y=x*x;return x*y*y;}

// A broad source in a ceiling bay. The measured normals and roughness
// control the falloff. F0 is the dielectric reflectance at normal incidence.
half ggx(float3 n,float3 v,float3 l,float rough,float f0){
    float3 h=normalize(v+l+.00001f);
    float nv=max(.001f,dot(n,v)),nl=saturate(dot(n,l)),nh=saturate(dot(n,h));
    float a=max(.065f,rough*rough),a2=a*a;
    float t=1.f+nh*nh*(a2-1.f);
    float d=a2/(t*t+.000001f);
    float g=.5f/max(.001f,nl*mix(nv,1.f,a)+nv*mix(nl,1.f,a));
    float f=f0+(1.f-f0)*float(power5(half(1.f-saturate(dot(v,h)))));
    return half(min(2.2f,nl*d*g*f));
}

// An elliptical microfacet lobe aligned to the root-to-tip direction.
// The narrow longitudinal lobe moves as the camera or a lock turns.
half lockSpec(float3 n,float3 t,float3 v,float3 l,float rough){
    float3 h=normalize(l+v+.00001f);
    float3 b=cross(n,t);
    float nh=saturate(dot(n,h));
    float longWidth=.089f+.148f*rough;
    float wideWidth=.37f+.37f*rough;
    float lx=dot(h,t)/longWidth,ly=dot(h,b)/wideWidth;
    float e=-(lx*lx+ly*ly)/max(nh*nh,.05f);
    float nl=saturate(dot(n,l));
    float fresnel=float(power5(half(1.f-saturate(dot(v,h)))));
    float secondary=(dot(h,t)-.14f)/(.28f+rough*.17f);
    float blend=exp2(-1.35f*(secondary*secondary+.7f*ly*ly))*nh*nh;
    return half((.18f+.31f*fresnel)*sqrt(nl)*(exp2(1.44f*e)+.38f*blend));
}

// The section angle follows each bent lock from root to tip. The broad
// grooves still read at follow distance. Finer fibres vanish as soon as
// their period falls below a few pixels, before they can shimmer.
float2 fibreDetail(float3 chart,float footprint){
    float a=atan2(chart.y,chart.x+.00001f);
    float drift=.35f*sin(3.f*a+4.4f*chart.z)+.18f*cos(6.f*a-3.3f*chart.z);
    float phi=a+.094f*drift;
    float4 scale=float4(7,14,25,49);
    float4 weight=1.f-smoothstep(1.12f,2.78f,scale*footprint);
    float4 phase=scale*phi+float4(.15,1.56,-.52,2.4)+drift*float4(1.2,.4,1.5,-.8);
    float4 bands=sin(phase)*weight;
    float pigment=dot(bands,float4(.020,.022,.018,.016));
    float normal=dot(cos(phase)*weight,float4(.018,.024,.018,.017));
    return float2(pigment,normal);
}

// Short fibres are fixed to the garment or lock, so turning the camera
// never moves the grain. A trilinear field avoids a seam under the hood.
float4 grainCorners(uint j){
    uint4 q=j+uint4(0,1,1619,1620);
    q=((q>>16)^q)*0x45d9f3bu;
    q=((q>>16)^q)*0x45d9f3bu;
    return float4(q>>16)*(2.f/65535.f)-1.f;
}
float nap(float3 p){
    uint3 c=uint3(floor(p+1024.f));
    uint j=c.x+c.y*1619u+c.z*31601u;
    float3 w=fract(p);
    w=w*w*(3.f-2.f*w);
    float4 r=mix(grainCorners(j),grainCorners(j+31601u),w.z);
    float2 pair=mix(r.xz,r.yw,w.x);
    return mix(pair.x,pair.y,w.y);
}

// Long bright reflections of the overhead glazing and diffusers fold
// over each strand independently, instead of a fixed band on the fringe.
half panelGlint(float3 n,float3 t,float3 v,float3 l){
    float3 h=normalize(v+l+.00001f);
    float along=dot(t,h)+.042f;
    float across=dot(n,h);
    float positive=saturate(dot(n,l));
    return half(exp2(-133.f*along*along-7.9f*(1.f-saturate(across)))*
                sqrt(positive)*smoothstep(.14f,.81f,across));
}

fragment Tint avatarSurface(Surface in [[stage_in]],constant View& cam [[buffer(1)]],
                            constant Placement& model [[buffer(8)]],constant Room* rooms [[buffer(3)]],
                            depth2d<float> light [[texture(1)]],texture3d<half> gi [[texture(3)]],
                            depth2d<float> wide [[texture(6)]],texturecube_array<half> cubes [[texture(8)]],
                            texture3d<half> moment [[texture(9)]],depth2d<float> depth [[texture(31)]]){
    uint mask=coverage(in.alpha,in.position.xy);
    float3 world=model.origin.xyz+in.local;
    float3 v=normalize((cam.eye.xyz-model.origin.xyz)-in.local);
    float3 n=normalize(float3(in.normal)+.000001f);
    if(dot(n,v)<0.f)n=-n;
    uint k=in.kind;
    half3 base=in.base;
    half ao=saturate(in.finish.y);
    float rough=float(saturate(in.finish.x));
    float2 uvWrap=float2(in.chart.xy);
    float footprint=max(length(dfdx(uvWrap)),length(dfdy(uvWrap)));
    float mm=1000.f*max(length(dfdx(in.rest)),length(dfdy(in.rest)));
    float detailWeight=1.f-smoothstep(.68f,2.8f,mm);
    float grain=0.f;
    if(detailWeight>.001f && (k==Hair||k==Cloth||k==Sole)){
        grain=detailWeight*nap(in.rest*float3(630,595,734));
        base*=1.h+half(grain)*(k==Cloth?.146h:.085h);
    }
    float3 t=float3(in.detail);
    float2 strand=0.f;
    if(k==Hair){
        rough=.66f;
        t-=n*dot(t,n);
        t*=rsqrt(max(.00001f,dot(t,t)));
        strand=fibreDetail(float3(in.chart),footprint);
        n=normalize(n+cross(t,n)*(strand.y+.062f*grain));
    }
    float3 sun=normalize(float3(ray.x,1.f,ray.y));
    float nv=saturate(dot(n,v)),nl=dot(n,sun);
    half fresnel=power5(half(1.f-nv));
    half edge=half((1.f-nv)*(1.f-nv));

    // Read both the irradiance and its directional moments at the actual
    // deformed point. Keep shoe probes safely above the navigation floor.
    float3 samplePoint=world+n*.075f;
    samplePoint.y=max(samplePoint.y,model.origin.y+.08f);
    float4 cell=lightCell(samplePoint);
    half4 probe=gi.sample(linearEdge,cell.xyz);
    half4 m=moment.sample(linearEdge,cell.xyz)*2.h-1.h;
    half3 sky=mix(half3(.38,.389,.403),half3(.579,.731,.948),half(.5f+.5f*n.y));
    half3 mean=mix(sky,probe.rgb*probe.rgb*3.h,half(cell.w));
    half power=dot(mean,half3(.2126,.7152,.0722));
    half directional=dot(m.xyz,half3(n));
    half gain=directional<-.34h?.32h/(1.h-5.h*(directional+.34h)):1.h+2.h*directional;
    gain+=.55h*m.w*half(1.5f*n.y*n.y-.5f);
    gain=mix(1.h,clamp(gain,.18h,2.25h),half(cell.w)*(k==Skin?.30h:.46h));
    // Partial chromatic adaptation keeps the white hoodie recognisable in
    // the warm concourse. The broad key follows the room's first moment.
    half adapt=half(cell.w)*(.66h-.30h*probe.a);
    half3 bounce=mix(mean,half3(power),adapt)*(1.h+.56h/(.18h+power));
    // The dark bridge has less than half the irradiance of the upper
    // hall. A little diffuse adaptation preserves shadow detail there.
    bounce*=1.h+.20h*(1.h-smoothstep(.045h,.20h,power));
    float3 key=normalize(float3(.39f,.63f,.20f)+1.85f*cell.w*float3(m.xyz));
    float nk=dot(n,key);
    float wrap=k==Skin?.45f:k==Iris?.32f:k==Hair?.21f:.12f;
    half kl=half(saturate((nk+wrap)/(1.f+wrap)));
    half sl=half(saturate((nl+wrap)/(1.f+wrap)));
    half self=1.h;
    if(model.right.w>.5f && nl>-.15f)
        self=mix(1.h,selfVisibility(depth,in.local,n,model.scale.w),half(smoothstep(-.15f,.19f,nl)));
    half sunlit=0;
    if(sl>0.h)sunlit=visibility(light,wide,world,cam.site)*skylight(world);
    half3 beam=half3(2.46,2.13,1.83)*sunlit/(1.h+.58h*sunlit);
    half3 fill=bounce*gain*(.56h+.14h*half(n.y)+.84h*kl*(.65h+.35h*self));
    half3 diffuse=base*(fill*ao+beam*sl*self*(.72h+.28h*ao));
    half3 spec=0.h;
    float3 r=reflect(-v,n);
    half3 reflected=mix(bounce*.56h,half3(.64,.77,.97),half(saturate(r.y))*(.35h+.60h*probe.a));
    if(k==Hair || k==Iris || k==MetalTrim){
        float lod=k==Iris?.92f:6.f*rough;
        reflected=roomLight(world,r,lod,rooms,cubes,reflected);
    }

    if(k==Hair){
        half keyGlint=lockSpec(n,t,v,key,rough);
        half sunGlint=lockSpec(n,t,v,sun,rough);
        // Saturated roots in the creases, a cool grazing reflection and
        // wider violet secondary sheen on the rounded side of each lock.
        // #C9A6E0 in the user's eight-view palette, converted to linear
        // RGB. Mix with neutral specular light for the brightest fibres.
        const half3 sheenTint=half3(.584,.381,.745);
        half3 tint=mix(half3(1),1.68h*sheenTint,.54h);
        half3 occlusion=mix(half3(.74,.67,.95),half3(1),ao);
        half warm=smoothstep(.40h,1.28h,fill.r+beam.r*sl*self);
        // Fibres scatter across each bundle, not across a gap to the next.
        ao=max(.16h,exp2(-6.1h*(1.h-ao)));
        half3 pigment=base*occlusion*(1.h+half(strand.x))*(.79h+.21h*smoothstep(.13h,.86h,in.chart.z));
        pigment*=mix(half3(1),half3(.58,.52,.56),warm);
        diffuse=pigment*(fill*ao*half3(.94,1.02,1.11)+beam*sl*self*half3(.55,.49,.71));
        spec=tint*(bounce*keyGlint*(.51h+.50h*self)+beam*self*sunGlint*.49h)*(1.h+half(strand.x*1.6f));
        // A broad undercoat reflection survives away from the narrow
        // key glint. The rough layer picks up light on grazing strands.
        half veil=half(smoothstep(.02f,.67f,n.y))*half(1.f-nv);
        spec+=reflected*half3(.88,.82,1.09)*(.011h+.17h*edge);
        spec+=bounce*sheenTint*.18h*veil*half(.84f+.16f*grain);
        float3 panel=normalize(float3(.72,.55,-.19)+.74f*cell.w*float3(m.xyz));
        half sheen=panelGlint(n,t,v,panel);
        spec+=bounce*sheen*mix(half3(.69),.78h*sheenTint,.48h)*(.80h+.20h*self)*(1.h+half(grain*.17f));
        // On upward fibres the bright ceiling occupies most of the
        // incident hemisphere. Let the violet base show through it.
        half crown=smoothstep(.63h,.88h,in.chart.z)*half(smoothstep(.08f,.58f,n.y));
        half overhead=smoothstep(.083h,.195h,power);
        diffuse*=mix(half3(1),half3(.79,.75,.80),overhead*crown);
        spec*=1.h-.215h*overhead*crown;
    }else if(k==Skin){
        // Warm, wide return at grazing incidence and below a soft shadow.
        // The same response spans cheeks, nose, neck and moving fingertips.
        half warm=(1.h-kl)*.094h+.07h*edge;
        half cheek=half(smoothstep(model.heights.y+.07f*model.scale.z,model.heights.w,in.local.y));
        half nose=in.chart.x,neck=in.chart.y;
        half lip=in.chart.z*(1.h-smoothstep(.40h,.64h,base.g/max(.01h,base.r)));
        half palate=1.h-smoothstep(.34h,.82h,base.r);
        half dim=1.h-smoothstep(.23h,.91h,power);
        fill=mix(fill,bounce*(1.h+.12h*nose),min(.85h,.28h*cheek+.57h*nose+.46h*lip));
        // Occlusion is already distance and cosine weighted in the bake.
        // Narrow creases need extra contrast after the terminal film curve.
        half forehead=half(smoothstep(model.heights.w-.008f,model.heights.w+.065f,in.rest.z));
        half density=mix(5.3h,11.8h,forehead);
        half contact=exp2(-density*(1.h-ao));
        contact=mix(.055h+.945h*contact,1.h,.46h*nose+.60h*lip+.54h*neck);
        fill*=mix(half3(.96,.84,.83),half3(1),contact);
        fill*=1.h-.16h*nose*half(saturate(-n.y*2.f));
        // Red light travels farther through a thin ear or cheek. Downward
        // bounce off the jaw reaches the neck through a much smaller cone.
        half3 scatter=half3(1.47h+warm,1.09h-.08h*warm,.96h-.22h*warm);
        scatter*=mix(half3(1.50,.88,.71),half3(2.03,1.72,1.44),dim);
        scatter*=mix(half3(1),half3(1.13,1.19,1.24),nose);
        scatter*=mix(half3(1),half3(.19,.14,.13),neck);
        // The soft palate receives predominantly scattered light from the
        // tongue. The pigment follows the moving lip mesh, including at rest.
        scatter*=mix(half3(1),mix(half3(1.15,.76,1.07),half3(.68,1.38,1.74),palate),lip);
        diffuse=base*scatter*(fill*contact+beam*sl*(.075h+.925h*self)*(.59h+.41h*contact));
        diffuse+=lip*palate*bounce*half3(.008,.043,.043);
        if(lip>.001h){
            // Soft peach at the tongue, a wine-brown roof, with a short
            // penumbra where the cheeks close over the corners.
            half corner=in.detail.x,roof=in.detail.y;
            half recess=max(roof,corner);
            half cavity=saturate(palate*1.13h);
            half3 inside=mix(half3(1,.68,.74),half3(.695,.811,.877),cavity);
            // The sculpt's tongue is offset to the character's left.
            // A narrow shaded return remains on the opposite side as
            // the tip rises. Its reach grows with the jaw opening.
            half open=in.detail.z;
            half seam=half(smoothstep(.003f,.016f,in.rest.x));
            half recessShadow=seam*max(roof,corner);
            inside*=1.h-.38h*corner-.174h*roof*roof;
            inside*=.87h+.13h*open;
            inside*=1.h-.683h*recessShadow*open;
            inside*=1.h-.26h*(1.h-cavity)*roof*open;
            diffuse*=mix(half3(1),inside,lip);
            contact*=1.h-.78h*lip*recess;
        }
        spec=bounce*ggx(n,v,key,rough,.021f)*.51h+
             beam*self*ggx(n,v,sun,rough,.028f)*.41h+reflected*.055h*edge;
        // The small upturned tip catches a soft, warm bounce under the
        // key. Use the actual normal, so it disappears around the profile.
        if(nose>.01h){
            half tip=half(nv)*nose*nose;
            half shine=ggx(n,v,normalize(v+.19f*key),.30f,.034f);
            spec+=tip*bounce*(shine*1.33h+half(smoothstep(.04f,.56f,n.y))*.60h);
        }
        ao=contact;
    }else if(k==Iris || k==Glint){
        // A wet cornea over the sclera and iris. Both eyes share real
        // world reflection directions and a broad ceiling catchlight.
        // The mesh supplies the #0B4D30 to #1E8E5E to #8FD8AC
        // stroma. Keep the original chroma as the scene adapts.
        half3 irisTint=half3(.92,.88,.97);
        half iris=smoothstep(.018h,.115h,base.g-base.r);
        half drawdown=smoothstep(.24h,.67h,power);
        irisTint*=mix(half3(1.1,1.04,1.09),half3(.75,.65,.68),drawdown);
        half3 under=base*mix(half3(1.06,.92,1.01),irisTint,iris);
        diffuse=under*(mix(fill,bounce,.47h)*1.34h*ao+beam*sl*self*.50h);
        spec=reflected*(.024h+.33h*fresnel)+beam*self*ggx(n,v,sun,.32f,.012f);
        if(in.detail.z<.5h){
            half upper=smoothstep(.10h,.84h,in.chart.y);
            half lid=smoothstep(.50h,.98h,in.chart.y);
            half brim=smoothstep(.49h,1.045h,in.chart.x);
            half corner=brim*smoothstep(-.16h,.60h,in.chart.y)*(.63h+.37h*in.chart.z);
            diffuse*=mix(half3(2.17,1.57,1.77),half3(.59,.48,.62),upper);
            diffuse*=(1.h-.37h*lid)*(1.h-.60h*corner);
            spec*=(1.h-.65h*upper)*(1.h-.64h*corner);
        }else{
            half baseLight=smoothstep(.17h,.82h,-in.chart.y);
            // Deep upper stroma and a warmer lower crescent. The corneal
            // panel is separate, so the gaze still reads on a dark bridge.
            half lower=smoothstep(.24h,.60h,-in.chart.y);
            half limbus=smoothstep(.67h,.91h,-in.chart.y);
            diffuse*=mix(half3(.85,.55,.57),half3(1.05,1.02,.96),lower);
            diffuse*=mix(half3(1),half3(1.03,.91,.77),limbus);
            diffuse.r+=.261h*lower*diffuse.g;
            spec*=.72h+.21h*baseLight;
            float2 lens=float2(in.detail.xy)*float2(1,1.05f);
            float2 top=(lens-float2(.28f,.325f))*float2(.755f,.805f);
            // The lower arc in the supplied eye detail is transmitted
            // colour in the stroma, not a second opaque white glint.
            // Limit its parallax so the pupil stays dark as the head turns.
            float2 stroma=mix(float2(in.chart.xy),lens,.18f);
            float2 low=float2(1.67f*stroma.x,
                              (stroma.y+.715f-.24f*stroma.x*stroma.x)*6.7f);
            float width=clamp(.45f*length(fwidth(lens)),.012f,.19f);
            half main=half(1.f-smoothstep(.166f-width,.252f+width,length(top)));
            half arc=half(exp2(-1.52f*dot(low,low)));
            half small=half(exp2(-55.f*dot(stroma-float2(.46f,-.62f),stroma-float2(.46f,-.62f))));
            half energy=(1.16h+1.38h*saturate(3.h*power))*(.81h+.19h*self);
            spec+=energy*(main*half3(1,.95,.97)+small*half3(.014,.019,.013));
            spec+=arc*half3(.021,.031,.013)*(.71h+.31h*min(1.h,2.h*power));
        }
    }else if(k==Cloth){
        // Soft cotton sheen at the silhouette. Keep the print matte.
        half fuzz=.076h*half(rough)*edge;
        // The matte print, spun cotton and darker trousers all share the
        // cloth BRDF. Multiple scattering lifts the darkest yarns in shade.
        half dark=1.h-smoothstep(.102h,.21h,max(base.r,base.b));
        // Use the undisturbed yarn colour to recognise the weave.
        // Grain changes reflectance, not the material classification.
        half print=smoothstep(.06h,.18h,in.base.g-in.base.r);
        half denim=1.h-smoothstep(.15h,.23h,max(in.base.r,in.base.b));
        half lit=smoothstep(.084h,.185h,power);
        half white=smoothstep(.24h,.67h,min(base.r,base.b));
        half dim=1.h-smoothstep(.22h,.62h,power);
        diffuse*=mix(half3(.99,.94,1.10),half3(1.11,1.06,1.11),kl);
        diffuse*=1.h+(.12h+1.14h*dim)*dark+(.32h+.91h*dim)*white;
        diffuse*=mix(half3(1),half3(1.29,1.01,1.14),white);
        diffuse*=mix(half3(1),half3(1.12,1.14,1.04),dark);
        diffuse*=mix(half3(1),half3(.78,.56,.54)*(1.h+2.60h*dim),print);
        diffuse.r+=.24h*print*diffuse.g;
        half leather=smoothstep(.17h,.38h,base.b-base.g);
        diffuse*=mix(half3(1),half3(1.28,1.58,1.24),leather);
        diffuse*=1.h-lit*(.283h*denim+.206h*print+.227h*leather);
        spec=(bounce+beam*self*sl*.37h)*(.014h+fuzz)*(.40h+.60h*base)*(1.h+half(grain*.43f));
        // Ambient under the hood, in the cuff, below the rolled
        // waistband and at the hand entering the pouch. Keep the
        // directional component responsive at a sunlit edge.
        half underside=1.h-half(smoothstep(-.66f,.10f,n.y));
        half shell=min(1.h,in.chart.z);
        half band=max(0.h,in.chart.z-1.h);
        half local=exp2(-(5.2h+2.6h*shell+lit*(1.5h+.55h*shell))*(1.h-ao));
        half closure=(1.h-.676h*in.chart.x)*(1.h-(.51h+.17h*shell)*in.chart.y);
        half fold=(.076h+.924h*local)*(1.h-.49h*underside)*closure;
        fold*=1.h-.105h*band;
        half shade=mix(1.h,fold,white*(1.h-.56h*sl*sunlit*self));
        // Velour edge scatter follows the animated normal. Preserve
        // fibre contrast in shallow folds without bright outlining.
        half pile=half(grain)*.11h*white;
        half grazing=half(1.f-nv);
        half fluff=(.040h+.134h*grazing)*(1.h+pile);
        diffuse*=shade*mix(half3(.95,.855,1.02),half3(1),shade);
        spec+=white*fluff*sqrt(shade)*bounce*half3(1.03,.95,1.16);
        spec*=(.36h+.64h*shade)*(1.h-.296h*lit*denim);
        half3 over=max(diffuse-1.06h,half3(0));
        diffuse-=white*over*(1.h-1.h/(1.h+.52h*over));
        if(leather>0.h)
            spec+=leather*(bounce*ggx(n,v,key,.58f,.032f)+beam*self*ggx(n,v,sun,.58f,.031f));
    }else if(k==MetalTrim){
        spec=(reflected*(.32h+.53h*fresnel)+bounce*ggx(n,v,key,rough,.24f)+
              beam*self*ggx(n,v,sun,rough,.24f))*mix(base,half3(1),.58h);
    }else if(k==Sole){
        // Light spreads across the rounded foam sidewall, but the
        // ridged dark tread remains a separate absorbing surface.
        half foam=smoothstep(.34h,.68h,min(in.base.r,in.base.b));
        half wall=1.h-half(smoothstep(.57f,.99f,abs(n.y)));
        half wrapLight=(.25h+.42h*wall)*(.47h+.53h*ao)*(.75h+.53h*kl);
        diffuse+=foam*base*bounce*wrapLight*half3(1.04,.976,1.08);
        spec=bounce*ggx(n,v,key,rough,.028f)*.37h+beam*self*ggx(n,v,sun,rough,.022f)*.22h;
    }
    half3 result=diffuse+spec*sqrt(ao);
    return {half4(clamp(result,.0001h,8.h),1.h),deforming,mask};
}

struct Shadow {
    float4 position [[position]];
    float2 plane;
};
vertex Shadow contactVertex(uint id [[vertex_id]],constant View& cam [[buffer(1)]],
                            constant Placement& model [[buffer(8)]]){
    float2 cs=model.axes.xy;
    float2 sun=sunInRig(cs);
    float2 slope=model.axes.zw;
    float2 cast=-sun/max(.60f,1.f-dot(sun,slope));
    float2 corner=float2(id&1u,id>>1u);
    // Bound the entire swept silhouette and its penumbra on the incline.
    float2 a=min(model.left.xy,model.right.xy)-.24f;
    float2 b=max(model.left.xy,model.right.xy)+.24f;
    float2 delta=cast*model.scale.w;
    float margin=.35f+.12f*length(slope);
    float2 lo=min(a,min(float2(0),delta)-margin);
    float2 hi=max(b,max(float2(0),delta)+margin);
    float2 pos=mix(lo,hi,corner);
    // Clear painted strips (up to 6.5 mm) without writing a false floor
    // depth. The slope is a local navigation plane, not a survey of treads.
    float height=.008f+dot(pos,model.axes.zw);
    float3 d=(model.origin.xyz-cam.eye.xyz)+toScene(float3(pos,height),cs);
    return {project(d,cam),pos};
}

// Reuse the complete skinned sun depth at the actual receiver, including
// the flying locks, opening fingers and lifted toe. Increasing the disk
// with the height of the blocker softens the hair more than the soles.
float floorShadow(depth2d<float> depth,float3 plane,float height){
    float3 q=casterPoint(plane,height);
    if(max(abs(q.x),abs(q.y))>.946f)return 0.f;
    float2 uv=q.xy*float2(.5f,-.5f)+.5f;
    float gap=max(0.f,(q.z-depth.sample(nearestDepth,uv))*1.72f);
    float radius=.011f+.013f*smoothstep(.06f,height,gap);
    float ref=min(q.z-.003f, .999f);
    float sum=0.f;
    for(uint i=0;i<8;++i){
        float2 t=disk[i]*(radius/1.42f);
        sum+=depth.sample_compare(solarDepth,uv+t,ref);
        sum+=depth.sample_compare(solarDepth,uv-t,ref);
    }
    return 1.f-sum*(1.f/16.f);
}
float underShoe(float2 pos, float3 heel, float3 toe){
    float2 d=toe.xy-heel.xy;
    float t=saturate(dot(pos-heel.xy,d)/max(.00001f,dot(d,d)));
    float3 foot=mix(heel,toe,t);
    float r=length(pos-foot.xy);
    float outer=r/(.082f+.56f*foot.z);
    float core=max(0.f,r-.033f)/(.034f+.74f*foot.z);
    return .24f*exp2(-1.45f*outer*outer-14.f*foot.z)+
           .49f*exp2(-1.6f*core*core-40.f*foot.z);
}
fragment Tint avatarContact(Shadow in [[stage_in]],constant View& cam [[buffer(1)]],
                            constant Placement& model [[buffer(8)]],
                            depth2d<float> light [[texture(1)]],depth2d<float> wide [[texture(6)]],
                            depth2d<float> depth [[texture(31)]]){
    float2 p=in.plane;
    float feet=underShoe(p,model.left.xyz,model.leftToe.xyz)+underShoe(p,model.right.xyz,model.rightToe.xyz);
    float2 q=(p-.10f*(model.left.xy+model.right.xy+model.leftToe.xy+model.rightToe.xy))/float2(.273f,.212f);
    float body=.19f*exp2(-1.63f*dot(q,q));
    float cast=0.f;
    if(model.right.w>.5f){
        float3 local=toScene(float3(p,dot(p,model.axes.zw)),model.axes.xy);
        float3 world=model.origin.xyz+local+float3(0,.04f,0);
        float direct=float(visibility(light,wide,world,cam.site)*skylight(world));
        if(direct>.001f)cast=.47f*direct*floorShadow(depth,local,model.scale.w);
    }
    float slope=smoothstep(.19f,.52f,length(model.axes.zw));
    float shade=min(.78f,feet*(1.f-.20f*slope)+(body+(1.f-feet)*cast)*(1.f-.56f*slope));
    shade*=model.left.w;
    // Do not invalidate history over the whole bounding rectangle.
    if(shade<.004f)discard_fragment();
    half3 transmission=1.h-half(shade)*half3(1.h,.975h,.91h);
    return {half4(transmission,1.h),deforming,0xffffffffu};
}
