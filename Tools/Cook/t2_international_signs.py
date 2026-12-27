"""Original artwork for the international half of KIX T2, 13 August 2026.

The T2 departure wall is blue/white, not the renovated T1 palette. Photographs
of the blue portal, paired LCDs and individual concessions, in walking order:
https://shushu172.com/kix-2nd-departure/ (dep004–009, 018, 022–029).
https://travel.watch.impress.co.jp/docs/news/1039976.html (21–23, 41, 44, 74–75).
https://www.dfsa.jp/shop19/ (TRK sales floor, March 2024).
The names below follow the airport directory in t2_international.py, not the
opening-day tenant list. Letterforms, screen layouts, products and pictograms
are drawn here, no source photo overlays. No fictitious flights, prices or ads.
"""
from random import Random
import t2_lobby_art

from PIL import Image, ImageDraw
from canyon_signs import FONT, JA, KO, ROOT, ZH, legend, symbol


NAVY = '#133C83'
INK = '#192738'
WHITE = '#FAF9F3'
PLUM = '#98266E'
VIOLET = '#AC2681'
BLACK = '#201E21'
ROUND = ROOT / 'Supplemental/Arial Rounded Bold.ttf'
SERIF = ROOT / 'Supplemental/Times New Roman.ttf'
LIGHT = ROOT / 'Supplemental/Arial.ttf'


def _card(w, h, paper):
    im = Image.new('RGB', (w, h), paper)
    return im, ImageDraw.Draw(im)


def _line(d, rect, text, color=WHITE, face=FONT):
    legend(d, rect, text, rect[3] - rect[1] + 3, color, face, 'center')


def _plate(w, h, text, bg, ink=WHITE, face=FONT, margin=.18):
    im, d = _card(w, h, bg)
    m = round(h * margin)
    _line(d, (m+1, m, w-m-1, h-m), text, ink, face)
    return im


def _direction(ja, en, arrow, icon=None, w=360):
    im, d = _card(w, 92, NAVY)
    x = 15
    if arrow:
        symbol(im, x, 19, 54, arrow, WHITE, NAVY)
        x += 63
    if icon:
        symbol(im, x, 18, 56, icon, WHITE, NAVY)
        x += 69
    legend(d, (x, 10, w-12, 48), ja, 39, WHITE, JA)
    legend(d, (x, 56, w-10, 82), en, 26, WHITE)
    return im


def _portal():
    # White takeoff disk and the lower strip of services in dep009.
    im, d = _card(544, 146, NAVY)
    symbol(im, 9, 24, 77, 'up', WHITE, NAVY)
    d.ellipse((87, 21, 171, 105), fill=WHITE)
    d.polygon([(93, 66), (105, 66), (119, 71), (134, 64), (112, 50),
               (119, 47), (145, 57), (157, 52), (166, 54), (162, 59),
               (119, 79), (108, 78)], fill=NAVY)
    d.rectangle((105, 86, 154, 89), fill=NAVY)
    legend(d, (184, 12, 521, 64), '国際線 出発', 50, WHITE, JA)
    legend(d, (184, 69, 526, 105), 'International Departures', 34, WHITE, LIGHT)
    d.ellipse((184, 114, 207, 137), fill=WHITE)
    _line(d, (184, 115, 207, 135), '?', NAVY)
    for j in range(7):
        # The original strip continues with toilets, wheelchair, nursery,
        # locker, luggage, smoking area and currency exchange.
        icon, draw = _card(96, 96, WHITE)
        if j == 0:
            for x in (25, 70):
                draw.ellipse((x-8, 8, x+8, 24), NAVY)
                draw.rounded_rectangle((x-14, 26, x+14, 56), 4, NAVY)
                for k in (-6, 6):
                    draw.line((x+k, 55, x+k, 86), NAVY, 8)
            draw.polygon([(70, 29), (49, 68), (90, 68)], NAVY)
        elif j == 1:
            draw.arc((9, 33, 61, 85), 21, 263, NAVY, 7)
            draw.ellipse((21, 5, 38, 22), NAVY)
            draw.line([(30, 24), (37, 51), (62, 51), (77, 77), (87, 70)], NAVY, 9)
            draw.line((35, 35, 58, 35), NAVY, 6)
        elif j == 2:
            draw.ellipse((38, 7, 58, 27), NAVY)
            draw.line([(16, 46), (34, 33), (62, 33), (80, 46)], NAVY, 9)
            draw.rounded_rectangle((33, 30, 63, 62), 8, NAVY)
            for x in (37, 59):
                draw.line((x, 57, x, 85), NAVY, 11)
                draw.line((x, 67, x, 69), WHITE, 11)
        elif j == 3:
            draw.rectangle((9, 10, 86, 86), outline=NAVY, width=7)
            symbol(icon, 23, 22, 50, 'bags', WHITE, NAVY)
        elif j == 4:
            symbol(icon, 0, 0, 96, 'bags', WHITE, NAVY)
        elif j == 5:
            draw.rectangle((9, 62, 67, 73), NAVY)
            draw.rectangle((73, 62, 83, 73), NAVY)
            draw.line([(79, 54), (79, 41), (64, 35), (53, 17)], NAVY, 5)
            draw.line([(66, 54), (64, 48), (50, 44), (36, 26)], NAVY, 5)
        else:
            symbol(icon, 0, 0, 96, 'exchange', WHITE, NAVY)
        im.paste(icon.resize((23, 23), Image.Resampling.LANCZOS), (214+j*30, 114))
    return im


def _gate(numbers, bus=None):
    im, d = _card(336, 88, NAVY)
    symbol(im, 7, 14, 60, 'up', WHITE, NAVY)
    _line(d, (73, 5, 207 if bus else 320, 26), '搭乗口   Gates', WHITE, JA)
    _line(d, (71, 32, 215 if bus else 320, 81), numbers)
    if bus:
        d.line((222, 12, 222, 78), '#93B8D6', 2)
        symbol(im, 232, 9, 27, 'bus', WHITE, NAVY)
        _line(d, (261, 13, 328, 34), 'BUS')
        _line(d, (231, 40, 330, 80), bus)
    return im


def _fork():
    im, d = _card(584, 90, NAVY)
    for u, arrow, num, tag in [(4,'left','86–88','301'), (207,'up','84–85',''),
                               (383,'right','80–83','302')]:
        if arrow=='up':
            # From the carpet end, the middle opening lies forward and left.
            icon = Image.new('RGB',(100,100),NAVY)
            symbol(icon,0,0,100,arrow,WHITE,NAVY)
            icon = icon.rotate(45,Image.Resampling.BICUBIC,fillcolor=NAVY)
            im.paste(icon.resize((50,50),Image.Resampling.LANCZOS),(u+1,19))
        else:
            symbol(im, u+1, 19, 50, arrow, WHITE, NAVY)
        _line(d, (u+58, 11, u+170, 53), num)
        if tag:
            _line(d, (u+58, 57, u+170, 82), 'BUS   '+tag)
        else:
            _line(d, (u+58, 59, u+170, 81), 'Gates')
    for u in (201, 380):
        d.line((u, 13, u, 77), '#9BABBF', 2)
    return im


def _stock(k):
    # Shelf liners, boxed souvenirs, toothpaste and tea. Vary facings and
    # closures independently of the repeated aluminium carcass.
    palette = (('#AD4430','#D8B264','#D58956','#A75939'),
               ('#EBECE8','#A4BCCA','#E6D4CB','#A7C9A5'),
               ('#849A62','#A69F52','#CBAA6C','#936657'),
               ('#984C36','#63432C','#769649','#ACAFC1'))[k]
    rng = Random(313+k)
    im, d = _card(272, 66, '#48433D')
    for i in range(9):
        x = i*30+2
        h = rng.randint(40,61)
        bg = rng.choice(palette)
        ink = INK if k==1 else WHITE
        d.rectangle((x,65-h,x+27,65),fill=bg)
        d.rectangle((x+1,67-h,x+26,69-h),fill=ink)
        d.rectangle((x+3,60,x+24,62),fill=ink)
        if k==1:
            d.rectangle((x+4,34,x+23,42),fill='#238599')
            d.rectangle((x+8,27,x+19,30),fill='#2B5173')
        else:
            d.ellipse((x+6,28,x+21,43),fill=ink)
            d.ellipse((x+11,33,x+16,38),fill=bg)
        for y in (47,51,55):
            d.line((x+5,y,x+rng.randint(13,24),y),ink,1)
    return im


def _gate_lcd():
    im,d = _card(256,144,'#0C2152')
    d.rectangle((0,0,255,34),fill='#123569')
    legend(d,(8,2,128,31),'搭乗口',24,WHITE,JA)
    legend(d,(133,5,248,29),'Gate',21,WHITE)
    symbol(im,10,53,70,'bus',WHITE,'#0C2152')
    _line(d,(88,40,245,126),'301')
    d.rectangle((0,135,255,143),fill='#4E84B3')
    return im


def _carriers(which):
    if which == 'mm':
        return _plate(240, 135, 'peach', '#F2F2F0', PLUM, ROUND)
    if which == '7c':
        im, d = _card(240, 135, '#EB6127')
        _line(d, (17, 32, 223, 81), 'JEJUair', WHITE, ROUND)
        _line(d, (32, 93, 208, 112), '제주항공', WHITE, KO)
        return im
    im, d = _card(240, 135, '#079985')
    d.rectangle((0, 97, 239, 134), fill=WHITE)
    d.ellipse((13, 24, 72, 83), fill=WHITE)
    for i in range(3):
        d.polygon([(20, 42+i*10), (36, 45+i*9), (63, 31+i*10),
                   (51, 46+i*9), (34, 51+i*9)], fill='#088C79')
    _line(d, (81, 31, 226, 77), '春秋航空', WHITE, ZH)
    _line(d, (20, 104, 220, 126), 'SPRING AIRLINES', '#037D6C')
    return im


def _baggage():
    # Peach carry-on allowance shown on the paired display in dep006.
    # https://www.flypeach.com/lm/ai/airports/baggage/carry_on_bag
    im, d = _card(240, 135, '#F8F0DA')
    d.rectangle((0, 0, 239, 39), fill=PLUM)
    _line(d, (8, 4, 232, 35), '機内持ち込み手荷物', WHITE, JA)
    _line(d, (8, 47, 231, 65), 'Carry-on baggage', INK)
    d.rectangle((0, 73, 239, 134), fill='#FFE250')
    symbol(im, 5, 77, 52, 'bags', PLUM, '#FFE250')
    _line(d, (60, 79, 110, 125), 'MAX', INK)
    _line(d, (114, 77, 229, 124), '7.0 kg', PLUM)
    return im


def _entrance():
    # Portable queue blade shown in dep006. Keep the allowance on a
    # separate, lower placard as it is in the photograph.
    im, d = _card(128, 224, '#FAF8F2')
    _line(d, (5, 8, 121, 39), '入口', INK, JA)
    _line(d, (4, 44, 124, 60), 'Entrance', INK)
    _line(d, (7, 65, 61, 83), '入口', INK, ZH)
    _line(d, (67, 63, 121, 85), '입구', INK, KO)
    d.rectangle((0, 91, 127, 133), fill=PLUM)
    _line(d, (3, 98, 125, 127), 'peach', WHITE, ROUND)
    d.polygon([(8, 179), (59, 142), (59, 162), (117, 162),
               (117, 195), (59, 195), (59, 216)], PLUM)
    return im


def _specials(cafe):
    im, d = _card(128, 194, '#252321')
    _line(d, (4, 6, 124, 31), 'MENU', '#EAC78C', SERIF)
    rows = _menus(cafe)
    for y,j in enumerate((1,3)):
        for u,i in enumerate((j-1,j)):
            im.paste(rows.crop((60*i,1,60*(i+1),65)), (4+60*u, 36+y*68))
    _line(d, (5, 172, 123, 190), "nana’s green tea" if cafe else '大阪ゴチ食堂',
          WHITE, ROUND if cafe else JA)
    return im


def _kiosk():
    # Both buttons can be read in the July 2026 image. No other airline
    # buttons are assumed for this particular machine.
    # https://kaigai-note.com/kansai-airport-terminal2/
    im, d = _card(162, 150, NAVY)
    for y in range(136):
        a=y/135.
        d.line((0,y,161,y),(int(27+112*a),int(39+139*a),int(105+122*a)))
    for y in range(136,150):
        d.line((0,y,161,y),'#95AC55' if y>=143 else '#BEC8B3')
    d.line((0,139,161,139),'#505455',3)
    d.line((0,139,161,139),WHITE,1)
    _line(d,(73,6,121,23),'KIX')
    _line(d,(120,8,158,14),'Kansai')
    _line(d,(120,15,158,22),'Airport')
    for j,(name,bg,c,face) in enumerate((('JEJUair',WHITE,'#DE5C2F',FONT),
                                          ('peach','#FFF4B9',PLUM,ROUND))):
        x=11+72*j
        d.rectangle((x,48,x+65,78),bg)
        _line(d,(x+6,54,x+59,73),name,c,face)
    return im


def _clock():
    # Check-in reference snapshot in Assets/Source/Flights.json (JST).
    im, d = _card(140, 48, '#171B2B')
    for i, glyph in enumerate(('bc', 'bcfg', 'abdeg', 'abdeg')):
        x = (8, 35, 78, 105)[i]
        for letter, (a, b, c, e) in zip(
                'abcdefg', [(1, 5, 20, 5), (21, 7, 21, 22), (21, 26, 21, 41),
                            (1, 43, 20, 43), (0, 26, 0, 41), (0, 7, 0, 22),
                            (1, 24, 20, 24)]):
            d.line((x+a, b, x+c, e), '#F3F3F6' if letter in glyph else '#2B2F41', 4)
    for y in (17, 31):
        d.rectangle((67, y-2, 71, y+2), fill='#FFFFFF')
    return im


def _caution():
    im, d = _card(152, 184, WHITE)
    d.rectangle((0, 0, 151, 33), fill='#B73640')
    _line(d, (4, 5, 148, 28), '手荷物検査', WHITE, JA)
    _line(d, (6, 41, 146, 58), 'Security Check', INK)
    for i in range(2):
        u = 40 + i*71
        d.ellipse((u-29, 70, u+29, 128), outline='#BD333D', width=4)
        if i:
            d.rounded_rectangle((u-10, 82, u+10, 115), 4, fill=INK)
            d.rectangle((u-4, 74, u+4, 84), fill=INK)
            d.rectangle((u-9, 93, u+9, 107), fill='#569AB7')
        else:
            for v in (-1, 1):
                d.ellipse((u+9*v-6, 104, u+9*v+6, 116), outline=INK, width=3)
                d.line((u+9*v, 104, u-11*v, 80), INK, 3)
        d.line((u-21, 80, u+21, 120), '#BD333D', 4)
    _line(d, (7, 137, 145, 154), '持ち込み制限', '#BA3039', JA)
    _line(d, (6, 159, 146, 176), 'Restricted items', INK)
    return im


def _menus(drinks):
    im, d = _card(300, 68, '#292728')
    rng = Random(635)
    for j, label in enumerate(('Matcha', 'Latte', 'Hojicha', 'Parfait', 'Tea') if drinks
                              else ('たこ焼き', 'うどん', 'カレー', '定食', 'ラーメン')):
        x = 30 + j*60
        if drinks:
            d.polygon([(x-14, 14), (x+14, 14), (x+10, 43), (x-10, 43)], fill='#DBCFB1')
            d.polygon([(x-11, 16), (x+11, 16), (x+7, 38), (x-7, 38)],
                      fill=('#88914B', '#C59060', '#B7814D', '#79833D', '#99B153')[j])
            d.ellipse((x-13, 6, x+13, 18), fill=WHITE)
            d.line((x+5, 14, x+12, 2), '#CED2BD', 3)
        else:
            d.ellipse((x-22, 5, x+22, 43), fill=WHITE)
            d.ellipse((x-18, 8, x+18, 38), fill=('#AA5C2D', '#C48A50', '#8B492B',
                                                       '#D49C60', '#DFB460')[j])
            for _ in range(18):
                u, v = x+rng.randrange(-11, 11), rng.randrange(12, 31)
                d.ellipse((u, v, u+4, v+3), fill=rng.choice(('#7B8C41', '#E4C172', '#FCE3A7')))
        _line(d, (x-27, 47, x+27, 62), label, WHITE, FONT if drinks else JA)
    return im


def _campaign(style):
    # Original generic still lifes for the backlit columns and case ends.
    # No portraits, brand campaign copy or prices from the press photos.
    if style>=2:
        bg,body,cap,mark,label = (
            ('#DDDACA','#E7E0CD','#282E30','#305438','CREAM'),
            ('#F4E2DE','#982C44','#121415','#9B7A4A','LIP COLOR'),
            ('#B6243B','#ECDFD6','#A8ABA7','#B32C3C','SKIN CARE'),
            ('#F3B434','#F0D092','#4B453E','#7B6329','CITRUS'))[style-2]
        im,d = _card(112,164,bg)
        if style==3:
            for x,h,c in ((29,21,'#CE6261'),(56,44,body),(83,29,'#D8434E')):
                d.polygon([(x-7,65),(x-7,62-h),(x+7,69-h),(x+7,65)],fill=c)
                d.rectangle((x-9,65,x+9,97),fill=mark)
                d.rectangle((x-11,89,x+11,132),fill=cap)
                d.line((x-7,96,x-7,124),'#6B606C',2)
        elif style==2:
            for i in range(4):
                d.ellipse((17+i*6,59-i*5,68+i*6,68-i*5),fill=WHITE)
            d.rounded_rectangle((14,75,98,125),8,fill=body,outline=cap,width=3)
            d.rectangle((13,68,99,79),fill=cap)
            _line(d,(19,87,94,108),'CREAM',mark,SERIF)
            d.line((32,115,77,115),mark,2)
        else:
            for i in range(7):
                d.arc((i*2,15+i*6,107,116+i*3),35,201,WHITE,1)
            d.rounded_rectangle((31,58,81,132),8,fill=body)
            d.rectangle((36,25,76,58),fill=cap)
            d.line((42,27,42,56),WHITE,2)
            d.rectangle((38,81,74,106),fill=WHITE)
            d.ellipse((49,85,64,100),fill=mark)
        _line(d,(5,141,107,156),label,WHITE if style==4 else cap,SERIF)
        return im
    bg, lid, base = (('#F8E7D7', '#B17840', '#BD6851') if style else
                     ('#D9E5EF', '#486783', '#436292'))
    im, d = _card(112, 164, bg)
    for i in range(12):
        d.arc((9-i*2, 15+i*3, 104+i*3, 114+i*2), 201, 337, WHITE, 2)
    d.ellipse((14, 126, 97, 136), fill=lid)
    d.rounded_rectangle((31, 61, 78, 129), 8, fill=WHITE, outline=base, width=2)
    d.rounded_rectangle((35, 70, 74, 125), 5, fill=base)
    d.rectangle((43, 37, 66, 60), fill=lid)
    d.rectangle((45, 38, 47, 58), fill=WHITE)
    d.rectangle((35, 88, 74, 108), fill=bg)
    _line(d, (37, 91, 72, 105), 'EAU', INK, SERIF)
    _line(d, (3, 142, 109, 155), 'FRAGRANCE', INK, SERIF)
    return im


def signs():
    data = t2_lobby_art.signs()

    def put(kind, key, image):
        name = f't2_{kind}_int_{key}'
        assert name not in data
        data[name] = image

    put('panel', 'portal', _portal())
    for tag, ja, en, arrow, icon in (
            ('checkin', '国際線 チェックイン', 'International Check-in', 'up', None),
            ('turn', '国際線 出発', 'International Departures', 'right', 'departure'),
            ('arrivals', '国際線 到着', 'International Arrivals', 'up', 'arrival'),
            ('security', '保安検査場', 'Security Check', 'up', 'bags'),
            ('inspect', '国際線 出発', 'International Departures', 'left', 'departure'),
            ('passport', '出国審査', 'Immigration', 'up', None),
            ('gates', '搭乗口', 'Boarding Gates', 'up', 'departure'),
            ('wc', 'お手洗い', 'Restrooms', None, None)):
        put('way', tag, _direction(ja, en, arrow, icon, 184 if tag == 'wc' else 360))
    for tag, numbers, bus in (('west', '80–83', '302'), ('north', '84–85', None),
                              ('east', '86–88', '301')):
        put('way', tag, _gate(numbers, bus))
    put('way', 'fork', _fork())
    put('lcd', 'bus', _gate_lcd())
    for i in range(4):
        put('print', 'pack'+str(i), _stock(i))
    for key in ('mm', '7c', '9c'):
        put('lcd', key, _carriers(key))
    put('lcd', 'carry', _baggage())
    put('lcd', 'kiosk', _kiosk())
    put('film','kix',_plate(98,32,'KIX','#517EB2',WHITE,FONT,.1))
    put('film','checkin',_plate(88,18,'Check-in','#B84D73',WHITE,FONT,.12))
    put('lcd', 'clock', _clock())
    put('lcd', 'scale', _plate(88, 32, '0.00 kg', '#8A9B91', '#27332B'))
    put('print', 'screening', _caution())
    put('print', 'entrance', _entrance())
    put('print', 'carry', _baggage().resize((148,83),Image.Resampling.LANCZOS))
    put('print', 'cafe', _specials(True))
    put('print', 'food', _specials(False))
    put('lcd', 'tea', _menus(True))
    put('lcd', 'food', _menus(False))
    for j in range(6):
        put('lit', 'poster'+str(j), _campaign(j))
    for j in range(32):
        put('panel', 'counter'+str(j), _plate(44, 36, str(j), WHITE, INK, FONT, .08))
    for tag, w, h, name, bg, ink, face in (
            ('peach', 182, 56, 'peach', PLUM, WHITE, ROUND),
            ('bus', 144, 52, 'BUS  301', NAVY, WHITE, FONT),
            ('trk', 344, 72, 'TRK Duty Free Shop', BLACK, WHITE, FONT),
            ('till', 126, 40, 'CASHIER', WHITE, INK, LIGHT),
            ('taste', 316, 66, 'TASTE OF JAPAN   関西旅日記', '#75523D', WHITE, JA),
            ('daily', 208, 60, 'Daily SKY', '#1577A0', WHITE, ROUND),
            ('ippin', 224, 54, 'いっぴんさん。マルシェ', '#833B2B', WHITE, JA),
            ('matcha', 236, 54, "nana’s green tea", '#403426', WHITE, ROUND),
            ('gochi', 218, 50, '大阪ゴチ食堂', '#70412C', WHITE, JA),
            ('cocokara', 230, 52, '✚  ココカラファイン', WHITE, '#2C458C', JA)):
        put('lit', tag, _plate(w, h, name, bg, ink, face))
    for tag in ('CAFE', 'FOOD', 'DRUG'):
        put('lit', tag.lower(), _plate(144, 47, tag, '#776F67', WHITE, LIGHT))
    for j, name in enumerate(('GIVENCHY', 'RMK', "Kiehl’s", 'CHANEL', 'SK-II', 'L’OCCITANE')):
        bg = ('#19181C', '#353738', '#231C19', '#18171A', '#942132', '#CB9A23')[j]
        put('lit', 'beauty'+str(j), _plate(156, 42, name, bg, WHITE,
                                           SERIF if j in (2, 4, 5) else FONT))
    return data
