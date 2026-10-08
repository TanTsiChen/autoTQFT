#!/usr/bin/env python3
"""Allocation controller over `autotqft-dsh-run@v1` manifests (ADR 0051 D3, PRD FR-12).

Compares the deterministic-enumeration and model-selection proposal methods
of one program using all recorded proposal occurrences and verified terminal yield, and moves discretionary proposal
slots toward the method with the better complete-verified distinct-identity
yield. It retains available accounting from terminal runs, but a non-completed
or invalid selected record makes the comparison ineligible for reallocation.
A prelaunch record without its terminal manifest also keeps calibration;
it does not establish whether the run is still active or interrupted.
The controller never queries live processes, external answers or novelty. A
deterministic exploration floor is always retained.  The document it writes
(`autotqft-dsh-allocation@v1`) is consumed by the dsh policy plugin as a
per-method proposal-slot cap; it decides no validity and has no authority.

Usage:
    PYTHONPATH=prototype python3 scripts/dsh_allocation_controller.py --program finite-symmetry \\
        [--slots 4] [--floor 1] [--min-terminal 4] [--out allocation.json] <run-roots...>
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
from pathlib import Path
import sys

from dsh_yield_report import find_manifests, group_key, launch_record, load, worker_ledger, proposal_occurrences, sum_cpu_seconds

CONTROLLER = "dsh-allocation-controller@v1"
SCHEMA = "autotqft-dsh-allocation@v1"
AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"
MANIFEST = "autotqft-dsh-run.json"
TERMINAL_POSITIVE = "verifier_positive_identity_terminal"
VERIFIED_POSITIVES = frozenset({"verifier_positive", TERMINAL_POSITIVE})
TERMINAL_OUTCOMES = VERIFIED_POSITIVES | {"verifier_rejection", "exact_parameter_rejection"}
METHOD_OF_KIND = {"deterministic_enumerator": "deterministic", "untrusted_worker": "model"}


def _empty_metrics():
    return {"runs": set(), "proposed": 0, "validated": 0, "terminal": 0, "terminal_positive": 0,
            "verifier_rejections": 0, "exact_parameter_rejections": 0, "unresolved": 0, "proposal_failures": 0,
            "identity_ids": set(), "verifier_cpu_seconds": 0.0, "validation_cpu_seconds": 0.0,
            "validation_requests": 0, "seconds_to_terminal": 0.0}


def observe(paths, program):
    """Fold recorded attempts without choosing only successfully completed runs."""
    metrics = {"deterministic": _empty_metrics(), "model": _empty_metrics()}
    skipped = []
    eligible, labels = True, set()
    for path in paths:
        document = load(path)
        if document is None:
            missing = not Path(path).exists()
            launch = launch_record(Path(path).parent) if missing else {}
            if (launch.get("mode") == "run" and isinstance(launch.get("program"), str)
                    and launch["program"] and launch["program"] != program):
                continue  # A known different program is not this comparison arm.
            eligible = False
            skipped.append((str(path), "missing terminal run manifest" if missing else "not a run manifest"))
            continue
        body = document["body"]
        if body["program"]["name"] != program:
            continue
        if body["terminal"]["state"] != "completed":
            # Dropping an interrupted/failed arm can manufacture a favorable
            # yield or cost comparison. Keep its known attempts as diagnostics;
            # incomplete accounting cannot drive an automatic allocation.
            eligible = False
            skipped.append((str(path), "terminal " + body["terminal"]["state"]))
        labels.add(group_key(body))
        ledger = worker_ledger(Path(path).parent)
        occurrences = proposal_occurrences(body, ledger)
        if occurrences is None:
            eligible = False
            skipped.append((str(path), "missing or contradictory complete proposal accounting"))
            continue
        rows = ledger.get("validations")
        candidate_ids = {c["candidate_record_id"] for c in occurrences if "candidate_record_id" in c}
        if not isinstance(rows, list) or any(
                not isinstance(v, dict) or type(v.get("ordinal")) is not int or v["ordinal"] != i
                or not isinstance(v.get("candidate_record_id"), str) or v["candidate_record_id"] not in candidate_ids
                or not isinstance(v.get("outcome"), str)
                for i, v in enumerate(rows, 1)):
            eligible = False
            skipped.append((str(path), "missing or contradictory validation history"))
            continue
        validations = {}
        for validation in rows:
            validations.setdefault(validation["candidate_record_id"], []).append(validation)
        costed = set()
        for candidate in occurrences:
            method = METHOD_OF_KIND.get(candidate.get("producer_kind"))
            if method is None:
                eligible = False
                skipped.append((str(path), "candidate %s without producer kind" % candidate["ordinal"]))
                continue
            m = metrics[method]
            m["runs"].add(document["run_record_id"])
            m["proposed"] += 1
            if "candidate_record_id" not in candidate:
                m["proposal_failures"] += 1
                m["unresolved"] += candidate["outcome"] == "unresolved"
                continue  # An input/read failure is a cost, not a verified terminal.
            history = validations.get(candidate["candidate_record_id"], [])
            if not history:
                continue
            # Preserve the final recorded disposition per candidate, but pay
            # for every request. A retry is not another terminal candidate.
            validation = history[-1]
            if validation["outcome"] != candidate["outcome"]:
                eligible = False
                skipped.append((str(path), "candidate disposition differs from its final validation"))
                continue
            m["validated"] += 1
            if candidate["candidate_record_id"] not in costed:
                # All proposal occurrences count, but a worker request costs
                # once even when several occurrences share its candidate.
                m["validation_requests"] += len(history)
                m["verifier_cpu_seconds"] = sum_cpu_seconds([
                    m["verifier_cpu_seconds"], *(v.get("verifier_cpu_seconds") for v in history)])
                m["validation_cpu_seconds"] = sum_cpu_seconds([
                    m["validation_cpu_seconds"],
                    *(v.get(field) for v in history for field in ("cpu_seconds", "verifier_cpu_seconds"))])
                costed.add(candidate["candidate_record_id"])
            outcome = validation.get("outcome")
            if outcome in TERMINAL_OUTCOMES:
                m["terminal"] += 1
                m["seconds_to_terminal"] += float(validation.get("seconds") or 0.0)
            if outcome in VERIFIED_POSITIVES:
                m["terminal_positive"] += 1
                identity = validation.get("identity") or {}
                if identity.get("id"):
                    m["identity_ids"].add(identity["id"])
            elif outcome == "verifier_rejection":
                m["verifier_rejections"] += 1
            elif outcome == "exact_parameter_rejection":
                m["exact_parameter_rejections"] += 1
            elif outcome == "unresolved":
                m["unresolved"] += 1
    if len(labels) > 1:
        eligible = False
        skipped.append((program, "incomparable run method labels; choose one declared comparison"))
    rendered = {}
    for method, m in metrics.items():
        distinct = len(m["identity_ids"])
        child_cpu, validation_cpu = m["verifier_cpu_seconds"], m["validation_cpu_seconds"]
        rendered[method] = {
            **{k: v for k, v in m.items() if k not in ("runs", "identity_ids")},
            "runs": len(m["runs"]), "distinct_identities": distinct,
            "comparison_eligible": eligible,
            "distinct_identities_per_slot": round(distinct / m["proposed"], 4) if eligible and m["proposed"] else None,
            "verifier_cpu_per_distinct_identity": round(child_cpu / distinct, 3) if child_cpu is not None and distinct else None,
            "verifier_cpu_seconds": round(child_cpu, 3) if child_cpu is not None else None,
            "validation_cpu_per_distinct_identity": round(validation_cpu / distinct, 3)
                if validation_cpu is not None and distinct else None,
            "validation_cpu_seconds": round(validation_cpu, 3) if validation_cpu is not None else None,
            "seconds_to_terminal": round(m["seconds_to_terminal"], 3),
        }
    return rendered, skipped


def decide(metrics, slots, floor, min_terminal):
    """Split `slots` between the methods from terminal data; the calibration split stays until evidence suffices."""
    if floor < 1 or floor * 2 >= slots:
        raise ValueError("deterministic floor must be at least 1 and leave discretionary slots")
    calibration = {"deterministic_slots": slots // 2 + slots % 2, "model_slots": slots // 2}
    det, mod = metrics["deterministic"], metrics["model"]
    if any(not method.get("comparison_eligible", True) for method in (det, mod)):
        return {**calibration, "changed": False,
                "reason": "non-completed runs, incomplete accounting or incomparable method labels; calibration split retained"}
    if det["terminal"] < min_terminal or mod["terminal"] < min_terminal:
        return {**calibration, "changed": False,
                "reason": "insufficient terminal evidence: deterministic %d, model %d terminal outcomes; %d required per method" % (det["terminal"], mod["terminal"], min_terminal)}
    discretionary = slots - 2 * floor
    det_yield, mod_yield = det["distinct_identities_per_slot"] or 0.0, mod["distinct_identities_per_slot"] or 0.0
    if mod_yield > det_yield:
        winner, reason = "model", "model selection yields %.4f distinct verified identities per slot against %.4f" % (mod_yield, det_yield)
    elif det_yield > mod_yield:
        winner, reason = "deterministic", "deterministic enumeration yields %.4f distinct verified identities per slot against %.4f" % (det_yield, mod_yield)
    else:
        det_cpu, mod_cpu = det.get("validation_cpu_per_distinct_identity"), mod.get("validation_cpu_per_distinct_identity")
        if det_cpu is not None and mod_cpu is not None and det_cpu != mod_cpu:
            winner = "deterministic" if det_cpu < mod_cpu else "model"
            reason = "equal yield %.4f per slot; %s spends less complete validation CPU per distinct identity (%.3f s against %.3f s)" % (
                det_yield, winner, min(det_cpu, mod_cpu), max(det_cpu, mod_cpu))
        else:
            return {**calibration, "changed": False, "reason": "equal yield and no complete validation-CPU tie-break; calibration split retained"}
    decision = {"deterministic_slots": floor + (discretionary if winner == "deterministic" else 0),
                "model_slots": floor + (discretionary if winner == "model" else 0)}
    return {**decision, "changed": decision != calibration, "reason": reason}


def build(paths, program, slots, floor, min_terminal, now=None):
    metrics, skipped = observe(paths, program)
    decision = decide(metrics, slots, floor, min_terminal)
    return {
        "schema": SCHEMA, "controller": CONTROLLER, "authority": AUTHORITY,
        "program": program, "slots_per_run": slots, "deterministic_floor": floor, "min_terminal_per_method": min_terminal,
        "computed_utc": (now or _dt.datetime.now(_dt.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "calibration": {"deterministic_slots": slots // 2 + slots % 2, "model_slots": slots // 2},
        "allocation": {"deterministic_slots": decision["deterministic_slots"], "model_slots": decision["model_slots"]},
        "changed": decision["changed"], "reason": decision["reason"],
        "evidence": {"manifests": sorted(str(p) for p in paths), "skipped": skipped, "methods": metrics},
        "scientific_authority": False, "execution_authority": False, "allocation_learns_from_external_rows": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("roots", nargs="+")
    parser.add_argument("--program", default="finite-symmetry")
    parser.add_argument("--slots", type=int, default=4, help="proposal slots per run the allocation splits")
    parser.add_argument("--floor", type=int, default=1, help="deterministic exploration floor (slots per run)")
    parser.add_argument("--min-terminal", type=int, default=4, help="terminal outcomes required per method before any change")
    parser.add_argument("--out", default=None, help="write the allocation document here (fresh path) instead of stdout")
    arguments = parser.parse_args(argv)
    try:
        paths = list(find_manifests(arguments.roots))
    except ValueError as error:
        parser.error(str(error))
    document = build(paths, arguments.program, arguments.slots, arguments.floor, arguments.min_terminal)
    raw = json.dumps(document, indent=1, sort_keys=True) + "\n"
    document_sha = hashlib.sha256(raw.encode("utf-8")).hexdigest()
    if arguments.out:
        target = Path(arguments.out)
        if target.exists():
            print("allocation output must be a fresh path: " + str(target), file=sys.stderr)
            return 2
        target.write_text(raw, encoding="utf-8")
        print("%s deterministic=%d model=%d changed=%s sha256=%s -> %s" % (
            CONTROLLER, document["allocation"]["deterministic_slots"], document["allocation"]["model_slots"], document["changed"], document_sha[:12], target))
    else:
        sys.stdout.write(raw)
    return 0


if __name__ == "__main__":
    sys.exit(main())
