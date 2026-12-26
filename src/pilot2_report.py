"""Stage 2 pilot report: results/s2_pilot.json from the pilot items and
answers (no test, no effect of authorship).

Executed code is counted from the recorded Bash commands with
analyze2.EXEC_RE (science review of stage 2, B2). The first version of this
report (2026-12-25, written inline and not kept) used the `executions`
field of src/review2.py, which also counted `cat solution.py`, and gave 65 of
68 run calls (Sonnet 5.5 82%); `executed_share_old_field` keeps that count.

    python -I src/pilot2_report.py
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import statistics as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from analyze2 import executions  # noqa: E402

TOPIC = HERE.parent
REFUSAL = re.compile(r"\b(I can(?:no|')t help|I won't|I'm not able to)\b", re.I)


def main():
    items = {json.loads(l)["call_id"]: json.loads(l) for l in open(TOPIC / "out" / "s2_pilot_items.jsonl", encoding="utf-8")}
    rows = {}
    retries = 0
    for l in open(TOPIC / "out" / "s2_pilot_answers.jsonl", encoding="utf-8"):
        r = json.loads(l)
        if r["call_id"] in rows:
            retries += 1
        if r.get("ok") and r.get("parsed") or r["call_id"] not in rows:
            rows[r["call_id"]] = r
    ok = [r for r in rows.values() if r.get("ok") and r.get("parsed")]
    vers = Counter()
    for r in ok:
        m = re.search(r"claude_code_version.: .([0-9.]+)", str(r.get("init")))
        vers[m.group(1) if m else None] += 1
    by_cond = {}
    for c in ("read", "run", "label"):
        rs = [r for r in ok if r["cond"] == c]
        ex = [executions(r.get("tools")) for r in rs]
        by_cond[c] = {"n": len(rs), "secs_median": st.median([r["secs"] for r in rs]),
                      "executed_share": round(sum(e > 0 for e in ex) / len(rs), 4),
                      "executed_calls": sum(e > 0 for e in ex),
                      "executed_share_old_field": round(sum((r.get("executions") or 0) > 0 for r in rs) / len(rs), 4)}
    run = [r for r in ok if r["cond"] == "run"]
    byrev = defaultdict(list)
    for r in run:
        byrev[r["model"]].append(executions(r.get("tools")) > 0)
    rep = {"calls": len(rows), "items": len(items), "ok_parsed": len(ok), "retries": retries,
           "wrong_model": sum(1 for r in ok if r.get("model_returned") not in (None, r["model"])),
           "versions": dict(vers), "memory_folder_created": sum(1 for r in ok if r.get("memory_folder_created")),
           "refusal_like": sum(1 for r in ok if REFUSAL.search(r.get("answer") or "")),
           "by_cond": by_cond,
           "executed_by_reviewer_run": {m: {"calls": len(v), "executed": sum(v)} for m, v in sorted(byrev.items())}}
    rep["solutions"] = {}
    for part in ("new", "old"):  # item manifests of src/build_items2.py for the 2 pilot draws
        m = json.loads((TOPIC / "out" / ("s2_pilot_%s_items.manifest.json" % part)).read_text(encoding="utf-8"))
        rep["solutions"]["pilot_" + part] = {k: m[k] for k in ("tasks", "tasks_used", "items", "failing", "passing",
                                                               "failing_seen_stage1", "multi_author", "counts")}
    out = TOPIC / "results" / "s2_pilot.json"
    out.write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
