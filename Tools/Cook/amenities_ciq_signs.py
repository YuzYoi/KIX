"""Original artwork for T1 4F CIQ PR Room, fitted to the photographed media.

https://www.customs.go.jp/osaka/news/news_pdf/kanku-PRroom.pdf
https://www.kansai-airport.or.jp/service/other/ciq
The entry legend, colour sequence and topics come from the Customs photos
and airport description. The sheets, leaflets and still of the customs desk
are new illustrations. No photograph, official poster or movie is embedded.
"""
from math import sin, cos, pi
from PIL import Image, ImageDraw
from canyon_signs import legend, FONT, JA, JA_BOOK

CREAM, NAVY, RED = '#FAF8EF', '#203751', '#AD2232'
GOLD, JADE = '#FFD943', '#08796F'


def _label(d, rect, s, size, colour, face=JA):
    legend(d, rect, s, size, colour, face, 'center')


def _entry():
    im = Image.new('RGB', (1024, 252), '#252329')
    d = ImageDraw.Draw(im)
    _label(d, (54, 30, 970, 133), 'CIQ PRルーム', 116, '#BCEFE7', JA_BOOK)
    _label(d, (54, 140, 970, 223), 'CIQ PR Room', 84, '#BCEFE7', JA_BOOK)
    return im.resize((512, 126), Image.Resampling.LANCZOS)


def _case(d, x, y, w, h, colour, trim):
    for dx in (w//5, w*4//5):
        d.ellipse((x+dx-4, y+h-3, x+dx+4, y+h+7), trim)
    d.rounded_rectangle((x+w//3, y-h//4, x+w*2//3, y+9), 4, outline=trim, width=5)
    d.rounded_rectangle((x, y, x+w, y+h), 10, colour, trim, 3)
    for i in range(1, 5):
        u=x+w*i//5
        d.line((u, y+11, u, y+h-11), trim, 2)


def _poster(i):
    # Separate, readable Japanese / English titles, avoiding body-copy filler.
    paper, ink, jp, en = (
        (CREAM, RED, '荷物の中身は？', 'KNOW YOUR BAG'),
        ('#F6E7E1', '#82283B', '海外旅行の前に', 'BEFORE YOU TRAVEL'),
        ('#157C68', CREAM, '税関の電子申告', 'E-DECLARATION'),
        ('#142138', '#FA524C', '密輸を防ごう', 'STOP SMUGGLING'),
        ('#F6F2E9', RED, 'コピー商品', 'COUNTERFEITS'),
        (GOLD, '#1B232A', '密輸に注意', 'CUSTOMS ALERT'),
        ('#FCF6DB', '#2C7157', 'ワシントン条約', 'PROTECT WILDLIFE'),
        ('#F9E887', '#9D2928', '動植物検疫', 'QUARANTINE'),
    )[i]
    im = Image.new('RGB', (320, 452), paper)
    d = ImageDraw.Draw(im)
    if i==0:
        d.ellipse((35, 114, 285, 364), '#E7EBEA')
        _case(d, 77, 180, 123, 137, '#C7D5D7', NAVY)
        d.ellipse((154, 149, 245, 240), RED)
        _label(d, (155, 158, 245, 229), '?', 80, CREAM, FONT)
    elif i==1:
        d.rectangle((0, 0, 320, 114), ink)
        d.ellipse((57, 139, 263, 345), '#EACBBE', ink, 4)
        for r in (32, 73):
            d.ellipse((160-r, 139, 160+r, 345), outline=ink, width=3)
        for y, r in ((192, 90), (242, 101), (292, 90)):
            d.line((160-r, y, 160+r, y), ink, 3)
        d.polygon([(69, 272), (157, 226), (113, 166), (134, 157), (206, 201),
                   (275, 165), (293, 168), (289, 182), (220, 221), (210, 306),
                   (191, 316), (175, 247), (80, 291)], CREAM, ink, 3)
    elif i==2:
        d.ellipse((29, 121, 287, 369), '#3E9C84')
        d.rounded_rectangle((101, 123, 219, 347), 19, NAVY)
        d.rounded_rectangle((109, 144, 211, 322), 8, CREAM)
        d.ellipse((155, 328, 165, 338), CREAM)
        d.ellipse((124, 172, 196, 244), JADE)
        d.line([(139, 209), (153, 224), (184, 191)], CREAM, 7, 'curve')
        for y in (270, 285, 300):
            d.line((132, y, 188, y), JADE, 4)
    elif i==3:
        for y in range(266):
            d.line((0, y, 320, y), (133-y*113//265, 173-y*140//265, 196-y*140//265))
        d.ellipse((126, 63, 194, 140), NAVY)
        d.polygon([(57, 266), (75, 163), (149, 125), (175, 125), (245, 163),
                   (263, 266)], '#182435')
        d.polygon([(110, 51), (161, 32), (210, 51), (197, 79), (123, 79)], NAVY)
        d.line((125, 75, 196, 75), GOLD, 4)
        _label(d, (22, 186, 298, 255), 'STOP', 103, ink, FONT)
    elif i==4:
        d.rounded_rectangle((119, 134, 201, 245), 41, outline=NAVY, width=13)
        d.polygon([(82, 191), (238, 191), (256, 295), (64, 295)], NAVY)
        d.rectangle((144, 212, 176, 235), '#DAC578')
        d.line((55, 307, 262, 129), RED, 13)
        _label(d, (14, 303, 306, 368), 'NO', 86, ink, FONT)
    elif i==5:
        for y in (0, 353):
            for x in range(-48, 336, 44):
                d.polygon([(x, y), (x+22, y), (x+8, y+21), (x-14, y+21)], ink)
        for x, y, w, h in ((38, 164, 55, 59), (119, 144, 82, 79), (227, 164, 55, 59)):
            _case(d, x, y, w, h, '#FFEE8F', ink)
        _label(d, (13, 241, 307, 326), 'STOP!', 102, RED, FONT)
    elif i==6:
        d.ellipse((58, 120, 262, 325), '#F4D680')
        for x, y, k in ((29, 251, 1), (300, 266, -1), (69, 296, 1)):
            for j in range(3):
                u, v = x+26*j*k, y+21*j
                d.ellipse((u-22, v-14, u+22, v+14), ('#69956E', ink)[j%2])
        d.polygon([(98, 303), (130, 198), (193, 195), (134, 325)], '#336F66')
        d.ellipse((124, 147, 199, 223), '#304B42')
        d.ellipse((163, 164, 178, 179), CREAM)
        d.polygon([(182, 171), (230, 169), (252, 205), (182, 198)], '#DD7B37')
        d.ellipse((121, 207, 167, 269), '#F4F1CA')
        d.line((27, 306, 269, 336), '#7A6042', 9)
    elif i==7:
        d.ellipse((47, 122, 273, 348), CREAM, ink, 12)
        d.ellipse((96, 194, 173, 289), '#E67932')
        d.ellipse((142, 192, 219, 289), '#DF582D')
        d.ellipse((155, 166, 201, 190), JADE)
        d.line((158, 212, 151, 163), '#56432F', 5)
        d.line((81, 159, 239, 315), ink, 13)
    top = 272 if i==3 else 32
    colour = CREAM if i in (1, 3) else ink
    _label(d, (12, top, 308, top+42), jp, 42, colour)
    _label(d, (12, top+50, 308, top+72), en, 22, colour, FONT)
    d.rectangle((0, 384, 320, 452), ink if i!=3 else '#263449')
    _label(d, (12, 396, 308, 434), 'CIQ    関西国際空港', 24, paper if i!=3 else CREAM)
    return im.resize((160, 226), Image.Resampling.LANCZOS)


def _leaflets():
    im = Image.new('RGB', (192, 296), CREAM)
    d = ImageDraw.Draw(im)
    for j in range(4):
        for i in range(4):
            x, y = 48*i, 74*j
            c = (JADE, '#516B89', RED, '#BE8222')[(i+j+j//2)%4]
            d.rectangle((x, y, x+47, y+73), ('#FFF4C8' if j==3 else CREAM), '#BDB8A3')
            d.rectangle((x+1, y+1, x+46, y+18), c)
            _label(d, (x+3, y+2, x+45, y+16), ('税関','CIQ','申告','検疫')[(i+j)%4],
                   11, CREAM)
            d.ellipse((x+13, y+24, x+35, y+46), c)
            for k in range((i+j)%3+3):
                a=pi*k*.4
                u, v=x+24+5*cos(a), y+35+5*sin(a)
                d.ellipse((u-1,v-1,u+1,v+1), CREAM)
            for v in (51,56,61):
                d.line((x+8,y+v,x+39,y+v), c, 1)
    return im


def _projection():
    # Pale linework on a cyan wash, as seen from the lobby. The fixture
    # supplies its own wall illumination via the low-energy media finish.
    im = Image.new('RGB', (864, 486), '#C4E0D7')
    d = ImageDraw.Draw(im)
    pen, paper, grey = '#708C8B', '#DCE8DE', '#9EBEB6'
    d.rectangle((0, 339, 864, 486), '#B9D3CA')
    for x in (39, 234, 430, 626, 821):
        d.line((x, 0, x, 338), '#B0CFC5', 4)
    for x in (9, 345, 684):
        d.rectangle((x, 17, x+180, 33), '#D4E7DE')
    # Officer, traveller and the document held between them.
    d.polygon([(27, 486), (68, 315), (182, 246), (258, 226), (321, 295),
               (389, 486)], grey, pen, 5)
    d.polygon([(180, 143), (274, 118), (293, 157), (313, 181), (295, 186),
               (284, 228), (252, 234), (229, 268), (175, 231)], paper, pen, 5)
    d.polygon([(117, 88), (224, 51), (337, 98), (277, 132), (166, 157)], pen)
    d.line((166, 138, 272, 112), paper, 5)
    d.ellipse((268, 154, 278, 164), pen)
    d.polygon([(154, 261), (221, 286), (265, 248), (287, 318), (223, 302),
               (198, 339)], paper, pen, 4)
    d.ellipse((533, 62, 708, 257), pen)
    d.polygon([(545, 143), (587, 118), (655, 156), (667, 218), (640, 267),
               (571, 247), (545, 203), (525, 196), (544, 177)], paper, pen, 5)
    d.ellipse((563, 158, 573, 168), pen)
    d.arc((545, 181, 596, 223), 34, 104, pen, 4)
    d.polygon([(511, 486), (529, 309), (585, 248), (665, 226), (763, 303),
               (815, 486)], paper, pen, 5)
    d.line([(575, 260), (640, 339), (684, 245)], pen, 5)
    d.polygon([(393, 242), (501, 259), (474, 382), (362, 365)], '#CCDED5', pen, 5)
    for i in range(3):
        d.line((405, 265+i*18, 467, 275+i*18), pen, 4)
    d.polygon([(647, 435), (592, 399), (514, 326), (464, 315), (465, 355),
               (499, 375), (554, 462)], paper, pen, 5)
    d.rectangle((0, 442, 864, 486), grey, pen, 5)
    return im.resize((432, 243), Image.Resampling.LANCZOS)


def signs():
    result = {'service_way_ciq': _entry(), 'service_print_ciq_leaflets': _leaflets(),
              'service_media_ciq': _projection()}
    result.update(('service_print_ciq_'+str(i), _poster(i)) for i in range(8))
    return result
