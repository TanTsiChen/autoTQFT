#!/usr/bin/env python3
"""Fail-closed controls for Atlas validator component selection and bytes."""

import copy
import os
import shutil
import tempfile

import jsonschema

import atlas_claim_contract_registry as CONTRACTS
import atlas_profile_registry as ATLAS
import atlas_subject_artifact_registry as SUBJECTS
import atlas_validator_component_registry as COMPONENTS
import canonical_identity as CI
import identity_domain_registry_successor as IDENTITY


def _reject(function, label, contains=None):
    try:
        function()
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        if contains is not None and contains not in str(exc):
            raise AssertionError(
                "%s failed for the wrong reason: %s" % (label, exc)) from exc
        return
    raise AssertionError(label + " did not fail closed")


def _documents():
    atlas, _raw = ATLAS.load_registry()
    contracts, _raw = CONTRACTS.load_registry()
    identities, _raw = IDENTITY.load_registry()
    subjects, _raw = SUBJECTS.load_registry()
    return {
        "atlas_profile_registry_validator": atlas,
        "claim_contract_registry_validator": contracts,
        "identity_domain_registry_validator": identities,
        "subject_artifact_registry_validator": subjects,
    }


def _copy_dependencies(registry, root):
    for row in registry["dependency_blobs"] + [registry["registry_schema"]]:
        source = os.path.join(
            COMPONENTS.REPO, *row["path"].split("/"))
        target = os.path.join(root, *row["path"].split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.copy2(source, target)


def _assert_exact_import_cache():
    COMPONENTS._exact_import_syntax.cache_clear()
    original_parse = COMPONENTS.ast.parse
    calls = []

    def counted_parse(*args, **kwargs):
        calls.append(args[0])
        return original_parse(*args, **kwargs)

    COMPONENTS.ast.parse = counted_parse
    try:
        relative = "prototype/exact_import_cache_probe.py"
        raw = b"import canonical_identity\nfrom os import path\n"
        first = COMPONENTS._exact_import_syntax(relative, raw)
        second = COMPONENTS._exact_import_syntax(relative, raw)
        assert first == second
        assert first == (("canonical_identity", "os"), False, False)
        assert len(calls) == 1

        changed = raw + b"import json\n"
        changed_projection = COMPONENTS._exact_import_syntax(
            relative, changed)
        assert changed_projection == (
            ("canonical_identity", "json", "os"), False, False)
        assert len(calls) == 2

        dynamic = COMPONENTS._exact_import_syntax(
            relative, b"import importlib\nimportlib.import_module('json')\n")
        assert dynamic[1:] == (True, False)
        relative_projection = COMPONENTS._exact_import_syntax(
            relative, b"from .local import value\n")
        assert relative_projection[1:] == (False, True)
    finally:
        COMPONENTS.ast.parse = original_parse
        COMPONENTS._exact_import_syntax.cache_clear()

    with tempfile.TemporaryDirectory() as temporary:
        directory = os.path.join(temporary, "prototype")
        os.makedirs(directory)
        dynamic_path = os.path.join(directory, "dynamic_probe.py")
        with open(dynamic_path, "wb") as handle:
            handle.write(b"__import__('json')\n")
        _reject(
            lambda: COMPONENTS._local_imports(
                temporary, "prototype/dynamic_probe.py"),
            "exact-byte cache accepted a dynamic import",
            "unregistered dynamic import")
        relative_path = os.path.join(directory, "relative_probe.py")
        with open(relative_path, "wb") as handle:
            handle.write(b"from .local import value\n")
        _reject(
            lambda: COMPONENTS._local_imports(
                temporary, "prototype/relative_probe.py"),
            "exact-byte cache accepted a relative import",
            "relative import")


def main():
    _assert_exact_import_cache()
    registry, _raw = COMPONENTS.load_registry(
        expected_semantic_sha256=
            COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.registry_semantic_sha256(registry) == (
        COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    assert COMPONENTS.required_roles() == tuple(registry["required_roles"])
    assert COMPONENTS.implemented_roles() == tuple(
        row["role"] for row in registry["implemented_components"])
    assert set(COMPONENTS.implemented_roles()).isdisjoint(
        registry["open_roles"])
    assert set(COMPONENTS.implemented_roles()) | set(
        registry["open_roles"]) == set(COMPONENTS.required_roles())

    identities = []
    for role, document in _documents().items():
        validator = COMPONENTS.resolve_component(role)
        assert validator(document) == document
        identity = COMPONENTS.component_binding(role)
        CI.validate_identity(
            identity,
            expected_domain=COMPONENTS.COMPONENT_DOMAIN,
            expected_namespace=COMPONENTS.COMPONENT_NAMESPACE)
        assert identity["payload"]["component"]["role"] == role
        assert identity["payload"]["released_authority"] is False
        assert identity["payload"]["product_authority"] is False
        assert COMPONENTS.validate_component_binding(identity, role) == identity
        identities.append(identity["id"])
        assert COMPONENTS.REPO not in CI.canonical_json(identity)
    assert len(identities) == len(set(identities))

    _reject(
        lambda: COMPONENTS.load_registry(require_released=True),
        "release candidate used as a released component registry",
        "no released authority")
    _reject(
        lambda: COMPONENTS.resolve_component(
            "artifact_locator", registry=registry),
        "open role resolved as an implemented component")
    _reject(
        lambda: COMPONENTS.resolve_component(
            "atlas_profile_registry_validator",
            registry=registry, require_released=True),
        "candidate callable resolved with released authority")

    changed = copy.deepcopy(registry)
    changed["implemented_components"][0]["entrypoint"]["callable"] = (
        "validate_registry_binding")
    _reject(
        lambda: COMPONENTS.validate_registry(changed),
        "caller-selected callable entered a fixed role",
        "fixed implementation")

    changed = copy.deepcopy(registry)
    changed["implemented_components"][0]["dependency_paths"].pop()
    _reject(
        lambda: COMPONENTS.validate_registry(changed),
        "component omitted one dependency",
        "fixed implementation")

    changed = copy.deepcopy(registry)
    changed["dependency_blobs"][0]["sha256"] = "0" * 64
    _reject(
        lambda: COMPONENTS.validate_registry(changed),
        "component accepted stale dependency bytes",
        "dependency bytes changed")

    changed = copy.deepcopy(registry)
    changed["open_roles"].pop()
    _reject(
        lambda: COMPONENTS.validate_registry(changed),
        "component accounting omitted an open role",
        "open validator component roles")

    changed = copy.deepcopy(registry)
    changed["environment"]["requirements_sha256"] = "0" * 64
    _reject(
        lambda: COMPONENTS.validate_registry(changed),
        "component accepted a floating or changed environment",
        "environment binding")

    changed = copy.deepcopy(registry)
    changed["registry_schema"]["sha256"] = "0" * 64
    _reject(
        lambda: COMPONENTS.validate_registry(changed),
        "component registry accepted changed schema bytes",
        "registry schema bytes")

    changed = copy.deepcopy(registry)
    changed["product_authority"] = True
    _reject(
        lambda: COMPONENTS.validate_registry(changed),
        "release candidate acquired product authority")

    identity = COMPONENTS.component_binding(
        "atlas_profile_registry_validator")
    _reject(
        lambda: COMPONENTS.validate_component_binding(
            identity, "claim_contract_registry_validator"),
        "component identity reused under another role",
        "registered bytes")

    with tempfile.TemporaryDirectory() as temporary:
        _copy_dependencies(registry, temporary)
        COMPONENTS.validate_registry(registry, repo=temporary)
        _reject(
            lambda: COMPONENTS.resolve_component(
                "atlas_profile_registry_validator",
                registry=registry, repo=temporary),
            "component imported from outside the validated repository",
            "another path")
        requirements = os.path.join(temporary, "requirements.txt")
        with open(requirements, "ab") as handle:
            handle.write(b"\n# mutation\n")
        _reject(
            lambda: COMPONENTS.validate_registry(
                registry, repo=temporary),
            "dependency changed after component registration",
            "fixed implementation")

    print(
        "atlas_validator_component_registry_test: exact role accounting, "
        "exact-byte-keyed static-import reuse, fixed entrypoints, recursive "
        "local-import/data/environment closure, portable component identities, "
        "and release non-authority pass")


if __name__ == "__main__":
    main()
