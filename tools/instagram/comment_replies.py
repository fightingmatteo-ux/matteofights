"""Comment auto-replies in Matteo's voice, written by Claude Code on Matteo's subscription (no API key).

Matteo 2026-11-01: "fully automate comments, don't sound robotic, under 8 words, nice + value, stand your ground with
dickheads", and use his Claude subscription (CLAUDE_CODE_OAUTH_TOKEN), not an Anthropic API key. Runs in the
"Comment replies" workflow every 3 h (CLAUDE.md Actions rule) and on demand:

    python3 -P tools/instagram/comment_replies.py collect work/pending.json   # new comments that need a reply
    python3 -P tools/instagram/comment_replies.py prompt  work/pending.json work/prompt.txt
    claude -p --model haiku < work/prompt.txt > work/replies.txt              # the workflow does this
    python3 -P tools/instagram/comment_replies.py post    work/pending.json work/replies.txt

Voice and rules: tools/instagram/reply-voice.md. Which comments: on reels posted in the last 14 days (our media list +
posted queue items, so trial reels count), not ours, not "protocol" (the PROTOCOL webhook answers those), not already
answered by us, not yet in state kind "ig_reply". Follow-ups inside a thread we replied to get one more answer, max 2
per person per reel. Every reply is copied to Telegram so Matteo can delete a bad one. Kill switch: repo variable
AUTO_REPLY=off (the workflow skips).

Catch-up for the auto-DM webhook: Meta calls it once per comment, so a comment it failed on (2026-12-17: it crashed
on the loma-recut trial reels) never got its plan or a reply. `collect` finds those (the webhook's kind of comment,
top-level, no reply from us, 3 minutes to 7 days old) and sends each to the webhook again, at most 3 times (state
kind "ig_dm_retry"). The webhook re-reads the comment from Instagram and remembers who it answered, so a second
send can't DM anyone twice. If the webhook refuses the call the workflow ends red.
"""
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import state  # noqa: E402

IG = "https://graph.instagram.com/v21.0"
OWN = "matteofights"
# The auto-DM webhook answers these: PROTOCOL / PLAN, plus each plan's own keyword (docs/plans/plans.json) in a
# short comment. Same rule as wants() in signup-site/functions/api/ig-webhook.js.
KEYWORD = re.compile(r"\b(protocol|plan)\b", re.I)
try:
    PLAN_WORDS = [k for p in json.loads((Path(__file__).resolve().parents[2] / "docs/plans/plans.json").read_text())["plans"]
                  for k in p.get("keywords", [])]
except Exception:
    PLAN_WORDS = []
PLAN_KEYWORD = re.compile(r"\b(" + "|".join(map(re.escape, PLAN_WORDS)) + r")\b", re.I) if PLAN_WORDS else None


def auto_dm_handles(text):
    return bool(KEYWORD.search(text) or (PLAN_KEYWORD and len(text.split()) <= 4 and PLAN_KEYWORD.search(text)))


# "Any comment" reels: the caption carries a plan's `match` and `any_comment` phrase, and the webhook sends that plan
# to every top-level commenter. Same rule as anyCommentPlan() in ig-webhook.js.
try:
    ANY_PLANS = [(p["match"].lower(), p["any_comment"].lower())
                 for p in json.loads((ROOT / "docs/plans/plans.json").read_text(encoding="utf-8"))["plans"]
                 if p.get("match") and p.get("any_comment")]
except Exception:
    ANY_PLANS = []


def any_comment_reel(caption):
    low = (caption or "").lower()
    return any(m in low and a in low for m, a in ANY_PLANS)


# Instagram lists our own replies without a username (seen 2026-12-18 under the loma-recut comments), so a reply also
# counts as ours when it has no username and its text is one we send: the webhook's three public replies
# (PUBLIC_REPLIES in ig-webhook.js) or a reply this script recorded.
BOT_REPLIES = {"Sent it to your DMs 🥊", "Check your DMs 🥊", "In your DMs now 🥊"}


def is_ours(reply, recorded=()):
    if reply.get("username") == OWN:
        return True
    text = (reply.get("text") or "").strip()
    return not reply.get("username") and bool(text) and (text in BOT_REPLIES or text in recorded)


WEBHOOK = "https://matteo-signup.pages.dev/api/ig-webhook"
DM_RETRY_MAX = 3
DM_RETRY_WAIT = dt.timedelta(minutes=3)   # the live webhook answers within seconds; give it time before stepping in
DM_RETRY_DAYS = 7                         # Instagram allows a private reply for 7 days, the webhook's own limit


def resend_to_webhook(c, media_id):
    """One comment, in the shape Meta sends it. The webhook does the rest (re-reads it, DMs, replies, remembers)."""
    value = {"id": c["id"], "text": c.get("text", ""), "media": {"id": media_id}}
    if c.get("username"):
        value["from"] = {"username": c["username"]}
    body = json.dumps({"entry": [{"changes": [{"field": "comments", "value": value}]}]}).encode()
    req = urllib.request.Request(WEBHOOK, data=body, headers={"content-type": "application/json",
                                                              "user-agent": "matteofights-comment-replies"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status == 200, str(r.status)
    except urllib.error.HTTPError as e:
        return False, f"{e.code} {e.read().decode(errors='replace')[:120]}"
    except Exception as e:  # noqa: BLE001
        return False, str(e)[:160]
MAX_PER_RUN = 60
GUARD = re.compile(r"https?:|www\.|\b(ai|bots?|automat\w*|chatgpt|claude)\b", re.I)


def ig(path, method="GET", **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    q = urllib.parse.urlencode(params)
    if method == "GET":
        req = urllib.request.Request(f"{IG}/{path}?{q}")
    else:
        req = urllib.request.Request(f"{IG}/{path}", data=q.encode(), method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code} {e.read().decode(errors='replace')[:300]}") from None


def now():
    return dt.datetime.now(dt.timezone.utc)


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00").replace("+0000", "+00:00"))


def recent_media():
    out = {}
    try:
        for m in ig("me/media", fields="id,caption,timestamp", limit=30).get("data", []):
            out[m["id"]] = m
    except Exception as e:  # noqa: BLE001
        print("media list:", e)
    for i in state.all("queue"):
        if i.get("media_id") and i.get("posted_at") and i["media_id"] not in out:
            out[i["media_id"]] = {"id": i["media_id"], "timestamp": i["posted_at"],
                                  "caption": (ROOT / i["caption_file"]).read_text() if i.get("caption_file") and (ROOT / i["caption_file"]).exists() else i.get("hook", "")}
    cut = now() - dt.timedelta(days=14)
    return [m for m in out.values() if ts(m["timestamp"]) > cut]


def collect(out_path):
    done = {r.get("comment") for r in state.all("ig_reply")}
    recorded = {r["reply"] for r in state.all("ig_reply") if r.get("reply")}
    per_user = {}
    for r in state.all("ig_reply"):
        if r.get("reply"):
            per_user[(r.get("media"), r.get("user"))] = per_user.get((r.get("media"), r.get("user")), 0) + 1
    pending = []
    tries = {r.get("comment"): r for r in state.all("ig_dm_retry")}
    resent, refused = 0, []
    for m in recent_media():
        cs = None
        for f in ("id,text,username,from,timestamp,replies{id,text,username,from,timestamp}",
                  "id,text,username,timestamp,replies{id,text,username,timestamp}", "id,text,username,timestamp"):
            try:
                cs = ig(f"{m['id']}/comments", fields=f, limit=100).get("data", [])
                break
            except Exception as e:  # noqa: BLE001
                print(m["id"], "comments:", e)
        if cs is None:
            continue
        fresh = now() - dt.timedelta(days=3)   # never dig up old comments
        for x in cs + [r for c in cs for r in (c.get("replies") or {}).get("data", [])]:
            x["username"] = x.get("username") or (x.get("from") or {}).get("username") or ""
        any_reel = any_comment_reel(m.get("caption"))
        for c in cs:
            reps = (c.get("replies") or {}).get("data", [])
            ours = [r for r in reps if is_ours(r, recorded)]
            # the auto-DM webhook's comments that it left unanswered: send them to it again
            age = now() - ts(c["timestamp"])
            if (c["username"] != OWN and c.get("text") and not ours and (any_reel or auto_dm_handles(c["text"]))
                    and age < dt.timedelta(days=DM_RETRY_DAYS)):
                n = (tries.get(c["id"]) or {}).get("n", 0)
                if n < DM_RETRY_MAX:
                    if age > DM_RETRY_WAIT:
                        ok, why = resend_to_webhook(c, m["id"])
                        print(f"{c['id']} (@{c['username']}): sent to the auto-DM webhook again, try {n + 1}: {why}"
                              f" | replies under it: {[r.get('username') or '?' for r in reps]}")
                        if ok:
                            resent += 1
                            state.put("ig_dm_retry", c["id"], {"comment": c["id"], "media": m["id"], "user": c["username"],
                                                               "n": n + 1, "at": now().isoformat(timespec="seconds")})
                        else:
                            refused.append(why)
                    continue   # the webhook's to answer this run, not Claude's
            if ts(c["timestamp"]) < fresh:
                continue
            if (c["username"] and c["username"] != OWN and c.get("text") and not auto_dm_handles(c["text"]) and not ours
                    and c["id"] not in done and per_user.get((m["id"], c["username"]), 0) < 2):
                pending.append({"id": c["id"], "media": m["id"], "user": c["username"], "text": c["text"][:400],
                                "caption": (m.get("caption") or "")[:500], "thread": ""})
            # one follow-up: someone answered our reply in this thread
            if ours:
                last_ours = max(ts(r["timestamp"]) for r in ours)
                for r in reps:
                    if (r["username"] not in (OWN, "") and ts(r["timestamp"]) > last_ours and r["id"] not in done
                            and r.get("text") and per_user.get((m["id"], r["username"]), 0) < 2):
                        pending.append({"id": r["id"], "reply_to": c["id"], "media": m["id"], "user": r["username"],
                                        "text": r["text"][:400], "caption": (m.get("caption") or "")[:500],
                                        "thread": f'they said: "{c["text"][:200]}" / I replied: "{ours[-1].get("text", "")[:120]}"'})
    pending = pending[:MAX_PER_RUN]
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    json.dump(pending, open(out_path, "w"), indent=1, ensure_ascii=False)
    print(f"{len(pending)} comments need a reply")
    if resent:
        print(f"{resent} comments sent to the auto-DM webhook again")
    if refused:
        print(f"::error::the auto-DM webhook refused {len(refused)} comments ({refused[0]}); they have no plan and no reply yet")
        if os.environ.get("GITHUB_OUTPUT"):
            open(os.environ["GITHUB_OUTPUT"], "a").write("dm_refused=1\n")
    return len(pending)


def prompt(pending_path, out_path):
    pending = json.load(open(pending_path))
    voice = (ROOT / "tools/instagram/reply-voice.md").read_text()
    items = [{"n": i, "user": p["user"], "comment": p["text"], "thread": p["thread"], "reel_caption": p["caption"][:300]}
             for i, p in enumerate(pending)]
    Path(out_path).write_text(
        voice + "\n\nWrite one reply per comment below. Answer with ONLY a JSON array, one object per comment, in order:\n"
        '[{"n": 0, "reply": "<text>"}, {"n": 1, "skip": true, "why": "<few words>"}, ...]\n\nComments:\n'
        + json.dumps(items, ensure_ascii=False, indent=1))


def tg(text):
    t, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not t or not chat:
        return
    data = json.dumps({"chat_id": chat, "text": text[:4000], "disable_web_page_preview": True}).encode()
    try:
        urllib.request.urlopen(urllib.request.Request(f"https://api.telegram.org/bot{t}/sendMessage", data=data,
                                                      headers={"content-type": "application/json"}), timeout=20)
    except Exception as e:  # noqa: BLE001
        print("telegram:", e)


def clean(reply):
    reply = re.sub(r"\s*[—–]\s*", ", ", str(reply or "")).replace("#", "").strip().strip('"')
    if not reply or len(reply.split()) > 15 or GUARD.search(reply):
        return None
    return reply


def post(pending_path, replies_path):
    pending = json.load(open(pending_path))
    raw = Path(replies_path).read_text()
    m = re.search(r"\[[\s\S]*\]", raw)
    try:
        answers = {a.get("n"): a for a in json.loads(m.group(0))} if m else None
    except ValueError:
        answers = None
    if not answers:   # Claude failed or hit the subscription limit: post and record nothing, a later run retries
        print("no replies written this run; nothing posted, nothing recorded")
        return
    sent, lines = 0, []
    for i, p in enumerate(pending):
        a = answers.get(i, {"skip": True, "why": "no answer"})
        rec = {"comment": p["id"], "media": p["media"], "user": p["user"], "text": p["text"][:300], "at": now().isoformat(timespec="seconds")}
        reply = None if a.get("skip") else clean(a.get("reply"))
        if reply:
            try:
                ig(f"{p.get('reply_to', p['id'])}/replies", method="POST", message=reply)
                rec["reply"] = reply
                sent += 1
                lines.append(f"@{p['user']}: {p['text'][:120]}\n↳ {reply}")
            except Exception as e:  # noqa: BLE001
                rec["error"] = str(e)[:200]
        else:
            rec["skipped"] = a.get("why", "guard")
        state.put("ig_reply", p["id"], rec)
    print(f"sent {sent} of {len(pending)}")
    if lines:
        tg(f"💬 Replied to {sent} comment{'s' if sent != 1 else ''}:\n\n" + "\n\n".join(lines))


def again(started):
    """Webhook comments that arrived while this run worked (D1 reply_dispatch pending) get one more run, same caps."""
    import subprocess
    d1 = state.backend("d1")
    day = now().strftime("%Y-%m-%d")
    d = d1.get("reply_dispatch", day) or {}
    if (d.get("pending") or 0) / 1000 <= float(started) or d.get("n", 0) >= 48:
        print("nothing came in meanwhile")
        return
    subprocess.run(["gh", "workflow", "run", "comment-replies.yml", "-f", "source=webhook"], check=True)
    d1.put("reply_dispatch", day, {**d, "n": d.get("n", 0) + 1, "last": int(now().timestamp() * 1000), "pending": 0})
    print("started one more run for comments that came in meanwhile")


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "collect":
        n = collect(sys.argv[2])
        if os.environ.get("GITHUB_OUTPUT"):
            open(os.environ["GITHUB_OUTPUT"], "a").write(f"n={n}\n")
    elif cmd == "prompt":
        prompt(sys.argv[2], sys.argv[3])
    elif cmd == "post":
        post(sys.argv[2], sys.argv[3])
    elif cmd == "again":
        again(sys.argv[2])
    else:
        sys.exit(__doc__)
