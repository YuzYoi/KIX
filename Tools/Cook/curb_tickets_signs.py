"""Graphic masters for T1's four outward-facing bus ticket offices, 1F.

Counter groups and principal stops, in the operator's numbering:
https://www.kate.co.jp/kix_busstop/
https://www.kate.co.jp/kix_busstop/img/img_kix03.gif
https://www.kate.co.jp/timetable/detail/TB
https://www.kate.co.jp/guide/  (machine payment options and pass sales at B)
https://www.kansai-airport.or.jp/access/from-airport/bus
Projection, ticket pictogram, low-contrast table and clock references:
https://nihonkotsu.co.jp/bus/limousine/limousine/img/img_kix1_1.jpg
https://ameblo.jp/223ys/entry-12501544854.html
https://resources.matcha-jp.com/resize/720x2000/2025/11/25-250976.webp
Machine screen and hopper arrangement in WELLNET's 3 March 2026 release:
https://assets.minkabu.jp/news/article_media_content/urn%3Anewsml%3Atdnet.info%3A20260303574181/140120260303574181.pdf

Newly typeset direction summaries stand in for fare and timetable tables.
No journey time, availability or fare is inferred for the August visit.
"""
from PIL import Image, ImageDraw

from canyon_signs import FONT, JA, JA_BOOK, KO, ZH, legend


BLUE='#161b39'
WHITE='#f0f3fd'
INK='#222c45'
GRAY='#5f687d'
ICE='#c6e5f2'

# Principal, recognizable destinations only. The stop groups remain usable
# without implying that every historical service is running on this date.
GROUPS={
    'A':((9, (('奈良','Nara'),('近鉄奈良駅','Kintetsu Nara'))),
         (10,(('天満橋駅','Temmabashi'),('淀屋橋','Yodoyabashi'))),
         (11,(('なんば','Namba'),('大阪シティエアターミナル','OCAT')))),
    'B':((7, (('近鉄上本町','Uehommachi'),('心斎橋','Shinsaibashi'))),
         (8, (('大阪空港','Osaka Airport'),('蛍池駅','Hotarugaike'),
              ('高速京田辺','Highway Kyotanabe'),('京都駅八条口','Kyoto Station')))),
    'C':((5, (('大阪駅前','Osaka Station'),('茶屋町','Chayamachi'),
              ('新梅田シティ','Shin Umeda City'),('新大阪','Shin-Osaka'))),
         (6, (('神戸三宮','Kobe Sannomiya'),('六甲アイランド','Rokko Island')))),
    'D':((2, (('泉北ニュータウン','Senboku New Town'),('徳島','Tokushima'))),
         (3, (('和歌山','Wakayama'),('天保山','Tempozan'))),
         (4, (('尼崎','Amagasaki'),('西宮','Nishinomiya')))),
}


def _card(w,h,color):
    im=Image.new('RGB',(w,h),color)
    return im,ImageDraw.Draw(im)


def _disc(d,x,y,r,n,fill=WHITE,ink=BLUE):
    d.ellipse((x-r,y-r,x+r,y+r),fill)
    legend(d,(x-r+2,y-r+2,x+r-2,y+r-2),str(n),round(1.59*r),ink,FONT,'center')


def _blade(letter,reverse):
    """Wall end and overhanging end exchange places on the return face."""
    im,d=_card(276,122,BLUE)
    l=210 if reverse else 7
    x=152 if reverse else 68
    legend(d,(l,4,l+59,67),letter,78,WHITE,FONT,'center')
    # Ticket machine pictogram seen on the Nihon Kotsu approach sign.
    d.rectangle((x,9,x+54,63),WHITE)
    d.rectangle((x+5,14,x+19,56),BLUE)
    d.rectangle((x+7,18,x+17,28),WHITE)
    d.rectangle((x+7,40,x+17,42),WHITE)
    d.ellipse((x+34,19,x+44,29),BLUE)
    d.rounded_rectangle((x+33,32,x+48,56),3,BLUE)
    d.line(((x+39,34),(x+30,41),(x+22,35)),BLUE,width=5,joint='curve')
    a=8 if reverse else 131
    for y,t,size,face in ((9,'きっぷうりば',22,JA),(31,'Bus Tickets',22,FONT)):
        legend(d,(a,y,a+136,y+20),t,size,WHITE,face)
    legend(d,(a,53,a+55,66),'售票处',13,WHITE,ZH)
    legend(d,(a+61,53,a+123,66),'매표소',13,WHITE,KO)
    d.line((7,73,269,73),'#becbdc',2)
    entries=GROUPS[letter]
    for k,(num,_) in enumerate(entries):
        _disc(d,65+40*(k-(len(entries)-1)/2),97,18,num)
    legend(d,(132,77,269,96),'のりば専用',18,WHITE,JA)
    legend(d,(132,99,269,114),'For Bus Stops '+' / '.join(str(n) for n,_ in entries),14,WHITE)
    return im


def _strip(letter):
    """Three pairs of labels in the alternating pale rows of the wide box."""
    im,d=_card(516,119,'#d4d9ed')
    d.rectangle((0,0,76,119),'#242753')
    legend(d,(3,7,33,42),letter,37,WHITE,FONT,'center')
    legend(d,(34,15,72,39),'行先',18,WHITE,JA)
    legend(d,(5,44,72,57),'Destinations',12,WHITE)
    for i,(n,_) in enumerate(GROUPS[letter]):
        _disc(d,38+23*(i-(len(GROUPS[letter])-1)/2),76,10,n)
    legend(d,(6,92,70,110),'のりば専用',12,WHITE,JA,'center')
    pairs=[(num,ja,en) for num,rows in GROUPS[letter] for ja,en in rows]
    for i,(num,ja,en) in enumerate(pairs):
        x=77+146*(i//2)
        y=60*(i%2)
        d.rectangle((x,y,x+145,y+21),'#2c3454')
        d.rectangle((x,y+22,x+145,y+45),'#e8ebf5')
        d.line((x,y,x,y+58),'#8c94ac')
        _disc(d,x+14,y+10,8,num)
        legend(d,(x+29,y+2,x+142,y+19),ja,15,WHITE,JA)
        legend(d,(x+7,y+25,x+140,y+42),en,14,INK)
        d.line((x+6,y+52,x+137,y+52),'#a0abc7',1)
    return im


def _route_index(letter):
    """Backlit paper behind the clock's lower trim, with the local row keyed."""
    im,d=_card(202,232,'#edf0f3')
    d.rectangle((0,0,201,34),'#273353')
    _disc(d,18,16,12,'i')
    legend(d,(38,2,198,19),'バスのりば案内',16,WHITE,JA)
    legend(d,(38,20,198,32),'Bus Stop Guide',12,WHITE)
    for i,(k,rows) in enumerate(GROUPS.items()):
        y=35+49*i
        color=('#575e8c','#365d70','#337570','#926654')[i]
        d.rectangle((0,y,27,y+47),color)
        legend(d,(2,y+4,25,y+43),k,26,WHITE,FONT,'center')
        if k==letter:d.rectangle((28,y,201,y+47),'#fbebbf')
        for j,(num,stops) in enumerate(rows):
            dy=round((j+.5)*48/len(rows))
            yy=y+dy
            edge=y+round(j*48/len(rows))
            d.line((28,edge,201,edge),'#a9b4cb')
            _disc(d,39,yy,7,num,color,WHITE)
            ja,en=('大阪空港・京都','Itami / Kyoto') if num==8 else stops[0]
            legend(d,(53,yy-7,121,yy+7),ja,12,INK,JA_BOOK)
            legend(d,(124,yy-7,199,yy+7),en,11,INK)
    return im


def _wall_guide():
    """Two shelf-mounted lists to the side of the end ticket banks."""
    im,d=_card(400,148,'#d9e4ec')
    d.rectangle((0,0,399,24),'#212843')
    d.rectangle((201,25,399,147),'#233050')
    legend(d,(10,3,181,21),'リムジンバス 行先案内',17,WHITE,JA)
    legend(d,(209,5,390,20),'Main Destinations',16,WHITE)
    for i,(letter,entries) in enumerate(GROUPS.items()):
        x=100*i
        d.rectangle((x,25,x+98,44),('#555784','#39526a','#405f77','#774c48')[i])
        legend(d,(x+4,28,x+93,41),letter+'  きっぷうりば',12,WHITE,JA,'center')
        for j,(num,stops) in enumerate(entries):
            y=46+round(j*100/len(entries))
            dark=i>=2
            d.rectangle((x+1,y,x+97,y+30),'#2a3759' if dark else '#f2f5f8')
            _disc(d,x+11,y+8,7,num,WHITE if dark else INK,INK if dark else WHITE)
            ja,en=('大阪空港・京都','Itami / Kyoto') if num==8 else stops[0]
            legend(d,(x+23,y+2,x+96,y+15),ja,12,WHITE if dark else INK,JA)
            legend(d,(x+4,y+17,x+95,y+28),en,11,ICE if dark else GRAY)
    d.line((199,0,199,147),'#818890',2)
    return im


def _welcome():
    # The same five buttons serve Japanese, English, Simplified and
    # Traditional Chinese, and Korean. No scannable transaction code.
    im,d=_card(428,260,'#ebe8d6')
    for y in range(0,36):
        d.line((0,y,427,y),fill=(218+y//2,229+y//6,227-y//3))
    d.rounded_rectangle((155,68,182,80),3,INK)
    for u in (160,177):
        d.ellipse((u-2,78,u+2,82),INK)
    for u in range(157,181,5):d.rectangle((u,70,u+2,75),'#ede9df')
    for y,t in ((62,'KANSAI AIRPORT'),(75,'LIMOUSINE BUS')):
        legend(d,(186,y,280,y+12),t,11,'#13192b')
    for i,(lang,hello,face) in enumerate((
            ('日本語','ようこそ',JA),('English','Welcome!',FONT),
            ('中文(简)','欢迎！',ZH),('中文(繁)','歡迎！',ZH),('한국어','환영합니다',KO))):
        a=14+81*i
        d.rounded_rectangle((a,98,a+76,131),3,'#f4f2e4','#586e77',2)
        d.line((a+2,130,a+74,130),'#447897',2)
        legend(d,(a+3,101,a+73,126),lang,15,'#122e46',face,'center')
        legend(d,(a+1,137,a+75,151),hello,12,'#1e323b',face,'center')
    legend(d,(106,158,322,172),'Please touch the screen',12,'#343f50',FONT,'center')
    return im


def signs():
    art={}
    for letter in GROUPS:
        for rev in (False,True):
            art['way_blade_'+letter+('r' if rev else 'f')]=_blade(letter,rev)
        art['lit_routes_'+letter]=_strip(letter)
        art['lit_index_'+letter]=_route_index(letter)

    art['touch_welcome']=_welcome()
    art['lit_guide']=_wall_guide()
    im,d=_card(277,109,'#202545')
    legend(d,(16,10,262,46),'バス案内所',36,WHITE,JA,'center')
    legend(d,(10,50,267,79),'Bus Information',30,WHITE,FONT,'center')
    legend(d,(22,84,125,102),'巴士问讯处',17,WHITE,ZH,'center')
    legend(d,(132,84,252,102),'버스 안내소',17,WHITE,KO,'center')
    art['way_information']=im
    im,d=_card(112,84,'#242741')
    _disc(d,56,42,30,'?')
    art['way_question']=im

    im,d=_card(128,151,'#f3f2eb')
    d.rectangle((1,2,126,25),'#226c8c')
    legend(d,(5,4,122,22),'お支払い方法',15,WHITE,JA,'center')
    for i,(ja,en) in enumerate((('現金','Cash'),('クレジットカード','Credit card'),
                                ('コード決済','Code payment'))):
        y=30+40*i
        d.line((4,y-3,123,y-3),'#9baebd')
        d.rounded_rectangle((8,y+5,37,y+24),3,('#67977f','#1c5990','#973135')[i])
        d.line((10,y+10,35,y+10),WHITE,3)
        legend(d,(42,y,123,y+15),ja,12,INK,JA)
        legend(d,(42,y+17,123,y+29),en,11,GRAY)
    art['print_payment']=im
    im,d=_card(220,36,'#e5a74c')
    legend(d,(5,2,215,17),'こども往復券はありません',13,INK,JA,'center')
    legend(d,(4,19,216,34),'Please buy one-way tickets for children',11,INK,FONT,'center')
    art['film_yellow']=im
    for key,ja,en in (('cash','紙幣','Banknotes'),('ticket','券取出口','Tickets'),
                      ('coin','硬貨取出口','Coins'),('code','QRコード','QR Code')):
        im,d=_card(105,29,'#d8d7cd')
        legend(d,(3,1,102,15),ja,14,INK,JA,'center')
        legend(d,(3,16,102,28),en,11,INK,FONT,'center')
        art['film_'+key]=im
    im,d=_card(98,111,'#e4e5dd')
    legend(d,(2,2,96,20),'タッチ決済',16,INK,JA,'center')
    d.rounded_rectangle((16,28,63,105),6,INK)
    d.rectangle((22,34,57,70),'#9eabb4')
    for i in range(3):
        for j in range(4):
            d.rectangle((23+9*j,77+8*i,29+9*j,81+8*i),ICE if j!=3 else '#379069')
    d.polygon(((37,40),(82,50),(76,77),(31,67)),'#74b7d1',INK)
    d.line((44,48,74,55),WHITE,4)
    art['film_tap']=im
    im,d=_card(80,84,'#171b22')
    for j,row in enumerate(('123','456','789',' 0 ')):
        for i,num in enumerate(row):
            x,y=20*i,21*j
            d.rounded_rectangle((x+2,y+2,x+18,y+18),2,'#424753')
            if num!=' ':legend(d,(x+3,y+3,x+17,y+17),num,15,WHITE,FONT,'center')
            else:d.line((x+6,y+9,x+14,y+9),'#778191',2)
    for j,color in enumerate(('#9d5040','#cfa751','#475052','#328974')):
        y=21*j
        d.rounded_rectangle((62,y+2,78,y+18),2,color)
    legend(d,(62,66,78,80),'OK',10,WHITE,FONT,'center')
    art['film_keys']=im
    im,d=_card(108,154,'#f0ece2')
    d.rectangle((3,3,104,150),outline='#658393',width=2)
    legend(d,(8,10,100,30),'ご案内',18,INK,JA,'center')
    for j,(name,en) in enumerate((('おとな','Adult'),('こども','Child'),('片道','One way'))):
        y=37+36*j
        d.line((10,y-2,96,y-2),'#b6c4c8')
        legend(d,(9,y,99,y+16),name,15,INK,JA,'center')
        legend(d,(9,y+17,99,y+30),en,11,GRAY,FONT,'center')
    art['print_fares']=im
    im,d=_card(68,60,'#efebe1')
    d.rectangle((0,0,67,20),'#2a5e78')
    legend(d,(2,3,65,18),'定期券',15,WHITE,JA,'center')
    legend(d,(1,23,66,34),'Commuter Pass',9,INK,FONT,'center')
    d.rounded_rectangle((17,37,50,56),3,'#43768b')
    d.rectangle((21,40,28,46),WHITE)
    for y in (41,45,50):
        d.line((32,y,46,y),WHITE,1)
    art['print_pass']=im
    # The smaller counter terminal is visible in pre-renovation photos.
    # Its August menu is unverified, so keep a generic information screen.
    im,d=_card(128,157,'#e7eced')
    d.rectangle((1,2,126,40),BLUE)
    legend(d,(4,5,124,20),'ご案内',15,WHITE,JA,'center')
    legend(d,(6,22,122,37),'Information',13,WHITE,FONT,'center')
    d.rounded_rectangle((20,58,108,106),5,INK)
    d.rectangle((22,62,106,75),'#67929f')
    d.rectangle((32,87,74,94),'#f3f3e8')
    legend(d,(6,118,121,139),'乗車券',18,INK,JA,'center')
    legend(d,(6,140,121,153),'Bus Tickets',13,INK,FONT,'center')
    art['lcd_exchange']=im
    # Keep a little oversampling on the dense tables and small oblique
    # legends. All faces fit within 1.04 MP including the atlas gutters.
    result={}
    for key,image in art.items():
        material,detail=key.split('_',1)
        if detail.startswith('blade_'):
            image=image.resize((222,98),Image.Resampling.LANCZOS)
        elif detail.startswith('routes_') or material in ('lcd','touch','film'):
            size=tuple(round(s*.88) for s in image.size)
            image=image.resize(size,Image.Resampling.LANCZOS)
        result['curb_'+material+'_tickets_'+detail]=image
    return result
