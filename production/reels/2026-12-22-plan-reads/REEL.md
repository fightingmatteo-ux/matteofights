# Plan reads, batch 1 (filmed 2026-12-22)

One DJI clip (`E:\DCIM\DJI_001\DJI_20261222191623_0121_D.MP4`, Normal colour, two full rounds of the six reads).
Each read is ONE raw take that OPENS ON THE HOOK and ENDS ON ITS LOOP WORDS (he says them right before the hook; `prep_aroll.py`
moves them to the end, the only cut). A build that left the loop word at the start was sent back. Three variants per read from that take, each with its own written hook,
position (tl, tr, tc) and hook visual. The visuals are transparent 3D diagrams floating over the full-frame take
(no split screen: he sent the first, split-screen build back on 2026-12-22). Nothing is queued or posted.

| Step | Command |
|---|---|
| Cut, grade, level, time the words (PC) | `python -P prep_aroll.py [read]` |
| Crop the notes screenshots to small boxes (PC) | `reads.py notes`, `notes_png.cjs`, then `python -P crop_notes.py <dir>` |
| One variant's page | `python -P build.py <read> <A|B|C>`, then `npx hyperframes@0.8.147 snapshot --at ... --describe false` to look |
| Render (free, public repo `clip-render`, workflow `reads.yml`) | copy this folder there without `prep_aroll.py`, `caption-*`, `REEL.md` and without `_how`/`source`/`prep` in reads.json; upload `assets/media/aroll_<read>.mp4` to a release; `gh workflow run reads.yml -f tag=<tag> -f jobs='["power-a:A",...]'` |

State 2026-12-22: power-a and power-b rendered as overlays, loop words last (run 51087198282, release `reads-2`), six files in
`media/2026-12-22-plan-reads/read-<read>-<V>-phone.mp4`, checked (cut sheets, captions against the audio, loop twice,
eyes by hand). Waiting for Matteo's yes. cardio-a, cardio-b, feet-a, guard-a: takes picked
(`media/plan-reads-2026-12-22/picks.json`), not built; they need their own 3D scenes in `assets/scenes.js` and a
`reads.json` entry each.

Known: `tools/editor/gaze.py` needs `--up 0.10 --down 0.09` at this camera position, and `--check` still flags his
blinks and the days line (chin down while he counts, eyes on the lens): look at the flagged seconds in the original.
`tools/editor/prep.py` never writes proxy.mp4 (the filter is built and not run).
Captions: variant A uses `caption-<read>.txt` from `reads.py captions`; B and C have their own files here.
Before posting: `reads.py plans batch-1 --write` and commit `docs/plans/plans.json`, or the comment-PLAN DM has nothing to send.
Automation checked 2026-12-22: the four batch-1 plans are live on matteofights.me/plans/plans.json and equal the batch; the webhook's own rule
(first plan whose `match` is in the caption) sends all six power captions to `no-gym-power` and to no other plan; no caption first line repeats one in the queue.
Not tested end to end: a real comment and DM.
