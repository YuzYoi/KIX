"""Measure image stability while turning or walking to a fixed camera.

python3 -B Tests/Temporal.py build/KIX.app build/temporal [1280]
Pass --reference previous/reference to compare a shader iteration against
the same previously captured 2x full-resolution frames. All outputs are
unmodified Metal captures. The 2x image is a detail reference, not an
assertion of ground truth.
"""
import argparse
import json
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

DETAILS = 'ceiling runway checkIn stationGates liftLanding'.split()


def capture(app, path, width, native, keys):
    path.mkdir(parents=True, exist_ok=True)
    args = [app.resolve()/'Contents/MacOS/KIX','--capture',path,
            '2' if native else '1',str(width),','.join(keys)]
    if not native:
        args += ['--temporal']
    with open(path/'capture.log','w') as stream:
        subprocess.run(args, stdout=stream, stderr=subprocess.STDOUT, check=True)


def frame(path, width, resample=False):
    with Image.open(path) as im:
        size = width, width*5//8
        if im.size != (tuple(2*x for x in size) if resample else size):
            raise ValueError(f'Unexpected dimensions {im.size} in {path}')
        im = im.convert('L')
        if resample:
            im = im.resize(size, Image.Resampling.LANCZOS)
        return np.asarray(im, dtype=np.float32)[6:-6,6:-6]


def edges(x):
    return np.hypot(x[1:,1:]-x[1:,:-1],x[1:,1:]-x[:-1,1:])


def measure(name, path, reference, width):
    target = frame(reference/(name+'.png'), width, True)
    steady, other, slow, fast, walk = (frame(path/(name+suffix+'.png'), width)
                                        for suffix in ('','-0','-1','-2','-3'))
    def rms(x):
        return np.sqrt(np.mean(x*x))
    sensitivity = edges(target)
    mask = sensitivity > max(20.,np.percentile(sensitivity,90))
    if mask.sum()<80:
        raise RuntimeError(f'{name} lacks sharp details')
    def energy(x):
        return np.mean(edges(x)[mask])/np.mean(sensitivity[mask])
    def quality(x):
        return rms(x-target), energy(x)
    return [rms(steady-other),rms(slow-other),rms(fast-other),rms(walk-other),
            *(value for im in (other,slow,fast,walk) for value in quality(im))]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('width', type=int, nargs='?',default=1280)
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--read', action='store_true', help='recompute from existing frames')
    args=parser.parse_args()
    if args.width<640 or args.width%16:
        parser.error('use a width of at least 640 divisible by 16')
    # A legal spawn can still face a blank wall after a geometry change.
    # Check every published destination, including destinations added later.
    scene = json.loads((args.app/'Contents/Resources/KIX.json').read_text())
    keys = list(dict.fromkeys([s[0] for s in scene['spots']] + DETAILS))
    ref=args.reference or args.out/'reference'
    path=args.out/'balanced'
    if not args.read:
        if not args.reference:
            capture(args.app, ref, args.width*2, True, keys)
        capture(args.app,path,args.width,False,keys)
    rows=[]
    print('RMS Y differences vs. fixed view. Then RMS vs. 2x and relative edge strength for each motion.')
    print('View              steady  pan   turn   walk   fixed        pan         turn        walk')
    for key in keys:
        row = measure(key, path, ref, args.width)
        rows.append(row)
        print(f'{key:17s}',*(f'{v:5.2f}' for v in row))
    values=np.array(rows)
    print(f'{"mean":17s}',*(f'{v:5.2f}' for v in values.mean(axis=0)))
    if not np.isfinite(values).all():
        raise ValueError('Invalid camera comparison')


if __name__=='__main__':
    main()
