"""Plan reads: the August plan reel as a format. Matteo reads one script of about 15 seconds; the rest comes from it.

A batch is one file, production/reels/reads/<batch>.json: the free 3-day workouts (`plans`) and the scripts (`reads`).

    python3 -P tools/planreel/reads.py lint [batch]            # the format's rules; exit 1 on any break
    python3 -P tools/planreel/reads.py sheet <batch>           # the reading page: only the words he says
    python3 -P tools/planreel/reads.py notes <batch> <dir>     # the plan as notes-app screenshots (HTML, one per plan)
    python3 -P tools/planreel/reads.py brief <batch> <read>    # the edit map for one read
    python3 -P tools/planreel/reads.py captions <batch> <dir>  # caption-<read>.txt
    python3 -P tools/planreel/reads.py plans <batch> [--write] # the free plans; --write adds them to docs/plans/plans.json
    python3 -P tools/planreel/reads.py tp <batch> [--add]      # one talking point per read; --add puts them in Studio (D1)

PNG stills of the notes: node tools/planreel/notes_png.cjs <notes.html> <dir>.
Format and why: production/reels/PLAN-READS-2026-12-18.md. Edit recipe: tools/edit/WORKER.md "A plan read".
Nothing here posts, queues or approves anything.
"""
import argparse
import difflib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BATCHES = ROOT / "production/reels/reads"
PLANS = ROOT / "docs/plans/plans.json"

OPENINGS = {"contrast", "reframe", "story", "result", "number", "question", "curiosity", "identity", "lesson"}
HOOK_WORDS = (4, 12)         # HOOK-RULES.md: a full sentence, under 12 words
WORDS_PER_S = 2.8            # his pace reading to camera, pauses included (27 Aug reel: 52 words in 18.7 s)
LENGTH_S = (12, 17)          # "about 15 seconds in a row"
DAY_ITEMS = (4, 6)           # a day is a real session, not one line
ALIKE = 0.6                  # two captions, or two hooks on one plan, may not be more alike than this
DAYS_LINE = re.compile(r"day one\W+day two\W+day three", re.I)
BANNED_OPEN = (r"how to\b", r"hi\b", r"hey\b", r"ever wonder", r"you don'?t need", r"did you know", r"here are")
BANNED_ANY = (r"this is for you", r"\bfollow for more\b", r"\bcomment yes\b", r"\blike if\b", r"\bdrop a\b")
METRIC = re.compile(r"\b\d+(\.\d+)?\s?(kg|kgs|km|cm|kilos?|kilometers?|metres?|meters?)\b|\bkilos?\b", re.I)
DASH = re.compile("[\u2014\u2013]")


def words(s):
    return re.findall(r"[A-Za-z0-9']+", s or "")


def load(batch):
    return json.loads((BATCHES / f"{batch}.json").read_text(encoding="utf-8"))


def batches():
    return sorted(p.stem for p in BATCHES.glob("*.json"))


def length_s(read):
    return round(sum(len(words(x)) for x in read["lines"]) / WORDS_PER_S, 1)


def alike(a, b):
    return difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio()


def all_text(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from all_text(v)
    elif isinstance(node, list):
        for v in node:
            yield from all_text(v)


def live_matches(own=()):
    """Match phrases already on the site, without this batch's own plans (a re-run must not trip over itself)."""
    if not PLANS.exists():
        return {}
    return {p["match"].lower(): p["slug"] for p in json.loads(PLANS.read_text(encoding="utf-8"))["plans"]
            if p["slug"] not in own}


def lint_plan(p, taken):
    bad, name = [], p.get("slug", "?")
    if not all(p.get(k) for k in ("slug", "reel", "match", "title", "sub")):
        bad.append(f"plan {name}: needs slug, reel, match, title, sub")
    m = (p.get("match") or "").lower()
    for other, slug in taken.items():
        if m and (m in other or other in m):
            bad.append(f"plan {name}: match {m!r} collides with {slug!r} ({other!r}); the DM bot sends the first hit")
    days = p.get("days", [])
    if len(days) != 3:
        bad.append(f"plan {name}: three days")
    for d in days:
        items = d.get("items", [])
        if not DAY_ITEMS[0] <= len(items) <= DAY_ITEMS[1]:
            bad.append(f"plan {name}, {d.get('d')}: {len(items)} exercises, a real session has {DAY_ITEMS[0]} to "
                       f"{DAY_ITEMS[1]}")
        for it in items:
            if len(it) != 3 or not all(it):
                bad.append(f"plan {name}, {d.get('d')}: every item is [exercise, dose, how], none empty: {it[:1]}")
            elif not re.search(r"\d", it[1]):
                bad.append(f"plan {name}, {d.get('d')}: {it[0]!r} has no number in its dose")
    return bad


def lint(batch):
    """The format's rules. Returns a list of breaks; empty means the batch can be filmed."""
    bad = []
    plans = {p.get("slug"): p for p in batch.get("plans", [])}
    taken = live_matches(own=set(plans))
    for p in batch.get("plans", []):
        bad += lint_plan(p, taken)
        taken[(p.get("match") or "").lower()] = p.get("slug")
    reads = batch.get("reads", [])
    ids = [r.get("id") for r in reads]
    if len(set(ids)) != len(ids):
        bad.append("reads: ids must be unique")
    for r in reads:
        rid, lines = r.get("id"), r.get("lines", [])
        plan = plans.get(r.get("plan"))
        if not plan:
            bad.append(f"{rid}: every read has a free plan in this batch (plan {r.get('plan')!r} is missing)")
            continue
        match = plan["match"].lower()
        if len(lines) < 4:
            bad.append(f"{rid}: a read is hook, turn, the days line, the ask, the loop words")
            continue
        hook, n = lines[0], len(words(lines[0]))
        if not HOOK_WORDS[0] <= n <= HOOK_WORDS[1]:
            bad.append(f"{rid} hook: {n} words, wants {HOOK_WORDS[0]} to {HOOK_WORDS[1]}")
        if not hook.rstrip().endswith((".", "?")):
            bad.append(f"{rid} hook: a full sentence ends in . or ?")
        low = hook.lower().strip()
        if any(re.match(x, low) for x in BANNED_OPEN) or any(re.search(x, low) for x in BANNED_ANY):
            bad.append(f"{rid} hook: a label, greeting or call-out ({hook!r}); it has to leave a question open")
        if sum(bool(DAYS_LINE.search(x)) for x in lines) != 1:
            bad.append(f"{rid}: exactly one 'Day one. Day two. Day three.' line (the notes appear on those words)")
        asks = [i for i, x in enumerate(lines) if "comment plan" in x.lower()]
        if len(asks) != 1 or match not in lines[asks[0]].lower():
            bad.append(f"{rid} ask: one 'Comment PLAN ...' line with the plan's name {match!r} in it")
        elif asks[0] != len(lines) - 2 or not 1 <= len(words(lines[-1])) <= 4:
            bad.append(f"{rid} loop: the last line is 1 to 4 words said after the ask, so the replay runs into the hook")
        s = length_s(r)
        if not LENGTH_S[0] <= s <= LENGTH_S[1]:
            bad.append(f"{rid} length: about {s} s, wants {LENGTH_S[0]} to {LENGTH_S[1]} s")
        text = r.get("text", "")
        tw = [w.lower() for w in words(text)]
        if not 2 <= len(tw) <= 5 or text != text.upper():
            bad.append(f"{rid} text: 2 to 5 words, ALL CAPS, got {text!r}")
        said = {w.lower() for w in words(hook)}
        if tw and sum(w in said for w in tw) / len(tw) > 0.5:
            bad.append(f"{rid} text: repeats the spoken hook; it has to add a second hook")
        if r.get("opening") not in OPENINGS:
            bad.append(f"{rid} opening: one of trials.py OPENINGS, got {r.get('opening')!r}")
        cap = r.get("caption", "")
        if match not in cap.lower():
            bad.append(f"{rid} caption: must contain {match!r} or the DM bot sends the wrong thing")
        for other, slug in taken.items():
            if other and other != match and other in cap.lower():
                bad.append(f"{rid} caption: also contains {other!r}, the name of plan {slug!r}; the DM bot may send that one")
        tags = re.findall(r"#\w+", cap)
        if not 3 <= len(tags) <= 5:
            bad.append(f"{rid} caption: {len(tags)} hashtags, wants 3 to 5")
        if any(re.search(x, cap.lower()) for x in BANNED_ANY):
            bad.append(f"{rid} caption: engagement bait")
        if not r.get("why"):
            bad.append(f"{rid} why: the number from our own reels that earns this topic its slot")
        ev = r.get("evidence") or []
        if not ev or not all(isinstance(e, dict) and e.get("claim") and e.get("source") and e.get("strength")
                             for e in ev):
            bad.append(f"{rid} evidence: every claim the read makes, with its source and how strong it is "
                       f"(no source found: say so and keep the claim out of the script)")
    for i, a in enumerate(reads):
        for b in reads[i + 1:]:
            if a.get("caption") and b.get("caption") and alike(a["caption"], b["caption"]) > ALIKE:
                bad.append(f"captions {a['id']} and {b['id']}: too alike; every reel needs its own, first line to hashtags")
            if a.get("plan") == b.get("plan") and a.get("lines") and b.get("lines"):
                if a.get("opening") == b.get("opening") or alike(a["lines"][0], b["lines"][0]) > ALIKE:
                    bad.append(f"{a['id']} and {b['id']}: two reads on one plan are a hook test, so the opening "
                               f"type and the hook must differ")
    for t in all_text({k: v for k, v in batch.items() if k != "_how"}):
        if DASH.search(t):
            bad.append(f"em or en dash in {t[:50]!r}")
        if METRIC.search(t):
            bad.append(f"metric unit in {t[:50]!r}: pounds and miles only")
    return bad


def sheet(batch):
    """The reading page: only what he says, one block per read."""
    out = [f"# Reading page: {batch['batch']}", "",
           "Phone in your hand, selfie, like the August ones. Read each block straight through, eyes on the lens."
           " Count on your fingers on \"Day one. Day two. Day three.\" Leave a second of silence between blocks."
           " All of them in one clip is fine.", ""]
    for i, r in enumerate(batch["reads"], 1):
        out += [f"**{i}. {r['id']}** (about {round(length_s(r))} s)", ""] + [f"{x}  " for x in r["lines"]] + [""]
    return "\n".join(out)


NOTE_CSS = """
@font-face { font-family: "Geist"; src: url("Geist-latin.woff2"); font-weight: 100 900; }
body { margin: 0; background: #2a2a2c; }
.note { width: 900px; margin: 40px; padding: 34px 40px 40px; background: #000; color: #fff; box-sizing: border-box;
        font-family: -apple-system, "SF Pro Text", "Geist", "Inter", "Helvetica Neue", Arial, sans-serif; }
.note h1 { margin: 0 0 14px; font-size: 46px; line-height: 1.2; font-weight: 700; letter-spacing: -0.4px; }
.note { font-variant-ligatures: none; font-feature-settings: "calt" 0; }
.note p { margin: 0; padding-left: 44px; text-indent: -44px; font-size: 40px; line-height: 1.42; font-weight: 400; }
.note p::before { content: "\\2022"; display: inline-block; width: 44px; text-indent: 0; text-align: center; }
"""


def note_title(day):
    return day["d"].replace(" \u00b7 ", ": ")


def note_line(item):
    """A line the way he would type it: 'Squat jumps 4x5', no table, no design."""
    return f"{item[0]} {item[1].replace(' x ', 'x')}"


def notes_html(plan):
    """One plan as three notes-app screenshots (one .note per day). The reel shows these, nothing designed."""
    blocks = []
    for i, d in enumerate(plan["days"], 1):
        rows = "".join(f"<p>{html.escape(note_line(it))}</p>" for it in d["items"])
        blocks.append(f'<div class="note" id="day{i}"><h1>{html.escape(note_title(d))}</h1>{rows}</div>')
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(plan["title"])}</title>'
            f"<style>{NOTE_CSS}</style></head><body>{''.join(blocks)}</body></html>")


def brief(batch, rid):
    r = next(x for x in batch["reads"] if x["id"] == rid)
    plan = next(p for p in batch["plans"] if p["slug"] == r["plan"])
    days = next(x for x in r["lines"] if DAYS_LINE.search(x))
    out = [f"# Edit map: {rid} (about {length_s(r)} s, {r['opening']} opening)", "",
           "One selfie read, kept in one piece: cut only dead air before the first word and after the last. No b-roll"
           " unless his upload note names a clip. No designed cards, no lock pill, no logo: the plan is on screen as"
           f" the notes-app screenshots (`reads.py notes`, plan `{plan['slug']}`).", "",
           "| Line | On screen |", "|---|---|"]
    for i, line in enumerate(r["lines"]):
        if i == 0:
            what = f"His face from frame 0, already talking. Text in the top band, clear of his face: {r['text']}"
        elif line == days:
            what = ("On \"one\", \"two\", \"three\": that day's note over the upper half, about 1 s each, his face"
                    " still visible under it. Too fast to read on purpose (pause, save)")
        elif "comment plan" in line.lower():
            what = "His face. Phrase captions only"
        elif i == len(r["lines"]) - 1:
            what = "Cut right after the last word so the replay runs into the hook"
        else:
            what = "His face. Phrase captions"
        out.append(f"| {line} | {what} |")
    return "\n".join(out)


def write_plans(batch):
    data = json.loads(PLANS.read_text(encoding="utf-8"))
    mine = {p["slug"] for p in batch["plans"]}
    data["plans"] = [p for p in data["plans"] if p["slug"] not in mine] + batch["plans"]
    PLANS.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return sorted(mine)


def talking_points(batch):
    return [{"title": f"READ: {r['id']}", "hooks": [r["lines"][0]], "points": r["lines"][1:],
             "source": None, "why": f"{r['why']} Batch production/reels/reads/{batch['batch']}.json"}
            for r in batch["reads"]]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lint").add_argument("batch", nargs="*")
    sub.add_parser("sheet").add_argument("batch")
    for name in ("notes", "captions"):
        s = sub.add_parser(name); s.add_argument("batch"); s.add_argument("dir")
    b = sub.add_parser("brief"); b.add_argument("batch"); b.add_argument("read")
    p = sub.add_parser("plans"); p.add_argument("batch"); p.add_argument("--write", action="store_true")
    t = sub.add_parser("tp"); t.add_argument("batch"); t.add_argument("--add", action="store_true")
    a = ap.parse_args()
    if a.cmd == "lint":
        failed = False
        for name in a.batch or batches():
            bad = lint(load(name))
            failed |= bool(bad)
            print(f"{name}: " + ("ok" if not bad else f"{len(bad)} to fix"))
            for x in bad:
                print(f"  - {x}")
        sys.exit(1 if failed else 0)
    batch = load(a.batch)
    bad = lint(batch)
    if bad:
        sys.exit(f"{a.batch} breaks the format, fix it first:\n  - " + "\n  - ".join(bad))
    if a.cmd == "sheet":
        print(sheet(batch))
    elif a.cmd == "brief":
        print(brief(batch, a.read))
    elif a.cmd == "notes":
        d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
        for plan in batch["plans"]:
            (d / f"notes-{plan['slug']}.html").write_text(notes_html(plan), encoding="utf-8")
            print(d / f"notes-{plan['slug']}.html")
    elif a.cmd == "captions":
        d = Path(a.dir); d.mkdir(parents=True, exist_ok=True)
        for r in batch["reads"]:
            (d / f"caption-{r['id']}.txt").write_text(r["caption"] + "\n", encoding="utf-8")
            print(d / f"caption-{r['id']}.txt")
    elif a.cmd == "plans":
        if a.write:
            print("docs/plans/plans.json: " + ", ".join(write_plans(batch)) + " written")
        else:
            print(json.dumps(batch["plans"], indent=1, ensure_ascii=False))
    elif a.cmd == "tp":
        tps = talking_points(batch)
        if a.add:
            sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools/edit"))
            import requests_cli
            for tp in tps:
                print(requests_cli.add_talking_point(tp["title"], tp["hooks"], tp["points"], tp["source"], tp["why"]))
        else:
            print(json.dumps(tps, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
