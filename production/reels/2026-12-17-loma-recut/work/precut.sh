#!/usr/bin/env bash
# Cutaways for the recut: assets/broll/b_<name>.mp4 (1080x1920, no audio). Sources: the media release
# (yt-loma-*.mp4 -> media/loma-src/). Same picks as 2026-11-20-loma-3open where a clip is kept; new ones are marked.
set -euo pipefail
cd "$(dirname "$0")/.."
S=../../../media/loma-src
mkdir -p assets/broll
cut() {  # name source start dur crop-center-x [active area h:y for letterboxed sources]
  local out="assets/broll/b_$1.mp4" box="${6:-}"
  [ -f "$out" ] && return 0
  if [ -n "$box" ]; then H=${box%%:*}; Y=${box##*:}
    vf="crop=w=$H*9/16:h=$H:x=max(0\,min(iw-$H*9/16\,iw*$5-$H*9/32)):y=$Y,scale=1080:1920"
  else vf="crop=w=ih*9/16:h=ih:x=max(0\,min(iw-ih*9/16\,iw*$5-ih*9/32)),scale=1080:1920"; fi
  ffmpeg -v error -y -ss "$3" -t "$4" -i "$S/$2" -vf "$vf,setsar=1,fps=30" -an -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p "$out"
  echo "b_$1: $2 @ $3 +$4"
}
cut lost  yt-loma-angles-footwork.mp4 182.40 3.60 0.45            # overhead, Loma vs Pedraza: he turns to find him (frame 0, as in H)
cut vs    yt-loma-skillr.mp4          28.60  3.20 0.50            # NEW: Loma and Pedraza squared up, he jabs; under "against Lomachenko?" and "he never steps straight back" (H cut to his face here)
# (the close-up of his feet is out: soft next to the broadcast footage, and not obviously him)
cut side1 yt-loma-skillr.mp4          411.40 2.85 0.50            # Loma throws, then moves off the line. Starts 0.2 s later than in H: frame by frame, its first frame was the tail of another fight
cut side2 yt-loma-skillr.mp4          31.70  4.80 0.50            # after his combo he is out of range (the stretch right after the vs clip)
# His own training, the two clips Matteo picked on 2026-12-17 (the Chaiya pad work and the rooftop shadowboxing were both turned
# down: "terrible"). Fetched from his Drive by the Fetch video job to the media release, kept in media/own/.
OWN=../../../media/own
# 1. bag work (Drive 1vj6GxY8..., 1080x1920, SDR): long lead hand, step, high kick, right hand behind it. One combination, whole.
if [ ! -f assets/broll/b_bag.mp4 ]; then
  ffmpeg -v error -y -ss 50.55 -t 1.95 -i "$OWN/own-bagwork-impact.mp4" -vf "scale=1080:1920:flags=lanczos,setsar=1,fps=30,format=yuv420p" \
    -an -c:v libx264 -crf 17 -preset medium -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv assets/broll/b_bag.mp4
  ffmpeg -v error -y -ss 50.55 -t 1.95 -i "$OWN/own-bagwork-impact.mp4" -vn -ac 1 -ar 48000 assets/broll/b_bag.wav
  echo "b_bag"
fi
# 2. sparring (Drive 1K-Cxh09..., stored sideways at 360x640): his jab lands, he frames the other man off, then steps out of range
#    in his stance while the other man covers up. That is the line it sits under ("drill your steps after your punches").
#    The file is small, so it plays in a 16:9 window on ink (2.45x), never full screen. Window: y 740 to 1348.
if [ ! -f assets/broll/b_spar.mp4 ]; then
  ffmpeg -v error -y -ss 2.12 -t 2.15 -i "$OWN/own-pick-1K-Cxh.mp4" -vf "transpose=2,crop=440:248:200:88,scale=1080:608:flags=lanczos,unsharp=5:5:0.6,pad=1080:1920:0:740:color=0x0B0B0D,setsar=1,fps=30,format=yuv420p" \
    -an -c:v libx264 -crf 17 -preset medium -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv assets/broll/b_spar.mp4
  echo "b_spar"
fi
