"""Fix reels: one visible fight problem, its real cause, three drills, one ask, a loop.

A fix reel is one JSON spec in production/reels/fix/<slug>.json. Everything else comes out of it:

    python3 -P tools/fixreel/fixreel.py lint [slug ...]         # the format's rules; exit 1 on any break
    python3 -P tools/fixreel/fixreel.py sheet <slug>            # the film sheet: only what Matteo says and shoots
    python3 -P tools/fixreel/fixreel.py brief <slug>            # the edit map for the Edit worker (beats, shots, text)
    python3 -P tools/fixreel/fixreel.py captions <slug> <dir>   # caption-A/B/C.txt, one per variant
    python3 -P tools/fixreel/fixreel.py plan <slug> [--write]   # the free plan; --write adds it to docs/plans/plans.json
    python3 -P tools/fixreel/fixreel.py tp <slug> [--add]       # the talking point; --add puts it on the dashboard (D1)
    python3 -P tools/fixreel/fixreel.py drills                  # drill clips the specs need and the bank lacks

Format and why: production/reels/FIX-REELS-2026-12-18.md. Edit recipe: tools/edit/WORKER.md "A fix reel".
Nothing here posts, queues or approves anything.
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPECS = ROOT / "production/reels/fix"
PLANS = ROOT / "docs/plans/plans.json"
BANK = ROOT / "content-bank/drills/bank.json"

OPENINGS = {"contrast", "reframe", "story", "result", "number", "question", "curiosity", "identity", "lesson"}
FRAME0 = {"training": "him training, full screen, already moving", "test": "him doing the test",
          "face": "his face close up, eyes on the lens", "drill": "the third drill, full screen"}
HOOK_MAX_WORDS = 12          # HOOK-RULES.md: full sentence, under 12 words
WORDS_PER_S = 3.0            # his pace to camera (own-hit-harder-plan: 18 words in 5.4 s)
EXTRA_S = 2.5                # plan card flash plus the holds after reveal lines
LENGTH_S = (18, 32)
CAPTION_ALIKE = 0.6          # two captions of one reel may not be more alike than this (0 to 1)
BANNED_OPEN = (r"how to\b", r"hi\b", r"hey\b", r"ever wonder", r"you don'?t need", r"did you know", r"here are")
BANNED_ANY = (r"this is for you", r"\bfollow for more\b", r"\bcomment yes\b", r"\blike if\b", r"\bdrop a\b")
METRIC = re.compile(r"\b\d+(\.\d+)?\s?(kg|kgs|km|cm|kilos?|kilometers?|metres?|meters?)\b|\bkilos?\b", re.I)
DASH = re.compile("[\u2014\u2013]")


def words(s):
    return re.findall(r"[A-Za-z0-9']+", s or "")


def load(slug):
    return json.loads((SPECS / f"{slug}.json").read_text(encoding="utf-8"))


def slugs():
    return sorted(p.stem for p in SPECS.glob("*.json"))


def spoken(spec, o):
    """Every line of one variant in the order the edit plays it (the lead-in is said first, played last)."""
    lines = [o["say"], o.get("bridge"), spec["cause"]["say"], spec["promise"]["say"]]
    lines += [d["say"] for d in spec["drills"]]
    lines += [spec["payoff"]["say"], spec["ask"], o["leadin"]]
    return [x for x in lines if x]


def length_s(spec, o):
    return round(sum(len(words(x)) for x in spoken(spec, o)) / WORDS_PER_S + EXTRA_S, 1)


def all_text(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from all_text(v)
    elif isinstance(node, list):
        for v in node:
            yield from all_text(v)


def lint(spec):
    """The format's rules. Returns a list of breaks; empty means the reel can be filmed."""
    bad = []
    ops = spec.get("openings", [])
    if [o.get("v") for o in ops] != ["A", "B", "C"]:
        bad.append("openings: exactly three, v A, B, C")
    types = [o.get("type") for o in ops]
    if len(set(types)) != len(types) or not set(types) <= OPENINGS:
        bad.append(f"openings: three different opening types from trials.py OPENINGS, got {types}")
    f0 = [o.get("frame0") for o in ops]
    if len(set(f0)) != len(f0) or not set(f0) <= set(FRAME0):
        bad.append(f"openings: frame 0 must differ per variant, each one of {sorted(FRAME0)}, got {f0}")
    if "face" in f0 and f0.count("face") == len(f0):
        bad.append("openings: at least one variant opens on movement, not his face")
    for o in ops:
        v, say, text = o.get("v"), o.get("say", ""), o.get("text", "")
        n = len(words(say))
        if not 4 <= n <= HOOK_MAX_WORDS:
            bad.append(f"{v} hook: {n} words, wants 4 to {HOOK_MAX_WORDS}")
        if not say.rstrip().endswith((".", "?")):
            bad.append(f"{v} hook: a full sentence ends in . or ?")
        low = say.lower().strip()
        if any(re.match(p, low) for p in BANNED_OPEN) or any(re.search(p, low) for p in BANNED_ANY):
            bad.append(f"{v} hook: a label, greeting or call-out opening ({say!r}); it has to leave a question open")
        tw = [w.lower() for w in words(text)]
        if not 2 <= len(tw) <= 5 or text != text.upper():
            bad.append(f"{v} text: 2 to 5 words, ALL CAPS, got {text!r}")
        said = {w.lower() for w in words(say)}
        if tw and sum(w in said for w in tw) / len(tw) > 0.5:
            bad.append(f"{v} text: repeats the spoken hook; it has to add a second hook")
        if not 1 <= len(words(o.get("leadin", ""))) <= 4:
            bad.append(f"{v} leadin: 1 to 4 words said before the hook in the same take (the loop)")
        if not o.get("shot"):
            bad.append(f"{v} shot: say what frame 0 shows")
        if o.get("frame0") == "test" and not o.get("bridge"):
            bad.append(f"{v} bridge: a test opening needs the line that ties the test to the problem")
        s = length_s(spec, o)
        if not LENGTH_S[0] <= s <= LENGTH_S[1]:
            bad.append(f"{v} length: about {s} s, wants {LENGTH_S[0]} to {LENGTH_S[1]} s")
    for key in ("cause", "promise"):
        if not spec.get(key, {}).get("say") or not spec.get(key, {}).get("leaves"):
            bad.append(f"{key}: needs say and leaves (the question it leaves open)")
    drills = spec.get("drills", [])
    if len(drills) != 3:
        bad.append("drills: exactly three")
    for i, d in enumerate(drills):
        if not all(d.get(k) for k in ("clip", "name", "dose", "say")):
            bad.append(f"drill {i + 1}: needs clip, name, dose, say")
        if i < len(drills) - 1 and not d.get("leaves"):
            bad.append(f"drill {i + 1}: needs leaves; only the last drill closes the loop")
    if drills and drills[-1].get("leaves"):
        bad.append("drill 3: closes the last loop, so it leaves nothing")
    if not spec.get("payoff", {}).get("say"):
        bad.append("payoff: the one line people repeat, said over the result")
    plan = spec.get("plan", {})
    match = (plan.get("match") or "").lower()
    ask = spec.get("ask", "")
    if not match or match not in ask.lower() or "comment plan" not in ask.lower():
        bad.append("ask: 'Comment PLAN ...' with the plan's match phrase in it (the DM bot reads it)")
    for d in plan.get("days", []):
        for it in d.get("items", []):
            if len(it) != 3:
                bad.append(f"plan {d.get('d')}: every item is [exercise, dose, how]")
    if len(plan.get("days", [])) != 3:
        bad.append("plan: three days")
    caps = spec.get("captions", {})
    if sorted(caps) != ["A", "B", "C"]:
        bad.append("captions: one per variant, A, B, C")
    for v, c in caps.items():
        if match and match not in c.lower():
            bad.append(f"caption {v}: must contain the match phrase {match!r}")
        tags = re.findall(r"#\w+", c)
        if not 3 <= len(tags) <= 5:
            bad.append(f"caption {v}: {len(tags)} hashtags, wants 3 to 5")
        if any(re.search(p, c.lower()) for p in BANNED_ANY):
            bad.append(f"caption {v}: engagement bait")
    vs = sorted(caps)
    firsts = [caps[v].strip().splitlines()[0].lower() for v in vs if caps[v].strip()]
    if len(set(firsts)) != len(firsts):
        bad.append("captions: every variant needs its own first line")
    for i, a in enumerate(vs):
        for b in vs[i + 1:]:
            r = difflib.SequenceMatcher(None, caps[a].lower(), caps[b].lower()).ratio()
            if r > CAPTION_ALIKE:
                bad.append(f"captions {a} and {b}: {r:.2f} alike, wants under {CAPTION_ALIKE}")
    for t in all_text(spec):
        if DASH.search(t):
            bad.append(f"em or en dash in {t[:50]!r}")
        if METRIC.search(t):
            bad.append(f"metric unit in {t[:50]!r}: pounds and miles only")
    return bad


def sheet(spec):
    """Only what he films, in the order he films it."""
    out = [f"### {spec['title']}", "", "One selfie take, phone in your hand like the August one. Say every line twice,"
           " eyes on the lens.", ""]
    for o in spec["openings"]:
        out.append(f"- **Opening {o['v']}** ({o['type']}): \"{o['leadin']} | {o['say']}\"")
        if o.get("bridge"):
            out.append(f"  - then: \"{o['bridge']}\"")
    out += ["", f"- \"{spec['cause']['say']}\"", f"- \"{spec['promise']['say']}\""]
    out += [f"- \"{d['say']}\"" for d in spec["drills"]]
    out += [f"- \"{spec['payoff']['say']}\"", f"- \"{spec['ask']}\"", "", "Shots (phone on the floor, 5 s each):"]
    for o in spec["openings"]:
        if o["frame0"] != "face":
            out.append(f"- Opening {o['v']}: {o['shot']}")
    out += [f"- Drill: {d['name']}" + ("" if in_bank(d["clip"]) else " (not in the drill bank yet)")
            for d in spec["drills"]]
    out.append(f"- Payoff: {spec['payoff'].get('shot', 'the result')}")
    if spec.get("confirm"):
        out += ["", "Before you film:"] + [f"- {c}" for c in spec["confirm"]]
    return "\n".join(out)


def brief(spec):
    """The edit map: what is on screen under every line. One block per variant."""
    out = [f"# Edit map: {spec['title']}", "",
           "Editorial kit. His face is on screen only for the cause, the promise and the ask (eyes on the lens);"
           " every drill line is covered by its drill clip. Hard cuts, no slow motion.", ""]
    for o in spec["openings"]:
        out += [f"## Variant {o['v']} ({o['type']}, about {length_s(spec, o)} s)",
                "| Beat | Line | On screen |", "|---|---|---|",
                f"| Hook | {o['say']} | Frame 0: {o['shot']} Text, top band: {o['text']} |"]
        if o.get("bridge"):
            out.append(f"| Bridge | {o['bridge']} | Hold the test shot until the leg drops |")
        out.append(f"| Cause | {spec['cause']['say']} | Face. Keyword on the last word |")
        out.append(f"| Promise | {spec['promise']['say']} | Face. Counter 1/3 appears |")
        for i, d in enumerate(spec["drills"], 1):
            out.append(f"| Drill {i} | {d['say']} | Clip `{d['clip']}` full screen, opening on the move."
                       f" Label: {d['name']} · {d['dose']} · {i}/3 |")
        out.append(f"| Payoff | {spec['payoff']['say']} | {spec['payoff'].get('shot', 'The result')} |")
        out.append("| Plan card | (no line) | The whole 3-day card, 1.2 s, dark page. Too fast to read on purpose |")
        out.append(f"| Ask | {spec['ask']} | Face. Text: COMMENT PLAN |")
        out.append(f"| Loop | {o['leadin']} | Same shot as frame 0, cut so the replay finishes the sentence |")
        out.append("")
    return "\n".join(out)


def bank():
    return json.loads(BANK.read_text(encoding="utf-8"))["drills"] if BANK.exists() else {}


def in_bank(clip):
    return bool(bank().get(clip, {}).get("file"))


def missing_drills():
    need = {}
    for s in slugs():
        for d in load(s)["drills"]:
            if not in_bank(d["clip"]):
                need.setdefault(d["clip"], {"name": d["name"], "reels": []})["reels"].append(s)
    return need


def plan_entry(spec):
    p = spec["plan"]
    return {k: p[k] for k in ("slug", "reel", "match", "title", "sub", "days")}


def write_plan(spec):
    data = json.loads(PLANS.read_text(encoding="utf-8"))
    entry = plan_entry(spec)
    data["plans"] = [p for p in data["plans"] if p["slug"] != entry["slug"]] + [entry]
    PLANS.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def talking_point(spec):
    hooks = [f"[{o['type']}, frame 0: {FRAME0[o['frame0']]}] {o['leadin']} | {o['say']}" for o in spec["openings"]]
    pts = [f"{spec['cause']['say']} (leaves: {spec['cause']['leaves']})",
           f"{spec['promise']['say']} (leaves: {spec['promise']['leaves']})"]
    pts += [d["say"] + (f" (leaves: {d['leaves']})" if d.get("leaves") else " (closes the loop)")
            for d in spec["drills"]]
    pts += [spec["payoff"]["say"], spec["ask"]]
    return {"title": spec["title"], "hooks": hooks, "points": pts, "source": spec.get("remake_of"),
            "why": f"Fix reel, spec production/reels/fix/{spec['slug']}.json"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lint").add_argument("slug", nargs="*")
    for name in ("sheet", "brief"):
        sub.add_parser(name).add_argument("slug")
    c = sub.add_parser("captions"); c.add_argument("slug"); c.add_argument("dir")
    p = sub.add_parser("plan"); p.add_argument("slug"); p.add_argument("--write", action="store_true")
    t = sub.add_parser("tp"); t.add_argument("slug"); t.add_argument("--add", action="store_true")
    sub.add_parser("drills")
    a = ap.parse_args()
    if a.cmd == "lint":
        failed = False
        for s in a.slug or slugs():
            bad = lint(load(s))
            failed |= bool(bad)
            print(f"{s}: " + ("ok" if not bad else f"{len(bad)} to fix"))
            for b in bad:
                print(f"  - {b}")
        sys.exit(1 if failed else 0)
    spec = load(a.slug) if hasattr(a, "slug") else None
    if a.cmd in ("captions", "plan", "tp"):
        bad = lint(spec)
        if bad:
            sys.exit(f"{a.slug} breaks the format, fix it first:\n  - " + "\n  - ".join(bad))
    if a.cmd == "sheet":
        print(sheet(spec))
    elif a.cmd == "brief":
        print(brief(spec))
    elif a.cmd == "captions":
        d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
        for v, text in spec["captions"].items():
            (d / f"caption-{v}.txt").write_text(text + "\n", encoding="utf-8")
            print(d / f"caption-{v}.txt")
    elif a.cmd == "plan":
        if a.write:
            write_plan(spec)
            print(f"docs/plans/plans.json: {spec['plan']['slug']} written")
        else:
            print(json.dumps(plan_entry(spec), indent=1, ensure_ascii=False))
    elif a.cmd == "tp":
        tp = talking_point(spec)
        if a.add:
            sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/edit"))
            import requests_cli
            print(requests_cli.add_talking_point(tp["title"], tp["hooks"], tp["points"], tp["source"], tp["why"]))
        else:
            print(json.dumps(tp, indent=1, ensure_ascii=False))
    elif a.cmd == "drills":
        need = missing_drills()
        print(json.dumps(need, indent=1, ensure_ascii=False) if need else "every drill the specs name is in the bank")


if __name__ == "__main__":
    main()
