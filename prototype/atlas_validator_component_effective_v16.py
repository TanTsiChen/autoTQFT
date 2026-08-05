"""Compile effective-v14 plus receipt-backed C7 and compact-profile overlays."""

import copy
import hashlib
import importlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_validator_component_effective_v14 as BASE
import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v15 as C7_OVERLAY
import atlas_validator_component_registry_v16 as COMPACT_OVERLAY
import canonical_identity as CI


SCHEMA = "atlas-validator-component-effective-contract@v16-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@effective-candidate-16-v1")
AUTHORITY = "compiled_component_contract_only_no_verdict_no_writer"
REGISTRY_SEMANTIC_SHA256 = (
    "b2977c79823ff881ca6dfb7eaf67f9fc09beb27cf5894bf624223b22aac837e3")
COMPONENT_BODY_SCHEMA = "atlas-effective-validator-component-body@v3"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-effective-candidate-v16")
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_effective_v16_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_validator_component_effective_v16_candidate.schema.json")

_OPEN_REQUIREMENTS = (
    "human_immutable_rule_release_review",
    "independent_receipt_backed_c6_mathematical_executor",
    "matrix_and_additional_symmetry_profile_extensions",
    "native_compact_atlas_n_context_profiles",
    "released_receipt_backed_claim_assurance_and_admission",
    "released_runtime_environment_attestation",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _overlay_binding(module, document):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": module.REGISTRY_SEMANTIC_SHA256,
    }


@lru_cache(maxsize=1)
def _validated_default_template():
    base, _base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    c7, _c7_raw = C7_OVERLAY.load_registry(
        expected_semantic_sha256=C7_OVERLAY.REGISTRY_SEMANTIC_SHA256)
    compact, _compact_raw = COMPACT_OVERLAY.load_registry(
        expected_semantic_sha256=COMPACT_OVERLAY.REGISTRY_SEMANTIC_SHA256)
    return _copy_exact(base), _copy_exact(c7), _copy_exact(compact)


def _default_documents():
    templates = _validated_default_template()
    base, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    c7, _raw = C7_OVERLAY.load_registry(
        expected_semantic_sha256=C7_OVERLAY.REGISTRY_SEMANTIC_SHA256)
    compact, _raw = COMPACT_OVERLAY.load_registry(
        expected_semantic_sha256=COMPACT_OVERLAY.REGISTRY_SEMANTIC_SHA256)
    values = (base, c7, compact)
    if values != templates:
        raise ValueError("effective v16 source changed after validation")
    return values


def _append_overlay(implementations, scope_index, overlay, module):
    if len(overlay["supplemental_components"]) != 1:
        raise ValueError("effective v16 overlay must contain one component")
    component = _copy_exact(overlay["supplemental_components"][0])
    source_registry = _overlay_binding(module, overlay)
    implementation_body = {
        "source_registry": source_registry,
        "component": component,
    }
    implementation = {
        "implementation_id": _sha256(CI.canonical_bytes(
            implementation_body)),
        **implementation_body,
    }
    existing_implementations = {
        row["implementation_id"]: row for row in implementations}
    prior = existing_implementations.get(implementation["implementation_id"])
    if prior is not None and prior != implementation:
        raise CI.IdentityCollisionError(
            "effective v16 implementation digest collided")
    if prior is None:
        implementations.append(implementation)

    existing_scopes = {(row["role"], row["scope"]) for row in scope_index}
    for scope in component["supported_scopes"]:
        key = (component["role"], scope)
        if key in existing_scopes:
            raise ValueError(
                "effective v16 role/scope collision: " + key[0] + "/" + key[1])
        existing_scopes.add(key)
        scope_index.append({
            "role": key[0],
            "scope": key[1],
            "implementation_id": implementation["implementation_id"],
        })


def _compile(base, c7, compact):
    if c7["base_registry"] != base["source_registry_closure"][-1]:
        raise ValueError("effective v16 C7 predecessor is discontinuous")
    if compact["base_registry"] != _overlay_binding(C7_OVERLAY, c7):
        raise ValueError("effective v16 compact predecessor is discontinuous")
    if (
            c7["required_roles"] != base["required_roles"] or
            compact["required_roles"] != base["required_roles"]):
        raise ValueError("effective v16 component role universe changed")

    implementations = _copy_exact(base["scoped_component_implementations"])
    scope_index = _copy_exact(base["scope_index"])
    _append_overlay(implementations, scope_index, c7, C7_OVERLAY)
    _append_overlay(implementations, scope_index, compact, COMPACT_OVERLAY)
    implementations.sort(key=lambda row: row["implementation_id"])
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
            _copy_exact(base["source_registry_closure"]) + [
                _overlay_binding(C7_OVERLAY, c7),
                _overlay_binding(COMPACT_OVERLAY, compact),
            ]),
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
        base, c7, compact = _default_documents()
    else:
        if set(source_documents) != {"base", "c7", "compact"}:
            raise ValueError("effective v16 source closure is incomplete")
        base = copy.deepcopy(source_documents["base"])
        c7 = copy.deepcopy(source_documents["c7"])
        compact = copy.deepcopy(source_documents["compact"])
        BASE.validate_registry(base)
        C7_OVERLAY.validate_registry(c7)
        COMPACT_OVERLAY.validate_registry(compact)
    return _compile(base, c7, compact)


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("effective v16 contract has no released authority")
    if document != expected_document():
        raise ValueError("effective v16 component contract changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("effective v16 component contract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (
            expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError("effective v16 component contract differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(document, role, scope):
    rows = [
        row for row in document["scope_index"]
        if row["role"] == role and row["scope"] == scope]
    if len(rows) != 1:
        raise ValueError("effective v16 component scope does not resolve once")
    implementations = [
        row for row in document["scoped_component_implementations"]
        if row["implementation_id"] == rows[0]["implementation_id"]]
    if len(implementations) != 1:
        raise ValueError(
            "effective v16 implementation does not resolve once")
    return rows[0], implementations[0]


def resolve_component(
        role, *, scope, registry=None, repo=REPO,
        require_released=False):
    if require_released:
        raise ValueError("effective v16 contract has no released authority")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(registry)
    _scope, implementation = _scoped_row(registry, role, scope)
    component = implementation["component"]
    closure = ROOT._module_closure(
        repo, component["entrypoint"]["module"])
    loaded_modules = {}
    for module_name, relative in closure.items():
        loaded = importlib.import_module(module_name)
        if os.path.realpath(getattr(loaded, "__file__", "")) != os.path.realpath(
                ROOT._repo_path(repo, relative)):
            raise ValueError("effective v16 component loaded from another path")
        loaded_modules[module_name] = loaded
    entrypoint = component["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError("effective v16 component entrypoint is unavailable")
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
        raise ValueError("effective v16 component binding does not replay")
    return identity
