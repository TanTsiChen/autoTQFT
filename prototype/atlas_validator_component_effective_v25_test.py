"""Adversarial controls for the ADR-0042 qualification component."""

import copy

import atlas_validator_component_effective_v24 as BASE
import atlas_validator_component_effective_v25 as EFFECTIVE
import atlas_validator_component_registry_v25 as OVERLAY
import solver_verifier_category_v2_release_qualification_candidate as QUAL
import solver_verifier_category_v2_release_qualification_profile_registry as PROFILES


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError(
        "invalid assurance-qualification component accepted: " + label)


def main():
    base, _raw = BASE.load_registry(
        expected_semantic_sha256=BASE.REGISTRY_SEMANTIC_SHA256)
    overlay, _raw = OVERLAY.load_registry(
        expected_semantic_sha256=OVERLAY.REGISTRY_SEMANTIC_SHA256)
    effective, _raw = EFFECTIVE.load_registry(
        expected_semantic_sha256=EFFECTIVE.REGISTRY_SEMANTIC_SHA256)
    assert OVERLAY.registry_semantic_sha256() == (
        OVERLAY.REGISTRY_SEMANTIC_SHA256)
    assert EFFECTIVE.registry_semantic_sha256() == (
        EFFECTIVE.REGISTRY_SEMANTIC_SHA256)
    assert overlay["product_authority"] is False
    assert effective["product_authority"] is False
    assert effective["global_role_completion_claimed"] is False
    assert effective["source_registry_closure"][:-1] == (
        base["source_registry_closure"])
    assert effective["source_registry_closure"][-1] == {
        "schema": overlay["schema"],
        "registry_version": overlay["registry_version"],
        "semantic_sha256": OVERLAY.REGISTRY_SEMANTIC_SHA256,
    }
    discharged = OVERLAY._DISCHARGED_BLOCKER
    assert discharged in base["open_requirements"]
    assert discharged not in effective["open_requirements"]
    assert discharged not in effective["activation_blockers"]
    for requirement in OVERLAY._RELEASE_BLOCKERS:
        assert requirement in effective["open_requirements"]
        assert requirement in effective["activation_blockers"]
    for requirement in OVERLAY._DEFERRED_REQUIREMENTS:
        assert requirement in effective["open_requirements"]
        assert requirement in effective["deferred_requirements"]
        assert requirement not in effective["activation_blockers"]

    component = overlay["supplemental_components"][0]
    for required in (
        "prototype/identity_domain_registry_artifact_v18_candidate.json",
        "prototype/solver_verifier_category_v2_release_qualification_candidate.py",
        "prototype/solver_verifier_category_v2_release_qualification_profile_registry.py",
        "prototype/solver_verifier_category_v2_release_qualification_runtime_record.py",
        "prototype/schemas/"
        "scientific_category_v2_release_qualification_v1_candidate.schema.json",
    ):
        assert required in component["dependency_paths"]

    compiler = EFFECTIVE.resolve_component(
        OVERLAY.ROLE, scope=OVERLAY.SCOPE, registry=effective)
    assert compiler is (
        PROFILES.compile_category_v2_release_qualification_profile_registry_candidate)
    registry = compiler()
    assert registry.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    assert len(registry.document["body"]["profiles"]) == 83
    assert QUAL.QUALIFICATION_RUNTIME_SCHEMA in registry._profiles
    assert QUAL.PAIR_QUALIFICATION_SCHEMA in registry._profiles
    assert QUAL.PARTITION_QUALIFICATION_SCHEMA in registry._profiles

    binding = EFFECTIVE.component_binding(
        OVERLAY.ROLE, scope=OVERLAY.SCOPE, registry=effective)
    EFFECTIVE.validate_component_binding(
        binding, OVERLAY.ROLE, scope=OVERLAY.SCOPE, registry=effective)
    assert binding["payload"]["released_authority"] is False
    assert binding["payload"]["product_authority"] is False

    rejects(
        lambda: OVERLAY.load_registry(require_released=True),
        "released overlay authority")
    rejects(
        lambda: EFFECTIVE.load_registry(require_released=True),
        "released effective authority")
    rejects(
        lambda: EFFECTIVE.resolve_component(
            OVERLAY.ROLE, scope="another-scope", registry=effective),
        "scope substitution")
    changed = copy.deepcopy(effective)
    changed["open_requirements"].append(discharged)
    rejects(
        lambda: EFFECTIVE.validate_registry(changed),
        "restored discharged qualification blocker")
    changed = copy.deepcopy(effective)
    changed["open_requirements"].remove(
        "current_byte_scalar_a1_release_vertical_qualification")
    rejects(
        lambda: EFFECTIVE.validate_registry(changed),
        "hidden current-byte qualification blocker")
    changed = copy.deepcopy(overlay)
    changed["release_blockers"].remove(
        "fresh_process_scalar_a1_release_assurance")
    rejects(
        lambda: OVERLAY.validate_registry(changed),
        "hidden fresh-process assurance blocker")

    print(
        "atlas_validator_component_effective_v25_test: exact 83-profile "
        "qualification compiler, immutable v24 predecessor, one explicitly "
        "discharged blocker, remaining blockers, and no authority passed")


if __name__ == "__main__":
    main()
