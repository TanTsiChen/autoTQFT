#!/usr/bin/env python3
"""Yield report over `autotqft-dsh-run@v1` manifests, grouped by program and method label.

Counts what the manifests and worker ledgers say: runs, proposed candidates,
validation requests, terminal positive verifier outcomes, distinct braided
identities, and validation CPU per terminal positive.  A second table attributes
the same counts, the failed executions and the diagnostic verifier CPU to each
generated-method version label (`dsh-generated-method@v1:<name>@v<k>` and
`dsh-reused-generated-method@v1:<name>@v<k>`) joined from the worker ledger.
It reads; it decides nothing.  A terminal positive is retained evidence owned
by the evidence owner, not novelty; a distinct identity is distinct among the
runs scanned, not against any census.

Usage:
    python3 scripts/dsh_yield_report.py <run-root-or-parent> [...] [--json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys

MANIFEST = "autotqft-dsh-run.json"
TERMINAL_POSITIVE = "verifier_positive_identity_terminal"
METHOD_RULESETS = ("dsh-generated-method@v1", "dsh-reused-generated-method@v1")
# Mirror of the method-development worker's outcome classes: a counterexample
# is a verifier receipt that says DISPROVED, surfaced by the shared validate
# verb inside the owner's rejection message; every other exact rejection is a
# contract rejection (a nonresult).
DISPROVED = re.compile(r"receipt outcome DISPROVED\b")
OUTCOME_COLUMNS = ("terminal_positive", "counterexamples", "contract_rejections", "unsupported", "unresolved", "not_validated")


def find_manifests(roots, max_depth=3):
    for root in roots:
        root = Path(root)
        if (root / MANIFEST).is_file():
            yield root / MANIFEST
            continue
        if not root.is_dir():
            continue
        base_depth = len(root.parts)
        for directory, subdirectories, files in os.walk(root):
            depth = len(Path(directory).parts) - base_depth
            if depth >= max_depth:
                subdirectories[:] = []
            if MANIFEST in files:
                yield Path(directory) / MANIFEST
                subdirectories[:] = []


def load(path):
    try:
        document = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if document.get("schema") != "autotqft-dsh-run@v1" or not isinstance(document.get("body"), dict):
        return None
    return document


def identity_ids(run_dir, body):
    """Identity ids of terminal positives: from the worker ledger when present, else from RESULT.json files."""
    ids = []
    ledger_path = run_dir / "worker" / "ledger.json"
    try:
        ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
        for row in ledger.get("validations", []):
            if row.get("outcome") == TERMINAL_POSITIVE and isinstance(row.get("identity"), dict) and row["identity"].get("id"):
                ids.append(row["identity"]["id"])
        return ids
    except (OSError, ValueError, AttributeError):
        pass
    for candidate in body.get("candidates", []):
        if candidate.get("outcome") != TERMINAL_POSITIVE:
            continue
        reference = (candidate.get("identity") or {}).get("retained_root_reference")
        for result in sorted((run_dir / "validations").glob("*/RESULT.json")) if (run_dir / "validations").is_dir() else []:
            try:
                document = json.loads(result.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if document.get("result_id") == reference:
                ids.append(document["body"]["braided_category_identity"]["id"])
    return ids


def tools_digest(label):
    return hashlib.sha256(json.dumps(sorted(label.get("configured_tools") or [])).encode("utf-8")).hexdigest()[:8]


def group_key(body):
    """One row per method label: program, route, model, ruleset, effort, feedback-round count, and configured tools (ADR 0054 D7; decisions 9 and 28)."""
    label = body["program"]["method_label"]
    return (body["program"]["name"], label.get("route") or "-", label.get("model") or "-", label["ruleset"], body["dsh"].get("reasoning_effort") or "-",
            int(label.get("feedback_round_count", 0)), tools_digest(label))


def report(paths):
    groups = {}
    for path in paths:
        document = load(path)
        if document is None:
            continue
        body = document["body"]
        key = group_key(body)
        group = groups.setdefault(key, {
            "program": key[0], "route": key[1], "model": key[2], "ruleset": key[3], "reasoning_effort": key[4],
            "feedback_round_count": key[5], "configured_tools_sha8": key[6],
            "runs": 0, "completed_runs": 0, "candidates": 0, "deterministic_candidates": 0, "model_candidates": 0,
            "validation_requests": 0, "validation_denials": 0,
            "terminal_positive": 0, "verifier_rejections": 0, "unresolved": 0, "identity_ids": set(),
            "verifier_cpu_seconds": 0.0, "validation_cpu_seconds": 0.0,
            "wall_seconds": 0.0, "run_records": [],
        })
        group["runs"] += 1
        group["completed_runs"] += 1 if body["terminal"]["state"] == "completed" else 0
        group["candidates"] += len(body.get("candidates", []))
        group["deterministic_candidates"] += sum(1 for c in body.get("candidates", []) if c.get("producer_kind") == "deterministic_enumerator")
        group["model_candidates"] += sum(1 for c in body.get("candidates", []) if c.get("producer_kind") == "untrusted_worker")
        for request in body.get("validation_requests", []):
            if request["policy_decision"] == "deny":
                group["validation_denials"] += 1
                continue
            group["validation_requests"] += 1
            # Request CPU already includes the Python parent and its children.
            # Use original requests even when an old terminal lacks the aggregate.
            group["validation_cpu_seconds"] += float(request.get("cpu_seconds") or 0.0)
            if request["outcome"] == TERMINAL_POSITIVE:
                group["terminal_positive"] += 1
            elif request["outcome"] == "verifier_rejection":
                group["verifier_rejections"] += 1
            elif request["outcome"] == "unresolved":
                group["unresolved"] += 1
        group["identity_ids"].update(identity_ids(Path(path).parent, body))
        group["verifier_cpu_seconds"] += float(body["terminal"].get("verifier_cpu_seconds", 0.0))
        group["wall_seconds"] += float(body["terminal"].get("seconds", 0.0))
        group["run_records"].append(document.get("run_record_id"))
    rows = []
    for key in sorted(groups):
        group = groups[key]
        positives = group["terminal_positive"]
        rows.append({
            **{k: v for k, v in group.items() if k != "identity_ids"},
            "distinct_identities": len(group["identity_ids"]),
            "verifier_cpu_seconds": round(group["verifier_cpu_seconds"], 3),
            "validation_cpu_seconds": round(group["validation_cpu_seconds"], 3),
            "validation_cpu_per_terminal_positive": round(group["validation_cpu_seconds"] / positives, 3) if positives else None,
            "wall_seconds": round(group["wall_seconds"], 1),
            "verifier_cpu_per_terminal_positive": round(group["verifier_cpu_seconds"] / positives, 3) if positives else None,
        })
    return rows


def _candidate_outcome(validations):
    if not validations:
        return "not_validated"
    if any(v.get("outcome") == "verifier_rejection" and v.get("stage") == "verification" and DISPROVED.search(v.get("reason") or "")
           for v in validations):
        return "counterexamples"
    if any(v.get("outcome") == "verifier_rejection" for v in validations):
        return "contract_rejections"
    if any(v.get("outcome") == TERMINAL_POSITIVE for v in validations):
        return "terminal_positive"
    return "unsupported" if validations[-1].get("outcome") == "unsupported" else "unresolved"


def _ledger(run_dir):
    try:
        return json.loads((run_dir / "worker" / "ledger.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def method_report(paths):
    """One row per generated-method version label across the scanned runs, joined from each run's worker ledger."""
    groups = {}
    for path in paths:
        document = load(path)
        if document is None:
            continue
        body = document["body"]
        ledger = _ledger(Path(path).parent)
        if ledger is None:
            continue
        state = ledger.get("method_development") or {}
        label = body["program"]["method_label"]
        base = (body["program"]["name"], label.get("route") or "-", label.get("model") or "-", body["dsh"].get("reasoning_effort") or "-")
        validations = {}
        for row in ledger.get("validations", []):
            validations.setdefault(row.get("candidate_record_id"), []).append(row)
        # Rows are keyed by the exact version identity (statement, source and
        # kit digests), never by name and number alone: two runs proposing
        # different implementations under one name stay apart.
        identities = {(v.get("name"), v.get("version")): v.get("version_id") for v in state.get("versions", [])}
        # A reused experiment names its reuse record (`<root>:<name>@v<k>`), so two
        # roots holding different implementations of one name stay apart.
        reuse_identities = {r.get("reuse_of"): r.get("version_id") for r in state.get("reuses", [])}

        def group_of(name, version, reused):
            ruleset = "%s:%s@v%s" % (METHOD_RULESETS[1] if reused else METHOD_RULESETS[0], name, version)
            version_id = (reuse_identities.get(reused) if reused else identities.get((name, version))) or "-"
            return groups.setdefault(base + (ruleset, version_id), {
                "program": base[0], "route": base[1], "model": base[2], "reasoning_effort": base[3], "ruleset": ruleset,
                "version_id": version_id,
                "run_records": set(), "experiments": 0, "experiment_classes": {}, "failed_executions": 0, "candidates": 0,
                **{column: 0 for column in OUTCOME_COLUMNS}, "identity_ids": set(),
                "verifier_cpu_seconds": 0.0, "validation_cpu_seconds": 0.0,
                "diagnostic_cpu_seconds": 0.0, "qualified_runs": 0, "revoked_runs": 0})

        for experiment in state.get("experiments", []):
            group = group_of(experiment.get("name"), experiment.get("version"), experiment.get("reuse_of") or None)
            group["run_records"].add(document.get("run_record_id"))
            group["experiments"] += 1
            cls = experiment.get("classification") or "unclassified"
            group["experiment_classes"][cls] = group["experiment_classes"].get(cls, 0) + 1
            if cls != "candidate_written":
                group["failed_executions"] += 1
                continue
            group["candidates"] += 1
            rows = validations.get(experiment.get("candidate_record_id"), [])
            group[_candidate_outcome(rows)] += 1
            for row in rows:
                group["verifier_cpu_seconds"] += float(row.get("verifier_cpu_seconds") or 0.0)
                # Worker rows record the Python parent and children separately;
                # manifest request CPU, used by report(), already combines them.
                group["validation_cpu_seconds"] += (float(row.get("cpu_seconds") or 0.0)
                                                    + float(row.get("verifier_cpu_seconds") or 0.0))
                if row.get("outcome") == TERMINAL_POSITIVE and isinstance(row.get("identity"), dict) and row["identity"].get("id"):
                    group["identity_ids"].add(row["identity"]["id"])
        for diagnosis in state.get("diagnoses", []):
            version = str(diagnosis.get("reference", "v0000/0000")).split("/", 1)[0].lstrip("v").lstrip("0") or "0"
            group_of(diagnosis.get("name"), int(version), diagnosis.get("reuse_of") or None)["diagnostic_cpu_seconds"] += float(diagnosis.get("cpu_seconds") or 0.0)
        revoked = {(r.get("name"), r.get("version")) for r in state.get("revocations", [])}
        for qualification in state.get("qualifications", []):
            key = (qualification.get("name"), qualification.get("version"))
            group = group_of(*key, None)
            if key in revoked:
                group["revoked_runs"] += 1
            else:
                group["qualified_runs"] += 1
    rows = []
    for key in sorted(groups, key=lambda k: tuple(str(part) for part in k)):
        group = groups[key]
        rows.append({
            **{k: v for k, v in group.items() if k not in ("identity_ids", "run_records")},
            "runs": len(group["run_records"]),
            "distinct_identities": len(group["identity_ids"]),
            "verifier_cpu_seconds": round(group["verifier_cpu_seconds"], 3),
            "validation_cpu_seconds": round(group["validation_cpu_seconds"], 3),
            "diagnostic_cpu_seconds": round(group["diagnostic_cpu_seconds"], 3),
        })
    return rows


def render_methods(rows):
    columns = ["program", "route", "model", "reasoning_effort", "ruleset", "version_sha8", "runs", "experiments", "failed_executions", "candidates",
               *OUTCOME_COLUMNS, "distinct_identities", "validation_cpu_seconds", "verifier_cpu_seconds", "diagnostic_cpu_seconds", "qualified_runs", "revoked_runs"]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        row = {**row, "version_sha8": row["version_id"][-64:][:8] if row.get("version_id") not in (None, "-") else "-"}
        lines.append("| " + " | ".join("-" if row.get(c) is None else str(row[c]) for c in columns) + " |")
    lines.append("")
    lines.append("authority: none. One row per exact generated-method version (label plus version identity) joined from the worker ledgers; failed executions are typed experiment classes other than candidate_written; counterexamples are verifier receipts that say DISPROVED; validation CPU includes the Python parent and children, while verifier CPU retains its child-only meaning; diagnostic CPU is the feedback verb's diagnostic-only verifier re-runs. Qualified and revoked runs count the worker's operational availability records per run, not validity.")
    return "\n".join(lines)


def render(rows):
    columns = ["program", "route", "model", "reasoning_effort", "feedback_round_count", "runs", "completed_runs", "candidates",
               "deterministic_candidates", "model_candidates", "validation_requests",
               "validation_denials", "terminal_positive", "verifier_rejections", "unresolved", "distinct_identities",
               "validation_cpu_seconds", "validation_cpu_per_terminal_positive"]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        lines.append("| " + " | ".join("-" if row.get(c) is None else str(row[c]) for c in columns) + " |")
    lines.append("")
    lines.append("authority: none. One row per method label (program, route, model, ruleset, effort, feedback-round count, configured tools); rows are not comparable across labels. Validation CPU sums recorded parent and child work, not inference or isolated verifier-kernel cost. Legacy verifier_cpu fields in JSON retain child-only accounting. Terminal positives are retained evidence of the evidence owner; distinct identities are distinct among the scanned runs only.")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("roots", nargs="+", help="run roots or directories holding run roots (scanned three levels deep)")
    parser.add_argument("--json", action="store_true", help="print JSON rows instead of a table")
    arguments = parser.parse_args(argv)
    paths = list(find_manifests(arguments.roots))
    rows = report(paths)
    methods = method_report(paths)
    if arguments.json:
        print(json.dumps({"authority": "untrusted_proposal_only_no_verdict_no_writer", "groups": rows, "methods": methods}, indent=1, sort_keys=True))
    else:
        print(render(rows))
        if methods:
            print("")
            print(render_methods(methods))
    return 0


if __name__ == "__main__":
    sys.exit(main())
