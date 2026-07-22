"""Pre-commit check: append-only files accept PURE APPENDS only.

The event-sourced ledgers (kb/events.jsonl, tasks/ledger.jsonl) are the project's history;
a staged change that rewrites or deletes existing bytes is corruption of record, whatever
produced it.  Mechanically: the HEAD blob must be a byte prefix of the staged blob.
New files (no HEAD blob) pass; unstaged files pass.  Vendor-neutral (runs from the native
git pre-commit hook).
"""
import subprocess
import sys

APPEND_ONLY = ("kb/events.jsonl", "tasks/ledger.jsonl")


def blob(rev, path):
    r = subprocess.run(["git", "show", "%s:%s" % (rev, path)], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def main():
    r = subprocess.run(["git", "diff", "--cached", "--name-only"],
                       capture_output=True, text=True)
    staged = set(r.stdout.split())
    bad = []
    for path in APPEND_ONLY:
        if path not in staged:
            continue
        old = blob("HEAD", path)
        new = blob("", path)                               # ":path" = the staged blob
        if old is None or new is None:
            continue                                       # new file / deleted: not a rewrite
        if not new.startswith(old):
            bad.append(path)
    if bad:
        sys.stderr.write(
            "COMMIT BLOCKED: append-only file(s) rewritten, not appended: %s\n"
            "History is record; fix the writer and re-run it -- never edit its output.\n"
            % ", ".join(bad))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
