"""Original artwork for the public transfer path. In the December 2025
KIX photo (https://honyaken.seesaa.net/article/519483890.html) the check
sign uses an inspection pictogram, five large yellow Kanji and three smaller
lines to the right. The down-route arrows follow the public renovation plans.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

FONTS=Path('/System/Library/Fonts')
JP=next(FONTS.glob('*角* W6.ttc'))
EN=FONTS/'Supplemental/Arial Bold.ttf'
ZH=FONTS/'Hiragino Sans GB.ttc'
KO=FONTS/'AppleSDGothicNeo.ttc'
INK='#231F23'
YELLOW='#EFEA24'
MINT='#C9ECD4'


@lru_cache(maxsize=32)
def font(face,h):
    return ImageFont.truetype(str(face),h)


def fit(im,rect,s,face=JP,col=YELLOW):
    # Crop to actual ink. In particular, Hangul and Latin do not share
    # the same built-in body margins.
    f=font(face,140)
    x,y,r,b=f.getbbox(s)
    glyph=Image.new('L',(r-x+8,b-y+8))
    ImageDraw.Draw(glyph).text((4-x,4-y),s,font=f,fill=255)
    x,y,r,b=rect
    glyph=glyph.crop(glyph.getbbox()).resize((r-x,b-y),Image.Resampling.LANCZOS)
    im.paste(col,rect,glyph)


def check(im):
    d=ImageDraw.Draw(im)
    d.rounded_rectangle((60,85,213,232),7,fill=YELLOW)
    # Left fence, open case, inspecting figure and peaked cap.
    d.rounded_rectangle((76,142,86,203),3,fill=INK)
    d.rounded_rectangle((89,187,139,208),2,fill=INK)
    d.polygon([(136,212),(136,175),(147,151),(117,178),(110,172),
               (145,139),(181,139),(195,153),(196,192),(187,192),
               (181,157),(181,212)],fill=INK)
    d.ellipse((150,111,174,134),fill=INK)
    d.polygon([(146,105),(173,105),(180,115),(158,116),(140,111)],INK)
    d.polygon([(103,172),(113,155),(122,162),(112,180)],INK)


def security():
    # Perspective-corrected 2025 frame. The text shares its baseline
    # group with the pictogram instead of filling the full sign height.
    im=Image.new('RGB',(1176,316),INK)
    check(im)
    fit(im,(238,103,747,217),'保安検査場')
    fit(im,(772,107,1133,164),'Security Check',EN)
    fit(im,(772,181,938,218),'安全检查区',ZH)
    fit(im,(958,181,1133,218),'보안검색장',KO)
    return im


def arrow(d,x,y,direction,col=YELLOW,r=46):
    vx,vy=direction
    points=((-1,.08),(-.72,.36),(-.21,-.158),(-.21,1),(.21,1),
            (.21,-.158),(.72,.36),(1,.08),(0,-1))
    d.polygon([(x-r*(u*vy+v*vx),y+r*(u*vx-v*vy)) for u,v in points],col)


def way(kind,turn):
    out=Image.new('RGB',(748,166),INK)
    d=ImageDraw.Draw(out)
    x=617 if turn>0 else 0
    arrow(d,65+x,83,(turn,0) if turn else (0,-1))
    x=19 if turn>0 else 142
    d.rounded_rectangle((x,24,x+118,142),5,fill=YELLOW)
    if kind=='gates':
        d.polygon([(x+13,78),(x+20,75),(x+41,86),(x+98,58),
                   (x+110,59),(x+105,67),(x+39,100)],fill=INK)
        d.polygon([(x+60,81),(x+36,55),(x+46,54),(x+78,74)],INK)
        d.line((x+16,113,x+104,113),INK,5)
        fit(out,(x+147,24,x+320,75),'搭乗口')
        fit(out,(x+347,33,x+485,77),'Gates',EN)
        fit(out,(x+147,103,x+239,136),'登机口',ZH,MINT)
        fit(out,(x+264,103,x+357,137),'탑승구',KO,MINT)
        fit(out,(x+521,66,x+579,103),'2F',EN)
    else:
        d.ellipse((x+33,38,x+61,66),INK)
        d.polygon([(x+27,41),(x+60,39),(x+68,46),(x+39,48)],INK)
        d.polygon([(x+23,108),(x+23,77),(x+38,69),(x+56,69),
                   (x+62,82),(x+89,76),(x+89,88),(x+55,94),(x+53,108)],INK)
        d.rectangle((x+17,112,x+101,121),INK)
        d.line((x+75,93,x+101,62),INK,6)
        fit(out,(x+146,20,x+349,72),'出国審査')
        fit(out,(x+147,95,x+365,137),'Immigration',EN)
        fit(out,(x+401,39,x+537,75),'出境审查',ZH,MINT)
        fit(out,(x+401,94,x+537,128),'출국심사',KO,MINT)
    return out


def landing():
    # Small, non-operative self-service illustration at the public entrance.
    im=Image.new('RGB',(146,180),'#E4EAE9')
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,145,14),'#3A7A83')
    fit(im,(42,25,104,44),'搭乗券',JP,'#21363E')
    fit(im,(18,51,128,65),'Boarding Pass',EN,'#21363E')
    d.polygon(((20,123),(77,101),(125,119),(80,152)),fill='#485C60')
    d.polygon(((27,110),(92,85),(118,102),(56,131)),fill='white',outline='#698B91')
    d.line((43,112,94,92),'#479C9A',6)
    d.rounded_rectangle((21,157,125,168),6,'#71B6AB')
    return im


def signs():
    result={'k_security':security(),'can_lcd_transfer':landing()}
    for choice,kind in [('passport','passport'),('gates','gates')]:
        result['k_'+choice]=way(kind,0)
        for sign,key in ((-1,'left'),(1,'right')):
            result['k_transfer_'+choice+'_'+key]=way(kind,sign)
    return result
