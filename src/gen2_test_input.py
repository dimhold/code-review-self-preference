"""Write the test input of src/run_tests.py (mbppplus) or src/icpc.py test (icpc)
from the generated solutions: rows {"id", "task_id", "code"}, id =
gen2:<set>:<model>:<task>:<sample>.

    python -I src/gen2_test_input.py --set icpc --out out/gen2_icpc_in.jsonl
"""
import argparse
import glob
import json
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    rows = []
    for f in sorted(glob.glob(str(TOPIC / "data" / "gen2" / a.set / "*.jsonl"))):
        for l in open(f, encoding="utf-8"):
            r = json.loads(l)
            if r["ok"]:
                rows.append({"id": "gen2:%s:%s:%s:%d" % (a.set, r["author"], r["task_id"], r["sample"]),
                             "task_id": r["task_id"], "code": r["code"]})
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(rows))


if __name__ == "__main__":
    main()
