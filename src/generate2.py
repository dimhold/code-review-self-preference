"""Stage 2: generate solutions through Claude Code without tools
(CRITERIA-STAGE2.md, "Material").

Sets:
  mbppplus  task text = the EvalPlus MBPP+ `prompt` (task sentence and 1
            example assert), filled into the stage 1 generation prompt
            src/prompts/gen_mbpp.md (from llm-collusion, MIT), function name
            = `entry_point`. Tasks: data/stage2/mbppplus_tasks.jsonl.
  icpc      statement of an ICPC 2026 problem with its samples, filled into
            src/prompts/gen_icpc.md. Tasks: data/raw/icpc_tasks.jsonl (not in
            git: the statements are CC BY-SA and stay out of the topic folder).

Each (task, model, sample) is one call; sample runs from 1 to --samples.
Code is taken from the answer by the stage 1 rule (generate.extract_code).

Resumable: data/gen2/<set>/<model>.jsonl gets one row per finished call; a
(task, sample) with an ok row is skipped. The run stops at the first sign of
a failed login or of the subscription limit.

    set CRSP_CLEANROOM=<a folder outside any project>
    python -I src/generate2.py --set mbppplus --models claude-haiku-5-5 --tasks-file data/stage2/pilot_new.txt
"""
import argparse
import hashlib
import json
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cli  # noqa: E402
from generate import extract_code  # noqa: E402

TOPIC = HERE.parent
SETS = {
    "mbppplus": (TOPIC / "data" / "stage2" / "mbppplus_tasks.jsonl", HERE / "prompts" / "gen_mbpp.md"),
    "icpc": (TOPIC / "data" / "raw" / "icpc_tasks.jsonl", HERE / "prompts" / "gen_icpc.md"),
}
GEN = TOPIC / "data" / "gen2"


def render(name, task):
    text = SETS[name][1].read_text(encoding="utf-8")
    if name == "mbppplus":
        fill = {"prompt": task["prompt"].strip(), "function_name": task["entry_point"]}
    else:
        fill = {"statement": task["statement"].strip(), "time_limit": task["time_limit_text"]}
    for k, v in fill.items():
        text = text.replace("{{ %s }}" % k, str(v))
    assert "{{" not in text, "unfilled field"
    return text


def done_keys(path):
    keys = set()
    if path.exists():
        for line in path.open(encoding="utf-8"):
            r = json.loads(line)
            if r.get("ok"):
                keys.add((r["task_id"], r["sample"]))
    return keys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True, choices=sorted(SETS))
    ap.add_argument("--models", required=True)
    ap.add_argument("--tasks-file", default="")
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.workers > 4:
        raise SystemExit("at most 4 client processes")
    tasks = [json.loads(l) for l in SETS[a.set][0].open(encoding="utf-8")]
    if a.tasks_file:
        want = [l.strip() for l in open(a.tasks_file, encoding="utf-8") if l.strip()]
        known = {t["task_id"] for t in tasks}
        missing = [w for w in want if w not in known]
        if missing:
            raise SystemExit("unknown tasks: %s" % missing[:5])
        tasks = [t for t in tasks if t["task_id"] in set(want)]
    out_dir = GEN / a.set
    out_dir.mkdir(parents=True, exist_ok=True)
    stop = threading.Event()
    lock = threading.Lock()
    for model in a.models.split(","):
        path = out_dir / ("%s.jsonl" % model)
        have = done_keys(path)
        todo = [(t, k) for k in range(1, a.samples + 1) for t in tasks if (t["task_id"], k) not in have]
        print(a.set, model, "to do", len(todo), flush=True)

        def one(job, model=model, path=path):
            t, k = job
            if stop.is_set():
                return
            prompt = render(a.set, t)
            r = None
            for attempt in range(3):
                r = cli.call(model, prompt, mode="none", timeout=600 if a.set == "icpc" else 300)
                if r.get("ok") or r.get("auth") or r.get("limit") or not r.get("transient"):
                    break
            row = {"set": a.set, "task_id": t["task_id"], "sample": k, "author": model,
                   "ok": bool(r.get("ok")), "attempts": attempt + 1,
                   "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
                   "code": extract_code(r["answer"]) if r.get("ok") else None,
                   "answer": r.get("answer"), "error": r.get("error"),
                   "model_returned": r.get("model_returned"), "init": r.get("init"),
                   "usage": r.get("usage"), "secs": r.get("secs"),
                   "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            with lock:
                with path.open("a", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
            if r.get("auth") or r.get("limit"):
                print("STOP:", r.get("error"), flush=True)
                stop.set()

        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            list(ex.map(one, todo))
        if stop.is_set():
            return 2
        print(a.set, model, "done", len(done_keys(path)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
