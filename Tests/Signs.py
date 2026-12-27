"""Measure gate signs and desk LCDs on real Metal captures, not atlas pixels.

Usage: python3 Tests/Signs.py path/to/KIX.app output-directory [--existing]
Flights.py covers the large departure cards. This checks the two faces of
each pole, both desk lenses, a two-sided directory, and printed inserts.
"""
import argparse
from collections import defaultdict
import json
from math import pi
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'Tests'),str(ROOT/'Tools/Cook')]
import airside_signs
import gate_signs
from flightboards import GATES
from Flights import standardized, gate_layouts, gate_face, project

FLOOR=-11.7
SIZE=(1584,990)
# Standing views in Tests/Headless.mm. In Blender coordinates +Y faces the apron.
VIEWS={
    'gatePhoto':(-50.65,99.53,FLOOR,1.57,.107),
    'gatePole':(-50.6,101.75,FLOOR,1.42,.272),
    'gateCross':(12.42,101.24,FLOOR,pi,.497),
    'gateCrossBack':(12.42,93.73,FLOOR,0,.467),
    'wingNorthMap':(-396.,95.4,FLOOR,pi,.076),
    'airGallery':(-10.12,82.45,FLOOR,-1.570796,.066),
    'airGalleryEast':(10.12,82.45,FLOOR,1.570796,.066),
}
POLE_SIZE=(128,103)
LCD_SIZE=(82,48)


def reference(path):
    if path is None:
        root=ROOT/'References'
        catalog=root/'catalog.json'
        if catalog.exists():
            files=json.loads(catalog.read_text())['files']
            path=next((root/f['path'] for f in files if f['id']=='pop0_00'),None)
    if path is None or not path.is_file():
        raise FileNotFoundError('Missing original pop0_00. Restore References/catalog.json and '
                                'the Populous photo or pass --reference /path/to/01_pop0_00.webp')
    with Image.open(path) as im:
        if im.size!=(1920,1440):
            raise ValueError(f'Expected the uncropped 1920x1440 pop0_00, got {im.size} at {path}')
        return im.convert('RGB')


def capture(app,out,existing):
    keys=list(VIEWS)+[f'{prefix}{i:02d}' for i in range(1,39) for prefix in ('poleL','poleR','desk')]
    out.mkdir(parents=True,exist_ok=True)
    if not existing:
        with (out/'signs.log').open('w') as log:
            subprocess.run([app/'Contents/MacOS/KIX','--capture',out,'1',str(SIZE[0]),','.join(keys)],
                           stdout=log,check=True)
        # Do not let stale PNGs conceal a binary missing the pole diagnostics.
        names={line.split()[0] for line in (out/'signs.log').read_text().splitlines() if line.strip()}
    else:names=set(keys)
    missing=[key for key in keys if key not in names or not (out/(key+'.png')).is_file()]
    if missing:
        raise RuntimeError(f'Missing {len(missing)} captures including {missing[:4]}. '
                           'Use an app built with the poleL/poleR diagnostics in Tests/Headless.mm.')


def rectify(frame,corners,size):
    # Solve for the destination-to-source homography. This removes keystone
    # from both the reference photograph and the off-axis diagnostic views.
    rows=[]
    w,h=size
    for (u,v),(x,y) in zip(((0,0),(w,0),(w,h),(0,h)),corners):
        rows.extend(((u,v,1,0,0,0,-x*u,-x*v),(0,0,0,u,v,1,-y*u,-y*v)))
    transform=np.linalg.solve(rows,np.ravel(corners))
    return frame.transform(size,Image.Transform.PERSPECTIVE,transform,Image.Resampling.BILINEAR)


def panel(frame,pose,center,normal,width,height,size):
    w,h=frame.size
    if (w,h)!=SIZE:raise ValueError(f'Expected captures at {SIZE}, got {frame.size}')
    corners=[]
    for u,v in ((-.5,.5),(.5,.5),(.5,-.5),(-.5,-.5)):
        px,py=project(pose,frame.size,center,normal,u*width,v*height)
        if not (0<=px<w and 0<=py<h):
            raise ValueError(f'Panel outside the diagnostic frame at ({px:.2f},{py:.2f})')
        corners.append((px,py))
    return rectify(frame,corners,size)


def tone(image):
    a=np.asarray(image.convert('L'),dtype='f')
    a=a-a.mean()
    return a.ravel()/max(float(np.linalg.norm(a)),1e-6)


class Templates:
    def __init__(self,tiles,size,feature=tone,blur=.75):
        self.feature=feature
        self.keys=list(tiles)
        refs=[im.resize(size,Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(blur))
              for im in tiles.values()]
        self.direct=np.stack([feature(im) for im in refs])
        self.reverse=np.stack([feature(im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)) for im in refs])

    def read(self,im):
        vec=self.feature(im)
        scores=np.einsum('ij,j->i',self.direct,vec)
        mirrors=np.einsum('ij,j->i',self.reverse,vec)
        best,second=np.argsort(scores)[::-1][:2]
        peak=scores[best]
        return self.keys[best],float(peak),float(peak-scores[second]),float(peak-mirrors.max())


def code(image):
    # Flights to the same city differ only on the strip near the bottom.
    return standardized(image.crop((0,31,35,46)))


def rgb(image):
    return np.asarray(image.convert('RGB'),dtype='f')


def colors(im):
    a=rgb(im)
    r,g,b=a.transpose(2,0,1)
    ink=(r>136)&(g>145)&(r-b>76)&(g-b>79)
    y,x=np.indices(ink.shape)/np.array(ink.shape)[:,None,None]
    dark=(x>.05)&(x<.95)&(r<124)&(g<124)&(b<135)
    def median(mask):
        if mask.sum()<16:raise ValueError('Missing bright stencil or dark substrate')
        return np.median(a[mask],axis=0)
    xs=np.where(ink.mean(0)>.025)[0]
    ys=np.where(ink.mean(1)>.025)[0]
    if not len(xs) or not len(ys):raise ValueError('Missing numeral in photograph or rendered frame')
    span=np.array([xs[-1]-xs[0]+1,ys[-1]-ys[0]+1])/im.size
    return (span,median(ink&(r>195)&(g>195)),median(dark&(y>.06)&(y<.18)),
            median(dark&(y>.82)&(y<.94)))


def number_crop(frame,pose,layout,side):
    face=gate_face(layout,3.51+side*.0625,-5.955,2.913,side,0)
    return panel(frame,pose,*face,1.008,.803,POLE_SIZE)


def desk_crop(frame,layout,side):
    face=gate_face(layout,side*.74,-.047,1.49,0,-1)
    return panel(frame,layout['walk'],*face,.516,.298,LCD_SIZE)


def fixtures(frame,key):
    pose=VIEWS[key]
    if key in ('gateCross','gateCrossBack'):
        d=1 if key=='gateCross' else -1
        board='air_cross_in' if d>0 else 'air_cross_out'
        insert='air_card_lounge' if d>0 else 'air_route_services'
        yield board,panel(frame,pose,(12.60,97.64+d*.056,FLOOR+3.69),
                          (0,d),3.648,.916,(576,144))
        yield insert,panel(frame,pose,(10.071,97.64+d*.01102,FLOOR+3.69),
                           (0,d),1.332,.914,(182,126))
    if key=='wingNorthMap':
        yield 'air_wing_n2',panel(frame,pose,(-396.,88.6109,FLOOR+2.165),
                                  (0,1),4.728,1.016,(594,128))
    if key in ('airGallery','airGalleryEast'):
        side,kind=(-1,'bay') if key=='airGallery' else (1,'roof')
        yield 'air_gallery_'+kind,panel(frame,pose,(side*14.246,82.45,FLOOR+1.92),
                                        (-side,0),1.754,3.112,(140,248))


def photographic_targets(photo):
    # Outer face and overhead blade in Populous pop0_00. The fitted KIX
    # gate range differs from the period photo, so compare its colours only.
    pole=rectify(photo,[(197,416),(448,444),(448,635),(197,626)],(512,410))
    board=rectify(photo,[(969,478),(1277,327),(1277,503),(969,594)],(900,216))
    a=rgb(board)
    r,g,b=a.transpose(2,0,1)
    yellow=a[(r>189)&(g>201)&(r-b>30)]
    icons=a[(b>182)&(g>202)&(r<225)&(np.arange(216)[:,None]>112)]
    if len(yellow)<50 or len(icons)<50:raise ValueError('Expected pop0_00 direction board not found')
    return colors(pole),np.median(yellow,0),np.median(icons,0)


def read_image(path):
    with Image.open(path) as image:return image.convert('RGB')


def check(out,layouts,photo):
    art=airside_signs.signs()
    # The gate art is a distance field, not a photograph of the sign. Green
    # is the physical stencil coverage. Read the actual light from Metal.
    digits={i:art['air_gate'+str(i)].getchannel('G') for i in range(1,39)}
    poles=Templates(digits,POLE_SIZE)
    tiles={k:v for k,v in gate_signs.signs().items() if k.startswith('flight_desk_')}
    desks=Templates(tiles,LCD_SIZE,standardized)
    codes=Templates({k:v for k,v in tiles.items() if not k.startswith('flight_desk_status_')},LCD_SIZE,code)
    ref,ref_yellow,ref_icons=photographic_targets(photo)
    print('pop0_00 digit, upper paint, lower paint:',*ref[1:])
    print('pop0_00 wayfinding text and icon RGB:',ref_yellow,ref_icons)
    failures=[]
    stats=defaultdict(list)

    def require(condition,key,issue):
        if not condition:failures.append(f'{key}: {issue}')

    def identify(kind,name,crop,bank,target,minimum,gap=.02,mirror=.02):
        key,score,margin,reverse=bank.read(crop)
        stats[kind].append((score,margin,reverse))
        require(key==target and score>=minimum and margin>=gap and reverse>=mirror,name,
                f'expected {target}, saw {key}, score {score:.3f}, gap {margin:.3f}, '
                f'mirror advantage {reverse:.3f}')

    proof=Image.new('RGB',(4*268,10*164),'#525457')
    for layout in layouts:
        gate=layout['gate']
        stamp=((gate-1)%4*268,(gate-1)//4*164)
        frame=read_image(out/f'desk{gate:02d}.png')
        row=GATES.get(gate,{})
        active=row.get('status') in ('gate','final','delayed')
        for side,tag in ((-1,'L'),(1,'R')):
            name=f'pole{tag}{gate:02d}'
            pose=layout['sign' if side<0 else 'signBack']
            crop=number_crop(read_image(out/(name+'.png')),pose,layout,side)
            # The single digit 8 has a mirror-symmetric stencil. Its shape
            # can be checked, but its horizontal orientation is not observable.
            identify('numbers',name,crop,poles,gate,.82,.045,-.01 if gate==8 else .02)
            a=rgb(crop)
            mask=np.asarray(digits[gate].resize(POLE_SIZE,Image.Resampling.LANCZOS))
            v,u=np.indices(mask.shape)/np.array(mask.shape)[:,None,None]
            dark=(mask<8)&(u>.05)&(u<.95)
            ink=np.median(a[mask>246],axis=0)
            upper=np.median(a[dark&(v>.06)&(v<.18)],axis=0)
            lower=np.median(a[dark&(v>.82)&(v<.94)],axis=0)
            # A single frame cannot prove a BRDF. Check its visible result:
            # yellow cutouts, low black level and a darker recessed upper lip.
            require(max(abs(ink-ref[1]))<38 and ink[1]-lower[1]>105,name,
                    f'digit RGB {ink} on {lower}')
            require(upper.max()<76 and lower.max()<116 and (lower-upper).mean()>10,
                    name,f'paint upper/lower {upper} / {lower}')
            stats['pole RGB'].append(ink)
            stats['paint levels'].append((upper.mean(),lower.mean(),ink[1]-lower[1]))
            left=stamp[0]+(6 if side<0 else 134)
            proof.paste(crop,(left,stamp[1]+3))

            name=f'desk{gate:02d}{tag}'
            crop=desk_crop(frame,layout,side)
            proof.paste(crop,(left+23,stamp[1]+110))
            if active:
                if side<0:
                    target='flight_desk_'+row['flight']
                    # Require the right whole tile and the right flight code.
                    # Same-city flights are separated by the code crop.
                    identify('destination',name,crop,desks,target,.50,0.,.03)
                    identify('flight code',name,crop,codes,target,.50,.02,.03)
                else:
                    identify('status',name,crop,desks,'flight_desk_status_'+row['status'],.50,.02,.03)
            else:
                # Includes gate 18. CI153 remains on the large display.
                pixels=np.asarray(crop.convert('L'))[4:-4,4:-4]
                mean,sd=pixels.mean(),pixels.std()
                stats['dark screens'].append((mean,sd))
                require(mean<=45 and sd<=15,name,f'inactive screen mean {mean:.1f}, SD {sd:.1f}')
    proof.save(out/'signs-contact.png')

    # Match both the layout and the lighting. A printed insert should remain
    # legible beside the lightbox without inheriting its luminous white.
    groups={
        'directory':('air_cross_in','air_cross_out'),
        'leaf':('air_card_lounge','air_route_services'),
        'wing':tuple(k for k in art if k.startswith('air_wing_')),
        'poster':('air_gallery_bay','air_gallery_roof'),
    }
    whites=[]
    prints=[]
    for key,pose in VIEWS.items():
        frame=read_image(out/(key+'.png'))
        if key in ('gatePhoto','gatePole'):
            crop=number_crop(frame,pose,layouts[20-1],-1)
            identify('oblique',key,crop,poles,20,.82,.04,.02)
            span,ink,top,bottom=colors(crop)
            print(key,'digit, upper paint, lower paint:',ink,top,bottom)
            # The photographed outline includes the 16 mm rim on each side.
            span=span*np.array([1.008/1.04,.803/.835])
            require(max(abs(span-ref[0]))<.045,key,f'numeral coverage {span} vs {ref[0]}')
            require(max(abs(ink-ref[1]))<34 and max(abs(top-ref[2]))<30
                    and max(abs(bottom-ref[3]))<45,key,'digit/paint colour drift')
        for graphic,im in fixtures(frame,key):
            family=next(k for k,v in groups.items() if graphic in v)
            bank=Templates({k:art[k] for k in groups[family]},im.size)
            identify(family,graphic,im,bank,graphic,.80,.025,.018)
            if family=='poster':continue
            artwork=art[graphic].resize(im.size,Image.Resampling.LANCZOS)
            # An isolated wrong arrow hardly changes the full-blade score.
            # Fixed crop sizes come from fixtures(), not the camera resolution.
            regions={
                'directory':{'left':(7,9,69,75),'right':(507,9,569,75),
                             'range':(69,9,507,75),'icons':(66,78,512,130)},
                'wing':{'arrow':(6,13,94,116),'range':(104,13,312,116)}
            }
            for part,box in regions.get(family,{}).items():
                expected=artwork.filter(ImageFilter.GaussianBlur(.75)).crop(box)
                score=np.einsum('i,i->',tone(im.crop(box)),tone(expected))
                require(score>.85,graphic,f'{part} correlation {score:.3f}')
            stencil=rgb(artwork)
            r,g,b=stencil.transpose(2,0,1)
            pixels=rgb(im)
            white=np.median(pixels[(r>175)&(g>202)&(b>170)],axis=0)
            base=np.median(pixels[stencil.max(2)<80],axis=0)
            print(graphic,'pale ink and base:',white,base)
            require(base.max()<82 and white.mean()-base.mean()>76,graphic,'washed out or illegible')
            if family=='directory':
                whites.append(white.mean())
                yellow=np.median(pixels[(r>180)&(g>205)&(g-b>34)],axis=0)
                print(graphic,'illuminated range legend:',yellow)
                # The photo has reflected skylight in the mint highlights.
                # Constrain red/green, the yellow hue, and icon brightness.
                require(max(abs(white-ref_icons))<41 and max(abs(yellow[:2]-ref_yellow[:2]))<38
                        and 35<yellow[2]<yellow[1]-34,graphic,'lightbox colour drift')
            else:prints.append(white.mean())
    require(min(whites)>max(prints)+23,'wayfinding','print and lamp levels converged')
    for kind,n in (('numbers',76),('destination',16),('flight code',16),('status',16),
                   ('dark screens',44),('oblique',2),('directory',2),('leaf',2),('wing',1),('poster',2)):
        require(len(stats[kind])==n,kind,f'expected {n}, found {len(stats[kind])}')
    print('Template minima: correlation, separation, advantage over mirrored art (8 is symmetric)')
    for kind,rows in stats.items():
        if kind in ('pole RGB','paint levels','dark screens'):
            print(kind,len(rows),'min',np.round(np.min(rows,0),2),'max',np.round(np.max(rows,0),2))
        else:print(kind,len(rows),np.round(np.min(rows,0),4))
    if failures:raise AssertionError('Signs:\n'+'\n'.join(failures))
    print('Signs passed: 76 numbered faces, 32 active and 44 dark lenses, two-sided directory and print checks.')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('app',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--existing',action='store_true',help='Check previously captured frames in out')
    ap.add_argument('--reference',type=Path,help='Original uncropped pop0_00 if the catalogue is unavailable')
    args=ap.parse_args()
    app,out=args.app.resolve(),args.out.resolve()
    scene=json.loads((app/'Contents/Resources/KIX.json').read_text())
    layouts=gate_layouts(scene)
    rows={r['gate']:r for r in scene['flights']['departures'] if r['gate'] is not None}
    if rows!=GATES:raise ValueError('App flight ledger differs from the reference departure snapshot')
    try:photo=reference(args.reference)
    except (OSError,ValueError) as e:ap.error(str(e))
    capture(app,out,args.existing)
    check(out,layouts,photo)


if __name__=='__main__':
    main()
