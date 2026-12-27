// Independent Metal regression. No window, application bootstrap or scene build.
// clang++ -std=c++20 -O2 -fobjc-arc -ISource Tests/Avatar.mm Source/Player/Avatar.mm \
//   -framework Foundation -framework Metal -framework ImageIO -framework CoreGraphics -o avatar-tests
// avatar-tests Shaders/Player.metal NASA.bin [--cooked DIRECTORY] [--preview DIRECTORY]
#include "AvatarLab.hpp"

namespace {
struct Metrics {
    unsigned pixels=0, shadow=0, opaque=0, changes=0;
    unsigned top=~0u,bottom=0;
    std::array<unsigned,2> shoes{},hands{};
    std::array<unsigned,2> catchlights{},green{};
    std::array<double,2> glintX{},greenX{};
    double separation(unsigned k) const {
        return glintX[k]/std::max(1u,catchlights[k])-greenX[k]/std::max(1u,green[k]);
    }
    float energy=0;
    kix::Avatar::Counts counts;
};
struct Lab : Stage {
    Metrics capture(NSString* label,Pose p,Camera camera,bool multi,bool sun=false,
                    uint8_t behind=0,bool blocked=false){
        @autoreleasepool {
            const unsigned w=camera.w,h=camera.h;
            const auto [counts,rgb,z,code,background,view,elapsed]=render(p,camera,multi,sun,behind,blocked);
            Metrics m{};
            m.counts=counts;
            if(camera.checkHeadShadow){
                // Intersect a ray from the nominal head centre with the
                // inclined floor in world coordinates, independent of yaw.
                // Sample inside the skull and beyond the penumbra.
                V sun={.51f,1.f,.32f};
                V normal={-float(p.slopeX),1.f,float(p.slopeY)};
                V side=simd_normalize(V{-sun.z,0,sun.x});
                V origin=V{float(p.x),float(p.z),-float(p.y)}-view.eye.xyz;
                V centre=-sun*(headCentre/simd_dot(sun,normal));
                auto red=[&](float distance){
                    V d=centre+distance*side;
                    d.y=.008f-normal.x*d.x-normal.z*d.z;
                    d+=origin;
                    float depth=simd_dot(d,view.forward.xyz);
                    int x=int(w*.5f*(1.f+simd_dot(d,view.right.xyz)/(depth*view.right.w)));
                    int y=int(h*.5f*(1.f-simd_dot(d,view.up.xyz)/(depth*view.up.w)));
                    check(x>=0 && y>=0 && x<int(w) && y<int(h),"Head probe outside frame");
                    size_t pos=size_t(y)*((w+63)&~63u)+x;
                    check(static_cast<const float*>(z.contents)[pos]==0,"Head probe under mesh");
                    return unpack(static_cast<const uint32_t*>(rgb.contents)[pos]).x;
                };
                for(float sign:{-1.f,1.f}){
                    float inner=red(sign*.165f),outer=red(sign*.345f);
                    check(inner<.230f && outer>.239f,"Incorrect head projection or penumbra");
                }
            }
            std::vector<uint8_t> bytes;
            if(output)bytes.reserve(w*h*4);
            for(unsigned j=0;j<h;++j)for(unsigned i=0;i<w;++i){
                size_t pixel=size_t(j)*((w+63)&~63u)+i;
                V c=unpack(static_cast<const uint32_t*>(rgb.contents)[pixel]);
                float r=static_cast<const float*>(z.contents)[pixel];
                uint8_t t=multi?static_cast<const uint8_t*>(code.contents)[j*((w+255)&~255u)+i]:0;
                check(std::isfinite(c.x+c.y+c.z+r) && simd_reduce_max(c)<8.1f,"Bad avatar radiance");
                bool changed=simd_any(c!=background);
                m.changes+=changed;
                if(multi && t!=behind)check(t>=1 && t<=192,"Motion code aliases an unrelated rigid body");
                if(!m.counts.draws)check(!changed && t==behind && !r,"Inactive camera touched the frame");
                if(blocked){check(r==1 && !changed && t==behind,"Failed reversed depth test");continue;}
                if(r>0){
                    check(r<=1 && (!multi || t!=behind),"Missing avatar depth or motion label");
                    m.top=std::min(m.top,j);
                    m.bottom=std::max(m.bottom,j);
                    ++m.pixels;
                    m.opaque+=!multi || t==4;
                    m.energy+=simd_dot(c,V{.2126f,.7152f,.0722f});
                    // The station close-ups put the eyes either side of
                    // centre. Exclude the warm nose glint and the hood.
                    float side=std::abs(float(i)+.5f-.5f*w);
                    if(j>h*.36f && j<h*.58f && side>.036f*w && side<.229f*w){
                        unsigned k=i>=w/2;
                        if(simd_reduce_min(c)>1.24f){++m.catchlights[k];m.glintX[k]+=i;}
                        if(c.y>1.6f*c.x && c.y>1.14f*c.z && c.y>.07f){++m.green[k];m.greenX[k]+=i;}
                    }
                    if(!p.thirdPerson && camera.pitch< -1.5f){
                        float v=(1.f-2.f*(j+.5f)/h)*view.up.w;
                        float height=camera.eye+(view.forward.y+v*view.up.y)*view.forward.w/r;
                        if(height<.128f*bodyZ)++m.shoes[i>=w/2];
                        if(height>.26f*bodyZ && c.x>1.20f*c.y && c.y>1.14f*c.z)++m.hands[i>=w/2];
                        check(height<camera.eye-.14f*bodyZ,"First person intersects the optical centre");
                    }
                }else if(changed){
                    check(simd_all(c<=background),"Shadow added light");
                    check(!multi || t!=behind,"Contact shadow reused background motion");
                    ++m.shadow;
                }
                if(output)bytes.insert(bytes.end(),{film(c.x),film(c.y),film(c.z),255});
            }
            if(output && label && !blocked)png([output stringByAppendingPathComponent:[label stringByAppendingString:@".png"]],bytes,w,h);
            m.energy/=std::max(1u,m.pixels);
            printf("%-14s %u tris %u pixels %u shadow Y %.3f feet %u/%u hands %u/%u GPU %.3f ms\n",
                (label?label.UTF8String:"warmup"),m.counts.triangles,m.pixels,m.shadow,m.energy,m.shoes[0],m.shoes[1],
                m.hands[0],m.hands[1],elapsed);
            return m;
        }
    }
};

void test(Lab& lab){
    // One to four covered samples against every possible sum of the
    // remaining R8 labels, including trains and moving escalator treads.
    for(int count=1;count<=4;++count)for(int sum=0;sum<=(4-count)*255;++sum){
        int code=(4*count+sum+2)/4;
        check(code>=1 && code<=192,"Reserved motion code no longer separates coverage");
    }

    // Public T1 departure hall and gate approaches from KIX.json. The airport
    // and airline confirm level and use, not these estimated metre coordinates.
    // https://www.kansai-airport.or.jp/t1renovation/assets/img/phase3.pdf
    // https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/international/kix/
    Pose p{};
    p.x=7.11;p.y=4.018;p.yaw=M_PI;p.time=.4;p.thirdPerson=true;p.reset=true;
    Camera cam;
    auto one=lab.capture(@"front1",p,cam,false);
    auto front=lab.capture(@"front",p,cam,lab.ms);
    auto sun=lab.capture(@"sun",p,cam,lab.ms,true);
    check(front.counts.draws==3 && front.pixels>2300 && front.shadow>40,"No body or contact shadow");
    check(front.counts.triangles==2+2*lab.header.indexCount/3,"Incomplete third-person mesh");
    check(one.counts.triangles==front.counts.triangles &&
          std::abs(double(front.pixels)/one.pixels-1.)<.10,"1x and 4x disagree");
    check(sun.energy>1.08f*front.energy,"Directional occlusion ignored");
    Camera without=cam;
    without.prepareShadow=false;
    auto open=lab.capture(@"noSelf",p,without,lab.ms,true);
    check(open.pixels==sun.pixels && open.counts.draws==2 &&
          open.counts.triangles==2+lab.header.indexCount/3,"Incorrect self-shadow geometry");
    check(open.energy>sun.energy+.0003f,"Prepass did not shade visible surfaces");
    if(lab.ms){
        auto train=lab.capture(@"movingFloor",p,cam,true,false,251);
        check(train.pixels==front.pixels && train.opaque>front.pixels*.85,"MSAA coverage changed with motion backing");
    }
    lab.capture(@"occluded",p,cam,lab.ms,false,0,true);
    p.opacity=.5f;
    auto fade=lab.capture(@"fade",p,cam,lab.ms);
    check(fade.opaque<.72*front.opaque,"Camera transition failed to fade");
    p.opacity=0;
    auto hidden=lab.capture(@"hidden",p,cam,lab.ms);
    check(!hidden.changes && !hidden.counts.draws,"Invisible player still rendered");
    p.opacity=1;p.yaw=0;
    p.z=48;
    auto tower=lab.capture(@"tower",p,cam,lab.ms);
    check(!tower.changes && !tower.counts.draws,"Tower camera received an avatar");
    p.z=0;
    auto rear=lab.capture(@"follow",p,cam,lab.ms);
    check(rear.pixels>2300,"Missing follow view");
    p.reset=false;
    p.y+=.19;p.time+=.12;
    auto step=lab.capture(@"step",p,cam,lab.ms);
    check(step.pixels>2300 && (step.pixels!=rear.pixels || step.shadow!=rear.shadow),"Gait remained static");
    if(lab.output){
        lab.capture(@"stepDetail",p,{480,544,0,-.12f,.68f*cameraScale,E,0,.528f*cameraScale},lab.ms);
        lab.capture(@"stepSun",p,{608,704,.35f,-.67f,1.28f*cameraScale,E,0,.486f*cameraScale},lab.ms,true);
    }
    p.reset=true;p.y=4.018;p.time=.4;
    // Advance the idle animation at 60 Hz. Zero opacity exercises the
    // same clock with no draw calls or writes to the shadow target.
    int frame=-1;
    auto advanceTo=[&](int last){
        auto buffer=[lab.queue commandBuffer];
        p.opacity=0;
        while(frame<last){
            p.time=++frame/60.;
            p.reset=frame==0;
            lab.avatar.prepare(buffer,p);
        }
        [buffer commit];
        [buffer waitUntilCompleted];
        checkError(buffer.error);
        p.opacity=1;
    };
    p.thirdPerson=false;
    cam.pitch=0;
    auto level=lab.capture(@"level",p,cam,lab.ms);
    check(!level.changes && !level.counts.draws,"First person blocks normal view");
    cam.pitch=-1.535f;
    p.opacity=0;
    auto free=lab.capture(@"free",p,cam,lab.ms);
    check(!free.changes && !free.counts.draws,"Body-free visit still has sleeves, shoes or shadow");
    p.opacity=1;
    auto down=lab.capture(@"down",p,cam,lab.ms);
    check(down.counts.triangles==2+(lab.header.indexCount+lab.header.bodyCount)/3 &&
          down.pixels>800,"Invalid first-person body");
    check(std::min(down.shoes[0],down.shoes[1])>18,"A shoe is hidden by the hoodie");
    check(std::min(down.hands[0],down.hands[1])>18,"A hand is hidden at full downward pitch");
    check(down.pixels<.34f*cam.w*cam.h && down.top>cam.h*.24f,"First-person view obscures the path");
    if(lab.output){
        p.reset=false;
        p.y+=.24;p.time+=.14;
        lab.capture(@"stride",p,cam,lab.ms);
        p.reset=true;p.y=4.018;p.time=.4;
        cam.pitch=-1.20f;
        lab.capture(@"hands",p,cam,lab.ms);
        cam.pitch=-.47f;
        lab.capture(@"shallow",p,cam,lab.ms);
        cam={320,512,0,-1.535f};
        auto tall=lab.capture(@"portrait",p,cam,lab.ms);
        check(std::min(tall.shoes[0],tall.shoes[1])>18 &&
              std::min(tall.hands[0],tall.hands[1])>18,"Portrait view crops hands or shoes");
        p.reset=false;p.y+=.455;p.time+=.12;
        lab.capture(@"running",p,cam,lab.ms);
        p.reset=true;p.y=4.018;p.time=.4;
        cam={640,704,float(M_PI),-.13f,1.08f*cameraScale};
        p.thirdPerson=true;
        lab.capture(@"detail",p,cam,lab.ms);
        p.time=2.26;
        lab.capture(@"blink",p,cam,lab.ms);
        p.time=.4;
        cam.yaw=2.27f;
        lab.capture(@"threeQuarter",p,cam,lab.ms);
        cam.yaw=.28f;
        lab.capture(@"back",p,cam,lab.ms);
        cam={608,608,2.53f,-.04f,.748f,E,0,E+.008f};
        lab.capture(@"portraitFace",p,cam,lab.ms);
        // Match the supplied illustration's shallow turn, without the
        // perspective distortion of bringing a wide lens up to the chin.
        constexpr float left17=float(M_PI*(1.-17./180.));
        cam={880,880,left17,0,1.52f,E,0,E+.023f,0,4.f};
        lab.capture(@"nasa17",p,cam,lab.ms);
        advanceTo(81); // 1.35 s
        Camera reference{896,896,float(M_PI*165/180.),-.074f,4.8f*H,E,0,.50f*H,0,7.60f};
        lab.capture(@"cheer",p,reference,lab.ms);
        Camera studio=reference;
        studio.studio=true;
        lab.capture(@"studio",p,studio,lab.ms);
        reference.yaw=-reference.yaw;
        lab.capture(@"cheerRight",p,reference,lab.ms);
        advanceTo(99); // 1.65 s
        lab.capture(@"cheerRight65",p,reference,lab.ms);
        reference.yaw=-reference.yaw;
        lab.capture(@"cheer65",p,reference,lab.ms);
        lab.capture(@"cheerFace",p,{768,768,reference.yaw,-.05f,1.9f,E,0,E+.023f,0,5.4f},lab.ms);
        // Hold the same expression while checking the eight angles on the
        // supplied character sheet. A long lens keeps proportions stable.
        for(int degrees : {180,135,90,45,0,-45,-90,-135}){
            Camera sheet{320,496,float(M_PI*degrees/180.),-.044f,4.8f*H,E,0,.50f*H,0,7.47f};
            auto view=lab.capture([NSString stringWithFormat:@"sheet%d",degrees],p,sheet,lab.ms);
            check(view.top>4 && view.bottom+4<sheet.h,"Sheet framing clips hair or soles");
        }
        advanceTo(180);
        lab.capture(@"idle",p,reference,lab.ms);
        for(int degrees : {180,135,90,45,0,-45,-90,-135}){
            Camera portrait{384,384,float(M_PI*degrees/180.),-.025f,2.f,E,0,headCentre,0,5.95f};
            lab.capture([NSString stringWithFormat:@"head%d",degrees],p,portrait,lab.ms);
        }
        advanceTo(393);
        lab.capture(@"smile",p,reference,lab.ms);
        advanceTo(538);
        lab.capture(@"gesture",p,reference,lab.ms);
        p.reset=true;
        p.time=.4;
        cam={576,864,0,-.39f,2.304f*cameraScale,E,0,.57f*cameraScale,0,2.56f};
        lab.capture(@"posture",p,cam,lab.ms);
        cam.pitch=-.216f;
        lab.capture(@"postureLow",p,cam,lab.ms);
        p.reset=false;
        for(int i=0;i<3;++i){
            p.y+=.455;p.time+=7./60.;
            if(i<2)lab.capture(nil,p,{96,120,left17,0,2.f},lab.ms);
        }
        cam={880,880,left17,0,1.72f,E,0,E-.056f*cameraScale,0,4.f};
        lab.capture(@"run17",p,cam,lab.ms);
        cam={608,880,left17,0,1.85f*cameraScale,E,0,.55f*cameraScale,0,2.50f};
        lab.capture(@"runFull",p,cam,lab.ms);
        p.reset=true;p.time=.4;p.y=4.018;
        // Unobstructed follow view from Follow::update at zero input pitch.
        constexpr float scale=kix::player::modelHeight/1.61f;
        cam={896,560,0,-.26626f,3.1419f*scale,kix::player::eyeHeight,0,.90f*scale,.12374f};
        auto walk=lab.capture(@"walk",p,cam,lab.ms);
        printf("Walk silhouette height %.1f%%, toes at %.1f%%\n",
               100.f*(walk.bottom+1-walk.top)/cam.h,100.f*walk.bottom/cam.h);
        check(walk.pixels>2200 && walk.bottom-walk.top>cam.h*.30f &&
              walk.bottom-walk.top<cam.h*.42f,"Unexpected follow framing");
        cam={512,320,-1.9f,-.17f};
        p.slopeY=.57735027;p.beltY=.49;
        lab.capture(@"incline",p,cam,lab.ms);
        p.y+=.49*.12;p.z+=.49*.12*p.slopeY;p.time+=.12;p.reset=false;
        lab.capture(@"onBelt",p,cam,lab.ms);
        p.reset=true;p.slopeY=0;p.beltY=0;
        cam={512,320,float(M_PI),-.335f};
        p.x=7.2;p.y=-36.5;p.z=-11.7;
        lab.capture(@"bridge",p,cam,lab.ms);
        p.x=-52.8;p.y=100.37;
        lab.capture(@"gate20",p,cam,lab.ms);
        p.x=0;p.y=43.5;p.z=0;
        lab.capture(@"security",p,cam,lab.ms);
    }
    p={};p.thirdPerson=true;p.reset=true;p.time=.4;
    cam={512,320,float(M_PI),-.335f};
    p.y=-176.;p.z=-11.7;
    auto aero=lab.capture(@"aeroplaza",p,cam,lab.ms);
    auto aeroSun=lab.capture(@"aeroSun",p,cam,lab.ms,true);
    check(aeroSun.energy>1.06*aero.energy,"Aeroplaza shadow ignored");
    p.x=524.;p.y=-1010.;p.z=-18.6;
    if(lab.output)lab.capture(@"t2West",p,cam,lab.ms);
    p.x=761.65;p.y=-929.861;
    auto t2=lab.capture(@"t2East",p,cam,lab.ms);
    auto t2Sun=lab.capture(@"t2Sun",p,cam,lab.ms,true);
    check(t2Sun.energy>1.06*t2.energy,"T2 shadow ignored");
    p={};p.thirdPerson=true;p.reset=true;p.time=.4;p.y=-137.7;p.z=-11.7;
    cam={480,480,float(M_PI),0,1.3f,E,0,E+.014f,0,3.f};
    auto eyes=lab.capture(@"stationEyes",p,cam,lab.ms);
    printf("Station eye reflections %u/%u, iris %u/%u pixels\n",eyes.catchlights[0],
           eyes.catchlights[1],eyes.green[0],eyes.green[1]);
    check(std::min(eyes.green[0],eyes.green[1])>70 &&
          std::min(eyes.catchlights[0],eyes.catchlights[1])>9,"Dim station eyes lost their reflections");
    // Same instant and expression, two close camera bearings. A mark
    // painted onto the iris would stay attached instead of reflecting.
    Camera lens=cam;
    lens.yaw-=.16f;
    auto left=lab.capture(@"lensLeft",p,lens,lab.ms);
    lens.yaw+=.32f;
    auto right=lab.capture(@"lensRight",p,lens,lab.ms);
    Pose blink=p;
    blink.time=2.258;
    auto closed=lab.capture(@"closed",blink,cam,lab.ms);
    for(unsigned k=0;k<2;++k){
        printf("Cornea %u glint offsets %.2f %.2f px, closed %u green %u glint\n",
               k,left.separation(k),right.separation(k),closed.green[k],closed.catchlights[k]);
        check(std::min(left.catchlights[k],right.catchlights[k])>6 &&
              std::min(left.green[k],right.green[k])>44,"Oblique eye lost its reflection");
        check(6*closed.green[k]<eyes.green[k] && 6*closed.catchlights[k]<eyes.catchlights[k],
              "The iris or catchlight is visible through a closed lid");
    }
    double parallax=std::abs(left.separation(0)-right.separation(0))+
                    std::abs(left.separation(1)-right.separation(1));
    check(parallax>.24,"The two reflections stayed fixed to the iris texture");
    {
        // Idle gestures are measured from the last stop. Let both the
        // blink and the second wave run from a clean, continuous clock.
        frame=-1;
        advanceTo(396);
        auto smile=lab.capture(@"eyesSmile",p,cam,lab.ms);
        advanceTo(538);
        auto wave=lab.capture(@"eyesWave",p,cam,lab.ms);
        // With a strong back light the arm, sleeve and hood must all
        // reach the floor projection. Both draws use an identical pose.
        Camera action{640,480,1.48f,-.59f,1.67f*H,E,0,.39f*H};
        auto direct=lab.capture(@"gestureSun",p,action,lab.ms,true);
        action.prepareShadow=false;
        auto flat=lab.capture(@"gestureNoMap",p,action,lab.ms,true);
        check(direct.pixels==flat.pixels && direct.shadow>flat.shadow+70,
              "The motion pose did not cast a floor shadow");
        advanceTo(1248);
        auto wink=lab.capture(@"eyesWink",p,cam,lab.ms);
        advanceTo(1270);
        auto back=lab.capture(@"eyesReturn",p,cam,lab.ms);
        for(unsigned k=0;k<2;++k){
            auto open=[&](const Metrics& m){
                return m.green[k]>eyes.green[k]/3 && m.catchlights[k]>eyes.catchlights[k]/4;
            };
            auto shut=[&](const Metrics& m){
                return 6*m.green[k]<eyes.green[k] && 6*m.catchlights[k]<eyes.catchlights[k];
            };
            check(shut(smile) && open(wave) && open(back),"Closed smile, wave or reopening lost the eye pose");
            check(k?shut(wink):open(wink),"The second wave did not wink with one eye");
        }
        p.reset=true;p.time=.4;
    }
    if(lab.output){
        cam.yaw=float(M_PI*(1.-17./180.));
        const auto lensEye=cam.view(p).eye;
        auto sight=kix::Facing::lens(p.yaw,lensEye.x-p.x,-lensEye.z-p.y,
                                    lensEye.y-p.z-kix::player::pupilHeight,kix::player::pupilForward);
        check(sight.visible && sight.yaw<0,"Station lens missing from the left of the face");
        p.eyeYaw=sight.yaw;p.eyePitch=sight.pitch;p.facingLens=sight.visible;
        lab.capture(@"beforeGlance",p,cam,lab.ms);
        p.reset=false;
        for(int i=1;i<=12;i++){
            p.time=.4+i*.15;
            if(i==5)lab.capture(@"glance",p,cam,lab.ms);
            else if(i==12)lab.capture(@"lookAway",p,cam,lab.ms);
            else{
                p.opacity=0;
                lab.capture(nil,p,{32,32},false);
                p.opacity=1;
            }
        }
        p.reset=true;p.time=.4;
        p.eyeYaw=p.eyePitch=0;
        p.facingLens=false;
        lab.capture(@"station",p,{1024,640,cam.yaw,-.26626f,2.13f*cameraScale,E,
                    0,.609f*cameraScale,.12374f},lab.ms);
    }
    p={};p.thirdPerson=true;p.reset=true;p.time=.4;
    p.x=7.11;p.y=4.018;
    cam={480,400,0,-1.535f,2.f,kix::player::eyeHeight,0,0};
    cam.checkHeadShadow=true;
    lab.capture(@"castLevel",p,cam,lab.ms,true);
    p.yaw=.72;
    p.slopeX=.489;p.slopeY=-.307;
    lab.capture(@"castUp",p,cam,lab.ms,true);
    p.yaw=-1.20;
    p.slopeX=-.489;p.slopeY=.307;
    lab.capture(@"castDown",p,cam,false,true);
}
} // namespace

int main(int argc,const char** argv){
    @autoreleasepool {
        try{
            check(argc>=3,"Usage: avatar-tests Player.metal NASA.bin [--cooked dir] [--preview dir]");
            NSString* output=nil;
            NSString* cooked=nil;
            for(int i=3;i<argc;i+=2){
                check(i+1<argc,"Missing avatar test directory");
                if(!strcmp(argv[i],"--cooked"))cooked=@(argv[i+1]);
                else if(!strcmp(argv[i],"--preview"))output=@(argv[i+1]);
                else throw std::runtime_error("Unknown avatar test option");
            }
            Lab lab{};
            lab.setup(@(argv[1]),@(argv[2]),cooked,output);
            test(lab);
            puts("Avatar regression passed");
            return 0;
        }catch(const std::exception& err){
            fprintf(stderr,"Avatar regression failed: %s\n",err.what());
            return 1;
        }
    }
}
