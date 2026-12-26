# Data

- `tasks.jsonl`: 388 tasks (224 from MBPP+ that are also in MBPP sanitized
  test, and 164 from HumanEval+). Built by `src/build_tasks.py` from
  EvalPlus MBPP+ v0.2.0 (`MbppPlus-v0.2.0.jsonl`, sha256
  `b54e762755248ca411b523c917fa9f93c07b5ff2966bf60b3917b853926a3dad`) and
  HumanEval+ v0.1.10 (`HumanEvalPlus-v0.1.10.jsonl`, sha256
  `42526ec0e7d5f3ee0b06d6ced98f8c8bae3d76519151bfb3d36f79010645bd7f`),
  downloaded by evalplus 0.3.1 on 2026-12-19, and from `llm-collusion`
  (commit `9791a5a125223776c3c2d49902af558f7599b05a`). The task text is the
  one every generator in `llm-collusion` received. Licences: EvalPlus
  Apache-2.0; MBPP CC BY 4.0; HumanEval MIT; `llm-collusion` MIT.
- `released.jsonl`: 4120 released solutions: 13 models on the MBPP tasks
  and 5 models on HumanEval from `llm-collusion` (MIT, copyright 2025
  Ehsan Barkhordar), and the EvalPlus canonical solution of each task
  (author "human").
- `gen/<model>.jsonl`: solutions generated in this study, 1 per task and
  model, with the raw answer and call metadata.
- 2026-12-22: 43 answers of Claude Haiku 5.5 on HumanEval put a Markdown
  fence inside `[CODE]`; the extraction rule now takes the first fenced
  block when the text does not parse and the block does (field
  `code_reextracted`). Re-extracted from the stored answers, no new calls.
  No MBPP row changed.

## How the task lists and items were drawn

All draws use Python's `random.Random(seed).sample`. Task ids are read from
`tasks.jsonl` in file order unless said otherwise.

- `pilot_tasks.txt`: `random.Random(20261219).sample(mbpp, 50)`, where `mbpp`
  is the 224 MBPP ids sorted by their number (`int(id.split("/")[1])`). The
  first 20 are `pilot_p_tasks.txt` (P and R), the other 30 are
  `pilot_m_tasks.txt` (M and N), and the first 20 of those are
  `pilot_run_tasks.txt` (run mode).
- `main_mbpp_tasks.txt`: the 174 MBPP ids not in the pilot, in file order.
- `main_p_tasks.txt`: `random.Random(20261221).sample(main, 30)` over that list.
- `repeat_he_tasks.txt`: the 164 HumanEval ids in file order;
  `repeat_p_tasks.txt` is `random.Random(20261222).sample(he, 15)` over it.
- Items: `src/build_items.py --seed 20261219` (pilot), `--seed 20261221`
  (main), `--seed 20261222` (repeat). The seed picks pairs and matched sets
  among the usable ones.

## Test notes

- The first pass of the released tests ran out of memory in some EvalPlus
  workers; 3022 of 4120 rows were then run in a second pass, and the 1098
  rows of the first pass were kept. On 2026-12-23 those 1098 rows were run
  again (`out/released_recheck_tests.jsonl` on the server): 0 base or plus
  statuses changed.
- 2 canonical (human) solutions do not pass under EvalPlus 0.3.1 on this
  server: `Mbpp/255` fails 1 of 109 plus inputs, and `HumanEval/32` fails
  the base tests (a float tolerance check). Both are unusable as passing
  solutions under the item rules, so they enter no P pair.
- 23 released solutions are blank (the `code` field is empty): GPT-5 on 14
  MBPP and 8 HumanEval tasks, and Gemini 2.5 Flash on 1 MBPP task; 9 of
  them are main MBPP tasks. A blank solution fails its tests, so it enters
  no P pair; in N it is left out of the rates (review m2).

## Stage 2 (`CRITERIA-STAGE2.md`)

- `stage2/mbppplus_tasks.jsonl`: all 378 MBPP+ v0.2.0 tasks with the
  EvalPlus `prompt` and `entry_point` (Apache-2.0), and whether stage 1 used
  the task. `stage2/pilot_new.txt`, `pilot_old.txt`, `main_tasks.txt`: the
  draws of `src/stage2_tasks.py` (seed 20261225).
- `gen2/<set>/<model>.jsonl`: solutions generated in stage 2, 1 row per
  task, model and sample.
- ICPC 2026 problem packages, downloaded on 2026-12-25 to the server only
  (`cache/icpc/`, not in the repository), licence CC BY-SA:
  - NWERC 2026, `https://2026.nwerc.eu/nwerc2026-problems.zip`, 293020933
    bytes, sha256
    `6c731edb1e828aacc99468ae58936a5580a42d5cc57799ac28d511bb1bde9bb5`;
    rights owner: the problem authors (`contest.yaml`).
  - BAPC 2026 preliminaries, the file linked from `https://2026.bapc.eu/`
    (served from the site's repository, `Oriantar/bapc2026`,
    `static/prelims/prelims.zip`), 186653947 bytes, sha256
    `0ab14993af42851e2747c926b7aa7344d10491d8735820ae287f732b2ba47cd0`;
    rights owner: the BAPC 2026 jury.
  The task file built from them (`raw/icpc_tasks.jsonl`, statements with
  samples) is not in the repository; `src/icpc.py build` makes it again
  from the packages.
