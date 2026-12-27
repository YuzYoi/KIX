#!/usr/bin/env python3
"""Render repeatable appearance and rig studies with the native Metal skinning pass."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def part(source, destination, area):
    """Only remove an entire draw range. Keep all positions, normals and skin data."""
    if area == 'whole':
        return source
    raw = source.read_bytes()
    tag, version, n, count, body, joints, stride, reserved = struct.unpack_from('<4s7I', raw)
    head = count - body
    if (tag != b'NASA' or version != 1 or reserved or stride != 40 or body % 3 or head % 3
            or min(body, head) < 3 or len(raw) != 32 + n * stride + count * 4):
        raise ValueError('Invalid NASA mesh')
    start = 32 + stride * n
    split = start + 4 * body
    # The loader expects both ranges. Replace the excluded one by one
    # zero-area primitive at its own first vertex, never a new cap or fill.
    if area == 'head':
        indices = raw[start:start+4]*3 + raw[split:]
        body = 3
    else:
        indices = raw[start:split] + raw[split:split+4]*3
    hdr = struct.pack('<4s7I', tag, version, n, len(indices)//4, body, joints, stride, reserved)
    destination.write_bytes(hdr + raw[32:start] + indices)
    return destination


def shader(source, destination, mode):
    if mode == 'material':
        return source
    destination.write_text(f'#define {mode.upper()} 1\n#define avatarSurface colorSurface\n' +
                           source.read_text() + '\n' + (HERE/'Clay.metal').read_text())
    return destination


def movie(cmd, output, size):
    # Pipe RGBA frames to the encoder. No intermediate image sequence.
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as renderer:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo',
                        '-video_size', f'{size*2}x{size*2}', '-pixel_format', 'rgba',
                        '-framerate', '60', '-i', 'pipe:0', '-vf', 'scale=out_color_matrix=bt709,format=yuv420p',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-threads', '4', '-crf', '15',
                        '-color_primaries', 'bt709', '-color_trc', 'iec61966-2-1',
                        '-colorspace', 'bt709', '-movflags', '+faststart', output],
                       stdin=renderer.stdout, check=True)
        if renderer.wait():
            raise RuntimeError('Studio failed during animation')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--source', type=Path, default=ROOT/'Source')
    parser.add_argument('--shader', type=Path, default=ROOT/'Shaders/Player.metal')
    parser.add_argument('--mesh', type=Path, default=ROOT/'build/NASA.bin')
    parser.add_argument('--areas', nargs='+', choices=['whole', 'head', 'body'], default=['whole'])
    parser.add_argument('--passes', nargs='+', choices=['clay', 'material', 'normals', 'regions','albedo'], default=['clay'])
    parser.add_argument('--action', choices=['idle', 'walk', 'run', 'clip'], default='idle')
    parser.add_argument('--frame', type=int, help='Frame index or clip length (60 Hz)')
    parser.add_argument('--size', type=int, default=1254)
    args = parser.parse_args()
    if args.frame is None:
        args.frame = 1284 if args.action == 'clip' else 81
    if args.action == 'clip' and (args.areas != ['whole'] or not 1 <= args.frame <= 7200):
        parser.error('Clips require a full character and a positive frame count')
    if args.action == 'clip' and any(mode not in ('clay','material') for mode in args.passes):
        parser.error('Diagnostic maps need lossless still frames')
    if args.frame < 0 or args.frame > 7200:
        parser.error('Frame out of range')
    args.output.mkdir(parents=True, exist_ok=True)
    rig = args.source/'Player/Rig.hpp'
    avatar = args.source/'Player/Avatar.mm'
    with TemporaryDirectory(prefix='studio-', dir=args.output) as work:
        d = Path(work)
        exe = d/'Studio'
        subprocess.run(['xcrun', 'clang++', '-std=c++20', '-O3', '-Wall', '-Wextra', '-Werror',
                        '-fobjc-arc', '-I', args.source, '-I', ROOT/'Source', '-I', ROOT/'Tests', HERE/'Studio.mm',
                        avatar, '-framework', 'Metal', '-framework', 'Foundation', '-framework',
                        'CoreGraphics', '-framework', 'ImageIO', '-o', exe], check=True)
        for area in args.areas:
            mesh = part(args.mesh, d/'scene.bin', area)
            for mode in args.passes:
                output = args.output/(area+'-'+mode)
                program = shader(args.shader, d/'Study.metal', mode)
                cmd = [exe, program, mesh, output, str(args.size), area, mode, args.action, str(args.frame)]
                if args.action == 'clip':
                    output.mkdir(exist_ok=True)
                    movie(cmd, d/'motion.mp4', args.size)
                    (d/'motion.mp4').replace(output/'motion.mp4')
                else:
                    subprocess.run(cmd, check=True)
                sources = [rig, avatar, args.mesh, args.shader, HERE/'Studio.mm', ROOT/'Tests/AvatarLab.hpp']
                if mode != 'material':
                    sources.append(HERE/'Clay.metal')
                metadata = dict(area=area, mode=mode, action=args.action, frame=args.frame,
                                width=args.size, height=args.size, hz=60,
                                sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sources})
                (output/'setup.json').write_text(json.dumps(metadata, indent=2)+'\n')


if __name__ == '__main__':
    main()
