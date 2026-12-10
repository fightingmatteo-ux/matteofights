"""Find where your CapCut cut came from in the original, from the audio alone.

    python -P tools/editor/match_cut.py "C:/path/capcut-export.mp4" "C:/path/DJI_original.MP4" [--out cut.segments.json]

Matteo cuts in CapCut and exports a small file. The export's sound IS the original's sound, so this finds, for every
stretch of the export, the exact second in the original it was cut from (sample-accurate, ~0.1 ms), with no upload:
both files are read on this PC. Result = the cuts he chose, as source timestamps. Gain changes (loudness), AAC
re-encoding and 12 ms fades do not matter. Pieces that are not in the original (b-roll, music) come out as unmatched.

Method: 8 kHz mono audio of both. 2 s windows of the export are cross-correlated (normalised, FFT) against the whole
original; confident peaks give a few candidate offsets (original time minus export time). Then every 25 ms frame of the
export is scored against each candidate offset and a Viterbi pass picks one offset per frame with a penalty for
switching: the switches are the cuts. A cut inside a pause is placed in the middle of the pause.

Output JSON: {"segments": [{"exp": [s, e], "src": [s, e], "offset": o, "score": mean_ncc}], ...} (seconds).
Next: tools/editor/apply_edit.py cuts the ORIGINAL at exactly these stretches (takes with "exact": true).
"""
import argparse, json, subprocess, sys
import numpy as np

SR = 8000


def load(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if r.returncode or not r.stdout:
        sys.exit(f"cannot read audio from {path}: {r.stderr.decode()[-300:]}")
    x = np.frombuffer(r.stdout, "<f4").astype(np.float64)
    return np.concatenate([[0], x[1:] - 0.97 * x[:-1]])          # pre-emphasis: speech, not rumble


def window_peaks(exp, orig, L=2 * SR, hop=SR, gate=None):
    N = 1 << int(np.ceil(np.log2(len(orig) + L)))
    O = np.fft.rfft(orig, N)
    cs = np.concatenate([[0], np.cumsum(orig ** 2)])
    eo = np.sqrt(np.maximum(cs[L:len(orig) + 1] - cs[: len(orig) - L + 1], 0)) + 1e-9
    if gate is None: gate = (0.15 * np.sqrt((exp ** 2).mean())) ** 2 * L   # quieter than this = a pause, nothing to match
    out = []
    for s in range(0, len(exp) - L + 1, hop):
        w = exp[s: s + L]; en = float(w @ w)
        if en < gate: continue
        c = np.fft.irfft(np.conj(np.fft.rfft(w, N)) * O, N)[: len(orig) - L + 1]
        ncc = c / (np.sqrt(en) * eo)
        lag = int(np.argmax(ncc)); out.append((s, lag, float(ncc[lag])))
    return out


def candidates(peaks, thr=0.8, tol=0.02 * SR):
    offs = sorted(lag - s for s, lag, p in peaks if p >= thr)
    groups = []
    for o in offs:
        if groups and o - groups[-1][-1] <= tol: groups[-1].append(o)
        else: groups.append([o])
    return [int(round(np.median(g))) for g in groups]


def frame_scores(exp, orig, offs, n=SR // 40):
    F = len(exp) // n
    X = exp[: F * n].reshape(F, n); ex = (X ** 2).sum(1)
    pad = np.concatenate([np.zeros(n), orig, np.zeros(len(exp) + n)])
    S = np.zeros((F, len(offs)))
    for k, o in enumerate(offs):
        a = np.arange(F) * n + o + n                                 # index into pad
        ok = (a >= 0) & (a + n <= len(pad))
        Y = np.zeros((F, n))
        idx = a[ok][:, None] + np.arange(n)[None]
        Y[ok] = pad[idx]
        ey = (Y ** 2).sum(1)
        S[:, k] = (X * Y).sum(1) / (np.sqrt(ex * ey) + 1e-12)
    quiet = ex < (0.1 * np.sqrt((exp ** 2).mean())) ** 2 * n
    S[quiet] = 0.0
    return S, quiet, n


def viterbi(S, quiet, switch=0.35, none=0.25):
    F, K = S.shape
    E = np.concatenate([S, np.where(quiet, 0.0, none)[:, None]], 1)    # a pause never counts as "not in the original"
    dp = np.zeros((F, K + 1)); bp = np.zeros((F, K + 1), int)
    dp[0] = E[0]
    for f in range(1, F):
        best = dp[f - 1].max(); arg = int(dp[f - 1].argmax())
        for k in range(K + 1):
            stay = dp[f - 1, k]; sw = best - switch
            if stay >= sw: dp[f, k] = stay + E[f, k]; bp[f, k] = k
            else: dp[f, k] = sw + E[f, k]; bp[f, k] = arg
    path = [int(dp[-1].argmax())]
    for f in range(F - 1, 0, -1): path.append(bp[f, path[-1]])
    return path[::-1]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("export"); ap.add_argument("original"); ap.add_argument("--out")
    ap.add_argument("--min-seg", type=float, default=0.25, help="ignore pieces shorter than this (s)")
    a = ap.parse_args()
    exp, orig = load(a.export), load(a.original)
    print(f"export {len(exp) / SR:.1f}s, original {len(orig) / SR:.1f}s")
    peaks = window_peaks(exp, orig)
    offs = candidates(peaks)
    print(f"{len(peaks)} windows matched, {len(offs)} distinct source offsets")
    if not offs: sys.exit("nothing in the export matches the original's audio")
    S, quiet, n = frame_scores(exp, orig, offs)
    grms = float(np.sqrt((exp ** 2).mean()))
    for _ in range(2):   # short pieces (< 2 s) have no pure 2 s window: search what is still unexplained with shorter ones
        bad = (S.max(1) < 0.5) & ~quiet; F = len(bad); groups, f = [], 0
        while f < F:
            if bad[f]:
                g = f
                while g + 1 < F and (bad[g + 1] or bad[g + 2: g + 5].any() and g + 1 < F): g += 1
                if g - f + 1 >= 10: groups.append((f, g + 1))
                f = g + 1
            else: f += 1
        new_offs = []
        for f0, f1 in groups:
            t0, t1 = f0 * n, min(len(exp), f1 * n); L = int(min(SR, t1 - t0))
            if L < SR // 4: continue
            for s_, lag, pk in window_peaks(exp[t0:t1], orig, L=L, hop=max(L // 2, 1), gate=(0.1 * grms) ** 2 * L):
                o = lag - (t0 + s_)
                if pk >= 0.75 and all(abs(o - c) > 0.02 * SR for c in offs + new_offs): new_offs.append(o)
        if not new_offs: break
        offs = offs + new_offs; print(f"  +{len(new_offs)} offsets from short pieces")
        S, quiet, n = frame_scores(exp, orig, offs)
    path = viterbi(S, quiet); K = len(offs)
    segs, i = [], 0
    while i < len(path):
        j = i
        while j + 1 < len(path) and path[j + 1] == path[i]: j += 1
        segs.append([i, j + 1, path[i]]); i = j + 1
    # a cut that lands inside a pause goes in the middle of the pause
    for b in range(1, len(segs)):
        f = segs[b][0]; l = r = f
        while l - 1 >= 0 and quiet[l - 1]: l -= 1
        while r < len(quiet) and quiet[r]: r += 1
        if r - l >= 3 and r - l <= 160 and l <= f <= r:   # cut in a pause: keep ~0.15 s after the last word, ~0.1 s before the next
            mid = (l + r) // 2
            segs[b - 1][1] = min(l + 6, mid); segs[b][0] = max(r - 4, mid)
    out = []
    for f0, f1, k in segs:
        if k == K or (f1 - f0) * n / SR < a.min_seg: continue
        o = offs[k]; sc = float(S[f0:f1, k][~quiet[f0:f1]].mean()) if (~quiet[f0:f1]).any() else 0.0
        t0, t1 = f0 * n / SR, f1 * n / SR
        out.append({"exp": [round(t0, 3), round(t1, 3)], "src": [round(t0 + o / SR, 3), round(t1 + o / SR, 3)], "offset": round(o / SR, 4), "score": round(sc, 3)})
    # touching pieces with the same offset are one piece
    merged = []
    for s in out:
        if merged and merged[-1]["offset"] == s["offset"] and abs(merged[-1]["exp"][1] - s["exp"][0]) < 0.06:
            merged[-1]["exp"][1] = s["exp"][1]; merged[-1]["src"][1] = s["src"][1]
        else: merged.append(s)
    # speech in the export that no piece explains (too short to find, or not in the original): say so, never guess
    cov = np.zeros(len(path), bool)
    for sg in merged: cov[int(sg["exp"][0] * SR / n): int(sg["exp"][1] * SR / n)] = True
    gaps, f = [], 0
    while f < len(cov):
        if not cov[f] and not quiet[f]:
            g = f
            while g + 1 < len(cov) and not cov[g + 1] and not quiet[g + 1]: g += 1
            if (g - f + 1) * n / SR >= 0.15: gaps.append([round(f * n / SR, 2), round((g + 1) * n / SR, 2)])
            f = g + 1
        else: f += 1
    res = {"export": str(a.export), "original": str(a.original), "export_seconds": round(len(exp) / SR, 3), "segments": merged, "unmatched_speech": gaps}
    dst = a.out or str(a.export).rsplit(".", 1)[0] + ".segments.json"
    json.dump(res, open(dst, "w"), indent=1)
    for s in merged: print(f"  export {s['exp'][0]:7.2f}-{s['exp'][1]:7.2f}  <-  original {s['src'][0]:8.2f}-{s['src'][1]:8.2f}   match {s['score']:.2f}")
    for g in gaps: print(f"  WARNING: speech in the export at {g[0]:.2f}-{g[1]:.2f} s could not be placed in the original")
    ed = {"version": 1, "tool": "match_cut", "source": {"name": str(a.original).replace("\\", "/").split("/")[-1]},
          "takes": [{"name": f"S{i + 1:02d}", "ranges": [{"start": sg["src"][0], "end": sg["src"][1], "exact": True}]} for i, sg in enumerate(merged)],
          "variants": {"A": [f"S{i + 1:02d}" for i in range(len(merged))]}, "keys": [], "hooks": {}, "card": None}
    json.dump(ed, open(dst.replace(".segments.json", "") + ".edit.json", "w"), indent=1)
    print("->", dst, "and", dst.replace(".segments.json", "") + ".edit.json")


if __name__ == "__main__":
    main()
