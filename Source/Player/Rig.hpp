#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <simd/simd.h>

namespace kix::player {
// Little-endian NASA.bin v1. Body indices precede head-only geometry.
// Bind pose, skin matrices and contact centres share one Blender frame in
// metres, with the origin between the soles, right +X, forward +Y, up +Z.
inline constexpr uint32_t jointCount = 48;
inline constexpr float modelHeight=.850f, headWidth=.476f, headHeight=.370f;
inline constexpr float eyeHeight=.611f, shoulderHeight=.444f, hipHeight=.270f;
inline constexpr float pupilForward=.183f, pupilHeight=.599f;
inline constexpr simd_float3 modelBodyScaleXYZ={.82f,.82f,.480f/.680f};
struct Header {
    char magic[4];
    uint32_t version, vertexCount, indexCount, bodyCount, jointCount, vertexStride, reserved;
};
struct Vertex {
    float position[3], normal[3];
    uint8_t color[4], joints[4], weights[4], material[4];
};
static_assert(sizeof(Header)==32 && sizeof(Vertex)==40);

struct Motion {
    // Absolute World pose and simulation time. yaw is clockwise from +Y.
    double x=0, y=0, z=0, yaw=0, pitch=0, time=0;
    bool carried=false, reset=false;
    double slopeX=0, slopeY=0; // world-space floor gradient at the feet
    double beltX=0, beltY=0;   // optional platform velocity, metres/second
    bool firstPerson=false;
    // Third-person lens angles, relative to the visitor's facing direction.
    double eyeYaw=0, eyePitch=0; // positive right and up, in radians
    bool facingLens=false;
};

class Rig {
    using V=simd_float3;
    using M=simd_float4x4;
    static constexpr float pi=3.14159265358979323846f, tau=2*pi;
    static constexpr V up={0,0,1}, right={1,0,0}, front={0,1,0};
    static constexpr V pelvis={0,0,hipHeight}, waist={0,0,.329f}, chest={0,0,.399f},
                       neck={0,.005f,.460f}, head={0,.009f,.503f};
    // The garment and face have different sculpt frames in build.py.
    static constexpr V faceScale={.410f/.791f,.410f/.791f,headHeight/.791f};
    static V headPoint(V p){return V{0,.009f,modelHeight}+(p-V{0,0,1.610f})*faceScale;}
    static V cloth(V p){return p*modelBodyScaleXYZ;}

    static float smooth(float lo,float hi,float x){
        float t=std::clamp((x-lo)/(hi-lo),0.f,1.f);
        return t*t*(3.f-2.f*t);
    }
    static float cycle(float p){return p-std::floor(p);}
    static float mix(float a,float b,float t){return a+(b-a)*t;}
    static V mix(V a,V b,float t){return a+(b-a)*t;}
    static float damp(float rate,float dt){return -std::expm1(-rate*dt);}
    static V rot(V v,float angle){
        float c=std::cos(angle),s=std::sin(angle);
        return {c*v.x-s*v.y,s*v.x+c*v.y,v.z};
    }
    static M mul(M a,M b){return simd_mul(a,b);}
    static V point(M m,V p){return simd_mul(m,simd_float4{p.x,p.y,p.z,1}).xyz;}
    static M shift(V p){
        M m=matrix_identity_float4x4;
        m.columns[3].xyz=p;
        return m;
    }
    static M around(M m,V pivot){
        m.columns[3].xyz+=pivot-point(m,pivot);
        return m;
    }
    static M turn(V axis,float radians){
        return simd_matrix4x4(simd_quaternion(radians,axis));
    }
    static M pose(V pivot,float pitch,float roll=0,float swivel=0){
        return around(mul(turn(up,swivel),mul(turn(right,pitch),turn(front,roll))),pivot);
    }
    static V safeUnit(V v,V fallback){
        float len2=simd_length_squared(v);
        return len2>1.e-10f ? v/std::sqrt(len2) : fallback;
    }
    static V home(float sign){return {sign*.108f,.012f,0};}

    static V restFoot(float sign){return {sign*.087f,.012f,0};}

    struct Step {
        V centre{}, from{}, landing{};
        float yaw=0, fromYaw=0, landingYaw=0, lift=0, roll=0;
        float takeoff=0, fromRoll=0, fromLift=0;
        bool swinging=false, locked=false, shortStep=false;

        void release(float phase,bool partial=false){
            swinging=true;
            shortStep=partial;
            locked=false;
            takeoff=phase;
            from=centre;
            fromYaw=yaw;
            fromRoll=roll;
            fromLift=lift;
        }
        void moveFrame(V delta,float yawDelta){
            // Re-express the same ground anchors in the new local frame.
            // The subtraction of World origins happens in double precision.
            centre=rot(centre,yawDelta)-delta;
            from=rot(from,yawDelta)-delta;
            if(locked){
                landing=rot(landing,yawDelta)-delta;
                landingYaw+=yawDelta;
            }
            yaw+=yawDelta;
            fromYaw+=yawDelta;
        }
    };
    std::array<Step,2> feet{};
    Motion previous{};
    bool primed=false, walking=false;
    float phase=.75f, amount=0, sprint=0, stepUp=0, twist=0, yawSpeed=0, curvature=0;
    float settleTime=0, settleLength=0, idleSeconds=0, cheer=0, wave=0, waveSwing=0;
    float brake=0, impact=0, crouch=0;
    bool openStance=false;
    int settling=-1;
    V floor{}, heading{0,1,0};
    struct Glance {
        float dwell=0,away=0,age=0,weight=0,pan=0,tilt=0;
        bool seen=false;
    } lens;

    void stand(){
        for(int i=0;i<2;++i){
            feet[i]={};
            feet[i].centre=restFoot(i==0?1.f:-1.f);
        }
        phase=.75f;
        amount=sprint=stepUp=twist=yawSpeed=curvature=0;
        settling=-1;
        idleSeconds=cheer=wave=waveSwing=0;
        openStance=false;
        brake=impact=crouch=0;
        lens={};
        walking=false;
        heading=front;
    }
    // When the player releases a key, finish the lifted foot first, then
    // make one small closing step. The other shoe stays where it landed.
    void settle(float dt){
        if(settling<0){
            float worst=1.e-5f;
            for(int i=0;i<2;++i){
                auto& f=feet[i];
                float error=simd_length(f.centre-restFoot(i==0?1.f:-1.f))+
                            f.lift*4.f+std::abs(f.yaw)*.09f+(f.swinging?.4f:0.f);
                if(error>worst){settling=i;worst=error;}
            }
            if(settling>=0){
                auto& f=feet[settling];
                f.release(0);
                settleTime=0;
                settleLength=.079f+.057f*smooth(0,.23f,worst);
            }
        }
        for(int i=0;i<2;++i){
            auto& f=feet[i];
            if(i!=settling){
                f.roll*=std::exp(-26*dt);
                f.lift=std::max(0.f,f.lift-1.15f*dt);
                continue;
            }
            V end=restFoot(i==0?1.f:-1.f);
            settleTime+=dt;
            float t=std::min(1.f,settleTime/settleLength),w=smooth(0.,1.,t);
            f.centre=mix(f.from,end,w);
            f.yaw=f.fromYaw*(1-w);
            f.roll=f.fromRoll*(1-w);
            float high=std::min(.041f,simd_length(end-f.from)*.32f+.025f*std::abs(f.fromYaw));
            f.lift=mix(f.fromLift,0,w)+high*std::sin(pi*t);
            if(t>=1){
                f={};f.centre=end;
                settling=-1;
            }
        }
    }

    // Transfer weight to one leg and lift the other shoe. The greeting
    // pose is wider than the neutral stance in the supplied motion sheet.
    void idleStep(float dt,bool allow){
        float t=std::fmod(idleSeconds,11.8f);
        if(t<.47f)openStance=allow;
        if(!openStance || t<.47f || t>2.59f){
            settle(dt);
            return;
        }
        for(int i=0;i<2;++i){
            auto& f=feet[i];
            float sign=i?-1.f:1.f;
            float begin=i?.76f:.49f,end=i?2.04f:2.31f;
            float out=smooth(begin,begin+.24f,t);
            float back=smooth(end,end+.24f,t);
            f.centre=mix(restFoot(sign),home(sign),out-back);
            f.lift=.011f*std::sin(pi*(out-back));
            f.lift=std::max(0.f,f.lift);
            f.yaw=f.roll=0;
        }
    }

    void advance(V delta,float dyaw,float dt,bool allow){
        const float travel=simd_length(delta),path=travel+.082f*std::abs(dyaw);
        for(auto& f:feet)f.moveFrame(delta,dyaw);
        yawSpeed=mix(yawSpeed,std::clamp(dyaw/dt,-4.f,4.f),damp(12,dt));
        if(path<1.e-7f){
            if(walking)impact=amount*(.47f+.53f*sprint);
            walking=false;
            idleSeconds+=dt;
            brake=impact*smooth(0,.072f,idleSeconds)*(1-smooth(.082f,.305f,idleSeconds));
            amount*=std::exp(-13*dt);
            sprint*=std::exp(-14*dt);
            twist*=std::exp(-9*dt);
            curvature*=std::exp(-18*dt);
            crouch*=std::exp(-24*dt);
            stepUp*=std::exp(-14*dt);
            idleStep(dt,allow);
            return;
        }
        idleSeconds=0;
        brake*=std::exp(-19*dt);
        float speed=travel/dt, straight=travel/path;
        float stairs=smooth(.15f,.52f,simd_length(floor));
        float run=smooth(2.12f,3.55f,speed);
        V dir=delta/path;
        if(!walking){
            // Start at mid-support so a standing foot doesn't teleport out
            // to the steady-state stride on the first moving frame.
            float first=(.38f+.62f*run)*smooth(.35f,.82f,std::abs(dir.x));
            phase=(travel>1.e-7f ? delta.x<-.5f*travel : dyaw<0) ? .25f:.75f;
            phase-=.095f*first-.080f*stairs*(1.f-run);
            for(int i=0;i<2;++i){
                auto& f=feet[i];
                float start=cycle(phase+.5f*i);
                f.swinging=false;
                if(start>.5f)f.release(start,true);
            }
            settling=-1;
            heading=dir;
            walking=true;
        }
        V held=rot(heading,dyaw);
        float curve=simd_dot(held,dir)>.25f ? std::atan2(simd_cross(held,dir).z,simd_dot(held,dir)) : 0.f;
        heading=mix(held,dir,damp(36,dt));
        amount=mix(amount,std::max(.15f,smooth(.02f,1.5f,speed)),damp(20,dt));
        sprint=mix(sprint,run,damp(16,dt));
        stepUp=mix(stepUp,stairs,damp(19,dt));
        // Sidesteps lead with the outside foot. The head stays on the
        // requested heading even as the hips turn into a diagonal step.
        float lateral=std::abs(heading.x);
        float orientation=-std::atan2(heading.x,std::abs(heading.y)+.055f);
        orientation*=2*smooth(-.77f,.16f,heading.y)-1;
        twist=mix(twist+.06f*dyaw,orientation*.86f,damp(11.6f,dt));
        twist=std::clamp(twist,-1.44f,1.44f);
        // Full left-to-left distance, in metres. Shorten the stride on
        // stairs and turns without advancing a time-only gait cycle.
        float drift=std::abs(simd_dot(heading,rot(right,twist)));
        float stride=.255f+.377f*smooth(0,2.10f,speed)+.249f*run;
        stride=mix(.164f,stride*(1-.302f*stairs)*(1-.13f*lateral)*(1-.52f*drift),straight);
        float duty=.518f-.166f*run+(.008f-.020f*run)*stairs;
        float increment=path/stride;
        // A sharp change in travel may send the supporting knee away from
        // its shoe. Finish the weight transfer before releasing that toe.
        if(amount>.68f && run<.25f){
            for(int i=0;i<2;++i){
                const auto& f=feet[i];
                float left=.5f-cycle(phase+.5f*i);
                if(f.swinging || left<=increment)continue;
                V hip=rot(V{i?-.054f:.054f,.012f,0},twist);
                V d=hip-f.centre;
                float length=simd_length(d);
                if(length<.104f)continue;
                float away=std::max(0.f,simd_dot(d,dir)/length);
                float limit=std::max(.012f,.176f-length);
                float urgent=left*travel*away/limit;
                increment=std::max(increment,std::min(urgent,.153f));
            }
        }
        phase=cycle(phase+increment);
        float radiusRate=(dyaw*(1-straight)-curve*damp(36,dt)*straight)/path;
        curvature=mix(curvature,std::clamp(radiusRate,-5.1f,5.1f),damp(23,dt));
        float turnRate=mix(7.7f*(dyaw<0?-1.f:1.f),curvature,straight);
        std::array<Step,2> before=feet;
        float lead=.485f*stride*duty;
        float effort=smooth(.03f,.9f,speed);
        for(int i=0;i<2;++i){
            float sign=i==0?1.f:-1.f;
            float p=cycle(phase+.5f*i);
            auto& f=feet[i];
            auto target=[&](float ahead){
                V neutral=home(sign);
                neutral.x-=sign*(.043f*effort*(1-.20f*lateral)-drift*(.011f+.89f*lead));
                // The pelvis follows a circular path while steering. Use
                // its chord, plus an offset across the predicted line of
                // travel, to keep both knees out of the inside of a turn.
                float half=-.5f*turnRate*ahead;
                float sinc=std::abs(half)>.001f?std::sin(half)/half:1.f;
                V chord=rot(heading,half)*(sinc*ahead);
                return chord+rot(neutral,twist+2*half)+floor*((.080f+.005f*run)*effort);
            };
            if(p<increment){
                // Account for the portion of the frame after touchdown.
                float remaining=lead-p*stride;
                f.centre=f.locked?f.landing:target(remaining);
                f.yaw=f.locked?f.landingYaw:twist-turnRate*remaining;
                f.locked=false;
                f.swinging=false;
                f.lift=0;
            }
            if(!f.swinging && p>=duty)f.release(duty);
            if(!f.swinging && simd_length(f.centre-rot(V{sign*.054f,.012f,0},twist))>.169f && p>.05f && (run>.10f || p>=.5f))f.release(p,true);
            float along=std::clamp(simd_dot(rot(front,twist),heading),-1.f,1.f);
            float load=(along>0?.21f:.35f)*along*effort*(1-.25f*stairs);
            float push=(along>0?-.61f:-.32f)*along*effort*(1-.25f*stairs);
            if(!f.swinging){
                float contact=p/duty;
                f.roll=load*(1-smooth(0,.195f,contact))+push*smooth(.704f,1,contact);
                f.lift=0;
                continue;
            }
            float t=std::clamp((p-f.takeoff)/std::max(.001f,1-f.takeoff),0.f,1.f);
            float u=smooth(0,1,t),ahead=lead+stride*(1-p);
            // Move the swing foot along the same arc. Linear interpolation
            // of two distant endpoints cuts across the other calf.
            float behind=f.shortStep ? stride*(f.takeoff-p) : ahead-stride;
            V error=f.from-target(behind);
            // Commit to a world anchor just before touchdown. The final
            // heel approach must not chase late yaw or speed changes.
            if(!f.locked && t>.89f){
                f.landing=target(ahead);
                f.landingYaw=twist-turnRate*ahead;
                f.locked=true;
            }
            f.centre=target(mix(behind,ahead,u))+error*(1-u);
            if(f.locked)f.centre+=(f.landing-target(ahead))*u;
            f.yaw=mix(f.fromYaw,f.locked?f.landingYaw:twist-turnRate*ahead,u);
            float arc=std::sin(pi*t);
            float high=.016f+effort*(.018f+.031f*run-(.006f+.031f*run)*stairs);
            f.lift=(1-u)*f.fromLift+high*arc*arc;
            f.roll=mix(f.fromRoll,load,smooth(.06f,.88f,t))-
                   along*(.067f+.20f*run)*arc*arc*(1-.25f*stairs);
            // Swing around the standing ankle instead of through it.
            f.centre+=rot(right,twist)*(sign*arc*arc*(.014f+.021f*lateral));
        }
        // If view yaw sweeps across the direction of travel, guide the
        // free foot around the planted shoe before it makes contact.
        V across=rot(right,twist),down=rot(front,twist);
        V sep=feet[0].centre-feet[1].centre;
        float toe0=std::abs(std::sin(feet[0].yaw-twist));
        float toe1=std::abs(std::sin(feet[1].yaw-twist));
        float space=(.133f+.073f*(toe0+toe1))*(1-smooth(.14f,.34f,std::abs(simd_dot(sep,down))));
        float correction=std::clamp(space-simd_dot(sep,across),0.f,.26f);
        if(correction>0){
            int count=int(feet[0].swinging)+int(feet[1].swinging);
            for(int i=0;i<2;++i){
                auto& f=feet[i];
                if(!f.swinging)continue;
                float p=cycle(phase+.5f*i);
                float swing=std::max(.001f,1-f.takeoff);
                float t=(p-f.takeoff)/swing;
                if(t>.89f+increment/swing)continue;
                V delta=across*((i?-1.f:1.f)*correction/count*smooth(.0f,.12f,t));
                f.centre+=delta;
                if(f.locked)f.landing+=delta;
            }
        }
        // A new input direction can rotate the target arc faster than
        // the visitor can take a step. Apply reach and speed limits only
        // while the foot is free. Keep the support pivot fixed in World.
        for(int i=0;i<2;++i){
            auto& f=feet[i];
            if(!f.swinging && !before[i].swinging)continue;
            if(before[i].locked && before[i].lift<.001f)continue;
            V anchor=f.centre;
            float dirTarget=f.yaw;
            float sign=i==0?1.f:-1.f;
            V hip=rot(V{sign*.054f,.012f,0},twist);
            V span=f.centre-hip;
            float length=simd_length(span),excess=length-.118f;
            bool strike=!f.swinging || f.locked;
            if(f.swinging && !strike && (run>.1f || cycle(phase+.5f*i)>.50f)){
                // A heel already at its reach limit leaves the floor as
                // the weight transfers instead of trailing for a frame.
                f.lift=std::max(f.lift,.0045f*smooth(.150f,.186f,length)*(1.f-stairs));
            }
            if(excess>0.f){
                float w=strike?1.f:smooth(.00003f,.002f,f.lift);
                if(strike)w*=1-stairs;
                f.centre-=span*(w*excess*excess/((excess+.048f)*length));
            }
            V move=f.centre-before[i].centre;
            float distance=simd_length(move),limit=dt*(5.3f+4.6f*run+3.4f*stairs)+.38f*path;
            if(distance>limit)f.centre=before[i].centre+move*(limit/distance);
            if(!f.swinging && before[i].lift>.0001f){
                // Touchdown can fall between two display samples. Keep
                // enough lateral clearance for the round sole on a turn.
                V gap=(f.centre-feet[1-i].centre)*sign;
                float depth=std::abs(simd_dot(gap,down));
                float width=.146f*(1-smooth(.052f,.131f,depth));
                f.centre+=across*(sign*std::clamp(width-simd_dot(gap,across),0.f,.027f));
            }
            float yawMax=dt*(14.f+9.f*run);
            f.yaw=before[i].yaw+std::clamp(f.yaw-before[i].yaw,-yawMax,yawMax);
            if(f.locked){
                f.landing+=f.centre-anchor;
                f.landingYaw+=f.yaw-dirTarget;
            }
        }
        // Under a hard cut the planted foot briefly trails the new hip
        // line. Absorb the extra reach through both knees, then recover.
        float depth=0.f;
        for(int i=0;i<2;++i) {
            V hip=rot(V{i?-.054f:.054f,.012f,0},twist);
            depth=std::max(depth,simd_distance(hip,feet[i].centre));
        }
        float load=smooth(.151f,.198f,depth)*smooth(.31f,1.12f,std::abs(yawSpeed))*(1-stairs);
        crouch=mix(crouch,load,damp(load>crouch?54:20,dt));
    }

    // Two linked segments. Preserve the volume across the limb when a long
    // step needs a little extra reach along the segment's longitudinal axis.
    static M segment(V a,V b,V start,V end,float yaw){
        V ab=b-a,d=end-start;
        M m=mul(simd_matrix4x4(simd_quaternion(simd_normalize(rot(ab,yaw)),
                                               safeUnit(d,-up))),turn(up,yaw));
        V residual=(d-(point(m,b)-point(m,a)))/simd_length_squared(ab);
        for(int i=0;i<3;++i)m.columns[i].xyz+=residual*ab[i];
        m.columns[3].xyz=start-point(m,a);
        return m;
    }

    void leg(int i){
        float sign=i==0?1.f:-1.f;
        int j=5+4*i;
        auto& f=feet[i];
        V sole=home(sign);
        V pos=f.centre;
        pos.z=simd_dot(floor,pos)+f.lift;
        V normal=simd_normalize(up-floor);
        M floorBasis=mul(simd_matrix4x4(simd_quaternion(up,normal)),turn(up,f.yaw));
        floorBasis.columns[3].xyz=pos-point(floorBasis,sole);
        // Rock from heel to forefoot. The front tread remains on the ground
        // as the calf extends. The toe/flex zone is shared with legs.py.
        V pivot={sole.x, f.roll>0?-.051f:.054f,0};
        skin[j+2]=mul(floorBasis,pose(pivot,f.roll));
        skin[j+3]=f.roll<0?floorBasis:skin[j+2];
        (i==0?rightFoot:leftFoot)=point(skin[j+2],sole);

        V h={sign*.054f,-.004f,hipHeight},k={sign*.085f,.006f,.157f},
          a={sign*.108f,-.015f,.046f};
        V hip=point(skin[0],h),ankle=point(skin[j+2],a);
        V axis=safeUnit(ankle-hip,-up);
        float reach=std::max(.005f,simd_distance(hip,ankle));
        float femur=simd_distance(h,k),tibia=simd_distance(k,a);
        // Ease into full extension. An exactly straight two-link IK chain
        // creates a singularity and the knee can snap at heel strike.
        float margin=.0013f+.010f*amount;
        float over=reach+.0014f*amount-(femur+tibia);
        float flex=std::clamp(over+margin,0.f,2.f*margin);
        float extension=1.f+(flex*flex/(4.f*margin)+std::max(0.f,over-margin))/(femur+tibia);
        femur*=extension;
        tibia*=extension;
        float along=(reach*reach+femur*femur-tibia*tibia)/(2*reach);
        float bend=std::sqrt(std::max(0.f,femur*femur-along*along));
        // As the outside shoe pivots, guide the knees past each other.
        // The bend fades by the time the soles separate again.
        V gap=feet[0].centre-feet[1].centre;
        float overlap=1-smooth(.132f,.211f,simd_dot(gap,rot(right,twist)));
        float skew=std::max(std::abs(std::sin(feet[0].yaw-twist)),
                            std::abs(std::sin(feet[1].yaw-twist)));
        float open=smooth(.16f,.68f,skew)*overlap;
        V pole=rot(V{sign*(.255f+.285f*open),1,0},mix(twist,f.yaw,.19f));
        V knee=hip+along*axis+bend*safeUnit(pole-axis*simd_dot(pole,axis),front);
        skin[j]=segment(h,k,hip,knee,twist);
        skin[j+1]=segment(k,a,knee,ankle,twist);
    }

    void arm(int i,float stride,float breath,bool first){
        const float sign=i==0?1.f:-1.f;
        int j=13+3*i;
        V shoulder={sign*.119f,0,.629f}, elbow={sign*.153f,0,.489f},
          wrist={sign*.149f,.040f,.363f};
        float swing=-sign*stride;
        float rest=(first?.16f:-.12f)+.021f*breath;
        float pump=swing*(.51f+.25f*sprint)-.15f-.11f*sprint;
        float shoulderAngle=mix(rest,pump,amount);
        float elbowAngle=mix(.27f,.26f+.59f*sprint+.14f*swing,amount);
        if(first){
            shoulderAngle+=amount*(.21f-.14f*swing);
            elbowAngle+=amount*.085f;
        }
        float brace=smooth(.0f,.32f,-sign*twist)*mix(.22f,1.f,amount)*mix(.45f,1.f,std::max(sprint,stepUp));
        shoulderAngle+=((first?.18f:-.06f)+.19f*stepUp)*brace;
        elbowAngle+=.57f*brace+.17f*stepUp*(1.f-sprint);
        float tuck=mix(first?.08f:.035f,.024f+(.034f+.17f*sprint)*smooth(-.07f,.42f,shoulderAngle),amount);
        float outward=mix(.168f,mix(.19f,.247f,sprint),amount)+.346f*brace;
        float drift=std::abs(simd_dot(heading,rot(right,twist)));
        outward+=(.051f+.112f*drift+.018f*sprint)*amount;
        outward+=.525f*(1.f-amount)*amount+(.092f+.27f*(1.f-stepUp))*stepUp+.015f*std::abs(yawSpeed);

        // Leave clearance for the lead thigh as the torso pitches under braking.
        outward+=.07f*brake;
        // Make room above the hem when backing down a steep incline
        // with the first-person arm swing.
        if(first)outward+=.036f*stepUp*smooth(.55f,.88f,-heading.y);

        // Keep the moving knuckles near the same radius through a reversal.
        // Only draw the elbow in when the natural swing reaches far out.
        if(amount>0.f){
            M reach=mul(pose(shoulder,shoulderAngle,-sign*outward,sign*tuck*.28f),
                        pose(elbow,elbowAngle,sign*tuck*.19f,sign*tuck));
            V hand=point(skin[2],point(reach,{sign*.151f,.056f,.32f})*modelBodyScaleXYZ);
            float radius=simd_length(hand.xy);
            float bend=smooth(.212f,.265f,radius);
            float forward=smooth(-.12f,.095f,hand.y);
            float pivot=forward*bend*(1.f-sprint)*smooth(.35f,2.4f,std::abs(yawSpeed));
            shoulderAngle-=(.16f*forward*bend-.019f*pivot);
            elbowAngle+=.065f*bend;
            // Give the bent elbow clearance from the hem on a cross-step.
            outward+=.048f*brace*sprint*(1.f-smooth(.196f,.222f,radius))-.138f*bend+.063f*pivot;
            tuck+=.133f*forward*bend;
        }

        // During the idle gesture the right fist gathers before rising,
        // while the left thumb follows the sloping edge of the pouch.
        float gesture=first?0.f:cheer*(1.f-amount);
        float curve=gesture*(1.f-gesture);
        float sp=mix(shoulderAngle+.012f*breath,i?0.5273f:0.4307f,gesture)+(i?0.880f:-1.24f)*curve;
        float sr=mix(-outward,i?-0.7497f:-0.2056f,gesture)-(i?0.490f:.098f)*curve;
        float sy=mix(tuck*.28f,i?0.6784f:-0.1171f,gesture);
        float ep=mix(elbowAngle,i?-0.0455f:1.8941f,gesture)+(i?2.040f:1.24f)*curve;
        float er=mix(tuck*.19f,i?1.3194f:-0.0137f,gesture);
        float ey=mix(tuck,i?0.6207f:-0.0121f,gesture);

        // Lead the greeting with the elbow. The wrist turns the open
        // palm towards the viewer after it clears the hem.
        float hello=(first||i)?0.f:wave*(1.f-amount);
        float lift=2.95f*hello*(1.f-hello);
        sp=mix(sp,0.7931f,hello)-lift;
        sr=mix(sr,-0.3408f,hello)+0.2f*hello*(1.f-hello);
        sy=mix(sy,-0.1468f,hello);
        ep=mix(ep,1.8112f,hello)+lift;
        er=mix(er,0.0315f+0.011f*waveSwing,hello);
        ey=mix(ey,-0.1957f,hello);
        skin[j]=pose(shoulder,sp,sign*sr,sign*sy);
        skin[j+1]=mul(skin[j],pose(elbow,ep,sign*er,sign*ey));
        float roll=mix(mix(first?-.52f:-.36f,-.78f+.15f*sprint,amount),i?-1.1918f:0.4979f,gesture);
        float wp=mix(-.084f+.072f*swing*amount,i?0.9266f:0.2488f,gesture);
        float wr=(i?0.0777f:0.2106f)*gesture;
        roll=mix(roll,-1.1165f,hello);
        wp=mix(wp,-0.2755f+0.12f*waveSwing,hello);
        wr=mix(wr,-0.1367f,hello);
        M wristRock=around(turn(simd_normalize(wrist-elbow),sign*roll),wrist);
        skin[j+2]=mul(skin[j+1],mul(wristRock,pose(wrist,wp,sign*wr)));
        float open=mix(mix((first?.58f:0.38f)+.018f*breath,.34f-.28f*sprint,amount),i?.13f:.065f,gesture);
        open=mix(open,0.125f,hello);
        float thumb=mix(.17f*open,-.118f,i?0.f:gesture);
        thumb=mix(thumb,0.30f,hello);
        V f=simd_normalize(V{0,.078f,.023f});
        V d=simd_normalize(V{sign*.002f,.023f,-.078f});
        V knuckle={sign*.185458f,.054369f,.314274f}, thumbBase={sign*.134628f,.064678f,.344686f};
        M fingers=turn(f,-sign*open), thumbJoint=around(turn(d,sign*thumb),thumbBase);
        V fingerLift={};
        float spread=smooth(0.3f,1.f,hello);
        if(spread>0.f){
            // Uncurl the padded fingertips together as the palm turns forward.
            // Keep the web close to the palm and unroll the thumb to its side.
            V b=simd_cross(d,f);
            // The three axes are orthogonal. Balance the extension with
            // thickness at every frame so the volume stays constant.
            float width=0.07f*spread, length=0.51f*spread;
            float depth=1.f/((1.f+width)*(1.f+length))-1.f;
            M fan=matrix_identity_float4x4;
            for(int k=0;k<3;++k)
                fan.columns[k].xyz+=depth*b[k]*b+width*f[k]*f+length*d[k]*d;
            fingers=mul(fingers,fan);
            knuckle=mix(knuckle,wrist+.036f*d,spread);
            fingerLift=spread*(0.0187f*d-0.002f*b);
            thumbJoint.columns[3].xyz+=spread*(0.012f*f-0.005f*d);
        }
        M pads=around(fingers,knuckle);
        pads.columns[3].xyz+=fingerLift;
        skin[44+i]=mul(skin[j+2],pads);
        skin[46+i]=mul(skin[j+2],thumbJoint);
        // Knit compresses on the inside of a flexed elbow. Preserve the
        // thickness normal to the upper arm and forearm without moving
        // their pivots, the cuff, fingers or the heel of either hand.
        float folded=std::max(gesture,hello);
        if(folded>0.f){
            M hinge=pose(elbow,ep,sign*er,sign*ey);
            V upper=simd_normalize(elbow-shoulder);
            V lower=simd_normalize(wrist-elbow);
            auto pad=[&](int bone,V along,V across,float volume){
                V d=across-along*simd_dot(along,across);
                M bulge=matrix_identity_float4x4;
                for(int k=0;k<3;++k)
                    bulge.columns[k].xyz+=d*(volume*folded*d[k]);
                skin[bone]=mul(skin[bone],around(bulge,elbow));
            };
            pad(j,upper,simd_mul(hinge,simd_make_float4(lower,0.f)).xyz,0.1550f);
            pad(j+1,lower,simd_mul(simd_transpose(hinge),simd_make_float4(upper,0.f)).xyz,0.1440f);
        }
        // Map this chain from the original hand and sleeve sculpt frame to
        // the chibi garment frame. The same transform drives all knuckles.
        for(int k:{j,j+1,j+2,44+i,46+i}){
            auto& m=skin[k];
            for(int c=0;c<3;++c)m.columns[c].xyz*=modelBodyScaleXYZ/modelBodyScaleXYZ[c];
            m.columns[3].xyz*=modelBodyScaleXYZ;
            m=mul(skin[2],m);
        }
    }

    // Look up once per visit to the front of the idle character. Capture
    // the bearing on entry so the gaze never tracks an orbiting camera.
    void notice(const Motion& m,float dt){
        if(dt<=0)return;
        bool visible=m.facingLens && !m.firstPerson && !m.carried &&
                     std::isfinite(m.eyeYaw) && std::isfinite(m.eyePitch);
        bool quiet=visible && !walking && idleSeconds>.19f && previous.facingLens &&
                   std::hypot(m.eyeYaw-previous.eyeYaw,m.eyePitch-previous.eyePitch)<.12*dt;
        lens.away=visible?0.f:lens.away+dt;
        if(lens.away>.46f)lens.seen=false;
        lens.dwell=quiet?lens.dwell+dt:0.f;
        if(!lens.seen && lens.dwell>.20f){
            lens.seen=true;
            lens.age=0;
            lens.pan=float(std::clamp(m.eyeYaw,-.51,.51));
            lens.tilt=float(std::clamp(m.eyePitch,-.42,.42));
        }
        lens.age+=dt;
        if(!quiet && lens.seen)lens.age=2.f;
        float target=lens.seen?smooth(0,.115f,lens.age)*(1-smooth(1.02f,1.32f,lens.age)):0;
        lens.weight=mix(lens.weight,target,damp(26,dt));
    }

    // Eyes lead, glance briefly, and relax as the head catches up. Avoid
    // a continuous oscillation through the centre of the viewer's gaze.
    static V attention(float t){
        auto fixation=[&](float start,float end,float x,float y){
            float eyes=smooth(start,start+.085f,t)*(1-smooth(end,end+.10f,t));
            float head=smooth(start+.09f,start+.34f,t)*(1-smooth(end+.03f,end+.30f,t));
            return V{x*(eyes-.66f*head),y*eyes,x*head};
        };
        return fixation(2.23f,3.55f,.89f,.24f)+fixation(5.6f,6.46f,-.73f,.58f)
             + fixation(9.29f,10.34f,-.40f,-.44f)+fixation(11.60f,12.46f,.34f,.25f);
    }

    void expression(float clock,float pitch,float breath,V focus){
        // Blink durations are in seconds, including a brief fully closed
        // interval. Two offset phases keep the gesture slightly asymmetric.
        auto pulse=[](float x){
            return smooth(0,.067f,x)*(1-smooth(.092f,.197f,x));
        };
        float look=std::clamp(focus.x+.18f*yawSpeed+1.70f*lens.pan*lens.weight,-.88f,.88f);
        float gaze=std::clamp(mix(pitch*.79f+.03f*breath+focus.y+.13f*cheer,
                                  lens.tilt*2.1f,lens.weight),-1.f,1.f);
        float happy=(1-amount)*smooth(6.39f,6.49f,clock)*(1-smooth(6.78f,6.91f,clock));
        float wait=std::fmod(idleSeconds,23.6f);
        float wink=wave*smooth(20.64f,20.74f,wait)*(1-smooth(20.90f,21.04f,wait));
        for(int i=0;i<2;++i){
            float local=clock-.006f*i;
            float b=pulse(local-2.18f)+pulse(local-6.39f)+pulse(local-6.67f)+pulse(local-10.30f);
            b=std::max(b,happy);
            b=i?std::max(b,wink):b*(1-wink);
            float raise=.35f+.16f*breath+.34f*gaze-.39f*b+cheer*(i?.23f:.54f);
            raise+=.25f*std::max(0.f,focus.z*(i?-1.f:1.f));
            raise+=lens.weight*(i?.19f:.29f);
            skin[24+i]=mul(skin[4],shift(faceScale*V{0,-.024f*b,.12f*b}));
            skin[26+i]=mul(skin[4],shift(faceScale*V{0,-.175f*b,-.48f*b}));
            skin[34+i]=mul(skin[4],shift(faceScale*V{0,.27f*b,0}));
            skin[36+i]=mul(skin[4],shift(faceScale*V{0,1.4f*b*(1-b),0}));
            float side=i?-1.f:1.f;
            V centre=headPoint({side*.095f,.185f,1.073f});
            M eye=pose(centre,.037f*gaze,0,-.049f*look+.005f*side);
            skin[28+i]=mul(skin[4],eye);
            // The uploaded pose sheet pairs a determined brow with the
            // lifted fist. Relax the brows during the short eyes-closed grin.
            float intent=(.29f+.71f*cheer+.10f*wave)*(1.f-happy);
            V brow=headPoint({side*.126f,.304f,1.184f});
            M lift=shift(faceScale*V{0,.002f*intent,.005f*raise-.011f*intent});
            skin[30+i]=mul(skin[4],mul(lift,pose(brow,0,-side*.36f*intent)));
        }
        float relaxed=.987f+.010f*breath-.088f*lens.weight-.106f*wave;
        float smile=mix(relaxed,.88f-.13f*sprint,amount);
        smile=mix(smile,.20f,wink);
        smile=mix(smile,.025f,std::max(cheer,happy));
        skin[32]=mul(skin[4],shift(faceScale*V{0,.085f*smile,.15f*smile}));
        skin[33]=mul(skin[4],shift(faceScale*V{0,-.045f*smile,-.10f*smile}));
    }

    void compose(const Motion& m){
        float time=float(std::fmod(m.time,13162.)),pitch=std::clamp(float(m.pitch),-1.55f,1.55f);
        float breath=std::sin(2.15f*time)+.13f*std::sin(3.71f*time+.6f);
        float a=tau*phase, stride=std::cos(a+.20f);
        float sway=std::sin(a)*amount;
        float step=std::cos(2*a)*amount;
        float bounce=mix(-.008f*amount-.009f*step,-.009f*amount+.012f*std::cos(2*a+1.56f)*amount,sprint);
        // A slight thoracic extension lifts the chest while the running
        // lean starts at the hips. Avoid folding the head onto the hood.
        float lean=.031f-(.079f+.127f*sprint+.021f*stepUp)*amount-.076f*cheer-.102f*brake;
        float bank=.0085f*yawSpeed*amount;
        // Rest more weight over one leg and let the shoulders counter the
        // hip angle. This displacement never enters the navigation camera.
        float rest=(1-amount)*(1-amount);
        float shiftWeight=rest*(.82f+.18f*std::sin(.84f*time));
        float spin=twist+.116f*stride*amount+.041f*shiftWeight;
        skin[0]=mul(shift({.008f*sway+.004f*shiftWeight+.23f*bank,
                           .003f*rest-.009f*brake-.006f*sprint*amount*std::max(0.f,heading.y),
                           bounce+(.009f+.0014f*sprint)*stepUp+.0008f*rest-.021f*brake-.017f*crouch}),
                    pose(pelvis,0,-.018f*sway-.024f*shiftWeight,spin));
        skin[1]=mul(skin[0],pose(waist,lean*.53f,.016f*sway+.012f*shiftWeight+bank,-spin*.55f));
        skin[2]=mul(skin[1],mul(shift({0,.0012f*breath,.0026f*breath}),
                                pose(chest,lean*.47f,.008f*yawSpeed+.027f*shiftWeight,-spin*.49f+.20f*twist-.073f*stride*amount)));
        skin[3]=mul(skin[2],pose(neck,-lean*.46f,.008f*breath,.033f*stride*amount-.10f*twist));
        float clock=std::fmod(time,13.71f);
        V focus=attention(clock)*((1.f-.77f*amount)*(1.f-.92f*cheer)*(1.f-lens.weight));
        float nod=.009f*breath-.008f*step-.024f*cheer+.046f*focus.y-.024f*brake-.031f*sprint*amount;
        float follow=lens.weight*smooth(.06f,.32f,lens.age);
        float look=mix(std::clamp(pitch*.15f,-.17f,.14f),.24f*lens.tilt,follow);
        M lift=shift({0,0,.067f*std::abs(look)});
        skin[4]=mul(mul(skin[3],lift),pose(head,look-lean*.54f+nod,-.005f*yawSpeed-.024f*shiftWeight+.041f*cheer,
                                 .220f*cheer*(1.f-follow)+.012f*std::sin(1.25f*time)-.095f*focus.z-.032f*yawSpeed+
                                 .032f*stride*amount-.10f*twist-.23f*lens.pan*follow));
        // Keep the large chibi crown inside a 0.25 m navigation radius.
        // The waist, chest and neck share the last few millimetres of
        // movement, so a turn cannot separate the collar from the neck.
        V centre=point(skin[4],{0,-.009f,modelHeight-headHeight*.52f});
        centre.z=0;
        float radius=simd_length(centre),excess=radius-.008f;
        if(excess>0){
            V correction=centre*(-excess*excess/((excess+.005f)*radius));
            skin[1]=mul(shift(correction*.18f),skin[1]);
            skin[2]=mul(shift(correction*.50f),skin[2]);
            skin[3]=mul(shift(correction*.78f),skin[3]);
            skin[4]=mul(shift(correction),skin[4]);
        }
        for(int i=0;i<2;++i){
            leg(i);
            arm(i,stride,breath,m.firstPerson);
            float sign=i==0?1.f:-1.f;
            float arc=.047f*amount*(1+std::sin(2*a+.6f*sign))+.010f*breath;
            skin[19+i]=mul(skin[2],pose(cloth({sign*.033f,.102f,.606f}),arc,.054f*sway+.012f*yawSpeed));
        }
        skin[21]=mul(skin[2],pose(cloth({0,-.070f,.674f}),.54f*look+.018f*step));
        M torsoInverse=simd_inverse(skin[0]);
        for(int i=0;i<2;++i){
            float sign=i==0?1.f:-1.f;
            V anchor=cloth({sign*.061f,0,.342f});
            V d=point(mul(torsoInverse,skin[5+i*4]),anchor)-anchor;
            // Lift each side of the ribbed hem as the thigh rises. Keep
            // its upper edge and kangaroo pocket attached to the waist.
            float flex=std::clamp(d.y/.027f,0.f,1.f);
            float height=1.36f*std::max(0.f,d.z)+(.0135f+.005f*stepUp*sprint)*flex;
            V travel={d.x*1.33f,std::max(0.f,d.y)*1.32f,height};
            skin[22+i]=mul(skin[0],mul(shift(travel),pose(anchor,.36f*flex)));
        }
        expression(clock,pitch,breath,focus);
        constexpr V roots[]={{.042f,.338f,1.354f},{.208f,.265f,1.31f},{-.208f,.265f,1.31f},
                             {.367f,.060f,1.252f},{-.367f,.060f,1.252f},{0,-.313f,1.18f}};
        for(int i=0;i<6;++i){
            float wave=.029f*amount*std::sin(2*a-.42f*i)+.009f*breath;
            skin[38+i]=mul(skin[4],pose(headPoint(roots[i]),wave,.005f*yawSpeed-.016f*sway));
        }
    }
public:
    std::array<simd_float4x4,jointCount> skin{};
    V leftFoot=restFoot(-1),rightFoot=restFoot(1);
    Rig(){skin.fill(matrix_identity_float4x4);stand();}

    void update(const Motion& m){
        double dt=m.time-previous.time;
        double dx=m.x-previous.x,dy=m.y-previous.y,dz=m.z-previous.z;
        double yaw=std::remainder(m.yaw-previous.yaw,2.*M_PI);
        bool jump=!primed||m.reset||dt<0||dt>.25||std::abs(yaw)>1.45||
                  (!m.carried && (std::hypot(dx,dy)>.055+dt*5.95 || std::abs(dz)>.14+dt*4.));
        if(jump){
            stand();
            floor={};
            primed=true;
        }
        if(m.slopeX || m.slopeY){
            floor=rot({float(m.slopeX),float(m.slopeY),0},float(m.yaw));
        }else if(!jump && !m.carried && std::hypot(dx,dy)>1.e-6){
            double scale=dz/(dx*dx+dy*dy);
            floor=rot({float(dx*scale),float(dy*scale),0},float(m.yaw));
        }else if(jump || m.carried)floor={};
        else floor=rot(floor,float(yaw));
        if(simd_length_squared(floor)>.36f)floor=simd_normalize(floor)*.6f;

        if(!jump && (dt>0 || dx || dy || yaw)){
            if(m.carried)dx=dy=0.;
            else {dx-=m.beltX*dt;dy-=m.beltY*dt;}
            int count=std::max(1,int(std::ceil(std::max(dt*120.-1.e-8,std::abs(yaw)*12.))));
            V d={float(dx/count),float(dy/count),0};
            for(int i=1;i<=count;++i){
                float angle=float(previous.yaw+yaw*i/count);
                advance(rot(d,angle),float(yaw/count),float((dt>0?dt:1./120.)/count),
                        !m.firstPerson && !m.carried && !m.beltX && !m.beltY);
            }
        }
        // NASA.webp's raised fist is a short idle gesture, never a locked
        // walking pose. Schedule it relative to the stop, not global time.
        float wait=std::fmod(idleSeconds,11.8f);
        float salute=smooth(.54f,1.08f,wait)*(1.f-smooth(1.83f,2.55f,wait));
        float change=damp(18,float(std::clamp(dt,0.,.25)));
        float hello=smooth(8.20f,8.72f,wait)*(1.f-smooth(9.67f,10.21f,wait));
        cheer=mix(cheer,m.firstPerson?0.f:salute,change);
        wave=mix(wave,m.firstPerson?0.f:hello,change);
        waveSwing=std::sin(tau*1.84f*(wait-8.72f));
        if(!jump)notice(m,float(dt));
        previous=m;
        compose(m);
    }
};
} // namespace kix::player
