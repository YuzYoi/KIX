"""Printed service placards inside KIX Lounge Kansai.

https://quirrow.wordpress.com/2026/12/19/kix-lounge-kansai/
The placard outside the nursery gives the angle and number of booths.
https://rtwtabizuki.com/airportlounge/33167/
The second information panel shows the shower and accessible-room layout.
The three independent private rooms are listed by the operator:
https://www.kansai-airport.or.jp/en/service/business/kixlounge
Text and diagrams are redrawn. Small lettering, finish and margins estimated.
"""
from math import pi,sin,cos
from random import Random
from PIL import Image,ImageDraw
import numpy as np
from airside_signs import _title, THIN, LATIN
from canyon_signs import JA_BOOK
from immigration_signs import fit
INK='#382217'
LIGHT='#F4EDDB'
BRASS='#C7AB7C'


def _face(w,h):
    a=Image.new('RGB',(w,h),INK)
    d=ImageDraw.Draw(a)
    d.rectangle((1,1,w-2,h-2),outline='#664538')
    return a,d


def _nursery():
    im,d=_face(193,183)
    _title(d,(113,17),'Nursing Room',16,LIGHT,THIN)
    _title(d,(82,34),'授乳室',11,LIGHT,JA_BOOK)
    d.ellipse((32,9,39,16),LIGHT)
    d.line(((34,19),(27,25),(22,25)),LIGHT,4)
    d.line(((34,17),(39,24),(38,36)),LIGHT,5)
    d.line(((16,32),(31,32)),LIGHT,3)
    d.rectangle((13,18,17,26),outline=LIGHT)
    def line(points,w=1):d.line(points,fill=LIGHT,width=w,joint='curve')
    line([(47,146),(19,146),(19,49),(119,49),(174,101),(109,146),(87,146)],2)
    line([(19,68),(87,68),(101,85)])
    line([(37,146),(37,68)])
    line([(88,70),(119,49)])
    line([(97,106),(144,72)])
    line([(118,139),(106,125)])
    for y in (86,113,133):line([(19,y),(37,y)])
    d.rounded_rectangle((24,92,34,105),3,outline=LIGHT)
    for x in (53,69):d.ellipse((x,55,x+8,63),outline=LIGHT)
    for x,y in ((116,70),(145,99)):
        d.ellipse((x-8,y-8,x+8,y+8),outline=LIGHT)
        d.ellipse((x-18,y+6,x-12,y+12),outline=LIGHT)
    for j in range(10):line([(44+2*j,143),(47+2*j,147)])
    d.polygon(((94,154),(88,165),(100,165)),LIGHT)
    _title(d,(141,159),'You are here',11,LIGHT,THIN)
    _title(d,(126,171),'現在地',8,LIGHT,JA_BOOK)
    return im


def _private():
    im,d=_face(154,58)
    _title(d,(77,18),'Private Room',17,LIGHT,THIN)
    _title(d,(77,41),'プライベートルーム',12,LIGHT,JA_BOOK)
    return im


def _jackets():
    """The timber shelf holds face-out booklets. Only the formats, spines
    and colours can be read. Use original covers without attributing titles
    to the facility. https://tabinekotei.com/2025open-kixloungekansai/
    """
    im=Image.new('RGB',(168,144))
    d=ImageDraw.Draw(im)
    rng=Random(145)
    for i,c in enumerate(('#A9C2BA','#E5C6A6','#BBC8D1','#BDD2A6','#E2D98D','#D0AB9C')):
        u,v=i%3*56,i//3*72
        ink=('#335759','#6C3743','#34485C','#4D6430','#A46C25','#8D514F')[i]
        d.rectangle((u,v,u+55,v+71),LIGHT if i%2 else c)
        d.line((u+3,v+3,u+3,v+68),ink)
        d.rectangle((u+7,v+17,u+51,v+50),c if i%2 else LIGHT)
        x=u+rng.randrange(15,37)
        d.ellipse((x,v+21,x+11,v+32),'#C78351')
        for j in range(3):
            points=[(u+7,v+49)]
            for k in range(12):
                points.append((u+7+4*k,v+round(31+6*j+4*sin(k*.71+j+i*.93))))
            d.polygon(points+[(u+51,v+49)],(ink,c,ink)[j])
        d.rectangle((u+23,v+8,u+48,v+11),ink)
        d.line((u+12,v+13,u+48,v+13),ink)
        for j in range(3):
            d.line((u+9,v+54+j*3,u+rng.randrange(26,50),v+54+j*3),ink)
        d.rectangle((u+39,v+64,u+49,v+66),ink)
    return im


def _stone():
    # A long pale slab in the office. Nested low frequency bands trace
    # branching mineral inclusions in the edge-to-edge laminate.
    size=(268,74)
    y,x=np.mgrid[:size[1],:size[0]]
    rng=np.random.default_rng(991)
    u=x+.73*y
    z=rng.normal(0,1.37,x.shape)
    for j in range(11):
        a=rng.uniform(-.7,1.2)
        c=rng.uniform(0,321)
        f=x+a*y-c
        for k in (.044,.147,.317,.948):
            f=f+np.sin(.78*y*k+u*k*rng.uniform(-.35,.26)+k*j)*.314/k
        z-=rng.uniform(8,27)*np.exp(-.37*f*f)
        z-=rng.uniform(0,9)*np.exp(-.017*f*f)
    z+=3.38*np.cos(.039*u+np.sin(.16*y))+.79*np.cos(u*.35)
    rgb=np.array((235.,230.,222.))+z[...,None]
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))


def signs():
    return {**service(),
            'lounge_panel_nursing':_nursery(),
            'lounge_panel_reserved':_private(),
            'lounge_print_booklets':_jackets(),
            'lounge_film_carrara':_stone(),
            'lounge_way_glassblock':_block()}


def _block():
    """Six stretcher-bond glass units by eleven courses, one artwork repeat.

    Pale bands inside each casting and a shallow mottled trough are visible
    in the installer view of South Side. The physical outside of this stack
    carries a separate profiled, optically clear cover. Only the backing is
    luminous. https://www.nomurakougei.co.jp/en/achievements/page/kansai-international-airport-kix-lounge-kansai/
    """
    w,h=264,143
    y,x=np.mgrid[0:h,0:w]
    rng=np.random.default_rng(616)
    row=y//13
    u=x+(row%2)*22
    v=y%13
    k=(u//44)%6
    dx=u%44
    # Different flows in the middle and at either edge of a moulded unit.
    rib=rng.normal(size=(11,6))[row,k]
    f=.34*rib+.38*np.sin(.68*u+row)+.128*np.sin(1.32*u+v*.7)
    q=np.maximum(np.minimum(dx,43-dx),.25)
    veining=np.minimum(v,12-v)
    # Highlights are strongest in the lower rows against the black plinth.
    value=150+21*row/10+18*rib+17*np.sin(2.13*v+f*3.08)
    value+=rng.normal(0,12,(h,w))+16*np.sin(f+v*2.03+dx*.171)
    value-=24*np.exp(-((veining-2.+f)/1.2)**2)
    value+=67*np.exp(-((veining-.76)/.62)**2)
    value+=53*np.exp(-((q-1.72)/.93)**2)
    value+=11*np.sin(dx*.51+rib*1.3)
    value=np.where((dx==0)|(v==0),185-.5*rib,value)
    value+=17*np.cos(3.14*x*2/w+.43)**4
    rgb=np.stack([.774*value+.004*dx,.943*value+18,1.03*value+42],axis=2)
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))


def _numbers():
    # The white numbers sit directly above the four rotary wheels. The
    # digits on the two inferred end doors simply continue the visible
    # sequence. 01/07/13 and 49/54 are clearly readable on the two runs.
    im=Image.new('RGB',(240,108))
    d=ImageDraw.Draw(im)
    for i in range(60):
        u,v=(i%10)*24,i//10*18
        c='#554138' if i+1 in (4,10,16,25,34,52,57) else '#A07855'
        d.rectangle((u,v,u+23,v+17),c)
        _title(d,(u+12,v+9),f'{i+1:02}',12,LIGHT,LATIN)
    return im


def _room_nos():
    im=Image.new('RGB',(120,68),'#B38C64')
    d=ImageDraw.Draw(im)
    for i in range(8):
        _title(d,(15+(i%4)*30,17+i//4*34),str(i+1),23,INK,THIN)
    return im


def _cord():
    im,d=_face(134,94)
    for j in range(2):
        x=10+61*j
        d.rectangle((x,31,x+54,80),outline=BRASS)
        d.rectangle((x+15,35,x+38,54),outline=LIGHT)
        d.rectangle((x+17,42,x+25,45),LIGHT)
        d.rectangle((x+29,37,x+35,51),outline=LIGHT)
        if j:
            d.line(((x+16,51),(x+5,46),(x+5,35),(x+15,35)),LIGHT)
        else:
            d.arc((x+11,45,x+42,66),0,177,LIGHT)
        _title(d,(x+28,73),['Lock','Open'][j],8,LIGHT,THIN)
    _title(d,(67,10),'Locker',12,LIGHT,LATIN,width=123)
    _title(d,(67,22),'手荷物ロッカー',8,LIGHT,JA_BOOK)
    return im


def _shower_hours():
    # Placement, colour and hours on the small sign in the April 2026
    # photograph. A dated record of the placard, not live information.
    im,d=_face(168,121)
    d.arc((11,13,39,40),177,325,LIGHT,3)
    d.line((11,25,11,36),LIGHT,3)
    d.line((28,24,42,14),LIGHT,3)
    for i in range(4):
        d.line((32+i*3,25-i*2,36+i*4,35-i*2),LIGHT)
    _title(d,(101,21),'Shower Room',16,LIGHT,THIN)
    _title(d,(101,38),'シャワールーム',11,LIGHT,JA_BOOK)
    d.line((9,53,158,53),BRASS)
    _title(d,(84,71),'OPEN   06:00 – 23:00',14,LIGHT,THIN)
    d.line((9,85,158,85),BRASS)
    _title(d,(84,101),'受付   Reception',12,LIGHT,JA_BOOK)
    return im


def _jade():
    # Reconstruct the broad arc, not the original textile print. Physical
    # pleats in the model carry the local lighting and gathered silhouette.
    w,h=132,231
    im=Image.new('RGB',(w,h),'#063D3D')
    d=ImageDraw.Draw(im)
    rng=Random(343)
    for i in range(49):
        x0=rng.uniform(87,121)
        x1=rng.uniform(1,100)
        wob=rng.uniform(-21,6)
        c=rng.choice(('#D9B245','#AE8831','#E4C96A','#BD9836'))
        t0=rng.randrange(53) if i%2 else 0
        t1=rng.randrange(140,247) if i%2==0 else h
        for j in range(t0,min(t1,h),2):
            t=j/h
            u=x0+(x1-x0)*(1-(1-t)**1.72)+wob*sin(t*pi)
            if rng.random()>.16:
                d.line((u,j,u-1,j+2),c,1)
            if rng.random()>.94:
                d.ellipse((u-2,j-2,u+1,j+2),c)
    pix=np.asarray(im).astype('float32')
    sh=np.random.default_rng(367)
    cloth=sh.normal(0,2.7,(h,w,1))+sh.normal(0,2.1,(1,w,1))
    return Image.fromarray(np.clip(pix+cloth,0,255).astype('uint8'))


def _wet_map():
    """Small floor plan, read looking away from the apron.

    The opposed 1–5 and 6–8 shower doors, intermediate WCs, accessible
    rooms and smoking door are traceable at full scale in the published
    photograph. Fixtures act as symbols only. Line breaks denote openings.
    """
    im,d=_face(330,252)
    def line(*xy,w=1,c=LIGHT):d.line(xy,c,w,joint='curve')
    def rect(l,b,r,t):d.rectangle((l,b,r,t),outline=LIGHT)
    def label(x,y,s,size=11):_title(d,(x,y),s,size,LIGHT,THIN)
    def person(x,y,skirt=False):
        d.ellipse((x-2,y-8,x+2,y-4),LIGHT)
        if skirt:d.polygon(((x-2,y-3),(x+2,y-3),(x+4,y+4),(x-4,y+4)),LIGHT)
        else:d.rectangle((x-3,y-3,x+3,y+2),LIGHT)
        for s in (-1,1):line((x+s,y+1),(x+s,y+7),w=2)
    def access(x,y):
        d.arc((x-6,y-1,x+4,y+9),0,292,LIGHT,2)
        d.ellipse((x-3,y-9,x,y-6),LIGHT)
        line((x-1,y-4),(x,y+1),(x+4,y+1),(x+7,y+6),w=2)
    _title(d,(83,16),'Information',20,LIGHT,THIN)
    _title(d,(76,33),'施設ご案内',11,LIGHT,JA_BOOK)
    line((11,48),(137,48),(137,57),(176,57),(176,48),(318,48),
         (318,105),(243,105),(243,217),(193,217),(193,196),
         (172,196),(172,239),(142,239),(142,223),(129,223),
         (129,105),(11,105),(11,48))
    for s in (0,1):
        for j in range(4):
            for k in range(2):
                if s and k:continue
                x=(11 if not s else 266)+j*13
                y=48+35*k
                rect(x,y,x+13,y+22)
                d.ellipse((x+4,y+6,x+9,y+13),outline=BRASS)
                line((x+1,y+21),(x+6,y+17),c=BRASS)
    for i in range(2):
        x=66+108*i
        for j in range(6):
            rect(x+10*j,94,x+10*j+8,100)
        line((x,89),(x+59,89))
    for i in range(6):
        x=251+i*11
        d.arc((x,91,x+9,101),180,360,LIGHT)
    line((130,105),(130,74),(112,74))
    line((171,105),(171,74),(187,74))
    person(112,61,True)
    person(199,61)
    for i in range(1,6):
        y=105+(i-1)*23
        line((40,y),(40,y+23),(68,y+23),(68,y+18))
        line((68,y),(68,y+5))
        label(54,y+12,str(i),13)
    for y in (105,138,179,199,220):line((84,y),(116,y))
    line((116,105),(116,222),(84,222))
    for i,y in enumerate((121,188,210)):label(99,y,['8','7','6'][i],13)
    line((84,105),(84,113))
    line((84,131),(84,160),(108,160),(108,179))
    line((96,160),(96,179))
    person(90,169,True)
    person(102,169)
    d.arc((68,130,80,146),183,342,LIGHT,2)
    for i in range(3):line((74+i*2,141),(72+i*4,146))
    for i in range(2):
        y=105+35*i
        line((171,y),(209,y),(209,y+35),(171,y+35))
        line((171,y),(171,y+6))
        line((171,y+28),(171,y+35))
        access(185,y+17)
        rect(198,y+9,206,y+16)
    line((212,105),(212,177))
    line((212,190),(212,217))
    line((218,153),(234,153),w=2)
    line((228,148),(226,145),(229,143),(226,139))
    d.polygon(((156,233),(150,244),(162,244)),BRASS)
    label(218,236,'You are here',10)
    return im


def service():
    return {'lounge_panel_cubbies':_numbers(),
            'lounge_panel_locker':_cord(),
            'lounge_panel_shower_no':_room_nos(),
            'lounge_panel_shower_time':_shower_hours(),
            'lounge_print_jade':_jade(),
            'lounge_panel_facilities':_wet_map()}
