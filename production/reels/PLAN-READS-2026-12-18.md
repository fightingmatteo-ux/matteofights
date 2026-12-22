# Plan reads: the August plan reel as a format (2026-12-18)

Matteo: take the concept of the 24 Aug reel (https://www.instagram.com/reel/Dca9jV7KFXh/), "use it for different
topics and hooks that you help me pick and test so all I have to do is read about 15 seconds of footage in a row".
Every reel has a free plan. The plan on the reel looks like a notes app, "not like graphics", "because if not, I
look too promotional". The plans are "actually workouts". The plan is sent to people automatically.

Nothing here posts anything. Every reel still needs Matteo's yes.

## Why this concept (Metricool and LEDGER.md, pulled 2026-12-18)

| Reel | Views | Skipped in 3 s | Avg watch | Saves + shares per 1k reached | Comments |
|---|---|---|---|---|---|
| 23 Aug, power plan ("Comment PLAN" for the Excel) | 8,116 | 46.9% | 10.8 s | 91 | 162 |
| 27 Aug, hit harder plan | 10,231 | 39.6% | 8.2 s | 56 | 71 |
| 24 Aug, head kick plan | 3,041 | 47.3% | 4.8 s | 24 | 9 |
| Best talking head (30 Nov, Lomachenko question) | 15,309 | 29.7% | 16.0 s | 37 | 3 |
| Nov plan reels in the designed look, no fighter named (n=4) | 216 to 341 | | | | |

- Plan reels are the account's best format for being kept and sent. Even the weak one (24 Aug) beats most reels.
- What separated the three: the hook and the ask. "How to: HEADKICKS" is a label and its ask named nothing ("the
  full system"); 23 Aug promised a named thing ("the full Excel with every exercise") and got 162 comments.
- The November versions swapped the notes screenshot for designed cards and broadcast footage and got 216 to 341
  views (Claude's reading of the cause, not verified).
- Ten times 3,041 is 30k. Nothing between 15 Oct and 18 Dec passed 18k, so no promise. What gets measured per
  read: skip under 40%, saves plus shares per 1k reached above 40, comments above 50.

## The format

One selfie read of about 15 seconds, five beats, always in this order:

1. **Hook** (12 words or fewer): the viewer's problem with a contradiction or a why in it. Never a label.
2. **Turn**: the real cause, one sentence.
3. **"Day one. Day two. Day three."** counted on his fingers. Each day's note flashes on its word.
4. **Ask**: "Comment PLAN and I'll send you the <plan's name>."
5. **Loop words** ("Here's why."): the reel ends there, so the replay runs straight into the hook.

On screen: his face the whole time, a 2 to 5 word line in the top band that adds a second hook, phrase captions,
and the plan as notes-app screenshots (black note, typed lines like "Squat jumps 4x5"). No designed cards, no lock
pill, no logo, no b-roll unless he names a clip of his own.

Every plan is a real 3-day workout: 4 to 6 exercises a day, each with sets and reps and one line on how to do it.
The comment-PLAN auto-DM sends the plan page (`matteofights.me/plans/?p=<slug>`) by matching the plan's name in the
reel's caption, so every caption carries that name and no other plan's.

All of it is checked by `python3 -P tools/planreel/reads.py lint`.

## Who does what

| Step | Who | How |
|---|---|---|
| Topics, hooks, scripts, workouts | Claude | one batch file, `production/reels/reads/<batch>.json`, linted |
| Read the workouts once, say yes or change them | **Matteo** | they go out under his name |
| Film | **Matteo** | the reading page (`reads.py sheet`), about 15 s a read, all reads in one clip is fine; upload in Studio |
| Edit | Edit worker | `tools/edit/WORKER.md` "A plan read" |
| Notes screenshots, captions, plans onto the site | tool | `reads.py notes`, `captions`, `plans --write` |
| Render, queue unapproved, trial slots, hold guard | existing | Submit render, state.py, trials.py |
| Approve | **Matteo** | Home, as today |
| Send the plan to commenters | existing | comment-PLAN auto-DM |
| Which topic and hook won, next batch | Claude | `tools/planreel/results.py` at 72 h, then `tools/edit/TALKING-POINTS.md` step 6 |

Live only after this branch is merged to master: the worker section, the weekly step, and the four new plans on
the plans site.

## The test

- Batch 1 is 4 topics and 6 reads. Two topics have two reads each with different hooks: those are hook tests
  (same day, hours apart, hold guard). The four topics against each other are the topic test.
- At 72 h `results.py` ranks reads, topics and opening types by saves plus shares per 1k reached, with skip rate
  and average watch next to it.
- Next batch: the best topic comes back with two new hooks, the worst is dropped, new topics come from the
  problems people saved or sent most (LEDGER.md): a taller opponent (44 shares), reading round one (106 saves),
  blinking at punches (45 saves), a jab that hurts (33 saves), freezing in sparring (41 saves).

## Not teaching bullshit (Matteo 2026-12-18: "do research to make sure I'm not teaching ppl bullshit")

Every read carries an `evidence` list in its batch file: each claim it makes, the source, and how strong that source
is. Lint refuses a read without it. A claim with no source found stays out of the script. Batch 1 was checked on
2026-12-18 and these lines changed:

| Was | Problem | Now |
|---|---|---|
| "Fights aren't jogs. They're bursts." | Boxing runs mostly on the aerobic system (Davis et al. 2014: about 77%), so running isn't wasted | "Running builds the engine. A fight is bursts on top of it." Caption says keep the running |
| "Because running is one pace, and a fight never is." | Said as the only cause; nerves and tension likely matter too, no study found | "One reason: running is one pace, and a round never is." |
| Caption: "20 seconds of everything, then 40 of trying to breathe" | Invented ratio | Cut |
| "Your arms aren't why your punches feel weak." | Too absolute; the arm is still about a quarter of a skilled punch (Filimonov 1985) | "Most of a good boxer's punch isn't the arm." |
| "The hardest hitter isn't the strongest guy." | Lower-body strength does go with punch impact (Loturco 2016); only upper-body strength doesn't | "...usually doesn't have the biggest arms." |
| "Your feet stop when your hands go." | Coaching consensus, no study | "Usually because you stay right where you threw it." |
| "Your shoulders quit before your guard does." | No study found on guard or shoulder endurance; guard drops over rounds may be pacing (Dunn 2019) | "Tired is when the habit breaks. So practise holding it up while you're tired." |
| Plans: "nose breathing only" | A popular heuristic, weak evidence | The talk test: "easy enough that you could talk in full sentences" |
| Plans: weighted shadowboxing | Heavier hand weights change technique and load shoulder and elbow | Small bottles, about a pound, slow punches only |

Also checked: jump volume per session stays within the usual novice range of 80 to 100 foot contacts (the power plan's
jump day is about 62), and jumps are one day a week. Every plan page now opens with a short safety note.

Not settled, so never promised in a reel: that jump training alone makes punches harder (small trials, mixed
results), and exact percentages for how much of a punch comes from the legs (one 1985 study known only through
secondary citations).

Already live before this batch and not touched: the `hands-up` plan's subtitle "Your shoulders quit before your
guard does." has the same problem. Matteo decides.

## Batch 1

Topics and why:

| Topic | Free plan | Reads | Why this topic |
|---|---|---|---|
| Gassing in round two | Round Two Cardio | cardio-a (contrast), cardio-b (question) | fight fit without running: 5.83x views, 149 saves |
| Weak punches | No Gym Power | power-a (reframe), power-b (curiosity) | 23 and 27 Aug plan reels: 8.1k and 10.2k views, 389 and 346 saves |
| Getting hit after you punch | Harder To Hit | feet-a (question) | footwork drills 34 saves; walking onto punches 19 shares |
| Hands dropping when tired | A Guard That Lasts | guard-a (reframe) | hands up when exhausted: 1.66x views |

Reading page: `python3 -P tools/planreel/reads.py sheet batch-1`. Workouts: `reads.py plans batch-1`.

## Changed 2026-12-22 (Matteo: more polarizing hooks, a clean loop, "save this", a follow ask)

- All six hooks rewritten in `batch-1.json`, which is the truth for the words (the tables above show the first version).
- "Save this." is said right before the days, while the notes are on screen. "Follow and comment PLAN for the <plan>." is
  one ask line. "Screenshot this" was left out: a screenshot isn't a number we can see, a save is.
- The loop words are now the start of the hook's own sentence ("Because | nobody ever got knocked out by a bench press.").
- Source fixed: "upper-body strength doesn't track punch force" is Dunn 2022, not Loturco 2016, which tested bench press
  too and found strong correlations. The caption now says it as one study.
