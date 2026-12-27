"""Original railway and landside wayfinding art. System fonts are rasterised locally.
Signs indicate directions and facilities only, without live times or fares.
"""
from functools import lru_cache
from glob import glob
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
from PIL import Image, ImageDraw, ImageFont

INK, PAPER = '#10253c', '#fbfbf7'
YELLOW, BLUE, RED = '#ffdb52', '#005da9', '#b32a2c'
JP = glob('/System/Library/Fonts/*角* W6.ttc')[0]
EN = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'
EN_REGULAR = '/System/Library/Fonts/Supplemental/Arial.ttf'
NARROW = '/System/Library/Fonts/Supplemental/Arial Narrow.ttf'
JP_MEDIUM = glob('/System/Library/Fonts/*角* W5.ttc')[0]
KO = '/System/Library/Fonts/AppleSDGothicNeo.ttc'
ZH = '/System/Library/Fonts/STHeiti Medium.ttc'


@lru_cache(maxsize=32)
def typeface(path, n):
    return ImageFont.truetype(path, n)


def label(d, bounds, text, color=PAPER, language=JP, align='center'):
    """Optically centre Japanese or Latin text using actual glyph extents."""
    x, y, x1, y1 = bounds
    size = int((y1 - y) * 1.15)
    while size > 6:
        f = typeface(language, size)
        l, t, r, b = d.textbbox((0, 0), text, font=f)
        width, height = r - l, b - t
        if width <= x1 - x and height <= y1 - y:
            break
        size = max(6, int(size * .96 * min((x1 - x) / width, (y1 - y) / height)))
    xx = x - l if align == 'left' else x - l + (x1 - x - width) / 2
    d.text((xx, (y + y1 - height) / 2 - t), text, fill=color, font=f)


def wayfinding(airport):
    """The original station-side navy/white family survives at the JR office.
    Keep the newer terminal's sign system on its own side of the bridge.
    """
    im=Image.new('RGB',(2640,500),'#162b45')
    d=ImageDraw.Draw(im)
    d.polygon([(197+x,250+y) for x,y in (
        (0,-134),(118,-16),(85,17),(23,-47),(23,134),
        (-23,134),(-23,-47),(-85,17),(-118,-16))],PAPER)
    d.line((389,56,389,444),'#89949c',4)
    d.rounded_rectangle((476,84,808,416),15,fill=PAPER)
    if airport:
        label(d,(495,147,789,355),'T1',INK,EN)
        lines='第1ターミナル','Terminal 1'
    else:
        d.rounded_rectangle((542,126,742,330),39,fill=INK)
        d.rounded_rectangle((566,175,718,250),9,fill=PAPER)
        d.line((606,152,678,152),PAPER,9)
        d.line((642,171,642,252),INK,7)
        for x,s in ((584,-1),(700,1)):
            d.ellipse((x-12,278,x+12,302),PAPER)
            d.line((x,321,x+37*s,375),INK,17)
        d.line((573,349,711,349),INK,12)
        lines='関西空港駅','Kansai-airport Station'
    label(d,(901,55,2572,239),lines[0],PAPER,JP_MEDIUM,'left')
    label(d,(908,295,2574,423),lines[1],PAPER,EN,'left')
    return im.resize((1320,250),Image.Resampling.LANCZOS)


def rail_mark(d,x,y,scale,color):
    # Keep all rail pictograms tied to the same JR West master used by the relief.
    from railway import jr
    d.polygon([(x+scale*u,y+scale*v) for u,v in jr()],color)


def forecourt_art():
    """Two independent sides of the island at the D/E split.
    Diagram is fitted to the 19 July 2026 view. Keep the unresolvable fine
    print off the map. Side identifiers on the sliding entrances are inferred.
    """
    from counter_screens import kix
    from math import sin,cos,pi
    art={}
    def start(w,h,col):
        nonlocal im,d
        im=Image.new('RGB',(w,h),col)
        d=ImageDraw.Draw(im)
    def finish(key,w,h):
        art['st_'+key]=im.resize((w,h),Image.Resampling.LANCZOS)
    def plane(cx,cy,size,col,turn=1):
        points=[(-42,9),(-8,2),(-28,-19),(-18,-21),(8,0),(27,-3),(32,-15),
                (37,-16),(39,4),(-37,17),(-43,16)]
        d.polygon([(cx+turn*size*x/100,cy+size*y/100) for x,y in points],col)
    im=d=None
    # Yellow pictograms on black, seen on both faces of the two central
    # canopies. Do not substitute the JR hall's separate navy sign family.
    dark,cream='#101218','#f0e669'
    def arrow(x,y,angle):
        d.polygon([(x+u*cos(angle)-v*sin(angle),y+u*sin(angle)+v*cos(angle))
                   for u,v in ((0,-100),(85,-15),(85,24),(17,-45),(17,100),
                               (-17,100),(-17,-45),(-85,24),(-85,-15))],cream)
    def icon(x,y,tag,c1,c2):
        if tag in ('T1','T2'):
            label(d,(x-77,y-54,x+77,y+57),tag,c2,EN)
        if tag=='bed':
            d.ellipse((x-69,y-42,x-34,y-7),c2)
            d.rounded_rectangle((x-29,y-23,x+63,y+11),8,c2)
            d.line((x-74,y-61,x-74,y+59),c2,10)
            d.line((x+68,y-35,x+68,y+59),c2,10)
            d.line((x-74,y+21,x+68,y+21),c2,16)
        if tag=='meal':
            d.line((x-73,y+64,x+57,y-66),c2,10)
            d.ellipse((x+5,y-62,x+60,y-7),c2)
            d.line((x-48,y-38,x+60,y+70),c2,10)
            for k in (-1,0,1):
                d.line((x-64-k*13,y-59+k*13,x-34-k*13,y-29+k*13),c2,6)
            d.line((x-25,y-46,x-51,y-20),c2,10)
        if tag in ('bus','train'):
            d.rounded_rectangle((x-51,y-66,x+51,y+38),17,c2)
            d.rounded_rectangle((x-41,y-40,x+41,y+1),5,c1)
            d.line((x-19,y-53,x+19,y-53),c1,6)
            for s in (-1,1):
                cx=x+31*s
                d.ellipse((cx-8,y+11,cx+8,y+27),c1)
                if tag=='bus':d.rounded_rectangle((cx-9,y+30,cx+9,y+53),6,c2)
                else:d.line((cx,y+30,cx+20*s,y+63),c2,8)
            if tag=='train':
                d.line((x,y-43,x,y+1),c2,5)
                d.line((x-42,y+51,x+42,y+51),c2,5)
    start(2580,320,dark)
    arrow(206,160,0)
    d.rectangle((357,42,592,277),cream)
    label(d,(380,88,577,237),'T1',dark,EN)
    for k,x in enumerate((762,1063)):
        d.ellipse((x-121,39,x+121,281),cream)
        shape=((-83,-36),(-30,-24),(45,-33),(70,-29),(14,-8),(61,6),(89,-9),
               (96,-8),(78,21),(-90,-21),(-95,-27)) if not k else (
               (-93,19),(-29,-5),(27,-59),(37,-59),(12,-17),(57,-26),(79,-55),
               (87,-54),(83,-17),(-83,35),(-91,32))
        d.polygon([(x+a,160+b) for a,b in shape],dark)
        d.line((x-81 if k else x-39,239,x+39 if k else x+81,239),dark,9)
    # Station side, above the two public decks. The paired pictograms at
    # right lead to the inter-terminal coach and the ferry connection.
    label(d,(1246,41,1710,128),'国内線',cream,JP,'left')
    label(d,(1246,142,1734,218),'Domestic',cream,EN,'left')
    label(d,(1246,237,1478,275),'国内航线',cream,ZH,'left')
    label(d,(1515,237,1728,275),'국내선',cream,KO,'left')
    for x,jp,en in ((1914,'バスのりば','Bus'),(2212,'高速船','High-speed Ferry')):
        d.rectangle((x-100,39,x+100,232),cream)
        if x==1914:
            icon(x,149,'bus',cream,dark)
            d.line((x-69,71,x+69,71),dark,10)
            d.line((x,75,x,94),dark,6)
        else:
            d.polygon([(x-78,157),(x+63,146),(x+45,180),(x-58,180)],dark)
            d.rectangle((x-44,124,x+32,151),dark)
            d.rectangle((x-24,99,x+14,133),dark)
            d.rectangle((x-3,71,x+1,115),dark)
            for u in range(x-70,x+75,25):
                d.arc((u,179,u+25,196),0,180,dark,width=6)
        label(d,(x-107,239,x+107,261),jp,cream,JP)
        label(d,(x-140,268,x+140,295),en,cream,EN)
    finish('bridge',1290,160)
    start(2580,320,dark)
    arrow(113,160,-pi/2)
    arrow(816,160,0)
    arrow(2467,160,pi/2)
    for x,text,where in ((329,'1・3',460),(2251,'2・4',1892)):
        d.ellipse((x-102,58,x+102,262),cream)
        label(d,(x-67,90,x+65,228),'P',dark,EN)
        label(d,(where,112,where+205,213),text,cream,JP)
    for x,tag in zip((1034,1276,1518,1760),('T2','bed','bus','train')):
        d.rectangle((x-100,42,x+100,242),cream)
        icon(x,142,tag,cream,dark)
    finish('bridge_back',1290,160)
    navy='#0e2861'
    start(2400,460,navy)
    for x in (364,2036):
        d.line((x,0,x,460),PAPER,22)
    for k,(x,caption) in enumerate(((175,'1・3'),(2225,'2・4'))):
        cx=x-69 if not k else x+69
        d.ellipse((cx-79,23,cx+79,181),PAPER)
        label(d,(cx-66,42,cx+66,157),'P',navy,EN)
        label(d,(x+25 if not k else x-150,98,x+150 if not k else x-25,157),caption,PAPER,JP)
        label(d,(cx-90,201,cx+90,229),'駐車場',PAPER)
        label(d,(cx-95,234,cx+95,262),'Parking',PAPER,EN)
        a=k*2-1
        d.polygon([(x+a*i,354+j) for i,j in [(-87,-12),(31,-12),(-13,-61),(21,-61),(94,0),
                       (21,61),(-13,61),(31,12),(-87,12)]],PAPER)
    for i,tag in enumerate(('T2','bed','meal','bus','train')):
        x=558+i*224
        d.rounded_rectangle((x-92,25,x+92,197),9,PAPER)
        tag1,tag2=(('ターミナル','Terminal 2'),('ホテル','Hotel'),('レストラン','Restaurant'),
                   ('バスのりば','Bus'),('鉄道','Railways'))[i]
        icon(x,111,tag,PAPER,navy)
        label(d,(x-105,209,x+105,242),tag1,PAPER)
        label(d,(x-109,249,x+109,278),tag2,PAPER,EN)
    d.rectangle((1536,25,1928,197),PAPER)
    rail_mark(d,1562,55,3.5,BLUE)
    d.polygon([(1758,119),(1820,47),(1813,147)],'#ff7314')
    d.polygon([(1828,47),(1892,110),(1887,149),(1824,117)],'#ff9622')
    label(d,(1540,149,1737,180),'JR西日本',BLUE)
    label(d,(1738,149,1913,180),'NANKAI',BLUE,EN)
    d.rounded_rectangle((468,305,1316,389),39,outline=PAPER,width=4)
    label(d,(503,323,1280,369),'エアロプラザ   AEROPLAZA',PAPER,JP_MEDIUM)
    d.polygon([(1448+i,369+j) for i,j in ((-12,72),(-12,-18),(-65,27),(-65,-7),(0,-72),(65,-7),(65,27),(12,-18),(12,72))],PAPER)
    finish('parking',1200,230)
    start(1200,108,'#222832')
    glyph=kix('#222832',True)
    im.paste(glyph.crop((0,0,round(glyph.width*.255),glyph.height)).resize((86,103),Image.Resampling.LANCZOS),(48,3))
    label(d,(155,19,1168,87),'K A N S A I   A I R P O R T S','#dac699',EN)
    finish('board_name',600,54)

    start(1920,682,'#273753')
    for i in range(682):
        t=i/682
        d.line((0,i,1919,i),fill=(int(15+190*t*t),int(51+167*t),int(152+79*t)))
        d.line((388,i,1531,i),fill=(int(30+51*t),int(43+84*t),int(65+102*t)))
    d.rectangle((388,437,1531,681),'#bebaae')
    d.polygon([(390,184),(622,78),(1287,78),(1529,184),(1400,254),(514,254)],'#a4bcb4')
    d.polygon([(442,189),(612,96),(1303,96),(1478,189)],'#ecdeb5')
    d.rectangle((482,165,1438,208),'#eedfc4')
    for i,c in enumerate('ABCDEFGH'):
        x=568+i*111
        d.polygon([(x-20,169),(x+5,126),(x+42,126),(x+20,169)],'#b03645')
        label(d,(x-10,100,x+44,159),c,PAPER,EN)
    for i in range(3):
        u=960+(i-1)*314
        v=960+(i-1)*467
        d.rectangle((u-100,212,u+100,266),'#faf2c5')
        for side in (-1,1):
            d.line((u+side*42,247,v+side*54,442),'#d6d4aa',26)
            d.line((u+side*42,247,v+side*54,442),'#75b1c3',13)
        d.rectangle((u-51,239,u+51,265),'#415c77')
    d.line((415,447,1492,447),'#75b1c3',15)
    d.ellipse((889,438,1031,559),'#173979')
    label(d,(900,463,1020,496),'現在地')
    label(d,(896,499,1024,526),'You are here',PAPER,EN)
    label(d,(555,13,1360,60),'第1ターミナル   Terminal 1',PAPER)
    d.rectangle((388,575,1531,671),'#edf2ed')
    for i,c in enumerate(('国際線 出発','国内線 出発','ターミナル 1')):
        u=388+i*381
        label(d,(u+18,585,u+353,625),c,navy)
        label(d,(u+14,632,u+363,662),('International Departures','Domestic Departures','Terminal 1')[i],navy,EN)
    for side in (-1,1):
        x=960+side*766
        d.rounded_rectangle((x-89,117,x+89,302),12,PAPER)
        plane(x,192,150,navy,-side)
        d.line((x-73,270,x+73,270),navy,8)
        label(d,(x-114,367,x+114,454),'A~D' if side<0 else 'E~H',PAPER,EN)
        for j in range(4):
            k=x+(j-1.5)*87
            d.polygon([(k+a*side,551+b) for a,b in ((-43,-52),(1,-52),(46,0),(1,52),(-43,52),(1,0))],PAPER)
    finish('board',1056,375)
    start(240,214,'#eff1e7')
    label(d,(19,35,219,174),'T1','#426651',EN)
    finish('terminal',120,107)
    for k in 'ABCDEFGH':
        start(202,616,'#91b9a6')
        label(d,(9,29,191,168),'2F','#284338',EN)
        label(d,(12,216,190,422),k,'#284338',EN)
        finish('door'+k,101,308)

    start(396,334,'#f7f6ef')
    ink='#283132'
    label(d,(13,13,382,72),'手紙・はがき',ink)
    label(d,(31,77,365,103),'Letters and Postcards',ink,EN)
    d.rectangle((0,113,395,134),'#af222f')
    label(d,(18,144,376,186),'取 集 時 刻',ink)
    for i,day in enumerate(('平日','土曜','休日')):
        l=i*126+10
        label(d,(l,197,l+122,225),day,ink)
        for j,t in enumerate(('14:10','16:55')):
            label(d,(l,235+j*41,l+122,271+j*41),t,ink,EN)
        if i:d.line((l,195,l,321),'#60595a',2)
    finish('post',198,167)
    import station_windows,rail_print
    art.update(station_windows.panels())
    art.update(rail_print.panels())
    import yukata,poster
    art.update(yukata.panels())
    art.update(poster.panels())
    # Printed on walnut just above the two translucent panels. The sign
    # fills the timber header without an additional frame around the text.
    walnut='#775036'
    start(928,400,walnut)
    glyph=kix(walnut,True)
    im.paste(glyph.crop((0,0,round(glyph.width*.255),glyph.height)).resize((118,144),Image.Resampling.LANCZOS),(225,159))
    label(d,(199,81,729,134),'Shaping a New Journey',PAPER,EN)
    label(d,(368,160,674,223),'K A N S A I',PAPER,EN,'left')
    label(d,(368,235,715,298),'A I R P O R T S',PAPER,EN,'left')
    finish('crest',348,150)

    # The green running man has its own small surface ahead of the girder.
    start(300,300,'#009763')
    d.rectangle((66,34,196,261),PAPER)
    d.rectangle((110,62,192,258),'#009763')
    d.rectangle((0,252,299,270),PAPER)
    d.ellipse((135,68,173,106),PAPER)
    for points,t in ((((95,137),(128,113),(192,160),(229,158)),14),
                     (((136,116),(168,131),(145,180)),26),
                     (((109,248),(148,177),(202,198),(217,172)),19)):
        d.line(points,PAPER,t,joint='curve')
    finish('exit',128,128)

    start(1380,320,dark)
    arrow(143,158,-3*pi/4)
    d.rectangle((287,40,492,249),cream)
    d.rectangle((523,40,728,249),cream)
    for u,v in ((386,107),(442,141)):
        d.ellipse((u-14,v-27,u+14,v+1),dark)
        d.line((u,v+11,u-18,v+52,u+6,v+97),dark,18)
        d.line((u-12,v+46,u-40,v+87),dark,15)
        d.line((u-9,v+29,u+16,v+46),dark,12)
    d.line((312,126,333,181,441,213),dark,8)
    d.rounded_rectangle((556,126,697,181),14,dark)
    d.polygon(((564,134),(584,92),(669,92),(689,134)),dark)
    d.polygon(((578,123),(591,101),(661,101),(675,123)),cream)
    for u in (574,679):
        d.ellipse((u-9,137,u+9,155),cream)
        d.rounded_rectangle((u-9,169,u+9,200),6,dark)
    label(d,(768,47,1273,145),'一般車',cream,JP,'left')
    label(d,(768,171,1273,251),'Cars',cream,EN,'left')
    finish('cars',552,128)
    return art



def aero(direction):
    """Distinct overhead direction to T2 and identification on the return portal."""
    im=Image.new('RGB',(1380,268),'#162b45' if direction else '#272d32')
    d=ImageDraw.Draw(im)
    if direction:
        d.polygon([(111+x,133+y) for x,y in ((0,-74),(65,-9),(47,10),(13,-23),
                                             (13,74),(-13,74),(-13,-23),(-47,10),(-65,-9))],PAPER)
        d.rounded_rectangle((209,47,383,221),8,PAPER)
        label(d,(222,80,370,186),'T2',INK,EN)
        label(d,(433,38,1334,117),'第2ターミナル 連絡バス',PAPER,JP_MEDIUM,'left')
        label(d,(435,153,1336,216),'Shuttle Bus to Terminal 2',PAPER,EN,'left')
    else:
        for j in range(3):
            d.line(((58,131+j*19),(108,93+j*19),(165,92+j*19),
                    (226,60+j*19),(265,29+j*19)),PAPER,9)
        label(d,(290,37,1322,151),'AEROPLAZA',PAPER,EN)
        label(d,(300,191,1310,233),'エアロプラザ',PAPER,JP_MEDIUM)
    return im


def operator(jr):
    """Continuous gate enamel. In nkh_3 the name occupies a short central bay,
    with destination blocks either side and narrower lettering than a road sign.
    """
    w,h=3328,134
    im=Image.new('RGB',(w,h))
    d=ImageDraw.Draw(im)
    # Dull enamel follows the silver shell. Keep the daylight gradient in
    # the material response so adjacent panel joints can reflect different light.
    d.rectangle((0,0,w,h),'#125b91' if jr else '#a23b31')
    # Keep the panel breaks in the destination blocks off the centre mark.
    for x in range(w//8,w,w//8):
        if x!=w//2:
            d.line((x,0,x,h),'#0b3355' if jr else '#641e1c',2)
            d.line((x+2,0,x+2,h),'#446f91' if jr else '#a96555')
    if jr:
        x,y=w//2-65,26
        rail_mark(d,x,y,3.,PAPER)
        label(d,(x,107,x+131,125),'JR西日本',PAPER,JP_MEDIUM)
        # Photo of the original JR hood. The left bay names the line and
        # the next panel lists destinations in the order seen from gate B.
        label(d,(141,21,743,66),'JR線のりば',PAPER,JP_MEDIUM)
        label(d,(141,75,743,109),'JR Line',PAPER,EN_REGULAR)
        label(d,(842,19,1580,56),'京都・新大阪・大阪・天王寺方面',PAPER,JP_MEDIUM,'left')
        label(d,(842,76,1581,102),'for Kyoto, Shin-Osaka, Osaka, Tennoji',PAPER,EN_REGULAR,'left')
        label(d,(2073,25,2887,64),'JR線のりば',PAPER,JP_MEDIUM)
        label(d,(2073,71,2887,109),'JR Line',PAPER,EN_REGULAR)
    else:
        # Two separate folds, as seen on the front of the red canopy.
        x=w//2-155
        d.polygon([(x,72),(x+37,24),(x+27,110),(x,91)],PAPER)
        d.polygon([(x+40,24),(x+71,64),(x+65,101),(x+35,68)],'#e6e7e4')
        label(d,(x+87,30,x+326,105),'NANKAI',PAPER,NARROW)
        # Keep the changes of script on separate lines, matching the photograph.
        for x in (53,2934):
            label(d,(x,16,x+330,50),'南海のりば',PAPER,JP_MEDIUM)
            label(d,(x,58,x+330,81),'NANKAI',PAPER,EN)
            label(d,(x+51,91,x+166,114),'南海电铁',PAPER,ZH)
            label(d,(x+176,91,x+265,114),'난카이',PAPER,KO)
        for x in (438,2101):
            label(d,(x,13,x+787,50),'なんば・新今宮・天下茶屋・和歌山市（泉佐野のりかえ）方面',
                  PAPER,JP_MEDIUM,'left')
            label(d,(x,56,x+787,77),'for NAMBA, SHIN-IMAMIYA, TENGACHAYA, WAKAYAMASHI (change at IZUMISANO)',
                  PAPER,EN_REGULAR,'left')
            label(d,(x,82,x+787,100),'난바 · 신이마미야 · 덴가차야 · 와카야마시 (이즈미사노 환승) 방면',
                  PAPER,KO,'left')
            label(d,(x,104,x+787,120),'难波、新今宫、天下茶屋、和歌山市（泉佐野换乘）方向',
                  PAPER,ZH,'left')
    return im


def fare_panel(jr):
    """Principal destinations only. No fare amounts or invented intermediate stops."""
    im=Image.new('RGB',(1024,528),'#f5f4ec')
    d=ImageDraw.Draw(im)
    accent='#105f9d' if jr else '#ae3336'
    branch='#36796b'
    d.rectangle((0,0,1024,81),accent)
    label(d,(21,17,624,61),'運賃のご案内',PAPER,JP_MEDIUM,'left')
    label(d,(629,24,999,58),'JR   Fare Guide' if jr else 'NANKAI   Fare Guide',PAPER,EN)
    label(d,(24,98,600,129),'主要駅  /  Main stations',INK,JP_MEDIUM,'left')
    d.line((22,142,1002,142),'#aaa99e',2)
    # Rinku Town is followed by the operator-specific junction. Keep the
    # Osaka and Wakayama destinations on different sides of that junction.
    end=951 if jr else 919
    d.line((93,230,end,230),accent,12)
    d.line((428,230,568,367,862,367),branch,10)
    stops=[(93,'関西空港','Kansai-airport'),(253,'りんくうタウン','Rinku-town'),
           (428,'日根野','Hineno') if jr else (428,'泉佐野','Izumisano')]
    stops+=([(584,'天王寺','Tennoji'),(710,'大阪','Osaka'),
             (825,'新大阪','Shin-Osaka'),(951,'京都','Kyoto')] if jr else
            [(604,'天下茶屋','Tengachaya'),(772,'新今宮','Shin-Imamiya'),(919,'なんば','Namba')])
    for i,(x,ja,en) in enumerate(stops):
        w=79 if i<4 or not jr else 59
        d.ellipse((x-14,216,x+14,244),PAPER,accent,6)
        label(d,(x-w,161,x+w,203),ja,INK,JP_MEDIUM)
        tx=x-48 if i==2 else x
        w=58 if i==2 else 72 if i<4 or not jr else 56
        label(d,(tx-w,260,tx+w,284),en,INK,EN_REGULAR)
    d.ellipse((848,353,876,381),PAPER,branch,6)
    label(d,(731,301,994,338),'和歌山' if jr else '和歌山市',INK,JP_MEDIUM)
    label(d,(719,387,1000,410),'Wakayama' if jr else 'Wakayamashi',INK,EN_REGULAR)
    d.line((23,426,1002,426),'#aaa99e',2)
    label(d,(23,455,655,491),'詳しい運賃は券売機でご確認ください',INK,JP_MEDIUM,'left')
    label(d,(683,455,999,491),'See ticket machines',INK,EN_REGULAR)
    return im.resize((512,264),Image.Resampling.LANCZOS)


def departures(jr):
    """Destinations with platform numbers, never a fabricated live schedule."""
    im=Image.new('RGB',(400,131),'#0e1721')
    d=ImageDraw.Draw(im)
    label(d,(10,6,159,30),'発車ご案内',PAPER,JP,'left')
    label(d,(235,10,388,31),'Departures',PAPER,EN)
    # The station diagram identifies each operator's pair of tracks, without
    # assigning a particular departure to either one.
    pf='3 · 4' if jr else '1 · 2'
    for i,(typ,dest) in enumerate(
        [('特急','京都　Kyoto'),('関空快速','大阪　Osaka')] if jr else
        [('特急','なんば　Namba'),('空港急行','なんば　Namba')]):
        y=i*43+39
        d.rectangle((8,y,108,y+36),('#185c8c','#ba5a16')[i])
        label(d,(11,y+3,105,y+33),typ)
        label(d,(126,y+5,338,y+30),dest,'#e4f5d6',JP,'left')
        label(d,(341,y+5,391,y+30),pf,'#ffce72',EN)
    return im.resize((392,128),Image.Resampling.LANCZOS)


def lines_panel():
    """Principal destinations on two routes, laid out as a diagram, not a basemap."""
    im=Image.new('RGB',(336,456),'#f2f1e9')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,335,32),'#463d3d')
    label(d,(10,6,326,27),'主要路線図　　 Rail network')
    # Pale water and an irregular shoreline under the two rail lines.
    d.polygon(((0,73),(75,73),(59,131),(82,166),(67,206),
               (117,258),(96,299),(146,334),(116,358),(0,358)),'#c6dde2')
    d.line(((0,212),(174,198),(199,161),(326,144)),'#c6dde2',5)
    d.line(((276,32),(257,91),(281,129),(305,229),(296,305),(270,356)),'#c6dde2',6)
    d.line(((36,308),(122,308),(158,273),(158,182),(219,112),(219,56)),BLUE,5)
    d.line(((36,315),(125,315),(151,290),(151,154),(127,129),(127,96)),RED,5)
    for x,y,text,right,c in (
        (219,56,'京都',True,BLUE),(219,92,'新大阪',True,BLUE),
        (209,123,'大阪',True,BLUE),(127,96,'なんば',False,RED),
        (150,155,'新今宮',False,RED),(158,185,'天王寺',True,BLUE),
        (151,203,'天下茶屋',False,RED),(151,248,'泉佐野',False,RED),
        (158,272,'日根野',True,BLUE),(117,311,'りんくうタウン',True,INK),
        (36,311,'関西空港',False,INK)):
        d.ellipse((x-5,y-5,x+5,y+5),PAPER,c,2)
        w=min(118,len(text)*14)
        if x==36:
            label(d,(5,325,82,344),text,INK)
        elif y==311:
            label(d,(x-30,327,x+98,345),text,INK)
        else:
            l=x+10 if right else x-10-w
            label(d,(l,y-8,l+w,y+8),text,INK)
    for j,(title,c) in enumerate((('JR 西日本　JR WEST',BLUE),('南海電鉄　NANKAI',RED))):
        y=375+28*j
        d.line((24,y,79,y),c,6)
        d.ellipse((46,y-6,58,y+6),PAPER,c,2)
        label(d,(97,y-10,321,y+10),title,INK,JP,'left')
    d.line((15,423,320,423),'#adad9e',2)
    label(d,(16,429,316,448),'関西空港駅　Kansai-airport Station',INK)
    return im


def counter_screen():
    """Static, idle customer display at the staffed window."""
    im=Image.new('RGB',(492,284),'#e6edeb')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,492,65),'#24435c')
    label(d,(18,16,224,48),'関西空港駅',PAPER,JP_MEDIUM,'left')
    label(d,(229,22,479,49),'Kansai-airport Station',PAPER,EN_REGULAR)
    d.line((0,68,492,68),'#5ba397',5)
    label(d,(27,103,465,156),'いらっしゃいませ',INK,JP_MEDIUM)
    label(d,(27,178,465,212),'Welcome',INK,EN_REGULAR)
    d.line((26,251,466,251),'#94acb2',2)
    return im.resize((246,142),Image.Resampling.LANCZOS)


def reader_art():
    """Passenger-side markings. Avoid small separate geometry for printed labels."""
    art={}
    im=Image.new('RGB',(90,80),'#11364e')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((2,2,87,77),11,outline='#4bb7c3',width=3)
    d.ellipse((16,10,74,68),fill='#194f6f',outline='#a1e7eb',width=4)
    label(d,(24,29,65,50),'IC','#e3fbf7',EN)
    art['st_ic']=im
    im=Image.new('RGB',(284,66),'#e5e7df')
    d=ImageDraw.Draw(im)
    for i,(jp,en,c) in enumerate((('硬貨','Coins','#455c73'),('紙幣','Bills','#2a6658'))):
        x=142*i
        d.rounded_rectangle((x+3,3,x+138,62),5,c)
        label(d,(x+12,8,x+75,34),jp)
        label(d,(x+10,40,x+76,55),en,PAPER,EN)
        if not i:
            d.ellipse((x+82,12,x+125,55),PAPER)
            d.ellipse((x+87,17,x+120,50),outline=c,width=2)
            label(d,(x+94,22,x+114,44),'¥',c,EN)
        else:
            d.rectangle((x+77,16,x+130,52),outline=PAPER,width=3)
            d.ellipse((x+94,24,x+112,43),PAPER)
    art['st_tender']=im
    im=Image.new('RGB',(224,42),'#ece9df')
    d=ImageDraw.Draw(im)
    label(d,(5,6,99,35),'きっぷ',INK)
    label(d,(103,10,217,33),'Tickets',INK,EN)
    art['st_out']=im
    return art


def atm_art():
    """Static language screen and nearby exchange notice. No rates or brands."""
    art={}
    im=Image.new('RGB',(340,76),'#e8edea')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((9,6,74,70),7,INK)
    d.rectangle((17,15,66,21),PAPER)
    d.polygon([(24,24),(59,24),(55,61),(20,61)],PAPER)
    label(d,(27,29,53,55),'¥',INK,EN)
    label(d,(98,10,317,65),'ATM',INK,EN)
    art['st_atm']=im
    im=Image.new('RGB',(264,162),'#c3d8df')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,263,43),'#1f4461')
    label(d,(11,8,134,34),'ようこそ')
    label(d,(158,12,253,32),'Welcome',PAPER,EN)
    for i,(text,font) in enumerate((('日本語',JP),('English',EN),('中文',ZH),('한국어',KO))):
        x,y=10+125*(i%2),52+52*(i//2)
        d.rounded_rectangle((x,y,x+116,y+44),6,'#eff3ee',outline='#7d9ba4',width=2)
        label(d,(x+8,y+10,x+109,y+33),text,INK,font)
    art['st_atm_lcd']=im
    im=Image.new('RGB',(112,168),'#ecefe8')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,111,36),'#194a67')
    label(d,(5,5,106,31),'外貨両替')
    for i,m in enumerate(('¥','$')):
        x,y=(8,49) if i==0 else (48,72)
        d.ellipse((x,y,x+54,y+54),('#207b77','#365675')[i],outline=PAPER,width=2)
        label(d,(x+11,y+11,x+43,y+43),m,PAPER,EN)
    label(d,(4,132,107,144),'Currency',INK,EN)
    label(d,(4,148,107,162),'Exchange',INK,EN)
    art['st_exchange']=im
    return art


def till_art():
    """Small original prints behind the ticket screen and waiting-area literature."""
    result={'st_network':lines_panel(), 'st_counter':counter_screen()}
    # One set of original city posters, reused on the divider, on cabinet
    # sides and on the small fold-outs that face the ticket-office queue.
    for i,(word,jp,ground,sky,sun) in enumerate((
        ('OSAKA','大阪','#184965','#92b9bf','#f7d791'),
        ('KYOTO','京都','#8a383a','#d49478','#ffe4b4'),
        ('KIX','関西空港','#185857','#76aeae','#e5ddac'))):
        im=Image.new('RGB',(320,480),ground)
        d=ImageDraw.Draw(im)
        d.rectangle((17,74,302,373),sky)
        d.ellipse((142,100,274,232),sun)
        label(d,(18,16,300,56),word,PAPER,EN,'left')
        label(d,(190,22,302,53),jp,PAPER,JP_MEDIUM)
        d.polygon(((17,244),(86,175),(132,223),(196,202),(302,275),(302,373),(17,373)),
                  '#52777a' if i!=1 else '#a85d4d')
        if i==0:
            # Stepped keep, tiled eaves and stone foundations.
            for k in range(4):
                w,y=100-15*k,311-43*k
                d.rectangle((151-w,y-36,151+w,y+11),'#f5e4c8')
                for x in range(161-w,146+w,22):
                    d.rectangle((x,y-24,x+10,y-6),INK)
                d.polygon(((151-w-22,y-38),(151-w,y-38),(151-w+27,y-62),
                           (151+w-27,y-62),(151+w,y-38),(151+w+22,y-38),
                           (151+w,y-30),(151-w,y-30)),INK)
            d.polygon(((44,319),(259,319),(281,373),(22,373)),'#375761')
            d.polygon(((98,124),(151,87),(204,124)),INK)
        elif i==1:
            # Five-storey pagoda above foothills.
            d.line((131,87,131,352),INK,6)
            for k in range(5):
                w,y=106-11*k,312-41*k
                d.rectangle((131-w//2,y-44,131+w//2,y+8),INK)
                d.polygon(((131-w,y-13),(131-w+22,y-10),(131,y-42),
                           (131+w-22,y-10),(131+w,y-13),(131+w-19,y+2),
                           (131-w+19,y+2)),INK)
                d.line((131-w+19,y+2,131+w-19,y+2),'#be7660',3)
                for xx in (113,131,149):
                    d.rectangle((xx-4,y-14,xx+4,y-5),'#ffdb8b')
            for r,x in ((32,270),(47,222),(72,95),(42,44)):
                d.ellipse((x-r,364-r,x+r,366+r),INK)
        else:
            # Low terminal arc, rolling roof and an approach over the bay.
            d.polygon(((17,315),(107,244),(214,258),(302,315),(302,373),(17,373)),INK)
            for x in range(33,302,22):
                d.rectangle((x,315,x+11,347),'#b6dbcd')
            d.arc((-65,231,351,456),200,340,PAPER,8)
            d.polygon(((57,181),(65,178),(96,186),(133,171),(98,124),(109,120),
                       (160,159),(222,135),(229,138),(222,147),(97,205),(79,201)),INK)
        d.rectangle((0,74,16,373),ground)
        d.rectangle((303,74,319,373),ground)
        d.rectangle((0,374,319,479),ground)
        d.line((18,391,300,391),PAPER,2)
        label(d,(21,412,154,450),'観光案内',PAPER,JP_MEDIUM,'left')
        label(d,(169,415,300,449),'Travel Guide',PAPER,EN_REGULAR)
        result['st_card'+str(i)]=im.resize((160,240),Image.Resampling.LANCZOS)
    for i in range(3):
        im=Image.new('RGB',(96,80),INK)
        d=ImageDraw.Draw(im)
        label(d,(6,6,90,72),'0'+str(i+1),PAPER,EN)
        result['st_window'+str(i)]=im
    for ok in (True,False):
        im=Image.new('RGB',(72,72),'#142027')
        d=ImageDraw.Draw(im)
        if ok:
            d.ellipse((7,7,65,65),outline='#89f474',width=7)
            d.polygon([(18,41),(36,23),(54,41),(49,46),(36,34),(23,46)],'#89f474')
        else:
            for x,y in ((12,60),(60,12)):
                d.line((x,12,y,60),'#ff5065',9)
        result['st_valid' if ok else 'st_stop']=im
    for jr in (True,False):
        key='jr' if jr else 'nk'
        result['st_fare_'+key]=fare_panel(jr)
        result['st_dept_'+key]=departures(jr)
    return result


def journey():
    """Original tourism display with a dusk skyline, canal and observation wheel."""
    from math import cos, pi, sin
    im = Image.new('RGB',(1024,410))
    d = ImageDraw.Draw(im)
    for y in range(311):
        colors = tuple(round(a+(b-a)*y/310) for a,b in zip((23,69,111),(236,159,126)))
        d.line((0,y,1024,y),colors)
    d.ellipse((725,98,879,252),'#ffdc98')
    d.rectangle((0,310,1024,410),'#20546c')
    for i in range(44):
        x=i*24
        y=232+((i*47)%53)
        d.rectangle((x,y,x+22,309),'#386078')
        for j in range(4):
            for k in range(3):
                if (i*j+k)%3:
                    d.rectangle((x+4+k*5,y+4+j*6,x+5+k*5,y+6+j*6),'#ffd095')
    for r in (71,84):
        d.ellipse((903-r,208-r,903+r,208+r),outline='#d9eded',width=3)
    for i in range(24):
        x=903+84*cos(pi*i/12)
        y=208+84*sin(pi*i/12)
        d.line((903,208,x,y),'#d9eded',1)
        d.ellipse((x-4,y-4,x+4,y+4),'#ecdcba')
    for s in (-1,1):
        d.line((903,208,903+43*s,308),INK,6)
    for i in range(14):
        x=i*80
        h=304-(i*37)%98
        d.rectangle((x,h,x+48,310),INK)
    d.rectangle((599,142,644,310),INK)
    d.polygon([(599,142),(654,114),(647,273),(599,277)],INK)
    d.rectangle((646,138,667,310),'#28475e')
    d.line((0,299,1024,299),'#fbd8a1',3)
    for i in range(70):
        x=i*173%1024
        y=315+i*29%88
        d.line((x,y,x+10+i%40,y),'#5f8597' if i%3 else '#d7a678',2)
    label(d,(38,41,561,128),'KANSAI',PAPER,EN,'left')
    label(d,(46,155,440,188),'ようこそ、関西へ。',PAPER,JP,'left')
    return im.resize((720,288),Image.Resampling.LANCZOS)


def orientation():
    """Both concourse maps share this plan. Do not pin one 'you are here'
    dot to two different booths. Positive Y points towards T1, as on site.
    """
    im=Image.new('RGB',(480,640),'#f7f6f0')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,480,84),INK)
    label(d,(17,11,384,45),'関西空港駅',PAPER,JP_MEDIUM,'left')
    label(d,(18,55,390,74),'Kansai-airport Station',PAPER,EN,'left')
    d.line((388,14,388,68),'#c0c6c8',2)
    label(d,(394,23,474,62),'2F',PAPER,EN)
    # The through concourse is between the gates and the ticket counters.
    label(d,(12,101,456,127),'第1ターミナル',INK,JP_MEDIUM)
    label(d,(12,136,456,155),'Terminal 1',INK,EN)
    d.polygon(((216,161),(264,161),(264,197),(454,197),(454,486),
               (264,486),(264,524),(216,524),(216,486),(26,486),
               (26,197),(216,197)),'#d7ddde',outline='#a1abad',width=2)
    d.rectangle((174,203,307,480),'#fffdf6')
    d.rectangle((220,161,260,524),'#fffdf6')
    for y,c,op,jp,tracks in ((214,RED,'NANKAI','南海電鉄','1・2'),
                              (351,BLUE,'JR WEST','JR西日本','3・4')):
        d.rectangle((37,y,144,y+116),'#ffffff',outline=c,width=2)
        d.rectangle((39,y+2,142,y+62),c)
        label(d,(42,y+9,139,y+32),jp,PAPER,JP_MEDIUM)
        label(d,(43,y+39,138,y+55),op,PAPER,EN)
        label(d,(43,y+70,138,y+85),'のりば',c,JP_MEDIUM)
        label(d,(42,y+91,139,y+110),tracks,INK,JP)
        for k in range(6):
            d.rectangle((148,y+11+k*17,177,y+18+k*17),'#637682')
        d.rectangle((313,y,443,y+116),'#fbfbf8',outline='#a3a9a9',width=2)
        d.rectangle((313,y,322,y+116),c)
        d.line((327,y+57,441,y+57),'#acbaba',2)
        # Nankai has the staffed counter on the terminal side, JR the machines.
        nk=op=='NANKAI'
        label(d,(328,y+7,438,y+28),'窓口' if nk else 'きっぷ',INK,JP_MEDIUM)
        label(d,(327,y+33,440,y+49),'Office' if nk else 'Tickets',INK,EN)
        label(d,(328,y+64,438,y+85),'きっぷ' if nk else '窓口',INK,JP_MEDIUM)
        label(d,(327,y+90,440,y+106),'Tickets' if nk else 'Office',INK,EN)
        d.line((201,y+54,289,y+54),'#e1b047',5)
        d.line((197,y+52,197,y+58),'#e1b047',10)
        for x in (188,293):
            d.rectangle((x-3,y+4,x+3,y+11),'#6e7475')
            d.rectangle((x-3,y+102,x+3,y+109),'#6e7475')
    d.line((240,180,240,506),'#d29e2c',8)
    for y,s in ((172,1),(514,-1)):
        d.polygon(((240,y),(225,y+19*s),(255,y+19*s)),'#d29e2c')
    label(d,(14,532,466,557),'エアロプラザ',INK,JP_MEDIUM)
    label(d,(14,566,466,582),'Aeroplaza',INK,EN)
    d.line((17,594,463,594),'#a3adaf',2)
    d.rectangle((19,612,47,618),'#637682')
    label(d,(54,606,233,624),'改札口   Ticket gates',INK,JP_MEDIUM,'left')
    d.line((251,615,283,615),'#d29e2c',6)
    label(d,(292,606,464,624),'通路   Walkway',INK,JP_MEDIUM,'left')
    return im


def strip(width,height,items,horizontal=False):
    """Artwork variants for the same stock. Leave real bleed around each crop."""
    size=(width*len(items),height) if horizontal else (width,height*len(items))
    im=Image.new('RGB',size)
    for row,item in enumerate(items):
        picture=item.resize((width-12,height-12),Image.Resampling.LANCZOS)
        # Replicate the boundary texels before mip generation.
        tile=Image.new('RGB',(width,height))
        tile.paste(picture,(6,6))
        for x,src in ((0,0),(width-6,width-13)):
            tile.paste(picture.crop((src,0,src+1,height-12)).resize((6,height-12)),(x,6))
        for y,src in ((0,6),(height-6,height-7)):
            tile.paste(tile.crop((0,src,width,src+1)).resize((width,6)),(0,y))
        im.paste(tile,(row*width,0) if horizontal else (0,row*height))
    return im


def rail_stock():
    """Silkscreen stock for machine inserts, JR entrance bands and bus trim."""
    items=[]
    for ja,en,color in (
        ('きっぷ　精算・チャージ','Tickets   /   IC Card Charge',INK),
        ('みどりの券売機','Reserved Seat Tickets','#196049'),
        ('乗車券　特急券','Tickets   /   Limited Express','#822e29')):
        im=Image.new('RGB',(616,108),'#edece7')
        d=ImageDraw.Draw(im)
        label(d,(18,8,598,55),ja,color,JP_MEDIUM)
        label(d,(18,68,598,98),en,color,EN)
        items.append(im)
    # JR entrances A and B carry the letter twice on a cyan strip. Only
    # the JR half has these labels (The KANSAI Guide, KIX access, 2021).
    for gate in ('A','B'):
        im=Image.new('RGB',(616,108),'#1181a8')
        d=ImageDraw.Draw(im)
        for x in (73,543):
            d.ellipse((x-45,9,x+45,99),outline=PAPER,width=6)
            label(d,(x-34,26,x+34,81),gate,PAPER,EN)
        label(d,(156,15,460,93),'G A T E',PAPER,EN)
        items.append(im)
    im=Image.new('RGB',(616,108),'#3b5690')
    d=ImageDraw.Draw(im)
    d.polygon([(40,71),(49,29),(64,17),(59,41),(91,91),(62,83)],PAPER)
    label(d,(119,22,587,86),'AIRPORT LIMOUSINE',PAPER,NARROW)
    items.append(im)
    # The operator emblem is repeated on the bows of the two island buses.
    im=Image.new('RGB',(616,108),'#252f38')
    d=ImageDraw.Draw(im)
    d.polygon([(271,52),(285,21),(315,5),(306,27),(342,68),(298,64)],PAPER)
    label(d,(247,75,369,101),'KATE',PAPER,EN)
    items.append(im)
    im=Image.new('RGB',(616,108),'#213344')
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((14,11,106,96),10,PAPER)
    d.rounded_rectangle((31,24,89,76),8,INK)
    d.rectangle((37,30,83,54),PAPER)
    for x in (41,78):
        d.ellipse((x-5,62,x+5,72),PAPER)
        d.rectangle((x-6,73,x+6,81),INK)
    label(d,(129,12,592,53),'リムジンバスのりば',PAPER,JP_MEDIUM,'left')
    label(d,(130,66,592,96),'Airport Limousine Bus',PAPER,EN,'left')
    items.append(im)
    im=Image.new('RGB',(616,108),'#191f22')
    d=ImageDraw.Draw(im)
    d.rectangle((26,10,115,97),'#166946')
    label(d,(38,22,103,82),'JR',PAPER,EN)
    label(d,(143,12,586,57),'きっぷうりば',PAPER,JP_MEDIUM,'left')
    label(d,(145,67,566,98),'Tickets',PAPER,EN_REGULAR,'left')
    items.append(im)
    im=Image.new('RGB',(616,108),'#ecebe3')
    d=ImageDraw.Draw(im)
    d.polygon(((109,59),(157,9),(145,97),(109,78)),'#d64c31')
    d.polygon(((161,9),(204,52),(194,92),(152,57)),'#294e79')
    label(d,(224,20,515,89),'NANKAI','#283847',EN)
    items.append(im)
    im=Image.new('RGB',(616,108),'#d0d1cd')
    d=ImageDraw.Draw(im)
    label(d,(23,11,593,61),'入 口',INK,JP_MEDIUM)
    label(d,(23,71,593,101),'Entrance',INK,EN_REGULAR)
    items.append(im)
    im=Image.new('RGB',(616,108),'#e9e9e4')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,102,108),'#174682')
    d.line(((14,69),(44,37),(80,37)),PAPER,7)
    for u,v in ((14,69),(44,37),(80,37)):
        d.ellipse((u-7,v-7,u+7,v+7),PAPER)
    label(d,(124,13,599,57),'特急 ラピート',INK,JP_MEDIUM,'left')
    label(d,(127,69,600,99),'Limited Express Rapi:t',INK,EN_REGULAR,'left')
    items.append(im)
    return strip(304,62,items)


def ticket_types():
    """Service key next to the Nankai map. No assumed fares or train times."""
    im=Image.new('RGB',(1024,528),'#edeee9')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,1024,79),'#9c3434')
    label(d,(28,20,608,61),'きっぷのご案内',PAPER,JP_MEDIUM,'left')
    label(d,(610,21,986,62),'Tickets',PAPER,EN)
    for y,c,jp,en,ja,detail in (
        (110,'#a23537','空港急行','Airport Express','乗車券','Basic fare ticket'),
        (311,'#264780','特急 ラピート','Limited Express Rapi:t','乗車券 ＋ 特急券','Basic fare + limited express ticket')):
        d.rectangle((28,y,374,y+158),c)
        label(d,(39,y+22,364,y+80),jp,PAPER,JP_MEDIUM)
        label(d,(37,y+99,369,y+132),en,PAPER,EN)
        label(d,(411,y+22,986,y+79),ja,INK,JP_MEDIUM,'left')
        label(d,(411,y+100,993,y+132),detail,INK,EN_REGULAR,'left')
        d.line((26,y+175,995,y+175),'#91a0a2',3)
    return im


def leaflet(i):
    """Service inserts for leaflet pockets and side frames, distinct from travel art."""
    ja,en,accent,detail=(
        ('乗車のご案内','Rail Guide','#235e8b','JR WEST'),
        ('お荷物','Baggage','#446357','Baggage Storage'),
        ('空港アクセス','Airport Access','#9f4136','NANKAI'))[i]
    im=Image.new('RGB',(264,408),'#f5f2e9')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,264,102),accent)
    label(d,(14,12,250,53),ja,PAPER,JP_MEDIUM,'left')
    label(d,(15,65,250,88),en,PAPER,EN,'left')
    if i==1:
        d.rounded_rectangle((114,138,154,182),9,outline=accent,width=10)
        d.rounded_rectangle((64,167,206,259),12,accent)
        for x in (94,175):
            d.line((x,166,x,259),PAPER,5)
            d.ellipse((x-7,262,x+7,276),accent)
    else:
        d.line(((41,276),(41,224),(121,183),(221,183)),accent,8)
        d.line(((120,183),(151,237),(222,237)),'#629884',6)
        for x,y in ((41,276),(41,224),(121,183),(221,183),(221,237)):
            d.ellipse((x-8,y-8,x+8,y+8),PAPER,INK,3)
        label(d,(20,123,244,153),'関西空港駅',INK,JP_MEDIUM)
        label(d,(64,251,239,278),'大阪' if i==0 else 'なんば',INK,JP_MEDIUM)
    d.line((17,315,247,315),accent,3)
    label(d,(17,334,247,373),detail,accent,EN)
    return im


def office_sign(key):
    """Long fixed type on the counter pelmet, separate from prices below."""
    is_jr=key in ('jrdesk','ticket')
    is_office=key in ('desk','jrdesk')
    w,h=(1056,192) if key=='jrdesk' else (1872,144) if key=='desk' else (1416,144)
    base='#195585' if is_jr else '#a33230'
    im=Image.new('RGB',(w,h),base)
    d=ImageDraw.Draw(im)
    if key=='jrdesk':
        label(d,(31,20,689,96),'JR Ticket Office','#f1d073',EN,'left')
        label(d,(30,121,692,165),'みどりの窓口',PAPER,JP_MEDIUM,'left')
        for y,word in ((26,'RAIL PASS'),(106,'EXCHANGE')):
            d.rectangle((741,y,1022,y+62),PAPER)
            label(d,(749,y+10,1014,y+53),word,INK,EN)
    elif key=='desk':
        label(d,(32,36,626,106),'Ticket Office',PAPER,EN)
        label(d,(631,47,887,97),'매표 창구',PAPER,KO)
        label(d,(899,47,1159,97),'售票窗口',PAPER,ZH)
        d.line((1195,29,1195,115),'#dfada0',3)
        d.polygon(((1281,72),(1330,18),(1317,121),(1281,94)),PAPER)
        d.polygon(((1334,20),(1380,68),(1369,109),(1323,67)),'#e4e3de')
        label(d,(1394,35,1784,106),'NANKAI',PAPER,EN)
    else:
        if is_jr:
            label(d,(27,27,193,111),'JR',PAPER,EN)
        else:
            # The Nankai ticket strip starts with a dispenser pictogram.
            d.rounded_rectangle((54,16,174,129),9,outline=PAPER,width=7)
            d.rectangle((72,32,156,59),PAPER)
            d.rounded_rectangle((73,78,153,90),4,PAPER)
            d.polygon(((92,86),(138,86),(131,112),(85,112)),PAPER)
        d.line((215,24,215,120),'#b0b1a5',2)
        label(d,(244,39,625,105),'きっぷうりば',PAPER,JP_MEDIUM)
        label(d,(662,39,911,105),'Tickets',PAPER,EN)
        label(d,(982,49,1167,99),'售票处',PAPER,ZH)
        label(d,(1194,48,1389,99),'승차권',PAPER,KO)
    return im.resize((744,136) if is_office else (878,101),Image.Resampling.LANCZOS)


def ticket_display(image,variant):
    """Operator-specific initial pages, never a random schedule or fare."""
    ink,bg=('#1a553d','#d5e3dc') if variant==1 else ('#762828','#ede6db')
    im=image.copy()
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,864,88),ink)
    label(d,(22,17,557,63),'指定席券' if variant==1 else '南海電鉄',PAPER,JP_MEDIUM,'left')
    label(d,(557,25,838,57),'Reserved Seat' if variant==1 else 'NANKAI',PAPER,EN)
    d.rectangle((0,279,864,649),bg)
    for i,(ja,en) in enumerate(((('予約の受取','Pick up tickets'),('きっぷの購入','Purchase tickets'))
                             if variant==1 else
                             (('乗車券','Tickets'),('特急券','Limited Express')))):
        x=22+417*i
        d.rectangle((x,305,x+398,543),'#f9f9f2',outline=ink,width=4)
        d.rectangle((x,305,x+398,323),ink)
        label(d,(x+26,351,x+372,431),ja,ink,JP_MEDIUM)
        label(d,(x+17,451,x+381,502),en,INK,EN)
    label(d,(22,580,836,619),'関西空港駅    Kansai-airport Station',INK,JP_MEDIUM,'left')
    return im


def nankai_poster():
    """Wide static Rapi:t poster over the counter. Artwork, not a timetable."""
    bg='#a8342e'
    im=Image.new('RGB',(1776,282),bg)
    d=ImageDraw.Draw(im)
    # Schematic front and porthole windows of the blue train in the photograph.
    d.polygon(((0,245),(83,99),(222,86),(364,137),(364,282),(0,282)),'#2f467c')
    d.ellipse((19,90,268,358),'#1d315d')
    d.ellipse((38,94,246,318),'#526692')
    d.ellipse((58,100,229,289),'#1a2a4a')
    d.arc((37,92,253,319),206,288,'#a9b3c0',6)
    for j in range(4):
        u=244+29*j
        d.ellipse((u,148+6*j,u+19,182+4*j),'#1b2943',outline='#99b2c0',width=2)
    d.line((253,206,362,215),'#9aa5c1',3)
    label(d,(47,24,334,72),'NANKAI',PAPER,EN,'left')
    label(d,(767,13,1043,53),'OSAKA',PAPER,EN)
    label(d,(413,74,1184,181),'to NAMBA',PAPER,EN)
    d.line((399,201,1201,201),'#dbb5a4',3)
    label(d,(404,222,1188,263),'特急 ラピート    Limited Express Rapi:t',PAPER,JP_MEDIUM)
    d.rectangle((1232,0,1776,282),'#f2eedf')
    d.polygon(((1233,139),(1360,163),(1410,196),(1466,186),(1612,282),(1233,282)),'#b3cccf')
    d.line(((1324,222),(1439,222),(1547,110),(1547,45)),bg,10)
    for x,y in ((1324,222),(1439,222),(1547,110),(1547,45)):
        d.ellipse((x-12,y-12,x+12,y+12),PAPER,INK,5)
    label(d,(1572,25,1758,61),'NAMBA',INK,EN)
    label(d,(1277,240,1379,271),'KIX',INK,EN)
    return im


def jr_poster():
    """Kyoto route poster for the JR side."""
    bg='#115887'
    im=Image.new('RGB',(1096,424),bg)
    d=ImageDraw.Draw(im)
    d.rectangle((731,0,1096,424),'#f3eede')
    d.polygon(((733,260),(797,258),(860,206),(990,222),(1096,167),(1096,424),(733,424)),'#c0d6d7')
    d.line(((773,355),(847,355),(933,268),(933,105)),bg,9)
    for x,y in ((773,355),(933,105),(933,268)):
        d.ellipse((x-12,y-12,x+12,y+12),PAPER,INK,4)
    label(d,(774,39,1075,83),'KYOTO',INK,EN)
    label(d,(839,358,1053,408),'KIX',INK,EN)
    label(d,(29,38,692,104),'JR WEST',PAPER,EN,'left')
    label(d,(32,151,686,257),'KYOTO',PAPER,EN,'left')
    d.line((29,303,667,303),PAPER,3)
    label(d,(31,337,665,389),'特急 はるか',PAPER,JP_MEDIUM,'left')
    return im


def sheets(art,machine):
    """Same sign keys and finishes. See _SHEETS in station.py for the crops."""
    for i in range(3):
        k='st_card'+str(i)
        stock=[art[k],leaflet(i)]
        if i==2:
            # Service notice in the white-and-navy Imoto rental booth in
            # Nankai's station photo, never used as a general railway leaflet.
            im=Image.new('RGB',(264,408),'#f4f1ea')
            d=ImageDraw.Draw(im)
            d.rectangle((0,0,264,76),'#20305c')
            label(d,(8,14,254,59),'イモトのWiFi',PAPER,JP)
            for r in (27,51,75):
                d.arc((132-r,205-r,132+r,205+r),219,321,'#25315f',10)
            d.ellipse((123,195,141,213),'#25315f')
            label(d,(16,259,248,314),'受取・返却','#22335e',JP_MEDIUM)
            label(d,(13,333,251,366),'Pick-up / Return',INK,EN)
            stock.append(im)
        art[k]=strip(144,216,stock)
    art['st_slot']=rail_stock()
    art['st_journey']=strip(560,224,[art['st_journey'],jr_poster(),nankai_poster()])
    art['st_hotel']=strip(872,180,[aero(True),aero(False)])
    art['st_machine']=strip(372,278,[machine,ticket_display(machine,1),ticket_display(machine,2)],horizontal=True)
    art['st_fare_nk']=strip(512,264,[art['st_fare_nk'],ticket_types()],horizontal=True)
    displays=[art['st_counter']]
    for ja,en,c in (('お取り扱い中','Please wait','#315168'),('きっぷの受取','Ticket collection','#285448')):
        im=Image.new('RGB',(428,236),'#edf1e9')
        d=ImageDraw.Draw(im)
        d.rectangle((0,0,428,50),c)
        label(d,(15,10,405,39),'関西空港駅    Kansai-airport',PAPER,JP_MEDIUM,'left')
        label(d,(14,88,414,143),ja,INK,JP_MEDIUM)
        label(d,(14,162,414,199),en,INK,EN_REGULAR)
        displays.append(im)
    art['st_counter']=strip(226,130,displays)
    return art


def signs():
    art={'st_t1':wayfinding(True),'st_back':wayfinding(False),
         'st_nankai':operator(False),'st_jr':operator(True),
         'st_plan':orientation(),'st_journey':journey()}
    art.update(forecourt_art())
    for key in ('desk','jrdesk','ticket','ticket_nk'):
        art['st_'+key]=office_sign(key)
    # Actual cabinet proportions differ between the bridge, desks and gates.
    # Use generous margins and a secondary English line on local service signs.
    for key,jp,en,color,fg,w,h in (
        ('info','ご案内','Information',INK,PAPER,688,172),
        ('locker','行李寄存','Baggage Storage','#24272b',PAPER,688,172),
        ('notice','乗り場','Platforms',PAPER,INK,624,156),
        ('wifi','イモトのWiFi','Wi-Fi Rental',PAPER,'#141c2c',688,172)
    ):
        im=Image.new('RGB',(w,h),color)
        d=ImageDraw.Draw(im)
        lo,hi=round(.058*w),round(.942*w)
        if key=='wifi':
            label(d,(27,29,662,140),jp,fg,JP)
            art['st_wifi']=im
            continue
        if key in ('locker','info'):
            # Stencil-like service symbols, dark on white at the rental booth.
            x,y=103,h//2
            if key=='locker':
                d.rounded_rectangle((x-19,y-49,x+19,y-14),8,outline=fg,width=7)
                d.rounded_rectangle((x-51,y-32,x+51,y+38),7,fill=fg)
                for xx in (x-31,x+31):
                    d.rectangle((xx-3,y-32,xx+3,y+38),color)
                    d.ellipse((xx-5,y+41,xx+5,y+51),fg)
            else:
                d.ellipse((x-53,y-53,x+53,y+53),fg)
                d.ellipse((x-9,y-36,x+9,y-18),color)
                d.rectangle((x-8,y-10,x+8,y+36),color)
            d.line((191,27,191,145),'#8b9395',2)
            lo=205
        if key=='locker':
            # English is the first line in the black sign visible in nkh_3.
            label(d,(lo,29,hi,87),en,fg,EN)
            label(d,(lo,104,hi,146),jp,fg,ZH)
        else:
            label(d,(lo,.126*h,hi,.555*h),jp,fg,JP_MEDIUM)
            label(d,(lo,.659*h,hi,.889*h),en,fg,EN)
        art['st_'+key]=im
    # The right tower in nkh_9 has a shallow, light metal logotype with
    # a deep shadow on the stone parapet. Render its relief for distant views.
    im=Image.new('RGB',(768,128),'#e0ded6')
    d=ImageDraw.Draw(im)
    for u,v,col in ((4,9,'#52616c'),(2,5,'#768591'),(0,0,'#fbfbf5')):
        label(d,(81+u,28+v,748+u,90+v),'hotel nikko kansai airport',col,EN_REGULAR)
        d.polygon([(x+u,y+v) for x,y in ((19,83),(54,28),(43,83))],col)
        d.polygon([(x+u,y+v) for x,y in ((53,40),(67,73),(45,84))],col)
    art['st_nikko']=im
    # Static ticket machine menu. No invented fares, clocks or transaction status.
    im=Image.new('RGB',(864,648),'#e6e9e5')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,864,82),'#24435c')
    label(d,(25,19,533,62),'きっぷの購入',PAPER,JP_MEDIUM,'left')
    label(d,(575,25,841,59),'Tickets',PAPER,EN)
    d.line((0,84,864,84),'#5ba397',5)
    for i,title in enumerate(('日本語','English','中文','한국어')):
        x=19+i*208
        d.rectangle((x,104,x+199,162),'#32617b' if i==0 else '#f8f8f6',
                    outline='#89999f',width=2)
        label(d,(x+8,116,x+191,150),title,PAPER if i==0 else INK,(JP,EN,ZH,KO)[i])
    label(d,(22,190,836,229),'ご希望のボタンを押してください',INK,JP_MEDIUM,'left')
    label(d,(22,244,836,267),'Select a ticket or service',INK,EN_REGULAR,'left')
    for i,(jp,en,accent) in enumerate((('乗車券','Tickets','#176b82'),
                                       ('特急券','Limited Express','#235f87'),
                                       ('乗換','Transfers','#415b72'),
                                       ('チャージ','IC Card Charge','#317968'))):
        x,y=20+419*(i%2),294+151*(i//2)
        d.rectangle((x,y+5,x+402,y+133),'#9da8a8')
        d.rectangle((x,y,x+402,y+127),'#fcfcf7',outline='#879da3',width=3)
        d.rectangle((x,y,x+15,y+127),accent)
        label(d,(x+28,y+16,x+369,y+67),jp,INK,JP_MEDIUM,'left')
        label(d,(x+31,y+82,x+357,y+111),en,INK,EN,'left')
        d.polygon(((x+363,y+51),(x+379,y+66),(x+363,y+81)),accent)
    d.rectangle((0,601,864,648),'#cad7d7')
    label(d,(26,611,840,637),'関西空港駅    Kansai-airport Station',INK,JP_MEDIUM,'left')
    return sheets(art | till_art() | reader_art() | atm_art(),im)
