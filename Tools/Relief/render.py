"""Build native visitor-map imagery from the cooked airport, without Blender.

    python3 -B Tools/Relief/render.py Assets/Cooked build/MapTiles

The artwork has no screen-space labels. Image centres, section cuts and all
instance translations share the simulation's metric frame (+X south, +Y apron).
The historical 13 Aug 2026 scene is authoritative for placement. Public plans
confirm level use and connections, not exact dimensions or dated occupancy.

* The live https://www.kansai-airport.or.jp/en/map and JAL's floor diagrams
  https://www.jal.co.jp/jp/en/inter/airport/kix/info/ distinguish T1 4F
  check-in, 3F immigration, 2F gates and shopping, and 1F baggage collection.
  ANA shows the two Wing Shuttle branches and international transfers:
  https://www.ana.co.jp/en/jp/guide/prepare/airport-guide/international/kix/
  The route down to gates 101–103 is described here
  https://www.kansai-airport.or.jp/faq/661
  Both bus lounges and six inclined aircraft bridges use the reconstructed
  scene footprints. See Tools/Blender/busgate.py for evidence on 104–105.
* The operator's opening photos of the extended north/south retail areas
  https://prtimes.jp/main/html/rd/p/000000391.000045236.html are archived as
  References/03_Renovation/KIX_Phase4_Opened. The warm columns, glass and
  open Canyon are visible in References/02_Engineering/DAAS/02_daas01.jpg
  https://www.daas.jp/a-img/8002-2_XGA.jpg and the layered arrangement in
  References/03_Renovation/02_T1_Phase1.pdf pp.4-5.
* https://www.jr-odekake.net/station/img/premises/0622602.pdf and the rail
  concourse photo References/04_Station/Rail/01_nankai00.jpg identify the
  2F link. https://www.kansai-airport.or.jp/access/t2 shows both 1F bus
  courts. Moving services and markers stay out of the static artwork.
* https://www.maff.go.jp/aqs/topix/attach/pdf/mizugiwa-39.pdf#page=3 separates
  T2's upper international checks from downstairs reclaim. The domestic hall
  remains on 1F. Renovation photos https://travel.watch.impress.co.jp/docs/news/2097942.html
  show the check-in lanes, seating and light wells. See t2_shell.py for GSI
  attribution and References/05_Site/01_Osaka_KIX_FY2024.pdf pp.4-5 for
  the islands. Their shorelines, building volumes, parked fleet and fixtures
  are model reconstructions. Lighting and cut heights are illustrative.
"""
import os
for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'
import ctypes as ct
import json
import re
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image

BASE = Path(__file__).resolve().parent
GUTTER = 8  # One complete 4:4:4 JPEG block; neighbours encode the same seam.
SECTION = 1.92
SITE, ROOM, PLANE, AUTO, BRIDGE, ROOF, PLANT, APRON, FIELD, CANOPY = range(10)
FLOORS = (0., -18.6, -11.7, -4.8, 0., -18.6, -13.6)
BATCH = np.dtype([('first', '<u4'), ('count', '<u4'), ('shift', '<f4', 3),
                  ('style', '<i4'), ('cap', '<f4'), ('floor', '<f4'), ('ramps', '<f4', (3,5))])


def section_profiles(data):
    """Walkable jetways have two sloping segments, the pickup stairs three.
    Matching actual ramp ends keeps the apron at grade. Missing data retains
    the exterior roof."""
    profiles = {}
    def slope(a,b,h,c,d,k):
        length2 = (c-a)**2 + (d-b)**2
        return a,b,(c-a)/length2,(d-b)/length2,k-h

    for g in data['surfaces']:
        if not g['name'].startswith('station.pickup.') or g['glass']:
            continue
        l,_,bottom = g['lo']
        r,_,top = g['hi']
        slopes = [slope(a,b,h,c,d,k) for a,b,h,c,d,k,*_ in data['ramp']
                  if l<=a<=r and l<=c<=r and bottom<=-b<=top and bottom<=-d<=top
                  and h>k and (a-c)**2+(b-d)**2 > 1.e-8]
        if len(slopes)==3:
            profiles[g['name']] = slopes

    for bridge in data.get('winginBridges', []):
        slopes = []
        for source, dest in (('entry','elbow'), ('elbow','sill')):
            x,y,z = bridge[source]
            u,v,w = bridge[dest]
            for a,b,h,c,d,k,*_ in data['ramp']:
                if (abs(h-z)<.01 and abs(k-w)<.01 and (a-x)**2+(b-y)**2<16
                        and (c-u)**2+(d-v)**2<16):
                    if (c-a)**2+(d-b)**2 < 1.e-8:
                        continue
                    slopes.append(slope(a,b,h,c,d,k))
                    break
        if len(slopes)==2:
            gate = bridge['gate']
            fixed = f'island.apron.bridge.fixed{gate}_r180'
            for name in (fixed, fixed+'.close', f'wingin.bridge.{gate}', f'wingin.lights.bridge.{gate}'):
                profiles[name] = slopes + [(0.,)*5]
    return profiles


def classify(name, level):
    floor = FLOORS[level]
    limit = 999.
    if name.startswith(('traffic.', 'people.', 'train_', 'lift.car')):
        return
    if name.startswith(('fleet.', 'island.apron.jet20', 'island.apron.cabin20')):
        return PLANE, limit, floor
    if name.startswith(('cars.', 'busgate.coach.', 'station.road.coaches',
                        'station.road.taxis', 'station.road.car')):
        if 1 <= level <= 3:
            limit = max(-14., floor + 3.7)
        return AUTO, limit, floor
    if name.startswith(('island.apron.bridge.', 'wingin.bridge.')):
        return BRIDGE, limit, -11.7
    if name == 'island.t1.kerb':
        # exterior.py builds the 4F asphalt and its lane paint in one
        # sloping mesh. Keep the road above the 2F passenger bridges.
        return APRON, (floor + SECTION if 1 <= level <= 4 else limit), floor
    if name.startswith(('island.apron.patch','island.apron.paving','island.apron.wear','air_ramp_ground')):
        return APRON, limit, floor
    if name.startswith(('station.garden', 'can.grove.', 'island.land.verge.')):
        return PLANT, limit, floor
    if name != 'station.rooflight.0' and name.startswith((
            'station.road.garage.', 'station.road.wings', 'station.aeroplaza',
            'station.rooflight.', 'station.rear.bridge', 'island.t1.podium.n')):
        # The walkable rear hall and central connector are separate meshes.
        # Keep the adjacent fixed hotel, flank bridges and car parks intact.
        return ROOF, limit, floor
    if level == 1 and name == 'station.road.shelter':
        # The boarding point is below the opaque eaves. Cut just the 1F
        # view. The glass centre is composited separately in prepare().
        return ROOM, floor + SECTION, floor
    if name.startswith(('station.road.footway', 'station.road.platform', 'station.road.shelter')):
        return SITE, limit, floor
    if name == 'island.horizon.terminal2' and level >= 5:
        # Rooftop photovoltaic arrays share the exterior batch with the apron.
        return SITE, -12.0, floor
    if name.startswith(('island.horizon.', 'island.apron.', 'island.atc.', 'island.land.',
                        'station.site', 'station.underpass.', 'station.roads', 'station.skygate', 'air_ramp_ground')):
        return SITE, limit, floor
    if name.startswith('island.field.'):
        return FIELD, limit, floor
    if level == 0 or (level >= 5) != name.startswith('t2.'):
        return ROOF, limit, floor
    # A horizontal section would end a stair before its turn. Retain the
    # treads and landing of these open shafts up to the floor above, without
    # projecting that floor's ceiling or furniture onto the lower one.
    if level == 1 and name.startswith(('curb.stairs.', 'busgate.stair.',
                                      'busgate.steps.', 'busgate.escalator.')):
        return ROOM, FLOORS[2]+.12, floor
    if level == 2 and name.startswith(('card.stair.north', 'card.stair.south')):
        # Gate 19's prayer room is directly under the upper return. Show
        # that flight on 3F, leaving the room legible from the 2F concourse.
        return ROOM, (FLOORS[2]+FLOORS[3])*.5+.12, floor
    if level == 5 and name.startswith(('t2.arr.stair.', 't2.arr.ramp.deck', 't2.arr.ramp.pickets')):
        return ROOM, FLOORS[6]+.12, floor
    if level == 6 and not name.startswith(('t2.arr.intl.shell', 't2.arr.ramp.', 't2.arr.stair.',
                                           't2.arr.health.', 't2.arr.sole.', 't2.arr.loft',
                                           't2.arr.arrivaltaxfree', 't2.arr.border.', 't2.shell.arrival')):
        # No second domestic storey. Keep 1F readable beneath the mezzanine.
        return ROOM, FLOORS[5] + SECTION, floor
    if level in (1,4) and name.startswith(('island.t1.wings', 'air_shell_', 'air_end_')):
        return ROOF, limit, floor
    if level == 3 and name.startswith(('air_shell_', 'air_liner', 'air_slats')):
        return ROOM, FLOORS[2] + SECTION, floor
    if level == 4 and name == 'station.viaduct':
        return ROOM, floor + SECTION, floor
    if name.startswith(('station.', 'aero.', 'island.aero.')) and level > 2:
        return ROOF, limit, floor
    if name.startswith(('arrc.', 'can.arcade.', 'service.')) and level == 3:
        floor = -5.
    return ROOM, floor + SECTION, floor


class Scene:
    def __init__(self, cooked, scratch):
        self.data = j = json.loads((cooked/'KIX.json').read_text())
        self.mesh = np.memmap(cooked/'KIX.mesh', dtype='u1', mode='r')
        if (j['version'] != 1 or min(j['vertices'],j['indices'])<=0 or
                max(j['vertices'],j['indices'])>0xffffffff or
                j['vertices']*24 + j['indices']*4 != self.mesh.nbytes):
            raise ValueError('Unexpected KIX mesh format or size')
        self.indices = self.mesh[24*j['vertices']:].view('<u4')
        if self.indices.max() >= j['vertices']:
            raise ValueError('Mesh index out of bounds')
        if BATCH.itemsize != 92:
            raise ValueError('Unexpected map batch layout')
        self.batches = {}
        self.profiles = section_profiles(j)
        self.tower = next((z for key,_,_,_,z,*_ in j['spots'] if key=='tower'), None)
        # The 1F bus gates sit beneath the 2F wing. Open just the footprint of
        # each actual waiting room and its kerb. The rest of the wing stays
        # recognisable from the main terminal. See Tools/Blender/busgate.py
        # and the 101–105 symbols on the operator's international gate plan.
        self.openings = []
        for g in j['surfaces']:
            if g['name'].startswith(('busgate.floor.', 'busgate.layby.')):
                lo, hi = g['lo'], g['hi']
                for x,_,my,_ in g['instances']:
                    self.openings.append((lo[0]+x-.08, -hi[2]-my-.08,
                                          hi[0]+x+.08, -lo[2]-my+.08))
        self.openings = np.asarray(self.openings, dtype='<f4').reshape(-1,4)
        # Optional. The old 14-spot build or a geometry-only fixture can omit
        # the baker's light list. Tools/Cook/lights.py defines the float4 pair.
        light_file = cooked/'Lights.bin'
        self.lights = np.empty((0,8),np.float32)
        if light_file.exists():
            with light_file.open('rb') as f:
                header = np.fromfile(f,'<u4',count=4)
                if len(header)==4 and 0 < header[0] <= (light_file.stat().st_size-16)//32:
                    self.lights = np.fromfile(f,'<f4',count=int(header[0])*8).reshape(-1,8)
        for s in j['surfaces']:
            if min(s['first'],s['count']) < 0 or s['count'] % 3 or s['first'] + s['count'] > j['indices']:
                raise ValueError('Invalid surface range')
        lib = scratch/'raster.dylib'
        subprocess.run(['xcrun', 'clang++', '-O3', '-std=c++20', '-Wall', '-Wextra', '-Werror',
                        '-dynamiclib', str(BASE/'raster.cpp'), '-o', str(lib)], check=True)
        self.call = ct.CDLL(str(lib)).render
        self.call.restype = None
        self.call.argtypes = ([ct.c_void_p]*2 + [ct.c_void_p,ct.c_int]*3 +
                              [ct.c_float]*4 + [ct.c_int]*3 + [ct.c_void_p])

    def prepare(self, level):
        rows, bounds = [], []
        for g in self.data['surfaces']:
            style = classify(g['name'], level)
            if not style:
                continue
            profile = 0
            if g['name'] in self.profiles and (level == 2 or (
                    level == 1 and g['name'].startswith('station.pickup.'))):
                style = BRIDGE, FLOORS[2]+SECTION, FLOORS[2]
                profile = self.profiles[g['name']]
            if level == 1 and g['name']=='station.road.shelter' and g['glass']:
                style = CANOPY, 999., FLOORS[1]
            if level == 0 and self.tower and g['name'] in (
                    'island.atc.gallery', 'island.atc.shoulder', 'island.atc.windows'):
                style = ROOM, self.tower+SECTION, self.tower
            lo, hi = g['lo'], g['hi']
            for x,z,my,_ in g['instances']:
                if lo[1]+z > style[1]:
                    continue
                rows.append((g['first'], g['count'], (x,z,my), *style, profile))
                bounds.append((lo[0]+x, -hi[2]-my, hi[0]+x, -lo[2]-my))
        rows, bounds = np.asarray(rows,dtype=BATCH), np.asarray(bounds).T
        if level==1:
            # Composite the bus shelter glazing once its pavement is opaque.
            order = np.argsort(rows['style']==CANOPY, kind='stable')
            rows, bounds = rows[order], bounds[:,order]
        self.batches[level] = rows, bounds

    def tile(self, level, box, ppm, ss=2, gutter=0):
        if level not in self.batches:
            self.prepare(level)
        x0, y0, x1, y1 = box
        w, h = round((x1-x0)*ppm)+gutter*2, round((y1-y0)*ppm)+gutter*2
        if not (0 < ppm <= 64 and 0 < w <= 4096 and 0 < h <= 4096 and 1 <= ss <= 4):
            raise ValueError('Invalid tile dimensions')
        rows, (l,b,r,t) = self.batches[level]
        pad = 10+(gutter+4)/ppm
        rows = rows[(l<x1+pad) & (b<y1+pad) & (r>x0-pad) & (t>y0-pad)]
        a,z,my = self.lights[:,:3].T
        floor = FLOORS[level]
        lights = self.lights[(a>=x0-pad)&(a<=x1+pad)&(-my>=y0-pad)&(-my<=y1+pad)&
                             (z>floor+1.4)&(z<floor+(4.7 if level==3 else 6.7))] if level else self.lights[:0]
        pixels = np.empty((h,w,3), np.uint8)
        self.call(self.mesh.ctypes.data, self.indices.ctypes.data, rows.ctypes.data, len(rows),
                  self.openings.ctypes.data, len(self.openings) if level == 1 else 0,
                  lights.ctypes.data, len(lights), floor,
                  x0-gutter/ppm, y1+gutter/ppm, ppm, w, h, ss, pixels.ctypes.data)
        return Image.fromarray(pixels)


def coverage(scene, level, bounds):
    """Only tile areas containing real walking surfaces at full resolution."""
    x0,y0,x1,y1 = bounds
    region = (x0-12, y0-12, x1+12, y1+12)
    channel = scene.data.get('siteMap',{}).get('channel',[0,0,-556])[2]
    def near(a,b,c,d):
        return a < region[2] and c > region[0] and b < region[3] and d > region[1]
    for a,b,c,d,z in scene.data['walk']:
        if level == 0:
            if z > 25 and near(a,b,c,d):
                return True
        elif (level >= 5) == (d < channel) and abs(z-FLOORS[level]) < .8 and near(a,b,c,d):
            return True
    for a,b,z,c,d,h,*_ in scene.data['ramp']:
        if level and (level>=5) == (max(b,d)<channel) and min(z,h)-.2 <= FLOORS[level] <= max(z,h)+.2:
            if near(min(a,c),min(b,d),max(a,c),max(b,d)):
                return True
    if level == 2:
        for g in scene.data.get('winginBridges',[]):
            p = [g[k] for k in ('elbow','entry','sill')]
            xs,ys,_ = zip(*p)
            if near(min(xs),min(ys),max(xs),max(ys)):
                return True
    return False


def grid(bounds, step):
    x0,y0,x1,y1 = bounds
    for b in range(y0, y1, step):
        for a in range(x0,x1,step):
            yield a,b,min(x1,a+step),min(y1,b+step)


def layout(scene, max_ppm=16):
    whole=(-2304,-2304,4096,1792)
    t1=(-960,-320,960,256)
    t2=(320,-1216,1024,-704)
    levels = range(7) if any(g['name'].startswith('t2.') for g in scene.data['surfaces']) else range(5)
    yield 0,whole,.25
    for level in levels:
        box = whole if level == 0 else t1 if level<=4 else t2
        for part in grid(box, 1024 if not level else 2048):
            yield level,part,1
    if max_ppm>=4:
        for level in levels:
            for box in ((t1,t2) if not level else [t1 if level<=4 else t2]):
                for part in grid(box,192):
                    if not level or coverage(scene,level,part) or (level<=4 and part[3]>0):
                        yield level,part,4
    for ppm in (8,16):
        if max_ppm < ppm:
            break
        for level in levels:
            for box in ((t1,t2) if not level else [t1 if level<=4 else t2]):
                for part in grid(box, 768//ppm):
                    if coverage(scene,level,part):
                        yield level,part,ppm


def counter_plan(scene, path):
    # Same metric section as the 4F plan. The finder projects the check-in
    # island centrelines over this entire 288 m strip, without tile gutters.
    scene.tile(4,(-144,10,144,50),6,2).save(path, quality=94, subsampling=0)


def build(cooked, output, max_ppm=16, jobs=2):
    import tempfile
    import time
    from concurrent.futures import ThreadPoolExecutor
    output.mkdir(parents=True, exist_ok=True)
    start=time.perf_counter()
    with tempfile.TemporaryDirectory(dir=output.parent, prefix='.relief-') as tmp:
        scratch=Path(tmp)
        scene=Scene(cooked,scratch)
        tiles=list(layout(scene,max_ppm))
        for level in sorted(set(lev for lev,_,_ in tiles)):
            scene.prepare(level)
        def export(tile):
            lev,box,ppm=tile
            name=f'relief_{lev}_{int(ppm*4)}_{box[0]}_{box[1]}.jpg'
            image=scene.tile(lev,box,ppm,3 if ppm<1 else 2,gutter=GUTTER)
            image.save(scratch/name, quality=92, subsampling=0, optimize=True)
            return dict(level=lev, bounds=box, file=name, ppm=ppm, gutter=GUTTER)
        print(f'Relief: {len(tiles)} tiles from {len(scene.data["spots"])} spots',flush=True)
        with ThreadPoolExecutor(max_workers=jobs) as workers:
            rows=[]
            for i,row in enumerate(workers.map(export,tiles)):
                rows.append(row)
                if (i+1)%100==0:
                    print(f'  {i+1}/{len(tiles)}, {time.perf_counter()-start:.1f}s',flush=True)
        index={'version':1,'light':True,'tiles':rows}
        (scratch/'index.json').write_text(json.dumps(index,separators=(',',':')))
        counter_plan(scene,scratch/'Hall.jpg')
        size=(scratch/'Hall.jpg').stat().st_size
        (scratch/'Hall.jpg').replace(output/'Hall.jpg')
        for row in rows:
            f=scratch/row['file']
            size+=f.stat().st_size
            f.replace(output/f.name)
        (scratch/'index.json').replace(output/'index.json')
        names={row['file'] for row in rows}
        for f in output.glob('relief_*.jpg'):
            if f.name not in names and re.fullmatch(r'relief_[0-6]_\d+_-?\d+_-?\d+\.jpg',f.name):
                f.unlink()
    print(f'Relief: {size/(1<<20):.2f} MiB, {time.perf_counter()-start:.1f}s')


if __name__=='__main__':
    import argparse
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('cooked',type=Path)
    args.add_argument('output',type=Path)
    args.add_argument('--max-ppm',type=int,choices=(1,4,8,16),default=16)
    args.add_argument('--jobs',type=int,choices=(1,2,3),default=2)
    args=args.parse_args()
    build(args.cooked,args.output,args.max_ppm,args.jobs)
