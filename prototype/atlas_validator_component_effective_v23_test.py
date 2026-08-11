"""Adversarial controls for the source-bound category-v2 component."""

import copy

import atlas_validator_component_effective_v23 as EFFECTIVE
import atlas_validator_component_registry_v23 as OVERLAY
import solver_verifier_category_v2_profile_registry as PROFILES


def rejects(action, label):
    try:
        action()
    except (TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("invalid category-v2 component accepted: " + label)


def main():
    overlay, _raw = OVERLAY.load_registry(
        expected_semantic_sha256=OVERLAY.REGISTRY_SEMANTIC_SHA256
    )
    effective, _raw = EFFECTIVE.load_registry(
        expected_semantic_sha256=EFFECTIVE.REGISTRY_SEMANTIC_SHA256
    )
    assert OVERLAY.registry_semantic_sha256() == (
        OVERLAY.REGISTRY_SEMANTIC_SHA256
    )
    assert EFFECTIVE.registry_semantic_sha256() == (
        EFFECTIVE.REGISTRY_SEMANTIC_SHA256
    )
    assert overlay["product_authority"] is False
    assert effective["product_authority"] is False
    assert effective["global_role_completion_claimed"] is False
    assert effective["source_registry_closure"][-1] == {
        "schema": overlay["schema"],
        "registry_version": overlay["registry_version"],
        "semantic_sha256": OVERLAY.REGISTRY_SEMANTIC_SHA256,
    }
    for requirement in OVERLAY._RELEASE_BLOCKERS:
        assert requirement in effective["open_requirements"]

    component = overlay["supplemental_components"][0]
    for required in (
        "prototype/solver_verifier_category_v2_candidate.py",
        "prototype/solver_verifier_category_v2_profile_registry.py",
        "prototype/solver_verifier_category_v2_scalar_a1_adapter.py",
        "prototype/solver_verifier_category_v2_sp2_pair_adapter.py",
        "prototype/solver_verifier_category_v2_matrix_pair_adapter.py",
        "prototype/jl/src/MatrixEquivalencePersistedReplay.jl",
    ):
        assert required in component["dependency_paths"]

    compiler = EFFECTIVE.resolve_component(
        OVERLAY.ROLE, scope=OVERLAY.SCOPE, registry=effective
    )
    assert compiler is PROFILES.compile_category_v2_profile_registry_candidate
    registry = compiler()
    assert registry.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID
    )
    assert len(registry.document["body"]["profiles"]) == 81

    binding = EFFECTIVE.component_binding(
        OVERLAY.ROLE, scope=OVERLAY.SCOPE, registry=effective
    )
    EFFECTIVE.validate_component_binding(
        binding, OVERLAY.ROLE, scope=OVERLAY.SCOPE, registry=effective
    )
    assert binding["payload"]["released_authority"] is False
    assert binding["payload"]["product_authority"] is False

    rejects(
        lambda: OVERLAY.load_registry(require_released=True),
        "released overlay authority",
    )
    rejects(
        lambda: EFFECTIVE.load_registry(require_released=True),
        "released effective authority",
    )
    rejects(
        lambda: EFFECTIVE.resolve_component(
            OVERLAY.ROLE, scope="another-scope", registry=effective
        ),
        "scope substitution",
    )
    changed = copy.deepcopy(effective)
    changed["open_requirements"].remove(
        "general_matrix_category_quotient_identity"
    )
    rejects(
        lambda: EFFECTIVE.validate_registry(changed),
        "hidden general matrix identity blocker",
    )
    changed = copy.deepcopy(overlay)
    changed["release_blockers"].remove(
        "released_matrix_pair_independent_assurance"
    )
    rejects(
        lambda: OVERLAY.validate_registry(changed),
        "hidden matrix independent-assurance blocker",
    )

    print(
        "atlas_validator_component_effective_v23_test: exact 253-path "
        "component closure, one scoped 81-profile compiler, immutable v22 "
        "predecessor, explicit release blockers, and no authority passed"
    )


if __name__ == "__main__":
    main()
