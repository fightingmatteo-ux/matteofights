import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools" / "planreel"))
import reads as rd  # noqa: E402


@pytest.fixture
def batch():
    return copy.deepcopy(rd.load("batch-1"))


def breaks(batch, word):
    return [b for b in rd.lint(batch) if word in b]


def test_every_batch_in_the_repo_passes():
    for name in rd.batches():
        assert rd.lint(rd.load(name)) == [], name


def test_every_read_is_about_15_seconds(batch):
    for r in batch["reads"]:
        assert 12 <= rd.length_s(r) <= 17, r["id"]
    batch["reads"][0]["lines"].insert(2, " ".join(["word"] * 30))
    assert breaks(batch, "cardio-a length")


def test_a_read_without_a_free_plan_is_refused(batch):
    batch["reads"][0]["plan"] = "nope"
    assert breaks(batch, "every read has a free plan")


def test_a_plan_has_to_be_a_real_workout(batch):
    batch["plans"][0]["days"][0]["items"] = batch["plans"][0]["days"][0]["items"][:2]
    assert breaks(batch, "2 exercises")
    batch = rd.load("batch-1")
    batch["plans"][0]["days"][1]["items"][0][1] = "until tired"
    assert breaks(batch, "no number in its dose")
    batch = rd.load("batch-1")
    batch["plans"][0]["days"][1]["items"][0][2] = ""
    assert breaks(batch, "none empty")


def test_label_hook_is_refused(batch):
    batch["reads"][0]["lines"][0] = "How to fix your cardio."
    assert breaks(batch, "cardio-a hook")


def test_the_ask_names_the_plan_and_the_loop_words_come_last(batch):
    batch["reads"][0]["lines"][4] = "Comment PLAN and I'll send you the full system."
    assert breaks(batch, "cardio-a ask")
    batch = rd.load("batch-1")
    batch["reads"][0]["lines"].pop()
    assert breaks(batch, "cardio-a loop")


def test_the_days_line_is_required(batch):
    batch["reads"][0]["lines"][3] = "Here it is."
    assert breaks(batch, "Day one. Day two. Day three.")


def test_caption_must_name_its_own_plan_and_no_other(batch):
    batch["reads"][0]["caption"] = batch["reads"][0]["caption"].replace("round two cardio plan", "routine")
    assert breaks(batch, "cardio-a caption: must contain")
    batch = rd.load("batch-1")
    batch["reads"][0]["caption"] += "\nAlso the no gym power plan."
    assert breaks(batch, "cardio-a caption: also contains")


def test_match_phrases_may_not_collide_with_live_plans(batch, tmp_path, monkeypatch):
    p = tmp_path / "plans.json"
    p.write_text(json.dumps({"plans": [{"slug": "old", "match": "cardio plan"}]}))
    monkeypatch.setattr(rd, "PLANS", p)
    assert breaks(batch, "collides with 'old'")


def test_two_reads_on_one_plan_must_be_a_real_hook_test(batch):
    batch["reads"][1]["opening"] = batch["reads"][0]["opening"]
    assert breaks(batch, "hook test")


def test_metric_units_and_dashes_are_refused(batch):
    batch["plans"][0]["days"][0]["items"][0][2] = "Hold a 2 kg plate \u2014 slowly."
    got = rd.lint(batch)
    assert any("metric" in b for b in got) and any("dash" in b for b in got)


def test_reading_page_holds_only_the_words_he_says(batch):
    s = rd.sheet(batch)
    assert "You run every morning and still gas in round two." in s
    assert "#boxing" not in s and "5.83x" not in s


def test_notes_look_typed_not_designed(batch):
    h = rd.notes_html(batch["plans"][1])
    assert h.count('class="note"') == 3
    assert "<h1>Day 1: Legs</h1>" in h and "<p>Squat jumps 4x5</p>" in h
    body = h.split("<body>")[1]
    assert "Comment" not in body and "\u00b7" not in body and " x " not in body


def test_plans_are_written_once_and_a_rerun_passes_lint(batch, tmp_path, monkeypatch):
    p = tmp_path / "plans.json"
    p.write_text(json.dumps({"_how": "x", "plans": [{"slug": "other", "match": "other plan"}]}))
    monkeypatch.setattr(rd, "PLANS", p)
    rd.write_plans(batch); rd.write_plans(batch)
    slugs = [x["slug"] for x in json.loads(p.read_text())["plans"]]
    assert slugs == ["other", "round-two-cardio", "no-gym-power", "harder-to-hit", "guard-that-lasts"]
    assert rd.lint(batch) == []


def test_one_talking_point_per_read(batch):
    tps = rd.talking_points(batch)
    assert [t["title"] for t in tps][:2] == ["READ: cardio-a", "READ: cardio-b"]
    assert tps[0]["hooks"] == ["You run every morning and still gas in round two."]


def test_results_rank_reads_and_topics_by_what_was_kept():
    import datetime as dt
    import results as rs
    now = dt.datetime(2026, 12, 30, tzinfo=dt.timezone.utc)
    item = lambda i, plan, opening, mid, at="2026-12-20T20:00:00Z", fmt="plan read": {  # noqa: E731
        "id": i, "read": i, "plan": plan, "opening": opening, "media_id": mid, "posted_at": at, "format": fmt,
        "status": "posted"}
    items = [item("cardio-a", "cardio", "contrast", "1"), item("cardio-b", "cardio", "question", "2"),
             item("power-a", "power", "reframe", "3"), item("new", "power", "curiosity", "4", "2026-12-29T20:00:00Z"),
             item("other", "x", "story", "5", fmt="talking head")]
    metrics = {"1": {"views": 4000, "reach": 3000, "saves": 90, "shares": 30, "skip_rate": 33.0, "avg_watch_s": 9.1},
               "2": {"views": 2000, "reach": 1500, "saves": 15, "shares": 0, "skip_rate": 45.0, "avg_watch_s": 6.0},
               "3": {"views": 2500, "reach": 2000, "saves": 20, "shares": 10, "skip_rate": 40.0, "avg_watch_s": 7.0},
               "4": {"views": 900, "reach": 800, "saves": 80, "shares": 0}}
    done, waiting = rs.rows(items, metrics, now)
    assert [r["id"] for r in done] == ["cardio-a", "power-a", "cardio-b"] and waiting == ["new"]
    assert done[0]["kept_per_1k"] == 40.0
    assert [t["plan"] for t in rs.by(done, "plan")] == ["cardio", "power"]
    assert "cardio-a" in rs.report(done, waiting) and "Waiting" in rs.report(done, waiting)
    assert rs.report([], ["new"]).startswith("No plan read")


def test_every_read_shows_its_evidence(batch):
    del batch["reads"][0]["evidence"]
    assert breaks(batch, "cardio-a evidence")
    batch = rd.load("batch-1")
    batch["reads"][1]["evidence"][0]["source"] = ""
    assert breaks(batch, "cardio-b evidence")


def test_every_plan_carries_the_safety_note(batch):
    assert all("Sharp pain means stop" in p["note"] for p in batch["plans"])
