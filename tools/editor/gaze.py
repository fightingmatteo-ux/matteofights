"""Is he looking at the lens? One row per frame of a talking-head clip, so an edit never shows his face while he reads.

  python gaze.py <clip.mp4> <out gaze.json> [--model face_landmarker.task] [--from S] [--to S]
  python gaze.py - <gaze.json> --reuse [--up 0.30 --down 0.04]      # new thresholds on a scan already made
  python gaze.py <finished render.mp4> <out.json> --check             # the last gate: exits 1 if his face is on screen off the lens

MediaPipe Face Landmarker (blendshapes + iris). Per frame: `down` (eyes looking down, 0..1), `side` (left/right),
`blink`, `pitch` / `yaw` of the head in degrees, and `on` = looking at the lens. A blink counts as on (it is not a
look-away); `on` is then smoothed so a single odd frame does not flip it, and every look-away is widened by `--pad`
on both sides so the eyes travelling to and from the script are out too. Matteo reads from a phone under the lens.
Calibrated by eye on the Lomachenko take (2026-12-17, 16 face crops): on the lens `up` is 0.35 to 0.53 and `down`
under 0.03; reading, `up` is under 0.25 and `down` 0.05 to 0.12. The scores are small, so the thresholds are too: check
them on a face sheet for a new camera position (Matteo 2026-12-17: "not a single moment where my face is on screen and I'm not
looking directly at the camera"). The numbers are a filter, not the verdict: look at a face sheet of every stretch you
keep (`--sheet`).
`--check` is for a FINISHED render: every frame with a big face (his: wider than `--big` of the frame; fighters in the
footage are far smaller) must be on the lens. It caught nothing the edit's own map missed on the first reel, but the map
only knows what the edit meant to show: on 2026-12-17 an end card failed to draw and his face sat under it, reading.
Needs: pip install mediapipe numpy, and libEGL (apt-get install -y libegl1 libgles2) in a cloud session.
Model: https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
"""
import argparse
import json
import math
import subprocess

import numpy as np


def classify(rows, fps, a):
    # on the lens: eyes up at the lens, not down, not to the side. A blink is not a look-away: it takes its neighbours' value.
    raw = []
    for r in rows:
        if not r["face"]: raw.append(None)
        elif r["blink"] > 0.5: raw.append(None)
        else: raw.append(r["up"] >= a.up and r["down"] <= a.down and r["side"] <= a.side)
    last = True
    for i, v in enumerate(raw):
        if v is None: raw[i] = last
        else: last = v
    k = 5   # a look must hold ~0.2 s to count either way
    on = [sum(raw[max(0, i - k // 2): i + k // 2 + 1]) * 2 > len(raw[max(0, i - k // 2): i + k // 2 + 1]) for i in range(len(raw))]
    pad = int(round(a.pad * fps))
    off = [not v for v in on]
    on = [not any(off[max(0, i - pad): i + pad + 1]) for i in range(len(on))]
    for r, v in zip(rows, on): r["on"] = bool(v)
    spans, s = [], None
    for r in rows:
        if not r["on"] and s is None: s = r["t"]
        if r["on"] and s is not None: spans.append([s, r["t"]]); s = None
    if s is not None: spans.append([s, rows[-1]["t"]])
    json.dump({"fps": fps, "up_thr": a.up, "down_thr": a.down, "side_thr": a.side, "pad": a.pad, "away": spans, "frames": rows}, open(a.out, "w"), separators=(",", ":"))
    tot = sum(b - c for c, b in spans)
    print(f"gaze: {len(rows)} frames, away from the lens {tot:.1f}s of {len(rows) / fps:.1f}s in {len(spans)} stretches")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--model", default="face_landmarker.task")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=None)
    ap.add_argument("--up", type=float, default=0.30, help="eyes-up score below this = not on the lens (the lens sits above the script)")
    ap.add_argument("--down", type=float, default=0.04, help="eyes-down score above this = reading")
    ap.add_argument("--side", type=float, default=0.30)
    ap.add_argument("--pad", type=float, default=0.12, help="seconds added to both ends of every look-away")
    ap.add_argument("--reuse", action="store_true", help="re-threshold the frames already in <out>")
    ap.add_argument("--check", action="store_true", help="fail if a big face is off the lens anywhere in this clip")
    ap.add_argument("--big", type=float, default=0.22, help="face width as a share of frame width that counts as his")
    a = ap.parse_args()
    if a.reuse:
        old = json.load(open(a.out))
        classify(old["frames"], old["fps"], a)
        return
    import mediapipe as mp
    from mediapipe.tasks import python as mpp
    from mediapipe.tasks.python import vision

    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=r_frame_rate:format=duration",
                                      "-of", "json", a.src], capture_output=True, text=True).stdout)
    num, den = info["streams"][0]["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    t1 = a.t1 if a.t1 is not None else float(info["format"]["duration"])
    W, H = 720, 1280
    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a.t0}", "-t", f"{t1 - a.t0}", "-i", a.src, "-an", "-vf", f"scale={W}:{H}",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=mpp.BaseOptions(model_asset_path=a.model), running_mode=vision.RunningMode.VIDEO, num_faces=1,
        output_face_blendshapes=True, output_facial_transformation_matrixes=True))
    rows, n = [], 0
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        res = det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.frombuffer(buf, np.uint8).reshape(H, W, 3)), int(n * 1000 / fps))
        row = {"t": round(a.t0 + n / fps, 3), "face": False}
        if res.face_blendshapes:
            b = {c.category_name: c.score for c in res.face_blendshapes[0]}
            m = np.array(res.facial_transformation_matrixes[0])
            lm = res.face_landmarks[0]
            row.update(face=True, fw=round(abs(lm[454].x - lm[234].x), 3),
                       down=round((b["eyeLookDownLeft"] + b["eyeLookDownRight"]) / 2, 3),
                       up=round((b["eyeLookUpLeft"] + b["eyeLookUpRight"]) / 2, 3),
                       side=round(max(b["eyeLookInLeft"] + b["eyeLookOutRight"], b["eyeLookOutLeft"] + b["eyeLookInRight"]) / 2, 3),
                       blink=round((b["eyeBlinkLeft"] + b["eyeBlinkRight"]) / 2, 3),
                       pitch=round(math.degrees(math.atan2(m[2, 1], m[2, 2])), 1), yaw=round(math.degrees(math.asin(-max(-1, min(1, m[2, 0])))), 1))
        rows.append(row)
        n += 1
    classify(rows, fps, a)
    if a.check:
        bad = [r["t"] for r in rows if r["face"] and r.get("fw", 0) >= a.big and not r["on"]]
        big = [r["t"] for r in rows if r["face"] and r.get("fw", 0) >= a.big]
        if bad:
            spans, s0, prev = [], bad[0], bad[0]
            for t in bad[1:]:
                if t - prev > 0.2: spans.append((s0, prev)); s0 = t
                prev = t
            spans.append((s0, prev))
            print("FACE OFF THE LENS in the render at: " + ", ".join(f"{x:.2f}-{y:.2f}s" for x, y in spans))
            raise SystemExit(1)
        print(f"check: his face is on screen for {len(big) / fps:.1f}s and on the lens in every frame of it")


if __name__ == "__main__":
    main()
