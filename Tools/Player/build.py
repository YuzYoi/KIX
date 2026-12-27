#!/usr/bin/env python3
"""Build the standalone NASA skinned mesh. Usage: build.py OUTPUT/NASA.bin.

The user's xk.PNG (SHA-256
365cb58bbf96dca4104bdf3f0663a123f777a6c03a5ea0cf58b3502009e57bfc)
defines the fringe, eyes, cheek marks, collar and lettering. The user's
Assets/Source/Character/NASA.webp (SHA-256
675954fdfe35c5acb0c590921dc4c73e719f2f5e317f78a69978cac92c68e45a)
is the 8 x 11 motion sheet, with 192 x 208 cells. It supplies the other
views, palette, costume and gestures. Everything is modelled in 3D.

Compared stance and proportions against the animated series' public profile
https://tonikawa.com/character/nasa-yuzaki/ and https://tonikawa.com/story/ .
The user's later portrait and seven-view 3D Chibi Model Sheet are the
proportion and pose references (SHA-256 of the supplied PNGs, in order):
58daac811d7f5ac84a2e8a1b2f977935932ebf12db9fe15d9703c75b6b6d9ea6
cea574ef7d80658fd6a221c57d51d80f87be020ec08a18b7d83e4a04f9fdf588
The supplied eight-view turntable and motion reference specify the
five hair regions, eye and palette swatches, stance and pose timing.
Their SHA-256 IDs, in that order, are
0fcddcb69e428b1387f8dcd3ad35dc0d76ac12c9a133ac01564f14ec8d26589f
c9cf1320ff1ecc8c3a4a7547a2fcfa191eeac9b07e844de202747182f9059788
The seven-view sheet's frontal drawing has 410 px height including 178 px of hair
and face, and spans about 223 px at the locks. Fitting it to the 0.50 m
navigation diameter gives an artistic height of 0.85 m, not a measurement.
The files are visual references. No image is needed at build or run time.
"""
import argparse
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from mesh import Mesh
import face
import hair
import hoodie
import legs
import shirt


def build():
    mesh = Mesh()
    legs.build(mesh)
    # Garment and hand sculpt coordinates share the same metric rig.
    body_scale = (.82, .82, .48/.68)
    coat = Mesh()
    shirt.build(coat)
    hoodie.build(coat)
    mesh.append_scaled(coat, body_scale, (0., 0., 0.))
    # The neckline, hair and face are outside the first-person draw range.
    mesh.body_count = len(mesh.triangles)*3
    collar = Mesh()
    shirt.neck(collar)
    mesh.append_scaled(collar, body_scale, (0., 0., 0.))
    # Preserve the common sculpt frame for the eyes, ears and all hair
    # layers. Rig.hpp uses this same placement for the facial joint pivots.
    head = Mesh()
    face.build(head)
    hair.build(head)
    scale = (.410/.791, .410/.791, .370/.791)
    mesh.append_scaled(head, scale, (0., .009, .850-1.610*scale[2]))
    return mesh


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='path to the generated NASA.bin')
    dest = parser.parse_args().output
    mesh = build()
    data = mesh.pack()
    dest.parent.mkdir(parents=True, exist_ok=True)
    # The app ships only the finished mesh. Use the project's Apple C++
    # toolchain for ray casting without requiring a Python extension or
    # leaving partial binaries behind on interruption.
    src = Path(__file__).resolve().parent
    with TemporaryDirectory(dir=dest.parent, prefix='nasa-') as work:
        tmp = Path(work)/'mesh.bin'
        baker = Path(work)/'occlusion'
        tmp.write_bytes(data)
        subprocess.run(['xcrun', 'clang++', '-O3', '-std=c++20', '-iquote', src,
                        '-iquote', src.parents[1]/'Source', src/'occlusion.cpp',
                        '-o', baker], check=True)
        subprocess.run([baker, tmp], check=True)
        tmp.replace(dest)
    print(f'{dest}: {len(mesh.triangles):,} triangles '
          f'({mesh.body_count//3:,} in first person), {len(data):,} bytes')


if __name__ == '__main__':
    main()
