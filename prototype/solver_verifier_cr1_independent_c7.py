"""Source-bound independent C7 assurance over candidate memberships.

This layer consumes the immutable 66-profile candidate-membership closure,
recovers the complete logical F/R presentation from independent C6 evidence,
and binds a genuinely separate complete C7 replay.  It grants no release,
current-view, uniqueness, writer, or product authority.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_fr_independent_c7 as C7
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_c6_assurance as C6_ASSURANCE
import solver_verifier_cr1_candidate_admission as ADMISSION
import solver_verifier_cr1_category_membership as MEMBERSHIP


IMPLEMENTATION_SCHEMA = (
    "scientific-cr1-independent-c7-implementation@v1-candidate")
RUNTIME_SCHEMA = "atlas-cr1-independent-c7-runtime@v1-candidate"
REPLAY_SCHEMA = "scientific-cr1-independent-c7-replay@v1-candidate"
MANIFEST_SCHEMA = "scientific-cr1-independent-c7-manifest@v1-candidate"

IMPLEMENTATION_AUTHORITY = (
    "complete_independent_c7_math_candidate_no_release_no_writer")
RUNTIME_AUTHORITY = (
    "source_bound_independent_c7_runtime_no_verdict_no_release")
REPLAY_AUTHORITY = (
    "independent_complete_sp2_agreement_candidate_not_released")
MANIFEST_AUTHORITY = (
    "closed_independent_c7_membership_chain_candidate_not_released")

BASE_PROFILE_COUNT = MEMBERSHIP.COMBINED_PROFILE_COUNT
OVERLAY_PROFILE_COUNT = 4
COMBINED_PROFILE_COUNT = 70
COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "61b3670874111b19da1d10a94cf1a6e9bc93a0869737c9cf31738721e2c8990e")
CURRENT_COMBINED_PROFILE_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "675ff06abf4fdb5db13b11be09734671c3e5852e9b69427014295d6d793e671e")
ACCEPTED_PROFILE_REGISTRY_IDS = frozenset({
    COMBINED_PROFILE_REGISTRY_ID,
    CURRENT_COMBINED_PROFILE_REGISTRY_ID,
})

_IMPLEMENTATION_PREFIX = "cr1-independent-c7-implementation-sha256-"
_IMPLEMENTATION_TAG = "autotqft-cr1-independent-c7-implementation@v1"
_COMPONENT_PREFIX = "cr1-independent-c7-component-sha256-"
_COMPONENT_TAG = "autotqft-cr1-independent-c7-component@v1"
_RUNTIME_PREFIX = "atlas-independent-c7-runtime-sha256-"
_RUNTIME_TAG = "autotqft-atlas-independent-c7-runtime@v1"
_REPLAY_PREFIX = "cr1-independent-c7-replay-sha256-"
_REPLAY_TAG = "autotqft-cr1-independent-c7-replay@v1"
_MANIFEST_PREFIX = "cr1-independent-c7-manifest-sha256-"
_MANIFEST_TAG = "autotqft-cr1-independent-c7-manifest@v1"

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "scientific_cr1_independent_c7_v1_candidate.schema.json")

_MATH_COMPONENT_FILES = (
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/atlas_n_based_ring_independent.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_profile_registry.py",
    "prototype/atlas_profile_registry_proposal.json",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/atlas_subject_artifact_registry.py",
    "prototype/atlas_subject_artifact_registry_proposal.json",
    "prototype/atlas_subject_artifact_registry_v2.py",
    "prototype/atlas_subject_artifact_registry_v2_candidate.json",
    "prototype/atlas_subject_artifact_registry_v3.py",
    "prototype/atlas_subject_artifact_registry_v3_candidate.json",
    "prototype/atlas_subject_artifact_registry_v4.py",
    "prototype/atlas_subject_artifact_registry_v4_candidate.json",
    "prototype/atlas_subject_artifact_registry_v5.py",
    "prototype/atlas_subject_artifact_registry_v5_candidate.json",
    "prototype/canonical_gauge_lattice.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/discovery_claims.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/exact_runtime_attestation_v3.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_artifact_v2.py",
    "prototype/identity_domain_registry_artifact_v2_candidate.json",
    "prototype/identity_domain_registry_artifact_v3.py",
    "prototype/identity_domain_registry_artifact_v3_candidate.json",
    "prototype/identity_domain_registry_artifact_v4.py",
    "prototype/identity_domain_registry_artifact_v4_candidate.json",
    "prototype/identity_domain_registry_proposal.json",
    "prototype/identity_domain_registry_successor.py",
    "prototype/identity_domain_registry_successor_proposal.json",
    "prototype/jl/Manifest.toml",
    "prototype/jl/Project.toml",
    "prototype/jl/atlas_f_primary_artifact_driver.jl",
    "prototype/jl/atlas_r_primary_artifact_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_cr1_independent_c7_invariant_driver.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/kb_identity_v2.py",
    "prototype/schemas/atlas_f_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_profile_registry_v1_proposal.schema.json",
    "prototype/schemas/atlas_r_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v1_proposal.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v2_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v3_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v4_candidate.schema.json",
    "prototype/schemas/atlas_subject_artifact_registry_v5_candidate.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/exact_runtime_attestation_v3.schema.json",
    "prototype/schemas/identity_domain_registry_artifact_v2_candidate.schema.json",
    "prototype/schemas/identity_domain_registry_artifact_v3_candidate.schema.json",
    "prototype/schemas/identity_domain_registry_artifact_v4_candidate.schema.json",
    "prototype/schemas/identity_domain_registry_successor_v1_proposal.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/spine_origin.py",
    "prototype/theory_candidate.py",
    "prototype/verify_based_ring.py",
    "requirements.txt",
)
_PROHIBITED_MATH_IMPORTS = (
    "include(joinpath(@__DIR__, \"src\", \"Spine.jl\"))",
    "include(joinpath(@__DIR__, \"src\", \"GaugeClasses.jl\"))",
    "include(joinpath(@__DIR__, \"src\", \"CanonicalGaugeLattice.jl\"))",
    "atlas_fr_receipt_backed_subject_driver.jl",
)

_FALSE_AUTHORITY_FIELDS = MEMBERSHIP._FALSE_AUTHORITY_FIELDS
_SOURCE_PROFILES = MEMBERSHIP._SOURCE_PROFILES
_SOURCE_MEDIA_TYPES = MEMBERSHIP._SOURCE_MEDIA_TYPES
_LOGICAL_SCHEMAS = {
    "F": C7.F_ARTIFACT.LOGICAL_SCHEMA,
    "R": C7.R_ARTIFACT.LOGICAL_SCHEMA,
}
_EQUIVALENCE_RULESETS = {
    "F": C7.F_EQUIVALENCE_RULESET,
    "R": C7.R_EQUIVALENCE_RULESET,
}


class IndependentC7RecordRejected(ValueError):
    """An independent-C7 artifact or exact join failed closed."""


_FIXED_RUNTIME_FACTORY_TOKEN = object()


class ValidatedIndependentC7Runtime:
    """Nonserializable capability issued by the fixed runtime loader."""

    __slots__ = ("_raw", "_sealed")

    def __init__(self, document, *, _factory_token=None):
        if _factory_token is not _FIXED_RUNTIME_FACTORY_TOKEN:
            raise IndependentC7RecordRejected(
                "independent C7 runtime lacks its fixed loader")
        validate_runtime(document)
        object.__setattr__(self, "_raw", CI.canonical_bytes(document))
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("independent C7 runtime is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("independent C7 runtime is process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("independent C7 runtime is process-local")


def _open_fixed_runtime(document, *, _factory_token=None):
    return ValidatedIndependentC7Runtime(
        document, _factory_token=_factory_token)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _same_identity(left, right, label):
    try:
        same = (
            left["id"] == right["id"] and
            CI.compare_identity_for_write(left, right))
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            label + " is not a complete exact identity") from exc
    if not same:
        raise IndependentC7RecordRejected(label + " changed exact identity")
    return left


def _loads_exact(raw):
    if not isinstance(raw, bytes):
        raise IndependentC7RecordRejected(
            "independent C7 artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            "independent C7 artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise IndependentC7RecordRejected(
            "independent C7 artifact bytes are not canonical")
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
        raise IndependentC7RecordRejected(
            "independent C7 schema rejected the document") from exc


def _validate_reference(reference, profile, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            label + " is not an exact artifact reference") from exc
    profiles = (profile,) if isinstance(profile, str) else tuple(profile)
    if reference["artifact_schema"] not in profiles:
        raise IndependentC7RecordRejected(label + " has the wrong profile")
    expected_media = "application/json" if media_type is None else media_type
    if reference["media_type"] != expected_media:
        raise IndependentC7RecordRejected(label + " has the wrong media type")
    return reference


def _reference(document, id_field, schema):
    return CONTRACT.artifact_reference(
        document[id_field], schema, CI.canonical_bytes(document))


def _identity_reference(identity, schema, label):
    try:
        CI.validate_identity(identity)
    except (TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            label + " is not an exact identity") from exc
    return CONTRACT.artifact_reference(
        identity["id"], schema, CI.canonical_bytes(identity))


def _validate_no_authority(body):
    if any(body.get(field) is not False for field in _FALSE_AUTHORITY_FIELDS):
        raise IndependentC7RecordRejected(
            "independent C7 crossed a downstream authority boundary")


def _component_profile(relative):
    suffix = relative.rsplit(".", 1)[-1]
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "py":
        return "python-source@v1", "text/plain"
    if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")):
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    if suffix == "toml":
        return "implementation-source@v1", "text/plain"
    return "implementation-source@v1", "text/plain"


def _component_reference(relative, raw):
    schema, media_type = _component_profile(relative)
    artifact_id = _COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        _COMPONENT_TAG, relative, _sha256(raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


@lru_cache(maxsize=1)
def implementation_document():
    rows = []
    for relative in _MATH_COMPONENT_FILES:
        with open(os.path.join(_REPO, relative), "rb") as handle:
            raw = handle.read()
        if any(token.encode("utf-8") in raw for token in _PROHIBITED_MATH_IMPORTS):
            raise IndependentC7RecordRejected(
                "independent C7 mathematical closure imports primary C7")
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "complete-minimizer-fibre-sympy-lattice-isolated-exact-"
            "monomials@v1"),
        "components": rows,
        "primary_c7_orbit_implementation_imported": False,
        "shared_exact_value_identity_and_logical_schema_substrate_only":
            True,
        "canonical_n_recomputed": True,
        "complete_minimizer_fibre_recomputed": True,
        "complete_f_character_matrix_recomputed": True,
        "complete_joint_fr_character_matrix_recomputed": True,
        "saturated_lattice_recomputed_with_distinct_backend": True,
        "complete_invariant_vector_recomputed": True,
        "complete_sp2_envelope_reminted": True,
        "category_algebra_recomputed": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "global_quotient_authority": False,
        "c8_authority": False,
        "admission_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            _IMPLEMENTATION_PREFIX, _IMPLEMENTATION_TAG, body),
        "body": body,
    }
    return validate_implementation(document)


def implementation_reference(document=None):
    document = implementation_document() if document is None else document
    validate_implementation(document)
    return _reference(document, "implementation_id", IMPLEMENTATION_SCHEMA)


def validate_implementation(document):
    _schema_validate(document)
    if document.get("schema") != IMPLEMENTATION_SCHEMA:
        raise IndependentC7RecordRejected(
            "independent C7 implementation has the wrong schema")
    body = document["body"]
    required = {
        "authority", "implementation_profile", "components",
        "primary_c7_orbit_implementation_imported",
        "shared_exact_value_identity_and_logical_schema_substrate_only",
        "canonical_n_recomputed", "complete_minimizer_fibre_recomputed",
        "complete_f_character_matrix_recomputed",
        "complete_joint_fr_character_matrix_recomputed",
        "saturated_lattice_recomputed_with_distinct_backend",
        "complete_invariant_vector_recomputed",
        "complete_sp2_envelope_reminted", "category_algebra_recomputed",
        "unknown_coordinates_selected", "solver_invoked",
        "solution_family_exhaustion_authority", "global_quotient_authority",
        "c8_authority", "admission_authority", "released_authority",
        "writer_authority", "product_authority",
    }
    true_fields = (
        "shared_exact_value_identity_and_logical_schema_substrate_only",
        "canonical_n_recomputed", "complete_minimizer_fibre_recomputed",
        "complete_f_character_matrix_recomputed",
        "complete_joint_fr_character_matrix_recomputed",
        "saturated_lattice_recomputed_with_distinct_backend",
        "complete_invariant_vector_recomputed",
        "complete_sp2_envelope_reminted",
    )
    false_fields = (
        "primary_c7_orbit_implementation_imported",
        "category_algebra_recomputed", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_authority",
        "global_quotient_authority", "c8_authority", "admission_authority",
        "released_authority", "writer_authority", "product_authority",
    )
    if (
            not isinstance(body, dict) or set(body) != required or
            body["authority"] != IMPLEMENTATION_AUTHORITY or
            body["implementation_profile"] != (
                "complete-minimizer-fibre-sympy-lattice-isolated-exact-"
                "monomials@v1") or
            any(body[field] is not True for field in true_fields) or
            any(body[field] is not False for field in false_fields)):
        raise IndependentC7RecordRejected(
            "independent C7 implementation crossed its boundary")
    rows = body["components"]
    names = [row.get("logical_name") for row in rows]
    if (
            names != sorted(_MATH_COMPONENT_FILES) or
            len(rows) != len(_MATH_COMPONENT_FILES) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} for row in rows)):
        raise IndependentC7RecordRejected(
            "independent C7 implementation component universe changed")
    for row in rows:
        schema, media_type = _component_profile(row["logical_name"])
        reference = _validate_reference(
            row["artifact"], schema,
            "independent C7 implementation component",
            media_type=media_type)
        expected = _COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
            _COMPONENT_TAG, row["logical_name"], reference["sha256"]]))
        if reference["artifact_id"] != expected:
            raise IndependentC7RecordRejected(
                "independent C7 component identity changed")
    if document["implementation_id"] != _content_id(
            _IMPLEMENTATION_PREFIX, _IMPLEMENTATION_TAG, body):
        raise IndependentC7RecordRejected(
            "independent C7 implementation ID changed")
    return document


def loads_implementation(raw):
    return validate_implementation(_loads_exact(raw))


def implementation_occurrences(document):
    validate_implementation(document)
    return tuple(
        _occurrence(
            "independent_c7_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(document["body"]["components"]))


def implementation_assignments(document=None):
    """Return the implementation and every exact mathematical source byte."""
    document = implementation_document() if document is None else document
    validate_implementation(document)
    rows = []
    for component in document["body"]["components"]:
        relative = component["logical_name"]
        with open(os.path.join(_REPO, relative), "rb") as handle:
            raw = handle.read()
        if _component_reference(relative, raw) != component["artifact"]:
            raise IndependentC7RecordRejected(
                "independent C7 mathematical source bytes changed")
        rows.append((component["artifact"], raw))
    rows.append((
        implementation_reference(document), CI.canonical_bytes(document)))
    return tuple(rows)


def validate_runtime(document):
    _schema_validate(document)
    if document.get("schema") != RUNTIME_SCHEMA:
        raise IndependentC7RecordRejected(
            "independent C7 runtime has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "base_category_membership_runtime",
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "execution_runtime_schema",
        "exact_source_bytes_required", "caller_selected_callbacks",
        "primary_c7_orbit_implementation_selected",
        "independent_c7_implementation_selected",
        "category_algebra_recomputed", *_FALSE_AUTHORITY_FIELDS,
    }
    if (
            not isinstance(body, dict) or set(body) != required or
            body["activation"] != "release-candidate" or
            body["authority"] != RUNTIME_AUTHORITY or
            body["profile_registry"].get("schema") !=
                CLOSURE.PROFILE_REGISTRY_SCHEMA or
            body["profile_registry"].get("registry_id") not in
                ACCEPTED_PROFILE_REGISTRY_IDS or
            set(body["profile_registry"]) != {"schema", "registry_id"} or
            body["execution_runtime_schema"] !=
                C7.EXECUTION_RUNTIME.SCHEMA or
            body["exact_source_bytes_required"] is not True or
            body["caller_selected_callbacks"] is not False or
            body["primary_c7_orbit_implementation_selected"] is not False or
            body["independent_c7_implementation_selected"] is not True or
            body["category_algebra_recomputed"] is not False):
        raise IndependentC7RecordRejected(
            "independent C7 runtime crossed its fixed boundary")
    _validate_no_authority(body)
    _validate_reference(
        body["base_category_membership_runtime"], MEMBERSHIP.RUNTIME_SCHEMA,
        "independent C7 base membership runtime")
    _validate_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "independent C7 effective component registry")
    try:
        CI.validate_identity(
            body["profile_component_binding"], expected_namespace="VC")
    except (TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            "independent C7 component binding is invalid") from exc
    components = body["components"]
    names = [row.get("logical_name") for row in components]
    if (
            not isinstance(components, list) or names != sorted(names) or
            len(names) != len(set(names)) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"}
                for row in components)):
        raise IndependentC7RecordRejected(
            "independent C7 runtime source list is not canonical")
    for row in components:
        reference = row["artifact"]
        _validate_reference(
            reference, _SOURCE_PROFILES,
            "independent C7 runtime component",
            media_type=_SOURCE_MEDIA_TYPES[reference["artifact_schema"]])
    if document["runtime_id"] != _content_id(
            _RUNTIME_PREFIX, _RUNTIME_TAG, body):
        raise IndependentC7RecordRejected(
            "independent C7 runtime ID changed")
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
            "base_category_membership_runtime", "base-membership-runtime",
            body["base_category_membership_runtime"]),
        _occurrence(
            "effective_component_registry", "effective-component-registry",
            body["effective_component_registry"]),
    ]
    rows.extend(
        _occurrence(
            "independent_c7_runtime_component", "component-%08d" % index,
            row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(rows)


def _validate_math(math, level, logical, primary_identity):
    if (
            not isinstance(math, dict) or math.get("schema") != C7.MATH_SCHEMA or
            not isinstance(math.get("body"), dict)):
        raise IndependentC7RecordRejected(
            "independent C7 math result has the wrong profile")
    body = math["body"]
    if (
            body.get("level") != level or
            body.get("complete_minimizer_fibre") is not True or
            body.get("complete_sp2_envelope_agreement") is not True or
            body.get("category_algebra_recomputed") is not False or
            body.get("solver_invoked") is not False or
            body.get("solution_family_exhaustion_computed") is not False or
            body.get("solution_set_orbit_partition_computed") is not False or
            body.get("global_braiding_enumeration_computed") is not False or
            body.get("c8_computed") is not False or
            any(body.get(field) is not False for field in (
                "admission_authority", "current_view_authority",
                "released_authority", "writer_authority",
                "product_authority"))):
        raise IndependentC7RecordRejected(
            "independent C7 math result crossed its scope")
    _same_identity(body["logical_presentation"], logical,
                   "independent C7 math logical presentation")
    _same_identity(body["primary_semantic_subject"], primary_identity,
                   "independent C7 math primary subject")
    _same_identity(body["independent_semantic_subject"], primary_identity,
                   "independent C7 math independent subject")
    output = body["invariant_evaluation_output"]
    if output.get("primary_c7_orbit_implementation_imported") is not False:
        raise IndependentC7RecordRejected(
            "independent C7 evaluator imported primary orbit code")
    try:
        C7.EXECUTION_RUNTIME.validate_recorded(
            body["exact_runtime_attestation"], repo=C7._REPO)
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            "independent C7 math lacks a valid runtime attestation") from exc
    return math


def validate_replay(document):
    _schema_validate(document)
    if document.get("schema") != REPLAY_SCHEMA:
        raise IndependentC7RecordRejected(
            "independent C7 replay has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "route", "level", "replay_profile",
        "runtime_contract", "implementation", "candidate_membership_receipt",
        "candidate_admission_receipt", "c6_assurance",
        "logical_presentation", "primary_category_identity",
        "independent_math", "independent_category_identity",
        "fusion_independent_replay", "equivalence_ruleset",
        "complete_membership_join_replayed", "complete_c6_input_consumed",
        "complete_minimizer_fibre_consumed", "complete_sp2_envelope_compared",
        "independent_c7_assurance_established", "category_algebra_recomputed",
        "unknown_coordinates_selected", "solver_invoked",
        "solution_family_exhaustion_computed", "global_quotient_computed",
        "c8_computed", *_FALSE_AUTHORITY_FIELDS,
    }
    level = body.get("level")
    true_fields = (
        "complete_membership_join_replayed", "complete_c6_input_consumed",
        "complete_minimizer_fibre_consumed", "complete_sp2_envelope_compared",
        "independent_c7_assurance_established",
    )
    false_fields = (
        "category_algebra_recomputed", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_computed",
        "global_quotient_computed", "c8_computed",
    )
    if (
            not isinstance(body, dict) or set(body) != required or
            level not in {"F", "R"} or
            body["activation"] != "release-candidate" or
            body["authority"] != REPLAY_AUTHORITY or
            body["replay_profile"] != (
                "complete-independent-f-sp2@candidate-v1" if level == "F"
                else "complete-independent-joint-fr-sp2@candidate-v1") or
            body["equivalence_ruleset"] != _EQUIVALENCE_RULESETS[level] or
            any(body[field] is not True for field in true_fields) or
            any(body[field] is not False for field in false_fields)):
        raise IndependentC7RecordRejected(
            "independent C7 replay crossed its exact boundary")
    _validate_no_authority(body)
    for field, profile in (
            ("runtime_contract", RUNTIME_SCHEMA),
            ("implementation", IMPLEMENTATION_SCHEMA),
            ("candidate_membership_receipt", MEMBERSHIP.RECEIPT_SCHEMA),
            ("candidate_admission_receipt", ADMISSION.RECEIPT_SCHEMA),
            ("c6_assurance", C6_ASSURANCE.ASSURANCE_SCHEMA),
            ("logical_presentation", _LOGICAL_SCHEMAS[level])):
        _validate_reference(body[field], profile, "independent C7 " + field)
    try:
        K2.validate_spine_identity(
            body["primary_category_identity"], expected_level=level)
        K2.validate_spine_identity(
            body["independent_category_identity"], expected_level=level)
    except (TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            "independent C7 replay has an invalid SP2 envelope") from exc
    _same_identity(
        body["primary_category_identity"],
        body["independent_category_identity"],
        "independent C7 replay SP2 agreement")
    logical_identity = body["independent_math"]["body"][
        "logical_presentation"]
    _validate_math(
        body["independent_math"], level, logical_identity,
        body["primary_category_identity"])
    if body["logical_presentation"]["artifact_id"] != logical_identity["id"]:
        raise IndependentC7RecordRejected(
            "independent C7 replay logical reference changed")
    parent = body["fusion_independent_replay"]
    if level == "F":
        if parent is not None:
            raise IndependentC7RecordRejected(
                "independent F C7 replay acquired an F parent")
    else:
        _validate_reference(
            parent, REPLAY_SCHEMA, "independent R C7 F replay")
    if document["replay_id"] != _content_id(
            _REPLAY_PREFIX, _REPLAY_TAG, body):
        raise IndependentC7RecordRejected(
            "independent C7 replay identity changed")
    return document


def loads_replay(raw):
    return validate_replay(_loads_exact(raw))


def replay_reference(document):
    validate_replay(document)
    return _reference(document, "replay_id", REPLAY_SCHEMA)


def replay_occurrences(document):
    validate_replay(document)
    body = document["body"]
    rows = [
        ("independent_c7_runtime", "independent-c7-runtime",
         body["runtime_contract"]),
        ("independent_c7_implementation", "independent-c7-implementation",
         body["implementation"]),
        ("candidate_category_membership", "candidate-membership",
         body["candidate_membership_receipt"]),
        ("candidate_admission_receipt", "candidate-admission",
         body["candidate_admission_receipt"]),
        ("c6_assurance", "c6-assurance", body["c6_assurance"]),
        ("logical_presentation", "logical-presentation",
         body["logical_presentation"]),
    ]
    if body["fusion_independent_replay"] is not None:
        rows.append((
            "fusion_independent_c7_replay", "fusion-independent-replay",
            body["fusion_independent_replay"]))
    return tuple(_occurrence(*row) for row in rows)


def validate_manifest(document):
    _schema_validate(document)
    if document.get("schema") != MANIFEST_SCHEMA:
        raise IndependentC7RecordRejected(
            "independent C7 manifest has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "route", "runtime_contract",
        "implementation", "category_membership_manifest", "replays",
        "root_replay", "replay_count", "replay_accounting_sha256",
        "complete_membership_chain_consumed",
        "independent_c7_assurance_established",
        "released_category_canon_established", "current_view_established",
        "category_uniqueness_established", "solution_family_exhaustion_computed",
        "global_quotient_computed", *_FALSE_AUTHORITY_FIELDS,
    }
    replays = body.get("replays")
    if (
            not isinstance(body, dict) or set(body) != required or
            body["activation"] != "release-candidate" or
            body["authority"] != MANIFEST_AUTHORITY or
            not isinstance(replays, list) or len(replays) not in {1, 2} or
            [row.get("level") for row in replays] != (
                ["F"] if len(replays) == 1 else ["F", "R"]) or
            any(not isinstance(row, dict) or
                set(row) != {"level", "replay", "category_identity"}
                for row in replays) or
            body["root_replay"] != replays[-1]["replay"] or
            body["replay_count"] != len(replays) or
            body["replay_accounting_sha256"] !=
                _sha256(CI.canonical_bytes(replays)) or
            body["complete_membership_chain_consumed"] is not True or
            body["independent_c7_assurance_established"] is not True or
            any(body[field] is not False for field in (
                "released_category_canon_established",
                "current_view_established", "category_uniqueness_established",
                "solution_family_exhaustion_computed",
                "global_quotient_computed"))):
        raise IndependentC7RecordRejected(
            "independent C7 manifest accounting changed")
    _validate_no_authority(body)
    _validate_reference(
        body["runtime_contract"], RUNTIME_SCHEMA,
        "independent C7 manifest runtime")
    _validate_reference(
        body["implementation"], IMPLEMENTATION_SCHEMA,
        "independent C7 manifest implementation")
    _validate_reference(
        body["category_membership_manifest"], MEMBERSHIP.MANIFEST_SCHEMA,
        "independent C7 membership manifest")
    for row in replays:
        _validate_reference(
            row["replay"], REPLAY_SCHEMA,
            "independent C7 manifest replay")
        K2.validate_spine_identity(
            row["category_identity"], expected_level=row["level"])
    if len(replays) == 2:
        _same_identity(
            K2.expected_f_parent_identity(replays[1]["category_identity"]),
            replays[0]["category_identity"],
            "independent C7 manifest R-to-F projection")
    if document["manifest_id"] != _content_id(
            _MANIFEST_PREFIX, _MANIFEST_TAG, body):
        raise IndependentC7RecordRejected(
            "independent C7 manifest identity changed")
    return document


def loads_manifest(raw):
    return validate_manifest(_loads_exact(raw))


def manifest_reference(document):
    validate_manifest(document)
    return _reference(document, "manifest_id", MANIFEST_SCHEMA)


def manifest_occurrences(document):
    validate_manifest(document)
    body = document["body"]
    rows = [
        ("independent_c7_runtime", "independent-c7-runtime",
         body["runtime_contract"]),
        ("independent_c7_implementation", "independent-c7-implementation",
         body["implementation"]),
        ("category_membership_manifest", "category-membership-manifest",
         body["category_membership_manifest"]),
    ]
    rows.extend(
        ("independent_c7_replay", "replay-" + row["level"].lower(),
         row["replay"])
        for row in body["replays"])
    return tuple(_occurrence(*row) for row in rows)


def _resolved_raw(resolved, reference, label):
    return MEMBERSHIP._resolved_raw(resolved, reference, label)


def _load_reference(resolved, reference, loader, id_field, label):
    return MEMBERSHIP._load_reference(
        resolved, reference, loader, id_field, label)


def _require_membership_registry(resolved):
    MEMBERSHIP._require_membership_registry(resolved)


def _registry_id(resolved):
    try:
        return resolved.manifest["body"]["profile_registry"]["artifact_id"]
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            "independent C7 closure has no profile registry") from exc


def _require_independent_c7_registry(resolved):
    if _registry_id(resolved) not in ACCEPTED_PROFILE_REGISTRY_IDS:
        raise IndependentC7RecordRejected(
            "independent C7 uses a different profile registry")


@lru_cache(maxsize=1)
def _membership_profile_registry():
    return MEMBERSHIP.compile_category_membership_profile_registry_candidate()


def _membership_subclosure(resolved, root_reference):
    """Recover one exact immutable 66-profile membership subclosure."""
    registry_id = _registry_id(resolved)
    if registry_id in MEMBERSHIP.ACCEPTED_PROFILE_REGISTRY_IDS:
        _resolved_raw(
            resolved, root_reference,
            "independent C7 membership-subclosure root")
        return resolved
    _require_independent_c7_registry(resolved)
    if registry_id == CURRENT_COMBINED_PROFILE_REGISTRY_ID:
        import scalar_a1_release_current_profile_registry as current_profiles
        registry = current_profiles.compile_current_membership_profile_registry_candidate()
    else:
        registry = _membership_profile_registry()
    allowed = set(registry._profiles)
    outgoing = {}
    for edge in resolved.manifest["body"]["dependency_occurrences"]:
        outgoing.setdefault(edge["dependent_artifact_id"], []).append(
            edge["dependency_artifact_id"])
    reachable = set()
    pending = [root_reference["artifact_id"]]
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
            raise IndependentC7RecordRejected(
                "membership dependency escaped the immutable 66 profiles")
        assignments.append(
            (reference, resolved.artifact_bytes(artifact_id)))
    membership, _canonical = CLOSURE.build_and_resolve_closure(
        [root_reference], assignments, registry)
    return membership


def _load_logical_identity(resolved, reference, level):
    raw = _resolved_raw(
        resolved, reference, "independent C7 logical " + level)
    identity = _loads_exact(raw)
    if identity.get("id") != reference["artifact_id"]:
        raise IndependentC7RecordRejected(
            "independent C7 logical identity address changed")
    try:
        if level == "F":
            F_ARTIFACT.validate_logical_presentation_identity(identity)
        else:
            R_ARTIFACT.validate_logical_presentation_identity(identity)
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC7RecordRejected(
            "independent C7 logical presentation is invalid") from exc
    return identity


def _membership_inputs(receipt, resolved):
    MEMBERSHIP.validate_resolved_receipt(receipt, resolved)
    body = receipt["body"]
    admission = _load_reference(
        resolved, body["candidate_admission_receipt"],
        ADMISSION.loads_receipt, "receipt_id",
        "independent C7 candidate admission")
    admission_resolved = MEMBERSHIP._admission_subclosure(resolved, admission)
    target, _semantic, category_identity = MEMBERSHIP._membership_inputs(
        admission, admission_resolved)
    level = body["level"]
    if target["body"]["level"] != level:
        raise IndependentC7RecordRejected(
            "independent C7 membership target changed level")
    _same_identity(
        category_identity, body["category_identity"],
        "independent C7 membership category identity")
    c6 = _load_reference(
        admission_resolved, target["body"]["c6_assurance"],
        C6_ASSURANCE.loads_assurance, "assurance_id",
        "independent C7 C6 assurance")
    rows = [
        row["presentation"]
        for row in c6["body"]["logical_coordinates"]
        if row.get("level") == level
    ]
    if len(rows) != 1:
        raise IndependentC7RecordRejected(
            "independent C7 C6 input did not resolve exactly once")
    logical_ref = rows[0]
    _validate_reference(
        logical_ref, _LOGICAL_SCHEMAS[level],
        "independent C7 logical presentation")
    logical = _load_logical_identity(admission_resolved, logical_ref, level)
    return {
        "admission": admission,
        "admission_resolved": admission_resolved,
        "target": target,
        "c6": c6,
        "logical_reference": logical_ref,
        "logical": logical,
        "category_identity": category_identity,
    }


def _replay_document(
        runtime, implementation, membership_receipt, inputs, math,
        *, fusion_replay=None):
    validate_runtime(runtime)
    validate_implementation(implementation)
    MEMBERSHIP.validate_receipt(membership_receipt)
    level = membership_receipt["body"]["level"]
    logical = inputs["logical"]
    category_identity = inputs["category_identity"]
    _validate_math(math, level, logical, category_identity)
    if runtime["body"]["base_category_membership_runtime"] != (
            membership_receipt["body"]["runtime_contract"]):
        raise IndependentC7RecordRejected(
            "independent C7 runtime differs from membership runtime")
    if level == "F":
        if fusion_replay is not None:
            raise IndependentC7RecordRejected(
                "independent F C7 construction received an F parent")
        parent_reference = None
    else:
        if fusion_replay is None:
            raise IndependentC7RecordRejected(
                "independent R C7 construction lacks its F replay")
        validate_replay(fusion_replay)
        fusion_body = fusion_replay["body"]
        if (
                fusion_body["level"] != "F" or
                fusion_body["route"] != membership_receipt["body"]["route"] or
                membership_receipt["body"]["fusion_membership_receipt"] !=
                    fusion_body["candidate_membership_receipt"]):
            raise IndependentC7RecordRejected(
                "independent R C7 construction changed its F evidence")
        _same_identity(
            K2.expected_f_parent_identity(category_identity),
            fusion_body["independent_category_identity"],
            "independent R C7 projected F parent")
        parent_reference = replay_reference(fusion_replay)
    body = {
        "activation": "release-candidate",
        "authority": REPLAY_AUTHORITY,
        "route": membership_receipt["body"]["route"],
        "level": level,
        "replay_profile": (
            "complete-independent-f-sp2@candidate-v1" if level == "F" else
            "complete-independent-joint-fr-sp2@candidate-v1"),
        "runtime_contract": runtime_reference(runtime),
        "implementation": implementation_reference(implementation),
        "candidate_membership_receipt": MEMBERSHIP.receipt_reference(
            membership_receipt),
        "candidate_admission_receipt": ADMISSION.receipt_reference(
            inputs["admission"]),
        "c6_assurance": C6_ASSURANCE.assurance_reference(inputs["c6"]),
        "logical_presentation": _identity_reference(
            logical, _LOGICAL_SCHEMAS[level],
            "independent C7 logical presentation"),
        "primary_category_identity": _copy_exact(category_identity),
        "independent_math": _copy_exact(math),
        "independent_category_identity": _copy_exact(
            math["body"]["independent_semantic_subject"]),
        "fusion_independent_replay": parent_reference,
        "equivalence_ruleset": _EQUIVALENCE_RULESETS[level],
        "complete_membership_join_replayed": True,
        "complete_c6_input_consumed": True,
        "complete_minimizer_fibre_consumed": True,
        "complete_sp2_envelope_compared": True,
        "independent_c7_assurance_established": True,
        "category_algebra_recomputed": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_computed": False,
        "global_quotient_computed": False,
        "c8_computed": False,
        **{field: False for field in _FALSE_AUTHORITY_FIELDS},
    }
    document = {
        "schema": REPLAY_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "replay_id": _content_id(_REPLAY_PREFIX, _REPLAY_TAG, body),
        "body": body,
    }
    return validate_replay(document)


def _manifest_document(
        runtime, implementation, membership_manifest, replays):
    validate_runtime(runtime)
    validate_implementation(implementation)
    MEMBERSHIP.validate_manifest(membership_manifest)
    if not isinstance(replays, (tuple, list)) or len(replays) not in {1, 2}:
        raise IndependentC7RecordRejected(
            "independent C7 manifest requires F or exact F/R replays")
    for replay in replays:
        validate_replay(replay)
    levels = [replay["body"]["level"] for replay in replays]
    if levels != (["F"] if len(replays) == 1 else ["F", "R"]):
        raise IndependentC7RecordRejected(
            "independent C7 manifest replay levels changed")
    runtime_ref = runtime_reference(runtime)
    implementation_ref = implementation_reference(implementation)
    route = replays[0]["body"]["route"]
    if any(
            replay["body"]["route"] != route or
            replay["body"]["runtime_contract"] != runtime_ref or
            replay["body"]["implementation"] != implementation_ref
            for replay in replays):
        raise IndependentC7RecordRejected(
            "independent C7 manifest crossed route/runtime/implementation")
    membership_rows = membership_manifest["body"]["memberships"]
    if [row["receipt"] for row in membership_rows] != [
            replay["body"]["candidate_membership_receipt"]
            for replay in replays]:
        raise IndependentC7RecordRejected(
            "independent C7 manifest changed membership accounting")
    rows = [
        {
            "level": replay["body"]["level"],
            "replay": replay_reference(replay),
            "category_identity": _copy_exact(
                replay["body"]["independent_category_identity"]),
        }
        for replay in replays
    ]
    body = {
        "activation": "release-candidate",
        "authority": MANIFEST_AUTHORITY,
        "route": route,
        "runtime_contract": runtime_ref,
        "implementation": implementation_ref,
        "category_membership_manifest": MEMBERSHIP.manifest_reference(
            membership_manifest),
        "replays": rows,
        "root_replay": rows[-1]["replay"],
        "replay_count": len(rows),
        "replay_accounting_sha256": _sha256(CI.canonical_bytes(rows)),
        "complete_membership_chain_consumed": True,
        "independent_c7_assurance_established": True,
        "released_category_canon_established": False,
        "current_view_established": False,
        "category_uniqueness_established": False,
        "solution_family_exhaustion_computed": False,
        "global_quotient_computed": False,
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


def _validate_resolved_replay(
        document, resolved, active, validated, membership_validated):
    validate_replay(document)
    _require_independent_c7_registry(resolved)
    _resolved_raw(
        resolved, replay_reference(document),
        "resolved independent C7 replay")
    replay_id = document["replay_id"]
    if replay_id in validated:
        return document
    if replay_id in active:
        raise IndependentC7RecordRejected(
            "independent C7 replay parent cycle detected")
    active.add(replay_id)
    try:
        body = document["body"]
        runtime = _load_reference(
            resolved, body["runtime_contract"], loads_runtime, "runtime_id",
            "independent C7 replay runtime")
        implementation = _load_reference(
            resolved, body["implementation"], loads_implementation,
            "implementation_id", "independent C7 replay implementation")
        if implementation != implementation_document():
            raise IndependentC7RecordRejected(
                "independent C7 replay implementation differs from the "
                "executing source closure")
        membership_receipt = _load_reference(
            resolved, body["candidate_membership_receipt"],
            MEMBERSHIP.loads_receipt, "receipt_id",
            "independent C7 membership receipt")
        membership_id = membership_receipt["receipt_id"]
        membership_resolved = _membership_subclosure(
            resolved, MEMBERSHIP.receipt_reference(membership_receipt))
        if membership_id not in membership_validated:
            MEMBERSHIP.validate_resolved_receipt(
                membership_receipt, membership_resolved)
            membership_validated.add(membership_id)
        inputs = _membership_inputs(membership_receipt, membership_resolved)
        fusion = None
        if body["fusion_independent_replay"] is not None:
            fusion = _load_reference(
                resolved, body["fusion_independent_replay"], loads_replay,
                "replay_id", "independent C7 F replay")
            _validate_resolved_replay(
                fusion, resolved, active, validated, membership_validated)
        math = C7.replay_category_identity(
            inputs["logical"], inputs["category_identity"],
            level=body["level"])
        math["body"]["exact_runtime_attestation"] = _copy_exact(
            body["independent_math"]["body"]["exact_runtime_attestation"])
        expected = _replay_document(
            runtime, implementation, membership_receipt, inputs, math,
            fusion_replay=fusion)
        if expected != document:
            raise IndependentC7RecordRejected(
                "independent C7 replay differs from fresh complete replay")
        validated.add(replay_id)
    finally:
        active.remove(replay_id)
    return document


def validate_resolved_replay(document, resolved):
    """Freshly rerun every mathematical join behind one replay record."""
    return _validate_resolved_replay(
        document, resolved, set(), set(), set())


def validate_resolved_manifest(document, resolved):
    """Freshly reproduce a complete F or F/R independent-C7 manifest."""
    validate_manifest(document)
    _require_independent_c7_registry(resolved)
    _resolved_raw(
        resolved, manifest_reference(document),
        "resolved independent C7 manifest")
    body = document["body"]
    runtime = _load_reference(
        resolved, body["runtime_contract"], loads_runtime, "runtime_id",
        "independent C7 manifest runtime")
    implementation = _load_reference(
        resolved, body["implementation"], loads_implementation,
        "implementation_id", "independent C7 manifest implementation")
    if implementation != implementation_document():
        raise IndependentC7RecordRejected(
            "independent C7 manifest implementation differs from the "
            "executing source closure")
    membership_manifest = _load_reference(
        resolved, body["category_membership_manifest"],
        MEMBERSHIP.loads_manifest, "manifest_id",
        "independent C7 membership manifest")
    membership_resolved = _membership_subclosure(
        resolved, MEMBERSHIP.manifest_reference(membership_manifest))
    MEMBERSHIP.validate_resolved_manifest(
        membership_manifest, membership_resolved)
    replays = [
        _load_reference(
            resolved, row["replay"], loads_replay, "replay_id",
            "independent C7 manifest " + row["level"] + " replay")
        for row in body["replays"]
    ]
    _validate_resolved_replay(
        replays[-1], resolved, set(), set(), set())
    expected = _manifest_document(
        runtime, implementation, membership_manifest, replays)
    if expected != document:
        raise IndependentC7RecordRejected(
            "independent C7 manifest differs from fresh exact joins")
    return document


_SESSION_FACTORY_TOKEN = object()


class IndependentC7Session:
    """One process-local construction session over a 66-profile closure."""

    __slots__ = ("_resolved", "_runtime_raw", "_sealed")

    def __init__(self, resolved, runtime_capability, *, _factory_token=None):
        if _factory_token is not _SESSION_FACTORY_TOKEN:
            raise IndependentC7RecordRejected(
                "independent C7 session lacks its fixed factory")
        if not isinstance(runtime_capability, ValidatedIndependentC7Runtime):
            raise IndependentC7RecordRejected(
                "independent C7 session lacks its runtime capability")
        runtime_document = loads_runtime(runtime_capability._raw)
        current = runtime_document["body"]["profile_registry"][
            "registry_id"] == CURRENT_COMBINED_PROFILE_REGISTRY_ID
        expected_membership = (
            MEMBERSHIP.CURRENT_COMBINED_PROFILE_REGISTRY_ID if current else
            MEMBERSHIP.COMBINED_PROFILE_REGISTRY_ID)
        _require_membership_registry(resolved)
        if _registry_id(resolved) != expected_membership:
            raise IndependentC7RecordRejected(
                "independent C7 membership evidence mixes provenance modes")
        object.__setattr__(self, "_resolved", resolved)
        object.__setattr__(self, "_runtime_raw", runtime_capability._raw)
        object.__setattr__(self, "_sealed", True)

    def __setattr__(self, _name, _value):
        if getattr(self, "_sealed", False):
            raise AttributeError("independent C7 session is immutable")
        object.__setattr__(self, _name, _value)

    def __reduce__(self):
        raise TypeError("independent C7 session is process-local")

    def build_replays(
            self, fusion_membership_receipt, membership_manifest,
        braided_membership_receipt=None):
        runtime = loads_runtime(self._runtime_raw)
        MEMBERSHIP.validate_resolved_manifest(
            membership_manifest, self._resolved)
        if runtime["body"]["base_category_membership_runtime"] != (
                membership_manifest["body"]["runtime_contract"]):
            raise IndependentC7RecordRejected(
                "independent C7 runtime differs from membership manifest")
        supplied = [MEMBERSHIP.receipt_reference(
            fusion_membership_receipt)]
        if braided_membership_receipt is not None:
            supplied.append(MEMBERSHIP.receipt_reference(
                braided_membership_receipt))
        expected_memberships = [
            row["receipt"]
            for row in membership_manifest["body"]["memberships"]]
        if supplied != expected_memberships:
            raise IndependentC7RecordRejected(
                "independent C7 inputs differ from the membership manifest")
        implementation = implementation_document()
        f_inputs = _membership_inputs(
            fusion_membership_receipt, self._resolved)
        f_math = C7.replay_category_identity(
            f_inputs["logical"], f_inputs["category_identity"], level="F")
        f_replay = _replay_document(
            runtime, implementation, fusion_membership_receipt,
            f_inputs, f_math)
        if braided_membership_receipt is None:
            replays = [f_replay]
            r_replay = None
        else:
            r_inputs = _membership_inputs(
                braided_membership_receipt, self._resolved)
            r_math = C7.replay_category_identity(
                r_inputs["logical"], r_inputs["category_identity"], level="R")
            r_replay = _replay_document(
                runtime, implementation, braided_membership_receipt,
                r_inputs, r_math, fusion_replay=f_replay)
            replays = [f_replay, r_replay]
        return {
            "implementation": implementation,
            "fusion_replay": f_replay,
            "braided_replay": r_replay,
            "manifest": _manifest_document(
                runtime, implementation, membership_manifest, replays),
        }


def open_independent_c7_session(resolved, *, runtime_capability):
    return IndependentC7Session(
        resolved, runtime_capability, _factory_token=_SESSION_FACTORY_TOKEN)


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence, reference=_copy_exact(reference))


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile="fixed-independent-c7-occurrences@v1",
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def overlay_artifact_profiles():
    return (
        _profile(
            IMPLEMENTATION_SCHEMA, (
                ("independent_c7_component", _SOURCE_PROFILES),
            ), loads_implementation, implementation_occurrences,
            "independent-c7-implementation-content-address@v1"),
        _profile(
            MANIFEST_SCHEMA, (
                ("category_membership_manifest", (MEMBERSHIP.MANIFEST_SCHEMA,)),
                ("independent_c7_implementation", (IMPLEMENTATION_SCHEMA,)),
                ("independent_c7_replay", (REPLAY_SCHEMA,)),
                ("independent_c7_runtime", (RUNTIME_SCHEMA,)),
            ), loads_manifest, manifest_occurrences,
            "independent-c7-manifest-content-address@v1"),
        _profile(
            REPLAY_SCHEMA, (
                ("c6_assurance", (C6_ASSURANCE.ASSURANCE_SCHEMA,)),
                ("candidate_admission_receipt", (ADMISSION.RECEIPT_SCHEMA,)),
                ("candidate_category_membership", (MEMBERSHIP.RECEIPT_SCHEMA,)),
                ("fusion_independent_c7_replay", (REPLAY_SCHEMA,)),
                ("independent_c7_implementation", (IMPLEMENTATION_SCHEMA,)),
                ("independent_c7_runtime", (RUNTIME_SCHEMA,)),
                ("logical_presentation", tuple(_LOGICAL_SCHEMAS.values())),
            ), loads_replay, replay_occurrences,
            "independent-c7-replay-content-address@v1"),
        _profile(
            RUNTIME_SCHEMA, (
                ("base_category_membership_runtime", (MEMBERSHIP.RUNTIME_SCHEMA,)),
                ("effective_component_registry", ("json-document-source@v1",)),
                ("independent_c7_runtime_component", _SOURCE_PROFILES),
            ), loads_runtime, runtime_occurrences,
            "independent-c7-runtime-content-address@v1"),
    )


def _compile_unchecked():
    base = MEMBERSHIP.compile_category_membership_profile_registry_candidate()
    base_profiles = tuple(
        base._profiles[schema] for schema in sorted(base._profiles))
    overlay = overlay_artifact_profiles()
    if len(overlay) != OVERLAY_PROFILE_COUNT:
        raise IndependentC7RecordRejected(
            "independent C7 overlay profile count changed")
    registry = CLOSURE.compile_candidate_profile_registry(
        (*base_profiles, *overlay))
    base_rows = {
        row["artifact_schema"]: row
        for row in base.document["body"]["profiles"]
    }
    combined_rows = {
        row["artifact_schema"]: row
        for row in registry.document["body"]["profiles"]
    }
    if any(combined_rows.get(schema) != row
           for schema, row in base_rows.items()):
        raise IndependentC7RecordRejected(
            "independent C7 changed the immutable 66-profile base")
    expected = {
        *base_rows, IMPLEMENTATION_SCHEMA, RUNTIME_SCHEMA,
        REPLAY_SCHEMA, MANIFEST_SCHEMA,
    }
    if (
            len(base_rows) != BASE_PROFILE_COUNT or
            len(combined_rows) != COMBINED_PROFILE_COUNT or
            set(combined_rows) != expected):
        raise IndependentC7RecordRejected(
            "independent C7 combined profile universe changed")
    return registry


def compile_independent_c7_profile_registry_candidate():
    registry = _compile_unchecked()
    if registry.document["registry_id"] != COMBINED_PROFILE_REGISTRY_ID:
        raise IndependentC7RecordRejected(
            "independent C7 profile registry differs from its binding")
    return registry
