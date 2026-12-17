# Layered kit: the edit happens in the space around him

The talking-head look from the @viashaan reference (`content-bank/references/2026-12-17-viashaan-claude-edit.md`,
Matteo 2026-12-17: "this is the level of editing I want"). **Status: a test, not the default.** The editorial kit
(`../editorial/`) stays the approved look until Matteo says this one replaces it. Worked example:
`production/reels/2026-12-17-layered-look/` (`build.py` is the whole edit, in story order).

The idea in one line: he is cut out of his own footage in every frame, so type and graphics can sit **behind** him or
**in front** of him, and everything is placed against his face and hair as they move.

## The stack (back to front, all inside the camera)

| Layer | What |
|---|---|
| A-roll | the take as filmed |
| Wall | `world("dark")`: the wall falls to black with a soft pool of light that follows him. `page()`: a flat page |
| Back | type and graphics behind him (his hair covers them) |
| **Him** | the cut-out (`fg_<V>_full.webm`). On a silhouette page it is turned black |
| Front | type and graphics in front of him |
| Cutaways, then Top | b-roll, and the captions that run over it |

## Building blocks (`layered.Reel`, see `layered.py`)

| Call | What it makes | Use it when |
|---|---|---|
| `world(t, "light" / "dark")` | switches the wall | a new act of the story. Type colour follows it (`ink(t)`) |
| `page(t0, t1, bg, silhouette)` | paper / ink / red page, him as a black shape or in colour | the 2 or 3 lines that carry the reel (replaces the white quote card) |
| `text(lines, t0, t1, layer, anchor, ...)` | words that come in on the voice, each with its own face, size, colour, effect | any authored line. Big word in `layer="back"` with `valign="bottom", y=+100..150` tucks its lower part behind his hair |
| `captions(words, keys, until)` | the transcription as short phrases pinned above his hair, turned slightly left / right | everything that has no authored type |
| `orbit(words, t1)` | words that circle his head, behind his hair on the far side | once or twice a reel, where the words mean it (a thought going round) |
| `ribbon(t0, t1, path, front)` | a band that runs behind him and in front of him, draws itself on | once a reel at most |
| `raw()` + `tween()` + `set()` | anything else (reticle, dashed frame, strike line) | see the worked example |
| `punch(t)`, `flash(t)`, `sfx(name, t)` | camera hit, white flash, a sound from the editorial kit | on the word |

Anchors: `hair` = (centre of his face, top of his hair), `face` = (centre of his face, eye line), `frame` = fixed.
Effects for a word: `focus`, `deep`, `slam`, `rise`, `drop`, `jab`, `shrink`, `type`, `through`, `none`.
Faces: `sans` Geist, `serif` Instrument Serif italic, `mono` Geist Mono (all OFL, in `fonts/` and `../editorial/fonts/`).

## Make one

```bash
cd production/reels/<slug>            # needs assets/media/aroll_<V>.mp4 and work/edl_<V>.json (assemble.py)
python3 -m venv .venv && .venv/bin/pip install -q onnxruntime numpy opencv-python-headless
curl -sSL -o rvm.onnx https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx
curl -sSL -o yunet.onnx https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
K=../../editing/reel-kit
.venv/bin/python $K/editorial/cutout.py assets/media/aroll_A.mp4 assets/media/fg_A_full.webm --model rvm.onnx --wall --key-below 1150
.venv/bin/python $K/layered/track.py assets/media/aroll_A.mp4 assets/media/fg_A_full.webm work/track_A.json --edl work/edl_A.json --model yunet.onnx
.venv/bin/python -P build.py && npx --yes hyperframes@0.8.147 check
npx --yes hyperframes@0.8.147 snapshot --at <every beat> --no-end --describe false      # read the sheets before any render
npx --yes hyperframes@0.8.147 render -q standard -w 4 -o ../../../media/<slug>/<slug>-A.mp4
```
Cut-out: about 0.5 s a frame on 4 CPUs (a 45 s take: 11 minutes). Track: 30 s. Both run once per variant.

## Rules learned on the first test (2026-12-17)

- **`--wall`** is for his white-wall set: hair edges are cleaned against the wall's own colour, so no pale haze shows
  around his curls on the dark wall. **`--key-below <row>`**: below that row anything much darker than the wall counts
  as him. Without it the bag he holds comes out half see-through (patchy on a silhouette page). Set the row just above
  the highest point of what he holds. Check one frame on a dark background before the full run.
- **Text over his hair must contrast with his hair.** Dark type in front of dark curls disappears: in the light room
  the orbit's near side passes ABOVE his hair (`ry` negative), in the dark room it may pass over it in white.
- **Frame 0 is the thumbnail:** a word that is up at 0 s uses `fx="none"` (a set, not a fade), and the opening punch-in
  stays small enough to keep the hook text in frame.
- **The camera push moves everything up.** Keep type below about y 230 (A-roll pixels) and let pages sit at the base
  framing (the worked example builds the camera last, around the pages).
- **Giant words must be measured, not guessed:** Geist 800 capitals run about 0.68 em a letter (W wider). NEVER fits
  at 285 px, FOLLOW at 225 px.
- **Captions over a cutaway go in the `top` layer** (the cutaway sits above him and above the front layer).
- **Style strings go inside `style="..."`:** font names in single quotes, or the whole style is dropped silently and
  every word renders tiny in the default face.
- Sound here is the editorial kit's generated set as a placeholder. The real pass is `reel-sound-design` on the PC.
- **Read the render frame by frame before anyone sees it** (Matteo, 2026-12-17: "a little bit glitchy in some parts"). Ten
  frames around every cut and every effect, as contact sheets. What it found on the first reel: one stray frame of another
  fight at the head of a clip; smeared frames from the whip transitions (two of them his face); pages that opened on an empty
  black frame before their text arrived; every "slam" word showing one oversized frame; a flash that turned the whole frame
  grey. Whips are now off by default, slams land without the oversized frame, and a page's first word is up on its first frame.
- **Anything anchored on his hair is centred on his head, not on the frame.** He often sits right of centre (x 585 in the Loma
  take): a 1000 px row centred on him ran off the right edge. Measure the row against `track_<V>.json` (`x`, `l`, `r`), or
  anchor wide rows to the frame.
- **The eye-contact map is a filter, not the last word.** Look at the first and last 12 frames of every face shot one by one:
  his eyes take 2 to 7 frames to come up from the script, and the map's padding lets those frames through.
- **A small source clip goes in a window on ink**, never full screen (his 360x640 sparring clip: 16:9 window at 2.45x, words
  above and below it). Fetch his Drive clips with the repo's "Fetch video" job (`tools/video/README.md`); cloud sessions
  cannot reach Drive.

