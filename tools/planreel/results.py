"""How the plan reads did, so the next batch is picked from numbers: python3 -P tools/planreel/results.py [--json]

Reads the queue (tools/state.py) for posted items with format "plan read" and their numbers in
production/trials/metrics.json (written by the Hook tests workflow). Ranks reads and topics (plans) by saves plus
shares per 1,000 people reached, the signal this format exists for, and shows skip rate and average watch next to it.
A read younger than 72 h or without numbers is listed as waiting, never ranked.
"""
import datetime as dt
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
METRICS = ROOT / "production/trials/metrics.json"
MIN_AGE_H = 72


def rows(items, metrics, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    done, waiting = [], []
    for it in items:
        if it.get("format") != "plan read" or it.get("status") != "posted":
            continue
        m = metrics.get(str(it.get("media_id")))
        posted = dt.datetime.fromisoformat(it["posted_at"].replace("Z", "+00:00"))
        if not m or not m.get("reach") or (now - posted).total_seconds() < MIN_AGE_H * 3600:
            waiting.append(it["id"])
            continue
        done.append({"id": it["id"], "read": it.get("read"), "plan": it.get("plan"), "opening": it.get("opening"),
                     "hook": it.get("hook"), "views": m.get("views"), "reach": m["reach"],
                     "skip": m.get("skip_rate"), "watch_s": m.get("avg_watch_s"),
                     "kept_per_1k": round(((m.get("saves") or 0) + (m.get("shares") or 0)) / m["reach"] * 1000, 1)})
    return sorted(done, key=lambda r: -r["kept_per_1k"]), waiting


def by(done, key):
    out = {}
    for r in done:
        out.setdefault(r.get(key) or "?", []).append(r)
    table = [{key: k, "reads": len(v), "kept_per_1k": round(sum(x["kept_per_1k"] for x in v) / len(v), 1),
              "views": round(sum(x["views"] or 0 for x in v) / len(v))} for k, v in out.items()]
    return sorted(table, key=lambda r: -r["kept_per_1k"])


def report(done, waiting):
    if not done:
        return f"No plan read has 72 h of numbers yet. Waiting: {', '.join(waiting) or 'none posted'}."
    out = ["| Read | Opening | Views | Skipped 3 s | Avg watch | Saves + shares per 1k reached |", "|---|---|---|---|---|---|"]
    out += [f"| {r['read'] or r['id']} | {r['opening']} | {r['views']} | {r['skip']}% | {r['watch_s']} s | "
            f"{r['kept_per_1k']} |" for r in done]
    out += ["", "Topics: " + ", ".join(f"{t['plan']} {t['kept_per_1k']} (n={t['reads']})" for t in by(done, "plan"))]
    out += ["Openings: " + ", ".join(f"{t['opening']} {t['kept_per_1k']} (n={t['reads']})" for t in by(done, "opening"))]
    if waiting:
        out.append("Waiting for 72 h of numbers: " + ", ".join(waiting))
    return "\n".join(out)


def main():
    import state
    items = [v for v in state.all("queue")]
    metrics = json.loads(METRICS.read_text(encoding="utf-8")) if METRICS.exists() else {}
    done, waiting = rows(items, metrics)
    if "--json" in sys.argv:
        print(json.dumps({"reads": done, "topics": by(done, "plan"), "openings": by(done, "opening"),
                          "waiting": waiting}, indent=1))
    else:
        print(report(done, waiting))


if __name__ == "__main__":
    main()
