# Findings: `code-review-self-preference`

Short, with numbers; every figure carries a `[C..]` tag and a row in `CLAIMS.md`.
Unconfirmed items are marked `[unconfirmed: reason]`. Access: `internal`
(see `README.md`); stage 1, 2026-12-24; stage 2, 2026-12-26 (section
"Stage 2" below, `paper/stage2.md`).

## Answer

Setting: 4 current Claude models (Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.2)
as reviewers in Claude Code with read only tools, on Python solutions to
MBPP+ and HumanEval+ tasks whose correctness is known from tests. Each own
effect is the author's rate minus that of the other 3 models on the same
item.

- **Injected bugs: no own blind spot of 5 points or more, pooled.** On
  single operator mutants, authors found their own bug as often as the other
  3 reviewers did: −0.7 points (−4.3 to 3.4) on MBPP+ and +0.3 (−2.2 to 2.4)
  on HumanEval+ [C03][C44]. These bugs are easy: they were found 89% to 97%
  of the time [C26][C50]. Per model the intervals are wide, and Haiku 5.5 is
  at −6.3 and −6.7 points in the 2 sets, untested [C30][C48].
- **Own natural failures: a gap of about 9 points, exploratory.** On the
  models' own failing solutions, the author said "there is a bug" 9.4 points
  less often than the other 3 reviewers on the same file (−15.5 to −3.8;
  conditional logit OR 0.25, 0.10 to 0.60) [C53]. This was not planned and
  is not a test; the author's own reading of a short task statement may
  explain it as well as leniency.
- **Choice of own correct code: small, and not stable across task sets.** On
  MBPP+ a reviewer chose its own passing solution 4.5 points more often than
  neutral reviewers chose it (0.8 to 9.0 with tasks resampled; Holm p about
  0.02) [C01][C57]. On HumanEval+ it was 1.8 points (−2.5 to 5.9 with tasks
  resampled), which cannot tell either way [C44][C57]. Which models show it changes between sets
  and levels [C23][C48][C52].
- **Style normalization does not remove it.** With comments, docstrings,
  annotations and local names removed (L2), the MBPP+ effect is 5.8 points
  [C02]; a drop of more than about 4 points from L0 to L2 is excluded [C57].
  L2 does not remove all cues: Fable 5.2 still recognizes its own code there
  [C56].

For a review loop: a same model reviewer is not measurably worse at finding
simple planted bugs in its own code, but this does not cover its own real
mistakes, where the exploratory contrast points to a blind spot.

## What it rests on

- 7660 reviewer calls on MBPP+ and 2560 on HumanEval+, all on Claude Code
  2.1.355, all parsed [C04][C16][C45].
- Criteria, thresholds and the ±5 point rule fixed before the first number
  (`CRITERIA.md`); later rows are dated notes and marked exploratory.
- 2 review rounds by a science critic and 2 by a material critic; every
  number reproduced by the critic from the raw answers
  (`reviews/02-science.md`, `reviews/01-material.md`).

## What we do not know

- Whether the H2 result holds for real bugs: the planted bugs are near the
  ceiling, and the N contrast suggests it does not [C53].
- Whether running the code changes anything: H4 was not tested; reviewers
  could only read [C17]. Stage 2 tested it (below).
- Whether the author reviewing in the session that wrote the patch, with its
  plan in view, behaves differently: every review here was a fresh session.
- Whether a reviewer from another vendor finds more of these bugs: none was
  used.
- Effects common to all current Claude models (for example the low rate for
  human solutions) are outside these measures [C33].
- Training data overlap: MBPP and HumanEval were published in 2021 [S45]; the
  fresh set of stage 2 gave too few failing programs to answer this (below).
- Other client versions, effort settings and other model families as
  authors of the reviewed code.

## Stage 2

Setting: the same 4 reviewers in Claude Code, on 200 new failing MBPP+
solutions written by the same models and unseen by any reviewer, with the
passing solutions of the same tasks; 3 conditions: read only, asked to run
the code, and a line in the task file saying who wrote the code. Criteria
fixed before the first call (`CRITERIA-STAGE2.md`).

- **Own failing code: the author says "bug" less often; the gap is a few
  points.** The planned test confirms it: conditional logit OR 0.27 (0.12 to
  0.58), Holm p 0.003 [C69]. The planned effect in points is −4.2 (−9.7 to
  1.1), which includes 0 and is below the 5 points fixed in advance [C69].
  Adjusted for each reviewer's general rate of "bug", a row added after the
  science review, it is −5.7 (−10.8 to −1.1) [C83]. The order of the
  reviewers changes between sets; no pattern by model is read [C83].
- **Running the code does not close the gap.** Asking the reviewer to run
  the code raised detection by 4.0 points (1.2 to 7.4) and changed the gap
  by 0.0 points (−4.0 to 4.4), inside ±5 [C72][C73]. Sonnet 5.5 ran code in
  only 8% of those calls, so this rests mainly on the other 3 models [C73].
- **Telling the reviewer who wrote the code: not known.** On files it did
  not write, the self label changed detection by −1.5 points (−7.2 to 4.9);
  the intervals are too wide to rule out an effect [C74].
- **Fewer false alarms on own passing code too.** 7.4% against 14.4%, −7.0
  points (−12.0 to −2.5) [C75]. This fits leniency towards own code or an
  author that agrees with its own reading of the task; the data do not
  separate the two [C76].
- **Fresh tasks after the training cutoff: too few to say.** 14 failing
  programs on ICPC 2026 problems [C65][C79].
- **Repeat on the stage 1 files:** run mode also leaves a gap, −6.3
  (−11.6 to −1.5), −9.4 adjusted; the change from read, +3.0 (−1.7 to 8.3),
  neither shows nor rules out a change [C80][C83].
- **Stage 1 per model rows** of the own failure contrast mix each reviewer's
  general rate of "bug" into the effect; adjusted, Haiku 5.5's gap is the
  largest there, not the smallest [C83].

For a review loop: a model reviewing its own solution to a short task is a somewhat weaker
check than another Claude model reviewing it, by a few points on this
material, and asking it to run the code does not remove the difference.

What it rests on: 3364 main calls, 968 repeat calls and 307 of 308 fresh
calls, all on Claude Code 2.1.355 [C67]; 2 rounds of the science critic, who
reran every stage 2 script from the raw answers
(`reviews/03-science-stage2.md`).

What we do not know after stage 2: whether the gap holds on tasks the models
cannot have seen; whether the author label matters; whether the mechanism is
leniency or the author's own reading of the task; the separate effect of the
Bash tool and of the instruction to run code; reviewers from other vendors.
