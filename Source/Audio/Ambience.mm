#import "Ambience.hpp"
#import "World/World.hpp"
#import <AVFAudio/AVFAudio.h>
#include <algorithm>
#include <array>
#include <atomic>
#include <cmath>
#include <stdexcept>
#include <utility>
#include <vector>

namespace {
constexpr int rate=48000;
enum Channel { Air, Apron, Lift, Pan, Cabin, Traction, Door, Room, Carpet, count };
using Levels = std::array<float,count>;
static_assert(std::atomic<float>::is_always_lock_free &&
              std::atomic<unsigned>::is_always_lock_free &&
              std::atomic<uint64_t>::is_always_lock_free);

// Main thread publishes envelope targets, never individual samples. A strike is
// posted only when measured foot travel exceeds the current stride length.
struct Controls {
    std::atomic<float> level[count]{};
    std::atomic<float> strength{};
    std::atomic<unsigned> strikes{};
    std::atomic<uint64_t> ticket{};
};

float ease(double x) {
    float f=std::clamp(float(x),0.f,1.f);
    return f*f*(3-2*f);
}

struct RampLine {
    double x, y, z, ux, uy, rise, length, width, speed;
};

struct Listener {
    std::vector<RampLine> ramps;
    struct SoftFloor {double x0,x1,y0,y1,z;};
    std::vector<SoftFloor> carpets;
    Pose last{};
    double previous=-1, remaining=.24, lastTrainX=0;
    bool seated=false;
    explicit Listener(NSDictionary* scene) {
        for(NSArray* a in scene[@"ramp"]){
            double x=[a[0] doubleValue],y=[a[1] doubleValue],z=[a[2] doubleValue];
            double dx=[a[3] doubleValue]-x,dy=[a[4] doubleValue]-y,len=std::hypot(dx,dy);
            // Ordinary stairs share the ramp schema but have no drive motor.
            double speed=[a[7] doubleValue];
            if(len>0 && speed!=0)ramps.push_back({x,y,z,dx/len,dy/len,([a[5] doubleValue]-z)/len,
                                                  len,[a[6] doubleValue],speed});
        }
        // The carpet batches are in renderer coordinates (X, Z, -Y).
        // Their bounds approximate the softer acoustic zones without opening
        // the mesh or doing any Objective-C work on the real-time thread.
        for(NSDictionary* surface in scene[@"surfaces"]){
            if(![surface[@"name"] containsString:@".floor.carpet"])continue;
            NSArray* lo=surface[@"lo"],*hi=surface[@"hi"];
            if(lo.count<3 || hi.count<3 || [hi[1] doubleValue]-[lo[1] doubleValue]>.3)continue;
            for(NSArray* pos in surface[@"instances"]){
                if(pos.count<3)continue;
                double x=[pos[0] doubleValue],z=[pos[1] doubleValue],y=-[pos[2] doubleValue];
                carpets.push_back({x+[lo[0] doubleValue],x+[hi[0] doubleValue],
                                   y-[hi[2] doubleValue],y-[lo[2] doubleValue],z+[hi[1] doubleValue]});
            }
        }
    }
    void sample(const World& world,double dt, Controls& controls) {
        const Pose& p=world.pose;
        const double elapsed=world.clock-previous;
        const bool ride=world.riding();
        double dx=p.x-last.x,dy=p.y-last.y;
        const double travel=std::hypot(dx,dy);
        bool fresh=previous<0 || elapsed<0 || elapsed>.1 || dt>.15 || ride!=seated ||
                   travel>elapsed*8.6+.003 || std::abs(last.z-p.z)>.35;
        Levels t{};
        // Fade between hard enclosed surfaces, open concourses and the
        // muffled apron outside the glass. The track sits above the shops.
        float window=ease((p.y-91)/18);
        float tip=ease((std::abs(p.x)-397)/14)*ease((p.y-82)/6);
        window=std::max(window,tip*(1.f-ease((p.y-88.)/9.)));
        float bridge=ease((p.y+88)/7)*(1-ease((p.y+41)/8));
        float vaulted=ease((p.y+31)/8)*(1-ease((p.y-61)/16))*(1-ease((std::abs(p.x)-200)/80));
        float wing=ease((std::abs(p.x)-127)/10);
        float upper=1-ease(std::abs(p.z-world.rail.z)/4.);
        float platform=wing*upper*ease((p.y-79)/6)*(1-ease((p.y-97)/6));
        // Both the high international arrivals glazing and the south-facing
        // domestic gates have apron views, on different sides of the hall.
        float arrivals=(1-wing)*upper*ease((p.y-80)/18);
        float domestic=ease((p.x-290)/85)*(1-ease(std::abs(p.z+11.7)/3.))*
                       (1-ease((p.y-45)/34))*ease((p.y-30)/10);
        window=std::max({window,.81f*arrivals,.72f*domestic});
        float lower=ease((-p.z-13)/5)*ease((p.y-3)/7);
        t[Air]=ride ? .36f:.74f+.23f*vaulted+.18f*bridge+.06f*window;
        t[Room]=ride ? .16f:.42f+std::max(.56f*vaulted,.38f*window)-.30f*lower;
        t[Apron]=ride ? .18f:window*(1-platform*.76f)+bridge*.55f;
        t[Cabin]=ride?1.f:platform*.36f;
        if(world.inTower()){
            t[Air]=.55f; t[Apron]=.27f; t[Room]=.25f;
        }else if(p.y < -750){
            // T2 wraps around the bus forecourt. Outdoor boarding paths run
            // along the other three edges. Interpolate across the doorways.
            double edge=std::min({p.x-448.,872.-p.x,p.y+1080.});
            float exposed=1-ease(edge/33.);
            float curb=ease((p.x-586.)/6.)*(1-ease((p.x-748.)/6.))*ease((p.y+1024.)/8.);
            t[Air]=.79f+.20f*exposed+.12f*curb;
            t[Apron]=.07f+.84f*exposed+.35f*curb;
            t[Room]=.58f-.39f*exposed-.32f*curb;
        }
        if(!ride)for(const auto& a:carpets){
            if(std::abs(p.z-a.z)>.2)continue;
            double edge=std::min({p.x-a.x0,a.x1-p.x,p.y-a.y0,a.y1-p.y});
            t[Carpet]=std::max(t[Carpet],ease(edge+.5));
        }
        t[Room]*=1.f-.46f*t[Carpet];
        float nearest=0;
        for(auto& r:ramps) {
            double along=(p.x-r.x)*r.ux+(p.y-r.y)*r.uy;
            double d=std::clamp(along,0.,r.length);
            double sx=r.x+d*r.ux-p.x,sy=r.y+d*r.uy-p.y,sz=r.z+d*r.rise-p.z;
            double dist2=sx*sx+sy*sy+3.*sz*sz;
            float gain=1.f/(1.f+float(dist2)*.145f);
            if(gain>nearest) {
                nearest=gain;
                t[Pan]=float((sx*std::cos(p.yaw)-sy*std::sin(p.yaw))/std::sqrt(1.+dist2));
            }
        }
        t[Lift]=ride?0.f:nearest;
        if(ride) {
            int train=world.occupiedTrain();
            double door=world.doors[train];
            double moved=std::abs(world.trainX[train]-lastTrainX);
            lastTrainX=world.trainX[train];
            t[Door]=float(4*door*(1-door));
            t[Traction]=fresh?0.f:elapsed>0?float(std::min(1.,moved/elapsed*.12)):
                         controls.level[Traction].load(std::memory_order_relaxed);
        }else if(world.inLift()){
            double door=world.liftDoors;
            t[Door]=float(4*door*(1-door));
            t[Cabin]=.44f;
            t[Traction]=fresh?0.f:elapsed>0?ease(std::abs(p.z-last.z)/elapsed*.32):
                         controls.level[Traction].load(std::memory_order_relaxed);
            t[Room]*=1.f-.72f*t[Traction];
        }
        if(fresh||ride)remaining=.24;
        else if(elapsed>0) {
            // Subtract platform displacement; a stationary rider does not step.
            for(auto& r:ramps) {
                double x=last.x-r.x,y=last.y-r.y,d=x*r.ux+y*r.uy;
                if(d>=0 && d<=r.length && std::abs(last.z-r.z-d*r.rise)<.03 &&
                   std::abs(x*r.uy-y*r.ux)<=r.width*.5) {
                    dx-=r.ux*r.speed*elapsed;dy-=r.uy*r.speed*elapsed;
                    break;
                }
            }
            double moved=std::hypot(dx,dy),speed=moved/elapsed;
            if(speed<.19 || travel<1e-8) remaining=.24;
            else if((remaining-=moved)<=0) {
                float sprint=ease((speed-1.4)/4);
                remaining+=.72+.74*sprint;
                controls.strength.store((.82f+sprint*.26f)*ease(speed/.95),std::memory_order_relaxed);
                controls.strikes.fetch_add(1,std::memory_order_release);
            }
        }
        for(unsigned i=0;i<count;++i) controls.level[i].store(t[i],std::memory_order_relaxed);
        last=p;previous=world.clock;seated=ride;
    }
};

// Filtered random pressure waves and short, damped resonances. No looping
// samples. Each ear gets independent high air noise and an offset wall return.
struct Noise {
    uint32_t state;
    float next() {
        state^=state<<13;state^=state>>17;state^=state<<5;
        return (float(state>>8)*(1.f/8388608.f))-1.f;
    }
};
struct Filter {
    float z=0;
    float low(float x,float a){return z+=a*(x-z);}
};
struct Band {
    Filter lp,hp;
    float get(float x,float hi,float lo){
        float v=lp.low(x,hi);
        return v-hp.low(v,lo);
    }
};
struct Resonance {
    // Stable state-variable band pass, normalized to short transients.
    float l=0,b=0;
    float get(float x,float c,float damping){
        l+=c*b;
        b+=c*(x-l-damping*b);
        return b;
    }
};
struct Mixer {
    Noise rng{0x5a8d178d};
    Levels values{};
    Band wind[2],outside[2],rubber,rumble;
    Resonance motor,heels,traction;
    unsigned received=0,cursor=0,age=rate;
    float thud=0,scuff=0,sole=0,weight=0,bias=0,wobble=0;
    float delay[4096]{};
    // The callback owns this state exclusively. No allocation, locks, file
    // access, Objective-C messaging or queries to the simulation are needed.
    void render(const Controls& controls,float* l,float* r,unsigned n) noexcept {
        Levels target{};
        for(unsigned i=0;i<count;++i)target[i]=controls.level[i].load(std::memory_order_relaxed);
        unsigned id=controls.strikes.load(std::memory_order_acquire);
        if(id!=received){
            received=id; age=0;
            weight=controls.strength.load(std::memory_order_relaxed)*(.95f+.104f*rng.next());
            bias=(id&1) ? .145f:-.145f;
            thud=weight; scuff=.74f*weight;
        }
        for(unsigned i=0;i<n;i++){
            for(unsigned j=0;j<count;++j) values[j]+=(target[j]-values[j])*.00034f;
            float a=rng.next(),b=rng.next(),c=rng.next();
            wobble+=(a-wobble)*.00012f;
            float drone=motor.get(a,.0158f+.006f*wobble,.20f);
            float rolling=rumble.get(c,.025f,.007f);
            float drive=traction.get(b,.0105f+.044f*values[Traction],.26f);
            float train=values[Cabin]*(.017f*rolling+values[Traction]*(.032f*rolling+.012f*drive)+
                                       values[Door]*.005f*(a+b));
            float mechanism=values[Lift]*(.013f*drone+.008f*rolling);
            // Heel, short scrape and toe, with alternating stereo position.
            if(age==2350)sole=.46f*weight;
            if(age<rate)++age;
            thud*=.99855f; scuff*=.99931f; sole*=.99903f;
            float contact=heels.get(a*(thud+sole),.026f,.38f)*.32f*(1-.21f*values[Carpet])+
                          rubber.get(b,.285f,.056f)*(.064f*scuff+.062f*sole+.057f*thud)*(1-.61f*values[Carpet]);
            auto echo=[&](unsigned offset){return delay[(cursor-offset)&4095];};
            float left=echo(887)+echo(2063)*.63f;
            float right=echo(1187)+echo(2437)*.62f;
            delay[cursor]=contact+.32f*values[Room]*echo(3533);
            cursor=(cursor+1)&4095;
            float bed[2];
            for(int k=0;k<2;++k){
                float air=wind[k].get(k?a:b,.103f,.015f);
                float ext=outside[k].get(k?c:a,.036f,.005f);
                bed[k]=train+.015f*values[Air]*air+.023f*values[Apron]*ext;
            }
            float stereo=values[Pan]*.59f,wet=values[Room]*.27f;
            l[i]=std::clamp(bed[0]+mechanism*(1-stereo)+contact*(1-bias)+left*wet,-.25f,.25f);
            r[i]=std::clamp(bed[1]+mechanism*(1+stereo)+contact*(1+bias)+right*wet,-.25f,.25f);
        }
    }
};

// One generation per transition. Once muted, a late render from a retired
// engine must stay silent even if the user has already switched sound back on.
enum Phase : uint64_t { Off, Connecting, Playing, Retrying };
constexpr Phase phase(uint64_t ticket){return Phase(ticket & 3);}
constexpr uint64_t next(uint64_t ticket,Phase p){return (ticket & ~uint64_t(3))+4+p;}

AVAudioSourceNodeRenderBlock source(std::shared_ptr<Controls> controls,uint64_t playing){
    auto voice=std::make_shared<Mixer>();
    voice->received=controls->strikes.load(std::memory_order_acquire);
    return ^OSStatus(BOOL* silent,const AudioTimeStamp*,AVAudioFrameCount frames,AudioBufferList* out){
        if(!out || out->mNumberBuffers!=2 || !out->mBuffers[0].mData || !out->mBuffers[1].mData ||
           out->mBuffers[0].mNumberChannels!=1 || out->mBuffers[1].mNumberChannels!=1 ||
           out->mBuffers[0].mDataByteSize<frames*sizeof(float) ||
           out->mBuffers[1].mDataByteSize<frames*sizeof(float))
            return OSStatus(-50);
        auto l=static_cast<float*>(out->mBuffers[0].mData);
        auto r=static_cast<float*>(out->mBuffers[1].mData);
        bool mute=controls->ticket.load()!=playing;
        if(!mute){
            voice->render(*controls,l,r,frames);
            mute=controls->ticket.load()!=playing;
        }
        if(mute){
            std::fill_n(l,frames,0.f);
            std::fill_n(r,frames,0.f);
        }
        if(silent)*silent=mute;
        return OSStatus(0);
    };
}

// All AVFAudio calls, including the last release of the graph and attached
// source node, run on the serial worker. Nothing here references the World.
struct Device {
    AVAudioEngine* graph=nil;
    bool start(AVAudioSourceNodeRenderBlock render){
        graph=[AVAudioEngine new];
        return connect(render);
    }
    bool connect(AVAudioSourceNodeRenderBlock render){
        auto output=[graph.outputNode outputFormatForBus:0];
        if(!output.channelCount || !(output.sampleRate>0))return false;
        auto format=[[AVAudioFormat alloc]initStandardFormatWithSampleRate:rate channels:2];
        if(!format)return false;
        auto node=[[AVAudioSourceNode alloc]initWithFormat:format renderBlock:render];
        if(!node)return false;
        [graph attachNode:node];
        [graph connect:node to:graph.mainMixerNode format:format];
        NSError* error=nil;
        return [graph startAndReturnError:&error];
    }
    bool running()const{return graph.running;}
    void stop(){
        auto old=graph;
        graph=nil;
        [old stop];
    }
};

template<class Backend>
class Playback {
    struct Worker : std::enable_shared_from_this<Worker> {
        dispatch_queue_t queue=dispatch_queue_create("local.starry.kix.ambience",
            dispatch_queue_attr_make_with_autorelease_frequency(DISPATCH_QUEUE_SERIAL,
                                                              DISPATCH_AUTORELEASE_FREQUENCY_WORK_ITEM));
        std::shared_ptr<Controls> controls=std::make_shared<Controls>();
        std::atomic<bool> queued{false};
        Backend device;
        explicit Worker(Backend d):device(std::move(d)){}

        // Timers hold neither an engine nor its owner alive. Poll on this queue
        // so device loss can recover without tearing down AVAudioEngine from
        // inside its own configuration-change notification.
        void later(uint64_t ticket,unsigned ms,unsigned backoff){
            auto weak=this->weak_from_this();
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW,int64_t(ms)*NSEC_PER_MSEC),queue,^{
                if(auto self=weak.lock())self->apply(ticket,backoff);
            });
        }
        void stop(){
            @try {device.stop();}
            @catch(NSException*) {} // a device may disappear during teardown
        }
        void apply(uint64_t ticket,unsigned backoff=250){
            auto& current=controls->ticket;
            if(current.load()!=ticket)return;
            if(phase(ticket)==Playing){
                bool running=false;
                @try {running=device.running();}
                @catch(NSException*) {}
                if(running){later(ticket,1000,250);return;}
                auto lost=next(ticket,Retrying);
                if(!current.compare_exchange_strong(ticket,lost))return;
                ticket=lost;
            }
            stop();
            if(phase(ticket)==Off || current.load()!=ticket)return;
            const uint64_t playing=next(ticket,Playing);
            bool ok=false;
            @try {ok=device.start(source(controls,playing)) && device.running();}
            @catch(NSException*) {} // output format may change during connection
            const uint64_t result=ok?playing:next(ticket,Retrying);
            const bool accepted=current.compare_exchange_strong(ticket,result);
            if(!accepted || !ok)stop();
            if(accepted)later(result,ok?1000:backoff,ok?250:std::min(backoff*2,8000u));
        }
        void wake(){
            // At most one pending job even if the device is stalled through
            // thousands of focus, visibility or user preference changes.
            if(queued.exchange(true))return;
            auto self=this->shared_from_this();
            dispatch_async(queue,^{
                self->queued.store(false);
                auto ticket=self->controls->ticket.load();
                if(phase(ticket)==Connecting || phase(ticket)==Off)self->apply(ticket);
            });
        }
    };
    std::shared_ptr<Worker> worker;
public:
    explicit Playback(Backend device={}):worker(std::make_shared<Worker>(std::move(device))){}
    ~Playback(){request(false);}
    Playback(const Playback&)=delete;
    Playback& operator=(const Playback&)=delete;
    Controls& controls() const noexcept{return *worker->controls;}
    Phase status() const noexcept{return phase(controls().ticket.load());}
    bool request(bool on){
        auto& current=controls().ticket;
        uint64_t ticket=current.load();
        do {
            if((phase(ticket)!=Off)==on)return on;
        } while(!current.compare_exchange_weak(ticket,next(ticket,on?Connecting:Off)));
        worker->wake();
        return on;
    }
};
}

struct Ambience::Impl {
    Listener listener;
    Playback<Device> output;
    uint64_t sampled=0;
    explicit Impl(NSDictionary* scene):listener(scene){}
};

Ambience::Ambience(NSDictionary* scene):p(std::make_unique<Impl>(scene)){}
Ambience::~Ambience()=default;
bool Ambience::enabled(bool requested){
    bool on=p->output.request(requested);
    if(!on)for(auto& value:p->output.controls().level)value.store(0,std::memory_order_relaxed);
    return on;
}
bool Ambience::ready()const noexcept{return p->output.status()==Playing;}
bool Ambience::failed()const noexcept{return p->output.status()==Retrying;}

void Ambience::update(const World& world,double dt){
    auto& controls=p->output.controls();
    auto ticket=controls.ticket.load();
    if(phase(ticket)!=Playing)return;
    // A reconnect can finish between display frames. Start a new stride
    // even when no frame actually observed the disconnected state.
    if(p->sampled!=ticket){p->sampled=ticket;p->listener.previous=-1;}
    p->listener.sample(world,dt,controls);
}

void ambienceTests(NSDictionary* scene){
    auto require=[](bool ok,const char* why){if(!ok)throw std::runtime_error(why);};
    World world(scene);
    Listener listener(scene);
    Mixer voice;
    Controls controls;
    constexpr int frames=rate/60;
    float l[frames],r[frames],peak=0;
    unsigned total=0;
    auto run=[&](int n,Input in){
        double sum=0;
        for(int i=0;i<n;++i){
            world.update(1./60,in);
            listener.sample(world,1./60,controls);
            voice.render(controls,l,r,frames);
            for(int j=0;j<frames;++j){
                require(std::isfinite(l[j]+r[j]),"Non-finite audio");
                sum+=l[j]*l[j]+r[j]*r[j];
                peak=std::max({peak,std::abs(l[j]),std::abs(r[j])});
            }
        }
        total+=frames*n;
        return std::sqrt(sum/(n*frames*2));
    };
    auto warp=[&](const char* key){
        for(int i=0;i<int(world.spots.size());i++)if(world.spots[i].key==key){world.warp(i);return;}
        throw std::runtime_error("Missing audio test pose");
    };
    warp("station");
    double room=run(100,{});
    require(room>.0004 && room<.008 && !voice.received,"Idle level or phantom footfall");
    double walk=run(240,{.forward=1});
    unsigned steps=voice.received;
    require(steps>=7&&steps<=9&&walk>room,"Invalid walking cadence");
    run(240,{.forward=1,.fast=true});
    require(voice.received>=steps+13 && voice.received<=steps+16,"Invalid running cadence");
    steps=voice.received;
    warp("gate20");run(20,{});
    require(voice.values[Apron]>.2f,"No glass wall ambience");
    for(auto& ramp:listener.ramps){
        auto& r=ramp;
        double d=r.length*.5;
        world.pose={r.x+r.ux*d,r.y+r.uy*d,r.z+r.rise*d};
        run(70,{});
        require(voice.received==steps,"Footfalls on an idle conveyor, warp or escalator");
        require(voice.values[Lift]>.8f,"Missing escalator motor");
    }
    // Looking in from door D, the pair down to arrivals is to the left.
    // A half-turn swaps the nearest motor's perceived source direction.
    world.pose={-9.2,-22.5,-11.7};
    require(world.valid(world.pose),"Audio listener is outside door D");
    run(32,{});
    require(voice.values[Pan]<-.6f,"Incorrect conveyor stereo position");
    world.pose.yaw=M_PI;
    run(32,{});
    require(voice.values[Pan]>.6f && voice.received==steps,"Panning after a half turn");
    warp("shuttle");run(30,{});
    require(!world.action().empty(),"Expected shuttle platform");
    world.interact();run(30,{});
    require(world.riding() && voice.values[Traction]<.01f,"Traction while boarding a stationary train");
    run(310,{});
    double ride=run(80,{});
    require(voice.values[Traction]>.94f&&voice.received==steps&&ride>room,"In-car motion mismatch");
    world.interact();run(40,{});
    require(voice.values[Traction]<.02f&&voice.received==steps,"Motor still running after exit");
    require(peak<.245f,"Excess audio peak");
    printf("Ambience: %u stereo frames offline, RMS station %.5f walk %.5f ride %.5f, peak %.4f\n",
           total,room,walk,ride,peak);
}
