"""T1-facing print panels below the station cladding, seen from the bridges.

Layout and the closest post-renovation references (publication or page
dates, not assumed capture dates or proof of the exact 13 August rotation):
  2026-11-14 https://twobunnytravel.tw/nankai-railway/
  https://twobunnytravel.tw/wp-content/uploads/2026/11/nankai-railway-12.jpg
  2026-12-06 https://kaitechtrip.com/ja/japan/airport-kix
  https://kaitechtrip.com/images/steps/airport-kix-terminal-station-entrance.jpg
The earlier, unobstructed south end shows the luggage pictograms, white
arrows and narrow continuation around the corner.
  2022-03-16 https://www.dangan-lucky.com/entry/kix-access-rapiit-review
  https://cdn-ak.f.st-hatena.com/images/fotolife/d/dantra/20220315/20220315151546.jpg
  2024-04 https://en.thedeck.jp/blog/cjebue1qkghteqi2joidgcw3ledyh5-zgt6p
  https://images.squarespace-cdn.com/content/v1/647ec95c123d6727779606ed/1713859324287-BHFG4JI2I51QM12N2DMZ/IMG_6706.jpg
Winged case after the operator's 2019 station plan, p.1 (02_Nankai_Map).
  https://www.nankai.co.jp/sites/default/files/imce/pdf/library/traffic/jikoku/pdf/kansaiairport/kansaiairport_190329.pdf
  https://about.airporter.co.jp/nest
Opposite side detail identifies the truck and the four bags (June 2026).
  https://osakaguide.net/kansai-airport-to-osaka/
  https://v.osakaguide.net/wp-content/uploads/kansai-airport-to-osaka-baggage-delivery.jpg
Vehicle profile from Nankai. The opposing wedges in the rapi:t name
are clear in the operator's 30th anniversary release (2024-08-29).
  https://www.nankai.co.jp/news/240829_1.html
  https://www.nankai.co.jp/sites/default/files/2024-08/kanku30th_img02.jpg
  https://www.nankai.co.jp/traffic/express/rapit.html
  https://twobunnytravel.tw/wp-content/uploads/2026/11/nankai-railway-03.jpg

Dimensions, colour and contours are estimates. Small unreadable copy,
tariffs and QR codes are omitted. No source imagery or people in the art.
"""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

_SCALE = 3
_PAPER = '#FAF9F9'
_CARMINE = '#BF163F'
_RUBY = '#980B32'
_BLUE = '#153460'
_ORANGE = '#F5A128'
_ARIAL = 'Arial Bold.ttf'
_FUTURA = 'Futura.ttc'


@lru_cache(maxsize=12)
def _face(name, index):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name, 148, index=index)


def _scale(points):
    return tuple(round(v*_SCALE) for v in points)


def _curve(start, *steps):
    """Straight segments and cubic Beziers, in the poster's print grid."""
    out=[start]
    for step in steps:
        if len(step)==2:
            out.append(step)
            continue
        x,y=out[-1]
        a,b,c,d,e,f=step
        for k in range(1,19):
            t=k/18
            u=1-t
            out.append((x*u**3+3*a*t*u*u+3*c*t*t*u+e*t**3,
                        y*u**3+3*b*t*u*u+3*d*t*t*u+f*t**3))
    return out


class _Print:
    def __init__(self,w,h,colour):
        self.size=w,h
        self.im=Image.new('RGB',_scale(self.size),colour)
        self.d=ImageDraw.Draw(self.im)

    def finish(self):
        return self.im.resize(self.size,Image.Resampling.LANCZOS)

    def fill(self,points,colour):
        self.d.polygon([_scale(v) for v in points],colour)

    def line(self,points,colour,width):
        self.d.line([_scale(v) for v in points],colour,max(1,round(width*_SCALE)),joint='curve')

    def rect(self,box,colour,r=0):
        self.d.rounded_rectangle(_scale(box),r*_SCALE,colour)

    def oval(self,box,colour):
        self.d.ellipse(_scale(box),colour)

    def title(self,box,text,colour=_PAPER,name=_ARIAL,index=0,weight=0,shear=0.):
        font=_face(name,index)
        l,t,r,b=font.getbbox(text,stroke_width=weight)
        mask=Image.new('L',(r-l+2,b-t+2))
        ImageDraw.Draw(mask).text((1-l,1-t),text,font=font,fill=255,stroke_width=weight)
        if shear:
            shift=round(shear*mask.height)
            mask=mask.transform((mask.width+shift,mask.height),Image.Transform.AFFINE,
                                (1,shear,-shift,0,1,0),Image.Resampling.BICUBIC)
        x,y,right,bottom=_scale(box)
        mask=mask.crop(mask.getbbox()).resize((right-x,bottom-y),Image.Resampling.LANCZOS)
        self.im.paste(colour,(x,y,right,bottom),mask)


def _wing(p,x,y,w):
    # Normalised on a 100 x 120 square grid. The wheels and split feathers
    # stay open even on the small near-entrance panel.
    def path(*steps):
        pts=[(x+w*u/100,y+w*v/100) for u,v in _curve(*steps)]
        p.line(pts,_PAPER,w*.029)
    path((59,45),(51,19,61,14,66,41))
    path((63,27),(59,7,69,6,72,33))
    path((68,14),(66,-23,86,27,87,52),(100,56,99,61,94,79),
         (87,107),(83,119,74,118,64,116),(44,108),(32,104,34,92,35,84))
    path((86,52),(79,50,86,44,72,42),(66,41,67,45,64,44),
         (54,41,44,40,42,50))
    path((22,50),(1,38,-4,22,9,30),(22,39,30,45,46,51),
         (68,60,66,75,51,81),(33,89,2,82,15,74))
    path((24,60),(1,52,-6,28,15,45))
    path((30,72),(8,69,-1,49,13,55))
    path((47,46),(62,47,82,53,83,62),(85,69,78,98,73,106),(71,110,69,112,66,112))
    path((65,47),(75,50,77,49,70,46))
    path((40,107),(36,112,43,115,45,109))
    path((63,116),(61,122,68,123,69,117))


def _nest(p,x,y,w):
    _wing(p,x,y,w*.295)
    # Rounded letters with dots on the x-height and an arrow on the t.
    def pt(u,v):
        return x+w*(.322+u*.00655),y+w*(.078+v*.00655)
    def stroke(*steps):
        path=[pt(a,b) for a,b in _curve(*steps)]
        p.line(path,_PAPER,w*.025)
        for a,b in (path[0],path[-1]):
            p.oval((a-w*.0125,b-w*.0125,a+w*.0125,b+w*.0125),_PAPER)
    stroke((1,29),(1,9),(1,13),(8,5,17,6,17,15),(17,25),(17,30,19,29,22,27))
    stroke((32,25),(51,12,37,2,31,13),(26,25,38,36,47,24))
    stroke((71,11),(67,4,53,9,59,16),(61,19,72,16,71,24),(70,31,60,31,57,24))
    stroke((86,1),(86,21),(86,32,98,33,98,21),(98,18))
    stroke((81,9),(99,9),(93,3))
    for u in (25,52,77):
        p.oval((*pt(u-1.95,16),*pt(u+1.95,19.9)),_PAPER)


def _case(p,x,y,r,storage=False):
    def point(u,v):
        return x+r*u*.01,y+r*v*.01
    def rect(box,colour,rounding=0):
        p.rect((*point(*box[:2]),*point(*box[2:])),colour,r*.01*rounding)
    def oval(box,c):
        p.oval((*point(*box[:2]),*point(*box[2:])),c)
    def shape(*steps):
        p.fill([point(*v) for v in _curve(*steps)],_CARMINE)
    rect((0,0,100,100),_PAPER,9)
    if storage:
        rect((14,48,86,52),_CARMINE)
        for u,v in ((15,7),(53,55)):
            oval((u+7,v,u+24,v+23),_CARMINE)
            oval((u+10,v+3,u+21,v+20),_PAPER)
            shape((u,v+34),(u+2,v+13),(u+29,v+13),(u+31,v+34))
        for u,v in ((52,11),(14,59)):
            rect((u+11,v,u+23,v+13),_CARMINE,3)
            rect((u+14,v+2,u+20,v+11),_PAPER)
            rect((u,v+6,u+34,v+30),_CARMINE,2)
    else:
        shape((27,32),(32,15),(36,11),(70,11),(73,14),(73,35),(27,35))
        shape_window=[point(u,v) for u,v in ((32,24),(35,15),(39,15),(39,24))]
        p.fill(shape_window,_PAPER)
        for u in (34,65):
            oval((u-5,30,u+5,40),_CARMINE)
        rect((40,44,60,59),_CARMINE,4)
        rect((44,48,56,60),_PAPER,1)
        rect((19,54,81,90),_CARMINE,4)
        for u in (28,69):
            rect((u,54,u+3,90),_PAPER)


def _arrow(p,x,y,w,h):
    a=x+w
    p.fill(((x,y+.24*h),(a-h*.71,y+.24*h),(a-h*.91,y),
            (a-h*.70,y),(a,y+.5*h),(a-h*.70,y+h),
            (a-h*.91,y+h),(a-h*.71,y+.76*h),(x,y+.76*h)),_PAPER)


def _hotel(p,x,y,w):
    def at(u,v):
        return x+w*u/300,y+w*v/300
    def shape(points):
        p.fill([at(u,v) for u,v in points],_CARMINE)
    # Airport silhouette and twin hotel towers flank the label.
    shape(((1,7),(5,7),(10,11),(29,6),(31,8),(15,15),(5,14)))
    shape(((9,3),(11,3),(20,10),(16,12)))
    shape(((0,25),(32,22),(34,11),(39,11),(42,23),(48,25)))
    shape(((278,25),(280,9),(286,9),(286,4),(296,4),(296,24),(300,24),(300,26)))
    p.title((*at(53,6),*at(143,21)),'AIRPORT',_CARMINE)
    p.title((*at(183,6),*at(272,21)),'HOTEL',_CARMINE)
    shape(((147,14),(155,8),(155,12),(170,12),(170,8),(178,14),(170,20),(170,16),
           (155,16),(155,20)))
    shape(((156,2),(174,5),(168,27),(151,24)))
    for u in (158,162,166,170):
        p.line([at(u,5),at(u-4,23)],_PAPER,w/270)


def _wordpair(p,x,y,w,h,storage=False):
    p.title((x,y,x+w,y+h),'BAGGAGE',weight=1)
    p.title((x,y+h*1.13,x+w,y+h*2.13),'STORAGE' if storage else 'DELIVERY',weight=1)


def _red(stock=False):
    # Twin campaign panels share the same upper arrow and print grid.
    p=_Print(480,240,_CARMINE)
    for i in (0,1):
        start=42+i*267-int(stock)*84
        p.line(_curve((start,-8),(start+217,105,start+176,165,start-1,268)),
               '#CA2046',11)
    if stock:
        _arrow(p,0,9,336,61)
        p.title((151,30,312,48),'Service Counter',_RUBY)
        _nest(p,342,16,125)
        _case(p,47,82,138,True)
        _wordpair(p,238,104,222,32,True)
    else:
        _arrow(p,0,9,469,61)
        _hotel(p,56,23,307)
        _case(p,59,85,134)
        _wordpair(p,266,83,194,30)
        # The city service line is legible in the 2026 reverse view.
        p.title((267,176,460,185),'SAME DAY DELIVERY in OSAKA CITY','#5A1124')
    return p.finish()


def _corner():
    # The front edge of an advertisement wrapping the end column.
    p=_Print(64,320,_CARMINE)
    _arrow(p,0,18,62,72)
    p.title((4,47,40,54),'Service',_RUBY)
    p.title((4,56,40,62),'Counter',_RUBY)
    _case(p,9,110,46)
    _wordpair(p,8,165,48,8)
    p.line(((8,191),(56,191)),'#E98B98',.8)
    _wing(p,16,219,32)
    return p.finish()


def _arrowhead(p,x,y,h,colour):
    p.fill([(x+h*a,y+h*b) for a,b in ((-.66,0),(-.49,0),(0,.5),(-.49,1),
                                        (-.66,1),(-.18,.5))],colour)


def _rail(p,w,h):
    # Nankai's orange wall strip above the JR side of the approach.
    p.rect((0,0,w,h),_ORANGE)
    p.rect((0,0,w,h*.31),_PAPER)
    x=.053*h
    p.fill([(x+a*h,.044*h+b*h) for a,b in ((.02,.131),(.184,0),(.155,.23))],'#F29B2C')
    p.fill([(x+a*h,.044*h+b*h) for a,b in ((.2,0),(.36,.137),(.165,.23))],'#C03963')
    p.title((.476*h,h*.073,1.58*h,h*.25),'NANKAI',_BLUE,shear=.2)
    p.rect((0,h*.365,w*.566,h*.718),'#884227')
    p.line(((w*.57,h*.373),(w,h*.373)),'#BB5C25',h*.036)
    p.line(((w*.57,h*.707),(w,h*.707)),'#BB5C25',h*.036)
    for i,tone in enumerate(('#462933',_PAPER,'#372332',_ORANGE)):
        _arrowhead(p,w-2-h*.128*i,0,h,tone)


def _transfer():
    p=_Print(496,248,_CARMINE)
    p.line(_curve((38,69),(281,100,36,196,516,232)),'#CE2748',11)
    _rail(p,496,69)
    _case(p,18,83,117)
    _wordpair(p,142,94,169,26)
    _nest(p,361,86,117)
    _arrow(p,141,159,344,44)
    p.title((161,174,362,187),'Service Counter',_RUBY)
    return p.finish()


def _entry():
    p=_Print(240,240,_CARMINE)
    p.rect((0,0,240,68),_PAPER)
    _arrowhead(p,215,0,68,'#DF4C2B')
    p.title((63,27,158,43),'NANKAI',_BLUE,shear=.22)
    _case(p,13,85,59,True)
    _wordpair(p,85,90,137,18,True)
    p.line(((17,164),(221,164)),'#F57E8D',.9)
    _nest(p,70,179,114)
    return p.finish()


def _tint(p,outline,base,*lights):
    """Cobalt enamel with long, soft reflections in the printed train image.
    Each highlight follows its own major axis in the small poster grid.
    """
    x0=max(0,int(min(t[0] for t in outline))-1)
    y0=max(0,int(min(t[1] for t in outline))-1)
    w=int(max(t[0] for t in outline))+2-x0
    h=int(max(t[1] for t in outline))+2-y0
    y,x=np.ogrid[y0:y0+h,x0:x0+w]
    x=x.astype('f')
    y=y.astype('f')
    a=np.empty((h,w,3),'f')
    a[:]=base
    for u,v,rx,ry,slope,rgb in lights:
        d=np.exp(-((x-u)/rx)**2-((y-v-(x-u)*slope)/ry)**2)
        for ch,weight in enumerate(rgb):
            a[:,:,ch]+=d*weight
    layer=Image.fromarray(np.clip(a,0,255).astype('uint8')).resize(_scale((w,h)),Image.Resampling.BICUBIC)
    mask=Image.new('L',layer.size)
    ImageDraw.Draw(mask).polygon([_scale((i-x0,j-y0)) for i,j in outline],255)
    p.im.paste(layer,_scale((x0,y0)),mask)


def _rapit():
    p=_Print(576,288,_ORANGE)
    _rail(p,576,86)
    p.rect((0,111,576,172),_PAPER)
    p.rect((0,248,576,288),_BLUE)
    # Low, foreshortened view on the station ad. Windows recede to the
    # left while the bulbous cab projects above the orange strip.
    cab=_curve((0,143),(330,28),(374,8,424,-10,465,39),
               (495,70,523,155,546,246),(427,240),(232,212,111,203,0,202))
    _tint(p,cab,(6,24,60),
          (154,101,232,50,-.31,(0,44,96)),(266,65,186,5,-.36,(58,81,84)),
          (72,163,313,9,.038,(2,14,48)),(327,69,41,61,-.35,(7,52,71)),
          (323,139,49,5,-.17,(34,60,92)),(375,208,118,69,-.22,(2,46,90)),
          (410,154,24,68,0,(3,102,86)),(486,92,34,104,.13,(9,54,80)),
          (515,108,27,17,-.11,(45,91,117)))
    p.line(cab[:20],'#9AC8DC',1.16)
    p.line(((22,148),(310,47)),'#5D95C8',.97)
    p.line(((17,162),(296,85)),'#18437C',.92)
    for j in range(15):
        s=1/(1+.16*j)
        x=32+235*s
        y=139-65*s
        r=7.3*s
        p.oval((x-r,y-r*2.02,x+r,y+r*2.02),'#6192C3')
        r*=.82
        p.oval((x-r,y-2*r,x+r,y+2*r),'#183C7B')
        p.oval((x-r*.79,y-r*1.8,x+r*.48,y+r*1.54),'#ADD3EA')
        p.line(((x-r*.61,y+r*.23),(x+r*.39,y-r*.86)),'#E1EAF5',1.)
    for x in (282,301,305):
        p.line([(x,47),(x+5,155)],'#133462',.93)
    # The characteristic chrome rib, oval windows and three faired lamps.
    p.fill(_curve((399,10),(465,4,502,86,516,134),(499,108),(467,93),
                  (453,35,439,17,399,10)),'#F1EEDF')
    p.line(_curve((409,10),(466,11,498,89,516,134)),'#B8CCE1',3.3)
    p.fill(_curve((347,22),(336,46,329,92,358,137),(365,124),
                  (354,81,355,58,366,18)),'#09182D')
    for k in range(3):
        x,y=((342,54),(341,79),(348,106))[k]
        p.line(((x-37,y+5),(x-23,y-1),(x,y-5)),'#3868A5',2.1)
        p.line(((x-37,y+5),(x-10,y+3),(x,y+4)),'#7EA1CE',1.)
        p.oval((x-6,y-6,x+6,y+6),'#051629')
        p.oval((x-4,y-4,x+4,y+4),'#CBD9DE')
        p.oval((x-4,y-2,x+3,y+4),'#FAFCE8')
    dome=_curve((393,13),(372,17,366,33,355,56),(344,97,375,125,409,126),
                (452,126,480,108,470,83),(462,51,444,7,393,13))
    _tint(p,dome,(3,14,38),
          (418,35,50,35,0,(6,75,121)),(408,78,37,36,0,(10,98,104)),
          (404,79,18,6,-.075,(42,92,75)),(382,109,45,5,.19,(1,32,66)),
          (456,100,23,17,-.5,(1,33,48)))
    p.line(dome[10:39],'#09273F',3.)
    p.oval((358,43,371,78),'#1B2F4B')
    p.oval((360,44,369,74),'#32618B')
    glass=_curve((374,36),(387,26,418,25,438,34),(449,41,456,57,457,66),
                 (437,63,404,63,372,70),(370,54,371,45,374,36))
    _tint(p,glass,(18,42,69),
          (396,52,17,38,0.,(10,73,113)),(431,35,12,23,0.,(14,52,85)),
          (435,52,9,2,-.42,(60,87,106)))
    p.line(glass[:20],'#88B6CF',1.27)
    p.line(glass[36:56],'#17263A',2.46)
    p.line(_curve((421,28),(438,40,445,58,445,65)),'#192844',2.56)
    p.line(_curve((382,35),(382,42,390,55,409,64)),'#4488A0',1.7)
    p.line(_curve((374,42),(377,56,387,60,396,65)),'#23598E',1.4)
    p.line(_curve((451,41),(456,52,459,60,463,66)),'#5592B5',2.)
    p.line(_curve((392,125),(450,143,480,116,494,105)),'#426899',1.17)
    p.line(_curve((430,129),(485,141,513,116,512,119)),'#154F7D',1.3)
    for j in range(4):
        x=489+6*j
        y=130+25*j
        p.oval((x-2.3,y-2.3,x+2.3,y+2.3),'#447399')
        p.oval((x-1.85,y-2.2,x+1.77,y+1.04),'#112446')
    # Angled Namba caption and the opposing triangular dots in rapi:t.
    p.title((19,135,350,204),'Namba','#081735',_FUTURA,2,shear=.19)
    p.title((17,132,348,201),'Namba',_PAPER,_FUTURA,2,shear=.19)
    p.title((391,185,461,222),'rapi',_PAPER,'Arial Bold.ttf',weight=1)
    p.title((476,185,490,215),'t',_PAPER)
    p.fill(((465,195),(473,195),(469,202)),_PAPER)
    p.fill(((465,215),(473,215),(469,208)),_PAPER)
    return p.finish()


def panels():
    """One RGB print per opening, in T1-facing observer order from left to right."""
    return {'st_street_rapit': _rapit(), 'st_street_transfer': _transfer(),
            'st_street_entry': _entry(), 'st_street_return': _corner(),
            'st_street_delivery': _red(), 'st_street_storage': _red(True)}
