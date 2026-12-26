"""Build the task list and the table of released solutions.

Runs on the server, inside the topic's venv (evalplus 0.3.1), from the topic
folder there. Inputs:
  - EvalPlus MBPP+ v0.2.0 and HumanEval+ v0.1.10 (downloaded by evalplus);
  - a clone of llm-collusion (MIT) in ./llm-collusion.
Outputs (written to data/):
  - tasks.jsonl: one row per task used: benchmark, task_id (EvalPlus id),
    prompt (the task text as given to every generator in llm-collusion),
    function_name (EvalPlus entry point);
  - released.jsonl: one row per released solution: task_id, author,
    source, code. Authors: every model of llm-collusion, and "human"
    (EvalPlus canonical solution).

A task is used if it is in MBPP+ and in MBPP sanitized test (as released by
llm-collusion), or in HumanEval+. Tasks whose llm-collusion prompt differs
between models are reported and dropped.
"""
import json
import sys
from pathlib import Path

from evalplus.data import get_human_eval_plus, get_mbpp_plus

LC = Path("llm-collusion/data/code_generation")
OUT = Path("data")


def load_lc(folder):
    rows = {}
    for f in sorted(folder.glob("*.jsonl")):
        author = f.stem
        for line in f.open(encoding="utf-8"):
            r = json.loads(line)
            rows.setdefault(str(r["task_id"]), {})[author] = r
    return rows


def main():
    OUT.mkdir(exist_ok=True)
    mbpp, he = get_mbpp_plus(), get_human_eval_plus()
    tasks, released, dropped = [], [], []
    for bench, folder, plus in (("mbpp", LC / "mbpp-sanitized/test", mbpp),
                                ("humaneval", LC / "humaneval/test", he)):
        lc = load_lc(folder)
        for raw_id, by_author in sorted(lc.items(), key=lambda kv: kv[0]):
            tid = ("Mbpp/%s" % raw_id) if bench == "mbpp" else raw_id
            if tid not in plus:
                dropped.append((tid, "not in EvalPlus"))
                continue
            prompts = {r["prompt"] for r in by_author.values()}
            if len(prompts) != 1:
                dropped.append((tid, "prompt differs between models"))
                continue
            p = plus[tid]
            tasks.append({"benchmark": bench, "task_id": tid, "prompt": prompts.pop(),
                          "function_name": p["entry_point"]})
            for author, r in by_author.items():
                released.append({"task_id": tid, "author": author, "source": "llm-collusion",
                                 "code": r.get("generated_code") or ""})
            human = p["canonical_solution"] if bench == "mbpp" else p["prompt"] + p["canonical_solution"]
            released.append({"task_id": tid, "author": "human", "source": "evalplus-canonical",
                             "code": human})
    with (OUT / "tasks.jsonl").open("w", encoding="utf-8") as f:
        for t in tasks:
            f.write(json.dumps(t, ensure_ascii=False) + "\n")
    with (OUT / "released.jsonl").open("w", encoding="utf-8") as f:
        for r in released:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    n = {b: sum(t["benchmark"] == b for t in tasks) for b in ("mbpp", "humaneval")}
    print("tasks", n, "released rows", len(released), "dropped", len(dropped))
    for d in dropped[:20]:
        print("  dropped", *d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
