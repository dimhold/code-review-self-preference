"""Does the account's user level CLAUDE.md reach the model? A check from token counts.

The file was 0 bytes on 2026-12-19 and 2122 bytes from 2026-12-21 on. The
generation calls of `data/gen/` ran under the same flags before and after
that change, on the same kind of task (MBPP+). If the client put the file
into the context, every call after the change would carry several hundred
more input tokens. This script compares the input tokens per call (input +
cache creation + cache read) by author, day, client version and task list.

    python -I src/usermd_tokens.py results/usermd-token-check.json
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
FILE_EMPTY_UNTIL = "2026-12-20"  # 0 bytes on 2026-12-19, 2122 bytes from 2026-12-21


def task_list(tid):
    if tid.startswith("HumanEval/"):
        return "humaneval"
    pilot = set((TOPIC / "data" / "pilot_tasks.txt").read_text(encoding="utf-8").split())
    return "mbpp_pilot" if tid in pilot else "mbpp_main"


def main(out):
    g = defaultdict(list)
    for f in sorted((TOPIC / "data" / "gen").glob("*.jsonl")):
        for line in f.open(encoding="utf-8"):
            r = json.loads(line)
            u = r.get("usage") or {}
            tot = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens",
                                                "cache_read_input_tokens"))
            if not tot:
                continue
            day = r["at"][:10]
            g[(r["author"], task_list(r["task_id"]), day,
               (r.get("init") or {}).get("claude_code_version"))].append(tot)
    rows = []
    for (author, tl, day, ver), xs in sorted(g.items()):
        rows.append({"author": author, "tasks": tl, "day": day, "client": ver,
                     "user_md": "empty" if day <= FILE_EMPTY_UNTIL else "2122 bytes",
                     "calls": len(xs), "median_input_tokens": st.median(xs),
                     "min": min(xs), "max": max(xs)})
    # the paired contrast: the same author on MBPP+ before and after the change
    contrast = {}
    for author in sorted({r["author"] for r in rows}):
        before = [x for (a, tl, d, v), xs in g.items() if a == author and tl != "humaneval"
                  and d <= FILE_EMPTY_UNTIL for x in xs]
        after = [x for (a, tl, d, v), xs in g.items() if a == author and tl != "humaneval"
                 and d > FILE_EMPTY_UNTIL for x in xs]
        if before and after:
            contrast[author] = {"before_calls": len(before), "after_calls": len(after),
                                "median_after_minus_before": st.median(after) - st.median(before)}
    rep = {"question": "does the user level CLAUDE.md of the account (2122 bytes from 2026-12-21) "
                       "enter the context of a call under the flags of src/cli.py",
           "rows": rows, "mbpp_after_minus_before": contrast}
    Path(out).write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(contrast, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
