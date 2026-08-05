"""Compact receipt-backed successor profile-compiler component overlay."""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v14 as CR1_COMPONENT
import atlas_validator_component_registry_v15 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v16-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-16-compact-successor")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "071493de7e025645d7cc453d74908b77116c51cc2a570a523a58c8217f24b9b9")
COMPONENT_BODY_SCHEMA = "atlas-compact-successor-profile-component-body@v1"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-compact-successor-candidate-v16")
COMPONENT_NAMESPACE = "VC"

ROLE = CR1_COMPONENT.ROLE
SCOPE = "closed_artifact_scalar_a1_receipt_backed_successor"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v16_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v16_candidate.schema.json")

_COMPONENT_SPEC = MappingProxyType({
    "component_profile": (
        "exact-closed-artifact-receipt-backed-successor-profile-compiler@"
        "candidate-1"),
    "module": "solver_verifier_cr1_successor_compact",
    "callable": "compile_successor_profile_registry_candidate",
    "semantic_contract": (
        "immutable-cr1-30-profile-base-plus-fixed-seven-profile-receipt-"
        "adapter-semantic-subject-c7-support-claim-runtime-overlay-with-"
        "exact-byte-validation-and-occurrence-complete-dependency-"
        "extraction@v1"),
    "call_signature": (
        "no-input-to-immutable-process-local-37-profile-registry@v1"),
    "supported_scopes": (SCOPE,),
})

_AUXILIARY_MODULES = (
    "solver_verifier_cr1_successor_records",
)

_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "solver_verifier_cr1_successor_compact": (
        "prototype/schemas/"
        "cr1_successor_compact_artifacts_v1_candidate.schema.json",
    ),
    "solver_verifier_cr1_successor_claim_compat": (
        "prototype/schemas/atlas_successor_claim_v1_candidate.schema.json",
        "prototype/schemas/atlas_support_records_v1_candidate.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "human_immutable_rule_release_review",
    "independent_receipt_backed_c6_mathematical_executor",
    "native_compact_atlas_n_context_profiles",
    "released_receipt_backed_claim_assurance_and_admission",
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
    modules = ROOT._module_closure(repo, spec["module"])
    for root_module in _AUXILIARY_MODULES:
        auxiliary = ROOT._module_closure(repo, root_module)
        for module, relative in auxiliary.items():
            prior = modules.get(module)
            if prior is not None and prior != relative:
                raise ValueError(
                    "successor auxiliary module path is ambiguous")
            modules[module] = relative
    paths = {
        ROOT.REQUIREMENTS_PATH,
        *modules.values(),
        *BASE._context_dependency_paths(repo),
    }
    for module in modules:
        paths.update(ROOT._MODULE_DATA_DEPENDENCIES.get(module, ()))
        paths.update(CR1_COMPONENT._EXTRA_DATA_DEPENDENCIES.get(module, ()))
        paths.update(BASE._EXTRA_DATA_DEPENDENCIES.get(module, ()))
        paths.update(_EXTRA_DATA_DEPENDENCIES.get(module, ()))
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
            "fixed_receipt_backed_successor_profile_component_candidate_"
            "not_released"),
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
            "fixed-scalar-a1-receipt-backed-compact-profile-component-only-"
            "no-matrix-no-additional-family-no-admission"),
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
            "compact successor profile component has no released authority")
    if document != expected_document(repo=repo):
        raise ValueError(
            "compact successor profile component differs from fixed semantics")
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
            "compact successor component registry is not UTF-8") from exc
    validate_registry(document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (
            expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError(
            "compact successor component registry differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def resolve_component(
        role, *, scope, registry=None, repo=REPO,
        require_released=False):
    if require_released:
        raise ValueError(
            "compact successor profile component has no released authority")
    if role != ROLE or scope != SCOPE:
        raise ValueError(
            "compact successor profile component does not support this scope")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = registry["supplemental_components"][0]
    closure = ROOT._module_closure(repo, row["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError(
                "compact successor component loaded from another path")
        loaded_modules[module_name] = loaded
    entrypoint = row["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError(
            "registered compact successor entrypoint is unavailable")
    return function


def component_binding(role, *, scope, registry=None, repo=REPO):
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    if role != ROLE or scope != SCOPE:
        raise ValueError("compact successor component scope is unsupported")
    return CI.mint_identity(COMPONENT_DOMAIN, COMPONENT_NAMESPACE, {
        "schema": COMPONENT_BODY_SCHEMA,
        "source_registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": REGISTRY_SEMANTIC_SHA256,
        },
        "role": role,
        "scope": scope,
        "component": _copy_exact(registry["supplemental_components"][0]),
        "released_authority": False,
        "product_authority": False,
    })


def validate_component_binding(
        identity, role, *, scope, registry=None, repo=REPO):
    CI.validate_identity(
        identity, expected_domain=COMPONENT_DOMAIN,
        expected_namespace=COMPONENT_NAMESPACE)
    expected = component_binding(
        role, scope=scope, registry=registry, repo=repo)
    if (
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise ValueError(
            "compact successor component binding does not replay exactly")
    return identity
