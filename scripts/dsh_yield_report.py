#!/usr/bin/env python3
"""Yield report over `autotqft-dsh-run@v1` manifests, grouped by program and method label.

Counts what the manifests and worker ledgers say: runs, proposed candidates,
validation requests, terminal positive verifier outcomes, distinct braided
identities, and validation CPU per terminal positive. It reads; it decides
nothing.  A terminal positive is retained evidence owned by the evidence
owner, not novelty; a distinct identity is distinct among the runs scanned,
not against any census.

Usage:
    python3 scripts/dsh_yield_report.py <run-root-or-parent> [...] [--json]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

MANIFEST = "autotqft-dsh-run.json"
TERMINAL_POSITIVE = "verifier_positive_identity_terminal"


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
    rows = report(list(find_manifests(arguments.roots)))
    if arguments.json:
        print(json.dumps({"authority": "untrusted_proposal_only_no_verdict_no_writer", "groups": rows}, indent=1, sort_keys=True))
    else:
        print(render(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
