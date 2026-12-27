"""Verify the flight ledger, then project all 38 physical desk screens.

Each comparison uses the pixels actually resolved by Metal. Matching the
expected type layout against every possible card catches swapped numbers,
inverted UVs, unreadable glass, overdraw and a bad warp pose.
"""
import argparse
import json
from math import cos, sin, hypot
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'Tools/Cook'))
from flightboards import DATA, GATES, signs


def standardized(im):
    # Ignore a change in display black point, exposure and soft reflections.
    a=im.convert('L')
    raw=np.asarray(a,dtype='f')
    blurred=np.asarray(a.filter(ImageFilter.GaussianBlur(5)),dtype='f')
    p=(raw-.91*blurred)[3:-3,3:-3].reshape(-1)
    p-=p.mean()
    return p/max(float(np.linalg.norm(p)),1e-6)


def gate_layouts(scene):
    """Desk cameras and physical centres use metres, with yaw clockwise from +Y."""
    layouts=scene['gateLayout']
    gates=list(range(1,39))
    if [p[0] for p in scene['gateViews']]!=gates or [g['gate'] for g in layouts]!=gates:
        raise ValueError('Expected 38 ordered boarding positions and cameras')
    for g,view in zip(layouts,scene['gateViews']):
        poses=np.array([g['walk'],g['sign'],g['signBack']])
        if poses.shape!=(3,5) or not np.isfinite(poses).all() or not np.allclose(
                view[1:],g['walk'],rtol=0,atol=.0001):
            raise ValueError(f"Inconsistent cameras at gate {g['gate']}")
        x,y,z,yaw,_=g['walk']
        if not np.allclose(g['center'],(x+4.73*sin(yaw),y+4.73*cos(yaw),z),
                           rtol=0,atol=.002):
            raise ValueError(f"Desk camera does not face gate {g['gate']}")
    return layouts


def gate_face(g,dx,dy,height,nx,ny):
    """Transform a panel and its outward normal in the local desk frame.

    The front, reverse and end bays share one rigid layout. Neither the
    aircraft heading nor the oblique pole camera defines the desk axes.
    """
    x,y,z=g['center']
    u,v=g['walk'][:2]
    distance=hypot(x-u,y-v)
    s,c=(x-u)/distance,(y-v)/distance
    return (x+c*dx+s*dy,y-s*dx+c*dy,z+height),(c*nx+s*ny,-s*nx+c*ny)


def project(pose,size,center,normal,u,v):
    """Project physical offsets to image edges, before pixel-centre sampling."""
    x,y,z,yaw,pitch=pose
    cx,cy,cz=center
    nx,ny=normal
    if (x-cx)*nx+(y-cy)*ny<=0:
        raise ValueError('Diagnostic camera is behind the sign face')
    w,h=size
    dx,dy,dz=cx-x-ny*u,cy-y+nx*u,cz-z-1.65+v
    front=dx*sin(yaw)+dy*cos(yaw)
    depth=front*cos(pitch)+dz*sin(pitch)
    if np.min(depth)<=0:raise ValueError('Panel behind the diagnostic camera')
    tangent=min(.92,.67*max(1.,1.3*h/w))
    scale=h/(2*tangent*depth)
    return (w*.5+scale*(dx*cos(yaw)-dy*sin(yaw)),
            h*.5-scale*(dz*cos(pitch)-front*sin(pitch)))


def screen(frame,layout):
    center,normal=gate_face(layout,0,.174,2.812,0,-1)
    w,h=frame.size
    u,v=np.meshgrid((np.arange(224)+.5)/224,(np.arange(108)+.5)/108)
    px,py=project(layout['walk'],frame.size,center,normal,(u-.5)*2.08,(.5-v)*1.003)
    px-=.5
    py-=.5
    raw=np.asarray(frame.convert('RGB'),dtype='f')
    ix,iy=np.floor(px).astype(int),np.floor(py).astype(int)
    a=(px-ix)[:,:,None]
    b=(py-iy)[:,:,None]
    assert ix.min()>=0 and iy.min()>=0 and ix.max()+1<w and iy.max()+1<h
    interp=((1.-b)*((1.-a)*raw[iy,ix]+a*raw[iy,ix+1])+
            b*((1.-a)*raw[iy+1,ix]+a*raw[iy+1,ix+1]))
    return Image.fromarray(np.rint(interp).astype('uint8'))


def match_card(expected,im):
    vector=standardized(im)
    scores=np.einsum('ij,j->i',expected,vector)
    if not np.isfinite(scores).all():raise ValueError('Non-finite flight card comparison')
    best,other=np.argsort(scores)[::-1][:2]
    # Centred idle text can match its own reflection above the acceptance
    # threshold. Compare the same normalized pixels in all four UV orders.
    w,h=im.size
    pixels=vector.reshape(h-6,w-6)
    reversed_score=max(float(np.einsum('ij,j->i',expected,v.ravel()).max())
                       for v in (pixels[:,::-1],pixels[::-1],pixels[::-1,::-1]))
    score=float(scores[best])
    return best,score,score-float(scores[other]),score-reversed_score


def run(app,out,existing):
    log=json.loads((app/'Contents/Resources/KIX.json').read_text())
    if log['flights']!={k:v for k,v in DATA.items() if k!='sources'}:
        raise ValueError('Display ledger and app disagree')
    assert (len(DATA['departures']),len(GATES),len(DATA['international']),len(DATA['domestic']))==(21,17,19,7)
    assert GATES[20]==dict(flight='CZ390',airport='CAN',scheduled='16:00',counter='E',gate=20,status='gate')
    assert GATES[36]['estimated']=='15:35'
    assert [r['flight'] for r in DATA['departures'] if r['gate'] is None]==['HO1620','ZE916','CX565','CA858']
    layouts=gate_layouts(log)
    parked={f['flight']:f for f in log['fleet'].values()}
    assert {int(g):f['flight'] for g,f in log['fleet'].items()}=={g:f['flight'] for g,f in GATES.items()}
    traffic=log['traffic']
    assert len(parked)==17 and len(traffic)==6 and parked.keys().isdisjoint(traffic)
    records={r['flight']:r for group in ('departures','domestic','international')
             for r in DATA[group] if r['flight'] not in parked and r['flight'] not in traffic}
    assert len(records)==24 and all(r.get('model') and r.get('reg') for r in records.values())
    links=DATA['sources']['airframes']
    assert set(links)==set(records)|{'CZ390'} and len(set(links.values()))==len(links)
    assert all(f'/flight/{flight}/history/' in link for flight,link in links.items())
    assert records['NH93']['reg']=='JA610A' and records['NH93']['model']=='B763'
    assert records['TR820']['reg']=='9V-OFI' and records['NU8']['actual']=='19:42'
    # A registration comes back on a different service. A registration join
    # would wrongly send users from a historic arrival to an outbound stand.
    assert records['CZ389']['reg']==parked['CZ390']['reg']=='B-32M7'
    assert records['CX564']['reg']==traffic['CX565']['reg']=='B-HNU'
    assert records['ZE915']['reg']==traffic['ZE916']['reg']=='HL8542'
    assert traffic['LJ251']['reg']==parked['LJ236']['reg']=='HL8013'
    out.mkdir(parents=True,exist_ok=True)
    if not existing:
        views=[f'desk{i:02d}' for i in range(1,39)]
        capture_log=out/'capture.log'
        with capture_log.open('w') as f:
            subprocess.run([app/'Contents/MacOS/KIX','--capture',out,'1','1584',','.join(views)],
                           stdout=f,stderr=subprocess.STDOUT,check=True)
        captured={line.split()[0] for line in capture_log.read_text().splitlines() if line.strip()}
        missing=set(views)-captured
        if missing:raise RuntimeError(f'Missing newly captured desk views: {sorted(missing)}')
    refs=signs()
    names=list(refs)
    expected=np.stack([standardized(refs[name].resize((224,108),Image.Resampling.LANCZOS)
                                  .filter(ImageFilter.GaussianBlur(1.2))) for name in names])
    contact=Image.new('RGB',(4*230,10*114),'#22252a')
    failures=[]
    matches=[]
    for layout in layouts:
        gate=layout['gate']
        with Image.open(out/('desk%02d.png'%gate)) as frame:
            im=screen(frame,layout)
        contact.paste(im,(3+230*((gate-1)%4),3+114*((gate-1)//4)))
        key='flight_'+GATES.get(gate,{}).get('flight','idle')
        best,score,margin,upright=match_card(expected,im)
        matches.append((score,margin,upright))
        print(f'{gate:02d} expected {key:16} observed {names[best]:16} score {score:.4f} '
              f'margin {margin:.4f} upright {upright:.4f}')
        if names[best]!=key or score<.65 or margin<.02 or upright<.02:failures.append(gate)
    contact.save(out/'screens.png')
    print('38 displays, 17 assigned, 21 unassigned. Minimum correlation, margin, upright advantage:',np.min(matches,axis=0))
    if failures:raise AssertionError(f'Inspect desks {failures}')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('app',type=Path)
    ap.add_argument('out',type=Path)
    ap.add_argument('--existing',action='store_true')
    args=ap.parse_args()
    run(args.app.resolve(),args.out.resolve(),args.existing)
