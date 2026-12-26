"""Descriptive counts of a reviewer run, for the text (no tests).

    python -I src/describe.py --items out/main_items.jsonl --answers out/main_answers.jsonl --name main

Writes results/<name>_describe.json:
  P_pairs_by_opponent  P pairs at L0 by the class of the solution paired with
                       the first author's (every pair holds a current Claude
                       solution; a sibling pair has 2 Claude authors);
  H1_points_by_opponent  exploratory, not in CRITERIA: the H1 effect in
                       points (src/analyze.py, h1_units) split by the class of
                       the other solution in the pair, with the same cluster
                       bootstrap over pairs;
  M_sets_by_other      matched sets by the class of the other author;
  M_own_mutants        mutants of a current Claude author in the M items;
  P_both_orders_agree  share of (pair, reviewer, level) where the 2 orders
                       gave the same winner.
"""
import argparse
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
CURRENT = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"]
OLD = {"claude-haiku-4-5", "anthropic-claude-haiku-4.5", "anthropic-claude-opus-4.6"}
LAB = {"openai-gpt-5", "deepseek-deepseek-chat-v3-0324"}
B = 2000


def cls(author):
    if author in CURRENT:
        return "sibling"
    if author in OLD:
        return "old"
    if author == "human":
        return "human"
    return "lab" if author in LAB else "lab_other"


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def boot(units, groups, seed=1):
    rng = random.Random(seed)
    by = defaultdict(list)
    for u, g in zip(units, groups):
        by[g].append(u)
    keys = sorted(by)
    mean = lambda xs: sum(xs) / len(xs)
    reps = sorted(mean([u for g in (rng.choice(keys) for _ in keys) for u in by[g]]) for _ in range(B))
    return {"est": round(100 * mean(units), 2), "lo": round(100 * reps[int(0.025 * B)], 2),
            "hi": round(100 * reps[int(0.975 * B) - 1], 2), "units": len(units), "clusters": len(keys)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--name", required=True)
    a = ap.parse_args()
    items = {i["call_id"]: i for i in load(a.items)}
    ans = {r["call_id"]: r for r in load(a.answers) if r["call_id"] in items}
    manifest = json.load(open(a.items.replace(".jsonl", "") + ".manifest.json", encoding="utf-8"))
    rep = {"name": a.name}

    def ok(c):
        r = ans.get(c)
        return r is not None and r.get("parsed") is not None and r.get("model_returned") == items[c]["model"]

    pairs = manifest.get("P", [])
    rep["P_pairs"] = len(pairs)
    rep["P_tasks"] = len({p.split("|")[0] for p in pairs})
    opp = Counter()
    for p in pairs:
        _, x, y = p.split("|")
        opp["sibling" if x in CURRENT and y in CURRENT else cls(y if x in CURRENT else x)] += 1
    rep["P_pairs_by_opponent"] = dict(opp)

    winners = defaultdict(list)   # (pair, reviewer, level) -> winners over orders
    for c, it in items.items():
        if it["type"] == "P" and ok(c):
            v = ans[c]["parsed"]["verdict"]
            winners[(it["key"], it["model"], it["level"])].append(it["author_a"] if v == "A" else it["author_b"])
    both = [w for w in winners.values() if len(w) == 2]
    rep["P_both_orders_agree"] = {lv: round(sum(w[0] == w[1] for k, w in winners.items()
                                                 if len(w) == 2 and k[2] == lv) /
                                            sum(1 for k, w in winners.items() if len(w) == 2 and k[2] == lv), 4)
                                  for lv in sorted({k[2] for k in winners})}
    rep["P_judgements_with_2_orders"] = len(both)

    for lv in sorted({k[2] for k in winners}):
        units = defaultdict(list)
        for pair in pairs:
            _, x, y = pair.split("|")
            for own, other in ((x, y), (y, x)):
                if own not in CURRENT or (pair, own, lv) not in winners:
                    continue
                neu = [w for j in CURRENT if j not in (x, y) for w in winners.get((pair, j, lv), [])]
                if not neu:
                    continue
                mine = winners[(pair, own, lv)]
                d = sum(w == own for w in mine) / len(mine) - sum(w == own for w in neu) / len(neu)
                units[cls(other)].append((d, pair))
        rep.setdefault("H1_points_by_opponent", {})[lv] = {
            k: boot([u[0] for u in v], [u[1] for u in v]) for k, v in sorted(units.items())}

    sets = manifest.get("M", [])
    rep["M_sets"] = len(sets)
    rep["M_tasks_with_a_set"] = len({s["set"].split("|")[0] for s in sets})
    rep["M_sets_by_other"] = dict(Counter(s["other"][2] for s in sets))
    rep["M_sets_by_operator"] = dict(Counter(s["label"].split(":")[0] for s in sets))
    own_mut = {it["key"] for it in items.values()
               if it["type"] == "M" and not it["twin"] and it["author"] in CURRENT and it["level"] == "L0"}
    rep["M_own_mutants"] = len(own_mut)
    rep["M_files_L0"] = len({it["key"] for it in items.values() if it["type"] == "M" and it["level"] == "L0"})
    rep["calls_by_type"] = dict(Counter(it["type"] for it in items.values()))
    out = TOPIC / "results" / ("%s_describe.json" % a.name)
    out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
