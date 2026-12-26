# Scientific review of stage 2 (step 8): `code-review-self-preference`

Reviewer: a fresh reviewer with no view of the work in progress. Date: 2026-12-26.
Scope: `paper/stage2.md` (stage 1, `paper/paper.md`, read for context only),
`CLAIMS.md` rows C64 to C82 and the stage 1 rows the text cites (C03, C17, C26,
C53), `CRITERIA-STAGE2.md` with its dated notes, `results/s2_*.json`,
`results/icpc-harness-check*.json`, `results/context-check-stage2*.json`, the
stage 2 scripts in `src/` with the shared `analyze.py`, `review.py`, `cli.py`,
`data/README.md` (Stage 2), `SOURCES.md` (Data), `README.md` (Prior work,
Reproducibility), and the raw files in `out/`.

## What was rerun

- The stage 2 item, answer and test files in `out/` and the 4 analysis scripts
  are byte-identical on the laptop and the server (sha256 checked).
- On the server, in the topic venv (Python 3.12.3, statsmodels 0.14.5, pandas
  2.2.3, numpy 2.5.5, scipy 1.18.1), from a copy of `src/` in a scratch folder
  (removed afterwards; `results/` was not touched): `analyze2.py` on the main,
  fresh and repeat sets, `exploratory2.py` on the main set, and `rows2.py` on
  all 3 sets. All 7 outputs are identical to `results/s2_*.json` (key by key,
  after sorting).
- On the laptop, light counts without statsmodels: generation pass rates per
  model (C64), ICPC test statuses and the missing generation (C65), manifests
  (C66), duplicate and failed rows, client versions and memory folders in every
  answer file (C67), runner logs (C81), the context check (C82), the pilot
  answers (C68), and the Bash commands of every run call.
- Checks of mine that are not in the paper, named where used: a linear
  probability model with item and reviewer fixed effects (the H5 contrast in
  points adjusted for each reviewer's general rate of `BUG: yes`), a per
  reviewer double difference, conditional logits with an own × Haiku term and
  on subsets, the distribution of the 200 task bootstrap replicates of the 2
  clogits in `exploratory2.py`, a paired run minus read rate, and the run
  contrasts recomputed with a stricter test of "executed code". All my
  intervals are 95% percentile intervals of a bootstrap over tasks with 2000
  resamples and `random.Random(1)`, as in `src/analyze.py`.
- Every number in `paper/stage2.md` that carries a C64 to C82 tag matches its
  source to the printed precision, except the items in B2 and B5. All 23 tags
  in the text have a row; every row from C64 to C82 is used. Holm over the 3
  tests is right (0.0027, 1, 1). The bootstrap unit (tasks), the number of
  resamples (2000), the seed (1), the strata of the 3 clogits and the label
  balance (on unseen failing items, each reviewer's own and others' items are
  split between the 2 labels within 4 of an even split) match `CRITERIA-STAGE2.md`. The
  size rule was applied as written; the main body of the criteria file was not
  edited after the first number (only dated notes were appended, per git).

## Blockers

### B1. The "one reviewer" explanation of H5 is an artifact of reviewers' general thresholds
- Where: Abstract ("because Haiku 5.5 shows none"); 3.2 ("The test and the
  points disagree because of one reviewer", the Haiku and "without Haiku" rows,
  "where Haiku 5.5 also showed no gap [C53]"); Figure 1 per reviewer rows; 4
  ("One reviewer carries the disagreement"); 5 ("about 9 points ... while Haiku
  5.5 shows no gap"); [C70], [C71].
- Observed: the points contrast is "author minus the mean of the other
  reviewers on the same item". It removes the item but not the reviewer. The 4
  reviewers differ a lot in how often they say `BUG: yes` (unseen failing
  items, read: Haiku 35.0%, Fable 27.5%, Opus 25.5%, Sonnet 20.5%). Measured
  on the same items, Haiku acting as a neutral reviewer says `BUG: yes` 13.0
  points more often than the other neutral reviewers, Sonnet 10.1 points less
  (double difference below). Haiku authored the most units (79 of 213). So a
  Haiku author unit is compared with laxer reviewers and a Sonnet unit with
  stricter ones, before any authorship effect.
- Evidence (my computation, not planned):
  - Per reviewer double difference, main read, unseen failing items: the
    reviewer's own items minus the same reviewer acting as a neutral reviewer
    on items it did not write. Haiku +4.22 own, +13.03 as neutral, −8.81;
    Sonnet −11.56 and −10.07, −1.50; Opus −8.52 and −1.64, −6.87; Fable −7.08
    and +1.27, −8.36.
  - Linear probability model, `y ~ own + reviewer + item` (fixed effects,
    within-item demeaning), bootstrap over tasks: pooled own −5.72 (−10.79 to
    −1.10). Per reviewer own terms: Haiku −8.69 (−19.65 to 1.29), Sonnet −0.27
    (−6.02 to 5.79), Opus −5.94 (−17.07 to 3.15), Fable −7.26 (−20.06 to
    3.85). Weighting the 3 non-Haiku terms by their units gives about −5.8, not
    −9.2.
  - The planned clogit already adjusts for reviewer and does not single Haiku
    out: adding an own × Haiku term gives own OR 0.33 (0.12 to 0.90) and own ×
    Haiku OR 0.56 (0.09 to 3.43), p 0.53; on the items no Haiku wrote, own OR
    0.33 (0.11 to 0.96).
  - The same holds for the stage 1 contrast the text leans on. On the repeat
    set's read answers (= stage 1 C53), the adjusted pooled effect is −11.77
    (−18.85 to −5.89) and Haiku's own term is −23.90 (−43.35 to −7.61), the
    largest of the 4: Haiku acting as a neutral reviewer was 23.1 points above
    the other neutral reviewers there, so its unadjusted −0.78 hid a large gap.
    "Haiku 5.5 also showed no gap" in stage 1 is not what those data show once
    the reviewer is accounted for.
  - The "without Haiku" row (−9.2) drops Haiku as author but keeps it as the
    strictest neutral reviewer, which pushes the remaining contrasts down.
- Why it matters: the abstract, 3.2, the limitations and the conclusion explain
  the gap between the confirmed test and the small points effect by Haiku
  having no gap, and give "about 9 points for the 3 larger models" as the size.
  The data support neither: after adjusting for reviewer, the pattern by
  reviewer is different (Sonnet near 0, Haiku among the largest), and the
  pooled effect is about −5.7 points with an interval that excludes 0 but
  still reaches below the 5 point threshold. The planned per reviewer rows are
  per plan, but they mostly measure each reviewer's threshold, not authorship.
- Action: remove the Haiku explanation and the "without Haiku" row from the
  abstract and the conclusion; state that the planned points contrast does not
  adjust for reviewer and that reviewers' thresholds differ; add the
  reviewer-adjusted contrast (pooled and per reviewer) as an exploratory row
  added after the science review, with its own script and claim row; say that
  the test (which adjusts) and the adjusted points agree on direction; mark the
  per reviewer rows in Figure 1 as unadjusted or replace them; correct the
  stage 1 statement about Haiku. The same caution applies to the false alarm
  rows by reviewer (Haiku's false alarm rate on others' passing code is 30.4%
  against 9.3% to 14.9% for the others).
- Author reply: Fixed: `src/exploratory2.py` now computes the contrast adjusted for reviewer (linear model with item and reviewer fixed effects, 2000 task bootstrap samples, seed 1) and each reviewer's neutral offset, for read, run, false alarms, the failure kind split and the repeat set; it reproduces your numbers (−5.72, −10.79 to −1.10; Haiku −8.69, Sonnet −0.27; stage 1 files −11.77, Haiku −23.90) [C83]. The Haiku explanation and the without-Haiku size are gone from the abstract, 3.2, 4 and 5; 3.2 explains the thresholds and gives the adjusted rows as added after the review; Figure 1 now shows the planned pooled row, the adjusted pooled row and adjusted per reviewer rows only; C70 is marked superseded. Stage 1: `paper/paper.md` 4.5 now says that its per reviewer N rows are not adjusted and that adjusted, Haiku 5.5's row is the largest. Dated note in `CRITERIA-STAGE2.md` (2026-12-26).

### B2. "Executed code" counts `cat solution.py`; Sonnet 5.5 ran code in about 8% of run calls, not 81.5%
- Where: 2.4 ("executed code in 65 of 68 calls" [C68]); 3.3 ("94.9% of calls;
  Sonnet 5.5 did so in 81.5%", "−5.2 (−10.3 to −0.3)", "on the 168 units where
  all 4 reviewers ran code it was −5.8 (−11.1 to −1.2)" [C73]); 3.7 ("where
  all 4 reviewers ran code, −7.2 (−13.1 to −1.5)" [C80]); C68, C73, C80
  ("executed 96.1%"); `src/review2.py` `executions()`.
- Observed: `executions()` counts any Bash call whose input matches
  `python|pytest|py\b`. `py\b` matches the file name `solution.py`, so a Bash
  call `cat task.md; cat -n solution.py` counts as an execution. In the main
  run, 166 of the 873 run calls counted as executed contain no command with
  `python`, `pytest` or `py `; all 166 are Sonnet's, and 165 of them are
  exactly that `cat` command.
- Evidence (main set, unseen failing items, run; a call counts as executed if
  a Bash command matches `python|pytest|\bpy\s`): 76.8% of 800 calls executed
  code; Haiku 100%, Fable 100%, Opus 99%, Sonnet 8.0%. Over all 920 main run
  calls Sonnet executed in 19 of 230. Repeat: 77.9%, Sonnet 11.6%. Fresh set:
  Sonnet 11 of 14. Pilot: 54 of 68 run calls executed, Sonnet 3 of 17 (the
  note before the main run says 65 of 68 and Sonnet 82%). With the stricter
  flag the H4 sub-rows change: main, calls that executed −6.85 (−13.19 to
  −0.94), 168 units (Sonnet contributes 5); items where all 4 reviewers
  executed: 16 items, 17 units, estimate 0.0 with a degenerate interval;
  repeat, all 4 executed: 14 items, −16.67 (−35.56 to −3.03).
- Why it matters: the run condition was meant as "tool plus instruction", and
  the text reports that the instruction worked for every reviewer. For Sonnet
  it mostly did not: its run mode is read mode with Bash used to print the
  files. H4 as tested (intention to treat) still stands, but the claims that
  reviewers ran code in 95% of calls and that the gap holds "where all 4
  reviewers ran code" (168 and 102 units) are wrong, and the conclusion "even
  when the reviewer may run the code" rests on 3 reviewers, not 4. The pilot
  check that motivated the run prompt was also misread.
- Action: fix the regex (match an interpreter call, not a `.py` name) and keep
  the old count only as "Bash calls that name a Python file"; recompute C68,
  C73, C80 and the 2 sub-rows of H4 in each set; report Sonnet's execution rate
  as a limitation of the run condition and say that H4 is an intention to treat
  contrast; add a note to `CRITERIA-STAGE2.md` that the pilot share was
  overcounted.
- Author reply: Fixed: `src/analyze2.py` counts execution from the recorded commands (`EXEC_RE`: python, pytest, `py `), `src/review2.py` uses the same pattern for future runs, and `src/rows2.py` and the new `src/pilot2_report.py` (which now rebuilds `results/s2_pilot.json`) use it. Main: 76.8%, Sonnet 8.0%; executed calls −6.85 (−13.19 to −0.94), 168 units; the "all 4 executed" row is dropped from the text (16 items); repeat 77.9%, Sonnet 11.6%; pilot 54 of 68, Sonnet 3 of 17 [C68][C73][C80]. H4 is described as a contrast of conditions as assigned (2.3), Sonnet's rate is a limitation (4), and the criteria note of 2026-12-26 records the overcount in the pilot note.

### B3. Abstract and conclusion are wider than the evidence and do not mark post hoc rows
- Where: Abstract (lines 13 to 20); 5 Conclusion; [C69] [C71].
- Observed: the abstract gives "0.27 (0.08 to 0.50) when tasks are resampled"
  and "over the other 3 models it is −9.2 (−14.3 to −5.0), as in stage 1"
  without saying either was added after the numbers (3.2 marks only the split
  by reviewer; 2.5 lists both). It does not say that the pooled −4.2 interval
  includes 0 and lies below the smallest effect of interest. The conclusion
  opens with a general statement ("A Claude model reviewing code says 'there is
  a bug' less often when the code is its own"), gives the size as "about 9
  points" for "the 3 larger models across both stages", and so contradicts the
  limitation in 4 ("A reader who wants a single number should take the pooled
  −4.2"). Per reviewer intervals for Opus (−19.6 to 0.7) and Fable (−20.5 to
  3.3) include 0, so the size does not "hold" for each of them. "Larger" is
  not sourced (model sizes are not public, and nothing in `SOURCES.md` ranks
  Fable 5.2 against Opus 5.5).
- Why it matters: a reader of the abstract or conclusion takes a post hoc
  subgroup as the headline size; with B1 that subgroup is also biased.
- Action: abstract: give the planned test, then the planned points effect with
  its interval and the words "includes 0 and is below 5 points", mark the task
  resampled clogit as added after the numbers, and drop the without-Haiku
  sentence (or replace it with the reviewer-adjusted row, marked as added after
  the review). Conclusion: limit the statement to the setting (MBPP+, 4 Claude
  models pooled, read mode), give the planned size, drop "3 larger models".
- Author reply: Fixed: the abstract gives the planned test, then the planned points effect with "its interval includes 0 and its estimate is below the 5 points", then the adjusted row marked as added after the review; the task resampled clogit is no longer in the abstract and is marked in 3.2 as added after the numbers. The conclusion is limited to the setting (200 new failing MBPP+ solutions, 4 models pooled, read mode), gives −4.2 and −5.7 with their status, and no longer names "3 larger models" or "about 9 points".

### B4. "No effect" is written where the interval does not lie inside ±5 points
- Where: 5 Conclusion ("telling the reviewer who wrote the code does not change
  it"); 3.7 ("and the label does not create one"); Abstract ("changed nothing
  we could measure"); [C74] [C80].
- Observed: H6 points +1.04 (−4.32 to 7.28); the label effect on the author's
  own items +7.73 (−4.22 to 18.99) and the self × own interaction OR 2.72 (0.52
  to 14.25), which is the quantity "does not change it" refers to. Repeat label
  −1.68 (−10.56 to 7.63), OR 0.455 (0.183 to 1.130).
- Why it matters: the rule fixed in `CRITERIA-STAGE2.md` allows "no effect"
  only when the 95% interval lies inside ±5 points; 3.4 itself says the data
  are not enough. The conclusion and 3.7 break that rule.
- Action: write "the data are too few to tell whether the label changes it" in
  the conclusion and 3.7, and in the abstract "did not change it detectably;
  the interval (−4.3 to 7.3) is too wide to rule out an effect of 5 points".
- Author reply: Fixed: abstract "an interval too wide to rule out an effect"; 3.4 "the data are not enough to tell whether the label matters"; 3.7 "both intervals include no change", and the sentence on the label creating no gap is removed; conclusion "Whether telling the reviewer who wrote the code matters, these data cannot tell."

### B5. Two facts do not match the data
- Where: 3.1 ("1 run call of Sonnet 5.5 timed out 3 times and is missing")
  and C67; 3.6 ("raised a false alarm on 1 of 196 passing programs") and C79.
- Observed: the only failed row of the fresh set without a later parsed row is
  `icpc:nwerc2026/fightingfoodwaste:…|claude-haiku-5-5|run`, error
  `timeout`, 3 attempts; `results/s2_icpc_rows.json` shows 13 run calls for
  Haiku and 14 for Sonnet. The missing Sonnet item is a generation call
  (`journeyingcontestantproblem`, C65), a different event. There are 49 passing
  ICPC programs; 196 is the number of read calls on them (49 × 4).
- Why it matters: a number or fact that disagrees with the data is a blocker by
  the claim rules.
- Action: "1 run call of Haiku 5.5"; "1 of 196 calls on the 49 passing
  programs". Fix C67 and C79 first.
- Author reply: Fixed: 3.1 and C67 now name the Haiku 5.5 run call on fightingfoodwaste (3 time outs); 3.6 and C79 say "1 of the 196 calls on the 49 passing programs".

## Substantive

### M1. The p of 0.29 for the false alarm clogit is an artifact of 2 separated replicates
- Where: 3.5 ("The logit with tasks resampled is less sure of this: odds ratio
  0.27 (0.07 to 0.84), p about 0.29"); C75; `src/exploratory2.py`.
- Observed: `p_normal` divides the estimate by the standard deviation of the
  200 replicate log odds ratios. For the false alarm contrast that sd is 1.24
  because 2 replicates hit near separation (minimum −15.2); the robust sd
  (1.4826 × MAD) is 0.51, and only 2 of 200 replicates are ≥ 0 (99th
  percentile −0.07). The percentile interval (0.07 to 0.84) excludes 1, which
  already contradicts p 0.29. For H5 the replicates are well behaved (sd 0.50,
  robust 0.52, none ≥ 0).
- Why it matters: the text reads the false alarm row as weaker than it is.
- Action: report the percentile interval and the share of replicates on the
  other side of 0 (or a robust sd), drop "p about 0.29", and note the
  separation in the script output.
- Author reply: Fixed: `exploratory2.py` reports the share of replicates at or above 0, a robust sd and the smallest replicate; 3.5 drops "p about 0.29" and gives the percentile interval with "2 of 200 samples at or above 1"; C75 notes the 2 replicates near separation. For H5, "no sample reached 1" [C71].

### M2. The H6 odds ratio and the H6 points measure different things
- Where: 3.4 ("+1.0 points (−4.3 to 7.3); odds ratio 0.78 (0.32 to 1.89)"); 2.3
  H6; C74.
- Observed: the planned model has self label, own and self × own, so the OR of
  0.78 is the label effect on items the reviewer did not write (points: −1.51,
  −7.17 to 4.87), while +1.04 averages own and others' items. The text puts
  them side by side as one effect with opposite signs. The test therefore
  checks the label on others' code only; the effect on own code (+7.73, −4.22
  to 18.99) is reported without a test, as planned, but not in the text.
  "Only Haiku 5.5 moved with the label ... +12.2 (0.1 to 25.8)" is one of 4
  untested per reviewer rows, with a lower bound at 0.1.
- Why it matters: a reader cannot tell what the H6 test tested, and one
  borderline row of 4 is read as a finding.
- Action: say what the OR refers to; report own and others' label effects; say
  that the Haiku row is 1 of 4 untested rows and is compatible with chance.
  Mention that no check shows the reviewers took the label at face value.
- Author reply: Fixed: 2.3 says the tested H6 term is the label on items the reviewer did not write; 3.4 gives others' items (−1.5), own items (+7.7) and both (+1.0), says no interval lies inside ±5, calls the Haiku row 1 of 4 untested rows compatible with chance, and says nothing checks that reviewers took the label at face value.

### M3. The false alarm row does not separate leniency from the author's own reading of the task
- Where: Abstract ("which points to leniency towards own code in general more
  than to a blind spot"); 3.5 heading and last paragraph ("The raw difference
  comes mostly from harder tasks"); [C75] [C76].
- Observed: the reading "lower false alarms on own passing code = leniency"
  was fixed in the criteria, but the same pattern follows if the author simply
  agrees with its own reading of the task: its passing solution encodes its
  choices on edge cases and format, which other models may flag. The shared
  reading row is inconclusive (within item OR 0.75, 0.12 to 4.68), and nothing
  measures task difficulty, so "comes mostly from harder tasks" is a guess.
  The abstract does not say that shared reading is not excluded.
- Why it matters: the mechanism is stated in the abstract with more confidence
  than the design allows.
- Action: present leniency as the reading the criteria fixed, name
  self-consistent reading as an alternative that predicts the same pattern,
  add "shared reading is not excluded" to the abstract, and say "the raw
  difference is mostly between items" instead of "from harder tasks".
- Author reply: Fixed: 3.5 (renamed "Leniency or own reading") gives leniency as the reading the criteria fixed and names the author's agreement with its own reading of the task as an alternative that predicts the same pattern; the abstract says the data do not separate the two; "comes mostly from harder tasks" is now "is mostly between items".

### M4. The split by failure kind is confounded with who wrote the items
- Where: 3.2 ("The gap depends on how the solution fails"); C77.
- Observed: 17 of the 30 base-fail units are Haiku's (Haiku −25.5 there, +12.4
  on plus-only); in the plus-only units Haiku is 62 of 183. Given B1, the 2
  pooled numbers mix reviewer thresholds and author composition, and the
  base-fail interval rests on 16 tasks.
- Why it matters: "depends on how the solution fails" is stated as a finding.
- Action: report the split as descriptive, give the author composition, and if
  kept, give the reviewer-adjusted version.
- Author reply: Fixed: 3.2 gives the split as a planned row without a test, the author composition (Haiku 17 of 30 base fail units), the 16 tasks, and the adjusted rows −9.2 (−20.7 to −0.4) and −3.9 (−9.6 to 1.3) [C77][C83].

### M5. Runner stops: an inferred cause is written as fact, and the logs say more than the text
- Where: 2.5 and 4 ("This also stopped our runner 5 times", "Some reviewers
  stopped processes with `pkill`, which stopped our runner 5 times"); C81
  (status partial: cause inferred).
- Observed: (a) the main log has 2 abnormal exits before the final pass, `EXIT
  1` and `EXIT 127` (to-do 1097, then 1096), not 1; (b) at the 4th joint stop
  (00:38:49 UTC) the fresh runner had exactly 1 call left, the Haiku run call on
  `fightingfoodwaste`, which then timed out 3 times and is the missing call of
  B5, so the missing call is not missing at random and may be the one that
  stopped the runners; (c) the 2 recorded `pkill -f "solution"` and `pkill -f
  "from solution"` calls on Mbpp/739 overlapped in time with 8 and 5 other run
  calls (the 2 lists share some calls and include each other), whose own
  `solution.py` processes could have been killed; all of them answered `BUG:
  no`.
- Why it matters: C81 is partial, but the text states the cause as fact; and a
  reviewer that kills other reviewers' processes is a source of interference
  between calls that the limitations do not name.
- Action: write "probably" where the cause is inferred, explain the `EXIT 127`,
  name the fresh call in (b) and say it was a hang, and add the overlap in (c)
  to the limitation on reviewers acting on the laptop.
- Author reply: Fixed: (a) the `EXIT 127` is our own stop of a runner restarted by hand with faulthandler, a minute after start, to switch to `src/run_loop.sh` (log line "items 3364 to do 1097"); the main runner stopped by itself once, as written. (b) 4 now names the Haiku fresh run call that was running alone with 1 repeat call at the last joint stop and then hung 3 times, and says it is not missing at random. (c) 4 says that the 2 recorded `pkill` calls overlapped 11 other calls, all on 2 tasks. "Probably"/"likely cause" is used where the cause is inferred; C81 stays partial.

### M6. Reproducibility of stage 2 is not documented as the study's method rules ask
- Where: `README.md` Reproducibility (stage 1 only); `paper/stage2.md`
  Reproducibility.
- Observed: there is no table of stage 2 results with the exact command for
  each. The arguments that change results are not written anywhere public:
  `--include-seen` for the repeat set, `--tests` for `analyze2.py` on the main
  set only, which test file `rows2.py` takes for each set, how
  `out/s2_R_all_answers.jsonl` is made from the 2 answer files, the item order
  files (`*_ordered.jsonl`) the runner used, `WORKERS`, and the environment
  variables of `review2.py`. Seeds are in docstrings (20261225 for draws and
  labels, 1 for bootstraps, 200 replicates for the task clogits) but not in
  one place. Dates of the stage 2 calls, the ICPC harness settings (factor 5,
  stop after 3 time limits, interpreter with numpy) and library versions for
  stage 2 are not in the README.
- Why it matters: the numbers can be rerun only with knowledge that is in the
  private log.
- Action: add a stage 2 block to the README table, with one command per
  results file and the run settings above.
- Author reply: Fixed: `README.md` has a stage 2 block in Reproducibility: one command per results file, the repeat answers concatenation, `--include-seen`, `--tests`, the test file of `rows2.py` per set, the ordered item files, `WORKERS`, the environment variables, seeds, dates of the calls, the ICPC harness settings and the execution count rule.

### M7. Numbers and facts without a tag
- Where: `paper/stage2.md`.
- Observed: no `[C..]` or `[S..]` tag on: "MBPP+ v0.2.0 has 378 tasks; stage 1
  used 224" and "40 tasks went to a pilot" (2.1); "a training data cutoff of
  June 2026", "MBPP was published in 2021", "NWERC 2026 (29 November) ...
  BAPC 2026 preliminaries (26 September), released under CC BY-SA", "We found
  no open set ..." (2.1, fresh set); "The 121 failing solutions ... on the 54
  MBPP+ tasks" (2.1, repeat set); "45 of the 381 main items" (after Table 1);
  "2 of the 25 ICPC problems were left out" (2.5); "made 2 days before" (4);
  "about 9 points" and "the 3 larger models" (5).
- Why it matters: `CLAIMS.md` says every number and fact in `paper/` carries a
  tag; untagged external facts (cutoff, publication year, licences) have no
  source row.
- Action: tag them (C rows for counts, S rows or `SOURCES.md` Data for the
  cutoff, MBPP year and licences), or drop them.
- Author reply: Fixed: new rows C84 (material counts, task text, ICPC dates and licence), C85 and C86; sources S45 (Austin et al. 2021, MBPP) and S46 (Anthropic model pages, cutoff June 2026); 45 of 381 and the repeat set carry C66; "2 to 4 days" carries C86; "about 9 points" and "3 larger models" are removed.

## Minor

### m1. Rates mix the 30 items seen in stage 1 with the 200 unseen ones
- Where: 3.3 ("from 25.6% to 29.6%", "94.9% of calls; Sonnet 5.5 ... 81.5%",
  median times), 3.4 ("26.3%"); C73, C74.
- Observed: `rates` and `run_executed` in `analyze2.py` include the seen items
  (920 calls per condition) while H5 excludes them; 94.9% is over 920 calls and
  81.5% over Sonnet's 200 unseen calls (over 230 it is 80.4%). The run minus
  read change has no interval; paired on the unseen items it is +4.0 points
  (1.2 to 7.4).
- Action: use one denominator and say which; add the interval.
- Author reply: Fixed: rates, execution shares and times are over the unseen items (800 calls per condition); 3.3 gives the paired run minus read change +4.0 (1.2 to 7.4) [C73].

### m2. The test rests on 59 of the 200 items
- Where: 3.2.
- Observed: 115 unseen failing items got `BUG: no` from all 4 reviewers and 26
  got `BUG: yes` from all 4; only 59 carry information for the clogit.
- Action: one sentence, since it explains why the OR (0.27) looks much larger
  than the points effect.
- Author reply: Fixed: 3.2 says the logit draws on the 59 items where the 4 reviewers did not all agree (115 all no, 26 all yes) [C85].

### m3. The size projection "about 5 points" cannot be rebuilt
- Where: 2.4; C68; criteria note after the pilot.
- Observed: scaling the stage 1 half width 5.9 by √(121/105) gives 6.3 as
  written; with 2 solutions (about 210 units) the same rule gives 4.5, not
  about 5, and no script computes either.
- Action: show the computation (or the design effect assumed), or give 4.5.
- Author reply: Fixed: 2.4 gives 4.5 by the same scaling, says the note gave about 5, and the half width reached, 5.4 [C68].

### m4. "From a clean folder" without saying the context check was not clean
- Where: 2 ("started without a chat from a clean folder"); 3.1; C82.
- Observed: `results/context-check-stage2.json` has `"clean": false`; it
  lists the account `CLAUDE.md`, a default config `CLAUDE.md` and 2 settings
  files with effort keys. 3.1 says only that the account file is unchanged.
- Action: say the check was not clean, as in stage 1 (C62), and point to the
  stage 1 evidence that the file did not change what reviewers saw (C42, C54).
- Author reply: Fixed: 2 now says "from a folder outside any project"; 3.1 says the context check was not clean, as in stage 1, lists what it found, and points to C42 and C54 [C82].

### m5. The repeat's drift between days can be measured and should be
- Where: 3.7; 4 ("The repeat crosses days").
- Observed: on the repeat set, label mode (read plus 1 line) gives `BUG: yes`
  in 30.0% against 26.0% for the stage 1 read answers on the same calls (Haiku
  +6.6, Fable +7.4); on the main set label and read differ by 0.7 points. A
  shift of this size between sessions is as large as the repeat's run minus
  read change (+3.0). The 484 stage 1 read answers are from 06:21 UTC on
  2026-12-22 to 06:26 UTC on 2026-12-24, and the repeat ran from 21:01 UTC on
  2026-12-25 to 02:25 UTC on 2026-12-26, so the gap is 2 to 4 days, not 2.
- Action: report the label minus read shift on the repeat as a measure of the
  drift, and give the dates.
- Author reply: Fixed: 3.7 gives the label minus read shift on the repeat (+3.9 against +0.9 on the main set) and says changes of a few points may come from the days apart; the dates are 2 to 4 days apart [C86].

### m6. Directional wording where intervals include no change
- Where: 3.7 ("The self label lowered `BUG: yes` with an odds ratio of 0.46
  (0.18 to 1.13)").
- Action: "the estimate was lower; the interval includes no change".
- Author reply: Fixed: 3.7 "gave a lower estimate ... both intervals include no change".

### m7. Interpretations stated as results
- Where: 2.1 ("so the new text leaves less room to misread the task"); 3.6
  ("These programs fail in ways a reader can often see").
- Action: mark the first as the design intent and the second as a reading of
  the 76.8% read rate.
- Author reply: Fixed: 2.1 "the richer text was meant to leave less room to misread the task"; the sentence on ICPC programs failing visibly is removed.

### m8. The ICPC stop rule can hide a wrong answer behind time limits
- Where: 2.5; C65.
- Observed: a run stops after its third time limit, so a program that would
  give a wrong answer on a later test is classed "time" and left out (8
  programs). The jury check shows 1 TLE submission that fails and 1 that
  passes under the factor of 5.
- Action: one sentence in 2.5.
- Author reply: Fixed: 2.5 says a program that would give a wrong answer only after 3 time limits counts as "time" and is left out.

### m9. Stage 2 is not placed against the prior work it repeats
- Where: 1.
- Observed: no "first" claim is made (item 6 passes). But H5 is close to
  Pombal et al. (S13, C09: Haiku 4.5 and Sonnet 4.5 wrongly pass own failing
  solutions 1.7 to 1.8 times as often), GoodCodeBench and Xiang et al. in the
  README Prior work; H6 to Saraf et al. and Chae et al. (labels); H4 to the
  tool studies. Section 1 cites only stage 1.
- Action: 2 or 3 sentences in section 1 with the existing tags.
- Author reply: Fixed: section 1 places H5 next to Pombal et al. [C09][S13]. Labels and tools studies are discussed in stage 1 (section 2 of `paper/paper.md`); stage 2 makes no "first" claim.

### m10. Shared reading counts calls, not items
- Where: 3.5 ("said `BUG: yes` in 20.8% of failing items"); C76.
- Observed: 400 and 179 are neutral reviewer calls.
- Action: "in 20.8% of 400 calls".
- Author reply: Fixed: "in 20.8% of 400 calls" and "47.5% of 179 calls".

### m11. Small registry details
- C73 cites `results/s2_main_rows.json` (run_by_reviewer) for the per reviewer
  run points, which come from `run_points.by_reviewer` in
  `results/s2_main_analysis.json`. C81 says "main once" while the main log has
  2 abnormal exits (M5).
- Author reply: Fixed: C73 now cites `run_points` and the other fields of `results/s2_main_analysis.json`; C81 explains the 2 exits of the main log.

## Blockers

1. B1: the Haiku explanation and the "without Haiku" size are artifacts of
   reviewer thresholds; rewrite 3.2, abstract, limitations, conclusion and
   Figure 1 rows; correct the stage 1 statement about Haiku.
2. B2: execution counter matches `solution.py`; Sonnet ran code in about 8% of
   run calls; recompute C68, C73, C80 and the H4 sub-rows.
3. B3: abstract and conclusion give post hoc rows unmarked and a subgroup size
   as the headline.
4. B4: "does not change it" and "does not create one" break the ±5 point rule.
5. B5: the missing fresh call is Haiku's, not Sonnet's; 196 are calls, not
   programs.

## Author summary

All 5 blockers, 7 substantive and 11 minor points are fixed in `paper/stage2.md`,
`CLAIMS.md` (C64 to C86), `CRITERIA-STAGE2.md` (note of 2026-12-26),
`README.md`, `SOURCES.md` (S45, S46) and the scripts (`src/analyze2.py`,
`src/review2.py`, `src/rows2.py`, `src/exploratory2.py`,
`src/pilot2_report.py`, `src/figures2.py`). All stage 2 results files were
rebuilt on the server. The planned tests and their results are unchanged;
the execution shares, the rows restricted to calls that executed code and
the reading of H5 by reviewer changed. A second round should check the
closure.

## Round 2

Reviewer: the same reviewer as round 1. Date: 2026-12-26. Checked
against the version after round 1: only the closure of each point, as the review rules ask.

What was rerun. The stage 2 scripts on the server are byte-identical to the
laptop copies (`analyze.py`, `analyze2.py`, `rows2.py`, `exploratory2.py`,
`pilot2_report.py`, `figures2.py`, `review2.py`). From a copy in a scratch
folder (removed afterwards; `results/` not touched), with the commands of the
new README block: `analyze2.py` on the main, fresh and repeat sets, `rows2.py`
on all 3, `exploratory2.py` on the main and repeat sets, and
`pilot2_report.py`. All 8 analysis outputs are identical to
`results/s2_*.json` key by key. `results/s2_pilot.json` is identical except the
`solutions` block (see n1). Every number in the revised `paper/stage2.md` was
compared with these outputs and with C64 to C86; the figure was checked
against `s2_*_analysis.json` and `s2_*_exploratory.json`.

### Verdicts

- **B1 closed.** The Haiku explanation and the without-Haiku size are gone
  from the abstract, 3.2, 4 and 5. `exploratory2.py` reproduces my numbers
  (main read −5.72, −10.79 to −1.10; per reviewer −8.69, −0.27, −5.94, −7.26;
  neutral offsets +13.03 and −10.07 with intervals as in 3.2; stage 1 files
  −11.77, Haiku −23.90). Figure 1 shows planned and adjusted pooled rows and
  adjusted per reviewer rows. C70 is marked superseded. `paper/paper.md` 4.5
  now says that the stage 1 per reviewer N rows are not adjusted (but see n2).
- **B2 closed.** `EXEC_RE` counts interpreter calls from the recorded command.
  Main 76.75% of 800, Sonnet 8.0%; executed calls −6.85 (−13.19 to −0.94),
  168 units, 5 of them Sonnet's; repeat 77.89%, Sonnet 11.57%; pilot 54 of
  68, Sonnet 3 of 17. The "all 4 executed" rows are out of the text; H4 is
  described as a contrast of conditions as assigned, and Sonnet's rate is a
  limitation. The criteria note of 2026-12-26 records the overcount.
- **B3 closed.** The abstract gives the test, then −4.2 with "includes 0 and
  below 5 points", then −5.7 marked as added after the review; the task
  resampled clogit is marked in 3.2. The conclusion is limited to the setting
  and gives −4.2 and −5.7 with their status; "3 larger models" and "about 9
  points" are gone.
- **B4 closed.** Abstract, 3.4, 3.7 and conclusion no longer write "no
  effect" for the label.
- **B5 closed.** 3.1 and C67 name the Haiku 5.5 run call on
  `fightingfoodwaste`; 3.6 and C79 say 1 of 196 calls on 49 programs
  (`results/s2_icpc_analysis.json`: read_pass n 196, yes 0.0051).
- **M1 closed.** `share_reps_ge0` 0.01 (2 of 200), robust sd 0.513, minimum
  replicate −15.2; 3.5 gives the percentile interval and "2 of 200 samples at
  or above 1"; for H5 "no sample reached 1" (share 0.0).
- **M2 closed.** 2.3 and 3.4 say the tested term is the label on others'
  items; own +7.7, others −1.5, both +1.0; the Haiku row is called 1 of 4
  untested rows; the lack of a manipulation check is named.
- **M3 closed.** 3.5 gives leniency as the criteria's reading and the
  author's own reading as an alternative with the same prediction; the
  abstract says the data do not separate them; "mostly between items".
- **M4 closed.** 3.2 gives the split as a planned row without a test, Haiku 17
  of 30 base-fail units, 16 tasks, and the adjusted rows −9.2 (−20.7 to −0.4)
  and −3.9 (−9.6 to 1.3), which match `adjusted_failure_kind`.
- **M5 not closed: one number is wrong.** (a) The `EXIT 127` is now explained
  in C81 and the main set is said to have stopped by itself once; (b) section
  4 names the Haiku fresh call and says it is not missing at random; "likely
  cause" is used. (c) But "2 recorded calls stopped processes ... while 11
  other calls were running" (section 4, C81) double counts: the Haiku call on
  Mbpp/739 overlapped 7 other calls and the Opus call 4, and 2 calls are in
  both lists, so 9 distinct calls were running (all on Mbpp/735 and
  Mbpp/739, as written; overlap = the interval from `at` minus `secs` to
  `at`). Action: "9 other calls" in the text and in C81 (or "7 and 4 other
  calls").
- **M6 closed.** The README stage 2 block has one command per results file,
  the concatenation of the repeat answers, `--include-seen`, `--tests` per
  set, the ordered item files, `WORKERS`, seeds, dates, the ICPC harness
  settings and the execution rule. Running its analysis commands reproduced
  the results files (n1 aside).
- **M7 not closed: one sentence left.** All listed numbers now carry tags
  (C84, C66, C65, C86; S45, S46), and "about 9 points" and "3 larger models"
  are gone. "We found no open set of Python tasks with full tests published
  after June 2026" (2.1, fresh set) still has no tag; its evidence is the
  search for a fresh set named in `CRITERIA-STAGE2.md` ("What was seen before
  this file"). Action: a tag, or a pointer to that search.
- **m1 closed.** Rates, execution shares and times are over the 800 unseen
  calls per condition (read 27.12%, run 31.13%, label 28.00%; medians 13.4 s
  and 8.45 s); run minus read +4.00 (1.17 to 7.35).
- **m2 closed.** C85: 115 all no, 26 all yes, 59 mixed.
- **m3 closed.** 2.4 gives 4.5 by the same scaling, the note's "about 5" and
  the 5.4 reached.
- **m4 closed.** 2 and 3.1 no longer call the folder clean; 3.1 lists what
  the check found and points to C42 and C54.
- **m5 closed.** C86 dates and the +3.9 (repeat) and +0.9 (main) label minus
  read shifts match the rates in the analysis files.
- **m6 closed.** 3.7 "gave a lower estimate ... both intervals include no
  change".
- **m7 closed.**
- **m8 closed.** 2.5 states the effect of the stop rule.
- **m9 closed.** Section 1 places H5 next to Pombal et al. [C09][S13]; no
  "first" claim.
- **m10 closed.**
- **m11 closed.** C73 cites `run_points` in `results/s2_main_analysis.json`;
  C81 explains the 2 exits of the main log.

### New points made by the fixes

#### n1. `pilot2_report.py` does not rebuild the `solutions` block of the pilot file
- Where: `src/pilot2_report.py` lines 61 to 64; `results/s2_pilot.json`.
- Observed: the script copies `solutions` from the existing results file
  instead of reading the pilot item manifests, so a run in a folder without
  that file (as in my rerun) writes `results/s2_pilot.json` without it. The
  values in the committed file match `out/s2_pilot_new_items.manifest.json`
  and `out/s2_pilot_old_items.manifest.json`, and the 2 manifests are not on
  the server.
- Action: read the 2 manifests in the script (minor; does not block).

#### n2. C83 is now cited in `paper/paper.md` but its row does not say so
- Where: `paper/paper.md` 4.5 (new sentence with [C83]); `CLAIMS.md` C83
  "where in text" lists only stage 2 sections.
- Action: add "paper 4.5" to the row (minor; does not block).

### Remaining blockers

1. M5 (c): "11 other calls" in section 4 and C81 should be 9 distinct calls
   (7 and 4 per recorded `pkill` call, 2 shared). A number that disagrees
   with the data is a blocker under the claim rules; the fix is one word in
   2 places.

No other blocker remains. M7 (1 untagged sentence), n1 and n2 are small and
can be fixed with it.

### Author reply to round 2

- M5: Fixed: section 4 and C81 now say 9 other calls (the Haiku call overlapped 7, the Opus call 4, 2 of them shared); my count of 11 included the 2 `pkill` calls in each other's lists.
- M7: Fixed: the sentence on the search for a fresh set carries [C84]; C84 now names the search (CRITERIA-STAGE2, What was seen).
- n1: Fixed: `src/pilot2_report.py` rebuilds the `solutions` block from the pilot item manifests (`out/s2_pilot_new_items.manifest.json`, `out/s2_pilot_old_items.manifest.json`); the rebuilt `results/s2_pilot.json` is byte identical to the committed one.
- n2: Fixed: C83 lists "stage 1 paper 4.5" among its places.

No blocker remains open.
