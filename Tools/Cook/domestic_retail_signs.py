"""Original domestic-market artwork for the 13 August 2026 visit.

Plan and operator identities, including the three separate gift departments:
https://botejyu.co.jp/jp/lib/img/news/220421_JTR_release.pdf#page=2
https://www.kansai-airport.or.jp/shop/s135 and /shop/s136
https://www.kansai-airport.or.jp/dine/d079, /dine/d081 and /dine/d082
The acrylic letters, black directional boxes and printed shelf wraps follow
Populous_Domestic/02_pop5_03 and 03_pop5_04, the fork and return signs in
https://www.aviationwire.jp/archives/263067 (0840 and 1062). Type, package
graphics and dish illustrations are re-drawn approximations. No flight times,
offers or synthetic prices. The physical media have independent finish keys.
"""
from math import pi, sin, cos
from PIL import Image, ImageDraw
from canyon_signs import FONT, JA, KO, ROOT, ZH, legend, symbol

MINCHO = next(ROOT.glob('*明朝*ttc'))
ROUND = next(ROOT.glob('*丸*ttc'))
SERIF = ROOT/'Supplemental/Times New Roman Bold.ttf'
DARK, LIME = '#181819', '#E1F876'
WHITE, METAL, PAPER = '#FFFEFA', '#8A7E69', '#F6F0DE'
RED, INK, GOLD = '#BA3830', '#282327', '#D3A055'


def canvas(w, h, bg):
    sheet = Image.new('RGB', (w, h), bg)
    return sheet, ImageDraw.Draw(sheet)


def title(d, rect, text, size, color=WHITE, face=JA):
    legend(d, rect, text, size, color, face, 'center')


def arrow(d, x, y, t, r, color=LIME):
    # Diagonal shaft and square-ended beak on the 2022 hanging signs.
    def pt(a, b):
        return (round(x+r*(a*cos(t)-b*sin(t))), round(y+r*(a*sin(t)+b*cos(t))))
    d.polygon([pt(a,b) for a,b in ((-.11,.88),(.11,.88),(.11,-.5),(.66,.05),
               (.82,-.11),(0,-.94),(-.82,-.11),(-.66,.05),(-.11,-.5))], color)


def services(im):
    """Cyan second row in Aviation Wire photo 0840 at the 24/25 split."""
    bright='#A5ECEF'
    strip,d=canvas(289,84,DARK)
    arrow(d,33,42,-pi/4,39,bright)
    for x in (76,150,224):
        d.rounded_rectangle((x,10,x+63,73),5,bright)
    for x in (93,121):
        d.ellipse((x-4,16,x+4,24),DARK)
        d.rounded_rectangle((x-8,27,x+8,44),3,DARK)
        for s in (-1,1):
            d.line((x+s*4,43,x+s*4,66),DARK,5)
    d.polygon(((116,30),(126,30),(132,54),(110,54)),DARK)
    d.line((107,18,107,64),DARK,2)
    d.arc((158,34,190,66),342,263,DARK,4)
    d.ellipse((168,16,177,25),DARK)
    d.line(((173,26),(176,45),(193,45),(201,60),(206,58)),DARK,4,joint='curve')
    d.line((175,33,188,33),DARK,4)
    d.rectangle((231,24,240,42),DARK)
    d.rectangle((234,18,237,23),DARK)
    d.ellipse((266,21,275,30),DARK)
    d.ellipse((240,43,248,51),DARK)
    d.line(((269,33),(274,50),(274,66)),DARK,7,joint='curve')
    d.line(((267,35),(262,44),(250,45)),DARK,4,joint='curve')
    d.rectangle((239,52,265,56),DARK)
    d.rectangle((250,57,253,66),DARK)
    im.paste(strip.resize((144,42),Image.Resampling.LANCZOS),(12,46))


def destinations(im, d, x, y):
    for i,(ja,en,zh,ko,icon) in enumerate((
            ('到着','Arrivals','到达','도착','bags'),
            ('国際線乗り継ぎ','International Transfers','国际转机','국제선 환승','departure'))):
        v = y+48*i
        symbol(im, x, v, 41, icon, LIME, DARK)
        u = x+49
        legend(d,(u,v-1,u+154,v+17),ja,18,LIME,JA)
        legend(d,(u,v+18,u+156,v+30),en,13,LIME,FONT)
        legend(d,(u,v+32,u+55,v+42),zh,11,LIME,ZH)
        legend(d,(u+(33 if i==0 else 57),v+32,u+148,v+42),ko,11,LIME,KO)


def directions():
    output = {}
    im,d = canvas(472,94,DARK)
    arrow(d,29,27,-pi/4,20)
    title(d,(52,6,260,46),'24–25, 211–212',35,LIME,FONT)
    services(im)
    d.line((272,10,272,83),'#B3BA92',2)
    # In the project the 28–37 doors are international, beyond the divider.
    # Spell out the two domestic ranges, as on pop5_04 at the next junction.
    title(d,(290,7,399,43),'26–27',35,LIME,FONT)
    title(d,(290,51,399,87),'38–41',35,LIME,FONT)
    arrow(d,435,46,pi/4,27)
    output['way_rt_split'] = im

    im,d = canvas(504,106,DARK)
    arrow(d,33,52,-pi/4,25)
    destinations(im,d,66,8)
    d.line((273,9,273,96),'#B3BA92',2)
    title(d,(287,8,432,52),'24–25',44,LIME,FONT)
    title(d,(283,56,432,96),'211–212',37,LIME,FONT)
    arrow(d,469,52,pi/4,25)
    output['way_rt_return'] = im

    im,d = canvas(366,74,DARK)
    arrow(d,33,37,-pi/4,24)
    title(d,(62,7,173,67),'26–27',42,LIME,FONT)
    d.line((183,10,183,64),'#B3BA92',2)
    title(d,(193,7,298,67),'38–41',42,LIME,FONT)
    arrow(d,332,37,0,24)
    output['way_rt_south'] = im

    im,d = canvas(366,74,DARK)
    arrow(d,31,36,0,23)
    symbol(im,63,15,43,'bags',LIME,DARK)
    title(d,(113,7,191,39),'到着',30,LIME)
    title(d,(108,42,193,65),'Arrivals',20,LIME,FONT)
    d.line((203,10,203,64),'#B3BA92',2)
    title(d,(212,5,353,37),'国際線乗り継ぎ',23,LIME)
    title(d,(210,38,355,65),'International Transfers',16,LIME,FONT)
    output['way_rt_arrivals'] = im

    im,d = canvas(314,66,DARK)
    arrow(d,30,33,0,23)
    title(d,(58,5,158,61),'24–25',38,LIME,FONT)
    title(d,(173,5,302,61),'211–212',34,LIME,FONT)
    output['way_rt_bus'] = im
    return output


def marc(d, x, y, r):
    d.ellipse((x-r,y-r,x+r,y+r),fill='#D77753')
    # Continuous script counter and tail on the small circular +R medallion.
    def pt(s,t):
        return x+s*r, y+t*r
    def curve(a,b,c,e):
        def at(t):
            q=1-t
            return pt(*(q*q*q*a[k]+3*q*q*t*b[k]+3*q*t*t*c[k]+t*t*t*e[k] for k in (0,1)))
        d.line([at(i/32) for i in range(33)],WHITE,max(1,round(.052*r)),joint='curve')
    curve((-.75,.03),(-.55,-.66),(1.04,-.64),(.35,-.08))
    curve((.35,-.08),(.06,.15),(-.35,.61),(.90,.38))
    curve((-.42,.51),(-.28,.15),(-.12,-.18),(.02,-.33))
    for i in (0,1):
        d.line((pt(-.60-.11*i,.36-.11*(1-i)),pt(-.60+.11*i,.36+.11*(1-i))),WHITE,2)


def storefronts():
    out = {}
    im,d = canvas(384,86,METAL)
    for i,c in enumerate('関西旅日記'):
        x=6+i*75
        if i!=3:
            title(d,(x,6,x+72,80),c,70,'#F3FAFF',ROUND)
        else:
            d.rounded_rectangle((x+3,11,x+67,75),9,outline=WHITE,width=7)
            for u,color in ((26,'#D71960'),(42,'#00AADA')):
                d.ellipse((x+u-12,31,x+u+12,55),color)
            d.ellipse((x+30,33,x+38,53),'#492B84')
    out['lit_rt_tabi'] = im

    # As installed, the tall white letters sit above one narrow blue bar.
    # https://saitoshika-west.com/blog-entry-8334.html (IMG_7783 and 7788)
    im,d = canvas(316,70,METAL)
    title(d,(8,0,307,51),'LAWSON',64,WHITE,SERIF)
    d.rectangle((5,55,310,66),'#2970BB')
    d.rectangle((5,59,310,64),'#A4F0FF')
    out['lit_rt_lawson'] = im
    im,d=canvas(164,178,'#E5DBBF')
    for inset,color in ((0,'#194391'),(4,WHITE),(8,'#194391')):
        k=inset
        d.polygon(((5+k,17+k),(82,3+k),(159-k,17+k),(147-k,89),
                   (159-k,161-k),(82,175-k),(5+k,161-k),(17+k,89)),color)
    for title_text,y in (('LAWSON',24),('STATION',126)):
        title(d,(20,y,144,y+28),title_text,26,WHITE,SERIF)
    d.polygon(((64,55),(100,55),(96,67),(104,84),(104,119),(60,119),
               (60,84),(68,67)),WHITE)
    d.rectangle((64,54,100,59),'#D4E8EF')
    out['panel_rt_milk'] = im

    im,d = canvas(458,78,METAL)
    title(d,(7,5,89,69),'Japan',35,WHITE,SERIF)
    d.ellipse((98,7,162,71),'#CE1534')
    for x,y in ((122,31),(138,31),(130,20)):
        d.ellipse((x-6,y-6,x+6,y+6),WHITE)
    d.line((112,51,151,44),WHITE,3)
    d.line((113,58,151,48),WHITE,3)
    title(d,(171,4,449,72),'Traveling Restaurant',31,WHITE,SERIF)
    out['lit_rt_jtr'] = im

    im,d = canvas(358,80,METAL)
    d.line((6,59,48,59),'#392621',2)
    d.line((300,62,352,62),'#392621',2)
    title(d,(7,12,49,62),'大阪',19,INK)
    title(d,(301,23,352,66),'1946',19,INK,FONT)
    title(d,(51,3,297,76),'ぼてぢゅう',58,WHITE,ROUND)
    out['lit_rt_bote'] = im
    im,d=canvas(60,206,'#F6F0E9')
    for j,c in enumerate('ぼてぢゅう'):
        title(d,(7,5+j*38,53,44+j*38),c,35,INK,ROUND)
    d.rectangle((44,182,52,194),RED)
    out['print_rt_noren']=im

    im,d = canvas(379,68,'#47372F')
    marc(d,36,34,30)
    title(d,(74,7,371,61),'サンマルクカフェ',45,WHITE)
    out['lit_rt_marc'] = im
    im,d = canvas(100,100,'#D77753')
    marc(d,50,50,50)
    out['lit_rt_medallion'] = im
    return out


def gift_wrap():
    """Six gift sleeves, then cold drinks and snack packs. Same 6×3 UV grid."""
    sheet=Image.new('RGB',(396,252))
    names=('大阪','京菓','甘夏','抹茶','神戸','羊羹',
           '珈琲','ミルク','緑茶','天然水','ゆず','麦茶',
           '海苔','海老','レモン','珈琲','いちご','紅茶')
    tints=('A44131','B4786B','D4953E','577A55','305076','532D43',
           '533529','5585BB','5A7248','4E9AAB','B78121','8D602E',
           '2B4B46','DB7149','D9AD33','684C3D','D97172','AF432C')
    for i,label in enumerate(names):
        bg='#'+tints[i]
        ground,fg=(bg,PAPER) if i%3 else (PAPER,bg)
        im,d=canvas(66,84,ground)
        if i<6:
            for j in range(4):
                for u in range(-12,79,20):
                    x=u+10*(j%2)
                    y=12+7*j
                    d.arc((x-11,y-9,x+11,y+9),184,356,fg,1)
                    d.arc((x-8,y-6,x+8,y+6),184,356,GOLD,1)
            d.rectangle((3,36,62,71),fg)
            title(d,(8,39,57,67),label,22,ground,MINCHO)
            d.line((5,75,60,75),GOLD,2)
        elif i<12:
            d.rectangle((0,7,65,14),fg)
            d.ellipse((13,20,53,62),fg)
            title(d,(16,23,49,60),label,17,ground)
            d.rectangle((0,69,65,75),fg)
        else:
            for j in range(7):
                t=2*pi*j/7
                x=33+14*cos(t)
                y=29+10*sin(t)
                d.ellipse((x-10,y-7,x+10,y+7),GOLD,fg)
            title(d,(5,47,60,70),label,18,fg)
            for y in (7,76):
                d.line((3,y,62,y),fg)
        sheet.paste(im,((i%6)*66,(i//6)*84))
    return sheet


def croissant(d,x,y,r):
    for j in range(-3,4):
        a=j*.34
        u=x+sin(a)*r*.85
        v=y-cos(a)*r*.79
        w=r*(.253-.028*abs(j))
        h=w*1.47
        d.ellipse((u-w,v-h,u+w,v+h),'#B2642B','#874520')
        d.arc((u-w+1,v-h+1,u+w-1,v+h-1),176,322,'#FFD382',2)
    d.rectangle((x+int(r*.70),y-int(.32*r),x+int(.84*r),y-int(.23*r)),'#532C1D')


def menus():
    """Printed prices change. Keep only illustrated menu categories.

    KIX-specific dishes and the fine-line backgrounds at either end of
    the bank in https://botejyu.co.jp/shop_detail/shop_JTR/ and
    https://www.kansai-airport.or.jp/t1renovation/new_shop.html
    """
    out=Image.new('RGB',(540,312))
    names=(('とん玉','Okonomiyaki'), ('たこ焼','Takoyaki'), ('焼そば','Yakisoba'),
           ('チョコクロ','Chococro'), ('ブレンド','Blend coffee'), ('カフェラテ','Caffè latte'),
           ('かつ丼','Katsudon'), ('モダン焼','Modanyaki'))
    for i,(label,en) in enumerate(names):
        im,d=canvas(180,104,('#F6F4EF','#EFEEE7','#F7F5ED','#FBEDD4',
                            '#D4E7DF','#E5D6C5','#EDF1F1','#F9F2ED')[i])
        cafe=3<=i<=5
        d.rectangle((0,8,76,24),'#995C44' if cafe else INK)
        title(d,(1,9,75,22),'+R   CAFE' if cafe else '大阪名物',12,WHITE,FONT if cafe else JA)
        title(d,(4,29,79,55),label,18,INK)
        title(d,(4,55,79,75),en,12,INK,FONT)
        d.line((12,83,63,83),GOLD,2)
        x,y=129,55
        d.ellipse((x-46,y-37,x+46,y+37),'#978977')
        d.ellipse((x-46,y-40,x+46,y+34),'#FFFDFA' if cafe else '#333333')
        if i in (0,1,2,7):
            if i in (0,7):
                d.ellipse((90,24,168,83),'#CE7B2B')
                d.ellipse((93,26,165,80),'#8A391B')
            if i==7:
                for j in range(12):
                    d.line([(99+3*k,36+3*j+5*sin(k*.55+j)) for k in range(21)],
                           ('#D68955','#E99739','#A24C35')[j%3],3)
                d.ellipse((112,34,148,70),'#F6E4CA')
                d.ellipse((119,40,140,61),'#EA9A3C')
            if i==1:
                for j in range(8):
                    a,b=105+(j%3)*24+11*(j//6),31+(j//3)*20
                    d.ellipse((a-12,b-11,a+12,b+12),'#C76723','#723311')
                    d.arc((a-9,b-8,a+9,b+7),174,262,'#FFDF8A',3)
            if i==2:
                for j in range(25):
                    d.line([(95+3*k,32+1.7*j+4*sin(k*.6+j)) for k in range(23)],
                           ('#F0BD6B','#AE5926','#D89146')[j%3],2)
            if i<2:
                for k in range(6):
                    d.line([(100+j,33+7*k+3*sin(j/5+k)) for j in range(58)],'#FFE7BE',2)
            for j in range(32):
                u,v=x+28*cos(j*7.8)*sin(j*.77),y+21*sin(j*3.77)
                d.line((u,v,u+2,v-1),'#637A40',2)
        elif i==6:
            d.ellipse((89,20,168,84),'#F5D488','#873829',4)
            for j in range(6):
                u=96+10*j
                v=28+3*abs(j-2)
                d.rounded_rectangle((u,v,u+10,104-v),4,'#9C461C','#6F3119')
                d.line((u+3,v+3,u+4,94-v),'#EDAF44',3)
            for j in range(12):
                u,v=128+30*cos(j*3.7),54+17*sin(j*.66)
                d.line((u,v,u-6,v+4),'#547343',2)
        elif i==3:
            croissant(d,x,72,42)
        else:
            d.ellipse((147,41,165,63),outline='#CAAB8B',width=5)
            d.ellipse((100,27,155,83),'#CC9D74')
            d.ellipse((100,23,155,74),'#FFFEFC')
            d.ellipse((103,26,152,70),'#61361D' if i==4 else '#C99662')
            for j in range(3):
                r=15-j*4
                d.arc((128-r,48-r,128+r,48+r),12,170,'#D2A177' if i==4 else WHITE,2)
        out.paste(im,((i%3)*180,(i//3)*104))
    im,d=canvas(180,104,'#EDF1F7')
    for j in range(18):
        a=(113*j%178,103*j%98)
        d.line((a,((29*j+72)%199,(49*j+27)%105)),'#BBC7D8',1)
    out.paste(im,(360,208))
    return out.resize((432,252),Image.Resampling.LANCZOS)


def prints():
    sheet=Image.new('RGB',(384,132))
    for i,caption in enumerate(('チョコクロ','カフェラテ','大阪','お好み焼')):
        bg=('#EBDEBC','#D6E4E0','#F5F1E5','#842F1F')[i]
        im,d=canvas(96,132,bg)
        if i==0:
            croissant(d,47,86,38)
        elif i==1:
            d.ellipse((13,22,83,89),'#FAF5E7')
            d.ellipse((20,28,76,84),'#AB713C')
            for j in range(5):
                r=21-j*4
                d.arc((48-r,51-r,48+r,51+r),15,166,PAPER,2)
        elif i==2:
            title(d,(12,8,83,55),'ぼて',33,INK,ROUND)
            title(d,(4,55,90,88),'ぢゅう',29,INK,ROUND)
            d.ellipse((74,77,87,90),RED)
        else:
            d.ellipse((7,18,89,88),'#DC9047','#ECC6A2',3)
            d.ellipse((13,24,83,82),'#6E371F')
            for j in range(6):
                d.line([(19+k,36+j*7+2*sin(j+k*.52)) for k in range(60)],PAPER,2)
        title(d,(4,94,92,123),caption,17,INK if i!=3 else PAPER)
        sheet.paste(im,(i*96,0))
    return sheet


def marquees():
    # Backlit shelf headers, in two rows above the actual shelf product families.
    sheet=Image.new('RGB',(464,64))
    for i,caption in enumerate(('大阪みやげ','京都銘菓','神戸のお菓子','宇治の抹茶',
                                'チョコレート','冷たい飲み物','RECOMMEND','お弁当')):
        ground,fg=(PAPER,INK) if i%3!=1 else ('#442E26',PAPER)
        im,d=canvas(116,32,ground)
        d.line((9,26,107,26),GOLD,1)
        title(d,(5,2,111,24),caption,16,fg,FONT if i==6 else JA)
        sheet.paste(im,((i%4)*116,(i//4)*32))
    return sheet


def signs():
    panels=directions() | storefronts() | {
        'print_rt_wrap':gift_wrap(), 'lcd_rt_menu':menus(),
        'print_rt_poster':prints(), 'lit_rt_valance':marquees(),
    }
    return {'dom_'+key:im for key,im in panels.items()}
