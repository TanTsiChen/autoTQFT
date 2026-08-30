"""Exact request and complete-proposal accounting for symmetry completion."""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE


REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
BUNDLE_SCHEMA = "scientific-solver-proposal-bundle@v1-candidate"
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
_REQUEST_AUTHORITY = (
    "untrusted_solver_request_no_verdict_no_identity_no_admission_no_writer")
_BUNDLE_AUTHORITY = (
    "untrusted_solver_proposals_no_verdict_no_identity_no_admission_no_writer")
_QUERY_KIND = "complete_partial_presentation"
_SCIENTIFIC_SCOPE = "declared_partial_coordinate_completion_no_family_claim"
_SOURCE_MODES = {
    "source_blind_discovery", "source_blind_production",
    "external_validation_no_ingest", "synthetic_regression",
}
_OUTCOMES = {
    "COMPLETED", "RESOURCE_STOPPED", "INTERRUPTED", "UNSUPPORTED",
    "IMPLEMENTATION_FAILURE",
}
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATHS = {
    REQUEST_SCHEMA: (
        _PROTOTYPE / "schemas" /
        "scientific_solver_request_v1_candidate.schema.json"),
    BUNDLE_SCHEMA: (
        _PROTOTYPE / "schemas" /
        "scientific_solver_proposal_bundle_v1_candidate.schema.json"),
}
_ID_FIELDS = {
    REQUEST_SCHEMA: ("request_id", "solver-request-sha256-"),
    BUNDLE_SCHEMA: ("bundle_id", "solver-proposal-bundle-sha256-"),
}


class CompletionContractRejected(ValueError):
    """A request or complete-proposal accounting contract failed."""


@functools.lru_cache(maxsize=2)
def _validator(schema_name):
    schema = CI.loads_exact_json(
        _SCHEMA_PATHS[schema_name].read_text(encoding="utf-8"))
    return jsonschema.Draft202012Validator(schema)


def _digest(schema_name, body):
    return hashlib.sha256(CI.canonical_bytes([
        "autotqft-scientific-execution-contract@v1",
        schema_name,
        body,
    ])).hexdigest()


def _mint(schema_name, body):
    field, prefix = _ID_FIELDS[schema_name]
    exact = REFERENCE.copy_exact(body)
    return {
        "schema": schema_name,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        field: prefix + _digest(schema_name, exact),
        "body": exact,
    }


def _validate_shape_and_id(document, schema_name):
    try:
        CI.canonical_bytes(document)
        _validator(schema_name).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise CompletionContractRejected(
            schema_name + " structural contract failed") from exc
    field, prefix = _ID_FIELDS[schema_name]
    if document[field] != prefix + _digest(schema_name, document["body"]):
        raise CompletionContractRejected(
            schema_name + " identifier does not bind its complete body")


def _artifact_ids(references, label):
    for reference in references:
        REFERENCE.validate(reference)
    identifiers = [reference["artifact_id"] for reference in references]
    if len(set(identifiers)) != len(identifiers):
        raise CompletionContractRejected(label + " repeats an artifact identity")
    return identifiers


def _require_sorted(values, key, label):
    if values != sorted(values, key=key):
        raise CompletionContractRejected(label + " is not in canonical order")


def _operational_controls():
    return {
        "diagnostic_wall_time_stop_seconds": None,
        "diagnostic_process_tree_memory_stop_bytes": None,
        "worker_count": 1,
        "on_operational_stop": (
            "retain_materialized_proposals_and_report_no_verdict"),
        "scientific_scope_effect": "none",
        "time_for_space_substitution": False,
    }


def build_request(
        target_profile, presentation_profile, input_artifacts,
        exact_coordinate_domain, solver_route_profile, equivalence_profile,
        source_mode):
    body = {
        "authority": _REQUEST_AUTHORITY,
        "query_kind": _QUERY_KIND,
        "scientific_scope": _SCIENTIFIC_SCOPE,
        "target_profile": target_profile,
        "presentation_profile": presentation_profile,
        "input_artifacts": REFERENCE.copy_exact(input_artifacts),
        "exact_coordinate_domain": REFERENCE.copy_exact(
            exact_coordinate_domain),
        "solver_route_profile": solver_route_profile,
        "equivalence_profile": equivalence_profile,
        "source_mode": source_mode,
        "output_retention": (
            "all_materialized_complete_presentations_accounted"),
        "operational_controls": _operational_controls(),
        "verdict_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = _mint(REQUEST_SCHEMA, body)
    return validate_request(document)


def validate_request(document):
    _validate_shape_and_id(document, REQUEST_SCHEMA)
    body = document["body"]
    if (
            body["authority"] != _REQUEST_AUTHORITY or
            body["query_kind"] != _QUERY_KIND or
            body["scientific_scope"] != _SCIENTIFIC_SCOPE or
            body["source_mode"] not in _SOURCE_MODES or
            body["operational_controls"] != _operational_controls()):
        raise CompletionContractRejected("symmetry completion request changed")
    _artifact_ids(body["input_artifacts"], "completion input artifacts")
    REFERENCE.validate(body["exact_coordinate_domain"])
    return document


def document_reference(document):
    if document.get("schema") == REQUEST_SCHEMA:
        validate_request(document)
        field = "request_id"
    elif document.get("schema") == BUNDLE_SCHEMA:
        raise CompletionContractRejected(
            "bundle reference requires its exact request")
    else:
        raise CompletionContractRejected("unknown completion contract")
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[field], document["schema"], raw)


def bundle_reference(document, request):
    validate_bundle(document, request)
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document["bundle_id"], BUNDLE_SCHEMA, raw)


def build_bundle(
        request, execution_outcome, proposals, raw_engine_candidates_seen,
        complete_presentations_materialized,
        all_raw_candidate_dispositions_accounted):
    validate_request(request)
    exact_proposals = REFERENCE.copy_exact(proposals)
    distinct = len(exact_proposals)
    body = {
        "authority": _BUNDLE_AUTHORITY,
        "request_reference": document_reference(request),
        "query_kind": _QUERY_KIND,
        "source_mode": request["body"]["source_mode"],
        "execution_outcome": execution_outcome,
        "proposals": exact_proposals,
        "certificate_candidates": [],
        "resume_frontiers": [],
        "materialization_accounting": {
            "raw_engine_candidates_seen": raw_engine_candidates_seen,
            "complete_presentations_materialized": (
                complete_presentations_materialized),
            "distinct_complete_presentations": distinct,
            "byte_duplicate_materializations": (
                complete_presentations_materialized - distinct),
            "emitted_distinct_proposals": distinct,
            "all_materialized_complete_presentations_accounted": True,
            "all_raw_candidate_dispositions_accounted": (
                all_raw_candidate_dispositions_accounted),
        },
        "scientific_verdict": "NONE",
        "search_exhaustion_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = _mint(BUNDLE_SCHEMA, body)
    return validate_bundle(document, request)


def validate_bundle(document, request):
    validate_request(request)
    _validate_shape_and_id(document, BUNDLE_SCHEMA)
    body = document["body"]
    if (
            body["authority"] != _BUNDLE_AUTHORITY or
            body["request_reference"] != document_reference(request) or
            body["query_kind"] != _QUERY_KIND or
            body["source_mode"] != request["body"]["source_mode"] or
            body["execution_outcome"] not in _OUTCOMES or
            body["certificate_candidates"] != [] or
            body["resume_frontiers"] != []):
        raise CompletionContractRejected("symmetry completion bundle changed")
    proposals = body["proposals"]
    _require_sorted(
        proposals, lambda row: row["proposal_artifact"]["artifact_id"],
        "completion proposals")
    proposal_ids = _artifact_ids(
        [row["proposal_artifact"] for row in proposals],
        "completion proposals")
    origin_ids = []
    for proposal in proposals:
        if proposal["source_mode"] != body["source_mode"]:
            raise CompletionContractRejected(
                "proposal source mode differs from its request")
        _require_sorted(
            proposal["origin_ids"], lambda value: value,
            "proposal origins")
        origin_ids.extend(proposal["origin_ids"])
    if len(set(origin_ids)) != len(origin_ids):
        raise CompletionContractRejected(
            "one materialization origin was assigned more than once")
    accounting = body["materialization_accounting"]
    materialized = accounting["complete_presentations_materialized"]
    distinct = accounting["distinct_complete_presentations"]
    duplicates = accounting["byte_duplicate_materializations"]
    if (
            materialized != len(origin_ids) or
            distinct != len(proposals) or
            accounting["emitted_distinct_proposals"] != len(proposals) or
            duplicates != materialized - distinct or duplicates < 0 or
            accounting["raw_engine_candidates_seen"] < materialized or
            len(proposal_ids) != len(set(proposal_ids))):
        raise CompletionContractRejected(
            "complete proposal accounting is inconsistent")
    return document


def loads_exact_document(raw, request=None):
    if not isinstance(raw, bytes):
        raise CompletionContractRejected("completion contract requires bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, ValueError) as exc:
        raise CompletionContractRejected(
            "completion contract is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CompletionContractRejected(
            "completion contract bytes are not canonical exact JSON")
    if document.get("schema") == REQUEST_SCHEMA:
        return validate_request(document)
    if document.get("schema") == BUNDLE_SCHEMA and request is not None:
        return validate_bundle(document, request)
    raise CompletionContractRejected("unknown or unbound completion contract")
