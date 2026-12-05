"""Place the cutaways for J and K on the spoken words: python -P work/make_broll_json.py  (writes work/broll_<V>.json)

Rule for this reel (from the retention curve of loma-3open H): no talking head before the first payoff. His voice
runs over Lomachenko footage; his face first shows on the ask. Clip files: work/precut.sh.
"""
import json

LEN = {"lost": 3.6, "hD": 3.4, "pivotlong": 5.9, "side2": 3.6, "setlong": 7.0, "hC": 3.4}


def load(V):
    edl = json.load(open(f"work/edl_{V}.json", encoding="utf-8"))
    seg = {s["name"]: s for s in edl["segments"]}
    idx = {s["i"]: s["name"] for s in edl["segments"]}

    def word(w, k=1, name=None):
        return [x for x in edl["words"] if x["w"] == w and (name is None or idx[x["seg"]] == name)][k - 1]["s"]
    return seg, word


def put(out, name, start, end):
    dur = round(min(LEN[name], end - start), 3)
    assert dur > 0.8, (name, start, end)
    out[name] = {"start": round(start, 3), "dur": dur}
    return start + dur


for V in "JKM":
    seg, word = load(V)
    out = {}
    if V == "J":
        # "Why do good boxers look completely lost" over the winner's frame 0, "against Lomachenko?" over the opponent
        # turning to find him, and the pivot shot starts on "Watch his front foot" and runs through the explanation
        watch = word("WATCH") - 0.12
        t = put(out, "lost", 0.0, word("AGAINST") + 0.05)
        put(out, "hD", t, watch)
        t = put(out, "pivotlong", watch, seg["pivot"]["end"])
        put(out, "side2", t, seg["pivot"]["end"] - 0.15)
        put(out, "setlong", word("HE", 1, "setup") - 0.12, seg["setup"]["end"] - 0.1)
    elif V == "M":
        # frame 0 is the pivot itself (overhead, Loma vs Nakatani), held through the hook; then the same explanation
        t = put(out, "pivotlong", 0.0, seg["hookJ"]["end"])
        t = put(out, "hD", seg["pivot"]["start"], word("NOW") - 0.1)
        t = put(out, "lost", t, word("WHILE") - 0.1)
        put(out, "side2", t, seg["pivot"]["end"] - 0.15)
    else:
        t = put(out, "hC", 0.0, word("AGAINST") + 0.05)
        put(out, "lost", t, seg["hookK"]["end"])   # "against Lomachenko. Here's what he did to them." over Loma working a man in the corner
        put(out, "setlong", seg["setupk"]["start"], seg["setupk"]["end"] - 0.1)
        t = put(out, "pivotlong", seg["pivot"]["start"] + 0.05, seg["pivot"]["end"])
        put(out, "side2", t, seg["pivot"]["end"] - 0.15)
    spans = sorted((c["start"], c["start"] + c["dur"], n) for n, c in out.items())
    for (a0, a1, an), (b0, b1, bn) in zip(spans, spans[1:]):
        assert a1 <= b0 + 1e-6, f"{V}: {an} overlaps {bn}"
    json.dump(out, open(f"work/broll_{V}.json", "w", encoding="utf-8"), indent=1)
    print(V, [(n, round(a, 2), round(b - a, 2)) for a, b, n in spans])
