"""Round 2 of loma-3open (winner H, question opening): five one-change re-cuts. python3 -P work/make_r2.py
Writes work/takes.json (variants A-E); then assemble.py, then make_broll_json.py writes work/broll_<V>.json."""
import json

words = json.load(open("work/words.json"))
BASE = {
    "hookH": [52.45, 57.6], "one": [100.55, 109.3], "two": [109.65, 118.4], "third": [119.25, 122.3],
    "pivot": [162.15, 175.3],
    "cta": [[183.4, 183.92], [184.48, 185.95], [187.72, 190.9]],
}
ORDER = ["hookH", "one", "two", "third", "pivot", "cta"]
HOOK_E_START = 52.56  # "Why" onsets at ~52.6 s (50 ms RMS): the old take opened 0.15 s early on room tone


def tight(a, b, min_gap=0.35, tail=0.13, lead=0.09):
    """one range -> several, the pauses between clauses cut out (keeps 0.15 s tail + 0.12 s lead, never trims on a word end)"""
    ws = [w for w in words if w["end"] > a and w["start"] < b]
    a, b = max(a, round(ws[0]["start"] - 0.1, 3)), min(b, round(ws[-1]["end"] + 0.15, 3))
    out, cur = [], a
    for p, n in zip(ws, ws[1:]):
        if n["start"] - p["end"] >= min_gap:
            out.append([round(cur, 3), round(p["end"] + tail, 3)])
            cur = round(n["start"] - lead, 3)
    out.append([round(cur, 3), b])
    return out if len(out) > 1 else [a, b]


takes = dict(BASE)
takes["twoA"] = [109.65, 112.3]                       # A: "Two, his feet never stop." and out, the "tiny steps ..." elaboration is the dip
for k in ("one", "two", "third", "pivot"):
    takes[k + "B"] = tight(*BASE[k])                  # B: pauses out
if HOOK_E_START:
    takes["hookE"] = [HOOK_E_START, 57.45]
V = {
    "A": ["hookH", "one", "twoA", "third", "pivot", "cta"],
    "B": ["hookH", "oneB", "twoB", "thirdB", "pivotB", "cta"],
    "C": ["hookH", "one", "cta"],
    "D": list(ORDER),
    "E": ["hookE" if HOOK_E_START else "hookH", "one", "two", "third", "pivot", "cta"],
}
cfg = {"src": "../../../media/loma-breakdown-src/raw.mp4", "words": "work/words.json", "speed": 1.0, "takes": takes, "variants": V,
       "why": {"A": "cut-the-dip: avg watch 15.9 s = 'tiny steps in and out all the time...'; point 2 stops at 'his feet never stop'",
               "B": "faster: pauses >= 0.35 s out of the body (0.15 s tail, 0.12 s lead kept), b-roll every 2-3 s",
               "C": "shorter: hook, point one, ask = ~19 s",
               "D": "payoff-first: first 2 s show the pivot (the payoff) before the hook's own footage",
               "E": "trim-open: first strong word"},
       "fix": {}}
json.dump(cfg, open("work/takes.json", "w"), indent=1)
print({k: v for k, v in takes.items() if k.endswith("B")})
