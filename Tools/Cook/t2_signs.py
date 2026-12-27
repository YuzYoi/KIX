"""T2 passenger graphics, keyed by physical finish.

Redrawn from the operating map, opening photographs and coach directory:
https://www.kansai-airport.or.jp/access/t2
https://www.kansai-airport.or.jp/faq/10556
https://kaigai-note.com/kansai-airport-terminal2/ (July 2026 photos)
https://www.kate.co.jp/kix_busstop/
https://www.kate.co.jp/kix_busstop/img/new_img_kix04.gif
https://www.kansai-osaka.com/sp/t2_report/departure.html
https://travel.watch.impress.co.jp/docs/news/1039976.html
https://travel.watch.impress.co.jp/docs/news/2097942.html
https://shushu172.com/kix-2nd-arrival/
https://www.iitxs.com/travel/59561 (blue overhead panels at 90 and 91)
Opening-day imagery informs typography, door lettering and the types
of panels. Graphics are simplified at atlas resolution. Printed coach
directions list selected destinations, without invented times or prices.
"""
from PIL import Image,ImageDraw
from canyon_signs import legend, symbol, exit_panel, JA, JA_BOOK, FONT
import t2_arrivals_signs
import t2_domestic_signs
import t2_international_signs

NAVY='#193966'
COACH='#113689'
WHITE='#FAF9F4'
INK='#242931'
PALE='#E1E4DF'
GREEN='#01806E'
AMBER='#FAC351'


def _board(w,h,c):
    im=Image.new('RGB',(w,h),c)
    return im,ImageDraw.Draw(im)


def _center(d,rect,t,size,color=WHITE,face=FONT):
    legend(d,rect,t,size,color,face,'center')


def _duo(d,rect,ja,en,size,c=WHITE):
    x,y,u,v=rect
    m=round(y+.59*(v-y))
    _center(d,(x,y,u,m-1),ja,size,c,JA)
    _center(d,(x,m+1,u,v),en,round(size*.68),c)


def _doors(out):
    for key,ja,en,w in (('domestic','国内線','Domestic',381),
                         ('international','国際線 出発','International Departures',490),
                         ('arrival','国際線 到着','International Arrivals',490)):
        im,d=_board(w,59,'#282F34' if key=='domestic' else '#1A3162')
        cut=round(w*(.55 if w<400 else .629))
        _center(d,(7,5,cut-3,54),en,38)
        _center(d,(cut,6,w-7,53),ja,39,WHITE,JA)
        out['lit_'+key]=im
    im,d=_board(265,38,NAVY)
    symbol(im,7,3,32,'up',WHITE,NAVY)
    _center(d,(46,3,258,35),'出口   Exit    Bus',29,WHITE,JA)
    out['panel_exit']=im
    out['lit_escape']=exit_panel().resize((112,42),Image.Resampling.LANCZOS)
    im,d=_board(51,51,'#BD332A')
    _center(d,(2,3,49,30),'消火器',20,WHITE,JA)
    _center(d,(2,33,49,47),'FIRE',14)
    out['panel_fire']=im


def _gates(out):
    for num in [*range(80,100),'97A',302]:
        blue=num in (80,81,82,83,84,85,90,302)
        im,d=_board(74,55,'#204799' if blue else PALE)
        _center(d,(3,3,71,52),str(num),60,WHITE if blue else '#36404A')
        out['panel_gate'+str(num)]=im
    im,d=_board(109,55,WHITE)
    _duo(d,(3,5,106,47),'搭乗口','Boarding Gate',22,NAVY)
    out['panel_board']=im
    im,d=_board(184,32,NAVY)
    symbol(im,3,3,26,'bus',WHITE,NAVY)
    _center(d,(32,3,181,29),'BUS  302',27)
    out['panel_bus302']=im
    for key,left,right in (
            ('forkD','96–99','86–95'), ('northD','92–93','86–91'),
            ('northI','86–88','84–85'),('northE','87–88','86'),
            ('westI','81–83','80 · 302'),('eastN','96–99','94–95'),
            ('eastS','98–99','96 · 97A · 97')):
        im,d=_board(336,49,'#EFF0EC')
        for x,direction in ((4,'left'),(290,'right')):
            symbol(im,x,4,41,direction,NAVY,'#EFF0EC')
        _center(d,(48,5,163,44),left,37,NAVY)
        _center(d,(172,5,288,44),right,37,NAVY)
        d.line((167,7,167,42),fill='#909BA8',width=1)
        out['panel_route_'+key]=im
    for key,direction,label in (
            ('to96','right','96–99'),('to94','left','94–95'),
            ('to86','right','86–93'),('to86L','left','86–93'),
            ('east94','up','94–95'),('east96','up','96–99'),
            ('east97','up','97A · 97–99'),('east98','up','98–99')):
        im,d=_board(246,49,'#EFF0EC')
        a=202 if direction=='right' else 4
        symbol(im,a,4,41,direction,NAVY,'#EFF0EC')
        _center(d,(6 if a>100 else 55,4,195 if a>100 else 240,45),label,50,NAVY)
        out['panel_route_'+key]=im.resize((224,45),Image.Resampling.LANCZOS)
    for end in (89,90):
        im,d=_board(203,39,'#204799')
        symbol(im,9,3,33,'up',WHITE,'#204799')
        _center(d,(46,2,198,37),'86–'+str(end),40)
        out['panel_route_west'+str(end)]=im
    for k,arrow in (('claim','up'),('returnD','left'),('returnDL','right'),
                    ('returnI','right'),('turnBorder','left'),('border','up')):
        intl=k in ('returnI','turnBorder','border')
        im,d=_board(268,49,NAVY)
        symbol(im,2,4,41,arrow,WHITE,NAVY)
        symbol(im,47,7,35,'arrival',WHITE,NAVY)
        _duo(d,(88,3,261,46),'国際線 到着' if intl else '国内線 到着',
             'International Arrivals' if intl else 'Domestic Arrivals',22)
        out['panel_route_'+k]=im


def _coach(out):
    # Selected destinations from KATE's T2 list. No invented stop zero.
    for n,(ja,en) in enumerate((('大阪駅前','Osaka Station'),('京都・大阪空港','Kyoto / ITM'),
            ('尼崎・西宮','Amagasaki'),('神戸三宮','Kobe Sannomiya'),
            ('奈良・大和八木','Nara'),('なんば（OCAT）','Namba'),
            ('和歌山・天保山','Wakayama'),('近鉄上本町','Uehommachi'),
            ('泉北・徳島','Senboku'),('寝屋川・枚方','Neyagawa')),1):
        im,d=_board(113,132,WHITE)
        d.rectangle((0,0,112,75),COACH)
        _center(d,(5,5,108,71),str(n),76)
        _duo(d,(3,81,110,128),ja,en,21,INK)
        out['panel_stop'+str(n)]=im
    im,d=_board(124,147,COACH)
    symbol(im,35,5,54,'bus',WHITE,COACH)
    _duo(d,(4,62,120,111),'降車専用','Drop-off only',20)
    d.rectangle((0,118,123,146),WHITE)
    _center(d,(3,119,121,144),'Limousine Bus',16,COACH)
    out['panel_stopcoach']=im
    im,d=_board(82,116,WHITE)
    d.rectangle((0,0,81,22),NAVY)
    _center(d,(2,2,80,20),'ご案内',13,WHITE,JA)
    symbol(im,20,26,41,'bus',NAVY,WHITE)
    _duo(d,(2,73,80,109),'バスのりば','Bus stop',14,NAVY)
    out['print_busguide']=im
    for k,numbers in (('A','1–4'),('B','5–7'),('C','8–10')):
        im,d=_board(275,63,COACH)
        _center(d,(6,3,48,60),k,49)
        _duo(d,(54,5,202,57),'きっぷうりば','Bus Tickets',24)
        _center(d,(205,5,271,58),numbers,29)
        out['lit_tickets'+k]=im
    im,d=_board(164,37,COACH)
    _center(d,(2,3,162,34),'乗車券  Tickets',19,WHITE,JA)
    out['panel_ticket']=im
    im,d=_board(118,89,'#CDE3E8')
    d.rectangle((0,0,117,22),NAVY)
    _center(d,(2,3,116,20),'行き先を選択',12,WHITE,JA)
    for i,t in enumerate(('大阪','京都','神戸','奈良','なんば','和歌山')):
        x,y=4+i%2*56,26+i//2*21
        d.rounded_rectangle((x,y,x+52,y+17),radius=3,fill=WHITE)
        _center(d,(x,y,x+51,y+17),t,12,INK,JA)
    out['lcd_ticket']=im


def _free_bus(out):
    # Lettering and blue projecting flag redrawn at sign scale. Service
    # intervals are a dated paper sheet, never a live departure display.
    im,d=_board(58,301,WHITE)
    symbol(im,3,2,52,'bus',WHITE,NAVY)
    for i,glyph in enumerate('無料連絡バスおりば'):
        _center(d,(29,58+i*23,53,80+i*23),glyph,23,INK,JA)
    strip,t=_board(237,22,WHITE)
    _center(t,(1,1,235,21),'Free Shuttle Bus Drop-off Area',16,INK)
    im.paste(strip.transpose(Image.Transpose.ROTATE_270),(4,57))
    out['panel_drop']=im
    im,d=_board(68,68,'#17294A')
    _center(d,(2,3,65,25),'to T1',26)
    symbol(im,13,26,41,'bus',WHITE,'#17294A')
    out['panel_t1']=im
    im,d=_board(166,217,WHITE)
    for t,top,size,face in (('無料連絡バス',7,19,JA),('Free Shuttle Buses',28,14,FONT),
                             ('空港駅・第1ターミナル行き',58,13,JA),
                             ('For Train Station, Terminal 1',78,11,FONT)):
        legend(d,(7,top,159,top+size),t,size,INK,face)
    for v in (49,151):d.line((0,v,166,v),'#A1A5A5',1)
    for j,txt in enumerate(('T1','Rail','Rent-a-car','Hotel')):
        u=10+j*39
        d.rounded_rectangle((u,101,u+28,128),3,'#17294A')
        if j==1:symbol(im,u,101,28,'rail',WHITE,'#17294A')
        elif j==2:
            d.rounded_rectangle((u+4,113,u+24,120),2,WHITE)
            d.polygon([(u+7,112),(u+10,106),(u+18,106),(u+21,112)],WHITE)
            for x in (u+6,u+19):d.rectangle((x,118,x+2,122),WHITE)
        elif j==3:
            d.rectangle((u+4,113,u+24,118),WHITE)
            d.rectangle((u+5,108,u+9,112),WHITE)
            d.rectangle((u+11,109,u+23,112),WHITE)
            for x in (u+3,u+23):d.rectangle((x,113,x+1,122),WHITE)
        else:_center(d,(u+1,104,u+27,123),'T1',18)
        _center(d,(u-4,132,u+33,144),txt,8,INK)
    out['panel_return_back']=im.crop((0,0,166,156))
    d.rectangle((15,169,150,195),outline=NAVY,width=2)
    d.ellipse((21,173,38,190),outline='#B92025',width=2)
    d.line((23,177,36,187),'#B92025',2)
    _duo(d,(44,170,145,193),'空港内禁煙','No Smoking',12,INK)
    out['panel_return']=im
    # Nankai's T2 domestic-side stop is the first return bay, followed
    # one minute later by the international arrivals stop.
    # https://www.nankaibus.jp/assets/pdf/airport/kanku_02/20250825_01_02.pdf
    # https://www.nankaibus.jp/assets/pdf/airport/kanku_02/20250825_01_03.pdf
    for shift,letter in enumerate(('D','E')):
        im,d=_board(143,207,WHITE)
        _duo(d,(5,5,138,33),'発車予定時刻表','Free Shuttle Bus Timetable',16,INK)
        _center(d,(3,37,140,50),'T2   →   T1    Aeroplaza',12,NAVY,JA)
        def times(*minutes):
            return '  '.join('%02d'%(m+shift) for m in minutes)
        rows=(('5',times(26,31,41,46,51,56)),('6',times(1,10)+'   2–5 min'),
              ('7–19','Every 4–5 min'),('20–22','Every 5–7 min'),
              ('23','5 min    '+times(31,38,46)),('0',times(6,41)),('1','—'),
              ('2',times(26)),('3',times(31)),('4',times(6,56)))
        for i,(hr,m) in enumerate(rows):
            v=55+i*13
            d.rectangle((3,v,139,v+13),'#DEE7F1' if not i%2 else WHITE,INK)
            d.rectangle((3,v,34,v+13),'#CBFACC',INK)
            _center(d,(4,v+1,33,v+12),hr,10,INK)
            _center(d,(36,v+1,138,v+12),m,10,INK)
        _center(d,(5,188,138,202),'約7分   About 7 min   無料',11,INK,JA)
        out['print_return'+letter]=im


def _landside(out):
    for k,ja,en,arrow,picto in (
            ('intAhead','国際線 出発','International Departures','up','departure'),
            ('domAhead','国内線','Domestic','up','departure'),
            ('domRight','国内線','Domestic','right','departure'),
            ('checkRight','国際線 出発','International Departures','right','departure'),
            ('returnRight','第1ターミナル行き','Free Shuttle to T1','right','bus'),
            ('returnLeft','第1ターミナル行き','Free Shuttle to T1','left','bus'),
            ('arrRight','国際線 到着','International Arrivals','right','arrival'),
            ('arrAhead','国際線 到着','International Arrivals','up','arrival')):
        im,d=_board(312,54,NAVY)
        symbol(im,3,5,44,arrow,WHITE,NAVY)
        symbol(im,52,6,42,picto,WHITE,NAVY)
        _duo(d,(99,4,305,50),ja,en,24)
        out['way_curb_'+k]=im
    im,d=_board(420,76,NAVY)
    d.line((210,7,210,69),WHITE,1)
    for offset,arrow,picto,ja,en in ((0,'left','departure','国際線 出発','International Departures'),
                                     (210,'up','arrival','国際線 到着','International Arrivals')):
        symbol(im,offset+3,20,35,arrow,WHITE,NAVY)
        symbol(im,offset+39,20,35,picto,WHITE,NAVY)
        _duo(d,(offset+79,12,offset+206,63),ja,en,20)
    out['way_curb_fork']=im
    # Schematic forecourt plan redrawn as a graphic, not a navigation map.
    im,d=_board(298,336,'#EEEDE7')
    d.rectangle((0,0,297,43),NAVY)
    _center(d,(7,5,47,38),'T2',31)
    _duo(d,(53,3,292,40),'第2ターミナル','Terminal 2 Guide',19)
    d.rectangle((12,58,69,256),'#CF5961')
    d.rectangle((76,58,286,100),'#4D94B9')
    d.rectangle((232,100,286,254),'#4D94B9')
    _duo(d,(15,126,67,157),'国内線','Domestic',15)
    _duo(d,(82,61,221,97),'国際線 出発','International Departures',16)
    _duo(d,(234,134,285,180),'到着','Arrivals',16)
    d.rounded_rectangle((123,141,199,259),radius=6,fill='#C6D4BB')
    _center(d,(128,168,194,192),'P5',21,INK)
    d.line((69,201,231,201),WHITE,7)
    for t,x,y in (('A',68,198),('B',68,137),('C',81,98),('D',148,100),('E',233,189)):
        d.ellipse((x-9,y-9,x+9,y+9),fill=NAVY)
        _center(d,(x-7,y-8,x+8,y+8),t,12)
    for x,y,j in ((83,151,0),(137,114,1),(209,188,1)):
        symbol(im,x,y,18,'bus',GREEN if j else '#CD6048',WHITE)
    symbol(im,13,273,23,'bus',GREEN,WHITE)
    symbol(im,14,304,23,'bus','#CD6048',WHITE)
    for y,ja,en in ((270,'第1ターミナル行き','Free shuttle to T1'),(302,'降車専用','Drop-off only')):
        legend(d,(45,y,286,y+14),ja,15,INK,JA)
        legend(d,(45,y+16,286,y+27),en,12,INK)
    out['panel_map']=im


def signs():
    out={}
    _doors(out)
    _gates(out)
    _coach(out)
    _free_bus(out)
    _landside(out)
    result={'t2_'+k:v for k,v in out.items()}
    for section in (t2_domestic_signs,t2_international_signs,t2_arrivals_signs):
        artwork=section.signs()
        assert not result.keys() & artwork.keys()
        result.update(artwork)
    return result
