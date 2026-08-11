"""Exact and adversarial controls for the 85-profile descriptor snapshot."""

import copy

import canonical_identity as CI
import scalar_a1_release_profile_registry_snapshot as SNAPSHOT
import scalar_a1_release_profile_registry_snapshot_independent as INDEPENDENT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document, raw = SNAPSHOT.load_registry()
    assert raw in {
        CI.canonical_bytes(document),
        CI.canonical_bytes(document) + b"\n",
    }
    graph = SNAPSHOT.authority_acceptance_profile_graph(document)
    assert graph["root_artifact_schemas"] == [
        SNAPSHOT.ROOT_ARTIFACT_SCHEMA]
    assert graph["reachable_profile_count"] == SNAPSHOT.PROFILE_COUNT
    assert len(graph["reachable_artifact_schemas"]) == SNAPSHOT.PROFILE_COUNT
    assert graph["all_registered_profiles_reachable"] is True
    assert graph["instance_occurrence_closure_established"] is False
    assert graph["validator_callback_binding_established"] is False
    assert graph["release_authority"] is False
    assert not any(
        "matrix" in schema.lower()
        for schema in graph["reachable_artifact_schemas"])
    independent = INDEPENDENT.replay(raw)
    assert independent["registry_id"] == SNAPSHOT.REGISTRY_ID
    assert independent["root_artifact_schema"] == (
        SNAPSHOT.ROOT_ARTIFACT_SCHEMA)
    assert independent["reachable_artifact_schemas"] == (
        graph["reachable_artifact_schemas"])
    assert independent["typed_dependency_edges"] == [
        (
            row["dependent_artifact_schema"], row["role"],
            row["dependency_artifact_schema"])
        for row in graph["typed_dependency_edges"]]
    assert independent["profile_count"] == SNAPSHOT.PROFILE_COUNT
    assert independent["validator_callback_binding_established"] is False
    assert independent["instance_occurrence_closure_established"] is False
    assert independent["release_authority"] is False

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _expect_rejected(
        lambda: SNAPSHOT.validate_registry(changed),
        "profile snapshot accepted scientific authority")

    changed = copy.deepcopy(document)
    changed["body"]["profiles"].pop()
    _expect_rejected(
        lambda: SNAPSHOT.validate_registry(changed),
        "profile snapshot accepted a missing profile")

    changed = copy.deepcopy(document)
    root = next(
        row for row in changed["body"]["profiles"]
        if row["artifact_schema"] == SNAPSHOT.ROOT_ARTIFACT_SCHEMA)
    root["dependency_rules"].pop()
    _expect_rejected(
        lambda: SNAPSHOT.authority_acceptance_profile_graph(changed),
        "profile snapshot accepted a missing typed dependency")

    _expect_rejected(
        lambda: SNAPSHOT.load_registry(require_released=True),
        "profile snapshot acquired released authority")

    changed_raw = raw.replace(
        b'"scientific_authority":false',
        b'"scientific_authority":true', 1)
    _expect_rejected(
        lambda: INDEPENDENT.replay(changed_raw),
        "independent replay accepted changed authority bytes")

    print(
        "scalar_a1_release_profile_registry_snapshot_test: one exact root "
        "reached all 85 profiles in both implementations with zero matrix "
        "profile and zero authority; missing profiles, edges, changed "
        "authority, and release requests failed closed")


if __name__ == "__main__":
    main()
