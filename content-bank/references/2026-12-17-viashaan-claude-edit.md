# Reference: "I filmed it, Claude edited it" (@viashaan)

- **Link:** https://www.instagram.com/reel/DgAGPGmkqoH/
- **Saved:** 2026-12-17, by Matteo: "This is the level of Claude editing I want for my matteofights talking head reel."
- **Status:** WATCHED (frames only, no transcript run). Sheets in `references/videos/viashaan-claude-edit/`
  (`contact.jpg` every 0.25 s, `detail-1.jpg`, `detail-2.jpg`). The mp4 is not stored.
- **What it is:** 8.7 s, split screen. Left "SOURCE raw_take_01.mov" (a phone take in a bright kitchen), right "PROGRAM
  claude_edit_v5" (the same take after the edit). 17,063 likes and 13,394 comments when read (2026-12-17, embed page);
  the caption asks for the comment "CAPTIONS". We study the edit, not the topic (his topic is the automation itself,
  which this account never shows).
- **Words on screen (read off the frames):** "Wait, how are these words going behind my head? ... tracking my face
  10x a second ... it knows where all of instagram's buttons ... so my captions never end up underneath them."

## What the edit does, layer by layer

1. **He is cut out of his own footage, in every frame.** Everything else follows from this. Type and graphics go
   behind him or in front of him, and what he covers with a hand or his head is really covered.
2. **The room is replaced.** The kitchen becomes a warm, dark lounge (lamp, picture, a plant out of focus in front of
   the lens). The source side shows it is the same take. This is a generated background plus a regrade of him.
3. **Words travel in space.** "how are these words going" circles his head: each word arrives on the voice in front
   of him, swings round and passes behind his hood, blurred by its own motion.
4. **Graphic pages.** Twice the picture drops to a flat off-white page: he becomes a black silhouette, a big serif
   italic line sits half behind his head ("behind my *head?*"), and a bronze ribbon runs behind his neck and in front
   of his body.
5. **Tracking made visible.** Yellow corner brackets sit on his face and follow it, with a small readout
   ("FACE 0.927 X 0596 Y 0977"). Later small drawn arrows follow his hands.
6. **Type pinned to the scene.** "it knows where all of instagram's" is tilted in perspective as if it hung in the
   room; "10x" is a large mono numeral tucked behind his head; "end up underneath them" sits on his chest inside a
   dashed frame, under his moving hands.
7. **Three typefaces with a big size jump:** a serif italic for the line that matters, a heavy grotesque for the
   running words, a mono for data. One accent colour.
8. **Pace:** something changes about every 0.3 to 0.5 s (a word, a layer, a page), and every change sits on a
   spoken word.

## What we took for @matteofights (the layered look)

Built 2026-12-17 as `production/editing/reel-kit/layered/` (README there), first test
`production/reels/2026-12-17-layered-look/` on the "least violent" cut.

| From the reference | Ours |
|---|---|
| Cut-out in every frame | `cutout.py --wall --key-below` (clean curls on a dark wall, the bag he holds stays solid) |
| Words circling the head | `orbit()`: the thought "why would I do that?" goes round his head |
| Silhouette page, type behind the head | `page()`: FIGHT, GYM, FOLLOW on paper; NEVER on black with him in colour |
| Ribbon behind and in front | `ribbon()`: closes around him on "protect" |
| Face brackets | a red reticle that locks on his face on "manage distance" |
| Type in perspective, mixed faces | captions pinned above his hair with a slight turn; Instrument Serif italic + Geist + Geist Mono |
| New room | NOT taken. The wall falls to black with a pool of light that follows him; his own colour is untouched |

## What we did not take, and why

- **A generated room.** His rule is neutral colour and his own footage; a fake lounge on a fight page is a credibility
  risk. If he wants it, it is one more wall mode (an image or clip under the cut-out), nothing else changes.
- **The tracking readout and "Claude edited it" framing.** The account never shows the automation (CLAUDE.md).
- **Hand arrows.** His hands are out of frame in the current set-up. Needs a wider shot and a hand tracker.
