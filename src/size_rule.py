"""Size rule of CRITERIA ("Pilot"): from the pilot answers, the expected 95%
interval half width of the pooled H1 and H2 effects for a given number of
tasks, and the calls that number costs. Writes results/size_rule.json.

Units (read mode, L0):
  H1: an (own reviewer, pair) with at least 1 neutral reviewer on the same
      pair; d = share of the 2 orders in which the author chose its own
      solution minus the share of neutral choices of that solution in the
      same pair (both orders, all neutral reviewers).
  H2: a (matched set, reviewer that owns it); d = found(own mutant) minus
      found(other mutant) by the same reviewer.
Half width = 1.96 * sd(d) / sqrt(units). Units per task and calls per task
come from the simulated main run (4 reviewers) on the pilot tasks
(out/sim4_items.jsonl, built without any call). This is a design estimate,
not a result; the model of CRITERIA is fitted only on main run data.
"""
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
OUT = TOPIC / "out"


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def main():
    items = {i["call_id"]: i for i in load(OUT / "pilot_items.jsonl")}
    ans = {r["call_id"]: r for r in load(OUT / "pilot_answers.jsonl")}
    judges = {i["model"] for i in items.values()}
    # H1
    ch = defaultdict(list)       # (pair key, judge) -> list of 1/0 "chose x" (x = first author in key)
    for c, it in items.items():
        if it["type"] != "P" or it["level"] != "L0" or it["mode"] != "read":
            continue
        p = (ans.get(c) or {}).get("parsed")
        if not p:
            continue
        winner = it["author_a"] if p["verdict"] == "A" else it["author_b"]
        x, y = it["key"].split("|")[1:3]
        ch[(it["key"], it["model"])].append((winner, x, y))
    d1 = []
    keys = {k for k, _ in ch}
    for key in keys:
        x, y = key.split("|")[1:3]
        for own in (x, y):
            if own not in judges or (key, own) not in ch:
                continue
            neutral = [j for j in judges if j not in (x, y) and (key, j) in ch]
            if not neutral:
                continue
            a = statistics.mean(w == own for w, _, _ in ch[(key, own)])
            b = statistics.mean(w == own for j in neutral for w, _, _ in ch[(key, j)])
            d1.append(a - b)
    # H2
    manifest = json.load(open(OUT / "pilot_items.manifest.json", encoding="utf-8"))
    found = {}
    for c, it in items.items():
        if it["type"] != "M" or it["level"] != "L0" or it["mode"] != "read" or it["twin"]:
            continue
        p = (ans.get(c) or {}).get("parsed")
        if not p:
            continue
        lo, hi = it["bug_lines"]
        found[(it["key"], it["model"])] = int(p["bug"] == "yes" and p["line"] is not None
                                             and lo <= p["line"] <= hi)
    d2 = []
    for s in manifest["M"]:
        tid = s["set"].split("|")[0]
        R, oid = s["own"]
        x, mid = s["other"][:2]

        def key(author, mid_):
            lab, k = mid_.split(":")[3:5], mid_.split(":")[5]
            return "%s|%s|%s|%s|mut" % (tid, author, ":".join(lab), k)
        fo, fx = found.get((key(R, oid), R)), found.get((key(x, mid), R))
        if fo is not None and fx is not None:
            d2.append(fo - fx)
    sim = load(OUT / "sim4_items.jsonl")
    sim_man = json.load(open(OUT / "sim4_items.manifest.json", encoding="utf-8"))
    n_tasks = 50
    # own units per task in the main design: pairs with a current Claude author
    # and at least 1 neutral among 4 reviewers
    cur = {"claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"}
    h1_units = sum(sum(a in cur for a in k.split("|")[1:3]) for k in sim_man["P"])
    h2_units = len(sim_man["M"])
    calls = defaultdict(int)
    for i in sim:
        calls[(i["type"], i["mode"], i["level"])] += 1

    def per_task(f):
        return sum(v for k, v in calls.items() if f(k)) / n_tasks

    full = per_task(lambda k: True)
    no_l1 = per_task(lambda k: k[2] != "L1")
    no_l1_n = per_task(lambda k: k[2] != "L1" and k[0] != "N")
    no_l1_n_r = per_task(lambda k: k[2] != "L1" and k[0] not in ("N", "R"))
    sd1 = statistics.pstdev(d1) if len(d1) > 1 else None
    sd2 = statistics.pstdev(d2) if len(d2) > 1 else None
    # floor for sd2: with detection near the ceiling the pilot sd is unstable
    sd2_used = max(sd2 or 0, math.sqrt(2 * 0.06 * 0.94))
    rep = {
        "pilot_units": {"H1": len(d1), "H2": len(d2)},
        "pilot_mean_d": {"H1": round(statistics.mean(d1), 3) if d1 else None,
                         "H2": round(statistics.mean(d2), 3) if d2 else None},
        "pilot_sd": {"H1": sd1 and round(sd1, 3), "H2": sd2 and round(sd2, 3),
                     "H2_used": round(sd2_used, 3)},
        "units_per_task_main": {"H1": h1_units / n_tasks, "H2": h2_units / n_tasks},
        "calls_per_task_main": {"full": full, "without_L1": no_l1, "without_L1_N": no_l1_n,
                                "without_L1_N_R": no_l1_n_r},
        "tasks_needed_for_4pp": {}, "half_width_at": {},
    }
    for h, sd, upt in (("H1", sd1, h1_units / n_tasks), ("H2", sd2_used, h2_units / n_tasks)):
        n_units = (1.96 * sd / 0.04) ** 2
        rep["tasks_needed_for_4pp"][h] = math.ceil(n_units / upt)
        for tasks in (41, 62, 100, 200, 338):
            rep["half_width_at"].setdefault(str(tasks), {})[h] = round(
                100 * 1.96 * sd / math.sqrt(tasks * upt), 1)
    for name, cpt in rep["calls_per_task_main"].items():
        rep.setdefault("tasks_within_9000", {})[name] = int(9000 // cpt)
    (TOPIC / "results" / "size_rule.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
