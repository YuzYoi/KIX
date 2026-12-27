#pragma once
#include <algorithm>
#include <array>
#include <cmath>
#include <numbers>
#include <string_view>

namespace kix {
// Time-based replay of six illustrative movements. Only the identities and
// aircraft dimensions are archival. The path and timing are authored for KIX.
struct Traffic {
    static constexpr double pi=std::numbers::pi;
    static constexpr double rad=pi/180, ground=-18.75, taxi=9., radius=50.;
    // Site metres relative to T1. The right-angle returns are measured in
    // the same frame as the two pavement meshes in control._taxi_plan.
    static constexpr double runwayA=652.,runwayB=-1652.,parallelA=452.,parallelB=-1452.;
    static constexpr double linkA=-1077.,linkB=2665.,rollA=linkA+radius,rollB=linkB-radius;
    static constexpr double touchdown=-511.;
    static constexpr double spacing(bool arrival){
        return arrival?parallelB-runwayB:runwayA-parallelA;
    }
    static constexpr double separation=204., loop=3*separation;
    static constexpr std::array<std::string_view,6> flights={"HO1620","ZE916","CX565","LJ251","JL894","VN334"};
    static constexpr std::array<std::string_view,4> parts={"body","gearN","gearL","gearR"};
    static constexpr size_t count=flights.size(),slots=count*parts.size();
    static constexpr bool landing(int i){return i>=3;}
    struct Jet {
        double length,span,main,wheelbase,track,wheel,rear,maxPitch;
        bool wide() const {return span>45.;}
    };
    struct Motion {
        // Position of the main gear pivot. Blender metres. Horizontal heading
        // counterclockwise from +X. Positive pitch raises the aircraft nose.
        double x=0,y=0,z=ground,heading=0,pitch=0,retract=0,speed=taxi;
        double agl=0,phase=0,opacity=0;
        bool visible=false;
    };
    std::array<Jet,count> jets{};
    bool ready=false;
    double offset=0;
    static double ease(double u){
        u=std::clamp(u,0.,1.);
        return u*u*(3.-2.*u);
    }
    // Integral of a smooth ramp from zero climb to a steady gradient.
    static double climb(double distance,double blend){
        double u=std::clamp(distance/blend,0.,1.);
        return std::max(distance-blend,0.) + blend*u*u*u*(1.-.5*u);
    }
    static constexpr double firstPhase(int i){return landing(i)?-155.:-440.;}
    static double phase(int i,double time){
        // The cycle cut is entirely outside the visible part of both paths.
        const double begin=firstPhase(i);
        double t=time-(i%3)*separation-(landing(i)?77.:3.)-begin;
        return t-std::floor(t/loop)*loop+begin;
    }
    static constexpr double turnLength(bool arrival){
        return radius*pi+spacing(arrival)-2*radius;
    }
    // Two constant-radius quadrants joined by a straight segment. For runway
    // A, evaluate the same construction backwards from the start of the roll.
    static void taxiway(Motion& m,double d,bool arrival){
        const double s=arrival?1.:-1.,x=arrival?rollB:rollA,y=arrival?runwayB:runwayA;
        const double arc=radius*pi*.5,gap=spacing(arrival)-2*radius;
        const double a=std::min(d/radius,pi*.5)+std::clamp((d-arc-gap)/radius,0.,pi*.5);
        m.heading=a;
        m.x=x+s*(radius*std::sin(a)-std::max(0.,d-turnLength(arrival)));
        m.y=y+s*(radius*(1.-std::cos(a))+std::clamp(d-arc,0.,gap));
        // The taxi route terminates at the edge of the modelled service area.
        // Ease traffic into the loop over the last ten seconds of track.
        double remaining=arrival?m.x+180.:2070.-m.x;
        m.opacity=ease(remaining/(10.*taxi));
        m.visible=remaining>0.;
    }
    static double startRoll(const Jet& jet){
        return jet.wide()?-36.:-32.;
    }
    static double endRoll(const Jet& jet){
        return 2.*(rollB-touchdown)/((jet.wide()?74.:70.)+taxi);
    }
    static Motion at(const Jet& j,bool arrive,double t){
        Motion m;
        m.phase=t;
        if(!arrive){
            const double start=startRoll(j),v=j.wide()?78.:73.;
            if(t<start){taxiway(m,(start-t)*taxi,false);return m;}
            double air=std::max(t,0.),u=std::min(t,0.)-start;
            double a=(v-taxi)/(-start);
            // Reduce acceleration continuously after leaving the surface.
            double dx=(v+22.)*air-22.*12.*(-std::expm1(-air/12.));
            m.speed=taxi+a*u+22.*(-std::expm1(-air/12.));
            m.x=rollA+taxi*u+.5*a*u*u+dx;
            m.y=runwayA;
            m.agl=climb(dx,256.)*(j.wide()?.146:.164);
            m.pitch=j.maxPitch*ease((t+4.)/4.)+(13.*rad-j.maxPitch)*ease(air/4.5)-3.*rad*ease((air-11.)/10.);
            m.retract=ease((air-2.2)/6.5);
            m.opacity=ease((12400.-m.x)/2400.);
            m.visible=m.x<12400.;
        }else{
            double end=endRoll(j),v=j.wide()?74.:70.;
            if(t>end){taxiway(m,(t-end)*taxi,true);return m;}
            double u=std::max(t,0.),a=(taxi-v)/end;
            m.x=touchdown+v*t+.5*a*u*u;
            m.speed=v+a*u;
            m.y=runwayB;
            m.agl=climb(std::max(0.,-v*t),132.)*.05241;
            m.pitch=(2.25+2.65*ease((t+4.)/3.8))*rad*(1.-ease(t/4.3));
            m.opacity=ease((m.x+10800.)/2200.);
            m.visible=m.x> -10800.;
        }
        // Pivot about the last pair of tires. The contact patch stays on the
        // runway while rotating and during the nose wheel's return to ground.
        m.z+=m.agl+(j.rear*std::sin(m.pitch)+j.wheel*(1.-std::cos(m.pitch)))*(1.-m.retract);
        return m;
    }
    Motion sample(int i,double clock) const {
        if(!ready||i<0||size_t(i)>=count||!std::isfinite(clock))return {};
        return at(jets[i],landing(i),phase(i,clock+offset));
    }
    void cue(int i,double clock,double t){
        offset=t-phase(i,clock);
    }
};
} // namespace kix
