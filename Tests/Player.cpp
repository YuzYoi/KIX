// Standalone rig + generated NASA mesh checks, without a renderer or scene.
// Usage: clang++ -std=c++20 -O2 -ISource Tests/Player.cpp -o player-tests
//        ./player-tests /path/to/NASA.bin
#include "Player/Rig.hpp"
#include "Player/Facing.hpp"
#include "App/Movement.hpp"
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <stdexcept>
#include <vector>

namespace {
using namespace kix::player;
using V = simd_float3;
using M = simd_float4x4;
constexpr float footX=.108f, footY=.012f, restX=.087f;

void check(bool condition,const char* message) {
    if(!condition)throw std::runtime_error(message);
}
V point(M m,V p) {
    return simd_mul(m,simd_float4{p.x,p.y,p.z,1}).xyz;
}
V xyz(const float* v) {
    return {v[0],v[1],v[2]};
}
V skin(const Vertex& v,const Rig& rig) {
    V p={};
    for(int i=0;i<4;++i)if(v.weights[i])
        p+=point(rig.skin[v.joints[i]],xyz(v.position))*(v.weights[i]/255.f);
    return p;
}
void checkPose(const Rig& rig) {
    for(const auto& m:rig.skin) {
        float d=simd_determinant(m);
        check(d>.97f && d<1.25f,"Invalid or overstretched bone");
        for(const auto& c:m.columns)
            check(simd_length_squared(c)<25.f,"Unbounded or nonfinite matrix");
    }
    for(int i=0;i<2;++i) {
        int j=5+4*i;
        float side=i?-1.f:1.f;
        V h={side*.054f,-.004f,hipHeight}, k={side*.085f,.006f,.157f};
        V a={side*footX,-.015f,.046f};
        auto seam=[&](int u,int v,V p) {
            return simd_distance(point(rig.skin[u],p),point(rig.skin[v],p));
        };
        check(seam(0,j,h)<.00001f && seam(j,j+1,k)<.00001f &&
              seam(j+1,j+2,a)<.00001f,"Detached hip, knee or ankle");
        V sole=point(rig.skin[j+2],V{side*footX,footY,0});
        check(simd_distance(sole,i?rig.leftFoot:rig.rightFoot)<.00001f,
              "Contact shadow reference detached from foot");
    }
}

// At the oblique angle of the supplied 3D portrait the pocket-side sleeve
// closes the silhouette all the way down to the wrist. Checking topology
// alone misses an arm that is still attached but visually pinched in two.
void pocketSilhouette(const std::vector<Vertex>& vertices, const std::vector<uint32_t>& indices, unsigned bodyCount) {
    Rig rig;
    Motion motion{};
    for(int i=0;i<=81;++i) {
        motion.time=i/60.;
        rig.update(motion);
    }
    V direction={std::sin(float(165*M_PI/180)),std::cos(float(165*M_PI/180)),0};
    V side={direction.y,-direction.x,0};
    V up=V{0,0,1}*std::cos(.074f)+direction*std::sin(.074f);
    V forward=simd_cross(up,side);
    float distance=4.8f*modelHeight;
    std::vector<simd_float2> view;
    view.reserve(vertices.size());
    for(const auto& v:vertices) {
        V p=skin(v,rig)-V{0,0,.5f*modelHeight};
        float w=distance/(distance+simd_dot(p,forward));
        view.push_back(simd_float2{simd_dot(p,side),simd_dot(p,up)}*w);
    }
    // Take horizontal slices through the joined sweatshirt and elbow.
    for(int row=0;row<12;++row) {
        float level=-.004f-.005f*row;
        std::vector<std::array<float,2>> spans;
        for(unsigned i=0;i<bodyCount;i+=3) {
            float lo=1,hi=-1;
            for(int k=0;k<3;++k) {
                auto a=view[indices[i+k]], b=view[indices[i+(k+1)%3]];
                if((a.y<level)==(b.y<level))continue;
                float x=a.x+(b.x-a.x)*((level-a.y)/(b.y-a.y));
                lo=std::min(lo,x);
                hi=std::max(hi,x);
            }
            if(hi>0)spans.push_back({lo,hi});
        }
        std::sort(spans.begin(),spans.end());
        float edge=0;
        for(auto range:spans) {
            if(range[0]>edge+.001f)break;
            edge=std::max(edge,range[1]);
        }
        check(edge>.128f,"Pocket-side sleeve collapsed or detached from the sweatshirt");
    }
}

// Backing down a 30-degree incline raises the forward hem over the lead
// thigh. Test both cloth surfaces. At 120 Hz the original swing clipped
// on frames 168 and 193 even though the bone origins were separated.
void downhillSleeves(const std::vector<Vertex>& vertices,const std::vector<uint32_t>& indices,unsigned bodyCount) {
    using Tri=std::array<V,3>;
    auto pierces=[](const Tri& edges,const Tri& face) {
        V a=face[1]-face[0],b=face[2]-face[0];
        for(int k=0;k<3;++k) {
            V p=edges[k]-face[0],d=edges[(k+1)%3]-edges[k];
            V h=simd_cross(d,b),q=simd_cross(p,a);
            float det=simd_dot(a,h);
            if(std::abs(det)<1.e-14f)continue;
            float u=simd_dot(p,h)/det,v=simd_dot(d,q)/det,t=simd_dot(b,q)/det;
            if(u>0 && v>0 && u+v<1 && t>0 && t<1)return true;
        }
        return false;
    };
    std::vector<unsigned> arms,hem;
    for(unsigned i=0;i<bodyCount;i+=3) {
        if(vertices[indices[i]].material[0]!=0)continue;
        bool sleeve=false,band=false;
        for(int k=0;k<3;++k) {
            unsigned joint=vertices[indices[i+k]].joints[0];
            sleeve|=joint==14 || joint==17;
            band|=joint==22 || joint==23;
        }
        if(sleeve)arms.push_back(i);
        if(band)hem.push_back(i);
    }
    check(!arms.empty() && !hem.empty(),"Missing sleeve or hem geometry");
    Rig actor;
    Motion m{};
    m.firstPerson=true;
    m.slopeY=1./std::sqrt(3.);
    auto cloth=[&](unsigned i) {
        Tri t{};
        for(int k=0;k<3;++k)t[k]=skin(vertices[indices[i+k]],actor);
        return t;
    };
    std::vector<Tri> edge;
    for(int frame=0;frame<=210;++frame) {
        m.time=frame/120.;
        m.y=-2.10*m.time;
        m.z=m.y*m.slopeY;
        actor.update(m);
        edge.clear();
        V lo={1,1,1},hi=-lo;
        for(unsigned i:hem) {
            edge.push_back(cloth(i));
            for(V p:edge.back()){lo=simd_min(lo,p);hi=simd_max(hi,p);}
        }
        for(unsigned i:arms) {
            auto arm=cloth(i);
            V a=simd_min(arm[0],simd_min(arm[1],arm[2]));
            V b=simd_max(arm[0],simd_max(arm[1],arm[2]));
            if(simd_any((a>hi)|(b<lo)))continue;
            for(const Tri& t:edge) {
                if(simd_any((a>simd_max(t[0],simd_max(t[1],t[2]))) |
                            (b<simd_min(t[0],simd_min(t[1],t[2])))))continue;
                check(!pierces(arm,t) && !pierces(t,arm),"Sleeve crossed hem on first-person downhill retreat");
            }
        }
    }
}

void mesh(const char* path) {
    std::ifstream in(path,std::ios::binary|std::ios::ate);
    check(bool(in),"Cannot open NASA.bin");
    auto bytes=in.tellg();
    Header h{};
    in.seekg(0);
    in.read(reinterpret_cast<char*>(&h),sizeof(h));
    check(in && !std::memcmp(h.magic,"NASA",4) && h.version==1 && !h.reserved &&
          h.vertexStride==sizeof(Vertex) && h.jointCount==jointCount,
          "Incorrect NASA schema");
    check(h.bodyCount && !(h.bodyCount%3) && !(h.indexCount%3) &&
          h.indexCount>h.bodyCount && h.vertexCount && h.vertexCount<1'000'000 &&
          h.indexCount<6'000'000,"Invalid mesh ranges");
    check(size_t(bytes)==sizeof(h)+sizeof(Vertex)*h.vertexCount+sizeof(uint32_t)*h.indexCount,
          "Truncated or overlong mesh");
    std::vector<Vertex> vertices(h.vertexCount);
    std::vector<uint32_t> indices(h.indexCount);
    in.read(reinterpret_cast<char*>(vertices.data()),sizeof(Vertex)*vertices.size());
    in.read(reinterpret_cast<char*>(indices.data()),sizeof(uint32_t)*indices.size());
    check(bool(in),"Incomplete mesh");
    std::array<unsigned,jointCount> used{};
    std::array<unsigned,8> materials{};
    std::vector<Vertex> soles;
    float top=0,halfWidth=0,irisLow=2,irisHigh=0;
    unsigned combDirections[256]{},shaded=0;
    for(const auto& v:vertices) {
        V p=xyz(v.position);
        check(simd_length(p)<2 && p.z>=-.00001f,"Vertex outside bind envelope");
        check(std::abs(simd_length(xyz(v.normal))-1)<.0001f,"Unnormalised vertex");
        check(v.material[0]<materials.size() && v.material[2]>0 && v.color[3]==255,
              "Invalid material or non-opaque vertex");
        ++materials[v.material[0]];
        check((v.material[0]==2)==(v.material[3]!=0),"Invalid hair tangent channel");
        if(v.material[0]==2){
            ++combDirections[v.material[3]];
            shaded+=v.material[2]<222;
        }
        if(v.material[0]==3){
            irisLow=std::min(irisLow,p.z);
            irisHigh=std::max(irisHigh,p.z);
        }
        unsigned total=0;
        for(int i=0;i<4;++i) {
            check(v.joints[i]<jointCount,"Bad joint index");
            total+=v.weights[i];
            used[v.joints[i]]+=v.weights[i]!=0;
        }
        check(total==255,"Skin weights do not sum to one");
        if(v.material[0]==6 && p.z<.012f)soles.push_back(v);
        top=std::max(top,p.z);
        if(v.material[0]==2)halfWidth=std::max(halfWidth,std::abs(p.x));
    }
    for(auto n:used)check(n>0,"Unused animation channel");
    for(int i:{0,1,2,3,4,6})check(materials[i]>0,"Missing material");
    check(materials[5]==0,"Fixed catchlight baked into eyes");
    check(shaded>materials[2]/10 && std::count(combDirections,combDirections+256,0u)<160,
          "Missing hair occlusion or root-to-tip flow");
    check(std::abs((irisHigh+irisLow)*.5f-pupilHeight)<.006f,
          "Eye surface misplaced relative to the first-person camera");
    check(std::abs(top-modelHeight)<.002f && halfWidth*2<=headWidth+.001f &&
          halfWidth>.20f && !soles.empty(),"Camera and mesh proportions disagree");
    for(size_t i=0;i<indices.size();i+=3) {
        V p[3],normal={};
        for(int k=0;k<3;++k) {
            check(indices[i+k]<vertices.size(),"Bad vertex index");
            const auto& v=vertices[indices[i+k]];
            if(i<h.bodyCount)for(int j=0;j<4;++j) {
                int b=v.joints[j];
                check(!v.weights[j] || (b!=3 && b!=4 && (b<24 || b>=44)),
                      "Head or neck included in first-person body");
            }
            p[k]=xyz(v.position);
            normal+=xyz(v.normal);
        }
        V face=simd_cross(p[1]-p[0],p[2]-p[0]);
        check(simd_length(face)>1.e-11f && simd_dot(face,normal)>0,
              "Degenerate or inward-facing triangle");
    }
    pocketSilhouette(vertices,indices,h.bodyCount);
    downhillSleeves(vertices,indices,h.bodyCount);
    // Both hands and the moving hair silhouette must stay within the
    // navigation cylinder while idle, including the raised fist and glance.
    Rig idle;
    Motion still{};
    still.facingLens=true;
    still.eyeYaw=.48;
    still.eyePitch=.39;
    float radius=0;
    for(int frame=0;frame<=240;++frame){
        still.time=frame/60.;
        idle.update(still);
        for(const auto& v:vertices){
            if(v.material[0]!=2 && v.material[0]!=1)continue;
            V p=skin(v,idle);
            radius=std::max(radius,p.x*p.x+p.y*p.y);
        }
    }
    check(radius<=.25f*.25f,"Idle hand or hair exceeds navigation radius");
    // Verify the actual weighted tread, including the toe/heel transition.
    for(double speed:{0.,2.10,3.60}) {
        Motion m{};
        Rig r;
        for(int frame=0;frame<95;++frame) {
            m.time=frame/60.;
            m.y=speed*m.time;
            r.update(m);
            float bottom[2]={1,1};
            for(const auto& v:soles) {
                unsigned i=v.position[0]<0;
                bottom[i]=std::min(bottom[i],skin(v,r).z);
            }
            check(std::min(bottom[0],bottom[1])>-.0005f,"Tread below ground");
            if(speed<2.12)check(std::min(bottom[0],bottom[1])<.0005f,"Walking without support");
            if(!speed){
                for(int i=0;i<2;++i){
                    float start=i?.76f:.49f;
                    bool opening=m.time>start && m.time<start+.24f;
                    check(bottom[i]<(opening?.0111f:.0001f),"Idle shoe lift outside pose");
                }
            }
        }
    }
    std::printf("NASA %u vertices, %u triangles (%u body), height %.3fm, hair %.3fm\n",
        h.vertexCount,h.indexCount/3,h.bodyCount/3,top,2*halfWidth);
}

// The supplied motion sheet distinguishes a neutral stance from the
// cheer and wave. Check the gesture at actual frame times, including
// the quiet intervals, a single wink and a first-person control.
void gestures() {
    auto palm=[](const Rig& actor,int i) {
        V p=V{i?-.171f:.171f,.063f,.314f}*modelBodyScaleXYZ;
        return point(actor.skin[15+3*i],p);
    };
    for(int hz:{30,60,120}) {
        Rig actor,first;
        V prev[2]{};
        for(int i=0;i<=22*hz;++i) {
            Motion m{};
            m.time=i/double(hz);
            actor.update(m);
            checkPose(actor);
            auto a=palm(actor,0),b=palm(actor,1);
            V feet[]={actor.rightFoot,actor.leftFoot};
            check(std::min(feet[0].z,feet[1].z)<.0001f,"Both feet lifted during greeting");
            for(int j=0;j<2;++j) {
                auto foot=feet[j];
                if(i && foot.z<.00001f && prev[j].z<.00001f)
                    check(simd_distance(prev[j],foot)<.0001f,"Greeting slid a planted shoe");
                prev[j]=foot;
            }
            if(i==0 || i==3*hz || i==11*hz) {
                check(a.z<.28f && b.z<.28f,"Arms failed to relax");
                check(std::abs(feet[0].x-restX)<.0001f && std::abs(feet[1].x+restX)<.0001f,
                      "Neutral stance did not return");
            }
            if(i==std::lround(1.35*hz)) {
                check(a.z>.44f && a.y>.085f && b.x>-.084f && b.z<.36f,
                      "Raised fist or left hand missed pocket");
                check(std::abs(feet[0].x-footX)<.0001f && std::abs(feet[1].x+footX)<.0001f,
                      "Weight transfer did not complete");
            }
            if(i==9*hz || i==std::lround(20.8*hz))
                check(a.z>.46f && b.z<.28f,"Wave did not clear shoulder");
            if(i==std::lround(20.8*hz)) {
                auto lid=[&](int j){
                    return simd_distance(actor.skin[26+j].columns[3],actor.skin[4].columns[3]);
                };
                check(lid(0)<.001f && lid(1)>.20f,"Wink moved both eyelids");
            }
            m.firstPerson=true;
            first.update(m);
            check(palm(first,0).z<.30f && palm(first,1).z<.30f,
                  "Idle arm blocked the first-person view");
            check(std::abs(first.rightFoot.x-restX)<.0001f &&
                  std::abs(first.leftFoot.x+restX)<.0001f,"First-person greeting moved feet");
        }
    }
}

void attention() {
    auto compare=[](const Rig& a,const Rig& b){
        return simd_distance(a.skin[28].columns[1],b.skin[28].columns[1]);
    };
    for(int hz:{30,60,120}){
        Rig actor,control;
        Motion m{};
        for(int i=0;i<=5*hz;++i){
            m.time=double(i)/hz;
            m.eyeYaw=.42;
            m.eyePitch=.21;
            m.facingLens=m.time<3.0 || m.time>=3.8;
            actor.update(m);
            m.facingLens=false;
            control.update(m);
            float response=compare(actor,control);
            if(m.time<.36 || (m.time>2.1&&m.time<3.8))
                check(response<.0001f,"Lens gaze persisted or started too early");
            if(i==hz || i==5*hz)check(response>.05f,"No idle glance after lens entry");
            if(i==hz){
                auto frame=actor.skin;
                m.facingLens=true;
                actor.update(m);
                check(!std::memcmp(frame.data(),actor.skin.data(),sizeof(frame)),
                      "Duplicate draw advanced the idle gesture");
            }
        }
        m.time=0;
        m.facingLens=true;
        actor.update(m);
        m.facingLens=false;
        control.update(m);
        check(compare(actor,control)<.00001f,"Glance survived a clock reset");
        for(int mode=0;mode<3;++mode){
            Motion p{};
            Rig a,b;
            p.firstPerson=mode==0;
            for(int i=0;i<=2*hz;++i){
                p.time=double(i)/hz;
                p.eyeYaw=mode==1?.4*(p.time-1.):.42;
                p.eyePitch=.2;
                p.y=mode==2?p.time*2.1:0;
                p.facingLens=true;
                a.update(p);
                p.facingLens=false;
                b.update(p);
                check(compare(a,b)<.00001f,"Glance triggered when walking, orbiting or first person");
            }
        }
    }
}

struct Gait {
    unsigned steps=0,air=0,locked=0;
    float maxDrift=0;
};
Gait travel(double speed,double direction,double turn,double grade,int hz=60) {
    Rig rig;
    Motion m{};
    m.slopeY=grade;
    simd_double3 last[4]{};
    bool support[4]{},ground[2]{};
    Gait stats;
    for(int frame=0;frame<=3*hz;++frame) {
        m.time=frame/double(hz);
        m.yaw=std::remainder(turn*m.time,2*M_PI);
        if(frame) {
            m.x+=std::sin(m.yaw+direction)*speed/hz;
            m.y+=std::cos(m.yaw+direction)*speed/hz;
            m.z=grade*m.y;
        }
        rig.update(m);
        checkPose(rig);
        // Check heel strike and toe-off independently. During foot roll
        // the ankle origin moves while one of these two contacts is fixed.
        for(int i=0;i<2;++i) {
            bool low=false;
            for(int toe=0;toe<2;++toe) {
                int k=i*2+toe;
                V local=point(rig.skin[7+i*4+toe],V{i?-footX:footX,toe?.058f:-.051f,0});
                double x=local.x,y=local.y,c=std::cos(m.yaw),s=std::sin(m.yaw);
                simd_double3 world={m.x+c*x+s*y,m.y-s*x+c*y,m.z+local.z};
                double distance=world.z-grade*world.y;
                bool touching=std::abs(distance)<2.e-7;
                check(distance>-.0001,"Ground penetration on a slope");
                if(touching && support[k]) {
                    stats.maxDrift=std::max(stats.maxDrift,float(simd_distance(world,last[k])));
                    ++stats.locked;
                }
                low|=touching;
                last[k]=world;
                support[k]=touching;
            }
            stats.steps+=frame && low && !ground[i];
            ground[i]=low;
        }
        if(!ground[0]&&!ground[1])++stats.air;
    }
    // At 30 Hz a .06 s running contact spans only one or two frames.
    // A visible heel or toe pivot must stay fixed across every pair.
    check(stats.locked>unsigned(hz)/5 && stats.maxDrift<.001f,"Sliding support foot");
    if(speed<=2.1)check(!stats.air,"Walking lost ground contact");
    for(int i=1;i<=hz;++i) {
        m.time=3.+double(i)/hz;
        rig.update(m);
        checkPose(rig);
    }
    check(simd_distance(rig.leftFoot,V{-footX,footY,float(grade*footY)})<.0001f &&
          simd_distance(rig.rightFoot,V{footX,footY,float(grade*footY)})<.0001f,
          "Feet not settled after stopping");
    return stats;
}

// Use the same facing response as the renderer. Include a reversal on
// each side of touchdown, both keyboard ramps and constant World speeds.
void corners(){
    float longest=0,reach=0;
    unsigned frames=0;
    for(int hz:{30,60,120})for(int direction=-4;direction<=4;++direction){
        for(double cut:{.61,.87,1.,1.24})for(double speed:{1.4,2.1,3.6,5.4,-1.,-2.}){
            Rig r;
            Motion m{};
            kix::Facing facing;
            kix::Movement key;
            for(int i=0;i<=2*hz;++i){
                m.time=double(i)/hz;
                double a=m.time>cut?direction*M_PI_4:0.;
                double v=speed<0?key.stride(1./hz,std::cos(a),std::sin(a),speed==-2):speed;
                if(i && m.time<1.61){
                    m.x+=std::sin(a)*v/hz;
                    m.y+=std::cos(a)*v/hz;
                }
                m.yaw=facing.update(m.x,m.y,0,m.time,0,0,true,i==0);
                r.update(m);
                checkPose(r);
                for(int side=0;side<2;++side){
                    int j=5+4*side;
                    longest=std::max(longest,simd_determinant(r.skin[j]));
                    V toe=point(r.skin[j+3],V{side?-footX:footX,.078f,.019f});
                    reach=std::max(reach,simd_length(toe.xy));
                }
                ++frames;
            }
        }
    }
    check(reach<.34f,"Shoe flew out during a reversal");
    std::printf("%u turn and stop poses. Peak leg extension %.2f%%, toe radius %.3f m\n",
                frames,100*(longest-1),reach);
}

void transitions() {
    Rig r;
    Motion m{};
    r.update(m);
    auto start=r.skin;
    r.update(m);
    check(!std::memcmp(start.data(),r.skin.data(),sizeof(start)),"Non-idempotent repeated frame");
    m.time=2.258;
    r.update(m);
    for(int i=0;i<2;++i) {
        V d=r.skin[26+i].columns[3].xyz-r.skin[4].columns[3].xyz;
        check(simd_length(d)>.14f,"Both eyelids must blink");
    }
    m.time+=.15;
    r.update(m);
    check(simd_distance(r.skin[26].columns[3],r.skin[4].columns[3])<.0001f,
          "Eyelid did not reopen");
    for(int i=0;i<120;++i) {
        m.time+=1./60;
        m.beltX=.49;
        m.x+=m.beltX/60;
        r.update(m);
        check(simd_distance(r.rightFoot,V{restX,footY,0})<1.e-5f,
              "Walking in place on moving walkway");
    }
    m.carried=true;
    m.beltX=0;
    for(int i=0;i<120;++i) {
        m.time+=1./60;
        m.x+=8./60;
        r.update(m);
        check(simd_distance(r.leftFoot,V{-restX,footY,0})<1.e-5f,"Stepping on a moving train");
    }
    m.carried=false;
    for(int i=0;i<120;++i) {
        m.time+=1./60;
        m.y+=.035;
        m.firstPerson=i%2;
        r.update(m);
        checkPose(r);
    }
    m.reset=true;
    m.x=320;m.y=114;m.z=-18.6;m.yaw=2.9;
    r.update(m);
    check(simd_distance(r.rightFoot,V{restX,footY,0})<1.e-5f,"Warp retained a stale foot");
    auto before=r.skin;
    m.firstPerson=!m.firstPerson;
    r.update(m);
    for(int i:{0,4,5,6,7,8,9,10,11,12})
        check(!std::memcmp(&before[i],&r.skin[i],sizeof(M)),"Camera changed the lower body");
}

// KIX's public access descriptions and international floor plan establish
// the transfer types. Exact slope/velocity values below are simulation
// cases, not field measurements. The local reference photo for adjacent
// fixed and moving stairs is References/03_Renovation/Obayashi/13_obayashi16.jpg.
// https://www.kansai-airport.or.jp/faq/651
// https://www.kansai-airport.or.jp/faq/10556
// https://www.kansai-airport.or.jp/t1renovation/Intl_area.html
// https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/international/kix/
void movements() {
    auto walk=travel(2.1,0,0,0),run=travel(3.6,0,0,0);
    check(walk.steps>=17 && walk.steps<=23 && run.steps>walk.steps &&
          run.air>20 && run.air<120,"Incorrect walk/run cadence");
    float drift=0;
    for(int hz:{30,60,120}) {
        auto test=[&](double speed,double direction,double turn,double slope) {
            auto g=travel(speed,direction,turn,slope,hz);
            drift=std::max(drift,g.maxDrift);
            return g;
        };
        for(int i=0;i<8;++i)for(double speed:{2.1,3.6}) {
            auto step=test(speed,i*M_PI_4,0,0);
            if(!i)check(step.steps==(speed==2.1?walk.steps:run.steps),"Frame-dependent stride");
        }
        for(double side:{1.,-1.}) {
            for(double speed:{0.,2.1,3.6})test(speed,0,side*3.8,0);
            for(double speed:{1.12,2.1,3.6})test(speed,0,0,side/std::sqrt(3.));
        }
    }
    std::printf("3 s steps %u walk, %u run. Max locked-point drift %.5f mm\n",
                walk.steps,run.steps,drift*1000);
}
} // namespace

int main(int argc,char** argv) {
    if(argc!=2) {
        std::fprintf(stderr,"Usage: player-tests NASA.bin\n");
        return 2;
    }
    try {
        mesh(argv[1]);
        transitions();
        attention();
        gestures();
        movements();
        corners();
        std::puts("Player mesh and animation OK");
        return 0;
    } catch(const std::exception& e) {
        std::fprintf(stderr,"Player test failed: %s\n",e.what());
        return 1;
    }
}
