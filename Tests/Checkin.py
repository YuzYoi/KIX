"""Read the actual desk LCDs and fixed inserts back from passenger eye height.

Usage: python3 -B Tests/Checkin.py KIX.app build/check-in [--existing].
Checkin.py tests optics and placement. Artwork.py separately inspects the
unprojected meshes, including idle monitors and angled information towers.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image,ImageFilter
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'Tools/Cook'),str(ROOT/'Tools/Blender')]
from counters import CARDS, screen_carriers, validate_sources
import counter_screens as screens
from departures_signs import number

SCALE=Image.Resampling.LANCZOS
DIST=4.545-2.3705
PITCH=.16


def projected(frame,w,h,a,b,cx,cy,depth,*,pitch=PITCH,tilt=(0.,1.)):
    """Bilinear sample of a physical plane from the normal passenger eye.
    tilt gives the uphill direction in (forward, up) coordinates.
    """
    fh,fw=frame.shape[:2]
    u=((np.arange(w)+.5)/w-.5)*a+cx
    v=(.5-(np.arange(h)+.5)/h)*b
    forward=depth+v*tilt[0]
    z=v*tilt[1]+cy-1.65
    scale=fh*.5/.67/(forward*np.cos(pitch)+z*np.sin(pitch))
    px=(fw-1)*.5+scale[:,None]*u
    py=(fh-1)*.5-(scale*(z*np.cos(pitch)-forward*np.sin(pitch)))[:,None]
    ix,iy=px.astype(int),py.astype(int)
    assert ix.min()>=0 and iy.min()>=0 and ix.max()+1<fw and iy.max()+1<fh
    sx,sy=(px-ix)[:,:,None],(py-iy)[:,:,None]
    rgb=((1-sy)*((1-sx)*frame[iy,ix]+sx*frame[iy,ix+1])+
         sy*((1-sx)*frame[iy+1,ix]+sx*frame[iy+1,ix+1]))
    return Image.fromarray(np.rint(rgb).astype('uint8'))


def feature(im):
    # High-pass and low-pass terms retain both lettering and a carrier's
    # colour field. The mask excludes a few pixels of the metal surround.
    a=np.asarray(im,dtype='f')[3:-3,3:-3,:]
    broad=np.asarray(im.filter(ImageFilter.GaussianBlur(3)),dtype='f')[3:-3,3:-3,:]
    p=(a-.90*broad).reshape(-1)
    p-=p.mean()
    return p/max(float(np.linalg.norm(p)),1.e-5)


class Bank:
    def __init__(self,tiles,size):
        self.names=list(tiles)
        self.features=np.stack([feature(im.resize(size,SCALE).filter(ImageFilter.GaussianBlur(.49)))
                                for im in tiles.values()])
        self.matches=[]

    def match(self,expected,frame,limit):
        scores=np.einsum('ij,j->i',self.features,feature(frame))
        a,b=np.argsort(scores)[::-1][:2]
        confidence,margin=float(scores[a]),float(scores[a]-scores[b])
        self.matches.append((confidence,margin))
        if self.names[a]!=expected or not (confidence>=limit and margin>.002):
            return f'{expected} read as {self.names[a]} score {confidence:.4f}, margin {margin:.4f}'
        return None

    def report(self):
        print(f'{len(self.matches)} reads, min score {min(a for a,b in self.matches):.4f}, '
              f'min separation {min(b for a,b in self.matches):.4f}')


def run(app,out,existing):
    scene=json.loads((app/'Contents/Resources/KIX.json').read_text())
    validate_sources(scene['flights']['departures'])
    rows=[(f'check{letter}{i+1+j*14:02d}',letter,i+1+j*14,k)
          for letter,pair in CARDS.items() for j,line in enumerate(pair) for i,k in enumerate(line)]
    assert len(rows)==224 and len({key for key,*_ in rows})==224
    views=scene['counterViews']
    expected=[(letter+str(n),'dep_lcd_off' if token=='-' else 'dep_lcd_desk_'+token)
              for key,letter,n,token in rows]
    assert [(code,art) for code,art,_,_ in views]==expected, 'Desk directory differs from artwork'
    assert all(list(screen_carriers(art))==codes for _,art,_,codes in views), 'Inconsistent desk search'
    # The native finder looks up distinct lit screens in first-appearance order.
    active=list(dict.fromkeys(token for *_,token in rows if token!='-'))
    graphics=screens.graphics()
    with Image.open(app/'Contents/Resources/Desks.png') as sheet:
        assert sheet.size==(8*224,((len(active)+7)//8)*124) and sheet.mode=='RGB'
        for j,token in enumerate(active):
            x,y=j%8*224,j//8*124
            card=graphics['lcd_desk_'+token].convert('RGB').resize((224,124),SCALE)
            assert sheet.crop((x,y,x+224,y+124)).tobytes()==card.tobytes(), ('Wrong UI screen',token)
        for j in range(len(active),8*(sheet.height//124)):
            x,y=j%8*224,j//8*124
            assert sheet.crop((x,y,x+224,y+124)).getextrema()==((255,255),)*3, 'Unexpected standby art'
    print(f'Finder sheet: {len(active)} matching live designs. No idle art.')
    out.mkdir(parents=True,exist_ok=True)
    if not existing:
        with (out/'imaging.log').open('w') as f:
            subprocess.run([app/'Contents/MacOS/KIX','--capture',out,'1','1344',
                            ','.join(key for key,*_ in rows)],stdout=f,stderr=subprocess.STDOUT,check=True)
    screensize=(160,88)
    displays=Bank({k:screens.desk(k) for k in sorted({k for *_,k in rows if k!='-'})},screensize)
    prefixes=Bank({k:number(k) for k in CARDS},(30,50))
    digits=Bank({n:number(str(n)) for n in range(1,29)},(51,50))
    contact=Image.new('RGB',(14*167,16*100),'#39424A')
    failed=[]
    standby=[]
    for j,(key,letter,n,k) in enumerate(rows):
        with Image.open(out/(key+'.png')) as frame:
            pixels=np.asarray(frame.convert('RGB'))
        im=projected(pixels,*screensize,.923,.508,0.,2.309,DIST)
        contact.paste(im,(j%14*167,j//14*100))
        if k=='-':
            p=np.asarray(im.convert('L'))[4:-4,4:-4]
            standby.append(float(np.percentile(p,95)))
            if standby[-1]>105:failed.append(f'{key}: standby is too bright ({standby[-1]:.2f})')
        elif problem:=displays.match(k,im,.64):failed.append(f'{key}: {problem}')
        off=(1 if n>14 else -1)*(1 if n%2 else -1)*.797
        left=projected(pixels,30,50,.119,.20,off-.1025,2.465,4.545-2.354)
        right=projected(pixels,51,50,.204,.20,off+.060,2.465,4.545-2.354)
        if problem:=prefixes.match(letter,left,.65):failed.append(f'{key} prefix: {problem}')
        if problem:=digits.match(n,right,.65):failed.append(f'{key} number: {problem}')
    contact.save(out/'desks.png')
    print('Active LCDs:',end=' '); displays.report()
    print('Letters:',end=' '); prefixes.report()
    print('Numbers:',end=' '); digits.report()
    print(f'{len(standby)} powered down, peak P95 {max(standby):.2f}/255. {len(displays.names)} active layouts.')
    if failed:
        raise AssertionError(f'{len(failed)} failures\n'+'\n'.join(failed[:30]))
    print('All 224 desk faces and both plate inserts verified on Metal.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app',type=Path)
    parser.add_argument('out',type=Path)
    parser.add_argument('--existing',action='store_true')
    args=parser.parse_args()
    run(args.app.resolve(),args.out.resolve(),args.existing)
