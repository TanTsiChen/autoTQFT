"""Compile the exact root plus v2--v13 validator-component chain.

Every predecessor remains immutable.  This candidate materializes one
collision-checked effective scope index so a future RuntimeContract can bind
all required component scopes without consulting whichever overlay module was
imported last.  It grants no scientific verdict, admission, writer, release,
or product authority.
"""

import hashlib
import importlib
import json
import os
from functools import lru_cache

import jsonschema

import atlas_validator_component_registry as ROOT
import atlas_validator_component_registry_v2 as V2
import atlas_validator_component_registry_v3 as V3
import atlas_validator_component_registry_v4 as V4
import atlas_validator_component_registry_v5 as V5
import atlas_validator_component_registry_v6 as V6
import atlas_validator_component_registry_v7 as V7
import atlas_validator_component_registry_v8 as V8
import atlas_validator_component_registry_v9 as V9
import atlas_validator_component_registry_v10 as V10
import atlas_validator_component_registry_v11 as V11
import atlas_validator_component_registry_v12 as V12
import atlas_validator_component_registry_v13 as V13
import canonical_identity as CI


SCHEMA = "atlas-validator-component-effective-contract@v13-candidate"
REGISTRY_VERSION = (
    "autotqft-atlas-validator-components@effective-candidate-13-v1")
AUTHORITY = "compiled_component_contract_only_no_verdict_no_writer"
REGISTRY_SEMANTIC_SHA256 = "8161ec1e1a2a8cc6b349364e796d2ffd196a22428c9f82d665fec00f1fba3f23"
COMPONENT_BODY_SCHEMA = "atlas-effective-validator-component-body@v1"
COMPONENT_DOMAIN = (
    "autotqft.validator-component@atlas-effective-candidate-v13")
COMPONENT_NAMESPACE = "VC"

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
DEFAULT_REGISTRY = os.path.join(
    _HERE, "atlas_validator_component_effective_v13_candidate.json")
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "atlas_validator_component_effective_v13_candidate.schema.json")

_MODULES = (
    ROOT, V2, V3, V4, V5, V6, V7, V8, V9, V10, V11, V12, V13)
_OVERLAYS = _MODULES[1:]
_DIGESTS = {
    module: module.REGISTRY_SEMANTIC_SHA256 for module in _MODULES}
_OPEN_REQUIREMENTS = (
    "assurance_bundle_validator",
    "claim_admission_validator",
    "claim_record_validator",
    "fresh_process_effective_component_execution",
    "human_immutable_rule_release_review",
    "released_runtime_environment_attestation",
)


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _sha256(value):
    return hashlib.sha256(value).hexdigest()


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _binding(module, document):
    return {
        "schema": document["schema"],
        "registry_version": document["registry_version"],
        "semantic_sha256": _DIGESTS[module],
    }


def _read_bound_document(module):
    raw = open(module.DEFAULT_REGISTRY, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("component-registry source is not UTF-8") from exc
    if _sha256(CI.canonical_bytes(document)) != _DIGESTS[module]:
        raise ValueError("component-registry source differs from bound digest")
    if (
            document.get("schema") != module.SCHEMA or
            document.get("registry_version") != module.REGISTRY_VERSION):
        raise ValueError("component-registry source binding changed")
    return document


def _check_chain(documents):
    predecessor = ROOT
    for successor in _OVERLAYS:
        if documents[successor]["base_registry"] != _binding(
                predecessor, documents[predecessor]):
            raise ValueError("validator-component successor chain is discontinuous")
        predecessor = successor


@lru_cache(maxsize=1)
def _validated_default_template():
    # v13 recursively validates the complete predecessor chain.  The root is
    # also validated directly.  Later calls reread and rehash every source
    # file while reusing only this identical static proof work.
    V13.load_registry(
        expected_semantic_sha256=V13.REGISTRY_SEMANTIC_SHA256)
    ROOT.load_registry(
        expected_semantic_sha256=ROOT.REGISTRY_SEMANTIC_SHA256)
    documents = {module: _read_bound_document(module) for module in _MODULES}
    _check_chain(documents)
    return tuple(
        (module.__name__, _copy_exact(documents[module]))
        for module in _MODULES)


def _default_documents():
    template = dict(_validated_default_template())
    documents = {module: _read_bound_document(module) for module in _MODULES}
    for module in _MODULES:
        if documents[module] != template[module.__name__]:
            raise ValueError(
                "component-registry source changed after validation")
    _check_chain(documents)
    return documents


def _compile(documents):
    _check_chain(documents)
    root = documents[ROOT]
    required_roles = list(root["required_roles"])
    if required_roles != list(ROOT.required_roles()):
        raise ValueError("effective component role universe changed")

    unscoped = []
    unscoped_roles = set()
    for component in root["implemented_components"]:
        role = component["role"]
        if role in unscoped_roles:
            raise ValueError("root component role is duplicated")
        unscoped_roles.add(role)
        unscoped.append({
            "role": role,
            "source_registry": _binding(ROOT, root),
            "component": _copy_exact(component),
        })
    unscoped.sort(key=lambda row: row["role"])

    implementations = {}
    scoped = {}
    for module in _OVERLAYS:
        document = documents[module]
        for component in document["supplemental_components"]:
            role = component["role"]
            implementation_body = {
                "source_registry": _binding(module, document),
                "component": _copy_exact(component),
            }
            implementation_id = _sha256(
                CI.canonical_bytes(implementation_body))
            implementation = {
                "implementation_id": implementation_id,
                **implementation_body,
            }
            prior = implementations.setdefault(
                implementation_id, implementation)
            if prior != implementation:
                raise CI.IdentityCollisionError(
                    "effective component implementation digest collided")
            for scope in component["supported_scopes"]:
                key = (role, scope)
                if key in scoped:
                    raise ValueError(
                        "effective component role/scope collision: " +
                        role + "/" + scope)
                scoped[key] = {
                    "role": role,
                    "scope": scope,
                    "implementation_id": implementation_id,
                }
    implementation_rows = [
        implementations[key] for key in sorted(implementations)]
    scope_rows = [scoped[key] for key in sorted(scoped)]
    implemented_roles = unscoped_roles | {role for role, _scope in scoped}
    open_roles = [
        role for role in required_roles if role not in implemented_roles]
    expected_open = [
        "assurance_bundle_validator",
        "claim_admission_validator",
        "claim_record_validator",
    ]
    if open_roles != expected_open:
        raise ValueError("effective component open-role accounting changed")
    return {
        "schema": SCHEMA,
        "registry_version": REGISTRY_VERSION,
        "activation": "release-candidate",
        "authority": AUTHORITY,
        "product_authority": False,
        "source_registry_closure": [
            _binding(module, documents[module]) for module in _MODULES],
        "required_roles": required_roles,
        "unscoped_registry_components": unscoped,
        "scoped_component_implementations": implementation_rows,
        "scope_index": scope_rows,
        "scoped_implementation_count": len(implementation_rows),
        "scope_count": len(scope_rows),
        "open_roles": open_roles,
        "global_role_completion_claimed": False,
        "open_requirements": list(_OPEN_REQUIREMENTS),
    }


def expected_document(*, source_documents=None):
    documents = (
        _default_documents() if source_documents is None else source_documents)
    for module in _MODULES:
        if module not in documents:
            raise ValueError("effective component source closure is incomplete")
        if _sha256(CI.canonical_bytes(documents[module])) != _DIGESTS[module]:
            raise ValueError("effective component source digest changed")
    return _compile(documents)


def validate_registry(document, *, require_released=False):
    schema = _load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(document, schema)
    if require_released:
        raise ValueError("effective component contract has no released authority")
    if document != expected_document():
        raise ValueError("effective validator-component contract changed")
    CI.canonical_bytes(document)
    return document


def load_registry(
        path=DEFAULT_REGISTRY, *, expected_semantic_sha256=None,
        require_released=False):
    raw = open(path, "rb").read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except UnicodeDecodeError as exc:
        raise ValueError("effective component contract is not UTF-8") from exc
    validate_registry(document, require_released=require_released)
    digest = _sha256(CI.canonical_bytes(document))
    if expected_semantic_sha256 is not None and digest != expected_semantic_sha256:
        raise ValueError("effective component contract differs from binding")
    return document, raw


def registry_semantic_sha256(path=DEFAULT_REGISTRY):
    document, _raw = load_registry(path)
    return _sha256(CI.canonical_bytes(document))


def _scoped_row(document, role, scope):
    matches = [
        row for row in document["scope_index"]
        if row["role"] == role and row["scope"] == scope]
    if len(matches) != 1:
        raise ValueError("effective component scope does not resolve once")
    implementation_id = matches[0]["implementation_id"]
    implementations = [
        row for row in document["scoped_component_implementations"]
        if row["implementation_id"] == implementation_id]
    if len(implementations) != 1:
        raise ValueError(
            "effective component implementation does not resolve once")
    return matches[0], implementations[0]


def resolve_component(
        role, *, scope, registry=None, repo=REPO, require_released=False):
    if require_released:
        raise ValueError("effective component contract has no released authority")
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
            raise ValueError("effective component loaded from another path")
        loaded_modules[module_name] = loaded
    entrypoint = component["entrypoint"]
    function = getattr(
        loaded_modules[entrypoint["module"]], entrypoint["callable"], None)
    if (
            not callable(function) or
            function.__module__ != entrypoint["module"] or
            function.__name__ != entrypoint["callable"]):
        raise ValueError("effective component entrypoint is unavailable")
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
        raise ValueError("effective component binding does not replay exactly")
    return identity
