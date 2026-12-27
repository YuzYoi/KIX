"""Applied graphics on the Kansai-airport Station – Aeroplaza – T2 bus walk.

The airport confirms the 1F transfer and the three carriers
https://www.kansai-airport.or.jp/access/t2
https://www.kansai-airport.or.jp/faq/10551
The first five approach photos on https://kaigai-note.com/kansai-airport-terminal2/
(2026/08) show three black fascia panels, a white arch, a dark slider header,
a separate canopy sign and a blue column with a free-standing rail board.
The arch now reads ↓1F, with no stairs tile. The 2024 view still has ↑1F
and stairs: https://scroll-map-japan.com/kix_terminal2_direction/
Door beads, revolving entry and coach flags:
https://gyoshonara.com/kix-t2/
Central gallery context in References/04_Station/Approach/03_nkh_9.jpg.

The lettering, icons, pennant meals and colours are redrawn locally at the
installed aspect ratios. Very small directory copy and the obscured entry
ends are inferred from operator listings. No photographs, prices or live
departures. Pale opal and black light boxes, matte panels, paper and adhesive
films use different finishes. None of these boards is a video screen.
"""
from functools import lru_cache
from math import cos, pi, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw, ImageFont

ROOT = Path('/System/Library/Fonts')
SUPP = ROOT/'Supplemental'
JP = next(ROOT.glob('*角* W6.ttc'))
BOOK = next(ROOT.glob('*角* W4.ttc'))
CN = ROOT/'Hiragino Sans GB.ttc'
KR = ROOT/'AppleSDGothicNeo.ttc'
BOLD = SUPP/'Arial Bold.ttf'
REG = SUPP/'Arial.ttf'
HEAVY = SUPP/'Arial Black.ttf'
ITAL = SUPP/'Arial Bold Italic.ttf'
SERIF = ROOT/'Palatino.ttc'
GILL = SUPP/'GillSans.ttc'
INK, OPAL, WHITE = '#11141B', '#E3F3FC', '#F9F8EF'
NAVY, BLUE = '#192552', '#142245'
JA_T2 = '第2ターミナル行き'
JA_FREE = '無料連絡バス'
ZH_T2 = '开往２号航站楼巴士'
KO_T2 = '제2터미널 행 버스'
AA = 3
RESAMPLE = Image.Resampling.LANCZOS


@lru_cache(maxsize=24)
def _face(path, index):
    return ImageFont.truetype(str(path), 112, index=index)


def _pts(points):
    return [(round(x*AA), round(y*AA)) for x, y in points]


class _Panel:
    """Dimensioned masks for the variable widths of this particular sign family."""
    def __init__(self, width, height, background, output=None):
        self.size = output or (width,height)
        self.im = Image.new('RGB', (width*AA, height*AA), background)
        self.d = ImageDraw.Draw(self.im)

    def text(self, x, y, w, h, s, ink=INK, face=BOLD, index=0):
        font = _face(face, index)
        a, b, c, d = font.getbbox(s)
        glyphs = Image.new('L', (c-a, d-b))
        ImageDraw.Draw(glyphs).text((-a, -b), s, fill=255, font=font)
        mask = glyphs.crop(glyphs.getbbox()).resize((round(w*AA), round(h*AA)), RESAMPLE)
        a, b = round(x*AA), round(y*AA)
        self.im.paste(ink, (a, b, a+mask.width, b+mask.height), mask)

    def rect(self, x, y, w, h, ink, radius=0):
        self.d.rounded_rectangle(_pts(((x, y), (x+w, y+h))), round(radius*AA), ink)

    def poly(self, pts, ink):
        self.d.polygon(_pts(pts), ink)

    def line(self, pts, ink, width):
        self.d.line(_pts(pts), ink, max(1, round(width*AA)), joint='curve')

    def oval(self, x, y, rx, ry, ink):
        self.d.ellipse(_pts(((x-rx, y-ry), (x+rx, y+ry))), ink)

    def put(self, icon, x, y, w, h=None):
        size = round(w*AA), round((h or w)*AA)
        self.im.paste(icon.im.resize(size, RESAMPLE), (round(x*AA), round(y*AA)))

    def finish(self):
        return self.im.resize(self.size, RESAMPLE)


def _arrow(p, x, y, h, angle, col):
    # Angle from the upright arrow, positive clockwise in image coordinates.
    pts = [(0,-.5),(.425,-.075),(.425,.16),(.084,-.18),(.084,.5),
           (-.084,.5),(-.084,-.18),(-.425,.16),(-.425,-.075)]
    p.poly([(x+h*(a*cos(angle)-b*sin(angle)), y+h*(b*cos(angle)+a*sin(angle)))
            for a, b in pts], col)


def _bus(p, y, fill, glass):
    p.poly([(7,y+20),(13,y),(86,y),(92,y+4),(93,y+9),(93,y+33),(7,y+33)], fill)
    p.poly([(11,y+20),(16,y+4),(19,y+4),(19,y+28),(11,y+28)], glass)
    for i in range(4):
        p.rect(23+i*17, y+4, 13.4, 12.5, glass, 2 if i==3 else .45)
    for u in (25,70):
        p.oval(u, y+34, 6.8, 6.8, fill)


def _tile(key, bg=INK, fg=WHITE):
    t = _Panel(100, 100, bg)
    if key == 'bus':
        t.text(11, 25, 21, 17, 'to', fg, GILL, 4)
        t.text(38, 10, 52, 31, 'T2', fg, GILL, 4)
        _bus(t, 51, fg, bg)
    elif key == 'car':
        t.rect(11, 9, 4, 67, fg)
        t.rect(17, 10, 27, 24, fg, 3)
        t.text(23, 13, 15, 18, 'R', bg)
        t.poly([(26,62),(35,43),(73,43),(84,62),(84,82),(26,82)], fg)
        t.poly([(32,58),(38,47),(70,47),(77,58)], bg)
        for u in (34,76):
            t.oval(u,69,4.5,4.5,bg)
            t.rect(u-4,79,8,10,fg,1)
    elif key == 'hotel':
        t.rect(13,35,4,48,fg)
        t.rect(15,66,72,7,fg)
        t.rect(83,59,5,24,fg)
        t.oval(26,48,6,6,fg)
        t.rect(34,50,51,11,fg,4)
        t.line([(19,55),(34,61)],fg,3)
        t.poly([(64,16),(76,16),(83,29),(57,29)],fg)
        t.rect(69,28,2.3,17,fg)
    elif key == 'lift':
        _arrow(t,37,16,27,pi,fg)
        _arrow(t,65,16,27,0,fg)
        t.rect(22,35,57,56,fg)
        t.rect(27,40,47,46,bg)
        for x in (36,50,64):
            t.oval(x,49,3.5,3.5,fg)
            t.rect(x-5.5,54,11,16,fg,2)
            t.rect(x-4,67,8,16,fg)
            t.rect(x-.6,72,1.2,11,bg)
    elif key == 'escalator':
        for x,y in ((19,74),(81,32)):
            t.oval(x,y,11,11,fg)
        t.oval(45,24,4.5,4.5,fg)
        t.rect(40,31,10,25,fg,3)
        points = [(19,74),(32,74),(72,32),(81,32)]
        t.line(points,fg,22)
        t.line(points,bg,11)
        for x,y in ((19,74),(81,32)):
            t.oval(x,y,5.5,5.5,bg)
        _arrow(t,73,71,33,-3*pi/4,fg)
    elif key == 'stairs':
        for j in range(5):
            t.rect(7+17*j,81-8*j,17.4,10,fg)
        for x,y in ((27,23),(63,9)):
            t.oval(x,y,4.6,4.6,fg)
            t.line([(x-1,y+8),(x+2,y+22)],fg,6)
            t.line([(x+2,y+20),(x-6,y+30),(x-6,y+43)],fg,4)
            t.line([(x+2,y+20),(x+10,y+26),(x+12,y+36)],fg,4)
            t.line([(x-12,y+21),(x-1,y+8),(x+12,y+15)],fg,4)
    elif key == 'shops':
        t.rect(5,49,40,39,fg)
        t.line([(11,88),(34,48)],bg,4)
        for j in range(-2,3):
            t.line([(25,46),(25+j*8,28+j*j*3)],fg,6)
        t.rect(60,28,4.4,54,fg)
        for x in (55,60,65,70):
            t.rect(x,12,2.5,20,fg)
        t.rect(55,30,17,9,fg,4)
        t.poly([(88,12),(90,12),(90,82),(85,82),(85,49),(81,43),(82,20)],fg)
    elif key == 'T1':
        t.text(12,26,75,49,'T1',fg,GILL,4)
    elif key == 'rail':
        t.rect(25,11,50,60,fg,8)
        t.rect(30,24,40,23,bg,3)
        t.rect(41,16,18,3,bg,1)
        for sign in (-1,1):
            t.oval(50+sign*15,58,3.5,3.5,bg)
            t.line([(50+sign*13,70),(50+sign*24,88)],fg,4)
        t.rect(31,80,38,3,fg)
    elif key == 'ferry':
        t.poly([(9,52),(87,52),(96,62),(23,70)],fg)
        t.poly([(31,48),(31,38),(56,38),(68,48)],fg)
        t.line([(41,37),(41,25),(54,25)],fg,4)
        for j in (0,1):
            t.line([(12+4*k,75+j*6+1.5*sin(k*pi/2)) for k in range(20)],fg,2)
    elif key == 'lounge':
        t.oval(25,24,12,12,fg)
        t.oval(25,24,10,10,bg)
        t.line([(24,14),(24,25),(32,20)],fg,1.8)
        t.oval(65,23,6,6,fg)
        t.poly([(56,34),(71,32),(64,55),(45,55),(28,83),
                (23,83),(35,51),(54,46)],fg)
        t.line([(62,36),(47,43),(32,45)],fg,5)
        t.poly([(44,59),(67,59),(77,36),(85,36),
                (76,82),(40,82),(39,72)],fg)
    elif key == 'shower':
        t.line([(47,18),(57,15),(70,23),(76,38),(76,54)],fg,9)
        t.line([(76,58),(76,80)],fg,7)
        for j in range(4):
            for k in range(9):
                t.oval(44+3*j-k*(4.3-.5*j),25+3*j+k*(2.7+.8*j),.83,.83,fg)
    elif key == 'toilet':
        t.rect(49,16,2.5,68,fg)
        for x,col in ((25,'#B93348'),(74,'#144D8F')):
            t.oval(x,19,6,6,col)
            t.rect(x-8,28,16,26,col,3)
            if x==25:
                t.poly([(x-6,31),(x+6,31),(x+14,59),(x-14,59)],col)
            for s in (-1,1):
                t.rect(x+s*4-3,52,6,31,col,1)
                t.line([(x+s*5,30),(x+s*12,33),(x+s*15,52)],col,4)
    elif key == 'access':
        t.oval(36,62,24,24,fg)
        t.oval(36,62,19,19,bg)
        t.rect(39,35,23,24,bg)
        t.oval(31,16,7,7,fg)
        t.line([(32,24),(36,54),(64,54),(77,77),(89,73)],fg,5)
        t.line([(35,36),(56,36)],fg,5)
    elif key == 'meeting':
        t.poly([(35,56),(65,56),(82,84),(18,84)],fg)
        for x,y in ((15,50),(26,32),(50,23),(74,32),(85,50)):
            t.oval(x,y,5,5,fg)
            t.rect(x-5,y+9,10,15 if x==50 else 17,fg,3)
        t.poly([(41,37),(59,37),(64,52),(36,52)],fg)
    else:
        raise ValueError(key)
    return t


def _parking(p, x, y, s, fg, bg, caption=True):
    p.oval(x+s*.5, y+s*.5, s*.5, s*.5, fg)
    p.text(x+.255*s,y+.166*s,.53*s,.67*s,'P',bg,HEAVY)
    p.text(x+1.04*s,y+.61*s,.279*s,.405*s,'3',fg,GILL,4)
    if caption:
        p.text(x+.19*s,y+1.04*s,.62*s,.15*s,'駐車場',fg,BOOK)
        p.text(x+.19*s,y+1.23*s,.62*s,.152*s,'Parking',fg,GILL)


def _dest(p, x, y, w, h, col, *, right=False, plural=True, regular=False):
    def row(offset, portion, ext, text, face, index=0):
        p.text(x+(1-ext)*w*right, y+h*offset, w*ext, h*portion, text, col, face, index)
    row(.01,.37,1, JA_T2+' '+JA_FREE, JP)
    row(.49,.245,.82 if plural else .78, 'Free Shuttle Bus'+('es' if plural else '')+
        ' for Terminal 2', GILL, 0 if regular else 4)
    start = x+(.38*w if right else 0)
    p.text(start,y+.80*h,.33*w,.193*h,ZH_T2,col,CN,0 if regular else 2)
    p.text(start+.351*w,y+.80*h,.27*w,.193*h,KO_T2,col,KR,2 if regular else 6)


def _stack(p, x, y, w, h, ink):
    for t,f,a,b,u,i in ((JA_T2,JP,0,.177,1,0),(JA_FREE,JP,.212,.192,.95,0),
                        ('Free Shuttle Bus for',GILL,.459,.124,.967,4),
                        ('Terminal 2',GILL,.614,.116,.514,4)):
        p.text(x,y+a*h,u*w,b*h,t,ink,f,i)


def _arch(put):
    p = put('lit_portal',1280,180,OPAL)
    _arrow(p,68,69,78,pi,INK)
    p.text(44,119,48,37,'1F',INK,GILL,4)
    p.put(_tile('bus',INK,OPAL),273,30,120)
    _dest(p,425,32,636,116,INK,regular=True)
    _parking(p,1092,32,119,INK,OPAL,False)
    p = put('lit_rent',126,630,OPAL)
    p.put(_tile('car',INK,OPAL),23,116,80)
    p.text(17,210,76,23,'Rent',INK,GILL)
    p.text(33,243,82,23,'a Car',INK,GILL)
    p.rect(8,301,110,2,INK)
    p.line([(92,405),(92,366),(90,360),(84,356),(32,356)],INK,11)
    p.poly([(22,356),(48,331),(65,331),(40,356),(65,381),(48,381)],INK)
    p.put(_tile('lift',INK,OPAL),23,424,80)
    p.put(_tile('escalator',INK,OPAL),23,522,80)
    p = put('lit_shops',126,630,OPAL,(96,480))
    p.put(_tile('shops',INK,OPAL),23,116,80)
    for label,y,width in (('Shops',211,99),('&',249,23),('Café',286,72)):
        p.text((126-width)/2,y,width,26,label,INK,GILL)

    p = put('way_exit',1320,120,INK)
    _arrow(p,132,39,67,-pi/4,OPAL)
    p.text(108,78,48,34,'1F',OPAL,GILL,4)
    p.put(_tile('stairs',OPAL,INK),194,10,100)
    p.put(_tile('bus',OPAL,INK),319,10,100)
    _dest(p,442,9,628,102,OPAL)
    _parking(p,1113,4,81,OPAL,INK)

    p = put('way_down',850,144,INK)
    _arrow(p,119,70,112,pi,WHITE)
    p.text(180,91,49,33,'1F',WHITE,GILL,4)
    p.put(_tile('bus',WHITE,INK),265,14,116)
    _stack(p,421,14,232,132,WHITE)
    p.text(421,116,116,11,ZH_T2,WHITE,CN)
    p.text(550,116,103,11,KO_T2,WHITE,KR,2)
    _parking(p,697,12,85,WHITE,INK)


def _wing(p,x,y,w,col):
    """Three strokes varying in length, as on the bridge parapet and doors."""
    def curve(nodes):
        pts = []
        for j in range(0,len(nodes)-1,3):
            for i in range(37):
                t = i/36
                m = (1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3
                a,b = (sum(nodes[j+k][n]*m[k] for k in range(4)) for n in (0,1))
                pts.append((x+w*a/100,y+w*b/100))
        p.line(pts,col,w*.043)
        for a,b in (pts[0],pts[-1]):
            p.oval(a,b,w*.0215,w*.0215,col)
    curve([(1,65),(1,39),(20,26),(45,27),(68,28),(83,22),(98,4)])
    curve([(23,51),(42,39),(64,55),(88,33)])
    curve([(15,67),(33,77),(38,61),(53,63),(65,64),(70,68),(77,58)])


def _nikko(p,x,y,s,col):
    for j in range(-2,3):
        a = j*pi*.32
        pts = []
        for k in range(-11,12):
            t = pi*k/16
            r = s*(.316+.142*cos(t))
            b = s*.131*sin(t)
            pts.append((x+r*sin(a)+b*cos(a),y-r*cos(a)+b*sin(a)))
        pts.append((x+s*.043*sin(a),y-s*.043*cos(a)))
        p.poly(pts,col)
    p.poly([(x-s*.16,y+s*.295),(x,y+s*.035),(x+s*.16,y+s*.295)],col)
    p.rect(x-s*.04,y+s*.218,s*.08,s*.184,col)


def _cabin(p,x,y,s,ink,bg):
    p.rect(x,y,s,s,ink,.144*s)
    p.rect(x+.065*s,y+.065*s,.87*s,.87*s,bg,.12*s)
    for a,b in ((.19,.20),(.81,.20)):
        p.oval(x+s*a,y+s*b,s*.058,s*.058,ink)
    points = [(.5,.05),(.574,.18),(.574,.45),(.93,.66),
              (.93,.755),(.58,.65),(.56,.80),(.73,.938),(.27,.938),
              (.44,.80),(.42,.65),(.07,.755),(.07,.66),(.426,.45),(.426,.18)]
    p.poly([(x+s*a,y+s*b) for a,b in points],ink)


def _bridge(put):
    # Leave the outer 3% unprinted for the shallow curved aluminium valances.
    p = put('way_deck',684,128,INK)
    _dest(p,56,18,486,89,WHITE,right=True,plural=False)
    p.put(_tile('bus',WHITE,INK),564,17,94)
    p = put('way_crown',834,136,INK)
    _wing(p,33,7,150,WHITE)
    p.text(180,37,622,77,'AEROPLAZA',WHITE,SERIF)
    p = put('way_hotel',608,114,INK)
    p.put(_tile('hotel',WHITE,INK),24,14,86)
    _nikko(p,154,36,38,WHITE)
    p.text(178,20,390,31,'hotel nikko kansai airport',WHITE,REG)
    _cabin(p,138,62,30,WHITE,INK)
    p.text(186,64,201,24,'F I R S T   C A B I N',WHITE,GILL,4)
    # Both fixed door headers identify the public link. The grey one is
    # on the central entrance. The dark one follows the south revolving door.
    p = put('panel_entry',1092,78,'#757B7D')
    _cabin(p,62,21,35,WHITE,'#757B7D')
    p.text(107,24,189,29,'F I R S T   C A B I N',WHITE,GILL,4)
    _wing(p,366,9,74,WHITE)
    p.text(443,20,274,38,'AEROPLAZA',WHITE,SERIF)
    _nikko(p,799,39,40,WHITE)
    p.text(825,27,230,24,'hotel nikko kansai airport',WHITE,REG)
    p = put('way_return',820,82,'#4B4849')
    _wing(p,40,15,65,WHITE)
    p.text(119,13,165,25,'エアロプラザ',WHITE,BOOK)
    p.text(119,48,139,15,'AEROPLAZA',WHITE,REG)
    p.text(273,48,118,15,'에어로플라자',WHITE,KR,4)
    _nikko(p,443,43,49,WHITE)
    p.text(478,13,248,26,'ホテル日航関西空港',WHITE,BOOK)
    p.text(478,47,244,20,'hotel nikko kansai airport',WHITE,REG)


def _directories(put):
    # https://www.nikkokix.com/facility/index.html
    # https://www.kansai-airport.or.jp/spot/13281
    # https://www.kansai-airport.or.jp/access/from-airport/rental-car
    # https://www.kansai-airport.or.jp/service/safe/dental-clinic
    # The photographed old panel mentions a 1F convenience store. The 2026
    # directory (https://www.kansai-airport.or.jp/shop/s091) places it
    # upstairs. Use the confirmed 1F transfer here.
    # The bronze extrusions and the unprinted lower third belong to the mesh.
    ink, stock = '#343639','#CECDC6'
    p = put('panel_directory',282,448,stock)
    _wing(p,78,3,31,ink)
    p.text(110,7,95,14,'AEROPLAZA',ink,SERIF)
    p.rect(9,30,264,1.6,ink)
    logo = _Panel(100,100,stock)
    _bus(logo,4,ink,stock)
    logo.text(24,57,52,35,'T2',ink,GILL,4)
    p.put(logo,106,49,70)
    p.text(21,135,128,22,'第2ターミナル',ink,JP)
    p.text(155,141,103,16,'行きバスのりば',ink,BOOK)
    p.text(36,172,210,15,'Bus Stop for Terminal 2',ink,REG)
    p.text(27,197,106,11,ZH_T2,ink,CN)
    p.text(143,197,96,11,KO_T2,ink,KR,2)
    for i,(fl,jp,en,key) in enumerate((
            ('3F','ファーストキャビン','FIRST CABIN','hotel'),
            ('','レストラン・歯科','Restaurants  /  Dentist','shops'),
            ('2F','カフェラウンジ','Café Lounge NODOKA','shops'),
            ('','レンタカー','Rent a Car','car'),
            ('1F','レンタカー','Rent a Car','car'),
            ('',JA_FREE,'Free Shuttle Bus','bus'))):
        y = 236+33*i
        p.rect(23,y-5,236,1 if fl else .4,ink if fl else '#888881')
        if fl:
            p.text(38,y,24,16,fl,ink,REG)
        p.put(_tile(key,ink,stock),76,y,25)
        p.text(109,y,min(144,len(jp)*14),12,jp,ink,BOOK)
        p.text(110,y+16,min(138,len(en)*5),7,en,ink,REG)
    p = put('panel_nikko',188,300,stock,(150,240))
    _wing(p,45,5,25,ink)
    p.text(71,9,74,11,'AEROPLAZA',ink,SERIF)
    p.rect(7,25,174,1.4,ink)
    _nikko(p,94,69,50,ink)
    p.text(39,101,110,16,'ホテル日航',ink,BOOK)
    p.text(48,124,92,16,'関西空港',ink,BOOK)
    p.text(19,148,150,12,'hotel nikko kansai airport',ink,REG)
    for i,(fl,name) in enumerate((('11F','銀杏'),('2F','ザ・ブラッスリー'),
                                  ('','桃李・花ざと'),('1F','フロント'))):
        y = 185+26*i
        if fl:
            p.rect(19,y-6,150,1,'#827F78')
            p.text(23,y,23,12,fl,ink,REG)
        p.text(60,y,len(name)*13,12,name,ink,BOOK)

    # The blue lift reveal next to the indoor descent is visible here:
    # https://scroll-map-japan.com/kix_terminal2_direction/ . The order
    # and ochre 2F label are legible. Abbreviate the fine print using the
    # same operator directory as the freestanding sign at the bridge.
    p = put('film_floors',120,228,NAVY)
    p.put(_tile('lift',WHITE,NAVY),44,3,32)
    for i,(fl,top,bottom) in enumerate((
            ('3F',('hotel','ファーストキャビン','First Cabin'),
                  ('shops','レストラン','Restaurants')),
            ('2F',('rail','鉄道・第1ターミナル','Railways / Terminal 1'),
                  ('car','レンタカー','Rent a Car')),
            ('1F',('bus',JA_FREE,'Free Shuttle Bus'),
                  ('car','レンタカー','Rent a Car')))):
        y=39+i*63
        p.rect(4,y,112,1,WHITE)
        p.text(4,y+8,20,15,fl,'#F7C568' if fl=='2F' else WHITE,REG)
        for j,(icon,jp,en) in enumerate((top,bottom)):
            v=y+7+j*27
            p.put(_tile(icon,WHITE,NAVY),29,v,21)
            p.text(54,v+1,min(63,len(jp)*9),9,jp,WHITE,JP)
            p.text(54,v+14,min(63,len(en)*4),6,en,WHITE,REG)


def _boarding(put):
    # The first three carrier cards are visible on the same wrapped column.
    # Reuse the T2 counter lettering so the two ends have one Peach identity.
    from t2_domestic_signs import _peach
    p = put('panel_stop',241,1024,NAVY,(211,898))
    p.put(_tile('bus',WHITE,INK),45,48,151)
    _stack(p,23,216,193,139,WHITE)
    p.text(24,329,126,13,ZH_T2,WHITE,CN,2)
    p.text(24,347,113,13,KO_T2,WHITE,KR,6)
    for y in (392,476,560):
        p.rect(45,y,151,72,WHITE)
    _peach(p,120,428,122)
    green = '#087856'
    p.line([(62,518),(62,522),(65,525),(69,525),(72,522),(72,518),
            (67,509),(67,505),(70,501),(75,501),(78,505),(78,509)],green,4.4)
    p.line([(70,525),(80,515),(85,515),(88,518),(88,522),(85,525),(81,525)],green,4.4)
    p.text(95,499,82,16,'春秋航空',INK,SUPP/'Songti.ttc',1)
    p.text(95,520,82,7,'SPRING  AIRLINES',INK,SERIF)
    p.text(67,586,110,21,'JEJUair','#BD4826',ITAL)
    p.poly([(158,585),(164,580),(160,586)],'#576991')

    p = put('panel_post',76,554,'#EBE9DC')
    p.rect(0,0,76,92,'#242424')
    logo = _Panel(100,100,'#242424')
    _bus(logo,4,WHITE,'#242424')
    logo.text(24,57,52,35,'T2',WHITE,GILL,4)
    p.put(logo,6,13,64)
    for i,letter in enumerate('第２ターミナル行き'):
        y = 113+i*46
        if letter == 'ー':
            p.rect(36,y,4,34,INK,2)
        elif letter == '２':
            p.text(24,y,27,33,'2',INK,GILL,4)
        else:
            p.text(20,y,36,36,letter,INK,JP)

    # Unlike the three-line heading on the entrance this low barrier uses
    # four separate lines and a solid left arrow underneath the bus tile.
    p = put('panel_queue',646,270,BLUE,(612,256))
    p.put(_tile('bus',WHITE,INK),28,28,107)
    _arrow(p,81,190,89,-pi/2,WHITE)
    p.text(163,40,393,25,'第2ターミナル行  '+JA_FREE,WHITE,JP)
    p.text(163,89,458,26,'Free Shuttle Bus to Terminal 2',WHITE)
    p.text(163,139,381,25,'免费接驳巴士  前往第２航站楼',WHITE,CN,2)
    p.text(163,192,460,26,'무료 셔틀버스  제2터미널 빌딩 방면',WHITE,KR,6)


def _rental(put):
    # The wayfinding film on the doors directs three desks to 1F, two to
    # 2F. The wall display beyond is deliberately limited to the legible
    # tax-free placard. https://www.kansai-airport.or.jp/shop/s175
    yellow, red = '#F2B918','#C32621'
    p = put('panel_cars',156,390,'#EBECE8',(124,310))
    p.put(_tile('car'),16,14,57)
    p.rect(19,88,118,118,yellow,6)
    p.text(35,125,86,26,'Times',INK,ITAL)
    p.text(59,159,37,12,'CAR',INK)
    p.rect(19,225,118,146,red)
    p.poly([(31,309),(68,247),(117,247),(81,309)],WHITE)
    p.line([(104,245),(68,312)],red,3)
    p.text(28,321,97,15,'NIPPON',WHITE,ITAL)
    p.text(33,341,86,12,'Rent-A-Car',WHITE,ITAL)
    for left in (True,False):
        p = put('film_carleft' if left else 'film_carup',340,130,BLUE,(314,120))
        x = 135 if left else 180
        p.put(_tile('car',WHITE,INK),x,13,62)
        u = 209 if left else 31
        p.text(u,14,110,16,'レンタカー',WHITE,JP)
        p.text(u,38,103,13,'Rent a Car',WHITE,GILL,4)
        p.text(u,59,31,9,'租车',WHITE,CN)
        p.text(u+41,59,47,9,'렌터카',WHITE,KR,4)
        if left:
            _arrow(p,43,41,53,-pi/4,WHITE)
            p.text(78,45,32,23,'1F',WHITE)
            for x,fg,bg,label in ((7,INK,WHITE,'TOYOTA'),(118,WHITE,red,'NISSAN'),
                                  (229,INK,WHITE,'ORIX')):
                p.rect(x,88,104,35,bg)
                p.text(x+10,98,84,14,label,fg)
        else:
            _arrow(p,290,44,64,0,WHITE)
            p.text(57,98,33,15,'2F',WHITE)
            p.rect(117,88,102,35,red)
            p.text(126,98,84,13,'NIPPON',WHITE,ITAL)
            p.rect(228,88,103,35,yellow)
            p.text(254,98,51,13,'Times',INK,ITAL)
    # Entry shop light box. The tax-free blossom is simplified at this scale.
    # https://www.mlit.go.jp/kankocho/tax-free/symbolmark.html
    p = put('lit_edion',123,234,'#FDF8E1')
    p.rect(0,0,123,35,'#173C91')
    p.text(8,8,44,19,'ED',WHITE,HEAVY)
    p.rect(55,9,6,18,'#ED6629')
    p.text(64,8,51,19,'ON',WHITE,HEAVY)
    p.rect(6,40,111,128,'#ECA456',3)
    p.oval(61,103,52,61,WHITE)
    p.oval(61,79,27,27,'#C8332E')
    for j in range(5):
        a = 2*pi*j/5
        p.poly([(54+u*cos(a)-v*sin(a),82+u*sin(a)+v*cos(a)) for u,v in
                ((0,-1),(-4,-6),(-4,-13),(-1,-14),(0,-11),(2,-14),(5,-12),(5,-6))],WHITE)
    p.oval(73,70,3,2,WHITE)
    p.oval(76,80,2,2,WHITE)
    p.text(29,111,64,17,'Japan.',INK,SERIF,2)
    p.text(28,132,66,11,'Tax-free',INK,SERIF)
    p.text(40,146,42,12,'Shop',INK,SERIF)
    p.rect(0,174,123,60,'#BB2928')
    p.text(12,181,98,19,'Tax Free',WHITE)
    p.text(15,208,40,15,'免税',WHITE,JP)
    p.text(68,208,38,15,'면세',WHITE,KR,6)

    # The short indoor route comes down earlier than the south stair.
    # 2024 photo sequence IMG 226 / 228: right-hand descending escalator
    # beside the lift, then left at the circular vestibule on the 1F.
    p = put('film_descent',128,427,BLUE)
    _arrow(p,35,41,49,3*pi/4,WHITE)
    p.text(69,24,45,36,'1F',WHITE)
    p.rect(9,76,110,1.4,WHITE)
    p.put(_tile('bus',WHITE,INK),12,87,45)
    p.text(10,137,49,9,JA_FREE,WHITE,JP)
    p.text(10,149,49,7,'Free Shuttle Bus',WHITE,GILL)
    _parking(p,67,87,38,WHITE,BLUE)
    p.rect(9,166,110,1.4,WHITE)
    p.put(_tile('car',WHITE,INK),69,183,44)
    for i,(fg,bg,label) in enumerate(((INK,WHITE,'TOYOTA'),(WHITE,red,'NISSAN'),
                                        (INK,WHITE,'ORIX'))):
        p.rect(13,179+20*i,44,17,bg)
        p.text(16,184+20*i,38,7,label,fg)
    p.text(67,235,48,9,'レンタカー',WHITE,BOOK)
    p.text(67,248,48,7,'Rent a Car',WHITE,GILL)
    p.rect(9,270,110,1.4,WHITE)
    p = put('film_lower',70,500,BLUE)
    _arrow(p,35,45,53,-pi/2,WHITE)
    p.put(_tile('bus',WHITE,INK),8,84,54)
    p.text(7,146,56,10,JA_FREE,WHITE,JP)
    p.text(8,162,54,8,'Free Shuttle Bus',WHITE,GILL)
    _parking(p,9,185,42,WHITE,BLUE)


def _upstairs(put):
    # The 1F return photographs resolve the five pictograms and lower 2F
    # car rental branch. The curved door bead is on the upper landing.
    # https://www.timescar-rental.com/en/osaka/shop/2760/route03.html
    # https://scroll-map-japan.com/kix_terminal2-to-1_jp/
    entries = (('T1','第1ターミナル','Terminal 1','1号航站楼','제1터미널'),
               ('rail','鉄道','Railways','铁路','철도'),
               ('ferry','高速船','Ferry','高速船','고속선'),
               ('hotel','ホテル','Hotel','酒店','호텔'),
               ('shops','ショップ・レストラン','Shops, Restaurants','商店・餐厅','숍・레스토랑'))
    p = put('way_up',620,108,NAVY)
    _arrow(p,66,40,62,0,WHITE)
    p.text(46,78,39,23,'2F',WHITE)
    side = put('film_up',117,478,NAVY)
    _arrow(side,92,20,28,0,WHITE)
    side.text(81,38,22,11,'2F',WHITE)
    for i,(key,jp,en,zh,ko) in enumerate(entries):
        tile = _tile(key,WHITE,INK)
        x,y = 125+99*i,58+46*i
        p.put(tile,x,9,61)
        w = min(len(jp)*13,87)
        p.text(x+30-w*.5,74,w,11,jp,WHITE,JP)
        w = min(len(en)*6,84)
        p.text(x+30-w*.5,89,w,10,en,WHITE,GILL,4)
        side.put(tile,76,y,34)
        for j,(text,face,n,ht,gain) in enumerate(((jp,JP,0,9,8),(en,GILL,4,7,4.6),
                                                 (zh,CN,0,6,6),(ko,KR,2,6,6))):
            w = min(66,len(text)*gain)
            side.text(70-w,y+(0,11,21,30)[j],w,ht,text,WHITE,face,n)
    side.rect(6,287,105,1.5,WHITE)
    side.put(_tile('lift',WHITE,INK),34,298,34)
    side.line([(78,326),(92,326),(95,323),(95,307)],WHITE,5)
    side.poly([(82,315),(95,298),(108,315),(101,315),(95,308),(89,315)],WHITE)
    side.rect(6,346,105,1.5,WHITE)
    side.put(_tile('car',WHITE,INK),76,358,34)
    side.text(17,362,51,10,'レンタカー',WHITE,JP)
    side.text(21,378,47,8,'Rent a Car',WHITE,GILL,4)
    for i,(label,fg,bg) in enumerate((('NIPPON',WHITE,'#B82329'),('Times',INK,'#F2BA20'))):
        side.rect(10,409+14*i,41,12,bg)
        side.text(14,412+14*i,33,6,label,fg,ITAL)
    _arrow(side,72,419,22,0,WHITE)
    side.text(62,436,20,11,'2F',WHITE)


def _crossing(put):
    # Atrium photo looking inland: https://torihikolife.com/kix-lounge-nodoka
    # Return to the same retail corridor after the uphill escalator:
    # https://scroll-map-japan.com/kix_terminal2-to-1_jp/
    labels = {'bus':(JA_FREE,'Free Shuttle Buses'), 'car':('レンタカー','Rent a Car'),
              'hotel':('ホテル','Hotel'), 'ferry':('高速船','Ferry'),
              'rail':('鉄道','Railways'), 'T1':('第1ターミナル','Terminal 1'),
              'lounge':('ラウンジ','Lounge'), 'shower':('シャワー','Shower'),
              'toilet':('お手洗','Toilets'), 'meeting':('関西空港会議場','Conference Halls')}

    def plaque(panel, x, key, jp=None, en=None):
        panel.put(_tile(key,OPAL,INK),x-28,5,56)
        if not jp:
            jp,en = labels[key]
        a,b = min(88,11*len(jp)),min(88,6*len(en))
        panel.text(x-a/2,64,a,9,jp,OPAL,JP)
        panel.text(x-b/2,76,b,8,en,OPAL,GILL,4)

    p = put('way_atrium',1188,88,BLUE)
    for x in (342,532,879):
        p.rect(x,4,1.2,80,OPAL)
    _arrow(p,37,34,53,-pi/2,OPAL)
    p.text(22,66,30,17,'1F',OPAL,GILL,4)
    plaque(p,117,'bus')
    plaque(p,204,'car')
    _parking(p,252,6,55,OPAL,BLUE)
    _arrow(p,390,34,51,-pi/4,OPAL)
    p.text(374,66,32,17,'3F',OPAL,GILL,4)
    plaque(p,474,'hotel','ファーストキャビン','FIRST CABIN')
    _arrow(p,576,34,55,0,OPAL)
    for i,key in enumerate(('lounge','shower','toilet')):
        plaque(p,651+75*i,key)
    p.put(_tile('access',OPAL,INK),836,6,26)
    plaque(p,950,'meeting')
    plaque(p,1055,'hotel','ホテル日航関西空港','Hotel Nikko Kansai Airport')
    _arrow(p,1148,34,53,pi/2,OPAL)

    p = put('way_straight',924,88,INK,(756,72))
    _arrow(p,80,44,70,0,OPAL)
    for i,key in enumerate(('T1','rail','ferry','hotel','lounge','shower')):
        plaque(p,193+100*i,key)
    p.rect(746,6,1.3,76,OPAL)
    _arrow(p,823,21,30,0,OPAL)
    p.put(_tile('lift',OPAL,INK),802,41,42)

    # 2F only. The atrium view above shows a blue gradient on the right
    # and the suspended lounge name on the left. These small distant
    # faces flatten the raised lettering against its immediate backdrop.
    # https://www.kansai-airport.or.jp/shop/s091
    # https://www.kansai-airport.or.jp/spot/13281
    # https://torihikolife.com/wp-content/uploads/2023/04/B3125CEC-FC78-4FCC-B142-EA8EAEAFAFC4.jpeg
    # https://torihikolife.com/wp-content/uploads/2023/04/E9B6A0FB-2348-4301-B67B-893AFF5AD259.jpeg
    p = put('panel_nodoka',100,40,'#193729')
    p.text(5,6,14,19,'N',WHITE,HEAVY)
    p.text(20,11,59,14,'ODOK',WHITE,HEAVY)
    p.text(80,6,16,19,'A',WHITE,HEAVY)
    p.oval(49.6,5.4,2.9,3.1,WHITE)
    p.poly([(44,4),(48,2),(51,4),(57,9),(47,6)],WHITE)
    p.line([(39,10),(48,8),(62,9)],WHITE,.8)
    p.rect(5,26.5,91,.6,WHITE)
    p.text(26,29,48,8,'Café Lounge',WHITE,GILL,4)
    p = put('lit_lawson',108,16,'#164BA9')
    for y in range(16):
        c = tuple(round(a+(b-a)*y/15) for a,b in zip((20,72,168),(162,214,238)))
        p.rect(0,y,108,1,c)
    p.text(23,3,62,10,'LAWSON','#104699',SERIF,2)
    p.text(22,2,62,10,'LAWSON',WHITE,SERIF,2)


def _pennants(put):
    """Restaurant flags, station end first. Food drawings follow the colour
    masses in the August bridge photo. Fine promotional copy is omitted.
    https://www.kansai-airport.or.jp/dine/d106
    https://www.kansai-airport.or.jp/dine/d105
    https://www.kansai-airport.or.jp/dine/d070
    """
    rng = Random(20260813)

    def dish(p,x,y,w,h,colours,items):
        p.oval(x+2,y+3,w,h,'#733819')
        p.oval(x,y,w,h,'#FFFAE8')
        p.oval(x,y,w*.92,h*.91,'#E8DDC1')
        p.oval(x,y,w*.79,h*.79,colours[0])
        for i in range(items):
            r = rng.random()**.5*.7
            t = rng.random()*2*pi
            a,b = x+w*r*cos(t),y+h*r*sin(t)
            c = rng.choice(colours)
            p.oval(a,b,3+rng.random()*4,1+rng.random()*3,c)
            p.line([(a-2,b-1),(a+1,b-1.5)],'#FBEA9C',.4)

    p = put('print_flag1',88,200,'#E68426',(78,178))
    p.oval(44,35,23,23,WHITE)
    p.poly([(23,24),(40,33),(58,30),(64,26),(60,33),(42,46),(29,47),
            (50,36),(35,36)],'#DB5726')
    p.text(12,63,64,11,'ZETTERIA','#8E231C',HEAVY)
    p.oval(43,152,42,11,'#A74414')
    for y,h,col in ((142,14,'#C95817'),(139,11,'#ED9F43'),(134,7,'#EBD9A4'),
                    (128,9,'#6D2F15'),(125,8,'#994419'),(118,6,'#DB8F2E'),
                    (113,8,'#7D3C19'),(107,7,'#F4CD45'),(104,5,'#7B8D36')):
        p.oval(44,y,41,h,col)
        for i in range(21):
            x = rng.uniform(7,81)
            p.oval(x,y+rng.uniform(-2,2),2,.8,'#F3D281' if i%3 else '#81411C')
    p.oval(44,98,40,18,'#B65B1A')
    p.oval(44,95,40,16,'#F3B252')
    p.oval(44,91,35,11,'#F5C076')
    for j in range(48):
        x,y = rng.uniform(-1,1),rng.uniform(-1,1)
        if x*x+y*y<1:
            p.oval(44+35*x,94+13*y,1.1,.5,WHITE)
    p.text(7,171,56,18,'24h OPEN',WHITE,GILL,4)
    _arrow(p,74,178,18,0,'#AE311A')

    p = put('print_flag2',88,200,'#F3EBD3',(78,178))
    p.rect(9,9,70,36,'#315626')
    p.text(16,15,49,7,'イタリア食堂',WHITE,BOOK)
    p.text(13,25,62,13,'オリーブの丘',WHITE,JP)
    dish(p,49,80,47,32,('#F8CC75','#DF8836','#963315','#C44D25','#587229'),138)
    dish(p,33,135,56,33,('#D39754','#E7BA72','#D07D32','#AE3513','#6C4319'),142)
    p.rect(0,168,88,32,'#315626')
    p.text(10,178,44,10,'エアロプラザ',WHITE,JP)
    p.text(61,175,20,15,'3F',WHITE)

    p = put('print_flag3',88,200,'#8D251A',(78,178))
    p.text(12,12,64,22,'なか卯',WHITE,JP)
    dish(p,51,74,45,32,('#EDAE37','#E8CD73','#F3DC99','#B7702C','#50742B'),123)
    dish(p,32,126,45,32,('#69341F','#C5864C','#EBC093','#784128','#619041'),125)
    p.text(12,164,64,9,'エアロプラザ 3F',WHITE,JP)
    p.text(15,180,58,10,'24h OPEN',WHITE)


def signs():
    art = {}

    def put(key,w,h,bg,output=None):
        panel = _Panel(w,h,bg,output)
        art['aero_'+key] = panel
        return panel

    _bridge(put)
    _directories(put)
    _arch(put)
    _rental(put)
    _boarding(put)
    _upstairs(put)
    _crossing(put)
    _pennants(put)
    return {key: face.finish() for key, face in art.items()}
