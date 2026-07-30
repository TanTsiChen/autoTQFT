"""Content-bound scalar compatible-unitarity component overlay.

The balanced-child component overlay remains immutable.  This successor binds
canonical metric parsing, artifact validation, exact same-ribbon-child
compatible-unitarity proposition replay, and subject resolution for one
complete multiplicity-free scalar presentation.  It deliberately does not
register the claim runtime's differently shaped additional-artifact relation
validator.  It does not search over metrics, enumerate all children or metric
orbits, handle matrix equivalence, or grant release, admission, writer,
migration, or product authority.
"""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry_v10 as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v11-candidate"
COMPONENT_BODY_SCHEMA = (
    "atlas-compatible-unitary-scalar-component-body@v1")
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@candidate-11-compatible-unitary-"
    "scalar")
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "1254c7a02c9a4986d612a01fdb964a159e7f672c5b7e3ba9837af83cb6f104f5")
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-compatible-unitary-scalar-"
    "candidate-v11")
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v11_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/"
    "atlas_validator_component_registry_v11_candidate.schema.json")

_SUPPLEMENTAL_SPECS = MappingProxyType({
    "artifact_parser": MappingProxyType({
        "component_profile": (
            "exact-compatible-unitary-metric-blob-decoder@candidate-1"),
        "module": "atlas_compatible_unitary_primary_artifact",
        "callable": "decode_compatible_unitary_blob",
        "semantic_contract": (
            "canonical-dense-complete-scalar-gram-bytes-to-logical-metric-"
            "witness-no-unitarity-verdict@v1"),
        "call_signature": (
            "raw-bytes-to-compatible-unitary-metric-decoding-receipt@v1"),
        "supported_scopes": ("compatible_unitary_metric_scalar",),
    }),
    "primary_artifact_validator": MappingProxyType({
        "component_profile": (
            "exact-compatible-unitary-metric-artifact-validator@candidate-1"),
        "module": "atlas_compatible_unitary_primary_artifact",
        "callable": "validate_decoding",
        "semantic_contract": (
            "exact-physical-blob-and-complete-logical-metric-witness-"
            "reconstruction@v1"),
        "call_signature": (
            "raw-bytes-and-decoding-receipt-to-validated-compatible-unitary-"
            "metric-decoding@v1"),
        "supported_scopes": ("compatible_unitary_metric_scalar",),
    }),
    "proposition_validator": MappingProxyType({
        "component_profile": (
            "exact-compatible-unitary-ribbon-proposition-validator@"
            "candidate-1"),
        "module": "atlas_compatible_unitary_primary_artifact",
        "callable": "validate_validity_proposition",
        "semantic_contract": (
            "complete-parent-metric-isometry-and-same-ribbon-child-positive-"
            "dimension-theorem-replay-with-exact-negative-quantifiers@v1"),
        "call_signature": (
            "compatible-unitary-validity-identity-to-replayed-validity-"
            "identity@v1"),
        "supported_scopes": (
            "compatible_unitary_metric_scalar",
            "compatible_unitary_ribbon_category_scalar"),
    }),
    "subject_and_parent_validator": MappingProxyType({
        "component_profile": (
            "exact-compatible-unitary-ribbon-subject-validator@candidate-1"),
        "module": "atlas_compatible_unitary_primary_artifact",
        "callable": "semantic_subject_from_proposition",
        "semantic_contract": (
            "validated-compatible-unitary-proposition-to-same-existing-exact-"
            "ribbon-child-with-truth-retained-in-proposition@v1"),
        "call_signature": (
            "compatible-unitary-validity-identity-to-ribbon-child-subject@v1"),
        "supported_scopes": (
            "compatible_unitary_ribbon_category_scalar",),
    }),
})

# Python imports are discovered recursively.  These are the non-Python inputs
# newly reached by the compatible-unitarity artifact and its exact Julia
# kernel.
_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "atlas_compatible_unitary_primary_artifact": (
        "prototype/schemas/"
        "atlas_compatible_unitary_metric_blob_v1_candidate.schema.json",
        "prototype/jl/atlas_compatible_unitary_primary_artifact_driver.jl",
        "prototype/jl/src/Verify.jl",
        "prototype/jl/src/Exact.jl",
        "prototype/jl/Project.toml",
        "prototype/jl/Manifest.toml",
    ),
    "atlas_subject_artifact_registry_v11": (
        "prototype/atlas_subject_artifact_registry_v11_candidate.json",
        "prototype/schemas/"
        "atlas_subject_artifact_registry_v11_candidate.schema.json",
    ),
    "identity_domain_registry_artifact_v7": (
        "prototype/identity_domain_registry_artifact_v7_candidate.json",
        "prototype/schemas/"
        "identity_domain_registry_artifact_v7_candidate.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "additional_artifact_relation_validator",
    "artifact_locator_and_evidence_path_components",
    "complete_compatible_metric_existence_decision",
    "fresh_process_component_execution",
    "general_matrix_equivalence_v2",
    "global_braiding_enumeration_and_joint_quotient_completeness_lane",
    "global_refinement_child_and_metric_witness_census_completeness_lane",
    "human_immutable_rule_release_review",
    "independent_compatible_unitary_mathematical_replay",
    "item_accounted_legacy_balanced_artifact_disposition",
    "item_accounted_legacy_f_artifact_disposition",
    "item_accounted_legacy_n_artifact_disposition",
    "item_accounted_legacy_pivotal_artifact_disposition",
    "item_accounted_legacy_r_artifact_disposition",
    "released_compatible_unitary_theorem_certificate",
    "released_content_bound_compatible_unitary_component",
    "released_runtime_environment_attestation",
    "successor_claim_runtime_adapter_contract",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _root():
    return BASE._root()


def _repo_path(repo, relative):
    return BASE._repo_path(repo, relative)


def _load_schema(repo=REPO):
    with open(
            _repo_path(repo, SCHEMA_RELATIVE_PATH),
            encoding="utf-8") as handle:
        return json.load(handle)


def _base_registry(repo=REPO):
    raw = open(_repo_path(repo, os.path.relpath(
        BASE.DEFAULT_REGISTRY, BASE.REPO)), "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("balanced-subject component base is not UTF-8") from exc
    if (
            _sha256(CI.canonical_bytes(document)) != BASE_SEMANTIC_SHA256 or
            document.get("schema") != BASE.SCHEMA or
            document.get("registry_version") != BASE.REGISTRY_VERSION):
        raise ValueError(
            "balanced-subject component base differs from immutable binding")
    return document


def _base_binding(repo=REPO):
    document = _base_registry(repo)
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": BASE_SEMANTIC_SHA256,
    }


def _component_paths(repo, spec):
    paths = set(BASE._component_paths(repo, spec))
    modules = _root()._module_closure(repo, spec["module"])
    for module in modules:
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
        "implementation_status": (
            "compatible_unitary_scalar_component_candidate_not_released"),
    }


def expected_document(*, repo=REPO):
    root = _root()
    required_roles = root.required_roles()
    base_roles = set(root.implemented_roles())
    supplemental_roles = set(_SUPPLEMENTAL_SPECS)
    open_roles = tuple(role for role in required_roles if role not in base_roles)
    if not supplemental_roles < set(open_roles):
        raise ValueError(
            "compatible-unitarity components do not refine open base roles")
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
            "n-f-r-pivotal-and-balanced-local-validity-plus-single-scalar-"
            "f-r-pivotal-balanced-and-compatible-unitary-child-candidates-"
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
            "compatible-unitarity component overlay has no released authority")
    if document != expected_document(repo=repo):
        raise ValueError(
            "compatible-unitarity component overlay differs from fixed "
            "implementations")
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
            "compatible-unitarity component registry is not UTF-8") from exc
    validate_registry(document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError(
            "compatible-unitarity component registry differs from bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(registry, role, scope):
    rows = [
        row for row in registry["supplemental_components"]
        if row["role"] == role]
    if len(rows) != 1:
        raise ValueError(
            "role has no compatible-unitarity supplemental component")
    row = rows[0]
    if scope not in row["supported_scopes"]:
        raise ValueError(
            "compatible-unitarity component does not support the requested "
            "scope")
    return row


def resolve_component(
        role, *, scope, registry=None, repo=REPO, require_released=False):
    if require_released:
        raise ValueError(
            "compatible-unitarity component overlay has no released authority")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = _scoped_row(registry, role, scope)
    closure = _root()._module_closure(repo, row["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError(
                "compatible-unitarity dependency loaded from another "
                "path")
        loaded_modules[module_name] = loaded
    module = loaded_modules[row["entrypoint"]["module"]]
    function = getattr(module, row["entrypoint"]["callable"], None)
    if (
            not callable(function) or
            function.__module__ != row["entrypoint"]["module"] or
            function.__name__ != row["entrypoint"]["callable"]):
        raise ValueError(
            "registered compatible-unitarity entrypoint is unavailable")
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
            "semantic_sha256": REGISTRY_SEMANTIC_SHA256,
        },
        "role": role,
        "scope": scope,
        "component": _copy_exact(row),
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
            "compatible-unitarity component binding does not replay exactly")
    return identity
