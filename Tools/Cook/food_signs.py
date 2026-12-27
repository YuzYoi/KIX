"""T1 public 2F artwork, 13 August 2026. Original type and illustrations.

551 HORAI's counter opens to the check-in side of the north entrance.
See https://www.551horai.co.jp/shop/list/53/ and photo 1 in
https://www.favy.jp/topics/34734 . The case and its fascia are part of
domestic_checkin. Menu illustrations represent product families only.
The black service panels, white tray-return text, arrows and wash stations
follow photos 4, 6, 10 in the same article and IMG_7665, IMG_7669 at
https://saitoshika-west.com/blog-entry-8334.html . Position, type sizes
and symbols are fitted. Do not use opening-day notices or old prices.
"""
from math import cos, pi, sin
from PIL import Image, ImageDraw
from canyon_signs import ROOT, FONT, JA, JA_BOOK, font, legend

BOLD = ROOT/'Supplemental/Arial Black.ttf'
SERIF = ROOT/'Supplemental/Times New Roman Bold.ttf'
IVORY = '#FFF9EB'
DARK = '#1C191B'
RICE = '#FAEFD3'
RED = '#AB1814'


def _ink(im, bounds, s, face, colour, thickness=0):
    """Fit ink, including small serifs, inside a measured letter block."""
    l,t,r,b = bounds
    mask = Image.new('L', (1800,240))
    ImageDraw.Draw(mask).text((15,10), s, font=font(face,160), fill=255,
                              stroke_width=thickness)
    mask = mask.crop(mask.getbbox()).resize((r-l,b-t), Image.Resampling.LANCZOS)
    im.paste(colour, bounds, mask)


def _horai():
    fascia = Image.new('RGB',(182,128),RED)
    _ink(fascia,(33,7,149,69),'551',BOLD,IVORY)
    _ink(fascia,(12,75,170,104),'HORAI',SERIF,IVORY,3)
    legend(ImageDraw.Draw(fascia),(6,108,176,120),'ENJOY THE REAL TASTE OF GOOD EATING.',
           9,IVORY,FONT,'center')
    menu = Image.new('RGB',(960,168),'#FFFDF6')
    d = ImageDraw.Draw(menu)
    # The four lit cards have individual bowls and a ruled caption baseline.
    for j,(ja,en) in enumerate((('豚まん','PORK BUNS'), ('焼売','SHUMAI'),
                                ('エビ焼売','SHRIMP SHUMAI'),('餃子','GYOZA'))):
        u = j*240
        if j:
            d.line((u,4,u,164),'#A38E79',2)
        d.ellipse((u+15,6,u+225,110),'#533733')
        d.ellipse((u+17,6,u+223,104),'#AD6D43')
        d.ellipse((u+24,9,u+216,98),'#EBC38D')
        d.ellipse((u+29,11,u+211,93),'#573F2B')
        for i in range(7):
            a = i*pi/3
            x = u+120+(62*cos(a) if i<6 else 0)
            y = 51+(26*sin(a) if i<6 else 0)
            r = 23 if not j else 19
            d.ellipse((x-r,y-10,x+r,y+21),'#774732')
            d.ellipse((x-r,y-16,x+r,y+18),'#C3905E')
            d.ellipse((x-r+1,y-18,x+r-1,y+12),RICE)
            if not j:
                for k in range(8):
                    angle = pi*k/4
                    d.line((x,y-8,x+15*cos(angle),y-7+9*sin(angle)),'#E6C697',2)
                d.ellipse((x-5,y-11,x+5,y-5),'#FFFDF1')
            elif j in (1,2):
                d.ellipse((x-13,y-13,x+13,y+6),'#C68456' if j==1 else '#E58663')
                d.ellipse((x-6,y-11,x+3,y-3),'#804837' if j==1 else '#FADEB6')
            else:
                d.arc((x-17,y-15,x+16,y+10),175,343,'#A35F29',5)
                for v in range(-9,12,5):
                    d.line((x+v,y-11,x+v+2,y+4),'#D19D65',2)
        legend(d,(u+8,110,u+232,139),ja,28,RED,JA,'center')
        legend(d,(u+8,140,u+232,162),en,18,'#463534',FONT,'center')
    return {'food_lit_horai':fascia, 'food_lcd_horai':menu.resize(
        (480,84),Image.Resampling.LANCZOS)}


def _board(w,h,bg):
    im=Image.new('RGB',(w,h),bg)
    return im,ImageDraw.Draw(im)


def _text(d,box,s,size,colour=IVORY,face=JA):
    legend(d,box,s,size,colour,face,'center')


def _arrow(d,x,y,r,s,fg):
    d.line((x-r*s,y,x+r*s,y),fg,5)
    d.line((x+s*r*.15,y-r*.74,x+s*r,y,x+s*r*.15,y+r*.74),fg,5,joint='curve')


def _wc(d,x,c):
    d.rounded_rectangle((x,6,x+51,56),4,c)
    for dx in (13,38):
        d.ellipse((x+dx-4,10,x+dx+4,18),DARK)
        d.line((x+dx,21,x+dx,37),DARK,8)
        for s in (-1,1):
            d.line((x+dx+s*3,36,x+dx+s*3,51),DARK,3)
            d.line((x+dx+s*4,22,x+dx+s*8,34),DARK,3)
    d.polygon(((x+34,22),(x+42,22),(x+47,39),(x+29,39)),DARK)
    d.line((x+26,11,x+26,50),DARK,2)


def _signs():
    art={}
    aqua='#C2F2F6'
    for direction,key in ((1,'right'),(-1,'left'),(0,'facilities')):
        im,d=_board(294,62,DARK)
        u=125 if direction>0 else 166 if direction<0 else 147
        x=u-83
        d.rounded_rectangle((x,6,x+51,56),4,aqua)
        d.arc((x+6,24,x+34,51),355,266,DARK,4)
        d.ellipse((x+15,10,x+23,18),DARK)
        d.line((x+19,20,x+22,34,x+36,34,x+43,45,x+47,44),DARK,4,joint='curve')
        d.line((x+20,26,x+33,26),DARK,3)
        x=u-25
        d.rounded_rectangle((x,6,x+51,56),4,aqua)
        d.ellipse((x+10,25,x+18,33),DARK)
        d.line((x+11,37,x+30,37,x+30,45),DARK,6)
        d.ellipse((x+31,8,x+39,16),DARK)
        d.line((x+34,19,x+38,30,x+38,49),DARK,7)
        d.line((x+33,20,x+25,30),DARK,4)
        _wc(d,u+33,aqua)
        if direction:
            _arrow(d,u+111*direction,31,17,direction,aqua)
        art['way_'+key]=im
    def icons(d,x,y,s,vertical=False):
        for i in (0,1):
            a=x if vertical else x+54*i*s
            b=y+54*i*s if vertical else y
            def box(p):
                return tuple((a+v*s if j%2==0 else b+v*s) for j,v in enumerate(p))
            d.rounded_rectangle(box((0,0,48,48)),4,outline=IVORY,width=max(1,round(1.3*s)))
            d.line(box((14,15,14,10,30,10,30,16,23,16,23,21)),IVORY,round(3*s),joint='curve')
            d.ellipse(box((22,22,24,25)),IVORY)
            if i==0:
                d.line(box((10,23,13,39,28,39,31,24)),IVORY,round(2.5*s))
                d.line(box((13,29,29,29)),IVORY,round(1.6*s))
            else:
                d.line(box((7,32,23,35,36,29)),IVORY,round(4*s))
                d.line(box((8,27,21,30)),IVORY,round(3*s))
    for s,key in ((-1,'water_l'),(1,'water_r')):
        im,d=_board(56,132,DARK)
        icons(d,6,6,.91,True)
        _arrow(d,28,115,13,s,IVORY)
        art['way_'+key]=im
    im,d=_board(140,228,DARK)
    icons(d,5,6,1.26)
    for i,(ja,en) in enumerate((('飲料水','Drinking water'),('手洗い','Hand washing'))):
        _text(d,(i*67+3,69,i*67+68,81),ja,12)
        _text(d,(i*67+3,83,i*67+68,91),en,8,IVORY,FONT)
    d.line((4,98,136,98),'#997551',2)
    for i,(ja,en) in enumerate((('お食事の前に','Before eating'),('手を洗いましょう','Please wash your hands'),
                                ('食器は各店舗へ','Return trays to each shop'),('分別にご協力ください','Please sort your waste'))):
        y=105+i*30
        _text(d,(4,y,136,y+13),ja,12)
        _text(d,(4,y+14,136,y+24),en,10,'#E2CDA8',FONT)
    art['panel_water']=im
    for key,bg,fg in (('return',IVORY,DARK),('return_dark',DARK,IVORY)):
        im,d=_board(143,42,bg)
        _text(d,(2,3,140,38),'返却口  RETURN',19,fg)
        art['panel_'+key]=im
    im,d=_board(176,49,'#762324')
    _text(d,(3,3,171,45),'O R D E R',35,IVORY,BOLD)
    for x in range(7,175,9):
        for y in (3,45):
            d.ellipse((x-1,y-1,x+1,y+1),'#FFE182')
    art['lit_order']=im
    im,d=_board(370,34,DARK)
    for i,t in enumerate(('燃えるごみ','プラスチック','ペットボトル','缶・びん')):
        _text(d,(i*92+3,3,i*92+90,31),t,13)
    art['panel_sort']=im
    im,d=_board(392,113,'#F4EBD9')
    for j,(text,face,sz) in enumerate((('お食事後の食器は各店舗へお戻しください',JA,17),
                                       ('Please return trays to the shop where you ordered.',FONT,14),
                                       ('ごみの分別にご協力をお願いいたします',JA_BOOK,15))):
        _text(d,(8,10+33*j,384,37+33*j),text,sz,DARK,face)
    art['panel_trays']=im
    im,d=_board(107,61,'#F7EFD7')
    d.rectangle((0,0,106,11),'#433732')
    _text(d,(4,1,102,10),'Tasty Street',10,IVORY,SERIF)
    _text(d,(2,15,105,32),'食器は各店舗へ',12,DARK)
    _text(d,(3,34,104,46),'Please return your tray',9,DARK,FONT)
    d.rectangle((0,52,106,58),'#DCA74E')
    art['film_table']=im
    im,d=_board(91,52,'#183039')
    _text(d,(5,4,86,26),'お会計',14)
    _text(d,(3,28,88,46),'PAYMENT',13,'#7FDCD0',FONT)
    art['monitor_till']=im
    # The Takomasa rail is visible in the two menu close-ups at
    # https://jayandmegstory.com/osaka-kix-terminal1-restaurants/
    # Keep their order and grain. Omit the historical prices and servings.
    labels=(('レモンチューハイ','Lemon','Chuhai'),('ハイボール','Highball',''),
            ('生ビール','Draft','Beer'),('ビールセット','Beer','Set'),
            ('どて焼','Beef','Stew'),('明石焼','Akashi','yaki'),
            ('ねぎポン酢味','Onion','Ponzu'),('ねぎ味','Green','Onion'),
            ('しょう油味','Soy','Sauce'),('ソース味','Sauce',''))
    for i,(t,en,tail) in enumerate(labels):
        im,d=_board(40,118,('#E3B47A','#E5BC83','#E0AC71')[i%3])
        for u in (3,8+i%4,15,32,36):
            d.line((u,1,u+1,116),'#DBA76E',1)
        h=min(24,78//len(t))
        for j,c in enumerate(t):
            if c=='ー':
                d.line((20,j*h+6,20,j*h+h+1),DARK,2)
            else:
                _text(d,(2,j*h+4,38,j*h+h+3),c,h-1,DARK)
        _text(d,(1,84,39,96),en,10,DARK,FONT)
        if tail:
            _text(d,(1,97,39,108),tail,10,DARK,FONT)
        d.line((5,112,35,112),'#8C5029',1)
        art['print_tag'+str(i)]=im
    im,d=_board(42,78,'#CE2820')
    for j,t in enumerate('たこ昌'):
        _text(d,(2,25*j+2,39,25*j+26),t,24)
    art['film_lantern']=im
    im,d=_board(56,56,'#E6D9BB')
    d.ellipse((4,3,52,52),RED)
    _text(d,(12,9,45,46),'食',32)
    art['film_kanku']=im
    im,d=_board(52,526,'#A48A6B')
    for j in range(13):
        y=j*40+4
        for x in (2,26,50):
            for r in (4,9,14,19):
                d.arc((x-r,y+13-r,x+r,y+13+r),180,360,'#E4C891',2)
        d.line((1,y+14,50,y+14),'#E4C891',2)
        for x in (2,26,50):
            for a,b in ((0,24),(0,-24),(24,0),(-24,0)):
                d.line((x,y+25,x+a,y+25+b),'#E4C891',1)
    art['panel_braid']=im
    return art


def _woodcut(right):
    # Two original portraits in the narrow cream TENDON / TEMPURA frames.
    # The pair shares a pier, with the figure looking around its corner.
    im,d=_board(256,560,'#EAD7AD' if right else '#F5DCC3')
    ink='#25202A'
    lining='#E3B575'
    cloth='#495961' if right else '#763D44'
    d.rectangle((3,50,252,508),outline='#55382E',width=2)
    for j in range(18):
        d.arc((-173,j*18-10,273,j*18+327),218,329,'#DFBE92',1)
    d.ellipse((49,96,217,237),ink)
    d.ellipse((52,80,132,169),ink)
    d.ellipse((121,119,237,217),ink)
    for y in (120,129):
        d.line((20,y+6,177,y-18), '#B45835',5)
        d.ellipse((14,y+1,25,y+14),'#BB6145')
    d.polygon(((57,186),(95,152),(154,166),(181,203),(156,251),(182,321),
               (104,327),(105,283),(84,285),(58,266),(54,243),(41,237),(53,217)),'#FFF1D6')
    d.line((97,206,82,201,67,208),ink,2)
    d.line((101,222,83,228,73,225),ink,2)
    d.line((84,250,75,255,66,251),'#A75041',4)
    d.polygon(((15,508),(19,395),(43,348),(93,301),(123,333),(184,275),(226,335),(252,508)),cloth)
    d.line((82,314,172,467,229,506),lining,14)
    d.line((194,290,122,367,63,501),IVORY,11)
    for j in range(6):
        for k in range(3):
            x=46+j*30
            y=407+k*36-j%2*8
            for i in range(5):
                a=i*2*pi/5
                px=x+5*cos(a)
                py=y+5*sin(a)
                d.ellipse((px-3,py-3,px+3,py+3),lining)
    if right:
        im=im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        d=ImageDraw.Draw(im)
    _text(d,(7,7,249,42),'TENDON' if right else '天丼',33,ink,SERIF if right else JA)
    _text(d,(7,515,249,552),'TEMPURA' if right else '天ぷら',32,ink,SERIF if right else JA)
    return im.resize((114,250),Image.Resampling.LANCZOS)


def signs():
    import food_brands
    import food_north_signs
    data=_horai()
    data.update({'food_'+k:v for k,v in _signs().items()})
    data['food_film_beauty_tempura']=_woodcut(False)
    data['food_film_beauty_tendon']=_woodcut(True)
    data.update(food_brands.signs())
    # Strip of illustrated bowls on the Genki counter, kept matte.
    im,d=_board(472,86,'#281F1B')
    for i in range(5):
        card=data['food_lcd_beef'+('_b' if i%2 else '')]
        # The illustrated plate is below the name strip in the menu.
        im.paste(card.crop((45,27,193,132)).resize((91,74),Image.Resampling.LANCZOS),
                 (3+94*i,6))
    data['food_panel_beef']=im
    data.update(food_north_signs.signs())
    return data
