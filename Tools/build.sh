#!/bin/sh
# Build and validate a standalone, locally signed arm64 app.
set -eu
cd "$(dirname "$0")/.."
case "${1:-}" in
    "") rebuild=yes ;;
    --app-only) rebuild=no ;;
    *) echo "Usage: sh Tools/build.sh [--app-only]" >&2; exit 2 ;;
esac
mkdir -p build
if [ "$rebuild" = yes ]; then
    mkdir -p Assets/Source Assets/GLB Assets/Cooked
    python3 -B -c 'import numpy, PIL, fitz'
    if [ -z "${BLENDER:-}" ]; then
        BLENDER=$(command -v blender || echo /Applications/Blender.app/Contents/MacOS/Blender)
    fi
    echo "Generating the Blender model and GLB (build/export.log)"
    "$BLENDER" -b -t 6 --factory-startup --python-exit-code 1 -P Tools/Blender/build.py \
        > build/export.log 2>&1 || { tail -n 40 build/export.log >&2; exit 1; }
    python3 -B Tests/SignClearance.py
    python3 -B Tools/Cook/cook.py
    python3 -B Tests/Approach.py
    sh Tools/Bake/bake.sh
elif [ ! -s Assets/Cooked/KIX.mesh ]; then
    echo "No scene. Run sh Tools/build.sh first." >&2
    exit 1
fi
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64 \
    -DPython3_EXECUTABLE="$(command -v python3)" -DKIX_FIRST_PERSON_ONLY=ON -DKIX_WINDOW_PIXELS=OFF
cmake --build build --config Release --parallel 6
app=build/KIX.app
codesign --force --sign - --timestamp=none "$app"
codesign --verify --strict --deep "$app"
# Incremental rebuilds only change files inside Contents. The bundle's
# modification date lets Finder notice updated compiled icon layers.
touch "$app"
ctest --test-dir build -C Release --output-on-failure
"$app/Contents/MacOS/KIX" --ui-test
echo "Ready: $PWD/$app"
