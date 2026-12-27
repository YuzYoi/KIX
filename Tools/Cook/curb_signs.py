"""T1 land-side graphics, 13 August 2026.

Route groups and operators, including the two ends of the stand line:
https://www.kate.co.jp/kix_busstop/ and https://www.kate.co.jp/timetable/
https://www.kate.co.jp/info/detail/441
https://www.nankaibus.jp/rosen/nightbus/shinya/
https://www.kansai-airport.or.jp/morning-midnight/access
The Izumisano service at stop 1 is the Nankai night bus, distinct from
the suspended airport coach on the old Izumisano stop information page.
https://www.kansai-airport.or.jp/flyfromkansai/info/kix_skyview_202406/
https://www.kobe-access.jp/ship/noriba
https://www.kobe-access.jp/faq
Only representative operating destinations are set. Do not infer times,
delays, fares or a T1 to T2 service. Ferry tickets are sold inside A.

Stop 8: https://quinniesodyssey.com/kix-to-kyoto-limousine-bus/
https://www.kate.co.jp/kix_busstop/img/img_kix01.jpg
https://livejapan.com/ja/in-kansai/in-pref-osaka/in-kansai-airport/article-a2000336/
Taxis: https://www.kansai-airport.or.jp/access/from-airport/taxi
https://www.uber.com/jp/ja/newsroom/kix-signage-2025/
https://kukoteigaku.com/wp-content/uploads/2021/04/IMG_6267-600x450.jpg
https://kukoteigaku.com/wp-content/uploads/2021/04/IMG_6284-600x450.jpg
These are newly typeset approximations of the panels, not real-time data.
"""
from PIL import Image, ImageDraw
from canyon_signs import FONT, JA, JA_BOOK, ZH, KO, font, legend, symbol
import curb_departure_signs, curb_tickets_signs

BLUE='#171C3B'
MILK='#E3EAFD'
INK='#232943'
STEEL='#5C6373'
BUS={
    1:('展望ホール','泉佐野駅前（深夜）','KIX Sky View','Izumisano Station (Night Bus)'),
    2:('泉北ニュータウン','徳島','Senboku New Town','Tokushima'),
    3:('和歌山','天保山・ユニバーサル・スタジオ・ジャパン','Wakayama','Tempozan, Universal Studios Japan'),
    4:('尼崎','西宮','Amagasaki','Nishinomiya'),
    5:('大阪駅前（梅田）','ハービス大阪','Osaka Station (Umeda)','Herbis Osaka'),
    6:('神戸三宮・六甲アイランド','姫路','Kobe Sannomiya, Rokko Island','Himeji'),
    7:('近鉄上本町','心斎橋','Kintetsu Uehommachi','Shinsaibashi'),
    8:('大阪空港・蛍池駅','高速京田辺・京都駅八条口','Osaka Airport, Hotarugaike Sta.','Highway Kyotanabe, Kyoto Sta.'),
    9:('奈良・近鉄奈良駅','岡山','Nara, Kintetsu Nara Station','Okayama'),
    10:('大阪城・日本橋','天満橋駅・淀屋橋','Osaka Castle, Nipponbashi','Temmabashi, Yodoyabashi'),
    11:('なんば（OCAT）','','Namba','Osaka City Air Terminal'),
    12:('りんくうプレミアム・アウトレット','ポートターミナル（高速船）','Rinku Premium Outlets','Port Terminal (High-Speed Ferry)'),
}
TAXI={7:('予約車','Reserved Taxis','预约车','예약차','北','North'),
      5:('タクシーのりば','Taxis','出租车','택시','',''),
      2:('配車アプリ','Ride App Pickup','网约车上车点','택시승차장','',''),
      1:('予約車','Reserved Taxis','预约车','예약차','南','South'),
      0:('一般車のりば','Cars','私家车','일반차','','')}


def _kyoto():
    # As seen alongside the 2F stairs at stop 8, including the ITM and KY
    # lozenges and two extra CJK lines below the larger English pair.
    # https://quinniesodyssey.com/kix-to-kyoto-limousine-bus/
    im=Image.new('RGB',(452,113),BLUE)
    d=ImageDraw.Draw(im)
    d.ellipse((8,17,85,94),MILK)
    legend(d,(12,21,81,90),'8',77,BLUE,FONT,'center')
    ja,jb,en,eb=BUS[8]
    for j,(s,t) in enumerate(((ja,en),(jb,eb))):
        y=4+j*24
        d.rounded_rectangle((93,y,127,y+19),5,MILK)
        legend(d,(94,y+1,126,y+18),('ITM','KY')[j],16,BLUE,FONT,'center')
        legend(d,(132,y,445,y+21),s+' 行き',21,MILK,JA)
        legend(d,(94,52+j*16,444,67+j*16),'for '+t,15,MILK)
    legend(d,(94,84,446,96),'大阪机场、萤池站、高速京田边、京都站八条口',12,MILK,ZH)
    legend(d,(94,98,446,110),'오사카공항, 호타루가이케역, 고속교타나베, 교토역 하치조구치',12,MILK,KO)
    return im


def _queue(label):
    # Freestanding queue plates at stop 6, seen at standing height.
    im=Image.new('RGB',(64,32),'#F1F1EA')
    d=ImageDraw.Draw(im)
    d.rectangle((1,1,62,14),'#F4D455')
    legend(d,(2,2,61,13),'整列乗車',11,BLUE,JA,'center')
    legend(d,(2,16,61,30),label,14,BLUE,FONT,'center')
    return im


def _plate(n):
    im=Image.new('RGB',(368,92),BLUE)
    d=ImageDraw.Draw(im)
    d.ellipse((8,16,68,76),MILK)
    legend(d,(12,19,64,73),str(n),54,BLUE,FONT,'center')
    ja,jb,en,eb=BUS[n]
    for j,(s,t) in enumerate(((ja,en),(jb,eb))):
        y=4+j*24
        if s:legend(d,(77,y,361,y+21),s+' 行き',21,MILK,JA)
        legend(d,(77,53+j*17,362,68+j*17),('for ' if s else '')+t,15,MILK)
    return im


def _destination(im,d,rect,text,size,colour,face):
    # Keep the operator's complete names on small inserts, even when the
    # usual seven-pixel minimum em would overrun the right margin. A compact
    # face is modelled with oversampled strokes and a constrained advance.
    x,y,r,b=rect
    l,t,u,v=font(face,7).getbbox(text)
    if u-l<=r-x and v-t<=b-y:
        legend(d,rect,text,size,colour,face)
        return
    f=font(face,36)
    l,t,u,v=f.getbbox(text)
    mask=Image.new('L',(u-l,v-t))
    ImageDraw.Draw(mask).text((-l,-t),text,font=f,fill=255)
    h=min(b-y,round((v-t)/4))
    mask=mask.resize((r-x,h),Image.Resampling.LANCZOS)
    top=y+(b-y-h)//2
    im.paste(colour,(x,top,r,top+h),mask)


def _display(n):
    im=Image.new('RGB',(174,35),'#17181E')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,36,34),'#333542')
    for j,s in enumerate(('出発','ご案内')):
        legend(d,(2,2+11*j,34,12+11*j),s,10,'#D3D2CD',JA_BOOK,'center')
    legend(d,(1,25,36,33),'Departure',7,'#D3D2CD',FONT,'center')
    for j,s in enumerate(BUS[n][:2]):
        if not s:continue
        y=j*17
        legend(d,(39,y+1,50,y+15),'AB'[j],13,'#B7B7BE')
        _destination(im,d,(54,y+1,171,y+15),s,14,'#FF9735' if not j else '#FA6544',JA)
    return im


def _poster(group):
    im=Image.new('RGB',(112,174),'#EEF2F8')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,111,27),BLUE)
    symbol(im,4,3,22,'bus',MILK,BLUE)
    legend(d,(28,3,109,16),'リムジンバス',13,MILK,JA)
    legend(d,(28,17,109,26),'Limousine Bus',10,MILK)
    for i,n in enumerate(group):
        y=32+i*44
        d.rectangle((4,y,107,y+13),'#D0DCEA')
        legend(d,(5,y,18,y+12),str(n),11,INK)
        _destination(im,d,(21,y,106,y+12),BUS[n][0],11,INK,JA)
        short={6:'Kobe, Rokko Island',8:'Osaka Airport, Hotarugaike'}
        legend(d,(6,y+14,107,y+23),short.get(n,BUS[n][2]),9,'#394A91')
        _destination(im,d,(6,y+24,107,y+33),BUS[n][1] or '大阪シティエアターミナル',9,STEEL,JA_BOOK)
        d.line((5,y+36,108,y+36),'#9DA7BA')
    d.rectangle((0,163,111,173),'#2C4564')
    legend(d,(4,163,108,173),'Kansai International Airport',7,MILK,FONT,'center')
    return im


def _taxi(d,x,y,ink,paper,car=False):
    d.rounded_rectangle((x-17,y-3,x+17,y+9),3,ink)
    d.polygon([(x-16,y),(x-10,y-11),(x+10,y-11),(x+16,y)],ink)
    d.polygon([(x-12,y-3),(x-8,y-9),(x+8,y-9),(x+12,y-3)],paper)
    for s in (-1,1):
        a=x+12*s
        d.rectangle((a-3,y+7,a+3,y+13),ink)
        d.ellipse((a-2,y,a+2,y+4),paper)
    if not car:d.rectangle((x-5,y-14,x+5,y-11),ink)


def _cab(n):
    im=Image.new('RGB',(272,63),BLUE)
    d=ImageDraw.Draw(im)
    ja,en,zh,ko,side,eng=TAXI[n]
    if n==5:
        # July onward: the green numerals and the taxi pictogram sit on
        # the terminal side of the pole. See https://taxiboard.jp/core/kanku.html
        # The later camera confirms the style, not the August vehicle queue.
        mint='#92D6DF'
        d.rectangle((174,7,221,55),mint)
        d.rectangle((228,7,264,45),mint)
        legend(d,(229,8,263,44),'5',35,BLUE,FONT,'center')
        legend(d,(175,8,220,21),'TAXI',15,BLUE,FONT,'center')
        _taxi(d,198,39,BLUE,mint)
        legend(d,(7,5,167,29),ja,23,MILK,JA,'center')
        legend(d,(11,31,83,55),en,20,MILK,FONT,'center')
        legend(d,(90,31,163,43),zh,12,MILK,ZH,'center')
        legend(d,(90,44,163,57),ko,12,MILK,KO,'center')
        return im
    offset=0
    if n:
        d.rectangle((6,7,41,41),MILK)
        legend(d,(8,8,39,39),str(n),32,BLUE,FONT,'center')
        offset=42
    d.rectangle((6+offset,7,54+offset,55),MILK)
    if n:legend(d,(7+offset,8,53+offset,21),'TAXI',15,BLUE,FONT,'center')
    _taxi(d,30+offset,39 if n else 30,BLUE,MILK,not n)
    a=64+offset
    b=214 if side else 267
    legend(d,(a,5,b,24),ja,19,MILK,JA)
    legend(d,(a,27,b,42),en,17,MILK)
    legend(d,(a,45,a+(b-a)*.47,57),zh,12,MILK,ZH)
    legend(d,(a+(b-a)*.49,45,b,57),ko,12,MILK,KO)
    if side:
        d.ellipse((225,5,262,42),outline='#EFBB51',width=2)
        legend(d,(227,8,260,39),side,24,MILK,JA,'center')
        legend(d,(220,44,267,58),eng,14,MILK,FONT,'center')
    return im


def _ride():
    mint='#98D1C1'
    im=Image.new('RGB',(148,182),'#181B24')
    d=ImageDraw.Draw(im)
    d.rectangle((42,8,106,72),mint)
    legend(d,(45,10,103,35),'TAXI',24,BLUE,FONT,'center')
    _taxi(d,74,54,BLUE,mint)
    legend(d,(5,78,143,97),'配車アプリ',20,mint,JA,'center')
    legend(d,(3,99,145,116),'Ride App Pickup',17,mint,FONT,'center')
    legend(d,(5,119,73,132),'网约车上车点',11,mint,ZH)
    legend(d,(76,119,143,132),'택시승차장',12,mint,KO)
    for j,label in enumerate(('Uber','GO','DiDi')):
        a=14+41*j
        d.rectangle((a,141,a+35,175),'#12151A' if not j else '#EDEDEB',outline='#DDDFDD')
        legend(d,(a+2,143,a+33,173),label,14,('#F8F8F6','#233869','#ED542E')[j],FONT,'center')
    return im


def _bridge(side):
    # D and E use opposite arrows. The transfer pictograms, small Japanese
    # caption and English second line follow the view toward T1 here:
    # https://kaigai-note.com/kansai-airport-terminal1-map/
    # https://note.com/juicy_carp8036/n/n4ee452d8c12f
    # https://www.kobe-access.jp/ship/noriba (via bus stop 12)
    im=Image.new('RGB',(174,62),BLUE)
    d=ImageDraw.Draw(im)
    def local(x):
        return x if side<0 else 173-x
    d.polygon([(local(x),y) for x,y in ((6,8),(12,8),(12,23),(30,5),
              (35,10),(17,28),(32,28),(32,34),(6,34))],MILK)
    x=local(55)
    symbol(im,x-16,4,32,'bus',MILK,BLUE)
    legend(d,(x-15,37,x+15,48),'バス',11,MILK,JA,'center')
    legend(d,(x-15,49,x+15,60),'Bus',11,MILK,FONT,'center')
    x=local(92)
    d.rectangle((x-16,4,x+15,35),MILK)
    d.polygon(((x-13,22),(x+13,22),(x+7,28),(x-10,28)),BLUE)
    d.rectangle((x-9,16,x+8,20),BLUE)
    d.rectangle((x-5,11,x+5,15),BLUE)
    d.rectangle((x-2,8,x,11),BLUE)
    d.line([(x-12,31),(x+11,31)],BLUE,2)
    legend(d,(x-17,37,x+17,48),'高速船',11,MILK,JA,'center')
    legend(d,((x-17,49,168,60) if side<0 else (5,49,x+17,60)),
           'High-Speed Ferry',10,MILK,FONT,'left' if side<0 else 'right')
    return im


def signs():
    art=curb_tickets_signs.signs()
    art.update(curb_departure_signs.signs())
    for n in BUS:
        art['curb_way_bus%d'%n]=(_kyoto() if n==8 else
                    _plate(n).resize((336,84),Image.Resampling.LANCZOS))
        art['curb_lcd_bus%d'%n]=_display(n)
    for i in range(4):
        art['curb_lit_routes%d'%i]=_poster(range(3*i+1,3*i+4))
    for n in TAXI:art['curb_way_taxi%d'%n]=_cab(n)
    for side,key in ((-1,'D'),(1,'E')):
        art['curb_way_bridge_bus'+key]=_bridge(side)
    for lane in ('A','B','AB'):art['curb_film_queue'+lane]=_queue(lane)
    art['curb_film_ride']=_ride()
    return art
