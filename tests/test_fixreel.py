import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools" / "fixreel"))
import fixreel as fx  # noqa: E402


@pytest.fixture
def spec():
    return copy.deepcopy(fx.load("head-kick"))


def test_every_spec_in_the_repo_passes():
    for s in fx.slugs():
        assert fx.lint(fx.load(s)) == [], s


def breaks(spec, word):
    return [b for b in fx.lint(spec) if word in b]


def test_label_hook_is_refused(spec):
    spec["openings"][0]["say"] = "How to throw head kicks."
    assert breaks(spec, "A hook")


def test_long_hook_is_refused(spec):
    spec["openings"][0]["say"] = "Your kick stops at the chest every single time and it is really not your technique."
    assert breaks(spec, "A hook: 16 words")


def test_text_that_repeats_the_spoken_hook_is_refused(spec):
    spec["openings"][0]["text"] = "NOT YOUR TECHNIQUE"
    assert breaks(spec, "A text: repeats")


def test_three_openings_must_look_different(spec):
    spec["openings"][1]["frame0"] = "training"
    assert breaks(spec, "frame 0 must differ")
    spec["openings"][1]["frame0"] = "test"
    spec["openings"][2]["type"] = "question"
    assert breaks(spec, "three different opening types")


def test_loop_chain_needs_every_question(spec):
    del spec["drills"][0]["leaves"]
    assert breaks(spec, "drill 1: needs leaves")


def test_ask_and_captions_carry_the_match_phrase(spec):
    spec["ask"] = "Comment PLAN and I'll send you the full system."
    assert breaks(spec, "ask:")
    spec = fx.load("head-kick")
    spec["captions"]["B"] = spec["captions"]["B"].replace("head kick plan", "routine")
    assert breaks(spec, "caption B: must contain")


def test_captions_of_one_reel_may_not_be_copies(spec):
    spec["captions"]["B"] = spec["captions"]["A"].replace("Head kick stuck", "Is your head kick stuck")
    assert breaks(spec, "captions A and B")


def test_metric_units_and_dashes_are_refused(spec):
    spec["plan"]["days"][0]["items"][0][2] = "Hold a 2 kg plate \u2014 slowly."
    got = fx.lint(spec)
    assert any("metric" in b for b in got) and any("dash" in b for b in got)


def test_length_is_estimated_from_the_lines(spec):
    assert 18 <= fx.length_s(spec, spec["openings"][0]) <= 32
    spec["drills"][0]["say"] = " ".join(["word"] * 60)
    assert breaks(spec, "length")


def test_sheet_holds_only_what_he_films(spec):
    s = fx.sheet(spec)
    assert "Here's why | Your kick stops at the chest" in s
    assert "#muaythai" not in s and "leaves" not in s


def test_plan_is_written_once_per_slug(spec, tmp_path, monkeypatch):
    p = tmp_path / "plans.json"
    p.write_text(json.dumps({"_how": "x", "plans": [{"slug": "other"}]}))
    monkeypatch.setattr(fx, "PLANS", p)
    fx.write_plan(spec); fx.write_plan(spec)
    assert [x["slug"] for x in json.loads(p.read_text())["plans"]] == ["other", "head-kick"]


def test_talking_point_is_a_loop_map(spec):
    tp = fx.talking_point(spec)
    assert len(tp["hooks"]) == 3 and "(leaves: So what do I train?)" in tp["points"][0]
    assert tp["points"][4].endswith("(closes the loop)")


def test_missing_drills_lists_what_to_film(monkeypatch, tmp_path):
    b = tmp_path / "bank.json"
    b.write_text(json.dumps({"drills": {"cossack-squat": {"file": "drills/cossack.mp4"}}}))
    monkeypatch.setattr(fx, "BANK", b)
    need = fx.missing_drills()
    assert "90-90-switch" in need and "cossack-squat" not in need
