"""Editorial talking-head reel built from a cockpit-editor cut: python -P build.py A

tools/editor/apply_edit.py copies this to <reel>/build.py and writes work/reel.json next to work/edl_<V>.json (assemble.py).
reel.json:  key_at  [[take, TOKEN, k-th time in that take]]  keywords exactly where Matteo picked them
            show    {TOKEN: displayed text}
            variants.<V>.hook  {lead:[..], word, on:[TOKEN,k], until:[TOKEN,k]}   on-screen hook + when it flies forward / clears
            variants.<V>.card  {word, from:[TOKEN,k]}                              white card on the CTA
            broll   [{name, at:[TOKEN,k], dur, lead}]   optional cutaways, clips at assets/media/b_<name>.mp4 (<= 1.1 s, shows the line)
Worked example of the same logic hard-coded: production/reels/2026-12-10-start-here/build.py.
"""
import json
import os
import re
import sys

sys.path.insert(0, "../../editing/reel-kit/editorial")
import cutout  # noqa: E402
import plan  # noqa: E402

V = sys.argv[1] if len(sys.argv) > 1 else "A"
REEL = json.load(open("work/reel.json", encoding="utf-8"))
VI = REEL["variants"].get(V, {})
d = json.load(open(f"work/edl_{V}.json", encoding="utf-8"))
FG = f"assets/media/fg_{V}_full.webm"
SEG = {i: x["name"] for i, x in enumerate(d["segments"])}
segspan = {i: (x["start"], x["end"]) for i, x in enumerate(d["segments"])}

# Whisper leaks a sliver of the neighbouring word into a cut: drop words that only just touch their segment
d["words"] = [w for w in d["words"] if w["e"] - segspan[w["seg"]][0] > 0.09 and segspan[w["seg"]][1] - w["s"] > 0.06]
WORDS = d["words"]
for w in WORDS:
    w["o"] = w["w"]


def W(ref):
    word, k = ref
    return [w for w in WORDS if w["o"] == word][k - 1]["s"]


KEYS = REEL["key_at"]
KEYSET = {k[1] for k in KEYS}
seen = {}
for w in WORDS:
    if w["o"] in KEYSET:
        k = seen[(w["seg"], w["o"])] = seen.get((w["seg"], w["o"]), 0) + 1
        if [SEG[w["seg"]], w["o"], k] not in KEYS:
            w["w"] = w["o"] + "~"
SHOW = {**{x + "~": x for x in KEYSET}, **REEL.get("show", {})}

hook = VI.get("hook") or {"lead": [], "word": "", "on": None, "until": None}
title_end = (W(tuple(hook["until"])) - 0.06) if hook.get("until") else 0.0
swap = (W(tuple(hook["on"])) - 0.02) if hook.get("on") and hook["word"] else 0.0
cards = []
if VI.get("card") and VI["card"].get("from"):
    last = d["segments"][-1]       # a short last take is the loop lead-in: the card ends before it
    lead_s = last["start"] if last["end"] - last["start"] < REEL.get("loop_lead_max", 1.0) and len(d["segments"]) > 1 else d["duration"]
    cards = [(W(tuple(VI["card"]["from"])) - 0.06, lead_s - 0.05, VI["card"]["word"])]
head = lambda t: cutout.head_top(FG, t) or 660  # noqa: E731
word = hook["word"]
hook_size = min(360, int(825 / ((0.62 if word.isupper() else 0.45) * max(1, len(word)))))  # capitals are wider; 825 px so the 1.26x punch stays in frame
behind_top = min(head(t) for t in (0.0, swap / 2, swap)) - int(127 * hook_size / 360)

broll = {}
for b in REEL.get("broll", []):
    broll[b["name"]] = {"start": round(W(tuple(b["at"])) - b.get("lead", 0.12), 3), "dur": b.get("dur", 1.0)}
broll_html, broll_spans = plan.broll_html(broll)
ed = plan.build(d, keys=KEYSET, cards=cards, slam=set(), fx={}, fix=SHOW,
                hide=[(0, title_end)] if title_end else [], title_end=title_end, back_top=lambda t: head(t) - 235, broll=broll_spans)
css, js = plan.install(".", bed_seconds=d["duration"] + 1)

# light wall: white captions disappear on it, so captions are ink with a soft light halo (white again over b-roll)
if REEL.get("caption_ink", "light") == "dark":
    css += """
.ed-ph .ed-lead, .ed-ph .ed-tail { color: #0B0B0D; text-shadow: 0 0 16px rgba(255,255,255,.7), 0 0 3px rgba(255,255,255,.6); }
.ed-ph.ed-onbr .ed-lead, .ed-ph.ed-onbr .ed-tail { color: #fff; text-shadow: 0 2px 14px rgba(0,0,0,.6); }
"""

fill = {"ED_CSS": css, "ED_JS": js, "ED_HTML_CAPS": ed["caps"], "ED_HTML_CAPS_BACK": ed["caps_back"],
        "ED_HTML_CARDS": ed["cards"], "ED_AUDIO": ed["audio"], "ED_PLAN": ed["plan"], "ED_BROLL": broll_html,
        "AROLL": f"assets/media/aroll_{V}.mp4", "FG": FG, "DUR": f"{d['duration']:.3f}",
        "HOOK_LEAD": "".join(f'<span class="lead">{x}</span>' for x in hook["lead"]), "HOOK_WORD": word,
        "HOOK_SIZE": str(hook_size), "BEHIND_TOP": str(behind_top), "TITLE_END": f"{title_end:.3f}",
        "HEAD_SWAP": f"{swap:.3f}", "FRONT_DUR": f"{max(0.1, title_end - swap):.3f}", "HEAD_SFX": f"{max(0, swap - 0.09):.3f}",
        "CAP_TOP": "330", "BACK_TOP": "0"}
src = open("work/template.html", encoding="utf-8").read()
open("index.html", "w", encoding="utf-8").write(re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)], src))
print(f"{V}: index.html built, {d['duration']:.1f}s, {len(json.loads(ed['plan'])['phrases'])} phrases, {len(cards)} cards")
