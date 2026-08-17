"""Proposal-only ADR 0039 N-to-F-to-R receipts inside an ADR 0040 closure.

The adapter consumes already materialized proposal batches and verification
executions.  It never invokes a solver, pentagon, hexagon, equivalence kernel,
state fold, writer, or database.  Existing receipt bytes remain unchanged.
"""

import hashlib
import re

import atlas_subject_artifact_current_candidate as CURRENT_SUBJECTS
import atlas_validator_component_current_candidate as CURRENT_COMPONENTS
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import complete_envelope_cr1_bridge as ENVELOPE_BRIDGE
import db_schema
import exact_runtime_attestation as RUNTIME
import identity_domain_registry_current_candidate as CURRENT_IDENTITIES
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_object_executor as OBJECT
import solver_verifier_proposal_adapters as PROPOSAL


CHAIN_SCHEMA = "scientific-scalar-category-receipt-chain-root@v1-candidate"
CHAIN_AUTHORITY = (
    "resolved_existing_receipts_no_algebra_no_verdict_no_admission_no_writer")
SYMMETRY_ROOT_SCHEMA = "scientific-a1-symmetry-receipt-root@v1-candidate"
SYMMETRY_ROOT_AUTHORITY = (
    "resolved_existing_symmetry_receipt_no_algebra_no_verdict_no_writer")
CR1_RUNTIME_SCHEMA = "atlas-runtime-contract@v2-candidate"
RUNTIME_BOUND_CHAIN_SCHEMA = (
    "scientific-scalar-category-receipt-chain-root@v2-candidate")
RUNTIME_BOUND_SYMMETRY_SCHEMA = (
    "scientific-a1-symmetry-receipt-root@v2-candidate")
RECEIPT_STATE_SCHEMA = "closed-artifact-receipt-state@v1-candidate"
RECEIPT_ASSEMBLY_SCHEMA = "closed-artifact-receipt-assembly@v1-candidate"
CR1_RUNTIME_AUTHORITY = (
    "closed_artifact_runtime_binding_no_verdict_no_admission_no_writer")
CR1_PROFILE_COMPONENT_ROLE = "atlas_profile_registry_validator"
CR1_PROFILE_COMPONENT_SCOPE = "closed_artifact_scalar_a1"
RUNTIME_BOUND_ROOT_AUTHORITY = (
    "runtime_bound_existing_receipt_closure_no_algebra_no_verdict_no_writer")

_CHAIN_PREFIX = "scalar-category-receipt-chain-sha256-"
_CHAIN_TAG = "autotqft-scalar-category-receipt-chain-root@v1"
_SYMMETRY_PREFIX = "a1-symmetry-receipt-root-sha256-"
_SYMMETRY_TAG = "autotqft-a1-symmetry-receipt-root@v1"
_CR1_RUNTIME_PREFIX = "atlas-runtime-contract-v2-sha256-"
_CR1_RUNTIME_TAG = "autotqft-atlas-runtime-contract@v2"
_RUNTIME_BOUND_CHAIN_PREFIX = "scalar-category-receipt-chain-v2-sha256-"
_RUNTIME_BOUND_CHAIN_TAG = (
    "autotqft-scalar-category-receipt-chain-root@v2")
_RUNTIME_BOUND_SYMMETRY_PREFIX = "a1-symmetry-receipt-root-v2-sha256-"
_RUNTIME_BOUND_SYMMETRY_TAG = (
    "autotqft-a1-symmetry-receipt-root@v2")
_RECEIPT_STATE_PREFIX = "closed-artifact-receipt-state-sha256-"
_RECEIPT_STATE_TAG = "autotqft-closed-artifact-receipt-state@v1"
_RECEIPT_ASSEMBLY_PREFIX = "closed-artifact-receipt-assembly-sha256-"
_RECEIPT_ASSEMBLY_TAG = "autotqft-closed-artifact-receipt-assembly@v1"
_RUNTIME_COMPONENT_PREFIX = "cr1-runtime-component-sha256-"
_RUNTIME_COMPONENT_TAG = "autotqft-cr1-runtime-component@v1"
_REFERENCE_FIELDS = {
    "schema", "artifact_id", "artifact_schema", "media_type",
    "byte_count", "sha256",
}
_FIELD_ROLES = {
    "request_reference": "solver_request",
    "input_artifacts": "solver_input",
    "exact_coordinate_domain": "coordinate_domain",
    "proposal_artifact": "proposed_presentation",
    "producer_artifacts": "producer_output",
    "resume_frontiers": "resume_frontier",
    "artifact": "embedded_artifact",
    "subject": "verified_subject",
    "runtime_contract": "runtime_contract",
    "implementation": "verifier_implementation",
    "component_closure": "validator_component",
    "evidence_artifacts": "predicate_evidence",
    "fusion_bundle": "fusion_proposal_bundle",
    "fusion_origins": "fusion_proposal_origin",
    "fusion_proposal": "fusion_selected_proposal",
    "fusion_receipt": "fusion_verification_receipt",
    "braiding_bundle": "braiding_proposal_bundle",
    "braiding_origins": "braiding_proposal_origin",
    "braided_proposal": "braiding_selected_proposal",
    "braided_receipt": "braided_verification_receipt",
    "symmetry_bundle": "symmetry_proposal_bundle",
    "symmetry_origins": "symmetry_proposal_origin",
    "symmetry_proposal": "symmetry_selected_proposal",
    "symmetry_receipt": "symmetry_verification_receipt",
    "base_runtime_contract": "runtime_base_contract",
    "effective_component_registry": "runtime_component_registry",
    "current_registry": "runtime_component_registry_snapshot",
    "identity_domain_registry": "identity_domain_registry",
    "subject_artifact_registry": "subject_artifact_registry",
    "closure_runtime_contract": "closed_artifact_runtime",
    "legacy_root": "legacy_receipt_root",
    "receipt_root": "receipt_root",
    "receipt": "state_receipt",
    "receipt_state": "receipt_state",
}
_PROFILE_TOKEN = re.compile(r"[^a-z0-9._@/-]+")

_COMPONENT_SOURCE_PROFILES = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)

_RUNTIME_SELECTION_FILES = (
    "prototype/atlas_runtime_contract_v1_candidate.json",
    "prototype/atlas_validator_component_registry_v14.py",
    "prototype/atlas_validator_component_registry_v14_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v14_candidate.schema.json",
    "prototype/atlas_validator_component_effective_v14.py",
    "prototype/atlas_validator_component_effective_v14_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_effective_v14_candidate.schema.json",
    "prototype/schemas/atlas_runtime_contract_v2_candidate.schema.json",
    "prototype/closed_artifact_archive.py",
    "prototype/solver_verifier_cr1_archive.py",
    "prototype/solver_verifier_cr1_fresh_replay.py",
    "prototype/solver_verifier_cr1_runtime_adapter.py",
    "prototype/complete_envelope_a1_oracle_capture.py",
    "prototype/complete_envelope_a1_fresh_replay.py",
    "prototype/complete_envelope_a1_scientific_crosswalk.py",
    "prototype/complete_envelope_a1_differential.py",
    "prototype/schemas/"
    "complete_envelope_a1_differential_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_fresh_process_replay_request_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_fresh_process_replay_receipt_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_durable_archive_result_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_collision_quarantine_v1_candidate.schema.json",
)

# Flat-current CR-1 selection surface.  These files replace the numbered
# Runtime/component roots above for current execution; the historical tuple is
# retained only for exact replay of already frozen Runtime documents.
_CURRENT_RUNTIME_SELECTION_FILES = (
    "prototype/atlas_runtime_contract_current_candidate.py",
    "prototype/atlas_runtime_contract_current_candidate.json",
    "prototype/atlas_subject_artifact_current_candidate.py",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/atlas_validator_component_current_candidate.py",
    "prototype/atlas_validator_component_current_candidate.json",
    "prototype/atlas_validator_component_current_runtime.py",
    "prototype/identity_domain_registry_current_candidate.py",
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/schemas/atlas_runtime_contract_v2_candidate.schema.json",
    "prototype/closed_artifact_archive.py",
    "prototype/solver_verifier_cr1_archive.py",
    "prototype/solver_verifier_cr1_fresh_replay.py",
    "prototype/solver_verifier_cr1_runtime_adapter.py",
    "prototype/complete_envelope_a1_oracle_capture.py",
    "prototype/complete_envelope_a1_fresh_replay.py",
    "prototype/complete_envelope_a1_scientific_crosswalk.py",
    "prototype/complete_envelope_a1_differential.py",
    "prototype/schemas/"
    "complete_envelope_a1_differential_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_fresh_process_replay_request_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_fresh_process_replay_receipt_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_durable_archive_result_v1_candidate.schema.json",
    "prototype/schemas/"
    "closed_artifact_collision_quarantine_v1_candidate.schema.json",
)

# This is the complete reviewed union used by the passing scalar N-to-F-to-R
# and A1 symmetry verticals, together with the two differential-only
# complete-envelope bridge profiles.  It is deliberately independent of the
# artifacts supplied by any one transaction: input bytes cannot teach the
# resolver a new schema, role, or target type.  Later matrix or symmetry-family
# support must extend this explicit candidate and pass its own closure controls.
_FIXED_EXACT_JSON_PROFILE_RULES = (
    ("complete-exact-n-presentation@v1", ()),
    (PROPOSAL.FUSION_PRESENTATION_PROFILE, ()),
    (PROPOSAL.BRAIDED_PRESENTATION_PROFILE, ()),
    (RUNTIME.SCHEMA, ()),
    (CHILD.IMPLEMENTATION_SCHEMA, (
        ("validator_component", _COMPONENT_SOURCE_PROFILES),
    )),
    (CHILD.KERNEL_SCHEMA, ()),
    (OBJECT.IMPLEMENTATION_SCHEMA, (
        ("validator_component", _COMPONENT_SOURCE_PROFILES),
    )),
    (OBJECT.KERNEL_SCHEMA, ()),
    (PROPOSAL.ORIGIN_SCHEMA, (
        ("producer_output", (
            PROPOSAL.CATEGORY_OUTPUT_SCHEMA,
            PROPOSAL.A1.PRIMARY_SCHEMA,
        )),
        ("proposed_presentation", (
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        )),
        ("solver_input", (
            "complete-exact-n-presentation@v1",
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            CONTRACT.RECEIPT_SCHEMA,
            "symmetry-construction-ruleset@v1-candidate",
            "symmetry-constructor-parameter@v1-candidate",
        )),
    )),
    (PROPOSAL.CATEGORY_OUTPUT_SCHEMA, ()),
    (CR1_RUNTIME_SCHEMA, (
        ("runtime_base_contract", ("json-document-source@v1",)),
        ("runtime_component_registry", ("json-document-source@v1",)),
        ("validator_component", _COMPONENT_SOURCE_PROFILES),
    )),
    (CHAIN_SCHEMA, (
        ("braided_verification_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
        ("braiding_proposal_bundle", (CONTRACT.BUNDLE_SCHEMA,)),
        ("braiding_proposal_origin", (PROPOSAL.ORIGIN_SCHEMA,)),
        ("braiding_selected_proposal", (
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,)),
        ("fusion_proposal_bundle", (CONTRACT.BUNDLE_SCHEMA,)),
        ("fusion_proposal_origin", (PROPOSAL.ORIGIN_SCHEMA,)),
        ("fusion_selected_proposal", (
            PROPOSAL.FUSION_PRESENTATION_PROFILE,)),
        ("fusion_verification_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
    )),
    (CONTRACT.BUNDLE_SCHEMA, (
        ("proposed_presentation", (
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        )),
        ("solver_request", (CONTRACT.REQUEST_SCHEMA,)),
    )),
    (CONTRACT.REQUEST_SCHEMA, (
        ("coordinate_domain", (
            "complete-exact-n-presentation@v1",
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            "symmetry-constructor-parameter@v1-candidate",
        )),
        ("solver_input", (
            "complete-exact-n-presentation@v1",
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            CONTRACT.RECEIPT_SCHEMA,
            "symmetry-construction-ruleset@v1-candidate",
            "symmetry-constructor-parameter@v1-candidate",
        )),
    )),
    (CONTRACT.RECEIPT_SCHEMA, (
        ("predicate_evidence", (
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
            CHILD.KERNEL_SCHEMA,
            OBJECT.KERNEL_SCHEMA,
            CONTRACT.RECEIPT_SCHEMA,
        )),
        ("runtime_contract", (RUNTIME.SCHEMA,)),
        ("validator_component", _COMPONENT_SOURCE_PROFILES),
        ("verified_subject", (
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        )),
        ("verifier_implementation", (
            CHILD.IMPLEMENTATION_SCHEMA,
            OBJECT.IMPLEMENTATION_SCHEMA,
        )),
    )),
    (SYMMETRY_ROOT_SCHEMA, (
        ("symmetry_proposal_bundle", (CONTRACT.BUNDLE_SCHEMA,)),
        ("symmetry_proposal_origin", (PROPOSAL.ORIGIN_SCHEMA,)),
        ("symmetry_selected_proposal", (
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,)),
        ("symmetry_verification_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
    )),
    (RUNTIME_BOUND_CHAIN_SCHEMA, (
        ("closed_artifact_runtime", (CR1_RUNTIME_SCHEMA,)),
        ("legacy_receipt_root", (CHAIN_SCHEMA,)),
    )),
    (RUNTIME_BOUND_SYMMETRY_SCHEMA, (
        ("closed_artifact_runtime", (CR1_RUNTIME_SCHEMA,)),
        ("legacy_receipt_root", (SYMMETRY_ROOT_SCHEMA,)),
    )),
    (RECEIPT_STATE_SCHEMA, (
        ("receipt_root", (
            RUNTIME_BOUND_CHAIN_SCHEMA,
            RUNTIME_BOUND_SYMMETRY_SCHEMA,
        )),
        ("state_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
    )),
    (RECEIPT_ASSEMBLY_SCHEMA, (
        ("receipt_root", (
            RUNTIME_BOUND_CHAIN_SCHEMA,
            RUNTIME_BOUND_SYMMETRY_SCHEMA,
        )),
        ("receipt_state", (RECEIPT_STATE_SCHEMA,)),
    )),
    (PROPOSAL.A1.PRIMARY_SCHEMA, ()),
    ("symmetry-construction-ruleset@v1-candidate", ()),
    ("symmetry-constructor-parameter@v1-candidate", (
        ("embedded_artifact", (
            "symmetry-construction-ruleset@v1-candidate",)),
    )),
)

# The frozen Runtime v2 contract predates the flat semantic-interface
# artifacts and therefore remains a 30-profile historical object.  A current
# component binding contains an exact reference to the current component
# registry; that registry in turn references the current subject and identity
# registries.  The current compiler closes those three typed references
# explicitly instead of treating them as opaque source bytes or silently
# dropping their dependency occurrences.
_CURRENT_EXACT_JSON_PROFILE_RULES = tuple(
    (
        schema_name,
        rules + ((
            "runtime_component_registry_snapshot",
            (CURRENT_COMPONENTS.SCHEMA,),
        ),) if schema_name == CR1_RUNTIME_SCHEMA else rules,
    )
    for schema_name, rules in _FIXED_EXACT_JSON_PROFILE_RULES
) + (
    (CURRENT_IDENTITIES.ROOT.SCHEMA, ()),
    (CURRENT_SUBJECTS.SCHEMA, (
        ("identity_domain_registry", (CURRENT_IDENTITIES.ROOT.SCHEMA,)),
    )),
    (CURRENT_COMPONENTS.SCHEMA, (
        ("identity_domain_registry", (CURRENT_IDENTITIES.ROOT.SCHEMA,)),
        ("subject_artifact_registry", (CURRENT_SUBJECTS.SCHEMA,)),
    )),
)
_CURRENT_EXACT_JSON_LINE_SCHEMAS = {
    CURRENT_IDENTITIES.ROOT.SCHEMA,
    CURRENT_SUBJECTS.SCHEMA,
    CURRENT_COMPONENTS.SCHEMA,
}

_FIXED_OPAQUE_PROFILE_MEDIA = (
    ("implementation-source@v1", "text/plain"),
    ("json-document-source@v1", "application/json"),
    ("json-schema-source@v1", "application/json"),
    ("julia-source@v1", "text/plain"),
    ("python-source@v1", "text/plain"),
)

FIXED_SCALAR_A1_PROFILE_SCHEMAS = tuple(sorted(
    [row[0] for row in _FIXED_EXACT_JSON_PROFILE_RULES] +
    [row[0] for row in _FIXED_OPAQUE_PROFILE_MEDIA] +
    list(ENVELOPE_BRIDGE.PROFILE_SCHEMAS)))
FIXED_SCALAR_A1_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "2c82ab2b55a7d0b10eddfe43ee8172cec0694d31fbde0fce116a9e607d75e262")
CURRENT_SCALAR_A1_PROFILE_SCHEMAS = tuple(sorted(
    [row[0] for row in _CURRENT_EXACT_JSON_PROFILE_RULES] +
    [row[0] for row in _FIXED_OPAQUE_PROFILE_MEDIA] +
    list(ENVELOPE_BRIDGE.PROFILE_SCHEMAS)))
# Unlike the frozen 30-profile identifier, this is a current candidate and is
# reminted whenever its explicit typed profile universe changes.
CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "49bfafccc3cd0bf52db73af06d8fe2c696e4e244c2671adeb9f11f15b4e71dea")

_CATEGORY_REQUEST_PROFILES = {
    "fusion": {
        "query_kind": "find_one_presentation",
        "target_profile": "fusion-category-validity@v1",
        "presentation_profile": PROPOSAL.FUSION_PRESENTATION_PROFILE,
        "solver_route_profile": (
            "scalar-pentagon-normal-return-batch@v1"),
        "equivalence_profile": "no-equivalence-claim@v1",
    },
    "braiding": {
        "query_kind": "complete_partial_presentation",
        "target_profile": "braided-fusion-category-validity@v1",
        "presentation_profile": PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        "solver_route_profile": (
            "scalar-hexagon-normal-return-batch@v1"),
        "equivalence_profile": "no-equivalence-claim@v1",
    },
}

_SYMMETRY_REQUEST_PROFILE = {
    "query_kind": "complete_partial_presentation",
    "target_profile": "braided-fusion-category-validity@v1",
    "presentation_profile": PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
    "solver_route_profile": "a1-wzw-q6j-fr-constructor@v1",
    "equivalence_profile": "no-equivalence-claim@v1",
}


class CR1AdapterRejected(ValueError):
    """Existing artifacts do not form the claimed exact receipt chain."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _is_reference(value):
    return (
        isinstance(value, dict) and
        set(value) == _REFERENCE_FIELDS and
        value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA)


def _path_occurrence(path):
    tokens = []
    for value in path:
        if isinstance(value, int):
            tokens.append("i" + str(value))
        else:
            tokens.append("s" + value.encode("utf-8").hex())
    return "p:" + ".".join(tokens)


def _reference_role(path):
    for value in reversed(path):
        if isinstance(value, str):
            if value == "artifact" and "components" in path:
                return "validator_component"
            return _FIELD_ROLES.get(value, "embedded_artifact")
    return "embedded_artifact"


def _reference_occurrences(value, path=()):
    if _is_reference(value):
        CONTRACT._validate_artifact_reference(value)
        return [CLOSURE.DependencyOccurrence(
            role=_reference_role(path),
            occurrence=_path_occurrence(path),
            reference=_copy_exact(value))]
    result = []
    if isinstance(value, dict):
        for key in sorted(value):
            result.extend(_reference_occurrences(
                value[key], path + (key,)))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            result.extend(_reference_occurrences(
                item, path + (index,)))
    return result


def _reference_map(values):
    result = {}
    for value in values:
        for occurrence in _reference_occurrences(value):
            reference = occurrence.reference
            artifact_id = reference["artifact_id"]
            prior = result.get(artifact_id)
            if prior is not None and prior != reference:
                raise CR1AdapterRejected(
                    "equal artifact address has unequal compact references")
            result[artifact_id] = reference
    return result


def _put_assignment(store, reference, raw):
    CONTRACT._validate_artifact_reference(reference)
    if not isinstance(raw, bytes):
        raise CR1AdapterRejected("receipt-chain artifact is not exact bytes")
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CR1AdapterRejected(
            "receipt-chain artifact bytes differ from their reference")
    prior = store.get(reference["artifact_id"])
    if prior is not None:
        if prior[1] != raw:
            raise CLOSURE.ArtifactIdentityCollision(
                reference["artifact_id"], prior[0], prior[1], reference, raw)
        if prior[0] != reference:
            raise CR1AdapterRejected(
                "equal artifact bytes have unequal typed references")
        return
    store[reference["artifact_id"]] = (_copy_exact(reference), raw)


def _validate_json_reference_profile(reference, artifact_schema, label):
    CONTRACT._validate_artifact_reference(reference)
    if (reference["artifact_schema"] != artifact_schema or
            reference["media_type"] != "application/json"):
        raise CR1AdapterRejected(label + " changed its typed artifact profile")


def _collect_batch(batch):
    if not isinstance(batch, PROPOSAL.ResolvedProposalBatch):
        raise CR1AdapterRejected(
            "CR-1 proposal archive requires a resolved proposal batch")
    request = batch.request
    bundle = batch.bundle
    CONTRACT.validate_solver_proposal_bundle(bundle, request)
    request_raw = batch.artifact_bytes(request["request_id"])
    bundle_raw = batch.artifact_bytes(bundle["bundle_id"])
    request_reference = CONTRACT.document_reference(request)
    bundle_reference = CONTRACT.artifact_reference(
        bundle["bundle_id"], CONTRACT.BUNDLE_SCHEMA, bundle_raw)

    origin_ids = sorted({
        origin_id
        for proposal in bundle["body"]["proposals"]
        for origin_id in proposal["origin_ids"]})
    origins = []
    origin_references = []
    for origin_id in origin_ids:
        raw = batch.artifact_bytes(origin_id)
        try:
            origin = CLOSURE.parse_canonical_exact_json(raw)
        except (TypeError, ValueError) as exc:
            raise CR1AdapterRejected(
                "proposal origin is not canonical exact JSON") from exc
        if (origin.get("schema") != PROPOSAL.ORIGIN_SCHEMA or
                origin.get("origin_id") != origin_id):
            raise CR1AdapterRejected("proposal origin identity changed")
        origins.append(origin)
        origin_references.append(CONTRACT.artifact_reference(
            origin_id, PROPOSAL.ORIGIN_SCHEMA, raw))

    references = _reference_map([request, bundle, *origins])
    for reference in [request_reference, bundle_reference, *origin_references]:
        artifact_id = reference["artifact_id"]
        prior = references.get(artifact_id)
        if prior is not None and prior != reference:
            raise CR1AdapterRejected(
                "proposal batch root reference changed")
        references[artifact_id] = reference

    assignments = {}
    for artifact_id in batch.artifact_ids:
        reference = references.get(artifact_id)
        if reference is None:
            raise CR1AdapterRejected(
                "proposal batch contains an unreferenced artifact")
        _put_assignment(assignments, reference, batch.artifact_bytes(artifact_id))
    if set(references) != set(assignments):
        raise CR1AdapterRejected(
            "proposal batch reference and exact-byte closures differ")
    return {
        "request": request,
        "request_reference": request_reference,
        "bundle": bundle,
        "bundle_reference": bundle_reference,
        "origins": origins,
        "origin_references": sorted(
            origin_references, key=lambda row: row["artifact_id"]),
        "assignments": assignments,
    }


def _collect_executions(fusion_execution, braided_execution):
    if not isinstance(fusion_execution, OBJECT.ClosedObjectExecution):
        raise CR1AdapterRejected(
            "CR-1 chain requires a primary fusion execution")
    if not isinstance(braided_execution, CHILD.BraidedChildExecution):
        raise CR1AdapterRejected(
            "CR-1 chain requires a dependent braided execution")
    fusion_receipt = fusion_execution.receipt
    braided_receipt = braided_execution.receipt
    CONTRACT.validate_verification_receipt(fusion_receipt)
    CONTRACT.validate_verification_receipt(braided_receipt)
    fusion_receipt_raw = fusion_execution.artifact_bytes(
        fusion_receipt["receipt_id"])
    braided_receipt_raw = braided_execution.artifact_bytes(
        braided_receipt["receipt_id"])
    fusion_reference = CONTRACT.document_reference(fusion_receipt)
    braided_reference = CONTRACT.document_reference(braided_receipt)
    references = _reference_map([fusion_receipt, braided_receipt])
    references[fusion_reference["artifact_id"]] = fusion_reference
    references[braided_reference["artifact_id"]] = braided_reference

    assignments = {}
    for artifact_id in braided_execution.artifact_ids:
        reference = references.get(artifact_id)
        if reference is None:
            raise CR1AdapterRejected(
                "braided execution contains an unreferenced artifact")
        _put_assignment(
            assignments, reference,
            braided_execution.artifact_bytes(artifact_id))
    if set(references) != set(assignments):
        raise CR1AdapterRejected(
            "receipt reference and exact-byte closures differ")
    for artifact_id in fusion_execution.artifact_ids:
        if artifact_id not in assignments:
            raise CR1AdapterRejected(
                "braided child omitted a fusion-parent artifact")
        if (fusion_execution.artifact_bytes(artifact_id) !=
                assignments[artifact_id][1]):
            raise CR1AdapterRejected(
                "braided child changed a fusion-parent artifact")
    return {
        "fusion_receipt": fusion_receipt,
        "fusion_receipt_raw": fusion_receipt_raw,
        "fusion_reference": fusion_reference,
        "braided_receipt": braided_receipt,
        "braided_receipt_raw": braided_receipt_raw,
        "braided_reference": braided_reference,
        "assignments": assignments,
    }


def _collect_single_execution(execution):
    if not isinstance(execution, OBJECT.ClosedObjectExecution):
        raise CR1AdapterRejected(
            "CR-1 symmetry closure requires one closed-object execution")
    receipt = execution.receipt
    CONTRACT.validate_verification_receipt(receipt)
    receipt_raw = execution.artifact_bytes(receipt["receipt_id"])
    receipt_reference = CONTRACT.document_reference(receipt)
    references = _reference_map([receipt])
    references[receipt_reference["artifact_id"]] = receipt_reference
    assignments = {}
    for artifact_id in execution.artifact_ids:
        reference = references.get(artifact_id)
        if reference is None:
            raise CR1AdapterRejected(
                "closed-object execution contains an unreferenced artifact")
        _put_assignment(
            assignments, reference, execution.artifact_bytes(artifact_id))
    if set(references) != set(assignments):
        raise CR1AdapterRejected(
            "closed-object receipt and exact-byte closures differ")
    return {
        "receipt": receipt,
        "receipt_raw": receipt_raw,
        "receipt_reference": receipt_reference,
        "assignments": assignments,
    }


def _validate_origin(document):
    required = {
        "schema", "canonicalizer", "digest_algorithm", "origin_id", "body"}
    required_body = {
        "authority", "lane", "route", "source_mode", "input_artifacts",
        "producer_artifacts", "raw_origin_id", "solver_index",
        "proposal_artifact", "scientific_verdict", "coverage_authority",
        "equivalence_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if (not isinstance(document, dict) or set(document) != required or
            document.get("schema") != PROPOSAL.ORIGIN_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != required_body):
        raise CR1AdapterRejected("proposal origin contract changed")
    body = document["body"]
    if (body["authority"] !=
            "untrusted_proposal_origin_no_verdict_no_identity_no_writer" or
            body["lane"] not in {
                "category_coordinates", "symmetry_coordinates"} or
            not isinstance(body["route"], str) or not body["route"] or
            body["source_mode"] not in CONTRACT.SOURCE_MODES or
            not isinstance(body["raw_origin_id"], str) or
            not body["raw_origin_id"] or
            isinstance(body["solver_index"], bool) or
            not isinstance(body["solver_index"], int) or
            body["solver_index"] <= 0 or
            body["scientific_verdict"] != "NONE" or
            any(body[field] is not False for field in (
                "coverage_authority", "equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CR1AdapterRejected("proposal origin crossed its exact contract")
    for field in ("input_artifacts", "producer_artifacts"):
        references = body[field]
        if not isinstance(references, list) or not references:
            raise CR1AdapterRejected(
                "proposal origin has no exact " + field.replace("_", " "))
        artifact_ids = []
        for reference in references:
            CONTRACT._validate_artifact_reference(reference)
            artifact_ids.append(reference["artifact_id"])
        if len(artifact_ids) != len(set(artifact_ids)):
            raise CR1AdapterRejected(
                "proposal origin repeats an artifact in " + field)
    if body["producer_artifacts"] != sorted(
            body["producer_artifacts"],
            key=lambda row: row["artifact_id"]):
        raise CR1AdapterRejected(
            "proposal origin producer artifacts are not canonical")
    CONTRACT._validate_artifact_reference(body["proposal_artifact"])
    expected = "proposal-origin-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-proposal-origin@v1", body]))
    if document["origin_id"] != expected:
        raise CR1AdapterRejected(
            "proposal origin identity does not bind its body")
    return document


def _validate_implementation(document, schema_name):
    if schema_name == OBJECT.IMPLEMENTATION_SCHEMA:
        tag = "autotqft-closed-object-implementation@v1"
        prefix = "closed-object-implementation-sha256-"
        component_tag = "autotqft-closed-object-component@v1"
        component_prefix = "closed-object-component-sha256-"
        expected_authority = OBJECT.IMPLEMENTATION_AUTHORITY
        expected_profile = (
            "exact-spec-v3-scalar-or-multiplicity-closed-object@v1")
        expected_components = tuple(OBJECT._COMPONENT_FILES)
        required_body = {
            "authority", "implementation_profile", "components",
            "unknown_coordinates_selected", "solver_invoked",
            "solution_family_exhaustion_authority",
            "equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority",
        }
        required_true = ()
        required_false = (
            "unknown_coordinates_selected", "solver_invoked",
            "solution_family_exhaustion_authority",
            "equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority",
        )
    elif schema_name == CHILD.IMPLEMENTATION_SCHEMA:
        tag = "autotqft-braided-child-implementation@v1"
        prefix = "braided-child-implementation-sha256-"
        component_tag = "autotqft-braided-child-component@v1"
        component_prefix = "braided-child-component-sha256-"
        expected_authority = CHILD.IMPLEMENTATION_AUTHORITY
        expected_profile = (
            "exact-parent-bound-scalar-or-matrix-braided-child@v1")
        expected_components = tuple(CHILD._COMPONENT_FILES)
        required_body = {
            "authority", "implementation_profile", "components",
            "positive_fusion_parent_receipt_consumed",
            "fusion_validity_recomputed", "unknown_coordinates_selected",
            "solver_invoked", "solution_family_exhaustion_authority",
            "equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority",
        }
        required_true = ("positive_fusion_parent_receipt_consumed",)
        required_false = (
            "fusion_validity_recomputed", "unknown_coordinates_selected",
            "solver_invoked", "solution_family_exhaustion_authority",
            "equivalence_authority", "global_quotient_authority",
            "category_identity_authority", "admission_authority",
            "writer_authority", "product_authority",
        )
    else:
        raise CR1AdapterRejected("unknown verifier implementation profile")
    if (not isinstance(document, dict) or
            document.get("schema") != schema_name or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != required_body):
        raise CR1AdapterRejected("verifier implementation contract changed")
    body = document["body"]
    if (body["authority"] != expected_authority or
            body["implementation_profile"] != expected_profile or
            any(body[field] is not True for field in required_true) or
            any(body[field] is not False for field in required_false) or
            not isinstance(body["components"], list)):
        raise CR1AdapterRejected(
            "verifier implementation crossed its exact authority")
    rows = body["components"]
    logical_names = []
    artifact_ids = []
    for row in rows:
        if (not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"]):
            raise CR1AdapterRejected(
                "verifier implementation component changed shape")
        logical_name = row["logical_name"]
        reference = row["artifact"]
        CONTRACT._validate_artifact_reference(reference)
        suffix = logical_name.rsplit(".", 1)[-1]
        expected_schema = (
            "julia-source@v1" if suffix == "jl" else
            "json-schema-source@v1" if (
                suffix == "json" and (
                    "/schemas/" in logical_name or
                    logical_name.endswith(".schema.json"))) else
            "json-document-source@v1" if suffix == "json" else
            "python-source@v1" if suffix == "py" else
            "implementation-source@v1")
        expected_media = (
            "application/json" if suffix == "json" else "text/plain")
        expected_component_id = component_prefix + _sha256(
            CI.canonical_bytes([
                component_tag, logical_name, reference["sha256"]]))
        if (reference["artifact_schema"] != expected_schema or
                reference["media_type"] != expected_media or
                reference["artifact_id"] != expected_component_id):
            raise CR1AdapterRejected(
                "verifier implementation component binding changed")
        logical_names.append(logical_name)
        artifact_ids.append(reference["artifact_id"])
    if (tuple(logical_names) != tuple(sorted(expected_components)) or
            len(artifact_ids) != len(set(artifact_ids))):
        raise CR1AdapterRejected(
            "verifier implementation component closure changed")
    expected = prefix + _sha256(CI.canonical_bytes([tag, document["body"]]))
    if document["implementation_id"] != expected:
        raise CR1AdapterRejected(
            "verifier implementation identity changed")


def _validate_category_output_outer(document):
    required = {
        "schema", "authority", "mode", "execution_outcome", "detail",
        "raw_engine_candidates_seen", "complete_presentations",
        "scientific_verdict", "solution_family_exhaustion_authority",
        "empty_locus_authority", "exact_equivalence_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (not isinstance(document, dict) or set(document) != required or
            document.get("schema") != PROPOSAL.CATEGORY_OUTPUT_SCHEMA or
            document.get("authority") != PROPOSAL._OUTPUT_AUTHORITY or
            document.get("mode") not in {"fusion", "braiding"} or
            document.get("execution_outcome") not in PROPOSAL._OUTCOMES or
            not isinstance(document.get("detail"), str) or
            not document["detail"] or
            isinstance(document.get("raw_engine_candidates_seen"), bool) or
            not isinstance(document.get("raw_engine_candidates_seen"), int) or
            document["raw_engine_candidates_seen"] < 0 or
            not isinstance(document.get("complete_presentations"), list) or
            document.get("scientific_verdict") != "NONE" or
            any(document[field] is not False for field in (
                "solution_family_exhaustion_authority",
                "empty_locus_authority", "exact_equivalence_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CR1AdapterRejected(
            "category producer output crossed its outer contract")
    rows = document["complete_presentations"]
    if len(rows) != document["raw_engine_candidates_seen"]:
        raise CR1AdapterRejected(
            "category producer output changed raw/materialized accounting")
    origin_ids = []
    for row in rows:
        if (not isinstance(row, dict) or
                set(row) != {"origin_id", "spec"} or
                not isinstance(row["origin_id"], str) or
                not row["origin_id"]):
            raise CR1AdapterRejected(
                "category producer output has a malformed row")
        db_schema.validate_spec_v3(row["spec"])
        spec = row["spec"]
        if (spec["indexing"] != "scalar@v1" or
                spec["unrecognised"] != [] or
                spec["multiplicity_free"] is not True or
                (document["mode"] == "fusion" and spec["R"] != {})):
            raise CR1AdapterRejected(
                "category producer output left its scalar coordinate scope")
        origin_ids.append(row["origin_id"])
    if len(origin_ids) != len(set(origin_ids)):
        raise CR1AdapterRejected(
            "category producer output repeats a materialization origin")
    if document["execution_outcome"] != "COMPLETED" and rows:
        raise CR1AdapterRejected(
            "noncompleted category output retained positive materializations")
    return document


def _validate_symmetry_ruleset(document):
    if (not isinstance(document, dict) or set(document) != {
            "schema", "ruleset", "data_profile", "formula_contract",
            "scientific_verdict", "verifier_authority",
            "coverage_authority", "writer_authority"} or
            document.get("schema") !=
            "symmetry-construction-ruleset@v1-candidate" or
            document.get("ruleset") != PROPOSAL.A1.RULESET or
            document.get("data_profile") != PROPOSAL.A1.DATA_PROFILE or
            document.get("formula_contract") != PROPOSAL.A1.FORMULA_CONTRACT or
            document.get("scientific_verdict") != "NONE" or
            any(document.get(field) is not False for field in (
                "verifier_authority", "coverage_authority",
                "writer_authority"))):
        raise CR1AdapterRejected(
            "symmetry construction ruleset changed its exact contract")
    return document


def _validate_symmetry_parameter(document):
    if (not isinstance(document, dict) or set(document) != {
            "schema", "ruleset", "coordinates", "coordinate_semantics",
            "requested_output", "scientific_verdict",
            "family_exhaustion_authority", "category_identity_authority",
            "writer_authority"} or
            document.get("schema") !=
            "symmetry-constructor-parameter@v1-candidate" or
            not isinstance(document.get("coordinates"), dict) or
            set(document["coordinates"]) != {"level"} or
            not isinstance(document["coordinates"]["level"], int) or
            isinstance(document["coordinates"]["level"], bool) or
            document["coordinates"]["level"] <= 0 or
            document.get("coordinate_semantics") !=
            "a1-positive-integral-level" or
            document.get("requested_output") !=
            "complete-exact-nfr-presentation@v1" or
            document.get("scientific_verdict") != "NONE" or
            any(document.get(field) is not False for field in (
                "family_exhaustion_authority", "category_identity_authority",
                "writer_authority"))):
        raise CR1AdapterRejected(
            "symmetry constructor parameter changed its exact contract")
    CONTRACT._validate_artifact_reference(document["ruleset"])
    if document["ruleset"]["artifact_schema"] != (
            "symmetry-construction-ruleset@v1-candidate"):
        raise CR1AdapterRejected(
            "symmetry parameter changed its ruleset profile")
    return document


def _validate_chain_root(document):
    required_body = {
        "activation", "authority", "fusion_bundle", "fusion_origins",
        "fusion_proposal", "fusion_receipt", "braiding_bundle",
        "braiding_origins", "braided_proposal", "braided_receipt",
        "category_algebra_recomputed", "scientific_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "chain_id",
                "body"} or
            document.get("schema") != CHAIN_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != required_body):
        raise CR1AdapterRejected("category receipt-chain root changed")
    body = document["body"]
    if (body["activation"] != "proposal-only" or
            body["authority"] != CHAIN_AUTHORITY or
            body["category_algebra_recomputed"] is not False or
            any(body[field] is not False for field in (
                "scientific_authority", "category_identity_authority",
                "admission_authority", "writer_authority",
                "product_authority"))):
        raise CR1AdapterRejected(
            "category receipt-chain root crossed its authority")
    expected_profiles = {
        "fusion_bundle": CONTRACT.BUNDLE_SCHEMA,
        "fusion_proposal": PROPOSAL.FUSION_PRESENTATION_PROFILE,
        "fusion_receipt": CONTRACT.RECEIPT_SCHEMA,
        "braiding_bundle": CONTRACT.BUNDLE_SCHEMA,
        "braided_proposal": PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
        "braided_receipt": CONTRACT.RECEIPT_SCHEMA,
    }
    for field, artifact_schema in expected_profiles.items():
        _validate_json_reference_profile(
            body[field], artifact_schema,
            "category receipt-chain " + field)
    for field in ("fusion_origins", "braiding_origins"):
        values = body[field]
        if (not isinstance(values, list) or not values or
                values != sorted(values, key=lambda row: row["artifact_id"])):
            raise CR1AdapterRejected(
                "category receipt-chain origins are not canonical")
        for reference in values:
            _validate_json_reference_profile(
                reference, PROPOSAL.ORIGIN_SCHEMA,
                "category receipt-chain origin")
    expected = _CHAIN_PREFIX + _sha256(CI.canonical_bytes([
        _CHAIN_TAG, body]))
    if document["chain_id"] != expected:
        raise CR1AdapterRejected(
            "category receipt-chain identity does not bind its body")
    return document


def _validate_symmetry_root(document):
    required_body = {
        "activation", "authority", "symmetry_bundle", "symmetry_origins",
        "symmetry_proposal", "symmetry_receipt",
        "category_algebra_recomputed", "scientific_authority",
        "category_identity_authority", "admission_authority",
        "writer_authority", "product_authority",
    }
    if (not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "root_id",
                "body"} or
            document.get("schema") != SYMMETRY_ROOT_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != required_body):
        raise CR1AdapterRejected("symmetry receipt root changed")
    body = document["body"]
    if (body["activation"] != "proposal-only" or
            body["authority"] != SYMMETRY_ROOT_AUTHORITY or
            body["category_algebra_recomputed"] is not False or
            any(body[field] is not False for field in (
                "scientific_authority", "category_identity_authority",
                "admission_authority", "writer_authority",
                "product_authority"))):
        raise CR1AdapterRejected("symmetry receipt root crossed its authority")
    for field, artifact_schema in {
            "symmetry_bundle": CONTRACT.BUNDLE_SCHEMA,
            "symmetry_proposal": PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
            "symmetry_receipt": CONTRACT.RECEIPT_SCHEMA,
            }.items():
        _validate_json_reference_profile(
            body[field], artifact_schema,
            "symmetry receipt-root " + field)
    origins = body["symmetry_origins"]
    if (not isinstance(origins, list) or not origins or
            origins != sorted(origins, key=lambda row: row["artifact_id"])):
        raise CR1AdapterRejected("symmetry origins are not canonical")
    for reference in origins:
        _validate_json_reference_profile(
            reference, PROPOSAL.ORIGIN_SCHEMA,
            "symmetry receipt-root origin")
    expected = _SYMMETRY_PREFIX + _sha256(CI.canonical_bytes([
        _SYMMETRY_TAG, body]))
    if document["root_id"] != expected:
        raise CR1AdapterRejected(
            "symmetry receipt-root identity does not bind its body")
    return document


def _runtime_component_id(logical_name, sha256):
    return _RUNTIME_COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        _RUNTIME_COMPONENT_TAG, logical_name, sha256]))


def _validate_cr1_runtime_contract(document):
    required_body = {
        "activation", "authority", "base_runtime_contract",
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "exact_source_bytes_required", "caller_selected_callbacks",
        "scientific_authority", "admission_authority", "writer_authority",
        "product_authority",
    }
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "runtime_id",
                "body"} or
            document.get("schema") != CR1_RUNTIME_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != required_body):
        raise CR1AdapterRejected("CR-1 RuntimeContract changed shape")
    body = document["body"]
    if (
            body["activation"] != "release-candidate" or
            body["authority"] != CR1_RUNTIME_AUTHORITY or
            body["exact_source_bytes_required"] is not True or
            body["caller_selected_callbacks"] is not False or
            any(body[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CR1AdapterRejected("CR-1 RuntimeContract crossed its authority")

    _validate_json_reference_profile(
        body["base_runtime_contract"], "json-document-source@v1",
        "CR-1 base RuntimeContract")
    _validate_json_reference_profile(
        body["effective_component_registry"], "json-document-source@v1",
        "CR-1 effective component registry")
    binding = body["profile_component_binding"]
    if not isinstance(binding, dict):
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract component binding is not an identity")
    binding_domain = binding.get("domain")
    payload = binding.get("payload")
    if binding_domain == (
            "autotqft.validator-component@atlas-effective-candidate-v14"):
        CI.validate_identity(
            binding, expected_domain=binding_domain,
            expected_namespace="VC")
        required_payload = {
            "schema", "effective_registry", "source_registry", "role",
            "scope", "implementation_id", "component",
            "released_authority", "product_authority",
        }
        if (
                not isinstance(payload, dict) or
                set(payload) != required_payload or
                payload["schema"] !=
                    "atlas-effective-validator-component-body@v2" or
                payload["role"] != CR1_PROFILE_COMPONENT_ROLE or
                payload["scope"] != CR1_PROFILE_COMPONENT_SCOPE or
                payload["released_authority"] is not False or
                payload["product_authority"] is not False):
            raise CR1AdapterRejected(
                "historical CR-1 component binding changed")
        effective = payload["effective_registry"]
        if (
                not isinstance(effective, dict) or set(effective) != {
                    "schema", "registry_version", "semantic_sha256"} or
                effective["schema"] !=
                    "atlas-validator-component-effective-contract@v14-"
                    "candidate" or
                effective["registry_version"] !=
                    "autotqft-atlas-validator-components@effective-"
                    "candidate-14-v1"):
            raise CR1AdapterRejected(
                "historical CR-1 effective component binding changed")
        selection_files = _RUNTIME_SELECTION_FILES
        base_runtime_path = (
            "prototype/atlas_runtime_contract_v1_candidate.json")
        component_registry_path = (
            "prototype/atlas_validator_component_effective_v14_"
            "candidate.json")
        profile_registry_id = FIXED_SCALAR_A1_PROFILE_REGISTRY_ID
        compiler_name = "compile_scalar_a1_profile_registry_candidate"
        current_registry = None
    elif binding_domain == (
            "autotqft.validator-component@atlas-current-candidate-v1"):
        CI.validate_identity(
            binding, expected_domain=binding_domain,
            expected_namespace="VC")
        required_payload = {
            "schema", "current_registry", "source_registry", "role",
            "scope", "implementation_id", "component",
            "callbacks_activated", "released_authority",
            "product_authority",
        }
        if (
                not isinstance(payload, dict) or
                set(payload) != required_payload or
                payload["schema"] !=
                    "atlas-current-validator-component-binding-body@v1" or
                payload["role"] != CR1_PROFILE_COMPONENT_ROLE or
                payload["scope"] != CR1_PROFILE_COMPONENT_SCOPE or
                payload["callbacks_activated"] is not False or
                payload["released_authority"] is not False or
                payload["product_authority"] is not False):
            raise CR1AdapterRejected(
                "flat-current CR-1 component binding changed")
        current_registry = payload["current_registry"]
        CONTRACT._validate_artifact_reference(current_registry)
        if (
                current_registry["artifact_schema"] !=
                    "atlas-validator-component-current-registry@v1-"
                    "candidate" or
                current_registry["media_type"] != "application/json" or
                current_registry["artifact_id"] !=
                    "atlas-validator-component-current-sha256-" +
                    current_registry["sha256"]):
            raise CR1AdapterRejected(
                "flat-current CR-1 registry reference changed")
        selection_files = _CURRENT_RUNTIME_SELECTION_FILES
        base_runtime_path = (
            "prototype/atlas_runtime_contract_current_candidate.json")
        component_registry_path = (
            "prototype/atlas_validator_component_current_candidate.json")
        profile_registry_id = CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID
        compiler_name = (
            "compile_scalar_a1_profile_registry_current_candidate")
    else:
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract selected an unsupported component surface")

    if body["profile_registry"] != {
            "schema": CLOSURE.PROFILE_REGISTRY_SCHEMA,
            "registry_id": profile_registry_id,
            }:
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract changed its selected profile registry")

    source = payload["source_registry"]
    component = payload["component"]
    if (
            not isinstance(source, dict) or set(source) != {
                "schema", "registry_version", "semantic_sha256"} or
            source["schema"] !=
                "atlas-validator-component-successor-registry@v14-"
                "candidate" or
            source["registry_version"] !=
                "autotqft-atlas-validator-components@candidate-14-cr1-"
                "scalar-a1" or
            not isinstance(component, dict) or
            component.get("role") != CR1_PROFILE_COMPONENT_ROLE or
            component.get("entrypoint") != {
                "module": "solver_verifier_cr1_adapter",
                "callable": compiler_name,
            } or
            component.get("supported_scopes") != [
                CR1_PROFILE_COMPONENT_SCOPE] or
            component.get("unsupported_scope_semantics") != "fail_closed" or
            not isinstance(component.get("dependency_paths"), list) or
            not component["dependency_paths"]):
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract component selection changed")

    rows = body["components"]
    if not isinstance(rows, list) or not rows:
        raise CR1AdapterRejected("CR-1 RuntimeContract has no source closure")
    logical_names = []
    references = {}
    for row in rows:
        if (
                not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} or
                not isinstance(row["logical_name"], str) or
                not row["logical_name"]):
            raise CR1AdapterRejected(
                "CR-1 RuntimeContract source row changed shape")
        logical_name = row["logical_name"]
        reference = row["artifact"]
        CONTRACT._validate_artifact_reference(reference)
        suffix = logical_name.rsplit(".", 1)[-1]
        expected_schema = (
            "julia-source@v1" if suffix == "jl" else
            "json-schema-source@v1" if (
                suffix == "json" and (
                    "/schemas/" in logical_name or
                    logical_name.endswith(".schema.json"))) else
            "json-document-source@v1" if suffix == "json" else
            "python-source@v1" if suffix == "py" else
            "implementation-source@v1")
        expected_media = (
            "application/json" if suffix == "json" else "text/plain")
        if (
                reference["artifact_schema"] != expected_schema or
                reference["media_type"] != expected_media or
                reference["artifact_id"] != _runtime_component_id(
                    logical_name, reference["sha256"])):
            raise CR1AdapterRejected(
                "CR-1 RuntimeContract source binding changed")
        logical_names.append(logical_name)
        references[logical_name] = reference
    expected_names = sorted(set(
        component["dependency_paths"] + list(selection_files)))
    if (
            logical_names != expected_names or
            len(logical_names) != len(set(logical_names))):
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract source closure is incomplete")
    dependency_rows = [
        {"path": name, "sha256": references[name]["sha256"]}
        for name in sorted(component["dependency_paths"])]
    if component.get("dependency_sha256") != _sha256(
            CI.canonical_bytes(dependency_rows)):
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract source bytes differ from component binding")
    if (
            body["base_runtime_contract"] != references[
                base_runtime_path] or
            body["effective_component_registry"] != references[
                component_registry_path]):
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract registry roots differ from source closure")
    if current_registry is not None and (
            current_registry["sha256"] !=
                body["effective_component_registry"]["sha256"] or
            current_registry["byte_count"] !=
                body["effective_component_registry"]["byte_count"]):
        raise CR1AdapterRejected(
            "flat-current CR-1 binding and registry bytes disagree")

    expected_id = _CR1_RUNTIME_PREFIX + _sha256(CI.canonical_bytes([
        _CR1_RUNTIME_TAG, body]))
    if document["runtime_id"] != expected_id:
        raise CR1AdapterRejected(
            "CR-1 RuntimeContract identity does not bind its body")
    return document


def _validate_runtime_bound_root(document, *, symmetry):
    schema_name = (
        RUNTIME_BOUND_SYMMETRY_SCHEMA if symmetry else
        RUNTIME_BOUND_CHAIN_SCHEMA)
    prefix = (
        _RUNTIME_BOUND_SYMMETRY_PREFIX if symmetry else
        _RUNTIME_BOUND_CHAIN_PREFIX)
    tag = (
        _RUNTIME_BOUND_SYMMETRY_TAG if symmetry else
        _RUNTIME_BOUND_CHAIN_TAG)
    expected_legacy_schema = SYMMETRY_ROOT_SCHEMA if symmetry else CHAIN_SCHEMA
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "root_id",
                "body"} or
            document.get("schema") != schema_name or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != {
                "activation", "authority", "legacy_root",
                "closure_runtime_contract", "category_algebra_recomputed",
                "scientific_authority", "category_identity_authority",
                "admission_authority", "writer_authority",
                "product_authority"}):
        raise CR1AdapterRejected("runtime-bound CR-1 root changed shape")
    body = document["body"]
    if (
            body["activation"] != "proposal-only" or
            body["authority"] != RUNTIME_BOUND_ROOT_AUTHORITY or
            body["category_algebra_recomputed"] is not False or
            any(body[field] is not False for field in (
                "scientific_authority", "category_identity_authority",
                "admission_authority", "writer_authority",
                "product_authority"))):
        raise CR1AdapterRejected(
            "runtime-bound CR-1 root crossed its authority")
    _validate_json_reference_profile(
        body["legacy_root"], expected_legacy_schema,
        "runtime-bound legacy root")
    _validate_json_reference_profile(
        body["closure_runtime_contract"], CR1_RUNTIME_SCHEMA,
        "runtime-bound CR-1 RuntimeContract")
    expected = prefix + _sha256(CI.canonical_bytes([tag, body]))
    if document["root_id"] != expected:
        raise CR1AdapterRejected(
            "runtime-bound CR-1 root identity does not bind its body")
    return document


def _validate_receipt_state(document):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm", "state_id",
                "body"} or
            document.get("schema") != RECEIPT_STATE_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != {
                "activation", "authority", "receipt_root", "receipts",
                "dependency_edges", "conflicts",
                "category_algebra_recomputed", "event_semantics_complete",
                "current_view_authority", "scientific_authority",
                "admission_authority", "writer_authority",
                "product_authority"}):
        raise CR1AdapterRejected("compact receipt state changed shape")
    body = document["body"]
    if (
            body["activation"] != "proposal-only" or
            body["authority"] !=
            "resolved_receipt_projection_no_algebra_no_current_view" or
            body["category_algebra_recomputed"] is not False or
            body["event_semantics_complete"] is not False or
            body["current_view_authority"] is not False or
            any(body[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority")) or
            body["conflicts"] != []):
        raise CR1AdapterRejected("compact receipt state crossed its authority")
    CONTRACT._validate_artifact_reference(body["receipt_root"])
    if body["receipt_root"]["artifact_schema"] not in {
            RUNTIME_BOUND_CHAIN_SCHEMA, RUNTIME_BOUND_SYMMETRY_SCHEMA} or body[
                "receipt_root"]["media_type"] != "application/json":
        raise CR1AdapterRejected("compact receipt state changed root profile")
    rows = body["receipts"]
    if not isinstance(rows, list) or not rows:
        raise CR1AdapterRejected("compact receipt state has no receipts")
    allowed_roles = {
        "fusion_parent", "braided_child", "symmetry_braided"}
    receipt_ids = []
    for row in rows:
        if (
                not isinstance(row, dict) or set(row) != {
                    "role", "receipt", "outcome", "parent_receipt_ids"} or
                row["role"] not in allowed_roles or
                row["outcome"] != "PROVED" or
                not isinstance(row["parent_receipt_ids"], list) or
                row["parent_receipt_ids"] != sorted(
                    row["parent_receipt_ids"]) or
                len(row["parent_receipt_ids"]) != len(set(
                    row["parent_receipt_ids"]))):
            raise CR1AdapterRejected("compact receipt-state row changed")
        _validate_json_reference_profile(
            row["receipt"], CONTRACT.RECEIPT_SCHEMA,
            "compact receipt-state receipt")
        receipt_ids.append(row["receipt"]["artifact_id"])
    if (
            rows != sorted(rows, key=lambda row: row["receipt"]["artifact_id"]) or
            len(receipt_ids) != len(set(receipt_ids))):
        raise CR1AdapterRejected(
            "compact receipt-state rows are not a canonical exact set")
    edges = body["dependency_edges"]
    if not isinstance(edges, list) or edges != sorted(
            edges, key=lambda row: (
                row["dependent_receipt_id"], row["role"],
                row["dependency_receipt_id"])):
        raise CR1AdapterRejected(
            "compact receipt-state edges are not canonical")
    edge_keys = []
    for edge in edges:
        if (
                not isinstance(edge, dict) or set(edge) != {
                    "dependent_receipt_id", "role",
                    "dependency_receipt_id"} or
                edge["role"] != "proved_parent" or
                edge["dependent_receipt_id"] not in receipt_ids or
                edge["dependency_receipt_id"] not in receipt_ids or
                edge["dependent_receipt_id"] == edge[
                    "dependency_receipt_id"]):
            raise CR1AdapterRejected("compact receipt-state edge changed")
        edge_keys.append((
            edge["dependent_receipt_id"], edge["role"],
            edge["dependency_receipt_id"]))
    if len(edge_keys) != len(set(edge_keys)):
        raise CR1AdapterRejected("compact receipt state repeats an edge")
    expected = _RECEIPT_STATE_PREFIX + _sha256(CI.canonical_bytes([
        _RECEIPT_STATE_TAG, body]))
    if document["state_id"] != expected:
        raise CR1AdapterRejected(
            "compact receipt-state identity does not bind its body")
    return document


def _validate_receipt_assembly(document):
    if (
            not isinstance(document, dict) or
            set(document) != {
                "schema", "canonicalizer", "digest_algorithm",
                "assembly_id", "body"} or
            document.get("schema") != RECEIPT_ASSEMBLY_SCHEMA or
            document.get("canonicalizer") != CONTRACT.CANONICALIZER or
            document.get("digest_algorithm") != CONTRACT.DIGEST_ALGORITHM or
            not isinstance(document.get("body"), dict) or
            set(document["body"]) != {
                "activation", "authority", "receipt_root", "receipt_state",
                "receipt_count", "dependency_edge_count", "conflict_count",
                "conflict_status", "complete_receipt_projection",
                "category_algebra_recomputed", "event_semantics_complete",
                "current_view_authority", "single_guarded_writer_invoked",
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"}):
        raise CR1AdapterRejected("compact receipt assembly changed shape")
    body = document["body"]
    if (
            body["activation"] != "proposal-only" or
            body["authority"] !=
            "resolved_receipt_assembly_no_algebra_no_writer" or
            isinstance(body["receipt_count"], bool) or
            not isinstance(body["receipt_count"], int) or
            body["receipt_count"] <= 0 or
            isinstance(body["dependency_edge_count"], bool) or
            not isinstance(body["dependency_edge_count"], int) or
            body["dependency_edge_count"] < 0 or
            body["conflict_count"] != 0 or
            body["conflict_status"] != "CONFLICT_FREE" or
            body["complete_receipt_projection"] is not True or
            body["category_algebra_recomputed"] is not False or
            body["event_semantics_complete"] is not False or
            body["current_view_authority"] is not False or
            body["single_guarded_writer_invoked"] is not False or
            any(body[field] is not False for field in (
                "scientific_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise CR1AdapterRejected(
            "compact receipt assembly crossed its authority")
    CONTRACT._validate_artifact_reference(body["receipt_root"])
    if body["receipt_root"]["artifact_schema"] not in {
            RUNTIME_BOUND_CHAIN_SCHEMA, RUNTIME_BOUND_SYMMETRY_SCHEMA} or body[
                "receipt_root"]["media_type"] != "application/json":
        raise CR1AdapterRejected(
            "compact receipt assembly changed root profile")
    _validate_json_reference_profile(
        body["receipt_state"], RECEIPT_STATE_SCHEMA,
        "compact receipt assembly state")
    expected = _RECEIPT_ASSEMBLY_PREFIX + _sha256(CI.canonical_bytes([
        _RECEIPT_ASSEMBLY_TAG, body]))
    if document["assembly_id"] != expected:
        raise CR1AdapterRejected(
            "compact receipt-assembly identity does not bind its body")
    return document


def _validate_exact_json_artifact(schema_name, raw):
    # Flat registry artifacts use the repository's canonical JSON-line byte
    # convention, including one final newline.  Their dedicated loaders bind
    # that convention and exact reviewed digests.  Other CR-1 JSON artifacts
    # retain the closure format's canonical JSON bytes without a newline.
    if schema_name == CURRENT_IDENTITIES.ROOT.SCHEMA:
        return CURRENT_IDENTITIES.loads_current_identity_registry(raw)
    if schema_name == CURRENT_SUBJECTS.SCHEMA:
        return CURRENT_SUBJECTS.loads_current_subject_artifact_registry(raw)
    if schema_name == CURRENT_COMPONENTS.SCHEMA:
        return CURRENT_COMPONENTS.loads_current_validator_component_registry(
            raw)
    document = CLOSURE.parse_canonical_exact_json(raw)
    if schema_name == CONTRACT.REQUEST_SCHEMA:
        CONTRACT.validate_solver_request(document)
    elif schema_name == CONTRACT.BUNDLE_SCHEMA:
        CONTRACT._schema_validate(document, CONTRACT.BUNDLE_SCHEMA)
        CONTRACT._validate_document_id(document, CONTRACT.BUNDLE_SCHEMA)
    elif schema_name == CONTRACT.RECEIPT_SCHEMA:
        CONTRACT.validate_verification_receipt(document)
    elif schema_name in {
            "complete-exact-n-presentation@v1",
            PROPOSAL.FUSION_PRESENTATION_PROFILE,
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE}:
        db_schema.validate_spec_v3(document)
        if (document["indexing"] != "scalar@v1" or
                document["unrecognised"] != [] or
                document["multiplicity_free"] is not True or
                (schema_name == "complete-exact-n-presentation@v1" and
                 (document["F"] != {} or document["R"] != {})) or
                (schema_name == PROPOSAL.FUSION_PRESENTATION_PROFILE and
                 document["R"] != {})):
            raise CR1AdapterRejected(
                "scalar CR-1 presentation changed its coordinate scope")
    elif schema_name == PROPOSAL.ORIGIN_SCHEMA:
        _validate_origin(document)
    elif schema_name == PROPOSAL.CATEGORY_OUTPUT_SCHEMA:
        _validate_category_output_outer(document)
    elif schema_name == PROPOSAL.A1.PRIMARY_SCHEMA:
        PROPOSAL.A1.validate_primary_output(document)
    elif schema_name == "symmetry-construction-ruleset@v1-candidate":
        _validate_symmetry_ruleset(document)
    elif schema_name == "symmetry-constructor-parameter@v1-candidate":
        _validate_symmetry_parameter(document)
    elif schema_name == RUNTIME.SCHEMA:
        RUNTIME.validate_recorded(document)
    elif schema_name == OBJECT.KERNEL_SCHEMA:
        OBJECT.validate_closed_object_kernel(
            document, document.get("categorical_profile"))
    elif schema_name == CHILD.KERNEL_SCHEMA:
        CHILD.validate_braided_child_kernel(document)
    elif schema_name in {
            OBJECT.IMPLEMENTATION_SCHEMA, CHILD.IMPLEMENTATION_SCHEMA}:
        _validate_implementation(document, schema_name)
    elif schema_name == CHAIN_SCHEMA:
        _validate_chain_root(document)
    elif schema_name == SYMMETRY_ROOT_SCHEMA:
        _validate_symmetry_root(document)
    elif schema_name == CR1_RUNTIME_SCHEMA:
        _validate_cr1_runtime_contract(document)
    elif schema_name == RUNTIME_BOUND_CHAIN_SCHEMA:
        _validate_runtime_bound_root(document, symmetry=False)
    elif schema_name == RUNTIME_BOUND_SYMMETRY_SCHEMA:
        _validate_runtime_bound_root(document, symmetry=True)
    elif schema_name == RECEIPT_STATE_SCHEMA:
        _validate_receipt_state(document)
    elif schema_name == RECEIPT_ASSEMBLY_SCHEMA:
        _validate_receipt_assembly(document)
    else:
        raise CR1AdapterRejected(
            "fixed scalar/A1 registry lacks a schema validator")
    return document


def _profile_name(prefix, artifact_schema):
    token = _PROFILE_TOKEN.sub("-", artifact_schema.lower()).strip("-")
    return prefix + token + "@v1"


def _compile_scalar_a1_profile_registry_candidate(
        exact_json_rules, expected_schemas, expected_count,
        expected_registry_id):
    profiles = []
    for schema_name, rules in exact_json_rules:
        def validator(raw, schema_name=schema_name):
            return _validate_exact_json_artifact(schema_name, raw)

        def extractor(document):
            return _reference_occurrences(document)

        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema_name,
            media_type="application/json",
            byte_validation_profile=(
                "autotqft-exact-json-line@v1"
                if schema_name in _CURRENT_EXACT_JSON_LINE_SCHEMAS else
                "autotqft-exact-json@v1"),
            identity_validation_profile=_profile_name(
                "existing-exact-document-identity-", schema_name),
            dependency_extraction_profile=(
                "exact-compact-reference-occurrences@v1"),
            dependency_rules=rules,
            validator=validator,
            dependency_extractor=extractor))

    for schema_name, media_type in _FIXED_OPAQUE_PROFILE_MEDIA:
        def validator(raw):
            if not isinstance(raw, bytes):
                raise CR1AdapterRejected("opaque component is not bytes")
            return raw

        def extractor(_raw):
            return ()

        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema_name,
            media_type=media_type,
            byte_validation_profile="exact-opaque-bytes@v1",
            identity_validation_profile=_profile_name(
                "existing-opaque-artifact-identity-", schema_name),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=validator,
            dependency_extractor=extractor))

    profiles.extend(ENVELOPE_BRIDGE.artifact_profiles())

    if (
            len(expected_schemas) != expected_count or
            len(set(expected_schemas)) != expected_count):
        raise CR1AdapterRejected(
            "scalar/A1 profile universe changed unexpectedly")
    registry = CLOSURE.compile_candidate_profile_registry(profiles)
    if tuple(sorted(
            row["artifact_schema"]
            for row in registry.document["body"]["profiles"])) != (
                expected_schemas):
        raise CR1AdapterRejected(
            "compiled scalar/A1 profile registry changed its exact universe")
    if (
            expected_registry_id is not None and
            registry.document["registry_id"] != expected_registry_id):
        raise CR1AdapterRejected(
            "compiled scalar/A1 profile registry changed its exact identity")
    return registry


def compile_scalar_a1_profile_registry_candidate():
    """Compile the frozen 30-profile historical CR-1 universe."""
    return _compile_scalar_a1_profile_registry_candidate(
        _FIXED_EXACT_JSON_PROFILE_RULES,
        FIXED_SCALAR_A1_PROFILE_SCHEMAS, 30,
        FIXED_SCALAR_A1_PROFILE_REGISTRY_ID)


def compile_scalar_a1_profile_registry_current_candidate():
    """Compile current profiles plus typed flat-interface provenance."""
    return _compile_scalar_a1_profile_registry_candidate(
        _CURRENT_EXACT_JSON_PROFILE_RULES,
        CURRENT_SCALAR_A1_PROFILE_SCHEMAS, 33,
        CURRENT_SCALAR_A1_PROFILE_REGISTRY_ID)


def _resolved_document(resolved, reference):
    if resolved.artifact_reference(reference["artifact_id"]) != reference:
        raise CR1AdapterRejected("resolved artifact reference changed")
    return CLOSURE.parse_canonical_exact_json(
        resolved.artifact_bytes(reference["artifact_id"]))


def _validate_request_profile(request, expected, label):
    body = request["body"]
    for field, value in expected.items():
        if body[field] != value:
            raise CR1AdapterRejected(
                label + " solver request changed its " +
                field.replace("_", " "))
    if body["exact_coordinate_domain"] not in body["input_artifacts"]:
        raise CR1AdapterRejected(
            label + " coordinate domain is absent from its exact inputs")


def _validate_origin_ownership(
        resolved, bundle, request, origin_references, *, lane, route):
    expected_owners = {}
    for proposal in bundle["body"]["proposals"]:
        for origin_id in proposal["origin_ids"]:
            if origin_id in expected_owners:
                raise CR1AdapterRejected(
                    "proposal origin has more than one bundle owner")
            expected_owners[origin_id] = proposal["proposal_artifact"]
    supplied_ids = [
        reference["artifact_id"] for reference in origin_references]
    if (len(supplied_ids) != len(set(supplied_ids)) or
            set(supplied_ids) != set(expected_owners)):
        raise CR1AdapterRejected(
            "proposal bundle and CR-1 origin closure differ")

    origins = []
    for reference in origin_references:
        _validate_json_reference_profile(
            reference, PROPOSAL.ORIGIN_SCHEMA, "proposal origin")
        origin = _resolved_document(resolved, reference)
        _validate_origin(origin)
        body = origin["body"]
        if origin["origin_id"] != reference["artifact_id"]:
            raise CR1AdapterRejected(
                "proposal origin reference changed its exact identity")
        if body["proposal_artifact"] != expected_owners[origin["origin_id"]]:
            raise CR1AdapterRejected(
                "proposal origin was assigned to the wrong exact proposal")
        if (body["lane"] != lane or body["route"] != route or
                body["source_mode"] != request["body"]["source_mode"] or
                body["input_artifacts"] != request["body"]["input_artifacts"]):
            raise CR1AdapterRejected(
                "proposal origin differs from its exact solver request")
        origins.append(origin)
    return origins


def _validate_category_materialization_projection(
        resolved, bundle, request, origins, input_document, mode):
    producer_references = {}
    for origin in origins:
        for reference in origin["body"]["producer_artifacts"]:
            prior = producer_references.get(reference["artifact_id"])
            if prior is not None and prior != reference:
                raise CR1AdapterRejected(
                    "category origins disagree on a producer reference")
            producer_references[reference["artifact_id"]] = reference
    if (len(producer_references) != 1 or
            next(iter(producer_references.values()))["artifact_schema"] !=
            PROPOSAL.CATEGORY_OUTPUT_SCHEMA):
        raise CR1AdapterRejected(
            "category batch requires one exact producer-output artifact")
    output = _resolved_document(
        resolved, next(iter(producer_references.values())))
    PROPOSAL._validate_category_output(output, mode, input_document)

    accounting = bundle["body"]["materialization_accounting"]
    rows = output["complete_presentations"]
    if (bundle["body"]["execution_outcome"] !=
            output["execution_outcome"] or
            accounting["raw_engine_candidates_seen"] !=
            output["raw_engine_candidates_seen"] or
            accounting["complete_presentations_materialized"] != len(rows) or
            accounting["all_raw_candidate_dispositions_accounted"] is not True):
        raise CR1AdapterRejected(
            "producer output and proposal-bundle accounting differ")

    seen_indices = set()
    for origin in origins:
        body = origin["body"]
        if body["producer_artifacts"] != list(producer_references.values()):
            raise CR1AdapterRejected(
                "category origin changed the exact producer-output closure")
        index = body["solver_index"]
        if index > len(rows) or index in seen_indices:
            raise CR1AdapterRejected(
                "category origin does not select one distinct materialization")
        seen_indices.add(index)
        row = rows[index - 1]
        if row["origin_id"] != body["raw_origin_id"]:
            raise CR1AdapterRejected(
                "category origin changed its raw producer identity")
        proposal_reference = body["proposal_artifact"]
        if (resolved.artifact_reference(
                proposal_reference["artifact_id"]) != proposal_reference or
                resolved.artifact_bytes(proposal_reference["artifact_id"]) !=
                CI.canonical_bytes(row["spec"])):
            raise CR1AdapterRejected(
                "category origin does not bind its exact produced presentation")
    if seen_indices != set(range(1, len(rows) + 1)):
        raise CR1AdapterRejected(
            "category producer materializations are not exactly accounted")


def _validate_batch_projection(resolved, bundle_reference, origin_references,
                               selected_proposal, mode):
    bundle = _resolved_document(resolved, bundle_reference)
    request_reference = bundle["body"]["request_reference"]
    request = _resolved_document(resolved, request_reference)
    CONTRACT.validate_solver_proposal_bundle(bundle, request)
    expected = _CATEGORY_REQUEST_PROFILES[mode]
    _validate_request_profile(request, expected, mode)
    for proposal in bundle["body"]["proposals"]:
        _validate_json_reference_profile(
            proposal["proposal_artifact"],
            expected["presentation_profile"],
            mode + " proposal")
    selected = [
        row for row in bundle["body"]["proposals"]
        if row["proposal_artifact"] == selected_proposal]
    if len(selected) != 1:
        raise CR1AdapterRejected(
            "selected receipt subject is not one exact proposal")

    input_reference = request["body"]["exact_coordinate_domain"]
    _validate_json_reference_profile(
        input_reference,
        ("complete-exact-n-presentation@v1" if mode == "fusion" else
         PROPOSAL.FUSION_PRESENTATION_PROFILE),
        mode + " exact coordinate domain")
    input_document = _resolved_document(resolved, input_reference)
    origins = _validate_origin_ownership(
        resolved, bundle, request, origin_references,
        lane="category_coordinates",
        route=expected["solver_route_profile"])
    _validate_category_materialization_projection(
        resolved, bundle, request, origins, input_document, mode)
    return request, bundle


def _validate_resolved_chain(resolved, root_reference):
    root = _resolved_document(resolved, root_reference)
    _validate_chain_root(root)
    body = root["body"]
    fusion_receipt = _resolved_document(resolved, body["fusion_receipt"])
    braided_receipt = _resolved_document(resolved, body["braided_receipt"])
    CONTRACT.validate_verification_receipt(fusion_receipt)
    CONTRACT.validate_verification_receipt(braided_receipt)
    if (fusion_receipt["body"]["subject"] != body["fusion_proposal"] or
            braided_receipt["body"]["subject"] != body["braided_proposal"]):
        raise CR1AdapterRejected(
            "receipt subject differs from the selected proposal")

    fusion_request, _fusion_bundle = _validate_batch_projection(
        resolved, body["fusion_bundle"], body["fusion_origins"],
        body["fusion_proposal"], "fusion")
    braiding_request, _braiding_bundle = _validate_batch_projection(
        resolved, body["braiding_bundle"], body["braiding_origins"],
        body["braided_proposal"], "braiding")
    if fusion_request["body"]["input_artifacts"] != [
            fusion_request["body"]["exact_coordinate_domain"]]:
        raise CR1AdapterRejected(
            "fusion request changed its exact N-only input closure")
    if (braiding_request["body"]["exact_coordinate_domain"] !=
            body["fusion_proposal"] or
            braiding_request["body"]["input_artifacts"] != [
                body["fusion_proposal"], body["fusion_receipt"]]):
        raise CR1AdapterRejected(
            "braiding request changed its exact fusion parent closure")
    if (fusion_request["body"]["source_mode"] !=
            braiding_request["body"]["source_mode"]):
        raise CR1AdapterRejected(
            "N-to-F-to-R receipt chain mixed solver source modes")

    fusion_body = fusion_receipt["body"]
    braided_body = braided_receipt["body"]
    if (fusion_body["verifier_role"] != "primary_exact" or
            fusion_body["verification_scope"] !=
            "one_closed_presentation" or
            fusion_body["proposition_profile"] !=
            "fusion-category-validity@v1" or
            fusion_body["verification_route_profile"] !=
            "exact-scalar-closed-object@v1" or
            fusion_body["runtime_contract"]["artifact_schema"] !=
            RUNTIME.SCHEMA or
            fusion_body["implementation"]["artifact_schema"] !=
            OBJECT.IMPLEMENTATION_SCHEMA or
            fusion_body["parent_receipt_ids"] != [] or
            fusion_body["solver_invoked"] is not False or
            fusion_body["fresh_process"] is not False):
        raise CR1AdapterRejected(
            "fusion receipt changed its exact primary verifier profile")
    if (braided_body["verifier_role"] != "dependent_exact" or
            braided_body["verification_scope"] !=
            "one_closed_presentation" or
            braided_body["proposition_profile"] !=
            "braided-fusion-category-validity@v1" or
            braided_body["verification_route_profile"] !=
            CHILD.VERIFICATION_ROUTE_PROFILE or
            braided_body["runtime_contract"]["artifact_schema"] !=
            RUNTIME.SCHEMA or
            braided_body["implementation"]["artifact_schema"] !=
            CHILD.IMPLEMENTATION_SCHEMA or
            braided_body["parent_receipt_ids"] != [
                fusion_receipt["receipt_id"]] or
            braided_body["solver_invoked"] is not False or
            braided_body["fresh_process"] is not True):
        raise CR1AdapterRejected(
            "braided receipt changed its exact dependent verifier profile")
    if (fusion_body["outcome"] != "PROVED" or
            braided_body["outcome"] != "PROVED"):
        raise CR1AdapterRejected(
            "category receipt-chain root requires two positive receipts")
    fusion_costs = [
        row["cost_class"] for row in fusion_body["predicate_plan"]]
    braided_costs = [
        row["cost_class"] for row in braided_body["predicate_plan"]]
    if (fusion_costs != [
                "C0_contract_bytes", "C4_global_coherence"] or
            braided_costs != [
                "C0_contract_bytes", "C0_contract_bytes",
                "C5_child_profile"]):
        raise CR1AdapterRejected(
            "N-to-F-to-R receipt chain changed its C0/C4/C5 dependency DAG")
    return root, fusion_receipt, braided_receipt


def _validate_resolved_symmetry(resolved, root_reference):
    root = _resolved_document(resolved, root_reference)
    _validate_symmetry_root(root)
    body = root["body"]
    receipt = _resolved_document(resolved, body["symmetry_receipt"])
    CONTRACT.validate_verification_receipt(receipt)
    if receipt["body"]["subject"] != body["symmetry_proposal"]:
        raise CR1AdapterRejected(
            "symmetry receipt subject differs from its selected proposal")

    bundle = _resolved_document(resolved, body["symmetry_bundle"])
    request_reference = bundle["body"]["request_reference"]
    request = _resolved_document(resolved, request_reference)
    CONTRACT.validate_solver_proposal_bundle(bundle, request)
    _validate_request_profile(
        request, _SYMMETRY_REQUEST_PROFILE, "symmetry")
    for proposal_row in bundle["body"]["proposals"]:
        _validate_json_reference_profile(
            proposal_row["proposal_artifact"],
            PROPOSAL.BRAIDED_PRESENTATION_PROFILE,
            "symmetry proposal")
    selected = [
        row for row in bundle["body"]["proposals"]
        if row["proposal_artifact"] == body["symmetry_proposal"]]
    if len(selected) != 1:
        raise CR1AdapterRejected(
            "symmetry receipt subject is not one archived proposal")

    parameter_reference = request["body"]["exact_coordinate_domain"]
    _validate_json_reference_profile(
        parameter_reference,
        "symmetry-constructor-parameter@v1-candidate",
        "symmetry exact coordinate domain")
    parameter = _resolved_document(resolved, parameter_reference)
    _validate_symmetry_parameter(parameter)
    ruleset_reference = parameter["ruleset"]
    _validate_json_reference_profile(
        ruleset_reference,
        "symmetry-construction-ruleset@v1-candidate",
        "symmetry construction ruleset")
    if request["body"]["input_artifacts"] != [
            parameter_reference, ruleset_reference]:
        raise CR1AdapterRejected(
            "symmetry request changed its parameter/ruleset input closure")
    ruleset = _resolved_document(resolved, ruleset_reference)
    _validate_symmetry_ruleset(ruleset)
    level = parameter["coordinates"]["level"]
    proposal = _resolved_document(resolved, body["symmetry_proposal"])
    origins = _validate_origin_ownership(
        resolved, bundle, request, body["symmetry_origins"],
        lane="symmetry_coordinates",
        route=_SYMMETRY_REQUEST_PROFILE["solver_route_profile"])
    if len(origins) != 1:
        raise CR1AdapterRejected(
            "A1 symmetry batch requires one exact materialization origin")
    origin_body = origins[0]["body"]
    if (origin_body["solver_index"] != 1 or
            origin_body["raw_origin_id"] !=
            "a1-wzw-q6j-fr/level-%04d" % level):
        raise CR1AdapterRejected(
            "A1 symmetry origin changed its exact materialization coordinate")
    producer_references = {}
    for producer in origin_body["producer_artifacts"]:
        producer_references[producer["artifact_id"]] = producer
    if (len(producer_references) != 1 or
            next(iter(producer_references.values()))["artifact_schema"] !=
            PROPOSAL.A1.PRIMARY_SCHEMA):
        raise CR1AdapterRejected(
            "symmetry receipt root requires one primary producer output")
    primary = _resolved_document(
        resolved, next(iter(producer_references.values())))
    PROPOSAL.A1.validate_primary_output(primary, expected_level=level)
    if primary["spec"] != proposal:
        raise CR1AdapterRejected(
            "symmetry primary output differs from its proposal bytes")
    accounting = bundle["body"]["materialization_accounting"]
    if (bundle["body"]["execution_outcome"] != "COMPLETED" or
            accounting["raw_engine_candidates_seen"] != 1 or
            accounting["complete_presentations_materialized"] != 1 or
            accounting["distinct_complete_presentations"] != 1 or
            accounting["emitted_distinct_proposals"] != 1 or
            accounting["all_raw_candidate_dispositions_accounted"] is not True):
        raise CR1AdapterRejected(
            "symmetry producer and proposal accounting changed")
    receipt_body = receipt["body"]
    costs = [
        row["cost_class"] for row in receipt_body["predicate_plan"]]
    if (receipt_body["verifier_role"] != "primary_exact" or
            receipt_body["verification_scope"] !=
            "one_closed_presentation" or
            receipt_body["proposition_profile"] !=
            "braided-fusion-category-validity@v1" or
            receipt_body["verification_route_profile"] !=
            "exact-scalar-closed-object@v1" or
            receipt_body["runtime_contract"]["artifact_schema"] !=
            RUNTIME.SCHEMA or
            receipt_body["implementation"]["artifact_schema"] !=
            OBJECT.IMPLEMENTATION_SCHEMA or
            receipt_body["parent_receipt_ids"] != [] or
            receipt_body["outcome"] != "PROVED" or
            costs != [
                "C0_contract_bytes", "C4_global_coherence",
                "C5_child_profile"] or
            receipt_body["solver_invoked"] is not False or
            receipt_body["fresh_process"] is not False):
        raise CR1AdapterRejected(
            "symmetry receipt changed its closed braided proposition")
    return root, receipt


class ClosedCategoryReceiptChain:
    """Process-local resolved closure over unchanged F and R receipts."""

    __slots__ = (
        "_resolved", "_root_reference", "_fusion_receipt_raw",
        "_braided_receipt_raw")

    def __init__(self, resolved, root_reference, fusion_receipt_raw,
                 braided_receipt_raw):
        self._resolved = resolved
        self._root_reference = root_reference
        self._fusion_receipt_raw = fusion_receipt_raw
        self._braided_receipt_raw = braided_receipt_raw

    def __reduce__(self):
        raise TypeError("closed category receipt chains are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("closed category receipt chains are process-local")

    def __copy__(self):
        raise TypeError("closed category receipt chains cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("closed category receipt chains cannot be copied")

    @property
    def manifest(self):
        return self._resolved.manifest

    @property
    def root(self):
        return _resolved_document(self._resolved, self._root_reference)

    @property
    def fusion_receipt_raw(self):
        return self._fusion_receipt_raw

    @property
    def braided_receipt_raw(self):
        return self._braided_receipt_raw

    @property
    def scientific_authority(self):
        return False

    @property
    def independent_evidence(self):
        return False

    @property
    def category_algebra_evaluations_during_closure(self):
        return 0


class ClosedSymmetryReceipt:
    """Process-local CR-1 closure over one unchanged symmetry receipt."""

    __slots__ = ("_resolved", "_root_reference", "_receipt_raw")

    def __init__(self, resolved, root_reference, receipt_raw):
        self._resolved = resolved
        self._root_reference = root_reference
        self._receipt_raw = receipt_raw

    def __reduce__(self):
        raise TypeError("closed symmetry receipts are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("closed symmetry receipts are process-local")

    def __copy__(self):
        raise TypeError("closed symmetry receipts cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("closed symmetry receipts cannot be copied")

    @property
    def manifest(self):
        return self._resolved.manifest

    @property
    def root(self):
        return _resolved_document(self._resolved, self._root_reference)

    @property
    def receipt_raw(self):
        return self._receipt_raw

    @property
    def scientific_authority(self):
        return False

    @property
    def independent_evidence(self):
        return False

    @property
    def category_algebra_evaluations_during_closure(self):
        return 0


def close_scalar_category_receipt_chain(
        fusion_batch, fusion_execution, braiding_batch, braided_execution):
    """Close one scalar N/F/R proposal/receipt chain without recomputation."""
    fusion_archive = _collect_batch(fusion_batch)
    braiding_archive = _collect_batch(braiding_batch)
    executions = _collect_executions(fusion_execution, braided_execution)
    fusion_proposal = executions["fusion_receipt"]["body"]["subject"]
    braided_proposal = executions["braided_receipt"]["body"]["subject"]

    body = {
        "activation": "proposal-only",
        "authority": CHAIN_AUTHORITY,
        "fusion_bundle": fusion_archive["bundle_reference"],
        "fusion_origins": fusion_archive["origin_references"],
        "fusion_proposal": fusion_proposal,
        "fusion_receipt": executions["fusion_reference"],
        "braiding_bundle": braiding_archive["bundle_reference"],
        "braiding_origins": braiding_archive["origin_references"],
        "braided_proposal": braided_proposal,
        "braided_receipt": executions["braided_reference"],
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    root = {
        "schema": CHAIN_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "chain_id": _CHAIN_PREFIX + _sha256(CI.canonical_bytes([
            _CHAIN_TAG, body])),
        "body": body,
    }
    _validate_chain_root(root)
    root_raw = CI.canonical_bytes(root)
    root_reference = CONTRACT.artifact_reference(
        root["chain_id"], CHAIN_SCHEMA, root_raw)

    merged = {}
    for source in (
            fusion_archive["assignments"],
            braiding_archive["assignments"], executions["assignments"]):
        for reference, raw in source.values():
            _put_assignment(merged, reference, raw)
    _put_assignment(merged, root_reference, root_raw)
    assignments = tuple(
        merged[artifact_id] for artifact_id in sorted(merged))
    registry = compile_scalar_a1_profile_registry_candidate()
    resolved, _complete_assignments = CLOSURE.build_and_resolve_closure(
        [root_reference], assignments, registry)
    _root, fusion_receipt, braided_receipt = _validate_resolved_chain(
        resolved, root_reference)
    fusion_receipt_raw = CI.canonical_bytes(fusion_receipt)
    braided_receipt_raw = CI.canonical_bytes(braided_receipt)
    if (fusion_receipt_raw != executions["fusion_receipt_raw"] or
            braided_receipt_raw != executions["braided_receipt_raw"]):
        raise CR1AdapterRejected(
            "CR-1 closure changed an existing mathematical receipt")
    return ClosedCategoryReceiptChain(
        resolved, root_reference, fusion_receipt_raw, braided_receipt_raw)


def close_a1_symmetry_receipt(symmetry_batch, symmetry_execution):
    """Close one existing A1 proposal and receipt without recomputation."""
    archive = _collect_batch(symmetry_batch)
    execution = _collect_single_execution(symmetry_execution)
    proposal = execution["receipt"]["body"]["subject"]
    body = {
        "activation": "proposal-only",
        "authority": SYMMETRY_ROOT_AUTHORITY,
        "symmetry_bundle": archive["bundle_reference"],
        "symmetry_origins": archive["origin_references"],
        "symmetry_proposal": proposal,
        "symmetry_receipt": execution["receipt_reference"],
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    root = {
        "schema": SYMMETRY_ROOT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "root_id": _SYMMETRY_PREFIX + _sha256(CI.canonical_bytes([
            _SYMMETRY_TAG, body])),
        "body": body,
    }
    _validate_symmetry_root(root)
    root_raw = CI.canonical_bytes(root)
    root_reference = CONTRACT.artifact_reference(
        root["root_id"], SYMMETRY_ROOT_SCHEMA, root_raw)
    merged = {}
    for source in (archive["assignments"], execution["assignments"]):
        for reference, raw in source.values():
            _put_assignment(merged, reference, raw)
    _put_assignment(merged, root_reference, root_raw)
    assignments = tuple(
        merged[artifact_id] for artifact_id in sorted(merged))
    registry = compile_scalar_a1_profile_registry_candidate()
    resolved, _complete_assignments = CLOSURE.build_and_resolve_closure(
        [root_reference], assignments, registry)
    _root, receipt = _validate_resolved_symmetry(resolved, root_reference)
    receipt_raw = CI.canonical_bytes(receipt)
    if receipt_raw != execution["receipt_raw"]:
        raise CR1AdapterRejected(
            "CR-1 symmetry closure changed the mathematical receipt")
    return ClosedSymmetryReceipt(resolved, root_reference, receipt_raw)
