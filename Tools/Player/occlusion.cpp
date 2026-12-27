// Model build step only. Store short-range ambient visibility in the
// material.z channel. No textures or runtime compute pass.
#include "Player/Rig.hpp"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <string_view>
#include <vector>

namespace {
using namespace kix::player;
using V=simd_float3;
V xyz(const float* a) { return {a[0],a[1],a[2]}; }

enum Region: unsigned {
    torso=1, neck=2, face=4, armR=8, armL=16, legR=32, legL=64,
    hair=128, eyes=256, head=face|eyes|hair
};

unsigned region(const Vertex& v) {
    int j=v.joints[0];
    if(j==3)return neck;
    if(v.material[0]==2)return hair;
    if(j==4||(j>=24&&j<=43)){
        if((j>=24&&j<=31)||(j>=34&&j<=37)||v.material[0]==3)return eyes;
        return face;
    }
    if(j>=5&&j<=12)return j<9?legR:legL;
    if(j>=13&&j<=18)return j<16?armR:armL;
    if(j>=44)return j%2?armL:armR;
    return torso;
}

// Don't bake a sleeve silhouette on the shirt, nor a bent knee's shadow
// on the other trouser leg. Distant and articulated shadows are dynamic.
unsigned local(const Vertex& v) {
    unsigned r=region(v);
    if(r==neck)return torso|neck|head;
    if(r&head){
        // Lid sheets travel over the orbital surface during a blink. Never
        // bake their hidden attachment rims onto the cheek below them.
        if(v.material[0]==1&&v.position[1]>.078f&&v.position[2]>modelHeight-.92f*headHeight)
            return hair;
        return head|neck;
    }
    if(r==torso)return torso|neck;
    if(v.position[2]>.82f*shoulderHeight || ((r==legR||r==legL)&&v.position[2]>.74f*hipHeight))return r|torso;
    return r;
}

struct Triangle {
    V a,e1,e2;
    unsigned mask;
};
struct Node {
    V lo,hi;
    unsigned start=0,end=0,mask=0,skip=0;
};
struct Tree {
    std::vector<Triangle> tris;
    std::vector<Node> nodes;

    void partition(unsigned start,unsigned end) {
        Node box{V{4,4,4},V{-4,-4,-4}};
        for(unsigned i=start;i<end;++i) {
            const auto& t=tris[i];
            box.mask|=t.mask;
            box.lo=simd_min(box.lo,simd_min(t.a,t.a+simd_min(t.e1,t.e2)));
            box.hi=simd_max(box.hi,simd_max(t.a,t.a+simd_max(t.e1,t.e2)));
        }
        auto slot=nodes.size();
        nodes.push_back(box);
        if(end-start>6) {
            V span=box.hi-box.lo;
            int axis=span.x>span.y?0:1;
            if(span[axis]<span.z)axis=2;
            auto centre=[axis](const Triangle& t){return 3*t.a[axis]+t.e1[axis]+t.e2[axis];};
            auto mid=start+(end-start)/2;
            std::nth_element(tris.begin()+start,tris.begin()+mid,tris.begin()+end,
                [&](const Triangle& a,const Triangle& b){return centre(a)<centre(b);});
            partition(start,mid);
            partition(mid,end);
        } else {
            nodes[slot].start=start;
            nodes[slot].end=end;
        }
        nodes[slot].skip=unsigned(nodes.size());
    }

    float hit(V p,V d,unsigned mask,float distance) const {
        V inv=simd_recip(d+simd_select(V{},V{1.e-8f,1.e-8f,1.e-8f},simd_abs(d)<1.e-9f));
        for(size_t i=0;i<nodes.size();) {
            const auto& n=nodes[i];
            V a=(n.lo-p)*inv,b=(n.hi-p)*inv;
            float near=simd_reduce_max(simd_min(a,b));
            float far=simd_reduce_min(simd_max(a,b));
            if(!(mask&n.mask)||std::max(near,0.f)>std::min(far,distance)) {
                i=n.skip;
                continue;
            }
            ++i;
            for(unsigned j=n.start;j<n.end;++j) {
                const auto& t=tris[j];
                if(!(mask&t.mask))continue;
                V h=simd_cross(d,t.e2);
                float det=simd_dot(t.e1,h);
                if(std::abs(det)<1.e-12f)continue;
                V s=p-t.a;
                float u=simd_dot(s,h)/det;
                if(u<0 || u>1)continue;
                V q=simd_cross(s,t.e1);
                float v=simd_dot(d,q)/det;
                if(v<0 || u+v>1)continue;
                float z=simd_dot(t.e2,q)/det;
                if(z>.00010f)distance=std::min(distance,z);
            }
        }
        return distance;
    }
};

void bake(std::vector<Vertex>& vertices,const std::vector<unsigned>& idx) {
    Tree tree;
    tree.tris.reserve(idx.size()/3);
    for(size_t i=0;i<idx.size();i+=3) {
        const auto& a=vertices[idx[i]];
        V p=xyz(a.position);
        tree.tris.push_back({p,xyz(vertices[idx[i+1]].position)-p,
                             xyz(vertices[idx[i+2]].position)-p,region(a)});
    }
    tree.partition(0,unsigned(tree.tris.size()));

    // One common spherical lattice keeps shared seams coherent. Integrate
    // irradiance with cosine weights, not a uniform count of occupied rays.
    constexpr int samples=168;
    V directions[samples];
    for(int i=0;i<samples;++i) {
        float z=1.f-(2*i+1.f)/samples,a=(i+.5f)*2.39996323f;
        float r=std::sqrt(1-z*z);
        directions[i]={r*std::cos(a),r*std::sin(a),z};
    }
    std::vector<float> visibility(vertices.size());
    for(size_t i=0;i<vertices.size();++i) {
        const auto& v=vertices[i];
        auto mat=v.material[0];
        V p=xyz(v.position),n=xyz(v.normal);
        float reach=(region(v)&head)?.092f:(p.z<.41f*hipHeight?.032f:.061f);
        float gain=mat==3?.21f:mat==1?.57f:mat==2?.59f:.68f;
        float bias=mat==3?.00036f:.00069f;
        unsigned mask=local(v);
        float total=0,occ=0;
        for(auto d:directions) {
            float f=simd_dot(n,d);
            if(f<=0)continue;
            float t=tree.hit(p+n*bias,d,mask,reach)/reach;
            occ+=f*(1-t)*(1-t);
            total+=f;
        }
        visibility[i]=1-gain*occ/total;
    }

    // Denoise across neighbouring samples only, preserving material edges
    // and the tight curvature where locks turn under or cloth folds back.
    std::vector<float> sums(vertices.size()),weights(vertices.size());
    for(size_t i=0;i<idx.size();i+=3)for(int k=0;k<3;++k) {
        auto a=idx[i+k],b=idx[i+(k+1)%3];
        const auto& u=vertices[a];
        const auto& v=vertices[b];
        if(u.material[0]!=v.material[0])continue;
        float w=std::max(0.f,simd_dot(xyz(u.normal),xyz(v.normal))-.5f);
        w/=1.f+simd_distance_squared(xyz(u.position),xyz(v.position))*8000.f;
        sums[a]+=w*visibility[b]; weights[a]+=w;
        sums[b]+=w*visibility[a]; weights[b]+=w;
    }
    for(size_t i=0;i<vertices.size();++i) {
        float a=(6*visibility[i]+sums[i])/(6+weights[i]);
        auto& channel=vertices[i].material[2];
        channel=uint8_t(std::clamp(std::lround(a*channel),0L,255L));
    }
}
} // namespace

int main(int argc,char** argv) {
    if(argc!=2)return 2;
    std::fstream io(argv[1],std::ios::binary|std::ios::in|std::ios::out);
    kix::player::Header h{};
    io.read(reinterpret_cast<char*>(&h),sizeof(h));
    using Vertex=kix::player::Vertex;
    if(!io||std::string_view(h.magic,4)!="NASA"||h.version!=1||h.vertexStride!=sizeof(Vertex)||
       !h.indexCount||h.indexCount%3||h.indexCount>6'000'000||h.vertexCount>1'000'000)return 3;
    std::vector<Vertex> vertices(h.vertexCount);
    std::vector<unsigned> idx(h.indexCount);
    io.read(reinterpret_cast<char*>(vertices.data()),vertices.size()*sizeof(Vertex));
    io.read(reinterpret_cast<char*>(idx.data()),idx.size()*sizeof(unsigned));
    if(!io||*std::max_element(idx.begin(),idx.end())>=h.vertexCount)return 4;
    bake(vertices,idx);
    io.seekp(sizeof(h));
    io.write(reinterpret_cast<const char*>(vertices.data()),vertices.size()*sizeof(Vertex));
    io.close();
    return io?0:5;
}
