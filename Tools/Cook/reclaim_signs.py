"""Hand-drawn masters for the 1F arrival area. Each key names its substrate.

8 May 2026, the landing directory, cyan header, blue alternating rows,
magenta belt circles, shutters and the paired route displays:
https://voyage.pen-and.co.jp/br132-report/
https://g8906011.pixnet.net/blog/posts/9577793736
17 Feb, 5 and both screens, 7 Mar ABC feature, 6 in the background:
https://ameblo.jp/greenrose1/entry-12957002739.html
https://abc-magazine.asahi.co.jp/post-74683/
https://siracco-notes.com/day6-travel-log/ shows the apron film up close.
Artwork is redrawn, without imported photos, mascots or scannable codes.
Other belts use the same finish by inference. Colours are camera estimates.

Flight facts come only from the offline arrival log. Display the project
14:22 reference time, hiding actual times later than that. The log has
no belt allocations. Mark the three illustrative pairs on the displays.
"""
from PIL import Image, ImageDraw
from canyon_signs import FONT, JA, JA_BOOK, ZH, KO, WHITE, legend, symbol
from flightboards import DATA, DATE, DIGITS, REGULAR

INK = '#161619'
LEMON = '#E2EA37'
MINT = '#98DDCE'
DARK = '#1A2A38'
SKY = '#3EC0F1'
PINK = '#C6248E'
LAPIS = '#122F99'
INDIGO = '#14205F'
BLUE = '#1461A9'
RED = '#BA3032'
ROUTES = {'a':'#108855','b':'#C13E8D','c':'#D66216','d':'#226BC1'}
EXAMPLES = {2:'MU515',5:'UO686',7:'JX822'}
STAMP = DATE.strftime('%b %d, %Y')+'   '+DATA['asOf']
# The BR132 photograph has 13 populated and five unoccupied stripes.
# https://voyage.pen-and.co.jp/br132-report/  (May 8, 2026, 12:29 JST)
# The time window is a scene choice for the archived T1 arrivals only.
CLAIM_CAPACITY = 18
CLAIM_WINDOW = ('13:00','15:05')


def card(w,h,bg=INK):
    im = Image.new('RGB',(w,h),bg)
    return im,ImageDraw.Draw(im)


def label(d,rect,s,n,col=WHITE,face=FONT):
    legend(d,rect,s,n,col,face,'center')


def tile(w,h,s,n,fg,bg,font=FONT,inset=4):
    im,d = card(w,h,bg)
    label(d,(inset,inset,w-inset,h-inset),s,n,fg,font)
    return im


def _claim_rows():
    first,last = CLAIM_WINDOW
    if DATA['terminal']!='T1':
        raise ValueError('The international claim hall requires the T1 flight log')
    rows = [r for r in DATA['international'] if first<=r['scheduled']<=last]
    if len(rows)>CLAIM_CAPACITY:
        raise ValueError('T1 baggage display needs another page for this time window')
    # No parking stands, departure gates or recorded belts occur in this
    # ledger of inbound flights. Never join by registration. In the
    # project fleet HL8013 is arrival LJ251 and departure LJ236, but
    # only the latter owns stand 35. See Tests/Flights.py.
    # Sample belts must reference distinct, already arrived flights.
    arrived = {r['flight'] for r in rows if r.get('actual') and r['actual']<=DATA['asOf']}
    if (len(set(EXAMPLES.values()))!=len(EXAMPLES) or
            any(n not in range(1,9) or f not in arrived for n,f in EXAMPLES.items())):
        raise ValueError('Bad sample belt or an arrival outside the scene time')
    return rows


def _claim():
    w,h = 864,486
    im,d = card(w,h,LAPIS)
    d.rectangle((0,0,w,55),SKY)
    legend(d,(9,3,162,31),'手荷物受取',25,DARK,JA)
    legend(d,(168,3,442,31),'Baggage Claims',25,DARK)
    d.rectangle((662,0,w,30),PINK)
    label(d,(667,3,859,27),STAMP,18)
    for x,s in ((8,'定刻  Time'),(102,'到着  Arrived'),(216,'出発地  From'),
                (481,'航空会社  Airline'),(649,'ベルト'),(733,'状況  Status')):
        legend(d,(x,35,x+154,52),s,14,DARK,JA)
    # Every row in the selected window is painted, including LJ251.
    # Reserve the last 25 pixels for the sample allocation disclaimer.
    arrivals = _claim_rows()
    for i in range(CLAIM_CAPACITY):
        top = 56+405*i//CLAIM_CAPACITY
        bottom = 56+405*(i+1)//CLAIM_CAPACITY
        if i%2==0:
            d.rectangle((0,top,w,bottom-1),INDIGO)
        if i>=len(arrivals):
            continue
        row = arrivals[i]
        ja,en,_ = DATA['airports'][row['airport']]
        code = row['flight']
        actual = row.get('actual') or ''
        if actual>DATA['asOf']:
            actual = ''
        r = (top+2,bottom-2)
        for l,u,s,f,col in ((8,80,row['scheduled'],FONT,WHITE),(102,179,actual,FONT,'#FFE685'),
                              (212,331,ja,JA,WHITE),(341,459,en.upper(),FONT,WHITE),
                              (529,630,code[:2]+' '+code[2:],FONT,WHITE)):
            if s:
                legend(d,(l,r[0],u,r[1]),s,18,col,f)
        d.rectangle((472,top+3,516,bottom-4),'#EBEDF2')
        label(d,(475,top+4,513,bottom-4),code[:2],14,'#254E85')
        n = next((n for n,f in EXAMPLES.items() if f==code),None)
        if n:
            d.ellipse((652,top+1,672,top+21),PINK)
            label(d,(654,top+2,670,top+20),str(n),18)
            legend(d,(730,top+2,858,bottom-2),'手荷物受取中',16,'#FFE26B',JA)
    d.rectangle((0,461,w,h),'#15244C')
    legend(d,(9,464,851,483),f'運航記録   {DATE:%Y.%m.%d}      ベルト番号・状況は表示例です     /     Sample belts and status',
           16,'#C1DBF7',JA_BOOK)
    return im


def _belt(n=None):
    im,d = card(304,171,'#122A85')
    d.rectangle((0,0,303,21),SKY)
    d.rectangle((177,0,303,21),PINK)
    label(d,(4,1,174,19),'Welcome to Kansai Airport',13,DARK)
    label(d,(179,2,300,19),STAMP,12)
    d.rectangle((0,104,303,143),'#214BC2')
    d.rectangle((0,144,303,170),INDIGO)
    if n is None:
        label(d,(3,28,300,71),'手荷物受取',35,WHITE,JA)
        label(d,(3,73,300,99),'Baggage Claims',23)
        label(d,(4,110,300,137),'Welcome to KANSAI',22)
        return im
    flight = EXAMPLES[n]
    row = next(f for f in _claim_rows() if f['flight']==flight)
    ja,en,_ = DATA['airports'][row['airport']]
    legend(d,(8,29,259,62),ja,31,WHITE,JA)
    legend(d,(9,66,284,98),en.upper(),28)
    d.rectangle((264,26,298,49),'#EAEFEF')
    label(d,(265,28,296,47),'1st',17,DARK)
    d.rectangle((8,110,58,137),'#F4F6F7')
    label(d,(9,111,56,136),flight[:2],22,BLUE)
    legend(d,(72,110,268,137),flight[:2]+' '+flight[2:],25)
    label(d,(5,148,299,166),'手荷物受取中   Bags arriving     /   表示例',15,'#FFE277',JA)
    return im


def _claim_icon(d,x,y,w,bg,fg):
    def pt(a,b):
        return x+round(a*w/100),y+round(b*w/100)
    def line(points,n):
        d.line([pt(a,b) for a,b in points],fg,max(1,round(w*n/100)),joint='curve')
    d.rounded_rectangle((x,y,x+w,y+w),round(w*.06),bg)
    d.ellipse((*pt(31,12),*pt(45,26)),fg)
    line(((24,88),(23,53),(34,32),(55,46)),10)
    line(((26,50),(37,66),(38,89)),7)
    d.rounded_rectangle((*pt(51,50),*pt(78,73)),2,fg)
    line(((57,52),(57,45),(71,45),(71,52)),3)
    line(((46,78),(87,78)),4)
    for k in range(5):
        d.ellipse((*pt(46+9*k,82),*pt(50+9*k,86)),fg)


def _info():
    im,d = card(506,104)
    d.ellipse((10,15,84,89),MINT)
    label(d,(24,18,70,84),'i',77,INK)
    _claim_icon(d,100,15,74,LEMON,INK)
    legend(d,(188,12,395,56),'手荷物受取り',38,LEMON,JA)
    legend(d,(190,60,398,91),'Baggage Information',23,LEMON)
    legend(d,(413,18,504,51),'托运行李',22,LEMON,ZH)
    legend(d,(413,61,504,88),'수하물 수취',22,LEMON,KO)
    return im


def _directory(side=''):
    # Passenger looks landside, so 8 and the south exit are on the LEFT.
    im,d = card(356,214,'#121316')
    for i,k in enumerate(('rail','bus')):
        symbol(im,132+i*38,5,30,k,MINT,INK)
    for x,t in ((102,'i'),(227,'P'),(265,'TAXI')):
        d.rounded_rectangle((x-15,5,x+15,35),5,MINT)
        label(d,(x-14,7,x+14,33),t,23,INK)
    d.polygon(((4,49),(73,49),(73,84),(281,84),(281,49),(352,49),
               (352,142),(294,142),(294,107),(58,107),(58,142),(4,142)),
              '#303033')
    for u,ja,en in ((122,'南','South'),(237,'北','North')):
        label(d,(u-45,42,u+12,63),'出口',20,LEMON,JA)
        label(d,(u+14,42,u+43,58),ja,14,MINT,JA)
        label(d,(u+10,59,u+45,70),en,10,MINT)
        symbol(im,u-11,64,23,'up',LEMON,INK)
    d.rectangle((71,88,285,116),LEMON)
    label(d,(74,91,282,113),'電子       税関   Customs       電子',16,INK,JA)
    label(d,(123,119,210,140),'動植物検疫',12,LEMON,JA)
    for u in (31,326):
        label(d,(u-24,113,u+24,137),'WC',17,MINT)
    for i in range(8):
        x = 10+i*43
        d.rounded_rectangle((x,149,x+34,209),15,LEMON)
        label(d,(x+2,151,x+32,180),str(8-i),26,INK)
        _claim_icon(d,x+7,182,20,LEMON,INK)
    if side:
        x = 214 if side=='north' else 42
        d.line((x,138,x+8,133),RED,3)
        d.ellipse((x-3,135,x+4,142),RED)
        d.rounded_rectangle((x+6,119,x+64,143),3,RED)
        label(d,(x+7,120,x+63,131),'現在地',11,WHITE,JA)
        label(d,(x+7,131,x+63,142),'You are here',9)
    return im


def _strip():
    # Separate original geometric motifs. Width follows the 4.29 m repeat
    # on a .238 m face. Ends are white so the atlas seam stays invisible.
    im,d = card(1044,58,'#FAF9F4')
    c,b,r,g = '#EDAB17','#307CBD','#BC262C','#258D85'
    def block(i,color):
        x = i*58
        d.rectangle((x,0,x+57,57),color)
        return x
    def waves(x,colour):
        # Five arcs within the white square beside the castle, as seen
        # in https://siracco-notes.com/day6-travel-log/
        for rad in (20,29,38,47,56):
            d.arc((x+57-rad,57-rad,x+57+rad,57+rad),180,270,colour,3)
    def pagoda(x):
        d.line((x+29,0,x+29,55),r,2)
        for i in range(3):
            y = 15+i*14
            d.polygon(((x+29,y-9),(x+8-i*3,y+3),(x+18,y+3),(x+18,y+10),
                       (x+40,y+10),(x+40,y+3),(x+50+i*3,y+3)),r)
    block(1,c)
    for i in range(3):
        x,y = 87,48-13*i
        w = 24-4*i
        d.rectangle((x-w+5,y-8,x+w-5,y+3),WHITE)
        d.polygon(((x-w,y-7),(x,y-18),(x+w,y-7)),g)
        for a in (-4,0,4):
            d.rectangle((x+a,y-6,x+a+1,y-3),g)
    waves(116,b)
    d.pieslice((116,0,232,116),270,360,c)
    d.pieslice((232,0,348,116),180,270,b)
    x = block(5,b)
    d.polygon(((x,0),(x,58),(x+58,58)),r)
    pagoda(block(6,c))
    x = block(7,'#F5F0E4')
    d.ellipse((x+8,0,x+50,45),g)
    d.line((x+28,18,x+28,57),DARK,3)
    for a,y in ((16,14),(31,8),(25,27)):
        d.ellipse((x+a,y,x+a+8,y+8),c)
    block(8,r)
    d.pieslice((464,-58,580,58),90,180,WHITE)
    x = block(9,b)
    waves(x,WHITE)
    label(d,(622,4,927,24),'Shaping a New Journey',20,DARK,REGULAR)
    label(d,(598,25,944,55),'KANSAI  AIRPORTS',30,DARK)
    for x,y,q in ((577,16,b),(581,30,r)):
        d.ellipse((x,y,x+14,y+19),q)
    d.ellipse((578,21,589,32),WHITE,outline=INK,width=2)
    d.pieslice((928,0,1044,116),180,263,b)
    return im


def _welcome():
    im,d = card(342,219,'#FCFAF6')
    label(d,(8,12,334,63),'Welcome to',56,RED)
    label(d,(8,68,334,121),'KANSAI!',61,BLUE)
    band = _strip().crop((58,0,580,58)).resize((342,44),Image.Resampling.LANCZOS)
    im.paste(band,(0,131))
    im.paste(band.transpose(Image.Transpose.ROTATE_180),(0,175))
    return im


def _cart_line():
    im,d = card(336,29,'#F7F5EF')
    d.rectangle((0,0,335,2),RED)
    d.rectangle((0,26,335,28),RED)
    for u in (9,174):
        d.line(((u,6),(u+5,6),(u+9,18),(u+23,18),(u+26,9),(u+7,9)),RED,2)
        for v in (u+10,u+22):
            d.ellipse((v-2,19,v+2,23),RED)
        d.rounded_rectangle((u+33,5,u+86,23),9,RED)
        label(d,(u+36,6,u+83,21),'STOP',15)
    label(d,(102,5,160,23),'CART',17,RED)
    label(d,(266,5,330,23),'カート',17,RED,JA)
    return im


def _cart_plates():
    """Handle cards, lower inserts and tall side panels, redrawn at 350 px/m.

    Sep 2025 https://wrpgu.livedoor.blog/archives/33025121.html
    Feb 2026 https://ameblo.jp/greenrose1/entry-12957002739.html
    Only the KIX side is visible on the navy cart. Its other two inserts
    and the information on the back of the rack are interpretations.
    """
    serif = FONT.with_name('Times New Roman.ttf')
    blue,red,navy = '#23387C','#B11F29','#263451'
    plates = {}
    for key,colour,title in (('dhc',blue,'DHC'),('taka',red,'Takashimaya'),
                              ('kix',navy,'KANSAI AIRPORTS')):
        font = FONT if key=='kix' else serif
        plates['film_cart_bar_'+key] = tile(148,43,title,38,WHITE,colour,font,5)
        side,d = card(60,194,colour)
        base,g = card(156,94,colour)
        if key=='dhc':
            for i,c in enumerate(title):
                label(d,(4,33+i*43,56,74+i*43),c,52,WHITE,serif)
            label(g,(4,18,74,76),title,33,WHITE,serif)
            g.rectangle((78,0,155,93),'#E1DCD5')
            # Only the broad shapes of the packaging are readable.
            for x,h,bottle,cap in ((86,31,'#B2BD46','#8C8D8E'),
                                   (129,45,'#E19069','#373235')):
                g.rounded_rectangle((x,h,x+18,88),4,bottle)
                g.rectangle((x+3,6,x+15,h),cap)
                g.line((x+5,h+5,x+5,82),'#FFEDC5',2)
            g.ellipse((103,64,127,87),fill='#FAF8F2',outline='#C1B5A8',width=2)
        elif key=='taka':
            for j,t in enumerate(('Welcome','欢迎光临','환영합니다','Bienvenue')):
                y = 9+27*j
                d.rounded_rectangle((6,y,53,y+23),11,outline='#E58989')
                label(d,(9,y+4,50,y+19),t,10,WHITE,(FONT,ZH,KO,FONT)[j])
            for canvas,x,y,r in ((d,30,146,21),(g,78,36,29)):
                canvas.ellipse((x-r,y-r,x+r,y+r),WHITE)
                label(canvas,(x-r+3,y-r+3,x+r-3,y+r-3),'高',r*2-5,red,JA)
            label(d,(3,170,57,181),title,11,WHITE,serif)
            label(g,(8,67,148,88),title,23,WHITE,serif)
        else:
            line = tile(194,60,title,24,WHITE,navy,FONT,7)
            side = line.transpose(Image.Transpose.ROTATE_270)
            label(g,(5,16,151,34),'Shaping a New Journey',12)
            label(g,(4,36,152,66),title,25)
            base.paste(_strip().crop((58,0,580,58)).resize((156,18),Image.Resampling.LANCZOS),(0,76))
        plates['film_cart_side_'+key] = side
        plates['film_cart_base_'+key] = base
    notice,d = card(154,47,'#F4ECCE')
    d.ellipse((4,9,32,37),outline=RED,width=3)
    d.line((7,13,28,33),RED,4)
    label(d,(36,3,151,20),'カートの取り扱い',14,INK,JA)
    label(d,(36,22,151,40),'Cart precautions',12,INK)
    plates['film_cart_notice'] = notice
    return plates


def _direction(side):
    # Viewer faces -Y, north to the right. Left at north means 4–8.
    im,d = card(530,85)
    if side=='customs':
        symbol(im,8,9,67,'up',LEMON,INK)
        legend(d,(89,10,211,69),'税関',49,LEMON,JA)
        legend(d,(224,13,405,69),'Customs',39,LEMON)
        legend(d,(431,9,519,40),'海关',24,MINT,ZH)
        legend(d,(431,44,519,76),'세관',24,MINT,KO)
        return im
    left,right = ('4–8','1–3') if side=='north' else ('8','1–7')
    symbol(im,6,11,65,'left',LEMON,INK)
    symbol(im,459,11,65,'right',LEMON,INK)
    label(d,(68,11,188,74),left,58,LEMON)
    label(d,(342,11,462,74),right,58,LEMON)
    _claim_icon(d,196,13,57,LEMON,INK)
    label(d,(259,11,344,43),'手荷物',23,LEMON,JA)
    label(d,(259,46,344,73),'Baggage',19,LEMON)
    return im


def _group(first):
    im,d = card(212,91)
    label(d,(67,7,208,84),'1–4' if first else '5–8',81,LEMON,DIGITS)
    d.line(((56,72),(22,72),(22,20)),LEMON,7,joint='curve')
    d.line(((6,39),(22,14),(39,39)),LEMON,7,joint='curve')
    return im


def _lift_guide(turn=None):
    # 1F landing. The two doorways face opposite directions. Use two
    # separate faces rather than flipping the symbols and the type.
    if turn is None:
        im,d = card(308,70)
        symbol(im,7,7,56,'lift',MINT,INK)
        label(d,(69,4,210,39),'エレベーター',22,MINT,JA)
        label(d,(69,41,210,64),'Elevator',20,MINT)
        symbol(im,214,20,29,'up',MINT,INK)
        label(d,(246,10,302,58),'3F',39,MINT)
    else:
        im,d = card(220,55)
        symbol(im,3,6,43,turn,LEMON,INK)
        _claim_icon(d,52,6,43,LEMON,INK)
        label(d,(99,4,216,30),'手荷物受取',20,LEMON,JA)
        label(d,(99,31,216,51),'Baggage Claim',15,LEMON)
    return im


def _exit(side):
    if side in ('north','south'):
        im,d = card(144,136,'#232F55')
        label(d,(7,4,136,87),'北' if side=='north' else '南',78,WHITE,JA)
        label(d,(6,91,137,129),side.title(),38)
    elif side=='exit':
        im,d = card(343,36,'#203460')
        for a,b,s,font in ((5,65,'到着口',JA),(77,152,'Arrivals',FONT),
                           (164,242,'到达出口',ZH),(255,337,'도착 출구',KO)):
            label(d,(a,4,b,32),s,20,WHITE,font)
    else:
        im,d = card(246,78,'#19376C')
        x = 159 if side=='left' else 25
        label(d,(x-12,4,x+70,48),'出口',39,WHITE,JA)
        label(d,(x-7,49,x+63,73),'Exit',25)
        symbol(im,11 if side=='left' else 164,6,65,side,LEMON,'#19376C')
        label(d,(89,10,152,37),'出口',21,WHITE,ZH)
        label(d,(89,38,152,68),'출구',20,WHITE,KO)
    return im


def _wc(d,x,y,index,fg):
    if index==2:
        d.ellipse((x+9,y+7,x+23,y+21),fg)
        d.line(((x+16,y+20),(x+20,y+43),(x+40,y+43),(x+50,y+63),(x+58,y+61)),
               fg,6,joint='curve')
        d.line((x+19,y+30,x+37,y+30),fg,5)
        d.arc((x+3,y+31,x+42,y+70),9,246,fg,5)
    else:
        d.ellipse((x+22,y+4,x+36,y+18),fg)
        d.rounded_rectangle((x+18,y+20,x+40,y+48),4,fg)
        if index==0:
            d.polygon(((x+19,y+21),(x+9,y+52),(x+48,y+52),(x+39,y+21)),fg)
        else:
            d.line((x+15,y+26,x+15,y+45),fg,4)
            d.line((x+43,y+26,x+43,y+45),fg,4)
        for k in (23,35):
            d.line((x+k,y+44,x+k,y+70),fg,7)


def _facility(key):
    im,d = card(342,74)
    if key=='toilets':
        for i in range(3):
            _wc(d,i*62+5,0,i,MINT)
        label(d,(203,7,330,37),'お手洗い',26,MINT,JA)
        label(d,(203,39,330,69),'Toilets',26,MINT)
    else:
        im,d = card(136,78,'#313E43')
        for r in (10,19,29):
            d.arc((37-r,57-r,37+r,57+r),224,316,MINT,4)
        d.ellipse((34,55,41,62),MINT)
        label(d,(69,8,126,34),'Free',21,MINT)
        label(d,(65,36,129,68),'Wi-Fi',21,MINT)
    return im


def _customs(mode):
    # Colour channels, March 2026, diagram on p.6 of
    # https://www.customs.go.jp/osaka/news/news_pdf/gyoseikon_shiryou2_kanshi.pdf
    if mode=='paper':
        im,d = card(340,98)
        d.rectangle((13,13,69,83),'#F2DA72')
        for h in (24,33,42,51,60,69):
            d.line((22,h,60,h),INK,3)
        label(d,(82,5,331,53),'紙申告エリア',38,WHITE,JA)
        label(d,(82,54,331,91),'Paper Declaration',25)
        return im
    im,d = card(228,160)
    if mode=='ad':
        for x in (55,153):
            d.rounded_rectangle((x,16,x+20,92),3,WHITE)
            d.rectangle((x+6,21,x+14,31),INK)
        for x in (79,117):
            d.rectangle((x,37,x+34,75),WHITE)
    else:
        d.ellipse((106,18,133,45),WHITE)
        d.polygon(((100,17),(125,8),(142,15),(139,21),(111,22)),WHITE)
        d.polygon(((93,87),(93,49),(107,43),(122,56),(135,43),(149,51),
                   (149,87)),WHITE)
        d.line(((69,53),(81,73),(114,66)),WHITE,8)
        d.rectangle((49,82,179,92),WHITE)
    for j,key in enumerate(mode):
        x = 3+112*j
        d.rectangle((x,99,x+109,157),ROUTES[key])
        label(d,(x+12,99,x+95,155),key,58)
    return im


def _tablet(mode):
    # The QR graphic is replaced with an unlinked phone pictogram.
    # Device and UI arrangement on pp.8–9 of the Osaka Customs handout.
    # https://www.customs.go.jp/osaka/kanku_t1_tetsuzuki.pdf#page=8
    im,d = card(153,272,'#132FB6')
    if mode=='bc':
        for i,ch in enumerate('bc'):
            u = i*77
            d.rectangle((u,0,u+76,79),ROUTES[ch])
            label(d,(u+2,5,u+72,70),ch,68)
        d.rectangle((0,80,152,271),'#F9D656')
        label(d,(3,94,149,121),'税関検査台',22,DARK,JA)
        label(d,(3,124,149,152),'Customs',22,DARK)
        symbol(im,28,164,96,'up',DARK,'#F9D656')
        return im
    label(d,(5,4,148,48),'Visit Japan Web',17)
    if mode=='routes':
        for j,key in enumerate('abcd'):
            y = 49+j*52
            d.rectangle((3,y,149,y+50),ROUTES[key])
            label(d,(9,y+9,82,y+39),'ROUTE',16)
            label(d,(89,y+2,143,y+47),key,49)
        return im
    d.rectangle((0,53,152,271),'#F7F8F6')
    label(d,(5,64,147,90),'電子申告',22,DARK,JA)
    label(d,(4,93,148,114),'Scan your code' if mode=='kiosk' else 'Customs Declaration',16,DARK)
    d.rounded_rectangle((46,128,106,230),7,DARK)
    d.rectangle((51,139,101,217),'#E2F2FB')
    d.ellipse((72,220,79,227),WHITE)
    d.rounded_rectangle((59,158,93,191),3,'#2962A2')
    d.line(((64,175),(72,182),(88,166)),WHITE,4)
    label(d,(3,239,149,266),'パスポート    Passport',13,BLUE,JA)
    return im


def _marker(red):
    im,d = card(144,92,'#B93129' if red else '#087147')
    label(d,(6,6,138,51),'課 税' if red else '免 税',34,WHITE,JA)
    label(d,(4,55,140,86),'TAXABLE' if red else 'DUTY-FREE',21)
    return im


def _inspection_item(d,x,y,kind):
    d.rectangle((x,y,x+54,y+54),outline='#F2F2EC',width=2)
    if kind==0:   # pineapple
        d.ellipse((x+13,y+15,x+40,y+48),'#ECD460')
        for a in (17,26,35):
            d.line((x+a,y+6,x+27,y+19),'#5DC887',6)
        for i in range(3):
            d.line((x+17,y+22+6*i,x+34,y+30+6*i),'#FDF5A2',2)
    elif kind==1:
        for a in (10,24):
            d.ellipse((x+a,y+14,x+a+21,y+37),'#E94448')
        d.polygon(((x+11,y+28),(x+44,y+28),(x+27,y+47)),'#E94448')
        d.line((x+27,y+22,x+32,y+6),'#FBDD5D',4)
    elif kind==2:
        d.ellipse((x+8,y+8,x+46,y+46),'#F7AC77')
        d.polygon(((x+13,y+22),(x+14,y+8),(x+22,y+14),
                   (x+36,y+14),(x+42,y+9),(x+40,y+26)),'#F7AC77')
        for a in (19,34):
            d.ellipse((x+a,y+22,x+a+3,y+25),INK)
        d.ellipse((x+18,y+29,x+37,y+42),'#F17E84')
        for a in (23,30):
            d.ellipse((x+a,y+33,x+a+3,y+37),INK)
    else:
        for a in (22,15,8):
            d.ellipse((x+a,y+11,x+a+24,y+44),'#DF6473','#F4D5CC',3)
        d.ellipse((x+14,y+24,x+21,y+32),'#FFF6DB')


def _quarantine(plant,light):
    # The illuminated unit above a KIX counter is photographed on p.6:
    # https://www.maff.go.jp/pps/j/guidance/pps_info/attach/pdf/index-18.pdf
    ja = '植物検疫' if plant else '動物検疫'
    en = 'Plant Quarantine' if plant else 'Animal Quarantine'
    if light:
        im,d = card(364,93,'#292C30')
        for j in range(2):
            _inspection_item(d,13+j*270,19,(0 if plant else 2)+j)
        label(d,(72,9,281,52),ja,37,WHITE,JA)
        label(d,(70,53,282,86),en,24)
    else:
        im,d = card(268,54,'#A6D856' if plant else '#16517E')
        if plant:
            for x in (67,134,201):
                d.line((x,0,x,35),WHITE,3)
            d.rectangle((0,35,267,53),WHITE)
        for i,ch in enumerate(ja):
            label(d,(i*67,2,i*67+66,34),ch,32,INK if plant else WHITE,JA)
        label(d,(1,36,266,53),en.upper(),16,RED if plant else WHITE)
    return im


def _notice():
    im,d = card(318,138,'#54595C')
    legend(d,(12,6,302,32),'手荷物をご確認ください',20,WHITE,JA)
    d.line((12,38,304,38),'#F9F8EA',1)
    for y,txt,font in ((45,'Please check your baggage tag.',FONT),
                       (74,'请核对行李牌，避免误领。',ZH),
                       (102,'수하물 표를 확인해 주십시오.',KO)):
        legend(d,(12,y,307,y+23),txt,17,WHITE,font)
    return im


def _photo():
    im,d = card(82,114,'#E5E7E4')
    d.rectangle((3,5,79,30),'#2F6599')
    label(d,(5,8,77,27),'NO PHOTO',15)
    d.rectangle((15,48,67,84),DARK)
    d.ellipse((28,52,54,78),WHITE)
    d.ellipse((33,57,49,73),DARK)
    d.rectangle((21,40,35,50),DARK)
    d.line((19,86,64,40),RED,8)
    d.line((20,40,65,87),RED,8)
    label(d,(5,93,77,112),'撮影禁止',14,RED,JA)
    return im


def _poster(kind):
    # Recreate the structure and colour of the sheets; no dated rules,
    # fines or official legal wording copied into the historical scene.
    # https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf#page=1
    plant = kind=='fruit'
    bg = '#EDEFA6' if plant else '#FFF4D7'
    im,d = card(117,166,bg)
    d.rectangle((0,0,116,19),'#488F55' if plant else RED)
    label(d,(2,2,115,17),'植物検疫' if plant else '動物検疫',14,WHITE,JA)
    label(d,(3,22,114,44),'果物・野菜' if plant else '肉製品',19,DARK,JA)
    d.ellipse((23,46,93,116),WHITE,outline=RED,width=4)
    if plant:
        d.ellipse((37,67,63,98),RED)
        d.ellipse((52,66,81,98),'#9FBC34')
        d.line((52,67,61,55),'#3D8845',4)
    else:
        d.ellipse((38,66,78,99),'#E58978',outline='#AB5840',width=3)
        d.ellipse((47,72,62,84),WHITE)
    d.line((35,57,83,104),RED,5)
    label(d,(2,120,115,142),'Fruit & vegetables' if plant else 'Meat products',14,RED)
    label(d,(1,144,116,162),'Plant Quarantine' if plant else 'Animal Quarantine',11,DARK)
    return im


def _form(lang):
    # Visible top half of pocket copies. C-5360 is tall and narrow, and
    # the lower questions are behind the lip. Titles, rule weight and
    # checkbox rhythm only; these simplified props are not usable forms.
    # https://www.customs.go.jp/kaisei/youshiki/form_C/C5360.pdf
    # https://money.udn.com/money/story/5599/8665324
    heading,font = {
        'jp':('携帯品・別送品申告書',JA),
        'en':('CUSTOMS DECLARATION',FONT),
        'zh':('携带品和另寄物品申报单',ZH),
        'ko':('여행자 휴대품 신고서',KO),
    }[lang]
    im,d = card(180,119,'#F4E3A8')
    ink,rule = '#51472F','#AB986B'
    d.ellipse((8,6,20,18),outline=ink,width=2)
    d.polygon(((10,11),(17,9),(15,15)),ink)
    label(d,(24,4,109,13),'JAPAN CUSTOMS',8,ink)
    label(d,(115,4,174,13),'C-5360',8,ink)
    label(d,(9,17,171,32),heading,14,ink,font)
    d.rectangle((8,37,171,118),outline=rule)
    for i,h in enumerate((42,45,49)):
        for j in range(6):
            x = 12+j*26
            d.line((x,h,x+15+(j*i+3)%9,h),'#8D7D54')
    for i,y in enumerate((53,64,74,91,104)):
        d.line((8,y,171,y),rule)
        d.line((12,y+5,24+i%3*2,y+5),ink,2)
    d.line((34,53,34,118),rule)
    d.line((93,53,93,64),rule)
    for i in range(3):
        for x in range(48,165,9):
            y = (64,91,104)[i]
            d.line((x,y-3,x,y),rule)
    return im


def _example():
    # A laminated writing guide with small examples, side notes and coloured
    # headers. No entries or personal data are taken from the photograph.
    im,d = card(390,234,'#F3EACF')
    d.rounded_rectangle((3,3,386,230),4,outline='#BDB28C')
    d.rounded_rectangle((44,8,342,28),3,outline='#4A8E77',width=2)
    label(d,(47,10,339,26),'EXAMPLE    /    CUSTOMS DECLARATION',12,'#39725E')
    for j in (0,1):
        left = 16+183*j
        tone = ('#447E76','#AD5547')[j]
        d.rounded_rectangle((left,34,left+171,219),4,outline=tone)
        x = left+8 if not j else left+96
        d.rectangle((x,40,x+68,210),'#F0DB8D',outline='#AE9C68')
        label(d,(x+2,42,x+66,53),'SAMPLE',9,DARK)
        for k in range(14):
            y = 55+k*11
            d.line((x+2,y,x+66,y),'#AB9966')
            d.line((x+4,y+5,x+29+k%5,y+5),'#7D714D',2)
            if k<7:
                for a in range(x+34,x+66,8):
                    d.line((a,y,a,y+4),'#B9A260')
            else:
                for a in (x+44,x+57):
                    d.rectangle((a,y+3,a+4,y+7),outline='#8A7953')
        other = left+84 if not j else left+7
        for k in range(4):
            y = 40+k*43
            d.rounded_rectangle((other,y,other+80,y+38),3,outline=tone)
            d.line((other+5,y+6,other+52,y+6),tone,2)
            for m in range(5):
                for i in range(3):
                    a = other+5+i*24
                    d.line((a,y+12+m*5,a+11+(k+i+m)%10,y+12+m*5),'#807556',2)
            a = x+51 if not j else x+15
            d.ellipse((a-8,y+14,a+8,y+21),outline=RED,width=2)
            d.line((a+(8 if not j else -8),y+17,other+(0 if not j else 80),y+17),RED)
    return im


def signs():
    data = {
        'lcd_claim':_claim(), 'lcd_belt':_belt(),
        'film_cart':_cart_line(), 'film_wrap':_strip(),
        'way_info':_info(), 'way_toilets':_facility('toilets'),
        'panel_wifi':_facility('wifi'), 'panel_directory':_directory(),
        'panel_exit':_exit('exit'), 'panel_notice':_notice(),
        'panel_welcome':_welcome(), 'print_photo':_photo(),
        'way_1_4':_group(True), 'way_5_8':_group(False),
        'way_customs':_direction('customs'),
        'lit_green':_marker(False), 'lit_red':_marker(True),
        'print_food':_poster('food'), 'print_fruit':_poster('fruit'),
        'print_form':_form('jp'), 'print_example':_example(),
    }
    data.update(_cart_plates())
    im,d = card(74,38,'#151F27')
    label(d,(4,4,39,34),'1F',30,MINT,DIGITS)
    symbol(im,42,6,25,'up',MINT,'#151F27')
    data['lcd_lift'] = im
    im,d = card(78,78,'#264F73')
    _wc(d,9,0,2,WHITE)
    data['film_wheel'] = im
    im,d = card(192,42,'#EDB72C')
    for x in range(6,192,10):
        for y in range(6,42,10):
            d.ellipse((x-2,y-2,x+3,y+3),'#BE8920')
            d.ellipse((x-3,y-3,x+2,y+2),'#FFDB5F')
    data['film_lift_stop'] = im
    data['way_lift'] = _lift_guide()
    for key,turn in (('n','left'), ('s','right')):
        im,d = card(222,58)
        symbol(im,4,5,48,turn,MINT,INK)
        symbol(im,57,5,48,'lift',MINT,INK)
        label(d,(110,3,217,28),'エレベーター',17,MINT,JA)
        label(d,(110,32,217,55),'Elevator',18,MINT)
        data['way_lift_'+key] = im
    for key in ('left','right','ahead'):
        data['way_lift_'+key] = _lift_guide('up' if key=='ahead' else key)
    for n in EXAMPLES:
        data['lcd_belt_'+str(n)] = _belt(n)
    for side in ('north','south'):
        data['way_'+side] = _direction(side)
        data['panel_directory_'+side] = _directory(side)
        data['panel_'+side] = _exit(side)
    for side in ('left','right'):
        data['way_'+side] = _exit(side)
    for n in range(1,9):
        data['panel_'+str(n)] = tile(144,144,str(n),182,LEMON,'#131215',DIGITS,9)
    for n in range(10):
        data['panel_digit'+str(n)] = tile(32,48,str(n),48,WHITE,'#424B53',DIGITS,2)
    for key in ('ad','bc','paper'):
        data['way_'+key] = _customs(key)
    for key in ('bc','routes','kiosk','declare'):
        data['lcd_'+key] = _tablet(key)
    for index,col in enumerate(('#BA3E52','#27669A','#358579')):
        for prefix,bg,fg in (('panel_',WHITE,col),('way_',INK,MINT)):
            im,d = card(86,86,bg)
            _wc(d,13,6,index,fg)
            data[prefix+'wc'+str(index)] = im
    for kind in ('animal','plant'):
        for prefix in ('way_','panel_'):
            data[prefix+kind] = _quarantine(kind=='plant',prefix=='way_')
    for key,t,f in (('jp','日本語',JA),('zh','中文',ZH),('en','ENGLISH',FONT),('ko','한국어',KO)):
        data['panel_lang_'+key] = tile(82,36,t,22,DARK,'#F3EEDF',f)
        if key!='jp':
            data['print_form_'+key] = _form(key)
    im,d = card(91,67,WHITE)
    d.rectangle((0,1,90,20),BLUE)
    label(d,(1,1,90,20),'Information',13)
    for y in (27,36,45):
        d.line((6,y,81-y%11,y),'#99BFCB',3)
    d.rectangle((2,55,89,66),'#65929B')
    data['print_leaflet'] = im
    im,d = card(54,91,'#EAEFEE')
    label(d,(0,3,53,26),'GATE',15,DARK)
    for i,k in enumerate(('a','d')):
        y = 29+i*31
        d.rectangle((0,y,53,y+30),ROUTES[k])
        label(d,(2,y+2,51,y+28),k,27)
    data['lcd_lane'] = im
    im,d = card(90,116,'#E5E8E5')
    for x in (6,48):
        d.rounded_rectangle((x,5,x+35,46),3,BLUE)
        d.line(((x+5,33),(x+18,18),(x+30,33)),WHITE,6,joint='curve')
    d.rectangle((6,54,83,110),BLUE)
    label(d,(8,57,80,107),'STOP',22)
    data['film_gate'] = im
    return {'reclaim_'+key:im for key,im in data.items()}
