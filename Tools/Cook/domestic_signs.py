"""T1 domestic signs, screen art and printed matter for the offline scene.

Gate numbers, directions, fabric colours and media are informed by
https://www.kansai-airport.or.jp/flight/route/t1_dep
https://www.kansai-airport.or.jp/faq/766
https://saitoshika-west.com/blog-entry-8334.html (18–21, 33–53)
https://tabicoffret.com/article/80853/ (61, 62)
https://note.com/yadoxu0121/n/na0a119a94f75 (38)
References/03_Renovation/Populous_Domestic, 03_pop5_04.
The directory, pictograms, group panel and tourism panels are redrawn
for the fitted geometry. No photo is packed into the atlas. The scene
has historical international departures and domestic arrivals only.
Display the photographed servicing standby on the domestic desks.
Do not infer domestic departure times, destinations or allocations.
"""
from math import cos, exp, pi, sin
from random import Random
from PIL import Image, ImageDraw
from canyon_signs import JA, JA_BOOK, ZH, KO, symbol
from flightboards import BOLD, REGULAR, DIGITS, put
import domestic_checkin_signs
import domestic_claim_signs
import domestic_assist_signs
import domestic_retail_signs

DARK='#19171B'
LIME='#E5F775'
WHITE='#F7F6ED'
BRIGHT='#F7FAF8'
INK='#262734'
MINT='#A5D4C3'
RED='#DB5349'
SAND='#E6B966'


def _canvas(w,h,background=DARK):
    im=Image.new('RGB',(w,h),background)
    return im,ImageDraw.Draw(im)


def _arrow(d,x,y,theta=0,r=20,ink=LIME):
    a,b=cos(theta),sin(theta)
    d.polygon([(round(x+r*(u*a-v*b)),round(y+r*(u*b+v*a)))
               for u,v in ((-.116,.956),(.116,.956),(.116,-.51),
                           (.639,.015),(.804,-.15),(0,-.958),
                           (-.804,-.15),(-.639,.015),(-.116,-.51))],fill=ink)


def _blade(label,turn=0,w=269,h=45,language=None,icon=None):
    """Arrows follow the viewer, including the reverse sides of the fork."""
    im,d=_canvas(w,h)
    arrow=h*.495
    _arrow(d,w-arrow if turn==1 else arrow,h/2,turn*pi/2,h*.353)
    x=10 if turn==1 else int(h*.94)
    available=w-h-7
    if icon:
        sz=round(h*.732)
        symbol(im,x,round((h-sz)/2),sz,icon,LIME,DARK)
        x+=sz+8
        available-=sz+8
    if language:
        ja,en,zh,ko=language
        n=round(available*(.632 if label else 1.))
        put(d,x,h*.251,n,ja,round(h*.324),LIME,JA)
        put(d,x,h*.562,n,en,round(h*.213),LIME,BOLD)
        put(d,x,h*.824,n*.432,zh,round(h*.2),LIME,ZH)
        put(d,x+n*.462,h*.825,n*.536,ko,round(h*.188),LIME,KO)
        x+=n+5
        available-=n+5
        if label:
            d.line((x-8,9,x-8,h-10),'#9BA37F',1)
    if label:
        put(d,x,h*.5,available,label,round(h*.655),LIME,BOLD,
            'left' if len(label)<8 and not language else 'center')
    return im


def _gallery_sign(inbound):
    """Long black soffit at the split floor, photos 18 and 56.

    Keep the generous blank end and the large single-line Japanese title.
    The arrival legend faces returning passengers only.
    """
    im,d=_canvas(439,46)
    if inbound:
        _arrow(d,30,23,-pi/2,16)
        symbol(im,55,7,32,'arrival',LIME,DARK)
        put(d,96,23,53,'到着',25,LIME,JA)
        put(d,158,14,100,'Arrivals',15,LIME,BOLD)
        put(d,158,32,35,'到达',11,LIME,ZH)
        put(d,193,32,49,'도착',11,LIME,KO)
        d.line((246,6,246,40),'#928D6A')
        symbol(im,258,8,30,'bags',LIME,DARK)
        put(d,297,15,135,'手荷物受取所',16,LIME,JA)
        put(d,297,33,135,'Baggage Claim',13,LIME,BOLD)
    else:
        _arrow(d,69,23,0,16)
        symbol(im,94,7,32,'departure',LIME,DARK)
        put(d,135,23,89,'搭乗口',28,LIME,JA)
        put(d,231,14,96,'Gates',16,LIME,BOLD)
        put(d,231,32,40,'登机口',11,LIME,ZH)
        put(d,275,32,67,'탑승구',11,LIME,KO)
    return im


def _column(fork,arriving=False):
    """Flush directional on the cylindrical entrance and on the 38 pier."""
    if fork:
        im,d=_canvas(70,130)
        for y,n,t in ((31,38,1),(96,39,-1)):
            put(d,1,y,40,str(n),26,LIME,BOLD,'center')
            _arrow(d,53,y,t*pi/2,12)
        return im
    im,d=_canvas(48,144)
    _arrow(d,24,19,0,15)
    symbol(im,10,39,28,'arrival' if arriving else 'departure',LIME,DARK)
    words=('到着','Arrivals','到达','도착') if arriving else ('搭乗口','Gates','登机口','탑승구')
    for y,label,size,font in zip((81,99,115,129),words,(14,13,11,11),(JA,BOLD,ZH,KO)):
        put(d,1,y,46,label,size,LIME,font,'center')
    return im


def _welcome(banner):
    """Photo 55, ceiling pennant and standing portrait display.

    The moving commercial and its date cannot be read in the photograph.
    Use an original Kansai night skyline and no airline or flight details.
    """
    if banner:
        im,d=_canvas(56,87,'#F6F5F1')
        d.polygon(((4,27),(51,5),(35,37),(26,24)),fill='#4F91AE')
        d.polygon(((26,24),(51,5),(21,26),(23,39)),fill='#143854')
        d.polygon(((0,43),(56,40),(56,74),(0,79)),fill='#152B53')
        put(d,2,51,52,'Welcome to',9,BRIGHT,BOLD,'center')
        put(d,2,65,52,'KANSAI',13,BRIGHT,BOLD,'center')
        return im
    im,d=_canvas(75,133,'#142340')
    for y in range(89):
        t=y/88
        d.line((0,y,74,y),(round(20+157*t*t),round(35+50*t),round(64+58*t)))
    d.ellipse((49,51,64,66),'#F8C480')
    for i in range(16):
        x=i*5-3
        y=64+(i*31)%16
        d.rectangle((x,y,x+6,94),'#292739' if i%2 else '#233153')
        for j in range(5):
            if (i+j*5)%4:
                d.line((x+1,y+3+j*3,x+3,y+3+j*3),'#F3D191')
    d.polygon(((27,82),(33,35),(34,35),(40,82)),fill='#333248')
    for y in (44,50,56,62,68,74):
        d.line((32-(y-44)//7,y,35+(y-44)//7,y),'#EC9987')
    d.rectangle((27,54,40,59),fill='#282C4B')
    d.line((27,55,40,55),'#F2CC83')
    for i in range(21):
        x=i*17%69
        y=94+i*13%16
        d.line((x,y,x+3+(i%4),y),('#9E6382','#6069AA','#F1B275')[i%3])
    put(d,3,13,69,'関西の夜景',12,WHITE,JA,'center')
    put(d,4,29,67,'K A N S A I',10,WHITE,BOLD,'center')
    put(d,3,119,69,'Kansai at night',9,WHITE,REGULAR,'center')
    return im


def _signage():
    data={'dom_way_gate_band':_gallery_sign(False),
          'dom_way_bag_band':_gallery_sign(True),
          'dom_way_column':_column(False),
          'dom_way_inbound':_column(False,True),
          'dom_lcd_welcome':_welcome(False),
          'dom_print_welcome':_welcome(True),
          'dom_way_38_39':_column(True)}
    def add(key,*args,**kwargs):
        data['dom_way_'+key]=_blade(*args,**kwargs)
    # Timber-lined fork shown in photos 34 and 62. A vertical blade
    # remains visible beyond the last horizontal overhead sign.
    im,d=_canvas(104,108)
    _arrow(d,16,29,0,13)
    put(d,32,29,68,'38–40',24,LIME,BOLD,'center')
    put(d,19,78,42,'41',27,LIME,BOLD,'center')
    _arrow(d,79,78,pi/2,16)
    data['dom_way_pier_post']=im
    add('depart','',0,354,56,('国内線出発','Domestic Departures','国内线出发','국내선 출발'),'departure')
    add('rail','',0,354,56,('鉄道・駅','Railways','铁路・车站','철도・역'),'rail')
    add('market','',0,338,56,('ショップ・レストラン','Shops & Restaurants','商店・餐饮','상점・레스토랑'),'shop')
    add('market_right','',1,326,53,('ショップ・レストラン','Shops & Restaurants','商店・餐饮','상점・레스토랑'),'shop')
    for k,t in (('',0),('_left',-1),('_right',1)):
        add('gates'+k,'24–27, 38–41, 211–212',t,326,48)
        add('bags'+k,'',t,369,56,('到着・手荷物受取所','Arrivals / Baggage Claim','到达・行李提取','도착・수하물 수취'),'bags')
    add('bus','211–212',0,303,48)
    add('bus_lift','211–212',0,228,41,icon='lift')
    add('lift_up','2F',0,202,36,icon='lift')
    add('lift_turn','2F',1,202,36,icon='lift')
    add('bus_left','24–25, 211–212',-1,310,55)
    add('bus_right','211–212',1,270,48)
    add('cross','24–25, 211–212',0,310,54)
    add('north','24',0,198,35)
    for key,label,turn in (('fortyone','41',0),('forty','40–41',0),
                           ('end','38–39',0),('end_left','38–39',-1),
                           ('end_right','38–39',1),('last','38',0),
                           ('from_end','39–41',0)):
        add(key,label,turn,218,28)
    for name,left,right,angle in (('split','26–27','38–41',-1),
                                  ('pier','38–40','41',0),
                                  ('coach','212','211',-1)):
        # At the bottom of the descent (-Y) the passenger sees 212 on
        # screen left (+X), 211 on screen right (-X).
        im,d=_canvas(330,53)
        _arrow(d,26,26,angle*pi/2,17)
        _arrow(d,304,26,(0 if name=='split' else pi/2),17)
        put(d,48,26,105,left,31,LIME,BOLD,'center')
        put(d,177,26,105,right,31,LIME,BOLD,'center')
        d.line((164,8,164,44),'#8F976E',1)
        data['dom_way_'+name]=im
    return data


def _gate(n,column=False):
    im,d=_canvas(74,72,'#18171A')
    put(d,3,35,68,str(n),61 if not column else 55,
        LIME if column else WHITE,BOLD if column else DIGITS,'center')
    return im if n>=100 else im.resize((60,58),Image.Resampling.LANCZOS)


def _lcd(idle):
    im,d=_canvas(183,100,'#25205F')
    for j in range(100):
        f=(1.-abs(j-62)/70)
        base=(53,45,124) if idle else (24,20,91)
        rgb=tuple(round(a+f*b) for a,b in zip(base,(15,20,56)))
        d.line((0,j,182,j),fill=rgb)
    d.rectangle((0,78,182,89),fill='#38378D' if idle else '#292AA1')
    d.line((0,78,182,78),fill='#6E75B3')
    put(d,7,12,169,'関西国際空港',10,'#CACCE6',JA_BOOK)
    put(d,7,40,169,'出発準備中' if idle else '国内線',23,BRIGHT,JA,'center')
    put(d,7,65,169,'Servicing' if idle else 'Domestic',15,BRIGHT,BOLD,'center')
    put(d,7,84,169,'搭乗口    Boarding Gate',9,'#E6E9FF',JA_BOOK,'center')
    return im


def _group():
    im,d=_canvas(87,158,'#F5F4ED')
    put(d,4,12,79,'ご搭乗の順番',12,INK,JA,'center')
    put(d,4,26,79,'Boarding groups',9,INK,BOLD,'center')
    d.line((5,35,81,35),'#8C8881',1)
    for i,c in enumerate(('#943642','#445681','#3E785B','#407E79','#76837A')):
        y=42+20*i
        d.rectangle((4,y,82,y+17),fill=c)
        put(d,8,y+9,50,'Group',11,WHITE,BOLD)
        put(d,59,y+9,19,str(i+1),15,WHITE,BOLD,'center')
    put(d,2,150,83,'搭乗券をご確認ください',8,INK,JA_BOOK,'center')
    return im


def _indicator(go):
    im,d=_canvas(32,66,'#192129')
    d.ellipse((3,5,29,31),fill='#199E66' if go else '#C42C35')
    if go:
        _arrow(d,16,18,r=9,ink=WHITE)
    else:
        d.rectangle((8,16,24,20),fill=WHITE)
    if go:
        put(d,1,46,30,'自動',13,'#96EFA8',JA,'center')
    else:
        d.rectangle((7,45,25,48),fill='#E0515A')
    return im


def _warning():
    im,d=_canvas(38,132,'#F0F1E8')
    d.rectangle((0,0,37,27),fill='#ECD24F')
    d.polygon(((19,4),(8,23),(30,23)),fill=INK)
    d.line((19,10,19,17),fill=WHITE,width=2)
    d.ellipse((18,19,20,21),fill=WHITE)
    for i,ch in enumerate('足もとにご注意'):
        put(d,2,36+i*14,34,ch,13,INK,JA,'center')
    return im


def _stop():
    im,d=_canvas(48,48,'#F1F2ED')
    d.ellipse((2,2,45,45),fill='#BC2839')
    d.rectangle((9,19,38,28),fill=WHITE)
    return im


def _people(which):
    large=which=='wc'
    im,d=_canvas(205 if large else 62,189 if large else 62,'#27232A')
    def person(x,y,s,dress=False):
        c=RED if dress else MINT
        def part(l,b,r,t):
            return round(x+l*s),round(y+b*s),round(x+r*s),round(y+t*s)
        d.ellipse(part(-10,0,10,20),fill=c)
        if dress:
            d.polygon([part(u,v,0,0)[:2] for u,v in
                       ((-12,25),(12,25),(22,31),(27,63),(21,64),(14,41),
                        (12,48),(23,83),(11,83),(10,134),(3,134),(2,83),
                        (-2,83),(-3,134),(-10,134),(-11,83),(-23,83),
                        (-12,48),(-14,41),(-21,64),(-27,63),(-22,31))],fill=c)
        else:
            d.rounded_rectangle(part(-21,25,21,76),round(9*s),fill=c)
            d.rectangle(part(-13,42,13,85),fill=c)
            for side in (-1,1):
                u=8*side
                d.rectangle(part(u-5,73,u+5,132),fill=c)
                v=15*side
                d.rectangle(part(v-1,41,v+1,80),fill='#27232A')
    def wheelchair(x,y,s):
        def line(pts):
            d.line([(x+s*u,y+s*v) for u,v in pts],fill='#77B3AC',width=round(5*s),joint='curve')
        d.arc((x-22*s,y-24*s,x+22*s,y+20*s),334,260,'#77B3AC',max(2,round(5*s)))
        line(((-4,-39),(-1,-12),(20,-12),(30,12),(38,9)))
        line(((-3,-26),(13,-26)))
        d.ellipse((x-11*s,y-53*s,x+s,y-41*s),fill='#77B3AC')
    if large:
        person(39,20,1.07)
        person(163,17,1.09,True)
        wheelchair(93,134,1.25)
    elif which=='access':
        wheelchair(25,43,.718)
    elif which=='baby':
        d.ellipse((24,7,38,21),fill=WHITE)
        d.rounded_rectangle((20,23,42,40),6,fill=WHITE)
        d.rectangle((26,36,36,45),fill='#27232A')
        for side in (-1,1):
            x=31+side*8
            d.line((x,27,x+side*10,20,x+side*12,16),fill=WHITE,width=5)
            d.line((x,38,x+side*4,45,x+side*1,53),fill=WHITE,width=7)
    else:
        person(31,5,.391,which=='ladies')
    return im.resize((147,136),Image.Resampling.LANCZOS) if large else im


def _directory():
    # Redrawn to match the photographed sign (photo 33). No fictitious
    # 'you are here' dot on duplicates used at different positions.
    im,d=_canvas(455,184,'#BDE0DC')
    d.rectangle((0,0,454,37),fill='#29373C')
    d.ellipse((9,6,35,32),fill='#BDE0DC')
    put(d,9,18,27,'i',22,INK,BOLD,'center')
    put(d,44,18,200,'国内線エリアご案内',20,'#C1E8DF',JA)
    put(d,248,12,202,'Domestic Departure Area',14,'#C1E8DF',BOLD)
    put(d,248,26,102,'国内线出发区',10,'#C1E8DF',ZH)
    put(d,344,26,105,'국내선 출발 구역',10,'#C1E8DF',KO)
    d.rectangle((10,63,444,162),fill='#394453')
    paper='#EDEFE3'
    d.rectangle((18,77,109,97),fill=paper)
    d.rectangle((99,80,144,114),fill=paper)
    d.rectangle((10,139,137,155),fill=paper)
    d.rectangle((111,101,206,155),fill='#E5D8BE')
    d.rectangle((193,80,218,151),fill=paper)
    d.rectangle((210,77,278,98),fill=paper)
    d.rectangle((210,105,297,130),fill=paper)
    d.rectangle((294,117,366,130),fill=paper)
    d.rectangle((359,105,440,130),fill=paper)
    d.rectangle((128,154,176,177),fill=paper)
    for x,n in ((30,24),(99,25),(217,26),(266,27),(226,41),(286,40),(375,39),(427,38)):
        y=83 if n<28 else 123
        d.line((x,56 if n<28 else 130,x,76 if n<28 else 148),'#475969',width=3)
        put(d,x-10,y,20,str(n),10,INK,BOLD,'center')
    put(d,43,92,56,'211–212',10,INK,BOLD,'center')
    put(d,115,120,81,'ショップ・レストラン',9,INK,JA,'center')
    put(d,113,130,86,'Shops & Restaurants',8,INK,BOLD,'center')
    put(d,18,147,85,'←  到着    Arrivals',10,INK,JA,'center')
    put(d,129,166,45,'Lounge',10,INK,BOLD,'center')
    for x in (50,120,289,360):
        d.rectangle((x,49,x+11,59),fill='#26383D')
        put(d,x,54,12,'i',9,'#BDE0DC',BOLD,'center')
    path=((178,108),(202,108),(213,111),(291,111),(301,123),(354,123),(365,111),(432,111))
    for (x,y),(a,b) in zip(path,path[1:]):
        n=max(2,round(((a-x)**2+(b-y)**2)**.5/6))
        for i in range(n):
            d.line((x+(a-x)*i/n,y+(b-y)*i/n,x+(a-x)*(i+.5)/n,y+(b-y)*(i+.5)/n),
                   fill='#BB4542',width=2)
    d.polygon(((431,107),(437,111),(431,115)),fill='#BB4542')
    return im


def _financier():
    """An original baked-almond cake illustration for the lighted wall.

    The brown end panel and the name are visible in the opening photo
    (18). No dated copy, photographs or advertising files are embedded.
    """
    im,d=_canvas(338,82,'#6C3426')
    d.rounded_rectangle((245,4,333,77),4,outline='#C08F66')
    put(d,250,24,79,'H',17,'#F6E5D7',BOLD,'center')
    put(d,249,40,81,'HENRI CHARPENTIER',10,'#FFFAED',BOLD,'center')
    put(d,248,55,82,'フィナンシェ',10,'#F4D2B0',JA,'center')
    d.line((268,65,311,65),'#C08F66')
    # A browned rounded lip, grain and a split centre, seen obliquely.
    # Defocus the far cake and feather the foreground contact shadow.
    px=im.load()
    rnd=Random(8117)
    def clip(t):
        return min(1.,max(0.,t))
    def mix(a,b,t):
        return tuple(u+(v-u)*t for u,v in zip(a,b))
    for y in range(82):
        for x in range(241):
            out=(239.,244.,243.)
            z=y+.025*x
            if z<25:
                far=mix((255,181,94),(134,52,22),clip(z/9))
                far=mix(far,(241,148,68),clip((z-10)/9))
                out=mix(out,far,clip((24-z)/5)*clip((222-x-z*.16)/8))
            edge=68.3+.009*x
            shade=clip((184-x)/16)*exp(-((y-edge)/6)**2)
            out=mix(out,(100,86,37),shade*.66)
            noise=rnd.random()-.5
            side=x+.433*(y-45)+.7*noise
            if side<173.3+min(0,(y-39)*.76) and 35<y<edge+noise:
                t=clip((y-45-.013*x)/24)
                face=mix((153,62,22),(242,148,56),clip(t*2.3))
                face=mix(face,(182,85,26),clip((t-.73)*3.3))
                out=tuple(c+noise*22 for c in face)
            v=(y-33-.021*x)/16
            u=(x-73+v*12)/104
            r=abs(u)**10+abs(v)**6+noise*.107
            top=exp(-1.91*u*u)
            rise=top*(1+.071*sin(x*.321)+.045*sin(x*.69))
            # The split extends above the far edge, with a pale crumb.
            if r<1. or (abs(u)<.83 and -1.-.74*rise<v<.2):
                crust=clip(.55*r+.45*abs(v)) if v>-.7 else .68
                face=mix((252,185,75),(184,75,30),crust)
                raised=clip((rise-.29-abs(v+.71)*.43)*1.73)
                face=mix(face,(255,227,150),raised)
                spec=55*max(0,noise+.21)**3
                out=tuple(c+noise*42+spec for c in face)
            px[x,y]=tuple(round(min(255,max(0,c))) for c in out)
    return im


def _fire():
    im,d=_canvas(48,66,'#E7E1DB')
    d.rectangle((0,0,47,19),'#AD2425')
    put(d,2,10,44,'消火器',13,'#FFF5EF',JA,'center')
    d.rectangle((18,34,30,57),'#AF2C29')
    d.rectangle((22,30,26,36),'#AF2C29')
    d.line((19,26,31,30,32,28,19,30),'#2A2A26',2)
    d.arc((11,30,28,45),170,270,'#29272A',2)
    d.line((11,37,11,44),'#29272A',2)
    return im


def _locker_notice():
    """Paper leaf on MH-5 and MH-6, photos at multiecube.com/location/1293
    and /1295. Schematic diagrams only. No inferred prices or QR codes.
    """
    im,d=_canvas(54,80,'#E7E9E5')
    d.rectangle((2,2,51,12),'#568DAB')
    put(d,4,7,46,'ロッカー',8,WHITE,JA,'center')
    put(d,1,18,52,'Lockers',9,'#375567',BOLD,'center')
    for j in range(3):
        y=26+j*17
        d.rectangle((4,y,17,y+13),outline='#5A6570')
        d.rectangle((6,y+2,15,y+8),fill=('#CCAD64','#8EADC2','#92A399')[j])
        d.line((9,y+11,12,y+11),'#5A6570')
        for i in range(4):
            d.line((22,y+1+i*3,48-(i*j*7)%9,y+1+i*3),'#70787B')
    return im


def _panel(key):
    """Original prints evoking the travel panels on a wood-lined wall."""
    im,d=_canvas(269,79,{'bake':'#F9EBD8','sky':'#192B47','route':'#194053','kansai':'#F7E1BD'}[key])
    if key=='bake':
        # An editorial illustration of a traditional gift box.
        d.polygon(((154,29),(200,13),(257,31),(212,49)),fill='#883C25')
        d.polygon(((154,29),(212,49),(212,73),(154,53)),fill='#AA5D39')
        d.polygon(((212,49),(257,31),(257,55),(212,73)),fill='#733E30')
        for row in range(3):
            for col in range(3):
                x=171+row*15+col*13
                y=25+row*5-col*5
                d.ellipse((x-9,y-7,x+10,y+7),fill='#AC743D')
                d.ellipse((x-8,y-8,x+9,y+4),fill='#ECC583')
                d.arc((x-6,y-7,x+5,y+1),202,357,fill='#FFF4D8',width=2)
        d.line((188,13,232,40,232,65),'#F9CC79',3)
        d.line((176,37,218,15),'#F9CC79',3)
        put(d,13,22,128,'関西のおみやげ',17,'#693321',JA)
        put(d,14,45,126,'KANSAI  GIFTS',14,'#75372A',BOLD)
        d.line((14,60,120,60),'#A56847',1)
    elif key=='sky':
        for i in range(79):
            t=i/78
            d.line((0,i,268,i),fill=(17+int(t*32),43+int(t*71),75+int(t*83)))
        d.arc((82,12,282,132),210,355,fill='#AAE1F6',width=1)
        d.polygon(((130,50),(152,45),(192,43),(174,23),(181,21),(212,43),
                   (241,44),(249,48),(244,51),(217,52),(184,68),(179,66),
                   (194,52),(154,53),(143,54)),fill='#F3F8F8')
        d.polygon(((151,49),(139,33),(143,33),(167,49)),fill='#F3F8F8')
        put(d,12,25,116,'OSAKA BAY',17,WHITE,BOLD)
        put(d,13,50,115,'海の上の空港',15,'#BDE2EA',JA_BOOK)
    elif key=='route':
        for j in range(13):
            for i in range(6):
                x=130+12*j
                y=8+12*i
                d.ellipse((x-1,y-1,x+1,y+1),fill='#326373')
        for m,n,r,t in ((130,50,191,22),(152,65,192,49),(184,60,224,45),(212,31,259,14)):
            d.line((m,n,r,t),'#AFD2C7',width=2)
            for x,y in ((m,n),(r,t)):
                d.ellipse((x-4,y-4,x+4,y+4),fill='#F9DB8B')
        put(d,12,23,113,'空からつなぐ',16,WHITE,JA)
        put(d,12,50,109,'J A P A N',18,SAND,BOLD)
    else:
        d.ellipse((167,7,222,62),fill='#DE794D')
        for j,c in enumerate(('#C6A882','#AD8067','#436567')):
            h=j*11
            d.polygon(((103,79),(129,55+h),(161,27+h),(195,53+h),
                       (232,30+h),(269,56+h),(269,79)),fill=c)
        d.rectangle((0,70,269,79),fill='#2B484B')
        put(d,12,23,129,'関西の旅',20,'#40382E',JA)
        put(d,13,48,129,'K A N S A I',16,'#694132',BOLD)
    return im


def signs():
    data=_signage()
    for n in (24,25,26,27,38,39,40,41,211,212):
        data['dom_lit_num_'+str(n)]=_gate(n)
        if 38<=n<=41:
            data['dom_lit_col_'+str(n)]=_gate(n,True)
    data.update({'dom_lcd_idle':_lcd(True),'dom_lcd_domestic':_lcd(False),
                 'dom_print_groups':_group(),'dom_film_stop':_stop(),
                 'dom_lit_auto':_indicator(True),'dom_lit_stop':_indicator(False),
                 'dom_print_step':_warning(),'dom_panel_map':_directory()})
    data['dom_lit_financier']=_financier()
    data['dom_print_fire']=_fire()
    data['dom_print_locker']=_locker_notice()
    for k in ('access','ladies','mens','baby','wc'):
        data['dom_panel_'+k]=_people(k)
    for k in ('bake','sky','route','kansai'):
        data['dom_panel_'+k]=_panel(k)
    for part in (domestic_checkin_signs,domestic_claim_signs,domestic_retail_signs,domestic_assist_signs):
        bank=part.signs()
        if data.keys() & bank.keys():
            raise ValueError('Duplicate domestic sign '+str(data.keys() & bank.keys()))
        data.update(bank)
    return data
