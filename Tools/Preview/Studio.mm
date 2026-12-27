// Build and run with Tools/Preview/studio.py. Uses the same current draw path
// as the game, isolated from history, exposure adaptation, bloom and overlays.
#include "AvatarLab.hpp"
#include "App/Movement.hpp"
#include <cstdlib>
#include <cstring>
#include <string_view>

namespace {
constexpr float cameraYaw=165.f*M_PI/180.f;
constexpr float pitch=-.1048895f, range=4.0913195f;

struct Lens { float aim, tangent; };
constexpr Lens whole{.42050f,.111876f}, face{.6345f,.070f}, clothes{.245f,.079f};
struct Bearing { const char *name; float degrees; };
constexpr Bearing bearings[]={{"hero",15},{"front",0},{"quarter",45},{"side",90},{"back",180},
                             {"rear-quarter",135},{"other-rear",-135},{"other-side",-90},{"other-quarter",-45}};

// Fix the observer once. Moving the eye target with each camera would
// secretly give every angle a different pose and a different fringe.
Pose pose(int i,double angle,std::string_view action){
    Pose p{};
    p.x=7.11;p.y=4.018;p.thirdPerson=true;p.reset=i==0;p.time=i/60.;
    p.yaw=angle;
    if(i>0){
        auto look=kix::Facing::lens(0,-range*std::sin(cameraYaw)*std::cos(pitch),
            -range*std::cos(cameraYaw)*std::cos(pitch),.425-range*std::sin(pitch)-
            kix::player::pupilHeight,kix::player::pupilForward);
        p.facingLens=look.visible;p.eyeYaw=look.yaw;p.eyePitch=look.pitch;
    }
    if(action=="walk" || action=="run"){
        double distance=(action=="walk"?kix::Movement::walk:kix::Movement::jog)*p.time;
        p.x+=distance*std::sin(angle);p.y+=distance*std::cos(angle);
        p.facingLens=false;
    }
    return p;
}

struct Studio:Stage {
    bool albedo=false;
    void seek(double a,std::string_view action,int frame){
        auto cmd=[queue commandBuffer];
        for(int i=0;i<frame;i++){
            Pose p=pose(i,a,action);
            p.opacity=0;
            avatar.prepare(cmd,p);
        }
        [cmd commit]; // No geometry is submitted on skipped simulation ticks.
    }
    std::vector<uint8_t> take(Pose p,unsigned size,Lens lens,NSString* name,bool plain,bool saveMask){
        Camera cam{size,size,cameraYaw,pitch,range,E,0,lens.aim,0,.871f/lens.tangent};
        cam.studio=true;
        const auto frame=render(p,cam,ms);
        check(frame.counts.draws==3,"Unexpected draw path");
        // A packed channel can take at most 2,048 values. Avoid re-running
        // the game film curve on millions of identical background pixels.
        static const auto table=[]{
            std::array<uint8_t,2048> channel{};
            for(unsigned j=0;j<1984;j++)channel[j]=film(unpack(j).x);
            return channel;
        }();
        const auto z=static_cast<const float*>(frame.z.contents);
        const auto data=static_cast<const uint32_t*>(frame.rgb.contents);
        std::vector<uint8_t> pixels(size*size*4);
        NSMutableData *mask=saveMask?[NSMutableData dataWithLength:size*size]:nil;
        auto bits=static_cast<uint8_t*>(mask.mutableBytes);
        unsigned xmin=size,ymin=size,xmax=0,ymax=0;
        for(unsigned y=0;y<size;y++)for(unsigned x=0;x<size;x++){
            unsigned k=y*size+x,src=y*((size+63)&~63u)+x;
            bool hit=z[src]>0.f;
            if(hit){
                xmin=std::min(xmin,x);ymin=std::min(ymin,y);
                xmax=std::max(xmax,x);ymax=std::max(ymax,y);
            }
            auto word=data[src];
            if(bits)bits[k]=hit?4:0;
            unsigned r=word&2047,g=(word>>11)&2047,b=(word>>22)*2;
            check(r<1984 && g<1984 && b<1984,"Invalid surface response");
            if(albedo){
                V c=unpack(word);
                for(unsigned j=0;j<3;j++){
                    float q=std::clamp(c[j],0.f,1.f);
                    float srgb=q<=.0031308f?12.92f*q:1.055f*std::pow(q,1.f/2.4f)-.055f;
                    pixels[k*4+j]=std::lround(255.f*srgb);
                }
            }else if(plain){
                V c=unpack(word);
                for(unsigned j=0;j<3;j++)pixels[k*4+j]=hit?
                    std::lround(255.f*std::clamp(c[j],0.f,1.f)):0;
            }else{
                pixels[k*4]=table[r];
                pixels[k*4+1]=table[g];
                pixels[k*4+2]=table[b];
            }
            pixels[k*4+3]=255;
        }
        check(xmin<xmax && ymin<ymax,"No visible geometry");
        if(name){
            NSString* base=[output stringByAppendingPathComponent:name];
            png([base stringByAppendingPathExtension:@"png"],pixels,size,size);
            if(mask)check([mask writeToFile:[base stringByAppendingPathExtension:@"u8"] atomically:YES],
                           "Cannot save depth coverage");
            printf("%s  %u %u %u %u  %.3f ms\n",name.UTF8String,xmin,ymin,xmax,ymax,frame.milliseconds);
        }
        check(xmin>0 && ymin>0 && xmax+1<size && ymax+1<size,"Body cut off by frame");
        return pixels;
    }
};

// Rotate four copies of one movement trace. Real-time sampling keeps foot
// contacts, momentum, idle timing and lens convergence in the same phase.
void clip(NSString* shader,NSString* mesh,unsigned n,int frames){
    std::array<Studio,4> labs{};
    for(auto& lab:labs)lab.setup(shader,mesh,nil,nil);
    std::vector<uint8_t> sheet(16*n*n);
    kix::Movement control{};
    kix::Facing facing{};
    double x=0,y=0;
    for(int i=0;i<frames;i++)@autoreleasepool{
        bool moving=(i>=162 && i<430) || (i>=467 && i<633);
        double stride=control.stride(1./60,moving,0,i>=294 && i<430)/60.;
        double turn=std::clamp((i-475)/148.,0.,1.);
        double direction=2*M_PI*turn*turn*(3.-2.*turn);
        x+=stride*std::sin(direction);
        y+=stride*std::cos(direction);
        double heading=facing.update(x,y,0,i/60.,0,0,true,i==0);
        for(int j=0;j<4;j++)@autoreleasepool{
            double a=(bearings[j+1].degrees-15)*M_PI/180.;
            Pose p=pose(i,a,"idle");
            p.x+=x*std::cos(a)+y*std::sin(a);
            p.y+=y*std::cos(a)-x*std::sin(a);
            p.yaw+=heading;
            if(moving)p.facingLens=false;
            auto frame=labs[j].take(p,n,{.4205f,.123f},nil,false,false);
            for(unsigned r=0;r<n;r++){
                unsigned dst=((j/2*n+r)*2*n+(j%2)*n)*4;
                std::memcpy(sheet.data()+dst,frame.data()+r*n*4,n*4);
            }
        }
        check(std::fwrite(sheet.data(),1,sheet.size(),stdout)==sheet.size(),"Incomplete video frame");
    }
}
}
int main(int argc,char **argv){
    @autoreleasepool {
        try {
            check(argc==9,"Usage: Studio SHADER MODEL OUT SIZE SPLIT MODE ACTION FRAME");
            unsigned n=std::atoi(argv[4]);
            check(n>=128 && n<=4096,"Size out of range");
            std::string_view area=argv[5],mode=argv[6],action=argv[7];
            const int frame=std::atoi(argv[8]);
            if(action=="clip"){
                clip(@(argv[1]),@(argv[2]),n,frame);
                return 0;
            }
            Studio lab{};
            lab.albedo=mode=="albedo";
            lab.setup(@(argv[1]),@(argv[2]),nil,@(argv[3]));
            const Lens lens=area=="head"?face:area=="body"?clothes:whole;
            bool plain=mode=="normals"||mode=="regions";
            for(auto bearing:bearings)@autoreleasepool{
                double a=(bearing.degrees-15)*M_PI/180.;
                lab.seek(a,action,frame);
                lab.take(pose(frame,a,action),n,lens,@(bearing.name),plain,true);
            }
            return 0;
        }catch(const std::exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
    }
}
