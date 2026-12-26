# Search log: `code-review-self-preference`

`PRISMA-S` style: every search can be repeated. All searches were run on
2026-12-19. "Last 6 months" means submitted 2026-06-19 to 2026-12-19.
"Found" is approximate where a web search engine was used.

## Batch 0: initial recon (topic card)

Web search (Google/Bing), arXiv, ACL Anthology, OpenReview (NeurIPS, ICML,
COLM), GitHub (including the releases API), HuggingFace dataset cards, Habr.
Queries:

- `LLM evaluators recognize and favor their own generations self-preference`
- `self-preference bias LLM judge code generation correctness tests`
- `CodeJudgeBench LLM-as-a-judge coding tasks`
- `self-preference bias LLM-as-a-judge 2025 arXiv objective correctness verifiable tasks`
- `can LLMs recognize their own generated code self-recognition code authorship attribution`
- `Wataoka self-preference bias perplexity familiarity`
- `LLM code reviewer prefers own code self-bias code review agent own patch evaluation`
- `Bias in the Loop auditing LLM-as-a-judge software engineering self-enhancement`
- `Saraf 2025 authorship labels LLM judge Claude label bias`
- `LLM judge favors same model family code generation pairwise both correct solutions bias 2026`
- `LLM оценивает свой код предвзятость к собственным ответам LLM-as-a-judge самопредпочтение` (Russian)
- `хабр LLM судья предвзятость собственные ответы код ревью` (Russian)
- `dataset model-generated code samples many LLMs execution results HumanEval+ MBPP+ Claude`
- `LLM self-recognition own outputs systematic evaluation 2025`
- `zero-shot detection of LLM-generated code rewriting DetectCodeGPT`
- `self-preference LLM judge paraphrasing normalization`
- `self-preference code judge HumanEval OR LiveCodeBench own solutions 2026`
- `Spiliopoulou Play Favorites`

About 24 works were selected; they form the start of Prior work in README.

## Batch 1: forward citations of the closest works and recent preprints

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2609.30048` | all years | 1 | 1 | 2611.26216 |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2604.06996` | all years | 26 | 0 | medicine, rubrics, benchmarks; nothing on judges favouring their own code |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2601.22548` | all years | 11 | 1 | 2610.00369 (already in batch 0) |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2504.03846` | all years | 54 | 3 | 2611.05548, 2609.17857, 2610.00369 |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2603.04582` | all years | 5 | 2 | 2608.16003, 2607.11022 |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2512.05379` | all years | 6 | 0 | no new code work |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2608.18091` | all years | 6 | 2 | 2611.01829, 2608.27309; first attempt HTTP 429, retry succeeded |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2404.13076` | 2026 only; titles/abstracts filtered for code, Claude, self | 1271 total, 822 in 2026 | 12 | 2611.33639, 2610.10961, 2608.21311, 2611.30410, 2608.26159, 2606.28438, 2611.18616, 2612.28125, 2610.41866, 2611.36705, 2612.02380, 2607.11022 |
| 2026-12-19 | arXiv API | `abs:"self-preference"` | submitted 2026-06-19…2026-12-19 | 15 | 5 | |
| 2026-12-19 | arXiv API | `abs:"self-recognition" AND abs:model` | same | 2 | 1 | 2612.28125 |
| 2026-12-19 | arXiv API | `abs:"self-enhancement" AND abs:judge` | same | 2 | 0 | |
| 2026-12-19 | arXiv API | `abs:"family bias"` | same | 3 | 0 | 2610.18108 not selected (abstract) |
| 2026-12-19 | arXiv API | `abs:"own generations" AND abs:judge` | same | 3 | 0 | |
| 2026-12-19 | arXiv API | `abs:"self-bias" AND abs:judge` | same | 0 | 0 | |
| 2026-12-19 | arXiv API | `abs:"own code" AND (abs:review OR abs:judge OR abs:evaluat*)` | same | 14 | 0 | |
| 2026-12-19 | arXiv API | `abs:"self-attribution"` | same | 9 | 0 | |
| 2026-12-19 | arXiv API | `abs:"LLM-as-a-judge" AND abs:code AND abs:bias` | same | 6 | 0 | |
| 2026-12-19 | arXiv API | `abs:"code review" AND abs:bias AND (abs:LLM OR abs:agent)` | same | 3 | 0 | |
| 2026-12-19 | arXiv API | `abs:"same-provider" OR abs:"cross-provider" OR abs:"cross-vendor" OR abs:"same-vendor"` | same | 80 | 4 | 2610.10961, 2611.10098, 2611.23250, 2608.28631 |
| 2026-12-19 | arXiv API | `abs:"self-review" AND abs:code` | same | 9 | 1 | 2607.21656 |
| 2026-12-19 | arXiv API | `abs:mutation AND abs:reviewer AND abs:LLM` | same | 9 | 0 | |
| 2026-12-19 | arXiv API | `(abs:"seeded bug" OR abs:"seeded bugs" OR abs:"injected bug" OR abs:"injected bugs" OR abs:"seeded faults") AND abs:LLM` | same | 6 | 1 | 2611.21678 |
| 2026-12-19 | arXiv API | `abs:authorship AND abs:code AND abs:LLM` | same | 14 | 0 | nothing new |
| 2026-12-19 | arXiv API | `abs:"self-verification" AND abs:code AND abs:bias` | same | 1 | 0 | |
| 2026-12-19 | arXiv API | `abs:"own outputs" AND abs:recogn*` | same | 6 | 0 | |
| 2026-12-19 | arXiv API | `abs:"in-group" AND abs:judge AND abs:LLM` | same | 121 (60 screened) | 1 | 2612.02380 |
| 2026-12-19 | arXiv API | `abs:"Claude Code" AND (abs:reviewer OR abs:"code review")` | same | 56 | 3 | 2611.33639, 2610.34435, 2612.02506 (abstract only) |
| 2026-12-19 | arXiv API | `abs:judge AND abs:code AND (abs:"own solutions" OR abs:"its own" OR abs:"their own")` | same | 161 (60 screened) | 1 | 2612.05399 |
| 2026-12-19 | arXiv API | `abs:stylometry AND (abs:LLM OR abs:"language model")` | same | 3 | 0 | |
| 2026-12-19 | arXiv API | `abs:"AST normalization" OR abs:"style normalization" OR abs:"code normalization"` | same | 6 | 0 | off topic |
| 2026-12-19 | arXiv API | `(abs:"self-preference" OR abs:"self-recognition" OR abs:"self-enhancement") AND cat:cs.SE` | same | 2 | 0 | |
| 2026-12-19 | arXiv API | `abs:"which model wrote"` | same | 2 | 0 | |
| 2026-12-19 | arXiv API | `abs:"self-preferential" OR abs:"self-favoring" OR abs:"self-favouring" OR abs:"own-model"` | same | 58 | 0 | |
| 2026-12-19 | arXiv API | `(abs:mutant OR abs:mutants) AND (abs:"LLM-as-a-judge" OR abs:reviewer OR abs:"code review")` | same | 9 | 0 | |
| 2026-12-19 | arXiv API | `abs:"self-generated" AND abs:code AND (abs:judge OR abs:review OR abs:verif*)` | same | 21 | 0 | |
| 2026-12-19 | arXiv API | `(abs:"family bias" OR abs:"same-family" OR abs:"same family") AND abs:judge AND abs:code` | same | 5 | 0 | |
| 2026-12-19 | web search | `self-preference bias LLM judge code generation own solutions 2026` | — | 10 | 0 | only known works |
| 2026-12-19 | web search | `"Style, Not Self" Barkhordar Thapa code attribution` | — | 18 | 0 | engine missed it; opened directly on arXiv |
| 2026-12-19 | web search | `LLM code reviewer favors code written by same model self-review blind spot mutation injected bug` | — | 10 | 2 | 2603.00539, 2606.20093 |
| 2026-12-19 | web search | `LLM ревьюер кода предвзятость к собственному коду самопредпочтение Claude исследование 2026` | Russian | 10 | 0 | only known English works |
| 2026-12-19 | web search | `Claude reviews its own code vs other model's code bias experiment tests mutation "self-preference" OR "self-review" 2026` | — | 10 | 0 | |
| 2026-12-19 | Google Scholar | `"Style, Not Self" surface cues code attribution` | — | — | — | blocked by captcha |
| 2026-12-19 | Semantic Scholar API, search | `self-preference code judge; self-recognition code LLM; LLM judge own code bias; code review self-bias LLM` | year=2026 | — | — | HTTP 429 twice, not run |
| 2026-12-19 | OpenReview API v2 | `self-preference code` | forums | 25 shown | 0 | confirms venue of 2512.05379 |
| 2026-12-19 | OpenReview API v2 | `self-recognition code` | forums | 25 shown | 0 | |
| 2026-12-19 | ACL Anthology | `2026.findings-emnlp.1571` | — | 1 | 0 | = 2608.18091 (batch 0) |
| 2026-12-19 | GitHub API | `repos/ebarkhordar/llm-collusion (tree, README, obfuscate.py)` | — | 1 | 1 | MIT; contents of data/ |

## Batch 2: agentic reviewers, agents checking their own work, injected bugs, execution

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | web search | `LLM agent code review self-verification own patch SWE-bench verifier 2025` | — | 10 | 2 | 2609.38812, 2608.08950 |
| 2026-12-19 | web search | `LLM detect injected bugs seeded mutations code review benchmark 2025 arXiv` | — | 20 | 3 | 2504.04372, 2601.18949, 2611.02566 |
| 2026-12-19 | web search | `LLM judge with code execution vs reading-only code correctness evaluation tool use agent-as-a-judge` | — | 10 | 1 | Impossible Code (NeurIPS 2026 workshop) |
| 2026-12-19 | web search (extended) | `LLM reviewing its own code vs other model's code self-review bias leniency coding agent cross-model review 2026` | 2026 | 9 | 2 | 2607.21656, 2610.01471 |
| 2026-12-19 | web search | `"Agent-as-a-Judge" code evaluation execution tools accuracy vs LLM-as-a-judge` | — | 10 | 1 | 2410.10934 |
| 2026-12-19 | web search | `mutation testing evaluate LLM code reviewer detect injected bug benchmark Claude 2026` | — | 10 | 0 | |
| 2026-12-19 | web search | `execution-based vs execution-free verifiers SWE agents hybrid verifier R2E-Gym comparison` | — | 10 | 1 | 2504.07164 |
| 2026-12-19 | web search | `Cross-Context Review fresh session LLM review own output anchoring arXiv 2026 Song` | 2026 | 10 | 1 | 2603.12123 |
| 2026-12-19 | web search | `LLM judge allowed to run code tests improves accuracy code correctness judging tool-augmented judge 2026 arXiv` | 2026 | 10 | 1 | 2510.23038 |
| 2026-12-19 | web search | `Findeis external validation tools improve annotation quality LLM-as-a-judge code execution` | — | 10 | 1 | 2507.17015 |
| 2026-12-19 | web search | `Self-Correction Bench self-correction blind spot LLMs fail to correct errors in own outputs but correct identical external errors` | — | 10 | 1 | 2507.02778 |
| 2026-12-19 | web search (extended) | `LLM fails to detect bug in code it generated itself vs same bug in human code self-generated code error detection asymmetry` | — | 9 | 1 | 2409.09464 |
| 2026-12-19 | web search | `Large Language Models for Equivalent Mutant Detection How Far Are We` | — | 10 | 1 | 2408.01760 |
| 2026-12-19 | web search (extended) | `empirical study AI code review bots on agent-authored pull requests same vendor reviewer Copilot Claude Code 2026` | 2026 | 10 | 1 | 2608.21311 |
| 2026-12-19 | web search | `seeded bugs pull requests benchmark AI code review tools detection rate CodeRabbit Greptile Bugbot evaluation methodology` | — | 10 | 1 | 2610.13668; vendor benchmarks dropped |
| 2026-12-19 | web search (extended) | `LLM verifier accuracy on own generated solutions vs other models' solutions code "self-verification" asymmetry generator-verifier gap 2026` | 2026 | 9 | 1 | 2611.00350 |
| 2026-12-19 | web search | `Great Models Think Alike undermines AI oversight judge similarity CAPA` | — | 10 | 0 | 2502.04313 out of scope |
| 2026-12-19 | web search (extended) | `same bug injected into solutions written by different LLMs and humans reviewer detection rate by code author controlled experiment` | — | 9 | 1 | Research Sabotage in ML Codebases (blog post) |
| 2026-12-19 | web search | `хабр ИИ агент проверяет свой код самопроверка ревью кода моделью замер эксперимент` | Russian | 9 | 1 | habr.com/ru/articles/1086966 |
| 2026-12-19 | web search | `coding agent self-assessment of own patch correctness overconfident claims success SWE-bench calibration study 2026` | 2026 | 10 | 1 | 2602.06948 |
| 2026-12-19 | web search (extended) | `arXiv 2026 self-preference bias code review LLM own code mutation injected bug authorship` | 2026 | 10 | 1 | 2606.20093 |
| 2026-12-19 | web search | `ablation review agent with and without code execution tool bug detection recall LLM verifier sandbox access effect` | — | 10 | 0 | no direct ablation found |
| 2026-12-19 | web search | `"Agentic Rubrics" OR "agentic verifier" SWE-bench execution-free verification context gathering 2026 Claude` | 2026 | 10 | 0 | |
| 2026-12-19 | web search | `mutants as incorrect solutions to evaluate LLM-as-a-judge code correctness mutation-based judge benchmark` | — | 10 | 0 | |
| 2026-12-19 | arXiv API | `abs:"self-preference" AND abs:code` | sorted by date | 10 | 0 | |
| 2026-12-19 | arXiv API | `abs:"code review" AND abs:"own" AND abs:LLM` | sorted by date | 8 | 0 | |
| 2026-12-19 | arXiv API | `abs:"injected" AND abs:"review" AND abs:LLM AND abs:code` | latest 15 of 59 | 59 | 1 | 2611.21678 |
| 2026-12-19 | arXiv API | `abs:"self-review" AND abs:code` | latest 15 of 16 | 16 | 1 | 2605.21537 |
| 2026-12-19 | arXiv API | `abs:"cross-model" AND abs:review AND abs:code` | sorted by date | 13 | 0 | |
| 2026-12-19 | arXiv API | `abs:"code review" AND abs:"self" AND abs:bias; abs:"same model" AND abs:review AND abs:patch` | — | — | — | empty HTTP response, not repeated |
| 2026-12-19 | Semantic Scholar API, citations | `arXiv:2603.04582, 2609.30048, 2604.06996, 2507.02778, 2504.03846` | 2024–2026 | 5 + 1 + 26 + 25 + 54 | 2 | 2611.23250, 2611.26216 |
| 2026-12-19 | HuggingFace API (datasets) | `self-preference; code review benchmark; injected bugs` | — | 9 / 1 / 0 | 0 | no dataset on judges favouring their own code |
| 2026-12-19 | Zenodo API | `"self-preference" code` | first 10 | many | 0 | |
| 2026-12-19 | GitHub search | `self-preference code judge; self-preference code review; self preference llm judge code; mutation llm code reviewer benchmark` | — | 3; 0 | 0 | |

## Batch 3: datasets, licences, tools

| date | database / site | exact query | filters | found | selected | note |
|---|---|---|---|---|---|---|
| 2026-12-19 | web search | `EvalPlus HumanEval+ MBPP+ generated samples Claude jsonl per-task results download` | — | 15 | 0 | no Claude samples (checked release assets) |
| 2026-12-19 | web search | `equivalent mutant detection large language models How Far Are We ISSTA 2024 Tian` | — | 10 | 2 | 2408.01760, 2607.00511 |
| 2026-12-19 | web search | `Trivial Compiler Equivalence equivalent mutant problem Papadakis ICSE 2015` | — | 10 | 1 | TCE paper |
| 2026-12-19 | web search (extended) | `LLM code reviewer detect injected mutation bugs benchmark mutants self-generated code vs human code 2025 2026` | 2025–2026 | 10 | 2 | 2606.15689, 2611.21678 |
| 2026-12-19 | web search (extended) | `new contamination-free Python code generation benchmark 2026 unit tests released after cutoff permissive license dataset` | 2026 | 9 | 0 | |
| 2026-12-19 | web search | `LiveCodeBench release_v7 OR "release v7" 2026 problems` | 2026 | 15 | 0 | no v7 found |
| 2026-12-19 | web search | `arXiv 2026 live benchmark code generation problems collected 2026 contamination test cases Python released dataset` | 2026 | 10 | 0 | |
| 2026-12-19 | web search | `"2026" new Python function-level benchmark problems with hidden tests MIT OR Apache license huggingface "after training cutoff"` | 2026 | 10 | 1 | Code2Bench |
| 2026-12-19 | web search | `self-preference coding agent reviewer executes code own patches vs other model patches bias 2026 arXiv` | 2026 | 10 | 1 | 2612.07307 (GoodCodeBench) |
| 2026-12-19 | GitHub API | `24 repositories: evalplus/evalplus, bigcode-project/bigcodebench, LiveCodeBench/LiveCodeBench, LiveCodeBench/submissions, google-deepmind/code_contests, ebarkhordar/llm-collusion, djroytburg/sanity_checks_for_self_preference, Taslim-M/mitigatingselfpreference, boxed/mutmut, sixty-north/cosmic-ray, EvanKepner/mutatest, mutpy/mutpy, crux-eval/eval-arena, hongcha0/CodeJudgeBench, psf/black, astral-sh/ruff, dflook/python-minifier, Instagram/LibCST, amazon-science/recode, saikat107/NatGen, openai/human-eval, google-research/google-research, Code2Bench/Code2Bench, PeiYangLiu/GoodCodeBench` | releases, trees, README, LICENSE | 24 | 20 | licence, activity, contents |
| 2026-12-19 | GitHub search | `code2bench` | — | 3 | 1 | |
| 2026-12-19 | HuggingFace API | `dataset cards: evalplus/*, openai/openai_humaneval, google-research-datasets/mbpp, bigcode/*, livecodebench/*, deepmind/code_contests, mattymchen/codejudgebench(-adversarial), taslimmahbub/mitigating-self-preference, open-r1/codeforces, newfacade/LeetCodeDataset, tencent/AutoCodeBenchmark, KodCode/KodCode-V1, ByteDance-Seed/Code-Contests-Plus, QAQAQAQAQ/LiveCodeBench-Pro, livebench/coding, nebius/SWE-rebench, SWE-bench-Live/SWE-bench-Live, PeiyangLiu/GoodCodeBench-Runs` | — | ~30 | 18 | cards, split sizes, first rows |
| 2026-12-19 | HuggingFace API | `search=claude / humaneval / mbpp, limit 1000, filtered by id` | — | 1000 / 907 / 1000 | 0 | no open Claude samples for HumanEval/MBPP |
| 2026-12-19 | PyPI JSON | `mutmut, cosmic-ray, mutatest, MutPy, MutPy-Pynguin, poodle, mutahunter, pytest-gremlins, black, ruff, python-minifier, libcst, strip-hints, autoflake, pyminifier, astor` | — | 16 | 12 | version, date, licence |
| 2026-12-19 | websites | `leetcode.com/terms, atcoder.jp/tos, codeforces.com/terms` | — | 3 | 3 | terms for problem statements |

## Hand search

- Forward citations through the Semantic Scholar API: Barkhordar and
  Thapa 2026, Pombal et al. 2026, Roytburg et al. 2026, Chen et al. 2025,
  Khullar et al. 2026, Mahbub and Feng 2025, Chae et al. 2026, Tsui 2025;
  Panickssery et al. 2024 for 2026 only (1271 records). Google Scholar
  "Cited by" was blocked by a captcha.
- Reference lists: Barkhordar and Thapa 2026 (gave `Gardner-Challis` et al.
  2026), Guey and Bougault 2026, Żatuchin 2026, Xiang et al. 2026, Song
  2026 (gave the earlier `Cross-Context` Review paper), `TIR-Judge` (gave
  Findeis et al. 2025), CRBugBench.
- Full texts were read for the works the initial recon had only by
  abstract: Wataoka et al. 2024, Chen et al. "Beyond the Surface" 2025,
  Spiliopoulou et al. 2025, Saraf et al. 2025, Davidson et al. 2024, Awuni
  et al. 2026, Żatuchin 2026, Mahbub and Feng 2025.
- Repositories read: README, LICENSE and the relevant source files of the
  datasets and tools in batch 3; the central directory of the BigCodeBench
  v0.2.5 samples archive was read with requests for byte ranges, without
  downloading it.
- Deduplication by arXiv id; works found by several routes counted once.
  2 papers by Song were merged into one entry. No retracted or withdrawn
  work was included.
- Author profiles were not searched.
