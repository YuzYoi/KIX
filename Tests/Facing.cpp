// Standalone C++20 check. No World, graphics or player assets required.
#include "Player/Facing.hpp"
#include <array>
#include <cstdio>
#include <limits>
#include <stdexcept>

namespace {
constexpr double pi=std::numbers::pi;
void check(bool ok,const char* reason) {
    if (!ok) throw std::runtime_error(reason);
}
double difference(double a,double b) { return std::abs(std::remainder(a-b,2*pi)); }

struct Walker {
    kix::Facing facing;
    double x=761.65, y=-929.861, t=1., yaw=0.;
    explicit Walker(double camera=0.) {
        yaw=facing.update(x,y,camera,t,0,0,true,false);
        check(yaw==camera,"Wrong starting heading");
    }
    double tick(double dt,double vx,double vy,double camera=0,double bx=0,double by=0) {
        x+=vx*dt; y+=vy*dt; t+=dt;
        double h=facing.update(x,y,camera,t,bx,by,true,false);
        check(std::isfinite(h) && std::abs(h-yaw)<1.45,"Rig reset or angular discontinuity");
        check(h==facing.update(x,y,camera,t,bx,by,true,false),"Repeated frame advanced a turn");
        return yaw=h;
    }
};

using Timeline=std::array<double,30>;
Timeline straight(int hz,double direction,double speed) {
    Walker w;
    Timeline samples{};
    double previous=difference(w.yaw,direction);
    for (int i=1;i<=hz;i++) {
        double yaw=w.tick(1./hz,speed*std::sin(direction),speed*std::cos(direction));
        double error=difference(yaw,direction);
        check(error<=previous+1e-9,"Turn overshot its target");
        if (i*5>=hz) check(error<.45,"Still running backwards at 200 ms");
        if (i*2>=hz) check(error<.007,"Failed to align with motion");
        if (i%(hz/30)==0) samples[i/(hz/30)-1]=yaw;
        previous=error;
    }
    double rest=w.yaw;
    for (int i=0;i<2*hz;i++)
        check(w.tick(1./hz,0,0,5.*pi*i/hz)==rest,"Orbit moved a planted body");
    return samples;
}

void moving(int hz) {
    double dt=1./hz;
    Walker wrap(pi-.015);
    for (int i=0;i<hz;i++) wrap.tick(dt,-.015,-1.);
    check(wrap.yaw>pi && wrap.yaw<pi+.016,"Took the long way across pi");

    Walker arc;
    for (int i=0;i<8*hz;i++) {
        double target=1.2*i*dt;
        arc.tick(dt,1.4*std::sin(target),1.4*std::cos(target),-target);
        check(difference(arc.yaw,target)<.16,"Fell behind continuous steering");
    }
    Walker tap;
    for (int i=0;i<hz/15;i++) tap.tick(dt,0,-5.4);
    double release=tap.yaw;
    for (int i=0;i<hz/5;i++) tap.tick(dt,0,0,pi);
    check(tap.yaw>release && tap.yaw-release<.46,"Excessive or missing stop inertia");
    double rest=tap.yaw;
    for (int i=0;i<hz;i++)
        check(tap.tick(dt,.001*std::sin(i),.001*std::cos(i),-pi*i*dt)==rest,
              "Submillimetre drift caused idle foot shuffling");

    Walker belt(.34);
    // Start/end frames straddle a moving walkway. No self-propelled travel.
    belt.tick(dt,.24,-.32,0,.6,-.8);
    for (int i=0;i<2*hz;i++)
        check(belt.tick(dt,.6,-.8,dt*i,.6,-.8)==.34,"Belt turned a stationary passenger");
    check(belt.tick(dt,.18,-.24)==.34,"Exit from belt caused a phantom step");
    for (int i=0;i<hz;i++) belt.tick(dt,-.8,-.8,0,.6,-.8);
    check(difference(belt.yaw,-pi/2)<.001,"Travel relative to belt is wrong");
}

void discontinuities() {
    Walker w;
    w.tick(1./60.,0,-1.4);
    check(w.facing.update(w.x,w.y,1.,w.t,0,0,true,false)==w.yaw,"Paused drag moved the body");
    check(w.facing.update(w.x,w.y,2.,w.t,0,0,false,false)==2.,"First-person camera changed");
    check(w.facing.update(w.x,w.y,-1.,w.t,0,0,true,false)==-1.,"Stale yaw on enabling");
    check(w.facing.update(83,2,1.2,w.t+.01,0,0,true,false)==1.2,"Teleport was interpolated");
    check(w.facing.update(83,2,.2,w.t+.02,0,0,true,true)==.2,"Manual reset lost");
    check(w.facing.update(83,2,.3,w.t,0,0,true,false)==.3,"Clock rewind not rebased");
    check(w.facing.update(83,2,.5,w.t+1.,0,0,true,false)==.5,"Suspend gap not rebased");
    Walker slow;
    for (int i=0;i<20;i++) slow.tick(.08,0,(i/3)%2?5.4:-5.4);
    constexpr double bad=std::numeric_limits<double>::quiet_NaN();
    check(w.facing.update(bad,2,.4,2.,0,0,true,false)==.4,"Invalid location propagated");
    check(w.facing.update(83,2,.6,2.,0,0,true,false)==.6,"Invalid sample poisoned history");
    check(w.facing.update(83,2,.7,2.,0,bad,true,false)==.7,"Invalid belt propagated");
    check(std::isfinite(w.facing.update(83,2,bad,2.,0,0,true,false)),"Invalid angle propagated");
}

void reversals() {
    Walker w;
    for (int i=0;i<12000;i++) {
        double dt=1./(30*(1<<(i%3))), direction=(i/9)%2?1.:-1.;
        w.tick(dt,0.0001*std::sin(37.*i),5.4*direction,std::sin(.17*i)*pi);
    }
    for (int i=0;i<90;i++) w.tick(1./60.,0,-1.4);
    check(difference(w.yaw,pi)<.001,"Failed to recover after repeated reversals");
}

void lens(){
    constexpr double deg=pi/180.,depth=.18;
    for(int h=-365;h<365;h+=5)for(int a=-180;a<=180;a+=5)for(int b=-42;b<=42;b+=5){
        double x=2*std::sin(a*deg),y=2*std::cos(a*deg)+depth;
        double sn=std::sin(h*deg),cs=std::cos(h*deg);
        auto p=kix::Facing::lens(h*deg,x*cs+y*sn,y*cs-x*sn,2*std::tan(b*deg),depth);
        bool visible=std::abs(a)<29 && std::abs(b)<24;
        check(visible==p.visible,"Gaze target behind or outside front arc");
        if(visible)check(std::abs(p.yaw-a*deg)+std::abs(p.pitch-b*deg)<1e-10,"Reflected gaze target");
    }
    for(double t:{0.,-.5,.38,std::numeric_limits<double>::infinity(),std::numeric_limits<double>::quiet_NaN()})
        check(!kix::Facing::lens(0,0,t,0,depth).visible,"Invalid target accepted");
}
} // namespace
int main() {
    try {
        discontinuities();
        reversals();
        lens();
        double worst=0;
        for (int hz:{30,60,120}) moving(hz);
        for (double speed:{1.4,2.1,3.6,5.4}) for (double target:{0.,-pi/2,pi/2,pi/4,-3*pi/4,pi}) {
            auto reference=straight(120,target,speed);
            for (int hz:{30,60}) {
                auto candidate=straight(hz,target,speed);
                for (size_t i=0;i<candidate.size();i++)
                    worst=std::max(worst,difference(reference[i],candidate[i]));
            }
        }
        check(worst<.001,"Frame-rate dependent turn");
        std::printf("Facing: 30/60/120 Hz, orbit, reverse, steering, stop, belt and resets passed. Peak difference %.6f degrees\n",worst*180/pi);
    } catch (const std::exception& e) {
        std::fprintf(stderr,"Facing: %s\n",e.what());
        return 1;
    }
}
