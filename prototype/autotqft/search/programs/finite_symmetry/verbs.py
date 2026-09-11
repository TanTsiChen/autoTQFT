"""Worker verbs for the finite-symmetry program.

Every verb returns record ids, run-root relative paths, and typed outcomes.
Candidate bytes are written under ``<run root>/candidates`` and never returned.
"""

from __future__ import annotations

import os

from autotqft.evidence import exact_json as CI
from autotqft.search import candidate as CANDIDATE
from autotqft.search import finite_symmetry_task as TASK
from autotqft.search import pointed_bicharacter as CONSTRUCTOR
from autotqft.search.programs import AUTHORITY, parameters

PRODUCER_KIND = "untrusted_worker"
PRODUCER_RULESET = "dsh-tools-on-v4-bicharacter-selection@v1"
DETERMINISTIC_RULESET = "deterministic-v4-bicharacter-enumeration@v1"
MAX_SLOTS = 16


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


def _candidate_root(worker):
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot write candidates")
    root = worker.run_root / "candidates"
    root.mkdir(parents=True, exist_ok=True)
    return root


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe the frozen stratum, denominator, output profile, and theorem dependencies of this program."""
    del params, worker
    m = program.manifest
    return {
        "authority": AUTHORITY,
        "program": m["name"], "coordinate": m["coordinate"],
        "denominator": m["denominator"], "output_profile": m["output_profile"],
        "theorem_dependencies": m["theorem_dependencies"],
        "constructor_state": m["constructor_state"],
        "family": CONSTRUCTOR.FAMILY, "constructor_route": CONSTRUCTOR.CONSTRUCTOR_ROUTE,
        "parameter_schema": CONSTRUCTOR.PARAMETER_SCHEMA,
        "how": "Call stratum to read the finite matrix-code vocabulary, propose with matrix_codes (or none for deterministic enumeration), materialize to construct the exact presentation, validate to run the exact verifier on one candidate.",
    }


@parameters({"type": "object", "properties": {}})
def stratum(params, worker, program):
    """Return the frozen finite stratum document: matrix codes over F2 with the trivial associator."""
    del params, worker, program
    return {"authority": AUTHORITY, "stratum": CONSTRUCTOR.stratum_document()}


@parameters({"type": "object", "properties": {}})
def task(params, worker, program):
    """Return the frozen S1 calibration request (task prompt bytes and digests) shared with the standalone tool-free runner."""
    del params, worker, program
    return {"authority": AUTHORITY, "task_prompt": TASK.task_prompt(), **TASK.digests(),
            "note": "the same bytes the standalone tool-free S1 runner sends; this arm additionally has these tools (method label tools-on)"}


@parameters({
    "type": "object",
    "properties": {
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many proposal slots to fill."},
        "matrix_codes": {"type": "array", "items": {"type": "string"}, "description": "Matrix codes m00m01m10m11 chosen from the stratum; omit for deterministic enumeration in stratum order."},
    },
    "required": ["slots"],
})
def propose(params, worker, program):
    """Fill proposal slots with matrix codes from the stratum and write one theory-candidate@v1 document per slot."""
    program_name = program.manifest["name"]
    slots = params.get("slots")
    if type(slots) is not int or not 1 <= slots <= MAX_SLOTS:
        _refuse("invalid_request", "slots must be an integer between 1 and %d" % MAX_SLOTS)
    codes = params.get("matrix_codes")
    ruleset = PRODUCER_RULESET
    kind = PRODUCER_KIND
    if codes is None or codes == []:  # an omitted or empty list is deterministic enumeration
        codes = [p["body"]["matrix_code"] for p in CONSTRUCTOR.all_parameters()][:slots]
        ruleset, kind = DETERMINISTIC_RULESET, "deterministic_enumerator"
    if not isinstance(codes, list) or len(codes) != slots or any(type(c) is not str for c in codes):
        _refuse("invalid_request", "matrix_codes must list exactly one string per slot")
    root = _candidate_root(worker)
    ordinal = len(worker.ledger["candidates"])
    out = []
    for code in codes:
        ordinal += 1
        try:
            parameter = CONSTRUCTOR.build_parameter(CONSTRUCTOR._matrix_from_code(code))
        except (TypeError, ValueError):
            worker.ledger["candidates"].append({"ordinal": ordinal, "matrix_code": code, "outcome": "malformed_or_off_stratum"})
            out.append({"ordinal": ordinal, "matrix_code": code, "outcome": "malformed_or_off_stratum"})
            continue
        stem = "%04d" % ordinal
        payload_file = stem + "-parameter.json"
        (root / payload_file).write_bytes(CI.canonical_bytes(parameter))
        envelope = CANDIDATE.build_parameter_candidate(
            os.fspath(root), payload_file, CONSTRUCTOR.PARAMETER_SCHEMA,
            "symmetry_coordinate", kind, ruleset)
        candidate_file = stem + "-candidate.json"
        (root / candidate_file).write_bytes(CI.canonical_bytes(envelope))
        record = {"ordinal": ordinal, "program": program_name, "matrix_code": code,
                  "candidate_record_id": envelope["candidate_record_id"],
                  "artifact": "candidates/" + candidate_file,
                  "outcome": "proposed", "ruleset": ruleset, "producer_kind": kind}
        worker.ledger["candidates"].append(dict(record))
        out.append(record)
    return {"authority": AUTHORITY, "ruleset": ruleset, "candidates": out}


@parameters({
    "type": "object",
    "properties": {"candidate_record_id": {"type": "string", "description": "A theory-candidate@v1 record id returned by propose."}},
    "required": ["candidate_record_id"],
})
def materialize(params, worker, program):
    """Construct the complete exact scalar N/F/R presentation for one candidate without verifying it (cheap exact rejection only)."""
    del program
    record = _lookup(worker, params.get("candidate_record_id"))
    parameter = _parameter_of(worker, record)
    try:
        construction = CONSTRUCTOR.construct(parameter)
    except (TypeError, ValueError) as exc:
        record["outcome"] = "exact_parameter_rejection"
        return {"authority": AUTHORITY, "candidate_record_id": record["candidate_record_id"],
                "outcome": "exact_parameter_rejection", "reason": type(exc).__name__}
    spec = construction["body"]["spec"]
    record["outcome"] = "complete_materialization_only"
    return {
        "authority": AUTHORITY, "candidate_record_id": record["candidate_record_id"],
        "outcome": "complete_materialization_only",
        "construction_id": construction["construction_id"],
        "rank": len(spec["labels"]),
        "coordinate_counts": {key: len(spec[key]) for key in ("N", "F", "R")},
    }


def _lookup(worker, record_id):
    for record in worker.ledger["candidates"]:
        if record.get("candidate_record_id") == record_id:
            return record
    _refuse("invalid_request", "unknown candidate record id in this run")


def _parameter_of(worker, record):
    path = worker.run_root / record["artifact"].replace("-candidate.json", "-parameter.json")
    return CI.loads_exact_json(path.read_text(encoding="utf-8"))
