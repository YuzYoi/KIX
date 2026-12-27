"""Offline lettering, passenger information and cylindrical media on T1 2F.

The 2026 pictures show the two asymmetric intersections and the pale
cylinder display. Names and categories are drawn here for the model.
https://www.kansai-airport.or.jp/t1renovation/Intl_area.html
https://www.kixdutyfree.jp/en/store-info.html
The graphic installations and merchandise are original illustrations.
"""
import sys
from math import cos, sin, pi, sqrt
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw
from airside_signs import _font, _title, _amenity, _way, TYPE, JAPANESE, THIN, LATIN, LIME, MILK, NAVY
from canyon_signs import symbol, legend

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
try:
    from shops_plan import WALL, ISLANDS, PROMENADE, CASES
finally:
    sys.path.pop(0)

FACES=dict(fine=THIN,serif=TYPE/'Supplemental/Didot.ttc',bold=LATIN,
           sans=TYPE/'Supplemental/Futura.ttc',ja=JAPANESE,mincho=next(TYPE.glob('*明朝*ttc')))
WHITE='#FCF8F2'
INK='#27242B'


def wordmark(caption,shade,style,w,h):
    """Per-tenant colour, leading, optical size and fitted tracking."""
    bg='#'+shade
    lum=sum(v*c for v,c in zip(bytes.fromhex(shade),(.24,.67,.09)))
    fg=INK if lum>161 else WHITE
    if caption=='SHISEIDO':fg='#882735'
    if caption=='TIFFANY & CO.':fg='#473E3B'
    font=FACES[style]
    image=Image.new('RGB',(w*3,h*3),bg)
    d=ImageDraw.Draw(image)
    spaced=False
    if style in ('fine','sans','serif','bold') and caption.isupper() and len(caption)<=14:
        spaced=caption not in ('NARS','RMK','SK-II','GUCCI')
    size=int((2.2 if style not in ('ja','mincho') else 1.96)*h)
    if caption in ('MONCLER','ISSEY MIYAKE','LOUIS VUITTON'):size=int(1.72*h)
    if caption=='Dior':size=int(2.45*h)
    if caption=='swatch':
        _title(d,(w*1.39,h*1.57),caption,int(2.14*h),fg,LATIN,int(w*1.874))
        cx,cy=2.429*w,1.5*h
        for a,b,c in ((.643,.643,'#D91F2D'),(.461,.147,WHITE),(.147,.461,WHITE)):
            d.rectangle((cx-h*a,cy-h*b,cx+h*a,cy+h*b),fill=c)
    elif caption=='OMEGA':
        _title(d,(w*1.5,h*1.086),'Ω',int(h*1.58),'#AD3643',FACES['serif'],w*2)
        _title(d,(w*1.5,h*2.214),caption,int(h*1.007),'#AD3643',THIN,w*2)
    elif spaced:
        # Some system Didot/Futura fonts have no thin-space glyph.
        # Set optical spacing numerically to keep the artwork portable.
        def layout(pt):
            f=_font(font,pt)
            step=[f.getlength(c) for c in caption]
            return f,step,sum(step)+pt*.128*(len(caption)-1)
        f,step,total=layout(size)
        if total>w*2.59:
            size=int(size*w*2.59/total)
            f,step,total=layout(size)
        xx=(3*w-total)*.5
        _,t,__,b=f.getbbox(caption)
        for c,width in zip(caption,step):
            d.text((xx,(3*h-t-b)*.5),c,font=f,fill=fg)
            xx+=width+size*.128
    else:
        _title(d,(w*1.5,h*1.5),caption,size,fg,font,int(w*2.59))
    return image.resize((w,h),Image.Resampling.LANCZOS)


def sheet(entries,cols,w,h):
    assert len(entries)%cols==0
    im=Image.new('RGB',(cols*w,len(entries)//cols*h))
    for j,(title,colour,style,_) in enumerate(entries):
        im.paste(wordmark(title,colour,style,w,h),((j%cols)*w,j//cols*h))
    return im


# Apron-side signs. The 4 x 4 crop order comes from exactly the same entries
# as the fittings in retail.py. Trace colours and letter proportions from
# the shopfronts, not from menu prices or advertising of a particular day.
# https://www.avoltaworld.com/en/news/2026-06-02/avolta-launches-fb-japan-kansai-international-airport
# https://www.aas.co.jp/shop/  (Tech, MIKI HOUSE, いっぴんさん。)
# https://www.keihan.co.jp/corporate/info/release/assets/260407_store.pdf
# https://www.onigiriburger.com/blog/p2268/  https://starsoup.jp/shop/
# https://www.gourmet-kineya-hd.co.jp/contents/pdf/20231205wasakura.pdf
# https://ameblo.jp/donadonadafudafu/entry-12972566952.html (July 2026)
def promenade():
    sheet=Image.new('RGB',(1456,320))
    rounded=TYPE/'Supplemental/Arial Rounded Bold.ttf'
    narrow=TYPE/'Supplemental/DIN Condensed Bold.ttf'
    bold=TYPE/'Supplemental/Arial Black.ttf'
    cream='#FFF7E6'
    for i,(caption,shade,style,key) in enumerate(PROMENADE):
        bg='#'+shade
        tile=Image.new('RGB',(1092,240),bg)
        d=ImageDraw.Draw(tile)
        def text(x,y,s,size,colour=WHITE,face=LATIN,w=976):
            _title(d,(x,y),s,size,colour,face,w)
        if key=='uniqlo':
            # Paired kana/Latin squares. Hand-set strokes prevent the white
            # kana from disappearing into the second line when minified.
            red='#E10018'
            for u in (355,557):
                d.rectangle((u,30,u+180,210),fill=red)
            for j,s in enumerate(('UNI','QLO')):
                text(647,82+j*77,s,87,'white',narrow,153)
            for path in (((385,58),(423,58),(418,95)),((374,96),(433,96)),
                         ((459,57),(507,57)),((451,96),(516,96)),
                         ((404,128),(390,153),(377,162)),((400,140),(429,140),(419,172),(393,191)),
                         ((458,190),(458,136),(510,136),(510,190)),((458,184),(510,184))):
                d.line(path,fill='white',width=12,joint='curve')
        elif key=='miki':
            face=_font(rounded,143)
            label='miki HOUSE'
            a,b,c,e=face.getbbox(label)
            d.text((546-(a+c)*.5,120-(b+e)*.5),label,font=face,fill='#F48A2E',
                   stroke_width=3,stroke_fill='white')
        elif key=='onigiri':
            cols=('#E95586','#F1EFF1','#C2D52B','#FED12E','#F2F5F5')
            for j in range(16):
                d.rectangle((69*j,0,69*j+68,239),fill=cols[j%5])
            for x,s in ((316,'Onigiri'),(771,'Burger')):
                face=_font(rounded,105)
                a,b,c,e=face.getbbox(s)
                d.text((x-(a+c)/2,119-(b+e)/2),s,font=face,fill='#231E20',
                       stroke_width=8,stroke_fill='white')
            d.ellipse((513,72,589,148),fill='white',outline='#252126',width=5)
            d.polygon(((528,101),(537,92),(551,99),(564,92),(574,101),(570,113),(551,130),(531,113)),fill='#EE7194')
            for j,a in enumerate(('white','#EF567A','#FFAE39','#F9D651','white')):
                r=64-j*9
                d.arc((988-r,153-r,988+r,153+r),180,360,fill=a,width=10)
        elif key=='fresh':
            text(344,118,'FRESH',131,'#F8F8D7',rounded,457)
            text(780,147,'Juice & Healthy Foods',43,'#F6F7DE',rounded,393)
        elif key=='king':
            d.ellipse((103,33,287,211),fill='#F2E3CB')
            d.chord((114,47,276,169),200,340,fill='#EC8731')
            d.chord((114,77,276,198),20,160,fill='#EC8731')
            text(195,103,'BURGER',42,'#BB3019',bold,156)
            text(195,143,'KING',57,'#BB3019',bold,143)
            text(648,120,caption,101,cream,bold,681)
        elif key=='washoku':
            text(442,118,'和',154,'#222328',JAPANESE)
            text(652,118,'食',154,'#222328',JAPANESE)
            d.ellipse((471,59,617,186),fill='#D9221B')
            d.ellipse((499,84,584,161),outline='white',width=7)
            for y in (110,121):
                d.line((531,y,655,y+15),fill='white',width=5)
            d.ellipse((707,149,732,174),fill='#D4201E')
        elif key in ('kansai','japan'):
            text(546,90,caption.split('  ')[0],89,'#EBF8F8',narrow)
            text(546,165,'関西旅日記',52,'#EAF6F7',JAPANESE)
        elif key=='sakura':
            for r in (67,46,26):
                d.arc((122-r,124-r,122+r,124+r),188,349,fill=cream,width=8)
            for y in (119,145,171):
                d.line((62,y,188,y),fill=cream,width=6)
            text(413,118,'Cafe & Bar',93,cream,rounded,436)
            text(675,118,'和',77,cream,JAPANESE)
            text(883,118,'SAKURA',75,cream,LATIN,303)
            d.line((56,197,1034,197),fill=cream,width=6)
        elif key=='dior':
            text(545,121,'DIOR',178,'#251F1D',FACES['serif'])
        elif key=='tech':
            d.ellipse((104,65,221,182),fill='#F4AF44')
            text(268,115,'J',146,WHITE,FACES['serif'])
            text(411,128,'APAN',96,WHITE,FACES['serif'],219)
            text(585,113,'T',143,WHITE,FACES['serif'])
            text(721,128,'ECH',96,WHITE,FACES['serif'],168)
            d.polygon(((832,158),(868,137),(891,90),(944,91),(976,140),(1002,158)),fill='#09B0CF')
            d.polygon(((884,105),(891,90),(944,91),(955,112),(938,105),(931,114),(915,102),(899,111)),fill='white')
        elif key=='soup':
            for j,c in enumerate(('#F5C32B','#78458D','#C5542F','#EBECE2','#1D7351')):
                def tip(k):
                    a=-pi*.5+4*pi*k/5
                    return (304+92*cos(a),132+92*sin(a))
                d.line((tip(j),tip(j+1)),fill=c,width=13)
            text(659,124,'STAR SOUP',131,'#393230',narrow,482)
        elif key=='ippin':
            text(546,121,caption,122,cream,JAPANESE)
            for y in (46,195):
                d.line(((142,y+3),(341,y-6),(568,y+3),(786,y-4),(955,y+3)),fill='#EECD93',width=6)
        elif key=='wolf':
            text(392,119,'WOLFGANG PUCK',86,WHITE,FACES['sans'],651)
            text(886,126,'KITCHEN COUNTER',37,'#E8D3C8',LATIN,293)
        elif key=='jade':
            for s in (59,48):
                d.rounded_rectangle((132-s,120-s,132+s,120+s),radius=9,outline='#D3C5A6',width=4)
            d.arc((93,83,174,154),48,318,fill=cream,width=9)
            text(497,120,caption,83,'#EDF4FF',FACES[style],571)
            text(920,95,'La Mian Xiao Long Bao',25,'#E9F4F6',LATIN,236)
            text(918,137,'翡翠拉麺小籠包',35,'#E9F4F6',JAPANESE,226)
        elif key=='tully':
            d.ellipse((54,35,223,204),fill='#193C32',outline='#C0AB77',width=7)
            d.ellipse((73,55,206,186),outline='#C0AB77',width=3)
            for dx in (-21,0,21):
                d.line((137+dx,70,140+dx,90),fill='#C9422E',width=7)
            text(139,110,'TULLY’S',32,WHITE,LATIN,130)
            text(139,145,'COFFEE',26,WHITE,LATIN,113)
            text(637,120,caption,94,cream,FACES['serif'],780)
        else:
            raise ValueError('Unassigned apron sign '+caption)
        sheet.paste(tile.resize((364,80),Image.Resampling.LANCZOS),(364*(i%4),80*(i//4)))
    return sheet


def menus():
    """Illustrated food samples, without inferred prices or reservations."""
    plate='#FCF1D8'
    base=('#E8E3C9','#F6D69B','#40332D','#2F383C','#DBC7A1','#EDE2CB','#441E20','#293829')
    sheet=Image.new('RGB',(832,232))
    for i,bg in enumerate(base):
        im=Image.new('RGB',(624,348),bg)
        d=ImageDraw.Draw(im)
        rng=Random(i+322)
        def oval(x,y,r,h,c):
            d.ellipse((x-r,y-h,x+r,y+h),fill=c)
        def cup(x,y,body,liquid):
            d.polygon(((x-69,y-105),(x+69,y-105),(x+51,y+85),(x-51,y+85)),fill=body)
            oval(x,y+85,51,13,body)
            oval(x,y-105,73,28,plate)
            oval(x,y-104,64,22,liquid)
        def rice(x,y,r):
            oval(x,y+6,r,r*.69,'#DBC7A5')
            oval(x,y,r,r*.69,'#F9F1DF')
            for n in range(180):
                a=rng.random()*pi*2
                q=r*.88*sqrt(rng.random())
                oval(x+q*cos(a),y+q*.69*sin(a),4,3,rng.choice(('#E2D2B8','#FFFFFF')))
        def ramen(x,y,r):
            oval(x,y+13,r,r*.787,'#8D5E3C')
            oval(x,y,r,r*.796,plate)
            oval(x,y,r*.877,r*.681,'#BF6727')
            for n in range(27):
                a=rng.random()*pi*2
                q=r*.59*sqrt(rng.random())
                px=x+q*cos(a)
                py=y+q*.68*sin(a)
                d.arc((px-32,py-23,px+32,py+23),n*50,n*50+291,fill='#E7B85F',width=5)
            for j in (-1,0,1):
                oval(x+j*.35*r,y-.135*r,.178*r,.118*r,'#915038')
                oval(x+j*.35*r,y-.15*r,.153*r,.087*r,'#CB7D4B')
            for n in range(70):
                gx=x+rng.gauss(0,.17*r)
                gy=y+rng.gauss(-.20*r,.085*r)
                d.ellipse((gx-6,gy-3,gx+6,gy+3),outline=rng.choice(('#405928','#93A139','#CACC58')),width=3)
        if i==0:
            for j,c in enumerate(('#A7B852','#EB8C35','#CC5347')):
                x=154+j*144
                d.line((x,131,x+41,34),fill='#6F8738',width=8)
                cup(x,189,c,c)
                oval(x,190,39,34,plate)
                d.arc((x-22,176,x+22,203),0,180,fill=c,width=7)
            for j in range(4):
                x=481+j*21
                oval(x,276,34,34,'#ED803E')
                oval(x,270,30,30,'#F9B757')
        elif i in (1,3):
            for x,y in ((185,180),(430,214)):
                oval(x,y+88,123,33,'#643C25')
                bun='#DB8F3E'
                if i==3:
                    rice(x,y+63,112)
                else:
                    oval(x,y+69,111,36,bun)
                for j,c in enumerate(('#733B2A','#F4C439','#A94124','#659B36')):
                    yy=y+39-j*19
                    oval(x,yy,117,27,c)
                    for a in range(17):
                        oval(x+rng.randint(-101,101),yy+rng.randint(7,26),17,9,c)
                if i==3:
                    rice(x,y-57,105)
                    d.polygon(((x-39,y+80),(x+26,y+81),(x+57,y-135),(x-30,y-127)),fill='#292D20')
                else:
                    oval(x,y-68,113,66,bun)
                    for a in range(51):
                        oval(x+rng.randint(-75,75),y+rng.randint(-115,-56),6,3,plate)
        elif i==2:
            d.rounded_rectangle((41,42,582,306),22,fill='#201F19',outline='#C69862',width=6)
            rice(155,197,91)
            oval(389,157,150,111,plate)
            for a in range(3):
                for j in range(6):
                    oval(311+a*74+4*j,208-21*j,23,26,rng.choice(('#C88B3A','#DB9F49','#D7AC56')))
                d.line((331+a*74,96,361+a*74,54),fill='#C65B2D',width=17)
            ramen(518,255,58)
        elif i==4:
            rice(468,215,108)
            ramen(234,173,188)
        elif i==5:
            d.rounded_rectangle((61,93,563,261),44,fill='#B76C2F')
            d.rounded_rectangle((72,108,552,246),39,fill='#D74724')
            for j in range(6):
                x=121+75*j
                oval(x,178+9*(j%2),36,50,plate)
                oval(x+26,154,17,32,'#438245')
                d.line((x+25,127,x+28,175),fill='#6EA14A',width=3)
        elif i==6:
            ramen(430,162,142)
            for r,c in ((146,'#935D30'),(133,'#DEAC62'),(119,'#955F3A')):
                oval(201,195,r,r*.83,c)
            for x,y in ((150,162),(244,165),(198,236)):
                oval(x,y,43,40,'#F2D7A1')
                for j in range(8):
                    a=j*pi*.25
                    d.line((x,y,x+32*cos(a),y+33*sin(a)),fill='#D3AE73',width=5)
        else:
            cup(218,196,'#875632','#643F2A')
            cup(400,173,'#E8CB9E','#723C25')
            for j in range(6):
                d.arc((344+7*j,49+3*j,456-7*j,87-3*j),25,320,fill=plate,width=3)
            for j in range(19):
                x,y=rng.randint(420,557),rng.randint(245,290)
                oval(x,y,16,9,'#89503E')
                d.line((x-12,y+3,x+12,y-2),fill='#422324',width=3)
        sheet.paste(im.resize((208,116),Image.Resampling.LANCZOS),(i%4*208,i//4*116))
    return sheet


def items():
    """Shirt prints, technology cartons, confectionery sleeves and wall panels."""
    sheet=Image.new('RGB',(512,480))
    for i,bg in enumerate(('#F7F3EC','#DDE2EB','#FAD36C','#F9F3D5',
                           '#D6E8E9','#23242D','#C8CED2','#DCD6C8',
                           '#B43831','#82A277','#284675','#E3B965',
                           '#364657','#527795','#EFE2C6','#D0AD81',
                           '#F1ECE1','#F1ECE1','#252531','#312828')):
        im=Image.new('RGB',(384,288),bg)
        d=ImageDraw.Draw(im)
        if i<2:
            _title(d,(192,70),'OSAKA' if not i else 'UT',76,'#C32831',LATIN)
            for j in range(11):
                x=28+j*30
                h=39+61*abs(sin(17*j+i))
                d.rectangle((x,233-h,x+25,233),fill='#253447')
                for k in range(4):
                    d.line((x+6,230-k*8,x+17,230-k*8),fill=bg,width=3)
        elif i<4:
            for k in (0,1):
                x=111+162*k
                d.ellipse((x-42,41,x+42,123),fill='#734932')
            d.ellipse((88,56,296,250),fill='#AF7751')
            d.ellipse((140,138,244,229),fill='#F7E6CE')
            for x in (145,238):
                d.ellipse((x-9,113,x+9,135),fill='#221E1A')
            d.ellipse((178,154,207,177),fill='#392C29')
            if i==3:d.pieslice((89,29,295,148),180,360,fill='#CE3A36')
        elif i==4:
            for s in (-1,1):
                x=192+72*s
                d.rounded_rectangle((x-16,100,x+16,234),13,fill='#F7FAFF')
                d.ellipse((x-42,65,x+42,149),fill='white')
                d.ellipse((x+26*s-9,92,x+26*s+9,120),fill='#3E4F57')
        elif i==5:
            d.arc((91,42,293,242),163,377,fill='#ACB5BE',width=20)
            for x in (107,277):
                d.rounded_rectangle((x-33,122,x+33,234),21,fill='#7A8A9B',outline='#DEE1E4',width=6)
        elif i==6:
            d.rounded_rectangle((55,71,329,230),19,fill='#353941')
            d.rectangle((115,49,223,73),fill='#272726')
            for r,c in ((71,'#151819'),(63,'#73898F'),(58,'#24292D'),(33,'#364958'),(22,'#1F262A')):
                d.ellipse((204-r,144-r,204+r,144+r),fill=c)
        elif i==7:
            d.rounded_rectangle((146,19,238,269),21,fill='#48392F')
            d.ellipse((104,56,280,232),fill='#223142',outline='#B9996E',width=13)
            d.line((145,110,192,144,243,112),fill='white',width=6)
        elif i==8:
            for j in range(9):
                cx,cy=48+144*(j%3),46+101*(j//3)
                for k in range(5):
                    x,y=cx+23*cos(k*2*pi/5),cy+23*sin(k*2*pi/5)
                    d.ellipse((x-15,y-15,x+15,y+15),fill='#D4AA76')
            d.rectangle((136,0,248,288),fill='#F8EDDC')
            d.ellipse((158,112,226,180),fill='#B43B2C')
        elif i==9:
            for k in range(7):
                for j in range(6):
                    x,y=84*j-42*(k%2),45*k+29
                    for r in (17,28,39):
                        d.arc((x-r,y-r,x+r,y+r),180,360,fill='#DCD9A7',width=4)
            d.rectangle((0,111,384,177),fill='#F7EADC')
            d.polygon(((146,144),(192,114),(238,144),(192,174)),fill='#946438')
        elif i==10:
            for k in range(24):
                d.line((k*19,281,k*19-72,191),fill='#44689A',width=5)
            for x,y,r in ((116,108,88),(257,195,66),(299,58,32)):
                for k in range(6):
                    a=k*pi/3
                    d.line((x,y,x+r*cos(a),y+r*sin(a)),fill='#F4F0D7',width=7)
                    for s in (-1,1):
                        u,v=x+.54*r*cos(a),y+.54*r*sin(a)
                        d.line((u,v,u+.38*r*cos(a+s*.944),v+.38*r*sin(a+s*.944)),fill='#F4F0D7',width=5)
        elif i==11:
            d.rectangle((0,27,384,261),fill='#F7E9BE',outline='#B57F43',width=6)
            for j in range(3):
                x,y=114+j*76,137+24*(j%2)
                d.ellipse((x-64,y-64,x+64,y+64),fill='#BA6E38',outline='#764129',width=6)
                d.ellipse((x-51,y-51,x+51,y+51),fill='#E7AB64')
                for k in range(8):
                    u,v=x+33*cos(k*pi/4),y+33*sin(k*pi/4)
                    d.ellipse((u-7,v-7,u+7,v+7),fill='#844429')
        elif i==12:
            for j in range(21):
                d.arc((-72+j*3,21+j*4,233-j,318-j),197,385,fill='#E9DCC2',width=5)
            for j in range(5):
                d.arc((-96,155+25*j,438,349+21*j),180,339,fill='#CAC1AB',width=9)
        elif i==13:
            d.polygon(((0,282),(169,67),(220,76),(384,246),(384,288)),fill='#A84D32')
            d.polygon(((115,135),(169,67),(220,76),(276,134),(238,115),(213,141),(178,107),(153,134)),fill='#F8EBD2')
            for j in range(24):
                d.line((j*7,27+j*9,j*7+47,27+j*9),fill='#F7E1BD',width=2)
        elif i==14:
            _title(d,(192,55),'WOLFGANG',38,'#393030',FACES['sans'])
            _title(d,(192,112),'PUCK',67,'#393030',FACES['sans'])
            d.line((61,154,323,154),fill='#4E4235',width=3)
            for j in range(6):
                x=64+j*49
                y=245-6*j
                d.ellipse((x-32,y-41,x+32,y+39),fill='#CE6333')
                d.ellipse((x-23,y-28,x+23,y+27),fill='#FAE0A3')
                d.ellipse((x-21,y-31,x+7,y+6),fill='#54743C')
        elif i==15:
            d.ellipse((64,44,320,242),fill='#825833')
            d.ellipse((71,52,313,227),fill='#F4E3B7')
            for x,y in ((132,113),(232,109),(183,171)):
                d.ellipse((x-40,y-26,x+40,y+35),fill='#AE8353')
                d.ellipse((x-38,y-33,x+38,y+28),fill='#FEF7E1')
                for a in range(11):
                    angle=a*pi/5.5
                    d.line((x,y-7,x+28*cos(angle),y-7+23*sin(angle)),fill='#DABF98',width=3)
        elif i in (16,17):
            # White noren from the Washoku opening photo. Feather and waves
            # approximate the discernible ink patterns, not a named family.
            d.ellipse((16,12,368,276),fill='#232226')
            if i==16:
                for s in (-1,1):
                    x=192+57*s
                    d.line((x-68,224,x+48,66),fill=bg,width=7)
                    for k in range(7):
                        q=x-57+13*k
                        y=208-18*k
                        d.line((q,y,q-13,y-39),fill=bg,width=5)
                        d.line((q,y,q+47,y-12),fill=bg,width=5)
            else:
                for j in range(9):
                    d.arc((52+j*8,42+j*6,330-j*6,246-j*4),56,296,fill=bg,width=5)
        elif i==18:
            # Red and black souvenir display photographed in front of TASTE.
            d.polygon(((81,287),(101,192),(131,146),(209,128),(248,155),
                       (334,147),(316,185),(248,199),(225,226),(240,287)),fill='#F1E9DA')
            d.polygon(((188,177),(96,126),(162,119)),fill='#F1E9DA')
            d.ellipse((212,154,233,172),fill='#27212B')
            for s in (-1,1):
                for path in (((0,147),(26,83),(56,43),(63,21)),((35,72),(32,27)),((22,97),(72,68))):
                    d.line([(187+s*x,y) for x,y in path],fill='#F1E9DA',width=11)
        else:
            d.rectangle((8,9,376,279),fill='#38291F',outline='#B08B53',width=5)
            for j in range(3):
                x=81+112*j
                d.line((x,23,x,249),fill='#DEB384',width=7)
                for k in range(4):
                    y=30+k*43
                    d.rounded_rectangle((x-32,y,x+32,y+38),10,fill=('#C3713D','#964726','#CA986D')[(j+k)%3])
                    d.line((x-23,y+12,x+19,y+5),fill='#623321',width=5)
        sheet.paste(im.resize((128,96),Image.Resampling.LANCZOS),(128*(i%4),96*(i//4)))
    return sheet


def cross(south):
    # phase4_4 / phase4_5. At the north junction the upper-right
    # group contains two lines, not three connected gate ranges.
    entries=(('23–26',()),('27–38',('wc','access')),
             ('1–22, 101–105',('smoke','lift','access','wc'))) if south else (
             ('20–38',('access','wc','lift','smoke')),('1–14',('wc','access')),
             ('15–19',('101–105',)))
    im=Image.new('RGB',(864,218),NAVY)
    d=ImageDraw.Draw(im)
    cuts=(13,250,517,851) if south else (13,328,566,851)
    for j,(caption,icons) in enumerate(entries):
        l,r=cuts[j:j+2]
        x=l+11 if j!=2 else r-68
        symbol(im,x,31,59,('left','up','right')[j],LIME,NAVY)
        legend(d,(l+(8 if j==2 else 71),30,r-(71 if j==2 else 9),90),
               caption,52,LIME,LATIN,'center')
        if icons and icons[0]=='101–105':
            _title(d,((l+r-55)*.5,132),icons[0],42,LIME,LATIN,181)
        else:
            for k,icon in enumerate(icons):
                _amenity(im,(l+r-66*len(icons))//2+4+k*66,121,icon)
        if j:d.line((l,19,l,199),fill=LIME,width=2)
    return im


def gates(j):
    # In-store approach shot, with the Japan-style airplane pictogram
    # on a yellow panel above the line of smaller amenity stencils.
    im=Image.new('RGB',(608,150),'#272627')
    d=ImageDraw.Draw(im)
    symbol(im,23,18,61,'up',LIME,'#272627')
    symbol(im,93,15,69,'departure',LIME,'#272627')
    _title(d,(228,37),'搭乗口',28,LIME,JAPANESE,112)
    _title(d,(213,67),'Gates',19,MILK,LATIN,97)
    _title(d,(429,50),'1–38, 101–105',33,LIME,LATIN,244)
    for n,key in enumerate(('wc','access','lift','smoke')):
        inset=Image.new('RGB',(58,58))
        _amenity(inset,0,0,key)
        im.paste(inset.resize((35,35),Image.Resampling.LANCZOS),(96+n*48,94))
    labels=(('ラウンジ','Lounge'),('搭乗口','Gates'),('ウイングシャトル','Wing Shuttle'),('中央広場','PLAZA'))
    ja,en=labels[j]
    _title(d,(419,102),ja,18,MILK,JAPANESE,215)
    _title(d,(419,125),en,16,MILK,THIN,208)
    return im


def terminal(index):
    # Retail touchscreens. Prices, customer particulars and reservations
    # are intentionally absent. Boxes and packs act as product selectors.
    im=Image.new('RGB',(180,312),'#F7F3EA')
    d=ImageDraw.Draw(im)
    tint=('#85423E','#304C64','#964E32')[index]
    d.rectangle((0,0,180,51),fill=tint)
    _title(d,(90,18),'KIX  DUTY FREE',19,WHITE,LATIN,157)
    _title(d,(90,37),'商品を選ぶ',13,WHITE,JAPANESE,151)
    for j in range(6):
        x=9+(j%2)*82
        y=60+(j//2)*70
        d.rectangle((x,y,x+77,y+64),fill=WHITE)
        col=('#8E3942','#C8AF76','#2F4371','#E1BD98','#706855','#E68839')[(j+index)%6]
        d.rectangle((x+13,y+12,x+62,y+44),fill=col)
        d.rectangle((x+14,y+9,x+60,y+38),fill='#E7D8AF' if (index+j)%2 else tint)
        d.ellipse((x+32,y+17,x+47,y+32),outline=WHITE,width=2)
        d.line((x+21,y+56,x+53,y+56),fill=tint,width=2)
    d.rounded_rectangle((9,276,171,303),5,fill=tint)
    _title(d,(90,289),'次へ     Next',15,WHITE,JAPANESE,139)
    return im


def payment():
    from counter_screens import kix,fit
    im=Image.new('RGB',(238,130),'#F2F1EF')
    fit(im,kix('#F2F1EF'),(55,28,183,75))
    _title(ImageDraw.Draw(im),(119,97),'D U T Y   F R E E',17,'#141B4A',THIN,210)
    return im


def identity():
    # The shop has a separate sign with stacked DUTY/FREE. Preserve those
    # paths, including the internal contours in D and R, at the entrance.
    # https://www.kixdutyfree.jp/on/demandware.static/Sites-KixDutyFree-Site/-/default/dw53fb4db2/images/logo.svg
    from xml.etree import ElementTree as ET
    import fitz
    from counter_screens import fit
    source=Path(__file__).resolve().parents[2]/'Assets'/'Source'/'KIXDutyFree.svg'
    root=ET.fromstring(source.read_bytes())
    paths=list(root.iter('{http://www.w3.org/2000/svg}path'))
    if len(paths)!=15:raise ValueError('Unexpected KIX DUTY FREE sign')
    dark='#6D665F'
    for p in paths[4:]:p.set('fill','#FFFCF0')
    root.set('width','1422')
    root.set('height','300')
    ET.register_namespace('','http://www.w3.org/2000/svg')
    with fitz.open('svg',ET.tostring(root)) as doc:
        pix=doc[0].get_pixmap(alpha=True)
        im=Image.frombytes('RGBa',(pix.width,pix.height),pix.samples).convert('RGBA')
    plate=Image.new('RGB',im.size,dark)
    plate.paste(im,(0,0),im)
    base=Image.new('RGB',(848,98),dark)
    fit(base,plate,(161,6,687,92))
    return base


def pond(index):
    # Original koi and leaf studies. Seamless around each vertical LED,
    # partial motifs wrap on both edges. The sign surface is cylindrical.
    w,h=1536,796
    papers=('#FBF7F1','#F8F2F0','#F6F2E9','#F2F0E9')
    im=Image.new('RGB',(w,h),papers[index])
    d=ImageDraw.Draw(im,'RGBA')
    rand=Random(index+617)
    for j in range(10):
        x=rand.uniform(0,w)
        y=rand.uniform(0,h)
        for r in (100,114,130):
            for u in (-w,0,w):
                d.ellipse((x+u-1.45*r,y-r,x+u+1.45*r,y+r),outline=(94,136,152,35),width=2)
    # Black ink bloom, rose plum blossom, russet maple and bamboo leaves.
    hue=((39,31,43),(185,60,89),(185,65,32),(62,116,77))[index]
    for j in range(19):
        cx=(j*.618*w+index*83)%w
        cy=(j*347+index*69)%h
        r=rand.uniform(32,69)
        a=rand.uniform(-pi,pi)
        for off in (-w,0,w):
            x=cx+off
            if x<-100 or x>w+100:continue
            if index==0:
                for k in range(139):
                    t=a+rand.uniform(-pi,pi)
                    s=r*(.6+.125*cos(5*t+a))*rand.uniform(.36,1.23)
                    u,v=x+s*cos(t),cy+s*sin(t)
                    b=rand.uniform(.06,.47)*r
                    d.ellipse((u-b,v-b,u+b,v+b),fill=hue+(rand.randint(5,38),))
            elif index==1:
                for k in range(5):
                    t=a+2*pi*k/5
                    u,v=x+.51*r*cos(t),cy+.51*r*sin(t)
                    b=.441*r
                    d.ellipse((u-b,v-b,u+b,v+b),fill=hue+(145,))
                    d.line((x,cy,u,v),fill=(241,178,108,178),width=3)
                d.ellipse((x-6,cy-6,x+6,cy+6),fill=(221,165,82,242))
            elif index==2:
                points=[]
                for k in range(16):
                    t=a+k*pi/8
                    b=r*(.32 if k%2 else .81+.26*sin(t-a))
                    points.append((x+b*cos(t),cy+b*sin(t)))
                d.polygon(points,fill=hue+(173,))
                d.line((x,cy,x+1.28*r*cos(a-pi/2),cy+1.28*r*sin(a-pi/2)),fill=hue+(179,),width=3)
            else:
                for k in range(4):
                    t=a+k*.542
                    d.polygon([(x+r*(c*cos(t)-q*sin(t)),cy+r*(c*sin(t)+q*cos(t)))
                               for c,q in ((0,0),(.75,.107),(1.427,0),(.59,-.11))],fill=hue+(148,))
    for k in range(9):
        x=(169*k+113*index)%w
        y=(278*k+84*index+69)%h
        a=(pi*.28*k+index*1.29)%(2*pi)
        for u in (-w,0,w):
            if x+u<-152 or x+u>w+152:continue
            def p(t,q):
                # Bend the spine toward the tail.
                v=q+.0018*max(0,t)**2
                return x+u+t*cos(a)-v*sin(a),y+t*sin(a)+v*cos(a)
            pigment=((194,63,32,234),(74,76,154,222),(210,131,52,219))[(index+k)%3]
            d.polygon([p(t,q) for t,q in ((57,0),(109,-19),(99,1),(111,17))],fill=pigment)
            for j in (-1,1):
                d.polygon([p(t,q*j) for t,q in ((-31,8),(4,39),(0,10))],fill=pigment[:3]+(105,))
            outline=[p(-61+131*j/20,20*sqrt(max(0,1-(j/10-1)**2))*(1.22-j/23)) for j in range(21)]
            outline.extend(p(-61+131*j/20,-20*sqrt(max(0,1-(j/10-1)**2))*(1.22-j/23)) for j in range(20,-1,-1))
            d.polygon(outline,fill=(184,163,123,98))
            for a0,b0 in ((-43,-1),(-28,4),(3,-5),(28,1)):
                u0,v0=p(a0,b0)
                r=rand.randint(8,15)
                d.ellipse((u0-r,v0-r,u0+r,v0+r),fill=pigment)
            for j in (-1,1):
                u0,v0=p(-46,j*9)
                d.ellipse((u0-3,v0-3,u0+3,v0+3),fill=(34,34,49,194))
    return im.resize((768,398),Image.Resampling.LANCZOS)


def landscape(index,entry=False):
    # Independent flat studies for the vertical posters. Do not insert
    # a photographed campaign or reproduce a passenger's likeness.
    if entry:w,h=468,800
    else:w,h=392,688
    tints=(('#F4D3DA','#C65A81','#81324F'),('#EBE3CC','#C09669','#775F41'),
           ('#A8D3CD','#277675','#123D58'),('#D9D4E1','#8177AB','#35205C'),
           ('#F1C198','#AA5139','#35282D'),('#C2DEEA','#427AAD','#0F2856'))
    sky,haze,deep=tints[index%6]
    im=Image.new('RGB',(w,h),sky)
    d=ImageDraw.Draw(im,'RGBA')
    d.ellipse((w*.14,h*.19,w*.86,h*.19+w*.72),fill=(253,247,228,156))
    for j in range(7):
        t=.534+j*.059
        line=[(x,h*(t+.066*sin(x*.017+j*.97+index)+.045*sin(x*.008+3*index))) for x in range(w)]
        d.polygon([(0,h),*line,(w-1,h)],fill=(deep if j>=4 else haze)+('A8' if j%2 else '85'))
        d.line(line,fill='#F2DFBA99',width=2)
    for j in range(38):
        x=(j*91+index*38)%w
        y=(j*383+index*47)%h
        r=(3+j%7)*1.7
        a=j*.3
        pts=[(x+r*(u*cos(a)-v*sin(a)),y+r*(u*sin(a)+v*cos(a)))
             for u,v in ((-.83,0),(-.2,-.47),(.39,-.42),(1.13,0),(.25,.41),(-.42,.29))]
        d.polygon(pts,fill=deep+'61' if y<h*.49 else '#F9E8D980')
    names=('桜','秋','翠','宵','紅','波','梅','雲','水','霞','陽','風')
    _title(d,(w/2,h*.314),names[index],132,deep,FACES['mincho'])
    if entry:
        _title(d,(w/2,h*.084),'K I X    D U T Y   F R E E',24,deep,LATIN,w*.86)
        _title(d,(w/2,h*.836),('Beauty & Cosmetics','Japan Selection')[index],43,WHITE,FACES['serif'],w*.826)
    else:
        _title(d,(w/2,h*.093),'K A N S A I',36,deep,FACES['serif'],w*.81)
        _title(d,(w/2,h*.847),('OSAKA','KYOTO','NARA','KOBE','WAKAYAMA','SHIGA')[index%6],29,
               WHITE,FACES['sans'],w*.822)
        _title(d,(w/2,h*.906),'K A N S A I   I N T E R N A T I O N A L   A I R P O R T',13,
               WHITE,THIN,w*.822)
    return im.resize((w//2,h//2),Image.Resampling.LANCZOS)


def graphics():
    out={'lit_cases':sheet(CASES,4,280,50),'lit_wall':sheet(WALL,3,412,88),
         'media_dishes':menus(),'print_items':items(),
         'lit_promenade':promenade(),'lit_islands':sheet(ISLANDS,3,416,86),
         'lit_entry':identity(),'print_entrance_north':landscape(0,True),'print_entrance_south':landscape(1,True),
         'touch_pay':payment(),'way_cross_n':cross(False),'way_cross_s':cross(True)}
    for key,caption,w in (('cashier','Cashier',438),('pickup','Pick-up Counter',612),('liquor','Liquor',440),
                         ('tobacco','Tobacco',408),('perfume','Perfume & Cosmetics',752),('sweets','Confectionery',588)):
        out['lit_'+key]=wordmark(caption,'907960','fine',w,68)
    out['lit_lounges']=_way('ラウンジ','Lounges',0,'3F').resize((606,117),Image.Resampling.LANCZOS)
    for i,key in enumerate(('sumi','ume','maple','bamboo')):out['media_'+key]=pond(i)
    for i in range(12):out['media_info'+str(i)]=landscape(i)
    for i in range(3):out['touch_order'+str(i)]=terminal(i)
    for i,key in enumerate(('ahead','sweep','bend','exit')):out['way_'+key]=gates(i)
    for key,ja,en,badge in (
            ('north','搭乗口','Gates','1–20'),('south','搭乗口','Gates','21–38'),
            ('plaza','中央広場','PLAZA',None),('wing_n','搭乗口','Gates','1–14'),
            ('wing_s','搭乗口','Gates','27–38'),('center_n','中央広場','PLAZA','15–38'),
            ('center_s','中央広場','PLAZA','1–26'),('cross_gate_s','搭乗口','Gates','1–22'),
            ('cross_gate_n','搭乗口','Gates','20–38')):
        out['way_'+key]=_way(ja,en,0,badge).resize((596,131),Image.Resampling.LANCZOS)
    return {'shop_'+key:value for key,value in out.items()}
