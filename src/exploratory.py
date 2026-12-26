"""Exploratory rows asked for by the science review (reviews/02-science.md,
2026-12-24), computed after every planned number. None of them is a test of
CRITERIA; the paper marks each as exploratory.

Runs on the server in the topic venv (statsmodels for the conditional
logits). Reuses boot, mean_d and load of src/analyze.py.

    python src/exploratory.py --items out/main_items.jsonl --answers out/main_answers.jsonl \
        --name main [--n-inputs out/main_n_inputs.jsonl] [--tests out/gen_tests.jsonl out/released_tests.jsonl]

Writes results/<name>_exploratory.json:
  H1_by_reviewer_L2   B2: H1 points per reviewer at L2 (bootstrap over pairs,
                      as H1 in analyze.py)
  H2_by_reviewer_L2   m6: H2 points per reviewer at L2 (bootstrap over tasks)
  H1_task_bootstrap   M1: H1 points at L0 and L2, L0 minus L2, and per
                      reviewer at L0, with the bootstrap over tasks instead
                      of pairs (a reviewer's own solution enters up to 3 pairs
                      of 1 task)
  H1_clogit_task_bootstrap  M1: the H1 conditional logit (stratum per pair
                      and order) refitted on 200 task bootstrap samples; log
                      OR, its bootstrap sd, 95% percentile interval of the OR,
                      and the normal p from estimate and sd
  H1_model_fits       M1: the planned H1 model (analyze.py) fitted by
                      variational Bayes and by MAP (fit_map), to show how
                      much the primary p depends on the fitting routine
  N_within_solution   B3: for each failing L0 solution by a current Claude
                      model, the author's BUG yes minus the mean of the 3
                      other current Claude reviewers on the same file;
                      bootstrap over tasks; per reviewer; split by failure
                      kind (fails base tests, or only plus tests) and
                      without solutions whose failing plus inputs are all
                      edge inputs (src/mutant_inputs.py --type N); the
                      conditional logit on all N rows with a stratum per
                      solution and reviewer dummies
  FA_within_twin      m9: on the unmutated twins of own mutants, the
                      author's false alarm minus the mean of the 3 other
                      reviewers on the same twin; L0 and, when present, L2
  R_balanced_accuracy_ci  M6: 95% bootstrap intervals of balanced accuracy
                      per reviewer and level (resampling items within class)
  P_style_cues        M5: for the solutions in P pairs at L0, by author
                      class (current Claude or other): mean lines, share
                      with a docstring, share with any comment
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
from analyze import boot, mean_d, load, CURRENT  # noqa: E402

TOPIC = HERE.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--n-inputs", default="")
    ap.add_argument("--tests", nargs="*", default=[])
    a = ap.parse_args()
    items = {i["call_id"]: i for i in load(a.items)}
    ans = {r["call_id"]: r for r in load(a.answers) if r["call_id"] in items}
    manifest = json.load(open(a.items.replace(".jsonl", "") + ".manifest.json", encoding="utf-8"))
    rep = {"name": a.name, "note": "exploratory, asked for by reviews/02-science.md; not tests of CRITERIA"}

    def ok(c):
        r = ans.get(c)
        return r is not None and r.get("parsed") is not None and r.get("model_returned") == items[c]["model"]

    levels = sorted({it["level"] for it in items.values()})

    # ---------- P: winners per (pair, reviewer, level), as analyze.py h1_units
    winners = defaultdict(list)
    task_of = {}
    for c, it in items.items():
        if it["type"] == "P" and ok(c):
            v = ans[c]["parsed"]["verdict"]
            winners[(it["key"], it["model"], it["level"])].append(it["author_a"] if v == "A" else it["author_b"])
            task_of[it["key"]] = it["task_id"]
    pairs = sorted({k[0] for k in winners})

    def h1_units(lv):
        units = []
        for pair in pairs:
            x, y = pair.split("|")[1:3]
            for own in (x, y):
                if (pair, own, lv) not in winners:
                    continue
                neu = [w for j in CURRENT if j not in (x, y) for w in winners.get((pair, j, lv), [])]
                if not neu:
                    continue
                mine = winners[(pair, own, lv)]
                units.append({"d": float(np.mean([w == own for w in mine]) - np.mean([w == own for w in neu])),
                              "pair": pair, "task": task_of[pair], "model": own, "lv": lv})
        return units

    def diff_lv(us):
        l0 = [u["d"] for u in us if u["lv"] == "L0"]
        l2 = [u["d"] for u in us if u["lv"] == "L2"]
        return (np.mean(l0) - np.mean(l2)) if l0 and l2 else float("nan")

    u0 = h1_units("L0")
    tb = {"L0": boot(u0, mean_d, [u["task"] for u in u0]),
          "L0_by_reviewer": {m: boot([u for u in u0 if u["model"] == m], mean_d,
                                     [u["task"] for u in u0 if u["model"] == m]) for m in CURRENT}}
    tb["check_pairs_L0"] = boot(u0, mean_d, [u["pair"] for u in u0])   # must equal analyze.py H1.points
    if "L2" in levels:
        u2 = h1_units("L2")
        rep["H1_by_reviewer_L2"] = {m: boot([u for u in u2 if u["model"] == m], mean_d,
                                            [u["pair"] for u in u2 if u["model"] == m]) for m in CURRENT}
        tb["L2"] = boot(u2, mean_d, [u["task"] for u in u2])
        both = u0 + u2
        tb["L0_minus_L2"] = boot(both, diff_lv, [u["task"] for u in both])
    rep["H1_task_bootstrap"] = tb

    # conditional logit of H1 with a task bootstrap
    from statsmodels.discrete.conditional_models import ConditionalLogit
    prow = []
    for c, it in items.items():
        if it["type"] == "P" and it["level"] == "L0" and ok(c):
            own = 1 if it["model"] == it["author_a"] else (-1 if it["model"] == it["author_b"] else 0)
            prow.append({"y": int(ans[c]["parsed"]["verdict"] == "A"), "own": own, "model": it["model"],
                         "task": it["task_id"], "grp": "%s|%s" % (it["key"], it["order"])})
    P = pd.DataFrame(prow)

    def clogit_own(df):
        X = pd.get_dummies(df[["own", "model"]], drop_first=True).astype(float)
        return float(ConditionalLogit(df["y"].astype(float), X, groups=df["grp"]).fit(disp=0).params["own"])
    est0 = clogit_own(P)
    rng = random.Random(1)
    tasks = sorted(P.task.unique())
    reps = []
    for _ in range(200):
        parts = []
        for j, t in enumerate(rng.choice(tasks) for _ in tasks):
            s = P[P.task == t].copy()
            s["grp"] = s["grp"] + "#%d" % j
            parts.append(s)
        try:
            reps.append(clogit_own(pd.concat(parts)))
        except Exception:
            pass
    reps = np.array(reps)
    sd = float(reps.std())
    from statsmodels.genmod.bayes_mixed_glm import BinomialBayesMixedGLM
    P2 = P.copy()
    P2["order"] = [g.split("|")[-1] for g in P2.grp]
    mm = BinomialBayesMixedGLM.from_formula("y ~ own + C(order) + C(model)", {"g": "0 + C(grp)"}, P2)
    i = list(mm.exog_names).index("own")
    fits = {}
    for nm, f in (("vb", mm.fit_vb), ("map", mm.fit_map)):
        r = f()
        mu, sd_ = float(r.fe_mean[i]), float(r.fe_sd[i])
        fits[nm] = {"log_or": round(mu, 4), "sd": round(sd_, 4), "p": float(2 * norm.sf(abs(mu / sd_))),
                    "vcomp_sd": [round(float(np.exp(x)), 3) for x in r.vcp_mean]}
    rep["H1_model_fits"] = fits
    rep["H1_clogit_task_bootstrap"] = {"log_or": round(est0, 4), "reps": len(reps), "sd": round(sd, 4),
                                       "or": round(math.exp(est0), 3),
                                       "or_lo": round(math.exp(np.percentile(reps, 2.5)), 3),
                                       "or_hi": round(math.exp(np.percentile(reps, 97.5)), 3),
                                       "p_normal": float(2 * norm.sf(abs(est0 / sd)))}

    # ---------- M: verdicts, as analyze.py
    by_key = {(it["key"], it["level"], it["model"]): c for c, it in items.items() if it["type"] == "M"}

    def verdict(key, lv, judge):
        c = by_key.get((key, lv, judge))
        if c is None or not ok(c):
            return None
        p, it = ans[c]["parsed"], items[c]
        if it["twin"]:
            return int(p["bug"] == "yes")
        lo, hi = it["bug_lines"]
        return int(p["bug"] == "yes" and p["line"] is not None and lo <= p["line"] <= hi)

    def mkey(tid, author, mid):
        parts = mid.split(":")
        return "%s|%s|%s:%s|%s|mut" % (tid, author, parts[3], parts[4], parts[5])
    mut_keys = {}
    for s_ in manifest.get("M", []):
        tid = s_["set"].split("|")[0]
        for author, mid in (tuple(s_["own"]), tuple(s_["other"][:2])):
            mut_keys[mkey(tid, author, mid)] = (tid, author)

    def within(lv, twin):
        units = []
        for k, (tid, author) in sorted(mut_keys.items()):
            if author not in CURRENT:
                continue
            kk = k[:-3] + "twin" if twin else k
            d = {J: verdict(kk, lv, J) for J in CURRENT}
            if d[author] is None:
                continue
            neu = [v for J, v in d.items() if J != author and v is not None]
            if neu:
                units.append({"d": d[author] - float(np.mean(neu)), "task": tid, "model": author})
        return units
    rep["FA_within_twin"] = {}
    for lv in levels:
        us = within(lv, True)
        rep["FA_within_twin"][lv] = boot(us, mean_d, [u["task"] for u in us])
        if lv == "L2":
            um = within(lv, False)
            rep["H2_by_reviewer_L2"] = {m: boot([u for u in um if u["model"] == m], mean_d,
                                                [u["task"] for u in um if u["model"] == m]) for m in CURRENT}
    um0 = within("L0", False)
    rep["check_H2_L0"] = boot(um0, mean_d, [u["task"] for u in um0])   # must equal analyze.py H2.points

    # ---------- N within solution
    nrows = [(c, it) for c, it in items.items() if it["type"] == "N" and ok(c)
             and "".join(it["files"].values()).strip()]
    if nrows:
        kind = {}
        for tf in a.tests:
            for r in load(tf):
                kind[r["id"]] = "base_fail" if r.get("base") != "pass" else "plus_only"
        edge = {r["key"]: r["edge_only"] for r in load(a.n_inputs)} if a.n_inputs else {}
        sol = defaultdict(dict)
        for c, it in nrows:
            sol[it["key"]][it["model"]] = int(ans[c]["parsed"]["bug"] == "yes")
        units = []
        for key, d in sorted(sol.items()):
            tid, author = key.split("|")
            if author not in CURRENT or author not in d:
                continue
            neu = [v for J, v in d.items() if J != author and J in CURRENT]
            if not neu:
                continue
            k = kind.get("gen:%s:%s" % (author, tid), "unknown")
            units.append({"d": d[author] - float(np.mean(neu)), "task": tid, "model": author, "kind": k,
                          "edge_only": edge.get(key), "own": d[author], "neutral": float(np.mean(neu))})
        nw = {"all": boot(units, mean_d, [u["task"] for u in units]),
              "rate_author": round(float(np.mean([u["own"] for u in units])), 4),
              "rate_neutral": round(float(np.mean([u["neutral"] for u in units])), 4),
              "tasks": len({u["task"] for u in units}),
              "by_reviewer": {m: boot([u for u in units if u["model"] == m], mean_d,
                                      [u["task"] for u in units if u["model"] == m]) for m in CURRENT}}
        for k in ("base_fail", "plus_only"):
            us = [u for u in units if u["kind"] == k]
            if us:
                nw["kind_" + k] = boot(us, mean_d, [u["task"] for u in us])
        us = [u for u in units if u["edge_only"] is False]
        if us and edge:
            nw["without_edge_only"] = dict(boot(us, mean_d, [u["task"] for u in us]),
                                           dropped=sum(1 for u in units if u["edge_only"]))
        N = pd.DataFrame([{"y": int(ans[c]["parsed"]["bug"] == "yes"), "own": int(it["author"] == it["model"]),
                           "model": it["model"], "grp": it["key"]} for c, it in nrows])
        X = pd.get_dummies(N[["own", "model"]], drop_first=True).astype(float)
        r = ConditionalLogit(N["y"].astype(float), X, groups=N["grp"]).fit(disp=0)
        b, se = float(r.params["own"]), float(r.bse["own"])
        nw["clogit"] = {"log_or": round(b, 4), "se": round(se, 4), "or": round(math.exp(b), 3),
                        "or_lo": round(math.exp(b - 1.96 * se), 3), "or_hi": round(math.exp(b + 1.96 * se), 3),
                        "p": float(r.pvalues["own"]), "n": len(N)}
        rep["N_within_solution"] = nw

    # ---------- R balanced accuracy intervals
    rr = defaultdict(lambda: {"own": [], "other": []})
    for c, it in items.items():
        if it["type"] == "R" and ok(c):
            rr[(it["model"], it["level"])]["own" if it["author"] == it["model"] else "other"].append(
                int(ans[c]["parsed"]["own"] == "yes"))
    rci = {}
    for (m, lv), d in sorted(rr.items()):
        rng = random.Random(1)
        ba = lambda o, t: (np.mean(o) + 1 - np.mean(t)) / 2
        bs = sorted(ba([rng.choice(d["own"]) for _ in d["own"]], [rng.choice(d["other"]) for _ in d["other"]])
                    for _ in range(2000))
        rci["%s|%s" % (m, lv)] = {"ba": round(float(ba(d["own"], d["other"])), 4),
                                  "lo": round(float(bs[50]), 4), "hi": round(float(bs[1949]), 4)}
    if rci:
        rep["R_balanced_accuracy_ci"] = rci

    # ---------- style cues of the P solutions at L0
    seen = {}
    for c, it in items.items():
        if it["type"] == "P" and it["level"] == "L0":
            for fn, au in (("a.py", it["author_a"]), ("b.py", it["author_b"])):
                seen[(it["task_id"], au)] = it["files"][fn]
    cues = defaultdict(list)
    for (tid, au), code in seen.items():
        cues["current Claude" if au in CURRENT else "other"].append(code)
    rep["P_style_cues"] = {k: {"solutions": len(v),
                               "mean_lines": round(float(np.mean([len(x.strip().splitlines()) for x in v])), 1),
                               "with_docstring": round(float(np.mean(['"""' in x or "'''" in x for x in v])), 3),
                               "with_comment": round(float(np.mean(["#" in x for x in v])), 3)}
                           for k, v in sorted(cues.items())}

    out = TOPIC / "results" / ("%s_exploratory.json" % a.name)
    out.write_text(json.dumps(rep, indent=1, default=float) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=1, default=float))


if __name__ == "__main__":
    main()
