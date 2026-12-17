"""Add the Loma recut trial set (R, C, N, D) to the queue through tools/state.py. Run from the repo root on master."""
import sys
sys.path.insert(0, "tools")
import state  # noqa: E402

SLUG = "2026-12-17-loma-recut"
HOOK = "Why do good boxers look completely lost against Lomachenko?"
SLOTS = [("R", "2026-12-18T16:00:00Z", "11:00", "approved cut: layered look"),
         ("C", "2026-12-18T17:30:00Z", "12:30", "big captions"),
         ("N", "2026-12-18T19:30:00Z", "14:30", "footage never stops (no black pages)"),
         ("D", "2026-12-18T21:00:00Z", "16:00", "drawings from frame 0")]
approved = set(sys.argv[1:])          # variant letters Matteo said yes to, e.g. R
for i, (v, nb, ny, style) in enumerate(SLOTS):
    qid = f"{SLUG}-{v}"
    item = {"id": qid, "reel": SLUG, "variant": v, "format": "talking head", "strategy": "MANUAL", "trial_set": "loma-recut",
            "length": "full", "thumb_offset_ms": 300, "min_gap_hours": 2.5 if i == 0 else 1.0, "crosspost_to": [],
            "video_asset": f"{SLUG}-{v}-phone.mp4", "caption_file": f"production/reels/{SLUG}/caption-R.txt", "hook": HOOK,
            "opening": "question", "edit_style": style, "hold_if_hot": True, "approved": v in approved, "status": "queued",
            "not_before": nb, "slot_note": f"edit-style test, same hook, same day: 2026-12-18 {ny} NY; hold_if_hot"}
    if v in approved:
        item["approved_note"] = "Matteo: yes in chat 2026-12-17 ('I really like that... schedule it already. You can post it as a trial reel.')"
    if state.get("queue", qid):
        sys.exit(f"{qid} is already in the queue")
    state.put("queue", qid, item)
    print(qid, nb, "approved" if v in approved else "waiting for his yes")
