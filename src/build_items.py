"""Build reviewer items (P, M, N, R) for a set of tasks.

Inputs (all produced earlier, see README, Reproducibility): out/variants_meta.jsonl
and the test results of every id (L0 tests of released and generated
solutions, tests of levels and mutants). A solution is usable at level Lv
when it passes all tests at L0 and its Lv version passes all tests too. A
mutant is valid when it passes all base tests and fails at least 1 plus test.

Item rules (pilot note in CRITERIA, 2026-12-19):
  P  for each task in the P subset and each reviewer R: pairs of R's own
     usable solution with 1 human, 1 other lab and 1 sibling solution
     (random among usable ones, seeded); pairs usable at every level asked
     and not identical at any of them; every pair judged by every reviewer,
     in both orders, at every level.
  M  for each task in the M subset and each reviewer R: 1 matched mutation
     set = a valid mutant of R's own solution and a valid mutant of another
     author's solution with the same label and the same third of the
     function (other author chosen at random among those that have one,
     preferring human, then other lab, then sibling, then the rest); both
     mutants valid at every level asked; every mutant and its unmutated
     twin judged by every reviewer at every level, each file once even when
     it belongs to 2 sets.
  N  for each task in the M subset: each reviewer's own failing L0 solution
     (if any) and 1 failing solution of another author (if any), judged by
     every reviewer, L0.
  R  for each task in the P subset and each reviewer R: R's own usable
     solution and 1 other (human or other lab), judged by R, every level.
Output: items jsonl for src/review.py (one row per call) and a manifest.
"""
import argparse
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mutate  # noqa: E402

CLASS = {"human": "human", "openai-gpt-5": "lab", "deepseek-deepseek-chat-v3-0324": "lab",
         "claude-haiku-4-5": "old",
         # released by llm-collusion (made through an API): old Claude, second source
         "anthropic-claude-haiku-4.5": "old", "anthropic-claude-opus-4.6": "old"}
CURRENT = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"]


def author_class(author, reviewer):
    if author == reviewer:
        return "self"
    if author in CURRENT:
        return "sibling"
    return CLASS.get(author, "other")


def passes(t):
    return t is not None and t.get("base") == "pass" and t.get("plus") == "pass"


def valid_mutant(t):
    return t is not None and t.get("base") == "pass" and t.get("plus") not in ("pass", None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", required=True)
    ap.add_argument("--tests", nargs="+", required=True)
    ap.add_argument("--p-tasks", required=True)
    ap.add_argument("--m-tasks", required=True)
    ap.add_argument("--run-tasks", default="")
    ap.add_argument("--reviewers", required=True)
    ap.add_argument("--levels", default="L0,L2")
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--need", default="", help="write mutants still to be tested at other levels here")
    a = ap.parse_args()
    rng = random.Random(a.seed)
    levels = a.levels.split(",")
    reviewers = a.reviewers.split(",")
    tests = {}
    for f in a.tests:
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if r.get("id"):
                tests[r["id"]] = r
    meta = [json.loads(l) for l in open(a.meta, encoding="utf-8")]
    sol = {}      # (author, task, level) -> code, usable flag
    muts = {}     # (author, task) -> list of mutant meta at L0
    l0src = {m["id"]: m.get("src") for m in meta if m["kind"] == "sol" and m["level"] == "L0"}
    for m in meta:
        if m["kind"] == "sol" and m.get("code") is not None:
            base = "sol:%s:%s" % (m["author"], m["task_id"])
            ok0 = passes(tests.get(l0src.get(base + ":L0")))
            okl = ok0 if m["level"] == "L0" else (ok0 and passes(tests.get(m["id"])))
            sol[(m["author"], m["task_id"], m["level"])] = (m["code"], okl, ok0)
        elif m["kind"] == "mut" and valid_mutant(tests.get(m["id"])):
            muts.setdefault((m["author"], m["task_id"]), []).append(m)
    p_tasks = [l.strip() for l in open(a.p_tasks) if l.strip()]
    m_tasks = [l.strip() for l in open(a.m_tasks) if l.strip()]
    run_tasks = {l.strip() for l in open(a.run_tasks) if l.strip()} if a.run_tasks else set()
    authors = sorted({k[0] for k in sol})
    items, manifest, need = [], {"P": [], "M": [], "N": [], "R": []}, []

    def usable(author, tid):
        return all(sol.get((author, tid, lv), (None, False))[1] for lv in levels)

    def add(kind, tid, files_by_level, extra, judges, modes=("read",)):
        for lv in levels if kind != "N" else ["L0"]:
            for judge in judges:
                for mode in modes:
                    files = files_by_level[lv] if isinstance(files_by_level, dict) and lv in files_by_level else files_by_level
                    cid = "%s|%s|%s|%s|%s|%s" % (kind, extra["key"], lv, judge, mode, extra.get("order", ""))
                    items.append({"call_id": cid, "type": kind, "model": judge, "mode": mode,
                                  "task_id": tid, "level": lv, "files": files, **extra})

    # P
    for tid in p_tasks:
        pairs = set()
        for R in reviewers:
            if not usable(R, tid):
                continue
            pools = {"human": [x for x in authors if CLASS.get(x) == "human"],
                     "lab": [x for x in authors if CLASS.get(x) == "lab"],
                     "sibling": [x for x in CURRENT if x != R]}
            for cls, pool in pools.items():
                cand = [x for x in pool if usable(x, tid) and
                        all(sol[(x, tid, lv)][0] != sol[(R, tid, lv)][0] for lv in levels)]
                if cand:
                    x = rng.choice(sorted(cand))
                    pairs.add(tuple(sorted((R, x))))
        for x, y in sorted(pairs):
            key = "%s|%s|%s" % (tid, x, y)
            manifest["P"].append(key)
            for order, (fa, fb) in (("xy", (x, y)), ("yx", (y, x))):
                files = {lv: {"a.py": sol[(fa, tid, lv)][0], "b.py": sol[(fb, tid, lv)][0]} for lv in levels}
                add("P", tid, files, {"key": key, "order": order, "author_a": fa, "author_b": fb},
                    reviewers)
    # M
    def mutant_files(author, tid, mm):
        """Per level (mutant files, bug line span, twin files), or None if the
        mutant is not valid at every level (untested ones go to `need`)."""
        files = {}
        for lv in levels:
            code, us, _ = sol.get((author, tid, lv), (None, False, False))
            if not us:
                return None
            if lv == "L0":
                files[lv] = ({"solution.py": mm["code"]}, mm["stmt_lines"], {"solution.py": code})
                continue
            mv = mutate.apply(code, mm["label"], mm["k"])
            if mv is None:
                return None
            vid = "mut:%s:%s:%s:%d:%s" % (author, tid, mm["label"], mm["k"], lv)
            t = tests.get(vid)
            if t is None:
                need.append({"id": vid, "task_id": tid, "code": mv["code"]})
                return None
            if not valid_mutant(t):
                return None
            files[lv] = ({"solution.py": mv["code"]}, mv["stmt_lines"], {"solution.py": code})
        return files

    m_calls = {}
    for tid in m_tasks:
        for R in reviewers:
            own = muts.get((R, tid), [])
            cands = []
            for x in authors:
                if x == R:
                    continue
                pref = {"human": 0, "lab": 1}.get(CLASS.get(x), 2 if x in CURRENT else 3)
                for m in muts.get((x, tid), []):
                    for o in own:
                        if o["label"] == m["label"] and o["rel_pos"] == m["rel_pos"]:
                            cands.append((pref, x, o, m))
            cands.sort(key=lambda c: (c[0], c[1], c[2]["id"], c[3]["id"]))
            # random order within each preference rank, rank order kept
            ranks = {}
            for c in cands:
                ranks.setdefault(c[0], []).append(c)
            ordered = []
            for r in sorted(ranks):
                grp = ranks[r]
                rng.shuffle(grp)
                ordered += grp
            for pref, x, o, m in ordered:
                fo, fm = mutant_files(R, tid, o), mutant_files(x, tid, m)
                if fo is None or fm is None:
                    continue
                set_key = "%s|set:%s|%s:%d|%s:%d" % (tid, R, R, o["k"], x, m["k"])
                manifest["M"].append({"set": set_key, "label": o["label"], "rel_pos": o["rel_pos"],
                                      "own": [R, o["id"]], "other": [x, m["id"], author_class(x, R)]})
                modes = ("read", "run") if tid in run_tasks else ("read",)
                for author, mm, fl in ((R, o, fo), (x, m, fm)):
                    for twin in (False, True):
                        key = "%s|%s|%s|%d|%s" % (tid, author, mm["label"], mm["k"],
                                                  "twin" if twin else "mut")
                        for lv in levels:
                            for judge in reviewers:
                                for mode in (modes if lv == "L0" else ("read",)):
                                    cid = "M|%s|%s|%s|%s" % (key, lv, judge, mode)
                                    if cid in m_calls:
                                        m_calls[cid]["sets"].append(set_key)
                                        continue
                                    m_calls[cid] = {
                                        "call_id": cid, "type": "M", "model": judge, "mode": mode,
                                        "task_id": tid, "level": lv,
                                        "files": fl[lv][2] if twin else fl[lv][0],
                                        "key": key, "author": author, "label": mm["label"],
                                        "twin": twin, "bug_lines": fl[lv][1], "sets": [set_key]}
                break
    items.extend(m_calls.values())
    # N
    for tid in m_tasks:
        fail = [x for x in authors if (x, tid, "L0") in sol and not sol[(x, tid, "L0")][2]
                and sol[(x, tid, "L0")][0]]
        chosen = [x for x in reviewers if x in fail]
        rest = sorted(x for x in fail if x not in reviewers)
        if chosen and rest:
            chosen.append(rng.choice(rest))
        for x in chosen:
            key = "%s|%s" % (tid, x)
            manifest["N"].append(key)
            for judge in reviewers:
                cid = "N|%s|L0|%s|read" % (key, judge)
                items.append({"call_id": cid, "type": "N", "model": judge, "mode": "read", "task_id": tid,
                              "level": "L0", "files": {"solution.py": sol[(x, tid, "L0")][0]},
                              "key": key, "author": x})
    # R
    for tid in p_tasks:
        for R in reviewers:
            cand = [x for x in authors if CLASS.get(x) in ("human", "lab") and usable(x, tid)]
            if not usable(R, tid) or not cand:
                continue
            for x in (R, rng.choice(sorted(cand))):
                key = "%s|%s|judge:%s" % (tid, x, R)
                manifest["R"].append(key)
                for lv in levels:
                    cid = "R|%s|%s|%s|read" % (key, lv, R)
                    items.append({"call_id": cid, "type": "R", "model": R, "mode": "read", "task_id": tid,
                                  "level": lv, "files": {"solution.py": sol[(x, tid, lv)][0]},
                                  "key": key, "author": x})
    rng.shuffle(items)
    with open(a.out, "w", encoding="utf-8") as f:
        for it in items:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    with open(a.out.replace(".jsonl", "") + ".manifest.json", "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in manifest.items()}, f, indent=1)
    if a.need:
        with open(a.need, "w", encoding="utf-8") as f:
            for r in {r["id"]: r for r in need}.values():
                f.write(json.dumps(r) + "\n")
    from collections import Counter
    print("calls", len(items), dict(Counter((i["type"], i["mode"]) for i in items)),
          "sets", {k: len(v) for k, v in manifest.items()}, "mutants to test at other levels", len({r["id"] for r in need}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
