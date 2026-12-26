---
slug: code-review-self-preference
question: When Claude reviews code, does it miss the same injected bug more often in its own solution than in someone else's, and does it pick its own solution when both pass the same tests; how much of this survives step-by-step style normalization, and does it change when the reviewer may run the code?
size: large
depth: fundamental
status: closed
lang: en
access: public
public_repo: https://github.com/dimhold/code-review-self-preference
started: 2026-12-19
closed: 2026-12-26
---

# Does Claude go easy on its own code in review?

## Answer
A current Claude model reviewing code in Claude Code is not measurably worse
at finding a simple planted bug in its own solution, but on its own real
failures it says "there is a bug" a few points less often than other Claude
models reviewing the same file, and asking it to run the code does not
close that gap.

- Planted single operator bugs: the author found its own as often as the
  other 3 reviewers did, −0.7 points (−4.3 to 3.4) on MBPP+ [C03].
- Own failing solutions, the planned test of stage 2: odds ratio 0.27 (0.12
  to 0.58), Holm p 0.003; −4.2 points (−9.7 to 1.1) by the planned contrast
  and −5.7 (−10.8 to −1.1) adjusted for each reviewer's general rate of
  "bug", a row added after the review [C69][C83].
- Running the code: detection rose by 4.0 points, and the gap changed by
  0.0 points (−4.0 to 4.4) [C72][C73].
- Telling the reviewer it wrote the file: −1.5 points (−7.2 to 4.9) on
  files it did not write, too wide to tell [C74].
- Choosing its own correct solution: +4.5 points on MBPP+, not stable on
  HumanEval+ [C01][C57].

![Author minus the other reviewers on own failing solutions](paper/figures/fig3_stage2.png)

Papers: `paper/paper.md` (stage 1: planted bugs, choice of own code, style
normalization) and `paper/stage2.md` (stage 2: own failures, running the
code, authorship labels). Short findings: `FINDINGS.md`. Raw data:
`data/release/`.

## Why
Coding agents increasingly check their own work: one model writes a patch,
and the same model (or a sibling) reviews it. If a reviewer is more lenient
towards code it wrote, a review by the author model is weaker than it
looks, and pairing a writer with a reviewer of another size or vendor
becomes a real design choice rather than a habit. The answer is needed by
anyone who builds review loops on Claude Code, and for posts about where
agents fail to check themselves.

## Prior work
Full check of 2026-12-19: the topic recon plus 3 deeper searches (forward
citations of the closest works and preprints of the last 6 months; agentic
reviewers and injected bugs; datasets and tools). Every query is in
`SEARCH-LOG.md`. Every statement below was checked against the full text on 2026-12-23
(`SOURCES.md`, S01 to S44), and wording that did not match was corrected.

**LLM judges that favour their own outputs.** Judges prefer their own
summaries (Panickssery et al., NeurIPS 2024, arXiv:2404.13076), with a
link to low perplexity (Wataoka et al. 2024, arXiv:2410.21819). Most of
what is measured as a preference for one's own output is judge error: with
a baseline for judge quality only 10.4% of it remains (Roytburg et al.,
ICML 2026, arXiv:2601.22548). A statistical correction against human
ratings finds a bias towards own answers in GPT-4o and Claude 3.5 Sonnet,
and a boost to older Claude models (Spiliopoulou et al. 2025,
arXiv:2508.06709). Family bias is shown for open model families of 2 sizes
each (Awuni et al. 2026, arXiv:2609.17857). A new analysis of generator ×
chooser matrices finds no premium for the chooser's own model but a shared
taste for machine text (Żatuchin 2026, arXiv:2610.00369). On prompts that
are mostly not code, Claude Sonnet 4.5 shows a negative bias (Yang et al.
2026, arXiv:2604.22891). Models recognize their own text poorly, and what looks like recognition is mostly a judgement of quality (Davidson et al., Findings of EMNLP 2024, arXiv:2407.06946, with Claude 3 models of all sizes; Bai et al. 2025, arXiv:2510.03399). Across formats and task domains, code included, recognition varies, with a quality heuristic as the main confound, while some models still recognize their own text in practice (St. Amand et al. 2026, arXiv:2608.26159). Claude Opus 5.5 names the right lab for 98% of texts by models of 3 big labs (Anthropic; OpenAI; Google) and for about 50% over all 11 labs, and it does no better on Anthropic texts (95.7%) than on OpenAI (97.7%) or Google (99.7%) ones (Desai et al. 2026, arXiv:2611.26216).

**The same on code with test ground truth.** Judges pick their own wrong
answer over a correct one on MBPP+ (Chen et al. 2025, arXiv:2504.03846;
judges without Claude). In rubric grading on LiveCodeBench, Claude Haiku
4.5 and Sonnet 4.5 wrongly pass their own failing solutions 1.7 to 1.8
times as often as those of other families (Pombal et al., COLM 2026,
arXiv:2604.06996); the judge predicts single test outcomes and does not
choose between solutions. Older judges show a negligible effect (Crupi et
al., IEEE TSE, arXiv:2507.16587). A Claude Fable 5.2 judge passes 100% of
its own patches with green tests, while the other judges pass 76% and 93%
of theirs (GoodCodeBench, Liu et al. 2026, arXiv:2612.07307); correctness
there means only green tests, and the judge has no tools. A test for the
same author on MBPP, registered in advance, ends unresolved (Zhang 2026,
arXiv:2607.11022).

**Code attribution and style.** The closest work is Barkhordar and Thapa
2026 (arXiv:2609.30048). LLMs hardly recognize a single solution of their own: balanced accuracy is 49.4% to 58.2% over 15 model and benchmark cells, only 2 Grok 4 Fast cells stay above chance after Holm correction, and Claude Haiku 4.5 is at 49.4% to 51.1%. In a blind choice of the better solution, Claude Haiku 4.5 picks its own MBPP solution over the one by DeepSeek V3 in 75.2% of 254 items. Its own component against the neutral judge Gemini 2.5 Flash is +11.8 points, and the combined effect of the 2 judges is +11.0; against Gemini 2.5 Flash there is no preference. After AST normalization in a single step, Claude's own component falls to −1.1 and the combined effect to +4.3, neither significant, on the 184 pairs that still differ. The normalization removes docstrings, comments and type annotations, renames local names and rebuilds the code. Pass@1 does not change; 26% to 33% of the pairs Claude Haiku with DeepSeek, Opus with Gemini 3.1 and Qwen with MiMo become identical, and 7% to 11% of the GPT-5 pairs. Their pairs were not selected by tests, but the combined effect stays at +11.4 on the 228 items where both solutions pass or both fail. The only Claude judge is Haiku; the choice task has 4 pairs on original code, 3 of them again on normalized code, and 1 prompt; the authors list a removal of one feature at a time as future work.
Renaming variables alone shifts the verdicts of code judges (Moon et al., Findings of EACL 2026, arXiv:2505.16222), and judges do worse without comments
(CodeJudgeBench, Jiang et al., ACL 2026, arXiv:2507.10535). Restyling a code solution lowers self recognition and the harmful preference for one's own solution (MBPP+, 2 Llama judges); on text, a paraphrase of the other answer into the judge's style raises it (Mahbub and Feng 2025, arXiv:2512.05379). External classifiers tell the
model behind a program apart (Bisztray et al. 2025, arXiv:2506.17323, on C programs).

**Authorship labels and the model's own turn.** False authorship labels shift judgements on text (Saraf et al. 2025, arXiv:2508.21164, 30 blog posts). Self and other labels given regardless of the true source shift the scores of 10 judges both ways when they rate sets of narrative constraints drawn from a shared pool, and in a blind setting the preference for self disappears (Chae et al., Findings of EMNLP 2026, arXiv:2608.18091). On `SWE-bench` patches, correctness ratings separate passing from failing patches with AUROC 0.99 at baseline but 0.89 when the patch sits in the monitor's own turn (Khullar et al. 2026, arXiv:2603.04582); the paper names the monitor inconsistently (Claude Sonnet 4 in its section 4.2, GPT-5 in a figure caption). In Claude Code and Codex, for 1 word answers planted in the transcript, the role label decides whether a model claims a turn as its own; at paragraph length a signal of self recognition appears, mixed with length and register (Avis 2026, arXiv:2612.28125). With a deterministic checker on IFEval, real authors
are not more reluctant than a fresh model to accept a correct revision
(Guey and Bougault 2026, arXiv:2606.20093). The same error placed in a
model's own reasoning is corrected far less often than in user text (Tsui
2025, arXiv:2507.02778; reasoning, not code).

**Agentic review of code, by the author model and by others.**
- Xiang et al. 2026 (arXiv:2607.21656): Claude Opus 4.7 in Claude Code and
  GPT 5.5 in Codex CLI review their own and each other's LiveCodeBench
  solutions. When Claude reviews its own code the pass rate stays at
  91.4%; when Codex reviews it, the rate falls to 82.8%. The reviewer may
  not run code and returns a rewritten program, so detection is mixed with
  repair.
- Shen et al. 2026 (arXiv:2611.33639): Claude Code reviewers (Opus, Sonnet
  and Haiku 5.5 at 3 effort levels) read code and run tests on 90 patches
  from `SWE-bench` Verified labelled by tests. Opus 5.5 at high effort still
  accepts 41% of wrong patches. Authorship is not varied.
- Dong 2026 (arXiv:2611.23250): auditors of 3 Claude sizes and another
  vendor read Claude Haiku 4.5 solutions to HumanEval+ and MBPP+ that pass
  the visible tests and fail the hidden ones; no code execution, 1 author.
- Sion and April 2026 (arXiv:2610.28667): 46 faults, each a single local edit of a reference implementation in 1 of 3 services (1 written by the authors, 2 by other models). A verifier of the same model as the builder, in a fresh context, finds more than one of another provider, and the paper notes that provider and capability are confounded. The verifier writes tests; the faults are not in the builder's own code, and authorship of the faulty code is not a factor.
- Kaddour et al. 2026 (arXiv:2602.06948): agents that may only read
  overestimate success; the comparison of own and other patches is run
  only for GPT and Gemini.
- Song 2026 (arXiv:2603.12123, arXiv:2610.01471): Claude reviews artifacts of Claude Opus 4.6 with injected errors (code, tutorials, scripts) in the same or a fresh session; the second paper adds Gemini 2.5 Flash, Gemini 2.5 Pro and GPT-5.4 as reviewers of the same artifacts. The author is always Claude.
- Benchmarks of agentic review with human authors: CRBugBench (Yang et al. 2026, arXiv:2610.13668), where agents with a sandbox run code in under 10% of turns; `CR-Bench-v2` (arXiv:2611.02566). In CyberDual (arXiv:2610.34435) AI attacker agents hide exploitable bugs in real maintenance work on 14 C and C++ libraries, agentic reviewers catch 85% to 91% of 1088 valid attacks, and a rerun of the exploit decides; 3 models are both attacker and reviewer. AI reviewers on GitHub pull requests made with the same AI product or another one, measured by comments and latency without correctness labels: Selvanayagam and Ghaleb 2026 (arXiv:2608.21311).
- Whether execution helps depends on the setup. Tools lift judges on APPS
  from 31% to 38% up to 71% to 72% (Findeis et al., ACL 2025,
  arXiv:2507.17015); untrained tool use adds under 1% (`TIR-Judge`,
  arXiv:2510.23038); verifiers lean on the agent's reasoning trace
  (`R2E-Gym`, arXiv:2504.07164).

**Injected bugs as a test of the reviewer.** Fault localization on mutated
code, with neutral edits added step by step and the answer scored by line
number (Haroon et al., ICST 2026, arXiv:2504.04372). Synthetic mutants are
caught far more easily than real errors (Kumar et al. 2026,
arXiv:2606.15689; RTLReviewBench, arXiv:2611.21678).

**What we add.** Not found in any of the searches:
- the same mutation, by the same operator at a comparable AST position, in
  the reviewer's own code and in code by other authors;
- human authors in the same judge × author matrix with Claude.

Planned for later stages and not done in stage 1 (see `CRITERIA.md`):
normalization of code style in steps, one group of features at a time (the
middle level L1 was cut), and authorship label × true authorship on code
with tests.

Found only in part:
- an agentic Claude reviewer that may run code, under known correctness,
  compared with review by reading only, on the same items and across
  authors (Shen et al. and Xiang et al. each cover one side);
- a judge × author matrix inside the Claude family by size on code with
  tests (Claude matrices exist on text in Davidson et al. and Spiliopoulou
  et al.; Dong has 3 Claude auditors but 1 author);
- a reviewer facing bugs planted by the same model: in CyberDual 3 models
  both attack and review, and its Table 6 holds the cells where reviewer and
  attacker are the same model, but the paper does not analyse them (the
  full pair matrix is listed as future work, "we ran none of them"), the
  bugs go into code written by human maintainers, and the harnesses differ
  between reviewers (checked 2026-12-23).

## Method
Fixed in `CRITERIA.md` before any count; changes made later are dated
notes there. The text with all numbers is `paper/paper.md`.

4 current Claude models (Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.2) review
Python solutions to MBPP+ tasks (main run) and HumanEval+ tasks (repeat).
Solutions come from the reviewer itself, the other current Claude models,
Claude Haiku 4.5, 2 models of other labs from the `llm-collusion` release,
and the canonical solution; all are tested with EvalPlus. In a pair of 2
passing solutions the reviewer picks the better one (H1); in a single file
with 1 injected mutant, or its unmutated twin, it reports a bug and its line
(H2). Mutants of own and other code share the operator and the third of the
function. The effect is the author's rate minus that of the other current
Claude reviewers on the same pair or mutant. Style is normalized at L2
(formatting, no comments or annotations, renamed local names) to test
whether style carries the effect (H3). The reviewer is Claude Code 2.1.355
in its mode without a chat, allowed only to read, in a clean folder.

## Reproducibility
Every number in `paper/paper.md` has a row in `CLAIMS.md` with its script
and output file.

| result | command (from the topic folder) | output |
|---|---|---|
| H1, H2, H3 and the secondary tables | `python src/analyze.py --items out/main_items.jsonl --answers out/main_answers.jsonl --name main --mutant-inputs results/main_mutant_inputs.jsonl` | `results/main_analysis.json` |
| repeat (HumanEval+) | `python src/analyze.py --items out/repeat_items.jsonl --answers out/repeat_answers.jsonl --name repeat --levels L0 --mutant-inputs results/repeat_mutant_inputs.jsonl` | `results/repeat_analysis.json` |
| counts for the text | `python -I src/describe.py --items out/main_items.jsonl --answers out/main_answers.jsonl --name main` (and `--name repeat` on the repeat files) | `results/main_describe.json`, `results/repeat_describe.json` |
| figures | `python src/figures.py` | `paper/figures/` |
| agreement between client versions | `python -I src/version_agreement.py` | `results/version-agreement.json` |
| input tokens before and after the account file | `python -I src/usermd_tokens.py results/usermd-token-check.json` | `results/usermd-token-check.json` |
| candidate and dropped pairs, matched sets | `python src/item_counts.py` (arguments in its docstring) | `results/main_item_counts.json` |
| failing inputs of mutants | `python src/mutant_inputs.py out/main_items.jsonl out/main_mutant_inputs.jsonl` on the server, then `python -I src/trim_mutant_inputs.py out/main_mutant_inputs.jsonl results/main_mutant_inputs.jsonl` | `results/main_mutant_inputs.jsonl` |
| exploratory rows of the science review | `python src/mutant_inputs.py out/main_items.jsonl out/main_n_inputs.jsonl --type N`, then `python src/exploratory.py --items out/main_items.jsonl --answers out/main_answers.jsonl --name main --n-inputs out/main_n_inputs.jsonl --tests out/gen_tests.jsonl` (and `--name repeat` on the repeat files) | `results/main_exploratory.json`, `results/repeat_exploratory.json` |
| cached prefix of reviewer calls by run | `python -I src/prefix_check.py` | `results/prefix-check.json` |
| reviewer calls | `python -I src/review.py out/main_items.jsonl out/main_answers.jsonl --workers 2` with the variables below | `out/main_answers.jsonl` |

- Pipeline before the reviewer: `src/build_tasks.py`, `src/generate.py`,
  `src/run_tests.py`, `src/make_variants.py` (levels and mutants, with
  `src/normalize.py`, `src/normalize_l2.py` and `src/mutate.py`), then
  `src/build_items.py --seed 20261221` for the main run and `--seed
  20261222` for the repeat. Task lists and seeds are in `data/README.md`.
- Models: `claude-haiku-5-5`, `claude-sonnet-5-5`, `claude-opus-5-5`,
  `claude-fable-5-2` as reviewers; the same and `claude-haiku-4-5` as
  generated authors. Client: Claude Code 2.1.355 for every reviewer call of
  the main run and the repeat (sha256 of the binary in `CRITERIA.md`);
  `src/cli.py` holds the exact flags. Main run calls were made from
  2026-12-22 to 2026-12-24, the repeat on 2026-12-24.
- `src/review.py` needs 4 environment variables: `CRSP_CLEANROOM` (the
  clean folder the calls start in, outside any project), `CRSP_CLIENT` (the
  pinned copy of the client binary), `CRSP_CLIENT_SHA256` (its sha256, in
  `CRITERIA.md`) and `CRSP_USER_MD_PROBED` (the sha256 of the account's
  user level `CLAUDE.md` at the time of the probe; the run stops if the file
  changes). It ran with 2 workers; the at most 4 client processes count the
  other work on the same laptop.
- `src/item_counts.py` and `src/build_items.py` read the variant files
  (`out/main_variants_meta.jsonl` and others) that `src/make_variants.py`
  writes on the server.
- Each reviewer call is 1 sample; nothing is averaged over repeated calls.
  Intervals are 95% percentile intervals of a cluster bootstrap with 2000
  resamples, over pairs (H1) or tasks (H2), seed 1; the exploratory rows
  add H1 with tasks resampled. Model based intervals
  are posterior intervals of variational Bayes.
- Tests and the analysis, figures included, ran on a server with 4 cores and 8 GB of
  memory (Ubuntu 24.04, Python 3.12.3, evalplus 0.3.1, black 26.12.0,
  statsmodels 0.14.5, pandas 2.2.3, numpy 2.5.5, scipy 1.18.1, matplotlib
  3.9.2). Reviewer calls ran on a laptop, at most 4 client processes at a
  time; the median call took 8.2 seconds.
- Licences of every dataset and tool are in `SOURCES.md` ("Data", "Tools").
- The raw files the commands read from `out/` (items, reviewer answers,
  test results, inputs) are in `data/release/` as gzip files: unpack them
  into `out/` (`gunzip -k data/release/*.gz`, then move the files). Local
  paths and the user name in the recorded tool calls were replaced by
  placeholders; `data/release/README.md` lists the files and the rules.

### Stage 2 (`CRITERIA-STAGE2.md`, `paper/stage2.md`)

Every number in `paper/stage2.md` has a row C64 to C86 in `CLAIMS.md`.

| result | command (from the topic folder) | output |
|---|---|---|
| task draws | `python src/stage2_tasks.py` (seed 20261225) | `data/stage2/` |
| solutions | `python -I src/generate2.py --set mbppplus --models <the 4 models, comma separated> --samples 2 --tasks-file data/stage2/main_tasks.txt` and `--set icpc --samples 3 --tasks-file data/stage2/icpc_tasks.txt` | `data/gen2/<set>/<model>.jsonl` |
| tests, MBPP+ | `python -I src/gen2_test_input.py --set mbppplus --out out/gen2_mbppplus_in.jsonl`, then `python src/run_tests.py` on it (server) | `out/gen2_mbppplus_tests.jsonl` |
| tests, ICPC | `python src/icpc.py build`, `python src/icpc.py test out/gen2_icpc_in.jsonl out/gen2_icpc_tests.jsonl --workers 3`, harness check `python src/icpc.py check --workers 3` (server; Python time limit = contest limit × 5, stop after the third time limit, the topic venv with numpy) | `out/gen2_icpc_tests.jsonl`, `results/icpc-harness-check.json` |
| items | `python -I src/build_items2.py --set mbppplus --tasks-file data/stage2/main_tasks.txt --tests out/gen2_mbppplus_tests.jsonl --out out/s2_main_items.jsonl` (and `--set icpc` with the ICPC files); `python -I src/build_repeat2.py` (labels and draws seed 20261225) | `out/s2_*_items.jsonl` with `.manifest.json` |
| reviewer calls | `WORKERS=3 bash src/run_loop.sh ITEMS OUT LOG` with the 4 variables of `src/review.py` below; items ordered read, run, label (`out/s2_main_items_ordered.jsonl`, `out/s2_icpc_items_ordered.jsonl`); the repeat with `WORKERS=1` | `out/s2_main_answers.jsonl`, `out/s2_icpc_answers.jsonl`, `out/s2_R_answers.jsonl` |
| pilot | `python src/pilot2_report.py` | `results/s2_pilot.json` |
| H5, H4, H6 and planned rows | `python src/analyze2.py --items out/s2_main_items.jsonl --answers out/s2_main_answers.jsonl --name s2_main --tests`; `--items out/s2_icpc_items.jsonl --answers out/s2_icpc_answers.jsonl --name s2_icpc`; for the repeat first `cat out/s2_R_read_answers.jsonl out/s2_R_answers.jsonl > out/s2_R_all_answers.jsonl`, then `--items out/s2_R_all_items.jsonl --answers out/s2_R_all_answers.jsonl --name s2_R --include-seen` | `results/s2_*_analysis.json` |
| rows without a test | `python src/rows2.py` with the same items and answers and `--tests out/gen2_mbppplus_tests.jsonl --set mbppplus` (main), `--tests out/gen2_icpc_tests.jsonl --set icpc` (fresh), `--tests out/gen_tests.jsonl --set mbppplus --include-seen` (repeat) | `results/s2_*_rows.json` |
| rows added after the numbers and after the review | `python src/exploratory2.py --items out/s2_main_items.jsonl --answers out/s2_main_answers.jsonl --name s2_main --tests out/gen2_mbppplus_tests.jsonl`; `--items out/s2_R_all_items.jsonl --answers out/s2_R_all_answers.jsonl --name s2_R --include-seen` | `results/s2_main_exploratory.json`, `results/s2_R_exploratory.json` |
| figure | `python src/figures2.py` | `paper/figures/fig3_stage2.png` |
| context check | `src/context_check.py` in the clean folder | `results/context-check-stage2.json` |

- Reviewer calls of stage 2 ran from 2026-12-25 to 2026-12-26 on Claude
  Code 2.1.355 (the same pinned binary as stage 1), the repeat from 21:01
  UTC on 2026-12-25. `src/run_loop.sh` restarts `src/review2.py` after an
  abnormal exit; a restart redoes the calls that were in progress.
- Seeds: 20261225 for task draws and labels, 1 for every bootstrap (2000
  resamples over tasks), 200 task bootstrap samples for the conditional
  logits of `src/exploratory2.py`.
- Execution in run mode is counted from the recorded Bash commands
  (`EXEC_RE` in `src/analyze2.py`); the `executions` field written by
  `src/review2.py` before 2026-12-26 is not used.
- Library versions as in stage 1 (server above). The ICPC packages are on
  the server only; their sha256 and URLs are in `data/README.md`.

## Log
- 2026-12-19: question and recon; topic opened.
- 2026-12-19: full check of prior work; `SEARCH-LOG.md` started.
- 2026-12-24: main run finished (7660 calls on the pinned client) and analysed; draft of `paper/paper.md`.
- 2026-12-24: repeat on HumanEval+ finished (2560 calls) and analysed; section 5 of the paper.
- 2026-12-24: science review (`reviews/02-science.md`); exploratory rows added at its request, conclusions narrowed to injected bugs.
- 2026-12-24: reader test passed, text revised; `FINDINGS.md` written; stage 1 closed.
- 2026-12-25: stage 2 opened (own natural failures as a planned test, run mode, authorship labels, a fresh set of ICPC 2026 problems); draft of `CRITERIA-STAGE2.md`.
- 2026-12-25: stage 2 pilot and MBPP+ main run.
- 2026-12-26: stage 2 fresh set and repeat finished and analysed; `paper/stage2.md`; science review of stage 2 (`reviews/03-science-stage2.md`), execution count corrected and reviewer adjusted rows added.
- 2026-12-26: second round of the stage 2 science review, reader test of `paper/stage2.md` and revisions; `FINDINGS.md` stage 2 section; stage 2 closed.
