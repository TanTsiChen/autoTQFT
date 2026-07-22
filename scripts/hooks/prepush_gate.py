"""PreToolUse hook: the pre-push test gate, mechanized.

Repository governance (run the tests and checks that currently exist before a push,
docs/REPOSITORY_GOVERNANCE.md) was previously discipline-only; this hook enforces it.  When
the agent is about to `git push`, the focused suites run first via scripts/prepush_suites.sh
-- the SHARED gate script that the ops layer's ship verb also runs, so hook and
nested-subprocess pushes meet one identical gate (one gate, two entrances):

    scripts/test_privacy_scan.sh          privacy-rule self-test
    scripts/privacy_scan.sh incremental   content scan against the verified frontier
    prototype/db_schema_test.py           contract schema gate
    prototype/run_manifest.py             26-case fixture manifest (all four R2 rungs)
    prototype/negative_test.py            80-case axiom-perturbation rejection
    prototype/metamorphic_test.py         18-invariant relabel/gauge/conjugate sweep

Any failure blocks the push with the failing tail.  Machine-local env setup lives in gitignored
.autotqft/env.local (the suites script sources it) -- nothing machine-specific is committed.
Bypass for emergencies: AUTOTQFT_SKIP_PREPUSH_GATE=1 (visible in the transcript, on you).
"""
import json
import os
import re
import subprocess
import sys

PUSH_RE = re.compile(r"\bgit\s+(?:[^|;&<>]*\s)?push\b")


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
    if payload.get("tool_name") != "Bash":
        return 0
    cmd = (payload.get("tool_input", {}) or {}).get("command", "") or ""
    # `git stash push/pop/apply` is not a remote push; strip before matching
    if not PUSH_RE.search(re.sub(r"\bstash\s+(?:push|pop|apply)\b", " ", cmd)):
        return 0
    if os.environ.get("AUTOTQFT_SKIP_PREPUSH_GATE") == "1":
        return 0
    root = repo_root()
    try:
        proc = subprocess.run(["sh", os.path.join(root, "scripts", "prepush_suites.sh")],
                              capture_output=True, text=True, cwd=root, timeout=900)
    except (subprocess.TimeoutExpired, OSError) as exc:
        # fail CLOSED: a hung or unrunnable gate must block the push, not slip past it
        sys.stderr.write("PUSH BLOCKED: pre-push gate could not complete (%s). "
                         "Fix the environment or bypass consciously with "
                         "AUTOTQFT_SKIP_PREPUSH_GATE=1.\n" % exc.__class__.__name__)
        return 2
    if proc.returncode != 0:
        tail = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip().splitlines()[-25:]
        sys.stderr.write(
            "PUSH BLOCKED: pre-push gate failed (exit %d).\n%s\n"
            "Fix the failure (or consciously bypass with AUTOTQFT_SKIP_PREPUSH_GATE=1 and "
            "say so in the conversation), then push again.\n"
            % (proc.returncode, "\n".join(tail)))
        return 2
    sys.stderr.write("pre-push gate: all focused suites passed.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
