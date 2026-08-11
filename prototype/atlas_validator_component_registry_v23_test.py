"""Adversarial controls for the source-bound category-v2 component registry."""

import copy

import jsonschema

import atlas_validator_component_registry_v23 as REGISTRY
import canonical_identity as CI
import solver_verifier_category_v2_profile_registry as PROFILES


def rejects(action, label):
    try:
        action()
    except (ValueError, RuntimeError, jsonschema.ValidationError):
        return
    raise AssertionError(
        "invalid category-v2 component registry accepted: " + label)


def main():
    document, raw = REGISTRY.load_registry(
        expected_semantic_sha256=REGISTRY.REGISTRY_SEMANTIC_SHA256)
    assert REGISTRY.registry_semantic_sha256() == (
        REGISTRY.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["activation"] == "release-candidate"
    assert document["authority"] == (
        "component_resolution_only_no_verdict_no_writer")
    assert document["product_authority"] is False
    assert document["base_registry"]["semantic_sha256"] == (
        REGISTRY.BASE_SEMANTIC_SHA256)
    assert document["partially_implemented_roles"] == [REGISTRY.ROLE]

    row = document["supplemental_components"][0]
    assert row["role"] == REGISTRY.ROLE
    assert row["entrypoint"] == {
        "module": "solver_verifier_category_v2_profile_registry",
        "callable": "compile_category_v2_profile_registry_candidate",
    }
    assert row["supported_scopes"] == [REGISTRY.SCOPE]
    assert row["unsupported_scope_semantics"] == "fail_closed"
    assert len(row["dependency_paths"]) == len(set(row["dependency_paths"]))
    assert set(row["dependency_paths"]) == {
        item["path"] for item in document["dependency_blobs"]
    }
    assert {
        "prototype/identity_domain_registry_artifact_v16_candidate.json",
        "prototype/solver_verifier_category_v2_candidate.py",
        "prototype/solver_verifier_category_v2_profile_registry.py",
        "prototype/solver_verifier_category_v2_scalar_a1_adapter.py",
        "prototype/solver_verifier_category_v2_sp2_pair_adapter.py",
        "prototype/solver_verifier_category_v2_matrix_pair_adapter.py",
        "prototype/jl/matrix_equivalence_driver.jl",
        "prototype/jl/matrix_equivalence_replay_driver.jl",
        "prototype/jl/src/MatrixEquivalence.jl",
        "prototype/jl/src/MatrixEquivalencePersistedReplay.jl",
        "prototype/jl/src/MatrixGaugeWitnessDualBasis.jl",
    } <= set(row["dependency_paths"])
    assert document["release_blockers"] == list(REGISTRY._RELEASE_BLOCKERS)

    compiler = REGISTRY.resolve_component(
        REGISTRY.ROLE, scope=REGISTRY.SCOPE, registry=document)
    assert compiler is PROFILES.compile_category_v2_profile_registry_candidate
    compiled = compiler()
    assert compiled.document["registry_id"] == (
        PROFILES.COMBINED_PROFILE_REGISTRY_ID)
    profile_rows = compiled.document["body"]["profiles"]
    assert len(profile_rows) == PROFILES.COMBINED_PROFILE_COUNT == 81
    assert len({row["artifact_schema"] for row in profile_rows}) == 81

    rejects(
        lambda: REGISTRY.load_registry(require_released=True),
        "released authority",
    )
    rejects(
        lambda: REGISTRY.resolve_component(
            REGISTRY.ROLE, scope="another-scope", registry=document),
        "scope substitution",
    )
    changed = copy.deepcopy(document)
    changed["product_authority"] = True
    rejects(lambda: REGISTRY.validate_registry(changed), "product authority")
    changed = copy.deepcopy(document)
    changed["base_registry"]["semantic_sha256"] = "0" * 64
    rejects(lambda: REGISTRY.validate_registry(changed), "base registry drift")
    changed = copy.deepcopy(document)
    changed["supplemental_components"][0]["dependency_paths"].pop()
    rejects(lambda: REGISTRY.validate_registry(changed), "source closure weakened")
    changed = copy.deepcopy(document)
    changed["release_blockers"].remove(
        "released_matrix_pair_independent_assurance")
    rejects(
        lambda: REGISTRY.validate_registry(changed),
        "hidden matrix independent-assurance blocker",
    )
    changed = copy.deepcopy(document)
    changed["supplemental_components"][0]["semantic_contract"] = (
        "category-v2-profile-compilation-is-scientific-admission")
    rejects(
        lambda: REGISTRY.validate_registry(changed),
        "changed scientific contract",
    )

    print(
        "atlas_validator_component_registry_v23_test: immutable v22 base, "
        "exact source-bound 81-profile category-v2 compiler, canonical "
        "registry bytes, fixed scope, explicit matrix/release blockers, "
        "adversarial source/base/authority controls, and no scientific/"
        "released/writer/product authority passed"
    )


if __name__ == "__main__":
    main()
