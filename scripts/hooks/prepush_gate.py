"""PreToolUse hook: the development-push gate, mechanized.

Repository governance (run the tests and checks that currently exist before a push,
docs/REPOSITORY_GOVERNANCE.md) was previously discipline-only; this hook enforces it.  When
the agent is about to `git push`, this hook delegates to the installed native
Git pre-push hook.  If that vendor-neutral hook is not installed, this hook
runs scripts/prepush_suites.sh once as a fallback.  It never deliberately
stacks two identical gate executions.  Scientific-milestone and production-
activation propositions have their own stronger gates; a push pass grants
neither.

    scripts/test_privacy_scan.sh          privacy-rule self-test
    scripts/privacy_scan.sh incremental   content scan against the verified frontier
    prototype/db_schema_test.py           contract schema gate
    prototype/run_manifest.py             26-case fixture manifest (all four R2 rungs)
    prototype/negative_test.py            80-case axiom-perturbation rejection
    prototype/metamorphic_test.py         18-invariant relabel/gauge/conjugate sweep

Any failure blocks the push.  Output streams while the gate runs so a long exact
calculation remains observable.  No elapsed-time limit changes a scientific or
engineering result.  Machine-local env setup lives in gitignored .autotqft/env.local
(the suites script sources it) -- nothing machine-specific is committed.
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


def native_prepush_gate_installed(root):
    """Return whether this checkout delegates pushes to the committed hook."""
    try:
        result = subprocess.run(
            ["git", "-C", root, "config", "--path", "--get",
             "core.hooksPath"],
            capture_output=True, text=True)
    except OSError:
        return False
    if result.returncode != 0:
        return False
    configured = (result.stdout or "").strip()
    if not configured:
        return False
    path = configured if os.path.isabs(configured) else os.path.join(
        root, configured)
    expected = os.path.join(root, "scripts", "githooks")
    return (
        os.path.realpath(path) == os.path.realpath(expected) and
        os.path.isfile(os.path.join(expected, "pre-push")))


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
    if native_prepush_gate_installed(root):
        sys.stderr.write(
            "development-push gate delegated to the native Git pre-push "
            "hook; no duplicate harness execution.\n")
        return 0
    try:
        proc = subprocess.run(
            ["sh", os.path.join(root, "scripts", "prepush_suites.sh")],
            cwd=root)
    except OSError as exc:
        # Fail closed when the gate cannot be started.  Elapsed time alone is
        # never a scientific failure and therefore has no hard cutoff here.
        sys.stderr.write("PUSH BLOCKED: development-push gate could not run (%s). "
                         "Fix the environment or bypass consciously with "
                         "AUTOTQFT_SKIP_PREPUSH_GATE=1.\n" % exc.__class__.__name__)
        return 2
    if proc.returncode != 0:
        sys.stderr.write(
            "PUSH BLOCKED: development-push gate failed (exit %d).\n"
            "Fix the failure (or consciously bypass with AUTOTQFT_SKIP_PREPUSH_GATE=1 and "
            "say so in the conversation), then push again.\n"
            % proc.returncode)
        return 2
    sys.stderr.write(
        "development-push gate passed; no scientific milestone or release "
        "authority follows.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
