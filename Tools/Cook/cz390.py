"""Paint for the gate 20 A321neo. All art is drawn locally in RGB."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

_FONTS = Path('/System/Library/Fonts/Supplemental')
_WHITE = '#B8C5CB'
_NAVY = '#102F57'
_BLUE = '#0064A8'
_INK = '#111D30'


def _title(text, size, font, *, index=0, background=_WHITE, ink=_INK, spaced=False):
    """Fit glyph outlines to the measured paint area, leaving the edges bare."""
    w,h=size
    out=Image.new('RGB',(3*w,3*h),background)
    face=ImageFont.truetype(str(_FONTS/font),256,index=index)
    parts=text if spaced else [text]
    pitch=3*w/len(parts)
    for i,part in enumerate(parts):
        l,t,r,b=face.getbbox(part)
        mask=Image.new('L',(r-l,b-t))
        ImageDraw.Draw(mask).text((-l,-t),part,font=face,fill=255)
        width=round(pitch*(.604 if spaced else .97))
        height=round(h*(2.18 if spaced else 2.14))
        mask=mask.resize((width,height),Image.Resampling.LANCZOS)
        x=round(i*pitch)+round((pitch-width)*.5)
        out.paste(ink,(x,(3*h-height)//2,x+width,(3*h-height)//2+height),mask)
    return out.resize(size,Image.Resampling.LANCZOS)


def _kapok():
    """Draw the five separate petals and the three stamens of the fin mark.

    The fin and winglet use the same undistorted chart. In aircraft metres
    its field is 36.0..45.12 aft of the nose, 6.27..10.07 above the apron.
    """
    scale=5
    out=Image.new('RGB',(384*scale,160*scale),_BLUE)
    draw=ImageDraw.Draw(out)
    white,red='#FFFDFC','#C61635'
    def xy(x,y):
        unit=out.height/3.80
        return (round((4.917+.0284*x)*unit),round((.585+.0284*y)*unit))
    def petal(s,start,*curves):
        path=[xy(s*start[0],start[1])]
        a=start
        for b,c,d in curves:
            for j in range(1,21):
                t=j/20
                x,y=(a[i]*(1-t)**3+3*t*(1-t)**2*b[i]+3*t*t*(1-t)*c[i]+t**3*d[i]
                     for i in (0,1))
                path.append(xy(s*x,y))
            a=d
        draw.polygon(path,red)
        draw.line(path+[path[0]],white,width=round(scale*3.15),joint='curve')
    # Short filaments fan out from the central receptacle.
    for x,y in ((-14.8,10),(0,6.3),(14.8,10)):
        for w,col in ((8.4,white),(3.4,red)):
            draw.line([xy(x,y),xy(x*.82,22.5)],col,width=round(w*scale))
        for r,col in ((6.5,white),(4.0,red)):
            draw.ellipse([xy(x-r,y-r),xy(x+r,y+r)],col)
    petal(1,(-10.5,16.5),((-3.5,14),(3.5,14),(10.5,16.5)),
          ((6,19.8),(1.7,25.1),(0,30.6)),((-1.7,25.1),(-6,19.8),(-10.5,16.5)))
    for s in (-1,1):
        # Narrow inner petals touch the base. The outer scroll curls back
        # into a rounded lobe with a small gap of blue showing below it.
        petal(s,(0,70),((0,58),(0,43),(0,35)),
              ((0,20),(12,10.4),(30.4,18.5)),((19,20),(12,29),(12,41.5)),
              ((12,55),(12,65),(12,74)),((7,70),(3,68),(0,70)))
        petal(s,(11.8,74),((11.8,61),(11.8,51),(11.8,39)),
              ((11.8,24),(20,17.1),(30.8,17.1)),((40.3,17.1),(49,25),(49,37)),
              ((49,52),(29,53),(33.6,38.1)),((35.1,31.1),(25.2,29),(24.2,39.6)),
              ((23.8,51),(24.2,63),(24.2,70)),((20,70),(16,72),(11.8,74)))
    petal(1,(-24.2,64.6),((-19.3,65.2),(-13.7,69.2),(-10.7,74)),
          ((-8.6,68),(-4.1,65.8),(0,64.5)),((4.1,65.8),(8.6,68),(10.7,74)),
          ((13.7,69.2),(19.3,65.2),(24.2,64.6)),((24.2,83.8),(14.3,94),(0,94)),
          ((-14.3,94),(-24.2,83.8),(-24.2,64.6)))
    return out.resize((384,160),Image.Resampling.LANCZOS)


def _windows():
    """Inset seals and laminated cabin windows at their fuselage stations.

    The chart covers station 5.92 to 34.26 and heights 4.115 to 4.78 m.
    Its two breaks leave room for the active wing exit and rear door.
    """
    size=(1320,38)
    w,h=(n*4 for n in size)
    image=Image.new('RGB',(w,h),_WHITE)
    draw=ImageDraw.Draw(image)
    for j in range(53):
        station=6.485+j*.531
        if abs(station-18.70)<.484 or abs(station-26.82)<.629:
            continue
        x=(station-5.92)*(w-1)/28.34
        y=(4.78-4.412)*(h-1)/.665
        def pane(half_w,half_h,radius,ink,dy=0):
            a,b=half_w*w/28.34,half_h*h/.665
            draw.rounded_rectangle((x-a,y-b+dy,x+a,y+b+dy),radius*w/28.34,ink)
        # Cast alloy surround, inner seal and a quiet sky gradient. The
        # return flight is on the ground; a few shades are partly lowered.
        pane(.134,.197,.113,'#D2DDE0',.009*h/.665)
        pane(.133,.195,.112,'#7D8F9A')
        pane(.116,.177,.101,'#182735')
        pane(.101,.158,.092,'#203549')
        variation=((j*31+17)%13)-6
        for step in range(9):
            t=step/8
            top=.126-.112*t
            dy=-top*h/.665
            c=round(43+32*(1-t)+variation)
            pane(.049+.043*min(1,t*3),.022,.022,(c-15,c+3,c+18),dy)
        if j in (4,9,10,21,31,44,50):
            part={4:.038,9:.086,10:.061,21:.126,31:.055,44:.091,50:.026}[j]
            pane(.093,part,min(.078,part),'#657480',(-.143+part)*h/.665)
            pane(.087,part*.85,min(.074,part),'#929EA3',(-.143+part*.76)*h/.665)
    return image.resize(size,Image.Resampling.LANCZOS)


def signs():
    # The chart sizes include room for the cooker to pack all eight tiles
    # in a 1344 x 320 page, with 10 pixels of padding per edge.
    # On the starboard side the six characters run from the nose towards
    # the tail. Reverse their order, never the shapes of individual glyphs.
    en=Image.new('RGB',(516,62),_WHITE)
    en.paste(_title('CHINA  SOUTHERN',(508,41),'Times New Roman Bold.ttf'),(0,10))
    zh='中国南方航空'
    def name(label):
        # Whole 85 px cells keep the rendering of each glyph identical
        # on both sides, independent of order and subpixel rounding.
        return _title(label,(85*len(label),62),'Songti.ttc',index=1,spaced=True)
    return {
        'paint_cz_zh':name(zh),
        'paint_cz_zh_r':name(zh[::-1]),
        'paint_cz_en':en,
        'paint_cz_cabin':_windows(),
        'paint_cz_reg':_title('B-32M7',(168,44),'Arial Bold.ttf'),
        'paint_cz_neo':_title('AIRBUS A321neo',(188,42),'Arial Bold.ttf',
                              background=_NAVY,ink='#F2F4F3'),
        'paint_cz_gear':_title('2M7',(96,48),'Arial Bold.ttf'),
        'paint_cz_flower':_kapok(),
    }
