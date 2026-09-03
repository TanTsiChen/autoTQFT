"""Focused controls for the complete flat current component registry."""

import copy
import hashlib
import os
import pickle
import sys
import tempfile

import atlas_validator_component_current_candidate as CURRENT
import canonical_identity as CI
import solver_verifier_contract as CONTRACT


def reject(action, label, expected=(TypeError, ValueError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("current component registry accepted " + label)


def _assert_no_predecessor_modules():
    forbidden = tuple(
        name for name in sys.modules
        if (
            name == "atlas_validator_component_registry" or
            name.startswith("atlas_validator_component_registry_v") or
            name.startswith("atlas_validator_component_effective_v") or
            name.startswith("atlas_subject_artifact_registry_v") or
            name.startswith("identity_domain_registry_artifact_v")))
    assert forbidden == ()


def main():
    _assert_no_predecessor_modules()
    capability = CURRENT.open_default_current_validator_component_registry()
    assert CURRENT.open_default_current_validator_component_registry() is (
        capability)
    assert len(capability.scope_keys) == CURRENT.SCOPE_COUNT == 57
    assert capability.open_roles == CURRENT.EXPECTED_OPEN_ROLES
    assert capability.registry_sha256 == CURRENT.REGISTRY_SHA256
    assert hashlib.sha256(capability.raw).hexdigest() == (
        CURRENT.REGISTRY_SHA256)
    assert CURRENT.loads_current_validator_component_registry(
        capability.raw) == capability.document
    assert capability.artifact_reference == CONTRACT.artifact_reference(
        CURRENT.ARTIFACT_ID_PREFIX + CURRENT.REGISTRY_SHA256,
        CURRENT.SCHEMA, capability.raw, media_type="application/json")
    document = capability.document
    assert len(document["required_roles"]) == CURRENT.REQUIRED_ROLE_COUNT == 14
    assert (
        len(document["unscoped_registry_components"]) ==
        CURRENT.UNSCOPED_COMPONENT_COUNT == 4)
    assert (
        len(document["scoped_component_implementations"]) ==
        CURRENT.SCOPED_IMPLEMENTATION_COUNT == 43)
    assert (
        len(document["activation_blockers"]) ==
        CURRENT.ACTIVATION_BLOCKER_COUNT == 4)
    assert (
        len(document["deferred_requirements"]) ==
        CURRENT.DEFERRED_REQUIREMENT_COUNT == 2)
    assert (
        len(document["open_requirements"]) ==
        CURRENT.OPEN_REQUIREMENT_COUNT == 29)
    assert document["identity_domain_registry"] == (
        CURRENT.IDENTITIES.open_default_current_identity_registry().
        artifact_reference)
    assert document["subject_artifact_registry"] == (
        CURRENT.SUBJECTS.open_default_current_subject_artifact_registry().
        artifact_reference)
    assert document["historical_source_chain_required_at_runtime"] is False
    assert document["callbacks_activated"] is False
    for field in (
            "scientific_authority", "admission_authority",
            "release_authority", "writer_authority", "product_authority",
            "migration_authority", "compatibility_authority"):
        assert getattr(capability, field) is False

    role = "additional_artifact_relation_validator"
    scope = "based_ring_equivalence_context_for_f_or_fr"
    implementation = capability.resolve_scoped_implementation(
        role, scope=scope)
    assert implementation["implementation_id"] == (
        "9b323af8d3b792cd5cc30568c9f10476fe1a40afdd4168155b16c6af37f36876")
    assert implementation["component"]["entrypoint"] == {
        "callable": "validate_additional_artifact_relation",
        "module": "based_ring_canonical_release_candidate",
    }
    assert capability.resolve_component_descriptor(role, scope=scope) == (
        implementation["component"])
    assert capability.validate_component_source(role, scope=scope) == (
        implementation)
    unscoped = capability.resolve_unscoped_component(
        "identity_domain_registry_validator")
    assert unscoped["component"]["entrypoint"] == {
        "callable": "validate_registry",
        "module": "identity_domain_registry_successor",
    }

    binding = capability.component_binding(role, scope=scope)
    assert capability.validate_component_binding(
        binding, role, scope=scope) == binding
    assert binding["payload"]["current_registry"] == (
        capability.artifact_reference)
    assert binding["payload"]["callbacks_activated"] is False
    assert binding["payload"]["released_authority"] is False
    assert binding["payload"]["product_authority"] is False

    detached = capability.resolve_scoped_implementation(role, scope=scope)
    detached["component"]["entrypoint"]["module"] = "changed"
    assert capability.resolve_scoped_implementation(
        role, scope=scope)["component"]["entrypoint"]["module"] == (
            "based_ring_canonical_release_candidate")
    detached_document = capability.document
    detached_document["scope_index"].pop()
    assert len(capability.scope_keys) == 57

    changed_binding = copy.deepcopy(binding)
    changed_binding["payload"]["scope"] = "changed"
    reject(
        lambda: capability.validate_component_binding(
            changed_binding, role, scope=scope),
        "a mutated current component binding")
    reject(
        lambda: capability.resolve_scoped_implementation(
            role, scope="unknown-scope"),
        "an unknown scope")
    reject(
        lambda: capability.resolve_scoped_implementation(
            "claim_record_validator", scope="unknown-scope"),
        "an open role")
    reject(
        lambda: capability.component_binding(
            "artifact_parser", scope="f_coordinates"),
        "a stale source-bound F descriptor")
    reject(
        lambda: capability.resolve_unscoped_component("unknown-role"),
        "an unknown unscoped role")
    reject(lambda: pickle.dumps(capability), "a serializable capability")
    reject(lambda: copy.copy(capability), "a copied capability")
    reject(lambda: copy.deepcopy(capability), "a deep-copied capability")
    reject(
        lambda: CURRENT.loads_current_validator_component_registry(
            "not-bytes"),
        "a non-byte direct artifact")
    reject(
        lambda: CURRENT.loads_current_validator_component_registry(
            capability.raw + b"\n"),
        "mutated direct artifact bytes")

    with tempfile.TemporaryDirectory() as directory:
        def write(name, raw):
            target = os.path.join(directory, name)
            with open(target, "xb") as handle:
                handle.write(raw)
            return target

        changed = capability.document
        changed["scope_index"].pop()
        reject(
            lambda: CURRENT.open_current_validator_component_registry(
                write("missing.json", CI.canonical_bytes(changed) + b"\n")),
            "one missing role/scope row")
        changed = capability.document
        changed["scope_index"].append(
            copy.deepcopy(changed["scope_index"][-1]))
        reject(
            lambda: CURRENT.open_current_validator_component_registry(
                write("duplicate.json", CI.canonical_bytes(changed) + b"\n")),
            "one duplicate role/scope row")
        linked = os.path.join(directory, "linked.json")
        os.symlink(CURRENT.DEFAULT_REGISTRY, linked)
        reject(
            lambda: CURRENT.open_current_validator_component_registry(linked),
            "a symbolic-link registry")

    _assert_no_predecessor_modules()
    print(
        "atlas_validator_component_current_candidate_test: one exact flat "
        "14-role/43-implementation/57-scope/4-unscoped/3-open artifact "
        "opens without numbered predecessors, source-validates a selected "
        "direct component without activating it, rejects one stale component "
        "plus mutation/omission/duplication/noncanonical/symlink inputs, and "
        "grants no downstream authority")


if __name__ == "__main__":
    main()
