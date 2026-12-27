"""Original, offline sign and shop artwork for the airside model."""
import sys
from functools import lru_cache
from pathlib import Path
from math import pi, sin, cos
from PIL import Image, ImageDraw, ImageFont
import numpy as np

# Physical desks, platform signs and the two on-board maps must agree.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Blender'))
try:
    from gate_layout import GATES
finally:
    sys.path.pop(0)

NAVY = '#241F20'
INK = '#17223a'
LIME = '#E1F579'
MILK = '#fffbee'
TYPE = Path('/System/Library/Fonts')
JAPANESE = next(TYPE.glob('*角* W6.ttc'))
LATIN = TYPE / 'Supplemental/Arial Bold.ttf'
THIN = TYPE / 'Supplemental/Arial.ttf'


@lru_cache(maxsize=100)
def _font(path, size):
    return ImageFont.truetype(str(path), size)


def _title(d, center, string, size, fill=MILK, font=LATIN, width=None):
    face = _font(font, size)
    if width and face.getlength(string) > width:
        face = _font(font, int(size * width / face.getlength(string)))
    l, t, r, b = face.getbbox(string)
    d.text((center[0] - (l+r)/2, center[1] - (b+t)/2), string, fill=fill, font=face)


def _way(ja, en, arrow=0, badge=None):
    # Side-by-side legends and pictograms share a baseline. No luminous
    # background gradient baked into the ink. See pop0_21 and pop0_00.
    from canyon_signs import symbol,legend
    im=Image.new('RGB',(832,160),NAVY)
    d=ImageDraw.Draw(im)
    symbol(im,18,29,101,{-90:'left',0:'up',90:'right'}[arrow],LIME,NAVY)
    stop=623 if badge else 807
    emblem='rail' if 'シャトル' in ja else 'departure' if '搭乗' in ja or '出発' in ja else None
    x=137
    if emblem:
        symbol(im,x,35,90,emblem,LIME,NAVY)
        x+=117
    legend(d,(x,18,stop-4,86),ja,63,LIME,JAPANESE)
    legend(d,(x,98,stop-4,140),en,34,MILK,LATIN)
    if badge:
        d.line((stop+12,21,stop+12,139),'#918B7E',2)
        legend(d,(stop+29,27,809,135),badge,67,LIME,LATIN,'center')
    return im


def _amenity(im,x,y,kind):
    # Printed stencil at 58 px on the hanging sign. White tiles, dark inks.
    from canyon_signs import symbol
    tile=Image.new('RGB',(116,116),'#D1EEEA')
    d=ImageDraw.Draw(tile)
    ink='#28282B'
    if kind=='wc':
        for i in (30,86):
            d.ellipse((i-8,12,i+8,28),fill=ink)
            for j in (-1,1):
                d.line((i+j*6,63,i+j*6,103),fill=ink,width=7)
                d.line((i+j*11,35,i+j*17,66),fill=ink,width=6)
            if i>50:d.polygon([(i-9,32),(i+9,32),(i+15,76),(i-15,76)],fill=ink)
            else:d.rectangle((i-10,32,i+10,69),fill=ink)
        d.line((57,10,57,105),ink,3)
    elif kind=='access':
        d.ellipse((35,9,54,28),fill=ink)
        d.arc((16,39,79,102),27,272,ink,7)
        d.line([(44,32),(50,61),(75,61),(91,90),(103,84)],ink,8,joint='curve')
        d.line((45,44,75,44),ink,6)
    elif kind=='smoke':
        d.rectangle((13,67,82,78),fill=ink)
        d.rectangle((88,67,94,78),fill=ink)
        d.rectangle((99,67,104,78),fill=ink)
        d.line([(100,60),(100,47),(92,40),(92,26),(84,18)],ink,5)
        d.line([(89,60),(89,50),(79,43),(79,33),(69,25)],ink,5)
    else:
        symbol(tile,0,0,116,kind,'#D1EEEA',ink)
    im.paste(tile.resize((58,58),Image.Resampling.LANCZOS),(x,y))


def _cross(to_apron):
    # Populous pop0_00 and phase4_5: opposite faces reverse directions.
    # The bus-gate legend is part of the photographed wayfinding, not a
    # simulated walkway or a claim of a particular gate being in operation.
    from canyon_signs import symbol,legend
    im=Image.new('RGB',(800,200),NAVY)
    d=ImageDraw.Draw(im)
    north=('1–20, 101–105',('lift','smoke','access','wc'))
    south=('21–38',('wc','smoke'))
    split=493 if to_apron else 307
    d.line((split,16,split,185),LIME,3)
    for left,(caption,items) in enumerate((north,south) if to_apron else (south,north)):
        start,end=(split+22,705) if left else (94,split-19)
        symbol(im,707 if left else 8,16,84,'right' if left else 'left',LIME,NAVY)
        legend(d,(start,22,end,93),caption,80,LIME,LATIN,'center')
        x=(start+end-71*len(items))//2+6
        for j,key in enumerate(items):
            _amenity(im,x+j*71,115,key)
    return im


def _card_insert(reverse):
    # Reuse the captured direction leaf, with the 1 April 2026 names
    # and different lounge types. Neither lounge interior is modelled.
    # https://www.kansai-airport.or.jp/en/node/18446
    # https://www.kansai-airport.or.jp/service/lounge/gbc-membership
    from canyon_signs import symbol,legend
    im=Image.new('RGB',(540,372),'#34343B')
    d=ImageDraw.Draw(im)
    mint='#C7E5E3'
    d.rectangle((0,0,540,68),mint)
    legend(d,(22,9,252,57),'ラウンジ',39,NAVY,JAPANESE)
    legend(d,(264,12,518,56),'Lounges    3F',35,NAVY,LATIN)
    d.line((270,87,270,351),mint,2)
    for side in (0,1):
        south=bool(side)==reverse
        x=side*270
        symbol(im,x+97,90,76,'right' if side else 'left',mint,'#34343B')
        _title(d,(x+135,208),'SOUTH' if south else 'NORTH',46,width=227)
        _title(d,(x+135,250),'LOUNGE',32,width=227)
        _title(d,(x+135,307),'メンバーシップ' if south else 'カード会員',25,mint,JAPANESE,223)
        _title(d,(x+135,335),'Membership' if south else 'Card Members',20,mint,LATIN,232)
    return im


def _clock():
    # Fixed 14:22 JST, the same instant as the historical departure display.
    im=Image.new('RGB',(448,448),NAVY)
    d=ImageDraw.Draw(im)
    d.ellipse((9,9,439,439),fill='#F5F0E1',outline='#716F67',width=6)
    def pt(a,r):return (224+sin(a)*r,224-cos(a)*r)
    for i in range(60):
        a=i*pi/30
        d.line((pt(a,175 if i%5==0 else 189),pt(a,200)),fill=NAVY,width=8 if i%5==0 else 3)
        if i%5==0:_title(d,pt(a,146),str(i//5 or 12),34,NAVY)
    _title(d,(224,297),'J S T',22,'#6B675E')
    for a,r,w in (((2+22/60)*pi/6,111,14),(22*pi/30,166,9)):
        d.line((pt(a,-17),pt(a,r)),NAVY,w)
    d.ellipse((213,213,235,235),fill=NAVY)
    return im.resize((224,224),Image.Resampling.LANCZOS)


def _portal(end,side):
    # Keep the information strongly hierarchical on the painted wing fascia.
    from canyon_signs import legend,symbol
    tag='NORTH' if side<0 else 'SOUTH'
    im=Image.new('RGB',(768,166),'#303237')
    d=ImageDraw.Draw(im)
    inc=1 if side<0 else -1
    arrow='right' if inc>0 else 'left'
    symbol(im,17,33,98,arrow,LIME,'#303237')
    legend(d,(130,24,416,139),end,89,LIME,LATIN,'center')
    d.line((432,25,432,140),'#847D72',2)
    legend(d,(462,24,749,89),'北ウイング' if side<0 else '南ウイング',50,MILK,JAPANESE)
    legend(d,(462,96,746,136),tag+' WING',30,'#C0D5D0',LATIN)
    return im


def _ranges(numbers):
    values=sorted(numbers)
    spans=[]
    for n in values:
        if spans and n==spans[-1][1]+1:
            spans[-1][1]=n
        else:
            spans.append([n,n])
    return ', '.join(str(a) if a==b else f'{a}–{b}' for a,b in spans)


def _sections(north):
    tag='n' if north else 's'
    return tuple(_ranges(g.number for g in GATES.values() if g.section==tag+'_'+service)
                 for service in ('mid','tip'))


def _wing_station(side,stop):
    # Branches leave separately from the same concourse. There is no
    # connecting line between Midway and End. Gold ring = current station.
    north=side<0
    im=Image.new('RGB',(880,170),NAVY)
    d=ImageDraw.Draw(im)
    color='#4bc6c8' if north else '#ff9967'
    ranges=_sections(north)
    here='#F3E060'
    _title(d,(131,55),'本館駅',41,here if not stop else MILK,JAPANESE)
    _title(d,(131,116),'Main Terminal',25,width=210)
    d.line((259,84,303,84),color,7)
    for i,(ja,en) in enumerate((('中間駅','Midway'),('先端駅','End Station'))):
        y=46+i*78
        d.line((301,84,344,y,396,y),color,7)
        _title(d,(484,y),ja,34,here if stop==i+1 else MILK,JAPANESE)
        _title(d,(622,y),en,24,width=138)
        _title(d,(787,y),ranges[i],31,LIME,width=152)
    for i,(x,y) in enumerate(((258,84),(396,46),(396,124))):
        d.ellipse((x-14,y-14,x+14,y+14),fill=here if stop==i else NAVY,
                  outline=here if stop==i else color,width=5)
        if stop==i:d.ellipse((x-6,y-6,x+6,y+6),fill='#94292B')
    return im


def _board():
    import flightboards
    return flightboards.concourse()


def _gallery(bay):
    """Two original ink-on-paper studies for the side walls of the arcade."""
    from canyon_signs import legend
    serif=TYPE/'Supplemental/Georgia.ttf'
    thin=next(TYPE.glob('*角* W3.ttc'))
    paper='#EFEADD' if bay else '#223137'
    ink='#194357' if bay else '#EAD8BB'
    accent='#BA6546' if bay else '#D78762'
    im=Image.new('RGB',(540,960),paper)
    d=ImageDraw.Draw(im)
    d.line((31,43,508,43),ink,2)
    legend(d,(32,60,465,89),'K A N S A I    /    A I R P O R T',22,ink,THIN)
    legend(d,(425,60,507,91),'01' if bay else '02',27,ink,serif,'right')
    if bay:
        d.rectangle((0,166,539,792),fill='#457B8C')
        # Stylised chart. Oblique projection of the two artificial islands
        # and the connection to Rinku. The scale is intentionally graphic.
        def point(u,v):return 214+u*.48+v*.88,472-u*.88+v*.48
        def panel(u,v,w,h,tone):
            d.polygon([point(u+s*w*.5,v+t*h*.5) for s,t in ((-1,-1),(-1,1),(1,1),(1,-1))],fill=tone)
        for row in range(-7,8):
            for i in range(14):
                x=44*i+(row%2)*22
                y=474+row*44
                d.line((x,y,x+16,y),'#6B99A1',1)
        for u,v,w,h in ((17,-54,425,86),(-19,69,399,126)):
            panel(u,v,w+5,h+5,'#AACBCC')
            panel(u,v,w,h,'#EFE6CB')
            panel(u,v-h*.5+19,w-45,23,'#B8BD93')
            panel(u,v-h*.5+19,w-60,6,'#58615C')
            panel(u+25,v+4,w-72,2,'#AF9D7D')
        for u in (6,58):panel(u,-2,13,25,'#CFC7B0')
        panel(5,66,170,10,'#324E58')
        panel(5,77,43,31,'#324E58')
        for i in range(11):panel(-138+28*i,106,19,11,'#A8A69E')
        for i in range(7):panel(-66+i*22,-36,15,8,'#A2A48C')
        for shift in (-2,2):
            d.line((point(-153+shift,106),point(-153+shift,380)),'#DCD8C3',3)
        d.ellipse((415,191,458,234),fill=accent)
        legend(d,(33,100,510,147),'Osaka Bay',51,ink,serif)
        legend(d,(34,829,510,891),'海上の空港',49,ink,thin)
        legend(d,(36,904,501,931),'OSAKA BAY      /      THE TWO ISLANDS',21,ink,THIN)
    else:
        legend(d,(32,119,510,191),'Air & Steel',65,ink,serif)
        # Receding sections and suspended truss diagonals, inspired by the
        # profile of KAN_DW_087 rather than a repeated airline ad.
        def node(k,t,dz=0):
            scale=1/(1.+k*.178)
            return (413+(t*864-534)*scale,
                    672+(80-355*sin(t*pi)**.83-104*t+dz)*scale)
        for k in range(17,-1,-1):
            truss=[node(k,i/24) for i in range(25)]
            name='#789492' if k>6 else ink
            d.line(truss,name,1 if k>=3 else 3)
            d.line([node(k,i/24,31) for i in range(25)],name,1 if k>=3 else 3)
            for j in range(24):
                p,q=node(k,j/24),node(k,(j+1)/24)
                c=node(k,(j+.5)/24,31)
                d.line((p,c,q),name,1)
                if j%3==0 and k:d.line((p,node(k-1,j/24)),'#63827E',1)
            p=node(k,0,31)
            d.line((p,node(k,0,124)),name,2)
            if k in (1,4,9):d.line([node(k,i/24,-6) for i in range(25)],accent,3)
        d.line((31,803,508,803),accent,2)
        legend(d,(33,826,502,884),'空を包む構造',45,ink,thin)
        legend(d,(35,900,510,929),'TERMINAL 1     /     SECTION    14.4 m',20,ink,THIN)
    return im


def _train_map(north,tip=False):
    # Either direction is valid: both terminus names, no through-service arrow.
    im=Image.new('RGB',(792,136),NAVY)
    d=ImageDraw.Draw(im)
    color='#4bc6c8' if north else '#ff9967'
    d.line((230,68,368,68),color,8)
    for x in (230,368):
        d.ellipse((x-13,55,x+13,81),fill=MILK,outline=color,width=4)
    _title(d,(106,44),'本館駅',38,MILK,JAPANESE)
    _title(d,(106,95),'Main Terminal',24,width=190)
    _title(d,(494,44),'先端駅' if tip else '中間駅',38,MILK,JAPANESE)
    _title(d,(494,95),'End Station' if tip else 'Midway',24,width=186)
    _title(d,(686,67),_sections(north)[tip],34,LIME,width=176)
    return im


def _packages(row):
    """Repeated packaging motifs on the narrow shelf fronts, no logos."""
    im=Image.new('RGB',(768,68),'#534939')
    d=ImageDraw.Draw(im)
    hues=(('#94baaa','#468780','#d8db9e','#efa670','#48939b','#f4b064'),
          ('#be6571','#7e7197','#d9a8ab','#cd6a7c','#454c78','#acaadf'))[row]
    for i in range(16):
        x=48*i
        ink=hues[i//3]
        d.rectangle((x+1,1,x+46,67),ink)
        d.rectangle((x+3,4,x+44,62),outline='#ead5b6',width=1)
        d.rounded_rectangle((x+8,17,x+39,48),6,fill='#fff7e4')
        d.ellipse((x+17,19,x+29,31),fill=ink)
        _title(d,(x+23,39),('茶','菓','桃','柚','京','梅')[i//3],12,ink,JAPANESE)
    return im


def _numeral(ch, height):
    # Flat sides to the zero, a diagonal 2, and an open, medium-weight
    # stroke. The fitted aspect is an estimate from pop0_00.
    font=_font(TYPE/'Supplemental/DIN Alternate Bold.ttf',800)
    face=Image.new('L',(800,860))
    ImageDraw.Draw(face).text((12,8),ch,font=font,fill=255)
    w=round((.415 if ch=='1' else .724 if ch=='2' else .734 if ch=='0' else .69)*height)
    return face.crop(face.getbbox()).resize((w,height),Image.Resampling.LANCZOS)


def _distance(coverage):
    # Six-texel band around the stencil, in atlas pixels. Initialize from
    # subpixel coverage, then propagate to axial and diagonal neighbours.
    d=np.where(coverage<.995,coverage-.5,7.).astype('f')
    for _ in range(6):
        p=np.pad(d,1,constant_values=7.)
        x=np.minimum(p[1:-1,:-2],p[1:-1,2:])
        y=np.minimum(p[:-2,1:-1],p[2:,1:-1])
        a=np.minimum(p[:-2,:-2],p[2:,2:])
        b=np.minimum(p[2:,:-2],p[:-2,2:])
        d=np.minimum(d,np.minimum(np.minimum(x,y)+1.,np.minimum(a,b)+1.414214))
    return np.maximum(d,0.)


def numbered_panel(num, digits):
    # RGB encodes signed edge distance, coverage and a soft return at
    # the lip of the cutout. Ink, diffuser and ambient light live in Metal.
    scale,w,h=4,256,206
    pieces=[digits[c] for c in str(num)]
    padding=round(.165*pieces[0].height)
    x=(w*scale-sum(c.width for c in pieces)-padding*(len(pieces)-1))//2
    face=Image.new('L',(w*scale,h*scale))
    for digit in pieces:
        face.paste(digit,(x,(h*scale-digit.height)//2))
        x+=digit.width+padding
    ink=np.asarray(face.resize((w,h),Image.Resampling.BOX),dtype='f')/255.
    dist=_distance(ink)-_distance(1.-ink)
    near=np.where((ink>.006)&(ink<.994),ink-.5,dist)
    rgb=np.stack([np.clip(.5+near/12.,0.,1.),ink,np.exp(-np.abs(near)*.79)],axis=-1)
    return Image.fromarray(np.rint(rgb*255).astype('uint8'))


def signs():
    result={}
    digits={c:_numeral(c,490) for c in '0123456789'}
    for num in range(1,39):
        result['air_gate'+str(num)]=numbered_panel(num,digits)
    for key,ja,en,arrow,badge in [
        ('gates','搭乗口','Boarding Gates',0,'15–26'),
        ('north','北ウイング','North Wing   /   Wing Shuttle',-90,'1–14'),
        ('south','南ウイング','South Wing   /   Wing Shuttle',90,'27–38'),
        ('n','北ウイング','North Wing',0,'1–14'),
        ('s','南ウイング','South Wing',0,'27–38'),
        ('rail','ウイングシャトル','Wing Shuttle',0,'3F'),
        ('back','国際線出発ロビー','International Departures',0,'4F'),
        ('main','本館','Main Terminal',0,'T1'),
        ('np','北ウイング','North Wing',0,'3F'),
        ('sp','南ウイング','South Wing',0,'3F'),
        ('down','搭乗口','Boarding Gates',0,'2F'),
    ]:
        result['air_'+key]=_way(ja,en,arrow,badge)
    for key,label,en,back,fg in (
        ('term','本館駅','Main Terminal',NAVY,MILK),
        ('mid','中間駅','Midway',NAVY,MILK),
        ('tip','先端駅','End Station',NAVY,MILK),
    ):
        im=Image.new('RGB',(640,132),back)
        d=ImageDraw.Draw(im)
        _title(d,(172,66),label,53,fg,JAPANESE,286)
        d.line((330,29,330,104),fg,2)
        _title(d,(483,66),en,36,fg,LATIN,266)
        result['air_'+key]=im
    for side,suffix in ((-1,'n'),(1,'s')):
        for index in range(3):
            result[f'air_map_{suffix}{index}']=_wing_station(side,index)
        for index,x in enumerate((194.4,396.,597.6)):
            ahead=_ranges(g.number for g in GATES.values() if side*g.x>x)
            result[f'air_wing_{suffix}{3-index}']=_portal(ahead,side)
    result['air_card_lounge']=_card_insert(False)
    result['air_route_services']=_card_insert(True)
    result['air_clock']=_clock()
    result['air_cross_out']=_cross(True)
    result['air_cross_in']=_cross(False)
    result['air_board']=_board()
    plate=Image.new('RGB',(512,124),NAVY)
    d=ImageDraw.Draw(plate)
    _title(d,(115,62),'搭乗口',49,LIME,JAPANESE)
    _title(d,(355,62),'Boarding',46)
    result['air_boarding']=plate
    for i in range(2):
        result['air_packs'+str(i)]=_packages(i)
    result['air_gallery_bay']=_gallery(True)
    result['air_gallery_roof']=_gallery(False)
    result['air_map_n']=_train_map(True)
    result['air_map_s']=_train_map(False)
    result['air_map_n_tip']=_train_map(True,True)
    result['air_map_s_tip']=_train_map(False,True)
    return result


if __name__ == '__main__':
    art=signs()
    print(len(art),'signs,',sum(img.width*img.height for img in art.values()),'texels')
