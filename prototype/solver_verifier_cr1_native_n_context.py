"""Native compact Atlas N/context evidence and resolved claim validation.

The immutable 49-profile C6 assurance remains unchanged.  This module adds a
candidate-only compact representation for already typed Atlas N subject and
equivalence-context admission evidence, then joins it to an exact assurance
and primary claim.  It performs no category solve, C4/C5/C6/C7 replay,
admission, state fold, writer operation, or product mutation.
"""

import copy
import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_fr_context_subject as ATLAS_CONTEXT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_record_engine as RECORD_ENGINE
import atlas_runtime_contract_current_candidate as ATLAS_RUNTIME
import based_ring_canonicalization_integration as CANON
import based_ring_canonical_release_candidate as BASED_RING
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_c6_assurance as ASSURANCE
import solver_verifier_cr1_independent_c6 as C6
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_successor_claim_compat as CLAIM_COMPAT
import solver_verifier_cr1_successor_compact as COMPACT
import solver_verifier_cr1_successor_records as RECORDS


SUBJECT_RECORD_SCHEMA = "scientific-subject-resolution-record@v1-candidate"
RELATION_RECORD_SCHEMA = "scientific-artifact-relation-record@v1-candidate"
EQUIVALENCE_CONTEXT_SCHEMA = (
    "atlas-based-ring-equivalence-context@v1-candidate")
ADMISSION_RECEIPT_SCHEMA = (
    "scientific-record-admission-receipt@v1-candidate")
ADMISSION_MANIFEST_SCHEMA = (
    "scientific-record-admission-manifest@v1-candidate")
N_SUPPORT_SCHEMA = "atlas-native-compact-n-support@v1-candidate"
CONTEXT_SUPPORT_SCHEMA = (
    "atlas-native-compact-equivalence-context@v1-candidate")
CLAIM_VALIDATION_SCHEMA = (
    "scientific-cr1-resolved-claim-validation@v1-candidate")
RUNTIME_SCHEMA = "atlas-native-n-context-claim-runtime@v1-candidate"

RUNTIME_AUTHORITY = (
    "source_bound_native_n_context_claim_validation_no_admission_no_writer")
N_SUPPORT_AUTHORITY = (
    "native_compact_admitted_based_ring_subject_no_category_claim")
CONTEXT_SUPPORT_AUTHORITY = (
    "native_compact_complete_equivalence_context_no_category_identity")
CLAIM_VALIDATION_AUTHORITY = (
    "assured_primary_claim_native_context_validation_no_admission")

BASE_PROFILE_COUNT = ASSURANCE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 9
COMBINED_PROFILE_COUNT = 58
# Filled from the mechanically compiled descriptor set after implementation.
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "9280a66ba9feb8dbff246a05b6dbed6d6601d63b8a513878b8e613d87c91425a")
CURRENT_COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "09d1815c4ac0660322b6ffa1a74392c465270bbcd9ad708bf3f5305e5d462d7d")
ACCEPTED_PROFILE_REGISTRY_IDS = frozenset({
    COMBINED_PROFILE_REGISTRY_ID,
    CURRENT_COMBINED_PROFILE_REGISTRY_ID,
})

_RUNTIME_PREFIX = "atlas-native-n-context-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-native-n-context-runtime@v1"
_N_SUPPORT_PREFIX = "atlas-native-n-support-sha256-"
_N_SUPPORT_TAG = "autotqft-atlas-native-n-support@v1"
_CONTEXT_SUPPORT_PREFIX = "atlas-native-context-support-sha256-"
_CONTEXT_SUPPORT_TAG = "autotqft-atlas-native-context-support@v1"
_CLAIM_VALIDATION_PREFIX = "cr1-resolved-claim-validation-sha256-"
_CLAIM_VALIDATION_TAG = "autotqft-cr1-resolved-claim-validation@v1"

_CLAIM_VALIDATION_PROFILES = {
    "F": "fusion-category-assured-native-context-validated@candidate-v1",
    "R": (
        "braided-fusion-category-assured-native-context-validated@"
        "candidate-v1"),
}

_SOURCE_PROFILES = ASSURANCE._SOURCE_PROFILES
_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority", "category_identity_authority",
    "equivalence_authority", "admission_authority",
    "current_view_authority", "released_authority",
    "writer_authority", "product_authority",
)

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "scientific_cr1_native_n_context_v1_candidate.schema.json")


class NativeContextRejected(ValueError):
    """Completed native N/context or claim evidence failed closed."""


_FIXED_RUNTIME_FACTORY_TOKEN = object()


class ValidatedNativeContextRuntime:
    """Nonserializable capability issued by the fixed source-bound loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _FIXED_RUNTIME_FACTORY_TOKEN:
            raise NativeContextRejected(
                "native N/context runtime lacks its fixed source-bound loader")
        validate_runtime(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("native N/context runtime is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("native N/context runtime is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("native N/context runtime is process-local")

    def __copy__(self):
        raise TypeError("native N/context runtime cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("native N/context runtime cannot be copied")


def _open_fixed_runtime(document, *, _factory_token=None):
    return ValidatedNativeContextRuntime(
        document, _factory_token=_factory_token)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _same(left, right, label):
    try:
        CI.validate_identity(left)
        CI.validate_identity(right)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(label + " is not an exact identity") \
            from exc
    if (
            left["id"] != right["id"] or
            not CI.compare_identity_for_write(left, right)):
        raise NativeContextRejected(label + " identities differ")


def _same_value(left, right, label):
    if CI.canonical_bytes(left) != CI.canonical_bytes(right):
        raise NativeContextRejected(label + " values differ")


def _validate_canonical_evidence_bundle(
        logical_n, canonical_proposition, evidence_package,
        evidence_replay_result):
    """Validate the self-contained admitted canonical-evidence references.

    This deliberately does not replay E3.  It validates the exact registered
    identities, their scientific boundary, and every cross-reference retained
    by an already admitted support record.  E3 replay remains the responsibility
    of the earlier evidence/admission gate bound by that record's receipt.
    """
    N_ARTIFACT.validate_logical_presentation_identity(logical_n)
    BASED_RING._validate_profile_identity(
        BASED_RING._CANONICAL_PROFILE, canonical_proposition)
    BASED_RING._validate_profile_identity(
        BASED_RING._PACKAGE_PROFILE, evidence_package)
    BASED_RING._validate_profile_identity(
        BASED_RING._EVIDENCE_RESULT_PROFILE, evidence_replay_result)

    canonical = canonical_proposition["payload"]
    canonical_fields = {
        "schema", "authority", "logical_presentation",
        "canonical_payload", "canonicalization_ruleset", "route",
        "evidence_package", "evidence_replay_result",
        "automorphism_order_established",
        "equivalence_context_required_for_n_subject",
        "released_authority", "product_authority",
    }
    if (
            not isinstance(canonical, dict) or
            set(canonical) != canonical_fields or
            canonical["schema"] != BASED_RING.CANONICAL_PROPOSITION_SCHEMA or
            canonical["authority"] != BASED_RING.CANDIDATE_AUTHORITY or
            canonical["canonicalization_ruleset"] !=
                BASED_RING.SAT.RULESET or
            canonical["route"] != BASED_RING.E3_ROUTE or
            canonical["automorphism_order_established"] is not True or
            canonical["equivalence_context_required_for_n_subject"] is not
                False or
            canonical["released_authority"] is not False or
            canonical["product_authority"] is not False):
        raise NativeContextRejected(
            "canonical proposition crossed its admitted boundary")
    _same(
        canonical["logical_presentation"], logical_n,
        "canonical proposition/logical N")
    _same(
        canonical["evidence_package"], evidence_package,
        "canonical proposition/evidence package")
    _same(
        canonical["evidence_replay_result"], evidence_replay_result,
        "canonical proposition/E3 result")

    replay = evidence_replay_result["payload"]
    replay_fields = {
        "schema", "authority", "assurance_profile", "assurance_level",
        "evidence_package", "evidence_replayer_component",
        "certificate_sha256", "source_presentation_sha256",
        "canonical_payload_sha256", "canonical_payload",
        "normalized_equivalence_context",
        "python_full_reconstruction_and_replay",
        "julia_full_reconstruction_and_replay",
        "third_party_reference_replays", "toolchain_manifest_sha256",
        "all_required_replays_completed",
        "solver_or_producer_return_is_authority",
        "reference_checker_alone_is_authority", "runtime_paths_in_identity",
        "released_authority", "product_authority",
    }
    if (
            not isinstance(replay, dict) or set(replay) != replay_fields or
            replay["schema"] != BASED_RING.E3_REPLAY_SCHEMA or
            replay["authority"] != BASED_RING.CANDIDATE_AUTHORITY or
            replay["assurance_profile"] != BASED_RING.E3_PROFILE or
            replay["assurance_level"] != 3 or
            replay["all_required_replays_completed"] is not True or
            replay["solver_or_producer_return_is_authority"] is not False or
            replay["reference_checker_alone_is_authority"] is not False or
            replay["runtime_paths_in_identity"] is not False or
            replay["released_authority"] is not False or
            replay["product_authority"] is not False):
        raise NativeContextRejected(
            "E3 result crossed its admitted evidence boundary")
    CI.validate_identity(
        replay["evidence_replayer_component"], expected_namespace="VC")
    _same(
        replay["evidence_package"], evidence_package,
        "E3 result/evidence package")
    _same_value(
        replay["canonical_payload"], canonical["canonical_payload"],
        "E3 result/canonical proposition payload")
    for lane in (
            "python_full_reconstruction_and_replay",
            "julia_full_reconstruction_and_replay"):
        lane_result = replay[lane]
        if (
                not isinstance(lane_result, dict) or
                lane_result.get("completed") is not True or
                lane_result.get("both_propositions_replayed") is not True):
            raise NativeContextRejected(
                "E3 result omits a completed independent replay")
    if replay["julia_full_reconstruction_and_replay"].get(
            "normalized_result_agrees") is not True:
        raise NativeContextRejected("E3 independent reconstructions disagree")
    references = replay["third_party_reference_replays"]
    if (
            not isinstance(references, list) or len(references) != 2 or
            any(
                not isinstance(row, dict) or row.get("completed") is not True
                for row in references)):
        raise NativeContextRejected(
            "E3 result omits a completed reference replay")
    return canonical["canonical_payload"], replay[
        "normalized_equivalence_context"]


@lru_cache(maxsize=1)
def _schema_validator():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        schema = json.load(handle)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _schema_validate(document):
    try:
        CI.canonical_bytes(document)
        _schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise NativeContextRejected(
            "native N/context schema rejected the document") from exc


def _loads_exact(raw):
    if not isinstance(raw, bytes):
        raise NativeContextRejected(
            "native N/context artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise NativeContextRejected(
            "native N/context artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise NativeContextRejected(
            "native N/context artifact bytes are not canonical")
    return document


def _validate_reference(reference, expected, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(label + " is not an exact reference") \
            from exc
    allowed = {expected} if isinstance(expected, str) else set(expected)
    if reference["artifact_schema"] not in allowed:
        raise NativeContextRejected(label + " has the wrong profile")
    if media_type is not None and reference["media_type"] != media_type:
        raise NativeContextRejected(label + " has the wrong media type")
    return reference


def _validate_no_authority(body):
    for field in _FALSE_AUTHORITY_FIELDS:
        if body.get(field) is not False:
            raise NativeContextRejected(
                "native N/context crossed authority at " + field)


def _reference(document, id_field, schema):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document[id_field], schema, raw)


def _identity_reference(identity, schema, label):
    try:
        CI.validate_identity(identity)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(label + " identity is invalid") from exc
    raw = CI.canonical_bytes(identity)
    return CONTRACT.artifact_reference(identity["id"], schema, raw)


def _subject_document(identity):
    return {
        "schema": SUBJECT_RECORD_SCHEMA,
        "support_record_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _relation_document(identity):
    return {
        "schema": RELATION_RECORD_SCHEMA,
        "support_record_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _receipt_document(identity):
    return {
        "schema": ADMISSION_RECEIPT_SCHEMA,
        "receipt_id": identity["id"],
        "canonical_identity": _copy_exact(identity),
    }


def _support_document(identity):
    body_schema = identity.get("payload", {}).get("schema")
    if body_schema == "scientific-subject-resolution-record-body@v1":
        return _subject_document(identity)
    if body_schema == "scientific-artifact-relation-record-body@v1":
        return _relation_document(identity)
    raise NativeContextRejected("admission targets an unsupported record")


def _atlas_runtime_from_record(identity, label):
    try:
        runtime = ATLAS_CONTEXT._reference_identity(
            identity["payload"]["runtime_contract"], label + " runtime")
        ATLAS_RUNTIME.validate_runtime_contract_identity(runtime)
        expected = ATLAS_RUNTIME.runtime_contract_identity()
        _same(runtime, expected, label + " fixed runtime")
        return runtime
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected(
            label + " has an invalid Atlas runtime") from exc


def _logical_n_from_subject(identity):
    try:
        rows = identity["payload"]["primary_artifacts"]
        if (
                not isinstance(rows, list) or len(rows) != 1 or
                rows[0]["role"] != "subject_coordinates" or
                rows[0]["artifact_profile"] != "n_coordinates"):
            raise NativeContextRejected(
                "subject record has the wrong logical N accounting")
        logical_n = ATLAS_CONTEXT._reference_identity(
            rows[0]["artifact"], "subject logical N")
        N_ARTIFACT.validate_logical_presentation_identity(logical_n)
        return logical_n
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected(
            "subject record logical N is invalid") from exc


def _based_ring_from_subject(identity):
    try:
        based_ring = ATLAS_CONTEXT._reference_identity(
            identity["payload"]["subject"], "subject based ring")
        K2.validate_based_ring_identity(based_ring)
        return based_ring
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "subject record based ring is invalid") from exc


def _validate_admitted_positive_n_validity_proposition(identity):
    """Validate the retained positive N proposition without replaying N.

    The native N/context layer consumes a subject record that has already
    passed the explicit successor-admission replay.  Its CR-1 profile
    validator is responsible for exact bytes, registered identity, and the
    complete retained result envelope; it must not call either N checker
    again while extracting closure dependencies.  Fresh mathematical replay
    remains mandatory at the upstream admission and release-assurance gates.
    """
    try:
        BASED_RING._validate_profile_identity(
            BASED_RING._N_VALIDITY_PROFILE, identity)
        payload = identity["payload"]
        required = {
            "schema", "authority", "logical_presentation", "profile",
            "ordinary_replay", "independent_replay", "outcome",
            "semantic_subject_present", "canonicalization_premise_present",
            "released_authority", "product_authority",
        }
        if not isinstance(payload, dict) or set(payload) != required:
            raise NativeContextRejected(
                "admitted N-validity proposition has the wrong envelope")
        N_ARTIFACT.validate_logical_presentation_identity(
            payload["logical_presentation"])
        ordinary = payload["ordinary_replay"]
        independent = payload["independent_replay"]
        if (
                not isinstance(ordinary, dict) or
                set(ordinary) != {
                    "outcome", "profile", "checker", "predicate", "detail"} or
                ordinary != {
                    "outcome": "PROVED",
                    "profile": "BasedRingProfile@v1",
                    "checker": "prototype-based-ring-checker@v0",
                    "predicate": None,
                    "detail": "all BasedRingProfile@v1 predicates hold",
                }):
            raise NativeContextRejected(
                "admitted N-validity ordinary result is not exact positive "
                "evidence")
        if (
                not isinstance(independent, dict) or
                set(independent) != {
                    "schema", "checker", "outcome", "predicate", "witness"} or
                independent != {
                    "schema": "atlas-n-independent-based-ring-replay@v1",
                    "checker": (
                        "independent-dense-left-regular-based-ring-replay@v1"),
                    "outcome": "PROVED",
                    "predicate": None,
                    "witness": {},
                }):
            raise NativeContextRejected(
                "admitted N-validity independent result is not exact positive "
                "evidence")
        if (
                payload["schema"] != BASED_RING.N_VALIDITY_SCHEMA or
                payload["authority"] != BASED_RING.CANDIDATE_AUTHORITY or
                payload["profile"] != "BasedRingProfile@v1" or
                payload["outcome"] != "PROVED_VALID" or
                payload["semantic_subject_present"] is not False or
                payload["canonicalization_premise_present"] is not False or
                payload["released_authority"] is not False or
                payload["product_authority"] is not False):
            raise NativeContextRejected(
                "admitted N-validity proposition crossed its exact positive "
                "candidate boundary")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected(
            "admitted N-validity proposition is invalid") from exc
    return identity


def validate_subject_record(document):
    try:
        identity = ATLAS_CONTEXT._typed_document(
            document, SUBJECT_RECORD_SCHEMA, "support_record_id",
            ATLAS_CONTEXT._SUBJECT_RECORD_PROFILE)
        if ATLAS_CONTEXT._support_identity(identity) != (
                "scientific_subject_resolution_record"):
            raise NativeContextRejected("subject record has the wrong kind")
        _atlas_runtime_from_record(identity, "subject record")
        logical_n = _logical_n_from_subject(identity)
        based_ring = _based_ring_from_subject(identity)
        payload = identity["payload"]
        propositions = payload["propositions"]
        if (
                not isinstance(propositions, list) or
                len(propositions) != 2 or
                any(
                    not isinstance(row, dict) or
                    set(row) != {"role", "proposition"}
                    for row in propositions) or
                [row["role"] for row in propositions] != [
                    "based_ring_canonical_identity",
                    "n_based_ring_validity_v2"]):
            raise NativeContextRejected(
                "subject record has invalid proposition accounting")
        canonical = ATLAS_CONTEXT._reference_identity(
            propositions[0]["proposition"],
            "subject canonical proposition")
        n_validity = ATLAS_CONTEXT._reference_identity(
            propositions[1]["proposition"], "subject N validity")
        _validate_admitted_positive_n_validity_proposition(n_validity)
        _same(
            n_validity["payload"]["logical_presentation"], logical_n,
            "subject N validity/logical N")
        evidence_package = ATLAS_CONTEXT._reference_identity(
            payload["evidence_package"], "subject evidence package")
        replays = payload["evidence_replay_results"]
        if not isinstance(replays, list) or len(replays) != 1:
            raise NativeContextRejected(
                "subject record has invalid E3 accounting")
        e3 = ATLAS_CONTEXT._reference_identity(
            replays[0], "subject E3 result")
        canonical_payload, _context_material = (
            _validate_canonical_evidence_bundle(
                logical_n, canonical, evidence_package, e3))
        expected_subject = CI.mint_identity(
            K2.BASED_RING_DOMAIN, "BR", canonical_payload)
        K2.validate_based_ring_identity(expected_subject)
        _same(
            based_ring, expected_subject,
            "subject record/canonical based ring")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected("Atlas subject record is invalid") from exc
    return document


def loads_subject_record(raw):
    return validate_subject_record(_loads_exact(raw))


def subject_record_reference(document):
    validate_subject_record(document)
    return _reference(document, "support_record_id", SUBJECT_RECORD_SCHEMA)


def subject_record_occurrences(document):
    validate_subject_record(document)
    identity = document["canonical_identity"]
    logical_n = _logical_n_from_subject(identity)
    based_ring = _based_ring_from_subject(identity)
    return (
        _occurrence(
            "logical_n", "logical-n",
            _identity_reference(logical_n, C6.N_LOGICAL_SCHEMA, "logical N")),
        _occurrence(
            "based_ring_subject", "based-ring-subject",
            COMPACT._based_ring_reference(based_ring)),
    )


def _relation_projection(document):
    validate_relation_record(document)
    identity = document["canonical_identity"]
    payload = identity["payload"]
    try:
        subject = ATLAS_CONTEXT._reference_identity(
            payload["support_dependencies"][0],
            "relation subject dependency")
        logical_n = ATLAS_CONTEXT._reference_identity(
            payload["primary_artifact"], "relation logical N")
        based_ring = ATLAS_CONTEXT._reference_identity(
            payload["subject"], "relation based ring")
        context = ATLAS_CONTEXT._reference_identity(
            payload["artifact"], "relation equivalence context")
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "relation record projection is invalid") from exc
    return subject, logical_n, based_ring, context


def validate_relation_record(document):
    try:
        identity = ATLAS_CONTEXT._typed_document(
            document, RELATION_RECORD_SCHEMA, "support_record_id",
            ATLAS_CONTEXT._RELATION_RECORD_PROFILE)
        if ATLAS_CONTEXT._support_identity(identity) != (
                "scientific_artifact_relation_record"):
            raise NativeContextRejected("relation record has the wrong kind")
        _atlas_runtime_from_record(identity, "relation record")
        payload = identity["payload"]
        if len(payload["support_dependencies"]) != 1:
            raise NativeContextRejected(
                "relation record does not have exactly one subject support")
        subject = ATLAS_CONTEXT._reference_identity(
            payload["support_dependencies"][0],
            "relation subject dependency")
        if ATLAS_CONTEXT._support_identity(subject) != (
                "scientific_subject_resolution_record"):
            raise NativeContextRejected(
                "relation dependency is not subject support")
        logical_n = ATLAS_CONTEXT._reference_identity(
            payload["primary_artifact"], "relation logical N")
        N_ARTIFACT.validate_logical_presentation_identity(logical_n)
        based_ring = ATLAS_CONTEXT._reference_identity(
            payload["subject"], "relation based ring")
        K2.validate_based_ring_identity(based_ring)
        context = ATLAS_CONTEXT._reference_identity(
            payload["artifact"], "relation equivalence context")
        validate_equivalence_context(context)
        _same(
            _logical_n_from_subject(subject), logical_n,
            "relation/subject logical N")
        _same(
            _based_ring_from_subject(subject), based_ring,
            "relation/subject based ring")
        _same(
            context["payload"]["logical_presentation"], logical_n,
            "relation/context logical N")
        propositions = payload["propositions"]
        if (
                not isinstance(propositions, list) or
                len(propositions) != 1 or
                not isinstance(propositions[0], dict) or
                set(propositions[0]) != {"role", "proposition"} or
                propositions[0]["role"] !=
                    "based_ring_canonical_identity"):
            raise NativeContextRejected(
                "relation record has invalid proposition accounting")
        _same(
            ATLAS_CONTEXT._reference_identity(
                propositions[0]["proposition"],
                "relation canonical proposition"),
            context["payload"]["canonical_proposition"],
            "relation/context canonical proposition")
        _same(
            ATLAS_CONTEXT._reference_identity(
                payload["evidence_package"],
                "relation evidence package"),
            context["payload"]["evidence_package"],
            "relation/context evidence package")
        replays = payload["evidence_replay_results"]
        if not isinstance(replays, list) or len(replays) != 1:
            raise NativeContextRejected(
                "relation record has invalid E3 accounting")
        _same(
            ATLAS_CONTEXT._reference_identity(
                replays[0], "relation E3 result"),
            context["payload"]["evidence_replay_result"],
            "relation/context E3 result")
        endpoints = payload["endpoints"]
        if (
                not isinstance(endpoints, dict) or
                set(endpoints) != {
                    "logical_presentation", "based_ring_subject"}):
            raise NativeContextRejected(
                "relation record has invalid endpoint accounting")
        _same(
            ATLAS_CONTEXT._reference_identity(
                endpoints["logical_presentation"],
                "relation logical endpoint"),
            logical_n, "relation logical endpoint")
        _same(
            ATLAS_CONTEXT._reference_identity(
                endpoints["based_ring_subject"],
                "relation based-ring endpoint"),
            based_ring, "relation based-ring endpoint")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected("Atlas relation record is invalid") from exc
    return document


def loads_relation_record(raw):
    return validate_relation_record(_loads_exact(raw))


def relation_record_reference(document):
    validate_relation_record(document)
    return _reference(document, "support_record_id", RELATION_RECORD_SCHEMA)


def relation_record_occurrences(document):
    subject, logical_n, based_ring, context = _relation_projection(document)
    subject_document = _subject_document(subject)
    return (
        _occurrence(
            "n_subject_support", "n-subject-support",
            subject_record_reference(subject_document)),
        _occurrence(
            "logical_n", "logical-n",
            _identity_reference(logical_n, C6.N_LOGICAL_SCHEMA, "logical N")),
        _occurrence(
            "based_ring_subject", "based-ring-subject",
            COMPACT._based_ring_reference(based_ring)),
        _occurrence(
            "equivalence_context", "equivalence-context",
            equivalence_context_reference(context)),
    )


def validate_equivalence_context(identity):
    try:
        ATLAS_CONTEXT._validate_registered_identity(
            ATLAS_CONTEXT._CONTEXT_PROFILE, identity)
        payload = identity["payload"]
        required = {
            "schema", "authority", "logical_presentation",
            "canonical_proposition", "canonical_payload", "selector",
            "canonical_to_source_labels", "automorphism_representation",
            "canonical_label_image_permutations", "evidence_package",
            "evidence_replay_result", "required_for_n_subject",
            "required_for_complete_f_or_fr_quotient",
            "released_authority", "product_authority",
        }
        if (
                not isinstance(payload, dict) or set(payload) != required or
                payload["schema"] != BASED_RING.EQUIVALENCE_CONTEXT_SCHEMA or
                payload["authority"] != BASED_RING.CANDIDATE_AUTHORITY or
                payload["required_for_n_subject"] is not False or
                payload["required_for_complete_f_or_fr_quotient"] is not
                    True or
                payload["released_authority"] is not False or
                payload["product_authority"] is not False):
            raise NativeContextRejected(
                "Atlas equivalence context crossed its candidate boundary")
        logical_n = payload["logical_presentation"]
        N_ARTIFACT.validate_logical_presentation_identity(logical_n)
        canonical_payload, normalized_context = (
            _validate_canonical_evidence_bundle(
                logical_n, payload["canonical_proposition"],
                payload["evidence_package"],
                payload["evidence_replay_result"]))
        _same_value(
            payload["canonical_payload"], canonical_payload,
            "context/canonical proposition payload")
        context_material = {
            "selector": payload["selector"],
            "canonical_to_source_labels":
                payload["canonical_to_source_labels"],
            "automorphism_representation":
                payload["automorphism_representation"],
            "canonical_label_image_permutations":
                payload["canonical_label_image_permutations"],
        }
        _same_value(
            context_material, normalized_context,
            "context/E3 normalized equivalence context")

        # The candidate and proposal envelopes have different registered
        # identity domains.  Project only their common mathematical material
        # into the established validator; the projected identity is never
        # stored or granted any authority.
        projected_payload = {
            "schema": CANON.EQUIVALENCE_CONTEXT_SCHEMA,
            "authority": CANON.PROPOSAL_AUTHORITY,
            "logical_presentation": _copy_exact(logical_n),
            "canonical_payload": _copy_exact(canonical_payload),
            **_copy_exact(context_material),
            "required_for_n_subject": False,
            "required_for_complete_f_or_fr_quotient": True,
            "released_authority": False,
            "product_authority": False,
        }
        projected = CI.mint_identity(
            CANON._EQUIVALENCE_CONTEXT_DOMAIN, "EC", projected_payload)
        CANON.validate_equivalence_context_envelope(projected)
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected(
            "Atlas equivalence context is invalid") from exc
    return identity


def loads_equivalence_context(raw):
    return validate_equivalence_context(_loads_exact(raw))


def equivalence_context_reference(identity):
    validate_equivalence_context(identity)
    return _identity_reference(
        identity, EQUIVALENCE_CONTEXT_SCHEMA, "equivalence context")


def equivalence_context_occurrences(identity):
    validate_equivalence_context(identity)
    logical_n = identity["payload"]["logical_presentation"]
    return (_occurrence(
        "logical_n", "logical-n",
        _identity_reference(logical_n, C6.N_LOGICAL_SCHEMA, "logical N")),)


def _receipt_identity(document):
    try:
        return ATLAS_CONTEXT._typed_document(
            document, ADMISSION_RECEIPT_SCHEMA, "receipt_id",
            ATLAS_CONTEXT._RECEIPT_PROFILE)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "Atlas admission receipt is invalid") from exc


def validate_admission_receipt(document):
    identity = _receipt_identity(document)
    try:
        record = ATLAS_CONTEXT._receipt_record(identity)
        _atlas_runtime_from_record(record, "admitted record")
        receipt_runtime = ATLAS_CONTEXT._reference_identity(
            identity["payload"]["runtime_contract"], "receipt runtime")
        _same(
            receipt_runtime,
            ATLAS_CONTEXT._reference_identity(
                record["payload"]["runtime_contract"], "record runtime"),
            "receipt/record runtime")
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected(
            "Atlas admission receipt does not replay") from exc
    return document


def loads_admission_receipt(raw):
    return validate_admission_receipt(_loads_exact(raw))


def admission_receipt_reference(document):
    validate_admission_receipt(document)
    return _reference(document, "receipt_id", ADMISSION_RECEIPT_SCHEMA)


def admission_receipt_occurrences(document):
    identity = _receipt_identity(document)
    record = ATLAS_CONTEXT._receipt_record(identity)
    record_document = _support_document(record)
    return (_occurrence(
        "admitted_record", "admitted-record",
        (subject_record_reference(record_document)
         if record_document["schema"] == SUBJECT_RECORD_SCHEMA
         else relation_record_reference(record_document))),)


def _manifest_identity(document):
    try:
        return ATLAS_CONTEXT._typed_document(
            document, ADMISSION_MANIFEST_SCHEMA, "manifest_id",
            ATLAS_CONTEXT._MANIFEST_PROFILE)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "Atlas admission manifest is invalid") from exc


def _validate_manifest_projection(document):
    identity = _manifest_identity(document)
    body = identity["payload"]
    required = {
        "schema", "activation", "runtime_contract", "lineage_status",
        "extends", "admission_receipts", "record_count",
        "record_kind_counts", "dependency_edge_index",
        "receipt_accounting_sha256", "dependency_accounting_sha256",
        "released_admission_established", "product_authority",
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body["schema"] !=
                "scientific-record-admission-manifest-body@v1" or
            body["activation"] != "release-candidate" or
            body["lineage_status"] !=
                "single-revision-candidate-state-lineage-deferred" or
            body["extends"] != [] or
            body["released_admission_established"] is not False or
            body["product_authority"] is not False):
        raise NativeContextRejected(
            "Atlas admission manifest crossed its fixed boundary")
    references = body["admission_receipts"]
    if (
            not isinstance(references, list) or
            references != sorted(references, key=CI.canonical_json) or
            len({CI.canonical_json(row) for row in references}) !=
                len(references)):
        raise NativeContextRejected(
            "Atlas admission receipts are not canonically accounted")
    receipts = {}
    records = {}
    kinds = {}
    for reference in references:
        try:
            receipt = ATLAS_CONTEXT._reference_identity(
                reference, "manifest receipt")
            ATLAS_CONTEXT._validate_registered_identity(
                ATLAS_CONTEXT._RECEIPT_PROFILE, receipt)
            receipt_document = _receipt_document(receipt)
            validate_admission_receipt(receipt_document)
            record = ATLAS_CONTEXT._receipt_record(receipt)
            kind = ATLAS_CONTEXT._support_identity(record)
        except (KeyError, TypeError, ValueError) as exc:
            if isinstance(exc, NativeContextRejected):
                raise
            raise NativeContextRejected(
                "Atlas manifest receipt is invalid") from exc
        if receipt["id"] in receipts or record["id"] in records:
            raise NativeContextRejected(
                "Atlas manifest repeats a receipt or record")
        receipts[receipt["id"]] = receipt_document
        records[record["id"]] = record
        kinds[kind] = kinds.get(kind, 0) + 1

    def dependencies(record):
        return [
            ("support_dependency", ATLAS_CONTEXT._reference_identity(
                reference, "manifest support dependency"))
            for reference in record["payload"]["support_dependencies"]]

    try:
        edges = RECORD_ENGINE.build_dependency_edges(
            records, dependencies,
            edge_schema="scientific-record-dependency-edge@v1",
            dependency_field="dependency_record",
            dependent_field="dependent_record")
        RECORD_ENGINE.validate_acyclic(
            records, edges,
            dependency_field="dependency_record",
            dependent_field="dependent_record")
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "Atlas admission manifest dependency graph is invalid") from exc
    counts = [
        {"record_kind": kind, "count": kinds[kind]}
        for kind in sorted(kinds)]
    if (
            body["record_count"] != len(records) or
            body["record_kind_counts"] != counts or
            body["dependency_edge_index"] != edges or
            body["receipt_accounting_sha256"] !=
                RECORD_ENGINE.accounting_sha256(references) or
            body["dependency_accounting_sha256"] !=
                RECORD_ENGINE.accounting_sha256(edges)):
        raise NativeContextRejected(
            "Atlas admission manifest accounting changed")
    manifest_runtime = ATLAS_CONTEXT._reference_identity(
        body["runtime_contract"], "manifest runtime")
    ATLAS_RUNTIME.validate_runtime_contract_identity(manifest_runtime)
    expected_runtime = ATLAS_RUNTIME.runtime_contract_identity()
    _same(manifest_runtime, expected_runtime, "manifest fixed runtime")
    for record in records.values():
        _same(
            ATLAS_CONTEXT._reference_identity(
                record["payload"]["runtime_contract"], "record runtime"),
            manifest_runtime, "manifest/record runtime")
    for receipt_document in receipts.values():
        receipt = receipt_document["canonical_identity"]
        _same(
            ATLAS_CONTEXT._reference_identity(
                receipt["payload"]["runtime_contract"], "receipt runtime"),
            manifest_runtime, "manifest/receipt runtime")
    return {
        "identity": identity,
        "receipts": receipts,
        "records": records,
        "edges": edges,
        "runtime": manifest_runtime,
    }


def validate_admission_manifest(document):
    _validate_manifest_projection(document)
    return document


def loads_admission_manifest(raw):
    return validate_admission_manifest(_loads_exact(raw))


def admission_manifest_reference(document):
    validate_admission_manifest(document)
    return _reference(document, "manifest_id", ADMISSION_MANIFEST_SCHEMA)


def admission_manifest_occurrences(document):
    projection = _validate_manifest_projection(document)
    return tuple(
        _occurrence(
            "admission_receipt", "admission-receipt-%08d" % index,
            admission_receipt_reference(projection["receipts"][receipt_id]))
        for index, receipt_id in enumerate(sorted(projection["receipts"])))


def validate_runtime(document):
    _schema_validate(document)
    if document.get("schema") != RUNTIME_SCHEMA:
        raise NativeContextRejected("native runtime has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "base_assurance_runtime_contract",
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "exact_source_bytes_required", "caller_selected_callbacks",
        "category_algebra_recomputed", *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            set(body) != required or
            body["activation"] != "release-candidate" or
            body["authority"] != RUNTIME_AUTHORITY or
            body["profile_registry"].get("schema") !=
                CLOSURE.PROFILE_REGISTRY_SCHEMA or
            body["profile_registry"].get("registry_id") not in
                ACCEPTED_PROFILE_REGISTRY_IDS or
            set(body["profile_registry"]) != {"schema", "registry_id"} or
            body["exact_source_bytes_required"] is not True or
            body["caller_selected_callbacks"] is not False or
            body["category_algebra_recomputed"] is not False):
        raise NativeContextRejected(
            "native runtime crossed its fixed boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["base_assurance_runtime_contract"], ASSURANCE.RUNTIME_SCHEMA,
        "native runtime assurance base", media_type="application/json")
    _validate_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "native runtime effective component registry",
        media_type="application/json")
    try:
        CI.validate_identity(
            body["profile_component_binding"], expected_namespace="VC")
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "native runtime component binding is invalid") from exc
    components = body["components"]
    if (
            not isinstance(components, list) or not components or
            components != sorted(
                components, key=lambda row: row["logical_name"]) or
            len({row["logical_name"] for row in components}) !=
                len(components)):
        raise NativeContextRejected(
            "native runtime source list is not canonical")
    for row in components:
        _validate_reference(
            row["artifact"], _SOURCE_PROFILES,
            "native runtime source component")
    expected = _content_id(
        _RUNTIME_PREFIX, _RUNTIME_TAG, body)
    if document["runtime_id"] != expected:
        raise NativeContextRejected(
            "native runtime ID does not bind its body")
    return document


def loads_runtime(raw):
    return validate_runtime(_loads_exact(raw))


def runtime_reference(document):
    validate_runtime(document)
    return _reference(document, "runtime_id", RUNTIME_SCHEMA)


def runtime_occurrences(document):
    validate_runtime(document)
    body = document["body"]
    rows = [
        _occurrence(
            "base_assurance_runtime", "base-assurance-runtime",
            body["base_assurance_runtime_contract"]),
        _occurrence(
            "effective_component_registry", "effective-component-registry",
            body["effective_component_registry"]),
    ]
    rows.extend(
        _occurrence(
            "native_profile_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(rows)


def _validate_content_document(
        document, schema, id_field, prefix, tag, authority):
    _schema_validate(document)
    if document.get("schema") != schema:
        raise NativeContextRejected(
            "native content document has the wrong schema")
    body = document["body"]
    if (
            body.get("activation") != "proposal-only" or
            body.get("authority") != authority):
        raise NativeContextRejected(
            "native content document crossed its fixed scope")
    _validate_no_authority(body)
    expected = _content_id(prefix, tag, body)
    if document[id_field] != expected:
        raise NativeContextRejected(
            "native content document ID does not bind its body")
    return body


def validate_n_support(document):
    body = _validate_content_document(
        document, N_SUPPORT_SCHEMA, "n_support_id", _N_SUPPORT_PREFIX,
        _N_SUPPORT_TAG, N_SUPPORT_AUTHORITY)
    if (
            body["n_subject_support_admitted_candidate"] is not True or
            body["equivalence_context_consumed"] is not False or
            body["complete_support_accounting"] is not True):
        raise NativeContextRejected(
            "native N support crossed its scientific boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("logical_n", C6.N_LOGICAL_SCHEMA),
            ("based_ring_subject", COMPACT.BASED_RING_IDENTITY_SCHEMA),
            ("subject_record", SUBJECT_RECORD_SCHEMA),
            ("subject_admission_receipt", ADMISSION_RECEIPT_SCHEMA),
            ("subject_admission_manifest", ADMISSION_MANIFEST_SCHEMA)):
        _validate_reference(body[field], profile, "native N " + field)
    return document


def loads_n_support(raw):
    return validate_n_support(_loads_exact(raw))


def n_support_reference(document):
    validate_n_support(document)
    return _reference(document, "n_support_id", N_SUPPORT_SCHEMA)


def n_support_occurrences(document):
    validate_n_support(document)
    body = document["body"]
    return tuple(
        _occurrence(role, occurrence, body[field])
        for field, role, occurrence in (
            ("runtime_contract", "native_runtime", "native-runtime"),
            ("logical_n", "logical_n", "logical-n"),
            ("based_ring_subject", "based_ring_subject", "based-ring-subject"),
            ("subject_record", "n_subject_record", "n-subject-record"),
            ("subject_admission_receipt", "subject_admission_receipt",
             "subject-admission-receipt"),
            ("subject_admission_manifest", "subject_admission_manifest",
             "subject-admission-manifest"),
        ))


def validate_context_support(document):
    body = _validate_content_document(
        document, CONTEXT_SUPPORT_SCHEMA, "context_support_id",
        _CONTEXT_SUPPORT_PREFIX, _CONTEXT_SUPPORT_TAG,
        CONTEXT_SUPPORT_AUTHORITY)
    if (
            body["complete_automorphism_action_consumed"] is not True or
            body["context_is_category_identity"] is not False or
            body["complete_support_accounting"] is not True):
        raise NativeContextRejected(
            "native context support crossed its scientific boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("native_n_support", N_SUPPORT_SCHEMA),
            ("context_relation_record", RELATION_RECORD_SCHEMA),
            ("equivalence_context", EQUIVALENCE_CONTEXT_SCHEMA),
            ("context_relation_admission_receipt", ADMISSION_RECEIPT_SCHEMA),
            ("context_admission_manifest", ADMISSION_MANIFEST_SCHEMA)):
        _validate_reference(body[field], profile, "native context " + field)
    return document


def loads_context_support(raw):
    return validate_context_support(_loads_exact(raw))


def context_support_reference(document):
    validate_context_support(document)
    return _reference(
        document, "context_support_id", CONTEXT_SUPPORT_SCHEMA)


def context_support_occurrences(document):
    validate_context_support(document)
    body = document["body"]
    return tuple(
        _occurrence(role, occurrence, body[field])
        for field, role, occurrence in (
            ("runtime_contract", "native_runtime", "native-runtime"),
            ("native_n_support", "native_n_support", "native-n-support"),
            ("context_relation_record", "context_relation_record",
             "context-relation-record"),
            ("equivalence_context", "equivalence_context",
             "equivalence-context"),
            ("context_relation_admission_receipt",
             "context_relation_admission_receipt",
             "context-relation-admission-receipt"),
            ("context_admission_manifest", "context_admission_manifest",
             "context-admission-manifest"),
        ))


def validate_claim_validation(document):
    body = _validate_content_document(
        document, CLAIM_VALIDATION_SCHEMA, "claim_validation_id",
        _CLAIM_VALIDATION_PREFIX, _CLAIM_VALIDATION_TAG,
        CLAIM_VALIDATION_AUTHORITY)
    level = body["level"]
    proposition = (
        "fusion_category" if level == "F" else "braided_fusion_category")
    if (
            body["claim_validation_profile"] !=
                _CLAIM_VALIDATION_PROFILES[level] or
            body["asserted_proposition"] != proposition or
            body["primary_claim_validated"] is not True or
            body["c6_assurance_consumed"] is not True or
            body["native_n_support_consumed"] is not True or
            body["native_equivalence_context_consumed"] is not True or
            body["candidate_admission_prerequisites_validated"] is not True or
            body["claim_validation_recomputed_category_algebra"] is not
                False or
            body["solution_family_exhaustion_computed"] is not False or
            body["global_quotient_computed"] is not False):
        raise NativeContextRejected(
            "resolved claim validation crossed its scientific boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("c6_assurance", ASSURANCE.ASSURANCE_SCHEMA),
            ("primary_claim", COMPACT.CLAIM_SCHEMA),
            ("semantic_subject", COMPACT.SEMANTIC_SUBJECT_SCHEMA),
            ("native_n_support", N_SUPPORT_SCHEMA),
            ("native_equivalence_context", CONTEXT_SUPPORT_SCHEMA)):
        _validate_reference(body[field], profile, "claim validation " + field)
    parent = body["fusion_claim_validation"]
    if level == "F":
        if parent is not None:
            raise NativeContextRejected(
                "F claim validation acquired a fusion parent")
    else:
        _validate_reference(
            parent, CLAIM_VALIDATION_SCHEMA,
            "R claim validation fusion parent")
    return document


def loads_claim_validation(raw):
    return validate_claim_validation(_loads_exact(raw))


def claim_validation_reference(document):
    validate_claim_validation(document)
    return _reference(
        document, "claim_validation_id", CLAIM_VALIDATION_SCHEMA)


def claim_validation_occurrences(document):
    validate_claim_validation(document)
    body = document["body"]
    rows = [
        _occurrence("native_runtime", "native-runtime",
                    body["runtime_contract"]),
        _occurrence("c6_assurance", "c6-assurance", body["c6_assurance"]),
        _occurrence("primary_claim", "primary-claim", body["primary_claim"]),
        _occurrence("semantic_subject", "semantic-subject",
                    body["semantic_subject"]),
        _occurrence("native_n_support", "native-n-support",
                    body["native_n_support"]),
        _occurrence("native_equivalence_context", "native-context",
                    body["native_equivalence_context"]),
    ]
    if body["fusion_claim_validation"] is not None:
        rows.append(_occurrence(
            "fusion_claim_validation", "fusion-claim-validation",
            body["fusion_claim_validation"]))
    return tuple(rows)


def _resolved_raw(resolved, reference, label):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise NativeContextRejected(label + " lacks a resolved closure")
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise NativeContextRejected(
                label + " reference differs from resolved evidence")
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, NativeContextRejected):
            raise
        raise NativeContextRejected(label + " is absent") from exc
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise NativeContextRejected(label + " bytes changed")
    return raw


def _load_reference(resolved, reference, loader, id_field, label):
    raw = _resolved_raw(resolved, reference, label)
    try:
        document = loader(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(label + " failed exact validation") from exc
    if document[id_field] != reference["artifact_id"]:
        raise NativeContextRejected(label + " internal identity changed")
    return document


def _load_identity(resolved, reference, loader, label):
    raw = _resolved_raw(resolved, reference, label)
    try:
        identity = loader(raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(label + " failed exact validation") from exc
    if identity["id"] != reference["artifact_id"]:
        raise NativeContextRejected(label + " internal identity changed")
    return identity


def _resolved_semantic_identity(document, resolved):
    """Reconstruct SP2 under the unchanged descriptor in a descendant graph."""
    COMPACT.validate_semantic_subject(document)
    reference = COMPACT.semantic_subject_reference(document)
    _resolved_raw(resolved, reference, "claim-validation semantic subject")
    body = document["body"]
    based_ring = _load_identity(
        resolved, body["based_ring_identity"],
        COMPACT.loads_based_ring_identity,
        "claim-validation semantic based ring")
    payload = {
        "schema": K2.SPINE_KEY_SCHEMA,
        "level": body["level"],
        "based_ring_identity": based_ring,
        "canonical_f_orbit_signature":
            body["canonical_f_orbit_signature"],
    }
    if body["level"] == "R":
        payload["canonical_joint_fr_orbit_signature"] = (
            body["canonical_joint_fr_orbit_signature"])
    expected = CI.mint_identity(
        K2.SPINE_DOMAINS[body["level"]], "SP", payload)
    if expected["id"] != body["original_identity_id"]:
        raise NativeContextRejected(
            "descendant semantic subject does not reconstruct SP2")
    return expected


def _require_native_registry(resolved):
    if (
            not isinstance(resolved, CLOSURE.ResolvedArtifactClosure) or
            resolved.manifest["body"]["profile_registry"]["artifact_id"] not in
                ACCEPTED_PROFILE_REGISTRY_IDS):
        raise NativeContextRejected(
            "native N/context evidence uses a different profile registry")


def validate_resolved_n_support(document, resolved):
    validate_n_support(document)
    _require_native_registry(resolved)
    reference = n_support_reference(document)
    _resolved_raw(resolved, reference, "resolved native N support")
    body = document["body"]
    runtime = _load_reference(
        resolved, body["runtime_contract"], loads_runtime, "runtime_id",
        "native N runtime")
    logical_n = _load_identity(
        resolved, body["logical_n"], C6_RECORDS.loads_n_logical,
        "native N logical presentation")
    based_ring = _load_identity(
        resolved, body["based_ring_subject"], COMPACT.loads_based_ring_identity,
        "native N based-ring subject")
    subject = _load_reference(
        resolved, body["subject_record"], loads_subject_record,
        "support_record_id", "native N subject record")
    receipt = _load_reference(
        resolved, body["subject_admission_receipt"],
        loads_admission_receipt, "receipt_id",
        "native N subject receipt")
    manifest = _load_reference(
        resolved, body["subject_admission_manifest"],
        loads_admission_manifest, "manifest_id",
        "native N subject manifest")
    subject_identity = subject["canonical_identity"]
    _same(_logical_n_from_subject(subject_identity), logical_n,
          "native N subject/logical N")
    _same(_based_ring_from_subject(subject_identity), based_ring,
          "native N subject/based ring")
    receipt_identity = receipt["canonical_identity"]
    _same(
        ATLAS_CONTEXT._receipt_record(receipt_identity), subject_identity,
        "native N receipt target")
    projection = _validate_manifest_projection(manifest)
    if (
            set(projection["receipts"]) != {receipt["receipt_id"]} or
            set(projection["records"]) != {subject["support_record_id"]} or
            projection["edges"] != []):
        raise NativeContextRejected(
            "native N manifest is not the exact subject-only closure")
    _same(
        projection["runtime"],
        ATLAS_CONTEXT._reference_identity(
            subject_identity["payload"]["runtime_contract"],
            "native N subject runtime"),
        "native N manifest/subject runtime")
    return {
        "runtime": runtime,
        "logical_n": logical_n,
        "based_ring": based_ring,
        "subject_record": subject,
        "subject_receipt": receipt,
        "subject_manifest": manifest,
    }


def validate_resolved_context_support(document, resolved):
    validate_context_support(document)
    _require_native_registry(resolved)
    _resolved_raw(
        resolved, context_support_reference(document),
        "resolved native context support")
    body = document["body"]
    runtime = _load_reference(
        resolved, body["runtime_contract"], loads_runtime, "runtime_id",
        "native context runtime")
    n_support = _load_reference(
        resolved, body["native_n_support"], loads_n_support, "n_support_id",
        "native context N support")
    n_projection = validate_resolved_n_support(n_support, resolved)
    if body["runtime_contract"] != n_support["body"]["runtime_contract"]:
        raise NativeContextRejected(
            "native context and N support use different runtimes")
    relation = _load_reference(
        resolved, body["context_relation_record"], loads_relation_record,
        "support_record_id", "native context relation record")
    context = _load_identity(
        resolved, body["equivalence_context"], loads_equivalence_context,
        "native equivalence context")
    receipt = _load_reference(
        resolved, body["context_relation_admission_receipt"],
        loads_admission_receipt, "receipt_id",
        "native context relation receipt")
    manifest = _load_reference(
        resolved, body["context_admission_manifest"],
        loads_admission_manifest, "manifest_id",
        "native context admission manifest")
    try:
        joined = ATLAS_CONTEXT._validate_context_support(
            relation, n_projection["subject_record"], context, receipt,
            manifest, logical_identity=n_projection["logical_n"])
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "native context exact admission join failed") from exc
    relation_identity, subject_identity, based_ring, receipt_identity, _ = joined
    _same(
        relation_identity, relation["canonical_identity"],
        "native context relation")
    _same(
        subject_identity,
        n_projection["subject_record"]["canonical_identity"],
        "native context N subject")
    _same(based_ring, n_projection["based_ring"],
          "native context based ring")
    _same(receipt_identity, receipt["canonical_identity"],
          "native context receipt")
    manifest_projection = _validate_manifest_projection(manifest)
    subject_receipt_id = n_projection["subject_receipt"]["receipt_id"]
    if subject_receipt_id not in manifest_projection["receipts"]:
        raise NativeContextRejected(
            "native context manifest omits the exact N-subject receipt")
    _same(
        context["payload"]["logical_presentation"],
        n_projection["logical_n"],
        "native equivalence-context logical N")
    if relation_identity["payload"]["artifact"]["id"] != context["id"]:
        raise NativeContextRejected(
            "native relation names a different equivalence context")
    return {
        "runtime": runtime,
        "n_support": n_support,
        "n_projection": n_projection,
        "relation_record": relation,
        "equivalence_context": context,
        "relation_receipt": receipt,
        "admission_manifest": manifest,
    }


def n_support_document(
        runtime, logical_n, based_ring, subject_record,
        subject_admission_receipt, subject_admission_manifest):
    validate_runtime(runtime)
    validate_subject_record(subject_record)
    validate_admission_receipt(subject_admission_receipt)
    validate_admission_manifest(subject_admission_manifest)
    N_ARTIFACT.validate_logical_presentation_identity(logical_n)
    K2.validate_based_ring_identity(based_ring)
    subject_identity = subject_record["canonical_identity"]
    _same(_logical_n_from_subject(subject_identity), logical_n,
          "native N construction logical N")
    _same(_based_ring_from_subject(subject_identity), based_ring,
          "native N construction based ring")
    receipt_identity = subject_admission_receipt["canonical_identity"]
    _same(
        ATLAS_CONTEXT._receipt_record(receipt_identity), subject_identity,
        "native N construction receipt")
    projection = _validate_manifest_projection(subject_admission_manifest)
    if (
            set(projection["receipts"]) != {
                subject_admission_receipt["receipt_id"]} or
            set(projection["records"]) != {
                subject_record["support_record_id"]} or
            projection["edges"] != []):
        raise NativeContextRejected(
            "native N construction requires a subject-only manifest")
    body = {
        "activation": "proposal-only",
        "authority": N_SUPPORT_AUTHORITY,
        "runtime_contract": runtime_reference(runtime),
        "logical_n": _identity_reference(
            logical_n, C6.N_LOGICAL_SCHEMA, "native logical N"),
        "based_ring_subject": COMPACT._based_ring_reference(based_ring),
        "subject_record": subject_record_reference(subject_record),
        "subject_admission_receipt": admission_receipt_reference(
            subject_admission_receipt),
        "subject_admission_manifest": admission_manifest_reference(
            subject_admission_manifest),
        "n_subject_support_admitted_candidate": True,
        "equivalence_context_consumed": False,
        "complete_support_accounting": True,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": N_SUPPORT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "n_support_id": _content_id(
            _N_SUPPORT_PREFIX, _N_SUPPORT_TAG, body),
        "body": body,
    }
    return validate_n_support(document)


def context_support_document(
        runtime, native_n_support, relation_record, equivalence_context,
        relation_admission_receipt, context_admission_manifest):
    validate_runtime(runtime)
    validate_n_support(native_n_support)
    validate_relation_record(relation_record)
    validate_equivalence_context(equivalence_context)
    validate_admission_receipt(relation_admission_receipt)
    validate_admission_manifest(context_admission_manifest)
    if native_n_support["body"]["runtime_contract"] != runtime_reference(runtime):
        raise NativeContextRejected(
            "native context construction changed runtime")
    relation_identity = relation_record["canonical_identity"]
    subject_identity = ATLAS_CONTEXT._reference_identity(
        relation_identity["payload"]["support_dependencies"][0],
        "native context relation subject")
    if subject_record_reference(_subject_document(subject_identity)) != (
            native_n_support["body"]["subject_record"]):
        raise NativeContextRejected(
            "native context construction changed N subject support")
    relation_context = ATLAS_CONTEXT._reference_identity(
        relation_identity["payload"]["artifact"],
        "native context relation artifact")
    if equivalence_context_reference(equivalence_context) != (
            equivalence_context_reference(relation_context)):
        raise NativeContextRejected(
            "native context construction changed equivalence context")
    receipt_identity = relation_admission_receipt["canonical_identity"]
    _same(
        ATLAS_CONTEXT._receipt_record(receipt_identity), relation_identity,
        "native context construction receipt")
    subject_record = _subject_document(subject_identity)
    logical_n = ATLAS_CONTEXT._reference_identity(
        relation_identity["payload"]["primary_artifact"],
        "native context construction logical N")
    try:
        ATLAS_CONTEXT._validate_context_support(
            relation_record, subject_record, equivalence_context,
            relation_admission_receipt, context_admission_manifest,
            logical_identity=logical_n)
    except (KeyError, TypeError, ValueError) as exc:
        raise NativeContextRejected(
            "native context construction join failed") from exc
    manifest_projection = _validate_manifest_projection(
        context_admission_manifest)
    subject_receipt_id = native_n_support["body"][
        "subject_admission_receipt"]["artifact_id"]
    if subject_receipt_id not in manifest_projection["receipts"]:
        raise NativeContextRejected(
            "native context construction manifest omits the N-subject receipt")
    _same(
        equivalence_context["payload"]["logical_presentation"], logical_n,
        "native context construction context/logical N")
    body = {
        "activation": "proposal-only",
        "authority": CONTEXT_SUPPORT_AUTHORITY,
        "runtime_contract": runtime_reference(runtime),
        "native_n_support": n_support_reference(native_n_support),
        "context_relation_record": relation_record_reference(relation_record),
        "equivalence_context": equivalence_context_reference(
            equivalence_context),
        "context_relation_admission_receipt": admission_receipt_reference(
            relation_admission_receipt),
        "context_admission_manifest": admission_manifest_reference(
            context_admission_manifest),
        "complete_automorphism_action_consumed": True,
        "context_is_category_identity": False,
        "complete_support_accounting": True,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": CONTEXT_SUPPORT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "context_support_id": _content_id(
            _CONTEXT_SUPPORT_PREFIX, _CONTEXT_SUPPORT_TAG, body),
        "body": body,
    }
    return validate_context_support(document)


def _logical_coordinate(assurance_body, level):
    rows = [
        row["presentation"] for row in assurance_body["logical_coordinates"]
        if row.get("level") == level]
    if len(rows) != 1:
        raise NativeContextRejected(
            "C6 assurance logical coordinate is not unique")
    return rows[0]


def _compare_native_to_compatibility(
        claim, support, semantic_subject, native_projection,
        assurance_resolved):
    claim_body = claim["body"]
    level = claim_body["level"]
    key_input = RECORDS._unpack_compatibility_root(
        claim_body["semantic_claim_key_compatibility_root"],
        assurance_resolved, RECORDS.CLAIM_KEY_INPUT_SCHEMA)
    RECORDS._validate_claim_key_input(key_input, level, semantic_subject)
    expected_key = CLAIM_COMPAT.claim_key(level, semantic_subject)
    if CI.canonical_bytes(key_input["claim_key"]) != CI.canonical_bytes(
            expected_key):
        raise NativeContextRejected(
            "native claim key differs from compatibility evidence")

    logical_n = native_projection["n_projection"]["logical_n"]
    context_document, _context_projection = RECORDS._unpack_context_root(
        support["body"]["context_compatibility_root"],
        assurance_resolved, logical_n)
    exact_pairs = (
        (context_document["subject_record"],
         native_projection["n_projection"]["subject_record"],
         "subject record"),
        (context_document["context_relation_record"],
         native_projection["relation_record"], "relation record"),
        (context_document["equivalence_context"],
         native_projection["equivalence_context"], "equivalence context"),
        (context_document["context_relation_admission_receipt"],
         native_projection["relation_receipt"], "relation receipt"),
        (context_document["context_admission_manifest"],
         native_projection["admission_manifest"], "admission manifest"),
    )
    for left, right, label in exact_pairs:
        if CI.canonical_bytes(left) != CI.canonical_bytes(right):
            raise NativeContextRejected(
                "native " + label + " differs from compatibility evidence")
    if level == "F":
        n_input = RECORDS._unpack_compatibility_root(
            claim_body["required_parent_claim"], assurance_resolved,
            RECORDS.N_PARENT_INPUT_SCHEMA)
        atlas_runtime = ATLAS_CONTEXT._reference_identity(
            native_projection["n_projection"]["subject_record"][
                "canonical_identity"]["payload"]["runtime_contract"],
            "native N Atlas runtime")
        expected_n_claim = CLAIM_COMPAT.build_n_claim(
            atlas_runtime,
            native_projection["n_projection"]["subject_record"])
        if CI.canonical_bytes(n_input["n_claim"]) != CI.canonical_bytes(
                expected_n_claim):
            raise NativeContextRejected(
                "native N parent differs from compatibility evidence")


def _join_claim_validation(
        assurance, native_n_support, native_context_support, resolved,
        runtime, *, fusion_validation=None):
    validate_claim_validation_inputs = (
        ASSURANCE.validate_assurance, validate_n_support,
        validate_context_support, validate_runtime)
    for validator, value in zip(
            validate_claim_validation_inputs,
            (assurance, native_n_support, native_context_support, runtime)):
        validator(value)
    assurance_body = assurance["body"]
    level = assurance_body["level"]
    claim = _load_reference(
        resolved, assurance_body["primary_claim"], COMPACT.loads_claim,
        "claim_id", "claim-validation primary claim")
    support = _load_reference(
        resolved, assurance_body["primary_support"], COMPACT.loads_support,
        "support_id", "claim-validation primary support")
    semantic_subject_document = _load_reference(
        resolved, assurance_body["semantic_subject"],
        COMPACT.loads_semantic_subject, "semantic_subject_id",
        "claim-validation semantic subject")
    semantic_subject = _resolved_semantic_identity(
        semantic_subject_document, resolved)
    n_projection = validate_resolved_n_support(native_n_support, resolved)
    context_projection = validate_resolved_context_support(
        native_context_support, resolved)
    if n_support_reference(native_n_support) != (
            native_context_support["body"]["native_n_support"]):
        raise NativeContextRejected(
            "claim validation changed native N/context parentage")
    if runtime_reference(runtime) != native_n_support["body"][
            "runtime_contract"] or runtime_reference(runtime) != (
                native_context_support["body"]["runtime_contract"]):
        raise NativeContextRejected(
            "claim validation changed native runtime")
    if runtime["body"]["base_assurance_runtime_contract"] != (
            assurance_body["assurance_runtime"]):
        raise NativeContextRejected(
            "claim-validation runtime names a different assurance runtime")
    if assurance_body["primary_claim"] != RECORDS.claim_reference(claim):
        raise NativeContextRejected(
            "claim validation changed its assured primary claim")
    if assurance_body["semantic_subject"] != (
            COMPACT.semantic_subject_reference(semantic_subject_document)):
        raise NativeContextRejected(
            "claim validation changed its semantic subject")
    if _logical_coordinate(assurance_body, "N") != (
            native_n_support["body"]["logical_n"]):
        raise NativeContextRejected(
            "claim validation changed the assured logical N")
    _same(
        n_projection["based_ring"],
        semantic_subject["payload"]["based_ring_identity"],
        "claim-validation based ring")
    _compare_native_to_compatibility(
        claim, support, semantic_subject, context_projection, resolved)

    if level == "F":
        if fusion_validation is not None:
            raise NativeContextRejected(
                "F claim validation received a fusion validation")
        fusion_reference = None
    else:
        if fusion_validation is None:
            raise NativeContextRejected(
                "R claim validation lacks its F validation")
        validate_claim_validation(fusion_validation)
        fusion_body = fusion_validation["body"]
        if (
                fusion_body["level"] != "F" or
                fusion_body["route"] != assurance_body["route"] or
                fusion_body["runtime_contract"] != runtime_reference(runtime) or
                fusion_body["native_n_support"] !=
                    n_support_reference(native_n_support) or
                fusion_body["native_equivalence_context"] !=
                    context_support_reference(native_context_support) or
                fusion_body["c6_assurance"] !=
                    assurance_body["fusion_assurance"] or
                fusion_body["primary_claim"] !=
                    claim["body"]["required_parent_claim"]):
            raise NativeContextRejected(
                "R claim validation changed its exact F parent chain")
        fusion_reference = claim_validation_reference(fusion_validation)

    body = {
        "activation": "proposal-only",
        "authority": CLAIM_VALIDATION_AUTHORITY,
        "route": assurance_body["route"],
        "level": level,
        "claim_validation_profile": _CLAIM_VALIDATION_PROFILES[level],
        "runtime_contract": runtime_reference(runtime),
        "c6_assurance": ASSURANCE.assurance_reference(assurance),
        "primary_claim": RECORDS.claim_reference(claim),
        "semantic_subject": COMPACT.semantic_subject_reference(
            semantic_subject_document),
        "native_n_support": n_support_reference(native_n_support),
        "native_equivalence_context": context_support_reference(
            native_context_support),
        "fusion_claim_validation": fusion_reference,
        "asserted_proposition": assurance_body["asserted_proposition"],
        "primary_claim_validated": True,
        "c6_assurance_consumed": True,
        "native_n_support_consumed": True,
        "native_equivalence_context_consumed": True,
        "candidate_admission_prerequisites_validated": True,
        "claim_validation_recomputed_category_algebra": False,
        "solution_family_exhaustion_computed": False,
        "global_quotient_computed": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": CLAIM_VALIDATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "claim_validation_id": _content_id(
            _CLAIM_VALIDATION_PREFIX, _CLAIM_VALIDATION_TAG, body),
        "body": body,
    }
    return validate_claim_validation(document)


_SESSION_FACTORY_TOKEN = object()


class NativeClaimValidationSession:
    """One source-bound transaction over native 49 and 58 closures."""

    __slots__ = (
        "_assurance_resolved", "_native_resolved", "_runtime_raw", "_used")

    def __init__(
            self, assurance_resolved, native_resolved, runtime_capability,
            *, _factory_token=None):
        if _factory_token is not _SESSION_FACTORY_TOKEN:
            raise NativeContextRejected(
                "native claim-validation session lacks its validated factory")
        if not isinstance(runtime_capability, ValidatedNativeContextRuntime):
            raise NativeContextRejected(
                "claim-validation lacks its source-bound runtime capability")
        runtime_document = loads_runtime(runtime_capability._raw)
        current = runtime_document["body"]["profile_registry"][
            "registry_id"] == CURRENT_COMBINED_PROFILE_REGISTRY_ID
        expected_assurance = (
            ASSURANCE.CURRENT_COMBINED_PROFILE_REGISTRY_ID if current else
            ASSURANCE.COMBINED_PROFILE_REGISTRY_ID)
        expected_native = (
            CURRENT_COMBINED_PROFILE_REGISTRY_ID if current else
            COMBINED_PROFILE_REGISTRY_ID)
        if (
                not isinstance(assurance_resolved,
                               CLOSURE.ResolvedArtifactClosure) or
                assurance_resolved.manifest["body"]["profile_registry"][
                    "artifact_id"] != expected_assurance):
            raise NativeContextRejected(
                "claim-validation assurance evidence is not native 49-profile")
        _require_native_registry(native_resolved)
        if native_resolved.manifest["body"]["profile_registry"][
                "artifact_id"] != expected_native:
            raise NativeContextRejected(
                "claim-validation native evidence mixes provenance modes")
        self._assurance_resolved = assurance_resolved
        self._native_resolved = native_resolved
        self._runtime_raw = runtime_capability._raw
        self._used = False

    def __reduce__(self):
        raise TypeError("native claim-validation sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("native claim-validation sessions are process-local")

    def build_validations(
            self, f_assurance, r_assurance, native_n_support,
            native_context_support):
        if self._used:
            raise NativeContextRejected(
                "claim-validation session cannot cross transactions")
        self._used = True
        ASSURANCE.validate_resolved_assurance(
            f_assurance, self._assurance_resolved)
        ASSURANCE.validate_resolved_assurance(
            r_assurance, self._assurance_resolved)
        for assurance in (f_assurance, r_assurance):
            reference = ASSURANCE.assurance_reference(assurance)
            if _resolved_raw(
                    self._assurance_resolved, reference,
                    "native 49 assurance") != _resolved_raw(
                        self._native_resolved, reference,
                        "descendant assurance bytes"):
                raise NativeContextRejected(
                    "claim-validation assurance bytes differ across closures")
        validate_resolved_n_support(native_n_support, self._native_resolved)
        validate_resolved_context_support(
            native_context_support, self._native_resolved)
        runtime = loads_runtime(self._runtime_raw)
        fusion = _join_claim_validation(
            f_assurance, native_n_support, native_context_support,
            self._native_resolved, runtime)
        braided = _join_claim_validation(
            r_assurance, native_n_support, native_context_support,
            self._native_resolved, runtime, fusion_validation=fusion)
        return fusion, braided


def open_claim_validation_session(
        assurance_resolved, native_resolved, *, runtime_capability):
    return NativeClaimValidationSession(
        assurance_resolved, native_resolved, runtime_capability,
        _factory_token=_SESSION_FACTORY_TOKEN)


def _validate_descendant_assurance(
        document, resolved, _active=None, _validated=None):
    """Replay the unchanged 49-profile assurance joins in the 58 descendant."""
    ASSURANCE.validate_assurance(document)
    _require_native_registry(resolved)
    _resolved_raw(
        resolved, ASSURANCE.assurance_reference(document),
        "descendant C6 assurance")
    active = set() if _active is None else _active
    validated = set() if _validated is None else _validated
    assurance_id = document["assurance_id"]
    if assurance_id in validated:
        return document
    if assurance_id in active:
        raise NativeContextRejected(
            "descendant C6 assurance parent cycle detected")
    active.add(assurance_id)
    try:
        body = document["body"]
        runtime = _load_reference(
            resolved, body["assurance_runtime"], ASSURANCE.loads_runtime,
            "runtime_id", "descendant C6 assurance runtime")
        claim = _load_reference(
            resolved, body["primary_claim"], COMPACT.loads_claim,
            "claim_id", "descendant C6 assurance claim")
        wrapper = _load_reference(
            resolved, body["c6_wrapper"], C6_RECORDS.loads_wrapper,
            "c6_receipt_id", "descendant C6 assurance wrapper")
        C6_RECORDS.validate_resolved_wrapper(wrapper, resolved)
        fusion = None
        if body["fusion_assurance"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_assurance"],
                ASSURANCE.loads_assurance, "assurance_id",
                "descendant C6 assurance F parent")
            _validate_descendant_assurance(
                fusion, resolved, active, validated)
        expected = ASSURANCE._join_projection(
            claim, wrapper, resolved, resolved, runtime,
            fusion_assurance=fusion)
        if expected != document:
            raise NativeContextRejected(
                "descendant C6 assurance differs from its exact joins")
        validated.add(assurance_id)
    finally:
        active.remove(assurance_id)
    return document


def validate_resolved_claim_validation(
        document, resolved, _active=None, _assurance_active=None,
        _assurance_validated=None):
    validate_claim_validation(document)
    _require_native_registry(resolved)
    _resolved_raw(
        resolved, claim_validation_reference(document),
        "resolved claim validation")
    body = document["body"]
    runtime = _load_reference(
        resolved, body["runtime_contract"], loads_runtime, "runtime_id",
        "resolved claim-validation runtime")
    assurance = _load_reference(
        resolved, body["c6_assurance"], ASSURANCE.loads_assurance,
        "assurance_id", "resolved C6 assurance")
    assurance_active = (
        set() if _assurance_active is None else _assurance_active)
    assurance_validated = (
        set() if _assurance_validated is None else _assurance_validated)
    _validate_descendant_assurance(
        assurance, resolved, assurance_active, assurance_validated)
    n_support = _load_reference(
        resolved, body["native_n_support"], loads_n_support, "n_support_id",
        "resolved native N support")
    context_support = _load_reference(
        resolved, body["native_equivalence_context"],
        loads_context_support, "context_support_id",
        "resolved native equivalence context")
    active = set() if _active is None else _active
    validation_id = document["claim_validation_id"]
    if validation_id in active:
        raise NativeContextRejected("claim-validation parent cycle detected")
    active.add(validation_id)
    try:
        fusion = None
        if body["fusion_claim_validation"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_claim_validation"],
                loads_claim_validation, "claim_validation_id",
                "resolved F claim validation")
            validate_resolved_claim_validation(
                fusion, resolved, active, assurance_active,
                assurance_validated)
        expected = _join_claim_validation(
            assurance, n_support, context_support, resolved, runtime,
            fusion_validation=fusion)
        if expected != document:
            raise NativeContextRejected(
                "resolved claim validation differs from its exact joins")
    finally:
        active.remove(validation_id)
    return document


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-native-n-context-claim-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def overlay_artifact_profiles():
    return (
        _profile(
            SUBJECT_RECORD_SCHEMA, (
                ("based_ring_subject", (COMPACT.BASED_RING_IDENTITY_SCHEMA,)),
                ("logical_n", (C6.N_LOGICAL_SCHEMA,)),
            ), loads_subject_record, subject_record_occurrences,
            "atlas-subject-record-exact-identity@v1"),
        _profile(
            RELATION_RECORD_SCHEMA, (
                ("based_ring_subject", (COMPACT.BASED_RING_IDENTITY_SCHEMA,)),
                ("equivalence_context", (EQUIVALENCE_CONTEXT_SCHEMA,)),
                ("logical_n", (C6.N_LOGICAL_SCHEMA,)),
                ("n_subject_support", (SUBJECT_RECORD_SCHEMA,)),
            ), loads_relation_record, relation_record_occurrences,
            "atlas-relation-record-exact-identity@v1"),
        _profile(
            EQUIVALENCE_CONTEXT_SCHEMA, (
                ("logical_n", (C6.N_LOGICAL_SCHEMA,)),
            ), loads_equivalence_context, equivalence_context_occurrences,
            "atlas-equivalence-context-exact-identity@v1"),
        _profile(
            ADMISSION_RECEIPT_SCHEMA, (
                ("admitted_record", (
                    SUBJECT_RECORD_SCHEMA, RELATION_RECORD_SCHEMA)),
            ), loads_admission_receipt, admission_receipt_occurrences,
            "atlas-candidate-admission-receipt-exact-identity@v1"),
        _profile(
            ADMISSION_MANIFEST_SCHEMA, (
                ("admission_receipt", (ADMISSION_RECEIPT_SCHEMA,)),
            ), loads_admission_manifest, admission_manifest_occurrences,
            "atlas-candidate-admission-manifest-exact-identity@v1"),
        _profile(
            N_SUPPORT_SCHEMA, (
                ("based_ring_subject", (COMPACT.BASED_RING_IDENTITY_SCHEMA,)),
                ("logical_n", (C6.N_LOGICAL_SCHEMA,)),
                ("n_subject_record", (SUBJECT_RECORD_SCHEMA,)),
                ("native_runtime", (RUNTIME_SCHEMA,)),
                ("subject_admission_manifest", (ADMISSION_MANIFEST_SCHEMA,)),
                ("subject_admission_receipt", (ADMISSION_RECEIPT_SCHEMA,)),
            ), loads_n_support, n_support_occurrences,
            "native-compact-n-support-content-address@v1"),
        _profile(
            CONTEXT_SUPPORT_SCHEMA, (
                ("context_admission_manifest", (ADMISSION_MANIFEST_SCHEMA,)),
                ("context_relation_admission_receipt", (
                    ADMISSION_RECEIPT_SCHEMA,)),
                ("context_relation_record", (RELATION_RECORD_SCHEMA,)),
                ("equivalence_context", (EQUIVALENCE_CONTEXT_SCHEMA,)),
                ("native_n_support", (N_SUPPORT_SCHEMA,)),
                ("native_runtime", (RUNTIME_SCHEMA,)),
            ), loads_context_support, context_support_occurrences,
            "native-compact-equivalence-context-content-address@v1"),
        _profile(
            CLAIM_VALIDATION_SCHEMA, (
                ("c6_assurance", (ASSURANCE.ASSURANCE_SCHEMA,)),
                ("fusion_claim_validation", (CLAIM_VALIDATION_SCHEMA,)),
                ("native_equivalence_context", (CONTEXT_SUPPORT_SCHEMA,)),
                ("native_n_support", (N_SUPPORT_SCHEMA,)),
                ("native_runtime", (RUNTIME_SCHEMA,)),
                ("primary_claim", (COMPACT.CLAIM_SCHEMA,)),
                ("semantic_subject", (COMPACT.SEMANTIC_SUBJECT_SCHEMA,)),
            ), loads_claim_validation, claim_validation_occurrences,
            "resolved-claim-validation-content-address@v1"),
        _profile(
            RUNTIME_SCHEMA, (
                ("base_assurance_runtime", (ASSURANCE.RUNTIME_SCHEMA,)),
                ("effective_component_registry", (
                    "json-document-source@v1",)),
                ("native_profile_component", _SOURCE_PROFILES),
            ), loads_runtime, runtime_occurrences,
            "native-n-context-runtime-content-address@v1"),
    )


def _compile_unchecked():
    base = ASSURANCE.compile_successor_c6_assurance_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise NativeContextRejected(
            "native N/context overlay profile count changed")
    registry = CLOSURE.compile_candidate_profile_registry(
        (*base_profiles, *overlay))
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]}
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]}
    if any(combined_rows.get(schema) != row
           for schema, row in base_rows.items()):
        raise NativeContextRejected(
            "native N/context overlay changed the immutable 49-profile base")
    expected = {
        *base_rows,
        SUBJECT_RECORD_SCHEMA, RELATION_RECORD_SCHEMA,
        EQUIVALENCE_CONTEXT_SCHEMA, ADMISSION_RECEIPT_SCHEMA,
        ADMISSION_MANIFEST_SCHEMA, N_SUPPORT_SCHEMA, CONTEXT_SUPPORT_SCHEMA,
        CLAIM_VALIDATION_SCHEMA, RUNTIME_SCHEMA,
    }
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise NativeContextRejected(
            "native N/context combined profile universe changed")
    return registry


def compile_native_n_context_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise NativeContextRejected(
            "native N/context profile registry differs from its binding")
    return registry
