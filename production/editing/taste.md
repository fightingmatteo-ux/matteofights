# How Matteo's reels should look (learned)

The edit worker reads this before every edit and adds to it after every revision (tools/edit/WORKER.md, "Learn").
One line per rule: `- [tag] rule (source, date)`. Tags: hook, text, cut, pacing, framing, color, audio, broll,
captions, other. A rule is general ("keep faces clear of text"), never about one clip. When a new note contradicts a
rule, rewrite the rule and say so in the source. The dashboard (Studio, "Your edit taste") shows these rules and
charts the revisions they came from.

## Rules

- [look] Editorial look is the default for talking heads: start from production/reels/_TEMPLATE/editorial/ (Matteo approved v5, 2026-10-20)
- [cut] Fewer jump cuts: keep a thought in one take unless the cut removes dead air (Saenchai re-cut notes, 2026-10-20)
- [broll] Fewer tape clips, each held longer: 7 instead of 11 in a 40 s reel (Saenchai re-cut notes, 2026-10-20)
- [pacing] No slow motion on fight tape (Saenchai re-cut notes, 2026-10-20)
- [framing] Leave headroom above the head so the top text never covers the face (editorial look, 2026-10-20)
- [text] Hook text never sits over a face; move it to the lower plate instead (listicle review, 6 clips swapped, 2026-10-20)
- [framing] Never post sideways footage: check rotation before render (09:00 batch review, 2026-10-25)
- [broll] No clips under 3 s in listicles: they break the renderer and read as glitches (2026-10-25)
- [cut] When a line was filmed more than once (long takes with repeats), pick the take with the most eye contact with the lens first, then the loudest and most expressive voice, then the one that sounds most natural (no reading tone, no stumble). Check every repeat, not just the last one (Matteo, 2026-11-16)
- [broll] Cover any stretch where he looks away from the lens with b-roll; keep his face on screen for the lines where he holds eye contact (Matteo, 2026-11-16)
- [broll] B-roll shows exactly what the words say at that moment: "sweep" shows the sweep, "standing on one leg" shows the man on one leg. No generic fight footage over a specific line (Matteo, 2026-11-16)
- [broll] Longer b-roll holds are fine when they cover a look-away or show a full move, as long as the cut in and out is clean (Matteo, 2026-11-16)
- [broll] A cutaway opens on the move the words name, with no lead-in action: at "Three. The sweep" the clip opened on the opponent's punch and read as an elbow (Matteo, Saenchai Ep. 1, 2026-11-17)
- [broll] Matteo asked for "a better hook clip" and "better b-roll footage" on Saenchai Ep. 1 (2026-11-17). Read as: sharp broadcast footage over handheld crowd video, and a hook clip where something happens in its first second (the reading is Claude's, he did not spell it out)
- [loop] Every talking head loops: the hook is filmed with a lead-in ("Here's why | most people train for years and look the same"); the reel opens on the hook and ends on the lead-in, cut so the replay continues the sentence (Matteo, 2026-12-10). "Keep it raw and not cut if not needed, especially for the loop part" (2026-12-22) does NOT mean leave the lead-in at the start: a build that opened on "Because" came straight back ("It was supposed to be at the end, so it loops"). The lead-in ALWAYS goes to the end; raw means that move is the only cut, with no trimming inside the read, no punch-in and no tightened pauses (Matteo, plan reads batch 1, 2026-12-22)
- [framing] His face is on screen only while he looks straight into the lens: "not a single moment where my face is on screen and I'm not looking directly at the camera". Every stretch where he reads is covered by footage or a page. `tools/editor/gaze.py` maps the take before the cut and `--check` scans the finished render; look at the eye sheet as well, the numbers are only a filter (Matteo, Lomachenko recut, 2026-12-17)
- [broll] Footage of him training goes in only if he looks like he knows what he is doing: sharp technique, in frame, not a beginner's moment. The talking shots with the mic are fine as they are (Matteo, 2026-12-17)
- [broll] Drawings on fight footage (rings, arrows, labels) are welcome, and they have to be exact: on a freeze or on footage held steady, placed from a measured still, checked frame by frame before the render (Matteo: "it has to be perfect", 2026-12-17)
- [look] Reference for the level of edit he wants on talking heads: the @viashaan "I filmed it, Claude edited it" reel (content-bank/references/2026-12-17-viashaan-claude-edit.md). Built as the layered kit (production/editing/reel-kit/layered/); the editorial kit stays the default until he says otherwise (Matteo, 2026-12-17)
- [broll] His own training footage: use the clips he names. He turned down the Chaiya Muay Thai pad work ("old") and the rooftop shadowboxing ("terrible") and picked the bag work (Drive `1vj6GxY875E36-_u9yC84tWzqDm4-9SIc`) and the sparring (Drive `1K-Cxh098CeWlYSNMCo7H5AQLXAEaXfpB`). Ask which clip before cutting one in; do not pick from the library by eye (Matteo, 2026-12-17)
- [framing] A face shot starts only once his eyes have arrived on the lens: the gaze map let three shots start 2 to 7 frames early, with his eyes still coming up from the script. Look at the first and last 12 frames of every face shot one by one (Loma recut, 2026-12-17)
- [edit] "A little bit glitchy" = whip transitions that smear whole frames, slam words that flash one oversized frame, pages that open on an empty frame, a stray frame of another shot at a clip's start. Hard cuts, words up on a page's first frame, and a frame-by-frame sheet around every cut before sending (Matteo, Loma recut, 2026-12-17)
- [hook] Split tests need no extra filming: one raw take is posted three times, each with a different written hook in a different position, and the hook visual can change too (Matteo, plan reads batch 1, 2026-12-22)
- [broll] Plan reads carry a 3D motion graphic on the hook line and on the explanation line, in every variant ("I want all hooks to have a visual"). It floats on top of the footage with a transparent background: never a split screen, never a panel, his take is not moved or shrunk ("instead of halving the screen overlay it on top of the screen with a transparent background"). It sits on the wall above him or over his hair, never on his face. The plan stays a notes-app screenshot, floating the same way (Matteo, plan reads batch 1, 2026-12-22; the first build split the screen and he sent it back)
- [captions] Subtitles on every reel, and clean: his words in order, a few at a time, one plain style, never over his face or the graphic (Matteo, 2026-12-22)
