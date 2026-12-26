"""Stage 2 fresh set F: ICPC 2026 problem packages (CRITERIA-STAGE2.md, "Material").

Runs on the server. The packages (NWERC 2026, BAPC 2026 preliminaries; CC BY-SA)
are unpacked under cache/icpc/<contest>/p/<problem>/ (see data/README.md for the
download and sha256). Untrusted code (generated solutions, jury validators) runs
only here, under nice, with a memory limit and the topic's TMPDIR.

  build   write data/raw/icpc_tasks.jsonl: one row per usable problem with the
          statement (LaTeX source of problem.en.tex without comments and
          illustrations, plus the sample cases), the time limit, the
          validation kind. Interactive and multi pass problems are left out
          and listed in the output of the command.
  test    IN.jsonl OUT.jsonl: run solutions {"id", "task_id", "code"} on every
          secret test. Python time limit = contest time limit x 5.
          Per test verdict AC, WA, RTE, TLE. The run of a solution stops at
          its first WA or RTE, or after its third TLE. Status:
            pass       every secret test AC;
            fail       at least 1 WA or RTE;
            time       no WA or RTE among the tests run, at least 1 TLE;
            empty      blank code.
  check   run the jury's own Python submissions (accepted, wrong_answer,
          time_limit_exceeded, run_time_error) through `test`, to check the
          harness: results/icpc-harness-check.json.

    nice -n 10 python src/icpc.py build
    nice -n 10 python src/icpc.py test IN.jsonl OUT.jsonl --workers 3
    nice -n 10 python src/icpc.py check --workers 3
"""
import argparse
import json
import os
import re
import resource
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

TOPIC = Path(__file__).resolve().parent.parent
ROOT = TOPIC / "cache" / "icpc"
CONTESTS = {"nwerc2026": "nwerc", "bapc2026p": "bapc"}
TASKS = TOPIC / "data" / "raw" / "icpc_tasks.jsonl"
BUILD = TOPIC / "cache" / "icpc" / "build"
PY_FACTOR = 5
MAX_TLE = 3
# The topic venv interpreter: CPython 3.12.3 with numpy, scipy, pandas (note of
# 2026-12-25 in CRITERIA-STAGE2.md: under the plain system interpreter, solutions
# that import numpy failed at import, which is not a bug of the solution).
PYTHON = str(TOPIC / ".venv" / "bin" / "python")
MEM = 2 * 1024 ** 3
OUT_CAP = 64 * 1024 ** 2


def problem_dirs():
    for cid, d in CONTESTS.items():
        lim = {}
        cur = None
        for line in (ROOT / d / "problems.yaml").read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*-\s*id:\s*(\S+)", line)
            if m:
                cur = m.group(1)
            m = re.match(r"\s*time_limit:\s*([\d.]+)", line)
            if m and cur:
                lim[cur] = float(m.group(1))
        for p in sorted((ROOT / d / "p").iterdir()):
            yield cid, p, lim[p.name]


def yaml_field(text, key):
    m = re.search(r"^\s*%s\s*:\s*(.*)$" % re.escape(key), text, re.M)
    return m.group(1).strip() if m else None


def strip_comments(tex):
    out = []
    for line in tex.splitlines():
        m = re.search(r"(?<!\\)%", line)
        if m:
            if not line[:m.start()].strip():
                continue
            line = line[:m.start()]
        out.append(line.rstrip())
    return "\n".join(out)


def drop_command(tex, name, nargs):
    """Remove \\name{..}{..}... with nargs balanced brace groups."""
    while True:
        i = tex.find("\\" + name)
        if i == -1:
            return tex
        j = i + len(name) + 1
        for _ in range(nargs):
            while j < len(tex) and tex[j] in " \n\t":
                j += 1
            if j >= len(tex) or tex[j] != "{":
                break
            depth = 0
            while j < len(tex):
                if tex[j] == "{":
                    depth += 1
                elif tex[j] == "}":
                    depth -= 1
                    if depth == 0:
                        j += 1
                        break
                j += 1
        tex = tex[:i] + tex[j:]


def statement(p):
    tex = (p / "problem_statement" / "problem.en.tex").read_text(encoding="utf-8")
    tex = strip_comments(tex)
    tex = drop_command(tex, "illustration", 3)
    tex = re.sub(r"\n{3,}", "\n\n", tex).strip()
    parts = [tex]
    samples = sorted((p / "data" / "sample").glob("*.in"))
    for k, s in enumerate(samples, 1):
        ans = s.with_suffix(".ans")
        parts.append("Sample Input %d:\n```\n%s```" % (k, s.read_text(encoding="utf-8")))
        if ans.exists():
            parts.append("Sample Output %d:\n```\n%s```" % (k, ans.read_text(encoding="utf-8")))
    return "\n\n".join(parts) + "\n", len(samples)


def build():
    TASKS.parent.mkdir(parents=True, exist_ok=True)
    rows, left = [], []
    for cid, p, tl in problem_dirs():
        y = (p / "problem.yaml").read_text(encoding="utf-8")
        val = yaml_field(y, "validation") or "default"
        if "interactive" in val or "multi-pass" in val:
            left.append({"task_id": "%s/%s" % (cid, p.name), "validation": val})
            continue
        st, ns = statement(p)
        rows.append({"task_id": "%s/%s" % (cid, p.name), "name": yaml_field(y, "name"),
                     "contest": cid, "license": yaml_field(y, "license"),
                     "statement": st, "samples": ns, "time_limit": tl,
                     "python_time_limit": tl * PY_FACTOR,
                     "time_limit_text": "%g seconds" % (tl * PY_FACTOR),
                     "validation": val, "validator_flags": yaml_field(y, "validator_flags"),
                     "secret_tests": len(list((p / "data" / "secret").rglob("*.in")))})
    with TASKS.open("w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps({"usable": len(rows), "left_out": left}, indent=1))


# ---------- validation ----------

def flags_tol(flags):
    a = r = None
    toks = (flags or "").split()
    for k, v in zip(toks, toks[1:]):
        if k == "float_tolerance":
            a = r = float(v)
        elif k == "float_absolute_tolerance":
            a = float(v)
        elif k == "float_relative_tolerance":
            r = float(v)
    return a, r, "case_sensitive" in toks


def default_ok(team, jury, flags):
    """Kattis default output validator: tokens equal, case insensitive unless
    case_sensitive; numbers within the float tolerance when one is given."""
    a, r, cs = flags_tol(flags)
    t, j = team.split(), jury.split()
    if len(t) != len(j):
        return False
    for x, y in zip(t, j):
        if (x if cs else x.lower()) == (y if cs else y.lower()):
            continue
        if a is None and r is None:
            return False
        try:
            fx, fy = float(x), float(y)
        except ValueError:
            return False
        if fx != fx or fx in (float("inf"), float("-inf")):
            return False
        d = abs(fx - fy)
        if not ((a is not None and d <= a) or (r is not None and d <= r * abs(fy))):
            return False
    return True


def validator_bin(p):
    vdir = p / "output_validators"
    if not vdir.is_dir():
        return None
    out = BUILD / p.parent.parent.name / p.name / "validator"
    if out.exists():
        return out
    srcs = sorted(vdir.rglob("*.cpp"))
    if not srcs:
        raise SystemExit("no validator source in %s" % vdir)
    out.parent.mkdir(parents=True, exist_ok=True)
    inc = sorted({str(s.parent) for s in srcs})
    cmd = ["g++", "-O2", "-std=gnu++20", "-o", str(out)] + ["-I" + i for i in inc] + [str(s) for s in srcs]
    subprocess.run(cmd, check=True, capture_output=True)
    return out


def limits():
    resource.setrlimit(resource.RLIMIT_AS, (MEM, MEM))
    os.setsid()


def run_one(code, p, tl, val, flags, vbin):
    tmp = Path(tempfile.mkdtemp(dir=os.environ.get("TMPDIR")))
    try:
        sol = tmp / "solution.py"
        sol.write_text(code, encoding="utf-8")
        tests = sorted((p / "data" / "secret").rglob("*.in"))
        verdicts = {"AC": 0, "WA": 0, "RTE": 0, "TLE": 0}
        first_bad = None
        for t in tests:
            with open(t, "rb") as fin:
                try:
                    pr = subprocess.run([PYTHON, str(sol)], stdin=fin,
                                        capture_output=True, timeout=tl, cwd=tmp,
                                        preexec_fn=limits)
                    v = "RTE" if pr.returncode != 0 else None
                except subprocess.TimeoutExpired:
                    v = "TLE"
            if v is None:
                out = pr.stdout[:OUT_CAP]
                ans = t.with_suffix(".ans")
                if vbin is not None:
                    fb = tmp / "fb"
                    fb.mkdir(exist_ok=True)
                    vr = subprocess.run([str(vbin), str(t), str(ans), str(fb)] + (flags or "").split(),
                                        input=out, capture_output=True, timeout=120)
                    if vr.returncode == 42:
                        v = "AC"
                    elif vr.returncode == 43:
                        v = "WA"
                    else:
                        raise RuntimeError("validator exit %s on %s" % (vr.returncode, t))
                else:
                    v = "AC" if default_ok(out.decode("utf-8", "replace"),
                                           ans.read_text(encoding="utf-8"), flags) else "WA"
            verdicts[v] += 1
            if v != "AC" and first_bad is None:
                first_bad = {"test": t.relative_to(p / "data").as_posix(), "verdict": v}
                if v == "RTE":
                    first_bad["stderr_tail"] = pr.stderr[-400:].decode("utf-8", "replace")
            if v in ("WA", "RTE") or verdicts["TLE"] >= MAX_TLE:
                break
        run = sum(verdicts.values())
        if verdicts["WA"] or verdicts["RTE"]:
            status = "fail"
        elif verdicts["TLE"]:
            status = "time"
        else:
            status = "pass"
        return {"status": status, "tests": len(tests), "run": run, "verdicts": verdicts,
                "first_bad": first_bad}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def task_index():
    idx = {}
    for cid, p, tl in problem_dirs():
        idx["%s/%s" % (cid, p.name)] = (p, tl)
    meta = {json.loads(l)["task_id"]: json.loads(l) for l in TASKS.open(encoding="utf-8")}
    return idx, meta


def test_row(row):
    idx, meta = task_index()
    p, tl = idx[row["task_id"]]
    m = meta[row["task_id"]]
    code = row.get("code") or ""
    if not code.strip():
        return {"id": row["id"], "task_id": row["task_id"], "status": "empty"}
    vbin = validator_bin(p) if m["validation"].startswith("custom") else None
    r = run_one(code, p, tl * PY_FACTOR, m["validation"], m["validator_flags"], vbin)
    return {"id": row["id"], "task_id": row["task_id"], **r}


def run_rows(rows, out_path, workers):
    done = set()
    if out_path.exists():
        done = {json.loads(l)["id"] for l in out_path.open(encoding="utf-8")}
    todo = [r for r in rows if r["id"] not in done]
    # compile validators once, before the workers start
    idx, meta = task_index()
    for tid in {r["task_id"] for r in todo}:
        if meta[tid]["validation"].startswith("custom"):
            validator_bin(idx[tid][0])
    with ProcessPoolExecutor(max_workers=workers) as ex, out_path.open("a", encoding="utf-8", newline="\n") as f:
        futs = [ex.submit(test_row, r) for r in todo]
        for k, fu in enumerate(as_completed(futs), 1):
            f.write(json.dumps(fu.result(), ensure_ascii=False) + "\n")
            f.flush()
            if k % 20 == 0:
                print("tested", k, "of", len(todo), flush=True)


def check(workers):
    kinds = ("accepted", "wrong_answer", "time_limit_exceeded", "run_time_error")
    rows = []
    idx, meta = task_index()
    for tid in meta:
        p, _ = idx[tid]
        for k in kinds:
            for s in sorted((p / "submissions" / k).glob("*.py")) if (p / "submissions" / k).is_dir() else []:
                rows.append({"id": "%s|%s|%s" % (tid, k, s.name), "task_id": tid, "kind": k,
                             "code": s.read_text(encoding="utf-8", errors="replace")})
    out = TOPIC / "out" / "icpc_harness_check.jsonl"
    run_rows(rows, out, workers)
    res = [json.loads(l) for l in out.open(encoding="utf-8")]
    kind = {r["id"]: r["kind"] for r in rows}
    table = {}
    for r in res:
        k = kind[r["id"]]
        table.setdefault(k, {}).setdefault(r["status"], 0)
        table[k][r["status"]] += 1
    bad = [r["id"] for r in res if kind[r["id"]] == "accepted" and r["status"] != "pass"]
    summary = {"python_factor": PY_FACTOR, "max_tle": MAX_TLE, "by_kind": table,
               "accepted_not_pass": bad,
               "wrong_answer_pass": [r["id"] for r in res if kind[r["id"]] == "wrong_answer" and r["status"] == "pass"]}
    (TOPIC / "results" / "icpc-harness-check.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "test", "check"])
    ap.add_argument("inp", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    if a.cmd == "build":
        build()
    elif a.cmd == "test":
        rows = [json.loads(l) for l in open(a.inp, encoding="utf-8")]
        run_rows(rows, Path(a.out), a.workers)
    else:
        check(a.workers)


if __name__ == "__main__":
    main()
