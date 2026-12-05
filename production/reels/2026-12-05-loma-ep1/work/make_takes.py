"""Write work/takes.json from Matteo's 7 picked takes: python -P work/make_takes.py   (run in the reel folder)

Ranges are seconds inside each take's own clip (so they read against the raw files); offsets.json moves them into
the joined master (prep_master.py). Matteo picked the takes himself (2026-12-05), so there is one take per line.
"""
import json

OFF = json.load(open("work/offsets.json", encoding="utf-8"))
CLIP = {
    # 0058: false start ("Four opponents. Sorry guys") until 5.2 s. Clean run from 6.40. The loop: close and hook are
    # one sentence, cut at 11.08 (0.30 s after "question", 0.18 s before "why"), so the replay is unbroken audio.
    "closeJ":   ("0058", 6.25, 11.08),
    "hookJ":    ("0058", 11.08, 17.15),
    "pivot":    ("0064", 1.80, 10.25),
    "ask":      ("0066", 1.48, 7.90),
    # 0071: false start with a swear until 9.2 s. Clean run 10.06-18.00.
    "setup":    ("0071", 9.90, 18.40),
    "setupk":   ("0071", 11.45, 18.40),   # without "Here's what sets it up." (K's hook already ends on "Here's what he did")
    "takeaway": ("0072", 0.68, 7.50),
    "reminder": ("0073", 1.05, 3.50),
    # 0076: same loop idea, cut at 5.28 (between "happens." and "Four")
    "closeK":   ("0076", 1.20, 5.28),
    "hookK":    ("0076", 5.28, 11.35),
}
takes = {k: [round(OFF[n] + a, 3), round(OFF[n] + b, 3)] for k, (n, a, b) in CLIP.items()}
cfg = {
    "src": "../../../media/2026-12-05-loma-ep1/raw.mp4",
    "words": "work/words.json",
    "speed": 1.0,
    "takes": takes,
    "variants": {
        "J": ["hookJ", "pivot", "ask", "setup", "takeaway", "reminder", "closeJ"],
        "K": ["hookK", "setupk", "ask", "pivot", "closeK"],
        "M": ["hookJ", "pivot", "ask", "closeJ"],
    },
    "why": {
        "takes": "Matteo picked one take per line himself (Drive input, 7 clips, 2026-12-05)",
        "J": "answer first: the pivot (the answer to the hook) lands at 6 s; ask right after it; loop close last",
        "K": "stakes first: stool opening, setup, ask before the payoff, pivot, loop close; takeaway and reminder out "
             "so 'Keep that up' follows the pivot directly",
        "M": "short: J without setup, takeaway and reminder (25.8 s). Tests whether a shorter reel holds more people to the "
             "ask and the loop; opens on the pivot shot itself so the first 2 s differ from J on mute",
        "speed": "1.0: any time-stretch made his voice sound robotic (assemble.py)",
    },
    "fix": {},
}
json.dump(cfg, open("work/takes.json", "w", encoding="utf-8"), indent=1)
for k, v in takes.items():
    print(k, v, round(v[1] - v[0], 2))
