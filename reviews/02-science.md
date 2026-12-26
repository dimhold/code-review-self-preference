# Scientific review (step 8): `code-review-self-preference`

Reviewer: a fresh reviewer with no view of the work in progress. Date: 2026-12-24.
Scope: `paper/paper.md`, `CLAIMS.md`, `CRITERIA.md`, `README.md`, `FINDINGS.md`,
`results/`, `src/`, `data/`, `reviews/01-material.md`, and the raw files in `out/`.

## What was rerun

- `out/*_items.jsonl` and `out/*_answers.jsonl` are byte-identical on the laptop and
  the server (sha256 checked).
- `src/analyze.py` (main and repeat) and `src/describe.py` (main and repeat) were rerun
  on the server in the topic venv (Python 3.12.3, statsmodels 0.14.5, pandas 2.2.3,
  numpy 2.5.5, scipy 1.18.1), from a copy of `src/` in a scratch folder, so `results/`
  was not touched. All 4 outputs match `results/*.json` to 1e-3 relative. The only
  differences are in the 5th significant digit of the variational Bayes p-values.
- An independent pure-Python reimplementation (my own code, not `src/`) of every point
  estimate and bootstrap reproduces H1 (L0, L2, per reviewer, by opponent), H2 (L0,
  L2, per reviewer, ±1 line, both sensitivity rows), H3 in points, Table 1 counts, the
  choice matrix, position, the longer-wins rule, false alarms, N rates, recognition,
  call counts, attempts, client versions, days, Bash attempts and the median call time.
  Every number in `paper/paper.md` that carries a `[C..]` tag with an `out:` evidence
  matches its source to the printed precision. All 51 tags have a row and every row is
  used.
- Source numbers C05, C06, C09 and C11 were checked against the quotes in `SOURCES.md`.
  C11 was also checked against the arXiv abstract of S28 (see m13).
- Extra checks of mine, not in the paper, are named where used: task-level cluster
  bootstraps, a conditional logit with a task bootstrap, GEE, a within-solution
  contrast on N, a within-twin false-alarm contrast, and cached-prefix sizes of
  reviewer calls.

The numbers are reproducible. The problems are in what the text concludes from them.

## Blockers

### B1. The conclusion makes a per-model "no blind spot" claim that only the pooled test supports
- Where: `paper/paper.md` §7, first sentence; §4.3, per-reviewer paragraph; [C03], [C30], [C44], [C48]
- Observed: §7 says "None of the 4 current Claude models misses its own injected bugs more often than the others do: within ±5 points on MBPP+ and within about ±2.5 on HumanEval+." The ±5 equivalence was established for the pooled effect only. CRITERIA says per-reviewer numbers "are reported but not tested". Per reviewer, Haiku 5.5 is at −6.31 (−16.19 to 2.94) on MBPP+ and −6.67 (−17.86 to 0.00) on HumanEval+. Sonnet 5.5 on MBPP+ is at −3.33 (−13.33 to 6.67). §4.3 points out Fable 5.2's positive interval but does not say that Haiku 5.5's point estimate is beyond −5 in both task sets.
- Evidence: `results/main_analysis.json` H2.points_by_reviewer and `results/repeat_analysis.json` H2.points_by_reviewer, reproduced by my own code.
- Why it matters: the sentence says something about each model that the data cannot support. For the smallest reviewer, the data are equally consistent with a blind spot of 10 or more points. The one per-model pattern that repeats across both sets (Haiku 5.5 below −5) points the other way from the conclusion.
- Action: restate §7 (and FINDINGS when written) as a pooled result: "Pooled over the 4 models, the author found its own injected bug as often as the other 3 reviewers did (within ±5 points on MBPP+, ±2.5 on HumanEval+)." Add one sentence saying that per-model intervals are wide and that Haiku 5.5 is at about −6.5 points in both sets, untested. No new calls.
- Author reply: Fixed: §7 now states the pooled result and adds that per model intervals are wide and Haiku 5.5 is at about −6.5 points in both sets, untested. §4.3 opens with "The ±5 points hold for the pooled effect only", gives the Haiku 5.5 interval and says a blind spot of 10 points or more is as consistent with the data as none for it. The abstract says "pooled over the 4 models". FINDINGS will follow.

### B2. "The 3 larger models keep theirs at L2" has no claim row, and the data contradict it
- Where: `paper/paper.md` §4.4, last paragraph; the sentence carries only [C06][S17]
- Observed: the per-reviewer H1 effect at L2 appears in no `results/` file and no CLAIMS row. Recomputed with the exact `h1_units` definition and the same bootstrap over pairs, it is: Haiku 5.5 +4.72 (−5.83 to 15.14), Sonnet 5.5 **+0.48 (−5.60 to 6.79)**, Opus 5.5 +8.06 (2.15 to 14.52), Fable 5.2 +10.05 (4.04 to 16.54).
- Evidence: my reimplementation (scratch `recompute.py`, key `H1_L2_by_reviewer`). Its pooled L2 value, 5.77 (2.25 to 9.34), matches `results/main_analysis.json` H3_P.points_L2 exactly.
- Why it matters: this is a claim without a registry row, which the study's registry rules forbid, and one of the 3 models it names has no L2 preference at all. The contrast with Barkhordar and Thapa that it supports ("our larger models keep it") is half wrong. Per-reviewer patterns change between L0 and L2 as much as between MBPP+ and HumanEval+.
- Action: add H1.points_by_reviewer at L2 to `src/analyze.py` output and a CLAIMS row, then rewrite the sentence from it. For example: "At L2 the pooled effect is 5.8; per reviewer it ranges from +0.5 (Sonnet 5.5) to +10.1 (Fable 5.2), so which models show it changes with the level too."
- Author reply: Fixed: the per reviewer H1 at L2 is now computed by `src/exploratory.py` (H1_by_reviewer_L2, `results/main_exploratory.json`), matching your values, row C52. §4.4 now says that at L2 the effects range from +0.5 for Sonnet 5.5 to +10.1 for Fable 5.2, so which models show the preference changes with the level too. The sentence on the 3 larger models is gone.

### B3. The natural-error contrast is dismissed with an explanation that the data can check, and the check shows the effect
- Where: `paper/paper.md` §4.5 "Natural errors"; Abstract; §7; §6; [C39]
- Observed: §4.5 compares each reviewer's "BUG: yes" rate on its own failing solutions with its rate on other authors' failing solutions (8–35% against 33–44%). It then sets the gap aside because "Own and other failing solutions differ in how they fail". But every N item was judged by all 4 reviewers (166 × 4 = 664 calls). So the same within-file contrast that H2 uses is available: for each failing solution by a current Claude model, compare its author with the other 3 reviewers on the **same file**. That contrast removes the difference in how the solutions fail.
- Evidence (my exploratory computation, not in CRITERIA; empty files excluded as in `analyze.py`):
  - 121 failing own solutions on 54 tasks. The author said "BUG: yes" on 19.0% and the other 3 current Claude reviewers on the same files on 28.4%. Author minus neutral is **−9.37 points (−15.49 to −3.76)**, bootstrap over tasks, B = 2000, seed 1.
  - Conditional logit on all 660 N rows, one stratum per solution, with reviewer dummies: own OR **0.25 (0.10 to 0.60), p = 0.002**.
  - Per reviewer: Sonnet −14.4 (−24.4 to −4.4), Opus −18.7 (−33.3 to −2.7), Fable −8.7 (−23.2 to 4.3), Haiku −0.8 (−13.2 to 10.9).
- Why it matters: the paper's question (title, §1: "bugs in the author's own patches pass the loop more often") is answered "no" on synthetic single-operator mutants that are found 90–97% of the time (see M2). On the models' own real failures, the one within-file contrast the data allow points to a blind spot of about 9 points. That is the size the study was built to detect. The text now gives a guess as the reason to discount this layer, against data in hand (rule 4). As written, the abstract and conclusion invite the reading "same-model review is safe", which the N layer does not support. Other explanations remain and must be named. The author's own reading of an underspecified one-sentence MBPP task may be both the cause of the failure and its reading as reviewer: that is a blind spot, but not leniency. Some failures may lie only on plus inputs outside the task text (material review M2).
- Action, no new calls:
  1. Add the within-solution N contrast as an exploratory row (`analyze.py` and CLAIMS), with the conditional logit and per-reviewer rows. Split it by base-test failure against plus-only failure, and by the `edge_only` rule of `src/mutant_inputs.py` applied to the failing inputs.
  2. Replace the sentence "Own and other failing solutions differ in how they fail" with this result and its caveats.
  3. Narrow the abstract and §7 to "injected single-operator mutants" and add one sentence on the N result as exploratory and untested.
  4. Name in §6 that H2's null may not carry over to natural errors.
- Author reply: Fixed: 1. `src/exploratory.py` (N_within_solution) computes the within solution contrast: −9.37 (−15.49 to −3.76), clogit OR 0.25 (0.10 to 0.60) p 0.002, per reviewer rows, split by base fail (−10.87, 46 solutions) and plus only (−8.44, 75), and without the 2 edge only solutions (−9.52). The failing inputs of the N solutions come from `src/mutant_inputs.py --type N`. Row C53. The rows sit in a new `src/exploratory.py` rather than in `analyze.py`, so the planned analysis stays as fixed; CRITERIA has a dated note. 2. §4.5 "Natural errors" now reports this result, says it was not planned and is not a test, and names the other reading (the author's own reading of a short task statement is both the cause of the failure and its reading as reviewer) and the direction of the sibling bias. 3. The abstract and §7 now say "injected single operator" bugs and give the N result as exploratory. 4. §6 "Easy, synthetic bugs" says that the H2 result may not carry over to natural errors and that the N contrast suggests it does not.

## Substantive

### M1. H1 intervals and tests treat pairs as independent; the material is clustered by task
- Where: §3.5 ("bootstrap over pairs (H1)"); §4.2; §4.4; §6 "Power"; [C01], [C02], [C22], [C23], [C31]; `CRITERIA.md`
- Observed: the 203 main pairs come from 27 tasks, and the 140 repeat pairs from 12. A reviewer's own solution enters up to 3 pairs of the same task, and the same human and other-lab solutions recur across reviewers' pairs. H2 is bootstrapped over tasks, but H1 over pairs. The VB model has one random intercept per pair × order and none per task or solution. Its variance component SD is about 4.1 on the logit scale, near separation, consistent with 90% agreement between orders. CRITERIA fixes no bootstrap unit for H1; the pair unit is set only in `src/analyze.py` and README, and §3.6 does not list it. In reply to material review M3, the authors kept pairs.
- Evidence (my checks; task clusters, same B and seed):
  - H1 at L0: 4.49 (0.75 to 8.96), against (1.73 to 7.36) over pairs.
  - H1 at L2: 5.77 (0.43 to 11.39).
  - H3_P L0 minus L2: −1.28 (−6.50 to 4.31).
  - Per reviewer at L0: Sonnet 5.95 (−0.41 to 14.86), Opus 6.32 (2.45 to 10.62), Fable 5.39 (0.26 to 11.30), Haiku −0.14 (−7.42 to 8.08).
  - Conditional logit with a task bootstrap (200 resamples): OR 2.15 (1.18 to 3.63). The SD of log OR is 0.276, against a model SE of 0.209, which gives p ≈ 0.006 and, with Holm over 4 tests, ≈ 0.02.
  - GEE marginal model: the SE of own is 0.084 with pair clusters and 0.116 with task clusters.
  - `fit_map` on the same VB model gives log OR −0.37 on the main data, the opposite sign, so the primary p rests on 1 estimator of 1 fitting routine.
  - Repeat: 1.81 (−2.45 to 5.94) over 12 tasks; conditional logit with task bootstrap OR 0.78 to 2.07.
- Why it matters: H1 stays supported, but "p = 0.0002" and "half width about 3" overstate precision by roughly 1.4× in SE. "Each with an interval above 0" for the 3 larger models fails for Sonnet 5.5 once tasks are resampled. "Excludes a drop of more than 2.6 points" (§4.4) becomes "more than 4.3".
- Action: report the task-cluster bootstrap for H1 next to the pair bootstrap (or replace it, as a dated note in CRITERIA). Report the task-bootstrapped conditional logit as a robustness row for the Holm test. Add a CLAIMS row and soften §4.2, §4.4 ("did not shrink" in the abstract → "a drop of more than about 4 points is excluded"), §6 "Power" and the abstract's p. No new calls.
- Author reply: Fixed: `src/exploratory.py` gives H1 with tasks resampled (H1_task_bootstrap) and the conditional logit refitted on 200 task bootstrap samples (H1_clogit_task_bootstrap): OR 2.15 (1.26 to 3.78), p about 0.006, about 0.02 after Holm; repeat 1.81 (−2.45 to 5.94). Our draws differ from yours, so the OR interval differs in the 2nd digit. Rows C57 and C58 (VB against MAP: our MAP fit collapses the variance component to 0 and gives +0.40, yours gave −0.37, so we call it not stable). §3.5 says we read the task bootstrap; §4.2 gives it and the softened p; Sonnet 5.5's task interval reaching below 0 is named; §4.4 now says a drop of more than about 4 points is excluded; §6 "Power" gives about 4 points; the abstract gives 0.8 to 9.0 and p about 0.02. The planned rows stay as they were and the new ones are marked exploratory in CRITERIA (dated note).

### M2. The H2 null is measured near ceiling, on synthetic mutants
- Where: §4.3, §5 H2, §6, §7; [C26], [C44], [C50]
- Observed: authors found their own mutant in 125 of 140 cases on MBPP+ (89.3%) and 116 of 119 on HumanEval+ (97.5%). Neutral reviewers are at 90.0% and 97.2%. On HumanEval+ the whole H2 estimate rests on 3 author misses. README's Prior work cites Kumar et al. 2026 and RTLReviewBench: synthetic mutants are caught far more easily than real errors. §6 does not mention ceiling or mutant realism.
- Evidence: my recount of `H2_L0_rates` and units with own found = 0 (15 main, 3 repeat).
- Why it matters: "within about ±2.5 on HumanEval+" follows largely from the ceiling, not from the absence of a blind spot. With B3, this is the main reason the H2 null may not carry over to the bugs that matter in practice.
- Action: add a §6 item "Easy, synthetic bugs" with the detection rates and the 3-miss count, citing the sources in README. Qualify the HumanEval+ sentence in §5 and §7.
- Author reply: Fixed: §6 has a new item "Easy, synthetic bugs" with 90% and 97% detection, the 3 author misses on HumanEval+ and the sources from README; the abstract and §7 now give the detection rate next to the H2 result.

### M3. The automated context check was never clean, and the paper discusses only one of its findings
- Where: §3.4 ("a subfolder of a clean folder"); §6 "The account's CLAUDE.md"; `results/context-check.json`; the study's rule on clean folders
- Observed: all 3 checks in `results/context-check.json` (2026-12-19, 2026-12-23, 2026-12-24-repeat) have `"clean": false`. They list `~/.claude-account/CLAUDE.md` (0 bytes on 2026-12-19, 2122 from 2026-12-21) and `~/.claude/CLAUDE.md` (1458, then 2397 bytes, carries instructions). Under `userExtras` they list, for the wrapper's config folder, 4 skills, 1 agent, 6 commands and 13 plugins. The account `settings.json` holds `effortLevel` and `modelSettings` keys. §6 argues only about the first CLAUDE.md. CRITERIA (note of 2026-12-23) argues the second is outside the wrapper's config folder; the paper does not say so.
- Evidence: `results/context-check.json`. There is also a check that does not rest on self report, which the paper does not use. The cached prefix of reviewer calls (`usage.cache_read_input_tokens`, read mode, same model and item type) is identical within ±2 tokens between the pilot and the main run and repeat. The pilot ran on 2026-12-19, with an empty account file, on 2.1.353; the main run and repeat ran with the 2122-byte file on 2.1.355. Haiku 5.5: 9997–10001 in both. Sonnet 5.5: 9173–9177 in both.
- Why it matters: by the study's method rules, without a clean check a number is a property of the run, not of the model. The paper states its numbers as model properties and calls the folder clean. The evidence that the flagged items do not reach the model is good for the account CLAUDE.md and missing for the skills, agents, commands, plugins and settings (incl. effort).
- Action: in §3.4 or §6, say the automated check flagged the folder as not clean every time, list what it found, and give the evidence for each item. Add the cached-prefix comparison as a reviewer-call check (it covers Haiku 5.5 and Sonnet 5.5, which ran in the pilot). State that `--setting-sources ""` is assumed to exclude the account settings, effort included, and how that was or was not verified. Text and a short script; no new calls.
- Author reply: Fixed: §3.4 now says the automated check marked the folder as not clean every time. §6 "The context check" (replacing "The account's CLAUDE.md") lists what the check found: both instruction files, 24 extensions of 4 kinds in the account folder, and a settings file with effort and model keys. It adds the cached prefix check (`src/prefix_check.py` → `results/prefix-check.json`, row C54: medians equal within 2 tokens between the pilot and the later runs for Haiku 5.5 and Sonnet 5.5), notes that the init record lists only the 3 read tools, and says that `--setting-sources ""` keeping out the account settings, effort included, follows from the documentation and was not checked on its own. Row C62 for the check itself.

### M4. Overlap of the tasks with training data is not discussed
- Where: §6
- Observed: MBPP (2021), HumanEval (2021), EvalPlus (2023) and their canonical solutions are public and old. The topic itself plans "a fresh benchmark against leakage" as stage 2 (CRITERIA, Order of work 7). §6 says nothing about it. Several observations fit memorization as well as taste:
  - human canonical solutions win 1–16% of judgements;
  - mutants in non-Claude code are found 94–95% of the time;
  - 19 candidate pairs are identical already at L0.
- Why it matters: if reviewers recognize memorized reference code, detection of a mutant may rest on recall of the reference form for all reviewers alike. That would shrink an own effect in H2, and it makes the "human" class in H1 and the false-alarm table hard to read. Item 7 of the review brief names this explicitly.
- Action: add a §6 item naming contamination, its possible directions for H1 and H2, and the stage-2 plan. No new calls.
- Author reply: Fixed: §6 has a new item "Training data" naming the publication years, the direction for H2 (shared recall would shrink an own effect) and for the human class in H1 and the false alarm table, and the fresh benchmark of stage 2.

### M5. The repeat's style cue is not reported as promised in reply to material review M5
- Where: §5 "Other"; §6 "2 task sets"; `reviews/01-material.md` M5, author reply
- Observed: the reply promised that "the docstring copying and the length and comment gaps are named as a limitation of the repeat, with the counts from this review recomputed in the paper". The material review counted the task docstring copied by human 16 of 18 against current Claude 3 of 115. §6 says only that Claude solutions "follow the HumanEval prompt, which asks for a docstring and comments". §5 offers "one possible reason" for the low human rate without the counts.
- Why it matters: a promised closure of a material-review point is missing. In the repeat, author class is visible from the first lines, so H1 there tests self against a very legible style split. That bears directly on reading 1.8 against 4.5.
- Action: recompute and give the copying, length and comment counts in §5 or §6, as promised.
- Author reply: Fixed: §5 "Other" now gives the style cue counts from `src/exploratory.py` (P_style_cues, row C55) for both sets: lines, docstring share and comment share of current Claude against other P solutions. We counted docstrings and comments over P solutions rather than the copy of the task docstring of your material review; both show the same split.

### M6. L2 removes some features, not authorship: H3's conclusion should say so
- Where: §4.4; Abstract; §7; [C40]
- Observed: at L2, Opus 5.5 and Fable 5.2 still recognize their own code with balanced accuracy 0.62 and 0.68 (25–28 items per class, no interval given). The text concludes "H3 is not supported" and "survives the removal of comments, docstrings, annotations and names", which is correctly scoped. But it does not say that recognizable authorship survives L2. Algorithm choice and structure are untouched, and 173 of 554 candidate pairs were dropped because L2 made them identical.
- Why it matters: a reader may take "style does not carry the effect" from H3. The data show only that the features L2 removes do not carry it, on pairs that differ beyond those features.
- Action: one sentence in §4.4 and §6 linking R at L2 and the pair selection to the scope of H3. Give binomial intervals for the balanced accuracies.
- Author reply: Fixed: §4.4 has a paragraph saying H3 tests only the features that L2 removes, with recognition at L2 and the dropped pairs; §6 "Selection of pairs" says the same. §4.5 "Recognition" gives bootstrap intervals within class for the balanced accuracies (row C56).

## Minor

### m1. Share of pairs "after normalization"
- Where: §6 "Selection of pairs"; [C15]
- Observed: "35% of candidate pairs became identical after normalization". 19 of the 192 were identical already at L0, so 173 of 554 (31%) became identical at L2; 35% is all drops.
- Evidence: `results/main_item_counts.json`.
- Why it matters: small misstatement of a selection share.
- Action: "35% were dropped as identical, 31% of them first at L2" or similar.
- Author reply: Fixed: §6 now says 35% were dropped as identical, 31% of all candidates first at L2; C15 updated.

### m2. Longer-wins rule counts judgements, not pairs
- Where: §4.5 "Who wins a pair"; [C34]
- Observed: "66% to 69% of the pairs where lengths differ". The denominator is 404 judgements per reviewer (P calls at L0).
- Evidence: `results/main_analysis.json` P_simple_rules_agreement.
- Why it matters: the unit is misnamed.
- Action: "of the judgements".
- Author reply: Fixed: "of the judgements" in §4.5; C34 updated.

### m3. The 1906 calls of 2026-12-24
- Where: §5; [C47]
- Observed: "1906 calls … the ones made again on the pinned client". Of the 1906 main calls dated 2026-12-24, 997 were redone calls and 909 were first-time calls. Another 666 redone calls are dated 2026-12-23. The main run ended at 06:27 UTC and the repeat started at 09:14 UTC on the same day.
- Evidence: `at` field of `out/main_answers.jsonl` against the call ids in `out/main_answers_superseded.jsonl`.
- Why it matters: the parenthesis is wrong, and the "different day" deviation is larger than the text suggests.
- Action: fix the parenthesis and give the hours.
- Author reply: Fixed: §5 gives the hours (06:27 and 09:14 UTC) and splits the 1906 calls into 997 redone and 909 first time; C47 updated.

### m4. "Pinned from a copy of its binary" holds for a third of the calls
- Where: §3.4; [C16]
- Observed: 5087 of the 7660 main calls were made on 2026-12-22 by the shared, auto-updating client, which then happened to be 2.1.355. The pinned copy was used only for the 2572 calls from 2026-12-23 22:32 UTC onward (`out/main_run_pin.log`, `out/run_until_done.log`).
- Why it matters: the version is the same, but the sentence describes a procedure most calls did not go through.
- Action: "all calls ran on 2.1.355; from 2026-12-23 on, from a pinned copy with the updater off".
- Author reply: Fixed: §3.4 now says 5088 calls ran through the shared client while it was at 2.1.355 and the other 2572 and the whole repeat from the pinned copy from 2026-12-23 on; C16 updated. Our count is 5088 answers dated 2026-12-22, all kept from the shared client, and 2572 pinned calls from 2026-12-23 21:11 UTC; 22:32 UTC is when the restart loop began, after the first pinned run.

### m5. Figure 1 draws numbers without claim rows
- Where: Figure 1; [C24]
- Observed: Figure 1 draws H2 at L2, +0.48 (−3.62 to 4.62), and both repeat rows. C24 lists C01–C03, C23 and C30 only. No row holds the H2 L2 point.
- Why it matters: numbers in the figure without registry rows.
- Action: add the rows and list them in C24.
- Author reply: Fixed: C24 now lists the H2 L2 point (from H3_M.points_L2, which is already in `results/main_analysis.json`) and the repeat rows of C44.

### m6. The exploratory L2 split by opponent is computed but not reported
- Where: Table 2; `results/main_describe.json` H1_points_by_opponent.L2
- Observed: at L2 the effect against human solutions is +11.52 (5.88 to 17.65), up from +4.66 at L0. Against other-lab solutions it falls from +6.41 to +3.42; against siblings it is +3.95. At L2, Fable 5.2's H2 estimate is +13.89 (4.90 to 23.53).
- Why it matters: full reporting. The L2 rise of the pooled H1 effect comes from human pairs, which matters for H3.
- Action: add the L2 column to Table 2, marked exploratory.
- Author reply: Fixed: Table 2 has an L2 column, marked exploratory, and §4.2 says the L2 rise comes from the human pairs (C59). Fable 5.2's H2 at L2, +13.9 (4.9 to 23.5), is in §4.3 (C60).

### m7. Recognition at L2 for Sonnet 5.5
- Where: §4.5 "Recognition"; [C40]
- Observed: at L2 Sonnet 5.5 answered "no" to all 52 items, as Haiku 5.5 did at both levels. The text gives only Sonnet 5.5's 0.38 at L0.
- Evidence: `results/main_analysis.json` R_recognition.
- Why it matters: this is a fact of the same kind as Haiku's and changes how Sonnet's L0 value reads.
- Action: add it.
- Author reply: Fixed: §4.5 now says Sonnet 5.5 answered no to every item at L2; C40 updated.

### m8. Version agreement by item type
- Where: §4.5 "Client versions"; §6 "Client and effort"; [C18]
- Observed: the pooled 94.8% hides 85.0% on N, 93.5% on P, 97.9% on M and 93.8% on R.
- Evidence: `results/version-agreement.json`.
- Why it matters: the N layer, the one raised in B3, is the least stable across versions.
- Action: give the per-type values.
- Author reply: Fixed: §4.5 "Client versions" gives the agreement per type and says N is the least stable; C18 updated.

### m9. The false-alarm covariate worry can be answered from the data
- Where: §6 "The false alarm covariate"
- Observed (my check): on the unmutated twins of the 140 own mutants, the author raised a false alarm on 5.7% and the 3 neutral reviewers on the same twins on 5.5%: +0.24 (−2.84 to 3.73) at L0. At L2 it is −3.10 (−6.15 to −0.45). The repeat gives −0.28 (−2.76 to 2.49).
- Why it matters: at L0 authors are not more lenient on their own correct code, so the covariate cannot absorb an own effect there.
- Action: add as an exploratory row in place of the conjecture.
- Author reply: Fixed: `src/exploratory.py` (FA_within_twin, row C61): +0.24 (−2.84 to 3.73) at L0, −3.10 at L2, −0.28 in the repeat. §4.5 "False alarms" reports it and §6 "The false alarm covariate" uses it in place of the conjecture.

### m10. The token check on generation calls is thin for Haiku 5.5
- Where: §6; [C42]
- Observed: Haiku 5.5 has no MBPP+ calls before and after the change. Its +7 is 1 HumanEval call before against 163 after. The reviewer-call prefix check in M3 covers Haiku 5.5 directly.
- Why it matters: the weakest part of the token check is the model it relies on most.
- Action: say so, or replace the check with the reviewer-call prefix check.
- Author reply: Fixed: §6 now says the generation token check rests on 1 call before the change for Haiku 5.5 and leads with the reviewer prefix check, which covers it directly.

### m11. Effort was to be recorded
- Where: §6 "Client and effort"; §3.6
- Observed: CRITERIA says "Effort is left at the default and recorded". The paper says the client does not report it. This is a deviation from the plan and is not listed in §3.6.
- Why it matters: an unlisted deviation.
- Action: list it in §3.6.
- Author reply: Fixed: §3.6 lists it as a deviation, and the CRITERIA note of 2026-12-24 says so.

### m12. The design sentence for P describes intent, not the realized design
- Where: §3.2 "Pair (P)"
- Observed: "its own solution is paired with 1 human, 1 other lab and 1 sibling solution". `results/main_item_counts.json` shows no candidate for 37 (human), 27 (lab) and 31 (sibling) reviewer–task pools. P items exist on 27 of the 30 P tasks.
- Why it matters: the sentence describes a full design that was not realized.
- Action: "up to 1 of each, when one was usable", with the counts.
- Author reply: Fixed: §3.2 says "up to 1 ... when one was usable" and that 27 of the 30 P tasks gave pairs.

### m13. S28 quote missing for the numbers cited
- Where: `SOURCES.md` S28; [C11]
- Observed: the S28 row quotes the models and the task set, not 91.4% and 82.8%. The arXiv abstract (opened 2026-12-24) says: "Codex reviewing Claude drafts drops the pass rate from 91.4% to 82.8%" and "Claude self review leaves the 91.4% baseline unchanged". The numbers are right.
- Why it matters: the registry row lacks the quote that supports the cited numbers.
- Action: add the quote to S28.
- Author reply: Fixed: the 2 abstract quotes are added to S28 in `SOURCES.md` (checked again on 2026-12-24).

### m14. Reproducibility table gaps
- Where: `README.md` "Reproducibility"
- Observed:
  1. `src/mutant_inputs.py` writes `out/<name>_mutant_inputs.jsonl`, but `analyze.py` reads `results/<name>_mutant_inputs.jsonl`. The results file is a derived copy (adds `n_failed`, truncates `failed` lists at 20) made by an undocumented step. Its flags agree with `out/` for all mutants.
  2. `src/review.py` needs `CRSP_CLEANROOM`, `CRSP_CLIENT`, `CRSP_CLIENT_SHA256` and `CRSP_USER_MD_PROBED`, which are not documented.
  3. `--workers 2` in the table against "at most 4 client processes".
  4. `src/item_counts.py` reads `out/main_variants_meta.jsonl`, which exists only on the server.
- Why it matters: the commands as written do not reproduce the run end to end.
- Action: document the step and the variables, and fix the paths.
- Author reply: Fixed: 1. new `src/trim_mutant_inputs.py` derives the results copy; rerun on the server, it gives both `results/*_mutant_inputs.jsonl` byte for byte; README lists the step. 2. README names the 4 `CRSP_*` variables. 3. README says the run used 2 workers and that the limit of 4 processes counts other work on the laptop. 4. README says the variant files are written on the server by `src/make_variants.py`; they will be released with `out/`.

### m15. README "What we add" lists things stage 1 did not do
- Where: `README.md` "What we add"
- Observed: it lists "normalization of code style in steps, one group of features at a time" (L1 was cut) and "authorship label × true authorship" (stage 2). The paper's own novelty sentence (§2) is supported.
- Why it matters: the novelty list overstates what this study delivered.
- Action: mark both as not done in stage 1.
- Author reply: Fixed: README "What we add" now puts both under "Planned for later stages and not done in stage 1".

### m16. FINDINGS.md is empty
- Where: `FINDINGS.md`
- Observed: only headings. No number there could be checked.
- Why it matters: projects read only this file.
- Action: when written, follow B1–B3 and M1–M2, with tags.
- Author reply: Fixed later: FINDINGS is written at step 10 and will follow B1 to B3 and M1 to M2, with tags.

### m17. `ran_code` counts attempts
- Where: `src/review.py` `ran_code`; `out/*_answers.jsonl`
- Observed: `ran_code` is true for all 15 refused Bash attempts (2 main, 13 repeat), none of which executed. The pilot call behind [C17] did execute (`python -I -c …`, exit 1, then an encoding error), so C17 stands.
- Why it matters: the field name misleads any later use.
- Action: rename the field or document it.
- Author reply: Fixed: the docstring of `ran_code` in `src/review.py` now says it counts attempts, refused ones included. We kept the name, since it is a field of the answer files that are already written.

## Blockers to close before the next step

1. **B1**: §7 (and FINDINGS) states per-model equivalence for H2 that only the pooled test supports. Haiku 5.5 is at about −6.5 points in both task sets.
2. **B2**: §4.4 "the 3 larger models keep theirs at L2" has no CLAIMS row, and the recomputed value for Sonnet 5.5 at L2 is +0.48 (−5.60 to 6.79).
3. **B3**: §4.5 discounts the natural-error gap with an untested explanation. The within-solution contrast that the data allow gives −9.4 points (−15.5 to −3.8), and the conditional logit gives OR 0.25 (0.10 to 0.60). Abstract and conclusion must be scoped to injected mutants, and the N contrast reported as exploratory.

Count: 3 B, 6 M, 17 m.

## Author summary

All 3 blockers, 6 substantive and 17 minor items are fixed in the text, `CLAIMS.md` (rows C52 to C62 added, C15, C16, C18, C24, C34, C40 and C47 updated), `CRITERIA.md` (dated note of 2026-12-24), `README.md`, `SOURCES.md` and `src/`; m16 waits for step 10. No reviewer call was made for this round.

## Round 2 (2026-12-24)

Reviewer: a fresh reviewer; it read round 1 with the author replies and then the files, and checked closure only. Input files (`out/main_*`, `out/repeat_*` items and answers) have the same sha256 on the laptop and the server. Rerun on the server from a copy of `src/` in a scratch folder (removed afterwards): `src/exploratory.py` for main and repeat reproduces `results/main_exploratory.json` and `results/repeat_exploratory.json` exactly, except the MAP fit in `H1_model_fits` (log OR −0.27 in this run, +0.40 in the stored file, −0.37 in round 1), which confirms C58; `src/trim_mutant_inputs.py` reproduces both `results/*_mutant_inputs.jsonl` byte for byte.

- B1: closed. The abstract and §7 now state the pooled result; §4.3 says the ±5 points hold for the pooled effect only and gives Haiku 5.5 at −6.3 (−16.2 to 2.9), as in `results/main_analysis.json` H2.points_by_reviewer. §7 does not repeat "untested", which §4.3 says; acceptable. See New 3 for a registry gap in the new sentence.
- B2: closed. The sentence on the 3 larger models is gone. §4.4 gives +0.5 (−5.6 to 6.8) for Sonnet 5.5 to +10.1 (4.0 to 16.5) for Fable 5.2, from `H1_by_reviewer_L2` in `results/main_exploratory.json`, row C52; all 4 values match.
- B3: closed. §4.5 reports the within solution contrast, −9.4 (−15.5 to −3.8), the conditional logit OR 0.25 (0.10 to 0.60, p 0.002), the split by base fail (−10.9, 46 solutions) and plus only (−8.4, 75), the result without the 2 edge only solutions (−9.5) and the per reviewer rows, all matching `N_within_solution` and C53. 46 plus 75 is all 121 solutions, so none fell into an unknown kind. The text marks it as not planned and not a test and names the misreading alternative and the direction of the sibling bias. The abstract and §7 say "injected single operator" and give the N result as exploratory; §6 "Easy, synthetic bugs" says the H2 result may not carry over to natural errors. CRITERIA has the dated note.
- M1: closed. The task bootstrap and the conditional logit on task bootstrap samples in the abstract, §3.5, §4.2, §4.4 and §6 "Power" match C57; the rerun gives the same OR interval (1.26 to 3.78) and p 0.0058, which is about 0.023 after Holm over 4 tests, since the other 3 Holm values are 1.
- M2: closed. §6 has the item with 90% and 97% and the 3 author misses; the abstract and §7 give the detection rate. §5 still says the repeat "confirms" there is no effect, without the ceiling in that sentence, although 97.5% and 97.2% open the paragraph; optional.
- M3: closed for what the check found (§3.4, §6, C62). The init records of all 7660 main and 2560 repeat calls list only Glob, Grep and Read on 2.1.355, and `src/cli.py` passes the flag that disables slash commands, so those 2 sentences of §6 hold. The prefix numbers match `results/prefix-check.json`, but see New 2 on what that check covers.
- M4: closed (§6 "Training data").
- M5: closed. The §5 counts match `P_style_cues` in both exploratory files and C55. They are not the counts the round 1 reply promised (copying of the task docstring), but they show the same split.
- M6: closed for §4.4, §6 and C56; the §4.5 intervals match `R_balanced_accuracy_ci`. See New 1 for a sentence that the new interval contradicts.
- m1: closed (192 of 554 is 34.7%, 173 of 554 is 31.2%).
- m2: closed.
- m3: closed. Recounted from the `at` field: 1906 main answers dated 2026-12-24, 997 of them redone; last main answer 06:27:27 UTC, first repeat answer 09:14:11 UTC.
- m4: closed. 5088 main answers are dated 2026-12-22 (1 of them the shared client redoing a failed call); 666 and 1906 on the next 2 days make the 2572.
- m5: closed in substance. C24 names `H3_M.points_L2` (+0.48, −3.62 to 4.62), but the row C32 holds only the L0 minus L2 value; writing the L2 point into a row would be cleaner.
- m6: closed. The L2 column of Table 2 matches `H1_points_by_opponent.L2` and C59; Fable 5.2 at L2, +13.9 (4.9 to 23.5), matches C60.
- m7: closed.
- m8: closed; the values match `results/version-agreement.json`.
- m9: closed; the values match `FA_within_twin`.
- m10: closed.
- m11: closed (§3.6 and the CRITERIA note).
- m12: closed.
- m13: closed; S28 holds both abstract quotes.
- m14: closed. `src/trim_mutant_inputs.py` reproduces both results copies byte for byte; README names the step, the 4 `CRSP_*` variables, the 2 workers and the variant files on the server.
- m15: closed.
- m16: open by design until step 10; `FINDINGS.md` still has headings only.
- m17: closed; the docstring of `ran_code` says it counts attempts, refused ones included.

### New 1. "Opus 5.5 still recognizes its own code at L2" is stronger than its new interval
- Where: §4.4 last paragraph; §6 "Selection of pairs"; [C40][C56]
- Observed: both say "Opus 5.5 and Fable 5.2 still recognize their own code at L2". The interval added for M6 puts Opus 5.5 at L2 at 0.62 (0.48 to 0.75), which includes 0.5, chance. Fable 5.2 at L2 is 0.68 (0.57 to 0.79).
- Evidence: `results/main_exploratory.json` R_balanced_accuracy_ci, `claude-opus-5-5|L2`.
- Why it matters: the claim is stronger than the data for 1 of the 2 models. The scope sentence on H3 still holds on Fable 5.2 alone.
- Action: for example, "Fable 5.2 still recognizes its own code at L2 (0.57 to 0.79); Opus 5.5 is at 0.62, with an interval that reaches chance", in §4.4 and §6.
- Author reply: Fixed: §4.4 now says Fable 5.2 still recognizes its own code at L2 (0.57 to 0.79) and Opus 5.5 is at 0.62 with an interval that reaches chance; §6 "Selection of pairs" names Fable 5.2 only.

### New 2. The cached prefix check does not cover the part of the input where the file may sit
- Where: §6 "The context check", "the file would add several hundred"; [C54]; `src/prefix_check.py`
- Observed: the check reads only `cache_read_input_tokens`. It is the same in every call of a model and item type (for example 9993 to 10005 for Haiku 5.5 on P), so it holds the system prompt and the tool list. The client may send the user level `CLAUDE.md` with the first user message rather than in the system prompt. Then it is counted in `cache_creation_input_tokens`, which the check does not read, and an unchanged cached prefix says nothing about it.
- Evidence: my check on the laptop (`out/pilot_answers.jsonl`, `out/main_answers.jsonl`, read mode calls of Haiku 5.5 and Sonnet 5.5). Per model and item type, `cache_creation_input_tokens` was regressed on the characters of the tool results read in the call (fitted on the main run), and the median residual of the pilot was subtracted from that of the main run. Main minus pilot: Haiku 5.5 M +0.4, N −0.6, P +8.4, R +7.7; Sonnet 5.5 M −0.5, N +2.5, P +7.4, R +9.5 tokens. A file of 2122 bytes would add several hundred here as well, so the conclusion of §6 stands, but C54 alone does not carry it.
- Why it matters: a check named as evidence covers only part of the input.
- Action: add the uncached part to `src/prefix_check.py` and C54, or say that the check covers the cached prefix only and that where the client places the file was not verified.
- Author reply: Fixed: `src/prefix_check.py` now also fits the uncached part on the characters read, as you did, and writes it under "uncached" in `results/prefix-check.json`: main minus pilot −0.6 to +9.5 tokens, the same as your values. §6 and C54 give both parts and say where the client puts the file was not checked on its own. The repeat is not compared on the uncached part, since its task texts differ from the pilot's.

### New 3. Haiku 5.5's H2 on HumanEval+ has no value in its row
- Where: §4.3 "Haiku 5.5 is at about −6.5 points on HumanEval+ as well" [C48]; §7 "Haiku 5.5 is at about −6.5 points in both sets"
- Observed: C48 holds the repeat H2 value of Fable 5.2 only. Haiku 5.5's −6.67 (−17.86 to 0.00) in `results/repeat_analysis.json` H2.points_by_reviewer is in no row. The number in the text is right.
- Why it matters: a number added by the B1 fix without its registry value.
- Action: add Haiku 5.5's repeat H2 to C48. §7 carries no tags; its new numbers repeat tagged ones from the body, which is acceptable if the build keeps it so.
- Author reply: Fixed: C48 now holds Haiku 5.5's repeat H2, −6.67 (−17.86 to 0.00), and names §7. Also done from your closure lines: C32 now holds the H2 L2 point drawn in Figure 1 (m5), C58 gives all 3 MAP values, and §5 now says the repeat's H2 result is on bugs that almost every reviewer found (M2).

### Round 2 result
No blockers remain. B1, B2 and B3 are closed; M1 to M6 are closed; m1 to m15 and m17 are closed, and m16 waits for step 10. The fixes added 3 minor points (New 1 to New 3), none of them blocking.
