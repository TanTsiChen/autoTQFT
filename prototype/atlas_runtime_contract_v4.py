"""Source-bound RuntimeContract for independent C6 closure validation."""

import hashlib
import os
from functools import lru_cache

import atlas_runtime_contract_v3 as BASE
import atlas_validator_component_effective_v17 as COMPONENTS
import atlas_validator_component_registry_v17 as C6_COMPONENT
import canonical_identity as CI
import exact_runtime_attestation_v2 as EXECUTION_RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c6_records as RECORDS
import solver_verifier_cr1_successor_compact_c6 as COMPACT_C6


SCHEMA = RECORDS.PROFILE_RUNTIME_SCHEMA
CONTRACT_VERSION = (
    "autotqft-atlas-runtime@cr1-independent-c6-candidate-1")
AUTHORITY = RECORDS.PROFILE_RUNTIME_AUTHORITY
REGISTRY_SEMANTIC_SHA256 = (
    "467dfc1b5ccbb1d0cf20c1740f50f57b1c2d776779b68f1f4549f378468196a4")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v4_candidate.json")

_SELECTION_FILES = (
    "prototype/atlas_runtime_contract_v3_candidate.json",
    "prototype/atlas_validator_component_registry_v17.py",
    "prototype/atlas_validator_component_registry_v17_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v17_candidate.schema.json",
    "prototype/atlas_validator_component_effective_v17.py",
    "prototype/atlas_validator_component_effective_v17_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_effective_v17_candidate.schema.json",
    "prototype/solver_verifier_cr1_successor_compact_c6.py",
    "prototype/solver_verifier_cr1_independent_c6_records.py",
    "prototype/schemas/"
    "scientific_cr1_independent_c6_records_v1_candidate.schema.json",
    "prototype/exact_runtime_attestation_v2.py",
    "prototype/schemas/exact_runtime_attestation_v2.schema.json",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_path(relative):
    return os.path.join(REPO, *relative.split("/"))


def _source_reference(relative, raw):
    return BASE._source_reference(relative, raw)


@lru_cache(maxsize=1)
def _validated_sources():
    base_document, base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    base_assignments = BASE.artifact_assignments(base_document)
    effective, effective_raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    native, _native_raw = C6_COMPONENT.load_registry(
        expected_semantic_sha256=C6_COMPONENT.REGISTRY_SEMANTIC_SHA256)

    compiler = COMPONENTS.resolve_component(
        C6_COMPONENT.ROLE, scope=C6_COMPONENT.SCOPE,
        registry=effective)
    if compiler is not (
            COMPACT_C6.compile_successor_c6_profile_registry_candidate):
        raise ValueError(
            "C6 RuntimeContract resolved a different profile compiler")
    profile_registry = compiler()
    if profile_registry.document["registry_id"] != (
            COMPACT_C6.COMBINED_PROFILE_REGISTRY_ID):
        raise ValueError("C6 RuntimeContract profile registry changed")

    binding = COMPONENTS.component_binding(
        C6_COMPONENT.ROLE, scope=C6_COMPONENT.SCOPE,
        registry=effective)
    COMPONENTS.validate_component_binding(
        binding, C6_COMPONENT.ROLE, scope=C6_COMPONENT.SCOPE,
        registry=effective)
    _scope, implementation = COMPONENTS._scoped_row(
        effective, C6_COMPONENT.ROLE, C6_COMPONENT.SCOPE)
    if (binding["payload"]["source_registry"] !=
            implementation["source_registry"] or
            binding["payload"]["component"] !=
                implementation["component"] or
            implementation["source_registry"] != {
                "schema": native["schema"],
                "registry_version": native["registry_version"],
                "semantic_sha256": C6_COMPONENT.REGISTRY_SEMANTIC_SHA256,
            }):
        raise ValueError(
            "C6 effective and native component bindings differ")

    base_source_names = set(BASE._validated_sources()[8])
    component_paths = set(implementation["component"]["dependency_paths"])
    source_names = tuple(sorted(
        base_source_names | component_paths | set(_SELECTION_FILES)))
    raw_by_name = {
        relative: open(_repo_path(relative), "rb").read()
        for relative in source_names}
    if raw_by_name[
            "prototype/atlas_validator_component_effective_v17_"
            "candidate.json"] != effective_raw:
        raise ValueError("effective v17 bytes changed during runtime load")
    if raw_by_name[
            "prototype/atlas_runtime_contract_v3_candidate.json"] != base_raw:
        raise ValueError("base Runtime-v3 bytes changed during runtime load")
    return (
        _copy_exact(base_document), base_raw, tuple(base_assignments),
        _copy_exact(effective), effective_raw, _copy_exact(binding),
        source_names, raw_by_name,
    )


def expected_document():
    (
        base_document, _base_raw, _base_assignments,
        _effective, _effective_raw, binding, source_names, raw_by_name,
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
        "base_successor_runtime_contract": BASE.runtime_reference(
            base_document),
        "effective_component_registry": references[
            "prototype/atlas_validator_component_effective_v17_"
            "candidate.json"],
        "profile_registry": {
            "schema": "closed-artifact-profile-registry@v1-candidate",
            "registry_id": COMPACT_C6.COMBINED_PROFILE_REGISTRY_ID,
        },
        "profile_component_binding": binding,
        "components": components,
        "execution_runtime_schema": EXECUTION_RUNTIME.SCHEMA,
        "exact_source_bytes_required": True,
        "caller_selected_callbacks": False,
        "category_algebra_recomputed": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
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
        "runtime_id": RECORDS._content_id(
            RECORDS._PROFILE_RUNTIME_PREFIX,
            RECORDS._PROFILE_RUNTIME_TAG, body),
        "body": body,
    }


def validate_registry(document, *, require_released=False):
    if require_released:
        raise ValueError("C6 RuntimeContract has no released authority")
    RECORDS.validate_profile_runtime(document)
    if document != expected_document():
        raise ValueError("C6 RuntimeContract differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("C6 RuntimeContract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError("C6 RuntimeContract differs from its binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))


def runtime_reference(document=None):
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    return RECORDS.profile_runtime_reference(document)


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "C6 RuntimeContract source address collided")
        return
    assignments[reference["artifact_id"]] = (_copy_exact(reference), raw)


def artifact_assignments(document=None):
    """Return Runtime-v4 and every fixed source byte it names."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    if document != expected_document():
        raise ValueError("C6 RuntimeContract assignment source changed")
    data = _validated_sources()
    assignments = {}
    for reference, raw in data[2]:
        _put(assignments, reference, raw)
    for relative in data[6]:
        raw = data[7][relative]
        _put(assignments, _source_reference(relative, raw), raw)
    runtime_raw = CI.canonical_bytes(document)
    _put(assignments, runtime_reference(document), runtime_raw)
    return tuple(assignments[key] for key in sorted(assignments))
