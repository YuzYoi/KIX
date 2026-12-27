"""Build a per-instance light atlas for flat hard-surface detail in the terminal."""
import json
from pathlib import Path
import struct

import numpy as np


WIDTH = 8192
ORIGINAL_PIXELS = 22_000_000
PIXELS = 28_000_000
SKIP = -(1 << 31)
VERTEX = np.dtype([('p', '<f4', 3), ('n', 'i1', 3), ('k', 'u1'), ('rest', 'u1', 8)])
PANEL = np.dtype([('frame', '<f4', (3, 4)), ('rect', '<u4', 4)])
OUTSIDE = ('traffic.', 'fleet.', 'jetway.', 'train_', 'lift.', 'people.', 'island.',
           'cars.', 'roadstock.', 'curb.paving.', 'curb.crossings', 'curb.4f.paving',
           'curb.4f.crossing', 'station.garden', 'station.road',
           'station.skygate', 'station.aeroplaza', 'station.site', 'station.atc',
           'air_aircraft', 'air_jetway', 'air_stand', 'air_ramp', 'air_service',
           'air_track', 'Kinetic pennants')
ROOMS = ('dom.', 'domestic.', 'ingress.', 'reclaim.', 'service.', 'amenities.',
         'wingin.', 'lounge.', 'card.', 'food.', 'busgate.', 'screening.', 't2.', 'aero.',
         'curb.', 'wstop.')


def _quads(idx, edges):
    # Edges.bin marks only isolated rectangles. Recover the two triangles
    # around the diagonal, preserving winding even after GLB reordering.
    tri = idx.reshape(-1, 3)
    use = np.bincount(idx, minlength=len(edges))
    rows = np.flatnonzero((edges[tri[:, 0], 0] > 0) | (edges[tri[:, 0], 2] > 0))
    start = (use[tri[rows]] == 1).argmax(axis=1)
    a = tri[rows, start]
    b = tri[rows, (start+1) % 3]
    d = tri[rows, (start+2) % 3]
    lookup = np.full(len(edges), -1, dtype=np.int32)
    lookup[b] = np.arange(len(b))
    other = lookup[d]
    c = a[other]
    keep = (other >= 0) & (d[other] == b) & (a < c)
    return rows[keep]*3, np.stack((a[keep], b[keep], c[keep], d[keep]), axis=1)


def _density(x, y, z, area, name, spots=()):
    """Pixels/metre. Reserve the finest grids for arm's-length objects."""
    if name.startswith(ROOMS):
        # The old X-only distance heuristic rates every room of T2 as distant.
        # Use the nearest visit point on this floor instead. Spots are Blender
        # feet (X,Y,Z); panel centres are renderer coordinates (X,Z,-Y).
        d2 = np.full(len(x), np.inf, dtype='f')
        for _, _, sx, sy, level, *_ in spots:
            near = (x-sx)**2 + (z+sy)**2 + 16*(y-level-1.5)**2
            np.minimum(d2,near,out=d2)
        ppm = np.select([d2 < 9**2, d2 < 20**2], [12., 8.], default=5.25)
        return ppm*np.where(area < 1.,1.25,np.where(area > 40.,.68,1.))
    axis = np.abs(x-7.2)
    near = np.where(z < -76, np.abs(x)*.87, axis)
    fine = name.startswith(('station.gates', 'station.service', 'dep.', 'Check-in',
                            'retail.', 'air_shop', 'arrc.', 'transfer.'))
    ppm = np.select([near < 22, near < 49, near < 92, near < 167],
                    [17., 12., 7., 4.], default=2.75)
    # The bridge is narrow; lateral walls in the far ticket halls see less use.
    ppm = np.where((z > 32) & (axis < 12), 17., ppm)
    ppm = np.where((z < -78) & (np.abs(np.abs(x)-715) < 27), 7., ppm)
    ppm = np.where((z < -78) & (np.abs(np.abs(x)-158) < 16), 7., ppm)
    ppm *= np.where(area < 1., 1.32 if fine else 1.15,
                    np.where(area > 40., .75, 1.))
    ppm *= np.where(y > 6., .78, 1.)
    return np.minimum(25., ppm)


def _deck_batch(g, first, vertices, idx):
    """Recover the inclined boarding corridors and separate side links.

    Floor faces have no bevel distances in Edges.bin. Reconstruct only the
    small number of relevant batches. Their charts follow the actual plane
    including the gradient and contribute to the new-room budget.
    """
    from edges import finish_edges
    draw = idx[g['first']:g['first']+g['count']]
    low, high = int(draw.min()), int(draw.max())+1
    local = draw-low
    _, faces = _quads(local, finish_edges(vertices[low:high], local))
    faces += low
    v = vertices[faces[:, 0]]
    faces = faces[((v['k']&15) == 4) & (v['n'][:, 1] > 100)]
    if not len(faces):
        return
    a,b,_,d = vertices['p'][faces].transpose(1,0,2)
    lengths = np.stack((np.linalg.norm(b-a,axis=1),np.linalg.norm(d-a,axis=1)),axis=1)
    keep = (lengths.min(axis=1) >= .04) & (lengths.max(axis=1) <= 270.)
    if not keep.any():
        return
    delta = np.asarray(g['instances'],dtype='f')[:, :3]
    ids = np.repeat(np.arange(len(delta)),keep.sum())
    local = np.tile(np.flatnonzero(keep),len(delta))
    # The effective pitch, after budget scaling, is about 0.2 m on slopes.
    density = (5. if g['name']=='station.deck' else
               6. if g['name'].startswith('station.link.') else 11.)
    return (faces[local],(first+ids).astype('i'),delta[ids],lengths[local],
            np.full(len(local),density))


def _candidates(scene, vertices, idx, edges):
    rows, corners = _quads(idx, edges)
    points = vertices['p']
    batches = []
    ordinal = 0
    for g in scene['surfaces']:
        first = ordinal
        ordinal += len(g['instances'])
        name = g['name']
        if g['count'] and not g['glass'] and name.startswith(('wingin.bridge.', 'wingin.flights.',
                'island.apron.bridge.fixed', 'station.pickup.', 'station.link.',
                'station.deck')):
            deck = _deck_batch(g,first,vertices,idx)
            if deck is not None:
                batches.append(deck)
        if g['glass'] or name.startswith(OUTSIDE):
            continue
        start, end = rows.searchsorted([g['first'], g['first']+g['count']])
        if start == end:
            continue
        faces = corners[start:end]
        a, b, c, d = points[faces].transpose(1, 0, 2)
        lengths = np.stack((np.linalg.norm(b-a, axis=1), np.linalg.norm(d-a, axis=1)), axis=1)
        area = lengths.prod(axis=1)
        # Some of the new public rooms use one continuous ceiling over a
        # whole hall (126 x 66 m in T2). Retain it at a coarser resolution.
        large = (lengths.max(axis=1)>36) | (area>=185)
        span_ok = lengths.max(axis=1)<=256 if name.startswith(ROOMS) else ~large
        ok = ((lengths.min(axis=1) >= .014) & span_ok & (area >= .003) &
              np.isin(vertices['k'][faces[:, 0]], [0, 1, 6, 7]))
        local = np.flatnonzero(ok)
        if not len(local):
            continue
        # Broadcast positions into every copy before distance/visibility tests.
        delta = np.asarray(g['instances'], dtype='f')[:, :3]
        inst = np.repeat(np.arange(len(delta)), len(local))
        ids = np.tile(local, len(delta))
        center = ((a+c)*.5)[ids]+delta[inst]
        x, y, z = center.T
        ny = vertices['n'][faces[ids, 0], 1]
        if name.startswith('t2.'):
            visible = ((x>=416.) & (x<896.) & (z>=800.) & (z<1120.) &
                       (y>-18.59) & (y<6.))
        elif name.startswith('aero.'):
            visible = ((x>=-64.) & (x<128.) & (z>=128.) & (z<288.) &
                       (y>-18.59) & (y<21.))
        elif name.startswith(('dom.', 'domestic.', 'wingin.', 'lounge.', 'card.', 'busgate.')):
            # The new domestic gallery runs behind the old international
            # wing. The links to boarding bridges extend beyond its glazing.
            visible = (abs(x)<864.) & (z>=-160.) & (z<118.) & (y>-18.59) & (y<21.)
        else:
            visible = ((z >= -114.) & (z < 118) & (y > -18.59) & (y < 21.) &
                       (abs(x) < np.where(z < -76, 840., 193.)))
        # Hidden slab tops beneath the separate floor finish and outward roofs.
        visible &= ~((ny > 110) & (y > 6.))
        if name.startswith(ROOMS):
            hidden = large[ids] | ('.ceiling' in name or '.roof' in name)
            visible &= ~((ny>110) & hidden)
        levels = (-13.6, -18.6) if name.startswith('t2.') else (0., -4.8, -5., -11.7, -18.6)
        for level in levels:
            visible &= ~((ny > 123) & (abs(y-level+.04) < .053))
        if not visible.any():
            continue
        ppm = _density(x, y, z, area[ids], name, scene.get('spots',()))
        ppm[large[ids]] = np.minimum(ppm[large[ids]],3.)
        # Distant screws and wafer-thin trim already have vertex AO.
        visible &= (ppm >= 10) | (area[ids] > .034)
        batches.append((faces[ids[visible]], (inst[visible]+first).astype('i'),
                        delta[inst[visible]], lengths[ids[visible]], ppm[visible]))
    return batches, ordinal


def _deduplicate(p, u, v):
    # Reject both copies of coincident rectangles; adjacent faces sharing
    # only an edge are independent. Use half-millimetre world-space cells.
    center, ext = p+(u+v)*.5, (abs(u)+abs(v))*.5
    key = np.concatenate((center, ext*2), axis=1)
    key = np.rint(key*2000).astype('<i4').view('V24').ravel()
    order = key.argsort(kind='stable')
    equal = key[order[:-1]] == key[order[1:]]
    keep = np.ones(len(key), bool)
    keep[order[1:][equal]] = False
    keep[order[:-1][equal]] = False
    # A shorter end cap often lies against a wider wall. Sweep the axis-
    # aligned faces by plane and reject the smaller participant, or both for
    # equal sizes. A 0.35 mm tolerance preserves adjoining seams at x=836 m.
    aligned = ((np.count_nonzero(abs(u) > 1e-5, axis=1) == 1) &
               (np.count_nonzero(abs(v) > 1e-5, axis=1) == 1))
    for axis, i, j in ((0, 1, 2), (1, 0, 2), (2, 0, 1)):
        ids = np.flatnonzero(keep & aligned & (ext[:, axis] < 1e-5))
        if len(ids) < 2:
            continue
        # Project each plane into a distinct 2048 m interval. Sweep on the
        # dimension with fewer overlapping intervals to limit pair storage.
        plane = np.rint(center[ids, axis]*10000).astype(np.float64)*2048
        def sweep(k):
            lo = plane + center[ids, k]-ext[ids, k]
            hi = plane + center[ids, k]+ext[ids, k]
            rank = lo.argsort()
            count = lo[rank].searchsorted(hi[rank]-.00035)-np.arange(1, len(ids)+1)
            return count, ids[rank]
        count, sorted_ids = min((sweep(i), sweep(j)), key=lambda pair: pair[0].sum())
        left = np.repeat(np.arange(len(ids)), count)
        right = left+1+np.arange(len(left))-(count.cumsum()-count)[left]
        left, right = sorted_ids[left], sorted_ids[right]
        span = ext[left]+ext[right]-abs(center[left]-center[right])
        touch = (span[:, i] > .00035) & (span[:, j] > .00035)
        left, right = left[touch], right[touch]
        lsize = ext[left, i]*ext[left, j]
        rsize = ext[right, i]*ext[right, j]
        keep[left[lsize <= 1.01*rsize]] = False
        keep[right[rsize <= 1.01*lsize]] = False
    return keep


def _pack(size):
    # Long edges run horizontally. Consecutive shelves have decreasing height.
    w, h = size.T
    order = np.argsort(-h*WIDTH-w, kind='stable')
    origin = np.empty_like(size)
    x = y = top = 0
    for i, a, b in zip(order.tolist(), w[order].tolist(), h[order].tolist()):
        if x+a > WIDTH:
            x, y = 0, top
        origin[i] = x, y
        x += a
        top = max(top, y+b)
    return origin, max(256, ((top+255)//256)*256)


def _budget(lengths, ppm, rooms, original=ORIGINAL_PIXELS, limit=PIXELS):
    """Keep the old priority allocation intact and fit all the new rooms.

    A global sort by density would evict distant walls and entire floors.
    Scale only added charts, using their actual integer sizes including both
    boundary samples. All charts receive at least one texel per corner.
    """
    desired = lengths*ppm[:,None]
    def rounded(sides):
        return np.maximum(2, np.rint(sides).astype('i')+1)
    size = rounded(desired)
    area = size.prod(axis=1)
    keep = np.ones(len(size),bool)
    legacy = np.flatnonzero(rooms==0)
    if area[legacy].sum() > original:
        order = legacy[np.argsort(-ppm[legacy], kind='stable')]
        keep[order] = area[order].cumsum() <= original
    available = limit - int(area[legacy[keep[legacy]]].sum())
    added = rooms!=0
    scale = 1.
    if area[added].sum() > available:
        if 4*np.count_nonzero(added) > available:
            raise ValueError(f'Cannot fit {added.sum()} new panel charts in {available} texels')
        target = desired[added]
        low, high = 0., 1.
        for _ in range(16):
            mid = (low+high)*.5
            if rounded(target*mid).prod(axis=1).sum() <= available:
                low = mid
            else:
                high = mid
        scale = low
        size[added] = rounded(target*scale)
    return keep, size, area, scale


def map_panels(folder):
    """Write Layout.bin for the baker and PanelUV.bin for the renderer."""
    folder = Path(folder)
    scene = json.loads((folder/'KIX.json').read_text())
    count = scene['vertices']
    vertices = np.fromfile(folder/'KIX.mesh', dtype=VERTEX, count=count)
    idx = np.fromfile(folder/'KIX.mesh', dtype='<u4', offset=count*VERTEX.itemsize)
    edges = np.fromfile(folder/'Edges.bin', dtype='<f2').reshape(count, 4)
    if len(idx) != scene['indices'] or len(idx) % 3:
        raise ValueError('Panel input mesh size mismatch')
    batches, instances = _candidates(scene, vertices, idx, edges)
    offsets = np.full(instances, SKIP, dtype='<i4')
    if not batches:
        (folder/'Layout.bin').write_bytes(struct.pack('<4I', WIDTH, 256, 0, 0))
        (folder/'PanelUV.bin').write_bytes(struct.pack('<4I', WIDTH, 256, instances, 0)
                                           + offsets.tobytes())
        return
    faces, owner, shift, lengths, ppm = (np.concatenate(part) for part in zip(*batches))
    # A 90 degree rotation preserves the face normal; never just swap axes.
    turn = lengths[:, 0] < lengths[:, 1]
    faces[turn] = faces[turn][:, (1, 2, 3, 0)]
    lengths[turn] = lengths[turn, ::-1]
    a, b, c, d = vertices['p'][faces].transpose(1, 0, 2)
    p, u, v = a+shift, b-a, d-a
    valid = np.flatnonzero(_deduplicate(p, u, v))
    group_ids = [next((i for i,prefix in enumerate(ROOMS,1) if g['name'].startswith(prefix)),0)
                 for g in scene['surfaces']]
    per_instance = np.repeat(group_ids,[len(g['instances']) for g in scene['surfaces']])
    rooms = per_instance[owner[valid]]
    # Separate the new sloped deck charts from the old 22M priority set.
    rooms[(vertices['k'][faces[valid,0]]&15) == 4] = len(ROOMS)+1
    keep, size, requested, scale = _budget(lengths[valid],ppm[valid],rooms)
    area = size.prod(axis=1)
    print(f'Panel budget: {len(faces)-len(valid):,} coincident faces excluded, '
          f'new-room density scale {scale:.4f}')
    for i in np.unique(rooms):
        group = rooms==i
        active = group & keep
        name = (ROOMS+('links.',))[i-1][:-1] if i else 'original'
        print(f'  {name:12} {active.sum():,}/{group.sum():,} charts, '
              f'{area[active].sum():,}/{requested[group].sum():,} requested texels')
    valid = valid[keep]
    faces, owner, size = faces[valid], owner[valid], size[keep]
    origin, height = _pack(size)
    if height > 4096:
        raise ValueError('Panel lighting atlas exceeded 8192 x 4096')
    record = np.zeros(len(valid), dtype=PANEL)
    for i, field in enumerate((p, u, v)):
        record['frame'][:, i, :3] = field[valid]
    record['rect'][:, :2] = origin
    record['rect'][:, 2:] = size
    # Include the entire vertex range of each participating instance. Even
    # non-panel vertices must be safe to read with this instance's base offset.
    cursor = vertex = 0
    for surface in scene['surfaces']:
        f = surface['first']
        group = idx[f:f+surface['count']]
        start, end = owner.searchsorted([cursor, cursor+len(surface['instances'])])
        if start < end:
            active = np.unique(owner[start:end])
            lo, hi = int(group.min()), int(group.max())
            span = hi+1-lo
            offsets[active] = vertex-lo+span*np.arange(len(active))
            vertex += span*len(active)
        cursor += len(surface['instances'])
    uv = np.full((vertex, 2), 65535, dtype='<u2')
    ids = faces.astype(np.int64) + offsets[owner, None]
    for i, corner in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv[ids[:, i]] = origin + (size-1)*corner
    with open(folder/'Layout.bin', 'wb') as f:
        f.write(struct.pack('<4I', WIDTH, height, len(record), 0))
        record.tofile(f)
    with open(folder/'PanelUV.bin', 'wb') as f:
        f.write(struct.pack('<4I', WIDTH, height, instances, vertex))
        offsets.tofile(f)
        uv.tofile(f)
    print(f'Panels {len(record):,}, {WIDTH}x{height}, {area[keep].sum():,} texels, '
          f'{np.count_nonzero(offsets != SKIP)}/{instances} instances, {len(uv):,} UVs')
