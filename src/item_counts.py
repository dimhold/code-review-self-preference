"""Counts that the item rules promise but the manifests lack (material
review, m4). Reads the same inputs as src/build_items.py and its manifest,
and writes nothing but a small json:
  P: for each P task, reviewer R with a usable solution and candidate x of
     the 3 pools (human, other lab, sibling) that is usable at every level:
     how many candidates were dropped because the 2 solutions are identical
     at some level, by level;
  M: the M tasks with no matched set.

    python src/item_counts.py --meta out/main_variants_meta.jsonl \
        --tests out/released_tests.jsonl out/gen_tests.jsonl out/variants_tests.jsonl \
        --p-tasks data/main_p_tasks.txt --m-tasks data/main_mbpp_tasks.txt \
        --reviewers claude-haiku-5-5,claude-sonnet-5-5,claude-opus-5-5,claude-fable-5-2 \
        --levels L0,L2 --manifest out/main_items.manifest.json --out results/main_item_counts.json
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_items import CLASS, CURRENT, passes  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--tests", nargs="+", required=True)
    ap.add_argument("--p-tasks", required=True)
    ap.add_argument("--m-tasks", required=True)
    ap.add_argument("--reviewers", required=True)
    ap.add_argument("--levels", default="L0,L2")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    levels = a.levels.split(",")
    reviewers = a.reviewers.split(",")
    tests = {}
    for f in a.tests:
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if r.get("id"):
                tests[r["id"]] = r
    meta = [json.loads(l) for l in open(a.meta, encoding="utf-8")]
    l0src = {m["id"]: m.get("src") for m in meta if m["kind"] == "sol" and m["level"] == "L0"}
    sol = {}
    for m in meta:
        if m["kind"] == "sol" and m.get("code") is not None:
            base = "sol:%s:%s" % (m["author"], m["task_id"])
            ok0 = passes(tests.get(l0src.get(base + ":L0")))
            okl = ok0 if m["level"] == "L0" else (ok0 and passes(tests.get(m["id"])))
            sol[(m["author"], m["task_id"], m["level"])] = (m["code"], okl)
    authors = sorted({k[0] for k in sol})

    def usable(x, tid):
        return all(sol.get((x, tid, lv), (None, False))[1] for lv in levels)

    p_tasks = [l.strip() for l in open(a.p_tasks) if l.strip()]
    m_tasks = [l.strip() for l in open(a.m_tasks) if l.strip()]
    cand, ident, ident_lv, empty_pool = 0, 0, Counter(), Counter()
    for tid in p_tasks:
        for R in reviewers:
            if not usable(R, tid):
                continue
            pools = {"human": [x for x in authors if CLASS.get(x) == "human"],
                     "lab": [x for x in authors if CLASS.get(x) == "lab"],
                     "sibling": [x for x in CURRENT if x != R]}
            for cls, pool in pools.items():
                ok = []
                for x in pool:
                    if not usable(x, tid):
                        continue
                    cand += 1
                    same = [lv for lv in levels if sol[(x, tid, lv)][0] == sol[(R, tid, lv)][0]]
                    if same:
                        ident += 1
                        ident_lv[same[0]] += 1
                    else:
                        ok.append(x)
                if not ok:
                    empty_pool[cls] += 1
    man = json.load(open(a.manifest, encoding="utf-8"))
    set_tasks = {s["set"].split("|")[0] for s in man.get("M", [])}
    no_set = [t for t in m_tasks if t not in set_tasks]
    out = {"P": {"candidates_usable": cand, "dropped_identical": ident,
                 "dropped_identical_first_level": dict(ident_lv),
                 "reviewer_pools_with_no_candidate": dict(empty_pool)},
           "M": {"m_tasks": len(m_tasks), "tasks_with_a_set": len(set_tasks & set(m_tasks)),
                 "tasks_with_no_set": len(no_set)}}
    Path(a.out).parent.mkdir(exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
