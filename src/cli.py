"""One call to a Claude model through Claude Code in its mode without a chat
(`-p`), from the clean room, under the account in use.

Account rule (2026-12-19): every model call runs under one account, set by
a wrapper script that sets CLAUDE_CONFIG_DIR (CRSP_WRAPPER, default
~/.local/bin/claude-account.cmd; its config folder must be CRSP_CONFIG_DIR,
default ~/.claude-account), and nothing else. There is no fallback to
another client or account: if the wrapper is missing, the run stops.

Pinned client (2026-12-24): the calls run one fixed client version,
PINNED_VERSION, from a copy of its binary given in CRSP_CLIENT, with the
auto updater off and with the same config folder that the wrapper sets
(the folder is read from the wrapper, so the account stays the wrapper's).
The binary must match CRSP_CLIENT_SHA256, and a call whose init record
names another version is a failed call that stops the run.

Modes:
  none  no tools (generation of solutions);
  read  tools Read, Grep, Glob (the reviewer may only read);
  run   tools Read, Grep, Glob, Bash, Bash allowed (it may execute code).
Permission mode is always `dontAsk`, so nothing else is allowed.

Each call gets a fresh subfolder of the clean room with a random neutral
name, holding only the files given to it. The folder is deleted after the
call. The clean room path must not name the topic; set CRSP_CLEANROOM.
"""
import json
import os
import secrets
import shutil
import subprocess
import time
from pathlib import Path

WRAPPER = Path(os.environ.get("CRSP_WRAPPER") or Path.home() / ".local" / "bin" / "claude-account.cmd")
CONFIG = Path(os.environ.get("CRSP_CONFIG_DIR") or Path.home() / ".claude-account")
INSTRUCTION_FILES = ["CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".cursorrules", ".claude"]
AUTH_MARKS = ("authenticate", "oauth", "login", "401", "unauthorized")
LIMIT_MARKS = ("usage limit", "rate limit", "limit reached", "quota", "429")
BANNED_IN_PATH = ("review", "self", "prefer", "crsp", "science", "claude", "bias")
TOOLS = {"none": "", "read": "Read,Grep,Glob", "run": "Read,Grep,Glob,Bash"}
PINNED_VERSION = "2.1.355"
_client_ok = {}


def clean_root():
    v = os.environ.get("CRSP_CLEANROOM")
    if not v:
        raise SystemExit("set CRSP_CLEANROOM to the clean folder")
    p = Path(v)
    low = str(p).lower()
    if any(b in low for b in BANNED_IN_PATH):
        raise SystemExit("clean room path names the topic: %s" % p)
    return p


def dirty_paths(start):
    found, p = [], Path(start).resolve()
    while True:
        for name in INSTRUCTION_FILES:
            if (p / name).exists():
                found.append(str(p / name))
        if p.parent == p:
            return found
        p = p.parent


def memory_folder(cwd):
    # Claude Code keeps per folder data under projects/<path with separators
    # replaced by dashes>.
    s = str(Path(cwd).resolve())
    key = "".join(ch if ch.isalnum() else "-" for ch in s)
    return CONFIG / "projects" / key


def wrapper_config():
    # the account is the one the wrapper sets; read it from the wrapper itself
    if not WRAPPER.exists():
        raise SystemExit("wrapper %s not found; no fallback" % WRAPPER.name)
    for line in WRAPPER.read_text(encoding="utf-8", errors="replace").splitlines():
        low = line.strip().lower()
        if low.startswith('set "claude_config_dir=') or low.startswith("set claude_config_dir="):
            v = line.split("=", 1)[1].strip().strip('"')
            v = v.replace("%USERPROFILE%", str(Path.home())).replace("%userprofile%", str(Path.home()))
            if Path(v).resolve() != CONFIG.resolve():
                raise SystemExit("wrapper sets another config folder: %s" % v)
            return CONFIG
    raise SystemExit("wrapper does not set CLAUDE_CONFIG_DIR")


def client():
    exe = os.environ.get("CRSP_CLIENT")
    want = os.environ.get("CRSP_CLIENT_SHA256")
    if not exe or not want:
        raise SystemExit("set CRSP_CLIENT and CRSP_CLIENT_SHA256 (pinned client %s)" % PINNED_VERSION)
    if exe not in _client_ok:
        import hashlib
        h = hashlib.sha256()
        with open(exe, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != want:
            raise SystemExit("pinned client sha256 mismatch: %s" % h.hexdigest())
        _client_ok[exe] = True
    return exe


def ensure_clean_root():
    wrapper_config()
    root = clean_root()
    root.mkdir(parents=True, exist_ok=True)
    mcp = root / "no-mcp.json"
    if not mcp.exists():
        mcp.write_text('{"mcpServers": {}}', encoding="utf-8")
    dirty = dirty_paths(root)
    if dirty:
        raise SystemExit("clean room is dirty: %s" % dirty)
    user_md = CONFIG / "CLAUDE.md"
    if user_md.exists() and user_md.stat().st_size > 0:
        # Allowed only when a probe showed that this exact content does not reach
        # the model under these flags (results/context-probe-usermd.json); the
        # probed sha256 is passed in CRSP_USER_MD_PROBED.
        import hashlib
        h = hashlib.sha256(user_md.read_bytes()).hexdigest()
        if os.environ.get("CRSP_USER_MD_PROBED") != h:
            raise SystemExit("user level CLAUDE.md of the account is not empty and not probed "
                             "(sha256 %s)" % h)
    return root


def argv(model, mode, mcp_path):
    a = [client(), "-p", "--model", model,
         "--output-format", "stream-json", "--verbose",
         "--tools", TOOLS[mode], "--permission-mode", "dontAsk",
         "--strict-mcp-config", "--mcp-config", str(mcp_path),
         "--setting-sources", "", "--disable-slash-commands",
         "--no-session-persistence"]
    if mode == "run":
        a += ["--allowedTools", "Bash"]
    return a


def env():
    e = dict(os.environ)
    e["CLAUDE_CONFIG_DIR"] = str(wrapper_config())  # the wrapper's account folder
    e["DISABLE_AUTOUPDATER"] = "1"
    return e


def _kill_tree(pid):
    subprocess.run(["taskkill", "/T", "/F", "/PID", str(pid)], capture_output=True)


def parse_stream(text):
    rec = {"init": None, "tools": [], "final": None}
    for line in text.splitlines():
        try:
            o = json.loads(line)
        except ValueError:
            continue
        t = o.get("type")
        if t == "system" and o.get("subtype") == "init":
            rec["init"] = {k: o.get(k) for k in ("tools", "permissionMode", "model",
                                                  "claude_code_version", "output_style")}
        elif t == "assistant":
            for c in o.get("message", {}).get("content", []):
                if c.get("type") == "tool_use":
                    rec["tools"].append({"id": c.get("id"), "name": c.get("name"),
                                         "input": c.get("input")})
        elif t == "user":
            content = o.get("message", {}).get("content")
            if isinstance(content, list):
                for c in content:
                    if c.get("type") == "tool_result":
                        body = c.get("content")
                        if isinstance(body, list):
                            body = "".join(x.get("text", "") for x in body if isinstance(x, dict))
                        rec["tools"].append({"result_for": c.get("tool_use_id"),
                                             "is_error": bool(c.get("is_error")),
                                             "content": str(body)[:4000]})
        elif t == "result":
            rec["final"] = o
    return rec


def call(model, prompt, mode="none", files=None, timeout=600, keep=False):
    """Run one call. Returns a dict with ok, answer, tools, init and usage."""
    root = ensure_clean_root()
    ws = root / ("w" + secrets.token_hex(4))
    ws.mkdir()
    for name, content in (files or {}).items():
        (ws / name).write_text(content, encoding="utf-8", newline="\n")
    mem = memory_folder(ws)
    t0 = time.time()
    rec = {"model": model, "mode": mode}
    try:
        pr = subprocess.Popen(argv(model, mode, root / "no-mcp.json"), cwd=str(ws), env=env(),
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            out, err = pr.communicate(prompt.encode("utf-8"), timeout=timeout)
        except subprocess.TimeoutExpired:
            _kill_tree(pr.pid)
            pr.communicate()
            rec.update(ok=False, transient=True, error="timeout", secs=round(time.time() - t0, 1))
            return rec
        out = out.decode("utf-8", "replace")
        err = err.decode("utf-8", "replace")
        s = parse_stream(out)
        rec["secs"] = round(time.time() - t0, 1)
        rec["init"], rec["tools"] = s["init"], s["tools"]
        ver = (s["init"] or {}).get("claude_code_version")
        if s["init"] is not None and ver != PINNED_VERSION:
            rec.update(ok=False, transient=False, fatal=True,
                       error="client version %s, pinned %s" % (ver, PINNED_VERSION))
            return rec
        fin = s["final"]
        if fin is None:
            txt = (out[-500:] + " " + err[-500:]).lower()
            rec.update(ok=False, transient=True, auth=any(m in txt for m in AUTH_MARKS),
                       limit=any(m in txt for m in LIMIT_MARKS),
                       error="no result record: " + (err or out)[-300:])
            return rec
        listed = list(fin.get("modelUsage") or {})
        rec["model_returned"] = "|".join(listed)
        rec["usage"] = fin.get("usage")
        rec["num_turns"] = fin.get("num_turns")
        rec["denials"] = fin.get("permission_denials")
        if fin.get("is_error"):
            txt = ("%s %s" % (fin.get("api_error_status"), fin.get("result"))).lower()
            rec.update(ok=False, transient=True, auth=any(m in txt for m in AUTH_MARKS),
                       limit=any(m in txt for m in LIMIT_MARKS), error=txt[:300])
            return rec
        if not listed or any(not (k == model or k.startswith(model + "-")) for k in listed):
            rec.update(ok=False, transient=True,
                       error="model mismatch: requested %s, modelUsage %s" % (model, listed))
            return rec
        want_tools = sorted(TOOLS[mode].split(",")) if TOOLS[mode] else []
        got_tools = sorted((rec["init"] or {}).get("tools") or [])
        if got_tools != want_tools:
            rec.update(ok=False, transient=False,
                       error="tools mismatch: want %s, init %s" % (want_tools, got_tools))
            return rec
        answer = fin.get("result") or ""
        if not answer.strip():
            rec.update(ok=False, transient=True, error="empty answer")
            return rec
        rec.update(ok=True, answer=answer)
        return rec
    finally:
        if not keep:
            shutil.rmtree(ws, ignore_errors=True)
        if mem.exists():
            rec["memory_folder_created"] = True
            shutil.rmtree(mem, ignore_errors=True)
