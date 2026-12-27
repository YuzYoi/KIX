#pragma once
#import "World.hpp"

// The public tour and the frame pacing test drive the same controller as WASD.
// Times control the gaze and pauses, never the player's position.
class Walkthrough {
    struct Way {
        double x,y,speed,yaw,pitch;
        double hold=0;
        bool train=false;
    };
    std::vector<Way> route;
    size_t index=0;
    double pause=0, stalled=0, previous=1e9, ridingTime=0;
    bool started=false;
public:
    bool running=false, failed=false;
    void begin(World&);
    void stop(){running=false;}
    void advance(World&,double dt);
};
void testWalkthrough(NSDictionary*);
