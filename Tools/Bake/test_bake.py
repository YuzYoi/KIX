"""Run python3 -B Tools/Bake/test_bake.py on a ray-tracing Metal Mac."""
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'Cook'))
from lights import _bins


def verify(folder, baker):
    vertices = bytearray()
    indices, surfaces = [], []

    def panel(x, y, z, width, depth, kind=1, name='panel', rgb=(196, 196, 196)):
        base = len(vertices) // 24
        for dx, dz in [(0, 0), (0, depth), (width, depth), (width, 0)]:
            vertices.extend(struct.pack('<3f3bB4B2e', x+dx, y, z+dz, 0, 127, 0, kind, *rgb, 255, 0, 0))
        surfaces.append(dict(name=name, first=len(indices), count=6, glass=kind == 3, instances=[[0, 0, 0, 100]]))
        indices.extend(base + j for j in (0, 1, 2, 0, 2, 3))

    panel(0, 0, 0, 1, 1)
    panel(-2, .15, -2, 2.5, 5, 6)
    for x, kind, name in [(8, 3, 'glass'), (18, 1, 'train_n'), (28, 10, 'steps')]:
        panel(x, 0, 0, 1, 1)
        panel(x-2, .1, -2, 4, 5, kind, name)
    panel(48, 0, 0, 1, 1)
    panel(45, .4, -3, 7, 7, 2, 'lamp', (255, 0, 0))
    panel(65, 0, 0, 14, 14)
    panel(64, .35, -2, 22, 20, 2, 'lamp', (255, 255, 255))
    # 2F station, both airside strips near maximum X, and their central seam.
    station = [(7, 105), (-40, 161), (40, 161), (40, -5), (-40, -5)]
    for x, z in station + [(-836, -103), (836, -102), (0, -96)]:
        panel(x-1, -11.48, z-1, 2, 2, 2)
    panel(79, 1.6, -6, 14, 13, 2, 'white upland', (255, 255, 255))
    data = dict(version=1, surfaces=surfaces, vertices=len(vertices)//24, indices=len(indices))
    (folder/'KIX.json').write_text(json.dumps(data))
    (folder/'KIX.mesh').write_bytes(vertices + struct.pack('<'+'I'*len(indices), *indices))
    subprocess.run([baker, folder], check=True)
    ao = (folder/'AO.bin').read_bytes()
    gi = (folder/'GI.bin').read_bytes()
    surfaces = (folder/'Ground.bin').read_bytes()
    ground = surfaces[3::4]
    moment = (folder/'Moment.bin').read_bytes()
    sheet = (folder/'Canopy.bin').read_bytes()
    assert len(moment) == len(gi) and len(sheet) == 1024*3072*4
    assert len(ao) == data['vertices'] and len(gi) == 768*256*44*4
    assert len(ground) == 8192*2048
    def shadow(x, z):
        return ground[int(14*(32-z))*8192 + int(14*(x+224))]
    assert shadow(.15, .5) < shadow(.95, .5) < 255, 'floor contact falloff'
    assert min(shadow(x, .5) for x in [8.5, 18.5, 28.5]) == 255, 'dynamic ground shadow'
    def airside(x, y, offset):
        return ground[(int((y-76)*8)+offset)*8192 + int((abs(x)+4)*8)]
    # Exercise the extended 2F chart at both old and new station locations.
    for x,z in station:
        i=(163-z)*12*8192 + 7680+x*12
        assert ground[i] < 140, ('station contact',x,z,ground[i])
        outside=i+(-4 if x>0 else 4)*12
        assert ground[outside] > 240, ('station spill',x,z,ground[outside])
    assert airside(-836, 103, 1408) < 140 and airside(836, 102, 1728) < 140, 'wing map'
    assert abs(airside(0, 96, 1408)-airside(0, 96, 1728)) <= 2, 'central seam'
    assert max(ao[:2]) < min(ao[2:4]), 'left edge should be shaded'
    assert min(ao[8:32]) == 255, 'transparent or moving object cast a static shadow'
    assert max(ao[32:36])-min(ao[32:36]) <= 2, 'uniformly shaded quad has a diagonal seam'
    assert min(ao[36:]) == 255, 'light emitter or large panel has contact darkening'

    def texel(x):
        i = ((19*256+128)*768+x)*4
        return gi[i:i+4]

    lamp, exterior = texel(432), texel(414)
    # The transport field is stored in sqrt(linear / 3). Compare linear flux.
    assert lamp[0]**2 > 1.75*lamp[1]**2, 'emissive bleed missing under red lamp'
    # Check direction below a white overhead panel with no intervening floor.
    i = ((20*256+128)*768+470)*4
    assert moment[i+1] > 128, 'incident direction should point towards overhead light'
    assert lamp[3] < exterior[3], 'sky occlusion missing under lamp'


def fixture_scene(folder):
    """Zero-emission blockers make the off/on difference direct fixture light."""
    verts, indices, groups = bytearray(), [], []
    def plate(x, y, z, size, name='screen', kind=6, shifts=(0,)):
        start = len(verts)//24
        for dx, dz in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
            verts.extend(struct.pack('<3f3bB4B2e', x+dx*size/2, y, z+dz*size/2,
                                     0, 127, 0, kind, 0, 0, 0, 255, 0, 0))
        groups.append(dict(name=name, first=len(indices), count=6, glass=kind==3,
                           instances=[[s, 0, 0, 100] for s in shifts]))
        indices.extend(start+j for j in (0, 1, 2, 0, 2, 3))

    # Only the two explicit copies may darken the floor. No origin instance.
    plate(-150, .22, -20, 2, shifts=(22, 34))
    for x in (-160, -55, 46, 145):
        plate(x, -18.6+.22, 16, 2)
        plate(x, -5+.22, -1, 2)
    plate(5, -4.8+.22, -62, 2)
    # Identical downlights above an opaque baffle, an excluded moving lift,
    # and transparent glazing. Shield width is chosen for a partial penumbra.
    plate(-46.5, 1.25, -26.5, .56)
    plate(-22.5, 1.25, -26.5, .56, 'lift.car')
    plate(1.5, 1.25, -26.5, .56, 'glass', 3)
    scene = dict(version=1, surfaces=groups, vertices=len(verts)//24, indices=len(indices))
    (folder/'KIX.json').write_text(json.dumps(scene))
    (folder/'KIX.mesh').write_bytes(verts+np.asarray(indices, dtype='<u4').tobytes())

    # Virtual receiver patches are independent of the blocker geometry. Place
    # opposite colours directly against each other in both atlas directions.
    records = []
    def receiver(x, u, v, px, py, y=0., z=-26.5, size=16):
        origin = np.array((x, y, z))-.5*(np.array(u)+v)
        records.append(struct.pack('<12f4I', *origin, 0, *u, 0, *v, 0, px, py, size, size))

    right, back, up = (.32, 0, 0), (0, 0, -.32), (0, .32, 0)
    receiver(-94.5, right, back, 0, 0)
    receiver(-70.5, right, back, 16, 0)
    receiver(-70.5, right, back, 0, 16)
    receiver(-94.5, right, (0, 0, .32), 32, 0)  # Back of the red receiver.
    receiver(-46.5, right, back, 48, 0)
    receiver(-22.5, right, back, 64, 0)
    receiver(1.5, right, back, 80, 0)
    receiver(-95.5, up, (0, 0, .32), 96, 0, y=1.5)  # Wall normal +X.
    receiver(-95.5, up, back, 112, 0, y=1.5)        # Same wall, normal -X.
    receiver(-94.5, right, back, 128, 0, y=3.)
    receiver(-94.5, right, back, 8190, 254, size=2)
    (folder/'Layout.bin').write_bytes(struct.pack('<4I', 8192, 256, len(records), 0)
                                     + b''.join(records))


def switch_on(folder):
    # Manually specified sources, binned using the same CPU implementation as
    # the full build. No emissive mesh is present in this measurement.
    emitters = [(x, 2.5, -26.5, 8, 1, 0, 0, .30) for x in (-94.5, -46.5, -22.5, 1.5)]
    emitters.append((-70.5, 2.5, -26.5, 8, 0, 0, 1, .30))
    # The following pairs of adjacent texels represent distant places in the
    # terminal. Keep the green channel identical to defeat a colour-only blur.
    emitters.extend([
        (224-.5/14, 2, 32-384.5/14, 7, 1, 0, 0, .18),
        (-192+398.5/8, -16.6, 27.5-255.5/8, 7, 1, 0, 0, .18),
        (-192+601.5/8, -3, 2-63.5/8, 7, 1, 0, 0, .18),
        (4-2000.5/8, -9.7, -76-319.5/8, 7, 1, 0, 0, .18),
    ])
    lamps = np.array(emitters, dtype='<f4')
    grid, ids = _bins(lamps)
    (folder/'Lights.bin').write_bytes(struct.pack('<4I', len(lamps), len(grid), len(ids), 0)
                                     + lamps.tobytes()+grid.tobytes()+ids.tobytes())


def verify_fixtures(folder, baker):
    fixture_scene(folder)
    def bake(name):
        output = folder/name
        output.mkdir()
        subprocess.run([baker, folder, output], check=True)
        def read(key, shape):
            path = output/(key+'.bin')
            assert path.stat().st_size == np.prod(shape)*4, key
            return np.memmap(path, mode='r', dtype='u1', shape=(*shape, 4))
        return (read('Ground', (2048, 8192)), read('Panels', (256, 8192)),
                read('GI', (44, 256, 768)), read('Moment', (44, 256, 768)))

    off, plain, sky, ambient = bake('off')
    switch_on(folder)
    on, panels, gi, moment = bake('on')
    def change(before, after, i):
        # The stored RGB is sqrt(flux / 3). Subtract in linear light.
        return (after[i][..., :3].astype(float)**2-before[i][..., :3].astype(float)**2)*(3/255**2)
    def floor(x, z):
        return int((32-z)*14), int((x+224)*14)
    def red(x):
        return change(off, on, floor(x, -26.5))[0]

    assert off[floor(-150, -20)][3] == 255, 'phantom untranslated blocker'
    for x in (-128, -116):
        assert off[floor(x, -20)][3] < 100, 'missing translated blocker'
    for row, x in enumerate((-160, -55, 46, 145)):
        i = 6272+8*(x+192-96*row)
        for j in (256*row+92, 1024+64*row+24):
            assert off[j, i, 3] < 130 and off[j, i+24, 3] == 255, 'public level strip'
    assert off[1336, 6622, 3] < 125, 'immigration floor contact'
    assert np.array_equal(on[..., 3], off[..., 3]), 'light changed contact visibility'
    assert 1.15 < red(-94.5) < 1.45 and .20 < red(-92.5) < .45, 'lamp falloff'
    assert red(-46.5) < .04 < red(-45.94) < red(-45.4), 'baffle and soft aperture'
    assert min(red(-22.5), red(1.5)) > 1.15, 'glass or moving lift blocked light'
    assert change(off, on, floor(-70.5, -26.5))[2] > 1.15, 'blue light missing'
    for x, y, dx, dy in ((6271, 384, 1, 0), (6670, 255, 0, 1),
                         (6873, 1087, 0, 1), (2000, 1727, 0, 1)):
        leaked = change(off, on, (y+dy, x+dx))[0]
        assert abs(leaked) < .015, ('ground tile leak', x, y, float(leaked))
        assert change(off, on, (y, x))[0] > 1.25, ('boundary lamp missing', x, y)

    # GI must put the first moment above the receiver, and toward the
    # fixture when sampling the two neighbouring probes.
    center = (20, 101, 289)  # world (-94.5, .5, -26.5)
    assert change(sky, gi, center)[0] > .17, 'missing fixture energy in volume'
    assert moment[center][1] > ambient[center][1], 'missing upward angular moment'
    assert int(moment[20, 101, 288, 0]) > int(moment[20, 101, 290, 0])+3, 'reversed light direction'
    gain = change(plain, panels, np.s_[:32, :144])
    assert abs(gain[:16, :16, 2]).max() < .015, 'blue leaked into adjacent red panel'
    assert gain[:16, :16, 0].min() > 1.12, 'red lamp missing from panel'
    for patch in (gain[:16, 16:32], gain[16:32, :16]):
        assert abs(patch[..., 0]).max() < .015, 'red leaked into adjacent blue panel'
        assert patch[..., 2].min() > 1.12, 'blue lamp missing from panel'
    assert abs(gain[:16, 32:64, 0]).max() < .02, 'back face or baffle received light'
    assert gain[:16, 64:96, 0].min() > 1.12, 'transparent or lift occlusion on panel'
    assert gain[:16, 96:112, 0].mean() > .75, 'wall faces away from lamp'
    assert abs(gain[:16, 112:144, 0]).max() < .02, 'wrong receiving or emitting side'
    assert change(plain, panels, np.s_[-2:, -2:])[..., 0].min() > 1.12, 'last chart corner'
    assert not panels[32:254].any() and not panels[16:32, 16:].any(), 'nonzero atlas padding'
    print('Relative red flux at open / shield / penumbra / clear points',
          *(f'{red(x):.3f}' for x in (-94.5, -46.5, -45.94, -45.4)))


if __name__ == '__main__':
    # Keep the test compiler and its fixtures separate from a concurrent app build.
    root = Path('build/fixture-qa')
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as directory:
        folder = Path(directory)
        baker = folder/'baker'
        subprocess.run(['xcrun', 'clang++', '-O3', '-std=c++20', '-fobjc-arc', '-Wall',
                        '-Wextra', 'Tools/Bake/bake.mm', '-framework', 'Metal',
                        '-framework', 'Foundation', '-o', baker], check=True)
        verify(folder, baker)
        verify_fixtures(folder, baker)
    print('Verified AO, all floor charts, directional GI, fixture visibility, '
          'instances, panel orientation and chart isolation')
