"""T1 service signs, August 2026. Original drawings at final atlas scale.

Photo references (layouts/wording, not embedded art)
https://invest.kenchiqoo.net/?p=2601  IMG_8016–18/20, mint & yellow wayfinding
https://saitoshika-west.com/blog-entry-6607.html  IMG_0846, dark side panels
https://locally.matcha-jp.com/jp/20690  191577, black nursery jamb
https://ikoudesign.com/ja/blog/20250826  KIX all-gender, men's/women's blades
https://www.kansai-airport.or.jp/service/other/prayer-room  kneeling figure
https://www.kansai-airport.or.jp/spot/waitingroom/13246  booking conditions
https://fooddiversity.today/en/article_1412.html  public map, June 2025.
https://nicklee.tw/754/kansai-airport/  figure 6 and photo 3-1, directory
The door notice, translations, dimensions and directions around each landing
are reconstructions. The route arrows match the geometry we actually expose.
"""
from PIL import Image, ImageDraw
from arcade_signs import COAL, MINT, amenity
from canyon_signs import JA, FONT, ZH, KO, WHITE, font, legend, symbol, exit_panel

YELLOW = '#F1F35C'
ROSE = '#FC9EAC'
BLUE = '#92C7E1'
LANCZOS = Image.Resampling.LANCZOS


def _icon(key, ink=COAL, base=MINT):
    if key == 'access':
        return amenity(key)
    im = Image.new('RGB', (180,180), base)
    d = ImageDraw.Draw(im)
    if key == 'prayer':
        d.ellipse((87,26,113,52),ink)
        d.polygon([(77,50),(89,55),(97,65),(99,78),(91,110),(118,128),
                   (122,135),(118,146),(110,150),(50,150),(58,137),(95,135),
                   (60,124),(56,115)],ink)
    elif key == 'family':
        # Bottle and adult bending over the changing table.
        d.rounded_rectangle((20,44,45,90),5,outline=ink,width=5)
        d.line((25,43,30,35,30,26,35,26,35,35,40,43),ink,4)
        for y in (56,65,74):
            d.line((24,y,34,y),ink,3)
        d.ellipse((94,26,115,47),ink)
        d.polygon([(116,44),(127,48),(151,83),(143,157),(131,157),
                   (131,92),(109,79)],ink)
        d.line([(116,52),(111,81),(93,88)],ink,12,'curve')
        d.rectangle((60,122,115,131),ink)
        d.ellipse((63,103,78,118),ink)
        d.line([(82,112),(95,112),(106,98),(96,94)],ink,10,'curve')
    elif key in ('women','men'):
        d.ellipse((74,13,106,45),ink)
        if key == 'women':
            d.polygon([(42,105),(54,58),(62,53),(76,50),(103,50),(117,53),
                       (125,58),(138,105),(126,105),(113,69),(106,86),
                       (119,117),(99,117),(98,164),(82,164),(81,117),
                       (61,117),(74,86),(67,69),(54,105)],ink)
        else:
            d.rounded_rectangle((51,51,129,111),radius=8,fill=ink)
            for mid in (65,115):
                d.rectangle((mid-2,67,mid+2,112),base)
            d.rectangle((68,104,112,164),ink)
            d.rectangle((88,103,92,164),base)
    elif key == 'lift':
        symbol(im,0,0,180,'lift',base,ink)
    else:
        raise ValueError(key)
    return im


def _panel(key):
    words = {
        'family': ('ベビールーム','Nursing room'),
        'access': ('オールジェンダー','All Gender'),
        'women': ('女性用','Women'),
        'men': ('男性用','Men'),
        'prayer': ('祈祷室','Prayer Room','祈祷室','기도실'),
        'lift': ('エレベーター','Elevator','电梯','엘리베이터')
    }[key]
    im = Image.new('RGB',(240,264),COAL)
    d = ImageDraw.Draw(im)
    ink = MINT if len(words)>2 else WHITE
    size = 114 if len(words)>2 else 140
    icon = _icon(key) if ink == MINT else _icon(key,ink,COAL)
    if key == 'access':
        # White accessibility glyph with the paired figures from the WC sign.
        mask = amenity('access').convert('L').point(lambda x: 255 if x<96 else 0)
        icon = Image.new('RGB',(180,180),COAL)
        icon.paste(WHITE,(0,0,180,180),mask)
        for i,k in enumerate(('women','men')):
            icon.paste(_icon(k,WHITE,COAL).resize((37,55),LANCZOS),(100+i*38,15))
    if key == 'family':
        ImageDraw.Draw(icon).rounded_rectangle((1,1,178,178),radius=13,outline=ink,width=3)
    im.paste(icon.resize((size,size),LANCZOS),((240-size)//2,8))
    for j,(s,face) in enumerate(zip(words,(JA,FONT,ZH,KO))):
        y = size+16+j*(31 if len(words)>2 else 41)
        legend(d,(6,y,234,y+(28 if len(words)>2 else 35)),s,
               (31,24,22,22)[j],ink,face,'center')
    return im


def _flag(key):
    im = Image.new('RGB',(135,128),COAL)
    im.paste(_icon(key).resize((95,95),LANCZOS),(20,16))
    return im


def _prayer_door(women):
    # The approved photograph has a coloured glyph on the plain door,
    # black right-aligned Japanese / English / Chinese / Korean beneath.
    paper = '#ECECE8'
    im = Image.new('RGB',(316,316),paper)
    left = 0 if women else 52
    im.paste(_icon('prayer',COAL,ROSE if women else BLUE).resize((139,139),LANCZOS),(left+115,7))
    d = ImageDraw.Draw(im)
    words = (('女性用祈祷室',"Women's Prayer Room",'女士祈祷室','여자 기도실') if women else
             ('男性用祈祷室',"Men’s Prayer Room",'男士祈祷室','남자 기도실'))
    for txt,y,size,face in zip(words,(171,215,255,289),(38,24,24,24),(JA,FONT,ZH,KO)):
        while d.textlength(txt,font=font(face,size))>247:
            size -= 1
        d.text((left+254,y),txt,anchor='rm',font=font(face,size),fill=COAL)
    # The airport's picture shows a left arrow above PULL on the women's
    # door. The opposing leaf uses the mirrored slide in this fitted layout.
    x,s = (295,-1) if women else (21,1)
    d.line((x-15,271,x+15,271),COAL,3)
    d.line([(x,261),(x+s*15,271),(x,281)],COAL,3,'curve')
    legend(d,(x-20,286,x+20,302),'PULL',14,COAL,FONT,'center')
    return im


def _nursing():
    im = Image.new('RGB',(232,256),'#393736')
    d = ImageDraw.Draw(im)
    d.ellipse((80,9,113,42),WHITE)
    d.ellipse((120,50,144,74),ROSE)
    d.polygon([(75,53),(84,48),(97,49),(107,63),(105,78),(136,86),
               (153,82),(151,93),(129,101),(91,93),(81,107),(65,107)],WHITE)
    d.line((111,73,121,78,130,74),ROSE,7)
    for txt,y,h,face,c in (('授乳室',112,35,JA,WHITE),('Breastfeeding Room',153,22,FONT,WHITE),
                           ('女性専用',186,24,JA,ROSE),('Women only',219,21,FONT,ROSE)):
        legend(d,(5,y,227,y+h),txt,h,c,face,'center')
    return im


def _notice():
    im = Image.new('RGB',(162,228),'#F8F7F1')
    d = ImageDraw.Draw(im)
    green = '#215B54'
    d.rectangle((9,12,152,42),green)
    for txt,y,h,face,c in (('特別待合室',16,21,JA,WHITE),('Paid Waiting Room',51,18,FONT,COAL),
                           ('予約制',91,33,JA,green),('Reservation required',135,16,FONT,COAL),
                           ('法人のお客様',173,17,JA,COAL),('Corporate bookings',196,14,FONT,COAL)):
        legend(d,(6,y,156,y+h),txt,h,c,face,'center')
    d.line((14,162,148,162),green,1)
    return im


def _smoking():
    paper = '#F6F5EF'
    im = Image.new('RGB',(162,228),paper)
    d = ImageDraw.Draw(im)
    im.paste(amenity('smoke').resize((82,82),LANCZOS),(40,15))
    legend(d,(8,108,154,137),'喫煙室',26,COAL,JA,'center')
    legend(d,(8,141,154,164),'Smoking Room',18,COAL,FONT,'center')
    d.line((8,176,154,176),'#8B3831',2)
    legend(d,(6,186,156,211),'20歳未満立入禁止',16,'#8B3831',JA,'center')
    return im


def _landing(first, second):
    """Two directions on one continuous dark face, as in IMG_8018."""
    im = Image.new('RGB',(984,100),COAL)
    d = ImageDraw.Draw(im)
    d.line((491,16,491,84),'#D8D5AA',2)
    for i,(level,arrow) in enumerate((first,second)):
        x = 492*i
        ja,en,zh,ko,pict = {
            4: ('国際線 出発','International Departures','国际出发','국제선 출발','departure'),
            3: ('特別待合室','Paid Waiting Rooms','特别候机室','특별 대합실','wait'),
            2: ('国内線 出発','Domestic Departures','国内出发','국내선 출발','departure'),
            0: ('鉄道','Railways','铁路','철도','rail'),
        }[level]
        ink = MINT if level == 3 else YELLOW
        symbol(im,x+8,14,72,arrow,ink,COAL)
        if pict == 'wait':
            im.paste(amenity('wait').resize((65,65),LANCZOS),(x+85,18))
        else:
            symbol(im,x+85,18,65,pict,ink,COAL)
        legend(d,(x+167,8,x+375,42),ja,32,ink,JA)
        legend(d,(x+167,44,x+389,70),en,22,ink)
        legend(d,(x+167,73,x+262,93),zh,17,ink,ZH)
        legend(d,(x+267,73,x+384,93),ko,17,ink,KO)
        legend(d,(x+395,13,x+478,87),f'{level or 2}F',65,ink,FONT,'center')
    return im


def _destination(level):
    im = Image.new('RGB',(160,62),COAL)
    ink = MINT if level == 3 else YELLOW
    symbol(im,11,9,44,'walk' if level==3 else 'departure',ink,COAL)
    legend(ImageDraw.Draw(im),(67,5,151,57),f'{level}F',54,ink,FONT,'center')
    return im


def _well_panel(public):
    """Printed cheeks of the open well, read looking towards the apron.
    The right-facing arrow leads south in this view. The destinations are
    the ones served by the reconstructed return around the well.
    """
    im = Image.new('RGB',(208,360),COAL)
    d = ImageDraw.Draw(im)
    if public:
        legend(d,(99,9,201,74),'3F',75,MINT,FONT,'center')
        for i,(key,ja,en) in enumerate((('wait','特別待合室','Paid Waiting Rooms'),
                                        ('prayer','祈祷室','Prayer Room'))):
            y = 86+i*62
            glyph = amenity('wait') if not i else _icon(key)
            im.paste(glyph.resize((43,43),LANCZOS),(51,y))
            legend(d,(103,y,200,y+22),ja,20,MINT,JA)
            legend(d,(103,y+25,200,y+43),en,15,MINT)
        symbol(im,3,116,42,'right',MINT,COAL)
        d.line((6,215,202,215),MINT,2)
        symbol(im,3,237,42,'left',MINT,COAL)
        for j,key in enumerate(('wc','family','smoke')):
            glyph = _icon(key) if key=='family' else amenity(key)
            im.paste(glyph.resize((46,46),LANCZOS),(51+j*52,236))
        legend(d,(50,296,205,321),'北側',22,MINT,JA)
        legend(d,(50,325,205,349),'North',18,MINT)
    else:
        d.line((6,178,202,178),YELLOW,2)
        for i,(level,arrow,ja,en,zh,ko) in enumerate((
                (4,'right','国際線 出発','International Departures','国际出发','국제선 출발'),
                (2,'left','国内線 出発','Domestic Departures','国内出发','국내선 출발'))):
            y = 12+i*180
            symbol(im,5,y+4,55,arrow,YELLOW,COAL)
            symbol(im,65,y+6,52,'departure',YELLOW,COAL)
            legend(d,(122,y,204,y+62),str(level)+'F',61,YELLOW,FONT,'center')
            legend(d,(9,y+68,201,y+103),ja,29,YELLOW,JA,'center')
            legend(d,(9,y+107,201,y+130),en,18,YELLOW,FONT,'center')
            legend(d,(9,y+134,94,y+155),zh,17,YELLOW,ZH,'center')
            legend(d,(96,y+134,201,y+155),ko,16,YELLOW,KO,'center')
    return im


def _directory():
    """South is up from the north face of the pillar. Schematize the
    public plan, keeping the photo's A–H reference marks and 2F/4F link.
    The old split prayer symbols are replaced by the shared entrance.
    """
    im = Image.new('RGB',(448,720),COAL)
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,447,77),MINT)
    d.ellipse((49,11,104,66),COAL)
    legend(d,(60,17,93,59),'i',45,MINT,FONT,'center')
    for pos,word,h,face in (((115,14,258,65),'ご案内',42,JA),
                            ((272,10,427,40),'Information',28,FONT),
                            ((273,44,324,65),'问询',19,ZH),
                            ((333,44,409,65),'안내',19,KO)):
        legend(d,pos,word,h,COAL,face)
    legend(d,(49,110,214,216),'3F',124,MINT)
    path = '#E3E3DC'
    d.polygon([(331,110),(350,110),(350,675),(331,675),(331,488),
               (300,488),(292,468),(292,448),(331,425)],path)
    for i,y in enumerate((623,568,528,411,380,247,212,161)):
        d.rectangle((350,y-5,365,y+5),path)
        legend(d,(370,y-11,395,y+11),chr(65+i),18,path)
    def glyph(k,x,y,size=26):
        art = _icon(k) if k in ('family','lift','prayer') else amenity(k)
        im.paste(art.resize((size,size),LANCZOS),(x,y))
    for key,y in (('wc',110),('prayer',178),('wc',544),('family',581),('smoke',618)):
        glyph(key,302,y)
    glyph('lift',273,110)
    glyph('lift',354,343)
    for n in range(1,4):
        y = 314-n*30
        d.rectangle((276,y,328,y+25),MINT)
        glyph('wait',277,y)
        legend(d,(303,y+1,328,y+24),str(n),23,COAL,FONT,'center')
    red = '#B84339'
    d.polygon([(208,321),(312,321),(341,332),(312,364),(208,364)],red)
    legend(d,(213,324,309,344),'現在地',17,WHITE,JA,'center')
    legend(d,(213,345,309,361),'You are here',15,WHITE,FONT,'center')
    d.rounded_rectangle((29,405,226,500),7,outline=YELLOW,width=2)
    d.line([(226,445),(290,454),(226,462)],YELLOW,2)
    for y,f,ja,en in ((413,4,'国際線 出発','International Departures'),
                      (458,2,'国内線 出発','Domestic Departures')):
        legend(d,(36,y,70,y+33),str(f)+'F',24,YELLOW)
        symbol(im,71,y+3,26,'departure',YELLOW,COAL)
        legend(d,(103,y,218,y+18),ja,17,YELLOW,JA)
        legend(d,(103,y+21,219,y+34),en,12,YELLOW)
    # Small black escalator glyph inside the widened turn.
    d.line([(298,465),(305,465),(318,450),(326,450)],COAL,4,'curve')
    d.ellipse((300,446,306,452),COAL)
    d.line((303,453,303,460),COAL,4)
    for i,(key,ja,en) in enumerate((('wait','特別待合室 1–3','Paid Waiting Rooms'),
                                    ('prayer','祈祷室','Prayer Room'),
                                    ('family','ベビールーム','Nursing Room'),
                                    ('wc','お手洗い','Toilets'),
                                    ('smoke','喫煙室','Smoking Room'))):
        y = 522+34*i
        d.rectangle((35,y,210,y+34),outline=MINT)
        glyph(key,39,y+3,28)
        legend(d,(76,y+2,203,y+17),ja,15,MINT,JA)
        legend(d,(76,y+19,203,y+32),en,13,MINT)
    return im


def _rack():
    """Red and white identification strip on the shallow metal rack."""
    im = Image.new('RGB',(206,70),'#F6F5EF')
    d = ImageDraw.Draw(im)
    red = '#A73732'
    d.rectangle((0,0,205,69),outline=red,width=2)
    d.rectangle((0,0,54,69),red)
    d.rounded_rectangle((22,21,36,57),4,WHITE)
    d.line([(13,14),(36,14),(26,19),(31,19)],WHITE,4)
    d.arc((10,17,38,47),173,270,WHITE,3)
    d.line((10,30,10,53),WHITE,3)
    legend(d,(59,5,202,37),'消 火 器',31,red,JA,'center')
    legend(d,(59,41,202,65),'FIRE EXTINGUISHER',15,red,FONT,'center')
    return im


def signs():
    from amenities_ciq_signs import signs as ciq
    art = {
        'panel_directory3':_directory(),
        'panel_departures':_well_panel(False),
        'panel_gallery':_well_panel(True),
        'print_extinguisher':_rack(),
        'lit_exit':exit_panel().crop((0,3,130,133)),
        'panel_nursing':_nursing(),
        'panel_prayer_women':_prayer_door(True),
        'panel_prayer_men':_prayer_door(False),
        'print_reservation':_notice(),
        'print_smoke':_smoking(),
        'way_four':_landing((4,'up'),(2,'left')),
        'way_two':_landing((2,'up'),(4,'right')),
        'way_back4':_landing((3,'right'),(2,'right')),
        'way_back2':_landing((4,'left'),(3,'left')),
        'way_three':_landing((3,'up'),(4,'up')),
        'way_ground':_landing((2,'right'),(0,'right')),
    }
    for name in ('family','women','access','men','prayer','lift'):
        art['panel_'+name] = _panel(name)
        art['lit_'+name] = _flag(name)
    for level in (2,3,4):
        art['way_to'+str(level)] = _destination(level)
    return {**{'service_'+k:v for k,v in art.items()}, **ciq()}
