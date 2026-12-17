"""Plain-assert tests for tools/trials/hold.py (no pytest, no network, no state writes).

    python -P tools/trials/test_hold.py
"""
import datetime as dt, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hold  # noqa: E402

UTC = dt.timezone.utc
# Thu 2026-12-10, EST (UTC-5): 11:00 NY = 16:00Z, 14:30 NY = 19:30Z, 16:00 NY = 21:00Z
T_1430 = dt.datetime(2026, 12, 10, 19, 30, tzinfo=UTC)
T_1600 = dt.datetime(2026, 12, 10, 21, 0, tzinfo=UTC)
# 40 past variants: median of the last 30 = 2000 -> hot line max(1000, 1.25 x 2000) = 2500
VERDICTS = {"t": {"decided_at": "2026-12-01T00:00:00Z", "variants": [{"views": 2000} for _ in range(40)]}}


def q(id, **kw):
    return dict(id=id, trial_set="s", variant=id[-1], status="queued", approved=True, hook=f"hook {id}", **kw)


def posted(id, at, media):
    return dict(id=id, trial_set="s", variant=id[-1], status="posted", posted_at=at, media_id=media)


def run(item, items, t, views, verdicts=VERDICTS):
    patches, notes = [], []
    held = hold.check(item, items, t=t, views=views, verdicts=verdicts,
                      patch=patches.append, note=lambda i, x: notes.append((i, x)))
    return held, patches, notes


def no_call(_):
    raise AssertionError("views must not be fetched")


def ny(iso):
    return hold.ny(hold.parse(iso)).strftime("%Y-%m-%d %H:%M")


B = q("r-B", not_before="2026-12-10T19:30:00Z", hold_if_hot=True)
C = q("r-C", not_before="2026-12-10T21:00:00Z", hold_if_hot=True)
A_POSTED = posted("r-A", "2026-12-10T16:01:00Z", "111")
results = []


def case(name, fn):
    fn()
    results.append(name)
    print(f"ok  {name}")


def t_no_siblings():
    held, p, n = run(B, [B, q("r-A", not_before="2026-12-10T16:00:00Z")], T_1430, no_call)
    assert not held and not p and not n


def t_cold():
    held, p, n = run(B, [A_POSTED, B], T_1430, lambda m: 1800)
    assert not held and not p and not n


def t_hot_moves_to_the_same_slot_next_day():
    late = dt.datetime(2026, 12, 10, 19, 34, tzinfo=UTC)   # the run comes a few minutes after the 14:30 NY slot
    held, p, n = run(B, [A_POSTED, B], late, lambda m: 2600)
    assert held and len(p) == 1 and len(n) == 1, (held, p, n)
    assert p[0]["not_before"] == "2026-12-11T19:30:00Z" and ny(p[0]["not_before"]) == "2026-12-11 14:30"
    assert p[0]["hold_count"] == 1 and p[0]["hold_from"] == B["not_before"] and "2,600 views" in p[0]["hold_note"]
    assert "—" not in n[0][1] and "Held r-B" in n[0][1] and "Fri 11 Dec 14:30 NY" in n[0][1], n


def t_two_held_siblings_keep_their_own_hours():
    c = q("r-C", not_before="2026-12-11T00:00:00Z", hold_if_hot=True)          # 19:00 NY on the 10th
    held_b, pb, _ = run(B, [A_POSTED, B, c], T_1430, lambda m: 2600)
    held_c, pc, _ = run(c, [A_POSTED, B, c], dt.datetime(2026, 12, 11, 0, 0, tzinfo=UTC), lambda m: 2600)
    assert held_b and held_c
    assert ny(pb[0]["not_before"]) == "2026-12-11 14:30" and ny(pc[0]["not_before"]) == "2026-12-11 19:00", (pb, pc)


def t_slot_outside_the_window_moves_into_it():
    old = q("r-B", not_before="2026-12-10T16:00:00Z", hold_if_hot=True)        # the old 11:00 NY slot (21:30 in India)
    held, p, n = run(old, [posted("r-A", "2026-12-10T10:00:00Z", "111"), old], dt.datetime(2026, 12, 10, 16, 0, tzinfo=UTC), lambda m: 2600)
    assert held and ny(p[0]["not_before"]) == "2026-12-11 14:30", p


def t_hot_picks_biggest_and_counts():
    # 16:00 variant sees A (hot) and B (cold); already held once -> hold 2, hold_from kept
    item = dict(C, hold_count=1, hold_from="2026-12-10T21:00:00Z", not_before="2026-12-11T16:00:00Z")
    t = dt.datetime(2026, 12, 11, 16, 0, tzinfo=UTC)
    b_posted = posted("r-B", "2026-12-10T19:31:00Z", "222")
    held, p, n = run(item, [A_POSTED, b_posted, item], t, lambda m: {"111": 4000, "222": 300}[m])
    assert held and p[0]["hold_count"] == 2 and "hold_from" not in p[0] and "sibling A" in p[0]["hold_note"]
    assert ny(p[0]["not_before"]) == "2026-12-12 16:00", p   # its own slot (16:00 NY, from hold_from), the next day


def t_max_hold():
    item = dict(B, hold_count=5, hold_from="2026-12-07T19:30:00Z", not_before="2026-12-10T19:30:00Z")
    a = posted("r-A", "2026-12-10T00:00:00Z", "111")
    held, p, n = run(item, [a, item], T_1430, lambda m: 9000)   # 72 h since hold_from, A still hot
    assert not held and p[0]["hold_released_at"] and "max hold" in p[0]["hold_note"]
    assert len(n) == 1 and "72 h maximum" in n[0][1] and n[0][0].startswith("hold-release-")


def t_release_when_cold_once():
    item = dict(B, hold_count=1, hold_from="2026-12-10T14:00:00Z")
    held, p, n = run(item, [A_POSTED, item], T_1430, lambda m: 900)
    assert not held and len(p) == 1 and len(n) == 1 and "Hold over" in n[0][1]
    again = dict(item, hold_released_at="2026-12-10T19:30:00Z")   # later run, still waiting for the min gap
    held, p, n = run(again, [A_POSTED, again], T_1430, lambda m: 900)
    assert not held and not p and not n


def t_numbers_unavailable():
    def boom(m):
        raise KeyError("IG_ACCESS_TOKEN")
    held, p, n = run(B, [A_POSTED, B], T_1430, boom)
    assert not held and not p and len(n) == 1 and "could not read the numbers" in n[0][1], n
    assert n[0][0].startswith("hold-error-")


def t_baseline_missing():
    held, p, n = run(B, [A_POSTED, B], T_1430, lambda m: 99999, verdicts={})
    assert not held and not p and len(n) == 1 and "broke" in n[0][1], n


def t_guard_bug_fails_open():
    def bad_patch(_):
        raise RuntimeError("D1 down")
    notes = []
    held = hold.check(B, [A_POSTED, B], t=T_1430, views=lambda m: 9999, verdicts=VERDICTS, patch=bad_patch,
                      note=lambda i, x: notes.append((i, x)))
    assert held is False and len(notes) == 1 and "D1 down" in notes[0][1]


def t_no_flag_untouched():
    item = dict(B)
    item.pop("hold_if_hot")
    held, p, n = run(item, [A_POSTED, item], T_1430, no_call)
    assert not held and not p and not n


def t_sibling_window():
    old = posted("r-A", "2026-12-09T07:00:00Z", "111")   # 36.5 h before 14:30 NY
    held, p, n = run(B, [old, B], T_1430, no_call)
    assert not held and not p and not n


def t_hot_line():
    assert hold.hot_line(VERDICTS)["threshold"] == 2500
    low = {"t": {"decided_at": "x", "variants": [{"views": 500} for _ in range(10)]}}
    assert hold.hot_line(low)["threshold"] == hold.HOT_MIN_VIEWS


def t_in_window():
    p = lambda s: hold.parse(s)  # noqa: E731
    assert hold.in_window(p("2026-12-10T20:00:00Z")) == p("2026-12-10T20:00:00Z")          # 15:00 NY
    assert hold.in_window(p("2026-12-11T00:30:00Z")) == p("2026-12-11T00:30:00Z")          # 19:30 NY, edge
    assert hold.in_window(p("2026-12-11T00:31:00Z")) == p("2026-12-11T19:30:00Z")          # 19:31 NY -> next day 14:30
    assert hold.in_window(p("2026-12-10T12:00:00Z")) == p("2026-12-10T19:30:00Z")          # 07:00 NY, same day
    assert hold.in_window(p("2026-12-10T16:00:00Z")) == p("2026-12-10T19:30:00Z")          # 11:00 NY (21:30 India) waits
    assert hold.in_window(p("2026-07-11T00:00:00Z")) == p("2026-07-11T18:30:00Z")          # summer, EDT: 20:00 NY


for name, fn in [("no siblings posted", t_no_siblings), ("sibling cold", t_cold),
                 ("sibling hot -> same slot the next day", t_hot_moves_to_the_same_slot_next_day),
                 ("two held siblings keep their own hours", t_two_held_siblings_keep_their_own_hours),
                 ("a slot outside the window moves into it", t_slot_outside_the_window_moves_into_it),
                 ("second hold, biggest hot sibling, hold_from kept", t_hot_picks_biggest_and_counts),
                 ("max hold reached -> posts, one note", t_max_hold),
                 ("released when cold, one note only", t_release_when_cold_once),
                 ("numbers unavailable -> posts, note", t_numbers_unavailable),
                 ("no baseline -> posts, note", t_baseline_missing),
                 ("guard bug -> posts, note", t_guard_bug_fails_open),
                 ("item without the flag untouched", t_no_flag_untouched),
                 ("sibling older than 36 h ignored", t_sibling_window),
                 ("hot line math", t_hot_line), ("posting window math", t_in_window)]:
    case(name, fn)
print(f"\n{len(results)} passed")
