"""Validate both lightmap files independently of Metal.

python3 -B Tests/Panels.py [Assets/Cooked]
The optional directory is only read. The fixture runs in a temporary directory.
"""
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Tools' / 'Cook'))
from edges import finish_edges
import occlusion
from panels import map_panels, _budget, _density, ROOMS, PIXELS


def check(folder):
    scene = json.loads((folder/'KIX.json').read_text())
    count = scene['vertices']
    dtype = [('p', '<f4', 3), ('n', 'i1', 3), ('kind', 'u1'), ('other', 'u1', 8)]
    vertices = np.fromfile(folder/'KIX.mesh', dtype=dtype, count=count)
    idx = np.fromfile(folder/'KIX.mesh', dtype='<u4', offset=count*24)
    layout = (folder/'Layout.bin').read_bytes()
    uvdata = (folder/'PanelUV.bin').read_bytes()
    w, h, n, pad = struct.unpack_from('<4I', layout)
    width, height, instances, entries = struct.unpack_from('<4I', uvdata)
    assert w == width == 8192 and h == height and h % 256 == 0 and 0 < h <= 4096
    assert pad == 0 and len(layout) == 16+n*64
    assert len(uvdata) == 16+4*(instances+entries)
    assert instances == sum(len(g['instances']) for g in scene['surfaces'])
    offsets = np.frombuffer(uvdata, '<i4', count=instances, offset=16)
    uv = np.frombuffer(uvdata, '<u2', offset=16+4*instances).reshape(-1, 2)
    assert np.all((uv[:, 0] == 65535) == (uv[:, 1] == 65535))
    frame = np.frombuffer(layout, '<f4', offset=16).reshape(n, 16)[:, :12].reshape(n, 3, 4)
    assert np.isfinite(frame).all() and not frame[:, :, 3].any()
    frame = frame[:, :, :3]
    x, y, a, b = np.frombuffer(layout, '<u4', offset=16).reshape(n, 16)[:, 12:].astype('i').T
    assert ((a >= 2) & (b >= 2) & (x >= 0) & (y >= 0) & (x+a <= w) & (y+b <= h)).all()
    assert (a*b).sum() <= PIXELS
    # Difference grid proves non-overlap, including the final texel in each row.
    grid = np.zeros((h+1, w+1), 'i')
    for px, py, sign in ((x, y, 1), (x+a, y, -1), (x, y+b, -1), (x+a, y+b, 1)):
        np.add.at(grid, (py, px), sign)
    grid.cumsum(axis=0, out=grid)
    grid.cumsum(axis=1, out=grid)
    assert grid.max() <= 1 and grid.min() >= 0 and grid.sum() == (a*b).sum()
    # Each occupied UV must address exactly one corner of a record. Recover
    # world XYZ from that corner and verify normal, instance and triangle.
    grid.fill(-1)
    ids = np.arange(n)
    for px, py in ((x, y), (x+a-1, y), (x, y+b-1), (x+a-1, y+b-1)):
        grid[py, px] = ids
    normal = np.cross(frame[:, 1], frame[:, 2])
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    visits = np.zeros(n, int)
    ordinal = 0
    err = 0.
    totals = {}
    for g in scene['surfaces']:
        vi = idx[g['first']:g['first']+g['count']].astype(np.int64)
        total = len(g['instances'])
        delta = offsets[ordinal:ordinal+total]
        ordinal += total
        active = delta != -2**31
        bridge = g['name'].startswith('island.apron.bridge.fixed')
        if g['glass'] or (g['name'].startswith('island.') and not bridge) or g['name'].startswith((
                'lift.', 'train_', 'people.', 'cars.', 'roadstock.', 'traffic.', 'fleet.')):
            assert not active.any(), g['name']
        if not active.any():
            continue
        uid = delta[active, None]+vi[None, :]
        assert uid.min() >= 0 and uid.max() < entries
        valid = uv[uid, 0] != 65535
        assert valid.any(axis=1).all()
        assert np.array_equal(valid[:, ::3], valid[:, 1::3])
        assert np.array_equal(valid[:, ::3], valid[:, 2::3])
        owner, slot = np.nonzero(valid)
        src = vi[slot]
        kinds = vertices['kind'][src]
        deck = (kinds&15) == 4
        if deck.any():
            assert bridge or g['name'].startswith(('wingin.bridge.', 'wingin.flights.',
                                                     'station.link.', 'station.pickup.', 'station.deck'))
            assert (vertices['n'][src[deck],1]>100).all()
        if bridge:
            assert deck.all()
        assert np.isin(kinds[~deck], [0, 1, 6, 7]).all(), g['name']
        u, v = uv[uid[owner, slot]].T
        panel = grid[v, u]
        assert (panel >= 0).all()
        assert (panel.reshape(-1, 3) == panel[::3, None]).all()
        name = g['name'].split('.')[0] if g['name'].startswith(ROOMS) else 'original'
        pixels = a[panel]*b[panel]
        totals[name] = totals.get(name,0) + int(pixels[~deck].sum())
        if deck.any():
            totals['links'] = totals.get('links',0) + int(pixels[deck].sum())
        np.add.at(visits, panel, 1)
        actual = vertices['p'][src]+np.asarray(g['instances'])[active][owner, :3]
        expected = (frame[panel, 0] + (u > x[panel])[:, None]*frame[panel, 1] +
                    (v > y[panel])[:, None]*frame[panel, 2])
        err = max(err, abs(expected-actual).max())
        assert err < .00025, (g['name'], err)
        assert (np.sum(normal[panel]*vertices['n'][src], axis=1) > 125.5).all(), g['name']
    assert (visits == 6).all() and (uv[:, 0] != 65535).sum() == 4*n
    print(f'{n:,} panels, {(a*b).sum():,} texels, {100*(a*b).sum()/(w*h):.1f}% occupied, '
          f'max corner error {err*1e3:.4f} mm')
    assert sum(totals.values()) == 6*(a*b).sum()
    print('Panel texels', {name:n//6 for name,n in sorted(totals.items())})
    return offsets, uv


def check_budget():
    # The high-resolution original chart survives unchanged. The distant
    # rooms stay present even after clipping the available area by 74%.
    ppm = np.array([10.,5.,12.,8.,6.,4.,3.])
    sizes = np.ones((len(ppm),2))
    room = np.array([0,0,1,2,3,4,5])
    keep,size,area,scale = _budget(sizes,ppm,room,125,209)
    assert keep.tolist()==[True,False,True,True,True,True,True]
    assert area.sum()==497 and 0<scale<1
    assert (size[0]==11).all() and (size[keep]>=2).all()
    assert size[keep].prod(axis=1).sum()<=209
    try:
        _budget(sizes,ppm,room,125,140)
    except ValueError:
        pass
    else:
        raise AssertionError('new room silently omitted when its corners cannot fit')
    # Closer at the same height beats both a different floor and a distant
    # location. The camera's Y coordinate is not the renderer's vertical axis.
    quality = _density(np.array([800.,800.,838.]),np.array([-17.1,-12.1,-17.1]),
                       np.full(3,945.),np.ones(3),'t2.wall',
                       [('test','',800.,-945.,-18.6,0,0)])
    assert quality[0]>quality[1] and quality[0]>quality[2]


def check_occlusion():
    points, indices, kinds, surfaces = [], [], [], []
    def add(name,kind,*,moving=False,glass=False):
        start = len(indices)
        for j,k in enumerate(kind):
            n = len(points)
            points.extend([(x+j*6,y,0) for x,y in ((0,0),(4,0),(4,4),(0,4))])
            indices.extend(n+i for i in (0,1,2,0,2,3))
            kinds.extend([k]*4)
        surfaces.append(dict(name=name,first=start,count=len(indices)-start,
                             instances=[(500,-18.6,950,70)],glass=glass,treads=moving))
    add('ingress.stairs',[6,10,11,6],moving=True)
    add('t2.curtain',[3,0x1a])
    add('t2.lobby',[0,0])
    add('cars.bus',[1])
    add('t2.window',[0],glass=True)
    p = np.array(points,dtype='f')
    ix = np.array(indices,dtype='<u4').reshape(-1,1)
    world = dict(surfaces=surfaces)
    rects = occlusion.panels(world,p,ix,np.array(kinds,dtype='u1'))
    # Width four, with a 2 m opening between the two lobby sections. The
    # two moving central treads must not close the gap between the sidewalls.
    assert [(g,x1,x2) for g,_,_,_,x1,_,x2,_ in rects]==[
        (0,500,504),(0,518,522),(2,500,504),(2,506,510)]
    assert not any(g==0 for g,*_ in occlusion.panels(world,p,ix))


def fixture(folder):
    data = dict(vertices=0, indices=0, surfaces=[])
    geometry, draws, edges = [], [], []
    def add(name, poses, kind=1, extra=False, y=0., z=0., ceiling=False, slope=False):
        v = np.zeros(7 if extra else 4, dtype=[('p', '<f4', 3), ('n', 'i1', 3),
                                               ('k', 'u1'), ('other', 'u1', 8)])
        v['p'][:4] = [[0, 0, 0], [3, 0, 0], [3, 1, 0], [0, 1, 0]]
        v['n'] = (0, 0, 127)
        if ceiling:
            v['p'][:4] = [[0,0,0],[126,0,0],[126,0,66],[0,0,66]]
            v['n'] = (0,-127,0)
        if slope:
            v['p'] = [[0,0,0],[0,.6,14],[2,.6,14],[2,0,0]]
            v['n'] = (0,127,-5)
        v['k'] = kind
        idx = np.array([0, 1, 2, 0, 2, 3] + ([4, 5, 6] if extra else []), dtype='<u4')
        data['surfaces'].append(dict(name=name, instances=[(x, y, z, 80) for x in poses],
                                     first=data['indices'], count=len(idx), glass=kind == 3))
        geometry.append(v.tobytes())
        edges.append(bytes(len(v)*8) if kind == 4 else finish_edges(v, idx).tobytes())
        draws.append((idx+data['vertices']).tobytes())
        data['vertices'] += len(v)
        data['indices'] += len(idx)
    add('panes', [0], 3)
    add('station.wall', [4, 12, 32, 32], 6, True)
    add('lift.car', [7])
    add('people.queue', [10])
    add('train_s', [13])
    add('floor', [16], 4)
    add('too far', [920])
    # Exact adjacency remains legal. The second pair overlaps by 1.25 m.
    add('partitions', [18, 21, 26, 27.75])
    add('dom.hall', [625], y=-11.7, z=-63)
    add('wingin.bridge', [-720], y=-4.8, z=-135)
    add('lounge.wall', [342], y=-4.8, z=-30)
    add('t2.wall', [837,871], y=-18.6, z=940)
    add('service.wall', [65], y=-5., z=-8)
    add('reclaim.wall', [61], y=-18.6, z=-31)
    add('ingress.wall', [-100], y=-4.8, z=-72)
    add('cars.bus', [-17], y=-17., z=21)
    add('roadstock.taxi', [22], y=-17., z=21)
    add('aero.bridge', [-2], y=-11.7, z=176)
    add('aero.curb', [95], y=-18.6, z=239)
    add('t2.int.soffit', [462], y=-14.32, z=997, ceiling=True)
    # Floor materials omit edge metadata. Recover both triangles only
    # on eligible decks. Exclude the bridge shell and the central floor.
    add('island.apron.bridge.fixed1_r180', [-468], kind=4, y=-12.5, z=-65, slope=True)
    add('island.apron.bridge.fixed1_r180', [-460], y=-13.5, z=-55)
    add('wingin.bridge.1', [-464], kind=4, y=-14.2, z=-47, slope=True)
    add('station.link.1.1', [76], kind=4, y=-11.7, z=37, slope=True)
    add('station.centerDeck', [0], kind=4, y=-11.7, z=37, slope=True)
    data['spots']=[('t2Domestic','',835,-940,-18.6,0,0)]
    (folder/'KIX.json').write_text(json.dumps(data))
    (folder/'KIX.mesh').write_bytes(b''.join(geometry+draws))
    (folder/'Edges.bin').write_bytes(b''.join(edges))
    map_panels(folder)
    offsets, uv = check(folder)
    assert np.flatnonzero(offsets != -2**31).tolist() == [1, 2, 10, 11, *range(14,22), 24, 25, 26, 27, 29, 30]
    assert np.array_equal(np.ptp(uv[-16:-12],axis=0), [378,198])
    assert offsets[1] < 0 and (uv[(4+offsets[1]):(8+offsets[1])] != 65535).all()
    assert (uv[offsets[1]+8:offsets[1]+11] == 65535).all()


if __name__ == '__main__':
    check_budget()
    check_occlusion()
    with TemporaryDirectory() as temp:
        fixture(Path(temp))
    if len(sys.argv) > 1:
        check(Path(sys.argv[1]))
