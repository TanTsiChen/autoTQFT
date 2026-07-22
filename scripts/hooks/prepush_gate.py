"""PreToolUse hook: the pre-push test gate, mechanized.

Repository governance ("run all available tests before a push", docs/REPOSITORY_GOVERNANCE.md)
was previously discipline-only; this hook enforces it.  When the agent is about to `git push`,
the focused suites run first (~30 s total, measured 2026-07-22):

    scripts/test_privacy_scan.sh          privacy-rule self-test
    prototype/db_schema_test.py           contract schema gate
    prototype/run_manifest.py             26-case fixture manifest (all four R2 rungs)
    prototype/negative_test.py            80-case axiom-perturbation rejection
    prototype/metamorphic_test.py         18-invariant relabel/gauge/conjugate sweep

Any failure blocks the push with the failing tail.  Suites needing Julia/Singular or external
corpora are deliberately NOT here (env-dependent; run them via their campaign drivers).
Bypass for emergencies: AUTOTQFT_SKIP_PREPUSH_GATE=1 (visible in the transcript, on you).
"""
import json
import os
import re
import subprocess
import sys

PUSH_RE = re.compile(r"\bgit\s+(?:[^|;&<>]*\s)?push\b")
CONDA = "source ~/miniforge3/etc/profile.d/conda.sh && conda activate instrMCPdev"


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
    suites = [
        ("privacy self-test", "./scripts/test_privacy_scan.sh"),
        ("db_schema_test", CONDA + " && cd prototype && python db_schema_test.py"),
        ("run_manifest", CONDA + " && cd prototype && python run_manifest.py"),
        ("negative_test", CONDA + " && cd prototype && python negative_test.py"),
        ("metamorphic_test", CONDA + " && cd prototype && python metamorphic_test.py"),
    ]
    for name, sh in suites:
        try:
            proc = subprocess.run(["bash", "-c", sh], capture_output=True, text=True,
                                  cwd=root, timeout=600)
        except (subprocess.TimeoutExpired, OSError) as exc:
            # fail CLOSED: a hung or unrunnable suite must block the push, not slip past it
            sys.stderr.write("PUSH BLOCKED: pre-push gate could not complete '%s' (%s). "
                             "Fix the environment or bypass consciously with "
                             "AUTOTQFT_SKIP_PREPUSH_GATE=1.\n" % (name, exc.__class__.__name__))
            return 2
        if proc.returncode != 0:
            tail = ((proc.stdout or "") + "\n" + (proc.stderr or "")).strip().splitlines()[-25:]
            sys.stderr.write(
                "PUSH BLOCKED: pre-push gate failed at '%s' (exit %d).\n%s\n"
                "Fix the failure (or consciously bypass with AUTOTQFT_SKIP_PREPUSH_GATE=1 and "
                "say so in the conversation), then push again.\n"
                % (name, proc.returncode, "\n".join(tail)))
            return 2
    sys.stderr.write("pre-push gate: all focused suites passed.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
