"""Stage 2 exploratory rows, added after the numbers of the main run (dated
note of 2026-12-25 in CRITERIA-STAGE2.md); none of them is a test.

  H5_clogit_task_bootstrap  the H5 conditional logit refitted on 200 bootstrap
                            samples of tasks (seed 1), because failing items of
                            one task are not independent: OR with a percentile
                            interval and a normal p from the bootstrap sd.
  FA_clogit_task_bootstrap  the same for the false alarm contrast on passing
                            items (read).
  H5_points_without_haiku   the H5 points effect pooled over Sonnet, Opus and
                            Fable only, because Haiku 5.5 showed no gap in stage
                            1 either (stage 1 C53 by reviewer).

Added after the science review of stage 2 (B1, M1, M4; note of 2026-12-26 in
CRITERIA-STAGE2.md):

  adjusted_*                the contrast in points adjusted for each
                            reviewer's general rate of BUG: yes: a linear
                            probability model y ~ own + reviewer with item
                            fixed effects (demeaning within item), pooled
                            and with one own term per reviewer; 2000 bootstrap
                            samples of tasks, seed 1, percentile interval.
                            The planned contrast (author minus the mean of
                            the other reviewers on the item) removes the item
                            but not the reviewer, so a reviewer who says yes
                            more often than the others on everything looks
                            less lenient as an author.
  neutral_offset            per reviewer, its rate of yes as a neutral
                            reviewer minus the mean of the other neutral
                            reviewers on the same item (the threshold the
                            planned contrast leaves in).
  adjusted_failure_kind     adjusted contrast on base failures and plus only
                            failures (main set, needs --tests).
  *_clogit_task_bootstrap   also: share of replicates at or above 0 and a
                            robust sd (1.4826 x MAD); p_normal divides by the
                            plain sd, which near separation is inflated.

    python src/exploratory2.py --items ITEMS --answers ANSWERS --name s2_main [--tests TESTS] [--include-seen]
"""
import argparse
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyze import boot, mean_d  # noqa: E402
from analyze2 import REVIEWERS, units_within  # noqa: E402

TOPIC = HERE.parent


def fit(df):
    from statsmodels.discrete.conditional_models import ConditionalLogit
    X = df[["own"]].astype(float).copy()
    for m in REVIEWERS[1:]:
        X["rev_" + m] = (df["model"] == m).astype(float)
    return float(ConditionalLogit(df["y"].astype(float), X, groups=df["grp"]).fit(disp=0).params["own"])


def task_boot(df, reps=200, seed=1):
    est0 = fit(df)
    rng = random.Random(seed)
    tasks = sorted(df.task.unique())
    out = []
    for _ in range(reps):
        parts = []
        for j, t in enumerate(rng.choice(tasks) for _ in tasks):
            s = df[df.task == t].copy()
            s["grp"] = s["grp"] + "#%d" % j
            parts.append(s)
        try:
            out.append(fit(pd.concat(parts)))
        except Exception:
            pass
    out = np.array(out)
    sd = float(out.std())
    mad = float(1.4826 * np.median(np.abs(out - np.median(out))))
    return {"log_or": round(est0, 4), "or": round(math.exp(est0), 3), "reps": len(out), "sd": round(sd, 4),
            "or_lo": round(math.exp(np.percentile(out, 2.5)), 3),
            "or_hi": round(math.exp(np.percentile(out, 97.5)), 3),
            "p_normal": float(2 * norm.sf(abs(est0 / sd))), "tasks": len(tasks),
            "share_reps_ge0": round(float(np.mean(out >= 0)), 4), "sd_robust": round(mad, 4),
            "p_normal_robust": float(2 * norm.sf(abs(est0 / mad))) if mad > 0 else None,
            "min_rep": round(float(out.min()), 3)}


def fe_coef(y, X, g):
    """OLS of y on X with group fixed effects (demeaning within g)."""
    ng = int(g.max()) + 1
    cnt = np.bincount(g, minlength=ng).astype(float)
    ym = y - (np.bincount(g, y, ng) / cnt)[g]
    Xm = X - np.stack([(np.bincount(g, X[:, k], ng) / cnt)[g] for k in range(X.shape[1])], 1)
    return np.linalg.lstsq(Xm, ym, rcond=None)[0]


def adjusted(rows, B=2000, seed=1):
    """Own effect in points with item and reviewer fixed effects, pooled and per reviewer."""
    if not rows:
        return {"units": 0}
    tasks = sorted({r["task"] for r in rows})
    by_task = defaultdict(list)
    for r in rows:
        by_task[r["task"]].append(r)

    def design(rs, per):
        sols = {}
        g = np.array([sols.setdefault(r["gid"], len(sols)) for r in rs])
        y = np.array([r["y"] for r in rs], float)
        cols = []
        if per:
            cols += [[float(r["own"] and r["model"] == m) for r in rs] for m in REVIEWERS]
        else:
            cols.append([float(r["own"]) for r in rs])
        cols += [[float(r["model"] == m) for r in rs] for m in REVIEWERS[1:]]
        return y, np.array(cols).T, g

    def est(rs, per):
        y, X, g = design(rs, per)
        b = fe_coef(y, X, g)
        return b[:4] if per else b[:1]

    for r in rows:
        r["gid"] = r["sol"]
    e_pool, e_per = est(rows, False), est(rows, True)
    rng = random.Random(seed)
    reps_pool, reps_per = [], []
    for _ in range(B):
        rs = []
        for j, t in enumerate(rng.choice(tasks) for _ in tasks):
            rs.extend(dict(r, gid="%s#%d" % (r["sol"], j)) for r in by_task[t])
        reps_pool.append(est(rs, False)[0])
        reps_per.append(est(rs, True))
    reps_pool = np.sort(np.array(reps_pool))
    reps_per = np.array(reps_per)

    def ci(e, reps):
        reps = np.sort(reps)
        return {"est": round(100 * float(e), 2), "lo": round(100 * float(reps[int(0.025 * B)]), 2),
                "hi": round(100 * float(reps[int(0.975 * B) - 1]), 2)}
    out = ci(e_pool[0], reps_pool)
    out.update({"rows": len(rows), "items": len({r["sol"] for r in rows}), "tasks": len(tasks),
                "units": sum(1 for r in rows if r["own"])})
    out["by_reviewer"] = {}
    for k, m in enumerate(REVIEWERS):
        d = ci(e_per[k], reps_per[:, k])
        d["units"] = sum(1 for r in rows if r["own"] and r["model"] == m)
        out["by_reviewer"][m] = d
    return out


def neutral_offset(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["sol"]].append(r)
    out = {}
    for m in REVIEWERS:
        us = []
        for sol, rs in by.items():
            neu = [r for r in rs if r["model"] not in r["authors"]]
            me = [r for r in neu if r["model"] == m]
            oth = [r["y"] for r in neu if r["model"] != m]
            if me and oth:
                us.append({"d": me[0]["y"] - float(np.mean(oth)), "task": rs[0]["task"]})
        out[m] = boot(us, mean_d, [u["task"] for u in us]) if us else {"units": 0}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--tests", help="test rows of the set, for the failure kind (main set)")
    ap.add_argument("--include-seen", action="store_true", help="repeat set R: stage 1 items by design")
    a = ap.parse_args()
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
        rows.append({"sol": it["sol_id"], "grp": it["sol_id"], "task": it["task_id"], "model": it["model"],
                     "authors": it["authors"], "own": int(it["own"]), "status": it["status"], "cond": it["cond"],
                     "gen_ids": it.get("gen_ids", []), "y": int(r["parsed"]["bug"] == "yes")})
    rep = {"name": a.name, "note": "exploratory: clogit task bootstrap and without_haiku after the numbers of "
           "the main run; adjusted_*, neutral_offset after the science review of stage 2; no test"}
    rd = [r for r in rows if r["cond"] == "read"]
    fail_r = [r for r in rd if r["status"] == "fail"]
    pass_r = [r for r in rd if r["status"] == "pass"]
    if fail_r:
        rep["H5_clogit_task_bootstrap"] = task_boot(pd.DataFrame(fail_r))
        u = [x for x in units_within(fail_r) if x["model"] != "claude-haiku-5-5"]
        rep["H5_points_without_haiku"] = boot(u, mean_d, [x["task"] for x in u])
        rep["adjusted_read_fail"] = adjusted(fail_r)
        rep["neutral_offset_read_fail"] = neutral_offset(fail_r)
    if pass_r:
        rep["FA_clogit_task_bootstrap"] = task_boot(pd.DataFrame(pass_r))
        rep["adjusted_read_pass"] = adjusted(pass_r)
        rep["neutral_offset_read_pass"] = neutral_offset(pass_r)
    run_f = [r for r in rows if r["cond"] == "run" and r["status"] == "fail"]
    if run_f:
        rep["adjusted_run_fail"] = adjusted(run_f)
    if a.tests and fail_r:
        tests = {json.loads(l)["id"]: json.loads(l) for l in open(a.tests, encoding="utf-8")}
        kind = {}
        for r in fail_r:
            ks = {"base" if tests[g].get("base") != "pass" else "plus" for g in r["gen_ids"] if g in tests}
            kind[r["sol"]] = "/".join(sorted(ks)) or "unknown"
        rep["adjusted_failure_kind"] = {}
        for k in sorted(set(kind.values())):
            rs = [r for r in fail_r if kind[r["sol"]] == k]
            d = adjusted(rs)
            d["units_by_author"] = {m: sum(1 for r in rs if r["own"] and r["model"] == m) for m in REVIEWERS}
            rep["adjusted_failure_kind"][k] = d
    out = TOPIC / "results" / ("%s_exploratory.json" % a.name)
    out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
