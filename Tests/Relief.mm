// Offscreen only. xcrun clang++ -std=c++20 -O2 -fobjc-arc -I Source Tests/Relief.mm \
// Source/App/Relief.mm -framework Foundation -framework CoreGraphics -framework ImageIO -o relief-tests
// ./relief-tests [scratch-directory [MapTiles-directory]]
#import "App/Relief.hpp"
#import <ImageIO/ImageIO.h>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <ctime>
#include <map>
#include <stdexcept>
#include <vector>
#include <mach/mach.h>
#include <sys/resource.h>

namespace {
using Clock=std::chrono::steady_clock;
void check(bool ok,const char *why) {if(!ok)throw std::runtime_error(why);}
template<class F> void until(F ready,const char *why) {
    auto end=Clock::now()+std::chrono::seconds(5);
    while(!ready()){
        check(Clock::now()<end,why);
        @autoreleasepool {
            [NSRunLoop.currentRunLoop runUntilDate:[NSDate dateWithTimeIntervalSinceNow:.002]];
        }
    }
}

struct Pixel {uint8_t r,g,b,a=255;};
constexpr Pixel ocean={28,54,76},floorTint={98,146,190},cyan={68,219,246};
constexpr Pixel corners[]={{211,20,51},{210,174,38},{24,208,76},{17,105,224}};
bool close(Pixel a,Pixel b,int tol=2) {
    return std::abs(a.r-b.r)<=tol && std::abs(a.g-b.g)<=tol &&
           std::abs(a.b-b.b)<=tol && std::abs(a.a-b.a)<=tol;
}

struct Frame {
    int size;
    std::vector<Pixel> data;
    CGContextRef ctx;
    explicit Frame(int n,Pixel c={}):size(n),data(n*n,c){
        auto cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
        ctx=CGBitmapContextCreate(data.data(),n,n,8,4*n,cs,kCGImageAlphaPremultipliedLast);
        CGColorSpaceRelease(cs);
        check(ctx,"cannot make canvas");
        CGContextTranslateCTM(ctx,0,n);
        CGContextScaleCTM(ctx,1,-1);
    }
    ~Frame(){CGContextRelease(ctx);}
    Pixel &at(int x,int y){return data.at(y*size+x);}
    void write(NSURL *file,bool jpeg){
        auto image=CGBitmapContextCreateImage(ctx);
        auto writer=CGImageDestinationCreateWithURL((__bridge CFURLRef)file,
            jpeg?CFSTR("public.jpeg"):CFSTR("public.png"),1,nullptr);
        check(writer && image,"cannot make fixture");
        CGImageDestinationAddImage(writer,image,nullptr);
        bool ok=CGImageDestinationFinalize(writer);
        CGImageRelease(image);
        CFRelease(writer);
        check(ok,"cannot save fixture");
    }
    bool paint(KIXRelief *map,int level,double side,double angle=0,double x=0,double y=0){
        CGContextSaveGState(ctx);
        CGContextTranslateCTM(ctx,size*.5,size*.5);
        CGContextRotateCTM(ctx,angle);
        CGContextScaleCTM(ctx,2,2);
        bool done=[map drawInContext:ctx level:level world:CGRectMake(x-side*.5,y-side*.5,side,side)
            rect:CGRectMake(-size*.25,-size*.25,size*.5,size*.5) backing:2];
        CGContextRestoreGState(ctx);
        return done;
    }
};

struct Fixtures {
    NSURL *dir;
    NSMutableArray *tiles=[NSMutableArray array];
    Fixtures(NSURL *base){
        dir=[base URLByAppendingPathComponent:NSUUID.UUID.UUIDString isDirectory:YES];
        check([NSFileManager.defaultManager createDirectoryAtURL:dir withIntermediateDirectories:YES
               attributes:nil error:nullptr],"cannot create temporary test folder");
    }
    ~Fixtures(){[NSFileManager.defaultManager removeItemAtURL:dir error:nullptr];}
    NSURL *file(NSString *name){return [dir URLByAppendingPathComponent:name isDirectory:NO];}
    void add(int level,int x,int y,int width,double ppm,NSString *name,int pad=2){
        [tiles addObject:@{@"level":@(level),@"bounds":@[@(x),@(y),@(x+width),@(y+width)],
            @"ppm":@(ppm),@"file":name,@"gutter":@(pad)}];
    }
    void commit(bool light=false){
        NSMutableDictionary *manifest=[@{@"version":@1,@"tiles":tiles} mutableCopy];
        if(light)manifest[@"light"]=@YES;
        auto bytes=[NSJSONSerialization dataWithJSONObject:manifest options:0 error:nullptr];
        check([bytes writeToURL:file(@"index.json") atomically:YES],"cannot write fixture index");
    }
    void make(){
        // Deliberately shuffled levels. A local detail must not hide the
        // fallback outside its own bounds or bleed onto another floor.
        for(int y:{-32,0})for(int x:{-32,0})add(3,x,y,32,4,@"glazing.png");
        Frame(132,cyan).write(file(@"glazing.png"),false);
        add(2,-32,-32,64,4,@"quadrants.png");
        Frame quad(260);
        for(int j=2;j<258;++j)for(int i=2;i<258;++i)quad.at(i,j)=corners[(i>=130)+2*(j>=130)];
        quad.write(file(@"quadrants.png"),false);
        add(2,-96,-96,192,1,@"floor.jpg",0);
        Frame(192,floorTint).write(file(@"floor.jpg"),true);
        add(0,-512,-512,1024,.25,@"island.png");
        Frame(260,ocean).write(file(@"island.png"),false);
        add(1,-32,-32,64,4,@"missing.png");
        add(1,-32,-32,64,4,@"floor.jpg"); // Deliberately mismatched size.
        add(5,-8,-8,16,16,@"missing.png");
        add(5,-8,-8,16,16,@"corrupt.jpg");
        check([@"damaged" writeToURL:file(@"corrupt.jpg") atomically:YES
               encoding:NSUTF8StringEncoding error:nullptr],"cannot prepare corrupt image");
        add(5,-16,-16,32,4,@"glazing.png");
        add(5,-96,-96,192,1,@"floor.jpg",0);
        add(6,-64,-64,128,1,@"glazing.png");
        add(6,-16,-16,32,4,@"inset.png");
        Frame insert(132,cyan);
        for(int i=63;i<69;++i)for(int j=63;j<69;++j)insert.at(i,j)=corners[0];
        insert.write(file(@"inset.png"),false);
        // Four 2052 x 2052 textures exceed the decoded budget. A viewport
        // crossing all four should fall back uniformly, never in stripes.
        add(4,-96,-96,192,1,@"floor.jpg",0);
        add(4,-72,-72,64,4,@"quadrants.png");
        add(4,-46,-46,32,8,@"middle.png",8);
        Frame(272,corners[0]).write(file(@"middle.png"),false);
        for(int y:{-128,0})for(int x:{-128,0})add(4,x,y,128,16,@"high.png");
        Frame(2052,cyan).write(file(@"high.png"),false);
        [tiles addObjectsFromArray:@[NSNull.null,@"bad",@{@"level":@1,@"file":@2},
            @{@"bounds":@[@0,@0,@8,@8],@"ppm":@8,@"level":@2,@"file":@"../bad.png"}]];
        commit();
    }
};

void run(NSURL *base) {
    Fixtures f(base),bad(base);
    f.make();
    check([@"{invalid" writeToURL:bad.file(@"index.json") atomically:YES
        encoding:NSUTF8StringEncoding error:nullptr],"cannot prepare malformed manifest");
    Frame view(240);
    int events=0; int *counter=&events;
    void (^invalidate)(void)=^{
        check(NSThread.isMainThread,"invalidated off main thread");
        ++*counter;
    };
    KIXRelief *broken=[[KIXRelief alloc] initWithDirectory:bad.dir invalidate:nil];
    KIXRelief *missing=[[KIXRelief alloc] initWithDirectory:bad.file(@"none") invalidate:nil];
    KIXRelief *m=[[KIXRelief alloc] initWithDirectory:f.dir invalidate:invalidate];
    check(!view.paint(m,2,60),"first draw performed synchronous I/O");
    until([&]{return events>0;},"manifest callback timeout");
    check(!m.lightPalette && !broken.lightPalette && !missing.lightPalette,"old manifest must default to dark");
    check(!view.paint(broken,2,60) && !view.paint(missing,2,60),"malformed directory should fall back");
    check(!view.paint(m,2,60),"synchronous image read");
    check(close(view.at(88,97),{}),"fallback changed the context");
    until([&]{
        return events>1 && view.paint(m,2,60) && close(view.at(60,60),corners[0]);
    },"quadrant read / registration timeout");
    for(int y:{0,1})for(int x:{0,1})
        check(close(view.at(60+x*120,60+y*120),corners[x+2*y]),"XY or Y axis reversed");
    Frame native(256);
    check(native.paint(m,2,64) && close(native.at(0,0),corners[0]) &&
          close(native.at(255,255),corners[3]),"gutter entered content");
    // Zooming beyond the current floor requests the exterior for the first time.
    until([&]{
        return view.paint(m,2,240) && close(view.at(120,120),floorTint,5) &&
            close(view.at(4,4),ocean);
    },"zoom or JPEG fallback wrong");
    check(view.paint(m,0,240,0,461,0) && close(view.at(4,4),ocean) &&
          close(view.at(230,4),{13,33,48}),"outside-island fill wrong");
    check(!view.paint(m,3,58),"island roof flashed before first indoor tile");
    check(!view.paint(m,3,80),"island roof flashed at a partial floor edge");
    check(!view.paint(m,1,60),"island roof flashed during a floor switch");
    until([&]{
        return view.paint(m,1,60) && close(view.at(120,120),ocean);
    },"missing floor did not fall back to the island");
    check(!view.paint(m,7,60) && !view.paint(m,2,0) && !view.paint(m,0,60,0,2048,2048),
        "invalid or invisible world painted");
    until([&]{
        view.paint(m,3,58);
        for(int y:{60,180})for(int x:{60,180})if(!close(view.at(x,y),cyan))return false;
        return true;
    },"four-tile decode timeout");
    std::vector<double> times;
    for(int i=0;i<120;++i){
        if(i==60)until([&]{
            return view.paint(m,6,60) && close(view.at(120,120),corners[0]) && close(view.at(60,60),cyan);
        },"missing mixed-resolution inset");
        // Poison the previous frame. Otherwise a missing pixel can appear
        // correct simply because the previous frame had a flat colour too.
        std::fill(view.data.begin(),view.data.end(),corners[3]);
        auto start=Clock::now();
        bool shifted=i%20==0;
        check(view.paint(m,i<60?3:6,shifted?60:53.03+i%8,shifted?0:i*.13,
                         shifted?.125:.123*i/120.,shifted?-1.125:-1.124),"cached pan lost geometry");
        times.push_back(std::chrono::duration<double,std::micro>(Clock::now()-start).count());
        for(int y=42;y<198;++y)for(int x=42;x<198;++x)
            if(i<60 || std::max(std::abs(x-120),std::abs(y-120))>12)
                check(close(view.at(x,y),cyan),"gap or dim line at rotated tile edge");
    }
    std::sort(times.begin(),times.end());
    int lastEvent=events-1;
    until([&]{
        if(lastEvent==events)return false;
        lastEvent=events;
        return view.paint(m,5,12) && close(view.at(120,120),cyan);
    },"failed high-detail tile did not invalidate for intermediate resolution");
    for(int y:{-30,30})for(int x:{-30,30}){
        until([&]{return view.paint(m,4,14,0,x,y) && close(view.at(120,120),cyan);},
              "high detail lost under cache pressure");
        check(view.paint(m,4,14) && close(view.at(120,120),floorTint,5),"inconsistent budget downgrade");
    }
    for(auto [ppm,color]:{std::pair{4,corners[1]},std::pair{8,corners[0]},std::pair{16,cyan}}){
        until([&]{return view.paint(m,4,240./ppm,0,-30,-30) && close(view.at(120,120),color);},
              "failed to resolve requested density or gutter");
    }
    __weak KIXRelief *released;
    @autoreleasepool {
        auto transient=[[KIXRelief alloc] initWithDirectory:f.dir invalidate:nil];
        released=transient;
    }
    check(!released,"background queue retained a dismissed map");
    // Publish daylight appearance with the catalog callback, even before
    // the first tile has finished decoding. Each map retains its own style.
    f.commit(true);
    auto daylight=[[KIXRelief alloc] initWithDirectory:f.dir invalidate:nil];
    check(!daylight.lightPalette,"manifest load unexpectedly synchronous");
    until([&]{
        return daylight.lightPalette && view.paint(daylight,0,240,0,461,0);
    },"light manifest not recognised");
    check(!m.lightPalette && close(view.at(4,4),ocean) &&
          close(view.at(230,4),{221,236,243}),"outside-island daylight seam");
    rusage usage{};
    getrusage(RUSAGE_SELF,&usage);
    task_vm_info_data_t vm{};
    mach_msg_type_number_t count=TASK_VM_INFO_COUNT;
    task_info(mach_task_self(),TASK_VM_INFO,(task_info_t)&vm,&count);
    printf("Relief OK: 4 quadrants, 120 fractional rotations, %d callbacks, warm 240px p95 %.2f us, "
           "stress process peak RSS %.2f MiB / footprint %.2f MiB\n",
           events,times[114],usage.ru_maxrss/(1024.*1024.),vm.ledger_phys_footprint_peak/(1024.*1024.));
}

void pan(NSURL *dir,bool panel,bool zoom){
    auto last=Clock::now();
    auto stamp=&last;
    auto map=[[KIXRelief alloc] initWithDirectory:dir invalidate:^{*stamp=Clock::now();}];
    Frame view(panel?1536:416);
    auto draw=[&](int step){
        if(!panel)return view.paint(map,2,416./(5+3.*step/47),step*.027,step*.01,32);
        double ppm=zoom ? 2.5+3.5*step/47. : 4.;
        CGRect world=CGRectMake(8-768/ppm+step*.01,30-432/ppm,1536/ppm,864/ppm);
        return bool([map drawInContext:view.ctx level:2 world:world
            rect:CGRectMake(0,0,1536,864) backing:1]);
    };
    until([&]{return draw(0) && Clock::now()-last>std::chrono::milliseconds(40);},"map did not settle");
    // A continuous gesture cannot service the main dispatch queue while
    // these samples run. Warm both end densities before measuring the sweep.
    if(!panel || zoom){
        last=Clock::now();
        until([&]{return draw(47) && Clock::now()-last>std::chrono::milliseconds(40);},"near zoom did not settle");
    }
    std::vector<double> times,cpu;
    for(int step=0;step<48;++step){
        auto start=Clock::now();
        auto before=clock_gettime_nsec_np(CLOCK_THREAD_CPUTIME_ID);
        check(draw(step),"cached real viewport lost coverage");
        cpu.push_back((clock_gettime_nsec_np(CLOCK_THREAD_CPUTIME_ID)-before)/1.e6);
        times.push_back(std::chrono::duration<double,std::milli>(Clock::now()-start).count());
    }
    std::sort(times.begin(),times.end());
    std::sort(cpu.begin(),cpu.end());
    printf("Real relief %s (offscreen, warm) wall p50 %.3f ms, p95 %.3f ms, thread CPU p95 %.3f ms\n",
           !panel?"416px turn 5-8 ppm":zoom?"1536x864 zoom 2.5-6 ppm":"1536x864 pan 4 ppm",
           times[24],times[45],cpu[45]);
}

// Compare a native-size crop from each real floor and density with the same
// view reconstructed through the asynchronous renderer and the world transform.
void realTiles(NSURL *dir) {
    auto file=[dir URLByAppendingPathComponent:@"index.json"];
    auto data=[NSData dataWithContentsOfURL:file];
    check(data,"map index missing");
    NSDictionary *index=[NSJSONSerialization JSONObjectWithData:data options:0 error:nullptr];
    // KIX.json spots: tower, arrivals, gate20, entryImmigration, hall,
    // t2DutyFree and t2Border. Sample in a nearby tile if the edge is narrow.
    constexpr CGPoint at[]={{498,-156.93},{10.85,-8.66},{-52.8,100.37},{-81.15,89.56},
                            {7.11,4.018},{524,-1010},{547,-922}};
    std::map<std::pair<int,double>,std::pair<double,NSDictionary *>> samples;
    for(NSDictionary *entry in index[@"tiles"]){
        NSArray *b=entry[@"bounds"];
        double p=[entry[@"ppm"] doubleValue];
        int level=[entry[@"level"] intValue];
        check(level>=0 && level<=6 && p>0 && b.count==4,"invalid sample metadata");
        double l=[b[0] doubleValue],bottom=[b[1] doubleValue],r=[b[2] doubleValue],top=[b[3] doubleValue];
        if((r-l)*p<160 || (top-bottom)*p<160)continue;
        double distance=std::hypot(at[level].x-std::clamp(at[level].x,l,r),
                                   at[level].y-std::clamp(at[level].y,bottom,top));
        auto &best=samples[{level,p}];
        if(!best.second || distance<best.first)best={distance,entry};
    }
    check(!samples.empty(),"no real sample candidates");
    auto map=[[KIXRelief alloc] initWithDirectory:dir invalidate:nil];
    Frame view(160),expected(160);
    double worst=0;
    int peak=0;
    for(auto &[key,match]:samples)@autoreleasepool {
        auto entry=match.second;
        auto file=[dir URLByAppendingPathComponent:entry[@"file"]];
        auto src=CGImageSourceCreateWithURL((__bridge CFURLRef)file,nullptr);
        check(src,"sample does not exist");
        auto image=CGImageSourceCreateImageAtIndex(src,0,nullptr);
        CFRelease(src);
        check(image,"cannot decode sample");
        int w=int(CGImageGetWidth(image)),h=int(CGImageGetHeight(image));
        int g=[entry[@"gutter"] intValue],level=key.first;
        double ppm=key.second;
        NSArray *b=entry[@"bounds"];
        check(w-2*g>=160 && h-2*g>=160,"source is smaller than its bounds");
        int sx=std::clamp(int((at[level].x-[b[0] doubleValue])*ppm)-80,0,w-160-2*g)+g;
        int sy=std::clamp(int(([b[3] doubleValue]-at[level].y)*ppm)-80,0,h-160-2*g)+g;
        CGContextDrawImage(expected.ctx,CGRectMake(-sx,160+sy-h,w,h),image);
        CGImageRelease(image);
        double x=[b[0] doubleValue]+(sx+80-g)/ppm,y=[b[3] doubleValue]-(sy+80-g)/ppm;
        double error=0;
        int largest=0;
        until([&]{
            if(!view.paint(map,level,160/ppm,0,x,y))return false;
            size_t delta=0;
            largest=0;
            for(int j=0;j<160;++j)for(int i=0;i<160;++i){
                Pixel a=view.at(i,j),b=expected.at(i,159-j);
                int r=std::abs(a.r-b.r),g=std::abs(a.g-b.g),bDiff=std::abs(a.b-b.b);
                largest=std::max({largest,r,g,bDiff});
                delta+=r+g+bDiff;
            }
            error=delta/(3.*160.*160.);
            // ImageIO can round JPEG luma/chroma differently on its full
            // BGRA and clipped RGBA paths.
            return error<1.25 && largest<=4;
        },entry.description.UTF8String);
        worst=std::max(worst,error);
        peak=std::max(peak,largest);
    }
    printf("Real relief: %zu floor/density pairs, worst mean channel error %.4f, peak %d of 255\n",
           samples.size(),worst,peak);
    pan(dir,false,true);
    pan(dir,true,false);
    pan(dir,true,true);
}
}

int main(int argc,const char **argv) {
    @autoreleasepool {
        NSURL *base=[NSURL fileURLWithPath:argc>1?[NSString stringWithUTF8String:argv[1]]:NSTemporaryDirectory()
                               isDirectory:YES];
        try {
            run(base);
            if(argc>2)realTiles([NSURL fileURLWithPath:[NSString stringWithUTF8String:argv[2]] isDirectory:YES]);
        }catch(const std::exception &e){fprintf(stderr,"Relief: %s\n",e.what());return 1;}
    }
    return 0;
}
