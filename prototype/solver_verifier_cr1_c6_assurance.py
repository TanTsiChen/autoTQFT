"""No-algebra assurance join for receipt-backed primary and C6 evidence."""

import copy
import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6 as C6
import solver_verifier_cr1_independent_c6_records as C6_RECORDS
import solver_verifier_cr1_successor_adapter as ADAPTER
import solver_verifier_cr1_successor_compact as COMPACT
import solver_verifier_cr1_successor_compact_c6 as C6_COMPACT
import solver_verifier_cr1_successor_records as RECORDS
import solver_verifier_cr1_successor_resolved as RESOLVED


RUNTIME_SCHEMA = "atlas-c6-assurance-runtime-contract@v1-candidate"
ASSURANCE_SCHEMA = "scientific-cr1-c6-assurance-composite@v1-candidate"
RUNTIME_AUTHORITY = (
    "source_bound_c6_assurance_runtime_no_verdict_no_writer")
ASSURANCE_AUTHORITY = (
    "primary_and_independent_exact_agreement_no_admission")
ASSURANCE_SCOPE = (
    "receipt_backed_scalar_a1_primary_claim_and_independent_c6_exact_join")

BASE_PROFILE_COUNT = C6_COMPACT.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 2
COMBINED_PROFILE_COUNT = 49
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "6ba5f29e7e53b1bd5a1c184fb2c8a4d78bba7803700dbb9b0e356c7f1daec612")
CURRENT_COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "5696d4f51e9c1979ebb0c8f51ab37aa39e2873a88b127dac4fbb2ac3653ab166")
ACCEPTED_PROFILE_REGISTRY_IDS = frozenset({
    COMBINED_PROFILE_REGISTRY_ID,
    CURRENT_COMBINED_PROFILE_REGISTRY_ID,
})

_RUNTIME_PREFIX = "atlas-c6-assurance-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-c6-assurance-runtime@v1"
_ASSURANCE_PREFIX = "cr1-c6-assurance-sha256-"
_ASSURANCE_TAG = "autotqft-cr1-c6-assurance@v1"

_ASSURANCE_PROFILES = {
    "F": "fusion-category-primary-and-independent-exact-agreement@v1",
    "R": (
        "braided-fusion-category-primary-and-independent-exact-agreement@v1"),
}
_PROPOSITIONS = {
    "F": ("fusion_category", "fusion-category-validity@v1"),
    "R": ("braided_fusion_category", "braided-fusion-category-validity@v1"),
}
_SOURCE_PROFILES = C6_RECORDS._SOURCE_PROFILES
_PRIMARY_IMPLEMENTATION_SCHEMAS = (
    C6_RECORDS._PRIMARY_IMPLEMENTATION_SCHEMAS)

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "scientific_cr1_c6_assurance_v1_candidate.schema.json")


class C6AssuranceRejected(ValueError):
    """The primary/independent exact-evidence join failed closed."""


_FIXED_RUNTIME_FACTORY_TOKEN = object()


class ValidatedAssuranceRuntime:
    """Nonserializable capability issued only by the fixed Runtime-v5 loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _FIXED_RUNTIME_FACTORY_TOKEN:
            raise C6AssuranceRejected(
                "C6 assurance runtime lacks its fixed source-bound loader")
        validate_runtime(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError(
                "C6 assurance runtime capabilities are immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("C6 assurance runtime capabilities are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("C6 assurance runtime capabilities are process-local")

    def __copy__(self):
        raise TypeError("C6 assurance runtime capabilities cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("C6 assurance runtime capabilities cannot be copied")


def _open_fixed_runtime(document, *, _factory_token=None):
    return ValidatedAssuranceRuntime(
        document, _factory_token=_factory_token)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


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
        raise C6AssuranceRejected(
            "C6 assurance schema rejected the document") from exc


def _loads_exact(raw):
    if not isinstance(raw, bytes):
        raise C6AssuranceRejected("C6 assurance artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise C6AssuranceRejected(
            "C6 assurance artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise C6AssuranceRejected(
            "C6 assurance artifact bytes are not canonical")
    return document


def _validate_reference(reference, expected, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise C6AssuranceRejected(label + " is not an exact reference") \
            from exc
    allowed = {expected} if isinstance(expected, str) else set(expected)
    if reference["artifact_schema"] not in allowed:
        raise C6AssuranceRejected(label + " has the wrong artifact profile")
    if media_type is not None and reference["media_type"] != media_type:
        raise C6AssuranceRejected(label + " has the wrong media type")
    return reference


def _validate_no_authority(body):
    for field in (
            "scientific_authority", "category_identity_authority",
            "equivalence_authority", "admission_authority",
            "current_view_authority", "released_authority",
            "writer_authority", "product_authority"):
        if body.get(field) is not False:
            raise C6AssuranceRejected(
                "C6 assurance crossed authority at " + field)


def validate_runtime(document):
    _schema_validate(document)
    if document.get("schema") != RUNTIME_SCHEMA:
        raise C6AssuranceRejected("C6 assurance runtime has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "base_c6_profile_runtime_contract",
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "exact_source_bytes_required", "caller_selected_callbacks",
        "category_algebra_recomputed", "scientific_authority",
        "category_identity_authority", "equivalence_authority",
        "admission_authority", "current_view_authority",
        "released_authority", "writer_authority", "product_authority",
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
        raise C6AssuranceRejected(
            "C6 assurance runtime crossed its fixed boundary")
    _validate_reference(
        body["base_c6_profile_runtime_contract"],
        C6_RECORDS.PROFILE_RUNTIME_SCHEMA,
        "C6 assurance base RuntimeContract", media_type="application/json")
    _validate_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "C6 assurance effective component registry",
        media_type="application/json")
    try:
        CI.validate_identity(
            body["profile_component_binding"], expected_namespace="VC")
    except ValueError as exc:
        raise C6AssuranceRejected(
            "C6 assurance profile component binding is invalid") from exc
    components = body["components"]
    names = [row.get("logical_name") for row in components]
    if (
            names != sorted(names) or len(names) != len(set(names)) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"}
                for row in components)):
        raise C6AssuranceRejected(
            "C6 assurance runtime source list is not canonical")
    for row in components:
        _validate_reference(
            row["artifact"], _SOURCE_PROFILES,
            "C6 assurance runtime source")
    _validate_no_authority(body)
    if document["runtime_id"] != _content_id(
            _RUNTIME_PREFIX, _RUNTIME_TAG, body):
        raise C6AssuranceRejected(
            "C6 assurance runtime identity does not bind its body")
    return document


def loads_runtime(raw):
    return validate_runtime(_loads_exact(raw))


def runtime_reference(document):
    validate_runtime(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["runtime_id"], RUNTIME_SCHEMA, raw)


def runtime_occurrences(document):
    validate_runtime(document)
    body = document["body"]
    rows = [
        ("base_c6_profile_runtime", "base-c6-profile-runtime",
         body["base_c6_profile_runtime_contract"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    rows.extend(
        ("assurance_profile_component", "component-%08d" % index,
         row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(_occurrence(*row) for row in rows)


def validate_assurance(document):
    _schema_validate(document)
    if document.get("schema") != ASSURANCE_SCHEMA:
        raise C6AssuranceRejected("C6 assurance has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "scope", "route", "level",
        "assurance_profile", "assurance_runtime",
        "primary_successor_runtime", "c6_profile_runtime",
        "primary_claim", "primary_support", "direct_c7_result",
        "semantic_subject", "presentation_evidence", "primary_receipt",
        "primary_implementation", "c6_wrapper",
        "independent_implementation", "independent_receipt_id",
        "logical_coordinates", "fusion_assurance", "asserted_proposition",
        "primary_outcome", "independent_outcome",
        "primary_claim_resolved_validation_performed",
        "independent_wrapper_resolved_validation_performed",
        "exact_cross_lane_agreement",
        "independent_mathematical_replay_consumed",
        "native_compact_n_context_consumed", "admission_eligible",
        "assurance_fold_recomputed_c7", "category_algebra_recomputed",
        "solution_family_exhaustion_computed", "global_quotient_computed",
        "scientific_authority", "category_identity_authority",
        "equivalence_authority", "admission_authority",
        "current_view_authority", "released_authority", "writer_authority",
        "product_authority",
    }
    level = body.get("level")
    route = body.get("route")
    if (
            set(body) != required or
            body["activation"] != "proposal-only" or
            body["authority"] != ASSURANCE_AUTHORITY or
            body["scope"] != ASSURANCE_SCOPE or
            route not in {ADAPTER.SCALAR_ROUTE, ADAPTER.A1_ROUTE} or
            level not in {"F", "R"} or
            body["assurance_profile"] != _ASSURANCE_PROFILES[level] or
            body["asserted_proposition"] != _PROPOSITIONS[level][0] or
            body["primary_outcome"] != "PROVED" or
            body["independent_outcome"] != "PROVED"):
        raise C6AssuranceRejected(
            "C6 assurance route or proposition changed")
    reference_fields = (
        ("assurance_runtime", RUNTIME_SCHEMA),
        ("primary_successor_runtime", COMPACT.RUNTIME_SCHEMA),
        ("c6_profile_runtime", C6_RECORDS.PROFILE_RUNTIME_SCHEMA),
        ("primary_claim", COMPACT.CLAIM_SCHEMA),
        ("primary_support", COMPACT.SUPPORT_SCHEMA),
        ("direct_c7_result", COMPACT.C7_RESULT_SCHEMA),
        ("semantic_subject", COMPACT.SEMANTIC_SUBJECT_SCHEMA),
        ("presentation_evidence", COMPACT.ADAPTER_SCHEMA),
        ("primary_receipt", CONTRACT.RECEIPT_SCHEMA),
        ("primary_implementation", _PRIMARY_IMPLEMENTATION_SCHEMAS),
        ("c6_wrapper", C6_RECORDS.WRAPPER_SCHEMA),
        ("independent_implementation", C6.IMPLEMENTATION_SCHEMA),
    )
    for field, schemas in reference_fields:
        _validate_reference(
            body[field], schemas, "C6 assurance " + field,
            media_type="application/json")
    expected_levels = (
        ("N", "F", "R") if route == ADAPTER.A1_ROUTE or level == "R"
        else ("N", "F"))
    logical = body["logical_coordinates"]
    if (
            not isinstance(logical, list) or
            tuple(row.get("level") for row in logical) != expected_levels or
            any(not isinstance(row, dict) or
                set(row) != {"level", "presentation"}
                for row in logical)):
        raise C6AssuranceRejected(
            "C6 assurance logical-coordinate universe changed")
    logical_schemas = {
        "N": C6.N_LOGICAL_SCHEMA,
        "F": C6.F_LOGICAL_SCHEMA,
        "R": C6.R_LOGICAL_SCHEMA,
    }
    for row in logical:
        _validate_reference(
            row["presentation"], logical_schemas[row["level"]],
            "C6 assurance logical " + row["level"],
            media_type="application/json")
    fusion = body["fusion_assurance"]
    if level == "F":
        if fusion is not None:
            raise C6AssuranceRejected("F assurance acquired an F parent")
    else:
        _validate_reference(
            fusion, ASSURANCE_SCHEMA, "R assurance F parent",
            media_type="application/json")
    if not isinstance(body["independent_receipt_id"], str) or not body[
            "independent_receipt_id"]:
        raise C6AssuranceRejected(
            "C6 assurance independent receipt identity is absent")
    true_fields = (
        "primary_claim_resolved_validation_performed",
        "independent_wrapper_resolved_validation_performed",
        "exact_cross_lane_agreement",
        "independent_mathematical_replay_consumed",
    )
    false_fields = (
        "native_compact_n_context_consumed", "admission_eligible",
        "assurance_fold_recomputed_c7", "category_algebra_recomputed",
        "solution_family_exhaustion_computed", "global_quotient_computed",
    )
    if (any(body[field] is not True for field in true_fields) or
            any(body[field] is not False for field in false_fields)):
        raise C6AssuranceRejected(
            "C6 assurance crossed its evidence-only boundary")
    _validate_no_authority(body)
    if document["assurance_id"] != _content_id(
            _ASSURANCE_PREFIX, _ASSURANCE_TAG, body):
        raise C6AssuranceRejected(
            "C6 assurance identity does not bind its body")
    return document


def loads_assurance(raw):
    return validate_assurance(_loads_exact(raw))


def assurance_reference(document):
    validate_assurance(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["assurance_id"], ASSURANCE_SCHEMA, raw)


def assurance_occurrences(document):
    validate_assurance(document)
    body = document["body"]
    rows = [
        ("assurance_runtime", "assurance-runtime", body["assurance_runtime"]),
        ("primary_successor_runtime", "primary-successor-runtime",
         body["primary_successor_runtime"]),
        ("c6_profile_runtime", "c6-profile-runtime",
         body["c6_profile_runtime"]),
        ("primary_claim", "primary-claim", body["primary_claim"]),
        ("primary_support", "primary-support", body["primary_support"]),
        ("direct_c7_result", "direct-c7-result", body["direct_c7_result"]),
        ("semantic_subject", "semantic-subject", body["semantic_subject"]),
        ("presentation_evidence", "presentation-evidence",
         body["presentation_evidence"]),
        ("primary_receipt", "primary-receipt", body["primary_receipt"]),
        ("primary_implementation", "primary-implementation",
         body["primary_implementation"]),
        ("c6_wrapper", "c6-wrapper", body["c6_wrapper"]),
        ("independent_implementation", "independent-implementation",
         body["independent_implementation"]),
    ]
    rows.extend(
        ("logical_coordinate", "logical-%s" % row["level"].lower(),
         row["presentation"])
        for row in body["logical_coordinates"])
    if body["fusion_assurance"] is not None:
        rows.append((
            "fusion_assurance", "fusion-assurance",
            body["fusion_assurance"]))
    return tuple(_occurrence(*row) for row in rows)


def _resolved_raw(resolved, reference, label):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise C6AssuranceRejected(label + " requires an exact resolved closure")
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise C6AssuranceRejected(
                label + " reference differs from the resolved closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        raise C6AssuranceRejected(label + " is outside the resolved closure") \
            from exc
    if CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"]) != reference:
        raise C6AssuranceRejected(label + " differs from its exact bytes")
    return raw


def _load_reference(resolved, reference, loader, id_field, label):
    try:
        document = loader(_resolved_raw(resolved, reference, label))
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        if isinstance(exc, C6AssuranceRejected):
            raise
        raise C6AssuranceRejected(label + " failed exact validation") from exc
    if document[id_field] != reference["artifact_id"]:
        raise C6AssuranceRejected(label + " outer identity changed")
    return document


def _same(left, right, label):
    if left != right:
        raise C6AssuranceRejected(label + " exact join changed")


def _row(rows, level, value_field, label):
    matches = [row for row in rows if row.get("level") == level]
    if len(matches) != 1:
        raise C6AssuranceRejected(label + " did not resolve exactly once")
    return matches[0][value_field]


def _join_projection(
        claim, wrapper, primary_resolved, c6_resolved, assurance_runtime,
        *, fusion_assurance=None):
    """Return the fixed assurance body after exact cross-closure joins.

    The compact primary claim is validated in its native 37-profile closure,
    while the independent wrapper is validated in its native 47-profile
    closure.  This join never treats a larger descendant registry as if it
    were the original validator capability.
    """
    COMPACT.validate_claim(claim)
    C6_RECORDS.validate_wrapper(wrapper)
    level = claim["body"]["level"]
    if wrapper["body"]["level"] != level:
        raise C6AssuranceRejected("claim and C6 wrapper levels differ")

    claim_reference = RECORDS.claim_reference(claim)
    _resolved_raw(
        primary_resolved, claim_reference, "C6 assurance primary claim")
    wrapper_reference = C6_RECORDS.wrapper_reference(wrapper)
    _resolved_raw(
        c6_resolved, wrapper_reference, "C6 assurance C6 wrapper")

    claim_body = claim["body"]
    support = _load_reference(
        primary_resolved, claim_body["support_record"], COMPACT.loads_support,
        "support_id", "C6 assurance primary support")
    support_body = support["body"]
    c7 = _load_reference(
        primary_resolved, support_body["direct_c7_result"],
        COMPACT.loads_c7_result,
        "result_id", "C6 assurance direct C7 result")
    c7_body = c7["body"]
    semantic_subject = _load_reference(
        primary_resolved, claim_body["semantic_subject"],
        COMPACT.loads_semantic_subject, "semantic_subject_id",
        "C6 assurance semantic subject")
    adapter = _load_reference(
        primary_resolved, c7_body["presentation_evidence"],
        COMPACT.loads_adapter,
        "adapter_record_id", "C6 assurance presentation evidence")
    try:
        adapter_body = ADAPTER.adapter_record_identity(adapter)["payload"]
    except (KeyError, TypeError, ValueError) as exc:
        raise C6AssuranceRejected(
            "C6 assurance adapter identity is invalid") from exc

    wrapper_body = wrapper["body"]
    current_adapter = _row(
        wrapper_body["adapter_records"], level, "record",
        "C6 assurance wrapper adapter")
    c6_adapter_raw = _resolved_raw(
        c6_resolved, current_adapter, "C6 assurance C6 adapter")
    primary_adapter_raw = _resolved_raw(
        primary_resolved, c7_body["presentation_evidence"],
        "C6 assurance primary adapter")
    primary_row = next(
        (row for row in wrapper_body["primary_evidence"]
         if row.get("level") == level), None)
    if primary_row is None:
        raise C6AssuranceRejected(
            "C6 assurance wrapper primary evidence is absent")
    primary_receipt = _load_reference(
        c6_resolved, primary_row["receipt"], CONTRACT.loads_exact_document,
        "receipt_id", "C6 assurance primary receipt")
    try:
        CONTRACT.validate_verification_receipt(primary_receipt)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise C6AssuranceRejected(
            "C6 assurance primary receipt is invalid") from exc
    _resolved_raw(
        c6_resolved, primary_row["implementation"],
        "C6 assurance primary implementation")
    _load_reference(
        c6_resolved, wrapper_body["implementation"],
        C6_RECORDS.loads_implementation, "implementation_id",
        "C6 assurance independent implementation")
    c6_runtime = _load_reference(
        c6_resolved, wrapper_body["closure_runtime_contract"],
        C6_RECORDS.loads_profile_runtime, "runtime_id",
        "C6 assurance C6 profile RuntimeContract")
    _load_reference(
        primary_resolved, claim_body["runtime_contract"],
        COMPACT.loads_runtime,
        "runtime_id", "C6 assurance successor RuntimeContract")

    route = wrapper_body["route"]
    proposition, receipt_profile = _PROPOSITIONS[level]
    independent_receipt = wrapper_body["embedded_receipt"]
    if (
            support_body["level"] != level or c7_body["level"] != level or
            adapter_body["record_level"] != level or
            adapter_body["route"] != route or
            claim_body["asserted_proposition"] != proposition or
            claim_body["asserted_value"] != "PROVED" or
            independent_receipt["body"]["proposition_profile"] !=
                receipt_profile or
            independent_receipt["body"]["outcome"] != "PROVED" or
            wrapper_body["receipt_outcome"] != "PROVED"):
        raise C6AssuranceRejected(
            "C6 assurance proposition or outcome differs")
    for left, right, label in (
            (claim_body["support_record"], RECORDS.support_reference(support),
             "claim/support"),
            (claim_body["runtime_contract"], support_body["runtime_contract"],
             "claim/support runtime"),
            (claim_body["semantic_subject"], support_body["semantic_subject"],
             "claim/support subject"),
            (support_body["direct_c7_result"],
             COMPACT.c7_result_reference(c7), "support/C7"),
            (support_body["runtime_contract"], c7_body["runtime_contract"],
             "support/C7 runtime"),
            (support_body["semantic_subject"], c7_body["semantic_subject"],
             "support/C7 subject"),
            (claim_body["semantic_subject"],
             COMPACT.semantic_subject_reference(semantic_subject),
             "claim/semantic subject"),
            (c7_body["presentation_evidence"], current_adapter,
             "C7/C6 adapter"),
            (adapter_body["source_receipt_reference"],
             primary_row["receipt"], "adapter/primary receipt"),
            (adapter_body["source_receipt"]["body"]["implementation"],
             primary_row["implementation"],
             "adapter/primary implementation"),
            (wrapper_body["closure_runtime_contract"],
             assurance_runtime["body"]["base_c6_profile_runtime_contract"],
             "assurance/C6 profile runtime"),
            (c6_runtime["body"]["base_successor_runtime_contract"],
             claim_body["runtime_contract"],
             "C6/primary successor runtime")):
        _same(left, right, label)
    if c6_adapter_raw != primary_adapter_raw:
        raise C6AssuranceRejected(
            "C6 assurance adapter bytes differ across native closures")
    if _resolved_raw(
            primary_resolved, primary_row["receipt"],
            "C6 assurance primary-closure receipt") != _resolved_raw(
                c6_resolved, primary_row["receipt"],
                "C6 assurance C6-closure receipt"):
        raise C6AssuranceRejected(
            "C6 assurance receipt bytes differ across native closures")
    if _resolved_raw(
            primary_resolved, primary_row["implementation"],
            "C6 assurance primary-closure implementation") != _resolved_raw(
                c6_resolved, primary_row["implementation"],
                "C6 assurance C6-closure implementation"):
        raise C6AssuranceRejected(
            "C6 assurance implementation bytes differ across native closures")
    if primary_row["implementation"] == wrapper_body["implementation"]:
        raise C6AssuranceRejected(
            "C6 assurance repeated the primary implementation")
    if primary_receipt["body"]["outcome"] != "PROVED":
        raise C6AssuranceRejected(
            "C6 assurance primary receipt is not proved")

    if level == "F":
        if fusion_assurance is not None:
            raise C6AssuranceRejected("F assurance received an F assurance")
        fusion_reference = None
    else:
        if fusion_assurance is None:
            raise C6AssuranceRejected("R assurance lacks its F assurance")
        validate_assurance(fusion_assurance)
        fusion_body = fusion_assurance["body"]
        fusion_claim = _load_reference(
            primary_resolved, claim_body["required_parent_claim"],
            COMPACT.loads_claim, "claim_id", "R assurance F claim")
        fusion_wrapper = _load_reference(
            c6_resolved, wrapper_body["fusion_independent_receipt"],
            C6_RECORDS.loads_wrapper, "c6_receipt_id",
            "R assurance F wrapper")
        if (
                fusion_body["level"] != "F" or
                fusion_body["route"] != route or
                fusion_body["primary_claim"] !=
                    RECORDS.claim_reference(fusion_claim) or
                fusion_body["c6_wrapper"] !=
                    C6_RECORDS.wrapper_reference(fusion_wrapper) or
                fusion_body["assurance_runtime"] !=
                    runtime_reference(assurance_runtime)):
            raise C6AssuranceRejected(
                "R assurance changed its exact F assurance chain")
        fusion_reference = assurance_reference(fusion_assurance)

    body = {
        "activation": "proposal-only",
        "authority": ASSURANCE_AUTHORITY,
        "scope": ASSURANCE_SCOPE,
        "route": route,
        "level": level,
        "assurance_profile": _ASSURANCE_PROFILES[level],
        "assurance_runtime": runtime_reference(assurance_runtime),
        "primary_successor_runtime": _copy_exact(
            claim_body["runtime_contract"]),
        "c6_profile_runtime": _copy_exact(
            wrapper_body["closure_runtime_contract"]),
        "primary_claim": claim_reference,
        "primary_support": RECORDS.support_reference(support),
        "direct_c7_result": COMPACT.c7_result_reference(c7),
        "semantic_subject": _copy_exact(claim_body["semantic_subject"]),
        "presentation_evidence": _copy_exact(
            c7_body["presentation_evidence"]),
        "primary_receipt": _copy_exact(primary_row["receipt"]),
        "primary_implementation": _copy_exact(
            primary_row["implementation"]),
        "c6_wrapper": wrapper_reference,
        "independent_implementation": _copy_exact(
            wrapper_body["implementation"]),
        "independent_receipt_id": independent_receipt["receipt_id"],
        "logical_coordinates": _copy_exact(
            wrapper_body["logical_coordinates"]),
        "fusion_assurance": fusion_reference,
        "asserted_proposition": proposition,
        "primary_outcome": "PROVED",
        "independent_outcome": "PROVED",
        "primary_claim_resolved_validation_performed": True,
        "independent_wrapper_resolved_validation_performed": True,
        "exact_cross_lane_agreement": True,
        "independent_mathematical_replay_consumed": True,
        "native_compact_n_context_consumed": False,
        "admission_eligible": False,
        "assurance_fold_recomputed_c7": False,
        "category_algebra_recomputed": False,
        "solution_family_exhaustion_computed": False,
        "global_quotient_computed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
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


_SESSION_FACTORY_TOKEN = object()


class C6AssuranceSession:
    """One nonserializable full-validation transaction over one closure."""

    __slots__ = (
        "_primary_resolved", "_c6_resolved", "_runtime_validator",
        "_assurance_runtime_raw", "_used")

    def __init__(
            self, primary_resolved, c6_resolved, runtime_validator,
            assurance_runtime_capability,
            *, _factory_token=None):
        if _factory_token is not _SESSION_FACTORY_TOKEN:
            raise C6AssuranceRejected(
                "C6 assurance session lacks its validated factory")
        if not isinstance(
                primary_resolved, CLOSURE.ResolvedArtifactClosure):
            raise C6AssuranceRejected(
                "C6 assurance session requires a primary resolved closure")
        if not isinstance(c6_resolved, CLOSURE.ResolvedArtifactClosure):
            raise C6AssuranceRejected(
                "C6 assurance session requires a C6 resolved closure")
        if not isinstance(
                assurance_runtime_capability, ValidatedAssuranceRuntime):
            raise C6AssuranceRejected(
                "C6 assurance lacks the fixed Runtime-v5 capability")
        runtime_document = loads_runtime(assurance_runtime_capability._raw)
        current = runtime_document["body"]["profile_registry"][
            "registry_id"] == CURRENT_COMBINED_PROFILE_REGISTRY_ID
        expected_primary = (
            COMPACT.CURRENT_COMBINED_PROFILE_REGISTRY_ID if current else
            COMPACT.COMBINED_PROFILE_REGISTRY_ID)
        expected_c6 = (
            C6_RECORDS.CURRENT_PROFILE_RUNTIME_REGISTRY_ID if current else
            C6_COMPACT.COMBINED_PROFILE_REGISTRY_ID)
        if primary_resolved.manifest["body"]["profile_registry"][
                "artifact_id"] != expected_primary:
            raise C6AssuranceRejected(
                "C6 assurance primary evidence uses a different 37-profile "
                "registry")
        if c6_resolved.manifest["body"]["profile_registry"]["artifact_id"] != (
                expected_c6):
            raise C6AssuranceRejected(
                "C6 assurance independent evidence uses a different "
                "47-profile registry")
        if not isinstance(runtime_validator, RESOLVED.ValidatedRuntimeResolver):
            raise C6AssuranceRejected(
                "C6 assurance lacks the fixed Runtime-v3 validator")
        self._primary_resolved = primary_resolved
        self._c6_resolved = c6_resolved
        self._runtime_validator = runtime_validator
        self._assurance_runtime_raw = assurance_runtime_capability._raw
        self._used = False

    def __reduce__(self):
        raise TypeError("C6 assurance sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("C6 assurance sessions are process-local")

    def __copy__(self):
        raise TypeError("C6 assurance sessions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("C6 assurance sessions cannot be copied")

    def build_assurances(self, f_claim, r_claim, f_wrapper, r_wrapper):
        if self._used:
            raise C6AssuranceRejected(
                "C6 assurance session cannot cross transactions")
        self._used = True
        RECORDS.validate_resolved_claim(
            f_claim, self._primary_resolved,
            runtime_validator=self._runtime_validator)
        RECORDS.validate_resolved_claim(
            r_claim, self._primary_resolved,
            runtime_validator=self._runtime_validator)
        C6_RECORDS.validate_resolved_wrapper(f_wrapper, self._c6_resolved)
        C6_RECORDS.validate_resolved_wrapper(r_wrapper, self._c6_resolved)
        assurance_runtime = loads_runtime(self._assurance_runtime_raw)
        fusion = _join_projection(
            f_claim, f_wrapper, self._primary_resolved, self._c6_resolved,
            assurance_runtime)
        braided = _join_projection(
            r_claim, r_wrapper, self._primary_resolved, self._c6_resolved,
            assurance_runtime, fusion_assurance=fusion)
        return fusion, braided


def open_assurance_session(
        primary_resolved, c6_resolved, *, runtime_validator,
        assurance_runtime_capability):
    return C6AssuranceSession(
        primary_resolved, c6_resolved, runtime_validator,
        assurance_runtime_capability,
        _factory_token=_SESSION_FACTORY_TOKEN)


def validate_resolved_assurance(document, resolved, _active=None):
    """Replay exact joins without rerunning C4, C5, or C7."""
    validate_assurance(document)
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise C6AssuranceRejected(
            "resolved C6 assurance requires an exact closure")
    if resolved.manifest["body"]["profile_registry"]["artifact_id"] not in (
            ACCEPTED_PROFILE_REGISTRY_IDS):
        raise C6AssuranceRejected(
            "resolved C6 assurance uses a different 49-profile registry")
    reference = assurance_reference(document)
    _resolved_raw(resolved, reference, "resolved C6 assurance")
    active = set() if _active is None else _active
    assurance_id = document["assurance_id"]
    if assurance_id in active:
        raise C6AssuranceRejected("C6 assurance parent cycle detected")
    active.add(assurance_id)
    try:
        body = document["body"]
        runtime = _load_reference(
            resolved, body["assurance_runtime"], loads_runtime,
            "runtime_id", "resolved C6 assurance RuntimeContract")
        claim = _load_reference(
            resolved, body["primary_claim"], COMPACT.loads_claim,
            "claim_id", "resolved C6 assurance claim")
        wrapper = _load_reference(
            resolved, body["c6_wrapper"], C6_RECORDS.loads_wrapper,
            "c6_receipt_id", "resolved C6 assurance wrapper")
        C6_RECORDS.validate_resolved_wrapper(wrapper, resolved)
        fusion = None
        if body["fusion_assurance"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_assurance"], loads_assurance,
                "assurance_id", "resolved C6 assurance F parent")
            validate_resolved_assurance(fusion, resolved, active)
        expected = _join_projection(
            claim, wrapper, resolved, resolved, runtime,
            fusion_assurance=fusion)
        if expected != document:
            raise C6AssuranceRejected(
                "resolved C6 assurance differs from its exact joins")
    finally:
        active.remove(assurance_id)
    return document


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence,
        reference=_copy_exact(reference))


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile="fixed-c6-assurance-occurrences@v1",
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def overlay_artifact_profiles():
    return (
        _profile(
            RUNTIME_SCHEMA, (
                ("base_c6_profile_runtime", (
                    C6_RECORDS.PROFILE_RUNTIME_SCHEMA,)),
                ("assurance_profile_component", _SOURCE_PROFILES),
                ("effective_component_registry", (
                    "json-document-source@v1",)),
            ), loads_runtime, runtime_occurrences,
            "c6-assurance-runtime-content-address@v1"),
        _profile(
            ASSURANCE_SCHEMA, (
                ("assurance_runtime", (RUNTIME_SCHEMA,)),
                ("primary_successor_runtime", (COMPACT.RUNTIME_SCHEMA,)),
                ("c6_profile_runtime", (
                    C6_RECORDS.PROFILE_RUNTIME_SCHEMA,)),
                ("primary_claim", (COMPACT.CLAIM_SCHEMA,)),
                ("primary_support", (COMPACT.SUPPORT_SCHEMA,)),
                ("direct_c7_result", (COMPACT.C7_RESULT_SCHEMA,)),
                ("semantic_subject", (COMPACT.SEMANTIC_SUBJECT_SCHEMA,)),
                ("presentation_evidence", (COMPACT.ADAPTER_SCHEMA,)),
                ("primary_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
                ("primary_implementation",
                 _PRIMARY_IMPLEMENTATION_SCHEMAS),
                ("c6_wrapper", (C6_RECORDS.WRAPPER_SCHEMA,)),
                ("independent_implementation", (
                    C6.IMPLEMENTATION_SCHEMA,)),
                ("logical_coordinate", (
                    C6.N_LOGICAL_SCHEMA, C6.F_LOGICAL_SCHEMA,
                    C6.R_LOGICAL_SCHEMA)),
                ("fusion_assurance", (ASSURANCE_SCHEMA,)),
            ), loads_assurance, assurance_occurrences,
            "primary-independent-c6-assurance-content-address@v1"),
    )


def _compile_unchecked():
    base = C6_COMPACT.compile_successor_c6_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise C6AssuranceRejected("C6 assurance profile count changed")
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
        raise C6AssuranceRejected(
            "C6 assurance overlay changed the immutable 47-profile base")
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != {
                *base_rows, RUNTIME_SCHEMA, ASSURANCE_SCHEMA}):
        raise C6AssuranceRejected(
            "C6 assurance profile universe changed")
    return registry


def compile_successor_c6_assurance_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise C6AssuranceRejected(
            "C6 assurance registry differs from its binding")
    return registry
