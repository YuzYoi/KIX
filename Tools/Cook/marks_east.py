"""Four KIX aircraft, side-elevation artwork for the offline enamel cooker.

The flight and registration pairs belong to fleet._PARKED on 2026-08-13.
The photos below document the respective airframes, not a claim that each
picture was taken on the timetable date. Curves, feature sizes and shades
are estimates from photographs, not engineering drawings or licensed fonts.
All artwork is built here. No photos or third-party SVG files are packed.

CI B-18910  https://commons.wikimedia.org/wiki/Category:B-18910_(aircraft)
            files 55488043611, 55488515070, B-18910@HKG (20181001122109).
            https://www.china-airlines.com/tw/zh (plum, seal and lettering)
            https://en.wikipedia.org/wiki/File:China_Airlines.svg (seal detail)
HX B-LPJ    https://commons.wikimedia.org/wiki/Category:B-LPJ_(aircraft)
            NRT 2026-05-24 (port), HKG 2018-09-08 (starboard inscription).
UO B-KKQ    https://commons.wikimedia.org/wiki/Category:B-KKQ_(aircraft)
            6 Aug 2026 and UO622 31 May 2026, plus the KIX broadside
            https://ameblo.jp/jyotaki-2077/entry-12973214871.html
            https://www.hkexpress.com/en-HK/About-Us/Media-Centre/Gotta-Go-with-HK-Express
JX B-58552  https://v1images.com/images/51525 (10 Sep 2026, E. Cuperus)
            https://ameblo.jp/jyotaki-2077/entry-12970302223.html (JX823,
            KIX 20 Jun 2026), https://www.flickr.com/photos/156150482@N06/55297470389
            https://www.planespotters.net/airframe/airbus-a350-1000-b-58552-starlux-airlines/3xp5nz
"""

from math import cos, pi, sin

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


# Fractions of body length; height is measured down from the local crown.
# CI is aft of L2. The JX/UO type crosses actual windows, printed by fleet.
LEGENDS = {
    'CI': (.277, .192, .451, .344),
    'JX': (.218, .143, .432, .485),
    'HX': (.196, .026, .613, .250),
    'UO': (.146, .146, .397, .548),
}

_WHITE = 'D9DEE0'
_CI = '172E66'
_HX = 'A80E21'
_UO = '492064'
_JX = '34383E'


def _curve(start, *segments):
    """An artist's path: straight points or two handles and a point."""
    out = [start]
    for segment in segments:
        if len(segment) == 2:
            out.append(segment)
            continue
        x, y = out[-1]
        a, b, c, d, e, f = segment
        for i in range(1, 17):
            t = i / 16
            k = 1 - t
            out.append((k**3*x + 3*k*k*t*a + 3*k*t*t*c + t**3*e,
                        k**3*y + 3*k*k*t*b + 3*k*t*t*d + t**3*f))
    return out


def _board(s, box=(0, 0, 100, 100), *, reverse=False, width=100, height=100):
    """Project paths onto a physical chart. Reverse only a local inscription."""
    l, t, r, b = box
    if reverse:
        l, r = r, l

    def draw(ink, *path):
        s.poly(ink, *((l + x*(r-l)/width, t + y*(b-t)/height)
                      for x, y in _curve(*path)))
    return draw


def _wash(s, top, bottom, lo=0., hi=1.):
    # A real colour transition in paint. No baked lighting.
    stops = np.array([tuple(bytes.fromhex(c)) for c in (top, bottom)], dtype=float)
    u = np.clip((np.linspace(0, 1, s.h)-lo)/(hi-lo), 0, 1)
    strip = np.rint(stops[0] + u[:, None]*(stops[1]-stops[0])).astype('uint8')
    s.im.paste(Image.fromarray(strip[:, None, :]).resize((s.w, s.h)))


def _blossom(s):
    """Five asymmetric translucent petals, separate sepals and ink filaments."""
    _wash(s, 'E1E3E5', 'ADB3DE', .39, .94)
    # The lower 11% of the foil is hidden inside the barrel in profile.
    cx, cy = 61.4, 61.9
    scale = .886
    # The fin's physical chord is 1.221 times its height. Project the petals
    # and individual stamens in this metric plane, not in the atlas aspect.
    def local(angle, r=1, w=1):
        ca, sa = cos(angle), sin(angle)
        def point(x, y):
            return cx + scale*(x*w*ca-y*r*sa)/1.221, cy + scale*(x*w*sa+y*r*ca)
        return point

    # Small sepal tips show between the lower lobes in the Sydney photos.
    for angle, size in ((1.90, .94), (2.92, 1.01), (4.22, .97)):
        xy = local(angle, size)
        s.poly('BA2447', *(xy(x, y) for x, y in _curve(
            (-4, -16), (-2, -22, -5, -26, -2, -27),
            (-1, -30, 2, -27, 4, -28), (4, -24, 6, -22, 2, -15))))
    # Radial pigment pools and a narrow oxblood edge are confined to the
    # petal masks. Compute only the bounding rectangle of each petal.
    petals = ((-.072, 1.01, .98), (1.24, 1.05, .90), (2.39, .98, 1.01),
              (4.91, 1.04, .932), (3.638, .985, .944))
    for j, (angle, size, width) in enumerate(petals):
        point = local(angle, size, width)
        edge = _curve((-.4, 1), (-4, -2, -8, -5, -10, -12),
                      (-12.4, -16.8, -11.2, -23, -7.6, -25.3),
                      (-6.7, -26.8, -4.2, -26.2, -2.1, -26.8),
                      (.5, -27.7, 1.5, -26.1, 3.3, -26.2),
                      (9.7, -26.9, 12.3, -21.7, 10.5, -15.6),
                      (9.2, -8.3, 5.5, -3.9, -.4, 1))
        contour = [s.xy(*point(x, y)) for x, y in edge]
        x0, y0 = np.min(contour, axis=0)
        x1, y1 = np.max(contour, axis=0) + 1
        mask = Image.new('L', (x1-x0, y1-y0))
        ImageDraw.Draw(mask).polygon([(x-x0, y-y0) for x, y in contour], fill=255)
        v, u = np.ogrid[y0:y1, x0:x1]
        x = (100*u/s.w-cx)*1.221/scale
        y = (100*v/s.h-cy)/scale
        a = (cos(angle)*x+sin(angle)*y)/width
        b = (sin(angle)*x-cos(angle)*y)/size
        pigment = np.exp(-((a+1.7-j*.6)**2/66+(b-18.3)**2/87))
        shadow = np.clip((abs(a)*.68+b*.45-10.)/9., 0, 1)
        t = np.clip(.03 + .68*pigment + .67*shadow, 0, 1)
        rgb = np.array([249, 230, 230]) - t[:, :, None]*[12, 145, 102]
        s.im.paste(Image.fromarray(rgb.astype('uint8')), (x0, y0), mask)
        s.d.line(contour, fill='#CE4467', width=max(1, round(s.h*.004)), joint='curve')

    for j, r in enumerate((9.7, 7.4, 10., 8.9, 11., 9.5, 10.4, 8.1, 11.8, 7.6)):
        p = local(j*pi/5 + (.10 if j%2 else -.09))
        s.line('AF2340', .35, p(.8, -.7), p(-.35, -r*.39), p(.35, -r))
        s.poly('AB1638' if j%3 else 'CE2749',
               *(p(x, y-r) for x, y in _curve(
                   (-1.18, 1.05), (-2.99, -.1, -.83, -2.68, .97, -2.17),
                   (2.4, -.83, 1.5, 1.51, -1.18, 1.05))))
    s.star('F3E1CC', cx, cy, 3.45, n=5, aspect=1/1.221, ratio=.47)


def _bauhinia(p):
    """The five-lobed flame printed ahead of the Chinese titles."""
    for side in (-1, 1):
        def shape(ink, *segments):
            p(ink, *((50+side*x, y) for x, y in _curve(*segments)))
        shape(_HX, (0, 72), (10, 58, 18, 68, 24, 46),
              (30, 28, 49, 30, 50, 36), (38, 36, 49, 61, 28, 64),
              (20, 66, 10, 62, 0, 72))
        shape(_HX, (0, 74), (10, 66, 18, 66, 23, 79),
              (26, 87, 30, 95, 42, 95), (26, 103, 19, 95, 14, 87),
              (18, 85, 18, 77, 13, 77), (7, 76, 8, 83, 13, 83),
              (8, 90, 1, 79, 0, 74))
        shape(_HX, (0, 65), (18, 55, 23, 55, 19, 34),
              (26, 51, 19, 59, 0, 69))
    p(_HX, (50, 0), (51, 21, 66, 30, 63, 44), (63, 51, 59, 55, 50, 58),
      (41, 55, 37, 51, 37, 44), (34, 30, 49, 21, 50, 0))
    p(_WHITE, (50, 42), (57, 42, 57, 52, 50, 52), (43, 52, 43, 42, 50, 42))


def _ribbon(s):
    """Continuous drawn-out Hong Kong tail waves with the lower return curl."""
    s.im.paste('#AE1423', (0, 0, s.w, s.h))
    p = _board(s, (0., .8, 100., 94.8))
    red, gold, rim = 'AE1423', 'DB9E35', '9F3525'
    # Nest each band inside its predecessor. The stripes converge at the
    # crown, but remain separated all the way to the forward edge.
    p(gold, (65, 14.3), (87.8, 17.7, 95, 36, 75.3, 48.7),
      (60.1, 58.3, 43.6, 57.5, 25.3, 75.6), (20, 10))
    p(red, (65, 14.3), (87.6, 20.3, 88.4, 41.4, 33, 54.8), (20, 10))
    p(gold, (63.6, 14.9), (85.6, 19.6, 82.2, 41., 36.1, 50.1), (22, 11))
    p(red, (63.6, 14.9), (84.3, 21, 78.5, 37.2, 39.3, 46.3), (22, 11))
    p(gold, (62.1, 15.7), (80.2, 22.4, 75.3, 35., 41.2, 42.5), (22, 11))
    p(red, (62.1, 15.7), (76.2, 22.2, 73.3, 34.3, 43.6, 39.2), (22, 11))
    p(gold, (56.1, 20.5), (68.3, 18.1, 65.2, 30., 50.2, 32.7))
    p(rim, (23, 81), (46.5, 63, 70.2, 63, 68.5, 76.2),
      (67.7, 92, 41, 96.4, 45, 83.3), (46, 78.6, 50.7, 75.9, 55, 76.8),
      (45.7, 80.1, 53.5, 87.8, 59, 78.9),
      (62, 72, 48.2, 72.8, 23, 81))
    p(gold, (19, 83.5), (42, 67, 69.7, 60.1, 68.0, 75.3),
      (66.4, 90.5, 41.6, 95.7, 44.6, 82.4),
      (45.7, 78.4, 49.8, 75.6, 54, 76.5),
      (45.5, 80.4, 53.3, 86.9, 58.2, 78.9),
      (62.8, 68.2, 42.5, 72.4, 19, 83.5))


def _journey(p, white='EFEFEE'):
    # Winding ribbon and two detached squares. This is an upright e on
    # each side; mirroring the ribbon as a non-letter emblem reads backwards.
    p(white, (0, 36), (10, 21), (21, 32), (18, 46), (18, 56))
    p(white, (32, 94), (19, 85, 17, 62, 24, 42),
      (28, 27, 40, 5, 54, 1), (73, -6, 84, 12, 76, 34),
      (71, 50, 54, 62, 42, 65), (39, 60, 40, 51, 42, 45),
      (52, 41, 62, 28, 61, 22), (58, 15, 45, 25, 40, 39),
      (32, 57, 36, 76, 47, 77), (59, 79, 69, 73, 80, 64),
      (89, 81), (69, 101, 46, 104, 32, 94))
    p('29BBD5', (82.2, 61.1), (91.2, 52), (100, 68.5), (91.1, 77.2))


def _weave(s, width, height, *, left=0, right=None, offset=(0., 0.)):
    """Diagonal carbon tows in metres: adjacent runs alternate over/under.

    Contrast is kept modest across most of a tow. Small warm splice marks
    and wider alternating satin bands remain legible at the lower mips.
    """
    v, u = np.ogrid[:s.h, left:(right or s.w)]
    x = u.astype(np.float32)*(width/s.w) + offset[0]
    y = v.astype(np.float32)*(height/s.h) + offset[1]
    # The KIX and September side photographs show about sixteen diagonal
    # crossings across a full fin height and a staggered copper splice.
    a, b = (x+y)/.623, (x-y)/.623
    i, j = np.floor(a), np.floor(b)
    h, w = a-i, b-j
    over = (i+2*j) % 4 < 2
    length = np.where(over, h, w)
    cross = np.where(over, w, h)
    satin = (1. - (2*cross-1)**2)*5 + 3*length
    tone = (17 + 24*over + satin + 2*np.cos(3*pi*cross)
            - 4*(cross < .05)).astype('uint8')
    rgb = np.stack((tone, tone+1, tone+6), axis=-1)
    splice = (abs(h-.5) < .116) & (abs(w-.5) < .116)
    rgb[splice] = (147, 123, 83)
    return Image.fromarray(rgb)


def _night(s):
    # JX: the two ivory lozenges sweep aft on both sides of a dark fin.
    # Only the lower trailing corner returns to the white and bronze wrap.
    s.im.paste(_weave(s, 12.057, 9.874))
    p = _board(s)
    p(_WHITE, (24, 100), (55, 92, 82, 67, 100, 48), (100, 100))
    p('A47D51', (50, 100), (76, 93, 84, 80, 98, 68), (100, 100))
    p('E8E4D9', (52.9, 43.5), (60.1, 36.2), (66, 29.2, 66.7, 25.8, 71.4, 25.8),
      (83.5, 25.8), (80.5, 26.7, 79.4, 28.3, 76.1, 32.2),
      (69.3, 40.3), (66.7, 43.5, 65.2, 43.5, 62.4, 43.5))
    p('EFECE3', (48.5, 61.8), (52.1, 61.2, 54.8, 57.3, 58.6, 53.),
      (63.6, 47.), (65.4, 45., 67., 44.9, 69.7, 44.9),
      (79, 44.9), (66.6, 59.2), (64.6, 61.7, 62.4, 61.8, 59, 61.8))
    # Unequal beams of the compass, with the vertical beam the longest.
    for i in range(4):
        a = pi*i/4
        r = (6.9, 4.3, 9.2, 4.3)[i]
        def point(u, v):
            return 84.3+(u*cos(a)-v*sin(a))/1.221, 36.+u*sin(a)+v*cos(a)
        s.poly('F1EDE2', point(-r, 0), point(0, -1.2),
               point(r, 0), point(0, 1.2))


def tail(code, colors, starboard, s):
    if code == 'CI':
        _blossom(s)
    elif code == 'HX':
        _ribbon(s)
    elif code == 'UO':
        _wash(s, '43245F', '391C54')
        _journey(_board(s, (42.4, 39.7, 84.4, 78.1), reverse=starboard))
    elif code == 'JX':
        _night(s)
    else:
        return False
    return True


def carbon(code, colors, s):
    """The B-58552 side legend is dark woven paint on the white barrel."""
    if code != 'JX':
        return False
    mask = Image.new('L', s.im.size)
    d = ImageDraw.Draw(mask)
    # Chart spans .618–.760 of the A350-1000. Equal side bearings keep
    # the number off the third and fourth exits on both fuselage halves.
    numeral = [(1.7, 21), (8.9, 14.8), (15.6, 14.8), (15.6, 95),
               (8.1, 95), (8.1, 34.1), (1.7, 39.4)]
    d.polygon([s.xy(*point) for point in numeral], fill=255)
    for center in (30.6, 57.9, 85.2):
        for radius, level in ((1., 255), (.583, 0)):
            d.ellipse([s.xy(center-13.09*radius, 55.-40.3*radius),
                       s.xy(center+13.09*radius, 55.+40.3*radius)], fill=level)
    s.im.paste(_weave(s, .142*73.79, .563*6.09), (0, 0), mask)
    return True


def _star_title(p):
    # Broad, squared terminals. There is deliberately no crossbar on A.
    p(_JX, (9.8, 0), (9.8, 14), (3.8, 14),
      (1.6, 14, 1.5, 38, 3.7, 38), (7.1, 38),
      (11.8, 38, 11.3, 100, 7.1, 100), (0, 100),
      (0, 85), (6.95, 85), (9.1, 85, 9.1, 57, 6.8, 57),
      (3.7, 57), (-1.2, 57, -.9, 0, 3.68, 0))
    p(_JX, (10.75, 0), (20., 0), (20., 14), (16.4, 14), (16.4, 100),
      (14.4, 100), (14.4, 14), (10.75, 14))
    p(_JX, (18.2, 100), (23., 0), (24.9, 0), (29.4, 100),
      (27.1, 100), (23.8, 20), (20.25, 100))
    p(_JX, (30.4, 0), (36.5, 0), (40.5, 0, 40.9, 44, 37.1, 52),
      (40.1, 100), (37.6, 100), (34.2, 44), (35.7, 44),
      (38.7, 44, 38.5, 14, 36., 14), (32.4, 14), (32.4, 100), (30.4, 100))
    p(_JX, (41, 0), (43, 0), (43, 85), (49.1, 85), (49.1, 100), (41, 100))
    p(_JX, (49.9, 0), (51.9, 0), (51.9, 62),
      (51.9, 95, 57.4, 95, 57.4, 62), (57.4, 0), (59.4, 0),
      (59.4, 63), (59.4, 113, 49.9, 113, 49.9, 63))
    p(_JX, (60, 0), (62.5, 0), (65.2, 35), (67.9, 0), (70, 0),
      (66.3, 48), (70.5, 100), (68., 100), (65., 61),
      (62, 100), (59.9, 100), (63.9, 49))



# Optical widths in cap-height units. A low crossbar on A, flared end on L
# and the projecting head of N are quite visible even from the concourse.
_CAP = dict(A=116, C=91, H=94, I=20, N=105, R=87, L=71, E=77, S=79,
            O=108, G=101, K=89)


def _capital(p, ink, char):
    if char == 'I':
        p(ink, (0, 0), (20, 0), (20, 100), (0, 100))
    elif char == 'H':
        p(ink, (0, 0), (20, 0), (20, 41), (74, 41), (74, 0), (94, 0),
          (94, 100), (74, 100), (74, 54), (20, 54), (20, 100), (0, 100))
    elif char == 'N':
        p(ink, (0, 0), (25, 0), (88, 61), (88, 0), (105, 0), (105, 102),
          (101, 102), (28, 30), (28, 100), (11, 100), (11, 12))
    elif char == 'A':
        p(ink, (0, 100), (55, -3), (60, -3), (116, 100), (93, 100),
          (79, 73), (32, 73), (18, 100))
        p(_WHITE, (39, 60), (55, 29), (72, 60))
    elif char == 'R':
        p(ink, (0, 0), (39, 0), (79, 0, 88, 42, 50, 53), (87, 100),
          (63, 100), (22, 49), (32, 49), (57, 49, 60, 12, 34, 12),
          (20, 12), (20, 100), (0, 100))
    elif char == 'L':
        p(ink, (0, 0), (20, 0), (20, 87), (60, 87), (71, 82),
          (68, 100), (0, 100))
    elif char == 'E':
        p(ink, (0, 0), (74, 0), (71, 16), (65, 13), (20, 13), (20, 41),
          (67, 41), (65, 56), (59, 54), (20, 54), (20, 87), (66, 87),
          (77, 82), (74, 100), (0, 100))
    elif char == 'S':
        p(ink, (71, 20), (43, 5, 20, 10, 20, 22),
          (20, 39, 79, 39, 79, 71), (79, 101, 41, 110, 0, 94), (4, 76),
          (29, 93, 60, 93, 60, 77), (60, 58, 2, 58, 2, 27),
          (2, 1, 36, -10, 75, 5))
    elif char in 'CG':
        p(ink, (89, 21), (62, 6, 22, 8, 22, 51),
          (22, 90, 65, 96, 91, 79), (88, 96), (48, 112, 0, 95, 0, 51),
          (0, 7, 42, -12, 91, 5))
        if char == 'G':
            p(ink, (81, 54), (101, 54), (101, 93), (85, 97), (81, 94))
    elif char == 'O':
        p(ink, (54, -2), (126, -2, 126, 102, 54, 102),
          (-18, 102, -18, -2, 54, -2))
        p(_WHITE, (54, 10), (97, 10, 97, 90, 54, 90), (11, 90, 11, 10, 54, 10))
    elif char == 'K':
        p(ink, (0, 0), (20, 0), (20, 45), (68, 0), (88, 0), (42, 43),
          (89, 100), (64, 100), (20, 47), (20, 100), (0, 100))


def _caps(s, word, ink, box, reverse, tracking):
    # Mirror the complete Latin line in the second chart. The whole chart
    # flips once more on the starboard UV. Preserve nose/door offsets.
    left, top, right, bottom = box
    width = sum(_CAP.get(c, 24) + tracking for c in word) - tracking
    def x(u):
        return left + (right-left)*(1-u/width if reverse else u/width)
    u = 0
    for char in word:
        advance = _CAP.get(char, 24)
        if char != ' ':
            _capital(_board(s, (x(u), top, x(u+advance), bottom),
                            width=advance), ink, char)
        u += advance + tracking


def _china_title(s, reverse):
    _caps(s, 'CHINA AIRLINES', _CI, (1.2, 9., 92.6, 91), reverse, 16.6)
    # The small vertical cinnabar seal is aft of the lettering on both sides.
    # Interior strokes are simplified at a printed height of under one metre.
    s.oval('A62340', 96.8, 50, 1.91, 46)
    # Individual ivory cuts in the seal, read from CI's horizontal mark.
    # Preserve their chirality even though the seal moves across the title.
    def cut(*pts):
        s.line('E8B5BB', 1.61, *((96.8 + (-1 if reverse else 1)*x*.018,
                                  5. + y*.90) for x, y in _curve(*pts)))
    for x in (-29, 27):
        cut((x-18, 7), (x-18, 15, x+18, 15, x+18, 7))
        cut((x, 7), (x, 17))
    cut((-59, 27), (-29, 19), (-15, 23))
    cut((-55, 31), (-29, 25), (-13, 29))
    cut((-5, 33), (-5, 16), (39, 16))
    cut((4, 23), (20, 19), (47, 24))
    cut((4, 29), (22, 25), (58, 30))
    cut((-43, 33), (40, 33))
    cut((-52, 38), (55, 38))
    cut((0, 38), (1, 44, 32, 40, 32, 46), (32, 51, 19, 50, -40, 50))
    cut((-24, 54), (-66, 55, -66, 62, -34, 63), (-18, 64, -22, 72, -25, 91))
    cut((-53, 63), (-60, 86))
    cut((-55, 68), (-34, 68))
    cut((-56, 75), (-32, 75))
    cut((-59, 82), (-34, 82))
    cut((28, 53), (28, 60))
    cut((-7, 64), (28, 60), (65, 64))
    cut((3, 95), (6, 70), (6, 67, 43, 66, 43, 70), (48, 91))


def _hong_kong_title(s, reverse):
    _bauhinia(_board(s, (1.8, 3., 7.6, 96.)))
    # The reverse inscription reads 空航港香 left-to-right in the HKG
    # photograph. Keep each character upright and preserve their order
    # from the nose, unlike the continuous English inscription aft of it.
    for i, char in enumerate('香港航空'):
        x = 10.6 + 6.27*i
        s.type(char, _HX, (x, 13., x+4.5, 72.), 'cjk', reverse=reverse)
    # A single oversampled pixel of ink spread brings the built-in light
    # CJK face close to the weight of the painted characters.
    box = (*s.xy(10., 10.), *s.xy(34.5, 75.))
    s.im.paste(s.im.crop(box).filter(ImageFilter.MinFilter(3)), box[:2])
    _caps(s, 'HONGKONG AIRLINES', _HX, (42, 11, 98.6, 59), reverse, 11.5)


def _express_title(s):
    # Slim capitals followed by connected, much heavier lowercase. The first
    # e leads directly into x, and only p descends below the window line.
    def panel(x, w):
        return _board(s, (1+x*.25, 5, 1+(x+w)*.25, 94), width=w, height=68)
    p = panel(0, 88)
    p(_UO, (0, 2), (7, 2), (7, 22), (32, 22), (32, 2), (39, 2),
      (39, 48), (32, 48), (32, 28), (7, 28), (7, 48), (0, 48))
    p(_UO, (48, 2), (55, 2), (55, 22), (66, 22), (79, 2), (87, 2),
      (72, 25), (88, 48), (79, 48), (66, 28), (55, 28), (55, 48), (48, 48))
    p = panel(90, 88)
    p(_UO, (59, 24), (42, 40, 22, 45, 14, 33),
      (6, 20, 23, 6, 29, 12), (33, 17, 23, 22, 18, 22),
      (17, 25, 18, 31, 20, 33), (35, 31, 47, 18, 39, 7),
      (28, -8, 0, 2, 0, 27), (0, 56, 33, 60, 63, 34),
      (73, 48), (87, 48), (71, 25), (86, 2), (72, 2), (64, 15),
      (55, 2), (41, 2), (57, 25))
    p = panel(182, 45)
    p(_UO, (0, 6), (13, -3, 44, -3, 44, 25),
      (44, 40, 32, 52, 16, 49), (16, 38), (37, 41, 36, 5, 12, 12),
      (12, 67), (0, 67))
    p = panel(233, 30)
    p(_UO, (0, 11), (4, 3, 19, -1, 29, 2), (29, 13),
      (23, 12, 17, 12, 12, 16), (12, 48), (0, 48))
    p = panel(264, 42)
    p(_UO, (36, 35), (22, 42, 12, 38, 12, 26), (12, 13, 26, 8, 29, 13),
      (32, 18, 24, 21, 17, 22), (16, 26, 17, 30, 19, 33),
      (34, 30, 43, 22, 41, 13), (38, -7, 0, -4, 0, 27),
      (0, 47, 20, 56, 42, 45))
    for x in (310, 352):
        p = panel(x, 38)
        p(_UO, (35, 14), (29, 11, 13, 8, 13, 15),
          (13, 21, 37, 17, 37, 34), (37, 52, 15, 53, 1, 46),
          (3, 36), (9, 39, 25, 43, 25, 35),
          (25, 29, 0, 33, 0, 16), (0, 3, 15, -4, 37, 4))


def title(code, colors, s, starboard=False):
    if code == 'CI':
        _china_title(s, starboard)
    elif code == 'HX':
        _hong_kong_title(s, starboard)
    elif code == 'JX':
        _star_title(_board(s, (2, 5, 98, 95), width=70.5))
    elif code == 'UO':
        _express_title(s)
    else:
        return False
    return True


def side(code, colors, starboard, s):
    """B-18910's SkyTeam roundel in the white gap between visor and L1.

    The aircraft photograph fixes the applied size. The interlocking waves,
    arc and inscription follow the horizontal China Airlines signature. Only
    paint the ink so that the existing curved undercoat remains uninterrupted.
    """
    if code != 'CI':
        return False
    p = _board(s, reverse=starboard)
    ink = '3B5079'
    # Tapered crescent opposite the inscription.
    rim = []
    for j in range(47):
        t = j/46
        a = .749 + 3.01*t
        r = 45.7 + 1.53*sin(pi*t)
        rim.append((50+r*sin(a), 50-r*cos(a)))
    for j in range(46, -1, -1):
        t = j/46
        a = .749 + 3.01*t
        r = 45.7 - 1.53*sin(pi*t)
        rim.append((50+r*sin(a), 50-r*cos(a)))
    p(ink, *rim)

    # A thin diagonal return joins the two terminal loops of the scroll.
    p(ink, (27, 58), (41, 66, 54, 29, 72, 39),
      (54, 25, 39, 62, 27, 58))
    p(ink, (32, 66), (45, 71, 60, 38, 76, 45),
      (59, 31, 44, 67, 32, 66))
    p(ink, (33, 73), (49, 82, 65, 41, 80, 53),
      (65, 36, 47, 75, 33, 73))
    p(ink, (38, 58), (24, 68, 13, 50, 36, 49),
      (52, 49, 79, 64, 79, 52), (89, 68, 52, 50, 36, 50),
      (23, 50, 20, 62, 38, 58))

    # The tiny capitals use the same radial origin as the rim. Each is
    # individually rotated, without depending on a bitmap at runtime.
    for i, letter in enumerate('SKYTEAM'):
        a = (-115+22.9*i)*pi/180
        sa, ca = sin(a), cos(a)
        w = _CAP.get(letter, 98)

        def pen(color, *path):
            def point(x, y):
                u, v = .104*(x-w/2), .115*(y-50)-41.1
                return 50+u*ca-v*sa, 50+u*sa+v*ca
            p(color, *(point(x, y) for x, y in _curve(*path)))

        if letter == 'Y':
            pen(ink, (0, 0), (25, 0), (49, 41), (73, 0), (98, 0),
                (60, 60), (60, 100), (38, 100), (38, 60))
        elif letter == 'T':
            pen(ink, (4, 0), (94, 0), (94, 19), (60, 19),
                (60, 100), (38, 100), (38, 19), (4, 19))
        elif letter == 'A':
            pen(ink, (3, 100), (45, 0), (69, 0), (111, 100),
                (86, 100), (57, 24), (27, 100))
            pen(ink, (28, 59), (84, 59), (86, 77), (28, 77))
        elif letter == 'M':
            pen(ink, (0, 100), (0, 0), (26, 0), (49, 60), (72, 0),
                (98, 0), (98, 100), (78, 100), (78, 37), (55, 100),
                (42, 100), (20, 37), (20, 100))
        else:
            _capital(pen, ink, letter)
    return True



def wingtip(code, colors, starboard, s):
    if code != 'UO':
        return False
    # B-KKQ, UO622 on 31 May: the cabin-facing sharklet is purple with a
    # small white e. Its location on the folded foil is estimated. Fleet
    # supplies cyan for the outward face seen in the 6 August photograph.
    _wash(s, '442665', '33224E')
    p = _board(s)
    p('AAB4BC', (0, 0), (78.7, 0), (18.1, 70.1), (3.2, 100), (0, 100))
    _journey(_board(s, (41., 39.2, 67., 68.7), reverse=starboard))
    return True


def engine(code, colors, s, starboard=False):
    if code not in LEGENDS:
        return False
    # B-KKQ carries no giant e on the purple cowling. The two other pale
    # nacelles also carry no airline wordmark. Keep fleet's base paint.
    if code == 'JX':
        # Small manufacturer plate on the Trent XWB. Location estimated
        # within the limited side panel of the existing nacelle chart.
        for ink, x, y in (('C2C1BF', 0, 0), ('48494B', .64, 1.23)):
            s.poly(ink, (3+x, 39+y), (14-x, 39+y),
                   (14-x, 65-y), (3+x, 65-y))
        for y in (43, 61):
            s.line('C2C1BF', .94, (3, y), (14, y))
        for x, y in ((4.7, 44), (7.1, 48)):
            if starboard:
                x = 17.-x-5.4
            s.type('R', 'D6D5D0', (x, y, x+5.4, y+11.7), 'serif',
                   reverse=starboard)
    return True


def _china_skin(s):
    # Two ribbons sweep back below the cockpit. The deep indigo stops
    # forward of the wing. White is visible underneath on the radome.
    p = _board(s)
    p('A3ACCF', (11.3, 77.8), (31, 86, 69, 85.4, 78.1, 84.9),
      (86, 84.5, 95.7, 68.5, 100, 64), (100, 100), (23, 100),
      (19, 93.2, 17.5, 84.6, 11.3, 77.8))
    p('859BD9', (0, 40.1), (6.8, 52.9, 16.8, 71.2, 27.8, 85.),
      (18, 84.3, 7.4, 77.4, 0, 61.9))
    p('1B347D', (0, 55.8), (5.6, 65, 11.9, 77, 18.2, 83.3),
      (12.7, 82.1, 5.1, 74.1, 0, 64.8))


def _express_skin(s):
    p = _board(s)
    # A single deep purple wrap through the rear door and a white APU cone.
    p('391C54', (71.7, 100), (73.9, 92.9, 77.9, 15.3, 79.2, 0),
      (92.7, 0), (93.9, 38, 95.6, 78, 96.1, 100))
    # Upper glimpse of the underside e seen in the 6 August approach photo.
    # The rest of the underside wraps out of sight on this shared UV.
    p(_UO, (24.4, 100), (24.9, 88.3, 28.3, 85, 29.9, 100),
      (28.8, 100), (28.3, 94, 26, 94.6, 25.5, 100))


def _hong_kong_skin(s):
    p = _board(s)
    # Curved claret sweep pinched around the emergency exits. The lower
    # gold band starts at the belly and returns beneath the rear door.
    p('AE1423', (17, 100), (26, 97, 35, 47.5, 45.1, 45.7),
      (56.5, 43.7, 68.4, 49.9, 71.2, 0), (100, 0), (100, 100),
      (71, 100), (60, 85.1, 54.8, 60.4, 45, 60.6),
      (35.9, 60.7, 26.1, 100, 19, 100))
    p('DC982F', (18, 100), (28, 96.3, 35.1, 54.4, 45.9, 53.7),
      (58.2, 53.1, 62.1, 82.3, 75.4, 95.6), (81.8, 100), (66.2, 100),
      (59.2, 87.2, 53.1, 62.9, 45.8, 62.5),
      (35.6, 62.1, 28.6, 100, 18, 100))
    p('E4A53A', (50.5, 45.3), (63.5, 45.3, 72.9, 45.1, 74.7, 0),
      (78.2, 0), (75.8, 51.9, 62.3, 54.1, 50.5, 45.3))
    # The fine tricolour city device under the forward windows. The tiny
    # separate text is omitted on a mirrored, low-density body chart.
    for y, ink in ((57.2, '8C3442'), (59, '40687C'), (60.8, '738566')):
        s.line(ink, .82, *_curve((28.8, y), (30.3, y+4.5, 31.1, y-9, 33.3, y-5)))


def _star_skin(s):
    p = _board(s)
    p('262832', (12.1, 100), (16, 77, 18.1, 69.9, 26.1, 69.9),
      (39, 69.9, 56.5, 86.6, 72.4, 86),
      (84.8, 85.5, 95.2, 72, 100, 58), (100, 100))
    p('A47D51', (1.1, 100), (5.6, 68.3, 10.7, 59., 18.5, 59.),
      (35.2, 59., 57.9, 73.3, 74.3, 72.4),
      (84.3, 71.8, 89.8, 32.9, 92.43, 0), (97.1, 0),
      (95.7, 42., 86.9, 77.6, 75.7, 78.2),
      (58, 81, 40, 63.9, 23.2, 64.6),
      (17.6, 65.2, 12.8, 83.1, 10.9, 100))
    # Twill runs down from the vertical stabiliser and ends just aft of
    # the carbon numerals. Draw only the occupied region at full resolution.
    edge = _curve((76.15, 66.2), (80.2, 54., 82.2, 23., 83.07, 0),
                  (88.93, 0), (85.3, 29.1, 82.1, 65.7, 76.15, 66.2))
    mask = Image.new('L', s.im.size)
    ImageDraw.Draw(mask).polygon([s.xy(*pt) for pt in edge], fill=255)
    x0, _, x1, _ = mask.getbbox()
    # Match the phase of the fin's weave at the shoulder, where the
    # crown intersects the foil roughly 8.7 m below its top.
    weave = _weave(s, 73.79, 6.09, left=x0, right=x1, offset=(-59.45, 8.70))
    s.im.paste(weave, (x0, 0), mask.crop((x0, 0, x1, s.h)))


def skin(code, colors, s):
    if code == 'CI':
        _china_skin(s)
    elif code == 'HX':
        _hong_kong_skin(s)
    elif code == 'JX':
        _star_skin(s)
    elif code == 'UO':
        _express_skin(s)
    else:
        return False
    return True
