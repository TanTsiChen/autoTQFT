"""Portable cross-language controls for the independent layer-62 receipt."""

import copy
import hashlib
import json
from pathlib import Path

import jsonschema

import canonical_identity as CI


HERE = Path(__file__).resolve().parent
RECEIPT_PATH = (
    HERE / "scalar_a1_release_independent_layer62_replay_v1_candidate.json")
SCHEMA_PATH = (
    HERE / "schemas" /
    "scalar_a1_release_independent_layer62_replay_v1_candidate.schema.json")
MANIFEST_PATH = (
    HERE /
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json")
REGISTRY_PATH = HERE / "scalar_a1_release_profile_registry_v1_candidate.json"

RECEIPT_ID = (
    "scalar-a1-release-independent-layer62-replay-sha256-"
    "c3cb8a4026341885c1d941f3083b7903f06bfd714d6c1d323fb42642fb6f91c0")
RECEIPT_TAG = "autotqft-scalar-a1-release-independent-layer62-replay@v1"

NEW_PROFILES = {
    "scientific-cr1-candidate-admission-assurance@v1-candidate",
    "scientific-cr1-candidate-admission-receipt@v1-candidate",
    "scientific-cr1-candidate-admission-manifest@v1-candidate",
    "atlas-native-claim-candidate-admission-runtime@v1-candidate",
}

POSITIVE_EVIDENCE_FIELDS = (
    "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated",
    "fixed58_replay_consumed",
    "admission4_identity_validation_replayed",
    "admission4_typed_occurrence_extraction_replayed",
    "admission_runtime_source_bindings_replayed",
    "admission_assurance_joins_replayed",
    "admission_receipt_joins_replayed",
    "exact_f_r_parent_chains_replayed",
    "presentation_candidate_admission_replayed",
    "independent_layer62_implementation",
    "independent_layer62_execution_observed",
)

NO_AUTHORITY_FIELDS = (
    "candidate_admission_manifest_instance_replayed",
    "category_algebra_recomputed",
    "category_identity_established",
    "category_equivalence_established",
    "current_view_membership_established",
    "released_admission_established",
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


def _occurrence_key(row):
    return (
        row["dependent_artifact_id"],
        row["occurrence"],
        row["role"],
        row["dependency_artifact_id"],
    )


def _receipt_id(body):
    digest = hashlib.sha256(
        CI.canonical_bytes([RECEIPT_TAG, body])).hexdigest()
    return "scalar-a1-release-independent-layer62-replay-sha256-" + digest


def _assert_explicit_projection(receipt, manifest, registry):
    body = receipt["body"]
    profiles = body["layer_profiles"]
    assert profiles == sorted(set(profiles))
    terminal_profiles = {
        row["artifact_schema"] for row in registry["body"]["profiles"]}
    assert len(terminal_profiles) == 85
    assert set(profiles) <= terminal_profiles
    assert NEW_PROFILES <= set(profiles)
    assert len(set(profiles) - NEW_PROFILES) == 58
    assert body["excluded_terminal_profiles"] == sorted(
        terminal_profiles - set(profiles))

    references = {
        row["artifact_id"]: row for row in manifest["body"]["artifact_index"]}
    expected_artifact_ids = sorted(
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] in profiles)
    assert body["layer_artifact_ids"] == expected_artifact_ids
    assert len(expected_artifact_ids) == body["layer_artifact_count"] == 960
    new_counts = {
        profile: sum(
            reference["artifact_schema"] == profile
            for reference in references.values())
        for profile in NEW_PROFILES
    }
    assert new_counts == {
        "scientific-cr1-candidate-admission-assurance@v1-candidate": 4,
        "scientific-cr1-candidate-admission-receipt@v1-candidate": 4,
        "scientific-cr1-candidate-admission-manifest@v1-candidate": 0,
        "atlas-native-claim-candidate-admission-runtime@v1-candidate": 1,
    }

    expected_occurrences = sorted(
        (
            row["dependent_artifact_id"],
            row["occurrence"],
            row["role"],
            row["dependency_artifact_id"],
        )
        for row in manifest["body"]["dependency_occurrences"]
        if references[row["dependent_artifact_id"]]["artifact_schema"]
        in profiles)
    actual_occurrences = [
        _occurrence_key(row)
        for row in body["layer_dependency_occurrences"]]
    assert actual_occurrences == sorted(set(actual_occurrences))
    assert actual_occurrences == expected_occurrences
    assert len(actual_occurrences) == body["layer_occurrence_count"] == 2212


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
    assert body["layer_profile_count"] == 62
    assert body["excluded_terminal_profile_count"] == 23
    assert body["physical_artifact_count"] == 1015
    assert body["physical_occurrence_count"] == 6639
    assert body["terminal_admission_manifest_instance_count"] == 0
    assert all(body[field] is True for field in POSITIVE_EVIDENCE_FIELDS)
    assert all(body[field] is False for field in NO_AUTHORITY_FIELDS)
    _assert_explicit_projection(receipt, manifest, registry)

    _assert_schema_rejects(
        schema, receipt, "scientific_authority", True,
        "reminted scientific authority")
    _assert_schema_rejects(
        schema, receipt, "category_identity_established", True,
        "a presentation admission promoted to category identity")
    _assert_schema_rejects(
        schema, receipt, "candidate_admission_manifest_instance_replayed", True,
        "a vacuous admission-manifest replay claim")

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
        "scalar A1 independent layer-62 receipt: PASS "
        "(62 profiles, 960 artifacts, 2212 occurrences, "
        "zero admission-manifest instances, no authority)")


if __name__ == "__main__":
    main()
