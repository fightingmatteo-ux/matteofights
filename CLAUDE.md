# @matteofights: Operating System

Matteo's fighter Instagram (@matteofights): the brain (context/), the content engine (production/, tools/) and the
machine that renders, posts and cross-posts on its own. This file is routing only: read the linked file when the
task needs it. Open items: [STATUS.md](STATUS.md) (read at session start, update when you close or add one).

## Rules

- **Drafting is free; publishing is not.** Write hooks, captions, scripts freely. Never post, schedule or send
  anything outward without Matteo's explicit yes in this conversation. Automation never sets `approved: true`;
  only Matteo does (dashboard hold-to-approve, Telegram, or `tools/instagram/approve.py` after his yes).
- **North star: fighter-brand growth** (reach, watch-through, followers on @matteofights). Coaching and the Stance
  funnel are secondary; no Stance plug in reels unless he asks. Stance (the app) lives in
  `C:\Users\matte\Documents\Claude\Projects\Stance`, never here.
- **Live state only through `tools/state.py`** (queue, cross-posts, jobs). Never edit
  `production/schedule/*.json` by hand in code; see [tools/cloud/README.md](tools/cloud/README.md).
- **Renders run in the cloud, never on the laptop. Default: free on a public GitHub repo** (Matteo 2026-12-09: "if
  possible and not sensitive, render on github for free on a public repo"). Public repos get unlimited Actions
  minutes; shard long renders across parallel jobs. The public repo carries a neutral name with no link to
  @matteofights (the automation never shows) and holds code, data and Matteo's own footage (fine there unless he
  marks a clip private, Matteo 2026-12-09): never secrets, copyrighted audio or anything private. Client renders may go there too when nothing in
  them is sensitive (Matteo 2026-12-09); client names and assets stay out. Sensitive work, or work a CPU runner
  can't do, falls back to Modal ([tools/render/README.md](tools/render/README.md)).
- **Concurrent writers:** other sessions and bots push to master all day. `git pull --rebase --autostash` before
  push; `git add <your paths>`, never `-a`. Never commit `secrets/`, `media/`, `data.json`, `covers/`, renders.
- Python: `python -P` (scripts) on this PC, `python3 -P` in workflows. Modal CLI on Windows: `PYTHONUTF8=1`.
- Copy: no em dashes in user-facing text. Voice: [context/voice.md](context/voice.md).
- **Free-tier Actions budget (2026-10-25):** private repos get 2,000 min/month (3,000 with GitHub Pro / Student
  Pack). Never add a workflow that runs on every push or more often than every 3 h; timed work goes through the
  Cloudflare ticker (free), heavy work (renders) through a public render repo or Modal (rule above). Exception (Matteo 2026-11-01): "Comment replies" may be started per comment by the webhook while the repo
  is public (capped 1 per 90 s, 48 per day). Each job bills at least 1 minute. Every job has a
  free backup (Modal, same workflow file; [tools/ops/README.md](tools/ops/README.md)); keep new workflows runnable
  there (`python3 -P tools/ops/runner.py check`) and new limits in `tools/ops/limits.json`.
- Analytics files are dated snapshots: pull live (Windsor `instagram` 17841465098113052, or Graph API insights
  with our Meta app token) when current numbers matter, then write a fresh snapshot.
- **Buzzfy is retired (Matteo 2026-11-24): never use it** for posting, metrics or research. Posting goes through
  our Meta app only (queue + Post queue, or the Post trial reel workflow).

## Content direction (Matteo, standing)

- **The point right now (Matteo 2026-10-30): grow an audience and a personal brand around Matteo; the direction
  stays open.** Fighter mindset is one lane (with training, sparring, gym life, builder), never the account's whole
  point or its label ("cringe"). Never present him as a current fighter (he hasn't fought in years, see
  context/founder.md).
- **Broaden, stay findable** (Matteo 2026-10-30): combat sports stays the core that brings strangers in; business
  and life get added through the same person, gradually (builder lane now ~2 of 14 reels/week). Niche = Matteo +
  combat sports; broad = what else he does. Bio draft: production/profile/PROFILE-FIX-2026-10-30.md.
- **Never show or mention the automation behind the account in public content** (Matteo 2026-10-30: it hurts
  credibility on the fight page). No behind-the-scenes system reels, no "my system" lines in captions or stories.
- **Everyone who trains is welcome** (Matteo 2026-10-30: "sometimes I train for fun too"). Profile, bio and
  evergreen copy never shut out people who train for fun.
- **Lanes:** training, sparring and technique; fight breakdowns; gym life; fighter mindset (one lane, not the
  brand); not injury stories. Adjacent lifestyle lane (nutrition, recovery, routine) framed for people who train. **Builder lane:** about 2 of 14 reels/week on "fighter who
  builds", format `builder`; judged on follows per 1k views vs fight content.
- **Cadence (Matteo 2026-11-29): talking heads are the main format.** 2 talking-head reels a day (Matteo films ~14 a
  week from talking points), each posted as 3 trial openings 15 min apart: reel 1 at 15:00-15:30 NY, reel 2 at
  11:00-11:30 NY. Plus 1 listicle a day as filler at 18:30 NY (identity lists won that slot). Threads is paused and
  the listicle factory has no timers (STATUS 14): dispatch it by hand for 18:30 only (count 7) when fewer than 5
  rendered listicles are left. Old cadence (5 a day, 4 listicles) is retired.
- **Pins + series (Matteo 2026-11-14):** pin 1 is the START HERE reel; pins 2-3 origin + Fighter Breakdown Ep. 1
  (`production/reels/FILM-2026-11-14-pinned.md`). Pro fighter reels are a numbered series, "Comment PLAN and the
  fighter you want next" (`production/reels/BREAKDOWNS-2026-11-14.md`). Rants and talking heads first.
- **Talking heads ("trial reel maxing", Matteo 2026-10-30):** Matteo films from talking points, not scripts, and
  films **3 openings** per reel (each labelled with an opening type; 3 that look different beat 5 lookalikes, Matteo 2026-11-29), posted as trial reels the SAME day, 15 min apart,
  slot order rotated per set (`trials.py schedule`). Never spread one reel's hooks over days: hooks posted after a
  sibling took off starved (Saenchai Ep. 1, 2026-11-19, STATUS 12). This beats the "one variant per day" line in the
  Reel winners check routine (step 7): never move, split or re-slot queue items that have a `trial_set` (Matteo 2026-11-19).
  Variants must look different in frame 0 and the first 2 s, not just read different (STATUS 13).
  The "Hook tests" workflow calls the winner at **24 h**, then the Edit worker re-cuts that winner 5 ways (round 2,
  aimed at the drop-off; Matteo's retention-graph note steers it), posted the next free day at least 72 h after
  round 1's last post (`R2_FLOOR_H`, enforced by `trials.py schedule`); only the round-2 winner
  goes to the grid. Logs [production/reels/LEDGER.md](production/reels/LEDGER.md), tallies which openings and edits win ([tools/trials/trials.py](tools/trials/trials.py),
  `production/trials/learnings.md`). Look: **editorial**,
  start from `production/reels/_TEMPLATE/editorial/`.
- **Writing talking heads (Matteo 2026-12-10, read before any script):**
  - **Deliver only what he films:** hooks, talking points or script, CTA, loop line. No essays unless asked.
  - **Never self-sell.** No lines saying he's real, honest, different or trustworthy, no promises about himself, no mantras ("that's what this page is about", "I can't give up"). He calls these cringe.
  - **Never a bio-dump.** A list of facts about him is "all about me, no one's gonna watch". Every reel is about the viewer or a stance; his facts only appear as proof inside a story.
  - **Every line must follow from the one before** (but / so / because). No line that comes out of nowhere.
  - **Open and close loops (Matteo 2026-12-13).** Each point answers the question the last one left and leaves a new one; the last story point closes the last loop before the CTA. Write talking points as a loop map (point, then the question it leaves). Rules: [production/trials/HOOK-RULES.md](production/trials/HOOK-RULES.md) "Keep a loop open after the hook".
  - **Story structure:** open on the stakes or the punchline, never the chronology (story openings place last in our hook tests). One specific moment, what was at stake, the turn, one line people repeat. References: content-bank/references/videos/personal-story-ref, th-santino-27-years, th-brandonsoohoo-why-fights, th-jamesharris-find-this-man, psych-ref-DeiS9s1P2al.
  - **Every reel loops.** Write each hook as <lead-in> + <hook> said in one take, e.g. "Here's why | most people train for years and look the same." The edit opens on the hook and puts the lead-in as the last words, after the CTA.
  - **Hooks:** read [production/trials/HOOK-RULES.md](production/trials/HOOK-RULES.md) first (our skip data: the hook must leave a question open, no résumé/stat or setup-only openings). Then check niche proof (production/competitors/outliers.json, ideas.json), then production/trials/learnings.md (question and contrast win here). Kallaway shape: topic + viewer in line 1, a "but", the contrarian snapback. Under 12 words, strongest word first, frame 0 moving, on-screen text 3 to 5 words that adds to the spoken line. Never "Hi, I'm". 3 hooks that look different in frame 0.
- **Trial spacing (Matteo 2026-12-11, replaces "15 min apart" for talking heads):** a reel's three variants post the same
  day hours apart, 14:30 / 17:00 / 19:00 New York, each with `hold_if_hot: true`: `tools/trials/hold.py` holds a later variant
  while a sibling posted in the last 36 h is taking off (at or above 1.25x the median of the last 30 variants), re-checks, and
  lets it go after 72 h. Set the three `not_before` times by hand; `trials.py schedule` still writes 15-minute slots.
- **US hours, one caption per variant (Matteo 2026-12-17):** trial reels go out when the US is on and India is asleep,
  14:30 to 19:30 New York (00:30 to 06:00 in India). The old 11:00 NY slot is 21:30 in India and he saw it pull an Indian
  audience; the hold guard's window is the same 14:30 to 19:30. Every variant gets its own caption file, different from the
  first line to the hashtags ("so the algo doesn't put us in 0 view jail"); it still carries the phrases the DM bot matches
  (`docs/plans/plans.json`). The post queue fails an item whose caption repeats, word for word, one posted in the last 30 days.
  Re-edits of one reel that keep its hook (edit-style tests such as `loma-recut`) go out at most two a day, four hours
  or more apart ("not spam them all too close together, if not they'll all get nerfed", then "a bit closer together
  than [one a day], we just wanna max out US viewership and genuine high value followers").
- **What wins:** identity and contrast beat instruction. Best ever: `6 SIGNS YOU WERE BORN TO BE A FIGHTER`
  (331k, caption opens `Some people train for fun.`); #2 `8 WAYS TO FIGHT LIKE A KILLER WITHOUT SPARRING 5X/WEEK`
  (161k). Barrier-removal (`You don't need X`) is spent. Reels win; carousels are unproven, retested only with
  the locked design system.

## Where things run

| Piece | Where | Doc |
|---|---|---|
| Live state (queue, cross-posts, render jobs) | Cloudflare D1 `matteofights`; JSON files in `production/schedule` are the truth until the cutover flag in `tools/cloud/cloud.json` | [tools/cloud/README.md](tools/cloud/README.md) |
| Videos | R2 `matteofights-media` (`renders/`), `media` GitHub release as fallback | [tools/cloud/README.md](tools/cloud/README.md) |
| Renders | Modal app `matteofights-render` (`tools/render/submit.py`) | [tools/render/README.md](tools/render/README.md) |
| Posting timer + router | Cloudflare Worker `matteo-ticker` (every 5 min: slots, due queue items; sends each job to GitHub or the Modal backup) | `tools/ticker/worker.js`, [tools/ops/README.md](tools/ops/README.md) |
| Backup runner (free) | Modal `matteofights-ops` runs the same workflow files when GitHub can't (minutes, billing, outage); D1 lease stops doubles; budget watcher in Health check | [tools/ops/README.md](tools/ops/README.md) |
| Posting / cross-posting / listicles | GitHub Actions: Post queue, Cross-post, Listicle factory, Control | `.github/workflows/` |
| Control center (Matteo works from here) | control.matteofights.me: Home (approve), Studio (upload footage, revision notes, talking points, live edits/renders), Results, Decide; Telegram @matteofights_control_bot | [control-site/SETUP.md](control-site/SETUP.md) |
| Edit worker / talking points (Claude, Sonnet, capped) | GitHub "Edit worker" (started by uploads + notes, 3 runs/day), "Talking points" (Mondays) | [tools/edit/WORKER.md](tools/edit/WORKER.md), [TALKING-POINTS.md](tools/edit/TALKING-POINTS.md) |
| Hook tests (no AI) | GitHub "Hook tests" every 6 h: variant numbers, 24 h verdict, round-2 re-edit job for the Edit worker, LEDGER rows, Telegram "share the winner" | `tools/trials/trials.py` |
| Health check (no AI) | GitHub "Health check" every 6 h: stuck/failed/missed reels, failed renders and workflows to Telegram | `tools/health/check.py` |
| Secrets | `secrets/*.env` locally (git-ignored), GitHub/Modal/Worker secrets remotely; `tools/cloud/set-secrets.sh` | [tools/cloud/README.md](tools/cloud/README.md) |
| Roadmap | Phases 1-4 built 2026-10-20 (D1 cutover pending, see STATUS.md) | [spec](docs/superpowers/specs/2026-10-18-run-from-anywhere-design.md) |

## Read on demand

| Task | Read |
|---|---|
| **A new talking-head clip from Matteo, start to queue (pick takes, rough-cut OK, grade, edit, sound, 2 review rounds, spaced trial reels)** | skill `talking-head-reel`, tools in [tools/editor/](tools/editor/README.md) |
| **Make or edit a reel (watch, plan, edit, test). Read first.** | [production/editing/reel-kit/PIPELINE.md](production/editing/reel-kit/PIPELINE.md) |
| How Matteo wants his reels to look (rules learned from his frame notes) | [production/editing/taste.md](production/editing/taste.md) |
| Render a reel | [tools/render/README.md](tools/render/README.md) |
| Sound effects / sound design (every edit) | skill `reel-sound-design`, `production/editing/reel-kit/editorial/sound_design.py` |
| Any caption, hook, Threads post, carousel copy | [context/creator-voice.md](context/creator-voice.md), skill `platform-captions` |
| Weekly Threads batch | skill `threads-writer` |
| **Write a talking-head script / hooks (A-E)** | skill `studio-script` (wired to this repo, read its top section), with `viral-hooks`, `viral-instagram-reels`, `going-viral`. Latest slate: `production/reels/IDEAS-2026-10-25.md` |
| Hook + caption from a hook | [production/captions/CAPTION-ENGINE.md](production/captions/CAPTION-ENGINE.md) |
| The proven viral reel format | [context/viral-format.md](context/viral-format.md) |
| What is working, from our numbers | `python -P tools/threads/report.py` |
| Competitor outliers, next video ideas | skill `competitor-ideas`, data `production/competitors/` |
| Who Matteo is, story, angles | [context/founder.md](context/founder.md) |
| Visual identity | [context/brand.md](context/brand.md) |
| Audience, hook psychology | [context/audience.md](context/audience.md) |
| Strategy, funnel, CTAs | [context/strategy.md](context/strategy.md) |
| Pillars, formats | [context/content.md](context/content.md) |
| Reel results, test history | [production/reels/LEDGER.md](production/reels/LEDGER.md) |
| Reference reels (watched) | [content-bank/references/](content-bank/references/) |
| Watch or download a video from a cloud session | [tools/video/README.md](tools/video/README.md) |
| Instagram API posting, tokens | `tools/instagram/ig.py` docstring |
| Cross-posting (Facebook, YouTube, Threads) | `tools/crosspost/crosspost.py` docstring |
| Analytics snapshots, account IDs | [context/social.md](context/social.md) |
| Connected tools / MCPs | [context/apps.md](context/apps.md) |
