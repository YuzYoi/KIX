"""Installed Kansai graphics and decoration, redrawn for the 13 August tour.

The summer noren is shown gathered at both ends on site, hung flat by
the fabric maker. The brush paths and weave below are original approximations.
https://www.kawashimaselkon.co.jp/case/other-floor-materials/1501/
https://travelmagazine.jp/airport-lounge/kix-lounge-kansai/
https://www.azusasekkei.co.jp/work/view/707
The wall at the entry and the reception artwork are visible at
https://www.nomurakougei.co.jp/en/achievements/page/kansai-international-airport-kix-lounge-kansai/
The August gallery is a temporary SK-II LXP installation, 21 July–13 August.
The dark moss miniature and the cabinet arrangement are interpretive.
https://www.sina.cn/news/detail/5324137574697605.html
https://flyteam.jp/airport/kansai-international-airport/lounge/review/1148
"""
from math import pi, cos, sin
from random import Random
import numpy as np
from PIL import Image, ImageDraw
from immigration_signs import fit
from airside_signs import _title, LATIN, THIN, TYPE
from canyon_signs import JA_BOOK

PARCHMENT='#F3EDDE'
GOLD='#C9AA72'
SMOKE='#402E23'


def _stipple(im,seed,amount,cloth=False):
    rng=np.random.default_rng(seed)
    w,h=im.size
    y,x=np.mgrid[:h,:w]
    n=rng.normal(0,amount,(h,w))
    if cloth:
        n+=1.5*np.sin(y*2.6)+2*np.sin(x*2.8)
        n+=6*np.sin(x*2*pi*36/w+np.sin(9*y/h+x*.094))
        n+=5*np.sin(x*2*pi*58/w+np.cos(y*.02+x*.017))
    return Image.fromarray(np.clip(np.asarray(im)+n[...,None],0,255).astype('uint8'))


def _noren():
    # Thin filaments break at each brush tip. The entire length uses one UV
    # ribbon. Gathering geometry determines which portions remain visible.
    rng=Random(20260813)
    im=Image.new('RGB',(1536,512),PARCHMENT)
    d=ImageDraw.Draw(im)
    def brush(a,b,c,size,col):
        r=int(size*.5)
        for i in range(-r,r+1):
            k=i/r
            start=rng.uniform(-.12,.12)
            end=1-.125*abs(k)+rng.uniform(-.13,.12)
            p=[]
            for j in range(15):
                t=start+(end-start)*j/14
                x=(1-t)**2*a[0]+2*(1-t)*t*b[0]+t*t*c[0]
                y=(1-t)**2*a[1]+2*(1-t)*t*b[1]+t*t*c[1]
                dx=(1-t)*(b[0]-a[0])+t*(c[0]-b[0])
                dy=(1-t)*(b[1]-a[1])+t*(c[1]-b[1])
                w=(.64+.34*sin(t*3.3))*i/(dx*dx+dy*dy)**.5
                p.append(((x-dy*w)*2,(y+dx*w)*2))
            tone=tuple(min(255,max(0,int(v+rng.gauss(0,6)))) for v in col)
            d.line(p,tone,5)
    verm=(208,45,33)
    orange=(228,91,32)
    green=(19,121,82)
    deep=(10,61,73)
    turquoise=(5,130,141)
    ochre=(244,187,28)
    for stroke in (
        ((-14,18),(76,130),(34,252),66,verm),
        ((36,6),(116,72),(46,205),71,orange),
        ((94,-20),(90,51),(69,198),44,ochre),
        ((129,-32),(108,86),(145,239),51,turquoise),
        ((208,-12),(177,91),(112,222),60,deep),
        ((183,5),(197,97),(258,215),37,verm),
        ((390,-22),(292,63),(233,273),80,deep),
        ((475,-20),(368,117),(331,220),64,green),
        ((392,0),(377,101),(235,262),46,verm),
        ((408,-4),(408,113),(357,212),25,green),
        ((496,-12),(434,85),(449,257),33,turquoise),
        ((487,-6),(475,45),(511,142),29,deep),
        ((544,13),(553,66),(623,230),60,ochre),
        ((612,-36),(596,59),(557,211),69,turquoise),
        ((720,-30),(648,47),(625,213),64,green),
        ((779,-14),(735,99),(757,238),63,ochre),
        ((772,35),(719,113),(656,267),58,deep),
        ((716,109),(734,174),(743,260),29,verm),
    ):brush(*stroke)
    for x,y,col in ((9,84,orange),(181,4,verm),(288,16,ochre),(425,131,ochre),
                    (542,10,verm),(584,65,ochre),(744,73,green)):
        for i in range(12):
            a=x+rng.uniform(-10,10)+sin(i*1.2)*4
            b=y+i*5+rng.uniform(-2,2)
            r=rng.uniform(1.4,4.9)
            d.ellipse(tuple(e*2 for e in (a-r,b-r,a+r,b+r)),col)
    return _stipple(im.resize((768,256),Image.Resampling.LANCZOS),26,6,True)


def _rake():
    # Raked lines of three orientations in the plasterwork. Fine gradients
    # stay in the diffuse sheet. The crest is raised in the 3D wall itself.
    h,w=384,352
    y,x=np.mgrid[:h,:w]
    u,v=x/(w-1),1-y/(h-1)
    wave=.39-.076*np.cos(3.93*u+.19)
    rim=wave+.302
    rings=np.hypot((u-.794)*.99,v-.203)
    ridge=np.where(v<wave, np.sin(x*2.56), np.sin((v-wave)*879))
    ridge=np.where(v>rim,np.sin(y*2.682),ridge)
    ridge=np.where(rings<.175,np.sin(rings*973),ridge)
    shade=np.where(v<wave,5.,np.where(v>rim,3.,-8.))
    shade-=23*np.exp(-((v-wave+.012)/.018)**2)
    shade+=14*np.exp(-((v-rim+.008)/.021)**2)
    shade+=7*np.exp(-((rings-.173)/.009)**2)
    rgb=np.array((209,204,192))+(shade+20*ridge)[...,None]
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))


def _abstract():
    # Four angled strata of gold leaf and mineral blues on black lacquer.
    h,w=120,368
    y,x=np.mgrid[:h,:w]
    u,v=x/w,y/h
    rng=np.random.default_rng(201)
    a=np.sin(x*.25+y*.53)*.33+np.cos(x*.087-y*.19)*.36
    a+=np.cos(x*.66-y*.72)*.32+np.sin(x*.1-y*.23)*.2
    a+=rng.normal(0,.31,(h,w))
    rgb=np.broadcast_to(np.array((24.,24.,24.)),(h,w,3)).copy()
    for i,(x0,y0,rx,ry,col) in enumerate((
            (.33,.43,.26,.40,(93,110,107)),(.26,.50,.16,.24,(153,128,89)),
            (.38,.52,.21,.17,(41,86,111)),(.86,.63,.24,.12,(68,108,123)),
            (.92,.37,.11,.11,(181,143,83)),(.40,.60,.19,.054,(206,171,106)))):
        b=((u-x0)/rx)**2+((v-y0-(u-x0)*1.32+.09*np.sin(u*9))/ry)**2
        pick=b<1+a*.20
        rgb[pick]=np.array(col)+a[pick,None]*45
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))


def _gallery():
    w,h=152,248
    im=Image.new('RGB',(w,h),'#1D2C22')
    d=ImageDraw.Draw(im)
    fit(im,(24,24,128,47),'SK-II  LXP',TYPE/'Supplemental/Didot.ttc',GOLD)
    fit(im,(18,63,134,69),'K I X    L O U N G E    K A N S A I',THIN,PARCHMENT)
    d.line((36,81,116,81),GOLD)
    _title(d,(76,95),'7.21     –     8.13',11,PARCHMENT,THIN)
    for x,y,w,h in ((53,121,20,95),(81,115,22,98),(22,190,26,31),(98,190,34,40)):
        d.ellipse((x-3,y+h-4,x+w+5,y+h+3),'#0C1711')
        d.rounded_rectangle((x,y,x+w,y+h),3,'#F5F1E3')
        d.rounded_rectangle((x+2,y,x+w-5,y+h-1),2,'#FFFDF2')
        d.line((x,y+h*.29,x+w,y+h*.29),'#BEB6A6')
        d.line((x,y+h*.79,x+w*.7,y+h*.72,x+w,y+h*.52),'#D1AC54')
        d.line((x+3,y,x+7,y+8,x+6,y+17),'#C1A156')
        _title(d,(x+w*.5,y+h*.44),'LXP',6,'#937C37',THIN)
    return _stipple(im,207,4)


def _guide(marked,seat):
    im=Image.new('RGB',(504,80),'#704E3A')
    d=ImageDraw.Draw(im)
    for i in range(2):
        x=252*i
        marked(im,x+16,15,114,50,i==0)
        seat(im,x+146,18,45)
        if i==0:
            d.line((x+233,53,x+207,27),PARCHMENT,5)
            d.line((x+230,27,x+207,27,x+207,49),PARCHMENT,5)
        else:
            d.line((x+201,40,x+237,40),PARCHMENT,5)
            d.line((x+220,24,x+237,40,x+220,56),PARCHMENT,5)
    return im


def _tiles():
    # Small brass-edged cards share one atlas and one low-gloss finish.
    im=Image.new('RGB',(384,192),SMOKE)
    d=ImageDraw.Draw(im)
    for i,tag in enumerate(('IN','EXIT','Reception','North Side','South Side','Free Wi-Fi')):
        a,b=(i%2)*192,(i//2)*64
        d.rectangle((a+6,b+5,a+185,b+58),outline=GOLD)
        if i<2:
            fit(im,(a+80,b+20,a+139,b+43),tag,THIN,PARCHMENT)
            s=(1,-1)[i]
            d.line((a+39,b+32,a+61,b+32),PARCHMENT,2)
            d.line((a+50,b+23,a+50+s*11,b+32,a+50,b+41),PARCHMENT,2)
        elif i<5:
            fit(im,(a+34,b+21,a+158,b+41),tag,THIN,PARCHMENT)
            s=-1 if i==3 else 1
            x=a+93+s*78
            d.line((x-s*8,b+23,x,b+31,x-s*8,b+39),PARCHMENT,2)
        else:
            _title(d,(a+96,b+33),tag,26,PARCHMENT,THIN)
    return im


def signs(marked,seat):
    plaque=Image.new('RGB',(324,98),'#483020')
    marked(plaque,43,14,238,71,c='#FFFDF8')
    return {'lounge_print_noren':_noren(),
            'lounge_panel_sand':_rake(),
            'lounge_lit_kansai':plaque,
            'lounge_panel_mineral':_abstract(),
            'lounge_panel_queue':_tiles(),
            'lounge_panel_foyer':_guide(marked,seat),
            'lounge_print_gallery':_gallery(),
            'lounge_film_kansai_directory':_directory(marked),
            'lounge_panel_gates':_gates()}


def _directory(marked):
    """Horizontal directory near the gallery. Schematic, north on the left.

    Photographed position and destinations, April 2026:
    https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
    """
    im=Image.new('RGB',(548,302),'#312720')
    d=ImageDraw.Draw(im)
    marked(im,25,18,205,62)
    gold='#BD914B'
    # Fit the two lounge lobes to the local walls rather than inventing
    # a new entrance between the stair lobby and North Side.
    def p(x,y):return round(14+(x+40.8)*4.45),round(98+(94.46-y)*3.17)
    def shape(pts,c=gold):
        d.polygon([p(x,y) for x,y in pts],c,outline=PARCHMENT,width=1)
    def line(*pts):
        d.line([p(x,y) for x,y in pts],PARCHMENT,1)
    def title(x,y,s,size=12):
        _title(d,p(x,y),s,size,PARCHMENT,THIN)
    shape([(-40.8,94.46),(8,94.46),(8,83.76),(-5.9,83.76),(-5.9,65.2),
           (4.6,65.2),(4.6,75.3),(39.6,75.3),(39.6,53.2),(10.4,53.2),
           (10.4,35.2),(-13.6,35.2),(-13.6,53.2),(-40.8,53.2)])
    dark='#5B4231'
    shape([(-40.8,55.),(-34.4,55.),(-38.,67.),(-36.,79.5),(-40.8,81.)],dark)
    shape([(39.6,56.),(36.4,56.),(36.4,72.8),(39.6,72.8)],dark)
    shape([(4.,53.),(10.4,53.),(10.4,59.),(4.,59.)],dark)
    line((-13.60,53),(-2.6,53),(-2.6,40),(-13.60,40))
    line((10.4,53),(1.3,53),(1.3,40),(10.4,40))
    line((-2.6,45),(-13.6,45))
    line((12.7,75.3),(12.7,64.),(9.5,64.))
    line((-40.50,59),(-11.7,59),(-11.7,53))
    for x in (-28.,-23.,-18.):line((x,53.3),(x,59))
    title(-22,75,'North Side',18)
    title(24.,65.,'South Side',16)
    title(-33.,65,'Buffet',10)
    title(32.,72,'Buffet',10)
    title(-.65,73.1,'Entry',10)
    title(-8.,37.4,'WC',10)
    title(5.95,37.4,'WC',10)
    title(5.95,46.9,'Shower',9)
    title(-6.89,49.6,'Smoking',9)
    title(-.12,88.8,'Massage',9)
    title(-16.,55.65,'Private',9)
    title(7.1,56,'Gallery',8)
    x,y=p(2.3,64.7)
    d.polygon(((x,y-5),(x-5,y+4),(x+5,y+4)),PARCHMENT)
    for j,(name,sub) in enumerate((('You are here','現在地'),('Reception','レセプション'),
            ('Restrooms','お手洗い'),('Shower Room','シャワールーム'),
            ('Locker','ロッカー'),('Telephone Booth','電話ブース'),
            ('Work Space','ワークスペース'),('Nursing Room','授乳室'),
            ('Massage','マッサージ'),('Copy Machine','コピー機'))):
        y=21+j*27
        if j:d.rectangle((383,y-4,390,y+3),outline=GOLD)
        else:d.polygon(((387,y-6),(382,y+3),(392,y+3)),PARCHMENT)
        d.text((401,y-8),name,font=_type(14),fill=PARCHMENT,anchor='lt')
        d.text((402,y+8),sub,font=_type(8,JA_BOOK),fill='#CEBA9E',anchor='lt')
    return im


def _type(size,face=THIN):
    from immigration_signs import font
    return font(face,size)


def _gates():
    """Walking estimates under the April 2026 display. No synthetic QR."""
    im=Image.new('RGB',(352,102),'#37281F')
    d=ImageDraw.Draw(im)
    for j,(a,b,t) in enumerate(((1,14,15),(15,26,10),(27,38,15))):
        x=j*114+62
        _title(d,(x,17),'GATE',14,PARCHMENT,LATIN)
        for s,q in ((-1,a),(1,b)):
            u=x+s*21
            d.rounded_rectangle((u-14,31,u+14,55),3,'#E5B938')
            _title(d,(u,43),str(q),16,'#29221D',LATIN)
        _title(d,(x,42),'–',14,PARCHMENT,LATIN)
        _title(d,(x,73),'About  '+str(t)+' min.',13,PARCHMENT,THIN)
    d.line((10,85,342,85),'#867361')
    _title(d,(176,94),'No boarding announcements.',10,PARCHMENT,THIN)
    return im
