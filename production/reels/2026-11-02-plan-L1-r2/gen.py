"""Round 2 of plan-loma (winner 2026-11-02-plan-L1-D): writes work/takes.json, hook_<V>.json, broll_<V>.json and
work/hooks.json for the 5 re-cuts. Run once from this folder: python3 -P gen.py. One change per variant:
A trim-open (pauses out), B first-frame (fight clip from frame 0), C text-hook, D cut-the-dip (day cards out),
E shorter (hook + CTA only, ~6 s; the original is already 9.5 s so 'under 20 s' is a no-op, this is the real short cut)."""
import json

W = [w for w in json.load(open("work/words.json", encoding="utf-8")) if 37.4 <= w["start"] <= 47]
FULL = [[37.42, 43.64], [43.76, 46.86]]  # original take D (Friday. ... Comment: 0.12 s of pause either side kept)
ORIG = [[37.42, 46.86]]
CUT = {
    "A": [[37.42, 39.14], [39.36, 40.88], [41.06, 43.54], [43.76, 46.86]],
    "B": ORIG, "C": ORIG, "D": ORIG,
    "E": [[37.42, 40.98], [43.74, 46.86]],
}


def out_time(ranges, src_t):
    t = 0.0
    for a, b in ranges:
        if a - 0.001 <= src_t <= b:
            return t + src_t - a
        t += b - a
    raise ValueError(src_t)


def start_of(word, k=1):
    return [w for w in W if w["text"].strip(".,").upper() == word][k - 1]["start"]


takes = {f"d{v}": r for v, r in CUT.items()}
cfg = {"src": "assets/raw.mp4", "words": "work/words.json", "speed": 1.0, "takes": takes,
       "variants": {v: [f"d{v}"] for v in CUT}, "fix": {}}
json.dump(cfg, open("work/takes.json", "w"), indent=1)

TEXT = {"C": {"lead": ["Lomachenko's hands", "aren't the secret. His"], "word": "feet."}}
hooks = {}
for v, r in CUT.items():
    until = ("COMMENT", 1) if v == "E" else ("HERE'S", 1)
    t_until = out_time(r, start_of(*until))
    start = 0.0 if v == "B" else 0.4
    json.dump({"clip": "assets/media/hookcut_D.mp4", "start": start, "dur": round(t_until + 0.06 - start, 3)},
              open(f"work/hook_{v}.json", "w"))
    hooks[v] = {"lead": ["Most people drill punches.", "Lomachenko drilled his"], "word": "feet.", "on": ["FEET", 1], "until": list(until), **TEXT.get(v, {})}
    if v in ("D", "E"):
        broll = {}
    else:
        # original: day cards flash from 4.88 s (0.342 each), 1.14 s after HERE'S
        broll = {f"day{i + 1}": {"start": round(out_time(r, start_of("HERE'S")) + 1.14 + 0.342 * i, 3), "dur": 0.342} for i in range(5)}
    json.dump(broll, open(f"work/broll_{v}.json", "w"), indent=1)
json.dump(hooks, open("work/hooks.json", "w"), indent=1)
print({v: out_time(r, start_of("COMMENT")) for v, r in CUT.items()})
