"""Hold-if-hot: don't post a trial-reel variant into a sibling's wave (Matteo 2026-12-11).

Talking heads post as 3 trial variants of one reel (same `trial_set`) hours apart on one day (14:30, 17:00, 19:00 NY since 2026-12-17).
When one variant takes off, siblings posted hours later starve: Saenchai Ep. 1 (2026-11-17, STATUS 12) A took off,
then D (+4.5 h) got 354 views, B (+24 h) 306, C (+28.5 h) 121. Matteo: "add checks to see if it took off, and if it
took off, delay the second variants."

Run by tools/instagram/run_queue.py (the "Post queue" workflow) on every due, approved item that has
`hold_if_hot: true`, just before posting. Items without the flag are never touched.

    python -P tools/trials/hold.py status          # dry run: what the guard would do right now for every flagged item
    python -P tools/trials/hold.py status --all    # same, also for queued trial-set items without the flag

HOT (the one definition; constants below). A sibling is hot when its live lifetime views are
    >= max(HOT_MIN_VIEWS, HOT_MULT x median final views of the last BASELINE_N hook-test variants)
Final views come from production/trials/verdicts.json (numbers at the 24 h+ verdict). HOT_MULT is 1.25, not a
bigger multiple, because views saturate in the first hours: in production/trials/metrics.json history, normal
variants already sit at 1.0-1.13x the median final views 4-7 h after posting (knockout-draw A 2,072 at 4.9 h,
plan A 2,303 at 4.0 h), while the two that took off were well past it (Saenchai Ep. 1 A 2,839 at 5.3 h = 1.39x,
Loma H 3,705 at 6.1 h = 1.81x). A 3x line would never have caught Saenchai Ep. 1 A, even at its final 3,599.
Views per hour does not separate them (plan A ran faster than Saenchai Ep. 1 A), so the level is the signal.

Siblings: same trial_set, status posted, posted_at within SIBLING_WINDOW_H, a different id.
Hot -> not_before = the next day at the variant's own slot time, New York clock (moved to 14:30 NY if that slot is
outside 14:30-19:30 NY),
hold_count + 1, hold_note, one Telegram note. Re-checked the next time it is due. Views only grow, so a hot sibling
stays hot: in practice the variant waits until the sibling is SIBLING_WINDOW_H old. After MAX_HOLD_H of holding
it posts anyway. A released hold gets one note too.
Fails open and loud: no token, an API error or any bug -> the item posts as normal and a note says why.
State only through tools/state.py; notes through production/control/notes.json (sent by control.py notify).
"""
import argparse, datetime as dt, json, os, statistics, sys, traceback, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import state  # noqa: E402

VERDICTS = ROOT / "production" / "trials" / "verdicts.json"
NOTES = ROOT / "production" / "control" / "notes.json"
IG = "https://graph.instagram.com/v21.0"

HOT_MULT = 1.25          # x median final views of past variants
HOT_MIN_VIEWS = 1000     # never call fewer views than this hot
BASELINE_N = 30          # past variants in the median
BASELINE_MIN = 5         # fewer than this -> no baseline, fail open
SIBLING_WINDOW_H = 36    # siblings posted this recently count
MAX_HOLD_H = 72          # total hold, then post anyway
WINDOW_NY = ("14:30", "19:30")   # US afternoon and evening, India asleep (00:30 to 06:00 there). Matteo 2026-12-17:
                                 # the 11:00 NY slot is 21:30 in India and pulled an Indian audience


def now():
    return dt.datetime.now(dt.timezone.utc)


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def ny(t):
    from zoneinfo import ZoneInfo
    return t.astimezone(ZoneInfo("America/New_York"))


def ny_label(t):
    return ny(t).strftime("%a %d %b %H:%M NY")


def in_window(t):
    """t if it falls inside WINDOW_NY, else the next WINDOW_NY start (same day if earlier, next day if later)."""
    local = ny(t)
    (h0, m0), (h1, m1) = (map(int, x.split(":")) for x in WINDOW_NY)
    start = local.replace(hour=h0, minute=m0, second=0, microsecond=0)
    end = local.replace(hour=h1, minute=m1, second=0, microsecond=0)
    if local < start:
        return start.astimezone(dt.timezone.utc)
    if local > end:
        nxt = (local + dt.timedelta(days=1)).replace(hour=h0, minute=m0, second=0, microsecond=0, tzinfo=None)
        return nxt.replace(tzinfo=local.tzinfo).astimezone(dt.timezone.utc)
    return t


def next_slot(item, t):
    """Where a held variant goes: the next day at its own slot's New York clock time, kept inside WINDOW_NY.
    Matteo 2026-12-17: a held variant comes back at its planned, US-heavy hour, never at "exactly 36 hours" or some
    random time. Each variant keeps its own hour, so two held siblings never land on the same minute either."""
    slot = ny(parse(item.get("hold_from") or item["not_before"]))
    local = ny(t)
    day = local.date() + dt.timedelta(days=1)
    nxt = dt.datetime(day.year, day.month, day.day, slot.hour, slot.minute, tzinfo=local.tzinfo)
    return in_window(nxt.astimezone(dt.timezone.utc))


def baseline(verdicts):
    """(median final views, n) over the last BASELINE_N variants with views, by verdict date."""
    rows = sorted((v["decided_at"], x["views"]) for v in verdicts.values() for x in v.get("variants", [])
                  if x.get("views") is not None)
    vals = [r[1] for r in rows][-BASELINE_N:]
    if len(vals) < BASELINE_MIN:
        raise RuntimeError(f"only {len(vals)} past variants with views in verdicts.json (need {BASELINE_MIN})")
    return statistics.median(vals), len(vals)


def hot_line(verdicts):
    med, n = baseline(verdicts)
    return {"median": med, "n": n, "threshold": max(HOT_MIN_VIEWS, HOT_MULT * med)}


def live_views(media_id):
    """Lifetime views of one reel, live from the Instagram API (IG_ACCESS_TOKEN). Raises on any problem."""
    q = urllib.parse.urlencode({"metric": "views", "access_token": os.environ["IG_ACCESS_TOKEN"]})
    with urllib.request.urlopen(f"{IG}/{media_id}/insights?{q}", timeout=30) as r:
        data = json.load(r)["data"]
    v = next((x for x in data if x["name"] == "views"), None)
    if v is None:
        raise RuntimeError(f"no views metric for {media_id}")
    val = (v.get("values") or [{}])[0].get("value", (v.get("total_value") or {}).get("value"))
    if val is None:
        raise RuntimeError(f"views empty for {media_id}")
    return int(val)


def siblings(item, items, t):
    ts = item.get("trial_set")
    if not ts:
        return []
    return [i for i in items if i.get("trial_set") == ts and i.get("id") != item["id"] and i.get("status") == "posted"
            and i.get("posted_at") and t - parse(i["posted_at"]) < dt.timedelta(hours=SIBLING_WINDOW_H)]


def decide(item, items, t, views=live_views, verdicts=None):
    """What to do with one due item. Pure apart from `views`. Returns
    {"action": "post"|"hold"|"skip", "why": str, "patch": dict|None, "note": str|None, "errors": [str]}."""
    if not item.get("hold_if_hot"):
        return {"action": "skip", "why": "no hold_if_hot", "patch": None, "note": None, "errors": []}
    name = f"{item['id']}" + (f" (\"{item['hook']}\")" if item.get("hook") else "")
    held_before = int(item.get("hold_count") or 0)
    hold_from = parse(item.get("hold_from") or item["not_before"])
    held_h = (t - hold_from).total_seconds() / 3600 if held_before else 0.0
    sibs = siblings(item, items, t)
    out = {"errors": [], "patch": None, "note": None}

    def release(why, note_why):
        out.update(action="post", why=why)
        if held_before and not item.get("hold_released_at"):
            out["patch"] = {"hold_released_at": iso(t), "hold_note": f"released {iso(t)}: {why}"}
            out["note"] = (f"Hold over: {name} posts at the next free slot. {note_why} "
                           f"It was held {held_before} time(s), {held_h:.1f} h in total.")
        return out

    if not sibs:
        return release("no sibling posted in the last %d h" % SIBLING_WINDOW_H,
                       f"No sibling from {item.get('trial_set') or 'its set'} posted in the last {SIBLING_WINDOW_H} h.")
    line = hot_line(verdicts if verdicts is not None else json.loads(VERDICTS.read_text(encoding="utf-8")))
    thr = line["threshold"]
    basis = (f"hot line {thr:,.0f} views = max({HOT_MIN_VIEWS}, {HOT_MULT} x {line['median']:,.0f} median of the "
             f"last {line['n']} hook-test variants)")
    hot, seen = None, []
    for s in sorted(sibs, key=lambda s: s["posted_at"]):
        age = (t - parse(s["posted_at"])).total_seconds() / 3600
        try:
            if not s.get("media_id"):
                raise RuntimeError("posted but no media_id")
            v = views(s["media_id"])
        except Exception as e:
            out["errors"].append(f"{s['id']}: {type(e).__name__}: {str(e)[:200]}")
            seen.append(f"{s.get('variant', s['id'])} ({age:.1f} h old): views unavailable")
            continue
        seen.append(f"{s.get('variant', s['id'])} ({age:.1f} h old): {v:,} views")
        if v >= thr and (hot is None or v > hot[1]):
            hot = (s, v, age)
    nums = "; ".join(seen) + f"; {basis}"
    if not hot:
        if out["errors"]:   # fail open: we could not see every sibling
            out.update(action="post", why=f"numbers unavailable, posting anyway ({nums})")
            out["note"] = (f"Hot-sibling check could not read the numbers for {name}, so it posts as normal. "
                           f"{' | '.join(out['errors'])}")
            if held_before and not item.get("hold_released_at"):
                out["patch"] = {"hold_released_at": iso(t), "hold_note": f"released {iso(t)}: numbers unavailable"}
            return out
        return release(f"no sibling hot ({nums})", f"No sibling is hot any more: {nums}.")
    s, v, age = hot
    if held_before and held_h >= MAX_HOLD_H:
        return release(f"max hold {MAX_HOLD_H} h reached, sibling {s.get('variant')} still hot ({nums})",
                       f"It waited the {MAX_HOLD_H} h maximum; sibling {s.get('variant')} is still at {v:,} views.")
    nxt = next_slot(item, t)
    count = held_before + 1
    note_txt = (f"sibling {s.get('variant')} ({s['id']}, {age:.1f} h old) has {v:,} views >= {basis}; "
                f"re-check {iso(nxt)} ({ny_label(nxt)}); hold {count}")
    out.update(action="hold", why=f"hot: {note_txt}")
    out["patch"] = {"not_before": iso(nxt), "hold_count": count, "hold_note": note_txt, "hold_released_at": None,
                    **({} if held_before else {"hold_from": item["not_before"]})}
    out["note"] = (f"Held {name}. Its sibling {s.get('variant')} took off: {v:,} views {age:.1f} h after posting, "
                   f"past the hot line of {thr:,.0f} ({HOT_MULT}x the usual {line['median']:,.0f}). Posting now "
                   f"would likely starve this one, so it waits until {ny_label(nxt)} and I check again then. "
                   f"Hold {count}, at most {MAX_HOLD_H} h in total. Nothing for you to do.")
    return out


def add_note(note_id, text, path=None):
    path = path or NOTES
    notes = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    if any(n.get("id") == note_id for n in notes):
        return
    notes.append({"id": note_id, "text": text})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(notes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def check(item, items, t=None, views=live_views, verdicts=None, patch=None, note=None):
    """The posting-path hook. True = held (skip this item this run). Never raises: any failure posts the item and
    leaves a note."""
    if not item.get("hold_if_hot"):
        return False
    t = t or now()
    patch = patch or (lambda fields: state.patch("queue", item["id"], fields))
    note = note or add_note
    try:
        d = decide(item, items, t, views, verdicts)
        print(f"hold-if-hot {item['id']}: {d['action']}: {d['why']}")
        for e in d["errors"]:
            print(f"hold-if-hot {item['id']}: error {e}")
        if d["patch"]:
            patch(d["patch"])
        if d["note"]:
            kind = "hold" if d["action"] == "hold" else ("error" if d["errors"] else "release")
            note(f"hold-{kind}-{item['id']}-{item.get('hold_count') or 0}", d["note"])   # one per hold / release / item error
        return d["action"] == "hold"
    except Exception as e:
        print(f"hold-if-hot {item['id']}: guard failed, posting as normal\n{traceback.format_exc()}")
        try:
            note(f"hold-error-{item['id']}-{t:%Y%m%d%H}",
                 f"Hot-sibling check broke on {item['id']}, so it posts as normal. {type(e).__name__}: {str(e)[:300]}")
        except Exception:
            print(f"hold-if-hot {item['id']}: could not write the note either\n{traceback.format_exc()}")
        return False


def status(include_all=False):
    """Dry run: for each queued item with hold_if_hot (or every queued trial-set item with --all), print what the
    guard would do now. Writes nothing."""
    if not os.environ.get("IG_ACCESS_TOKEN"):
        env = ROOT / "secrets" / "meta.env"
        for ln in (env.read_text(encoding="utf-8").splitlines() if env.exists() else []):
            if ln.startswith("IG_ACCESS_TOKEN="):
                os.environ["IG_ACCESS_TOKEN"] = ln.split("=", 1)[1].strip()
    items, t = state.all("queue"), now()
    try:
        line = hot_line(json.loads(VERDICTS.read_text(encoding="utf-8")))
        print(f"hot line now: {line['threshold']:,.0f} views (max({HOT_MIN_VIEWS}, {HOT_MULT} x median "
              f"{line['median']:,.0f} of the last {line['n']} variants))")
    except Exception as e:
        print(f"hot line unavailable: {e}")
    picked = [i for i in items if i.get("status") == "queued" and (i.get("hold_if_hot") or (include_all and i.get("trial_set")))]
    if not picked:
        print("no queued items with hold_if_hot" + ("" if include_all else " (try --all)"))
    for i in sorted(picked, key=lambda i: i["not_before"]):
        due = parse(i["not_before"]) <= t
        try:
            d = decide(dict(i, hold_if_hot=True), items, t)
            msg = f"{d['action']}: {d['why']}" + (f" | errors: {d['errors']}" if d["errors"] else "")
        except Exception as e:
            msg = f"guard would fail open: {type(e).__name__}: {e}"
        flag = "" if i.get("hold_if_hot") else " [no flag, as if flagged]"
        print(f"{i['id']}{flag} approved={i.get('approved')} not_before={i['not_before']} "
              f"({'due' if due else 'not due yet'}) -> {msg}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["status"])
    p.add_argument("--all", action="store_true", help="also queued trial-set items without hold_if_hot")
    a = p.parse_args()
    status(a.all)
