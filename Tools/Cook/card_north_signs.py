"""Original vector redraws for NORTH LOUNGE at KIX, August 2026.

Directory and equipment layout, including the two angled partitions:
https://ci159.com/kansai-airport-202605/
https://ci159.com/wp-content/uploads/2026/07/IMG_1519-2.jpg
The Wi-Fi octopus, maido smoke trail and address of the location:
https://www.kansai-airports.co.jp/news/j-260304-pressrelease-northlounge/
https://blog.ruikorea.com/kixlounge/
Close views of the four clock plates, dispenser graphics and reception:
https://nrtlog.com/entry/lounge/kix/north-lounge
https://averylives.com/kansai-airport-north-lounge-jcb-review/
Items on the newspapers and device interfaces are illustrative. No working
QR data, credentials, live menus or customer information are embedded.
"""
from math import pi, sin, cos
from random import Random

from PIL import Image, ImageDraw
from airside_signs import _title, JAPANESE, LATIN, THIN, TYPE

ITALIC = TYPE/'Supplemental/Times New Roman Italic.ttf'
CREAM = '#FAF5E6'
GOLD = '#D0B281'
INK = '#2E292A'
PAPER = '#EDE7D9'
LIGHT = '#FFFFFF'


class _Sheet:
    """Small signs can share the high-resolution setting of larger panels."""
    def __init__(self,w,h,background=INK):
        self.im=Image.new('RGB',(w*3,h*3),background)
        self.d=ImageDraw.Draw(self.im)
        self.size=(w,h)

    def word(self,x,y,t,size,ink=CREAM,font=LATIN,width=None):
        _title(self.d,(x*3,y*3),t,round(size*3),ink,font,width*3 if width else None)

    def bar(self,x,y,u,v,ink):
        self.d.rectangle((x*3,y*3,u*3,v*3),ink)

    def line(self,points,ink=CREAM,thickness=1):
        self.d.line([(x*3,y*3) for x,y in points],ink,max(1,round(thickness*3)),joint='curve')

    def edge(self,x,y,u,v,ink=CREAM,thickness=1):
        self.line(((x,y),(u,y),(u,v),(x,v),(x,y)),ink,thickness)

    def dot(self,x,y,r,ink=CREAM):
        self.d.ellipse(((x-r)*3,(y-r)*3,(x+r)*3,(y+r)*3),ink)

    def arc(self,x,y,r,start,end,ink=CREAM,thickness=1):
        self.d.arc(((x-r)*3,(y-r)*3,(x+r)*3,(y+r)*3),
                   start,end,ink,max(1,round(thickness*3)))

    def poly(self,p,ink):
        self.d.polygon([(x*3,y*3) for x,y in p],ink)

    def done(self):
        return self.im.resize(self.size,Image.Resampling.LANCZOS)


def _directory():
    # Reconstruct the plan from the guide's own symbols. The real sign
    # retains four seat marks on the magazine side of the long partition.
    p=_Sheet(576,336,'#302C2A')
    p.word(282,34,'Credit Card Members Lounge',16,CREAM,THIN)
    p.line(((175,50),(399,50)))
    p.word(217,73,'N O R T H',31,CREAM,LATIN,133)
    p.word(361,73,'LOUNGE',31,CREAM,THIN,134)
    def xy(x,y):return (14+x*11.54,243-y*11.65)
    def line(*pairs):
        p.line([xy(*pair) for pair in pairs],'#E8DED0',.88)
    def row(x,y,n,sx,sy=0):
        for i in range(n):
            u,v=xy(x+sx*i,y+sy*i)
            p.edge(u-2.9,v-2.25,u+2.9,v+2.25,CREAM,.76)
    def pair(x,y,n,sx,sy=0,vertical=False):
        for j in (-1,1):
            row(x+j*.529*vertical,y+j*.545*(not vertical),n,sx,sy)
        for i in range(n):
            u,v=xy(x+i*sx,y+i*sy)
            p.arc(u,v,2.47,0,360,CREAM,.82)
    line((35.96,3.62),(35.96,9.6),(0,9.6),(0,4),(6.8,4),(6.8,0),
         (35.96,0),(35.96,1.68))
    line((0,4.62),(5.64,4.62),(5.64,4))
    line((0,6.07),(.56,6.07),(.56,9.08),(4.23,9.08),(4.23,6.07),(5.6,6.07))
    line((5,6.07),(5,9.6))
    line((6.65,6.07),(7.86,6.07),(7.86,9.6))
    line((7.86,9.16),(35.96,9.16))
    line((6.8,4.51),(7.48,4.51),(7.48,1.55),(6.8,1.55))
    for x in (12.70,19.90,27.10,34.30):line((x-.16,9.2),(x-.16,9.58),(x+.16,9.58),(x+.16,9.2))
    for x,n,dx in ((8.76,4,1.02),(13.46,6,1.08),(20.52,6,1.06),(27.60,8,.807),(35.15,1,0)):
        row(x,8.87,n,dx)
    for x in (1.41,3.31):pair(x,6.81,3,0,.84,True)
    row(.85,4.92,6,.828)
    for y in (6.42,7.09):row(8.33,y,3,.951)
    pair(8.05,1.85,4,0,.782,True)
    pair(10.94,3.13,1,0)
    pair(12.51,6.16,4,.936,.108)
    row(17.92,6.12,7,1,.078)
    pair(19.61,4.966,1,0,0,True)
    pair(21.92,5.14,1,0,0,True)
    row(25.63,6.67,4,.89)
    pair(29.19,7.22,5,.861)
    pair(33.94,5.997,1,0,0,True)
    row(35.56,6.79,3,0,.763)
    line((12.31,0),(11.54,4.3),(11.81,4.92),(12.53,5.25),(15.49,5.61),
         (15.89,5.93),(15.63,6.09),(12.16,5.70),(11.83,5.0))
    line((14.16,5.5),(14.16,3.46))
    line((14.16,2.1),(14.16,0))
    line((15.94,2.35),(17.3,2.35),(17.3,0))
    line((17.35,3.35),(17.35,4.43),(21,4.43),(21,3.60),(22.28,3.60),
         (22.28,4.43),(24.04,4.43),(24.04,3.60),(25.13,3.60))
    line((17.52,5.31),(23.22,5.82),(23.68,6.18),(23.4,6.34),(17.71,5.87),
         (17.28,5.44),(17.52,5.31))
    line((25.08,0),(25.08,4.36),(27.53,4.36))
    line((29.10,4.36),(30.54,4.36),(31,3.98),(31,0))
    line((24.94,5.46),(25.30,5.96),(32.4,5.96),(32.81,5.69),(32.81,5.08),
         (33.24,5.08),(33.24,5.46),(24.94,5.46))
    line((31.84,2.63),(33.61,2.63),(33.61,0))
    for x in (25.66,27.67,28.31,30.37):row(x,1.45,3,0,.915)
    p.word(*xy(6.42,8.27),'maido',8.4,CREAM,ITALIC)
    p.bar(82,155,93,157,CREAM)
    for x,y,t in ((13.15,2.03,'M'),(18.63,2.12,'W'),(15.59,1.15,'WC')):
        p.word(*xy(x,y),t,9)
    p.edge(406,181,419,200)
    p.word(412,191,'TEL',5.4)
    p.bar(122,225,136,240,CREAM)
    for i in range(3):
        for j in range(2):p.bar(124+4*i,227+j*4,126+4*i,229+j*4,INK)
    p.bar(126,236,132,237,INK)
    p.word(128,254,'Food Vending Machine',6.4)
    p.bar(106,262,150,276,'#F9F8EF')
    p.word(128,269,'FamilyMart',7,'#186A95')
    p.bar(354,184,379,194,'#B4343F')
    p.word(366,189,'You are here',5.6)
    for x,y in ((6.18,4.05),(7.36,.32),(21.00,.32),(34.83,.32),(35.85,3.01)):
        u,v=xy(x,y)
        p.bar(u-4,v-5,u+4,v+4,'#61874A')
        p.word(u,v,'>',8)
    p.word(427,220,'Entrance',7)
    items=(('現在地','You are here'),('男性用お手洗い',"Men's Restroom"),
           ('女性用お手洗い',"Women's Restroom"),('ベビーシート','Diaper Changing'),
           ('多目的お手洗い','Accessible Restroom'),('喫煙所','Smoking Room'),
           ('電話ブース','Telephone Booth'),('フード自販機','Food Vending Machine'),
           ('非常口','Emergency Exit'))
    for i,(jp,en) in enumerate(items):
        x,y=470,134+i*18
        p.dot(x,y,3.7,'#D4BA8D' if i else '#C3423F')
        p.word(x+44,y-3,jp,7.5,CREAM,JAPANESE,74)
        p.word(x+44,y+4,en,6.5,CREAM,THIN,74)
    return p.done()


def _wifi():
    p=_Sheet(116,123,'#232124')
    for r in (17,25,33):p.arc(58,47,r,230,310,GOLD,4)
    p.dot(58,47,10,GOLD)
    p.line(((62,43),(75,36)),GOLD,1.8)
    p.dot(54.5,44,1.45,INK)
    p.dot(61.5,44,1.45,INK)
    p.arc(58,47,6,10,170,INK,2)
    p.word(58,67,'Free Wi-Fi',14,GOLD,THIN)
    # Nonfunctional fine print where the on-site sign carries a scan target.
    rng=Random(411)
    p.bar(45,80,71,106,PAPER)
    for i in range(13):
        for j in range(13):
            if rng.randrange(2):p.bar(47+i*1.7,82+j*1.7,48+i*1.7,83+j*1.7,INK)
    p.word(58,114,'NORTH  LOUNGE',5,GOLD)
    return p.done()


def _smoke(small=False):
    p=_Sheet(90,90,'#69676A') if small else _Sheet(172,114,'#342F30')
    if small:
        p.bar(16,60,66,65,CREAM)
        p.bar(69,60,75,65,CREAM)
        p.line(((72,57),(72,43),(68,38),(50,37),(42,32),(42,23)),CREAM,3)
        p.line(((65,57),(65,48),(58,45),(45,45),(35,37),(35,29)),CREAM,2)
    else:
        p.word(106,33,'maido',33,GOLD,ITALIC)
        p.line(((56,31),(52,40),(60,47),(58,54),(51,57),(51,68)),GOLD,2)
        p.bar(56,65,142,72,GOLD)
        p.bar(50,65,52,72,GOLD)
        p.word(93,93,'Smoking room',14,GOLD,THIN)
        p.line(((26,70),(26,32)),GOLD,4)
        p.line(((14,43),(26,29),(38,43)),GOLD,4)
    return p.done()


def _person(p,x,y,kind):
    p.dot(x,y-24,5.25,GOLD)
    if kind=='access':
        p.arc(x-1,y+9,14,5,257,GOLD,4)
        p.line(((x,y-17),(x,y+2),(x+14,y+2),(x+23,y+18)),GOLD,5)
        p.line(((x,y-9),(x+12,y-9)),GOLD,3)
    else:
        p.line(((x-10,y+3),(x-8,y-14),(x+8,y-14),(x+10,y+3)),GOLD,4)
        if kind=='women':p.poly(((x-4,y-14),(x+4,y-14),(x+12,y+8),(x-12,y+8)),GOLD)
        else:p.bar(x-6,y-14,x+6,y+7,GOLD)
        for s in (-4,4):p.line(((x+s,y+6),(x+s,y+26)),GOLD,5)


def _facility(kind):
    if kind=='tel':
        p=_Sheet(96,124)
        p.arc(61,43,29,125,232,GOLD,9)
        for y in (20,66):p.line(((39,y+4),(53,y-4)),GOLD,12)
        p.word(48,96,'TEL',20,GOLD)
    elif kind=='restroom':
        p=_Sheet(184,119)
        for i,k in enumerate(('access','men','women')):_person(p,37+55*i,48,k)
        p.line(((13,79),(171,79)),GOLD)
        p.word(92,98,'Restroom',16,GOLD,THIN)
    else:
        p=_Sheet(86,108)
        _person(p,42,42,kind)
        p.word(43,88,{'men':'MEN','women':'WOMEN','access':'Accessible'}[kind],10,GOLD)
    return p.done()


def _rhombus():
    p=_Sheet(168,168,'#E9DFCB')
    for x in range(-84,252,28):
        for k in range(11):
            u=x+(k%2)*14
            y=k*16.8
            p.line(((u-14,y),(u,y-16.8),(u+14,y)),'#C8B99F',1.3)
            p.line(((u-14,y+1.6),(u,y-15.2),(u+14,y+1.6)),'#FFF7E8',1.3)
    return p.done()


def _news(i):
    p=_Sheet(94,117,PAPER)
    main=('#3D554C','#995442','#344661','#2E3734')[i]
    p.bar(3,3,91,21,main)
    p.word(47,12,('旅と空','関西紀行','大阪の街','風景')[i],14,CREAM,JAPANESE)
    p.bar(5,25,89,63,('#A2C1CA','#B19D6F','#B9C9B1','#A5B4BB')[i])
    p.dot(66,36,7,'#EFE2C7')
    for j in range(15):
        h=5+(3*i+j*19)%24
        x=5+j*5.6
        p.bar(x,63-h,x+5.4,63,main)
        for k in range((h-2)//6):p.bar(x+2,60-6*k,x+3,61-6*k,'#DDBD87')
    for j in range(4):
        x=5+j*22
        p.bar(x,68,x+18,71,main)
        for k in range(12):p.bar(x,74+k*3,x+18-(j*k%4),74.9+k*3,'#78716B')
    return p.done()


def _menu():
    p=_Sheet(182,242,'#24232D')
    # Takoyaki on a small holder at the islet end.
    p.d.pieslice((-450,-357,346,241),0,180,fill='#F4E4CC')
    p.bar(0,58,87,75,'#F4E4CC')
    p.word(48,25,'PREMIUM',15,INK)
    p.word(48,47,'MENU',23,INK)
    for x,y,r in ((122,28,22),(157,39,18),(134,43,21)):
        p.dot(x,y,r,'#7D3D20')
        p.dot(x-2,y-3,r*.88,'#BC6730')
        for i in range(4):
            p.line([(x-12+v*3,y-11+i*6+sin(v*.8+i)*2) for v in range(9)],'#ECD5AC',1.4)
        for i in range(11):
            a=i*2.7
            p.dot(x+cos(a)*i*1.65,y+sin(a)*i*1.65,1.05,'#545839')
    p.word(45,66,'受付にてご注文ください',6.2,'#A24C3B',JAPANESE,73)
    for y,cat in ((87,'Alcoholic Beverages'),(186,'Food')):
        p.edge(9,y-7,172,y+7,GOLD,.8)
        p.word(90,y,cat,8,GOLD)
    for i,(jp,en,price) in enumerate((('アサヒスーパードライ','Asahi Super Dry','1,000'),
            ('レモンチューハイ','Lemon Chu-Hi','800'),('角ハイボール','Kaku Highball','800'),
            ('ブラックニッカ ハイボール','Nikka Highball','800'),('たこ焼き  6個','Takoyaki','900'))):
        y=104+i*20 if i<4 else 205
        p.word(66,y,jp,7.8,'#FFD27D',JAPANESE,112)
        p.word(66,y+8,en,6.3,PAPER,THIN)
        p.word(152,y+2,price+' 円',8.2,CREAM,JAPANESE,36)
    p.bar(0,228,182,242,'#F0DDC6')
    p.word(91,235,'N O R T H   L O U N G E',6.8,INK)
    return p.done()


def _signage():
    data={}
    def add(key,p):data[key]=p.done()
    p=_Sheet(208,58,'#F6F9F4')
    p.bar(0,0,208,9,'#3B9E51')
    p.bar(0,48,208,58,'#1267A8')
    p.word(104,29,'FamilyMart',33,'#09669F',LATIN,188)
    add('panel_family',p)
    # Number pad and selection strip below the FamilyMart header.
    # https://tatsuyayabuuchi.com/?p=10838
    p=_Sheet(102,120)
    for k,txt in enumerate((*'123456789','訂正','0','購入')):
        x,y=34*(k%3),30*(k//3)
        bg=('#BB452C','#C9B89D','#31778E')[k%3] if k>8 else '#E2DCC8'
        p.bar(x,y,x+34,y+30,bg)
        p.word(x+17,y+15,txt,13 if len(txt)>1 else 21,
               LIGHT if k in (9,11) else INK,JAPANESE,28)
    add('panel_keys',p)
    p=_Sheet(196,30,PAPER)
    p.bar(0,0,196,6,'#385371')
    for i,txt in enumerate(('商品を選ぶ','番号を押す','支払い','取り出し')):
        x=3+48*i
        p.dot(x+6,17,6,INK)
        p.word(x+6,17,str(i+1),8,CREAM)
        p.word(x+29,17,txt,7,INK,JAPANESE,30)
    add('print_machine',p)
    p=_Sheet(144,56,'#087B4B')
    p.bar(81,7,113,49,'#EBFFF0')
    p.dot(94,16,4,'#087B4B')
    p.line(((85,26),(94,22),(106,30)), '#087B4B',4)
    p.line(((85,43),(95,28),(104,43)), '#087B4B',5)
    p.line(((20,28),(63,28)),LIGHT,5)
    p.line(((36,13),(19,28),(36,43)),LIGHT,5)
    add('lit_exit',p)
    data['lit_right']=data['lit_exit'].transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    for s in ('osaka','hongkong','paris','honolulu'):
        p=_Sheet(144,25,'#4A3831')
        p.word(72,12.5,'HONG KONG' if s=='hongkong' else s.upper(),18,CREAM,THIN,135)
        add('panel_'+s,p)
    p=_Sheet(120,52)
    for i in range(2):
        x=31+58*i
        if i:p.line(((x-10,14),(x-10,34),(x+12,34),(x+12,14),(x-10,14)),PAPER,3)
        else:p.bar(x-12,24,x+13,29,CREAM)
        p.arc(x,26,19,0,360,'#DC705B',3)
        p.line(((x-13,12),(x+13,39)),'#E2705B',3)
    add('print_rule',p)
    p=_Sheet(134,172)
    p.word(67,14,'NORTH LOUNGE',13,CREAM)
    p.line(((6,25),(128,25)),GOLD)
    for i,(j,e) in enumerate((('ご利用のお願い','Lounge guidelines'),
          ('搭乗券をお見せください','Boarding pass'),('ラウンジ内禁煙','No smoking'),
          ('通話は電話ブースで','Use the phone booth'))):
        y=42+i*32
        p.dot(14,y+3,6,'#AF684D' if i>1 else GOLD)
        p.word(75,y,j,8.1,CREAM,JAPANESE,99)
        p.word(75,y+11,e,7.3,CREAM,THIN,99)
    add('print_notice',p)
    p=_Sheet(126,94,PAPER)
    p.word(63,13,'お買い物の手順',11,INK,JAPANESE)
    for i,t in enumerate(('商品を選ぶ','番号を押す','お支払い')):
        p.dot(15,32+i*20,7,'#36767C')
        p.word(15,32+i*20,str(i+1),9)
        p.word(67,31+i*20,t,10,INK,JAPANESE)
    add('print_help',p)
    p=_Sheet(100,24)
    p.word(50,12,'商品取出口',13,CREAM,JAPANESE)
    add('print_pickup',p)
    p=_Sheet(110,58,'#62D1D3')
    p.bar(0,0,110,15,'#3077A7')
    p.word(55,7,'お支払い',10,CREAM,JAPANESE)
    for i,col in enumerate(('#3F7090','#EBA841','#649371','#C05C56')):
        x=i*25+8
        p.bar(x,21,x+20,46,LIGHT)
        p.bar(x+2,25,x+18,34,col)
    add('lcd_payment',p)
    p=_Sheet(84,34,'#321D16')
    p.word(42,17,'J    19',23,'#FF8038')
    add('lcd_paynum',p)
    p=_Sheet(108,46,'#314CB4')
    p.word(54,24,'WELCOME',12,LIGHT)
    add('lcd_pos',p)
    return data


def _dispensers():
    p=_Sheet(168,105,'#181A21')
    for i,text in enumerate(('Coffee','Espresso','Latte','Matcha','Iced coffee','Cappuccino','Hot milk','Hot water')):
        x,y=23+i%4*40,22+i//4*48
        p.arc(x+9,y,6,256,94,'#A7D9DD',2)
        p.d.rounded_rectangle(((x-10)*3,(y-5)*3,(x+10)*3,(y+9)*3),8,'#B5D5D1')
        p.d.ellipse(((x-9)*3,(y-8)*3,(x+9)*3,(y-1)*3),
                    ('#8A5A41','#644538','#E5C693','#87A55C','#6E4332',
                     '#B48662','#EBE3CB','#81C9D7')[i])
        p.bar(x-12,y+11,x+12,y+12,'#647F7F')
        p.word(x,y+20,text,6.5,'#DBECF4',THIN,38)
    data={'lcd_coffee':p.done()}
    for kind in ('soup','soda'):
        p=_Sheet(114,155,'#DCEEF3')
        p.word(57,15,'ドリンクを選んでください',7.5,'#42464D',JAPANESE,104)
        if kind=='soda':
            for i,(t,m) in enumerate((('Cola','#BF342E'),('Zero','#211C23'),('カルピス','#294C94'),
                    ('Orange','#DE8B28'),('緑茶','#468545'),('ソーダ','#7F95B4'),
                    ('Lemon','#DCB94E'),('REAL GOLD','#AD5232'),('Apple','#7DA44C'))):
                x,y=24+33*(i%3),42+33*(i//3)
                p.dot(x,y,14.2,m)
                p.word(x,y,t,7,CREAM,JAPANESE if i in (2,4,5) else LATIN,25)
        else:
            for i,t in enumerate(('ポタージュ','オニオン','コーン','スープ')):
                x,y=33+48*(i%2),52+47*(i//2)
                p.dot(x,y,21.5,('#B88F34','#D57D3D','#D5A54C','#4F8389')[i])
                p.word(x,y,t,7.6,LIGHT,JAPANESE,37)
        p.bar(0,134,114,155,'#397EB1')
        p.word(57,144,'日本語   English   中文',7.5,LIGHT,JAPANESE)
        data['lcd_'+kind]=p.done()
    p=_Sheet(152,41,'#45434B')
    p.word(76,12,'コーヒー   Coffee',12,CREAM,JAPANESE)
    p.word(76,29,'HOT   /   ICED',8,'#B3D3E3')
    data['print_blend']=p.done()
    p=_Sheet(84,76,'#405D7D')
    p.word(42,24,'氷',24,LIGHT,JAPANESE)
    p.word(42,54,'ICE',17,LIGHT,THIN)
    data['panel_ice']=p.done()
    p=_Sheet(176,222,'#242130')
    p.word(88,18,'Enjoy French Soda!',18,CREAM,ITALIC)
    p.word(88,37,'フレンチソーダ',9,GOLD,JAPANESE)
    p.line(((12,48),(164,48)),GOLD,.8)
    for i,t in enumerate(('Ice','Syrup','Soda')):
        x=34+i*54
        p.line(((x-13,59),(x-10,84),(x+10,84),(x+13,59)),PAPER,1.3)
        if i:p.bar(x-8,79,x+8,82,'#D68E37')
        if i==2:p.bar(x-8,67,x+8,79,'#93C6D7')
        for j in range(3):p.edge(x-7+j*5,73-j*4,x-1+j*5,79-j*4,CREAM,.85)
        p.word(x,94,str(i+1)+'  '+t,9)
    for i,(name,col) in enumerate((('Mojito','#85A962'),('Elderflower','#F2D583'),
            ('Blue Curaçao','#188FC2'),('Green Apple','#B3D98D'),('Cassis','#BF4255'),
            ('Passion Fruit','#D3833A'))):
        x,y=22+i%2*82,122+33*(i//2)
        p.dot(x,y,10,col)
        p.word(x+35,y,name,8,CREAM,THIN,45)
        p.line(((x-9,y+15),(x+56,y+15)),'#7E756A',.7)
    data['print_summer']=p.done()
    # Diamond shoulder tags and paired counter cards. The six recipes and
    # their order are legible in the July 2026 photographs at ci159.com.
    for i,(flavor,colour) in enumerate((('Mojito','#537C54'),('Elderflower','#CAA341'),
            ('Blue Curaçao','#427AA9'),('Green Apple','#79924D'),
            ('Black Currant','#783959'),('Passion Fruit','#BA612E'))):
        p=_Sheet(68,92,'#E7E0CD')
        for j in range(8):
            y=10+12*j
            x=7+(j%3)*4
            p.dot(x,y,6,colour)
            p.arc(56,80-y,9,40,178,colour,1.7)
        p.poly(((34,12),(64,43),(34,74),(4,43)),PAPER)
        p.word(34,40,'GIFFARD',9.8,INK,LATIN,46)
        p.word(34,53,flavor,6.4,INK,THIN,44)
        p.bar(11,81,57,86,colour)
        data['print_syrup'+str(i)]=p.done()
        p=_Sheet(74,49,'#211F23')
        p.edge(2,2,72,47,'#D7D0BD')
        p.dot(37,12,6,CREAM)
        p.word(37,12,str(i+1),8.6,INK)
        p.word(37,29,flavor,8.8,CREAM,THIN,64)
        p.bar(28,38,46,41,colour)
        data['print_flavor'+str(i)]=p.done()
    data['print_wrapping']=_wrapping()
    data['print_slots']=_slots()
    return data


def _slots():
    # Folded card clips. Wall-side row numbers follow the visible numbers
    # in https://www.kurashi-tabi.com/entry/north-lounge. Omit dated prices.
    out=Image.new('RGB',(360,84),PAPER)
    for row,labels in enumerate(((1,2,3,4,5,6,7,8,9),(1,2,3,4,5,6,7,8,9),
            (1,2,3,5,7,9),(1,3,5,7,9),(1,3,5,7,9),(1,2,3,4,5,6,7,8,9))):
        p=_Sheet(360,14,'#DAD9CB')
        for i,n in enumerate(labels):
            x=36*(n-1) if row==2 else 360*i/len(labels)
            p.bar(x+1,1,x+18,13,'#272826')
            p.word(x+9,7,str(50-row*10+n),10,'#FFE59B',LATIN,15)
            for j in range(3):
                p.bar(x+21,3+j*3,x+31+j,4+j*3,'#9C998D')
        out.paste(p.done(),(0,row*14))
    return out


def _wrapping():
    """Category silhouettes from the six shelves, not a fixed inventory.
    https://www.kurashi-tabi.com/entry/north-lounge
    https://blog.ruikorea.com/kixlounge/
    """
    out=Image.new('RGB',(224,390),PAPER)
    rng=Random(615)
    colors=('#766150','#363433','#443833','#ECE7D6','#F8E5B2','#F5ECDA',
            '#D7BE7C','#AD7A43','#D5A458','#BD8047','#B7724A','#C18A50',
            '#CC984F','#B48B63','#BC3626','#F0D9CA','#904234','#539046',
            '#E8E1D7','#AB3937')
    for t,color in enumerate(colors):
        p=_Sheet(56,78,color)
        ink=('#A72F27','#7C392C','#426735','#F3E498')[t%4]
        if t<3:
            for i in range(89):
                p.dot(rng.randrange(56),rng.randrange(78),rng.random()+.5,'#837969')
            p.bar(6,20,50,39,PAPER)
            p.bar(6,17,50,22,ink)
            p.word(28,30,'おむすび',9,INK,JAPANESE,37)
            p.dot(34,51,8,ink)
        elif t<6:
            # White bread, egg and salad sandwich sections.
            for i,x in enumerate((6,27,48)):
                p.bar(x-7,2,x+7,76,'#FEF4DA')
                p.line([(x+5+2*sin(i*.4+j*.7),6+5*j) for j in range(15)],
                       ('#95A165','#E4B64A','#C87862')[t-3],4)
            p.bar(0,2,56,9,'#9FAD68')
            p.bar(3,53,53,67,PAPER)
            p.word(28,60,'サンド',9,INK,JAPANESE,41)
        elif t<14:
            p.dot(25,40,27,'#8F5733')
            p.dot(24,38,25,color)
            for k in range(5):
                p.line([(7+k*8+j,25+j*5+2*sin(j)) for j in range(6)],'#F5D299',2.4)
            p.bar(29,17,52,40,ink)
            p.bar(31,19,50,21,PAPER)
            p.word(40,29,'パン',9,CREAM,JAPANESE,17)
            p.bar(29,41,51,50,PAPER)
        else:
            p.bar(2,3,54,7,ink)
            p.bar(0,12,56,33,PAPER if t!=14 else '#862825')
            p.word(28,22,('CACAO','NUTS','CHIPS','サラダ','MILK','いちご')[t-14],
                   11,INK if t!=14 else CREAM,JAPANESE,48)
            for k in range(6):
                x,y=rng.randrange(10,46),rng.randrange(39,66)
                p.dot(x,y,7,ink)
                p.dot(x-1,y-1,5,'#E6BD72')
        # Transparent tape, serrated ends and folds are printed in the
        # common atlas. The external reflective layer belongs to the door.
        for x in (2,6,51,54):
            y=5+rng.randrange(10)
            p.line(((x,1),(x+.5,y),(x-.5,35+y)),CREAM,.8)
        for y in (3,72,74):
            p.line(((1,y),(55,y)),PAPER,.8)
        out.paste(p.done(),(56*(t%4),78*(t//4)))
    return out


def signs():
    data=_signage()
    data.update(_dispensers())
    data.update(panel_plan=_directory(),panel_maido=_smoke(),panel_smoke=_smoke(True),
                panel_rhombus=_rhombus(),panel_wifi=_wifi(),print_menu=_menu())
    data.update({'panel_'+k:_facility(k) for k in ('men','women','access','restroom','tel')})
    data.update({'print_news'+str(i):_news(i) for i in range(4)})
    return {'card_'+k.replace('_','_north_',1):image for k,image in data.items()}
