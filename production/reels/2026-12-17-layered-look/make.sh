#!/usr/bin/env bash
# Layered-look reel, one variant end to end:  bash make.sh A
#   cut-out of Matteo (RVM, clean edges on his white wall) -> face + hair track -> build.py -> render -> glitch check
# Needs assets/media/aroll_<V>.mp4 (clip-render release) and work/edl_<V>.json. One variant at a time, never in parallel.
set -euo pipefail
cd "$(dirname "$0")"
V="${1:-A}"
K=../../editing/reel-kit
SLUG=$(basename "$PWD")
OUT="../../../media/$SLUG/$SLUG-$V.mp4"

[ -d .venv ] || python3 -m venv .venv
VPY=.venv/bin/python; [ -x "$VPY" ] || VPY=.venv/Scripts/python.exe
"$VPY" -m pip install -q onnxruntime numpy opencv-python-headless
[ -f rvm.onnx ] || curl -sSL -o rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
[ -f yunet.onnx ] || curl -sSL -o yunet.onnx https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx

if [ ! -f "assets/media/fg_${V}_full.webm" ]; then
  "$VPY" "$K/editorial/cutout.py" "assets/media/aroll_$V.mp4" "assets/media/fg_${V}_full.webm" --model rvm.onnx --wall --key-below 1150
fi
[ -f "work/track_$V.json" ] || "$VPY" "$K/layered/track.py" "assets/media/aroll_$V.mp4" "assets/media/fg_${V}_full.webm" "work/track_$V.json" --edl "work/edl_$V.json" --model yunet.onnx

"$VPY" -P build.py
mkdir -p "$(dirname "$OUT")"
render() { npx --yes hyperframes@0.8.147 render -q standard -w 4 -o "$OUT" 2>&1 | grep -E "rendered in|failed|rror" || true; }
render
python3 -I "$K/editorial/check_render.py" "$OUT" "assets/media/aroll_$V.mp4" 0.8 black || { echo "glitch: rendering again"; render; python3 -I "$K/editorial/check_render.py" "$OUT" "assets/media/aroll_$V.mp4" 0.8 black; }
ffmpeg -v error -y -i "$OUT" -c:v libx264 -crf 23 -preset slow -c:a copy -movflags +faststart "${OUT%.mp4}-phone.mp4"
echo "done: $OUT (+ -phone.mp4)"
