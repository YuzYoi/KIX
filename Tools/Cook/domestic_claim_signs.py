"""T1 domestic arrivals, south return corridor and baggage hall.

Field references for the one-way gate, black/yellow blades, three column
numbers and blue portrait screens:
https://www.fly-kix.jp/efforts/report/article/2022/10/24593/ (photos 15–16)
https://rtwtabizuki.com/airport/15939/ (last three photographs)
https://www.mlit.go.jp/koku/content/001578606.pdf#page=6 (fig. 10)

The directions follow the photographed flow. Symbols and small print are
redrawn. Published arrival times do not establish carousel assignments.
The LCD shows baggage advice, not a guessed assignment or delivery time.
"""

from PIL import Image, ImageDraw
from canyon_signs import FONT, JA, JA_BOOK, KO, ZH, WHITE, legend, symbol

BLACK = '#211F23'
YELLOW = '#E6EF51'
RED = '#B72D2B'
BLUE = '#172F86'


def plate(w, h, background=BLACK):
    image = Image.new('RGB', (w, h), background)
    return image, ImageDraw.Draw(image)


def transfer_symbol(image, x, y, size):
    """The green-yellow interchange tile has two aircraft and a walker."""
    tile, d = plate(192, 192)
    d.rounded_rectangle((0, 0, 191, 191), 10, fill=YELLOW)
    for i in (-1, 1):
        def point(u, v):
            return 96+i*(u-96), v
        d.polygon([point(a, b) for a, b in (
            (12, 40), (20, 39), (34, 47), (61, 36), (44, 19),
            (51, 16), (74, 30), (90, 24), (91, 32), (33, 59))], fill=BLACK)
    d.ellipse((96, 51, 119, 74), BLACK)
    d.line([(56, 105), (92, 84), (105, 88), (124, 108), (145, 108)], BLACK, 10)
    d.line([(102, 86), (88, 121), (117, 139), (125, 168)], BLACK, 15)
    d.line([(88, 121), (78, 150), (55, 174)], BLACK, 12)
    d.rounded_rectangle((39, 109, 70, 132), 4, BLACK)
    image.paste(tile.resize((size, size), Image.Resampling.LANCZOS), (x, y))


def transfer(image, d, x, y, w, h):
    transfer_symbol(image, x, y, h)
    l = x+h+8
    r = x+w
    legend(d, (l, y, r, y+.36*h), '国際線 乗り継ぎ', 29, YELLOW, JA)
    legend(d, (l, y+.39*h, r, y+.71*h), 'International Transfer', 23, YELLOW)
    mid = l+(r-l)*.47
    legend(d, (l, y+.75*h, mid-3, y+h), '国际航线转机', 16, YELLOW, ZH)
    legend(d, (mid+3, y+.75*h, r, y+h), '국제선 환승', 16, YELLOW, KO)


def arrival():
    image, d = plate(628, 99)
    symbol(image, 9, 15, 69, 'up', YELLOW, BLACK)
    symbol(image, 87, 14, 71, 'arrival', YELLOW, BLACK)
    legend(d, (170, 13, 289, 41), '到 着', 31, YELLOW, JA)
    legend(d, (170, 44, 287, 66), 'Arrivals', 26, YELLOW)
    legend(d, (170, 71, 219, 87), '到达', 16, YELLOW, ZH)
    legend(d, (224, 71, 282, 87), '도착', 16, YELLOW, KO)
    transfer(image, d, 295, 14, 317, 71)
    return image


def exit_board(hanging):
    if hanging:
        image, d = plate(308, 134)
        symbol(image, 8, 12, 62, 'up', YELLOW, BLACK)
        legend(d, (81, 10, 206, 66), '出 口', 56, YELLOW, JA)
        legend(d, (219, 12, 298, 38), 'Exit', 29, YELLOW)
        legend(d, (219, 41, 289, 65), '출구', 22, YELLOW, KO)
        transfer(image, d, 84, 74, 215, 49)
    else:
        image, d = plate(490, 86)
        legend(d, (18, 14, 146, 72), '出 口', 57, YELLOW, JA)
        legend(d, (158, 16, 228, 43), 'Exit', 30, YELLOW)
        legend(d, (158, 48, 225, 69), '출구', 22, YELLOW, KO)
        transfer(image, d, 233, 15, 244, 56)
    return image


def no_return(wide):
    image, d = plate(470 if wide else 196, 40 if wide else 49, '#F1EFE9')
    x, y, r = (87, 20, 15) if wide else (25, 24, 16)
    d.ellipse((x-r, y-r, x+r, y+r), RED)
    d.rounded_rectangle((x-r+4, y-3, x+r-4, y+3), 1, WHITE)
    jp = '再入場できません'
    if wide:
        legend(d, (113, 6, 314, 34), jp, 26, BLACK, JA)
        legend(d, (327, 11, 443, 32), 'No Re-entry', 17, BLACK)
    else:
        legend(d, (49, 6, 188, 24), jp, 17, BLACK, JA)
        legend(d, (49, 28, 188, 42), 'No Re-entry', 14, BLACK)
    return image


def number(n):
    image, d = plate(142, 61)
    legend(d, (5, 7, 137, 54), str(n), 61, YELLOW, FONT, 'center')
    return image


def bags():
    image, d = plate(314, 70)
    symbol(image, 10, 9, 52, 'bags', YELLOW, BLACK)
    legend(d, (74, 8, 243, 35), '手荷物受取', 29, YELLOW, JA)
    legend(d, (74, 40, 243, 61), 'Baggage Claim', 22, YELLOW)
    symbol(image, 249, 8, 54, 'right', YELLOW, BLACK)
    return image


def monitor():
    image, d = plate(186, 282, '#11215E')
    d.rectangle((0, 0, 185, 48), '#0D1643')
    d.rectangle((0, 47, 185, 49), '#9CD6F8')
    symbol(image, 9, 8, 33, 'bags', WHITE, '#0D1643')
    legend(d, (51, 6, 177, 23), '手荷物受取', 19, WHITE, JA)
    legend(d, (51, 27, 177, 41), 'Baggage Claim', 15, '#ADE4FF')
    d.rectangle((0, 50, 185, 154), BLUE)
    d.rounded_rectangle((59, 65, 100, 91), 5, outline=WHITE, width=4)
    d.rounded_rectangle((30, 81, 125, 136), 7, '#CBE9FF', outline=WHITE, width=2)
    for u in (46, 105):
        d.rectangle((u, 82, u+6, 135), '#579BD7')
        d.ellipse((u, 136, u+6, 142), WHITE)
    d.line((97, 72, 115, 64, 134, 88), '#FFDB70', width=3)
    d.polygon([(117, 89), (134, 78), (151, 89), (151, 133), (117, 133)], '#FFDC72')
    d.ellipse((131, 86, 137, 92), BLUE)
    for u in (121, 124, 127, 131, 137, 140, 142, 146):
        d.line((u, 102, u, 123), BLACK, 1+int(u in (127, 137, 142)))
    for i, line in enumerate(('お手荷物の取り違えに', 'ご注意ください')):
        legend(d, (5, 163+i*21, 181, 182+i*21), line, 17, WHITE, JA, 'center')
    for i, line in enumerate(('Please check your', 'baggage tag.')):
        legend(d, (5, 211+i*18, 181, 227+i*18), line, 16, '#BCDEFF', FONT, 'center')
    d.rectangle((0, 254, 185, 281), '#204495')
    legend(d, (5, 257, 181, 278), '国内線  Domestic', 14, WHITE, JA_BOOK, 'center')
    return image


def lift(level):
    image, d = plate(137, 49)
    symbol(image, 6, 6, 37, 'lift', '#B0E6DF', BLACK)
    legend(d, (53, 5, 128, 43), f'{level}F', 34, '#B0E6DF', FONT, 'center')
    return image


def trolley(blue):
    ink = '#2367AD' if blue else '#167F4B'
    image, d = plate(63, 175, ink)
    d.ellipse((10, 8, 52, 50), WHITE)
    d.line([(17, 21), (22, 21), (27, 35), (39, 35)], ink, 3)
    d.polygon([(24, 23), (44, 23), (40, 32), (27, 32)], ink)
    for x in (29, 38):
        d.ellipse((x-2, 37, x+2, 41), ink)
    for j, t in enumerate('手荷物カート'):
        if t == 'ー':
            d.line((31, 57+j*19, 31, 71+j*19), WHITE, 2)
        else:
            legend(d, (16, 55+j*19, 47, 73+j*19), t, 18, WHITE, JA, 'center')
    return image.resize((46, 128), Image.Resampling.LANCZOS)


def bay():
    """Aqua display on the stair axis, visible through the one-way gate.

    The advert in the opening-day photograph is illegible. This original
    illustration uses the two-island outline in Osaka FY2024 p.5 fig.1-2,
    simplified in the same orientation as the control.py plan.
    https://www.pref.osaka.lg.jp/documents/119600/r6nennpou_ikkatu.pdf#page=5
    """
    image, d = plate(768, 384)
    for j in range(384):
        d.line((0, j, 767, j), (37+j//4, 133+j//5, 176+j//7))
    def p(x, y):
        return round(570-.066*x+.052*y), round(181+.048*x+.056*y)
    for outline in (
            ((-1674, 146), (-1674, 995), (-1556, 995), (-1556, 896),
             (-793, 817), (1910, 817), (2270, 896), (2701, 896),
             (2701, -355), (-1174, -355)),
            ((-1850, -814), (-1450, -1149), (-1210, -1350), (-1210, -1903),
             (-795, -1903), (-469, -1822), (3130, -1903), (3556, -1903),
             (3556, -1184), (1720, -1184), (1720, -556), (-1450, -556),
             (-1450, -804))):
        d.polygon([p(*q) for q in outline], '#C4E4CE', outline=WHITE, width=3)
    for x, y, width, length in ((557, 652, 9, 3500), (1164, -1652, 9, 4000),
                                (0, 95, 7, 1630), (638, -1000, 12, 375)):
        d.line([p(x-length/2, y), p(x+length/2, y)], '#416781', width)
    d.line([p(-224, 0), p(224, 0)], WHITE, 12)
    d.line([p(-1590, 545), p(-1540, 2610)], WHITE, 6)
    legend(d, (32, 29, 228, 124), 'KIX', 117, WHITE)
    legend(d, (33, 131, 245, 173), '関西国際空港', 35, WHITE, JA)
    legend(d, (34, 188, 247, 211), 'Kansai International Airport', 17, WHITE)
    return image.resize((192, 96), Image.Resampling.LANCZOS)


def sorting(kind):
    image, d = plate(139, 66, '#F0F3F5')
    ink = '#43578B' if kind else '#984747'
    ja, en = (('びん・缶・ペットボトル', 'Bottles & cans') if kind
              else ('燃えるごみ', 'Burnable waste'))
    legend(d, (6, 7, 133, 24), ja, 17, BLACK, JA)
    legend(d, (6, 27, 133, 44), en, 15, ink)
    d.rectangle((0, 53, 138, 65), ink)
    return image


def signs():
    return {
        'dom_way_cl_arrival': arrival(),
        'dom_way_cl_ahead': exit_board(True),
        'dom_way_cl_bags': bags(),
        'dom_way_cl_exit': exit_board(False),
        'dom_panel_cl_warning': no_return(True).resize((384, 33), Image.Resampling.LANCZOS),
        'dom_film_cl_warning': no_return(False).resize((180, 45), Image.Resampling.LANCZOS),
        'dom_lcd_cl_claim': monitor(),
        'dom_lit_cl_bay': bay(),
        'dom_print_cl_cart': trolley(False),
        'dom_print_cl_cart_blue': trolley(True),
        **{f'dom_lit_cl_n{i}': number(i).resize((112, 48), Image.Resampling.LANCZOS) for i in (1, 2, 3)},
        **{f'dom_way_cl_lift{i}': lift(i) for i in (1, 2)},
        **{f'dom_print_cl_sort{i}': sorting(i) for i in (0, 1)},
    }
