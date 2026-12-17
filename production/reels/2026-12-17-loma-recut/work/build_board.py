"""The telestration clip: the overhead Pedraza shot, held steady, in a 4:5 window, with two freezes to draw on.

  .venv/bin/python work/build_board.py            -> assets/broll/b_board.mp4 (1080x1920, 30 fps) + work/board.json

Why a script and not ffmpeg: the drawings (build.py) must sit exactly on the canvas. So
  1. the camera's slow pan is measured on the ring logo (template match, every source frame) and taken out: the floor
     does not move in the window, so a mark on the floor stays on that spot through motion and freezes;
  2. Lomachenko's front shoe (neon green) is tracked by colour in every frame, so the ring follows the shoe itself;
  3. the timeline (play / freeze A / play / freeze B / play) is written out with the positions build.py needs.
Source: media/loma-src/yt-loma-angles-footwork.mp4, 182.60 to 185.02 s (60 fps, 1280x720). Window: 576 px of its
width at 1.875x = 1080 x 1350, at y 285 (inside Instagram's 4:5 safe area), ink above and below for type.
"""
import json
import subprocess
import sys

import cv2
import numpy as np

SRC = "../../../media/loma-src/yt-loma-angles-footwork.mp4"
T0, T1 = 182.45, 185.10
FPS_SRC, FPS = 60.0, 30
X0, WIN_W, Z, WIN_Y = 300, 576, 1.875, 285          # window's left edge in the reference frame (183.50), zoom, top on screen
REF_T, FRZ_A, FRZ_B = 183.50, 183.10, 183.50
# output timeline: (kind, source from, source to | hold seconds)
TIMELINE = [("play", 182.60, FRZ_A), ("hold", FRZ_A, 0.70), ("play", FRZ_A, FRZ_B), ("hold", FRZ_B, 3.55), ("play", FRZ_B, 185.02)]
# round 1 (2026-12-17): the first freeze is short and comes early, so the pivot itself plays at real speed under "front foot";
# the second freeze ends on "while", so the right hand lands while he says "you're turning"
INK = (13, 11, 11)   # BGR of #0B0B0D


def main():
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{T0}", "-t", f"{T1 - T0}", "-i", SRC, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                         capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, 720, 1280, 3)
    n = len(fr)
    tt = T0 + np.arange(n) / FPS_SRC
    idx = lambda t: int(round((t - T0) * FPS_SRC))
    ref = idx(REF_T)

    # 1. camera pan: where the ring logo sits in each frame, relative to the reference frame
    g = [cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) for f in fr]
    tpl = g[ref][170:330, 860:1240]                       # the TR / ESPN logo, right of the fighters
    off = []
    for i in range(n):
        res = cv2.matchTemplate(g[i][130:370, 760:1280], tpl, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(res)
        x, y = loc
        # sub-pixel: parabola through the peak and its neighbours
        def sub(a, b, c): d = a - 2 * b + c; return 0.0 if abs(d) < 1e-9 else 0.5 * (a - c) / d
        sx = sub(res[y, x - 1], res[y, x], res[y, x + 1]) if 0 < x < res.shape[1] - 1 else 0.0
        sy = sub(res[y - 1, x], res[y, x], res[y + 1, x]) if 0 < y < res.shape[0] - 1 else 0.0
        off.append((x + sx - 100, y + sy - 40, mx))
    off = np.array(off)
    k = np.ones(7) / 7
    dx = np.convolve(np.pad(off[:, 0], 3, mode="edge"), k, "valid")
    dy = np.convolve(np.pad(off[:, 1], 3, mode="edge"), k, "valid")
    print("pan x %.1f .. %.1f px, y %.1f .. %.1f px, worst match %.2f" % (dx.min(), dx.max(), dy.min(), dy.max(), off[:, 2].min()))

    # 2. his front shoe: neon green blob nearest to where it was (floor coordinates = source coordinates minus the pan)
    hsv = [cv2.cvtColor(f, cv2.COLOR_BGR2HSV) for f in fr]
    shoe, last = {}, (603.0 - dx[idx(FRZ_A)], 575.0 - dy[idx(FRZ_A)])       # read off the still at 183.10
    order = list(range(idx(FRZ_A), -1, -1)) + list(range(idx(FRZ_A) + 1, idx(FRZ_B) + 1))
    for i in order:
        if i == idx(FRZ_A) + 1: last = shoe.get(idx(FRZ_A), last)
        m = cv2.inRange(hsv[i], (28, 80, 100), (55, 255, 255))
        cx, cy = last[0] + dx[i], last[1] + dy[i]
        x0, y0 = int(cx - 50), int(cy - 45)
        roi = m[y0:y0 + 90, x0:x0 + 100]
        nlab, lab, stats, cen = cv2.connectedComponentsWithStats(roi)
        best = None
        for j in range(1, nlab):
            if stats[j, cv2.CC_STAT_AREA] >= 80:
                bx = stats[j, cv2.CC_STAT_LEFT] + stats[j, cv2.CC_STAT_WIDTH] / 2      # middle of the whole shoe, not of its brightest part
                by = stats[j, cv2.CC_STAT_TOP] + stats[j, cv2.CC_STAT_HEIGHT] / 2
                d = np.hypot(bx - 50, by - 45)
                if best is None or d < best[0]: best = (d, (bx, by))
        if best is not None:
            last = (x0 + best[1][0] - dx[i], y0 + best[1][1] - dy[i])
            shoe[i] = last
    print("shoe found in %d of %d frames up to freeze B" % (len(shoe), idx(FRZ_B) + 1))

    # 3. frames out
    def window(i, pan=0.0):
        """The 4:5 window for source frame i, floor held still (pan = extra shift left, for the last stretch)."""
        x = X0 + dx[i] - pan
        M = np.float32([[Z, 0, -x * Z], [0, Z, -dy[i] * Z]])
        return cv2.warpAffine(fr[i], M, (1080, 1350), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)

    def to_screen(p):   # floor coordinates -> output pixels
        return [round((p[0] - X0) * Z, 1), round(WIN_Y + p[1] * Z, 1)]

    out, meta, t = [], [], 0.0
    for seg in TIMELINE:
        if seg[0] == "play":
            a, b = seg[1], seg[2]
            m = int(round((b - a) * FPS))
            for q in range(m):
                st = a + q / FPS
                i = min(n - 1, idx(st))
                pan = 150 * np.clip((st - 183.75) / 0.5, 0, 1) ** 1.5 if a >= FRZ_B else 0.0      # follow them toward the ropes at the end
                out.append((i, pan)); meta.append({"t": round(len(meta) / FPS, 4), "src": round(st, 3), "hold": False})
        else:
            i = idx(seg[1])
            for q in range(int(round(seg[2] * FPS))):
                out.append((i, 0.0)); meta.append({"t": round(len(meta) / FPS, 4), "src": seg[1], "hold": True})
    wr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1080x1920", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
                           "-colorspace", "bt709", "assets/broll/b_board.mp4"], stdin=subprocess.PIPE)
    canvas = np.zeros((1920, 1080, 3), np.uint8); canvas[:] = INK
    for i, pan in out:
        canvas[WIN_Y:WIN_Y + 1350] = window(i, pan)
        wr.stdin.write(canvas.tobytes())
    wr.stdin.close(); wr.wait()

    # shoe position per output frame (None where it is hidden: build.py holds the last one)
    last = None
    for m_, (i, pan) in zip(meta, out):
        if i in shoe and m_["src"] <= FRZ_B + 1e-6: last = to_screen(shoe[i])
        m_["shoe"] = last if m_["src"] <= FRZ_B + 1e-6 else None
        m_["seen"] = bool(i in shoe)                     # False while Pedraza's leg hides it: the ring holds its place and dims
    t_a = next(m["t"] for m in meta if m["hold"] and m["src"] == FRZ_A)
    t_b = next(m["t"] for m in meta if m["hold"] and m["src"] == FRZ_B)
    json.dump({"fps": FPS, "dur": round(len(out) / FPS, 3), "window": {"y": WIN_Y, "h": 1350, "zoom": Z, "x0": X0},
               "freeze_a": [t_a, round(t_a + TIMELINE[1][2], 3)], "freeze_b": [t_b, round(t_b + TIMELINE[3][2], 3)],
               "frames": meta}, open("work/board.json", "w"), separators=(",", ":"))
    print("board: %d frames, %.2f s; freeze A at %.2f, freeze B at %.2f" % (len(out), len(out) / FPS, t_a, t_b))

    if "--stills" in sys.argv:
        tiles = []
        for m_, (i, pan) in list(zip(meta, out))[:int((t_b + 0.1) * FPS):3]:
            c = window(i, pan)
            if m_["shoe"]:
                cv2.ellipse(c, (int(m_["shoe"][0]), int(m_["shoe"][1] - WIN_Y)), (78, 46), 0, 0, 360, (0, 0, 255), 3)
            c = c[820:1240, 300:760]; cv2.putText(c, f'{m_["t"]:.2f}', (6, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 255), 2); tiles.append(c)
        while len(tiles) % 7: tiles.append(np.zeros_like(tiles[0]))
        cv2.imwrite("work/board_shoe.jpg", np.vstack([np.hstack(tiles[r:r + 7]) for r in range(0, len(tiles), 7)]))       # measured stills for placing the drawings (screen pixels, grid every 100)
        for name, i in (("A", idx(FRZ_A)), ("B", idx(FRZ_B)), ("hit", idx(183.90)), ("tail", idx(184.98))):
            c = canvas.copy(); c[WIN_Y:WIN_Y + 1350] = window(i, 150 * np.clip((tt[i] - 183.75) / 0.5, 0, 1) ** 1.5 if name in ("hit", "tail") else 0)
            for x in range(0, 1080, 100): cv2.line(c, (x, 0), (x, 1920), (0, 255, 255), 1); cv2.putText(c, str(x), (x + 3, 300), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            for y in range(0, 1920, 100): cv2.line(c, (0, y), (1080, y), (0, 255, 255), 1); cv2.putText(c, str(y), (3, y - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            if name in ("A", "B") and i in shoe:
                p = to_screen(shoe[i]); cv2.ellipse(c, (int(p[0]), int(p[1])), (70, 40), 0, 0, 360, (0, 0, 255), 3)
            cv2.imwrite(f"work/board_{name}.jpg", c[WIN_Y:WIN_Y + 1350])


if __name__ == "__main__":
    main()
