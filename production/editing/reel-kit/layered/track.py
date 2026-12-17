"""Where his face and hair are in every frame, so type and graphics can sit behind, around and on him.

  python track.py <aroll.mp4> <fg_full.webm> <out track.json> [--edl work/edl_A.json] [--model yunet.onnx]

Face: OpenCV's YuNet detector on the A-roll (eyes, face box). Hair: the cut-out's alpha (cutout.py), which is
the only thing that knows where his curls end. Smoothed inside each take (never across a cut: the EDL's joins).
Output, one value per frame, in A-roll pixels:
  x    centre of his face          y    eye line           w   cheek to cheek      chin  chin
  top  top of his hair             l/r  left / right edge of his head at the eye line (hair included)
Model (230 KB): https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
Needs: pip install opencv-python-headless numpy (the reel's .venv). MediaPipe was tried first and needs libEGL, which a
cloud session does not have. About 45 s for a 45 s take on 4 CPUs.
"""
import argparse
import json
import subprocess

import numpy as np


def frames(src, w, h, pix="rgb24", extra=(), pre=""):
    ch = 3 if pix == "rgb24" else 1
    p = subprocess.Popen(["ffmpeg", "-v", "error", *extra, "-i", src, "-an", "-vf", f"{pre}scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", pix, "-"],
                         stdout=subprocess.PIPE)
    while True:
        buf = p.stdout.read(w * h * ch)
        if len(buf) < w * h * ch:
            break
        yield np.frombuffer(buf, np.uint8).reshape(h, w, ch) if ch == 3 else np.frombuffer(buf, np.uint8).reshape(h, w)
    p.wait()


def smooth(a, joins, fps, win=9):
    """Centred moving average inside each take; gaps (no face found) are filled from their neighbours first."""
    a = np.array(a, float)
    idx = np.arange(len(a))
    ok = ~np.isnan(a)
    if ok.sum() == 0:
        return a
    a = np.interp(idx, idx[ok], a[ok])
    cuts = [0] + [int(round(j * fps)) for j in joins] + [len(a)]
    out = a.copy()
    k = np.ones(win) / win
    for s, e in zip(cuts, cuts[1:]):
        if e - s >= win:
            pad = np.pad(a[s:e], win // 2, mode="edge")
            out[s:e] = np.convolve(pad, k, mode="valid")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("aroll"); ap.add_argument("fg"); ap.add_argument("out")
    ap.add_argument("--edl"); ap.add_argument("--model", default="yunet.onnx")
    a = ap.parse_args()
    import cv2

    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                                      "-of", "json", a.aroll], capture_output=True, text=True).stdout)["streams"][0]
    W, H = info["width"], info["height"]
    num, den = info["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    joins = json.load(open(a.edl))["joins"] if a.edl else []

    sw, sh = 540, 960
    det = cv2.FaceDetectorYN.create(a.model, "", (sw, sh), 0.6, 0.3, 10)
    k = W / sw
    x, y, w, chin = [], [], [], []
    for fr in frames(a.aroll, sw, sh):
        _, faces = det.detect(np.ascontiguousarray(fr[:, :, ::-1]))
        if faces is not None and len(faces):
            f = max(faces, key=lambda q: q[2] * q[3])          # the biggest face: him
            x.append((f[4] + f[6]) / 2 * k); y.append((f[5] + f[7]) / 2 * k); w.append(f[2] * k); chin.append((f[1] + f[3]) * k)
        else:
            x.append(np.nan); y.append(np.nan); w.append(np.nan); chin.append(np.nan)
    n = len(x)

    top, left, right = [], [], []
    aw, ah = 270, 480
    xs, ys = smooth(x, joins, fps), smooth(y, joins, fps)
    for i, al in enumerate(frames(a.fg, aw, ah, "gray", extra=("-c:v", "libvpx-vp9"), pre="alphaextract,")):
        if i >= n:
            break
        m = al > 128
        cx = int(np.clip(xs[i] / W * aw, 20, aw - 20))
        col = m[:, max(0, cx - 30):cx + 30].mean(1) > 0.15
        rows = np.where(col)[0]
        top.append(rows[0] / ah * H if len(rows) else np.nan)
        ry = int(np.clip(ys[i] / H * ah, 0, ah - 1))
        band = np.where(m[max(0, ry - 12):ry + 12].mean(0) > 0.5)[0]
        left.append(band[0] / aw * W if len(band) else np.nan)
        right.append(band[-1] / aw * W if len(band) else np.nan)
    while len(top) < n:
        top.append(np.nan); left.append(np.nan); right.append(np.nan)

    r = lambda v, win=9: [round(float(q), 1) for q in smooth(v, joins, fps, win)]
    out = {"fps": fps, "n": n, "W": W, "H": H, "x": r(x), "y": r(y), "w": r(w, 15), "chin": r(chin), "top": r(top, 15), "l": r(left, 15), "r": r(right, 15)}
    json.dump(out, open(a.out, "w"), separators=(",", ":"))
    med = lambda k: float(np.median(out[k]))
    print(f"track: {n} frames, face found in {int(np.sum(~np.isnan(np.array(x, float))))}; median x {med('x'):.0f} eye-line {med('y'):.0f} "
          f"hair top {med('top'):.0f} chin {med('chin'):.0f} head {med('l'):.0f}-{med('r'):.0f}")


if __name__ == "__main__":
    main()
