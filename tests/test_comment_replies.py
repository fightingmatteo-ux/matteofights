import datetime as dt
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools" / "instagram"))
import comment_replies as cr  # noqa: E402
import state  # noqa: E402

LOMA = ("Why do good boxers look lost against Lomachenko?\n\nComment PLAN and I'll send you the free 5-day "
        "Lomachenko footwork plan. And add the fighter you want for episode 2.")


def ago(**kw):
    return (cr.now() - dt.timedelta(**kw)).strftime("%Y-%m-%dT%H:%M:%S+0000")


def comment(id, text, user="fan", replies=(), **age):
    return {"id": id, "text": text, "username": user, "timestamp": ago(**(age or {"minutes": 30})),
            "replies": {"data": list(replies)}}


@pytest.fixture
def world(tmp_path, monkeypatch):
    monkeypatch.setenv("STATE_ROOT", str(tmp_path))
    monkeypatch.delenv("STATE_BACKEND", raising=False)
    monkeypatch.delenv("GITHUB_OUTPUT", raising=False)
    media, comments, sent = [], {}, []
    monkeypatch.setattr(cr, "recent_media", lambda: media)
    monkeypatch.setattr(cr, "ig", lambda path, **kw: {"data": comments[path.split("/")[0]]})
    answer = {"ok": (True, "200")}

    def resend(c, media_id):
        sent.append((c["id"], media_id))
        return answer["ok"]

    monkeypatch.setattr(cr, "resend_to_webhook", resend)

    def reel(id, caption, *cs):
        media.append({"id": id, "caption": caption, "timestamp": ago(hours=5)})
        comments[id] = list(cs)

    def collect():
        out = tmp_path / "work" / "pending.json"
        cr.collect(str(out))
        return [p["id"] for p in json.loads(out.read_text())]

    return reel, collect, sent, answer


def test_unanswered_webhook_comments_go_back_to_the_webhook(world):
    reel, collect, sent, _ = world
    reel("M1", LOMA, comment("c1", "PLAN usyk"), comment("c2", "Great breakdown, do Usyk next"))
    reel("M2", "Some people train for fun.", comment("c3", "plan"), comment("c4", "nice one"))
    assert collect() == ["c4"]                      # Claude only gets the ordinary comment
    assert sent == [("c1", "M1"), ("c2", "M1"), ("c3", "M2")]
    assert state.get("ig_dm_retry", "c1")["n"] == 1


def test_answered_own_and_brand_new_comments_are_left_alone(world):
    reel, collect, sent, _ = world
    ours = {"id": "r1", "text": "Sent it to your DMs", "username": "matteofights", "timestamp": ago(minutes=29)}
    reel("M1", LOMA, comment("c1", "PLAN", replies=[ours]), comment("c2", "plan", user="matteofights"),
         comment("c3", "PLAN", minutes=1), comment("c4", "plan", days=8))
    assert collect() == [] and sent == []


def test_gives_up_after_three_tries_then_claude_answers_the_ordinary_ones(world):
    reel, collect, sent, _ = world
    reel("M1", LOMA, comment("c1", "PLAN"), comment("c2", "This really helped my footwork, thank you"))
    for _ in range(3):
        assert collect() == []
    assert len(sent) == 6
    assert collect() == ["c2"] and len(sent) == 6   # "PLAN" stays the webhook's; the ordinary one gets a reply


def test_a_refused_call_is_reported_and_tried_again(world, tmp_path, monkeypatch, capsys):
    reel, collect, sent, answer = world
    out = tmp_path / "gh_output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    answer["ok"] = (False, "403 bad signature")
    reel("M1", LOMA, comment("c1", "PLAN"))
    assert collect() == []
    assert "dm_refused=1" in out.read_text() and "403 bad signature" in capsys.readouterr().out
    assert state.get("ig_dm_retry", "c1") is None   # a refused call doesn't use up a try


def test_webhook_payload_is_the_shape_meta_sends(monkeypatch):
    got = {}

    class R:
        status = 200
        def __enter__(self): return self
        def __exit__(self, *a): return False

    def fake(req, timeout=0):
        got["url"], got["body"] = req.full_url, json.loads(req.data)
        return R()

    monkeypatch.setattr(cr.urllib.request, "urlopen", fake)
    assert cr.resend_to_webhook({"id": "c1", "text": "PLAN", "username": "fan"}, "M1") == (True, "200")
    v = got["body"]["entry"][0]["changes"][0]
    assert got["url"] == cr.WEBHOOK and v["field"] == "comments"
    assert v["value"] == {"id": "c1", "text": "PLAN", "media": {"id": "M1"}, "from": {"username": "fan"}}


def test_our_reply_listed_without_a_username_still_counts_as_ours(world):
    reel, collect, sent, _ = world
    bot = {"id": "r1", "text": "Check your DMs 🥊", "username": "", "timestamp": ago(minutes=29)}
    stranger = {"id": "r2", "text": "same here", "username": "", "timestamp": ago(minutes=20)}
    reel("M1", LOMA, comment("c1", "PLAN", replies=[bot]), comment("c2", "PLAN", replies=[stranger]))
    assert collect() == [] and sent == [("c2", "M1")]     # c1 is answered; a nameless reply by someone else is not ours
