"""Check the offline bake. Run as python3 -B Tests/Relief.py <Cooked> <MapTiles>."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools/Relief'))
from render import Scene, FLOORS, GUTTER, ROOF, CANOPY
import numpy as np
from PIL import Image


def navigation(j, tiles):
    """Map the authored walk/ramp network using the RoutePlan convention."""
    channel = j.get('siteMap', {}).get('channel', [0, 0, -556])[2]
    layers = defaultdict(lambda: defaultdict(list))
    for row in tiles:
        layers[row['level']][row['ppm']].append(row['bounds'])
    max_ppm = max(max(ppms) for ppms in layers.values())

    def floor_at(x, y, z):
        if y < channel:
            return 6 if z > -16.1 else 5
        if z > 40:
            return 0
        for b in j.get('winginBridges', []):
            xs, ys, zs = zip(b['sill'], b['elbow'], b['entry'])
            if (min(xs)-4 <= x <= max(xs)+4 and min(ys)-4 <= y <= max(ys)+4
                    and min(zs)-.05 <= z <= max(zs)+.05):
                return 2
        return 1 + sum(z >= (FLOORS[i]+FLOORS[i+1])/2 for i in (1,2,3))

    def check_coverage(label, x, y, z, level=None):
        if level is None:
            level = floor_at(x, y, z)
        for ppm in (1, 4, 8, 16):
            if ppm <= max_ppm:
                count = sum(l <= x < r and b <= y < t for l,b,r,t in layers[level][ppm])
                assert count == 1, (label, x, y, z, level, ppm, count)
        return level

    probes = []
    left,bottom,right,top,h = np.asarray(j['block']).reshape(-1,5).T
    for l,b,r,t,z in j['walk']:
        cx,cy = (l+r)/2, (b+t)/2
        level = check_coverage('walk', cx, cy, z)
        # Narrow diagonal landing strips approximate a single polygon, and
        # a guardrail can occupy an individual strip's centre. Probe where
        # a full 50 cm walking disc fits, away from walls and furniture.
        if min(r-l,t-b)>=.5 and not np.any((abs(h-z)<.2) &
                (left<=cx+.25)&(right>=cx-.25)&(bottom<=cy+.25)&(top>=cy-.25)):
            probes.append(('walk',level,cx,cy,z,.20))
        for x in (l, np.nextafter(r,l)):
            for y in (b, np.nextafter(t,b)):
                check_coverage('walk corner', x, y, z, level)
    for x,y,z,u,v,w,*_ in j['ramp']:
        for px,py,pz in ((x,y,z),(u,v,w)):
            level = check_coverage('ramp end', px, py, pz)
            check_coverage('ramp transition', (x+u)/2, (y+v)/2, pz, level)
    for key,_,x,y,z,*_ in j['spots']:
        level = check_coverage(key, x, y, z)
        probes.append((key,level,x,y,z,.05))
    print(f"{len(j['walk'])} walk centres and corners, {len(j['ramp'])} ramp pairs and transitions, "
          f"{len(j['spots'])} spots covered through {max_ppm} px/m")
    return probes


def geometry(cooked, scratch, tiles, hall):
    """Probe real mesh triangles at the authored foot positions, independently
    of the rasterizer. An intact roof over a spawn can hide an entire hall."""
    scene = Scene(cooked, scratch)
    # Register the eight-island strip to the exact section used by the map.
    with Image.open(hall) as plan:
        assert plan.mode=='RGB' and plan.size==(1728,240)
        reference=scene.tile(4,(-144,10,144,50),6,2)
        delta=np.abs(np.asarray(reference).astype(np.int16)-np.asarray(plan))
        assert delta.mean()<3 and np.percentile(delta,99)<14, '4F preview is stale or misaligned'
    j = scene.data
    vertices = scene.mesh[:j['vertices']*24].view('<f4').reshape(-1, 6)[:, :3]
    names = {s['first']: s['name'] for s in j['surfaces']}
    probes = navigation(j,tiles)
    for key,level,x,y,z,tolerance in probes:
        if level not in scene.batches:
            scene.prepare(level)
        rows, (l,b,r,t) = scene.batches[level]
        hit = (-1000, '')
        roof_open = level==1 and any(a<=x<c and b<=y<d for a,b,c,d in scene.openings)
        for start,count,(dx,dz,my),style,cap,_,ramps in rows[(l<=x)&(b<=y)&(r>=x)&(t>=y)]:
            if style==CANOPY or (roof_open and style==ROOF):
                continue
            for px,py,ux,uy,dh in ramps:
                cap += dh * min(1., max(0., (x-px)*ux+(y-py)*uy))
            indices = scene.indices[start:start+count].reshape(-1, 3)
            a, q, s = vertices[indices].transpose(1, 0, 2)
            d, e = q-a, s-a
            det = d[:,0]*e[:,2] - d[:,2]*e[:,0]
            visible = np.abs(det)>1.e-8
            det[~visible] = 1
            rx, ry = x-dx-a[:,0], -y-my-a[:,2]
            u = (rx*e[:,2]-ry*e[:,0])/det
            v = (ry*d[:,0]-rx*d[:,2])/det
            heights = a[:,1]+dz+u*d[:,1]+v*e[:,1]
            visible &= (u>=0)&(v>=0)&(u+v<=1)&(heights<=cap)
            if visible.any():
                hit = max(hit, (float(heights[visible].max()),names[start]))
        assert abs(hit[0]-z)<tolerance, (key, level, x, y, z, hit)
    print(f"{len(probes)} section heights on active walk surfaces and spots OK")


def pictures(folder, tiles):
    """Compare matching JPEG blocks on both sides of every shared edge."""
    edges = {}
    errors = []
    files = set()
    size = 0
    for row in tiles:
        name, box, level, ppm = (row[k] for k in ('file','bounds','level','ppm'))
        assert Path(name).name == name and name not in files, name
        files.add(name)
        size += (folder/name).stat().st_size
        x,y,r,t = box
        g = row['gutter']
        assert g == GUTTER and 0 < g <= 16
        w, h = (r-x)*ppm, (t-y)*ppm
        assert 0 < w <= 2048 and 0 < h <= 2048
        with Image.open(folder/name) as im:
            assert im.mode == 'RGB' and im.size == (w+2*g, h+2*g), name
            a = np.asarray(im)
        for key, pixels in (
                (('x',x,y,t), a[g:-g, :2*g]), (('x',r,y,t), a[g:-g, -2*g:]),
                (('y',t,x,r), a[:2*g, g:-g]), (('y',y,x,r), a[-2*g:, g:-g])):
            k = (level, ppm, *key)
            if k in edges:
                delta = np.abs(edges.pop(k).astype(np.int16)-pixels)
                errors.append((float(delta.mean()), int(delta.max()), k))
            else:
                edges[k] = pixels.copy()
    assert files == {p.name for p in folder.glob('relief_*.jpg')}
    # Allow a few JPEG rounding levels across encoder versions, but reject
    # displaced edge geometry even if the affected strip is very narrow.
    assert errors and max(errors)[0] < .05, sorted(errors)[-5:]
    assert max(p for _,p,_ in errors) <= 4, sorted(errors,key=lambda e:e[1])[-5:]
    print(f"{len(files)} RGB images, {size/2**20:.2f} MiB, {len(errors)} shared edges, "
          f"worst edge mean {max(errors)[0]:.4f}, peak {max(p for _,p,_ in errors)}/255")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cooked', type=Path)
    parser.add_argument('tiles', type=Path)
    parser.add_argument('--navigation', type=Path, help='Optional newer navigation JSON for extent checks')
    args = parser.parse_args()
    index = json.loads((args.tiles/'index.json').read_text())
    assert index['version'] == 1 and 0 < len(index['tiles']) <= 32000
    with tempfile.TemporaryDirectory(dir=args.tiles.parent) as tmp:
        geometry(args.cooked, Path(tmp), index['tiles'], args.tiles/'Hall.jpg')
    pictures(args.tiles, index['tiles'])
    if args.navigation:
        print('Checking additional navigation extents only')
        navigation(json.loads(args.navigation.read_text()), index['tiles'])
