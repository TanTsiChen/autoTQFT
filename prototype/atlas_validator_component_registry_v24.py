"""Source-bound overlay for the scalar/A1 ADR-0042 release basis."""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v23 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v24-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-24-category-release")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "597f0c0a2ca1b1425c7d7370504b5d02e951f34c854b3fc162017e2ba94c00aa")
COMPONENT_BODY_SCHEMA = "atlas-category-release-profile-component-body@v1"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-category-release-candidate-v24")
COMPONENT_NAMESPACE = "VC"

ROLE = BASE.ROLE
SCOPE = "closed_artifact_scalar_a1_category_release_basis"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v24_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v24_candidate.schema.json")

_COMPONENT_SPEC = MappingProxyType({
    "component_profile": (
        "exact-closed-artifact-scalar-a1-category-release-profile-compiler@"
        "candidate-1"),
    "module": "solver_verifier_category_v2_release_profile_registry",
    "callable": "compile_category_v2_release_profile_registry_candidate",
    "semantic_contract": (
        "immutable-70-profile-independent-c7-base-plus-exact-candidate-"
        "closure-spec-v3-runtime-attestation-route-role-assurance-"
        "presentation-membership-mathematical-identity-pair-selected-scope-"
        "and-partition-profiles-for-multiplicity-free-scalar-a1-only-without-"
        "release-current-scope-census-writer-product-or-matrix-authority@v1"),
    "call_signature": (
        "no-input-to-immutable-process-local-80-profile-registry@v1"),
    "supported_scopes": (SCOPE,),
})

_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "solver_verifier_category_v2_release_candidate": (
        "prototype/schemas/"
        "scientific_category_v2_release_candidate.schema.json",
    ),
    "solver_verifier_category_v2_release_profile_registry": (
        "prototype/solver_verifier_category_v2_release_scalar_a1_adapter.py",
        "prototype/identity_domain_registry_artifact_v17_candidate.json",
        "prototype/schemas/"
        "identity_domain_registry_artifact_v17_candidate.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "fresh_process_scalar_a1_release_assurance",
    "immutable_scalar_a1_release_identity_and_profile_activation",
    "assurance_qualified_pair_and_partition_qualification",
    "identical_presentation_multiple_origin_qualification",
    "current_byte_scalar_a1_release_vertical_qualification",
)

_DEFERRED_REQUIREMENTS = (
    "current_scope_closure_and_guarded_writer_integration",
    "general_matrix_category_identity_and_pair_authority",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_path(repo, relative):
    return ROOT._repo_path(repo, relative)


def _load_schema(repo=REPO):
    with open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH),
            encoding="utf-8") as handle:
        return json.load(handle)


def _base_registry(repo=REPO):
    document, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE_SEMANTIC_SHA256, repo=repo)
    return document


def _registry_chain():
    chain = []
    current = BASE
    while True:
        chain.append(current)
        if not hasattr(current, "BASE"):
            return tuple(chain)
        current = current.BASE


def _source_scanner():
    for module in _registry_chain():
        if hasattr(module, "_registered_module_closure"):
            return module
    raise ValueError("component registry chain has no source scanner")


def _component_paths(repo, spec):
    inherited_paths = set(BASE._component_paths(repo, BASE._COMPONENT_SPEC))
    scanner = _source_scanner()
    modules = scanner._registered_module_closure(
        repo, spec["module"], inherited_paths)
    paths = {
        ROOT.REQUIREMENTS_PATH,
        *modules.values(),
        *inherited_paths,
        *scanner._REGISTERED_DYNAMIC_DATA,
    }
    mappings = [
        module._EXTRA_DATA_DEPENDENCIES
        for module in _registry_chain()
        if hasattr(module, "_EXTRA_DATA_DEPENDENCIES")
    ] + [_EXTRA_DATA_DEPENDENCIES]
    for module_name in modules:
        paths.update(ROOT._MODULE_DATA_DEPENDENCIES.get(module_name, ()))
        for mapping in mappings:
            paths.update(mapping.get(module_name, ()))
    for relative in paths:
        _repo_path(repo, relative)
    return tuple(sorted(paths))


def _dependency_rows(repo, paths):
    return [
        {
            "path": relative,
            "sha256": _sha256(open(
                _repo_path(repo, relative), "rb").read()),
        }
        for relative in sorted(paths)
    ]


def _dependency_digest(rows):
    return _sha256(CI.canonical_bytes(rows))


def _component_row(repo=REPO):
    paths = _component_paths(repo, _COMPONENT_SPEC)
    return {
        "role": ROLE,
        "component_profile": _COMPONENT_SPEC["component_profile"],
        "entrypoint": {
            "module": _COMPONENT_SPEC["module"],
            "callable": _COMPONENT_SPEC["callable"],
        },
        "semantic_contract": _COMPONENT_SPEC["semantic_contract"],
        "call_signature": _COMPONENT_SPEC["call_signature"],
        "supported_scopes": list(_COMPONENT_SPEC["supported_scopes"]),
        "unsupported_scope_semantics": "fail_closed",
        "dependency_paths": list(paths),
        "dependency_sha256": _dependency_digest(
            _dependency_rows(repo, paths)),
        "implementation_status": (
            "scalar_a1_category_release_profile_candidate_not_released"),
    }


def expected_document(*, repo=REPO):
    base = _base_registry(repo)
    component = _component_row(repo)
    paths = set(component["dependency_paths"])
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "suite": SUITE,
        "product_authority": False,
        "scope_completion": (
            "scalar-a1-category-release-basis-candidate-only-no-immutable-"
            "release-current-scope-matrix-writer-or-product-authority"),
        "base_registry": {
            "schema": base["schema"],
            "registry_version": base["registry_version"],
            "semantic_sha256": BASE_SEMANTIC_SHA256,
        },
        "required_roles": list(ROOT.required_roles()),
        "partially_implemented_roles": [ROLE],
        "supplemental_components": [component],
        "open_roles": list(base["open_roles"]),
        "dependency_blobs": _dependency_rows(repo, paths),
        "registry_schema": {
            "path": SCHEMA_RELATIVE_PATH,
            "sha256": _sha256(open(
                _repo_path(repo, SCHEMA_RELATIVE_PATH), "rb").read()),
        },
        "release_blockers": list(_RELEASE_BLOCKERS),
        "deferred_requirements": list(_DEFERRED_REQUIREMENTS),
    }


def validate_registry(document, *, repo=REPO, require_released=False):
    schema = _load_schema(repo)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "scalar/A1 category release component has no released authority")
    if document != expected_document(repo=repo):
        raise ValueError(
            "scalar/A1 category release component changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        repo=REPO, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError(
            "scalar/A1 category release component is not UTF-8") from exc
    validate_registry(document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "scalar/A1 category release component differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def resolve_component(
        role, *, scope, registry=None, repo=REPO,
        require_released=False):
    if require_released:
        raise ValueError(
            "scalar/A1 category release component has no released authority")
    if role != ROLE or scope != SCOPE:
        raise ValueError(
            "scalar/A1 category release component does not support this scope")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = registry["supplemental_components"][0]
    inherited_paths = set(BASE._component_paths(repo, BASE._COMPONENT_SPEC))
    closure = _source_scanner()._registered_module_closure(
        repo, row["entrypoint"]["module"], inherited_paths)
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError(
                "scalar/A1 category release component loaded elsewhere")
        loaded_modules[module_name] = loaded
    entrypoint = row["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError(
            "registered scalar/A1 category release entrypoint is unavailable")
    return function
