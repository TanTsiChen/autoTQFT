"""Combined exact-byte RuntimeContract for the receipt-backed successor lane."""

import hashlib
import os
from functools import lru_cache

import atlas_fr_receipt_backed_subject as C7
import atlas_runtime_contract_v2 as BASE
import atlas_validator_component_effective_v16 as COMPONENTS
import atlas_validator_component_registry_v15 as C7_COMPONENT
import atlas_validator_component_registry_v16 as PROFILE_COMPONENT
import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_successor_compact as COMPACT


SCHEMA = COMPACT.RUNTIME_SCHEMA
CONTRACT_VERSION = (
    "autotqft-atlas-runtime@cr1-receipt-backed-compact-candidate-1")
AUTHORITY = "combined_exact_byte_runtime_no_verdict_no_writer"
REGISTRY_SEMANTIC_SHA256 = (
    "4b3bf04d2864995a1f92b5f87549d28734f675833fbe5cb26781403330334c75")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v3_candidate.json")

_SUCCESSOR_SELECTION_FILES = (
    "prototype/atlas_validator_component_effective_v16.py",
    "prototype/atlas_validator_component_effective_v16_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_effective_v16_candidate.schema.json",
    "prototype/atlas_validator_component_registry_v15.py",
    "prototype/atlas_validator_component_registry_v15_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v15_candidate.schema.json",
    "prototype/atlas_validator_component_registry_v16.py",
    "prototype/atlas_validator_component_registry_v16_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v16_candidate.schema.json",
    "prototype/schemas/"
    "cr1_successor_compact_artifacts_v1_candidate.schema.json",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_path(relative):
    return os.path.join(REPO, relative)


def _source_reference(relative, raw):
    return BASE._source_reference(relative, raw)


def _binding(component_registry, role, scope):
    binding = COMPONENTS.component_binding(
        role, scope=scope, registry=component_registry)
    COMPONENTS.validate_component_binding(
        binding, role, scope=scope, registry=component_registry)
    return binding


def _native_c7_binding(component_registry, scope):
    binding = C7_COMPONENT.component_binding(
        C7_COMPONENT.ROLE, scope=scope, registry=component_registry)
    C7_COMPONENT.validate_component_binding(
        binding, C7_COMPONENT.ROLE, scope=scope,
        registry=component_registry)
    return binding


@lru_cache(maxsize=1)
def _validated_sources():
    base_document, base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    base_assignments = BASE.artifact_assignments(base_document)
    effective, effective_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    c7_registry, _c7_raw = C7_COMPONENT.load_registry(
        expected_semantic_sha256=C7_COMPONENT.REGISTRY_SEMANTIC_SHA256)

    compiler = COMPONENTS.resolve_component(
        PROFILE_COMPONENT.ROLE, scope=PROFILE_COMPONENT.SCOPE,
        registry=effective)
    if compiler is not COMPACT.compile_successor_profile_registry_candidate:
        raise ValueError(
            "combined RuntimeContract resolved a different profile compiler")
    profile_registry = compiler()
    if profile_registry.document["registry_id"] != (
            COMPACT.COMBINED_PROFILE_REGISTRY_ID):
        raise ValueError("combined RuntimeContract profile registry changed")

    profile_binding = _binding(
        effective, PROFILE_COMPONENT.ROLE, PROFILE_COMPONENT.SCOPE)
    f_binding = _native_c7_binding(c7_registry, C7.F_SCOPE)
    r_binding = _native_c7_binding(c7_registry, C7.R_SCOPE)
    for scope, binding in (
            (C7.F_SCOPE, f_binding), (C7.R_SCOPE, r_binding)):
        _scope_row, implementation = COMPONENTS._scoped_row(
            effective, C7_COMPONENT.ROLE, scope)
        payload = binding["payload"]
        if (
                payload["source_registry"] !=
                    implementation["source_registry"] or
                payload["component"] != implementation["component"]):
            raise ValueError(
                "effective C7 selection differs from its native binding")

    component_paths = set(_SUCCESSOR_SELECTION_FILES)
    for role, scope in (
            (PROFILE_COMPONENT.ROLE, PROFILE_COMPONENT.SCOPE),
            (C7_COMPONENT.ROLE, C7.F_SCOPE),
            (C7_COMPONENT.ROLE, C7.R_SCOPE)):
        _scope, implementation = COMPONENTS._scoped_row(
            effective, role, scope)
        component_paths.update(
            implementation["component"]["dependency_paths"])

    base_source_names = set(BASE._validated_sources()[5])
    source_names = tuple(sorted(base_source_names | component_paths))
    raw_by_name = {
        relative: open(_repo_path(relative), "rb").read()
        for relative in source_names}
    if raw_by_name[
            "prototype/atlas_validator_component_effective_v16_"
            "candidate.json"] != effective_raw:
        raise ValueError("effective v16 bytes changed during runtime load")
    if raw_by_name[
            "prototype/atlas_runtime_contract_v1_candidate.json"] != (
                BASE._validated_sources()[1]):
        raise ValueError("base Atlas RuntimeContract bytes changed")

    return (
        _copy_exact(base_document), base_raw, tuple(base_assignments),
        _copy_exact(effective), effective_raw, _copy_exact(profile_binding),
        _copy_exact(f_binding), _copy_exact(r_binding), source_names,
        raw_by_name,
    )


def expected_document():
    (
        base_document, _base_raw, _base_assignments,
        _effective, _effective_raw, profile_binding,
        f_binding, r_binding, source_names, raw_by_name,
    ) = _validated_sources()
    components = [
        {
            "logical_name": relative,
            "artifact": _source_reference(relative, raw_by_name[relative]),
        }
        for relative in source_names]
    references = {
        row["logical_name"]: row["artifact"] for row in components}
    body = {
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "base_cr1_runtime_contract": BASE.runtime_reference(base_document),
        "base_atlas_runtime_contract": references[
            "prototype/atlas_runtime_contract_v1_candidate.json"],
        "effective_component_registry": references[
            "prototype/atlas_validator_component_effective_v16_"
            "candidate.json"],
        "profile_registry": {
            "schema": "closed-artifact-profile-registry@v1-candidate",
            "registry_id": COMPACT.COMBINED_PROFILE_REGISTRY_ID,
        },
        "profile_component_binding": profile_binding,
        "receipt_backed_c7_component_bindings": [
            {"level": "F", "component": f_binding},
            {"level": "R", "component": r_binding},
        ],
        "components": components,
        "compatibility_scopes": list(COMPACT.COMPATIBILITY_SCOPES),
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "matrix_or_additional_family_completion_claimed": False,
        "scientific_authority": False,
        "admission_authority": False,
        "current_view_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return {
        "schema": SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "runtime_id": COMPACT._document_id(
            COMPACT._RUNTIME_PREFIX, COMPACT._RUNTIME_TAG, body),
        "body": body,
    }


def validate_registry(document, *, require_released=False):
    if require_released:
        raise ValueError("combined RuntimeContract has no released authority")
    COMPACT.validate_runtime(document)
    if document != expected_document():
        raise ValueError("combined RuntimeContract differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("combined RuntimeContract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (
            expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError("combined RuntimeContract differs from its binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))


def open_resolved_validator():
    """Open one process-local validator under the fixed Runtime-v3 root."""
    document, _raw = load_registry(
        expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    import solver_verifier_cr1_successor_resolved as RESOLVED
    return RESOLVED.ValidatedRuntimeResolver(
        document,
        _validated_runtime_factory=RESOLVED._FIXED_RUNTIME_FACTORY_TOKEN)


def runtime_reference(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["runtime_id"], SCHEMA, raw)


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "combined RuntimeContract source address collided")
        return
    assignments[reference["artifact_id"]] = (
        _copy_exact(reference), raw)


def artifact_assignments(document=None):
    """Return the combined RuntimeContract and every selected exact byte."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    if document != expected_document():
        raise ValueError("combined RuntimeContract assignment source changed")
    data = _validated_sources()
    base_assignments = data[2]
    source_names = data[8]
    raw_by_name = data[9]
    assignments = {}
    for reference, raw in base_assignments:
        _put(assignments, reference, raw)
    for relative in source_names:
        raw = raw_by_name[relative]
        _put(assignments, _source_reference(relative, raw), raw)
    runtime_raw = CI.canonical_bytes(document)
    _put(assignments, CONTRACT.artifact_reference(
        document["runtime_id"], SCHEMA, runtime_raw), runtime_raw)
    return tuple(assignments[key] for key in sorted(assignments))
