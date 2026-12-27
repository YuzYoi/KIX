"""3F KIX arrival retail lettering. See ingress_shop.py for scene references.

Photo of the curved grey cornice, blue KIX lettering and cashier:
https://www.kixdutyfree.jp/en/kansai_airport_terminal_info.html#index_id17
https://pattayalife.net/archives/73027
Stock colour studies, display posters, POS and shelf labels are original
illustrations. Brand names follow the public product lists and photographs.
https://www.kansai-airport.or.jp/shop/s113
https://www.kansai-airport.or.jp/shop/s170
No offer, price, customer information or transaction is represented.
"""
from math import cos, pi, sin
from pathlib import Path
import sys
from xml.etree import ElementTree as ET

import fitz
from PIL import Image, ImageDraw, ImageFilter

from airside_signs import _title, JAPANESE, LATIN, THIN, TYPE

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
try:
    from ingress_shop import STOCK
finally:
    sys.path.pop(0)

SERIF = TYPE/'Supplemental/Baskerville.ttc'
CONDENSED = TYPE/'Supplemental/Arial Narrow Bold.ttf'
SANS = TYPE/'Supplemental/Futura.ttc'
WHITE = '#FCF7EA'
GOLD = '#DEC084'
INK = '#23222A'
FILTER = Image.Resampling.LANCZOS


def _identity():
    # The same 474:100 vector as the main shop. The arrival face is blue,
    # with white light spilling from the rear of the individual characters.
    source = Path(__file__).resolve().parents[2]/'Assets/Source/KIXDutyFree.svg'
    root = ET.fromstring(source.read_bytes())
    root.set('width','1422')
    root.set('height','300')
    for p in list(root.iter('{http://www.w3.org/2000/svg}path'))[4:]:
        p.set('fill','#133FA1')
    with fitz.open('svg',ET.tostring(root)) as doc:
        pix = doc[0].get_pixmap(alpha=True)
        return Image.frombytes('RGBa',(pix.width,pix.height),pix.samples).convert('RGBA')


def _fascia(mark):
    # Diffuse wall-wash falloff over a single arc sector. Repeat only this
    # physical pool. The host treats it as a painted panel, not an LCD.
    tile = Image.new('RGB',(192,128))
    px = tile.load()
    for y in range(tile.height):
        v = (y+.5)/tile.height
        for x in range(tile.width):
            u = (x+.5)/tile.width-.5
            r = u/(.089+.202*v)
            wash = (1+r*r+((v-.26)/.392)**2)**-1.76
            d = int(83+20*v+136*wash)
            px[x,y] = (d+3,d+1,d-1-int(13*wash))
    logo = Image.new('RGB',(576,128),'#5B5B5A')
    fg = mark.resize((410,86),FILTER)
    mask = Image.new('L',logo.size)
    mask.paste(fg.getchannel('A'),(83,21))
    for radius,gain in ((11,2.7),(3,2.0),(1.4,1.6)):
        glow = mask.filter(ImageFilter.GaussianBlur(radius))
        logo.paste('#E4F5FF',mask=glow.point(lambda v:min(255,int(v*gain))))
    logo.paste(fg,(83,21),fg)
    return logo,tile


def _header(i):
    label,colour,_,_ = STOCK[i]
    tile = Image.new('RGB',(576,132),'#'+colour)
    d = ImageDraw.Draw(tile)
    face = SERIF if i in (0,1,2,3,4,7,11,12,13,15) else SANS if i in (5,8,9) else LATIN
    _title(d,(288,66),label,82,WHITE,face,504)
    return tile.resize((192,44),FILTER)


def _carton(i):
    label,_,body,ink = STOCK[i]
    tile = Image.new('RGB',(204,300),'#'+body)
    d = ImageDraw.Draw(tile)
    tone = '#'+ink
    if i in (8,9,10):
        # Restrained horizontal carton bands behind the tobacco showcase.
        d.rectangle((10,14,194,281),outline=tone,width=2)
        for n in range(4):
            d.line((10,220+n*13,194,160+n*13),fill=tone,width=4)
        _title(d,(102,94),label,35,tone,LATIN,167)
    elif i>=12:
        d.rectangle((9,9,194,290),outline=tone,width=4)
        d.rectangle((16,16,187,283),outline=tone,width=1)
        _title(d,(102,76),label,41,tone,SERIF,155)
        for j in range(3):
            x,y = ((76,165),(128,164),(103,204))[j]
            d.ellipse((x-31,y-31,x+31,y+31),fill='#673D28',outline=tone,width=3)
            d.arc((x-21,y-20,x+21,y+23),201,326,fill='#CD9861',width=6)
        d.line((63,254,141,254),fill=tone,width=3)
    else:
        d.rectangle((11,10,192,289),outline=tone,width=3)
        for y in (23,266):
            d.line((20,y,182,y),fill=tone,width=3)
        # Small foil medallion and stripes wrap the bottle case.
        for r in (20,26):
            d.ellipse((102-r,81-r,102+r,81+r),outline=tone,width=3)
        for n in range(8):
            a = n*pi/4
            d.line((102+9*cos(a),81+9*sin(a),102+14*cos(a),81+14*sin(a)),fill=tone,width=3)
        _title(d,(102,146),label,37,tone,SERIF if i!=5 else CONDENSED,166)
        for y,r in ((190,48),(203,40),(227,23)):
            d.line((102-r,y,102+r,y),fill=tone,width=3)
    return tile.resize((68,100),FILTER)


def _poster(i):
    """Printed endcaps below the lightbox headers."""
    bg = ('#392D27','#29333C','#E5E7E6','#253854')[i]
    tint = (GOLD,'#ACD9DE','#516373','#B2E4FA')[i]
    tile = Image.new('RGB',(426,564),bg)
    d = ImageDraw.Draw(tile)
    d.rectangle((15,15,410,548),outline=tint,width=2)
    if i<2:
        _title(d,(213,85),('WHISKY','CHAMPAGNE')[i],52,tint,SERIF,367)
        for j in range(7):
            r = 104+j*9
            d.arc((213-r,307-r,213+r,307+r),151,388,fill=tint,width=2)
        glass = '#352622' if i==0 else '#132B24'
        d.polygon(((146,451),(146,297),(188,246),(188,183),(238,183),
                   (238,246),(280,297),(280,451)),fill=glass,outline=tint,width=4)
        d.rectangle((184,170,242,204),fill=tint)
        d.rectangle((158,310,268,410),fill='#EFDEBD')
        d.ellipse((190,323,236,369),outline='#866844',width=4)
        d.line((175,389,251,389),fill='#866844',width=6)
    else:
        _title(d,(213,90),('TOBACCO','MEVIUS')[i-2],50,tint,THIN,374)
        for j in range(21):
            a = j*4
            d.line(((24,244+a),(198,362-a),(403,248-a)),fill=tint,width=2)
        for j in range(2):
            x = 92+105*j
            y = 284-29*j
            d.rectangle((x,y,x+112,y+171),fill='#F8F5EE',outline='#90979D',width=3)
            d.rectangle((x+8,y+83,x+104,y+125),fill='#3B5982' if i==3 else '#76808F')
    _title(d,(213,510),'KIX DUTY FREE',24,tint,THIN,228)
    return tile.resize((142,188),FILTER)


def _sheet(count,cols,tile):
    pieces = [tile(i) for i in range(count)]
    w,h = pieces[0].size
    out = Image.new('RGB',(cols*w,h*(count//cols)))
    for i,part in enumerate(pieces):
        out.paste(part,(w*(i%cols),h*(i//cols)))
    return out


def _cashier():
    tile = Image.new('RGB',(672,168),'#805335')
    _title(ImageDraw.Draw(tile),(336,84),'Cashier',134,WHITE,THIN,610)
    return tile.resize((224,56),FILTER)


def _portrait():
    # A quiet category slide in place of the dated red tobacco advert.
    tile = Image.new('RGB',(450,804),'#98253D')
    d = ImageDraw.Draw(tile)
    _title(d,(225,351),'TOBACCO',64,WHITE,SERIF,369)
    _title(d,(225,414),'たばこ',28,WHITE,JAPANESE,230)
    d.rectangle((0,730,450,804),fill='#DDDEDC')
    _title(d,(225,765),'KIX DUTY FREE',29,INK,LATIN,318)
    return tile.resize((150,268),FILTER)


def _showcase():
    # An illustrated distillery on the landscape-format screen of the end cap.
    tile = Image.new('RGB',(576,270),'#ABC2D0')
    d = ImageDraw.Draw(tile)
    d.polygon(((0,108),(87,61),(221,164),(465,65),(576,146),(576,240),(0,240)),
              fill='#7190A4')
    d.polygon(((0,145),(133,113),(209,145),(418,92),(576,150),(576,248),(0,248)),
              fill='#597785')
    d.rectangle((0,174,576,270),fill='#D5C6A2')
    for a,b in ((71,106),(246,131),(378,111)):
        d.rectangle((a,b,a+139,196),fill='#EBEBE3')
        d.polygon(((a-5,b),(a+32,b-36),(a+115,b-36),(a+144,b)),fill='#39444E')
        for i in range(5):
            x = a+13+i*25
            d.rectangle((x,b+13,x+11,b+41),fill='#3B4955')
    d.rectangle((157,214,419,249),fill='#2A3E57')
    _title(d,(288,231),'Ballantine’s',36,WHITE,SERIF,241)
    return tile.resize((192,90),FILTER)


def _pos(mark):
    tile = Image.new('RGB',(504,288),'#F0F2F4')
    mark = mark.resize((338,71),FILTER)
    tile.paste(mark,(83,91),mark)
    _title(ImageDraw.Draw(tile),(252,211),'Arrival Shop',32,'#29417C',THIN,300)
    return tile.resize((168,96),FILTER)


def signs():
    mark = _identity()
    logo,wash = _fascia(mark)
    return {
        'ingress_lit_shop_logo':logo,
        'ingress_panel_shop_wash':wash,
        'ingress_lit_shop_cashier':_cashier(),
        'ingress_lit_shop_headers':_sheet(16,4,_header),
        'ingress_print_shop_cartons':_sheet(16,4,_carton),
        'ingress_print_shop_end':_sheet(4,2,_poster),
        'ingress_lcd_shop_portrait':_portrait(),
        'ingress_lcd_shop_malt':_showcase(),
        'ingress_lcd_shop_pos':_pos(mark),
    }
