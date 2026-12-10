"""Rough cut of the picked takes from the preview (proxy.mp4): what Claude chose, to approve before any edit/render."""
import json, wave, subprocess, numpy as np
W = json.load(open("words.json"))
w = wave.open("voice.wav"); sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768
hop = int(sr * .01); n = len(x) // hop; env = np.sqrt((x[: n * hop].reshape(n, hop) ** 2).mean(1)); DUR = len(x) / sr

def lowest(lo, hi, near):
    ia, ib = max(0, int(lo / .01)), min(n - 1, int(max(lo, hi) / .01)); seg = env[ia: ib + 1]
    c = [i for i in range(ia, ib + 1) if env[i] <= seg.min() * 1.25 + 1e-4]
    return round(min(c, key=lambda i: abs(i * .01 - near)) * .01, 2)

def words_in(a, b): return [q for q in W if a - .05 <= q["start"] and q["end"] <= b + .2]
def cut(a, b, tail=.3):
    ws = words_in(a, b); s0, e0 = ws[0]["start"], ws[-1]["end"]
    prev = max([q["end"] for q in W if q["end"] <= s0 - .01] or [0]); nxt = min([q["start"] for q in W if q["start"] >= e0 + .01] or [DUR])
    s = lowest(max(prev + .02, s0 - .16), s0 - .03, s0 - .09); e = lowest(e0 + .03, min(e0 + tail, nxt - .03), e0 + .6 * tail)
    return s, e, " ".join(q["text"].strip() for q in ws)

T = {  # name: (word range start, end, tail)
 "hookA": (43.3, 48.6, .35), "hookB": (35.1, 40.0, .35), "claim": (67.7, 69.7, .4), "age12": (88.5, 91.4, .3),
 "friend": (101.1, 104.6, .25), "fightme": (109.9, 112.1, .4), "tackle": (131.4, 137.2, .3), "chain": (163.0, 170.9, .45),
 "striking": (196.4, 199.5, .35), "distance": (203.6, 207.6, .35), "same": (237.6, 241.9, .15), "love": (252.6, 255.6, .5), "cta": (268.3, 272.5, .2)}
C = {k: cut(*v[:2], tail=v[2]) for k, v in T.items()}
body = ["age12", "friend", "fightme", "tackle", "chain", "striking", "distance", "same", "love", "cta"]
V = {"A": ["hookA", "claim"] + body + ["leadA"], "B": ["hookB", "claim"] + body + ["leadB"], "C": ["claim"] + body}
# loop lead-ins: the words before the hook proper ("Here's why" / "So,"), one shared cut point with the hook
def lead(name, nwords):
    ws = words_in(*T[name][:2]); a_end, b_start = ws[nwords - 1]["end"], ws[nwords]["start"]
    p = lowest(a_end - .08, b_start + .05, (a_end + b_start) / 2); return p
pA, pB = lead("hookA", 2), lead("hookB", 1)
C["leadA"] = (C["hookA"][0], pA, "Here's why"); C["hookA"] = (pA, C["hookA"][1], C["hookA"][2])
C["leadB"] = (C["hookB"][0], pB, "So,"); C["hookB"] = (pB, C["hookB"][1], C["hookB"][2])
json.dump({k: list(v) for k, v in C.items()}, open("picks.json", "w"), indent=1)
for v, names in V.items():
    fc, t, labels = [], 0.0, []
    for i, nm in enumerate(names):
        s, e, txt = C[nm]; d = e - s
        fc.append(f"[0:v]trim={s}:{e},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-.015:.3f}:d=0.015[a{i}];")
        labels.append((t, t + d, nm)); t += d
    fc.append("".join(f"[v{i}][a{i}]" for i in range(len(names))) + f"concat=n={len(names)}:v=1:a=1[vc][ac];")
    dt = ",".join(f"drawtext=fontfile=f.ttf:text='{i + 1}  {nm}':x=16:y=16:fontsize=34:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8:enable='between(t,{a:.3f},{b:.3f})'" for i, (a, b, nm) in enumerate(labels))
    fc.append(f"[vc]{dt}[vo]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "proxy.mp4", "-filter_complex", "".join(fc), "-map", "[vo]", "-map", "[ac]", "-c:v", "libx264", "-crf", "27", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", f"rough_{v}.mp4"], check=True)
    print(f"{v}: {t:.1f}s  " + " | ".join(f"{nm} {C[nm][0]:.1f}" for nm in names))
