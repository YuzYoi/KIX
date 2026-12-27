"""T2 arrival graphics. All marks drawn locally in sign space.

Blue board, turn, stair icon and exit recess based on photos 003–005 at
https://shushu172.com/kix-2nd-arrival/ and D008 / I008 / I009 at
https://johokotu.seesaa.net/article/445943271.html . The domestic A/B
and cart palette refer to 吉田宅浪's 2013 photograph (see t2_arrivals.py).
The MAFF notices, hotel and observation deck posters are schematic drawings
in the colours of the source photographs. No image or ad is imported.
The two public screens use separate, dated Peach arrival lists provided by
fids_peach. Baggage screens identify the facility without allocating a flight.
"""
from math import cos, sin, pi
from PIL import Image, ImageDraw, ImageFilter
import fids_peach
from canyon_signs import FONT, JA, KO, ROOT, ZH, legend, symbol

BLUE = '#194788'
NAVY = '#193D76'
WHITE = '#F4F5ED'
INK = '#182B40'
GREEN = '#779449'
RED = '#BF413B'
LIGHT = ROOT/'Supplemental/Arial.ttf'


def _canvas(w,h,base=BLUE):
    im=Image.new('RGB',(w,h),base)
    return im,ImageDraw.Draw(im)


def _title(d,area,line,ink=WHITE,font=FONT,where='center'):
    legend(d,area,line,area[3]-area[1]+3,ink,font,where)


def _arrival_disk(im,x,y,n,dark,light):
    # Inbound aircraft faces left on the two outlet plaques.
    icon=Image.new('RGB',(126,126),dark)
    d=ImageDraw.Draw(icon)
    d.ellipse((2,2,123,123),light)
    d.ellipse((7,7,118,118),dark)
    d.polygon([(12,73),(18,67),(56,56),(85,24),(93,22),(78,51),
               (99,46),(106,32),(112,31),(109,52),(32,73)],light)
    d.rectangle((28,86,97,90),light)
    im.paste(icon.resize((n,n),Image.Resampling.LANCZOS),(x,y))


def _international():
    im,d=_canvas(216,158)
    _arrival_disk(im,2,3,86,BLUE,WHITE)
    _title(d,(89,7,213,39),'国際線',WHITE,JA)
    _title(d,(89,47,213,81),'到着口',WHITE,JA)
    _title(d,(4,88,210,118),'International Arrivals',WHITE,LIGHT)
    _title(d,(4,124,107,144),'国际航线 到达口',WHITE,ZH)
    _title(d,(114,124,211,144),'국제선 도착구',WHITE,KO)
    return im


def _outlet(domestic,compact=False):
    w,h=(192,69) if compact else ((302,72) if domestic else (374,62))
    bg,col=(WHITE,INK) if domestic and not compact else (BLUE,WHITE)
    im,d=_canvas(w,h,bg)
    _arrival_disk(im,3,4,h-8,bg,GREEN if domestic and not compact else col)
    ja,en=('国内線 到着','Domestic Arrivals') if domestic else ('国際線 到着','International Arrivals')
    a=h+2
    _title(d,(a,4,w-9,h*.42),ja,col,JA,'left')
    if domestic and not compact:
        d.line((a,34,w-10,34),GREEN,2)
    _title(d,(a,h*.54,w-7,h*.8),en,col,LIGHT,'left')
    _title(d,(a,h*.815,w-8,h*.963),'国内航线 到达' if domestic else '国际航线 到达',col,ZH,'left')
    return im


def _guide(ja,en,zh,ko,icon=None,arrow=None,w=332,h=72,bg=BLUE,col=WHITE):
    im,d=_canvas(w,h,bg)
    # Centre the block on short legends as well. The ramp photo also has
    # walking / WC distances. They are omitted on this estimated alignment.
    a=max(8, int((w - (h-12 if arrow else 0) - (h-10 if icon else 0)
                  - max(.41*h*len(ja), .18*h*len(en), 1.7*h))*.48))
    if arrow:
        symbol(im,a,9,h-18,arrow,col,bg)
        a+=h-12
    if icon:
        symbol(im,a,10,h-20,icon,col,bg)
        a+=h-10
    b=min(w-10,max(a+int(1.66*h),a+int(.21*h*len(en)),a+int(.41*h*len(ja))))
    _title(d,(a,5,b,int(.41*h)),ja,col,JA,'left')
    _title(d,(a,int(.455*h),b,int(.714*h)),en,col,LIGHT,'left')
    m=round(a+.48*(b-a))
    _title(d,(a,int(.78*h),m-2,h-4),zh,col,ZH,'left')
    _title(d,(m+4,int(.78*h),b,h-4),ko,col,KO,'left')
    return im


def _strip(ja,en,w,icon=None):
    # The box legends are internally lit. Distinguish these from the
    # applied dark-blue pedestrian plates in the ramp and gate corridors.
    im,d=_canvas(w,62,WHITE)
    a=10
    if icon:
        symbol(im,8,8,46,icon,BLUE,WHITE)
        a=65
    _title(d,(a,4,w-10,31),ja,NAVY,JA)
    _title(d,(a,35,w-10,57),en,BLUE,LIGHT)
    return im


def _belt_letter(ch):
    # The wall letters are tall outlined glyphs with an unpainted centre.
    mask=Image.new('L',(396,690))
    _title(ImageDraw.Draw(mask),(20,16,376,672),ch,255,LIGHT)
    bbox=mask.getbbox()
    mask=mask.crop(bbox).resize((320,602),Image.Resampling.LANCZOS)
    out=Image.new('L',(396,690))
    out.paste(mask,(38,44))
    im=Image.new('RGB',out.size,'#E5E5DF')
    im.paste('#92AD6D',mask=out.filter(ImageFilter.MaxFilter(19)))
    im.paste('#E5E5DF',mask=out.filter(ImageFilter.MinFilter(11)))
    return im.resize((108,180),Image.Resampling.LANCZOS)


def _stair_board():
    im,d=_canvas(188,196)
    symbol(im,55,26,78,'bags',WHITE,BLUE)
    d.polygon([(87,120),(101,120),(101,156),(127,131),(136,141),
               (94,181),(52,141),(61,131),(87,156)],WHITE)
    return im


def _clock():
    # Local static dial, 14:22 from project scene time. The arrival log
    # is a separate T1 snapshot and does not supply this clock or T2 traffic.
    im,d=_canvas(284,284,'#898F90')
    d.ellipse((1,1,282,282),'#E8EAE5',INK,3)
    def at(h,r):
        return round(142+sin(h*pi/30)*r),round(142-cos(h*pi/30)*r)
    for i in range(60):
        d.line((at(i,112 if i%5==0 else 124),at(i,132)),INK,6 if i%5==0 else 2)
    for h in range(1,13):
        x,y=at(h*5,94)
        _title(d,(x-14,y-11,x+14,y+11),str(h),INK)
    for h,r,c,s in ((11+5/6,71,INK,10),(22,109,INK,6),(0,118,RED,2)):
        d.line((at(h,-11),at(h,r)),c,s)
    d.ellipse((135,135,149,149),RED)
    return im.resize((104,104),Image.Resampling.LANCZOS)


def _bag_panel():
    im,d=_canvas(224,126,'#102957')
    d.rectangle((0,0,223,29),'#235299')
    symbol(im,15,38,62,'bags',WHITE,'#102957')
    _title(d,(8,4,216,26),'手荷物受取所',WHITE,JA)
    _title(d,(82,47,218,74),'Baggage Claim')
    _title(d,(83,80,218,100),'行李提取',WHITE,ZH)
    d.line((7,111,217,111),'#4688C3',2)
    return im


def _stop(w,h,short):
    im,d=_canvas(w,h,WHITE)
    r=h-8 if not short else w-14
    x,y=(5,4) if not short else (7,7)
    if short:
        d.rectangle((6,6,w-7,w-7),RED)
        d.ellipse((11,11,w-12,w-12),WHITE)
        d.polygon([(20,11),(w-10,w-22),(w-19,w-13),(12,19)],RED)
        _title(d,(2,w+1,w-2,h-23),'進入禁止',RED,JA)
        _title(d,(2,h-20,w-2,h-5),'No Entry',INK)
    else:
        d.ellipse((x,y,x+r,y+r),RED)
        d.rectangle((x+7,y+r*.41,x+r-7,y+r*.59),WHITE)
        _title(d,(r+16,5,w-5,21),'ここから中へは入れません',INK,JA)
        _title(d,(r+16,26,w-5,h-6),'Please do not enter',INK)
    return im


def _cart():
    im,d=_canvas(96,42,'#CDD2D2')
    _title(d,(7,4,58,36),'KIX',NAVY)
    d.polygon([(64,9),(89,9),(88,28),(78,37),(66,27)],RED)
    d.line((74,11,79,23,86,16),WHITE,2)
    return im


def _cart_stand():
    im,d=_canvas(124,109,WHITE)
    d.rectangle((0,0,123,37),BLUE)
    _title(d,(4,3,118,20),'手荷物カート',WHITE,JA)
    _title(d,(4,23,118,34),'Baggage Carts')
    d.line([(26,51),(36,51),(47,91),(99,91)],NAVY,5)
    d.rounded_rectangle((50,62,88,85),3,NAVY)
    d.rectangle((61,56,77,62),outline=NAVY,width=3)
    for x in (49,92):
        d.ellipse((x-5,92,x+5,102),NAVY)
    return im


def _disinfection():
    # MAFF photo, red section on p.3. The centre of the mat is yellow
    # with two black legends. Omit unverified introductory wording.
    im,d=_canvas(318,52,'#DCAA42')
    for x in (28,274):
        for a,b in ((x,15),(x+14,21)):
            d.ellipse((a-5,b-9,a+5,b+8),INK)
            d.ellipse((a-4,b+10,a+4,b+16),INK)
    _title(d,(56,3,262,25),'靴 底 消 毒 実 施 中',INK,JA)
    _title(d,(55,30,263,49),'Shoe Sole Disinfection',INK)
    return im


def _animal_desk():
    im=_guide('動物検疫','Animal Quarantine','动物检疫','동물 검역',None,None,398,57,WHITE,NAVY)
    d=ImageDraw.Draw(im)
    for x in (8,345):
        d.rounded_rectangle((x,6,x+45,51),5,BLUE)
        if x==8:
            d.ellipse((x+8,22,x+32,35),WHITE)
            d.ellipse((x+25,17,x+39,29),WHITE)
            d.polygon([(x+26,19),(x+27,13),(x+33,19)],WHITE)
            d.line([(x+5,19),(x+11,24)],WHITE,2)
            for p in (12,16,25,29):
                d.line([(x+p,31),(x+p,38)],WHITE,2)
        else:
            d.rounded_rectangle((x+8,22,x+37,38),2,WHITE)
            d.rectangle((x+17,17,x+28,23),outline=WHITE,width=2)
            for p in (14,30):
                d.line([(x+p,22),(x+p,38)],BLUE,2)
    return im


def _bay():
    im,d=_canvas(348,61,'#5BB0DB')
    d.rectangle((5,8,49,52),WHITE)
    d.rectangle((14,24,40,36),'#428AC0')
    d.rectangle((19,20,34,25),'#428AC0')
    d.polygon([(9,32),(27,28),(45,32),(37,41),(18,41)],'#3985B5')
    _title(d,(56,9,167,26),'神戸行き高速船',WHITE,JA)
    _title(d,(173,6,342,28),'神戸・関空ベイシャトル',WHITE,JA)
    _title(d,(56,34,188,53),'High Speed Boat for Kobe',WHITE,LIGHT)
    _title(d,(196,34,261,53),'고베행 고속선',WHITE,KO)
    _title(d,(267,35,342,52),'高速船 神户',WHITE,ZH)
    return im


def _boat():
    im,d=_canvas(112,152,WHITE)
    d.rectangle((0,0,111,25),NAVY)
    _title(d,(2,4,108,20),'BAY SHUTTLE')
    _title(d,(2,32,110,49),'神戸空港ゆき',BLUE,JA)
    _title(d,(2,56,110,78),'KOBE',BLUE)
    d.polygon([(6,114),(84,114),(107,102),(89,130),(24,130)],'#3787BD')
    d.polygon([(21,113),(26,93),(71,94),(88,113)],'#97C6DC')
    for x in (31,42,53,64):
        d.rectangle((x,99,x+6,107),NAVY)
    _title(d,(5,133,106,148),'神戸・関空',NAVY,JA)
    return im


def _wifi(main):
    im,d=_canvas(243,38 if main else 65,WHITE)
    if main:
        _title(d,(6,4,150,34),'イモトのWiFi',INK,JA)
        _title(d,(159,14,237,29),'XCOM GLOBAL',NAVY)
    else:
        for x,c in ((8,INK),(19,NAVY),(30,'#5194BE')):
            d.line((x,-1,x+28,31,x,66),c,6)
            d.line((x+49,-1,x+19,31,x+49,66),c,5)
        _title(d,(85,5,232,26),'Wi-Fi  返却BOX',NAVY,JA)
        _title(d,(85,33,230,53),'Router Return',INK,LIGHT)
    return im


def _notice(fruit):
    # Simplified public information panels. The printed border and red
    # title surround a central picture, as on MAFF T2 slide 3.
    im,d=_canvas(156,214,'#F5F1DB')
    d.rectangle((1,1,154,212),outline=BLUE,width=3)
    _title(d,(6,8,149,34),'植物検疫' if fruit else '動物検疫',RED,JA)
    _title(d,(5,39,150,55),'Plant Quarantine' if fruit else 'Animal Quarantine',INK)
    d.rectangle((6,63,149,143),'#B4D6E0' if fruit else '#A7CEAC')
    if fruit:
        for x,y,r,c in ((38,91,18,'#CE5046'),(73,112,25,'#E39A35'),(116,92,19,'#9BAC57'),
                        (103,120,15,'#A8504D'),(44,116,17,'#E1BA42')):
            d.ellipse((x-r,y-r,x+r,y+r),c)
            d.line((x,y-r+6,x+3,y-r-5),'#6B5F3E',3)
            d.ellipse((x,y-r-2,x+12,y-r+3),'#3C7C4F')
    else:
        for x,y in ((32,89),(106,104)):
            d.ellipse((x-17,y-12,x+28,y+22),'#DD9787')
            d.polygon([(x-13,y-3),(x-18,y-18),(x+1,y-9)],'#C27665')
            d.ellipse((x-24,y+3,x-6,y+17),'#E4A997')
            d.ellipse((x-9,y-1,x-5,y+3),INK)
            for u in (-6,14):
                d.rectangle((x+u,y+19,x+u+6,y+26),'#A76559')
        d.ellipse((49,72,106,129),outline=RED,width=7)
        d.line((57,80,99,121),RED,7)
    _title(d,(7,150,147,173),'果物・野菜' if fruit else '肉製品',BLUE,JA)
    _title(d,(7,181,149,202),'Fruits & Vegetables' if fruit else 'Meat Products',INK)
    return im


def _poster(deck):
    im,d=_canvas(162,232,'#3E6793')
    for v in range(232):
        f=v/232
        d.line((0,v,162,v),(int(34+92*f),int(65+128*f),int(115+114*f)))
    if deck:
        # Simple frontal plane and sloping viewing lawn. The soft warm
        # corner is the small yellow observation-deck direction label.
        d.polygon([(8,55),(73,39),(76,24),(80,20),(85,25),(88,39),(154,55),
                   (155,59),(87,48),(85,66),(77,66),(73,48),(7,59)],WHITE)
        for x in (48,113):
            d.ellipse((x-7,46,x+7,59),INK,WHITE,2)
        _title(d,(7,73,155,112),'SkyView')
        _title(d,(8,119,155,135),'関空展望ホール',WHITE,JA)
        d.rectangle((72,145,156,172),'#E9D546')
        _title(d,(76,149,152,168),'展望デッキ',INK,JA)
        d.polygon([(0,213),(52,174),(129,208),(162,184),(162,232),(0,232)],'#72965D')
        for x in (12,37,68,114,135):
            d.rectangle((x,210,x+24,214),'#C9D3C4')
    else:
        _title(d,(8,8,152,40),'hotel nikko',WHITE,LIGHT)
        _title(d,(6,49,156,61),'Kansai Airport',WHITE,LIGHT)
        d.polygon([(17,104),(87,85),(149,108),(149,185),(17,185)],'#BECAD7')
        for j in range(6):
            for i in range(10):
                x,y=23+i*12,112+j*11
                d.rectangle((x,y,x+7,y+6),'#4E6381' if (i+2*j)%5 else '#ECE6BA')
        d.polygon([(8,189),(22,176),(139,176),(158,189)],'#536482')
        _title(d,(5,201,159,220),'ホテル日航関西空港',WHITE,JA)
    return im


def _small(key):
    if key=='fire':
        im,d=_canvas(88,52,'#B6332B')
        _title(d,(4,4,85,30),'消火器',WHITE,JA)
        _title(d,(3,34,85,48),'EXTINGUISHER')
    elif key=='nophoto':
        im,d=_canvas(144,40,WHITE)
        d.rectangle((8,14,28,26),INK)
        d.ellipse((13,15,23,25),WHITE)
        d.ellipse((1,1,37,37),outline=RED,width=3)
        d.line((5,6,31,32),RED,3)
        _title(d,(42,3,139,18),'撮影禁止',RED,JA)
        _title(d,(42,23,139,37),'No photography',INK)
    elif key=='arrow':
        im,d=_canvas(74,131,WHITE)
        d.polygon([(37,3),(71,41),(56,41),(56,54),(18,54),(18,41),(3,41)],RED)
        d.rectangle((2,55,71,128),outline=RED,width=4)
        _title(d,(8,65,66,89),'手荷物',INK,JA)
        _title(d,(8,94,66,118),'Baggage',INK)
    elif key=='return':
        im,d=_canvas(112,28,'#234B95')
        _title(d,(2,4,109,22),'返却   RETURN',WHITE,JA)
    elif key=='locker':
        im,d=_canvas(116,79,'#2D6C89')
        for i in range(3):
            x=6+i*14
            d.rectangle((x,17,x+12,56),outline=WHITE,width=2)
        _title(d,(50,17,110,37),'ロッカー',WHITE,JA)
        _title(d,(50,43,110,57),'Lockers')
    elif key=='suitcase':
        im,d=_canvas(110,110,'#DDE2DF')
        symbol(im,4,4,102,'bags',BLUE,'#DDE2DF')
    elif key=='animals':
        im,d=_canvas(164,94,'#E8EDE8')
        d.ellipse((8,27,51,65),'#D69485')
        d.polygon([(12,44),(7,22),(21,33),(46,22),(39,46)],'#CE8B7D')
        d.ellipse((4,19,57,73),outline=RED,width=4)
        d.line((12,27,49,65),RED,5)
        _title(d,(61,19,160,43),'動物検疫',NAVY,JA)
        _title(d,(60,49,160,70),'Animal Quarantine',NAVY)
    else:
        raise KeyError(key)
    return im


def signs():
    result={
        'panel_a':_belt_letter('A'), 'panel_b':_belt_letter('B'),
        'panel_cart':_cart(), 'panel_carts':_cart_stand(), 'panel_domestic':_outlet(True),
        'panel_domfids':_outlet(True,True),'panel_intfids':_outlet(False,True),
        'panel_intboard':_outlet(False), 'panel_intl':_international(),
        'panel_departures':_guide('国際線 出発','International Departures',
                                 '国际航线 出发','국제선 출발','departure','up',382,63),
        'panel_down':_stair_board(), 'panel_clock':_clock(),
        'panel_arrive':_guide('到着','Arrivals','到达','도착','bags','up'),
        'panel_turnleft':_guide('到着','Arrivals','到达','도착','bags','left'),
        'panel_bagsright':_guide('手荷物受取所','Baggage Claim','行李提取','수하물 찾는 곳','bags','right',354),
        'panel_claim':_guide('手荷物受取所','Baggage Claim','行李提取','수하물 찾는 곳','bags',None,358),
        'panel_exit':_guide('出口','Exit','出口','출구',None,'up',264,62),
        'panel_exitright':_guide('出口','Exit','出口','출구',None,'right',264,62),
        'panel_customs':_guide('税関検査','Customs','海关检查','세관 검사',None,'up'),
        'panel_passport':_guide('入国審査','Immigration','入境审查','입국 심사',None,'up',360,60),
        'panel_shuttle':_guide('無料連絡バス','Free Shuttle Bus','免费接驳巴士','무료 셔틀버스','bus','up',
                               358,62,WHITE,NAVY),
        'panel_sole':_guide('靴底消毒実施中','Shoe Sole Disinfection','鞋底消毒','신발 소독',
                            None,None,315,64,WHITE,NAVY),
        'film_sole':_disinfection(),
        'panel_wifi':_wifi(True), 'film_return':_wifi(False),
        'lcd_belt':_bag_panel(),
        'lcd_domarrivals':fids_peach.arrivals(domestic=True),
        'lcd_intarrivals':fids_peach.arrivals(domestic=False),
        'lit_bay':_bay(), 'lit_trk':_canvas(398,34,'#592832')[0],
        'lit_bus':_guide('リムジンバス','AIRPORT BUS','机场巴士','공항 버스','bus',None,298,46,'#6197BB'),
        'lit_info':_strip('ご案内','Information',296),
        'lit_health':_strip('検 疫','Quarantine',342),
        'lit_immigration':_strip('入 国 審 査','Immigration',412),
        'lit_customs':_strip('税 関 検 査','Customs',366),
        'lit_animaldesk':_animal_desk(),
        'print_plants':_notice(True), 'print_animals':_notice(False),
        'print_sky':_poster(True), 'print_nikko':_poster(False),
        'print_noentry':_stop(96,130,True),'print_noreturn':_stop(242,56,False),
        'print_boat':_boat(),
    }
    _title(ImageDraw.Draw(result['lit_trk']),(6,4,391,30),'TRK ARRIVAL   Duty Free Shop')
    for key in ('print_fire','print_nophoto','print_return','lcd_locker','lcd_animals',
                'panel_suitcase','film_arrow'):
        result[key]=_small(key.split('_')[1])
    return {'t2_'+k.replace('_','_arr_',1):im for k,im in result.items()}
