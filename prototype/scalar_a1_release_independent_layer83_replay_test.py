"""Portable cross-language controls for the independent layer-83 receipt."""

import copy
import hashlib
import json
from pathlib import Path

import jsonschema

import canonical_identity as CI


HERE = Path(__file__).resolve().parent
RECEIPT_PATH = (
    HERE / "scalar_a1_release_independent_layer83_replay_v1_candidate.json")
SCHEMA_PATH = (
    HERE / "schemas" /
    "scalar_a1_release_independent_layer83_replay_v1_candidate.schema.json")
MANIFEST_PATH = (
    HERE /
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json")
REGISTRY_PATH = HERE / "scalar_a1_release_profile_registry_v1_candidate.json"

RECEIPT_TAG = "autotqft-scalar-a1-release-independent-layer83-replay@v1"
RECEIPT_ID = (
    "scalar-a1-release-independent-layer83-replay-sha256-"
    "a03c72045f9e704f9fe9bb6b09f5123da39d69a90e4756feb52a859534fa75b2")

NEW_PROFILES = {
    "atlas-category-release-qualification-runtime@v1-candidate",
    "scientific-category-release-pair-assurance-qualification@v1-candidate",
    "scientific-category-release-partition-assurance-qualification@v1-candidate",
}
EXPECTED_NEW_COUNTS = {
    "atlas-category-release-qualification-runtime@v1-candidate": 1,
    "scientific-category-release-pair-assurance-qualification@v1-candidate": 1,
    "scientific-category-release-partition-assurance-qualification@v1-candidate": 1,
}
EXPECTED_EXCLUDED = [
    "scientific-category-release-membership-proposal-origin-support@v1-candidate",
    "scientific-category-release-partition-origin-support-qualification@v1-candidate",
]

POSITIVE_EVIDENCE_FIELDS = (
    "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated",
    "fixed80_replay_consumed",
    "layer83_3_profiles_validated",
    "layer83_3_artifacts_validated",
    "layer83_406_typed_occurrences_replayed",
    "native_layer83_registry_recompiled",
    "qualification_runtime_content_address_replayed",
    "qualification_runtime_388_selected_sources_rebound",
    "qualification_runtime_root_documents_replayed",
    "candidate_pair_assurance_coverage_replayed",
    "candidate_partition_assurance_coverage_replayed",
    "every_pair_and_scope_membership_assurance_covered",
    "every_partition_pair_proof_qualification_covered",
    "complete_membership_claim_matching_enforced",
    "pure_layer80_claim_identities_unchanged",
    "independent_layer83_implementation",
    "independent_layer83_execution_observed",
)

NO_AUTHORITY_FIELDS = (
    "repository_source_inventory_independently_reconstructed",
    "complete_execution_influence_closure",
    "exact_source_byte_closure",
    "fresh_release_assurance_consumed",
    "released_assurance_qualification_established",
    "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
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
    return "scalar-a1-release-independent-layer83-replay-sha256-" + digest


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
    assert len(set(profiles) - NEW_PROFILES) == 80
    assert body["excluded_terminal_profiles"] == EXPECTED_EXCLUDED
    assert body["excluded_terminal_profiles"] == sorted(
        terminal_profiles - set(profiles))

    references = {
        row["artifact_id"]: row for row in manifest["body"]["artifact_index"]}
    expected_ids = sorted(
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] in profiles)
    assert body["layer_artifact_ids"] == expected_ids
    assert len(expected_ids) == body["layer_artifact_count"] == 1010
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
    assert len(actual_occurrences) == body["layer_occurrence_count"] == 6579

    new_occurrences = [
        row for row in expected_occurrences
        if references[row[0]]["artifact_schema"] in NEW_PROFILES]
    assert len(new_occurrences) == 406
    role_counts = {}
    for dependent, _occurrence, role, _target in new_occurrences:
        schema = references[dependent]["artifact_schema"]
        role_counts[(schema, role)] = role_counts.get((schema, role), 0) + 1
    assert role_counts == {
        ("atlas-category-release-qualification-runtime@v1-candidate",
         "base_runtime_source"): 1,
        ("atlas-category-release-qualification-runtime@v1-candidate",
         "effective_component_registry"): 1,
        ("atlas-category-release-qualification-runtime@v1-candidate",
         "qualification_identity_registry"): 1,
        ("atlas-category-release-qualification-runtime@v1-candidate",
         "runtime_source_artifact"): 388,
        ("scientific-category-release-pair-assurance-qualification@v1-candidate",
         "matching_release_assurance"): 2,
        ("scientific-category-release-pair-assurance-qualification@v1-candidate",
         "qualification_runtime_root"): 1,
        ("scientific-category-release-pair-assurance-qualification@v1-candidate",
         "qualified_membership"): 2,
        ("scientific-category-release-pair-assurance-qualification@v1-candidate",
         "qualified_pair_claim"): 1,
        ("scientific-category-release-partition-assurance-qualification@v1-candidate",
         "matching_release_assurance"): 2,
        ("scientific-category-release-partition-assurance-qualification@v1-candidate",
         "pair_assurance_qualification"): 1,
        ("scientific-category-release-partition-assurance-qualification@v1-candidate",
         "qualification_runtime_root"): 1,
        ("scientific-category-release-partition-assurance-qualification@v1-candidate",
         "qualified_membership"): 2,
        ("scientific-category-release-partition-assurance-qualification@v1-candidate",
         "qualified_pair_disposition"): 1,
        ("scientific-category-release-partition-assurance-qualification@v1-candidate",
         "qualified_partition_claim"): 1,
        ("scientific-category-release-partition-assurance-qualification@v1-candidate",
         "qualified_selected_scope"): 1,
    }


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
    assert body["layer_profile_count"] == 83
    assert body["excluded_terminal_profile_count"] == 2
    assert body["physical_artifact_count"] == 1015
    assert body["physical_occurrence_count"] == 6639
    assert all(body[field] is True for field in POSITIVE_EVIDENCE_FIELDS)
    assert all(body[field] is False for field in NO_AUTHORITY_FIELDS)
    _assert_projection(receipt, manifest, registry)

    for field, label in (
            ("repository_source_inventory_independently_reconstructed",
             "selected source rows promoted to independently complete inventory"),
            ("fresh_release_assurance_consumed",
             "archived candidate assurance promoted to fresh release evidence"),
            ("released_assurance_qualification_established",
             "candidate coverage promoted to released qualification"),
            ("proposal_origin_support_established",
             "unreplayed proposal-origin support"),
            ("complete_terminal_profile_replay",
             "83-profile projection promoted to all 85 profiles"),
            ("scientific_authority",
             "candidate support coverage promoted to scientific authority")):
        _assert_schema_rejects(schema, receipt, field, True, label)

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
        "scalar A1 independent layer-83 receipt: PASS "
        "(83 profiles, 1010 artifacts, 6579 occurrences, exact candidate "
        "assurance coverage, no fresh release or authority)")


if __name__ == "__main__":
    main()
