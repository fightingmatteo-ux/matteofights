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
# 3. variant N (footage never stops): the two black pages become footage, darkened under their words.
#    why: Lomachenko and Marriaga squared up (Marriaga is one of the four who quit on the stool). Crop left of centre to keep the
#    broadcast's TR bug out. votebg: the overhead Pedraza shot running on from where the board left it (185.10 s).
cut why    yt-loma-skillr.mp4           9.20  1.20 0.42
cut votebg yt-loma-angles-footwork.mp4 185.10 3.70 0.45

# 4. What a cloud render needs that is not in git. tools/render (the "Submit render" workflow) runs this script on the GitHub
#    runner before it packs the folder for Modal, with the sources fetched from the media release:
#      loma-breakdown-src.mp4=media/loma-breakdown-src/drive.mp4  yt-loma-angles-footwork.mp4=media/loma-src/yt-loma-angles-footwork.mp4
#      yt-loma-skillr.mp4=media/loma-src/yt-loma-skillr.mp4  own-bagwork-impact.mp4=media/own/own-bagwork-impact.mp4
#      own-pick-1K-Cxh.mp4=media/own/own-pick-1K-Cxh.mp4
#    Here (where they already exist) every step is skipped.
if [ -x .venv/bin/python ]; then PY=.venv/bin/python; else
  [ -x /tmp/pv/bin/python ] || { python3 -m venv /tmp/pv && /tmp/pv/bin/pip install -q numpy opencv-python-headless onnxruntime; }
  PY=/tmp/pv/bin/python; fi
[ -f assets/broll/b_board.mp4 ] || $PY -P work/build_board.py
[ -f assets/broll/still_lost.jpg ] || ffmpeg -v error -y -i assets/broll/b_lost.mp4 -frames:v 1 -q:v 2 assets/broll/still_lost.jpg
R=../../../media/loma-breakdown-src
if [ ! -e assets/media/aroll_R.mp4 ]; then
  # the same chain as reel-kit/scripts/prep_footage.sh (the source is SDR, tv range: no tone-map), at a fast preset: the slow one
  # takes most of an hour on a 4-core runner, and assemble.py re-encodes every second of it again anyway
  [ -f "$R/raw.mp4" ] || ffmpeg -v error -y -i "$R/drive.mp4" -map 0:v:0 -map 0:a:0 \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p" \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:v libx264 -preset veryfast -crf 14 -g 15 \
    -af "highpass=f=70" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$R/raw.mp4"
  python3 -P ../../editing/reel-kit/scripts/assemble.py work/takes.json R
fi
if [ ! -e assets/media/fg_R_full.webm ]; then
  [ -f rvm.onnx ] || curl -sSL -o rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
  CUTOUT_BITRATE=14M $PY ../../editing/reel-kit/editorial/cutout.py assets/media/aroll_R.mp4 assets/media/fg_R_full.webm --model rvm.onnx --fgr
fi
# the runner's ffmpeg leaves some clips (the board, written from raw frames) without a colour tag, and build.py refuses an
# untagged cutaway (an HDR one drops captions in a full render): tag every untagged clip bt709 in place, without re-encoding
for f in assets/broll/b_*.mp4; do
  trc=$(ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer -of csv=p=0 "$f")
  if [ "$trc" != bt709 ]; then
    ffmpeg -v error -y -i "$f" -c copy -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0 "$f.tmp.mp4" && mv "$f.tmp.mp4" "$f"
    echo "tagged bt709: $f (was '$trc')"
  fi
done
# every style is built on R's a-roll and cut-out; the packer only takes a variant's own copies (tools/render/submit.py keep())
for v in ${VARIANTS:-}; do
  [ "$v" = R ] && continue
  [ -e assets/media/aroll_$v.mp4 ] || cp assets/media/aroll_R.mp4 assets/media/aroll_$v.mp4
  [ -e assets/media/fg_${v}_full.webm ] || cp assets/media/fg_R_full.webm assets/media/fg_${v}_full.webm
done
