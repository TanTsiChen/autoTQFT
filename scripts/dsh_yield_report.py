#!/usr/bin/env python3
"""Yield report over `autotqft-dsh-run@v1` manifests, grouped by program and method label.

Discloses selected launches without terminal accounting and counts what the
manifests and worker ledgers say: runs, proposed candidates,
all recorded proposal occurrences,
validation requests, terminal positive verifier outcomes, distinct braided
identities, and validation CPU per terminal positive.  A second table attributes
the same counts, the failed executions and the diagnostic verifier CPU to each
generated-method version label (`dsh-generated-method@v1:<name>@v<k>` and
`dsh-reused-generated-method@v1:<name>@v<k>`) joined from the worker ledger.
It reads; it decides nothing.  A terminal positive is retained evidence owned
by the evidence owner, not novelty; a distinct identity is distinct among the
runs scanned, not against any census.

Usage:
    PYTHONPATH=prototype python3 scripts/dsh_yield_report.py <run-root-or-parent> [...] [--json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import sys

from autotqft.search.programs.method_development import candidate_outcome

MANIFEST = "autotqft-dsh-run.json"
TERMINAL_POSITIVE = "verifier_positive_identity_terminal"
METHOD_RULESETS = ("dsh-generated-method@v1", "dsh-reused-generated-method@v1")
# Column names are report vocabulary, not a second outcome classifier.
OUTCOME_COLUMN = {"terminal_complete_verified_identity": "terminal_positive",
                  "mathematical_counterexample": "counterexamples", "contract_rejection": "contract_rejections"}
OUTCOME_COLUMNS = ("terminal_positive", "complete_verified_identity_unresolved", "counterexamples",
                   "contract_rejections", "unsupported", "unresolved", "not_validated")


def find_manifests(roots):
    """Select each run's terminal-manifest path, including not-yet-written ones.

    A manifest or launch marks a boundary: its artifacts are not other runs.
    Explicit web launches are not accounted one-shot runs. A missing manifest
    says nothing about whether a launched run is still running or interrupted.
    Explicit roots may select nested runs; overlapping or aliased roots must
    not multiply recorded attempts, failures or costs.
    """
    seen = set()
    for root in roots:
        root = Path(root).resolve()
        if not root.is_dir():
            raise ValueError("selected run root is not a directory: " + str(root))
        for directory, subdirectories, files in os.walk(root):
            subdirectories.sort()
            if MANIFEST in files or "launch.json" in files:
                subdirectories[:] = []
                if MANIFEST not in files and launch_record(Path(directory)).get("mode") == "web":
                    continue
                path = (Path(directory) / MANIFEST).resolve()
                seen.add(path)
    yield from sorted(seen)


def launch_record(run_dir):
    """Read existing operational metadata, never synthesize a terminal record."""
    try:
        launch = json.loads((run_dir / "launch.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return launch if isinstance(launch, dict) else {}


def load(path):
    try:
        document = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(document, dict) or document.get("schema") != "autotqft-dsh-run@v1" or not isinstance(document.get("body"), dict):
        return None
    return document


def worker_ledger(run_dir):
    """Read recorded operational accounting once; absence is not zero attempts."""
    try:
        ledger = json.loads((run_dir / "worker" / "ledger.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return ledger if isinstance(ledger, dict) else None


def sum_cpu_seconds(values):
    """Missing/invalid operational CPU measurements are unknown, not zero."""
    values = tuple(values)
    try:
        if any(type(value) not in (int, float) or value < 0 or not math.isfinite(value)
               for value in values):
            return None
        total = sum(values)
        return total if math.isfinite(total) else None
    except OverflowError:
        return None


def proposal_occurrences(body, ledger):
    """Join every emitted candidate to the full recorded occurrence list.

    Failed parameter/read attempts have no candidate artifact. Missing or
    contradictory accounting returns None, never a shortened denominator.
    This checks operational records, not category validity or a source hash.
    """
    rows = ledger.get("candidates") if ledger is not None else None
    advertised = body.get("candidates")
    if not isinstance(rows, list) or not isinstance(advertised, list) or any(not isinstance(c, dict) for c in advertised):
        return None
    emitted = []
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict) or type(row.get("ordinal")) is not int or row["ordinal"] != i or not isinstance(row.get("outcome"), str):
            return None
        if "candidate_record_id" in row or "artifact" in row:
            if not isinstance(row.get("candidate_record_id"), str) or not isinstance(row.get("artifact"), str):
                return None
            emitted.append(row)
        elif row["outcome"] not in ("malformed_or_off_stratum", "unresolved"):
            return None
    if len(emitted) != len(advertised):
        return None
    for source, candidate in zip(emitted, advertised):
        if any(source.get(key) != candidate.get(key)
               for key in ("ordinal", "candidate_record_id", "artifact", "outcome")):
            return None
        if any(key in candidate and source.get(key) != candidate[key]
               for key in ("program", "ruleset", "producer_kind")):
            return None
    return rows


def identity_ids(run_dir, body, ledger):
    """Read reported terminal identities; these operational records grant no new validity."""
    ids = []
    try:
        for row in ledger.get("validations", []):
            if row.get("outcome") == TERMINAL_POSITIVE and isinstance(row.get("identity"), dict) and row["identity"].get("id"):
                ids.append(row["identity"]["id"])
        return ids
    except (TypeError, AttributeError):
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
    groups, unaccounted = {}, []
    selected = 0
    for path in paths:
        selected += 1
        document = load(path)
        if document is None:
            unaccounted.append({"manifest": str(path), "reason":
                                "not a run manifest" if Path(path).exists() else "missing terminal run manifest"})
            continue
        body = document["body"]
        ledger = worker_ledger(Path(path).parent)
        occurrences = proposal_occurrences(body, ledger)
        key = group_key(body)
        group = groups.setdefault(key, {
            "program": key[0], "route": key[1], "model": key[2], "ruleset": key[3], "reasoning_effort": key[4],
            "feedback_round_count": key[5], "configured_tools_sha8": key[6],
            "runs": 0, "completed_runs": 0, "candidates": 0, "deterministic_candidates": 0, "model_candidates": 0,
            "proposal_accounting_complete": True, "proposal_occurrences": 0, "proposal_failures": 0,
            "deterministic_occurrences": 0, "model_occurrences": 0, "unattributed_occurrences": 0,
            "validation_requests": 0, "validation_denials": 0,
            "terminal_positive": 0, "verifier_rejections": 0, "unresolved": 0, "identity_ids": set(),
            "verifier_cpu_seconds": 0.0, "validation_cpu_seconds": 0.0,
            "matrix_comparisons": 0, "matrix_comparison_outcomes": {}, "matrix_comparison_cpu_seconds": 0.0,
            "wall_seconds": 0.0, "run_records": [],
        })
        group["runs"] += 1
        group["completed_runs"] += 1 if body["terminal"]["state"] == "completed" else 0
        group["candidates"] += len(body.get("candidates", []))
        group["deterministic_candidates"] += sum(1 for c in body.get("candidates", []) if c.get("producer_kind") == "deterministic_enumerator")
        group["model_candidates"] += sum(1 for c in body.get("candidates", []) if c.get("producer_kind") == "untrusted_worker")
        if occurrences is None:
            group["proposal_accounting_complete"] = False
        else:
            group["proposal_occurrences"] += len(occurrences)
            group["proposal_failures"] += len(occurrences) - len(body.get("candidates", []))
            for row in occurrences:
                field = {"deterministic_enumerator": "deterministic_occurrences", "untrusted_worker": "model_occurrences"}.get(
                    row.get("producer_kind"), "unattributed_occurrences")
                group[field] += 1
        for request in body.get("validation_requests", []):
            if request["policy_decision"] == "deny":
                group["validation_denials"] += 1
                continue
            group["validation_requests"] += 1
            # The host already sums worker-process and child-process CPU in
            # each allowed request. Retries are separate costs, not new slots.
            group["validation_cpu_seconds"] = sum_cpu_seconds((
                group["validation_cpu_seconds"], request.get("cpu_seconds")))
            if request["outcome"] == TERMINAL_POSITIVE:
                group["terminal_positive"] += 1
            elif request["outcome"] == "verifier_rejection":
                group["verifier_rejections"] += 1
            elif request["outcome"] == "unresolved":
                group["unresolved"] += 1
        group["identity_ids"].update(identity_ids(Path(path).parent, body, ledger))
        # Pair decisions are separate from category-validity requests and
        # permanent identities. Charge each pair once at run level, not once
        # per endpoint/method; neither an EQUIVALENT nor DISTINCT pair creates
        # a category terminal or novelty yield. A missing ledger leaves cost unknown.
        if ledger is None:
            group["matrix_comparisons"] = None
            group["matrix_comparison_cpu_seconds"] = None
        else:
            pairs = ledger.get("matrix_comparisons", ledger.get("fusion_comparisons", []))
            if group["matrix_comparisons"] is not None:
                group["matrix_comparisons"] += len(pairs)
            for pair in pairs:
                outcome = pair.get("outcome", "unresolved")
                group["matrix_comparison_outcomes"][outcome] = group["matrix_comparison_outcomes"].get(outcome, 0) + 1
                group["matrix_comparison_cpu_seconds"] = sum_cpu_seconds((
                    group["matrix_comparison_cpu_seconds"], pair.get("cpu_seconds"), pair.get("native_cpu_seconds")))
        group["verifier_cpu_seconds"] += float(body["terminal"].get("verifier_cpu_seconds", 0.0))
        group["wall_seconds"] += float(body["terminal"].get("seconds", 0.0))
        group["run_records"].append(document.get("run_record_id"))
    rows = []
    for key in sorted(groups):
        group = groups[key]
        if not group["proposal_accounting_complete"]:
            for field in ("proposal_occurrences", "proposal_failures", "deterministic_occurrences", "model_occurrences", "unattributed_occurrences"):
                group[field] = None
        positives = group["terminal_positive"]
        validation_cpu = group["validation_cpu_seconds"]
        rows.append({
            **{k: v for k, v in group.items() if k != "identity_ids"},
            "distinct_identities": len(group["identity_ids"]),
            "verifier_cpu_seconds": round(group["verifier_cpu_seconds"], 3),
            "validation_cpu_seconds": round(validation_cpu, 3) if validation_cpu is not None else None,
            "matrix_comparison_cpu_seconds": (round(group["matrix_comparison_cpu_seconds"], 3)
                if group["matrix_comparison_cpu_seconds"] is not None else None),
            "wall_seconds": round(group["wall_seconds"], 1),
            "verifier_cpu_per_terminal_positive": round(group["verifier_cpu_seconds"] / positives, 3) if positives else None,
            "validation_cpu_per_terminal_positive": round(validation_cpu / positives, 3)
                if validation_cpu is not None and positives else None,
        })
    return {"groups": rows, "selected_run_count": selected,
            "manifest_intake_complete": not unaccounted, "unaccounted_runs": unaccounted}


def method_report(paths):
    """One row per generated-method version label across the scanned runs, joined from each run's worker ledger."""
    groups = {}
    for path in paths:
        document = load(path)
        if document is None:
            continue
        body = document["body"]
        ledger = worker_ledger(Path(path).parent)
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
                "run_records": set(), "experiments": 0, "experiment_classes": {}, "failed_executions": 0, "research_reports": 0, "candidates": 0,
                **{column: 0 for column in OUTCOME_COLUMNS}, "identity_ids": set(),
                "verifier_cpu_seconds": 0.0, "validation_cpu_seconds": 0.0,
                "diagnostic_cpu_seconds": 0.0, "qualified_runs": 0, "revoked_runs": 0})

        for experiment in state.get("experiments", []):
            group = group_of(experiment.get("name"), experiment.get("version"), experiment.get("reuse_of") or None)
            group["run_records"].add(document.get("run_record_id"))
            group["experiments"] += 1
            cls = experiment.get("classification") or "unclassified"
            group["experiment_classes"][cls] = group["experiment_classes"].get(cls, 0) + 1
            if cls == "research_report":
                group["research_reports"] += 1
                continue
            if cls != "candidate_written":
                group["failed_executions"] += 1
                continue
            group["candidates"] += 1
            rows = validations.get(experiment.get("candidate_record_id"), [])
            outcome, _ = candidate_outcome(rows)
            group[OUTCOME_COLUMN.get(outcome, outcome)] += 1
            for row in rows:
                group["verifier_cpu_seconds"] = sum_cpu_seconds((
                    group["verifier_cpu_seconds"], row.get("verifier_cpu_seconds")))
                # Worker rows record the Python parent and children separately;
                # manifest request CPU, used by report(), already combines them.
                group["validation_cpu_seconds"] = sum_cpu_seconds((
                    group["validation_cpu_seconds"], row.get("cpu_seconds"), row.get("verifier_cpu_seconds")))
                if row.get("outcome") == TERMINAL_POSITIVE and isinstance(row.get("identity"), dict) and row["identity"].get("id"):
                    group["identity_ids"].add(row["identity"]["id"])
        for diagnosis in state.get("diagnoses", []):
            version = str(diagnosis.get("reference", "v0000/0000")).split("/", 1)[0].lstrip("v").lstrip("0") or "0"
            group = group_of(diagnosis.get("name"), int(version), diagnosis.get("reuse_of") or None)
            group["diagnostic_cpu_seconds"] = sum_cpu_seconds((
                group["diagnostic_cpu_seconds"], diagnosis.get("cpu_seconds")))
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
            **{key: round(group[key], 3) if group[key] is not None else None
               for key in ("verifier_cpu_seconds", "validation_cpu_seconds", "diagnostic_cpu_seconds")},
        })
    return rows


def render_methods(rows):
    columns = ["program", "route", "model", "reasoning_effort", "ruleset", "version_sha8", "runs", "experiments", "failed_executions", "research_reports", "candidates",
               *OUTCOME_COLUMNS, "distinct_identities", "validation_cpu_seconds", "verifier_cpu_seconds", "diagnostic_cpu_seconds", "qualified_runs", "revoked_runs"]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in rows:
        row = {**row, "version_sha8": row["version_id"][-64:][:8] if row.get("version_id") not in (None, "-") else "-"}
        lines.append("| " + " | ".join("-" if row.get(c) is None else str(row[c]) for c in columns) + " |")
    lines.append("")
    lines.append("authority: none. One row per exact generated-method version (label plus version identity) joined from the worker ledgers; research_reports are returned untrusted analyses, neither category yield nor failed execution. Other non-candidate experiment classes count as failed_executions. Counterexamples are recorded bound DISPROVED outcomes classified by the worker's shared rule, never rejection prose. This report does not replay or grant a verdict. Validation CPU includes the Python parent and children, while verifier CPU retains its child-only meaning; diagnostic CPU measures recorded feedback work (current feedback reads original evidence; historical measurements may include re-verification). Qualified and revoked runs count the worker's operational availability records per run, not validity.")
    return "\n".join(lines)


def render(summary):
    columns = ["program", "route", "model", "reasoning_effort", "feedback_round_count", "runs", "completed_runs", "candidates",
               "deterministic_candidates", "model_candidates", "proposal_occurrences", "proposal_failures",
               "deterministic_occurrences", "model_occurrences", "unattributed_occurrences", "validation_requests",
               "validation_denials", "terminal_positive", "verifier_rejections", "unresolved", "distinct_identities",
               "validation_cpu_seconds", "validation_cpu_per_terminal_positive", "matrix_comparisons", "matrix_comparison_cpu_seconds"]
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for row in summary["groups"]:
        lines.append("| " + " | ".join("-" if row.get(c) is None else str(row[c]) for c in columns) + " |")
    lines.append("")
    lines.append("Selected runs: %d; unaccounted: %d." % (summary["selected_run_count"], len(summary["unaccounted_runs"])))
    for row in summary["unaccounted_runs"]:
        lines.append("Unaccounted run: %s (%s). Attempts and cost are unknown, not zero." % (row["manifest"], row["reason"]))
    lines.append("authority: none. One row per method label (program, route, model, ruleset, effort, feedback-round count, configured tools); rows are not comparable across labels. Terminal positives are retained evidence of the evidence owner; distinct identities are distinct among the scanned runs only.")
    lines.append("Candidates have emitted artifacts; proposal occurrences also include recorded parameter/read failures. Missing or contradictory worker accounting is unknown, not zero; absent historical method labels remain unattributed.")
    lines.append("Candidate-validation CPU includes worker and child processes, including retries and nonresults. Selected fusion-comparison CPU is separate and charged once per pair attempt at run level, including certificate failure; pair outcomes do not create identity-terminal or novelty yield. Missing measurements stay unknown. The separate verifier_cpu fields retain the historical child-process-only diagnostic.")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("roots", nargs="+", help="run roots or parent directories (recursive, stopping at each run boundary)")
    parser.add_argument("--json", action="store_true", help="print JSON rows instead of a table")
    arguments = parser.parse_args(argv)
    try:
        paths = list(find_manifests(arguments.roots))
    except ValueError as error:
        parser.error(str(error))
    summary = report(paths)
    methods = method_report(paths)
    if arguments.json:
        print(json.dumps({"authority": "untrusted_proposal_only_no_verdict_no_writer", **summary, "methods": methods}, indent=1, sort_keys=True))
    else:
        print(render(summary))
        if methods:
            print("")
            print(render_methods(methods))
    return 0


if __name__ == "__main__":
    sys.exit(main())
