"""Exact completion requests and complete multi-output returns.

Raw engine counts do not prove validity, coverage or causal provenance.
Ordered materializations are data in the return, not separate origin artifacts.
"""

from __future__ import annotations

import functools
import hashlib
import json
import math
from pathlib import Path
from types import MappingProxyType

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
QUERY_SCOPE = {
    "find_one_presentation": "one_presentation_existence_search_no_family_claim",
    "complete_partial_presentation": "declared_partial_coordinate_completion_no_family_claim",
    "enumerate_declared_finite_solution_domain": "declared_finite_solution_domain_exhaustion",
    "propose_empty_domain_certificate": "declared_finite_solution_domain_emptiness",
}
# Fixed scientific request fields, not a backend/plugin registry. Generic
# requests remain open; only these existing direct consumers select this table.
DIRECT_REQUEST_FIELDS = {
    route: dict(query_kind=query, target_profile=target + "-category-validity@v1",
                presentation_profile="complete-exact-" + profile + "-presentation@v1",
                equivalence_profile="no-equivalence-claim@v1" if equivalence == "no"
                else equivalence + "-equivalence@v1")
    for route, query, target, profile, equivalence in (
        ("scalar-pentagon-normal-return-batch@v1", "find_one_presentation", "fusion", "nf", "no"),
        ("scalar-pentagon-full-ideal-atlas-normal-return-batch@v1", "enumerate_declared_finite_solution_domain", "fusion", "nf", "fusion"),
        ("scalar-pentagon-main-slice-normal-return-batch@v1", "enumerate_declared_finite_solution_domain", "fusion", "nf", "fusion"),
        ("scalar-hexagon-normal-return-batch@v1", "complete_partial_presentation", "braided-fusion", "nfr", "no"),
        ("scalar-hexagon-enumeration-normal-return-batch@v1", "enumerate_declared_finite_solution_domain", "braided-fusion", "nfr", "joint-fr"),
        ("exact-scalar-hexagon-emptiness@v1", "propose_empty_domain_certificate", "braided-fusion", "nfr", "joint-fr"),
    )
}
DIRECT_REQUEST_FIELDS["scalar-pentagon-global-empty-locus@v1"] = dict(
    query_kind="propose_empty_domain_certificate", target_profile="scalar-fusion-category-empty-locus@v1",
    presentation_profile="complete-exact-nf-presentation@v1", equivalence_profile="no-equivalence-claim@v1")
SOURCE_MODES = {
    "source_blind_discovery", "source_blind_production",
    "external_validation_no_ingest", "synthetic_regression",
}
EXECUTION_OUTCOMES = {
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
    exact = CI.copy_exact(body)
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


def default_operational_controls():
    """Operational defaults impose no wall-time or memory stop."""
    return {
        "diagnostic_wall_time_stop_seconds": None,
        "diagnostic_process_tree_memory_stop_bytes": None,
        "worker_count": 1,
        "on_operational_stop": (
            "retain_materialized_proposals_and_report_no_verdict"),
        "scientific_scope_effect": "none",
        "time_for_space_substitution": False,
    }


def operational_controls(
        wall_time_stop_seconds=None, process_tree_memory_stop_bytes=None,
        worker_count=1):
    """Bind exact operational controls without giving them scientific effect."""
    wall_time = wall_time_stop_seconds
    if isinstance(wall_time, float):
        if not math.isfinite(wall_time) or wall_time <= 0:
            raise CompletionContractRejected(
                "operational wall-time stop must be positive or absent")
        numerator, denominator = wall_time.as_integer_ratio()
        wall_time = {
            "schema": "exact-rational-duration-seconds@v1",
            "numerator_seconds": numerator, "denominator": denominator,
        }
    controls = default_operational_controls()
    controls["diagnostic_wall_time_stop_seconds"] = wall_time
    controls["diagnostic_process_tree_memory_stop_bytes"] = process_tree_memory_stop_bytes
    controls["worker_count"] = worker_count
    if (isinstance(wall_time, bool) or
            (wall_time is not None and not isinstance(wall_time, (int, dict)))):
        raise CompletionContractRejected(
            "operational wall-time stop has no exact representation")
    return controls


def build_request(
        target_profile, presentation_profile, input_artifacts,
        exact_coordinate_domain, solver_route_profile, equivalence_profile,
        source_mode, *, query_kind="complete_partial_presentation",
        operational_controls=None):
    if query_kind not in QUERY_SCOPE:
        raise CompletionContractRejected("unknown solver query kind")
    body = {
        "authority": _REQUEST_AUTHORITY,
        "query_kind": query_kind,
        "scientific_scope": QUERY_SCOPE[query_kind],
        "target_profile": target_profile,
        "presentation_profile": presentation_profile,
        "input_artifacts": CI.copy_exact(input_artifacts),
        "exact_coordinate_domain": CI.copy_exact(
            exact_coordinate_domain),
        "solver_route_profile": solver_route_profile,
        "equivalence_profile": equivalence_profile,
        "source_mode": source_mode,
        "output_retention": (
            "all_materialized_complete_presentations_accounted"),
        "operational_controls": CI.copy_exact(
            default_operational_controls()
            if operational_controls is None else operational_controls),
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
            body["scientific_scope"] != QUERY_SCOPE[body["query_kind"]] or
            body["source_mode"] not in SOURCE_MODES or
            body["operational_controls"]["scientific_scope_effect"] != "none"):
        raise CompletionContractRejected("completion request changed")
    _artifact_ids(body["input_artifacts"], "completion input artifacts")
    REFERENCE.validate(body["exact_coordinate_domain"])
    return document


def validate_direct_request(document):
    """Check route semantics after ordinary request structure/identity checks.

    Every selected route fixes its quantifier, proposition and input arity.
    This neither launches a backend nor grants validity or set authority.
    """
    try:
        body = document["body"]
        expected = DIRECT_REQUEST_FIELDS[body["solver_route_profile"]]
        inputs = body["input_artifacts"]
        arity = 1 if expected["presentation_profile"] == "complete-exact-nf-presentation@v1" else 2
        if (any(body[key] != value for key, value in expected.items()) or
                len(inputs) != arity or body["exact_coordinate_domain"] != inputs[0]):
            raise ValueError("direct request fields differ")
    except (KeyError, TypeError, ValueError, IndexError) as exc:
        raise CompletionContractRejected("direct request changed its route, quantifier or parent") from exc
    return document


def document_reference(document):
    if not isinstance(document, dict):
        raise CompletionContractRejected("completion contract must be an object")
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
        all_raw_candidate_dispositions_accounted, *, certificate_candidates=(),
        resume_frontiers=(), materializations=None, auxiliary_artifacts=(), detail=None,
        coverage=None):
    validate_request(request)
    exact_proposals = CI.copy_exact(proposals)
    distinct = len(exact_proposals)
    body = {
        "authority": _BUNDLE_AUTHORITY,
        "request_reference": document_reference(request),
        "query_kind": request["body"]["query_kind"],
        "source_mode": request["body"]["source_mode"],
        "execution_outcome": execution_outcome,
        "proposals": exact_proposals,
        "certificate_candidates": CI.copy_exact(certificate_candidates),
        "resume_frontiers": CI.copy_exact(resume_frontiers),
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
    if materializations is not None:
        body.update(materializations=CI.copy_exact(materializations),
                    auxiliary_artifacts=CI.copy_exact(auxiliary_artifacts), detail=detail,
                    coverage=CI.copy_exact(coverage))
    document = _mint(BUNDLE_SCHEMA, body)
    return validate_bundle(document, request)


def _bundle_context(document, request, schema):
    validate_request(request)
    _validate_shape_and_id(document, schema)
    body = document["body"]
    request_reference = REFERENCE.build(
        request["request_id"], REQUEST_SCHEMA, CI.canonical_bytes(request))
    if (body["authority"] != _BUNDLE_AUTHORITY or
            body["request_reference"] != request_reference or
            body["query_kind"] != request["body"]["query_kind"] or
            body["source_mode"] != request["body"]["source_mode"] or
            body["execution_outcome"] not in EXECUTION_OUTCOMES):
        raise CompletionContractRejected(
            "completion bundle changed its exact request or scope")
    return body


def _proposal_ownership(body):
    proposals = body["proposals"]
    _require_sorted(proposals,
                    lambda row: row["proposal_artifact"]["artifact_id"],
                    "completion proposals")
    _artifact_ids([row["proposal_artifact"] for row in proposals],
                  "completion proposals")
    origin_ids = []
    for proposal in proposals:
        if proposal["source_mode"] != body["source_mode"]:
            raise CompletionContractRejected("proposal source mode differs from its request")
        _require_sorted(proposal["origin_ids"], lambda value: value, "proposal origins")
        origin_ids.extend(proposal["origin_ids"])
    if len(set(origin_ids)) != len(origin_ids):
        raise CompletionContractRejected(
            "one materialization origin was assigned more than once")
    return origin_ids


def _certificate_scope(body):
    certificates = body["certificate_candidates"]
    _require_sorted(certificates,
                    lambda item: (item["certificate_kind"], item["artifact"]["artifact_id"]),
                    "certificate candidates")
    _artifact_ids([item["artifact"] for item in certificates], "certificate candidates")
    kinds = {item["certificate_kind"] for item in certificates}
    query_kind = body["query_kind"]
    if ("solution_family_coverage" in kinds and
            query_kind != "enumerate_declared_finite_solution_domain"):
        raise CompletionContractRejected(
            "coverage candidate belongs to the wrong solver query")
    if ("empty_locus" in kinds and
            (query_kind != "propose_empty_domain_certificate" or body["proposals"])):
        raise CompletionContractRejected(
            "empty-locus candidate conflicts with its query or proposals")
    if ("equivalence_quotient" in kinds and
            query_kind != "enumerate_declared_finite_solution_domain"):
        raise CompletionContractRejected(
            "quotient candidate belongs to the wrong solver query")
    _require_sorted(body["resume_frontiers"], lambda ref: ref["artifact_id"], "resume frontiers")
    _artifact_ids(body["resume_frontiers"], "resume frontiers")
    return kinds


def validate_bundle(document, request):
    body = _bundle_context(document, request, BUNDLE_SCHEMA)
    proposals = body["proposals"]
    origin_ids = _proposal_ownership(body)
    accounting = body["materialization_accounting"]
    materialized = accounting["complete_presentations_materialized"]
    distinct = accounting["distinct_complete_presentations"]
    duplicates = accounting["byte_duplicate_materializations"]
    if (materialized != len(origin_ids) or distinct != len(proposals) or
            accounting["emitted_distinct_proposals"] != len(proposals) or
            duplicates != materialized - distinct or duplicates < 0 or
            accounting["raw_engine_candidates_seen"] < materialized):
        raise CompletionContractRejected("complete proposal accounting is inconsistent")
    kinds = _certificate_scope(body)
    if kinds & {"solution_family_coverage", "empty_locus"} and (
            body["execution_outcome"] != "COMPLETED" or
            accounting["all_raw_candidate_dispositions_accounted"] is not True):
        raise CompletionContractRejected("set-level certificate candidate lacks completed raw accounting")
    if "materializations" in body:
        owners = {origin: row["proposal_artifact"] for row in proposals
                  for origin in row["origin_ids"]}
        rows = body["materializations"]
        if (len(rows) != materialized or
                len({row["origin_id"] for row in rows}) != len(rows) or
                {row["origin_id"]: row["proposal_artifact"] for row in rows} != owners):
            raise CompletionContractRejected("ordered materializations differ from proposal ownership")
        _artifact_ids(body["auxiliary_artifacts"], "completion auxiliary evidence")
    return document


def loads_exact_document(raw, request=None):
    try:
        document = CI.loads_canonical_document(raw, "completion contract")
    except (UnicodeError, ValueError) as exc:
        raise CompletionContractRejected(
            "completion contract is not a canonical exact JSON object") from exc
    if document.get("schema") == REQUEST_SCHEMA:
        return validate_request(document)
    if document.get("schema") == BUNDLE_SCHEMA and request is not None:
        return validate_bundle(document, request)
    raise CompletionContractRejected("unknown or unbound completion contract")


def validate_artifact_bytes(reference, raw, label):
    """Require one reference to bind the supplied immutable bytes exactly."""
    if not isinstance(raw, bytes):
        raise CompletionContractRejected(label + " bytes are not frozen")
    try:
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CompletionContractRejected(
            label + " artifact reference is invalid") from exc
    if expected != reference:
        raise CompletionContractRejected(
            label + " bytes differ from their artifact reference")


def presentation_reference(raw, presentation_profile):
    """The same typed complete-presentation identity on materialize and read."""
    digest = hashlib.sha256(CI.canonical_bytes([
        "autotqft-solver-proposal-artifact@v1", presentation_profile,
        len(raw), hashlib.sha256(raw).hexdigest(),
    ])).hexdigest()
    return REFERENCE.build(
        "solver-proposal-sha256-" + digest, presentation_profile, raw)


class MaterializedProposalBatch:
    """Frozen completion bytes; accessors return detached, already checked data."""

    __slots__ = (
        "_request_raw", "_bundle_raw", "_artifact_bytes",
        "_proposal_rows", "_artifact_references")

    def __init__(self, request_raw, bundle_raw, artifact_bytes, artifact_references):
        # Production and retained reading own validation. This handle stores
        # their checked immutable bytes; it is not another acceptance boundary.
        bundle = json.loads(bundle_raw)
        self._request_raw = request_raw
        self._bundle_raw = bundle_raw
        self._artifact_bytes = MappingProxyType(dict(artifact_bytes))
        self._artifact_references = {
            key: CI.canonical_bytes(ref) for key, ref in artifact_references.items()}
        self._proposal_rows = {
            row["proposal_artifact"]["artifact_id"]:
                self._artifact_references[row["proposal_artifact"]["artifact_id"]]
            for row in bundle["body"]["proposals"]
        }

    def __reduce__(self):
        raise TypeError("materialized proposal batches are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("materialized proposal batches are process-local")

    def __copy__(self):
        raise TypeError("materialized proposal batches cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("materialized proposal batches cannot be copied")

    @property
    def request(self):
        return json.loads(self._request_raw)

    @property
    def bundle(self):
        return json.loads(self._bundle_raw)

    @property
    def detail(self):
        return self.bundle["body"]["detail"]

    @property
    def materializations(self):
        """Every returned occurrence in solver order, including byte duplicates."""
        return self.bundle["body"]["materializations"]

    @property
    def proposal_ids(self):
        return tuple(sorted(self._proposal_rows))

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise CompletionContractRejected(
                "artifact is outside this materialized proposal batch") \
                from exc

    def artifact_reference(self, artifact_id):
        """Return the original typed reference, not a guessed JSON schema."""
        return json.loads(self._artifact_references[artifact_id])

    def proposal(self, proposal_id):
        """Resolve one exact proposal without changing its archive state."""
        try:
            reference = json.loads(self._proposal_rows[proposal_id])
        except (KeyError, TypeError, UnicodeDecodeError, ValueError) as exc:
            raise CompletionContractRejected(
                "proposal is outside this materialized proposal batch") \
                from exc
        return reference, self.artifact_bytes(reference["artifact_id"])


def materialize_batch(
        request, materialized_rows, execution_outcome, raw_count, detail, *,
        retained_input_bytes,
        certificate_candidates=None, retained_certificate_bytes=(),
        retained_auxiliary_bytes=(), coverage=None):
    """Store each complete spec once, with its original ordered occurrences."""
    validate_request(request)
    body = request["body"]
    if body["input_artifacts"] != [ref for ref, _ in retained_input_bytes]:
        raise CompletionContractRejected("retained completion inputs differ from the request")
    proposals, materializations, artifacts, references = {}, [], {}, {}

    def put(reference, raw):
        key = reference["artifact_id"]
        if key in artifacts and (artifacts[key] != raw or references[key] != reference):
            raise CompletionContractRejected("completion artifact identity has unequal data")
        artifacts[key], references[key] = raw, reference

    for row in materialized_rows:
        raw = CI.canonical_bytes(row["spec"])
        if raw not in proposals:
            ref = presentation_reference(raw, body["presentation_profile"])
            put(ref, raw)
            proposals[raw] = dict(proposal_artifact=ref, origin_ids=[],
                coordinate_closure="solver_asserted_complete_unverified",
                verification_state="NOT_YET_VERIFIED", source_mode=body["source_mode"])
        proposal = proposals[raw]
        proposal["origin_ids"].append(row["origin_id"])
        materializations.append(dict(origin_id=row["origin_id"],
                                     proposal_artifact=proposal["proposal_artifact"]))
    for proposal in proposals.values():
        proposal["origin_ids"].sort()
    exact_certificates = sorted(
        CI.copy_exact([] if certificate_candidates is None else certificate_candidates),
        key=lambda row: (row["certificate_kind"], row["artifact"]["artifact_id"]))
    bundle = build_bundle(
        request=request,
        execution_outcome=execution_outcome,
        proposals=sorted(proposals.values(), key=lambda row: row["proposal_artifact"]["artifact_id"]),
        certificate_candidates=exact_certificates,
        raw_engine_candidates_seen=raw_count,
        complete_presentations_materialized=len(materialized_rows),
        all_raw_candidate_dispositions_accounted=True,
        materializations=materializations, detail=detail, coverage=coverage,
        auxiliary_artifacts=sorted((ref for ref, _ in retained_auxiliary_bytes),
                                   key=lambda ref: ref["artifact_id"]))
    request_raw = CI.canonical_bytes(request)
    bundle_raw = CI.canonical_bytes(bundle)
    put(REFERENCE.build(request["request_id"], REQUEST_SCHEMA, request_raw), request_raw)
    put(REFERENCE.build(bundle["bundle_id"], BUNDLE_SCHEMA, bundle_raw), bundle_raw)
    for reference, raw in retained_input_bytes:
        validate_artifact_bytes(reference, raw, "completion input")
        put(reference, raw)
    expected_certificate_ids = {row["artifact"]["artifact_id"] for row in exact_certificates}
    if expected_certificate_ids != {ref["artifact_id"] for ref, _ in retained_certificate_bytes}:
        raise CompletionContractRejected("proposal batch certificate byte closure is incomplete")
    for reference, raw in retained_certificate_bytes:
        validate_artifact_bytes(reference, raw, "completion certificate candidate")
        put(reference, raw)
    for reference, raw in retained_auxiliary_bytes:
        validate_artifact_bytes(reference, raw, "completion auxiliary evidence")
        put(reference, raw)
    return MaterializedProposalBatch(
        request_raw, bundle_raw, artifacts, references)
