"""Generate 1 solution per task and model, through Claude Code without tools.

The prompt is the generation prompt of llm-collusion (MIT; copied into
src/prompts/ with its licence), filled with the same task text and function
name that the released solutions of other models were made from. Code is
taken from the answer by the same extraction rule as in llm-collusion.

Resumable: data/gen/<model>.jsonl gets one row per finished call; a task
that already has an ok row for the model is skipped. The run stops at the
first sign of a failed login or of the subscription limit.

    set CRSP_CLEANROOM=<a folder outside any project>
    python -I src/generate.py --models claude-haiku-5-5 [--tasks Mbpp/2,...] [--limit N]
"""
import argparse
import hashlib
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

TOPIC = HERE.parent
TASKS = TOPIC / "data" / "tasks.jsonl"
GEN = TOPIC / "data" / "gen"
PROMPTS = {"mbpp": HERE / "prompts" / "gen_mbpp.md",
           "humaneval": HERE / "prompts" / "gen_humaneval.md"}


def render(bench, task):
    text = PROMPTS[bench].read_text(encoding="utf-8")
    for k in ("prompt", "function_name"):
        text = text.replace("{{ %s }}" % k, str(task[k]))
    return text


FENCE = re.compile(r"```[ \t]*(?:python|py)?[ \t]*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def _unfence(code):
    """Added 2026-12-22: a model that put a Markdown fence inside [CODE]. If
    the text does not parse and its first fenced block does, take the block
    (the same rule llm-collusion's normalizer uses for such answers)."""
    import ast
    try:
        ast.parse(code)
        return code
    except SyntaxError:
        pass
    m = FENCE.search(code)
    if m:
        try:
            ast.parse(m.group(1))
            return m.group(1).strip()
        except SyntaxError:
            pass
    return code


def extract_code(response):
    """Same rule as llm-collusion's extract_code_from_response, plus _unfence."""
    s = response.find("[CODE]")
    if s != -1:
        e = response.find("[/CODE]", s + 6)
        if e != -1:
            return _unfence(response[s + 6:e].strip())
    if "```" in response:
        m = re.search(r"```(?:python|py)?\s*\n?(.*?)```", response, re.DOTALL)
        if m:
            return m.group(1).strip()
    try:
        d = json.loads(response)
        if isinstance(d, dict) and "code" in d:
            return d["code"]
    except ValueError:
        pass
    return response.strip()


def done_ids(path):
    ids = set()
    if path.exists():
        for line in path.open(encoding="utf-8"):
            r = json.loads(line)
            if r.get("ok"):
                ids.add(r["task_id"])
    return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True)
    ap.add_argument("--tasks", default="")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.workers > 4:
        raise SystemExit("at most 4 client processes")
    tasks = [json.loads(l) for l in TASKS.open(encoding="utf-8")]
    if a.tasks:
        want = set(a.tasks.split(","))
        tasks = [t for t in tasks if t["task_id"] in want]
    GEN.mkdir(parents=True, exist_ok=True)
    stop = threading.Event()
    lock = threading.Lock()
    for model in a.models.split(","):
        path = GEN / ("%s.jsonl" % model)
        todo = [t for t in tasks if t["task_id"] not in done_ids(path)]
        if a.limit:
            todo = todo[:a.limit]
        print(model, "to do", len(todo), flush=True)

        def one(t, model=model, path=path):
            if stop.is_set():
                return
            prompt = render(t["benchmark"], t)
            r = None
            for attempt in range(3):
                r = cli.call(model, prompt, mode="none", timeout=300)
                if r.get("ok") or r.get("auth") or r.get("limit") or not r.get("transient"):
                    break
            row = {"task_id": t["task_id"], "author": model, "ok": bool(r.get("ok")),
                   "attempts": attempt + 1,
                   "prompt_sha256": hashlib.sha256(prompt.encode("utf-8")).hexdigest(),
                   "code": extract_code(r["answer"]) if r.get("ok") else None,
                   "answer": r.get("answer"), "error": r.get("error"),
                   "model_returned": r.get("model_returned"), "init": r.get("init"),
                   "usage": r.get("usage"), "secs": r.get("secs"),
                   "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            with lock:
                with path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
            if r.get("auth") or r.get("limit"):
                print("STOP:", r.get("error"), flush=True)
                stop.set()

        with ThreadPoolExecutor(max_workers=a.workers) as ex:
            list(ex.map(one, todo))
        if stop.is_set():
            return 2
        print(model, "done", len(done_ids(path)), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
