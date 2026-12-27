"""KIX Lounge Kansai, 3F. Original small-scale artwork for the two buffets.

The green glazed tiles, bronze menu clips, black/green tent cards, dual taps,
two coffee dispensers, portrait soda selector and self-service noodle table:
https://riztrip.com/202607swiss2kixlounge-doha/  (July 2026, IMG_8263/8270/8277/8283/8292)
https://rtwtabizuki.com/airportlounge/33167/
https://www.pointsearch.jp/kix-lounge-kansai-report/
Printed equipment marks use plain type. Selections, switch positions and
dish cards illustrate photographed categories. They do not identify a
specific day's menu, certify ingredients, or reproduce live device screens.
"""
from PIL import Image, ImageDraw
from airside_signs import _title, JAPANESE, LATIN, TYPE

NARROW = TYPE/'Supplemental/Arial Narrow Bold.ttf'
ITALIC = TYPE/'Supplemental/Times New Roman Bold Italic.ttf'
INK = '#222428'
CREAM = '#FAF8ED'
FILTER = Image.Resampling.LANCZOS


def _tiles():
    """A 1.2 m wide bay. Split the grout between edges for adjacent repeats."""
    tile = Image.new('RGB',(432,528),'#A6AB96')
    d = ImageDraw.Draw(tile)
    for j in range(6):
        for i in range(18):
            x,y = i*24,j*88
            t = ((i*11 + j*7 + i*j*3) % 15)-7
            d.rectangle((x+1,y+1,x+22,y+86),fill=(69+t,88+t,74+t))
            d.line((x+2,y+1,x+2,y+86),fill='#828F79',width=2)
            d.line((x+21,y+3,x+21,y+85),fill='#374B40',width=2)
            d.line((x+3,y+2,x+20,y+2),fill='#818770',width=2)
    return tile.resize((144,176),FILTER)


def _cards():
    # 96 x 52 per insert, with a little perimeter for the atlas UV crop.
    names=(('パン','Bread'),('サラダ','Salad'),('フルーツ','Fruit'),('デザート','Dessert'),
           ('温野菜','Vegetables'),('カレー','Curry'),('巻き寿司','Sushi Rolls'),('スープ','Soup'),
           ('紅茶','Black Tea'),('緑茶','Green Tea'),('だし茶漬け','Dashi Chazuke'),('高温注意','Caution  Hot'))
    out=Image.new('RGB',(1152,468))
    d=ImageDraw.Draw(out)
    for n,(j,e) in enumerate(names):
        x,y=n%4*288,n//4*156
        bg=('#262328' if n in (0,2,5,6,7) else '#305B50' if n<8 else
            '#725348' if n in (8,10) else '#748057' if n==9 else CREAM)
        fg=CREAM if n!=11 else '#B4382A'
        d.rectangle((x,y,x+287,y+155),fill=bg)
        _title(d,(x+144,y+52),j,43,fg,JAPANESE,252)
        _title(d,(x+144,y+106),e,31,fg,LATIN,252)
        d.rectangle((x+104,y+134,x+184,y+138),fill='#C1A16A' if n!=11 else fg)
    return out.resize((384,156),FILTER)


def _coffee():
    im=Image.new('RGB',(576,384),'#0E1E2D')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,575,42),fill='#23394B')
    _title(d,(288,21),'COFFEE',25,'#D0E7EC',LATIN)
    for n,name in enumerate(('Coffee','Espresso','Latte','Milk','Iced coffee','Americano','Cappuccino','Hot water')):
        x=78+n%4*140
        y=106+n//4*162
        d.rounded_rectangle((x-64,y-51,x+64,y+95),radius=11,fill='#1B3142')
        if n==4:
            d.polygon([(x-24,y-30),(x+24,y-30),(x+19,y+28),(x-19,y+28)],fill='#ADBECB')
            d.rectangle((x-16,y-9,x+16,y+23),fill='#7E5130')
        else:
            r=22 if n==1 else 29
            d.ellipse((x+6,y-6,x+38,y+19),outline='#E6F2F2',width=6)
            d.rounded_rectangle((x-r,y-10,x+r,y+28),radius=13,fill='#DAE7ED')
            d.ellipse((x-r,y-18,x+r,y-3),fill='#E2F2F3')
            d.ellipse((x-r+4,y-14,x+r-4,y-6),fill=('#895E43','#553928','#DABA92',
                        CREAM,'#825536','#735038','#BC986D','#99C7DD')[n])
            d.ellipse((x-r-8,y+29,x+r+8,y+35),fill='#80AFC8')
        _title(d,(x,y+66),name,24,'#EDF9FF',NARROW,119)
    return im.resize((144,96),FILTER)


def _soft():
    im=Image.new('RGB',(384,576),'#D9E6F1')
    d=ImageDraw.Draw(im)
    _title(d,(192,48),'ドリンクを選択',32,'#37485E',JAPANESE)
    for i,(brand,colour) in enumerate((
        ('Cola','#A42626'),('Zero','#332D34'),('Water','#245FAD'),
        ('Tea','#836542'),('Green','#277044'),('Milk','#A26A51'),
        ('Ginger','#235343'),('Lemon','#51848B'),('Orange','#E98524'))):
        x,y=76+(i%3)*116,139+(i//3)*130
        d.ellipse((x-50,y-50,x+50,y+50),fill=colour)
        _title(d,(x,y),brand,27,CREAM,NARROW,89)
    d.line((42,484,342,484),fill='#AEC2D5',width=3)
    d.ellipse((44,504,91,551),fill='#315D8C')
    d.line(((75,518),(62,528),(75,538)),fill=CREAM,width=4)
    return im.resize((96,144),FILTER)


def _taps():
    im=Image.new('RGB',(864,150))
    d=ImageDraw.Draw(im)
    for i,(name,background,fg,font) in enumerate((
            ('Asahi','#C9C6BF','#1B1C20',ITALIC),
            ('YEBISU','#C8A65D','#322721',NARROW),
            ('SUNTORY','#17242E','#8BC4E1',LATIN))):
        x=i*288
        d.rectangle((x,0,x+287,149),fill=background)
        d.line((x+49,33,x+239,33),fill=fg,width=2)
        _title(d,(x+144,78),name,69,fg,font,251)
        d.line((x+49,120,x+239,120),fill=fg,width=2)
    return im.resize((288,50),FILTER)


def _cups():
    # Two cardboard standees on opposing ends of the noodle display.
    im=Image.new('RGB',(528,336),'#F8F4E7')
    d=ImageDraw.Draw(im)
    for i,colour in enumerate(('#BE322B','#22588A')):
        x=i*264
        for y in (18,287):
            for k in range(15):
                d.rectangle((x+16+16*k,y,x+23+16*k,y+32),fill='#CFAC62')
        _title(d,(x+132,111),'CUP',86,'#B53928' if i else colour,LATIN,223)
        _title(d,(x+132,181),'NOODLE' if not i else 'SEAFOOD',55,colour,NARROW,221)
        _title(d,(x+132,244),'カップヌードル' if not i else 'シーフード',29,colour,JAPANESE,220)
    return im.resize((176,112),FILTER)


def signs():
    return {'lounge_panel_buffet_tile':_tiles(),
            'lounge_print_buffet_menu':_cards(),
            'lounge_lcd_buffet_coffee':_coffee(),
            'lounge_lcd_buffet_soda':_soft(),
            'lounge_panel_buffet_taps':_taps(),
            'lounge_print_buffet_cup':_cups()}
