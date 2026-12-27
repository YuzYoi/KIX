"""Airport lounge surfaces, redrawn for the project from the installed signs.

https://rtwtabizuki.com/airportlounge/33167/
https://happy-ambassador.net/2026/02/02/in-kansai-international-aiport-kix-lounge-kanasai/
https://www.kawashimaselkon.co.jp/case/other-floor-materials/1501/
The brown lift plate and the credit-card notice are printed. Only the
white emblems on the upstairs sign transmit light. Displays below the
lift indicators are separate from all illuminated and printed legends.
"""
from math import pi, cos, sin
from random import Random
import numpy as np
import lounge_buffet_signs, lounge_premium_signs, lounge_domestic_signs, lounge_kansai_signs
import lounge_service_signs
from PIL import Image, ImageDraw
from airside_signs import _title, _font, LATIN, THIN, TYPE
from canyon_signs import legend, JA_BOOK, symbol
from immigration_signs import fit

IVORY='#F7F1E6'
SOIL='#704E3A'
INK='#312A27'
SCRIPT=TYPE/'Supplemental/SnellRoundhand.ttc'
SERIF=TYPE/'Supplemental/Didot.ttc'
SANS=TYPE/'Supplemental/Futura.ttc'


def _marked(im,x,y,w,h,premium=False,c=IVORY):
    fit(im,(x,y,x+w,y+round(h*.4)),'K I X   L o u n g e',THIN,c)
    w2=int(w*(.68 if premium else .64))
    a=x+(w-w2)//2
    fit(im,(a,y+round(h*(.61 if premium else .45)),a+w2,y+h),
        'P r e m i u m' if premium else 'Kansai',THIN if premium else SCRIPT,c)


def _seat(im,x,y,s):
    """Seated passenger and clock cut through the white square plate."""
    p=Image.new('RGB',(100,100),SOIL)
    d=ImageDraw.Draw(p)
    d.rounded_rectangle((1,1,98,98),6,IVORY)
    d.ellipse((11,12,36,37),outline=SOIL,width=2)
    d.line((23,16,23,25,30,21),SOIL,2)
    d.ellipse((62,15,73,26),SOIL)
    d.polygon(((64,29),(72,30),(67,59),(44,59),(35,81),(29,79),
               (37,52),(52,49),(56,41),(44,46),(39,44)),SOIL)
    d.polygon(((76,32),(88,32),(81,83),(49,83),(49,62),(68,62)),SOIL)
    im.paste(p.resize((s,s),Image.Resampling.LANCZOS),(x,y))


def _plaza():
    im=Image.new('RGB',(384,264),SOIL)
    d=ImageDraw.Draw(im)
    d.line((99,20,99,244),IVORY,3)
    d.line((28,90,28,59,78,59),IVORY,6)
    d.line((58,39,79,59,58,79),IVORY,6)
    d.line((329,81,360,50),IVORY,6)
    d.line((332,50,360,50,360,78),IVORY,6)
    symbol(im,18,160,66,'lift',IVORY,SOIL)
    for i in range(2):
        _marked(im,119,40+i*107,128,51,i==0)
        _seat(im,266,41+i*107,52)
    return im


def _notice():
    im=Image.new('RGB',(272,152),'#F5F0E7')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,271,44),INK)
    _title(d,(136,12),'航空会社ラウンジ',14,IVORY,JA_BOOK)
    _title(d,(136,32),'Airline lounges',15,IVORY,LATIN)
    _title(d,(136,63),'Lounges for card members',15,INK,THIN)
    d.line((20,78,252,78),'#BCAD99',2)
    # 2026-04-01 relocation of the independent card-members' facility.
    # https://www.kansai-airport.or.jp/service/lounge/credit-card
    _title(d,(136,100),'NORTH LOUNGE',21,SOIL,LATIN)
    _title(d,(136,129),'3F   国際線出国エリア 北側',15,INK,JA_BOOK)
    return im


def _work():
    im=Image.new('RGB',(111,70),INK)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((38,10,73,34),3,outline=IVORY,width=2)
    d.polygon(((37,35),(74,35),(80,41),(31,41)),IVORY)
    _title(d,(55,22),'PC',13,IVORY,LATIN)
    _title(d,(55,55),'Work Space',13,IVORY,THIN)
    return im


def _lift(n):
    im=Image.new('RGB',(48,64),'#121B26')
    d=ImageDraw.Draw(im)
    _title(d,(24,32),str(n),39,'#B0DEEF',THIN)
    return im


def _rug(size=384):
    """A continuous yarn-colour repeat, inspired by the installed water pattern.

    Use periodic harmonics for the blues and an independent field for the
    ochre islands. The pale ground and the fine warp remain visible. No
    supplier photography is mapped or embedded.
    """
    y,x=np.mgrid[:size,:size]*2*pi/size
    rng=np.random.default_rng(31871)
    def noise(n,k):
        out=np.zeros_like(x)
        for _ in range(n):
            a,b=rng.integers(-k,k+1,2)
            out+=np.cos(a*x+b*y+rng.uniform(-pi,pi))
        return out/out.std()
    warp=noise(8,7)
    fields=noise(21,6)*.68+noise(13,12)*.36+noise(12,27)*.15+warp*.27
    color=np.array((184.,181.,165.))
    def dye(base,c,v):
        return base+(np.array(c)-base)*np.clip(v,0,1)[...,None]
    rgb=dye(color,(68,88,109),fields*.65+.28)
    rgb=dye(rgb,(224,216,198),-fields*.65-.05)
    rgb=dye(rgb,(184,145,80),noise(17,6)*.85+warp*.17-.48)
    grain=rng.normal(0,9.,(size,size))+5.5*np.sin(124*x)+3*np.sin(155*y)
    return Image.fromarray(np.clip(rgb+grain[...,None],0,255).astype('uint8'))


def signs():
    out={'lounge_panel_plaza':_plaza(),'lounge_print_notice':_notice(),
         'lounge_lcd_lift2':_lift(2),'lounge_lcd_lift3':_lift(3),
         'lounge_print_loom':_rug(),'lounge_panel_work':_work(),
         'lounge_panel_escalator':_step_plate(),'lounge_panel_rail':_guards()}
    out.update(lounge_kansai_signs.signs(_marked,_seat))
    for sub in (lounge_buffet_signs, lounge_premium_signs, lounge_domestic_signs, lounge_service_signs):
        images=sub.signs()
        assert not images.keys() & out.keys()
        out.update(images)
    return out


def _step_plate():
    """Reconstructed pictograms at the foot of the up escalator.
    https://rtwtabizuki.com/airportlounge/33167/
    Only the graphic arrangement and caution strip are legible. Do not
    invent detailed instructions, weight limits or operating conditions.
    """
    im=Image.new('RGB',(216,126),'#F8F6EF')
    d=ImageDraw.Draw(im)
    c='#252124'
    d.rectangle((0,0,215,22),'#E0B031')
    d.polygon(((79,4),(71,17),(87,17)),c)
    d.line((79,8,79,12),IVORY,2)
    d.point((79,15),IVORY)
    _title(d,(119,11),'ご注意',13,INK,JA_BOOK)
    for x in (6,114):
        d.rounded_rectangle((x,31,x+95,109),6,outline=c,width=3)
        for a in (x+10,x+86):
            d.line((a,51,a,92),c,4)
    for x,y,t in ((44,47,1),(69,66,.66)):
        d.ellipse((x-5*t,y-5*t,x+5*t,y+5*t),c)
        d.rounded_rectangle((x-7*t,y+7*t,x+7*t,y+30*t),2,c)
        for s in (-1,1):
            d.line((x+s*4*t,y+28*t,x+s*5*t,y+48*t),c,max(3,int(5*t)))
    d.line(((19,53),(37,59),(49,58),(59,74),(69,73),(87,63)),c,5)
    d.rounded_rectangle((149,61,176,91),4,c)
    d.rectangle((156,51,169,62),outline=c,width=2)
    for x in (152,173):d.ellipse((x-2,90,x+2,94),c)
    for t in (-1,1):d.line((132+27+23*t,42,132+27-23*t,68),'#B12F2E',5)
    return im


def _guards():
    # The bollards carry three red diagonal warnings. This simplified
    # silhouette retains the cart / rolling baggage scale only.
    im=Image.new('RGB',(46,122),'#EDEBE6')
    d=ImageDraw.Draw(im)
    for i in range(3):
        v=21+40*i
        d.ellipse((6,v-17,40,v+17),outline='#B82725',width=3)
        if i==1:
            d.rounded_rectangle((15,v-6,31,v+8),1,INK)
            d.rectangle((20,v-11,26,v-6),outline=INK,width=2)
        else:
            d.line(((12,v-9),(17,v-7),(20,v+6),(31,v+6)),INK,2)
            d.polygon(((17,v-5),(33,v-5),(30,v+3),(20,v+3)),INK)
        for x in (19,29):d.ellipse((x-2,v+7,x+1,v+10),INK)
        d.line((12,v-12,34,v+12),'#B82725',3)
    return im
