"""Domestic Lounge KANSAI artwork. No downloaded photographs in the atlas.

The blue hanging blade, door lettering, admissions display and side wall:
https://saitoshika-west.com/blog-entry-8334.html
https://airportdays.net/kix-lounge-kansai-domestic/ (late 2026 cross-check)
The operator's in-room LOUNGE FLOOR MAP is photographed at
https://torihikolife.com/kix-lounge-kansai . Labels and the miniature seating
plan are redrawn. The stone, green wall and product graphics are synthetic.
Carrier marks come from the project's local ANA and JAL vector masters.
"""
from PIL import Image, ImageDraw
import numpy as np
from canyon_signs import (FONT, JA, JA_BOOK, ZH, KO, ROOT, symbol, legend,
                          exit_panel)
from carrier_marks import mark

DARK, INK = '#17161B','#28262C'
WHITE, BLUE, CYAN = '#FBF9F4','#194583','#A2ECF6'
RED = '#A52D38'
REG = ROOT/'Supplemental/Arial.ttf'
BOLD = ROOT/'Supplemental/Arial Bold Italic.ttf'


def _canvas(w,h,c):
    im = Image.new('RGB',(w,h),c)
    return im,ImageDraw.Draw(im)


def _text(d,rect,t,size,col=WHITE,face=FONT):
    legend(d,rect,t,size,col,face,'center')


def _club(d,x,y,size,fg,bg):
    def pt(a,b):
        return x+a*size,y+b*size
    def dot(a,b,r,c):
        d.ellipse((*pt(a-r,b-r),*pt(a+r,b+r)),c)
    d.rectangle((*pt(0,0),*pt(1,1)),bg)
    dot(.315,.283,.071,fg)
    d.line([pt(.196,.301),pt(.386,.778),pt(.714,.778)],fill=fg,
           width=round(size*.085),joint='curve')
    d.polygon([pt(*p) for p in ((.276,.398),(.399,.357),(.526,.532),
               (.761,.507),(.72,.699),(.42,.692))],fg)
    d.line([pt(.684,.592),pt(.884,.839)],fill=fg,width=round(size*.047))
    dot(.738,.24,.147,fg)
    d.line([pt(.691,.153),pt(.74,.253),pt(.803,.212)],fill=bg,width=max(1,round(size*.018)))


def _mark(im,key,rect):
    x,y,w,h = rect
    src = mark(key,WHITE)
    s = min(w/src.width,h/src.height)
    tw,th = max(1,round(src.width*s)),max(1,round(src.height*s))
    im.paste(src.resize((tw,th),Image.Resampling.LANCZOS),(x+(w-tw)//2,y+(h-th)//2))


def _entry():
    im,d = _canvas(504,86,DARK)
    _text(d,(68,9,133,61),'3F',48,CYAN)
    _text(d,(135,8,252,35),'ラウンジ',23,CYAN,JA)
    _text(d,(137,36,247,54),'Lounge',18,CYAN)
    _text(d,(138,57,190,76),'休息室',14,CYAN,ZH)
    _text(d,(194,57,249,76),'라운지',14,CYAN,KO)
    for i,key in enumerate(('NH','JL-symbol','JL-symbol')):
        t = 9+23*i
        d.rectangle((253,t,296,t+21),WHITE)
        if not i:
            _mark(im,key,(257,t+3,36,15))
        else:
            _mark(im,key,(255,t+3,14,14))
            _text(d,(270,t+1,294,t+18),'JAL' if i==1 else 'JTA',12,INK,BOLD)
    _club(d,308,10,65,DARK,CYAN)
    d.line(((394,65),(438,20)),CYAN,7)
    d.line(((406,18),(442,18),(442,54)),CYAN,7,joint='curve')
    return im


def _pass():
    im,d = _canvas(160,95,WHITE)
    d.rectangle((0,0,77,80),INK)
    for j,c in enumerate((WHITE,INK)):
        _text(d,(3+j*78,3,77+j*78,13),'ラウンジご利用対象',8,c,JA)
    # Two separate eligibility lists. These miniature card swatches
    # follow the arrangement, omitting names below legible resolution.
    for y,n in ((17,3),(32,4),(47,4)):
        for i in range(n):
            x = 5+i*(68//n)
            colour = ('#426494','#817060','#587B99','#777782')[i]
            d.rounded_rectangle((x,y,x+58//n,y+9),1,colour)
            d.line((x+2,y+3,x+50//n,y+3),WHITE)
            d.rectangle((x+2,y+5,x+5,y+7),'#CAA275')
    for i,c in enumerate(('#2E3034','#A4895B','#5899B8')):
        x = 83+i*24
        d.rounded_rectangle((x,29,x+19,41),1,c)
        d.line((x+3,31,x+16,31),WHITE)
    for i,c in enumerate(('#84807C','#9D9A97','#6B7576')):
        d.line((86,18+3*i,146,18+3*i),c)
    _mark(im,'JL-symbol',(92,44,14,14))
    d.ellipse((125,46,135,56),'#4D6C98')
    _text(d,(9,59,70,75),'ANA',15,WHITE,BOLD)
    _mark(im,'JL-strip',(81,61,75,12))
    d.rectangle((0,78,159,95),RED)
    _text(d,(2,79,158,92),'カードラウンジではございません',9,WHITE,JA)
    return im


def _rules():
    im,d = _canvas(128,198,WHITE)
    d.rectangle((0,0,127,39),BLUE)
    _club(d,7,4,30,'#5B1A27',WHITE)
    _text(d,(38,2,115,18),'Lounge',16)
    _text(d,(38,19,117,37),'KANSAI',17)
    for i,(ja,en) in enumerate((('カードラウンジ対象外','Not a credit card lounge'),
                                 ('プライオリティ・パス','No Priority Pass'))):
        y = 47+35*i
        d.rounded_rectangle((6,y+5,30,y+23),2,'#462832')
        d.line((6,y+10,30,y+10),WHITE,2)
        d.ellipse((3,y-1,34,y+29),outline=RED,width=3)
        d.line((7,y+2,31,y+25),RED,3)
        _text(d,(35,y,126,y+14),ja,9,INK,JA)
        _text(d,(35,y+15,126,y+28),en,9,INK)
    d.rectangle((0,115,127,132),BLUE)
    _text(d,(3,116,124,131),'カード会社ラウンジ',10,WHITE,JA)
    _text(d,(3,136,125,150),'NODOKA    Aeroplaza 2F',9,BLUE)
    # Compact locator strip. The in-situ sheet places NODOKA to the left.
    d.rectangle((8,153,121,175),'#ECEAE5')
    d.line([(12,161),(30,161),(30,156),(112,156),(112,168),(77,168),
            (77,172),(36,172),(36,168),(26,168),(26,165),(12,165)],'#999694')
    for x in (35,51,62,72,93,103):
        d.line((x,157,x,163),'#A1A1A1')
    for x in (39,55,69,92):
        d.rectangle((x,165,x+6,168),'#CBC4BE')
    d.rectangle((26,158,34,166),RED)
    d.line((9,162,29,162),RED)
    _text(d,(2,180,125,193),'一般エリア（保安検査前）',9,RED,JA)
    return im


def _noise(w,h,layers,seed):
    """Multi-scale value noise. Vector and texture art is generated offline."""
    rng = np.random.default_rng(seed)
    a = np.zeros((h,w),dtype=np.float32)
    for r,f in layers:
        src = rng.standard_normal((max(2,h//r),max(2,w//r))).astype('f')
        a += f*np.asarray(Image.fromarray(src).resize((w,h),Image.Resampling.BICUBIC))
    return a


def _stone(w,h,portal=False):
    a = _noise(w,h,[(1,10),(2,6),(5,7),(13,5)],w)
    vein = _noise(w,h,[(3,.44),(8,1.1),(18,.91)],h)
    a += 21*np.exp(-np.abs(vein)*8)
    im = Image.fromarray(np.clip(np.array((168.,156.,139.))+a[:,:,None],0,255).astype('uint8'))
    d = ImageDraw.Draw(im)
    grout = '#817969'
    d.line((w//2,0,w//2,h),grout)
    if h>=220:
        d.line((0,.53*h,w,.53*h),grout)
    if portal:
        for dx,dy,c in ((1,2,'#D4CBB2'),(0,0,'#433F42')):
            _text(d,(30+dx,94+dy,w-25+dx,129+dy),'Lounge KANSAI',22,c,FONT)
    return im


def _oak():
    """Printed clear top laminate, long-strip maple as in the communal view."""
    w,h = 240,84
    x = np.arange(w,dtype='f')[None,:]
    y = np.arange(h,dtype='f')[:,None]
    strip = np.repeat(np.array((-5,5,1,9,-7,6,2,-3,5,-1,2,-7)),7)[:,None]
    warp = _noise(36,h,[(2,.22),(6,.42),(14,.24)],113)
    curve = np.asarray(Image.fromarray(warp).resize((w,h),Image.Resampling.BICUBIC))
    grain = 2.7*np.sin(y*3.5+.021*x+curve) + 2*np.cos(y*2.3-.015*x+curve*2)
    a = grain+strip+_noise(w,h,[(1,2.1),(4,1.24),(12,1.8)],192)
    rgb = np.array((209,184,151))+a[:,:,None]
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))


def _forest():
    w,h = 328,192
    a = _noise(w,h,[(2,.31),(5,.51),(14,.69),(37,.61)],904)
    grain = _noise(w,h,[(1,7),(3,9),(6,6)],475)
    light = np.clip(.49+.243*a+.017*(np.roll(a,3,0)-a),.06,1.)
    pigment = np.stack((10.+51*light**2,24.+93*light,23.+32*light),axis=-1)
    values = pigment+np.expand_dims(grain*(.43+light),-1)*[.64,.91,.31]
    return Image.fromarray(np.clip(values,0,255).astype('uint8'))


def _plan():
    """A miniature directory. No estimate is displayed as a surveyed length."""
    im,d = _canvas(392,224,'#28272C')
    paper,line = '#E8E7E3','#A9AAA6'
    _text(d,(48,4,343,26),'LOUNGE  FLOOR  MAP',15,paper)
    d.rounded_rectangle((17,40,365,171),4,outline=paper)
    d.rectangle((15,52,19,67),'#28272C')
    d.line(((9,59),(22,59),(17,55),(22,59),(17,63)),paper)
    _text(d,(23,47,55,61),'現在地',9,'#FF5946',JA)
    _text(d,(25,62,53,69),'You',7,'#FF5946')
    for p in (((80,40),(80,69),(148,69),(148,85)),((106,40),(106,56)),
              ((126,40),(126,69)),((126,54),(148,54)),((148,40),(148,69),(260,69)),
              ((239,40),(239,69)),((226,69),(226,86)),((260,40),(260,85),(303,85),(303,40)),
              ((310,40),(310,85),(354,85),(354,40)),
              ((17,99),(45,99),(45,74),(39,74),(39,85),(17,85)),
              ((17,124),(54,124),(54,171)),((54,108),(54,103),(90,103),(90,171))):
        d.line(p,paper,1)
    _text(d,(55,48,78,61),'受付',9,paper,JA)
    _text(d,(20,125,50,157),'A',10,paper)
    _text(d,(56,125,88,157),'B',10,paper)
    _text(d,(83,45,117,65),'TEL',8,paper)
    _text(d,(165,71,217,86),'DRINKS',9,paper)
    _text(d,(270,49,297,78),'WC',10,paper)
    _text(d,(319,49,347,78),'WC',10,paper)
    for i in range(4):
        for j in range(2):
            x,y = 105+i*24,106+31*j
            d.rectangle((x-5,y-3,x+5,y+3),outline=line)
            for q in (-1,1):
                for t in (-1,1):
                    d.rectangle((x+3*q-2,y+6*t-2,x+3*q+2,y+6*t+2),outline=line)
    _text(d,(94,117,193,127),'FLEXIBLE AREA',8,paper)
    for x in (205,213,225,233,245,253,265):
        for j in range(7):
            y = 101+j*6
            d.rectangle((x,y,x+5,y+4),outline=line)
    for x in (296,329):
        d.rectangle((x-6,101,x+6,143),outline=line)
        for j in range(5):
            for t in (-1,1):
                u,y = x+10*t,103+j*9
                d.rectangle((u-2,y-2,u+2,y+2),outline=line)
    for x,n,step in ((99,5,11),(177,12,7.55),(282,9,8.1)):
        for j in range(n):
            u = x+j*step
            d.ellipse((u-2,158,u+2,162),outline=line)
    for i in range(7):
        d.ellipse((351,106+8*i,355,110+8*i),outline=line)
    for x in (209,229,249,269,296,329):
        d.rectangle((x,121,x+2,123),'#FFD160')
    _text(d,(9,184,382,197),'授乳室     テレフォンブース     ビバレッジコーナー',10,paper,JA_BOOK)
    _text(d,(51,201,340,217),'Baby Care     Telephone     Drinks     Restrooms',9,paper,REG)
    return im


def _board():
    # A timetable inset, not live status or a predicted gate assignment.
    # https://dsk.ne.jp/m/KIX-HND/20260813/ lists JL224 and JL228.
    # https://www.ana.co.jp/guide/plan/airinfo/dom-timetable/pdf/timetable_osaka_20260701_20261024.pdf#page=6
    # NH3826 and NH3828 are operated by Star Flyer (7G26, 7G28).
    im,d = _canvas(304,171,'#11244B')
    _text(d,(8,3,93,23),'国内線 出発',14,WHITE,JA)
    _text(d,(99,4,220,23),'DEPARTURES',13)
    _text(d,(224,4,296,22),'08 / 13',12,'#D6E679')
    d.line((6,26,297,26),'#526A99',1)
    for i,(flight,time) in enumerate((('JL 224','14:40'),('NH 992','15:50'),
                                       ('7G 26 / NH 3826','17:20'),('7G 28 / NH 3828','18:35'),
                                       ('JL 228','21:00'),('NH 98','21:00'))):
        y = 32+i*20
        if i%2==0:
            d.rectangle((0,y-2,303,y+16),'#183362')
        legend(d,(10,y,52,y+14),time,13,'#C2DEFC',FONT)
        legend(d,(62,y,165,y+15),flight,12,WHITE,FONT)
        legend(d,(170,y,241,y+15),'東京（羽田）',12,WHITE,JA)
        legend(d,(250,y,299,y+15),'HND',12,'#E6EDAF',FONT)
    _text(d,(47,152,252,169),'東京（羽田）行き  /  Scheduled',10,'#C6D9F6',JA)
    return im


def signs():
    out = {'film_oak':_oak(),'way_entry':_entry(),'print_pass':_pass(),'print_rules':_rules(),
           'panel_portal':_stone(232,284,True),'panel_stone':_stone(113,228),
           'panel_lintel':_stone(106,71),'panel_forest':_forest(),'panel_plan':_plan(),
           'lcd_departures':_board(),'lit_escape':exit_panel().resize((96,48))}
    im,d = _canvas(224,56,DARK)
    symbol(im,3,5,45,'left',CYAN,DARK)
    symbol(im,49,6,44,'lift',CYAN,DARK)
    _text(d,(100,4,216,27),'エレベーター',17,CYAN,JA)
    _text(d,(100,29,216,51),'Elevator',15,CYAN)
    out['way_lift'] = im
    for level in (2,3):
        im,d = _canvas(56,24,DARK)
        _text(d,(2,1,54,23),str(level)+'F',20,'#F3D073')
        out['lit_'+str(level)] = im
    # The short blades are black with white outline pictograms in
    # the wide photograph facing the transverse window.
    im,d = _canvas(124,34,INK)
    for x in (33,78,98):
        d.ellipse((x-2,6,x+2,10),outline=WHITE)
    d.line(((33,12),(33,19),(41,19),(44,25),(47,24)),WHITE,2)
    d.arc((25,13,39,27),18,256,WHITE,2)
    d.line(((72,25),(77,12),(80,12),(84,25),(72,25)),WHITE)
    d.rectangle((94,12,102,21),outline=WHITE)
    for x in (76,80,96,100):
        d.line((x,24 if x<90 else 20,x,28),WHITE)
    d.ellipse((52,7,56,11),outline=WHITE)
    d.line(((54,13),(54,19),(61,19),(61,26),(55,26),(55,21)),WHITE)
    d.line((50,11,58,16),WHITE,2)
    out['panel_rest'] = im
    im,d = _canvas(124,34,INK)
    d.ellipse((16,4,22,10),outline=WHITE,width=2)
    d.line(((19,11),(19,19),(29,19),(32,26),(35,25)),WHITE,2)
    d.arc((9,13,26,30),18,256,WHITE,2)
    _text(d,(42,3,116,30),'多目的',16,WHITE,JA)
    out['panel_access'] = im
    im,d = _canvas(52,52,DARK)
    _text(d,(2,3,50,23),'通話室',14,WHITE,JA)
    _text(d,(2,24,50,49),'TEL',17)
    out['panel_phone'] = im
    im,d = _canvas(100,29,DARK)
    _text(d,(3,3,97,26),'STAFF ONLY',12)
    out['panel_staff'] = im
    im,d = _canvas(122,39,RED)
    _text(d,(3,3,119,35),'搭乗時刻にご注意ください',10,WHITE,JA)
    out['print_announce'] = im
    im,d = _canvas(48,48,WHITE)
    d.line(((6,10),(13,10),(20,34),(36,34)),DARK,3)
    d.rectangle((16,17,37,28),INK)
    for x in (20,35):
        d.ellipse((x-3,34,x+3,40),DARK)
    d.ellipse((2,2,45,45),outline=RED,width=4)
    d.line((10,9,39,39),RED,4)
    out['film_trolley'] = im
    im,d = _canvas(68,98,'#98C9D6')
    for i in range(3):
        y = 7+i*29
        for j in range(5):
            x = 5+j*12
            d.rounded_rectangle((x,y+4,x+8,y+22),2,'#E3F4F5')
            d.rectangle((x+2,y+1,x+6,y+4),BLUE)
            d.rectangle((x,y+10,x+8,y+16),'#628EB4')
        d.rectangle((0,y+23,67,y+25),WHITE)
    out['lit_cooler'] = im
    # No claims about the machine brand or exact menu. Restrict
    # identifiers to the photographed service category.
    im,d = _canvas(106,72,'#15222A')
    _text(d,(3,2,103,17),'COFFEE',12)
    d.line((7,18,99,18),'#A19177')
    for j,c in enumerate(('#F1E5CF','#D6C8A4','#97725F')):
        x = 9+j*31
        d.ellipse((x+13,28,x+22,35),outline=WHITE,width=2)
        d.rounded_rectangle((x,26,x+17,40),4,c)
        d.ellipse((x+1,24,x+16,29),'#634A37',WHITE)
        d.ellipse((x-1,42,x+19,44),'#988872')
        d.rounded_rectangle((x-1,50,x+21,61),2,'#314D58')
        d.line((x+3,55,x+16,55),c,1)
    out['lcd_coffee'] = im
    im,d = _canvas(84,108,'#D0ECF1')
    for i in range(3):
        y = 12+i*27
        for j,c in enumerate(('#7A9DA1','#8E9872','#BB9B69')):
            x = 6+j*25
            d.rectangle((x,y,x+21,y+21),WHITE)
            d.rectangle((x+6,y+3,x+15,y+16),c)
            d.line((x+9,y+1,x+13,y+1),BLUE)
            d.line((x+3,y+18,x+18,y+18),c)
    d.rectangle((8,94,75,98),'#608393')
    out['lit_select'] = im
    return {'lounge_'+key.split('_')[0]+'_dom_'+key.split('_',1)[1]:im
            for key,im in out.items()}
