"""Portable cross-language controls for the independent layer-85 receipt."""

import copy
import hashlib
import json
from pathlib import Path

import jsonschema

import canonical_identity as CI


HERE = Path(__file__).resolve().parent
RECEIPT_PATH = (
    HERE / "scalar_a1_release_independent_layer85_replay_v1_candidate.json")
SCHEMA_PATH = (
    HERE / "schemas" /
    "scalar_a1_release_independent_layer85_replay_v1_candidate.schema.json")
MANIFEST_PATH = (
    HERE /
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json")
REGISTRY_PATH = HERE / "scalar_a1_release_profile_registry_v1_candidate.json"

RECEIPT_TAG = "autotqft-scalar-a1-release-independent-layer85-replay@v1"
RECEIPT_ID = (
    "scalar-a1-release-independent-layer85-replay-sha256-"
    "7c5b4299a30b99fbc46a735293b3b6e40a14701682901174c7bf27c388411e6c")

NEW_PROFILES = {
    "scientific-category-release-membership-proposal-origin-support@v1-candidate",
    "scientific-category-release-partition-origin-support-qualification@v1-candidate",
}
EXPECTED_NEW_COUNTS = {
    "scientific-category-release-membership-proposal-origin-support@v1-candidate": 4,
    "scientific-category-release-partition-origin-support-qualification@v1-candidate": 1,
}

POSITIVE_EVIDENCE_FIELDS = (
    "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated",
    "fixed83_replay_consumed",
    "layer85_2_profiles_validated",
    "layer85_5_artifacts_validated",
    "layer85_60_typed_occurrences_replayed",
    "native_terminal_registry_validated",
    "four_membership_origin_support_records_replayed",
    "two_route_source_closures_rebound",
    "complete_route_bundle_origin_ownership_replayed",
    "selected_proposal_owner_projections_exactly_matched",
    "membership_assurance_route_joins_replayed",
    "presentation_evidence_selected_proposal_joins_replayed",
    "qualified_origin_obligations_reconstructed",
    "exact_partition_origin_support_cover_replayed",
    "independent_projection_replay_established",
    "candidate_proposal_origin_support_established",
    "operational_provenance_only",
    "complete_terminal_profile_projection_replayed",
    "complete_terminal_profile_replay",
)

NO_AUTHORITY_FIELDS = (
    "scientific_construction_claim_established",
    "released_origin_support_established",
    "category_algebra_recomputed",
    "multiplicity_bearing_equivalence_v2_established",
    "repository_source_inventory_independently_reconstructed",
    "complete_execution_influence_closure",
    "exact_source_byte_closure",
    "complete_artifact_occurrence_release_closure",
    "independent_full_release_closure",
    "complete_authority_acceptance_closure",
    "portable_package_complete",
    "out_of_package_trust_selected",
    "fresh_release_replay_complete",
    "current_scope_established",
    "domain_cover_established",
    "census_established",
    "novelty_established",
    "category_uniqueness_established",
    "released_category_identity_membership_established",
    "current_canon_membership_established",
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
    return "scalar-a1-release-independent-layer85-replay-sha256-" + digest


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
    assert set(profiles) == terminal_profiles
    assert body["excluded_terminal_profiles"] == []

    references = {
        row["artifact_id"]: row for row in manifest["body"]["artifact_index"]}
    expected_ids = sorted(references)
    assert body["layer_artifact_ids"] == expected_ids
    assert len(expected_ids) == body["layer_artifact_count"] == 1015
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
    )
    actual_occurrences = [
        _occurrence_key(row) for row in body["layer_dependency_occurrences"]]
    assert actual_occurrences == sorted(set(actual_occurrences))
    assert actual_occurrences == expected_occurrences
    assert len(actual_occurrences) == body["layer_occurrence_count"] == 6639

    new_occurrences = [
        row for row in expected_occurrences
        if references[row[0]]["artifact_schema"] in NEW_PROFILES]
    assert len(new_occurrences) == 60
    role_counts = {}
    for dependent, _occurrence, role, _target in new_occurrences:
        schema = references[dependent]["artifact_schema"]
        role_counts[(schema, role)] = role_counts.get((schema, role), 0) + 1
    membership = (
        "scientific-category-release-membership-proposal-origin-support@v1-candidate")
    partition = (
        "scientific-category-release-partition-origin-support-qualification@v1-candidate")
    assert role_counts == {
        (membership, "candidate_membership_receipt"): 4,
        (membership, "independent_c7_replay"): 4,
        (membership, "matching_release_assurance"): 4,
        (membership, "origin_support_route_manifest"): 4,
        (membership, "origin_support_source_manifest"): 4,
        (membership, "origin_supported_membership"): 4,
        (membership, "presentation_evidence"): 4,
        (membership, "proposal_bundle"): 4,
        (membership, "proposal_route_root"): 4,
        (membership, "selected_proposal"): 4,
        (membership, "selected_proposal_origin"): 4,
        (partition, "matching_release_assurance"): 4,
        (partition, "membership_origin_support"): 4,
        (partition, "origin_support_runtime_root"): 1,
        (partition, "origin_supported_membership"): 4,
        (partition, "origin_supported_partition_claim"): 1,
        (partition, "origin_supported_selected_scope"): 1,
        (partition, "partition_assurance_qualification"): 1,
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
    assert body["layer_profile_count"] == 85
    assert body["excluded_terminal_profile_count"] == 0
    assert body["physical_artifact_count"] == 1015
    assert body["physical_occurrence_count"] == 6639
    assert all(body[field] is True for field in POSITIVE_EVIDENCE_FIELDS)
    assert all(body[field] is False for field in NO_AUTHORITY_FIELDS)
    _assert_projection(receipt, manifest, registry)

    for field, label in (
            ("scientific_construction_claim_established",
             "operational origin promoted to scientific construction"),
            ("released_origin_support_established",
             "candidate origin support promoted to released support"),
            ("repository_source_inventory_independently_reconstructed",
             "route source closure promoted to repository inventory"),
            ("complete_execution_influence_closure",
             "terminal profile replay promoted to execution closure"),
            ("scientific_authority",
             "operational projection promoted to scientific authority"),
            ("release_authority",
             "candidate projection promoted to release authority")):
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
        "scalar A1 independent layer-85 receipt: PASS "
        "(85 profiles, 1015 artifacts, 6639 occurrences, complete candidate "
        "selected-proposal origin projection, no release or authority)")


if __name__ == "__main__":
    main()
