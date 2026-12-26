"""Stage 2 task lists for MBPP+ (CRITERIA-STAGE2.md, "Material" and "Pilot").

Runs on the server, where the EvalPlus file of stage 1 is cached. Writes
data/stage2/mbppplus_tasks.jsonl (all 378 MBPP+ v0.2.0 tasks with the
EvalPlus `prompt` and `entry_point`, and `stage1`: whether stage 1 used the
task) and the draws:

  data/stage2/pilot_new.txt   20 of the 154 tasks stage 1 never used
  data/stage2/pilot_old.txt   20 of the 224 tasks stage 1 used
  data/stage2/main_tasks.txt  the other 338 tasks

Both draws use one generator, random.Random(20261225): first .sample(new, 20),
then .sample(old, 20); each list is sorted by task number first.

    XDG_CACHE_HOME=$PWD/cache python src/stage2_tasks.py
"""
import hashlib
import json
import random
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
EVALPLUS = TOPIC / "cache" / "evalplus" / "MbppPlus-v0.2.0.jsonl"
SHA = "b54e762755248ca411b523c917fa9f93c07b5ff2966bf60b3917b853926a3dad"
OUT = TOPIC / "data" / "stage2"


def num(tid):
    return int(tid.split("/")[1])


def main():
    raw = EVALPLUS.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise SystemExit("MBPP+ file differs from stage 1")
    rows = [json.loads(l) for l in raw.decode("utf-8").splitlines() if l.strip()]
    stage1 = {json.loads(l)["task_id"] for l in (TOPIC / "data" / "tasks.jsonl").open(encoding="utf-8")}
    stage1 = {t for t in stage1 if t.startswith("Mbpp/")}
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "mbppplus_tasks.jsonl").open("w", encoding="utf-8", newline="\n") as f:
        for r in sorted(rows, key=lambda r: num(r["task_id"])):
            f.write(json.dumps({"task_id": r["task_id"], "prompt": r["prompt"],
                                "entry_point": r["entry_point"],
                                "stage1": r["task_id"] in stage1}, ensure_ascii=False) + "\n")
    ids = sorted((r["task_id"] for r in rows), key=num)
    new = [t for t in ids if t not in stage1]
    old = [t for t in ids if t in stage1]
    assert len(new) == 154 and len(old) == 224, (len(new), len(old))
    rng = random.Random(20261225)
    pnew = sorted(rng.sample(new, 20), key=num)
    pold = sorted(rng.sample(old, 20), key=num)
    pilot = set(pnew) | set(pold)
    main_ = [t for t in ids if t not in pilot]
    for name, lst in (("pilot_new", pnew), ("pilot_old", pold), ("main_tasks", main_)):
        (OUT / (name + ".txt")).write_text("\n".join(lst) + "\n", encoding="utf-8", newline="\n")
    print("new", len(new), "old", len(old), "main", len(main_))


if __name__ == "__main__":
    main()
