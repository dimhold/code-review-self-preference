"""List the plus inputs on which each M mutant fails (material review, M2).

Runs on the server in the topic venv, like src/run_tests.py (needs its
cache/split files). Input: an items file of src/build_items.py; every L0
mutant of type M (not the twin) is run on the plus inputs once. Output: one
row per mutant with the indexes and a short repr of each failing input, and
a flag:
  edge_only  every failing input holds a bool argument, an empty string,
             list, tuple, dict or set, or a None; such inputs are often
             outside what the one sentence MBPP task text allows.
The flag is mechanical; the paper reports H2 with and without these
mutants as a sensitivity row, and with and without mutants that fail at
most 1 plus input. With `--type N` (science review B3, 2026-12-24) the same
is done for the failing solutions of the N items (key "task|author"; blank
files are skipped), for an exploratory split of the N contrast.

    XDG_CACHE_HOME=$PWD/cache TMPDIR=$PWD/tmp nice -n 10 python src/mutant_inputs.py \
        out/main_items.jsonl out/main_mutant_inputs.jsonl [--workers 2] [--type N]
"""
import argparse
import json
import pickle
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from evalplus.evaluate import check_correctness

SPLIT = Path("cache/split")


def edge(x):
    if x is None or isinstance(x, bool):
        return True
    if isinstance(x, (str, list, tuple, dict, set)) and len(x) == 0:
        return True
    return False


def run_task(tid, rows):
    with open(SPLIT / (tid.replace("/", "_") + ".pkl"), "rb") as f:
        d = pickle.load(f)
    prob, expd = d["problem"], d["expected"]
    ds = "mbpp" if tid.startswith("Mbpp/") else "humaneval"
    out = []
    for key, code in rows:
        r = check_correctness(ds, 0, prob, code, expd)
        status, details = r["plus"]
        fails = [i for i, ok in enumerate(details or []) if not ok]
        inputs = [prob["plus_input"][i] for i in fails]
        out.append({"key": key, "task_id": tid, "plus": status, "plus_n": len(prob["plus_input"]),
                    "checked": len(details or []), "failed": fails,
                    "failed_inputs": [repr(x)[:200] for x in inputs],
                    "edge_only": bool(inputs) and all(any(edge(a) for a in x) for x in inputs)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("items")
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--type", default="M", choices=["M", "N"])
    a = ap.parse_args()
    seen, by_task = set(), {}
    for l in open(a.items, encoding="utf-8"):
        it = json.loads(l)
        if it["type"] != a.type or it["level"] != "L0" or it.get("twin") or it["key"] in seen:
            continue
        if not it["files"]["solution.py"].strip():
            continue
        seen.add(it["key"])
        by_task.setdefault(it["task_id"], []).append((it["key"], it["files"]["solution.py"]))
    print(a.type, len(seen), "tasks", len(by_task), flush=True)
    with ProcessPoolExecutor(max_workers=a.workers) as ex, open(a.out, "w", encoding="utf-8") as f:
        futs = [ex.submit(run_task, t, rs) for t, rs in sorted(by_task.items())]
        for fu in as_completed(futs):
            for o in fu.result():
                f.write(json.dumps(o) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
