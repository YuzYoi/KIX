"""Public passenger graphics for the international arrivals route, KIX T1.

The split black/yellow panel, transfer totem and FIDS follow the airport's
April 2026 guide https://locally.matcha-jp.com/en/27026 (frames 262170–172).
The bilingual hierarchy + Chinese/Korean, pale N/S badge, desk background
and toilet pictograms are based on the north and south field photographs
https://www.aviationwire.jp/archives/320349 and /archives/318504 .
The baggage sign follows https://pattayalife.net/archives/73027 .
KIX Quarantine Station's blue/white consultation screen is based on the
earlier counter shown at https://www.forth.go.jp/keneki/kanku/intro/sodan.html .
The sign layout, passenger numbers and physical placement changed over
time. Only the public consultation theme and colour hierarchy are used.
https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=5 separates
machine and paper declarations. No passenger or functional codes are used.

Type sizes, directions at fitted bends and the displays are reconstructions.
In particular the illustrated waterfront replaces a dated Expo advertisement
seen in the 2025 opening photos. It is original art, not an assertion that
the campaign was still playing during this scene. The small transfer board
uses only the dated public departures already in Assets/Source/Flights.json.
"""
from math import cos, sin, pi
from pathlib import Path
from random import Random
import json

from PIL import Image, ImageDraw
from immigration_signs import JP, EN, ZH, KO, fit
import ingress_desks_signs, ingress_shop_signs

INK = '#211f24'
LIME = '#efed29'
AQUA = '#b8ebdc'
WHITE = '#f4f4f1'
NAVY = '#212e39'
BLUE = '#1b7188'


def sheet(w, h, c=INK):
    im = Image.new('RGB', (w,h), c)
    return im, ImageDraw.Draw(im)


def arrow(d, x, y, direction, r, col=LIME):
    # KIX arrows have an open chevron on a long, rounded shaft.
    vx, vy = {'up':(0,-1),'down':(0,1),'left':(-1,0),'right':(1,0)}[direction]
    def p(a,b): return (round(x+(vx*a-vy*b)*r), round(y+(vy*a+vx*b)*r))
    w = max(2, round(r*.23))
    for pts in ((p(-1,0),p(.92,0)),(p(.18,-.74),p(.92,0),p(.18,.74))):
        d.line(pts,col,w,joint='curve')
        for a,b in pts:
            k = (w-1)*.5
            d.ellipse((a-k,b-k,a+k,b+k),col)


def icon(d, x, y, w, kind, fg=LIME, bg=INK):
    """100-unit vector plates. Figures are built from joined limbs."""
    s = w/100
    def p(a,b): return round(x+a*s), round(y+b*s)
    def path(pts, r=6, c=bg):
        d.line([p(*u) for u in pts], c, max(1,round(r*s)), joint='curve')
    def dot(a,b,r): d.ellipse((p(a-r,b-r),p(a+r,b+r)),bg)
    def rect(a,b,c,e): d.rectangle((p(a,b),p(c,e)),bg)
    def poly(*pts): d.polygon([p(*u) for u in pts],bg)
    if kind=='wheel':
        dot(38,16,9)
        d.arc((p(8,34),p(62,88)),35,286,bg,max(2,round(7*s)))
        path([(35,27),(38,54),(64,54),(75,77),(87,72)],8)
        path([(38,39),(61,39)])
        return
    if kind=='stroller':
        dot(71,13,8); dot(30,74,7); dot(50,74,7)
        path([(56,88),(65,60),(68,32),(48,43),(40,43)],8)
        path([(70,26),(75,55),(84,88)],10)
        path([(12,36),(23,60),(41,60),(54,40)],5)
        dot(29,35,5)
        return
    if kind in ('man','woman'):
        dot(50,13,9)
        path([(31,57),(35,28),(65,28),(69,57)],8)
        path([(42,48),(42,90)],9); path([(58,48),(58,90)],9)
        if kind=='woman': poly((40,27),(60,27),(73,63),(27,63))
        else: rect(39,26,61,58)
        return
    d.rounded_rectangle((p(0,0),p(100,100)),radius=round(w*.062),fill=fg)
    if kind=='entry':
        dot(62,30,10)
        poly((44,17),(77,19),(73,12),(51,10),(40,14))
        poly((19,19),(39,16),(40,44),(20,48))
        path([(38,38),(45,45),(46,22)],4)
        poly((50,43),(70,40),(79,48),(77,83),(39,83),(35,59),(23,59),(23,51),(46,51))
        path([(61,59),(48,50),(41,60)],4,fg)
    elif kind=='transfer':
        for a in (22,78):
            path([(a,6),(a,37)],5)
            poly((a,14),(a+13,24),(a+13,28),(a,23),(a-13,28),(a-13,24))
            path([(a-6,36),(a+6,36)],3)
        dot(53,34,7)
        path([(31,60),(49,46),(57,48),(65,58),(75,61)],6)
        path([(51,45),(48,63)],12)
        path([(47,59),(44,73),(35,88)],8)
        path([(50,61),(59,70),(59,89)],8)
        rect(20,60,38,77)
    elif kind=='health':
        dot(32,21,9); rect(23,34,39,65)
        path([(24,35),(15,60)],6); path([(37,35),(44,47),(53,47)],7)
        for a in (26,36): path([(a,59),(a,87)],7)
        rect(62,16,74,55); rect(49,29,87,41)
        path([(54,67),(83,67)],6); path([(67,68),(67,87)],7)
    else:
        dot(35,18,8)
        path([(20,53),(28,31),(37,32),(47,42),(57,42)],7)
        path([(33,30),(30,55),(29,85)],11)
        path([(39,57),(38,85)],6)
        rect(54,54,85,77)
        path([(64,54),(64,49),(75,49),(75,54)],3)
        for a in (61,78): path([(a,56),(a,76)],2,fg)
        path([(44,83),(91,83)],5)


def entry(side):
    im,d = sheet(792,119)
    icon(d,22,18,83,'entry')
    fit(im,(122,21,424,98),'入国審査',JP,LIME)
    fit(im,(451,23,669,58),'Immigration',EN,LIME)
    fit(im,(450,72,550,97),'入境审查',ZH,LIME)
    fit(im,(568,72,667,97),'입국심사',KO,LIME)
    d.rectangle((698,12,771,107), AQUA)
    fit(im,(717,20,752,54),'北' if side=='n' else '南',JP,NAVY)
    fit(im,(710,61,758,78),'North' if side=='n' else 'South',EN,NAVY)
    fit(im,(727,84,741,98),'북' if side=='n' else '남',KO,NAVY)
    return im


def arrivals(split=False):
    im,d = sheet(920 if split else 416,100)
    arrow(d,40,50,'up',31)
    icon(d,84,15,70,'bag')
    fit(im,(176,22,278,77),'到 着',JP,LIME)
    fit(im,(301,21,400,48),'Arrivals',EN,LIME)
    fit(im,(301,60,343,80),'到达',ZH,LIME)
    fit(im,(359,60,399,80),'도착',KO,LIME)
    if split:
        d.rectangle((437,0,919,99),LIME)
        fit(im,(457,23,567,49),'Transfer',EN,INK)
        fit(im,(460,60,502,80),'转机',ZH,INK)
        fit(im,(519,60,559,80),'환승',KO,INK)
        fit(im,(583,23,745,77),'乗り継ぎ',JP,INK)
        icon(d,763,15,70,'transfer',INK,LIME)
        arrow(d,875,50,'up',31,INK)
    return im


def split_transfer(direction):
    im,d = sheet(370,87,LIME)
    t=0 if direction=='right' else 59
    icon(d,t+12,13,60,'transfer',INK,LIME)
    fit(im,(t+82,13,t+186,44),'乗り継ぎ',JP,INK)
    fit(im,(t+82,52,t+183,74),'Transfer',EN,INK)
    fit(im,(t+212,14,t+266,39),'转机',ZH,INK)
    fit(im,(t+212,50,t+266,74),'환승',KO,INK)
    arrow(d,332 if direction=='right' else 32,43,direction,25,INK)
    return im


def incoming():
    im,d = sheet(668,92)
    arrow(d,35,46,'up',26)
    icon(d,80,15,62,'health')
    fit(im,(156,15,223,47),'検疫',JP,LIME)
    fit(im,(156,56,276,78),'Quarantine',EN,LIME)
    fit(im,(244,14,301,37),'检疫',ZH,LIME)
    fit(im,(311,15,362,37),'검역',KO,LIME)
    icon(d,381,15,62,'entry')
    fit(im,(457,15,577,46),'入国審査',JP,LIME)
    fit(im,(457,56,585,78),'Immigration',EN,LIME)
    fit(im,(595,17,657,33),'入境审查',ZH,LIME)
    fit(im,(595,52,657,68),'입국심사',KO,LIME)
    return im


def marker(kind, direction):
    im,d = sheet(126,289)
    arrow(d,63,43,direction,27)
    icon(d,24,95,78,kind)
    if kind=='transfer':
        fit(im,(14,190,112,216),'乗り継ぎ',JP,LIME)
        fit(im,(20,228,107,246),'Transfer',EN,LIME)
        fit(im,(24,258,56,273),'转机',ZH,LIME)
        fit(im,(69,258,103,274),'환승',KO,LIME)
    else:
        fit(im,(26,187,100,219),'到 着',JP,LIME)
        fit(im,(21,229,104,248),'Arrivals',EN,LIME)
        fit(im,(24,258,56,273),'到达',ZH,LIME)
        fit(im,(69,258,103,274),'도착',KO,LIME)
    return im


def claim():
    im,d = sheet(852,97)
    arrow(d,36,48,'down',29)
    icon(d,72,13,70,'bag')
    fit(im,(157,20,518,77),'到着・手荷物受取所',JP,LIME)
    fit(im,(539,17,834,48),'Arrivals, Baggage Claim',EN,LIME)
    fit(im,(540,59,697,80),'到达、托运行李提取处',ZH,LIME)
    fit(im,(710,60,834,80),'도착·수하물 수취소',KO,LIME)
    return im


def lineboard(a,b,c,d_,width=414):
    im,_=sheet(width,90)
    fit(im,(15,13,min(15+len(a)*34,int(width*.53)),46),a,JP,LIME)
    fit(im,(16,55,int(width*.53),78),b,EN,LIME)
    fit(im,(int(width*.60),15,min(width-18,int(width*.60)+len(c)*24),37),c,ZH,LIME)
    fit(im,(int(width*.60),53,min(width-18,int(width*.60)+len(d_)*27),75),d_,KO,LIME)
    return im


def wc(right=False):
    im,d=sheet(240,158)
    arrow(d,190 if right else 45,37,'right' if right else 'left',27,AQUA)
    for i,k in enumerate(('woman','man','wheel')):
        icon(d,4+i*74,69,80,k,bg=AQUA)
    return im


def lift():
    im,d=sheet(364,84,'#766861')
    icon(d,0,3,75,'stroller',bg=AQUA)
    icon(d,75,3,75,'wheel',bg=AQUA)
    d.rounded_rectangle((160,6,248,78),4,AQUA)
    d.rectangle((171,26,211,68),outline=INK,width=3)
    for j in range(3): icon(d,174+j*11,30,12,'man',bg=INK)
    for j in range(3):
        x=180+j*11
        d.ellipse((x-3,35,x+3,41),INK); d.rectangle((x-3,43,x+3,62),INK)
    arrow(d,225,26,'up',11,INK); arrow(d,225,58,'down',11,INK)
    arrow(d,302,42,'right',29,AQUA)
    return im


def gate(left=False):
    im,d=sheet(397,84)
    fit(im,(15,17,107,43),'Gates',EN,LIME)
    fit(im,(14,53,54,68),'登机口',ZH,LIME)
    fit(im,(65,53,103,68),'탑승구',KO,LIME)
    fit(im,(122,17,255,67),'搭乗口',JP,LIME)
    d.rounded_rectangle((266,12,326,72),3,LIME)
    d.polygon(((270,42),(274,39),(287,45),(314,30),(322,30),(320,34),(284,53)),INK)
    d.polygon(((292,44),(282,31),(289,31),(305,39)),INK)
    d.line((272,62,319,62),INK,3)
    if left:
        group=im.crop((0,0,336,84))
        d.rectangle((0,0,396,83),INK)
        im.paste(group,(60,0))
        arrow(d,36,42,'left',23)
    else:
        arrow(d,361,42,'right',23)
    return im


def advisory():
    im,d=sheet(180,242,'#eef4ed')
    d.rectangle((0,0,180,38),BLUE)
    fit(im,(17,10,163,28),'健康相談室  |  Health',JP,WHITE)
    d.ellipse((57,53,123,119),BLUE)
    d.rectangle((83,66,97,106),WHITE); d.rectangle((70,79,110,93),WHITE)
    fit(im,(13,135,166,153),'検疫官にご相談ください',JP,NAVY)
    fit(im,(19,163,160,176),'Quarantine consultation',EN,BLUE)
    d.line((16,190,164,190),'#7f948c',1)
    fit(im,(14,202,91,217),'健康咨询',ZH,NAVY)
    fit(im,(110,201,166,217),'건강상담',KO,NAVY)
    return im


def denied():
    im,d=sheet(86,86,'#25262c')
    d.ellipse((15,13,71,69),'#bf3c40')
    d.rectangle((19,35,67,47),WHITE)
    return im


def flightboard():
    """Three pairs of displays. Use two languages in alternate panels."""
    data = json.loads((Path(__file__).resolve().parents[2] /
                       'Assets/Source/Flights.json').read_text())
    im,d = sheet(648,244,'#12212a')
    flights = data['departures']
    for column in range(3):
        group = flights[7*column:7*column+7]
        for j in range(2):
            x,y = 216*column,122*j
            d.rectangle((x,y,x+215,y+17),'#17252c')
            fit(im,(x+6,y+4,x+75,y+13),('出 発 便','Departures')[j],
                (JP,EN)[j],WHITE)
            fit(im,(x+177,y+4,x+209,y+13),data['asOf'],EN,WHITE)
            for k,item in enumerate(group):
                v = y+18+k*14
                d.rectangle((x,v,x+215,v+13), ('#273640','#1d2c33')[k%2])
                city = data['airports'][item['airport']][j]
                fit(im,(x+5,v+3,x+30,v+10),item['scheduled'],EN,'#adf2ff')
                fit(im,(x+34,v+2,x+34+min(74,len(city)*(5 if j else 10)),v+11),
                    city,(JP,EN)[j],WHITE)
                fit(im,(x+110,v+3,x+143,v+10),item['flight'],EN,'#daf5ff')
                g = str(item['gate'] or '—')
                if item['gate']:
                    fit(im,(x+150,v+3,x+150+len(g)*6,v+10),g,EN,LIME)
                else:
                    d.line((x+150,v+7,x+159,v+7),LIME)
                if item.get('estimated'):
                    fit(im,(x+173,v+3,x+205,v+10),item['estimated'],EN,LIME)
    return im


def waterfront(w,h,day=False):
    """An illustrated view across Osaka Bay for the campaign lightbox and ribbon."""
    rng=Random(2009 if day else 2013)
    f=lambda x,z:(round(x*w),round(z*h))
    im,d=sheet(w,h)
    def gradient(a,b,start,end):
        for j in range(a,b):
            t = (j-a)/(b-a)
            c = tuple(round(i+t*(k-i)) for i,k in zip(start,end))
            d.line((0,j,w,j),c)
    y=int(.76*h)
    gradient(0,y,(52,160,213) if day else (6,20,43),
             (247,239,200) if day else (149,76,102))
    gradient(y,h,(94,173,201) if day else (26,56,79),
             (34,116,155) if day else (7,30,52))
    r=int(.092*h)
    x0,y0=f(.73,.33)
    d.ellipse((x0-r,y0-r,x0+r,y0+r),'#fff7d8')
    if day:
        for _ in range(38):
            a,b=f(rng.uniform(.55,1.0),rng.uniform(.07,.42))
            d.line((a,b,a+rng.randint(5,70),b),'#e2f2e9')
    else:
        for _ in range(65):
            d.point((rng.randint(0,w),rng.randint(0,y//2)),'#d5e7fc')
    for k,col in enumerate(('#85b5bf','#568999','#266479') if day
                           else ('#6b536d','#4b4563','#223752')):
        pts = []
        for i in range(w):
            a = i/w
            v=.55+k*.07+.043*sin(a*19+3*k)+.023*cos(a*56+k*7)+rng.uniform(0,.015)
            pts.append(f(a,v))
        d.polygon([(0,y),*pts,(w,y)],col)
    if day:
        # Suspension bridge silhouette, crossing a low, wooded coastline.
        c='#274e62'
        a,b=int(.38*w),int(.89*w)
        for u in (a,b):
            d.rectangle((u-2,int(.4*h),u+2,y),c)
            d.rectangle((u-5,y-8,u+5,y),'#203f4c')
            d.ellipse((u-1,int(.39*h),u+1,int(.39*h)+2),'#ff9b57')
        d.line((0,.66*h,w,.66*h),c,4)
        for l,r,sag in ((a,b,.235),(a-(b-a),a,.29),(b,b+(b-a),.29)):
            curve=[]
            for i in range(l,r+1):
                v=.4+sag*4*(i-l)*(r-i)/(r-l)**2
                curve.append((i,round(h*v)))
                if i%9==0 and v<.65:
                    d.line((i,h*v,i,.65*h),c)
            d.line(curve,c,2)
        fit(im,(round(w*.061),round(h*.122),round(w*.56),round(h*.20)),
            'Welcome to Kansai',EN,WHITE)
        fit(im,(round(w*.062),round(h*.24),round(w*.31),round(h*.293)),
            '関西へようこそ',JP,WHITE)
    else:
        for _ in range(168):
            x = rng.randint(0,w)
            u = x+rng.randint(4,21)
            t = round(.76*h-rng.uniform(.025,.34)*h)
            if .24*w < x < .60*w and t<.56*h: t=round(.63*h)
            d.rectangle((x,t,u,y),rng.choice(('#11223b','#14223c','#192b44')))
            for i in range(x+1,u-1,3):
                for j in range(t+2,y,4):
                    if rng.random()>.54:
                        d.point((i,j),rng.choice(('#a5d6fa','#ffcf99','#ffd25c')))
        x0,y0=f(.16,.55)
        r=round(.19*h)
        for i in range(32):
            a=2*pi*i/32
            x,y1=x0+cos(a)*r,y0+sin(a)*r
            d.line((x0,y0,x,y1),'#699aae')
            d.ellipse((x-1,y1-1,x+1,y1+1),'#ffb182')
        d.ellipse((x0-r,y0-r,x0+r,y0+r),outline='#ffee9e',width=2)
        for s in (-1,1):
            d.line((x0,y0,x0+s*r*.45,y0+r*1.1),'#bbd3d5',2)
        fit(im,(round(w*.298),round(h*.176),round(w*.604),round(h*.365)),
            'W E L C O M E    T O    K A N S A I',EN,WHITE)
        fit(im,(round(w*.385),round(h*.44),round(w*.515),round(h*.56)),
            '関 西 へ よ う こ そ',JP,WHITE)
    for _ in range(w*2):
        x = rng.randrange(w)
        t = rng.randrange(y,h)
        c = rng.choice(('#7cbccf','#bce4db','#fff6b6') if day
                       else ('#284762','#306689','#f6c475','#916f7b'))
        d.line((x,t,x+rng.randint(1,9),t),c)
    return im


def caution():
    im,d = sheet(76,124,'#ebe6dc')
    for y in (33,91):
        d.ellipse((12,y-26,64,y+26),outline='#ad3b38',width=6)
        d.line((21,y-11,25,y-11,32,y+11,51,y+11),NAVY,3)
        d.rectangle((30,y-7,49,y+7),outline=NAVY,width=3)
        for x in (35,46): d.ellipse((x-3,y+10,x+3,y+16),NAVY)
        if y>60: d.line((36,y-10,37,y-14,43,y-14,44,y-10),NAVY,3)
        d.line((20,y-17,55,y+17),'#ad3b38',5)
    return im


def tactile():
    im,d = sheet(192,42,'#edb72c')
    for x in range(6,192,10):
        for y in range(6,42,10):
            d.ellipse((x-2,y-2,x+3,y+3),'#be8920')
            d.ellipse((x-3,y-3,x+2,y+2),'#ffdb5f')
    return im


def level():
    im,d = sheet(74,38,'#1d272a')
    fit(im,(10,7,42,31),'3F',EN,AQUA)
    arrow(d,57,19,'down',9,AQUA)
    return im


def lift_header():
    # Destination above the closed landing. Level number on the LCD below
    # refers to the current floor, as on an ordinary arrival annunciator.
    im,d=sheet(440,88)
    arrow(d,30,44,'down',21)
    fit(im,(58,20,117,68),'1F',EN,LIME)
    icon(d,129,14,60,'bag')
    fit(im,(205,10,329,35),'手荷物受取所',JP,LIME)
    fit(im,(205,51,343,74),'Baggage Claim',EN,LIME)
    fit(im,(357,17,423,33),'行李提取',ZH,LIME)
    fit(im,(354,51,426,68),'수하물 찾기',KO,LIME)
    return im


def lift_access():
    im,d=sheet(48,48,'#2d5377')
    icon(d,2,2,44,'wheel',bg=WHITE)
    return im


def access(door=False):
    if door:
        im,d=sheet(84,104,'#d2c6b4')
        icon(d,12,6,62,'wheel',bg='#324557')
        fit(im,(6,73,78,90),'All Gender',EN,NAVY)
    else:
        im,d=sheet(142,218,'#3a3940')
        icon(d,4,9,76,'wheel',bg=WHITE)
        icon(d,67,13,44,'woman',bg=WHITE)
        icon(d,96,8,46,'man',bg=WHITE)
        fit(im,(10,92,132,110),'オールジェンダー',JP,WHITE)
        fit(im,(21,120,121,138),'All Gender',EN,WHITE)
        icon(d,8,155,56,'stroller',bg=WHITE)
        d.rectangle((78,159,123,201),'#507991')
        icon(d,78,159,45,'wheel',bg=WHITE)
    return im


def fire():
    im,d=sheet(102,76,'#f2ede2')
    d.rectangle((0,0,101,44),'#ac352b')
    fit(im,(6,7,96,38),'消火器',JP,WHITE)
    fit(im,(6,51,96,67),'Extinguisher',EN,'#ac352b')
    return im


def connect():
    im,d=sheet(416,100)
    arrow(d,40,50,'up',31)
    icon(d,84,15,70,'transfer')
    fit(im,(170,28,291,70),'乗り継ぎ',JP,LIME)
    fit(im,(302,22,402,44),'Transfer',EN,LIME)
    fit(im,(301,59,342,79),'转机',ZH,LIME)
    fit(im,(361,59,401,79),'환승',KO,LIME)
    return im


def consultation(direction):
    im,d=sheet(209,116,'#eef4f8')
    d.rectangle((0,0,208,36),'#2f78b5')
    fit(im,(29,8,179,29),'健康相談実施中',JP,WHITE)
    fit(im,(23,43,186,57),'お気軽にお声がけください',JP,NAVY)
    t=39 if direction=='left' else 0
    arrow(d,23 if t else 184,88,direction,15,'#2268a1')
    fit(im,(31+t,70,136+t,89),'健康相談室',JP,'#bd3838')
    fit(im,(24+t,96,145+t,107),'Health consultation',EN,'#be4543')
    return im


def passengers():
    im,d=sheet(158,43,'#18212b')
    d.line((3,37,154,37),'#46708c',1)
    fit(im,(8,9,53,29),'乗 客',JP,'#98dffc')
    fit(im,(62,12,147,28),'Passenger',EN,'#98dffc')
    return im


def signs():
    out = {
        'ingress_print_fire':fire(), 'ingress_film_access':access(True),
        'ingress_panel_wc':access(), 'ingress_lit_wc_right':wc(True),
        'ingress_way_connect':connect(), 'ingress_lcd_passengers':passengers(),
        'ingress_way_arrive':arrivals(), 'ingress_way_split':arrivals(True),
        'ingress_way_incoming':incoming(), 'ingress_way_claim':claim(),
        'ingress_way_baggage':lineboard('手荷物受取・税関','Baggage Claim / Customs',
                                          '行李提取·海关','수하물 수취·세관'),
        'ingress_way_health':lineboard('検疫','Quarantine','检疫','검역',296),
        'ingress_way_transfer':lineboard('国際線乗り継ぎ','International Transfer',
                                           '国际转机','국제선 환승'),
        'ingress_way_security':lineboard('保安検査','Security Check',
                                         '安全检查','보안검색',332),
        'ingress_way_foreign':lineboard('外国人','Foreign Passports','外国护照','외국인',344),
        'ingress_way_japan':lineboard('日本人','Japanese Passports','日本护照','일본인',344),
        'ingress_way_gates':gate(), 'ingress_way_gates_left':gate(True), 'ingress_lit_wc':wc(),
        'ingress_film_lift':lift(), 'ingress_panel_stop':denied(),
        'ingress_print_health':advisory(), 'ingress_lcd_transfer':flightboard(),
        'ingress_panel_cart':caution(), 'ingress_film_tactile':tactile(),
        'ingress_lcd_level':level(), 'ingress_way_lift':lift_header(),
        'ingress_film_wheel':lift_access(),
        'ingress_lcd_bay':waterfront(696,116),
        'ingress_lit_bank':waterfront(372,348,True),
    }
    for side in ('n','s'):
        out['ingress_way_entry_'+side] = entry(side)
    for kind in ('transfer','bag'):
        out['ingress_panel_'+kind+'_up'] = marker(kind,'up').resize((74,168),Image.Resampling.LANCZOS)
    for direction in ('left','right'):
        out['ingress_lcd_consult_'+direction] = consultation(direction)
        out['ingress_way_branch_'+direction] = split_transfer(direction)
        for kind in ('transfer','bag'):
            out['ingress_panel_'+kind+'_'+direction] = marker(kind,direction)
    out.update(ingress_shop_signs.signs())
    out.update(ingress_desks_signs.signs())
    return out
