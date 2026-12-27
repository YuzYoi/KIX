"""Wing satellite signs. Reuse the airport's actual duty-free identity and the
public prayer-room pictograms. Category panels are fitted to the product groups
listed for each outlet, not dated displays. The children's information below
is paraphrased from https://www.kansai-airport.or.jp/service/child/kidscorner
and the illustrated welcome board follows the gate 28 photograph (see wing_stops).
"""
from PIL import Image, ImageDraw
from canyon_signs import FONT, JA, JA_BOOK, ZH, KO, legend
from amenities_signs import _flag, _icon, COAL, ROSE, BLUE, MINT
from plaza_signs import identity

LANCZOS=Image.Resampling.LANCZOS
INK='#292F37'
IVORY='#F6F2E9'


def _blue_logo():
    from pathlib import Path
    import fitz
    # Same shop master as identity(), this time retaining the original blue
    # lettering against a pale aluminium backboard in the northern wing.
    source=Path(__file__).resolve().parents[2]/'Assets'/'Source'/'KIXDutyFree.svg'
    with fitz.open('svg',source.read_bytes()) as doc:
        pix=doc[0].get_pixmap(matrix=fitz.Matrix(3,3),alpha=True)
        ink=Image.frombytes('RGBa',(pix.width,pix.height),pix.samples).convert('RGBA')
    plate=Image.new('RGB',(348,78),'#D6D5CA')
    ink.thumbnail((334,72),LANCZOS)
    plate.paste(ink,((348-ink.width)//2,(78-ink.height)//2),ink)
    return plate


def _duty():
    # Raised luminous lettering on top of the ribbed band.
    im=Image.new('RGB',(625,60),'#C0C6BD')
    d=ImageDraw.Draw(im)
    legend(d,(1,7,624,59),'D U T Y   F R E E   S H O P',61,'#716E7A',FONT,'center')
    legend(d,(1,2,624,54),'D U T Y   F R E E   S H O P',61,'#FFFFFF',FONT,'center')
    return im


def _name(ja,en):
    im=Image.new('RGB',(358,80),INK)
    d=ImageDraw.Draw(im)
    legend(d,(7,8,351,40),en,34,IVORY,FONT,'center')
    legend(d,(7,48,351,71),ja,24,'#ECDBB7',JA_BOOK,'center')
    return im


def _prayer():
    im=Image.new('RGB',(751,126),COAL)
    im.paste(_icon('prayer').resize((107,107),LANCZOS),(10,9))
    d=ImageDraw.Draw(im)
    legend(d,(133,9,695,72),'祈祷室',62,MINT,JA)
    legend(d,(133,81,437,118),'Prayer Room',37,IVORY,FONT)
    d.rectangle((462,21,463,103),'#666A6D')
    legend(d,(499,21,739,57),'祈祷室',35,IVORY,ZH)
    legend(d,(499,68,739,106),'기도실',35,IVORY,KO)
    return im


def _door(women):
    paper='#ECECE8'
    im=Image.new('RGB',(224,289),paper)
    im.paste(_icon('prayer',COAL,ROSE if women else BLUE).resize((133,133),LANCZOS),(45,12))
    d=ImageDraw.Draw(im)
    lines=(('女性用祈祷室',"Women's Prayer Room",'女士祈祷室','여자 기도실') if women else
           ('男性用祈祷室',"Men’s Prayer Room",'男士祈祷室','남자 기도실'))
    for i,(txt,face) in enumerate(zip(lines,(JA,FONT,ZH,KO))):
        top=153+i*32
        legend(d,(6,top,218,top+28),txt,25,COAL,face,'center')
    return im


def _wash():
    im=Image.new('RGB',(276,96),IVORY)
    d=ImageDraw.Draw(im)
    d.line(((10,40),(40,40),(40,57)),INK,9,'curve')
    d.line(((25,39),(25,22)),INK,6)
    d.line(((15,20),(35,20)),INK,5)
    d.polygon(((40,62),(34,72),(46,72)),BLUE)
    d.ellipse((34,66,46,78),BLUE)
    legend(d,(62,8,267,49),'ウドゥー',34,INK,JA)
    legend(d,(62,52,267,89),'Ablution area',27,INK,FONT)
    return im


def _hello():
    im=Image.new('RGB',(540,376),'#F5F2E7')
    d=ImageDraw.Draw(im)
    # Pale urban blocks and streets slope behind the little flat aeroplanes.
    palette=['#E5E9E7','#D6E3E7','#D4E1E1','#DADFE0']
    for j in range(6):
        for i in range(10):
            x=i*62-j*21-16
            y=66*j
            if (i+3*j)%4:
                d.polygon([(x,y+3),(x+55,y+3),(x+36,y+61),(x-19,y+61)],
                          palette[(i//2+j*2)%4])
    shape=[(-51,0),(-46,-5),(-16,-7),(13,-36),(22,-36),(8,-7),(37,-5),
           (48,-17),(54,-17),(49,1),(54,17),(48,17),(37,5),(8,7),(22,36),
           (13,36),(-16,7),(-46,5)]
    for x,y,a,b,color in ((417,67,1,0,'#D54B41'),(91,60,-.76,.19,'#EBB02D'),
                            (75,214,0,-.87,'#3CABC0'),(490,319,-.71,.37,'#479770')):
        d.polygon([(x+a*u-b*v,y+b*u+a*v) for u,v in shape],color)
    for x,y,w,h,t,col in ((103,116,164,71,'Hello!','#0B80B4'),
                          (265,136,153,70,'KIDS!','#135188')):
        d.rounded_rectangle((x,y,x+w,y+h),21,col)
        d.polygon([(x+w*.28,y+h-1),(x+w*.46,y+h-4),(x+w*.31,y+h+12)],col)
        legend(d,(x+12,y+4,x+w-12,y+h-6),t,48,'#FFFFFF',FONT,'center')
    legend(d,(80,222,480,252),'Welcome to',33,'#13487B',FONT,'center')
    legend(d,(34,263,506,310),'Kansai Airport',48,'#13487B',FONT,'center')
    return im


def _rules():
    im=Image.new('RGB',(270,400),'#FAF8EE')
    d=ImageDraw.Draw(im)
    d.polygon(((17,74),(41,26),(65,74)),'#DFB547',outline=INK,width=3)
    legend(d,(33,39,48,68),'!',25,INK,FONT,'center')
    legend(d,(77,21,258,50),'キッズコーナー',25,INK,JA)
    legend(d,(77,54,258,76),"Kids' corner",23,INK,FONT)
    d.line((16,91,253,91),fill=INK,width=2)
    for j,(t,size,font) in enumerate((
        ('ご利用のお願い',24,JA),('対象年齢は0歳から6歳まで。',18,JA_BOOK),
        ('お子様には必ず保護者の方が',18,JA_BOOK),('お付き添いください。',18,JA_BOOK),
        ('Ages 0 to 6',22,FONT),('Children must be',18,FONT),
        ('accompanied by a parent',18,FONT),('or guardian.',18,FONT))):
        y=109+j*32+(12 if j>=4 else 0)
        legend(d,(17,y,253,y+24),t,size,INK,font)
    return im


def signs():
    result={
        'wstop_panel_blue':_blue_logo(),
        'wstop_lit_duty':_duty(),
        'wstop_lit_store':identity().crop((209,0,638,98)),
        'wstop_lit_prayer':_prayer(),
        # Same pictogram as the public gallery, kept on the wing atlas.
        'wstop_lit_symbol':_flag('prayer'),
        'wstop_panel_women':_door(True),
        'wstop_panel_men':_door(False),
        'wstop_panel_wash':_wash(),
        'wstop_print_hello':_hello(),
        'wstop_print_rules':_rules(),
    }
    for key,ja,en in (('c','化粧品','COSMETICS'),('m','スキンケア','SKINCARE'),
                      ('w','ウイスキー','WHISKY'),('b','お菓子','CONFECTIONERY'),
                      ('j','ジュエリー','JEWELLERY'),('t','たばこ','TOBACCO')):
        result['wstop_panel_'+key]=_name(ja,en)
    return result
