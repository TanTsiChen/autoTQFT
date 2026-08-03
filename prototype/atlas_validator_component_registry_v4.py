"""Content-bound scalar-F subject component overlay for ADR 0034.

The F local-validity overlay remains immutable.  This successor binds one
additional scope-limited role: after a complete multiplicity-free F
presentation has passed both exact validity replays, it computes the existing
``spine-canonical-key@v3`` subject under ``Aut(N) ⋉ Gauge``.  The component
has no matrix, release, admission, writer, migration, or product authority.
"""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry_v3 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v4-candidate"
COMPONENT_BODY_SCHEMA = "atlas-f-scalar-subject-component-body@v1"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-4-scalar-f-subject")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "e2acec2fa15ad493e7a0e7cc30c9d1c7dc58027034740ec21be7435277f62a06")
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-f-scalar-subject-candidate-v4")
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v4_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v4_candidate.schema.json")

_SUPPLEMENTAL_SPECS = MappingProxyType({
    "subject_and_parent_validator": MappingProxyType({
        "component_profile":
            "exact-scalar-f-semantic-subject-validator@candidate-1",
        "module": "atlas_f_scalar_subject",
        "callable": "semantic_subject_from_proposition",
        "semantic_contract": (
            "proved-valid-complete-scalar-f-to-aut-n-gauge-"
            "canonical-subject@v1"),
        "call_signature": (
            "proved-scalar-f-validity-identity-to-"
            "categorical-spine-subject@v1"),
        "supported_scopes": (
            "f_coordinates_scalar", "fusion_category_scalar"),
    }),
})

# Python imports are discovered recursively.  Non-Python inputs and Julia's
# explicit include closure are listed here so a component identity cannot
# survive a change to any executed scientific implementation byte.
_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "atlas_f_scalar_subject": (
        "prototype/identity_domain_registry_proposal.json",
        "prototype/jl/Manifest.toml",
        "prototype/jl/Project.toml",
        "prototype/jl/atlas_f_scalar_subject_driver.jl",
        "prototype/jl/src/CanonicalGaugeLattice.jl",
        "prototype/jl/src/CanonicalIdentity.jl",
        "prototype/jl/src/ChildCharts.jl",
        "prototype/jl/src/Exact.jl",
        "prototype/jl/src/GaugeClasses.jl",
        "prototype/jl/src/IdentityDomainRegistry.jl",
        "prototype/jl/src/MSolveEngine.jl",
        "prototype/jl/src/Presolve.jl",
        "prototype/jl/src/Solve.jl",
        "prototype/jl/src/SparsePoly.jl",
        "prototype/jl/src/Spine.jl",
        "prototype/jl/src/Toric.jl",
        "prototype/jl/src/Verify.jl",
        "prototype/jl/src/Witness.jl",
    ),
    "atlas_subject_artifact_registry_v4": (
        "prototype/atlas_subject_artifact_registry_v4_candidate.json",
        "prototype/schemas/"
        "atlas_subject_artifact_registry_v4_candidate.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "artifact_locator_and_evidence_path_components",
    "fresh_process_component_execution",
    "general_matrix_equivalence_v2",
    "human_immutable_rule_release_review",
    "independent_scalar_f_identity_release_replay",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "r_and_refinement_component_scope",
    "released_runtime_environment_attestation",
    "successor_claim_runtime_adapter_contract",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_path(repo, relative):
    return BASE.BASE.BASE._repo_path(repo, relative)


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
    root = BASE.BASE.BASE
    modules = root._module_closure(repo, spec["module"])
    paths = {root.REQUIREMENTS_PATH}
    paths.update(modules.values())
    for module in modules:
        paths.update(root._MODULE_DATA_DEPENDENCIES.get(module, ()))
        paths.update(BASE.BASE._EXTRA_DATA_DEPENDENCIES.get(module, ()))
        paths.update(BASE._EXTRA_DATA_DEPENDENCIES.get(module, ()))
        paths.update(_EXTRA_DATA_DEPENDENCIES.get(module, ()))
    for path in paths:
        _repo_path(repo, path)
    return tuple(sorted(paths))


def _dependency_rows(repo, paths):
    return [
        {"path": path, "sha256": _sha256(open(
            _repo_path(repo, path), "rb").read())}
        for path in sorted(paths)
    ]


def _dependency_digest(rows):
    return _sha256(CI.canonical_bytes(rows))


def _component_row(repo, role, spec):
    paths = _component_paths(repo, spec)
    return {
        "role": role,
        "component_profile": spec["component_profile"],
        "entrypoint": {
            "module": spec["module"],
            "callable": spec["callable"],
        },
        "semantic_contract": spec["semantic_contract"],
        "call_signature": spec["call_signature"],
        "supported_scopes": list(spec["supported_scopes"]),
        "unsupported_scope_semantics": "fail_closed",
        "dependency_paths": list(paths),
        "dependency_sha256": _dependency_digest(
            _dependency_rows(repo, paths)),
        "implementation_status":
            "scalar_f_subject_candidate_not_released",
    }


def expected_document(*, repo=REPO):
    root = BASE.BASE.BASE
    required_roles = root.required_roles()
    base_roles = set(root.implemented_roles())
    supplemental_roles = set(_SUPPLEMENTAL_SPECS)
    open_roles = tuple(role for role in required_roles if role not in base_roles)
    if not supplemental_roles < set(open_roles):
        raise ValueError(
            "scalar F subject component does not refine an open base role")
    components = [
        _component_row(repo, role, spec)
        for role, spec in sorted(_SUPPLEMENTAL_SPECS.items())
    ]
    paths = {
        path for row in components for path in row["dependency_paths"]}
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
            "n-and-f-local-validity-plus-scalar-f-subject-candidates-"
            "no-global-role-closed"),
        "base_registry": _base_binding(repo),
        "required_roles": list(required_roles),
        "partially_implemented_roles": sorted(supplemental_roles),
        "supplemental_components": components,
        "open_roles": list(open_roles),
        "dependency_blobs": _dependency_rows(repo, paths),
        "registry_schema": schema_binding,
        "release_blockers": list(_RELEASE_BLOCKERS),
    }


def validate_registry(document, *, repo=REPO, require_released=False):
    schema = _load_schema(repo)
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError(
            "scalar F subject component overlay has no released authority")
    if document != expected_document(repo=repo):
        raise ValueError(
            "scalar F subject component differs from fixed implementations")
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
            "scalar F subject component registry is not UTF-8") from exc
    validate_registry(document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "scalar F subject component registry differs from its bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(registry, role, scope):
    rows = [
        row for row in registry["supplemental_components"]
        if row["role"] == role]
    if len(rows) != 1:
        raise ValueError("role has no scalar F subject component")
    row = rows[0]
    if scope not in row["supported_scopes"]:
        raise ValueError(
            "scalar F subject component does not support the requested scope")
    return row


def resolve_component(
        role, *, scope, registry=None, repo=REPO, require_released=False):
    if require_released:
        raise ValueError(
            "scalar F subject component overlay has no released authority")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = _scoped_row(registry, role, scope)
    closure = BASE.BASE.BASE._module_closure(
        repo, row["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError(
                "scalar F subject dependency loaded from another path")
        loaded_modules[module_name] = loaded
    module = loaded_modules[row["entrypoint"]["module"]]
    function = getattr(module, row["entrypoint"]["callable"], None)
    if (
            not callable(function) or
            function.__module__ != row["entrypoint"]["module"] or
            function.__name__ != row["entrypoint"]["callable"]):
        raise ValueError(
            "registered scalar F subject entrypoint is unavailable")
    return function


def component_binding(role, *, scope, registry=None, repo=REPO):
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = _scoped_row(registry, role, scope)
    return CI.mint_identity(COMPONENT_DOMAIN, COMPONENT_NAMESPACE, {
        "schema": COMPONENT_BODY_SCHEMA,
        "registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": _sha256(CI.canonical_bytes(registry)),
        },
        "component": _copy_exact(row),
        "resolved_scope": scope,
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
            "scalar F subject component binding differs from fixed bytes")
    return identity
