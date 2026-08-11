"""Portable cross-language controls for the independent layer-80 receipt."""

import copy
import hashlib
import json
from pathlib import Path

import jsonschema

import canonical_identity as CI


HERE = Path(__file__).resolve().parent
RECEIPT_PATH = (
    HERE / "scalar_a1_release_independent_layer80_replay_v1_candidate.json")
SCHEMA_PATH = (
    HERE / "schemas" /
    "scalar_a1_release_independent_layer80_replay_v1_candidate.schema.json")
MANIFEST_PATH = (
    HERE /
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json")
REGISTRY_PATH = HERE / "scalar_a1_release_profile_registry_v1_candidate.json"

RECEIPT_TAG = "autotqft-scalar-a1-release-independent-layer80-replay@v1"
RECEIPT_ID = (
    "scalar-a1-release-independent-layer80-replay-sha256-"
    "84080e10c8b23428f74e9d3de444fdefde02a8ce5f478544a927917f841b3e48")

NEW_PROFILES = {
    "closed-artifact-profile-registry@v1-candidate",
    "closed-artifact-closure-manifest@v1-candidate",
    "spec@v3",
    "exact-runtime-attestation@v3",
    "scientific-category-release-route-manifest@v1-candidate",
    "scientific-category-release-assurance@v1-candidate",
    "scientific-category-release-membership@v2-candidate",
    "scientific-category-release-pair-disposition@v2-candidate",
    "scientific-category-release-selected-scope@v2-candidate",
    "scientific-category-release-scope-partition@v2-candidate",
}

EXPECTED_NEW_COUNTS = {
    "closed-artifact-profile-registry@v1-candidate": 2,
    "closed-artifact-closure-manifest@v1-candidate": 2,
    "spec@v3": 4,
    "exact-runtime-attestation@v3": 1,
    "scientific-category-release-route-manifest@v1-candidate": 4,
    "scientific-category-release-assurance@v1-candidate": 4,
    "scientific-category-release-membership@v2-candidate": 4,
    "scientific-category-release-pair-disposition@v2-candidate": 1,
    "scientific-category-release-selected-scope@v2-candidate": 1,
    "scientific-category-release-scope-partition@v2-candidate": 1,
}

EXPECTED_EXCLUDED = [
    "atlas-category-release-qualification-runtime@v1-candidate",
    "scientific-category-release-membership-proposal-origin-support@v1-candidate",
    "scientific-category-release-pair-assurance-qualification@v1-candidate",
    "scientific-category-release-partition-assurance-qualification@v1-candidate",
    "scientific-category-release-partition-origin-support-qualification@v1-candidate",
]

POSITIVE_EVIDENCE_FIELDS = (
    "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated",
    "fixed70_replay_consumed",
    "layer80_10_profiles_validated",
    "layer80_24_artifacts_validated",
    "layer80_3207_typed_occurrences_replayed",
    "embedded_layer70_and_terminal_registries_validated",
    "native_layer80_registry_recompiled",
    "two_route_source_closures_validated",
    "four_spec_v3_logical_roundtrips_reconstructed",
    "recorded_runtime_attestation_validated",
    "four_route_role_inventories_replayed",
    "four_candidate_assurance_joins_replayed",
    "four_pure_membership_propositions_replayed",
    "route_distinct_presentations_retained",
    "complete_scalar_r_pair_disposition_replayed",
    "supplied_two_member_scope_exactly_frozen",
    "supplied_scope_partition_replayed",
    "multiplicity_free_scope_enforced",
    "independent_layer80_implementation",
    "independent_layer80_execution_observed",
)

NO_AUTHORITY_FIELDS = (
    "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "assurance_qualification_established",
    "proposal_origin_support_established",
    "current_scope_established",
    "domain_cover_established",
    "census_established",
    "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established",
    "complete_terminal_profile_replay",
    "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "complete_execution_influence_closure",
    "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "portable_package_complete",
    "out_of_package_trust_selected",
    "fresh_release_replay_complete",
    "scientific_authority",
    "category_identity_authority",
    "equivalence_authority",
    "admission_authority",
    "current_view_authority",
    "released_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
    "genesis_authority",
)


def _load_exact(path, *, one_text_newline=False):
    raw = path.read_bytes()
    payload = raw
    if one_text_newline:
        assert raw.endswith(b"\n") and not raw.endswith(b"\n\n")
        payload = raw[:-1]
    document = CI.loads_exact_json(payload.decode("utf-8"))
    assert CI.canonical_bytes(document) == payload
    return document, raw


def _receipt_id(body):
    digest = hashlib.sha256(
        CI.canonical_bytes([RECEIPT_TAG, body])).hexdigest()
    return "scalar-a1-release-independent-layer80-replay-sha256-" + digest


def _occurrence_key(row):
    return (
        row["dependent_artifact_id"], row["occurrence"], row["role"],
        row["dependency_artifact_id"],
    )


def _assert_projection(receipt, manifest, registry):
    body = receipt["body"]
    profiles = body["layer_profiles"]
    assert profiles == sorted(set(profiles))
    terminal_profiles = {
        row["artifact_schema"] for row in registry["body"]["profiles"]}
    assert len(terminal_profiles) == 85
    assert NEW_PROFILES <= set(profiles)
    assert len(set(profiles) - NEW_PROFILES) == 70
    assert body["excluded_terminal_profiles"] == EXPECTED_EXCLUDED
    assert body["excluded_terminal_profiles"] == sorted(
        terminal_profiles - set(profiles))

    references = {
        row["artifact_id"]: row for row in manifest["body"]["artifact_index"]}
    expected_ids = sorted(
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] in profiles)
    assert body["layer_artifact_ids"] == expected_ids
    assert len(expected_ids) == body["layer_artifact_count"] == 1007
    assert {
        profile: sum(
            reference["artifact_schema"] == profile
            for reference in references.values())
        for profile in NEW_PROFILES
    } == EXPECTED_NEW_COUNTS

    expected_occurrences = sorted(
        (
            row["dependent_artifact_id"], row["occurrence"], row["role"],
            row["dependency_artifact_id"],
        )
        for row in manifest["body"]["dependency_occurrences"]
        if references[row["dependent_artifact_id"]]["artifact_schema"]
        in profiles)
    actual_occurrences = [
        _occurrence_key(row) for row in body["layer_dependency_occurrences"]]
    assert actual_occurrences == sorted(set(actual_occurrences))
    assert actual_occurrences == expected_occurrences
    assert len(actual_occurrences) == body["layer_occurrence_count"] == 6173

    new_occurrences = [
        row for row in expected_occurrences
        if references[row[0]]["artifact_schema"] in NEW_PROFILES]
    assert len(new_occurrences) == 3207


def _assert_schema_rejects(schema, receipt, field, value, label):
    mutated = copy.deepcopy(receipt)
    mutated["body"][field] = value
    mutated["receipt_id"] = _receipt_id(mutated["body"])
    try:
        jsonschema.validate(mutated, schema)
    except jsonschema.ValidationError:
        return
    raise AssertionError("schema accepted " + label)


def main():
    receipt, receipt_raw = _load_exact(RECEIPT_PATH)
    manifest, _ = _load_exact(MANIFEST_PATH, one_text_newline=True)
    registry, _ = _load_exact(REGISTRY_PATH, one_text_newline=True)
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    jsonschema.validate(receipt, schema)

    assert receipt_raw == CI.canonical_bytes(receipt)
    assert receipt["receipt_id"] == RECEIPT_ID
    assert receipt["receipt_id"] == _receipt_id(receipt["body"])
    body = receipt["body"]
    assert body["terminal_profile_count"] == 85
    assert body["layer_profile_count"] == 80
    assert body["excluded_terminal_profile_count"] == 5
    assert body["physical_artifact_count"] == 1015
    assert body["physical_occurrence_count"] == 6639
    assert all(body[field] is True for field in POSITIVE_EVIDENCE_FIELDS)
    assert all(body[field] is False for field in NO_AUTHORITY_FIELDS)
    _assert_projection(receipt, manifest, registry)

    _assert_schema_rejects(
        schema, receipt, "assurance_qualification_established", True,
        "unexecuted assurance qualification")
    _assert_schema_rejects(
        schema, receipt, "proposal_origin_support_established", True,
        "unexecuted proposal-origin support")
    _assert_schema_rejects(
        schema, receipt, "current_scope_established", True,
        "supplied finite scope promoted to current-scope closure")
    _assert_schema_rejects(
        schema, receipt, "category_uniqueness_established", True,
        "one selected-scope class promoted to global uniqueness")
    _assert_schema_rejects(
        schema, receipt, "scientific_authority", True,
        "candidate release basis promoted to scientific authority")
    _assert_schema_rejects(
        schema, receipt, "category_algebra_recomputed", True,
        "release-basis joins promoted to category-algebra recomputation")

    mutated = copy.deepcopy(receipt)
    mutated["body"]["layer_artifact_ids"][-1] = (
        mutated["body"]["layer_artifact_ids"][-2])
    mutated["receipt_id"] = _receipt_id(mutated["body"])
    try:
        jsonschema.validate(mutated, schema)
    except jsonschema.ValidationError:
        pass
    else:
        raise AssertionError("schema accepted a duplicate layer artifact ID")

    print(
        "scalar A1 independent layer-80 receipt: PASS "
        "(80 profiles, 1007 artifacts, 6173 occurrences, exact candidate "
        "release basis, supplied-scope partition, no qualification or authority)")


if __name__ == "__main__":
    main()
