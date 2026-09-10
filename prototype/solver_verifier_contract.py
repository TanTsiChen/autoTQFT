"""ADR 0039 proposal-only solver/verifier execution contracts.

The three contracts in this module make execution roles and scientific
quantifiers explicit.  They validate portable content-bound request, proposal,
and receipt documents.  They do not invoke a solver or verifier, admit a
claim, decide category equivalence, mutate state, or write a database row.
"""

import functools
import hashlib
import math
import os
import re

import jsonschema

import canonical_identity as CI


REQUEST_SCHEMA = "scientific-solver-request@v1-candidate"
BUNDLE_SCHEMA = "scientific-solver-proposal-bundle@v1-candidate"
RECEIPT_SCHEMA = "scientific-verification-receipt@v1-candidate"
ARTIFACT_REFERENCE_SCHEMA = "scientific-artifact-reference@v1"

REQUEST_AUTHORITY = (
    "untrusted_solver_request_no_verdict_no_identity_no_admission_no_writer")
BUNDLE_AUTHORITY = (
    "untrusted_solver_proposals_no_verdict_no_identity_no_admission_no_writer")
RECEIPT_AUTHORITY = (
    "scoped_exact_candidate_receipt_no_admission_no_writer_no_product")

CANONICALIZER = "autotqft-exact-json@v1"
DIGEST_ALGORITHM = "sha256"

QUERY_SCOPE = {
    "find_one_presentation": (
        "one_presentation_existence_search_no_family_claim"),
    "complete_partial_presentation": (
        "declared_partial_coordinate_completion_no_family_claim"),
    "enumerate_declared_finite_solution_domain": (
        "declared_finite_solution_domain_exhaustion"),
    "propose_empty_domain_certificate": (
        "declared_finite_solution_domain_emptiness"),
}

SOURCE_MODES = {
    "source_blind_discovery",
    "source_blind_production",
    "external_validation_no_ingest",
    "synthetic_regression",
}

EXECUTION_OUTCOMES = {
    "COMPLETED",
    "RESOURCE_STOPPED",
    "INTERRUPTED",
    "UNSUPPORTED",
    "IMPLEMENTATION_FAILURE",
}

RECEIPT_OUTCOMES = {
    "PROVED",
    "DISPROVED",
    "INPUT_INVALID",
    "INPUT_INCOMPLETE",
    "UNRESOLVED",
    "UNSUPPORTED",
    "RESOURCE_STOPPED",
    "INTERRUPTED",
    "IMPLEMENTATION_FAILURE",
}

COST_CLASSES = (
    "C0_contract_bytes",
    "C1_based_ring",
    "C2_exact_necessary_invariants",
    "C3_local_blocks",
    "C4_global_coherence",
    "C5_child_profile",
    "C6_independent_replay",
    "C7_identity_equivalence",
    "C8_set_claims",
    "C9_state_release",
)
_COST_INDEX = {name: index for index, name in enumerate(COST_CLASSES)}

ROLE_SCOPES = {
    "primary_exact": {"one_closed_presentation"},
    # A child proposition may consume an exact positive receipt for an
    # immutable lower-rung parent.  This is neither a new primary proof nor an
    # independent replay: the child receipt must name its parent dependency
    # and may check only the additional closed coordinates/proposition.
    "dependent_exact": {"one_closed_presentation"},
    "independent_exact_replay": {"one_closed_presentation"},
    "assurance_composite_exact_replay": {
        "one_closed_presentation_assurance"},
    "set_certificate_exact_replay": {
        "declared_solution_family",
        "declared_empty_locus",
        "family_materialization_accounting",
    },
    "equivalence_certificate_exact_replay": {
        "exact_presentation_pair",
        "global_presentation_quotient",
    },
    "state_accounting_exact_replay": {"state_release_accounting"},
}

SCOPE_REQUIRED_CLASSES = {
    "one_closed_presentation_assurance": {"C6_independent_replay"},
    "exact_presentation_pair": {"C7_identity_equivalence"},
    "declared_solution_family": {"C8_set_claims"},
    "declared_empty_locus": {"C8_set_claims"},
    # A global quotient is not merely family accounting.  It must replay the
    # declared exact equivalence relation before it can close the set-level
    # quotient proposition.
    "global_presentation_quotient": {
        "C7_identity_equivalence", "C8_set_claims"},
    "family_materialization_accounting": {"C8_set_claims"},
    "state_release_accounting": {"C9_state_release"},
}

SET_CERTIFICATE_SCOPES = {
    "declared_solution_family",
    "declared_empty_locus",
    "family_materialization_accounting",
}

EQUIVALENCE_CERTIFICATE_SCOPES = {
    "exact_presentation_pair",
    "global_presentation_quotient",
}

SCOPE_MAX_CLASS = {
    "one_closed_presentation": "C5_child_profile",
    "one_closed_presentation_assurance": "C6_independent_replay",
    "exact_presentation_pair": "C7_identity_equivalence",
    "declared_solution_family": "C8_set_claims",
    "declared_empty_locus": "C8_set_claims",
    "global_presentation_quotient": "C8_set_claims",
    "family_materialization_accounting": "C8_set_claims",
    "state_release_accounting": "C9_state_release",
}

_ARTIFACT_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:@/-]*$")
_PROFILE = re.compile(r"^[a-z0-9][a-z0-9._@/-]*$")
_MEDIA_TYPE = re.compile(
    r"^[a-z0-9][a-z0-9.+-]*/[a-z0-9][a-z0-9.+-]*$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SCHEMA_PATHS = {
    REQUEST_SCHEMA: os.path.join(
        _HERE, "schemas", "scientific_solver_request_v1_candidate.schema.json"),
    BUNDLE_SCHEMA: os.path.join(
        _HERE, "schemas",
        "scientific_solver_proposal_bundle_v1_candidate.schema.json"),
    RECEIPT_SCHEMA: os.path.join(
        _HERE, "schemas",
        "scientific_verification_receipt_v1_candidate.schema.json"),
}
_ID_FIELDS = {
    REQUEST_SCHEMA: ("request_id", "solver-request-sha256-"),
    BUNDLE_SCHEMA: ("bundle_id", "solver-proposal-bundle-sha256-"),
    RECEIPT_SCHEMA: ("receipt_id", "verification-receipt-sha256-"),
}


class ExecutionContractRejected(ValueError):
    """A completed structural or semantic contract check rejected a document."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=None)
def _schema_validator(schema_name):
    path = _SCHEMA_PATHS[schema_name]
    with open(path, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document, schema_name):
    try:
        CI.canonical_bytes(document)
        _schema_validator(schema_name).validate(document)
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise ExecutionContractRejected(
            "%s structural contract rejected the document" % schema_name
        ) from exc


def _document_digest(schema_name, body):
    return _sha256(CI.canonical_bytes([
        "autotqft-scientific-execution-contract@v1",
        schema_name,
        body,
    ]))


def _mint_document(schema_name, body):
    id_field, prefix = _ID_FIELDS[schema_name]
    exact_body = _copy_exact(body)
    document = {
        "schema": schema_name,
        "canonicalizer": CANONICALIZER,
        "digest_algorithm": DIGEST_ALGORITHM,
        id_field: prefix + _document_digest(schema_name, exact_body),
        "body": exact_body,
    }
    return document


def _validate_document_id(document, schema_name):
    id_field, prefix = _ID_FIELDS[schema_name]
    expected = prefix + _document_digest(schema_name, document["body"])
    if document[id_field] != expected:
        raise ExecutionContractRejected(
            "%s content identifier does not bind its complete body" % schema_name)


def _artifact_ids(references, label):
    ids = [reference["artifact_id"] for reference in references]
    if len(set(ids)) != len(ids):
        raise ExecutionContractRejected(label + " repeats an artifact identity")
    return ids


def _validate_artifact_reference(reference):
    required = {
        "schema", "artifact_id", "artifact_schema", "media_type",
        "byte_count", "sha256",
    }
    if not isinstance(reference, dict) or set(reference) != required:
        raise ExecutionContractRejected("invalid path-free artifact reference")
    if reference["schema"] != ARTIFACT_REFERENCE_SCHEMA:
        raise ExecutionContractRejected("unknown artifact-reference schema")
    if (not isinstance(reference["artifact_id"], str) or
            not _ARTIFACT_ID.fullmatch(reference["artifact_id"])):
        raise ExecutionContractRejected("invalid artifact identity")
    if (not isinstance(reference["artifact_schema"], str) or
            not _PROFILE.fullmatch(reference["artifact_schema"])):
        raise ExecutionContractRejected("invalid artifact schema profile")
    if (not isinstance(reference["media_type"], str) or
            not _MEDIA_TYPE.fullmatch(reference["media_type"])):
        raise ExecutionContractRejected("invalid artifact media type")
    if (isinstance(reference["byte_count"], bool) or
            not isinstance(reference["byte_count"], int) or
            reference["byte_count"] < 0):
        raise ExecutionContractRejected("invalid artifact byte count")
    if (not isinstance(reference["sha256"], str) or
            not _SHA256.fullmatch(reference["sha256"])):
        raise ExecutionContractRejected("invalid artifact digest")
    return reference


def validate_artifact_reference(reference):
    """Validate one portable path-free exact artifact reference."""
    return _validate_artifact_reference(reference)


def _require_sorted(values, key, label):
    if values != sorted(values, key=key):
        raise ExecutionContractRejected(label + " is not in canonical order")


def artifact_reference(
        artifact_id, artifact_schema, raw_bytes, media_type="application/json"):
    """Build a portable path-free reference to exact artifact bytes."""
    if not isinstance(raw_bytes, bytes):
        raise ExecutionContractRejected("artifact reference requires exact bytes")
    reference = {
        "schema": ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "media_type": media_type,
        "byte_count": len(raw_bytes),
        "sha256": _sha256(raw_bytes),
    }
    return _validate_artifact_reference(reference)


def source_component_reference(relative, raw, *, profile):
    """Bind a logical source component using the caller's existing ID domain."""
    digest = _sha256(CI.canonical_bytes([
        "autotqft-" + profile + "-component@v1", relative, _sha256(raw)]))
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else "implementation-source@v1")
    return artifact_reference(
        profile + "-component-sha256-" + digest, schema, raw,
        media_type="application/json" if suffix == "json" else "text/plain")


class ReceiptEvidence:
    """Process-local frozen receipt bytes, not scientific or execution authority.

    Each source yields (artifact_id, bytes) pairs; repeated IDs require byte
    equality. Consumers must still validate their exact proposition, complete
    subject, parents and kernel. This class does not replay or persist evidence.
    """

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt, *artifact_sources):
        validate_verification_receipt(receipt)
        self._receipt_raw = CI.canonical_bytes(receipt)
        self._artifact_bytes = {receipt["receipt_id"]: self._receipt_raw}
        for source in artifact_sources:
            for artifact_id, raw in source:
                if (not isinstance(artifact_id, str) or
                        not _ARTIFACT_ID.fullmatch(artifact_id) or
                        not isinstance(raw, bytes)):
                    raise ExecutionContractRejected(
                        "receipt evidence requires artifact IDs and frozen bytes")
                prior = self._artifact_bytes.get(artifact_id)
                if prior is not None and prior != raw:
                    raise ExecutionContractRejected(
                        "receipt evidence artifact collision has unequal bytes")
                self._artifact_bytes[artifact_id] = raw

    def __reduce__(self):
        raise TypeError("receipt evidence is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("receipt evidence is process-local")

    def __copy__(self):
        raise TypeError("receipt evidence cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("receipt evidence cannot be copied")

    @property
    def receipt(self):
        return loads_exact_document(self._receipt_raw)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ExecutionContractRejected(
                "artifact is outside this receipt evidence") from exc


def recorded_kernel(receipt, read_artifact, *, schema):
    """Read the one selected kernel and join its outcome to its recorded receipt.

    No execution or current-source lookup occurs. The scientific consumer must
    still validate this kernel's exact profile and mathematical accounting.
    """
    validate_verification_receipt(receipt)
    references = {}
    for row in receipt["body"]["execution_trace"]:
        for ref in row["evidence_artifacts"]:
            if ref["artifact_schema"] != schema:
                continue
            key = ref["artifact_id"]
            if key in references and references[key] != ref:
                raise ExecutionContractRejected("recorded kernel has conflicting references")
            references[key] = ref
    if len(references) != 1:
        raise ExecutionContractRejected("receipt must name exactly one selected kernel")
    ref = next(iter(references.values()))
    raw = read_artifact(ref["artifact_id"])
    if artifact_reference(ref["artifact_id"], schema, raw,
            media_type=ref["media_type"]) != ref:
        raise ExecutionContractRejected("recorded kernel bytes differ from their reference")
    kernel = CI.loads_exact_json(raw.decode("utf-8"))
    if (not isinstance(kernel, dict) or CI.canonical_bytes(kernel) != raw or
            kernel.get("schema") != schema or
            kernel.get("outcome") != receipt["body"]["outcome"]):
        raise ExecutionContractRejected("recorded kernel contradicts its receipt")
    return kernel


def document_reference(document):
    """Return a portable byte binding after validating a contract document."""
    validate_document(document)
    raw = CI.canonical_bytes(document)
    id_field, _prefix = _ID_FIELDS[document["schema"]]
    return artifact_reference(
        document[id_field], document["schema"], raw, "application/json")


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
            raise ExecutionContractRejected(
                "operational wall-time stop must be positive or absent")
        numerator, denominator = wall_time.as_integer_ratio()
        wall_time = {
            "schema": "exact-rational-duration-seconds@v1",
            "numerator_seconds": numerator,
            "denominator": denominator,
        }
    controls = default_operational_controls()
    controls["diagnostic_wall_time_stop_seconds"] = wall_time
    controls["diagnostic_process_tree_memory_stop_bytes"] = (
        process_tree_memory_stop_bytes)
    controls["worker_count"] = worker_count
    # Structural validation occurs when the enclosing request is built. These
    # direct guards keep invalid values from being misreported as defaults.
    if (isinstance(wall_time, bool) or
            (wall_time is not None and
             not isinstance(wall_time, (int, dict)))):
        raise ExecutionContractRejected(
            "operational wall-time stop has no exact representation")
    return controls


def build_solver_request(
        query_kind, target_profile, presentation_profile, input_artifacts,
        exact_coordinate_domain, solver_route_profile, equivalence_profile,
        source_mode, operational_controls=None):
    if query_kind not in QUERY_SCOPE:
        raise ExecutionContractRejected("unknown solver query kind")
    body = {
        "authority": REQUEST_AUTHORITY,
        "query_kind": query_kind,
        "scientific_scope": QUERY_SCOPE[query_kind],
        "target_profile": target_profile,
        "presentation_profile": presentation_profile,
        "input_artifacts": _copy_exact(input_artifacts),
        "exact_coordinate_domain": _copy_exact(exact_coordinate_domain),
        "solver_route_profile": solver_route_profile,
        "equivalence_profile": equivalence_profile,
        "source_mode": source_mode,
        "output_retention": (
            "all_materialized_complete_presentations_accounted"),
        "operational_controls": _copy_exact(
            default_operational_controls()
            if operational_controls is None else operational_controls),
        "verdict_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = _mint_document(REQUEST_SCHEMA, body)
    validate_solver_request(document)
    return document


def validate_solver_request(document):
    _schema_validate(document, REQUEST_SCHEMA)
    _validate_document_id(document, REQUEST_SCHEMA)
    body = document["body"]
    if body["scientific_scope"] != QUERY_SCOPE[body["query_kind"]]:
        raise ExecutionContractRejected(
            "solver query kind and scientific scope differ")
    if body["source_mode"] not in SOURCE_MODES:
        raise ExecutionContractRejected("unknown solver source mode")
    _artifact_ids(body["input_artifacts"], "solver input artifacts")
    if body["operational_controls"]["scientific_scope_effect"] != "none":
        raise ExecutionContractRejected(
            "operational controls changed the scientific scope")
    return document


def _proposal_sort_key(proposal):
    return proposal["proposal_artifact"]["artifact_id"]


def _certificate_sort_key(candidate):
    return (candidate["certificate_kind"], candidate["artifact"]["artifact_id"])


def build_solver_proposal_bundle(
        request, execution_outcome, proposals, certificate_candidates,
        resume_frontiers, raw_engine_candidates_seen,
        complete_presentations_materialized,
        all_raw_candidate_dispositions_accounted):
    validate_solver_request(request)
    exact_proposals = _copy_exact(proposals)
    exact_certificates = _copy_exact(certificate_candidates)
    exact_frontiers = _copy_exact(resume_frontiers)
    distinct = len(exact_proposals)
    body = {
        "authority": BUNDLE_AUTHORITY,
        "request_reference": document_reference(request),
        "query_kind": request["body"]["query_kind"],
        "source_mode": request["body"]["source_mode"],
        "execution_outcome": execution_outcome,
        "proposals": exact_proposals,
        "certificate_candidates": exact_certificates,
        "resume_frontiers": exact_frontiers,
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
    document = _mint_document(BUNDLE_SCHEMA, body)
    validate_solver_proposal_bundle(document, request)
    return document


def validate_solver_proposal_bundle(document, request):
    validate_solver_request(request)
    _schema_validate(document, BUNDLE_SCHEMA)
    _validate_document_id(document, BUNDLE_SCHEMA)
    body = document["body"]
    if body["request_reference"] != document_reference(request):
        raise ExecutionContractRejected(
            "proposal bundle does not bind the exact solver request")
    if body["query_kind"] != request["body"]["query_kind"]:
        raise ExecutionContractRejected("proposal bundle changed the query kind")
    if body["source_mode"] != request["body"]["source_mode"]:
        raise ExecutionContractRejected("proposal bundle changed source mode")
    if body["execution_outcome"] not in EXECUTION_OUTCOMES:
        raise ExecutionContractRejected("unknown solver execution outcome")

    proposals = body["proposals"]
    _require_sorted(proposals, _proposal_sort_key, "solver proposals")
    proposal_ids = _artifact_ids(
        [proposal["proposal_artifact"] for proposal in proposals],
        "solver proposals")
    origin_ids = []
    for proposal in proposals:
        if proposal["source_mode"] != body["source_mode"]:
            raise ExecutionContractRejected(
                "proposal source mode differs from its request")
        _require_sorted(proposal["origin_ids"], lambda value: value,
                        "proposal origins")
        origin_ids.extend(proposal["origin_ids"])
    if len(set(origin_ids)) != len(origin_ids):
        raise ExecutionContractRejected(
            "one materialization origin was assigned more than once")

    accounting = body["materialization_accounting"]
    materialized = accounting["complete_presentations_materialized"]
    distinct = accounting["distinct_complete_presentations"]
    duplicates = accounting["byte_duplicate_materializations"]
    emitted = accounting["emitted_distinct_proposals"]
    if materialized != len(origin_ids):
        raise ExecutionContractRejected(
            "materialized complete presentations are not losslessly accounted")
    if distinct != len(proposals) or emitted != len(proposals):
        raise ExecutionContractRejected(
            "distinct complete-presentation accounting differs from proposals")
    if duplicates != materialized - distinct or duplicates < 0:
        raise ExecutionContractRejected(
            "byte-duplicate accounting is inconsistent")
    if accounting["raw_engine_candidates_seen"] < materialized:
        raise ExecutionContractRejected(
            "raw engine candidate count is below complete materializations")
    if len(proposal_ids) != len(set(proposal_ids)):
        raise ExecutionContractRejected("duplicate proposal identity")

    certificates = body["certificate_candidates"]
    _require_sorted(certificates, _certificate_sort_key,
                    "certificate candidates")
    _artifact_ids([item["artifact"] for item in certificates],
                  "certificate candidates")
    kinds = [item["certificate_kind"] for item in certificates]
    query_kind = body["query_kind"]
    if "solution_family_coverage" in kinds:
        if query_kind != "enumerate_declared_finite_solution_domain":
            raise ExecutionContractRejected(
                "coverage candidate belongs to the wrong solver query")
    if "empty_locus" in kinds:
        if query_kind != "propose_empty_domain_certificate" or proposals:
            raise ExecutionContractRejected(
                "empty-locus candidate conflicts with its query or proposals")
    if ("equivalence_quotient" in kinds and
            query_kind != "enumerate_declared_finite_solution_domain"):
        raise ExecutionContractRejected(
            "quotient candidate belongs to the wrong solver query")
    if any(kind in {"solution_family_coverage", "empty_locus"}
           for kind in kinds):
        if (body["execution_outcome"] != "COMPLETED" or
                accounting["all_raw_candidate_dispositions_accounted"]
                is not True):
            raise ExecutionContractRejected(
                "set-level certificate candidate lacks completed raw accounting")

    _require_sorted(
        body["resume_frontiers"], lambda ref: ref["artifact_id"],
        "resume frontiers")
    _artifact_ids(body["resume_frontiers"], "resume frontiers")
    return document


def _receipt_reuse_payload(body):
    return {
        "subject": body["subject"],
        "proposition_profile": body["proposition_profile"],
        "verification_route_profile": body["verification_route_profile"],
        "runtime_contract": body["runtime_contract"],
        "implementation": body["implementation"],
        "component_closure": body["component_closure"],
        "verifier_role": body["verifier_role"],
        "verification_scope": body["verification_scope"],
        "parent_receipt_ids": body["parent_receipt_ids"],
        "parent_implementation_ids": body["parent_implementation_ids"],
        "predicate_plan": body["predicate_plan"],
        "reuse_collision_policy": body["reuse_collision_policy"],
        "fresh_process": body["fresh_process"],
        "independent_from_parent": body["independent_from_parent"],
    }


def verification_reuse_key(body):
    return "verification-reuse-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-verification-reuse-key@v1",
        _receipt_reuse_payload(body),
    ]))


def _build_verification_receipt(
        verifier_role, verification_scope, subject, proposition_profile,
        verification_route_profile, runtime_contract, implementation,
        component_closure, parent_receipt_ids, predicate_plan,
        execution_trace, outcome, fresh_process=False,
        independent_from_parent=False, parent_implementation_ids=None):
    if parent_implementation_ids is None:
        parent_implementation_ids = []
    body = {
        "authority": RECEIPT_AUTHORITY,
        "verifier_role": verifier_role,
        "verification_scope": verification_scope,
        "subject": _copy_exact(subject),
        "proposition_profile": proposition_profile,
        "verification_route_profile": verification_route_profile,
        "runtime_contract": _copy_exact(runtime_contract),
        "implementation": _copy_exact(implementation),
        "component_closure": _copy_exact(component_closure),
        "parent_receipt_ids": _copy_exact(parent_receipt_ids),
        "parent_implementation_ids": _copy_exact(parent_implementation_ids),
        "predicate_plan": _copy_exact(predicate_plan),
        "execution_trace": _copy_exact(execution_trace),
        "outcome": outcome,
        "reuse_key": "",
        "reuse_collision_policy": (
            "sha256_address_hit_requires_exact_artifact_byte_comparison"),
        "fresh_process": fresh_process,
        "independent_from_parent": independent_from_parent,
        "repeated_same_implementation_counts_as_independent": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "search_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    body["reuse_key"] = verification_reuse_key(body)
    document = _mint_document(RECEIPT_SCHEMA, body)
    validate_verification_receipt(document)
    return document


def build_primary_object_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure, predicate_plan,
        execution_trace, outcome):
    """Build a receipt for one frozen closed presentation only."""
    return _build_verification_receipt(
        verifier_role="primary_exact",
        verification_scope="one_closed_presentation",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=[],
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
    )


def build_dependent_object_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        parent_receipt_ids, predicate_plan, execution_trace, outcome,
        fresh_process=False):
    """Build one closed child receipt over exact positive parent receipts.

    The child executor must bind the supplied complete child coordinates to
    the parent subjects before checking only the new proposition.  Parent
    receipt reuse is dependency accounting, not implementation independence.
    """
    return _build_verification_receipt(
        verifier_role="dependent_exact",
        verification_scope="one_closed_presentation",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def build_independent_object_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        primary_receipt_id, primary_implementation_id, predicate_plan,
        execution_trace, outcome):
    """Build one fresh-process replay by a distinct exact implementation."""
    return _build_verification_receipt(
        verifier_role="independent_exact_replay",
        verification_scope="one_closed_presentation",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=[primary_receipt_id],
        parent_implementation_ids=[primary_implementation_id],
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=True,
        independent_from_parent=True,
    )


def build_assurance_composite_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        parent_receipt_ids, parent_implementation_ids, predicate_plan,
        execution_trace, outcome):
    """Compose independent receipts without rerunning category algebra."""
    return _build_verification_receipt(
        verifier_role="assurance_composite_exact_replay",
        verification_scope="one_closed_presentation_assurance",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        parent_implementation_ids=parent_implementation_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
    )


def build_set_certificate_receipt(
        verification_scope, subject, proposition_profile,
        verification_route_profile, runtime_contract, implementation,
        component_closure, parent_receipt_ids, predicate_plan,
        execution_trace, outcome, fresh_process=False):
    """Replay one explicitly frozen family, emptiness, or accounting claim."""
    if verification_scope not in SET_CERTIFICATE_SCOPES:
        raise ExecutionContractRejected(
            "set-certificate entrypoint received a non-set scope")
    return _build_verification_receipt(
        verifier_role="set_certificate_exact_replay",
        verification_scope=verification_scope,
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def build_equivalence_certificate_receipt(
        verification_scope, subject, proposition_profile,
        verification_route_profile, runtime_contract, implementation,
        component_closure, parent_receipt_ids, predicate_plan,
        execution_trace, outcome, fresh_process=False):
    """Replay one exact pair or one frozen global quotient proposition."""
    if verification_scope not in EQUIVALENCE_CERTIFICATE_SCOPES:
        raise ExecutionContractRejected(
            "equivalence-certificate entrypoint received a non-equivalence scope")
    return _build_verification_receipt(
        verifier_role="equivalence_certificate_exact_replay",
        verification_scope=verification_scope,
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def build_state_accounting_receipt(
        subject, proposition_profile, verification_route_profile,
        runtime_contract, implementation, component_closure,
        parent_receipt_ids, predicate_plan, execution_trace, outcome,
        fresh_process=False):
    """Fold already-issued receipts without invoking category algebra."""
    return _build_verification_receipt(
        verifier_role="state_accounting_exact_replay",
        verification_scope="state_release_accounting",
        subject=subject,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_contract,
        implementation=implementation,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=fresh_process,
    )


def _validate_plan(plan, scope):
    ids = [item["predicate_id"] for item in plan]
    if len(set(ids)) != len(ids):
        raise ExecutionContractRejected("predicate plan repeats an identity")
    seen = set()
    previous_cost = -1
    for item in plan:
        cost = _COST_INDEX[item["cost_class"]]
        if cost < previous_cost:
            raise ExecutionContractRejected(
                "predicate plan violates cheap-exact monotone order")
        if any(dependency not in seen for dependency in item["depends_on"]):
            raise ExecutionContractRejected(
                "predicate dependency is absent or appears after its consumer")
        previous_cost = cost
        seen.add(item["predicate_id"])
    if plan[0]["cost_class"] != "C0_contract_bytes":
        raise ExecutionContractRejected(
            "every receipt must begin with exact contract-byte validation")
    maximum = _COST_INDEX[SCOPE_MAX_CLASS[scope]]
    if any(_COST_INDEX[item["cost_class"]] > maximum for item in plan):
        raise ExecutionContractRejected(
            "verification receipt crossed beyond its scoped execution class")
    if scope == "one_closed_presentation_assurance" and any(
            item["cost_class"] not in {
                "C0_contract_bytes", "C6_independent_replay"}
            for item in plan):
        raise ExecutionContractRejected(
            "assurance composition attempted to rerun category algebra")
    if scope == "state_release_accounting" and any(
            item["cost_class"] not in {
                "C0_contract_bytes", "C9_state_release"}
            for item in plan):
        raise ExecutionContractRejected(
            "state or release accounting attempted category algebra")
    required = SCOPE_REQUIRED_CLASSES.get(scope, set())
    present = {item["cost_class"] for item in plan}
    if not required.issubset(present):
        raise ExecutionContractRejected(
            "receipt plan omits a cost class required by its scope")


def _validate_trace(plan, trace, outcome):
    if len(trace) > len(plan):
        raise ExecutionContractRejected("execution trace exceeds predicate plan")
    for index, trace_item in enumerate(trace):
        if trace_item["predicate_id"] != plan[index]["predicate_id"]:
            raise ExecutionContractRejected(
                "execution trace is not a cheap-exact plan prefix")
        if index < len(trace) - 1 and trace_item["outcome"] != "PROVED":
            raise ExecutionContractRejected(
                "execution continued after a non-positive exact predicate")
    if outcome == "PROVED":
        if len(trace) != len(plan) or any(
                item["outcome"] != "PROVED" for item in trace):
            raise ExecutionContractRejected(
                "positive receipt does not prove its complete predicate plan")
    else:
        if trace[-1]["outcome"] != outcome:
            raise ExecutionContractRejected(
                "receipt outcome differs from its terminal trace item")


def validate_verification_receipt(document):
    _schema_validate(document, RECEIPT_SCHEMA)
    _validate_document_id(document, RECEIPT_SCHEMA)
    body = document["body"]
    role = body["verifier_role"]
    scope = body["verification_scope"]
    if scope not in ROLE_SCOPES[role]:
        raise ExecutionContractRejected(
            "verifier role and verification scope differ")
    if body["outcome"] not in RECEIPT_OUTCOMES:
        raise ExecutionContractRejected("unknown verification outcome")

    _require_sorted(body["component_closure"],
                    lambda ref: ref["artifact_id"], "component closure")
    _artifact_ids(body["component_closure"], "component closure")
    _require_sorted(body["parent_receipt_ids"], lambda value: value,
                    "parent receipt identities")
    _require_sorted(body["parent_implementation_ids"], lambda value: value,
                    "parent implementation identities")
    if role == "independent_exact_replay":
        if (len(body["parent_receipt_ids"]) != 1 or
                len(body["parent_implementation_ids"]) !=
                len(body["parent_receipt_ids"]) or
                body["independent_from_parent"] is not True or
                body["fresh_process"] is not True):
            raise ExecutionContractRejected(
                "independent replay lacks fresh parent implementation accounting")
        if body["implementation"]["artifact_id"] in body[
                "parent_implementation_ids"]:
            raise ExecutionContractRejected(
                "repeated implementation was presented as independent replay")
    elif body["independent_from_parent"] is not False:
        raise ExecutionContractRejected(
            "non-independent receipt asserted implementation independence")
    elif role != "assurance_composite_exact_replay" and body[
            "parent_implementation_ids"]:
        raise ExecutionContractRejected(
            "non-independent receipt retained an independence comparison")
    if role == "assurance_composite_exact_replay" and len(body[
            "parent_receipt_ids"]) < 2:
        raise ExecutionContractRejected(
            "assurance composite lacks two evidence paths")
    if role == "assurance_composite_exact_replay" and len(
            body["parent_implementation_ids"]) != len(
                body["parent_receipt_ids"]):
        raise ExecutionContractRejected(
            "assurance composite omitted parent implementation accounting")
    if role == "primary_exact" and body["parent_receipt_ids"]:
        raise ExecutionContractRejected(
            "primary one-object receipt acquired parent receipt dependencies")
    if role == "dependent_exact" and not body["parent_receipt_ids"]:
        raise ExecutionContractRejected(
            "dependent one-object receipt lacks a parent receipt dependency")
    if scope == "exact_presentation_pair" and len(
            body["parent_receipt_ids"]) != 2:
        raise ExecutionContractRejected(
            "exact presentation-pair receipt does not bind exactly two parents")
    if scope in {"declared_solution_family", "global_presentation_quotient"} and not body[
            "parent_receipt_ids"]:
        raise ExecutionContractRejected(
            "nonempty family receipt lacks validated presentation parents")
    if scope == "state_release_accounting" and not body[
            "parent_receipt_ids"]:
        raise ExecutionContractRejected(
            "state accounting receipt lacks input receipt dependencies")

    _validate_plan(body["predicate_plan"], scope)
    _validate_trace(
        body["predicate_plan"], body["execution_trace"], body["outcome"])
    if body["reuse_key"] != verification_reuse_key(body):
        raise ExecutionContractRejected(
            "verification reuse key omits or changes a complete binding")
    return document


def validate_document(document, linked_request=None):
    if not isinstance(document, dict):
        raise ExecutionContractRejected("execution contract must be an object")
    schema_name = document.get("schema")
    if schema_name == REQUEST_SCHEMA:
        return validate_solver_request(document)
    if schema_name == BUNDLE_SCHEMA:
        if linked_request is None:
            raise ExecutionContractRejected(
                "proposal bundle validation requires its exact request")
        return validate_solver_proposal_bundle(document, linked_request)
    if schema_name == RECEIPT_SCHEMA:
        return validate_verification_receipt(document)
    raise ExecutionContractRejected("unknown scientific execution contract")


def loads_exact_document(raw_bytes, linked_request=None):
    """Parse canonical UTF-8 bytes with duplicate-key and float rejection."""
    if not isinstance(raw_bytes, bytes):
        raise ExecutionContractRejected("execution contract input must be bytes")
    try:
        text = raw_bytes.decode("utf-8")
        document = CI.loads_exact_json(text)
    except (UnicodeDecodeError, ValueError) as exc:
        raise ExecutionContractRejected(
            "execution contract is not exact UTF-8 JSON") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise ExecutionContractRejected(
            "execution contract bytes are not canonical exact JSON")
    validate_document(document, linked_request=linked_request)
    return document
