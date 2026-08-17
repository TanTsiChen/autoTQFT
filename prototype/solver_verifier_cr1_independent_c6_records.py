"""Registered exact-byte records for independent CR-1 C6 evidence.

The process-local executor emits a generic independent verification receipt,
but the immutable 37-profile successor registry cannot reinterpret that
receipt under new kernel and runtime profiles.  This module therefore wraps
the complete generic receipt bytes in a new content-addressed record and
registers every referenced dependency explicitly.  The embedded receipt is
not added as a second closure artifact: the wrapper identity binds its exact
bytes, while its dependency occurrences close the evidence graph.

Validation here is structural and transport-only.  It validates complete
logical coordinates, reconstructs their deterministic matrix transports, and
checks exact joins; it never runs pentagon, hexagon, search, equivalence,
assurance, admission, state, or writer mathematics.
"""

import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_f_primary_artifact as F_ARTIFACT
import atlas_n_primary_artifact as N_ARTIFACT
import atlas_r_primary_artifact as R_ARTIFACT
import canonical_identity as CI
import closed_artifact_closure as CLOSURE
import db_schema
import exact_runtime_attestation_v2 as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6 as C6
import solver_verifier_cr1_successor_adapter as ADAPTER
import solver_verifier_cr1_successor_compact as COMPACT


WRAPPER_SCHEMA = (
    "scientific-cr1-independent-c6-receipt@v1-candidate")
WRAPPER_AUTHORITY = (
    "registered_independent_c6_receipt_evidence_no_assurance_no_admission")
WRAPPER_SCOPE = (
    "one_adapter_bound_independent_c6_receipt_exact_dependency_closure")
PROFILE_RUNTIME_SCHEMA = (
    "atlas-independent-c6-runtime-contract@v1-candidate")
PROFILE_RUNTIME_AUTHORITY = (
    "source_bound_independent_c6_profile_runtime_no_verdict_no_writer")
PROFILE_RUNTIME_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "40ac6e648681512c3ea5d38ea2ae9e6f7f170d66abe532ab898d2be1607109b9")
CURRENT_PROFILE_RUNTIME_REGISTRY_ID = (
    "closed-artifact-profile-registry-sha256-"
    "5d9fafbb901d7894da5d6f4a6b98f5b086d46151f53fd499594e80397a325c3b")
ACCEPTED_PROFILE_RUNTIME_REGISTRY_IDS = frozenset({
    PROFILE_RUNTIME_REGISTRY_ID,
    CURRENT_PROFILE_RUNTIME_REGISTRY_ID,
})

PROFILE_SCHEMAS = tuple(sorted((
    RUNTIME.SCHEMA,
    C6.IMPLEMENTATION_SCHEMA,
    C6.KERNEL_SCHEMA,
    C6.N_LOGICAL_SCHEMA,
    C6.F_LOGICAL_SCHEMA,
    C6.R_LOGICAL_SCHEMA,
    C6.F_TRANSPORT_SCHEMA,
    C6.R_TRANSPORT_SCHEMA,
    PROFILE_RUNTIME_SCHEMA,
    WRAPPER_SCHEMA,
)))

_WRAPPER_PREFIX = "cr1-independent-c6-receipt-sha256-"
_WRAPPER_TAG = "autotqft-cr1-independent-c6-receipt@v1"
_KERNEL_PREFIX = "cr1-independent-c6-kernel-sha256-"
_KERNEL_TAG = "autotqft-cr1-independent-c6-kernel@v1"
_IMPLEMENTATION_PREFIX = "cr1-independent-c6-implementation-sha256-"
_IMPLEMENTATION_TAG = "autotqft-cr1-independent-c6-implementation@v1"
_PROFILE_RUNTIME_PREFIX = "atlas-independent-c6-runtime-sha256-"
_PROFILE_RUNTIME_TAG = "autotqft-atlas-independent-c6-runtime@v1"

_PRIMARY_PRESENTATION_SCHEMAS = (
    "complete-exact-nf-presentation@v1",
    "complete-exact-nfr-presentation@v1",
)
_PRIMARY_IMPLEMENTATION_SCHEMAS = (
    "scientific-braided-child-implementation@v1-candidate",
    "scientific-closed-object-implementation@v1-candidate",
)
_SOURCE_PROFILES = (
    "implementation-source@v1",
    "json-document-source@v1",
    "json-schema-source@v1",
    "julia-source@v1",
    "python-source@v1",
)

_HERE = os.path.dirname(os.path.abspath(__file__))
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_cr1_independent_c6_records_v1_candidate.schema.json")


class IndependentC6RecordRejected(ValueError):
    """The registered C6 evidence record crossed its exact boundary."""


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
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise IndependentC6RecordRejected(
            "registered C6 record failed its structural schema") from exc


def _loads_exact(raw):
    if not isinstance(raw, bytes):
        raise IndependentC6RecordRejected(
            "registered C6 artifact is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise IndependentC6RecordRejected(
            "registered C6 artifact is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise IndependentC6RecordRejected(
            "registered C6 artifact bytes are not canonical")
    return document


def _validate_reference(reference, expected, label, *, media_type=None):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise IndependentC6RecordRejected(
            label + " is not an exact artifact reference") from exc
    allowed = {expected} if isinstance(expected, str) else set(expected)
    if reference["artifact_schema"] not in allowed:
        raise IndependentC6RecordRejected(label + " has the wrong profile")
    if media_type is not None and reference["media_type"] != media_type:
        raise IndependentC6RecordRejected(
            label + " has the wrong media type")
    return reference


def _occurrence(role, occurrence, reference):
    return CLOSURE.DependencyOccurrence(
        role=role, occurrence=occurrence,
        reference=_copy_exact(reference))


def _levels_for_kernel(route, level):
    if route == ADAPTER.A1_ROUTE or level == "R":
        return ("F", "R"), ("N", "F", "R"), ("F", "R")
    return ("F",), ("N", "F"), ("F",)


def _validate_level_rows(rows, expected_levels, value_field, label):
    if (not isinstance(rows, list) or
            [row.get("level") for row in rows] != list(expected_levels) or
            any(not isinstance(row, dict) or
                set(row) != {"level", value_field} for row in rows)):
        raise IndependentC6RecordRejected(label + " rows changed")
    return rows


def _validate_no_authority(body):
    for field in (
            "scientific_authority", "category_identity_authority",
            "equivalence_authority", "admission_authority",
            "current_view_authority", "released_authority",
            "writer_authority", "product_authority"):
        if body.get(field) is not False:
            raise IndependentC6RecordRejected(
                "registered C6 record crossed authority at " + field)


def validate_runtime(document):
    try:
        RUNTIME.validate_recorded(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise IndependentC6RecordRejected(
            "C6 runtime-v2 artifact is invalid") from exc
    return document


def loads_runtime(raw):
    return validate_runtime(_loads_exact(raw))


def validate_profile_runtime(document):
    _schema_validate(document)
    if document.get("schema") != PROFILE_RUNTIME_SCHEMA:
        raise IndependentC6RecordRejected(
            "C6 profile RuntimeContract has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "base_successor_runtime_contract",
        "effective_component_registry", "profile_registry",
        "profile_component_binding", "components",
        "execution_runtime_schema", "exact_source_bytes_required",
        "caller_selected_callbacks", "category_algebra_recomputed",
        "scientific_authority", "category_identity_authority",
        "equivalence_authority", "admission_authority",
        "current_view_authority", "released_authority", "writer_authority",
        "product_authority",
    }
    if (set(body) != required or body["activation"] != "release-candidate" or
            body["authority"] != PROFILE_RUNTIME_AUTHORITY or
            body["profile_registry"].get("schema") !=
                CLOSURE.PROFILE_REGISTRY_SCHEMA or
            body["profile_registry"].get("registry_id") not in
                ACCEPTED_PROFILE_RUNTIME_REGISTRY_IDS or
            set(body["profile_registry"]) != {"schema", "registry_id"} or
            body["execution_runtime_schema"] != RUNTIME.SCHEMA or
            body["exact_source_bytes_required"] is not True or
            body["caller_selected_callbacks"] is not False or
            body["category_algebra_recomputed"] is not False):
        raise IndependentC6RecordRejected(
            "C6 profile RuntimeContract crossed its fixed boundary")
    _validate_reference(
        body["base_successor_runtime_contract"], COMPACT.RUNTIME_SCHEMA,
        "C6 profile RuntimeContract base", media_type="application/json")
    _validate_reference(
        body["effective_component_registry"], "json-document-source@v1",
        "C6 effective component registry", media_type="application/json")
    try:
        CI.validate_identity(
            body["profile_component_binding"], expected_namespace="VC")
    except ValueError as exc:
        raise IndependentC6RecordRejected(
            "C6 profile component binding is invalid") from exc
    components = body["components"]
    names = [row.get("logical_name") for row in components]
    if (not isinstance(components, list) or names != sorted(names) or
            len(names) != len(set(names)) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"}
                for row in components)):
        raise IndependentC6RecordRejected(
            "C6 profile RuntimeContract source list is not canonical")
    for row in components:
        _validate_reference(
            row["artifact"], _SOURCE_PROFILES,
            "C6 profile RuntimeContract component")
    _validate_no_authority(body)
    expected = _content_id(
        _PROFILE_RUNTIME_PREFIX, _PROFILE_RUNTIME_TAG, body)
    if document["runtime_id"] != expected:
        raise IndependentC6RecordRejected(
            "C6 profile RuntimeContract identity does not bind its body")
    return document


def loads_profile_runtime(raw):
    return validate_profile_runtime(_loads_exact(raw))


def profile_runtime_reference(document):
    validate_profile_runtime(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["runtime_id"], PROFILE_RUNTIME_SCHEMA, raw)


def profile_runtime_occurrences(document):
    validate_profile_runtime(document)
    body = document["body"]
    rows = [
        ("base_successor_runtime", "base-successor-runtime",
         body["base_successor_runtime_contract"]),
        ("effective_component_registry", "effective-component-registry",
         body["effective_component_registry"]),
    ]
    rows.extend(
        ("c6_profile_component", "component-%08d" % index,
         row["artifact"])
        for index, row in enumerate(body["components"]))
    return tuple(_occurrence(*row) for row in rows)


def _component_schema(logical_name):
    suffix = logical_name.rsplit(".", 1)[-1]
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "json" and (
            "/schemas/" in logical_name or
            logical_name.endswith(".schema.json")):
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    if suffix == "py":
        return "python-source@v1", "text/plain"
    return "implementation-source@v1", "text/plain"


def validate_implementation(document):
    _schema_validate(document)
    if document.get("schema") != C6.IMPLEMENTATION_SCHEMA:
        raise IndependentC6RecordRejected(
            "C6 implementation has the wrong schema")
    body = document["body"]
    required = {
        "authority", "implementation_profile", "components",
        "primary_verify_jl_imported", "shared_exact_number_substrate_only",
        "route_binder_is_a_separate_component",
        "complete_f_coordinate_universe_checked",
        "complete_r_coordinate_universe_checked_when_requested",
        "unknown_coordinates_selected", "solver_invoked",
        "solution_family_exhaustion_authority", "equivalence_authority",
        "global_quotient_authority", "category_identity_authority",
        "admission_authority", "writer_authority", "product_authority",
    }
    if (set(body) != required or
            body["authority"] != C6.IMPLEMENTATION_AUTHORITY or
            body["implementation_profile"] !=
                "exact-adapter-bound-matrix-f-or-full-fr-independent@v1" or
            body["primary_verify_jl_imported"] is not False or
            body["shared_exact_number_substrate_only"] is not True or
            body["route_binder_is_a_separate_component"] is not True or
            body["complete_f_coordinate_universe_checked"] is not True or
            body["complete_r_coordinate_universe_checked_when_requested"]
                is not True or
            any(body[field] is not False for field in (
                "unknown_coordinates_selected", "solver_invoked",
                "solution_family_exhaustion_authority",
                "equivalence_authority", "global_quotient_authority",
                "category_identity_authority", "admission_authority",
                "writer_authority", "product_authority"))):
        raise IndependentC6RecordRejected(
            "C6 implementation crossed its fixed mathematical boundary")
    rows = body["components"]
    names = [row.get("logical_name") for row in rows]
    if (names != sorted(C6._COMPONENT_FILES) or
            len(rows) != len(C6._COMPONENT_FILES) or
            any(not isinstance(row, dict) or
                set(row) != {"logical_name", "artifact"} for row in rows)):
        raise IndependentC6RecordRejected(
            "C6 implementation component universe changed")
    for row in rows:
        schema, media_type = _component_schema(row["logical_name"])
        reference = _validate_reference(
            row["artifact"], schema, "C6 implementation component",
            media_type=media_type)
        expected_id = "cr1-independent-c6-component-sha256-" + _sha256(
            CI.canonical_bytes([
                "autotqft-cr1-independent-c6-component@v1",
                row["logical_name"], reference["sha256"],
            ]))
        if reference["artifact_id"] != expected_id:
            raise IndependentC6RecordRejected(
                "C6 component identity changed")
    expected = _content_id(
        _IMPLEMENTATION_PREFIX, _IMPLEMENTATION_TAG, body)
    if document["implementation_id"] != expected:
        raise IndependentC6RecordRejected(
            "C6 implementation identity does not bind its body")
    return document


def loads_implementation(raw):
    return validate_implementation(_loads_exact(raw))


def implementation_occurrences(document):
    validate_implementation(document)
    return tuple(
        _occurrence(
            "c6_component", "component-%08d" % index, row["artifact"])
        for index, row in enumerate(document["body"]["components"]))


def _validate_logical_reference(reference, level, label):
    schemas = {
        "N": C6.N_LOGICAL_SCHEMA,
        "F": C6.F_LOGICAL_SCHEMA,
        "R": C6.R_LOGICAL_SCHEMA,
    }
    return _validate_reference(
        reference, schemas[level], label, media_type="application/json")


def validate_kernel(document):
    _schema_validate(document)
    if document.get("schema") != C6.KERNEL_SCHEMA:
        raise IndependentC6RecordRejected("C6 kernel has the wrong schema")
    body = document["body"]
    required = {
        "scope", "route", "requested_level", "adapter_records",
        "primary_evidence", "logical_coordinates", "transports",
        "runtime_contract", "implementation", "math_result",
        "shared_route_execution", "fresh_process",
        "primary_receipts_consumed", "complete_coordinate_projection_consumed",
        "primary_verifier_imported", "unknown_coordinates_selected",
        "solver_invoked", "solution_family_exhaustion_computed",
        "equivalence_computed", "category_identity_computed",
        "admission_authority", "released_authority", "writer_authority",
        "product_authority",
    }
    route = body.get("route")
    level = body.get("requested_level")
    if (set(body) != required or body["scope"] != C6.KERNEL_SCOPE or
            route not in {ADAPTER.SCALAR_ROUTE, ADAPTER.A1_ROUTE} or
            level not in {"F", "R"}):
        raise IndependentC6RecordRejected(
            "C6 kernel route contract changed")
    adapter_levels, logical_levels, transport_levels = _levels_for_kernel(
        route, level)
    adapters = _validate_level_rows(
        body["adapter_records"], adapter_levels, "record", "C6 adapter")
    primary = body["primary_evidence"]
    if (not isinstance(primary, list) or
            [row.get("level") for row in primary] != list(adapter_levels) or
            any(not isinstance(row, dict) or set(row) != {
                "level", "receipt", "source_presentation", "implementation",
            } for row in primary)):
        raise IndependentC6RecordRejected(
            "C6 primary-evidence rows changed")
    logical = _validate_level_rows(
        body["logical_coordinates"], logical_levels, "presentation",
        "C6 logical-coordinate")
    transports = _validate_level_rows(
        body["transports"], transport_levels, "transport", "C6 transport")
    for row in adapters:
        _validate_reference(
            row["record"], ADAPTER.DOCUMENT_SCHEMA, "C6 adapter record",
            media_type="application/json")
    for row in primary:
        _validate_reference(
            row["receipt"], CONTRACT.RECEIPT_SCHEMA,
            "C6 primary receipt", media_type="application/json")
        _validate_reference(
            row["source_presentation"], _PRIMARY_PRESENTATION_SCHEMAS,
            "C6 primary source presentation", media_type="application/json")
        _validate_reference(
            row["implementation"], _PRIMARY_IMPLEMENTATION_SCHEMAS,
            "C6 primary implementation", media_type="application/json")
    for row in logical:
        _validate_logical_reference(
            row["presentation"], row["level"],
            "C6 logical coordinate")
    for row in transports:
        _validate_reference(
            row["transport"],
            C6.F_TRANSPORT_SCHEMA if row["level"] == "F" else
            C6.R_TRANSPORT_SCHEMA,
            "C6 matrix transport", media_type="application/json")
    _validate_reference(
        body["runtime_contract"], RUNTIME.SCHEMA, "C6 runtime",
        media_type="application/json")
    _validate_reference(
        body["implementation"], C6.IMPLEMENTATION_SCHEMA,
        "C6 independent implementation", media_type="application/json")
    try:
        C6.validate_math_result(
            body["math_result"],
            "fusion_category" if level == "F" else
            "braided_fusion_category")
    except (TypeError, ValueError) as exc:
        raise IndependentC6RecordRejected(
            "C6 kernel math-result structure changed") from exc
    if (body["shared_route_execution"] is not (
                route == ADAPTER.A1_ROUTE) or
            body["fresh_process"] is not True or
            body["primary_receipts_consumed"] is not True or
            body["complete_coordinate_projection_consumed"] is not True or
            any(body[field] is not False for field in (
                "primary_verifier_imported", "unknown_coordinates_selected",
                "solver_invoked", "solution_family_exhaustion_computed",
                "equivalence_computed", "category_identity_computed",
                "admission_authority", "released_authority",
                "writer_authority", "product_authority"))):
        raise IndependentC6RecordRejected(
            "C6 kernel crossed its no-authority boundary")
    expected = _content_id(_KERNEL_PREFIX, _KERNEL_TAG, body)
    if document["kernel_id"] != expected:
        raise IndependentC6RecordRejected(
            "C6 kernel identity does not bind its body")
    return document


def loads_kernel(raw):
    return validate_kernel(_loads_exact(raw))


def _kernel_reference_rows(body):
    rows = [
        ("c6_runtime", "runtime", body["runtime_contract"]),
        ("c6_implementation", "implementation", body["implementation"]),
    ]
    rows.extend(
        ("adapter_record", "adapter-%08d" % index, row["record"])
        for index, row in enumerate(body["adapter_records"]))
    rows.extend(
        ("primary_receipt", "primary-%08d-receipt" % index, row["receipt"])
        for index, row in enumerate(body["primary_evidence"]))
    rows.extend(
        ("primary_source_presentation",
         "primary-%08d-source" % index, row["source_presentation"])
        for index, row in enumerate(body["primary_evidence"]))
    rows.extend(
        ("primary_implementation",
         "primary-%08d-implementation" % index, row["implementation"])
        for index, row in enumerate(body["primary_evidence"]))
    rows.extend(
        ("logical_coordinate", "logical-%08d" % index, row["presentation"])
        for index, row in enumerate(body["logical_coordinates"]))
    rows.extend(
        ("matrix_transport", "transport-%08d" % index, row["transport"])
        for index, row in enumerate(body["transports"]))
    return rows


def kernel_occurrences(document):
    validate_kernel(document)
    return tuple(
        _occurrence(*row) for row in _kernel_reference_rows(document["body"]))


def _validate_transport(document, level):
    try:
        db_schema.validate_spec_v3(document)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise IndependentC6RecordRejected(
            level + " C6 transport is not an exact spec@v3") from exc
    expected_ring = "cr1-independent-c6-parent-bound-" + level.lower()
    expected_cat = (
        "candidate-independent-presentation" if level == "F" else
        "candidate-independent-braiding-presentation")
    labels = document["labels"]
    positions = {label: index for index, label in enumerate(labels)}
    if (document["indexing"] != "multiplicity@v2" or
            document["ring"] != expected_ring or
            document["cat"] != expected_cat or
            labels != ["o%d" % index for index in range(len(labels))] or
            document["unit"] not in labels or
            document["unrecognised"] != [] or
            document["multiplicity_free"] is not True or
            (level == "F" and document["R"] != {}) or
            document["N"] != sorted(
                document["N"], key=lambda row: tuple(
                    positions[label] for label in row[:3])) or
            any(row[3] <= 0 for row in document["N"])):
        raise IndependentC6RecordRejected(
            level + " C6 transport crossed its deterministic profile")
    return document


def loads_f_transport(raw):
    return _validate_transport(_loads_exact(raw), "F")


def loads_r_transport(raw):
    return _validate_transport(_loads_exact(raw), "R")


def _loads_logical(raw, level):
    identity = _loads_exact(raw)
    try:
        if level == "N":
            N_ARTIFACT.validate_logical_presentation_identity(identity)
        elif level == "F":
            F_ARTIFACT.validate_logical_presentation_identity(identity)
        else:
            R_ARTIFACT.validate_logical_presentation_identity(identity)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise IndependentC6RecordRejected(
            level + " C6 logical-coordinate identity is invalid") from exc
    return identity


def loads_n_logical(raw):
    return _loads_logical(raw, "N")


def loads_f_logical(raw):
    return _loads_logical(raw, "F")


def loads_r_logical(raw):
    return _loads_logical(raw, "R")


def _no_dependencies(_document):
    return ()


def validate_wrapper(document):
    _schema_validate(document)
    if document.get("schema") != WRAPPER_SCHEMA:
        raise IndependentC6RecordRejected(
            "C6 receipt wrapper has the wrong schema")
    body = document["body"]
    required = {
        "activation", "authority", "scope", "route", "level",
        "embedded_receipt", "embedded_receipt_reference", "kernel",
        "adapter_records", "primary_evidence", "logical_coordinates",
        "transports", "runtime_contract", "implementation",
        "closure_runtime_contract",
        "component_closure", "fusion_independent_receipt",
        "receipt_outcome", "embedded_receipt_is_separate_closure_artifact",
        "independent_mathematical_replay_consumed",
        "assurance_composite_computed", "category_algebra_recomputed",
        "solution_family_exhaustion_computed", "equivalence_computed",
        "scientific_authority", "category_identity_authority",
        "equivalence_authority", "admission_authority",
        "current_view_authority", "released_authority", "writer_authority",
        "product_authority",
    }
    route = body.get("route")
    level = body.get("level")
    if (set(body) != required or body["activation"] != "proposal-only" or
            body["authority"] != WRAPPER_AUTHORITY or
            body["scope"] != WRAPPER_SCOPE or
            route not in {ADAPTER.SCALAR_ROUTE, ADAPTER.A1_ROUTE} or
            level not in {"F", "R"}):
        raise IndependentC6RecordRejected(
            "C6 receipt wrapper route contract changed")
    try:
        CONTRACT.validate_verification_receipt(body["embedded_receipt"])
        receipt_reference = CONTRACT.document_reference(
            body["embedded_receipt"])
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise IndependentC6RecordRejected(
            "C6 wrapper embedded receipt is invalid") from exc
    if (body["embedded_receipt_reference"] != receipt_reference or
            body["embedded_receipt"]["body"]["verifier_role"] !=
                "independent_exact_replay" or
            body["embedded_receipt"]["body"]["outcome"] !=
                body["receipt_outcome"]):
        raise IndependentC6RecordRejected(
            "C6 wrapper changed its embedded independent receipt")
    _validate_reference(
        body["kernel"], C6.KERNEL_SCHEMA, "C6 wrapper kernel",
        media_type="application/json")
    adapter_levels, logical_levels, transport_levels = _levels_for_kernel(
        route, level)
    _validate_level_rows(
        body["adapter_records"], adapter_levels, "record", "C6 wrapper adapter")
    primary = body["primary_evidence"]
    if (not isinstance(primary, list) or
            [row.get("level") for row in primary] != list(adapter_levels) or
            any(not isinstance(row, dict) or set(row) != {
                "level", "receipt", "source_presentation", "implementation",
            } for row in primary)):
        raise IndependentC6RecordRejected(
            "C6 wrapper primary evidence changed")
    _validate_level_rows(
        body["logical_coordinates"], logical_levels, "presentation",
        "C6 wrapper logical-coordinate")
    _validate_level_rows(
        body["transports"], transport_levels, "transport",
        "C6 wrapper transport")
    for role, _occurrence_name, reference in _kernel_reference_rows(body):
        del role, _occurrence_name
        CONTRACT._validate_artifact_reference(reference)
    _validate_reference(
        body["runtime_contract"], RUNTIME.SCHEMA, "C6 wrapper runtime",
        media_type="application/json")
    _validate_reference(
        body["implementation"], C6.IMPLEMENTATION_SCHEMA,
        "C6 wrapper implementation", media_type="application/json")
    _validate_reference(
        body["closure_runtime_contract"], PROFILE_RUNTIME_SCHEMA,
        "C6 wrapper profile RuntimeContract", media_type="application/json")
    components = body["component_closure"]
    if (not isinstance(components, list) or
            components != sorted(
                components, key=lambda reference: reference["artifact_id"]) or
            len({row["artifact_id"] for row in components}) != len(components)):
        raise IndependentC6RecordRejected(
            "C6 wrapper component closure is not canonical")
    for reference in components:
        _validate_reference(
            reference, _SOURCE_PROFILES, "C6 wrapper component")
    parent = body["fusion_independent_receipt"]
    if level == "F":
        if parent is not None:
            raise IndependentC6RecordRejected(
                "F C6 wrapper acquired an independent parent")
    else:
        _validate_reference(
            parent, WRAPPER_SCHEMA, "R C6 fusion wrapper parent",
            media_type="application/json")
    receipt = body["embedded_receipt"]["body"]
    expected_profiles = {
        "F": (
            "fusion-category-validity@v1",
            "cr1-adapter-bound-independent-matrix-fusion@v1"),
        "R": (
            "braided-fusion-category-validity@v1",
            "cr1-adapter-bound-independent-matrix-braided@v1"),
    }
    proposition, verification_route = expected_profiles[level]
    current_primary = next(
        row for row in primary if row["level"] == level)
    evidence = [
        reference
        for trace in receipt["execution_trace"]
        for reference in trace["evidence_artifacts"]]
    if (receipt["proposition_profile"] != proposition or
            receipt["verification_route_profile"] != verification_route or
            receipt["subject"] != current_primary["source_presentation"] or
            receipt["runtime_contract"] != body["runtime_contract"] or
            receipt["implementation"] != body["implementation"] or
            receipt["component_closure"] != components or
            receipt["parent_receipt_ids"] != [
                current_primary["receipt"]["artifact_id"]] or
            receipt["parent_implementation_ids"] != [
                current_primary["implementation"]["artifact_id"]] or
            not evidence or any(reference != body["kernel"]
                                for reference in evidence)):
        raise IndependentC6RecordRejected(
            "C6 wrapper receipt-to-dependency join changed")
    if (body["embedded_receipt_is_separate_closure_artifact"] is not False or
            body["independent_mathematical_replay_consumed"] is not True or
            body["assurance_composite_computed"] is not False or
            body["category_algebra_recomputed"] is not False or
            body["solution_family_exhaustion_computed"] is not False or
            body["equivalence_computed"] is not False):
        raise IndependentC6RecordRejected(
            "C6 wrapper crossed its evidence-only boundary")
    _validate_no_authority(body)
    expected = _content_id(_WRAPPER_PREFIX, _WRAPPER_TAG, body)
    if document["c6_receipt_id"] != expected:
        raise IndependentC6RecordRejected(
            "C6 wrapper identity does not bind its complete body")
    return document


def loads_wrapper(raw):
    return validate_wrapper(_loads_exact(raw))


def wrapper_reference(document):
    validate_wrapper(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["c6_receipt_id"], WRAPPER_SCHEMA, raw)


def wrapper_occurrences(document):
    validate_wrapper(document)
    body = document["body"]
    rows = [
        ("c6_kernel", "kernel", body["kernel"]),
        ("c6_runtime", "runtime", body["runtime_contract"]),
        ("c6_implementation", "implementation", body["implementation"]),
        ("c6_profile_runtime", "profile-runtime",
         body["closure_runtime_contract"]),
    ]
    rows.extend(
        ("c6_component", "component-%08d" % index, reference)
        for index, reference in enumerate(body["component_closure"]))
    rows.extend(_kernel_reference_rows(body)[2:])
    if body["fusion_independent_receipt"] is not None:
        rows.append((
            "fusion_c6_wrapper", "fusion-independent-receipt",
            body["fusion_independent_receipt"]))
    return tuple(_occurrence(*row) for row in rows)


def wrapper_document(
        execution, level, *, closure_runtime_contract,
        fusion_wrapper=None):
    if not isinstance(execution, C6.IndependentC6Execution):
        raise IndependentC6RecordRejected(
            "C6 wrapper requires a process-local independent execution")
    if level not in {"F", "R"}:
        raise IndependentC6RecordRejected("unknown C6 wrapper level")
    receipt = execution.receipt(level)
    receipt_reference = CONTRACT.document_reference(receipt)
    if execution.artifact_reference(
            receipt_reference["artifact_id"]) != receipt_reference:
        raise IndependentC6RecordRejected(
            "C6 execution changed its generic receipt reference")
    evidence = {
        reference["artifact_id"]: reference
        for trace in receipt["body"]["execution_trace"]
        for reference in trace["evidence_artifacts"]}
    if len(evidence) != 1:
        raise IndependentC6RecordRejected(
            "C6 receipt does not name exactly one kernel")
    kernel_reference = next(iter(evidence.values()))
    kernel = loads_kernel(
        execution.artifact_bytes(kernel_reference["artifact_id"]))
    if execution.artifact_reference(
            kernel_reference["artifact_id"]) != kernel_reference:
        raise IndependentC6RecordRejected(
            "C6 execution changed its kernel reference")
    kernel_body = kernel["body"]
    if (kernel_body["requested_level"] != level or
            kernel_body["route"] != execution.route):
        raise IndependentC6RecordRejected(
            "C6 receipt and kernel route differ")
    _validate_reference(
        closure_runtime_contract, PROFILE_RUNTIME_SCHEMA,
        "C6 wrapper profile RuntimeContract", media_type="application/json")
    if level == "F":
        if fusion_wrapper is not None:
            raise IndependentC6RecordRejected(
                "F C6 wrapper received a fusion parent")
        parent_reference = None
    else:
        if fusion_wrapper is None:
            raise IndependentC6RecordRejected(
                "R C6 wrapper requires its exact F wrapper")
        parent_reference = wrapper_reference(fusion_wrapper)
        if fusion_wrapper["body"]["level"] != "F" or fusion_wrapper[
                "body"]["route"] != execution.route:
            raise IndependentC6RecordRejected(
                "R C6 wrapper received the wrong F parent")
    body = {
        "activation": "proposal-only",
        "authority": WRAPPER_AUTHORITY,
        "scope": WRAPPER_SCOPE,
        "route": execution.route,
        "level": level,
        "embedded_receipt": _copy_exact(receipt),
        "embedded_receipt_reference": _copy_exact(receipt_reference),
        "kernel": _copy_exact(kernel_reference),
        "adapter_records": _copy_exact(kernel_body["adapter_records"]),
        "primary_evidence": _copy_exact(kernel_body["primary_evidence"]),
        "logical_coordinates": _copy_exact(
            kernel_body["logical_coordinates"]),
        "transports": _copy_exact(kernel_body["transports"]),
        "runtime_contract": _copy_exact(kernel_body["runtime_contract"]),
        "implementation": _copy_exact(kernel_body["implementation"]),
        "closure_runtime_contract": _copy_exact(
            closure_runtime_contract),
        "component_closure": _copy_exact(
            receipt["body"]["component_closure"]),
        "fusion_independent_receipt": _copy_exact(parent_reference),
        "receipt_outcome": receipt["body"]["outcome"],
        "embedded_receipt_is_separate_closure_artifact": False,
        "independent_mathematical_replay_consumed": True,
        "assurance_composite_computed": False,
        "category_algebra_recomputed": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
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
        "schema": WRAPPER_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "c6_receipt_id": _content_id(
            _WRAPPER_PREFIX, _WRAPPER_TAG, body),
        "body": body,
    }
    return validate_wrapper(document)


def build_route_wrappers(execution, *, closure_runtime_contract):
    fusion = wrapper_document(
        execution, "F",
        closure_runtime_contract=closure_runtime_contract)
    braided = wrapper_document(
        execution, "R", closure_runtime_contract=closure_runtime_contract,
        fusion_wrapper=fusion)
    return fusion, braided


def merge_exact_assignments(*groups):
    """Deduplicate equal assignments and reject every unequal binding."""
    merged = {}
    for group in groups:
        for reference, raw in group:
            _validate_reference(
                reference, reference.get("artifact_schema", ""),
                "C6 closure assignment")
            expected = CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"])
            if expected != reference:
                raise IndependentC6RecordRejected(
                    "C6 closure assignment differs from its exact bytes")
            artifact_id = reference["artifact_id"]
            prior = merged.get(artifact_id)
            if prior is not None and prior != (reference, raw):
                raise IndependentC6RecordRejected(
                    "C6 closure assignment has an unequal address collision")
            merged[artifact_id] = (_copy_exact(reference), raw)
    return tuple(merged[key] for key in sorted(merged))


def execution_assignments(execution, wrappers):
    """Return C6 closure assignments, excluding embedded generic receipts."""
    if not isinstance(execution, C6.IndependentC6Execution):
        raise IndependentC6RecordRejected(
            "C6 assignments require a process-local execution")
    receipt_ids = {
        CONTRACT.document_reference(execution.receipt(level))["artifact_id"]
        for level in ("F", "R")}
    assignments = [
        (reference, raw)
        for reference, raw in execution.artifact_assignments
        if reference["artifact_id"] not in receipt_ids]
    assignments.extend(
        (wrapper_reference(document), CI.canonical_bytes(document))
        for document in wrappers)
    return merge_exact_assignments(assignments)


def _resolved_raw(resolved, reference, label):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        raise IndependentC6RecordRejected(
            label + " requires a resolved exact-byte closure")
    try:
        if resolved.artifact_reference(reference["artifact_id"]) != reference:
            raise IndependentC6RecordRejected(
                label + " reference differs from the resolved closure")
        raw = resolved.artifact_bytes(reference["artifact_id"])
    except (CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved) as exc:
        raise IndependentC6RecordRejected(
            label + " is outside the resolved closure") from exc
    expected = CONTRACT.artifact_reference(
        reference["artifact_id"], reference["artifact_schema"], raw,
        media_type=reference["media_type"])
    if expected != reference:
        raise IndependentC6RecordRejected(
            label + " bytes differ from their exact reference")
    return raw


def _resolved_document(resolved, reference, loader, label):
    return loader(_resolved_raw(resolved, reference, label))


def _logical_identity_from_adapter(adapter, level):
    body = ADAPTER.adapter_record_identity(adapter)["payload"]
    reference = body["logical_coordinates"][
        {"N": "n_logical_presentation",
         "F": "f_logical_presentation",
         "R": "r_logical_presentation"}[level]]
    if reference is None:
        raise IndependentC6RecordRejected(
            "C6 adapter lacks required " + level + " coordinates")
    try:
        return C6._identity(reference, "C6 adapter logical " + level)
    except (TypeError, ValueError) as exc:
        raise IndependentC6RecordRejected(
            "C6 adapter logical coordinates are invalid") from exc


def _assert_outer_identity(reference, document, identity_field, label):
    if reference["artifact_id"] != document[identity_field]:
        raise IndependentC6RecordRejected(
            label + " outer address differs from its content identity")


def validate_resolved_wrapper(document, resolved, _active=None):
    """Validate every exact dependency join without rerunning C4 or C5."""
    validate_wrapper(document)
    reference = wrapper_reference(document)
    _resolved_raw(resolved, reference, "C6 wrapper")
    active = set() if _active is None else _active
    wrapper_id = document["c6_receipt_id"]
    if wrapper_id in active:
        raise IndependentC6RecordRejected("C6 wrapper parent cycle detected")
    active.add(wrapper_id)
    try:
        body = document["body"]
        kernel = _resolved_document(
            resolved, body["kernel"], loads_kernel, "C6 kernel")
        _assert_outer_identity(
            body["kernel"], kernel, "kernel_id", "C6 kernel")
        kernel_body = kernel["body"]
        for field in (
                "adapter_records", "primary_evidence", "logical_coordinates",
                "transports", "runtime_contract", "implementation"):
            if body[field] != kernel_body[field]:
                raise IndependentC6RecordRejected(
                    "C6 wrapper differs from kernel field " + field)

        runtime = _resolved_document(
            resolved, body["runtime_contract"], loads_runtime,
            "C6 runtime-v2")
        if body["runtime_contract"]["artifact_id"] != runtime[
                "attestation_id"]:
            raise IndependentC6RecordRejected(
                "C6 runtime outer address differs from its attestation")
        closure_runtime = _resolved_document(
            resolved, body["closure_runtime_contract"],
            loads_profile_runtime, "C6 profile RuntimeContract")
        _assert_outer_identity(
            body["closure_runtime_contract"], closure_runtime, "runtime_id",
            "C6 profile RuntimeContract")
        implementation = _resolved_document(
            resolved, body["implementation"], loads_implementation,
            "C6 implementation")
        _assert_outer_identity(
            body["implementation"], implementation, "implementation_id",
            "C6 implementation")
        implementation_components = [
            row["artifact"] for row in implementation["body"]["components"]]
        if body["component_closure"] != sorted(
                implementation_components,
                key=lambda component: component["artifact_id"]):
            raise IndependentC6RecordRejected(
                "C6 receipt component closure differs from implementation")
        for row in implementation["body"]["components"]:
            raw = _resolved_raw(
                resolved, row["artifact"], "C6 implementation component")
            if C6._component_reference(row["logical_name"], raw) != row[
                    "artifact"]:
                raise IndependentC6RecordRejected(
                    "C6 implementation component bytes changed")

        logical = {}
        logical_loaders = {
            "N": loads_n_logical,
            "F": loads_f_logical,
            "R": loads_r_logical,
        }
        for row in body["logical_coordinates"]:
            identity = _resolved_document(
                resolved, row["presentation"],
                logical_loaders[row["level"]],
                "C6 logical " + row["level"])
            _assert_outer_identity(
                row["presentation"], identity, "id",
                "C6 logical " + row["level"])
            logical[row["level"]] = identity

        adapters = {}
        for row in body["adapter_records"]:
            adapter = _resolved_document(
                resolved, row["record"], COMPACT.loads_adapter,
                "C6 adapter " + row["level"])
            if COMPACT._adapter_reference(adapter) != row["record"]:
                raise IndependentC6RecordRejected(
                    "C6 adapter outer address changed")
            adapters[row["level"]] = adapter
        for adapter in adapters.values():
            adapter_body = ADAPTER.adapter_record_identity(adapter)["payload"]
            for level in logical:
                field = {
                    "N": "n_logical_presentation",
                    "F": "f_logical_presentation",
                    "R": "r_logical_presentation",
                }[level]
                if adapter_body["logical_coordinates"][field] is None:
                    continue
                if _logical_identity_from_adapter(
                        adapter, level) != logical[level]:
                    raise IndependentC6RecordRejected(
                        "C6 logical coordinate differs across exact adapters")
        if logical["F"]["payload"]["n_logical_presentation"] != logical["N"]:
            raise IndependentC6RecordRejected(
                "C6 logical F coordinate changed its exact N parent")
        if ("R" in logical and logical["R"]["payload"][
                "f_logical_presentation"] != logical["F"]):
            raise IndependentC6RecordRejected(
                "C6 logical R coordinate changed its exact F parent")

        primary = {row["level"]: row for row in body["primary_evidence"]}
        for level, row in primary.items():
            receipt = _resolved_document(
                resolved, row["receipt"], CONTRACT.loads_exact_document,
                "C6 primary receipt " + level)
            if CONTRACT.document_reference(receipt) != row["receipt"]:
                raise IndependentC6RecordRejected(
                    "C6 primary receipt outer address changed")
            _resolved_raw(
                resolved, row["source_presentation"],
                "C6 primary source presentation " + level)
            _resolved_raw(
                resolved, row["implementation"],
                "C6 primary implementation " + level)
            adapter_body = ADAPTER.adapter_record_identity(
                adapters[level])["payload"]
            if (adapter_body["source_receipt_reference"] != row["receipt"] or
                    adapter_body["source_presentation"] !=
                        row["source_presentation"] or
                    adapter_body["source_receipt"]["body"][
                        "implementation"] != row["implementation"]):
                raise IndependentC6RecordRejected(
                    "C6 primary evidence differs from its adapter")

        transports = {}
        for row in body["transports"]:
            loader = (
                loads_f_transport if row["level"] == "F" else
                loads_r_transport)
            transport = _resolved_document(
                resolved, row["transport"], loader,
                "C6 " + row["level"] + " transport")
            expected_transport = (
                C6._f_transport(logical["F"]) if row["level"] == "F" else
                C6._r_transport(logical["R"], logical["F"]))
            expected_reference, expected_raw = C6._transport_reference(
                row["level"], expected_transport)
            if (transport != expected_transport or
                    row["transport"] != expected_reference or
                    _resolved_raw(
                        resolved, row["transport"],
                        "C6 deterministic transport") != expected_raw):
                raise IndependentC6RecordRejected(
                    "C6 transport differs from its complete logical coordinates")
            transports[row["level"]] = transport

        receipt = body["embedded_receipt"]
        if (receipt["body"]["runtime_contract"] !=
                kernel_body["runtime_contract"] or
                receipt["body"]["implementation"] !=
                    kernel_body["implementation"]):
            raise IndependentC6RecordRejected(
                "C6 embedded receipt differs from its resolved kernel")

        parent_reference = body["fusion_independent_receipt"]
        if parent_reference is not None:
            parent = _resolved_document(
                resolved, parent_reference, loads_wrapper,
                "C6 fusion receipt wrapper")
            _assert_outer_identity(
                parent_reference, parent, "c6_receipt_id",
                "C6 fusion receipt wrapper")
            validate_resolved_wrapper(parent, resolved, active)
            if (parent["body"]["level"] != "F" or
                    parent["body"]["route"] != body["route"]):
                raise IndependentC6RecordRejected(
                    "R C6 wrapper changed its F evidence parent")
            parent_body = parent["body"]
            parent_adapter_levels, parent_logical_levels, \
                parent_transport_levels = _levels_for_kernel(
                    body["route"], "F")
            expected_parent_rows = {
                "adapter_records": [
                    row for row in body["adapter_records"]
                    if row["level"] in parent_adapter_levels],
                "primary_evidence": [
                    row for row in body["primary_evidence"]
                    if row["level"] in parent_adapter_levels],
                "logical_coordinates": [
                    row for row in body["logical_coordinates"]
                    if row["level"] in parent_logical_levels],
                "transports": [
                    row for row in body["transports"]
                    if row["level"] in parent_transport_levels],
            }
            if (any(parent_body[field] != expected
                    for field, expected in expected_parent_rows.items()) or
                    parent_body["runtime_contract"] !=
                        body["runtime_contract"] or
                    parent_body["implementation"] != body["implementation"] or
                    parent_body["closure_runtime_contract"] !=
                        body["closure_runtime_contract"] or
                    parent_body["component_closure"] !=
                        body["component_closure"]):
                raise IndependentC6RecordRejected(
                    "R C6 wrapper and F parent have discontinuous evidence")
        return document
    finally:
        active.remove(wrapper_id)


def _profile(schema, rules, validator, extractor, identity_profile):
    return CLOSURE.ArtifactProfile(
        artifact_schema=schema,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=identity_profile,
        dependency_extraction_profile=(
            "fixed-independent-c6-occurrences@v1"),
        dependency_rules=rules,
        validator=validator,
        dependency_extractor=extractor)


def artifact_profiles():
    """Return the ten explicit C6 closure profiles."""
    common_kernel_rules = (
        ("adapter_record", (ADAPTER.DOCUMENT_SCHEMA,)),
        ("c6_implementation", (C6.IMPLEMENTATION_SCHEMA,)),
        ("c6_runtime", (RUNTIME.SCHEMA,)),
        ("logical_coordinate", (
            C6.N_LOGICAL_SCHEMA, C6.F_LOGICAL_SCHEMA,
            C6.R_LOGICAL_SCHEMA)),
        ("matrix_transport", (
            C6.F_TRANSPORT_SCHEMA, C6.R_TRANSPORT_SCHEMA)),
        ("primary_implementation", _PRIMARY_IMPLEMENTATION_SCHEMAS),
        ("primary_receipt", (CONTRACT.RECEIPT_SCHEMA,)),
        ("primary_source_presentation", _PRIMARY_PRESENTATION_SCHEMAS),
    )
    return (
        _profile(
            RUNTIME.SCHEMA, (), loads_runtime, _no_dependencies,
            "exact-runtime-attestation-content-address@v2"),
        _profile(
            C6.IMPLEMENTATION_SCHEMA,
            (("c6_component", _SOURCE_PROFILES),),
            loads_implementation, implementation_occurrences,
            "independent-c6-mathematical-implementation-content-address@v1"),
        _profile(
            C6.KERNEL_SCHEMA, common_kernel_rules,
            loads_kernel, kernel_occurrences,
            "independent-c6-kernel-content-address@v1"),
        _profile(
            C6.N_LOGICAL_SCHEMA, (), loads_n_logical, _no_dependencies,
            "complete-n-logical-coordinate-identity@v2"),
        _profile(
            C6.F_LOGICAL_SCHEMA, (), loads_f_logical, _no_dependencies,
            "complete-f-logical-coordinate-identity@v1"),
        _profile(
            C6.R_LOGICAL_SCHEMA, (), loads_r_logical, _no_dependencies,
            "complete-r-logical-coordinate-identity@v1"),
        _profile(
            C6.F_TRANSPORT_SCHEMA, (), loads_f_transport, _no_dependencies,
            "independent-c6-complete-nf-matrix-transport-bytes@v1"),
        _profile(
            C6.R_TRANSPORT_SCHEMA, (), loads_r_transport, _no_dependencies,
            "independent-c6-complete-nfr-matrix-transport-bytes@v1"),
        _profile(
            PROFILE_RUNTIME_SCHEMA, (
                ("base_successor_runtime", (COMPACT.RUNTIME_SCHEMA,)),
                ("c6_profile_component", _SOURCE_PROFILES),
                ("effective_component_registry", (
                    "json-document-source@v1",)),
            ), loads_profile_runtime, profile_runtime_occurrences,
            "independent-c6-profile-runtime-content-address@v1"),
        _profile(
            WRAPPER_SCHEMA,
            (*common_kernel_rules,
             ("c6_component", _SOURCE_PROFILES),
             ("c6_kernel", (C6.KERNEL_SCHEMA,)),
             ("c6_profile_runtime", (PROFILE_RUNTIME_SCHEMA,)),
             ("fusion_c6_wrapper", (WRAPPER_SCHEMA,))),
            loads_wrapper, wrapper_occurrences,
            "independent-c6-receipt-wrapper-content-address@v1"),
    )
