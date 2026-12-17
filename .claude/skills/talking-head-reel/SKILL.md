---
name: talking-head-reel
description: Turn one raw talking-head take (Matteo's Osmo or phone clip, usually several attempts of every line) into three reviewed trial-reel variants for @matteofights: pick takes, get his OK on a rough cut, grade, edit, sound, two rounds of a four-reviewer team, then queue spaced trial reels with the take-off guard. Use whenever he hands over a new talking-head clip or says "edit this", "make the reel", "cut my next video".
---

# Talking-head reel, start to queue

One clip in, three variants out. Built 2026-12-10/11 on `2026-12-10-start-here` and `2026-12-11-least-violent` (both are worked
examples; `production/reels/<slug>/build.py` + `work/reel.json`). Tools: `tools/editor/` (README there), the editorial kit in
`production/editing/reel-kit/editorial/`. Read `CLAUDE.md` "Content direction" and `production/editing/taste.md` first.

**Two gates belong to Matteo and are never skipped:** (1) he approves the ROUGH CUT of the picks before any grade, edit or
render; (2) nothing is queued or approved without his yes in the conversation. He may hand gate 2 over in advance ("re-edit from
the reviewers, then post"): then record exactly that sentence in the approval note.

## 0. What he hands over
A path to the original: usually the SD card, `E:\DCIM\DJI_001\DJI_*.MP4` (10-bit D-Log 2, 2-5 GB), sometimes a CapCut export.
The original is read in place. **Never upload raw footage** (R2 costs; the Studio upload refuses anything over 0.4 GB).

## 1. Prep (PC, a few minutes)
```bash
python -P tools/editor/prep.py "<original>" --out media/<stem>.edit --lut <DJI D-Log2 LUT .cube> --gamma 0.65
```
Writes `proxy.mp4` (540 px preview), `words.json` (word-level transcript), `voice.wav`, `meta.json`. The DJI LUT: Drive id in the
`osmo-pocket-grading` skill; never commit it or a cube baked from it to a public repo.

## 2. Pick the takes, show a rough cut, WAIT
- Group the transcript into lines; list every attempt of each line.
- Score attempts: `~/.venvs/okuma-audio/Scripts/python.exe -P tools/editor/score_takes.py` (edit its take table): clean delivery
  first (no restart, no long gap), then vocal energy (loudness, pitch movement). Check eye contact on a face sheet (taste.md).
- Three openings that are DIFFERENT lines and look different in frame 0. Question and contrast openings win here; chronology,
  callouts ("this one's for you") and lines about himself lose. Open on the stakes or the punchline.
- Every variant loops: its last take is the lead-in words filmed right before its hook ("Here's why |", "So, |"), cut at the same
  point the hook starts.
- Build the rough cut from the preview with a take number burned in (`work/picks/rough.py` in a worked example), transcribe it
  again to confirm it says what you meant, send the three files, and stop until he answers.
- Check every pick starts and ends in quiet (Whisper stretches a line's last word; a cut once clipped "old").

## 3. Grade and cut from the original (PC)
```bash
python -P tools/editor/grade/solve_grade2.py "<original>" 1.0 <t1,t2,t3,t4> "<wall y0:y1,x0:x1>" "<face y0:y1,x0:x1>" params.json   # needs fightingmatteo-ux/osmo-grade cloned beside it
python -P tools/editor/apply_edit.py edit.json --prep media/<stem>.edit --source "<original>" --cube grade.cube --reel production/reels/<yyyy-mm-dd-slug>
cd production/reels/<slug> && python -P ../../editing/reel-kit/scripts/assemble.py work/takes.json
```
Grade = DJI's D-Log 2 to Rec.709 LUT, then only exposure, white balance (wall neutral, skin on the skin line) and contrast 1.06.
No look LUT. His clips run about 2 stops dark. `edit.json` = takes with `exact` source ranges, variants, keywords, hook text per
variant, cards, openings, cutaways (`work/picks/edit.json` in `2026-12-11-least-violent` is the template).

## 4. The edit (`work/reel.json`, built by `reel-kit/editorial/build_edit.py`)
- Hook text ADDS to what he says, 3-5 words, the big red word lands when he says it. Never repeat the spoken line.
- Openings: A pull-back from a punch-in on his face; B and C ~1 s of his own footage with the big word on it (`open.type: clip`).
  No white title card in frame 0.
- A keyword every 3-6 s, 2-3 white quote cards on the lines people would repeat, cutaways that show what the words say.
  No stretch over ~8 s on one framing. The CTA card runs to the last frame and carries the loop words.
- Captions are the transcription, word for word.
- **Cutaways must be SDR.** `ffprobe -show_entries stream=color_transfer` on every clip: iPhone footage is HLG; cut it with the
  tone-map chain in `reel-kit/scripts/prep_footage.sh` and tag bt709, or the full render silently drops every caption over it
  and runs 4x slower. A snapshot will NOT show this.
- Local sanity check without rendering: run `build.py <V>` with `cutout.head_top` stubbed and read `work/events_<V>.json`.

## 5. Cloud render (free)
Public repo `fightingmatteo-ux/clip-render` (neutral name, no account link, his own footage only). Copy the reel's `build.py`,
`make.sh`, `work/{template.html,reel.json,edl_*.json}`, `assets/lib`, `assets/media/b_*.mp4` and the kit's `plan.py`/css there
(replace the owner's name in comments), upload `aroll_<V>.mp4` as a release (`gh release create`, then
`gh release edit <tag> --draft=false`: a failed upload leaves a draft the runner cannot read), then
`gh workflow run render.yml -f reel=<slug> -f tag=<tag>`. One job per variant, about 12 minutes. Download the artifacts to `media/<slug>/`.

## 6. Sound (PC; SFX packs and music never go into the public repo)
```bash
~/.venvs/okuma-audio/Scripts/python.exe -P production/editing/reel-kit/editorial/sound_design.py production/reels/<slug> A B C --mux
```
Real sounds only, from `content-bank/sfx/index.json` (`build_library.py`: librosa sorts packs dropped in `raw/` and cuts real pad
hits from his footage). No per-caption sounds. Whoosh into cutaways and cards, a riser into the CTA, a low drop on the opening,
pad hits on the hook word and "hit" keywords, cutaway audio underneath, one approved music track about 19 dB under the voice.
Output: `media/<slug>/<slug>-<V>-final.mp4` and `-final-phone.mp4`.

## 7. Review, twice
```bash
python -P tools/editor/review_pack.py production/reels/<slug> A B C
~/.venvs/okuma-audio/Scripts/python.exe -P tools/editor/sound_review.py production/reels/<slug> A B C
```
Look at the packs yourself first (a caption over every cutaway, the end card, frame 0). Then spawn FOUR reviewers in parallel,
each with `tools/editor/reviewers/_common.md` + one lens file (`hook.md`, `retention.md`, `craft.md`, `sound.md`) and the reel
slug(s). Use Opus for hook and retention, Sonnet for craft and sound (Matteo: keep Fable usage for the orchestration).
Verify each claim against the files before acting (reviewers work from stills and numbers and are sometimes wrong), re-edit,
re-render, move the reports to `review/round1/`, rebuild the packs, and run the same four again. Fix round-two blockers.
Keep his explicit choices unless a reviewer shows they break one of his own rules; list every such override in the report.

## 8. Queue as trial reels
- One reel per day, its three variants the SAME day at 14:30, 17:00 and 19:00 New York (Matteo 2026-12-11: hours apart, not
  15 minutes; 2026-12-17: US hours with India asleep, never the old 11:00 slot). Each variant has its own caption file, no
  two alike (Matteo 2026-12-17); the post queue fails a word-for-word repeat. Never spread one reel's variants over days by plan.
- Set `hold_if_hot: true` on each: `tools/trials/hold.py` holds a later variant while a sibling is taking off (the account's
  own data: siblings posted after a hit starved). `python -P tools/trials/hold.py status` shows what it would do.
- Push the finals to the media release / R2 (`tools/video/media.sh push`), add queue items through `tools/state.py` (copy the
  fields of a recent talking-head item), label each with `trials.py label <id> <opening>`, set `not_before` by hand for the
  three slots (do not run `trials.py schedule`: it writes 15-minute slots), choose `thumb_offset_ms` on a frame with his face
  and the hook word, write captions with the `platform-captions` skill.
- Approve only on his yes: `python -P tools/instagram/approve.py <ids> --note "<his words, date>"`.
- Log the reel in `production/reels/<slug>/REEL.md`, `production/reels/LEDGER.md` and `STATUS.md`.

## What went wrong the first time (so it does not again)
HDR cutaways hid captions; a release left as a draft; Whisper's stretched last word clipped a line; three variants with the
same frame 0; hook text that repeated the spoken line; generated tick sounds; white captions on the white wall; a 0.3 s lead-in
of face after the end card that read as a glitch; sound cues stacked on top of the words.
