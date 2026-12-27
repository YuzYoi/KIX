"""Test on-demand high resolution artwork, stationary rendering and immediate wake.

python3 -B Tests/Streaming.py KIX.app
The static reference skips the quiet interval entirely. The on-demand
reference loads every bank. These compare pixels and state, not frame rate.
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import argparse
import json
import re
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image
from Stability import SCENE, FLOORS


def formats(app):
    # Only mutate a disposable copy. Missing optional animation metadata
    # must preserve motion. Malformed required fields must fail cleanly.
    raw = (app/'Contents/Resources/KIX.json').read_bytes()
    errors = {
        'missing': 'Missing resource',
        'root': 'Unknown KIX asset format',
        'gates': 'Missing gate geometry',
        'shape': 'Invalid moving step bounds',
        'order': 'Reversed moving step bounds',
        'value': 'Invalid mesh coordinate',
        'batch': 'Invalid mesh batch',
        'partial': 'Invalid triangle batch',
        'wrapped': 'Invalid mesh index field',
        'typed': 'Invalid mesh index field',
        'distant': 'Invalid reduced index range'
    }
    with tempfile.TemporaryDirectory() as tmp:
        bundle = Path(tmp)/'KIX.app'
        shutil.copytree(app, bundle, symlinks=True)
        path = bundle/'Contents/Resources/KIX.json'
        for tag in (*errors, 'bool', 'omitted'):
            data = json.loads(raw)
            rows = [s for s in data['surfaces'] if s.get('treads')]
            if tag == 'root':
                data = []
            elif tag == 'gates':
                data['gateLayout'].pop()
            elif tag == 'shape':
                rows[0]['treads'] = [False]
            elif tag == 'order':
                rows[0]['treads'] = [[[1, 0, 0], [0, 0, 0]]]
            elif tag == 'value':
                rows[0]['treads'] = [[[[], 0, 0], [1, 1, 1]]]
            elif tag == 'batch':
                data['surfaces'][0] = []
            elif tag == 'partial':
                data['surfaces'][0]['count'] -= 1
            elif tag == 'wrapped':
                data['surfaces'][0]['first'] += 2**32
            elif tag == 'typed':
                data['surfaces'][0]['first'] = []
            elif tag == 'distant':
                data['surfaces'][0].update(farFirst=data['indices']-1, farCount=3, chord=.01)
            elif tag == 'bool':
                for row in rows:
                    row['treads'] = True
            elif tag == 'omitted':
                for row in rows:
                    del row['treads']
            if tag == 'missing':
                path.unlink()
            else:
                path.write_text(json.dumps(data, separators=(',', ':')))
            subprocess.run(['codesign', '--force', '--sign', '-', '--timestamp=none', bundle],
                           check=True, capture_output=True)
            result = subprocess.run([bundle/'Contents/MacOS/KIX', '--capture', tmp, '1', '640',
                                     'station', '--reuse-study'], stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, text=True, timeout=30)
            if result.returncode != int(tag in errors) or errors.get(tag, 'Reused station 0') not in result.stdout:
                raise RuntimeError(f'{tag}, exit {result.returncode}, {result.stdout}')
    print(f'{len(errors)} invalid scenes rejected without abort, 2 legacy scenes drawn')


def compare(left, right):
    with Image.open(left) as first, Image.open(right) as second:
        delta = np.abs(np.asarray(first.convert('RGB'), np.int16) - np.asarray(second.convert('RGB')))
        return int(delta.max()), int((delta > 8).any(axis=2).sum())


def check(app, tmp, width, profile, only):
    def render(mode, keys, w, *flags):
        path = tmp/mode
        cmd = [app/'Contents/MacOS/KIX', '--capture', path, str(profile), str(w),
               ','.join(keys), '--settle', *flags]
        result = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True)
        (path/'render.log').write_text(result.stdout)
        return result.stdout

    failures = []
    if only in (None, 'formats'):
        formats(app)
    if only in (None, 'art'):
        scene = json.loads((app/'Contents/Resources/KIX.json').read_text())
        windows = ['window%02d' % int(gate) for gate in scene['fleet']]
        keys = list(dict.fromkeys(SCENE + FLOORS + windows + ['tailStill1', 'noseStill3']))
        # Force idle HD pages out at each stop, so a previous view cannot
        # mask an omitted bank in the demand calculation.
        log = render('stream', keys, width, '--stream')
        render('eager', keys, width, '--eager')
        times = [float(t) for t in re.findall(r'^Artwork \S+ ([\d.]+) ms', log, re.M)]
        if not times:
            raise RuntimeError('missing artwork timings')
        print(f'Request to ready (including resident pages), {len(times)} stops, '
              f'p50 {np.median(times):.2f} p95 {np.percentile(times, 95):.2f} max {max(times):.2f} ms')

        def diff(key):
            name = key + '.png'
            return compare(tmp/'stream'/name, tmp/'eager'/name)
        with ThreadPoolExecutor(3) as pool:
            rows = list(pool.map(diff, keys))
        print(f'{len(keys)} views, {sum(peak == 0 for peak, _ in rows)} identical, '
              f'largest channel difference {max(rows)[0]}/255')
        for key, (peak, hot) in zip(keys, rows):
            if hot:
                failures.append(f'{key} has {hot} pixels differing by >8 (peak {peak})')
    if only in (None, 'reuse'):
        # The 4F overlook now looks down the atrium towards the moving
        # treads. The old camera faced a service wall and could go idle.
        quiet = ['station', 'hall', 'security', 'arrivals', 'stationGates', 'middleRow', 'deskE']
        live = ['bridge', 'canyon', 'overlook', 'arcade', 'shops', 'gate20',
                'north', 'south', 'tower', 'shuttle']
        w = min(width, 992)
        log = render('reuse', quiet+live, w, '--stream', '--reuse-study')
        render('skip', quiet, w, '--stream', '--reuse-study', '--no-rest')
        counts = {k:int(v) for k,v in re.findall(r'^Reused (\w+) (\d+)', log, re.M)}
        for key in quiet + live:
            expected = 16 if key in quiet else 0
            if counts.get(key) != expected:
                failures.append(f'{key} reused {counts.get(key)} frames, expected {expected}')
        for key in quiet:
            held = compare(tmp/'reuse'/(key+'-held.png'), tmp/'reuse'/(key+'-last.png'))
            resume = key+'-resume.png'
            wake = compare(tmp/'reuse'/resume, tmp/'skip'/resume)
            print(f'{key:12} max delta over hold {held[0]}, on first frame after change {wake[0]}')
            if held[0] or wake[0] > 3:
                failures.append(key+' stale display or overwritten history')
    if failures:
        raise SystemExit('\n'.join(failures))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('app', type=Path, nargs='?', default=Path('build/KIX.app'))
    p.add_argument('--width', type=int, default=1568)
    p.add_argument('--profile', type=int, choices=range(3), default=1)
    p.add_argument('--only', choices=('art', 'reuse', 'formats'))
    p.add_argument('--keep', type=Path, help='save captures to this new directory')
    args = p.parse_args()
    if args.keep:
        args.keep.mkdir(parents=True)
        check(args.app.resolve(), args.keep, args.width, args.profile, args.only)
    else:
        with tempfile.TemporaryDirectory() as folder:
            check(args.app.resolve(), Path(folder), args.width, args.profile, args.only)
