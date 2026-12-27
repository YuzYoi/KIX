"""Illustrative packaging, window graphics and paper shelf tickets.

Pack and ticket sheets share a six by six layout in retail.SHOPS order.
Each graphic uses the local UVs of its printed face or inset panel.
"""
from math import cos, pi, sin, sqrt
from PIL import Image, ImageDraw
from airside_signs import _title, JAPANESE, THIN

PAPER = '#e6d9c5'
INK = '#203036'
GOLD = '#d3ad71'
STOCK = (
    ('K A N S A I', ('大阪','京菓','丹波','吉野','神戸','奈良'), '88483e b68f51 384956 8a505d 406d70 526047'),
    ('S E L E C T', ('雪月','白砂','天満','藍花','銀嶺','霞月'), '214444 775849 182838 462c35 527b7e b18051'),
    ('M A R K E T', ('米菓','苺','ゆず','黒糖','せんべい','桃'), 'a86f40 97525a bf9a42 55423d 806048 ae7483'),
    ('V O Y A G E', ('瀬戸内','大阪散歩','京都','飛行記','旅路','港町'), '2c4555 985339 416257 30394e 826280 4d7890'),
    ('B O T A N I C', ('桜','椿','白梅','花梨','香木','薔薇'), 'b88288 b65f5f 967f89 b18e61 635875 964e5c'),
    ('U J I   T E A', ('煎茶','抹茶','玉露','玄米茶','焙じ茶','茎茶'), '255347 738545 144137 927544 82553b 4b7566'),
)
W, H = 104, 144


def rosette(d,x,y,r,n,colour):
    for j in range(n):
        a=j*2*pi/n
        d.polygon([(x+t*r*cos(a+s),y+t*r*sin(a+s)) for t,s in
                   ((0,0),(.66,.29),(1,0),(.66,-.29))],fill=colour)


def pack(row,col):
    """Six product families. Broad shapes hold up when read through glass."""
    name,flavours,hues=STOCK[row]
    colour='#'+hues.split()[col]
    pale=col%3==1 or (row==4 and col%2)
    bg,fg=(PAPER,colour) if pale else (colour,PAPER)
    im=Image.new('RGB',(W,H),bg)
    d=ImageDraw.Draw(im)
    word=flavours[col]

    def crest(cx,cy,r):
        for j in range(5):
            a=j*2*pi/5
            x,y=cx+cos(a)*r*.51,cy+sin(a)*r*.51
            b=r*.365
            d.ellipse((x-b,y-b,x+b,y+b),fill=GOLD)
        d.ellipse((cx-4,cy-4,cx+4,cy+4),fill=bg)

    def hills(y,depth,tints):
        for j,tint in enumerate(tints):
            h=y+depth*j
            outline=[(x,h+11*sin(x*.039+col*.34+j*1.75)) for x in range(W)]
            d.polygon([(0,H)]+outline+[(W-1,H)],fill=tint)
            d.line(outline,fill=GOLD,width=1)

    if row==0:
        # Local confectionery with regional motifs and a paper slip.
        if col==3:
            # Yoshino cherry petals above a line of hills.
            for x,y,r in ((20,20,10),(40,57,11),(70,39,23),(53,14,8),(91,12,6)):
                rosette(d,x,y,r,5,'#E2C0B2')
                d.ellipse((x-2,y-2,x+2,y+2),fill=GOLD)
            d.arc((36,56,148,115),189,315,fill=PAPER,width=2)
        elif col==4:
            # Kobe harbour, in a single deep blue ink.
            d.polygon(((14,50),(88,50),(77,64),(26,64)),fill=fg)
            d.polygon(((24,44),(56,44),(56,14)),fill=fg)
            d.polygon(((61,10),(61,44),(80,44)),fill=fg)
            d.line((15,69,91,69),fill=fg,width=2)
        elif col==5:
            for i in range(4):
                y=21+10*i
                d.arc((8+i*6,y-12,95-i*6,y+25),180,360,fill=GOLD,width=3)
                d.line((52,y-11,52,68),fill=GOLD,width=2)
        elif col==0:
            d.ellipse((24,15,80,71),fill=GOLD)
            for j in range(4):
                points=[(x,47+j*5+4*sin(x*.09+.7*j+col)) for x in range(W)]
                d.polygon([(0,75)]+points+[(103,75)],fill=bg)
                d.line(points,fill=fg,width=2)
        elif col==1:
            # Pine-bark roof silhouette with layered copper eaves.
            d.line((52,9,52,68),fill=GOLD,width=3)
            for j in range(3):
                y=18+j*16
                w=22+5*j
                d.polygon(((52,y),(52-w,y+12),(52-w+8,y+14),
                           (52+w-8,y+14),(52+w,y+12)),fill=fg)
        else:
            for x,y,r in ((30,33,22),(62,45,28),(79,19,13)):
                rosette(d,x,y,r,5,GOLD)
                d.ellipse((x-4,y-4,x+4,y+4),fill=fg)
        d.rectangle((16,76,87,113),fill=INK if col==1 else fg)
        _title(d,(52,94),word,25,bg,JAPANESE,64)
        _title(d,(52,125),name,10,INK if col==1 else fg,THIN,78)
    elif row==1:
        # Cellar bottles, cream stock and a foil border.
        if col%2==0:
            d.rounded_rectangle((7,6,96,137),radius=18,outline=GOLD,width=3)
            d.rounded_rectangle((12,11,91,132),radius=14,outline=fg)
            crest(52,38,21)
        else:
            d.line((17,14,87,14),fill=fg,width=2)
            for x in (39,52,65):
                d.polygon(((x,25),(x-7,37),(x,48),(x+7,37)),fill=fg)
        _title(d,(52,72),word,26,fg,JAPANESE,70)
        d.line((23,94,81,94),fill=GOLD,width=2)
        _title(d,(52,109),name,11,fg,THIN,64)
        _title(d,(52,122),'J A P A N',7,fg,THIN)
    elif row==2:
        # Produce-inspired market pouches and a coloured crimp.
        im.paste('#EEE4CD',(0,0,W,H))
        d.rectangle((0,0,W,18),fill=colour)
        if col in (0,4):
            for x,y in ((39,48),(66,51),(53,71)):
                d.ellipse((x-19,y-17,x+19,y+17),fill=colour,outline=GOLD,width=2)
                d.rectangle((x-11,y+4,x+11,y+14),fill='#364639')
        elif col==3:
            for x,y in ((25,27),(53,30),(38,58)):
                d.rounded_rectangle((x,y,x+28,y+27),radius=5,fill=colour,outline=GOLD,width=2)
        elif col==1:
            d.polygon(((24,39),(52,84),(80,39)),fill=colour)
            d.ellipse((24,25,80,61),fill=colour)
            for x,y in ((34,40),(45,48),(56,40),(48,60),(66,51),(56,68)):
                d.ellipse((x,y,x+3,y+5),fill=PAPER)
            rosette(d,52,31,28,6,'#688054')
        else:
            d.ellipse((22,30,82,90),fill=colour)
            d.arc((30,38,74,82),205,280,fill=PAPER,width=3)
            d.polygon(((52,37),(57,23),(77,22),(66,33)),fill='#69885D')
            d.line((52,36,48,23),fill='#604F2C',width=3)
        _title(d,(52,106),word,23,INK,JAPANESE,87)
        _title(d,(52,129),name,10,colour,THIN,75)
    elif row==3:
        # Distinct editorial jackets with a visible cloth binding at the left.
        if col in (0,5):
            for i in range(11):
                y=71+i*7
                d.line([(x,y+2*sin(x*.095+i)) for x in range(13,105)],fill=GOLD)
            d.polygon(((18,78),(42,78),(40,47)),fill=PAPER)
            d.polygon(((43,79),(74,79),(45,31)),fill='#C48355')
        elif col in (1,2):
            for i in range(6):
                x=11+16*i
                y=81-(i*11+col*7)%28
                d.rectangle((x,y,x+15,112),fill=(GOLD,'#956348','#577375')[i%3])
                d.polygon(((x-2,y),(x+8,y-8),(x+18,y)),fill=INK)
                d.rectangle((x+5,y+5,x+9,y+17),fill=PAPER)
        elif col==3:
            d.line((7,121,63,64),fill=GOLD,width=1)
            d.polygon(((24,62),(48,66),(86,41),(60,71),(75,106),(66,107),
                       (49,81),(32,93),(20,88),(35,78)),fill=PAPER)
        else:
            d.arc((19,62,95,138),196,359,fill=GOLD,width=4)
            for i in range(6):
                x=21+i*13
                d.line((x,96-31*sin(i*pi/5),x,111),fill=PAPER,width=2)
        d.rectangle((4,0,10,H),fill=INK)
        d.line((12,0,12,H),fill=GOLD)
        _title(d,(57,23),word,21,fg,MINCHO,76)
        d.rectangle((11,116,W,137),fill=INK)
        _title(d,(57,126),('SETO','OSAKA','KYOTO','FLIGHT','ROUTE','KOBE')[col],10,PAPER,THIN,68)

    elif row==4:
        # Perfume cartons with a cropped botanical motif.
        for x,y,r in ((9,25,29),(78,28,38),(95,104,32),(18,127,46)):
            rosette(d,x,y,r,7,GOLD)
            rosette(d,x,y,r*.62,7,bg)
        d.rectangle((9,44,94,101),fill=bg,outline=fg,width=1)
        _title(d,(52,65),word,25,fg,JAPANESE,72)
        _title(d,(52,89),name,8,fg,THIN,69)
    else:
        # Uji terraces, a vertical paper slip and a small seal.
        if col in (2,5):
            for j in range(3):
                x,y=62+15*j,33-j*5
                d.polygon(((x,y),(x-7,y-3),(x-14,y-21),(x-4,y-16)),fill=GOLD)
                d.line((x,y,x+2,y+6),fill=GOLD)
        elif col%2:
            for x,y,r in ((63,24,14),(79,42,17),(91,20,9)):
                rosette(d,x,y,r,5,'#D3AB7D')
                d.ellipse((x-2,y-2,x+2,y+2),fill='#A95543')
        else:
            d.ellipse((54,22,85,53),fill='#DAB46D')
        hills(74,16,('#AAB564','#6A8646','#335A42','#203F39'))
        for t in range(4):
            d.arc((12-t*14,97+t*6,124+t*14,168+t*8),188,302,fill='#D9C48D',width=1)
        d.rectangle((13,9,46,107),fill='#F0E6D1',outline=GOLD)
        for j,ch in enumerate(word):
            _title(d,(30,56+25*(j-(len(word)-1)/2)),ch,22,INK,JAPANESE)
        d.rectangle((65,59,81,75),fill='#9C392B',outline='#EDD9BA')
        _title(d,(73,67),'茶',11,PAPER,JAPANESE)
        _title(d,(52,130),name,10,PAPER,THIN,79)
    return im


# These are invented category descriptions and display prices. No tenant
# identity, precise lease location or live price is asserted by this artwork.
MINCHO=next(JAPANESE.parent.glob('*明朝*.ttc'),JAPANESE)
LIGHT_FACE=next(JAPANESE.parent.glob('*角* W3.ttc'),JAPANESE)
SLATS=(
    ('旅 と 本','394744','E1D5BB'), ('小 菓 子','DFD3BD','704437'),
    ('洋 酒','473F39','D8C5A8'), ('茶 葉','D9D2B9','334C3B'),
    ('京 菓 子','64433C','ECDABC'), ('写 真 集','DAD4C8','323B40'),
    ('香 水','665057','E8D1C0'), ('日 本 酒','DAD0B9','41423B'),
    ('日 本 茶','35483D','D6BE91'), ('米 菓','C4A783','433027'),
    ('銘 菓','52433D','EBDFC7'), ('和 酒','3D4548','DBCDAB'),
    ('贈 り も の','E0D3C1','784A42'),
)
MARKS=(
    ('焼き菓子','季節の品','ギフト包装'),
    ('洋酒','日本の酒','お会計'),
    ('おやつ','米菓','お会計'),
    ('旅行ガイド','写真集','お会計'),
    ('香水','季節の香り','お試しください'),
    ('煎茶・玉露','茶葉','試飲できます'),
)
PRICES=(
    (1240,1800,1620,1350,980,1480), (6300,8500,4200,5400,12700,7600),
    (710,540,620,430,820,670), (1650,1320,1840,2400,1960,1550),
    (8700,9600,12800,7700,6500,10800), (1450,2300,3400,850,1240,960),
)


def mark(row,col):
    """A paper notice, a shelf insert, or a simple single-ink bag stamp."""
    ink=('#6C4038','#3B4043','#674631','#293743','#684D55','#394D3D')[row]
    if col==3:
        im=Image.new('RGB',(240,72),'#CFB797')
        d=ImageDraw.Draw(im)
        for j in range(3):
            x=82+38*j
            if row in (0,4):
                rosette(d,x,35,15,5 if row==0 else 7,ink)
                d.ellipse((x-3,32,x+3,38),fill='#CFB797')
            elif row in (1,3):
                for t in range(3):
                    d.line((x-11+t*3,22+t*5,x+11-t*3,22+t*5,x+11-t*3,47),fill=ink,width=2)
            else:
                for t in range(3):
                    d.arc((x-11,20+t*5,x+11,39+t*5),10,170,fill=ink,width=2)
        return im
    paper='#DECBA8' if col==2 else '#E7DCCA'
    im=Image.new('RGB',(240,72),paper)
    d=ImageDraw.Draw(im)
    _title(d,(120,35),MARKS[row][col],32,ink,LIGHT_FACE if col==2 else MINCHO,198)
    return im


def folio(row):
    """Small-offset lithographs. Six unrelated still-life compositions."""
    ground=('#DFD0B8','#4E4B45','#E6D6BB','#C0CCC3','#DDD1CA','#445449')[row]
    ink=('#6A3830','#F3E6CE','#62372D','#293A44','#623D46','#E5D9AE')[row]
    title=('季節の菓子','酒 蔵','米の菓子','町を歩く','花の便り','一 服')[row]
    w,h=216,372
    im=Image.new('RGB',(w,h),ground)
    d=ImageDraw.Draw(im)
    if row==0:
        d.ellipse((19,100,197,278),fill='#C0AE94')
        d.ellipse((22,94,194,266),fill='#F2E4CE',outline='#98764C',width=2)
        for cx,cy,c in ((77,151,'#B87165'),(141,166,'#8B9D71'),(94,215,'#D7A66E')):
            for t in range(5):
                a=t*2*pi/5
                x,y=cx+15*cos(a),cy+15*sin(a)
                d.ellipse((x-13,y-13,x+13,y+13),fill=c)
                d.line((cx,cy,x,y),fill='#EEE2CC')
            d.ellipse((cx-5,cy-5,cx+5,cy+5),fill='#ECD29E')
    elif row==1:
        d.rectangle((0,269,w,h),fill='#6D5441')
        for x,y,r,col in ((81,108,29,'#303B32'),(131,76,25,'#303036')):
            d.rectangle((x-9,y,x+9,y+72),fill=col)
            d.rectangle((x-10,y,x+10,y+17),fill='#C9B697')
            d.rounded_rectangle((x-r,y+53,x+r,278),radius=16,fill=col)
            d.rectangle((x-r+3,194,x+r-3,250),fill='#E7D9BB')
            _title(d,(x,221),'蔵' if x==81 else '酒',24,'#39332A',MINCHO)
        d.polygon(((36,256),(79,256),(73,286),(42,286)),fill='#E4DCC6')
    elif row==2:
        for j,(x,y) in enumerate(((149,110),(74,160),(167,224),(62,278))):
            d.ellipse((x-42,y-43,x+42,y+43),fill='#AA7143')
            d.ellipse((x-41,y-43,x+38,y+38),fill='#CA955D')
            for k in range(38):
                a=k*2.4
                r=sqrt(k)*5.3
                dx=x+r*cos(a)
                dy=y+r*sin(a)
                d.ellipse((dx-2,dy,dx+4,dy+3),fill='#E1BE8A' if k%3 else '#9B5D36')
            if j%2:
                d.polygon(((x-25,y+23),(x+25,y+16),(x+27,y+34),(x-22,y+40)),fill='#364336')
    elif row==3:
        d.rectangle((0,124,w,h),fill='#ECE1CE')
        for j in range(8):
            x=j*32-5
            y=144+(j*27)%74
            d.rectangle((x,y,x+26,272),fill=('#83958D','#536C78','#BB815D')[j%3])
            for k in range(3):
                d.line((x+5+7*k,y+9,x+5+7*k,263),fill=ground,width=2)
        d.rectangle((0,271,w,319),fill=ink)
        for j in range(12):
            d.line((18*j,271,18*j+12,319),fill=ground,width=2)
    elif row==4:
        d.line((36,316,89,183,154,110),fill='#6C795D',width=4)
        for x,y,r in ((147,107,50),(83,184,65),(147,231,27),(49,113,20)):
            for i in range(7):
                a=i*2*pi/7
                pts=[(x+r*t*cos(a+s),y+r*t*sin(a+s)) for t,s in
                     ((0,0),(.59,.34),(.94,.23),(1,0),(.92,-.15),(.62,-.36))]
                d.polygon(pts,fill='#BA7C78',outline='#DFB5A8')
            d.ellipse((x-6,y-6,x+6,y+6),fill='#E7CC9B')
    else:
        # A restrained matcha print: a thrown ceramic profile with a carved
        # foot, wet interior glaze, fine bubbles, and a brass whisk.
        d.ellipse((11,234,206,255),fill='#374539')
        d.rounded_rectangle((78,221,136,246),radius=4,fill='#AA9C82')
        for y in range(157,234):
            t=(y-157)/77
            extent=int(85-48*t**3)
            tone=int(215-28*t+3*cos(y*.71))
            d.line((108-extent,y,108+extent,y),fill=(tone,tone-11,tone-29))
        for y in (179,187,193,204,216):
            x=24+int(48*((y-157)/77)**3)
            d.arc((x,y-25,216-x,y+11),24,154,fill='#C9BB99',width=1)
        d.ellipse((23,122,193,191),fill='#F0E4CF')
        d.ellipse((28,128,188,188),fill='#C3B390')
        d.ellipse((32,137,184,187),fill='#778752')
        d.arc((36,140,181,184),180,334,fill='#A8B679',width=3)
        for j in range(108):
            x=108+int(72*cos(j*2.4)*sqrt(j/109))
            y=162+int(20*sin(j*2.4)*sqrt(j/109))
            d.ellipse((x-1,y-1,x+1,y+1),fill='#A9B170' if j%3 else '#8F9E5B')
        for k in range(13):
            x=121+4*k
            d.line((153+2*k,110,x+14,126,x,157),fill='#C6A778',width=2)
        d.polygon(((153,109),(178,110),(197,70),(176,67)),fill='#DDBC83')
        d.line((151,110,178,111),fill='#533E32',width=4)
        _title(d,(108,293),'一 碗 の 抹 茶',15,ink,LIGHT_FACE,153)
    _title(d,(108,51),title,30,ink,MINCHO,174)
    if row!=2:
        d.line((69,335,147,335),fill=ink,width=1)
    return im


def edition(index):
    """Individual secondary-bay prints and the small cards used at the arches.

    The seven wall prints follow SLATS[::2]. Small inserts are deliberately
    paired on opposite viewing sides of the two tea islands and gift stands.
    """
    if index<6:
        return folio(index)
    paper,ink,title=(
        ('#E2DCCB','#2F474D','鉄道の旅'),
        ('#383437','#E7D3B3','樽の香り'),
        ('#E4D4B5','#794344','京の干菓子'),
        ('#DBD0C7','#594050','香りの雫'),
        ('#E0DDC6','#385044','茶の新芽'),
        ('#573D32','#EBDAB2','長崎かすてら'),
        ('#384F52','#EADCC7','包む心'),
        ('#D8D7BC','#38533D','煎 茶'),
        ('#3F5542','#E9DABC','抹 茶'),
        ('#E7DAC7','#984F40','花の菓子'),
    )[index-6]
    im=Image.new('RGB',(216,372),paper)
    d=ImageDraw.Draw(im)
    if index==6:
        # Looking through the window of a train, with rails in the foreground.
        d.rounded_rectangle((29,43,187,248),radius=35,outline=ink,width=5,fill='#A9BDBF')
        d.polygon(((33,158),(68,125),(96,147),(136,110),(182,138),
                   (182,215),(139,209),(33,205)),fill='#587777')
        d.polygon(((33,186),(63,165),(127,186),(182,163),(182,206),(33,206)),fill='#38584F')
        d.rectangle((39,199,176,229),fill='#B57654')
        for j in range(7):
            d.line((58+j*16,201,42+j*16,229),fill=paper,width=3)
        d.line((34,205,181,205),fill=ink,width=3)
        d.line((38,223,176,223),fill=ink,width=3)
        d.line((59,65,59,202),fill=ink,width=3)
        d.line((33,88,95,76,177,107),fill=ink,width=2)
    elif index==7:
        # A cut-glass tumbler, two clear ice cubes, and an oak cask end.
        for r in range(83,65,-6):
            d.ellipse((109-r,139-r,109+r,139+r),outline='#8E765B',width=2)
        d.polygon(((45,145),(170,145),(161,270),(55,270)),fill='#DBC29F')
        d.polygon(((50,149),(165,149),(158,255),(59,255)),fill='#715344')
        d.polygon(((53,181),(162,181),(158,255),(59,255)),fill='#AD6834')
        for x,y in ((60,184),(104,199)):
            d.polygon(((x,y),(x+31,y-11),(x+43,y+22),(x+12,y+34)),
                      outline='#F0E1C3',fill='#C98B4E',width=2)
        for x in range(61,158,15):
            d.line((x,249,x+4,262),fill='#EEE3C9',width=2)
        d.ellipse((45,136,170,154),fill='#574240',outline=ink,width=2)
    elif index==8:
        # Shaped sugared sweets arranged in a six-compartment lacquer tray.
        d.rectangle((31,40,184,259),fill=ink)
        for j in range(6):
            x,y=72+71*(j%2),78+72*(j//2)
            d.rectangle((x-33,y-33,x+33,y+33),fill='#F4E8CD')
            c=('#D59287','#95A36D','#DAB377','#B79EAC','#D5AC93','#A9B8AA')[j]
            if j in (1,4):
                d.rounded_rectangle((x-22,y-22,x+22,y+22),radius=9,fill=c)
                for k in (-12,0,12):
                    d.line((x+k,y-17,x+k,y+17),fill=paper,width=2)
            else:
                rosette(d,x,y,29,5+j,c)
                d.ellipse((x-4,y-4,x+4,y+4),fill=GOLD)
    elif index==9:
        # A fluted atomiser in a translucent rose wash.
        d.ellipse((27,63,164,199),fill='#C8AFAB')
        d.ellipse((38,239,199,263),fill='#A69389')
        d.rounded_rectangle((55,134,160,252),radius=23,fill='#AD7E73',outline=ink,width=3)
        for x in range(67,156,9):
            d.line((x,149,x,237),fill='#DEB59E',width=3)
        d.rectangle((87,97,128,135),fill=ink)
        d.rectangle((92,99,123,128),fill='#AB805F')
        d.rounded_rectangle((77,77,138,100),radius=7,fill='#72564D')
        d.rectangle((68,170,146,216),fill='#F0E0CD')
        _title(d,(107,191),'香',26,ink,MINCHO)
    elif index in (10,13):
        # Hand-picked first flush, opposite leaf pairs and central veins.
        for x,y,rad in ((87,191,54),(124,146,48),(99,108,40),(133,69,32)):
            side=1 if x>110 else -1
            a=x+side*rad
            b=y-rad*.82
            d.polygon(((x,y),(x+side*rad*.19,y-rad*.77),(a,b),
                       (x+side*rad*.85,y-rad*.14)),fill='#496448' if side>0 else '#779061')
            d.line((x,y,a,b),fill='#BCCA8D',width=2)
        d.line((74,258,87,191,124,146,99,108,133,69),fill=ink,width=3)
        if index==10:
            d.rectangle((147,220,175,250),fill='#A5493C')
            _title(d,(161,235),'茶',17,paper,MINCHO)
    elif index==11:
        # Sponge cake slices. Use different crumbs on each sawn face.
        for j in range(3):
            x,y=34+j*13,64+j*45
            d.polygon(((x,y),(x+27,y-17),(x+119,y-17),(x+92,y)),fill='#B97936')
            d.polygon(((x+92,y),(x+119,y-17),(x+119,y+55),(x+92,y+72)),fill='#C58D49')
            d.rectangle((x,y,x+92,y+72),fill='#E9BA66')
            d.rectangle((x,y,x+92,y+7),fill='#90542B')
            for k in range(37):
                a=x+3+(41*k+7*j)%85
                b=y+10+(13*k+11*j)%56
                d.ellipse((a,b,a+2,b+1),fill='#CD9147')
    elif index==12:
        # A knotted indigo furoshiki parcel.
        d.rounded_rectangle((27,132,189,242),radius=21,fill='#82999B')
        d.polygon(((36,141),(106,112),(183,141),(106,227)),fill='#657D87')
        for j in range(4):
            for k in range(3):
                rosette(d,52+37*j,157+30*k,10,4,'#C2CEBD')
        d.polygon(((94,131),(36,102),(23,62),(72,71),(109,117),
                   (149,58),(186,78),(176,111),(118,129)),fill='#AAB9AB')
        d.ellipse((87,108,126,142),fill='#D2CEB0')
    elif index==14:
        d.ellipse((19,66,197,244),fill='#DDCFAD')
        d.ellipse((30,77,186,233),fill='#899D57')
        for r in (31,43,54,67):
            d.arc((108-r,155-r,108+r,155+r),r*3,270+r*3,fill='#B6BA77',width=3)
    else:
        for x,y,r in ((90,120,61),(140,175,59),(76,227,39)):
            rosette(d,x,y,r,7,ink)
            rosette(d,x,y,r*.67,7,'#BE7864')
            d.ellipse((x-5,y-5,x+5,y+5),fill=GOLD)
    _title(d,(108,308),title,28,ink,MINCHO,175)
    return im


def display():
    """Seasonal sweets in a printed paper insert, scaled for the arch."""
    im=Image.new('RGB',(286,456),'#E4D8C5')
    d=ImageDraw.Draw(im)
    for j in range(3):
        for k in range(3):
            x=68+j*75
            y=145+k*79
            colour=('#A86864','#D5A465','#8D9766','#B9A697')[(j+3*k)%4]
            for i in range(16):
                a=i*pi/8
                p=x+22*cos(a)
                q=y+22*sin(a)
                d.ellipse((p-8,q-8,p+8,q+8),fill=colour)
            d.ellipse((x-21,y-21,x+21,y+21),fill=colour,outline='#E1C7A2')
            rosette(d,x,y,12,5,'#F2DAB4')
    _title(d,(143,61),'和 菓 子',35,'#644038',MINCHO)
    _title(d,(143,386),'季節の詰め合わせ',22,'#644038',LIGHT_FACE,237)
    return im



def register(row):
    """A small customer-facing display above the card terminal."""
    im=Image.new('RGB',(204,120),'#192628')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,204,25),fill='#344343')
    _title(d,(48,12),'お会計',13,'#D7DDD5',LIGHT_FACE)
    _title(d,(166,13),('GIFTS','SPIRITS','MARKET','BOOKS','BEAUTY','TEA')[row],10,'#BEC8BA',THIN)
    _title(d,(102,58),'いらっしゃいませ',17,'#D3DDCE',LIGHT_FACE)
    d.line((20,83,184,83),fill='#656F69')
    _title(d,(104,98),'W E L C O M E',11,'#9EAE9F',THIN)
    return im


def shelf_ticket(row,col):
    """Offset-printed adhesive labels. Prices are illustrative, in yen."""
    word=STOCK[row][1][col]
    im=Image.new('RGB',(144,56),'#EDE7DD')
    d=ImageDraw.Draw(im)
    _title(d,(38,16),word,15,'#36322E',LIGHT_FACE,53)
    d.line((13,28,56,28),fill='#605445')
    for k in range(12):
        x=12+4*k
        d.rectangle((x,33,x+(col+3*k+row)%3,46),fill='#524D43')
    _title(d,(98,31),f'¥{PRICES[row][col]:,}',20,'#292929',width=71)
    return im


def signs():
    def sheet(cols,rows,draw,limit=None):
        im=None
        for i in range(limit or cols*rows):
            row,col=divmod(i,cols)
            tile=draw(row,col)
            w,h=tile.size
            if im is None:
                im=Image.new('RGB',(w*cols,h*rows),PAPER)
            im.paste(tile,(w*col,h*row))
        return im

    from plaza_signs import graphics
    return graphics() | {'shop_paper':sheet(6,6,pack),'shop_tags':sheet(6,6,shelf_ticket),
            'shop_season':display(),
            'shop_register':sheet(3,2,lambda y,x:register(y*3+x)),
            'shop_folio':sheet(4,4,lambda y,x:edition(y*4+x)),
            'shop_marks':sheet(4,6,mark),
            }
