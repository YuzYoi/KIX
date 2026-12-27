#!/usr/bin/env python3
"""Review old KIX experiments. Run from a quiet checkout, after stopping test jobs.

  python3 -B Tools/Cleanup.py
  python3 -B Tools/Cleanup.py --category cache --files
  python3 -B Tools/Cleanup.py --category cache --trash <digest-from-that-preview>

For new experiments, use tempfile.TemporaryDirectory(dir='build/scratch', prefix='task-')
in the test driver. Copy selected evidence out before leaving the context. This
script never collects scratch, newer revisions, or arbitrary user-supplied paths.
"""
import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / 'build'
END = datetime(2026, 12, 27, tzinfo=timezone.utc).timestamp()
DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW

# Enumerate individual Dec 26 experiments. Omit baselines, references, final
# builds, reports, source assets and every other build tree.
STUDIES = {
    'stability/inside': 'day1 day2 day3 mesh1 ' + ' '.join(f'room{i}' for i in range(1, 13)),
    'stability/checkin': 'buildA buildB trial1 tx0 tx1 tx2 tx3 plaza wings',
    'stability/field': 'access gates jets northfix roadstock shore',
    'stability/tiles-geo': 'graphics/G0 graphics/G1 graphics/G2 canyon/V1 canyon/V2 threshold/T1',
    'stability/streams': 'proto',
    'canfinish': 'v0 v1 fast sign/beta jetways/shape',
    'wave-control': 'native small',
    'wave-gate': 'scenario signs/stage signs/join testlights',
    'wave-retail': 'compat signage signage/Compat signage/folios',
    'wave-station': 'combined withControl physical type recheck/whole',
    '': ('wave-retail wave-station wave-island wave-island/joint wave-island/markings '
         'wave-control wave-checkin wave-checkin/real wave-fleet wave-fleet/optic '
         'wave-gate/paint/native wave-arrhall/project wave-canyon/confirm depfinish '
         'marks-asia/native marks-china/dev marks-east/check marks-korea/native'),
}
TILES = ('MS33 MS40 fix8 fix8un floorHeld floorNoMirror floorNoTex floorStill floorUnrot '
         'mask8 maskA maskall8 maskall8b mipD mipMS mipMSD pyr8 pyr8c pyr8fx tile8 tilesA zero8')
APPS = {
    'stability': TILES + ' day1Cap day2Cap day3Cap day4Cap mesh1 mesh2 q2 q3 t33 t50 tempB tileMS8 tilePyr8',
    'stability/tiles-geo': 'v1 transfer/g4 transfer/g6',
    'stability/tiles-geo/t1-test': ' '.join(f'{x}/Surface' for x in (
        'centAO centAll centColor centNorm centTones centTonesClipped centTonesEdges centUV centWorld '
        'clampenv env1 limhdr mirr4 nancol noglow nomirror safeAO spec tcNoDistort testenv').split()),
    'glass': ('airframeA bareMetal bayStudy biasStatic bounceA coarse curvedStatic diffuserC '
              'fieldE flightA flightsA gateA islandsA islandsB islandsC islandsD '
              'lensNative lensUnshaded marksA marksB marksC materialC metalSyntax motionB noMotion '
              'oaka oakb oakc opticA optical opticsD packA radiiA radiiB receiverB roundD '
              'satin signC slopeA soft stalls tarmacA teamB towerUI stableA stableB'),
    'wave-retail': 'A B C D Angles-A Angles-B Angles-C Angles-D',
    'wave-retail/signage': 'A Angles-A Compat/B Compat/C Compat/Angles-B Compat/Angles-C',
    'canfinish': 'v0/Canyon v1/Canyon fast/Canyon fast/Timing sign/beta/Canyon cut/Canyon',
    'wave-station': 'combined/QA withControl/QA type/QA physical/QA',
    'wave-gate': 'scenario/KIX scenario/Native signs/stage/KIX testlights/KIX paint/native/Flat',
    'wave-control': 'small/B small/F View',
}
CAMERAS = ('arcade arrivals bridge canyon checkD12 checkIn crossing deskE gate20 hall liftLanding '
           'linkOblique nearBridge north overlook security shops shuttle south station stationGates')
LUMA = {f'{name}.luma' for name in CAMERAS.split()}
RESOURCES = set(('KIX.mesh KIX.json Finish.png Sky.png Signs.png AO.bin Canopy.bin Edges.bin GI.bin '
                 'Ground.bin Materials.bin Moment.bin Panels.bin PanelUV.bin Sun.bin Apron.bin').split())
RESOURCES.update(f'Signs{i}{small}.png' for i in range(8) for small in ('', '.small'))
CACHE = RESOURCES | {'Layout.bin', 'Lights.bin'} | {f'P{i}.png' for i in range(6)}
CACHE.update(f'Signs{i}{small}.bin' for i in range(8) for small in ('', '.small'))
APP = {'Contents/Info.plist', 'Contents/_CodeSignature/CodeResources', 'Contents/MacOS/KIX',
       'Contents/MacOS/Canyon'} | {'Contents/Resources/' + s for s in
       RESOURCES | {'KIX.pack', 'AppIcon.icns', 'Assets.car', 'Terminal.metal'}}


# Each sequence ends in a retained capture. No globbing of pictures, even
# inside old test folders. Both Metal logs and the two image headers must agree.
RENDERS = {}
for folder, log, versions in (
    ('glass', 'log', 'stableA stableB stableC'),
    ('glass', 'log', 'marksA marksB marksC marksD'),
    ('glass', 'log', 'islandsA islandsB islandsC islandsD islandsE'),
    ('glass', 'imaging.log', 'islandsA/qa islandsB/qa islandsC/qa'),
    ('glass', 'log', 'flightA flightB'),
    ('glass', 'log', 'airframeA airframeB'),
    ('stability', 'p.log', 'splitA1 tilePyr81 tileMS81 t331 t501 splitFirst1'),
    ('stability/inside', 'log', 'room7/look room9/look room10/look room12/look'),
    ('wave-checkin/real', 'capture.log', 'r1 r2 r3 r4 r5 r6 r7 r8 r9'),
    ('wave-station/physical', 'frames.log', 'v1 v2 v3 v4 v5'),
    ('wave-control', 'capture.log', 'b2 b3 b5'),
    ('wave-control', 'capture.log', 'glass2 glass4 glass5'),
    ('wave-fleet/optic', 'capture.log', 'c2 c4 c5'),
    ('wave-fleet', 'render.log', 'a5 a6 a7'),
    ('wave-fleet', 'render.log', 't0x48 t1x48 t2x48 t3x48'),
    ('marks-china', 'render.log', 'caseB caseC caseD enamel caseE'),
    ('marks-east/check', 'render.log', 'metal4b metal5 metal6'),
):
    *earlier, newest = versions.split()
    RENDERS.update({Path(folder, v): (Path(folder, newest), log) for v in earlier})


def candidates():
    for base, trials in STUDIES.items():
        for name in trials.split():
            trial = Path(base, name)
            yield 'cache', trial / 'Assets/Cooked'
            yield 'export', trial / 'Assets/GLB/KIX.glb'
            yield 'pack', trial / 'build/KIX.pack'
            if trial.parent == Path('stability/inside') and name.startswith('room'):
                yield 'app', trial / 'build/KIX.app'
    for name in ('cooked-A', 'Compat/cooked-B', 'Compat/cooked-C'):
        yield 'cache', Path('wave-retail/signage', name)
    for name in ('stability/checkin/simmesh', 'wave-checkin/paint/native/new'):
        yield 'cache', Path(name)
    for name in ('wave-gate/paint/native/compiled', 'marks-korea/native/mixed', 'walkreview/exterior/scene',
                 *(f'wave-station/physical/v{i}/preview' for i in range(1, 5))):
        yield 'bake', Path(name)
    for base, trials in APPS.items():
        for name in trials.split():
            yield 'app', Path(base, name + '.app')
    for path in RENDERS:
        yield 'render', path
    for name in TILES.split():
        yield 'luma', Path('stability', name, 'tiles')


@contextmanager
def directory(path, base=BUILD, create=False):
    """Resolve every component from a pinned descriptor, never through links."""
    if path.is_absolute() or '..' in path.parts:
        raise RuntimeError('Unsafe relative path')
    fd = os.open(base, DIRECTORY)
    try:
        for part in path.parts:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    pass
            child = os.open(part, DIRECTORY, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


BAKE = {s for s in RESOURCES if s.endswith('.bin')} | {'KIX.mesh'}
KINDS = ('app', 'cache', 'luma', 'bake', 'export', 'pack', 'render')


def busy():
    # Include mapped executables, open files and working directories. Fail
    # closed if the system cannot supply a process snapshot.
    output = subprocess.check_output(['/usr/sbin/lsof', '-nP', '-F0n'])
    opened = {Path(os.fsdecode(s[1:])) for s in output.split(b'\0') if s.startswith(b'n/')}
    if not opened:
        raise RuntimeError('No open-file inventory available')
    # A process working anywhere in a study holds the whole study.
    return {p.relative_to(BUILD).parts[0].casefold() for p in opened if BUILD in p.parents}


def protected():
    held = {Path(p) for p in busy()}
    for base, dirs, files in os.walk(ROOT, onerror=fail):
        folder = Path(base)
        if BUILD in folder.parents and ('.git' in dirs or '.git' in files):
            held.add(folder.relative_to(BUILD))
            dirs.clear()
            continue
        dirs[:] = [d for d in dirs if d != '.git']
        project = folder == ROOT or folder.relative_to(ROOT).parts[0] in {
            'Source', 'Tests', 'Tools', 'References', 'Shaders', 'Assets'}
        for name in dirs + files:
            p = Path(base, name)
            if p.is_symlink():
                target = p.resolve()
                if BUILD in target.parents:
                    held.add(target.relative_to(BUILD))
            elif project and p.suffix in ('.md', '.txt', '.py', '.sh', '.html', '.hpp', '.mm', '.json'):
                if p.is_file() and p != Path(__file__).resolve():
                    for match in re.finditer(rb'\bbuild/([A-Za-z0-9_-]+)', p.read_bytes()):
                        held.add(Path(match[1].decode()))
    return {Path(str(p).casefold()) for p in held}


def fail(error):
    raise error


def fingerprint(s):
    return s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def read_old(fd, name, size):
    s = os.stat(name, dir_fd=fd, follow_symlinks=False)
    if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or s.st_dev != BUILD.lstat().st_dev:
        return None, b''
    if s.st_uid != os.getuid() or max(s.st_mtime, s.st_ctime) >= min(END, time.time() - 8 * 3600):
        return None, b''
    f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    try:
        if fingerprint(os.fstat(f)) != fingerprint(s):
            raise RuntimeError('File changed during review')
        return s, os.read(f, size)
    finally:
        os.close(f)


def frames(path, log):
    captures = {}
    with directory(path) as fd:
        info, text = read_old(fd, log, 512_000)
        header = re.findall(rb'^Apple M5 (\d+)x(\d+) profile=\d+$', text, re.M)
        if len(header) != 1:
            return {}
        dimensions = b''.join(int(n).to_bytes(4, 'big') for n in header[0])
        keys = re.findall(rb'^([A-Za-z0-9_-]+) [\d.]+ms \d+ draws \d+ triangles \d+ occluded$', text, re.M)
        if log == 'p.log' and b' draws=' in text:
            keys = re.findall(rb'^=== ([A-Za-z0-9_-]+)$', text, re.M)
        for key in set(keys):
            name = key.decode() + '.png'
            try:
                s, png = read_old(fd, name, 56)
            except FileNotFoundError:
                continue
            if (s and abs(info.st_mtime - s.st_mtime) < 90 and png.startswith(b'\x89PNG\r\n\x1a\n')
                    and png[16:24] == dimensions and png[37:41] == b'sRGB' and png[50:54] == b'eXIf'):
                captures[name] = (fingerprint(s), dimensions)
    return captures


def inspect(kind, path):
    if kind == 'render':
        newer, log = RENDERS[path]
        kept = frames(newer, log)
        files = {n: sig for n, (sig, size) in frames(path, log).items()
                 if n in kept and kept[n][1] == size and kept[n][0][5] > sig[5]}
        return (files, {}) if files else None
    if kind in ('export', 'pack'):
        with directory(path.parent) as fd:
            s, buf = read_old(fd, path.name, 128)
            if kind == 'pack':
                if not buf.startswith(b'KIXPACK'):
                    return
            elif not (buf.startswith(b'glTF\x02\0\0\0') and b'Khronos glTF Blender' in buf
                      and int.from_bytes(buf[8:12], 'little') == s.st_size):
                return
            return {'.': fingerprint(s)}, {}
    allowed = {'cache': CACHE, 'app': APP, 'luma': LUMA | {'log'}, 'bake': BAKE}[kind]
    files, dirs = {}, {}
    cutoff = min(END, time.time() - 8 * 3600)
    with directory(path) as root:
        dev = BUILD.lstat().st_dev
        for folder, children, names, fd in os.fwalk('.', dir_fd=root, onerror=fail):
            for name in ['.'] + children + names:
                key = str(Path(folder, name))
                s = os.stat(name, dir_fd=fd, follow_symlinks=False)
                if s.st_dev != dev or s.st_uid != os.getuid() or max(s.st_mtime, s.st_ctime) >= cutoff:
                    return
                if stat.S_ISDIR(s.st_mode):
                    if key != '.' and not any(a.startswith(key + '/') for a in allowed):
                        return
                    dirs[key] = fingerprint(s)
                elif not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or key not in allowed:
                    return
                elif name != 'log':
                    if kind == 'luma' and s.st_size not in (10485760, 11141120, 26122880):
                        return
                    if name in ('KIX.json', 'KIX.pack'):
                        _, buf = read_old(fd, name, 8)
                        if not buf.startswith(b'{"walk":' if name == 'KIX.json' else b'KIXPACK'):
                            return
                    files[key] = fingerprint(s)
    if kind == 'cache' and not {'KIX.mesh', 'KIX.json', 'Materials.bin'} <= files.keys():
        return
    if kind == 'app' and not ('Contents/Info.plist' in files and 'Contents/Resources/KIX.json' in files
                              and any(s.startswith('Contents/MacOS/') for s in files)
                              and any('Contents/Resources/' + s in files for s in ('KIX.pack', 'KIX.mesh'))):
        return
    if kind == 'bake' and not (BAKE - {'Apron.bin'}) <= files.keys():
        return
    if kind == 'luma' and files.keys() != LUMA:
        return
    return files, dirs


def inventory(category):
    held = protected()
    plan = {}
    for kind, path in candidates():
        if category and category != kind:
            continue
        key = Path(str(path).casefold())
        if any(key == p or p in key.parents or key in p.parents for p in held):
            continue
        try:
            entry = inspect(kind, path)
        except (FileNotFoundError, NotADirectoryError):
            continue
        if entry:
            plan[kind, path] = entry
    return plan


def trash(plan):
    target = Path.home() / '.Trash'
    name = 'KIX-' + time.strftime('%Y%m%d-%H%M%S-') + uuid.uuid4().hex[:8]
    with directory(Path()) as build:
        s = target.lstat()
        if not stat.S_ISDIR(s.st_mode) or s.st_uid != os.getuid() or s.st_dev != os.fstat(build).st_dev:
            raise RuntimeError('A private same-volume Trash directory is required')
    out = target / name
    out.mkdir(mode=0o700)
    print(f'Recovery index: {out / "restore.json"}', flush=True)
    moves = {}
    for key, (files, dirs) in plan.items():
        kind, path = key
        # Preserve capture logs and all other siblings in place.
        if kind in ('luma', 'render'):
            moves[key] = {path / f: files[f] for f in sorted(files)}
        else:
            moves[key] = {path: (dirs or files)['.']}
    paths = [str(Path('build') / rel) for group in moves.values() for rel in group]
    with (out / 'restore.json').open('x') as fp:
        json.dump({'original_root': str(ROOT), 'instructions': 'Move present paths back under original_root. Never overwrite.',
                   'paths': paths}, fp, indent=2)
        fp.flush()
        os.fsync(fp.fileno())
    checked = float('-inf')
    for (kind, path), data in plan.items():
        if time.monotonic() - checked > .25:
            held = busy()
            checked = time.monotonic()
        if path.parts[0].casefold() in held or inspect(kind, path) != data:
            raise RuntimeError(f'Changed or active group: {path}')
        for rel, expected in moves[kind, path].items():
            with directory(rel.parent) as fd, directory(Path('build') / rel.parent, out, create=True) as dst:
                if fingerprint(os.stat(rel.name, dir_fd=fd, follow_symlinks=False)) != expected:
                    raise RuntimeError(f'Changed item: {rel}')
                if rel.name in os.listdir(dst):
                    raise RuntimeError(f'Destination exists: {rel}')
                os.rename(rel.name, rel.name, src_dir_fd=fd, dst_dir_fd=dst)
    print(f'Moved {len(paths)} entries to {out}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument('--category', choices=KINDS)
    parser.add_argument('--files', action='store_true', help='list every selected file')
    parser.add_argument('--trash', metavar='SHA256', help='move only a matching preview into a new folder in ~/.Trash')
    args = parser.parse_args()
    plan = inventory(args.category)
    digest = hashlib.sha256(os.fsencode(ROOT))
    totals = {}
    print('Selected groups (logical MB). Moving to Trash does not free disk space.')
    for (kind, path), (files, dirs) in sorted(plan.items()):
        size = sum(s[4] for s in files.values())
        totals[kind] = totals.get(kind, 0) + size
        digest.update(repr((kind, str(path), sorted(files.items()), sorted(dirs.items()))).encode())
        print(f'{kind:6} {size/1e6:8.2f} {len(files):3}  build/{path}')
        if args.files:
            for name in sorted(files):
                print(f'  build/{path/name}')
    print('  '.join(f'{k} {s/1e9:.3f} GB' for k, s in totals.items()))
    print(f'{len(plan)} groups, {sum(totals.values())/1e9:.3f} GB')
    if args.trash is None:
        print('DRY RUN. No changes. Review digest', digest.hexdigest())
    elif not plan or args.trash != digest.hexdigest() or inventory(args.category) != plan:
        parser.error('Empty or changed inventory, or incorrect digest. Review a new preview.')
    else:
        trash(plan)


if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
        raise SystemExit(f'Cleanup stopped: {exc}')
