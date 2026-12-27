#pragma once
#include "World/Traffic.hpp"
#include <simd/simd.h>

namespace kix {
// Local GLB is Y-up, +X port, +Z nose. Store the three orthonormal
// columns followed by the translated main contact point, in Metal order.
struct Rigid {
    simd_float4 port, up, nose, origin;
    simd_float3 vector(simd_float3 p) const{
        return port.xyz*p.x+up.xyz*p.y+nose.xyz*p.z;
    }
    simd_float3 point(simd_float3 p) const{return origin.xyz+vector(p);}
    simd_float3 extent(simd_float3 e) const{
        return simd_abs(port.xyz)*e.x+simd_abs(up.xyz)*e.y+simd_abs(nose.xyz)*e.z;
    }
    Rigid wheel(const Traffic::Jet& jet,int part,float retract) const {
        if(retract<=0.f||part==0)return *this;
        // Finish inside the bay before the draw cutoff (.956). Keep each
        // exported wheel, strut and brace rigid, including the tyre radius.
        const float u=std::min(1.f,retract/.95f);
        const bool front=part==1,wide=jet.wide();
        const float a=float(Traffic::rad)*(front?90.f:24.f)*u;
        const float s=std::sin(a),c=std::cos(a);
        Rigid fit=*this;
        if(front){
            const simd_float3 hinge={0,wide?3.87f:2.50f,float(jet.wheelbase)};
            fit.up=up*c-nose*s;
            fit.nose=nose*c+up*s;
            fit.origin.xyz=point(hinge)-fit.vector(hinge);
        }else{
            // A fixed 90-degree roll of the merged brace would pierce the
            // upper wing skin. Approximate the linkage by following the axle
            // inboard, then lifting it into the deeper centre section.
            const float side=part==2?1.f:-1.f;
            const simd_float3 axle={side*float(jet.track*.5),float(jet.wheel),0};
            fit.port=port*c-up*(side*s);
            fit.up=up*c+port*(side*s);
            const float travel=u*(1.9f-.9f*u),u2=u*u;
            float x=std::lerp(axle.x,side*(wide?1.24f:.875f),travel);
            float y=std::lerp(axle.y+(wide?.95f:.655f)*s,wide?3.84f:2.44f,u2*u2*u2);
            fit.origin.xyz=point({x,y,0})-fit.vector(axle);
        }
        return fit;
    }
    static Rigid airframe(const Traffic::Motion& m){
        float c=std::cos(m.heading),s=std::sin(m.heading);
        float a=std::cos(m.pitch),b=std::sin(m.pitch);
        return {{-s,0,-c,0},{-c*b,a,s*b,0},{c*a,b,-s*a,0},
                {float(m.x),float(m.z),float(-m.y),1}};
    }
};
static_assert(sizeof(Rigid)==64 && Traffic::slots*sizeof(Rigid)<4096);
struct AirTransforms {
    std::array<Rigid,Traffic::slots> pose{};
    std::array<float,Traffic::count> opacity{};
    uint32_t visible=0;
    void update(const Traffic& traffic,double clock) {
        visible=0;
        opacity.fill(0.f);
        if(!traffic.ready)return;
        for(size_t i=0;i<Traffic::count;i++){
            auto m=traffic.sample(int(i),clock);
            if(!m.visible)continue;
            opacity[i]=float(m.opacity);
            Rigid main=Rigid::airframe(m);
            size_t index=i*Traffic::parts.size();
            for(int j=0;j<4;j++){
                if(j && m.retract>.956)continue;
                visible|=1u<<(index+j);
                pose[index+j]=main.wheel(traffic.jets[i],j,float(m.retract));
            }
        }
    }
    static int slot(std::string_view mesh){
        if(!mesh.starts_with("traffic."))return -1;
        mesh.remove_prefix(8);
        auto p=mesh.find('.');
        if(p==mesh.npos)return -1;
        for(size_t i=0;i<Traffic::count;i++)if(mesh.substr(0,p)==Traffic::flights[i]){
            for(size_t j=0;j<Traffic::parts.size();j++)
                if(mesh.substr(p+1)==Traffic::parts[j])return int(i*Traffic::parts.size()+j);
        }
        return -1;
    }
};
} // namespace kix
