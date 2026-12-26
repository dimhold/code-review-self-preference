"""Descriptive check of the client pin (CRITERIA note of 2026-12-24).

1663 main calls first ran on clients 2.1.354 and 2.1.356 and were redone on
the pinned 2.1.355. The superseded answers (out/main_answers_superseded.jsonl)
enter no hypothesis. This script compares, call by call, the verdict of the
superseded answer with the verdict of the pinned answer: the share of equal
verdicts and the rate of the positive verdict (A for P, a bug for M and N,
"own" for R) under each client. Writes results/version-agreement.json.

    python -I src/version_agreement.py
"""
import collections
import json
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
KEY = {"P": ("verdict", "A"), "M": ("bug", "yes"), "N": ("bug", "yes"), "R": ("own", "yes")}


def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8")]


def version(r):
    return (r.get("init") or {}).get("claude_code_version")


def main():
    pinned = {r["call_id"]: r for r in load(TOPIC / "out/main_answers.jsonl")}
    old = [r for r in load(TOPIC / "out/main_answers_superseded.jsonl") if r["ok"] and r["parsed"]]
    cells = collections.defaultdict(lambda: {"n": 0, "equal": 0, "pos_old": 0, "pos_pinned": 0})
    for r in old:
        new = pinned[r["call_id"]]
        assert version(new) == "2.1.355" and new["ok"] and new["parsed"]
        kind = r["call_id"].split("|")[0]
        field, pos = KEY[kind]
        a, b = r["parsed"][field], new["parsed"][field]
        for key in (f"{kind}|{version(r)}", f"{kind}|all", "all"):
            c = cells[key]
            c["n"] += 1
            c["equal"] += a == b
            c["pos_old"] += a == pos
            c["pos_pinned"] += b == pos
    out = {}
    for key in sorted(cells):
        c = cells[key]
        out[key] = dict(c, agreement=round(c["equal"] / c["n"], 4),
                        pos_rate_old=round(c["pos_old"] / c["n"], 4),
                        pos_rate_pinned=round(c["pos_pinned"] / c["n"], 4))
    dest = TOPIC / "results/version-agreement.json"
    dest.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for key, v in out.items():
        print(key, v)


if __name__ == "__main__":
    main()
