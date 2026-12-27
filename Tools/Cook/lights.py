"""Extract static downlights from the cooked Y-up mesh for the offline baker.

Lights.bin, little-endian:
    uint4   (lights, cells, indices, 0)
    float4  (position.xyz, vertical strength at 1 m), (linear RGB, radius)
    uint2   (first index, index count) for each cell in x + nx*(z + nz*y)
            T1, optionally T2, then Aeroplaza. All share one index table.
    uint[]  light indices, strongest potential contributor first
The strengths fit the model's relative exposure, not measured photometry.
"""
from collections import Counter
from itertools import product
import json
import math
from pathlib import Path

import numpy as np

ORIGIN = np.array((-864., -20., -128.))
CELLS = np.array((216, 5, 38))
CELL_COUNT = int(CELLS.prod())
# T2 is across a wide channel. Don't allocate cells for the intervening water.
T2_ORIGIN = np.array((416., -20., 800.))
T2_CELLS = np.array((60, 5, 40))
# The 2F pedestrian link straddles the join with the station at Z=176.
AERO_ORIGIN = np.array((-64., -20., 176.))
AERO_CELLS = np.array((24, 5, 14))
CELL_SIZE, RANGE = 8., 11.
SOFT_LIMIT, LIMIT = 128, 256
NEW_ROOMS = ('dom.', 'domestic.', 'ingress.', 'reclaim.', 'service.',
             'amenities.', 'wingin.', 'lounge.', 'card.', 'food.', 'busgate.',
             'screening.', 't2.', 'aero.', 'curb.', 'wstop.')
# Only the position, material kind and RGB are required from each 24-byte vertex.
VERTEX = np.dtype([('p','<f4',3), ('normal','i1',3), ('kind','u1'),
                   ('rgb','u1',3), ('other','u1',5)])


def _patches(vertices, triangles, name):
    """Join a box's lower two triangles or the fan of a round diffuser.

    The fan may have duplicate vertices after glTF normal splitting. Compare
    positions, never adjacent material index order or the instance's bounds.
    """
    first = vertices[triangles[:,0]]
    rgb = first['rgb']
    white = (rgb[:,0]>=207) & (rgb[:,1]>=189) & (rgb[:,2]>=168)
    if name.startswith(('service.', 'amenities.')) and not name.startswith(
            ('service.ceiling', 'service.lights', 'amenities.ceiling', 'amenities.lights')):
        # Public rooms combine their furniture and lighting in the same batch.
        # Only the two diffuser paints in amenities_shell are ceiling lamps.
        white &= ((rgb==(255,248,233)).all(axis=1) | (rgb==(255,247,236)).all(axis=1))
    light = triangles[(first['kind']==2) & white]
    if len(light)==0:
        return
    p = vertices['p'][light]
    area = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    ny = area[:,1]/np.maximum(1e-10,np.linalg.norm(area,axis=1))
    ok = ny < -.62
    # The arcade's flush octagons are single-sided with upward winding.
    # The bar in the same batch has two faces, use only its underside.
    if name.startswith('arrc.ceiling.'):
        ok |= (ny>.99) & (np.ptp(p[:,:,0],axis=1)<.215)
    neighbors = {}
    for i in np.flatnonzero(ok):
        for v in p[i]:
            neighbors.setdefault(tuple(v),[]).append(i)
    seen = set()
    for i in np.flatnonzero(ok):
        if i in seen:
            continue
        patch = [i]
        seen.add(i)
        for tri in patch:
            for v in p[tri]:
                for j in neighbors[tuple(v)]:
                    if j not in seen:
                        patch.append(j)
                        seen.add(j)
        pts = p[patch].reshape(-1,3)
        lo,hi = pts.min(0),pts.max(0)
        size = hi-lo
        axis = 0 if size[0]>=size[2] else 2
        length,width = float(size[axis]),float(size[2-axis])
        start = (lo.astype(float)+hi)*.5
        start[axis] = lo[axis]
        start[1] = lo[1]
        line = np.zeros(3)
        line[axis] = length
        if name.startswith(NEW_ROOMS) and len(patch)==2:
            # T2 has yawed strips. The boarding bridges are also pitched.
            # A bounding box would put samples off the lamps and enlarge a
            # 54 mm diffuser to almost 2 m. The longest edge of a triangle
            # on a rectangular diffuser is the diagonal. Use the other two.
            sides = pts[[1,2,0]].astype(float)-pts[:3]
            norms = np.linalg.norm(sides,axis=1)
            a,b,_ = np.argsort(norms)
            if ((size[1] or min(abs(sides[b,0]),abs(sides[b,2]))>.0002) and
                    abs(sides[a]@sides[b])<.00025*norms[b]):
                line = sides[b] if sides[b,axis]>0 else -sides[b]
                length,width = norms[b],norms[a]
                start = (lo.astype(float)+hi-line)*.5
        # At the far wall of T2 a float32 coordinate step exceeds 0.1 mm.
        tol = .00015 if name.startswith(NEW_ROOMS) else 0.
        if width<.035-tol or length<.09-tol or size[1]>.19 or length>42.+tol:
            continue
        yield start,line,length,width,_color(vertices[light[i,0]]['rgb'])


def _color(rgb):
    # The emissive tint stored as display RGB is a guide to colour temperature.
    # Mix with neutral lamp light to avoid counting the warm trim twice.
    normalized = rgb.astype(float)/float(rgb.max())
    linear = .31+.69*normalized**2.2
    return tuple(linear/linear.max())


def _strength(name, y, length, width, x=0., z=0.):
    """A strip has a total intensity proportional to its illuminated length.

    For a horizontal, uniform field of cosine^2.5 emitters the unoccluded
    floor mean is about 2*pi/3.5 * sum(s)/area. Separate fittings share this
    budget, e.g. recessed downlights and strip lighting in the station.
    """
    if name.startswith(('dom.lights', 'domestic.lights', 'dom.retail.lights',
                        'domestic.retail.lights','dom.checkin.lights','domestic.checkin.lights')):
        return .30*length if length>1 else .94
    if name.startswith(('dom.claim.ceiling', 'domestic.claim.ceiling')):
        return .92
    if name.startswith('reclaim.ceiling'):
        return 1.18
    if name.startswith('ingress.ceiling'):
        return .32*length if length>.8 else .92
    if name.startswith('ingress.mast'):
        return .71
    if name.startswith('ingress.shop'):
        return .16*length if length>.8 else .16
    if name.startswith('service.stair.enclosure'):
        return .55
    if name.startswith(('service.', 'amenities.')):
        if width>.35:
            return .85
        return .22*length if length>.8 else .78
    if name.startswith(('wingin.ceiling', 'wingin.lights')):
        return .26*length if length>.8 else .89
    if name.startswith(('lounge.ceiling', 'lounge.lights', 'card.ceiling', 'card.lights',
                        'food.ceiling', 'food.lights')):
        return .20*length if length>.8 else .76
    if name.startswith(('busgate.ceiling', 'busgate.lights')):
        return .28*length if length>.8 else .77
    if name.startswith('wstop.lights.'):
        return .22*length if length>.8 else .72
    if name.startswith('curb.lights.'):
        return .30*length if length>.8 else .92
    # The domestic bag hall has no skylight. The other locations use the
    # same spun shade near glazing or under roof lights (t2_shell._steel).
    # Its enclosed 5 x 5 m grid needs about .19 relative direct light on
    # the belt side of the floor. Set power per installation, not per mesh.
    if name.startswith('t2.ceiling.highbay.') and 797.<x<851. and 1006.<z<1039.:
        return 3.45
    if name.startswith(('t2.ceiling', 't2.lights')):
        return .38*length if length>.8 else 1.35
    if name.startswith('t2.curb'):
        return .24*length if length>.8 else .90
    if name.startswith(('aero.ceiling', 'aero.lights')):
        return .31*length if length>.8 else .96
    if name.startswith('aero.curb'):
        return .24*length if length>.8 else .86
    if name.startswith(NEW_ROOMS):
        # A trim named *.lining, for example, is not a transfer downlight.
        return 0.
    if name=='station.interior':
        return .38*length if length>1 else .98
    if name.startswith('station.gates.'):
        return .25*length
    if name.startswith('station.service'):
        return .20*length if length>.80 else 0.
    if name=='station.viaduct':
        # Regular rectangular fixtures high above the 2F access bridges.
        # Paper lanterns and pillar prints keep their diffuse emission only.
        return 1.45
    if name in ('station.brow','station.rear.bridge'):
        return .46
    if name=='station.traverse':
        return .175*length if length>1 else 1.03
    if name=='station.shell':
        return .32
    if name=='Entry and bridge':
        return .245*length if length>5 else 0.
    if name.startswith('Canyon links '):
        # Only the bridge soffit. Static shaft roofs emulate lift cars.
        return .39*length if width<.35 and length>3 else 0.
    if name=='can.lamps':
        return 4.9
    if name=='can.arcade':
        # Glazed shopfront trim is behind the display; the lowest line is
        # covered by the dedicated 1F soffit in arrivals.colonnade().
        return length*.24 if width>.14 and y>-12. else 0.
    if name=='arr.central.soffit':
        return 1.05
    if name=='arr.arcade':
        # A narrow decorative reveal accompanies two rows of spotlights.
        return 0. if length>1 else .625
    if name=='arr.arrival.threshold':
        return .15*length if length>1 else .43
    if name.startswith(('arr.curb','arr.rail.','arr.service.','arr.counter')):
        return .165*length if y>-16.5 else 0.
    if name.startswith('arrc.ceiling.'):
        return 0. if length>1 else .86
    if name.startswith(('arrc.shell','arrc.ends.')):
        return .124*length
    if name=='Check-in island':
        # IESJ p.118: a second, task-lighting layer under the check-in
        # fascia. This length refers only to its fluorescent strip.
        return 1.28*length
    if name=='dep.displays':
        # Desk-side diffusers sit behind the passenger-facing screens.
        return .56 if y>2.5 and width>.15 else 0.
    if name=='dep.fixtures':
        # Four downward-facing lamps per pole below the indirect roof lights.
        return 2.08 if 4.9<y<5.3 else 0.
    if name=='dep.terminals':
        return .63*length if 2.6<y<2.7 and length>2. else 0.
    if name=='dep.kiosks':
        return .22*length if y>2.1 else 0.
    if name=='transfer.hall':
        if y< -2.:
            return 0.
        return .083*length if length>1 else .345
    if name in ('transfer.central','transfer.exit') or name.endswith('.lining'):
        return .42 if length<.35 else 0.
    if name=='air_slats':
        # The narrow second line is above the shop track, facing its casing.
        if length<1.:
            return .78
        return .18*length if width>.12 else 0.
    if name=='air_liner':
        return length*(.50 if y>-7. else .18)
    if name.startswith('air_station_'):
        return .19*length
    if name=='air_beacon':
        return 2.12
    if name=='wing.fascia':
        return 1.01
    if name.startswith('retail.spots.'):
        # Recessed downlights. Cove light and media are separate.
        if name=='retail.spots.lounge':return 1.68
        return (.94 if name.startswith('retail.spots.arcade') else .84) if .09<length<.23 else 0.
    if name=='retail.tracks':
        # Exclude the duplicate cove at the same position as air_slats.
        return .43 if length<.29 else .07*length if length<5 else 0.
    if name.startswith(('air_garden','air_cloud','retail.clouds')):
        # Small pin lights around canopies. Broad ornamental surfaces have
        # their own diffuse emission already accounted for by ray tracing.
        return .245 if .098<length<.16 else 0.
    return 0.


def _emitters(folder):
    scene = json.loads((folder/'KIX.json').read_text())
    nv,ni = scene['vertices'],scene['indices']
    path = folder/'KIX.mesh'
    if scene['version']!=1 or path.stat().st_size!=nv*VERTEX.itemsize+ni*4:
        raise ValueError('KIX lighting extraction requires a matching mesh and manifest')
    vertices = np.memmap(path,mode='r',dtype=VERTEX,shape=(nv,))
    indices = np.memmap(path,mode='r',dtype='<u4',offset=nv*24,shape=(ni,))
    for group in scene['surfaces']:
        name = group['name']
        if group['glass'] or name.startswith(('traffic.','fleet.','jetway.','lift.',
                'train_','island.','people.','air_track_','cars.','roadstock.')):
            continue
        origin,cells = (T2_ORIGIN,T2_CELLS) if name.startswith('t2.') else (ORIGIN,CELLS)
        end = origin+cells*CELL_SIZE
        if name.startswith('aero.'):
            # The initial 17 m of the link are still in the T1 grid.
            origin = AERO_ORIGIN.copy()
            origin[2] = ORIGIN[2]
            end = AERO_ORIGIN+AERO_CELLS*CELL_SIZE
        start = group['first']
        faces = indices[start:start+group['count']].reshape(-1,3)
        for start_point,line,length,width,rgb in _patches(vertices,faces,name):
            n = max(1,math.ceil((length-.0001)/1.8))
            radius = min(.50,max(.04, .5*math.sqrt(width*min(length/n,3*width))))
            for dx,dy,dz,_ in group['instances']:
                base = start_point+(dx,dy,dz)
                base[1] -= .007
                power = _strength(name,base[1],length,width,base[0]+.5*line[0],base[2]+.5*line[2])
                if power<=0:
                    continue
                for j in range(n):
                    point = base+line*(j+.5)/n
                    if np.all(point>=origin) and np.all(point<end):
                        yield name, (*point,power/n,*rgb,radius)
                    elif name.startswith(NEW_ROOMS):
                        raise ValueError(f'Fixture {name} at {point} outside its light grid')


def _peak(a, b, low, high):
    """Maximum unit-strength contribution over the permitted height range.

    At horizontal distance squared a, radius squared b and height squared q,
    the unattenuated beam is (q/(q+a))^1.25/(q+a+b). Its maximum has a
    closed form. In the smooth 8..11 m fade the peak moves closer. Bisect
    the zero of the logarithmic derivative between the fade start and peak.
    """
    q = np.clip(.125*a + np.sqrt(a*(1.265625*a+1.25*b)), low, high)
    fade = a+q>64.
    x,y = a[fade],b[fade]
    lo = np.maximum(low[fade],64.-x)
    hi = np.minimum(q[fade],121.-x)
    for _ in range(9):
        mid = .5*(lo+hi)
        r = np.sqrt(x+mid)
        t = (r-8.)/3.
        derivative = 1.25*x/(mid*(x+mid)) - 1./(x+mid+y)
        rising = derivative*r*(1.-t)*(1.+2.*t)>t
        lo,hi = np.where(rising,mid,lo),np.where(rising,hi,mid)
    q[fade] = .5*(lo+hi)
    t = np.clip((np.sqrt(a+q)-8.)/3.,0.,1.)
    return (q/(a+q))**1.25*(1.-t*t*(3.-2.*t))/(a+q+b)


def _grid(lamps, origin, dimensions, audit):
    """Keep contributors per cell within the downward 11 m hemisphere.

    Rank by flux at the *nearest horizontal point* in the cell. Using the cell
    centre alone drops fixtures close to the far side of a grid boundary.
    """
    n = int(dimensions.prod())
    ranges = np.zeros((n,2),dtype='<u4')
    if not len(lamps):
        return ranges,np.empty(0,dtype='<u4')
    relative = lamps[:,:3].astype(float)-origin
    base = np.floor(relative/CELL_SIZE).astype(int)
    pairs = []
    for offset in product(range(-2,3),range(-2,1),range(-2,3)):
        cells = base+offset
        delta = relative-cells*CELL_SIZE
        d = np.maximum(0.,np.abs(delta-CELL_SIZE*.5)-CELL_SIZE*.5)
        r2 = d[:,0]**2 + d[:,2]**2
        ok = ((cells>=0)&(cells<dimensions)).all(axis=1) & (r2+d[:,1]**2<RANGE**2) & (delta[:,1]>.014)
        ids = np.flatnonzero(ok)
        if len(ids)==0:
            continue
        # Lighting.metal ignores attenuation below .00029. Leave a margin
        # for rounding. Unit incidence also covers surfaces facing the lamp.
        score = lamps[ids,3]*_peak(r2[ids],lamps[ids,7]**2,
                                   np.maximum(.014,d[ids,1])**2,delta[ids,1]**2)
        keep = score >= .00025
        x,y,z = cells[ids[keep]].T
        pairs.append((x+dimensions[0]*(z+dimensions[2]*y),ids[keep],score[keep]))
    if not pairs:
        return ranges,np.empty(0,dtype='<u4')
    keys,ids,weight = (np.concatenate(fields) for fields in zip(*pairs))
    order = np.lexsort((ids,-weight,keys))
    keys,ids,weight = keys[order],ids[order],weight[order]
    counts = np.bincount(keys,minlength=n)
    starts = np.cumsum(counts)-counts
    # Several occupied floors can now contribute to one bin. Keep the old
    # budget unless the *sum* of the omitted peaks could exceed .010. Most
    # bins cost exactly as much as before; only dense bins may grow to 256.
    rank = np.arange(len(ids))-starts[keys]
    prefix = np.cumsum(weight,dtype=float)
    tail = prefix[(starts+counts)[keys]-1]-prefix+weight
    chosen = (rank<SOFT_LIMIT) | ((rank<LIMIT) & (tail>.010))
    ranges[:,1] = np.bincount(keys[chosen],minlength=n)
    ranges[:,0] = np.cumsum(ranges[:,1])-ranges[:,1]
    if audit is not None:
        audit['expanded'] += int(np.count_nonzero(ranges[:,1]>SOFT_LIMIT))
        audit['capped'] += int(np.count_nonzero(counts>LIMIT))
        audit['dropped'] += int(np.count_nonzero(~chosen))
        audit['peak'] = max(audit['peak'], int(counts.max()))
        audit['bound'] = max(audit['bound'], float(tail[~chosen].max(initial=0.)))
    return ranges,ids[chosen].astype('<u4')


def _bins(lamps, audit=None):
    z = lamps[:,2]
    if not (z>=AERO_ORIGIN[2]).any():
        return _grid(lamps,ORIGIN,CELLS,audit)
    grids = [(ORIGIN,CELLS),(T2_ORIGIN,T2_CELLS)]
    if ((z>=AERO_ORIGIN[2]) & (z<T2_ORIGIN[2])).any():
        grids.append((AERO_ORIGIN,AERO_CELLS))
    # A lamp near the station link can illuminate cells on both sides of
    # the join. Do not duplicate its fixture record or reset its index:
    # the penumbra sampler in Lighting.metal uses the global ID as a seed.
    ranges, entries = [], []
    cursor = 0
    for origin,dims in grids:
        high = origin+dims*CELL_SIZE
        nearby = np.flatnonzero(((lamps[:,:3]>=origin-RANGE) &
                                 (lamps[:,:3]<high+RANGE)).all(axis=1))
        grid, ix = _grid(lamps[nearby],origin,dims,audit)
        grid[:,0] += cursor
        ranges.append(grid)
        entries.append(nearby[ix].astype('<u4'))
        cursor += len(ix)
    return np.concatenate(ranges),np.concatenate(entries)


def make_lights(folder):
    folder = Path(folder)
    counts, audit = Counter(), Counter()
    emitters = []
    for name,v in _emitters(folder):
        counts[name.split('.')[0] if name.startswith(NEW_ROOMS) else 'original'] += 1
        emitters.append(v)
    lamps = np.asarray(emitters,dtype='<f4').reshape(-1,8)
    bins,idx = _bins(lamps,audit)
    header = np.array((len(lamps),len(bins),len(idx),0),dtype='<u4')
    with open(folder/'Lights.bin','wb') as f:
        for a in (header,lamps,bins,idx):
            a.tofile(f)
    print(f'Downlights {len(lamps)}, {np.count_nonzero(bins[:,1])} occupied cells, '
          f'{len(idx)} references, peak {bins[:,1].max()}/{audit["peak"]} available')
    print('Lamp samples',dict(counts),f'{audit["expanded"]} bins above {SOFT_LIMIT}, '
          f'{audit["capped"]} above {LIMIT} candidates, {audit["dropped"]} omitted references, '
          f'max omitted peak sum {audit["bound"]:.5f}')


if __name__=='__main__':
    make_lights(Path(__file__).resolve().parents[2]/'Assets/Cooked')
