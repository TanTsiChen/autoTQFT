"""PostToolUse hook: per-file privacy lint after every Edit/Write/NotebookEdit.

Runs the repository's own scanner (`scripts/privacy_scan.sh file <path>`) on just the touched
file, so agents get leak feedback at edit time instead of at the (slow) whole-tree scan.  The
scanner owns the rules; this hook only invokes it.  Findings exit 2 so the agent sees them and
can fix the file before committing.  The complete scan (worktree/staged/history) remains CI's job.
"""
import json
import os
import subprocess
import sys


def repo_root():
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return os.path.abspath(env)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    if payload.get("tool_name") not in ("Edit", "Write", "NotebookEdit"):
        return 0
    ti = payload.get("tool_input", {}) or {}
    path = ti.get("file_path") or ti.get("notebook_path") or ""
    if not path or not os.path.isfile(path):
        return 0
    root = repo_root()
    scanner = os.path.join(root, "scripts", "privacy_scan.sh")
    if not os.path.isfile(scanner):
        return 0
    try:
        proc = subprocess.run(["bash", scanner, "file", path],
                              capture_output=True, text=True, timeout=50, cwd=root)
    except (subprocess.TimeoutExpired, OSError):
        return 0                                   # advisory lint: never crash the edit loop
    if proc.returncode == 1:
        sys.stderr.write("privacy scan FINDING in the file just written (%s):\n%s"
                         "Fix or justify before committing; rules live in scripts/privacy_scan.sh.\n"
                         % (os.path.basename(path), proc.stderr))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
