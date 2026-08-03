#!/usr/bin/env python3
"""Breakpoint trial driver for the sandboxed theory-reproduction kinds.

Enqueues one trial task through the committed ledger CLI, then drives
``AgentSystem.step`` through up to N attempts on the requested backend, printing
the per-attempt verdict, the verifier's ``TRIAL-VERDICT`` feedback line, the
accepted artifact path, and the sandbox record summary.  A final BREAKPOINT
REPORT block collects the whole sequence.

With ``--inject-wrong`` the first session is forced onto the ``fake`` backend fed
a sign-flipped Ising presentation, so the REJECTED -> feedback -> correction path
is exercised deterministically before the real backend takes over on the
remaining attempts (which receive that verdict in their prompt through the
ordinary retry note).  ``--backend fake`` is a hermetic testing mode: no docker,
no model, correction fed from the committed Ising presentation.  The injection
and fake feeds are DRIVER-level test controls; they add no executor machinery and
have no scientific authority -- the committed exact checkers still issue every
verdict.

Ledger writes go only through ``scripts/task_ledger.py``; the driver never
touches the ledger file directly and never commits its residue.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))          # harness/sandbox -> repo root
sys.path.insert(0, os.path.join(_ROOT, "harness", "system"))
import agent_system                                       # noqa: E402

# The committed Ising presentation is a DRIVER test control: the sign-flipped
# copy is the deterministic injected failure, and the pristine copy is what the
# fake backend "corrects" to.  Neither is ever shown to a real session -- the
# prompt builder deliberately names no fixture.
_ISING_PRESENTATION = os.path.join(
    _ROOT, "prototype", "fixtures", "braided", "ising.json")


def _hermetic_fake(system_prompt, task_prompt, budget_s, tools=(), cwd=None,
                   sandbox=None):
    """Test double: return AUTOTQFT_AGENT_FAKE_OUTPUT, tolerate (and ignore) a
    sandbox context, and attach NO sandbox_record so the run stays unsandboxed
    (the manifest then carries no sandbox block, proving the fake path)."""
    path = os.environ.get("AUTOTQFT_AGENT_FAKE_OUTPUT")
    if not path:
        raise agent_system.RunnerError(
            "fake backend needs AUTOTQFT_AGENT_FAKE_OUTPUT=<file>")
    return {"text": open(path).read(), "model": "fake"}


def _write_broken_ising(tmpdir):
    """The committed Ising presentation with one R-symbol sign-flipped: PROVED
    through the pentagon, DISPROVED at the hexagon (residue I)."""
    spec = json.load(open(_ISING_PRESENTATION))
    spec["r_symbols"]["sigma|sigma|1"] = "exp(I*pi/8)"
    path = os.path.join(tmpdir, "broken_ising.json")
    with open(path, "w") as handle:
        json.dump(spec, handle)
    return path


def _feedback_line(text):
    if not text:
        return None
    index = text.find("TRIAL-VERDICT:")
    return text[index:] if index >= 0 else None


def _sandbox_summary(record, egress_log):
    if not record:
        return "unsandboxed backend (no sandbox record)"
    lines = [
        "image %s" % record.get("image_digest"),
        "resolved allowlist: %s" % ", ".join(record.get("resolved_allowlist") or []),
        "env names: %s" % ", ".join(record.get("env_names") or []),
        "workspace: %s" % record.get("workspace"),
    ]
    if egress_log and os.path.isfile(egress_log):
        tail = open(egress_log).read().strip().splitlines()[-5:]
        if tail:
            lines.append("egress log tail: %s" % " | ".join(tail))
    return "; ".join(lines)


def _adjudicator_of(system, result):
    if result.get("manifest"):
        try:
            manifest = json.load(
                open(os.path.join(system.root, result["manifest"])))
            return manifest.get("adjudicator")
        except OSError:
            return None
    return None


def _print_attempt(entry):
    print("--- attempt %d [%s] -> %s" % (
        entry["attempt"], entry["backend"], entry["verdict"]))
    if entry.get("adjudicator"):
        print("    adjudicator: %s" % entry["adjudicator"])
    if entry.get("feedback"):
        print("    feedback: %s" % entry["feedback"])
    if entry.get("artifact"):
        print("    artifact: %s" % entry["artifact"])
    print("    %s" % entry["sandbox"])
    sys.stdout.flush()


def _print_report(task_id, kind_name, args, report, final_verdict):
    print("")
    print("=" * 72)
    print("BREAKPOINT REPORT")
    print("=" * 72)
    print("task: %s" % task_id)
    print("kind: %s" % kind_name)
    print("target: %s  backend: %s  assisted: %s  inject_wrong: %s" % (
        args.target, args.backend, args.assisted, args.inject_wrong))
    print("-" * 72)
    for entry in report:
        print("attempt %d [%s]: %s" % (
            entry["attempt"], entry["backend"], entry["verdict"]))
        if entry.get("adjudicator"):
            print("    adjudicator: %s" % entry["adjudicator"])
        if entry.get("feedback"):
            print("    feedback:    %s" % entry["feedback"])
        if entry.get("artifact"):
            print("    artifact:    %s" % entry["artifact"])
        print("    sandbox:     %s" % entry["sandbox"])
    print("-" * 72)
    print("final verdict: %s" % (final_verdict or "NONE"))
    print("outcome: %s" % (
        "ACCEPTED (reproduction verified)" if final_verdict == "ACCEPTED"
        else "NOT ACCEPTED"))
    print("=" * 72)
    sys.stdout.flush()


def _use_test_ledger():
    """Trials are tests: route every ledger read/write (this process and the
    task_ledger.py subprocesses, via the inherited environment) to the
    gitignored test_trials/ ledger, never the canonical tasks/ledger.jsonl."""
    test_dir = os.path.join(_ROOT, "test_trials")
    os.makedirs(test_dir, exist_ok=True)
    os.environ["AUTOTQFT_LEDGER_DIR"] = test_dir
    print("test ledger: test_trials/ledger.jsonl (canonical ledger untouched)")


def main(argv=None):
    _use_test_ledger()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--backend", required=True,
                    choices=["claude-cli", "codex-cli", "fake"])
    ap.add_argument("--target", required=True,
                    choices=sorted(agent_system._TRIAL_TARGETS))
    ap.add_argument("--assisted", action="store_true",
                    help="use the tool-assisted trial kind (persistent workspace)")
    ap.add_argument("--inject-wrong", action="store_true",
                    help="force a deterministic broken-Ising REJECTED session first")
    ap.add_argument("--attempts", type=int, default=3,
                    help="real attempts on the requested backend (default 3)")
    args = ap.parse_args(argv)

    if args.attempts < 1:
        raise SystemExit("--attempts must be at least 1")

    kind_name = ("theory-reproduction-trial-assisted" if args.assisted
                 else "theory-reproduction-trial")
    system = agent_system.AgentSystem()
    if kind_name not in system.kinds:
        raise SystemExit("trial kind %s is not registered" % kind_name)

    ledger_cli = os.path.join(_ROOT, "scripts", "task_ledger.py")
    task_id = "TRIAL-%s-%d" % (args.target.replace("_", "-"), int(time.time()))
    directive = json.dumps(
        {"kind": kind_name, "params": {"target": args.target}},
        sort_keys=True, separators=(",", ":"))
    subprocess.run(
        [sys.executable, ledger_cli, "add", task_id,
         "breakpoint trial: reproduce %s" % args.target,
         "--note", "exec: " + directive],
        check=True)
    print("enqueued %s (%s) target=%s via the committed ledger CLI" % (
        task_id, kind_name, args.target))

    # Session plan: an optional injected fake+broken session, then the real
    # attempts on the requested backend.
    plan = []
    if args.inject_wrong:
        plan.append(("fake", "broken"))
    for _ in range(args.attempts):
        plan.append((args.backend, "correct" if args.backend == "fake" else "model"))

    fake_used = any(backend == "fake" for backend, _ in plan)
    saved_fake = agent_system.BACKENDS.get("fake")
    if fake_used:
        agent_system.BACKENDS["fake"] = _hermetic_fake

    tmpdir = tempfile.mkdtemp(prefix="trial_breakpoint_")
    report = []
    final_verdict = None
    try:
        for index, (backend, feed) in enumerate(plan, start=1):
            if backend == "fake":
                os.environ["AUTOTQFT_AGENT_FAKE_OUTPUT"] = (
                    _write_broken_ising(tmpdir) if feed == "broken"
                    else _ISING_PRESENTATION)
            else:
                os.environ.pop("AUTOTQFT_AGENT_FAKE_OUTPUT", None)
            try:
                result = system.step(backend=backend, task_id=task_id)
            except SystemExit as exc:
                report.append({
                    "attempt": index, "backend": backend,
                    "verdict": "NOT_ELIGIBLE",
                    "sandbox": "n/a", "feedback": str(exc)})
                _print_attempt(report[-1])
                break
            run_dir = os.path.join(
                system.work, "agent_runs", result.get("run", ""))
            entry = {
                "attempt": index,
                "backend": backend,
                "verdict": result["verdict"],
                "adjudicator": _adjudicator_of(system, result),
                "feedback": _feedback_line(result.get("detail")),
                "artifact": result.get("artifact"),
                "sandbox": _sandbox_summary(
                    result.get("sandbox"),
                    os.path.join(run_dir, "egress.log")),
            }
            report.append(entry)
            _print_attempt(entry)
            final_verdict = result["verdict"]
            if result["verdict"] == "ACCEPTED":
                break
    finally:
        if fake_used and saved_fake is not None:
            agent_system.BACKENDS["fake"] = saved_fake
        os.environ.pop("AUTOTQFT_AGENT_FAKE_OUTPUT", None)

    _print_report(task_id, kind_name, args, report, final_verdict)
    return 0 if final_verdict == "ACCEPTED" else 1


if __name__ == "__main__":
    sys.exit(main())
