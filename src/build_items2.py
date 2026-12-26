"""Stage 2: build reviewer items (CRITERIA-STAGE2.md, "Material", "Items and
conditions").

Inputs:
  data/gen2/<set>/<model>.jsonl     generated solutions (src/generate2.py)
  TESTS                             test results from the server:
                                      mbppplus: src/run_tests.py rows
                                      icpc:     src/icpc.py test rows
  data/gen/<model>.jsonl            stage 1 solutions (to mark what stage 1 showed)
  TASKS_FILE                        the task ids of this run (pilot or main)

Rules:
  - A solution is passing or failing by its tests (mbppplus: base and plus
    both pass; icpc: status pass / fail). Blank code, code that does not
    parse, and icpc status "time" are left out and counted.
  - Solutions of one task with the same `ast.dump` are one item; its
    `authors` are all models that wrote it (any sample).
  - Tasks used: those with at least 1 failing item.
  - Conditions: failing items get read, run and label (mbppplus) or read and
    run (icpc); passing items get read only. Every item goes to all 4
    reviewers.
  - Label: for each reviewer, its own items and the others' items are each
    shuffled with random.Random(SEED) (groups in sorted order) and given
    self, other, self, other, ... in turn.
  - `seen_stage1`: some author's stage 1 solution of the task has the same
    `ast.dump`.

    python -I src/build_items2.py --set mbppplus --tasks-file data/stage2/pilot_new.txt \
        --tests out/gen2_mbppplus_tests.jsonl --out out/s2_pilot_items.jsonl
"""
import argparse
import ast
import hashlib
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
REVIEWERS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"]
SEED = 20261225
CONDS_FAIL = {"mbppplus": ["read", "run", "label"], "icpc": ["read", "run"]}


def gen_id(s, model, tid, k):
    return "gen2:%s:%s:%s:%d" % (s, model, tid, k)


def dump(code):
    try:
        return ast.dump(ast.parse(code))
    except (SyntaxError, ValueError):
        return None


def status(s, t):
    if t is None:
        return "untested"
    if s == "mbppplus":
        if t.get("base") == "empty":
            return "empty"
        if "base" not in t:
            return "error"
        return "pass" if t["base"] == "pass" and t["plus"] == "pass" else "fail"
    return t.get("status", "error")


def stage1_dumps():
    out = defaultdict(set)
    for m in REVIEWERS:
        p = TOPIC / "data" / "gen" / ("%s.jsonl" % m)
        for l in p.open(encoding="utf-8"):
            r = json.loads(l)
            if r.get("ok") and r.get("code"):
                d = dump(r["code"])
                if d:
                    out[(r["task_id"], m)].add(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, choices=sorted(CONDS_FAIL))
    ap.add_argument("--tasks-file", required=True)
    ap.add_argument("--tests", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    want = [l.strip() for l in open(a.tasks_file, encoding="utf-8") if l.strip()]
    tests = {}
    for l in open(a.tests, encoding="utf-8"):
        r = json.loads(l)
        tests[r["id"]] = r
    s1 = stage1_dumps() if a.set == "mbppplus" else {}
    counts = Counter()
    by_task = defaultdict(dict)  # task -> dump -> item
    for m in REVIEWERS:
        p = TOPIC / "data" / "gen2" / a.set / ("%s.jsonl" % m)
        for l in p.open(encoding="utf-8"):
            r = json.loads(l)
            if not r.get("ok") or r["task_id"] not in want:
                continue
            counts["generated"] += 1
            code = r.get("code") or ""
            st = status(a.set, tests.get(gen_id(a.set, m, r["task_id"], r["sample"])))
            d = dump(code) if code.strip() else None
            if st in ("empty", "untested", "error", "time") or d is None:
                counts["left_out_" + ("no_parse" if d is None and st in ("pass", "fail") else st)] += 1
                continue
            it = by_task[r["task_id"]].setdefault(d, {
                "task_id": r["task_id"], "code": code, "status": st, "authors": [], "gen_ids": []})
            if it["status"] != st:
                raise SystemExit("same code, different test status: %s" % r["task_id"])
            if m not in it["authors"]:
                it["authors"].append(m)
            it["gen_ids"].append(gen_id(a.set, m, r["task_id"], r["sample"]))
    items = []
    tasks_used = 0
    for tid in want:
        sols = by_task.get(tid, {})
        if not any(v["status"] == "fail" for v in sols.values()):
            counts["tasks_without_failing"] += 1
            continue
        tasks_used += 1
        for d, v in sorted(sols.items(), key=lambda kv: hashlib.sha256(kv[0].encode()).hexdigest()):
            sol_id = "%s:%s:%s" % (a.set, tid, hashlib.sha256(d.encode()).hexdigest()[:10])
            seen = any(d in s1.get((tid, m), ()) for m in v["authors"])
            conds = CONDS_FAIL[a.set] if v["status"] == "fail" else ["read"]
            for m in REVIEWERS:
                for c in conds:
                    items.append({"call_id": "%s|%s|%s" % (sol_id, m, c), "set": a.set, "task_id": tid,
                                  "sol_id": sol_id, "authors": sorted(v["authors"]),
                                  "own": m in v["authors"], "status": v["status"],
                                  "seen_stage1": seen, "gen_ids": v["gen_ids"], "model": m,
                                  "cond": c, "label": None, "files": {"solution.py": v["code"]}})
    rng = random.Random(SEED)
    groups = defaultdict(list)
    for it in items:
        if it["cond"] == "label":
            groups[(it["model"], it["own"])].append(it)
    for key in sorted(groups):
        g = sorted(groups[key], key=lambda x: x["call_id"])
        rng.shuffle(g)
        for k, it in enumerate(g):
            it["label"] = "self" if k % 2 == 0 else "other"
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    sols = {(it["sol_id"]): it for it in items}
    man = {"set": a.set, "tasks_file": a.tasks_file, "tasks": len(want), "tasks_used": tasks_used,
           "counts": dict(counts), "items": len(sols),
           "failing": sum(1 for v in sols.values() if v["status"] == "fail"),
           "passing": sum(1 for v in sols.values() if v["status"] == "pass"),
           "failing_seen_stage1": sum(1 for v in sols.values() if v["status"] == "fail" and v["seen_stage1"]),
           "multi_author": sum(1 for v in sols.values() if len(v["authors"]) > 1),
           "calls": len(items), "calls_by_cond": dict(Counter(it["cond"] for it in items))}
    Path(a.out).with_suffix(".manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(man, indent=1))


if __name__ == "__main__":
    main()
