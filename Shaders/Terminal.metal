#include <metal_stdlib>
using namespace metal;

// 24 bytes per vertex. Geometry, sign UVs and colors are static, instances only translate.
struct Vertex {
    packed_float3 p;
    char4 normalKind;
    uchar4 color;
    ushort2 uv;
};
struct Frame {
    float4 eye;      // xyz, elapsed time
    float4 right;    // xyz, tan(fov/2)*aspect
    float4 up;       // xyz, tan(fov/2)
    float4 forward;  // xyz, near
    float4 floor;    // planar height, reflected, width^-1, height^-1
    float4 flags;    // history confidence, mirror enabled, ambient occlusion, wide sun projection
    float4 jitter;    // xy raster shift, z metering delta, w exposure bias in stops
    float4 deck,runwayA,runwayB;   // same survey as the mesh, in renderer axes
    float4 site;      // light-space XZ centre, half extent or zero for T1
};
// A subpixel sliver can miss the pixel centre while covering an MSAA
// sample. Extrapolating there gave AO=64 and a 768-radiance texel in
// the T1 floor mirror. Interpolate bounded albedo and AO inside coverage.
// Keep positions and texture gradients on the regular pixel grid so
// hidden geometry cannot perturb their derivatives at an edge.
struct Varying {
    float4 position [[position]];
    float3 world;
    half3 normal;
    half3 color [[centroid_perspective]];
    half visibility [[centroid_perspective]];
    float2 uv;
    uint kind [[flat]];
    half4 edges;
    float clip [[clip_distance]];
};
float3 sunProj(float3 p,bool wide) {
    float2 projected = p.xz - p.y*float2(.51f,.32f);
    float2 uv = wide ? (projected+float2(0,65))/float2(900,225) : projected/144.f;
    return float3(uv,(52.f-p.y)/105.f);
}
float3 siteProj(float3 p,float4 site){
    float2 plane=p.xz-p.y*float2(.51f,.32f);
    return float3((plane-site.xy)/site.zw,(79.f-p.y)/112.f);
}
vertex float4 sunVertex(device const Vertex* verts [[buffer(0)]],device const float4 *offsets [[buffer(2)]],
                        constant Frame& cam [[buffer(1)]],
                        uint id [[vertex_id]], uint instance [[instance_id]]) {
    float3 p=float3(verts[id].p)+offsets[instance].xyz;
    return float4(cam.flags.w>1.5f?siteProj(p,cam.site):sunProj(p,cam.flags.w>.5f),1);
}
constexpr sampler depthCompare(coord::normalized,filter::linear,address::clamp_to_edge,compare_func::less_equal);
struct Rigid { float4 port,up,nose,origin; };
float3 rotateBody(constant Rigid& t,float3 a) {
    return t.port.xyz*a.x+t.up.xyz*a.y+t.nose.xyz*a.z;
}
// One small orthographic light-space tile per active airframe. The depth
// pass sees the same gear hinges and pitch as the colour pass. No runway
// or terminal geometry is resubmitted when an aircraft moves.
float3 casterPlane(float3 p,float4 caster){
    float3 q=p-caster.xyz;
    return float3((q.xz-q.y*float2(.51f,.32f))/caster.w,(23.f-q.y)/48.f);
}
float2 flightUV(float2 local,uint i){
    return (float2(i%3u,i/3u)+local*float2(.5f,-.5f)+.5f)/float2(3,2);
}
vertex float4 flightVertex(device const Vertex* verts [[buffer(0)]],
                        constant uint& slot [[buffer(2)]],constant float4* lights [[buffer(3)]],
                        constant Rigid* planes [[buffer(6)]],uint id [[vertex_id]]){
    constant Rigid& jet=planes[slot];
    float3 p=rotateBody(jet,float3(verts[id].p))+jet.origin.xyz;
    uint i=slot/4u;
    float3 uv=casterPlane(p,lights[i]);
    float2 t=flightUV(uv.xy,i);
    return float4(t.x*2.f-1.f,1.f-t.y*2.f,uv.z,1.f);
}
// For a receiver with geometric normal N, the sheared light coordinates
// are (x - .51*y, z - .32*y). The correct depth at each individual texel
// follows directly from the triangle plane. A single reference depth for
// the whole bilinear footprint stripes every steep surface at long zoom.
float3 receiverNormal(float3 p,float3 outward){
    float3 face=cross(dfdx(p),dfdy(p));
    face=dot(face,outward)<0.f?-face:face;
    return face*rsqrt(max(1.e-22f,dot(face,face)));
}
half receiverFilter(depth2d<float> depth,float2 uv,float zAtPixel,float3 face,
                    float2 pitch,float extent){
    float cosine=dot(face,float3(.51f,1.f,.32f));
    float2 slope=face.xz/max(cosine,.035f);
    float2 dim=float2(depth.get_width(),depth.get_height());
    float2 pixel=uv*dim-.5f;
    float2 base=floor(pixel),f=pixel-base;
    float safe=.009f+max(pitch.x,pitch.y)*(.036f+.095f*(1.f-saturate(cosine)));
    if(extent>50.f)safe+=min(.44f,.057f/max(.18f,cosine))+.10f*max(pitch.x,pitch.y);
    float2 step=slope*float2(pitch.x,-pitch.y);
    float shade=0.f;
    for(int j=0;j<=1;j++)for(int k=0;k<=1;k++){
        float2 o=float2(k,j);
        float z=depth.read(uint2(base+o));
        float gap=(zAtPixel-z)*extent+dot(step,o-f);
        float2 w=1.f-abs(o-f);
        shade+=w.x*w.y*smoothstep(safe,safe+.10f,gap);
    }
    return half(1.f-shade*smoothstep(.025f,.127f,cosine));
}
half shellVisibility(depth2d<float> depth,float4 caster,uint i,float3 p,float3 outward){
    float3 face=receiverNormal(p,outward);
    if(caster.w<=0.f)return 1.h;
    float3 q=casterPlane(p,caster);
    if(max(abs(q.x),abs(q.y))>.946f || q.z<=0.f || q.z>=1.f)return 1.h;
    float pitch=2.f*caster.w*3.f/float(depth.get_width());
    return receiverFilter(depth,flightUV(q.xy,i),q.z,face,float2(pitch),48.f);
}
// Parked aircraft occupy both shadow cascades. Preserve contact and shadows
// from adjacent service equipment even on the curved underside of a wing.
half parkedVisibility(depth2d<float> nearMap,depth2d<float> wide,float3 p,float3 outward,bool tower){
    float3 face=receiverNormal(p,outward);
    float3 t=sunProj(p,false);
    float d=max(abs(t.x),abs(t.y));
    float3 q=sunProj(p,true);
    float farDist=max(abs(q.x),abs(q.y));
    half close=1.h,mid=1.h;
    if(!tower && d<1.f) {
        close=receiverFilter(nearMap,clamp(t.xy*float2(.5,-.5)+.5,.0003f,.9997f),t.z,face,
                             float2(288.f/nearMap.get_width()),105.f);
        if(d<=.916f)return close;
    }
    if(farDist<1.f){
        float2 pitch=float2(1800.f,450.f)/float2(wide.get_width(),wide.get_height());
        mid=receiverFilter(wide,clamp(q.xy*float2(.5,-.5)+.5,.0005f,.9995f),q.z,face,pitch,105.f);
        mid=mix(mid,1.h,half(smoothstep(.962f,1.f,farDist)));
    }
    return tower||d>=1.f?mid:mix(close,mid,half(smoothstep(.916f,1.f,d)));
}
half apronShadow(depth2d<float> depth,float4 caster,uint i,float3 p,float3 n){
    if(caster.w<=0.f)return 1.h;
    float3 q=casterPlane(p+n*(.009f),caster);
    if(max(abs(q.x),abs(q.y))>.946f || q.z<=0.f)return 1.h;
    float2 uv=flightUV(q.xy,i);
    float ref=min(.999996f,q.z-(.00036f));
    float above=max(0.f,caster.y-p.y);
    float width=clamp(.69f+above*.025f,.69f,5.f);
    float2 delta=width/float2(1536,1024);
    float2 s=delta*float2(.79f,.33f),r=delta*float2(-.33f,.79f);
    float value=depth.sample_compare(depthCompare,uv-s,ref)+depth.sample_compare(depthCompare,uv+s,ref)
               +depth.sample_compare(depthCompare,uv-r,ref)+depth.sample_compare(depthCompare,uv+r,ref);
    return mix(half(value*.25f),1.h,half(smoothstep(60.f,230.f,above)));
}
vertex Varying surface(device const Vertex* verts [[buffer(0)]],constant Frame& cam [[buffer(1)]],
                       device const half4* corners [[buffer(4)]],
                       device const ushort2* atlasUV [[buffer(5)]],
                       constant Rigid* planes [[buffer(6)]],constant uint& batchID [[buffer(7)]],
                       device const float4 *offsets [[buffer(2)]],uint id [[vertex_id]],uint instance [[instance_id]]) {
    Vertex v=verts[id];
    float3 p=float3(v.p)+offsets[instance].xyz;
    uint kind=uint(v.normalKind.w)&15u;
    half3 normal=half3(v.normalKind.xyz)*(1.h/127.h);
    int address=as_type<int>(offsets[instance].w);
    uint surfaceKind=(uint(v.normalKind.w)&255u)|(batchID<<16u);
    if(address>INT_MIN && address<=INT_MIN+24){
        uint slot=uint(address-INT_MIN-1);
        constant Rigid& jet=planes[slot];
        p=rotateBody(jet,p)+jet.origin.xyz;
        normal=half3(rotateBody(jet,float3(normal)));
        surfaceKind|=256u|((slot/4u)<<9u)|((slot+1u)<<16u);
        address=INT_MIN;
    }
    if(kind==10 || kind==11){
        uint axis=uint(v.uv.y)>>14u;
        surfaceKind|=(46u+2u*axis+(kind-10u))<<16u;
        float pitch=float(uint(v.uv.y)&16383u)/32768.f;
        float travel=(fract(cam.eye.w*(.49f/pitch))-.5f)*pitch*(kind==10?1.f:-1.f);
        p.y+=travel*.57735027f;
        // Curl under the comb in local run coordinates. Instances may face
        // any of the four compass directions or share a translated flight.
        float run=float(v.uv.x)/2048.f-.25f;
        float move=max(run+travel,.010f+.22f*(.54f*pitch+run+travel))-run;
        move*=axis&1u?-1.f:1.f;
        if(axis<2u)p.z-=move;
        else p.x+=move;
    }
    float3 d=p-cam.eye.xyz;
    float4 clip=float4(dot(d,cam.right.xyz)/cam.right.w,dot(d,cam.up.xyz)/cam.up.w,
                       cam.forward.w,dot(d,cam.forward.xyz));
    clip.xy+=cam.jitter.xy*float2(2,-2)*clip.w;
    float2 texcoord=kind==3?float2(as_type<half2>(v.uv)):float2(v.uv)/65535.f;
    if(kind!=3 && kind!=8 && kind!=13 && kind!=15){
        texcoord=float2(-1);
        if(address!=INT_MIN){
            ushort2 at=atlasUV[int(id)+address];
            if(at.x!=65535u)texcoord=float2(at)+.5f;
        }
    }
    return {clip,p,normal,half3(v.color.xyz)*(1.h/255.h),
            half(v.color.a)/255.h,texcoord,surfaceKind,corners[id],cam.floor.y>0.5f?p.y-cam.floor.x-.008f:1.f};
}
// Visibility-only boxes for stationary-camera reuse. No colour/depth writes.
vertex float4 inspectMotion(uint v [[vertex_id]],uint instance [[instance_id]],
                            constant float4* boxes [[buffer(0)]],constant Frame& f [[buffer(1)]]) {
    constexpr ushort corners[]={0,1,3,0,3,2,4,6,7,4,7,5,0,4,5,0,5,1,
                                 2,3,7,2,7,6,0,2,6,0,6,4,1,5,7,1,7,3};
    ushort c=corners[v];
    float3 sign=float3(c&1,(c>>1)&1,(c>>2)&1)*2.f-1.f;
    float3 center=boxes[2*instance].xyz,extent=boxes[2*instance+1].xyz;
    float3 p=center+sign*extent;
    if(f.floor.y>.5f){
        // Match the clip plane of the reflected geometry.
        if(center.y+extent.y<=f.floor.x+.0078f)return float4(2,2,2,1);
        p.y=max(p.y,f.floor.x+.007f);
    }
    float3 d=p-f.eye.xyz;
    // Match the sample positions in the opaque pass, including the
    // subpixel offset used for the current temporal sample.
    float4 clip=float4(dot(d,f.right.xyz)/f.right.w,dot(d,f.up.xyz)/f.up.w,
                       f.forward.w,dot(d,f.forward.xyz));
    clip.xy+=f.jitter.xy*float2(2,-2)*clip.w;
    return clip;
}
struct Screen {float4 position [[position]];float2 uv;};
vertex Screen fullscreen(uint id [[vertex_id]]) {
    float2 t=float2((id<<1)&2,id&2);
    return {float4(t*float2(2,-2)+float2(-1,1),0,1),t};
}
constexpr sampler linearClamp(coord::normalized,filter::linear,address::clamp_to_edge);
constexpr sampler micro(coord::normalized,filter::linear,mip_filter::linear,address::repeat);
constexpr sampler terrain(coord::normalized,filter::linear,mip_filter::linear,address::repeat,max_anisotropy(4));
constexpr sampler atlasSample(coord::normalized,filter::linear,mip_filter::linear,max_anisotropy(4));
constexpr sampler pointDepth(coord::normalized,filter::nearest,address::clamp_to_edge);
constexpr sampler roomLens(coord::normalized,filter::linear,mip_filter::linear);
struct Room {float4 eye,low,high;};

// Intersect the reflected ray with the room instead of treating every pane
// like a distant sky. Corridors reuse nearby bays along the structural axis.
half3 localReflection(float3 p,float3 ray,float levelOfDetail,constant Room* rooms,
                      texturecube_array<half> cubes) {
    uint id=p.z>95.6f?0:p.z>27?1:p.z>0?(p.y< -4.f?2:3):
            p.z> -49?4:p.z> -80?9:p.y> -6.f?8:abs(p.x)>144.f?7:p.z< -99?6:5;
    const Room room=rooms[id];
    if(room.eye.w>0)p.x-=room.eye.w*round((p.x-room.eye.x)/room.eye.w);
    float3 src=clamp(p,room.low.xyz+.02f,room.high.xyz-.02f);
    float3 boundary=select(room.low.xyz,room.high.xyz,ray>0);
    float3 t=abs(boundary-src)/max(abs(ray),float3(.0001f));
    float3 dir=src+ray*min(min(t.x,t.y),t.z)-room.eye.xyz;
    return cubes.sample(roomLens,dir,id,level(levelOfDetail)).rgb;
}

constexpr sampler skySample(coord::normalized, filter::linear, s_address::repeat,t_address::clamp_to_edge);
half3 sky(float3 v,texture2d<half> hemisphere){
    float2 coords=float2(.5f+atan2(v.z,v.x)*(.5f/M_PI_F),acos(saturate(v.y))*(2.f/M_PI_F));
    half3 col=hemisphere.sample(skySample,coords).rgb;
    float s=saturate(dot(v,normalize(float3(.51f,1,.32f))));
    return col*col*2.14h+half3(1,.88,.65)*half(.25f*powr(s,16.f)+5.3f*powr(s,330.f));
}
// Free sky only. Finish.b is the existing tileable grain; integer turns
// around the sky ensure wrap continuity. Explicit LOD also avoids the
// implicit derivative jump across the longitude cut.
float cloudBand(texture2d<half> grain,float2 p,float lod){
    return float(grain.sample(micro,p,level(lod)).b)-.5f;
}
fragment half4 skyFragment(Screen in [[stage_in]],constant Frame& cam [[buffer(1)]],
                           texture2d<half> grain [[texture(4)]],
                           texture2d<half> hemisphere [[texture(7)]]) {
    float2 xy=in.uv*2-1;
    float3 v=normalize(cam.forward.xyz+cam.right.xyz*(cam.right.w*xy.x)-cam.up.xyz*(cam.up.w*xy.y));
    // Undo the portrait adjustment in frame() before gating on magnification.
    float zoom=min(.92f/cam.up.w,max(.67f/cam.up.w,.871f/cam.right.w));
    // World::canZoom restricts the other long lens to apron windows.
    float lens=cam.eye.y>40.f?smoothstep(8.f,11.4f,zoom):.62f*smoothstep(5.8f,8.f,zoom);
    if(lens<=0.f || v.y<=.002f || v.y>=.75f)return half4(sky(v,hemisphere),1);
    float3 sun=normalize(float3(.51f,1,.32f));
    float s=saturate(dot(v,sun));
    float fade=lens*smoothstep(.002f,.055f,v.y)*(1.f-smoothstep(.46f,.75f,v.y))*(1.f-smoothstep(.74f,.953f,s));
    float2 uv=float2(.5f+atan2(v.z,v.x)*(.5f/M_PI_F),acos(v.y)*(2.f/M_PI_F));
    float2 p=float2(uv.x,.25f*uv.y);
    float2 px=1.f/float2(hemisphere.get_width(),hemisphere.get_height());
    // Approximate radians/sample in the full-resolution grain texture.
    float lod=log2(cam.up.w*cam.floor.w*float(grain.get_width())/M_PI_F);
    float a=cloudBand(grain,float2(p.x+.54f*p.y,p.x-1.05f*p.y),0.f);
    float b=cloudBand(grain,float2(3.f*p.x-1.1f*p.y,p.x+3.2f*p.y),0.f);
    float c=cloudBand(grain,float2(4.f*p.x+6.f*p.y,7.f*p.x-4.f*p.y)+b*.001f,lod+3.f);
    float d=cloudBand(grain,float2(15.f*p.x-6.f*p.y,6.f*p.x+15.f*p.y)+a*.0011f,lod+4.f);
    float e=cloudBand(grain,float2(16.f*p.x+32.f*p.y,32.f*p.x-16.f*p.y)+b*.001f,lod+5.2f);
    float f=cloudBand(grain,float2(69.f*p.x-19.f*p.y,19.f*p.x+69.f*p.y)+a*.0011f,lod+6.2f);
    float2 warp=float2(a*1.95f-b*1.28f+c*.68f+d*.35f+e*.17f,1.65f*b+1.07f*c+.49f*d-.24f*e+.13f*f);
    float ripples=.35f*b+.41f*c+.31f*d+.204f*e+.122f*f;
    float2 st=uv+px*fade*warp;
    half3 raw=hemisphere.sample(skySample,st,level(0.f)).rgb;
    // Sample across the projected sun direction. Restrict detail to
    // local cloud contrast and never exceed the original neighbourhood.
    float2 tangent=float2(v.x*sun.z-v.z*sun.x,v.y*dot(v,sun)-sun.y);
    float2 offset=px*2.85f*tangent;
    half3 a0=hemisphere.sample(skySample,st-offset,level(0.f)).rgb;
    half3 a1=hemisphere.sample(skySample,st+offset,level(0.f)).rgb;
    half3 hi=max(a0,a1),lo=min(a0,a1);
    half3 diff=raw-.5h*(a0+a1);
    half relief=smoothstep(.009h,.15h,hi.r-lo.r+abs(diff.r));
    half3 w=saturate((raw-lo)/max(.008h,hi-lo));
    half3 delta=.41h*diff+half(ripples)*w*(1.h-w)*.69h;
    raw+=half(fade)*relief*clamp(delta,min(lo-raw,0.h),max(hi-raw,0.h));
    return half4(raw*raw*2.14h+half3(1,.88,.65)*half(.25f*powr(s,16.f)+5.3f*powr(s,330.f)),1);
}
float hash(float2 p) {
    float3 t=fract(p.xyx*float3(.1031f,.1030f,.0973f));
    t+=dot(t,t.yzx+33.33f);
    return fract((t.x+t.y)*t.z);
}
half joint(float2 p,float2 size,float2 footprint){
    float2 fw=max(footprint,.0001f);
    float2 dist=.5f-abs(fract(p)-.5f);
    float2 lines=(1.f-smoothstep(float2(0),fw+size,dist))*saturate(size/fw);
    return half(max(lines.x,lines.y));
}
half joint(float2 p,float size){ return joint(p,size,fwidth(p)); }
half occlusionPCF(depth2d<float> map,float3 t,bool wide){
    float2 uv=t.xy*float2(.5,-.5)+.5;
    float ref=t.z-(wide?.0011f:.00047f);
    float2 step=wide?float2(1.f/8192,1.f/2048):float2(1.f/4096);
    float2 s=float2(.695f,.25f)*step;
    float2 u=float2(-.25f,.695f)*step;
    float l=map.sample_compare(depthCompare,uv+s,ref)+map.sample_compare(depthCompare,uv-s,ref)
           +map.sample_compare(depthCompare,uv+u,ref)+map.sample_compare(depthCompare,uv-u,ref);
    return half(l*.25f);
}
half shadow(depth2d<float> map,depth2d<float> wide,float3 p,float3 n,float4 site) {
    if(site.z>0.f){
        bool local=site.z<1000.f;
        if(local){
            // A sub-texel normal offset replaces the metre-scale depth
            // bias used by the full island map. Windows still admit sun.
            float2 pitch=site.zw*2.f/float2(map.get_width(),map.get_height());
            float inset=.85f*dot(abs(n.xz),pitch);
            float3 q=siteProj(p+n*inset,site);
            float edge=max(abs(q.x),abs(q.y));
            if(edge<.998f){
                half vis=half(map.sample_compare(depthCompare,q.xy*float2(.5,-.5)+.5,q.z-.00036f));
                if(edge<.973f)return vis;
                float3 w=sunProj(p+n*.117f,true);
                half far=max(abs(w.x),abs(w.y))<.96f?occlusionPCF(wide,w,true):1.h;
                return mix(vis,far,half(smoothstep(.973f,.998f,edge)));
            }
        }
        float3 middle=sunProj(p+n*.117f,true);
        if(max(abs(middle.x),abs(middle.y))<.96f)return occlusionPCF(wide,middle,true);
        if(local)return 1.h;
        float3 t=siteProj(p+n*.31f,site);
        if(max(abs(t.x),abs(t.y))>1.f)return 1.h;
        float bias=.002f+.009f*(1.f-abs(n.y));
        return half(map.sample_compare(depthCompare,t.xy*float2(.5,-.5)+.5,t.z-bias));
    }
    float3 t=sunProj(p+n*.036f,false);
    float d=max(abs(t.x),abs(t.y));
    if(d<=.916f)return occlusionPCF(map,t,false);
    float3 outer=sunProj(p+n*.117f,true);
    float dist=max(abs(outer.x),abs(outer.y));
    half far=dist>=1.f?1.h:mix(occlusionPCF(wide,outer,true),1.h,half(smoothstep(.962f,1.f,dist)));
    return d>=1.f ? far:mix(occlusionPCF(map,t,false),far,half(smoothstep(.916f,1.f,d)));
}

// One optical path per pane. A solid has two boundary hits, so each one
// applies the square root of the pane's transmittance. Read the existing
// HDR sample in tile memory without touching the motion ID behind glass.
fragment half4 glazing(half4 under [[color(0)]],Varying in [[stage_in]],constant Frame& cam [[buffer(1)]],
                texture2d<half> hemisphere [[texture(7)]],
                texturecube_array<half> cubes [[texture(8)]],constant Room* rooms [[buffer(3)]]){
    float3 p=in.world, toEye=cam.eye.xyz-p;
    float distance=max(length(toEye),.0001f);
    float3 v=toEye/distance,n=normalize(float3(in.normal)+.00001f);
    float cosV=saturate(abs(dot(n,v)));
    float3 r=reflect(-v,n);
    half m=half(1.f-cosV);
    half fresnel=m*m*m*m*m;
    // Single perforated guard sheet. Blend to the open-area ratio before
    // the pitch becomes subpixel so the far railing cannot form moiré.
    if(in.uv.x<0.f){
        float2 g=float2(p.x+p.z,p.y)*86.f;
        float2 uv=float2(g.x+g.y,g.y-g.x)*.70710678f;
        float radius=length(fract(uv)-.5f);
        float2 step=fwidth(uv);
        float span=max(.012f,max(step.x,step.y));
        float metal=mix(smoothstep(.243f-.48f*span,.243f+.48f*span,radius),
                        .814f,smoothstep(.22f,.77f,span));
        half opacity=half(mix(1.f,metal,smoothstep(.0f,.63f,cosV)));
        half3 plate=in.color*in.color;
        // The road above shields both faces, with skylight at its edges.
        // The lit handrail is a separate fitting, never a white mesh.
        half daylight=half(1.f-smoothstep(43.f,57.f,p.z)+smoothstep(69.f,87.f,p.z));
        half brightness=.186h+.267h*daylight+.071h*fresnel;
        half3 albedo=plate*brightness+half3(.017,.016,.013)*fresnel;
        return half4(mix(under.rgb,albedo,opacity),1.h);
    }
    half f0=half(in.uv.x);
    half spec=mix(f0,.85h,fresnel);
    bool boxed=in.uv.y<0;
    if(boxed)spec=1.h-sqrt(1.h-spec);
    half path=half(abs(in.uv.y)*rsqrt(.56f+.44f*cosV*cosV))*(boxed?.5h:1.h);
    // A low-iron laminate is nearly neutral across its face. The tint is
    // visible at a cut edge, where light travels much further in the sheet.
    half3 loss=.41h+1.72h*(1.h-in.color*in.color);
    float4 e=float4(in.edges);
    float2 size=e.xy+e.zw;
    float edge=min(min(e.x,e.y),min(e.z,e.w));
    float span=min(size.x,size.y);
    float px=max(.0001f,2.f*distance*cam.up.w*cam.floor.w);
    float radius=clamp(span*.022f,.001f,.0085f);
    half bevel=half(smoothstep(.001f,.021f,span)*saturate((radius+.5f*px-edge)/px)*saturate(2.f*radius/px));
    half rim=half(smoothstep(.003f,.023f,span)*saturate((.0025f+.5f*px-edge)/px)*saturate(.009f/px));
    bool inside=cam.flags.z>0 && distance<90.f && p.y<25.f && p.z> -115.f && p.z<160.f;
    float lod=clamp(.44f+distance*.027f,.44f,2.95f);
    half3 env=inside?localReflection(p,r,lod,rooms,cubes):sky(r,hemisphere);
    if(p.y>59.4f && p.y<64.f && cam.eye.y>50.f){
        // Reflected interior and anti-glare glazing.
        half3 cabin=mix(half3(.095,.103,.124),half3(.30,.34,.37),half(max(-r.y,0.f)));
        env=mix(cabin,env,(abs(n.y)>.7?.015h:.125h));
    }
    path+=.39h*bevel;
    loss=mix(loss,half3(1.84h,.75h,.94h),bevel);
    spec=mix(spec,.18h,rim);
    half3 transmit=(1.h-spec)*exp2(-path*loss*1.442695h);
    half3 bounced=env*spec+half3(.089,.145,.152)*rim;
    if(p.y>6.f && p.z>0.f && p.z<27.f && abs(n.y)>.6f){
        // Filmed skylight. Part of the 40% nominal transmitted daylight
        // is diffuse. Retain a cool sky gradient around the solar highlight.
        half3 back=sky(-v,hemisphere);
        // A fixed veil washes out darker blue sectors. Scale the scattered
        // component with incident sky radiance until the film saturates.
        half skyY=dot(back,half3(.2126h,.7152h,.0722h));
        half3 scatter=half3(.183,.251,.326)*min(1.h,1.93h*skyY)+.073h*back;
        bounced+=scatter*(1.h-spec);
        transmit*=half3(.384,.405,.413);
    }
    return half4(bounced+transmit*under.rgb,1.h);
}

float2 surfaceUV(float3 p,float3 n){
    return abs(n.y)>.63f?p.xz:float2(abs(n.x)>.66f?p.z:p.x,p.y);
}
float3 bump(float3 n,half2 encoded,float amplitude,bool swapped=false){
    float2 a=(float2(encoded)*2.f-1.f)*amplitude;
    if(swapped)a=a.yx;
    float3 slope=abs(n.y)>.63f?float3(a.x,0,a.y):
                 abs(n.x)>.66f?float3(0,a.y,a.x):float3(a.x,a.y,0);
    return normalize(n+slope);
}
// Atlas voxels map renderer-space XYZ (up=Y, Z=-Blender Y). Only cells
// that held constant sky have been reused. The two T2 halves overlap by
// two probes around X=656 so the trilinear support spans the seam.
constant uint3 grid=uint3(768,256,44);
bool t2Grid(float3 p){
    return p.z>=816.f && p.z<=1104.f && p.x>=416.f && p.x<=896.f && p.y<2.f;
}
bool aeroGrid(float3 p){
    return p.z>=160.f && p.z<=284.f && p.x>=-56.f && p.x<=124.f && p.y<2.f;
}
float3 gridUV(float3 p){
    if(t2Grid(p)){
        bool east=p.x>=656.f;
        float3 u=float3(1.f+(p.x-(east?656.f:416.f))*.625f,
                        112.f+(p.z-816.f)*.5f,20.f+p.y);
        u=clamp(u,float3(.5f,112.5f,.5f),float3(151.5f,255.5f,21.5f));
        if(east)u.z+=22.f;
        return u/float3(grid);
    }
    if(aeroGrid(p)){
        float3 u=float3(624.f+(p.x+56.f)*.8f,144.f+(p.z-144.f)*.8f,20.f+p.y);
        return clamp(u,float3(624.5f,144.5f,.5f),float3(767.5f,255.5f,21.5f))/float3(grid);
    }
    float x=clamp(p.x,-224.f,224.f);
    float3 u=float3(384+x+(p.x-x)*.25f,128+p.z-.5f*max(p.z-84.f,0.f),20+p.y);
    // Old sky lookups next to the islands must not bleed into their rooms.
    if(u.x<152.5f && u.y>111.5f)u.x=153.5f;
    if(u.x>623.5f && u.y>143.5f && u.z<22.5f)u.x=622.5f;
    return u/float3(grid);
}
float remoteWeight(float3 p){
    float side=t2Grid(p)?min(min(p.x-416.f,896.f-p.x),min(p.z-816.f,1104.f-p.z)):
                         min(min(p.x+56.f,124.f-p.x),284.f-p.z);
    return saturate(min(side*.15f,min(.8f*(20.f+p.y),.33f*(2.f-p.y))));
}
half roomCoverage(float3 p){
    if(t2Grid(p)||aeroGrid(p))return half(remoteWeight(p));
    // The ground floor is 1.4 m above the bottom of the volume. Do not
    // mix in 70 percent of outdoor sky at eye level inside a closed hall.
    float low=20.f+p.y;
    bool enclosed=(abs(p.x)<166.f && p.z> -57.f && p.z< -3.f) ||
                  (p.x>264.f && p.x<308.f && p.z> -68.f && p.z< -31.f) ||
                  (p.z> -112.f && p.z< -80.f &&
                   ((p.x> -448.f && p.x< -320.f)||(p.x> -192.f && p.x< -104.f)));
    if(enclosed)low*=5.f;
    return half(saturate(min(864.f-abs(p.x),min(min(128.f+p.z,172.f-p.z),min(24.f-p.y,low)))*.15f));
}
// The original 2048 rows remain unchanged. Additional rectangles use
// four samples/metre and start at (origin.x, origin.y, origin.z) in XYZ.
// These constants must match between the baker and the viewer.
struct FloorTile {int4 rect; float3 origin;};
constant FloorTile floors[]={
    {int4(1824,2048,1824,512),float3(432,-18.6f,968)}, // 0 T2 main
    {int4(0,2304,1824,256),float3(432,-18.6f,904)}, // 1 T2 entry
    {int4(1168,2048,656,256),float3(724,-18.6f,840)}, // 2 T2 domestic
    {int4(6496,2448,656,80),float3(724,-18.6f,820)}, // 3 T2 end
    {int4(6080,2208,304,272),float3(500,-13.6f,908)}, // 4 T2 upper
    {int4(6384,2208,40,160),float3(506,-16.1f,930)}, // 5 T2 ramp
    {int4(7680,2048,400,128),float3(-24,-11.7f,204)}, // 6 Aero upper
    {int4(7944,2176,64,192),float3(-8,-11.7f,156)}, // 7 Aero link
    {int4(7680,2176,264,224),float3(34,-18.6f,202)}, // 8 Aero lower
    {int4(0,2048,928,192),float3(144,-11.7f,-80)}, // 9 T1 domestic
    {int4(4800,2464,1088,96),float3(376,-11.7f,-82)}, // 10 T1 south
    {int4(928,2048,208,120),float3(320,-4.8f,-48)}, // 11 T1 domestic lounge
    {int4(8008,2176,160,160),float3(266,-18.6f,-70)}, // 12 T1 bus
    {int4(4800,2208,1280,224),float3(-148,-18.6f,-56)}, // 13 T1 reclaim
    {int4(3648,2208,1152,328),float3(-144,-11.7f,-80)}, // 14 T1 2F
    {int4(4800,2432,1152,32),float3(-144,-5.0f,-12)}, // 15 T1 service 3F
    {int4(6496,2048,1184,400),float3(-148,-4.8f,-110)}, // 16 T1 central 3F
    {int4(3648,2048,2848,80),float3(-840,-4.8f,-97)}, // 17 T1 north 3F
    {int4(3648,2128,2848,80),float3(128,-4.8f,-97)}, // 18 T1 south 3F
    {int4(7152,2448,832,80),float3(-104,0.0f,-82)}, // 19 T1 4F
    {int4(928,2176,192,64),float3(-192,-4.8f,-112)}, // 20 T1 north club
    {int4(7984,2448,192,64),float3(144,-4.8f,-112)}, // 21 T1 south club
    {int4(584,2240,96,64),float3(584,-18.6f,888)}, // 22 T2 curb
    {int4(5888,2480,512,80),float3(-448,-18.6f,-112)}, // 23 T1 G15 bus gates
    {int4(7680,2400,512,48),float3(-448,-18.6f,-92)}, // 24 T1 G15 bus gates
    {int4(0,2240,352,64),float3(-192,-18.6f,-112)}, // 25 T1 G18 bus gates
    {int4(704,2240,352,64),float3(-192,-18.6f,-96)}, // 26 T1 G18 bus gates
    {int4(3648,2536,192,16),float3(-24,-5.0f,1)}, // 27 T1 service stair
    {int4(3840,2536,16,16),float3(512,-16.1f,912)}, // 28 T2 stair landing
    {int4(3860,2536,256,20),float3(-32,-18.32f,66)}, // 29 T1 pickup
    {int4(4116,2536,192,16),float3(-24,-16.1685f,67)}, // 30 T1 pickup mezzanine
    {int4(4308,2536,192,16),float3(-24,-13.8515f,67)}, // 31 T1 pickup mezzanine
    {int4(352,2240,232,64),float3(-24,-18.6f,214)}, // 32 Aero lower atrium
    {int4(4500,2536,232,24),float3(-24,-18.6f,230)}, // 33 Aero lower atrium
    // Rear stands 1, 3, 4, 5, 35, 36. One square spans the circular
    // cabin floor and its metal door sill. The next six cover the rotundas.
    // Stand 36 alone extends past the existing 8 px/m gallery at its elbow.
    {int4(8008,2336,24,24),float3(-462,-13.97f,-40)}, // 34 cab 1
    {int4(8032,2336,24,24),float3(-612,-16.04f,-40)}, // 35 cab 3
    {int4(8056,2336,24,24),float3(-685,-16.04f,-40)}, // 36 cab 4
    {int4(8080,2336,24,24),float3(-771,-15.34f,-40)}, // 37 cab 5
    {int4(8104,2336,24,24),float3(856,-16.04f,-36)}, // 38 cab 35
    {int4(8128,2336,24,24),float3(800,-16.04f,-40)}, // 39 cab 36
    {int4(8008,2360,24,24),float3(-466,-13.34f,-57)}, // 40 rotunda 1
    {int4(8032,2360,24,24),float3(-617,-13.34f,-56)}, // 41 rotunda 3
    {int4(8056,2360,24,24),float3(-690,-13.34f,-56)}, // 42 rotunda 4
    {int4(8080,2360,24,24),float3(-777,-13.34f,-57)}, // 43 rotunda 5
    {int4(8104,2360,24,24),float3(845,-13.34f,-49)}, // 44 rotunda 35
    {int4(8128,2360,24,24),float3(795,-13.34f,-56)}, // 45 rotunda 36
    {int4(8152,2336,24,24),float3(768,-11.7f,-81)}, // 46 elbow 36
    // Spare corner below the club. Keep the three split stair levels
    // apart from adjacent ceilings even though their footprints overlap.
    {int4(7984,2512,160,40),float3(226,-18.6f,-70)}, // 47 domestic bus lift
    {int4(8144,2512,16,24),float3(115,-8.25f,-110)}, // 48 south stair
    {int4(8160,2512,16,16),float3(-97,-9.4f,-104)}, // 49 north lower
    {int4(8176,2512,16,16),float3(-102,-7.1f,-104)}, // 50 north upper
    {int4(8160,2528,16,16),float3(-398,-15.15f,-94)}, // 51 bus 15
    {int4(8176,2528,16,16),float3(-172,-15.15f,-108)}, // 52 bus 18
    {int4(6496,2528,32,24),float3(-79,-18.6f,-61)}, // 53 reclaim lift north
    {int4(6528,2528,32,24),float3(36,-18.6f,-61)}, // 54 reclaim lift south
    {int4(6560,2528,16,16),float3(-21,-15.0065f,38)}, // 55 curb landing north
    {int4(6576,2528,16,16),float3(17,-15.0065f,38)}, // 56 curb landing south
};
constant int firstBridge=34,firstLanding=47;
float t2Ramp(float2 p){
    float rise=clamp(p.y-934.5f,0.f,35.f)*(1.f/14.f);
    return -16.1f+(p.x<511.15f?-rise:rise);
}
// The original atlas left 128 empty columns beside the station and a
// second 128 below the lower hall. Each patch stays on one physical deck.
FloorTile passage(int i){
    int j=i;
    if(j<9)return {int4(7040,140*j,128,140),float3(-144+32*j,0,30)};
    j-=9;
    if(j<10)return {int4(7040,1260+20*j,128,20),float3(-160+32*j,-18.6f,27)};
    j-=10;
    if(j<2)return {int4(7040,1460+100*j,96,100),float3(j==0?-84:60,-11.7f,2)};
    if(j<4)return {int4(7040+48*(j-2),1660,48,100),float3(j==2?-128:116,-11.7f,2)};
    j-=4;
    if(j<12){
        float centre=j%3==0?64.2f:j%3==1?79.8f:122.4f;
        float x=(j%6<3?-centre:centre)-4.f;
        return {int4(7040+32*(j%4),1760+88*(j/4),32,88),float3(x,-11.7f,j<6?37:59)};
    }
    j-=12;
    bool rear=j>=6;
    j%=6;
    int row=rear?1648+64*j:1408+40*j;
    return {int4(6912,row,128,rear?64:40),float3((j<3?-138:42)+32*(j%3),-11.7f,rear?80:27)};
}
float2 passageUV(float3 p){
    float x=p.x,z=p.z,h=p.y;
    float a=abs(x);
    if(z<2.f || z>96.f)return float2(-1);
    int i=-1;
    if(h>=-.045f && h<=.185f && a<=144.f && z>=30.f && z<=65.f){
        i=min(8,int((x+144.f)/32.f));
    }else if(h>=-18.62f && h<=-18.285f && a<=160.f && z>=27.f && z<32.f){
        i=9+min(9,int((x+160.f)/32.f));
    }else if(abs(h+11.7f)<.06f && a>42.f && a<=130.f){
        if(z<27.f)i=(a<100.f?19:21)+(x>0.f?1:0);
        else if(z<37.f || z>=80.f)
            i=(z>=80.f?41:35)+(x<0.f?int((x+138.f)/32.f):3+int((x-42.f)/32.f));
        else i=23+(z>=59.f?6:0)+(x>0.f?3:0)+(a<72.f?0:a<100.f?1:2);
    }
    if(i<0)return float2(-1);
    FloorTile tile=passage(i);
    float2 q=(p.xz-tile.origin.xz)*4.f,size=float2(tile.rect.zw);
    if(any(q<0.f)||any(q>size))return float2(-1);
    return float2(tile.rect.xy)+clamp(q,float2(.5f),size-.5f);
}
// Old floorUV tests take precedence. Clamp half a texel at every edge:
// even very shallow angles must never interpolate with a different storey.
float2 extraFloorUV(float3 p){
    float x=p.x,z=p.z,h=p.y;
    int j=-1;
    if(z>=816.f){
        if(x>=507.12f && x<=515.18f && z>=930.6f && z<=969.5f &&
           abs(h-t2Ramp(p.xz))<.025f)j=5;
        else if(abs(h+18.6f)<.12f)j=z>=968.f?0:z>=904.f?1:z>=888.f&&x<724.f?22:z>=840.f?2:3;
        else if(abs(h+16.1f)<.08f)j=28;
        else if(abs(h+13.6f)<.12f)j=4;
    }else if(z>=156.f){
        if(abs(h+11.7f)<.12f)j=z>=204.f?6:7;
        else if(abs(h+18.6f)<.12f)j=x>=34.f?8:z<230.f?32:33;
    }else if(abs(x)>430.f && z>=-57.f && z<=-30.f && h< -13.f && h> -16.1f){
        // One cab and rotunda per walkable bridge. Reject nearby equipment
        // at another height, then apply the same rectangle bounds as floors.
        int gate=x< -730.f?3:x< -650.f?2:x< -530.f?1:x<0.f?0:x<830.f?5:4;
        int index=firstBridge+gate+(z< -42.f?6:0);
        if(abs(h-floors[index].origin.y)<.012f)j=index;
    }else if(abs(h+11.7f)<.12f){
        j=x>768.f && x<774.f && z< -75.f?firstBridge+12:x>=376.f?10:x>=144.f?9:14;
    }
    else if(abs(h+18.6f)<.12f){
        if(z< -78.f && x< -100.f)j=x< -300.f?(z< -92.f?23:24):(z< -96.f?25:26);
        else if(z< -56.f && abs(x)<100.f)j=firstLanding+(x<0.f?6:7);
        else j=x>=266.f?12:x>=226.f?firstLanding:13;
    }
    else if(abs(h+4.8f)<.10f){
        if(x>=320.f && z> -50.f)j=11;
        else if(abs(x)<148.f)j=16;
        else if(z< -96.f)j=x<0.f?20:21;
        else j=x<0.f?17:18;
    }else if(abs(h+15.15f)<.014f && z< -90.f)j=firstLanding+(x< -300.f?4:5);
    else if(z>38.f && z<42.f && abs(h+15.0065f)<.014f)j=firstLanding+(x<0.f?8:9);
    else if(z< -100.f && abs(h+8.25f)<.014f)j=firstLanding+1;
    else if(z< -100.f && abs(h+9.4f)<.014f)j=firstLanding+2;
    else if(z< -100.f && abs(h+7.1f)<.014f)j=firstLanding+3;
    else if(abs(h+5.f)<.10f)j=z>0.f?27:15;
    else if(abs(h)<.10f)j=19;
    else if(z>=66.f && z<=71.f && abs(x)<32.f){
        if(abs(h+18.32f)<.065f)j=29;
        else if(abs(h+16.1685f)<.065f)j=30;
        else if(abs(h+13.8515f)<.065f)j=31;
    }
    if(j<0)return float2(-1);
    FloorTile tile=floors[j];
    float2 a=(p.xz-tile.origin.xz)*4.f, dimensions=float2(tile.rect.zw);
    if(any(a<0.f)||any(a>dimensions))return float2(-1);
    return float2(tile.rect.xy)+clamp(a,float2(.5f),dimensions-.5f);
}
float2 floorUV(float3 p){
    float x=p.x,y=-p.z,h=p.y;
    if(abs(h)<.10f && abs(x)<223 && y> -31 && y<63.8f && !(p.z>30.7f&&abs(x)<=144.f))
        return float2(x+224,y+32)*14.f;
    if(abs(h+11.7f)<.12f && abs(x)<42.54f && y> -162.88f && y<7.54f)
        return float2(7680,0)+float2(x,y+163)*12.f;
    if(p.z>2.f && p.z<=96.f){
        float2 tile=passageUV(p);
        if(tile.x>=0.f)return tile;
    }
    if(abs(h+11.7f)<.12f && abs(x)<859 && y>76.1f && y<115.9f)
        return float2(0,x<0?1408:1728)+float2(abs(x)+4,y-76)*8.f;
    bool low=abs(h+18.6f)<.12f;
    if(abs(x)<191.f && (low || abs(h+5.f)<.1f) && y>(low?-27.4f:-1.9f) && y<(low?4.4f:5.9f)){
        float row=floor((x+192.f)/96.f);
        float u=clamp((x+192.f-row*96.f)*8.f,.5f,767.5f);
        return float2(6272.f+u,(low?256.f*row:1024.f+64.f*row)+(y+(low?27.5f:2.f))*8.f);
    }
    if(abs(h+4.8f)<.1f&& x> -19.9f&&x<34.6f&&y>58.1f&&y<67.f)
        return float2(6272,1280)+float2(x+20,y-58)*14.f;
    return extraFloorUV(p);
}
float2 canopyUV(float3 p){
    return float2(p.x/28.8f+.5f,clamp(-p.z/86.4f,.0006f,.9994f));
}
float diffuserWidth(float y){
    float a=1.97f+.0516f*y,b=3.24f+.062f*(79.2f-y);
    float overlap=saturate(1.f-abs(a-b)/1.32f);
    return min(a,b)-.33f*overlap*overlap;
}
half pow5(half v){half a=v*v;return a*a*v;}
half3 envBRDF(half3 f0,half rough,half cosV){
    // Split-sum approximation for a GGX lobe integrated over the hemisphere.
    half4 r=rough*half4(-1,-.0275,-.572,.022)+half4(1,.0425,1.04,-.04);
    half q=min(r.x*r.x,exp2(-9.28h*cosV))*r.x+r.y;
    half2 ab=half2(-1.04,1.04)*q+r.zw;
    return max(f0*ab.x+ab.y,0.h);
}
half3 directSpec(float3 n,float3 v,float3 l,half3 f0,half roughness) {
    float3 h=normalize(v+l);
    float nl=saturate(dot(n,l)),nv=saturate(dot(n,v)),nh=saturate(dot(n,h));
    float a=max(.055f,float(roughness*roughness)),a2=a*a;
    float t=(1.f-nh*nh)+nh*nh*a2;
    float distribution=a2/(t*t+.00001f);
    float visibility=.5f/max(.001f,nl*(nv*(1.f-a)+a)+nv*(nl*(1.f-a)+a));
    half3 f=f0+(1.h-f0)*pow5(half(1.f-saturate(dot(v,h))));
    return f*half(min(23.f,distribution*visibility));
}
// The paint field and the pressure shell share ONE normal. Registration,
// airline lettering and safety markings are ink under the clear coat.
// In particular, black lettering is not glass. The cooker marks only
// charts that have cabin glazing, and the dark parts of those charts
// receive a separate Fresnel and roughness response.
half3 airframe(float3 p,float3 n,float3 v,float dist,half3 base,half ao,
               uint k,uint finish,half marker,half solar,float3 sun,
               texture2d<half> hemisphere,texture2d<half> detail,
               texture2d_array<half> materials,texturecube_array<half> cubes,
               constant Room* rooms,bool reflectScene,bool inflight){
    bool ink=k==13u,visor=!ink&&finish==1u;
    bool tyre=!ink&&finish==2u;
    bool hub=ink && marker>.23h && marker<.4h;
    bool metal=!ink&&(finish==3u||finish==4u);
    bool wing=!ink&&finish==5u;
    half pane=visor?1.h:ink&&marker<.16h?
        1.h-smoothstep(.064h,.276h,base.g):0.h;
    half clear=metal||hub||tyre?0.h:1.h-pane;
    // Geometric insets shade via real sunlight. Limit the low-frequency
    // vertex AO term on long, curved faces, especially at flush door seals.
    ao=mix(ao,1.h,clear*.82h);
    half rough=tyre?.73h:metal?(finish==3u?.246h:.379h):hub?.39h:wing?.396h:.378h;
    rough=mix(rough,.188h,pane);
    if(dist<85.f && !inflight){
        // Meter-scale variation in the reflection, independent of texture
        // resolution. The low-amplitude normal perturbation never changes
        // a silhouette or the registration of the livery.
        float2 shell=float2(-p.z+.163f*p.x,p.y+.5f*p.x);
        half4 satin=materials.sample(micro,shell*float2(.65f,.9f),3);
        half stain=detail.sample(micro,shell*float2(.25f,.44f)).g-.5h;
        float close=1.f-smoothstep(46.f,85.f,dist);
        half grain=half(close)*(tyre?.27h:metal?.081h:.034h);
        n=bump(n,satin.rg,float(grain)*(1.f-.90f*float(pane)));
        rough+=grain*(satin.a-.5h)+half(close)*.041h*stain;
        base*=1.h+grain*(satin.b-.5h)+half(close)*.029h*stain;
    }
    // Approximate the filtering of subpixel curvature. A subpixel solar
    // highlight should broaden rather than flash through an entire pixel.
    float variance=min(.085f,.24f*(dot(dfdx(n),dfdx(n))+dot(dfdy(n),dfdy(n))));
    rough=half(sqrt(clamp(float(rough*rough)+variance,.010f,.85f)));
    half cosV=half(saturate(dot(n,v)));
    half metalness=metal?.81h:hub?.43h:wing?.19h:0.h;
    half3 f0=mix(mix(half3(.036,.037,.039),half3(.059,.066,.071),pane),base,metalness);
    if(tyre)f0=half3(.022);
    float3 r=reflect(-v,n);
    // Upper blue vault, pale horizon, darker concrete rebound on the keel.
    half up=half(saturate(.5f+.5f*n.y));
    half3 bounce=mix(half3(.21,.20,.184),half3(.462,.594,.781),up*up);
    // Side-facing lacquer receives a broad horizon band in the sky and
    // diffuse light scattered back from the bright concrete on both sides.
    half horizon=4.h*up*(1.h-up);
    bounce+=half3(.114,.119,.123)*horizon;
    half height=half(saturate((p.y+18.75f)*.32f));
    bounce*=.55h+.45h*height;
    half3 env;
    if(reflectScene && !inflight){
        uint id=abs(p.x)<160.f?10u:11u;
        Room room=rooms[id];
        float3 q=p;
        q.x-=room.eye.w*round((q.x-room.eye.x)/room.eye.w);
        // Intersect ground and terminal, and leave the sky at infinity.
        float3 b=select(room.low.xyz,room.high.xyz,r>0.f);
        float3 t=abs(b-q)/max(abs(r),float3(.0001f));
        float3 delta=q+min(t.y,t.z)*r-room.eye.xyz;
        float3 dir=mix(delta,r*32.f,smoothstep(.00f,.29f,r.y));
        float lod=clamp(6.77f*float(rough)+.006f*dist+.81f*float(clear),.55f,5.35f);
        env=cubes.sample(roomLens,dir,id,level(lod)).rgb;
    }else{
        env=mix(half3(.34,.326,.31),sky(r,hemisphere),half(smoothstep(-.14f,.075f,r.y)));
    }
    half3 pigment=base*(1.h-metalness)*(.964h-.24h*pow5(1.h-cosV));
    pigment*=1.h-.87h*pane;
    half3 direct=half3(2.19,1.91,1.61)*half(saturate(dot(n,sun)))*solar;
    half3 color=pigment*(bounce*ao+direct);
    color+=env*min(envBRDF(f0,rough,cosV),half3(.91))*sqrt(ao);
    if(any(direct>0.h)){
        half3 spec=directSpec(n,v,sun,f0,rough);
        // Filter the small solar image in the clear coat. The same lobe
        // covers the paint and its lettering, without testing livery colour.
        half lobe=max(spec.r,max(spec.g,spec.b));
        spec*=mix(1.h,.9h/(1.h+lobe*13.5h),clear);
        color+=direct*spec;
    }
    // Clear coat has a second, broader shoulder. Do not apply it to rubber.
    color+=env*(.009h*clear)*(.72h+pow5(1.h-cosV))*ao;
    return max(half3(.0001),color);
}

half lightThroughRoof(float3 p) {
    float2 skylight=p.xz+float2(.51f,.32f)*(8.04f-p.y);
    return p.y<8.04f && abs(skylight.x)<202.f && skylight.y>0.f && skylight.y<26.8f ? .4h:1.h;
}

// Coverage is shared by all parts of one aircraft. A single screen-space
// threshold avoids transparency ordering and seeing through a wing joint.
// Keep coverage writes off the pipeline used for millions of static faces.
// Four MSAA samples settle to an exact object code only if they cover
// the same material. Three tagged samples plus one background sample
// can never reach the smallest code (193). Reject those silhouette pixels.
constant bool writeMotion [[function_constant(0)]];
half objectCode(uint kind){
    uint id=kind>>16u;
    return id==0u?0.h:half(192u+id)*(1.h/255.h);
}
struct OpaqueTint {
    half4 color [[color(0)]];
    half code [[color(1), function_constant(writeMotion)]];
};
struct FlightTint {
    half4 color [[color(0)]];
    uint mask [[sample_mask]];
    half code [[color(1), function_constant(writeMotion)]];
};
fragment FlightTint flightPaint(Varying in [[stage_in]],constant Frame& cam [[buffer(1)]],
                array<texture2d<half>,16> artwork [[texture(14)]],depth2d<float> light [[texture(1)]],
                texture2d<half> detail [[texture(4)]],depth2d<float> wide [[texture(6)]],
                texture2d<half> hemisphere [[texture(7)]],texturecube_array<half> cubes [[texture(8)]],
                texture2d_array<half> material [[texture(11)]],constant Room* rooms [[buffer(3)]],
                depth2d<float> aircraftDepth [[texture(0)]],constant float4* airLight [[buffer(4)]],
                constant float* opacity [[buffer(5)]]){
    uint i=(in.kind>>9u)&7u;
    uint k=in.kind&15u, bank=(in.kind>>4u)&(k==13u?15u:7u);
    half3 base=k==13u?artwork[bank].sample(atlasSample,in.uv).rgb:in.color;
    float3 delta=cam.eye.xyz-in.world;
    float d=max(length(delta),.00001f);
    float3 v=delta/d,n=normalize(float3(in.normal)+.00001f);
    if(dot(n,v)<0.f)n=-n;
    bool tower=cam.eye.y>40.f;
    float3 sun=normalize(float3(.51f,1.f,.32f));
    half visibility=dot(n,sun)>0.f?shadow(light,wide,in.world,n,cam.site):0.h;
    visibility*=shellVisibility(aircraftDepth,airLight[i],i,in.world,n);
    half3 body=airframe(in.world,n,v,d,base*base,in.visibility*in.visibility,k,bank,in.color.g,
                        visibility,sun,hemisphere,detail,material,cubes,rooms,false,true);
    if(tower)body*=.851h;
    half fog=half(1.f-exp(-d*(tower?.000082f:.000168f)));
    uint mask=0xffffffffu;
    if(opacity[i]<1.f){
        float noise=fract(52.982f*fract(dot(floor(in.position.xy),float2(.06711056f,.00583715f))));
        float4 samples=fract(noise+float4(0.f,.5f,.25f,.75f));
        uint4 hits=select(uint4(0),uint4(1,2,4,8),samples<opacity[i]);
        mask=hits.x|hits.y|hits.z|hits.w;
    }
    return {half4(mix(body,half3(.47,.597,.74),fog),1),mask,objectCode(in.kind)};
}

fragment OpaqueTint shade(Varying in [[stage_in]],constant Frame& cam [[buffer(1)]],
                     array<texture2d<half>,16> artwork [[texture(14)]],depth2d<float> light [[texture(1)]],
                     texture2d<half> mirror [[texture(2)]],texture3d<half> probes [[texture(3)]],
                     texture2d<half> detail [[texture(4)]],texture2d<half> ground [[texture(5)]],
                     depth2d<float> wide [[texture(6)]],texture2d<half> hemisphere [[texture(7)]],
                     texturecube_array<half> cubes [[texture(8)]],constant Room* rooms [[buffer(3)]],
                     texture3d<half> moments [[texture(9)]],texture2d<half> canopy [[texture(10)]],
                     texture2d_array<half> material [[texture(11)]],texture2d<half> charts [[texture(12)]],
                     texture2d<half> solar [[texture(13)]],
                     texture2d<half> apronField [[texture(30)]],
                     depth2d<float> aircraftDepth [[texture(0)]],
                     constant float4* airLight [[buffer(4)]],constant float* opacity [[buffer(5)]]){
    float3 pos=in.world;
    float3 toEye=cam.eye.xyz-pos;
    float dist=max(length(toEye),.00001f);
    float3 v=toEye/dist;
    float3 face=normalize(float3(in.normal)+.00001f);
    if(dot(face,v)<0)face=-face;
    float3 n=face;
    uint k=in.kind&15u;
    uint bank=(in.kind>>4)&15u;
    bool close=cam.flags.z>.5f && cam.floor.y<.5f;
    half3 base=in.color*in.color;
    half ao=in.visibility*in.visibility;
    if(k==15 || k==8){
        // The inset surface is behind a milled return. Cut-out numerals use
        // distance near the eye and filtered coverage in the mip chain.
        half3 art=artwork[bank].sample(atlasSample,in.uv).rgb;
        float4 e=float4(in.edges);
        float2 size=max(float2(.0001f),e.xy+e.zw);
        float2 st=e.xy/size;
        float edge=min(min(e.x,e.y),min(e.z,e.w));
        float lip=min(.021f,.048f*min(size.x,size.y));
        half reveal=half(smoothstep(.0f,lip,edge));
        half cosine=half(saturate(dot(n,v)));
        half grazing=pow5(1.h-cosine);
        if(k==8 && in.color.r>.37h && in.color.r<.43h){
            // Twin patterned inserts. UVs use the two sides of an atlas
            // swatch. Edge loss is measured from each individual aperture.
            float u=(st.x>=.5f?st.x-.524f:st.x)/.476f;
            float border=min(min(u,1.f-u)*size.x,min(st.y,1.f-st.y)*size.y);
            half reveal=half(smoothstep(0.f,.033f,border));
            half weave=material.sample(micro,surfaceUV(pos,n)*2.1f,5).b-.5h;
            half gain=(.539h+.193h*reveal+.137h*weave)*(.88h+.12h*cosine);
            half3 diffuser=mix(art*art,art,.108h)*half3(.983,1.013,1.06)+.012h;
            return {half4(diffuser*gain,1),objectCode(in.kind)};
        }
        bool gate=in.color.r<.30h;
        half3 bounce=half3(.17,.183,.20);
        if(close && dist<65.f && pos.z> -116.f && pos.z<160.f){
            // The idle polarizer is a dark mirror. Instruments and overhead
            // monitors have a shallower anti-glare treatment than sign foils.
            float lod=(k==8?(in.color.r<.3h?.95f:1.68f):3.75f)+saturate(dist*.032f);
            half3 reflected=localReflection(pos,reflect(-v,n),lod,rooms,cubes);
            bounce=mix(bounce,min(reflected,half3(1.6)),half(1.f-smoothstep(43.f,65.f,dist)));
        }
        half contact=(.70h+.30h*reveal)*(.70h+.30h*ao);
        if(k==8){
            // RGB is the material ID, never the picture. A black frame on a
            // live display retains the polarizer leakage. Standby means no
            // backlight at all. No synthetic scanlines or grid at a distance.
            half tag=in.color.r;
            bool idle=tag<.30h, media=tag>.45h&&tag<.62h;
            bool touch=tag>.65h&&tag<.76h, desk=tag>.78h&&tag<.88h;
            half skew=1.h-cosine;
            half beyond=skew*skew;
            half reflectance=(idle?.062h:touch?.050h:desk?.035h:.026h)+.34h*grazing;
            half3 cover=bounce*reflectance*half3(.88h,.94h,1.h)*(.64h+.36h*contact);
            if(idle){
                half3 black=half3(.003h,.0043h,.0082h)*contact;
                return {half4(black+cover,1),objectCode(in.kind)};
            }
            // View-dependent native contrast behind laminated glass. The
            // return shades the edge by millimetres, not an even dark halo.
            half intensity=media?.67h:touch?.68h:desk?.81h:.98h;
            half2 q=half2(2.f*st-1.f);
            half backlight=(1.h-.028h*dot(q,q))*(.87h+.13h*reveal);
            half3 bias=half3(.93h,.975h,1.015h)+beyond*half3(.012h,-.045h,-.096h);
            half3 light=art*art*bias*intensity*(1.h-.40h*beyond);
            half3 leakage=half3(.0027h,.0036h,.0054h)*(1.h+4.5h*beyond);
            return {half4(cover+(leakage+light)*backlight*(1.h-reflectance),1),objectCode(in.kind)};
        }
        half3 sheen=bounce*(.039h+.11h*grazing);
        // Only the translucent stencil transmits light. The opaque powder
        // coat retains the colour, shadows and broad highlights of its room.
        // A nearby probe in front of (not behind) the face supplies daylight.
        float3 q=pos+n*.52f;
        float3 tc=gridUV(q);
        half3 gi=probes.sample(linearClamp,tc).rgb;
        half4 moment=moments.sample(linearClamp,tc)*2.h-1.h;
        half3 incoming=gi*gi*clamp(3.h+3.6h*dot(half3(n),moment.xyz),1.h,5.7h);
        half3 room=mix(half3(.51,.505,.49),min(incoming,half3(1.4)),.62h)*(.44h+.56h*ao);
        if(pos.z< -116.f||(pos.z>163.f&&!aeroGrid(q)&&!t2Grid(q)))room=half3(.57,.65,.77)*(.47h+.53h*ao);
        float direct=saturate(dot(n,float3(.436,.857,.274)));
        if(direct>0.f)room+=half3(1.76,1.57,1.28)*half(direct)*shadow(light,wide,pos,n,cam.site)*lightThroughRoof(pos);
        half grain=material.sample(micro,surfaceUV(pos,n)*2.25f,3).b-.5h;
        half lower=half(smoothstep(.04f,1.08f,st.y));
        half frameShadow=half(.83f+.17f*smoothstep(.003f,min(.045f,.20f*size.y),e.y));
        half powder=(.91h+.19h*lower)*(1.h+.51h*grain)*contact*frameShadow;
        half3 finish=sheen*(.56h+.26h*lower)*contact;
        float2 q0=2.f*st-1.f;
        half power=half(1.f-.059f*dot(q0,q0))*(.94h+.06h*cosine)*(1.h+.055h*grain)*(.83h+.17h*reveal);
        if(gate){
            // Green stores true area coverage in the mip chain. Red is a
            // signed distance field for the bevel of the inset numerals.
            float2 t=in.uv*float2(artwork[bank].get_width(),artwork[bank].get_height());
            float pixel=clamp(max(length(dfdx(t)),length(dfdy(t))),.055f,16.f);
            float sd=(float(art.r)-.5f)*12.f;
            half ink=mix(half(smoothstep(-.53f*pixel,.53f*pixel,sd)),art.g,half(smoothstep(1.08f,3.75f,pixel)));
            half lipShade=half((1.f-smoothstep(.5f,2.5f,abs(sd)))*saturate(1.4f-pixel*.31f));
            half3 coat=half3(.061,.052,.061)+half3(.075,.061,.072)*lower;
            half3 back=coat*room*powder+finish+half3(.013,.015,.001)*art.b;
            half3 diffuser=half3(.380,.535,.0016)*power*(1.h-.175h*lipShade);
            half3 face=diffuser+half3(.075,.087,.001)*room*contact+.17h*finish;
            // Stand IDs on the boarding bridge are small painted plates.
            if(in.color.g>.46h)face=half3(.82,.704,.018)*room*powder+finish;
            return {half4(mix(back,face,ink),1),objectCode(in.kind)};
        }
        half3 pigment=art*art;
        // White or yellow legends on dark foils, independent of the opaque
        // edge returns. Levels are material codes written by the cooker.
        half strength=max(max(art.r,art.g),art.b);
        half cut=smoothstep(.38h,.92h,strength);
        half lime=saturate((art.g-art.b)*2.35h)*saturate((art.r-.57h)*4.h);
        bool way=in.color.r<.52h;
        bool letters=in.color.r>.66h;
        if(way){
            // Transmitted chartreuse film and cyan-white pictogram tiles.
            // Gate numerals use their own measured yellow diffuser above.
            half white=smoothstep(.74h,.92h,min(art.g,art.b));
            pigment*=half3(1.h-.191h*white,1.h+.23h*lime+.144h*white,1.h+.38h*lime+.21h*white);
        }
        half3 coat=mix(pigment,pigment*.86h+half3(.029,.025,.028),way?.75h*(1.h-cut):0.h);
        half3 substrate=coat*room*powder+finish;
        half3 diffuser=pigment*power*(letters?.46h:way?.58h:.32h);
        half3 ink=mix(substrate,pigment*room*.24h+diffuser+.40h*finish,cut);
        return {half4(ink,1),objectCode(in.kind)};
    }
    if(k==13){
        half3 pigment=artwork[bank].sample(atlasSample,in.uv).rgb;
        base=pigment*pigment;
    }
    if(k==2){
        bool luminaire=min(base.r,base.g)>.57h&&base.b>.37h;
        bool broad=pos.z< -78.f && pos.y< -4.8f && pos.y> -9.f;
        half flux=luminaire?(broad?1.78h:3.97h):1.32h;
        half edge=half(saturate(abs(dot(n,v))));
        return {half4(base*(flux*(.78h+.22h*edge)),1),objectCode(in.kind)};
    }
    if(k==13u ? bank>=14u : (in.kind&128u)!=0u){
        float3 sun=normalize(float3(.51f,1.f,.32f));
        half visibility=parkedVisibility(light,wide,pos,face,cam.site.z>0.f);
        half3 body=airframe(pos,n,v,dist,base,ao,k,bank&7u,in.color.g,visibility,sun,
                            hemisphere,detail,material,cubes,rooms,cam.flags.z>0.f,false);
        bool tower=cam.eye.y>40.f;
        half fog=half(1.f-exp(-dist*(tower?.000082f:.000168f)));
        if(tower)body*=.851h;
        return {half4(mix(body,half3(.47,.597,.74),fog),1),objectCode(in.kind)};
    }
    if(k==14){
        // Split hoops and ten long ribs lie inside the paper. Use the true
        // circumference for the meridians. Filter both before they alias.
        if(pos.z>0.f){
            float h=(pos.y+8.694f)*6.25f;
            // Parameterise by effective meridian length and keep the
            // closest hoops readable as the shell rolls away at either cap.
            float t=h*(12.42f+1.87f*h*h)+.089f*(n.x+.65f*n.z);
            float band=.5f+.5f*cos(t*6.2831853f);
            float hoops=band*band*(1.f-smoothstep(.16f,.59f,fwidth(t)));
            float2 side=n.xz*rsqrt(max(dot(n.xz,n.xz),.0001f));
            float a=side.x, b=a*a;
            float c=a*((16.f*b-20.f)*b+5.f);
            float rib=smoothstep(.887f,.993f,c*c)*(1.f-smoothstep(.03f,.207f,length(fwidth(side))));
            half eye=half(saturate(dot(v,n)));
            half pulp=material.sample(micro,surfaceUV(pos,n)*2.1f,5).b-.5h;
            half incidence=.73h+.36h*eye;
            half transmission=1.019h-.202h*half(hoops)-.114h*half(rib)+.39h*pulp;
            half centre=half(saturate(1.f-(h-.083f)*(h-.083f)));
            half hot=centre*centre*eye*eye;
            half3 radiance=base.g<.1h?
                (half3(.402,.005,.006)+centre*half3(.99,.007,.004)+hot*half3(.801,.011,.003)):
                (half3(.385,.157,.063)+centre*half3(.613,.239,.089)+hot*half3(.448,.177,.058));
            return {half4(radiance*(incidence*transmission*transmission),1),objectCode(in.kind)};
        }
        // Satin paper globe with a wrapped, warm centre and a darker seam.
        float cosine=saturate(dot(v,n));
        half tissue=material.sample(micro,surfaceUV(pos,n)*.87f,5).b-.5h;
        half flux=half(.59f+.66f*cosine+.13f*n.y*n.y);
        return {half4(base*flux*(1.h+.27h*tissue)*half3(1.207,.95,.757),1),objectCode(in.kind)};
    }
    if(k==12){
        // Thin tensioned accent cloth transmits light from the sail above
        // and catches a weak pearly sheen along the two folds.
        float nL=dot(n,normalize(float3(-.37f,.77f,.54f)));
        half lit=half(.85f+.37f*nL+.22f*abs(nL));
        half rim=pow5(1.h-half(saturate(dot(v,n))));
        half vein=material.sample(micro,surfaceUV(pos,n),5).b-.5h;
        half3 textile=base*(lit+.35h*vein)*half3(1.67,.82,.85);
        return {half4(textile+.055h*rim,1),objectCode(in.kind)};
    }
    if(k==9){
        float2 uv=canopyUV(pos);
        half l=canopy.sample(micro,uv).r*2.5h;
        float2 fabric=pos.xz/float2(2.f,2.f);
        half4 tissue=material.sample(micro,fabric,5);
        float bay=fract(pos.x/14.4f)-.5f;
        float span=diffuserWidth(-pos.z);
        float u=bay*14.4f/span;
        half seams=joint(float2(u*2,-pos.z/3.6f),.0048f);
        l*=1.h-.13h*seams+.29h*(tissue.b-.5h)+.19h*(tissue.g-.5h);
        half3 lamp=mix(half3(1.105,.82,.662),half3(1.07,1.01,.993),
                       half(smoothstep(25.f,73.f,-pos.z)));
        half3 c=lamp*l*.63h;
        return {half4(c,1),objectCode(in.kind)};
    }
    bool wood=bank==1 || (bank==0 && pos.z< -79.f && pos.y< -10.1f);
    bool carpet=k==4 && bank==2;
    bool deck=k==4 && n.y>.70f;
    bool footway=deck&&pos.z>=27.f&&pos.z<96.f&&pos.y< -11.57f;
    bool apron=k==0 && (pos.z< -111.45f || (abs(pos.x)>402.f && pos.z<24.f) || cam.eye.y>40.f) && pos.y< -18.68f && pos.y> -19.03f && n.y>.9f;
    bool street=k==0&&face.y>.96f&&abs(pos.x)<196.f&&pos.z>32.f&&pos.z<96.f&&
                pos.y> -18.553f&&pos.y< -18.488f;
    bool satin=k==1;
    bool enamel=satin && base.r>.61h && base.g>.64h && base.b>.64h;
    float2 uv=surfaceUV(pos,face);
    half rough=.58h,metallic=0.h;
    half4 pattern=.5h;
    half joints=0.h;
    float variation=0;
    if(deck && carpet){
        half nap=material.sample(micro,uv*1.72f,5).b-.5h;
        base*=1.h+.21h*nap;
        rough=.91h;
    }else if(deck){
        bool station=pos.z>=96.f;
        float2 cell=wood?uv.yx/float2(.1875f,1.865f):uv/(footway?.60f:station?.8f:1.2f);
        float2 footprint=fwidth(cell);
        if(wood)cell.y+=hash(float2(floor(cell.x),0));
        variation=hash(floor(cell))-.5f;
        float2 coord=wood?uv.yx*float2(.50f,.25f):uv*.5f;
        float2 gx=dfdx(coord),gy=dfdy(coord);
        if(wood)coord+=float2(.83f,.57f)*variation;
        pattern=material.sample(micro,coord,wood?1:0,gradient2d(gx,gy));
        n=bump(n,pattern.rg,wood?.125f:.045f,wood);
        joints=joint(cell,wood?float2(.0061f,.00091f):float2(.0029f),footprint);
        half patina=detail.sample(micro,uv*.139f).r-.5h;
        half tone=1.h+half(variation*(wood?.169f:.084f))+.16h*patina;
        tone+=(wood?.693h:.445h)*(pattern.b-.5h);
        base*=tone*(1.h-(wood?.46h:.46h)*joints);
        if(wood){
            // Slightly amber clear finish. Latewood in the strip is darker
            // and redder, while the reflected skylight remains untinted.
            half density=half(variation)+.74h*(pattern.b-.5h);
            base*=(bank==1?half3(.872,.839,.788):half3(.871,.732,.62))+half3(.065,.016,-.062)*density;
        }
        rough=(wood?.343h:footway?.394h:station?.435h:.295h)+half(variation*.047f)+.24h*(pattern.a-.5h)+.22h*joints;
    }else if(satin){
        metallic=enamel?.17h:.73h;
        rough=enamel?.362h:.369h;
        if(bank==1u && face.y>.9f){
            // Integrate all four tread flutes over the same pixel. Opposite
            // doorways can use either winding and either rectangle diagonal.
            float4 e=float4(in.edges);
            float q=e.x+e.z<e.y+e.w?e.x:e.y;
            float fw=max(fwidth(q),.0002f);
            float4 d=q-float4(.0455f,.0935f,.1415f,.1895f);
            float4 overlap=clamp(min(.0045f,d+.5f*fw)-max(-.0045f,d-.5f*fw),0.f,.009f);
            half grooves=half(saturate(dot(overlap,float4(1.f))/fw));
            base*=1.h-.80h*grooves;
            metallic*=1.h-.76h*grooves;
            rough+=.29h*grooves;
        }
        if(close&&dist<60.f){
            pattern=material.sample(micro,uv,enamel?3:2);
            n=bump(n,pattern.rg,enamel?.143f:.119f);
            rough+=.39h*(pattern.a-.5h);
            base*=1.h+.26h*(pattern.b-.5h);
        }
    }else if(street){
        // Worn aggregate. Use a continuous world projection through
        // adjacent asphalt pours and a smoother finish on lane markings.
        float2 q=pos.xz;
        half4 grit=material.sample(micro,q*.285f,4);
        half dust=detail.sample(micro,q*.162f).r-.5h;
        half tar=detail.sample(micro,q*float2(.033f,.131f)).g-.5h;
        bool paint=pos.y> -18.547f;
        base*=(paint?.92h:.93h)+.42h*(grit.b-.5h)+.24h*dust+.21h*tar;
        rough=paint?.63h:.84h;
        n=bump(n,grit.rg,paint?.15f:.46f);
    }else if(apron){
        // The green verge lies a few millimetres above the reclaimed fill.
        // Classify before linearisation. Retain the model's banks, swales
        // and drainage strips without projecting slab joints onto them.
        bool grass=pos.y>=-18.851f && pos.y<=-18.834f &&
                   in.color.g>in.color.r && in.color.g>in.color.b+.088h;
        bool strip=pos.z< -322.f||pos.z>1320.f;
        float3 runwaySurvey=pos.z<0.f?cam.runwayA.xyz:cam.runwayB.xyz;
        float dx=abs(pos.x-runwaySurvey.x);
        float dy=abs(pos.z-runwaySurvey.y);
        bool runway=strip && dy<=30.f && dx<runwaySurvey.z;
        bool asphalt=strip && pos.y> -18.81f && pos.y< -18.748f &&
                     in.color.g<.66h && abs(in.color.b-in.color.g)<.108h;
        if(grass){
            float2 q=pos.xz;
            float2 r=float2(.82f*q.x+.57f*q.y,.82f*q.y-.57f*q.x);
            half broad=detail.sample(terrain,q*float2(.00151f,.00279f)).r-.5h;
            half patch=detail.sample(terrain,r*.00915f).r-.5h;
            half straw=detail.sample(terrain,q*float2(.0036f,.059f)).g-.5h;
            half blades=detail.sample(terrain,r*.05f).r-.5h;
            half dry=clamp(.58h+.85h*broad+.55h*patch+.20h*straw,0.h,1.h);
            half3 leaf=mix(half3(.37,.46,.30),half3(.57,.512,.439),dry);
            base*=leaf*(.999h+.25h*patch+.082h*straw+.23h*blades+.30h*broad);
            rough=.925h;
        }else if(asphalt){
            // Continuous asphalt, with darkened wheel tracks only in the
            // touchdown zones. Preserve the painted runway markings above.
            float2 q=pos.xz;
            half4 gravel=material.sample(micro,q*.143f,4);
            half stains=detail.sample(terrain,q*float2(.0038f,.022f)).r-.5h;
            half wear=detail.sample(terrain,q*float2(.0038f,.186f)).g-.5h;
            half pitch=.51h+.32h*(gravel.b-.5h)+.115h*stains+.098h*wear;
            float threshold=runwaySurvey.z-dx;
            if(runway && threshold<1210.f && dy<10.f){
                float xy=dy-.23f*float(wear);
                half rubber=half(smoothstep(115.f,365.f,threshold)*(1.f-smoothstep(610.f,1210.f,threshold)));
                half band=half(smoothstep(.8f,2.9f,xy)*(1.f-smoothstep(5.2f,9.8f,xy)));
                pitch*=1.h-rubber*band*(.29h+.46h*wear);
            }
            base*=pitch*half3(.98,.972,.974);
            n=bump(n,gravel.rg,.18f);
            rough=.846h;
        }else if(strip && pos.y> -18.749f && pos.y< -18.727f){
            // Worn enamel markings over tarmac.
            half dust=detail.sample(micro,pos.xz*.076f).r-.5h;
            base*=.535h+.242h*dust;
            rough=.785h;
        }else{
            float2 cells=pos.xz/float2(6.f,5.75f);
            pattern=material.sample(micro,pos.xz*.1f,4);
            n=bump(n,pattern.rg,.47f);
            half aggregate=pattern.b-.5h;
            half stain=detail.sample(micro,pos.xz*.029f).r-.5h;
            half cast=half(hash(floor(cells*.347f))-.5f);
            half physical=.508h+.505h*aggregate+.34h*stain+half(.083f*(hash(floor(cells))-.5f));
            base*=max(.196h,physical)*half3(1.01h+.048h*cast,.985h,.948h-.025h*cast);
            // Filled slab seals and a narrow, weathered edge. Concrete
            // receives fine speckling and a slower variation in dust/runoff.
            half seam=joint(cells,.0038f);
            half shoulder=joint(cells,.019f);
            half dirt=detail.sample(micro,pos.xz*float2(.163f,.044f)).g-.5h;
            base*=1.h-.49h*seam-shoulder*(.068h+.13h*dirt)+.116h*dirt;
            rough=.77h;
        }
    }else if(k==6||k==7){
        bool sleeve=pos.z>57.f && pos.z<83.f && abs(abs(pos.x)-7.8f)<.348f;
        bool oak=k==6&&(pos.z< -79.f||sleeve)&&base.r>1.42h*base.b;
        if(oak&&sleeve)uv=float2((pos.z+pos.x)*3.55f,pos.y*1.47f);
        pattern=material.sample(micro,oak?uv*float2(.48,.245):uv,oak?1:3);
        n=bump(n,pattern.rg,oak?.23f:.25f);
        base*=1.h+(oak?(sleeve?1.53h:.71h):.36h)*(pattern.b-.5h);
        rough=(oak?.393h:.62h)+.24h*(pattern.a-.5h);
        if(k==7&&pos.y>5.6f&&abs(n.y)>.53f&&abs(pos.x)<202.f&&pos.z<.25f&&pos.z> -86.4f){
            half4 liner=canopy.sample(micro,canopyUV(pos));
            float2 panels=pos.xz/float2(3.6f,.6f);
            half seams=1.h-.58h*joint(panels,.0175f)-.39h*joint(pos.xz/3.6f,.012f);
            // The white underside is lit between the black purlin reveals.
            // The visibility field is sampled on the liner, not on the sail.
            half free=liner.g*liner.g;
            base*=half3(.73,.717,.748)*seams*(.695h+.64h*liner.a+.54h*liner.b)*(.075h+.925h*free*free);
            base*=.925h+half(.15f*hash(floor(panels)));
        }else if(!sleeve){
            half edge=joint(uv/(k==6?float2(1.8,1.2):float2(.9,3.6)),.0032f);
            base*=1.h-.24h*edge+.151h*(detail.sample(micro,uv*.126f).r-.5h);
        }
    }else if(k==13){
        // Metallic lettering panels, laminated schedules and paper.
        half coating=in.color.r;
        if(pos.z>51.f && pos.z<83.f && abs(abs(pos.x)-7.8f)<.348f){
            half grain=material.sample(micro,float2((pos.z+pos.x)*.7776f,pos.y*.2842f),1).b-.5h;
            base*=1.h+1.15h*grain;
        }
        rough=coating<.53h?.51h:coating<.75h?.38h:coating<.94h?.69h:.35h;
        if(close&&dist<18.f){
            pattern=material.sample(micro,uv*1.36f,3);
            half tooth=coating>.75h&&coating<.94h?.36h:.105h;
            n=bump(n,pattern.rg,float(tooth));
            base*=1.h+tooth*.51h*(pattern.b-.5h);
            rough+=.23h*(pattern.a-.5h);
        }
    }else if(k==10||k==11){
        rough=.39h;metallic=.52h;
        base*=half(.91f+.09f*cos(pos.x*396.f)*saturate(1.f-dist*.18f));
    }else if(k==5){
        rough=.51h;ao=sqrt(ao);
        base*=1.h+.33h*(detail.sample(micro,uv*2.1f).g-.5h);
    }else if(close&&dist<12.f){
        pattern=material.sample(micro,uv,3);
        n=bump(n,pattern.rg,.19f);
        base*=1.h+.24h*(pattern.b-.5h);
    }

    // The cooker only marks isolated planar rectangles with four hard edges.
    // Work in metres, not pixels. Reconstruct the tangent basis from the 2x2
    // screen-space Jacobian; the profile fades out when it becomes subpixel.
    if(close&&dist<24.f && (k==0||satin||k==6||k==7)){
        float4 e=float4(in.edges);
        float2 ext=e.xy+e.zw;
        float2 nearEdge=min(e.xy,e.zw);
        float r=min(satin?.0075f:k==6?.011f:.0058f,.19f*min(ext.x,ext.y));
        float footprint=max(.00005f,dist*cam.up.w*cam.floor.w);
        float2 t=saturate((r+.65f*footprint-nearEdge)/(r+1.4f*footprint));
        float2 dvx=dfdx(e.xy),dvy=dfdy(e.xy);
        float3 px=dfdx(pos),py=dfdy(pos);
        if(r>.00018f && max(t.x,t.y)>.001f){
            float det=dvx.x*dvy.y-dvx.y*dvy.x;
            if(abs(det)>1e-10f){
                float3 u=normalize(px*dvy.y-py*dvx.y)*sign(det);
                float3 w=normalize(py*dvx.x-px*dvy.x)*sign(det);
                float2 axis=select(float2(-1),float2(1),e.xy>e.zw)*t;
                float falloff=saturate(1.75f*r/footprint);
                n=normalize(n+(u*axis.x+w*axis.y)*falloff);
                rough=mix(rough,max(.19h,rough*.69h),half(falloff*max(t.x,t.y)));
            }
        }
    }
    const float3 sun=normalize(float3(.51f,1.f,.32f));
    float l=dot(n,sun);
    half nl=half(saturate(l));
    half sunlight=0;
    // Unpatterned concrete in the T2 arrivals hall and at the Aero
    // bus stop needs the same lighting, without the polished tile finish.
    bool slab=k==0 && face.y>.96f && pos.z>156.f && pos.y< -11.55f && pos.y> -18.68f;
    bool bridge=abs(pos.x)>430.f && pos.z< -30.f && pos.z> -80.f;
    bool sill=bridge && (k==0 || k==1) && face.y>.99f && pos.z>=-40.f &&
              pos.y< -13.5f && pos.y> -16.1f;
    bool paving=k==0 && face.y>.95f && abs(pos.x)<=160.f &&
                ((pos.z>=27.f && pos.z<=70.38f && pos.y>=-18.615f && pos.y<=-18.285f) ||
                 (pos.z>=30.f && pos.z<=65.f && pos.y>=-.045f && pos.y<=.185f));
    bool landing=k==0 && face.y>.99f &&
                 ((pos.z< -100.f && pos.z> -110.f && pos.y> -9.42f && pos.y< -7.f && abs(pos.x)<120.f) ||
                  (pos.z>38.f && pos.z<42.f && abs(pos.y+15.0065f)<.014f && abs(pos.x)<21.f));
    if(sill||paving||landing)slab=true;
    // The inclined spans have their own exact panel frame. Do not snap
    // either end of a slope to a nearby horizontal landing.
    float2 floorTex=deck?(bridge && in.uv.x>=0.f?float2(-1):floorUV(pos)):
                    paving?floorUV(pos):slab?extraFloorUV(pos):float2(-1);
    bool kerb=(deck||paving) && abs(pos.x)<=158.4f && pos.z>=32.f && pos.z<=70.38f &&
              pos.y>=-18.615f && pos.y<=-18.285f;
    if(street||kerb){
        float strip=floor((pos.z-32.f)/16.f);
        floorTex=float2(strip*1568.f+clamp((pos.x+196.f)*4.f,.5f,1567.5f),
                         1344.f+clamp((pos.z-32.f-strip*16.f)*4.f,.5f,63.5f));
    }
    if(l>0||k==5){
        half exposed=floorTex.x>=0 ? solar.sample(linearClamp,floorTex/float2(8192,solar.get_height())).r
                                   : shadow(light,wide,pos,face,cam.site);
        sunlight=exposed*lightThroughRoof(pos);
    }
    half rampAO=1;
    if(apron && abs(pos.x)<954.f && pos.z> -227.f && pos.z<23.f){
        // Same 125 mm grid on the apron, around the wingtips and across the
        // back stands. Derivatives must not cross packed strips at a join.
        float y=-pos.z;
        bool back=y<102.f, north=pos.x<0.f;
        float edge=north?400.f:560.f;
        float x=abs(pos.x);
        float start=smoothstep(edge+1.f,edge+6.f,x);
        float w=min(smoothstep(-23.f,-19.f,y),1.f-smoothstep(222.f,227.f,y));
        w*=1.f-smoothstep(948.f,954.f,x);
        w*=mix(smoothstep(102.f,111.5f,y),1.f,start);
        if(w>0.f){
            float2 cell=back?float2(x-(north?400.f:0.f),y+280.f)
                             :float2(x+4.f,y+(north?-100.f:28.f));
            float2 step=float2(1.f/960.f,1.f/384.f);
            float2 scale=step*float2(north?-1.f:1.f,-1.f);
            half2 patch=apronField.sample(roomLens,cell*step,
                  gradient2d(dfdx(pos.xz)*scale,dfdy(pos.xz)*scale)).rg;
            rampAO=mix(1.h,.225h+.775h*patch.x,half(w));
            sunlight=mix(sunlight,patch.y,half(w));
        }
    }
    if(apron && (pos.z< -300.f||pos.z>1200.f)){
        uint first=pos.z<0.f?0u:3u;
        for(uint i=first;i<first+3u;i++){
            float4 src=airLight[i];
            if(src.w<=0.f)continue;
            half contact=apronShadow(aircraftDepth,src,i,pos,n);
            sunlight*=mix(1.h,contact,half(opacity[i]));
            float2 delta=(pos.xz-src.xz)/float2(.45f*src.w,.25f*src.w);
            rampAO*=1.h-.39h*half(opacity[i])*half(exp2(-dot(delta,delta)-max(0.f,src.y-pos.y)*.195f));
        }
    }
    bool inCab=pos.y>=cam.deck.y-.01f && pos.y<cam.deck.y+3.095f && all(abs(pos.xz-cam.deck.xz)<6.f);
    if(inCab){
        float2 uv=abs(pos.xz-cam.deck.xz+(cam.deck.y+3.09f-pos.y)*float2(.51,.32));
        float off=max(max(uv.x,uv.y)-6.15f,(uv.x+uv.y-10.44f)*.707f);
        sunlight*=.80h*half(smoothstep(-.048f,.048f,off));
    }
    if(k==5)nl+=half(.36f*saturate(-l));
    half3 direct=half3(2.46,2.13,1.83)*(nl*sunlight);
    if(apron)direct*=.912h;

    // Decode mean + first angular moment. The fourth channel captures how much
    // power is concentrated along the vertical (quadratic) axis.
    float3 q=pos+face*.42f;
    float3 uvw=gridUV(q);
    half4 gi=probes.sample(linearClamp,uvw);
    half4 m=moments.sample(linearClamp,uvw)*2.h-1.h;
    half s=dot(half3(n),m.xyz);
    half factor=s<-.34h?.32h/(1.h-5.h*(s+.34h)):1.h+2.h*s;
    factor+=.55h*m.w*half(1.5f*n.y*n.y-.5f);
    half inside=roomCoverage(q);
    half3 openSky=mix(half3(.38,.389,.403),half3(.579,.731,.948),half(.5f+.5f*n.y));
    half3 incident=mix(openSky,gi.rgb*gi.rgb*(3.h*max(.085h,factor)),inside);
    if(apron){
        incident=mix(half3(.245,.256,.275),half3(.53,.642,.803),sqrt(rampAO));
        ao=rampAO;
    }
    half floorContact=1;
    if(deck||street||slab){
        float2 tc=floorTex;
        if(tc.x>=0){
            half4 patch=ground.sample(linearClamp,tc/float2(8192,ground.get_height()));
            floorContact=patch.a;
            incident=mix(incident,3.h*patch.rgb*patch.rgb,street?.93h:.795h);
            if(street)floorContact*=floorContact;
        }
        ao*=floorContact;
    }
    // Large, flat panels carry per-instance irradiance including direct
    // lighting from the local fixtures and short-range contact visibility.
    // Reject back faces: the chart belongs on the original front face only.
    if(k!=13 && ((k!=4 && !landing) || floorTex.x<0) && in.uv.x>=0 && dot(float3(in.normal),v)>.0f){
        half4 chart=charts.sample(linearClamp,in.uv/float2(8192,charts.get_height()));
        half3 resolved=chart.rgb*chart.rgb*3.h;
        half mixWeight=half(.91f-.38f*smoothstep(22.f,56.f,dist));
        incident=mix(incident,resolved,mixWeight);
        ao=mix(ao,chart.a,mixWeight);
    }
    // The steel truss is cross-lit by two long luminous fabric edges. Use
    // the first moment for the broad lobe and the measured bay geometry to
    // recover the narrow edge highlights lost to the metre-scale probe step.
    bool beams=pos.y>5.52f && pos.z< -3.6f && pos.z> -79.2f && abs(pos.x)<202.f;
    half3 stripLight=0;
    if(beams && satin){
        float dx=pos.x-14.4f*round(pos.x/14.4f);
        float width=diffuserWidth(-pos.z);
        float run=-pos.z;
        float height=9.17f+.196f*min(run,44.f)+1.19f*smoothstep(44.f,58.f,run)-
                     .0113f*powr(max(0.f,run-58.f),2.f)-2.04f+.58f*smoothstep(27.f,58.f,run);
        for(int side=-1;side<=1;side+=2){
            float3 d=float3((7.2f-width*.62f)*side-dx,height-pos.y,0);
            float dd=dot(d,d);
            float3 axis=d*rsqrt(max(.01f,dd));
            float3 view2=float3(v.x,v.y,0.f);
            float3 h=normalize(axis+normalize(view2+float3(0,1e-5f,0)));
            half incidence=half(saturate(dot(axis,n)));
            half lobe=half(powr(saturate(dot(n,h)),32.f)*smoothstep(.02f,.36f,dot(view2,view2)));
            half power=half(1.f/(1.f+.036f*dd));
            stripLight+=half3(1,.849,.756)*incidence*(.41h+.76h*lobe)*power;
        }
        // Attenuate the probe's broad sail response before adding the
        // resolved strip. This keeps the shaded web dark between highlights.
        incident=incident*half3(.56,.55,.54)+stripLight*1.19h;
    }
    if(inCab) {
        float2 q=abs(pos.xz-cam.deck.xz);
        float wall=min(4.72f-max(q.x,q.y),(8.10f-q.x-q.y)*.707f);
        float desk=max(q.x-1.586f,q.y-.785f);
        float taper=1.f-smoothstep(0.f,1.7f,wall);
        if(pos.y<60.19f) ao*=half(.36f+.64f*smoothstep(-.065f,1.f,min(desk,wall)));
        incident*=mix(half3(.55,.53,.49),half3(.83,.84,.84),half(taper));
        float2 qp=max(abs(q-float2(0,.49))-float2(1.451f,.041f),float2(0.f));
        if(pos.y<=61.45f)incident+=half3(.35,.29,.22)*half(saturate(n.y)/(1.f+dot(qp,qp)*2.f));
    }
    half3 ambient=(incident+half3(.019,.023,.031))*ao;
    half cosV=half(saturate(dot(n,v)));
    half3 f0=mix(half3(.036),base,metallic);
    half3 diffuse=base*(1.h-metallic)*(.964h-.17h*pow5(1.h-cosV));
    float3 reflected=reflect(-v,n);
    half3 color=diffuse*(ambient+direct);
    if(k==5)color+=base*half3(.117,.145,.079)*(1.h-ao);
    if(sunlight>.001h && l>0)color+=direct*directSpec(n,v,sun,f0,rough);
    // A stable elliptical footprint in the unjittered reflected view. The
    // colour pyramid integrates narrow lights before surface roughness and
    // the longitudinal scratch direction stretch them across the tiles.
    half3 env=incident;
    if(satin||deck||k>=10 || (close&&rough<.53h&&dist<28.f)){
        if(deck&&!carpet&&cam.flags.y>.5f&&abs(pos.y-cam.floor.x)<.104f){
            float2 tc=in.position.xy*cam.floor.zw-cam.jitter.xy;
            tc.y=1.f-tc.y;
            float r=max(.6f,float(rough*rough)*57.f);
            float2 spread=cam.floor.zw*float2(.64f,1.37f)*r;
            tc+=float2(pattern.rg-.5h)*spread*2.1f;
            float lod=clamp(log2(max(1.f,r*.704f)),0.f,3.f);
            float2 halfSpan=float2(0,spread.y*.641f);
            env=(mirror.sample(roomLens,tc-halfSpan,level(lod)).rgb+
                 mirror.sample(roomLens,tc+halfSpan,level(lod)).rgb+
                 2.h*mirror.sample(roomLens,tc,level(lod)).rgb)*.25h;
        }else if(cam.flags.z>0 && dist<104.f && pos.y<25.f && pos.z> -117.f && pos.z<160.f){
            float lod=clamp(6.2f*float(rough)+.012f*dist,.6f,5.75f);
            bool underPass=pos.z>27.f&&pos.z<96.f;
            // A reflection probe centred in an open bay cannot be used
            // like a mirror for flat ceilings or for the overpass above.
            if(underPass && pos.y> -8.46f){
                env=incident*.63h+half3(.041,.05,.064);
            }else{
                if(underPass)lod=max(lod,4.23f);
                env=localReflection(pos,reflected,lod,rooms,cubes);
                if(underPass)env=mix(env,incident,.48h);
            }
            if(pos.y>5.f && pos.z<0.f && pos.z> -84.f){
                // Painted members high above the counter tops are too far
                // from the shared eye-level capture to reflect its signage.
                env=mix(env,incident*(1.h+.35h*half(-reflected.y)),.83h);
            }
        }else{
            half kSky=half(smoothstep(-.26f,.38f,reflected.y));
            env=mix(ambient,half3(.66,.76,.88)*kSky+.085h,saturate(gi.a*2.h+1.h-inside));
        }
    }
    half3 spec=envBRDF(f0,rough,cosV);
    if(deck)spec*=half(carpet?.07f:wood?.928f:footway?.548f:pos.z>=96.f?.63f:.766f)*(1.h-.48h*joints);
    color+=env*min(spec,half3(.91))*sqrt(ao);
    // Low radiance bounced from both lines of lanterns and the diffusers.
    // Keep the warm spill local to the two undersides; exterior daylight
    // and the glass beyond the deck remain neutral.
    if(pos.z>56.89f && pos.z<82.5f && abs(abs(pos.x)-7.8f)<3.273f && pos.y< -7.994f){
        float dx=abs(abs(pos.x)-7.8f);
        float dz=abs(fract((pos.z-79.69f)/4.16f+.5f)-.5f)*4.16f;
        float lateral=dx-1.8f;
        float dy=pos.y+8.694f;
        float falloff=1.f/(1.f+3.92f*lateral*lateral+2.42f*dy*dy);
        float warm=falloff*(.59f+.41f*saturate(-n.y));
        float fill=1.f/(1.f+dx*dx+.78f*dz*dz);
        color+=base*(half3(.097,.058,.036)*half(warm)+half3(.096,.094,.128)*half(fill));
        if(satin&&n.y<-.82f&&dy>.13f){
            // A row of pendants reflected in brushed aluminium resolves
            // into soft warm streaks local to the fittings. Project onto
            // the actual lamp plane instead of the 68 m probe box.
            float2 hit=pos.xz+reflected.xz*(dy/max(.13f,-reflected.y));
            float lane=abs(abs(hit.x)-7.8f)-1.8f;
            float u=lane-.43f*clamp(round(lane/.43f),-1.f,1.f);
            float v=(fract((hit.y-81.77f)/.832f+.5f)-.5f)*.832f;
            float spread=1.f+1.22f*abs(dy);
            float attenuation=exp2(-(u*u*29.f+v*v*14.f)/spread);
            attenuation*=smoothstep(56.95f,57.64f,hit.y)*(1.f-smoothstep(81.77f,82.39f,hit.y));
            color+=base*half(attenuation*saturate(-reflected.y+.21f))*half3(.32,.106,.04);
        }
    }
    if(cam.eye.y>40.f){
        if(pos.y< -27.16f && pos.y> -27.31f && abs(n.y)>.98f){
            // Ripples are anchored in bay space, with two different wind
            // directions. Drift wraps at the one-hour renderer time reset.
            float2 q=pos.xz;
            float2 r=float2(.91f*q.x-.414f*q.y,.414f*q.x+.91f*q.y);
            float2 t=cam.eye.w*(float2(16.f,-9.f)/3600.f);
            half swell=detail.sample(terrain,r*float2(.00125f,.00246f)+.25f*t.x).r-.5h;
            half breeze=detail.sample(terrain,q*float2(.0041f,.0162f)+t).r-.5h;
            half wave=detail.sample(terrain,r*float2(.0201f,.113f)+3.f*t).r-.5h;
            half ripple=detail.sample(terrain,(q+.273f*r.yx)*float2(.054f,.327f)+5.f*t).r-.5h;
            half grazing=1.h-half(smoothstep(.014f,.223f,v.y));
            half shadow=half(1.f-smoothstep(2900.f,13500.f,dist));
            half chop=(.44h*swell+.38h*breeze+.22h*wave+.26h*ripple)*shadow;
            half3 deep=mix(half3(.032,.151,.207),half3(.087,.261,.367),grazing);
            color=deep*(1.h+chop);
            half sunlit=half(saturate(dot(normalize(v.xz),normalize(float2(-.51f,-.32f)))));
            half sparkle=smoothstep(.24h,.52h,.22h*breeze+.70h*wave+.48h*ripple);
            color+=half3(.84,.86,.88)*shadow*sparkle*(.18h+.52h*sunlit*sunlit);
        }else if(dist>7200.f && pos.y> -19.f && k==0u){
            // Distant wooded slopes. Irregular patches are attenuated by
            // the same atmosphere as the skyline and coastal structures.
            float2 uv=pos.xz+pos.y*float2(.41f,-1.28f);
            half trees=detail.sample(micro,uv*.0019f).r-.5h;
            half fold=detail.sample(micro,uv*.00048f).r-.5h;
            color*=1.h+.71h*fold+.45h*trees;
        }
        half h=half(1.f-exp(-dist*.000106f-.026f*smoothstep(350.f,1450.f,dist)));
        color*=1.h-.295h*half(smoothstep(9.f,104.f,dist));
        if(inCab)color*=1.66h;
        return {half4(mix(max(color,half3(.0001)),half3(.50,.64,.80),h),1),objectCode(in.kind)};
    }
    float air=pos.z< -111.f?.069f:.186f;
    half haze=half(1.f-exp(-dist*.000163f-air*smoothstep(65.f,540.f,dist)));
    half3 scattering=mix(half3(.71,.82,.96),half3(.315,.455,.623),half(smoothstep(1550.f,7800.f,dist)));
    return {half4(mix(max(color,half3(.0001)),scattering,haze),1),objectCode(in.kind)};
}
fragment half4 glare(Screen in [[stage_in]],constant Frame &cam [[buffer(1)]],texture2d<half> tex [[texture(0)]]){
    half3 l=0;
    for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
        half3 c=tex.sample(linearClamp,in.uv+cam.floor.zw*float2(i,j)*1.81f).rgb;
        l+=max(c-1.h,0.h);
    }
    return half4(l/9.h,1.h);
}
// Filter highlights in the small HDR surface before the native-resolution resolve.
fragment half4 diffuseBloom(Screen in [[stage_in]],constant Frame& cam [[buffer(1)]],texture2d<half> tex [[texture(0)]]){
    half3 sum=tex.sample(linearClamp,in.uv).rgb*2.h;
    for(int i=0;i<6;i++){
        float a=i*(M_PI_F/3.f);
        float2 v=float2(cos(a),sin(a))*cam.floor.zw;
        sum+=tex.sample(linearClamp,in.uv+v*9.f).rgb;
        sum+=tex.sample(linearClamp,in.uv+v*25.f).rgb*.6h;
    }
    return half4(sum*(.069h/11.6h),1);
}
half3 film(half3 linear){
    half3 v=max(0.h,linear*1.312h);
    // Bounded shoulder with a continuous toe. No per-channel hard clipping
    // before the highlight roll-off. Finish with the display transfer.
    half3 u=v*(1.56h*v+.266h)/(v*(1.56h*v+.972h)+.305h);
    return sqrt(saturate(u));
}

// One tile of log-luminance samples for the entire frame. Exposure
// compensation follows the camera, never a surface in world space. A
// restrained range keeps signs legible when turning to a bright window.
kernel void meter(texture2d<half> frame [[texture(0)]], device float *adapted [[buffer(0)]],
                  constant Frame& cam [[buffer(1)]],uint i [[thread_index_in_threadgroup]]){
    threadgroup float2 data[512];
    float2 uv=(float2(i%32,i/32)+.5f)/float2(32.f,16.f);
    float3 c=float3(frame.sample(linearClamp,uv,level(0)).rgb);
    float y=dot(c,float3(.2126f,.7152f,.0722f));
    float weight=.22f+.78f*exp2(-8.f*dot(uv-.5f,uv-.5f));
    data[i]=float2(log2(clamp(y,.021f,1.56f)),1.f)*weight;
    threadgroup_barrier(mem_flags::mem_threadgroup);
    for(uint span=256;span>0;span>>=1){
        if(i<span)data[i]+=data[i+span];
        threadgroup_barrier(mem_flags::mem_threadgroup);
    }
    if(!i){
        float avg=data[0].x/data[0].y;
        float3 p=cam.eye.xyz;
        float arcade=smoothstep(73.f,85.f,-p.z)*(1.f-smoothstep(97.f,105.f,-p.z))*
                     (1.f-smoothstep(128.f,153.f,abs(p.x)))*(1.f-smoothstep(-9.f,-5.f,p.y));
        float high=smoothstep(-4.f,.6f,p.y)*(1.f-smoothstep(-4.f,12.f,p.z));
        float concourse=smoothstep(79.f,98.f,-p.z)*(1.f-smoothstep(-10.f,-5.f,p.y));
        float level=.095f+.29f*high+.105f*concourse+.73f*arcade-.16f*smoothstep(100.f,109.f,-p.z);
        if(p.y>40.f)level-=.82f;
        float goal=level+clamp(.35f*(-2.24f-avg),-.26f,.37f);
        if(p.y<25.f)goal+=.4f*smoothstep(3.45f,4.65f,-avg);
        float dt=cam.jitter.z,prior=dt<0.f?goal:adapted[0];
        float k=1.f-exp2(-max(dt,0.f)*(prior<goal?1.73f:3.82f));
        float exposure=mix(prior,goal,k);
        adapted[0]=exposure;
        adapted[1]=exp2(exposure+cam.jitter.w);
    }
}

struct Affine {float4 x,y,z;};
fragment half4 replay(Screen in [[stage_in]],texture2d<half> still [[texture(0)]]) {
    return still.read(uint2(in.position.xy));
}
half4 displayColor(half3 c){return half4(c+1.06h*(c-.464h)*c*(1.h-c),1);}
struct Resolved {half4 display [[color(0)]];half4 history [[color(1)]];};
fragment Resolved resolve(Screen in [[stage_in]],constant Frame& cam [[buffer(1)]],
                       texture2d<half> tex [[texture(0)]],depth2d<float> depth [[texture(1)]],texture2d<half> glow [[texture(2)]],
                       texture2d<half> history [[texture(3)]],constant Frame& old [[buffer(2)]],
                       device const float *adapted [[buffer(3)]],constant Affine* poses [[buffer(4)]],
                       constant float4& active [[buffer(5)]],
                       texture2d<half> tags [[texture(4)]],texture2d<half> oldTags [[texture(5)]]) {
#if COMPARE_DEPTH
    // Compare only the winning fragment. A depth discontinuity at a
    // touching edge would otherwise affect neighbouring pixels through
    // SSAO, sharpening, autoexposure and bloom.
    return {half4(film(tex.read(uint2(in.position.xy)).rgb),1.h),half4(0.h)};
#else
    if(active.z>0.f && (any(in.uv<active.xy)||any(in.uv>active.zw))){
        // Preserve the pre-contrast colour and depth exactly, not a
        // filtered or re-exposed copy. Outside the guard HDR is undefined.
        half4 saved=history.read(uint2(in.position.xy));
        return {displayColor(saved.rgb),saved};
    }
    float2 uv=in.uv+cam.jitter.xy, pixel=cam.floor.zw;
    half3 c=tex.sample(linearClamp,uv).rgb;
    half3 a=tex.sample(linearClamp,uv+float2(pixel.x,0)).rgb;
    half3 b=tex.sample(linearClamp,uv-float2(pixel.x,0)).rgb;
    half3 d=tex.sample(linearClamp,uv+float2(0,pixel.y)).rgb;
    half3 e=tex.sample(linearClamp,uv-float2(0,pixel.y)).rgb;
    half3 avg=(a+b+d+e)*.25h;
    half3 diff=abs(avg-c);
    half strength=smoothstep(.028h,.165h,max(diff.r,max(diff.g,diff.b)));
    c=mix(c,avg,strength*.16h-.295h);
    half3 lo=min(c,min(min(a,b),min(d,e)));
    half3 hi=max(c,max(max(a,b),max(d,e)));
    // Anchor opposing depth taps to one texel, even when the display grid
    // and jittered render grid differ. Fractional radii otherwise introduce
    // a one-pixel asymmetry that reads as bands across continuous floors.
    float2 tap=(floor(uv*float2(depth.get_width(),depth.get_height()))+.5f)*pixel;
    float z=depth.sample(pointDepth,tap);
    uint code=cam.flags.w>0.f?uint(round(255.f*float(tags.sample(pointDepth,uv).r))):0u;
    bool silhouette=false;
    if(z>.00065f && cam.flags.z>0.f){
        // Opposing pairs suppress the response on slanted, continuous planes.
        float occ=0, r=clamp(z*1630.f,2.f,31.f);
        float2 dirs[]={float2(1,0),float2(0,1),float2(.707,.707),float2(-.707,.707)};
        for(int i=0;i<4;i++){
            float2 delta=pixel*round(dirs[i]*(i<2?r:.44f*r));
            float u=depth.sample(pointDepth,tap+delta);
            float v=depth.sample(pointDepth,tap-delta);
            // A foreground sleeve can hide one of the two taps. If it is
            // beyond the AO depth falloff, the other tap alone would darken
            // flat ground. Tags 1..4 are partial to full visitor coverage.
            if(code==0u && cam.flags.w>0.f && max(u,v)>z*(1.f+6.f*z)){
                half tag=tags.sample(pointDepth,tap+(u>v?delta:-delta)).r;
                if(tag>0.h && tag<4.5h/255.h){
                    silhouette=true;
                    continue;
                }
            }
            float2 dh=(float2(u,v)-z)/z;
            float2 term=clamp(dh*500.f/r,-1.f,1.f)*(1-smoothstep(.0f,6.f*z,abs(dh)));
            occ+=saturate(term.x+term.y);
        }
        c*=half(1.f-.107f*occ);
    }
    c+=glow.sample(linearClamp,uv).rgb;
    uv=in.uv;
    float2 v=uv-.5f;
    half exposure=half(adapted[1]*(1.f-.31f*dot(v,v)));
    c=film(c*exposure);
    half logz=half(saturate(log2(max(z,1.e-6f))*.055f+1.f));
    // Static geometry reprojects directly from the two camera bases. Bound the
    // history to this frame's color neighborhood and reject disocclusions.
    // A zero-tag centre can still sample the moving silhouette. Rebuild
    // the exposed background before it settles into 8-bit history.
    if(cam.flags.x>.0f && !silhouette){
        float2 ndc=uv*float2(2.f,-2.f)+float2(-1,1);
        float3 ray=cam.forward.xyz+cam.right.xyz*(ndc.x*cam.right.w)+cam.up.xyz*(ndc.y*cam.up.w);
        float3 d0=ray+(cam.eye.xyz-old.eye.xyz)*(z/cam.forward.w);
        // Track material, not the piece of scenery currently behind it.
        // Recover a camera-relative point from the reversed Z buffer.
        bool moving=code>=193u && code<192u+MOTION_SLOTS;
        bool edge=code!=0u && !moving;
        bool parked=false;
        if(moving){
            constant Affine& oldPose=poses[code-192u];
            float4 r4=float4(ray,z/cam.forward.w);
            float3 deformed=float3(dot(r4,oldPose.x),dot(r4,oldPose.y),dot(r4,oldPose.z));
            parked=code>216u&&all(deformed==d0);
            d0=deformed;
        }
        float w=dot(old.forward.xyz,d0);
        float2 prev=float2(dot(d0,old.right.xyz)/old.right.w,dot(d0,old.up.xyz)/old.up.w);
        prev=prev*float2(.5f,-.5f)/max(w,.001f)+.5f;
        half4 last=history.sample(linearClamp,prev);
        half confidence=half(cam.flags.x)*half(saturate(1.f-2.f*length(prev-uv)));
        uint prior=cam.flags.w>0.f?uint(round(255.f*float(oldTags.sample(pointDepth,prev+old.jitter.xy).r))):0u;
        if(moving&&!parked){
            // Strong history on a tightly tracked fuselage smears paint across
            // adjoining windows. At walking distances smooth mechanical jitter.
            half hold=(code<=216u && cam.up.w<.169f)?.34h:.70h;
            confidence=hold*half(saturate(1.f-3.f*length(prev-uv)));
        }
        // Static, fully covered pixels see different depth samples in each
        // jitter phase near tile seams. Accumulate those phases only with
        // identical optics. Parked trains and lifts can accumulate too,
        // but only with the same tag and zero object-relative motion.
        bool still=code==prior&&(code==0u||parked);
        bool fixedView=still&&cam.flags.w>0.f&&cam.eye.y<40.f&&
                       all(cam.eye.xyz==old.eye.xyz)&&all(cam.forward.xyz==old.forward.xyz);
        if(fixedView){
            confidence=.912h;
        }else{
            if(w<=0 || any(prev<0)||any(prev>1)||edge||code!=prior)confidence=0;
            confidence*=1.h-smoothstep(.006h,.062h,abs(last.a-half(saturate(log2(max(z/max(w,.001f),1.e-6f))*.055f+1.f))));
        }
        half tolerance=(moving&&!parked)?.005h:.031h;
        half3 blend=clamp(last.rgb,film(lo*exposure)-tolerance,film(hi*exposure)+tolerance);
        // Suppress the previously covered background around a moving
        // silhouette. The bilinear history tap can straddle two objects.
        if((moving&&!parked)||cam.eye.y>40.f||cam.flags.w>1.5f){
            half3 error=abs(c-last.rgb);
            half delta=max(error.r,max(error.g,error.b));
            confidence*=cam.flags.w>1.5f?1.h-smoothstep(.009h,.066h,delta):1.h-.78h*smoothstep(.052h,.30h,delta);
        }
        c=mix(c,blend,confidence);
    }
    half4 display=displayColor(c);
    return {display,cam.flags.y>1.5f?display:half4(c,logz)};
#endif
}
