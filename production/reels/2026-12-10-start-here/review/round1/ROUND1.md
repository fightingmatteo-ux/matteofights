# Round 1 (2026-12-11): what three reviewers found on v2, and what v3 changed

Reviewed: v2 (A 48.6 s, B 44.1 s, C 48.9 s). The v2 packs are the other files in this folder.

## Findings (hook / retention / craft)
1. No variant stopped the scroll. A: a line about him, frame 0 a blink in a 1.55x punch-in, text "NOT TRAINING TO FIGHT" contradicted
   "I don't JUST train to fight". B: best (a question) but opened on a dull ringside clip and repeated the spoken line. C: a white
   title card in frame 0 plus a callout ("this one's for you"): dead.
2. Every on-screen hook text repeated the spoken line instead of adding to it (owner's rule).
3. The question was answered by 13.6 s (B: 9.5 s) and then 30 s of talk followed on one framing. L6 ("before my first fight…")
   repeated the point; L8 ("so that's what I post about…") is the banned mantra; "and while he was hitting me" was filler.
4. NO captions on any cutaway (found by craft review; cause: iPhone HDR clips flipped the renderer's HDR pipeline).
5. Captions turned white on the white wall just before/after cutaways; a keyword sub-line sat on his hair; "NEVER" appeared in
   capitals mid-sentence; hook lead lines sat on the grid-crop edge (y 284).
6. End card: the loop words were tiny, grey, at the right edge; the card was clean for ~0.3 s.
7. 31-40 s had no card, cutaway or keyword. Same four clips everywhere; the stool/ring clip was dull.
8. Sound (from the cue sheet): a stack of drop + hit + whoosh on "just let it burn", a drop on the first word, a riser over the
   CTA, cutaway ambience at -8 dB. Music constant at -19 dB.
9. Loop: reviewers feared a doubled word at the A and C seams ("here's why I | I don't"). Checked: the audio is cut between the
   words; only the caption token leaked, and it is filtered.

## What v3 changed
- Cut L6, L8 and the coach filler: A 36.6 s, B 30.1 s, C 33.5 s.
- A: text "YOU'LL PROBABLY NEVER" + FIGHT., punch-in reduced to 1.3x. B: opens on "why would you want to get punched in the face
  every week?" over his pad footage, text "NEVER GOING TO FIGHT?" + PUNCHED. C: opens on the coach's line "don't be scared of
  letting it burn" over the coach clip, text "MY COACH IN THAILAND:" + BURN., ends on "he would say," so the replay finishes it.
- Cutaways re-cut as SDR (captions now render over them, verified in a local full render). Stool/ring clip removed. Pad cutaways
  on "one of my first coaches in Thailand" and "everything I work for".
- Three white cards: "let it BURN" (slam), "I show up ANYWAYS", FOLLOW (runs to the last frame, loop words big under it).
- Caption fixes: no phrase straddles a cutaway; sub-line phrases never go behind his head; lower-case non-keywords; hook lead
  lines 65 px lower.
- Sound: opening drop -13, slam stack -13/-14/-15, riser -15, cutaway audio -12; measured sound review added (`*_sound.md`).

## Not done, on purpose
- The big hook word still overlaps his hair after it punches forward (that is the design of the effect).
- The three variants share the body, so from ~4 s they are the same edit; only the opening is under test.
