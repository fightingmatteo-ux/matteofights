# Layered-look test (2026-12-17): "Fighters are the least violent people", variant A

**A look test, not a new reel.** Nothing here is queued, scheduled or posted. Matteo sent the @viashaan reel
(`content-bank/references/2026-12-17-viashaan-claude-edit.md`): "This is the level of Claude editing I want for my
matteofights talking head reel." This is that level on a cut he already approved.

- **Same as the posted reel:** the cut (`work/edl_A.json`, copied from `2026-12-11-least-violent`), every spoken
  word, the hook text (PEOPLE THINK FIGHTERS ARE / VIOLENT.), the two pad-work cutaways, the loop words on the end card.
- **New:** everything on top. Kit and rules: `production/editing/reel-kit/layered/README.md`. The edit itself:
  `build.py`, in story order.
- **A-roll:** `aroll_A.mp4` from the `inputs-6` release of the public render repo (graded, 44.7 s).

## The edit, beat by beat

| When | He says | On screen |
|---|---|---|
| 0.0 | Fighters are some of the least violent | VIOLENT. behind his head; struck through on "least"; flies forward through him on "violent" |
| 1.8 | people you'll ever meet | the wall goes dark; the words circle his head |
| 3.5 | The first real fight I was ever in, I was 12 | serif "real fight"; a red 12 fills the wall behind him, typed YEARS OLD |
| 6.8 | ...my friend was way smaller | "smaller." arrives big and shrinks |
| 10.6 | So I said fight me instead | PAGE: he becomes a black shape on paper, FIGHT behind his head, "me instead." on his chest |
| 13.0 | I tackled him and we both hit the pavement | "tackled" thrown in, flash on "hit", PAVEMENT drops in front of his chest |
| 15.6 | why would I do that? That was so stupid | light room again; the thought circles his head; "stupid." behind him |
| 19.9 | Lesson one | typed label, an outlined 1 behind him |
| 21.1 | Don't fight outside the gym | PAGE: a dashed box is the gym, the words stay outside it, GYM inside |
| 23.7 | So I started striking | his pad work (cutaway), caption on top |
| 27.1 | When you can manage distance | a red reticle locks on his face, rules run out to the frame edges |
| 28.9 | most fights never happen | PAGE: black, he keeps his colour, NEVER behind his head |
| 31.2 | ...they don't want to hurt anyone | dark wall, cutaway, flash on "hurt" |
| 35.7 | protect the people they love | a red ribbon closes around him: behind his head, in front of his chest |
| 39.1 | called violent just for training | light room; VIOLENT. comes back and is struck through again |
| 42.8 | drop a follow / here's why | PAGE: FOLLOW behind his head where VIOLENT. sits on frame 0, the loop words on his chest |

## Not done (so nobody assumes it is)

- **Sound:** the editorial kit's generated ticks, hits and piano bed, placed by `build.py`. Nobody has listened to
  it. The real pass is `reel-sound-design` on the PC (SFX packs and music are not in the cloud).
- **Reviewers:** the four-reviewer rounds of `talking-head-reel` were not run. The editor read stills of every beat.
- **One variant.** B and C need their own cut-out and track (about 12 minutes each) and their own hook beat.
- **Not the default look.** `production/editing/taste.md` still says editorial. It changes on Matteo's word only.

## Render
`bash make.sh A` (cut-out, track, build, render, glitch check). Output `media/2026-12-17-layered-look/`.
