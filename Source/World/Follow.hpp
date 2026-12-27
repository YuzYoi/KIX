#pragma once
#import "World.hpp"
#include "Player/Rig.hpp"
#include <simd/simd.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <vector>

namespace kix {

// The renderer owns the two shared buffers. Build after the last index
// conversion. Only a placement list and local boxes are kept on the CPU.
class Follow {
    // Framing uses the rig's standing height, independently of the
    // first-person optical centre and the navigation collision radius.
    static constexpr double scale=player::modelHeight/1.61;
    static constexpr double eyeInset=.060;
    using V = simd_float3; // renderer coordinates (X, Z, -Y)
    struct Box { V low, high; };
    static constexpr uint32_t chunk = 64*3;
    struct Mesh {
        V center, extent;
        const uint8_t* index;
        uint32_t count, base;
        int train, lift, door;
        bool small;
        std::vector<Box> boxes;
    };
    struct Placement { V shift; uint32_t group; };
    std::vector<Mesh> meshes;
    std::vector<Placement> placements;
    const uint8_t* positions = nullptr;
    Pose previous{};
    double clock = -1, extension = 0, velocity = 0, clearTime = 0, portrait = 0;
    bool active = false;

    template<class Index>
    V point(const Index* indices, uint32_t base, uint32_t i) const {
        V p{};
        std::memcpy(&p, positions + 24 * size_t(base + indices[i]), 12);
        return p;
    }

    // An oriented corridor in the direction of the boom. In addition to the
    // swept lens, protect the centre of the view down to the lower legs. The
    // lower plane rises towards the lens, leaving room for floors and ramps.
    struct Corridor {
        V side, back;
        float pad, top, topSlope, bottomSlope, end;
        V floor{};
        float stairsSlope=0;
        float clearance2 = 1.25f*1.25f;

        V local(V v) const { return {simd_dot(v,side), v.y, simd_dot(v,back)}; }

        // Clip a triangle, including its interior. A ray fan alone can miss
        // slender braces or glass edges lying between the rays.
        static int clip(const V* src, int n, V* dst, V axis, float limit) {
            if (!n) return 0;
            int m = 0;
            V p = src[n-1];
            float a = simd_dot(axis,p) - limit;
            for (int i=0; i<n; ++i) {
                V q = src[i];
                float b = simd_dot(axis,q) - limit;
                if ((a>0) != (b>0)) dst[m++] = p + (q-p)*(a/(a-b));
                if (b<=0) dst[m++] = q;
                p=q; a=b;
            }
            return m;
        }

        // Guard the entire body near a panel or railing. Test actual distance
        // in 3D, including a projection into a large pane's interior.
        static float distance2(V a, V b, V c, V h) {
            a-=h; b-=h; c-=h;
            V n = simd_cross(b-a,c-a);
            float n2 = simd_length_squared(n);
            if (n2>1e-18f && simd_dot(simd_cross(a,b),n)>=0 &&
                simd_dot(simd_cross(b,c),n)>=0 && simd_dot(simd_cross(c,a),n)>=0) {
                float d=simd_dot(n,a);
                return d*d/n2;
            }
            auto edge=[](V p,V q){
                V v=q-p;
                float t=std::clamp(-simd_dot(p,v)/std::max(1e-20f,simd_length_squared(v)),0.f,1.f);
                return simd_length_squared(p+v*t);
            };
            return std::min({edge(a,b),edge(b,c),edge(c,a)});
        }

        void triangle(V a, V b, V c) {
            V low=simd_min(a,simd_min(b,c)), high=simd_max(a,simd_max(b,c));
            // Separate head, shoulder and lower sleeve guards. Measure
            // separation relative to each guard's radius, including motion.
            // A standing shoulder and sleeve are wider than they are tall.
            // Keep lateral clearance while passing above steps on a slope.
            auto check=[&](float height,float radius,float stretch=1.f) {
                V h={0,height,0};
                float r2=radius*radius;
                if (simd_length_squared(h-simd_clamp(h,low,high))<clearance2*r2) {
                    V weight={1,stretch,1};
                    clearance2=std::min(clearance2,distance2(a*weight,b*weight,c*weight,h*weight)/r2);
                }
            };
            check(player::modelHeight-.5f*player::headHeight,.5f*player::headWidth+.045f);
            // A stair nosing may extend 18 cm above the walkable slope.
            // Keep the swept near plane intact at the far end.
            bool tread=floor.y && std::max({simd_dot(a,floor),simd_dot(b,floor),simd_dot(c,floor)})<=.19f;
            if (!tread) {
                check(player::shoulderHeight,.288f,1.4f);
                check(std::max(.32f,player::hipHeight),.265f,2.f);
            }
            V x[10]={local(a),local(b),local(c)}, y[10];
            int n=clip(x,3,y,{1,0,0},pad);
            n=clip(y,n,x,{-1,0,0},pad);
            n=clip(x,n,y,{0,0,-1},pad);
            n=clip(y,n,x,{0,1,-topSlope},top);
            n=clip(x,n,y,{0,-1,tread?stairsSlope:bottomSlope},tread?-.36f:-.24f);
            for (int i=0;i<n;i++) end=std::min(end,std::max(0.f,y[i].z-pad));
        }
    };

    template<class Index>
    void query(Mesh& m, V origin, V low, V high, Corridor& cast) {
        auto indices=reinterpret_cast<const Index*>(m.index);
        // Defer even this scan until V is used near this prototype. A large
        // shop, ceiling or aircraft shared by many placements gets one table.
        if (m.boxes.empty() && m.count>chunk) {
            m.boxes.reserve(1+(m.count-1)/chunk);
            for (uint32_t i=0;i<m.count;) {
                uint32_t n=std::min(chunk,m.count-i);
                V a=point(indices,m.base,i), b=a;
                for (uint32_t j=1;j<n;j++) {
                    V p=point(indices,m.base,i+j);
                    a=simd_min(a,p);
                    b=simd_max(b,p);
                }
                m.boxes.push_back({a,b});
                i+=n;
            }
        }
        for (uint32_t i=0;i<m.count;) {
            uint32_t n=std::min(chunk,m.count-i);
            if (!m.boxes.empty()) {
                const Box& box=m.boxes[i/chunk];
                if (simd_any((box.low>high) | (box.high<low))) { i+=n; continue; }
            }
            const uint32_t limit=i+n;
            for (;i<limit;i+=3) {
                V a=point(indices,m.base,i), b=point(indices,m.base,i+1), c=point(indices,m.base,i+2);
                if (simd_any((simd_min(a,simd_min(b,c))>high) | (simd_max(a,simd_max(b,c))<low))) continue;
                cast.triangle(a-origin,b-origin,c-origin);
                if (cast.end<=0) return;
            }
        }
    }

    void trace(const World& w, V start, V delta, Corridor& cast) {
        // At a diagonal the two corners of the lens square can project
        // farther than one pad along a world axis. Include the extension
        // of both sloping clip planes beyond the optical centre as well.
        const float margin=1.415f*cast.pad+.003f;
        V low=simd_min(V{-.60f,0,-.60f},delta-margin);
        V high=simd_max(V{.60f,0,.60f},delta+margin);
        low.y=std::min(.05f,.237f+std::min(0.f,cast.bottomSlope*cast.end)-cast.pad*std::abs(cast.bottomSlope));
        high.y=std::max(1.8f,cast.top+std::max(0.f,cast.topSlope*cast.end)+cast.pad*std::abs(cast.topSlope))+.003f;
        const V center=start+(low+high)*.5f, half=(high-low)*.5f;
        for (const auto& item:placements) {
            Mesh& m=meshes[item.group];
            V offset=item.shift;
            if (m.train>=0) {
                int k=m.train;
                double origin=w.rail.stops[0]*(k%2?1.:-1.);
                offset.x+=float(w.trainX[k]-origin+m.door*w.doors[k]*1.10);
            }
            // Outside a ride, the landing doors are closed and the car
            // is parked at its last floor. Inside, the view is first-person.
            if (m.lift==0) offset.y+=float(w.liftZ);
            if (simd_any(simd_abs(center-offset-m.center)>half+m.extent+.002f)) continue;
            V origin=start-offset;
            if (m.small) query<uint16_t>(m,origin,origin+low,origin+high,cast);
            else query<uint32_t>(m,origin,origin+low,origin+high,cast);
            if (cast.end<=0) break;
        }
    }

    static double fade(double t) {
        t=std::clamp(t,0.,1.);
        return t*t*(3.-2.*t);
    }

public:
    static double aim(double pitch,double focus) {
        if (!(focus>eyeInset)) return pitch;
        return std::atan2(focus*std::tan(pitch)+1.65-player::eyeHeight,focus-eyeInset);
    }
    struct View {
        World::Eye eye;
        double yaw, pitch;
        bool thirdPerson=false;
        float opacity=1;
        bool settling=false;
        float lens=1;
    };

    template<class Surfaces>
    void build(const Surfaces& surfaces, const void* vertices, const void* indices) {
        positions=static_cast<const uint8_t*>(vertices);
        clock=-1; active=false; extension=velocity=clearTime=0;
        meshes.clear(); placements.clear();
        size_t count=0;
        for (auto& g:surfaces) count+=g.instances.size();
        meshes.reserve(surfaces.size()); placements.reserve(count);
        for (const auto& g:surfaces) {
            if (g.traffic>=0 || g.instances.empty() || !g.count) continue;
            auto first=static_cast<const uint8_t*>(indices)+g.offset(g.first);
            uint32_t id=uint32_t(meshes.size());
            meshes.push_back({g.center,g.extent,first,g.count,g.base,g.train,g.lift,g.door,g.offset(1)==2,{}});
            for (auto& item:g.instances) placements.push_back({item.offset.xyz,id});
        }
    }

    size_t bytes() const {
        size_t total=sizeof(*this)+meshes.capacity()*sizeof(Mesh)+placements.capacity()*sizeof(Placement);
        for (auto& m:meshes) total+=m.boxes.capacity()*sizeof(Box);
        return total;
    }

    View update(const World& w, bool requested, double aspect, bool reset=false) {
        auto& p=w.pose;
        View out{w.eye(),p.yaw,p.pitch};
        // Keep the horizon steady while the rig breathes and walks. The
        // optical centre is inset from the animated face so the near plane
        // remains inside the navigation capsule even on a wide display.
        bool embodied=w.showPlayer && !w.inTower() && w.follow<0 && w.zoom==1;
        const double inset=embodied?eyeInset:0.;
        const double s=std::sin(p.yaw), c=std::cos(p.yaw);
        if(embodied)out.eye={p.x+s*inset,p.y+c*inset,p.z+player::eyeHeight};
        if (!requested || w.inTower() || w.riding() || w.inLift() || w.follow>=0 ||
            w.zoom!=1 || !(aspect>0) || !std::isfinite(aspect) || !positions) {
            clock=-1; active=false; extension=velocity=clearTime=0;
            return out;
        }
        double dt=w.clock-clock;
        double dx=p.x-previous.x, dy=p.y-previous.y, dz=p.z-previous.z;
        reset=reset || clock<0 || dt<0 || dt>.35 || dx*dx+dy*dy+dz*dz>.64;
        double spin=(dt>0 && !reset)?std::remainder(p.yaw-previous.yaw,2*M_PI)/dt:0.;
        clock=w.clock; previous=p;
        // Match the actual projection, including the portrait expansion.
        double t=aspect<1.3 ? std::min(.92,.67*1.3/aspect) : .67;
        double nearRadius=.055*std::sqrt(1.+t*t*(1.+aspect*aspect));
        if (nearRadius>.22) { clock=-1; return out; }
        // Leave space ahead of the character. At the default pitch the
        // crown is at ~42% and the heels at ~79% down the screen. When
        // looking down, shorten the boom to compensate for foreshortening.
        // Let a deliberate pinch trade a wide walking view for a longer
        // portrait lens. Never change the heading or the airport binoculars.
        double target=w.canFrame()?std::clamp((w.framing-1.)/1.4,0.,1.):0.;
        if(reset)portrait=target;
        else if(dt>0.){
            portrait=target+(portrait-target)*std::exp(-14*dt);
            if(std::abs(target-portrait)<.0001)portrait=target;
        }
        double orbit=std::clamp(-.39+.58*p.pitch+.316*portrait,-.94,.075);
        double tilt=std::max(0.,-orbit-.36);
        double lead=(.122+.058*tilt)*t/.67*(1.-portrait);
        double desired=(3.18-1.27*tilt+.46*std::clamp(orbit+.22,0.,.25))*.67/t;
        double walkRange=scale*std::clamp(std::max(desired,.56/(.77*t*aspect)+1.05),2.26,4.0);
        constexpr double portraitRange=4.8*player::modelHeight;
        double range=std::lerp(walkRange,portraitRange,portrait);
        double targetZ=std::lerp(.90*scale,.50*player::modelHeight,portrait);
        double reach=range*std::cos(orbit);
        double height=std::max(.783+.35*(t-.67),targetZ-range*std::sin(orbit));
        double base=out.eye.z-p.z;
        double rise=height-base;
        float pad=float(nearRadius+.035);
        float slope=float(rise/reach);
        Corridor cast{{float(c),0,float(s)},{float(-s),0,float(c)},pad,
                      float(base)+pad*std::sqrt(1.f+slope*slope),slope,
                      float((height-.35-.24)/reach),float(reach)};
        auto step=w.footing();
        if (step.slopeX*step.slopeX+step.slopeY*step.slopeY>.04) {
            cast.floor={-float(step.slopeX),1,float(step.slopeY)};
            cast.stairsSlope=float((height-.35-.36)/reach);
        }
        V feet={float(p.x),float(p.z),float(-p.y)};
        auto sweep=[&](Corridor& corridor,V origin){
            trace(w,origin,corridor.back*float(reach)+V{0,float(height),0},corridor);
        };
        sweep(cast,feet);
        double available=std::clamp(double(cast.end)/reach,0.,1.);
        auto arm=[&](double f){ return std::lerp(-inset,reach,f); };
        auto pitchAt=[&](double f){
            // The axis becomes ill-conditioned directly over the player's
            // feet. Blend back to the unmodified user pitch before then.
            // A long portrait lens can have the same room behind a
            // traveller as a normal one. Blend by actual arm travel.
            double span=walkRange/range;
            double a=std::max(.52*span,f);
            // Fade the upward framing bias as a wall shortens the boom.
            double aim=std::atan2(targetZ-base-a*rise,arm(a))+lead*fade((a-.68)/.32);
            return std::lerp(p.pitch,aim,fade((f/span-.05)/.47));
        };
        // Project all eight corners of the moving avatar's envelope. A full
        // frame always includes hair and shoes, even during aspect changes.
        auto coverage=[&](double f,double angle){
            if (f<=0) return 10.;
            double sn=std::sin(angle), cs=std::cos(angle);
            double y=base+f*rise, maxNdc=0;
            for (double z:{-.04,1.70}) for (double d:{-.56,.56}) {
                double up=scale*z-y, along=arm(f)+scale*d;
                double depth=along*cs+up*sn;
                if (depth<=.055) return 10.;
                maxNdc=std::max(maxNdc,std::max(std::abs(up*cs-along*sn),.56*scale/aspect)/(depth*t));
            }
            return maxNdc;
        };
        double fill=coverage(available,pitchAt(available));
        bool open=fill<.885 && cast.clearance2>1.10f*1.10f;
        if (reset) {
            active=open;
            extension=active?available:0.;
            velocity=clearTime=0;
        } else {
            if (fill>.92 || cast.clearance2<1.f) active=false;
            clearTime=(!active && open) ? clearTime+dt : 0.;
            if (clearTime>(cast.floor.y ? .20 : .12)) active=true;
            // Contact always wins. For free motion use the exact critically
            // damped response, including velocity, independent of frame rate.
            // Holding the opening briefly filters gaps between railings.
            double target=active?available:0.;
            // Anticipate a post on a turn or an approaching tread while
            // descending. Predictions only steer the spring. Contact and
            // mode changes always use the current camera corridor.
            bool descending=cast.floor.y && dz<-.01*dt;
            if (active && dt>0 && (descending || (std::abs(spin)>.35 && std::abs(spin)<14.))) {
                auto ahead=cast;
                double yaw=p.yaw+std::clamp(spin*.14,-.40,.40);
                float x=std::cos(yaw), z=std::sin(yaw);
                ahead.side={x,0,z}; ahead.back={-z,0,x};
                V travel={float(dx),float(dz),float(-dy)};
                if (descending) feet+=travel*float(std::min(.14/dt,.50/simd_length(travel)));
                sweep(ahead,feet);
                double next=std::min(target,double(ahead.end)/reach);
                target=coverage(next,pitchAt(next))>.92?0.:next;
            }
            if (extension>available) { extension=available; velocity=0; }
            // Multiplying by a unit decay can still perturb the low bits
            // on a paused frame. Leave the stored spring untouched then.
            if (dt>0.) {
                double error=extension-target, omega=(active && target>extension)?std::min(11.,40./range):18.;
                if (velocity*error>0.) velocity=0;
                double decay=std::exp(-omega*dt), step=(velocity+omega*error)*dt;
                extension=target+(error+step)*decay;
                velocity=(velocity-omega*step)*decay;
                if ((extension-target)*error<=0 || std::abs(extension-target)<.001) {
                    extension=target; velocity=0;
                }
            }
        }
        out.settling=extension!=(active?available:0.) || (!active && open) || target!=portrait;
        if (!extension) return out;
        double d=arm(extension);
        out.eye={p.x-s*d,p.y-c*d,p.z+base+rise*extension};
        out.pitch=pitchAt(extension);
        out.thirdPerson=extension>.075;
        if (out.thirdPerson) {
            double fill=coverage(extension,out.pitch);
            double room=fade((.98-fill)/.06);
            double body=fade((std::sqrt(cast.clearance2)-.90)/.10);
            out.opacity=float(std::min(room,body));
            // Shorten the focal length with the boom in a queue. The same
            // projected envelope protects both shoes and the tips of the hair.
            if(portrait>0){
                // Linear apparent size, even as the optical centre recedes.
                double power=range*std::lerp(1./walkRange,t/(portraitRange*.1146),portrait);
                out.lens=float(std::max(1.,std::min(.98/fill,power)));
            }
        } else out.opacity=float(1.-fade(extension/.075));
        return out;
    }
};

} // namespace kix
