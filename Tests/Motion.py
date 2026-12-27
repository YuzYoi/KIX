"""Test motion reprojection in the live Metal pipelines at maximum tower zoom.

python3 -B Tests/Motion.py KIX.app build/motion-check [--profile 2] [--width 1584]
Each pair has the same pose, clock, exposure and jitter phase. In one the
preceding 12 frames move at 60 Hz. In the other, 24 extra frames are held.
The R8 resolve from the moving frame defines masks for each actual aircraft.
"""
import argparse
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

VIEWS = ('nose', 'side', 'tail')
FLIGHTS = ('HO1620', 'ZE916', 'CX565', 'LJ251', 'JL894', 'VN334')


def capture(app, path, width, profile):
    keys = ','.join(f'{part}Move{i}' for i in range(1, 7) for part in VIEWS)
    path.mkdir(parents=True, exist_ok=True)
    with (path/'capture.log').open('w') as log:
        subprocess.run([app.resolve()/'Contents/MacOS/KIX', '--capture', path, str(profile),
                        str(width), keys, '--motion-probe'], stdout=log, stderr=subprocess.STDOUT, check=True)


def dilate(mask, radius):
    p = np.pad(mask, radius, mode='edge')
    n = 2*radius+1
    # Rectangular dilation separated into inexpensive one-dimensional passes.
    h, w = mask.shape
    x = np.logical_or.reduce([p[:, i:i+w] for i in range(n)])
    return np.logical_or.reduce([x[i:i+h] for i in range(n)])


def frame(path, size, mode='RGB'):
    with Image.open(path) as image:
        if image.size != size:
            raise ValueError(f'wrong image size {path}: {image.size} / {size}')
        return np.array(image.convert(mode))


def measure(path, part, i, width, profile):
    stem = f'{part}Move{i}'
    size = width, width*5//8
    scale = .75 if profile == 1 else 1.
    mask = frame(path/(stem+'.pgm'), tuple(int(v*scale) for v in size), 'L')
    base = 193 + 4*(i-1)
    # Blending 1 to 3 geometry samples with the sky gives a partial code.
    # Only use the full tag for the interior and a narrow halo for the edge.
    solid = (mask >= base) & (mask < base+4)
    if (mask == base).sum() < mask.size//100:
        raise ValueError(f'no visible airframe {stem}')
    solid = np.asarray(Image.fromarray(solid).resize(size, Image.Resampling.NEAREST))
    y, x = np.nonzero(solid)
    crop = np.s_[max(0, y.min()-8):y.max()+9, max(0, x.min()-8):x.max()+9]
    rolling = frame(path/(stem+'.png'), size)[crop]
    still = frame(path/(stem+'-settled.png'), size)[crop]
    if np.ptp(still) < 32:
        raise ValueError(f'blank capture {stem}')
    solid = solid[crop]
    inside = ~dilate(~solid, 2)
    rim = dilate(solid, 3) & ~inside
    delta = np.abs(rolling.astype('int16')-still).mean(axis=2)
    def stats(zone):
        d = delta[zone]
        if d.size < 250:
            raise ValueError(f'incomplete coverage {stem}')
        return d.mean(), np.percentile(d, 99), (d > 24).mean()*100
    return (*stats(inside), *stats(rim))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('app', type=Path)
    ap.add_argument('output', type=Path)
    ap.add_argument('--width', type=int, default=1584)
    ap.add_argument('--profile', type=int, choices=(1, 2), default=1)
    ap.add_argument('--existing', action='store_true')
    args = ap.parse_args()
    if args.width < 800 or args.width % 4:
        ap.error('Use a width of at least 800, divisible by 4')
    if not args.existing:
        capture(args.app, args.output, args.width, args.profile)
    print('                 core (MAE / p99 / >24%)        edge (MAE / p99 / >24%)')
    scores = []
    for i, flight in enumerate(FLIGHTS, 1):
        for part in VIEWS:
            s = measure(args.output, part, i, args.width, args.profile)
            print(f'{flight:7} {part:5}', ' '.join(f'{v:8.3f}' for v in s))
            scores.append(s)
    avg = np.mean(scores, axis=0)
    print('Mean         ', ' '.join(f'{v:8.3f}' for v in avg))
    # Bound both the aggregate and every view. Failure with a disabled
    # motion pass is checked on the same assets, without changing the flight.
    limits = np.array([1.5, 18., .20, 3., 23., .40])
    failures = [f'{FLIGHTS[n//3]}/{VIEWS[n%3]}' for n, s in enumerate(scores)
                if not np.isfinite(s).all() or (s > limits).any()]
    # A broken capture that simply saves the last image twice also scores
    # zero. Require a real short-history response across the sequence.
    if any(s[0] == 0. and s[3] == 0. for s in scores):
        raise SystemExit('Identical motion and settled frame: verify temporal history and time step')
    if failures or avg[0] > .85 or avg[3] > 1.9:
        raise SystemExit('Excess moving-frame error: ' + ', '.join(failures))
    print(f'PASS {len(scores)} pairs, {args.width} px, profile {args.profile}')


if __name__ == '__main__':
    main()
