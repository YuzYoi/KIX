"""Graphic masters for T1 arrivals.

Only the flight logs are video displays. Counter fascias are opaque inserts,
window notices are paper, and curb / threshold signs are illuminated legends.
"""
from PIL import Image, ImageDraw
from canyon_signs import text, JA, JA_BOOK, ZH, KO, WHITE, INK, FONT, legend, guide, symbol, bilingual

NAVY = '#112034'
LIME = '#DEF378'
STEEL = '#426989'


def card(w, h, fill=NAVY):
    im = Image.new('RGB', (w, h), fill)
    return im, ImageDraw.Draw(im)


# South arrivals and exit E. Photographs in the 2026 T1 guide:
# https://kaigai-note.com/kansai-airport-terminal1-map/
# The header and the projecting board are read from the same side, but
# their end symbols swap. The North and Domestic variants are inferred.
MINT = '#ABE7DD'
YELLOW = '#E7EE42'
COAL = '#19191C'


def arrival(side=None,hanging=False):
    im,d=card(720,232,COAL)
    ja,en,zh,ko=(('国際線 到着','International Arrivals','国际航线到达','국제선 도착')
                 if side else ('国内線 到着','Domestic Arrivals','国内航线到达','국내선 도착'))
    icon=Image.new('RGB',(161,161),COAL)
    symbol(icon,0,0,161,'arrival',YELLOW,COAL)
    if not hanging:
        icon=icon.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    im.paste(icon,(532 if hanging else 23,36))
    x=26 if hanging else 206
    if side:
        u=x if hanging else x+389
        d.rounded_rectangle((u,13,u+101,94),6,COAL,MINT,4)
        legend(d,(u+3,21,u+98,58),'北' if side=='North' else '南',36,MINT,JA,'center')
        legend(d,(u+4,62,u+97,88),side,27,MINT,FONT,'center')
    a=x+(121 if side and hanging else 1)
    b=x+(378 if side and not hanging else 489)
    legend(d,(a,29,b,90),ja,59,YELLOW,JA,'center' if not side else 'left')
    legend(d,(x,98,x+489,161),en,61,YELLOW)
    legend(d,(x,169,x+243,210),zh,38,YELLOW,ZH)
    legend(d,(x+260,169,x+491,210),ko,38,YELLOW,KO)
    return im


def curb_icon(im,d,x,y,key):
    if key in ('bus','rail'):
        symbol(im,x,y,79,key,MINT,COAL)
        return
    d.rounded_rectangle((x,y,x+78,y+78),5,MINT)
    if key=='hotel':
        d.ellipse((x+12,y+19,x+28,y+35),COAL)
        d.rectangle((x+30,y+26,x+66,y+42),COAL)
        d.line([(x+9,y+22),(x+9,y+61),(x+9,y+50),(x+69,y+50),(x+69,y+61)],COAL,6)
        return
    if key=='ferry':
        d.rectangle((x+23,y+22,x+55,y+32),COAL)
        d.rectangle((x+31,y+16,x+45,y+22),COAL)
        d.polygon([(x+8,y+44),(x+39,y+33),(x+70,y+44),(x+59,y+59),(x+20,y+59)],COAL)
        d.line([(x+6+i*8,y+63+(-1)**i*2) for i in range(9)],COAL,3)
        return
    if key=='T2':
        legend(d,(x+5,y+8,x+72,y+70),'T2',55,COAL,FONT,'center')
        return
    legend(d,(x+5,y+3,x+73,y+28),key,27,COAL,FONT,'center')
    d.polygon([(x+13,y+50),(x+20,y+33),(x+57,y+33),(x+65,y+50),
               (x+65,y+67),(x+13,y+67)],COAL)
    d.polygon([(x+21,y+46),(x+25,y+37),(x+53,y+37),(x+57,y+46)],MINT)
    for u in (x+20,x+57):
        d.ellipse((u-4,y+52,u+4,y+60),MINT)
        d.rectangle((u-4,y+64,u+4,y+72),COAL)


def curb_e(part):
    im,d=card(744,226,COAL)
    def column(x,lines,y=107,w=95):
        for i,(s,f) in enumerate(zip(lines,(JA,FONT,ZH,KO))):
            top=y+i*25
            legend(d,(x-w/2,top,x+w/2,top+22),s,22-i,MINT,f,'center')
    if part=='dom':
        symbol(im,15,14,86,'left',YELLOW,COAL)
        symbol(im,123,20,80,'departure',YELLOW,COAL)
        legend(d,(17,132,108,211),'2F',65,YELLOW)
        legend(d,(221,24,688,55),'国内線 出発',31,YELLOW,JA)
        legend(d,(221,59,705,91),'Domestic Departures',32,YELLOW)
        legend(d,(221,96,388,122),'国内航线出发',24,YELLOW,ZH)
        legend(d,(394,96,590,122),'국내선 출발',25,YELLOW,KO)
    elif part=='station':
        symbol(im,14,14,90,'left',MINT,COAL)
        legend(d,(21,126,108,199),'2F',65,MINT)
        for i,(icon,lines) in enumerate((
                ('T2',('第2ターミナル','Terminal 2','2号航站楼','제2터미널')),
                ('rail',('鉄 道','Railways','铁路','철도')),
                ('hotel',('ホテル','Hotel','酒店','호텔')),
                ('R',('レンタカー','Rent a car','租车服务','렌터카')),
                ('P',('駐車場','Parking','停车场','주차장')))):
            u=164+i*99
            curb_icon(im,d,u-39,18,icon)
            column(u,lines)
    elif part=='curb':
        symbol(im,19,12,90,'up',MINT,COAL)
        column(64,('直 進','Direct','直走','직진'))
        curb_icon(im,d,120,18,'bus')
        column(159,('バ ス','Bus','巴士','버스'))
        curb_icon(im,d,217,18,'TAXI')
        column(256,('タクシー','Taxi','出租车','택시'))
        d.line((372,15,372,210),MINT,4)
        curb_icon(im,d,527,18,'ferry')
        symbol(im,623,11,91,'right',MINT,COAL)
        legend(d,(441,68,516,97),'135m',26,MINT)
        column(551,('高速船チケットカウンター','Ferry Ticket Counter',
                    '高速船售票柜台','고속선 티켓 카운터'),107,302)
    else:
        raise KeyError(part)
    return im


def exchange_e():
    im,d=card(258,180,'#172441')
    symbol(im,90,8,78,'exchange',WHITE,'#172441')
    legend(d,(9,97,249,129),'Currency Exchange',26,WHITE,FONT,'center')
    d.line((13,136,244,136),WHITE,2)
    for x,t,f in ((44,'外貨両替',JA),(124,'환전',KO),(203,'外币兑换',ZH)):
        legend(d,(x-36,143,x+36,169),t,20,WHITE,f,'center')
    return im


def exchange_front():
    im,d=card(399,126,'#ECE8DF')
    legend(d,(8,8,389,39),'Currency Exchange',30,'#242830',FONT,'center')
    d.line((1,51,397,51),'#252636',3)
    legend(d,(8,62,389,118),'外貨両替',60,'#26262D',JA,'center')
    return im


def currencies():
    im,d=card(136,402,'#982329')
    for i,(code,sign) in enumerate((('TWD','$'),('CNY','¥'),('THB','B'),('HKD','$'))):
        y=35+i*94
        d.ellipse((5,y,70,y+65),outline='#EADBCF',width=2)
        legend(d,(10,y+18,65,y+44),code,21,WHITE,FONT,'center')
        d.ellipse((72,y,130,y+58),outline='#EADBCF',width=2)
        # The base typeface has no Thai baht sign.
        legend(d,(78,y+8,124,y+50),sign,38,WHITE,FONT,'center')
        if code=='THB':
            d.line((99,y+10,99,y+48),WHITE,2)
    return im


def curb(letter):
    im,d=card(398,108,INK)
    d.rounded_rectangle((10,10,96,97),6,LIME)
    legend(d,(15,16,91,91),letter,82,INK,FONT,'center')
    symbol(im,115,20,68,'bus',WHITE)
    legend(d,(199,14,389,51),'バス・タクシー',30,WHITE,JA)
    legend(d,(199,57,389,93),'Bus / Taxi',29,WHITE)
    return im


def lobby():
    # The reverse of the two floor signs confirms the arrival level. No
    # turn arrow here: the nearest curb doors are not on this axis.
    im,d=card(536,127,COAL)
    legend(d,(13,12,112,112),'1F',88,MINT,FONT,'center')
    d.line((127,17,127,110),MINT,2)
    symbol(im,144,19,87,'arrival',MINT,COAL)
    legend(d,(246,10,525,54),'到着ロビー',41,MINT,JA)
    legend(d,(246,64,519,92),'Arrivals Lobby',28,WHITE)
    legend(d,(246,96,377,119),'到达大厅',20,WHITE,ZH)
    legend(d,(384,96,519,119),'도착 로비',20,WHITE,KO)
    return im


def rail():
    return guide('鉄道','Railways','铁路','철도','rail','up','2F',536,127)


def transport(arrow):
    # Seven kana plus the two pictograms are too wide for the standard
    # one-line rail layout. Place the smaller legends on a second baseline.
    im,d=card(594,140,INK)
    symbol(im,13,27,86,arrow,LIME)
    symbol(im,111,27,86,'bus',LIME)
    legend(d,(216,17,578,78),'バス・タクシー',49,LIME,JA)
    legend(d,(217,87,348,123),'Bus / Taxi',27,LIME)
    legend(d,(355,87,466,123),'巴士・出租车',20,LIME,ZH)
    legend(d,(476,87,584,123),'버스・택시',20,LIME,KO)
    return im


def services(ja,en,key):
    # Opaque ink, graphic field flush with the powder-coated head.
    base,ink={
        'bags':('#304E58','#F7E9CA'), 'delivery':('#F2EAD6','#273D4B'),
        'exchange':('#253E4B','#FFF5DD'), 'mobile':('#ECF0E6','#245568')
    }[key]
    im,d=card(750,120,base)
    left=(750-116-max(49*len(ja),19*len(en)))//2
    symbol(im,left,17,86,key,ink,base)
    legend(d,(left+112,10,737,64),ja,49,ink,JA)
    legend(d,(left+114,72,737,106),en,33,ink)
    return im


def companion(domestic):
    # The second portrait faces visitors reading Japanese. Retain exactly
    # the primary log's rows, ordering, empty times and JST archive stamp.
    import flightboards as fb
    w,h=640,878
    rows=fb.DATA['domestic' if domestic else 'international']
    im,d=fb.header(w,h,('国内線' if domestic else '国際線')+'到着',
                   ('Domestic' if domestic else 'Intl.')+' Arrivals','LOG  /  JST',False)
    headers=[(18,218,'出発地'),(258,127,'便名'),(505,122,'到着時刻')]
    if not domestic:
        headers.append((390,106,'定刻'))
    for x,n,s in headers:
        fb.put(d,x,126,n,s,18,fb.MILK,fb.JAPAN)
    pitch=round(680/len(rows))
    for i,r in enumerate(rows):
        y=148+pitch*i
        fb.stripe(d,w,i,y,pitch)
        c=y+pitch*.5
        ja=fb.DATA['airports'][r['airport']][0]
        if domestic:
            fb.put(d,17,c-14,220,ja,29,fb.MILK,fb.JAPAN)
            fb.put(d,18,c+19,205,r['airport'],22,fb.AQUA)
            fb.put(d,258,c-14,202,r['flight'],31)
            fb.put(d,258,c+19,211,fb.DATA['carriers'][r['flight'][:2]],21,'#bcd1df',fb.REGULAR)
        else:
            fb.put(d,17,c,216,ja,23,fb.MILK,fb.JAPAN)
            fb.put(d,258,c,114,r['flight'],22)
            fb.put(d,390,c,103,r['scheduled'],24,'#c4d8e6',fb.DIGITS)
        fb.put(d,505,c,116,r.get('actual',''),34 if domestic else 25,'#92e3c9',fb.DIGITS)
    return im


def notice(ja,en,key,color):
    # A5 portrait instructions in a clear acrylic stand. No fictitious
    # prices, schedules, rates, contact details or operator branding.
    im,d=card(130,184,'#F2EDE1')
    d.rectangle((0,0,129,10),color)
    symbol(im,34,24,62,key,color,'#F2EDE1')
    legend(d,(7,95,122,124),ja,23,color,JA,'center')
    legend(d,(7,132,122,158),en,17,color,FONT,'center')
    d.line((13,169,116,169),color,2)
    return im


def desk_label(ja,en):
    im,d=card(258,88,'#EAE4D6')
    d.rectangle((0,0,7,87),'#AB813C')
    legend(d,(13,8,252,45),ja,32,'#263943',JA,'center')
    legend(d,(13,53,252,79),en,22,'#263943',FONT,'center')
    return im


def packet(key):
    color,ja={'sim':('#32697C','SIMカード'),'wifi':('#34506B','レンタル'),
              'esim':('#896344','データ通信')}[key]
    im,d=card(74,106,color)
    d.rectangle((0,0,73,14),'#EAE6D9')
    d.rounded_rectangle((28,4,45,9),3,'#303336')
    legend(d,(4,27,69,57),{'sim':'SIM','wifi':'Wi-Fi','esim':'eSIM'}[key],26,WHITE,FONT,'center')
    legend(d,(3,69,70,86),ja,12,WHITE,JA_BOOK,'center')
    d.line((14,96,59,96),'#DECF9D',2)
    return im


def clock_panel(north):
    im, d = card(66, 268, '#FFFDED')
    ink = '#DA7033' if north else '#1369AA'
    text(d,33,35,'北' if north else '南',47,ink,JA)
    for i, ch in enumerate('NORTH' if north else 'SOUTH'):
        text(d,33,85+i*36,ch,32,ink)
    return im


def signs():
    import flightboards as fb
    from canyon_signs import exit_panel
    data = {
        'lit_E_exit':exit_panel().crop((0,0,136,136)),
        'north':arrival('North'),
        'south':arrival('South'),
        'lit_south':arrival('South',True), 'lit_north':arrival('North',True),
        'lit_E_dom':curb_e('dom'), 'lit_E_rail':curb_e('station'),
        'lit_E_fx':exchange_e(), 'panel_E_fx':currencies(), 'panel_E_window':exchange_front(),
        'dom':arrival(),
        'rail':rail(), 'curb_l':transport('left'), 'curb_r':transport('right'),
        'lit_curb_ahead':transport('up'), 'lit_landing1':lobby(),
        'bags':services('手荷物一時預かり','Baggage Storage','bags'),
        'delivery':services('手荷物宅配','Baggage Delivery','delivery'),
        'exchange':services('外貨両替','Currency Exchange','exchange'),
        'mobile':services('通信サービス','SIM & Wi-Fi','mobile'),
        'flights':fb.arrivals(False), 'domestic':fb.arrivals(True),
        'lcd_intl_ja':companion(False), 'lcd_dom_ja':companion(True),
        'clockN':clock_panel(True), 'clockS':clock_panel(False)
    }
    for key,ja,en,icon,color in (
        ('deposit','お預け','Drop-off','bags','#33665C'),
        ('collect','お受取り','Pick-up','bags','#884431'),
        ('forms','送り状','Waybill','delivery','#205364'),
        ('delivery','宅配受付','Delivery','delivery','#6F502D'),
        ('cash','外貨両替','Exchange','exchange','#364C62'),
        ('sim','通信案内','SIM / Wi-Fi','mobile','#246A77')):
        data['print_'+key]=notice(ja,en,icon,color)
    for key,ja,en in (('deposit','お預け','Drop-off'),('collect','お受取り','Pick-up'),
                      ('forms','送り状記入台','Waybills'),('locker','受取ロッカー','Pick-up lockers'),
                      ('return','返却口','Returns'),('sim','SIMカード','SIM cards'),
                      ('auto','外貨自動両替機','Currency exchange')):
        data['panel_'+key]=desk_label(ja,en)
    for key in ('sim','wifi','esim'):
        data['print_pack_'+key]=packet(key)
    for n in range(1,4):
        im,d=card(86,86,'#263B46')
        legend(d,(7,9,78,76),str(n),70,WHITE,FONT,'center')
        data['panel_window'+str(n)]=im
    im, d = card(116, 116, '#2E3641')
    d.ellipse((4,4,111,111), '#AB241D', WHITE, 4)
    d.rounded_rectangle((21,49,94,66),2,WHITE)
    data['print_stop']=im
    im, d = card(358, 88, '#A43228')
    d.ellipse((8,9,78,79), WHITE)
    d.rectangle((16,37,70,51), '#A52F2A')
    text(d,216,27,'進入禁止',31,WHITE,JA)
    text(d,216,65,'NO ENTRY',24)
    data['noentry'] = im
    im, d = card(158, 170, INK)
    legend(d,(10,10,148,101),'1F',107,WHITE,FONT,'center')
    d.line((12,108,146,108), '#918C80', 2)
    legend(d,(10,117,148,158),'ARRIVALS',23,LIME,FONT,'center')
    data['level'] = im
    for letter in 'ABCDEFGH':
        data['door'+letter] = curb_e('curb') if letter=='E' else curb(letter)
    return {'arr_'+key:im for key,im in data.items()}
