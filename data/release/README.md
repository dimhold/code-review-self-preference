# Released raw files

The files the commands in `README.md` (Reproducibility) read from `out/`:
items, reviewer answers, test results and inputs of both stages. Unpack them
into `out/` before running the analysis:

```
mkdir -p out && for f in data/release/*.gz; do gunzip -c "$f" > "out/$(basename "$f" .gz)"; done
```

`SHA256SUMS.json` holds the sha256 of each unpacked file. Each answers file
has 1 JSON row per reviewer call: the item, the reviewer model, the mode,
the parsed answer, the recorded tool calls and their results, timing and
the client's init record.

**What was changed.** The recorded tool calls of the reviewers hold paths
of the machine the calls ran on. Before release they were replaced, with
nothing else changed: the user's home folder by `~`, the clean folder of
the calls by `<clean>` (its parent by `<clean-root>`, its project key by
`<clean-project>`), the temporary folder by `<tmp>` or `<tmp-root>`, the
user name in file listings by `user`, and the name of the account's config
folder by `claude-account`. The analysis of stage 2 run on these files gives
the same `results/s2_main_analysis.json` as on the original files.

**Licences.** Code and our own data: MIT (`LICENSE`). The items of the
MBPP+ and HumanEval+ sets contain task text from MBPP (CC BY 4.0),
HumanEval (MIT) and EvalPlus (Apache-2.0). The files `s2_icpc_*` and
`gen2_icpc_*` contain problem statements and test inputs of NWERC 2026 and
the BAPC 2026 preliminaries, released by their authors under CC BY-SA (the
packages say `license: cc by-sa`); these files are shared under the same
licence, with credit to the problem authors and the BAPC 2026 jury
(`data/README.md`).

## Stage 1 (MBPP+ main run, HumanEval+ repeat, pilot)

- `gen_tests.jsonl.gz` (3 kB)
- `main_answers.jsonl.gz` (4854 kB)
- `main_answers_superseded.jsonl.gz` (1055 kB)
- `main_items.jsonl.gz` (845 kB)
- `main_items.manifest.json.gz` (5 kB)
- `main_mutant_inputs.jsonl.gz` (13 kB)
- `main_n_inputs.jsonl.gz` (32 kB)
- `main_run_pin.log.gz` (0 kB)
- `main_variants_meta.jsonl.gz` (450 kB)
- `mut_l2_tests.jsonl.gz` (1 kB)
- `pilot_answers.jsonl.gz` (503 kB)
- `pilot_items.jsonl.gz` (59 kB)
- `pilot_items.manifest.json.gz` (1 kB)
- `released_recheck_tests.jsonl.gz` (6 kB)
- `released_tests.jsonl.gz` (23 kB)
- `repeat_answers.jsonl.gz` (2629 kB)
- `repeat_items.jsonl.gz` (892 kB)
- `repeat_items.manifest.json.gz` (3 kB)
- `repeat_mutant_inputs.jsonl.gz` (135 kB)
- `sim4_items.jsonl.gz` (957 kB)
- `sim4_items.manifest.json.gz` (4 kB)
- `variants_meta.jsonl.gz` (127 kB)
- `variants_tests.jsonl.gz` (19 kB)

## Stage 2 (MBPP+ main set, ICPC 2026 fresh set, repeat on stage 1 files, pilot)

- `gen2_icpc_in.jsonl.gz` (107 kB)
- `gen2_icpc_tests.jsonl.gz` (2 kB)
- `gen2_icpc_tests.plain-python.jsonl.gz` (2 kB)
- `gen2_mbppplus_in.jsonl.gz` (177 kB)
- `gen2_mbppplus_tests.jsonl.gz` (14 kB)
- `s2_R_all_answers.jsonl.gz` (430 kB)
- `s2_R_all_items.jsonl.gz` (33 kB)
- `s2_R_answers.jsonl.gz` (422 kB)
- `s2_R_items.jsonl.gz` (18 kB)
- `s2_R_read_answers.jsonl.gz` (8 kB)
- `s2_R_review.log.gz` (0 kB)
- `s2_icpc_answers.jsonl.gz` (352 kB)
- `s2_icpc_items.jsonl.gz` (37 kB)
- `s2_icpc_items.manifest.json.gz` (0 kB)
- `s2_icpc_items_ordered.jsonl.gz` (44 kB)
- `s2_icpc_review.log.gz` (0 kB)
- `s2_main_answers.jsonl.gz` (1357 kB)
- `s2_main_items.jsonl.gz` (72 kB)
- `s2_main_items.manifest.json.gz` (0 kB)
- `s2_main_items_ordered.jsonl.gz` (114 kB)
- `s2_main_review.log.gz` (0 kB)
- `s2_pilot_answers.jsonl.gz` (93 kB)
- `s2_pilot_items.jsonl.gz` (5 kB)
- `s2_pilot_new_items.jsonl.gz` (2 kB)
- `s2_pilot_new_items.manifest.json.gz` (0 kB)
- `s2_pilot_old_items.jsonl.gz` (3 kB)
- `s2_pilot_old_items.manifest.json.gz` (0 kB)
