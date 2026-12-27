#!/usr/bin/env python3
"""Exercise the native walking test with small scenes and deliberate failures.

Run python3 -B Tests/ReachabilityCases.py build/reachability-tests.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def verify(executable, directory):
    scene_file = directory / "KIX.json"
    route_file = directory / "walk.paths.json"
    passed = rejected = 0

    def run(name, scene, routes, *errors, flags=("--ui",), require=()):
        nonlocal passed, rejected
        scene_file.write_text(json.dumps(scene))
        route_file.write_text(json.dumps(routes))
        result = subprocess.run(
            [executable, scene_file, route_file, *flags], timeout=15,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        expected = 1 if errors else 0
        missing = [s for s in (*errors, *require) if s not in result.stdout]
        if result.returncode != expected or missing:
            raise SystemExit(f"{name} expected exit {expected}, got {result.returncode}, "
                             f"missing {missing!r}\n{result.stdout}")
        if errors:
            rejected += 1
        else:
            passed += 1

    # Both ends are reachable. A five-centimetre partition forces the player
    # around its end. Point validity alone cannot distinguish the two walks.
    scene = {
        "walk": [[-2, -2, 5, 3, 0]], "block": [[1, -.6, 1.05, .6, 0]], "ramp": [],
        "spots": [["station", "Station", 0, 0, 0, 0, 0],
                  ["gallery", "Gallery", 3, 0, 0, 90, -5]]}
    a, b = [0, 0, 0, "station"], [3, 0, 0, "gallery"]
    detour = {"detour": [a, [0, 1.5, 0], [3, 1.5, 0], b]}
    run("detour", scene, detour, require=("UI spot: 2/2", "1/1 routes walked both ways"))
    run("detour reversed", scene, {"back": detour["detour"][::-1]},
        flags=("--fine", "--ui"), require=("UI spot: 2/2",))
    run("wall removed", dict(scene, block=[]), {"direct": [a, b]})
    run("wall", scene, {"direct": [a, b]}, "walk.paths.json/direct forward [0]",
        "blocked at", "UI spot: 0/2")
    run("two independent failures", scene,
        {"direct": [a, b], "shifted": [[.1, 0, 0, "station"], b]},
        "direct forward [0]", "shifted [0]: station moved from", "UI spot: 0/2")
    run("deleted", dict(scene, spots=scene["spots"][:1]), detour,
        "detour [3]: missing spot gallery")
    renamed = [scene["spots"][0], ["newGallery", *scene["spots"][1][1:]]]
    run("renamed", dict(scene, spots=renamed), detour,
        "missing spot gallery", "Missing bidirectional UI route for spot newGallery")

    # Deliberately collocate all 228 positions. The same physical walk must
    # not cover a different menu item, including a gate and its window.
    desks = [[f"{row}{n}", "dep_lcd_off", [0, 0, 0, 0, 0], []]
             for row in "ABCDEFGH" for n in range(1, 29)]
    shared = dict(scene, spots=[scene["spots"][0], ["view", "View", 0, 0, 0, 90, 0]],
                  gateLayout=[{"gate": 1, "window": [0, 0, 0, 0, 0]}],
                  gateViews=[[1, 0, 0, 0, 0, 0]], fleet={"1": {"nose": [1, 7, 0]}},
                  counterViews=desks)
    keys = ["station", "view", "window/1", "gate/1"] + ["desk/" + d[0] for d in desks]
    all_routes = {k: [[0, 0, 0, k], [0, 1, 0]] for k in keys}
    run("all shared", shared, all_routes,
        require=("UI desk: 224/224", "UI spot: 2/2", "UI gate: 1/1", "UI window: 1/1"))
    for key in ("station", "view", "gate/1", "window/1", "desk/A1", "desk/H28"):
        subset = all_routes.copy()
        del subset[key]
        kind = key.split("/")[0] if "/" in key else "spot"
        run("omitted " + key, shared, subset,
            f"Missing bidirectional UI route for {kind} {key} at")
    # An isolated module can supply a partial directory without --ui.
    run("local subset", shared, {"one": all_routes["station"]}, flags=())
    for name, replacement in (
        ("anonymous", [[0, 0, 0], [0, 1, 0]]),
        ("other key", all_routes["station"]),
        ("no movement", [[0, 0, 0, "view"], [0, 0, 0]]),
    ):
        run(name, shared, dict(all_routes, view=replacement),
            "Missing bidirectional UI route for spot view at", "UI spot: 1/2")
    print(f"Reachability cases passed with {passed} controls and {rejected} expected failures.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: ReachabilityCases.py path/to/reachability-tests")
    with tempfile.TemporaryDirectory(prefix="kix-walk-") as scratch:
        verify(Path(sys.argv[1]).resolve(strict=True), Path(scratch))
