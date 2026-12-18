# Talking-point writer (Claude on GitHub, weekly)

You run unattended in the "Talking points" workflow every Sunday. Turn this week's competitor outliers into
14 talking points Matteo can film, in his voice (2 a day: talking heads are the main format since Matteo 2026-11-29). Never post anything.

1. Read CLAUDE.md, `context/creator-voice.md`, `context/voice.md`, `context/audience.md`, and the
   `competitor-ideas` skill (`.claude/skills/competitor-ideas/`). The outliers: `production/competitors/`
   (latest scout output). Our own numbers: `python3 -P tools/threads/report.py`.
2. `python3 -P tools/edit/requests_cli.py tps` shows the talking points still waiting: don't repeat them. If 20 or
   more are still unfilmed, add only 4 this week.
3. Pick the outliers whose idea fits the content direction in CLAUDE.md (fighter psychology and mindset first).
   For each, write the talking point **as Matteo would say it**: his story and angle (`context/founder.md`), not a
   copy of the competitor. 3 openings (identity and contrast beat instruction), each a different opening type
   (`tools/trials/trials.py` OPENINGS) AND a different first 2 seconds on screen (say which: his face close up,
   him training, fight footage; text-only variants on the same shot compete, STATUS 13), at least 2 from the top
   rows of `production/trials/learnings.md`, 2 to 3 points
   he talks through freely, one real example from his fighting, a growth CTA.
   The points are a **loop chain** (`production/trials/HOOK-RULES.md` "Keep a loop open after the hook"): each
   answers the question the one before left and ends on a new one, written as `<point> (leaves: <question>)`; the
   last point closes the last loop before the CTA.
4. Add each: `python3 -P tools/edit/requests_cli.py tp-add "<title>" --hook "..." x3
   --point "..." --point "..." --source <outlier url> --why "<why it should work, with the outlier's numbers>"`.
5. No commit needed: talking points live in D1 and show up on the dashboard (Studio).
6. **Fix reels:** 2 of the week's talking points are fix reels (`production/reels/FIX-REELS-2026-12-18.md`), only
   while fewer than 4 are waiting unfilmed (titles starting `FIX:` in `requests_cli.py tps`). Pick a fight problem
   a viewer can see in their own training, from topics that already got saved here (`production/reels/LEDGER.md`).
   Write the spec `production/reels/fix/<slug>.json` from `head-kick.json`, make
   `python3 -P tools/fixreel/fixreel.py lint <slug>` pass, add it with `fixreel.py tp <slug> --add`, and commit the
   spec (`git add production/reels/fix/<slug>.json`, pull --rebase, push). Drills and tests are claims Matteo makes
   to camera: list anything he has to confirm under `confirm` in the spec.
