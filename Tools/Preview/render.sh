#!/bin/sh
# sh Tools/Preview/render.sh ./KIX.app ./build/preview.mp4
# KIX_REEL_DESKS=1 sh Tools/Preview/render.sh ./KIX.app ./build/check-in.mp4
# KIX_REEL_STATION=1 sh Tools/Preview/render.sh ./KIX.app ./build/station.mp4
# KIX_REEL_PLAYER=1 sh Tools/Preview/render.sh ./KIX.app ./build/NASA.mp4
# KIX_REEL_ORBIT=1 sh Tools/Preview/render.sh ./KIX.app ./build/orbit.mp4
# Quick QA: KIX_REEL_WIDTH=640 KIX_REEL_FPS=6 sh Tools/Preview/render.sh ...
set -eu
set -o pipefail

if [ "$#" -ne 2 ]; then
    echo "Usage: $0 path/to/KIX.app output.mp4" >&2
    exit 2
fi
for tool in xcrun ffmpeg ffprobe ditto; do
    command -v "$tool" >/dev/null || { echo "Missing $tool" >&2; exit 2; }
done
app=$1
out=$2
width=${KIX_REEL_WIDTH:-1920}
fps=${KIX_REEL_FPS:-60}
case "${KIX_REEL_DESKS:-0},${KIX_REEL_STATION:-0},${KIX_REEL_PLAYER:-0},${KIX_REEL_ORBIT:-0}" in
    0,0,0,0|1,0,0,0|0,1,0,0|0,0,1,0|0,0,0,1) ;;
    *) echo "Select one preview at a time" >&2; exit 2;;
esac
case "$width" in *[!0-9]*|0*|'') echo "Invalid width" >&2; exit 2;; esac
case "$fps" in 1|2|3|4|5|6|10|12|15|20|30|60) ;; *) echo "FPS must divide 60" >&2; exit 2;; esac
if [ "$width" -lt 320 ] || [ "$width" -gt 3840 ] || [ "$((width % 16))" -ne 0 ]; then
    echo "Width must be a multiple of 16 from 320 to 3840" >&2
    exit 2
fi
if [ -d "$out" ]; then
    echo "Specify an output video file" >&2
    exit 2
fi
if [ ! -f "$app/Contents/Resources/KIX.json" ] || [ ! -f "$app/Contents/Info.plist" ]; then
    echo "Pass a built KIX.app matching the current source" >&2
    exit 2
fi
root=$(CDPATH= cd "$(dirname "$0")/../.." && pwd)
# Keep the temporary bundle beside the requested output, including for
# isolated preview builds. The final rename stays on the same filesystem.
mkdir -p "$(dirname "$out")"
outdir=$(CDPATH= cd "$(dirname "$out")" && pwd)
stage=$(mktemp -d "$outdir/.kix-reel.XXXXXXXX")
trap 'rm -rf "$stage"' EXIT
export TMPDIR="$stage" CLANG_MODULE_CACHE_PATH="$stage/ModuleCache"
bundle="$stage/KIX.app/Contents"
mkdir -p "$bundle/MacOS"
ditto "$app/Contents/Resources" "$bundle/Resources"
cp "$app/Contents/Info.plist" "$bundle/Info.plist"
exe="$bundle/MacOS/KIX"
if [ -f "$bundle/Resources/NASA.bin" ]; then
    set -- "$root/Source/Player/Avatar.mm"
else
    if [ "${KIX_REEL_PLAYER:-0},${KIX_REEL_ORBIT:-0}" != 0,0 ]; then
        echo "A character preview requires a character-enabled build." >&2
        exit 2
    fi
    set -- -DKIX_FIRST_PERSON_ONLY=1
fi
xcrun clang++ -O3 -DNDEBUG -std=c++20 -fobjc-arc -Wall -Wextra -I"$root/Source" \
    "$root/Tools/Preview/reel.mm" "$root/Source/Renderer/Renderer.mm" "$@" \
    "$root/Source/World/World.mm" "$root/Source/World/Walkthrough.mm" \
    -framework Foundation -framework AppKit -framework Metal -framework MetalKit \
    -framework QuartzCore -framework CoreGraphics -framework ImageIO -lcompression -o "$exe"
# Validate the whole route against this bundle before encoding any pixels.
"$exe" --check 2>"$stage/check.log" || { cat "$stage/check.log" >&2; exit 1; }
seconds=$("$exe" --duration)
height=$((width * 5 / 8))
# Use the cut list for chapter labels and keyframes. The image stays HUD-free.
"$exe" --chapters > "$stage/chapters.ffmeta"
chapters=$(grep -c '^\[CHAPTER\]' "$stage/chapters.ffmeta")
"$exe" "$width" "$fps" | ffmpeg -nostdin -hide_banner -loglevel error \
    -f rawvideo -pixel_format bgra -video_size "${width}x${height}" -framerate "$fps" -i pipe:0 \
    -f ffmetadata -i "$stage/chapters.ffmeta" -map 0:v:0 -map_metadata 1 -map_chapters 1 \
    -an -vf 'scale=in_range=full:out_color_matrix=bt709:out_range=tv,format=yuv420p' \
    -c:v libx264 -crf 15 -preset fast -threads 6 -g "$((fps*2))" -force_key_frames chapters \
    -x264-params 'colorprim=bt709:transfer=bt709:colormatrix=bt709' \
    -movflags +faststart "$stage/walk.mp4"
frames=$((seconds*fps))
inspect() { ffprobe -v error -of csv=p=0 "$@" "$stage/walk.mp4"; }
video=$(inspect -select_streams v:0 -show_entries stream=codec_name,width,height,pix_fmt,r_frame_rate,nb_frames)
audio=$(inspect -select_streams a -show_entries stream=index)
count=$(inspect -show_entries chapter=id | wc -l | tr -d ' ')
if [ "$video" != "h264,$width,$height,yuv420p,$fps/1,$frames" ] || [ -n "$audio" ] || [ "$count" != "$chapters" ]; then
    echo "Unexpected encode: $video, audio tracks '$audio', $count/$chapters chapters" >&2
    exit 1
fi
mv "$stage/walk.mp4" "$out"
printf 'Saved %s (%sx%s, %s fps, %s frames, %ss, %s chapters)\n' \
    "$out" "$width" "$height" "$fps" "$frames" "$seconds" "$chapters"
