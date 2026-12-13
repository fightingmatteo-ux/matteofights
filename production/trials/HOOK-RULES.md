# Hook rules, from our own skip data

_Written 2026-12-12 from `production/trials/metrics.json` joined to `LEDGER.md`: 36 talking-head variants with a
skip rate (29% to 69%), plus the skip notes on ~150 listicles. Read before writing any hook. Re-run the join when
there are 20+ new variants and update this file._

## The one rule

**The first sentence has to leave a question open that only the video answers.** Every talking-head opening
under 35% skip has a contradiction or a mystery in it. Every opening over 50% skip is complete on its own: you
hear it and you already have everything, so you swipe.

| Skip | Hook | Why |
|---|---|---|
| 29% | Why do good boxers look completely lost against Lomachenko? | named fighter + a visible mystery |
| 31% | My first fight ended in a knockout and I'm the one who should have lost. | paradox |
| 32% | Always sparring someone bigger? Steal this from Saenchai | viewer's problem + a promise |
| 32.5% | Beginners try to win every exchange. Fighters don't. | contrast, viewer picks a side |
| 34% | I knocked him out. They called it a draw. | paradox |
| 52% | How does a 5'5" super bantamweight hit this hard? | question, but no stakes for the viewer |
| 55% | My first knockout is the one I'm least proud of. | reflective, nothing to resolve |
| 56% | One punch. Half a second too late. | fragment, no subject |
| 60% | 50 fights, 50 wins. He barely got hit clean. | résumé |
| 64% | Ciryl Gane stopped Alex Pereira at the White House. | résumé / news |
| 65% | Most heavyweights stand and trade. | setup with no turn |
| 69% | Everyone talks about Inoue's power. | setup with no turn |

## Do

1. **Paradox, contrast or a "why" about something you can SEE.** "Look completely lost" is visible; "hit this
   hard" is not.
2. **Full sentence, under 12 words, with a subject.** Fragments and poetic lines lose.
3. **Frame 0 shows the thing the hook is about, already moving.** Same body, same reel: fight footage + question
   (H) 29% skip, Matteo's face + result line (F) 43.5%.
4. **On-screen text adds a second hook (3 to 5 words), it never repeats the spoken line.**
5. **Breakdown template that won:** "Why do [good fighters] look [specific failure] against [name]?" over footage
   of that failure.

## Don't

- **Résumé / stat openings** (records, belts, "33-0", events). 4 of the 6 worst. A stat only works as the twist
  inside a paradox ("I knocked him out. They called it a draw.").
- **Setups without the turn** ("Everyone talks about X", "Most heavyweights..."). The "but" has to be in the hook,
  not 3 seconds later. Our contrast losers all split the turn off.
- **Reflective or emotional openings** ("least proud of"). Story openings place last in `learnings.md`.
- **"This is for you" / "Ever wonder"** call-outs: 43 to 46% skip.
- **Listicles:** drills, warm-ups, morning habits and routines sit at 56 to 65% skip. Identity and iykyk sit at
  30 to 40% skip but get kept (saves) badly; tactical "fight problem" lists (an opponent does X to you) are the
  balance.

## Go wide: a big claim about what fighting does to you (Matteo 2026-12-13)

The strongest hooks are a **claim about what fighting does to a person that flips what everyone believes**, people
who have never trained included, so they want to argue: "Learning to fight makes you less violent", "Every
businessman should learn to fight". Matteo on v1 of Fighters x Philosophy: hooks about one sparring habit ("Freezing
and swinging wild are the same mistake") are "nowhere near as strong". Small hooks only reach people who already
spar; a wide claim reaches everyone and keeps the fighters.

- Shape: `[Fighting / getting punched / learning to fight] makes you [the opposite of what people assume]`, or
  `Every [group outside the gym] should learn to fight`.
- The proof (a philosopher, a famous name, his own story) goes inside the reel, not in the hook.
- The claim still has to leave a question open (why? is that true?) and the body has to pay it off honestly.
- Example set: `production/reels/FILM-2026-12-13-fighters-x-philosophy.md` (v2).

## Keep a loop open after the hook (Matteo 2026-12-13)

The hook opens a question; the body has to keep one open to the end. Every point **answers the open question and
leaves a new one** (what happened? why? did it work? what did he do then?), and the last story point closes the
last loop before the CTA. A point that only adds information, with nothing left to find out, is where people
leave: that is the "fix the body" case below. Reference: `content-bank/references/2026-12-09-seobros-open-loops.md`
(@seo.bros: "My brother went missing" / "car at the airport" / "one-way ticket to Vegas" / "to marry a girl").

- Write the points as a loop map: each point, then in brackets the question it leaves. No bracket: rewrite or cut.
- Every loop opened gets closed. A mystery the reel never answers is bait and costs the next reel.
- Never say the trick out loud ("see, you're still watching").
- It fits the "but / so / because" rule in `CLAUDE.md`: each "but" or "so" is where a new loop opens.
- Not measured on our skip data yet: once 10+ variants are written this way, compare avg watch with the rest.

## The hook is not the whole story

- **J reused H's exact hook and frame 0:** skip 36% (fine), reach 1.7k vs 11k, shares 5 vs 108. Once skip is
  under ~40%, reach comes from what happens after the hook (shares, avg watch), and a repeat of content that
  already went out gets less.
- **Saenchai Ep. 1:** four variants all at 46 to 47% skip; A got 3,045 reach, the siblings posted after it got
  106 to 301 (starved). Same skip, 10x reach difference. Variant spacing (`hold_if_hot`) handles this.
- **Target:** under 35% skip = strong opening; 35 to 45% = fine, fix the body; over 50% = the opening is the leak.
