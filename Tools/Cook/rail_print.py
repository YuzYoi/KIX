"""Reflective inserts on the station end of the D and E bridges.

The operator's 22 April 2026 press gallery (館内装飾, previous displays)
shows the right-hand arrows, two-tone strap, first and fourth bays.
https://prtimes.jp/main/html/rd/p/000000382.000045236.html
https://prcdn.freetls.fastly.net/release_image/45236/382/45236-382-9f76e8860d865f312d0d58c91dcc99a0-1920x1080.jpg
The 28 July trip shows both rails, the intervening blanks and the food
display in the fourth bay at the stairs. The 12 August page shows the
first panel's bowl and table, and a separate view shows the metal back.
https://4travel.jp/travelogue/12070962
https://kaigai-note.com/kansai-airport-terminal1-map/
https://kaigai-note.com/wp-content/uploads/2026/08/kansai-airport-station-to-terminal1-walkway-edited.jpg
https://plaza.rakuten.co.jp/worldspan/diary/202608120003/

Reconstructed in flat print colours. Only the headings are legible.
The thumbnail compositions, especially the partially hidden second and
third tiles, are illustrative. No shop names, offers or source pixels.
"""
from functools import lru_cache
from glob import glob
from math import cos, sin, tau
from random import Random

import numpy as np
from PIL import Image, ImageDraw, ImageFont


_S = 4
_PAPER = '#FCFBFA'


def _xy(*args):
    return tuple(round(a*_S) for a in args)


def _meal(row, column):
    """Small raised dishes and overhead trays from the two different views."""
    rng = Random(80*row+column)
    colour = {(1, 0): '#50372B', (1, 1): '#DA8D3B', (4, 0): '#49372B',
              (4, 1): '#483228', (4, 2): '#AC8562'}[row, column]
    im = Image.new('RGB', _xy(96, 86), colour)
    d = ImageDraw.Draw(im, 'RGBA')

    def oval(x, y, rx, ry, ink):
        d.ellipse(_xy(x-rx, y-ry, x+rx, y+ry), ink)

    def plate(x, y, r, ink, h=.9, rim='#FFF8E4'):
        for i in range(7):
            oval(x+r*.09, y+r*.18, r*(1.21-i*.033), r*h*(1.21-i*.033),'#2618082A')
        for u,v,s,c in ((.04,.19,1.05,'#382319CD'), (0,.13,.99,'#84624C'),
                        (0,.07,1,'#D4BA95'), (0,0,1,rim), (0,.02,.87,'#D5C5B1'),
                        (0,.07,.80,ink)):
            oval(x+r*u, y+r*v, r*s, r*s*h, c)
        d.arc(_xy(x-r,y-h*r,x+r,y+h*r),145,260,'#FFFCFC',_S)
        d.arc(_xy(x-.93*r,y-.93*h*r,x+.93*r,y+.93*h*r),254,359,'#C5AB938A',_S)
        d.arc(_xy(x-.76*r,y-.71*h*r,x+.76*r,y+.85*h*r),23,99,'#FFFCE945',_S)

    def scatter(x, y, r, h, n, a, palette):
        for _ in range(n):
            angle = rng.random()*tau
            t = r*rng.random()**.5
            w = a*rng.uniform(.28, 1.)
            oval(x+t*cos(angle), y+h*t*sin(angle), w, w*rng.uniform(.26,.93),
                 rng.choice(palette))

    def greens(x, y, r):
        scatter(x,y,r,.82,67,r*.28,('#374824','#52671D','#99AB49','#BCBF68'))
        scatter(x,y,r,.75,29,r*.11,('#D5D6A1','#917029','#E4CA74'))

    def roast(x, y, r):
        scatter(x,y,r,.71,134,r*.22,('#AD5529','#7F3821','#5D271E','#A34526','#CD7842'))
        scatter(x,y,r,.68,110,r*.12,('#974722','#833712','#924F37','#BF7236'))
        scatter(x,y,r*.86,.66,94,r*.049,('#EDB078','#D28041','#FFE1AC'))

    def golden(x, y, r):
        for i in range(5):
            u,v = x+(i-2)*r*.31, y-(i-2)*r*.095
            h = .55-.037*(i-2)**2
            oval(u,v+1,r*.22,r*(h+.078),'#92401B')
            oval(u,v,r*.20,r*h,'#D07423')
            scatter(u,v,r*.189,h*5,69,r*.084,('#E69728','#F2BD56','#B3531C','#FFDB8C'))
            scatter(u,v,r*.183,h*5,83,r*.046,('#D47722','#B7671D','#FFD966'))

    for _ in range(42):
        y = rng.uniform(0,100)
        d.line(_xy(0,y,96,y-20),rng.choice(('#402413','#FFE3BD'))+'1A',1)
    if row == 1 and column == 0:
        plate(80,11,15,'#3B221B',.67)
        plate(90,46,22,'#73914A')
        greens(90,46,15)
        plate(33,47,39,'#843B20',.72)
        roast(33,51,25)
        greens(20,34,5)
        for x in (53,56):
            d.line(_xy(x,84,x+34,65),'#C5AB84',_S)
    elif row == 1:
        plate(48,58,46,'#F5E4BF',.75)
        greens(63,49,14)
        golden(38,60,29)
        plate(94,37,14,'#603D20')
    elif column == 0:
        plate(19,21,17,'#D5BC91')
        greens(19,20,10)
        plate(72,13,19,'#6E3D29')
        roast(70,14,11)
        plate(32,58,26,'#D29B5A',rim='#C1874E')
        golden(32,56,21)
        plate(74,54,17,'#32211E')
        roast(74,54,9)
        greens(59,76,6)
    elif column == 1:
        for x in range(3,93,3):
            d.line(_xy(x,9,x+6,80),'#C8985A8C',_S)
        plate(41,47,36,'#E9DCBD')
        roast(38,48,23)
        greens(50,30,9)
        plate(86,17,13,'#AC5C2B',rim='#361D1A')
        plate(84,66,12,'#90A342')
        greens(84,65,6)
    else:
        plate(75,24,17,'#87472C',rim='#2D201E')
        plate(41,48,35,'#C87532',.83)
        for i in range(10):
            r = 8+1.5*i
            d.arc(_xy(41-r,51-.8*r,41+r,51+.65*r),-63+17*i,212+17*i,'#F6C878',_S)
        greens(28,47,10)
        oval(52,43,9,8,'#FFF4C8')
        oval(53,43,5,5,'#EB9528')
    # A slight paper grain and vignette at print scale. Keep the white
    # captions and directional marks separate from the illustrated tiles.
    tile = np.asarray(im,dtype=np.float32)
    y,x = np.ogrid[-1:1:im.height*1j,-1:1:im.width*1j]
    contrast = 1.04-.16*x-.064*y-.16*(x*x+y*y)
    noise = np.random.default_rng(80*row+column).normal(0, .046, (86,96))
    contrast += noise.repeat(_S,0).repeat(_S,1)
    return Image.fromarray(np.clip(tile*contrast[...,None],0,255).astype(np.uint8))


def _blue():
    # Blue/white block on the right of the first strip, no lettering.
    im = Image.new('RGB', _xy(96,86), _PAPER)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(_xy(13,6,83,80), 6*_S, '#167DB2')
    d.rounded_rectangle(_xy(16,9,80,77), 5*_S, outline=_PAPER, width=_S)
    d.polygon([_xy(x,y) for x,y in ((40,25),(56,25),(56,34),(62,40),(62,62),
                                      (60,64),(36,64),(34,62),(34,40),(40,34))],_PAPER)
    d.rounded_rectangle(_xy(38,20,58,23),_S,_PAPER)
    d.line(_xy(41,35,38,41,38,58),'#B1D4E5',_S)
    return im


@lru_cache(maxsize=2)
def _font(japanese):
    name = (glob('/System/Library/Fonts/*角* W5.ttc')[0] if japanese else
            '/System/Library/Fonts/Supplemental/Arial.ttf')
    return ImageFont.truetype(name,84)


def _strip(row):
    im = Image.new('RGB', _xy(456,160), _PAPER)
    d = ImageDraw.Draw(im)
    for y,h,x in ((0,29,247),(136,24,145)):
        d.rectangle(_xy(0,y,456,y+h),'#DE75A0')
        d.polygon([_xy(0,y),_xy(x,y),_xy(x-h*.49,y+h),_xy(0,y+h)],'#C60959')
    for jp,box,txt in ((True,(9,7,213,22),'エアロプラザにて営業中！'),
                       (False,(256,9,447,22),'Shop Information in AEROPLAZA')):
        f = _font(jp)
        mask = Image.new('L',(int(f.getlength(txt))+8,116))
        ImageDraw.Draw(mask).text((2,6),txt,255,font=f)
        x,y,u,v = _xy(*box)
        im.paste(_PAPER,(x,y,u,v),mask.crop(mask.getbbox()).resize((u-x,v-y),Image.Resampling.LANCZOS))
    for i,x in enumerate((23,166,313)):
        tile = _blue() if (row,i)==(1,2) else _meal(row,i)
        im.paste(tile.resize(_xy(105,86), Image.Resampling.LANCZOS),_xy(x,38))
    return im


def panels():
    out = {}
    for bay in (1,4):
        strip = _strip(bay)
        # Texture right is (-normal.y, normal.x) in kit.sign. Both rows
        # lead back through the rail station (-Y). Keep the headings upright.
        for suffix,direction in (('l',-1), ('r',1)):
            im = strip.copy()
            d = ImageDraw.Draw(im)
            for i in range(3):
                x = 228+direction*(163+i*24)
                d.polygon([_xy(x+direction*u,148+v) for u,v in
                           ((-10,-2),(2,-2),(-4,-8),(1,-8),(10,0),(1,8),(-4,8),(2,2),(-10,2))],_PAPER)
            out[f'st_fence_{bay}{suffix}'] = im.resize((456,160),Image.Resampling.LANCZOS)
    return out
