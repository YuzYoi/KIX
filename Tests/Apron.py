"""Check apron visibility using the actual stands, independently of Metal.

Run python3 -B Tests/Apron.py [Assets/Cooked]. For a separate --apron-only
output folder, pass its path and --scene path/to/the/source/KIX.json.
"""
import argparse
import json
from math import cos, sin, pi, tan, copysign
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Tools/Blender"))
from gate_layout import GATES

WIDTH, ROWS, SCALE = 7680, 1024, 8
BANDS = 3


def check(atlas, scene):
    """Coordinates here are Blender metres. Channel order is sky, sun."""
    def sample(x, y):
        if y < 102:
            band = 2
            u = int((abs(x) - (400 if x < 0 else 0)) * SCALE)
            v = int((y + 24) * SCALE)
            assert (u < 4480) == (x < 0), ("wrong rear chart", x, y)
        else:
            band = int(x >= 0)
            u = int((abs(x) + 4) * SCALE)
            v = int((y - 100) * SCALE)
        assert 0 <= u < WIDTH and 0 <= v < ROWS, (x, y)
        return atlas[band, v, u].astype(int)

    fleet = scene["fleet"]
    gates = {str(g["gate"]): g for g in scene["gateLayout"]}
    assert set(gates) == set(map(str, GATES)) and len(fleet) == 17 and set(fleet) < set(gates)
    narrow = []
    wheels = 0
    for gate, plane in fleet.items():
        g = GATES[int(gate)]
        x, y, z = plane["nose"]
        assert np.allclose([x, y, z, plane["heading"]],
                           [g.stand_x, g.stand_y, -18.75, g.stand_heading],
                           atol=.001, rtol=0), (gate, "wrong stand transform")

        def at(side, aft):
            return sample(*g.aircraft(side, aft))

        # Check the centre ray of the photo pose against the flight deck,
        # with the walker's eye height and clockwise yaw from world +Y.
        px, py, pz, yaw, pitch = gates[gate]["window"]
        wide = plane["span"] > 45
        ax, ay = g.aircraft(0, 3.1 if wide else 2.4)
        dx, dy = ax - px, ay - py
        distance = dx*sin(yaw) + dy*cos(yaw)
        height = pz + 1.65 + distance*tan(pitch) - z
        assert distance > 0 and abs(dx*cos(yaw) - dy*sin(yaw)) < .6, (gate, "window yaw")
        assert (6 < height < 7.3 if wide else 3.6 < height < 4.9), (gate, "window pitch")

        main = plane["main"]
        nose = main - plane["wheelbase"]
        belly = at(0, main - 3)
        assert belly[0] < 95 and belly[1] < 32, (gate, "missing fuselage", belly)
        # The widebody bogies have two axles, three on the A350-1000.
        # Sample the rubber itself, not the midpoint between two wheels.
        axles = (-.775, .775) if wide else (0.,)
        if plane["model"] == "A35K":
            axles = (-1.43, 0., 1.43)
        nose_pair, main_pair = (.33, .736) if wide else (.249, .467)
        if gate == "20":  # CZ390 has independently modelled landing gear.
            nose_pair, main_pair = .25, .9271 / 2
        for side in (-1, 1):
            tyre = side * nose_pair
            contact = at(tyre, nose)
            assert max(contact) < 36 and contact[0] + 24 < at(tyre, nose - 1.3)[0], (gate, "nose wheel")
            wheels += 1
            for offset in axles:
                for pair in (-1, 1):
                    u = side * plane["track"] / 2 + pair * main_pair
                    gear = at(u, main + offset)
                    assert max(gear) < 28, (gate, "main gear", side, offset, pair, gear)
                    wheels += 1
            wing = side * plane["span"] * .27
            assert belly[0] + 30 < at(wing, main + 3)[0] < 214, (gate, "wing", side)
            assert min(at(wing, main + d)[1] for d in range(-1, 11)) < 50, (gate, "wing sun")
        if not wide:
            # Project the Blender sun vector onto local +X for rotated stands.
            h = g.stand_heading
            offset = copysign(2., .51*cos(h) - .32*sin(h))
            narrow.append(at(-offset, main - 6)[1] < at(offset, main - 6)[1])
    assert narrow and sum(narrow) >= .8 * len(narrow), "reversed or missing solar displacement"

    for gate in gates:
        g = GATES[int(gate)]
        # Sample a point along the fixed walkway, its cast shadow, and the
        # rotunda bearing. The terminal door and aircraft axes differ.
        lead = 1.92 if g.number in (6, 7, 9, 32, 33, 36) else 0.
        start = g.point(0, (11.04 if g.heading == pi else 5.02) + lead)
        root = g.aircraft(9.05, 123.66 - g.template_y)
        x, y = (.6*a + .4*b for a, b in zip(start, root))
        assert sample(x, y)[0] < 195, (gate, "fixed bridge shade")
        assert sample(x - 6.5*.51, y + 6.5*.32)[1] < 40, (gate, "fixed bridge sun")
        assert max(sample(*root)) < 40, (gate, "rotunda grounding")
        if gate not in fleet:
            # The last metre of each empty bay is beyond the splayed
            # corners. Test paint on both sides and the lead-in centreline.
            half = 20.31
            if g.stand_heading in (0., pi):
                gap = min(abs(g.stand_x - h.stand_x) for h in GATES.values()
                          if g != h and h.stand_heading == g.stand_heading)
                half = 25.65 if g.number == 6 else min(34.1, gap*.5 - 1.29)
            for u in (-half, 0., half):
                sky, sun = sample(*g.aircraft(u, 181. - g.template_y))
                assert sky > 195 and sun > 238, (gate, "paint self-shadow", sky, sun)
    # Ground equipment travels with CZ390's nose, not the departure desk.
    g = GATES[20]
    for u, v in ((16.36, 136.78), (-9.73, 129.5)):
        assert max(sample(*g.aircraft(u, v - g.template_y))) < 95, (u, v, "equipment contact")

    for band, tile in enumerate(atlas):
        sky, sun = tile[..., 0], tile[..., 1]
        # Clear pavement is at the bottom of each front strip and at the
        # top of the rear strip. Long tails cast shade up to y=220 m.
        if band == 2:
            sky, sun = sky[::-1], sun[::-1]
        assert np.median(sky[0]) < 60 and np.median(sky[-1]) > 235, "cross-strip filter bleed"
        assert np.percentile(sky[-34:].std(axis=0), 95) < 4, "excessive noise on clear pavement"
        assert np.mean(sun[-34:] == 255) > .995, "dark seam on taxiway paint"
        partial = (sun > 0) & (sun < 255)
        assert .002 < partial.mean() < .04 and np.unique(sun[partial]).size >= 10, "solar penumbra"

    # The texture coordinates at x=0 and y=102 lie between pixel centres.
    seam = atlas[:2, :, 31:33].mean(axis=2)
    error = np.abs(seam[0] - seam[1])
    assert error.max() < 45 and np.percentile(error, 99) < 8, "centreline discontinuity"
    tips = []
    for i, edge in enumerate((400, 560)):
        u = np.arange(edge + 6, 948, 1/SCALE)
        front = atlas[i, 15:17, (u*SCALE).astype(int) + 32].mean(axis=1)
        rear = atlas[2, 1007:1009, ((u - (0 if i else 400))*SCALE).astype(int)].mean(axis=1)
        delta = np.abs(front - rear)
        assert delta.max() < 45 and np.percentile(delta, 99) < 8, ("tip discontinuity", i)
        tips.append(np.percentile(delta, 99))
    print(f"Apron {WIDTH}×{BANDS * ROWS} RG8, {len(fleet)} aircraft, {wheels} tyre contacts, "
          f"{len(gates)} bridges, {len(gates)-len(fleet)} empty stands, "
          f"centre/tip seam P99 {np.percentile(error, 99):.2f}/{max(tips):.2f} of 255")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, nargs="?", default=Path("Assets/Cooked"))
    parser.add_argument("--scene", type=Path)
    args = parser.parse_args()
    path = args.folder / "Apron.bin"
    assert path.stat().st_size == WIDTH * ROWS * BANDS * 2, "wrong RG8 length"
    data = np.memmap(path, dtype=np.uint8, mode="r", shape=(BANDS, ROWS, WIDTH, 2))
    check(data, json.loads((args.scene or args.folder / "KIX.json").read_text()))
