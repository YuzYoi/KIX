"""International arrivals, from the wing galleries to the main building.

All artwork is drawn offline. Sources identify fixtures or readable legends.
Face sizes, type, pictogram outlines and colours are estimates in this scene.

* https://pattayalife.net/archives/73027 (North Wing, April 2025)
  In the first kiosk photo a white-on-dark board points right. The blue wall
  sign has three symbols. The next view shows the narrow blue column marker.
  https://flight-report.com/en/report/48697/singapore-airlines-sq618-singapore-sin-osaka-kix/
  shows the older four-language legends and dotted transfer pictogram clearly.
  https://ameblo.jp/bloominglife3/entry-12939896816.html and
  https://blog.naver.com/s00444-/223609394664 inform the station marker.
  Secondary translations and type below the rule are reconstructed.
* https://voyage.pen-and.co.jp/br132-report/ (BR132, 8 May 2026)
  At 11:50, photos 031657470 and 032022519 show the Stop 2 header and the
  paired yellow Transfer / black Arrivals board after leaving the shuttle.
  References/03_Renovation/Populous_2026/07_pop0_21.webp shows the related
  arrow, symbol and type hierarchy in the renovated terminal.
* https://g8906011.pixnet.net/blog/posts/9577793736 (1747578948-2254246119)
  confirms the blue door header, 2–6 min and Main Terminal / Stop 2.
  https://note.com/tami_log/n/n4a7853930e43 (2025/26, departure side)
  confirms the four legends at Stop 3 and the red anti-rushing decal.
  Opposite hands, and the same arrival header at Stop 3, are inferred.
* https://www.kansai-airport.or.jp/en/notices/4273 places integrated kiosks
  at the arrival shuttle stations. The specific South Midway exception
  appears at https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=4 .
  The kiosks share the main hall reader and screen. The service LCD is
  illustrative. No live times, scannable credentials or ads are used.
* https://www.jal.co.jp/jp/en/inter/airport/kix/info/ shows quarantine and
  immigration on 3F before the descent to baggage claim. These signs lead to
  the main building and never offer onward service between wing stops.
* 野村 剛, ウイングシャトル, Airport Review 90 (1994), pp. 144 and 146
  https://archiveservier-airportreview-s3.s3-ap-northeast-1.amazonaws.com/target/target4/1994%E5%B9%B490%E5%8F%B7/1994%E5%B9%B4_090%E5%8F%B7_%E3%80%8C%E3%82%A6%E3%82%A4%E3%83%B3%E3%82%B0%E3%82%B7%E3%83%A3%E3%83%88%E3%83%AB%E3%80%8D.pdf
  identifies the platform LCDs and the stop indicator over the car doors.
  The latter uses the model's display material and a fixed destination.
  Its original panel technology and exact lettering are unverified.
"""
from math import cos, radians, sin

from PIL import Image, ImageDraw

from canyon_signs import FONT, JA, JA_BOOK, KO, ZH, legend


INK = '#171E32'
WHITE = '#FBFAEE'
BLUE = '#30416E'
YELLOW = '#F6ED30'
BLACK = '#231F21'


def _label(d, x, y, width, text, size, face=FONT, color=WHITE, align='center'):
    """Fit by ink bounds, keeping Latin and CJK on the same optical centre."""
    legend(d, (x, y-size*.54, x+width, y+size*.54), text, size, color, face, align)


def _arrow(im, x, y, size, direction, fg, bg):
    # Broad, straight-cut arrows on the old wing boxes. The renewed main
    # corridor uses a narrower upward stroke with small rounded ends.
    tile = Image.new('RGB', (240, 240), bg)
    d = ImageDraw.Draw(tile)
    if bg in (YELLOW, BLACK):
        d.line([(25, 114), (120, 19), (215, 114)], fg, 25, joint='curve')
        d.line((120, 20, 120, 218), fg, 25)
        for a, b in ((25, 114), (215, 114), (120, 218), (120, 19)):
            d.ellipse((a-12, b-12, a+12, b+12), fg)
    else:
        d.polygon([(4, 120), (100, 25), (153, 25), (77, 100), (235, 100),
                   (235, 140), (77, 140), (153, 215), (100, 215)], fg)
        if direction == 'right':
            tile = tile.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        elif direction == 'up':
            tile = tile.transpose(Image.Transpose.ROTATE_270)
    im.paste(tile.resize((size, size), Image.Resampling.LANCZOS), (x, y))


def _shuttle(d, x, y, w, car, glass):
    """The KIX side-view cabin with three figures and two sloping end bays."""
    def pts(*points):
        return [(x+u*w/100, y+v*w/100) for u, v in points]
    d.polygon(pts((12, 1), (88, 1), (100, 29), (94, 41), (6, 41), (0, 29)), car)
    d.polygon(pts((14, 4), (27, 4), (27, 27), (5, 27)), glass)
    d.polygon(pts((73, 4), (86, 4), (95, 27), (73, 27)), glass)
    d.rectangle(pts((30, 4), (70, 39)), glass)
    for u in (38, 50, 62):
        d.ellipse(pts((u-3, 8), (u+3, 14)), car)
        d.rectangle(pts((u-5, 16), (u+5, 26)), car)
        for j in (-3, 1):
            d.rectangle(pts((u+j, 24), (u+j+2, 38)), car)


def _tile(im, x, y, size, kind, paper=WHITE, ink=INK):
    tile = Image.new('RGB', (240, 240), paper)
    d = ImageDraw.Draw(tile)
    if kind == 'shuttle':
        _shuttle(d, 20, 26, 200, ink, paper)
        for v, s in ((142, 1), (197, -1)):
            d.line((84, v, 156, v), ink, 12)
            d.line([(120+s*12, v-20), (120+s*36, v), (120+s*12, v+20)],
                   ink, 12, joint='curve')
    elif kind == 'transfer':
        for u, v in ((80, 152), (156, 74)):
            d.polygon([(u+a, v+b) for a, b in (
                (-5, -49), (0, -56), (5, -49), (6, -15), (53, 9), (53, 20),
                (6, 6), (5, 32), (19, 43), (19, 49), (0, 45), (-19, 49),
                (-19, 43), (-5, 32), (-6, 6), (-53, 20), (-53, 9), (-6, -15))], ink)
        for start in (0, 180):
            for j in range(6):
                a = radians(start+16*j)
                u, v = 120+91*cos(a), 120+91*sin(a)
                r = 4+j*.8
                d.ellipse((u-r, v-r, u+r, v+r), ink)
    elif kind == 'bags':
        d.rounded_rectangle((96, 52, 144, 88), 6, outline=ink, width=8)
        d.rounded_rectangle((39, 70, 201, 183), 8, ink)
        for u in (66, 174):
            d.line((u, 65, u, 188), paper, 9)
    elif kind == 'arrive':
        d.ellipse((59, 19, 94, 54), ink)
        d.polygon([(62, 62), (42, 84), (34, 141), (46, 146), (60, 106),
                   (54, 214), (72, 214), (79, 150), (89, 214), (107, 214),
                   (96, 106), (127, 133), (136, 119), (105, 89), (94, 63)], ink)
        d.rounded_rectangle((148, 127, 181, 161), 4, outline=ink, width=8)
        d.rounded_rectangle((126, 146, 204, 208), 6, ink)
    elif kind == 'passport':
        d.ellipse((81, 49, 141, 109), ink)
        d.polygon([(58, 55), (132, 36), (157, 51), (91, 70), (45, 63)], ink)
        d.polygon([(78, 116), (138, 116), (151, 143), (202, 124), (204, 145),
                   (140, 166), (125, 150), (125, 191), (58, 191), (58, 135)], ink)
        d.line((169, 129, 201, 88), ink, 12)
        d.rectangle((35, 197, 214, 211), ink)
    else:
        raise ValueError(kind)
    im.paste(tile.resize((size, size), Image.Resampling.LANCZOS), (x, y))


def _gallery(direction):
    # Read the closest symbol to the arrow first. Swap blocks, never glyphs.
    im = Image.new('RGB', (880, 160), INK)
    d = ImageDraw.Draw(im)
    right = direction == 'right'
    _arrow(im, 739 if right else 19, 20, 120, direction, WHITE, INK)
    for x, icon, ja, en, zh, ko in (
        (153, 'bags', '到 着', 'Arrivals', '到达', '도착'),
        (503, 'transfer', '乗り継ぎ', 'Transfer', '转机', '환승'),
    ):
        _tile(im, im.width-x-104 if right else x, 28, 104, icon)
        u = im.width-x-328 if right else x+118
        _label(d, u, 38, 209, ja, 48 if icon == 'bags' else 42, JA)
        _label(d, u, 87, 209, en, 37)
        _label(d, u+19, 126, 80, zh, 27, ZH)
        _label(d, u+107, 126, 80, ko, 27, KO)
    return im.resize((704, 128), Image.Resampling.LANCZOS)


def _transfer():
    im = Image.new('RGB', (1408, 176), BLACK)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 756, 175), YELLOW)
    for x, kind, ja, en, zh, ko, fg, bg, w in (
        (0, 'transfer', '乗り継ぎ', 'Transfer', '转机', '환승', BLACK, YELLOW, 296),
        (757, 'arrive', '到 着', 'Arrivals', '到达', '도착', YELLOW, BLACK, 190),
    ):
        _arrow(im, x+25, 39, 98, 'up', fg, bg)
        _tile(im, x+147, 36, 104, kind, fg, bg)
        _label(d, x+263, 88, w, ja, 80, JA, fg)
        u = x+279+w
        _label(d, u, 62, 165, en, 42, FONT, fg)
        _label(d, u, 115, 74, zh, 31, ZH, fg)
        _label(d, u+89, 115, 74, ko, 31, KO, fg)
    return im.resize((1088, 136), Image.Resampling.LANCZOS)


def _station():
    im = Image.new('RGB', (450, 500), '#23345A')
    d = ImageDraw.Draw(im)
    for i, name in enumerate(('shuttle', 'bags', 'transfer')):
        _tile(im, 27+136*i, 33, 122, name)
    for y, text, size, face in (
        (207, '到着・乗り継ぎ用', 47, JA),
        (268, 'シャトルのりば', 54, JA),
        (336, 'Shuttle Station', 47, FONT),
        (383, 'for Arrival and Transfer', 32, FONT),
    ):
        _label(d, 27, y, 396, text, size, face, WHITE, 'left')
    d.line((27, 417, 423, 417), '#92A8BD', 2)
    _label(d, 28, 453, 165, '接驳车站', 30, ZH)
    _label(d, 194, 453, 229, '셔틀 승차장', 30, KO)
    return im.resize((378, 420), Image.Resampling.LANCZOS)


def _header(stop, direction):
    """Opaque blue door fascia. Left and right refer to the viewer's hand."""
    im = Image.new('RGB', (1080, 240), BLUE)
    d = ImageDraw.Draw(im)
    left = direction == 'left'
    dest, origin = (185, 895) if left else (895, 185)
    d.rectangle((dest-127, 25, dest+127, 108), '#F2B446')
    _tile(im, dest-100, 34, 65, 'passport', INK, WHITE)
    for y, text, face, size in (
        (41, '入国審査', JA, 19), (63, '乗り継ぎ検査', JA, 19),
        (83, 'Immigration', FONT, 14), (98, 'Transfer Security Check', FONT, 13),
    ):
        _label(d, dest-24, y, 146, text, size, face, INK, 'left')
    d.rectangle((origin-84, 25, origin+84, 108), '#BC443D')
    _label(d, origin-75, 45, 150, '現在地', 26, JA)
    _label(d, origin-75, 75, 150, 'You are here', 22)
    _label(d, origin-76, 96, 75, '现在位置', 15, ZH)
    _label(d, origin+1, 96, 75, '현재위치', 15, KO)
    names = ('中間駅', 'Stop 2', '中间车站', '중간역') if stop == 'mid' else (
        '先端駅', 'Stop 3', '终点站', '선단역')
    for x, (ja, en, zh, ko) in ((dest, ('本館駅', 'Main Terminal', '主楼车站', '본관역')),
                                (origin, names)):
        _label(d, x-127, 139, 254, ja, 34, JA)
        _label(d, x-127, 176, 254, en, 29)
        _label(d, x-97, 207, 99, zh, 20, ZH)
        _label(d, x+7, 207, 86, ko, 20, KO)
    _shuttle(d, 467, 25, 146, WHITE, BLUE)
    gold = '#F4D98A'
    for j in range(36):
        x = 336+j*11.65
        d.ellipse((x-3, 95, x+3, 101), gold)
    x, s = (327, 1) if left else (753, -1)
    d.line([(x+35*s, 77), (x, 98), (x+35*s, 119)], gold, 5, joint='curve')
    d.rounded_rectangle((375, 125, 705, 199), 9, '#E9E7DD')
    _label(d, 385, 161, 127, '2〜6', 58, JA_BOOK, INK)
    _label(d, 518, 150, 33, '分', 25, JA, INK)
    _label(d, 512, 179, 45, 'min.', 18, FONT, INK)
    _label(d, 566, 148, 129, '間隔で運行中', 20, JA, INK)
    _label(d, 566, 178, 129, 'Runs every', 19, FONT, INK)
    return im.resize((972, 216), Image.Resampling.LANCZOS)


def _door():
    # Glass sticker outside the moving door leaf. Red ring, painted jambs
    # and green running figure follow the close view of the Stop 3 route.
    im = Image.new('RGB', (468, 600), '#F5F1E4')
    d = ImageDraw.Draw(im)
    red, green = '#AE202C', '#215C3A'
    d.rounded_rectangle((5, 5, 462, 594), 20, outline=red, width=9)
    for x in (100, 236):
        d.rectangle((x, 112, x+131, 294), outline='#646452', width=6)
        d.rounded_rectangle((x+8, 124, x+123, 203), 11, outline='#646452', width=5)
    for x, s in ((161, 1), (307, -1)):
        d.line((x-29*s, 224, x+29*s, 224), '#B38226', 12)
        d.polygon([(x+21*s, 206), (x+44*s, 224), (x+21*s, 242)], '#B38226')
    d.ellipse((216, 112, 248, 144), green)
    for points, width in (
        ([(171, 195), (195, 153), (223, 159), (265, 183), (281, 155)], 14),
        ([(226, 154), (201, 226), (260, 261), (310, 258)], 21),
        ([(206, 215), (198, 257), (153, 307)], 21),
    ):
        d.line(points, green, width, joint='curve')
    d.ellipse((43, 35, 425, 417), outline=red, width=25)
    d.line((93, 95, 375, 357), red, 23)
    _label(d, 23, 465, 422, '駆け込み乗車は危険', 46, JA, BLACK)
    _label(d, 23, 539, 422, "Don't rush into the Shuttle", 32, FONT, BLACK)
    return im.resize((156, 200), Image.Resampling.LANCZOS)


def _column():
    # The upper field marks the shuttle. The small lower text by the kiosk
    # bank is indistinct, so give the fixture's official name in that space.
    im = Image.new('RGB', (200, 560), '#283A5E')
    d = ImageDraw.Draw(im)
    _tile(im, 39, 23, 122, 'shuttle')
    _label(d, 12, 181, 176, 'シャトルのりば', 25, JA)
    _label(d, 12, 218, 176, 'Shuttle Station', 24)
    _label(d, 12, 253, 82, '接驳车站', 17, ZH)
    _label(d, 95, 253, 95, '셔틀 승차장', 17, KO)
    d.line((15, 284, 184, 284), '#9DAFBF', 2)
    _tile(im, 17, 311, 76, 'bags')
    _tile(im, 107, 311, 76, 'transfer')
    _label(d, 12, 431, 176, '共同キオスク', 25, JA)
    _label(d, 12, 472, 176, 'Integrated', 24)
    _label(d, 12, 507, 176, 'Kiosks', 24)
    return im.resize((150, 420), Image.Resampling.LANCZOS)


def _service():
    # The station fascia gives a frequency, not a promised departure minute.
    # Its wording also appears here on a reconstructed 16:9 information page.
    im = Image.new('RGB', (704, 396), '#10285A')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 703, 83), '#1B469A')
    _shuttle(d, 28, 23, 92, WHITE, '#1B469A')
    _label(d, 147, 43, 282, 'ウイングシャトル', 35, JA)
    _label(d, 459, 43, 219, 'Wing Shuttle', 35)
    _label(d, 30, 161, 644, '本館駅行き', 86, JA)
    _label(d, 30, 248, 644, 'For Main Terminal', 55)
    d.rectangle((0, 303, 703, 395), '#D5E1EF')
    _label(d, 18, 350, 315, '2〜6分間隔', 47, JA, INK)
    d.line((352, 318, 352, 380), '#788AA6', 2)
    _label(d, 373, 350, 309, 'Every 2–6 min.', 39, FONT, INK)
    return im.resize((640, 360), Image.Resampling.LANCZOS)


def _destination():
    im = Image.new('RGB', (512, 90), '#141B29')
    d = ImageDraw.Draw(im)
    _label(d, 16, 45, 158, '本館駅', 51, JA)
    _label(d, 201, 45, 295, 'Main Terminal', 41)
    return im


def signs():
    # The 420 px column and station fields share a packing row. The small
    # display and door artwork keep their higher near-view sampling density.
    result = {
        'wingin_lit_transfer_up': _transfer(),
        'wingin_panel_shuttle': _station(),
        'wingin_film_door': _door(),
        'wingin_panel_kiosk': _column(),
        'wingin_lcd_service': _service(),
        'wingin_lcd_main': _destination(),
    }
    for turn in ('up', 'left', 'right'):
        result['wingin_way_arrive_'+turn] = _gallery(turn)
    for stop in ('mid', 'tip'):
        for turn in ('left', 'right'):
            result[f'wingin_panel_{stop}_{turn}'] = _header(stop, turn)
    return result
