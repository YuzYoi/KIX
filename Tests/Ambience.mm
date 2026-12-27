// Standalone regression. Link with World.mm, Foundation and AVFAudio. Include
// the implementation to exercise its queue with an injected, silent device.
// Never request playback on the system output, even if offline setup fails.
#import "Audio/Ambience.mm"
#include <chrono>
#include <cstdio>
#include <pthread.h>
#include <thread>

namespace {
using Clock=std::chrono::steady_clock;
void check(bool ok,const char* why){if(!ok)throw std::runtime_error(why);}
template<class Condition>
void until(Condition done,const char* why){
    auto deadline=Clock::now()+std::chrono::seconds(6);
    while(!done()){
        check(Clock::now()<deadline,why);
        std::this_thread::sleep_for(std::chrono::milliseconds(1));
    }
}

// Simulate a real driver blocking inside a synchronous start/stop. Only the
// caller can lift a gate, so any synchronous wait on the caller is a failure.
struct Probe {
    dispatch_semaphore_t startGate=dispatch_semaphore_create(0),stopGate=dispatch_semaphore_create(0);
    std::atomic<int> starts{},stopping{},stopped{},bad{},busy{};
    std::atomic<bool> holdStart{},holdStop{},disconnect{},throwStop{};
    bool faults=false;
    AVAudioSourceNodeRenderBlock saved[8]{};
    Clock::time_point when[8]{};
    void wait(dispatch_semaphore_t gate){
        if(dispatch_semaphore_wait(gate,dispatch_time(DISPATCH_TIME_NOW,3*NSEC_PER_SEC)))++bad;
    }
    struct Call {
        Probe& p;
        explicit Call(Probe& probe):p(probe){
            if(++p.busy!=1 || pthread_main_np())++p.bad;
        }
        ~Call(){--p.busy;}
    };
};
struct Stub {
    std::shared_ptr<Probe> probe;
    bool attached=false;
    bool start(AVAudioSourceNodeRenderBlock block){
        Probe& p=*probe;
        Probe::Call call(p);
        if(attached)++p.bad;
        attached=true;
        int i=p.starts.load();
        if(i<8){p.saved[i]=block;p.when[i]=Clock::now();}
        ++p.starts;
        if(p.holdStart.exchange(false))p.wait(p.startGate);
        if(p.faults && i==1)@throw [NSException exceptionWithName:@"Lost device" reason:nil userInfo:nil];
        return !p.faults || i!=0;
    }
    bool running(){
        Probe& p=*probe;
        Probe::Call call(p);
        return attached && (!p.faults || p.starts!=3) && !p.disconnect.exchange(false);
    }
    void stop(){
        Probe& p=*probe;
        Probe::Call call(p);
        if(!attached)return;
        ++p.stopping;
        if(p.holdStop.exchange(false))p.wait(p.stopGate);
        attached=false;
        ++p.stopped;
        if(p.throwStop.exchange(false))@throw [NSException exceptionWithName:@"Stop" reason:nil userInfo:nil];
    }
};
using TestOutput=Playback<Stub>;

struct Stereo {
    static constexpr unsigned n=257;
    struct {UInt32 count; AudioBuffer channels[2];} data{};
    AudioTimeStamp timestamp{};
    float l[n],r[n];
    AudioBufferList* buffers(){return reinterpret_cast<AudioBufferList*>(&data);}
    Stereo(){data={2,{{1,sizeof(l),l},{1,sizeof(r),r}}};}
    bool render(AVAudioSourceNodeRenderBlock callback,bool expectSound){
        std::fill_n(l,n,1.f);
        std::fill_n(r,n,1.f);
        BOOL silent=NO;
        if(callback(&silent,&timestamp,n,buffers()) || bool(silent)==expectSound)return false;
        float peak=0;
        for(unsigned i=0;i<n;++i){
            if(!std::isfinite(l[i]+r[i]))return false;
            peak=std::max({peak,std::abs(l[i]),std::abs(r[i])});
        }
        return expectSound ? peak>0 && peak<=.25f : peak==0;
    }
};

void stalled(){
    auto p=std::make_shared<Probe>();
    auto output=std::make_unique<TestOutput>(Stub{p});
    check(output->status()==Off && !output->request(false) && !p->starts,"unexpected initial open");
    p->holdStart=true;
    output->request(true);
    until([&]{return p->starts==1;},"blocked start missing");
    check(output->status()==Connecting,"start premature");
    Stereo samples;
    check(samples.render(p->saved[0],false),"uncommitted callback audible");
    auto t=Clock::now();
    for(int i=0;i<10000;++i){
        check(!output->request(false) && output->status()==Off,"mute did not take effect");
        check(output->request(true) && output->request(true),"lost enable");
    }
    auto burst=std::chrono::duration<double,std::milli>(Clock::now()-t).count();
    check(p->starts==1 && !p->bad,"UI stalled or more than one engine started");
    dispatch_semaphore_signal(p->startGate);
    until([&]{return output->status()==Playing;},"final open did not win");
    check(p->starts==2 && p->stopped==1,"requests replayed instead of coalesced");
    output->controls().level[Air]=1.f;
    check(samples.render(p->saved[0],false),"superseded callback reactivated");
    check(samples.render(p->saved[1],true),"new voice silent");
    samples.data.channels[1].mDataByteSize--;
    BOOL hint=NO;
    check(p->saved[1](&hint,&samples.timestamp,Stereo::n,samples.buffers())!=0,"short buffer accepted");
    samples.data.channels[1].mDataByteSize++;
    std::atomic<bool> done{};
    std::atomic<unsigned> rendered{};
    std::thread render([&]{
        Stereo s;
        while(!done.load()){
            BOOL silent=NO;
            if(p->saved[1](&silent,&s.timestamp,Stereo::n,s.buffers()))++p->bad;
            ++rendered;
        }
    });
    for(unsigned i=0;i<50000;++i){
        auto& c=output->controls();
        c.level[Air]=.75f+.25f*(i&1);
        if(!(i%150)){c.strength=.8f;++c.strikes;}
    }
    while(!rendered.load())std::this_thread::yield();
    p->holdStop=true;
    t=Clock::now();
    output.reset();
    auto quit=std::chrono::duration<double,std::micro>(Clock::now()-t).count();
    done=true;
    render.join();
    until([&]{return p->stopping==2;},"destructor failed to post stop");
    check(!p->bad && p->stopped==1 && samples.render(p->saved[1],false),"closing voice was live");
    dispatch_semaphore_signal(p->stopGate);
    until([&]{return p->stopped==2;},"destructor leaked graph");
    check(samples.render(p->saved[1],false),"callback invalid after teardown");
    printf("Stalled driver: 10000 off/on pairs %.3f ms, destructor %.2f us, opens %d, stops %d\n",
           burst,quit,int(p->starts),int(p->stopped));
    std::weak_ptr<Probe> weak=p;
    p.reset();
    until([&]{return weak.expired();},"worker retained device after shutdown");
}

void cancelled(){
    auto p=std::make_shared<Probe>();
    p->holdStart=true;
    {
        TestOutput out({p});
        out.request(true);
        until([&]{return p->starts==1;},"close during open not reached");
    }
    Stereo s;
    check(!p->bad && s.render(p->saved[0],false),"destructor waited for open");
    dispatch_semaphore_signal(p->startGate);
    until([&]{return p->stopped==1;},"late successful open leaked");
    check(s.render(p->saved[0],false) && p->starts==1 && !p->bad,"late start survived close");
    p->faults=true;
    {
        TestOutput out({p});
        out.request(true);
        until([&]{return out.status()==Retrying;},"expected retry");
        out.request(false);
        check(out.status()==Off,"retry not cancelled");
    }
    std::this_thread::sleep_for(std::chrono::milliseconds(340));
    check(p->starts==2 && p->stopped==2 && !p->bad,"cancelled retry reopened device");
}

void resume(){
    auto p=std::make_shared<Probe>();
    TestOutput out({p});
    out.request(true);
    until([&]{return out.status()==Playing;},"no initial audio before pause");
    p->holdStop=true;
    out.request(false);
    until([&]{return p->stopping==1;},"driver did not pause");
    out.request(true);
    Stereo s;
    check(!p->bad && p->starts==1 && out.status()==Connecting && s.render(p->saved[0],false),
          "resume overlapped the stalled stop");
    dispatch_semaphore_signal(p->stopGate);
    until([&]{return out.status()==Playing;},"resume after delayed pause");
    out.controls().level[Air]=.9f;
    check(s.render(p->saved[0],false) && s.render(p->saved[1],true),"retired source replayed after resume");
    for(int i=0;i<64;++i){
        out.request(false);
        out.request(true);
        until([&]{return out.status()==Playing;},"rapid focus change lost");
    }
    out.request(false);
    until([&]{return p->stopped==66;},"focus change leaked graph");
    check(p->starts==66 && !p->bad,"focus change reentered backend");
    printf("Focus: resumed during a blocked stop and completed 64 further pause/resume cycles\n");
}

void recovery(){
    auto p=std::make_shared<Probe>();
    p->faults=true;
    p->throwStop=true;
    TestOutput out({p});
    out.request(true);
    until([&]{return out.status()==Retrying;},"unavailable device was not reported");
    until([&]{return out.status()==Playing;},"failed to recover from open failures");
    check(p->starts==4 && p->stopped==3 && !p->bad,"open failure teardown");
    for(int i=1;i<=3;++i)
        check(p->when[i]-p->when[i-1]>=std::chrono::milliseconds(240<<(i-1)),"unbounded retry");
    Stereo s;
    out.controls().level[Air]=1.f;
    for(int i=0;i<3;++i)check(s.render(p->saved[i],false),"failed node was audible");
    check(s.render(p->saved[3],true),"recovered engine silent");
    p->disconnect=true;
    until([&]{return p->starts==5 && out.status()==Playing;},"device loss not recovered");
    check(s.render(p->saved[3],false) && s.render(p->saved[4],true),"replacement node lost isolation");
    out.request(false);
    until([&]{return p->stopped==5;},"failed to retire final node");
    check(!p->bad && s.render(p->saved[4],false),"device touched by wrong thread or stale render");
    printf("Recovery: missing device, start exception, stop exception, stopped graph, route loss passed\n");
}

// Test each cooked destination plus fixed acoustic probes. The latter also
// cover upcoming destinations when testing a scene cooked before these rooms.
void regions(NSDictionary* scene){
    World world(scene);
    Listener listener(scene);
    struct Reading {Levels target; double rms;};
    double quiet=1,loud=0,peak=0;
    auto read=[&](Pose p){
        Mixer voice;
        Controls controls;
        world.pose=p;
        listener.previous=-1;
        listener.sample(world,1./60,controls);
        Reading result{};
        for(int j=0;j<count;++j){
            float v=result.target[j]=controls.level[j];
            if(!std::isfinite(v) || v<(j==Pan?-1.f:0.f) || v>1.05f){
                fprintf(stderr,"Channel %d = %.4f at (%.2f,%.2f,%.2f)\n",j,v,p.x,p.y,p.z);
                throw std::runtime_error("invalid acoustic target");
            }
        }
        constexpr int n=256;
        float l[n],r[n];
        for(int j=0;j<64;++j){
            voice.render(controls,l,r,n);
            for(int i=0;i<n;++i){
                if(j>=32)result.rms+=l[i]*l[i]+r[i]*r[i];
                peak=std::max({peak,std::abs(double(l[i])),std::abs(double(r[i]))});
            }
        }
        check(!voice.received,"step on teleport");
        result.rms=std::sqrt(result.rms/(2*n*32));
        check(std::isfinite(result.rms) && result.rms>.0004 && result.rms<.008,"idle level");
        quiet=std::min(quiet,result.rms);
        loud=std::max(loud,result.rms);
        return result;
    };
    for(const Spot& spot:world.spots)read(spot.pose);
    auto inside=read({790,-975,-18.6}),curb=read({741,-969,-18.6}),outside=read({877,-960,-18.6});
    check(outside.rms>curb.rms && curb.rms>inside.rms &&
          outside.target[Room]<inside.target[Room],"T2 exposure");
    check(read({443,-1030,-18.6}).target[Apron]>.9f && read({545,-1086,-18.6}).target[Apron]>.9f,
          "T2 outdoor boarding paths");
    check(read({0,98,-4.8}).target[Apron]>.7f && read({0,98,-4.8}).target[Cabin]==0,
          "international arrivals treated as train platform");
    check(read({432,90,-4.8}).target[Cabin]>.3f,"missing shuttle platform");
    check(read({422,46,-11.7}).target[Apron]>.6f,"domestic apron");
    check(read({0,20,-18.6}).target[Room]<read({0,20,0}).target[Room],"baggage room echo");
    check(read({-13.5,-68.46,-12.78}).target[Lift]<.1f,"stair generated a motor");
    check(read({500,-150,60.15}).target[Apron]>.2f,"observation deck");
    check(peak<.05,"idle peak");
    printf("Sound fields: %zu destinations, idle RMS %.6f..%.6f, peak %.5f, T2 hall / curb / apron %.6f / %.6f / %.6f\n",
           world.spots.size(),quiet,loud,peak,inside.rms,curb.rms,outside.rms);

    NSArray* lift=scene[@"lift"],*lobby=scene[@"liftLobby"];
    if(lift && lobby){
        world.pose={[lift[0] doubleValue],[lobby[0] doubleValue],[lift[2] doubleValue]};
        check(world.callLift(4),"lift call");
        Controls c;
        float doors=0,drive=0;
        for(int i=0;i<1800 && world.inLift();++i){
            double z=world.pose.z;
            unsigned steps=c.strikes;
            world.update(1./60,{});
            listener.sample(world,1./60,c);
            doors=std::max(doors,c.level[Door].load());
            drive=std::max(drive,c.level[Traction].load());
            if(z!=world.pose.z)check(c.strikes==steps,"footfall during vertical travel");
        }
        check(!world.inLift() && doors>.96f && drive>.9f && c.level[Traction]==0,"lift envelopes");
    }
}

void arrivalRides(NSDictionary* scene){
    World initial(scene);
    auto& r=initial.rail;
    unsigned rides=0,total=0;
    for(double offset:r.arrivalOffsets)if(offset)
        for(int side:{-1,1})for(int branch:{0,1}){
            World w=initial;
            Listener listener(scene);
            Controls c;
            w.pose={side*(r.stops[branch+1]+offset),r.platformY[branch],r.z};
            w.interact();
            check(w.riding() && w.arrivalCar(),"arrival car unavailable");
            float drive=0,door=0;
            for(int i=0;i<90*120 && w.riding();++i){
                w.update(1./120,{});
                listener.sample(w,1./120,c);
                if(i<60)check(c.level[Traction]==0,"boarding triggered train motor");
                drive=std::max(drive,c.level[Traction].load());
                door=std::max(door,c.level[Door].load());
                ++total;
            }
            check(!w.riding() && !c.strikes && drive>.99f && door>.99f && c.level[Traction]==0,
                  "arrival train envelopes");
            ++rides;
        }
    if(rides)printf("Arrival trains: %u runs, %u ticks, no false steps or boarding traction\n",rides,total);
}

void floors(NSDictionary* scene){
    World w(scene);
    // Use a translated patch to exercise all three renderer-to-world axes.
    Listener listener(@{@"surfaces":@[@{@"name":@"lounge.floor.carpet",@"lo":@[@1,@0,@(-7)],
                        @"hi":@[@6,@0,@(-1)],@"instances":@[@[@10,@(-4.8),@(-70),@150]]}]});
    auto read=[&](Pose p){
        w.pose=p;
        Controls c;
        listener.sample(w,1./60,c);
        return c.level[Carpet].load();
    };
    check(read({13,73,-4.8})==1 && read({11,73,-4.8})==.5f &&
          read({13,73,-11.7})==0 && read({13,79,-4.8})==0,"carpet level or interpolation");
    auto foot=[&](float carpet){
        Controls c;
        Mixer voice;
        c.level[Carpet]=carpet;
        float l[256],r[256];
        for(int i=0;i<50;++i)voice.render(c,l,r,256);
        c.strength=1;
        c.strikes=1;
        double energy=0;
        for(int i=0;i<30;++i){
            voice.render(c,l,r,256);
            for(int j=0;j<256;++j)energy+=l[j]*l[j]+r[j]*r[j];
        }
        return energy;
    };
    double ratio=std::sqrt(foot(1)/foot(0));
    check(ratio>.3 && ratio<.82,"soft floor footstep gain");
    printf("Carpet: matched stride RMS %.3f relative to hard floor\n",ratio);
}

void manual(){
    // Activate offline mode before touching any nodes. Only connect() is used,
    // guarded by the mode check. Device::start() opens hardware and is unused.
    std::weak_ptr<Controls> life;
    @autoreleasepool {
        Device engine;
        engine.graph=[AVAudioEngine new];
        auto format=[[AVAudioFormat alloc] initStandardFormatWithSampleRate:44100 channels:2];
        NSError* err=nil;
        const unsigned n=512;
        check([engine.graph enableManualRenderingMode:AVAudioEngineManualRenderingModeOffline
              format:format maximumFrameCount:n error:&err] && engine.graph.isInManualRenderingMode &&
              engine.graph.manualRenderingMode==AVAudioEngineManualRenderingModeOffline,"offline unavailable");
        auto controls=std::make_shared<Controls>();
        life=controls;
        controls->ticket=Playing;
        controls->level[Air]=.84f;
        check(engine.connect(source(controls,Playing)) && engine.graph.isInManualRenderingMode,"offline graph");
        auto buffer=[[AVAudioPCMBuffer alloc] initWithPCMFormat:format frameCapacity:n];
        for(int block=0;block<75;++block){
            if(block==40)controls->ticket=Off;
            check([engine.graph renderOffline:n toBuffer:buffer error:&err]==AVAudioEngineManualRenderingStatusSuccess &&
                  buffer.frameLength==n,"offline render failed");
            double sum=0;
            for(int c=0;c<2;++c)for(unsigned i=0;i<n;++i)sum+=std::abs(buffer.floatChannelData[c][i]);
            if(block>6 && block<40)check(sum>0 && std::isfinite(sum),"offline output muted");
            if(block>41)check(sum==0,"offline output persisted after mute");
        }
        controls.reset();
        check(!life.expired(),"render block lost controls too early");
        engine.stop();
    }
    check(life.expired(),"source retained graph after offline stop");
    printf("AVAudioSourceNode: 48000 to 44100 Hz offline, 38400 stereo frames, mute and release passed\n");
}
}

int main(int argc,char** argv){
    @autoreleasepool {
        try {
            check(argc==2 || argc==3,"expected KIX.json [shuttle-test.json]");
            NSData* bytes=[NSData dataWithContentsOfFile:@(argv[1])];
            NSDictionary* scene=bytes?[NSJSONSerialization JSONObjectWithData:bytes options:0 error:nullptr]:nil;
            check(scene,"missing scene");
            Ambience idle(scene);
            check(!idle.ready() && !idle.failed() && !idle.enabled(false),"startup not silent");
            ambienceTests(scene);
            regions(scene);
            floors(scene);
            arrivalRides(scene);
            if(argc==3){
                NSData* fixture=[NSData dataWithContentsOfFile:@(argv[2])];
                check(fixture,"missing arrival fixture");
                arrivalRides([NSJSONSerialization JSONObjectWithData:fixture options:0 error:nullptr]);
            }
            manual();
            stalled();
            cancelled();
            resume();
            recovery();
            return 0;
        }catch(const std::exception& error){
            fprintf(stderr,"Ambience: %s\n",error.what());
            return 1;
        }
    }
}
