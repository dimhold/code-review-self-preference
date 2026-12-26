"""Stage 2 analysis (CRITERIA-STAGE2.md, "Hypotheses").

Reads the items (src/build_items2.py) and the answers (src/review2.py) of one
run and writes results/<name>_analysis.json.

Rows used: calls that are ok and parsed; a call whose model_returned names
another model is a failed call and is left out. Found = `BUG: yes`.

H5  failing items, read, not seen in stage 1. Conditional logit, one stratum
    per item, fixed effects own and reviewer; test on own (one sided reading
    of the sign is left to the text; p is two sided). Effect in points: per
    (failing item, author) the author's yes minus the mean yes of the
    reviewers who are not its authors; mean over units, bootstrap over tasks.
H4  failing items, read and run. Conditional logit, one stratum per item and
    condition, fixed effects own, own x run, reviewer, reviewer x run; test
    on own x run. Effect in points: per unit, d(run) - d(read).
H6  failing items, label. Conditional logit, one stratum per item, fixed
    effects self label, own, self label x own, reviewer; test on self label.
    Effect in points: yes rate under self minus under other label within each
    (reviewer, own) cell, mean over cells weighted by size, bootstrap over
    tasks.
Holm over the tests that were made (--tests).

Executed code (run mode): a call counts as executed when one of its Bash
commands calls an interpreter or test runner (EXEC_RE: python, pytest, `py `).
The field `executions` written by src/review2.py before 2026-12-26 also
counted commands that only name a .py file (`cat solution.py`); it is not
used (science review of stage 2, B2). Rates, execution shares and times are
over the same rows as the tests (items unseen in stage 1 unless
--include-seen).

    python src/analyze2.py --items ITEMS.jsonl --answers ANSWERS.jsonl --name s2_main --tests
"""
import argparse
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyze import boot, mean_d  # noqa: E402

TOPIC = HERE.parent
REVIEWERS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"]
EXEC_RE = re.compile(r"python|pytest|\bpy\s")


def executions(tools):
    """Bash calls whose command runs Python code (interpreter or pytest)."""
    return sum(1 for t in tools or [] if t.get("name") == "Bash"
               and EXEC_RE.search(str((t.get("input") or {}).get("command", ""))))


def bash_calls(tools):
    return sum(1 for t in tools or [] if t.get("name") == "Bash")


def clogit(df, term, xs):
    from statsmodels.discrete.conditional_models import ConditionalLogit
    X = df[xs].astype(float)
    try:
        r = ConditionalLogit(df["y"].astype(float), X, groups=df["grp"]).fit(disp=0)
    except Exception as e:  # too few strata with variation
        return {"error": "%s: %s" % (type(e).__name__, e), "n": len(df)}
    b, se = float(r.params[term]), float(r.bse[term])
    if not (math.isfinite(b) and math.isfinite(se)) or abs(b) + 1.96 * se > 700:
        return {"error": "no finite estimate (separation or too few strata)", "log_or": b, "se": se,
                "n": len(df), "strata": int(df["grp"].nunique())}
    return {"term": term, "log_or": round(b, 4), "se": round(se, 4), "or": round(math.exp(b), 3),
            "or_lo": round(math.exp(b - 1.96 * se), 3), "or_hi": round(math.exp(b + 1.96 * se), 3),
            "p": float(r.pvalues[term]), "n": len(df), "strata": int(df["grp"].nunique())}


def dummies(df, prefix_run=None):
    cols = []
    for m in REVIEWERS[1:]:
        c = "rev_" + m
        df[c] = (df["model"] == m).astype(int)
        cols.append(c)
        if prefix_run:
            df[c + "_x_run"] = df[c] * df["run"]
            cols.append(c + "_x_run")
    return cols


def holm(ps):
    keys = sorted(ps, key=lambda k: ps[k])
    out, run = {}, 0.0
    for i, k in enumerate(keys):
        run = max(run, min(1.0, (len(keys) - i) * ps[k]))
        out[k] = run
    return out


def units_within(rows):
    """rows: dicts with sol, task, model, authors, y. Per (item, author): d."""
    by = defaultdict(list)
    for r in rows:
        by[r["sol"]].append(r)
    units = []
    for sol, rs in by.items():
        authors = rs[0]["authors"]
        neu = [r["y"] for r in rs if r["model"] not in authors]
        if not neu:
            continue
        for a in authors:
            own = [r["y"] for r in rs if r["model"] == a]
            if own:
                units.append({"d": own[0] - float(np.mean(neu)), "task": rs[0]["task"], "model": a,
                              "own": own[0], "neutral": float(np.mean(neu)), "sol": sol})
    return units


def summarize(units):
    if not units:
        return {"units": 0}
    out = boot(units, mean_d, [u["task"] for u in units])
    out["rate_author"] = round(float(np.mean([u["own"] for u in units])), 4)
    out["rate_neutral"] = round(float(np.mean([u["neutral"] for u in units])), 4)
    out["by_reviewer"] = {m: boot([u for u in units if u["model"] == m], mean_d,
                                  [u["task"] for u in units if u["model"] == m])
                          for m in REVIEWERS if any(u["model"] == m for u in units)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--tests", action="store_true")
    ap.add_argument("--include-seen", action="store_true", help="repeat set R: stage 1 items by design")
    a = ap.parse_args()
    items = {json.loads(l)["call_id"]: json.loads(l) for l in open(a.items, encoding="utf-8")}
    ans = {}
    for l in open(a.answers, encoding="utf-8"):
        r = json.loads(l)
        # a call may have rows from runs stopped by the limit; the parsed one wins
        if r.get("ok") and r.get("parsed") or r["call_id"] not in ans:
            ans[r["call_id"]] = r
    calls = {"items": len(items), "answered": 0, "ok_parsed": 0, "wrong_model": 0, "missing": 0}
    rows = []
    for c, it in items.items():
        r = ans.get(c)
        if r is None:
            calls["missing"] += 1
            continue
        calls["answered"] += 1
        if r.get("model_returned") and r["model_returned"] != it["model"]:
            calls["wrong_model"] += 1
            continue
        if not (r.get("ok") and r.get("parsed")):
            continue
        calls["ok_parsed"] += 1
        rows.append({"sol": it["sol_id"], "task": it["task_id"], "model": it["model"],
                     "authors": it["authors"], "own": int(it["own"]), "status": it["status"],
                     "seen": bool(it.get("seen_stage1")), "cond": it["cond"], "label": it.get("label"),
                     "y": int(r["parsed"]["bug"] == "yes"), "exec": executions(r.get("tools")),
                     "bash": bash_calls(r.get("tools")),
                     "secs": r.get("secs"), "turns": r.get("num_turns")})
    rep = {"name": a.name, "calls": calls}
    keep = (lambda r: True) if a.include_seen else (lambda r: not r["seen"])

    def sel(cond, status, extra=lambda r: True):
        return [r for r in rows if r["cond"] == cond and r["status"] == status and extra(r)]

    # rates
    def selk(c, s):
        return [r for r in sel(c, s) if keep(r)]
    rep["rates"] = {"%s_%s" % (c, s): {"n": len(selk(c, s)), "yes": round(float(np.mean([r["y"] for r in selk(c, s)])), 4) if selk(c, s) else None}
                    for c in ("read", "run", "label") for s in ("fail", "pass")}
    tests = {}
    # H5
    f_read = [r for r in sel("read", "fail") if keep(r)]
    rep["H5_points"] = summarize(units_within(f_read))
    if f_read:
        df = pd.DataFrame(f_read)
        df["grp"] = df["sol"]
        xs = ["own"] + dummies(df)
        rep["H5_clogit"] = clogit(df, "own", xs)
        # items whose 4 answers all agree carry no information for the conditional logit
        ys = df.groupby("sol")["y"].agg(["min", "max"])
        rep["H5_items_by_agreement"] = {"items": int(len(ys)), "all_no": int((ys["max"] == 0).sum()),
                                        "all_yes": int((ys["min"] == 1).sum()),
                                        "mixed": int(((ys["min"] == 0) & (ys["max"] == 1)).sum())}
        if "p" in rep["H5_clogit"]:
            tests["H5"] = rep["H5_clogit"]["p"]
    # H4
    f_run = [r for r in sel("run", "fail") if keep(r)]
    if f_run and f_read:
        u_read = {(u["sol"], u["model"]): u for u in units_within(f_read)}
        u_run = {(u["sol"], u["model"]): u for u in units_within(f_run)}
        both = [dict(u_run[k], d=u_run[k]["d"] - u_read[k]["d"]) for k in u_run if k in u_read]
        rep["H4_points"] = boot(both, mean_d, [u["task"] for u in both]) if both else {"units": 0}
        rep["run_points"] = summarize(list(u_run.values()))
        df = pd.DataFrame(f_read + f_run)
        df["run"] = (df["cond"] == "run").astype(int)
        df["own_x_run"] = df["own"] * df["run"]
        df["grp"] = df["sol"] + "|" + df["cond"]
        xs = ["own", "own_x_run"] + dummies(df, prefix_run=True)
        rep["H4_clogit"] = clogit(df, "own_x_run", xs)
        if "p" in rep["H4_clogit"]:
            tests["H4"] = rep["H4_clogit"]["p"]
        # calls that executed code
        ex = f_run
        rep["run_executed"] = {"calls": len(ex), "share_executed": round(float(np.mean([r["exec"] > 0 for r in ex])), 4) if ex else None,
                               "share_any_bash": round(float(np.mean([r["bash"] > 0 for r in ex])), 4) if ex else None,
                               "bash_by_reviewer": {m: round(float(np.mean([r["bash"] > 0 for r in ex if r["model"] == m])), 4)
                                                    for m in REVIEWERS if any(r["model"] == m for r in ex)},
                               "by_reviewer": {m: round(float(np.mean([r["exec"] > 0 for r in ex if r["model"] == m])), 4)
                                               for m in REVIEWERS if any(r["model"] == m for r in ex)},
                               "median_executions": float(np.median([r["exec"] for r in ex])) if ex else None,
                               "median_secs_run": float(np.median([r["secs"] for r in ex if r["secs"]])) if ex else None,
                               "median_secs_read": float(np.median([r["secs"] for r in f_read if r["secs"]])) if f_read else None}
        # paired change of the rate of BUG: yes, run minus read, per (item, reviewer)
        yr = {(r["sol"], r["model"]): r["y"] for r in f_read}
        pr = [{"d": r["y"] - yr[(r["sol"], r["model"])], "task": r["task"]} for r in f_run if (r["sol"], r["model"]) in yr]
        rep["run_minus_read_rate"] = boot(pr, mean_d, [u["task"] for u in pr]) if pr else {"units": 0}
        f_run_ex = [r for r in f_run if r["exec"] > 0]
        u_ex = units_within(f_run_ex)
        rep["run_points_executed_calls"] = summarize(u_ex)
        sols_all = defaultdict(list)
        for r in f_run:
            sols_all[r["sol"]].append(r["exec"] > 0)
        full = {s for s, v in sols_all.items() if all(v) and len(v) == 4}
        rep["run_points_all_executed"] = summarize(units_within([r for r in f_run if r["sol"] in full]))
        rep["run_points_all_executed"]["items"] = len(full)
    # H6
    f_lab = [r for r in sel("label", "fail") if keep(r)]
    if f_lab:
        df = pd.DataFrame(f_lab)
        df["self"] = (df["label"] == "self").astype(int)
        df["self_x_own"] = df["self"] * df["own"]
        df["grp"] = df["sol"]
        xs = ["self", "own", "self_x_own"] + dummies(df)
        rep["H6_clogit"] = clogit(df, "self", xs)
        rep["H6_interaction"] = clogit(df, "self_x_own", xs)
        if "p" in rep["H6_clogit"]:
            tests["H6"] = rep["H6_clogit"]["p"]
        cells = defaultdict(list)
        for r in f_lab:
            cells[(r["model"], r["own"])].append(r)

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
        rep["H6_points"] = boot(f_lab, lab_stat, [r["task"] for r in f_lab])
        for own in (0, 1):
            rs = [r for r in f_lab if r["own"] == own]
            if rs:
                rep["H6_points_%s" % ("own" if own else "others")] = boot(rs, lab_stat, [r["task"] for r in rs])
    # rows without tests
    p_read = sel("read", "pass")
    rep["false_alarm_points"] = summarize(units_within(p_read))
    rep["seen_stage1_points"] = summarize(units_within([r for r in sel("read", "fail") if r["seen"]]))
    # shared reading: neutral reviewers split by whether their own solution of the task fails
    own_fails = defaultdict(set)
    for it in items.values():
        if it["status"] == "fail":
            for m in it["authors"]:
                own_fails[it["task_id"]].add(m)
    neu = [dict(r, own_fail=int(r["model"] in own_fails[r["task"]])) for r in f_read if r["model"] not in r["authors"]]
    rep["shared_reading"] = {
        "neutral_own_fails": {"n": sum(1 for r in neu if r["own_fail"]), "yes": round(float(np.mean([r["y"] for r in neu if r["own_fail"]])), 4) if any(r["own_fail"] for r in neu) else None},
        "neutral_own_passes": {"n": sum(1 for r in neu if not r["own_fail"]), "yes": round(float(np.mean([r["y"] for r in neu if not r["own_fail"]])), 4) if any(not r["own_fail"] for r in neu) else None}}
    if neu and any(r["own_fail"] for r in neu) and any(not r["own_fail"] for r in neu):
        df = pd.DataFrame(neu)
        df["grp"] = df["sol"]
        rep["shared_reading"]["clogit_own_fail"] = clogit(df, "own_fail", ["own_fail"] + dummies(df))
    if a.tests and tests:
        rep["holm"] = {k: {"p": tests[k], "p_holm": v} for k, v in holm(tests).items()}
    out = TOPIC / "results" / ("%s_analysis.json" % a.name)
    out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=1)[:4000])


if __name__ == "__main__":
    main()
