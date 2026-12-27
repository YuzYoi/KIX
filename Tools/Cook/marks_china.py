"""Aircraft-specific enamel for 13 Aug 2026, gates 32, 33 and 36.

Flight/registration sources in fleet.sources(). All curves use the airframe's
own side projection. The references below establish both sides of each actual
airframe, including the right-to-left Chinese titles on two of them. Positions,
weathered colours and minor service marks are estimates. The paint on the
flight date is inferred. No downloaded photographs or logo files enter the app.

MU B-1049  https://www.airliners.net/photo/China-Eastern-Airlines/Airbus-A330-343/7847525
           https://www.airliners.net/photo/China-Eastern-Airlines/Airbus-A330-343/7900993
           https://www.flickr.com/photos/hitachi3_2c/55664925189/ (30 Oct 2026)
SC B-1746  https://www.airliners.net/photo/Shandong-Airlines-SDA/Boeing-737-85N/4359847
           https://www.airliners.net/photo/Shandong-Airlines-SDA/Boeing-737-85N/7113011
           https://uk.flightaware.com/photos/view/18758327-23c53039dcea06ec8401098e7389c312e0e3e3d4/all/sort/date/page/1
ZH B-20EU  https://www.airliners.net/photo/Shenzhen-Airlines/Boeing-737-8-MAX/8014435
           https://www.flickr.com/photos/152306945@N07/55206470495/ (30 Mar 2026, port)
           https://www.flickr.com/photos/146129273@N08/54741686088/ (KIX, starboard)
           https://www.flickr.com/photos/55168071@N03/54826980692/ (NRT, port)
Gold cowl detail cross-checked on sister MAX B-207D (19 Aug 2026):
           https://www.airliners.net/photo/Shenzhen-Airlines/Boeing-737-8-MAX/8161813
Identity references: www.ceair.com, www.sda.cn/static/imgs/logo.36d0f3b.png
and www.shenzhenair.com/szair_B2C/static/ued/images/header/logo_202511new.png.
The fuselage lettering, fin and nacelle lockups differ from those mastheads.
"""
from functools import lru_cache
from math import cos, sin, pi
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont


# Hull UVs run from the radome to the APU and from crown to keel.
LEGENDS = {'MU': (.274, .132, .428, .311),
           'SC': (.283, .108, .654, .301),
           'ZH': (.151, .102, .448, .307)}
LEGENDS_SIDE = {'MU': (.055, .128, .219, .431),
                'SC': (.076, .122, .276, .618),
                'ZH': (.074, .192, .102, .382)}

_MU_BLUE, _MU_RED = '20286F', 'D61C2C'
_SC_NAVY, _SC_ORANGE = '192E4D', 'E96526'
_ZH_RED, _GOLD = 'CA1028', 'E8BE7B'
_INK, _WHITE = '202634', 'D9DEE0'


def _curve(start, segments):
    """A line ends at (x,y), a cubic has two controls before that endpoint."""
    x, y = start
    yield start
    for seg in segments:
        if len(seg) == 6:
            u, v, w, h, a, b = seg
            for i in range(1, 24):
                t = i / 24
                r = 1 - t
                yield (r**3*x + 3*r*t*(r*u + t*w) + t**3*a,
                       r**3*y + 3*r*t*(r*v + t*h) + t**3*b)
        x, y = seg[-2:]
        yield x, y


def _pen(s, bounds=(0, 0, 100, 100), *, mirror=False):
    """Map a unit drawing to a chart. Mirroring here affects the motif only."""
    left, top, right, bottom = bounds
    if mirror:
        left, right = right, left
    dx, dy = (right-left)/100, (bottom-top)/100

    def path(color, start, *segments):
        s.poly(color, *((left+dx*x, top+dy*y) for x,y in _curve(start, segments)))
    return path


def _swallow(s, box=(46.9, 28.5, 91.1, 75.9)):
    # B-1049, short beak just inside the leading edge, open blue crescent
    # touching the red stroke at its waist. The two rear tips are unequal.
    p = _pen(s, box)
    p(_MU_RED, (0,42), (12,42), (14,42,14,41,16.5,38),
      (39,5), (42,1,44,0,49,0), (95,0),
      (55,13,30,36,30,59), (30,78,41,91,63,100), (46,100),
      (23,100,15,88,0,42))
    p(_MU_BLUE, (30,59), (30,45,59,37,100,36.4), (97,40.2),
      (70,44,48,53,48,62), (48,69,59,74,74,79.7), (75,81.4),
      (52,78,30,71,30,59))


def _mountain(s, box=(51.7, 36.0, 83.6, 76.6)):
    # SDA roundel. The two narrow negative spaces have
    # unequal heights and tapered lower ends, above a single solid baseline.
    p = _pen(s, box)
    p(_WHITE, (58,1), (49,7,42,14,42,28), (42,38,46,47,45,56),
      (44,71,34,80,16,85), (73,85), (82,81,89,73,89,61),
      (90,50,85,43,97,37), (99,40,100,45,100,50),
      (100,77.6,77.6,100,50,100), (22.4,100,0,77.6,0,50),
      (0,22.4,22.4,0,50,0), (53,0,55,0,58,1))
    p(_WHITE, (79,10), (75.5,8.3), (64,16,57,23,57,34),
      (57,48,65,59,48,78), (68,61,60,47,60,34),
      (60,23,69,16,79,10))
    p(_WHITE, (90,21.8), (88.2,19.6), (75,27,73,32,73,42),
      (73,55,79,64,65,79), (81,65,75,56,75,42),
      (75,32,80,28,90,21.8))


def _peng(s, box, color):
    """Gold roc, face to the nose. The three feathers run off the rudder."""
    p = _pen(s, box, mirror=True)
    p(color, (40,2.3), (52,8.8,65,0,78,0), (83,0,86,4,83.5,7),
      (94,5,101,12,100,20.3), (93,17.3,73,24.4,60.5,32.6),
      (85,24,100,35.4,100,49.5), (100,65.6,77.2,69.3,70.6,55.2),
      (78.8,52.8), (82.2,58,91.4,55.7,91.4,49.1),
      (91.4,34.8,74.7,33.3,32.6,49), (43.2,35.5,74.8,14.1,92.1,13.7),
      (87.4,8.8,71.2,21.1,68.6,13), (68.1,12.1,68.4,11.1,68.9,10.4),
      (71.6,12.7,81.7,12.3,78.8,8.5), (75.9,4.8,63.6,14.5,53.2,13.2),
      (45.4,12.1,41,8.5,40,2.3))
    p(color, (0,85), (8,87,12,86,17,79), (28,61),
      (32,54,34,52,41,49.6), (76,36.1,87.7,38.8,87.7,50.2),
      (79,52.8), (77.8,46,71,47.1,68,52), (43.1,90.5),
      (37.2,100.4,31.7,102.2,18.2,98.4), (20.5,95.5),
      (27.7,96,30.4,95.1,35.2,87.4), (59.8,50.4),
      (55,51.9,53.2,53.4,51.4,56.6), (31.1,87.6),
      (25.8,96.1,18,95,9,92.1), (11.2,88.9),
      (16.4,89.1,20.6,86.8,24.3,81), (41.7,56.2),
      (37.9,57,35.3,59.3,33.6,62.3), (20.2,82.8),
      (14.7,90.3,5.8,89.8,0,87.4))


def tail(code, colors, starboard, s):
    if code not in LEGENDS:
        return False
    # Port projection on either side. The foil UVs handle the reflection.
    base = {'MU': _WHITE, 'SC': _SC_NAVY, 'ZH': _ZH_RED}[code]
    s.d.rectangle((0, 0, s.w, s.h), fill='#'+base)
    if code == 'MU':
        _swallow(s)
    elif code == 'SC':
        _mountain(s)
    else:
        _peng(s, (56.2, 40.1, 101.3, 96.6), _GOLD)
    # Anti-erosion strip following the three stations of the leading edge.
    edge = {'MU':'374A63', 'SC':'B1C0C6', 'ZH':'D5D8D6'}[code]
    stations = ((76.2,0),(67.6,12.4),(31,71.5)) if code=='MU' else (
        (85.5,0),(76.4,12.4),(32,71.5))
    s.line(edge, 1.38, *stations)
    return True


def wingtip(code, colors, starboard, s):
    # Fitted to the actual chord at the decal height. Port and starboard
    # share one map. The gold feathers finish on this smaller airfoil.
    if code == 'MU':
        _swallow(s, (31.1, 22.5, 81.1, 76.8))
    elif code == 'SC':
        _mountain(s, (48, 47.2, 85.7, 77.5))
    elif code == 'ZH':
        _peng(s, (58.5, 48.7, 92, 82), _GOLD)
    else:
        return False
    return True


def skin(code, colors, s):
    if code not in LEGENDS:
        return False
    # Unstriped bellies. The curved fin fillet on SC only just meets the crown.
    s.d.rectangle((0, 0, s.w, s.h), fill='#'+_WHITE)
    if code == 'SC':
        s.poly(_SC_NAVY, (71,0), (90,0), (92,1.8), (86,3.3), (79,2))
    elif code == 'ZH':
        # The four strokes meet at the crown in front of the wing. Their
        # lower ends turn under the tail, across the narrowing aft sections.
        p = _pen(s)
        p(_GOLD, (41.7,0), (56.4,11,66.1,83,74,100),
          (100,100), (100,0))
        p(_ZH_RED, (45.2,0), (59.4,13,70.2,86.1,78.8,100),
          (100,100), (100,0))
        p(_GOLD, (49.3,0), (62.1,13.2,73,84.8,82.1,100),
          (100,100), (100,0))
        p('801424', (51.6,0), (63.6,12.9,74.3,85.3,84.2,100),
          (100,100), (100,0))
        p(_ZH_RED, (55.7,0), (66.5,14.9,76.5,81.3,87.7,100),
          (100,100), (100,0))
    return True


_FONTS = Path('/System/Library/Fonts')
_FACES = {'east': ('Supplemental/Arial Rounded Bold.ttf', 0),
          'sda': ('Optima.ttc', 2),
          'sz': ('Supplemental/Verdana Bold Italic.ttf', 0),
          'song': ('Supplemental/Songti.ttc', 1),
          'bold': ('Supplemental/Arial Bold.ttf', 0),
          'lean': ('Supplemental/Arial Bold Italic.ttf', 0)}


@lru_cache(maxsize=8)
def _font(face):
    name, idx = _FACES[face]
    return ImageFont.truetype(str(_FONTS/name), 204, index=idx)


def _ink(s, mask, color, box, reverse=False, shear=0):
    mask = mask.crop(mask.getbbox())
    if shear:
        w,h = mask.size
        mask = mask.transform((w+round(h*shear), h), Image.Transform.AFFINE,
                              (1, shear, -h*shear, 0, 1, 0), Image.Resampling.BICUBIC)
    x,y = s.xy(*box[:2])
    u,v = s.xy(*box[2:])
    mask = mask.resize((max(1,u-x), max(1,v-y)), Image.Resampling.LANCZOS)
    if reverse:
        mask = mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    s.im.paste('#'+color, (x,y), mask)


def _word(s, text, color, box, face, reverse=False, shear=0):
    font = _font(face)
    l,t,r,b = font.getbbox(text)
    mask = Image.new('L', (r-l+4,b-t+4))
    ImageDraw.Draw(mask).text((2-l,2-t), text, font=font, fill=255)
    _ink(s, mask, color, box, reverse, shear)


def _hanzi(s, word, box, starboard, *, mu=False):
    """Lettering on B-1049 and B-1746, including traditional 國 and 東.

    The right side reads from the nose towards the tail for both aircraft.
    Keep glyphs in nose-to-tail order, reversing each glyph, not the line.
    """
    step = 118 if mu else 147
    scale = 3
    mask = Image.new('L', ((100 + step*(len(word)-1))*scale, 100*scale))
    d = ImageDraw.Draw(mask)
    width = 11 if mu else 13

    def stroke(*points, w=width):
        pts = [(round((i*step+x)*scale), round(y*scale)) for x,y in points]
        d.line(pts, fill=255, width=round(w*scale), joint='curve')
        r = (w*scale-1)/2
        if mu:
            for x,y in (pts[0],pts[-1]):
                d.ellipse((x-r,y-r,x+r,y+r), fill=255)
        else:
            for x,y in (pts[0],pts[-1]):
                d.rectangle((x-r,y-r,x+r,y+r), fill=255)

    def rect(x,y,u,v,w=width):
        stroke((x,y),(u,y),(u,v),(x,v),(x,y),(u,y),w=w)

    if starboard:
        word = word[::-1]
    for i,ch in enumerate(word):
        if ch == '中':
            rect(9,21,91,69,w=12)
            stroke((50,6),(50,94),w=12)
        elif ch == '國':
            rect(6,7,94,94,w=10)
            stroke((19,30),(81,30),w=8)
            stroke((52,17),(55,40),(60,58),(69,72),(78,81),(82,73),w=8)
            stroke((69,17),(73,21),w=7)
            rect(23,42,44,61,w=8)
            stroke((20,76),(43,70),w=8)
            stroke((79,41),(72,55),(63,68),(51,79),w=8)
        elif ch == '東':
            stroke((7,14),(93,14),w=10)
            rect(13,30,87,64,w=10)
            stroke((14,47),(87,47),w=9)
            stroke((50,6),(50,94))
            stroke((42,65),(28,79),(6,91))
            stroke((58,65),(72,79),(94,91))
        elif ch == '方':
            stroke((44,6),(50,17))
            stroke((7,22),(93,22),w=12)
            stroke((34,25),(32,52),(25,72),(8,93),w=13)
            stroke((34,45),(84,45),(82,71),(78,85),(72,92),(50,92),w=12)
        elif ch == '山':
            stroke((8,15),(8,91),(92,91),(92,15),w=15)
            stroke((50,8),(50,90),w=15)
        elif ch == '航':
            stroke((27,6),(23,15),w=9)
            stroke((6,92),(10,78),(12,56),(12,17),(41,17),(41,89),(38,94),(29,94),w=10)
            stroke((26,29),(27,43),w=8)
            stroke((5,54),(46,54),w=9)
            stroke((26,63),(26,78),w=8)
            stroke((68,6),(71,16),w=10)
            stroke((53,20),(93,20),w=10)
            stroke((49,94),(56,84),(59,72),(59,38),(83,38),(83,88),(86,93),(93,93),(95,83),w=10)
        elif ch == '空':
            stroke((46,6),(53,15))
            stroke((10,31),(10,18),(90,18),(90,31))
            stroke((38,22),(32,38),(23,45),(9,48))
            stroke((61,23),(61,39),(65,44),(90,44))
            stroke((13,61),(87,61))
            stroke((50,62),(50,91))
            stroke((7,92),(93,92))
        elif ch == '公':
            stroke((21,11),(66,11),(77,29),(93,43),w=12)
            stroke((30,25),(20,39),(7,45),w=12)
            stroke((53,38),(22,88),(72,88),w=13)
            stroke((69,56),(90,92),w=13)
        elif ch == '司':
            stroke((11,9),(91,9),(91,86),(88,93),(78,93),w=12)
            stroke((7,30),(72,30),w=12)
            rect(14,51,66,89,w=12)
    _ink(s, mask, _MU_RED if mu else _SC_NAVY, box, starboard, .165 if starboard else .115)


def _sda(s, starboard):
    # The orange sash always comes from L1/R1. SDA reads in the normal
    # direction on either side so the overlap with the orange differs.
    p = _pen(s)
    p(_SC_ORANGE, (3.8,42), (10.2,29), (26,63,33,58,48,45),
      (63,30,73,18,84,35), (86.8,53.3), (73,37,68,46,54,58),
      (38.2,71.5,23.6,87.2,3.8,42))
    p = _pen(s, (38.7,9.2,98.1,88.4), mirror=starboard)
    p(_SC_NAVY, (31,5), (30,19), (27,11,21,9,16,13),
      (10,18,13,26,20,34), (31,46,32,56,29,70),
      (25,92,12,105,0,95), (.7,71), (4,82,11,89,18,82),
      (24,74,23.7,63,16,54), (6,42,3,30,7,18), (12,0,23,-2,31,5))
    p(_SC_NAVY, (34,4), (49,4), (68,4,72,29,66,55),
      (60,83,49,98,34,98), (27,98), (30,92,30,89,31,83),
      (37,14), (37.5,9,37,6,34,4), (43.7,16),
      (38.5,85), (41,86), (52,84,57,69,59,53),
      (61,32,59,15,47,15), (43.7,16), (34,4))
    p(_SC_NAVY, (60,98), (64,94,66,87,68,79), (80.4,11),
      (80.9,8,80.4,5,79.4,3), (88.5,3), (97,88),
      (98,93,99,96,100,98), (87.2,98), (90.4,93,90,88,89.1,82),
      (87.4,63), (77,63), (79,50), (86.5,50), (84.7,22), (79,50),
      (77,63), (72.6,86), (71,91,72,96,73,98), (60,98))



def _skyteam(s, starboard):
    # Circular stencil on the short space between the A330 visor and L1.
    bounds = (11.5, 49, 16.1, 80.2)
    p = _pen(s, bounds, mirror=starboard)
    navy = '444C71'
    p(navy, (16,42), (1,62,21,100,52,96), (81,95,101,69,90,43),
      (102,58,92,99,52,99), (14,100,2,62,16,42))
    for y in (42, 51, 60):
        p(navy, (18,y+8), (47,y+25,47,y-19,81,y-4),
          (61,y-22,43,y+25,18,y+8))
    # Arc lettering rather than a bar across the emblem.
    font = _font('bold')
    mask = Image.new('L', (900,900))
    for i,c in enumerate('SKYTEAM'):
        a = (i-3)*.389
        letter = Image.new('L',(220,220))
        d = ImageDraw.Draw(letter)
        d.text((110,110),c,font=font,fill=255,anchor='mm')
        letter = letter.rotate(-a*180/pi, resample=Image.Resampling.BICUBIC).resize((92,92))
        xy = round(404 + 394*sin(a)), round(404 - 394*cos(a))
        mask.paste(letter,xy,letter)
    _ink(s, mask, navy, (11.5,49,16.1,60.4), starboard)


def _star_alliance(s, starboard):
    # The five folded triangular planes are painted in neutral greys.
    p = _pen(s, (37,13,86,90), mirror=starboard)
    for i in range(5):
        a = i*2*pi/5
        def polar(x,y):
            return 50+x*cos(a)-y*sin(a), 50+x*sin(a)+y*cos(a)
        tip = polar(0,-50)
        left, right, mid = polar(-25,-24), polar(10,-16), polar(-4,-30)
        p('A7AFB3', tip, left, mid)
        p('7B838A', tip, mid, right)
        p('37434E', left, mid, right)


def side(code, colors, starboard, s):
    if code == 'MU':
        _skyteam(s, starboard)
        _hanzi(s, '中國東方航空', (30.7, 5.4, 94.1, 53.1), starboard, mu=True)
    elif code == 'SC':
        _sda(s, starboard)
    elif code == 'ZH':
        _star_alliance(s, starboard)
    else:
        return False
    return True


def title(code, colors, s, starboard=False):
    if code == 'MU':
        _word(s, 'CHINA EASTERN', _MU_BLUE, (2,21,97.7,96), 'east', starboard, .204)
    elif code == 'SC':
        _hanzi(s, '山東航空公司', (2, 6, 44.7, 78), starboard)
        _word(s, 'SHANDONG  AIRLINES', _SC_NAVY, (49.2, 35, 99, 90),
              'sda', starboard)
    elif code == 'ZH':
        # Both sides of the MAX use normal left-to-right Chinese.
        _word(s, '深圳航空', _INK, (3,14,29.5,78), 'song', starboard, .18)
        _word(s, 'Shenzhen Airlines', _INK, (34.4,17,98.5,83), 'sz', starboard)
    else:
        return False
    return True


def _cowl_seam(s, x, top, base):
    # Low contrast lap joint and two recessed fasteners.
    s.line('BCC1C3', 1.1, (x,top),(x,base))
    for y in (top+8,base-8):
        s.oval('9CA2A7', x, y, .58, 1.07)


def engine(code, colors, s, starboard=False):
    """Engine varnish is already filled with the colour of the adjacent rings."""
    if code not in LEGENDS:
        return False
    if code == 'MU':
        _cowl_seam(s, 16, 0, 100)
        _cowl_seam(s, 78.5, 0, 100)
        s.line('9FA8AC', 1.4, (42,37),(47,33),(55,33),(57,39),(57,58),
               (52,61),(43,58),(42,37))
        s.poly('565F66', (60,40), (64,40), (64,54), (60,54))
        s.poly('45505A', (54,82), (65,82), (65,95), (54,95))
        for j in range(3):
            s.line('91989D', 1.5, (45,44+j*5), (51,44+j*5))
        x,y = 19,80
    elif code == 'SC':
        _cowl_seam(s, 24, 0, 100)
        _cowl_seam(s, 79, 0, 100)
        s.line('AC8C84', 1.6, (4,23),(13,23),(14,38),(5,38),(4,23))
        s.line('868B90', 2.8, (5,32),(14,32))
        s.oval('AC6B68', 31, 38, 2.3, 4.7)
        s.oval(colors[2], 31, 38, 1.15, 2.3)
        for y0 in (26,31):
            s.line('A4ABA9', 1.5, (37,y0),(51,y0))
        x,y = 48,53
    else:
        # Leading edge at left on both cowls, mirrored by the geometry.
        _peng(s, (4.9, 16.6, 32.1, 69.1), 'DAB378')
        s.oval('A7A8A7', 75, 55, 2.6, 5.2)
        s.oval('848686', 75, 55, 1.2, 2.3)
        _word(s, 'LEAP-1B', 'AAABAD', (61.96,30.95,90.22,42.86), 'lean', starboard)
        s.oval('AA6561', 20, 80, 2.2, 4.7)
        s.oval(colors[2], 20, 80, 1.1, 2.4)
        # Fasteners just aft of the three feathers are visible on B-20EU.
        for pct in (42, 56.4):
            s.oval('A6A9AB', 35.4, pct, .93, 1.37)
        # At 92 x 42 texels each feather gap is only one sample wide.
        # Compensate for downsampling without a bright rim on the paint.
        coat = Image.new('RGB', s.im.size, '#'+colors[2])
        ink = s.im.filter(ImageFilter.UnsharpMask(.57*s.h/42, 88, 2))
        s.im.paste(ImageChops.darker(ink, coat))
        # Leave the full-height joint and its atlas gutters unfiltered.
        _cowl_seam(s, 52, 0, 100)
        x,y = 28,79
    # Red danger arrow is small relative to the intake ring.
    s.line('AE5452', 1.5, (x,y+5), (x,100))
    s.poly('AE5452', (x-3,y), (x+.6,y-4), (x+.6,y-1.3), (x+4,y-1.3),
           (x+4,y+1.3), (x+.6,y+1.3), (x+.6,y+4))
    return True


def type_mark(code, colors, s):
    if code == 'MU':
        s.oval('425379', 5.2, 48, 4.3, 33)
        for j in range(3):
            s.line(_WHITE, 3, (1.7,49+j*6), (4.5,41+j*6), (8.4,35+j*6))
        _word(s, 'AIRBUS A330-300', '3C4B71', (11,26,99,71), 'bold')
    elif code in ('SC', 'ZH'):
        text = 'BOEING 737-800' if code=='SC' else 'BOEING 737 MAX 8'
        _word(s, text, _INK, (1.8,22,98.2,71.7), 'lean', shear=.381)
    else:
        return False
    return True
