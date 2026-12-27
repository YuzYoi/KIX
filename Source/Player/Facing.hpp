#pragma once
#include <algorithm>
#include <cmath>
#include <numbers>

namespace kix {
// Motion uses Blender metres and yaw clockwise from +Y. Only the player rig
// consumes this angle. A stationary visitor can orbit the camera freely.
class Facing {
    double lastX=0, lastY=0, lastTime=0, lastBx=0, lastBy=0;
    double yaw=0, rate=0;
    bool ready=false;
public:
    struct Sight { double yaw=0., pitch=0.; bool visible=false; };
    // Offset from the centre of the eyes to the lens, in Blender axes.
    // Rejection keeps the head facing forward as the boom folds in or
    // crosses the back of the character. No wraparound at world north.
    static Sight lens(double heading,double dx,double dy,double dz,double eyeForward){
        const double sn=std::sin(heading),cs=std::cos(heading);
        const double along=dx*sn+dy*cs-eyeForward,side=dx*cs-dy*sn;
        if(!(along>.45) || !std::isfinite(along+side+dz))return {};
        constexpr double deg=std::numbers::pi/180.;
        const double angle=std::atan2(side,along), elevation=std::atan2(dz,std::hypot(along,side));
        if(std::abs(angle)>29.*deg || std::abs(elevation)>24.*deg)return {};
        return {angle,elevation,true};
    }

    double update(double x,double y,double cameraYaw,double clock,
                  double beltX,double beltY,bool active,bool reset) {
        if (!active || !std::isfinite(x) || !std::isfinite(y) || !std::isfinite(clock) ||
            !std::isfinite(beltX) || !std::isfinite(beltY) || !std::isfinite(cameraYaw)) {
            ready=false;
            return std::isfinite(cameraYaw)?cameraYaw:0.;
        }
        const double dt=clock-lastTime, dx=x-lastX, dy=y-lastY;
        if (!reset && ready && dt==0 && dx==0 && dy==0) return yaw;
        const bool jump=!ready || reset || dt<=0 || dt>.25 || std::hypot(dx,dy)>.055+5.95*dt;
        const double bx=lastBx-beltX, by=lastBy-beltY;
        lastX=x; lastY=y; lastTime=clock; lastBx=beltX; lastBy=beltY;
        ready=true;
        if (jump) { rate=0; yaw=cameraYaw; return yaw; }

        double vx=dx/dt-beltX, vy=dy/dt-beltY;
        // One display frame can straddle the end of a moving walkway.
        // Discount the part explained by either belt, including a partial tick.
        if (double b2=bx*bx+by*by; b2>1e-12) {
            double part=std::clamp((vx*bx+vy*by)/b2,0.,1.);
            vx-=part*bx; vy-=part*by;
        }
        const double speed=std::hypot(vx,vy);
        if (speed<.035) {
            // Brake instead of completing a long turn after a short key tap.
            // Reach exactly zero so the foot solver can plant both shoes.
            double coast=rate*std::exp(-52.*dt);
            yaw+=(rate-coast)/52.;
            rate=std::abs(coast)<.025?0.:coast;
            return yaw;
        }

        constexpr double pi=std::numbers::pi;
        double error=std::remainder(std::atan2(vx,vy)-yaw,2.*pi);
        if (std::abs(error)>pi-.002) error=std::copysign(pi,rate==0?1.:rate);
        if (error*rate<0.) rate=0;
        // Exact critically damped turn. Keep the angle continuous at ±pi
        // and below the rig's discontinuity threshold even on a slow frame.
        double omega=16.+std::min(4.,speed);
        double decay=std::exp(-omega*dt), step=(omega*error-rate)*dt;
        double remaining=(error+step)*decay;
        rate=(rate+omega*step)*decay;
        if (remaining*error<=0. || std::abs(remaining)<.001) remaining=rate=0;
        yaw+=std::clamp(error-remaining,-1.38,1.38);
        return yaw;
    }
};
} // namespace kix
