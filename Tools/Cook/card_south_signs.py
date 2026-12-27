"""Offline surfaces for the membership lounge between gates 22 and 23.

The clock, photographs, buffet labels and enamel pictograms are redrawn from the documented fixtures. No photos
are packed into the scene. The aircraft prints are original night studies.
https://b0y0.com/blog/articles/76  (25 April 2026)
https://rtwtabizuki.com/airportlounge/39645/
https://neopoint-travel.com/airportlounge/kix-airside-lounge
https://ci159.com/kix-airside-lounge-202308/
Menu examples and controls are indicative. A dated information slide on
the column sets stands in for broadcast video. Clock and departure data
come from the same project archive as the other T1 flight boards.
"""
from math import pi, cos, sin
import numpy as np
from PIL import Image, ImageDraw
from airside_signs import _title, LATIN, THIN, TYPE, JAPANESE
from flightboards import DEPS, DATA, DAY, DIGITS, BOOK, put

FILTER=Image.Resampling.LANCZOS
WHITE='#F8F6EF'
BLACK='#262630'
SILVER='#CCD2D4'
SCRIPT=TYPE/'Supplemental/SnellRoundhand.ttc'


def _rgb(array):
    return Image.fromarray(np.clip(array,0,255).astype(np.uint8))


def _sky(i):
    """The three framed photographic subjects depicted as small prints."""
    w,h=540,360
    y,x=np.indices((h,w))
    s=(y/h)[...,None]
    sky=np.array([22.,30.,61.])+s*np.array([80.,96.,132.])
    for j in range(6):
        v=57+j*44+np.sin(x*.011+.6*j)*24+np.cos(x*.004+j)*48
        field=np.exp(-.5*((y-v)/(8+3*j))**2)
        sky+=field[...,None]*np.array([19.,15.,17.])*(-.86 if j%2 else .87)
    g=np.random.default_rng(600+i)
    if i==0:
        # White disc and irregular blue-grey maria on an indigo ground.
        r=np.hypot(x-278,y-167)
        sky*=.69
        shade=np.zeros_like(r)
        for j in range(36):
            a,b=g.uniform(170,387),g.uniform(52,278)
            shade+=g.uniform(-55,7)*np.exp(-((a-x)**2+(b-y)**2)/g.uniform(40,820))
        f=np.clip((124-r)*.88,0,1)[...,None]
        sky=sky*(1-f)+(np.array([235.,229.,226.])+shade[...,None])*f
        sky+=np.exp(-.5*(r/127.)**2)[...,None]*16
    else:
        sky+=np.exp(-((x-(251 if i==1 else 406))**2+(y-234)**2)/8802)[...,None]*94
        sky[y>279]*=.31
    im=_rgb(sky+g.normal(0,5,(h,w,1)))
    d=ImageDraw.Draw(im)
    if i==1:
        for k in range(22):
            for s in (-1,1):
                u=270+s*(33+k*8)
                d.ellipse((u-1,275+k*3,u+2,278+k*3),'#FBCEAE')
        d.polygon([(82,162),(260,190),(270,120),(281,190),(462,162),
                   (463,170),(292,207),(248,207),(82,170)],'#283046')
        d.ellipse((246,166,294,223),'#252A3C')
        for x in (195,345):
            d.ellipse((x-15,192,x+15,222),'#202940')
            d.ellipse((x-11,196,x+11,218),'#151826')
        for x in (83,228,312,461):
            d.ellipse((x-4,181 if 120<x<400 else 160,x+4,188 if 120<x<400 else 167),'#F7EBD0')
    if i==2:
        for j in range(38):
            x,y=g.integers(0,539),g.integers(280,305)
            d.rectangle((x,y,x+2,y+2),'#ECC19E')
        for j in range(18):
            x,y=g.integers(0,410),g.integers(317,359)
            d.line((x,y,x+g.integers(10,110),y),'#545978',2)
        d.polygon([(321,143),(419,127),(423,133),(329,153),
                   (303,184),(286,186),(295,150),(244,134),
                   (248,129),(297,143),(163,149),(162,144)],'#303750')
    return im.resize((180,120),FILTER)


def _time():
    p=Image.new('RGB',(336,336),'#C68E60')
    d=ImageDraw.Draw(p)
    for i in range(12):
        a=i*pi/6
        d.line((168+123*sin(a),168-123*cos(a),168+148*sin(a),168-148*cos(a)),BLACK,6)
    h,m=map(int,DATA['asOf'].split(':'))
    for f,r,t in (((h+m/60)/12,84,12),(m/60,121,8)):
        a=2*pi*f
        d.line((168,168,168+r*sin(a),168-r*cos(a)),BLACK,t)
    d.ellipse((157,157,179,179),'#785237')
    return p.resize((112,112),FILTER)


def _board():
    # Landscape FIDS in the white gallery and over the service credenza.
    out=Image.new('RGB',(768,432),'#172641')
    d=ImageDraw.Draw(out)
    d.rectangle((0,0,767,57),'#15202E')
    put(d,20,29,170,'国際線出発',28,WHITE,JAPANESE)
    put(d,191,29,213,'Departures',26,WHITE,LATIN)
    put(d,406,29,203,DAY,21,SILVER,THIN,'right')
    put(d,619,29,122,DATA['asOf'],35,'#F2D684',DIGITS,'right')
    for a,b,label in ((18,106,'時刻'),(144,144,'便名'),(308,263,'行先'),(660,97,'搭乗口')):
        put(d,a,78,b,label,20,'#C5DCED',BOOK)
    for i,e in enumerate(DEPS[:9]):
        v=97+i*37
        d.rectangle((0,v,767,v+36),'#234065' if i%2 else '#203457')
        put(d,17,v+18,106,e['scheduled'],27,WHITE,DIGITS)
        put(d,144,v+18,144,e['flight'],23,WHITE,LATIN)
        put(d,308,v+18,320,DATA['airports'][e['airport']][1],23,WHITE,THIN)
        if e['gate'] is not None:
            put(d,667,v+18,56,str(e['gate']),25,'#EED084',DIGITS,'right')
    return out.resize((416,234),FILTER)


def _media():
    w,h=480,270
    p=Image.new('RGB',(w,h),'#213952')
    d=ImageDraw.Draw(p)
    for j in range(185):
        t=j/184
        d.line((0,j,479,j),fill=tuple(int(c+t*v) for c,v in zip((38,78,127),(171,151,92))))
    d.ellipse((363,58,395,90),'#FFF0CD')
    for k in range(2):
        ridge=[(i,154+k*15-abs(34*sin(.018*i+k*.74))**.965+5*cos(.084*i)) for i in range(482)]
        d.polygon(ridge+[(480,186),(0,186)],('#70859B','#475C74')[k])
    for i in range(-30,520,22):d.line((i,160,i+11,179,i+22,160),'#3D4E63',2)
    d.rectangle((0,156,479,160),'#374553')
    for i in range(24,480,80):d.rectangle((i,157,i+4,184),'#374553')
    d.rectangle((0,186,479,191),'#90D8C3')
    put(d,19,212,260,'関西国際空港',21,WHITE,JAPANESE)
    put(d,20,244,297,'KANSAI INTERNATIONAL AIRPORT',15,'#C3DFE9',LATIN)
    put(d,330,228,127,DATA['asOf'],39,WHITE,DIGITS,'right')
    return p.resize((272,153),FILTER)


def _plates():
    # Twelve small enamel plates. The first row uses pictograms on the
    # approach and the doors. Keep the metal shower plaque dark on pale.
    out=Image.new('RGB',(4*360,3*180))
    for i in range(12):
        bg=('#222027' if i in (0,6,11) else '#E3E2DB')
        p=Image.new('RGB',(360,180),bg)
        d=ImageDraw.Draw(p)
        if i<3:
            for x,skirt in ([(125,False),(235,True)] if i==0 else [(180,i==2)]):
                ink=WHITE if i==0 else ('#AB494A' if skirt else '#2D4B72')
                d.ellipse((x-17,19,x+17,53),ink)
                d.rounded_rectangle((x-19,59,x+19,108),8,ink)
                for s in (-1,1):
                    d.line((x+s*17,65,x+s*32,105),ink,9)
                    d.line((x+s*11,103,x+s*11,158),ink,11)
                if skirt:d.polygon([(x-20,77),(x+20,77),(x+34,121),(x-34,121)],ink)
            if not i:d.line((180,30,180,153),'#89817C',3)
        elif i==3:
            d.rounded_rectangle((143,46,217,157),9,outline=BLACK,width=9)
            d.rectangle((157,59,203,112),BLACK)
            d.line((207,52,207,18),BLACK,7)
            for j in range(3):
                for s in (-1,1):
                    w=51+j*17
                    a=0 if s>0 else 180
                    d.arc((180-w,87-w,180+w,87+w),a-26,a+26,BLACK,7)
            for k in range(6):
                x,y=163+(k%3)*17,126+k//3*12
                d.ellipse((x-4,y-4,x+4,y+4),BLACK)
        elif i==4:_title(d,(180,90),'Shower Room',58,BLACK,SCRIPT,319)
        elif i==5:_title(d,(180,90),'STAFF ONLY',45,BLACK,LATIN,304)
        elif i==8:
            d.rectangle((130,68,230,91),fill=BLACK)
            d.pieslice((130,30,230,130),0,180,fill=BLACK)
            for x in (156,204):d.line((x,19,x,74),BLACK,11)
            d.line((180,121,180,149,138,149),BLACK,10)
        else:
            label={6:'WMF',7:'BEER GLASS',9:'Ice',10:'Drinking Water',11:'Asahi'}[i]
            _title(d,(180,90),label,57,WHITE if i in (6,11) else BLACK,LATIN,315)
        out.paste(p,(i%4*360,i//4*180))
    return out.resize((480,180),FILTER)


def _wifi():
    p=Image.new('RGB',(336,168),'#282D3A')
    d=ImageDraw.Draw(p)
    for r in (25,40,55):d.arc((241-r,109-r,241+r,109+r),225,315,WHITE,7)
    d.ellipse((235,102,247,114),WHITE)
    _title(d,(109,82),'Wi-Fi',41,WHITE,LATIN)
    return p.resize((112,56),FILTER)


def _menu():
    # The lit tray cards in 140111 have a dark grey face and fine gold
    # borders. These are examples from two visits, not allergy guidance.
    entries=(('スープ','Soup'),('白ご飯','Steamed rice'),('カレー','Curry'),
             ('枝豆','Edamame'),('ポテトサラダ','Potato salad'),
             ('グリーンサラダ','Green salad'),('サラミ','Salami'),('ハム','Ham'),
             ('デザート','Dessert'),('パン','Bread'),('クロワッサン','Croissant'),
             ('みそ汁','Miso soup'),('チキンラーメン','Chicken noodles'),
             ('シリアル','Cereal'),('日本酒','Japanese sake'),('ワイン','Wine'))
    out=Image.new('RGB',(4*336,4*192),'#20232A')
    d=ImageDraw.Draw(out)
    for i,(jp,en) in enumerate(entries):
        x,y=i%4*336,i//4*192
        d.rounded_rectangle((x+12,y+11,x+324,y+181),8,outline='#BEA67C',width=3)
        _title(d,(x+168,y+54),jp,36,WHITE,JAPANESE,288)
        _title(d,(x+168,y+108),en,30,WHITE,LATIN,288)
        d.line((x+109,y+150,x+227,y+150),'#A88B66',3)
    return out.resize((448,256),FILTER)


def _notice():
    # The notice is legible as headed paper. The small body remains
    # unprinted in this reconstruction, without inventing house rules.
    p=Image.new('RGB',(384,552),'#EBEBE6')
    d=ImageDraw.Draw(p)
    _title(d,(192,56),'Lounge Usage Notice',28,'#34393F',LATIN,327)
    d.line((33,91,351,91),'#A3937D',3)
    for j in range(4):
        for k in range(5):
            y=123+97*j+14*k
            r=99+(k*31+j*13)%54 if k!=4 else 67
            d.line((192-r,y,192+r,y),'#7E8686',4 if k==0 else 2)
    d.line((31,520,353,520),'#A3937D',3)
    return p.resize((128,184),FILTER)


def _key():
    p=Image.new('RGB',(432,324),'#F3F0E6')
    d=ImageDraw.Draw(p)
    _title(d,(216,37),'ピクトグラム',24,'#333848',JAPANESE,312)
    for i in range(24):
        x,y=56+i%6*64,91+i//6*60
        c=('#CA914E','#7C9652','#B9643F','#E3AC54')[(i*5+i//6)%4]
        d.ellipse((x-12,y-12,x+12,y+12),c)
        d.ellipse((x-4,y-4,x+4,y+4),'#FEE5AD')
        d.line((x-19,y+21,x+19,y+21),'#88877F',3)
    return p.resize((144,108),FILTER)


def _coffee():
    p=Image.new('RGB',(336,456),'#20242D')
    d=ImageDraw.Draw(p)
    _title(d,(168,40),'Coffee',27,WHITE,LATIN,256)
    for i,txt in enumerate(('Coffee','Espresso','Cappuccino','Latte','Hot milk','Hot water')):
        x,y=87+i%2*162,134+i//2*126
        d.rounded_rectangle((x-74,y-59,x+74,y+58),9,fill='#343D4F')
        d.ellipse((x+13,y-31,x+46,y-5),outline=WHITE,width=5)
        d.pieslice((x-29,y-54,x+29,y+2),0,180,WHITE)
        d.ellipse((x-29,y-35,x+29,y-18),WHITE)
        d.ellipse((x-22,y-31,x+22,y-21),'#90563B' if i<4 else '#DDE0DB')
        d.line((x-36,y+7,x+36,y+7),WHITE,4)
        _title(d,(x,y+32),txt,19,WHITE,THIN,138)
    return p.resize((112,152),FILTER)


def _tap():
    p=Image.new('RGB',(432,264),'#3C4654')
    d=ImageDraw.Draw(p)
    d.rectangle((0,0,431,51),'#252936')
    _title(d,(116,26),'HOSHIZAKI',26,WHITE,LATIN,186)
    d.line((20,95,320,95),'#8E9CA4',3)
    for i in range(4):
        x=67+i*100
        d.ellipse((x-32,128,x+32,192),('#AD925D','#80848A','#808F98','#2C2D34')[i],
                  '#AFB8B6',4)
        _title(d,(x,159),('注出','泡','停止','洗浄')[i],21,WHITE,JAPANESE,57)
        d.line((x-29,216,x+29,216),'#B6BEC2',4)
    return p.resize((144,88),FILTER)


def signs():
    images={
        'card_lcd_south_board':_board(),
        'card_media_south_info':_media(),
        'card_panel_south_wifi':_wifi(),
        'card_panel_south_time':_time(),
        'card_panel_south_plates':_plates(),
        'card_print_south_menu':_menu(),
        'card_print_south_notice':_notice(),
        'card_print_south_key':_key(),
        'card_lcd_south_coffee':_coffee(),
        'card_panel_south_tap':_tap(),
    }
    for i in range(3):
        images['card_print_south_sky'+str(i)]=_sky(i)
    return images
