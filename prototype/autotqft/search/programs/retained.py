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

_REOPENED = {}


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
            if (child / "RESULT.json").is_file() and (child / "SPEC.json").is_file():
                yield child


def retained_roots(worker):
    """Return retained roots as dicts sorted by identity id, then result id."""
    rows = []
    for directory in _roots(worker):
        try:
            result = json.loads((directory / "RESULT.json").read_text(encoding="utf-8"))
            spec = json.loads((directory / "SPEC.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        body = result.get("body", {})
        identity = body.get("braided_category_identity") or {}
        # Only the evidence owner says what a retained root is; a reopen that
        # fails is a skipped directory, never a verdict about its contents.
        key = os.fspath(directory)
        if key not in _REOPENED:
            try:
                _REOPENED[key] = BRIDGE.reopen(key).get("disposition") == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
            except Exception:
                _REOPENED[key] = False
        if not _REOPENED[key]:
            continue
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
    rows.sort(key=lambda r: (r["identity_id"] or "", r["result_id"] or ""))
    return rows


def public_view(row):
    return {k: row[k] for k in ("result_id", "constructor_route", "parameter_schema", "rank", "identity_id", "identity_domain", "rational_only", "reopened_by_evidence_owner")}
