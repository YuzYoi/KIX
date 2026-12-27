#!/bin/sh
# Run from project root, after Tools/Cook/cook.py. Optional arguments:
# <input_dir> <output_dir> [--ao-only]
set -eu
mkdir -p build/bake
xcrun clang++ -O3 -std=c++20 -fobjc-arc -Wall -Wextra Tools/Bake/bake.mm \
    -framework Metal -framework Foundation -o build/bake/kix-bake
exec build/bake/kix-bake "$@"
