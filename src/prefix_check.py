"""Cached prefix of reviewer calls, by run (science review M3, 2026-12-24).

The cached part of the input (`usage.cache_read_input_tokens`) of a read mode
call holds the system prompt, the tool list and whatever the client adds
from user files. The pilot ran on 2026-12-19, with the account's user level
`CLAUDE.md` empty, on client 2.1.353; the main run and the repeat ran with
that file at 2122 bytes, on 2.1.355. If the file reached the model, the
prefix of the same model and item type would grow by several hundred tokens
between the pilot and the later runs. Haiku 5.5 and Sonnet 5.5 are the only
reviewers of the pilot.

    python -I src/prefix_check.py

The cached prefix holds the system prompt and the tool list only. A user
level file could also travel with the first user message, which is counted
in `cache_creation_input_tokens` together with what the reviewer read. So
the uncached part is checked as well (science review round 2, New 2): per
model and item type, `cache_creation_input_tokens` is regressed on the
characters of the tool results of the call, fitted on the main run, and the
median residual of the pilot is subtracted from that of the main run and of
the repeat. A file of 2122 bytes would add several hundred tokens.

Writes results/prefix-check.json: min, median and max of the cached prefix
per run, model and item type, the median difference to the pilot, and under
"uncached" the residual differences.
"""
import json
from collections import defaultdict
from pathlib import Path
from statistics import median

TOPIC = Path(__file__).resolve().parent.parent
RUNS = [("pilot", "out/pilot_answers.jsonl"), ("main", "out/main_answers.jsonl"),
        ("repeat", "out/repeat_answers.jsonl")]


def read_chars(r):
    return sum(len(str(t.get("content", ""))) for t in (r.get("tools") or []) if "result_for" in t)


def uncached():
    rows = defaultdict(list)
    for run, p in RUNS:
        for line in open(TOPIC / p, encoding="utf-8"):
            r = json.loads(line)
            if not (r.get("ok") and r.get("mode") == "read" and r.get("usage")):
                continue
            if r["model"] not in ("claude-haiku-5-5", "claude-sonnet-5-5"):
                continue
            rows[(r["model"], r["type"])].append((run, read_chars(r), r["usage"].get("cache_creation_input_tokens", 0)))
    res = {}
    for (m, t), v in sorted(rows.items()):
        fit = [x for x in v if x[0] == "main"]
        mx = sum(x[1] for x in fit) / len(fit)
        my = sum(x[2] for x in fit) / len(fit)
        b = sum((x[1] - mx) * (x[2] - my) for x in fit) / sum((x[1] - mx) ** 2 for x in fit)
        a = my - b * mx
        med = {run: median([x[2] - a - b * x[1] for x in v if x[0] == run]) for run in ("pilot", "main", "repeat")
               if any(x[0] == run for x in v)}
        e = {"slope_tokens_per_char": round(b, 4), "calls": {run: sum(x[0] == run for x in v) for run in med}}
        for run in ("main", "repeat"):
            if run in med and "pilot" in med:
                e["%s_minus_pilot" % run] = round(med[run] - med["pilot"], 1)
        res["%s|%s" % (m, t)] = e
    return res


def main():
    cells = defaultdict(list)
    for run, p in RUNS:
        for line in open(TOPIC / p, encoding="utf-8"):
            r = json.loads(line)
            if r.get("ok") and r.get("mode") == "read" and r.get("usage"):
                cells[(run, r["model"], r["type"])].append(r["usage"].get("cache_read_input_tokens", 0))
    out = {}
    for (run, m, t), v in sorted(cells.items()):
        e = {"calls": len(v), "min": min(v), "median": median(v), "max": max(v)}
        base = cells.get(("pilot", m, t))
        if base and run != "pilot":
            e["median_minus_pilot"] = median(v) - median(base)
        out["%s|%s|%s" % (run, m, t)] = e
    out["uncached"] = uncached()
    dest = TOPIC / "results/prefix-check.json"
    dest.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    for k, e in out.items():
        print(k, e)


if __name__ == "__main__":
    main()
