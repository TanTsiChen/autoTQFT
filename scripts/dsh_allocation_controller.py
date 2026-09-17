#!/usr/bin/env python3
"""Allocation controller over `autotqft-dsh-run@v1` manifests (ADR 0051 D3, PRD FR-12).

Compares the deterministic-enumeration and model-selection proposal methods
of one program on terminal outcomes only, and moves discretionary proposal
slots toward the method with the better complete-verified distinct-identity
yield.  It reads completed accounted manifests and their worker ledgers; it
never reads external answer rows, running jobs, or novelty results.  A
deterministic exploration floor is always retained.  The document it writes
(`autotqft-dsh-allocation@v1`) is consumed by the dsh policy plugin as a
per-method proposal-slot cap; it decides no validity and has no authority.

Usage:
    python3 scripts/dsh_allocation_controller.py --program finite-symmetry \\
        [--slots 4] [--floor 1] [--min-terminal 4] [--out allocation.json] <run-roots...>
"""

from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
from pathlib import Path
import sys

CONTROLLER = "dsh-allocation-controller@v1"
SCHEMA = "autotqft-dsh-allocation@v1"
AUTHORITY = "untrusted_proposal_only_no_verdict_no_writer"
MANIFEST = "autotqft-dsh-run.json"
TERMINAL_POSITIVE = "verifier_positive_identity_terminal"
TERMINAL_OUTCOMES = frozenset({TERMINAL_POSITIVE, "verifier_rejection", "exact_parameter_rejection"})
METHOD_OF_KIND = {"deterministic_enumerator": "deterministic", "untrusted_worker": "model"}


def find_manifests(roots, max_depth=3):
    for root in roots:
        root = Path(root)
        if (root / MANIFEST).is_file():
            yield root / MANIFEST
            continue
        if not root.is_dir():
            continue
        base = len(root.parts)
        for directory, subdirectories, files in os.walk(root):
            if len(Path(directory).parts) - base >= max_depth:
                subdirectories[:] = []
            if MANIFEST in files:
                yield Path(directory) / MANIFEST
                subdirectories[:] = []


def _load_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _empty_metrics():
    return {"runs": set(), "proposed": 0, "validated": 0, "terminal": 0, "terminal_positive": 0,
            "verifier_rejections": 0, "exact_parameter_rejections": 0, "unresolved": 0,
            "identity_ids": set(), "verifier_cpu_seconds": 0.0,
            "validation_cpu_seconds": 0.0, "seconds_to_terminal": 0.0}


def observe(paths, program):
    """Fold completed accounted manifests of `program` into per-method metrics."""
    metrics = {"deterministic": _empty_metrics(), "model": _empty_metrics()}
    skipped = []
    for path in paths:
        document = _load_json(path)
        if document is None or document.get("schema") != "autotqft-dsh-run@v1":
            skipped.append((str(path), "not a run manifest"))
            continue
        body = document["body"]
        if body["program"]["name"] != program:
            continue
        if body["terminal"]["state"] != "completed":
            skipped.append((str(path), "terminal " + body["terminal"]["state"]))
            continue
        ledger = _load_json(Path(path).parent / "worker" / "ledger.json") or {}
        validations = {}
        for validation in ledger.get("validations", []):
            validations.setdefault(validation.get("candidate_record_id"), []).append(validation)
        costed = set()
        for candidate in body.get("candidates", []):
            method = METHOD_OF_KIND.get(candidate.get("producer_kind"))
            if method is None:
                skipped.append((str(path), "candidate %s without producer kind" % candidate["ordinal"]))
                continue
            m = metrics[method]
            m["runs"].add(document["run_record_id"])
            m["proposed"] += 1
            identifier = candidate["candidate_record_id"]
            attempts = validations.get(identifier, [])
            if not attempts:
                continue
            validation = attempts[-1]
            m["validated"] += 1
            outcome = validation.get("outcome")
            if identifier not in costed:
                # Include failed/repeated attempts once; repeated candidate rows
                # must not charge the same worker request again.
                child_cpu = sum(float(v.get("verifier_cpu_seconds") or 0.0) for v in attempts)
                m["verifier_cpu_seconds"] += child_cpu
                m["validation_cpu_seconds"] += child_cpu + sum(float(v.get("cpu_seconds") or 0.0) for v in attempts)
                costed.add(identifier)
            if outcome in TERMINAL_OUTCOMES:
                m["terminal"] += 1
                m["seconds_to_terminal"] += float(validation.get("seconds") or 0.0)
            if outcome == TERMINAL_POSITIVE:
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
    rendered = {}
    for method, m in metrics.items():
        distinct = len(m["identity_ids"])
        rendered[method] = {
            **{k: v for k, v in m.items() if k not in ("runs", "identity_ids")},
            "runs": len(m["runs"]), "distinct_identities": distinct,
            "distinct_identities_per_slot": round(distinct / m["proposed"], 4) if m["proposed"] else None,
            "verifier_cpu_per_distinct_identity": round(m["verifier_cpu_seconds"] / distinct, 3) if distinct else None,
            "verifier_cpu_seconds": round(m["verifier_cpu_seconds"], 3),
            "validation_cpu_per_distinct_identity": round(m["validation_cpu_seconds"] / distinct, 3) if distinct else None,
            "validation_cpu_seconds": round(m["validation_cpu_seconds"], 3),
            "seconds_to_terminal": round(m["seconds_to_terminal"], 3),
        }
    return rendered, skipped


def decide(metrics, slots, floor, min_terminal):
    """Split `slots` between the methods from terminal data; the calibration split stays until evidence suffices."""
    if floor < 1 or floor * 2 >= slots:
        raise ValueError("deterministic floor must be at least 1 and leave discretionary slots")
    calibration = {"deterministic_slots": slots // 2 + slots % 2, "model_slots": slots // 2}
    det, mod = metrics["deterministic"], metrics["model"]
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
        det_cpu, mod_cpu = det["validation_cpu_per_distinct_identity"], mod["validation_cpu_per_distinct_identity"]
        if det_cpu is not None and mod_cpu is not None and det_cpu != mod_cpu:
            winner = "deterministic" if det_cpu < mod_cpu else "model"
            reason = "equal yield %.4f per slot; %s spends less validation CPU per distinct identity (%.3f s against %.3f s)" % (
                det_yield, winner, min(det_cpu, mod_cpu), max(det_cpu, mod_cpu))
        else:
            return {**calibration, "changed": False, "reason": "equal yield and no validation-CPU tie-break; calibration split retained"}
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
    document = build(list(find_manifests(arguments.roots)), arguments.program, arguments.slots, arguments.floor, arguments.min_terminal)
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
