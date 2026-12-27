"""T1 international departures, 2F and 3F lounge approaches, August 2026.

Airport names, type of lounge and opening hours
https://www.kansai-airport.or.jp/spot/18446
https://www.kansai-airport.or.jp/spot/17241
https://www.kansai-airport.or.jp/service/lounge/gbc-membership

The May pictures record the stair totems, including the full 3-column
issuer insert, the curved lift arrow and South's broad blank brown panel.
https://ci159.com/kansai-airport-202605/
https://kumonoue.hateblo.jp/entry/20260517kixnorthlounge
The two silver frames at South hold paper. The former Airside name on
the older lift photographs was superseded on 1 April.
https://b0y0.com/blog/articles/76
https://rtwtabizuki.com/airportlounge/39645/
North's door lettering, A-frame, elevator headings and wheeled display
https://blog.ruikorea.com/kixlounge/
https://nrtlog.com/entry/lounge/kix/north-lounge
https://averylives.com/kansai-airport-north-lounge-jcb-review/

All art is drawn here. The later wheeled-display photograph informs its
layout. Issuers use the May lineup. Small copy, colours, type, indicators
and illustrations are approximations. The South lift insert and partly
obscured gate range are inferred from the adjacent wayfinding.
"""
from functools import lru_cache
from PIL import Image, ImageDraw
from canyon_signs import JA, JA_BOOK, ZH, KO, ROOT, FONT, symbol
from immigration_signs import fit


BOOK=ROOT/'Supplemental/Arial.ttf'
HEAVY=ROOT/'Supplemental/Arial Black.ttf'
ITALIC=ROOT/'Supplemental/Arial Bold Italic.ttf'
BLACK='#221F22'
COCOA='#403233'
MINT='#90DFD1'
WHITE='#F8F6EF'
STEEL='#DFDEDA'
RED='#D62E2B'
DRAGON='#151B27'


def _line(im,rect,s,face=FONT,ink=WHITE):
    fit(im,rect,s,face,ink)


def _arrow(im,rect,kind,ink=MINT):
    """Round-ended wayfinding arrows, in a 100-unit design square."""
    x,y,r,b=rect
    p=Image.new('RGB',(300,300),im.getpixel((x,y)))
    d=ImageDraw.Draw(p)
    def stroke(*pts):
        d.line([(a*3,c*3) for a,c in pts],ink,34,joint='curve')
        for a,c in pts:
            d.ellipse((a*3-17,c*3-17,a*3+17,c*3+17),ink)
    if kind=='turn':
        stroke((7,39),(30,11),(54,39))
        stroke((30,11),(30,54))
        d.arc((73,66,298,279),93,180,ink,34)
        stroke((61,87),(93,87))
    elif kind=='diagonal':
        stroke((22,79),(13,13),(79,22))
        stroke((13,13),(87,87))
    else:
        stroke((14,47),(50,8),(86,47))
        stroke((50,8),(50,91))
        if kind=='right':
            p=p.transpose(Image.Transpose.ROTATE_270)
    im.paste(p.resize((r-x,b-y),Image.Resampling.LANCZOS),(x,y))


def _wordmark(im,rect,south):
    x,y,r,b=rect
    # The first five letters track out to the width of LOUNGE below.
    a=y+round(.45*(b-y))
    for i,ch in enumerate('SOUTH' if south else 'NORTH'):
        left=x+round(i*(r-x)*.21)
        _line(im,(left,y,left+round(.16*(r-x)),a),ch,FONT)
    _line(im,(x,b-a+y,r,b),'LOUNGE',BOOK)


def _dragon(im,rect,dark=False):
    x,y,r,b=rect
    h=b-y
    _line(im,(x,y,r-h//2,b),'Dragonpass',FONT,WHITE if dark else DRAGON)
    ImageDraw.Draw(im).ellipse((r-h//3,y,r,y+h//3),RED)


@lru_cache(maxsize=20)
def _issuer(i):
    """Order of the small white cells on the May 2026 north stair notice."""
    im=Image.new('RGB',(180,100),WHITE)
    d=ImageDraw.Draw(im)
    blue='#1C3261'
    scarlet='#C62719'
    ink='#1B1B20'
    def label(rect,text,col=ink,face=FONT):
        _line(im,rect,text,face,col)
    if i==0:
        label((29,22,91,41),'VISA',blue,ITALIC)
        for x,c in ((104,scarlet),(118,'#F19A13')):
            d.ellipse((x,18,x+27,45),c)
        d.line((28,52,150,52),ink,2)
        label((36,62,145,82),'VJAグループ',ink,JA)
    elif i==1:
        d.rounded_rectangle((46,8,134,92),5,outline=blue,width=2)
        d.ellipse((70,14,110,54),blue)
        d.ellipse((73,17,100,51),WHITE)
        d.line((86,16,86,52),blue,5)
        label((51,58,129,71),'Diners Club',blue)
        label((54,76,126,86),'INTERNATIONAL',blue,BOOK)
    elif i==2:
        d.rectangle((50,10,130,90),'#1668A2')
        label((54,36,127,48),'AMERICAN',WHITE)
        label((62,52,127,64),'EXPRESS',WHITE)
    elif i==3:
        for j,(c,ch) in enumerate(zip(('#104888','#A9212D','#287039'),'JCB')):
            x=45+j*31
            d.rounded_rectangle((x,18,x+29,82),6,c)
            label((x+2,39,x+27,62),ch,WHITE,HEAVY)
    elif i==4:
        d.ellipse((50,10,130,90),'#211D50',outline='#B32B42',width=3)
        label((61,34,119,68),'UC',WHITE,BOOK)
        d.ellipse((106,31,120,45),RED)
    elif i==5:
        d.rectangle((36,17,144,49),'#153467')
        d.rectangle((36,49,144,81),'#00673E')
        label((43,23,137,43),'SAISON',WHITE,BOOK)
        label((49,54,131,74),'C A R D',WHITE,BOOK)
    elif i==6:
        label((26,31,59,69),'d',scarlet,HEAVY)
        label((68,39,154,69),'CARD',scarlet,BOOK)
    elif i==7:
        d.rounded_rectangle((51,11,129,89),5,scarlet)
        d.line((62,50,62,24,80,34,98,24,98,52,71,52,71,73,100,73),WHITE,5)
        d.arc((67,36,117,73),265,198,WHITE,5)
    elif i==8:
        d.rounded_rectangle((52,12,128,88),4,scarlet)
        for x in (66,75):
            d.ellipse((x,17,x+38,55),outline=WHITE,width=5)
        label((66,59,114,80),'MUFG',WHITE)
    elif i in (9,10,19):
        d.rounded_rectangle((43,23,137,77),7,scarlet)
        label((52,35,127,65),{9:'DC',10:'NICOS',19:'TS³'}[i],WHITE,
              ITALIC if i==19 else HEAVY if i==9 else BOOK)
    elif i==11:
        label((32,17,143,46),'Rakuten',scarlet)
        label((32,55,97,82),'Card',scarlet)
    elif i==12:
        label((24,22,154,49),'au PAY','#D96020',ITALIC)
        label((54,56,120,79),'カード',ink,JA_BOOK)
    elif i==13:
        d.rectangle((56,16,122,66),'#738158')
        d.polygon(((59,16),(122,16),(122,66),(106,66)),'#D54C27')
        label((56,19,119,63),'a',WHITE,ITALIC)
        label((49,69,133,87),'アプラス',ink,JA)
    elif i==14:
        label((27,34,154,66),'JACCS','#407841',ITALIC)
        d.ellipse((88,46,97,55),RED)
    elif i==15:
        d.rounded_rectangle((22,27,75,74),8,ink)
        d.rectangle((20,40,45,66),WHITE)
        label((89,29,140,46),'LIFE')
        label((89,52,144,69),'CARD')
    elif i==16:
        d.rectangle((52,9,126,91),outline=blue,width=2)
        label((72,27,108,65),'M',blue,HEAVY)
        d.ellipse((83,13,96,26),blue)
        label((60,71,118,83),'MICARD',blue)
    elif i==17:
        d.ellipse((62,10,118,66),'#F36F18')
        d.ellipse((66,14,114,62),outline=WHITE,width=2)
        label((52,69,129,89),'Orico')
    elif i==18:
        d.rounded_rectangle((26,27,75,74),7,RED)
        label((30,31,72,73),'P',WHITE,ITALIC)
        label((83,37,157,64),'カード',ink,JA)
    return im


def _grid(im,rect,ids,cols,gap=4):
    x,y,r,b=rect
    rows=(len(ids)+cols-1)//cols
    w=(r-x+gap)/cols
    h=(b-y+gap)/rows
    for j,i in enumerate(ids):
        p,q=j%cols,j//cols
        left,top=x+round(p*w),y+round(q*h)
        width=x+round((p+1)*w)-left-gap
        height=y+round((q+1)*h)-top-gap
        im.paste(_issuer(i).resize((width,height),Image.Resampling.LANCZOS),(left,top))


def _prohibit(im,rect,kind):
    x,y,r,b=rect
    p=Image.new('RGB',(120,120),WHITE)
    d=ImageDraw.Draw(p)
    if kind=='pass':
        d.rounded_rectangle((2,21,117,99),7,'#312B24')
        _line(p,(9,39,111,56),'PRIORITY PASS',BOOK,'#E3C68A')
        d.line((12,69,91,69),'#9B8868',2)
    elif kind=='food':
        d.rounded_rectangle((27,59,69,81),8,BLACK)
        d.rectangle((24,54,73,62),WHITE)
        d.pieslice((27,38,69,68),180,360,BLACK)
        d.polygon(((71,47),(92,47),(89,81),(74,81)),BLACK)
        d.line((69,40,94,40),BLACK,4)
        d.line((84,42,86,29,96,26),BLACK,4)
    elif kind=='phone':
        d.rounded_rectangle((41,26,79,94),6,fill=BLACK)
        d.rectangle((46,34,74,82),WHITE)
        d.ellipse((57,85,63,91),WHITE)
    elif kind=='voice':
        d.ellipse((26,26,62,62),BLACK)
        d.ellipse((23,63,70,100),BLACK)
        for a in (76,88,100):
            d.line((67,51,a,41+(a-76)),BLACK,3)
    d.ellipse((10,10,110,110),outline=RED,width=9)
    d.line((24,24,96,96),RED,9)
    im.paste(p.resize((r-x,b-y),Image.Resampling.LANCZOS),(x,y))


def _access(south):
    """The portrait pillar is printed with an inset plate at eye height."""
    im=Image.new('RGB',(176,768),BLACK)
    d=ImageDraw.Draw(im)
    _arrow(im,(18,24,76,88),'diagonal' if south else 'up')
    d.rectangle((12,112,163,263),'#474246')
    _line(im,(25,145,116,158),'Membership' if south else 'Credit Card')
    _line(im,(25,162,74 if south else 143,175),'Lounge' if south else 'Members Lounge')
    d.line((25,180,139,180),WHITE,1)
    _wordmark(im,(25,188,151,235),south)
    d.rectangle((12,290,163,678),COCOA)
    if south:
        d.rectangle((21,307,154,353),outline='#B7A799')
        _line(im,(66,315,110,324),'営業時間',JA)
        _line(im,(64,327,112,333),'Opening hours',BOOK)
        _line(im,(36,337,139,348),'08:00 – 22:00')
        d.rectangle((35,370,141,395),WHITE)
        _dragon(im,(41,375,135,391))
        d.rectangle((28,567,148,665),WHITE)
        _line(im,(35,574,141,584),'プライオリティパスは',JA,BLACK)
        _line(im,(35,588,141,598),'ご利用いただけません。',JA,BLACK)
        _line(im,(35,604,141,611),'Priority Pass is not accepted.',BOOK,BLACK)
        _prohibit(im,(64,614,112,662),'pass')
        symbol(im,24,704,48,'lift',MINT,BLACK)
        _arrow(im,(99,704,150,752),'right')
    else:
        d.rectangle((18,298,157,317),outline='#B7A799')
        _line(im,(23,303,59,312),'営業時間',JA)
        _line(im,(65,302,151,313),'07:00 – 23:00')
        for j,s in enumerate(('下記の提携カード会社の指定する','ゴールド会員等のお客様は',
                              '無料でご利用いただけます。')):
            inset=(0,9,14)[j]
            _line(im,(23+inset,326+j*12,153-inset,335+j*12),s,JA)
        _line(im,(31,365,145,372),'Eligible card members',BOOK)
        _line(im,(38,375,138,382),'may enter free of charge.',BOOK)
        _line(im,(28,391,148,401),'搭乗券と対象カードを',JA)
        _line(im,(39,406,137,416),'ご提示ください',JA)
        _line(im,(22,423,154,430),'Boarding pass and credit card',BOOK)
        _grid(im,(20,440,156,628),range(20),3,3)
        d.rectangle((20,632,156,671),WHITE)
        _line(im,(24,636,110,644),'プライオリティパスは',JA,BLACK)
        _line(im,(24,647,110,655),'ご利用いただけません。',JA,BLACK)
        _line(im,(23,660,112,666),'Priority Pass is not accepted.',BOOK,BLACK)
        _prohibit(im,(115,633,153,671),'pass')
        _arrow(im,(24,702,77,755),'turn')
        symbol(im,99,704,48,'lift',MINT,BLACK)
    return im


def _header(south):
    out=Image.new('RGB',(280,112),'#30292D')
    _wordmark(out,(52,24,228,88),south)
    return out


def _lift(south):
    # Scope of this sheet: above the green handrail. Plain dark backing
    # continues below the rail as part of the physical lift enclosure.
    im=Image.new('RGB',(112,360),BLACK)
    _arrow(im,(30,40,82,104),'up')
    symbol(im,27,122,58,'lift',MINT,BLACK)
    d=ImageDraw.Draw(im)
    d.rectangle((5,203,106,351),'#101014')
    d.rectangle((11,209,100,345),COCOA)
    _line(im,(19,221,93,229),'08:00 – 22:00' if south else '07:00 – 23:00')
    if south:
        _line(im,(23,257,89,264),'Membership')
        _line(im,(23,268,61,275),'Lounge')
        d.rectangle((17,298,95,322),WHITE)
        _dragon(im,(22,304,90,316))
    else:
        _line(im,(22,239,90,246),'対象カード',JA)
        _grid(im,(16,257,96,340),range(20),4,2)
    return im


def _band():
    im=Image.new('RGB',(576,48),'#B8A173')
    for dx,dy,col in ((1,2,'#DAC8A4'),(-1,-1,'#65533F'),(0,0,'#2E2922')):
        _line(im,(139+dx,10+dy,557+dx,39+dy),'Credit Card Members Lounge',BOOK,col)
    return im


def _stop():
    out=Image.new('RGB',(240,144),'#302E33')
    d=ImageDraw.Draw(out)
    yellow='#F6E186'
    d.ellipse((96,12,144,60),RED,outline=WHITE,width=2)
    d.rectangle((103,32,137,40),WHITE)
    _line(out,(80,70,160,88),'立 入 禁 止',JA,yellow)
    _line(out,(78,94,162,106),'Do not enter',FONT,yellow)
    _line(out,(61,113,114,126),'禁止进入',ZH,yellow)
    _line(out,(124,113,179,126),'출입 금지',KO,yellow)
    return out


def _gates():
    im=Image.new('RGB',(248,186),'#303248')
    d=ImageDraw.Draw(im)
    d.line((0,93,247,93),'#ECECEC',2)
    d.polygon(((20,44),(42,22),(64,44),(64,57),(47,40),
               (47,71),(37,71),(37,40),(20,57)),WHITE)
    _line(im,(81,26,220,69),'23 – 26',BOOK)
    _line(im,(92,119,150,160),'22',BOOK)
    d.polygon(((172,113),(203,144),(203,121),(213,131),
               (213,161),(183,161),(173,151),(196,151),(165,120)),WHITE)
    return im


def _digit(floor):
    # Small amber LED matrix set into the brushed steel call panel.
    im=Image.new('RGB',(52,80),'#100F15')
    d=ImageDraw.Draw(im)
    rows=('01110','10001','00001','00010','00100','01000','11111') if floor==2 else (
          '11110','00001','00001','01110','00001','00001','11110')
    for j,row in enumerate(rows):
        for i,bit in enumerate(row):
            x,y=11+i*6,19+j*6
            d.ellipse((x,y,x+5,y+5),'#FF8B3F' if bit=='1' else '#302027')
            if bit=='1':
                d.ellipse((x+1,y+1,x+4,y+4),'#FFB263')
    return im


def _north_display():
    """Portrait screen facing the landing. Keep the exception row separate."""
    im=Image.new('RGB',(324,576),'#412D34')
    d=ImageDraw.Draw(im)
    pale='#EEE4E2'
    d.rectangle((12,13,311,72),outline=pale,width=2)
    _line(im,(24,25,87,40),'営業時間',JA)
    _line(im,(94,29,166,40),'Opening hours',BOOK)
    _line(im,(176,21,297,40),'07:00 – 23:00')
    _line(im,(126,52,184,63),'最終受付',JA_BOOK)
    _line(im,(193,53,249,63),'Last entry',BOOK)
    _line(im,(258,50,297,63),'22:45')
    _line(im,(25,88,299,103),'提携カード会社の対象会員の方は',JA)
    _line(im,(37,110,287,125),'無料でご利用いただけます。',JA)
    _line(im,(39,137,285,148),'Eligible card members may use the lounge')
    _line(im,(115,153,209,164),'free of charge.')
    _line(im,(50,176,274,187),'一部対象外のカードがございます。',JA_BOOK)
    _line(im,(72,194,252,203),'Some exclusions apply.',BOOK)
    for y,caption in ((215,'Exceptions are listed below'),(324,'Only cards issued in Japan')):
        d.rectangle((7,y,316,y+21),pale)
        _line(im,(60,y+5,264,y+17),caption,BOOK,COCOA)
    d.rectangle((7,236,316,319),outline=pale)
    d.line((194,236,194,319),pale)
    _grid(im,(15,244,186,274),(0,1,3),3)
    _grid(im,(227,244,284,274),(11,),1)
    _line(im,(17,284,180,295),'詳細は受付にてご確認ください。',JA_BOOK)
    _line(im,(20,301,176,309),'Please check at reception.',BOOK)
    _line(im,(210,284,299,295),'Cards issued in',BOOK)
    _line(im,(205,300,304,311),'Japan and Taiwan')
    _grid(im,(41,355,283,490),(2,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19),4,4)
    for y,kind,ja,en in (
            (498,'pass','プライオリティパスはご利用いただけません。','Priority Pass is not accepted.'),
            (536,'food','飲食物のお持ち込みはご遠慮ください。','Please do not bring in food or drinks.')):
        d.rectangle((6,y,317,y+34),WHITE)
        _prohibit(im,(11,y+1,43,y+33),kind)
        _line(im,(54,y+5,282,y+16),ja,JA,BLACK)
        _line(im,(54,y+21,238,y+30),en,BOOK,BLACK)
    return im


def _north_rules():
    """Black folding notice with three separate inserts and paired pictograms."""
    im=Image.new('RGB',(240,464),BLACK)
    d=ImageDraw.Draw(im)
    for y in (3,154,305):
        d.rectangle((5,y,234,y+147),COCOA,outline='#938785')
    _line(im,(14,12,143,23),'対象のクレジットカード',JA)
    _line(im,(14,30,169,39),'Eligible credit cards',BOOK)
    _grid(im,(14,50,150,140),(2,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19),4,3)
    _grid(im,(155,50,225,70),(0,1),2,2)
    _grid(im,(155,73,225,93),(3,11),2,2)
    _line(im,(157,102,224,110),'Priority Pass',FONT)
    _prohibit(im,(176,113,205,142),'pass')
    for y,key in ((166,'ご利用のお客様へ'),(318,'ラウンジご利用時のお願い')):
        d.rectangle((39,y,82,y+13),outline=WHITE)
        _line(im,(43,y+3,78,y+10),'NOTICE')
        _line(im,(89,y+2,201,y+12),key,JA)
    _line(im,(25,193,215,205),'対象カードと搭乗券をご提示ください',JA)
    _line(im,(18,212,222,220),'Please show your credit card and boarding pass.',BOOK)
    for x in (77,163):
        d.ellipse((x-29,229,x+29,287),WHITE)
    d.rounded_rectangle((56,245,98,271),3,fill='#292632')
    d.rectangle((56,249,98,254),'#E6D4AC')
    d.rectangle((61,260,71,266),'#ECDDAC')
    d.rectangle((141,247,185,268),outline=BLACK,width=2)
    d.line((141,252,185,252),BLACK,3)
    d.line((174,248,174,268),BLACK,1)
    for i in range(7):
        d.line((144+i*4,256,144+i*4,265),BLACK,2)
    for i,(kind,ja,en) in enumerate((
            ('food','飲食物のお持ち込みはご遠慮ください','Please do not bring in food or drinks.'),
            ('phone','お電話は通話ブースをご利用ください','Please use the phone booth for calls.'),
            ('voice','大声での会話はご遠慮ください','Please keep your voice down.'))):
        y=340+i*31
        _prohibit(im,(14,y,40,y+26),kind)
        _line(im,(47,y+2,215,y+13),ja,JA_BOOK)
        _line(im,(47,y+18,207,y+25),en,BOOK)
    d.rectangle((6,435,233,451),WHITE)
    _line(im,(39,439,201,447),'Thank you for your cooperation.',BOOK,BLACK)
    return im


def _south_poster():
    """Printed chair advertisement on a separate chrome pedestal."""
    im=Image.new('RGB',(204,288),'#161923')
    d=ImageDraw.Draw(im)
    _dragon(im,(22,96,183,119),True)
    _line(im,(49,136,77,144),'open',BOOK)
    _line(im,(82,130,157,142),'8:00 – 22:00')
    _line(im,(82,151,147,159),'( L.O  21:30 )',BOOK)
    # Arc lamp, low footstool and a pale upholstered chair, as on the insert.
    d.arc((101,177,211,280),180,264,'#ADA599',1)
    d.polygon(((149,173),(155,174),(160,185),(144,188)),'#B5A89D')
    d.line((154,175,154,185),'#E6DCD5',2)
    for x in (71,135,153,191):
        d.line((x,271,x-1,287),'#AC9E90',3)
    d.rounded_rectangle((150,203,216,269),10,'#C5B5A6')
    d.rounded_rectangle((142,213,204,255),8,'#D1C2B3')
    d.rounded_rectangle((124,238,208,277),11,'#AB9887')
    d.rounded_rectangle((127,239,199,258),10,'#E1D4C8')
    d.rounded_rectangle((136,229,149,261),5,'#C7B6A7')
    d.rounded_rectangle((193,225,209,268),5,'#C7B6A7')
    d.rounded_rectangle((60,258,144,282),11,'#A9978C')
    d.rounded_rectangle((60,253,144,273),10,'#D4C4B5')
    return im


def _mini_scene(im,x,y,index):
    """Four small wayfinding sketches on South's printed holder."""
    pic=Image.new('RGB',(184,108),'#8A7662')
    d=ImageDraw.Draw(pic)
    if index==1:
        # North: metal rail, small black A-frame and gold letter band.
        d.rectangle((0,0,184,108),'#696265')
        d.rectangle((0,79,184,88),'#A78C64')
        d.rectangle((0,89,184,108),'#B2A59C')
        d.rectangle((6,18,76,89),'#26323D')
        for i in range(4):
            d.rectangle((11+i*16,27,24+i*16,86),'#58636A')
            d.line((11+i*16,34,24+i*16,39),'#978D74',3)
        d.line((6,13,65,13),'#F2BB73',4)
        d.line((124,58,184,58),'#312E2D',6)
        d.line((78,52,169,52),'#D8B36C',5)
        _line(pic,(98,41,161,48),'NORTH LOUNGE')
        d.polygon(((62,59),(77,59),(72,94),(57,94)),'#201E22')
        for v in range(63,85,4):
            d.line((64,v,71,v),STEEL,1)
    elif index==2:
        # Approach from Gate 21 with the timber-framed airline directory.
        d.rectangle((0,0,183,58),'#C3B798')
        for i in range(4):
            a=9+i*43
            d.rectangle((a,9,a+37,29),'#E3DED2')
            d.line((a+4,15,a+33,15),'#786C57',2)
        d.rectangle((10,32,175,49),'#7EBEA9')
        d.rectangle((0,60,184,108),'#454A4E')
        d.polygon(((20,60),(60,60),(35,108),(0,108)),'#F0D67C')
        d.polygon(((80,60),(153,60),(178,108),(61,108)),'#272026')
        for i in range(6):
            v=65+i*7
            d.line((82-i*3,v,151+i*4,v),'#BDBEB9',2)
    else:
        # Arrival-facing side of the PLAZA and the airline lounge portal.
        d.polygon(((0,0),(183,0),(126,46),(54,46)),'#CCB795')
        d.polygon(((0,107),(183,107),(132,70),(44,70)),'#B19A86')
        for i in range(6):
            p=8+i*30
            d.line((p,0,p+45-i*15,44),'#F5E5BD',4)
        d.rectangle((46,36,138,70),'#394D58')
        for i in range(3):
            d.rectangle((52+i*30,40,74+i*30,68),'#AAC7CC')
        if index==0:
            for i in (20,36,97,111):
                d.line((i,88,i+8,64),'#555156',3)
            d.rectangle((51,29,103,38),'#2B313A')
            d.line((55,33,99,33),'#EAE781',2)
            d.rectangle((124,41,150,96),'#29262A')
            _arrow(pic,(128,48,143,63),'up')
            d.rectangle((130,67,144,83),'#ACA59E')
        else:
            d.rectangle((0,20,58,80),'#48362E')
            for i in range(8):
                d.line((i*7,20,i*7,80),'#A57B51',3)
            d.rectangle((145,18,183,79),'#D4B489')
            d.rectangle((105,28,130,76),'#48342B')
            d.rectangle((109,32,126,58),'#696E89')
            d.polygon(((46,64),(98,58),(98,84),(46,88)),'#E6D2AA')
            d.line((45,88,100,84),'#F8CC7B',4)
    im.paste(pic.resize((92,54),Image.Resampling.LANCZOS),(x,y))


def _south_rules():
    im=Image.new('RGB',(240,464),STEEL)
    d=ImageDraw.Draw(im)
    d.rectangle((3,2,236,152),'#412C28')
    buff='#F6D7B3'
    _line(im,(13,17,227,30),'ドラゴンパス会員の方へ',JA,buff)
    _line(im,(30,37,210,48),'会員証を受付でご提示ください',JA_BOOK,buff)
    _line(im,(51,65,189,77),'本店支持使用龙腾出行会员卡',ZH,buff)
    _line(im,(15,93,225,105),'Exclusive Offer for Dragonpass Members',FONT,buff)
    d.rectangle((55,115,185,143),WHITE)
    _dragon(im,(62,121,179,138))
    for j,(floor,bg,name,kind) in enumerate((
            ('3F  /  GATE 19','#1C2D43','NORTH LOUNGE','Credit Card Members Lounge'),
            ('3F  /  GATE 21','#32231F','KIX Lounge Kansai','Airline Lounge'))):
        y=157+j*154
        d.rectangle((3,y,236,y+150),bg)
        _line(im,(14,y+9,123,y+18),kind,BOOK)
        _line(im,(140,y+9,225,y+20),floor)
        _line(im,(14,y+28,155,y+41),name)
        _line(im,(14,y+48,193,y+57),'Mainly Japan-issued credit cards' if not j else
              'Airline invitations and eligible tickets',BOOK)
        _mini_scene(im,21,y+66,2*j)
        _mini_scene(im,125,y+66,2*j+1)
        _line(im,(17,y+130,223,y+140),'Priority Pass / LoungeKey not accepted' if not j else
              '航空会社ラウンジ  KIX Lounge Kansai',JA_BOOK)
    return im


def signs():
    out={'card_panel_gates_s':_gates(),'card_panel_band_n':_band(),
         'card_panel_stop':_stop(),'card_panel_conditions_n':_north_rules(),
         'card_panel_conditions_s':_south_rules(),'card_lcd_access_n':_north_display(),
         'card_print_access_s':_south_poster(),'card_lcd_digit_2':_digit(2),
         'card_lcd_digit_3':_digit(3)}
    for side,south in (('n',False),('s',True)):
        out['card_panel_access_'+side]=_access(south)
        out['card_panel_header_'+side]=_header(south)
        out['card_panel_lift_'+side]=_lift(south)
    return out
