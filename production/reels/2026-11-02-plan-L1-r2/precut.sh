#!/usr/bin/env bash
# hook clip for every round-2 variant (same source as round 1's D, 3.8 s so B can open on it at frame 0)
set -euo pipefail
cd "$(dirname "$0")/../../.."
R=production/reels/2026-11-02-plan-L1-r2
mkdir -p "$R/assets/media"
ffmpeg -v error -y -ss 189.0 -t 3.80 -i "media/plan/yt-loma-angles-footwork.mp4" -an -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30" -c:v libx264 -crf 16 -pix_fmt yuv420p "$R/assets/media/hookcut_D.mp4"
