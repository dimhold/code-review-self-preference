"""Make the variants to be tested for a set of tasks: levels L1 and L2 of
every solution, and every single change mutant of every L0 solution that
passes all tests.

Runs on the server after the L0 tests (released and generated solutions).
Input: data/tasks.jsonl, data/released.jsonl, data/gen/*.jsonl, the L0 test
results (jsonl files given with --tests), a task list (--tasks file, one id
per line) and the authors to use (--authors). Output: out/variants_in.jsonl
for src/run_tests.py, and out/variants_meta.jsonl with what each id is.

Ids: "sol:<author>:<task>:L0" for a solution as is (tested before as
"rel:<author>:<task>" or "gen:<author>:<task>"), ":L1", ":L2" for its
levels, "mut:<author>:<task>:<label>:<k>:L0" for a mutant.
"""
import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mutate  # noqa: E402
import normalize  # noqa: E402

TOPIC = HERE.parent


def load_solutions(authors, tasks):
    sols = {}
    for l in open(TOPIC / "data" / "released.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["author"] in authors and r["task_id"] in tasks:
            sols[(r["author"], r["task_id"])] = ("rel:%s:%s" % (r["author"], r["task_id"]), r["code"])
    for f in (TOPIC / "data" / "gen").glob("*.jsonl"):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if r.get("ok") and r["author"] in authors and r["task_id"] in tasks:
                sols[(r["author"], r["task_id"])] = ("gen:%s:%s" % (r["author"], r["task_id"]), r["code"])
    return sols


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", required=True)
    ap.add_argument("--authors", required=True)
    ap.add_argument("--tests", nargs="+", required=True)
    a = ap.parse_args()
    tasks = {l.strip() for l in open(a.tasks, encoding="utf-8") if l.strip()}
    authors = set(a.authors.split(","))
    tests = {}
    for f in a.tests:
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if r.get("id"):
                tests[r["id"]] = r
    sols = load_solutions(authors, tasks)
    out_in = open(TOPIC / "out" / "variants_in.jsonl", "w", encoding="utf-8")
    out_meta = open(TOPIC / "out" / "variants_meta.jsonl", "w", encoding="utf-8")
    n_sol = n_mut = n_lvl = n_err = 0
    for (author, tid), (src_id, code) in sorted(sols.items()):
        t = tests.get(src_id)
        if t is None:
            print("no L0 test for", src_id)
            continue
        passing = t.get("base") == "pass" and t.get("plus") == "pass"
        base = "sol:%s:%s" % (author, tid)
        try:
            l0 = normalize.level0(code)
        except Exception:
            l0 = None
        out_meta.write(json.dumps({"id": base + ":L0", "kind": "sol", "author": author, "task_id": tid,
                                   "level": "L0", "src": src_id, "passing_l0": passing,
                                   "code": l0}) + "\n")
        n_sol += 1
        for lv in ("L1", "L2"):
            try:
                c = normalize.LEVELS[lv](code)
            except Exception as e:
                n_err += 1
                out_meta.write(json.dumps({"id": "%s:%s" % (base, lv), "kind": "sol", "author": author,
                                           "task_id": tid, "level": lv, "error": repr(e)[:200]}) + "\n")
                continue
            vid = "%s:%s" % (base, lv)
            out_in.write(json.dumps({"id": vid, "task_id": tid, "code": c}) + "\n")
            out_meta.write(json.dumps({"id": vid, "kind": "sol", "author": author, "task_id": tid,
                                       "level": lv, "passing_l0": passing, "code": c}) + "\n")
            n_lvl += 1
        if passing and l0:
            try:
                muts = mutate.all_mutants(l0)
            except Exception:
                muts = []
            for m in muts:
                vid = "mut:%s:%s:%s:%d:L0" % (author, tid, m["label"], m["k"])
                out_in.write(json.dumps({"id": vid, "task_id": tid, "code": m["code"]}) + "\n")
                meta = {k: m[k] for k in ("label", "k", "line", "stmt_lines", "n_lines", "rel_pos")}
                meta.update(id=vid, kind="mut", author=author, task_id=tid, level="L0", code=m["code"])
                out_meta.write(json.dumps(meta) + "\n")
                n_mut += 1
    print("solutions", n_sol, "levels", n_lvl, "level errors", n_err, "mutants", n_mut)
    return 0


if __name__ == "__main__":
    sys.exit(main())
