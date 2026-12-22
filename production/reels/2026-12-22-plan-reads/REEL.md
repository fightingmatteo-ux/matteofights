# Plan reads, batch 1 (filmed 2026-12-22)

One DJI clip (`E:\DCIM\DJI_001\DJI_20261222191623_0121_D.MP4`, Normal colour, two full rounds of the six reads).
Each read is ONE raw take that OPENS ON THE HOOK and ENDS ON ITS LOOP WORDS (he says them right before the hook; `prep_aroll.py`
moves them to the end, the only cut). A build that left the loop word at the start was sent back. Three variants per read from that take, each with its own written hook,
position (tl, tr, tc) and hook visual. The visuals are transparent 3D diagrams floating over the full-frame take
(no split screen: he sent the first, split-screen build back on 2026-12-22). 

| Step | Command |
|---|---|
| Cut, grade, level, time the words (PC) | `python -P prep_aroll.py [read]` |
| Crop the notes screenshots to small boxes (PC) | `reads.py notes`, `notes_png.cjs`, then `python -P crop_notes.py <dir>` |
| One variant's page | `python -P build.py <read> <A|B|C>`, then `npx hyperframes@0.8.147 snapshot --at ... --describe false` to look |
| Render (free, public repo `clip-render`, workflow `reads.yml`) | copy this folder there without `prep_aroll.py`, `caption-*`, `REEL.md` and without `_how`/`source`/`prep` in reads.json; upload `assets/media/aroll_<read>.mp4` to a release; `gh workflow run reads.yml -f tag=<tag> -f jobs='["power-a:A",...]'` |

State 2026-12-22: power-a and power-b rendered (public repo run 51087198282, release `reads-2`), checked (cut sheets,
subtitles against the audio, loop twice, eyes by hand) and QUEUED as one hook test, `read-no-gym-power`, approved by
Matteo in chat 2026-12-22 ("Yeah run those but maybe spread em out over a couple days since we are doing hook variations"):

| Day (New York) | 14:30 | 17:00 |
|---|---|---|
| 22 Dec | power-a A: TRAIN THIS INSTEAD, bench press figure | power-b A: WAKE YOUR HIPS UP, arm punches |
| 23 Dec | power-a B: WHY LIFTERS PUNCH SOFT, barbell | power-b B: IT'S NOT YOUR ARMS, curls |
| 24 Dec | power-a C: BIG CHEST, WEAK PUNCH, bench press on his head | power-b C: WHERE POWER REALLY STARTS, heavy bag |

Queue ids `2026-12-22-read-power-<a|b>-<A|B|C>`, files of the same name + `-phone.mp4` on the media release and R2.
Spreading one set over days goes against "never spread one reel's hooks over days" (CLAUDE.md); he chose it for this
test, and `hold_if_hot` is on every item. The 24 h verdict comes after the last post, so variant A has had two more
days than C: read the numbers at equal age before calling it.
cardio-a, cardio-b, feet-a, guard-a: built the same day, three variants each (public repo runs 51096493876 and
51100826139, release `reads-3`), checked the same way, and QUEUED and approved after he saw them ("these can be the
first ones", then "keep the cadence at around 3 to 5 trials a day ... optimized on USA post times"):
cardio-a 14:30 and cardio-b 17:00 NY on 25, 26, 27 Dec (set `read-round-two-cardio`); feet-a 14:30 and guard-a 17:00 NY on
28, 29, 30 Dec (sets `read-harder-to-hit`, `read-guard-that-lasts`); variant A, B, C by day. A listicle follows at 18:30 NY
every day from 22 to 30 Dec (nine picked from the ledger for their hooks).
Takes: cardio-a round 1 (the restart), cardio-b round 1 (he says "round one of sparring", not "one round"), feet-a
round 1, guard-a round 2. "Variations" to him = a different written hook and a different visual hook on screen.

Known: `tools/editor/gaze.py` needs `--up 0.10 --down 0.09` at this camera position, and `--check` still flags his
blinks and the days line (chin down while he counts, eyes on the lens): look at the flagged seconds in the original.
`tools/editor/prep.py` never writes proxy.mp4 (the filter is built and not run).
Captions: variant A uses `caption-<read>.txt` from `reads.py captions`; B and C have their own files here.
Before posting: `reads.py plans batch-1 --write` and commit `docs/plans/plans.json`, or the comment-PLAN DM has nothing to send.
Automation checked 2026-12-22: the four batch-1 plans are live on matteofights.me/plans/plans.json and equal the batch; the webhook's own rule
(first plan whose `match` is in the caption) sends all six power captions to `no-gym-power` and to no other plan; no caption first line repeats one in the queue.
Not tested end to end: a real comment and DM.
