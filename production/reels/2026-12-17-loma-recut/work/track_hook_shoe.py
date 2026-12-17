"""Lomachenko's front shoe in the hook's overhead shot (b_lost.mp4), for variant D (drawings from frame 0).

  .venv/bin/python work/track_hook_shoe.py [--stills]   -> work/hook_shoe.json (+ work/hook_shoe.jpg)

b_lost.mp4 is yt-loma-angles-footwork.mp4 from 182.40 s, a 9:16 crop centred at 0.45 of the 1280x720 frame, scaled to
1080x1920 (work/precut.sh). The shot is not held steady here (it plays as it was filmed), so the shoe is tracked in the
frame itself: the neon-green blob nearest to where it was, seeded on the still at 183.10 s (the same seed as
work/build_board.py), backwards to the clip's first frame and forwards until it is lost for good.
"""
import json
import subprocess
import sys

import cv2
import numpy as np

SRC = "../../../media/loma-src/yt-loma-angles-footwork.mp4"
T0, DUR, FPS_SRC = 182.40, 3.60, 60.0
W_SRC, H_SRC = 1280, 720
CROP_X = W_SRC * 0.45 - H_SRC * 9 / 32          # left edge of the 9:16 crop in source pixels (373.5)
Z = 1920 / H_SRC                                  # source px -> screen px
SEED_T, SEED = 183.10, (603.0, 575.0)            # read off the still (work/board_A.jpg is the same frame)


def main():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{T0}", "-t", f"{DUR}", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H_SRC, W_SRC, 3)
    n = len(fr)
    idx = lambda t: int(round((t - T0) * FPS_SRC))  # noqa: E731
    hsv = [cv2.cvtColor(f, cv2.COLOR_BGR2HSV) for f in fr]
    seed = idx(SEED_T)
    shoe = {}

    def step(i, last):
        m = cv2.inRange(hsv[i], (28, 80, 100), (55, 255, 255))
        x0, y0 = int(last[0] - 50), int(last[1] - 45)
        roi = m[max(0, y0):y0 + 90, max(0, x0):x0 + 100]
        nlab, lab, stats, cen = cv2.connectedComponentsWithStats(roi)
        best = None
        for j in range(1, nlab):
            if stats[j, cv2.CC_STAT_AREA] >= 80:
                bx = stats[j, cv2.CC_STAT_LEFT] + stats[j, cv2.CC_STAT_WIDTH] / 2
                by = stats[j, cv2.CC_STAT_TOP] + stats[j, cv2.CC_STAT_HEIGHT] / 2
                d = np.hypot(bx - 50, by - 45)
                if best is None or d < best[0]:
                    best = (d, (max(0, x0) + bx, max(0, y0) + by))
        return best[1] if best else None

    for rng in (range(seed, -1, -1), range(seed + 1, n)):
        last, miss = (shoe.get(seed) or SEED), 0
        for i in rng:
            p = step(i, last)
            if p is None:
                miss += 1
                if miss > 24:            # 0.4 s without it: gone (behind a leg, or out of the shot)
                    break
                continue
            shoe[i], last, miss = p, p, 0
    frames, last_seen = [], None
    for q in range(int(round(DUR * 30))):
        i = min(n - 1, idx(T0 + q / 30))
        p = shoe.get(i)
        if p is not None:
            last_seen = [round((p[0] - CROP_X) * Z, 1), round(p[1] * Z, 1)]
        frames.append({"t": round(q / 30, 4), "shoe": last_seen if (p is not None or last_seen) else None, "seen": p is not None})
    # the last frame the shoe is seen at all, and the first stretch where it is (for the ring's in and out)
    seen = [f["t"] for f in frames if f["seen"]]
    json.dump({"src": SRC, "t0": T0, "frames": frames, "first_seen": seen[0], "last_seen": seen[-1]}, open("work/hook_shoe.json", "w"), separators=(",", ":"))
    print("hook shoe: seen in %d of %d frames, %.2f to %.2f s" % (len(seen), len(frames), seen[0], seen[-1]))
    if "--stills" in sys.argv:
        tiles = []
        for f in frames[::3]:
            q = int(round(f["t"] * 30))
            i = min(n - 1, idx(T0 + q / 30))
            c = cv2.resize(fr[i][:, int(CROP_X):int(CROP_X + H_SRC * 9 / 16)], (1080, 1920))
            if f["shoe"]:
                cv2.ellipse(c, (int(f["shoe"][0]), int(f["shoe"][1])), (80, 47), 0, 0, 360, (0, 0, 255) if f["seen"] else (128, 128, 128), 6)
            c = cv2.resize(c, (216, 384)); cv2.putText(c, f'{f["t"]:.2f}', (4, 18), 0, 0.55, (0, 255, 255), 1); tiles.append(c)
        while len(tiles) % 10: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite("work/hook_shoe.jpg", np.vstack([np.hstack(tiles[r:r + 10]) for r in range(0, len(tiles), 10)]), [cv2.IMWRITE_JPEG_QUALITY, 80])


if __name__ == "__main__":
    main()
