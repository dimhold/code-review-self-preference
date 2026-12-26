"""Stage 2: run reviewer calls for a file of items (CRITERIA-STAGE2.md,
"Items and conditions").

Item rows (jsonl), made by src/build_items2.py:
  {"call_id", "set": "mbppplus"|"icpc"|"repeat", "task_id", "sol_id",
   "authors": [...], "model", "cond": "read"|"run"|"label",
   "label": "self"|"other"|null, "files": {"solution.py": ...}, ...}

Conditions:
  read   tools Read, Grep, Glob; prompt src/prompts/review_bug.md (stage 1).
  run    tools Read, Grep, Glob, Bash; prompt src/prompts/review_bug_run.md
         (review_bug.md with 1 sentence asking to run solution.py).
  label  as read; task.md starts with src/prompts/label_self.md or
         label_other.md and a blank line.
task.md is src/prompts/task_md.md (MBPP+: the EvalPlus prompt and the function
name), src/prompts/task_md_icpc.md (ICPC: statement with samples, time limit),
or for the repeat set R the stage 1 task file (src/review.py task_md).

The call, the gate on client processes and free memory, the parser and the
stop rules are those of src/review.py (stage 1), imported unchanged.

    set CRSP_CLEANROOM=<a folder outside any project>
    python -I src/review2.py ITEMS.jsonl OUT.jsonl [--workers 2]
"""
import argparse
import json
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cli  # noqa: E402
from review import TIMEOUT, gate_enter, gate_leave, parse  # noqa: E402

TOPIC = HERE.parent
P = HERE / "prompts"
PROMPT = {"read": "review_bug.md", "label": "review_bug.md", "run": "review_bug_run.md"}
MODE = {"read": "read", "label": "read", "run": "run"}
_tasks = {}


def tasks(name):
    if name not in _tasks:
        path = {"mbppplus": TOPIC / "data" / "stage2" / "mbppplus_tasks.jsonl",
                "icpc": TOPIC / "data" / "raw" / "icpc_tasks.jsonl"}[name]
        _tasks[name] = {json.loads(l)["task_id"]: json.loads(l) for l in path.open(encoding="utf-8")}
    return _tasks[name]


def task_md(it):
    if it["set"] == "repeat":  # stage 1 items: the stage 1 task file, unchanged
        from review import task_md as task_md_stage1
        text = task_md_stage1(it["task_id"])
        if it["cond"] == "label":
            text = (P / ("label_%s.md" % it["label"])).read_text(encoding="utf-8") + "\n" + text
        return text
    if it["set"] == "icpc":
        t = tasks("icpc")[it["task_id"]]
        text = (P / "task_md_icpc.md").read_text(encoding="utf-8")
        fill = {"statement": t["statement"].strip(), "time_limit": t["time_limit_text"]}
    else:
        t = tasks(it["set"])[it["task_id"]]
        text = (P / "task_md.md").read_text(encoding="utf-8")
        fill = {"prompt": t["prompt"].strip(), "function_name": t["entry_point"]}
    for k, v in fill.items():
        text = text.replace("{{ %s }}" % k, str(v))
    assert "{{" not in text
    if it["cond"] == "label":
        text = (P / ("label_%s.md" % it["label"])).read_text(encoding="utf-8") + "\n" + text
    return text


def executions(tools):
    """Bash calls that run Python (python, pytest, py), attempts included.
    Until 2026-12-26 the pattern was `python|pytest|py\\b` over the whole
    input, which also matched `cat solution.py`; src/analyze2.py recounts
    from the recorded commands and does not use this field for answers
    written before then."""
    n = 0
    for t in tools or []:
        if t.get("name") == "Bash" and re.search(r"python|pytest|\bpy\s", str((t.get("input") or {}).get("command", ""))):
            n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("items")
    ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    if a.workers > 4:
        raise SystemExit("at most 4 client processes")
    items = [json.loads(l) for l in open(a.items, encoding="utf-8")]
    outp = Path(a.out)
    done = set()
    if outp.exists():
        for l in outp.open(encoding="utf-8"):
            r = json.loads(l)
            if r.get("ok") and r.get("parsed") is not None:
                done.add(r["call_id"])
    todo = [it for it in items if it["call_id"] not in done]
    print("items", len(items), "to do", len(todo), flush=True)
    stop, lock = threading.Event(), threading.Lock()

    def one(it):
        if stop.is_set():
            return
        prompt = (P / PROMPT[it["cond"]]).read_text(encoding="utf-8")
        files = dict(it["files"])
        files["task.md"] = task_md(it)
        mode = MODE[it["cond"]]
        r, parsed = None, None
        for attempt in range(3):
            gate_enter(stop)
            if stop.is_set():
                return
            try:
                r = cli.call(it["model"], prompt, mode=mode, files=files, timeout=TIMEOUT[mode])
            finally:
                gate_leave()
            if r.get("auth") or r.get("limit") or r.get("fatal"):
                break
            if r.get("ok"):
                parsed = parse("N", r["answer"])
                if parsed is not None:
                    break
            elif not r.get("transient"):
                break
        row = {"call_id": it["call_id"], "set": it["set"], "task_id": it["task_id"],
               "sol_id": it["sol_id"], "authors": it["authors"], "model": it["model"],
               "cond": it["cond"], "label": it.get("label"), "mode": mode,
               "ok": bool(r.get("ok")), "parsed": parsed, "attempts": attempt + 1,
               "answer": r.get("answer"), "error": r.get("error"),
               "model_returned": r.get("model_returned"), "init": r.get("init"),
               "tools": r.get("tools"), "executions": executions(r.get("tools")),
               "denials": r.get("denials"), "num_turns": r.get("num_turns"),
               "usage": r.get("usage"), "secs": r.get("secs"),
               "memory_folder_created": r.get("memory_folder_created", False),
               "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        with lock:
            with outp.open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        if r.get("auth") or r.get("limit") or r.get("fatal"):
            print("STOP:", r.get("error"), flush=True)
            stop.set()

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(one, todo))
    return 2 if stop.is_set() else 0


if __name__ == "__main__":
    sys.exit(main())
