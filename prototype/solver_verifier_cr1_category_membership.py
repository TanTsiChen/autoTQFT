"""Candidate category-identity membership for admitted CR-1 presentations.

This layer consumes the immutable 62-profile presentation-admission closure
and joins each admitted scalar F or joint F/R presentation to the complete SP2
identity already reconstructed by the native claim validator.  It performs no
category algebra and grants no independent-C7, release, current-view, writer,
or product authority.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_candidate_admission as ADMISSION
import solver_verifier_cr1_native_n_context as NATIVE


ASSURANCE_SCHEMA = (
    "scientific-cr1-category-membership-assurance@v1-candidate")
RECEIPT_SCHEMA = (
    "scientific-cr1-category-membership-receipt@v1-candidate")
MANIFEST_SCHEMA = (
    "scientific-cr1-category-membership-manifest@v1-candidate")
RUNTIME_SCHEMA = (
    "atlas-cr1-category-membership-runtime@v1-candidate")

RUNTIME_AUTHORITY = (
    "source_bound_category_membership_join_no_category_algebra_no_release")
ASSURANCE_AUTHORITY = (
    "exact_sp2_membership_join_primary_c7_only_not_released")
RECEIPT_AUTHORITY = (
    "candidate_category_identity_membership_not_current_view")
MANIFEST_AUTHORITY = (
    "closed_candidate_category_memberships_not_released_canon")

BASE_PROFILE_COUNT = ADMISSION.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 4
COMBINED_PROFILE_COUNT = 66
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "372edc98223307f391f696d6973956d98bd4b3a4ba3eb2141db34664b27db823")
CURRENT_COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "f5fd72404977792dd2938f790db9a7870fc390b4302fc5c9f24109a71e9792fb")
ACCEPTED_PROFILE_REGISTRY_IDS = frozenset({
    COMBINED_PROFILE_REGISTRY_ID,
    CURRENT_COMBINED_PROFILE_REGISTRY_ID,
})

_RUNTIME_PREFIX = "atlas-category-membership-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-category-membership-runtime@v1"
_ASSURANCE_PREFIX = "cr1-category-membership-assurance-sha256-"
_ASSURANCE_TAG = "autotqft-cr1-category-membership-assurance@v1"
_RECEIPT_PREFIX = "cr1-category-membership-receipt-sha256-"
_RECEIPT_TAG = "autotqft-cr1-category-membership-receipt@v1"
_MANIFEST_PREFIX = "cr1-category-membership-manifest-sha256-"
_MANIFEST_TAG = "autotqft-cr1-category-membership-manifest@v1"

_ASSURANCE_PROFILES = {
    "F": "fusion-category-identity-membership-assurance@candidate-v1",
    "R": "braided-category-identity-membership-assurance@candidate-v1",
}
_RECEIPT_PROFILES = {
    "F": "fusion-category-identity-membership@candidate-v1",
    "R": "braided-category-identity-membership@candidate-v1",
}
# Exact scalar skeletal membership is the complete Aut(N) semidirect Gauge
# orbit fixed by ADR 0016; these sources support the multiplicity-free orbit
# and stabilizer semantics used by the already reconstructed SP2 envelope.
# scientific-ref: Hagge_Titsworth_geometric_fusion_quotient@arxiv_1509_03275v1
# scientific-ref: Davidovich_Hagge_Wang_fusion_system_stabilizer@arxiv_1305_2229v1
_EQUIVALENCE_RULESETS = {
    "F": "equivalence@v1",
    "R": "equivalence@v1-joint-fr-gauge@2",
}
_FALSE_AUTHORITY_FIELDS = NATIVE._FALSE_AUTHORITY_FIELDS
_SOURCE_PROFILES = ADMISSION._SOURCE_PROFILES
_SOURCE_MEDIA_TYPES = ADMISSION._SOURCE_MEDIA_TYPES

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_cr1_category_membership_v1_candidate.schema.json")


class CategoryMembershipRejected(ValueError):
    """Candidate membership evidence failed closed."""


_FIXED_RUNTIME_FACTORY_TOKEN = object()


class ValidatedCategoryMembershipRuntime:
    """Nonserializable capability issued by the fixed Runtime loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _FIXED_RUNTIME_FACTORY_TOKEN:
            raise CategoryMembershipRejected(
                "category membership runtime lacks its fixed loader")
        validate_runtime(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("category membership runtime is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("category membership runtime is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("category membership runtime is process-local")

    def __copy__(self):
        raise TypeError("category membership runtime cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("category membership runtime cannot be copied")


def _open_fixed_runtime(document, *, _factory_token=None):
    return ValidatedCategoryMembershipRuntime(
        document, _factory_token=_factory_token)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _loads_exact(raw):
    if not isinstance(raw, bytes):
        raise CategoryMembershipRejected(
            "category membership artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CategoryMembershipRejected(
            "category membership artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CategoryMembershipRejected(
            "category membership artifact bytes are not canonical")
    return document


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
        raise CategoryMembershipRejected(
            "category membership schema rejected the document") from exc


def _validate_reference(reference, profile, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryMembershipRejected(
            label + " is not an exact artifact reference") from exc
    profiles = (profile,) if isinstance(profile, str) else tuple(profile)
    if reference["artifact_schema"] not in profiles:
        raise CategoryMembershipRejected(label + " has the wrong profile")
    expected_media = "application/json" if media_type is None else media_type
    if reference["media_type"] != expected_media:
        raise CategoryMembershipRejected(label + " has the wrong media type")
    return reference


def _reference(document, id_field, schema):
    return CONTRACT.artifact_reference(
        document[id_field], schema, CI.canonical_bytes(document),
        media_type="application/json")


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryMembershipRejected(
            label + " is not a complete exact identity") from exc
    if not same:
        raise CategoryMembershipRejected(label + " changed exact identity")
    return left


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _FALSE_AUTHORITY_FIELDS):
        raise CategoryMembershipRejected(
            "category membership crossed a downstream authority boundary")


def _validate_content_document(
        document, schema, id_field, prefix, tag, authority):
    _schema_validate(document)
    if document.get("schema") != schema:
        raise CategoryMembershipRejected(
            "category membership document has the wrong schema")
    body = document["body"]
    if (
            body.get("activation") != "release-candidate" or
            body.get("authority") != authority):
        raise CategoryMembershipRejected(
            "category membership document crossed its fixed scope")
    _validate_no_authority(body)
    if document[id_field] != _content_id(prefix, tag, body):
        raise CategoryMembershipRejected(
            "category membership document ID does not bind its body")
    return body


def _validate_category_identity(identity, level):
    try:
        K2.validate_spine_identity(identity, expected_level=level)
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryMembershipRejected(
            "membership category identity is not a complete SP2 envelope") from exc
    if (
            identity["domain"] != K2.SPINE_DOMAINS[level] or
            identity["namespace"] != "SP"):
        raise CategoryMembershipRejected(
            "membership category identity uses the wrong exact profile")
    return identity


def validate_runtime(document):
    _schema_validate(document)
    if document.get("schema") != RUNTIME_SCHEMA:
        raise CategoryMembershipRejected(
            "category membership runtime has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "base_candidate_admission_runtime",
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "exact_source_bytes_required", "caller_selected_callbacks",
        "category_algebra_recomputed",
        "independent_c7_implementation_bound", *_FALSE_AUTHORITY_FIELDS,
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
            body["category_algebra_recomputed"] is not False or
            body["independent_c7_implementation_bound"] is not False):
        raise CategoryMembershipRejected(
            "category membership runtime crossed its fixed boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["base_candidate_admission_runtime"], ADMISSION.RUNTIME_SCHEMA,
        "category membership base Runtime-v7")
    _validate_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "category membership effective component registry")
    try:
        CI.validate_identity(
            body["profile_component_binding"], expected_namespace="VC")
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryMembershipRejected(
            "category membership component binding is invalid") from exc
    components = body["components"]
    if (
            not isinstance(components, list) or not components or
            components != sorted(
                components, key=lambda row: row["logical_name"]) or
            len({row["logical_name"] for row in components}) !=
                len(components)):
        raise CategoryMembershipRejected(
            "category membership source list is not canonical")
    for row in components:
        artifact = row["artifact"]
        _validate_reference(
            artifact, _SOURCE_PROFILES,
            "category membership source component",
            media_type=_SOURCE_MEDIA_TYPES[artifact["artifact_schema"]])
    if document["runtime_id"] != _content_id(
            _RUNTIME_PREFIX, _RUNTIME_TAG, body):
        raise CategoryMembershipRejected(
            "category membership runtime ID changed")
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
            "base_candidate_admission_runtime", "base-admission-runtime",
            body["base_candidate_admission_runtime"]),
        _occurrence(
            "effective_component_registry", "effective-component-registry",
            body["effective_component_registry"]),
    ]
    rows.extend(
        _occurrence(
            "membership_profile_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(rows)


def validate_assurance(document):
    body = _validate_content_document(
        document, ASSURANCE_SCHEMA, "assurance_id", _ASSURANCE_PREFIX,
        _ASSURANCE_TAG, ASSURANCE_AUTHORITY)
    level = body["level"]
    identity = _validate_category_identity(body["category_identity"], level)
    if (
            body["assurance_profile"] != _ASSURANCE_PROFILES[level] or
            body["equivalence_ruleset"] != _EQUIVALENCE_RULESETS[level] or
            body["identity_profile"] != K2.SPINE_KEY_SCHEMA or
            body["candidate_admission_freshly_resolved"] is not True or
            body["semantic_identity_freshly_reconstructed"] is not True or
            body["complete_identity_envelope_compared"] is not True or
            body["category_algebra_recomputed"] is not False or
            body["independent_c7_assurance_established"] is not False or
            body["solution_family_exhaustion_computed"] is not False or
            body["global_quotient_computed"] is not False):
        raise CategoryMembershipRejected(
            "category membership assurance crossed its boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("candidate_admission_receipt", ADMISSION.RECEIPT_SCHEMA),
            ("target_validation", NATIVE.CLAIM_VALIDATION_SCHEMA),
            ("semantic_subject", NATIVE.COMPACT.SEMANTIC_SUBJECT_SCHEMA)):
        _validate_reference(body[field], profile, "membership assurance " + field)
    parent = body["fusion_membership_assurance"]
    if level == "F":
        if parent is not None or body["parent_projection"] != "NOT_APPLICABLE_F":
            raise CategoryMembershipRejected(
                "F membership assurance acquired an F parent")
    else:
        _validate_reference(
            parent, ASSURANCE_SCHEMA, "R membership assurance F parent")
        if body["parent_projection"] != "PROVED_EXACT_F_PARENT":
            raise CategoryMembershipRejected(
                "R membership assurance lacks exact F projection")
        projected = K2.expected_f_parent_identity(identity)
        _validate_category_identity(projected, "F")
    return document


def loads_assurance(raw):
    return validate_assurance(_loads_exact(raw))


def assurance_reference(document):
    validate_assurance(document)
    return _reference(document, "assurance_id", ASSURANCE_SCHEMA)


def assurance_occurrences(document):
    validate_assurance(document)
    body = document["body"]
    rows = [
        _occurrence("membership_runtime", "membership-runtime",
                    body["runtime_contract"]),
        _occurrence("candidate_admission_receipt", "candidate-admission",
                    body["candidate_admission_receipt"]),
        _occurrence("target_validation", "target-validation",
                    body["target_validation"]),
        _occurrence("semantic_subject", "semantic-subject",
                    body["semantic_subject"]),
    ]
    if body["fusion_membership_assurance"] is not None:
        rows.append(_occurrence(
            "fusion_membership_assurance", "fusion-membership-assurance",
            body["fusion_membership_assurance"]))
    return tuple(rows)


def validate_receipt(document):
    body = _validate_content_document(
        document, RECEIPT_SCHEMA, "receipt_id", _RECEIPT_PREFIX,
        _RECEIPT_TAG, RECEIPT_AUTHORITY)
    level = body["level"]
    _validate_category_identity(body["category_identity"], level)
    if (
            body["receipt_profile"] != _RECEIPT_PROFILES[level] or
            body["equivalence_ruleset"] != _EQUIVALENCE_RULESETS[level] or
            body["decision"] != (
                "CANDIDATE_CATEGORY_IDENTITY_MEMBERSHIP_ESTABLISHED_"
                "NOT_RELEASED") or
            body["presentation_candidate_admission_consumed"] is not True or
            body["candidate_category_identity_membership_established"] is not
                True or
            body["independent_c7_assurance_established"] is not False or
            body["released_category_identity_membership_established"] is not
                False or
            body["current_canon_membership_established"] is not False or
            body["category_uniqueness_established"] is not False):
        raise CategoryMembershipRejected(
            "category membership receipt crossed its boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("candidate_admission_receipt", ADMISSION.RECEIPT_SCHEMA),
            ("membership_assurance", ASSURANCE_SCHEMA)):
        _validate_reference(body[field], profile, "membership receipt " + field)
    parent = body["fusion_membership_receipt"]
    if level == "F":
        if parent is not None:
            raise CategoryMembershipRejected(
                "F membership receipt acquired an F parent")
    else:
        _validate_reference(
            parent, RECEIPT_SCHEMA, "R membership receipt F parent")
    return document


def loads_receipt(raw):
    return validate_receipt(_loads_exact(raw))


def receipt_reference(document):
    validate_receipt(document)
    return _reference(document, "receipt_id", RECEIPT_SCHEMA)


def receipt_occurrences(document):
    validate_receipt(document)
    body = document["body"]
    rows = [
        _occurrence("membership_runtime", "membership-runtime",
                    body["runtime_contract"]),
        _occurrence("candidate_admission_receipt", "candidate-admission",
                    body["candidate_admission_receipt"]),
        _occurrence("membership_assurance", "membership-assurance",
                    body["membership_assurance"]),
    ]
    if body["fusion_membership_receipt"] is not None:
        rows.append(_occurrence(
            "fusion_membership_receipt", "fusion-membership-receipt",
            body["fusion_membership_receipt"]))
    return tuple(rows)


def validate_manifest(document):
    body = _validate_content_document(
        document, MANIFEST_SCHEMA, "manifest_id", _MANIFEST_PREFIX,
        _MANIFEST_TAG, MANIFEST_AUTHORITY)
    memberships = body["memberships"]
    if (
            not isinstance(memberships, list) or
            len(memberships) not in {1, 2} or
            any(
                not isinstance(row, dict) or
                set(row) != {
                    "level", "receipt", "candidate_admission_receipt",
                    "category_identity"}
                for row in memberships) or
            [row["level"] for row in memberships] !=
                (["F"] if len(memberships) == 1 else ["F", "R"])):
        raise CategoryMembershipRejected(
            "category membership manifest has invalid level accounting")
    for row in memberships:
        _validate_reference(
            row["receipt"], RECEIPT_SCHEMA,
            "category membership manifest receipt")
        _validate_reference(
            row["candidate_admission_receipt"], ADMISSION.RECEIPT_SCHEMA,
            "category membership manifest admission")
        _validate_category_identity(row["category_identity"], row["level"])
    edges = body["membership_edge_index"]
    expected_edges = [] if len(memberships) == 1 else [{
        "schema": "scientific-cr1-category-membership-edge@v1",
        "role": "fusion-category-membership-parent",
        "dependency_receipt": memberships[0]["receipt"],
        "dependent_receipt": memberships[1]["receipt"],
    }]
    scope = (
        "fusion-category-identity-membership" if len(memberships) == 1 else
        "braided-category-identity-membership-with-fusion-parent")
    if (
            body["membership_scope"] != scope or
            body["root_receipt"] != memberships[-1]["receipt"] or
            body["membership_count"] != len(memberships) or
            edges != expected_edges or
            body["membership_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(memberships)) or
            body["dependency_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(edges)) or
            body["candidate_category_identity_membership_complete"] is not
                True or
            body["independent_c7_assurance_established"] is not False or
            body["solution_family_exhaustion_computed"] is not False or
            body["global_quotient_computed"] is not False or
            body["released_category_canon_established"] is not False or
            body["current_view_established"] is not False or
            body["category_uniqueness_established"] is not False):
        raise CategoryMembershipRejected(
            "category membership manifest accounting changed")
    _validate_reference(
        body["runtime_contract"], RUNTIME_SCHEMA,
        "category membership manifest runtime")
    _validate_reference(
        body["root_receipt"], RECEIPT_SCHEMA,
        "category membership manifest root")
    if len(memberships) == 2:
        projected = K2.expected_f_parent_identity(
            memberships[1]["category_identity"])
        _same_identity(
            projected, memberships[0]["category_identity"],
            "category membership manifest R-to-F projection")
    return document


def loads_manifest(raw):
    return validate_manifest(_loads_exact(raw))


def manifest_reference(document):
    validate_manifest(document)
    return _reference(document, "manifest_id", MANIFEST_SCHEMA)


def manifest_occurrences(document):
    validate_manifest(document)
    body = document["body"]
    rows = [_occurrence(
        "membership_runtime", "membership-runtime",
        body["runtime_contract"])]
    rows.extend(
        _occurrence(
            "category_membership_receipt",
            "category-membership-receipt-" + row["level"].lower(),
            row["receipt"])
        for row in body["memberships"])
    rows.extend(
        _occurrence(
            "candidate_admission_receipt",
            "candidate-admission-receipt-" + row["level"].lower(),
            row["candidate_admission_receipt"])
        for row in body["memberships"])
    return tuple(rows)


def _resolved_raw(resolved, reference, label):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CategoryMembershipRejected(label + " lacks a resolved closure")
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CategoryMembershipRejected(
                label + " reference differs from resolved evidence")
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, CategoryMembershipRejected):
            raise
        raise CategoryMembershipRejected(label + " is absent") from exc
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CategoryMembershipRejected(label + " bytes changed")
    return raw


def _load_reference(resolved, reference, loader, id_field, label):
    try:
        document = loader(_resolved_raw(resolved, reference, label))
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, CategoryMembershipRejected):
            raise
        raise CategoryMembershipRejected(
            label + " failed exact validation") from exc
    if document[id_field] != reference["artifact_id"]:
        raise CategoryMembershipRejected(label + " identity changed")
    return document


def _registry_id(resolved):
    try:
        return resolved.manifest["body"]["profile_registry"]["artifact_id"]
    except (KeyError, TypeError, ValueError) as exc:
        raise CategoryMembershipRejected(
            "category membership closure has no profile registry") from exc


def _require_membership_registry(resolved):
    if _registry_id(resolved) not in ACCEPTED_PROFILE_REGISTRY_IDS:
        raise CategoryMembershipRejected(
            "category membership uses a different profile registry")


def _admission_subclosure(resolved, receipt):
    """Recover one admission receipt's exact immutable 62-profile closure."""
    ADMISSION.validate_receipt(receipt)
    registry_id = _registry_id(resolved)
    if registry_id in ADMISSION.ACCEPTED_PROFILE_REGISTRY_IDS:
        ADMISSION.validate_resolved_receipt(receipt, resolved)
        return resolved
    _require_membership_registry(resolved)
    if registry_id == CURRENT_COMBINED_PROFILE_REGISTRY_ID:
        import scalar_a1_release_current_direct_profile_registry \
            as current_profiles
        registry = current_profiles.compile_current_admission_profile_registry_candidate()
    else:
        registry = ADMISSION.compile_candidate_admission_profile_registry_candidate()
    allowed = set(registry._profiles)
    root = ADMISSION.receipt_reference(receipt)
    outgoing = {}
    for edge in resolved.manifest["body"]["dependency_occurrences"]:
        outgoing.setdefault(edge["dependent_artifact_id"], []).append(
            edge["dependency_artifact_id"])
    reachable = set()
    pending = [root["artifact_id"]]
    while pending:
        artifact_id = pending.pop()
        if artifact_id in reachable:
            continue
        reachable.add(artifact_id)
        pending.extend(outgoing.get(artifact_id, ()))
    assignments = []
    for artifact_id in sorted(reachable):
        reference = resolved.artifact_reference(artifact_id)
        if reference["artifact_schema"] not in allowed:
            raise CategoryMembershipRejected(
                "admission dependency escaped the immutable 62 profiles")
        assignments.append(
            (reference, resolved.artifact_bytes(artifact_id)))
    admission_resolved, _canonical = CLOSURE.build_and_resolve_closure(
        [root], assignments, registry)
    ADMISSION.validate_resolved_receipt(receipt, admission_resolved)
    return admission_resolved


def _membership_inputs(admission_receipt, admission_resolved):
    ADMISSION.validate_resolved_receipt(admission_receipt, admission_resolved)
    admission_body = admission_receipt["body"]
    target = _load_reference(
        admission_resolved, admission_body["target_validation"],
        NATIVE.loads_claim_validation, "claim_validation_id",
        "membership target validation")
    target_body = target["body"]
    if (
            target_body["level"] != admission_body["level"] or
            target_body["route"] != admission_body["route"]):
        raise CategoryMembershipRejected(
            "membership admission changed its native target")
    semantic = _load_reference(
        admission_resolved, target_body["semantic_subject"],
        NATIVE.COMPACT.loads_semantic_subject, "semantic_subject_id",
        "membership semantic subject")
    identity = NATIVE._resolved_semantic_identity(
        semantic, admission_resolved)
    _validate_category_identity(identity, target_body["level"])
    return target, semantic, identity


def _assurance_document(
        runtime, admission_receipt, target, semantic, identity, *,
        fusion_assurance=None):
    validate_runtime(runtime)
    ADMISSION.validate_receipt(admission_receipt)
    NATIVE.validate_claim_validation(target)
    NATIVE.COMPACT.validate_semantic_subject(semantic)
    level = target["body"]["level"]
    _validate_category_identity(identity, level)
    if runtime["body"]["base_candidate_admission_runtime"] != (
            admission_receipt["body"]["runtime_contract"]):
        raise CategoryMembershipRejected(
            "membership runtime differs from admission runtime")
    if (
            admission_receipt["body"]["target_validation"] !=
                NATIVE.claim_validation_reference(target) or
            target["body"]["semantic_subject"] !=
                NATIVE.COMPACT.semantic_subject_reference(semantic)):
        raise CategoryMembershipRejected(
            "membership assurance changed its target or semantic subject")
    if level == "F":
        if fusion_assurance is not None:
            raise CategoryMembershipRejected(
                "F membership assurance received an F parent")
        parent_reference = None
        parent_projection = "NOT_APPLICABLE_F"
    else:
        if fusion_assurance is None:
            raise CategoryMembershipRejected(
                "R membership assurance lacks its F parent")
        validate_assurance(fusion_assurance)
        fusion_body = fusion_assurance["body"]
        projected = K2.expected_f_parent_identity(identity)
        if (
                fusion_body["level"] != "F" or
                fusion_body["route"] != target["body"]["route"] or
                fusion_body["target_validation"] !=
                    target["body"]["fusion_claim_validation"] or
                admission_receipt["body"]["fusion_admission_receipt"] !=
                    fusion_body["candidate_admission_receipt"]):
            raise CategoryMembershipRejected(
                "R membership assurance changed its F evidence parent")
        _same_identity(
            projected, fusion_body["category_identity"],
            "R membership assurance projected F parent")
        parent_reference = assurance_reference(fusion_assurance)
        parent_projection = "PROVED_EXACT_F_PARENT"
    body = {
        "activation": "release-candidate",
        "authority": ASSURANCE_AUTHORITY,
        "route": target["body"]["route"],
        "level": level,
        "assurance_profile": _ASSURANCE_PROFILES[level],
        "runtime_contract": runtime_reference(runtime),
        "candidate_admission_receipt":
            ADMISSION.receipt_reference(admission_receipt),
        "target_validation": NATIVE.claim_validation_reference(target),
        "semantic_subject": NATIVE.COMPACT.semantic_subject_reference(semantic),
        "category_identity": _copy_exact(identity),
        "identity_profile": K2.SPINE_KEY_SCHEMA,
        "equivalence_ruleset": _EQUIVALENCE_RULESETS[level],
        "fusion_membership_assurance": parent_reference,
        "parent_projection": parent_projection,
        "candidate_admission_freshly_resolved": True,
        "semantic_identity_freshly_reconstructed": True,
        "complete_identity_envelope_compared": True,
        "category_algebra_recomputed": False,
        "independent_c7_assurance_established": False,
        "solution_family_exhaustion_computed": False,
        "global_quotient_computed": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": ASSURANCE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "assurance_id": _content_id(_ASSURANCE_PREFIX, _ASSURANCE_TAG, body),
        "body": body,
    }
    return validate_assurance(document)


def _receipt_document(
        runtime, admission_receipt, assurance, *, fusion_receipt=None):
    validate_runtime(runtime)
    ADMISSION.validate_receipt(admission_receipt)
    validate_assurance(assurance)
    assurance_body = assurance["body"]
    level = assurance_body["level"]
    if (
            assurance_body["runtime_contract"] != runtime_reference(runtime) or
            assurance_body["candidate_admission_receipt"] !=
                ADMISSION.receipt_reference(admission_receipt)):
        raise CategoryMembershipRejected(
            "membership receipt changed its assurance target")
    if level == "F":
        if fusion_receipt is not None:
            raise CategoryMembershipRejected(
                "F membership receipt received an F parent")
        parent_reference = None
    else:
        if fusion_receipt is None:
            raise CategoryMembershipRejected(
                "R membership receipt lacks its F parent")
        validate_receipt(fusion_receipt)
        fusion_body = fusion_receipt["body"]
        if (
                fusion_body["level"] != "F" or
                fusion_body["route"] != assurance_body["route"] or
                fusion_body["candidate_admission_receipt"] !=
                    admission_receipt["body"]["fusion_admission_receipt"] or
                fusion_body["membership_assurance"] !=
                    assurance_body["fusion_membership_assurance"]):
            raise CategoryMembershipRejected(
                "R membership receipt changed its F parent")
        _same_identity(
            K2.expected_f_parent_identity(
                assurance_body["category_identity"]),
            fusion_body["category_identity"],
            "R membership receipt projected F parent")
        parent_reference = receipt_reference(fusion_receipt)
    body = {
        "activation": "release-candidate",
        "authority": RECEIPT_AUTHORITY,
        "route": assurance_body["route"],
        "level": level,
        "receipt_profile": _RECEIPT_PROFILES[level],
        "runtime_contract": runtime_reference(runtime),
        "candidate_admission_receipt":
            ADMISSION.receipt_reference(admission_receipt),
        "membership_assurance": assurance_reference(assurance),
        "category_identity": _copy_exact(assurance_body["category_identity"]),
        "equivalence_ruleset": _EQUIVALENCE_RULESETS[level],
        "fusion_membership_receipt": parent_reference,
        "decision": (
            "CANDIDATE_CATEGORY_IDENTITY_MEMBERSHIP_ESTABLISHED_NOT_RELEASED"),
        "presentation_candidate_admission_consumed": True,
        "candidate_category_identity_membership_established": True,
        "independent_c7_assurance_established": False,
        "released_category_identity_membership_established": False,
        "current_canon_membership_established": False,
        "category_uniqueness_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": RECEIPT_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "receipt_id": _content_id(_RECEIPT_PREFIX, _RECEIPT_TAG, body),
        "body": body,
    }
    return validate_receipt(document)


def _manifest_document(runtime, receipts):
    validate_runtime(runtime)
    if not isinstance(receipts, (tuple, list)) or len(receipts) not in {1, 2}:
        raise CategoryMembershipRejected(
            "category membership requires F or exact F/R receipts")
    for receipt in receipts:
        validate_receipt(receipt)
    levels = [receipt["body"]["level"] for receipt in receipts]
    if levels != (["F"] if len(receipts) == 1 else ["F", "R"]):
        raise CategoryMembershipRejected(
            "category membership receipt levels are not F or F/R")
    route = receipts[0]["body"]["route"]
    runtime_ref = runtime_reference(runtime)
    if any(
            receipt["body"]["route"] != route or
            receipt["body"]["runtime_contract"] != runtime_ref
            for receipt in receipts):
        raise CategoryMembershipRejected(
            "category membership manifest crossed route or runtime")
    if len(receipts) == 2:
        if receipts[1]["body"]["fusion_membership_receipt"] != (
                receipt_reference(receipts[0])):
            raise CategoryMembershipRejected(
                "category membership manifest changed the F-to-R edge")
        _same_identity(
            K2.expected_f_parent_identity(
                receipts[1]["body"]["category_identity"]),
            receipts[0]["body"]["category_identity"],
            "category membership manifest projected F parent")
    memberships = [
        {
            "level": receipt["body"]["level"],
            "receipt": receipt_reference(receipt),
            "candidate_admission_receipt":
                receipt["body"]["candidate_admission_receipt"],
            "category_identity":
                _copy_exact(receipt["body"]["category_identity"]),
        }
        for receipt in receipts]
    edges = [] if len(receipts) == 1 else [{
        "schema": "scientific-cr1-category-membership-edge@v1",
        "role": "fusion-category-membership-parent",
        "dependency_receipt": memberships[0]["receipt"],
        "dependent_receipt": memberships[1]["receipt"],
    }]
    body = {
        "activation": "release-candidate",
        "authority": MANIFEST_AUTHORITY,
        "route": route,
        "membership_scope": (
            "fusion-category-identity-membership" if len(receipts) == 1 else
            "braided-category-identity-membership-with-fusion-parent"),
        "runtime_contract": runtime_ref,
        "memberships": memberships,
        "root_receipt": memberships[-1]["receipt"],
        "membership_count": len(memberships),
        "membership_edge_index": edges,
        "membership_accounting_sha256":
            _sha256(CI.canonical_bytes(memberships)),
        "dependency_accounting_sha256":
            _sha256(CI.canonical_bytes(edges)),
        "candidate_category_identity_membership_complete": True,
        "independent_c7_assurance_established": False,
        "solution_family_exhaustion_computed": False,
        "global_quotient_computed": False,
        "released_category_canon_established": False,
        "current_view_established": False,
        "category_uniqueness_established": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": MANIFEST_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "manifest_id": _content_id(_MANIFEST_PREFIX, _MANIFEST_TAG, body),
        "body": body,
    }
    return validate_manifest(document)


def _validate_resolved_assurance(
        document, resolved, active, validated, admission_validated):
    validate_assurance(document)
    _require_membership_registry(resolved)
    _resolved_raw(
        resolved, assurance_reference(document),
        "resolved category membership assurance")
    assurance_id = document["assurance_id"]
    if assurance_id in validated:
        return document
    if assurance_id in active:
        raise CategoryMembershipRejected(
            "category membership assurance parent cycle detected")
    active.add(assurance_id)
    try:
        body = document["body"]
        runtime = _load_reference(
            resolved, body["runtime_contract"], loads_runtime, "runtime_id",
            "category membership runtime")
        admission_receipt = _load_reference(
            resolved, body["candidate_admission_receipt"],
            ADMISSION.loads_receipt, "receipt_id",
            "category membership admission receipt")
        admission_id = admission_receipt["receipt_id"]
        admission_resolved = _admission_subclosure(resolved, admission_receipt)
        admission_validated.add(admission_id)
        target, semantic, identity = _membership_inputs(
            admission_receipt, admission_resolved)
        fusion = None
        if body["fusion_membership_assurance"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_membership_assurance"],
                loads_assurance, "assurance_id",
                "category membership F assurance")
            _validate_resolved_assurance(
                fusion, resolved, active, validated, admission_validated)
        expected = _assurance_document(
            runtime, admission_receipt, target, semantic, identity,
            fusion_assurance=fusion)
        if expected != document:
            raise CategoryMembershipRejected(
                "category membership assurance differs from exact joins")
        validated.add(assurance_id)
    finally:
        active.remove(assurance_id)
    return document


def validate_resolved_assurance(document, resolved):
    return _validate_resolved_assurance(
        document, resolved, set(), set(), set())


def _validate_resolved_receipt(
        document, resolved, active, validated, assurance_active,
        assurance_validated, admission_validated):
    validate_receipt(document)
    _require_membership_registry(resolved)
    _resolved_raw(
        resolved, receipt_reference(document),
        "resolved category membership receipt")
    receipt_id = document["receipt_id"]
    if receipt_id in validated:
        return document
    if receipt_id in active:
        raise CategoryMembershipRejected(
            "category membership receipt parent cycle detected")
    active.add(receipt_id)
    try:
        body = document["body"]
        runtime = _load_reference(
            resolved, body["runtime_contract"], loads_runtime, "runtime_id",
            "category membership receipt runtime")
        admission_receipt = _load_reference(
            resolved, body["candidate_admission_receipt"],
            ADMISSION.loads_receipt, "receipt_id",
            "category membership receipt admission")
        assurance = _load_reference(
            resolved, body["membership_assurance"], loads_assurance,
            "assurance_id", "category membership receipt assurance")
        fusion = None
        if body["fusion_membership_receipt"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_membership_receipt"], loads_receipt,
                "receipt_id", "category membership F receipt")
            _validate_resolved_receipt(
                fusion, resolved, active, validated, assurance_active,
                assurance_validated, admission_validated)
        expected = _receipt_document(
            runtime, admission_receipt, assurance, fusion_receipt=fusion)
        if expected != document:
            raise CategoryMembershipRejected(
                "category membership receipt differs from exact joins")
        _validate_resolved_assurance(
            assurance, resolved, assurance_active, assurance_validated,
            admission_validated)
        validated.add(receipt_id)
    finally:
        active.remove(receipt_id)
    return document


def validate_resolved_receipt(document, resolved):
    return _validate_resolved_receipt(
        document, resolved, set(), set(), set(), set(), set())


def validate_resolved_manifest(document, resolved):
    validate_manifest(document)
    _require_membership_registry(resolved)
    _resolved_raw(
        resolved, manifest_reference(document),
        "resolved category membership manifest")
    body = document["body"]
    runtime = _load_reference(
        resolved, body["runtime_contract"], loads_runtime, "runtime_id",
        "category membership manifest runtime")
    receipts = [
        _load_reference(
            resolved, row["receipt"], loads_receipt, "receipt_id",
            "category membership manifest " + row["level"] + " receipt")
        for row in body["memberships"]]
    expected = _manifest_document(runtime, receipts)
    if expected != document:
        raise CategoryMembershipRejected(
            "category membership manifest differs from exact joins")
    _validate_resolved_receipt(
        receipts[-1], resolved, set(), set(), set(), set(), set())
    return document


_SESSION_FACTORY_TOKEN = object()


class CategoryMembershipSession:
    """One process-local category-membership construction session."""

    __slots__ = ("_admission_resolved", "_runtime_raw", "_sealed")

    def __init__(
            self, admission_resolved, runtime_capability, *,
            _factory_token=None):
        if _factory_token is not _SESSION_FACTORY_TOKEN:
            raise CategoryMembershipRejected(
                "category membership session lacks its fixed factory")
        if not isinstance(
                runtime_capability, ValidatedCategoryMembershipRuntime):
            raise CategoryMembershipRejected(
                "category membership session lacks its runtime capability")
        runtime_document = loads_runtime(runtime_capability._raw)
        current = runtime_document["body"]["profile_registry"][
            "registry_id"] == CURRENT_COMBINED_PROFILE_REGISTRY_ID
        expected_admission = (
            ADMISSION.CURRENT_COMBINED_PROFILE_REGISTRY_ID if current else
            ADMISSION.COMBINED_PROFILE_REGISTRY_ID)
        if _registry_id(admission_resolved) != expected_admission:
            raise CategoryMembershipRejected(
                "category membership construction requires 62-profile evidence")
        object.__setattr__(self, "_admission_resolved", admission_resolved)
        object.__setattr__(self, "_runtime_raw", runtime_capability._raw)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("category membership session is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("category membership session is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("category membership session is process-local")

    def build_memberships(
            self, fusion_admission_receipt,
            braided_admission_receipt=None):
        runtime = loads_runtime(self._runtime_raw)
        ADMISSION.validate_receipt(fusion_admission_receipt)
        if fusion_admission_receipt["body"]["level"] != "F":
            raise CategoryMembershipRejected(
                "category membership F admission has the wrong level")
        if runtime["body"]["base_candidate_admission_runtime"] != (
                fusion_admission_receipt["body"]["runtime_contract"]):
            raise CategoryMembershipRejected(
                "category membership admission uses another runtime")
        ADMISSION.validate_resolved_receipt(
            fusion_admission_receipt, self._admission_resolved)
        f_target, f_semantic, f_identity = _membership_inputs(
            fusion_admission_receipt, self._admission_resolved)
        f_assurance = _assurance_document(
            runtime, fusion_admission_receipt,
            f_target, f_semantic, f_identity)
        f_receipt = _receipt_document(
            runtime, fusion_admission_receipt, f_assurance)
        if braided_admission_receipt is None:
            return {
                "fusion_assurance": f_assurance,
                "fusion_receipt": f_receipt,
                "braided_assurance": None,
                "braided_receipt": None,
                "manifest": _manifest_document(runtime, [f_receipt]),
            }
        ADMISSION.validate_receipt(braided_admission_receipt)
        if (
                braided_admission_receipt["body"]["level"] != "R" or
                braided_admission_receipt["body"]["route"] !=
                    fusion_admission_receipt["body"]["route"] or
                braided_admission_receipt["body"]["runtime_contract"] !=
                    fusion_admission_receipt["body"]["runtime_contract"] or
                braided_admission_receipt["body"]["fusion_admission_receipt"] !=
                    ADMISSION.receipt_reference(fusion_admission_receipt)):
            raise CategoryMembershipRejected(
                "category membership R admission changed its F parent")
        ADMISSION.validate_resolved_receipt(
            braided_admission_receipt, self._admission_resolved)
        r_target, r_semantic, r_identity = _membership_inputs(
            braided_admission_receipt, self._admission_resolved)
        r_assurance = _assurance_document(
            runtime, braided_admission_receipt,
            r_target, r_semantic, r_identity,
            fusion_assurance=f_assurance)
        r_receipt = _receipt_document(
            runtime, braided_admission_receipt, r_assurance,
            fusion_receipt=f_receipt)
        return {
            "fusion_assurance": f_assurance,
            "fusion_receipt": f_receipt,
            "braided_assurance": r_assurance,
            "braided_receipt": r_receipt,
            "manifest": _manifest_document(runtime, [f_receipt, r_receipt]),
        }


def open_category_membership_session(
        admission_resolved, *, runtime_capability):
    return CategoryMembershipSession(
        admission_resolved, runtime_capability,
        _factory_token=_SESSION_FACTORY_TOKEN)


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
            "fixed-category-membership-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def overlay_artifact_profiles():
    return (
        _profile(
            ASSURANCE_SCHEMA, (
                ("candidate_admission_receipt", (ADMISSION.RECEIPT_SCHEMA,)),
                ("fusion_membership_assurance", (ASSURANCE_SCHEMA,)),
                ("membership_runtime", (RUNTIME_SCHEMA,)),
                ("semantic_subject", (
                    NATIVE.COMPACT.SEMANTIC_SUBJECT_SCHEMA,)),
                ("target_validation", (NATIVE.CLAIM_VALIDATION_SCHEMA,)),
            ), loads_assurance, assurance_occurrences,
            "category-membership-assurance-content-address@v1"),
        _profile(
            RECEIPT_SCHEMA, (
                ("candidate_admission_receipt", (ADMISSION.RECEIPT_SCHEMA,)),
                ("fusion_membership_receipt", (RECEIPT_SCHEMA,)),
                ("membership_assurance", (ASSURANCE_SCHEMA,)),
                ("membership_runtime", (RUNTIME_SCHEMA,)),
            ), loads_receipt, receipt_occurrences,
            "category-membership-receipt-content-address@v1"),
        _profile(
            MANIFEST_SCHEMA, (
                ("candidate_admission_receipt", (ADMISSION.RECEIPT_SCHEMA,)),
                ("category_membership_receipt", (RECEIPT_SCHEMA,)),
                ("membership_runtime", (RUNTIME_SCHEMA,)),
            ), loads_manifest, manifest_occurrences,
            "category-membership-manifest-content-address@v1"),
        _profile(
            RUNTIME_SCHEMA, (
                ("base_candidate_admission_runtime", (
                    ADMISSION.RUNTIME_SCHEMA,)),
                ("effective_component_registry", (
                    "json-document-source@v1",)),
                ("membership_profile_component", _SOURCE_PROFILES),
            ), loads_runtime, runtime_occurrences,
            "category-membership-runtime-content-address@v1"),
    )


def _compile_unchecked():
    base = ADMISSION.compile_candidate_admission_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise CategoryMembershipRejected(
            "category membership overlay profile count changed")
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
        raise CategoryMembershipRejected(
            "category membership changed the immutable 62-profile base")
    expected = {
        *base_rows, ASSURANCE_SCHEMA, RECEIPT_SCHEMA, MANIFEST_SCHEMA,
        RUNTIME_SCHEMA,
    }
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise CategoryMembershipRejected(
            "category membership combined profile universe changed")
    return registry


def compile_category_membership_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise CategoryMembershipRejected(
            "category membership profile registry differs from its binding")
    return registry
