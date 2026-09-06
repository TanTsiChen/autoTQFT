"""The one validation verb: route a candidate through the public evidence bridge.

Completion, verification, identity, and evidence decide; this module only
reports the typed terminal outcome and identity status back to the worker.
"""

from __future__ import annotations

import os
import time

from autotqft.evidence import finite_symmetry as BRIDGE
from autotqft.search.programs import AUTHORITY, parameters


@parameters({
    "type": "object",
    "properties": {"candidate_record_id": {"type": "string", "description": "A theory-candidate@v1 record id returned by propose."}},
    "required": ["candidate_record_id"],
})
def validate_candidate(params, worker, program):
    """Run completion, qualified exact verification, identity, and retention for one candidate and report only the typed outcome."""
    del program
    from autotqft.dshworker import WorkerRefused
    record_id = params.get("candidate_record_id")
    record = next((r for r in worker.ledger["candidates"] if r.get("candidate_record_id") == record_id), None)
    if record is None:
        raise WorkerRefused("invalid_request", "unknown candidate record id in this run")
    ordinal = len(worker.ledger["validations"]) + 1
    output = worker.run_root / "validations" / ("%04d" % ordinal)
    output.parent.mkdir(parents=True, exist_ok=True)
    started = time.time()
    cpu0 = time.process_time()
    entry = {"ordinal": ordinal, "candidate_record_id": record_id, "requested_by": "model",
             "stage": "verification", "outcome": "unresolved", "seconds": 0.0, "cpu_seconds": 0.0}
    worker.ledger["validations"].append(entry)
    try:
        summary = BRIDGE.run_real(
            record["artifact"].split("/", 1)[1],
            source_root=os.fspath(worker.run_root / "candidates"),
            output_directory=os.fspath(output))
    except BRIDGE.FiniteSymmetryVerifiedCategoryRejected as exc:
        entry["outcome"] = "verifier_rejection"
        entry["reason"] = type(exc).__name__
        record["outcome"] = "verifier_rejection"
    except Exception as exc:  # unresolved: runtime, backend, or resource failure
        entry["outcome"] = "unresolved"
        entry["reason"] = type(exc).__name__
        record["outcome"] = "unresolved"
    else:
        entry["outcome"] = "verifier_positive_identity_terminal"
        entry["retained_root_reference"] = summary["result_id"]
        entry["identity"] = summary["body"]["braided_category_identity"]
        entry["retained_root"] = "validations/%04d" % ordinal
        record["outcome"] = "verifier_positive_identity_terminal"
        record["retained_root_reference"] = entry["retained_root_reference"]
    finally:
        entry["seconds"] = round(time.time() - started, 3)
        entry["cpu_seconds"] = round(time.process_time() - cpu0, 3)
    return {"authority": AUTHORITY, "candidate_record_id": record_id, "outcome": entry["outcome"],
            "retained_root_reference": entry.get("retained_root_reference"),
            "identity": ({"status": "computed", "braided_category_identity": entry["identity"]}
                         if entry.get("retained_root_reference") else {"status": "not_computed"}),
            "retained_root": entry.get("retained_root"),
            "seconds": entry["seconds"]}
