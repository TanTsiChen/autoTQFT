"""Worker verbs for the extension program (Phase 3, pointed-out half).

Exact domain in this version: pointed braided categories over the abelian
group Z2 x Z4 (one split extension of Z2 by Z4), selected by a quadratic form from the frozen
Z2 x Z4 stratum through the existing exact constructor.  Non-split and
non-abelian extensions are outside the constructor and refuse as
``unsupported``.
"""

from __future__ import annotations

import os

from autotqft.evidence import exact_json as CI
from autotqft.search import candidate as CANDIDATE
from autotqft.search import pointed_quadratic as POINTED_QUADRATIC
from autotqft.search.programs import AUTHORITY, parameters

CONSTRUCTOR = POINTED_QUADRATIC.Z2_Z4
PRODUCER_KIND = "untrusted_worker"
PRODUCER_RULESET = "dsh-tools-on-z2-z4-quadratic-form-selection@v1"
DETERMINISTIC_RULESET = "deterministic-z2-z4-quadratic-form-enumeration@v1"
MAX_SLOTS = 16
SUPPORTED_EXTENSIONS = ("Z2 x Z4",)


def _refuse(cls, reason):
    from autotqft.dshworker import WorkerRefused
    raise WorkerRefused(cls, reason)


def _by_code():
    return {p["body"]["parameter_code"]: p for p in CONSTRUCTOR.all_parameters()}


@parameters({"type": "object", "properties": {}})
def describe(params, worker, program):
    """Describe the extension program: the split abelian extension Z2 x Z4 with quadratic forms from the frozen stratum."""
    del params, worker
    m = program.manifest
    return {
        "authority": AUTHORITY, "program": m["name"], "coordinate": m["coordinate"],
        "denominator": m["denominator"], "output_profile": m["output_profile"],
        "theorem_dependencies": m["theorem_dependencies"], "constructor_state": m["constructor_state"],
        "family": CONSTRUCTOR.FAMILY, "constructor_route": CONSTRUCTOR.CONSTRUCTOR_ROUTE,
        "parameter_schema": CONSTRUCTOR.PARAMETER_SCHEMA,
        "supported_extensions": list(SUPPORTED_EXTENSIONS),
        "how": "Call stratum to read the parameter codes of quadratic forms on Z2 x Z4, propose with parameter_codes (or none for deterministic enumeration), materialize to construct the exact presentation, validate to run the exact verifier on one candidate. Any other extension group refuses as unsupported.",
    }


@parameters({"type": "object", "properties": {}})
def stratum(params, worker, program):
    """Return the frozen Z2 x Z4 quadratic-form stratum: parameter codes and their p/q data."""
    del params, worker, program
    return {"authority": AUTHORITY, "stratum": CONSTRUCTOR.stratum_document()}


@parameters({
    "type": "object",
    "properties": {
        "slots": {"type": "integer", "minimum": 1, "maximum": MAX_SLOTS, "description": "How many proposal slots to fill."},
        "extension_group": {"type": "string", "description": "The extension group; only 'Z2 x Z4' is constructor-backed in this version."},
        "parameter_codes": {"type": "array", "items": {"type": "string"}, "description": "Parameter codes such as p00-q0 from the stratum; omit for deterministic enumeration in stratum order."},
    },
    "required": ["slots"],
})
def propose(params, worker, program):
    """Fill proposal slots with quadratic-form parameter codes on Z2 x Z4 and write one theory-candidate@v1 document per slot."""
    program_name = program.manifest["name"]
    slots = params.get("slots")
    if type(slots) is not int or not 1 <= slots <= MAX_SLOTS:
        _refuse("invalid_request", "slots must be an integer between 1 and %d" % MAX_SLOTS)
    group = params.get("extension_group", SUPPORTED_EXTENSIONS[0])
    if group.replace(" ", "").lower() not in {g.replace(" ", "").lower() for g in SUPPORTED_EXTENSIONS}:
        _refuse("unsupported", "extension group %r is outside the constructor domain %s" % (group, list(SUPPORTED_EXTENSIONS)))
    table = _by_code()
    codes = params.get("parameter_codes")
    ruleset, kind = PRODUCER_RULESET, PRODUCER_KIND
    if codes is None or codes == []:  # an omitted or empty list is deterministic enumeration
        codes = list(table)[:slots]
        ruleset, kind = DETERMINISTIC_RULESET, "deterministic_enumerator"
    if not isinstance(codes, list) or len(codes) != slots or any(type(c) is not str for c in codes):
        _refuse("invalid_request", "parameter_codes must list exactly one string per slot")
    if worker.run_root is None:
        _refuse("invalid_request", "no run root; this session cannot write candidates")
    root = worker.run_root / "candidates"
    root.mkdir(parents=True, exist_ok=True)
    ordinal = len(worker.ledger["candidates"])
    out = []
    for code in codes:
        ordinal += 1
        parameter = table.get(code)
        if parameter is None:
            record = {"ordinal": ordinal, "parameter_code": code, "outcome": "malformed_or_off_stratum"}
            worker.ledger["candidates"].append(dict(record)); out.append(record); continue
        stem = "%04d" % ordinal
        payload_file = stem + "-parameter.json"
        (root / payload_file).write_bytes(CI.canonical_bytes(parameter))
        envelope = CANDIDATE.build_parameter_candidate(
            os.fspath(root), payload_file, CONSTRUCTOR.PARAMETER_SCHEMA, "symmetry_coordinate", kind, ruleset)
        (root / (stem + "-candidate.json")).write_bytes(CI.canonical_bytes(envelope))
        record = {"ordinal": ordinal, "program": program_name, "parameter_code": code, "candidate_record_id": envelope["candidate_record_id"],
                  "artifact": "candidates/" + stem + "-candidate.json", "outcome": "proposed", "ruleset": ruleset, "producer_kind": kind}
        worker.ledger["candidates"].append(dict(record)); out.append(record)
    return {"authority": AUTHORITY, "ruleset": ruleset, "extension_group": SUPPORTED_EXTENSIONS[0], "candidates": out}


@parameters({"type": "object", "properties": {"candidate_record_id": {"type": "string"}}, "required": ["candidate_record_id"]})
def materialize(params, worker, program):
    """Construct the complete exact scalar N/F/R presentation for one extension candidate without verifying it."""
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
            "construction_id": construction["construction_id"], "rank": len(spec["labels"]),
            "coordinate_counts": {key: len(spec[key]) for key in ("N", "F", "R")}}
