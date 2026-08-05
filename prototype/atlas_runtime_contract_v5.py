"""Source-bound RuntimeContract for the C6 assurance closure."""

import hashlib
import os
from functools import lru_cache

import atlas_runtime_contract_v4 as BASE
import atlas_validator_component_effective_v18 as COMPONENTS
import atlas_validator_component_registry_v18 as ASSURANCE_COMPONENT
import canonical_identity as CI
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_c6_assurance as ASSURANCE


SCHEMA = ASSURANCE.RUNTIME_SCHEMA
CONTRACT_VERSION = (
    "autotqft-atlas-runtime@cr1-c6-assurance-candidate-1")
AUTHORITY = ASSURANCE.RUNTIME_AUTHORITY
REGISTRY_SEMANTIC_SHA256 = (
    "5994a26bd84eae64f20ef42dd2263eeb43c613ccd2a0df299159aa9fc539b64f")

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_runtime_contract_v5_candidate.json")

_SELECTION_FILES = (
    "prototype/atlas_runtime_contract_v4_candidate.json",
    "prototype/atlas_validator_component_registry_v18.py",
    "prototype/atlas_validator_component_registry_v18_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_registry_v18_candidate.schema.json",
    "prototype/atlas_validator_component_effective_v18.py",
    "prototype/atlas_validator_component_effective_v18_candidate.json",
    "prototype/schemas/"
    "atlas_validator_component_effective_v18_candidate.schema.json",
    "prototype/solver_verifier_cr1_c6_assurance.py",
    "prototype/schemas/"
    "scientific_cr1_c6_assurance_v1_candidate.schema.json",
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
    native, _native_raw = ASSURANCE_COMPONENT.load_registry(
        expected_semantic_sha256=
            ASSURANCE_COMPONENT.REGISTRY_SEMANTIC_SHA256)

    compiler = COMPONENTS.resolve_component(
        ASSURANCE_COMPONENT.ROLE, scope=ASSURANCE_COMPONENT.SCOPE,
        registry=effective)
    if compiler is not (
            ASSURANCE.compile_successor_c6_assurance_profile_registry_candidate):
        raise ValueError(
            "C6 assurance RuntimeContract resolved a different compiler")
    profile_registry = compiler()
    if profile_registry.document["registry_id"] != (
            ASSURANCE.COMBINED_PROFILE_REGISTRY_ID):
        raise ValueError("C6 assurance RuntimeContract registry changed")

    binding = COMPONENTS.component_binding(
        ASSURANCE_COMPONENT.ROLE, scope=ASSURANCE_COMPONENT.SCOPE,
        registry=effective)
    COMPONENTS.validate_component_binding(
        binding, ASSURANCE_COMPONENT.ROLE,
        scope=ASSURANCE_COMPONENT.SCOPE, registry=effective)
    _scope, implementation = COMPONENTS._scoped_row(
        effective, ASSURANCE_COMPONENT.ROLE, ASSURANCE_COMPONENT.SCOPE)
    if (
            binding["payload"]["source_registry"] !=
                implementation["source_registry"] or
            binding["payload"]["component"] !=
                implementation["component"] or
            implementation["source_registry"] != {
                "schema": native["schema"],
                "registry_version": native["registry_version"],
                "semantic_sha256":
                    ASSURANCE_COMPONENT.REGISTRY_SEMANTIC_SHA256,
            }):
        raise ValueError(
            "C6 assurance effective and native bindings differ")

    base_source_names = set(BASE._validated_sources()[6])
    component_paths = set(implementation["component"]["dependency_paths"])
    source_names = tuple(sorted(
        base_source_names | component_paths | set(_SELECTION_FILES)))
    raw_by_name = {
        relative: open(_repo_path(relative), "rb").read()
        for relative in source_names}
    if raw_by_name[
            "prototype/atlas_validator_component_effective_v18_"
            "candidate.json"] != effective_raw:
        raise ValueError("effective v18 bytes changed during runtime load")
    if raw_by_name[
            "prototype/atlas_runtime_contract_v4_candidate.json"] != base_raw:
        raise ValueError("base Runtime-v4 bytes changed during runtime load")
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
        "base_c6_profile_runtime_contract": BASE.runtime_reference(
            base_document),
        "effective_component_registry": references[
            "prototype/atlas_validator_component_effective_v18_"
            "candidate.json"],
        "profile_registry": {
            "schema": "closed-artifact-profile-registry@v1-candidate",
            "registry_id": ASSURANCE.COMBINED_PROFILE_REGISTRY_ID,
        },
        "profile_component_binding": binding,
        "components": components,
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
        "runtime_id": ASSURANCE._content_id(
            ASSURANCE._RUNTIME_PREFIX,
            ASSURANCE._RUNTIME_TAG, body),
        "body": body,
    }


def validate_registry(document, *, require_released=False):
    if require_released:
        raise ValueError("C6 assurance RuntimeContract has no release authority")
    ASSURANCE.validate_runtime(document)
    if document != expected_document():
        raise ValueError(
            "C6 assurance RuntimeContract differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "C6 assurance RuntimeContract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "C6 assurance RuntimeContract differs from its binding")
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
    return ASSURANCE.runtime_reference(document)


def open_assurance_runtime():
    """Open the process-local capability required by assurance construction."""
    document, _raw = load_registry(
        expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    return ASSURANCE._open_fixed_runtime(
        document,
        _factory_token=ASSURANCE._FIXED_RUNTIME_FACTORY_TOKEN)


def _put(assignments, reference, raw):
    prior = assignments.get(reference["artifact_id"])
    if prior is not None:
        if prior != (reference, raw):
            raise CI.IdentityCollisionError(
                "C6 assurance RuntimeContract source address collided")
        return
    assignments[reference["artifact_id"]] = (_copy_exact(reference), raw)


def artifact_assignments(document=None):
    """Return Runtime-v5 and every fixed source byte it names."""
    if document is None:
        document, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(document)
    if document != expected_document():
        raise ValueError("C6 assurance Runtime assignment source changed")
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
