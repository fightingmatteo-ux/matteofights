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
6. **Plan reads** (`production/reels/PLAN-READS-2026-12-18.md`): when fewer than 4 talking points titled `READ:`
   are waiting (`requests_cli.py tps`), write the next batch, `production/reels/reads/batch-<n>.json`, from
   `batch-1.json`: 4 topics, 6 reads. Topics come from the numbers: `python3 -P tools/planreel/results.py` ranks
   the reads already posted; keep the best topic with two new hooks, drop the worst, fill the rest from the
   problems people saved or sent most in `production/reels/LEDGER.md`. Every read needs its free plan in the same
   file, each day a real session of 4 to 6 exercises with sets and reps, no equipment beyond what a home has. Make
   `python3 -P tools/planreel/reads.py lint` pass, add the reads with `reads.py tp <batch> --add`, commit the batch
   file (`git add production/reels/reads/`, pull --rebase, push). Before any of that, research every claim a read
   makes and fill its `evidence` (claim, source, strength): a claim with no source found comes out of the script, a
   tendency is said as one ("usually", "one reason"), and the workouts stay inside normal volume (jumps about 80 to
   100 foot contacts a session at most, 48 h between jump days). The workouts are Matteo's to approve: say in the
   Telegram note that the new batch has plans to read.
