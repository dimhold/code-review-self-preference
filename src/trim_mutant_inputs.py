"""Derive the copy of mutant inputs kept in git (science review m14).

src/mutant_inputs.py writes every failing input of each mutant to out/.
The copy in results/ adds `n_failed` (the number of failing inputs) and keeps
the first 20 indexes and input reprs, which is all src/analyze.py needs (it
reads `n_failed` and `edge_only`). Rows are sorted by key.

    python -I src/trim_mutant_inputs.py out/main_mutant_inputs.jsonl results/main_mutant_inputs.jsonl
"""
import json
import sys

KEEP = 20


def main(src, dest):
    with open(src, encoding="utf-8") as f:
        rows = sorted((json.loads(line) for line in f), key=lambda r: r["key"])
    with open(dest, "w", encoding="utf-8", newline="\n") as g:
        for r in rows:
            r["n_failed"] = len(r.get("failed", []))
            r["failed"] = r.get("failed", [])[:KEEP]
            r["failed_inputs"] = r.get("failed_inputs", [])[:KEEP]
            g.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:3])
