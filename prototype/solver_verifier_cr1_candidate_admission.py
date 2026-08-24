"""Candidate admission for fully validated CR-1 F/R presentations.

This layer consumes the exact native 58-profile claim-validation closure.  It
admits one F presentation, or one R presentation together with its exact F
parent, as validated candidates.  It does not establish category identity,
equivalence between candidates, current-view membership, release, writer, or
product authority and runs no category algebra.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_native_n_context as NATIVE


ASSURANCE_SCHEMA = (
    "scientific-cr1-candidate-admission-assurance@v1-candidate")
RECEIPT_SCHEMA = (
    "scientific-cr1-candidate-admission-receipt@v1-candidate")
MANIFEST_SCHEMA = (
    "scientific-cr1-candidate-admission-manifest@v1-candidate")
RUNTIME_SCHEMA = (
    "atlas-native-claim-candidate-admission-runtime@v1-candidate")

RUNTIME_AUTHORITY = (
    "source_bound_candidate_admission_no_release_no_writer")
ASSURANCE_AUTHORITY = (
    "resolved_native_claim_admission_assurance_no_category_algebra")
RECEIPT_AUTHORITY = (
    "presentation_candidate_admission_not_released")
MANIFEST_AUTHORITY = (
    "closed_presentation_candidate_admission_not_current_view")

BASE_PROFILE_COUNT = NATIVE.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 4
COMBINED_PROFILE_COUNT = 62
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "c98e713676c8f9722bc59b2fbe81e50f1b181baa79b8ac0d0d6a04fb0ea7c310")
CURRENT_COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "b1b222cce3d7114367742a2f307b46cc91914aec0b316077caf12761c33a2c37")
ACCEPTED_PROFILE_REGISTRY_IDS = frozenset({
    COMBINED_PROFILE_REGISTRY_ID,
    CURRENT_COMBINED_PROFILE_REGISTRY_ID,
})

_RUNTIME_PREFIX = "atlas-candidate-admission-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-candidate-admission-runtime@v1"
_ASSURANCE_PREFIX = "cr1-candidate-admission-assurance-sha256-"
_ASSURANCE_TAG = "autotqft-cr1-candidate-admission-assurance@v1"
_RECEIPT_PREFIX = "cr1-candidate-admission-receipt-sha256-"
_RECEIPT_TAG = "autotqft-cr1-candidate-admission-receipt@v1"
_MANIFEST_PREFIX = "cr1-candidate-admission-manifest-sha256-"
_MANIFEST_TAG = "autotqft-cr1-candidate-admission-manifest@v1"

_ASSURANCE_PROFILES = {
    "F": "fusion-presentation-candidate-admission-assurance@candidate-v1",
    "R": (
        "braided-presentation-candidate-admission-assurance@candidate-v1"),
}
_RECEIPT_PROFILES = {
    "F": "fusion-presentation-candidate-admission@candidate-v1",
    "R": "braided-presentation-candidate-admission@candidate-v1",
}
_FALSE_AUTHORITY_FIELDS = NATIVE._FALSE_AUTHORITY_FIELDS
_SOURCE_PROFILES = NATIVE._SOURCE_PROFILES
_SOURCE_MEDIA_TYPES = {
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
}

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_cr1_candidate_admission_v1_candidate.schema.json")


class CandidateAdmissionRejected(ValueError):
    """Completed candidate-admission evidence failed closed."""


_FIXED_RUNTIME_FACTORY_TOKEN = object()


class ValidatedCandidateAdmissionRuntime:
    """Nonserializable capability issued by the fixed Runtime loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _FIXED_RUNTIME_FACTORY_TOKEN:
            raise CandidateAdmissionRejected(
                "candidate admission runtime lacks its fixed loader")
        validate_runtime(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("candidate admission runtime is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("candidate admission runtime is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("candidate admission runtime is process-local")

    def __copy__(self):
        raise TypeError("candidate admission runtime cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("candidate admission runtime cannot be copied")


def _open_fixed_runtime(document, *, _factory_token=None):
    return ValidatedCandidateAdmissionRuntime(
        document, _factory_token=_factory_token)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _loads_exact(raw):
    if not isinstance(raw, bytes):
        raise CandidateAdmissionRejected(
            "candidate admission artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise CandidateAdmissionRejected(
            "candidate admission artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise CandidateAdmissionRejected(
            "candidate admission artifact bytes are not canonical")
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
        raise CandidateAdmissionRejected(
            "candidate admission schema rejected the document") from exc


def _validate_reference(reference, profile, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise CandidateAdmissionRejected(
            label + " is not an exact artifact reference") from exc
    profiles = (profile,) if isinstance(profile, str) else tuple(profile)
    if reference["artifact_schema"] not in profiles:
        raise CandidateAdmissionRejected(label + " has the wrong profile")
    expected_media = "application/json" if media_type is None else media_type
    if reference["media_type"] != expected_media:
        raise CandidateAdmissionRejected(label + " has the wrong media type")
    return reference


def _reference(document, id_field, schema):
    return CONTRACT.artifact_reference(
        document[id_field], schema, CI.canonical_bytes(document),
        media_type="application/json")


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _FALSE_AUTHORITY_FIELDS):
        raise CandidateAdmissionRejected(
            "candidate admission crossed a downstream authority boundary")


def _validate_content_document(
        document, schema, id_field, prefix, tag, authority):
    _schema_validate(document)
    if document.get("schema") != schema:
        raise CandidateAdmissionRejected(
            "candidate admission document has the wrong schema")
    body = document["body"]
    if (
            body.get("activation") != "release-candidate" or
            body.get("authority") != authority):
        raise CandidateAdmissionRejected(
            "candidate admission document crossed its fixed scope")
    _validate_no_authority(body)
    if document[id_field] != _content_id(prefix, tag, body):
        raise CandidateAdmissionRejected(
            "candidate admission document ID does not bind its body")
    return body


def validate_runtime(document):
    _schema_validate(document)
    if document.get("schema") != RUNTIME_SCHEMA:
        raise CandidateAdmissionRejected(
            "candidate admission runtime has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "base_native_runtime_contract",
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
        raise CandidateAdmissionRejected(
            "candidate admission runtime crossed its fixed boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["base_native_runtime_contract"], NATIVE.RUNTIME_SCHEMA,
        "candidate admission native Runtime-v6")
    _validate_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "candidate admission effective component registry")
    try:
        CI.validate_identity(
            body["profile_component_binding"], expected_namespace="VC")
    except (KeyError, TypeError, ValueError) as exc:
        raise CandidateAdmissionRejected(
            "candidate admission component binding is invalid") from exc
    components = body["components"]
    if (
            not isinstance(components, list) or not components or
            components != sorted(
                components, key=lambda row: row["logical_name"]) or
            len({row["logical_name"] for row in components}) !=
                len(components)):
        raise CandidateAdmissionRejected(
            "candidate admission source list is not canonical")
    for row in components:
        artifact = row["artifact"]
        _validate_reference(
            artifact, _SOURCE_PROFILES,
            "candidate admission source component",
            media_type=_SOURCE_MEDIA_TYPES[artifact["artifact_schema"]])
    if document["runtime_id"] != _content_id(
            _RUNTIME_PREFIX, _RUNTIME_TAG, body):
        raise CandidateAdmissionRejected(
            "candidate admission runtime ID changed")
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
            "base_native_runtime", "base-native-runtime",
            body["base_native_runtime_contract"]),
        _occurrence(
            "effective_component_registry", "effective-component-registry",
            body["effective_component_registry"]),
    ]
    rows.extend(
        _occurrence(
            "admission_profile_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(rows)


def validate_assurance(document):
    body = _validate_content_document(
        document, ASSURANCE_SCHEMA, "assurance_id", _ASSURANCE_PREFIX,
        _ASSURANCE_TAG, ASSURANCE_AUTHORITY)
    level = body["level"]
    proposition = (
        "fusion_category" if level == "F" else "braided_fusion_category")
    if (
            body["assurance_profile"] != _ASSURANCE_PROFILES[level] or
            body["asserted_proposition"] != proposition or
            body["target_validation_freshly_resolved"] is not True or
            body["candidate_admission_prerequisites_complete"] is not True or
            body["admission_decision_emitted"] is not False or
            body["category_algebra_recomputed"] is not False or
            body["solution_family_exhaustion_computed"] is not False or
            body["global_quotient_computed"] is not False):
        raise CandidateAdmissionRejected(
            "candidate admission assurance crossed its boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("target_validation", NATIVE.CLAIM_VALIDATION_SCHEMA),
            ("primary_claim", NATIVE.COMPACT.CLAIM_SCHEMA),
            ("semantic_subject", NATIVE.COMPACT.SEMANTIC_SUBJECT_SCHEMA),
            ("c6_assurance", NATIVE.ASSURANCE.ASSURANCE_SCHEMA),
            ("native_n_support", NATIVE.N_SUPPORT_SCHEMA),
            ("native_equivalence_context", NATIVE.CONTEXT_SUPPORT_SCHEMA)):
        _validate_reference(
            body[field], profile, "candidate assurance " + field)
    parent = body["fusion_admission_assurance"]
    if level == "F":
        if parent is not None:
            raise CandidateAdmissionRejected(
                "F admission assurance acquired an F parent")
    else:
        _validate_reference(
            parent, ASSURANCE_SCHEMA, "R admission assurance F parent")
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
        _occurrence("admission_runtime", "admission-runtime",
                    body["runtime_contract"]),
        _occurrence("target_validation", "target-validation",
                    body["target_validation"]),
    ]
    if body["fusion_admission_assurance"] is not None:
        rows.append(_occurrence(
            "fusion_admission_assurance", "fusion-admission-assurance",
            body["fusion_admission_assurance"]))
    return tuple(rows)


def validate_receipt(document):
    body = _validate_content_document(
        document, RECEIPT_SCHEMA, "receipt_id", _RECEIPT_PREFIX,
        _RECEIPT_TAG, RECEIPT_AUTHORITY)
    level = body["level"]
    if (
            body["receipt_profile"] != _RECEIPT_PROFILES[level] or
            body["decision"] != "CANDIDATE_VALIDATED_NOT_RELEASED" or
            body["candidate_admission_established"] is not True or
            body["released_admission_established"] is not False or
            body["presentation_level_only"] is not True or
            body["category_canon_membership_established"] is not False):
        raise CandidateAdmissionRejected(
            "candidate admission receipt crossed its boundary")
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("target_validation", NATIVE.CLAIM_VALIDATION_SCHEMA),
            ("admission_assurance", ASSURANCE_SCHEMA)):
        _validate_reference(body[field], profile, "candidate receipt " + field)
    parent = body["fusion_admission_receipt"]
    if level == "F":
        if parent is not None:
            raise CandidateAdmissionRejected(
                "F admission receipt acquired an F parent")
    else:
        _validate_reference(
            parent, RECEIPT_SCHEMA, "R admission receipt F parent")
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
        _occurrence("admission_runtime", "admission-runtime",
                    body["runtime_contract"]),
        _occurrence("target_validation", "target-validation",
                    body["target_validation"]),
        _occurrence("admission_assurance", "admission-assurance",
                    body["admission_assurance"]),
    ]
    if body["fusion_admission_receipt"] is not None:
        rows.append(_occurrence(
            "fusion_admission_receipt", "fusion-admission-receipt",
            body["fusion_admission_receipt"]))
    return tuple(rows)


def validate_manifest(document):
    body = _validate_content_document(
        document, MANIFEST_SCHEMA, "manifest_id", _MANIFEST_PREFIX,
        _MANIFEST_TAG, MANIFEST_AUTHORITY)
    admissions = body["admissions"]
    if (
            not isinstance(admissions, list) or
            len(admissions) not in {1, 2} or
            any(
                not isinstance(row, dict) or
                set(row) != {"level", "receipt", "target_validation"}
                for row in admissions) or
            [row["level"] for row in admissions] !=
                (["F"] if len(admissions) == 1 else ["F", "R"])):
        raise CandidateAdmissionRejected(
            "candidate admission manifest has invalid level accounting")
    for row in admissions:
        _validate_reference(
            row["receipt"], RECEIPT_SCHEMA,
            "candidate admission manifest receipt")
        _validate_reference(
            row["target_validation"], NATIVE.CLAIM_VALIDATION_SCHEMA,
            "candidate admission manifest target validation")
    scope = (
        "fusion-presentation" if len(admissions) == 1 else
        "braided-presentation-with-fusion-parent")
    edges = body["admission_edge_index"]
    expected_edges = [] if len(admissions) == 1 else [{
        "schema": "scientific-cr1-candidate-admission-edge@v1",
        "role": "fusion-admission-parent",
        "dependency_receipt": admissions[0]["receipt"],
        "dependent_receipt": admissions[1]["receipt"],
    }]
    if (
            body["candidate_scope"] != scope or
            body["root_receipt"] != admissions[-1]["receipt"] or
            body["receipt_count"] != len(admissions) or
            edges != expected_edges or
            body["receipt_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(admissions)) or
            body["dependency_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(edges)) or
            body["candidate_admission_complete"] is not True or
            body["released_admission_established"] is not False or
            body["current_view_established"] is not False or
            body["category_canon_membership_established"] is not False):
        raise CandidateAdmissionRejected(
            "candidate admission manifest accounting changed")
    _validate_reference(
        body["runtime_contract"], RUNTIME_SCHEMA,
        "candidate admission manifest runtime")
    _validate_reference(
        body["root_receipt"], RECEIPT_SCHEMA,
        "candidate admission manifest root")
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
        "admission_runtime", "admission-runtime",
        body["runtime_contract"])]
    rows.extend(
        _occurrence(
            "candidate_admission_receipt",
            "candidate-admission-receipt-" + row["level"].lower(),
            row["receipt"])
        for row in body["admissions"])
    rows.extend(
        _occurrence(
            "candidate_admission_target",
            "candidate-admission-target-" + row["level"].lower(),
            row["target_validation"])
        for row in body["admissions"])
    return tuple(rows)


def _resolved_raw(resolved, reference, label):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise CandidateAdmissionRejected(label + " lacks a resolved closure")
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise CandidateAdmissionRejected(
                label + " reference differs from resolved evidence")
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (KeyError, TypeError, ValueError) as exc:
        if isinstance(exc, CandidateAdmissionRejected):
            raise
        raise CandidateAdmissionRejected(label + " is absent") from exc
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise CandidateAdmissionRejected(label + " bytes changed")
    return raw


def _load_reference(resolved, reference, loader, id_field, label):
    try:
        document = loader(_resolved_raw(resolved, reference, label))
    except (KeyError, TypeError, ValueError) as exc:
        raise CandidateAdmissionRejected(
            label + " failed exact validation") from exc
    if document[id_field] != reference["artifact_id"]:
        raise CandidateAdmissionRejected(label + " identity changed")
    return document


def _registry_id(resolved):
    try:
        return resolved.manifest["body"]["profile_registry"]["artifact_id"]
    except (KeyError, TypeError, ValueError) as exc:
        raise CandidateAdmissionRejected(
            "candidate admission closure has no profile registry") from exc


def _require_admission_registry(resolved):
    if _registry_id(resolved) not in ACCEPTED_PROFILE_REGISTRY_IDS:
        raise CandidateAdmissionRejected(
            "candidate admission uses a different profile registry")


def _native_subclosure(resolved, target):
    """Recover one target's exact native 58-profile capability."""
    NATIVE.validate_claim_validation(target)
    registry_id = _registry_id(resolved)
    if registry_id in NATIVE.ACCEPTED_PROFILE_REGISTRY_IDS:
        NATIVE.validate_resolved_claim_validation(target, resolved)
        return resolved
    _require_admission_registry(resolved)
    if registry_id == CURRENT_COMBINED_PROFILE_REGISTRY_ID:
        import scalar_a1_release_current_direct_profile_registry \
            as current_profiles
        registry = current_profiles.compile_current_native_profile_registry_candidate()
    else:
        registry = NATIVE.compile_native_n_context_profile_registry_candidate()
    allowed = set(registry._profiles)
    target_reference = NATIVE.claim_validation_reference(target)
    outgoing = {}
    for edge in resolved.manifest["body"]["dependency_occurrences"]:
        outgoing.setdefault(edge["dependent_artifact_id"], []).append(
            edge["dependency_artifact_id"])
    reachable = set()
    pending = [target_reference["artifact_id"]]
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
            raise CandidateAdmissionRejected(
                "native claim-validation dependency escaped the 58 profiles")
        assignments.append(
            (reference, resolved.artifact_bytes(artifact_id)))
    native, _canonical = CLOSURE.build_and_resolve_closure(
        [target_reference], assignments, registry)
    NATIVE.validate_resolved_claim_validation(target, native)
    return native


def _assurance_document(runtime, target, *, fusion_assurance=None):
    validate_runtime(runtime)
    NATIVE.validate_claim_validation(target)
    target_body = target["body"]
    level = target_body["level"]
    if runtime["body"]["base_native_runtime_contract"] != (
            target_body["runtime_contract"]):
        raise CandidateAdmissionRejected(
            "admission runtime differs from target native runtime")
    if level == "F":
        if fusion_assurance is not None:
            raise CandidateAdmissionRejected(
                "F admission assurance received an F parent")
        parent_reference = None
    else:
        if fusion_assurance is None:
            raise CandidateAdmissionRejected(
                "R admission assurance lacks its F parent")
        validate_assurance(fusion_assurance)
        fusion_body = fusion_assurance["body"]
        if (
                fusion_body["level"] != "F" or
                fusion_body["route"] != target_body["route"] or
                fusion_body["target_validation"] !=
                    target_body["fusion_claim_validation"] or
                fusion_body["runtime_contract"] != runtime_reference(runtime)):
            raise CandidateAdmissionRejected(
                "R admission assurance changed its F parent")
        parent_reference = assurance_reference(fusion_assurance)
    body = {
        "activation": "release-candidate",
        "authority": ASSURANCE_AUTHORITY,
        "route": target_body["route"],
        "level": level,
        "assurance_profile": _ASSURANCE_PROFILES[level],
        "runtime_contract": runtime_reference(runtime),
        "target_validation": NATIVE.claim_validation_reference(target),
        "primary_claim": target_body["primary_claim"],
        "semantic_subject": target_body["semantic_subject"],
        "c6_assurance": target_body["c6_assurance"],
        "native_n_support": target_body["native_n_support"],
        "native_equivalence_context":
            target_body["native_equivalence_context"],
        "fusion_admission_assurance": parent_reference,
        "asserted_proposition": target_body["asserted_proposition"],
        "target_validation_freshly_resolved": True,
        "candidate_admission_prerequisites_complete": True,
        "admission_decision_emitted": False,
        "category_algebra_recomputed": False,
        "solution_family_exhaustion_computed": False,
        "global_quotient_computed": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": ASSURANCE_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "assurance_id": _content_id(
            _ASSURANCE_PREFIX, _ASSURANCE_TAG, body),
        "body": body,
    }
    return validate_assurance(document)


def _receipt_document(
        runtime, target, assurance, *, fusion_receipt=None):
    validate_runtime(runtime)
    NATIVE.validate_claim_validation(target)
    validate_assurance(assurance)
    target_body = target["body"]
    assurance_body = assurance["body"]
    level = target_body["level"]
    if (
            assurance_body["target_validation"] !=
                NATIVE.claim_validation_reference(target) or
            assurance_body["runtime_contract"] != runtime_reference(runtime)):
        raise CandidateAdmissionRejected(
            "candidate receipt changed its assurance target")
    if level == "F":
        if fusion_receipt is not None:
            raise CandidateAdmissionRejected(
                "F admission receipt received an F parent")
        parent_reference = None
    else:
        if fusion_receipt is None:
            raise CandidateAdmissionRejected(
                "R admission receipt lacks its F parent")
        validate_receipt(fusion_receipt)
        fusion_body = fusion_receipt["body"]
        if (
                fusion_body["level"] != "F" or
                fusion_body["route"] != target_body["route"] or
                fusion_body["target_validation"] !=
                    target_body["fusion_claim_validation"] or
                fusion_body["admission_assurance"] !=
                    assurance_body["fusion_admission_assurance"] or
                fusion_body["runtime_contract"] != runtime_reference(runtime)):
            raise CandidateAdmissionRejected(
                "R admission receipt changed its F parent")
        parent_reference = receipt_reference(fusion_receipt)
    body = {
        "activation": "release-candidate",
        "authority": RECEIPT_AUTHORITY,
        "route": target_body["route"],
        "level": level,
        "receipt_profile": _RECEIPT_PROFILES[level],
        "runtime_contract": runtime_reference(runtime),
        "target_validation": NATIVE.claim_validation_reference(target),
        "admission_assurance": assurance_reference(assurance),
        "fusion_admission_receipt": parent_reference,
        "decision": "CANDIDATE_VALIDATED_NOT_RELEASED",
        "candidate_admission_established": True,
        "released_admission_established": False,
        "presentation_level_only": True,
        "category_canon_membership_established": False,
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
        raise CandidateAdmissionRejected(
            "candidate admission requires F or exact F/R receipts")
    for receipt in receipts:
        validate_receipt(receipt)
    levels = [receipt["body"]["level"] for receipt in receipts]
    if levels != (["F"] if len(receipts) == 1 else ["F", "R"]):
        raise CandidateAdmissionRejected(
            "candidate admission receipt levels are not F or F/R")
    route = receipts[0]["body"]["route"]
    runtime_ref = runtime_reference(runtime)
    if any(
            receipt["body"]["route"] != route or
            receipt["body"]["runtime_contract"] != runtime_ref
            for receipt in receipts):
        raise CandidateAdmissionRejected(
            "candidate admission manifest crossed route or runtime")
    if len(receipts) == 2 and receipts[1]["body"][
            "fusion_admission_receipt"] != receipt_reference(receipts[0]):
        raise CandidateAdmissionRejected(
            "candidate admission manifest changed the F-to-R edge")
    admissions = [
        {"level": receipt["body"]["level"],
         "receipt": receipt_reference(receipt),
         "target_validation": receipt["body"]["target_validation"]}
        for receipt in receipts]
    edges = [] if len(receipts) == 1 else [{
        "schema": "scientific-cr1-candidate-admission-edge@v1",
        "role": "fusion-admission-parent",
        "dependency_receipt": admissions[0]["receipt"],
        "dependent_receipt": admissions[1]["receipt"],
    }]
    body = {
        "activation": "release-candidate",
        "authority": MANIFEST_AUTHORITY,
        "route": route,
        "candidate_scope": (
            "fusion-presentation" if len(receipts) == 1 else
            "braided-presentation-with-fusion-parent"),
        "runtime_contract": runtime_ref,
        "admissions": admissions,
        "root_receipt": admissions[-1]["receipt"],
        "receipt_count": len(admissions),
        "admission_edge_index": edges,
        "receipt_accounting_sha256":
            _sha256(CI.canonical_bytes(admissions)),
        "dependency_accounting_sha256":
            _sha256(CI.canonical_bytes(edges)),
        "candidate_admission_complete": True,
        "released_admission_established": False,
        "current_view_established": False,
        "category_canon_membership_established": False,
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
        document, resolved, active, validated, native_validated):
    validate_assurance(document)
    _require_admission_registry(resolved)
    _resolved_raw(
        resolved, assurance_reference(document),
        "resolved candidate admission assurance")
    assurance_id = document["assurance_id"]
    if assurance_id in validated:
        return document
    if assurance_id in active:
        raise CandidateAdmissionRejected(
            "candidate admission assurance parent cycle detected")
    active.add(assurance_id)
    try:
        body = document["body"]
        runtime = _load_reference(
            resolved, body["runtime_contract"], loads_runtime, "runtime_id",
            "candidate admission runtime")
        target = _load_reference(
            resolved, body["target_validation"],
            NATIVE.loads_claim_validation, "claim_validation_id",
            "candidate admission target")
        fusion = None
        if body["fusion_admission_assurance"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_admission_assurance"],
                loads_assurance, "assurance_id",
                "candidate admission F assurance")
        expected = _assurance_document(
            runtime, target, fusion_assurance=fusion)
        if expected != document:
            raise CandidateAdmissionRejected(
                "candidate admission assurance differs from exact joins")
        target_id = target["claim_validation_id"]
        if target_id not in native_validated:
            _native_subclosure(resolved, target)
            native_validated.add(target_id)
            fusion_reference = target["body"]["fusion_claim_validation"]
            if fusion_reference is not None:
                # Native R validation recursively validates this exact F node.
                native_validated.add(fusion_reference["artifact_id"])
        if fusion is not None:
            _validate_resolved_assurance(
                fusion, resolved, active, validated, native_validated)
        validated.add(assurance_id)
    finally:
        active.remove(assurance_id)
    return document


def validate_resolved_assurance(document, resolved):
    return _validate_resolved_assurance(
        document, resolved, set(), set(), set())


def _validate_resolved_receipt(
        document, resolved, active, validated, assurance_active,
        assurance_validated, native_validated):
    validate_receipt(document)
    _require_admission_registry(resolved)
    _resolved_raw(
        resolved, receipt_reference(document),
        "resolved candidate admission receipt")
    receipt_id = document["receipt_id"]
    if receipt_id in validated:
        return document
    if receipt_id in active:
        raise CandidateAdmissionRejected(
            "candidate admission receipt parent cycle detected")
    active.add(receipt_id)
    try:
        body = document["body"]
        runtime = _load_reference(
            resolved, body["runtime_contract"], loads_runtime, "runtime_id",
            "candidate receipt runtime")
        target = _load_reference(
            resolved, body["target_validation"],
            NATIVE.loads_claim_validation, "claim_validation_id",
            "candidate receipt target")
        assurance = _load_reference(
            resolved, body["admission_assurance"], loads_assurance,
            "assurance_id", "candidate receipt assurance")
        fusion = None
        if body["fusion_admission_receipt"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_admission_receipt"], loads_receipt,
                "receipt_id", "candidate receipt F parent")
        expected = _receipt_document(
            runtime, target, assurance, fusion_receipt=fusion)
        if expected != document:
            raise CandidateAdmissionRejected(
                "candidate admission receipt differs from exact joins")
        _validate_resolved_assurance(
            assurance, resolved, assurance_active, assurance_validated,
            native_validated)
        if fusion is not None:
            _validate_resolved_receipt(
                fusion, resolved, active, validated, assurance_active,
                assurance_validated, native_validated)
        validated.add(receipt_id)
    finally:
        active.remove(receipt_id)
    return document


def validate_resolved_receipt(document, resolved):
    return _validate_resolved_receipt(
        document, resolved, set(), set(), set(), set(), set())


def validate_resolved_manifest(document, resolved):
    validate_manifest(document)
    _require_admission_registry(resolved)
    _resolved_raw(
        resolved, manifest_reference(document),
        "resolved candidate admission manifest")
    body = document["body"]
    runtime = _load_reference(
        resolved, body["runtime_contract"], loads_runtime, "runtime_id",
        "candidate manifest runtime")
    receipts = [
        _load_reference(
            resolved, row["receipt"], loads_receipt, "receipt_id",
            "candidate manifest " + row["level"] + " receipt")
        for row in body["admissions"]]
    expected = _manifest_document(runtime, receipts)
    if expected != document:
        raise CandidateAdmissionRejected(
            "candidate admission manifest differs from exact joins")
    assurance_active = set()
    assurance_validated = set()
    native_validated = set()
    _validate_resolved_receipt(
        receipts[-1], resolved, set(), set(), assurance_active,
        assurance_validated, native_validated)
    return document


_SESSION_FACTORY_TOKEN = object()


class CandidateAdmissionSession:
    """One process-local candidate-admission construction session."""

    __slots__ = ("_native_resolved", "_runtime_raw", "_sealed")

    def __init__(
            self, native_resolved, runtime_capability, *, _factory_token=None):
        if _factory_token is not _SESSION_FACTORY_TOKEN:
            raise CandidateAdmissionRejected(
                "candidate admission session lacks its fixed factory")
        if not isinstance(
                runtime_capability, ValidatedCandidateAdmissionRuntime):
            raise CandidateAdmissionRejected(
                "candidate admission session lacks its runtime capability")
        runtime_document = loads_runtime(runtime_capability._raw)
        current = runtime_document["body"]["profile_registry"][
            "registry_id"] == CURRENT_COMBINED_PROFILE_REGISTRY_ID
        expected_native = (
            NATIVE.CURRENT_COMBINED_PROFILE_REGISTRY_ID if current else
            NATIVE.COMBINED_PROFILE_REGISTRY_ID)
        if _registry_id(native_resolved) != expected_native:
            raise CandidateAdmissionRejected(
                "candidate admission construction requires native 58 evidence")
        object.__setattr__(self, "_native_resolved", native_resolved)
        object.__setattr__(self, "_runtime_raw", runtime_capability._raw)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("candidate admission session is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("candidate admission session is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("candidate admission session is process-local")

    def build_admissions(self, fusion_validation, braided_validation=None):
        runtime = loads_runtime(self._runtime_raw)
        NATIVE.validate_claim_validation(fusion_validation)
        if fusion_validation["body"]["level"] != "F":
            raise CandidateAdmissionRejected(
                "candidate admission F target has the wrong level")
        if runtime["body"]["base_native_runtime_contract"] != (
                fusion_validation["body"]["runtime_contract"]):
            raise CandidateAdmissionRejected(
                "candidate admission target uses another native runtime")
        if braided_validation is None:
            NATIVE.validate_resolved_claim_validation(
                fusion_validation, self._native_resolved)
        else:
            NATIVE.validate_claim_validation(braided_validation)
            fusion_body = fusion_validation["body"]
            braided_body = braided_validation["body"]
            if (
                    braided_body["level"] != "R" or
                    braided_body["fusion_claim_validation"] !=
                        NATIVE.claim_validation_reference(fusion_validation) or
                    braided_body["route"] != fusion_body["route"] or
                    braided_body["runtime_contract"] !=
                        fusion_body["runtime_contract"] or
                    braided_body["native_n_support"] !=
                        fusion_body["native_n_support"] or
                    braided_body["native_equivalence_context"] !=
                        fusion_body["native_equivalence_context"]):
                raise CandidateAdmissionRejected(
                    "candidate admission R target changed its F parent")
            _resolved_raw(
                self._native_resolved,
                NATIVE.claim_validation_reference(fusion_validation),
                "candidate admission exact F target")
            # The native R replay recursively validates its exact F parent.
            NATIVE.validate_resolved_claim_validation(
                braided_validation, self._native_resolved)
        fusion_assurance = _assurance_document(runtime, fusion_validation)
        fusion_receipt = _receipt_document(
            runtime, fusion_validation, fusion_assurance)
        if braided_validation is None:
            manifest = _manifest_document(runtime, [fusion_receipt])
            return {
                "fusion_assurance": fusion_assurance,
                "fusion_receipt": fusion_receipt,
                "braided_assurance": None,
                "braided_receipt": None,
                "manifest": manifest,
            }
        braided_assurance = _assurance_document(
            runtime, braided_validation,
            fusion_assurance=fusion_assurance)
        braided_receipt = _receipt_document(
            runtime, braided_validation, braided_assurance,
            fusion_receipt=fusion_receipt)
        manifest = _manifest_document(
            runtime, [fusion_receipt, braided_receipt])
        return {
            "fusion_assurance": fusion_assurance,
            "fusion_receipt": fusion_receipt,
            "braided_assurance": braided_assurance,
            "braided_receipt": braided_receipt,
            "manifest": manifest,
        }


def open_candidate_admission_session(
        native_resolved, *, runtime_capability):
    return CandidateAdmissionSession(
        native_resolved, runtime_capability,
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
            "fixed-candidate-admission-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def overlay_artifact_profiles():
    return (
        _profile(
            ASSURANCE_SCHEMA, (
                ("admission_runtime", (RUNTIME_SCHEMA,)),
                ("fusion_admission_assurance", (ASSURANCE_SCHEMA,)),
                ("target_validation", (NATIVE.CLAIM_VALIDATION_SCHEMA,)),
            ), loads_assurance, assurance_occurrences,
            "candidate-admission-assurance-content-address@v1"),
        _profile(
            RECEIPT_SCHEMA, (
                ("admission_assurance", (ASSURANCE_SCHEMA,)),
                ("admission_runtime", (RUNTIME_SCHEMA,)),
                ("fusion_admission_receipt", (RECEIPT_SCHEMA,)),
                ("target_validation", (NATIVE.CLAIM_VALIDATION_SCHEMA,)),
            ), loads_receipt, receipt_occurrences,
            "candidate-admission-receipt-content-address@v1"),
        _profile(
            MANIFEST_SCHEMA, (
                ("admission_runtime", (RUNTIME_SCHEMA,)),
                ("candidate_admission_receipt", (RECEIPT_SCHEMA,)),
                ("candidate_admission_target", (
                    NATIVE.CLAIM_VALIDATION_SCHEMA,)),
            ), loads_manifest, manifest_occurrences,
            "candidate-admission-manifest-content-address@v1"),
        _profile(
            RUNTIME_SCHEMA, (
                ("admission_profile_component", _SOURCE_PROFILES),
                ("base_native_runtime", (NATIVE.RUNTIME_SCHEMA,)),
                ("effective_component_registry", (
                    "json-document-source@v1",)),
            ), loads_runtime, runtime_occurrences,
            "candidate-admission-runtime-content-address@v1"),
    )


def _compile_unchecked():
    base = NATIVE.compile_native_n_context_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise CandidateAdmissionRejected(
            "candidate admission overlay profile count changed")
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
        raise CandidateAdmissionRejected(
            "candidate admission changed the immutable 58-profile base")
    expected = {
        *base_rows, ASSURANCE_SCHEMA, RECEIPT_SCHEMA, MANIFEST_SCHEMA,
        RUNTIME_SCHEMA,
    }
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise CandidateAdmissionRejected(
            "candidate admission combined profile universe changed")
    return registry


def compile_candidate_admission_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise CandidateAdmissionRejected(
            "candidate admission profile registry differs from its binding")
    return registry
