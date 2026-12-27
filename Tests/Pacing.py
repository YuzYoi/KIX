"""Verify a background, display-linked replay at the built-in screen's size.

The app requests 60 Hz. Verify the panel setting, Release build and disabled
debug layers separately. The replay does not exercise foreground input.
Use this wrapper for acceptance. Bare --playtest logs are diagnostic only.
The initial two-second run checks for a real compositor timestamp before
spending an hour on a replay that cannot work behind the lock screen.

python3 Tests/Pacing.py KIX.app
python3 Tests/Pacing.py --check build/timing/run{1,2,3}.log
"""
import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import plistlib
import re
import subprocess
import sys


def power_source():
    try:
        output = subprocess.check_output(['/usr/bin/pmset', '-g', 'batt'], timeout=3,
                                         stderr=subprocess.DEVNULL, text=True)
    except (OSError, subprocess.SubprocessError):
        return 'unknown'
    match = re.search(r"^Now drawing from '([^']+)'", output)
    return match.group(1) if match else 'unknown'


def record_context(log, binary, phase):
    info = plistlib.loads((binary.parents[1] / 'Info.plist').read_bytes())
    version = info.get('CFBundleShortVersionString', '?')
    build = info.get('CFBundleVersion', '?')
    digest = hashlib.sha256(binary.read_bytes()).hexdigest()
    print(f'KIX version {version} ({build}), executable SHA-256 {digest}', file=log)
    print(f'Start {datetime.now(timezone.utc).isoformat()}, background CADisplayLink replay, '
          f'{phase}, panel refresh not verified', file=log)
    print(f'Power before: {power_source()}', file=log, flush=True)


def measure(path, runs=None):
    data = path.read_text()

    def get(expr, default=None):
        found = re.findall(expr, data, re.MULTILINE)
        if not found and default is not None:
            return default
        if len(found) != 1:
            raise ValueError(f'expected one match for {expr}, got {len(found)}')
        return float(found[0])

    duration = get(r'^Playtest ([\d.]+)s, drawable ')
    # In older combined logs stderr could land mid-line at a stdout
    # buffer boundary. The complete route marker must still occur once.
    returned = get(r'Guided return to station ([\d.]+) s$', 0)
    samples = get(r'^Present n=(\d+)')
    fps = get(r'^Presented mean ([\d.]+) fps')
    misses = get(r'^Presented mean .* fps, (\d+) intervals')
    p99 = get(r'^Present n=.* p99=([\d.]+)')
    peak = get(r'^Present n=.* max=([\d.]+)')
    cpu_n = get(r'^CPU update \+ submission n=(\d+)')
    gpu_n = get(r'^GPU n=(\d+)')
    cpu = get(r'^CPU update \+ submission n=.* p95=([\d.]+)')
    gpu = get(r'^GPU n=.* p95=([\d.]+)')
    metal = get(r'^Metal peak ([\d.]+) MiB')
    process = get(r'physical footprint peak ([\d.]+) MiB')
    # A discarded drawable and a missed callback have different causes.
    # Only positive compositor timestamps count, including after a stall.
    submitted = get(r'^Drawable events: submitted (\d+)')
    discarded = get(r'^Drawable events: .*discarded (\d+)')
    missing = get(r'^Drawable events: .*no callback (\d+)')
    acquired = get(r'^Drawable acquisition n=(\d+)')
    displayed = get(r'^Frame request to presentation n=(\d+)')
    depth = get(r'^Drawable count (\d+), synchronized 1$', 0)
    bounds = re.findall(r'^Presentation bounds: leading (\d+), trailing (\d+), '
                        r'head ([\d.]+) ms, tail ([\d.]+) ms, span ([\d.]+) ms$', data, re.MULTILINE)
    endpoints = False
    timing = 'missing or duplicate presentation bounds (diagnostic only)'
    if len(bounds) == 1 and fps >= 1:
        leading, trailing, head, tail, span = map(float, bounds[0])
        # Limit each end to one swap-chain fill, including slow startup
        # callbacks. All interior stalls remain in the compositor intervals.
        # The test timer stops on the next tick after its deadline.
        limit = depth * 17.5
        # The printed mean rounds to 0.001 fps. Compare the presented span
        # with the successful requests, allowing for a change in queue depth.
        elapsed = 1000 * samples / fps
        rounding = elapsed * .0005 / (fps - .0005)
        endpoints = (depth in (2, 3) and leading + trailing <= discarded
                     and max(leading, trailing) <= depth and max(head, tail) <= limit
                     and (leading == 0) == (head == 0) and (trailing == 0) == (tail == 0)
                     and abs(span - duration * 1000) <= 33.5
                     and elapsed >= (duration - 1) * 1000
                     and abs(elapsed - (span - head - tail)) <= limit + rounding)
        timing = (f'head {leading:g}/{head:.3f} ms tail {trailing:g}/{tail:.3f} ms '
                  f'requests {span/1000:.3f}s presented {elapsed/1000:.3f}s')
    start = re.findall(r'^Start (\S+), background CADisplayLink replay, run[1-3], ', data, re.MULTILINE)
    build = re.findall(r'^KIX version .* executable SHA-256 ([0-9a-f]{64})$', data, re.MULTILINE)
    identified = len(start) == len(build) == 1
    if identified and runs is not None:
        runs[start[0]] = build[0]
    power = re.findall(r'^Power (before|after): (.*)$', data, re.MULTILINE)
    zones = re.findall(r'^Zone GPU (.+) n=([1-9]\d*) ', data, re.MULTILINE)
    profile = re.search(r'^Renderer .*output 3024x1964, internal 2268x1473, MSAA 4, '
                        r'mirror 756x491, fixed scale 0\.75$', data, re.MULTILINE)
    tests = {
        'profile': bool(profile) and 'requested 60 Hz' in data and
                   bool(re.search(r'^Playtest [\d.]+s, drawable 3024x1964, quality 1$', data, re.MULTILINE)),
        'run identity': identified,
        'power': power == [('before', 'AC Power'), ('after', 'AC Power')],
        'complete route': 930 <= duration and 890 < returned < duration,
        'presentation bounds': endpoints,
        # Final callbacks must have arrived before reporting. Discards are
        # still submitted CPU/GPU work. N presentations yield N-1 intervals.
        'timestamps': missing == 0 and samples+1 == displayed == submitted-discarded,
        'CPU/GPU samples': cpu_n == gpu_n == submitted == acquired == sum(int(n) for _, n in zones),
        'coverage': all(any(zone.startswith(s) for zone, _ in zones) for s in
                        ('Canyon · 中庭', '3F · 出境审查', 'Wing Shuttle ·', '2F · 国际商业区')),
        'mean': fps >= 59.5,
        'p99': p99 <= 17.5,
        'stalls': misses == 0 and peak <= 33.5,
        'cpu': 0 < cpu <= 6,
        'gpu': 0 < gpu <= 13,
        'memory': 0 < metal <= 4096 and 0 < process <= 6144,
        'metal': 'Metal: ' not in data,
    }
    errors = [key for key, ok in tests.items() if not ok]
    print(f'{path}: {fps:.3f} fps | P99 {p99:.3f} ms | max {peak:.3f} ms | '
          f'CPU/GPU P95 {cpu:.3f}/{gpu:.3f} ms | Metal/process peak {metal:.1f}/{process:.1f} MiB | '
          f'CPU/GPU/submitted/displayed {cpu_n:g}/{gpu_n:g}/{submitted:g}/{displayed:g} | '
          f'discarded {discarded:g} missing {missing:g} | {timing} | '
          f'power {"/".join(value for _, value in power) or "unverified"} | '
          + ('FAIL ' + ', '.join(errors) if errors else 'PASS'), flush=True)
    return not errors


def check_runs(logs):
    runs = {}
    passed = True
    for path in logs:
        try:
            if not measure(path, runs):
                passed = False
        except (OSError, ValueError) as error:
            print(f'{path}: FAIL {error}', flush=True)
            passed = False
    if passed and (len(runs) != 3 or len(set(runs.values())) != 1):
        print('FAIL three distinct runs of the same executable required', flush=True)
        return False
    return passed


def run(bundle, timing):
    binary = bundle.resolve() / 'Contents/MacOS/KIX'
    timing.mkdir(parents=True, exist_ok=True)
    for name in ('preflight', 'warmup', 'run1', 'run2', 'run3'):
        path = timing / (name+'.log')
        print('Starting', path, flush=True)
        with path.open('w') as f:
            record_context(f, binary, name)
            args = ['2', '1', '0', '--hold'] if name == 'preflight' else ['930', '1', '-2']
            # Keep diagnostics separate until buffered telemetry has flushed.
            replay = subprocess.run([str(binary), '--playtest', *args], stdout=f,
                                    stderr=subprocess.PIPE, text=True, errors='replace')
            f.write(replay.stderr)
            replay.check_returncode()
            print(f'Power after: {power_source()}', file=f)
        if not re.search(r'^Present n=[1-9]\d* ', path.read_text(), re.M):
            raise SystemExit(f'{path}: no presented frame intervals. Check that the screen is unlocked '
                             'and the desktop is visible. GPU timings alone cannot establish display FPS.')
        if name.startswith('run'):
            yield path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('app', nargs='?', type=Path, default=Path('KIX.app'))
    parser.add_argument('--check', type=Path, nargs=3, help='verify three prior playtest logs')
    parser.add_argument('--output', type=Path, default=Path('build/timing'),
                        help='directory for the measured runs and warm-up logs')
    args = parser.parse_args()
    logs = args.check or run(args.app, args.output)
    sys.exit(0 if check_runs(logs) else 1)
