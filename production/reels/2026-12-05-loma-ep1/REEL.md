# Fighter Breakdown EP 1: Lomachenko, rewrite from the retention curve (2026-12-05)

Status: **scripts and take sheet sent 2026-12-05, Matteo films next.** Nothing built, rendered or queued yet.
Matteo 2026-12-05: Lomachenko is the best breakdown so far, so it becomes Episode 1. Rewrite script, structure and
CTA from the curve of the last one, test new variants as trial reels, the best one goes to the grid as EP 1, and the
comments pick EP 2.

Parent: `../2026-11-20-loma-3open/` variant H ("Why do good boxers look completely lost against Lomachenko?"),
44.0 s. At 24 h: 12,735 views (4.87x), 71% past 3 s, 15.9 s avg watch, 292 saves, 108 shares, skip 29%.
78% of views from the Reels tab. Instagram marks its comment rate "Lower". Comment count not in the ledger.

## What the curve says (Matteo's screenshot, read by eye, +/- 3 points)

| Time | Still watching | On screen (edl_H) |
|---|---|---|
| 0 to 3 s | 100 to ~72% | overhead fight footage, the question |
| 3.3 to 6 s | ~72 to ~50% | his face comes in (3.3 s), cut to "One, he never steps straight back" (5.15 s) |
| 6 to 14 s | ~48 to ~40% | One (side step) |
| 14 to 15 s | ~40 to ~34% | "Two" starts (13.9 s) and the top pill flips to COMMENT THE NEXT FIGHTER |
| 15 to 23 s | ~34 to ~26% | Two (feet never stop) |
| 23 to 39 s | ~26 to ~16% | "the third one" + the pivot: the flattest part of the reel |
| 39 to 41 s | ~15 to ~8% | the ask starts (38.85 s), half of who is left swipes inside 2 s |
| 44 s | ~5% | end |

1. **The opening works.** Fight footage plus a question holds 71% past 3 s (F and G: 56 to 62%). Keep it.
2. **The biggest leak is 2 seconds long: fight footage to his face plus "One".** A fifth of the audience leaves
   between 4 and 6 s. They tapped for Lomachenko and got a talking head announcing a list.
3. **The best part arrives when 3 of 4 viewers are gone.** The pivot is the literal answer to the hook question
   and it starts at 25.7 s.
4. **About 1 viewer in 8 hears the ask, and most of those leave when it starts.** That is the low comment rate.
   The content is not the problem: 292 saves and 108 shares.
5. Not provable from one curve: the step at 14 s is either the "Two" cut or the pill turning into an ask. Both go.

The automatic round-2 note (`production/trials/iterate/loma-3open.md`) calls the leak "the middle" because it
reads the average watch time as a drop point. The curve disagrees. This plan replaces that round 2.

## What changes in every variant

- **No talking head before the first payoff.** His voice runs over Lomachenko footage. His face first shows at the
  re-hook or the takeaway, with a small name line (`Matteo · trained in 5 countries`) instead of a spoken intro.
- **No spoken numbers.** "One, Two, Three" tells people how long is left. The lines chain instead.
- **Footage is annotated:** a ring on the front foot, an arrow for the step, a 0.4 s freeze on the pivot.
- **The vote is part of the frame, not an ending.** Top tag `FIGHTER BREAKDOWN · EP 1` from frame 0 and it never
  flips. From the midpoint a quiet second line: `EP 2: YOU PICK`. Cover: `LOMACHENKO · EP 1`.
- **One ask, and it is a choice.** Still a single comment (rule of 2026-11-19), but with names to pick from.
- **Under 36 s** (H was 44 s with 15.9 s average watch).
- **Matteo's own sparring footage** under the takeaway line, so "drill this" shows him doing it. Depends on what
  the new footage shows. Grade neutral (taste.md).

## Script, with the loop (Matteo 2026-12-05)

Matteo films the last line and the hook as one continuous sentence, so the replay has no cut: the reel starts on
the hook inside that take and ends just before it. He picks his own takes this time; Claude only edits.
Words: `scripts.json`. Take sheet and teleprompter: `prompter.html` (built by `build.py`, published as the artifact
"Lomachenko EP 1 Take Sheet"). The hook keeps the tested wording ("look completely lost").

Because the loop takes the last second of the reel, the spoken ask moves into the middle in J and K.

| V | Tests | Frame 0 | Cut order | Length | Needs filming |
|---|---|---|---|---|---|
| **L** control | only the two edit fixes | H's overhead footage, same question | H as posted, but fight footage over the hook and "One", face from "the third one", pill never flips, vote line on screen from the pivot, ask at the end, no loop | ~44 s | no, existing take |
| **J** answer first | payoff at 6 s instead of 26 s, ask after the payoff | the pivot itself, slowed, ring on his front foot, title `watch his front foot` | loop take (hook), pivot, ask, setup, takeaway, loop take (close) | ~36 s | yes |
| **K** stakes first | build-up kept, ask before the payoff | Rigondeaux on his stool (`media/yt-loma-rigondeaux-stool.mp4`) | loop take (hook), setup without its first sentence, ask, pivot, loop take (close) | ~30 s | yes |

J needs a different angle for the pivot than H's overhead clip, or L and J look alike on mute.
Caption for all three opens: "Episode 1: Lomachenko. Episode 2 is your call." then the 3 points, then the names.
After posting, Matteo pins his own comment with the vote and answers the first replies himself.
Camera: Pocket 4P preset C1 (1x, D-Log 2, 25p, 1/50), one 2 s white-paper clip under the fill light for the grade.

## Targets against H (what "it worked" means, Matteo 2026-12-05: re-edit the winner from the evidence)

| Measure | H | Target |
|---|---|---|
| Still watching at 6 s | ~50% | 60% or more |
| Average watch as a share of length | 36% (15.9 of 44 s) | 50% or more |
| Still watching when the ask starts | ~15% | 40% or more |
| Shares per 1,000 views | 8.5 | 12 or more |

Reach on this account follows retention and shares, so those are the levers; no edit can promise a view count.
On-screen only at the takeaway (not spoken, the spoken ask stays single): `send this to your sparring partner`.

## How the winner is called

Trial reels, same hour, 15:00 to 15:30 New York, first slot rotated. At 24 h and 72 h Matteo sends the retention
graph and the Engagement tab of each (the API gives neither the curve nor trial-reel comments reliably).
1. Variants under half the views of the best one are starved and do not count.
2. Winner = most comments per 1,000 views, because the vote is what Episode 1 is for.
3. If no variant reaches 15 comments, the numbers are too small to rank on comments. Then: share still watching
   when the ask starts, then saves plus shares per 1,000 views.
Each variant is a package, not a single-variable test. The curves say which part of the package worked.

## Ask changed (Matteo 2026-12-05, later the same day): earlier and stronger

Matteo: the last ones got attention but nobody commented. Evidence on this account: the Lomachenko plan reel
(2026-11-08, D) asked for a keyword with a real deliverable and got 41 comments on 2.3k views; H asked only for a
fighter name at second 39. So the ask is the plan again, placed right after the first payoff (about 15 s), with the
episode-two vote in the same comment, repeated in one short line before the loop close, and on screen from second 0:
"Comment PLAN and I'll send you the five-day Lomachenko footwork plan, free. Add the fighter you want for episode two."
Auto-DM fires on PLAN; the caption must contain "Lomachenko footwork plan" (docs/plans/README.md). This replaces the
ask lines in `scripts.json` (not rebuilt; Matteo works from the plain text in chat and picks his own takes).

## Built 2026-12-05 (evening): Matteo's 7 takes, graded and cut

Footage: 7 clips from the Drive input (DJI 0058, 0064, 0066, 0071, 0072, 0073, 0076; Pocket 4P, D-Log 2, ISO 1600,
5600K, tint +5, 1728x3072, 25p), one picked take per line, local copies in `media/2026-12-05-loma-ep1/raw/`.
He changed some wording, so captions come from the transcript, fixed by hand against a second pass
(`work/prep_master.py`): "four opponents in a row", "punching you again", "always to the sides", "his feet are
always moving", "stop drilling punches". 0058 and 0071 each start with a false start (0071 with a swear) that is cut.

Grade (`work/prep_master.py`): osmo_grade, fights look on DJI's official D-Log 2 LUT, one cube for all takes (same
light), solved on 0072 with `--exposure -0.3 --tint -2 --sat 0.95`. The footage was about 2.5 stops under, so the
grade lifts it +2.2 stops: visible grain, no clipping. No white-paper clip was shot, so white balance is solved
from the frame (low confidence, red LED wall). Voice: low-cut plus one static gain per take, nothing else.

The ask he filmed: "Comment the fighter you want for episode two and I'll send you the five day Lomachenko footwork
plan for free", plus the reminder "Comment PLAN and it's yours". **The auto-DM does not fire on a fighter name alone**
(only on PLAN, or on a fighter that has its own plan, and then it sends that fighter's plan). On screen and in the
caption the ask therefore reads COMMENT PLAN + YOUR FIGHTER. Open for Matteo: let the bot send this reel's plan to
every commenter (a live change to `signup-site/functions/api/ig-webhook.js`).

| V | Order | Length | Frame 0 |
|---|---|---|---|
| **J** | hook (loop take), pivot, ask, setup, takeaway, reminder, loop close | 43.5 s | overhead Loma vs Pedraza (the 12.7k winner's frame), title "Why do good boxers look completely lost?" |
| **K** | hook (loop take), setup without its first sentence, ask, pivot, loop close | 32.0 s | Rigondeaux on his stool, title "Four opponents in a row quit." |

His face first shows on the ask (J 14.5 s, K 13.0 s). Top pill: FIGHTER BREAKDOWN · EP 1 during the hook, then
COMMENT PLAN + YOUR FIGHTER to the end. Cards: the plan line (both), "drill the step after the punch" (J).
Cutaways: `work/precut.sh` (sources `media/yt-loma-*.mp4`, laptop only), placed by `work/make_broll_json.py`.
L (the old take with only the edit fixes) is not built. No sparring footage was in the upload, so the takeaway
stays on his face. Not built: the ring on the front foot, the lower-third name line, "send this to your sparring
partner". Render: `python -P tools/render/submit.py production/reels/2026-12-05-loma-ep1 <V> --include tools/planreel
--include production/listicles/music/epic-bold-drums-alex-morgan.mp3 --wait`. Captions: `caption-J.txt`, `caption-K.txt`.
Nothing is queued or posted.

## Second pass, same evening: face colour, sharpness, a third variant (Matteo 2026-12-05)

Matteo on the first renders: "pretty good", but his face colour looked weird, the picture should look better for 3K,
and he expected three variations. He also asked to keep what worked in the 12.7k reel and only fix what did not.

- **Grade:** the fights look made his skin orange-red (it boosts reds; the room is lit red and the camera tint was
  +5). Now the portrait look on the same official LUT, solved on 0072 with `--exposure -0.2 --tint -4`
  (`media/.../gradeP`). Skin angle 119.8 deg (skin line 123).
- **Sharpness:** (1) noise is cleaned at 3K before the downscale (`hqdn3d=2:3:6:8`), then a light unsharp, master
  at crf 13; (2) the cut-out layer that puts captions behind his head was VP9 at 6 Mbit and softened his face: now
  18 Mbit for this reel (`CUTOUT_BITRATE` in make.sh; kit default unchanged); (3) the phone file is crf 19, not 23.
  Instagram delivers 1080 wide at most, so 3K only helps as cleaner input. The real limit is exposure: about 2.5
  stops under at ISO 1600.
- **Kept from the 12.7k winner (H):** the question hook word for word (J, M), its overhead first frame (J), the
  pivot explanation. Changed: no face before the first payoff, the pivot early (J, M), the ask early.

| V | Idea | Frame 0 | Length |
|---|---|---|---|
| **J** | answer first, full | H's overhead Pedraza shot, "Why do good boxers look completely lost?" | 43.5 s |
| **K** | stakes first, ask before the payoff | Rigondeaux's face, slumped on his stool (re-framed), "Four opponents in a row quit." | 32.0 s |
| **M** | short: hook, pivot, ask, loop close | the pivot itself, overhead (Loma vs Nakatani), same question | 25.8 s |

Checked by frame (contact sheets of all three): titles, captions, cards, pill, cutaways, loop end frame. Not
checked: audio by ear. Renders in R2 `renders/`, the media release and the Drive output folder
(`2026-12-05-loma-ep1-<V>-phone.mp4`).

Queue: trial set `loma-ep1`, same-hour batch 15:00 / 15:15 / 15:30 New York on 2026-12-05. Approved on Matteo's
words in chat that evening: "you can approve it and get them posted at optimal times".

## DM bot: every comment on these reels gets the plan (Matteo: "change the bot", 2026-12-05)

`signup-site/functions/api/ig-webhook.js`: a plan may carry `any_comment`, a second caption phrase. On a reel whose
caption has both the plan's `match` and `any_comment`, every top-level comment gets that plan (it wins over another
fighter's keyword, so "Tyson" here still gets the Lomachenko plan), one per person per reel; replies inside a thread
stay keyword-only, and the fast AI reply is not also started for those comments. `lomachenko-footwork` has
`any_comment: "add the fighter you want for episode 2"`, which only these three captions contain. Checked offline
with 10 fake comments against the real handler (EP 1 reel, an old Loma reel, an unrelated reel): all as intended.

## Open

- Matteo: film the 7 takes, say KEEP after his picks, upload them with the sparring footage (Studio or Drive
  input); confirm the three names in J's ask; send H's Engagement tab (comment count is the baseline).
- Claude after the OK: build L from the existing take, J and K from the new one, cloud render, queue unapproved.
- Fight footage is on the laptop (`media/yt-loma-*.mp4`), not on the media release: upload before the render.
