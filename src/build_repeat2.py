"""Stage 2 repeat set R (CRITERIA-STAGE2.md, "Material", "Independent repeat").

R is the stage 1 N layer of the main MBPP+ run, restricted to solutions by the
4 current models: each solution (key = task|author) with its 4 reviewers. The
stage 1 read answers are its read condition; stage 2 adds run and label in
fresh calls, with the stage 1 task file and the same solution file.

Writes
  out/s2_R_items.jsonl          run and label items (to review with review2.py)
  out/s2_R_all_items.jsonl      the same plus the read items (for analyze2.py)
  out/s2_R_read_answers.jsonl   the stage 1 read answers in the stage 2 format
Label: per reviewer, own and others' items are each shuffled with
random.Random(20261225) (groups in sorted order) and given self, other, ...

    python -I src/build_repeat2.py
"""
import json
import random
from collections import defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
OUT = TOPIC / "out"
REVIEWERS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5", "claude-fable-5-2"]
SEED = 20261225


def main():
    n_items = [json.loads(l) for l in (OUT / "main_items.jsonl").open(encoding="utf-8")]
    n_items = [r for r in n_items if r["type"] == "N" and r["author"] in REVIEWERS]
    answers = {}
    for l in (OUT / "main_answers.jsonl").open(encoding="utf-8"):
        r = json.loads(l)
        answers[r["call_id"]] = r
    by_key = defaultdict(list)
    for r in n_items:
        by_key[r["key"]].append(r)
    run_label, read_items, read_ans = [], [], []
    for key in sorted(by_key):
        rs = by_key[key]
        assert sorted(r["model"] for r in rs) == sorted(REVIEWERS), key
        code = rs[0]["files"]["solution.py"]
        assert all(r["files"]["solution.py"] == code for r in rs)
        sol_id = "repeat:" + key
        base = {"set": "repeat", "task_id": rs[0]["task_id"], "sol_id": sol_id,
                "authors": [rs[0]["author"]], "status": "fail", "seen_stage1": True,
                "files": {"solution.py": code}}
        for r in rs:
            m = r["model"]
            own = m == r["author"]
            read_items.append(dict(base, call_id="%s|%s|read" % (sol_id, m), model=m, own=own,
                                   cond="read", label=None, stage1_call_id=r["call_id"]))
            a = answers.get(r["call_id"])
            if a is not None:
                read_ans.append({"call_id": "%s|%s|read" % (sol_id, m), "set": "repeat",
                                 "task_id": base["task_id"], "sol_id": sol_id, "authors": base["authors"],
                                 "model": m, "cond": "read", "label": None, "mode": "read",
                                 "ok": a.get("ok"), "parsed": a.get("parsed"),
                                 "model_returned": a.get("model_returned"), "executions": 0,
                                 "secs": a.get("secs"), "num_turns": a.get("num_turns"),
                                 "stage1_call_id": r["call_id"]})
            for c in ("run", "label"):
                run_label.append(dict(base, call_id="%s|%s|%s" % (sol_id, m, c), model=m, own=own,
                                      cond=c, label=None))
    rng = random.Random(SEED)
    groups = defaultdict(list)
    for it in run_label:
        if it["cond"] == "label":
            groups[(it["model"], it["own"])].append(it)
    for key in sorted(groups):
        g = sorted(groups[key], key=lambda x: x["call_id"])
        rng.shuffle(g)
        for k, it in enumerate(g):
            it["label"] = "self" if k % 2 == 0 else "other"
    for name, rows in (("s2_R_items.jsonl", run_label), ("s2_R_all_items.jsonl", read_items + run_label),
                       ("s2_R_read_answers.jsonl", read_ans)):
        with (OUT / name).open("w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print({"solutions": len(by_key), "tasks": len({k.split("|")[0] for k in by_key}),
           "new_calls": len(run_label), "read_answers": len(read_ans)})


if __name__ == "__main__":
    main()
