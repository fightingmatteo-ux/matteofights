#!/usr/bin/env bash
# One variant, start to finish, on the cloud render machine (tools/render/submit.py runs "bash make.sh <V>" in this folder,
# after work/precut.sh has made the clips, the a-roll and the cut-out on the GitHub runner).
#   outputs: media/2026-12-17-loma-recut/2026-12-17-loma-recut-<V>.mp4 and -phone.mp4, both with the final sound
set -euo pipefail
V="$1"; SLUG=2026-12-17-loma-recut; OUT=../../../media/$SLUG
mkdir -p "$OUT"
python3 -P build.py "$V"
npx --yes hyperframes@0.8.147 render -q standard -w 4 -o "$OUT/$SLUG-$V.mp4"
ffmpeg -v error -y -i "$OUT/$SLUG-$V.mp4" -vf scale=720:1280 -c:v libx264 -crf 21 -preset medium -an -movflags +faststart "$OUT/$SLUG-$V-phone.mp4"
python3 -m pip install -q librosa soundfile
python3 -P ../../editing/reel-kit/layered/mix.py . "$V" --mux
mv -f "$OUT/$SLUG-$V-final.mp4" "$OUT/$SLUG-$V.mp4"
mv -f "$OUT/$SLUG-$V-final-phone.mp4" "$OUT/$SLUG-$V-phone.mp4"
ls -la "$OUT"
