"""Cutaways for the round-2 variants A-E: python3 -I work/make_broll_json.py  (writes work/broll_<V>.json)
Body clips pinned to SOURCE seconds of the raw take (the words they show); the cold open (the hook line over footage) is H's."""
import json

T = json.load(open("work/takes.json"))
BODY = {  # name: (source second, seconds shown)
    "side1": (102.10, 3.0), "side2": (105.10, 3.6), "inout": (110.25, 6.9), "pivot": (163.50, 3.3),
}
BODY_V = {
    "A": {"side1": (102.10, 3.0), "side2": (105.10, 3.6), "inout": (110.25, 2.0), "pivot": (163.50, 3.3)},   # point 2 ends at 112.3
    "B": {"side1": (102.10, 2.6), "side2": (105.10, 2.8), "feet": (110.30, 1.9), "inout": (112.6, 3.0), "pivot": (163.50, 3.3)},
    "C": {"side1": (102.10, 3.0), "side2": (105.10, 3.6)},
}


def src_to_out(edl, src):
    for seg in edl["segments"]:
        rng = T["takes"][seg["name"]]
        rngs = rng if isinstance(rng[0], list) else [rng]
        t = seg["start"]
        for a, b in rngs:
            if a <= src < b:
                return t + (src - a)
            t += b - a
    return None


def word(edl, w, k=1):
    return [x for x in edl["words"] if x["w"] == w][k - 1]["s"]


for V in "ABCDE":
    edl = json.load(open(f"work/edl_{V}.json"))
    out = {}
    lost_dur = round(min(3.6, word(edl, "AGAINST") + 0.05), 3)
    if V == "D":   # payoff first: the pivot (what he does to them) over the first 2 s, then the hook's own footage
        out["payoff"] = {"start": 0.0, "dur": 2.0}
        out["lost"] = {"start": 2.0, "dur": round(lost_dur - 2.0, 3)}
    else:
        out["lost"] = {"start": 0.0, "dur": lost_dur}
    for name, (src, dur) in BODY_V.get(V, BODY).items():
        t = src_to_out(edl, src)
        assert t is not None, (V, name)
        out[name] = {"start": round(t, 3), "dur": dur}
    spans = sorted((c["start"], c["start"] + c["dur"], n) for n, c in out.items())
    for (a0, a1, an), (b0, b1, bn) in zip(spans, spans[1:]):
        assert a1 <= b0 + 1e-6, f"{V}: {an} ({a1}) overlaps {bn} ({b0})"
    json.dump(out, open(f"work/broll_{V}.json", "w"), indent=1)
    print(V, f"{edl['duration']:.1f}s", {n: (c["start"], c["dur"]) for n, c in out.items()})
