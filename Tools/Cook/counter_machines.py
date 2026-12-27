"""KIX T1 common-use passenger touchscreens, drawn in display coordinates.

The white freestanding kiosk and the E11–12 bag drop use different software.
The carrier menu is the photographed equipment selection, independent of
the live desks. No boarding credentials, usable barcodes or staff screens.

https://kamitora.blog.jp/archives/39386780.html
https://ameblo.jp/takatoro/entry-12882546980.html
https://ameblo.jp/orange-nabi/entry-12956733136.html
https://note.com/kankoku_mania/n/n38a0c3769500
"""
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

import counter_screens as c


_ROWS = (('AF', 'CI', 'CX', 'JL'), ('GK', 'KL', 'LH', 'NH'), ('OZ', 'SQ', '5J'))
_INK = '#141E32'


def carrier_tile(code,blue=False):
    """Undistorted artwork for the two common-use passenger terminals."""
    bg = {'CI':'#152871', 'SQ':'#082254'}.get(code, '#FFFFFF')
    tile = Image.new('RGB',(440,136),bg)
    if code=='CI':
        c.fit(tile,c.logo('CI',bg,True),(22,12,419,100))
        tile.paste('#0F2157',(0,104,440,136))
        c.text(tile,(220,120),'SKYTEAM ALLIANCE MEMBER',15,c.WHITE,c.BOOK,350)
    elif code=='JL':
        c.fit(tile,c.mark('JL-symbol',bg),(10,14,116,122))
        letters=c.mark('JL-type',bg)
        # The 130-unit original has a gap from 51.7 to 54.2.
        # The two baselines on the touchscreen share one scale.
        split=round(letters.width*53/130)
        scale=231/(letters.width*75.8/130)
        for u,v,y in ((0,split,26),(split,letters.width,77)):
            piece=letters.crop((u,0,v,letters.height))
            bounds=ImageChops.difference(piece,Image.new('RGB',piece.size,bg)).getbbox()
            piece=piece.crop(bounds)
            size=tuple(round(d*scale) for d in piece.size)
            tile.paste(piece.resize(size,c.RESAMPLE),(120,y))
        c.fit(tile,c.mark('oneworld',bg),(367,40,426,99))
    elif code in ('AF','KL'):
        if code=='AF': box,ball=(14,26,354,110),(360,36,423,99)
        else:box,ball=(82,8,261,126),(281,48,359,126)
        c.fit(tile,c.mark(code,bg),box)
        c.fit(tile,c.mark('SkyTeam',bg),ball)
    elif code=='OZ':
        c.fit(tile,c.mark(code,bg),(29,15,414,65))
        tile.paste('#656775',(25,72,415,74))
        c.fit(tile,c.mark('Star-member',bg),(32,81,408,122))
    elif code in ('SQ','LH') or (code=='NH' and blue):
        c.fit(tile,c.mark(code,bg,code=='SQ'),(18 if code!='NH' else 70,8,
                                                422 if code!='NH' else 370,102))
        c._star_band(tile,111,158)
    elif code in ('NH','GK','JX','CX','KE','5J'):
        margin={'NH':70,'GK':36,'JX':23,'CX':29,'KE':22,'5J':10}[code]
        c.fit(tile,c.mark(code,bg),(margin,9,440-margin,127))
    else:raise ValueError(('No kiosk artwork',code))
    return tile


def _airport_mark(im):
    # Two mattes retain the smooth white edge of the ribbon on the gradient.
    black = c.kix_lockup('#000000', True)
    white = c.kix_lockup('#FFFFFF', True)
    alpha = ImageChops.invert(ImageChops.subtract(white, black).getchannel('G'))
    halo = alpha.crop((0, 0, 410, 380)).resize((140, 128), c.RESAMPLE)
    halo = ImageOps.expand(halo, 8).filter(ImageFilter.MaxFilter(9))
    im.paste(c.WHITE, (218, 376, 257, 412), halo.resize((39, 36), c.RESAMPLE))
    rect = (220, 378, 380, 410)
    base = im.crop(rect)
    base.paste('black', (0, 0, 160, 32), alpha.resize(base.size, c.RESAMPLE))
    im.paste(ImageChops.add(base, black.resize(base.size, c.RESAMPLE)), rect)


def kiosk():
    """Passenger selection on the 493 × 352 mm freestanding console."""
    # Slight diagonal falloff across the blue field. The real glass layer
    # supplies the terminal reflections, including the bright roof trusses.
    ramp = Image.new('RGB', (2, 5))
    ramp.putdata([(13, 23, 51), (12, 18, 42), (21, 36, 75), (16, 25, 58),
                  (34, 62, 125), (21, 40, 94), (44, 105, 183), (27, 74, 162),
                  (51, 137, 209), (37, 103, 193)])
    im = ramp.resize((600, 428), Image.Resampling.BICUBIC)
    mask = Image.new('L', (440, 136))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 439, 135), radius=10, fill=255)
    mask = mask.resize((110, 34), c.RESAMPLE)
    for row, codes in enumerate(_ROWS):
        for col, code in enumerate(codes):
            im.paste(carrier_tile(code).resize((110, 34), c.RESAMPLE), (38+138*col, 34+49*row), mask)
    _airport_mark(im)
    return im


_BLUE_ROWS=(('AF','CI','CX','JL'),('GK','JX','KE','KL'),('LH','NH','OZ','SQ'),('5J',))


def blue_kiosk():
    """Two A-island units. The 13-button layout differs from D's white units.
    https://flight-report.com/en/report/76737/air-france-af291-osaka-kix-paris-cdg/
    https://ameblo.jp/sunsu9r/entry-12872851583.html
    """
    w,h=800,640
    ramp=Image.new('RGB',(2,6))
    ramp.putdata([(15,29,83),(21,32,83),(38,63,161),(45,64,169),(44,83,190),(37,72,184),
                  (48,96,200),(35,83,187),(89,161,229),(86,151,220),(190,223,245),(188,223,236)])
    im=ramp.resize((w,h),Image.Resampling.BICUBIC)
    # Stationary airfield backdrop along the lower tenth, behind the menu.
    # Layered terminal roof, parked tails and a strip of runway verge.
    d=ImageDraw.Draw(im)
    d.polygon([(0,578),(89,569),(123,574),(156,571),(223,579),(329,572),
               (438,575),(588,569),(717,578),(799,576),(799,610),(0,610)],'#79A0CE')
    d.rectangle((0,589,799,639),'#91AF54')
    d.rectangle((0,603,799,607),'#B2B5A6')
    d.rectangle((0,613,799,639),'#526F33')
    for x in range(0,w,24):
        d.arc((x-6,581,x+29,594),180,351,'#EDF1F4',3)
        d.line((x,586,x+22,586),'#455E80',2)
    for x in (84,220,344,479,526,694,780):
        d.polygon(((x,587),(x-9,572),(x-4,572),(x+9,587)),'#365498')
        d.line((x-5,589,x+36,588),'#F7F8FA',4)
    # The photographed console has a small aircraft viewed from below
    # to the left of the airport lockup. The diagonal roof on the glass
    # is a reflection and belongs to the renderer, not the wallpaper.
    plane=Image.new('RGBA',(264,264))
    g=ImageDraw.Draw(plane)
    for sign in (-1,1):
        g.polygon([(130,99),(132+sign*32,109),(132+sign*115,171),
                   (132+sign*114,181),(132+sign*64,163),(132+sign*10,143)],'#D2DCEB')
        g.polygon([(131,129),(132+sign*114,181),(132+sign*34,157)],'#819EBF')
        u=132+sign*46
        g.rounded_rectangle((u-10,101,u+10,139),radius=7,fill='#91AACA')
        g.ellipse((u-10,102,u+10,110),'#293D66')
        g.polygon([(132,213),(132+sign*43,238),(132+sign*43,246),(132,234)],'#BCD5ED')
    g.rounded_rectangle((121,19,143,220),radius=11,fill='#E4EDF8')
    g.polygon(((121,177),(132,250),(143,177)),'#AFCAE7')
    g.polygon(((129,32),(134,27),(138,65),(139,177),(132,226)),'#6385AF')
    plane=plane.rotate(76,Image.Resampling.BICUBIC).resize((79,79),c.RESAMPLE)
    im.paste(plane,(151,51),plane)
    # The logo is displayed on an unbroken blue field.
    a,b=c.kix_lockup('#000000',True),c.kix_lockup('#FFFFFF',True)
    m=ImageChops.invert(ImageChops.subtract(b,a).getchannel('G'))
    r=(423,29,761,96)
    surface=im.crop(r)
    surface.paste('black',(0,0,*surface.size),m.resize(surface.size,c.RESAMPLE))
    im.paste(ImageChops.add(surface,a.resize(surface.size,c.RESAMPLE)),r)
    mask=Image.new('L',(656,232))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,655,231),radius=14,fill=255)
    mask=mask.resize((164,58),c.RESAMPLE)
    for row,codes in enumerate(_BLUE_ROWS):
        for col,code in enumerate(codes):
            art=carrier_tile(code,True)
            # Extend the two edge rows to cover the taller LCD button.
            # A white surround here would float the dark footer in mid-air.
            pad=ImageOps.expand(art,(0,10))
            pad.paste(art.getpixel((0,0)),(0,0,440,10))
            pad.paste(art.getpixel((0,135)),(0,146,440,156))
            tile=pad.resize((164,58),c.RESAMPLE)
            im.paste(tile,((26,214,402,595)[col],(193,284,374,466)[row]),mask)
    return im


def blue_graphics():
    # Cabinet films and monitor imagery must never share an emissive material.
    label=Image.new('RGB',(436,100),'#C74B76')
    c.text(label,(218,50),'Check-in',83)
    crest=Image.new('RGB',(704,160),'#23629A')
    c.fit(crest,c.kix_lockup('#23629A',True),(10,0,694,160))
    spine=Image.new('RGB',(124,840),'#162338')
    d=ImageDraw.Draw(spine)
    d.rounded_rectangle((32,18,92,62),5,outline=c.WHITE,width=6)
    d.line((60,62,60,78),c.WHITE,6)
    d.line((36,78,84,78),c.WHITE,5)
    strip=Image.new('RGB',(714,124),'#162338')
    c.text(strip,(280,62),'Self Check-in',78,c.WHITE,c.BOLD,512)
    spine.paste(strip.transpose(Image.Transpose.ROTATE_270),(0,104))
    # A legend printed on the scanner deck. The lower line is the
    # pictogram for a boarding pass, with no encoded value or quiet zone.
    card=Image.new('RGB',(312,152),'#23629A')
    c.text(card,(156,42),'BAR CODE',55,c.WHITE,c.BOOK,291)
    d=ImageDraw.Draw(card)
    x=12
    for i in range(38):
        n=(3,5,2,6,3,4,6)[i%7]
        d.rectangle((x,83,x+n,138 if i%4 else 145),c.WHITE)
        x+=n+4
    return dict(kiosk_blue=blue_kiosk(),kiosk_label=label,kiosk_crest=crest,
                kiosk_spine=spine,kiosk_reader=card)


def _scan_guide(d):
    # The printed pass and mobile pass are schematic examples on the LCD.
    # The small blocks reproduce an icon only, with no encoded content.
    ink = '#1D2836'
    paper = '#F8FAFC'
    d.polygon(((375, 462), (397, 439), (397, 847), (365, 820)), '#424A52')
    d.rounded_rectangle((418, 434, 706, 861), 24, '#202730')
    d.rounded_rectangle((442, 475, 683, 641), 6, paper)
    for i, length in enumerate((179, 73, 129, 36)):
        y = 510+i*29
        d.line((467, y, 467+length, y), ink, 7)
    d.rectangle((451, 656, 528, 664), '#AED972')
    d.rectangle((441, 686, 557, 751), '#121B24')
    d.rectangle((463, 706, 531, 731), '#AE433C')
    for y in range(702, 744, 13):
        for x in range(614, 673, 13):
            d.rectangle((x, y, x+8, y+8), '#D9DBDA')
    d.rectangle((618, 697, 674, 705), paper)
    d.line((800, 654, 727, 654), '#AC4F32', 6)
    d.polygon(((716, 654), (737, 643), (737, 665)), '#AC4F32')
    d.rounded_rectangle((821, 548, 1194, 764), 14, paper, ink, 6)
    for i, thick in enumerate((6, 8, 6, 12, 6, 10, 6, 9, 6)):
        d.line((853, 575+20*i, 917, 575+20*i), ink, thick)
    d.rectangle((800, 528, 944, 783), outline='#965137', width=5)
    for i, x in enumerate((1054, 984, 984)):
        d.line((x, 577+i*25, 1096, 577+i*25), ink, 8)
    d.line((944, 661, 1114, 661), ink, 5)
    d.polygon(((969, 721), (984, 717), (997, 691), (1003, 691), (999, 716),
               (1019, 716), (1026, 706), (1031, 706), (1028, 721), (1031, 736),
               (1026, 736), (1019, 726), (999, 726), (1003, 751), (997, 751),
               (984, 725)), ink)
    d.line((1077, 696, 1077, 742), ink, 7)
    d.rounded_rectangle((1115, 474, 1333, 840), 13, paper, ink, 7)
    d.rounded_rectangle((1175, 475, 1273, 494), 5, ink)
    d.ellipse((1210, 801, 1237, 828), ink)
    d.rectangle((1137, 570, 1311, 744), outline=ink, width=4)
    for x, y in ((1152, 585), (1236, 585), (1152, 669)):
        d.rectangle((x, y, x+57, y+57), outline=ink, width=9)
        d.rectangle((x+19, y+19, x+38, y+38), ink)
    for j, row in enumerate(('10110', '00101', '11001', '01110', '10011')):
        for i, pixel in enumerate(row):
            if pixel == '1':
                x, y = 1227+i*14, 658+j*14
                d.rectangle((x, y, x+13, y+13), ink)
    d.line((1152, 655, 1185, 655, 1185, 649, 1217, 649, 1217, 615), ink, 7)


def bagui():
    """Initial boarding-pass prompt on the 323 × 229 mm bag-drop reader."""
    im = Image.new('RGB', (1696, 1200), '#E4EBF2')
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 1695, 144), c.WHITE)
    d.line((0, 145, 1695, 145), '#99AAB9', 4)
    c.fit(im, c.kix(), (44, 31, 284, 112))
    # The timestamp follows the terminal's offline snapshot, never the host.
    d.ellipse((1158, 57, 1184, 83), outline=_INK, width=3)
    d.line((1171, 61, 1171, 70, 1177, 74), _INK, 3)
    c.text(im, (1233, 70), c.fb.DATA['asOf'], 30, _INK)
    for x, w in ((1304, 194), (1508, 145)):
        d.rectangle((x, 22, x+w, 119), outline='#697C8C', width=4)
    d.ellipse((1329, 57, 1356, 84), outline=_INK, width=3)
    d.ellipse((1337, 57, 1348, 84), outline=_INK, width=2)
    d.line((1329, 70, 1356, 70), _INK, 3)
    c.text(im, (1418, 70), '日本語', 30, _INK, c.JP)
    d.ellipse((1525, 57, 1552, 84), outline=_INK, width=3)
    d.line((1533, 65, 1544, 76), _INK, 3)
    d.line((1533, 76, 1544, 65), _INK, 3)
    c.text(im, (1598, 71), '中断する', 20, _INK, c.JP)
    c.text(im, (848, 223), '搭乗券をスキャンして手荷物をお預けください',
           82, _INK, c.JP, 1584)
    _scan_guide(d)
    c.text(im, (848, 988), '自動チェックイン機でチェックインはお済みですか？',
           33, '#34485A', c.JP)
    d.rectangle((0, 1041, 1695, 1199), c.WHITE)
    d.line((0, 1040, 1695, 1040), '#CCD4DE', 3)
    d.rectangle((724, 1069, 972, 1172), outline='#768696', width=4)
    d.rounded_rectangle((740, 1105, 769, 1134), 4, outline=_INK, width=3)
    d.arc((744, 1110, 765, 1131), 207, 333, _INK, 3)
    d.line((755, 1122, 759, 1113), _INK, 3)
    c.text(im, (832, 1120), '正味重量', 27, _INK, c.JP)
    c.text(im, (923, 1120), '0.0kg', 28, _INK)
    return im.resize((424, 300), c.RESAMPLE)
