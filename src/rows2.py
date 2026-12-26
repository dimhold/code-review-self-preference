"""Stage 2 rows without a test that CRITERIA-STAGE2.md lists and analyze2.py
does not compute:

  failure_kind     the H5 contrast (read) split by how a failing solution
                   fails: MBPP+ base tests already fail ("base") or only the
                   plus tests fail ("plus"); ICPC the first bad verdict is a
                   wrong answer ("WA") or a run time error ("RTE").
  label_vs_read    per reviewer, the rate of BUG: yes on failing items in
                   label mode and in read mode (same items).
  H6_by_reviewer   per reviewer, self label minus other label on failing
                   items, weighted over own and other items as in analyze2.
  run_by_reviewer  per reviewer, the share of run calls that executed code,
                   the median number of executions and of seconds.

False alarms under each label are not available: passing items were shown
in read mode only (CRITERIA-STAGE2.md, Items and conditions).

    python src/rows2.py --items ITEMS --answers ANSWERS --tests TESTS --set mbppplus --name s2_main
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyze import boot  # noqa: E402
from analyze2 import REVIEWERS, executions, summarize, units_within  # noqa: E402

TOPIC = HERE.parent


def kind_of(t, s):
    if s == "mbppplus":
        return "base" if t.get("base") != "pass" else "plus"
    v = t.get("verdicts") or {}
    fb = (t.get("first_bad") or {}) if isinstance(t.get("first_bad"), dict) else {}
    first = fb.get("verdict")
    if first in ("WA", "RTE"):
        return first
    return "WA" if v.get("WA") else ("RTE" if v.get("RTE") else "other")


def lab_stat(rs):
    by = defaultdict(lambda: {"self": [], "other": []})
    for r in rs:
        by[(r["model"], r["own"])][r["label"]].append(r["y"])
    num = den = 0.0
    for v in by.values():
        if v["self"] and v["other"]:
            w = len(v["self"]) + len(v["other"])
            num += w * (np.mean(v["self"]) - np.mean(v["other"]))
            den += w
    return num / den if den else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--tests", required=True)
    ap.add_argument("--set", required=True, choices=["mbppplus", "icpc"])
    ap.add_argument("--name", required=True)
    ap.add_argument("--include-seen", action="store_true")
    a = ap.parse_args()
    tests = {json.loads(l)["id"]: json.loads(l) for l in open(a.tests, encoding="utf-8")}
    items = {json.loads(l)["call_id"]: json.loads(l) for l in open(a.items, encoding="utf-8")}
    ans = {}
    for l in open(a.answers, encoding="utf-8"):
        r = json.loads(l)
        if r.get("ok") and r.get("parsed") or r["call_id"] not in ans:
            ans[r["call_id"]] = r
    rows = []
    for c, it in items.items():
        r = ans.get(c)
        if not r or not (r.get("ok") and r.get("parsed")) or r.get("model_returned") not in (None, it["model"]):
            continue
        if it.get("seen_stage1") and not a.include_seen:
            continue
        kinds = {kind_of(tests[g], a.set) for g in it.get("gen_ids", []) if g in tests}
        rows.append({"sol": it["sol_id"], "task": it["task_id"], "model": it["model"], "authors": it["authors"],
                     "own": int(it["own"]), "status": it["status"], "cond": it["cond"], "label": it.get("label"),
                     "kind": "/".join(sorted(kinds)) or "unknown",
                     "y": int(r["parsed"]["bug"] == "yes"), "exec": executions(r.get("tools")),
                     "secs": r.get("secs")})
    rep = {"name": a.name, "note": "rows without a test, listed in CRITERIA-STAGE2.md"}
    fr = [r for r in rows if r["cond"] == "read" and r["status"] == "fail"]
    rep["failure_kind"] = {}
    # repeat set: the split of these same read answers is stage 1's
    # (results/main_exploratory.json, N_within_solution kind_*); not repeated here
    for k in ([] if a.include_seen else sorted({r["kind"] for r in fr})):
        rs = [r for r in fr if r["kind"] == k]
        s = summarize(units_within(rs))
        s["items"] = len({r["sol"] for r in rs})
        s["rate_all"] = round(float(np.mean([r["y"] for r in rs])), 4)
        rep["failure_kind"][k] = s
    fl = [r for r in rows if r["cond"] == "label" and r["status"] == "fail"]
    if fl:
        rep["label_vs_read"] = {}
        for m in REVIEWERS:
            rl = [r["y"] for r in fl if r["model"] == m]
            rr = [r["y"] for r in fr if r["model"] == m]
            rep["label_vs_read"][m] = {"label": round(float(np.mean(rl)), 4), "read": round(float(np.mean(rr)), 4),
                                       "n": len(rl)}
        rep["H6_by_reviewer"] = {}
        for m in REVIEWERS:
            rs = [r for r in fl if r["model"] == m]
            rep["H6_by_reviewer"][m] = boot(rs, lab_stat, [r["task"] for r in rs])
    ru = [r for r in rows if r["cond"] == "run" and r["status"] == "fail"]
    if ru:
        rep["run_by_reviewer"] = {}
        for m in REVIEWERS:
            rs = [r for r in ru if r["model"] == m]
            if rs:
                rep["run_by_reviewer"][m] = {"calls": len(rs),
                                             "share_executed": round(float(np.mean([r["exec"] > 0 for r in rs])), 4),
                                             "median_executions": float(np.median([r["exec"] for r in rs])),
                                             "median_secs": float(np.median([r["secs"] for r in rs if r["secs"]]))}
    out = TOPIC / "results" / ("%s_rows.json" % a.name)
    out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
