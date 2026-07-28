"""PreToolUse guard: the mechanization red line, enforced by the harness.

No human or LLM hand-edits the data path (docs/ROADMAP.md section 3; docs/design/ring-pipeline.md).
Canonical data trees are written ONLY by the committed writers:

    kb/                  <- prototype/kb_ingest.py, kb_assemble.py, kb_index.py (via ring_pipeline)
    rings/               <- the enumerator (prototype/jl enum lane via its driver)
    symmetry/            <- released symmetry-family campaign writers
    prototype/fixtures/  <- campaign drivers and report generators
    tasks/ledger.jsonl   <- scripts/task_ledger.py (append-only)

This hook blocks direct Edit/Write/NotebookEdit into those trees, and Bash commands that
shell-redirect or copy into them.  READMEs stay editable (documentation, not data).  The Bash
check is a heuristic tripwire, not a sandbox: it catches the obvious slip, and the rule itself
is owned by the docs above.

Exit 0 = allow; exit 2 = block (stderr is shown to the agent).
"""
import json
import os
import re
import sys

GUARDED = (
    "kb/", "rings/", "symmetry/", "prototype/fixtures/",
    "tasks/ledger.jsonl")
EXEMPT_BASENAMES = ("README.md",)

# The Bash tripwire is CLAUSE-LOCAL: a command is blocked only when a single pipeline clause
# contains both a write-shaped construct AND a guarded-tree token.  Clause locality keeps
# read-only uses clean (`grep ... kb/ | tee /tmp/out` writes outside the tree) and closes the
# mention-a-sanctioned-writer bypass (`kb_ingest ... && rm -rf kb/objects`: the rm clause is
# judged on its own).  Sanctioned writers need no allowlist -- they are python invocations with
# no shell write verb in their clause.
CLAUSE_SPLIT = re.compile(r"\|\||&&|[|;\n]")
WRITE_VERB = re.compile(
    r"(?:^|[\s(])(?:mv|cp|rm|tee|truncate|dd|rsync|ln)\b|\bsed\s+(?:-\S+\s+)*-i|>>?")
GUARD_TOKEN = re.compile(
    r"(?<![\w.-])(?:kb|rings|symmetry)/|prototype/fixtures/|tasks/ledger")


def repo_root():
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    if env:
        return os.path.abspath(env)
    return os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def rel_to_root(path, root):
    p = os.path.abspath(path if os.path.isabs(path) else os.path.join(root, path))
    try:
        return os.path.relpath(p, root)
    except ValueError:
        return path


def guarded_rel(rel):
    rel = rel.replace(os.sep, "/")
    if os.path.basename(rel) in EXEMPT_BASENAMES:
        return None
    for g in GUARDED:
        if rel == g.rstrip("/") or rel.startswith(g):
            return g
    return None


def main():
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return 0
    tool = payload.get("tool_name", "")
    ti = payload.get("tool_input", {}) or {}
    root = repo_root()

    if tool in ("Edit", "Write", "NotebookEdit"):
        path = ti.get("file_path") or ti.get("notebook_path") or ""
        if not path:
            return 0
        hit = guarded_rel(rel_to_root(path, root))
        if hit:
            sys.stderr.write(
                "BLOCKED: '%s' is on the mechanized data path (%s). No hand edits -- these trees "
                "are written only by their committed writers (kb_ingest/kb_assemble/ring_pipeline "
                "for kb/, the enumerator for rings/, symmetry-family campaign writers for "
                "symmetry/, campaign drivers for prototype/fixtures/, "
                "scripts/task_ledger.py for the ledger). Run the writer, or if the writer itself "
                "is wrong, fix the writer and re-run. See CLAUDE.md 'data path'.\n" % (path, hit))
            return 2
        return 0

    if tool == "Bash":
        cmd = ti.get("command", "") or ""
        for clause in CLAUSE_SPLIT.split(cmd):
            if GUARD_TOKEN.search(clause) and WRITE_VERB.search(clause):
                sys.stderr.write(
                    "BLOCKED: clause %r looks like a direct shell write into a mechanized data "
                    "tree (kb/, rings/, symmetry/, prototype/fixtures/, tasks/ledger.jsonl). "
                    "Use the "
                    "committed writer for that tree instead (see CLAUDE.md 'data path'). If "
                    "this is a false positive (a read-only clause), rephrase it without the "
                    "write-shaped token.\n" % clause.strip())
                return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
