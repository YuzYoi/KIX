"""4F counter artwork and archival flight displays. No live connection."""
from functools import lru_cache
from pathlib import Path
from math import cos, pi, sin
from PIL import Image, ImageDraw, ImageFont

ROOT = Path('/System/Library/Fonts')
JAPAN = next(ROOT.glob('*角* W6.ttc'))
LATIN = ROOT / 'Supplemental/Arial Bold.ttf'
REGULAR = ROOT / 'Supplemental/Arial.ttf'
NAVY = '#131F37'
PAPER = '#F4F5F0'
GOLD = '#F8D765'
ICE = '#78CFF0'


@lru_cache(maxsize=32)
def face(path, size):
    return ImageFont.truetype(str(path), size)


def label(d, x, y, text, size, fill=PAPER, font=LATIN, anchor='mm'):
    d.text((x, y), text, fill, font=face(font, size), anchor=anchor)


def symbol(im,x,y,r,icon,color):
    # Supersample the thin stems and diagonals, keeping the packed atlas size.
    scale=4
    side=2*r+4
    mask=Image.new('L',(side*scale,side*scale))
    c=(r+2)*scale
    pictogram(ImageDraw.Draw(mask),c,c,r*scale,icon,255)
    mask=mask.resize((side,side),Image.Resampling.LANCZOS)
    im.paste(color,(x-r-2,y-r-2,x+r+2,y+r+2),mask)


def beacon():
    # Keep the indigo ground and aircraft roundel of nkh_6. Its old entrance
    # number is not a floor label on the consolidated T1 security entrance.
    ink='#36355E'
    im=Image.new('RGB',(184,548),ink)
    d=ImageDraw.Draw(im)
    d.ellipse((26,29,158,161),'#EAECE7')
    symbol(im,92,94,46,'plane',ink)
    label(d,92,212,'国際線',36,PAPER,JAPAN)
    label(d,92,259,'出発',36,PAPER,JAPAN)
    label(d,92,319,'International',23)
    label(d,92,349,'Departures',23)
    d.line((32,391,152,391),'#9B9AB0',2)
    symbol(im,92,457,48,'arrow',PAPER)
    return im


def gradient(w,h,a,b):
    """Vertical colour ramp for the backlit artwork."""
    im=Image.new('RGB',(w,h))
    d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/(h-1)
        col=tuple(round(u*(1-t)+v*t) for u,v in zip(bytes.fromhex(a),bytes.fromhex(b)))
        d.line((0,y,w-1,y),col)
    return im,d


def pictogram(d,x,y,r,icon,color):
    """Vector symbols drawn in local sign units (avoids fallback emoji)."""
    pen=max(2,int(.115*r))
    if icon=='plane':
        poly=((-1,.34),(-1,.04),(-.13,-.35),(-.096,-.87),(0,-1),
              (.096,-.87),(.13,-.35),(1,.04),(1,.34),(.13,.122),
              (.099,.624),(.46,.822),(.46,1),(0,.909),(-.46,1),
              (-.46,.822),(-.099,.624),(-.13,.122))
        d.polygon([(x+r*u,y+r*v) for u,v in poly],color)
    elif icon=='bag':
        d.rounded_rectangle((x-.31*r,y-.87*r,x+.31*r,y-.37*r),.087*r,outline=color,width=pen)
        d.rounded_rectangle((x-.82*r,y-.58*r,x+.82*r,y+.73*r),.163*r,outline=color,width=pen)
        for j in (-1,1):
            d.line((x+j*.389*r,y-.52*r,x+j*.389*r,y+.93*r),color,pen)
    elif icon=='arrow':
        d.line((x,y+.79*r,x,y-.72*r),color,2*pen)
        d.line((x-.56*r,y-.174*r,x,y-.76*r,x+.56*r,y-.174*r),color,2*pen)


def timetable(later):
    import flightboards
    return flightboards.departure(later)


def island_board(letter):
    # One small end-cap LCD per island. The ledger is the same snapshot as
    # the large FIDS. The projected location and display layout are inferred.
    from flightboards import DATA, DEPS, DAY, put, BOOK
    rows=[r for r in DEPS if r['counter']==letter]
    if len(rows)>4:
        raise ValueError(f'4F {letter} flight list no longer fits the end display')
    im=Image.new('RGB',(544,306),'#15202B')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,543,55),'#193251')
    d.rectangle((0,0,56,55),'#D8DDD9')
    label(d,28,27,letter,39,'#26374A')
    put(d,74,27,88,'国際線',24,PAPER,JAPAN)
    put(d,162,28,200,'Departures',23,PAPER)
    put(d,377,28,153,DATA['asOf']+'  JST',22,'#BADEEB',align='right')
    for i,r in enumerate(rows):
        y=56+i*53
        if i%2==0:d.rectangle((0,y,543,y+52),'#1D2C3C')
        d.line((0,y+52,543,y+52),'#3A4954')
        code=r['flight']
        ja,en,_=DATA['airports'][r['airport']]
        put(d,13,y+26,80,r['scheduled'],24)
        put(d,105,y+17,146,code,22,'#F7D980')
        put(d,105,y+39,146,DATA['carriers'][code[:2]],15,'#B8CBDA')
        put(d,269,y+15,197,ja,19,PAPER,BOOK)
        put(d,269,y+38,197,en,16,'#BECDDC')
        put(d,475,y+26,55,r['airport'],20,'#ABC5D9',align='right')
    d.line((0,270,543,270),'#3B5166')
    put(d,13,288,290,'出発予定   /   Scheduled',16,'#B7C9D4',BOOK)
    put(d,287,288,244,DAY,16,'#B7C9D4',align='right')
    return im


def number(text):
    # Split slide-in inserts keep all 224 IDs crisp with only 36 atlas tiles.
    # One type size for letters and decimals. Align the actual baseline, not
    # each glyph's bounding box (the overshoot in 0/8 is intentional).
    w=119 if text.isalpha() else 204
    # Keep a common baseline and a narrow optical margin on either side.
    im=Image.new('RGB',(w+20,200),'#10151C')
    d=ImageDraw.Draw(im)
    label(d,(w+20)/2,162,text,174,'#F8F9F5',LATIN,'ms')
    return im.resize((round(w*.64),128),Image.Resampling.LANCZOS)


def strip(title,subtitle):
    # Proportional header shared by the two- and three-machine rows.
    im=Image.new('RGB',(700,128),'#EBEDEB')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,127,127),'#253957')
    symbol(im,64,63,37,'bag' if '手荷物' in title else 'plane',PAPER)
    label(d,157,42,title,46,NAVY,JAPAN,'lm')
    label(d,159,94,subtitle,30,'#283D58',LATIN,'lm')
    return im


def exchange():
    # Recessed currency advert in the right-hand end wall, nkh_6. The title,
    # symbol grid and chart are print, not a live rates feed. The dot map,
    # individual flags and original artwork are a visual reconstruction.
    im=Image.new('RGB',(704,336),'#E2E5E1')
    d=ImageDraw.Draw(im)
    ink='#202933'
    label(d,17,54,'外貨両替',93,ink,JAPAN,'lm')
    label(d,20,126,'CURRENCY EXCHANGE',32,ink,LATIN,'lm')
    # Currency codes from KIX Currency Exchange's currency.html. Draw each
    # little mark at 4x so a fine stripe does not disappear at atlas scale.
    white,red,blue,gold,green='#F0EFE9','#B63742','#213D70','#DBB752','#236957'
    flags=(('USD',(red,white)*6+(red,)),('EUR',(blue,)),('KRW',(white,)),
           ('CNY',(red,)),('THB',(red,white,blue,blue,white,red)),('IDR',(red,white)),
           ('MYR',(red,white)*7),('SGD',(red,white)),('PHP',(blue,red)),
           ('CAD',(red,white,white,red)),('MXN',(green,white,red)),('VND',(red,)))
    for i,(code,cols) in enumerate(flags):
        x,y=432+(i%4)*67,18+(i//4)*47
        patch=Image.new('RGB',(108,72))
        q=ImageDraw.Draw(patch)
        def star(u,v,r,fill=gold,tips=5):
            points=[]
            for j in range(2*tips):
                theta=pi*j/tips
                radius=r*(.39 if j%2 else 1.)
                points.append((u+radius*sin(theta),v-radius*cos(theta)))
            q.polygon(points,fill)
        for j,color in enumerate(cols):
            if code in ('CAD','MXN'):
                q.rectangle((j*108//len(cols),0,(j+1)*108//len(cols)-1,71),color)
            else:
                q.rectangle((0,j*72//len(cols),107,(j+1)*72//len(cols)-1),color)
        if code=='USD':
            q.rectangle((0,0,44,38),blue)
            for r in range(9):
                for c in range(6-r%2):star(4+7*c+3.5*(r%2),3+4*r,1.7,white)
        elif code=='EUR':
            for j in range(12):star(54+24*cos(j*pi/6),36+24*sin(j*pi/6),3.8)
        elif code=='KRW':
            q.ellipse((36,18,72,54),red)
            q.pieslice((36,18,72,54),34,214,blue)
            q.ellipse((37,22,55,40),red)
            q.ellipse((53,32,71,50),blue)
            for u,v,s,gaps in ((23,16,1,()),(85,16,-1,(0,2)),(23,56,-1,(1,)),(85,56,1,(0,1,2))):
                for j in range(3):
                    cx,cy=u+(j-1)*4,v+s*(j-1)*2.67
                    q.line((cx-5,cy+s*7.5,cx+5,cy-s*7.5),ink,3)
                    if j in gaps:q.rectangle((cx-1.5,cy-1.5,cx+1.5,cy+1.5),white)
        elif code=='CNY':
            star(18,18,11)
            for u,v in ((36,7),(44,14),(44,25),(36,32)):star(u,v,4)
        elif code=='MYR':
            q.rectangle((0,0,54,40),blue)
            q.ellipse((6,5,36,35),gold)
            q.ellipse((12,5,42,35),blue)
            star(33,20,12,tips=14)
        elif code=='SGD':
            q.ellipse((7,3,37,33),white)
            q.ellipse((14,3,44,33),red)
            for j in range(5):star(31+9*sin(2*pi*j/5),18-9*cos(2*pi*j/5),3.3,white)
        elif code=='PHP':
            q.polygon(((0,0),(55,36),(0,72)),white)
            for u,v in ((6,9),(6,63),(44,36)):star(u,v,4)
            star(20,36,13,tips=8)
            q.ellipse((13,29,27,43),gold)
        elif code=='CAD':
            q.polygon(((54,10),(62,25),(66,20),(64,32),(76,29),(72,40),(78,41),
                       (63,50),(65,54),(55,52),(55,63),(53,63),(53,52),(43,54),
                       (45,50),(30,41),(36,40),(32,29),(44,32),(42,20),(46,25)),red)
        elif code=='MXN':
            q.arc((41,24,67,50),10,170,green,3)
            q.polygon(((47,31),(59,24),(65,41),(53,38),(49,44)),fill='#8B6E3A')
        elif code=='VND':star(54,36,22)
        d.rectangle((x-1,y-1,x+27,y+18),'#A3ACA9')
        im.paste(patch.resize((27,18),Image.Resampling.LANCZOS),(x,y))
        label(d,x+13,y+31,code,13,ink)
    d.rectangle((0,165,703,335),'#1D2C43')
    mask=Image.new('1',im.size)
    draw=ImageDraw.Draw(mask)
    for points in (
        ((48,204),(76,189),(149,185),(197,203),(181,222),(154,228),(139,246),(156,251),(131,252),(115,235),(88,226),(85,206)),
        ((172,184),(223,178),(238,189),(201,203)),
        ((151,249),(190,250),(224,267),(199,288),(186,310),(171,320),(168,292),(158,284)),
        ((274,237),(302,216),(344,224),(354,240),(383,249),(349,290),(327,303),(309,271),(289,269)),
        ((264,214),(314,191),(340,197),(392,184),(450,180),(554,193),(519,210),(481,209),(482,228),(449,240),(450,262),(429,242),(410,256),(388,230),(371,245),(344,215),(327,221),(303,210)),
        ((498,258),(527,247),(549,267),(546,286),(514,279),(481,282),(482,266)),
        ((451,268),(474,268),(481,277),(460,274)),
        ((499,224),(509,217),(518,210),(514,222)),
    ):
        draw.polygon(points,1)
    for y in range(180,330,5):
        for x in range(31,561,5):
            if mask.getpixel((x,y)):
                d.ellipse((x,y,x+2,y+2),'#B56958')
    for x,y in ((107,217),(303,207),(341,217),(446,231),(462,260),(525,277)):
        d.line((x,y,(x+506)//2,182,506,221),'#9B6553')
        d.ellipse((x-3,y-3,x+3,y+3),'#DA8F65')
    d.ellipse((499,214,513,228),'#F1C170')
    d.rectangle((554,286,689,320),outline='#A8A99D',width=2)
    label(d,622,303,'KIX   /   T1',17,'#D1D5CF')
    return im


def webbing():
    # One 853 × 52 mm run of the retractable tape as seen at E18/19 and G10–14.
    # The print runs along the tape itself, including its slight sag.
    from counter_screens import kix, fit
    base='#16151B'
    ink='#C9C6C0'
    im=Image.new('RGB',(1706,104),base)
    d=ImageDraw.Draw(im)
    label(d,499,54,'Shaping a New Journey',22,'#B8B2AB',REGULAR,'rm')
    master=kix(base)
    if master.width/master.height>3:
        fit(im,master.crop((0,0,round(master.width*.26),master.height)),(518,21,570,83))
    # Track the upper-case letters. Each line repeats in its own facing direction.
    font=face(LATIN,56)
    x=576
    for ch in 'KANSAI AIRPORTS':
        d.text((x,52),ch,ink,font=font,anchor='lm')
        x+=font.getlength(ch)+4
    return im.resize((656,40),Image.Resampling.LANCZOS)


def signs():
    import counter_screens, counter_machines
    data=counter_screens.graphics()
    data.update(counter_machines.blue_graphics())
    data['web']=webbing()
    data.update(flights_a=timetable(0),flights_b=timetable(1),
                kiosk=counter_machines.kiosk(),currency=exchange(),air=beacon(),
                bagui=counter_machines.bagui(),baggage=strip('自動手荷物預け機','Self baggage drop'))
    for ch in 'ABCDEFGH':
        data['num'+ch]=number(ch)
        data['lcd_'+ch]=island_board(ch)
    for i in range(1,29):
        data['num%02d'%i]=number(str(i))

    # Kept dark under the canopy; four short white guides mark the scan area.
    im,d=gradient(224,172,'192A34','0C1A24')
    for x,j in ((11,1),(212,-1)):
        for y,k in ((11,1),(160,-1)):
            d.line((x+j*25,y,x,y,x,y+k*19),'#6B888F',3)
    d.rounded_rectangle((62,24,162,94),6,outline='#81989A',width=3)
    d.line((112,24,112,94),'#81989A',3)
    d.ellipse((80,39,94,53),outline='#81989A',width=2)
    d.arc((74,56,100,78),180,360,'#81989A',2)
    for y in (41,53,65): d.line((125,y,150,y),'#81989A',2)
    label(d,112,113,'パスポート',16,'#B3B9BB',JAPAN)
    label(d,112,135,'Passport',16,'#A0B4B6')
    data['scan']=im
    # Interchangeable laminated queue cards, mounted on the approach side.
    for key,title,ja,color in (('lane','Economy','エコノミー','#203D62'),
                               ('fast','Priority','優先','#65364C')):
        im=Image.new('RGB',(248,312),'#E2E5DD')
        d=ImageDraw.Draw(im)
        d.rectangle((0,0,247,135),color)
        label(d,124,50,title,42)
        label(d,124,100,ja,30,PAPER,JAPAN)
        label(d,124,166,'チェックイン',24,NAVY,JAPAN)
        label(d,124,198,'Check-in',23,NAVY)
        symbol(im,52,259,32,'arrow',NAVY)
        label(d,154,241,'入口',28,NAVY,JAPAN)
        label(d,154,274,'Entrance',19,NAVY,REGULAR)
        data[key]=im
    # The small electronic scale and the passenger TV use separate glazing.
    im,d=gradient(260,140,'182627','081B1F')
    label(d,14,23,'手荷物重量',18,'#BDD3CD',JAPAN,'lm')
    d.line((14,44,246,44),'#415258')
    label(d,157,87,'0.0',75,'#9BE6C1',LATIN,'rm')
    label(d,204,96,'kg',31,'#D7E2DF')
    data['kg']=im
    im=Image.new('RGB',(232,158),'#DEE0D9')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,232,38),'#264664')
    label(d,116,20,'手荷物   Baggage',18,PAPER,JAPAN)
    # A neutral luggage-tag illustration. Do not imply an unverified
    # baggage restriction with an arbitrary crossed-out item.
    symbol(im,62,87,33,'bag','#285073')
    d.polygon(((110,86),(133,61),(198,61),(198,111),(133,111)),fill='#365470')
    d.ellipse((126,82,134,90),fill=PAPER)
    for x,w in ((148,3),(155,2),(160,5),(169,2),(175,4),(183,2)):
        d.line((x,72,x,100),PAPER,w)
    label(d,116,139,'Baggage information',13,'#233D51')
    data['notice']=im
    im=Image.new('RGB',(96,594),'#142536')
    d=ImageDraw.Draw(im)
    symbol(im,48,58,38,'arrow','#80D1CE')
    for i in range(3):
        symbol(im,48,185+i*102,31,'plane' if i==1 else 'bag','#92C4C7')
    symbol(im,48,529,37,'arrow','#80D1CE')
    data['arrow']=im
    im=Image.new('RGB',(336,99),'#244A61')
    d=ImageDraw.Draw(im)
    pictogram(d,42,50,29,'plane',ICE)
    label(d,89,32,'関西国際空港',24,PAPER,JAPAN,'lm')
    label(d,89,69,'Kansai International Airport',16,PAPER,LATIN,'lm')
    data['cart']=im
    return {'dep_'+k:im for k,im in data.items()}
