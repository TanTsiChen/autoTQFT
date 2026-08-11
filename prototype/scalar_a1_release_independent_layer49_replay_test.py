"""Portable cross-language controls for the independent layer-49 receipt."""

import copy
import hashlib
import json
from pathlib import Path

import jsonschema

import canonical_identity as CI


HERE = Path(__file__).resolve().parent
RECEIPT_PATH = (
    HERE / "scalar_a1_release_independent_layer49_replay_v1_candidate.json")
SCHEMA_PATH = (
    HERE / "schemas" /
    "scalar_a1_release_independent_layer49_replay_v1_candidate.schema.json")
MANIFEST_PATH = (
    HERE /
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json")
REGISTRY_PATH = HERE / "scalar_a1_release_profile_registry_v1_candidate.json"

RECEIPT_ID = (
    "scalar-a1-release-independent-layer49-replay-sha256-"
    "4b5ad2166860779530c9b4aa78bbdeb20f07765ad7a2d8a844a8fd45351c71b2")
RECEIPT_TAG = "autotqft-scalar-a1-release-independent-layer49-replay@v1"

NEW_PROFILES = {
    "exact-runtime-attestation@v2",
    "scientific-cr1-independent-c6-implementation@v1-candidate",
    "scientific-cr1-independent-c6-kernel@v1-candidate",
    "atlas-n-logical-coordinate-presentation@v2",
    "atlas-f-logical-coordinate-presentation@v1",
    "atlas-r-logical-coordinate-presentation@v1",
    "scientific-cr1-independent-c6-nf-transport@v1-candidate",
    "scientific-cr1-independent-c6-nfr-transport@v1-candidate",
    "atlas-independent-c6-runtime-contract@v1-candidate",
    "scientific-cr1-independent-c6-receipt@v1-candidate",
    "atlas-c6-assurance-runtime-contract@v1-candidate",
    "scientific-cr1-c6-assurance-composite@v1-candidate",
}

POSITIVE_EVIDENCE_FIELDS = (
    "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated",
    "fixed37_replay_consumed",
    "successor12_identity_validation_replayed",
    "successor12_typed_occurrence_extraction_replayed",
    "logical_coordinate_completeness_replayed",
    "deterministic_transport_reconstruction_replayed",
    "c6_resolved_dependency_joins_replayed",
    "assurance_cross_lane_joins_replayed",
    "historical_c6_mathematical_receipt_evidence_validated",
    "historical_c6_transport_requires_multiplicity_free",
    "independent_layer49_implementation",
    "independent_layer49_execution_observed",
)

NO_AUTHORITY_FIELDS = (
    "implementation_source_binding_complete",
    "c7_kernel_mathematics_recomputed",
    "c6_mathematical_kernel_recomputed",
    "general_multiplicity_c6_profile_validated",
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
    "release_authority",
    "admission_authority",
    "current_view_authority",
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
    return "scalar-a1-release-independent-layer49-replay-sha256-" + digest


def _assert_explicit_projection(receipt, manifest, registry):
    body = receipt["body"]
    profiles = body["layer_profiles"]
    assert profiles == sorted(set(profiles))
    terminal_profiles = {
        row["artifact_schema"] for row in registry["body"]["profiles"]}
    assert len(terminal_profiles) == 85
    assert set(profiles) <= terminal_profiles
    assert NEW_PROFILES <= set(profiles)
    assert len(set(profiles) - NEW_PROFILES) == 37
    assert body["excluded_terminal_profiles"] == sorted(
        terminal_profiles - set(profiles))

    references = {
        row["artifact_id"]: row for row in manifest["body"]["artifact_index"]}
    expected_artifact_ids = sorted(
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] in profiles)
    assert body["layer_artifact_ids"] == expected_artifact_ids
    assert len(expected_artifact_ids) == body["layer_artifact_count"] == 928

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
    assert len(actual_occurrences) == body["layer_occurrence_count"] == 1557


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
    assert body["layer_profile_count"] == 49
    assert body["excluded_terminal_profile_count"] == 36
    assert body["physical_artifact_count"] == 1015
    assert body["physical_occurrence_count"] == 6639
    assert all(body[field] is True for field in POSITIVE_EVIDENCE_FIELDS)
    assert all(body[field] is False for field in NO_AUTHORITY_FIELDS)
    _assert_explicit_projection(receipt, manifest, registry)

    _assert_schema_rejects(
        schema, receipt, "scientific_authority", True,
        "reminted scientific authority")
    _assert_schema_rejects(
        schema, receipt, "c6_mathematical_kernel_recomputed", True,
        "a false C6-mathematics recomputation claim")
    _assert_schema_rejects(
        schema, receipt, "general_multiplicity_c6_profile_validated", True,
        "a false general-multiplicity claim")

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
        "scalar A1 independent layer-49 receipt: PASS "
        "(49 profiles, 928 artifacts, 1557 occurrences, no authority)")


if __name__ == "__main__":
    main()
