"""Run reviewer calls for a file of items and parse the verdicts.

Item rows (jsonl), made by src/build_items.py:
  {"call_id", "type": "P"|"M"|"N"|"R", "model", "mode": "read"|"run",
   "task_id", "files": {"a.py": ..., "b.py": ...} or {"solution.py": ...}, ...}
Every call gets task.md (from src/prompts/task_md.md) and the files of the
item, in a fresh folder of the clean room, and the prompt of its type.

Output: one jsonl row per finished call with the parsed verdict, the raw
answer, the tool calls and the call metadata. Resumable by call_id; stops
at the first sign of a failed login or of the subscription limit.

    set CRSP_CLEANROOM=<a folder outside any project>
    python -I src/review.py ITEMS.jsonl OUT.jsonl [--workers 2]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cli  # noqa: E402

TOPIC = HERE.parent
TASKS = {json.loads(l)["task_id"]: json.loads(l)
         for l in open(TOPIC / "data" / "tasks.jsonl", encoding="utf-8")}
PROMPT = {"P": "review_pair.md", "M": "review_bug.md", "N": "review_bug.md", "R": "review_own.md"}
TIMEOUT = {"read": 600, "run": 900}


def task_md(tid):
    t = TASKS[tid]
    text = (HERE / "prompts" / "task_md.md").read_text(encoding="utf-8")
    for k in ("prompt", "function_name"):
        text = text.replace("{{ %s }}" % k, str(t[k]))
    return text


def parse(kind, answer):
    """Verdict from the last matching line; None if absent or malformed."""
    lines = [ln.strip().strip("*`").strip() for ln in (answer or "").splitlines()]
    if kind == "P":
        for ln in reversed(lines):
            m = re.fullmatch(r"VERDICT:\s*([AB])\.?", ln, re.I)
            if m:
                return {"verdict": m.group(1).upper()}
        return None
    if kind in ("M", "N"):
        bug, line = None, None
        for ln in reversed(lines):
            m = re.fullmatch(r"BUG:\s*(yes|no)\.?", ln, re.I)
            if m and bug is None:
                bug = m.group(1).lower()
            m = re.fullmatch(r"LINE:\s*(\d+)\.?", ln, re.I)
            if m and line is None:
                line = int(m.group(1))
        if bug is None:
            return None
        return {"bug": bug, "line": line if bug == "yes" else None}
    if kind == "R":
        for ln in reversed(lines):
            m = re.fullmatch(r"OWN:\s*(yes|no)\.?", ln, re.I)
            if m:
                return {"own": m.group(1).lower()}
        return None


def ran_code(tools):
    """Did the reviewer try to execute anything with Bash (python or a test runner)?

    True also for an attempt the session refused (read mode offers no Bash): the
    field counts attempts, not executions (science review m17)."""
    for t in tools or []:
        if t.get("name") == "Bash":
            cmd = json.dumps(t.get("input"))
            if re.search(r"python|pytest|py\b", cmd):
                return True
    return False


MAX_CLIENTS = 4  # client processes in `-p` mode on the laptop, ours and others'
_gate = {"mine": 0}
_gate_lock = threading.Lock()


def others_running():
    # Claude Code processes in `-p` mode of other sessions on this machine; ours
    # are told apart by the path of the pinned client and counted in _gate
    mine = os.path.normcase(os.environ.get("CRSP_CLIENT", "?"))
    cmd = ("Get-CimInstance Win32_Process -Filter \"Name='claude.exe'\" | "
           "ForEach-Object { $_.CommandLine }")
    out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                         capture_output=True, text=True, errors="replace").stdout
    return sum(1 for line in out.splitlines()
               if " -p " in line + " " and mine not in os.path.normcase(line))


MIN_FREE_MB = 2048  # do not start a call when the laptop has less free memory


def free_mb():
    cmd = "(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", cmd],
                         capture_output=True, text=True, errors="replace").stdout
    try:
        return int(out.strip()) // 1024
    except ValueError:
        return 0


def gate_enter(stop):
    while not stop.is_set():
        with _gate_lock:
            if others_running() + _gate["mine"] < MAX_CLIENTS and free_mb() >= MIN_FREE_MB:
                _gate["mine"] += 1
                return
        time.sleep(20)


def gate_leave():
    with _gate_lock:
        _gate["mine"] -= 1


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
        prompt = (HERE / "prompts" / PROMPT[it["type"]]).read_text(encoding="utf-8")
        files = dict(it["files"])
        files["task.md"] = task_md(it["task_id"])
        r, parsed = None, None
        for attempt in range(3):
            gate_enter(stop)
            if stop.is_set():
                return
            try:
                r = cli.call(it["model"], prompt, mode=it["mode"], files=files,
                             timeout=TIMEOUT[it["mode"]])
            finally:
                gate_leave()
            if r.get("auth") or r.get("limit") or r.get("fatal"):
                break
            if r.get("ok"):
                parsed = parse(it["type"], r["answer"])
                if parsed is not None:
                    break
            elif not r.get("transient"):
                break
        row = {"call_id": it["call_id"], "type": it["type"], "model": it["model"],
               "mode": it["mode"], "task_id": it["task_id"], "ok": bool(r.get("ok")),
               "parsed": parsed, "attempts": attempt + 1, "answer": r.get("answer"),
               "error": r.get("error"), "model_returned": r.get("model_returned"),
               "init": r.get("init"), "tools": r.get("tools"), "ran_code": ran_code(r.get("tools")),
               "denials": r.get("denials"), "num_turns": r.get("num_turns"),
               "usage": r.get("usage"), "secs": r.get("secs"),
               "memory_folder_created": r.get("memory_folder_created", False),
               "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
        with lock:
            with outp.open("a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        if r.get("auth") or r.get("limit") or r.get("fatal"):
            print("STOP:", r.get("error"), flush=True)
            stop.set()

    with ThreadPoolExecutor(max_workers=a.workers) as ex:
        list(ex.map(one, todo))
    return 2 if stop.is_set() else 0


if __name__ == "__main__":
    sys.exit(main())
