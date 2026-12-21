# Round 2: re-cut 2026-12-17-loma-recut-R 5 ways

Round-1 winner of `loma-recut` (question opening): "Why do good boxers look completely lost against Lomachenko?"
Numbers at 24 h: skip rate 33.3%, avg watch 12.6 s, 14349 views. Main leak: **middle** (people stay for the hook, then leave around 12.6 s).

Before cutting, check for Matteo's retention note (Studio revision on this reel, or an upload with the note `retention <id>`). If he sent drop-off times, `cut-the-dip` and `faster` work on those exact seconds.

Five cuts, one per variant, everything else unchanged so the test reads clean:

- A: `cut-the-dip`: remove the beat where viewers leave (retention note, or the point at avg watch)
- B: `faster`: tighter: every pause out, jump cuts, b-roll every 2-3 s through the middle
- C: `shorter`: under 20 s: hook, the one point that matters, payoff
- D: `payoff-first`: flash the payoff (the KO, the result) in the first 2 s, then rewind into the story
- E: `trim-open`: start on the first strong word: cut breaths, 'so', the walk-in (skip rate is the leak)

Queue ids `2026-12-17-loma-recut-R-r2-<letter>`, label each with `trials.py label <id> <edit> --parent 2026-12-17-loma-recut-R`, then `trials.py schedule loma-recut-r2 <next free day>`.
