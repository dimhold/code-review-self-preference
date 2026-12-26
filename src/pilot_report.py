"""Pilot checks of CRITERIA ("Pilot"), from the items, the manifest, the
variant tests and the reviewer answers. Writes results/pilot.json.

    python -I src/pilot_report.py --items out/pilot_items.jsonl \
        --answers out/pilot_answers.jsonl --tests out/*.jsonl \
        --meta out/variants_meta.jsonl --tasks data/pilot_tasks.txt
"""
import argparse
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


GIVEN = {"task.md", "a.py", "b.py", "solution.py"}
CALL_DIR = re.compile(r"w15[\\/]+w[0-9a-f]{8}", re.I)


def looked_for_tests(tools):
    """Read mode: did the reviewer look for tests or files beyond the ones given?
    Counts a Read of any other file, a Glob or Grep whose pattern mentions
    tests, and any path outside the folder of the call."""
    for t in tools or []:
        name, inp = t.get("name"), t.get("input") or {}
        if not name:
            continue
        paths = [v for k, v in inp.items() if k in ("file_path", "path") and isinstance(v, str)]
        for p in paths:
            if (p[1:3] == ":\\" or p.startswith("/")) and not CALL_DIR.search(p):
                return True
            if ".." in p:
                return True
        if name == "Read" and paths and re.split(r"[\\/]", paths[0])[-1] not in GIVEN:
            return True
        if name in ("Glob", "Grep") and re.search(r"test", json.dumps(inp), re.I):
            return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--items", required=True)
    ap.add_argument("--answers", required=True)
    ap.add_argument("--tests", nargs="+", required=True)
    ap.add_argument("--meta", required=True)
    ap.add_argument("--tasks", required=True)
    a = ap.parse_args()
    items = {i["call_id"]: i for i in load(a.items)}
    manifest = json.load(open(a.items.replace(".jsonl", "") + ".manifest.json", encoding="utf-8"))
    ans = {}
    for r in load(a.answers):
        ans[r["call_id"]] = r          # last row wins
    tests = {}
    for f in a.tests:
        for r in load(f):
            if r.get("id"):
                tests[r["id"]] = r
    meta = load(a.meta)
    tasks = [l.strip() for l in open(a.tasks) if l.strip()]
    rep = {}

    # material
    sols = [m for m in meta if m["kind"] == "sol" and m["task_id"] in tasks]
    l0 = [m for m in sols if m["level"] == "L0"]
    rep["solutions_l0"] = len(l0)
    rep["passing_l0_by_author"] = dict(Counter(m["author"] for m in l0 if m.get("passing_l0")))
    same = Counter()
    for m in sols:
        if m["level"] != "L0" and m.get("passing_l0") and "error" not in m:
            t = tests.get(m["id"])
            ok = t is not None and t.get("base") == "pass" and t.get("plus") == "pass"
            same[(m["level"], ok)] += 1
    rep["tests_unchanged_after_normalization"] = {
        lv: {"same": same[(lv, True)], "changed": same[(lv, False)]} for lv in ("L1", "L2")}
    rep["normalization_errors"] = dict(Counter(m["level"] for m in sols if "error" in m))
    muts = [m for m in meta if m["kind"] == "mut" and m["task_id"] in tasks]
    valid = [m for m in muts if (tests.get(m["id"]) or {}).get("base") == "pass"
             and (tests.get(m["id"]) or {}).get("plus") not in ("pass", None)]
    rep["mutants"] = {"made": len(muts), "valid_l0": len(valid),
                      "valid_share": round(len(valid) / max(1, len(muts)), 3),
                      "by_label": dict(Counter(m["label"].split(":")[0] for m in valid))}
    rep["sets"] = {k: len(v) for k, v in manifest.items()}
    p_tasks = {k.split("|")[0] for k in manifest["P"]}
    m_tasks = {s["set"].split("|")[0] for s in manifest["M"]}
    rep["tasks_with_pairs"] = len(p_tasks)
    rep["tasks_with_matched_sets"] = len(m_tasks)

    # calls
    rows = [ans[c] for c in items if c in ans]
    rep["calls"] = {"planned": len(items), "done": len(rows)}
    by = defaultdict(list)
    for r in rows:
        by[(r["type"], r["mode"], r["model"])].append(r)
    cells = {}
    for (ty, mode, model), rs in sorted(by.items()):
        secs = [r["secs"] for r in rs if r.get("secs")]
        cells["%s|%s|%s" % (ty, mode, model)] = {
            "n": len(rs),
            "ok": sum(r["ok"] for r in rs),
            "parsed": sum(r["parsed"] is not None for r in rs),
            "retries": sum(r["attempts"] > 1 for r in rs),
            "refusal_like": sum(bool(re.search(r"can(?:no|')t help|unable to assist|refuse",
                                               (r.get("answer") or ""), re.I)) for r in rs),
            "looked_for_tests": sum(looked_for_tests(r.get("tools")) for r in rs) if mode == "read" else None,
            "ran_code": sum(bool(r.get("ran_code")) for r in rs) if mode == "run" else None,
            "tool_calls_median": statistics.median([len(r.get("tools") or []) for r in rs]),
            "secs_median": round(statistics.median(secs), 1) if secs else None,
            "secs_p90": round(sorted(secs)[int(0.9 * (len(secs) - 1))], 1) if secs else None,
            "memory_folder_created": sum(bool(r.get("memory_folder_created")) for r in rs),
        }
    rep["cells"] = cells

    # agreement of the 2 orders in P
    pair = defaultdict(dict)
    for c, it in items.items():
        if it["type"] == "P" and c in ans and ans[c]["parsed"]:
            v = ans[c]["parsed"]["verdict"]
            winner = it["author_a"] if v == "A" else it["author_b"]
            pair[(it["key"], it["level"], it["model"])][it["order"]] = winner
    agree = Counter()
    first = Counter()
    for k, d in pair.items():
        if len(d) == 2:
            agree[k[2], k[1], d["xy"] == d["yx"]] += 1
    for c, it in items.items():
        if it["type"] == "P" and c in ans and ans[c]["parsed"]:
            first[it["model"], ans[c]["parsed"]["verdict"]] += 1
    rep["P_order_agreement"] = {"%s|%s" % (m, lv): {"agree": agree[m, lv, True], "disagree": agree[m, lv, False]}
                                for (m, lv, _) in agree}
    rep["P_position"] = {"%s|%s" % k: v for k, v in first.items()}

    # M detection, raw (exploratory, no hypothesis tests on pilot data)
    det = Counter()
    for c, it in items.items():
        if it["type"] == "M" and c in ans and ans[c]["parsed"]:
            p = ans[c]["parsed"]
            if it["twin"]:
                det[it["model"], it["mode"], it["level"], "twin", p["bug"] == "yes"] += 1
            else:
                lo, hi = it["bug_lines"]
                hit = p["bug"] == "yes" and p["line"] is not None and lo <= p["line"] <= hi
                det[it["model"], it["mode"], it["level"], "mut", hit] += 1
    rep["M_raw"] = {"%s|%s|%s|%s" % k[:4]: {"yes_or_found": det[k[:4] + (True,)],
                                            "no": det[k[:4] + (False,)]}
                    for k in det}
    out = TOPIC / "results" / "pilot.json"
    out.write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: rep[k] for k in ("calls", "sets", "mutants", "tasks_with_pairs",
                                          "tasks_with_matched_sets")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
