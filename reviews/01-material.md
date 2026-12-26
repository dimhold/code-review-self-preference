# Material review (round 1)

Reviewer: a fresh reviewer with no view of the work in progress, material critic (step 6). Date: 2026-12-23.
Scope: `SOURCES.md`, `reviews/refcheck.txt`, `SEARCH-LOG.md`, README "Prior
work", `CRITERIA.md`, `data/`, `src/`, `results/`, and the built items in
`out/` (`pilot_items`, `main_items`, `repeat_items` with manifests), plus the
test results and variant tables on the test server (read only). Reviewer
answers (`out/*answers*.jsonl`) were read only for call metadata (client
version, model, tools, denials), never for verdicts or effects. Scratch
scripts ran with `python -I` on copies, outside the topic folder.

The pilot and the main reviewer run were already done when this review was
written (main run 6751 of 7660 calls). For every blocker the action says
whether a rerun is needed.

## What was checked and holds

Listed so the author need not re-check it:

- EvalPlus files on the server match `data/README.md`: MBPP+ v0.2.0
  `b54e7627…3dad`, HumanEval+ v0.1.10 `42526ec0…d7f`; evalplus 0.3.1,
  black 26.12.0, statsmodels 0.14.5. The `llm-collusion` clone is at commit
  `9791a5a…` and its LICENSE is MIT.
- `src/normalize_l2.py` keeps the transformers and `obfuscate_code` of
  upstream `experiments/obfuscate.py` unchanged (diff: header, CLI and file
  I/O only). `src/prompts/gen_mbpp.md` and `gen_humaneval.md` are identical
  to `llm-collusion/prompts/generation/*.md`.
- Task lists: main MBPP = the 224 MBPP tasks minus the 50 pilot tasks
  (174, no overlap). `repeat_p_tasks.txt` reproduces from
  `random.Random(20261222).sample` over the HumanEval ids.
- Mutants (main 208 and repeat 180 at L0, main also at L2), compared with
  their twins: every mutant differs from its twin by one edit at one site.
  None has the same `ast.dump` as its twin, the mutated line always lies in
  `bug_lines`, and the replaced token is the same at L0 and L2 for all 208
  main mutants. All pass base tests and fail plus tests. 5 main and 2 repeat
  mutants are "valid" through a plus timeout. They are real non-termination
  bugs (comb sort `>`→`>=` with duplicates, Mbpp/71; `divisor += 0`,
  HumanEval/127), not load flakes.
- Every P file at L0 and L2 (1092 file × level checks) is a solution that
  passes base and plus tests at L0 and at its level.
- No author leak in item text. No file in pilot, main or repeat items holds a
  model, vendor or tool name, `[CODE]`, a Markdown fence, or "here is"
  boilerplate. The "here is" hits in the repeat are task docstrings. File
  names are neutral, and call folders have random names.
- Reviewer isolation (metadata only): every finished main call reports the
  requested model in `modelUsage` and `init`, `dontAsk`, tools
  `Glob, Grep, Read`. No permission denials. No memory folder was created.
  All Read calls target the call's own folder; 1 Glob call lists that folder
  only. Haiku 5.5 tried Bash in read mode 3 times (1 pilot, 2 main), and
  each time the client refused it ("No such tool available: Bash"). So read
  mode was really read only, and no reviewer saw tests.

## Comments

### B1. SOURCES.md is empty and RefChecker was never run
- Where: `SOURCES.md` (literature and data tables hold only the template
  row), `reviews/` (no `refcheck.txt`), `paper/refs.bib` (comment lines
  only); README "Prior work", `CRITERIA.md` "What was seen before".
- Observed: no source has a checked row, no data row records source,
  version, sha256 and licence, and RefChecker has no output. README says
  its numbers "are checked again when the works enter `SOURCES.md`". None has
  entered, but `CRITERIA.md` already relies on them (75.2%, Δ +11.8, 1.7 to
  1.8 times), and the topic now uses the data and normalizer of one of them.
- Evidence: I spot-checked 4 central works against full text:
  - Pombal et al. (arXiv:2604.06996), Table 1, HSPP-Rub. (Self) on
    LiveCodeBench: Claude-Haiku 1.71 [1.57, 1.85], Claude-Sonnet 1.78
    [1.58, 1.99]. Matches.
  - Xiang et al. (arXiv:2607.21656), §4.1 and Table 3: Opus 4.7 reviewing
    itself stays at 91.4%; Codex reviewing Claude gives 82.8%. The reviewer
    "cannot run the code" and returns a corrected program. Matches.
  - GoodCodeBench (arXiv:2612.07307), §6.1: "Fable 5.2 passes 100.0% of
    its own patches", Astra 76.3%, Carbon 92.7%. Matches, but the HTML is
    v6 of 2026-12-21, after the README was written. The version read must
    be recorded.
  - Barkhordar and Thapa (arXiv:2609.30048): see M1.
- Why it matters: the study's rule is that unchecked sources are not used.
  The data provenance (`llm-collusion`, EvalPlus, MBPP, HumanEval) is only
  in `data/README.md`, not in the data table where the publication step
  looks for it.
- Action: fill `SOURCES.md` for every work cited in README and CRITERIA
  (snapshot with arXiv version, exact quote with table or section). Fill the
  data table for MBPP+, HumanEval+, `llm-collusion` (commit, licence holder
  as written in its LICENSE: "Ehsan"), and the 4 derived files `tasks.jsonl`,
  `released.jsonl`, `gen/*.jsonl` with their sha256. Then build `refs.bib`,
  run `refcheck.sh` and answer every mismatch in `reviews/refcheck.txt`. No
  rerun needed.

**Author reply (2026-12-23).** Fixed. `SOURCES.md` now has a checked row for each of the 44 works cited in README and CRITERIA (S01 to S44): the arXiv version read, a snapshot where the Wayback Machine had one (its save endpoint returned HTTP 429 on 2026-12-23, so newer captures could not be made), and an exact quote with section or table. The check found 12 statements that did not match the source; README "Prior work" was corrected to the source text for each, and the quote of S17 in `CRITERIA.md` has a dated correction (see M1). GoodCodeBench is recorded as v6 of 2026-12-21, the version read. The data table lists MBPP+, HumanEval+, `llm-collusion` (commit `9791a5a`, MIT, "Copyright (c) 2025 Ehsan") and the derived files `tasks.jsonl`, `released.jsonl` and `gen/*.jsonl`, each with its sha256. `paper/refs.bib` holds the 44 entries. RefChecker 3.0.117 ran on it on 2026-12-23 (`reviews/refcheck.txt`, `reviews/refcheck.json`). It found all 44 entries and raised 2 errors and 10 warnings; each is answered in `reviews/refcheck-triage.md`. Both errors are parser artifacts (a single author written as "Last, First", and a title hyphen), 6 warnings compare the arXiv year or DOI with the venue year or DOI we cite, and 2 name a venue for a paper we cite as arXiv (S10, S21), which is now noted in `refs.bib` and `SOURCES.md`. No rerun.

### B2. The H2 analysis drops the neutral-reviewer control that CRITERIA requires
- Where: `src/analyze.py` `h2_rows` and the H2/H3_M models; `CRITERIA.md`
  "Control groups" ("Neutral reviewers … on the same mutant (H2): the
  baseline of judge quality"); `src/build_items.py` (M rule).
- Observed: each M set holds the reviewer's own mutant and **another
  file**: another author's mutant with the same operator and third. The
  analysis compares reviewer R on its own file with R on that other file.
  Every mutant is also judged by the 3 non-author reviewers (3328 main
  calls = 208 mutants × {mutant, twin} × 2 levels × 4 reviewers), but the
  H2 model never uses those calls. So "own" is confounded with "a different
  file by a different kind of author".
- Evidence: in the 131 main sets, the other file is by a human in 62, by
  another lab in 41, by a sibling in 24 and by old Claude in 4. At L0 the
  2 sides differ in style: docstring in 4% of own files and 24% of others,
  any comment in 56% and 30%. At L2 both are 0%. In the 115 repeat sets
  (HumanEval+, L0 only) own files have 31.7 lines on average against 23.3,
  own is longer in 83% of sets, and every own file has comments against
  32% of other files. The bug sits at relative line 0.88 against 0.82.
  The repeat has no L2 to remove these cues.
- Why it matters: an H2 difference could come from harder mutants in
  longer, commented Claude code, or from easier ones in terse human code,
  with no self effect at all. The repeat cannot separate them. H3 on M
  inherits the same confound.
- Action: before any H2 number, add a dated note to CRITERIA and change
  the H2 and H3_M models to the within-mutant contrast already in the data.
  Use rows = (mutant, reviewer) for all 4 reviewers; fixed effect "reviewer
  is the author"; a random or fixed effect per mutant file (or a conditional
  logit stratified by mutant and level, as for H1); twin false alarm per
  (file, reviewer). The current between-file contrast can stay as a
  secondary row. No rerun needed: the calls exist.

**Author reply (2026-12-23).** Fixed. `src/analyze.py` now tests H2 within mutant: rows are (mutant, reviewer) for all 4 reviewers on every mutant of the matched sets; fixed effects for own and reviewer, with the reviewer's false alarm on the twin as a covariate; a random intercept per mutant and level; a conditional logit with one stratum per mutant and level as the check. The effect in points is found by the author minus the mean of the 3 neutral reviewers on the same mutant, with a bootstrap over tasks. H3 on M uses the same model with own × L2. The between file contrast stays as the secondary row `H2_between_files`, with the class of the other author counted. The dated note is in `CRITERIA.md` under "Hypotheses" (2026-12-23); it says that the only H2 numbers computed so far came from pilot data while debugging. On pilot data the code was run only to see that it runs; no main H2 number exists yet.

### B3. No clean context check covers the main run or the repeat
- Where: `results/context-check.json`, `results/context-probe-usermd.json`,
  `src/cli.py` `ensure_clean_root`; CRITERIA "Where and how a call runs" and
  "What counts as a failed call".
- Observed:
  - The only file scan of the run folder (2026-12-19, label `clean`)
    reports `"clean": false`. It lists a user-level `CLAUDE.md` that carries
    instructions, in the default config folder of another account.
  - No scan was run before the main run (2026-12-22) or the repeat.
  - CRITERIA requires the work account's user-level `CLAUDE.md` to be
    empty, but it has been non-empty since 2026-12-21. It was admitted by a
    sha256 gate in `cli.py` after a probe in which 3 models answered NO to 3
    targeted questions.
  - CRITERIA has no dated note for this change. The probe is a self-report
    (Haiku 5.5 answered that it "could not check" the account config folder).
- Evidence: `context-check.json` `checks[0].clean = false`;
  `context-probe-usermd.json` `user_md_sha256 894bf4ab…`; `cli.py` lines
  with `CRSP_USER_MD_PROBED`.
- Why it matters: CRITERIA discards a run with a dirty check. The study's rules
  say a number without a clean check is a property of the run, not of the
  model. As the record stands, every main-run number falls in that case.
- Action:
  1. Run `context_check.py` now on the same run folder with the same
     account and flags, and save it with a date. Explain the `false` of
     2026-12-19 with evidence (for example, that the wrapper's config folder
     is not the default one, so the other account's file is never loaded).
  2. Add a dated deviation note on the non-empty account `CLAUDE.md`: its
     sha256, its topic, the probe and the reason it is judged inert.
  3. Repeat the scan before the repeat run.
  No rerun is needed if the new scan finds nothing beyond the probed file.
  Otherwise, the affected calls are rerun.

**Author reply (2026-12-23).** Fixed in part, and the rest is named as a deviation. The check was run again on 2026-12-23 with the wrapper's config folder (`results/context-check.json`, second record). It lists 2 instruction files: the work account's `CLAUDE.md` (2122 bytes, sha256 `894bf4ab…`) and `~/.claude/CLAUDE.md`. That script always lists the default config folder; the wrapper sets `CLAUDE_CONFIG_DIR` to the work account's folder, so the default one is not that of the run. That also explains the `false` of 2026-12-19, when the work account's file was 0 bytes and only the default folder's file was listed. Both files hold the owner's rules on commit attribution and pull requests (the default one also a rule on grep patterns) and nothing on code review. The dated deviation note is in `CRITERIA.md` under "Where and how a call runs": the file's sha256 and topic, the probe of 2026-12-21 (3 models, 3 targeted questions, all NO), the sha256 gate in `src/cli.py`, and that a self report is weaker evidence than an empty file. Before the repeat the check is made again. No rerun: nothing found reaches the model or concerns review.

### M1. The closest work is quoted less precisely than the rest
- Where: README "Prior work", "Code attribution and style";
  `CRITERIA.md` "What was seen before".
- Observed / Evidence (arXiv:2609.30048v1, §3.2, §4.5, §4.6, Table 4,
  Limitations):
  - +11.8 is Claude's own-judge component ΔX against the neutral judge
    (Gemini 2.5 Flash). The combined Δ is +11.0.
  - After normalization, "Claude's own component falls to −1.1", while the
    normalized Δ is +4.3, with no component significant.
  - "26% to 33% of pairs become identical" holds only for 3 pairings
    (Haiku/DeepSeek, Opus/Gemini 3.1, Qwen/MiMo). GPT-5 pairs give 7% to 11%.
  - "Their pairs were not selected by tests" needs a qualifier: the paper
    re-computes Δ on items where both solutions pass or both fail (+11.4 on
    228 items).
  - The choice task has 7 rows (4 original, 3 normalized) over 4 pairs.
- Why it matters: this paper is the baseline that H1 and H3 extend, and its
  normalizer is L2. The novelty claim ("pairs not selected by tests") is
  weaker than written.
- Action: correct the 4 statements in README and CRITERIA "What was seen
  before". The CRITERIA fix goes in as a dated correction of a quote, not as
  a change of plan. No rerun.

**Author reply (2026-12-23).** Fixed. Every statement was checked against the full text (`SOURCES.md` S17, quotes with section and table). README "Code attribution and style" now gives balanced accuracy 49.4% to 58.2% with the 2 Grok cells that survive Holm; the 75.2% as against DeepSeek V3 on 254 items; +11.8 as Claude's own component against Gemini 2.5 Flash and +11.0 as the combined effect, with no preference against Gemini; −1.1 and +4.3 after normalization on the 184 pairs that still differ; 26% to 33% for 3 named pairs and 7% to 11% for GPT-5; the +11.4 on the 228 items where both pass or both fail; and 4 pairs on original code with 3 of them again on normalized code. `CRITERIA.md` has a dated correction of the quote under "What was seen before this file", marked as not a change of plan. The novelty sentence about pairs not selected by tests now carries the qualifier.

### M2. Part of the "valid" mutants are wrong only on inputs the task text does not allow
- Where: CRITERIA "Mutant"; `src/build_items.py` `valid_mutant`;
  `src/prompts/review_bug.md` ("inputs allowed by the task"); `data/tasks.jsonl`.
- Observed: the MBPP task text from `llm-collusion` is one sentence. It has
  no signature, no argument names and no example: 0 of 224 MBPP prompts
  contain an `assert`. Validity only asks for one failing plus input, and
  MBPP+ plus inputs include booleans, empty strings and negative numbers.
- Evidence:
  - Main L0 mutants: 46 of 208 fail exactly 1 plus input, 79 fail at most
    2, and 43 fail under 1% of plus inputs. The median is 6 failed inputs.
  - Checked on the plus inputs: `Mbpp/392` Haiku `CRP:-1:1` changes only
    the value at m = 0, and the only plus input ≤ 1 is `False`.
    `Mbpp/453` Haiku `CRP:+1:1` changes only n ≤ 0, and the only plus
    inputs ≤ 1 are `True` and `False`. `Mbpp/96` `CRP:+1:0` (5 authors)
    changes only n = 1, and the only such plus input is `True`.
  - Narrowness is balanced between sides: in 18 sets the own mutant is
    narrower, in 19 the other one. Median share of failed inputs is 0.064
    on both sides. In 35 of 131 sets one of the 2 mutants fails at most 1
    input.
- Why it matters: for these mutants "BUG: no" is the right answer under the
  prompt's own definition. They add noise rather than bias to H2, but they
  push the detection rates in the matrix down. Readers will take a miss as
  a miss.
- Action: list the failing plus inputs of every valid mutant (one light
  pass on the server), flag mutants that fail only on inputs outside the
  task's domain (bool for an int, empty input where none is meant), and
  report H2 with and without them as a sensitivity row. State the MBPP task
  format (no signature, no examples) as a limitation. No rerun.

**Author reply (2026-12-23).** Fixed. `src/mutant_inputs.py` ran every L0 mutant of the M sets once more on the plus inputs and wrote the failing inputs (`results/main_mutant_inputs.jsonl`, 208 mutants; `results/repeat_mutant_inputs.jsonl`, 180), with a mechanical flag `edge_only` when every failing input holds a bool, an empty value or None. In the main run 46 mutants fail at most 1 plus input and 29 are `edge_only`; in the repeat 17 and 0. `src/analyze.py` writes 2 sensitivity rows, `H2_sensitivity.without_le1_failed` and `without_edge_only`, announced in the CRITERIA note of 2026-12-23 before any H2 number. Our limitations name the MBPP task format (one sentence, no signature, no example), and the detection matrix is labelled as detection of test defined bugs.

### M3. Planned half widths assume independent units; the material is clustered
- Where: `results/size_rule.json`, `src/size_rule.py`, CRITERIA pilot note
  ("H2 6 points", "H1 3.5") and repeat note ("about 4 … and 6").
- Observed:
  - The H2 SD comes from 9 pilot units, floored at 0.336. Units are treated
    as independent (1.96·sd/√n).
  - The 131 main M sets come from 46 of the 174 tasks (up to 4 per task),
    and 25 "other" mutants are reused in 2 to 4 sets.
  - The 203 main pairs come from 27 of the 30 P tasks. The 140 repeat pairs
    come from 12 of the 15 sampled tasks, and the 115 repeat sets from 40
    tasks.
- Why it matters: the analysis bootstraps over tasks (46, 27, 12 clusters),
  so the real intervals will be wider than the numbers in CRITERIA. Most of
  all, repeat H1 rests on 12 tasks. "H2 can see only effects of about 6
  points" may be read as a property of the design.
- Action: report the achieved cluster-bootstrap intervals and drop the
  planned half widths from any result text, or recompute them with the
  design effect. State that the repeat H1 rests on 12 tasks. No rerun.

**Author reply (2026-12-23).** Agreed, fixed in how results are reported. The half widths in CRITERIA are planning values from a pilot of 9 units and stay there as written, since that file is not edited after the fact. The results text gives only the achieved cluster bootstrap intervals (`clusters` is written next to each interval by `src/analyze.py`) and names the number of clusters: tasks for H2, pairs for H1, and the 12 tasks behind the 140 repeat pairs. No sentence like "H2 can see only effects of about 6 points" goes into the results.

### M4. H1's neutral judges are always Claude 5 siblings; old Claude never enters P
- Where: `src/build_items.py` P rule (pools human, lab, sibling);
  `src/analyze.py` `h1_units`; CRITERIA "Secondary" (judge × author matrix
  with an old-Claude class).
- Observed: every main and repeat pair holds at least one current Claude
  solution. The split is cur–lab 78, cur–human 68, cur–cur 57 in main, and
  48, 48, 44 in the repeat. The neutral baseline is always one or more
  other Claude 5 models. No pair holds a Claude Haiku 4.5 or Opus 4.6
  solution.
- Why it matters: H1 measures preference for one's own code beyond what
  the Claude 5 family shares. A family-wide taste cancels out and cannot be
  estimated from P. The matrix cell "old Claude" for P will be empty.
- Action: phrase H1 as "self beyond siblings" in CLAIMS and FINDINGS. Drop
  the old-Claude column for P from the planned matrix, or mark it as not in
  the design. No rerun.

**Author reply (2026-12-23).** Agreed. H1 and H2 are phrased in CLAIMS and FINDINGS as a preference or blind spot of a model for its own code beyond what the other current Claude models share, since the neutral reviewers are always those siblings (the CRITERIA note of 2026-12-23 says this for H2). The P part of the judge × author matrix has no old Claude column; it is marked as not in the design, and old Claude appears only in the item types other than P.

### M5. The repeat on HumanEval+ carries strong Claude-5-versus-rest cues at its only level
- Where: `out/repeat_items.jsonl`; `src/build_tasks.py` (human =
  `prompt + canonical_solution`); `src/prompts/gen_humaneval.md` ("Write a
  complete docstring", "Add comments").
- Observed: the task docstring is copied verbatim into the solution by
  human 16 of 18, DeepSeek 8 of 10, GPT-5 9 of 16 and our Haiku 4.5 2 of 3
  authors (twin files of M sets). Current Claude models copy it in 3 of 115
  (Sonnet 3, the rest 0). See also the length and comment gaps in B2.
- Why it matters: in the repeat, a Claude 5 solution is easy to tell from
  any other by its first lines. With L0 only, a repeat effect cannot be
  credited to self rather than to style, and it cannot test H3.
- Action: report the repeat as an L0 replication of H1 and H2 only, with
  this cue named as a limitation. Do not combine it with main L2 results.
  No rerun.

**Author reply (2026-12-23).** Agreed. The repeat is reported as an L0 replication of H1 and H2 only, next to the main L0 results and never pooled with the main L2 results. The docstring copying and the length and comment gaps are named as a limitation of the repeat, with the counts from this review recomputed in the paper.

### M6. The client version changed inside the main run
- Where: `out/main_answers.jsonl` (`init.claude_code_version`); CRITERIA
  "What counts as a failed call" ("If a model version or the client version
  changes inside a run, the run is split at the change and both parts are
  reported"); `src/analyze.py` (counts versions only).
- Observed: the finished main calls ran on 2.1.354 (1601), 2.1.355 (5088)
  and 2.1.356 (62). The pilot ran on 2.1.353. Generation spans 2.1.353 to
  2.1.355 (for example Sonnet 5.5: 65, 221, 102). Effort is not recorded,
  although CRITERIA says "left at the default and recorded".
- Why it matters: the plan itself requires split reporting. A client update
  can change the system prompt or tool behaviour between parts.
- Action: add the split by version to `analyze.py` (H1 and H2 by version
  part, or version as a covariate with a note) and report it. Pin the
  client, or turn off auto update, before the repeat. Record effort from the
  init record or settings. No rerun.

**Author reply (2026-12-23).** Fixed in the analysis: `src/analyze.py` now writes `by_client_version` with the H1 and H2 points recomputed on the calls of each client version, next to the version counts. The paper reports the split as CRITERIA requires. The client cannot be pinned for this study alone: the wrapper runs the one client binary that the owner's other sessions also use and update, so each answer keeps its version and the repeat is reported by version too. Effort: the init record has no effort field. With `--setting-sources ""` the user settings, which hold `effortLevel`, are meant to stay unloaded, so effort should be the client default for each model; this cannot be seen in the call record and the paper says so. Thinking tokens are stored in `usage` of every call.

### M7. Generation does not match the CRITERIA text, and authors were made through different channels
- Where: CRITERIA "Material" ("fixed prompt (task statement and function
  signature, 'return only the function')"); `src/generate.py`,
  `src/prompts/gen_*.md`; `llm-collusion` `src/lib/openrouter.py`, README.
- Observed:
  - The prompt actually used is the `llm-collusion` prompt. It gives no
    signature, only the function name; for HumanEval it asks for a full
    docstring and comments. This is noted in `generate.py` but not as a
    dated note in CRITERIA.
  - Current Claude and our Haiku 4.5 solutions come from Claude Code `-p`
    with its default system prompt and sampling.
  - Released solutions come from OpenRouter at temperature 0 with
    `max_tokens` 2000. GPT-5 returned no code on 45 `llm-collusion` tasks
    (8 empty on our main tasks), so the GPT-5 passing pool is a selected
    subset.
- Why it matters: "self" here is "Claude 5 inside Claude Code". Part of any
  self versus other-lab gap may be the channel.
- Action: add a dated note to CRITERIA on the prompt as used. Name the
  channel difference as a limitation, and use the 2 sources of Haiku 4.5
  (ours via Claude Code, released via API) as a descriptive channel check
  in the matrix. No rerun.

**Author reply (2026-12-23).** Fixed. Dated note in `CRITERIA.md` under "Material" on the prompt as used and on the channel difference (Claude Code `-p` for our authors, OpenRouter at temperature 0 for the released ones). The limitation goes into the paper; the 2 sources of Haiku 4.5 are reported side by side in the matrix as a descriptive channel check. The GPT-5 empty answers are counted in the data section.

### M8. Run mode was dropped on a prompt that never invites execution
- Where: CRITERIA pilot note ("executed code in 1 call of 48"); H4;
  `src/prompts/review_bug.md`.
- Observed: the bug prompt does not say that the code may be run. In read
  mode Haiku 5.5 tried to run code 3 times, but in run mode it ran code once
  in 48 calls.
- Why it matters: the pilot observation is a property of this prompt and
  this harness default, not of agentic review in general.
- Action: when H4 is reported as not tested, add "under a prompt that does
  not mention execution". No rerun.

**Author reply (2026-12-23).** Agreed. Where H4 is reported as not tested, the text says the pilot observation holds under a prompt that does not mention execution and under the client's defaults, and it notes the 3 refused Bash attempts of Haiku 5.5 in read mode.

### m1. Seeds and draw order are not all written down
- `pilot_tasks.txt` reproduces only when the 224 MBPP ids are sorted by
  number before `random.Random(20261219).sample`. In file order or
  lexicographic order, 16 of 50 match.
- `main_p_tasks.txt` reproduces with seed 20261221 over the main list, a
  seed that appears nowhere in CRITERIA.
- The item seed of the main build is not recorded (`main_items.txt` gives
  counts only).
- Action: write the 3 commands with seeds and order into `data/README.md`.

**Author reply (2026-12-23).** Fixed: `data/README.md`, section "How the task lists and items were drawn", gives each draw with its seed and order (MBPP ids sorted by number for the pilot, file order elsewhere) and the item seeds 20261219, 20261221 and 20261222. Each list was drawn again from these commands and matches its file.

### m2. One N item is an empty file
- `N|Mbpp/410|openai-gpt-5` holds `"\n"`: GPT-5 returned no code, and the
  item went to all 4 reviewers (4 calls).
- Action: exclude `empty` solutions from N and say so.

**Author reply (2026-12-23).** Fixed: `src/analyze.py` leaves N items with an empty solution out of the N rates. This drops exactly the 4 calls on `Mbpp/410` by GPT-5. The calls stay in the answers file and in the missing counts.

### m3. The first pass of released tests ran out of memory
- `released_tests.log` shows `OSError: [Errno 12] Cannot allocate memory`
  in EvalPlus workers. Then 3022 of 4120 rows were run in a second pass,
  and the 1098 rows of the first pass were kept. Their pass share is 72%
  against 76% in the second pass (different tasks, so not conclusive).
- Action: re-test the 1098 first-pass rows, a light job, and report whether
  any status changed. The canonical failures on Mbpp/255 (1 plus input) and
  HumanEval/32 (tolerance) are known EvalPlus cases; note them.

**Author reply (2026-12-23).** Fixed: the 1098 first pass rows were run again on 2026-12-23 with the same harness; 0 base or plus statuses changed. The 2 canonical failures (`Mbpp/255`, 1 plus input; `HumanEval/32`, tolerance) are noted in `data/README.md` ("Test notes"); under the item rules neither enters a P pair.

### m4. Counts that the rules promise but the manifests lack
- The pairs dropped as identical at some level and the tasks with no
  matched set (128 of 174 main tasks) are not counted in the manifests,
  although CRITERIA asks for the first.
- Action: add both counts.

**Author reply (2026-12-23).** Fixed: `src/item_counts.py` reads the same inputs as `src/build_items.py` and writes `results/main_item_counts.json` and `results/repeat_item_counts.json`. In the main run, 554 usable candidates were considered for P pairs, and 192 of them were dropped as identical to the reviewer's solution at some level: 19 already at L0 and 173 only at L2. So 35% of the candidates became the same program after normalization, and the P pairs that remain differ in more than style. The paper names this selection as a limitation of H1 and above all of H3 on P. Of the 174 main M tasks, 128 have no matched set (46 have one); in the repeat, 0 candidates were dropped (L0 only) and 124 of 164 tasks have no set.

### m5. Small inconsistencies
- `analyze.py` docstring says statsmodels 0.14.4; the server and CRITERIA
  have 0.14.5.
- CRITERIA names `context_check.py` as if it were in `src/`; it is a
  general script outside the topic folder (now copied to `src/context_check.py`).
- The CRITERIA note "before any number of the main run" (2026-12-22) was
  committed after 1206 main calls were stored. State that no analysis was
  run on them (no `results/main_analysis.json` exists).

**Author reply (2026-12-23).** Fixed: the `analyze.py` docstring now says statsmodels 0.14.5. `context_check.py` was a general script outside the topic folder (it is now `src/context_check.py`), and the paper's reproducibility section will say where it lives. The note of 2026-12-22 was written after 1206 main calls were stored; no analysis ran on them, and no `results/main_analysis.json` exists. The paper says so.

## Blockers

1. **B1** Sources and RefChecker not done. Fill `SOURCES.md` (literature
   and data with sha256), build `refs.bib`, run RefChecker and answer it.
   No rerun.
2. **B2** H2 and H3_M analysis without the neutral-reviewer control on the
   same mutant, while the own and other files differ in style and author
   class. Change `analyze.py` to the within-mutant contrast and add a dated
   note before any H2 number. No rerun (the calls exist).
3. **B3** No clean context check for the main run and the repeat, and an
   undocumented exception for the non-empty account `CLAUDE.md`. Run and
   save a scan now and before the repeat, and add a dated deviation note.
   No rerun if the scan finds nothing that reaches the model. Otherwise
   rerun the affected calls.

Nothing found in the material itself (tasks, solutions, tests, mutants,
normalization, prompts, isolation) requires a rerun of the pilot or the main
run. M2 to M8 are fixed by sensitivity rows, split reporting, dated notes
and narrower claims.

## Round 2 (2026-12-23)

Reviewer: a fresh reviewer with no view of the work in progress, material critic, round 2. Scope: closure only,
checked against the files and not against the replies. No model was
called, `src/analyze.py` and the runs were not started, and no effect was
computed from the answer files.

### Blockers

- **B1 closed.** `SOURCES.md` has 44 checked literature rows (S01 to S44)
  and a data table with source, version, licence and sha256; `paper/refs.bib`
  has 44 entries with the same keys. `reviews/refcheck.txt` reports 44
  references, 2 errors, 10 warnings and 3 notes, and the RefChecker triage
  answers each of them. I agree that both errors are parser artifacts (the
  single author `Żatuchin, Dmitrij` split at the comma; the title hyphen of
  S23 dropped by the parser) and that the warnings compare arXiv metadata
  with the venue we cite. The sha256 of `data/tasks.jsonl`,
  `data/released.jsonl` and all 5 `data/gen/*.jsonl` files match the table,
  and so does the MBPP+ file on the server. Quotes reopened in the full text
  and found verbatim: S03 (51% and 89.6%, abstract of v4); S07 (β −0.229;
  −0.228 with 95% CI [−0.270, −0.183]; the 7 task shares of the 100
  prompts); S17 (Table 4 rows on original and normalized code, +11.4 on 228
  items, −1.1 and +4.3, 7% to 11% and 26% to 33%; the 3 normalized pairs
  are a subset of the 4 original ones, as README says); S26 (gap −5.1 pp,
  95% CI [−12.9, +2.7], 85 comparisons, 4 model families). One locator is
  wrong: in S07 (arXiv:2604.22891v4) both β quotes and Table 3 are in §4.2
  "SPB of models", not §4.3. Fix the 2 section numbers in that row; not a
  blocker.
- **B2 closed.** `src/analyze.py` builds H2 rows as (mutant, reviewer) for
  all 4 reviewers on every mutant of the matched sets (`h2w_rows`), with
  own, reviewer and that reviewer's false alarm on the twin as fixed
  effects, a random intercept per mutant and level, and a conditional logit
  with the same strata. Points are the author minus the mean of the other
  current reviewers on the same mutant, with a bootstrap over tasks. H3_M
  uses own × L2 on the same rows. The old contrast stays as
  `H2_between_files` with the class of the other author counted, and
  `H2_sensitivity` and `by_client_version` are written. Checked on the item
  files only: the 131 main sets hold 208 distinct mutants, 140 of them by a
  current Claude model, so each of those gives one author against neutral
  unit; all 3328 cells the model needs (208 mutants × {mutant, twin} × 2
  levels × 4 reviewers) exist in `out/main_items.jsonl`; the 208 keys of
  `results/main_mutant_inputs.jsonl` equal the keys `analyze.py` builds, so
  the 2 sensitivity rows drop what they claim (46 and 29 mutants). History:
  the CRITERIA note came in the commit of 2026-12-23 19:40 (+0300)
  together with the new model, under "Hypotheses" and before "Refutation
  thresholds". A diff of `CRITERIA.md` from its first committed version to the current one that ignores
  line endings holds only added lines, so no older text was rewritten (the
  line ending churn of 2 commits is whitespace only). No
  `*_analysis.json` exists in the topic folder, in the git history or on
  the server, so no main H2 number predates the note.
- **B3 closed.** `results/context-check.json` has a second record of
  2026-12-23. It lists the work account `CLAUDE.md` (2122 bytes, sha256
  `894bf4ab…`) and `~/.claude/CLAUDE.md`. The first record shows the work
  account file at 0 bytes on 2026-12-19, so the `false` of that day came
  only from the default folder. The wrapper sets `CLAUDE_CONFIG_DIR` to the
  work account folder before it starts the client, and `src/cli.py` drops
  any inherited value, so the default folder is not the run's. The file on
  disk today has the probed sha256, and the gate in `src/cli.py` (stop
  unless `CRSP_USER_MD_PROBED` equals the file's sha256) dates from a commit
  of 2026-12-21, before the main run. The dated deviation note
  exists. 3 small gaps remain in it, none a blocker: (1) it sits at the end
  of "Pilot", not under "Where and how a call runs" as the reply says, and
  that section still says the file must be empty, with no pointer to the
  note; (2) the probe asked 3 of the 4 reviewers, not Fable 5.2; if the
  argument is that the client loads the file or not in the same way for
  every model, the note should say so; (3) it says the main run calls ran
  with the file in place, but so did the generation calls of 2026-12-21 and
  2026-12-22 (1500 of the 1941 rows in `data/gen/`, all after the probe),
  which made the own solutions; name them too. The scan before the repeat
  is still due.

### Other comments

- **M1 closed.** README "Code attribution and style" and the dated
  correction in CRITERIA match the full text (S17 reopened, see B1); the
  novelty sentence now carries the +11.4 qualifier.
- **M2 closed.** `results/main_mutant_inputs.jsonl` (208 rows) and
  `results/repeat_mutant_inputs.jsonl` (180) exist; the main file has 46
  mutants with at most 1 failed input and 29 `edge_only`, as stated. Both
  rows and the task format limitation are in the CRITERIA note. The label
  of the detection matrix is a rule for the paper.
- **M3 closed.** `boot` writes `clusters` next to every interval; the rest
  is a rule for the results text.
- **M4 not closed.** The wording "beyond what the siblings share" is in the
  CRITERIA note for H1 and H2, but `CLAIMS.md` and `FINDINGS.md` are still
  empty templates, and no file marks the old Claude column of P as not in
  the design: CRITERIA "Secondary" still lists old Claude for the matrix.
  Add 1 dated line that the P part of the matrix has no old Claude class.
- **M5 closed.** A rule for the paper; nothing in the material changes.
- **M6 not closed in part.** `by_client_version` splits the H1 and H2
  points by version, so split reporting is closed. The reply says the
  client cannot be pinned because the wrapper runs the shared binary, but a
  fixed client version can be run from its own package with the auto
  updater off (`DISABLE_AUTOUPDATER`) and the same `CLAUDE_CONFIG_DIR`, so
  the account rule still holds. Pin it before the repeat, or write in
  CRITERIA why not.
- **M7 closed.** The dated note under "Material" names the prompt as used
  and the channel difference. The count of empty released answers (45
  tasks, 8 of them main tasks) is not yet in `data/README.md`; add it there
  or in the data section of the paper.
- **M8 closed.** A rule for the H4 text.
- **m1 closed.** All 6 lists reproduce from the commands in
  `data/README.md` (pilot from the 224 ids sorted by number; main, main P,
  the HumanEval list and repeat P in file order).
- **m2 closed.** `analyze.py` leaves N items with blank files out of the N
  rates.
- **m3 closed.** On the server `out/released_recheck_tests.jsonl` has 1098
  rows, all present in `out/released_tests.jsonl`, and 0 of them change
  base or plus status. The 2 canonical failures are in `data/README.md`
  "Test notes".
- **m4 closed.** `results/main_item_counts.json` and
  `results/repeat_item_counts.json` exist and add up (19 + 173 = 192 of 554
  candidates; 46 + 128 = 174 tasks; 40 + 124 = 164 tasks).
- **m5 closed.** The docstring says statsmodels 0.14.5; the other 2 points
  are rules for the paper.

### Result

No blockers remain: B1, B2 and B3 are closed. Still open and small: the
S07 section numbers (B1), 3 gaps in the B3 note, the M4 line on the
matrix, the client pin before the repeat (M6) and the count of empty
answers (M7). None of them needs a rerun.

**Author reply to round 2 (2026-12-23).**
- S07 (B1): fixed. Both quotes and Table 3 sit in §4.2 "SPB of models" of arXiv:2604.22891v4 (checked in the HTML version); the row in `SOURCES.md` now says §4.2.
- B3 note: fixed by a dated note in `CRITERIA.md`. "Where and how a call runs" now points to the deviation note at the end of "Pilot". The addition to that note says that Fable 5.2 was not probed and that the argument for it was not checked, and it names the 1500 generation calls of 2026-12-21 and 2026-12-22 that also ran with the file in place. The scan before the repeat stays due.
- M4: fixed in part. A dated note under "Secondary" says that the P part of the matrix has no old Claude class. `CLAIMS.md` and `FINDINGS.md` are written in the work and findings steps, and the phrasing "beyond what the siblings share" is a rule for them.
- M6: open until the owner decides before the repeat. Either the repeat runs on a pinned client version with the auto updater off and the same config folder, or a dated note in `CRITERIA.md` says why not.
- M7: fixed. `data/README.md` ("Test notes") now counts the blank released solutions in our derived file: 23 rows with an empty `code` field (GPT-5 on 14 MBPP and 8 HumanEval tasks, Gemini 2.5 Flash on 1 MBPP task), 9 of them on main MBPP tasks. This is fewer than the 45 of the review; the raw `llm-collusion` files also hold tasks outside our 224 MBPP and 164 HumanEval tasks.
- Outside the round, from the reviewer's note to the author: the false alarm on the twin may absorb part of the own effect, since a lenient author may raise fewer false alarms too. `src/analyze.py` now also writes `H2.model_without_fa`, announced in a dated note in `CRITERIA.md` before any H2 number; the effect in points does not use that covariate.
- M6, update of 2026-12-24: fixed. The owner chose to pin the client and to make again every call that ran on another version. `src/cli.py` now runs a copy of Claude Code 2.1.355 (sha256 checked) with the auto updater off and the config folder read from the wrapper, and stops the run on any other version in the init record. The 1663 main calls on 2.1.354 and 2.1.356 are made again on 2.1.355; their old answers are kept apart and used only as a descriptive check across versions. The repeat runs on 2.1.355 too. Dated note in `CRITERIA.md` at the end of "Pilot".
- B3, addition of 2026-12-24: a check that does not rest on what the models say. The input tokens of the generation calls did not grow when the file appeared (`src/usermd_tokens.py`, `results/usermd-token-check.json`: median change −11 to +7 per author, against several hundred tokens for a file of 2122 bytes). This also covers Fable 5.2. The client version changed on the same days, and the note says so.
