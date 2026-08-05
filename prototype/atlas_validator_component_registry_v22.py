"""Source-bound overlay for independent C7 category-identity replay."""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v21 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v22-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-22-independent-c7")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "99455ce930cfcc85acf5280c7460899954102320ecc8bf4912c597295e12956c")
COMPONENT_BODY_SCHEMA = "atlas-independent-c7-profile-component-body@v1"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-independent-c7-candidate-v22")
COMPONENT_NAMESPACE = "VC"

ROLE = BASE.ROLE
SCOPE = "closed_artifact_scalar_a1_independent_c7_category_identity"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v22_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v22_candidate.schema.json")

_COMPONENT_SPEC = MappingProxyType({
    "component_profile": (
        "exact-closed-artifact-independent-c7-profile-compiler@candidate-1"),
    "module": "solver_verifier_cr1_independent_c7",
    "callable": "compile_independent_c7_profile_registry_candidate",
    "semantic_contract": (
        "immutable-66-profile-category-membership-base-plus-source-bound-"
        "complete-minimizer-fibre-distinct-lattice-and-exact-monomial-"
        "independent-sp2-replay-without-category-algebra-c8-current-view-"
        "uniqueness-release-or-writer-authority@v1"),
    "call_signature": (
        "no-input-to-immutable-process-local-70-profile-registry@v1"),
    "supported_scopes": (SCOPE,),
})

_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "solver_verifier_cr1_independent_c7": (
        "prototype/schemas/"
        "scientific_cr1_independent_c7_v1_candidate.schema.json",
        "prototype/jl/Project.toml",
        "prototype/jl/Manifest.toml",
        "prototype/jl/scientific_cr1_independent_c7_invariant_driver.jl",
        "prototype/jl/src/CanonicalIdentity.jl",
        "prototype/jl/src/Exact.jl",
    ),
    "exact_runtime_attestation_v3": (
        "prototype/schemas/exact_runtime_attestation_v3.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "released_equivalence_identity_component_and_environment_authority",
    "human_immutable_rule_release_review",
    "current_canon_and_guarded_writer_integration",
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


def _component_paths(repo, spec):
    inherited_paths = set(BASE._component_paths(repo, BASE._COMPONENT_SPEC))
    scanner = BASE.BASE.BASE.BASE.BASE
    modules = scanner._registered_module_closure(
        repo, spec["module"], inherited_paths)
    paths = {
        ROOT.REQUIREMENTS_PATH,
        *modules.values(),
        *inherited_paths,
        *scanner._REGISTERED_DYNAMIC_DATA,
    }
    extra_maps = (
        scanner._EXTRA_DATA_DEPENDENCIES,
        BASE.BASE.BASE.BASE._EXTRA_DATA_DEPENDENCIES,
        BASE.BASE.BASE._EXTRA_DATA_DEPENDENCIES,
        BASE.BASE._EXTRA_DATA_DEPENDENCIES,
        BASE._EXTRA_DATA_DEPENDENCIES,
        _EXTRA_DATA_DEPENDENCIES,
    )
    for module in modules:
        paths.update(ROOT._MODULE_DATA_DEPENDENCIES.get(module, ()))
        for mapping in extra_maps:
            paths.update(mapping.get(module, ()))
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
            "independent_c7_profile_component_candidate_not_released"),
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
            "scalar-a1-independent-c7-category-identity-replay-only-no-c8-"
            "current-view-uniqueness-or-release"),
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
    }


def validate_registry(document, *, repo=REPO, require_released=False):
    schema = _load_schema(repo)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "independent C7 profile component has no released authority")
    if document != expected_document(repo=repo):
        raise ValueError(
            "independent C7 profile component differs from fixed semantics")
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
            "independent C7 component registry is not UTF-8") from exc
    validate_registry(document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "independent C7 component registry differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def resolve_component(
        role, *, scope, registry=None, repo=REPO,
        require_released=False):
    if require_released:
        raise ValueError(
            "independent C7 profile component has no released authority")
    if role != ROLE or scope != SCOPE:
        raise ValueError(
            "independent C7 profile component does not support this scope")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = registry["supplemental_components"][0]
    inherited_paths = set(BASE._component_paths(repo, BASE._COMPONENT_SPEC))
    closure = BASE.BASE.BASE.BASE.BASE._registered_module_closure(
        repo, row["entrypoint"]["module"], inherited_paths)
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError(
                "independent C7 component loaded from another path")
        loaded_modules[module_name] = loaded
    entrypoint = row["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError(
            "registered independent C7 entrypoint is unavailable")
    return function
