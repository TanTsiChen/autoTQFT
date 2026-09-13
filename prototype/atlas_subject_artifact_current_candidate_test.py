"""Focused controls for the complete flat current subject/artifact registry."""

import copy
import hashlib
import os
import sys
import tempfile

import atlas_subject_artifact_current_candidate as CURRENT
from autotqft.evidence import exact_json as CI
import solver_verifier_contract as CONTRACT


def reject(action, label, expected=(TypeError, ValueError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("current subject/artifact registry accepted " + label)


def main():
    assert not any(
        name.startswith("atlas_subject_artifact_registry_v") or
        name.startswith("identity_domain_registry_artifact_v")
        for name in sys.modules)
    capability = CURRENT.open_default_current_subject_artifact_registry()
    assert CURRENT.open_default_current_subject_artifact_registry() is capability
    assert len(capability.artifact_binding_ids) == \
        CURRENT.ARTIFACT_BINDING_COUNT == 8
    assert capability.artifact_binding_ids == CURRENT.EXPECTED_ARTIFACT_IDS
    assert len(capability.subject_binding_ids) == \
        CURRENT.SUBJECT_BINDING_COUNT == 10
    assert capability.subject_binding_ids == CURRENT.EXPECTED_SUBJECT_IDS
    assert len(capability.profile_policy_ids) == CURRENT.PROFILE_POLICY_COUNT == 9
    assert capability.profile_policy_ids == CURRENT.EXPECTED_POLICY_IDS
    assert len(capability.legacy_compatibility_dispositions) == \
        CURRENT.LEGACY_DISPOSITION_COUNT == 5
    assert len(capability.open_requirements) == CURRENT.OPEN_REQUIREMENT_COUNT == 21
    assert capability.registry_sha256 == CURRENT.REGISTRY_SHA256
    assert hashlib.sha256(capability.raw).hexdigest() == CURRENT.REGISTRY_SHA256
    assert CURRENT.loads_current_subject_artifact_registry(
        capability.raw) == capability.document
    assert capability.identity_domain_registry == capability.document[
        "identity_domain_registry"]
    assert capability.artifact_reference == CONTRACT.artifact_reference(
        CURRENT.ARTIFACT_ID_PREFIX + CURRENT.REGISTRY_SHA256,
        CURRENT.SCHEMA, capability.raw, media_type="application/json")
    for field in (
            "scientific_authority", "admission_authority",
            "release_authority", "writer_authority", "product_authority",
            "migration_authority", "compatibility_authority"):
        assert getattr(capability, field) is False

    assert capability.resolve_artifact_binding("n_coordinates")["id"] == (
        "n_coordinates")
    assert capability.resolve_artifact_record_identity_profile(
        "n_coordinates")["identity_profile"] == (
            "complete-n-logical-coordinate-presentation@v2")
    assert capability.resolve_subject_binding("fusion_parent")[
        "parent_extractors"][0]["parent_kind"] == "based_ring"
    assert capability.resolve_subject_default_artifacts("fusion_parent") == (
        "f_coordinates",)
    assert capability.effective_profile_artifact_roles_for_value(
        "fusion_category", True) == (
            ("subject_coordinates", "f_coordinates"),)
    assert capability.effective_profile_artifact_roles_for_value(
        "unitary_modular_tensor_category", False) == (
            ("subject_coordinates", "balanced_coordinates"),)
    assert capability.effective_profile_artifact_roles_for_value(
        "unitary_modular_tensor_category", True) == (
            ("subject_coordinates", "balanced_coordinates"),
            ("compatible_unitary_witness", "compatible_unitary_metric"),
        )
    assert all(
        row["status"].startswith("compatibility_only_")
        for row in capability.legacy_compatibility_dispositions)

    artifact = capability.resolve_artifact_binding("n_coordinates")
    artifact["id"] = "changed"
    assert capability.resolve_artifact_binding("n_coordinates")["id"] == (
        "n_coordinates")
    detached = capability.document
    detached["artifact_bindings"].pop()
    detached["subject_bindings"].pop()
    detached["open_requirements"].pop()
    assert len(capability.artifact_binding_ids) == 8
    assert len(capability.subject_binding_ids) == 10
    assert len(capability.open_requirements) == 21

    reject(
        lambda: capability.resolve_artifact_binding("unknown-binding"),
        "an unknown artifact binding")
    reject(
        lambda: capability.resolve_subject_binding("unknown-subject"),
        "an unknown subject binding")
    reject(
        lambda: capability.effective_profile_artifact_roles_for_value(
            "fusion_category", 1),
        "a non-Boolean categorical value")
    assert copy.copy(capability).resolve_artifact_binding("f_coordinates") == capability.resolve_artifact_binding("f_coordinates")
    assert CURRENT.ValidatedCurrentSubjectArtifactRegistry(capability.raw).document == capability.document
    reject(lambda: CURRENT.ValidatedCurrentSubjectArtifactRegistry(capability.raw + b"\n"),
           "unchecked registry construction")
    reject(
        lambda: CURRENT.loads_current_subject_artifact_registry("not-bytes"),
        "a non-byte direct artifact")
    reject(
        lambda: CURRENT.loads_current_subject_artifact_registry(
            capability.raw + b"\n"),
        "mutated direct artifact bytes")

    with tempfile.TemporaryDirectory() as directory:
        def write(name, raw):
            target = os.path.join(directory, name)
            with open(target, "xb") as handle:
                handle.write(raw)
            return target

        changed = capability.document
        changed["artifact_bindings"].pop()
        reject(
            lambda: CURRENT.open_current_subject_artifact_registry(
                write("missing.json", CI.canonical_bytes(changed) + b"\n")),
            "one missing artifact binding")
        changed = capability.document
        changed["subject_bindings"].append(
            copy.deepcopy(changed["subject_bindings"][-1]))
        reject(
            lambda: CURRENT.open_current_subject_artifact_registry(
                write("duplicate.json", CI.canonical_bytes(changed) + b"\n")),
            "one duplicate subject binding")
        linked = os.path.join(directory, "linked.json")
        os.symlink(CURRENT.DEFAULT_REGISTRY, linked)
        reject(
            lambda: CURRENT.open_current_subject_artifact_registry(linked),
            "a symbolic-link registry")
        assert (
            CURRENT.open_default_current_subject_artifact_registry()
            is capability)

    assert not any(
        name.startswith("atlas_subject_artifact_registry_v") or
        name.startswith("identity_domain_registry_artifact_v")
        for name in sys.modules)
    print(
        "atlas_subject_artifact_current_candidate_test: one exact flat "
        "8-artifact/8-record/10-subject/10-default/9-policy/5-legacy/"
        "21-open-requirement artifact opens without subject or numbered "
        "identity predecessors, resolves detached complete current semantics, "
        "rejects mutation/omission/duplication/noncanonical/symlink inputs, "
        "and grants no downstream or compatibility authority")


if __name__ == "__main__":
    main()
