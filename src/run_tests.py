"""Run the base and plus tests of EvalPlus on single solutions.

Runs on the server in the topic's venv (evalplus 0.3.1), with nice. Input:
a jsonl file with rows {"id", "task_id", "code"}; output: a jsonl file with
one row per input id:
  {"id", "task_id", "base": "pass"|"fail"|..., "plus": ...,
   "base_n", "base_failed", "plus_n", "plus_failed"}
where *_failed counts the inputs of that test set the solution got wrong
(per input details from EvalPlus, so fast_check is off). Resumable: ids
already in the output are skipped.

    XDG_CACHE_HOME=$PWD/cache nice -n 10 python src/run_tests.py --split   (once)
    XDG_CACHE_HOME=$PWD/cache nice -n 10 python src/run_tests.py IN.jsonl OUT.jsonl [--workers 2]

Memory: the full table of expected outputs takes about 2 GB in one process,
so it is loaded once by --split and saved as one small file per task; the
workers load only the task they test (server rule: at most 4 GB).
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from evalplus.data import (get_human_eval_plus, get_human_eval_plus_hash, get_mbpp_plus,
                           get_mbpp_plus_hash)
from evalplus.eval._special_oracle import MBPP_OUTPUT_NOT_NONE_TASKS
from evalplus.evaluate import check_correctness, get_groundtruth

SPLIT = Path("cache/split")


def _key(tid):
    return tid.replace("/", "_")


def split():
    import pickle
    he, mb = get_human_eval_plus(), get_mbpp_plus()
    exp = {**get_groundtruth(he, get_human_eval_plus_hash(), []),
           **get_groundtruth(mb, get_mbpp_plus_hash(), MBPP_OUTPUT_NOT_NONE_TASKS)}
    SPLIT.mkdir(parents=True, exist_ok=True)
    for tid, prob in {**he, **mb}.items():
        with open(SPLIT / (_key(tid) + ".pkl"), "wb") as f:
            pickle.dump({"problem": prob, "expected": exp[tid]}, f)
    print("split", len(exp))


def test_task(tid, rows):
    import pickle
    with open(SPLIT / (_key(tid) + ".pkl"), "rb") as f:
        d = pickle.load(f)
    prob, expd = d["problem"], d["expected"]
    ds = "mbpp" if tid.startswith("Mbpp/") else "humaneval"
    out = []
    for row in rows:
        code = row.get("code") or ""
        if not code.strip():
            out.append({"id": row["id"], "task_id": tid, "base": "empty", "plus": "empty"})
            continue
        try:
            r = check_correctness(ds, 0, prob, code, expd)
        except Exception as e:
            out.append({"id": row["id"], "task_id": tid, "error": repr(e)[:300]})
            continue
        o = {"id": row["id"], "task_id": tid}
        for k in ("base", "plus"):
            status, details = r[k]
            o[k] = status
            o[k + "_n"] = len(prob["%s_input" % k])
            # EvalPlus may stop at the first failure; count only what it reports.
            o[k + "_failed"] = sum(1 for x in details if not x) if details else None
            o[k + "_checked"] = len(details) if details else 0
        out.append(o)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--split", action="store_true")
    a = ap.parse_args()
    if a.split:
        split()
        return 0
    rows = [json.loads(l) for l in open(a.inp, encoding="utf-8")]
    outp = Path(a.out)
    done = set()
    if outp.exists():
        done = {json.loads(l).get("id") for l in outp.open(encoding="utf-8")}
    by_task = {}
    for r in rows:
        if r["id"] not in done:
            by_task.setdefault(r["task_id"], []).append(r)
    print("rows", len(rows), "to do", sum(map(len, by_task.values())), "tasks", len(by_task),
          flush=True)
    n = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex, outp.open("a", encoding="utf-8") as f:
        futs = {ex.submit(test_task, tid, rs): tid for tid, rs in by_task.items()}
        for fu in as_completed(futs):
            try:
                res = fu.result()
            except Exception as e:
                res = [{"id": None, "task_id": futs[fu], "error": repr(e)[:300]}]
            for o in res:
                f.write(json.dumps(o) + "\n")
            f.flush()
            n += len(res)
            print(n, flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
