# Lomachenko breakdown, recut (2026-12-17), variant R

**Nothing here is queued, scheduled or posted.** A recut of `../2026-11-20-loma-3open` variant H
(https://www.instagram.com/reel/DgYUoj6h9EP/: 12,735 views at 24 h, 292 saves, 108 shares, 2 comments) from the
same raw take. No new filming, no generated voice.

Matteo, 2026-12-17: "Recut this reel, try to get more comments for the next episode. There's way too many times you
can see me visibly look at the script. Change the effects, keep the cool b-roll, make 100% sure there's not a single
moment where my face is on screen and I'm not looking directly at the camera." Then: "the best, most engaging reel
we've ever made, highest retention and sound design, most shareable and commentable." Then: "draw some diagrams on
the fight footage, but it has to be perfect", and "if you overlay me training, pick a clip where I look like I know
what I'm doing".

## What changed against H, and why

| | H (posted) | R (this cut) | Why |
|---|---|---|---|
| Length | 44.0 s | 38.3 s | |
| Hook | fight footage 3.3 s, then his face | all fight footage, same first frame and question | a fifth of the audience left in the 2 s after his face came in (`../2026-12-05-loma-ep1/REEL.md`) |
| Order | One, Two, "the third one...", Three (pivot), stools, ask | side step, **stools**, **pivot**, takeaway, ask | the pivot (the answer to the hook) now lands at 17.7 s, not 25.7 s; "Four guys in a row quit on their stools" is the mid-reel hook |
| Cut | | "Two" (8.8 s), "The third one is why...", the spoken "One," and "Three,", 0.4 s of silence after "front foot" | "Two" left no question open and the curve stepped down where it started; with it gone the numbers count nothing |
| New line | | "So if your feet ever feel stuck, stop drilling punches, drill your steps after your punches." | the line people send |
| Ask | "Comment the fighter you want to see next..." at 38.9 s, the plan cut out of it | the ask as filmed, uncut, at 30.8 s: "Comment plan and the fighter you want to see next. I'll send you the plan for this one and the most asked for fighter gets the next episode." | a keyword with a real deliverable got 41 comments on about 2.3k views on this account; a bare "name a fighter" got 2 on 12.7k |
| His face | reading the script for most of it | 7.4 s on screen in four shots, every frame on the lens | his rule. `tools/editor/gaze.py` maps the take; `build.py` refuses to build a face frame outside the map; `gaze.py --check` scans the finished render; and the first and last 12 frames of every face shot were looked at one by one (three shots started 2 to 7 frames early, with his eyes still coming up: moved) |
| His training | none | two clips he picked himself: bag work, and sparring | Matteo 2026-12-17. The Chaiya pad work and the rooftop shadowboxing the editor tried were both turned down |
| Look | editorial kit | layered kit: type behind his head, black pages, the vote page, the plan's five days | `production/editing/reel-kit/layered/README.md` |
| Footage | cutaways | the same Pedraza footage, plus **the board**: the hook's overhead shot again, wide, held steady, with drawings | below |
| Sound | generated ticks and tones, piano bed | real sounds only + the approved drum track; the music drops out for the stools line and comes back on PIVOT | `layered/mix.py`, cue sheet `work/sound_R.json` |

Two reviewers read the plan before the build (retention; comments and sends), and four reviewed the first render
(hook, retention, craft, sound): `review/round1/`. What round 1 changed: "Monday to Friday" cut (it opened a loop only
the ask closed), the hit burst and flash off the board (the point of contact cannot be read at that size), the ring
leaves once the shoe is hidden, labels up before their words, a livelier clip under "against Lomachenko", the soft
close-up of feet out, fewer and better-placed sounds. Then Matteo's frame-by-frame note ("a little bit glitchy"): the
whip transitions are gone (they smeared whole frames), slam words no longer flash one oversized frame, pages have
their words up on their first frame, and one stray frame of another fight at the start of a clip is cut.

## The edit, beat by beat

| When | He says | On screen |
|---|---|---|
| 0.0 | Why do good boxers look completely lost against Lomachenko? | H's first frame (overhead, Pedraza turning to find him), the question, then Lomachenko and Pedraza squared up, LOMACHENKO |
| 5.2 | he never steps straight back. When you punch, he steps to the side, so after his combo, he's standing where your punches won't catch him. | Pedraza footage. "straight back", "side." Tag: "that's not why they quit" |
| 13.4 | Four guys in a row quit on their stools against him. | footage until 13.9, then **his face, on the lens.** QUIT behind his head. Music out. Then a black page: *why?* |
| 17.7 | the pivot. He lands, | **his face, on the lens.** PIVOT behind his head |
| 18.8 | then pivots around his front foot. | **the board.** Freeze at 19.3: a red ring draws on Lomachenko's front shoe, labelled FRONT FOOT, and follows it through the pivot |
| 21.0 | Now he's at your side and you have to turn to find him. | second freeze (20.4 to 23.95): AT HIS SIDE over Lomachenko, a dashed arrow where Pedraza is LOOKING, a red arc for the turn he HAS TO make |
| 23.9 | While you're turning, he's already punching. | the footage runs on: the right hand lands at 24.35 (two real pad hits, no drawing on it) |
| 25.5 | So if your feet ever feel stuck, | **his own bag work** (Drive `1vj6GxY8...`, 50.55 s): long lead hand, step, high kick, right hand |
| 27.4 | stop drilling punches, | **his face, on the lens.** "punches" struck through; top line: SEND THIS TO THE GUY WHO BACKS UP STRAIGHT |
| 28.8 | drill your steps after your punches. | **his own sparring** (Drive `1K-Cxh09...`, 2.12 s) in a window: his jab lands, he steps out of range in his stance. STEPS above it |
| 30.8 | Comment plan and the fighter you want to see next. | black page: comment PLAN + YOUR FIGHTER. TYSON? KHABIB? USYK? or name yours. MOST NAMED = NEXT EPISODE |
| 34.4 | I'll send you the plan for this one and the most asked for fighter | **his face, on the lens.** FREE. behind his head, "the plan, in your DMs.", the plan's five days |
| 36.5 | gets the next episode. | end card over the hook's first frame, held: the replay starts from the same picture |

## Edit-style variants (trial set `loma-recut`)

Matteo, 2026-12-17, after R: "I really like that... create some variations as well" and then "I didn't want you to build
variations with different hooks. I just meant different editing styles to test. And the retention" (with H's retention
graph: half the viewers gone by about 6 s, a second step down when the ask starts, `work/source/`, not in git). He picked
three styles from four offered (the fourth, clean and minimal, was not picked). Same take, hook, words, footage and sound.

| | Style | What changes against R | Tests |
|---|---|---|---|
| R | layered (approved) | | |
| C | big captions | two or three words at a time, Geist 800 capitals with an outline, the word being said lit red, small punch-ins on his face; no serif lines, nothing behind his head, no strike-throughs, no day tiles | whether louder captions hold the first 6 s |
| N | footage never stops | the "why?" page sits on Lomachenko v Marriaga (one of the four who quit on the stool), the vote page on the overhead Pedraza shot running on, both darkened | the step down when the ask starts |
| D | drawings from frame 0 | a red ring on Lomachenko's front shoe and "WATCH HIS FRONT FOOT" on the first frame; the ring follows the shoe (tracked in that shot, `work/track_hook_shoe.py`) and leaves at 0.77 s, when Pedraza's leg hides it | whether showing the analysis at once keeps people |

D was offered with arrows on the side step as well. The two side-step clips follow him tightly and his feet sit under
Instagram's buttons, so an arrow there could not be placed exactly: left out.

Two other openings he filmed ("Most people drill punches. Lomachenko drilled his feet." and "Four opponents in a row quit on
their stools against Lomachenko. Here's what he did to them.") were assembled and dropped when he said styles, not hooks.

Renders: `make.sh` on the cloud render machine (the "Submit render" workflow, run on this branch), after `work/precut.sh`
has rebuilt the clips, the a-roll and the cut-out from the media release. Outputs `media/<slug>/<slug>-<V>.mp4` and
`-phone.mp4` with the final sound, copied to the media release and R2.

## The board (the drawings on the fight footage)

`work/build_board.py`. The shot is `yt-loma-angles-footwork.mp4` 182.60 to 185.02 s, the same moment as the hook, in
a 4:5 window so both men and the canvas between them are in view and nothing sits under Instagram's buttons.
- **Held steady:** the camera's slow pan (about 90 px over the shot) is measured on the ring logo in every frame and
  taken out, so a mark on the canvas stays on that spot of canvas.
- **The ring follows the shoe:** his front shoe is tracked by its colour in every frame (found in 47 of 64 frames up
  to the second freeze; the rest are the frames where Pedraza's leg hides it, and the ring holds). Checked on a strip
  of every third frame.
- **Which foot:** he is southpaw and faces the camera; the shoe between Pedraza's feet is his lead foot. It stays
  planted from 182.7 to 183.45 s while he turns out. The rear foot is the one on the logo.
- **Drawings on the second freeze** are placed from a measured still (`work/board_B.jpg`): Pedraza's back is to the
  camera, Lomachenko stood in front of him 0.6 s earlier and is now level with his right shoulder.
- **What is the editor's reading, not a measurement:** the direction of the "looking here" arrow (straight up the
  screen, the way Pedraza's shoulders face). A boxing eye should confirm it before this posts.

## Not done / for Matteo

- **Nobody has listened to it.** The mix is measured (`review/R_sound.md`: -14.2 LUFS, true peak -3.5 dBTP, no second
  where the rest comes near his voice), not heard.
- **Eye contact, as checked on the finished file:** 222 frames (7.4 s) show his face; none is off the lens by the scan's
  own thresholds. Its padded gate still marks the first four frames after two cutaways (13.90 and 27.37 s); those eight
  frames were looked at one by one and he is on the lens in all of them.
- **Second review round not run yet.** Round 1 reviewed the first render. This cut went to Matteo first, because he was
  changing the footage; the second round of four runs on the cut he OKs.
- **The three names** (Tyson, Khabib, Usyk: a plan exists, no episode yet) are a suggestion. Say if you want others.
- **"Episode 2":** the reel says "next episode" (his words). The caption says "episode 2" because the DM bot looks
  for that exact phrase. If the next one will not be called episode 2, the bot's phrase has to change with it.
- **Pinned comment and first reply:** `PINNED-COMMENT.md`. Caption: `caption-R.txt`.
- **The sparring clip is a small file** (360x640): it plays in a window at 2.45x, never full screen. A bigger copy of
  it, if one exists, would look better. His sparring partner is in the shot; the cut ends before the partner covers
  his face.
- **One variant.** A trial set needs three openings that look different in frame 0. This is the full cut with H's
  winning opening; two more openings are quick to make from it once this one is approved.
- **It is a recut of a reel that already went out.** Instagram may hold back reach on repeated content
  (`production/trials/HOOK-RULES.md`). Not verified for a recut with a new structure.

## Make it
```bash
bash work/precut.sh                       # cutaways + the board (sources from the media release into media/loma-src/ and media/own/)
python3 -P ../../editing/reel-kit/scripts/assemble.py work/takes.json R
.venv/bin/python ../../editing/reel-kit/editorial/cutout.py assets/media/aroll_R.mp4 assets/media/fg_R_full.webm --model rvm.onnx --fgr
.venv/bin/python ../../editing/reel-kit/layered/track.py assets/media/aroll_R.mp4 assets/media/fg_R_full.webm work/track_R.json --edl work/edl_R.json --model yunet.onnx
.venv/bin/python -P build.py              # stops if his face is off the lens, a second has no caption, or a cutaway is HDR
npx --yes hyperframes@0.8.147 render -q standard -w 2 -o ../../../media/2026-12-17-loma-recut/2026-12-17-loma-recut-R.mp4
.venv/bin/python ../../editing/reel-kit/layered/mix.py . R --mux
.venv/bin/python ../../../tools/editor/gaze.py ../../../media/2026-12-17-loma-recut/2026-12-17-loma-recut-R-final.mp4 work/gaze_render.json --model face_landmarker.task --check
```
