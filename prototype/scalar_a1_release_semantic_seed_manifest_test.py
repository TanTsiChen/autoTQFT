"""Adversarial controls for the reviewed scalar/A1 semantic seed."""

import copy

import scalar_a1_release_semantic_seed_manifest as SEED
import solver_verifier_category_v2_release_candidate as RELEASE


def _assert_scientific_constant_differential(document):
    body = document["body"]
    if [row["route"] for row in body["accepted_routes"]] != sorted(
            RELEASE.SUPPORTED_ROUTES):
        raise RuntimeError(
            "semantic seed routes differ from the release implementation")
    profiles = {row["category_level"]: row
                for row in body["accepted_identity_profiles"]}
    for level, descriptor_name in (("F", "math_f"), ("R", "math_r")):
        descriptor = RELEASE._PROFILE_DESCRIPTORS[descriptor_name]
        if (
                profiles[level]["categorical_profile"] !=
                    RELEASE._CATEGORICAL_PROFILES[level] or
                profiles[level]["identity_profile"] !=
                    descriptor["identity_profile"] or
                profiles[level]["equivalence_ruleset"] !=
                    RELEASE._MATHEMATICAL_RULESETS[level]):
            raise RuntimeError(
                "semantic seed identity profile differs from release code")
    seeded_roles = {
        row["category_level"]: row["roles"]
        for row in body["release_role_requirements"]}
    for level in ("F", "R"):
        implementation_roles = [{
            key: value for key, value in row.items() if key != "schema"
        } for row in RELEASE._role_schema(level)]
        if seeded_roles[level] != implementation_roles:
            raise RuntimeError(
                "semantic seed route roles differ from release code")


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document, _raw = SEED.load_manifest()
    _assert_scientific_constant_differential(document)
    body = document["body"]
    assert body["accepted_decision_handles"] == ["CAT-V2-2", "SCA1-RU-A"]
    assert [row["route"] for row in body["accepted_routes"]] == [
        "a1_symmetry", "scalar_category"]
    assert all(row["category_levels"] == ["F", "R"]
               for row in body["accepted_routes"])
    assert [row["category_level"]
            for row in body["accepted_identity_profiles"]] == ["F", "R"]
    assert body["complete_n_eligibility"] == {
        "complete_exact_fusion_tensor_required": True,
        "multiplicity_free_predicate": (
            "for-every-ordered-triple-n_ab_c-is-zero-or-one"),
        "route_label_is_not_eligibility_evidence": True,
        "rank_or_resource_threshold_selected": False,
    }
    assert body["required_mechanical_closures"] == [
        "artifact-and-typed-occurrence-closure",
        "authority-acceptance-graph",
        "exact-source-byte-closure",
        "execution-influence-graph",
    ]
    assert len(body["release_role_requirements"][0]["roles"]) == 15
    assert len(body["release_role_requirements"][1]["roles"]) == 16
    assert body["human_semantic_seed_inventory_complete"] is True
    assert body["mechanical_closures_established"] is False
    assert body["immutable_roots_established"] is False
    assert body["fresh_release_replay_established"] is False
    for field in SEED._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    changed = copy.deepcopy(document)
    changed["body"]["accepted_routes"].pop()
    _expect_rejected(
        lambda: SEED.validate_document(changed),
        "semantic seed accepted a missing scientific route")
    changed = copy.deepcopy(document)
    changed["body"]["complete_n_eligibility"][
        "rank_or_resource_threshold_selected"] = True
    _expect_rejected(
        lambda: SEED.validate_document(changed),
        "semantic seed accepted a rank or resource threshold")
    changed = copy.deepcopy(document)
    changed["body"]["release_role_requirements"][1]["roles"].pop()
    _expect_rejected(
        lambda: SEED.validate_document(changed),
        "semantic seed accepted a missing R route role")
    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _expect_rejected(
        lambda: SEED.validate_document(changed),
        "semantic seed acquired scientific authority")
    _expect_rejected(
        lambda: SEED.load_manifest(require_released=True),
        "semantic seed acquired released authority")

    print(
        "scalar_a1_release_semantic_seed_manifest_test: the reviewed two-route "
        "F/R proposition, complete-N multiplicity-free eligibility, exact "
        "identity profiles, three-stage adapter surface, 15/16 route roles, "
        "four mechanical closures, deferred claim classes, and no-threshold/"
        "no-authority boundary are exact")


if __name__ == "__main__":
    main()
