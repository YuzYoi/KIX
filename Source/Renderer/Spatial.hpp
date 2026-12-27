#pragma once

#include <simd/simd.h>
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <limits>
#include <span>
#include <stdexcept>
#include <vector>

namespace kix {

// Distance broad phase for a static scene in the renderer's Y-up coordinates.
// A box within range of the eye must overlap its cell on ALL three axes after
// expansion by that range. Store each axis separately rather than materializing
// the Cartesian product. Positions beyond the terminal use unbounded end slabs.
// Visibility::sees remains authoritative for the sphere and frustum tests.
class Spatial {
    struct Axis {
        int half;
        float inverse;
        int extra; // extra positive cells keep the distant T2 wing out of the last slab
        int rows() const { return 2*half+extra+2; }
        int row(float x) const {
            const float n=std::floor(x*inverse);
            return int(std::clamp(n,float(-half-1),float(half+extra)))+half+1;
        }
    };
    static constexpr Axis axis[]={{56,1.f/16,0},{6,1.f/4,0},{16,1.f/8,128}};
    using Key=std::array<int,3>;
    struct Group {
        uint32_t end,count;
        bool dynamic;
    };
    struct Cache {
        Key cell{-1,-1,-1};
        std::vector<uint32_t> first,order;
        std::vector<uint64_t> slabs;
    };
    std::vector<Group> groups;
    std::vector<uint32_t> identity;
    Cache passes[2];
    size_t words=0;

    // Set the same instance bit on all slabs touched by its expanded bounds.
    // Allow for float additions at both ends, including kilometre-scale scenery.
    void insert(Cache& c,uint32_t id,simd_float3 center,simd_float3 extent,float range){
        const float scale=simd_reduce_max(simd_abs(center)+extent)+range;
        const float pad=.001f+8*std::numeric_limits<float>::epsilon()*scale;
        const bool unknown=!std::isfinite(scale) || scale>1e18f ||
            !std::isfinite(simd_reduce_add(center+extent)) || simd_reduce_min(extent)<0.f;
        const auto reach=extent+(range+pad);
        size_t row=0;
        for(int k=0;k<3;k++){
            const auto& a=axis[k];
            int lo=unknown?0:a.row(center[k]-reach[k]);
            int hi=unknown?a.rows()-1:a.row(center[k]+reach[k]);
            for(int r=lo;r<=hi;r++)c.slabs[(row+r)*words+id/64]|=uint64_t(1)<<(id%64);
            row+=a.rows();
        }
    }

    // Scan the set bits in source order. The packed ranges are reused by every
    // frame in this cell, including when the camera turns in place.
    void refresh(Cache& c,Key key) const {
        c.cell=key;
        size_t x=key[0]*words, y=(axis[0].rows()+key[1])*words;
        size_t z=(axis[0].rows()+axis[1].rows()+key[2])*words;
        uint32_t next=0;
        size_t group=0;
        c.first[0]=0;
        for(size_t i=0;i<words;i++){
            auto bits=c.slabs[x+i]&c.slabs[y+i]&c.slabs[z+i];
            while(bits){
                const uint32_t id=uint32_t(i*64+std::countr_zero(bits));
                while(id>=groups[group].end)c.first[++group]=next;
                c.order[next++]=id-(groups[group].end-groups[group].count);
                bits&=bits-1;
            }
        }
        while(group<groups.size())c.first[++group]=next;
    }
public:
    // Build once after loading surfaces. Dynamic groups own no bits. Their
    // instances always go through the original, time-dependent visibility path.
    template<class Surfaces,class Dynamic>
    void build(const Surfaces& surfaces,Dynamic dynamic){
        size_t count=0,largest=0;
        groups.clear();
        groups.reserve(surfaces.size());
        for(const auto& g:surfaces){
            const size_t n=g.instances.size();
            const bool moving=dynamic(g);
            if(n>UINT32_MAX-count)throw std::length_error("Too many scene instances");
            if(!moving)count+=n;
            groups.push_back({uint32_t(count),uint32_t(n),moving});
            largest=std::max(largest,n);
        }
        identity.resize(largest);
        for(size_t i=0;i<largest;i++)identity[i]=uint32_t(i);
        words=(count+63)/64;
        const int rows=axis[0].rows()+axis[1].rows()+axis[2].rows();
        for(auto& c:passes){
            c.cell={-1,-1,-1};
            c.first.resize(groups.size()+1);
            c.order.resize(count);
            c.slabs.assign(rows*words,0);
        }
        uint32_t id=0;
        for(size_t g=0;g<groups.size();g++){
            if(groups[g].dynamic)continue;
            const auto& s=surfaces[g];
            for(const auto& item:s.instances){
                const auto center=s.center+item.offset.xyz;
                insert(passes[0],id,center,s.extent,std::abs(item.offset.w));
                insert(passes[1],id,center,s.extent,std::abs(std::min(72.f,item.offset.w)));
                ++id;
            }
        }
    }

    // A view borrows storage until build or the next select on the same pass.
    struct View {
        const Spatial& index;
        const Cache* cache;
        bool changed;
        std::span<const uint32_t> instances(size_t g) const {
            const auto& group=index.groups[g];
            if(!cache || group.dynamic)
                return std::span(index.identity).first(group.count);
            const auto first=cache->first[g];
            return std::span(cache->order).subspan(first,cache->first[g+1]-first);
        }
        template<class Visit>
        void eachStatic(Visit visit) const {
            for(size_t g=0;g<index.groups.size();g++){
                if(index.groups[g].dynamic)continue;
                for(auto i:instances(g))visit(uint32_t(g),i);
            }
        }
    };

    // Use all=true for sun passes or a camera with extended draw distances.
    // Bypasses do not evict normal or mirror selections.
    View select(simd_float3 eye,bool mirror,bool all=false){
        if(all || groups.empty() || !std::isfinite(eye.x) || !std::isfinite(eye.y) || !std::isfinite(eye.z))
            return {*this,nullptr,false};
        auto& c=passes[mirror];
        const Key key{axis[0].row(eye.x),axis[1].row(eye.y),axis[2].row(eye.z)};
        const bool changed=key!=c.cell;
        if(changed)refresh(c,key);
        return {*this,&c,changed};
    }

    size_t bytes() const {
        size_t n=sizeof(*this)+groups.capacity()*sizeof(Group)+identity.capacity()*sizeof(uint32_t);
        for(auto& c:passes)n+=c.slabs.capacity()*sizeof(uint64_t)+
            (c.first.capacity()+c.order.capacity())*sizeof(uint32_t);
        return n;
    }
};

} // namespace kix
