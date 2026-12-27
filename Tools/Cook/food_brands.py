"""Public-side T1, 2F, Tasty Street, 13 August 2026.

Hand-lettered approximations for the eight shared-seating kitchens. The
screens per stall and the paper menus are original illustrations of available
dishes, not playback, prices or a transcription of the original artwork.
Open wood frames need an opaque charcoal ground in the current sign atlas.

Location and date
https://assets.kansai-airports.co.jp/8bac804b-t1newshops.pdf#page=3
https://www.kansai-airport.or.jp/t1renovation/assets/img/phase3.pdf#page=2
https://prtimes.jp/main/html/rd/p/000000055.000048178.html
Shop graphics, hanging letter frames and serving arrangements
https://www.favy.jp/topics/34734 (29 March 2024)
https://kaigai-note.com/kansai-airport-terminal1-map/ (published 12 August 2026)
https://osaka-sirokichi.seesaa.net/article/501488499.html (DSC_0075)
https://jayandmegstory.com/osaka-kix-terminal1-restaurants/ (menu boards)
https://tabelog.com/osaka/A2705/A270503/27148048/dtlphotolst/4/
  292993623, 381548000 (gold counter lettering and white suspended version)
https://kamukura.co.jp/shop/5022/
https://r.gnavi.co.jp/buhmtyvd0000/menu7/ (Tasty Street branch dishes)
https://tabelog.com/osaka/A2705/A270503/27132109/dtlmenu/
https://takomasa.co.jp/ (red two-line inscription)
https://takomasa.co.jp/restaurant.html
https://oishes.com/news/new-store/kanekokansai/
https://www.traicy.com/posts/20250318332677/ (soba at the KIX branch)
Airport listings, public-side restaurants only
https://www.kansai-airport.or.jp/dine/d074  San Marco
https://www.kansai-airport.or.jp/dine/d075  Kineya Mugimaru
https://gourmet-kineya.co.jp/index.php/search/1166
https://tabelog.com/osaka/A2705/A270503/27132291/dtlrvwlst/B536230833/
https://tabelog.com/osaka/A2705/A270503/27132291/ (set meal photographs)
https://www.kansai-airport.or.jp/dine/d076  Takomasa
https://www.kansai-airport.or.jp/dine/d077  Kanku Shokudo
https://www.kansai-airport.or.jp/dine/d078  Kamukura
https://www.kansai-airport.or.jp/dine/d108  Kaneko Hannosuke
https://www.kansai-airport.or.jp/dine/d091  Sushi Nishiya
https://www.kansai-airport.or.jp/dine/d094  Genki Shouten
"""
from math import cos, hypot, pi, sin
from random import Random

from PIL import Image, ImageDraw

from canyon_signs import ROOT, JA, JA_BOOK, FONT, font

MINCHO = next(ROOT.glob('*明朝*ttc'))
SERIF = ROOT/'Supplemental/Times New Roman Bold.ttf'
ITALIC = ROOT/'Supplemental/Georgia Italic.ttf'
NARROW = ROOT/'Supplemental/DIN Condensed Bold.ttf'
BLACK = '#171619'
WHITE = '#FFFDF4'
RED = '#C91F2A'
NAVY = '#19314B'
GOLD = '#DFB45B'
AA = 3
WIDTH = dict(curry=384, udon=480, tako=496, kanku=432,
             ramen=432, tendon=480, sushi=400, beef=480)


class _Panel:
    """Artwork uses final atlas pixels. Small figures can use a local scale."""
    def __init__(self, w, h, bg):
        self.im = Image.new('RGB', (w*AA,h*AA), bg)
        self.d = ImageDraw.Draw(self.im)
        self.ox, self.oy, self.k = 0, 0, AA

    def local(self, x=0, y=0, size=1):
        self.ox, self.oy, self.k = x*AA, y*AA, size*AA

    def pt(self, x, y):
        return round(self.ox+x*self.k), round(self.oy+y*self.k)

    def dot(self, x, y, r, colour, ry=None):
        v = ry if ry is not None else r
        self.d.ellipse([self.pt(x-r,y-v),self.pt(x+r,y+v)], colour)

    def bar(self, a, b, c, d, colour, r=0):
        p = [self.pt(a,b),self.pt(c,d)]
        if r:
            self.d.rounded_rectangle(p, round(self.k*r), colour)
        else:
            self.d.rectangle(p, colour)

    def poly(self, colour, *p):
        self.d.polygon([self.pt(x,y) for x,y in p], colour)

    def line(self, colour, width, *p):
        self.d.line([self.pt(x,y) for x,y in p], colour,
                    max(1,round(width*self.k)), joint='curve')

    def arc(self, x, y, rx, ry, start, end, colour, width):
        self.d.arc([self.pt(x-rx,y-ry),self.pt(x+rx,y+ry)],start,end,
                   colour, max(1,round(width*self.k)))

    def ink(self, box, s, colour, face=JA, edge=None, stroke=0):
        # Fit painted bounds, preserving the sidebearing differences between
        # Japanese display type and the small condensed Latin captions.
        x0,y0,x1,y1 = box
        w, h = (x1-x0)*AA, (y1-y0)*AA
        size = max(42, int(h*1.6))
        f = font(face,size)
        left, top, right, bottom = f.getbbox(s)
        pad = int(stroke*size/(y1-y0))+2
        mask = Image.new('L',(right-left+2*pad,bottom-top+2*pad))
        pen = ImageDraw.Draw(mask)
        for thickness, fill in ((pad-2,edge),(0,colour)):
            if fill is not None:
                pen.text((pad-left,pad-top),s,255,font=f,stroke_width=thickness)
                m = mask.resize((round(w),round(h)), Image.Resampling.LANCZOS)
                self.im.paste(fill, (round(x0*AA),round(y0*AA)), m)
                mask.paste(0, (0,0,*mask.size))

    def finish(self):
        return self.im.resize((self.im.width//AA,self.im.height//AA), Image.Resampling.LANCZOS)


# Original pen centre lines in a 100-unit em. Each triplet gives x, y and
# nib width, so a terminal can taper to a point without thinning the stem.
_BRUSH = {
    '杵': (
        (5,36,5,21,33,10,41,30,8), (20,8,6,24,19,11,23,76,10,21,95,2),
        (21,35,5,14,54,10,2,73,1), (23,43,4,35,49,10,40,58,2),
        (57,8,6,55,19,11,39,42,1), (50,30,6,73,26,9,90,24,5),
        (37,57,6,55,54,10,82,51,9,98,51,3), (67,28,8,69,43,12,68,81,9,66,99,1)),
    '屋': (
        (20,15,8,38,12,10,78,8,8,86,12,6,79,27,9),
        (20,14,9,22,36,11,19,63,9,12,80,6,1,92,1),
        (22,32,6,50,29,9,82,27,6), (29,44,4,57,41,8,89,39,5),
        (52,43,7,39,59,8,38,61,6,79,55,3), (65,47,3,78,54,9,86,62,2),
        (34,73,5,57,70,9,84,69,4), (55,60,8,57,73,11,55,87,7),
        (20,90,5,40,87,10,74,85,9,99,87,2)),
    '麦': (
        (16,22,6,40,18,9,81,14,5), (23,35,5,51,31,8,76,30,4),
        (50,5,8,51,16,11,48,44,8), (5,49,6,29,46,10,72,43,9,95,44,3),
        (45,45,8,32,60,9,11,72,1), (38,58,5,65,53,10,72,55,5,54,74,10,31,87,6,6,95,1),
        (30,63,3,48,73,8,74,85,12,98,89,1)),
    '丸': (
        (12,40,7,33,35,12,63,29,9,71,34,7,65,61,12,66,81,9,78,87,12,93,84,8,94,67,1),
        (40,6,7,44,17,13,39,49,10,29,73,11,5,94,1), (19,47,3,38,56,10,54,70,12,60,80,1)),
    '関': (
        (10,13,6,13,31,10,12,79,9,9,95,2), (10,13,4,38,9,9,40,15,7,39,36,7),
        (14,25,5,39,21,6), (13,37,6,39,34,6), (58,13,5,86,8,9,91,14,8,91,80,10,87,94,8,73,85,1),
        (57,13,8,57,35,7,89,32,6), (57,24,5,84,20,5), (32,42,4,39,51,8),
        (66,38,7,57,50,5), (26,54,4,49,51,6,76,50,5), (21,66,5,50,62,8,80,61,4),
        (49,52,7,46,69,10,38,80,7,25,88,1), (50,66,3,64,76,9,77,81,1)),
    '空': (
        (42,3,4,50,8,10,54,16,1), (15,16,4,11,29,11,5,35,1),
        (14,24,5,39,20,10,81,16,10,93,21,5,80,33,1),
        (38,26,7,30,37,10,11,49,1), (57,26,6,57,36,9,64,41,10,79,41,8,93,37,1),
        (20,61,6,41,56,11,77,53,6), (50,56,9,51,71,13,47,86,6),
        (6,90,6,31,86,11,73,84,10,96,87,1)),
    '食': (
        (49,3,7,40,16,10,25,29,9,3,41,1), (48,8,4,64,18,9,82,28,12,99,30,1),
        (44,20,4,50,25,9,54,31,3), (28,36,6,52,32,8,73,31,7,71,58,8),
        (28,36,7,30,65,10,28,89,8,31,91,5,51,80,1), (31,49,5,70,44,7),
        (31,63,6,72,58,7), (45,65,4,64,77,9,80,88,12,98,91,1), (82,59,7,67,70,5,59,72,1)),
    '堂': (
        (48,3,7,50,13,10,50,26,7), (18,10,4,28,18,10,31,24,2), (79,6,6,69,18,10,60,23,1),
        (12,24,3,8,37,9,4,42,1), (12,30,6,54,25,10,86,24,9,94,28,6,84,42,2),
        (29,41,7,32,57,8), (31,41,5,70,36,8,72,40,6,69,55,8), (31,58,6,70,54,7),
        (48,56,7,49,72,10,48,88,7), (19,74,5,50,70,9,79,68,6), (5,91,6,28,88,10,75,86,10,98,89,2)),
    '金': (
        (48,2,5,42,15,10,22,38,8,0,54,1), (49,8,3,65,20,8,85,32,10,104,36,1),
        (30,40,5,50,36,9,71,34,5), (16,57,5,45,53,10,83,50,4),
        (49,37,8,52,54,10,48,88,6), (25,64,4,35,72,9,38,81,1), (76,59,7,67,71,9,57,78,1),
        (11,92,4,34,87,11,75,85,10,95,87,1)),
    '子': (
        (18,22,4,40,16,10,73,11,8,78,15,4,52,35,7),
        (39,33,2,51,39,9,55,60,11,53,83,9,46,93,6,28,80,1),
        (3,56,5,28,51,10,69,46,10,98,45,1)),
    '半': (
        (14,15,3,26,23,10,32,35,1), (81,10,6,73,23,10,61,32,1),
        (19,44,5,46,40,9,80,37,6), (5,65,6,34,60,11,77,56,10,98,57,1),
        (47,3,6,51,15,11,50,67,10,47,98,1)),
    '之': (
        (40,7,4,54,15,11,57,23,1), (20,38,4,49,32,11,76,30,7,53,51,9,24,69,3),
        (3,81,1,18,67,9,34,68,6,66,83,12,87,86,10,101,84,1)),
    '助': (
        (10,18,7,12,37,9,12,78,7), (10,18,5,37,12,9,39,17,7,38,70,8),
        (13,38,6,38,33,6), (13,58,6,39,52,7), (2,84,5,19,78,10,50,65,1),
        (48,39,6,66,33,10,88,29,8,91,34,7,86,69,10,78,89,9,72,93,5,61,80,1),
        (65,4,5,68,17,11,63,50,9,54,77,8,35,97,1)),
    '元': (
        (17,23,6,43,17,12,79,14,6), (4,46,7,30,42,12,72,37,11,96,39,3),
        (36,42,8,33,59,11,24,78,11,5,95,1),
        (59,42,9,57,65,12,59,81,11,69,88,10,89,87,12,96,80,5,94,64,1)),
    '気': (
        (35,4,6,27,19,12,15,31,8,3,38,1), (28,21,7,57,17,12,89,15,5),
        (24,36,6,50,31,10,73,30,4), (12,51,6,36,47,11,71,44,9,76,47,7,77,69,12,84,88,10,93,95,5,96,75,1),
        (14,61,3,38,70,12,56,81,12,65,91,1), (57,52,7,45,68,12,27,84,9,6,94,1)),
    '商': (
        (43,3,5,51,9,12,56,15,2), (4,24,6,34,19,10,73,16,9,95,18,2),
        (28,24,4,37,35,10), (72,20,9,61,34,6), (14,40,7,16,69,10,13,96,3),
        (16,40,5,49,36,10,85,33,9,88,39,7,87,81,10,82,94,8,69,84,1),
        (40,41,6,34,51,10,21,60,1), (56,40,7,61,49,9,77,53,3),
        (34,63,7,37,81,8), (36,62,6,64,58,8,62,77,8,37,81,7)),
    '店': (
        (48,3,5,57,12,12,59,18,2), (20,25,7,46,20,11,95,18,5),
        (20,24,7,22,42,12,17,68,9,1,89,1), (53,26,8,56,40,12,54,62,8),
        (55,45,6,74,40,11,94,41,3), (34,65,7,38,94,10), (35,66,6,58,61,10,84,59,9,80,89,10),
        (37,91,6,81,87,9,88,90,1)),
    '西': (
        (3,17,7,38,12,10,78,9,11,98,11,2), (11,38,8,14,70,12,12,92,6),
        (13,39,7,39,34,11,84,31,10,89,37,7,87,83,12,83,93,4),
        (39,13,8,38,42,11,32,57,10,18,68,1), (59,13,7,57,44,12,61,57,8,78,56,4),
        (14,87,9,44,84,11,87,84,10)),
    'す': (
        (5,35,5,40,29,9,72,25,10,98,26,2), (45,4,5,52,12,11,54,52,7,48,62,7,37,60,9,32,50,7,38,43,5,49,45,6,56,57,8,52,78,10,36,97,1)),
    'し': ((28,4,6,31,14,12,26,59,10,29,78,9,43,86,10,65,81,7,92,59,1),),
    '処': (
        (27,6,6,21,30,9,4,58,1), (21,31,6,43,24,8,38,49,8,24,76,10,6,90,1),
        (15,46,4,30,66,8,56,81,10,84,88,9,99,85,1),
        (55,18,7,54,48,9,42,67,1), (55,18,5,72,14,8,72,51,9,80,59,9,94,55,5,94,41,1)),
    '神': (
        (15,5,5,24,12,13,28,20,1), (3,34,6,36,24,10,30,39,8,16,56,9,1,68,1),
        (22,48,8,23,70,11,20,94,3), (25,46,5,37,54,10,42,61,1),
        (46,29,8,49,62,11), (47,28,7,87,20,11,91,25,6,89,60,9),
        (48,46,6,89,39,8), (49,64,8,90,57,9), (65,3,6,68,17,12,68,76,10,65,99,2)),
    '座': (
        (48,3,6,56,12,11,57,18,3), (18,25,7,41,21,11,91,16,6),
        (19,25,7,21,44,12,15,68,10,1,87,2), (39,32,8,34,48,9,23,57,2),
        (35,44,4,46,50,9), (78,27,9,73,42,9,63,51,1), (73,38,5,80,47,9,96,53,1),
        (54,29,8,56,53,12,55,88,7), (29,69,5,49,65,11,85,60,6),
        (19,91,6,47,86,12,76,86,9,99,92,2)),
    'た': (
        (5,30,7,23,31,12,55,23,6), (33,5,6,33,17,12,22,60,12,8,91,5),
        (47,43,6,64,36,10,88,37,8,73,47,1), (47,62,2,43,74,8,55,84,11,84,85,13,96,81,1)),
    'こ': (
        (14,23,4,41,25,10,77,19,11,84,24,6,59,37,1),
        (23,51,3,13,65,10,24,78,12,52,83,12,87,77,14,96,72,1)),
    '昌': (
        (24,10,9,26,43,10), (25,11,8,75,7,10,74,38,10),
        (28,26,6,73,22,8), (27,43,8,75,38,9),
        (15,56,10,18,95,9), (16,56,8,81,49,10,85,54,8,82,91,10),
        (20,74,7,82,69,8), (19,93,9,84,89,9)),
}


def _letter(p, char, x, y, w, h, colour, weight=1, halo=0):
    """Short round overlaps fuse nib strokes. Curved runs use midpoints."""
    for row in _BRUSH[char]:
        pts = [(x+(u+.045*(50-v))*w*.01, y+v*h*.01,
                min(w,h)*weight*t*.005+halo) for u,v,t in zip(*[iter(row)]*3)]
        path = [pts[0]]
        for a,b,c in zip(pts,pts[1:],pts[2:]):
            for t in (0,.5,1):
                path.append(tuple(j+.5*((1-t)**2*(i-j)+t*t*(k-j))
                                  for i,j,k in zip(a,b,c)))
        path.append(pts[-1])
        for a,b in zip(path,path[1:]):
            dx,dy = b[0]-a[0], b[1]-a[1]
            n = hypot(dx,dy)
            if n>.0001:
                p.poly(colour, *((u+dy*r*s/n,v-dx*r*s/n)
                                 for (u,v,r),s in ((a,1),(a,-1),(b,-1),(b,1))))
        for u,v,r in path:
            p.dot(u,v,r,colour)


def _word(p, text, x, y, width, h, colour, weight=1, halo=0):
    step = width/len(text)
    for i,c in enumerate(text):
        _letter(p,c,x+step*i,y+(0,1,-1,.5)[i%4],step*.98,h,colour,weight,halo)


def _curry(p):
    # Looped red enamel rectangle with a projecting name plate underneath.
    p.bar(0,0,383,81,RED,10)
    p.bar(5,4,378,76,WHITE,7)
    p.bar(8,7,375,73,RED,5)
    p.bar(113,58,271,95,RED,5)
    p.bar(116,62,268,92,WHITE,4)
    p.ink((123,68,261,87),'カレーハウス',RED,JA)
    # Five broad, custom katakana letters with rounded terminals.
    for path in ([(23,29),(77,29)],[(38,18),(38,42)],
                 [(63,18),(63,36),(61,45),(53,53),(42,57)],
                 [(97,22),(112,29)],[(98,54),(119,49),(134,38),(143,23)],
                 [(161,22),(216,22),(210,34),(190,48)],[(175,36),(198,56)],
                 [(244,19),(243,33),(240,45),(230,57)],
                 [(263,18),(263,56),(278,49),(291,33)],
                 [(308,22),(355,22),(355,53),(308,53)]):
        p.line(WHITE,9,*path)
        for point in path:
            p.dot(*point,4.5,WHITE)


def _udon(p):
    p.ink((12,30,151,64),'自 家 製 麺',WHITE,JA)
    p.dot(202,48,37,WHITE)
    p.dot(202,48,30,BLACK)
    for x in (190,214):
        p.poly(WHITE,(x-9,21),(x+9,21),(x+6,44),(x-6,44))
        p.bar(x-3,42,x+3,73,WHITE)
        p.poly(WHITE,(x-6,54),(x+6,54),(x+9,76),(x-9,76))
    _word(p,'杵屋麦丸',249,8,221,80,WHITE,1.27)


def _tako(p):
    p.bar(0,0,496,96,WHITE)
    for y in range(5,95,9):
        for x in range(4,496,9):
            p.dot(x,y,2.2,'#E7DECE')
    p.dot(58,49,37,WHITE)
    for i in range(5):
        p.arc(58,49,33,33,14+i*72,75+i*72,NAVY,6)
        p.dot(58+33*cos((14+i*72)*pi/180),49+33*sin((14+i*72)*pi/180),3,NAVY)
    p.dot(62,48,8,'#F19E6E')
    p.dot(69,51,4,RED)
    p.dot(60,46,1.7,NAVY)
    p.poly(RED,(94,96),(159,0),(165,0),(100,96))
    p.poly(RED,(105,96),(170,0),(308,0),(251,96))
    p.ink((178,6,260,20),'たこ焼割烹',WHITE,JA_BOOK)
    _word(p,'たこ昌',159,24,103,46,WHITE,1.3)
    p.ink((163,74,236,88),'Takomasa',WHITE,SERIF)
    p.ink((318,6,473,27),'大阪出るとき',RED,JA)
    p.ink((308,30,471,51),'連れてって～♪',RED,JA)
    p.ink((283,56,481,88),'たこ焼  明石焼',NAVY,MINCHO)


def _kanku(p):
    p.dot(48,45,40,'#DF3928')
    p.dot(48,45,33,'#EC5742')
    p.bar(39,5,56,87,'#302427',8)
    for i,c in enumerate('まいどおおきに'):
        x = 51 if i<3 else 31
        v = 13+17*i if i<3 else 13+14*(i-3)
        p.ink((x,v,x+16,v+14),c,WHITE,JA,BLACK,1)
    _word(p,'関空食堂',97,4,237,64,WHITE,1.12)
    p.ink((102,72,332,91),'KANKU SHOKUDO','#EDDFCC',SERIF)
    p.dot(383,44,40,'#3973B8')
    p.poly(WHITE,(343,38),(357,39),(361,31),(365,31),(365,39),(388,44),
           (372,10),(379,11),(403,47),(422,55),(416,58),(400,55),(369,78),
           (365,77),(382,51),(361,45),(353,52),(349,51),(352,44),(343,41))
    for x,y in ((389,25),(396,36),(387,60),(379,67)):
        p.line(WHITE,3,(x-3,y-1),(x+3,y+1))


def _ramen(p):
    p.bar(4,5,92,91,'#F2F5FE')
    _letter(p,'神',7,9,50,48,'#111627',1.42)
    _letter(p,'座',39,40,48,47,'#111627',1.41)
    p.ink((14,66,29,81),'印',RED,JA)
    # The squared red A is wider at its foot than the other seven letters.
    for i,c in enumerate('KAMUKURA'):
        x = 107+i*40
        if c=='A':
            for d,col in ((2,'#F9FCFF'),(0,'#CC2833')):
                p.poly(col,(x-d,60+d),(x+4-d,7-d),(x+29+d,7-d),(x+34+d,60+d),
                       (x+24-d,60+d),(x+23-d,42+d),(x+11+d,42+d),(x+10+d,60+d))
                p.poly('#F9FCFF',(x+11,18),(x+22,18),(x+23,31),(x+10,31))
                p.bar(x+13,20,x+20,29,BLACK)
        else:
            p.ink((x-2,4,x+36,64),c,'#132237',FONT,'#F7FBFF',2.1)
    p.ink((105,68,427,91),'S O U P   W I T H   N O O D L E S','#F5FAFF',NARROW)


def _paulownia(p,fg,bg):
    # Flowering paulownia crest with three overlapping veined leaves.
    for i in (-1,0,1):
        x,y=47+i*18,32+7*abs(i)
        p.bar(x-1,y-8,x+1,56,fg)
        for j in (-1,0,1):
            p.dot(x+5*j,y-7+4*abs(j),3.4,fg,5)
        p.dot(x,48,14,fg,10)
    p.dot(47,56,21,fg,13)
    for i in range(-5,6):
        p.line(bg,.9,(47+i*1.3,45),(47+i*3.5,53),(47+i*3.8,60))


def _tendon_word(p,colour,halo=0):
    # Broad eaves on 金, with the abbreviated 之 tucked into a smaller em.
    _letter(p,'金',92,5,89,80,colour,.97,halo)
    _letter(p,'子',175,29,48,56,colour,1.12,halo)
    _letter(p,'半',222,18,53,69,colour,1.27,halo)
    _letter(p,'之',271,45,34,38,colour,1.27,halo)
    _letter(p,'助',303,21,53,63,colour,1.24,halo)


def _tendon(p):
    _paulownia(p,WHITE,'#737777')
    _tendon_word(p,WHITE)
    p.bar(359,63,379,83,'#982925',2)
    p.ink((362,65,376,81),'半','#FFE7AF',JA)
    for j,t in enumerate(('NIHONBASHI','TEMPURA TENDON','HANNOSUKE TOKYO')):
        p.ink((386,44+j*15,386+int(len(t)*5.1),54+j*15),t,'#F8E9CC',SERIF)


def _tendon_gold():
    # Short counter fascia, burnished edges and shaded gold face.
    p=_Panel(280,88,'#131923')
    for dx,dy,col,halo in ((.6,1.8,'#5B2E14',1.6),(-.4,-.45,'#FFF2B0',1),
                           (0,.22,'#DC983C',.56),(0,.68,'#91501D',0)):
        p.local(-18+dx,1+dy,.68)
        _tendon_word(p,col,halo)
    p.local(124,57,.34)
    _paulownia(p,'#FFE391','#764829')
    p.local()
    p.bar(228,43,243,58,'#A8251D',2)
    p.ink((230,45,241,56),'半','#FFD379',JA)
    p.ink((46,63,116,78),'TEMPURA','#FFDEA2',SERIF)
    p.ink((163,63,230,78),'TENDON','#FFDEA2',SERIF)
    return p.finish()


def _sushi(p):
    p.bar(7,7,39,88,WHITE,2)
    for i,c in enumerate('大阪天満'):
        p.ink((12,12+i*18,34,28+i*18),c,NAVY,MINCHO)
    for halo,ink in ((2.4,'#F4FCFF'),(0,'#23385C')):
        _word(p,'すし処',50,14,144,44,ink,1.24,halo)
        _word(p,'西屋',196,4,179,57,ink,1.36,halo)
    p.ink((47,65,359,92),'SUSHI NISHIYA',NAVY,SERIF,'#E8F8FF',1.35)
    p.bar(366,66,388,87,'#AD243A')
    p.ink((369,68,385,85),'西',WHITE,MINCHO)


def _beef(p):
    p.ink((5,39,90,58),'SENSYU HARAMI',WHITE,NARROW)
    p.bar(98,13,159,81,'#C32B17',5)
    p.poly(BLACK,(156,73),(138,73),(130,63),(117,67),(108,61),(110,53),(121,43),
           (121,31),(132,26),(142,26),(149,31),(155,29),(151,40),(156,50))
    p.arc(126,24,16,13,56,193,BLACK,4)
    p.arc(130,22,18,13,-28,101,BLACK,5)
    p.dot(127,43,1.6,'#F39964')
    _word(p,'元気商店',153,9,220,77,WHITE,1.37)
    p.bar(372,47,393,81,'#A6241D',3)
    p.ink((375,50,390,64),'泉',WHITE)
    p.ink((375,66,390,79),'州',WHITE)
    p.ink((397,39,475,58),'GENKI SHOUTEN',WHITE,NARROW)


def _fascia(key):
    p = _Panel(WIDTH[key],96,BLACK)
    dict(curry=_curry, udon=_udon, tako=_tako, kanku=_kanku,
         ramen=_ramen, tendon=_tendon, sushi=_sushi, beef=_beef)[key](p)
    return p.finish()


# Food illustrations use a common 160 x 100 drawing area. The skewed ellipse
# of a plate, the foot ring on a bowl and the grain of fried or grilled toppings
# are carried through to the small, alternate printed compositions.
def _plate(p,x,y,w,h,trim='#A6A1A0'):
    p.dot(x,y+4,w,'#8B6F52',h)
    p.dot(x,y+2,w,'#C3BEAB',h)
    p.dot(x,y,w,'#FFFBEB',h)
    p.arc(x,y,w-2,h-1,0,360,trim,1.2)
    p.dot(x,y,w*.86,'#E3DFD2',h*.84)
    p.dot(x,y+2,w*.83,'#F8F2DF',h*.79)


def _flecks(p,x,y,w,h,n,palette,rng,size=1.1):
    for _ in range(n):
        a,r = rng.random()*2*pi,rng.random()**.5
        p.dot(x+r*w*cos(a),y+r*h*sin(a),rng.uniform(.65,1.7)*size,
              rng.choice(palette),rng.uniform(.5,1.2)*size)


def _rice(p,x,y,w,h,rng):
    p.dot(x,y+1,w,'#D9CDB4',h)
    p.dot(x,y-1,w-.4,'#FBF5DD',h)
    _flecks(p,x,y,w-1,h,round(w*h*.14),('#FFFEF1','#F1E7CB','#E6D7B3'),rng)


def _greens(p,x,y,w,h,n,rng):
    for _ in range(n):
        a,r = rng.random()*2*pi,rng.random()**.5
        u,v = x+r*w*cos(a),y+r*h*sin(a)
        p.dot(u,v+.9,2.6,'#355521',1.9)
        p.dot(u,v,2.5,rng.choice(('#6D9720','#82A936','#3D761B')),1.9)
        p.dot(u+.2,v-.5,1.3,'#C9D65E',.82)


def _bowl(p,x,y,w,h,liquid,dark=False):
    outer,side,glaze,rim = (('#211F23','#413732','#725541','#A58250') if dark else
                            ('#8A7764','#B5B5A7','#EFECDC','#6398A1'))
    p.dot(x,y+h*1.23,w*.59,outer,h*.37)
    p.dot(x,y+h*.76,w*.82,side,h*.74)
    p.poly(side,(x-w,y),(x+w,y),(x+.74*w,y+h),(x-.74*w,y+h))
    p.dot(x,y+h*.42,w*.96,glaze,h*.80)
    p.dot(x,y+h*.23,w*.99,side,h*.80)
    p.dot(x,y,w,glaze,h)
    p.arc(x,y,w-1,h-1,0,360,rim,1.4)
    p.dot(x,y+1,.91*w,outer,.82*h)
    p.dot(x,y+2,.90*w,liquid,.80*h)
    p.arc(x,y+1,w*.95,h*.93,30,128,WHITE,1)


def _crumb(p,x,y,r,rng):
    p.dot(x,y+r*.18,r,'#783811',r*.86)
    p.dot(x,y,r,'#C2711D',r*.86)
    p.dot(x-r*.1,y-r*.15,r*.86,'#EEA535',r*.66)
    p.dot(x-r*.28,y-r*.36,r*.54,'#F8C85A',r*.35)
    _flecks(p,x,y,r*.93,r*.8,int(r*2.5),
            ('#FFD77A','#F9BA47','#AD531C','#EF9531','#C27420'),rng,.82)


def _prawn(p,x,y,a,b,rng):
    # The two tail fins emerge above the rough battered body.
    dx,dy = a-x,b-y
    l=hypot(dx,dy)
    def pt(t,n):
        return x+t*dx-n*dy/l,y+t*dy+n*dx/l
    p.poly('#DC4B20',pt(.76,4),pt(1.1,8),pt(1.02,.5),pt(1.13,-5),pt(.74,-4))
    p.line('#FC9150',1.6,pt(.8,0),pt(1.06,5))
    p.line('#931F19',1.3,pt(.8,-1),pt(1.05,-4))
    p.line('#9C4C12',12,pt(.02,0),pt(.78,0))
    for i in range(8,-1,-1):
        u,v=pt(i*.094,rng.uniform(-.7,.7))
        _crumb(p,u,v,8.6-i*.4,rng)


def _curry_dish(p,version,r):
    _plate(p,80,49,75,41)
    _rice(p,86,42,53,23,r)
    p.poly('#662E17',(20,47),(30,33),(48,29),(60,40),(94,49),
           (134,51),(141,58),(118,74),(80,80),(35,70))
    p.dot(71,56,52,'#713217',22)
    p.arc(69,59,41,15,72,150,'#A35624',2)
    _flecks(p,72,54,48,18,80,('#9D4922','#D98C42','#572915'),r,.65)
    if version==1:
        for i in range(6):
            x,y=45+i*11,28+i*3.8
            p.poly('#673217',(x+2,y),(x+13,y),(x+4,y+28),(x-8,y+26))
            p.poly('#E3A34D',(x+2,y-4),(x+12,y-2),(x+3,y+23),(x-6,y+20))
            p.line('#F5CF85',2,(x+2,y-1),(x-5,y+19))
            _flecks(p,x+2,y+9,6,12,24,('#F5BF65','#BD681B','#8F4412'),r)
        for x,y,c in ((111,36,'#DB5736'),(121,36,'#629034'),(115,29,'#E5A024')):
            p.bar(x-3,y-2,x+3,y+2,c,1)
    elif version==2:
        for i in range(3):
            _prawn(p,53+i*19,57,78+i*19,23,r)
    else:
        for x,y in ((47,44),(64,44),(82,52),(108,58),(98,61),(61,61),(36,54)):
            p.poly('#441F10',(x-7,y+4),(x-6,y-5),(x+6,y-5),(x+8,y+3),(x,y+8))
            p.poly('#9E542D',(x-6,y-2),(x,y-7),(x+6,y-4),(x+2,y+2))
            p.line('#E09954',1,(x-5,y-2),(x,y-5))


def _noodles(p,ramen,version,r):
    _bowl(p,80,42,70,34,'#D89031' if ramen else '#C3843D')
    # Loose, overlapping arcs, with a dark broth line at one edge.
    for i in range(13):
        x=80+r.uniform(-14,14)
        y=42+r.uniform(-6,6)
        rx,ry=r.uniform(27,45),r.uniform(10,19)
        a=r.randrange(310)
        p.arc(x,y,rx,ry,a,a+210,'#AC6019',3 if ramen else 7)
        p.arc(x,y,rx,ry,a,a+210,'#F8DE8C' if ramen else '#FFF6D6',2 if ramen else 5)
    if ramen:
        for i in range(39):
            a=2*pi*i/39
            x,y=80+53*cos(a),43+22*sin(a)
            p.poly(r.choice(('#ABC353','#CBD270','#F0E986','#699323')),
                   (x-5,y-4),(x+3,y-3),(x+5,y+3),(x-4,y+4))
            p.line('#F6F3A5',1,(x-3,y-2),(x+4,y+2))
        for i in range((2,3,4,2,1,2)[version]):
            x,y=58+i*14,40+i*5
            p.dot(x,y,23,'#A3512D',13)
            p.dot(x-1,y,21,'#F5CFA9',12)
            p.dot(x-2,y+1,17,'#DA956F',10)
            p.arc(x+1,y,14,7,3,252,'#FAE6BC',2.6)
            p.arc(x,y,9,4,120,312,'#C8754B',1.8)
        if version in (1,3):
            p.dot(111,35,15,'#A1511D',11)
            p.dot(111,34,14,'#FCF4D5',10)
            p.dot(111,34,8,'#EC911B',7)
            p.dot(109,31,4,'#FEC831',2)
        _greens(p,62,28,15,6,15,r)
        if version==4:
            for j in range(24):
                x,y=r.uniform(58,100),r.uniform(28,53)
                p.poly(r.choice(('#AE2915','#E56928','#F59741')),
                       (x-7,y-2),(x,y-5),(x+8,y),(x+4,y+6),(x-3,y+4))
                p.line('#FFC375',1.8,(x-4,y-2),(x+5,y+2))
            _greens(p,56,32,19,10,66,r)
        if version==5:
            for j in range(24):
                x,y=r.uniform(49,106),r.uniform(30,56)
                p.line('#FDF2CD',2,(x-11,y+3),(x,y-4),(x+5,y))
                p.line('#F28528',2.1,(x+5,y-6),(x+8,y+3))
            _greens(p,74,35,32,14,106,r)
        for i,c in enumerate('KAMUKURA'):
            x=64+i*4
            p.bar(x,13,x+2,15,RED if c=='A' else NAVY)
    else:
        if not version:
            p.poly('#8D431C',(35,38),(86,24),(115,48),(65,68))
            p.poly('#CA7221',(36,35),(86,20),(114,45),(65,63))
            p.poly('#F6B955',(38,35),(86,22),(111,44),(64,60))
            for i in range(160):
                a,b=r.random(),r.random()
                p.dot(39+a*46+b*25,35-12*a+24*b,1.33,r.choice(('#DD8439','#A75D15','#FFDB88')),.85)
        elif version in (1,2):
            for i in range(10):
                x,y=r.uniform(49,95),r.uniform(29,49)
                p.line('#8B3814',8,(x-8,y),(x+1,y+4),(x+13,y+1))
                p.line('#D78842',5,(x-8,y-1),(x+1,y+2),(x+13,y-1))
                p.line('#FFCE81',1.8,(x-6,y-1),(x+2,y+3))
        _greens(p,108,34,16,8,33,r)
        if version==2:
            _greens(p,91,54,17,8,32,r)
            p.poly('#FFE891',(91,29),(103,19),(115,29))
    p.arc(80,42,66,31,50,140,'#557489',1.3)


def _takoyaki(p,version,r):
    akashi=version==1
    p.poly('#0E1623',(4,36),(133,16),(158,62),(24,91))
    p.poly('#C58D51' if akashi else '#5A625F',(4,30),(133,10),(158,57),(24,86))
    p.poly('#E8BB78' if akashi else '#262D30',(8,32),(132,13),(154,55),(25,82))
    if akashi or version==4:
        p.dot(35,21,29,'#171824',13)
        p.dot(35,19,26,'#D5B589',12)
        p.dot(35,19,23,'#75421F',10)
        _greens(p,41,18,6,3,4,r)
    for j in range(2):
        for i in range(4):
            x,y=29+30*i+12*j,40-5.6*i+24*j
            _crumb(p,x,y,15,r)
            if version in (0,3,4):
                p.arc(x+1,y,13,11,188,353,'#79371A',4)
                if version==3:
                    p.poly('#5C2C1D',(x-11,y-6),(x-4,y-12),(x+10,y-8),(x+10,y),(x-6,y+3))
                    p.arc(x+1,y,13,11,208,319,'#AE6642',1.7)
                else:
                    _greens(p,x,y-9,8,4,16 if version==4 else 9,r)
            else:
                p.arc(x,y-2,11,9,195,282,'#FFE6A0',3)


def _set_meal(p,version,r):
    p.bar(5,14,154,90,'#582919',7)
    p.bar(6,10,153,87,'#B65629',7)
    p.bar(9,13,150,84,'#342327',5)
    _plate(p,91,38,48,23,'#356576')
    _greens(p,116,32,13,8,13,r)
    if version:
        for x,y,z in ((70,32,10),(86,28,9),(99,31,11),(82,43,10),(64,43,8)):
            _crumb(p,x,y,z,r)
        p.poly('#DFA62A',(104,47),(113,37),(121,46))
        p.line('#FFF48C',3,(104,46),(120,46))
    else:
        p.poly('#494032',(53,42),(80,25),(111,29),(100,42),(78,49))
        p.poly('#EF9256',(54,40),(80,24),(112,27),(99,38),(79,46))
        for i in range(6):
            p.line('#FFCA8C',1.6,(72+i*6,29-i*.7),(77+i*4,43-i*1.4))
        p.line('#7D4B2D',1.6,(61,42),(78,45),(97,39))
        p.dot(109,43,6,WHITE,4)
    _bowl(p,39,60,26,14,'#F0DA99')
    _rice(p,39,58,22,11,r)
    _bowl(p,117,65,23,12,'#A75324',True)
    _greens(p,122,64,7,3,5,r)
    _plate(p,77,68,12,7)
    for i in range(3):
        p.dot(72+5*i,68,3,'#F8BD39',2)
    _plate(p,27,29,12,8)
    p.bar(20,25,34,33,'#E5991B',2)
    p.line('#FBE885',2,(21,27),(32,27))


def _tempura(p,version,r):
    x=64 if version else 80
    _bowl(p,x,57,52,25,'#FFE6B2',True)
    _rice(p,x,55,44,17,r)
    p.line('#5E7331',12,(x-19,58),(x-40,24))
    p.line('#B4AE48',4,(x-20,56),(x-40,21))
    _prawn(p,x-12,49,x+1,9,r)
    _prawn(p,x+8,49,x+37,13,r)
    for u,v,w in ((x+22,46,14),(x-23,47,11),(x-13,61,12),(x+9,60,13)):
        _crumb(p,u,v,w,r)
    p.poly('#2B4232',(x+12,62),(x+34,33),(x+44,48),(x+20,67))
    p.line('#A59448',2,(x+14,61),(x+40,45))
    p.arc(x,56,51,28,25,146,'#DBAA60',1.4)
    if version:
        p.dot(124,60,34,'#1F1511',30)
        p.dot(124,57,34,'#A94225',29)
        p.dot(124,57,32,'#160F10',27)
        for i in range(27):
            a=r.randrange(360)
            p.arc(124+r.uniform(-7,7),56+r.uniform(-6,6),r.uniform(14,20),r.uniform(10,15),
                  a,a+226,r.choice(('#D8BF94','#EED8BA','#95815D')),1.65)
        for i in range(14):
            a=r.uniform(-10,10)
            p.line('#25312B',1.7,(119+a,51),(129+a,62))


def _sushi_dish(p,version,r):
    p.bar(6,19,155,88,'#37191B',23)
    p.bar(4,12,154,83,'#AF2822',24)
    p.bar(7,15,151,80,'#241B1C',22)
    for u in range(14,144,6):
        p.poly('#4A8028',(u,47),(u+2,35+r.randint(-7,6)),(u+6,47))
    if not version:
        for i in range(8):
            x,y=30+32*(i%4),31+30*(i//4)
            hue=('#D95448','#E9986D','#F6F5CC','#F08B4D','#F0AA35','#BD503D','#EA6A45','#25312F')[i]
            _rice(p,x,y+3,13,9,r)
            p.poly(hue,(x-14,y-4),(x+7,y-12),(x+14,y+2),(x-12,y+9))
            for u in range(3):
                p.line('#FED2A2',1.4,(x-10+u*7,y-4-u*1.6),(x-4+u*7,y+5-u*1.6))
            if i==7:
                p.dot(x,y,14,'#233330',10)
                p.dot(x,y-3,12,'#DC5122',7)
                _flecks(p,x,y-3,11,6,24,('#AB3219','#F58922','#F7AD3D'),r,1.45)
            if i==4:
                p.bar(x-3,y-12,x+2,y+9,'#203431')
    else:
        for i in range(8):
            x,y=30+32*(i%4),33+30*(i//4)
            p.dot(x,y+2,13,'#0E1816',12)
            p.dot(x,y-2,13,'#24332F',11)
            _rice(p,x,y-2,10,8,r)
            p.dot(x,y-2,5,'#DF5D43' if i<4 else '#699933',4)
            p.dot(x+2,y-4,2.3,'#F7B658')


def _steak(p,version,r):
    if not version:
        _bowl(p,80,49,65,30,'#FFF0C1',True)
        _rice(p,80,46,53,22,r)
        for i in range(15):
            x,y=42+17*(i%5)+r.uniform(-3,3),30+12*(i//5)
            p.poly('#6D2E18',(x-10,y),(x-2,y-8),(x+10,y-4),(x+9,y+7),(x,y+10),(x-9,y+6))
            p.poly('#B35C26',(x-9,y),(x-2,y-7),(x+11,y-3),(x+7,y+5),(x-5,y+5))
            p.line('#E49948',2,(x-6,y),(x+2,y-4),(x+9,y-1))
        _greens(p,80,30,19,8,32,r)
        _flecks(p,80,45,43,18,44,('#F2D38B','#E3BB69'),r,.86)
    else:
        p.bar(2,26,157,83,'#7D2816',18)
        p.bar(4,18,155,79,'#D55B27',17)
        p.bar(11,18,148,75,'#0F1917',17)
        p.bar(14,21,145,71,'#392E25',15)
        for i in range(29):
            p.dot(r.uniform(26,130),r.uniform(34,61),8,r.choice(('#719333','#C0C348','#DFD57B')),5)
        for i in range(6):
            x,y=27+16*i,23+abs(i-3)*2
            p.poly('#70351A',(x-3,y),(x+9,y-3),(x+26,y+32),(x+13,y+37))
            p.poly('#C87B4D',(x,y+2),(x+8,y),(x+23,y+30),(x+13,y+33))
            p.poly('#CB5540',(x+2,y+6),(x+7,y+4),(x+20,y+29),(x+15,y+29))
            for u in (9,18,26):
                p.line('#743A22',1.5,(x+u*.5,y+u),(x+8+u*.5,y+u-2))
        p.poly('#E39E28',(117,36),(137,21),(142,43))
        p.line('#FCE985',2,(117,36),(127,26),(137,21))
        _greens(p,129,58,10,4,10,r)


def _dish(p,key,v,x,y,scale):
    """Keep all noise local so changing a single sign cannot reseed another."""
    p.local(x,y,scale)
    r=Random(3271+v)
    if key in ('udon','ramen'):
        _noodles(p,key=='ramen',v,r)
    else:
        dict(curry=_curry_dish, tako=_takoyaki, kanku=_set_meal,
             tendon=_tempura, sushi=_sushi_dish, beef=_steak)[key](p,v,r)
    p.local()


# Captions are category or dish names. Do not print unverified combo deals,
# seasonal availability, prices, opening times or card privileges.
MENU = {
    'curry': (('ビーフカレー','Beef Curry'),('カツカレー','Pork Cutlet Curry'),
              ('海老フライカレー','Fried Prawn Curry')),
    'udon': (('きつねうどん','Kitsune Udon'),('牛肉うどん','Beef Udon')),
    'tako': (('ねぎ味たこ焼','Green Onion Takoyaki'),('明石焼','Akashiyaki'),
             ('しょう油味たこ焼','Soy Sauce Takoyaki'),('ソース味たこ焼','Sauce Takoyaki'),
             ('ねぎポン酢味','Green Onion & Ponzu')),
    'kanku': (('鮭の塩焼','Grilled Salmon'),('鶏の唐揚げ','Fried Chicken')),
    'ramen': (('おいしいラーメン','Oishii Ramen'),
              ('小チャーシュー煮玉子ラーメン','Chashu & Egg Ramen'),
              ('チャーシューラーメン','Chashu Ramen'),('煮玉子ラーメン','Seasoned Egg Ramen'),
              ('ねぎキムチラーメン','Onion & Kimchi Ramen'),('野菜いっぱいラーメン','Vegetable Ramen')),
    'tendon': (('江戸前天丼','Edomae Tendon'),('半之助めしと蕎麦','Tempura & Soba')),
    'sushi': (('にぎり寿司','Nigiri Sushi'),('巻き寿司','Maki Sushi')),
    'beef': (('ハラミ丼','Skirt Steak Bowl'),('黒毛和牛ステーキ','Wagyu Steak')),
}


def _waves(p,y,n,w,h,f):
    # Interlocking seigaiha on the sushi lacquer and udon panels.
    for j in reversed(range(n)):
        for i in range(-1,int(w/h)+2):
            x=h*(i+.5*(j%2))
            for z in (.20,.32,.44):
                p.arc(x,y+j*h*.35,z*h,z*h,190,350,f,.72)


def _udon_portrait(v):
    # The Mugimaru menu close-up in Jay & Meg's article shows the beef
    # and kitsune sets with seasoned rice, on an apricot seigaiha ground.
    # Keep the foot strip decorative, without dietary or allergen claims.
    p=_Panel(130,190,'#EB6331')
    for y in range(155):
        t=y/154
        p.bar(0,y,130,y+1,(round(255-30*t),round(228-153*t),round(199-161*t)))
    _waves(p,3,33,130,14,'#FFD19B')
    r=Random(501)
    if v<3:
        p.local(-6,-1,.82)
        _bowl(p,42,21,40,20,'#F9E4A9',True)
        _rice(p,42,20,35,17,r)
        _flecks(p,42,20,33,14,85,('#E9CE78','#A9834F','#E3782F','#65802B'),r,1.52)
        _greens(p,48,17,13,8,9,r)
        p.local()
        p.dot(108,13,7,RED)
        p.ink((103,8,113,18),'温',WHITE)
        p.ink((116,9,128,16),'Hot',RED,FONT)
        _dish(p,'udon',v,-3,35,.87)
        ja,en=MENU['udon'][v] if v!=2 else ('牛ぶっかけうどん','Beef Bukkake Udon')
        p.ink((3,102,min(124,9+14*len(ja)),119),ja+'と',BLACK,JA,WHITE,1.45)
        p.ink((3,119,116,134),'かやくご飯のセット',BLACK,JA,WHITE,1.3)
        caption=en+' with Kayaku Rice'
    else:
        _dish(p,'udon',3,36,4,.64)
        _bowl(p,45,85,44,24,'#FFFBDD',True)
        _rice(p,45,82,40,20,r)
        if v==3:
            for i in range(15):
                a=2*pi*i/15
                p.line('#2F3522',2,(45+36*cos(a),82+15*sin(a)),(46,79))
            _flecks(p,45,83,19,9,100,('#DD525E','#EF7C7B','#EC9689'),r,2.7)
            _greens(p,48,75,10,6,14,r)
        else:
            _flecks(p,45,81,35,16,143,('#E9AE36','#EDB212','#FCEFA2','#FFE883'),r,3.1)
            for i in range(5):
                x=24+i*10
                if v==5:
                    p.line('#904715',10,(x,72),(x+5,87))
                    p.line('#DC963F',7,(x,72),(x+4,84))
                else:
                    p.arc(x,79+i%2*4,10,8,27,288,'#AA4B1B',3.5)
            _greens(p,60,73,10,6,14,r)
        name,caption=(('ねぎとろ丼','Tuna & Udon'),('あんかけ牛とじ丼','Beef, Egg & Udon'),
                      ('あんかけチキンかつ丼','Chicken Cutlet & Udon'))[v-3]
        p.ink((4,101,min(126,5+15*len(name)),118),name,BLACK,JA,WHITE,1.45)
        p.ink((4,119,95,134),'うどんセット',BLACK,JA,WHITE,1.3)
    p.ink((5,138,124,149),caption,WHITE,FONT,'#713621',.5)
    p.bar(0,154,130,190,'#221F1E')
    p.bar(0,154,130,158,RED)
    p.line(GOLD,.65,(5,174),(125,174))
    p.ink((5,162,43,171),'自家製麺','#FFDA99',JA)
    p.ink((5,177,80,186),'KINEYA MUGIMARU',WHITE,NARROW)
    for i in range(7):
        x=52+11.5*i
        p.dot(x,166,4.4,'#E9B164')
        p.arc(x,164,3,4,5,175,'#732F20',1.45)
        p.line('#732F20',.7,(x-2.7,164),(x+2.7,164))
    _word(p,'杵屋麦丸',86,176,40,11,WHITE,1.24)
    return p.finish()


def _screen(key,v):
    ja,en=MENU[key][v]
    p=_Panel(240,135,WHITE)
    if key=='curry':
        p.bar(0,0,240,135,('#FBEEE0','#F6E6C3','#FAECD7')[v])
        p.bar(0,0,240,22,'#9F2027')
        p.ink((8,3,107,20),'San Marco',WHITE,ITALIC)
        p.ink((131,7,233,16),'CURRY HOUSE','#FAD178',SERIF)
        _dish(p,key,v,1,28,.94)
        p.ink((150,50,234,69),ja,'#491B0F',MINCHO)
        p.line('#A47733',1,(151,75),(232,75))
        p.ink((152,80,232,91),en,'#924333',SERIF)
    elif key=='udon':
        p.bar(0,0,240,135,('#E7753E','#D24B22')[v])
        _waves(p,6,13,240,24,'#FCA56A')
        _dish(p,key,v,36,-7,1.13)
        p.bar(0,112,240,135,'#272121')
        p.ink((9,116,132,130),en,WHITE,FONT)
        p.ink((152,117,231,129),'自家製麺 杵屋麦丸','#FFD8A5',JA)
        p.ink((6,79,155,112),ja,BLACK,JA,WHITE,1.9)
        p.dot(19,19,12,RED)
        p.ink((11,10,27,27),'温',WHITE)
    elif key=='tako':
        p.bar(0,0,240,135,('#133250','#2A3F61','#101D32','#182B4F','#244060')[v])
        for z in range(-2,6):
            p.arc(81,162+z*7,233,142,208,320,'#315574',1.3)
        _dish(p,key,v,0,-2,1.40)
        p.ink((239-23*len(ja),95,235,129),ja,'#1A2032',JA,WHITE,2)
        p.ink((7,4,8+6*len(en),16),en,WHITE,SERIF)
    elif key=='kanku':
        p.bar(0,0,240,135,('#FFF6E3','#F7EBD1')[v])
        p.bar(0,0,240,5,'#B63526')
        _dish(p,key,v,1,12,1.08)
        p.ink((9,113,156,128),en,'#5C381C',SERIF)
        for j,c in enumerate(ja):
            p.ink((184,10+23*j,205,31+23*j),c,'#32241A',MINCHO)
        p.bar(213,12,232,87,'#BA3328',3)
        for i,c in enumerate('関空食堂'):
            p.ink((215,16+17*i,230,31+17*i),c,WHITE,JA)
    elif key=='ramen':
        p.bar(0,0,240,135,('#F9F8F0','#FFF1E6','#FBF1D8','#F9F8F0','#FFF3EB','#F6F6E6')[v])
        p.dot(96,61,94,'#EAE7DF',51)
        _dish(p,key,v,14,0,1.08)
        p.ink((171,9,233,22),'KAMUKURA',RED,FONT)
        p.ink((8,110,146 if v else 123,127),ja,BLACK,MINCHO)
        p.ink((156 if v else 160,114,233,125),en,'#A13119',SERIF)
    elif key=='tendon':
        p.bar(0,0,240,135,('#0C1729','#162435')[v])
        p.bar(6,6,27,28,'#AC2A28')
        p.ink((9,9,25,25),'蕎' if v else '天',WHITE,MINCHO)
        _dish(p,key,v,2,-2,1.05)
        p.ink((175,13,229,28),'日本橋',GOLD,MINCHO)
        p.ink((169,34,235,50),'金子半之助',WHITE,MINCHO)
        p.line(GOLD,1,(173,58),(232,58))
        p.ink((176,65,229,76),'TEMPURA',GOLD,SERIF)
        p.ink((6,104,6+18*len(ja),127),ja,WHITE,MINCHO)
        p.ink((239-5*len(en),113,234,125),en,'#EACDA1',SERIF)
    elif key=='sushi':
        p.bar(0,0,240,135,'#201B1C')
        _waves(p,7,15,240,26,'#38312C')
        p.arc(214,22,46,41,0,360,GOLD,1)
        p.arc(210,20,46,41,0,360,'#BF8533',3)
        _dish(p,key,v,19,15,1.15)
        p.ink((9,6,20+22*len(ja),26),ja,WHITE,MINCHO)
        p.ink((13,115,110,128),en,GOLD,SERIF)
        p.ink((140,115,230,127),'すし処 西屋',WHITE,JA_BOOK)
    else:
        p.bar(0,0,240,135,('#24181A','#1E1717')[v])
        p.poly('#8D2221',(0,0),(89,0),(44,135),(0,135))
        p.line(GOLD,1,(97,0),(52,135))
        _dish(p,key,v,41,10,1.18)
        p.ink((5,6,10+19*len(ja),30),ja,WHITE,JA,BLACK,1.2)
        p.ink((9,113,9+8*len(en),128),en,WHITE,NARROW)
        p.ink((174,111,233,127),'元気商店',GOLD,JA)
    return p.finish()


def _paper(key):
    p=_Panel(144,232,'#FAF3DE')
    (a,b),(c,d)=MENU[key][:2]
    if key=='curry':
        # Alternating illustrations and fine gilt corner knots on cream.
        for k in (4,8):
            p.line('#BF904D',.8,(k,k),(143-k,k),(143-k,231-k),(k,231-k),(k,k))
        for x in (9,134):
            for y in (9,222):
                p.arc(x,y,6,6,0,360,'#AC7435',.85)
                p.dot(x,y,1.5,'#AD7439')
        p.ink((45,15,100,30),'MENU','#59351C',SERIF)
        p.ink((34,34,109,49),'San Marco','#BD1D2C',ITALIC)
        for i,(ja,en) in enumerate(MENU[key]):
            y=52+i*56
            _dish(p,key,i,10 if i==1 else 62,y,.46)
            x=81 if i==1 else 11
            p.ink((x,y+11,x+51,y+22),ja,'#492D17',MINCHO)
            p.ink((x,y+25,x+49,y+32),en,'#8C5324',SERIF)
            p.line('#AE8B56',.9,(15,y+47),(129,y+47))
    elif key=='udon':
        p.bar(0,0,144,232,'#DF6C32')
        _waves(p,7,28,144,24,'#FBA56A')
        p.bar(0,0,144,27,'#291F1A')
        p.ink((8,9,52,20),'自家製麺',WHITE)
        _word(p,'杵屋麦丸',56,3,79,22,WHITE,1.15)
        _dish(p,key,0,0,25,.83)
        _dish(p,key,1,13,123,.82)
        for i,(ja,en) in enumerate(MENU[key]):
            y=91+94*i
            p.ink((6,y,115,y+22),ja,BLACK,JA,WHITE,1.4)
            p.ink((10,y+24,79,y+33),en,WHITE,FONT)
    elif key=='tako':
        p.bar(0,0,144,232,'#152B43')
        for i in range(14):
            p.arc(23,259+i*7,193,168,225,344,'#335D75',1.3)
        p.poly(RED,(0,0),(144,0),(126,43),(0,43))
        _word(p,'たこ昌',10,3,77,36,WHITE,1.25)
        p.ink((91,9,127,19),'たこ焼割烹',WHITE)
        p.ink((90,22,126,33),'Takomasa',WHITE,SERIF)
        for i,(ja,en) in enumerate(MENU[key][:2]):
            y=43+90*i
            _dish(p,key,i,7,y+8,.8)
            p.ink((133-15*len(ja),y+68,138,y+86),ja,NAVY,JA,WHITE,1.5)
            p.ink((6,y+3,7+len(en)*4.55,y+13),en,WHITE,SERIF,NAVY,.65)
    elif key=='kanku':
        p.bar(4,5,139,226,'#CFB38A')
        p.bar(6,7,137,224,'#FFF9E8')
        p.dot(23,24,11,'#B82F20')
        p.ink((16,17,30,31),'食',WHITE)
        _word(p,'関空食堂',37,11,96,26,'#342216')
        p.ink((31,41,114,50),'KANKU SHOKUDO','#9C301A',SERIF)
        for i,(ja,en) in enumerate(MENU[key]):
            y=51+84*i
            _dish(p,key,i,22,y,.72)
            for j,t in enumerate(ja):
                p.ink((10,y+11+12*j,21,y+22+12*j),t,'#492213',MINCHO)
            p.ink((39,y+68,116,y+78),en,'#793B23',SERIF)
    elif key=='ramen':
        p.bar(0,0,144,232,'#FAFBF5')
        p.bar(0,0,144,5,'#AC2030')
        p.ink((12,14,132,32),'KAMUKURA',NAVY,FONT)
        p.ink((16,36,128,44),'SOUP WITH NOODLES','#98501D',JA_BOOK)
        _dish(p,key,1,-4,49,.95)
        p.ink((10,141,135,154),c,NAVY,MINCHO)
        p.ink((24,158,121,167),d,'#B12929',SERIF)
        p.line('#C3B8A2',1,(7,173),(137,173))
        _dish(p,key,0,2,180,.48)
        p.ink((76,190,139,201),a,NAVY,JA)
        p.ink((79,204,133,212),b,RED,SERIF)
    elif key=='tendon':
        p.bar(0,0,144,232,'#19191D')
        p.line(GOLD,1,(6,4),(6,227))
        p.line(GOLD,1,(137,4),(137,227))
        p.ink((54,10,88,20),'日本橋',GOLD,MINCHO)
        _word(p,'金子半之助',13,23,116,26,'#FFE1A2',1.13)
        _dish(p,key,0,4,49,.85)
        p.ink((21,133,122,154),a,WHITE,MINCHO)
        p.ink((25,160,118,171),'EDOMAE TENDON',GOLD,SERIF)
        p.line('#785D35',.9,(19,179),(125,179))
        _dish(p,key,1,7,184,.4)
        p.ink((71,194,134,204),c,WHITE,JA_BOOK)
        p.ink((75,208,130,215),d,GOLD,SERIF)
    elif key=='sushi':
        p.bar(0,0,144,232,'#201D1B')
        _waves(p,7,32,144,22,'#39302A')
        for x,y,r in ((134,15,53),(-9,145,39),(132,246,49)):
            for z in (0,3,7):
                p.arc(x,y,r+z,r+z,0,360,'#C98D36',2.1 if not z else .8)
        _word(p,'すし処',12,18,49,17,WHITE,1.14)
        _word(p,'西屋',60,6,69,34,WHITE,1.34)
        p.ink((26,44,118,55),'SUSHI NISHIYA',WHITE,SERIF)
        for i,(ja,en) in enumerate(MENU[key]):
            y=60+83*i
            _dish(p,key,i,11,y,.76)
            p.ink((11,y+66,72,y+79),ja,WHITE,MINCHO)
            p.ink((77,y+68,133,y+78),en,GOLD,SERIF)
    else:
        # Steak shop has dark food cards with ivory printed descriptions.
        p.bar(0,0,144,232,'#FBF3E3')
        p.bar(0,0,144,34,'#221B1B')
        p.bar(8,7,32,27,'#BE2920')
        p.ink((10,10,30,24),'泉州',WHITE)
        _word(p,'元気商店',35,3,100,28,WHITE,1.22)
        p.bar(6,40,137,119,'#221B1B')
        _dish(p,key,1,8,38,.79)
        p.ink((10,124,133,140),c,BLACK,MINCHO)
        p.ink((10,145,94,155),d,'#9D2F1D',SERIF)
        p.bar(6,166,81,222,'#221B1B')
        _dish(p,key,0,5,170,.48)
        p.ink((85,178,138,192),a,BLACK,JA)
        p.ink((86,195,137,204),b,'#9D2F1D',SERIF)
    return p.finish()


def signs() -> dict[str, Image.Image]:
    art = {}
    for key in WIDTH:
        art['food_lit_'+key] = _fascia(key)
        art['food_lcd_'+key] = _screen(key,0)
        art['food_lcd_'+key+'_b'] = _screen(key,1)
        art['food_print_'+key] = _paper(key)
        for i in range(2,len(MENU[key])):
            art['food_lcd_'+key+'_'+chr(97+i)]=_screen(key,i).resize(
                (192,108),Image.Resampling.LANCZOS)
    # Separate single-dish cards below the San Marco counter (favy photo 9).
    for i,(ja,en) in enumerate(MENU['curry']):
        p=_Panel(92,148,('#FFF2DD','#F6EAD3','#FCDEB4')[i])
        p.bar(0,0,92,22,'#972B26')
        p.ink((8,3,84,19),'San Marco',WHITE,ITALIC)
        _dish(p,'curry',i,1,35,.556)
        p.ink((6,98,86,114),ja,'#5E2817',MINCHO)
        p.line('#B38540',1,(8,119),(84,119))
        p.ink((8,124,84,135),en,'#A33623',SERIF)
        art['food_print_curry'+str(i)]=p.finish()
    art['food_lcd_udon_v'] = _udon_portrait(1)
    art['food_lcd_udon_w'] = _udon_portrait(0)
    for code,variant in zip('bnek',(2,3,4,5)):
        art['food_lcd_udon_set_'+code]=_udon_portrait(variant).resize(
            (104,152),Image.Resampling.LANCZOS)
    art['food_lit_tendon_gold'] = _tendon_gold()
    return art
