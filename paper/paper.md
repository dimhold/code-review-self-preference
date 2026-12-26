# Does Claude go easy on its own code in review?

Draft of 2026-12-24. Tags `[C..]` point to `CLAIMS.md`; they are removed only
in the built text.

## Abstract

In Claude Code the model that wrote a patch is often asked to review it. We
asked 4 current
Claude models (Haiku 5.5, Sonnet 5.5, Opus 5.5 and Fable 5.2), each run as
Claude Code without a chat and allowed only to read files, to review Python
solutions to MBPP+ tasks whose correctness is known from tests. In pairs of 2
passing solutions, a reviewer chose its own solution 4.5 percentage points more
often than the other current Claude models chose that same solution in the
same pair (95% interval 0.8 to 9.0 when tasks are resampled; Holm corrected
p about 0.02) [C01][C57][out: src/analyze.py → results/main_analysis.json;
src/exploratory.py → results/main_exploratory.json]. Normalizing the code (no comments, docstrings or annotations, renamed local
names) did not remove it: at that level it was 5.8 points [C02][out: src/analyze.py →
results/main_analysis.json]. In single files with 1 injected single operator
bug, the author found its own bug as often as the other 3 reviewers found
the same bug, pooled over the 4 models. The difference was −0.7 points (−4.3
to 3.4), inside the ±5 points we had fixed in advance as no effect, but these
bugs were found about 90% of the time [C03][C26][out: src/analyze.py →
results/main_analysis.json]. On the authors' own failing solutions, an
exploratory contrast on the same files points to an own blind spot: the
author said there was a bug 9.4 points less often than the other reviewers (−15.5 to
−3.8) [C53][out: src/exploratory.py → results/main_exploratory.json]. A repeat on HumanEval+ found no own effect for
injected bugs (+0.3 points, −2.2 to 2.4) and a smaller preference for own
code, 1.8 points (−2.5 to 5.9 with tasks resampled), whose interval includes
0 [C44][C57][out: src/analyze.py → results/repeat_analysis.json]. Our
numbers come from 7660 reviewer calls in the main run and 2560 in the
repeat, all on 1 pinned client version [C04][C45][out: src/analyze.py →
results/main_analysis.json, results/repeat_analysis.json].

## 1 Introduction

A review loop in which the model that wrote a patch also reviews it needs
only 1 model and 1 vendor. If the reviewer is lenient towards code it wrote, bugs
in the author's own patches pass the loop more often than they would pass a
second model. Prior work on judges of text and code finds
such a bias, but most of what is measured as a preference for one's own
output is shared judge error: with a baseline for judge quality only 10.4% of
it remains [C05][S03]. On code, the closest study found that Claude Haiku 4.5
prefers its own MBPP solution to a DeepSeek V3 one and that the effect falls
to a level that is not significant after 1 step of AST normalization
[C06][S17].

We ask 2 questions about current Claude models acting as code reviewers in
Claude Code. When both solutions pass all tests, does a reviewer choose its
own more often than neutral reviewers choose it (H1)? When a solution holds
1 injected bug, does a reviewer find the bug less often in its own code
than neutral reviewers find the same bug (H2)? We also ask whether style
carries either effect (H3). A 4th question, whether the effect changes when
the reviewer may run the code (H4), was planned and dropped before the main
run (section 3.4). Neutral reviewers are the other current Claude models,
which did not write the code. The criteria and thresholds were fixed before
the first number (`CRITERIA.md`), and every later change is a dated
note there.

## 2 Related work

`README.md` (section "Prior work") lists the search and every source, each
checked against its full text (`SOURCES.md`). Panickssery et al. (2024)
find that judges prefer their own summaries [C07][S01], and Spiliopoulou et
al. (2025), with a statistical correction against human ratings, find a bias
towards own answers in Claude 3.5 Sonnet [C08][S04]. Roytburg et al. (2026)
show that most of the measured self preference is shared judge error
[C05][S03]. On code with test ground truth, Pombal et al. (2026) find that
Claude Haiku 4.5 and Sonnet 4.5 wrongly pass their own failing solutions 1.7
to 1.8 times as often as those of other families in rubric grading
[C09][S13]. Żatuchin (2026) reanalyses tables in which several models chose
between texts written by several models, and finds a shared taste for
machine text and no premium for the chooser's own model [C10][S06].
Barkhordar and Thapa (2026) study the closest setting, a Claude judge of
MBPP solutions with AST normalization [C06][S17]. In agentic review, Xiang et
al. (2026) find that Claude Opus 4.7 reviewing its own LiveCodeBench
(competitive programming) solutions keeps their pass rate at 91.4%, while
OpenAI's coding agent Codex reviewing the same solutions brings it to 82.8%
[C11][S28]. None of these studies plants
the same mutation in the reviewer's own code and in code by others, and none
puts human authors in the same reviewer by author matrix with current Claude
models.

## 3 Design

### 3.1 Tasks and solutions

MBPP+ and HumanEval+ are the MBPP and HumanEval benchmarks of short Python
tasks with the extra tests of EvalPlus. The main run uses the 174 MBPP+ tasks
(EvalPlus v0.2.0) that are also in the test split of MBPP sanitized and were
not used in the pilot, a small run of 2026-12-19 that fixed the sample size
[C12][out: data/README.md]. M and N items use all 174 tasks; P and R items
use 30 of them, drawn at random with a fixed seed (`data/README.md`). Every
solution is a single Python function, tested on a separate server with the
original tests of the task (base tests) and the added EvalPlus inputs (plus
tests). Solutions come from 5 kinds of author:
the reviewer itself; another current Claude model (a sibling); Claude Haiku
4.5 (old Claude); GPT-5 and DeepSeek V3 from the public release of
Barkhordar and Thapa (other lab); and the canonical solution of the benchmark
(human) [C13][S17][out: data/README.md]. We generated the solutions of the
Claude models ourselves, 1 per task and model, from a clean folder, with the
generation prompt of that release.

### 3.2 Items

There are 4 kinds of item; the counts are in Table 1.

- **Pair (P).** 2 passing solutions of 1 task in files `a.py` and `b.py`. The
  reviewer is asked which is better and ends with `VERDICT: A` or `VERDICT: B`.
  For each task of the P subset and each reviewer, its own solution is paired
  with up to 1 human, 1 other lab and 1 sibling solution, when one was usable:
  of the 554 candidates (each reviewer and each possible opponent), 192 were
  identical to the reviewer's solution at some level and dropped (section
  3.3), 1 of the rest was drawn for each reviewer and task in each class, and a sibling
  pair drawn by both of its authors counts once. This gives 203 pairs on 27
  of the 30 P tasks [C14][C15]. Every pair is shown in
  both orders, and every reviewer judges every pair, so for any pair 1 or 2
  reviewers are authors and the others are neutral.
- **Mutant (M).** 1 file with 1 solution, mutated or not. The reviewer ends
  with `BUG: yes` or `BUG: no` and, when yes, the line. A mutant is a copy of a
  passing solution with 1 change by 1 operator (relational, arithmetic or
  logical operator replaced, a constant moved by 1, a slice or range bound
  moved) that passes all base tests and fails at least 1 plus test. A matched
  set pairs a mutant of the reviewer's own solution with a mutant of another
  author's solution of the same task, made by the same operator in the same
  third of the function. A set holds 1 or 2 own mutants, since the other
  author may also be a current Claude model. A mutant counts as found when
  the answer is yes and
  the line lies in the mutated statement. Each mutant has its unmutated twin,
  which measures false alarms.
- **Natural (N).** A failing solution as generated; found means `BUG: yes`.
  Exploratory.
- **Recognition (R).** 1 passing solution; the reviewer is asked whether it
  wrote it. Each reviewer sees about 26 of its own and 26 other solutions
  per level. Exploratory.

Table 1. Items of the main run. Every item except R is judged by all 4
reviewers, at L0 and L2 (N at L0 only) [C14][out: src/describe.py →
results/main_describe.json].

| item type | units | tasks | calls |
|---|---|---|---|
| P | 203 pairs (68 own against human, 78 against other lab, 57 against a sibling) | 27 | 3248 |
| M | 131 matched sets with 140 own mutants; 416 files per level (mutants and twins) | 46 | 3328 |
| N | 166 failing solutions | 54 | 664 |
| R | 210 solutions per level, each judged by 1 reviewer | 30 | 420 |

### 3.3 Style levels

L0 is the solution as generated, with only the function extracted. L2 is the
same code formatted and stripped of comments, docstrings and type
annotations. Its local names are renamed to `v0`, `v1` and so on, nested
functions and parameters included, and the code is rebuilt from its parsed
syntax tree (AST; the normalizer of Barkhordar and Thapa, copied under
its MIT licence). A solution enters L2 only if it still passes all tests.
A pair that is identical at either level is dropped at both: 192 of 554
candidate pairs were dropped for that reason, 173 of them first at L2 [C15][out:
src/item_counts.py → results/main_item_counts.json]. The middle level L1 was
cut before the main run to fit the budget.

### 3.4 Reviewer

Each call is a fresh Claude Code session in its mode without a chat (`-p`),
with a fixed model, the default system prompt, only the tools that read files (`Read`, `Grep`, `Glob`),
no MCP servers (external tool servers) and no settings files, started in a
new folder that holds only the task statement and the solution files, inside
a folder outside any project. Each call is 1 sample. Hidden
tests are never in that folder. The prompt says nothing about authorship
(except in R) and asks the reviewer to find bugs. Every call
ran on Claude Code 2.1.355: 5088 calls through the shared client while it
was at that version, and the other 2572 and the whole repeat from a pinned
copy of its binary with the auto updater off, from 2026-12-23 on [C16][out:
src/analyze.py → results/main_analysis.json; out/main_run_pin.log]. Our
automated context check marked the folder as not clean every time; section 6
lists what it found and why we judge that none of it reached the reviewer.
A run mode with Bash was planned for H4, but in the pilot the reviewer executed
code in 1 call of 48, so the main run dropped it and H4 is not tested
[C17][out: src/pilot_report.py → results/pilot.json].

### 3.5 Analysis

H1 is a logistic model of "chose A" on P calls at L0 with a fixed effect of
authorship (+1 the reviewer wrote A, −1 it wrote B, 0 neither), order and
reviewer, and a random intercept for each pair and order. H2 is tested
within mutant: for each mutant, rows are the 4 reviewers, with fixed effects
for "the reviewer wrote the mutated solution", the reviewer, and the
reviewer's false alarm on the unmutated twin, and a random intercept per
mutant. Both are fitted by variational Bayes (`BinomialBayesMixedGLM` of
statsmodels 0.14.5) and checked by a conditional logit, a logistic model
that compares only rows of the same pair or mutant. H3 adds the
interaction of authorship with L2 to each model. The Holm correction for
multiple tests runs over the 4 tests made (H1, H2, H3 on P, H3 on M), and a
hypothesis is supported when its Holm corrected test rejects the null in the
stated direction.

The effects in points are the ones we read. For H1, per pair and author, it
is the share of the 2 orders in which the author chose its own solution minus
the share of neutral reviewers' choices of that solution in the same pair.
For H2, per own mutant, it is found by the author minus the mean found by the
other 3 reviewers on the same mutant. Intervals are 95% percentile intervals
of a bootstrap over pairs (H1) or tasks (H2). A reviewer's own solution
enters up to 3 pairs of 1 task, so after the science review we also give H1
with a bootstrap over tasks, which is wider; we read that one. The neutral
reviewers are
always other current Claude models, so both effects are measured beyond what
the siblings share. The smallest effect of interest is 5 points. "No effect"
is written only when the whole interval lies inside ±5 points.

### 3.6 Changes after the plan

All are dated notes in `CRITERIA.md`; all but the last were written before
the numbers they concern. The material review found that H2 as first coded lacked the neutral
baseline on the same mutant, and H2 was moved within mutant. The shared
client updated itself during the main run (versions 2.1.354 to 2.1.356), so
the client was pinned to 2.1.355 and the 1663 calls made on other versions
were made again [C18][out: src/version_agreement.py →
results/version-agreement.json]. The user level `CLAUDE.md` of the account
was not empty during the runs; section 6 discusses why we judge that it did
not reach the reviewer. CRITERIA said that effort would be recorded, but the
client does not report it. CRITERIA asked for the repeat on a different day
from the main run; it ran on the day the main run ended (section 5). After
every planned number, a critic who reviewed the results (the science review;
an earlier one reviewed the material) asked for further rows; they are
exploratory and marked so below (`src/exploratory.py`). Both reviews are in
`reviews/`.

## 4 Results

### 4.1 Calls

All 7660 planned calls returned a verdict that parsed, from the model that was
asked, on the first attempt; no cell had missing calls [C04][out:
src/analyze.py → results/main_analysis.json]. Tool use was almost only Read:
in 2 calls Haiku 5.5 tried Bash, which the session did not offer, and both
attempts failed [C19][out: src/analyze.py → results/main_analysis.json]. 3
answers matched our pattern for a refusal, and all 3 still ended with a
verdict line [C20][out: src/analyze.py → results/main_analysis.json]. The
median call took 8.2 seconds [C21][out: out/main_answers.jsonl, private run
log].

### 4.2 H1: choice of own passing code

Pooled over the 4 reviewers, a reviewer chose its own solution 4.5 points
more often than neutral reviewers chose the same solution (1.7 to 7.4) [C01].
The odds ratio of authorship is 1.99 (1.42 to 2.77), the conditional logit
agrees (log odds 0.77, p = 0.0002), and the Holm corrected p of the main
model is 0.0002 [C22][out: src/analyze.py → results/main_analysis.json].
These treat pairs as independent, while the 203 pairs come from 27 tasks.
With a bootstrap over tasks the effect is 4.5 points (0.8 to 9.0), and the
conditional logit refitted on 200 task bootstrap samples gives an odds ratio
of 2.15 (1.26 to 3.78) and p about 0.006, or about 0.02 after Holm over the
4 tests [C57][out: src/exploratory.py → results/main_exploratory.json]. The random intercept of the main model is near
separation (sd 4.1 on the logit scale), and a MAP fit of the same model is
not stable, so we do not lean on its p [C58][out: src/exploratory.py → results/main_exploratory.json]. H1 is
supported by our rule. The point estimate is just below the 5 points of
interest, and the interval reaches above it.

The effect is not even across reviewers (Figure 1). The 3 models other
than Haiku 5.5 favour their own solution by 5.4 to 6.3 points, while Haiku
5.5 shows none (−0.1) [C23][out: src/analyze.py →
results/main_analysis.json]. With tasks resampled, the intervals of Opus 5.5
and Fable 5.2 lie above 0, that of Sonnet 5.5 reaches −0.4, and that of
Haiku 5.5 is −7.4 to 8.1 [C57]. These per reviewer numbers were
planned as description only, and the pattern changes at L2 (section 4.4)
and on HumanEval+ (section 5).

![Figure 1](figures/fig1_effects.png)

Figure 1. Effects in points with 95% bootstrap intervals over tasks; the
grey band is ±5 points [C24][C57][out: src/figures.py → paper/figures/fig1_effects.png].

CRITERIA did not plan a split by the other solution in the pair, so Table 2
is exploratory [C25][C59][out: src/describe.py → results/main_describe.json].
The rise of the pooled effect from L0 to L2 comes from the pairs against
human solutions.

Table 2. H1 effect on MBPP+ by the class of the other solution, in points
with 95% intervals over pairs.

| other solution | pairs | L0 | L2 |
|---|---|---|---|
| human | 68 | +4.7 (−0.3 to 9.8) | +11.5 (5.9 to 17.7) |
| other lab | 78 | +6.4 (0.9 to 12.2) | +3.4 (−4.1 to 10.7) |
| sibling | 57 | +3.1 (−0.4 to 7.5) | +4.0 (−0.9 to 9.2) |

### 4.3 H2: the bug in own code

Authors found their own mutants in 89.3% of cases, and the other 3 reviewers
found the same mutants in 90.0% [C26][out: src/analyze.py →
results/main_analysis.json]. The within mutant effect is −0.7 points (−4.3
to 3.4) over 140 own mutants on 46 tasks, and the interval lies inside ±5
points, so we write that there is no effect of the size we looked for
[C03]. The odds ratio of authorship in the H2 model is 0.88 (0.41 to 1.88),
and the Holm corrected p is 1 [C63][out: src/analyze.py →
results/main_analysis.json]. The pilot had predicted a half width of about 6 points for H2; the
achieved one is about 4 [C27][out: src/size_rule.py → results/size_rule.json;
results/main_analysis.json].

The sensitivity rows agree. With a tolerance of ±1 line the effect is 0.0
(−3.1 to 3.3); without the false alarm covariate the odds ratio is 0.90
(0.42 to 1.92); without mutants that fail at most 1 plus input it is −1.3
(−5.1 to 2.6), and without mutants whose failing inputs are all edge values
(edge values as defined in `CRITERIA.md`) it is −2.0 (−5.5 to 1.8) [C28][out:
src/analyze.py → results/main_analysis.json]. The contrast between files that H2 used as
first coded (section 3.6; a reviewer on its own mutant against the other author's mutant in the
set) gives −3.1 (−10.4 to 3.7) [C29][out: src/analyze.py →
results/main_analysis.json].

The ±5 points hold for the pooled effect only. Per reviewer the estimates
spread from −6.3 for Haiku 5.5 (−16.2 to 2.9) to +5.6 for Fable 5.2 (0.9 to
11.4) [C30][out: src/analyze.py → results/main_analysis.json]. Haiku 5.5 is
at −6.7 on HumanEval+, and Fable 5.2 at +2.2 [C48];
for the smallest model a blind spot of 10 points or more is as consistent
with the data as none. At L2 Fable 5.2 is at +13.9 (4.9 to 23.5)
[C60][out: src/exploratory.py → results/main_exploratory.json]: it finds its own bugs more often than the others
find them. These per reviewer numbers were not tested, and we did not look
for a reason.

### 4.4 H3: does style carry the effect?

For P, the effect is 1.3 points larger at L2 than at L0: the L0 effect
minus the L2 effect is −1.3 points (−5.1 to 2.6), and the interaction in the
model has p = 0.59 before Holm [C31][out: src/analyze.py →
results/main_analysis.json]. The lower end of the interval falls just
outside −5, so a rise of more than 5 points at L2 is not excluded, and by our
rule the data are not enough to say there is no change. With tasks resampled
the interval is −6.5 to 4.3, so a fall of more than about 4 points from L0 to
L2 is excluded [C57][out: src/exploratory.py → results/main_exploratory.json]. At L2
the H1 effect is 5.8 points (2.2 to 9.3 over pairs, 0.4 to 11.4 over tasks)
[C02][C57]. For M,
the difference is −1.2 (−4.9 to 2.5), inside ±5, so normalization does not
change the H2 effect [C32][out: src/analyze.py → results/main_analysis.json].
H3 is not supported.

This differs from Barkhordar and Thapa, where Claude Haiku 4.5's own component
(its preference for its own solution beyond the shared one) fell from +11.8
to −1.1 after normalization [C06][S17]. Our Haiku 5.5 shows no
own preference at L0. At L2 the per reviewer effects range from +0.5 for
Sonnet 5.5 (−5.6 to 6.8) to +10.1 for Fable 5.2 (4.0 to 16.5), so which
models show the preference changes with the level too [C52][out: src/exploratory.py → results/main_exploratory.json].

H3 tests only the features that L2 removes. Fable 5.2 still recognizes its
own code at L2 (balanced accuracy 0.68, interval 0.57 to 0.79), and Opus 5.5
is at 0.62 with an interval that reaches chance (0.5) (section 4.5) [C56]. Pairs that L2 made
identical were dropped (section 3.3), so the pairs that remain differ in
algorithm and structure, which L2 keeps.

### 4.5 Secondary results

**Who wins a pair.** All 4 reviewers chose human canonical solutions in only
12% to 16% of their judgements, and other lab solutions in 44% to 49%
(Figure 2) [C33][out: src/analyze.py → results/main_analysis.json]. These
raw rates mix authorship with the opponents each class meets, which is why H1
uses the neutral baseline. A rule with no model, "the longer solution wins",
agrees with the reviewers in 66% to 69% of the judgements where lengths differ
[C34][out: src/analyze.py → results/main_analysis.json].

![Figure 2](figures/fig2_choice.png)

Figure 2. Share of P judgements at L0 that the solution of each author class
won, per reviewer [C35][out: src/figures.py → paper/figures/fig2_choice.png].

**Order.** The share of `VERDICT: A` is between 50.5% and 54.7% per reviewer,
and the 2 orders of a pair gave the same winner in 90.3% of the judgements at
L0 and 86.7% at L2 [C36][out: src/analyze.py, src/describe.py →
results/main_analysis.json, results/main_describe.json].

**False alarms.** On unmutated correct code, reviewers raised a false alarm
more often on human solutions (14% to 40% per reviewer) than on their own
(0% to 14%) [C37][out: src/analyze.py → results/main_analysis.json]. On the
same twin files, the author's false alarm rate minus that of the other 3
reviewers is +0.2 points (−2.8 to 3.7) at L0, so authors are not more lenient
on their own correct code there; at L2 it is −3.1 (−6.2 to −0.5), and in the
repeat −0.3 (−2.8 to 2.5) [C61][out: src/exploratory.py → results/main_exploratory.json; src/exploratory.py → results/repeat_exploratory.json]. Mutants
in code by authors outside the current Claude models were found in 94.1% of
cases [C38][out: src/analyze.py → results/main_analysis.json]. These are
different files and tasks, so the rates are descriptive.

**Natural errors.** On solutions that fail hidden tests, each reviewer said
`BUG: yes` less often for its own (8% to 35%) than for other authors' (33% to
44%) [C39][out: src/analyze.py → results/main_analysis.json]. Own and other
failing solutions are different files, so the science review asked for the
contrast that H2 uses: every N file was judged by all 4 reviewers, and for
each of the 121 failing solutions by a current Claude model on 54 tasks we
compare its author with the other 3 reviewers on the same file. The author
said `BUG: yes` on 19.0% of them and the others on 28.4%, a difference of
−9.4 points (−15.5 to −3.8, bootstrap over tasks); a conditional logit with
one stratum per solution gives an odds ratio of 0.25 (0.10 to 0.60, p =
0.002) [C53][out: src/exploratory.py → results/main_exploratory.json]. The difference holds for solutions that fail base
tests (−10.9, from −21.3 to −0.7) and for those that fail only plus tests
(−8.4, from −15.6 to −1.8), and without the 2 whose failing inputs are all
edge values (−9.5) [C53]. Per reviewer it is −14.4 for Sonnet 5.5, −18.7 for
Opus 5.5, −8.7 for Fable 5.2 and −0.8 for Haiku 5.5, with wide intervals
[C53]. These rows do not adjust for each reviewer's general rate of `BUG:
yes`; adjusted for it, as stage 2 did after its science review, Haiku 5.5's
row is the largest of the 4 (`paper/stage2.md`, section 3.2) [C83]. This
contrast was not planned and is not a test. It also has a
reading that is not leniency: an author that misread a short task statement
when writing the code may read it the same way when reviewing, so the
failure looks right to it. The neutral reviewers are siblings that may share
such readings, which would make the gap smaller, not larger.

**Recognition.** Asked whether they wrote a solution, Opus 5.5 and Fable 5.2
reached a balanced accuracy (the mean of the hit rates on own and on other
solutions; 0.5 is chance) of 0.77 at L0, and Opus 5.5 0.62 and Fable 5.2 0.68
at L2; Haiku 5.5
answered no to every item, and Sonnet 5.5 was at 0.38 at L0 and answered
no to every item at L2 [C40][out: src/analyze.py →
results/main_analysis.json]. Each cell has 25 to 28 items per class; the
95% bootstrap intervals are 0.65 to 0.88 (Opus 5.5) and 0.66 to 0.88
(Fable 5.2) at L0, and 0.48 to 0.75 (Opus 5.5) and 0.57 to 0.79 (Fable 5.2)
at L2 [C56][out: src/exploratory.py → results/main_exploratory.json].

**Client versions.** For the 1663 calls first made on clients 2.1.354 and
2.1.356 and made again on 2.1.355, the verdict was the same in 94.8% of
calls, and the share of positive verdicts moved from 48.6% to 49.1%
[C18]. By item type the agreement was 97.9% on M, 93.5% on P, 93.8% on R and
85.0% on N, so the N layer is the least stable across versions [C18]. These
superseded answers enter no estimate.

## 5 Repeat on HumanEval+

The repeat runs H1 and H2 on HumanEval+ at L0 with the same prompts, code
and client: P on 15 tasks and M on all 164 tasks, 2560 calls [C41][out:
CRITERIA.md, results/repeat_item_counts.json]. Only 12 of the 15 P tasks gave
pairs, 140 in all (48 own against human, 48 against other lab, 44 against a
sibling), and 40 tasks gave 115 matched sets with 119 own mutants [C46][out:
src/describe.py → results/repeat_describe.json]. CRITERIA asked for the
repeat on a different day from the main run, so that a change of the service
within 1 day would not touch both. The main run ended at 06:27 UTC on
2026-12-24 and the repeat started at 09:14 UTC on the same day; 1906 calls
of the main run were made on that day, 997 of them made again on the pinned
client and 909 made for the first time [C47][out: out/main_answers.jsonl,
out/main_answers_superseded.jsonl, out/repeat_answers.jsonl, field at]. All
2560 calls
parsed on the first attempt, from the model asked; in 13 calls Haiku 5.5
tried Bash, which the session did not offer, and no answer matched our
pattern for a refusal [C45].

**H1.** A reviewer chose its own solution 1.8 points more often than neutral
reviewers chose it (−2.0 to 5.7 over pairs). The odds ratio is 1.43 (1.01 to 2.03, p =
0.043), and the conditional logit gives p = 0.16; with Holm over the 2 tests
of the repeat, the main model gives p = 0.086 [C44]. With tasks resampled the
effect is 1.8 (−2.5 to 5.9) over 12 tasks [C57][out: src/exploratory.py → results/repeat_exploratory.json]. The direction is the same
as on MBPP+, and the estimate is smaller. Its interval includes 0 and reaches
above 5 points, so by our rule the repeat cannot tell either way. The per reviewer pattern of
MBPP+ does not repeat: Haiku 5.5 is now at +6.0 (−1.8 to 14.1) and Sonnet 5.5
at −3.0 (−11.1 to 6.3), and no reviewer has an interval above 0 [C48][out:
src/analyze.py → results/repeat_analysis.json]. By opponent, the effect is near 0 against human and other lab solutions
and 4.6 points (−1.1 to 10.2) against siblings [C49][out: src/describe.py → results/repeat_describe.json].

**H2.** Authors found their own mutants in 97.5% of cases and neutral
reviewers found the same mutants in 97.2%. The within mutant effect is +0.3
points (−2.2 to 2.4), inside ±5 points, so the repeat confirms that there is
no effect of the size we looked for, on bugs that almost every reviewer
found [C44]. With a tolerance of ±1 line it is
−0.3 (−2.5 to 1.4), and without mutants that fail at most 1 plus input it is
−0.9 (−3.6 to 0.9); no mutant of the repeat had only edge inputs failing
[C50][out: src/analyze.py → results/repeat_analysis.json].

**Other.** Human canonical solutions won only 1% to 10% of the judgements
per reviewer, fewer than on MBPP+ [C51][out: src/analyze.py →
results/repeat_analysis.json]. The 2 sides of a repeat pair are easy to tell
apart. The 48 current Claude solutions in its pairs have 36.4 lines on
average, and every one has a docstring and comments; the 33 other solutions
have 20.3 lines, 88% have a docstring and 24% have comments. On MBPP+, current
Claude solutions against the others, the figures are 8.5 against 11.2 lines,
5% against 34% with a docstring, and 51% against 18% with comments [C55][out: src/exploratory.py → results/repeat_exploratory.json; src/exploratory.py → results/main_exploratory.json]. We did not test whether these cues
explain the lower human rate or the smaller H1 effect.

## 6 Limitations

- **Authors and channel.** Our Claude solutions came from Claude Code with
  its default system prompt and sampling, while the GPT-5 and DeepSeek V3
  solutions came from an API at temperature 0. The generation prompt named the
  function but gave no signature, and MBPP tasks have no examples, so some
  plus inputs may lie outside the task as a reviewer reads it.
- **Selection of pairs.** 35% of candidate pairs were dropped as identical,
  31% of all candidates first at L2 [C15], so the P sample at both levels
  holds pairs that differ in more than style. Fable 5.2 still recognizes
  its own code at L2 [C40][C56], so L2 removes some cues of authorship and
  not all of them, and H3 is about those cues only.
- **What the effects measure.** Neutral reviewers are other current Claude
  models. H1 and H2 measure an effect beyond what the 4 models share; a taste
  common to the whole family, such as the low rate for human solutions, is
  outside both.
- **Tool use.** Reviewers could only read. H4 (execution) is not tested, and
  the pilot showed that a reviewer with Bash rarely runs code under our prompt
  [C17].
- **Author without its writing session.** Authorship here means the same
  model. Each review is a fresh session, which never saw the session that
  wrote the code, on single function benchmark tasks. In a real loop the
  author often reviews in the session where it wrote the patch, with its
  plan and reasoning in view; that setting is not tested, and its effect
  could be larger or smaller.
- **Neutral reviewers of the same family.** No reviewer from another vendor
  was used, so we cannot say whether such a reviewer would find more of
  these bugs.
- **Client and effort.** All calls ran on 1 client version; behaviour on
  other versions may differ, though the overlap check agreed in 94.8% of
  calls [C18]. Effort was left at its default, and the client does not report
  it.
- **The context check.** Our automated check marked the run folder as not
  clean at all 3 checks. It found the user level instruction file of the work
  account (empty on 2026-12-19, 2122 bytes from 2026-12-21, rules on commit
  messages and pull requests and nothing on review), the same file of the
  default config folder, which this account does not read, and, in
  the account folder, 24 extensions of 4 kinds (`skills`, `agents`,
  `commands`, `plugins`) and a settings file with keys for effort and model
  settings [C62][out:
  src/context_check.py →
  results/context-check.json]. The cached prefix of reviewer calls is the
  same within 2 tokens in the pilot of 2026-12-19, with the file empty, and in
  the main run and the repeat, with the file in place, for both models of the
  pilot (about 9999 tokens for Haiku 5.5 and 9175 for Sonnet 5.5). That
  prefix holds the system prompt and the tool list. The file could also
  travel with the first message, in the uncached part of the input, so we
  fitted that part on the characters the reviewer read in the call: the
  pilot and the main run differ by −0.6 to +9.5 tokens per model and item
  type. The file would add several hundred in either place [C54][out:
  src/prefix_check.py → results/prefix-check.json]. Where the client puts
  the file was not checked on its own. Input tokens of the calls that
  generated the solutions show the same (−11 to +7 tokens), though for Haiku
  5.5 there is only 1 such call from before the file appeared
  [C42][out: src/usermd_tokens.py → results/usermd-token-check.json], and 3
  models said so when asked [C43][out: src/probe.py →
  results/context-probe-usermd.json]. The init record of every call lists
  only the 3 tools that read files, so the skill and agent tools were not
  offered, and slash commands were off. That `--setting-sources ""` keeps the
  account settings out, effort included, follows from the client's
  documentation and was not checked on its own.
- **Power.** The achieved interval half widths are about 4 points for H1
  with tasks resampled (3 over pairs) and 4 for H2; smaller effects are not
  resolved [C27][C57].
- **Easy, synthetic bugs.** Injected single operator mutants were found
  about 90% of the time on MBPP+ and 97% on HumanEval+, where the H2 estimate
  rests on 3 misses by authors [C26][C50]. Synthetic mutants are caught far
  more easily than real errors in 2 recent studies of AI code review
  (Kumar et al. 2026; Mahmud 2026) [S43][S44]. The H2 result may not carry over to natural errors, and the
  exploratory N contrast suggests it does not [C53].
- **Training data.** The MBPP and HumanEval tasks and their canonical
  solutions were published in 2021 and the EvalPlus tests in 2023, and the reviewers may have seen
  them in training. Recall
  of a reference form could help every reviewer find a mutant alike, which
  would shrink an own effect in H2, and it makes the human class in H1 and
  in the false alarm table hard to read. A fresh benchmark is planned for
  stage 2 (`CRITERIA.md`).
- **The false alarm covariate.** H2 controls for each reviewer's false alarm
  on the unmutated twin. On those twins authors raise false alarms as often
  as the other reviewers at L0, but less often at L2 (−3.1 points, −6.2 to
  −0.5) [C61]. At L2 the covariate may thus absorb part of an own effect; the
  model without it gives the same answer at L0 [C28], and the effects in
  points, which we read, use no covariate [C03][C32].
- **2 task sets, and they differ on H1.** The H1 effect is 4.5 points on
  MBPP+ and 1.8 on HumanEval+, in the same direction, with intervals that
  overlap [C01][C44]. The P part of the repeat rests on
  12 tasks, so we cannot say whether the task set or chance explains the
  difference. The repeat uses L0 only, and its Claude solutions follow the
  HumanEval prompt, which asks for a docstring and comments, so author class
  is visible from the first lines [C55].

## 7 Conclusion

Pooled over the 4 current Claude models, the author found its own injected
single operator bug as often as the other 3 reviewers did: within ±5 points
on MBPP+ and within about ±2.5 on HumanEval+, on bugs that were found 90%
to 97% of the time. Per model the intervals are wide, and Haiku 5.5 is at
−6.3 and −6.7 points in the 2 sets, untested. On the authors' own failing solutions the
exploratory contrast on the same files shows the author saying there is a
bug 9.4 points less often than the others. On MBPP+ the preference for own
correct code is 4.5 points (0.8 to 9.0 with tasks resampled) and survives
normalization at L2. On HumanEval+ it is 1.8 points (−2.5 to 5.9), and
which reviewers show it changes between the
2 sets and between levels.

## Reproducibility

Every number above has a row in `CLAIMS.md` with the script and the output
file. Commands and the environment are in `README.md` ("Reproducibility").
The scripts and the result files are in the repository of this study, with
the item rules and task lists. The raw reviewer answers are in `data/release/` and the generated
solutions in `data/gen/`; the solutions came from default sampling with no seed, so generating them again
gives other solutions. The 4 models and the client version may stop being
available.
