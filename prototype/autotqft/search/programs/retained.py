"""Read-only inventory of autoTQFT's own retained verified roots.

Sources: the colon-separated directories in ``AUTOTQFT_RETAINED_ROOTS`` (each
holding retained roots as immediate subdirectories) and the current run
root's ``validations``.  Exposes ids, constructor route, rank, and identity
class only; never external status or novelty.  Our own canon is not an
external record, so this knowledge is source-blind-safe.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.evidence import files as FILES

def _roots(worker):
    candidates = []
    for entry in os.environ.get("AUTOTQFT_RETAINED_ROOTS", "").split(":"):
        if entry:
            candidates.append(Path(entry))
    if worker.run_root is not None:
        candidates.append(worker.run_root / "validations")
    for base in candidates:
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            if (child / "RESULT.json").is_file():
                yield child


def retained_roots(worker, *, result_ids=None, unavailable=None, include_representation=False):
    """Read allowed roots, optionally selecting exact result IDs before proof reads.

    A raw header is only a routing hint. Every selected result still crosses
    the complete evidence boundary, and its checked ID must match the request.
    No path/version cache can hide damage or a repaired result on a later call.
    Optional operational failures contain scan ordinals and exception types,
    never paths, raw exception text or negative category conclusions.
    """
    rows = []
    for ordinal, directory in enumerate(_roots(worker), 1):
        # Each observation crosses the public evidence boundary. A path's old
        # verdict cannot authorize new bytes or permanently hide a repaired root.
        try:
            if result_ids is not None:
                header = json.loads(FILES.read_regular(directory / "RESULT.json"))
                if not isinstance(header, dict) or header.get("result_id") not in result_ids:
                    continue
            inspected = BRIDGE.inspect_retained_result(directory)
            result = inspected["result"]
            if result_ids is not None and result.get("result_id") not in result_ids:
                continue
            spec = json.loads(inspected["complete_spec_raw"])
            representation = None
            if include_representation:
                construction = inspected["construction_artifacts"]
                if construction["availability"] == "retained_v3":
                    raw = BRIDGE.read_retained_artifact(
                        directory, construction["references"]["construction"])
                    representation = json.loads(raw)["body"].get("representation_data")
        except (OSError, ValueError) as exc:
            if unavailable is not None:
                unavailable.append({"input_ordinal": ordinal, "error_type": type(exc).__name__})
            # Expected unreadable evidence is not a category verdict. Programming
            # and resource failures propagate instead of becoming an empty pool.
            continue
        body = result.get("body", {})
        identity = body.get("braided_category_identity") or {}
        rows.append({
            "result_id": result.get("result_id"),
            "reopened_by_evidence_owner": True,
            "directory": os.fspath(directory),
            "constructor_route": body.get("constructor_route"),
            "parameter_schema": body.get("parameter_schema"),
            "rank": len(spec.get("labels", [])),
            "identity_id": identity.get("id"),
            "identity_domain": identity.get("domain"),
            "rational_only": all(set(v) == {"rat"} for v in list(spec.get("F", {}).values()) + list(spec.get("R", {}).values())),
            "spec": spec,
        })
        if representation is not None:
            rows[-1]["representation_data"] = representation
    rows.sort(key=lambda r: (r["identity_id"] or "", r["result_id"] or ""))
    return rows


def public_view(row):
    return {k: row[k] for k in ("result_id", "constructor_route", "parameter_schema", "rank", "identity_id", "identity_domain", "rational_only", "reopened_by_evidence_owner")}
