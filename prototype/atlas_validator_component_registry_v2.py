"""Content-bound candidate component overlay for the ADR 0034 N slice.

The candidate-1 component registry remains immutable.  This overlay binds the
fixed N blob decoder, blob-to-logical validator, exact validity-proposition
replayer, and post-validity semantic-subject extractor.  Those callables are
explicitly N-scoped partial implementations: they fail closed for every
unsupported scope, and their four suite-level roles remain open until the
successor claim runtime and all released profile scopes are bound.  The
overlay has no released, admission, writer, migration, or product authority.
"""

import hashlib
import importlib
import json
import os
from types import MappingProxyType

import jsonschema

import atlas_validator_component_registry as BASE
import canonical_identity as CI


SCHEMA = "atlas-validator-component-successor-registry@v2-candidate"
COMPONENT_BODY_SCHEMA = "atlas-n-slice-validator-component-body@v1"
REGISTRY_VERSION = "autotqft-atlas-validator-components@candidate-2-n-slice"
AUTHORITY = "component_resolution_only_no_verdict_no_writer"
SUITE = BASE.SUITE
BASE_SEMANTIC_SHA256 = BASE.REGISTRY_SEMANTIC_SHA256
REGISTRY_SEMANTIC_SHA256 = (
    "130ee73a2cb332b956c723e99f1f5f2e7ce8e84e001a733d2119ca5154414719")
COMPONENT_DOMAIN = "autotqft.validator-component@atlas-n-slice-candidate-v2"
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_registry_v2_candidate.json")
SCHEMA_RELATIVE_PATH = (
    "prototype/schemas/atlas_validator_component_registry_v2_candidate.schema.json")

_SUPPLEMENTAL_SPECS = MappingProxyType({
    "artifact_parser": MappingProxyType({
        "component_profile": "exact-n-blob-decoder@candidate-1",
        "module": "atlas_n_primary_artifact",
        "callable": "decode_n_blob",
        "semantic_contract":
            "canonical-dense-or-sparse-bytes-to-complete-logical-n@v1",
        "call_signature": "raw-bytes-to-n-decoding-receipt@v1",
        "supported_scopes": ("n_coordinates",),
    }),
    "primary_artifact_validator": MappingProxyType({
        "component_profile": "exact-n-blob-logical-closure-validator@candidate-1",
        "module": "atlas_n_primary_artifact",
        "callable": "validate_decoding",
        "semantic_contract":
            "exact-blob-identity-and-complete-logical-n-reconstruction@v1",
        "call_signature":
            "raw-bytes-and-decoding-receipt-to-validated-decoding@v1",
        "supported_scopes": ("n_coordinates",),
    }),
    "proposition_validator": MappingProxyType({
        "component_profile": "exact-n-based-ring-proposition-validator@candidate-1",
        "module": "atlas_n_primary_artifact",
        "callable": "validate_validity_proposition",
        "semantic_contract":
            "ordinary-and-independent-exact-based-ring-replay@v1",
        "call_signature":
            "n-validity-identity-to-replayed-validity-identity@v1",
        "supported_scopes": ("based-ring-validity", "n_coordinates"),
    }),
    "subject_and_parent_validator": MappingProxyType({
        "component_profile": "exact-n-post-validity-subject-validator@candidate-1",
        "module": "atlas_n_primary_artifact",
        "callable": "semantic_subject_from_proposition",
        "semantic_contract":
            "based-ring-subject-only-after-proved-valid-n-proposition@v1",
        "call_signature":
            "proved-n-validity-identity-to-based-ring-subject@v1",
        "supported_scopes": ("based_ring", "n_coordinates"),
    }),
})

_EXTRA_DATA_DEPENDENCIES = MappingProxyType({
    "atlas_n_primary_artifact": (
        "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    ),
    "atlas_subject_artifact_registry_v2": (
        "prototype/atlas_subject_artifact_registry_v2_candidate.json",
        "prototype/schemas/atlas_subject_artifact_registry_v2_candidate.schema.json",
    ),
    "identity_domain_registry_artifact_v2": (
        "prototype/identity_domain_registry_artifact_v2_candidate.json",
        "prototype/schemas/identity_domain_registry_artifact_v2_candidate.schema.json",
    ),
})

_RELEASE_BLOCKERS = (
    "artifact_locator_and_evidence_path_components",
    "f_r_and_refinement_component_scope",
    "fresh_process_component_execution",
    "human_immutable_rule_release_review",
    "independent_cross_language_n_replay",
    "item_accounted_legacy_n_artifact_disposition",
    "remaining_validation_suite_components",
    "released_runtime_environment_attestation",
    "successor_claim_runtime_adapter_contract",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _repo_path(repo, relative):
    return BASE._repo_path(repo, relative)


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
    modules = BASE._module_closure(repo, spec["module"])
    paths = {BASE.REQUIREMENTS_PATH}
    paths.update(modules.values())
    for module in modules:
        paths.update(BASE._MODULE_DATA_DEPENDENCIES.get(module, ()))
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
        "dependency_sha256": _dependency_digest(_dependency_rows(repo, paths)),
        "implementation_status": "n_slice_candidate_not_released",
    }


def expected_document(*, repo=REPO):
    required_roles = BASE.required_roles()
    base_roles = set(BASE.implemented_roles())
    supplemental_roles = set(_SUPPLEMENTAL_SPECS)
    open_roles = tuple(role for role in required_roles if role not in base_roles)
    if not supplemental_roles < set(open_roles):
        raise ValueError("N components do not refine open base-suite roles")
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
        "scope_completion":
            "n-scoped-candidate-only-no-global-role-closed",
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
        raise ValueError("N component overlay has no released authority")
    expected = expected_document(repo=repo)
    if document != expected:
        raise ValueError("N component overlay differs from fixed implementations")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        repo=REPO, require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("N component overlay is not UTF-8") from exc
    validate_registry(document, repo=repo, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("N component overlay differs from its bound digest")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY, *, repo=REPO):
    document, _raw = load_registry(path, repo=repo)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(registry, role, scope):
    rows = [
        row for row in registry["supplemental_components"]
        if row["role"] == role]
    if len(rows) != 1:
        raise ValueError("role has no N-slice supplemental component")
    row = rows[0]
    if scope not in row["supported_scopes"]:
        raise ValueError("N-slice component does not support the requested scope")
    return row


def resolve_component(
        role, *, scope, registry=None, repo=REPO, require_released=False):
    if require_released:
        raise ValueError("N component overlay has no released authority")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256, repo=repo)
    else:
        validate_registry(registry, repo=repo)
    row = _scoped_row(registry, role, scope)
    closure = BASE._module_closure(repo, row["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                _repo_path(repo, relative)):
            raise ValueError("N component dependency loaded from another path")
        loaded_modules[module_name] = loaded
    module = loaded_modules[row["entrypoint"]["module"]]
    function = getattr(module, row["entrypoint"]["callable"], None)
    if (
            not callable(function) or
            function.__module__ != row["entrypoint"]["module"] or
            function.__name__ != row["entrypoint"]["callable"]):
        raise ValueError("registered N component entrypoint is unavailable")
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
    """Recompute one exact N-scoped candidate component identity."""
    CI.validate_identity(
        identity, expected_domain=COMPONENT_DOMAIN,
        expected_namespace=COMPONENT_NAMESPACE)
    expected = component_binding(
        role, scope=scope, registry=registry, repo=repo)
    if (
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise ValueError("N-slice component binding differs from fixed bytes")
    return identity
