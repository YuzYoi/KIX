#pragma once
#include <algorithm>
#include <cmath>

namespace kix {
// Keyboard stick response in metres and seconds. The scene also accepts
// exact analog velocities for guided tours, conveyors and replay tests.
struct Movement {
    static constexpr double walk=2.10, jog=3.60;
    static constexpr float drag=.00086f, pad=.00078f, wheel=-.018f, vertical=.79f;
    double base=0, boost=0;
    double stride(double dt,double forward,double side,bool quick) {
        if(!forward && !side) { base=boost=0;return 0; }
        // Respond to the first step promptly, ramp Shift independently even
        // when already held. Integrate both responses over the frame.
        const auto approach=[dt](double& v,double target,double tau){
            if(v==target)return v;
            const double t=std::clamp(dt,0.,.08)/tau;
            if(t==0)return v;
            const double change=(target-v)*-std::expm1(-t);
            v+=change;
            return target-change/t;
        };
        const double scale=forward<0?.83:forward==0?.9:1.;
        return approach(base,walk*scale,.052)+approach(boost,quick?(jog-walk)*scale:0.,quick?.195:.095);
    }
};
}
