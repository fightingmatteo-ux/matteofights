#!/usr/bin/env bash
# Cuts this reel's cutaways into assets/broll/b_<name>.mp4 (1080x1920, 30 fps, no audio) from the Lomachenko sources
# on the laptop (media/yt-loma-*.mp4, git-ignored; picks and notes in content-bank/fight-clips/bank.json), then
# builds the two a-rolls. Run on the laptop before submitting the render: bash work/precut.sh
set -euo pipefail
cd "$(dirname "$0")/.."
S=../../../media
mkdir -p assets/broll
cut() {  # name source start dur crop-center-x (0-1 of the frame width)
  local out="assets/broll/b_$1.mp4"
  [ -f "$out" ] && return 0
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$S/$2" \
    -vf "crop=w=ih*9/16:h=ih:x=max(0\,min(iw-ih*9/16\,iw*$5-ih*9/32)),scale=1080:1920,setsar=1,fps=30" \
    -an -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p "$out"
  echo "b_$1: $2 @ $3 +$4"
}
cut lost      yt-loma-angles-footwork.mp4        182.40 3.60 0.45   # overhead, Loma vs Pedraza: he moves around him in the corner (frame 0 of the 12.7k winner)
cut hD        yt-loma-angles-footwork.mp4        189.60 3.40 0.50   # overhead: moves around the opponent, opponent turning to find him
cut pivotlong yt-loma-toprank-highlight-reel.mp4 273.10 5.90 0.50   # overhead, one shot: pivots to the opponent's side, he lunges into space and turns, Loma keeps moving
cut side2     yt-loma-toprank-highlight-reel.mp4 298.80 3.60 0.50   # overhead: combo, then side step out, opponent punches air
cut setlong   yt-loma-rigondeaux-stool.mp4       93.40  7.00 0.55   # Loma vs Rigondeaux, one shot: throws, steps off to the side, small in-out steps
cut hC        yt-loma-rigondeaux-stool.mp4       157.60 3.40 0.64   # Rigondeaux slumped on his stool, his face in frame (K frame 0)
PY=$(command -v python3 || command -v python)
for V in J K M; do
  [ -f "assets/media/aroll_$V.mp4" ] || "$PY" -P ../../editing/reel-kit/scripts/assemble.py work/takes.json "$V"
done
