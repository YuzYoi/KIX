"""Original, small-format graphics for Premium, T1 airside.

The directories, opening time, sign location and room identities follow
https://www.kansai-airport.or.jp/en/service/business/kixlounge and the
photographs of the installed guide and fittings at
https://rtwtabizuki.com/airportlounge/33077/ (IMG_5616-30, -60, -76)
https://milelion.com/2026/05/27/kix-lounge-premium-review-surprisingly-good-for-a-common-lounge/
The directory is a schematic, with the model's fitted circulation. The LCD
uses the project's dated departures ledger. No name, credential, barcode,
admission rule or inferred gate is put on the printed cards.
"""
from PIL import Image, ImageDraw
from immigration_signs import JP, EN, fit
from flightboards import DATA, DEPS, JAPAN, REGULAR, DIGITS, STATUS, put

INK = '#372a24'
STONE = '#d6c8b3'
CREAM = '#f4eddd'


def _lcd():
    im = Image.new('RGB', (512, 288), '#111720')
    d = ImageDraw.Draw(im)
    put(d, 9, 14, 88, '国際線出発', 15, '#f5f4ec', JAPAN)
    put(d, 100, 14, 225, 'International Departures', 14)
    put(d, 354, 14, 150, DATA['asOf'] + '   JST', 15, '#ffe781', DIGITS, 'right')
    d.rectangle((0, 28, 511, 44), '#394854')
    for x, w, s in ((8, 57, '時刻'), (76, 119, '行先   Destination'), (250, 74, '便名'),
                     (335, 55, '搭乗口'), (405, 103, '備考   Status')):
        put(d, x, 36, w, s, 11, '#d8e6ef', JAPAN)
    # The photographed screens are landscape with a highlighted gate column.
    for j, row in enumerate([r for r in DEPS if r['status'] != 'closed'][:12]):
        y = 45 + j*20
        d.rectangle((0, y, 511, y+18), '#244675' if not j%2 else '#132238')
        d.rectangle((335, y, 371, y+18), '#f1df57')
        put(d, 8, y+9, 58, row['scheduled'], 16, '#bddeff', DIGITS)
        ja, en, _ = DATA['airports'][row['airport']]
        put(d, 76, y+9, 77, ja, 13, '#f1f4fa', JAPAN)
        put(d, 158, y+9, 85, en, 12, '#c0d7eb', REGULAR)
        put(d, 250, y+9, 77, row['flight'], 14)
        if row['gate'] is not None:
            put(d, 335, y+9, 36, str(row['gate']), 16, '#0b1c2f', DIGITS, 'center')
        _, status, color = STATUS[row['status']]
        put(d, 405, y+9, 103, status, 13, color)
    return im


def _directory():
    im = Image.new('RGB', (568, 244), CREAM)
    d = ImageDraw.Draw(im)
    def path(*pts):
        d.line(pts, INK, 2)
    path((34,133),(23,133),(23,19),(552,19),(552,65),(538,65),
         (538,144),(548,144),(548,169),(445,169),(445,221),
         (164,221),(164,195),(32,195),(32,164))
    path((39,62),(176,62))
    path((97,19),(97,62))
    path((198,19),(198,62))
    path((443,19),(443,62))
    path((466,62),(538,62))
    path((32,164),(124,164),(124,83),(89,83),(89,96),(124,96))
    path((124,146),(157,146),(157,83),(141,83))
    path((125,118),(156,118))
    path((157,144),(157,182),(112,182))
    path((199,182),(214,182),(214,169),(161,169))
    path((175,169),(175,83),(209,83),(209,169),(286,169),(286,220))
    path((175,116),(209,116))
    path((175,139),(209,139))
    path((164,195),(164,182),(184,182))
    path((238,182),(238,220))
    path((427,218),(427,170))
    d.rectangle((94,111,105,154), '#c3b397')
    d.line(((294,168),(294,210),(418,210),(418,168)), '#cfbfa6', 12)
    d.rectangle((332,176,374,185), '#cfbfa6')
    d.rectangle((526,67,537,142), '#cfbfa6')
    # Rows 0...15 hold the movable index. The three lecterns share all the
    # other artwork, including the locator key beside the lower outline.
    for u,v in ((9,3),(468,208)):
        d.polygon(((u,v),(u-5,v+9),(u+5,v+9)), '#a33725')
    put(d,478,213,73,'現在位置',11,'#a33725',JP,'left')
    d.polygon(((6,146),(22,146),(18,141),(32,150),(18,157),(22,152),(6,152)), INK)
    for x, y, w, t in ((43,125,46,'Reception'),(2,134,21,'Entry'),
                       (126,96,29,'Cloak'),(126,128,29,'Smoking'),
                       (106,36,83,'The Oasis'),(259,36,106,'The Terrace'),
                       (457,36,73,'The Nest'),(300,112,97,'The Dining'),
                       (468,98,52,'The Bar'),(172,196,59,'Shower'),
                       (80,174,31,'WC'),(244,190,32,'WC')):
        size = 12 if w>64 else 9
        put(d, x, y+size/2, w, t, size, INK, EN, 'center')
    for x,y in ((125,27),(290,27),(471,27)):
        d.ellipse((x,y,x+4,y+4), INK)
        path((x+7,y),(x+7,y+7),(x-1,y+7))
    # Use the same door pictograms at plan scale. Keep the wheelchair WC
    # and the two phone rooms on opposite ends of the service wall.
    rooms=_rooms()
    for i,x,y in ((0,192,154),(1,192,128),(9,191,99),(3,544,49)):
        u,v=(i%5)*112,(i//5)*84
        icon=rooms.crop((u+27,v+6,u+85,v+56)).resize((19,16),Image.Resampling.LANCZOS)
        # Contrast mask removes the plaque colour from the white guide.
        mask=icon.convert('L').point(lambda p:max(0,min(255,(193-p)*1.69)))
        im.paste(INK,(x-9,y-8,x+10,y+8),mask)
    path((535,29),(535,55),(552,55))
    d.arc((134,86,145,97),180,360,INK,2)
    d.rectangle((134,90,145,95),INK)
    d.rectangle((135,123,144,125),INK)
    path((144,122),(143,119))
    for u,v in ((347,102),(357,201)):
        d.pieslice((u-6,v-6,u+6,v+5),0,180,INK)
        d.rectangle((u-5,v+6,u+5,v+7),INK)
        d.rectangle((u+13,v,u+21,v+6),INK)
        d.arc((u+20,v,u+24,v+5),-90,90,INK,2)
    return im


def _rooms():
    """Door signs, 5 by 2. The figures and labels form one plaque per room."""
    im = Image.new('RGB', (560, 168), STONE)
    d = ImageDraw.Draw(im)
    labels = ('Telephone Booth','Nursery','Smoking','Massage Chair','Restrooms',
              'Shower  1','Shower  2','Men','Women','Accessible')
    for i, label in enumerate(labels):
        x, y = (i%5)*112, (i//5)*84
        def line(*coords, w=4):
            d.line([(x+a,y+b) for a,b in coords], INK, w, joint='curve')
        def rect(a,b,c,e,col=INK): d.rectangle((x+a,y+b,x+c,y+e),col)
        def dot(a,b,r): d.ellipse((x+a-r,y+b-r,x+a+r,y+b+r), INK)
        if i==0:
            d.rounded_rectangle((x+44,y+9,x+67,y+50),radius=3,fill=INK)
            rect(47,14,64,43,STONE)
            rect(54,46,57,48,STONE)
        elif i==1:
            dot(56,15,5)
            rect(49,20,63,23)
            d.rounded_rectangle((x+45,y+25,x+67,y+51),4,INK)
            for j in range(4):rect(47,29+j*5,54,29+j*5,STONE)
        elif i==2:
            rect(36,37,64,43)
            rect(68,37,72,43)
            line((69,32),(69,25),(62,19),(62,13),w=2)
            line((74,32),(74,23),(67,16),(67,10),w=2)
        elif i==3:
            line((35,48),(46,37),(58,48),(77,25),w=5)
            line((36,37),(45,28),(56,37),(64,26),w=6)
            dot(68,18,5)
        elif i in (5,6):
            line((46,16),(53,13),(61,15),(66,22),(66,48))
            line((42,17),(51,25),w=6)
            for j in range(3):
                line((38+j*4,23+j*3),(32+j*4,31+j*3),w=2)
            fit(im,(74+x,y+23,86+x,y+47),str(i-4),EN,INK)
        elif i==9:
            dot(51,13,5)
            line((51,20),(53,34),(66,34),(72,47),(77,46))
            line((54,26),(65,26))
            d.arc((x+35,y+27,x+60,y+52),10,266,INK,4)
        else:
            for u,skirt in ([(43,False),(69,True)] if i==4 else [(56,i==8)]):
                dot(u,15,5)
                rect(u-5,22,u+5,36)
                line((u-10,36),(u-7,23),(u+7,23),(u+10,36))
                if skirt:d.polygon(((x+u-6,y+27),(x+u+6,y+27),(x+u+10,y+40),(x+u-10,y+40)),INK)
                for s in (-4,4):line((u+s,36),(u+s,49),w=5)
        put(d,x+5,y+65,102,label,12,INK,EN,'center')
    return im


def _cards():
    # Folding table tent, massage direction, hours, bar list. Time from KIX.
    im = Image.new('RGB',(384,160),CREAM)
    d = ImageDraw.Draw(im)
    for r in (10,18,26): d.arc((48-r,42-r,48+r,42+r),224,316,INK,4)
    d.ellipse((44,38,51,45), INK)
    put(d,4,57,88,'Free Wi-Fi',12,INK,EN,'center')
    d.ellipse((124,15,163,54),outline=INK,width=3)
    d.line((130,21,157,48),INK,3)
    d.rectangle((132,34,150,38),fill=INK)
    d.rectangle((153,34,155,38),fill=INK)
    put(d,100,65,88,'No Smoking',11,INK,EN,'center')
    fit(im,(207,10,369,26),'営業時間のお知らせ',JP,INK)
    put(d,200,37,176,'Opening Hours',12,INK,REGULAR,'center')
    put(d,200,57,176,'6:30  ～  0:30',19,INK,JP,'center')
    d.rectangle((65,88,126,126),INK)
    d.line(((77,117),(84,110),(95,118),(113,101)),CREAM,4,joint='curve')
    d.ellipse((101,92,108,99),CREAM)
    fit(im,(14,131,178,140),'マッサージチェアは奥にあります',JP,INK)
    put(d,7,148,178,'The massage chair is available inside.',9,INK,REGULAR,'center')
    d.rectangle((192,80,383,159),'#35292a')
    for j, desc in enumerate(('Cocktails','Champagne')):
        x=192+96*j
        put(d,x+7,97,82,desc,11,CREAM,REGULAR,'center')
        d.line((x+14,106,x+82,106),'#c3a27e',1)
        for k in range(5):
            for a,b in ((14,64-k%3*6),(73,82)):
                d.line((x+a,113+8*k,x+b,113+8*k),'#ad947b',1)
    return im


def _mosaic():
    # Glazed mosaic behind the buffet. Deliberately periodic for long runs.
    im=Image.new('RGB',(768,576),'#d9c5ac')
    d=ImageDraw.Draw(im)
    colors=('#795447','#7d594c','#865f4f','#906956','#9a7960','#a58468','#93664c')
    for j in range(72):
        for i in range(24):
            m=(i*173+j*97+i*j*13)%103
            x,y=i*32,j*8
            d.rectangle((x+1,y+1,x+31,y+7),colors[m%7])
            d.line((x+2,y+1,x+30,y+1),'#b79572' if m%4 else '#d3b68e')
    return im.resize((192,144),Image.Resampling.LANCZOS)


def signs():
    return {'lounge_lcd_prem_dep':_lcd(),
            'lounge_print_prem_directory':_directory(),
            'lounge_panel_prem_rooms':_rooms(),
            'lounge_print_prem_cards':_cards(),
            'lounge_panel_prem_mosaic':_mosaic()}
