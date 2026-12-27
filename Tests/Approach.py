#!/usr/bin/env python3
"""python3 -B Tests/Approach.py [Assets/Cooked]   (Python 3.9+, NumPy)

Independent of station_grid. GSI experimental_bvmap tile 16/57388/26083
gives the main hall at x -99.8..99.0, y -159.3..-95.8 and T1 at -37.8.
Seamlessphoto z18 (2022 Q1) places the fascia at -83.5..-83.9, kerb at -73.7.
These are fits in the T1 grid (about 1–2 m), not surveyed coordinates.
Airport Review 90 pp.68–69 gives 18.9 m to eaves, 15 m public passage.
Closer tolerances below protect model joins and the photo-based arrangement
in forecourt.py and rail_print.py, not exact on-site measurements.
"""
import json
from pathlib import Path
import sys

import numpy as np

F = -11.7
VERTEX = np.dtype([('p','<f4',3), ('n','i1',3), ('kind','u1'), ('color','u1',4), ('uv','<u2',2)])


def require(ok, message):
    if not ok:
        raise ValueError(message)


def near(label, actual, expected, tolerance=.03):
    if not np.size(actual) or not np.allclose(actual, expected, atol=tolerance, rtol=0):
        raise ValueError(f'{label}: got {np.round(actual, 3)}, expected {np.round(expected, 3)} ±{tolerance}')


def load(folder):
    scene = json.loads((folder/'KIX.json').read_text())
    path = folder/'KIX.mesh'
    require(scene['version'] == 1 and path.stat().st_size == 24*scene['vertices'] + 4*scene['indices'], 'mesh format')
    vertices = np.memmap(path, mode='r', dtype=VERTEX, shape=scene['vertices'])
    indices = np.memmap(path, mode='r', dtype='<u4', offset=vertices.nbytes)
    parts = {}
    for g in scene['surfaces']:
        name = g['name']
        if name.startswith('traffic.'):
            continue
        for x,z,y,_ in g['instances']:
            # Only cull remote geometry. Bounds include glass and placed instances.
            low,high = g['lo'],g['hi']
            if not name.startswith(('station.road.wings','station.rooflight.')) and (
                    low[0]+x > 11.1 or high[0]+x < -11.1 or low[2]+y > 138 or high[2]+y < 20):
                continue
            i = g['first']
            a = vertices[indices[i:i+g['count']]].reshape(-1,3)
            a['p'] = (a['p'][...,[0,2,1]] + (x,y,z)) * (1,-1,1)
            a['n'] = a['n'][...,[0,2,1]] * (1,-1,1)
            parts.setdefault(name, []).append(a)
    return scene, {name: v[0] if len(v)==1 else np.concatenate(v) for name,v in parts.items()}


def continuous(label, intervals):
    end = -137.7
    for a,b in sorted(intervals):
        if a > end+.002:
            break
        end = max(end,b)
    require(end >= -20.26, f'{label} stops at y={end:.3f}')


def check(folder):
    scene, parts = load(folder)
    def faces(name, k):
        a = parts['station.'+name]
        return a[(a['kind'][:,0] & 15) == k]
    def points(name, k):
        return faces(name,k)['p'].reshape(-1,3)

    hall, brow = points('road.wings',7), points('brow',6)
    eaves = hall[:,2].max()-points('road.wings',6)[:,2].min()
    near('hall footprint', [hall[:,0].min(),hall[:,0].max(),hall[:,1].min(),hall[:,1].max()], [-99.8,99,-159.3,-95.8], 2)
    near('eaves above grade', eaves, 18.9)
    near('fascia', [np.ptp(brow[:,0]),brow[:,1].max(),brow[:,2].max()-F], [172.8,-83.7,11.75], .12)
    near('kerb', points('viaduct',6)[:,1].min(), -73.7, 1)
    for x in (-72,0,72):
        p = points(f'rooflight.{x}',3)
        near('roof light', (p.max(0)+p.min(0))[:2]/2, [x,-127.5], .5)
    walk, block = (np.array([r[:4] for r in scene[key] if abs(r[4]-F)<.001]) for key in ('walk','block'))
    near('public passage', walk[(walk[:,1]<-140)&(walk[:,3]>-97)][:,[0,2]], [[-7.5,7.5]])
    geometry = np.concatenate([a['p'] for a in parts.values()])
    lo,hi = geometry.min(1),geometry.max(1)
    def clear(label, left, right, start, end, low, high):
        hits = ((hi > (left,start,low)) & (lo < (right,end,high))).all(1)
        require(not hits.any(), f'{label} obstructed at {lo[hits][:1]}')
    clear('open sky between D/E',-4.4,4.4,-79.95,-74,F-.06,50)
    clear('split decks',-4.3,4.3,-79.95,-37.16,F-.06,F+2.96)
    floor = geometry[(abs(geometry[:,:,2]-F)<.001).all(1)]
    floor = floor[np.cross(floor[:,1]-floor[:,0],floor[:,2]-floor[:,0])[:,2]>0]
    plan = scene['stationPlan']
    near('map', [plan['eave'],plan['entrance'],*plan['public']], [brow[:,1].max(),-37,-159,-96])
    for sign,door in ((-1,'D'),(1,'E')):
        glass = points('entries.'+door,3)
        distance = glass[:,1].max()-hall[:,1].max()
        near(door+' facade', [(glass[:,0].min()+glass[:,0].max())/2,distance], [sign*7.2,69], .2)
        p = points('centerDeck',4)
        p = p[p[:,0]*sign>0]
        near(door+' bridge', [np.ptp(p[:,0]),p[:,1].min(),p[:,1].max()], [6.3,-80.3,-37])
        for x in (sign*4.65,sign*10.95):
            clear(door+' open rail',x-.08,x+.08,-79.7,-37.16,F+1.25,F+2.4)
        x = sign*5.95
        clear(door+' passage',x-.25,x+.25,-137.7,-20.25,F+.09,F+1.96)
        continuous(door+' walk', [(b,d) for a,b,c,d in walk if a<=x-.25 and c>=x+.25])
        require(not any(a<x+.25 and c>x-.25 and d>-137.7 and b<-20.25 for a,b,c,d in block), door+' blocker')
        # Intersect the actual floor triangles with three parallel vertical planes.
        for u in (x-.25,x,x+.25):
            a = floor[(floor[:,:,0].min(1)<u)&(floor[:,:,0].max(1)>=u)]
            b = np.roll(a,1,axis=1)
            cut = (a[:,:,0]<u) != (b[:,:,0]<u)
            p,q = a[cut],b[cut]
            y = p[:,1]+(u-p[:,0])*(q[:,1]-p[:,1])/(q[:,0]-p[:,0])
            continuous(door+' floor', np.sort(y.reshape(-1,2),axis=1).tolist())

    # Compare actual envelopes per fixture, independent of tessellation.
    for side in (-1,1):
        panels = points(f'yukata.{side}',8)
        for y in -79.69+4.16*np.arange(6):
            p = panels[abs(panels[:,1]-y)<1]
            require(len(p)>0, f'no pillar at {side}, {y}')
            near('pillar', (p.max(0)+p.min(0))/2, [side*7.8,y,F+1.558])
            near('woven faces', np.ptp(p,axis=0), [.632,.632,1.778])
    lanterns = np.concatenate([points(f'chochin.{i}',14) for i in (0,1)])
    ring = lanterns[abs(lanterns[:,2]-(F+2.846))<.002]
    xs = np.sort([x+d for x in (-7.8,7.8) for d in (-2.23,-1.8,-1.37,1.37,1.8,2.23)])
    ys = -81.77+.832*np.arange(30)
    bins = [np.ravel(np.column_stack((v-.08,v+.08))) for v in (xs,ys)]
    counts = np.histogram2d(*ring[:,:2].T,bins=bins)[0][::2,::2]
    require(counts.min()>0 and counts.min()==counts.max() and counts.sum()==len(ring), 'lantern spacing or missing instance')

    ads = faces('centerDeck',13)
    require(len(ads)==16, f'expected 8 rail posters, found {len(ads)} triangles')
    tiles = set()
    for direction in (-1,1):
        for y in (-78.725,-72.575):
            pair = set()
            for side in (-1,1):
                x = side*7.8-direction*3.079
                a = ads[(abs(ads['p'][:,0,0]-x)<.02)&(abs(ads['p'][:,:,1].mean(1)-y)<.6)]
                require(len(a)==2, f'rail poster at {x}, {y}')
                p,uv = a['p'],a['uv'].astype(float)
                near('poster bounds', np.abs(p-[x,y,F+.487]), [0,.855,.30], .005)
                w = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
                near('poster winding', w[:,0]*direction, 1.026)
                require((a['n'][:,:,0]*direction>120).all(), 'poster normals')
                require(((uv-uv.mean((0,1)))*(p[:,:,[1,2]]-[y,F+.487])*[direction,-1]>0).all(), 'mirrored poster')
                pair.add(tuple(uv.min((0,1))))
            require(len(pair)==1, 'D/E artwork mismatch')
            tiles.update(pair)
    require(len(tiles)==4, 'four distinct directional prints required')

    letters = faces('letters',0)
    u,v,w = letters['p'].mean(1).T
    for name,x,z,width,height in [('NANKAI',-5.4,9.743,.838,.175),('JR West',5.46,9.771,.982,.186),
                                   ('JP',0,10.12,5.23,.724),('EN',0,9.296,5.806,.494),
                                   ('Nankai mark',-5.4,10.18,.801,.571),('JR mark',5.46,10.20,1.096,.551)]:
        a = letters[(abs(u-x)<width/2)&(abs(w-F-z)<height/2)&(abs(v+83.62)<.06)]
        require(len(a) and (a['n'][:,:,1]>120).all(), f'{name}: missing or reversed station lettering')
        p = a['p'].reshape(-1,3)[:,[0,2]]
        near(name, (p.max(0)+p.min(0))/2, [x,F+z])
        near(name, np.ptp(p,axis=0), [width,height])
    print(f"Station {np.ptp(hall[:,0]):.1f}×{np.ptp(hall[:,1]):.1f} m, {eaves:.1f} m eaves, 6 lettering groups. "
          f"D/E {plan['entrance']-plan['eave']:.1f} m fascia to T1 edge, 43.3 m split, 69 m hall to T1. "
          f"{counts.size} lanterns, 12 pillars, {len(ads)//2} prints.")


if __name__ == '__main__':
    try:
        check(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'Assets/Cooked')
    except KeyError as exc:
        sys.exit(f'Approach: missing {exc}, check the cooked scene version')
    except (ValueError, OSError, IndexError) as exc:
        sys.exit(f'Approach: {exc}')
