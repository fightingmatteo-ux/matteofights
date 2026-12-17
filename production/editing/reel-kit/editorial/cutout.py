"""Cut Matteo out of the A-roll so a big hook word can sit BEHIND his head (the kaixerb "HEY" look).

  python cutout.py <aroll.mp4> <out_fg.webm> [--from S] [--to S] [--model rvm_mobilenetv3_fp32.onnx]

Runs Robust Video Matting (video model: recurrent, so hair edges stay stable frame to frame) on CPU with
onnxruntime and writes a VP9 WebM with alpha: the person only, same size/fps/timing as the A-roll range.
The template stacks: A-roll -> behind-text -> this WebM (data-start = --from). Works in a cloud session:
  python3 -m venv .venv && .venv/bin/pip install onnxruntime numpy
  curl -L -o rvm_mobilenetv3_fp32.onnx \
    https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
~0.2-0.4 s per 1080x1920 frame on 4 CPUs, so cut only the seconds that carry behind-text (--from/--to).
"""
import os
import argparse
import json
import subprocess

import numpy as np


def head_top(fg_webm, t, x0=300, x1=780, thr=128):
    """Top of Matteo's head (px, A-roll coords) at time t, from the cut-out's alpha. Used to tuck captions behind
    his hair: plan.build(back_top=lambda t: head_top(...) - 220)."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-ss", f"{t}", "-i", fg_webm, "-frames:v", "1",
                          "-vf", "alphaextract,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    w = 1080
    a = np.frombuffer(raw, np.uint8).reshape(-1, w)[:, x0:x1]
    rows = np.where((a > thr).mean(1) > 0.08)[0]
    return int(rows[0]) if len(rows) else None


def main():
    import onnxruntime as ort
    try:
        import cv2
    except ImportError:
        cv2 = None

    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--from", dest="t0", type=float, default=0.0)
    ap.add_argument("--to", dest="t1", type=float, default=None)
    ap.add_argument("--model", default="rvm_mobilenetv3_fp32.onnx")
    ap.add_argument("--ratio", type=float, default=0.25, help="RVM downsample_ratio (0.25 suits 1080p)")
    ap.add_argument("--fgr", action="store_true", help="edge pixels take RVM's own foreground colour, so no wall-coloured "
                    "halo shows when the background behind him is darkened or replaced (the layered look)")
    ap.add_argument("--wall", action="store_true", help="he stands in front of a light, even wall: hair edges are cleaned against "
                    "the wall's own colour (no pale haze around his curls on a dark background). Needs opencv")
    ap.add_argument("--key-below", type=float, default=None, help="pixel row: below it, anything clearly darker than the wall "
                    "also counts as him (a bag or pads he holds, which the model leaves half see-through), so a silhouette or a "
                    "dark wall shows no patchy hole. For a light, even wall only")
    a = ap.parse_args()

    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                      "stream=width,height,r_frame_rate:format=duration", "-of", "json", a.src],
                                     capture_output=True, text=True).stdout)
    W, H = info["streams"][0]["width"], info["streams"][0]["height"]
    fps = info["streams"][0]["r_frame_rate"]
    t1 = a.t1 if a.t1 is not None else float(info["format"]["duration"])
    dur = t1 - a.t0

    rd = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a.t0}", "-t", f"{dur}", "-i", a.src, "-an",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                           "-r", fps, "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-b:v", os.environ.get("CUTOUT_BITRATE", "6M"),
                           "-deadline", "good", "-cpu-used", "4", "-auto-alt-ref", "0", a.out], stdin=subprocess.PIPE)

    so = ort.SessionOptions(); so.intra_op_num_threads = 4
    sess = ort.InferenceSession(a.model, so, providers=["CPUExecutionProvider"])
    rec = [np.zeros((1, 1, 1, 1), np.float32)] * 4
    ratio = np.array([a.ratio], np.float32)
    n = 0
    while True:
        buf = rd.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        rgb = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        src = (rgb.astype(np.float32) / 255).transpose(2, 0, 1)[None]
        fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3],
                                         "downsample_ratio": ratio})
        pa = np.clip(pha[0, 0], 0, 1)
        rgbf = wallmap = None
        if (a.wall or a.key_below is not None) and cv2 is not None:
            # the wall's colour everywhere in the frame, from the parts the model is sure are wall
            rgbf = rgb.astype(np.float32)
            sm = cv2.resize(rgbf, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
            sb = cv2.resize((pa < 0.02).astype(np.float32), (W // 8, H // 8), interpolation=cv2.INTER_AREA)
            top = sb[: sb.shape[0] // 2] > 0.9                              # the wall is what fills the upper half around him
            med = np.median(sm[: sb.shape[0] // 2][top], axis=0) if top.any() else np.array([200, 200, 200], np.float32)
            sb = sb * (np.abs(sm - med).max(2) < 60)                         # a dark thing the model calls background (a bag) is not wall
            num, den = cv2.blur(sm * sb[..., None], (41, 41)), cv2.blur(sb, (41, 41))[..., None]
            wallmap = cv2.resize(np.where(den > 0.02, num / np.maximum(den, 1e-4), med).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
        if a.wall and wallmap is not None:
            # near his outline, anything colourless that still looks like the wall IS wall (the gaps between his curls)
            near = cv2.dilate((cv2.resize(pa, (W // 4, H // 4), interpolation=cv2.INTER_AREA) < 0.97).astype(np.uint8), np.ones((13, 13), np.uint8))
            near = cv2.resize(near, (W, H), interpolation=cv2.INTER_NEAREST).astype(bool)
            edge = (pa < 0.97) | (near & ((rgbf.max(2) - rgbf.min(2)) < 16))
            t = np.clip((np.abs(rgbf - wallmap).max(2) - 8) / 26, 0, 1)
            pa = np.where(edge, pa * t * t * (3 - 2 * t), pa)
            fore = (rgbf - (1 - pa)[..., None] * wallmap) / np.maximum(pa, 0.3)[..., None]    # take the wall's light out of his edge
            rgb = np.where((edge & (pa < 0.97))[..., None], np.clip(np.maximum(fore, 0.35 * rgbf), 0, 255).astype(np.uint8), rgb)
        if a.key_below is not None:
            if n == 0:
                ramp = np.clip((np.arange(H, dtype=np.float32) - a.key_below) / 80, 0, 1)[:, None]
            lw = np.array([0.299, 0.587, 0.114], np.float32)
            luma = rgb.astype(np.float32) @ lw if rgbf is None else rgbf @ lw
            wl = wallmap @ lw if wallmap is not None else 200.0
            key = np.clip((wl - luma - 45) / 40, 0, 1)
            pa = np.maximum(pa, key * key * (3 - 2 * key) * ramp)
            if cv2 is not None:      # holes inside him (a pale mic, a logo) are him too; the bottom edge counts as closed
                small = (cv2.resize(pa, (W // 4, H // 4), interpolation=cv2.INTER_AREA) > 0.5).astype(np.uint8)
                pad = np.zeros((small.shape[0] + 2, small.shape[1] + 2), np.uint8)
                pad[1:-1, 1:-1] = small
                pad[-1, :] = 1
                ff = pad.copy()
                cv2.floodFill(ff, None, (0, 0), 2)
                body = ((ff[1:-1, 1:-1] == 0) | (small > 0)).astype(np.uint8)       # him, holes closed
                inside = cv2.erode(np.pad(body, ((0, 3), (0, 0)), constant_values=1), np.ones((5, 5), np.uint8))[:-3]   # his edge stays the model's
                pa = np.maximum(pa, cv2.resize(inside.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) * ramp)
        alpha = (pa * 255).astype(np.uint8)
        if a.fgr and not a.wall:   # only where he is semi-transparent (hair, edges): solid pixels keep the camera's own colour
            edge = (pa < 0.97)[..., None]
            rgb = np.where(edge, (np.clip(fgr[0], 0, 1).transpose(1, 2, 0) * 255).astype(np.uint8), rgb)
        wr.stdin.write(np.dstack([rgb, alpha]).tobytes())
        n += 1
        if n % 30 == 0:
            print(f"{n} frames", flush=True)
    wr.stdin.close(); wr.wait(); rd.wait()
    print(f"cutout: {n} frames {a.t0:.2f}-{t1:.2f}s -> {a.out}")


if __name__ == "__main__":
    main()
