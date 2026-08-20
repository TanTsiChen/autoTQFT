"""PreToolUse hook: the development-push gate, mechanized.

Repository governance (run the tests and checks that currently exist before a push,
docs/REPOSITORY_GOVERNANCE.md) was previously discipline-only; this hook enforces it.  When
the agent is about to `git push`, this lightweight hook verifies that the
installed native Git pre-push hook owns the gate and then delegates to it.  If
that vendor-neutral hook is not installed, the harness blocks the push and
asks the contributor to install it; the harness never hosts the long-running
scientific calculation and never stacks two identical gate executions.
Scientific-milestone and production-activation propositions have their own
stronger gates; a push pass grants neither.

    scripts/validation_gate_policy.py  G0--G6 routing contract, no verdict
    scripts/test_privacy_scan.sh          privacy-rule self-test
    scripts/privacy_scan.sh incremental   content scan against the verified frontier
    prototype/db_schema_test.py           contract schema gate
    prototype/run_manifest.py             26-case fixture manifest (all four R2 rungs)
    prototype/negative_test.py            80-case axiom-perturbation rejection
    prototype/metamorphic_test.py         18-invariant relabel/gauge/conjugate sweep

Any missing native hook blocks the push before Git starts.  Once delegated,
output streams from Git's native hook so a long exact calculation remains
observable.  No harness elapsed-time limit changes a scientific or engineering
result.  Machine-local env setup lives in gitignored .autotqft/env.local (the
native suites script sources it) -- nothing machine-specific is committed.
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
    native_hook = os.path.join(expected, "pre-push")
    return (
        os.path.realpath(path) == os.path.realpath(expected) and
        os.path.isfile(native_hook) and os.access(native_hook, os.X_OK))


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
    sys.stderr.write(
        "PUSH BLOCKED: the repository-native pre-push hook is not installed. "
        "Run ./scripts/install_githooks.sh, then retry; do not move the "
        "scientific gate into the harness timeout boundary.\n")
    return 2


if __name__ == "__main__":
    sys.exit(main())
