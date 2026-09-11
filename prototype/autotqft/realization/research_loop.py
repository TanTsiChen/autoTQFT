"""Bounded research from an explicitly checked candidate or completed episode.

This driver launches existing isolated roles and reopens their actual outputs.
It owns neither numerical policy, job lifetime, scientific grading nor retries.
Changed candidates return to the independent-check boundary.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess

from autotqft.realization import construction_research, study_handoff
from autotqft.realization.lattice_task import json_text


def run_loop(output, *, sources, policy, max_rounds, launch,
             successor_revision=None, successor_checks=(), completed_numerical_run=None, initial=False):
    """Execute at most max_rounds *additional* study/comparison/feedback rounds.

    With initial=True, first execute the selected candidate's initial study.
    The same additional-round allocation then applies after round zero freezes.
    Initial candidate selection and independent checking are caller boundaries.

    launch(program, prepared_task, fresh_run) returns the process exit code.
    It must enforce the ordinary isolated role boundary. No conversation or
    target-aware driver state is supplied to the numerical launch. Numerical
    policy is supplied independently by its owner. Every launch uses a fresh
    directory; an incomplete stage is retained and never automatically retried.
    An explicitly supplied completed next study may be reopened against the
    freshly prepared input, then consumed without repeating its computation.
    """
    if type(max_rounds) is not int or max_rounds < 0:
        raise ValueError("Select a nonnegative additional-round allocation.")
    completed_sources = {"numerical_run", "comparison_run", "feedback_run"}
    if (type(initial) is not bool or
            (initial and (completed_sources & sources.keys() or successor_revision is not None or successor_checks)) or
            (not initial and not completed_sources <= sources.keys())):
        raise ValueError("Select an initial checked candidate or a whole completed episode, without mixing their inputs.")
    root = Path(output).resolve()
    current = deepcopy(sources)
    for key, value in current.items():
        if key.endswith("_run"):
            current[key] = Path(value).resolve()
            if root.is_relative_to(current[key]):
                raise ValueError("Place the loop outside all original runs.")
    current["checks"] = [Path(path).resolve() for path in current["checks"]]
    if completed_numerical_run is not None:
        completed_numerical_run = Path(completed_numerical_run).resolve()
        if root.is_relative_to(completed_numerical_run):
            raise ValueError("Place the loop outside the completed numerical input.")
    episode = None if initial else study_handoff.inspect_episode(**current)
    root.mkdir(parents=True, exist_ok=False)

    def store(name, record):
        with (root / name).open("x", encoding="utf-8") as stream:
            stream.write(json_text(record))

    if initial:
        store("initial-request.json", {
            "sources": {key: [str(p) for p in value] if key == "checks" else str(value)
                        if isinstance(value, Path) else value for key, value in current.items()},
            "policy": deepcopy(policy), "additional_round_limit": max_rounds,
            "completed_numerical_run": str(completed_numerical_run) if completed_numerical_run else None,
            "scope": "Requested inputs only; no completed study or scientific qualification."})

    def freeze_round(ordinal):
        record = {"sources": {key: [str(p) for p in value] if key == "checks" else str(value)
                              if isinstance(value, Path) else value for key, value in current.items()},
                  "candidate_summary": episode["candidate_summary"],
                  "response": episode["feedback"]["responses"][-1]}
        store("round-%04d.json" % ordinal, record)

    completed = -1 if initial else 0
    if episode is not None:
        freeze_round(completed)

    def finish(status, **details):
        result = {"status": status, "additional_rounds_completed": max(completed, 0),
                  "additional_round_limit": max_rounds,
                  "initial_study_requested": initial, "initial_study_completed": initial and completed >= 0,
                  "last_completed_round": "round-%04d.json" % completed if episode is not None else None,
                  "candidate_summary": episode["candidate_summary"] if episode is not None else None,
                  "response": episode["feedback"]["responses"][-1] if episode is not None else None, **details,
                  "authority": "Operational continuation; no scientific acceptance or rejection."}
        store("result.json", result)
        return result

    while True:
        if episode is not None:
            response = episode["feedback"]["responses"][-1]
            if response["decision"] == "stop":
                return finish("stopped_by_proposer", stop_kind=response.get("stop_kind", "not_recorded"))
            if response["decision"] == "revise" and successor_revision is None:
                return finish("revision_required")
            if response["decision"] == "revise" and not successor_checks:
                return finish("successor_checks_required")
            if completed >= max_rounds:
                return finish("round_limit_reached")

        directory = root / ("step-%04d" % (completed + 1))
        directory.mkdir()
        stage = "prepare_initial" if episode is None else "prepare_followup"
        try:
            if episode is None:
                route = study_handoff.prepare_initial_task(directory / "numerical-input", policy=policy, **current)
            else:
                route = study_handoff.prepare_followup_task(directory / "numerical-input", policy=policy,
                    successor_revision=successor_revision, successor_checks=successor_checks, **current)
            store(str(directory.relative_to(root) / "route.json"), route)
            if not route["task_created"]:
                return finish(route["status"], pending_step=directory.name)
            selected = deepcopy(current)
            if successor_revision is not None:
                selected.update(proposal_run=current["feedback_run"], revision=successor_revision,
                                checks=list(successor_checks))
            selected["numerical_run"] = completed_numerical_run or directory / "numerical-run"
            category = route["category"] if episode is None else episode["category"]
            category_root = Path(current["category_run"]) / category["validations"][
                current["validation"] - 1]["retained_root"]
            for program in ("numerical-study", "target-comparison", "lattice-proposal"):
                stage = program
                if program == "numerical-study":
                    task, run = directory / "numerical-input", selected["numerical_run"]
                elif program == "target-comparison":
                    task, run = directory / "comparison-input", directory / "comparison-run"
                    study_handoff.prepare_comparison_task(task, proposal_run=selected["proposal_run"],
                        revision=selected["revision"], category_root=category_root,
                        numerical_run=selected["numerical_run"], reviews=selected["checks"])
                    selected["comparison_run"] = run
                else:
                    task, run = directory / "feedback-input", directory / "feedback-run"
                    base = directory / "feedback-base"
                    study_handoff.prepare_feedback_task(base, comparison_run=selected["comparison_run"])
                    construction_research.prepare_construction_task(task, base_task=base,
                        research_run=current.get("feedback_run", current["proposal_run"]))
                    selected["feedback_run"] = run
                # Record the requested stage before any external process starts.
                store(str(directory.relative_to(root) / (program + ".json")),
                      {"program": program, "task": task.name, "run": str(run),
                       "completed_input": program == "numerical-study" and completed_numerical_run is not None})
                if program == "numerical-study" and completed_numerical_run is not None:
                    study_handoff.reopen_followup(route, run)
                    continue
                code = launch(program, task, run)
                if type(code) is not int or code != 0:
                    return finish("stage_incomplete", stage=stage, pending_step=directory.name,
                                  launch_returncode=code if type(code) is int else None)
                if program == "numerical-study":
                    study_handoff.reopen_followup(route, run)
                elif program == "target-comparison":
                    study_handoff.reopen_comparison(run)
            next_episode = study_handoff.inspect_episode(**selected)
        except (Exception, KeyboardInterrupt) as exc:
            # Logs and original artifacts retain the actual error; never echo
            # environment/credential-bearing exception text into the summary.
            return finish("stage_incomplete", stage=stage, pending_step=directory.name,
                          error_type=type(exc).__name__)
        current, episode = selected, next_episode
        completed += 1
        freeze_round(completed)
        successor_revision, successor_checks = None, ()
        completed_numerical_run = None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("category-run", "proposal-run", "revision"):
        parser.add_argument("--" + flag, required=True)
    for flag in ("numerical-run", "comparison-run", "feedback-run"):
        parser.add_argument("--" + flag)
    parser.add_argument("--initial", action="store_true", help="Start the first study from the explicit checked candidate; omit completed-episode inputs.")
    parser.add_argument("--validation", type=int, required=True)
    parser.add_argument("--check", action="append", required=True)
    parser.add_argument("--policy", required=True, help="Numerical-side policy; never generated from target feedback.")
    parser.add_argument("--max-rounds", type=int, required=True, help="Additional rounds, not a physical convergence criterion.")
    parser.add_argument("--output", required=True)
    parser.add_argument("--pool", required=True, help="Existing numerical execution pool; every round gets a fresh task-bound connection.")
    parser.add_argument("--threads", type=int, help="Per-call numerical allocation; defaults to the existing numerical thread resolver.")
    parser.add_argument("--review-after-seconds", type=float, required=True)
    parser.add_argument("--successor-revision")
    parser.add_argument("--successor-check", action="append", default=[])
    parser.add_argument("--completed-numerical-run", help="Explicit whole completed next study; reopen exact prepared inputs and continue at comparison without a new solve.")
    args = parser.parse_args()
    prior = [args.numerical_run, args.comparison_run, args.feedback_run]
    if (args.initial and (any(prior) or args.successor_revision or args.successor_check) or
            not args.initial and not all(prior)):
        parser.error("Use --initial with the checked candidate, or supply all three completed-episode runs.")
    launcher = Path(__file__).resolve().parents[3] / "integrations/dsh/packages/bundle/lib/launch.js"
    policy = json.loads(Path(args.policy).read_bytes())
    if type(policy.get("memory_bytes")) is not int or policy["memory_bytes"] <= 0:
        parser.error("The numerical policy must declare a positive memory_bytes allocation for persistent execution.")

    def launch(program, task, run):
        flags = {"numerical-study": "--numerical-task", "target-comparison": "--comparison-task",
                 "lattice-proposal": "--lattice-task"}
        command = ["node", str(launcher), "--program", program, flags[program], str(task), "--run-root", str(run)]
        if program == "lattice-proposal":
            command.append("Read the prepared feedback task and respond to previous with all required evidence and a reasoned research decision.")
        environment = dict(os.environ)
        environment.pop("AUTOTQFT_NUMERICAL_EXECUTION", None)
        environment.pop("AUTOTQFT_NUMERICAL_CONTEXT", None)
        if program == "numerical-study":
            from autotqft.realization.numerical_jobs import prepare
            receipt = run.parent / "numerical-execution.json"
            prepare(task, args.pool, receipt, threads=args.threads, memory_bytes=policy["memory_bytes"],
                    review_after_seconds=args.review_after_seconds)
            environment["AUTOTQFT_NUMERICAL_EXECUTION"] = str(receipt)
        # The shared launcher owns local model/auth settings and role isolation.
        # No shell, credential copying, automatic fallback or solver cancellation.
        with (run.parent / (program + ".log")).open("xb") as stream:
            return subprocess.run(command, env=environment, stdout=stream, stderr=subprocess.STDOUT, check=False).returncode

    sources = {key: getattr(args, key) for key in (
        "category_run", "validation", "proposal_run", "revision", "numerical_run", "comparison_run", "feedback_run")
        if getattr(args, key) is not None}
    sources["checks"] = args.check
    result = run_loop(args.output, sources=sources, policy=policy,
                      max_rounds=args.max_rounds, launch=launch, successor_revision=args.successor_revision,
                      successor_checks=args.successor_check, completed_numerical_run=args.completed_numerical_run,
                      initial=args.initial)
    print(json_text(result))
    return 1 if result["status"] == "stage_incomplete" else 0


if __name__ == "__main__":
    raise SystemExit(main())
