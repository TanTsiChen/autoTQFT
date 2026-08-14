"""No-verdict C8 input boundary for one declared empty scalar R domain.

An archived zero-proposal solver return is only lossless execution history.
This manifest binds that immutable batch to one separately identified exact
emptiness candidate and the exact positive F parent.  It grants no emptiness,
coverage, equivalence, identity, admission, writer, or product authority.
"""

import functools
import hashlib
import os

import jsonschema

import canonical_identity as CI
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT


SCHEMA = "scientific-empty-solution-domain-input@v1-candidate"
AUTHORITY = (
    "declared_empty_domain_c8_input_only_no_emptiness_verdict_no_identity_no_writer")
CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"
READY = "READY_FOR_EMPTY_C8_CERTIFICATE_REPLAY"
EMBEDDED_CANDIDATE = "embedded_in_solver_normal_return_bundle"
POST_ARCHIVE_CANDIDATE = "post_archive_independent_candidate"
CANDIDATE_SCHEMA = (
    "scientific-scalar-braiding-coverage-candidate@v1-candidate")
MEMBER_PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
PARENT_PROPOSITION_PROFILE = "fusion-category-validity@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_empty_solution_domain_input_v1_candidate.schema.json")


class EmptySolutionDomainInputRejected(ValueError):
    """The zero batch, parent, candidate, or exact-byte closure is invalid."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


@functools.lru_cache(maxsize=1)
def _schema_validator():
    with open(_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _input_id(body):
    return "empty-solution-domain-input-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-empty-solution-domain-input@v1",
            SCHEMA, body,
        ]))


def _document_reference(document, id_field):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document[id_field], document["schema"], raw)


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise EmptySolutionDomainInputRejected(label + " bytes are not frozen")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise EmptySolutionDomainInputRejected(
            label + " reference is invalid") from exc
    if reference != expected:
        raise EmptySolutionDomainInputRejected(
            label + " bytes differ from their exact reference")


def validate_empty_solution_domain_input(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input structural contract failed") from exc
    if document["input_id"] != _input_id(document["body"]):
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input identity is stale")
    body = document["body"]
    if body["authority"] != AUTHORITY:
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input authority changed")
    try:
        for field in (
                "solver_request", "solver_proposal_bundle",
                "coverage_certificate_candidate", "fusion_parent_subject",
                "fusion_parent_receipt"):
            CONTRACT._validate_artifact_reference(body[field])
    except (KeyError, TypeError, ValueError) as exc:
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input has an invalid reference") from exc
    if (
            body["solver_request"]["artifact_schema"] !=
                CONTRACT.REQUEST_SCHEMA or
            body["solver_proposal_bundle"]["artifact_schema"] !=
                CONTRACT.BUNDLE_SCHEMA or
            body["coverage_certificate_candidate"]["artifact_schema"] !=
                CANDIDATE_SCHEMA or
            body["fusion_parent_receipt"]["artifact_schema"] !=
                CONTRACT.RECEIPT_SCHEMA or
            body["member_proposition_profile"] !=
                MEMBER_PROPOSITION_PROFILE or
            body["c8_replay_readiness"] != READY):
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input binds another proposition")
    expected_query = (
        "propose_empty_domain_certificate"
        if body["coverage_candidate_binding"] == EMBEDDED_CANDIDATE else
        "enumerate_declared_finite_solution_domain")
    if body["query_kind"] != expected_query:
        raise EmptySolutionDomainInputRejected(
            "empty candidate provenance differs from its query quantifier")
    return document


def _validated_parent(parent_execution):
    try:
        (
            receipt, receipt_reference, receipt_raw,
            subject_reference, subject_raw,
        ) = CHILD._validate_parent_execution(parent_execution)
    except (KeyError, TypeError, ValueError) as exc:
        raise EmptySolutionDomainInputRejected(
            "empty domain requires one exact positive F-parent execution") from exc
    return (
        receipt, receipt_reference, receipt_raw,
        subject_reference, subject_raw)


def _validate_request_bundle(
        request, bundle, parent_reference, parent_receipt_reference, binding,
        coverage_reference):
    try:
        CONTRACT.validate_solver_request(request)
        CONTRACT.validate_solver_proposal_bundle(bundle, request)
    except (TypeError, ValueError) as exc:
        raise EmptySolutionDomainInputRejected(
            "empty domain request or bundle is invalid") from exc
    body = request["body"]
    expected_query = (
        "propose_empty_domain_certificate"
        if binding == EMBEDDED_CANDIDATE else
        "enumerate_declared_finite_solution_domain")
    expected_route = (
        "exact-scalar-hexagon-emptiness@v1"
        if binding == EMBEDDED_CANDIDATE else
        "scalar-hexagon-enumeration-normal-return-batch@v1")
    if (
            binding not in {EMBEDDED_CANDIDATE, POST_ARCHIVE_CANDIDATE} or
            body["query_kind"] != expected_query or
            body["solver_route_profile"] != expected_route or
            body["target_profile"] != MEMBER_PROPOSITION_PROFILE or
            body["equivalence_profile"] != "joint-fr-equivalence@v1" or
            body["exact_coordinate_domain"] != parent_reference or
            body["input_artifacts"] != [
                parent_reference, parent_receipt_reference]):
        raise EmptySolutionDomainInputRejected(
            "empty domain request changed its parent, route, or quantifier")
    bundle_body = bundle["body"]
    accounting = bundle_body["materialization_accounting"]
    if (
            bundle_body["execution_outcome"] != "COMPLETED" or
            bundle_body["proposals"] or
            accounting["raw_engine_candidates_seen"] != 0 or
            accounting["complete_presentations_materialized"] != 0 or
            accounting["distinct_complete_presentations"] != 0 or
            accounting["emitted_distinct_proposals"] != 0 or
            accounting["all_raw_candidate_dispositions_accounted"] is not True):
        raise EmptySolutionDomainInputRejected(
            "empty domain requires exact completed zero-proposal accounting")
    certificates = bundle_body["certificate_candidates"]
    if binding == EMBEDDED_CANDIDATE:
        expected = [{
            "certificate_kind": "empty_locus",
            "artifact": coverage_reference,
            "scientific_authority": False,
        }]
        if certificates != expected:
            raise EmptySolutionDomainInputRejected(
                "embedded empty candidate differs from the solver bundle")
    elif certificates:
        raise EmptySolutionDomainInputRejected(
            "post-archive empty candidate was also embedded in solver history")


def build_empty_solution_domain_input(
        request, bundle, parent_execution, *, coverage_candidate_bytes,
        coverage_candidate_binding, coverage_candidate_reference):
    """Build a no-verdict exact empty-domain C8 input manifest."""
    (
        _receipt, parent_receipt_reference, _parent_receipt_raw,
        parent_reference, _parent_raw,
    ) = _validated_parent(parent_execution)
    try:
        CONTRACT._validate_artifact_reference(coverage_candidate_reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise EmptySolutionDomainInputRejected(
            "empty coverage candidate reference is invalid") from exc
    if coverage_candidate_reference["artifact_schema"] != CANDIDATE_SCHEMA:
        raise EmptySolutionDomainInputRejected(
            "empty coverage candidate has another profile")
    _artifact_bytes_match(
        coverage_candidate_reference, coverage_candidate_bytes,
        "empty coverage candidate")
    _validate_request_bundle(
        request, bundle, parent_reference, parent_receipt_reference,
        coverage_candidate_binding, coverage_candidate_reference)
    request_body = request["body"]
    body = {
        "authority": AUTHORITY,
        "solver_request": _document_reference(request, "request_id"),
        "solver_proposal_bundle": _document_reference(bundle, "bundle_id"),
        "coverage_certificate_candidate": _copy_exact(
            coverage_candidate_reference),
        "coverage_candidate_binding": coverage_candidate_binding,
        "fusion_parent_subject": _copy_exact(parent_reference),
        "fusion_parent_receipt": _copy_exact(parent_receipt_reference),
        "member_proposition_profile": MEMBER_PROPOSITION_PROFILE,
        "presentation_profile": request_body["presentation_profile"],
        "query_kind": request_body["query_kind"],
        "domain_semantics": (
            "complete_exact_hexagon_coordinate_domain_over_one_exact_f_parent"),
        "zero_proposal_semantics": (
            "archived_zero_presentation_batch_requires_independent_exact_"
            "emptiness_replay"),
        "c8_replay_readiness": READY,
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": SCHEMA,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        "input_id": _input_id(body),
        "body": body,
    }
    return validate_empty_solution_domain_input(document)


def loads_exact_empty_solution_domain_input(raw_bytes):
    if not isinstance(raw_bytes, bytes):
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input requires exact bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise EmptySolutionDomainInputRejected(
            "empty solution-domain input bytes are not canonical")
    return validate_empty_solution_domain_input(document)


class ResolvedEmptySolutionDomainInput:
    """Process-local exact-byte closure with no emptiness authority."""

    __slots__ = ("_document_raw", "_artifacts")

    def __init__(self, document_raw, artifacts):
        self._document_raw = document_raw
        self._artifacts = artifacts

    def __reduce__(self):
        raise TypeError("resolved empty-domain inputs are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("resolved empty-domain inputs are process-local")

    @property
    def document(self):
        return loads_exact_empty_solution_domain_input(self._document_raw)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifacts))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifacts[artifact_id]
        except KeyError as exc:
            raise EmptySolutionDomainInputRejected(
                "artifact is outside the resolved empty-domain input") from exc


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise EmptySolutionDomainInputRejected(
            "empty-domain artifact collision has unequal bytes")
    store[artifact_id] = raw


def resolve_empty_solution_domain_input(
        document, *, request_bytes, bundle_bytes, parent_execution,
        coverage_candidate_bytes):
    """Resolve every exact artifact before the profile-specific C8 replay."""
    validate_empty_solution_domain_input(document)
    (
        _receipt, parent_receipt_reference, parent_receipt_raw,
        parent_reference, parent_raw,
    ) = _validated_parent(parent_execution)
    try:
        request = CONTRACT.loads_exact_document(request_bytes)
        bundle = CONTRACT.loads_exact_document(
            bundle_bytes, linked_request=request)
    except (TypeError, ValueError) as exc:
        raise EmptySolutionDomainInputRejected(
            "resolved empty request or bundle bytes are invalid") from exc
    body = document["body"]
    if (
            _document_reference(request, "request_id") !=
                body["solver_request"] or
            _document_reference(bundle, "bundle_id") !=
                body["solver_proposal_bundle"] or
            parent_reference != body["fusion_parent_subject"] or
            parent_receipt_reference != body["fusion_parent_receipt"]):
        raise EmptySolutionDomainInputRejected(
            "resolved empty-domain dependencies differ from the manifest")
    _artifact_bytes_match(
        body["coverage_certificate_candidate"], coverage_candidate_bytes,
        "resolved empty coverage candidate")
    _validate_request_bundle(
        request, bundle, parent_reference, parent_receipt_reference,
        body["coverage_candidate_binding"],
        body["coverage_certificate_candidate"])
    artifacts = {}
    for reference, raw in (
            (body["solver_request"], request_bytes),
            (body["solver_proposal_bundle"], bundle_bytes),
            (body["coverage_certificate_candidate"],
             coverage_candidate_bytes),
            (parent_reference, parent_raw),
            (parent_receipt_reference, parent_receipt_raw)):
        _artifact_bytes_match(reference, raw, "resolved empty-domain artifact")
        _put_artifact(artifacts, reference["artifact_id"], raw)
    return ResolvedEmptySolutionDomainInput(
        CI.canonical_bytes(document), artifacts)
