"""Fixed compact artifact profiles for the receipt-backed successor lane.

The immutable CR-1 scalar/A1 registry remains the exact 30-profile base.  This
module adds a reviewed overlay for receipt adapters, compact semantic subjects,
receipt-backed C7 results, support-v3, claim-v2, and RuntimeContract-v3.  It
does not solve category equations, establish independent assurance, admit a
record, or write scientific state.

The existing complete-envelope bridge is accepted only as the explicitly
named Atlas N/context compatibility input.  It is not relabelled as a native
successor representation.
"""

import hashlib
import json
import os
import re
from functools import lru_cache

import jsonschema

import atlas_fr_receipt_backed_subject as C7
import canonical_identity as CI
import complete_envelope_cr1_bridge as ENVELOPE_BRIDGE
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1


ADAPTER_SCHEMA = C7.ADAPTER_DOCUMENT_SCHEMA
BASED_RING_IDENTITY_SCHEMA = (
    "atlas-based-ring-semantic-identity@v1-candidate")
SEMANTIC_SUBJECT_SCHEMA = (
    "atlas-compact-category-semantic-subject@v1-candidate")
C7_RESULT_SCHEMA = (
    "scientific-receipt-backed-context-subject-result@v2-candidate")
SUPPORT_SCHEMA = "scientific-receipt-backed-support-record@v3-candidate"
CLAIM_SCHEMA = "scientific-receipt-backed-claim-record@v2-candidate"
RUNTIME_SCHEMA = "atlas-runtime-contract@v3-candidate"

OVERLAY_PROFILE_SCHEMAS = tuple(sorted((
    ADAPTER_SCHEMA,
    BASED_RING_IDENTITY_SCHEMA,
    SEMANTIC_SUBJECT_SCHEMA,
    C7_RESULT_SCHEMA,
    SUPPORT_SCHEMA,
    CLAIM_SCHEMA,
    RUNTIME_SCHEMA,
)))
COMBINED_PROFILE_COUNT = 37
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "2783edee3dd6e9f59b3cf0d8124c40bf8600a2fd934cd2a64f949f5a6dc9d9ed")
CURRENT_COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "7b29c848541d65d02e5e2529605f4eb22db3c7184a8521dd0ad2b4146dfcd4e8")
ACCEPTED_PROFILE_REGISTRY_IDS = frozenset({
    COMBINED_PROFILE_REGISTRY_ID,
    CURRENT_COMBINED_PROFILE_REGISTRY_ID,
})

CONTEXT_COMPATIBILITY_SCOPE = (
    "complete-envelope-atlas-n-context-input@v1-differential")
CONTEXT_COMPATIBILITY_INPUT_SCHEMA = (
    "atlas-receipt-backed-c7-context-compatibility-input@v1")
CLAIM_COMPATIBILITY_SCOPE = (
    "complete-envelope-atlas-claim-key-and-n-parent-input@v1-differential")
COMPATIBILITY_SCOPES = tuple(sorted((
    CONTEXT_COMPATIBILITY_SCOPE, CLAIM_COMPATIBILITY_SCOPE)))
ASSURANCE_STATUS = "PRIMARY_ONLY_NOT_ADMISSIBLE"

_SUPPORT_PROFILES = {
    "F": (
        "fusion-category-from-complete-scalar-presentation-validity-and-"
        "admitted-based-ring-context@candidate-v3"),
    "R": (
        "braided-fusion-category-from-complete-scalar-presentation-"
        "validity-fusion-parent-and-admitted-based-ring-context@candidate-v3"),
}
_CLAIM_CONTRACT = "successor-nfr-predicate-claims@candidate-v1"
_CLAIM_LEVEL = {
    "F": {
        "subject_kind": "fusion_parent",
        "asserted_proposition": "fusion_category",
        "equivalence_profile": "equivalence@v1",
    },
    "R": {
        "subject_kind": "braided_parent",
        "asserted_proposition": "braided_fusion_category",
        "equivalence_profile": "equivalence@v1-joint-fr-gauge@2",
    },
}

_SEMANTIC_PREFIX = "atlas-compact-semantic-subject-sha256-"
_C7_PREFIX = "receipt-backed-c7-result-sha256-"
_SUPPORT_PREFIX = "receipt-backed-support-sha256-"
_CLAIM_PREFIX = "receipt-backed-claim-sha256-"
_RUNTIME_PREFIX = "atlas-runtime-contract-v3-sha256-"

_SEMANTIC_TAG = "autotqft-compact-category-semantic-subject@v1"
_C7_TAG = "autotqft-receipt-backed-c7-result@v2"
_SUPPORT_TAG = "autotqft-receipt-backed-support@v3"
_CLAIM_TAG = "autotqft-receipt-backed-claim@v2"
_RUNTIME_TAG = "autotqft-atlas-runtime-contract@v3"

_SOURCE_PROFILES = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)
_SOURCE_MEDIA_TYPES = {
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
}
_PRESENTATION_PROFILES = (
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
)
_RECEIPT_EVIDENCE_PROFILES = (
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
    "scientific-braided-child-kernel@v1-candidate",
    "scientific-closed-object-kernel@v1-candidate",
    CONTRACT.RECEIPT_SCHEMA,
)
_IMPLEMENTATION_PROFILES = (
    "scientific-braided-child-implementation@v1-candidate",
    "scientific-closed-object-implementation@v1-candidate",
)

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "cr1_successor_compact_artifacts_v1_candidate.schema.json")
_SPINE_ID = re.compile(r"^SP2-sha256-[0-9a-f]{64}$")
_RECEIPT_BACKED_RESULT_ID = re.compile(r"^XR2-sha256-[0-9a-f]{64}$")


class SuccessorCompactRejected(ValueError):
    """One compact successor artifact crossed its fixed exact contract."""


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _document_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


@lru_cache(maxsize=1)
def _schema_validator():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _loads_exact(raw):
    if not isinstance(raw, bytes):
        raise SuccessorCompactRejected(
            "compact successor artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise SuccessorCompactRejected(
            "compact successor artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise SuccessorCompactRejected(
            "compact successor artifact bytes are not canonical")
    return document


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise SuccessorCompactRejected(
            "compact successor schema rejected the document") from exc


def _validate_reference(
        reference, expected, label, *, media_types_by_profile=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise SuccessorCompactRejected(
            label + " is not an exact compact reference") from exc
    allowed = {expected} if isinstance(expected, str) else set(expected)
    expected_media_type = (
        "application/json" if media_types_by_profile is None else
        media_types_by_profile.get(reference["artifact_schema"]))
    if (
            reference["artifact_schema"] not in allowed or
            reference["media_type"] != expected_media_type):
        raise SuccessorCompactRejected(label + " has the wrong profile")
    return reference


def _resolved_exact_document(
        document, resolved, *, artifact_id, artifact_schema, label):
    """Require one content-addressed document at its own outer address."""
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise SuccessorCompactRejected(
            label + " requires a resolved exact-byte closure")
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        artifact_id, artifact_schema, raw)
    try:
        if (
                resolved.artifact_reference(artifact_id) != reference or
                resolved.artifact_bytes(artifact_id) != raw):
            raise SuccessorCompactRejected(
                label + " differs from its resolved exact bytes")
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        raise SuccessorCompactRejected(
            label + " is outside the resolved closure at its own address") \
            from exc
    return reference


def _load_resolved_reference(
        reference, resolved, *, expected_schema, loader, id_field, label):
    _validate_reference(reference, expected_schema, label)
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise SuccessorCompactRejected(
                label + " reference differs from the resolved closure")
        document = loader(resolved.artifact_bytes(reference["artifact_id"]))
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        raise SuccessorCompactRejected(
            label + " is outside the resolved closure") from exc
    if document[id_field] != reference["artifact_id"]:
        raise SuccessorCompactRejected(
            label + " outer address differs from its content address")
    return document


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence,
        reference=_copy_exact(reference))


def _validate_no_authority(body, *, claim=False):
    false_fields = {
        "admission_authority", "current_view_authority",
        "released_authority", "writer_authority", "product_authority",
    }
    if not claim:
        false_fields.add("scientific_authority")
    if any(body.get(field) is not False for field in false_fields):
        raise SuccessorCompactRejected(
            "compact successor artifact crossed its authority")


def validate_adapter_document(document):
    level = document.get("canonical_identity", {}).get(
        "payload", {}).get("record_level")
    if level not in {"F", "R"}:
        raise SuccessorCompactRejected(
            "receipt adapter has no supported exact level")
    try:
        projection = C7._adapter_projection(document, level)
        receipt = projection["body"]["source_receipt"]
        CONTRACT.validate_verification_receipt(receipt)
        if CONTRACT.document_reference(receipt) != projection["body"][
                "source_receipt_reference"]:
            raise SuccessorCompactRejected(
                "receipt adapter embedded receipt differs from its reference")
        if receipt["body"]["subject"] != projection["body"][
                "source_presentation"]:
            raise SuccessorCompactRejected(
                "receipt adapter source presentation differs from receipt")
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        if isinstance(exc, SuccessorCompactRejected):
            raise
        raise SuccessorCompactRejected(
            "receipt adapter failed its exact profile") from exc
    return document


def loads_adapter(raw):
    return validate_adapter_document(_loads_exact(raw))


def adapter_dependency_occurrences(document):
    validate_adapter_document(document)
    body = document["canonical_identity"]["payload"]
    rows = [
        ("source_closure_root", "adapter-source-closure-root",
         body["closure_root"]),
        ("source_receipt_state", "adapter-source-receipt-state",
         body["receipt_state"]),
        ("source_receipt_root", "adapter-source-receipt-root",
         body["receipt_root"]),
        ("source_cr1_runtime", "adapter-source-cr1-runtime",
         body["runtime_contract"]),
        ("source_receipt", "adapter-source-receipt",
         body["source_receipt_reference"]),
        ("source_presentation", "adapter-source-presentation",
         body["source_presentation"]),
    ]
    receipt = body["source_receipt"]["body"]
    rows.extend((
        ("receipt_verified_subject", "receipt-verified-subject",
         receipt["subject"]),
        ("receipt_runtime_contract", "receipt-runtime-contract",
         receipt["runtime_contract"]),
        ("receipt_verifier_implementation", "receipt-implementation",
         receipt["implementation"]),
    ))
    rows.extend(
        ("receipt_validator_component", "receipt-component-%08d" % index,
         reference)
        for index, reference in enumerate(receipt["component_closure"]))
    rows.extend(
        ("receipt_predicate_evidence",
         "receipt-trace-%08d-evidence-%08d" % (trace_index, evidence_index),
         reference)
        for trace_index, trace in enumerate(receipt["execution_trace"])
        for evidence_index, reference in enumerate(trace["evidence_artifacts"]))
    return tuple(_occurrence(*row) for row in rows)


_CONTEXT_COMPATIBILITY_FIELDS = {
    "schema", "activation", "authority", "compatibility_scope",
    "context_relation_record", "subject_record", "equivalence_context",
    "context_relation_admission_receipt", "context_admission_manifest",
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority", "writer_authority",
    "product_authority",
}


def _context_compatibility_input(
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest):
    document = {
        "schema": CONTEXT_COMPATIBILITY_INPUT_SCHEMA,
        "activation": "differential-compatibility-only",
        "authority": (
            "exact_atlas_n_context_input_no_new_scientific_authority"),
        "compatibility_scope": CONTEXT_COMPATIBILITY_SCOPE,
        "context_relation_record": _copy_exact(context_relation_record),
        "subject_record": _copy_exact(subject_record),
        "equivalence_context": _copy_exact(equivalence_context),
        "context_relation_admission_receipt": _copy_exact(
            context_relation_admission_receipt),
        "context_admission_manifest": _copy_exact(
            context_admission_manifest),
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    CI.canonical_bytes(document)
    return document


def _validate_context_compatibility_input(document, logical_n):
    if (
            not isinstance(document, dict) or
            set(document) != _CONTEXT_COMPATIBILITY_FIELDS or
            document["schema"] != CONTEXT_COMPATIBILITY_INPUT_SCHEMA or
            document["activation"] != "differential-compatibility-only" or
            document["authority"] !=
                "exact_atlas_n_context_input_no_new_scientific_authority" or
            document["compatibility_scope"] !=
                CONTEXT_COMPATIBILITY_SCOPE or
            any(document[field] is not False for field in (
                "scientific_authority", "category_identity_authority",
                "equivalence_authority", "admission_authority",
                "current_view_authority", "released_authority",
                "writer_authority", "product_authority"))):
        raise SuccessorCompactRejected(
            "Atlas context compatibility input crossed its fixed boundary")
    try:
        result = C7.CONTEXT._validate_context_support(
            document["context_relation_record"], document["subject_record"],
            document["equivalence_context"],
            document["context_relation_admission_receipt"],
            document["context_admission_manifest"],
            logical_identity=logical_n)
    except (KeyError, TypeError, ValueError) as exc:
        raise SuccessorCompactRejected(
            "Atlas context compatibility input failed its exact joins") \
            from exc
    return result


def pack_context_compatibility_input(
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest):
    """Pack the exact old Atlas N/context input without reinterpreting it."""
    document = _context_compatibility_input(
        context_relation_record, subject_record, equivalence_context,
        context_relation_admission_receipt, context_admission_manifest)
    try:
        relation = C7.CONTEXT._typed_document(
            document["context_relation_record"],
            "scientific-artifact-relation-record@v1-candidate",
            "support_record_id", C7.CONTEXT._RELATION_RECORD_PROFILE)
        logical_n = C7.CONTEXT._reference_identity(
            relation["payload"]["primary_artifact"],
            "context compatibility logical N")
        _validate_context_compatibility_input(document, logical_n)
        return ENVELOPE_BRIDGE.pack_root_document(
            document, root_profile=CONTEXT_COMPATIBILITY_SCOPE)
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        if isinstance(exc, SuccessorCompactRejected):
            raise
        raise SuccessorCompactRejected(
            "Atlas context compatibility input could not be packed exactly") \
            from exc


def loads_based_ring_identity(raw):
    identity = _loads_exact(raw)
    try:
        K2.validate_based_ring_identity(identity)
    except ValueError as exc:
        raise SuccessorCompactRejected(
            "compact based-ring semantic identity is invalid") from exc
    return identity


def _no_dependencies(_document):
    return ()


def validate_semantic_subject(document):
    body = _validate_content_addressed(
        document, SEMANTIC_SUBJECT_SCHEMA, "semantic_subject_id",
        _SEMANTIC_PREFIX, _SEMANTIC_TAG)
    level = body["level"]
    if (
            not _SPINE_ID.fullmatch(body["original_identity_id"]) or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "compact_exact_semantic_subject_no_claim_no_admission" or
            body["compatibility_scope"] != CONTEXT_COMPATIBILITY_SCOPE or
            body["category_identity_authority"] is not False):
        raise SuccessorCompactRejected(
            "compact semantic subject crossed its fixed profile")
    _validate_reference(
        body["based_ring_identity"], BASED_RING_IDENTITY_SCHEMA,
        "semantic subject based-ring identity")
    try:
        K2._canonical_signature(
            body["canonical_f_orbit_signature"],
            "compact F orbit signature")
        if level == "R":
            K2._canonical_signature(
                body["canonical_joint_fr_orbit_signature"],
                "compact joint F/R orbit signature")
        elif body["canonical_joint_fr_orbit_signature"] is not None:
            raise ValueError("F semantic subject acquired a joint signature")
    except ValueError as exc:
        raise SuccessorCompactRejected(
            "compact semantic subject signature is invalid") from exc
    _validate_no_authority(body)
    return document


def loads_semantic_subject(raw):
    return validate_semantic_subject(_loads_exact(raw))


def semantic_subject_occurrences(document):
    validate_semantic_subject(document)
    return (_occurrence(
        "based_ring_semantic_identity", "based-ring-semantic-identity",
        document["body"]["based_ring_identity"]),)


def semantic_subject_document(spine_identity):
    """Create the compact exact-byte carrier for one validated F/R SP2."""
    try:
        K2.validate_spine_identity(spine_identity)
    except ValueError as exc:
        raise SuccessorCompactRejected(
            "compact semantic subject requires a valid SP2 identity") from exc
    payload = spine_identity["payload"]
    level = payload["level"]
    if level not in {"F", "R"}:
        raise SuccessorCompactRejected(
            "compact semantic subject supports only F or R")
    based_ring = payload["based_ring_identity"]
    based_ring_raw = CI.canonical_bytes(based_ring)
    based_ring_reference = CONTRACT.artifact_reference(
        based_ring["id"], BASED_RING_IDENTITY_SCHEMA, based_ring_raw)
    body = {
        "activation": "release-candidate",
        "authority":
            "compact_exact_semantic_subject_no_claim_no_admission",
        "compatibility_scope": CONTEXT_COMPATIBILITY_SCOPE,
        "level": level,
        "original_identity_id": spine_identity["id"],
        "based_ring_identity": based_ring_reference,
        "canonical_f_orbit_signature":
            payload["canonical_f_orbit_signature"],
        "canonical_joint_fr_orbit_signature": (
            None if level == "F" else
            payload["canonical_joint_fr_orbit_signature"]),
        "category_identity_authority": False,
        "scientific_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": SEMANTIC_SUBJECT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "semantic_subject_id": _document_id(
            _SEMANTIC_PREFIX, _SEMANTIC_TAG, body),
        "body": body,
    }
    return validate_semantic_subject(document)


def semantic_subject_reference(document):
    validate_semantic_subject(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["semantic_subject_id"], SEMANTIC_SUBJECT_SCHEMA, raw)


def validate_resolved_semantic_subject(document, resolved):
    """Reconstruct the exact SP2 identity from one resolved compact record."""
    validate_semantic_subject(document)
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise SuccessorCompactRejected(
            "semantic subject requires a resolved exact-byte closure")
    _resolved_exact_document(
        document, resolved, artifact_id=document["semantic_subject_id"],
        artifact_schema=SEMANTIC_SUBJECT_SCHEMA,
        label="compact semantic subject")
    registry_reference = resolved.manifest["body"]["profile_registry"]
    if registry_reference["artifact_id"] not in ACCEPTED_PROFILE_REGISTRY_IDS:
        raise SuccessorCompactRejected(
            "semantic subject closure uses a different profile registry")
    body = document["body"]
    reference = body["based_ring_identity"]
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise SuccessorCompactRejected(
                "resolved semantic subject changed its based-ring reference")
        based_ring_identity = loads_based_ring_identity(
            resolved.artifact_bytes(reference["artifact_id"]))
        if based_ring_identity["id"] != reference["artifact_id"]:
            raise SuccessorCompactRejected(
                "resolved based-ring artifact ID differs from its BR2 identity")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, SuccessorCompactRejected):
            raise
        raise SuccessorCompactRejected(
            "resolved semantic subject lacks its exact based-ring identity") \
            from exc
    payload = {
        "schema": K2.SPINE_KEY_SCHEMA,
        "level": body["level"],
        "based_ring_identity": based_ring_identity,
        "canonical_f_orbit_signature":
            body["canonical_f_orbit_signature"],
    }
    if body["level"] == "R":
        payload["canonical_joint_fr_orbit_signature"] = (
            body["canonical_joint_fr_orbit_signature"])
    expected = CI.mint_identity(
        K2.SPINE_DOMAINS[body["level"]], "SP", payload)
    if expected["id"] != body["original_identity_id"]:
        raise SuccessorCompactRejected(
            "compact semantic subject does not reconstruct its SP2 identity")
    return expected


def _validate_content_addressed(
        document, schema, id_field, prefix, tag):
    _schema_validate(document)
    if document.get("schema") != schema:
        raise SuccessorCompactRejected(
            "compact successor document has the wrong schema")
    expected = _document_id(prefix, tag, document["body"])
    if document[id_field] != expected:
        raise SuccessorCompactRejected(
            "compact successor document ID does not bind its body")
    return document["body"]


def validate_c7_result(document):
    body = _validate_content_addressed(
        document, C7_RESULT_SCHEMA, "result_id", _C7_PREFIX, _C7_TAG)
    level = body["level"]
    if (
            not _RECEIPT_BACKED_RESULT_ID.fullmatch(
                body["original_result_identity_id"]) or
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "receipt_backed_context_bound_c7_primary_only_no_admission" or
            body["resolution_profile"] != (
                C7.F_RESOLUTION_PROFILE if level == "F" else
                C7.R_RESOLUTION_PROFILE) or
            body["scope"] != (
                C7.F_SCOPE if level == "F" else C7.R_SCOPE) or
            body["compatibility_scope"] != CONTEXT_COMPATIBILITY_SCOPE or
            body["assurance_status"] != ASSURANCE_STATUS or
            body["primary_receipt_evidence_consumed"] is not True or
            body["context_consumed"] is not True or
            body["complete_automorphism_action_consumed"] is not True or
            body["semantic_orbit_identity_computed"] is not True or
            body["category_algebra_recomputed"] is not False or
            body["independent_mathematical_replay_consumed"] is not False or
            body["solution_family_exhaustion_computed"] is not False or
            body["solution_set_orbit_partition_computed"] is not False or
            body["global_braiding_enumeration_computed"] is not False):
        raise SuccessorCompactRejected(
            "compact C7 result crossed its scientific boundary")
    _validate_reference(
        body["runtime_contract"], RUNTIME_SCHEMA, "C7 RuntimeContract")
    _validate_reference(
        body["presentation_evidence"], ADAPTER_SCHEMA,
        "C7 presentation evidence")
    _validate_reference(
        body["context_compatibility_root"], ENVELOPE_BRIDGE.ROOT_SCHEMA,
        "C7 context compatibility root")
    _validate_reference(
        body["semantic_parent"],
        (BASED_RING_IDENTITY_SCHEMA if level == "F" else
         SEMANTIC_SUBJECT_SCHEMA),
        "C7 semantic parent")
    _validate_reference(
        body["semantic_subject"], SEMANTIC_SUBJECT_SCHEMA,
        "C7 semantic subject")
    parent = body["fusion_receipt_backed_result"]
    if level == "F":
        if parent is not None:
            raise SuccessorCompactRejected("compact F C7 acquired an F result")
    else:
        _validate_reference(parent, C7_RESULT_SCHEMA, "compact R C7 F result")
    kernel = body["kernel_receipt"]
    expected_kernel_fields = (
        C7._F_KERNEL_FIELDS if level == "F" else C7._R_KERNEL_FIELDS)
    if (
            not isinstance(kernel, dict) or
            set(kernel) != expected_kernel_fields or
            kernel["schema"] != C7.KERNEL_SCHEMA or
            kernel["level"] != level or
            kernel["profile_outcome"] != "PROVED" or
            kernel["context_profile"] !=
                "admitted-based-ring-equivalence-context@candidate-v1" or
            kernel["context_reconstruction_completed"] is not True or
            kernel["complete_automorphism_action_consumed"] is not True or
            kernel["exhaustive_based_ring_reenumeration_performed"] is not
                False or
            kernel["receipt_validation_performed_in_kernel"] is not False or
            kernel["local_category_algebra_recomputed"] is not False or
            kernel["unknown_coordinates_selected"] is not False or
            kernel["solver_invoked"] is not False or
            kernel["semantic_orbit_identity_computed"] is not True or
            kernel["solution_family_exhaustion_computed"] is not False or
            kernel["solution_set_orbit_partition_computed"] is not False or
            kernel["global_braiding_enumeration_computed"] is not False or
            kernel["released_authority"] is not False or
            kernel["product_authority"] is not False):
        raise SuccessorCompactRejected(
            "compact C7 kernel receipt crossed its boundary")
    _validate_no_authority(body)
    return document


def loads_c7_result(raw):
    return validate_c7_result(_loads_exact(raw))


def c7_result_occurrences(document):
    validate_c7_result(document)
    body = document["body"]
    rows = [
        ("successor_runtime", "successor-runtime", body["runtime_contract"]),
        ("presentation_evidence", "presentation-evidence",
         body["presentation_evidence"]),
        ("atlas_context_compatibility", "atlas-context-compatibility",
         body["context_compatibility_root"]),
        ("semantic_parent", "semantic-parent", body["semantic_parent"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
    ]
    if body["fusion_receipt_backed_result"] is not None:
        rows.append((
            "fusion_c7_result", "fusion-c7-result",
            body["fusion_receipt_backed_result"]))
    return tuple(_occurrence(*row) for row in rows)


def c7_result_reference(document):
    validate_c7_result(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["result_id"], C7_RESULT_SCHEMA, raw)


def _adapter_reference(document):
    validate_adapter_document(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["adapter_record_id"], ADAPTER_SCHEMA, raw)


def _based_ring_reference(identity):
    try:
        K2.validate_based_ring_identity(identity)
    except ValueError as exc:
        raise SuccessorCompactRejected(
            "compact C7 requires a valid based-ring parent") from exc
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(
        identity["id"], BASED_RING_IDENTITY_SCHEMA, raw)


def c7_result_document(
        original_result, *, runtime_reference, adapter_document,
        context_compatibility_root, semantic_parent, semantic_subject,
        fusion_receipt_backed_result=None):
    """Create one lossless compact carrier for a validated XR2 result."""
    try:
        C7._validate_result_identity(original_result)
    except ValueError as exc:
        raise SuccessorCompactRejected(
            "compact C7 requires a registered XR2 identity") from exc
    original = original_result["payload"]
    if (
            not isinstance(original, dict) or
            set(original) != C7._RESULT_FIELDS or
            original["schema"] != C7.RESULT_BODY_SCHEMA or
            original["level"] not in {"F", "R"}):
        raise SuccessorCompactRejected(
            "compact C7 source result has the wrong exact body")
    level = original["level"]
    _validate_reference(
        runtime_reference, RUNTIME_SCHEMA, "compact C7 RuntimeContract")
    _validate_reference(
        context_compatibility_root, ENVELOPE_BRIDGE.ROOT_SCHEMA,
        "compact C7 context compatibility root")
    adapter_reference = _adapter_reference(adapter_document)
    adapter_identity = adapter_document["canonical_identity"]
    try:
        if adapter_identity["payload"]["record_level"] != level:
            raise ValueError("adapter level changed")
        C7._same(
            C7._reference_identity(
                original["presentation_evidence"],
                "compact C7 source presentation"),
            adapter_identity, "compact C7 source presentation")
    except (KeyError, TypeError, ValueError) as exc:
        raise SuccessorCompactRejected(
            "compact C7 source differs from its receipt adapter") from exc

    validate_semantic_subject(semantic_subject)
    if (
            semantic_subject["body"]["level"] != level or
            semantic_subject["body"]["original_identity_id"] !=
                original["semantic_subject"]["id"]):
        raise SuccessorCompactRejected(
            "compact C7 semantic subject differs from its XR2 source")
    semantic_subject_ref = semantic_subject_reference(semantic_subject)

    if level == "F":
        semantic_parent_ref = _based_ring_reference(semantic_parent)
        try:
            C7._same(
                C7._reference_identity(
                    original["semantic_parent"],
                    "compact F C7 based-ring parent"),
                semantic_parent, "compact F C7 based-ring parent")
        except ValueError as exc:
            raise SuccessorCompactRejected(
                "compact F C7 changed its based-ring parent") from exc
        if (
                original["fusion_receipt_backed_result"] is not None or
                fusion_receipt_backed_result is not None):
            raise SuccessorCompactRejected(
                "compact F C7 acquired a fusion result parent")
        fusion_reference = None
    else:
        validate_semantic_subject(semantic_parent)
        if (
                semantic_parent["body"]["level"] != "F" or
                semantic_parent["body"]["original_identity_id"] !=
                    original["semantic_parent"]["id"]):
            raise SuccessorCompactRejected(
                "compact R C7 changed its F semantic parent")
        semantic_parent_ref = semantic_subject_reference(semantic_parent)
        if fusion_receipt_backed_result is None:
            raise SuccessorCompactRejected(
                "compact R C7 lacks its F result parent")
        validate_c7_result(fusion_receipt_backed_result)
        if (
                fusion_receipt_backed_result["body"]["level"] != "F" or
                fusion_receipt_backed_result["body"][
                    "original_result_identity_id"] !=
                    original["fusion_receipt_backed_result"]["id"] or
                fusion_receipt_backed_result["body"]["semantic_subject"] !=
                    semantic_parent_ref):
            raise SuccessorCompactRejected(
                "compact R C7 changed its exact F result/subject join")
        fusion_reference = c7_result_reference(
            fusion_receipt_backed_result)

    body = {
        "activation": "release-candidate",
        "authority":
            "receipt_backed_context_bound_c7_primary_only_no_admission",
        "level": level,
        "original_result_identity_id": original_result["id"],
        "resolution_profile": original["resolution_profile"],
        "scope": original["scope"],
        "compatibility_scope": CONTEXT_COMPATIBILITY_SCOPE,
        "runtime_contract": _copy_exact(runtime_reference),
        "presentation_evidence": adapter_reference,
        "context_compatibility_root": _copy_exact(
            context_compatibility_root),
        "semantic_parent": semantic_parent_ref,
        "fusion_receipt_backed_result": fusion_reference,
        "semantic_subject": semantic_subject_ref,
        "kernel_receipt": _copy_exact(original["kernel_receipt"]),
        "primary_receipt_evidence_consumed":
            original["primary_receipt_evidence_consumed"],
        "context_consumed": original["context_consumed"],
        "complete_automorphism_action_consumed":
            original["complete_automorphism_action_consumed"],
        "semantic_orbit_identity_computed":
            original["semantic_orbit_identity_computed"],
        "category_algebra_recomputed":
            original["category_algebra_recomputed"],
        "independent_mathematical_replay_consumed":
            original["independent_mathematical_replay_consumed"],
        "assurance_status": original["assurance_status"],
        "solution_family_exhaustion_computed":
            original["solution_family_exhaustion_computed"],
        "solution_set_orbit_partition_computed":
            original["solution_set_orbit_partition_computed"],
        "global_braiding_enumeration_computed":
            original["global_braiding_enumeration_computed"],
        "scientific_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": C7_RESULT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "result_id": _document_id(_C7_PREFIX, _C7_TAG, body),
        "body": body,
    }
    return validate_c7_result(document)


def _resolved_based_ring(reference, resolved, label):
    identity = _load_resolved_reference(
        reference, resolved, expected_schema=BASED_RING_IDENTITY_SCHEMA,
        loader=loads_based_ring_identity, id_field="id", label=label)
    return identity


def _same_identity(left, right, label):
    try:
        C7._same(left, right, label)
    except ValueError as exc:
        raise SuccessorCompactRejected(label + " identity join changed") \
            from exc


def _validate_resolved_c7_result(
        document, resolved, *, _prevalidated_fusion_result=None):
    """Reconstruct an XR2 after the caller binds the fixed RuntimeContract."""
    validate_c7_result(document)
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise SuccessorCompactRejected(
            "compact C7 requires a resolved exact-byte closure")
    if resolved.manifest["body"]["profile_registry"]["artifact_id"] not in (
            ACCEPTED_PROFILE_REGISTRY_IDS):
        raise SuccessorCompactRejected(
            "compact C7 closure uses a different profile registry")
    _resolved_exact_document(
        document, resolved, artifact_id=document["result_id"],
        artifact_schema=C7_RESULT_SCHEMA, label="compact C7 result")
    body = document["body"]
    level = body["level"]

    runtime = _load_resolved_reference(
        body["runtime_contract"], resolved,
        expected_schema=RUNTIME_SCHEMA, loader=loads_runtime,
        id_field="runtime_id", label="compact C7 RuntimeContract")
    bindings = [
        row["component"]
        for row in runtime["body"]["receipt_backed_c7_component_bindings"]
        if row["level"] == level]
    if len(bindings) != 1:
        raise SuccessorCompactRejected(
            "compact C7 RuntimeContract lacks one exact level binding")
    component_binding = bindings[0]

    adapter_document = _load_resolved_reference(
        body["presentation_evidence"], resolved,
        expected_schema=ADAPTER_SCHEMA, loader=loads_adapter,
        id_field="adapter_record_id", label="compact C7 receipt adapter")
    try:
        adapter = C7._adapter_projection(adapter_document, level)
    except (KeyError, TypeError, ValueError) as exc:
        raise SuccessorCompactRejected(
            "compact C7 receipt adapter failed its exact projection") from exc

    context_reference = body["context_compatibility_root"]
    try:
        context_root = ENVELOPE_BRIDGE.loads_logical_root(
            resolved.artifact_bytes(context_reference["artifact_id"]))
        if context_root["body"]["root_profile"] != (
                CONTEXT_COMPATIBILITY_SCOPE):
            raise SuccessorCompactRejected(
                "compact C7 context root has a different compatibility scope")
        context_document = ENVELOPE_BRIDGE.unpack_root_document(
            resolved, context_reference)
    except (KeyError, TypeError, ValueError,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        if isinstance(exc, SuccessorCompactRejected):
            raise
        raise SuccessorCompactRejected(
            "compact C7 context root did not roundtrip exactly") from exc
    (
        relation_identity, subject_support_identity, based_ring_identity,
        relation_receipt_identity, admission_manifest_identity,
    ) = _validate_context_compatibility_input(
        context_document, adapter["logical_n"])

    subject_document = _load_resolved_reference(
        body["semantic_subject"], resolved,
        expected_schema=SEMANTIC_SUBJECT_SCHEMA,
        loader=loads_semantic_subject, id_field="semantic_subject_id",
        label="compact C7 semantic subject")
    semantic_subject_identity = validate_resolved_semantic_subject(
        subject_document, resolved)
    if subject_document["body"]["level"] != level:
        raise SuccessorCompactRejected(
            "compact C7 semantic subject has a different level")
    subject_based_ring = _resolved_based_ring(
        subject_document["body"]["based_ring_identity"], resolved,
        "compact C7 subject based ring")
    _same_identity(
        subject_based_ring, based_ring_identity,
        "compact C7 subject/context based ring")

    fusion_result = None
    if level == "F":
        semantic_parent_identity = _resolved_based_ring(
            body["semantic_parent"], resolved,
            "compact F C7 based-ring parent")
        _same_identity(
            semantic_parent_identity, based_ring_identity,
            "compact F C7 context parent")
    else:
        parent_document = _load_resolved_reference(
            body["semantic_parent"], resolved,
            expected_schema=SEMANTIC_SUBJECT_SCHEMA,
            loader=loads_semantic_subject, id_field="semantic_subject_id",
            label="compact R C7 F semantic parent")
        if parent_document["body"]["level"] != "F":
            raise SuccessorCompactRejected(
                "compact R C7 semantic parent is not F")
        semantic_parent_identity = validate_resolved_semantic_subject(
            parent_document, resolved)
        parent_based_ring = _resolved_based_ring(
            parent_document["body"]["based_ring_identity"], resolved,
            "compact R C7 F-parent based ring")
        _same_identity(
            parent_based_ring, based_ring_identity,
            "compact R C7 F-parent/context based ring")

        fusion_document = _load_resolved_reference(
            body["fusion_receipt_backed_result"], resolved,
            expected_schema=C7_RESULT_SCHEMA, loader=loads_c7_result,
            id_field="result_id", label="compact R C7 F result")
        if (
                fusion_document["body"]["level"] != "F" or
                fusion_document["body"]["runtime_contract"] !=
                    body["runtime_contract"] or
                fusion_document["body"]["context_compatibility_root"] !=
                    context_reference or
                fusion_document["body"]["semantic_subject"] !=
                    body["semantic_parent"]):
            raise SuccessorCompactRejected(
                "compact R C7 changed its runtime/context/F-subject join")
        fusion_adapter_document = _load_resolved_reference(
            fusion_document["body"]["presentation_evidence"], resolved,
            expected_schema=ADAPTER_SCHEMA, loader=loads_adapter,
            id_field="adapter_record_id",
            label="compact R C7 external F adapter")
        try:
            embedded_f_adapter = C7._reference_identity(
                adapter["body"]["parent_adapter_records"][0],
                "compact R C7 embedded F adapter")
        except (KeyError, TypeError, ValueError) as exc:
            raise SuccessorCompactRejected(
                "compact R C7 adapter lacks its exact F parent") from exc
        _same_identity(
            fusion_adapter_document["canonical_identity"],
            embedded_f_adapter, "compact R C7 F adapter")
        if _prevalidated_fusion_result is None:
            fusion_result = _validate_resolved_c7_result(
                fusion_document, resolved)
        else:
            fusion_result = _copy_exact(_prevalidated_fusion_result)
            try:
                C7._validate_result_identity(fusion_result)
            except (KeyError, TypeError, ValueError) as exc:
                raise SuccessorCompactRejected(
                    "compact R C7 prevalidated F result is invalid") from exc
            if fusion_result["id"] != fusion_document["body"][
                    "original_result_identity_id"]:
                raise SuccessorCompactRejected(
                    "compact R C7 prevalidated F result changed identity")
        _same_identity(
            C7._reference_identity(
                fusion_result["payload"]["semantic_subject"],
                "compact R C7 reconstructed F subject"),
            semantic_parent_identity,
            "compact R C7 reconstructed F semantic parent")

    equivalence_context = context_document["equivalence_context"]
    try:
        _spec, context_input = C7._prepare_kernel_inputs(
            level, adapter["logical"], equivalence_context)
        if level == "F":
            kernel_subject = C7._validate_f_kernel(
                body["kernel_receipt"], adapter["logical"],
                based_ring_identity, context_input)
        else:
            kernel_parent, kernel_subject = C7._validate_r_kernel(
                body["kernel_receipt"], adapter["logical"],
                based_ring_identity, context_input)
            _same_identity(
                kernel_parent, semantic_parent_identity,
                "compact R C7 kernel F parent")
        _same_identity(
            kernel_subject, semantic_subject_identity,
            "compact C7 kernel semantic subject")
    except (KeyError, TypeError, ValueError, RuntimeError) as exc:
        if isinstance(exc, SuccessorCompactRejected):
            raise
        raise SuccessorCompactRejected(
            "compact C7 kernel failed deterministic semantic validation") \
            from exc

    atlas_runtime = C7._atlas_runtime(subject_support_identity)
    expected = C7._mint_result(C7._result_payload(
        level, component_binding, adapter, atlas_runtime,
        subject_support_identity, relation_identity,
        relation_receipt_identity, admission_manifest_identity,
        equivalence_context, semantic_parent_identity, fusion_result,
        body["kernel_receipt"], semantic_subject_identity))
    if expected["id"] != body["original_result_identity_id"]:
        raise SuccessorCompactRejected(
            "compact C7 does not reconstruct its exact XR2 identity")
    return expected


def validate_support(document):
    body = _validate_content_addressed(
        document, SUPPORT_SCHEMA, "support_id", _SUPPORT_PREFIX, _SUPPORT_TAG)
    level = body["level"]
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "receipt_backed_primary_only_support_no_admission" or
            body["support_profile"] != _SUPPORT_PROFILES[level] or
            body["compatibility_scope"] != CONTEXT_COMPATIBILITY_SCOPE or
            body["assurance_status"] != ASSURANCE_STATUS or
            body["complete_support_accounting"] is not True or
            body["category_algebra_recomputed"] is not False or
            body["independent_mathematical_replay_consumed"] is not False):
        raise SuccessorCompactRejected(
            "receipt-backed support crossed its boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("presentation_evidence", ADAPTER_SCHEMA),
            ("direct_c7_result", C7_RESULT_SCHEMA),
            ("context_compatibility_root", ENVELOPE_BRIDGE.ROOT_SCHEMA),
            ("semantic_parent",
             (BASED_RING_IDENTITY_SCHEMA if level == "F" else
              SEMANTIC_SUBJECT_SCHEMA)),
            ("semantic_subject", SEMANTIC_SUBJECT_SCHEMA)):
        _validate_reference(body[field], profile, "support " + field)
    if level == "F":
        if body["fusion_support"] is not None:
            raise SuccessorCompactRejected("F support acquired an F support")
    else:
        _validate_reference(
            body["fusion_support"], SUPPORT_SCHEMA, "R support F parent")
    _validate_no_authority(body)
    return document


def loads_support(raw):
    return validate_support(_loads_exact(raw))


def support_occurrences(document):
    validate_support(document)
    body = document["body"]
    rows = [
        ("successor_runtime", "successor-runtime", body["runtime_contract"]),
        ("presentation_evidence", "presentation-evidence",
         body["presentation_evidence"]),
        ("direct_c7_result", "direct-c7-result", body["direct_c7_result"]),
        ("atlas_context_compatibility", "atlas-context-compatibility",
         body["context_compatibility_root"]),
        ("semantic_parent", "semantic-parent", body["semantic_parent"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
    ]
    if body["fusion_support"] is not None:
        rows.append(("fusion_support", "fusion-support", body["fusion_support"]))
    return tuple(_occurrence(*row) for row in rows)


def validate_claim(document):
    body = _validate_content_addressed(
        document, CLAIM_SCHEMA, "claim_id", _CLAIM_PREFIX, _CLAIM_TAG)
    level = body["level"]
    level_profile = _CLAIM_LEVEL[level]
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "primary_receipt_backed_candidate_claim_no_admission" or
            body["claim_contract"] != _CLAIM_CONTRACT or
            body["subject_kind"] != level_profile["subject_kind"] or
            body["asserted_proposition"] !=
                level_profile["asserted_proposition"] or
            body["equivalence_profile"] !=
                level_profile["equivalence_profile"] or
            body["compatibility_scope"] != CLAIM_COMPATIBILITY_SCOPE or
            body["assurance_status"] != ASSURANCE_STATUS or
            body["record_is_scientific_claim"] is not True or
            body["asserted_value"] != "PROVED" or
            body["independent_mathematical_replay_consumed"] is not False or
            body["complete_claim_support_accounting"] is not True):
        raise SuccessorCompactRejected(
            "receipt-backed claim crossed its primary-only boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("support_record", SUPPORT_SCHEMA),
            ("semantic_subject", SEMANTIC_SUBJECT_SCHEMA),
            ("semantic_claim_key_compatibility_root",
             ENVELOPE_BRIDGE.ROOT_SCHEMA)):
        _validate_reference(body[field], profile, "claim " + field)
    _validate_reference(
        body["required_parent_claim"],
        (ENVELOPE_BRIDGE.ROOT_SCHEMA if level == "F" else CLAIM_SCHEMA),
        ("F claim N-parent compatibility root" if level == "F" else
         "R claim F parent"))
    _validate_no_authority(body, claim=True)
    return document


def loads_claim(raw):
    return validate_claim(_loads_exact(raw))


def claim_occurrences(document):
    validate_claim(document)
    body = document["body"]
    rows = [
        ("successor_runtime", "successor-runtime", body["runtime_contract"]),
        ("support_record", "support-record", body["support_record"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
        ("semantic_claim_key", "semantic-claim-key",
         body["semantic_claim_key_compatibility_root"]),
        ("required_parent_claim", "required-parent-claim",
         body["required_parent_claim"]),
    ]
    return tuple(_occurrence(*row) for row in rows)


def validate_runtime(document):
    body = _validate_content_addressed(
        document, RUNTIME_SCHEMA, "runtime_id", _RUNTIME_PREFIX, _RUNTIME_TAG)
    if (
            body["activation"] != "release-candidate" or
            body["authority"] !=
                "combined_exact_byte_runtime_no_verdict_no_writer" or
            body["profile_registry"].get("schema") !=
                CLOSURE.PROFILE_REGISTRY_SCHEMA or
            body["profile_registry"].get("registry_id") not in
                ACCEPTED_PROFILE_REGISTRY_IDS or
            set(body["profile_registry"]) != {"schema", "registry_id"} or
            body["compatibility_scopes"] != list(COMPATIBILITY_SCOPES) or
            body["exact_source_bytes_required"] is not True or
            body["caller_selected_callbacks"] is not False or
            body["matrix_or_additional_family_completion_claimed"] is not False):
        raise SuccessorCompactRejected(
            "combined RuntimeContract crossed its fixed boundary")
    _validate_reference(
        body["base_cr1_runtime_contract"], CR1.CR1_RUNTIME_SCHEMA,
        "combined runtime CR1 base")
    for field in ("base_atlas_runtime_contract",
                  "effective_component_registry"):
        _validate_reference(
            body[field], "json-document-source@v1",
            "combined runtime " + field)
    try:
        CI.validate_identity(body["profile_component_binding"],
                             expected_namespace="VC")
        bindings = body["receipt_backed_c7_component_bindings"]
        if [row["level"] for row in bindings] != ["F", "R"]:
            raise ValueError("combined runtime C7 binding order changed")
        for row in bindings:
            CI.validate_identity(row["component"], expected_namespace="VC")
    except ValueError as exc:
        raise SuccessorCompactRejected(
            "combined RuntimeContract component binding is invalid") from exc
    names = [row["logical_name"] for row in body["components"]]
    if names != sorted(names) or len(names) != len(set(names)):
        raise SuccessorCompactRejected(
            "combined RuntimeContract source list is not canonical")
    for row in body["components"]:
        _validate_reference(
            row["artifact"], _SOURCE_PROFILES,
            "combined RuntimeContract component source",
            media_types_by_profile=_SOURCE_MEDIA_TYPES)
    _validate_no_authority(body)
    return document


def loads_runtime(raw):
    return validate_runtime(_loads_exact(raw))


def runtime_occurrences(document):
    validate_runtime(document)
    body = document["body"]
    rows = [
        ("base_cr1_runtime", "base-cr1-runtime",
         body["base_cr1_runtime_contract"]),
        ("base_atlas_runtime", "base-atlas-runtime",
         body["base_atlas_runtime_contract"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    rows.extend(
        ("validator_component", "component-source-%08d" % index,
         row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(_occurrence(*row) for row in rows)


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-receipt-backed-successor-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def overlay_artifact_profiles():
    """Return the fixed seven-profile successor overlay."""
    return (
        _profile(ADAPTER_SCHEMA, (
            ("receipt_predicate_evidence", _RECEIPT_EVIDENCE_PROFILES),
            ("receipt_runtime_contract", (
                "exact-runtime-attestation@v1",)),
            ("receipt_validator_component", _SOURCE_PROFILES),
            ("receipt_verified_subject", _PRESENTATION_PROFILES),
            ("receipt_verifier_implementation", _IMPLEMENTATION_PROFILES),
            ("source_closure_root", (CR1.RECEIPT_ASSEMBLY_SCHEMA,)),
            ("source_cr1_runtime", (CR1.CR1_RUNTIME_SCHEMA,)),
            ("source_presentation", _PRESENTATION_PROFILES),
            ("source_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
            ("source_receipt_root", (
                CR1.RUNTIME_BOUND_CHAIN_SCHEMA,
                CR1.RUNTIME_BOUND_SYMMETRY_SCHEMA,
            )),
            ("source_receipt_state", (CR1.RECEIPT_STATE_SCHEMA,)),
        ), loads_adapter, adapter_dependency_occurrences,
            "receipt-adapter-complete-envelope-identity@v1"),
        _profile(BASED_RING_IDENTITY_SCHEMA, (),
                 loads_based_ring_identity, _no_dependencies,
                 "registered-based-ring-semantic-identity@v1"),
        _profile(SEMANTIC_SUBJECT_SCHEMA, (
            ("based_ring_semantic_identity", (
                BASED_RING_IDENTITY_SCHEMA,)),
        ), loads_semantic_subject, semantic_subject_occurrences,
            "compact-spine-semantic-subject@v1"),
        _profile(C7_RESULT_SCHEMA, (
            ("atlas_context_compatibility", (ENVELOPE_BRIDGE.ROOT_SCHEMA,)),
            ("fusion_c7_result", (C7_RESULT_SCHEMA,)),
            ("presentation_evidence", (ADAPTER_SCHEMA,)),
            ("semantic_parent", (
                BASED_RING_IDENTITY_SCHEMA, SEMANTIC_SUBJECT_SCHEMA)),
            ("semantic_subject", (SEMANTIC_SUBJECT_SCHEMA,)),
            ("successor_runtime", (RUNTIME_SCHEMA,)),
        ), loads_c7_result, c7_result_occurrences,
            "receipt-backed-context-subject-result-content-address@v2"),
        _profile(SUPPORT_SCHEMA, (
            ("atlas_context_compatibility", (ENVELOPE_BRIDGE.ROOT_SCHEMA,)),
            ("direct_c7_result", (C7_RESULT_SCHEMA,)),
            ("fusion_support", (SUPPORT_SCHEMA,)),
            ("presentation_evidence", (ADAPTER_SCHEMA,)),
            ("semantic_parent", (
                BASED_RING_IDENTITY_SCHEMA, SEMANTIC_SUBJECT_SCHEMA)),
            ("semantic_subject", (SEMANTIC_SUBJECT_SCHEMA,)),
            ("successor_runtime", (RUNTIME_SCHEMA,)),
        ), loads_support, support_occurrences,
            "receipt-backed-support-content-address@v3"),
        _profile(CLAIM_SCHEMA, (
            ("required_parent_claim", (
                ENVELOPE_BRIDGE.ROOT_SCHEMA, CLAIM_SCHEMA)),
            ("semantic_claim_key", (ENVELOPE_BRIDGE.ROOT_SCHEMA,)),
            ("semantic_subject", (SEMANTIC_SUBJECT_SCHEMA,)),
            ("successor_runtime", (RUNTIME_SCHEMA,)),
            ("support_record", (SUPPORT_SCHEMA,)),
        ), loads_claim, claim_occurrences,
            "receipt-backed-claim-content-address@v2"),
        _profile(RUNTIME_SCHEMA, (
            ("base_atlas_runtime", ("json-document-source@v1",)),
            ("base_cr1_runtime", (CR1.CR1_RUNTIME_SCHEMA,)),
            ("effective_component_registry", (
                "json-document-source@v1",)),
            ("validator_component", _SOURCE_PROFILES),
        ), loads_runtime, runtime_occurrences,
            "combined-successor-runtime-content-address@v3"),
    )


def _compile_unchecked():
    base = CR1.compile_scalar_a1_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema]
        for schema in CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS)
    registry = CLOSURE.compile_candidate_profile_registry(
        (*base_profiles, *overlay_artifact_profiles()))
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    if any(combined_rows.get(schema) != row
           for schema, row in base_rows.items()):
        raise SuccessorCompactRejected(
            "successor profile overlay changed the immutable CR1 base")
    schemas = tuple(sorted(combined_rows))
    if (
            len(schemas) != COMBINED_PROFILE_COUNT or
            schemas != tuple(sorted(
                (*CR1.FIXED_SCALAR_A1_PROFILE_SCHEMAS,
                 *OVERLAY_PROFILE_SCHEMAS)))):
        raise SuccessorCompactRejected(
            "successor compact profile universe changed")
    return registry


def compile_successor_profile_registry_candidate():
    """Compile the immutable CR1 base plus fixed successor overlay."""
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise SuccessorCompactRejected(
            "successor compact profile registry differs from its binding")
    return registry
