"""Cross-check brand masters against measured screen regions and Metal captures.

python3 -B Tests/Identity.py build/acceptance/r4/qa build/acceptance/r4/identity
Run after Checkin.py. The optional second directory holds the native pass.
Capture headerANA,headerBag,headerCA,kioskC,kioskBlue at 3024px.
The independent reference renderer is librsvg.
No network, reference photos or camera adjustments are required.
"""
from functools import lru_cache
import hashlib
from io import BytesIO
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image,ImageFilter

from Checkin import DIST,ROOT,projected,screens

SCALE=Image.Resampling.LANCZOS
ORIGINALS=ROOT/'Assets/Source/CarrierMarks'
SOURCES={
    'CA': '77f7a311b612fc1e8c145a7ceadf003cbbe9658ba66e9299026a51682524b2ec',
    'NH': '861b3429a8243977b739a366fb6f5ebec5b9026a542f6f0ebc71e577210bdefe',
    'diamond': '8389fb4d003224676e8c0b4e34be56ba8350f6bf3c60723dd09878585d3e03a1',
}

# Physical width fraction, horizontal / vertical centre in each single panel.
# The reference extents preserve vector aspect, independent of screens.fit().
DESKS={
    'D11':('NH_diamond','NH',.609,.50,.250),
    'D12':('NH_business','NH',.609,.50,.250),
    'D13':('NH','NH',.609,.50,.250),
    'D14':('NH','NH',.609,.50,.250),
    'F15':('CA_welcome','CA',.532,.301,.509),
    'F20':('CA_route','CA',.427,.50,.151),
    'F21':('CA_route','CA',.427,.50,.151),
}


@lru_cache(None)
def original(key):
    path=ORIGINALS/(key+'.svg')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=SOURCES[key]:
        raise ValueError('Unexpected source file: '+str(path))
    # Render complete source files, including the ANA website membership
    # lockup. The production cook instead separates groups before rendering.
    w=7862 if key=='NH' else 2400
    raw=subprocess.check_output(['rsvg-convert','-w',str(w),str(path)])
    im=Image.open(BytesIO(raw)).convert('RGBA')
    if key=='NH':im=im.crop((307,312,2653,910))
    alpha=im.getchannel('A')
    return alpha.crop(alpha.getbbox())


def correlation(a,b):
    x,y=(np.asarray(p,dtype=float) for p in (a,b))
    x-=x.mean()
    y-=y.mean()
    return float((x*y).sum()/max(1.,np.sqrt((x*x).sum()*(y*y).sum())))


def compare(im,code,frac,x,y,metal=False):
    alpha=original(code)
    w=round(im.width*frac)
    h=round(w*alpha.height/alpha.width)
    left=round(x*im.width-w/2)
    top=round(y*im.height-h/2)
    # Compare on a common subpixel grid. In a real photo the lightness of
    # the glass is unknown, so use normalized correlation, not exact RGB.
    roi=im.crop((left,top,left+w,top+h))
    channel=roi.getchannel('G') if code!='NH' else roi.getchannel('R')
    dark=code!='diamond'
    if dark:channel=channel.point(lambda v:255-v)
    ref=alpha.resize((w,h),SCALE)
    blur=.9 if metal else .65
    a=ref.filter(ImageFilter.GaussianBlur(blur))
    b=channel.filter(ImageFilter.GaussianBlur(blur))
    parts={'mark':correlation(a,b)}
    if code=='CA':
        # A sharp phoenix can hide both a generic italic typeface and a
        # replacement Chinese font in an aggregate error metric.
        for key,(x0,y0,x1,y1) in {'phoenix':(0,.0,.31,1.),'latin':(.32,.11,1.,.49),
                                  'calligraphy':(.32,.51,1.,.94)}.items():
            box=(round(w*x0),round(h*y0),round(w*x1),round(h*y1))
            parts[key]=correlation(a.crop(box),b.crop(box))
    return parts


def compare_rasters():
    """Use a second renderer for all flat marks. Catch CSS loss, missed
    inverse inks and missing SVG features, even on a seldom-seen panel."""
    import carrier_marks as m
    errors=[]
    names=[f.stem for f in sorted(ORIGINALS.glob('*.svg'))]
    for name in names+['JL-strip','JL-type','JL-symbol','alliance','star']:
        for reverse in ((False,True) if name in m.REVERSE and name!='diamond' else (False,)):
            bg='#FAFBFD'
            if reverse or name in ('star','alliance','diamond'):
                bg='#F67118' if name=='GK' else '#11172F'
            actual=m.mark(name,bg,reverse)
            svg,w,h=m._master(name,bg,reverse)
            data=subprocess.check_output(['rsvg-convert'],input=svg)
            ref=Image.open(BytesIO(data)).convert('RGB')
            if actual.size!=ref.size:raise ValueError(name+' changed size')
            size=(min(500,w),min(232,h))
            diff=np.abs(np.asarray(actual.resize(size,SCALE),float)-np.asarray(ref.resize(size,SCALE)))
            errors.append((diff.mean(),name))
            if diff.mean()>.5 or (diff>24).mean()>.002:
                raise ValueError((name,reverse,'renderer disagreement',diff.mean(),(diff>24).mean()))
    print(f'{len(errors)} vector and ink variants, largest mean channel difference '
          f'{max(errors)[0]:.3f}/255 ({max(errors)[1]})')


def installed(out,check):
    """Additional independent controls in the 3024-wide check-in pass.
    Camera geometry, operator order and monitor contents are held separate.
    """
    from Checkin import Bank
    import counter_machines as machines
    def sample(name,*size,**kw):
        with Image.open(out/(name+'.png')) as f:
            return projected(np.asarray(f.convert('RGB')),*size,**kw)
    for key,side,ix,token,yaw,pitch,eye,carrier,ratio,x,y in (
            ('headerANA',-1,1,'D',50,.60,(-5.20,14.99),'NH',.642,.50,.435),
            ('headerBag',1,1,'D_R',-50,.80,(4.10,15.91),'NH',.608,.50,.258),
            ('headerCA',1,0,'F_R',-50,.60,(77.20,14.99),'CA',.797,.50,.442)):
        a=np.deg2rad(yaw)
        x0=(72 if token=='F_R' else 0)+side*2.237-.172*np.sin(a)-eye[0]
        y0=17.476-.172*np.cos(a)-eye[1]
        region=sample(key,320,164,.88,.45,x0*np.cos(a)-y0*np.sin(a),
                      3.952+(1-ix)*.45,x0*np.sin(a)+y0*np.cos(a),pitch=pitch)
        check(key+' Metal',region,carrier,ratio,x,y,metal=True,minimum=.78)
    for key,blue,x,y,dim,depth,z,pitch,tilt,rows in (
            ('kioskC',False,(38,176,314,452),(34,83,132),(110,34),
             16.056-14.91,1.299,-.32,(.474,.880),('AF CI CX JL','GK KL LH NH','OZ SQ 5J')),
            ('kioskBlue',True,(26,214,402,595),(193,284,374,466),(164,58),
             16.30-15.48,1.18,-.52,(1/5**.5,2/5**.5),
             ('AF CI CX JL','GK JX KE KL','LH NH OZ SQ','5J'))):
        geom=(800,640,.40,.32) if blue else (600,428,.493,.352)
        field=sample(key,*geom,0,z,depth,pitch=pitch,tilt=tilt)
        source=machines.blue_kiosk() if blue else machines.kiosk()
        bank=Bank({c:machines.carrier_tile(c,blue) for c in ' '.join(rows).split()},(110,34))
        for v,row in enumerate(rows):
            for u,code in enumerate(row.split()):
                box=(x[u],y[v],x[u]+dim[0],y[v]+dim[1])
                piece=field.crop(box)
                error=bank.match(code,piece.resize((110,34),SCALE),.55)
                if error:raise AssertionError((key,error))
                if code=='NH':
                    for m,im in ((False,source),(True,field)):
                        check(key+(' Metal' if m else ' source'),im.crop(box),'NH',
                              .682,.50,.415 if blue else .5,metal=m,minimum=.85)
        print(key,end=' ')
        bank.report()


def run(out=None,extra=None):
    failures=[]
    def check(name,observed,*spec,metal=False,minimum=.985):
        result=compare(observed,*spec,metal=metal)
        print(name,', '.join(f'{k} {x:.4f}' for k,x in result.items()))
        for part,x in result.items():
            if x<minimum:failures.append((name,part,x))
    compare_rasters()
    cards=screens.graphics()
    for k,(token,*spec) in DESKS.items():
        raw=cards['lcd_desk_'+token]
        check(k,raw,*spec)
        if k=='D11':check('D11 status',raw,'diamond',.304,.50,.67)
        if out is None:continue
        with Image.open(out/('check'+k+'.png')) as p:
            rect=projected(np.asarray(p.convert('RGB')),320,176,.923,.508,0.,2.309,DIST)
        check(k+' Metal',rect,*spec,metal=True,minimum=.78)
        if k=='D11':
            check('D11 status Metal',rect,'diamond',.304,.50,.67,metal=True,minimum=.78)
    for tile,i,key,frac,x,y in (('D',1,'NH',.642,.50,.435),('D_R',1,'NH',.608,.50,.258),
                              ('F_R',0,'CA',.797,.50,.442)):
        stack=cards['tower_'+tile]
        cell=stack.crop((0,round(i*stack.height/3),stack.width,round((i+1)*stack.height/3)))
        check('tower '+tile,cell,key,frac,x,y,minimum=.98)
    # Two bag-drop screens carry the smaller ANA + Inspiration of JAPAN. The
    # nominal logo occupies 488/720 of a 380-pixel cell on a 900-wide LCD.
    for name in ('D19','D21'):
        args=('NH',.286,.740,.302)
        check(name,cards['lcd_desk_SBD_D'],*args,minimum=.95)
        if out is not None:
            with Image.open(out/('check'+name+'.png')) as p:
                rect=projected(np.asarray(p.convert('RGB')),320,176,.923,.508,0.,2.309,DIST)
            check(name+' Metal',rect,*args,metal=True,minimum=.78)
    if extra is not None:installed(extra,check)
    if failures:raise AssertionError(failures)
    print('Original marks retained across the desk and directory panels.')


if __name__=='__main__':
    run(*(Path(s) for s in sys.argv[1:]))
