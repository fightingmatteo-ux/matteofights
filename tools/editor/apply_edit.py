"""Step 3 of the cockpit editor: turn the edit.json you exported into a ready-to-render reel folder, on this PC.

    python -P tools/editor/apply_edit.py my.edit.json --prep "C:/path/clip.edit" --source "C:/path/original.mp4" \
        --reel production/reels/2026-12-11-my-reel [--cube grade.cube]

Reads only what you kept from the (possibly 4 GB) original: every take is cut at the quietest 10 ms in its gaps,
graded with --cube (DJI D-Log 2 LUT + exposure/white balance, see tools/editor/README.md) and joined into a slim
assets/raw.mp4 (a few tens of MB). Writes in the reel folder:
    assets/raw.mp4, assets/voice.wav   only the kept stretches (graded video, untouched voice)
    work/takes.json, work/words.json   for assemble.py (A, B, C cuts)
    work/reel.json                     hooks, keywords, card: read by build.py (reel-kit/editorial/build_edit.py)
    build.py, make.sh, package.json, hyperframes.json, work/template.html, assets/lib/gsap.min.js   (from the kit)
Then: python -P ../../editing/reel-kit/scripts/assemble.py work/takes.json, upload assets/media/aroll_*.mp4 and run the
render workflow (tools/editor/README.md). The original is only read, never copied or uploaded.
"""
import argparse, json, re, shutil, subprocess, sys, wave
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "production/editing/reel-kit/editorial"
TEMPLATE = ROOT / "production/reels/_TEMPLATE/editorial"
LEAD, TAIL_IN, TAIL_END = 0.16, 0.14, 0.38     # seconds of room before a range / after a mid range / after a take's last range
MARGIN = 0.25                                  # extra source kept around each stretch so snapping and fades never run dry


def tok(s):
    return "".join(c for c in s.upper() if c.isalnum() or c == "'").strip("'")


def sh(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=cwd)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd[:5]))} ...\n{r.stderr[-1200:]}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit"); ap.add_argument("--prep", required=True, help="folder from prep.py (words.json, voice.wav, meta.json)")
    ap.add_argument("--source", required=True, help="the original (or the CapCut export) to cut from")
    ap.add_argument("--reel", required=True); ap.add_argument("--cube", help="combined grade .cube (omit = no grade)")
    a = ap.parse_args()
    E = json.load(open(a.edit, encoding="utf-8")); prep = Path(a.prep).resolve(); reel = Path(a.reel).resolve(); a.source = str(Path(a.source).resolve())
    words = json.load(open(prep / "words.json", encoding="utf-8"))
    words = [{"i": i, "text": str(w["text"]).strip(), "start": float(w["start"]), "end": float(w["end"])} for i, w in enumerate(words)]
    with wave.open(str(prep / "voice.wav")) as w:
        sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
    hop = int(sr * .01); n = len(x) // hop; env = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)); DUR = len(x) / sr

    def lowest(lo, hi, near):
        lo, hi = max(0, lo), max(lo, hi); ia, ib = int(lo / .01), min(n - 1, int(hi / .01)); seg = env[ia: ib + 1]
        cand = [i for i in range(ia, ib + 1) if env[i] <= seg.min() * 1.25 + 1e-4]
        return round(min(cand, key=lambda i: abs(i * .01 - near)) * .01, 2)

    prevend = lambda i: words[i - 1]["end"] if i > 0 else 0.0
    nextstart = lambda i: words[i + 1]["start"] if i + 1 < len(words) else DUR

    # ---- takes -> ranges in source seconds, every boundary snapped to the quietest 10 ms of its gap
    for t in E["takes"]:   # exact ranges (from match_cut.py: the cuts Matteo made in CapCut): word indices from the times
        for r in t["ranges"]:
            if r.get("exact"):
                inside = [w["i"] for w in words if w["start"] >= r["start"] - .05 and w["end"] <= r["end"] + .05]
                r["a"], r["b"] = (inside[0], inside[-1]) if inside else (0, 0)
    takes = {t["name"]: [(r["a"], r["b"]) for r in t["ranges"]] for t in E["takes"]}
    exact = {t["name"]: [(r["start"], r["end"]) if r.get("exact") else None for r in t["ranges"]] for t in E["takes"]}
    cut = {}
    for nm, rs in takes.items():
        rr = []
        for k, (ia, ib) in enumerate(rs):
            if exact[nm][k]:      # his own cut: keep it as he made it
                rr.append([max(0.0, exact[nm][k][0]), min(DUR - .02, exact[nm][k][1])]); continue
            tail = TAIL_END if k == len(rs) - 1 else TAIL_IN
            s_ = lowest(max(words[ia]["start"] - LEAD, prevend(ia) + .02), words[ia]["start"] - .03, words[ia]["start"] - .55 * LEAD)
            e_ = min(DUR - .02, lowest(words[ib]["end"] + .03, min(words[ib]["end"] + tail, nextstart(ib) - .03), words[ib]["end"] + .6 * tail))
            rr.append([max(0.0, min(s_, words[ia]["start"] - .02)), e_])
        cut[nm] = rr
    # loop: a variant that ends on the words right before its opening hook shares ONE cut point, so the replay is seamless
    for v, names in E["variants"].items():
        if len(names) > 1 and takes[names[-1]][-1][1] + 1 == takes[names[0]][0][0]:
            ib = takes[names[-1]][-1][1]
            p = lowest(words[ib]["end"] - .08, words[ib + 1]["start"] + .05, (words[ib]["end"] + words[ib + 1]["start"]) / 2)
            cut[names[-1]][-1][1] = p; cut[names[0]][0][0] = p
    cut = {nm: [[round(x, 2), round(y, 2)] for x, y in rr] for nm, rr in cut.items()}

    # ---- slim source: only the kept stretches (+margin), merged, graded
    segs = sorted((max(0, r[0] - MARGIN), min(DUR, r[1] + MARGIN)) for rs in cut.values() for r in rs)
    merged = []
    for s, e in segs:
        if merged and s <= merged[-1][1] + .05: merged[-1][1] = max(merged[-1][1], e)
        else: merged.append([s, e])
    off, mp = 0.0, []
    for s, e in merged: mp.append((s, e, off)); off += e - s
    def remap(t):
        for s, e, o in mp:
            if s - 1e-6 <= t <= e + 1e-6: return round(t - s + o, 3)
        raise ValueError(t)

    tmp = reel / "work/_slim"; tmp.mkdir(parents=True, exist_ok=True); (reel / "assets").mkdir(parents=True, exist_ok=True)
    if a.cube: shutil.copy(a.cube, tmp / "g.cube")     # relative name: a drive-letter colon breaks ffmpeg's filter parser
    vf = ["scale=in_range=tv:in_color_matrix=bt709:out_range=pc,format=gbrp16le"] if a.cube else []
    if a.cube: vf += ["lut3d=file=g.cube:interp=tetrahedral", "scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"]
    vf += ["scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920", "fps=30", "format=yuv420p"]
    listing = []
    for k, (s, e, o) in enumerate(mp):
        f = tmp / f"s{k:02d}.mp4"
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{s:.3f}", "-t", f"{e - s:.3f}", "-i", a.source, "-map", "0:v:0", "-vf", ",".join(vf), "-sws_dither", "ed",
            "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-g", "15", "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", "-color_range", "tv", "-an", f], cwd=tmp)
        listing.append(f"file '{f.as_posix()}'")
    (tmp / "list.txt").write_text("\n".join(listing))
    sh(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", tmp / "list.txt", "-c", "copy", reel / "assets/raw.mp4"])
    with wave.open(str(prep / "voice.wav")) as w: w.rewind(); allv = np.frombuffer(w.readframes(w.getnframes()), "<i2")
    out = np.concatenate([allv[int(s * sr): int(e * sr)] for s, e, _ in mp])
    with wave.open(str(reel / "assets/voice.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.astype("<i2").tobytes())
    shutil.rmtree(tmp, ignore_errors=True)

    # a word belongs to a kept stretch when it STARTS inside it (Whisper stretches a line's last word far past its sound)
    sw = []
    for w in words:
        for s, e, _ in mp:
            if s - 1e-3 <= w["start"] < e - .05:
                sw.append({"text": w["text"], "start": remap(w["start"]), "end": remap(min(w["end"], e))}); break
    (reel / "work").mkdir(exist_ok=True); json.dump(sw, open(reel / "work/words.json", "w", encoding="utf-8"), indent=1)
    T = {nm: ([[remap(r[0]), remap(r[1])] for r in rr] if len(rr) > 1 else [remap(rr[0][0]), remap(rr[0][1])]) for nm, rr in cut.items()}
    json.dump({"src": "assets/raw.mp4", "audio_src": "assets/voice.wav", "words": "work/words.json", "speed": 1.0, "takes": T, "variants": E["variants"]},
              open(reel / "work/takes.json", "w", encoding="utf-8"), indent=1)

    # ---- reel.json: hooks, keywords (per take occurrence), card (per variant occurrence)
    def take_tokens(nm): return [tok(words[i]["text"]) for ia, ib in takes[nm] for i in range(ia, ib + 1)]
    key_at = []
    for kx in E["keys"]:
        for nm, rs in takes.items():
            if any(ia <= kx["i"] <= ib for ia, ib in rs):
                seq = [i for ia, ib in rs for i in range(ia, ib + 1)]
                kth = sum(1 for i in seq[: seq.index(kx["i"]) + 1] if tok(words[i]["text"]) == kx["w"])
                key_at.append([nm, kx["w"], kth])
    variants = {}
    for v, names in E["variants"].items():
        seq = [(nm, t) for nm in names for t in take_tokens(nm)]
        def kth_in_variant(pos): return sum(1 for _, t in seq[: pos + 1] if t == seq[pos][1])
        h = (E.get("hooks") or {}).get(v)
        info = {}
        if h and h.get("word"):
            hw = tok(h["word"].split()[0])
            first = take_tokens(names[0])
            on = hw if hw in first else (first[0] if first else hw)
            second = next((i for i, (nm, _) in enumerate(seq) if nm != names[0]), None)
            until = (E.get("hook_until") or {}).get(v) or ([seq[second][1], kth_in_variant(second)] if second is not None else None)
            info["hook"] = {"lead": h.get("lead", []), "word": h["word"], "on": [on, 1], "until": until}
        c = E.get("card")
        if c and c.get("word"):
            pos = max((i for i, (_, t) in enumerate(seq) if t == c["from"]), default=None) if c.get("from") else None
            info["card"] = {"word": c["word"], "from": [c["from"], kth_in_variant(pos)] if pos is not None else None}
        variants[v] = info
    json.dump({"key_at": key_at, "show": {}, "variants": variants, "loop_lead_max": 1.0, "open": E.get("open") or {}, "caption_ink": E.get("caption_ink", "light"), "broll": E.get("broll") or [], "cards": E.get("cards") or [], "fx": E.get("fx") or {}}, open(reel / "work/reel.json", "w", encoding="utf-8"), indent=1)

    for src, dst in [(KIT / "build_edit.py", reel / "build.py"), (TEMPLATE / "make.sh", reel / "make.sh"), (KIT / "template_open.html", reel / "work/template.html"),
                     (ROOT / "production/reels/2026-12-10-start-here/package.json", reel / "package.json"), (ROOT / "production/reels/2026-12-10-start-here/hyperframes.json", reel / "hyperframes.json"),
                     (ROOT / "production/reels/2026-12-10-start-here/assets/lib/gsap.min.js", reel / "assets/lib/gsap.min.js"),
                     (ROOT / "production/reels/2026-12-10-start-here/assets/media/b_ring.mp4", reel / "assets/media/b_ring.mp4")]:
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.exists(): shutil.copy(src, dst)
    mb = (reel / "assets/raw.mp4").stat().st_size / 1e6
    print(f"{len(cut)} takes, {sum(e - s for s, e, _ in mp):.1f}s kept of {DUR:.0f}s; slim source {mb:.0f} MB -> {reel}")
    print("next: cd", reel, "&& python -P ../../editing/reel-kit/scripts/assemble.py work/takes.json")


if __name__ == "__main__":
    main()
