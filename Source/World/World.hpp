#pragma once
#import "../Experience.hpp"
#include "Traffic.hpp"
#include <string>
#include <vector>

struct Pose {
    double x=0,y=0,z=0,yaw=0,pitch=0; // Blender metres, FEET. radians right/up
};
struct Spot {
    std::string key, name;
    Pose pose;
};
class World {
public:
    // Optical centre in Blender coordinates, including the eye height.
    struct Eye { double x,y,z; };
    Eye tower{500.,-150.,60.15};
    // Geographic reference in Blender coordinates. Runtime optics, paint and
    // the visitor map all follow the survey used to create the two islands.
    struct Runway { float x,y,length; };
    Runway runways[2]{};
    Eye eye() const;
private:
    struct Grid;
    std::shared_ptr<Grid> grid;
    double remaining=0;
    Pose safe;
    int track=-1, departure=0, destination=0;
    struct TrainTrip {
        Pose entry;
        double time=0, setback=0, align=0, cross=0, offset=0;
        bool manualLook=false;
    } train;
    struct ShuttleDoor {
        int stop=-1, branch=-1;
        double offset=0; // signed car displacement from the train's reference door
        int target() const {
            if(stop<0)return -1;
            if(stop>0)return 0;
            return offset ? -1 : branch+1; // main arrivals platform is exit-only
        }
    };
    ShuttleDoor shuttleDoor() const;
    void loadBus(NSDictionary* bus);
    bool clearApproach(Pose from,Pose to) const;
    struct PassengerLanding {
        Pose at,exit;
        double nx,ny; // normal away from the door into the lobby
        std::string prompt;
    };
    void loadPassengerLifts(NSArray* lifts);
    const PassengerLanding* passengerLanding() const;
    void moveTrain(double dt);
    void summon(int stop);
    struct LiftTrip {
        Pose entry;
        double parked=0, time=0, approach=0, crossing=0;
        int floor=0;
        bool manualLook=false;
    } lift;
    void moveLift(double dt);
    void finishLift(bool cancel);
    void tick(double dt,Input);
    void jump(Pose p);
    struct TowerLens {
        Eye centre{};
        double autoZoom=0,returnUntil=0;
    } lens;
    void releaseTarget();
    void aim();
    std::vector<Pose> gateViews, counterViews;
    std::vector<std::pair<int,Pose>> windows;
    bool place(double x,double y);
public:
    explicit World(NSDictionary* scene);
    std::vector<Spot> spots;
    std::vector<Pose> retailRoute,retailCross;
    bool showPlayer = false, thirdPerson = false; // Presentation only, never changes the collision capsule.
    Pose pose;
    struct Footing { double slopeX=0,slopeY=0,beltX=0,beltY=0; };
    Footing footing() const; // dz/dx, dz/dy and horizontal belt velocity in m/s
    struct Shuttle {
        // Stops are main, midway, tip. Routes are main–midway and main–tip.
        std::array<double,3> stops{};
        std::array<double,2> trainY{},platformY{},approachY{},low{},high{};
        double halfX=0,stairY=0,z=0;
        // Distances along a wing, relative to the departure car. Zero marks
        // an absent door, including both slots in departure-only scenes.
        std::array<double,2> arrivalOffsets{},arrivalLow{},arrivalHigh{};
    } rail;
    // North and south midway trains, then north and south express trains.
    double trainX[4]={},doors[4]={1,1,1,1};
    int occupiedTrain() const {return track;}
    double liftZ=0, liftDoors=0; // cabin floor in Blender metres, 0 shut .. 1 open
    double clock=0, zoom=1, framing=1;
    bool inTower() const {return pose.z>40;}
    bool nearApron() const;
    bool canZoom() const {return inTower()||nearApron();}
    bool canFrame() const {
        return showPlayer && thirdPerson && !riding() && !inLift() && !canZoom();
    }
    kix::Traffic traffic;
    int follow=-1;
    bool watch(int i,double seconds=-8.);
    bool atWindow(int gate);
    int nearestAircraft() const;
    void magnify(double factor);
    void warp(int index);
    bool warpGate(int gate);
    bool warpCounter(int index); // zero-based A1–H28, separate from gates
    void reset();
    void update(double dt,Input);
    bool valid(Pose) const; // standing on nav surface with radius clearance
    bool riding() const {return track>=0;}
    int line() const; // 0 midway, 1 wing tip, -1 outside boarding zone
    int platform() const; // -1 outside station, else stop 0..2
    int trainDestination() const; // aboard or at a boardable door, -1 otherwise
    int busDestination() const; // 0 unavailable, 1 Aeroplaza, 2 T2
    double trainOffset() const; // door's signed X offset, also retained during the ride
    bool arrivalCar() const {return trainOffset()!=0;}
    bool inLift() const {return lift.floor!=0;} // includes calling, boarding and alighting
    int liftFloor() const; // 1..4 at a usable landing, -1 elsewhere
    bool atPassengerLift() const {return passengerLanding()!=nullptr;} // direct two-stop connection
    bool callLift(int floor,bool manualLook=false);
    std::string action() const; // "" if unavailable
    void interact(); // board a train, finish a trip, or skip the free bus ride
    std::string location() const;
};
