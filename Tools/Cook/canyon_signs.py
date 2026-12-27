"""Canyon graphic family. Draw at atlas scale in local sign coordinates.
DAAS 01 informs the information markers. Pop0_21 shows the renovated
direction board palette, local language emphasis and service pictograms.
The exact legend, directory and plaque layouts are interpretations.
"""
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path('/System/Library/Fonts')
FONT=ROOT/'Supplemental/Arial Bold.ttf'
JA=next(ROOT.glob('*角* W6.ttc'))
JA_BOOK=next(ROOT.glob('*角* W4.ttc'))
ZH=ROOT/'Hiragino Sans GB.ttc'
KO=ROOT/'AppleSDGothicNeo.ttc'
WHITE='#F5F4EC'
NAVY='#22262B'
INK='#211F1F'
LIME='#E6F782'
AQUA='#C1F1F4'


@lru_cache(maxsize=108)
def font(face,size):
    return ImageFont.truetype(str(face),size,index=4 if face==KO else 0)


def text(draw,x,y,t,size,color=WHITE,face=FONT):
    draw.text((x,y),t,fill=color,font=font(face,size),anchor='mm')


def legend(d,rect,t,size,color=WHITE,face=FONT,align='left'):
    """Align painted glyph bounds, including descenders on mixed-script lines."""
    l,top,r,bottom=rect
    while size>6:
        f=font(face,size)
        a,b,c,e=d.textbbox((0,0),t,font=f)
        if c-a<=r-l and e-b<=bottom-top:
            break
        size-=1
    x=l if align=='left' else (l+r-c+a)/2
    d.text((round(x-a),round((top+bottom-b-e)/2)),t,fill=color,font=f)


def bilingual(d,rect,en,zh,ko,color=LIME):
    # Pop0_21 pairs English with a smaller Chinese / Korean line.
    l,t,r,b=rect
    h=b-t
    mid=t+round(.56*h)
    legend(d,(l,t,r,mid),en,round(h*.48),color)
    x=l+round((r-l)*len(zh)/(len(zh)+len(ko)))
    size=round(h*.35)
    legend(d,(l,mid+3,x-4,b),zh,size,color,ZH)
    legend(d,(x+5,mid+3,r,b),ko,size,color,KO)


def symbol(im,x,y,size,key,bright=LIME,dark=INK):
    """Draw signs as simple silhouettes, independent of emoji font coverage."""
    image=Image.new('RGB',(288,288),dark)
    d=ImageDraw.Draw(image)
    def box(x0,y0,x1,y1,c=dark,r=0):
        d.rounded_rectangle((x0*3,y0*3,x1*3,y1*3),r*3,fill=c)
    def disc(x,y,r,c=dark):
        d.ellipse(((x-r)*3,(y-r)*3,(x+r)*3,(y+r)*3),fill=c)
    def line(p,c=dark,w=4):
        d.line([(u*3,v*3) for u,v in p],fill=c,width=w*3,joint='curve')
    def poly(p,c=dark):
        d.polygon([(u*3,v*3) for u,v in p],fill=c)
    if key in ('up','left','right'):
        # The arrow occupies the same space on either face of a suspended box.
        line([(48,82),(48,15)],bright,9)
        line([(17,46),(48,15),(79,46)],bright,9)
        for u,v in ((17,46),(48,82),(79,46),(48,15)):
            disc(u,v,4.5,bright)
        if key!='up':
            image=image.transpose(Image.Transpose.ROTATE_90 if key=='left'
                                  else Image.Transpose.ROTATE_270)
    else:
        box(0,0,95,95,bright,6)
        if key in ('arrival','departure'):
            plane=[(9,24),(14,25),(22,39),(37,43),(27,15),(34,17),(56,48),
                   (81,55),(88,61),(85,64),(76,64),(13,47)]
            poly(plane if key=='arrival' else [(u,80-v) for u,v in plane])
            box(13,75,83,80)
        elif key=='walk':
            disc(55,15,8)
            line([(18,45),(39,29),(51,30),(62,45),(77,49)],w=7)
            line([(50,31),(41,54),(60,64),(67,84)],w=10)
            line([(41,54),(33,72),(18,83)],w=9)
        elif key=='lift':
            for u,s in ((34,1),(62,-1)):
                line([(u,5),(u,31)],dark,4)
                line([(u-10,18+3*s),(u,18+13*s),(u+10,18+3*s)],dark,4)
            box(10,36,86,87,dark,2)
            box(15,41,81,82,bright)
            for u in (28,48,68):
                disc(u,49,4.5)
                box(u-7,55,u+7,68,dark,2)
                box(u-4,64,u+4,81)
        elif key in ('rail','bus'):
            box(18,10,78,73,dark,10)
            box(24,25,72,48,bright,4)
            box(36,15,60,19,bright,1)
            if key=='rail':
                box(46,22,50,51)
                line([(31,71),(20,86)],dark,5)
                line([(65,71),(76,86)],dark,5)
                box(28,78,68,81)
            else:
                for u in (27,69):
                    box(u-5,65,u+5,82,dark,3)
                for u in (11,85):
                    box(u-3,26,u+3,42,dark,2)
            for u in (31,65):
                disc(u,60,5,bright)
        elif key=='bags':
            box(34,15,62,39,dark,6)
            box(39,20,57,35,bright)
            box(11,30,85,76,dark,6)
            for u in (27,69):
                box(u-2,29,u+2,77,bright)
                disc(u,81,3)
        elif key=='delivery':
            box(8,22,54,66)
            poly([(57,33),(73,33),(87,50),(87,66),(57,66)])
            poly([(62,38),(70,38),(81,51),(62,51)],bright)
            for u in (25,70):
                disc(u,69,10,bright)
                disc(u,69,7)
        elif key=='mobile':
            box(26,9,70,87,dark,6)
            box(31,19,65,73,bright)
            disc(48,80,3,bright)
            for i in range(4):
                box(36+7*i,54-7*i,40+7*i,61)
        elif key=='exchange':
            legend(d,(24,20,129,151),'¥',138,dark,FONT,'center')
            legend(d,(159,130,261,264),'$',136,dark,FONT,'center')
            line([(13,62),(13,75),(42,75),(34,66)])
            line([(83,34),(83,21),(54,21),(62,30)])
        elif key=='shop':
            box(36,13,60,40,dark,10)
            box(41,18,55,42,bright,6)
            poly([(21,32),(75,32),(81,79),(15,79)])
            for u in (39,57):
                disc(u,40,3,bright)
        else:
            raise KeyError(key)
    im.paste(image.resize((size,size),Image.Resampling.LANCZOS),(x,y))


def exit_panel():
    im=Image.new('RGB',(284,136),'#007E51')
    d=ImageDraw.Draw(im)
    d.rectangle((13,13,117,123),WHITE)
    green='#007E51'
    d.ellipse((68,18,87,37),green)
    d.polygon([(56,38),(81,41),(96,61),(112,61),(112,69),(91,69),(79,55),
               (66,76),(87,89),(99,121),(86,121),(74,98),(57,87),(44,107),
               (13,107),(13,95),(36,95),(50,72),(61,51),(45,54),(31,70),
               (24,66),(39,45)],fill=green)
    legend(d,(133,18,266,74),'非常口',42,WHITE,JA,'center')
    legend(d,(133,81,266,117),'EXIT',35,WHITE,FONT,'center')
    return im


# Stationary glass-lift signs are keyed by the landing. The moving car
# receives an unmarked sheet so it can never announce the previous stop.
LEVELS={
    4:('国際線出発','International Departures','国际出发','국제선 출발','departure'),
    3:('中庭回廊','Canyon Gallery','中庭回廊','중정 회랑','walk'),
    2:('鉄道・国内線','Railways / Domestic','铁路・国内线','철도・국내선','rail'),
    1:('国際線到着','International Arrivals','国际到达','국제선 도착','arrival'),
}
PAPER='#EEEDE6'
CHARCOAL='#252627'
TEAL='#14605D'
WARM='#F2CA56'


def directory(current=None):
    im=Image.new('RGB',(320,732),PAPER)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,319,103),CHARCOAL)
    legend(d,(17,12,305,56),'フロアガイド',38,WHITE,JA)
    legend(d,(18,59,301,91),'Floor Guide',26,AQUA)
    for i,(floor,(ja,en,_,_,key)) in enumerate(LEVELS.items()):
        y=104+146*i
        active=floor==current
        bg=TEAL if active else PAPER
        fg=WHITE if active else CHARCOAL
        if active:
            d.rectangle((0,y,319,y+145),bg)
            d.rectangle((0,y,7,y+145),WARM)
            legend(d,(175,y+17,300,y+45),'現在階',25,WARM,JA,'center')
            legend(d,(174,y+48,300,y+66),'YOU ARE HERE',15,WHITE,FONT,'center')
        elif i:
            d.line((16,y,303,y),'#B1B1AA',2)
        symbol(im,18,y+13,58,key,fg,bg)
        legend(d,(89,y+11,167,y+71),f'{floor}F',63,fg)
        legend(d,(18,y+79,302,y+110),ja,29,fg,JA)
        legend(d,(18,y+114,304,y+137),en,21,fg)
    d.rectangle((0,688,319,731),CHARCOAL)
    legend(d,(17,697,217,722),'TERMINAL  1',18,WHITE)
    legend(d,(251,696,302,723),'KIX',24,AQUA)
    return im


def landing(floor):
    im=Image.new('RGB',(668,144),CHARCOAL)
    d=ImageDraw.Draw(im)
    symbol(im,19,20,104,'lift',AQUA,CHARCOAL)
    legend(d,(145,17,289,127),f'{floor}F',122,WHITE,FONT,'center')
    d.line((307,21,307,123),'#868986',3)
    ja,en,zh,ko,_=LEVELS[floor]
    legend(d,(332,14,645,68),ja,49,WHITE,JA)
    bilingual(d,(333,74,644,130),en,zh,ko,AQUA)
    return im


def number(floor):
    im=Image.new('RGB',(72,72),'#171E24')
    legend(ImageDraw.Draw(im),(3,8,69,63),str(floor),73,WHITE,FONT,'center')
    return im


def information():
    # JATA p.8 shows a dark question mark in a circle on a pale divider.
    im=Image.new('RGB',(112,446),'#F5F4EF')
    d=ImageDraw.Draw(im)
    d.ellipse((14,16,98,100),outline=CHARCOAL,width=6)
    legend(d,(25,29,87,88),'?',76,CHARCOAL,FONT,'center')
    for i,ch in enumerate('ご案内'):
        legend(d,(14,126+i*79,98,198+i*79),ch,64,CHARCOAL,JA,'center')
    d.line((15,374,97,374),'#A09A85',2)
    legend(d,(8,385,104,428),'1F',48,TEAL,FONT,'center')
    return im


def desk_title(ja,en,ink,ask=False):
    im=Image.new('RGB',(480,150),ink)
    d=ImageDraw.Draw(im)
    x=18
    if ask:
        d.ellipse((24,24,126,126),outline=WHITE,width=6)
        legend(d,(40,38,110,112),'?',93,WHITE,FONT,'center')
        x=146
    legend(d,(x,12,459,82),ja,58,WHITE,JA,'center')
    legend(d,(x,91,459,137),en,39,WHITE,FONT,'center')
    return im


def scale():
    im=Image.new('RGB',(262,256),CHARCOAL)
    d=ImageDraw.Draw(im)
    symbol(im,60,7,142,'bags',WHITE,CHARCOAL)
    d.line((48,154,214,154),WARM,6)
    legend(d,(17,164,245,208),'手荷物はかり',35,WHITE,JA,'center')
    legend(d,(18,213,244,244),'Baggage Scale',26,WHITE,FONT,'center')
    return im


def paper_guide(ja,en,rows,accent):
    # Terminal-level diagrams on replaceable paper. Avoid unverified times,
    # directions to the restricted floor and pretend working information kiosks.
    im=Image.new('RGB',(320,456),PAPER)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,319,111),accent)
    legend(d,(20,12,299,63),ja,38,WHITE,JA)
    legend(d,(20,66,299,99),en,28,WHITE)
    for j,(floor,name,label,icon) in enumerate(rows):
        y=126+146*j
        symbol(im,21,y+2,62,icon,accent,PAPER)
        legend(d,(101,y,291,y+65),str(floor)+'F',63,accent)
        legend(d,(20,y+73,298,y+105),name,28,CHARCOAL,JA)
        legend(d,(21,y+109,302,y+132),label,22,CHARCOAL)
        d.line((20,y+139,301,y+139),'#AEAC9C',2)
    legend(d,(21,421,217,447),'TERMINAL  1',18,accent)
    legend(d,(250,421,300,447),'KIX',21,accent)
    return im


def leaflet(name,city,tone,form):
    # Small folded pocket guides, one recognisable local motif per cover.
    im=Image.new('RGB',(98,184),tone)
    d=ImageDraw.Draw(im)
    c='#DFC58E'
    legend(d,(6,10,91,33),city,22,WHITE,FONT,'center')
    legend(d,(6,42,91,82),name,34,WHITE,JA,'center')
    if form=='bay':
        for i in range(4):
            d.arc((11-i*4,114-i*4,86+i*4,189+i*4),182,358,fill=c,width=2)
        d.line((8,150,91,150),c,3)
        for x in (22,76):
            d.line((x,108,x,162),c,2)
    elif form=='garden':
        for x,y,r in ((25,137,18),(67,128,21),(46,113,14)):
            d.ellipse((x-r,y-r,x+r,y+r),outline=c,width=2)
            d.line((x,y,x,165),c,2)
    else:
        d.line((49,95,49,113),c,2)
        for j in range(3):
            y,r=105+j*16,19+7*j
            d.line([(49-r,y+13),(49,y),(49+r,y+13),(49-r,y+13)],c,2)
        d.rectangle((27,150,71,162),outline=c,width=2)
    d.line((8,167,89,167),c,2)
    return im


def fascia(ja,en,tone):
    # Enamel inserts in the existing brass channel, with a discreet shop legend.
    im=Image.new('RGB',(888,150),tone)
    d=ImageDraw.Draw(im)
    d.line((382,35,382,115),'#D6B687',3)
    legend(d,(33,26,348,123),ja,58,WHITE,JA,'center')
    legend(d,(418,28,851,122),en,39,WHITE,ROOT/'Supplemental/Georgia.ttf','center')
    return im


def newel(floor):
    # Small printed destinations fixed to the central divider, separate
    # from the red/green travelling-direction lamps on the newel ends.
    im=Image.new('RGB',(334,124),CHARCOAL)
    d=ImageDraw.Draw(im)
    ja,en,_,_,icon=LEVELS[floor]
    if floor==2:
        ja,en='鉄道','Railways'
    symbol(im,11,17,57,icon,WHITE,CHARCOAL)
    legend(d,(77,13,150,77),str(floor)+'F',58,AQUA,FONT,'center')
    legend(d,(155,14,325,76),ja,34,WHITE,JA,'center')
    legend(d,(7,82,326,113),en,25,WHITE,FONT,'center')
    return im


def tea_label(words,ink):
    im=Image.new('RGB',(62,120),'#EDE2C4')
    d=ImageDraw.Draw(im)
    d.rectangle((3,3,58,116),outline=ink,width=2)
    for i,ch in enumerate(words):
        legend(d,(7,8+51*i,54,58+51*i),ch,38,ink,JA,'center')
    return im


def inserts():
    return {
        'can_infoDesk':desk_title('ご案内','Information','#273B55',True),
        'can_infoVisit':desk_title('観光案内','Tourist Information','#26564F',True),
        'can_sort':desk_title('手荷物整理台','Baggage Repack Area','#4E4944'),
        'can_scale':scale(),
        'can_helpFlights':paper_guide('出発のご案内','Departures',(
            (4,'国際線出発','International Departures','departure'),
            (2,'国内線出発','Domestic Departures','departure')),'#263D5B'),
        'can_helpGround':paper_guide('交通アクセス','Ground Transport',(
            (2,'関西空港駅','Kansai-airport Station','rail'),
            (1,'バスのりば','Bus Stops','bus')),TEAL),
        'can_helpArrive':paper_guide('到着のご案内','Arrivals',(
            (2,'国内線到着','Domestic Arrivals','arrival'),
            (1,'国際線到着','International Arrivals','arrival')),'#53493D'),
        'can_leafletOsaka':leaflet('大阪','OSAKA','#255876','bay'),
        'can_leafletKyoto':leaflet('京都','KYOTO','#8B4337','temple'),
        'can_leafletNara':leaflet('奈良','NARA','#436352','garden'),
        'can_craft':fascia('陶と暮らし','Japanese Ceramics','#374750'),
        'can_tea':fascia('茶と茶器','Tea & Teaware','#384D3D'),
        'can_caseGyokuro':tea_label('玉露','#34443D'),
        'can_caseMatcha':tea_label('抹茶','#466640'),
        'can_caseT1':desk_title('第1ターミナル','Terminal 1    1:60','#3C4E55')
    }



def signs():
    # A muted amber locator on the original steel beacon. Only the diffused
    # lantern is lit; the adjacent vertical blade and handouts are printed.
    info=Image.new('RGB',(192,112),'#EFC653')
    legend(ImageDraw.Draw(info),(26,14,165,98),'?',117,INK,FONT,'center')
    level=Image.new('RGB',(196,212),CHARCOAL)
    d=ImageDraw.Draw(level)
    legend(d,(8,16,188,137),'2F',139,WHITE,FONT,'center')
    d.line((16,149,180,149),'#918C80',2)
    legend(d,(8,161,188,198),'CANYON',28,AQUA,FONT,'center')
    plaque=Image.new('RGB',(278,120),'#E2E4E0')
    d=ImageDraw.Draw(plaque)
    legend(d,(9,19,104,101),'KIX',51,NAVY,FONT,'center')
    d.line((114,28,114,93),'#969683',2)
    legend(d,(125,21,264,61),'関西国際空港',23,NAVY,JA)
    legend(d,(125,65,264,91),'Kansai International Airport',14,NAVY)
    car=Image.new('RGB',(214,130),CHARCOAL)
    symbol(car,12,24,82,'lift',AQUA,CHARCOAL)
    d=ImageDraw.Draw(car)
    legend(d,(110,19,201,78),'T1',62,WHITE,FONT,'center')
    legend(d,(108,82,203,107),'CANYON',20,AQUA,FONT,'center')
    passport=Image.new('RGB',(470,198),CHARCOAL)
    d=ImageDraw.Draw(passport)
    # Small paired legends adapted from the JATA departure proposal, p.50.
    legend(d,(18,24,451,81),'ALL',72,'#B8E3B2',FONT,'center')
    legend(d,(18,95,451,168),'PASSPORTS',75,'#B8E3B2',FONT,'center')
    result=dict(can_passport=passport,can_exit=exit_panel(),can_directory=directory(),can_info=information(),
                can_i=info,can_level=level,can_plaque=plaque,can_car=car)
    result.update(inserts())
    result.update({f'can_step{n}':newel(n) for n in (1,2,4)})
    for n in LEVELS:
        result['can_directory'+str(n)]=directory(n)
        result['can_lit_landing'+str(n)]=landing(n)
        result['can_num'+str(n)]=number(n)
    return result



def guide(ja,en,zh,ko,key,arrow,level='',width=720,height=142):
    """Dark face, transport in lime, vertical circulation in light cyan."""
    im=Image.new('RGB',(width,height),INK)
    d=ImageDraw.Draw(im)
    accent=AQUA if key=='lift' else LIME
    size=round(height*.64)
    top=(height-size)//2
    x=round(height*.094)
    symbol(im,x,top,size,arrow,accent)
    x+=size+round(height*.055)
    symbol(im,x,top,size,key,accent)
    x+=size+round(height*.115)
    right=width-round(height*.14)
    if level:
        dock=right-round(.65*height)
        legend(d,(dock,top,right,height-top),level,round(.51*height),accent,FONT,'center')
        right=dock-round(.16*height)
        d.line((right+5,top+2,right+5,height-top-2),'#6A6860',2)
        right-=round(.072*height)
    share=.49 if key=='bus' else min(.60,max(.35,len(ja)*.089))
    split=x+round((right-x)*share)
    legend(d,(x,top,split-7,height-top),ja,round(height*.49),accent,JA)
    bilingual(d,(split+6,top+5,right,height-top-5),en,zh,ko,accent)
    return im
