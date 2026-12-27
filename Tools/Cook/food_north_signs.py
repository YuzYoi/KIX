"""2F north return. Original lettering, pictograms and menu illustrations.

The references and placement notes are in Blender/food_north.py. See also
https://www.med.kindai.ac.jp/kanku/ (clinic plaque and projecting light),
https://note.com/kankoku_mania/n/n2bbd6e32e2ea (front, self-order screens),
https://www.japaholic.com/tw/article/detail/938179 (information and card desk).
Menu pictures represent categories. Timetables, prices, queue numbers,
medical offers and branch hours are not inferred from dated photographs.
"""
from math import pi, sin, cos
from PIL import Image, ImageDraw
from canyon_signs import ROOT, JA, JA_BOOK, FONT, font, legend

SCRIPT=ROOT/'Supplemental/Brush Script.ttf'
ROCK=ROOT/'Supplemental/Rockwell.ttc'
TIMES=ROOT/'Supplemental/Times New Roman Bold.ttf'
ROUND=ROOT/'Supplemental/Arial Rounded Bold.ttf'
HAND=ROOT/'Supplemental/Bradley Hand Bold.ttf'
BLACK='#17171A'
PAPER='#FFFDF7'
BLUE='#182144'
GOLD='#FFBD17'
RED='#B61123'


def _page(w,h,bg=PAPER):
    im=Image.new('RGB',(w,h),bg)
    return im,ImageDraw.Draw(im)


def _ink(im,box,txt,face,col,bold=0):
    # Mask after shaping, with optical margins independent of typeface.
    f=font(face,113)
    a,b,c,d=f.getbbox(txt,stroke_width=bold)
    layer=Image.new('L',(c-a,d-b))
    ImageDraw.Draw(layer).text((-a,-b),txt,255,font=f,stroke_width=bold)
    x,y,w,h=box
    im.paste(col,box,layer.crop(layer.getbbox()).resize((w-x,h-y),Image.Resampling.LANCZOS))


def _arches(d,x,y,w,h,colour=GOLD):
    for i in (0,1):
        pt=[(x+w*(.05+.45*i+.45*j/40),y+h*(1-.945*sin(pi*j/40)**.55))
            for j in range(41)]
        d.line(pt,colour,max(1,int(w*.104)),joint='curve')


def _logos(out):
    im,d=_page(458,64,BLACK)
    _ink(im,(7,6,452,60),"McDonald’s",ROUND,'#F2F7FF',2)
    out['lit_nmc']=im
    im,d=_page(96,96,BLACK)
    _arches(d,6,6,84,82)
    out['lit_narch']=im
    im,d=_page(230,68,BLACK)
    _ink(im,(13,1,215,51),'McCafé',SCRIPT,PAPER,1)
    d.arc((19,40,197,73),188,333,PAPER,3)
    _ink(im,(124,52,213,66),'by Barista',FONT,'#E9DED0')
    out['lit_ncafe']=im
    im,d=_page(360,58,'#301F1D')
    for y in range(0,58,7):
        d.line((0,y,360,y),'#4A2822',3)
    _ink(im,(8,4,351,54),'LAWSON',ROCK,'#E7F2FF',4)
    out['lit_nlawson']=im
    im,d=_page(384,34,'#FFFAF7')
    d.rectangle((156,0,384,34),RED)
    d.ellipse((12,2,42,32),'#D71429')
    d.ellipse((17,7,37,27),PAPER)
    d.ellipse((21,11,33,23),'#CC1328')
    _ink(im,(49,7,131,26),'MUFG',FONT,'#282227')
    _ink(im,(184,5,357,28),'三菱ＵＦＪ銀行',JA,PAPER)
    out['lit_nmufg']=im
    im,d=_page(156,86,RED)
    _ink(im,(7,5,108,41),'ATM',FONT,PAPER,2)
    legend(d,(6,43,151,60),'銀行キャッシュカード',14,PAPER,JA,'center')
    d.rounded_rectangle((115,6,148,41),6,PAPER)
    d.ellipse((119,11,145,37),RED)
    legend(d,(121,14,143,34),'¥',21,PAPER,FONT,'center')
    d.rectangle((0,64,156,86),PAPER)
    legend(d,(3,65,153,85),'ローソン銀行',15,'#124387',JA,'center')
    out['film_natm']=im
    im,d=_page(94,55,'#23539D')
    legend(d,(0,3,94,24),'クレジット',16,PAPER,JA,'center')
    legend(d,(1,27,93,53),'カード',19,PAPER,JA,'center')
    out['film_npay']=im
    im,d=_page(129,89,'#FFFBFC')
    d.rectangle((0,0,129,20),RED)
    legend(d,(4,1,124,19),'MUFG',15,PAPER)
    for i,(ja,en) in enumerate((('お引き出し','Withdrawal'),('お預け入れ','Deposit'))):
        u=5+i*62
        d.rounded_rectangle((u,32,u+56,76),3,'#E6E6EB')
        legend(d,(u+3,37,u+53,52),ja,13,BLUE,JA,'center')
        legend(d,(u+3,53,u+53,68),en,9,BLUE,FONT,'center')
    out['touch_nmufg']=im
    im,d=_page(80,48,'#27475C')
    for i in range(4):
        d.rectangle((5,5+7*i,36+7*(i%2),9+7*i),'#B3D2D9')
        d.rectangle((59,5+7*i,74,9+7*i),'#85AAB6')
    d.rectangle((5,36,75,43),'#42BCB2')
    out['monitor_nregister']=im


def _clinic(out):
    im,d=_page(296,196,'#E5E2D7')
    d.rounded_rectangle((128,9,168,56),7,'#0C3676')
    for i in range(6):
        t=i*pi/3
        x=148+9*cos(t)
        y=32+10*sin(t)
        d.ellipse((x-5,y-5,x+5,y+5),outline='#DCE9FF',width=1)
    d.ellipse((145,29,151,35),'#DCE9FF')
    legend(d,(10,66,286,93),'近畿大学医学部',26,'#221D1B',JA_BOOK,'center')
    legend(d,(7,96,289,130),'関西国際空港クリニック',25,'#221D1B',JA,'center')
    legend(d,(10,132,286,152),'Kindai University',19,BLACK,FONT,'center')
    legend(d,(4,154,292,182),'Kansai International Airport Clinic',18,BLACK,FONT,'center')
    out['print_nclinic']=im
    im,d=_page(104,104,'#11171C')
    d.rectangle((15,12,89,92),PAPER)
    for x,t in ((30,35),(40,25),(50,20),(60,26)):
        d.rounded_rectangle((x,t,x+8,60),4,'#15181D')
    d.polygon(((30,53),(68,53),(76,40),(81,42),(69,75),
               (61,84),(40,84),(30,67)),'#15181D')
    d.rectangle((47,48,55,73),PAPER)
    d.rectangle((38,57,64,65),PAPER)
    out['way_nhand']=im
    im,d=_page(80,246,'#1635A6')
    d.rectangle((0,0,80,36),PAPER)
    d.ellipse((26,4,53,31),RED)
    d.rectangle((36,8,43,27),PAPER)
    d.rectangle((30,14,49,21),PAPER)
    for i,t in enumerate(('近畿大学医学部','関西国際空港','クリニック')):
        legend(d,(2,46+18*i,78,62+18*i),t,13,PAPER,JA,'center')
    d.rectangle((6,116,74,143),PAPER)
    d.polygon(((10,129),(33,119),(33,125),(69,125),
               (69,134),(33,134),(33,140)),RED)
    for i,t in enumerate(('Kindai University','Kansai','International','Airport Clinic')):
        legend(d,(4,156+16*i,76,169+16*i),t,10,PAPER,FONT,'center')
    out['way_nclinic']=im
    im,d=_page(320,45,'#212329')
    d.line((22,36,22,8),PAPER,4)
    d.line(((8,20),(22,6),(36,20)),PAPER,4)
    d.rectangle((47,4,82,40),PAPER)
    d.rectangle((61,9,68,34),'#182024')
    d.rectangle((52,18,77,25),'#182024')
    legend(d,(94,3,307,25),'関西国際空港クリニック',19,PAPER,JA)
    legend(d,(95,25,318,42),'Kansai International Airport Clinic',13,'#E6F3AB')
    out['way_nbranch']=im


def _information(out):
    im,d=_page(501,48,'#EEEDE7')
    d.line((12,25,34,14),'#5DA8BD',17)
    d.line((12,25,30,38),'#B53475',17)
    d.ellipse((4,16,22,34),BLUE)
    d.ellipse((8,20,18,30),PAPER)
    d.ellipse((26,6,42,22),'#5DA8BD')
    d.ellipse((22,29,38,45),'#B53475')
    _ink(im,(52,7,132,41),'KIX',FONT,BLUE)
    _ink(im,(153,11,490,41),'Information Center',FONT,BLUE)
    out['panel_ninfo']=im
    im,d=_page(98,98,'#26262A')
    d.ellipse((2,2,95,95),PAPER)
    d.ellipse((11,11,86,86),PAPER,'#211F24',2)
    _ink(im,(38,19,60,76),'i',TIMES,'#29232A')
    out['way_ninfo']=im
    im,d=_page(138,36)
    legend(d,(5,3,133,19),'T 1   O C',17,BLACK,FONT,'center')
    legend(d,(4,20,134,33),'Terminal 1 Operation Center',9,BLACK,FONT,'center')
    out['panel_noc']=im
    im,d=_page(275,105,'#699BB7')
    _ink(im,(10,9,267,33),'KIX-ITM CARD',TIMES,PAPER,1)
    for i,(b,c) in enumerate((('#1E354F','#6494BE'),('#91611C','#F1CE5F'))):
        x=40+99*i
        d.rounded_rectangle((x,42,x+93,98),5,b)
        d.ellipse((x+5,46,x+85,83),c)
        d.polygon(((x+7,57),(x+69,73),(x+3,92),(x+23,74)),b)
        legend(d,(x+4,82,x+90,94),'KIX-ITM CARD',10,PAPER,FONT)
        d.line((x+57,46,x+81,74),PAPER,1)
    out['panel_ncard']=im
    im,d=_page(164,64,'#423034')
    legend(d,(1,1,163,29),'Information',27,PAPER,FONT,'center')
    d.ellipse((65,31,98,63),PAPER)
    legend(d,(70,32,94,61),'i',25,'#423034',TIMES,'center')
    out['panel_nhelp']=im
    im,d=_page(201,112,'#DDEEEE')
    d.rectangle((0,0,201,26),'#1A448A')
    legend(d,(5,0,196,26),'関西国際空港',17,PAPER,JA,'center')
    legend(d,(5,31,196,48),'Kansai International Airport',13,BLUE,FONT,'center')
    for i,s in enumerate(('案内','アクセス','フロアマップ')):
        x=4+65*i
        d.rectangle((x,55,x+61,99),('#5AA8B6','#306894','#B53B78')[i])
        legend(d,(x+2,58,x+59,93),s,12,PAPER,JA,'center')
    out['lcd_nguide']=im
    im,d=_page(192,104,'#174F80')
    d.rectangle((0,22,191,49),'#058AA0')
    legend(d,(5,2,187,21),'KIX   Information',15,PAPER,FONT,'center')
    legend(d,(3,23,189,47),'関西国際空港 ご案内',15,PAPER,JA,'center')
    for i,s in enumerate(('フロアマップ','施設','交通アクセス','お食事','お買い物','サービス')):
        x=3+(i%3)*63
        y=52+25*(i//3)
        d.rectangle((x,y,x+60,y+22),PAPER)
        legend(d,(x+1,y,x+59,y+21),s,11,BLUE,JA,'center')
    out['touch_ndirectory']=im


def _contents(out):
    # White shelf tags and alternating carton groups; individual SKUs and
    # prices do not survive enlargement and are deliberately unspecified.
    im,d=_page(126,206,'#423E39')
    for i in range(4):
        y=2+51*i
        for j in range(8):
            x=2+15.5*j
            col=('#EBA84F','#B93E33','#E3CE9B','#427A56','#245992','#E5DACA')[(i+int(j/2))%6]
            top=y+3+((j//3+i)%3)*3
            d.rectangle((x+3,top,x+10,top+6),PAPER)
            d.rounded_rectangle((x,top+5,x+13,y+41),3,col)
            d.rectangle((x+1,top+16,x+12,top+26),PAPER)
            d.line((x+4,top+18,x+10,top+22),col,2)
            d.line((x+2,y+34,x+11,y+34),'#F4D29D',1)
        d.rectangle((0,y+42,125,y+49),'#E8DED0')
        for x in range(6,124,31):
            d.rectangle((x,y+42,x+19,y+49),'#FEF1C5')
            d.line((x+3,y+45,x+10,y+45),'#985343',2)
    out['panel_nrack']=im
    im,d=_page(243,162,'#CEAD81')
    d.ellipse((-32,-70,178,177),'#E3C395')
    _arches(d,-13,2,276,161,'#E9B454')
    for x in range(0,243,8):
        for y in range(0,162,8):
            d.ellipse((x,y,x+4,y+4),'#F0D1A3')
    # Lower third of the patterned wall is covered by upholstered benches.
    out['panel_nmural']=im.crop((0,0,243,110))
    im,d=_page(386,90,'#302E2D')
    for x in (2,114,254,382):
        d.line((x,3,x,86),'#B8AD99')
    for x,t,r,b,s,f in ((7,5,109,28,'ESPRESSO',TIMES),(5,33,110,83,'TREAT',TIMES),
                        (120,4,250,25,'ROASTED & BREWED',HAND),
                        (124,26,247,57,'McCafé',SCRIPT),(125,60,249,87,'CAPPUCCINO',TIMES),
                        (261,5,377,25,'KISS GOODBYE',HAND),(260,28,377,63,'Mondays',SCRIPT),
                        (261,65,374,85,'CAFFÈ LATTE',TIMES)):
        _ink(im,(x,t,r,b),s,f,'#E7DCCC')
    out['panel_ncoffee']=im


def _menu(out):
    def burger(d,x,y,w):
        def box(a,b,c,e):
            return (x+a*w,y+b*w,x+c*w,y+e*w)
        d.ellipse(box(-.52,.67,.52,.82),'#D6B684')
        d.rounded_rectangle(box(-.48,.47,.48,.73),w*.09,'#DF8A35')
        for i in (0,.178):
            d.rounded_rectangle(box(-.5,.456-i,.5,.586-i),w*.06,'#6E3825')
            d.polygon([(x+k*w,y+(h-i)*w) for k,h in
                       ((-.5,.43),(-.25,.542),(.46,.46),(.472,.394),(-.47,.396))],'#FBC72F')
        d.rounded_rectangle(box(-.49,.216,.49,.311),w*.04,'#7F9F37')
        d.pieslice(box(-.478,-.026,.478,.468),180,360,'#EBA046')
        for i in range(8):
            a=(-.325+i*.09)*w
            b=(.117+.031*sin(i*4))*w
            d.ellipse((x+a,y+b,x+a+w*.04,y+b+w*.025),'#FADE9D')
    def cup(d,x,y,colour):
        d.ellipse((x-21,y+54,x+22,y+62),'#DDAC75')
        d.polygon(((x-18,y+9),(x+18,y+9),(x+14,y+57),(x-14,y+57)),colour)
        d.ellipse((x-20,y,x+20,y+13),'#F6F1D1','#C4AD91')
        d.ellipse((x-15,y+3,x+15,y+10),'#79492B')
        _arches(d,x-9,y+22,18,16)
        d.line((x-12,y+43,x+12,y+43),PAPER,2)
    im,d=_page(191,106,'#FFF7E5')
    legend(d,(4,2,187,28),'ハンバーガー',20,'#713525',JA,'center')
    burger(d,50,32,74)
    burger(d,142,39,64)
    out['lcd_nburgers']=im
    for cafe in (False,True):
        im,d=_page(182,99,'#F3CB82' if cafe else '#FFF3CB')
        legend(d,(4,0,178,29),'McCafé' if cafe else 'ドリンク',25,'#532B21',
               SCRIPT if cafe else JA,'center')
        for i,col in enumerate(('#825638','#C77D44','#EEE4C4') if cafe else ('#739146','#D78E27','#C83F33')):
            cup(d,35+i*55,31,col)
        out['lcd_ncafe' if cafe else 'lcd_ndrinks']=im
    im,d=_page(147,82,'#EFF4F6')
    d.rectangle((0,0,146,15),'#243648')
    _arches(d,60,22,27,24)
    legend(d,(4,47,143,65),'商品お受け取り',13,BLUE,JA,'center')
    legend(d,(4,65,143,81),'Pick Up',11,BLUE,FONT,'center')
    out['lcd_ncollect']=im
    im,d=_page(88,188)
    _arches(d,32,8,24,22)
    legend(d,(4,33,84,49),'ご注文',14,BLACK,JA,'center')
    burger(d,44,60,65)
    d.rounded_rectangle((9,134,79,170),3,GOLD)
    legend(d,(12,137,76,151),'はじめる',12,BLACK,JA,'center')
    legend(d,(12,154,76,166),'Start',10,BLACK,FONT,'center')
    out['touch_norder']=im


def signs():
    out={}
    for paint in (_logos,_clinic,_information,_contents,_menu):
        paint(out)
    return {'food_'+key:im for key,im in out.items()}
