"""Editorial talking-head reel (the look since 2026-10-20): python -P build.py A

Copy production/reels/_TEMPLATE/editorial/ (build.py, make.sh, work/template.html) into the new reel, fill REEL
below from the transcript, then `bash make.sh A` (assemble -> cut-out -> build -> render -> glitch check).
Kit + rules: production/editing/reel-kit/editorial/README.md. Worked example: 2026-10-20-freeze-editorial/.

Words are the UPPERCASE tokens in work/edl_<V>.json. ("WORD", k) = the k-th time that word is said.
"""
import json
import os
import re
import shutil
import sys

sys.path.insert(0, "../../editing/reel-kit/editorial")
sys.path.insert(0, "../../../tools/planreel")
import cutout  # noqa: E402
import plan  # noqa: E402

# ---------------------------------------------------------------- fill this in per reel
REEL = {
    # Both variants open "cold": Lomachenko footage from frame 0, his voice over it, the whole hook line on screen
    # (no word behind his head: he isn't visible). His face first shows on the ask (retention curve of loma-3open H:
    # a fifth of the viewers left when the fight footage cut to his face at 4-6 s).
    "hooks": {
        "J": {"lead": ["Why do good boxers look", "completely"], "word": "lost?", "on": ("LOST", 1), "until": ("WATCH", 1), "cold": True},
        "M": {"lead": ["Why do good boxers look", "completely"], "word": "lost?", "on": ("LOST", 1), "until": ("WATCH", 1), "cold": True},
        "K": {"lead": ["Four opponents in a row"], "word": "quit.", "on": ("QUIT", 1), "until": ("HERE'S", 1), "cold": True},
    },
    "keys": ["FOOT", "PIVOTS", "TURN", "PLAN", "SIDES", "MOVING", "STUCK", "STEP", "QUESTION", "HAPPENS"],
    "fx": {},
    # (first word, card ends before this word, KEYWORD); a 3rd item in a ref = the segment it is in
    "cards": {
        "J": [(("FIVE", 1, "ask"), ("HERE'S", 1, "setup"), "PLAN"),
              (("DRILL", 1, "takeaway"), ("COMMENT", 1, "reminder"), "STEP")],
        "K": [(("FIVE", 1, "ask"), ("HE", 1, "pivot"), "PLAN")],
        "M": [(("FIVE", 1, "ask"), ("FOUR", 1, "closeJ"), "PLAN")],
    },
    # the top pill is the series tag during the hook, then the one ask from the first payoff to the end
    # (Matteo 2026-12-05: the ask earlier and stronger; the word PLAN is what triggers the auto-DM)
    "cta_at": {"J": ("HE", 1, "pivot"), "K": ("HE", 1, "setupk"), "M": ("HE", 1, "pivot")},
    "cta": "COMMENT PLAN + YOUR FIGHTER",
    "slam": ["PLAN"],
    "bed": "../../listicles/music/epic-bold-drums-alex-morgan.mp3",   # same bed as the other breakdowns
}
# ----------------------------------------------------------------

V = sys.argv[1] if len(sys.argv) > 1 else "A"
d = json.load(open(f"work/edl_{V}.json", encoding="utf-8"))
WORDS = d["words"]
FG = f"assets/media/fg_{V}_full.webm"


SEGNAME = {s["i"]: s["name"] for s in d["segments"]}


def W(ref):
    word, k, *seg = ref
    return [w for w in WORDS if w["w"] == word and (not seg or SEGNAME[w["seg"]] == seg[0])][k - 1]["s"]


hook = REEL["hooks"][V]
cold = hook.get("cold", False)
title_end = W(hook["until"]) - 0.06
swap = W(hook["on"]) - 0.02
cards = [(W(a) - 0.06, W(b) - (0.12 if i == len(REEL["cards"][V]) - 1 else 0.08), kw) for i, (a, b, kw) in enumerate(REEL["cards"][V])]
head = lambda t: cutout.head_top(FG, t) or 660  # noqa: E731
# hook word: sized to fit, placed so his head hides ~40% of it until it flies forward
hook_size = min(360, int(780 / (0.45 * len(hook["word"]))))  # fits the frame after the 1.26x fly-forward  # "head." is ~790 px wide at 360 px
behind_top = min(head(t) for t in (0.0, swap / 2, swap)) - int(127 * hook_size / 360)

# cutaways: make_broll.py-style work/broll.json ({name: {start, dur}}, files assets/media/b_<name>.mp4), if the reel has any
broll = json.load(open(f"work/broll_{V}.json", encoding="utf-8")) if os.path.exists(f"work/broll_{V}.json") else {}
import daycards  # noqa: E402
_pl = json.load(open("work/plan.json", encoding="utf-8"))
_win = [(c["start"], c["dur"]) for n, c in sorted(broll.items()) if n.startswith("day")]
DC_HTML, DC_JS = daycards.cards(_pl, _pl["keyword"], _win)
_cardspans = [(a, a + d) for a, d in _win]
broll = {n: c for n, c in broll.items() if not n.startswith("day")}
broll_html, broll_spans = plan.broll_html(broll)
broll_html = broll_html.replace("assets/media/b_", "assets/broll/b_")  # submit.py skips assets/media/b_*.mp4
ed = plan.build(d, keys=set(REEL["keys"]), cards=cards, slam=set(REEL["slam"]), fx=REEL["fx"],
                hide=[(0, title_end)] + _cardspans, title_end=title_end, back_top=lambda t: head(t) - 235, broll=broll_spans,
                **({"bed": "assets/media/bed" + os.path.splitext(REEL["bed"])[1]} if REEL.get("bed") else {}))
css, js = plan.install(".", bed_seconds=None if REEL.get("bed") else d["duration"] + 1)
if REEL.get("bed"):
    os.makedirs("assets/media", exist_ok=True)
    shutil.copy(REEL["bed"], "assets/media/bed" + os.path.splitext(REEL["bed"])[1])

fill = {"ED_CSS": css, "ED_JS": js, "ED_HTML_CAPS": ed["caps"], "ED_HTML_CAPS_BACK": ed["caps_back"],
        "ED_HTML_CARDS": ed["cards"], "ED_AUDIO": ed["audio"], "ED_PLAN": ed["plan"], "ED_BROLL": broll_html,
        "AROLL": f"assets/media/aroll_{V}.mp4", "FG": FG, "DUR": f"{d['duration']:.3f}",
        "HOOK_LEAD": "".join(f'<span class="lead">{x}</span>' for x in hook["lead"])
                     + (f'<span class="word">{hook["word"]}</span>' if cold else ""),
        "HOOK_WORD": "" if cold else hook["word"],
        "CTA_TEXT": REEL["cta"], "CTA_START": f"{W(REEL['cta_at'][V]) - 0.1:.3f}",
        "CTA_DUR": f"{d['duration'] - W(REEL['cta_at'][V]) + 0.1:.3f}",
        "HOOK_SIZE": str(hook_size), "BEHIND_TOP": str(behind_top), "TITLE_END": f"{title_end:.3f}",
        "HEAD_SWAP": f"{swap:.3f}", "FRONT_DUR": f"{title_end - swap:.3f}", "HEAD_SFX": f"{swap - 0.09:.3f}",
        "CAP_TOP": "330", "BACK_TOP": "0", "DAYCARDS_HTML": DC_HTML, "DAYCARDS_JS": DC_JS}
src = open("work/template.html", encoding="utf-8").read()
open("index.html", "w", encoding="utf-8").write(re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)], src))
print(f"{V} ({'cold open' if cold else 'face open'}): index.html built, {d['duration']:.1f}s, {len(json.loads(ed['plan'])['phrases'])} phrases, {len(cards)} cards")
