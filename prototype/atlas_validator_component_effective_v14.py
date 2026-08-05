"""Compile the exact effective v13 contract plus the v14 CR-1 overlay.

The result is the single component-selection contract for the compact
scalar-category/A1 closure candidate.  It supersedes v13 for this candidate
without modifying v13 or granting scientific, admission, writer, release, or
product authority.
"""

import copy
import hashlib
import importlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_validator_component_effective_v13 as BASE
import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v14 as V14
import canonical_identity as CI


SCHEMA = "atlas-validator-component-effective-contract@v14-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@effective-candidate-14-v1")
AUTHORITY = "compiled_component_contract_only_no_verdict_no_writer"
REGISTRY_SEMANTIC_SHA256 = (
    "1db60488c3fc913b1bf9e6974bda4d40563ece930338b7f0df9059823cd2f38b")
COMPONENT_BODY_SCHEMA = "atlas-effective-validator-component-body@v2"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-effective-candidate-v14")
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_effective_v14_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_validator_component_effective_v14_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "complete_envelope_a1_runtime_bound_differential",
    "human_immutable_rule_release_review",
    "independent_implementation_cr1_exact_byte_replay",
    "matrix_and_additional_symmetry_profile_extensions",
    "released_cr1_component_contract",
    "released_runtime_environment_attestation",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _overlay_binding(document):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": V14.REGISTRY_SEMANTIC_SHA256,
    }


@lru_cache(maxsize=1)
def _validated_default_template():
    base, _base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    overlay, _overlay_raw = V14.load_registry(
        expected_semantic_sha256=V14.REGISTRY_SEMANTIC_SHA256)
    return _copy_exact(base), _copy_exact(overlay)


def _default_documents():
    base_template, overlay_template = _validated_default_template()
    base, _base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    overlay, _overlay_raw = V14.load_registry(
        expected_semantic_sha256=V14.REGISTRY_SEMANTIC_SHA256)
    if base != base_template or overlay != overlay_template:
        raise ValueError("effective v14 source changed after validation")
    return base, overlay


def _compile(base, overlay):
    if overlay["base_registry"] != base["source_registry_closure"][-1]:
        raise ValueError("effective v14 predecessor chain is discontinuous")
    if overlay["required_roles"] != base["required_roles"]:
        raise ValueError("effective v14 component role universe changed")
    # Overlay registries retain the root's not-globally-complete role list;
    # the effective compiler separately folds all predecessor scopes down to
    # the three genuinely unimplemented roles in ``base``.
    if len(overlay["supplemental_components"]) != 1:
        raise ValueError("effective v14 requires one exact overlay component")

    component = _copy_exact(overlay["supplemental_components"][0])
    source_registry = _overlay_binding(overlay)
    implementation_body = {
        "source_registry": source_registry,
        "component": component,
    }
    implementation = {
        "implementation_id": _sha256(
            CI.canonical_bytes(implementation_body)),
        **implementation_body,
    }

    implementations = _copy_exact(
        base["scoped_component_implementations"])
    prior_implementations = {
        row["implementation_id"]: row for row in implementations}
    prior = prior_implementations.get(implementation["implementation_id"])
    if prior is not None and prior != implementation:
        raise CI.IdentityCollisionError(
            "effective v14 implementation digest collided")
    if prior is None:
        implementations.append(implementation)
    implementations.sort(key=lambda row: row["implementation_id"])

    scope_index = _copy_exact(base["scope_index"])
    existing = {(row["role"], row["scope"]) for row in scope_index}
    for scope in component["supported_scopes"]:
        key = (component["role"], scope)
        if key in existing:
            raise ValueError(
                "effective v14 component role/scope collision: " +
                key[0] + "/" + key[1])
        existing.add(key)
        scope_index.append({
            "role": key[0],
            "scope": key[1],
            "implementation_id": implementation["implementation_id"],
        })
    scope_index.sort(key=lambda row: (row["role"], row["scope"]))

    requirements = list(base["open_requirements"])
    for requirement in _OPEN_REQUIREMENTS:
        if requirement not in requirements:
            requirements.append(requirement)

    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "product_authority": False,
        "base_effective_registry": {
            "schema": base["schema"],
            "registry_version": base["registry_version"],
            "semantic_sha256": BASE.REGISTRY_SEMANTIC_SHA256,
        },
        "source_registry_closure": (
            _copy_exact(base["source_registry_closure"]) +
            [_overlay_binding(overlay)]),
        "required_roles": _copy_exact(base["required_roles"]),
        "unscoped_registry_components": _copy_exact(
            base["unscoped_registry_components"]),
        "scoped_component_implementations": implementations,
        "scope_index": scope_index,
        "scoped_implementation_count": len(implementations),
        "scope_count": len(scope_index),
        "open_roles": _copy_exact(base["open_roles"]),
        "global_role_completion_claimed": False,
        "open_requirements": requirements,
    }


def expected_document(*, source_documents=None):
    if source_documents is None:
        base, overlay = _default_documents()
    else:
        if set(source_documents) != {"base", "overlay"}:
            raise ValueError("effective v14 source closure is incomplete")
        base = copy.deepcopy(source_documents["base"])
        overlay = copy.deepcopy(source_documents["overlay"])
        BASE.validate_registry(base)
        V14.validate_registry(overlay)
    return _compile(base, overlay)


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("effective v14 contract has no released authority")
    if document != expected_document():
        raise ValueError("effective v14 component contract changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("effective v14 component contract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("effective v14 component contract differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(document, role, scope):
    rows = [
        row for row in document["scope_index"]
        if row["role"] == role and row["scope"] == scope]
    if len(rows) != 1:
        raise ValueError("effective v14 component scope does not resolve once")
    implementations = [
        row for row in document["scoped_component_implementations"]
        if row["implementation_id"] == rows[0]["implementation_id"]]
    if len(implementations) != 1:
        raise ValueError(
            "effective v14 component implementation does not resolve once")
    return rows[0], implementations[0]


def resolve_component(
        role, *, scope, registry=None, repo=REPO, require_released=False):
    if require_released:
        raise ValueError("effective v14 contract has no released authority")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(registry)
    _scope_row, implementation = _scoped_row(registry, role, scope)
    component = implementation["component"]
    closure = ROOT._module_closure(
        repo, component["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                ROOT._repo_path(repo, relative)):
            raise ValueError("effective v14 component loaded from another path")
        loaded_modules[module_name] = loaded
    entrypoint = component["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError("effective v14 component entrypoint is unavailable")
    return function


def component_binding(role, *, scope, registry=None):
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(registry)
    scope_row, implementation = _scoped_row(registry, role, scope)
    return CI.mint_identity(COMPONENT_DOMAIN, COMPONENT_NAMESPACE, {
        "schema": COMPONENT_BODY_SCHEMA,
        "effective_registry": {
            "schema": registry["schema"],
            "registry_version": registry["registry_version"],
            "semantic_sha256": REGISTRY_SEMANTIC_SHA256,
        },
        "source_registry": _copy_exact(implementation["source_registry"]),
        "role": role,
        "scope": scope,
        "implementation_id": scope_row["implementation_id"],
        "component": _copy_exact(implementation["component"]),
        "released_authority": False,
        "product_authority": False,
    })


def validate_component_binding(identity, role, *, scope, registry=None):
    CI.validate_identity(
        identity, expected_domain=COMPONENT_DOMAIN,
        expected_namespace=COMPONENT_NAMESPACE)
    expected = component_binding(role, scope=scope, registry=registry)
    if (
            identity["id"] != expected["id"] or
            not CI.compare_identity_for_write(identity, expected)):
        raise ValueError("effective v14 component binding does not replay exactly")
    return identity
