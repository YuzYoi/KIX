"""Two independent 2F forecourt prints. Recomputed locally at cook time.

The door-D view and the August article showing door E set the margins and
the bottle positions. A silk camellia replaces the portrait on the D print.
Fine copy that cannot be resolved is omitted. All curves, shading, type and
ink are drawn here. The photos and campaign artwork are not inputs.

https://kaigai-note.com/kansai-airport-terminal1-map/
https://plaza.rakuten.co.jp/worldspan/diary/202608120003/
https://corp.shiseido.com/jp/news/detail.html?n=00000000004136
"""
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFont


W, H = 960, 480
INK = '#201f24'
RED = '#af001b'


def _rgb(value):
    return np.array(list(bytes.fromhex(value)), dtype=np.float32)


def _mix(a, b, k):
    return a+(b-a)*k[..., None]


def _unit(x):
    return np.clip(x, 0, 1)


def _glow(x):
    return np.exp(-x*x)


def _paste(canvas, area, tone, opacity):
    p = canvas[area]
    p[:] = _mix(p, tone, _unit(opacity))


def _paper():
    y, x = np.ogrid[:H, :W]
    shade = _unit((y-196)/297)**2
    sky = _mix(_rgb('f6f5f6'), _rgb('d5d5d8'), shade)
    light = 6*_glow((x-720)/244)*_glow((y-245)/146)
    return (sky+light[..., None]).astype(np.float32)


@lru_cache(maxsize=4)
def _face(weight):
    if weight == 'ja':
        return ImageFont.truetype(str(next(Path('/System/Library/Fonts').glob('*角* W5.ttc'))), 74)
    return ImageFont.truetype('/System/Library/Fonts/Avenir Next.ttc', 74, index=weight)


def _text(image, xy, size, copy, color=INK, face=5, spacing=0):
    f = _face(face)
    layer = Image.new('L', (round(f.getlength(copy)+spacing*len(copy))+40, 160))
    draw = ImageDraw.Draw(layer)
    at = 10
    for char in copy:
        draw.text((round(at), 18), char, fill=255, font=f)
        at += f.getlength(char)+spacing
    mask = layer.crop(layer.getbbox()).resize(size, Image.Resampling.LANCZOS)
    image.paste(color, xy, mask)


def _wordmark(image, xy, size, color=INK):
    """Long diagonal first stroke and clean counterforms at the atlas mip."""
    layer = Image.new('L', (1092, 176))
    d = ImageDraw.Draw(layer)
    def curve(a,b,c,e):
        return [(round((1-t)**3*a[0]+3*t*(1-t)**2*b[0]+3*t*t*(1-t)*c[0]+t**3*e[0]),
                 round((1-t)**3*a[1]+3*t*(1-t)**2*b[1]+3*t*t*(1-t)*c[1]+t**3*e[1]))
                for t in (i/50 for i in range(51))]
    # An independent, calligraphic initial.
    d.polygon(curve((0,149),(134,231),(83,-79),(218,22))+
              curve((218,22),(86,-55),(152,257),(0,149)),255)
    d.polygon(curve((0,149),(41,166),(56,150),(69,131))+
              curve((69,131),(45,169),(26,169),(0,149)),255)
    def bar(x, y=28, w=17, h=136):
        d.rectangle((x, y, x+w-1, y+h-1), fill=255)
    for x in (208, 300, 353, 727):
        bar(x)
    bar(208, 90, 104, 10)
    d.line(curve((502,46),(461,17),(413,34),(413,59))+
           curve((413,59),(413,95),(507,84),(507,129))+
           curve((507,129),(507,167),(447,172),(405,144)),255,13,joint='curve')
    bar(551)
    for y, w in ((28,122),(90,110),(154,122)):
        bar(551,y,w,10)
    d.rounded_rectangle((793,28,921,163), 64, fill=255)
    d.rounded_rectangle((793,38,904,153), 55, fill=0)
    d.rectangle((793,28,857,163),fill=255)
    d.rectangle((810,38,857,153),fill=0)
    d.ellipse((946,25,1089,166), fill=255)
    d.ellipse((964,34,1071,157), fill=0)
    image.paste(color, xy, layer.resize(size, Image.Resampling.LANCZOS))


def _copy(image):
    _text(image, (28,31), (177,22), 'ULTIMUNE', face=2, spacing=1)
    _text(image, (29,61), (175,7), 'POWER INFUSING SERUM', spacing=12)
    # Known product name only, in lieu of the unreadable promotional copy.
    _text(image, (28,97), (60,7), 'SHISEIDO', face=2, spacing=10)
    _text(image, (28,110), (195,10), 'アルティミューン™ パワライジング セラム', face='ja')
    _text(image, (28,126), (38,9), '美容液', face='ja', spacing=20)
    _text(image, (28,189), (194,15), 'FAST. SLOW. FREE.', face=2, spacing=4)
    _wordmark(image, (23,384), (235,37))
    _text(image, (68,429), (143,10), 'GINZA TOKYO', spacing=28)
    ImageDraw.Draw(image).rectangle((0,470,W,H), fill=RED)


def _bottle(canvas, left, top, width, height, split_at):
    """Two red lacquer surfaces separated by a dark, shallow meniscus."""
    area = np.s_[top:top+height, left:left+width]
    y, x = np.mgrid[0:height,0:width].astype(np.float32)
    y = (y+.5)/height
    x = (x+.5)/width
    # The cap is higher on the right. The body has a rounder, wider heel.
    split = split_at + .012*(x-.47)**2
    cap = y < split
    u = (x-.499-.028*_glow(y/.09))*2
    shoulder = np.maximum(0, (.105-y-.011*u)/.105)
    heel = np.maximum(0, (y-.932)/.068)
    radial = (u/(.934+.060*y+.008*(~cap)))**2 + shoulder**2 + heel**2
    coverage = .5 + (.993-radial)*(width/4)
    depth = _unit((y-split_at)*1.76)
    shine = .22-.065*_glow(y/.08)+.042*_glow((y-.42)/.27)
    bright = _glow((x-shine)/.195)
    body = _mix(_rgb('740313'), _rgb('d20923'), _unit(depth+.17*bright))
    body += _rgb('0b1b1d')*_glow((y-.867)/.15)[...,None]
    body += _rgb('13121d')*_glow((x-.78)/.16)[...,None]
    lid = _mix(_rgb('680619'), _rgb('ca0b2a'), bright)
    lid += _rgb('4d2138')*(_glow((x-.92)/.11)*_glow((y-.32)/.23))[...,None]
    tone = np.where(cap[...,None],lid,body)
    # Vertical strip-box reflection, red rim and light refracted at the base.
    highlight = .49*_glow((x-shine)/.077)*_glow((y-.38)/.25)
    highlight += .25*_glow((x-.292)/.023)*_glow((y-.21)/.17)
    highlight += .46*_glow((x-.064)/.031)*_glow((y-.69)/.28)
    highlight += .40*_glow((x-.924)/.063)*_glow((y-.61)/.23)
    highlight += .72*_glow((radial-.83)/.17)*_glow((y-.038)/.055)
    highlight += .57*_glow((y-.966+.036*u*u)/.057)*_glow((x-.5)/.42)
    highlight += .32*_glow((y-.987+.019*u*u)/.011)
    tone = _mix(tone,_rgb('ffded6'),_unit(highlight))
    shade = .63*_glow((y-split)/.009)+.64*_glow((radial-.97)/.068)
    shade += .25*_glow((x-.175)/.105)*_glow((y-.669)/.165)
    shade += .21*_glow((x-.772)/.022)*_glow((y-.578)/.217)
    shade += .47*_glow((x-.04)/.025)*_glow((y-.235)/.31)
    tone = _mix(tone,_rgb('440919'),_unit(shade))
    tone = _mix(tone,_rgb('ffdaca'),.47*_glow((y-split-.009)/.0023))
    _paste(canvas,area,tone,coverage)


def _label(image,left,top,w,h,split_at):
    x = left+round(w*.14)
    y = top+round(h*(split_at+.022))
    _wordmark(image,(x,y),(round(w*.69),round(w*.12)),'#fff1e4')
    _text(image,(x,y+int(w*.175)),(round(w*.65),round(w*.081)),'ULTIMUNE','#ffefda')
    _text(image,(x,y+int(w*.297)),(round(w*.70),5),'POWER INFUSING SERUM','#ffefda')


# Each petal is a curved, tapered local surface. The veins follow its fold.
SCARLET = ('360509','ae0615','f74652')
RUBY = ('220411','800609','fa2658')
PEARL = ('6b2631','de525f','ffe4dd')
TEA = ('703b3f','dfaca0','fff2e6')
BRONZE = ('342025','996558','e7c29c')
BONE = ('956863','f2d3bd','fff7ef')
SLATE = ('170f1e','383242','967070')


def _petal(canvas, root, tip, radius, bow, pigment, light=0):
    cx, cy = root
    tx, ty = tip
    pad = radius+abs(bow)+5
    x0 = max(0, int(min(cx,tx)-pad))
    y0 = max(0, int(min(cy,ty)-pad))
    x1 = min(W, int(max(cx,tx)+pad))
    y1 = min(H, int(max(cy,ty)+pad))
    y, x = np.ogrid[y0:y1, x0:x1]
    x, y = (x-cx).astype(np.float32), (y-cy).astype(np.float32)
    a, b = tx-cx, ty-cy
    length = (a*a+b*b)**.5
    u = (a*x+b*y)/(length*length)
    v = (a*y-b*x)/length
    t = _unit(u)
    v = v - bow*np.sin(t*pi)
    reach = radius*(.41+.88*t)*np.sqrt(4*t*(1-t))
    f = v/(reach+.01)
    z = f + .23*np.cos(5*t+light) + light*.3
    breadth = 1+.044*np.sin(t*16+light)+.013*np.sin(t*31)
    seam = np.minimum((reach*breadth-abs(v)),length*(1-u))
    deep, mid, rim = map(_rgb,pigment)
    # Soft double folds, progressively finer rays near the opening.
    veil = .48*t+.29+.39*np.sin(z*4.35+t*1.74+light)
    veil += .19*np.cos(z*8-t*2.3)+.10*np.sin(14*z+4*t)
    veil += .046*np.sin(38*z+3*t)+.021*np.sin(112*z+t)
    gleam = .18*_glow((seam-2.5)/2.8)+.26*_glow((z+.24)/.096)*t
    sheen = _unit(veil-1.0+gleam+.42*t*t)
    cloth = _mix(_mix(deep,mid,_unit(veil)),rim,sheen)
    _paste(canvas,np.s_[y0:y1,x0:x1],cloth,seam+.5)


def _spline(knots, length):
    """Catmull-Rom interpolation on uniform stations, with clamped ends."""
    a = np.pad(np.array(knots,dtype=np.float32),1,mode='edge')
    s = np.arange(length,dtype=np.float32)*(len(knots)-1)/length
    j = s.astype(np.int32)
    t = (s-j).astype(np.float32)
    p, q, r, w = (a[j+i] for i in range(4))
    return q+.5*t*(r-p+t*(2*p-5*q+4*r-w+t*(3*(q-r)+w-p)))


def _silk(canvas, x, centres, widths, pigment, wave=0., opacity=1.):
    """Fanned ink in the E print, satin folds in the D print."""
    span = W-x
    z, r = _spline(centres,span), _spline(widths,span)
    y0 = max(0,int((z-r).min()-10))
    y1 = min(H,int((z+r).max()+10))
    t = np.arange(span,dtype=np.float32)/span
    v = np.arange(y0,y1,dtype=np.float32)[:,None]-z
    f = v/np.maximum(1.,r)
    uv = f+.155*np.sin(t*18+wave)
    deep, mid, rim = map(_rgb,pigment)
    fold = .54+.52*np.cos(5*uv+wave+4*t)+.27*np.sin(t*25+3*uv)
    fold += .06*np.sin(49*uv+7*t)+.037*np.sin(91*uv)
    sheen = _glow((uv+.715)/.094)*.55 + .35*_glow((uv-.86)/.062)
    silk = _mix(_mix(deep,mid,_unit(fold)),rim,_unit(fold-1+sheen))
    alpha = _unit(.5+r-abs(v))*_unit(t*15)
    _paste(canvas,np.s_[y0:y1,x:],silk,opacity*alpha)


def _east(canvas):
    # Narrow wash above the red stream. At the right edge the white ground
    # remains visible between the five groups of bristles.
    _silk(canvas,510,(261,156,73,120,148,108,65),(0,29,22,4,2,1,1),RUBY,1.4,.86)
    _silk(canvas,567,(234,126,63,137,126,104,96),(0,24,15,8,1,3,1),BRONZE,-.2,.74)
    _silk(canvas,490,(262,170,94,116,150,137,105),(0,28,33,28,11,7,3),SCARLET,1.6,.92)
    _silk(canvas,528,(210,139,84,175,176,159,143),(0,24,20,9,3,5,1),SLATE,1.5,.78)
    _silk(canvas,470,(276,216,152,180,192,166,126),(0,27,24,8,2,3,2),RUBY,.3)
    _silk(canvas,524,(302,380,332,303,347,376,363),(0,8,9,7,4,6,5),RUBY,1.4)
    _silk(canvas,531,(298,342,391,353,353,352,308),(0,15,10,3,7,2,4),SCARLET,-1.1,.88)
    _silk(canvas,536,(292,377,340,300,311,326,254),(0,14,4,1,2,1,7),SLATE,2.2,.68)
    _silk(canvas,410,(278,279,205,190,215,235,234,197),
          (0,61,44,16,6,6,20,5),SCARLET,.2)
    _silk(canvas,428,(289,273,244,238,248,268,244,215),
          (0,48,41,31,37,32,39,23),('130a1e','8e0a12','e24b4a'),1.2)
    _silk(canvas,485,(291,267,251,247,259,283,256,226),
          (0,46,44,35,31,27,21,14),('110419','551023','cf393d'),2.1,.88)
    _silk(canvas,458,(304,284,244,259,262,284,279,231),
          (0,30,28,28,23,29,16,9),('330216','990905','ec4b49'),2.8,.82)
    # Stray dry-brush lines, kept fine enough to dissolve at bridge distance.
    rng = Random(813)
    for row in [(246,160,55,114,143,115,67), (244,152,121,155,163,130,88),
                (171,184,149,199,185,114,102), (286,307,242,230,260,230,194),
                (312,341,311,307,341,330,286)]:
        for i in range(4):
            points = [v+rng.uniform(-22,22) for v in row]
            weights = [rng.uniform(.42,2.25) for _ in row]
            _silk(canvas,558,points,weights,RUBY,i,.19+i*.075)
    for end,r,bow,pigment,shift in [
            ((449,482),8,-18,RUBY,0), ((576,505),7,20,SLATE,0),
            ((458,444),84,-11,RUBY,.6), ((535,357),49,17,SCARLET,1.),
            ((398,104),75,-14,SCARLET,.2), ((549,53),71,8,PEARL,-1),
            ((680,44),51,-8,RUBY,.4), ((668,120),60,-30,SCARLET,1.),
            ((670,172),45,-19,RUBY,2.), ((293,215),70,-2,SCARLET,-.1),
            ((308,389),64,17,SCARLET,1.1), ((552,375),70,-39,RUBY,1.)]:
        _petal(canvas,(484,301),end,r,bow,pigment,shift)
    # Tapered filaments emerge from the illuminated centre around the heel.
    rng = Random(2608)
    for i in range(31):
        angle = rng.uniform(-1.1,-.20)
        length = rng.uniform(68,168)
        _petal(canvas,(495,295),(498+length*cos(angle),289+length*sin(angle)),
               rng.uniform(1.3,5.2),rng.uniform(-17,11),PEARL,i*.9)
    y, x = np.ogrid[:H,:W]
    bloom = _glow((x-469)/110)*_glow((y-308)/24)
    _paste(canvas,np.s_[:,:],_rgb('ffb1a2'),.91*bloom)


def _west(canvas):
    # A warm silk flower and its loose ribbons keep the relative areas of
    # warm grey, champagne and near-black in the left-hand advertisement.
    _silk(canvas,284,(363,284,330,204,284,322,353),(0,35,17,52,18,6,0),SLATE)
    _silk(canvas,343,(105,195,268,134,231,338,298),(0,32,15,43,19,4,0),BRONZE)
    _silk(canvas,306,(230,219,282,136,230,355,294),(0,20,16,62,34,10,0),BONE,-.4)
    _silk(canvas,330,(374,290,382,410,330,409,472),(0,11,35,100,29,11,0),SLATE,1.8)
    _silk(canvas,434,(474,414,228,287,382,376,300),(0,46,73,41,22,3,0),TEA,.3)
    for end,r,bow,pigment,light in [
            ((382,355),65,-15,BRONZE,1), ((420,72),55,-27,TEA,.9),
            ((740,20),83,30,BRONZE,.3), ((650,490),77,-14,SLATE,.4),
            ((529,35),76,13,TEA,.9), ((748,55),94,-21,TEA,.2),
            ((794,309),70,32,BRONZE,.4), ((642,418),69,32,BRONZE,.1),
            ((342,308),82,11,SLATE,.8), ((597,102),78,-9,BRONZE,.3),
            ((709,256),39,4,BONE,-1.), ((521,298),37,-8,BRONZE,1.)]:
        _petal(canvas,(588,229),end,r,bow,pigment,light)
    rng = Random(621)
    for i in range(25):
        a = 2*i*pi/25
        length = rng.uniform(28,65)
        _petal(canvas,(585,229),(585+length*cos(a),229+.64*length*sin(a)),
               rng.uniform(2,7),5,BONE,i*.5)


def panels():
    prints = {}
    for door, motif, bottle in (('D',_west,(816,118,92,362,.308)),
                                ('E',_east,(434,34,104,288,.424))):
        canvas = _paper()
        motif(canvas)
        _bottle(canvas,*bottle)
        image = Image.fromarray(np.clip(np.rint(canvas),0,255).astype('uint8'))
        _label(image,*bottle)
        _copy(image)
        prints['st_frame_'+door] = image
    return prints
