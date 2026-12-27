"""KIX 4F desk monitors, side directories and common-use terminals.

Reconstruction from airline artwork and terminal photographs. The same
carrier may use a different lockup on a tablet, tower and desk monitor.
The displays have their own backgrounds, proportions and reading direction.

Site references (flights and destinations come from the local ledger):
F15 https://ameblo.jp/ryocolatesundae/entry-12874496930.html
E18–19 https://ameblo.jp/m-tockychan/entry-12951390698.html
E tower https://kennethqi.hatenablog.com/entry/2025/03/15/034019
G10–14 https://note.com/poyopoyon2/n/nc7e19f012b54
CZ desks https://hitoritabionly.livedoor.blog/archives/58234020.html
D tower, SBD and check-in https://kamitora.blog.jp/archives/39386780.html
Common-use machines https://ameblo.jp/takatoro/entry-12882546980.html
JAL counter https://joecoolhawaii.blog.jp/archives/1082685006.html
"""
from functools import lru_cache
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
from carrier_marks import mark
import flightboards as fb

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
try:
    import counters
finally:
    sys.path.pop(0)

FONTS=Path('/System/Library/Fonts')
JP=next(FONTS.glob('*角* W6.ttc'))
JP_BOOK=next(FONTS.glob('*角* W3.ttc'))
CN=FONTS/'Hiragino Sans GB.ttc'
KR=FONTS/'AppleSDGothicNeo.ttc'
BOLD=FONTS/'Supplemental/Arial Bold.ttf'
BOOK=FONTS/'Supplemental/Arial.ttf'
ITALIC=FONTS/'Supplemental/Arial Bold Italic.ttf'
BLACK=FONTS/'Supplemental/Arial Black.ttf'
SERIF=FONTS/'Supplemental/Times New Roman.ttf'
WHITE='#FAFBFD'
DARK='#101824'
OFF='#06090F'
RESAMPLE=Image.Resampling.LANCZOS


@lru_cache(maxsize=128)
def font(path,size):
    return ImageFont.truetype(str(path),size)


def text(im,xy,value,size,color=WHITE,face=BOLD,width=None,align='center'):
    """Position using actual ink bounds, including CJK and italic overhangs."""
    x,y=xy
    f=font(face,size)
    a,b,c,d=f.getbbox(value)
    if width and c-a>width:
        f=font(face,max(9,int(size*width/(c-a))))
        a,b,c,d=f.getbbox(value)
    x-=a+(c-a)*{'left':0,'center':.5,'right':1}[align]
    ImageDraw.Draw(im).text((round(x),round(y-(b+d)/2)),value,color,font=f)


def blend(size,top,bottom):
    im=Image.new('RGB',(1,2),top)
    im.putpixel((0,1),Image.new('RGB',(1,1),bottom).getpixel((0,0)))
    return im.resize(size,Image.Resampling.BILINEAR)


def fit(dst,im,rect):
    x,y,r,b=rect
    im=ImageOps.contain(im,(r-x,b-y),RESAMPLE)
    dst.paste(im,(x+(r-x-im.width)//2,y+(b-y-im.height)//2))


# Dedicated display artwork. No tail logos, fuselage titles or airline
# URLs are substituted for a ground-service identity.
logo=mark


def brand(code,width=900,height=495):
    bg={'VJ':'#CB1025','ZE':'#DC2017','TR':'#FFE900','LJ':'#BED600',
        'TW':'#C82F26','CX':'#005D63','WE':'#001EE6'}.get(code,WHITE)
    im=Image.new('RGB',(width,height),bg)
    art=logo(code,bg,code in ('TW','ZE','CX','VJ','WE'))
    margin=round(width*({'TW':.145,'ZE':.135,'JL':.158,'BX':.130}.get(code,.078)))
    fit(im,art,(margin,round(.12*height),width-margin,round(.88*height)))
    return im


@lru_cache(maxsize=12)
def kix(background=WHITE,white=False):
    """Same wordmark master as AppIcon. Optional vector renderer is offline."""
    path=fb.SOURCE.parent/'AppIcon.icon'/'Assets'/'KIX.svg'
    ink='#FFFFFF' if white else '#07185C'
    try:
        import fitz
    except ImportError:
        fitz=None
    if fitz and path.is_file():
        data=path.read_text()
        i=data.index('</style>')+8
        data=data[:i]+f'<rect width="300" height="94" fill="{background}"/>'+data[i:]
        data=data.replace('id="g27"\n     fill="#07185c"',f'id="g27" fill="{ink}"')
        with fitz.open('svg',data.encode('utf-8')) as doc:
            pix=doc[0].get_pixmap(matrix=fitz.Matrix(4,4),alpha=False)
            return Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
    # A clean checkout may lack the locally supplied airport identity.
    im=Image.new('RGB',(816,365),background)
    text(im,(408,178),'KIX',430,ink,BOLD,788)
    return im


@lru_cache(maxsize=12)
def kix_lockup(background=WHITE,white=False):
    im=Image.new('RGB',(1910,380),background)
    fit(im,kix(background,white),(0,0,1200,380))
    for i,line in enumerate(('Kansai','International','Airport')):
        text(im,(1252,75+114*i),line,102,WHITE if white else '#091A51',BOLD,648,'left')
    return im


def _record(code):
    live=[r for r in fb.DEPS if r['flight'].startswith(code) and r['status'] not in ('closed','final')]
    if len(live)!=1:raise ValueError((code,'Pick one documented departure',live))
    return live[0],fb.DATA['airports'][live[0]['airport']]


def _cx(kind):
    # E18 and E19: white upper field and separate full-width class colours.
    bg,en,labels,note={
        'first':('#892361','First','頭等   ファーストクラス','Diamond     |     Emerald'),
        'business':('#103FB0','Business','商務   ビジネスクラス','Diamond    |    Gold    |    Silver    |    Sapphire'),
        'assist':('#008485','Assistance','特別協助   お手伝いの必要な方',''),
        'economy':('#007779','Economy','經濟   エコノミークラス','')
    }[kind]
    im=Image.new('RGB',(900,495),bg)
    im.paste(WHITE,(0,0,900,154))
    fit(im,logo('CX',WHITE),(176,12,724,136))
    text(im,(450,264),en,83,WHITE,BOOK)
    text(im,(450,346),labels,48,WHITE,JP_BOOK,795)
    if note:text(im,(450,450),note,24,WHITE,BOOK,801)
    return im


def _star_band(im,top,width,gold=False):
    """Reverse wordmark and faceted star. Width includes optional status."""
    bg='#101117'
    im.paste(bg,(0,top,*im.size))
    x=(im.width-width)//2
    h=im.height-top
    main=round(width*.721) if gold else width
    # The small symbol on the LCD has about 1.1 times the cap height.
    # The spacing is deliberately tighter than on the website masthead.
    w=round(main*.872)
    fit(im,mark('alliance',bg),(x,top,x+w,im.height))
    size=round(main*.095)
    fit(im,mark('star',bg),(x+main-size,top,x+main,im.height))
    if gold:
        bar=x+main+round(.027*width)
        center=top+h//2
        im.paste('#C8B798',(bar,top+5,bar+2,im.height-5))
        text(im,((bar+x+width)//2+5,center),'GOLD',round(.08*width),
             '#EACBA3',BOOK,x+width-bar-19)


def _nh(kind):
    # Single white mark, single line of status and a separate black strip.
    # KIX A15–17, 2021. The B20 photo corroborates the later business layout.
    # https://www.itmedia.co.jp/business/articles/2110/08/news053.html
    # https://4travel.jp/travelogue/11975629
    # D allocation is inferred. B21 shows the cursive Diamond emblem on pink.
    color,title={
        'diamond':('#B42C69',None),
        'business':('#073395','BUSINESS CLASS'),
        '':('#00AD61','ECONOMY CLASS')
    }[kind]
    im=Image.new('RGB',(900,495),WHITE)
    fit(im,logo('NH',WHITE),(176,0,724,248))
    im.paste(color,(0,248,900,416))
    if kind=='diamond':
        fit(im,mark('diamond',color),(313,248,587,416))
    else:
        text(im,(450,331),title,82 if kind else 85,WHITE,FONTS/'Supplemental/DIN Alternate Bold.ttf',666)
    _star_band(im,416,850 if kind=='business' else 614,kind=='business')
    return im


def _ana_directory(self_service):
    # D1 and D15 point to different services; do not duplicate the card.
    # https://ameblo.jp/odagoro/entry-12882730098.html
    # https://ameblo.jp/cocion/entry-12892128916.html
    im=Image.new('RGB',(720,368),WHITE)
    if not self_service:
        fit(im,logo('NH',WHITE),(129,0,591,320))
        _star_band(im,333,266)
        return im
    fit(im,logo('NH',WHITE),(141,0,579,190))
    im.paste('#00A461',(0,190,357,320))
    im.paste('#0073BB',(358,190,720,320))
    for y,line in ((227,'ECONOMY'),(285,'CLASS')):
        text(im,(178,y),line,43,WHITE,BOLD,264)
    # Traveller reaching for a bag at the belt, read at display size.
    d=ImageDraw.Draw(im)
    d.ellipse((402,200,424,222),WHITE)
    d.line([(387,300),(391,266),(403,237),(430,258),(440,244)],WHITE,11,'curve')
    d.line([(394,254),(405,273),(420,301)],WHITE,10)
    d.rounded_rectangle((442,242,478,287),6,outline=WHITE,width=5)
    d.rectangle((453,234,467,243),outline=WHITE,width=3)
    d.line((430,295,489,295),WHITE,5)
    for i,line in enumerate(('SELF','BAGGAGE','DROP')):
        text(im,(510,215+i*40),line,34,WHITE,BOLD,196,'left')
    _star_band(im,320,358)
    return im


def _ca_route():
    # F20 and F21, 2024-12-31. Copy the layout, never the old flight row.
    # https://4travel.jp/travelogue/11949961#photo_84621500
    row,(ja,en,_)=_record('CA')
    im=Image.new('RGB',(900,495),WHITE)
    fit(im,logo('CA',WHITE),(258,6,642,143))
    im.paste(blend((900,292),'#C82347','#B41336'),(0,139))
    text(im,(450,230),row['flight'],130,WHITE,FONTS/'HelveticaNeue.ttc',422)
    d=ImageDraw.Draw(im)
    for x in range(35,866):
        fade=min(1,min(x-35,865-x)/160)
        d.line((x,311,x,312),tuple(round(c+(236-c)*fade) for c in (188,26,62)))
    city=ja.partition('（')[0]
    text(im,(450,370),f'{city}/{en.upper()}',67,WHITE,JP,755)
    _star_band(im,431,446)
    return im


def _jl(kind):
    # KIX F25/26 use the JGC-only panel. The card row at F19 was
    # photographed with a third CRYSTAL card. Keep the two layouts apart.
    # https://note.com/nana_vie/n/ned67732da124
    # https://ameblo.jp/hashimail0924/entry-12833066795.html (type detail)
    if kind!='club':return brand('JL')
    night='#13141A'
    gold='#D5B778'
    im=Image.new('RGB',(900,495),night)
    # Separate ink colours from the registered calligraphy. Both instances
    # share the same outline, with independent paper and display colours.
    mono=mark('JGC','#FFFFFF').convert('L')
    fit(im,ImageOps.colorize(mono,gold,night),(88,52,220,134))
    text(im,(524,98),'JAL GLOBAL CLUB',64,gold,BOLD,574)
    im.paste('#AB8E5B',(90,145,810,147))
    for x,message,fontfile in ((207,'日航全球俱乐部',CN),
                               (457,'日航全球俱樂部',JP),(700,'JAL 글로벌 클럽',KR)):
        text(im,(x,191),message,32,gold,fontfile,222)
    blue='#B1C9EA'
    im.paste(blue,(0,246,900,370))
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((147,266,284,351),radius=6,fill='#D29F56')
    fit(im,ImageOps.colorize(mono,'#553420','#D29F56'),(172,282,259,334))
    d.rounded_rectangle((299,265,442,352),radius=6,fill='#173E96')
    text(im,(370,294),'FLY ON',10,'#C8D9EF',SERIF,36)
    text(im,(370,310),'S A P P H I R E',18,'#CFD8EF',SERIF,119)
    fit(im,mark('oneworld',blue),(469,281,531,341))
    text(im,(621,308),'Priority',47,'#192750',BOOK,146)
    d.ellipse((709,302,748,317),'#182E6D')
    im.paste(WHITE,(0,370,900,495))
    fit(im,logo('JL-strip',WHITE),(114,403,700,458))
    fit(im,mark('oneworld',WHITE),(741,414,782,455))
    return im


def _cz(kind):
    row,(ja,en,zh)=_record('CZ')
    premium=kind=='business'
    im=Image.new('RGB',(900,495),WHITE)
    fit(im,logo('CZ',WHITE),(182,7,718,119))
    im.paste('#B31638' if premium else '#0167A7',(0,127,900,420))
    im.paste(WHITE,(379,149,382,398))
    text(im,(190,212),row['flight'],63)
    text(im,(190,293),zh,58,WHITE,CN)
    text(im,(190,365),en,35,WHITE,BOOK,350)
    titles={'business':('Business Class','ビジネスクラス','公务舱'),
            '':('Economy Class','エコノミークラス','经济舱')}[kind]
    for i,(name,face) in enumerate(zip(titles,(BOLD,JP,CN))):
        text(im,(640,197+i*78),name,52,WHITE,face,478)
    text(im,(450,458),'中国南方航空   •   CHINA SOUTHERN AIRLINES',27,'#16538C',CN,850)
    return im


def _ho(kind):
    row,(ja,en,zh)=_record('HO')
    purple='#542956'
    im=blend((900,495),purple,'#713767')
    d=ImageDraw.Draw(im)
    for i in range(11):
        d.arc((697-14*i,339-9*i,1210+8*i,927+14*i),176,287,'#946492',3)
    fit(im,logo('HO',purple,True),(43,26,337,102))
    if kind=='route':
        text(im,(68,200),row['flight'],72,align='left')
        text(im,(72,297),'飞往',58,WHITE,CN,270,'left')
        text(im,(72,388),'To',54,WHITE,BOOK,None,'left')
        if zh==ja:
            text(im,(442,240),zh,86,WHITE,CN,407,'left')
        else:
            text(im,(442,198),zh,70,WHITE,CN,407,'left')
            text(im,(442,294),ja,60,WHITE,JP,407,'left')
        text(im,(442,388),en+(', China' if row['airport']=='NKG' else ''),57,WHITE,BOLD,423,'left')
    elif kind=='business':
        text(im,(857,68),'Business Class',46,WHITE,BOLD,445,'right')
        im.paste(WHITE,(0,131,900,495))
        for i,(a,b) in enumerate((('Platinum','白金卡'),('Gold','金卡'),('Silver','银卡'))):
            text(im,(83,192+119*i),a,48,purple,BOLD,384,'left')
            text(im,(810,192+119*i),b,43,purple,CN,280,'right')
            if i<2:im.paste('#C8B5C9',(43,251+119*i,853,253+119*i))
    else:
        for i,(lang,face) in enumerate((('Economy Class',BOLD),('エコノミークラス',JP),('经济舱',CN))):
            text(im,(64,179+101*i),lang,67,WHITE,face,770,'left')
    return im


def _bx(kind):
    # B1–5, April 2026: https://note.com/kankoku_mania/n/naaa90c601fb0
    # Use the dated scheduled departure, never derive check-in opening times.
    row,(ja,en,_)=_record('BX')
    blue='#123579'
    if not kind:return brand('BX')
    im=Image.new('RGB',(900,495),WHITE)
    d=ImageDraw.Draw(im)
    if kind in ('notice','intl_notice'):
        # B2 and B3 use related but distinct layouts. The B2 Korean header is
        # legible; the smaller B3 copy is reconstructed for Japanese readers.
        # https://www.airbusan.com/content/common/service/baggage/restriction
        # Use a battery pictogram in both, without the promotional character.
        intl=kind=='intl_notice'
        im.paste(blue,(0,0,900,495))
        if intl:
            d.rounded_rectangle((76,12,824,194),16,WHITE)
            text(im,(450,67),'モバイルバッテリー',54,blue,JP,682)
            text(im,(450,143),'お預けの手荷物には入れられません',36,blue,JP,671)
            text(im,(392,266),'POWER BANKS',48,WHITE,BOLD,462,'left')
            text(im,(392,344),'Not permitted in',42,WHITE,BOOK,454,'left')
            text(im,(392,403),'checked baggage',42,WHITE,BOOK,454,'left')
        else:
            im.paste(WHITE,(0,0,900,207))
            text(im,(450,59),'보조 배터리',69,blue,KR,755)
            text(im,(450,151),'위탁 수하물 반입 금지',61,blue,KR,775)
            text(im,(588,307),'NO POWER BANKS',53,WHITE,BOLD,554)
            text(im,(588,384),'IN CHECKED BAGS',49,WHITE,BOLD,549)
        cx=205 if intl else 155
        d.rounded_rectangle((cx-53,262,cx+53,435),10,WHITE)
        d.rectangle((cx-25,241,cx+25,270),WHITE)
        d.polygon([(cx+25,283),(cx-36,357),(cx,357),(cx-16,413),
                   (cx+39,334),(cx+5,334)],blue)
        d.ellipse((cx-118,221,cx+118,457),outline='#F78254',width=16)
        d.line((cx-81,259,cx+81,420),'#F78254',17)
    elif kind not in ('bag','timetable'):
        raise ValueError(('Unknown B desk',kind))
    elif kind=='bag':
        im.paste(blue,(0,140,900,495))
        fit(im,logo('BX',WHITE),(162,21,744,115))
        text(im,(450,229),row['flight'],90)
        text(im,(450,353),'BAG DROP ONLY',80)
        text(im,(450,450),'수하물 위탁 전용',36,WHITE,KR)
    else:
        im.paste(blue,(0,0,900,128))
        text(im,(450,42),'에어부산   |   釜山航空',50,WHITE,KR)
        text(im,(450,96),'AIR BUSAN    /    DEPARTURES',33)
        im.paste('#E4EAF1',(0,146,900,227))
        for x,lab,val in ((148,'Flight',row['flight']),(452,'Destination',ja),(752,'Scheduled',row['scheduled'])):
            text(im,(x,186),lab,35,blue,BOOK)
            text(im,(x,281),val,52,blue,JP if x==452 else BOLD,286)
        text(im,(452,338),en,30,blue,BOOK)
        d.line((12,378,888,378),'#A6B6CF',3)
        fit(im,logo('BX',WHITE),(218,396,680,479))
    return im


def _exit(right):
    im=Image.new('RGB',(900,495),'#F5F8F8')
    d=ImageDraw.Draw(im)
    arrow=[(30,65),(301,65),(301,29),(370,99),(301,168),(301,131),(30,131)]
    if not right:arrow=[(400-x,y) for x,y in arrow]
    d.polygon(arrow,'#F4D518')
    for j,(line,face) in enumerate((('出口',JP),('EXIT',BOLD),('출구',KR))):
        text(im,(198,218+99*j),line,76,'#383C41',face)
    # A pictogram of the exit from the baggage enclosure, not a terminal exit.
    d.rectangle((427,95,845,345),fill='#94A9B4')
    d.rectangle((483,90,788,330),fill='#21394A')
    d.rectangle((528,120,743,188),fill='#F3DB10')
    text(im,(635,153),'EXIT',50,'#112637',BOLD)
    d.polygon([(448,330),(815,330),(882,445),(366,445)],'#C4D4DF')
    for x,y,c in ((571,282,'#91ACBD'),(681,307,'#D7E7EB')):
        d.ellipse((x-17,y-49,x+17,y-15),fill=c)
        d.line((x+5,y,x-6,y+49),c,29)
        d.line((x-3,y+43,x-37,y+95),'#3F5366',17)
        d.line((x-8,y+41,x+31,y+95),'#3F5366',17)
        d.line((x-22,y+18,x+6,y,x+37,y+21),c,14)
    return im


def _insert():
    im=Image.new('RGB',(900,495),WHITE)
    d=ImageDraw.Draw(im)
    d.polygon([(72,24),(17,119),(127,119)],'#FFCD07')
    text(im,(72,85),'!',62,DARK)
    text(im,(495,63),'お手荷物のお預けについて',47,DARK,JP)
    text(im,(495,128),'Baggage information',40,DARK,BOOK)
    d.line((33,177,867,177),'#B7CFD7',3)
    d.arc((135,214,250,351),180,359,'#664B39',15)
    d.polygon([(76,279),(304,279),(330,427),(54,427)],'#B48E67')
    d.line((145,260,145,316),'#785233',18)
    d.line((236,260,236,316),'#785233',18)
    d.polygon([(383,313),(456,313),(456,284),(515,343),(456,402),(456,373),(383,373)],'#37699B')
    d.rounded_rectangle((561,274,815,436),22,'#128B72')
    d.rounded_rectangle((608,205,761,387),26,outline='#735034',width=11)
    d.rectangle((584,264,785,351),'#B48E67')
    d.polygon([(542,326),(839,326),(816,441),(562,441)],'#24AB87')
    d.line((538,325,844,325),'#147C67',16)
    return im


@lru_cache(maxsize=16)
def _bag_tile(code):
    # These are the airline panels above the belt. A row on a touch
    # terminal uses a different set of marks and a much wider aspect ratio.
    if code=='GK':return _directory_tile('GK')
    if code=='JL':return _directory_tile('JL',True)
    if code=='LH':
        # Gold daytime Lufthansa card on the common-use directory. The
        # carrier button on the touch console uses the navy-on-white mark.
        bg='#F7A600'
        im=Image.new('RGB',(720,400),bg)
        fit(im,logo('LH',bg,True),(59,45,662,189))
        im.paste('#06773D',(0,238,720,400))
        text(im,(360,293),'Economy Class',56,WHITE,BOLD,626)
        _star_band(im,352,355)
    elif code=='NH':
        im=Image.new('RGB',(720,368),WHITE)
        fit(im,logo('NH',WHITE),(116,35,604,198))
        fit(im,mark('NH-tag',WHITE),(116,198,604,249))
        _star_band(im,318,328)
    elif code=='CI':
        bg='#0C4097'
        im=Image.new('RGB',(720,368),bg)
        fit(im,logo('CI-rows',bg),(39,22,681,281))
        im.paste('#082058',(0,305,720,368))
        text(im,(360,337),'SKYTEAM ALLIANCE MEMBER',31,WHITE,BOOK,632)
    elif code=='SQ':
        im=Image.new('RGB',(720,368),'#0C266F')
        fit(im,logo('SQ','#0C266F',True),(35,38,685,276))
        _star_band(im,316,315)
    elif code=='OZ':
        im=Image.new('RGB',(720,368),WHITE)
        fit(im,logo('OZ',WHITE),(83,54,644,274))
        d=ImageDraw.Draw(im)
        d.polygon(((633,117),(665,103),(665,135),(653,146),(653,120),(633,129)),'#C10032')
        d.polygon(((0,291),(155,291),(210,323),(0,323)),'#24216E')
        d.polygon(((148,291),(239,291),(286,323),(205,323)),'#D21E48')
        _star_band(im,323,319)
    elif code=='CX':
        im=Image.new('RGB',(720,368),WHITE)
        fit(im,logo('CX',WHITE),(61,12,659,165))
        im.paste('#006B75',(0,178,720,368))
        text(im,(360,275),'Self Bag Drop',62)
    else:raise ValueError(('Bag drop airline without layout',code))
    return im


def _airline_tiles(im,rect,codes,columns):
    x,y,r,b=rect
    rows=(len(codes)+columns-1)//columns
    for i,code in enumerate(codes):
        u,v=i%columns,i//columns
        x0=x+(r-x)*u//columns+3
        y0=y+(b-y)*v//rows+3
        w=x+(r-x)*(u+1)//columns-x0-3
        h=y+(b-y)*(v+1)//rows-y0-3
        art=_bag_tile(code)
        # The operator rotates the entire card. Never stretch its letters.
        fit(im,art,(x0,y0,x0+w,y0+h))


def _sbd(kind):
    if kind=='C':
        # A common-use unit. C17–18 are based on a 2024 photograph:
        # https://plaza.rakuten.co.jp/koji64/diary/202407140001/
        # It does not establish the operator at 14:22 on the chosen day.
        im=Image.new('RGB',(900,495),WHITE)
        fit(im,kix_lockup(),(226,21,674,125))
        im.paste('#09517F',(0,147,900,495))
        d=ImageDraw.Draw(im)
        d.rounded_rectangle((55,279,201,409),13,WHITE)
        d.rounded_rectangle((95,245,159,300),9,outline=WHITE,width=9)
        d.line((86,280,86,409),'#09517F',7)
        d.line((169,280,169,409),'#09517F',7)
        text(im,(535,265),'自動手荷物預け機',58,WHITE,JP,612)
        text(im,(536,370),'Self Bag Drop',82)
        return im
    if kind=='kix':
        im=Image.new('RGB',(900,495),WHITE)
        text(im,(450,112),'Shaping a New Journey',65,'#0C1939',BOOK,771)
        fit(im,kix_lockup(),(77,183,823,411))
        return im
    if kind in ('scan','return'):return _exit(kind=='scan')
    if kind=='insert':return _insert()
    im=Image.new('RGB',(900,495),'#E0EBF3')
    text(im,(450,44),'Bag Drop',66,'#123567')
    # D21 photograph. A carrier may share the machine even with no flight
    # listed in the narrow time slice of the departure board.
    # E2/5/7 show Jetstar and Japan Airlines over two unoccupied slots.
    # https://www.tamazo-diary.net/article/2025/08/30/113725
    if kind=='D':
        _airline_tiles(im,(18,85,882,486),counters.BAG_CARRIERS['SBD_D'],2)
    elif kind=='E':
        _airline_tiles(im,(18,85,882,286),counters.BAG_CARRIERS['SBD_E'],2)
    else:raise ValueError(kind)
    return im


def _route(code):
    row,(ja,en,_)=_record(code)
    ink={'TW':'#C82F26','GK':'#E75713','TR':'#FFE900','LJ':'#BED600','ZE':'#DC2017'}[code]
    black=code in ('TR','LJ')
    fg='#15171B' if black else WHITE
    im=Image.new('RGB',(900,495),ink)
    badge=brand(code,346,151)
    im.paste(badge,(22,9))
    text(im,(843,87),row['flight'],79,fg,BOLD,414,'right')
    im.paste(fg,(59,180,840,184))
    text(im,(62,254),en,75,fg,BOLD,577,'left')
    text(im,(62,349),ja,54,fg,JP,640,'left')
    text(im,(839,260),row['airport'],63,fg,BOLD,184,'right')
    text(im,(840,428),row['scheduled'],60,fg,BOOK,None,'right')
    return im


def _ca_welcome():
    # Original waving panda illustration for the photographed F15 holding card.
    im=Image.new('RGB',(900,495),WHITE)
    fit(im,logo('CA',WHITE),(31,176,510,328))
    fit(im,mark('CA-welcome',WHITE),(530,30,890,460))
    return im


def desk(token):
    code,_,kind=token.partition('_')
    if code=='SBD':return _sbd(kind)
    if code=='CA':return {'welcome':_ca_welcome,'route':_ca_route}[kind]()
    if code=='BX':return _bx(kind)
    if code=='NH':return _nh(kind)
    if code=='JL':return _jl(kind)
    if code=='HO' and kind:return _ho(kind)
    if code=='CX' and kind:return _cx(kind)
    if code=='CZ':return _cz(kind)
    if kind=='route':return _route(code)
    if kind in ('sky','business'):
        im=brand(code,900,308)
        bottom={'VJ':'#E7BD45','SC':'#0D3875'}[code]
        out=Image.new('RGB',(900,495),bottom)
        out.paste(im,(0,0))
        if code=='VJ':
            text(out,(450,397),'SkyBoss',104,'#B51628',ITALIC)
        else:
            text(out,(450,372),'BUSINESS CLASS',68)
            text(out,(450,451),'ビジネスクラス    商务舱',39,WHITE,CN)
        return out
    if kind or code not in fb.DATA['carriers']:raise ValueError(('Unmapped desk graphic',token))
    return brand(code)


def _beacon(letter):
    im=Image.new('RGB',(512,512),'#12151C')
    text(im,(256,256),letter,469,'#EFF715',BOLD,418)
    return im.resize((208,208),RESAMPLE)


def _directory_tile(code,self_service=False):
    if code=='NH':return _ana_directory(self_service)
    if code=='CA':
        # F15. The mast has a membership strip; the panda LCD does not.
        # https://ameblo.jp/ryocolatesundae/entry-12874496930.html
        im=Image.new('RGB',(720,368),WHITE)
        fit(im,logo('CA',WHITE),(73,0,647,325))
        _star_band(im,323,364)
    elif code=='CI':
        # KIX D1. The lower half is split between priority and assistance.
        blue='#16489A'
        im=Image.new('RGB',(720,368),blue)
        fit(im,logo('CI',blue,True),(19,17,700,151))
        im.paste('#88ACD4',(19,165,700,168))
        im.paste('#B4163D',(19,185,343,345))
        im.paste('#94B2D6',(354,185,356,345))
        text(im,(37,214),'天合優享',26,WHITE,JP,None,'left')
        text(im,(37,260),'SKY',48,WHITE,ITALIC,None,'left')
        text(im,(37,311),'PRIORITY',46,WHITE,ITALIC,None,'left')
        text(im,(528,210),'專屬服務  Special Care',29,WHITE,JP,314)
        d=ImageDraw.Draw(im)
        for j in range(3):
            x=421+j*108
            d.rounded_rectangle((x-41,240,x+41,325),6,WHITE)
            d.ellipse((x-10,248,x+3,261),blue)
            if j==0:
                d.arc((x-25,272,x+12,310),-40,283,blue,5)
                d.line([(x-6,263),(x-3,283),(x+12,283),(x+21,301)],blue,6)
                d.line((x-2,271,x+10,271),blue,4)
            else:
                d.line([(x-6,263),(x-10,286),(x-22,310)],blue,6)
                d.line((x-11,284,x+7,309),blue,6)
                d.line([(x-6,266),(x+4,280),(x+17,277)],blue,5)
                if j==1:d.line((x+16,276,x+16,310),blue,4)
                else:
                    d.ellipse((x+15,270,x+25,280),blue)
                    d.line((x+21,283,x+21,309),blue,7)
    elif code=='GK':
        # E tower. Reverse the star only. The field folds into dark blue
        # along the bottom edge; it is distinct from the kiosk's white tile.
        im=Image.new('RGB',(720,368),'#F67118')
        d=ImageDraw.Draw(im)
        d.polygon([(500,0),(719,0),(719,319),(638,302)],'#1B245C')
        d.polygon([(0,257),(185,353),(650,270),(719,325),(719,367),(0,367)],'#15265E')
        fit(im,logo('GK','#F67118',True),(76,74,500,244))
    elif code=='JL' and self_service:
        im=Image.new('RGB',(720,368),WHITE)
        fit(im,logo('JL',WHITE),(31,41,307,330))
        im.paste('#41566A',(351,0,720,368))
        text(im,(532,114),'セルフサービスゾーン',30,WHITE,JP,343)
        text(im,(532,195),'SELF SERVICE',42)
        text(im,(532,257),'ZONE',42)
    elif code=='HX':
        im=Image.new('RGB',(720,368),'#4B7188')
        im.paste('#D90820',(0,0,720,21))
        im.paste('#D90820',(0,347,720,368))
        fit(im,logo(code,'#4B7188',True),(53,66,667,302))
    elif code=='MU':
        im=Image.new('RGB',(720,368),WHITE)
        fit(im,logo('MU-tower',WHITE),(53,26,667,347))
    elif code=='LJ':
        im=Image.new('RGB',(720,368),'#BED600')
        butterfly=logo('LJ','#BED600')
        # Two complete wings end at 19.64%, the J starts at 23.34%.
        fit(im,butterfly.crop((0,0,round(.198*butterfly.width),butterfly.height)),(231,42,489,196))
        fit(im,butterfly.crop((round(.232*butterfly.width),0,butterfly.width,butterfly.height)),(157,210,563,324))
    elif code=='CX':
        im=Image.new('RGB',(720,368),WHITE)
        fit(im,logo(code,WHITE),(58,28,662,340))
    else:
        im=brand(code,720,368)
    return im


def _directory(codes,self_service=False):
    # The two masts face different counters. The D and E self-service
    # banks are on opposite sides. Use the artwork for the adjacent row.
    if len(codes)>3:raise ValueError(('too many carriers',codes))
    im=Image.new('RGB',(720,1104),OFF)
    for i,code in enumerate(codes):
        im.paste(_directory_tile(code,self_service),(0,368*i))
    w=464 if 'CA' in codes or 'NH' in codes else 332
    return im.resize((w,round(w*1.35/.88)),RESAMPLE)


def _advisory(letter):
    # Lower LCD, inferred phase of the public notice cycle. Do not reuse
    # the top table to pad out the second or third monitor.
    im=Image.new('RGB',(840,494),WHITE)
    d=ImageDraw.Draw(im)
    navy='#0D2450'
    if letter in 'AEG':
        # https://www.kansai-airport.or.jp/en/flight/route/liquid
        im.paste(navy,(0,0,840,132))
        text(im,(420,35),'液体物の機内持ち込み制限',48,'#FFE479',JP)
        text(im,(420,96),'Liquids in carry-on baggage',45)
        d.rounded_rectangle((52,172,402,449),16,'#DCEFF8','#135585',5)
        d.line((69,190,385,190),'#146591',9)
        for x,top,w,c in ((101,273,70,'#2790C2'),(194,240,80,'#EEA557'),(289,300,59,'#8863A6')):
            d.rectangle((x+w//3,top-29,x+w*2//3,top+16),navy)
            d.rounded_rectangle((x,top,x+w,421),17,c)
            d.rectangle((x+4,top+31,x+w-4,top+64),WHITE)
        text(im,(607,208),'100 mL',65,'#B92F52')
        text(im,(607,271),'以下の容器',32,navy,JP)
        text(im,(608,324),'per container or less',28,navy,BOOK)
        text(im,(609,393),'透明ジッパー袋   1 L 以下',26,navy,JP)
        text(im,(609,439),'Clear resealable bag up to 1 L',25,navy,BOOK,394)
    elif letter in 'DH':
        # https://www.jal.co.jp/jp/en/inter/baggage/limit/
        im.paste('#0A5181',(0,0,840,494))
        text(im,(420,55),'モバイルバッテリー',50,WHITE,JP)
        text(im,(420,124),'Power banks',45)
        d.rounded_rectangle((139,224,248,412),13,WHITE)
        d.rectangle((167,207,218,223),WHITE)
        d.polygon([(211,263),(158,326),(191,326),(172,379),(233,304),(200,304)],navy)
        d.arc((84,195,294,427),0,359,'#F84844',16)
        d.line((115,225,263,397),'#F84844',18)
        text(im,(555,243),'お預けできません',44,WHITE,JP)
        text(im,(555,330),'Keep out of',48)
        text(im,(555,399),'checked baggage',46)
    elif letter=='C':
        im=_insert().resize(im.size,RESAMPLE)
    else:
        # https://www.kansai-airport.or.jp/en/service/internet/free-wifi
        text(im,(420,68),'Free Wi-Fi',66,navy)
        for r in (169,122,75):
            d.arc((420-r,312-r,420+r,312+r),229,311,'#0C3B72',32)
        d.ellipse((396,260,444,308),'#0C3B72')
        text(im,(420,347),'#AirportFreeWiFi-Kansai',33,'#152F44',BOOK)
        fit(im,kix_lockup(),(219,397,621,475))
    return im


def _info(letter):
    # D1 and D15 (2025) show a header over eight bands and a second
    # monitor continuing for eleven. Only the 14:22 ledger supplies data.
    # The station logs do not include desk opening times; omit that field.
    rows=[r for r in fb.DEPS if r['counter']==letter]
    if len(rows)>19:raise ValueError(('Tower table full',letter))
    im=Image.new('RGB',(840,1482),'#132746')
    d=ImageDraw.Draw(im)
    d.rectangle((16,10,81,75),WHITE)
    text(im,(49,43),letter,62,'#162848')
    text(im,(104,44),'Check-in Information',47,WHITE,BOLD,554,'left')
    text(im,(816,44),fb.DATA['asOf'],37,WHITE,BOOK,140,'right')
    text(im,(17,98),'国際線   /   International departures',22,'#92DEFC',JP,500,'left')
    for start,first,count in ((116,0,8),(494,8,11)):
        im.paste('#85B4D5',(0,start,840,start+32))
        for x,lab in ((69,'Time'),(266,'Destination'),(468,'Airline'),(599,'Flight'),(759,'Counter')):
            text(im,(x,start+16),lab,21,'#123356',BOLD)
        for j in range(count):
            y=start+32+j*42
            im.paste(('#F7FAFC','#C4DFF1')[j%2],(0,y,840,y+42))
            if first+j>=len(rows):continue
            row=rows[first+j]
            ja,en,_=fb.DATA['airports'][row['airport']]
            text(im,(68,y+21),row['scheduled'],29,DARK,BOLD,111)
            text(im,(152,y+12),ja,19,DARK,JP,242,'left')
            text(im,(152,y+32),en,17,DARK,BOOK,242,'left')
            tile=brand(row['flight'][:2],276,108).resize((92,36),RESAMPLE)
            im.paste(tile,(422,y+3))
            text(im,(596,y+21),row['flight'],28,'#142B4A',BOLD,127)
            d.rounded_rectangle((726,y+4,791,y+37),3,'#14304E')
            text(im,(759,y+21),letter,26)
    im.paste(_advisory(letter),(0,988))
    return im.resize((400,705),RESAMPLE)


def _assistance():
    im=Image.new('RGB',(832,468),WHITE)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,831,94),'#7FBD58')
    text(im,(416,45),'Assistance Counter',61)
    ink='#20334D'
    # Wheelchair, golf bag and surfboard in the assistance pictograms.
    d.arc((66,235,233,400),-12,279,ink,17)
    d.ellipse((137,133,189,185),ink)
    d.line((152,191,169,293,247,293,277,365,304,355),ink,21,joint='curve')
    d.line((161,236,235,236),ink,15)
    d.rounded_rectangle((391,209,487,388),17,'#1B303E')
    d.rectangle((395,270,484,286),'#7299AD')
    d.rounded_rectangle((426,320,484,374),7,'#527F8B')
    for i in range(3):
        x,y=417+i*23,136+i%2*36
        d.line((x,213,x,y,x+17,y-10),ink,9)
    d.ellipse((632,128,728,390),'#04A3CF')
    d.line((679,151,679,370),WHITE,5)
    d.polygon([(638,243),(724,297),(717,329),(645,277)],'#42D9DE')
    return im


def _checkin_arrow(right):
    im=blend((832,468),'#173C72','#102856')
    arrow='#F6EE49'
    cx=318 if right else 511
    text(im,(cx,104),'Self',86,arrow)
    text(im,(cx,209),'Check-In',95,arrow)
    text(im,(cx,305),'セルフチェックイン',38,arrow,JP,517)
    path=[(634,63),(793,198),(634,336)]
    if not right:path=[(832-x,y) for x,y in path]
    d=ImageDraw.Draw(im)
    d.line((0,451,831,451),arrow,4)
    for x in range(0,833,28):d.ellipse((x,438,x+8,446),arrow)
    for x,w,y in ((34,124,396),(213,65,373),(441,93,401),(720,42,364)):
        d.rounded_rectangle((x,y,x+w,433),5,arrow)
        d.rounded_rectangle((x+w//3,y-11,x+w*2//3,y+4),4,outline=arrow,width=4)
    d.polygon(path,arrow)
    return im


def _link(letter,i):
    # C and E point left in their photographed orientation, D to the right.
    # https://ameblo.jp/blog-memorandum/entry-12906739028.html
    # https://ameblo.jp/h916-kibiexp31/entry-12936119435.html
    if letter=='C':
        if i==4:
            im=Image.new('RGB',(832,468),'#0C7DB7')
            text(im,(306,214),'C',366)
            ImageDraw.Draw(im).polygon([(572,84),(739,212),(572,338)],WHITE)
            return im
        if i==3:
            im=_insert()
            return im.resize((832,468),RESAMPLE)
        if i==1:return _checkin_arrow(False)
        im=Image.new('RGB',(832,468),WHITE)
        im.paste('#162955',(0,0,832,94))
        text(im,(416,47),'Self Check-in',64)
        for j,(title,color) in enumerate((('AM','#239BC7'),('PM','#F4BB53'))):
            a=j*416
            im.paste(color,(a+4,98,a+412,178))
            text(im,(a+62,138),title,42,DARK)
            if j==0:
                fit(im,_bag_tile('LH'),(a+17,191,a+400,444))
            else:
                _airline_tiles(im,(a+4,231,a+412,351),('JL','GK'),2)
        return im
    if (letter,i) in (('D',1),('E',4)):return _assistance()
    if (letter,i) in (('D',4),('E',1)):return _checkin_arrow(letter=='D')
    helpdesk=(letter,i) in (('D',2),('E',3))
    im=Image.new('RGB',(832,468),'#E2E8EE')
    im.paste('#7FBD58' if helpdesk else '#142C52',(0,0,832,94))
    text(im,(416,46),'Assistance Counter' if helpdesk else 'Self Check-in',61)
    # The photographed time bands describe equipment compatibility, not
    # flight availability at 14:22. Assistance headings are obscured at E.
    # The adjacent self-service panel supplies the visible airline grouping.
    for j,(slot,tint,ink) in enumerate((('AM','#D9EDF6','#1676A8'),('PM','#FBF0DE','#AC6533'))):
        a=j*416
        im.paste(tint,(a+2,95,a+414,468))
        ImageDraw.Draw(im).rectangle((a+12,100,a+85,145),WHITE,ink,2)
        text(im,(a+49,123),slot,29,ink)
        if letter=='D':
            codes=('CI','GK','NH','OZ','SQ')
        else:
            codes=('JL','CX','OZ','GK') if j else ('JL','CX','OZ')
        _airline_tiles(im,(a+4,148,a+412,466),codes,2)
    return im


def graphics():
    counters.validate_sources(fb.DEPS)
    data={'lcd_off':Image.new('RGB',(16,16),OFF)}
    tokens={k for pair in counters.CARDS.values() for side in pair for k in side if k!='-'}
    for token in sorted(tokens):
        im=desk(token)
        # Reserve extra pixels for the small multilingual type on class
        # panels. Oversized, plain logo screens have less spatial detail.
        width=440 if '_' in token else 332
        if token.startswith(('CX_','HO_','CZ','BX_','SBD_D','SBD_E')):
            width=528
        if token.startswith(('NH','CA_','JL_club')):width=900
        data['lcd_desk_'+token]=im.resize((width,round(width*.508/.923)),RESAMPLE)
    for letter,sides in counters.TOWER.items():
        data['beacon_'+letter]=_beacon(letter)
        for suffix,codes in zip(('','_R'),sides):
            data['tower_'+letter+suffix]=_directory(codes,(letter,suffix) in (('D','_R'),('E','')))
        data['tower_rows_'+letter]=_info(letter)
    for letter in 'CDE':
        for i in range(1,5):
            data['link_'+letter+str(i)]=_link(letter,i).resize((384,216),RESAMPLE)
    return data
