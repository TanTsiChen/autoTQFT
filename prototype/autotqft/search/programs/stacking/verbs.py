"""Worker verbs for the stacking program."""

from __future__ import annotations

import os

from autotqft.evidence import exact_json as CI
from autotqft.search import candidate as CANDIDATE
from autotqft.search import stacked_scalar as CONSTRUCTOR
from autotqft.search.programs import AUTHORITY, parameters
from autotqft.search.programs import retained as RETAINED

MAX_SLOTS = 16
DETERMINISTIC_RULESET = "deterministic-retained-pair-enumeration@v1"
MODEL_RULESET = "dsh-tools-on-retained-pair-selection@v1"


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe the stacking program: inputs are two retained verified roots; output is their Deligne product."""
    del params, worker
    m = program.manifest
    return {"authority": AUTHORITY, "program": m["name"], "coordinate": m["coordinate"],
            "denominator": m["denominator"], "output_profile": m["output_profile"],
            "theorem_dependencies": m["theorem_dependencies"], "constructor_state": m["constructor_state"],
            "family": CONSTRUCTOR.FAMILY, "constructor_route": CONSTRUCTOR.CONSTRUCTOR_ROUTE,
            "how": "Call list_retained, then propose with slots (deterministic pairs) or with pairs=[[left_id,right_id],...], then materialize and validate."}


@parameters({"type": "object", "properties": {}})
def list_retained(params, worker, program):
    """List autoTQFT's own retained verified roots: result id, constructor route, rank, and identity class."""
    del params, program
    rows = RETAINED.retained_roots(worker)
    return {"authority": AUTHORITY, "retained": [RETAINED.public_view(r) for r in rows]}


@parameters({
    "type": "object",
    "properties": {
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many pairs to propose."},
        "pairs": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}, "description": "Optional [left_result_id, right_result_id] pairs from list_retained; omit for deterministic enumeration."},
    },
    "required": ["slots"],
})
def propose(params, worker, program):
    """Propose Deligne products of pairs of retained roots; writes one theory-candidate@v1 per pair."""
    program_name = program.manifest["name"]
    slots = params.get("slots")
    if type(slots) is not int or not 1 <= slots <= MAX_SLOTS:
        _refuse("invalid_request", "slots must be an integer between 1 and %d" % MAX_SLOTS)
    rows = {r["result_id"]: r for r in RETAINED.retained_roots(worker) if r["rational_only"]}
    ordered = list(rows)
    pairs = params.get("pairs")
    if pairs is None or pairs == []:  # an omitted or empty list is deterministic enumeration
        ruleset, kind = DETERMINISTIC_RULESET, "deterministic_enumerator"
        pairs = [[ordered[i], ordered[j]] for i in range(len(ordered)) for j in range(i, len(ordered))][:slots]
        if len(pairs) < slots:
            _refuse("unsupported", "only %d retained rational roots available; %d pairs enumerable" % (len(ordered), len(pairs)))
    else:
        ruleset, kind = MODEL_RULESET, "untrusted_worker"
        if not isinstance(pairs, list) or len(pairs) != slots or any(not isinstance(p, list) or len(p) != 2 for p in pairs):
            _refuse("invalid_request", "pairs must list exactly one [left_id, right_id] per slot")
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot write candidates")
    root = worker.run_root / "candidates"
    root.mkdir(parents=True, exist_ok=True)
    ordinal = len(worker.ledger["candidates"])
    out = []
    for left_id, right_id in pairs:
        ordinal += 1
        left, right = rows.get(left_id), rows.get(right_id)
        if left is None or right is None:
            record = {"ordinal": ordinal, "pair": [left_id, right_id], "outcome": "malformed_or_off_stratum", "reason": "unknown or non-rational retained root"}
            worker.ledger["candidates"].append(dict(record)); out.append(record); continue
        try:
            parameter = CONSTRUCTOR.build_parameter(left_id, left["spec"], right_id, right["spec"])
        except (TypeError, ValueError) as exc:
            record = {"ordinal": ordinal, "pair": [left_id, right_id], "outcome": "malformed_or_off_stratum", "reason": type(exc).__name__}
            worker.ledger["candidates"].append(dict(record)); out.append(record); continue
        stem = "%04d" % ordinal
        payload_file = stem + "-parameter.json"
        (root / payload_file).write_bytes(CI.canonical_bytes(parameter))
        envelope = CANDIDATE.build_parameter_candidate(os.fspath(root), payload_file, CONSTRUCTOR.PARAMETER_SCHEMA, "symmetry_coordinate", kind, ruleset)
        (root / (stem + "-candidate.json")).write_bytes(CI.canonical_bytes(envelope))
        record = {"ordinal": ordinal, "program": program_name, "pair": [left_id, right_id], "candidate_record_id": envelope["candidate_record_id"],
                  "artifact": "candidates/" + stem + "-candidate.json", "outcome": "proposed", "ruleset": ruleset, "producer_kind": kind}
        worker.ledger["candidates"].append(dict(record)); out.append(record)
    return {"authority": AUTHORITY, "ruleset": ruleset, "candidates": out}


@parameters({"type": "object", "properties": {"candidate_record_id": {"type": "string"}}, "required": ["candidate_record_id"]})
def materialize(params, worker, program):
    """Construct the complete exact product N/F/R for one stacking candidate without verifying it."""
    del program
    record = next((r for r in worker.ledger["candidates"] if r.get("candidate_record_id") == params.get("candidate_record_id")), None)
    if record is None:
        _refuse("invalid_request", "unknown candidate record id in this run")
    parameter = CI.loads_exact_json((worker.run_root / record["artifact"].replace("-candidate.json", "-parameter.json")).read_text(encoding="utf-8"))
    try:
        construction = CONSTRUCTOR.construct(parameter)
    except (TypeError, ValueError) as exc:
        record["outcome"] = "exact_parameter_rejection"
        return {"authority": AUTHORITY, "candidate_record_id": record["candidate_record_id"], "outcome": "exact_parameter_rejection", "reason": type(exc).__name__}
    spec = construction["body"]["spec"]
    record["outcome"] = "complete_materialization_only"
    return {"authority": AUTHORITY, "candidate_record_id": record["candidate_record_id"], "outcome": "complete_materialization_only",
            "construction_id": construction["construction_id"], "structural_checks": construction["body"]["structural_checks"],
            "rank": len(spec["labels"]),
            "coordinate_counts": {key: len(spec[key]) for key in ("N", "F", "R")}}
