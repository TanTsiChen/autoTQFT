"""Compile effective-v24 plus the ADR-0042 qualification overlay."""

import copy
import hashlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_validator_component_effective_v24 as BASE
import atlas_validator_component_registry_v25 as QUALIFICATION_OVERLAY
import canonical_identity as CI


SCHEMA = "atlas-validator-component-effective-contract@v25-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@effective-candidate-25-v1")
AUTHORITY = "compiled_component_contract_only_no_verdict_no_writer"
REGISTRY_SEMANTIC_SHA256 = (
    "7e675132a4f6e844783426eb910aa6f80fd0ac2b54a4ce8b18785d6f569f4adf")
COMPONENT_BODY_SCHEMA = "atlas-effective-validator-component-body@v3"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-effective-candidate-v25")
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_effective_v25_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_validator_component_effective_v25_candidate.schema.json")

_DISCHARGED_REQUIREMENT = QUALIFICATION_OVERLAY._DISCHARGED_BLOCKER
_ACTIVATION_BLOCKERS = QUALIFICATION_OVERLAY._RELEASE_BLOCKERS
_DEFERRED_REQUIREMENTS = QUALIFICATION_OVERLAY._DEFERRED_REQUIREMENTS
_OPEN_REQUIREMENTS = _ACTIVATION_BLOCKERS + _DEFERRED_REQUIREMENTS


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
    base, base_raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    overlay, overlay_raw = QUALIFICATION_OVERLAY.load_registry(
        expected_semantic_sha256=
            QUALIFICATION_OVERLAY.REGISTRY_SEMANTIC_SHA256)
    return _copy_exact(base), base_raw, _copy_exact(overlay), overlay_raw


def _default_documents():
    base, base_raw, overlay, overlay_raw = _validated_default_template()
    if (
            open(BASE.DEFAULT_REGISTRY, "rb").read() != base_raw or
            open(QUALIFICATION_OVERLAY.DEFAULT_REGISTRY, "rb").read() !=
                overlay_raw):
        raise ValueError("effective v25 source changed after validation")
    return _copy_exact(base), _copy_exact(overlay)


def _append_overlay(implementations, scope_index, overlay):
    if len(overlay["supplemental_components"]) != 1:
        raise ValueError("effective v25 overlay must contain one component")
    component = _copy_exact(overlay["supplemental_components"][0])
    source_registry = _overlay_binding(QUALIFICATION_OVERLAY, overlay)
    implementation_body = {
        "source_registry": source_registry,
        "component": component,
    }
    implementation = {
        "implementation_id": _sha256(CI.canonical_bytes(
            implementation_body)),
        **implementation_body,
    }
    prior = {
        row["implementation_id"]: row for row in implementations
    }.get(implementation["implementation_id"])
    if prior is not None and prior != implementation:
        raise CI.IdentityCollisionError(
            "effective v25 implementation digest collided")
    if prior is None:
        implementations.append(implementation)
    existing = {(row["role"], row["scope"]) for row in scope_index}
    for scope in component["supported_scopes"]:
        key = (component["role"], scope)
        if key in existing:
            raise ValueError(
                "effective v25 role/scope collision: " + "/".join(key))
        existing.add(key)
        scope_index.append({
            "role": key[0],
            "scope": key[1],
            "implementation_id": implementation["implementation_id"],
        })


def _compile(base, overlay):
    if overlay["base_registry"] != base["source_registry_closure"][-1]:
        raise ValueError("effective v25 predecessor is discontinuous")
    if overlay["required_roles"] != base["required_roles"]:
        raise ValueError("effective v25 role universe changed")
    implementations = _copy_exact(base["scoped_component_implementations"])
    scope_index = _copy_exact(base["scope_index"])
    _append_overlay(implementations, scope_index, overlay)
    implementations.sort(key=lambda row: row["implementation_id"])
    scope_index.sort(key=lambda row: (row["role"], row["scope"]))
    requirements = list(base["open_requirements"])
    if requirements.count(_DISCHARGED_REQUIREMENT) != 1:
        raise ValueError(
            "effective v25 discharged requirement is not present exactly once")
    requirements.remove(_DISCHARGED_REQUIREMENT)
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
                _overlay_binding(QUALIFICATION_OVERLAY, overlay)]),
        "required_roles": _copy_exact(base["required_roles"]),
        "unscoped_registry_components": _copy_exact(
            base["unscoped_registry_components"]),
        "scoped_component_implementations": implementations,
        "scope_index": scope_index,
        "scoped_implementation_count": len(implementations),
        "scope_count": len(scope_index),
        "open_roles": _copy_exact(base["open_roles"]),
        "global_role_completion_claimed": False,
        "activation_blockers": list(_ACTIVATION_BLOCKERS),
        "deferred_requirements": list(_DEFERRED_REQUIREMENTS),
        "open_requirements": requirements,
    }


def expected_document(*, source_documents=None):
    if source_documents is None:
        base, overlay = _default_documents()
    else:
        if set(source_documents) != {"base", "assurance_qualification"}:
            raise ValueError("effective v25 source closure is incomplete")
        base = copy.deepcopy(source_documents["base"])
        overlay = copy.deepcopy(
            source_documents["assurance_qualification"])
        BASE.validate_registry(base)
        QUALIFICATION_OVERLAY.validate_registry(overlay)
    return _compile(base, overlay)


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("effective v25 contract has no released authority")
    if document != expected_document():
        raise ValueError("effective v25 component contract changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("effective v25 contract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if (expected_semantic_sha256 is not None and
            digest != expected_semantic_sha256):
        raise ValueError("effective v25 contract differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(document, role, scope):
    rows = [
        row for row in document["scope_index"]
        if row["role"] == role and row["scope"] == scope]
    if len(rows) != 1:
        raise ValueError("effective v25 scope does not resolve once")
    implementations = [
        row for row in document["scoped_component_implementations"]
        if row["implementation_id"] == rows[0]["implementation_id"]]
    if len(implementations) != 1:
        raise ValueError("effective v25 implementation does not resolve once")
    return rows[0], implementations[0]


def resolve_component(
        role, *, scope, registry=None, repo=REPO,
        require_released=False):
    if require_released:
        raise ValueError("effective v25 contract has no released authority")
    if registry is None:
        registry, _raw = load_registry(
            expected_semantic_sha256=REGISTRY_SEMANTIC_SHA256)
    else:
        validate_registry(registry)
    _scope, implementation = _scoped_row(registry, role, scope)
    overlay_binding = _overlay_binding(
        QUALIFICATION_OVERLAY, _default_documents()[1])
    if implementation["source_registry"] == overlay_binding:
        return QUALIFICATION_OVERLAY.resolve_component(
            role, scope=scope, repo=repo)
    expected_base, _overlay = _default_documents()
    _base_scope, base_implementation = BASE._scoped_row(
        expected_base, role, scope)
    if implementation != base_implementation:
        raise ValueError("effective v25 inherited implementation changed")
    return BASE.resolve_component(
        role, scope=scope, registry=expected_base, repo=repo)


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
        raise ValueError("effective v25 component binding changed")
    return identity
