"""Check that the folder a model call starts in carries no instructions.

Claude Code adds CLAUDE.md files and settings from the working folder, every
folder above it and the user level config folders to the model's context.
Turning tools off does not remove them. This script walks the run folder and
every folder above it to the root of the drive, plus the user level files of
the config folders in use (CLAUDE_CONFIG_DIR if set, and ~/.claude), and
records every file the client reads as context, with its size and sha256. It
appends the result to a JSON file and exits with code 1 if any file carries
instructions. Paths are masked: the run folder is <run>, the home folder ~.

Usage:
  python -I src/context_check.py --cwd <clean folder> --out results/context-check.json [--label clean]

Run it once on a folder known to be dirty with --label dirty as well: a check
that never finds anything proves nothing.
"""
import argparse
import datetime
import hashlib
import json
import os
import sys
from pathlib import Path

CONTEXT_NAMES = [
    "CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", ".cursorrules",
    os.path.join(".claude", "CLAUDE.md"),
    os.path.join(".claude", "settings.json"),
    os.path.join(".claude", "settings.local.json"),
]
# A settings file is configuration, not instructions, except for these keys,
# which rewrite the system prompt.
PROMPT_BEARING = {"outputStyle", "systemPrompt"}


def record(p):
    data = p.read_bytes()
    is_settings = p.name in ("settings.json", "settings.local.json")
    keys = None
    carries = bool(data) and not is_settings
    if is_settings and data:
        try:
            keys = sorted(json.loads(data.decode("utf-8")).keys())
            carries = bool(PROMPT_BEARING & set(keys))
        except Exception:
            carries = True
    return {"path": str(p), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest() if data else None,
            "kind": "settings" if is_settings else "instructions",
            "keys": keys, "carriesInstructions": carries}


def user_dirs():
    dirs = [Path.home() / ".claude"]
    cfg = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
    if cfg:
        dirs.insert(0, Path(cfg).expanduser())
    return dirs


def scan(cwd):
    hits = []
    d = cwd
    while True:
        for name in CONTEXT_NAMES:
            p = d / name
            if p.is_file():
                hits.append(record(p))
        if d.parent == d:
            break
        d = d.parent
    slug = str(cwd).replace("\\", "-").replace("/", "-").replace(":", "-")
    for base in user_dirs():
        for p in (base / "CLAUDE.md", base / "settings.json",
                  base / "projects" / slug / "memory" / "MEMORY.md"):
            if p.is_file():
                hits.append(record(p))
    return hits


def user_extras():
    out = {}
    for base in user_dirs():
        out[str(base)] = {sub: (len(list((base / sub).iterdir())) if (base / sub).is_dir() else 0)
                          for sub in ("skills", "agents", "commands", "plugins")}
    return out


def mask(path, cwd):
    """Paths without the machine: the run folder becomes <run>, home becomes ~."""
    s = str(path)
    for real, alias in ((str(cwd), "<run>"), (str(Path.home()), "~")):
        if s.lower().startswith(real.lower()):
            return alias + s[len(real):].replace("\\", "/")
    return s.replace("\\", "/")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cwd", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label")
    a = ap.parse_args()
    cwd = Path(a.cwd).resolve()
    files = scan(cwd)
    for f in files:
        f["path"] = mask(f["path"], cwd)
    loaded = [f for f in files if f["carriesInstructions"]]
    run = {"ranAt": datetime.date.today().isoformat(), "cwd": cwd.name, "label": a.label,
           "contextFiles": files,
           "userExtras": {"advisory": True, "dirs": {mask(k, cwd): v for k, v in user_extras().items()}},
           "clean": not loaded}
    for f in files:
        mark = "CARRIES INSTRUCTIONS" if f["carriesInstructions"] else "harmless"
        print(f"{mark:20} {f['bytes']:>7} B  {f['path']}" + (f"  keys: {','.join(f['keys'])}" if f["keys"] else ""))
    if not files:
        print("no project context files found")
    out = Path(a.out)
    doc = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {"checks": []}
    doc["checks"] = [c for c in doc["checks"] if not (c["cwd"] == run["cwd"] and c.get("label") == run["label"])]
    doc["checks"].append(run)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("clean:", run["clean"])
    return 0 if run["clean"] else 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
