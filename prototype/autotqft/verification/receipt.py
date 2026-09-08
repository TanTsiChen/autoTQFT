"""Primary exact receipt contract for one closed fusion or braided object."""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE


SCHEMA = "scientific-verification-receipt@v1-candidate"
_AUTHORITY = "scoped_exact_candidate_receipt_no_admission_no_writer_no_product"
_CANONICALIZER = "autotqft-exact-json@v1"
_DIGEST_ALGORITHM = "sha256"
_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "RESOURCE_STOPPED", "INTERRUPTED",
    "IMPLEMENTATION_FAILURE",
}
_COST_CLASSES = (
    "C0_contract_bytes", "C1_based_ring", "C2_exact_necessary_invariants",
    "C3_local_blocks", "C4_global_coherence", "C5_child_profile",
)
_COST_INDEX = {name: index for index, name in enumerate(_COST_CLASSES)}
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "scientific_verification_receipt_v1_candidate.schema.json")


class ReceiptRejected(ValueError):
    """A primary exact verification receipt contract failed."""


@functools.lru_cache(maxsize=1)
def _validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(schema)


def _document_digest(body):
    return hashlib.sha256(CI.canonical_bytes([
        "autotqft-scientific-execution-contract@v1", SCHEMA, body,
    ])).hexdigest()


def _reuse_key(body):
    payload = {
        key: body[key]
        for key in (
            "subject", "proposition_profile", "verification_route_profile",
            "runtime_contract", "implementation", "component_closure",
            "verifier_role", "verification_scope", "parent_receipt_ids",
            "parent_implementation_ids", "predicate_plan",
            "reuse_collision_policy", "fresh_process",
            "independent_from_parent")
    }
    return "verification-reuse-sha256-" + hashlib.sha256(
        CI.canonical_bytes([
            "autotqft-verification-reuse-key@v1", payload])).hexdigest()


def _artifact_ids(references, label):
    for reference in references:
        REFERENCE.validate(reference)
    identifiers = [reference["artifact_id"] for reference in references]
    if len(set(identifiers)) != len(identifiers):
        raise ReceiptRejected(label + " repeats an artifact identity")


def _validate_plan(plan):
    identifiers = [row["predicate_id"] for row in plan]
    if len(set(identifiers)) != len(identifiers):
        raise ReceiptRejected("predicate plan repeats an identity")
    seen = set()
    previous = -1
    for row in plan:
        try:
            cost = _COST_INDEX[row["cost_class"]]
        except KeyError as exc:
            raise ReceiptRejected(
                "primary receipt crossed beyond child-profile cost") from exc
        if cost < previous or any(dep not in seen for dep in row["depends_on"]):
            raise ReceiptRejected("predicate plan order or dependency changed")
        previous = cost
        seen.add(row["predicate_id"])
    if not plan or plan[0]["cost_class"] != "C0_contract_bytes":
        raise ReceiptRejected("primary receipt lacks contract-byte validation")


def _validate_trace(plan, trace, outcome):
    if not trace or len(trace) > len(plan):
        raise ReceiptRejected("execution trace is empty or exceeds its plan")
    for index, row in enumerate(trace):
        if row["predicate_id"] != plan[index]["predicate_id"]:
            raise ReceiptRejected("execution trace is not a plan prefix")
        if index < len(trace) - 1 and row["outcome"] != "PROVED":
            raise ReceiptRejected("execution continued after a non-proof")
    if outcome == "PROVED":
        if len(trace) != len(plan) or any(
                row["outcome"] != "PROVED" for row in trace):
            raise ReceiptRejected("positive receipt did not prove its full plan")
    elif trace[-1]["outcome"] != outcome:
        raise ReceiptRejected("receipt outcome differs from its terminal trace")


def validate(document):
    try:
        CI.canonical_bytes(document)
        _validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise ReceiptRejected("primary receipt structural contract failed") from exc
    body = document["body"]
    if (
            document["receipt_id"] !=
                "verification-receipt-sha256-" + _document_digest(body) or
            body["authority"] != _AUTHORITY or
            body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["outcome"] not in _OUTCOMES or
            body["parent_receipt_ids"] != [] or
            body["parent_implementation_ids"] != [] or
            body["fresh_process"] is not False or
            body["independent_from_parent"] is not False or
            body["repeated_same_implementation_counts_as_independent"] is not False):
        raise ReceiptRejected("primary receipt crossed its one-object scope")
    for field in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "search_authority",
            "admission_authority", "writer_authority", "product_authority"):
        if body[field] is not False:
            raise ReceiptRejected("primary receipt crossed authority at " + field)
    REFERENCE.validate(body["subject"])
    REFERENCE.validate(body["runtime_contract"])
    REFERENCE.validate(body["implementation"])
    if body["component_closure"] != sorted(
            body["component_closure"], key=lambda row: row["artifact_id"]):
        raise ReceiptRejected("component closure is not in canonical order")
    _artifact_ids(body["component_closure"], "component closure")
    _validate_plan(body["predicate_plan"])
    _validate_trace(
        body["predicate_plan"], body["execution_trace"], body["outcome"])
    if body["reuse_key"] != _reuse_key(body):
        raise ReceiptRejected("verification reuse key changed")
    return document


def build_primary(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure, predicate_plan,
        execution_trace, outcome):
    body = {
        "authority": _AUTHORITY,
        "verifier_role": "primary_exact",
        "verification_scope": "one_closed_presentation",
        "subject": REFERENCE.copy_exact(subject),
        "proposition_profile": proposition_profile,
        "verification_route_profile": verification_route_profile,
        "runtime_contract": REFERENCE.copy_exact(runtime_contract),
        "implementation": REFERENCE.copy_exact(implementation),
        "component_closure": REFERENCE.copy_exact(component_closure),
        "parent_receipt_ids": [],
        "parent_implementation_ids": [],
        "predicate_plan": REFERENCE.copy_exact(predicate_plan),
        "execution_trace": REFERENCE.copy_exact(execution_trace),
        "outcome": outcome,
        "reuse_key": "",
        "reuse_collision_policy": (
            "sha256_address_hit_requires_exact_artifact_byte_comparison"),
        "fresh_process": False,
        "independent_from_parent": False,
        "repeated_same_implementation_counts_as_independent": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "search_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    body["reuse_key"] = _reuse_key(body)
    document = {
        "schema": SCHEMA,
        "canonicalizer": _CANONICALIZER,
        "digest_algorithm": _DIGEST_ALGORITHM,
        "receipt_id": (
            "verification-receipt-sha256-" + _document_digest(body)),
        "body": body,
    }
    return validate(document)


def document_reference(document):
    validate(document)
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document["receipt_id"], SCHEMA, raw)


def loads_exact_document(raw):
    if not isinstance(raw, bytes):
        raise ReceiptRejected("primary receipt input must be bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise ReceiptRejected("primary receipt is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise ReceiptRejected("primary receipt bytes are not canonical exact JSON")
    return validate(document)
