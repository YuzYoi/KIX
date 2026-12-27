"""Check the signed bundle, including incremental builds over an older .app."""
from pathlib import Path
import subprocess
import sys


def check(bundle):
    resources = bundle / "Contents/Resources"
    executable = bundle / "Contents/MacOS/KIX"
    old_files = {"nasa.bin", "nasa.webp", "player.metal"}
    leftovers = [p for p in resources.rglob("*") if p.name.lower() in old_files]
    if leftovers:
        raise SystemExit(f"Character resources in the first-person build: {leftovers}")
    for name in ("KIX.pack", "MapTiles/index.json", "MapTiles/Hall.jpg", "Desks.png"):
        if not (resources / name).stat().st_size:
            raise SystemExit(f"Empty resource: {name}")

    # A missing asset alone could leave a renderer that tries to open it,
    # a preference that silently opts back in, or a stale keyboard handler.
    binary = executable.read_bytes()
    for token in (b"NASA.bin", b"Player.metal", b"restorePlayerView", b"setPlayerView:",
                  b"PlayerView", b"ShowBody", b"nasaFrames", "跟随 NASA".encode("utf-16le")):
        if token in binary:
            raise SystemExit(f"Character reference in the first-person binary: {token!r}")
    # The first value after --ui-test is reserved for an optional PNG path.
    subprocess.run([executable, "--ui-test", "", "--third", "--body", "--ana"], check=True, timeout=25)


if __name__ == "__main__":
    check(Path(sys.argv[1]).resolve())
