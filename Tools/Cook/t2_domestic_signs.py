"""Small, independent pieces of T2 domestic artwork. No flight manifest.

Hand-drawn typographic and colour studies from the April counter photographs
https://airline.ikaros.jp/news/53840/ (01–04) and
https://www.aviationwire.jp/archives/341164 (ko0010–22), the July operator
interview https://www.kansai-airports.co.jp/fly-high/j-260728-07-kixrenovation/
and reopening gallery https://travel.watch.impress.co.jp/docs/news/2097942.html
(01, 04, 08, 20–24, 27, 30–36). See t2_domestic.py for site references.

The menu drawings, advertising compositions, interfaces and wordmark curves
are local approximations. No captured imagery, generated schedules or as-of
prices. Only the two counters open on 13 August are shown in the food court.
Printed vinyl, sign boxes, paper and electronic displays have separate keys.
"""
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path('/System/Library/Fonts')
JP = next(ROOT.glob('*角* W6.ttc'))
BOOK = next(ROOT.glob('*角* W4.ttc'))
MINCHO = next(ROOT.glob('*明朝*ttc'))
AR = ROOT/'Supplemental/Arial Bold.ttf'
PLAIN = ROOT/'Supplemental/Arial.ttf'
KR = ROOT/'AppleSDGothicNeo.ttc'
ZH = ROOT/'Hiragino Sans GB.ttc'
WHITE = '#F7F6F0'
INK = '#29252B'
ROSE = '#E26390'
BLUE = '#133B67'
KIX = '#163963'
CREAM = '#F4EADF'
SCALE = 3


@lru_cache(maxsize=128)
def _font(path,n):
    return ImageFont.truetype(str(path),n)


class _Art:
    """One small supersampled tile. Position text by actual glyph bounds."""
    def __init__(self,w,h,color=WHITE):
        self.w,self.h=w,h
        self.img=Image.new('RGB',(w*SCALE,h*SCALE),color)
        self.d=ImageDraw.Draw(self.img)

    def rect(self,a,b,c,d,col,r=0):
        self.d.rounded_rectangle([round(v*SCALE) for v in (a,b,c,d)],round(r*SCALE),col)

    def oval(self,x,y,w,h,col):
        self.d.ellipse([round(v*SCALE) for v in (x-w*.5,y-h*.5,x+w*.5,y+h*.5)],col)

    def line(self,coords,color,w=1):
        self.d.line([(round(x*SCALE),round(y*SCALE)) for x,y in coords],
                    color,max(1,round(w*SCALE)),joint='curve')

    def poly(self,coords,color):
        self.d.polygon([(round(x*SCALE),round(y*SCALE)) for x,y in coords],color)

    def text(self,x,y,s,size,color=INK,font=AR,cap=None):
        n=round(SCALE*size)
        face=_font(font,n)
        a,b,c,d=face.getbbox(s)
        if cap and c-a>SCALE*cap:
            face=_font(font,max(1,int(n*SCALE*cap/(c-a))))
            a,b,c,d=face.getbbox(s)
        self.d.text((round(x*SCALE-(a+c)*.5),round(y*SCALE-(b+d)*.5)),s,
                    fill=color,font=face)

    def finish(self):
        return self.img.resize((self.w,self.h),Image.Resampling.LANCZOS)


def _peach(p,x,y,w,color='#A97766',leaf=ROSE):
    # The rounded 2026 counter lettering has a single slanting leaf over p.
    f=w/235
    def pt(a,b):
        return x+(a-117.5)*f,y+(b-35)*f
    def line(points):
        p.line([pt(a,b) for a,b in points],color,8.7*f)
    def arc(a,b,u=0,v=360):
        angles=[pi*(u+(v-u)*k/48)/180 for k in range(49)]
        line([(a+15.9*cos(t),b+16.2*sin(t)) for t in angles])
    arc(20.38,35)
    line([(4.48,34.5),(4.48,68.2)])
    arc(68.3,35,38,359)
    line([(84,34.8),(53,34.8)])
    arc(116.25,35)
    line([(132.15,35),(132.15,55.7)])
    arc(164.5,35,46,315)
    line([(201,6),(201,55.6)])
    arc(215.25,34.4,180,360)
    line([(231.15,34.4),(231.15,55.5)])
    p.poly([pt(a,b) for a,b in ((-2,0),(10,0),(16,2),(20,6),(23,12),(12,12),(6,10),(1,6))],leaf)


def _kix(p,x,y,w):
    f=w/112
    for coords,color in ((((0,0),(20,-13),(20,13)),ROSE),
                         (((3,-2),(23,-20),(25,-9),(13,4)),'#2EB8D1'),
                         (((13,4),(25,-9),(25,15)),'#2F4B92')):
        p.poly([(x+(u-56)*f,y+v*f) for u,v in coords],color)
    p.text(x+17*f,y,'K I X',34*f,KIX,AR,77*f)


def _step(p,n):
    # The vertical physical pylons in ko0011 and ko0013 carry process numbers.
    p.poly([(0,0),(62,0),(75,5),(84,19),(84,53),(30,53),(15,48),(5,37)],ROSE)
    p.text(40,25,str(n),38,WHITE)
    if n==1:
        p.rect(18,76,68,104,WHITE,2)
        for j in range(3):
            p.rect(27,75+j*12,30,80+j*12,INK)
        p.oval(58,104,28,28,INK)
        p.oval(58,104,21,21,WHITE)
        p.line([(52,103),(56,108),(64,99)],INK,3)
    else:
        p.rect(33,71,52,85,WHITE,5)
        p.rect(36,74,49,85,INK,3)
        p.rect(23,82,63,103,WHITE,3)
        for s in (-1,1):
            p.rect(41+s*14,103,44+s*14,107,WHITE)
        if n==2:
            p.line([(22,101),(12,101),(12,66),(42,66),(42,70)],WHITE,4)
        else:
            p.line([(17,110),(68,110)],WHITE,3)
            for x in range(19,70,8):
                p.oval(x,116,4,4,WHITE)
            p.line([(43,85),(43,99)],INK,3)
            p.line([(34,92),(43,100),(52,92)],INK,3)
    ja,en=(('チェックイン','CHECK-IN'),('手荷物タグ発行','BAGGAGE TAG'),
           ('手荷物預け','BAGGAGE DROP'))[n-1]
    for i,t in enumerate(ja):
        p.text(56,143+i*27,t,23,WHITE,JP)
    label=Image.new('RGB',(208*SCALE,22*SCALE),INK)
    ImageDraw.Draw(label).text((SCALE*2,SCALE*10),en,font=_font(AR,SCALE*16),fill=WHITE,anchor='lm')
    p.img.paste(label.transpose(Image.Transpose.ROTATE_270),(7*SCALE,133*SCALE))


def _counters(put):
    p=put('panel_logo',263,80,'#ECE4DF')
    _peach(p,131,39,229)
    p=put('film_tape',79,23,'#DF6087')
    _peach(p,39,11,59,WHITE,WHITE)
    p=put('print_desk',53,71,'#EEE8E4')
    p.rect(2,2,51,15,ROSE)
    p.text(26,8,'ご案内',9,WHITE,JP)
    _peach(p,26,60,32)
    for j in range(5):
        p.rect(6,21+6*j,47-(j%2)*9,23+6*j,'#756866')
    p=put('lcd_peach',224,126,'#E986BB')
    for j in range(p.h):
        p.rect(0,j,p.w,j+1,(231+int(9*sin(j*.031)),111+int(22*sin(j*.03)),176+int(17*sin(j*.02))))
    _peach(p,112,63,142,WHITE,WHITE)
    for i in (0,1):
        p=put('film_wrap'+str(i),96,196,'#F5F2EE')
        _peach(p,48,24,53)
        for x,y,r,col in ((3,141,115,'#DFD0C5'),(24,197,121,'#ECE0D7'),
                          (93,153,103,'#CFB4A5'),(1,120,62,'#EC9CAC'),(93,193,96,'#F1E4DD')):
            p.oval(96-x if i else x,y+(i*9),r,r,col)
    p=put('lcd_check',159,102,'#E8F3F0')
    p.text(79,49,'CHECK-IN',20,'#35353F')
    p.text(79,71,'チェックイン',9,'#645A5F',JP)
    p=put('lcd_tag',100,151,'#F2F6F6')
    p.rect(0,0,99,21,BLUE)
    p.text(50,11,'BAGGAGE TAG',10,WHITE)
    p.rect(23,42,77,71,'#C5D7E2',3)
    p.rect(32,52,71,61,BLUE)
    for j in range(14):
        p.rect(36+j*2,55,36+j*2+j%2,59,WHITE)
    p.text(50,99,'搭乗券をスキャン',10,INK,JP)
    p.text(50,116,'Scan your boarding pass',8,INK,PLAIN,95)
    p.rect(0,138,99,151,ROSE)
    p=put('lcd_drop',133,123,'#243553')
    _peach(p,20,10,28,WHITE,WHITE)
    p.oval(66,46,54,54,'#ADC2D4')
    p.oval(66,46,51,51,'#30425F')
    p.rect(62,34,70,41,WHITE,2)
    p.rect(64,36,68,41,BLUE,1)
    p.rect(53,40,79,54,WHITE,2)
    p.line([(48,59),(84,59)],WHITE,2)
    p.text(66,86,'手荷物をお預けください',10,WHITE,JP)
    p.text(66,103,'Place your bag on the belt',8,'#C4CCD6',PLAIN)
    p=put('lcd_allow',109,235,'#F7F4F2')
    p.text(54,17,'機内持ち込み手荷物',10,BLUE,JP,103)
    p.text(54,32,'Carry-on baggage allowance',8,BLUE,PLAIN,101)
    p.line([(7,44),(102,44)],ROSE,1)
    p.text(54,63,'お一人様 2点まで',10,BLUE,JP,100)
    for x,t in ((28,'A'),(80,'B')):
        p.rect(x-9,93,x+9,109,ROSE,5)
        p.rect(x-6,96,x+6,108,WHITE,3)
        p.rect(x-16,102,x+16,137,ROSE,2)
        p.text(x,120,t,15,WHITE)
    p.text(54,119,'+',12,INK)
    p.text(54,164,'MAX',11,INK)
    p.text(54,193,'7 kg',34,INK)
    p.rect(0,229,109,235,ROSE)
    for k in (1,2,3):
        _step(put('panel_step'+str(k),84,475,INK),k)
    p=put('panel_baggage',503,83,'#2C2930')
    p.poly([(11,25),(47,25),(61,30),(71,46),(73,57),(32,57),(18,52)],ROSE)
    p.text(42,41,'3',27,WHITE)
    p.rect(103,19,117,35,WHITE,5)
    p.rect(106,22,114,35,INK,3)
    p.rect(95,29,125,52,WHITE,4)
    p.line([(110,32),(110,47)],INK,3)
    p.line([(102,40),(110,48),(118,40)],INK,3)
    p.line([(91,57),(128,57)],WHITE,3)
    for k in range(5):
        p.oval(96+7*k,62,4,4,WHITE)
    p.text(222,41,'手荷物預け',34,WHITE,JP)
    p.text(398,33,'BAGGAGE DROP',21,WHITE)
    p.text(344,55,'行李託運',11,WHITE,ZH)
    p.text(397,55,'行李托运',11,WHITE,ZH)
    p.text(457,55,'수하물 위탁',11,WHITE,KR)
    for k in range(1,17):
        p=put('panel_disc'+str(k),36,36,WHITE)
        p.text(18,18,str(k),24 if k<10 else 22,INK)
    p=put('lit_arrow',39,32,'#185CD1')
    p.line([(31,9),(9,23)],WHITE,6)
    p.line([(10,11),(9,24),(23,24)],WHITE,5)
    p=put('lcd_scanner',88,155,'#C4D9EE')
    _kix(p,44,76,48)
    p.text(44,91,'Kansai International Airport',5,BLUE,PLAIN)


def _arrow(p,x,y,r,angle,color):
    a=angle*pi/180
    p.poly([(x+r*(cos(a)*u-sin(a)*v), y+r*(sin(a)*u+cos(a)*v))
            for u,v in ((-.9,-.158),(.29,-.158),(-.18,-.631),(.041,-.86),
                        (.943,0),(.041,.86),(-.18,.631),(.29,.158),(-.9,.158))],color)


def _way(put):
    p=put('panel_gates',436,66,BLUE)
    _arrow(p,32,33,23,180,WHITE)
    _arrow(p,404,33,23,0,WHITE)
    p.text(132,34,'96-99',52,WHITE,PLAIN)
    p.text(306,34,'86-95',52,WHITE,PLAIN)
    p.rect(215,0,220,66,'#A7A6A3')
    for direction in ('left','right'):
        left=direction=='left'
        p=put('panel_gates_'+direction,372,56,BLUE)
        _arrow(p,29 if left else 343,28,20,180 if left else 0,WHITE)
        shift=47 if left else 0
        p.text(shift+58,27,'搭乗口',26,WHITE,JP)
        p.text(shift+146,29,'Gates',23,WHITE,PLAIN)
        p.text(shift+255,28,'86-99',43,WHITE,PLAIN)
    for key,ja,en,angle in (('panel_screening','保安検査場','Security Check',-53),
                            ('panel_arrive','国内線 到着','Domestic Arrivals',-133),
                            ('panel_departs','国内線 出発','Domestic Departures',-56)):
        p=put(key,367,54,BLUE)
        _arrow(p,26,27,20,angle,WHITE)
        p.text(122,26,ja,21,WHITE,JP,126)
        p.text(273,26,en,18,WHITE,AR,169)
    p=put('way_security',494,54,'#142944')
    _arrow(p,28,27,21,-90,WHITE)
    p.text(152,26,'保安検査場',32,WHITE,JP)
    p.text(361,27,'Security Check',28,WHITE)
    p=put('panel_info',270,64,BLUE)
    p.oval(31,32,44,44,WHITE)
    p.text(31,32,'i',33,BLUE)
    p.text(92,32,'ご案内',22,WHITE,JP)
    p.text(197,32,'Information',18,WHITE)
    p=put('panel_wc',102,48,BLUE)
    for x,col in ((25,'#85BAE7'),(75,'#F697AB')):
        p.oval(x,9,7,7,col)
        p.rect(x-6,14,x+6,31,col,3)
        if x>40:
            p.poly([(x,14),(x+11,33),(x-11,33)],col)
        for side in (-1,1):
            p.rect(x+side*3-1.5,29,x+side*3+1.5,43,col)
            p.rect(x+side*9-1.5,15,x+side*9+1.5,29,col)
    p.rect(49,5,51,43,WHITE)
    p=put('panel_staff',107,34,'#ECEBE6')
    p.text(53,10,'関係者以外立入禁止',10,INK,JP)
    p.text(53,24,'STAFF ONLY',10,INK)
    p=put('panel_power',39,130,'#E8E4D9')
    p.rect(8,9,31,62,'#CDCBC5',1)
    p.rect(12,19,27,25,'#333335')
    p.rect(14,35,25,39,'#2B2929',2)
    for j in (0,1):
        for x in (15,24):
            p.rect(x-1.5,78+j*23,x+1.5,89+j*23,'#454242',1)
    p=put('print_massage',68,87,'#E1DBCF')
    p.rect(0,0,68,17,'#AD4331')
    p.text(34,8,'ご利用案内',10,WHITE,JP)
    p.text(34,30,'マッサージ',10,INK,JP)
    p.text(34,45,'Massage',10,INK)
    for j in range(4):
        p.rect(4,58+j*6,62-9*(j%2),59+j*6,'#716B66')


def _directory(p):
    # Original section diagram, not a flight board. Number groups alone
    # remain meaningful without inventing a T2 timetable for this visit.
    p.rect(0,0,172,156,'#20355B')
    _kix(p,385,14,49)
    p.text(87,22,'国内線',23,WHITE,JP)
    p.text(87,48,'Domestic',18,WHITE)
    p.line([(11,67),(163,67)],'#7888A0')
    p.text(87,93,'搭乗口  Gates',18,WHITE,JP)
    p.text(87,128,'86 – 99',27,'#FDD775')
    p.text(243,17,'フロア案内',17,BLUE,JP)
    # Facing from entrance A to the garden, +Y is left. Both wings share the
    # central link. The right-hand block contains the domestic reclaim exit.
    p.rect(185,42,404,132,'#CCCFCF',3)
    p.rect(192,45,393,57,'#A9C896')
    p.rect(192,58,345,83,'#A1CFCA')
    p.rect(191,101,398,129,'#F0CD83')
    p.rect(218,81,263,107,'#F1A49A',1)
    p.rect(264,96,322,111,'#E0AF74')
    p.rect(346,60,397,100,'#91AFCC')
    p.rect(273,39,291,59,'#A1CFCA')
    p.line([(192,39),(397,39)],BLUE,5)
    p.line([(282,39),(282,62)],BLUE,4)
    _arrow(p,208,39,6,180,BLUE)
    _arrow(p,376,39,6,0,BLUE)
    p.text(231,50,'96–99 / 97A',10,BLUE)
    p.text(350,50,'86–95',10,BLUE)
    p.text(241,94,'保安検査',10,BLUE,JP)
    p.text(293,103,'チェックイン',9,BLUE,JP)
    p.text(371,88,'到着口',10,BLUE,JP)
    p.text(271,71,'搭乗待合',11,BLUE,JP)
    for x,door in ((259,'A'),(337,'B')):
        p.rect(x-7,126,x+7,143,BLUE,2)
        p.text(x,135,door,12,WHITE)


def _cup(p,x,y,w):
    p.oval(x,y+w*.19,w*.986,w*.55,'#66452B')
    p.oval(x,y+w*.151,w*.95,w*.554,'#F0E5CB')
    p.oval(x+w*.352,y-w*.044,w*.28,w*.295,'#FAEAD3')
    p.oval(x+w*.352,y-w*.042,w*.163,w*.173,'#A08672')
    p.poly([(x-w*.361,y-w*.168),(x+w*.361,y-w*.168),
            (x+w*.242,y+w*.247),(x-w*.242,y+w*.247)],'#EDE4D2')
    p.oval(x,y+w*.236,w*.49,w*.188,'#E0C9AB')
    p.oval(x,y-w*.172,w*.722,w*.349,'#FEF5E3')
    p.oval(x,y-w*.17,w*.635,w*.284,'#6E3A24')
    p.oval(x,y-w*.176,w*.539,w*.216,'#A35F33')
    p.line([(x+w*.177*cos(j*pi/15),y-w*.166+w*.079*sin(j*pi/15)) for j in range(26)],
           '#E6C091',w*.013)


def _glass(p,x,y,w,kind=0):
    col,hi=(('#C9742C','#FCC751'),('#9B4C30','#D98845'),('#C59E75','#F3DBAF'))[kind]
    def pt(u,v):
        return x+w*u,y+w*v
    p.oval(x,y+.423*w,.671*w,.115*w,'#918071')
    p.poly([pt(u,v) for u,v in ((-.289,-.333),(.289,-.333),(.217,.403),(-.217,.403))],'#EDE5DF')
    p.poly([pt(u,v) for u,v in ((-.252,-.231),(.252,-.231),(.195,.357),(-.195,.357))],col)
    p.oval(x,y-.321*w,w*.57,w*.191,'#F4F6EF')
    p.oval(x,y-.318*w,w*.476,w*.153,hi)
    for j in range(6):
        u,v=pt(.11*cos(j*1.58),-.281+.109*j)
        p.oval(u,v,.151*w,.093*w,hi)
    p.line([pt(.021,-.139),pt(.073,-.502),pt(.226,-.568)],'#653D26',w*.039)
    p.line([pt(-.222,-.239),pt(-.157,.297)],'#FFF6DE',w*.026)


def _drinks(put):
    p=put('lcd_public',175,95,'#F2E9D3')
    p.text(51,14,'CAFE MENU',11,'#673628')
    _cup(p,48,52,78)
    for j,t in enumerate(('COFFEE','TEA','JUICE')):
        p.text(134,23+24*j,t,11,'#58352A')
        p.line([(107,34+24*j),(161,34+24*j)],'#B79A7E',1)
    p=put('lcd_juice',175,95,'#D7E6DF')
    p.rect(0,0,174,24,'#426569')
    p.text(87,13,'COLD  DRINKS',13,WHITE)
    for j in range(3):
        _glass(p,34+53*j,61,61,j)


def _bowl(p,x,y,w,rice=False):
    p.oval(x+2,y+w*.074,w,w*.747,'#664B32')
    p.oval(x,y,w,w*.743,'#F5DBAC' if rice else '#232930')
    p.oval(x,y,w*.902,w*.665,'#BD803F' if rice else '#985C2B')
    if rice:
        for i in range(4):
            u=x+(.217 if i%2 else -.214)*w
            v=y+(.125 if i>1 else -.116)*w
            p.poly([(u-w*.171,v+w*.078),(u-w*.143,v-w*.048),(u-w*.036,v-w*.137),
                    (u+w*.05,v-w*.137),(u+w*.166,v+w*.031),(u+w*.12,v+w*.106)],'#FFF7DD')
            p.oval(u,v-w*.053,w*.083,w*.056,'#B84022' if i%2 else '#CF7936')
            p.rect(u-w*.087,v,w*.081+u,v+w*.098,'#24312A',1)
    else:
        for j in range(11):
            p.line([(x+w*(.191+.0048*j)*cos(k*.212+j),y+w*.21*sin(k*.391+j*.27)) for k in range(15)],
                   ('#FFF7CF','#EDCA8C','#F9E9C0')[j%3],w*.022)
        p.oval(x+w*.173,y-w*.023,w*.248,w*.245,'#F9ECBF')
        p.oval(x+w*.173,y-w*.027,w*.154,w*.149,'#EB8521')
    for j in range(17):
        u=x+w*(-.208+.117*cos(2.83*j))
        v=y+w*(-.073+.108*sin(4.372*j))
        p.oval(u,v,.05*w,.043*w,('#678F42','#456831','#ABB745')[j%3])


def _dining(put):
    _drinks(put)
    p=put('lit_lantern',41,150,'#F0DDB5')
    for j in range(30):
        p.rect(0,5*j,41,5*j+.5,'#D8BE90')
    for j,c in enumerate('関西グルメ'):
        p.text(20,18+28*j,c,24,'#392A27',MINCHO)
    for key,ja in (('coffee','あずさ珈琲'),('kago','かごの屋')):
        p=put('lit_'+key,249,56,'#775039')
        p.text(124,27,ja,43,'#FFF5DC',MINCHO,229)
        p.text(124,27,ja,42,'#FFF8E7',MINCHO,229)
    for i,(key,title,sub) in enumerate((('cup','信州ミルク珈琲','Azusa Coffee'),
        ('blend','ブレンド珈琲','Coffee'),('tea','信州りんごジュース','Tea & Juice'),
        ('rice','おにぎり御膳','Rice balls'),('udon','うどん','Udon'),
        ('set','選べるおにぎり御膳','Set meal'))):
        p=put('lcd_'+key,173,96,'#E6ECDF' if i<3 else '#F5EAD6')
        p.rect(0,0,172,59,'#9CBAC1' if i<3 else '#935734')
        if i==0:
            _cup(p,47,28,65)
            _glass(p,128,30,56,2)
        elif i==1 or i==2:
            # Photo 21: sky-blue menu screens arranged in columns and a dark
            # product strip. Exclude prices and any seasonal variants.
            p.rect(0,0,173,95,'#B7D8DF')
            if i==1:
                _cup(p,40,51,65)
                items=('COFFEE','ブレンド珈琲','アメリカン珈琲','水出しアイス珈琲')
            else:
                _glass(p,39,52,64,0)
                items=('TEA & JUICE','ダージリンティー','信州りんごジュース','信州ミルクティー')
            for j,t in enumerate(items):
                p.text(122,14+j*20,t,12 if not j else 10,BLUE,JP,96)
                if j==0:
                    p.line([(76,23),(166,23)],BLUE,.8)
            continue
        else:
            _bowl(p,49,28,69,i!=4)
            _bowl(p,123,30,67,i==3)
        p.text(86,71,title,15,INK,JP,159)
        p.text(86,88,sub,11,BLUE)
    for key,title,sub in (('toast','マイルドブレンド珈琲','あずさ珈琲'),
                          ('onigiri','おにぎり御膳','かごの屋')):
        coffee=key=='toast'
        p=put('lcd_'+key,148,257,'#6F4A3C' if coffee else '#E4D9B3')
        p.rect(0,12,147,143,'#759EAA' if coffee else '#AB6535')
        if coffee:
            _cup(p,72,79,139)
        else:
            _bowl(p,76,86,131,True)
        p.text(74,174,title,21,WHITE if coffee else INK,MINCHO,134)
        p.line([(17,198),(131,198)],'#EED7AD' if coffee else '#9F6C4F',1.8)
        p.text(74,228,sub,23,WHITE if coffee else '#442C25',MINCHO)
    p=put('panel_osaka',412,111,'#C09A70')
    for j in range(28):
        p.rect(0,j*4,411,j*4+.41,('#AD855C','#BC9164','#B98B5E')[j%3])
    for i,s in enumerate(('すきやねん','いらんけど','ごっつうまい','なんでやねん',
                          'ええで','おおきに','あかんでぇ','たべよった','かなんわあ')):
        p.text(65+(i%3)*141,18+i//3*37,s,16,'#473425',MINCHO,123)
    for key,ja,en in (('order','注文口','ORDER HERE'),('collect','提供口','PICK UP')):
        p=put('panel_'+key,134,31,'#342D29')
        p.text(67,8,ja,12,WHITE,JP)
        p.text(67,23,en,10,WHITE)
    p=put('lit_cocos',316,44,'#553D2A')
    p.text(67,20,'COCO’S',31,'#FFD73A',AR,128)
    p.text(220,24,'Airport Dining',24,'#F9F4E8',AR,172)
    p=put('lit_pronto',315,44,'#282727')
    p.oval(103,22,29,29,'#E7AC36')
    for j in range(12):
        a=j*pi/6
        p.line([(103+12*cos(a),22+12*sin(a)),(103+19*cos(a),22+19*sin(a))],
               '#E7AC36',2)
    p.text(44,22,'CAFE',23,WHITE)
    p.text(214,22,'PRONTO',34,WHITE)
    p=put('lcd_cocos',100,141,'#F8F5ED')
    p.rect(0,0,99,12,'#B58239')
    p.text(50,41,'COCO’S',21,'#945524')
    p.text(50,64,'Airport Dining',11,INK)
    p.rect(16,91,84,121,'#B64439',5)
    p.text(50,106,'受付',15,WHITE,JP)
    p=put('print_cafe',115,199,'#F6EBDD')
    p.text(57,19,'MENU',20,'#6F5244')
    for i,title in enumerate(('COFFEE','TEA','JUICE')):
        if i:
            _glass(p,32,52+i*54,44,2-i)
        else:
            _cup(p,32,52,51)
        p.text(84,51+i*54,title,10,INK,AR,54)
        p.line([(10,76+i*54),(105,76+i*54)],'#BB9166',.8)


def _store(put):
    p=put('print_pick',76,45,'#F9F4EA')
    p.text(38,14,'Gift',15,'#884C50',MINCHO)
    p.text(38,31,'Picks',13,'#504A37')
    p=put('lit_tabi',230,58,'#3D3331')
    p.text(115,29,'関西旅日記',41,WHITE,BOOK)
    p.oval(152,29,7,7,'#C44B81')
    p.oval(158,29,7,7,'#2DA0B2')
    p=put('lit_lawson',356,39,'#1B70BB')
    p.rect(0,6,103,31,WHITE)
    p.rect(253,6,355,31,WHITE)
    p.rect(0,16,103,20,'#BA3843')
    p.rect(253,16,355,20,'#BA3843')
    p.text(178,20,'LAWSON',29,WHITE)
    for k,t in (('goods','GOODS'),('drinks','DRINKS'),('food','FOODS'),('cash','CASHIER'),('till','CASHIER')):
        cash=k in ('cash','till')
        p=put('panel_'+k,119,26,'#29588B' if k=='till' else '#B62A2F' if cash else '#F3EEE4')
        p.text(59,13,t,20,WHITE if cash else '#B32C30')
    palette=('#D2A652','#809045','#DFD3A7','#B34536','#9CA8AE','#F3E7D1','#D0783E')
    p=put('print_snacks',181,139,'#5D5042')
    for j in range(4):
        y=32+34*j
        p.rect(0,y,181,y+4,'#D6D2C8')
        for i in range(9):
            x=10+20*i
            col=palette[(i//2+5*j)%len(palette)]
            p.poly([(x-9,y-26),(x+9,y-26),(x+8,y-18),(x+9,y),(x-9,y),(x-8,y-9)],col)
            p.rect(x-8,y-24,x+8,y-23,'#ECD39C')
            p.oval(x,y-11,13,13,'#F4EAD9')
            p.oval(x+1,y-10,8,8,'#A96941')
            p.rect(x-5,y+.5,x+5,y+3.5,'#E9D395')
    for key in ('print_boxes','print_drinks','lit_cold'):
        vending=key=='lit_cold'
        liquid=key!='print_boxes'
        p=put(key,175 if vending else 217,166,'#3E3938')
        n,m=(8,3) if vending else (11,5)
        pitch=(p.w-5)/n
        height=(p.h-2)/m
        for i in range(m):
            y=(i+1)*height-6
            p.rect(0,y,p.w,y+4,'#C5C8BC')
            for j in range(n):
                x=3+pitch*(j+.5)
                c=palette[(i*5+j//2)%len(palette)]
                if liquid:
                    p.rect(x-pitch*.34,y-height*.69,x+pitch*.34,y,c,2)
                    p.rect(x-3,y-height*.83,x+3,y-height*.66,'#C4DAD0',1)
                    p.rect(x-3.5,y-height*.86,x+3.5,y-height*.79,WHITE)
                else:
                    p.rect(x-pitch*.455,y-height*.74,x+pitch*.45,y,c,1)
                    p.rect(x-pitch*.356,y-height*.73,x-pitch*.245,y,'#9D753D')
                p.rect(x-5,y-height*.496,x+5,y-height*.257,WHITE,1)
                p.rect(x-3.8,y-height*.413,x+3.8,y-height*.357,'#6B4634')
                p.rect(x-5,y+.7,x+5,y+3.7,'#EDDC9C')
                if vending:
                    p.oval(x,y+5,10,4,'#5177AE')
    # Banners are drawn graphics on fabric, not replicas of the photographed ad.
    # Subjects/positions: https://rs.kansai-airports.co.jp/business/advertising/kaa_ad_map_kix.pdf p.12
    for reverse in (False,True):
        p=put('print_aso_b' if reverse else 'print_aso',318,158,'#9BB0BE')
        x=0 if reverse else 159
        p.rect(x,0,x+159,157,'#BCCEDA')
        p.rect(x,33,x+159,38,'#607D93')
        p.rect(x+78,0,x+81,120,'#528294')
        for j in range(5):
            u=x+18+j*30
            y=48+16*(j%2)+6*sin(j*1.7)
            p.oval(u,y,16,20,'#B89585')
            p.oval(u-2,y-6,18,11,'#2B3540')
            p.rect(u-11,y+9,u+12,y+56,('#274361','#576575','#EFE7D8')[j%3],9)
        p.poly([(x+41,97),(x+116,97),(x+156,138),(x,138)],'#D4CFBE')
        p.poly([(x+53,98),(x+87,98),(x+81,79),(x+50,79)],'#355373')
        u=238 if reverse else 79
        p.rect(u-80,0,u+80,158,'#19477D' if reverse else '#AB3043')
        for i,c in enumerate('カタ。' if reverse else 'やわ。'):
            p.text(u,17+i*22,c,22,WHITE,MINCHO)
        _bowl(p,u,100,89)
        p.rect(x,135,x+159,158,'#244D71')
        p.text(159,146,'麻生グループ    ASO GROUP',13,WHITE,JP)
    p=put('print_trip',346,154,'#2B439A')
    p.text(107,70,'Trip.com',42,'#F3EDCA')
    p.text(106,108,'ワンストップ旅行アプリ',12,WHITE,JP)
    p.rect(209,22,326,189,'#DCE4E4',16)
    p.rect(218,33,317,186,'#ABBAD2',10)
    p.rect(247,36,289,41,INK,4)
    for row in range(3):
        p.rect(225,61+row*37,310,90+row*37,WHITE,4)
        p.oval(240,75+row*37,17,17,('#B3CFDB','#DDB691','#6589D0')[row])
        p.rect(257,72+row*37,301-row*8,76+row*37,BLUE)


def _lobby(put):
    p=put('lit_cashmachines',483,28,'#4C5454')
    for x,label,c,k in ((79,'三井住友銀行','#E6EDE8','#16433E'),(188,'りそな銀行','#00806C',WHITE)):
        p.rect(x-45,3,x+45,25,c)
        p.text(x,14,label,13,k,JP,83)
    p.text(399,8,'キャッシュサービス',11,WHITE,JP)
    p.text(399,21,'Cash Dispenser',13,WHITE)
    p=put('panel_facilities',437,34,'#F1F1ED')
    for i,text in enumerate(('ATM','↓','ロッカー','電話','授乳室','お手洗い','→')):
        x=33+i*61
        p.rect(x-28,2,x+28,32,BLUE,3)
        p.text(x,17,text,22 if i in (0,1,6) else 15,WHITE,JP,52)
    p=put('panel_locker',233,18,BLUE)
    p.text(117,9,'コインロッカー     Coin Lockers',14,WHITE,JP)
    for i,name in enumerate(('三井住友銀行','りそな銀行')):
        p=put('panel_bank'+str(i),101,43,'#E4E9E1')
        p.rect(3,3,98,22,'#275847' if not i else '#00806C')
        p.text(50,12,name,12,WHITE,JP)
        p.text(50,32,'ATM',11,INK)
    p=put('lcd_cash',86,46,'#98D1E3')
    p.text(43,12,'お取引',14,INK,JP)
    for i in (0,1):
        p.rect(5+40*i,25,40+40*i,40,WHITE,2)
    p=put('lcd_lobby',111,246,'#DCE9F0')
    p.rect(0,0,110,49,KIX)
    p.text(54,16,'KIX',19,WHITE)
    p.text(55,36,'関西国際空港',12,WHITE,JP)
    p.text(55,69,'Terminal 2',17,BLUE)
    p.text(55,91,'国内線',23,BLUE,JP)
    p.rect(14,115,83,144,'#BF6392')
    p.rect(67,115,97,203,'#BF6392')
    p.rect(15,155,59,202,'#9FBD9E')
    p.text(37,177,'P5',13,WHITE)
    p.text(55,224,'フロアマップ',13,INK,JP)


def signs():
    result={}
    def put(key,w,h,background):
        finish,k=key.split('_',1)
        full='t2_'+finish+'_dom_'+k
        assert full not in result
        result[full]=_Art(w,h,background)
        return result[full]
    _lobby(put)
    _counters(put)
    _way(put)
    _directory(put('lcd_guide',417,155,'#F3F2EC'))
    _dining(put)
    _store(put)
    return {k:p.finish() for k,p in result.items()}
