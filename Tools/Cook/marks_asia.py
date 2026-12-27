"""Paint for the four static aircraft. No runtime downloads or image assets.

Registration and 13 Aug 2026 flight records are in fleet.sources(). Photographs
establish configuration either side of the date, not an exact-day paint record.
Port / starboard, www.jetphotos.com/photo/ unless a full URL is given:
  9V-OFI   12205549 (16 Aug), 12228317 (11 Aug) — lower-case arc and white RR.
  RP-C9918 12108333 (13 Feb), 12252360 (15 Mar) — single Philippines title.
  VN-A551  12004359 (2 Feb), 12264173 (17 Oct) — different port/sbd slogans.
  JA08JJ   12243051 (25 Sep) and starboard reference
  https://www.aeroinside.com/img/aircrafts/aircraft-registration-JA08JJ-6cea541789_b.jpg
Fin/root registration, colours, belly and service stencil sizes are inferred
from those views. Images are for comparison only and do not enter the atlas.

Letter contours use simplified cubic coordinates, from the Jetstar Japan
masthead (https://www.jetstar.com/jp/ja/home) and the text/geometry marks at
https://commons.wikimedia.org/wiki/File:Jetstar_logo.svg
https://commons.wikimedia.org/wiki/File:Jetstar_Logo.svg  (short Jet + star)
https://commons.wikimedia.org/wiki/File:Scoot_logo.svg
https://commons.wikimedia.org/wiki/File:VietJet_Air_logo.svg
https://commons.wikimedia.org/wiki/File:Rolls_royce_holdings_logo.svg
https://commons.wikimedia.org/wiki/File:Airbus_A321neo_typeface.svg
https://commons.wikimedia.org/wiki/File:Dreamliner_logo.svg
Aircraft layouts and additional lettering are drawn here. Carrier marks
identify their respective operators.
"""
from functools import lru_cache
from math import cos, pi, sin

from PIL import Image, ImageDraw

# Fractional shell crops in fleet.legends. The fin and its continuation on
# the fuselage are two unrelated parameterisations of one painted elevation.
LEGENDS = {'TR': (.053, .148, .312, .835), 'GK': (.164, .068, .413, .693),
           'PR': (.144, .055, .293, .259), 'VJ': (.542, .071, .746, .542)}
LEGENDS_SIDE = {'TR': (.773, 0., .962, .992), 'GK': (.746, 0., .960, .992),
                'VJ': (.717, .562, .814, .862)}
_FLAGS = {'PR': (.852, .233, .881, .460), 'VJ': (.072, .374, .096, .612)}
_WHITE = 'D9DEE0'
_ALLOY = 'BFC5C8'
_LETTER = 'E8EAEB'
_INK = '151B24'


@lru_cache(maxsize=128)
def _contour(data):
    """Absolute xy or cubic (control1, control2, endpoint), in artwork units."""
    points = []
    for seg in data.split():
        v = tuple(map(float, seg.split(',')))
        if len(v) == 2:
            points.append(v)
            continue
        a, b = points[-1]
        c, d, e, f, g, h = v
        for i in range(1, 13):
            t = i/12
            m = 1-t
            points.append((a*m**3 + 3*t*m*(c*m+e*t) + g*t**3,
                           b*m**3 + 3*t*m*(d*m+f*t) + h*t**3))
    return tuple(points)


def _print(s, paths, project, ink, holes=(), edge=0):
    # Composite counters out of a mask so a colour transition behind a title
    # survives even where it passes through a letter. Do not emboss the ink.
    mask = Image.new('L', s.im.size)
    pen = ImageDraw.Draw(mask)
    for negative in (False, True):
        for i, path in enumerate(paths):
            if (i in holes) != negative:
                continue
            poly = [s.xy(*project(u, v)) for u, v in _contour(path)]
            pen.polygon(poly, 0 if negative else 255)
            if edge:
                pen.line(poly+[poly[0]], 128, width=edge, joint='curve')
    if edge:
        s.im.paste('#655239', (0, 0), mask.point(lambda x: 255 if x == 128 else 0))
        mask = mask.point(lambda x: 255 if x == 255 else 0)
    s.im.paste('#'+ink, (0, 0), mask)


def _field(s, colour, path):
    s.poly(colour, *_contour(path))


def _slant(start, end, width, centre, right):
    """Map a level strip to a diagonal baseline in physical side elevation."""
    ax, ay = start
    dx, dy = end[0]-ax, end[1]-ay
    def project(u, v):
        along = 1-u/width if right else u/width
        down = (v-centre)/width
        return ax+along*dx-down*dy, ay+along*dy+down*dx
    return project


# Curves are sorted by shape. Counters are separate contours, with indices
# fixed in the drawing routines below. The Jetstar fuselage and Jet* fin use
# different stars, lettering weight, shoulder and crossbar shapes.

_JETSTAR = (
    "348,124 322,124 322,182 322,192,328,195,337,195 341,195,344,194,348,194 348,226 340,226,333,227,325,227 288,227,279,217,279,180 279,124 257,124 257,94 279,94 279,52 322,52 322,94 348,94 348,124",
    "564,124 538,124 538,182 538,192,544,195,553,195 557,195,560,194,564,194 564,226 556,226,548,227,541,227 504,227,495,217,495,180 495,124 473,124 473,94 495,94 495,52 538,52 538,94 564,94 564,124",
    "120,171 120,210,100,229,60,229 15,229,0,203,0,164 0,156 42,156 42,173 42,184,48,190,59,190 69,190,75,185,75,168 75,52 120,52 120,171",
    "220,146 219,131,209,119,194,119 179,119,169,130,167,146 220,146",
    "167,170 168,188,178,200,196,200 206,200,216,195,220,186 260,186 252,216,224,229,195,229 153,229,124,203,124,159 124,118,156,89,194,89 241,89,264,125,262,170 167,170",
    "390,182 390,189,393,194,397,197 401,200,407,201,413,201 421,201,433,198,433,187 433,177,419,175,412,173 385,167,352,166,352,130 352,98,386,90,411,90 439,90,469,98,471,133 431,133 431,127,429,123,426,121 422,119,418,118,412,118 405,118,394,119,394,128 394,140,423,142,442,147 468,152,475,171,475,182 475,218,442,229,413,229 382,229,351,219,350,182 390,182",
    "627,203 647,203,654,191,653,164 647,168,636,169,626,171 617,173,609,177,609,188 609,198,617,203,627,203",
    "572,135 573,117,581,106,592,99 604,93,618,90,633,90 664,90,693,97,693,134 693,192 693,203,693,215,698,226 656,226 654,222,654,218,653,213 642,225,626,229,611,229 586,229,567,217,567,190 567,147,612,150,642,144 649,142,653,140,653,132 653,122,641,118,633,118 621,118,613,123,611,135 572,135",
    "759,98 752,102,747,109,744,117 743,117 743,94 702,94 702,226 745,226 745,160 745,144,756,129,777,129 782,129,786,130,790,131 759,98",
    "914,1 918,76 1020,76 923,142 944,250 861,177 750,236 817,143 754,76 855,76 914,1",
)

_JET = (
    "110,184 110,208,102,219,84,219 66,219,56,209,56,191 56,191,56,174,56,170 52,170,4,170,0,170 0,173,0,179,0,179 0,241,27,270,85,270 142,270,170,243,170,188 170,188,170,35,170,30 166,30,114,30,110,30 110,35,110,184,110,184 110,184",
    "236,191 237,216,252,232,277,232 291,232,305,225,311,212 366,212 355,254,317,272,276,272 217,272,177,237,177,176 177,120,221,80,275,80 340,80,372,129,369,191 236,191 236,191",
    "310,158 309,137,295,120,275,120 254,120,240,136,236,158 310,158 310,158",
    "488,124 451,124 451,224 472,224 472,224,482,224,488,224 488,267 477,267,466,269,455,269 404,269,392,254,392,205 392,124 361,124 361,85 392,85 392,30 451,30 451,85 488,85 488,124 488,124",
    "691,0 696,86 815,86 701,161 726,285 630,201 500,268 577,162 504,86 623,86 691,0",
)

_SCOOT = (
    "65,81 104,81 101,46,71,40,53,40 26,40,2,57,2,85 2,103,16,114,33,119 58,129,68,130,68,139 68,145,61,149,54,149 52,149,41,149,39,137 0,137 4,172,34,181,54,181 83,181,108,164,108,135 108,107,84,100,62,94 52,91,42,87,42,81 42,77,45,72,53,72 64,71,65,78,65,81",
    "206,95 245,95 238,63,211,40,176,40 137,40,107,71,107,110 107,149,138,180,177,180 213,180,238,156,245,126 206,126 202,134,194,144,178,144 159,144,147,130,147,111 147,102,150,93,156,87 162,81,170,77,179,78 193,76,201,86,206,95",
    "386,110 386,78,363,40,315,40 267,40,244,78,244,110 244,110 244,142,267,180,315,180 363,180,386,142,386,110",
    "347,110 347,129,333,143,315,143 298,143,283,129,283,110 283,110 283,91,297,77,315,77 332,77,347,91,347,110",
    "509,60 497,48,480,40,458,40 410,40,387,78,387,110 387,110 387,142,410,180,458,180 506,180,529,142,529,110 529,96,525,82,517,70 509,60",
    "489,110 489,129,475,143,457,143 440,143,425,129,425,110 425,110 425,91,439,77,457,77 475,77,489,91,489,110",
    "514,93 543,85 567,183 613,172 612,145 599,148 581,76 613,68 605,32 573,40 563,0 529,24 534,49 505,57 513,93",
)

_VIET = (
    "260,104 191,104 191,119,197,131,214,131 226,131,238,127,245,124 248,145 239,150,223,154,206,154 177,154,160,137,160,108 160,90,166,70,176,55 187,39,204,29,225,29 250,29,265,44,265,71 265,78,263,93,260,104",
    "221,49 211,49,203,56,197,68 195,73,195,75,193,81 233,81 234,77,235,72,235,68 235,56,230,49,221,49",
    "47,188 17,188 2,32 36,32 42,138 88,32 122,32 47,188",
    "333,55 315,55 302,118 302,120,300,131,310,131 313,132,318,131,320,130 320,130,315,154,291,154 273,154,265,140,269,119 290,13 290,13,302,-1,325,3 321,23,319,32,319,32 337,32 333,55",
    "555,55 537,55 525,118 524,120,522,131,533,131 536,132,540,131,542,130 542,130,537,154,513,154 495,154,487,140,491,119 512,13 512,13,524,-1,548,3 544,23,542,32,542,32 560,32 555,55",
    "482,104 414,104 413,119,419,131,436,131 448,131,461,127,467,124 470,145 461,150,446,154,429,154 400,154,382,137,382,108 382,90,388,70,398,55 409,39,426,29,447,29 473,29,487,44,487,71 487,78,485,93,482,104",
    "443,49 433,49,425,56,420,68 417,73,417,75,415,81 456,81 457,77,458,72,458,68 458,56,452,49,443,49",
    "796,55 788,52,779,52,774,54 754,153 721,153 744,39 758,31,784,26,804,30 796,55",
    "635,188 635,153 590,153 571,188 539,188 628,32 662,32 668,188 635,188",
    "636,67 602,131 635,131 636,67",
    "301,205 272,205,256,185,258,164 273,181,300,181,316,167 322,161,327,152,331,132 338,96,351,32,351,32 384,32 361,146 354,182,331,205,301,205",
    "137,153 104,153 128,32 161,32 137,153",
    "706,153 673,153 697,32 730,32 706,153",
    "781,154 776,154,772,150,772,145 772,138,779,131,786,131 791,131,795,135,795,140 795,148,789,154,781,154",
    "864,81 863,80,859,78,855,78 849,78,843,82,838,90 834,98,831,109,831,118 831,129,836,135,843,135 847,135,852,133,854,132 856,148 852,151,845,154,835,154 818,154,806,141,806,120 806,106,811,91,818,80 827,67,839,61,851,61 861,61,869,64,872,67 864,81",
    "929,134 921,147,909,154,893,154 872,154,862,141,862,121 862,108,867,91,874,81 882,68,894,61,910,61 930,61,941,74,941,94 941,107,936,124,929,134",
    "908,77 901,77,896,82,893,90 889,99,886,114,886,124 886,131,888,137,895,137 902,137,907,132,910,124 914,115,917,99,917,90 917,83,915,77,908,77",
    "1073,90 1061,154 1036,154 1048,89 1048,88,1049,87,1049,86 1049,81,1046,77,1038,77 1034,77,1029,79,1026,82 1012,154 987,154 999,89 1000,88,1000,87,1000,86 1000,81,996,77,988,77 984,77,981,78,978,79 963,154 938,154 955,68 965,63,977,61,991,61 1003,61,1012,65,1016,70 1022,65,1033,61,1047,61 1065,61,1074,70,1074,84 1074,86,1074,88,1073,90",
)

def _join(code, colours, right, s, body):
    # Use the exact loft meridians of the aircraft being painted. Simply
    # continuing the fin UVs down the cone visibly kinks the last two letters.
    import fleet
    plane = fleet._Airplane(fleet.paint_rows()[code], (0., 0., 0.))
    t = plane.t
    rise = t.height*.2965
    height = t.top-t.axis-rise
    chord = 1.221*height
    root = t.length-(2.28 if plane.dream else 2.019)-chord
    left, top, end, bottom = plane.livery.get('side', LEGENDS_SIDE[code])
    if code == 'TR':
        lay = _slant((45.11, .45), (51.97, -8.86), 613, 110, right)
    else:
        lay = _slant((29.39, .35), (34.27, -6.87), 815, 147, right)

    def project(u, v):
        # Only the port terminal t is tucked in under the narrow B788
        # leading edge. The two circular o's retain their actual aspect.
        if code == 'TR' and not right and u > 529:
            v += (110-v)*min(.10, (u-529)*.0025)
        x, y = lay(u, v)
        if body:
            z, _, r = plane.shape(x)
            a = (x/t.length-left)/(end-left)
            b = (.5+(y+z-t.axis)/(2*r)-top)/(bottom-top)
        else:
            a, b = (x-root)/chord, 1+(y+rise)/height
        return 100*a, 100*b

    if code == 'TR':
        _print(s, _SCOOT, project, _LETTER, (3, 5), max(1, round(s.h*.005)))
    else:
        _print(s, _JET[:-1], project, _INK, (2,))
        _print(s, _JET[-1:], project, colours[0])


def _sun(s, blue, red, project=lambda x, y: (x, y)):
    # Eight sun rays opening towards the leading edge, with enamel visible
    # between them. The white tip is distinctly larger than the red tip.
    def fill(colour, points):
        s.poly(colour, *(project(x, y) for x, y in points))
    fill(blue, ((-5, -5), (105, -5), (105, 105), (-5, 105)))
    fill(_WHITE, ((68, -4), (104, -4), (63, 57), (62, 51)))
    fill('F5B725', ((31, 97), (0, 85), (35, 89), (18, 73),
                    (37.5, 81), (26, 61), (41.5, 75), (34, 49),
                    (45.8, 69), (42, 36), (50.6, 64), (51, 22),
                    (55.7, 59), (61.2, 9), (61.3, 55), (68.8, .4),
                    (65.1, 52), (59, 77), (45, 100)))
    fill(red, ((30.4, 97.1), (100, -.7), (108, -1), (103, 106), (23, 106)))


def tail(code, colors, starboard, s):
    if code not in LEGENDS:
        return False
    a, b = colors[:2]
    if code == 'PR':
        _sun(s, a, b)
    elif code in ('TR', 'GK'):
        s.im.paste('#'+(a if code == 'TR' else _ALLOY), (0, 0, s.w, s.h))
        if code == 'TR':
            # Crown intersection is at 79.47% of aircraft length.
            _field(s, _WHITE, '82,0 72.3,12.4 32.3,71.5 29.5,75.8,28,83.2,24.6,88.65 14.7,100 -1,101 -1,-1')
        _join(code, colors, starboard, s, False)
    else:
        s.im.paste('#'+a, (0, 0, s.w, s.h))
        # Meet the gold belly sweep on the crown at 88.32% of length.
        _field(s, b, '49,103 73,80,93,46,102,13 107,109')
        # The website climbs towards the tip on the left and reads from
        # tip to root on the right, but both inscriptions are upright.
        xy = _slant((35.8*1.221, 79.5), (87.2*1.221, 5.6), 1074, 94, starboard)
        def project(x, y):
            xx, yy = xy(x, y)
            return xx/1.221, yy
        _print(s, _VIET, project, _LETTER, (1, 6, 9, 16))
    return True


def side(code, colors, starboard, s):
    if code in ('TR', 'GK'):
        _join(code, colors, starboard, s, True)
    elif code == 'VJ':
        # Same registration on both boards. The two slogans differ.
        if starboard:
            s.type('Enjoy Flying!', _LETTER, (13, 30, 79, 65), 'slant', reverse=True)
        else:
            s.type('Bay là Thích ngay!', _LETTER, (3, 27, 97, 70), 'slant')
    else:
        return False
    return True

# The type on the PAL aeroplane reads 'Philippines', not the two-line
# corporate name. Coordinates are in cap heights of 100, before obliquing.
_PAL = {
    'P': (86, ('0,100 0,0 49,0 73,0,83,13,83,32 83,52,71,65,48,65 24,65 24,100',
               '24,18 24,47 44,47 54,47,60,42,60,32 60,22,54,18,44,18')),
    'h': (76, ('0,100 0,0 22,0 22,37 29,29,36,25,46,25 63,25,71,35,71,50 71,100 49,100 49,55 49,47,46,41,37,41 29,41,22,47,22,58 22,100',)),
    'i': (26, ('0,0 22,0 22,17 0,17', '0,27 22,27 22,100 0,100')),
    'l': (26, ('0,0 22,0 22,100 0,100',)),
    'p': (81, ('0,126 0,27 21,27 21,36 27,29,35,25,45,25 65,25,77,41,77,63 77,87,65,102,45,102 35,102,27,99,22,92 22,126',
               '21,63 21,77,27,86,38,86 49,86,55,77,55,63 55,49,49,41,38,41 27,41,21,49,21,63')),
    'n': (76, ('0,100 0,27 21,27 21,37 27,29,35,25,46,25 63,25,71,34,71,50 71,100 49,100 49,55 49,46,46,41,37,41 28,41,22,47,22,58 22,100',)),
    'e': (77, ('74,69 21,69 22,80,28,87,39,87 46,87,50,84,52,79 73,79 69,94,56,102,38,102 14,102,0,88,0,64 0,40,15,25,38,25 62,25,76,40,74,69',
               '21,56 53,56 52,46,47,40,38,40 29,40,23,46,21,56')),
    's': (73, ('2,77 23,77 23,84,29,89,38,89 46,89,51,86,51,81 51,68,4,79,4,49 4,33,18,25,37,25 57,25,69,33,70,48 50,48 49,42,45,38,37,38 29,38,25,41,25,45 25,58,72,48,72,77 72,93,58,102,37,102 15,102,3,93,2,77',))
}


def _pal(s):
    x = 0
    for ch in 'Philippines':
        advance, paths = _PAL[ch]
        def project(u, v):
            return 2+(x+u+.25*(100-v))*.119, 4+v*.72
        _print(s, paths, project, _INK, (1,) if ch in 'Ppe' else ())
        x += advance+10


# The website uses the same primary round shapes as the tail. Fill the
# prefix and suffix in the same local x-height (40..180).
_FLY = (
    '23,180 23,77 0,77 0,42 23,42 23,10,44,-4,91,0 91,32 74,31,63,33,63,42 91,42 91,77 63,77 63,180',
    '112,0 152,0 152,180 112,180',
    '172,42 214,42 243,123 271,42 313,42 243,224 201,224 221,174',
)
_DOT = ('0,161 0,134,41,134,41,161 41,188,0,188,0,161',)
_M = ('0,180 0,42 38,42 38,55 53,34,87,33,105,57 126,30,204,28,204,90 204,180 164,180 164,101 164,69,122,69,122,101 122,180 82,180 82,101 82,69,40,69,40,101 40,180',)


def _scoot_url(s, right):
    # Both baselines follow the livery, not a reversed bitmap of the other
    # side. Mapping the outline itself bends the glyphs with the cheatline.
    for paths, dx, holes in ((_FLY, 0, ()), (_SCOOT, 316, (3, 5)),
                             (_DOT, 945, ()), (_SCOOT[1:4], 895, (2,)), (_M, 1290, ())):
        def project(u, v):
            k = .025+.95*(u+dx)/1494
            if right:
                k = 1-k
            mid = .617-.61*(k-.27)**2
            return k*100, (mid-.148+(v-110)*.00155)*100/.687
        _print(s, paths, project, _LETTER, holes, max(1, round(s.h*.009)))


def title(code, colors, s, starboard=False):
    if code == 'TR':
        _scoot_url(s, starboard)
    elif code == 'PR':
        _pal(s)
    elif code == 'VJ':
        # White italic website rises slightly across the window belt.
        def project(u, v):
            x = u/1074
            return 2+96*x, 34-30*x+v*.294
        _print(s, _VIET, project, _LETTER, (1, 6, 9, 16))
    elif code == 'GK':
        def project(u, v):
            return 2+u*.094, 1.5+v*.266
        _print(s, _JETSTAR[:-1], project, _INK, (3, 6))
        _print(s, _JETSTAR[-1:], project, colors[0])
        s.type('All day, every day, low fares', 'BE491F', (2, 79, 51, 93), 'narrow')
    else:
        return False
    return True

def skin(code, colors, s):
    if code not in LEGENDS:
        return False
    a, b = colors[:2]
    s.im.paste('#'+(_ALLOY if code == 'GK' else _WHITE), (0, 0, s.w, s.h))
    if code == 'TR':
        # Long white crescent between the two yellow fields and fine tapered
        # pinstripes. No horizontal stripe around the rear of the Dreamliner.
        _field(s, a, '0,0 4.1,0 6.5,61,14.3,39,27.8,0 52,0 42,4,29,79,17.5,100 0,100')
        _field(s, a, '7.6,34 10,32,14.2,6,17.3,0 20.2,0 17.4,4,10.6,35,7.6,34')
        _field(s, a, '8.2,38 12.3,40,19.8,7,23.4,0 27,0 22.2,6,14.1,41,8.2,38')
        _field(s, a, '17.9,100 31.6,81,44,9,55.7,10 58.8,13 46.1,14,31.4,90,21.1,100')
        # A single registration chart reads in both directions. Keep its
        # complete backing yellow so the sweep is not mirrored under it.
        _field(s, a, '61,100 63,81,73.5,39,79.47,0 100,0 100,100')
        _field(s, a, '58,100 60,97,62.2,89,66,68 63.5,84,60.7,94,59,100')
    elif code == 'VJ':
        # Four curves converge under the wing.
        _field(s, b, '24.6,100 30,88,35,39,37.6,0 100,0 100,100')
        _field(s, 'F39620', '24.6,100 30.8,87,35.4,36,39.1,0 100,0 100,100')
        _field(s, 'E95620', '24.6,100 31.5,90,36.6,35,40.6,0 100,0 100,100')
        _field(s, a, '24.6,100 32.5,90,37.8,36,42.1,0 100,0 100,100')
        # Leave solid red under the shared A321neo chart on either side.
        _field(s, b, '75.7,100 82.2,86,86.25,36,88.32,0 100,0 100,60 90.5,100')
        _field(s, _WHITE, '87.5,100 92,83,95,29,97,0 100,0 100,100')
    elif code == 'GK':
        _field(s, a, '12.5,100 18,98,24,91,38,91 52,91 61,91,69,95,75,100')
    return True


def flag(code, colors, s):
    """A small flag on the aft taper or the radome, level in world space."""
    if code not in _FLAGS:
        return False
    import fleet
    plane = fleet._Airplane(fleet.paint_rows()[code], (0., 0., 0.))
    left, top, right, bottom = plane.livery.get('flag', _FLAGS[code])
    # Centre the flag in the actual chart and invert the loft at every
    # vertex. A straight line in local UVs would climb across the radome.
    mid, _, radius = plane.shape(.5*(left+right)*plane.t.length)
    centre = mid+(1-top-bottom)*radius
    height, ratio = (.52, 2.) if code == 'PR' else (.53, 1.5)

    def point(x, y):
        u = .5*(left+right)+(x-.5*ratio)*height/plane.t.length
        mid, _, radius = plane.shape(u*plane.t.length)
        v = .5+(mid-centre+(y-.5)*height)/(2*radius)
        return 100*(u-left)/(right-left), 100*(v-top)/(bottom-top)

    def fill(colour, *xy):
        s.poly(colour, *(point(x, y) for x, y in xy))

    def star(x, y, radius, angle):
        points = []
        for i in range(10):
            r = radius if i%2 == 0 else .382*radius
            a = angle+i*pi/5
            points.append((x+r*cos(a), y+r*sin(a)))
        fill('F5CB24', *points)

    if code == 'VJ':
        fill('C92122', (0, 0), (1.5, 0), (1.5, 1), (0, 1))
        star(.75, .5, .30, -pi/2)
    else:
        # The hoist is forward on both sides of RP-C9918.
        fill('163A86', (0, 0), (2, 0), (2, .5), (0, .5))
        fill('C41D30', (0, .5), (2, .5), (2, 1), (0, 1))
        fill(_LETTER, (0, 0), (.866, .5), (0, 1))
        star(.093, .15, .057, -2*pi/3)
        star(.093, .85, .057, 2*pi/3)
        star(.699, .5, .057, 0)
        sun = []
        for i in range(8):
            for da, r in ((-.28, .103), (-.145, .187), (-.078, .125),
                          (0., .219), (.078, .125), (.145, .187), (.28, .103)):
                a = i*pi/4+da
                sun.append((.289+r*cos(a), .5+r*sin(a)))
        fill('EFB722', *sun)
    return True


# Subsequent marks are aircraft model and engine badges, independent of
# the airline's typography. A320 shares the A32 contour of the A321neo.
_A321 = (
    "73,2 0,145 39,145 51,122 110,122 95,91 66,91 88,47 88,47 137,145 177,145 104,2 73,2",
    "249,148 219,148,193,137,171,117 169,115 191,93 193,95 208,109,227,117,250,117 273,117,285,111,285,101 285,98,284,94,277,91 272,89,262,89,248,89 223,89 223,57 253,57 270,57,279,53,279,45 279,41,277,39,271,36 266,34,257,32,247,32 230,32,215,36,200,44 198,46 183,21 185,19 204,6,226,0,250,0 270,0,285,4,297,12 308,19,314,29,314,42 314,54,310,63,300,70 314,77,321,88,321,102 321,116,314,128,302,136 289,144,272,148,249,148 249,148",
    "538,145 501,145 501,42 496,42,481,51,481,51 481,15 481,15,491,8,503,4 519,-1,538,2,538,2 538,145 538,145",
    "840,1 816,1,798,7,785,18 777,6,761,1,739,1 715,1,695,8,682,21 676,8,660,1,634,1 594,1,571,18,564,49 556,87 556,91,558,94,562,94 584,94 588,94,592,91,593,87 601,49 605,32,613,24,629,24 645,24,650,32,647,49 639,87 638,91,641,94,645,94 667,94 671,94,675,91,676,87 676,86 685,94,700,98,719,98 745,98,762,91,773,82 781,92,797,98,820,98 860,98,886,81,893,49 899,17,881,1,840,1",
    "735,21 751,21,757,29,757,39 705,39 709,29,718,21,735,21",
    "856,49 852,66,840,74,825,74 816,74,810,72,807,67 748,67 743,73,736,77,725,77 707,77,701,69,701,57 804,57 803,55,804,52,804,49 808,32,819,24,835,24 851,24,859,32,856,49",
    "470,145 325,145 325,143 327,106,346,81,381,69 419,58 427,55,431,51,431,47 431,37,421,32,402,32 384,32,368,39,353,52 351,53 328,29 331,27 354,9,378,0,402,0 421,0,437,5,448,13 461,22,467,34,467,48 467,60,463,69,456,75 449,81,438,87,424,91 397,98,391,100,389,101 381,104,374,108,369,114 470,114 470,145 470,145",
)
_ZERO = (
    '553,0 605,0,636,26,636,74 636,122,605,148,553,148 502,148,471,122,471,74 471,26,502,0,553,0',
    '553,32 523,32,508,45,508,74 508,103,523,116,553,116 584,116,599,103,599,74 599,45,584,32,553,32',
)
_DREAM = (
    "462,180 449,179,441,177,431,172 427,171,424,169,425,169 426,169,428,170,431,171 444,174,459,174,472,171 505,163,530,135,535,102 537,82,533,61,522,44 508,24,488,11,464,7 462,7,458,7,452,7 441,7,437,7,429,10 427,10,425,11,425,11 425,11,427,10,429,9 447,0,466,-2,485,2 512,7,536,25,548,50 555,63,558,75,558,90 558,113,550,133,535,150 521,165,501,176,480,179 476,180,465,180,462,180",
    "0,91 0,56 19,57 36,57,38,57,42,58 55,60,63,64,69,70 82,83,82,99,69,111 63,118,55,122,43,124 39,125,36,125,19,125 0,125",
    "41,118 46,117,51,116,54,114 59,111,65,106,67,101 69,98,70,95,70,91 70,87,69,84,67,80 62,71,53,66,40,63 38,63,32,63,23,63 9,62 9,91 9,119 23,119 34,119,39,119,41,118",
    "107,91 107,56 125,57 145,57,148,57,154,59 170,65,175,81,164,91 163,92,160,94,159,95 156,97,151,98,146,99 144,99,143,100,143,100 142,100,148,106,155,112 168,125 163,125 157,125 154,122 152,120,145,113,138,106 126,94 134,94 142,94,144,94,146,93 153,91,158,88,160,84 160,82,161,81,161,79 161,76,161,76,159,73 157,68,153,66,146,64 143,63,142,63,129,63 116,62 116,94 116,125 111,125 107,125",
    "196,91 196,57 222,57 248,57 248,59 248,62 227,62 206,62 206,75 206,87 226,87 246,87 246,90 246,93 226,93 206,93 206,106 206,119 227,119 248,119 248,122 248,125 222,125 196,125",
    "270,125 270,125,279,109,290,90 310,57 315,57 320,57 340,90 351,109,360,124,360,125 360,125,358,125,355,125 350,125 344,114 337,102 315,102 293,102 286,113 279,125 275,125 272,125,270,125,270,125",
    "333,96 333,95,316,64,315,64 315,64,297,94,297,95 297,96,298,96,315,96 325,96,333,96,333,96",
    "385,91 385,56 392,57 399,57 416,86 425,101,433,115,433,115 433,115,439,105,450,86 468,57 475,57 482,57 482,91 482,125 477,125 473,125 473,94 473,70,472,64,472,64 472,64,464,78,454,95 437,125 433,125 429,125 412,95 403,78,395,64,394,64 394,64,394,68,394,94 394,125 389,125 385,125",
    "590,91 590,57 594,57 599,57 599,88 599,119 618,119 638,119 638,122 638,125 614,125 590,125",
    "661,91 661,57 665,57 669,57 669,91 669,125 665,125 661,125",
    "702,91 702,57 708,57 714,57 741,85 755,101,767,114,767,114 767,114,767,102,767,85 767,56 772,56 776,56 776,91 776,125 772,125 767,125 739,95 724,78,712,65,711,64 711,64,711,78,711,95 711,125 706,125 702,125 702,91",
    "808,91 808,57 840,57 872,57 872,59 872,62 845,62 819,62 819,75 819,87 845,87 870,87 870,90 870,93 845,93 819,94 819,106 819,119 845,119 871,119 871,122 871,125 840,125 808,125",
    "895,91 895,57 911,57 927,57,933,57,938,58 947,60,954,65,957,71 958,74,958,74,958,77 958,82,958,85,955,88 951,94,943,98,934,99 932,99,931,99,931,100 931,100,936,105,943,112 951,119,956,125,956,125 956,125,954,125,951,125 945,125 930,110 914,94 923,94 930,94,932,94,935,93 943,91,947,87,949,81 951,76,947,69,940,66 935,63,933,63,918,63 904,62 904,94 904,125 899,125 895,125 895,91",
)


def type_mark(code, colors, s):
    if code == 'TR':
        _print(s, _DREAM, lambda x, y: (4+.096*x, 3+.521*y), '424044', (2, 6))
    elif code == 'VJ':
        s.type('AIRBUS', _LETTER, (2, 25, 47, 74), 'heavy')
        _print(s, _A321, lambda x, y: (51+.052*x, 24+.34*y), _LETTER, (4, 5))
    elif code == 'GK':
        s.type('AIRBUS', _INK, (1, 20, 53, 80), 'heavy')
        _print(s, (_A321[0], _A321[1], _A321[6], *_ZERO),
               lambda x, y: (58+.065*x, 20+.405*y), _INK, (4,))
    else:
        return False
    return True


# Two interlocked R's, drawn in two passes so the second vertical stem
# remains visible inside the counter of the first.
_RR = (
    '75,60 82,64,86,72,86,80 86,90,80,99,67,105 75,113,80,125,84,141 86,148,89,150,91,152 71,152 77,148,72,122,61,108 53,109,45,110,36,110 36,143 36,147,38,150,41,152 21,152 24,150,26,147,26,143 26,64 26,59,24,56,21,54 54,54 64,54,70,56,75,60',
    '76,80 76,73,73,67,68,64 64,61,60,60,53,60 36,60 36,106 72,105,76,87,76,80',
    '90,77 96,81,99,87,99,94 99,99,97,111,80,117 82,122 84,122 96,138,100,162,94,166 114,166 109,161,107,155,105,145 103,139,98,128,91,120 103,113,109,104,109,94 109,82,100,73,88,69',
    '66,124 64,120 59,120 59,112 49,114 49,157 49,161,47,164,44,166 64,166 61,164,59,161,59,157 59,124',
    '67,68 44,68 47,70,49,73,49,77 49,101 59,98 59,74 71,74',
)


def _rolls_royce(s):
    # The same upright plaque is read from both sides of the same cowl.
    # Centre it within the shared chart so its station remains invariant.
    navy, foil = '293D5A', 'D5DBDF'
    s.d.rounded_rectangle((s.xy(43.4, 23.5), s.xy(56.6, 62.5)),
                          radius=max(1, round(.016*s.h)), fill='#'+navy,
                          outline='#'+foil, width=max(1, round(.008*s.h)))
    for v in (31, 55):
        s.line(foil, .83, (43.8, v), (56.2, v))
    s.type('ROLLS', foil, (45.1, 26, 54.9, 29.8), 'sans')
    s.type('ROYCE', foil, (45.1, 56.2, 54.9, 60), 'sans')

    def badge(x, y):
        return 43.5+.096*x, 23.5+.177*y

    _print(s, _RR[:2], badge, foil, (1,))
    _print(s, _RR[2:], badge, foil)



def _stencil(s, x, y, w):
    # Small maintenance plates are an inference at this atlas resolution.
    # Abstracted line weights only, no invented operator or inspection text.
    p = s.poly
    p('D3D6D4', (x, y), (x+w, y), (x+w, y+w), (x, y+w))
    p('923431', (x, y), (x+2.2, y), (x+2.2, y+w), (x, y+w))
    s.line('6C706F', 1.6, (x+4, y+2), (x+w-1, y+2))
    s.line('868988', 1.3, (x+4, y+5), (x+w-2, y+5))


def engine(code, colors, s):
    if code == 'TR':
        _rolls_royce(s)
    elif code == 'VJ':
        s.star('F6CF31', 50, 48, 46.5, ratio=.382, aspect=.57)
        _stencil(s, 20, 86, 11)
        _stencil(s, 37, 87, 10)
    elif code in ('GK', 'PR'):
        _stencil(s, 25 if code == 'GK' else 23, 44 if code == 'GK' else 57, 17)
    else:
        return False
    return True


def wingtip(code, colors, starboard, s):
    # A321 sharklet. The projected blank measures 2.549 by 1.669 metres.
    if code == 'PR':
        _sun(s, colors[0], colors[1], lambda x, y: (21+.82*x-.20*y, y))
    elif code == 'VJ':
        s.im.paste('#'+colors[0], (0, 0, s.w, s.h))
        xy = _slant((38*1.527, 75), (89*1.527, 6), 1074, 95, starboard)
        def project(x, y):
            xx, yy = xy(x, y)
            return xx/1.527, yy
        _print(s, _VIET, project, _LETTER, (1, 6, 9, 16))
    else:
        return False
    return True
