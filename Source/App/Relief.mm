#import "Relief.hpp"
#import <ImageIO/ImageIO.h>
#include <algorithm>
#include <array>
#include <cmath>
#include <memory>
#include <vector>

namespace {
// The panel and the magnifier share one I/O lane. Each has its own working
// set, so rapidly dragging one view cannot evict the other view's tiles.
dispatch_queue_t loader() {
    static dispatch_queue_t queue=dispatch_queue_create("local.starry.kix.relief",
        dispatch_queue_attr_make_with_qos_class(DISPATCH_QUEUE_SERIAL,QOS_CLASS_USER_INITIATED,0));
    return queue;
}

using Image=std::shared_ptr<struct CGImage>;
constexpr size_t budget=64u<<20;
struct Tile {
    NSURL *url;
    CGRect bounds;
    double ppm;
    NSInteger level;
    int margin;
    size_t width,height;
    Image image;
    uint64_t touch=0;
    bool failed=false;
    size_t cost() const {return 4*width*height;}
};
struct Catalog {
    std::vector<Tile> tiles;
    std::array<std::vector<double>,7> scales;
    bool light=false;
};

// Tiles within a pyramid may cover only part of an island. Visit them front
// to back and retain the uncovered strips. This also avoids rasterising a
// magnified 2048 px overview behind four fully opaque interior tiles.
struct Coverage {
    // Preserve shared endpoints exactly. Repeated (max - min) + min after
    // fractional pans can leave a microscopic gap and redraw a full floor.
    struct Box {double l,b,r,t;};
    std::vector<Box> gaps;
    void reset(CGRect view){
        gaps.assign(1,{view.origin.x,view.origin.y,CGRectGetMaxX(view),CGRectGetMaxY(view)});
    }
    bool take(CGRect tile,std::vector<CGRect> *clips=nullptr) {
        bool used=false;
        for(size_t i=gaps.size();i-->0;){
            Box r=gaps[i];
            Box q={std::max(r.l,tile.origin.x),std::max(r.b,tile.origin.y),
                   std::min(r.r,CGRectGetMaxX(tile)),std::min(r.t,CGRectGetMaxY(tile))};
            if(q.l>=q.r || q.b>=q.t)continue;
            used=true;
            if(clips)clips->push_back(CGRectMake(q.l,q.b,q.r-q.l,q.t-q.b));
            gaps[i]=gaps.back();
            gaps.pop_back();
            if(r.l<q.l)gaps.push_back({r.l,r.b,q.l,r.t});
            if(q.r<r.r)gaps.push_back({q.r,r.b,r.r,r.t});
            if(r.b<q.b)gaps.push_back({q.l,r.b,q.r,q.b});
            if(q.t<r.t)gaps.push_back({q.l,q.t,q.r,r.t});
        }
        return used;
    }
};

bool number(id value) {
    return [value isKindOfClass:NSNumber.class] && std::isfinite([value doubleValue]);
}
bool valid(CGRect r) {
    return r.size.width>0 && r.size.height>0 && std::isfinite(r.origin.x) &&
        std::isfinite(r.origin.y) && std::isfinite(CGRectGetMaxX(r)) && std::isfinite(CGRectGetMaxY(r));
}

std::shared_ptr<Catalog> readIndex(NSURL *dir) {
    if(!dir)dir=[NSBundle.mainBundle.resourceURL URLByAppendingPathComponent:@"MapTiles" isDirectory:YES];
    if(!dir.fileURL)return {};
    NSURL *url=[dir URLByAppendingPathComponent:@"index.json" isDirectory:NO];
    NSData *bytes=[NSData dataWithContentsOfURL:url];
    if(!bytes.length || bytes.length>(8u<<20))return {};
    NSDictionary *root=[NSJSONSerialization JSONObjectWithData:bytes options:0 error:nullptr];
    if(![root isKindOfClass:NSDictionary.class] || (root[@"version"]&&![root[@"version"] isEqual:@1]))return {};
    NSArray *rows=root[@"tiles"];
    if(![rows isKindOfClass:NSArray.class] || rows.count>32000)return {};
    auto catalog=std::make_shared<Catalog>();
    catalog->light=[root[@"light"] isEqual:@YES];
    for(NSDictionary *row in rows){
        if(![row isKindOfClass:NSDictionary.class])continue;
        NSString *name=row[@"file"];
        NSArray *a=row[@"bounds"];
        if(![name isKindOfClass:NSString.class] || !name.length || name.length>255 ||
           [name containsString:@"/"] || [name hasPrefix:@"."] ||
           ![a isKindOfClass:NSArray.class] || a.count!=4 ||
           !number(a[0]) || !number(a[1]) || !number(a[2]) || !number(a[3]) ||
           !number(row[@"level"]) || !number(row[@"ppm"]) ||
           (row[@"gutter"]&&!number(row[@"gutter"])))continue;
        double x=[a[0] doubleValue],y=[a[1] doubleValue];
        CGRect r=CGRectMake(x,y,[a[2] doubleValue]-x,[a[3] doubleValue]-y);
        double level=[row[@"level"] doubleValue],ppm=[row[@"ppm"] doubleValue],pad=[row[@"gutter"] doubleValue];
        if(!valid(r) || level<0 || level>6 || level!=std::floor(level) ||
           ppm<.01 || ppm>128 || pad<0 || pad>16 || pad!=std::floor(pad))continue;
        double w=r.size.width*ppm,h=r.size.height*ppm;
        if(w<.5 || h<.5 || w>2048.5 || h>2048.5)continue;
        catalog->tiles.push_back({[dir URLByAppendingPathComponent:name isDirectory:NO],r,ppm,
            NSInteger(level),int(pad),size_t(std::round(w)+2*pad),size_t(std::round(h)+2*pad),{}});
    }
    if(catalog->tiles.empty())return {};
    std::stable_sort(catalog->tiles.begin(),catalog->tiles.end(),[](const Tile &a,const Tile &b){
        return a.level==b.level ? a.ppm<b.ppm : a.level<b.level;
    });
    for(auto &tile:catalog->tiles){
        auto &s=catalog->scales[tile.level];
        if(s.empty() || s.back()!=tile.ppm)s.push_back(tile.ppm);
    }
    return catalog;
}

// Materialise a tightly packed sRGB bitmap on the worker. An ImageIO source
// alone can defer colour conversion, file access and decompression until draw.
Image decode(NSURL *url,size_t w,size_t h) {
    CGImageSourceRef src=CGImageSourceCreateWithURL((__bridge CFURLRef)url,nullptr);
    if(!src)return {};
    if(CGImageSourceGetCount(src)!=1 || CGImageSourceGetStatusAtIndex(src,0)!=kCGImageStatusComplete){
        CFRelease(src);
        return {};
    }
    NSDictionary *info=CFBridgingRelease(CGImageSourceCopyPropertiesAtIndex(src,0,nullptr));
    CGImageRef image=nullptr;
    if([info[(__bridge NSString *)kCGImagePropertyPixelWidth] unsignedIntegerValue]==w &&
       [info[(__bridge NSString *)kCGImagePropertyPixelHeight] unsignedIntegerValue]==h)
        image=CGImageSourceCreateImageAtIndex(src,0,nullptr);
    CFRelease(src);
    if(!image)return {};
    auto cs=CGColorSpaceCreateWithName(kCGColorSpaceSRGB);
    auto ctx=CGBitmapContextCreate(nullptr,w,h,8,4*w,cs,
        kCGBitmapByteOrder32Little|CGBitmapInfo(kCGImageAlphaNoneSkipFirst));
    CGColorSpaceRelease(cs);
    if(!ctx){CGImageRelease(image);return {};}
    CGContextDrawImage(ctx,CGRectMake(0,0,w,h),image);
    CGImageRelease(image);
    Image out(CGBitmapContextCreateImage(ctx),CGImageRelease);
    CGContextRelease(ctx);
    return out;
}

size_t target(const std::vector<double> &steps,double scale) {
    // Nearest available density on a logarithmic scale, shifted slightly
    // toward fine line detail. Each floor can have different density steps.
    size_t i=0;
    while(i+1<steps.size() && std::sqrt(steps[i]*steps[i+1])<=scale*1.12)++i;
    return i;
}
}

@implementation KIXRelief {
    std::shared_ptr<Catalog> _catalog;
    std::vector<size_t> _visible,_wanted;
    struct Slice {size_t tile,offset,count;};
    std::vector<Slice> _paint;
    std::vector<CGRect> _clips;
    Coverage _area;
    size_t _used;
    uint64_t _frame;
    BOOL _busy,_pending;
    void (^_invalidate)(void);
}

- (instancetype)initWithDirectory:(NSURL *)directory invalidate:(void (^)(void))invalidate {
    if((self=[super init])){
        _invalidate=[invalidate copy];
        __weak KIXRelief *weakSelf=self;
        dispatch_async(loader(),^{ @autoreleasepool {
            if(!weakSelf)return;
            auto catalog=readIndex(directory);
            if(!catalog)return;
            dispatch_async(dispatch_get_main_queue(),^{
                KIXRelief *view=weakSelf;
                if(!view)return;
                view->_catalog=catalog;
                if(view->_invalidate)view->_invalidate();
            });
        }});
    }
    return self;
}

- (BOOL)lightPalette {return _catalog && _catalog->light;}

// Keep only one decode in flight. Every draw replaces the rest of the queue,
// including during a level switch or a fast pan across both islands.
- (void)loadNext {
    if(_busy)return;
    auto &tiles=_catalog->tiles;
    while(!_wanted.empty()){
        const size_t i=_wanted.back();
        _wanted.pop_back();
        auto &tile=tiles[i];
        if(tile.image || tile.failed)continue;
        _busy=YES;
        NSURL *url=tile.url;
        size_t width=tile.width,height=tile.height;
        __weak KIXRelief *weakSelf=self;
        dispatch_async(loader(),^{ @autoreleasepool {
            if(!weakSelf)return;
            auto image=decode(url,width,height);
            dispatch_async(dispatch_get_main_queue(),^{
                KIXRelief *view=weakSelf;
                if(!view)return;
                [view store:image at:i];
            });
        }});
        return;
    }
}

- (void)store:(const Image &)image at:(size_t)i {
    _busy=NO;
    auto &tiles=_catalog->tiles;
    auto &tile=tiles[i];
    tile.failed=!image;
    if(image && tile.touch==_frame){
        while(_used+tile.cost()>budget){
            Tile *victim=nullptr;
            for(auto &t:tiles)if(t.image && (!victim || t.touch<victim->touch))victim=&t;
            if(!victim)break;
            _used-=victim->cost();
            victim->image.reset();
        }
        tile.image=image;
        _used+=tile.cost();
    }
    // A failed detail can expose a previously hidden intermediate tile.
    if(tile.touch==_frame && _invalidate && !_pending){
        _pending=YES;
        __weak KIXRelief *weakSelf=self;
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW,12*NSEC_PER_MSEC),dispatch_get_main_queue(),^{
            KIXRelief *view=weakSelf;
            if(!view)return;
            view->_pending=NO;
            view->_invalidate();
        });
    }
    [self loadNext];
}

- (BOOL)drawInContext:(CGContextRef)ctx level:(NSInteger)level world:(CGRect)world
                 rect:(CGRect)rect backing:(CGFloat)backing {
    ++_frame;
    _wanted.clear();
    if(!_catalog || !ctx || level<0 || level>6 || !valid(world) || !valid(rect) ||
       !(backing>0) || !std::isfinite(backing))return NO;
    auto &tiles=_catalog->tiles;
    auto &steps=_catalog->scales;
    const double sx=rect.size.width/world.size.width,sy=rect.size.height/world.size.height;
    const double scale=std::max(sx,sy)*backing;
    if(!std::isfinite(scale) || !(sx>0) || !(sy>0))return NO;
    _visible.clear();
    for(size_t i=tiles.size();i-->0;){
        const auto &t=tiles[i];
        if(!t.failed && (!t.level || t.level==level) && CGRectIntersectsRect(world,t.bounds))
            _visible.push_back(i);
    }
    if(_visible.empty())return NO;
    size_t base=target(steps[0],scale),detail=level?target(steps[level],scale):0;
    auto eligible=[&](const Tile &t){return t.ppm<=steps[t.level][t.level?detail:base];};
    // Request only the best visible layer plus the small overview of each
    // island/floor. If the working set won't fit, step down uniformly.
    // The exterior and the floor have different geometry. A cached island
    // shows the roof over a room, so skip it for fully indoor viewports.
    bool coveredByFloor;
    for(;;){
        coveredByFloor=false;
        _area.reset(world);
        _wanted.clear();
        size_t cost=0;
        for(size_t i:_visible){
            auto &t=tiles[i];
            if(!t.level && coveredByFloor)break;
            if(!eligible(t))continue;
            if(!_area.take(t.bounds) && t.ppm!=steps[t.level].front())continue;
            cost+=t.cost();
            if(cost>budget)break;
            _wanted.push_back(i);
            if(t.level && _area.gaps.empty())coveredByFloor=true;
        }
        if(cost<=budget)break;
        if(base && level)--base;
        else if(detail)--detail;
        else if(base)--base;
        else break;
    }
    const bool wantFloor=!_wanted.empty() && tiles[_wanted.front()].level;
    for(size_t i:_wanted)tiles[i].touch=_frame;
    [self loadNext];

    _area.reset(world);
    _paint.clear();
    _clips.clear();
    for(size_t i:_visible){
        auto &t=tiles[i];
        // Leave the caller's vector floor visible during a cold switch.
        // A failed tile drops out of the next request and may fall back.
        if(!t.level && (coveredByFloor || (wantFloor && _paint.empty())))break;
        const auto start=_clips.size();
        if(t.image && eligible(t) && _area.take(t.bounds,&_clips))
            _paint.push_back({i,start,_clips.size()-start});
        if(_area.gaps.empty())break;
    }
    if(_paint.empty() || (coveredByFloor && !_area.gaps.empty()))return NO;
    CGContextSaveGState(ctx);
    CGContextClipToRect(ctx,rect);
    if(!_area.gaps.empty()){
        // Match the sea beyond the finite island image, including old bakes.
        if(_catalog->light)CGContextSetRGBFillColor(ctx,221./255.,236./255.,243./255.,1);
        else CGContextSetRGBFillColor(ctx,13./255.,33./255.,48./255.,1);
        CGContextFillRect(ctx,rect);
    }
    CGContextTranslateCTM(ctx,rect.origin.x,CGRectGetMaxY(rect));
    CGContextScaleCTM(ctx,sx,-sy);
    CGContextTranslateCTM(ctx,-world.origin.x,-world.origin.y);
    CGContextSetInterpolationQuality(ctx,kCGInterpolationLow);
    CGContextSetShouldAntialias(ctx,false);
    const auto ctm=CGContextGetCTM(ctx);
    for(auto it=_paint.rbegin();it!=_paint.rend();++it){
        const auto &tile=tiles[it->tile];
        CGContextSaveGState(ctx);
        // At the apron and shoreline an overview may be needed for just a
        // narrow edge of the viewport. Restrict the resampling to that edge.
        if(it->count==1)CGContextClipToRect(ctx,_clips[it->offset]);
        else CGContextClipToRects(ctx,_clips.data()+it->offset,it->count);
        // At native resolution a direct pixel copy preserves the cut lines.
        // Keep bilinear interpolation when rotating or changing scale.
        if(std::abs(ctm.b)+std::abs(ctm.c)<1e-8 &&
           std::abs(std::abs(ctm.a)-tile.ppm)+std::abs(std::abs(ctm.d)-tile.ppm)<1e-6)
            CGContextSetInterpolationQuality(ctx,kCGInterpolationNone);
        double pad=tile.margin/tile.ppm;
        CGContextDrawImage(ctx,CGRectInset(tile.bounds,-pad,-pad),tile.image.get());
        CGContextRestoreGState(ctx);
    }
    CGContextRestoreGState(ctx);
    return YES;
}
@end
