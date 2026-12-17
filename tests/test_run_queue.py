import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools" / "instagram"))
import run_queue  # noqa: E402
import state  # noqa: E402

CAPTION = "production/reels/2026-10-14-freeze-in-sparring/caption-A.txt"


def item(id, **kw):
    return dict(dict(id=id, video_asset=f"{id}.mp4", caption_file=CAPTION, not_before="2026-01-01T00:00:00Z",
                     approved=True, status="queued"), **kw)


@pytest.fixture
def q(tmp_path, monkeypatch):
    path = tmp_path / "production" / "schedule" / "queue.json"
    path.parent.mkdir(parents=True)
    monkeypatch.setenv("STATE_ROOT", str(tmp_path))
    monkeypatch.delenv("STATE_BACKEND", raising=False)
    monkeypatch.setenv("IG_ACCESS_TOKEN", "x")
    monkeypatch.setattr(run_queue, "recent_posts", lambda: [])
    calls = []

    def fake_run(cmd, **kw):
        calls.append(cmd)
        return subprocess.CompletedProcess(cmd, 0, "media id 123 https://instagram.com/reel/x\n", "")

    monkeypatch.setattr(run_queue.subprocess, "run", fake_run)

    def write(*items):
        path.write_text(json.dumps({"_how": "x", "items": list(items)}), encoding="utf-8")

    return write, calls


def test_skips_unapproved_and_not_due(q):
    write, calls = q
    write(item("a", approved=False), dict(item("b"), not_before="2999-01-01T00:00:00Z"))
    run_queue.main()
    assert calls == []


def test_posts_due_item(q):
    write, calls = q
    write(item("a"))
    with pytest.raises(SystemExit) as e:
        run_queue.main()
    assert e.value.code == 0 and len(calls) == 1
    got = state.get("queue", "a")
    assert got["status"] == "posted" and got["media_id"] == "123"


def test_marks_posting_before_api_call(q, monkeypatch):
    write, calls = q
    write(item("a"))
    real_patch = state.patch

    def flaky_patch(kind, id, fields):
        if fields.get("status") == "posted":
            raise RuntimeError("state write failed")
        real_patch(kind, id, fields)

    monkeypatch.setattr(state, "patch", flaky_patch)
    with pytest.raises(RuntimeError):
        run_queue.main()
    assert len(calls) == 1
    assert state.get("queue", "a")["status"] == "posting"
    run_queue.main()  # nothing due now
    assert len(calls) == 1


def test_posting_item_is_never_picked(q):
    write, calls = q
    write(item("a", status="posting"))
    run_queue.main()
    assert calls == []


def _post(id, caption_file, minutes_ago=200):
    at = run_queue.now() - run_queue.dt.timedelta(minutes=minutes_ago)
    cap = (run_queue.ROOT / caption_file).read_text(encoding="utf-8")
    return {"id": id, "caption": cap, "permalink": f"https://instagram.com/reel/{id}", "at": at,
            "timestamp": at.strftime("%Y-%m-%dT%H:%M:%S+0000")}


def test_same_caption_already_on_instagram_is_not_reposted(q, monkeypatch):
    write, calls = q
    write(item("a"))
    monkeypatch.setattr(run_queue, "recent_posts", lambda: [_post("900", CAPTION)])
    run_queue.main()
    got = state.get("queue", "a")
    assert calls == [] and got["status"] == "posted" and got["media_id"] == "900"


def test_sibling_opening_on_the_same_line_still_posts(q, monkeypatch, tmp_path):
    """Variants of one test can open on the same line: the sibling's reel must not count as this item's."""
    write, calls = q
    first = (run_queue.ROOT / CAPTION).read_text(encoding="utf-8").splitlines()[0]
    own = tmp_path / "caption-c.txt"
    own.write_text(first + "\n\nA different body for this variant.\n", encoding="utf-8")
    write(item("r", status="posted", media_id="900"), item("c", min_gap_hours=1.0, caption_file=str(own)))
    monkeypatch.setattr(run_queue, "recent_posts", lambda: [_post("900", CAPTION)])
    with pytest.raises(SystemExit) as e:
        run_queue.main()
    assert e.value.code == 0 and len(calls) == 1
    got = state.get("queue", "c")
    assert got["status"] == "posted" and got["media_id"] == "123" and "note" not in got


def test_word_for_word_caption_of_a_posted_item_never_posts(q):
    write, calls = q
    write(item("r", status="posted", media_id="900", posted_at=run_queue.now().strftime("%Y-%m-%dT%H:%M:%SZ")),
          item("c"))
    run_queue.main()
    got = state.get("queue", "c")
    assert calls == [] and got["status"] == "failed" and "same caption" in got["error"] and "r" in got["error"]


def test_old_post_with_the_same_caption_does_not_block(q):
    write, calls = q
    write(item("r", status="posted", media_id="900", posted_at="2026-01-01T00:00:00Z"), item("c"))
    with pytest.raises(SystemExit):
        run_queue.main()
    assert len(calls) == 1 and state.get("queue", "c")["status"] == "posted"
