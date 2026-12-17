# Cockpit editor (built 2026-12-10)

Matteo cuts and picks text himself. The editor lets him do it in the cockpit **without uploading the raw footage**
(an Osmo original is ~4 GB; R2 storage costs money and the Studio upload runs through 50 MB parts to R2).
Only a ~2 MB preview and a small `edit.json` ever leave the PC. Nothing here posts, schedules or queues anything.

1. **On the PC, once per clip:** `python -P tools/editor/prep.py "C:/path/original.mp4"` writes `<stem>.edit/` next to
   the original: `proxy.mp4` (540 px preview), `words.json` (word-level transcript), `voice.wav`, `meta.json`.
   Add `--lut dji.cube` if the preview looks flat (D-Log). Cached whisper runs offline (`HF_HUB_OFFLINE=1`, set by the script).
2. **In the cockpit:** Studio, "Cut it yourself" (control.matteofights.me/editor.html). Drop `proxy.mp4`, `words.json`,
   `meta.json`. Drag words to select, **Enter** keeps them as a take, **Del** cuts the selection out of its take
   (a stutter or a pause), **K** marks a keyword, **Space** plays. Put takes in variants A/B/C and order them; "Play the cut"
   plays a variant straight from the preview. For a loop, make the lead-in words ("Here's why") their own take and end the
   variant on it. Fill the on-screen hook per variant and the CTA card. Work autosaves in the browser per clip.
   **Export edit.json.**
3. **On the PC:** `python -P tools/editor/apply_edit.py my.edit.json --prep <stem>.edit --source <original> --cube grade.cube --reel production/reels/<yyyy-mm-dd-slug>`
   cuts only the kept stretches from the original (each cut at the quietest 10 ms), grades them with the cube, joins a slim
   `assets/raw.mp4`, writes `work/takes.json`, `work/words.json`, `work/reel.json` and the build files.
   Then `cd` into the reel, `python -P ../../editing/reel-kit/scripts/assemble.py work/takes.json`, and render in the cloud.
4. **Cloud render (free):** public repo `fightingmatteo-ux/clip-render` (neutral name, no link to the account), workflow
   `render.yml`, one job per variant (cutout + render, ~12 min). Inputs ride on a release (`aroll_<V>.mp4`; git caps files at
   100 MB). Footage there is public: only footage Matteo has not marked private.

## Or: no editor, just your CapCut cut (built 2026-12-10)
Matteo can cut in CapCut and hand over only the export (under 0.4 GB, or just give the path). `match_cut.py export.mp4
original.mp4` finds, from the audio alone, the exact second of the original each stretch was cut from (tested against a
known cut: 15 of 17 pieces within 0.1 s, most within 0.04 s; a loudness-changed, re-encoded copy does not matter). It writes
`<export>.segments.json` and `<export>.edit.json` (each piece a take with `exact: true`, variant A = the export order) and
warns about any speech it could not place (pieces under ~0.3 s). Then `apply_edit.py` cuts the ORIGINAL (10-bit, 4 GB, read in
place, never uploaded) at exactly his cuts and grades only those. Claude then sorts the takes into variants/hooks from the
transcript. The 4 GB original is read twice on the PC (audio, then the cut) and nothing leaves the machine.

## Grade (D-Log 2)
`grade/solve_grade.py` + `apply_grade.py` are what graded the START HERE clip: DJI's official D-Log 2 to Rec.709 LUT
(Drive id in the `osmo-pocket-grading` skill), then only exposure, white balance (wall neutral) and contrast 1.06. They need
`fightingmatteo-ux/osmo-grade` cloned next to them and assume the white-wall framing (wall top right, face mid-frame): adjust
the two sample regions for another set. `apply_grade.py` writes the combined `.cube` that `apply_edit.py --cube` takes.
Never put a look LUT on top. Never commit the DJI LUT (or a cube baked from it) to a public repo; ship graded video only.

## Eye contact (built 2026-12-17)
`gaze.py <clip> <gaze.json>` scans a take with MediaPipe and marks every frame as on the lens or reading (he reads from a
phone under the lens). The edit shows his face only inside the on-lens stretches (worked example:
`production/reels/2026-12-17-loma-recut/build.py`, which refuses to build otherwise), and `gaze.py <render> <out> --check`
is the last gate on the finished file. Thresholds were set by eye on the Lomachenko take: check them on a face sheet for a
new camera position. Needs `pip install mediapipe` and, in a cloud session, `apt-get install -y libegl1 libgles2`.

## Not built yet
Keyword display text (e.g. ANYWAYS shown as ANYWAY) and b-roll cutaways are not editor fields: `work/reel.json` takes
`show` and `broll` by hand. Wave-form view, a render button in the cockpit, and reading the preview from R2 are next.
