// CPU-only orthographic section renderer. Units on both map axes are metres.
// Input is the existing 24-byte cooked mesh, shared read-only among workers.
// No renderer initialisation, window, atlas unpack or GPU command queue.
#include <algorithm>
#include <simd/simd.h>
#include <cmath>
#include <cstdint>
#include <vector>

namespace {
using namespace std;
struct Vertex {
    float x, z, minusY;
    int8_t nx, nz, minusNy;
    uint8_t kind, r, g, b, alpha;
    uint16_t uv[2];
};
struct Batch {
    uint32_t first, count;
    float dx, dz, minusDy;
    int32_t style;
    float cap, floor;
    struct Ramp { float x,y,ux,uy,dz; } ramps[3];
};
static_assert(sizeof(Vertex)==24 && sizeof(Batch)==92);

struct Point { float x,y,z,cap; };
struct RGB {
    float r,g,b;
    RGB operator+(RGB c) const {return {r+c.r,g+c.g,b+c.b};}
    RGB operator*(float w) const {return {r*w,g*w,b*w};}
};
constexpr RGB azure{105,199,221}, ice{200,224,237}, ink{82,111,138};
float sat(float x) {return clamp(x,0.f,1.f);}
RGB mix(RGB a,RGB b,float t) {return a*(1-t)+b*t;}
uint8_t toByte(float x) {return uint8_t(clamp(x+.5f,0.f,255.f));}
float patina(float u,float v) {
    // Stable under cropping and antialiasing. Never seed by tile index.
    uint32_t i=uint32_t(int32_t(floorf(u)))*0x9E3779B1u;
    uint32_t j=uint32_t(int32_t(floorf(v)))*0x85EBCA77u;
    uint32_t n=(i^j)+0xC2B2AE3Du;
    n=(n^(n>>15))*0x27D4EB2Fu;
    return float((n^(n>>13))&65535)/65535.f-.5f;
}
float seam(float u,float v,float pu,float pv,float scale) {
    return sat(.72f-min(fabsf(u-roundf(u))*pu,fabsf(v-roundf(v))*pv)*scale);
}
enum Style { Site,Room,Plane,Auto,Bridge,Roof,Plant,Apron,Airfield,Canopy };
enum Type { Base,Metal,Light,Glass,Floor,Leaf,Wall,Roofskin,Sign,Silk,Up,Down,Veil,Print,Paper,Lightbox };
enum Effect : uint8_t { Smooth,Sea,Pavement,Tile,Wood,Planting,Glazing,Section,Step,Stripe,Amber,Lamp,Surface,Grass,Cladding };
struct Paint { uint8_t r,g,b; Effect fx; };
struct Sample { float z=-1000; Paint p{}; };
static_assert(sizeof(Sample)==8);

Paint surface(const Vertex &v,const Batch &batch,float z,bool section) {
    int kind=v.kind&15;
    float r=v.r,g=v.g,b=v.b;
    float l=(.22f*r+.68f*g+.10f*b)/255;
    float warm=sat((r-b-23)/102),cool=sat((b-r-18)/112);
    RGB original{r,g,b},out;
    Effect fx=Smooth;
    if(section) {
        out=kind==Glass ? RGB{44,139,178}:mix({85,119,142},{227,138,42},warm*.95f);
        fx=kind==Glass ? Glazing : warm>.33f ? Amber : Section;
        if(z<batch.floor-.4f && batch.style!=Bridge) {
            out=mix(out,ink,.59f);
            fx=Smooth;
        }
    } else if(z < -23) {
        out={221,236,243}; fx=Sea;
    } else if(batch.style==Plane) {
        // Untextured fuselage colours are real liveries. Decals use a magenta
        // shader sentinel, never display it as a camera-facing coloured patch.
        out=kind==Print ? RGB{179,204,220}:mix(original,{228,240,251},.25f)*1.055f;
    } else if(batch.style==Airfield && kind==Light) {
        // Existing blue taxiway, green threshold and warm approach lenses.
        out=mix(original,ice,.18f)*1.15f;
        fx=r>b ? Lamp : Glazing;
    } else if(kind==Leaf || batch.style==Plant || (batch.style!=Apron && g>=r && g-b>21 && g>80 && g<205)) {
        out=mix({36,109,105},{172,226,175},l);
        if(batch.style!=Room && kind!=Leaf && batch.style!=Plant) {
            out=mix({135,180,170},{199,225,194},l);
            fx=Grass;
        } else fx=Planting;
    } else if(kind==Glass) {
        out=mix({18,89,136},azure,l); fx=Glazing;
    } else if(batch.style==Bridge) {
        // Telescoping arms can fall more than 4 m below the 2F sill. Treat
        // the whole inclined surface alike, including both triangle halves.
        out=mix({78,105,128},{213,231,245},l);
        out=mix(out,{245,170,93},warm*.8f);
        if(kind==Roofskin)fx=Cladding;
    } else if(batch.style==Room) {
        float elev=z-batch.floor;
        if(kind==Floor || (elev<.08f && elev>-.4f && (kind==Base || kind==Print))){
            bool wood=kind==Floor&&(v.kind&16);
            bool carpet=kind==Floor&&(v.kind&32);
            out=mix({178,192,202},{255,252,242},l);
            out=mix(out,{212,170,128},warm*.26f+(wood?.59f:0));
            if(carpet)out=mix(out,{95,160,187},.55f);
            fx=wood?Wood:carpet?Surface:Tile;
        } else if(kind==Up || kind==Down) {
            out={148,178,191}; fx=Step;
        } else if(kind==Light || kind==Lightbox) {
            out={250,186,81};fx=Lamp;
        } else if(kind==Sign) {
            out={52,110,147};
        } else {
            out=mix({18,54,90},{227,238,243},l);
            out=mix(out,{24,130,186},cool*.78f);
            out=mix(out,{242,154,57},warm*.88f);
            if(kind==Metal)out=out*1.045f;
        }
        if(elev<-.42f) {
            out=mix(out,{115,148,173},.39f+.32f*sat(-elev*.23f));
            fx=Smooth;
        }
    } else if(batch.style==Auto) {
        out=mix(original,mix({42,76,110},ice,l),.38f)*1.05f;
    } else if(batch.style==Roof || (batch.style!=Apron && z>-16.5f)) {
        out=mix({129,161,185},{228,241,250},l);
        out=mix(out,{224,183,123},warm*.66f);
        if(kind==Roofskin)fx=Cladding;
    } else if(warm>.32f || (l>.73f && z>-18.95f)) {
        out=mix({240,250,255},{235,155,60},warm);
        fx=Stripe;
    } else {
        out=mix({109,140,163},{211,227,237},l);
        if(batch.style==Airfield)out=mix(out,{73,104,137},.29f);
        fx=Pavement;
    }
    if(!section && fx!=Sea) {
        // Cook stores the Blender normal as (X,Z,-Y). Cool fill and a soft
        // key from the top left give small objects a legible modelled edge.
        float n=clamp((v.nz*.72f-v.nx*.60f-v.minusNy*.35f)/127.f,-1.f,1.f);
        // The neighbouring floor's exposed soffit can be a downward-facing
        // single sheet. Give it the fill of a recessed volume rather than
        // blacking out the plan behind the retail and clinic labels.
        if(batch.style==Room && z<batch.floor-.42f)n=max(n,.35f);
        out=out*(.80f+.27f*n);
    }
    return {toByte(out.r),toByte(out.g),toByte(out.b),fx};
}

// An irradiance grid anchored to the same metre lattice on both sides of
// every seam. The emitter positions and strengths are the cooked scene's.
// Illustrative, unoccluded pools provide local contrast under a cut roof.
struct Emitter { float x,z,minusY,power,r,g,b,radius; };
struct LightGrid {
    int width,height;
    float density,x0,y0;
    vector<float> grid;
    LightGrid(float left,float top,float w,float h,float ppm,float floor,const Emitter *lights,int count) {
        if(!count)return;
        density=min(2.f,ppm);
        x0=floorf(left*density)-1;
        y0=floorf(-top*density)-1;
        width=ceilf(w*density)+4;height=ceilf(h*density)+4;
        grid.resize(width*height);
        for(int i=0;i<count;++i) {
            const auto &a=lights[i];
            float z=a.z-floor,x=a.x*density-x0,y=a.minusY*density-y0;
            float radius=min(z*1.65f,9.f)*density;
            int l=max(0,int(x-radius)),r=min(width-1,int(x+radius));
            int b=max(0,int(y-radius)),t=min(height-1,int(y+radius));
            float d2=z*z*density*density;
            float power=a.power/(z*z+a.radius*a.radius);
            for(int j=b;j<=t;++j)for(int k=l;k<=r;++k) {
                float dy=(j+y0)-a.minusY*density,dx=(k+x0)-a.x*density;
                float q=dy*dy+dx*dx;
                float gain=d2/(d2+q*1.5f);
                grid[j*width+k]+=power*gain*gain*sat((1-q/(radius*radius))*2.f);
            }
        }
    }
    float read(float x,float y) const {
        if(grid.empty())return 0;
        x=x*density-x0;y=-y*density-y0;
        int u=int(x),v=int(y);
        const float *a=grid.data()+v*width+u;
        float i=x-u,j=y-v;
        float near=a[0]+(a[1]-a[0])*i;
        float far=a[width]+(a[width+1]-a[width])*i;
        return sat((near+(far-near)*j)*5.0f);
    }
};

struct Opening { float l,b,r,t; };
struct View {
    int width,height;
    float left,top,scale;
    vector<Sample> pixels;
    vector<uint8_t> open;
    View(int w,int h,float x,float y,float ppm):width(w),height(h),left(x),top(y),scale(ppm),pixels(size_t(w)*h){}
    void addOpening(Opening o) {
        int l=max(0,int(ceilf((o.l-left)*scale-.5f))),r=min(width,int(ceilf((o.r-left)*scale-.5f)));
        int b=max(0,int(ceilf((top-o.t)*scale-.5f))),t=min(height,int(ceilf((top-o.b)*scale-.5f)));
        if(l>=r || b>=t)return;
        if(open.empty())open.resize(pixels.size());
        for(int y=b;y<t;++y)fill(open.begin()+y*width+l,open.begin()+y*width+r,1);
    }
    void line(Point a,Point b,Paint p,float radius) {
        float dx=b.x-a.x,dy=b.y-a.y;
        float length2=dx*dx+dy*dy;
        if(length2<1e-6f)return;
        int x0=max(0,int(floorf(min(a.x,b.x)-radius))),x1=min(width-1,int(max(a.x,b.x)+radius));
        int y0=max(0,int(floorf(min(a.y,b.y)-radius))),y1=min(height-1,int(max(a.y,b.y)+radius));
        for(int y=y0;y<=y1;++y) {
            int j0=x0,j1=x1;
            if(fabsf(dy)>1.f) {
                float mid=a.x+dx*(y-a.y)/dy;
                float w=radius*(1+fabsf(dx/dy));
                j0=max(j0,int(mid-w));j1=min(j1,int(mid+w));
            }
            for(int x=j0;x<=j1;++x) {
                float rx=x-a.x,ry=y-a.y;
                float t=sat((rx*dx+ry*dy)/length2);
                rx-=t*dx;ry-=t*dy;
                float z=a.z+(b.z-a.z)*t;
                auto &s=pixels[y*width+x];
                if(rx*rx+ry*ry<=radius*radius && z>=s.z)s={z,p};
            }
        }
    }
    void triangle(Point a,Point b,Point c,const Vertex &v,const Batch &g) {
        float minX=min({a.x,b.x,c.x}),maxX=max({a.x,b.x,c.x});
        float minY=min({a.y,b.y,c.y}),maxY=max({a.y,b.y,c.y});
        if(maxX<0 || minX>width || maxY<0 || minY>height)return;
        if(a.z>a.cap && b.z>b.cap && c.z>c.cap)return;
        if(g.style==Airfield && (v.kind&15)==Light && abs(v.nz)>100) {
            // Keep a sub-pixel luminous footprint even when a 40 cm lens
            // projects to 0.1 pixel on the island overview. Both triangles
            // on the rectangular top have the same physical centre.
            float x=(minX+maxX)*.5f,y=(minY+maxY)*.5f;
            line({x-.04f,y,a.z,a.cap},{x+.04f,y,a.z,a.cap},
                 surface(v,g,a.z,false),scale<1.f ? 1.05f : .85f);
        }
        if(a.z>a.cap || b.z>b.cap || c.z>c.cap) {
            // True plane/triangle intersections also recover infinitely thin
            // vertical sheets that an ordinary top-down z buffer misses.
            Point hit[3];int n=0;
            auto edge=[&](Point s,Point t) {
                if((s.z<=s.cap)==(t.z<=t.cap))return;
                float k=(s.cap-s.z)/((t.z-t.cap)+(s.cap-s.z));
                float z=s.cap+(t.cap-s.cap)*k;
                // Retain the same sub-pixel grid as the original vertices.
                // A long diagonal wall may cross several map tiles.
                float u=nearbyintf((t.x-s.x)*k*512.f)/512.f;
                float v=nearbyintf((t.y-s.y)*k*512.f)/512.f;
                hit[n++]={s.x+u,s.y+v,z,z};
            };
            edge(a,b);edge(b,c);edge(c,a);
            if(n==2)line(hit[0],hit[1],surface(v,g,g.cap,true),max(.77f,scale*.070f));
        }
        float x1=b.x-a.x,y1=b.y-a.y,x2=c.x-a.x,y2=c.y-a.y;
        float det=x1*y2-x2*y1;
        if(fabsf(det)<1.e-7f)return;
        int x0=max(0,int(ceilf(minX))),xEnd=min(width-1,int(floorf(maxX)));
        int y0=max(0,int(ceilf(minY))),yEnd=min(height-1,int(floorf(maxY)));
        if(xEnd<x0 || yEnd<y0)return;
        Paint p=surface(v,g,(a.z+b.z+c.z)/3,false);
        float du=y2/det,dv=-y1/det,eu=-x2/det,ev=x1/det;
        for(int y=y0;y<=yEnd;++y) {
            float u0=(y-a.y)*eu,t0=(y-a.y)*ev;
            for(int x=x0;x<=xEnd;++x) {
                float u=u0+(x-a.x)*du,t=t0+(x-a.x)*dv;
                if(u<-.000001f || t<-.000001f || u+t>1.000001f)continue;
                float z=a.z+u*(b.z-a.z)+t*(c.z-a.z);
                if(g.style==Roof && !open.empty() && open[y*width+x])continue;
                auto &s=pixels[y*width+x];
                if(g.style==Canopy && z>s.z) {
                    // Keep the kerb and tactile paving visible through the
                    // real translucent roof. Its steel frame remains opaque.
                    RGB base{float(s.p.r),float(s.p.g),float(s.p.b)};
                    auto c=mix(base,azure,.37f);
                    s.p={toByte(c.r),toByte(c.g),toByte(c.b),s.p.fx};
                    continue;
                }
                if(z>s.z && z<=a.cap+u*(b.cap-a.cap)+t*(c.cap-a.cap))s={z,p};
            }
        }
    }
    void draw(const Vertex *verts,const uint32_t *indices,const Batch &g) {
        auto project=[&](const Vertex &v) {
            float x=v.x+g.dx,y=-v.minusY-g.minusDy,cap=g.cap;
            // Keep the real Z for lighting, but follow the cabin's sloped
            // deck when cutting the walls and ceiling of a walkable bridge.
            if(g.style==Bridge && g.cap<999)for(const auto &r:g.ramps)
                cap+=r.dz*sat((x-r.x)*r.ux+(y-r.y)*r.uy);
            // Quantise in world space before shifting the origin. Tiny
            // panes on opposite sides of a seam must agree on coverage.
            float u=nearbyintf(x*scale*512.f)/512.f;
            float t=nearbyintf(y*scale*512.f)/512.f;
            return Point{u-left*scale-.5f,top*scale-t-.5f,v.z+g.dz,cap};
        };
        for(uint32_t j=g.first;j<g.first+g.count;j+=3) {
            auto &v=verts[indices[j]],&b=verts[indices[j+1]],&c=verts[indices[j+2]];
            triangle(project(v),project(b),project(c),v,g);
        }
    }

};

// Resolve the geometric samples before evaluating the wide lighting kernels.
// Channels: height, directional occlusion, warm and cyan reflected light.
using Field=simd_float4;
struct Relief {
    int width,height,pad,ss;
    float ppm;
    const View &view;
    vector<Field> local,wide;
    Relief(const View &v,int samples,float scale,int margin)
    :width(v.width/samples),height(v.height/samples),pad(margin),ss(samples),ppm(scale),view(v),
     local(width*height) {
        for(int y=0;y<height;++y)for(int x=0;x<width;++x) {
            const auto *p=v.pixels.data()+(y*v.width+x)*ss;
            float h=0,warm=0,cyan=0,peak=-1000;
            for(int j=0;j<ss;++j)for(int i=0;i<ss;++i) {
                const auto &s=p[j*v.width+i];
                float z=max(-27.23f,s.z);
                peak=max(peak,z);h+=z;
                warm+=s.p.fx==Lamp ? 2.f : s.p.fx==Amber ? 1.f : 0.f;
                cyan+=s.p.fx==Glazing ? 1.f : s.p.fx==Section ? .48f : 0.f;
            }
            float k=1.f/(ss*ss);
            local[y*width+x]={h*k,(peak+h*k)*.5f,warm*k,cyan*k};
        }
        // Rolling upper hull along diagonal light rays. Keeping a bounded
        // window makes even the tower cast the same shadow on adjacent tiles.
        // Sampling seven discrete distances here used to echo thin poles.
        const int stride=width+1;
        const int range=max(2,int(6.25f*ppm));
        struct Peak { int at; float height; };
        vector<Peak> horizon(min(width,height)+1);
        auto sweep=[&](int x,int y) {
            int head=0,tail=0;
            int steps=min(width-x,height-y);
            for(int j=0,i=y*width+x;j<steps;++j,i+=stride) {
                auto &p=local[i];
                while(head<tail && horizon[head].at<j-range)++head;
                float occ=0;
                if(head<tail) {
                    float d=(j-horizon[head].at)/ppm;
                    occ=sat((horizon[head].height-d*1.28f-p.x-.025f)/(.10f+d*.44f))
                       *sat((range-(j-horizon[head].at)+1.f)/max(1.f,range*.28f));
                }
                // Compare relative heights. Absolute ray offsets rounded
                // differently when a tile began further up the same ray.
                while(head<tail && horizon[tail-1].height<=
                      p.y+(j-horizon[tail-1].at)*(1.28f/ppm))--tail;
                horizon[tail++]={j,p.y};
                p.y=occ;
            }
        };
        for(int x=0;x<width;++x)sweep(x,0);
        for(int y=1;y<height;++y)sweep(0,y);
        // Two separable box passes approximate the contact and ambient
        // penumbrae. The whole filter footprint fits inside the render margin.
        vector<Field> tmp(local.size());
        // Quantised sub-millimetre heights let sliding sums be exact across
        // a row. Otherwise very small roundoff can touch a different JPEG
        // threshold at each end of the same pair of overlapping tiles.
        auto fixed=[](Field x){return __builtin_elementwise_roundeven(x*8192.f)*(1.f/8192);};
        for(auto &a:local)a=fixed(a);
        auto blur=[&](vector<Field> &f,int r) {
            if(!r)return;
            float k=1.f/(2*r+1);
            for(int y=0;y<height;++y) {
                int i=y*width;
                Field sum{};
                for(int x=0;x<r;++x)sum+=f[i+x];
                for(int x=0;x<width;++x) {
                    if(x+r<width)sum+=f[i+x+r];
                    if(x>r)sum-=f[i+x-r-1];
                    tmp[i+x]=fixed(sum*k);
                }
            }
            vector<Field> sum(width,Field{});
            for(int y=0;y<r;++y)for(int x=0;x<width;++x)sum[x]+=tmp[y*width+x];
            for(int y=0;y<height;++y) {
                int i=y*width;
                for(int x=0;x<width;++x) {
                    if(y+r<height)sum[x]+=tmp[i+x+r*width];
                    if(y>r)sum[x]-=tmp[i+x-(r+1)*width];
                    f[i+x]=fixed(sum[x]*k);
                }
            }
        };
        blur(local,int(.125f*ppm+.5f));
        blur(local,int(.085f*ppm+.5f));
        wide=local;
        blur(wide,max(1,int(.72f*ppm+.5f)));
        blur(wide,max(1,int(.53f*ppm+.5f)));
    }

    RGB shade(const Sample *s,float X,float Y,Field near,Field far,float light) const {
        if(s->p.fx==Sea || s->z< -100) {
            float wave=.65f*sinf(.131f*Y+.01f*X)+.5f*sinf(.032f*Y+.084f*X);
            float edge=sat((far.x+27.23f)*.30f);
            return {221.f+wave-edge*30,236.f+wave-edge*9,243.f+wave-edge*3};
        }
        RGB rgb{float(s->p.r),float(s->p.g),float(s->p.b)};
        int w=view.width;
        float crest=sat((s->z-min(s[-1].z,s[-w].z)-.02f)*3.2f);
        float contact=0;
        for(int i:{-w,w,-1,1})contact+=sat((s[i].z-s->z-.02f)*5.5f);
        float depth=max(0.f,near.x-s->z);
        float hollow=max(0.f,far.x-s->z);
        float ao=.029f*contact+.095f*sat(1.45f*depth)+.131f*sat(hollow);
        float shadow=.158f*near.y+.078f*far.y;
        if(s->p.fx==Section || s->p.fx==Amber || s->p.fx==Glazing)shadow*=.30f;
        float factor=1.02f+.083f*crest-ao-shadow;
        if(s->p.fx==Tile || s->p.fx==Wood || s->p.fx==Surface) {
            // Match the physical module pitches used by Terminal.metal.
            // Back off the subpixel frequencies on overview levels.
            bool wood=s->p.fx==Wood || (s->p.fx==Tile && Y>79 && s->z< -10.1f);
            bool concourse=Y<=-96 && Y> -556;
            bool link=Y<=-27 && Y> -96 && s->z< -11.57f;
            float module=link?.60f:concourse?.80f:1.2f;
            if(s->p.fx!=Surface) {
                float pu=wood?1.865f:module,pv=wood?.1875f:module;
                float u=X/pu,v=Y/pv;
                if(wood)u+=patina(v,0);
                float weight=sat((ppm*pv-1)*.42f);
                factor+=weight*((wood?.063f:.025f)*patina(u,v)-.069f*seam(u,v,pu,pv,view.scale));
            }
            if(concourse || s->z>-.5f)
                rgb=mix(rgb,{245,232,208},.24f);
            else if(wood)rgb=mix(rgb,{181,146,111},.12f);
            factor-=.019f;
            rgb=rgb+RGB{17,13,6}*light;
        }
        if(s->p.fx==Pavement) {
            float u=X/6.f,v=Y/5.75f;
            factor+=.024f*patina(u,v)-.096f*sat(ppm*.6f)*seam(u,v,6.f,5.75f,view.scale);
        }
        if(s->p.fx==Grass) {
            // station.site extends beneath the entire building. Inside the
            // T1 walls its exposed grade is an unmodelled void, not a lawn.
            // See terminal.py and airside.shell for the enclosing bounds.
            if(fabsf(X)<144.f && Y>=-27.2f && Y<=111.45f && s->z< -18.84f)
                rgb={149,173,195};
            factor+=.014f*sinf(.052f*X+.024f*Y)+.013f*cosf(.036f*Y-.017f*X);
        }
        if(s->p.fx==Cladding) {
            float u=X/.9f,v=Y/3.6f;
            factor+=.031f*patina(u,v)-.12f*sat((ppm-1)*.27f)*seam(u,v,.9f,3.6f,view.scale);
            factor-=.013f;
        }
        // A small amount of coloured bounce on the next surface, rendered
        // in world space so panning never moves it relative to its fixture.
        return rgb*factor+RGB{29,53,87}*(1-factor)+RGB{37,17,2}*(.57f*near.z+far.z)
               +RGB{2,18,28}*(.52f*near.w+far.w);
    }

    void resolve(uint8_t *out,const LightGrid &lights) const {
        for(int y=pad;y<height-pad;++y)for(int x=pad;x<width-pad;++x) {
            RGB c{};
            float px=view.left+x/ppm,py=view.top-y/ppm;
            float light=lights.read(px+.5f/ppm,py-.5f/ppm);
            for(int dy=0;dy<ss;++dy)for(int dx=0;dx<ss;++dx) {
                auto s=&view.pixels[(y*ss+dy)*view.width+x*ss+dx];
                c=c+shade(s,px+(dx+.5f)/view.scale,py-(dy+.5f)/view.scale,
                          local[y*width+x],wide[y*width+x],light);
            }
            c=c*(1.f/(ss*ss));
            *out++=toByte(c.r);*out++=toByte(c.g);*out++=toByte(c.b);
        }
    }
};
}

extern "C" void render(const Vertex *vertices,const uint32_t *indices,const Batch *batches,int n,
                       const Opening *openings,int nOpenings,
                       const Emitter *lamps,int count,float floor,float xmin,float ymax,
                       float ppm,int width,int height,int ss,uint8_t *output) {
    int pad=int(ceilf(8.f*ppm))+3;
    View v((width+2*pad)*ss,(height+2*pad)*ss,xmin-pad/ppm,ymax+pad/ppm,ppm*ss);
    for(int j=0;j<nOpenings;++j)v.addOpening(openings[j]);
    for(int j=0;j<n;++j)v.draw(vertices,indices,batches[j]);
    LightGrid lights(xmin,ymax,width/ppm,height/ppm,ppm,floor,lamps,count);
    Relief(v,ss,ppm,pad).resolve(output,lights);
}
