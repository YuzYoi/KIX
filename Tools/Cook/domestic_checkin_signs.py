"""2F south, Terminal 1. Original graphic layouts using the local carrier SVGs.

Domestic entrance, priority board, black lane pylons, overhead strip and
Tasty Street lettering: https://tabicoffret.com/article/80853/ (2023 photos
IMG_6461, IMG_6463, IMG_6466). The airside-facing side is not a second exit.
Service order: References/04_Station/ANA_Domestic/01_ana_8.jpg, ANA KIX map
https://www.ana.co.jp/ja/jp/guide/prepare/airport-guide/domestic/kix/
https://www.ana.co.jp/ja/jp/guide/boarding-procedures/baggage/domestic/baggagetagkiosk/
https://www.starflyer.jp/checkin/kanku/counter.html
https://www.jal.co.jp/jp/ja/dom/airport/kix/
https://www.jetstar.com/jp/ja/help/airports-and-terminals
Tasty Street's lightbox and standing portrait guide (IMG_9398, IMG_8011):
https://scroll-map-japan.com/kix_renewal_renewal_1st/
https://www.kansai-airport.or.jp/spot/locker/13331

LCDs depict service categories and generic idle/help states. The exact
screens, kiosk UI and typography are inferred. No departure times, queue
lengths or flight assignments are inferred from another day's photographs.
"""
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import carrier_marks

FONTS = Path('/System/Library/Fonts')
JA = next(FONTS.glob('*角* W6.ttc'))
ZH = FONTS / 'Hiragino Sans GB.ttc'
KO = FONTS / 'AppleSDGothicNeo.ttc'
EN = FONTS / 'Supplemental/Arial Bold.ttf'
ITALIC = FONTS / 'Supplemental/Georgia Bold Italic.ttf'
YELLOW = '#F8E653'
PORT = '#22191A'
ICE = '#F4F6F6'
INK = '#243344'
BLUE = '#174685'
RED = '#BD2533'
ORANGE = '#E9561D'


@lru_cache(maxsize=64)
def _font(face, size):
    return ImageFont.truetype(str(face), size)


def _text(d, x, y, width, s, n, ink=INK, face=EN, left=False):
    """Fit the actual ink outline, including CJK metrics and italic bearings."""
    while True:
        f = _font(face, n)
        a, b, c, e = f.getbbox(s)
        if c-a <= width or n == 7:
            break
        n -= 1
    pos = (x-a if left else x+round((width-c+a)/2)-a, round(y-(b+e)/2))
    d.text(pos, s, font=f, fill=ink)


def _mark(im, key, x, y, w, h, ground):
    art = carrier_marks.mark(key, ground)
    s = min(w/art.width, h/art.height)
    art = art.resize((round(s*art.width), round(s*art.height)), Image.Resampling.LANCZOS)
    im.paste(art, (x+(w-art.width)//2, y+(h-art.height)//2))


def _icon(d, x, y, size, kind, ink):
    """Pictograms in 64-unit squares, drawn without an emoji fallback."""
    def pts(*v):
        return [(round(x+u*size/64), round(y+w*size/64)) for u, w in zip(v[::2], v[1::2])]

    def line(*v, width=4):
        d.line(pts(*v), ink, max(1, round(width*size/64)), joint='curve')

    if kind == 'takeoff':
        d.polygon(pts(4,29,7,26,19,29,34,22,10,10,17,8,46,16,55,12,60,13,
                      60,17,55,21,20,38,16,38), ink)
        line(24,52,60,52)
    elif kind == 'check':
        d.ellipse(pts(35,9,47,21), ink)
        d.polygon(pts(34,7,49,7,47,11,31,11), ink)
        d.polygon(pts(34,23,49,23,56,31,56,55,31,55,31,40,22,42,21,37,30,33), ink)
        line(9,24,9,54,27,54,27,44,15,44,15,30, width=5)
    elif kind == 'access':
        d.ellipse(pts(24,3,34,13), ink)
        line(28,16,31,36,42,36,50,51,57,49, width=5)
        line(30,25,42,25)
        d.arc(pts(9,25,42,58), 0, 261, ink, max(1, round(size/17)))
    elif kind == 'bag':
        line(26,18,26,10,38,10,38,18)
        d.rounded_rectangle(pts(11,17,53,51), max(2, round(size/15)), ink)
        for i in (19, 45):
            line(i,51,i,56, width=5)
    elif kind == 'tag':
        line(5,36,30,11,46,11,54,20,54,34,30,58,5,36, width=5)
        d.ellipse(pts(38,19,45,26), ink)
        line(20,34,32,46, width=3)
        line(25,29,37,41, width=2)


def _portal():
    # IMG_6466: the Japanese legend occupies the full text height, while
    # English, Chinese and Korean form a second group in two lines.
    im = Image.new('RGB', (1024,120), PORT)
    d = ImageDraw.Draw(im)
    for x, icon in ((45,'takeoff'), (734,'check')):
        d.rounded_rectangle((x,29,x+61,90), 5, YELLOW)
        _icon(d, x, 29, 62, icon, PORT)
    _text(d,118,59,326,'国内線 出発',56,YELLOW,JA)
    _text(d,458,43,253,'Domestic Departures',27,YELLOW,EN,True)
    _text(d,458,78,124,'国内航线出发',20,YELLOW,ZH,True)
    _text(d,592,78,119,'국내선 출발',20,YELLOW,KO,True)
    _text(d,808,34,185,'保安検査場',22,YELLOW,JA,True)
    _text(d,808,62,185,'Security Check',22,YELLOW,EN,True)
    _text(d,808,86,82,'安全检查',15,YELLOW,ZH,True)
    _text(d,893,86,93,'보안 검색',15,YELLOW,KO,True)
    return im


def _priority():
    im = Image.new('RGB', (242,72), PORT)
    d = ImageDraw.Draw(im)
    _text(d,4,16,234,'優先レーン',20,YELLOW,JA)
    _text(d,4,39,234,'Priority Lane',18,YELLOW)
    _text(d,18,59,111,'优先安检通道',13,YELLOW,ZH)
    _text(d,131,59,90,'우선 보안 검색',13,YELLOW,KO)
    return im


def _logo(code):
    im = Image.new('RGB', (232,86) if code == 'JL' else (212,68), ICE)
    if code == 'JL':
        _mark(im,'JL',8,6,143,74,ICE)
        _mark(im,'oneworld',167,19,48,48,ICE)
    else:
        _mark(im,code,8,5,196,58,ICE)
    return im


def _ana(ja, en, icon=None, premium=False):
    # A cool white diffuser between the returns of the canopy.
    ground, ink = ('#28353F','#F1D998') if premium else ('#E5F0FA',BLUE)
    im = Image.new('RGB', (224,64), ground)
    d = ImageDraw.Draw(im)
    left = 8
    if icon:
        _icon(d,4,10,43,icon,ink)
        left = 49
    _text(d,left,20,216-left,ja,21,ink,JA)
    _text(d,left,45,216-left,en,14,ink)
    return im


def _counter(code, ja, en):
    im = Image.new('RGB', (176,99), ICE)
    d = ImageDraw.Draw(im)
    c = ORANGE if code == 'GK' else RED
    d.rectangle((0,0,175,5), c)
    _mark(im, 'GK' if code == 'GK' else 'JL-strip', 28,10,120,21,ICE)
    _text(d,5,48,166,ja,22,INK,JA)
    d.rectangle((0,67,175,98), c)
    _text(d,3,83,170,en,15,ICE)
    return im


def _touch(code, tag=False):
    im = Image.new('RGB', (152,104), ICE)
    d = ImageDraw.Draw(im)
    color = BLUE if code == 'NH' else ORANGE
    d.rectangle((0,0,7,103), color)
    _mark(im, code,15,4,53,15,ICE)
    _text(d,77,12,70,'国内線',12,color,JA)
    d.line((14,23,146,23),'#B8C9D5')
    ja, en = ('手荷物タグ発行','Baggage tag') if tag else ('搭乗手続き','Check-in')
    _text(d,11,40,137,ja,17,color,JA)
    _text(d,11,59,137,en,12,INK)
    d.rounded_rectangle((20,73,139,96),5,color)
    _text(d,23,84,114,'開始  /  Start',12,ICE,JA)
    return im


def _pylon(icon, ja, en):
    im = Image.new('RGB', (86,168), '#1E2026')
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,85,79), ICE)
    _icon(d,8,5,70,icon,BLUE if icon != 'access' else INK)
    _text(d,2,98,82,ja,13,ICE,JA)
    _text(d,2,117,82,en,11,ICE)
    d.line((10,132,75,132),'#818692')
    for x in (22,43,64):
        d.line((x-5,150,x,145,x+5,150),ICE,2)
        d.line((x,145,x,156),ICE,2)
    return im


def _help(kind):
    # Three distinct installed monitors, not three copies of a flight board.
    im = Image.new('RGB',(192,108),'#193259')
    d = ImageDraw.Draw(im)
    if kind == 'trays':
        d.rectangle((0,0,191,78),'#D6EBF1')
        for x, y in ((9,11),(79,31),(149,51)):
            d.polygon((x,y+9,x+23,y,x+41,y+8,x+18,y+17),'#547D98')
            d.polygon((x,y+9,x+18,y+17,x+18,y+23,x,y+15),'#174467')
            d.polygon((x+18,y+17,x+41,y+8,x+41,y+14,x+18,y+23),'#7794B3')
        for x, y in ((55,26),(125,46)):
            d.polygon((x,y,x+12,y+4,x+12,y,x+20,y+10,x+7,y+12,x+9,y+8,x-1,y+5),RED)
        _text(d,4,93,184,'スマートレーン',16,ICE,JA)
    elif kind == 'help':
        d.rectangle((0,0,191,27), '#B92735')
        _text(d,4,13,184,'保安検査のご案内',16,ICE,JA)
        d.rectangle((0,28,191,107), ICE)
        _icon(d,3,33,56,'bag',BLUE)
        _text(d,64,50,121,'お手荷物は',15,INK,JA)
        _text(d,64,70,121,'トレーの中へ',15,INK,JA)
        _text(d,4,95,184,'Place your bags in a tray',12,BLUE)
    else:
        _text(d,5,13,182,'国内線  Domestic',15,YELLOW,JA)
        for i,(service,code) in enumerate((('ANA  /  SFJ','NH / 7G'),('JAL  /  JTA','JL / NU'),
                                            ('Jetstar Japan','GK'),('Peach','MM'))):
            y = 26+20*i
            d.rectangle((0,y,191,y+18),'#21457D' if i%2==0 else '#1F3963')
            _text(d,6,y+9,110,service,12,ICE,EN,True)
            _text(d,121,y+9,28,'T2' if i==3 else 'T1',12,YELLOW)
            _text(d,149,y+9,38,code,11,ICE)
    return im


def _advisory():
    im = Image.new('RGB', (108,168), ICE)
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,107,31),BLUE)
    _text(d,2,15,104,'機内持込手荷物',14,ICE,JA)
    _text(d,4,44,100,'Carry-on bags',13,BLUE)
    _icon(d,25,54,58,'bag',BLUE)
    d.line((8,119,99,119),'#9DA7B7')
    _text(d,5,133,98,'航空会社に',13,INK,JA)
    _text(d,5,151,98,'ご確認ください',13,INK,JA)
    return im


def _battery():
    # Portrait information LCD at the left of the general line in IMG_6466.
    # Reconstruct the topic only, with no date-specific operating advice.
    im = Image.new('RGB',(84,144),'#EFEFE9')
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,83,34),'#154396')
    _text(d,2,11,80,'モバイル',13,YELLOW,JA)
    _text(d,2,26,80,'バッテリー',13,ICE,JA)
    _text(d,1,45,82,'Power banks',12,BLUE)
    d.rectangle((11,72,72,105),'#48BD9D')
    d.rounded_rectangle((27,60,57,87),5,'#213350')
    d.rounded_rectangle((30,64,54,83),4,'#94CDDD')
    d.line((42,68,38,74,46,74,41,80),'#122E45',2)
    d.rectangle((8,112,75,113),'#7297AF')
    _text(d,2,126,80,'手荷物のご案内',11,BLUE,JA)
    d.rectangle((0,139,83,143),'#154396')
    return im


def _street():
    im = Image.new('RGB',(284,58),'#101416')
    _text(ImageDraw.Draw(im),7,28,270,'Tasty Street',41,'#F0F7FA',ITALIC)
    return im


def _food_guide():
    # Six food pictures in the directory. Illustrate the categories in the
    # opening photo without preserving old shop numbers or opening hours.
    im = Image.new('RGB',(176,272),'#ECEFF4')
    d = ImageDraw.Draw(im)
    _text(d,7,14,162,'Tasty Street ご案内',18,INK,JA,True)
    d.rectangle((5,28,170,48),'#1D2530')
    _text(d,9,38,156,'レストラン   Restaurant',13,ICE,JA,True)
    for j,label in enumerate(('うどん','たこ焼き','定食','ラーメン','カレー','バーガー')):
        x,y = 6+(j%3)*55,52+71*(j//3)
        d.rectangle((x,y,x+52,y+68),'white')
        d.rectangle((x+2,y+2,x+50,y+48),'#5C4034')
        d.ellipse((x+4,y+6,x+48,y+44),'#FCF6E5')
        d.ellipse((x+7,y+8,x+45,y+42),('#CC903D','#E5E5DD','#BB662D',
                                                '#AE6231','#95411B','#EDB557')[j])
        if j in (0,3):
            for v in (14,21,28):
                d.arc((x+9,y+v-6,x+35,y+v+6),30,165,'#F6DA8D',3)
                d.arc((x+23,y+v-1,x+41,y+v+10),191,324,'#F6DA8D',3)
            if j==3:
                d.ellipse((x+10,y+24,x+22,y+36),'#FAE8CF')
                d.ellipse((x+13,y+26,x+20,y+33),'#F0912F')
                d.rectangle((x+30,y+12,x+38,y+22),'#30291C')
            else:
                d.line((x+15,y+32,x+37,y+15),'#E28A31',7)
                d.line((x+34,y+17,x+39,y+11),'#C84623',4)
                d.ellipse((x+17,y+13,x+22,y+18),'#6B8B46')
        elif j==1:
            for u in (17,30):
                for v in (14,26):
                    d.ellipse((x+u-4,y+v-1,x+u+9,y+v+9),'#A84114')
                    d.line((x+u-2,y+v+3,x+u+7,y+v+5),'#F3CC8B',2)
        elif j==5:
            for v,color in ((21,'#6A8A42'),(25,'#482C21'),(29,'#B7491F')):
                d.line((x+7,y+v,x+45,y+v),color,4)
        elif j==2:
            d.rectangle((x+4,y+6,x+48,y+44),'#392E25')
            for u,v,c in ((13,15,'#E2B355'),(34,15,'#609339'),
                          (33,32,'#C87121'),(15,33,'#EFE8CD')):
                d.ellipse((x+u-8,y+v-7,x+u+9,y+v+7),'#FFF3CF')
                d.ellipse((x+u-6,y+v-5,x+u+7,y+v+5),c)
        else:
            d.pieslice((x+7,y+8,x+43,y+42),105,259,'#FFF5C9')
            for u,v,c in ((27,13,'#B95D27'),(25,25,'#516B37'),(33,19,'#E2AA35')):
                d.ellipse((x+u,y+v,x+u+7,y+v+7),c)
        _text(d,x+1,y+58,50,label,12,INK,JA)
    d.rectangle((5,198,170,218),'#1D2530')
    _text(d,9,209,156,'サービス    Services',13,ICE,JA,True)
    _icon(d,4,222,44,'bag',BLUE)
    _text(d,47,234,122,'コインロッカー',16,INK,JA)
    _text(d,47,254,122,'Lockers   MH-5',14,BLUE)
    return im.resize((88,136), Image.Resampling.LANCZOS)


def _weight():
    im = Image.new('RGB',(90,36),'#182024')
    _text(ImageDraw.Draw(im),2,18,86,'0.0 kg',22,'#A3E2BA')
    return im


def _guide():
    # Preserve the adjacent pair of information displays. Their content is
    # limited to verified domestic carrier / handling-desk relationships.
    im = Image.new('RGB',(352,198),'#0A233D')
    d = ImageDraw.Draw(im)
    _text(d,12,20,122,'国内線 出発',21,YELLOW,JA,True)
    _text(d,134,20,205,'Domestic Departures',18,ICE,EN,True)
    d.rectangle((0,40,351,66),'#34506E')
    _text(d,10,53,147,'航空会社   Airline',14,ICE,JA,True)
    _text(d,171,53,171,'カウンター   Counter',14,ICE,JA,True)
    for i,(airlines,key) in enumerate((('ANA  /  StarFlyer','NH'),('JAL  /  JTA','JL-strip'),
                                       ('Jetstar Japan','GK'))):
        y = 70+i*42
        d.rectangle((0,y,351,y+39),'#203A51' if i%2==0 else '#172D44')
        _text(d,11,y+20,157,airlines,19,ICE,EN,True)
        d.rectangle((174,y+4,337,y+35),ICE)
        _mark(im,key,181,y+7,150,26,ICE)
    return im


def signs():
    data = {
        'way_ck_entry': _portal(),
        'way_ck_priority': _priority(),
        'lit_ck_street': _street(),
        'lit_ck_tag': _ana('手荷物タグ発行機','BAGGAGE TAG KIOSK','tag'),
        'lit_ck_access': _ana('お手伝いが必要なお客様','SPECIAL ASSISTANCE','access'),
        'lit_ck_bags': _ana('手荷物受付','BAGGAGE CHECK-IN','bag'),
        'lit_ck_ticket': _ana('搭乗手続き・航空券購入','CHECK-IN  /  TICKETING'),
        'lit_ck_transfer': _ana('国際線乗り継ぎ','INTERNATIONAL TRANSFER'),
        'lit_ck_premium': _ana('プレミアム','ANA PREMIUM CHECK-IN',premium=True),
        'lit_ck_groups': _ana('団体','GROUPS'),
        'lcd_ck_jlcheck': _counter('JL','搭乗手続き','CHECK IN'),
        'lcd_ck_jlbag': _counter('JL','手荷物預け','BAGGAGE'),
        'lcd_ck_jlaccess': _counter('JL','お手伝いが必要な方','SPECIAL ASSISTANCE'),
        'lcd_ck_jlticket': _counter('JL','航空券予約・購入・変更','TICKETING'),
        'lcd_ck_gkdesk': _counter('GK','チェックイン','Check-in'),
        'lcd_ck_auto': _touch('NH'),
        'lcd_ck_scale': _touch('NH',True),
        'lcd_ck_jet': _touch('GK'),
        'lcd_ck_mass': _weight(),
        'lcd_ck_guide': _guide().resize((320,180), Image.Resampling.LANCZOS),
        'lcd_ck_food': _food_guide(),
        'lcd_ck_battery': _battery(),
        'panel_ck_access': _pylon('access','お手伝い','Assistance'),
        'panel_ck_bags': _pylon('bag','手荷物受付','Baggage'),
        'panel_ck_tag': _pylon('tag','タグ発行','Bag tag'),
        'print_ck_cabin': _advisory(),
    }
    for code in ('NH','JL','GK'):
        data['panel_ck_'+code.lower()] = _logo(code)
    for key in ('trays','help','directory'):
        data['lcd_ck_'+key] = _help(key)
    return {'dom_'+key: im for key, im in data.items()}
