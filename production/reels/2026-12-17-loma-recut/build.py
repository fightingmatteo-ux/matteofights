"""Lomachenko breakdown, recut:  .venv/bin/python -P build.py [R|C|N|D]

R is the cut Matteo OK'd (2026-12-17). C, N and D are the same take, hook and words in three other edit styles, to test
retention (Matteo 2026-12-17: "different editing styles to test", picked from four offered):
  C  big captions: two or three words at a time, bold, the spoken word lit red; nothing behind his head, no serif lines
  N  footage never stops: no black pages; "why?" and the comment ask sit on fight footage
  D  drawings from frame 0: a red ring on Lomachenko's front shoe and a label on the very first frame of the hook
All four use R's a-roll, cut-out and tracking (assets/media/*_R*, work/edl_R.json, work/track_R.json).

A recut of 2026-11-20-loma-3open H from the same raw take. What changed and why: REEL.md. This file IS the edit, in
story order. Kit: production/editing/reel-kit/layered/README.md.
Hard checks run at the end and stop the build:
  1. his face is never on screen outside the on-lens map (work/gaze_raw.json, tools/editor/gaze.py);
  2. every second of the reel is covered by a caption;
  3. every cutaway is SDR (bt709).
"""
import json
import re
import sys

sys.path.insert(0, "../../editing/reel-kit/layered")
import layered  # noqa: E402
from layered import INK, PAPER, RED, WHITE  # noqa: E402

V = sys.argv[1] if len(sys.argv) > 1 else "R"
assert V in ("R", "C", "N", "D"), V
MV = "R"                                                          # the media every style is built on
HOOK = "hook"
d = json.load(open(f"work/edl_{MV}.json", encoding="utf-8"))
trk = json.load(open(f"work/track_{MV}.json", encoding="utf-8"))
takes = json.load(open("work/takes.json", encoding="utf-8"))["takes"]
board = json.load(open("work/board.json", encoding="utf-8"))
gaze = json.load(open("work/gaze_raw.json", encoding="utf-8"))
WORDS, DUR = d["words"], d["duration"]
span = {x["name"]: (x["start"], x["end"]) for x in d["segments"]}


H1 = span[HOOK][1]


def W(token, k=1):
    """Time of the k-th `token` in the BODY (after the opening), so the same lookups hold under every opening."""
    return [w for w in WORDS if w["w"] == token and w["s"] >= H1 - 1e-3][k - 1]["s"]


def WH(token, k=1):
    """Time of the k-th `token` inside the opening."""
    return [w for w in WORDS if w["w"] == token and w["s"] < H1 - 1e-3][k - 1]["s"]


def ranges(name):
    r = takes[name]
    return r if isinstance(r[0], list) else [r]


def src(t):
    """Second of the raw take that is on screen at reel time t (a take may be several ranges with the pauses cut out)."""
    for sg in d["segments"]:
        if sg["start"] <= t < sg["end"] + 1e-6:
            u = t - sg["start"]
            for a, b in ranges(sg["name"]):
                if u <= b - a + 1e-6: return a + u
                u -= b - a


def out(name, s):
    """Reel time of second s of the raw take, inside take `name`."""
    u = 0.0
    for a, b in ranges(name):
        if a - 1e-6 <= s <= b + 1e-6: return round(span[name][0] + u + (s - a), 3)
        u += b - a


L = layered.Reel(d, trk, V)
SH = "0 3px 10px rgba(0,0,0,.85), 0 0 34px rgba(0,0,0,.6)"       # type over footage
SHF = "0 2px 18px rgba(0,0,0,.6)"                                # type over his dark room
serif = lambda px, **k: {"font": "serif", "px": px, **k}  # noqa: E731
mono = lambda px, **k: {"font": "mono", "px": px, **k}  # noqa: E731
CUES = []                                                         # real sounds from content-bank/sfx, mixed by layered/mix.py
cue = lambda name, t, db, **k: CUES.append({"sound": name, "t": round(t, 3), "db": db, **k})  # noqa: E731


def cap(lines, t0, t1, y=258, px=84, **k):
    """A caption over footage. It sits outside the camera (layer "over"), so the slow push never slides it up under the
    tags; y is its TOP edge, so a big word arriving on line two never moves line one."""
    kw = dict(layer="over", anchor="frame", x=540, y=y, px=px, weight=700, color=WHITE, lh=0.98, ls="-0.035em", shadow=SH, valign="top")
    kw.update(k)
    return L.text(lines, t0, t1, **kw)


def chip(text, x, y, t0, t1, px=30, layer="top", color=WHITE, bg="rgba(11,11,13,.82)", at=None, fx="type"):
    """A small mono label on an ink chip (labels on the footage, tags)."""
    return L.text([[(text, at if at is not None else t0, {"fx": fx})]], t0, t1, layer=layer, anchor="frame", x=x, y=y, px=px, font="mono", color=color,
                  weight=600, out="cut", cls="chip", ls="0.06em")


# ---- style C: R's spoken-word type (captions, the lines over his head, the big words behind it, the strike-throughs) is left
# out and replaced by big captions generated from the words at the end. Pages, labels on the footage, tags and the end card stay.
BIG = V == "C"
SKIP_IDS = ("x-back", "x-punch", "days")
if BIG:
    _text, _raw, _set, _tween = L.text, L.raw, L.set, L.tween
    L.text = lambda lines, t0, t1, **k: None if k.get("anchor", "hair") == "hair" else _text(lines, t0, t1, **k)
    L.raw = lambda html, **k: None if any(f'id="{i}"' in html for i in SKIP_IDS) else _raw(html, **k)
    L.set = lambda sel, *a, **k: None if any(sel == f"#{i}" for i in SKIP_IDS) else _set(sel, *a, **k)
    L.tween = lambda sel, *a, **k: None if any(sel == f"#{i}" for i in SKIP_IDS) else _tween(sel, *a, **k)
    _cap = cap
    cap = lambda *a, **k: None  # noqa: E731

L.world(0, "dark")    # his room falls away behind him on every face shot; cutaways and pages cover it otherwise

# ================================================================== 0.0  HOOK  "Why do good boxers look completely lost against Lomachenko?"
# All of it over Lomachenko (H cut to his face at 3.3 s and lost a fifth of the audience in the next 2 s).
# Frame 0 = H's winning frame: the overhead shot, the question on it.
h0, h1 = span[HOOK]
t_when = W("WHEN")
t_vs_end = round(t_when - 0.52, 3)
has_stools = "stools" in span
p0, p1 = span["pivot"]
p_in = round(p0 + 0.08, 3)                                        # the first two frames of the pivot take still have his eyes down: footage or the page covers them
# a floor under the type wherever footage is bright or busy up top (round 1: red serif on the red rope and the crowd was the weakest read in the reel)
L.raw('<div id="scrim" style="position:absolute;left:0;top:0;width:1080px;height:860px;background:linear-gradient(180deg,rgba(11,11,13,.78),rgba(11,11,13,.56) 52%,rgba(11,11,13,0));visibility:hidden"></div>', layer="top")
HOOK_SOUND = []
if True:
    # Frame 0 = H's winning frame: the overhead shot, the question on it.
    t_ag = WH("AGAINST")
    SCRIM_ON = 0.0
    L.cutaway("lost", 0.0, round(t_ag + 0.03, 3))
    L.cutaway("vs", round(t_ag + 0.03, 3), round(t_vs_end - (t_ag + 0.03), 3))      # runs on under "he never steps straight back": one shot, held
    cap([[("Why do good boxers look", 0, {"fx": "none"})], [("lost?", 0, serif(330, color=RED, fx="none", dy=-18))]], 0, t_ag + 0.03, y=300, px=70, out="cut")
    if not BIG:
        L.tween("#" + L.P["items"][-1]["words"][1]["id"], {"scale": 1}, {"scale": 1.08}, WH("LOST") - 0.04, 0.1, "power2.out")
        L.tween("#" + L.P["items"][-1]["words"][1]["id"], {"scale": 1.08}, {"scale": 1}, WH("LOST") + 0.06, 0.3, "power2.out")
    cap([[("against", t_ag, {"fx": "none"})], [("LOMACHENKO", WH("LOMACHENKO"), {"px": 118, "weight": 800, "fx": "slam"})]], t_ag + 0.03, h1 - 0.02, y=300, px=84, lh=0.92, ls="-0.05em")
    L.punch(WH("LOMACHENKO"), 0.03)
    cue("drop_01", 0.06, -20, lead_max=0.05); cue("click_01", t_ag + 0.03, -16); cue("hit_02", WH("LOMACHENKO"), -13)      # the drop is barely there: it sits under his first word and is what the loop lands on
    KEYS0 = [("lost?", WH("LOST")), ("LOMACHENKO", WH("LOMACHENKO"))]
if V == "D":
    # ---- drawings from frame 0: a red ring on his front shoe and a label, up on the first frame. The ring follows the shoe as
    # tracked in this very shot (work/track_hook_shoe.py, checked on work/hook_shoe.jpg) and leaves as soon as Pedraza's leg
    # hides it (0.77 s): after that the tracker would sit on his shorts, which are the same neon green.
    hs = json.load(open("work/hook_shoe.json", encoding="utf-8"))
    run = []
    for f in hs["frames"]:
        if not f["seen"]: break
        run.append(f)
    H_OUT = round(run[-1]["t"] + 1 / 30, 3)
    L.raw('<svg id="hk" width="1080" height="1920" style="position:absolute;left:0;top:0;overflow:visible;filter:drop-shadow(0 3px 6px rgba(0,0,0,.55))">'
          f'<ellipse id="hk-ring" cx="{run[0]["shoe"][0]}" cy="{run[0]["shoe"][1] - 8}" rx="80" ry="47" fill="{RED}" fill-opacity="0.14" stroke="{RED}" stroke-width="7"/></svg>', layer="top")
    prev = None
    for f in run:
        if f["shoe"] != prev:
            L.set("#hk-ring", {"attr": {"cx": f["shoe"][0], "cy": f["shoe"][1] - 8}}, f["t"]); prev = f["shoe"]
    L.tween("#hk", {"opacity": 1}, {"opacity": 0}, H_OUT, 0.1, "power1.in")
    sx, sy = run[0]["shoe"]
    L.raw(f'<div id="hk-lead" class="ly-line" style="left:{sx - 2}px;top:{sy - 128}px;width:4px;height:72px;background:{WHITE}"></div>', layer="top")
    L.tween("#hk-lead", {"opacity": 1}, {"opacity": 0}, H_OUT, 0.1, "power1.in")
    chip("WATCH HIS FRONT FOOT", sx, sy - 165, 0, H_OUT + 0.15, px=34, fx="none")
    cue("click_01", H_OUT, -18)

# ================================================================== 5.15  "(One,) he never steps straight back. When you punch, he steps to the side, so after
#                                                                            his combo, he's standing where your punches won't catch him."
s0, s1 = span["side"]
t_so = W("SO")
t_face1 = out("stools", 171.79) if has_stools else p_in           # "guys in a row...": on the lens from 171.78 (frame by frame); without the stools line the footage runs to the pivot
t_s2 = round(t_vs_end + 2.73, 3)
L.cutaway("side1", t_vs_end, round(t_s2 - t_vs_end, 3))           # he throws, then moves off the line (same sync as H)
L.cutaway("side2", t_s2, round(t_face1 - t_s2, 3))
c1 = cap([[("he never steps", W("HE"))], [("straight back.", W("STRAIGHT"), serif(170))]], s0 + 0.02, t_when - 0.06, y=300)
L.raw(f'<div id="x-back" class="ly-line" style="left:150px;top:474px;width:780px;height:14px;background:{RED};transform:rotate(-3deg) scaleX(0);visibility:hidden;box-shadow:0 3px 10px rgba(0,0,0,.6)"></div>', layer="over")
L.set("#x-back", {"autoAlpha": 1}, W("BACK") + 0.12); L.set("#x-back", {"autoAlpha": 0}, t_when - 0.06)
L.tween("#x-back", {"scaleX": 0, "rotation": -3}, {"scaleX": 1, "rotation": -3}, W("BACK") + 0.12, 0.16, "power3.out")
cap([[("when you punch,", t_when)]], t_when - 0.05, W("HE", 2) - 0.06, y=300)
cap([[("he steps to the", W("HE", 2))], [("side.", W("SIDE"), serif(320, color=RED, fx="jab", dy=-14))]], W("HE", 2) - 0.05, t_so - 0.03, y=300)
cap([[("so after his combo,", t_so)]], t_so - 0.03, W("HE'S") - 0.06, y=300)
cap([[("he's standing where", W("HE'S"))], [("your punches", W("YOUR"))], [("won't catch him.", W("WON'T"), serif(150))]],          # white: red type sat on the red rope
    W("HE'S") - 0.05, s1 + 0.1, y=300, lh=0.96)
chip("THAT'S NOT WHY THEY QUIT", 540, 740, W("CATCH") - 0.25, t_face1, at=W("CATCH") - 0.2, layer="over")     # opens the loop the next line answers
cue("click_02", W("BACK") + 0.12, -16); cue("hit_07", W("SIDE"), -17); cue("click_01", t_s2, -16)      # round 1: 8 s here had one sound; a whoosh cannot run up over his words, hits and clicks can

# ================================================================== 13.4  "Four guys in a row quit on their stools against him."   (his face: on the lens)
# The music drops out here: the quiet line. "Four" is still on the footage (he looks down on it).
if has_stools:
    k0, k1 = span["stools"]
    t_face1_end = out("stools", 174.50)
    t_quit = W("QUIT")
    L.text([[("four", t_face1, serif(150)), ("in a row", W("IN"), serif(150))]], t_face1, t_face1_end, layer="front", anchor="hair", x=0, y=-470, px=150, font="serif",
           color=WHITE, shadow=SHF, out="cut")
    L.text([[("QUIT", t_quit, {"fx": "slam"})]], t_quit - 0.1, t_face1_end, layer="back", anchor="hair", y=78, valign="bottom", px=380, color=RED, lh=0.74, ls="-0.05em", out="cut")
    L.text([[("on their stools.", W("ON"))]], W("ON") - 0.04, t_face1_end, layer="front", anchor="hair", y=-340, px=84, weight=700, color=WHITE, ls="-0.035em", shadow=SHF, out="cut")
    L.punch(t_quit, 0.035)
    cue("hit_03", t_quit, -15); cue("drop_01", t_quit + 0.02, -15, lead_max=0.08)
    # ---- "...against him."  ->  a black page: why?
    if V == "N":
        # no black page: Lomachenko and Marriaga (one of the four who quit on the stool), darkened under the word
        L.cutaway("why", t_face1_end, round(p_in - t_face1_end, 3))
        L.raw('<div id="why-dim" style="position:absolute;inset:0;background:rgba(11,11,13,.5);visibility:hidden"></div>', layer="top")
        L.set("#why-dim", {"autoAlpha": 0}, 0); L.set("#why-dim", {"autoAlpha": 1}, t_face1_end); L.set("#why-dim", {"autoAlpha": 0}, p_in)
    else:
        L.page(t_face1_end, p_in, bg="ink", him="none", sound=False)
    wid = L.text([[("why?", t_face1_end, {"fx": "none"})]], t_face1_end, p_in, layer="top", anchor="frame", x=540, y=900, px=420, font="serif", color=WHITE, out="cut",
                 shadow=SH if V == "N" else None)   # up on the page's first frame
    L.tween("#" + wid, {"scale": 1.07}, {"scale": 1}, t_face1_end, 0.5, "power2.out")
cue("riser_01", W("PIVOT") - 0.02, -19)                           # runs up through the black page and lands on PIVOT

# ================================================================== 17.6  "(Three,) the pivot. He lands,"   (his face: on the lens)
B0 = round(W("THEN") - 0.07, 3)                                   # the telestration starts on "then pivots"
L.text([[("PIVOT", W("PIVOT"), {"fx": "slam"})]], p_in, B0, layer="back", anchor="hair", y=78, valign="bottom", px=320, color=RED, lh=0.74, ls="-0.05em", out="cut")
L.text([[("he lands,", W("LANDS") - 0.1)]], W("HE", 3) - 0.04, B0, layer="front", anchor="hair", y=-420, px=84, weight=700, color=WHITE, ls="-0.035em", shadow=SHF, out="cut")
L.punch(W("PIVOT"), 0.04)
cue("hit_01", W("PIVOT"), -11); cue("drop_01", W("PIVOT") + 0.02, -13, lead_max=0.08)

# ================================================================== 18.8  THE BOARD: "then pivots around his front foot. Now he's at your side and you have to
#                                             turn to find him. While you're turning, he's already punching."
# The hook's overhead shot again, wide, held steady (work/build_board.py), with two freezes to draw on.
# Every mark is placed from a measured still (work/board_A.jpg, board_B.jpg) and the ring follows his shoe itself.
L.cutaway("board", B0, round(p1 - B0, 3))
FA0, FA1 = B0 + board["freeze_a"][0], B0 + board["freeze_a"][1]
FB0, FB1 = B0 + board["freeze_b"][0], B0 + board["freeze_b"][1]
T_HIT = FB1 + 0.40                                                # source 183.90: his right hand lands
# -- the ring on his front foot: draws on at the first freeze, then follows the shoe through the pivot (positions per frame from board.json)
L.raw('<svg id="tel" width="1080" height="1920" style="position:absolute;left:0;top:0;overflow:visible;filter:drop-shadow(0 3px 6px rgba(0,0,0,.55))">'
      f'<ellipse id="tel-ring" cx="0" cy="0" rx="80" ry="47" fill="{RED}" fill-opacity="0" stroke="{RED}" stroke-width="7" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>'
      f'<path id="tel-face" d="M 385 800 L 385 640" fill="none" stroke="{WHITE}" stroke-width="7" stroke-dasharray="16 12" stroke-linecap="round" opacity="0"/>'
      f'<path id="tel-facehead" d="M 363 668 L 385 632 L 407 668" fill="none" stroke="{WHITE}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>'
      f'<path id="tel-turn" d="M 420 640 A 235 235 0 0 1 648 782" fill="none" stroke="{RED}" stroke-width="9" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>'
      f'<path id="tel-turnhead" d="M 612 786 L 656 800 L 660 754" fill="none" stroke="{RED}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>'
      f'<path id="tel-him" d="M 795 705 Q 870 668 945 705" fill="none" stroke="{WHITE}" stroke-width="6" stroke-linecap="round" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100"/>'
      '</svg>', layer="top")
L.set("#tel", {"autoAlpha": 0}, 0); L.set("#tel", {"autoAlpha": 1}, FA0); L.set("#tel", {"autoAlpha": 0}, p1)
shoe = [(B0 + f["t"], f["shoe"]) for f in board["frames"] if f["shoe"]]
RING_DY = -8                                                      # the tracker sits on the shoe's middle; the ring reads better a touch higher (checked on work/board_shoe.jpg)
L.set("#tel-ring", {"attr": {"cx": shoe[0][1][0], "cy": shoe[0][1][1] + RING_DY}}, 0)
prev = None
for t, p in shoe:
    if p != prev:
        L.set("#tel-ring", {"attr": {"cx": p[0], "cy": p[1] + RING_DY}}, round(t, 3)); prev = p
L.tween("#tel-ring", {"strokeDashoffset": 100}, {"strokeDashoffset": 0}, FA0 + 0.04, 0.3, "power2.inOut")
L.tween("#tel-ring", {"fillOpacity": 0}, {"fillOpacity": 0.14}, FA0 + 0.25, 0.2, "power1.out")
# The shoe goes behind Pedraza's leg as Lomachenko turns out (it stays planted: a sliver of it shows on the second freeze). A ring
# on a spot where no shoe can be seen reads as a mistake (craft review, round 1), so it leaves once the pivot has played.
RING_OUT = FB0 + 0.35
# while the shoe is behind his leg (the tracker says when) the ring thins out, so it never reads as a ring on Pedraza's shorts
_hid = [B0 + f["t"] for f in board["frames"] if not f["seen"] and B0 + f["t"] < RING_OUT]
if _hid:
    L.tween("#tel-ring", {"opacity": 1}, {"opacity": 0.3}, min(_hid) - 0.03, 0.08, "power1.out")
    L.tween("#tel-ring", {"opacity": 0.3}, {"opacity": 1}, max(_hid) + 0.03, 0.08, "power1.out")
L.tween("#tel-ring", {"opacity": 1}, {"opacity": 0}, RING_OUT, 0.22, "power1.in")
foot_a = next(p for t, p in shoe if t >= FA0)
LBL = (foot_a[0], foot_a[1] + 150)                                # on open canvas straight under the shoe: the first label's leader crossed Pedraza's calf
chip("FRONT FOOT", LBL[0], LBL[1], FA0 + 0.12, RING_OUT + 0.1, px=34, at=FA0 + 0.14)
L.raw(f'<div id="lead-a" class="ly-line" style="left:{LBL[0] - 2}px;top:{foot_a[1] + 44}px;width:4px;height:78px;background:{WHITE};transform-origin:50% 0%;transform:scaleY(0);visibility:hidden"></div>', layer="top")
L.set("#lead-a", {"autoAlpha": 1}, FA0 + 0.1); L.set("#lead-a", {"autoAlpha": 0}, RING_OUT + 0.1)
L.tween("#lead-a", {"scaleY": 0}, {"scaleY": 1}, FA0 + 0.1, 0.16, "power2.out")
# -- second freeze: where he is now, where the other man is looking, the turn he has to make. Each label is up 0.25 s before its word.
t_now, t_turn = W("NOW"), W("TURN")
L.tween("#tel-him", {"strokeDashoffset": 100}, {"strokeDashoffset": 0}, t_now - 0.2, 0.25, "power2.out")
chip("AT HIS SIDE", 872, 640, t_now - 0.2, FB1 - 0.1, px=34, at=t_now - 0.18)
L.tween("#tel-face", {"opacity": 0}, {"opacity": 1}, W("AND") - 0.25, 0.15); L.tween("#tel-facehead", {"opacity": 0}, {"opacity": 1}, W("AND") - 0.15, 0.12)
chip("LOOKING HERE", 205, 606, W("AND") - 0.2, FB1 - 0.1, px=34, at=W("AND") - 0.18)
L.tween("#tel-turn", {"strokeDashoffset": 100}, {"strokeDashoffset": 0}, t_turn - 0.3, 0.42, "power2.inOut")
L.tween("#tel-turnhead", {"opacity": 0}, {"opacity": 1}, t_turn + 0.08, 0.08)
chip("HAS TO TURN", 612, 556, t_turn - 0.25, FB1 - 0.1, px=34, at=t_turn - 0.22)
for s_ in ("#tel-him", "#tel-face", "#tel-facehead", "#tel-turn", "#tel-turnhead"):
    L.tween(s_, {"opacity": 1}, {"opacity": 0}, FB1 - 0.12, 0.12, "power1.in")
# -- he lands while the other man is still turning. No drawing on it: at this size the exact point of contact cannot be read off the frame.
L.punch(T_HIT, 0.04)
# -- the words, in the ink above the window
BY = 176
cap([[("then pivots around his", W("THEN")), ("front foot.", W("FRONT"), {"color": RED})]], B0 + 0.02, t_now - 0.1, y=BY, px=62, shadow="none")
cap([[("now he's", t_now), ("at your side", W("AT"), {"color": RED})]], t_now - 0.05, W("AND") - 0.05, y=BY, px=62, shadow="none")
cap([[("and you have to", W("AND")), ("turn", t_turn, {"color": RED}), ("to find him.", W("TO", 3))]], W("AND") - 0.04, W("WHILE") - 0.08, y=BY, px=62, shadow="none")
cap([[("while you're turning,", W("WHILE"))]], W("WHILE") - 0.05, W("HE'S", 3) - 0.05, y=BY, px=62, shadow="none")
cap([[("he's already", W("HE'S", 3)), ("punching.", W("PUNCHING"), {"color": RED})]], W("HE'S", 3) - 0.04, p1, y=BY, px=62, shadow="none", out="cut")
cue("click_02", B0 + 0.03, -18); cue("click_01", FA0, -12); cue("click_01", FB0, -13)
cue("click_02", t_now - 0.18, -18); cue("click_02", W("AND") - 0.18, -18); cue("whoosh_01", t_turn - 0.05, -20)
cue("hit_04", T_HIT, -8); cue("hit_08", T_HIT + 0.02, -10)        # the heaviest hit in the library under the sharp one: two alike sounded like one thin bang (sound review)

# ================================================================== 25.5  "So if your feet ever feel stuck, stop drilling punches, drill your steps after your punches."
# Three beats, and the two cutaways are his own training, the clips he picked: the bag (what "drilling punches" looks like),
# his face for the instruction, then his sparring, where he does the thing: the jab lands and he steps out.
a0, a1 = span["takeaway"]
t_face2 = round(W("STOP") - 0.12, 3)                              # on the lens from 150.19 s of the take; "stop" is at 150.60
t_spar = round(W("DRILL") - 0.06, 3)
L.cutaway("bag", a0, round(t_face2 - a0, 3))
# left of him, clear of his head and of the kick (stills): he stands right of centre in this clip
cap([[("so if your feet", W("SO", 2))], [("ever feel", W("EVER"))], [("stuck,", W("STUCK"), serif(170, color=RED, dy=-6))]], a0 + 0.02, t_face2, x=70, y=250, px=68,
    align="left", out="cut")
L.text([[("stop drilling", W("STOP"))], [("punches,", W("PUNCHES", 2), serif(190))]], t_face2, t_spar, layer="front", anchor="hair", y=-150, valign="bottom", px=84,
       weight=700, color=WHITE, lh=0.94, ls="-0.035em", shadow=SHF, rot=(0, 10, -1.5), out="cut")
L.raw(f'<div id="x-punch" class="ly-line" style="left:-250px;top:-232px;width:500px;height:13px;background:{RED};transform:rotate(-4deg) scaleX(0);visibility:hidden"></div>', layer="front", anchor="hair")
L.set("#x-punch", {"autoAlpha": 1}, W("PUNCHES", 2) + 0.3); L.set("#x-punch", {"autoAlpha": 0}, t_spar)
L.tween("#x-punch", {"scaleX": 0, "rotation": -4}, {"scaleX": 1, "rotation": -4}, W("PUNCHES", 2) + 0.3, 0.16, "power3.out")
# -- his sparring, in a window on ink (the file is small): words above and below it, in the order he says them
L.cutaway("spar", t_spar, round(a1 - t_spar, 3))
cap([[("drill your", W("DRILL"), {"fx": "none"})]], t_spar, a1, y=342, px=84, shadow="none", out="cut")
cap([[("STEPS", W("STEPS", 3), {"fx": "slam"})]], t_spar, a1, y=440, px=300, weight=800, color=RED, lh=0.8, ls="-0.05em", shadow="none", out="cut")
cap([[("after your punches.", W("AFTER", 2))]], W("AFTER", 2) - 0.05, a1, y=1390, px=104, font="serif", weight=400, ls="0", shadow="none", out="cut")
chip("MY SPARRING", 172, 780, t_spar + 0.1, a1, px=26, at=t_spar + 0.1)
# the send line: quiet, on its own beat (his face and the sparring), never under the ask
PLANE = ('<svg width="34" height="34" viewBox="0 0 24 24" style="vertical-align:-6px;margin-right:12px"><path d="M22 2 11 13M22 2l-7 20-4-9-9-4z" fill="none" '
         'stroke="#fff" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/></svg>')
L.raw(f'<div id="send" class="chip2" style="position:absolute;left:0;right:0;top:140px;text-align:center;visibility:hidden"><span>{PLANE}SEND THIS TO THE GUY WHO BACKS UP STRAIGHT</span></div>', layer="over")
L.set("#send", {"autoAlpha": 0}, 0)
T_SEND = round(t_face2 + 0.3, 3)
L.tween("#send", {"autoAlpha": 0, "y": 14}, {"autoAlpha": 1, "y": 0}, T_SEND, 0.3, "power2.out")
L.set("#send", {"autoAlpha": 0}, a1)
L.punch(W("STEPS", 3), 0.035)
cue("hit_05", W("STEPS", 3), -15); cue("click_02", W("PUNCHES", 2) + 0.3, -17); cue("click_01", t_spar, -15)

# ================================================================== 30.8  THE ASK  "Comment plan and the fighter you want to see next. I'll send you the plan for
#                                                             this one and the most asked for fighter gets the next episode."
# One ask, at the end, after the last loop is closed. As he filmed it (H had cut the plan out of it).
# Round 1: the fighter carries the same weight as PLAN, and the reason to name one (most named = next episode) is on the page from the start.
q0, q1 = span["ask"]
t_face3, t_face3_end = out("ask", 186.95), out("ask", 189.09)     # "(the) plan for this one and the most asked for fighter": on the lens
t_plan = W("PLAN")
if V == "N":
    # no black page: the overhead Pedraza shot runs on (from where the board left it), darkened under the vote
    L.cutaway("votebg", q0, round(t_face3 - q0, 3))
    L.raw('<div id="vote-dim" style="position:absolute;inset:0;background:rgba(11,11,13,.62);visibility:hidden"></div>', layer="top")
    L.set("#vote-dim", {"autoAlpha": 0}, 0); L.set("#vote-dim", {"autoAlpha": 1}, q0); L.set("#vote-dim", {"autoAlpha": 0}, t_face3)
else:
    L.page(q0, t_face3, bg="ink", him="none", sound=False)
VY = 670                                                          # the block sits centred between the top UI and y 1600
L.text([[("NEXT EPISODE: YOU PICK", q0, {"fx": "none"})]], q0, t_face3, layer="top", anchor="frame", x=540, y=VY - 200, px=34, font="mono", color=WHITE, out="cut", ls="0.08em")
L.text([[("comment", q0, {"fx": "none"})]], q0, t_face3, layer="top", anchor="frame", x=540, y=VY - 75, px=140, font="serif", color=WHITE, out="cut")      # up on the page's first frame
L.text([[("PLAN", t_plan, {"fx": "slam"})]], q0, t_face3, layer="top", anchor="frame", x=540, y=VY + 115, px=330, color=RED, lh=0.8, ls="-0.05em", out="cut")
L.text([[("+ YOUR FIGHTER", W("AND", 2), {"fx": "rise"})]], q0, t_face3, layer="top", anchor="frame", x=540, y=VY + 330, px=124, color=WHITE, weight=800, ls="-0.045em", out="cut")
NAMES = ["TYSON?", "KHABIB?", "USYK?"]                            # plans exist, no episode yet (docs/plans/plans.json). Matteo confirms the three before posting
t_n0 = W("FIGHTER") + 0.2
for i, nm in enumerate(NAMES):
    L.text([[(nm, t_n0 + i * 0.2, {"fx": "rise"})]], q0, t_face3, layer="top", anchor="frame", x=(205, 540, 868)[i], y=VY + 500, px=70, color="#C9C9CE", weight=800, ls="-0.03em", out="cut")
    cue("click_01", t_n0 + i * 0.2, (-17, -15, -13)[i])          # rising, so three clicks read as a count and not as a tic
L.text([[("or name yours.", t_n0 + 0.6)]], q0, t_face3, layer="top", anchor="frame", x=540, y=VY + 600, px=62, font="serif", color="#A9A9AD", out="cut")
# (N: on footage an empty chip would show before it types, so it comes in with its first letter)
L.text([[("MOST NAMED = NEXT EPISODE", W("SEE") - 0.1, {"fx": "type"})]], (W("SEE") - 0.12) if V == "N" else q0, t_face3, layer="top", anchor="frame", x=540, y=VY + 740, px=36, font="mono", color=WHITE, out="cut",
       cls="chip", ls="0.06em")
L.punch(t_plan, 0.035)
cue("riser_01", t_plan + 0.02, -17, lead_max=0.5); cue("hit_07", t_plan, -11); cue("drop_01", t_plan + 0.02, -15, lead_max=0.08)
# ---- his face, on the lens: what they get (the plan's own five days) and that it is free
L.text([[("FREE.", t_face3 + 0.05, {"fx": "slam"})]], t_face3, t_face3_end, layer="back", anchor="hair", y=78, valign="bottom", px=320, color=RED, lh=0.74, ls="-0.05em", out="cut")
L.text([[("the plan, in your DMs.", t_face3, {"fx": "none"})]], t_face3, t_face3_end, layer="front", anchor="hair", y=-545, px=96, font="serif", color=WHITE, shadow=SHF, out="cut")
DAYS = [("MON", "FEET"), ("TUE", "HANDS+EYES"), ("WED", "ENGINE"), ("THU", "REACTION"), ("FRI", "ROUNDS")]     # the plan's own days: docs/plans/plans.json, lomachenko-footwork
cells = "".join(f'<div class="day" id="day{i}"><b>{a}</b><i>{b}</i></div>' for i, (a, b) in enumerate(DAYS))
L.raw(f'<div id="days" style="position:absolute;left:-535px;top:-455px;width:980px;display:flex;gap:8px;visibility:hidden">{cells}</div>', layer="front", anchor="hair")
L.set("#days", {"autoAlpha": 0}, 0); L.set("#days", {"autoAlpha": 1}, t_face3); L.set("#days", {"autoAlpha": 0}, t_face3_end)
for i in range(5):
    ti = t_face3 + 0.1 + i * 0.13
    L.tween(f"#day{i}", {"opacity": 0, "y": 18}, {"opacity": 1, "y": 0}, ti, 0.2, "power2.out")
    cue("click_02", ti + 0.04, -19 + i)                          # -19 up to -15
L.text([[("THE 5-DAY LOMACHENKO FOOTWORK PLAN", t_face3 + 0.25, {"fx": "type"})]], t_face3 + 0.2, t_face3_end, layer="front", anchor="hair", y=-305, px=30, font="mono", color=WHITE,
       shadow=SHF, out="cut", ls="0.06em")
# ---- end card: the hook's first frame, held, so the replay starts from the same picture
L.raw('<div id="endstill" style="position:absolute;inset:0;background:url(assets/broll/still_lost.jpg) center/cover;visibility:hidden"></div>'
      '<div id="endshade" style="position:absolute;inset:0;background:rgba(11,11,13,.66);visibility:hidden"></div>', layer="top")
for s_ in ("#endstill", "#endshade"):
    L.set(s_, {"autoAlpha": 0}, 0); L.set(s_, {"autoAlpha": 1}, t_face3_end)
L.cuts.append((t_face3_end, DUR, "end still"))                   # it covers him: counts as a cutaway for the face check
L.tween("#endshade", {"opacity": 1}, {"opacity": 0}, DUR - 0.18, 0.18, "power1.in")        # the last frames open up into frame 0
EY = 600
L.text([[("comment", t_face3_end, {"fx": "none"})]], t_face3_end, DUR - 0.12, layer="top", anchor="frame", x=540, y=EY - 150, px=120, font="serif", color=WHITE, shadow=SH)
L.text([[("PLAN + YOUR FIGHTER", t_face3_end, {"fx": "none"})]], t_face3_end, DUR - 0.12, layer="top", anchor="frame", x=540, y=EY, px=92, color=RED, weight=800,
       ls="-0.04em", shadow=SH)
L.text([[("most named gets", W("GETS") - 0.05)], [("the next episode.", W("NEXT", 2) - 0.05)]], t_face3_end, DUR - 0.12, layer="top", anchor="frame", x=540, y=EY + 190, px=104,
       font="serif", color=WHITE, lh=0.95, shadow=SH)
chip("E.G.  PLAN USYK", 540, EY + 400, t_face3_end + 0.15, DUR - 0.12, px=34, at=t_face3_end + 0.15)
cue("click_01", t_face3_end + 0.02, -15)                          # no drop on the last frame: with the one on frame 0 the loop would thump twice

# ================================================================== the floor under the type on footage, and the tag that stays put
for on, off in ((SCRIM_ON, t_face1),):
    L.set("#scrim", {"autoAlpha": 1}, on); L.set("#scrim", {"autoAlpha": 0}, off)
L.raw('<div id="tag" class="chip2" style="position:absolute;left:0;right:0;top:118px;text-align:center"><span>FIGHTER BREAKDOWN</span></div>'
      '<div id="tag2" class="chip2 quiet" style="position:absolute;left:0;right:0;top:172px;text-align:center;visibility:hidden"><span><i></i>NEXT EPISODE: YOU PICK</span></div>', layer="over")
L.set("#tag2", {"autoAlpha": 0}, 0)
L.tween("#tag2", {"autoAlpha": 0, "y": -8}, {"autoAlpha": 1, "y": 0}, 8.0, 0.35, "power2.out")     # quiet, from the first payoff on; it never flips into an ask
for s_ in ("#tag", "#tag2"):
    L.set(s_, {"autoAlpha": 0}, B0); L.set(s_, {"autoAlpha": 1}, p1)      # the board uses the band they sit in
    L.set(s_, {"autoAlpha": 0}, T_SEND); L.set(s_, {"autoAlpha": 0}, q0)  # then the send line takes their place, and the ask carries itself

# ================================================================== style C: big captions, generated from the words
if BIG:
    # Two or three words at a time, Geist 800 capitals with a dark outline, the word being said lit red. Over footage and his face
    # they sit between the tags and his hair (top 430); on the board in the ink band above the window; not on the pages or the
    # end card, which carry the words themselves.
    OUTLINE = "0 0 3px #0B0B0D, 0 0 3px #0B0B0D, 0 0 3px #0B0B0D, 0 4px 0 #0B0B0D, 0 0 24px rgba(11,11,13,.8)"
    blocked = [(pg["t0"], pg["t1"]) for pg in L.P["pages"]] + [(t_face3_end, DUR)]
    zone = lambda t: "board" if B0 - 1e-3 <= t < p1 else "main"  # noqa: E731
    words = [w for w in WORDS if not any(a - 0.02 <= w["s"] < b for a, b in blocked)]
    # "Why" is on the audio at 0 s but not in the word list (the take starts on its tail): it opens the first caption
    words = [{"w": "WHY", "s": 0.0, "e": round(words[0]["s"] - 0.01, 3), "seg": words[0]["seg"]}] + words
    # a chunk never runs over a comma or a full stop: the punctuation comes from the transcript (work/words.json, take time)
    tw = json.load(open("work/words.json", encoding="utf-8"))
    tw = tw["words"] if isinstance(tw, dict) else tw
    def ends_clause(w):
        st = src(w["s"] + 0.01)
        near = min(tw, key=lambda x: abs(x["start"] - st)) if st is not None else None
        return bool(near and abs(near["start"] - st) < 0.2 and near["text"].rstrip()[-1:] in ",.?!")
    # clauses first (a comma, a full stop, a pause, a cut to another shot), then each clause in even chunks of up to three words
    clauses, cur = [], []
    for w in words:
        if cur and (w["s"] - cur[-1]["e"] > 0.3 or zone(w["s"]) != zone(cur[0]["s"]) or w["seg"] != cur[-1]["seg"] or ends_clause(cur[-1])):
            clauses.append(cur); cur = []
        cur.append(w)
    clauses.append(cur)
    chunks = []
    for cl in clauses:
        lim = 17 if zone(cl[0]["s"]) == "board" else 15
        n_ = max(1, -(-len(cl) // 3))
        while True:
            size = [len(cl) // n_ + (1 if i < len(cl) % n_ else 0) for i in range(n_)]
            parts, i0 = [], 0
            for sz in size:
                parts.append(cl[i0:i0 + sz]); i0 += sz
            if all(len(" ".join(x["w"] for x in pt)) <= lim or len(pt) == 1 for pt in parts):
                break
            n_ += 1
        chunks += parts
    if "--show-captions" in sys.argv:
        print(" | ".join(" ".join(x["w"] for x in c) for c in chunks))
    faces_on = L.face_spans()
    for k_, ch in enumerate(chunks):
        t0 = round(max(ch[0]["s"] - 0.03, chunks[k_ - 1][-1]["e"] if k_ else 0.0), 3)
        nxt = chunks[k_ + 1][0]["s"] - 0.03 if k_ + 1 < len(chunks) else DUR
        t1 = nxt if nxt - ch[-1]["e"] < 0.8 else ch[-1]["e"] + 0.35
        t1 = round(min([t1] + [a for a, b in blocked if a > t0]), 3)
        toks = [x["w"] for x in ch]
        if zone(ch[0]["s"]) == "board":
            lines, y = [toks], 165
            px = min(86, int(1000 / (0.68 * len(" ".join(toks)))))
        else:
            y = 430
            if len(" ".join(toks)) <= 11 or len(toks) == 1:
                lines = [toks]
            else:
                cut_ = min(range(1, len(toks)), key=lambda i: abs(len(" ".join(toks[:i])) - len(" ".join(toks[i:]))))
                lines = [toks[:cut_], toks[cut_:]]
            px = min(124, int(1000 / (0.68 * max(len(" ".join(ln)) for ln in lines))))
        spec, i_ = [], 0
        for ln in lines:
            spec.append([(tk, t0, {"fx": "none"}) for tk in ln])
        tid = _text(spec, t0, t1, layer="over", anchor="frame", x=540, y=y, px=px, weight=800, color=WHITE, lh=0.96, ls="-0.02em", shadow=OUTLINE,
                    valign="top", out="cut")
        ids = [wd["id"] for wd in L.P["items"][-1]["words"]]
        for j, x in enumerate(ch):
            _set(f"#{ids[j]}", {"color": RED}, round(max(x["s"], t0), 3))
            if j + 1 < len(ch):
                _set(f"#{ids[j]}", {"color": WHITE}, round(ch[j + 1]["s"], 3))
        _tween(f"#{tid}", {"scale": 0.9}, {"scale": 1}, t0, 0.08, "power2.out")
        if any(a <= t0 < b for a, b in faces_on) and t0 > 0.2:
            L.punch(t0, 0.02)

# ================================================================== camera: a slow push on every stretch; pages and the board sit at the base framing
cuts = sorted({0.0, DUR} | {x for sg in d["segments"] for x in (sg["start"], sg["end"])} | {x for p in L.P["pages"] for x in (p["t0"], p["t1"])}
              | {x for a, b, _ in L.cuts for x in (a, b)} | {t_face3_end})
k = 0
for a, b in zip(cuts, cuts[1:]):
    if b - a < 0.12: continue
    if any(p["t0"] - 1e-3 <= a and b <= p["t1"] + 1e-3 for p in L.P["pages"]) or (B0 - 1e-3 <= a and b <= p1 + 1e-3) or a >= t_face3_end - 1e-3:
        L.cam(a, b, 1.0, 1.0 + 0.012 * min(4, b - a))
    else:
        z = 1.0 if k % 2 == 0 else 1.045
        L.cam(a, b, z, z + 0.03)
        k += 1

# ================================================================== the hard checks
import subprocess  # noqa: E402
for _, _, name in L.cuts:      # an HDR cutaway (iPhone HLG) silently drops captions in a full render and runs 4x slower: a snapshot does not show it
    f = f"assets/broll/b_{name}.mp4"
    if name != "end still":
        trc = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer", "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip()
        if trc != "bt709": sys.exit(f"CUTAWAY NOT SDR: {f} is tagged '{trc}'. Tone-map it and tag bt709 (work/precut.sh, the kick clip shows how).")
away = gaze["away"]
bad = []
for a, b in L.face_spans():
    t = a
    while t < b - 1e-6:                                            # every frame of every face stretch
        s = src(t + 1 / 60)
        if any(x - 1e-6 <= s < y for x, y in away): bad.append(round(t, 2))
        t += 1 / 30
faces = [(a, b, round(src(a + 0.02), 2), round(src(b - 0.02), 2)) for a, b in L.face_spans()]
if bad:
    sys.exit(f"FACE OFF THE LENS at reel times {bad[:12]}{'...' if len(bad) > 12 else ''} (face stretches: {faces})")
covered = sorted((i["t0"], i["t1"]) for i in L.P["items"])
gaps, t = [], 0.0
for a, b in covered:
    if a > t + 0.45: gaps.append((round(t, 2), round(a, 2)))
    t = max(t, b)
if gaps:
    sys.exit(f"NO TYPE ON SCREEN for {gaps}")

# ================================================================== write index.html, the sound cue list, the events for the review pack
css, js = L.install(".")
EXTRA_CSS = """
.chip { background: rgba(11,11,13,.82); padding: 9px 16px 8px; border-radius: 7px; }
.chip2 span { display: inline-block; font-family: 'Geist Mono', monospace; font-weight: 600; font-size: 27px; letter-spacing: 0.1em; color: #fff;
  background: rgba(11,11,13,.72); padding: 9px 18px 8px; border-radius: 7px; }
.chip2.quiet span { font-size: 23px; background: rgba(11,11,13,.55); color: rgba(255,255,255,.86); }
.chip2.quiet i { display: inline-block; width: 11px; height: 11px; border-radius: 50%; background: #E8112D; margin-right: 11px; vertical-align: 1px; }
.day { flex: 1; background: rgba(11,11,13,.78); border: 2px solid rgba(255,255,255,.28); border-radius: 12px; padding: 16px 6px 13px; text-align: center; opacity: 0; }
.day b { display: block; font-family: 'Geist', sans-serif; font-weight: 800; font-size: 50px; letter-spacing: -0.03em; color: #fff; line-height: 1; }
.day i { display: block; font-family: 'Geist Mono', monospace; font-style: normal; font-weight: 600; font-size: 21px; letter-spacing: 0; color: #FF4A5E; margin-top: 10px; white-space: nowrap; }
"""
fill = L.fill()
import os  # noqa: E402
own = lambda f: f.format(V) if os.path.exists(f.format(V)) else f.format(MV)  # noqa: E731   (the cloud packs only the variant's own copies)
fill.update({"LY_CSS": css, "LY_JS": js, "AROLL": own("assets/media/aroll_{}.mp4"), "FG": own("assets/media/fg_{}_full.webm"), "EXTRA_CSS": EXTRA_CSS, "EXTRA_JS": ""})
fill["LY_AUDIO"] = ""                     # the sound is mixed from real sounds by layered/mix.py and put on the render after
src_html = open("../../editing/reel-kit/layered/template.html", encoding="utf-8").read()
open("index.html", "w", encoding="utf-8").write(re.sub(r"\{\{(\w+)\}\}", lambda m: fill[m.group(1)], src_html))
quiet = [round(t_face1 - 0.25, 3), round(W("PIVOT") - 0.02, 3)] if has_stools else None   # the music is out for "Four guys in a row quit on their stools against him." and comes back on the PIVOT hit
json.dump({"variant": V, "duration": DUR, "music": "production/listicles/music/epic-bold-drums-alex-morgan.mp3", "music_db": -19.0, "hook_end": round(h1, 3),
           "music_out": [quiet] if quiet else [], "lift": [[a, b] for a, b, _ in L.cuts] + [[p["t0"], p["t1"]] for p in L.P["pages"]],
           "cutaway_sound": HOOK_SOUND + [{"file": "assets/broll/b_bag.wav", "t": round(a0, 3), "db": -13}], "cues": sorted(CUES, key=lambda c: c["t"])},
          open(f"work/cues_{V}.json", "w"), indent=1)
KEYS = KEYS0 + [("side.", W("SIDE"))] + ([("QUIT", t_quit)] if has_stools else []) + [("PIVOT", W("PIVOT")), ("STEPS", W("STEPS", 3)),
        ("PLAN", t_plan), ("FREE.", t_face3 + 0.05)]
json.dump({"variant": V, "duration": DUR, "segments": d["segments"], "faces": faces, "cutaways": L.cuts, "pages": L.P["pages"],
           "board": {"start": B0, "freeze_a": [round(FA0, 3), round(FA1, 3)], "freeze_b": [round(FB0, 3), round(FB1, 3)], "hit": round(T_HIT, 3), "ring_out": round(RING_OUT, 3)},
           # the same keys the editorial kit writes, so tools/editor/review_pack.py and sound_review.py read this reel too
           "open": "clip", "hook_punch": 0.0, "title_end": round(h1, 3),
           "broll": {f"{n} @{a:.1f}": {"start": a, "dur": round(b - a, 3)} for a, b, n in sorted(L.cuts)},
           "cards": [{"t0": q0, "t1": round(t_face3, 3), "word": "PLAN (vote page)", "slam": True, "key_t": round(t_plan, 3)},
                     {"t0": round(t_face1_end, 3), "t1": round(k1, 3), "word": "why? (black page)", "slam": False, "key_t": None},
                     {"t0": round(t_face3_end, 3), "t1": DUR, "word": "PLAN + YOUR FIGHTER (end card)", "slam": False, "key_t": None}],
           "keys": [{"t": round(t, 2), "fx": w} for w, t in KEYS]},
          open(f"work/events_{V}.json", "w"), indent=1)
print(f"{V}: index.html built, {DUR:.2f}s, {len(L.P['items'])} type items, {len(L.cuts)} cutaways, {len(L.P['pages'])} pages, {len(CUES)} sound cues")
print("face on screen:", ", ".join(f"{a:.2f}-{b:.2f} (take {sa}-{sb})" for a, b, sa, sb in faces), "| total %.1fs, all inside the on-lens map" % sum(b - a for a, b, *_ in faces))
