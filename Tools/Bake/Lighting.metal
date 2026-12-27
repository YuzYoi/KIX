#include <metal_stdlib>
#include <metal_raytracing>
using namespace metal;
using namespace raytracing;

// All samples use the renderer's right-handed Y-up world coordinates in metres.
struct Probe { float4 point, normal; };
struct Facet { uchar4 colorKind; char4 normal; };

kernel void ao(device const Probe* points [[buffer(0)]],
               device float *results [[buffer(1)]],
               primitive_acceleration_structure scene [[buffer(2)]],
               uint id [[thread_position_in_grid]]) {
    Probe q=points[id];
    float3 n=q.normal.xyz;
    float3 u=normalize(cross(n,abs(n.y)<.85f?float3(0,1,0):float3(1,0,0)));
    float3 v=cross(n,u);
    intersector<triangle_data> trace;
    trace.assume_geometry_type(geometry_type::triangle);
    trace.force_opacity(forced_opacity::opaque);
    constexpr uint samples=96;
    float occlusion=0;
    for(uint i=0;i<samples;++i){
        float r=(float(i)+.5f)/float(samples);
        float angle=float(i)*2.39996323f;
        float3 d=sqrt(r)*(u*cos(angle)+v*sin(angle))+sqrt(1-r)*n;
        auto hit=trace.intersect(ray(q.point.xyz,d,.002f,2.4f),scene);
        if(hit.type==intersection_type::triangle){
            float falloff=1-hit.distance*(1/2.4f);
            occlusion+=falloff*falloff;
        }
    }
    results[id]=occlusion*(1.f/samples)*q.normal.w;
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
uint gridPage(uint3 i){
    if(i.x<152u && i.y>=112u)return i.z<22u?1u:2u;
    if(i.x>=624u && i.y>=144u && i.z<22u)return 3u;
    return 0u;
}
float3 worldPoint(uint3 i) {
    uint page=gridPage(i);
    float3 v=float3(i)+.5f;
    if(page==1u || page==2u){
        float offset=page==2u?150.f:0.f;
        return float3(416.f+(v.x+offset-1.f)*1.6f,v.z-(page==2u?42.f:20.f),
                      816.f+(v.y-112.f)*2.f);
    }
    if(page==3u)return float3(-56.f+(v.x-624.f)*1.25f,v.z-20.f,144.f+(v.y-144.f)*1.25f);
    float3 u=v-float3(384,128,20);
    float x=clamp(u.x,-224.f,224.f);
    return float3(x+(u.x-x)*4.f,u.z,u.y+max(u.y-84.f,0.f));
}
constexpr sampler linearClamp(coord::normalized,filter::linear,address::clamp_to_edge);
constant float3 solarFlux=float3(2.46f,2.13f,1.83f);
constant float3 luminance=float3(.2126f,.7152f,.0722f);
constant float pi=3.14159265f;
float3 sunVector(){return normalize(float3(.51f,1.f,.32f));}

// The double glazing over the Canyon is distinct from the vertical facade.
// IESJ 79(3) p.116 gives an approximate 40% transmission for the skylight.
float transmittance(float3 p,float3 d) {
    if(p.y>=8.04f || d.y<.001f)return 1.f;
    float2 r=p.xz+d.xz*((8.04f-p.y)/d.y);
    return abs(r.x)<202.f&&r.y>0.f&&r.y<26.8f ? .4f : 1.f;
}
float3 incidentSky(float3 d) {
    float3 air=mix(float3(.985f,1.041f,1.138f),float3(.492f,.742f,1.162f),saturate(d.y));
    return mix(float3(.329f,.342f,.354f),air,smoothstep(-.25f,.03f,d.y));
}
float3 reconstruct(float3 dc,float3 m,float3 n){
    // First angular moment of luminance. The cosine convolution is 1+2 n.m.
    // Wrap the most directional lobes instead of allowing negative irradiance.
    float s=dot(n,m);
    float value=s<-.34f?.32f/(1-5.f*(s+.34f)):1.f+2.f*s;
    return dc*value;
}
float2 ceilingUV(float3 p){
    return float2(fract(p.x/28.8f+.5f),clamp(-p.z/86.4f,.0005f,.9995f));
}

// Offline projected light on the two alternating bays of diffuser. Locate the
// actual PTFE and its liner in the mesh. Lamp throw and soft source diameter are
// fitted to the luminance bands in IESJ fig. 10, not a photometric measurement.
kernel void canopy(device const Facet* facets [[buffer(0)]],
                   constant uint& startY [[buffer(1)]],
                   primitive_acceleration_structure scene [[buffer(2)]],
                   texture2d<float,access::write> sheet [[texture(0)]],
                   uint2 id [[thread_position_in_grid]]) {
    id.y+=startY;
    float2 uv=(float2(id)+.5f)/float2(sheet.get_width(),sheet.get_height());
    float3 top=float3((uv.x-.5f)*28.8f,24.f,-uv.y*86.4f);
    intersector<triangle_data> trace;
    trace.assume_geometry_type(geometry_type::triangle);
    trace.force_opacity(forced_opacity::opaque);
    const float3 down=float3(0,-1,0);
    auto liner=trace.intersect(ray(top,down,.001f,17.f),scene);
    if(liner.type!=intersection_type::triangle){
        sheet.write(float4(.32f,1.f,0.f,0.f),id);return;
    }
    float3 p=top+down*(liner.distance+.01f);
    // Capture the narrow shadows where the diagonal braces meet each purlin.
    float visible=0, bounce=0, spill=0;
    const uint count=64;
    for(uint i=0;i<count;++i){
        float r=(float(i)+.5f)/count,a=i*2.39996323f;
        float3 d=float3(sqrt(r)*cos(a),-sqrt(1.f-r),sqrt(r)*sin(a));
        auto h=trace.intersect(ray(p,d,.002f,6.f),scene);
        float occ=0;
        if(h.type==intersection_type::triangle){
            if(facets[h.primitive_id].colorKind.a==9)bounce+=1.f;
            else occ=powr(max(0.f,1.f-h.distance*.43f),1.6f);
        }
        visible+=1.f-occ;
    }
    // Resolve the narrow, oblique bands of light between the ribs. An
    // equivalent pair of sources just below the diffuser's rolled edge
    // represents light redirected sideways. The actual truss, seam wires,
    // sheet edge and purlins are all potential blockers. Keep this signal
    // separate from the more diffuse cosine-weighted occlusion above.
    float run=-p.z;
    float easing=smoothstep(27.f,58.f,run);
    float drop=2.46f-.58f*easing+.20f*smoothstep(66.f,79.2f,run);
    float L=1.97f+.0516f*run,R=3.24f+.062f*(79.2f-run);
    float halfWidth=min(L,R)-.33f*powr(saturate(1.f-abs(L-R)/1.32f),2.f);
    float truss=14.4f*round(p.x/14.4f);
    if(run>3.6f && run<79.2f && abs(p.x-truss)<7.26f-halfWidth){
        constexpr int samples=24;
        for(int side=-1;side<=1;side+=2){
            float edge=truss+side*(7.2f-halfWidth-.08f);
            for(int i=0;i<samples;i++){
                float a=(i+.5f)/samples-.5f,b=fract(.61803399f*i)-.5f;
                float3 d=float3(edge-p.x+b*.14f,-drop-.164f+b*.16f,a*3.88f);
                float length2=dot(d,d);
                auto hit=trace.intersect(ray(p,normalize(d),.004f,sqrt(length2)-.16f),scene);
                if(hit.type==intersection_type::none)
                    spill+=saturate(2.05f*drop*rsqrt(length2))/(2.f*samples);
            }
        }
    }
    float radiance=.26f;
    float axis=top.x<0?-7.2f:7.2f;
    auto cover=trace.intersect(ray(p,down,.93f,3.1f),scene);
    if(cover.type==intersection_type::triangle && facets[cover.primitive_id].colorKind.a==9){
        float3 q=p+down*(cover.distance+.012f);
        float3 n=normalize(float3(facets[cover.primitive_id].normal.xyz));
        if(n.y>0)n=-n;
        float y=-q.z;
        float width=halfWidth;
        float u=abs(q.x-axis)/width;
        // Seven paired uplight banks. The back two have lower flux. Each bank
        // is integrated across a finite aperture so the vanes cast penumbrae.
        radiance=.218f+.096f*(1.f-u*u);
        constexpr float centers[]={10.25f,21.6f,32.4f,43.2f,55.8f,68.4f,76.f};
        for(int j=0;j<7;j++){
            float b=centers[j];
            float dy=y-b;
            if(abs(dy)>17.f)continue;
            float falloff=exp2(-dy*dy*(j==0?.023f:.028f));
            float power=j==0?.595f:j<4?.99f:j==4?.84f:j==5?.65f:.45f;
            for(int s=-1;s<=1;s+=2){
                float3 lamp=float3(axis+s*(j==0?6.72f:5.08f),j==0?6.24f:4.15f,-b);
                float3 d=lamp-q;
                float incidence=max(0.f,dot(n,normalize(d)));
                float aiming=1.45f-.45f*abs((q.x-axis)/width-s*.42f);
                float v=0;
                constexpr int rays=12;
                for(int k=0;k<rays;k++){
                    float2 xi=fract(float2(.75487767f,.5698403f)*(k+.5f))-.5f;
                    float3 dl=d+float3(xi.x*.44f,0,xi.y*.55f);
                    auto h=trace.intersect(ray(q,normalize(dl),.008f,max(.03f,length(dl)-.27f)),scene);
                    if(h.type!=intersection_type::triangle)v+=1.f;
                }
                radiance+=power*falloff*(.14f+.86f*v/rays)*(.17f+.40f*incidence)*aiming;
            }
        }
        // The central accent light is inferred from the silhouette visible
        // on the fabric in nkh_6. Integrate a soft aperture against the
        // actual hanging elements. No photographic shadow texture.
        if(axis>0 && y>9.f && y<22.f){
            float3 toLight=float3(axis,3.85f,-23.75f)-q;
            float visibleSpot=0;
            constexpr int rays=56;
            for(int k=0;k<rays;++k){
                float angle=float(k)*2.39996323f;
                float2 aperture=float2(cos(angle),sin(angle))*sqrt((k+.5f)/float(rays));
                float3 dl=toLight+float3(aperture.x*.27f,0,aperture.y*.28f);
                auto h=trace.intersect(ray(q,normalize(dl),.012f,length(dl)-.15f),scene);
                if(h.type==intersection_type::none)visibleSpot+=1.f/rays;
            }
            float falloff=smoothstep(9.f,13.5f,y)*(1.f-smoothstep(18.f,22.f,y));
            radiance*=1.f+falloff*(.685f*visibleSpot-.59f)*(1.f-.5f*u*u);
        }
        // The selvedge bends away from the throw. Soft loss along the
        // edges also keeps the cable silhouette readable against the sheet.
        radiance*=1.f-.19f*smoothstep(.83f,1.f,u);
        radiance*=1.04f-.074f*cos(2.f*pi*y/3.6f)*smoothstep(.7f,1.f,u);
    }
    sheet.write(float4(radiance*.4f,visible/count,bounce/count,spill),id);
}

// Static transport is camera-independent. Only a compact irradiance field and
// its first angular moment are needed on the real-time path.
float3 outgoing(float3 p,float3 d,float distance,Facet f,uint pass,
                primitive_acceleration_structure scene,
                texture3d<float> previous,texture3d<float> moment,texture2d<float> sheet){
    uint kind=f.colorKind.a&15u;
    float3 base=float3(f.colorKind.rgb)*(1.f/255.f);
    base*=base;
    float3 surface=p+distance*d;
    if(kind==9){
        float l=sheet.sample(linearClamp,ceilingUV(surface),level(0)).r*2.5f;
        float3 tint=mix(float3(1.165f,.771f,.528f),float3(1.13f,1.018f,.926f),
                        smoothstep(25.f,73.f,-surface.z));
        return tint*l*(d.y>0?1.145f:.29f);
    }
    if(kind==12)return base*.67f;
    if(kind==14)return base*1.7f;
    if(kind==13)base*=.61f;
    if(kind==8)return float3(.19f,.235f,.263f);
    if(kind==15)return f.colorKind.r<80 ? float3(.155f,.18f,.032f):float3(.154f,.181f,.165f);
    if(kind==2){
        float s=base.r>.57f&&base.g>.40f&&base.b>.32f ? 6.4f : 1.8f;
        // A large diffuse panel occupies much more solid angle than a bulb.
        if(surface.y> -9.f && surface.y< -4.8f && surface.z< -77.f)s=min(s,2.35f);
        return s*base;
    }
    float3 n=normalize(float3(f.normal.xyz));
    if(dot(n,d)>0.f)n=-n;
    float3 l=sunVector();
    float c=dot(l,n);
    float3 direct=0;
    if(c>0.f){
        intersector<triangle_data> s;
        s.assume_geometry_type(geometry_type::triangle);
        s.force_opacity(forced_opacity::opaque);
        s.accept_any_intersection(true);
        auto blocker=s.intersect(ray(surface+n*.008f,l,.003f,98.f),scene);
        if(blocker.type!=intersection_type::triangle)
            direct=solarFlux*(c*transmittance(surface,l));
    }
    float3 bounced=incidentSky(n)*(.31f+.14f*n.y);
    if(pass>0){
        float3 point=surface+n*.61f-d*.11f;
        float3 uvw=gridUV(point);
        float3 e=previous.sample(linearClamp,uvw,level(0)).rgb;
        float3 m=moment.sample(linearClamp,uvw,level(0)).rgb*2.f-1.f;
        float3 indirect=reconstruct(e*e*3.f,m,n);
        float outside=smoothstep(.475f,.5f,max(abs(uvw.x-.5f),abs(uvw.y-.5f)));
        if(t2Grid(point)||aeroGrid(point))outside=1.f-remoteWeight(point);
        bounced=mix(indirect,incidentSky(n)*(.74f+.26f*n.y),outside);
    }
    // Residual illumination from fittings too small to be explicit geometry.
    float reflectance=kind==1?.63f:kind==5?.75f:.91f;
    return base*(direct+bounced+float3(.052f,.046f,.039f))*reflectance;
}

// The light grid stores downlights and strips from the exported fixture geometry.
// RGB and intensity are relative to the diffuse sky. Shadow queries are only
// evaluated at bake time. The animated train and lift never enter this BVH.
struct Fixture {float4 origin, emission;};
struct SourceGrid {
    uint count, bins, entries, reserved;
};
struct Lighting {
    float3 flux;
    float3 first;
};
Lighting illuminate(float3 p,float3 n,primitive_acceleration_structure scene,
                    device const SourceGrid* lights,uint samples,bool volume){
    // Compact tables follow T1 in Lights.bin. T2 and Aeroplaza keep their
    // own origin to avoid allocating bins over the water and the apron.
    const int t1Count=216*5*38, both=t1Count+60*5*40;
    bool t2=p.z>=800.f;
    bool aero=!t2 && p.z>=176.f;
    int3 dims=t2?int3(60,5,40):aero?int3(24,5,14):int3(216,5,38);
    float3 origin=t2?float3(416,-20,800):aero?float3(-64,-20,176):float3(-864,-20,-128);
    int3 bin=int3(floor((p-origin)*.125f));
    Lighting out={float3(0),float3(0)};
    if(lights->count==0||any(bin<0)||any(bin>=dims))return out;
    int base=t2?t1Count:aero?both:0;
    if(uint(base)>=lights->bins)return out;
    device const Fixture* lamps=reinterpret_cast<device const Fixture*>(lights+1);
    device const uint2* gridStart=reinterpret_cast<device const uint2*>(lamps+lights->count);
    device const uint* indices=reinterpret_cast<device const uint*>(gridStart+lights->bins);
    uint2 cell=gridStart[base+bin.x+dims.x*(bin.z+dims.z*bin.y)];
    intersector<triangle_data> trace;
    trace.assume_geometry_type(geometry_type::triangle);
    trace.force_opacity(forced_opacity::opaque);
    trace.accept_any_intersection(true);
    for(uint i=0;i<cell.y;i++){
        Fixture f=lamps[indices[cell.x+i]];
        float3 d=f.origin.xyz-p;
        float r2=dot(d,d);
        if(d.y<.015f||r2>121.f)continue;
        float r=sqrt(r2);
        float3 toLight=d/r;
        float incidence=volume?.25f:saturate(dot(toLight,n));
        float r0=f.emission.w;
        float attenuation=f.origin.w*(toLight.y*toLight.y*sqrt(toLight.y))*incidence
                      *(1.f-smoothstep(8.f,11.f,r))/(r2+r0*r0);
        if(attenuation<.00029f)continue;
        // Soft aperture sampling near the luminaire. The last millimetres are
        // omitted to avoid rays hitting their own source.
        uint count=attenuation>.009f?samples:1u;
        float visibility=0;
        for(uint j=0;j<count;j++){
            float3 q=d;
            if(j>0){
                float a=j*2.39996323f+float(indices[cell.x+i])*.133f;
                q.xz+=float2(sin(a),cos(a))*(r0*sqrt((float(j)-.5f)/count));
            }
            auto h=trace.intersect(ray(p,normalize(q),.003f,max(.005f,length(q)-.018f)),scene);
            if(h.type!=intersection_type::triangle)visibility+=1.f/count;
        }
        float3 flux=f.emission.rgb*(min(attenuation,3.2f)*visibility);
        out.flux+=flux;out.first+=toLight*dot(flux,luminance);
    }
    return out;
}


kernel void bounce(device const Facet* facets [[buffer(0)]],
                   constant uint4& pass [[buffer(1)]],
                   primitive_acceleration_structure scene [[buffer(2)]],
                   device const SourceGrid* lights [[buffer(4)]],
                   texture3d<float> previous [[texture(0)]],
                   texture3d<float, access::write> volume [[texture(1)]],
                   texture3d<float> moment [[texture(2)]],
                   texture3d<float, access::write> direction [[texture(3)]],
                   texture2d<float> sheet [[texture(4)]],
                   uint3 id [[thread_position_in_grid]]) {
    id.z+=pass.x;
    float3 p=worldPoint(id);
    // The domestic hall and the rear boarding bridges now enclose
    // space behind the original wings. Keep all original T1 probes.
    uint page=gridPage(id);
    bool links=p.z> -59.f && p.z< -16.f && p.y<2.f;
    if(page==0u && !links && ((abs(p.x)>230.f&&(p.z> -59.f||p.y>11.f))||p.y>21.f)){
        volume.write(float4(.46f,.48f,.53f,.62f),id);
        direction.write(float4(.5f,.57f,.5f,.5f),id);return;
    }
    intersector<triangle_data> trace;
    trace.assume_geometry_type(geometry_type::triangle);
    trace.force_opacity(forced_opacity::opaque);
    float3 energy=0, first=0;
    float sky=0, square=0;
    // Duplicate probes either side of the split must use identical rays.
    uint3 seed=page==2u?uint3(id.x+150u,id.y,id.z-22u):id;
    uint k=seed.x*50177u+seed.y*196613u+seed.z*28657u;
    k^=k>>16;k*=0x7feb352du;
    float rotation=float(k&65535u)*(6.2831853f/65536.f);
    uint samples=pass.z;
    for(uint i=0;i<samples;++i){
        float h=(float(i)+.5f)*(2.f/samples)-1;
        float a=float(i)*2.39996323f+rotation;
        float2 xz=sqrt(max(0.f,1-h*h))*float2(cos(a),sin(a));
        float3 d=float3(xz.x,h,xz.y);
        auto hit=trace.intersect(ray(p,d,.005f,240.f),scene);
        float3 value;
        if(hit.type==intersection_type::triangle){
            value=outgoing(p,d,hit.distance,facets[hit.primitive_id],pass.y,scene,previous,moment,sheet);
        }else{
            float t=transmittance(p,d);
            value=incidentSky(d)*t;
            sky+=t;
        }
        float y=dot(luminance,value);
        energy+=value;
        first+=d*y;
        square+=y*(h*h-.33333333f);
    }
    Lighting localLight=illuminate(p,float3(0),scene,lights,1,true);
    energy+=localLight.flux*samples;
    first+=localLight.first*samples;
    float total=max(.0001f,dot(luminance,energy));
    volume.write(float4(sqrt(energy/(samples*3.f)),sky/samples),id);
    direction.write(.5f+.5f*float4(first,square)/total,id);
}
kernel void smoothVolume(texture3d<float, access::read> input [[texture(0)]],
                         texture3d<float, access::write> output [[texture(1)]],
                         texture3d<float, access::read> moment [[texture(2)]],
                         texture3d<float, access::write> direction [[texture(3)]],
                         uint3 id [[thread_position_in_grid]]) {
    uint page=gridPage(id);
    float4 center=input.read(id);
    float4 sum=center*3;
    float4 dir=moment.read(id)*3;
    float weights=3;
    int3 dirs[]={int3(1,0,0),int3(0,1,0),int3(0,0,1)};
    for(int i=0;i<3;i++){
        for(int j=-1;j<=1;j+=2){
            uint3 q=uint3(clamp(int3(id)+dirs[i]*j,int3(0),int3(grid)-1));
            // Continue horizontally through the two-probe overlap.
            // At every other atlas edge clamp to the local room.
            if(page==1u && i==0 && j==1 && id.x==151u)q=uint3(2u,id.y,id.z+22u);
            else if(page==2u && i==0 && j==-1 && id.x==0u)q=uint3(149u,id.y,id.z-22u);
            else if(gridPage(q)!=page)q=id;
            float4 s=input.read(q);
            float w=exp(-10.f*abs(s.w-center.w)-6.f*abs(s.g-center.g));
            sum+=s*w;dir+=moment.read(q)*w;weights+=w;
        }
    }
    output.write(sum/weights,id);direction.write(dir/weights,id);
}

// Apron.bin stores independent cosine-weighted sky and direct solar visibility.
// Three 960 x 128 m strips at eight samples per metre. The fronts overlap
// at x = 0 and both wrap behind the wings in the last strip. Mirror the
// north half back into world space. See the pavement lookup in Terminal.
kernel void apron(device uchar2* out [[buffer(0)]],
                  constant uint2& params [[buffer(1)]],
                  primitive_acceleration_structure scene [[buffer(2)]],
                  uint2 id [[thread_position_in_grid]]) {
    id.y+=params.x;
    constexpr float step=.125f;
    bool rear=id.y>=2048u;
    bool north=rear ? id.x<4480u : id.y<1024u;
    float x=(float(id.x)+.5f)*step+(rear?(north?400.f:0.f):-4.f);
    float y=(float(id.y&1023u)+.5f)*step+(rear?-24.f:100.f);
    // Stand stripes, taxiway paint and patch repairs sit up to 63 mm
    // above the concrete. Bias up, without moving the projected sun shadow.
    constexpr float bias=.067f;
    float3 p=float3(north?-x:x,-18.75f+bias,-y);
    intersector<triangle_data> trace;
    trace.assume_geometry_type(geometry_type::triangle);
    trace.force_opacity(forced_opacity::opaque);
    trace.accept_any_intersection(true);
    uint count=params.y;
    // Rotate a low-discrepancy cosine spiral per texel, independently of
    // the subpixel footprint. The sample order is deterministic across bakes.
    uint k=(id.x*65537u+(id.y&1023u)*5039u)*0x7feb352du;
    k^=k>>16;
    float angle=(k&65535u)*(2.f*pi/65536.f);
    uint sky=0;
    for(uint i=0;i<count;i++){
        float t=(i+.5f)/count;
        float a=angle+i*2.39996323f;
        float3 d=float3(sqrt(t)*cos(a),sqrt(1.f-t),sqrt(t)*sin(a));
        float2 uv=fract((i+.5f)*float2(.754877666f,.569840296f))-.5f;
        float3 q=p+step*float3(uv.x,0,uv.y);
        auto hit=trace.intersect(ray(q,d,.001f,145.f),scene);
        sky+=hit.type==intersection_type::none;
    }
    // Same 0.267-degree angular radius as Sun.bin. Rays leave the actual
    // pavement footprint and skip the paint stack along the sun direction.
    float3 sun=sunVector(),u=normalize(cross(sun,float3(0,0,1))),v=cross(sun,u);
    uint direct=0,ss=count>64u?64u:16u;
    for(uint i=0;i<ss;++i){
        float a=i*2.39996323f;
        float3 d=normalize(sun+(u*cos(a)+v*sin(a))*(.00466f*sqrt((i+.5f)/ss)));
        float2 uv=fract(float(i)*float2(.75487766f,.56984029f)+.5f)-.5f;
        float2 delta=step*uv+d.xz*(bias/d.y);
        auto hit=trace.intersect(ray(p+float3(delta.x,0,delta.y),d,.001f,130.f),scene);
        direct+=hit.type==intersection_type::none;
    }
    out[id.y*7680u+id.x]=uchar2(round(float2(sky,direct)*255.f/float2(count,ss)));
}

// A wheel contact and its sunlit edge are separate signals. Denoise only
// the sky term and never read across a north/south atlas boundary.
kernel void cleanApron(device const uchar2* src [[buffer(0)]],
                       device uchar2* dst [[buffer(1)]],
                       uint2 id [[thread_position_in_grid]]) {
    uint i=id.y*7680u+id.x;
    float center=src[i].r,sum=center,weight=1.f;
    for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){
        if(!(x|y))continue;
        int2 q=int2(id)+int2(x,y);
        if(uint(q.x)>=7680u || (uint(q.y)>>10)!=(id.y>>10))continue;
        if(id.y>=2048u && (id.x<4480u)!=(q.x<4480))continue;
        float neighbor=src[q.y*7680+q.x].r;
        float delta=neighbor-center;
        float w=exp2(-.37f*(x*x+y*y)-.00057f*delta*delta);
        sum+=w*neighbor;
        weight+=w;
    }
    dst[i]=uchar2(uchar(round(sum/weight)),src[i].g);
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
int extraFloor(int2 at){
    // Keep the extra landing lookups local to their small atlas block.
    bool bridge=at.x>=8008 && at.x<8176 && at.y>=2336 && at.y<2384;
    bool landing=(at.x>=7984 && at.y>=2512) ||
                 (at.x>=6496 && at.x<6592 && at.y>=2528);
    int end=landing?int(sizeof(floors)/sizeof(FloorTile)):bridge?firstLanding:firstBridge;
    for(int i=landing?firstLanding:bridge?firstBridge:0;i<end;i++){
        int4 r=floors[i].rect;
        if(all(at>=r.xy)&&all(at<r.xy+r.zw))return int(i);
    }
    return -1;
}

// Inverse of the viewer's piecewise UVs, also used by the edge-aware filter.
int passageAt(int2 p){
    if(p.x<6912 || p.x>=7168 || p.y>=2048)return -1;
    if(p.x<7040){
        if(p.y<1408 || p.y>=2032)return -1;
        return p.y<1648?35+(p.y-1408)/40:41+(p.y-1648)/64;
    }
    if(p.y<1260)return p.y/140;
    if(p.y<1460)return 9+(p.y-1260)/20;
    if(p.y<1760){
        if(p.x>=7136)return -1;
        return p.y<1660?19+(p.y-1460)/100:21+(p.x-7040)/48;
    }
    return p.y<2024?23+(p.x-7040)/32+4*((p.y-1760)/88):-1;
}
// The five groups of dropped kerbs are offset between the two floors.
// Follow curb_paving and curb_departure for every sub-texel ray, not
// just the texel centre. Heights include clearance over painted lines.
float curbHeight(float2 q,bool upper){
    float x=q.x,z=q.y;
    if(upper){
        if(z<33.2f)return .004f+.116f*saturate((z-30.70f)/2.50f);
        if(z<34.48f)return .12f;
        float a=abs(x);
        float dx=min(a,min(abs(a-72.f),abs(a-128.f)))-2.52f;
        if(z<36.96f)return dx>0.f?.12f:mix(.12f,.008f,(z-34.48f)/2.48f);
        if(z<57.063f)return mix(.008f,-.035f,saturate(dx/.54f));
        if(z<59.525f && dx<=0.f)return mix(.008f,.1605f,(z-57.063f)/2.462f);
        return z<=64.183f && a<=135.f?.1605f:-.035f;
    }
    if(abs(x)>158.4f || z>70.379f)return -18.49f;
    if(z<34.247f)return -18.6f+.197f*saturate((z-27.079f)/7.168f);
    if(z<36.96f)return -18.403f+.090f*saturate((z-35.547f)/1.413f);
    bool crossing=min(min(abs(x+108.f),abs(x+58.f)),min(abs(x),min(abs(x-52.f),abs(x-93.f))))<=1.70f;
    if(z<43.53f)return crossing?mix(-18.55f,-18.313f,saturate((43.53f-z)/2.70f)):-18.313f;
    if(abs(x)>139.2f)return -18.49f;
    if(z>=51.05f && z<=55.36f)
        return crossing?mix(-18.55f,-18.40f,saturate(min(z-51.05f,55.36f-z)/1.45f)):-18.40f;
    if(z>=66.532f)return crossing?mix(-18.55f,-18.32f,saturate((z-66.532f)/2.30f)):-18.32f;
    return -18.55f;
}

// Fine ground transport. The four narrow side strips use the gap between the
// station and hall atlas tiles, one strip per 96 m of the public arrival level.
kernel void ground(device uchar4 *out [[buffer(0)]],
                   constant uint2 &params [[buffer(1)]],
                   primitive_acceleration_structure scene [[buffer(2)]],
                   device const Facet* facets [[buffer(3)]],
                   device const SourceGrid* lights [[buffer(4)]],
                   device uchar* sunVisibility [[buffer(5)]],
                   texture3d<float> previous [[texture(0)]],
                   texture3d<float> moment [[texture(1)]],
                   texture2d<float> sheet [[texture(2)]],
                   uint2 id [[thread_position_in_grid]]) {
    id.y+=params.x;
    float2 uv=float2(id)+.5f;
    uint index=id.y*8192+id.x;
    float3 p;
    float scale;
    bool inclined=false,kerb=false,upper=false;
    if(id.y>=2048u){
        int tile=extraFloor(int2(id));
        if(tile<0){
            sunVisibility[index]=0;
            out[index]=uchar4(0,0,0,255);return;
        }
        scale=.25f;
        float2 delta=(uv-float2(floors[tile].rect.xy))*scale;
        p=floors[tile].origin+float3(delta.x,0,delta.y);
        inclined=tile==5;
        if(inclined)p.y=t2Ramp(p.xz);
    }else if(id.x>=6912 && id.x<7168 && (id.x>=7040 || id.y>=1408)){
        int i=passageAt(int2(id));
        if(i<0){sunVisibility[index]=0;out[index]=uchar4(0,0,0,255);return;}
        FloorTile tile=passage(i);
        scale=.25f;
        float2 delta=(uv-float2(tile.rect.xy))*scale;
        p=tile.origin+float3(delta.x,0,delta.y);
        upper=i<9;
        kerb=i<19;
    }else if(id.x>=7168) {
        scale=1.f/12;
        p=float3((uv.x-7168)*scale-128.f/3.f,-11.7f,163-uv.y*scale);
    }else if(id.y>=1408 && id.x<6912){
        scale=1.f/8;
        bool north=id.y<1728;
        p=float3((uv.x*scale-4)*(north?-1:1),-11.7f,
                 -76-(uv.y-(north?1408:1728))*scale);
    }else if(id.x<6272 && id.y<1344){
        scale=1.f/14;
        p=float3(uv.x*scale-224,0.f,32-uv.y*scale);
    }else if(id.x<6272 && id.y>=1344 && id.y<1408){
        // The spare 64 rows hold four 392 x 16 m strips of the station
        // roadway. Start above paint and drain inserts, below wheel hubs.
        scale=.25f;
        uint strip=id.x/1568;
        p=float3((uv.x-strip*1568)*scale-196,-18.49f,32.f+strip*16+(uv.y-1344)*scale);
        kerb=abs(p.x)<=158.4f && p.z<=70.379f;
    }else if(id.x>=6272&&id.x<7040&&id.y<1280){
        scale=1.f/8;
        bool low=id.y<1024;
        uint row=low?id.y/256:(id.y-1024)/64;
        p=float3((uv.x-6272)*scale-192.f+96.f*row,low?-18.6f:-5.f,
                 (low?27.5f:2.f)-(uv.y-(low?256.f*row:1024.f+64.f*row))*scale);
    }else if(id.x>=6272&&id.x<7040&&id.y>=1280&&id.y<1408){
        scale=1.f/14;
        p=float3((uv.x-6272)*scale-20,-4.8f,-58-(uv.y-1280)*scale);
    }else{
        sunVisibility[index]=0;
        out[index]=uchar4(0,0,0,255);return;
    }
    if(kerb)p.y=curbHeight(p.xz,upper);
    p.y+=.033f;
    intersector<triangle_data> trace;
    trace.assume_geometry_type(geometry_type::triangle);
    trace.force_opacity(forced_opacity::opaque);
    uint count=params.y;
    float occ=0;
    float3 light=0;
    uint k=(id.x*65537u+id.y*5039u)*0x7feb352du;
    k^=k>>16;
    float rotation=(k&65535u)*(6.2831853f/65536.f);
    for(uint i=0;i<count;i++){
        float v=(i+.5f)/count;
        float h=sqrt(1.f-v);
        float a=i*2.39996323f+rotation;
        float2 xz=sqrt(v)*float2(cos(a),sin(a));
        float3 d=float3(xz.x,h,xz.y);
        float2 jitter=fract(float(i)*float2(.539527f,.724491f))-.5f;
        float3 q=p+scale*float3(jitter.x,0,jitter.y);
        if(inclined)q.y=t2Ramp(q.xz)+.033f;
        if(kerb)q.y=curbHeight(q.xz,upper)+.033f;
        auto hit=trace.intersect(ray(q,d,.002f,170.f),scene);
        if(hit.type==intersection_type::triangle){
            float f=saturate(1.f-hit.distance/2.45f);
            occ+=f*sqrt(f);
            light+=outgoing(q,d,hit.distance,facets[hit.primitive_id],3,scene,previous,moment,sheet);
        }else{
            light+=incidentSky(d)*transmittance(q,d);
        }
    }
    // A finite solar disc, plus a modest broadening under the
    // diffusing laminated skylight. Angular sampling produces contact
    // hardening automatically as separation from the occluder changes.
    // Keep this separate from the diffuse map for view-dependent glints.
    float3 sun=sunVector(),tangent=normalize(cross(sun,float3(0,0,1)));
    float3 bitangent=cross(sun,tangent);
    float spread=transmittance(p,sun)<.5f?.0098f:.00466f;
    uint exposed=0,ss=count>64u?64u:12u;
    trace.accept_any_intersection(true);
    for(uint i=0;i<ss;i++){
        float angle=2.39996323f*i;
        float3 lightDir=sun+(tangent*cos(angle)+bitangent*sin(angle))*(spread*sqrt((i+.5f)/ss));
        float2 offset=(fract(float(i)*float2(.75487766f,.56984029f)+.5f)-.5f)*scale;
        float3 q=p+float3(offset.x,-.024f,offset.y);
        if(inclined)q.y=t2Ramp(q.xz)+.009f;
        if(kerb)q.y=curbHeight(q.xz,upper)+.018f;
        auto h=trace.intersect(ray(q,normalize(lightDir),.002f,130.f),scene);
        if(h.type!=intersection_type::triangle)exposed++;
    }
    sunVisibility[index]=uchar(round(255.f*exposed/ss));
    Lighting lamps=illuminate(p,float3(0,1,0),scene,lights,6,false);
    light+=lamps.flux*count;
    float visibility=1-.96f*powr(occ/count,.91f);
    out[index]=uchar4(round(saturate(float4(sqrt(light/(count*3.f)),max(.18f,visibility)))*255));
}

// Each tile in the ground atlas is a physically separate patch of floor.
// A texel on an arrival deck must never borrow light from the main hall.
int floorPatch(int2 p){
    if(p.x>=7168)return 1;
    if(p.y>=1408 && p.x<6912)return p.y<1728?2:3;
    if(p.x<6272 && p.y<1344)return 4;
    if(p.x<6272 && p.y<1408)return 14+p.x/1568;
    if(p.x>=6272 && p.x<7040 && p.y<1408)
        return p.y<1024?5+p.y/256:p.y<1280?9+(p.y-1024)/64:13;
    return 0;
}
// Only quarter-metre tiles sharing a physical slab can filter across a
// packing seam. List the neighbours explicitly: some other rectangles
// overlap in plan, serve another storey or have a non-planar surface.
int2 adjoiningTap(int tile,int2 tap){
    int3 peers=int3(-1);
    switch(tile){
        case 0: case 22: peers.x=1;break; // T2 main or kerb
        case 1: peers=int3(0,2,22);break;
        case 2: peers.xy=int2(1,3);break;
        case 3: peers.x=2;break;
        case 6: peers.x=7;break; // Aeroplaza upper bridge
        case 7: peers.x=6;break;
        case 8: peers.xy=int2(32,33);break; // lower atrium
        case 32: peers.xy=int2(8,33);break;
        case 33: peers.xy=int2(8,32);break;
        case 9: peers.xy=int2(10,14);break; // T1 domestic and bus halls
        case 10: case 14: peers.x=9;break;
        case 12: peers.x=47;break;
        case 47: peers.x=12;break;
        case 23: case 25: peers.x=tile+1;break;
        case 24: case 26: peers.x=tile-1;break;
        default: return int2(-1);
    }
    FloorTile a=floors[tile];
    for(int k=0;k<3 && peers[k]>=0;k++){
        FloorTile b=floors[peers[k]];
        int2 q=tap-a.rect.xy+int2((a.origin.xz-b.origin.xz)*4.f);
        if(a.origin.y==b.origin.y && all(q>=int2(0)) && all(q<b.rect.zw))
            return b.rect.xy+q;
    }
    return int2(-1);
}
// Edge-preserving filter for the indirect component. Contact is kept unfiltered
// and the whole kernel is run before packaging, never in the viewer.
kernel void cleanFloor(device const uchar4 *src [[buffer(0)]],
                       device uchar4 *dst [[buffer(1)]],
                       constant uint &stride [[buffer(2)]],
                       uint2 id [[thread_position_in_grid]]) {
    int i=id.x+id.y*8192;
    int4 bounds=int4(0,0,8192,2048);
    int tile=floorPatch(int2(id));
    int ext=-1;
    int patch=passageAt(int2(id));
    if(patch>=0){
        int4 r=passage(patch).rect;
        bounds=int4(r.xy,r.xy+r.zw);
    }else if(id.y>=2048u){
        ext=extraFloor(int2(id));
        if(ext<0){dst[i]=src[i];return;}
        int4 r=floors[ext].rect;
        bounds=int4(r.xy,r.xy+r.zw);
    }
    float4 c=float4(src[i]);
    float3 sum=c.rgb;float weights=1;
    for(int y=-2;y<=2;++y)for(int x=-2;x<=2;++x){
        if((x|y)==0)continue;
        int2 t=int2(id)+int2(x,y)*int(stride);
        if(any(t<bounds.xy) || any(t>=bounds.zw)){
            t=adjoiningTap(ext,t);
            if(t.x<0)continue;
        }
        if(id.y<2048u && floorPatch(t)!=tile)continue;
        float4 neighbor=float4(src[t.x+t.y*8192]);
        float w=exp2(-.273f*float(x*x+y*y)-.058f*abs(c.a-neighbor.a)-.034f*abs(c.g-neighbor.g));
        if(neighbor.g<1.f||c.g<1.f)w=0;
        sum+=neighbor.rgb*w;weights+=w;
    }
    dst[i]=uchar4(uchar3(round(sum/weights)),src[i].a);
}

struct Panel {float4 corner,a,b;uint4 rect;};
// The smallest rectangle is 2 x 2 in at most 8192 x 4096 texels.
// At most 2^23 owners fit, leaving a byte in each temporary ID for
// the irradiance uncertainty. No extra buffer or on-disk channel.
constant uint panelOwnerMask=0x00ffffffu;
kernel void bakePanels(device const Facet* facets [[buffer(0)]],
                       constant uint2 &params [[buffer(1)]],
                       primitive_acceleration_structure scene [[buffer(2)]],
                       device const Panel* panels [[buffer(3)]],
                       device const SourceGrid *lights [[buffer(4)]],
                       device uint* ids [[buffer(5)]],
                       device uchar4* out [[buffer(6)]],
                       texture3d<float> previous [[texture(0)]],
                       texture3d<float> moment [[texture(1)]],
                       texture2d<float> sheet [[texture(2)]],
                       uint2 id [[thread_position_in_grid]]){
    id.y+=params.x;
    uint ix=id.x+8192*id.y;
    uint k=ids[ix]&panelOwnerMask;
    if(k==0){out[ix]=uchar4(0);return;}
    Panel panel=panels[k-1];
    float3 a=panel.a.xyz,b=panel.b.xyz;
    float3 n=normalize(cross(a,b));
    float2 interior=float2(panel.rect.zw-1u);
    float2 texel=float2(id-panel.rect.xy);
    float2 inset=min(float2(.17f),float2(.009f)/float2(length(a),length(b)));
    float2 uv=clamp(texel/interior,inset,1.f-inset);
    float3 p=panel.corner.xyz+uv.x*a+uv.y*b+n*.006f;
    float3 u=normalize(a),v=normalize(b);
    intersector<triangle_data> trace;
    trace.assume_geometry_type(geometry_type::triangle);
    trace.force_opacity(forced_opacity::opaque);
    float3 radiance=0;
    float squareG=0,occ=0;
    uint count=params.y;
    uint key=ix*0x7feb352du;
    key^=key>>16;
    float rotation=(key&65535u)*(6.2831853f/65536.f);
    for(uint i=0;i<count;i++){
        float r=(i+.5f)/count;
        float angle=i*2.39996323f+rotation;
        float3 d=sqrt(r)*(u*cos(angle)+v*sin(angle))+sqrt(1.f-r)*n;
        float2 jitter=fract(float(i)*float2(.539527f,.724491f))-.5f;
        float2 q=clamp((texel+jitter*.73f)/interior,inset,1.f-inset);
        float3 origin=p+a*(q.x-uv.x)+b*(q.y-uv.y);
        auto hit=trace.intersect(ray(origin,d,.0015f,145.f),scene);
        float3 sampleLight;
        if(hit.type==intersection_type::triangle){
            float f=saturate(1.f-hit.distance/1.07f);
            occ+=f*f;
            sampleLight=outgoing(origin,d,hit.distance,facets[hit.primitive_id],3,scene,previous,moment,sheet);
        }else sampleLight=incidentSky(d)*transmittance(origin,d);
        radiance+=sampleLight;
        squareG+=sampleLight.g*sampleLight.g;
    }
    Lighting lamps=illuminate(p,n,scene,lights,8,false);
    float3 flux=radiance/count+lamps.flux;
    // A few hemisphere rays can hit a narrow strip light. Estimate the
    // standard error of that integral, excluding the analytic fixture term.
    // Apply the slope of the texture encoding 255*sqrt(E/3) and quantize
    // in quarter-code steps. This thread alone reads/writes its ID until
    // the whole atlas has been baked and the denoising pass starts.
    float error2=max(0.f,squareG-radiance.g*(radiance.g/count))/
                 (float(count)*float(max(1u,count-1u)));
    float sigma=255.f*sqrt(error2/(12.f*max(.008f,flux.g)));
    ids[ix]=k|(uint(min(255.f,round(4.f*sigma)))<<24);
    out[ix]=uchar4(round(saturate(float4(sqrt(flux/3.f),1.f-occ/count))*255));
}
// Bilateral within each rectangle only. Never allow light from the neighbouring
// panel in an unrelated part of the building to enter this chart.
kernel void cleanPanels(device const uchar4* src [[buffer(0)]],
                        device uchar4* dst [[buffer(1)]],
                        device const uint* ids [[buffer(2)]],
                        constant uint& height [[buffer(3)]],
                        uint2 id [[thread_position_in_grid]]){
    uint ix=id.x+8192*id.y,tag=ids[ix],owner=tag&panelOwnerMask;
    if(owner==0){dst[ix]=uchar4(0);return;}
    float4 c=float4(src[ix]);
    float3 sum=c.rgb;
    float weight=1,contact=c.a,support=1;
    for(int y=-2;y<=2;++y)for(int x=-2;x<=2;++x){
        if((x|y)==0)continue;
        int2 t=int2(id)+int2(x,y);
        if(any(t<int2(0))||any(t>=int2(8192,height)))continue;
        int j=t.x+8192*t.y;
        uint other=ids[j];
        if((other&panelOwnerMask)!=owner)continue;
        float4 h=float4(src[j]);
        float r2=float(x*x+y*y),edge=.071f*abs(h.a-c.a),delta=abs(h.g-c.g);
        float base=exp2(-.37f*r2-edge-.035f*delta);
        contact+=base*h.a;support+=base;
        // Relax the colour threshold only within the sampled uncertainty.
        // Keep contact, panel borders and low-variance paint unblurred.
        float noise=.25f*float((tag>>24)+(other>>24));
        float falloff=.37f-.19f*saturate((noise-3.f)*.075f);
        float soft=exp2(-falloff*r2-edge-.035f*max(0.f,delta-1.35f*noise));
        float w=mix(base,soft,saturate((min(c.a,h.a)-176.f)/68.f));
        sum+=w*h.rgb;weight+=w;
    }
    dst[ix]=uchar4(round(float4(sum/weight,contact/support)));
}
