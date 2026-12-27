"""Reconstructed, static front-of-house graphics for KIX T1 arrivals.

The three quarter and head-on views of H38 / H40 in the north hall are
https://www.aviationwire.jp/archives/320349 (frames 0779, 0663, 0705)
https://travel.watch.impress.co.jp/docs/news/1670582.html (frames 02–08)
The footprint stickers appear in frame 0066 of the south hall preview
https://www.aviationwire.jp/archives/318504
The separate Japanese walk-through lane follows the installation photo
https://www.watch.impress.co.jp/docs/news/1672567.html

These are illustrations, not functional QR codes, travel documents or a
reproduction of any operational software. Prompts and colours are estimates.
"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


FONTS = Path('/System/Library/Fonts')
EN = FONTS / 'Supplemental/Arial.ttf'
BOLD = FONTS / 'Supplemental/Arial Bold.ttf'
JP = next(FONTS.glob('*角* W6.ttc'))


@lru_cache(maxsize=24)
def _font(face, size):
    return ImageFont.truetype(str(face), size)


def _text(d, x, y, s, size, col, face=BOLD):
    d.text((x, y), s, fill=col, font=_font(face, size), anchor='mm')


def _kiosk():
    im = Image.new('RGB', (234, 416), '#E7F3FA')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 233, 119), '#144FC3')
    d.polygon([(53, 37), (60, 36), (73, 47), (94, 55), (97, 60),
               (92, 65), (61, 54), (48, 54), (46, 49), (58, 47)], 'white')
    d.line((48, 80, 98, 80), 'white', 4)
    for i, word in enumerate(('Visit', 'Japan', 'Web')):
        d.text((115, 24+i*24), word, fill='white', font=_font(BOLD, 20))
    _text(d, 117, 146, 'Scan your QR', 16, '#192636')
    _text(d, 117, 166, 'for Immigration / Customs', 12, '#192636', EN)
    _text(d, 117, 191, '二次元コードを', 12, '#374451', JP)
    _text(d, 117, 211, '読み取ってください', 12, '#374451', JP)
    d.ellipse((28, 353, 208, 384), '#D4E1EC')
    d.polygon([(71, 384), (66, 341), (49, 293), (59, 286), (78, 303),
               (150, 317), (167, 276), (180, 281), (172, 333),
               (155, 372), (157, 386)], '#DDBCA5')
    d.rounded_rectangle((77, 237, 157, 378), 10, fill='#1D334B')
    d.rounded_rectangle((82, 247, 152, 365), 5, fill='#FBFEFF')
    d.rectangle((82, 249, 152, 263), '#2659BA')
    # Stylised blocks with no alignment patterns or encoded content.
    for i in range(9):
        for j in range(9):
            if (i*3+j+i*j*5) % 7 < 3:
                d.rectangle((95+i*5, 285+j*5, 98+i*5, 288+j*5), '#485D71')
    return im


def _tray():
    im = Image.new('RGB', (372, 186), '#EEEDE9')
    d = ImageDraw.Draw(im)
    hand = [(7, 182), (9, 101), (15, 93), (24, 97), (30, 122), (29, 67),
            (39, 59), (47, 64), (50, 117), (56, 60), (64, 56), (70, 65),
            (70, 126), (86, 110), (94, 110), (98, 119), (77, 160), (75, 184)]
    for mirror in (False, True):
        d.line([(371-x if mirror else x, y) for x, y in hand], '#AEAFB0', 2)
        x = 307 if mirror else 65
        d.rounded_rectangle((x-14, 45, x+13, 85), 7, fill='#34404C')
        d.rounded_rectangle((x-11, 49, x+10, 81), 4, fill='#1D2126')
        d.line((x-7, 74, x+6, 74), '#4D5A64', 1)
    d.rectangle((104, 20, 206, 161), '#171C20')
    d.rectangle((110, 31, 200, 106), '#36434C')
    d.polygon([(110, 105), (110, 31), (180, 31), (130, 105)], '#576776')
    for x in (107, 203):
        d.line((x, 108, x, 136), '#EDAC50', 3)
    d.rectangle((142, 123, 166, 151), outline='white', width=2)
    d.ellipse((148, 129, 159, 140), outline='white')
    d.line((149, 145, 159, 145), 'white', 1)
    d.rounded_rectangle((220, 52, 276, 147), 3, '#CED0CF', '#949796')
    d.rectangle((224, 56, 272, 143), '#FAF9F8')
    d.rectangle((230, 68, 266, 80), '#747F83')
    d.polygon([(230, 84), (266, 84), (248, 133)], '#DBE3E9')
    return im


def _stop():
    im = Image.new('RGB', (160, 160), '#BA4137')
    d = ImageDraw.Draw(im)
    d.rectangle((7, 7, 152, 152), '#F7D34B')
    _text(d, 80, 31, 'STOP', 32, '#28252C')
    for x in (54, 106):
        d.ellipse((x-15, 61, x+15, 109), '#27272D')
        d.rounded_rectangle((x-11, 87, x+11, 116), 6, '#27272D')
        d.rounded_rectangle((x-10, 120, x+10, 137), 5, '#27272D')
    return im


def _gate():
    im = Image.new('RGB', (128, 320), '#121B21')
    d = ImageDraw.Draw(im)
    d.polygon([(5, 7), (121, 7), (5, 184)], '#1B2931')
    # The upper glass appears dark in 0647/0789. The green lane arrows
    # are on the rounded cabinet noses, separate from this small prompt.
    d.rectangle((4, 251, 123, 313), '#B6CAD1')
    d.rectangle((10, 264, 34, 300), '#915050')
    d.ellipse((16, 273, 28, 285), outline='#F9D898', width=2)
    _text(d, 78, 272, 'パスポート', 13, '#203040', JP)
    _text(d, 78, 294, 'Passport', 14, '#203040')
    return im


def _walk():
    im = Image.new('RGB', (92, 138), '#223542')
    d = ImageDraw.Draw(im)
    for i, (col, fg) in enumerate((('#C2DEE9', '#2A5F7C'),
                                    ('#2A9E78', '#FFFFFF'), ('#954BBA', '#FFFFFF'))):
        y = i*46
        d.rectangle((0, y+1, 91, y+44), col)
        x = 46
        if i == 0:
            d.ellipse((x-5, y+7, x+5, y+17), fg)
            d.line([(x+1,y+18),(x-2,y+26),(x-10,y+37)], fg, 4)
            d.line([(x-7,y+24),(x+1,y+18),(x+9,y+24)], fg, 3)
            d.line([(x-2,y+25),(x+8,y+36)], fg, 4)
        elif i == 1:
            d.rounded_rectangle((33, y+11, 57, y+35), 4, outline=fg, width=3)
            d.ellipse((39, y+15, 51, y+26), fg)
            d.line((39, y+30, 51, y+30), fg, 2)
        else:
            d.ellipse((35, y+11, 56, y+32), outline=fg, width=3)
            d.line((42, y+16, 42, y+21), fg, 2)
            d.line((49, y+16, 49, y+21), fg, 2)
            d.arc((40, y+17, 51, y+27), 0, 180, fg, 2)
    return im


def _digits(chars, bg, fg, face, size=43):
    # One strip shared by all numbered piers. Each cell has its own margin.
    im = Image.new('RGB', (len(chars)*40, 60), bg)
    d = ImageDraw.Draw(im)
    for i, s in enumerate(chars):
        _text(d, 20+i*40, 31, s, size, fg, face)
    return im


def _notice():
    im = Image.new('RGB', (172, 124), '#F2EFEB')
    d = ImageDraw.Draw(im)
    d.rectangle((4, 4, 167, 119), outline='#BDC0C1', width=2)
    _text(d, 86, 21, 'ゲートにご注意', 16, '#B34339', JP)
    _text(d, 86, 45, 'Caution', 18, '#39373A')
    for x in (50, 122):
        d.polygon([(x-26,108), (x,60), (x+26,108)], '#22252B')
        d.polygon([(x-20,104), (x,68), (x+20,104)], '#F8D857')
        _text(d, x, 88, '!', 25, '#22252B')
    return im


def signs():
    return {
        'ingress_lcd_vjw': _kiosk(),
        'ingress_panel_vjw_tray': _tray(),
        'ingress_film_stop': _stop(),
        'ingress_lcd_passport': _gate(),
        'ingress_lcd_wtg': _walk(),
        'ingress_print_gate_notice': _notice(),
        'ingress_film_unit': _digits('0123456789H', '#151A1D', '#E2E6E5', EN),
        'ingress_film_lane': _digits('12345678', '#ECECE7', '#161C23', BOLD, 49),
    }
