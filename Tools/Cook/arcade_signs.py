"""Original bilingual boards, framed screenprints and labels on physical goods.
The two public floors use separate sign families. Store identities and
artwork are illustrative. No photographs or third-party logos are embedded.
"""
from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from canyon_signs import guide, legend, symbol, INK, LIME, ZH, KO

FONTS = Path('/System/Library/Fonts')
JA = next(FONTS.glob('*角* W6.ttc'))
BOLD = FONTS/'Supplemental/Arial Bold.ttf'
SERIF = FONTS/'Supplemental/Georgia.ttf'
LIGHT = '#FFF9E9'


def label(d, x, y, text, size, ink=LIGHT, face=BOLD, anchor='mm'):
    font = ImageFont.truetype(str(face), size)
    d.text((x, y), text, font=font, anchor=anchor, fill=ink)


def locator(north,floor):
    # At the closed end of the gallery, give location without a route arrow.
    im=Image.new('RGB',(660,130),INK)
    d=ImageDraw.Draw(im)
    name='NORTH' if north else 'SOUTH'
    d.ellipse((21,17,117,113),outline=LIGHT,width=3)
    legend(d,(27,24,111,104),name[0],64,LIGHT,BOLD,'center')
    legend(d,(147,23,294,108),'北側' if north else '南側',66,LIGHT,JA)
    legend(d,(321,26,501,68),name,39,LIGHT)
    legend(d,(321,78,501,104),'CANYON',25,'#D4BE91')
    d.line((519,23,519,107),'#ACAB9B',2)
    legend(d,(535,20,643,110),floor,72,LIME,BOLD,'center')
    return im


def shop(key,ja,en,color):
    # Different print conventions for different displays. Category labels
    # deliberately do not claim a real brand or a named 2026 concession.
    im=Image.new('RGB',(684,108),color)
    d=ImageDraw.Draw(im)
    rim='#CFBA8E'
    if key=='tea':
        # Two opposing tea leaves and a short Japanese title.
        d.ellipse((33,19,103,89),outline=rim,width=3)
        d.polygon(((47,46),(66,59),(68,73),(50,63)),rim)
        d.polygon(((67,59),(69,41),(87,30),(84,48)),rim)
        legend(d,(126,15,310,93),ja,54,LIGHT,JA)
        legend(d,(321,28,650,91),en,43,LIGHT,SERIF,'center')
    elif key=='craft':
        for j in range(4):
            x=35+(j%2)*32
            y=38+(j//2)*32
            d.polygon(((x-15,y),(x,y-15),(x+15,y),(x,y+15)),rim if j in (0,3) else LIGHT)
        legend(d,(104,17,296,92),ja,51,LIGHT,JA,'center')
        legend(d,(313,16,654,92),en,39,rim,SERIF,'center')
    elif key=='sweets':
        for y in (10,97):
            d.line((18,y,665,y),rim,2)
        legend(d,(17,14,422,94),en,59,LIGHT,SERIF,'center')
        legend(d,(436,21,652,87),ja,41,LIGHT,JA,'center')
    elif key in ('drink','goods'):
        d.rectangle((0,0,12,107),rim)
        legend(d,(22,14,274,94),ja,48,LIGHT,JA,'center')
        d.line((282,26,282,82),rim,2)
        legend(d,(306,14,664,94),en,40,LIGHT,BOLD,'center')
    else:
        d.rectangle((10,9,673,98),outline=rim,width=2)
        legend(d,(19,14,308,94),ja,45,LIGHT,JA,'center')
        legend(d,(321,14,659,94),en,39,LIGHT,SERIF,'center')
    return im


def poster(spring):
    # Two original travel prints, with a shared paper border and a muted
    # palette. The cut paper ridges and cables remain visible at lower mips.
    paper='#F6EACF'
    im=Image.new('RGB',(288,426),paper)
    d=ImageDraw.Draw(im)
    sky,haze,far,hills,near,ink=(('#E59478','#F7DBB6','#D89C79','#B56857','#784457','#493241')
                                 if spring else
                                 ('#598A9F','#F0DAA7','#82A7A9','#427888','#1D5065','#17374D'))
    a,b=bytes.fromhex(sky[1:]),bytes.fromhex(haze[1:])
    for y in range(11,211):
        t=(y-11)/199
        d.line((11,y,276,y),tuple(round(u+t*(v-u)) for u,v in zip(a,b)))
    d.ellipse((139,39,239,139),fill='#FFF5D2')
    for i,(x,y,r) in enumerate(((174,81,22),(240,85,31),(111,66,32),(206,110,48))):
        d.line((x-r,y,x+r,y),fill=paper,width=2 if i==3 else 1)
    for j,c in enumerate((far,hills,near)):
        ridge=[(u,round(139+j*27+11*sin(u*.027+2*j)+3*sin(u*.068+j)+1.4*sin(u*.26)))
               for u in range(11,277)]
        d.polygon(ridge+[(276,212),(11,212)],fill=c)
    d.rectangle((11,210,276,253),haze)
    for i in range(47):
        x=11+31*i%249
        y=213+(13*i)%41
        d.line((x,y,min(x+6+(7*i)%33,276),y),fill=(paper,hills,far)[i%3])
    if spring:
        # Five diminishing eaves, projecting corners and a ringed finial.
        x=78
        d.line((x,64,x,189),ink,2)
        for y in range(68,89,4):
            d.line((x-3,y,x+3,y),ink,2)
        for j in range(5):
            y,r=98+21*j,26+5*j
            d.rectangle((x-int(.58*r),y,x+int(.58*r),y+21),ink)
            d.polygon([(x,y-14),(x-r+4,y),(x-r,y-2),(x-r+3,y+4),
                       (x+r-3,y+4),(x+r,y-2),(x+r-4,y)],ink)
            for u in range(-2,3):
                d.rectangle((x+6*u-1,y+6,x+6*u+1,y+10),far)
        for u in range(11,277,7):
            h=203+int(7*sin(.05*u)+4*cos(.17*u))
            d.ellipse((u-4,h-5,u+9,h+7),fill=ink)
        for pts in (((11,27),(59,38),(113,26)),((11,38),(44,47),(76,71))):
            d.line(pts,fill=near,width=3)
        for j in range(29):
            x=15+(j*23)%96
            y=23+(j*11)%29+int(6*sin(x*.1))
            for k in range(5):
                a=2*pi*k/5
                u,v=x+3*cos(a),y+3*sin(a)
                d.ellipse((u-2,v-2,u+2,v+2),fill='#FFE5CE' if j%2 else '#FFF3E5')
            d.ellipse((x-1,y-1,x+1,y+1),near)
    else:
        for x in (58,219):
            d.rectangle((x-3,98,x+3,215),ink)
            d.rectangle((x-6,202,x+6,216),near)
        cable=[]
        for x in range(11,277):
            y=round(156-55*((x-138.5)/80.5)**2 if 58<=x<=219
                    else 102+abs(x-(58 if x<58 else 219))*.89)
            if (x-18)%8==0:
                d.line((x,y,x,180),ink,1)
            cable.append((x,y))
        d.line(cable,ink,2)
        d.rectangle((11,178,276,184),ink)
        for x in range(15,266,10):
            d.line((x,184,x+5,189,x+10,184),ink,1)
        d.line((11,189,276,189),ink,2)
        for x in (126,151):
            d.line((x,80,x+4,83,x+8,80),near,1)
    legend(d,(19,269,268,315),'京 都' if spring else '大 阪 湾',40,ink,JA,'center')
    legend(d,(19,321,268,359),'K Y O T O' if spring else 'O S A K A   B A Y',23,ink,SERIF,'center')
    d.line((61,371,227,371),hills,2)
    legend(d,(19,383,268,406),'K A N S A I    /    J A P A N',13,ink,BOLD,'center')
    return im


# Matte acrylic / pale green wayfinding. 2025-08 photo details:
# https://invest.kenchiqoo.net/wp-content/uploads/2025/08/IMG_8017.jpg
# https://invest.kenchiqoo.net/wp-content/uploads/2025/08/IMG_8018.jpg
# https://invest.kenchiqoo.net/wp-content/uploads/2025/08/IMG_8020.jpg
MINT='#A1E7DA'
COAL='#191920'


def amenity(key):
    im=Image.new('RGB',(180,180),MINT)
    d=ImageDraw.Draw(im)
    if key=='wait':
        d.ellipse((13,14,65,66),outline=COAL,width=4)
        d.line([(39,19),(39,40),(52,31)],COAL,4)
        d.ellipse((111,25,137,51),COAL)
        d.polygon(((114,56),(129,55),(119,98),(97,98),(70,114),(56,146),
                   (44,141),(60,103),(86,83),(106,81)),COAL)
        d.line((118,61,73,78),COAL,10)
        d.polygon(((143,61),(153,61),(142,143),(92,143),(91,117),
                   (101,107),(123,107),(137,79)),COAL)
        d.line((83,109,83,140,68,140),COAL,9)
    elif key=='smoke':
        d.rectangle((29,107,132,122),COAL)
        for x in (138,148):
            d.rectangle((x,107,x+5,122),COAL)
        for y in (42,66):
            d.line([(64,y-12),(77,y+2),(125,y+3),(144,y+15),(147,y+27)],COAL,7,'curve')
    elif key=='access':
        d.ellipse((83,15,107,39),COAL)
        d.arc((25,65,118,156),6,304,COAL,12)
        d.line([(93,39),(97,93),(133,93),(151,130),(164,126)],COAL,13,'curve')
        d.line((96,68,129,68),COAL,9)
    elif key=='family':
        d.ellipse((109,20,135,46),COAL)
        d.ellipse((34,68,53,87),COAL)
        d.line((114,51,76,77,95,85,123,67,121,146),COAL,16,'curve')
        d.rectangle((26,101,94,112),COAL)
        d.line((27,110,27,140,94,140,94,110),COAL,10)
        d.line((47,97,71,87,87,95),COAL,10)
    elif key=='wc':
        d.rectangle((88,16,92,163),COAL)
        for x in (45,135):
            d.ellipse((x-13,19,x+13,45),COAL)
            d.line((x-22,101,x-17,57,x+17,57,x+21,101),COAL,9)
            d.rectangle((x-12,53,x+12,108),COAL)
            for dx in (-8,8):
                d.line((x+dx,92,x+dx,158),COAL,12)
        d.polygon(((123,59),(110,119),(161,119),(145,59)),COAL)
    else:
        raise ValueError(key)
    return im


def room_sign(number):
    if number:
        im=Image.new('RGB',(280,304),COAL)
        words=(f'特別待合室 {number}',f'Paid Waiting Room {number}',
               f'特别候机室 {number}',f'특별 대합실 {number}')
    else:
        im=Image.new('RGB',(224,249),COAL)
        words=('喫煙室','Smoking Room','吸烟室','흡연실')
    w,h=im.size
    size=round(w*.49)
    im.paste(amenity('wait' if number else 'smoke').resize((size,size),Image.Resampling.LANCZOS),
             ((w-size)//2,9))
    d=ImageDraw.Draw(im)
    for row,(s,face) in enumerate(zip(words,(JA,BOLD,ZH,KO))):
        y=11+size+round(row*w*.128)
        legend(d,(5,y,w-5,y+round(w*.114)),s,round(w*(.116,.089,.092,.091)[row]),
               MINT,face,'center')
    return im


def room_flag(index):
    im=Image.new('RGB',(168,124),COAL)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((21,15,147,109),3,MINT)
    im.paste(amenity('wait').resize((78,78),Image.Resampling.LANCZOS),(22,23))
    legend(d,(101,25,140,103),str(index),70,COAL,BOLD,'center')
    return im


def smoking_flag():
    im=Image.new('RGB',(142,128),COAL)
    im.paste(amenity('smoke').resize((89,89),Image.Resampling.LANCZOS),(27,19))
    return im


def services3():
    im=Image.new('RGB',(615,126),COAL)
    symbol(im,7,19,88,'up',MINT,COAL)
    for x,key in zip((101,189,277,365),('wc','access','family','smoke')):
        im.paste(amenity(key).resize((77,77),Image.Resampling.LANCZOS),(x,24))
    d=ImageDraw.Draw(im)
    d.line((454,18,454,108),MINT,2)
    symbol(im,466,24,77,'lift',MINT,COAL)
    d.arc((555,26,598,75),180,360,MINT,6)
    d.line((558,48,558,97),MINT,6)
    d.line((595,48,595,91),MINT,6)
    d.line([(581,76),(595,96),(609,76)],MINT,6)
    return im


def directory3():
    # https://nicklee.tw/754/kansai-airport/, photo 3-1 and figure 6.
    # The photograph reads from A at the bottom to H at the top. Use
    # the public vertical route and wayfinding motifs, not fine print
    # or exact distances that the picture cannot support.
    im=Image.new('RGB',(376,604),COAL)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,375,63),MINT)
    d.ellipse((42,11,84,53),COAL)
    legend(d,(49,16,77,47),'i',35,MINT,BOLD,'center')
    legend(d,(91,13,200,51),'ご案内',35,COAL,JA)
    legend(d,(212,9,362,31),'Information',24,COAL,BOLD)
    legend(d,(213,35,258,51),'问询',15,COAL,ZH)
    legend(d,(267,35,334,51),'안내',15,COAL,KO)
    legend(d,(35,91,169,185),'3F',103,MINT,BOLD)
    d.polygon([(272,96),(288,96),(288,561),(272,561),
               (272,374),(245,374),(245,342),(272,323)],'#DDDED8')
    for i,y in enumerate((518,462,425,373,338,277,236,195)):
        d.line((286,y,302,y),LIGHT,3)
        legend(d,(309,y-9,341,y+9),chr(65+i),18,LIGHT,BOLD)
    for y in (311,389):
        symbol(im,301,y,19,'lift',MINT,COAL)
    for y in (91,405):
        im.paste(amenity('wc').resize((23,23),Image.Resampling.LANCZOS),(242,y))
    im.paste(amenity('smoke').resize((23,23),Image.Resampling.LANCZOS),(242,465))
    for i in range(3):
        row=311-i*26
        im.paste(amenity('wait').resize((23,23),Image.Resampling.LANCZOS),(225,row))
        d.rectangle((246,row,270,row+22),MINT)
        legend(d,(247,row+2,268,row+21),str(i+1),20,COAL,BOLD,'center')
    d.rounded_rectangle((23,318,197,398),5,outline=LIME,width=2)
    d.line((198,347,242,356,198,365),LIME,2)
    for i,(f,ja,en) in enumerate((('4F','国際線 出発','International Departures'),
                                  ('2F','国内線 出発','Domestic Departures'))):
        y=323+i*38
        legend(d,(28,y,56,y+33),f,20,LIME,BOLD)
        symbol(im,56,y+5,21,'departure',LIME,COAL)
        legend(d,(81,y,191,y+18),ja,15,LIME,JA)
        legend(d,(81,y+18,191,y+32),en,11,LIME,BOLD)
    for j,icon in enumerate(('wait','wait','wait','smoke','wc')):
        y=434+j*29
        d.rectangle((30,y,166,y+29),outline=MINT,width=1)
        im.paste(amenity(icon).resize((25,25),Image.Resampling.LANCZOS),(32,y+2))
        if j<3:
            legend(d,(60,y+3,161,y+26),'特別待合室 '+str(j+1),16,MINT,JA)
        else:
            legend(d,(60,y+3,160,y+26),'喫煙室' if icon=='smoke' else 'お手洗い',16,MINT,JA)
    return im


def room_guide(wall):
    # The lift faces a fixed location strip. The south-side overhead
    # wayfinder is upright on the approach to the waiting-room door.
    base,ink=('#E6E4DC','#2F4647') if wall else (COAL,MINT)
    im=Image.new('RGB',(528,104),base)
    d=ImageDraw.Draw(im)
    symbol(im,13,20,64,'right' if wall else 'up',ink,base)
    legend(d,(90,16,291,87),'特別待合室',39,ink,JA)
    legend(d,(303,11,516,54),'Paid Waiting',28,ink,BOLD)
    legend(d,(303,54,516,92),'Rooms 1–3',26,ink,BOLD)
    return im


def sleeve(ja,en,color):
    im=Image.new('RGB',(46,78),color)
    d=ImageDraw.Draw(im)
    for y in (5,72):
        d.line((4,y,41,y),'#DDD3A2',2)
    legend(d,(3,10,42,47),ja,25,LIGHT,JA,'center')
    legend(d,(3,51,42,67),en,12,LIGHT,BOLD,'center')
    return im


def zone(north,floor):
    # Hanging location sign, with no false route through a closed return.
    im=Image.new('RGB',(516,101),INK)
    d=ImageDraw.Draw(im)
    legend(d,(12,13,105,89),floor,63,LIME,BOLD,'center')
    d.line((121,16,121,85),'#8A8573',2)
    legend(d,(147,12,266,89),'北側' if north else '南側',54,LIGHT,JA)
    legend(d,(282,15,499,88),'North' if north else 'South',49,LIGHT,BOLD)
    return im


def signs():
    art = {
        'rail':guide('鉄道','Railways','铁路','철도','rail','up','2F'),
        'center':guide('エレベーター','Elevators','电梯','엘리베이터','lift','up'),
        'spring': poster(True), 'bay': poster(False),
        'panel_smoking':room_sign(0),
        'lit_smoking':smoking_flag(),
        'lit_services':services3(), 'panel_directory3':directory3(),
        'panel_wait_route':room_guide(True),
        'lit_wait':room_guide(False),
        'print_water':sleeve('水','WATER','#386685'),
        'print_tea':sleeve('緑茶','TEA','#547149'),
        'print_coffee':sleeve('珈琲','COFFEE','#633D31'),
        'print_juice':sleeve('橙','JUICE','#BD6829'),
    }
    for number in (1,2,3):
        art['panel_wait'+(str(number) if number>1 else '')]=room_sign(number)
        art['lit_room'+str(number)]=room_flag(number)
    art['sencha'] = Image.new('RGB', (44, 84), '#D7C69D')
    d = ImageDraw.Draw(art['sencha'])
    d.rectangle((2,2,41,81),outline='#686744',width=1)
    for i, ch in enumerate('煎茶'):
        label(d, 22, 25+32*i, ch, 29, '#213934', JA)
    for key, text, color in (('box', '関西', '#714631'), ('cake', '洋菓子', '#873C37')):
        art[key] = Image.new('RGB', (94, 39), '#DEC592')
        d=ImageDraw.Draw(art[key])
        d.rectangle((2,2,91,36),outline=color,width=1)
        legend(d,(6,5,88,34),text,23,color,JA,'center')
    for key, ja, en, color in (
        ('gifts', '関西みやげ', 'Kansai Gifts', '#503C32'),
        ('tea', '日本茶', 'Japanese Tea', '#24433A'),
        ('goods', '旅の小物', 'Travel Goods', '#363B3E'),
        ('sweets', '洋菓子', 'Pâtisserie', '#633834'),
        ('craft', '工芸品', 'Arts & Crafts', '#433E36'),
        ('drink', '飲料', 'Cold Drinks', '#2D4547'),
    ):
        art[key] = shop(key, ja, en, color)
    for side in ('left', 'right'):
        art['arr_'+side]=guide('国際線到着','International Arrivals','国际到达','국제선 도착','arrival',side,'1F')
        art['lift_'+side]=guide('エレベーター','Elevators','电梯','엘리베이터','lift',side)
    for floor in ('2F', '3F'):
        art['north_'+floor]=locator(True,floor)
        art['south_'+floor]=locator(False,floor)
        art['lit_north_'+floor]=zone(True,floor)
        art['lit_south_'+floor]=zone(False,floor)
    return {'arc_'+k: v for k, v in art.items()}
