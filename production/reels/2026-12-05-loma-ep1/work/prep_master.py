"""Grade the 7 Pocket 4P takes with ONE look and join them into the master the editorial kit expects.

    cd production/reels/2026-12-05-loma-ep1 && python -P work/prep_master.py

In:  media/2026-12-05-loma-ep1/raw/DJI_*_<nnnn>_D.MP4 (D-Log 2, 1728x3072, 25p), work/words/<nnnn>.json (Whisper)
     media/2026-12-05-loma-ep1/gradeP/*_portrait.cube (osmo_grade: portrait look on DJI's official D-Log 2 LUT,
     solved on take 0072 with --exposure -0.2 --tint -4; same light in every take, so one cube for all.
     Matteo 2026-12-05: the first grade (fights look, gradeC) made his face look weird: orange-red skin. The camera
     was also set to tint +5. Footage is ~2.5 stops under, so it is denoised at 3K before the downscale.)
Out: media/2026-12-05-loma-ep1/graded/<nnnn>.mp4 (1080x1920, 30 fps, Rec.709), media/2026-12-05-loma-ep1/raw.mp4
     (all takes back to back), work/words.json (master seconds, Whisper slips fixed), work/offsets.json

Audio: low-cut and one static gain per take to about -24 LUFS (levels differed by 6.6 dB). No compression,
no denoise (rule: never process his voice beyond that). assemble.py sets the final -14 LUFS.
"""
import glob
import json
import os
import subprocess
import sys

M = "../../../media/2026-12-05-loma-ep1"
sys.path.insert(0, "../../../media/_tools/osmo-grade")
import osmo_grade as og  # noqa: E402

CUBE = glob.glob(f"{M}/gradeP/*_portrait.cube")[0].replace("\\", "/")
ORDER = ["0058", "0064", "0066", "0071", "0072", "0073", "0076"]
LUFS = {"0058": -21.8, "0064": -28.4, "0066": -25.1, "0071": -24.4, "0072": -25.9, "0073": -27.4, "0076": -26.6}

os.makedirs(f"{M}/graded", exist_ok=True)
offsets, t = {}, 0.0
for n in ORDER:
    src = glob.glob(f"{M}/raw/*_{n}_D.MP4")[0].replace("\\", "/")
    out = f"{M}/graded/{n}.mp4"
    if not os.path.exists(out):
        info = og.probe(src)
        vf = (f"scale={og._inopt(info)},format=gbrp16le,hqdn3d=2:3:6:8,lut3d=file='{CUBE}':interp=tetrahedral,"
              "scale=1080:1920:flags=lanczos:out_color_matrix=bt709:out_range=tv,unsharp=5:5:0.45:5:5:0.0,fps=30,format=yuv420p")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-map", "0:v:0", "-map", "0:a:0", "-vf", vf,
                        "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "13", "-g", "15",
                        "-af", f"highpass=f=70,volume={-24.0 - LUFS[n]:.1f}dB", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", out], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration",
                                "-of", "csv=p=0", out], capture_output=True, text=True, check=True).stdout.strip())
    offsets[n] = round(t, 3)
    t += dur
    print(n, "at", offsets[n], "dur", round(dur, 3))

with open(f"{M}/concat.txt", "w", encoding="utf-8") as f:
    f.writelines(f"file 'graded/{n}.mp4'\n" for n in ORDER)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{M}/concat.txt", "-c", "copy",
                "-movflags", "+faststart", f"{M}/raw.mp4"], check=True)


def W(text, s, e):
    return {"text": text, "start": s, "end": e}


def clip(n):
    return json.load(open(f"work/words/{n}.json", encoding="utf-8"))


# Whisper slips, fixed by hand against a second pass (small.en + re-transcribed stretches, 2026-12-05).
words = {}
w = clip("0058")   # false start "Four opponents. Sorry guys" before 6.40 s: only the clean run counts
tail = [x for x in w if x["start"] >= 7.2]            # from "row" on, timings were right
words["0058"] = [W("Four", 6.40, 6.58), W("opponents", 6.58, 6.98), W("in", 6.98, 7.16), W("a", 7.16, 7.30)] + tail
words["0064"] = clip("0064")
w = clip("0066")
for x in w:
    x["text"] = {"2": "two", "5": "five"}.get(x["text"], x["text"])
words["0066"] = w
# 0071: false start with a swear until 9.2 s; the clean run is 10.06-18.00 (second pass timings)
words["0071"] = [W(a, b, c) for a, b, c in [
    ("Here's", 10.06, 10.54), ("what", 10.54, 10.64), ("sets", 10.64, 10.90), ("it", 10.90, 11.04), ("up.", 11.04, 11.28),
    ("He", 11.58, 11.70), ("never", 11.70, 11.94), ("steps", 11.94, 12.36), ("straight", 12.36, 12.68), ("back,", 12.68, 13.10),
    ("always", 13.36, 13.62), ("to", 13.62, 13.86), ("the", 13.86, 14.08), ("sides,", 14.08, 14.40), ("and", 14.56, 14.62),
    ("his", 14.62, 14.82), ("feet", 14.82, 15.06), ("are", 15.06, 15.28), ("always", 15.28, 15.62), ("moving,", 15.62, 16.02),
    ("so", 16.28, 16.42), ("you", 16.42, 16.58), ("can't", 16.58, 16.86), ("plant", 16.86, 17.10), ("yours", 17.10, 17.34),
    ("to", 17.34, 17.58), ("punch", 17.58, 17.78), ("him.", 17.78, 18.00)]]
w = clip("0072")
for x in w:
    if x["text"] == "and":
        x["text"] = "in"                               # "stuck in sparring"
words["0072"] = w
w = clip("0073")
for x in w:
    x["text"] = {"Comment,": "Comment", "plan,": "PLAN"}.get(x["text"], x["text"])
words["0073"] = w
w, out = clip("0076"), []
for x in w:
    if x["text"] == "understools":                     # "on their stools"
        out += [W("on", 7.44, 7.60), W("their", 7.60, 7.78), W("stools", 7.78, 8.14)]
    else:
        out.append(x)
words["0076"] = out

master = [W(x["text"], round(x["start"] + offsets[n], 3), round(x["end"] + offsets[n], 3)) for n in ORDER for x in words[n]]
json.dump(master, open("work/words.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
json.dump(offsets, open("work/offsets.json", "w", encoding="utf-8"), indent=1)
print("master", round(t, 2), "s,", len(master), "words")
