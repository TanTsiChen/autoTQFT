"""CR-1 scalar/A1 profile-registry component overlay.

This successor leaves every predecessor byte unchanged and adds one narrowly
scoped component: the fixed scalar-category/A1 closed-artifact profile
compiler.  The compiler selects validators and dependency extractors; callers
cannot provide either.  It remains proposal-only and grants no scientific
verdict, admission, writer, release, or product authority.
"""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v13 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v14-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-14-cr1-scalar-a1")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "763173467a146c03a9c970330bfe56ad3f2bbd888a0928ae8d135244b10f4354")
COMPONENT_BODY_SCHEMA = "atlas-cr1-profile-component-body@v1"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-cr1-scalar-a1-candidate-v14")
COMPONENT_NAMESPACE = "VC"

ROLE = "atlas_profile_registry_validator"
SCOPE = "closed_artifact_scalar_a1"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v14_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v14_candidate.schema.json")

_COMPONENT_SPEC = MappingProxyType({
    "component_profile": (
        "exact-closed-artifact-scalar-a1-profile-compiler@candidate-1"),
    "module": "solver_verifier_cr1_adapter",
    "callable": "compile_scalar_a1_profile_registry_candidate",
    "semantic_contract": (
        "fixed-30-schema-scalar-category-a1-and-complete-envelope-"
        "differential-profile-role-target-universe-with-exact-byte-validation-"
        "and-dependency-extraction@v1"),
    "call_signature": (
        "no-input-to-immutable-process-local-profile-registry@v1"),
    "supported_scopes": (SCOPE,),
})

# Non-Python inputs read by, or semantically fixed by, the registered callback
# closure.  Python imports are discovered recursively by the root registry.
# The set is deliberately independent of one transaction's artifacts.
_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "complete_envelope_cr1_bridge": (
        "prototype/schemas/"
        "complete_envelope_cr1_bridge_v1_candidate.schema.json",
    ),
    "closed_artifact_closure": (
        "prototype/schemas/"
        "closed_artifact_closure_manifest_v1_candidate.schema.json",
        "prototype/schemas/"
        "closed_artifact_profile_registry_v1_candidate.schema.json",
    ),
    "db_schema": (
        "prototype/schemas/spec_v3.schema.json",
    ),
    "exact_runtime_attestation": (
        "prototype/schemas/exact_runtime_attestation_v1.schema.json",
        "prototype/jl/Project.toml",
        "prototype/jl/Manifest.toml",
    ),
    "solver_verifier_contract": (
        "prototype/schemas/"
        "scientific_solver_request_v1_candidate.schema.json",
        "prototype/schemas/"
        "scientific_solver_proposal_bundle_v1_candidate.schema.json",
        "prototype/schemas/"
        "scientific_verification_receipt_v1_candidate.schema.json",
    ),
    "solver_verifier_object_executor": (
        "prototype/theory_boundary_registry.json",
        "prototype/jl/scientific_closed_object_driver.jl",
        "prototype/jl/exact_runtime_probe.jl",
        "prototype/jl/src/Exact.jl",
        "prototype/jl/src/Verify.jl",
    ),
    "solver_verifier_braided_child_executor": (
        "prototype/theory_boundary_registry.json",
        "prototype/jl/scientific_braided_child_driver.jl",
        "prototype/jl/exact_runtime_probe.jl",
        "prototype/jl/src/Exact.jl",
        "prototype/jl/src/Verify.jl",
    ),
    "solver_verifier_proposal_adapters": (
        "prototype/theory_boundary_registry.json",
    ),
})

_RELEASE_BLOCKERS = (
    "complete_envelope_a1_runtime_bound_differential",
    "human_immutable_rule_release_review",
    "independent_implementation_cr1_exact_byte_replay",
    "released_effective_component_contract",
    "released_runtime_environment_attestation",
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


def _base_binding(repo=REPO):
    document = _base_registry(repo)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _component_paths(repo, spec):
    modules = ROOT._module_closure(repo, spec["module"])
    paths = {ROOT.REQUIREMENTS_PATH, *modules.values()}
    for module in modules:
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
            "fixed_scalar_a1_cr1_profile_component_candidate_not_released"),
    }


def expected_document(*, repo=REPO):
    base = _base_registry(repo)
    component = _component_row(repo)
    paths = set(component["dependency_paths"])
    schema_binding = {
        "path": SCHEMA_RELATIVE_PATH,
        "sha256": _sha256(open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH), "rb").read()),
    }
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "suite": SUITE,
        "product_authority": False,
        "scope_completion": (
            "fixed-scalar-category-and-a1-closed-artifact-profile-"
            "component-only-no-matrix-no-additional-family"),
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
        "registry_schema": schema_binding,
        "release_blockers": list(_RELEASE_BLOCKERS),
    }


def validate_registry(document, *, repo=REPO, require_released=False):
    schema = _load_schema(repo)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("CR-1 profile component has no released authority")
    if document != expected_document(repo=repo):
        raise ValueError("CR-1 profile component differs from fixed semantics")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        repo=REPO, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("CR-1 component registry is not UTF-8") from exc
    validate_registry(
        document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("CR-1 component registry differs from its binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def resolve_component(
        role, *, scope, registry=None, repo=REPO, require_released=False):
    if require_released:
        raise ValueError("CR-1 profile component has no released authority")
    if role != ROLE or scope != SCOPE:
        raise ValueError("CR-1 profile component does not support this scope")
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
            raise ValueError("CR-1 component loaded from another path")
        loaded_modules[module_name] = loaded
    entrypoint = row["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError("registered CR-1 component entrypoint is unavailable")
    return function


def component_binding(role, *, scope, registry=None, repo=REPO):
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    if role != ROLE or scope != SCOPE:
        raise ValueError("CR-1 component binding scope is unsupported")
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
        raise ValueError("CR-1 component binding does not replay exactly")
    return identity
