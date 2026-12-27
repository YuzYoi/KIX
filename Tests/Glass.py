"""Paired, offscreen KIX glazing regression. Run from any directory.

python3 -B Tests/Glass.py build/KIX.app build/glass-check [--existing]

Capture quality 1 at 1584x990 with and without the glass pass. --existing
reads the output folder's probes.json, glass/ and clear/ PNGs. New captures
use build/kix-pack to check placement against the app's mesh. The image
measurements include tone mapping, exposure, reflection, film and scattering.
They cannot establish physical transmittance, refraction or a Fresnel curve.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import subprocess
import tempfile

import numpy as np
from PIL import Image

# All coordinates in Blender metres, z at the walker's feet. Each pair aims
# at one physical point, with (x, y, floor, zoom, ROI width, ROI height).
# The open bridge's woven railing is not glazing. Use the fixed pane beside
# the E portal, beyond the cutout for the automatic doors.
PAIRS = {
    'link': ('station.entries.E', (10.41, -27.099, -10.24),
             (10.41, -29.50, -11.7, 1.65, .19, .24), (6.4, -28.11, -11.7, 3.35, .084, .17)),
    'upper': ('Canyon links 4F', (-16.6, -10.218, 1.59),
              (-14.4, -10.218, 0, 1.6, .28, .30), (-15.55, -6.068, 0, 3.25, .07, .25)),
    'lower': ('Canyon links 2F', (5, -11.88, -11.199),
              (8.55, -11.88, -11.7, 3.85, .40, .25), (6.15, -16.2, -11.7, 4.2, .092, .17)),
    # Hold the same carriage window through both angles, clear of the
    # coupling between the departing and arriving passenger cars.
    'shuttle': ('train_n', (-160.47, 86.28, -3.348),
                (-160.47, 88.55, -4.8, 1.5, .26, .22), (-164.43, 87.75, -4.8, 3.6, .075, .20)),
    'apron': ('air_shell_1_0', (16., 112.05452, -10.4),
              (16., 110., -11.7, 2., .20, .16), (11.25, 110., -11.7, 3.7, .08, .165)),
}
# The skylight film scattered too much light on the three -X bays. Keep
# each crop independent and include the opposite, sunward control.
SKY = (14.4, -14.62, 0, 2.3, .22, .22)
PROBES = {
    'skylight': ('Main truss', (17.05, -13.2, 8.004333), SKY),
    'skylight10': ('Main truss', (11.75, -8.85, 8.229708), SKY),
    'skylight20': ('Main truss', (11.75, -11.8, 8.073556), SKY),
    'skylight30': ('Main truss', (11.75, -13.2, 8.004333), SKY),
    'shopGlass': ('retail.dior.display', (25.48, 86.4595, -10.621), (25.48, 88.17, -11.7, 1.68, .32, .23)),
    'trainGlass': ('air_station_-158', (-160.47, 86.58, -3.345), (-161.3, 89.3, -4.8, 1., .20, .21)),
}
for name, (surface, point, front, side) in PAIRS.items():
    PROBES[name+'Pane'] = surface, point, front
    PROBES[name+'Oblique'] = surface, point, side


def box(w, h, y=.5):
    return (.5-w/2, y-h/2, .5+w/2, y+h/2)


# Headless advances the train for these two views only. Preserve the cabin
# checks, but do not attribute views through different windows to one pane.
RIDE = {'trainPane': (.561, .397, .843, .560), 'trainOblique': (.575, .449, .621, .550)}
GATES = {'window03': box(.085, .106), 'window11': box(.14, .106),
         'window20': box(.14, .106), 'window24': box(.14, .065, .521)}
REGIONS = {k: box(*pose[-2:]) for k, (_, _, pose) in PROBES.items()} | GATES | RIDE

Y = np.array([.2126, .7152, .0722], np.float32)
s = np.arange(256, dtype=np.float32) / 255
LINEAR = np.where(s <= .04045, s/12.92, ((s+.055)/1.055)**2.4)


def gray(rgb):
    return rgb @ Y


def read(path, key):
    with Image.open(path / f'{key}.png') as im:
        if im.format != 'PNG' or im.size != (1584, 990):
            raise ValueError(f'{key} requires native 1584x990 PNG output')
        if 'A' in im.getbands() and im.getchannel('A').getextrema() != (255, 255):
            raise ValueError(f'{key} unexpected transparency')
        return np.array(im.convert('RGB'))


def edges(rgb):
    # 2x2 prefilter for subpixel jitter. Compare gradients at the same
    # locations and orientation, excluding weak or flat clear reference pixels.
    y = gray(rgb)
    h, w = y.shape[0]//2, y.shape[1]//2
    y = y[:h*2, :w*2].reshape(h, 2, w, 2).mean(axis=(1, 3))
    return np.stack((y[1:-1, 2:]-y[1:-1, :-2], y[2:, 1:-1]-y[:-2, 1:-1]), axis=-1)


def measure(key, glass, clear):
    left, top, right, bottom = REGIONS[key]
    h, w = clear.shape[:2]
    area = np.s_[round(h*top):round(h*bottom), round(w*left):round(w*right)]
    x, y = clear[area], glass[area]
    a, b = edges(x), edges(y)
    energy = (a*a).sum(axis=-1)
    mask = energy >= max(9, np.percentile(energy, 75))
    if mask.sum() < 64:
        raise ValueError(f'{key} too few clear reference edges')
    a, b, energy = a[mask], b[mask], energy[mask]
    weight = np.minimum(1.0, np.percentile(energy, 90)/energy)
    # Least-squares edge gain and cosine similarity of matched gradients.
    # Cap extreme weights so a sharp window frame cannot dominate the result.
    ab = ((a*b).sum(axis=1)*weight).sum()
    aa = (energy*weight).sum()
    bb = ((b*b).sum(axis=1)*weight).sum()
    delta = np.abs(x.astype(np.float32)-y)
    return dict(lum=float(gray(LINEAR[y]).mean()/max(gray(LINEAR[x]).mean(), 1.e-6)),
                gain=float(ab/aa), corr=float(ab/np.sqrt(max(1.e-6, aa*bb))),
                mae=float(delta.mean()), q95=float(np.percentile(delta.mean(axis=2), 95)),
                coverage=float((delta.max(axis=2)>=2).mean()), edges=int(mask.sum()))


def fixed_poses():
    poses = {}
    for key, (_, target, (x, y, z, zoom, *_)) in PROBES.items():
        dx, dy, dz = np.subtract(target, (x, y, z+1.65))
        poses[key] = [x, y, z, math.atan2(dx, dy), math.atan2(dz, math.hypot(dx, dy)), zoom]
    return poses


def cameras(scene):
    poses = fixed_poses()
    # Use the gate viewpoints in this build at the actual World::atWindow zoom.
    gates = {g['gate']: g['window'] for g in scene['gateLayout']}
    for key in GATES:
        gate = int(key[-2:])
        poses[key] = gates[gate] + [2. if gate == 24 else 2.88]
    return poses


def grid(key):
    left, top, right, bottom = REGIONS[key]
    return np.meshgrid(np.linspace(left, right, 7), np.linspace(top, bottom, 7))


def sky_patches(key, geometry, glass, clear):
    # The support steel can mask a bright pane in the whole-crop average.
    # Compare 5x5 patches on the rays where opaque geometry is not in front.
    u, v = grid(key)
    pts = geometry[key]['visible_rays']
    x = (u.ravel()[pts]*glass.shape[1]).astype(int)
    y = (v.ravel()[pts]*glass.shape[0]).astype(int)

    def samples(frame):
        return [gray(LINEAR[frame[j-2:j+3, i-2:i+3]]).mean() for i, j in zip(x, y)]

    ratios = np.asarray(samples(glass))/np.maximum(samples(clear), 1.e-6)
    return np.percentile(ratios, [5, 95]).tolist()


def rays(key, pose):
    # Renderer::frame, 1584x990 at quality 1 -> 1188x742 before resolve.
    x, y, z, yaw, pitch, zoom = pose
    s, c = math.sin(yaw), math.cos(yaw)
    a, b = math.sin(pitch), math.cos(pitch)
    u, v = grid(key)
    dirs = ([s*b, c*b, a] + .67/zoom * (
        (2*u.reshape(-1, 1)-1)*1188/742*[c, -s, 0] + (1-2*v.reshape(-1, 1))*[-s*a, -c*a, b]))
    return np.array([x, y, z+1.65]), dirs


def mesh_rays(scene, path):
    """Intersect bounded bundles of rays with the packed, instanced scene."""
    raw = np.memmap(path, mode='r', dtype='u1')
    nv = scene['vertices']
    xyz = np.ndarray((nv, 3), '<f4', buffer=raw, strides=(24, 4))
    indices = np.ndarray((scene['indices'],), '<u4', buffer=raw, offset=nv*24)

    def world(p):
        return np.asarray(p)[..., [0, 2, 1]]*[1, -1, 1]

    instances = []
    bounds = []
    for m in scene['surfaces']:
        corners = world([m['lo'], m['hi']])
        for origin in world(m['instances']):
            instances.append((m, origin))
            bounds.append(corners+origin)
    lower, upper = np.min(bounds, axis=1), np.max(bounds, axis=1)

    def cast(eye, directions, far):
        hits = [[] for _ in directions]
        points = np.vstack((eye, eye+directions*far))
        lo, hi = points.min(0)-.001, points.max(0)+.001
        for i in np.flatnonzero(((lower < hi) & (upper > lo)).all(1)):
            m, offset = instances[i]
            tri = indices[m['first']:m['first']+m['count']].reshape(-1, 3)
            points = world(xyz[tri])+offset
            points = points[((points.min(1) < hi) & (points.max(1) > lo)).all(1)]
            if not len(points):
                continue
            a, b, c = points.transpose(1, 0, 2)
            u, v, delta = b-a, c-a, a-eye
            normals = np.cross(u, v)
            # Plane intersection and barycentric coordinates, two-sided.
            den = np.einsum('ij,kj->ik', normals, directions)
            den[np.abs(den) < 1.e-12] = np.nan
            d = (normals*delta).sum(1)[:, None]/den
            p = np.einsum('ij,kj->ik', np.cross(v, delta), directions)/den
            q = np.einsum('ij,kj->ik', np.cross(delta, u), directions)/den
            for t, j in zip(*np.where((d >= .055) & (d < far) & (p >= -1.e-6) &
                                       (q >= -1.e-6) & (p+q <= 1.000001))):
                hits[j].append((d[t, j], m['name'], m['glass'], i, normals[t]))
        return [sorted(row, key=lambda h: h[0]) for row in hits]
    return cast


def verify(scene, mesh, poses):
    cast = mesh_rays(scene, mesh)
    report = {}
    for key, pose in poses.items():
        eye, directions = rays(key, pose)
        center = directions[len(directions)//2]
        if key in GATES:
            # The first opaque triangle at the sampled centre must be on
            # this gate's own aircraft, never a wall, post or jet bridge.
            gate = str(int(key[-2:]))
            body = 'island.apron.jet20' if gate == '20' else 'fleet.'+scene['fleet'][gate]['flight']+'.body'
            line = cast(eye, center[None], 100.)[0]
            if not line or not line[0][2] or next((h[1] for h in line if not h[2]), '') != body:
                raise ValueError(f'{key}: no clear view through glazing to {body}')
            name, target = line[0][1], eye+center*line[0][0]
        else:
            name, target, _ = PROBES[key]
        hits = cast(eye, directions, 1.6*math.dist(eye, target))
        pane = next((h for h in hits[len(hits)//2] if h[2] and h[1] == name), None)
        if pane is None or math.dist(eye+center*pane[0], target) > .005:
            raise ValueError(f'{key}: centre ray missed {name} at {target}')
        # Allow transparent layers ahead of the intended pane, e.g. the
        # platform screen. A steel frame ahead of the target blocks the ray.
        def visible(row):
            for _, _, glass, instance, _ in row:
                if not glass:
                    return False
                if instance == pane[3]:
                    return True
            return False
        clear = [visible(row) for row in hits]
        # Sky patches include opaque rafters by design, so that gradients
        # can be compared against the no-glass reference. Count them too.
        sky = key.startswith('skylight')
        if sum(clear) < (28 if sky else len(clear)):
            raise ValueError(f'{key}: only {sum(clear)}/49 rays reach {name}')
        normal = pane[4]/np.linalg.norm(pane[4])
        angle = math.degrees(math.acos(min(1., abs(center @ normal)/np.linalg.norm(center))))
        report[key] = dict(surface=name, instance=int(pane[3]), point=(eye+center*pane[0]).tolist(),
                           angle_deg=angle, unobstructed=sum(clear), samples=len(clear))
        if sky:
            report[key]['visible_rays'] = np.flatnonzero(clear).tolist()
        if key in GATES:
            report[key]['aircraft'] = body
    for key in PAIRS:
        a, b = report[key+'Pane'], report[key+'Oblique']
        if (a['instance'] != b['instance'] or math.dist(a['point'], b['point']) > .005 or
                a['angle_deg'] > 25 or b['angle_deg'] < 60):
            raise ValueError(f'{key}: expected one pane at near-normal and grazing incidence')
    return report


def capture(app, out):
    app = app.resolve()
    exe = app / 'Contents/MacOS/KIX'
    resources = app / 'Contents/Resources'
    scene = json.loads((resources/'KIX.json').read_text())
    poses = cameras(scene)
    # Staging prevents a skipped or unrecognised view from reusing stale
    # images. Validate the mesh shipped in the same app, never the worktree.
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        root = Path(tmp)
        # An isolated build may use a different pack format than the last
        # local release. Prefer the reader built alongside this executable.
        packer = app.parent/'kix-pack'
        if not packer.is_file():
            packer = Path(__file__).resolve().parents[1]/'build/kix-pack'
        if not packer.is_file():
            raise FileNotFoundError('Build kix-pack before running the glass capture.')
        mesh = root/'KIX.mesh'
        subprocess.run([packer, '--extract', resources/'KIX.pack', 'KIX.mesh', mesh], check=True, timeout=60)
        geometry = verify(scene, mesh, poses)
        camera_file = root/'cameras.json'
        camera_file.write_text(json.dumps(poses))
        orders = []
        for name, flags in [('glass', []), ('clear', ['--no-glass'])]:
            folder = root / name
            folder.mkdir()
            logs, order = [], []
            for spec, expected in [('@'+str(camera_file), poses), (','.join(RIDE), RIDE)]:
                result = subprocess.run([exe, '--capture', folder, '1', '1584', spec, *flags],
                                        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=120)
                if result.returncode:
                    raise RuntimeError(f'{name} capture exited {result.returncode}\n{result.stdout}')
                logs.append(result.stdout)
                keys = re.findall(r'^(\w+) [\d.]+ms \d+ draws ', result.stdout, re.M)
                if sorted(keys) != sorted(expected) or '1584x990 profile=1' not in result.stdout:
                    raise RuntimeError(f'Incomplete quality 1 capture for {name}\n{result.stdout}')
                order.extend(keys)
            (folder/'capture.log').write_text(''.join(logs))
            orders.append(order)
            for key in REGIONS:
                if not (folder/f'{key}.png').is_file():
                    raise RuntimeError(f'Missing {name}/{key}.png')
        if orders[0] != orders[1]:
            raise RuntimeError('Camera order changed between captures. Temporal jitter would differ.')
        for folder in (root/'glass', root/'clear'):
            dest = out / folder.name
            dest.mkdir(exist_ok=True)
            for source in folder.iterdir():
                source.replace(dest/source.name)
        probes = dict(poses=poses, geometry=geometry, regions=REGIONS)
        (out/'probes.json').write_text(json.dumps(probes, indent=2, allow_nan=False)+'\n')


def problems(key, r):
    # Broad relative limits against each view's own no-glass reference.
    # Airframes must remain legible. Strong reflected detail is expected
    # near grazing incidence, and the roof has a separate diffusing film.
    low, high, gain, similarity, error = .68, 1.55, .66, .80, 25
    if key.startswith('window'):
        low, high, gain, similarity, error = .76, 1.25, .76, .89, 16
    elif key.endswith('Oblique'):
        low, high, gain, similarity, error = .45, 1.90, .36, .60, 50
    elif key.startswith('skylight'):
        low, high, gain, similarity, error = .45, 1.15, .50, .75, 35
    if r['mae'] < .25 or r['coverage'] < .03:
        yield '玻璃开关几乎无差异'
    if r['mae'] > error or not low <= r['lum'] <= high:
        yield '亮度或颜色偏移过大'
    if not gain <= r['gain'] <= 1.45 or r['corr'] < similarity:
        yield '原有边缘或结构明显失真'


def evaluate(out, geometry):
    rows, pairs, failures = {}, {}, []
    seen = {'glass': {}, 'clear': {}}
    print('机位              亮度比  边缘增益 梯度相似度 RGB均差   P95   变化占比')
    for key in REGIONS:
        try:
            frames = []
            for mode, other in seen.items():
                rgb = read(out/mode, key)
                digest = hashlib.sha256(rgb).digest()
                if digest in other:
                    failures.append(f'{mode}/{key} 与 {other[digest]} 重复')
                other[digest] = key
                frames.append(rgb)
            r = rows[key] = measure(key, *frames)
            if key.startswith('skylight'):
                lo, hi = r['unobstructed_lum_p05_p95'] = sky_patches(key, geometry, *frames)
                if lo < .45 or hi > 1.15:
                    failures.append(f'{key} 天窗无遮挡区域亮度异常 ({lo:.3f}–{hi:.3f})')
        except (ValueError, OSError) as e:
            failures.append(f'{key} {e}')
            continue
        failures.extend(f'{key} {message}' for message in problems(key, r))
        print(f"{key:<16} {r['lum']:6.3f}  {r['gain']:6.3f}    {r['corr']:6.3f}  "
              f"{r['mae']:6.2f}  {r['q95']:6.2f}  {r['coverage']:6.1%}")
        if key.startswith('skylight'):
            print(f"  天窗无遮挡 {geometry[key]['unobstructed']}/49 点，局部亮度比 P05–P95 {lo:.3f}–{hi:.3f}")
    for name in PAIRS:
        normal, oblique = name+'Pane', name+'Oblique'
        if not (normal in rows and oblique in rows):
            continue
        a, b = geometry[normal]['angle_deg'], geometry[oblique]['angle_deg']
        ratio = rows[oblique]['mae']/max(.01, rows[normal]['mae'])
        pairs[name] = dict(angles_deg=[a, b], oblique_to_normal_mae=ratio)
        print(f'{name:<8} 取样中心网格入射角 {a:4.1f}° → {b:4.1f}°    玻璃开关平均差异比 {ratio:.2f}×')
    # Changing viewpoint changes the background too. Require a consistent
    # response across several locations, not a strict law for each view.
    ratios = [p['oblique_to_normal_mae'] for p in pairs.values()]
    if len(ratios) == len(PAIRS) and np.median(ratios) < 1.15:
        failures.append('多处掠视与正视画面差异未明显拉开')
    return dict(views=rows, pairs=pairs, failures=failures)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('app', type=Path)
    p.add_argument('out', type=Path)
    p.add_argument('--existing', action='store_true', help='reuse glass/ and clear/ without launching the app')
    args = p.parse_args()
    out = args.out.resolve()
    if not args.existing:
        out.mkdir(parents=True, exist_ok=True)
        try:
            capture(args.app, out)
        except (OSError, ValueError, subprocess.SubprocessError, RuntimeError) as e:
            raise SystemExit(f'Glass capture: {e}') from e
    elif not out.is_dir():
        p.error(f'No existing output folder {out}')
    note = '同机位有玻璃与无玻璃的画面差异，包含反射、曝光与色调映射。亮度比不代表物理透光率。'
    print(note)
    if not (out/'probes.json').is_file():
        p.error('No probes.json. Recapture the scene with the current test.')
    probes = json.loads((out/'probes.json').read_text())
    if (probes['regions'] != {k: list(v) for k, v in REGIONS.items()} or
            any(probes['poses'].get(k) != v for k, v in fixed_poses().items())):
        p.error('Probe definitions have changed. Recapture the scene.')
    result = evaluate(out, probes['geometry'])
    result.update(poses=probes['poses'], geometry=probes['geometry'])
    result.update(note=note, regions=REGIONS, size=[1584, 990], quality=1,
                  metrics=dict(lum='mean linearized sRGB luminance ratio, glass / clear',
                               gain='paired gradient regression slope',
                               corr='weighted cosine between paired gradients',
                               mae='mean absolute RGB channel difference on 0..255',
                               q95='95th percentile of per-pixel mean absolute RGB differences',
                               coverage='fraction of pixels differing by >=2 in any channel',
                               unobstructed_lum_p05_p95='sky luminance ratios at unobstructed 5x5 patches',
                               edges='number of clear reference gradients compared'))
    (out/'summary.json').write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)+'\n')
    if result['failures']:
        raise SystemExit('\n'.join(result['failures']))
    print(f"通过 {len(result['views'])} 组画面对照，{len(result['pairs'])} 组正视与斜视比较。")


if __name__ == '__main__':
    main()
