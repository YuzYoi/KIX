"""Small, locally typeset vehicle markings. No scripts, plates or photo crops.

KIX/KATE T1 & T2 stop maps and the two actual vehicles photographed from
the boarding kerb: https://www.kate.co.jp/kix_busstop/
https://www.kate.co.jp/kix_busstop/img/img_kix02.jpg
https://www.kate.co.jp/timetable/detail/WK
https://www.narakotsu.co.jp/language/en/limousine/kix-nara.php
Airport roof cap, private hire door paint and the green UD badge:
https://www.nihon-kotsu-taxi.jp/news/250711/
https://www.nihon-kotsu-taxi.jp/news/231219/
Gold heart on the Hiace front doors, in the operator's airport fleet:
https://www.mk-group.co.jp/assets/area/img/carmodel/hiace_1.jpg
Nankai Citaro G, three doors and rear caution line:
https://www.aviationwire.jp/archives/117961 (frames 0478, 0376 and 0387).
T1 white matrix shown on a Citaro G with the wheelchair symbol at right:
https://roote.ekispert.net/en/info/access-from-kansai-international-airport
T2 side display, bus pictogram and lettering at the Aeroplaza platform:
https://kaigai-note.com/kansai-airport-terminal2/
The T2 front uses the T1 typographic arrangement with the destination changed.
The route displays are representative of the services, not timetable or
individual vehicle claims. Only the dot matrices get a screen finish. The
roof sign is shown in its daytime state and the rest are paint or vinyl.
"""
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFont

_FONTS=Path('/System/Library/Fonts')
_JP=next(_FONTS.glob('*角* W6.ttc'))
_BOLD=_FONTS/'Supplemental/Arial Bold.ttf'
_ITALIC=_FONTS/'Supplemental/Arial Bold Italic.ttf'
_BLACK=_FONTS/'Supplemental/Arial Black.ttf'
_NARROW=_FONTS/'Supplemental/Arial Narrow Bold.ttf'
_WHITE='#f3f5ed'
_DARK='#20282d'
_BLUE='#3b5690'


def _text(im,bounds,text,ink,face=_BOLD):
    """Fit the printed cap height and length separately, including italics."""
    x,y,w,h=bounds
    font=ImageFont.truetype(str(face),112)
    left,top,right,bottom=font.getbbox(text)
    alpha=Image.new('L',(right-left,bottom-top))
    ImageDraw.Draw(alpha).text((-left,-top),text,font=font,fill=255)
    im.paste(ink,(x,y,x+w,y+h),alpha.resize((w,h),Image.Resampling.LANCZOS))


def _access(d,x,y):
    d.rounded_rectangle((x,y,x+113,y+113),8,'#14559d')
    d.ellipse((x+36,y+10,x+55,y+29),_WHITE)
    d.arc((x+21,y+43,x+74,y+98),24,247,_WHITE,7)
    d.line([(x+45,y+32),(x+49,y+61),(x+74,y+61),
            (x+87,y+89),(x+98,y+85)],_WHITE,8,joint='curve')
    d.line((x+45,y+45,x+70,y+45),_WHITE,7)


def _diodes(im):
    # Low contrast between diode centres holds up when this small face
    # collapses into a handful of pixels at the second-floor rail.
    mask=Image.new('L',im.size,255)
    d=ImageDraw.Draw(mask)
    for x in range(0,im.width,6):d.line((x,0,x,im.height),146)
    for y in range(0,im.height,6):d.line((0,y,im.width,y),139)
    im=ImageChops.multiply(im,mask.convert('RGB'))
    return im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)


def _matrix(ja,en):
    im=Image.new('RGB',(768,160),'#121819')
    col='#f8a449'
    _text(im,(92,15,584,80),ja,col,_JP)
    _text(im,(149,106,470,35),en,col,_NARROW)
    return _diodes(im)


def _terminal(n):
    im=Image.new('RGB',(768,160),'#121819')
    d=ImageDraw.Draw(im)
    d.rectangle((15,14,144,144),_WHITE)
    _text(im,(23,27,112,104),'T'+str(n),_DARK,_NARROW)
    _text(im,(167,17,435,82),f'第{n}ターミナル',_WHITE,_JP)
    _text(im,(179,112,415,28),f'Shuttle : For Terminal {n}',_WHITE,_NARROW)
    _access(d,632,23)
    return _diodes(im)


def _shuttle_side():
    im=Image.new('RGB',(768,160),'#15181f')
    d=ImageDraw.Draw(im)
    ink='#eee7f1'
    _text(im,(163,6,454,32),'第2ターミナル行き',ink,_JP)
    d.ellipse((90,44,218,120),outline=ink,width=5)
    _text(im,(123,58,65,48),'T2',ink,_NARROW)
    d.line((220,80,267,80,253,69,267,80,253,91),ink,5)
    d.rounded_rectangle((282,43,665,110),10,outline=ink,width=5)
    for x in (353,587):d.ellipse((x-11,99,x+11,121),_DARK,ink,4)
    _text(im,(335,52,279,22),'無料連絡バス',ink,_JP)
    _text(im,(340,80,272,18),'Free Shuttle Bus',ink)
    _text(im,(133,125,501,30),'Terminal 2 (Free)',ink,_NARROW)
    return _diodes(im)


def signs():
    art={}
    def stock(tag,w,h,bg):
        im=Image.new('RGB',(w,h),bg)
        art['cars_'+tag]=im
        return im,ImageDraw.Draw(im)

    im,d=stock('panel_airport',576,120,'#243c76')
    # The little climbing aircraft is resolved in the operator photograph.
    d.polygon([(14,74),(36,68),(67,72),(110,53),(51,24),(71,18),
               (144,41),(165,34),(184,37),(184,42),(93,83),(43,93)],_WHITE)
    _text(im,(190,25,368,69),'AIRPORT',_WHITE,_ITALIC)
    im,d=stock('film_hire',510,46,'#17212b')
    _text(im,(10,6,490,34),'NIHON KOTSU GROUP','#c8ae77',_NARROW)
    im,d=stock('film_mk',168,168,'#171c23')
    gold='#cbac67'
    d.rectangle((8,8,159,159),outline=gold,width=5)
    d.arc((12,16,86,91),150,330,gold,5)
    d.arc((82,16,156,91),210,390,gold,5)
    d.line([(17,71),(84,151),(151,71)],gold,5,joint='curve')
    _text(im,(42,45,85,42),'MK',gold,_BLACK)
    im,d=stock('film_ud',160,160,'#32a258')
    d.ellipse((68,19,99,50),_WHITE)
    d.line([(90,49),(98,86),(54,86),(44,120),(25,120)],_WHITE,13,joint='curve')
    d.arc((61,59,139,136),263,480,_WHITE,11)

    # The small passenger-side vacant LED unit in the stand 5 queue.
    # https://taxiboard.jp/core/kanku.html
    # https://www.webcartop.jp/2017/06/123929/
    # https://sakamotojidousha.jp/9504/
    board=Image.new('RGB',(240,112),'#190f12')
    _text(board,(22,12,196,88),'空車','#ff4032',_JP)
    art['cars_lcd_vacant']=_diodes(board)

    im,d=stock('film_nankai',540,100,'#eceeea')
    d.polygon([(8,63),(57,6),(53,43),(35,95)],'#df4424')
    d.polygon([(58,44),(62,7),(103,66),(69,95)],'#f5ad19')
    _text(im,(121,11,406,78),'NANKAI','#28282a',_ITALIC)
    im,d=stock('film_articulated',792,72,_DARK)
    _text(im,(14,9,764,54),'ARTICULATED BUS',_WHITE,_BLACK)
    im,d=stock('film_longbus',828,120,_DARK)
    d.line([(14,32),(75,32),(44,88),(14,32)],'#f2bb48',7,joint='curve')
    _text(im,(96,24,710,72),'全長18.12m 追い越し注意！','#edb13b',_JP)
    im,d=stock('film_doorway',224,128,_WHITE)
    _text(im,(16,11,192,45),'出 入 口',_DARK,_JP)
    _text(im,(19,64,187,22),'DOOR WAY',_DARK)
    _text(im,(62,94,100,26),'出入口',_DARK,_JP)
    art['cars_lcd_terminal1']=_terminal(1)
    art['cars_lcd_terminal2']=_terminal(2)
    art['cars_lcd_shuttle2']=_shuttle_side()

    # The T1 enamel row remains in the station atlas. This is the longer
    # unadorned inscription seen on the T2 photograph, beside the arrow.
    im,d=stock('film_limousine',1240,124,_BLUE)
    _text(im,(22,14,1196,96),'AIRPORT LIMOUSINE',_WHITE,_NARROW)
    im,d=stock('film_operator',480,80,_BLUE)
    _text(im,(8,10,464,60),'関西空港交通',_WHITE,_JP)
    im,d=stock('film_kate',168,172,_BLUE)
    d.polygon([(17,79),(25,59),(45,42),(84,22),(140,7),(148,12),
               (129,43),(121,65),(124,79),(140,103),(147,123),
               (129,126),(72,114),(36,97)],_WHITE)
    _text(im,(13,135,142,27),'KATE',_WHITE,_BLACK)
    for key in art:
        if key.startswith('cars_lcd_'):continue
        im=art[key]
        art[key]=im.resize((im.width//2,im.height//2),Image.Resampling.LANCZOS)
    for key,ja,en in (('osaka','大阪駅前','OSAKA STATION'),
                      ('kyoto','京都駅八条口','KYOTO STATION'),
                      ('nara','ＪＲ奈良駅','JR NARA STATION'),
                      ('wakayama','ＪＲ和歌山駅','JR WAKAYAMA STATION'),
                      ('kix','関西空港','KANSAI AIRPORT')):
        art['cars_lcd_'+key]=_matrix(ja,en)
    return art
