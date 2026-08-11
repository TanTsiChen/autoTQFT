"""Portable cross-language controls for the independent layer-58 receipt."""

import copy
import hashlib
import json
from pathlib import Path

import jsonschema

import canonical_identity as CI


HERE = Path(__file__).resolve().parent
RECEIPT_PATH = (
    HERE / "scalar_a1_release_independent_layer58_replay_v1_candidate.json")
SCHEMA_PATH = (
    HERE / "schemas" /
    "scalar_a1_release_independent_layer58_replay_v1_candidate.schema.json")
MANIFEST_PATH = (
    HERE /
    "scalar_a1_release_direct_downstream_occurrence_observation_v1_candidate.json")
REGISTRY_PATH = HERE / "scalar_a1_release_profile_registry_v1_candidate.json"

RECEIPT_ID = (
    "scalar-a1-release-independent-layer58-replay-sha256-"
    "f7d7fa4eff5fde19baf031598441420b0df061b4fd0e02961bd46578b6306d6e")
RECEIPT_TAG = "autotqft-scalar-a1-release-independent-layer58-replay@v1"

NEW_PROFILES = {
    "scientific-subject-resolution-record@v1-candidate",
    "scientific-artifact-relation-record@v1-candidate",
    "atlas-based-ring-equivalence-context@v1-candidate",
    "scientific-record-admission-receipt@v1-candidate",
    "scientific-record-admission-manifest@v1-candidate",
    "atlas-native-compact-n-support@v1-candidate",
    "atlas-native-compact-equivalence-context@v1-candidate",
    "scientific-cr1-resolved-claim-validation@v1-candidate",
    "atlas-native-n-context-claim-runtime@v1-candidate",
}

POSITIVE_EVIDENCE_FIELDS = (
    "all_terminal_bytes_hash_checked",
    "generic_terminal_graph_validated",
    "fixed49_replay_consumed",
    "native9_identity_validation_replayed",
    "native9_typed_occurrence_extraction_replayed",
    "native_runtime_source_bindings_replayed",
    "n_based_ring_mathematics_recomputed",
    "canonical_based_ring_recomputed",
    "complete_aut_n_action_recomputed",
    "subject_relation_admission_joins_replayed",
    "resolved_f_r_claim_joins_replayed",
    "legacy_compatibility_roots_roundtripped",
    "historical_e3_evidence_validated",
    "independent_layer58_implementation",
    "independent_layer58_execution_observed",
)

NO_AUTHORITY_FIELDS = (
    "e3_certificate_replayed",
    "f_r_category_algebra_recomputed",
    "solution_family_exhaustion_computed",
    "global_quotient_computed",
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
    return "scalar-a1-release-independent-layer58-replay-sha256-" + digest


def _assert_explicit_projection(receipt, manifest, registry):
    body = receipt["body"]
    profiles = body["layer_profiles"]
    assert profiles == sorted(set(profiles))
    terminal_profiles = {
        row["artifact_schema"] for row in registry["body"]["profiles"]}
    assert len(terminal_profiles) == 85
    assert set(profiles) <= terminal_profiles
    assert NEW_PROFILES <= set(profiles)
    assert len(set(profiles) - NEW_PROFILES) == 49
    assert body["excluded_terminal_profiles"] == sorted(
        terminal_profiles - set(profiles))

    references = {
        row["artifact_id"]: row for row in manifest["body"]["artifact_index"]}
    expected_artifact_ids = sorted(
        artifact_id for artifact_id, reference in references.items()
        if reference["artifact_schema"] in profiles)
    assert body["layer_artifact_ids"] == expected_artifact_ids
    assert len(expected_artifact_ids) == body["layer_artifact_count"] == 951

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
    assert len(actual_occurrences) == body["layer_occurrence_count"] == 1905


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
    assert body["layer_profile_count"] == 58
    assert body["excluded_terminal_profile_count"] == 27
    assert body["physical_artifact_count"] == 1015
    assert body["physical_occurrence_count"] == 6639
    assert all(body[field] is True for field in POSITIVE_EVIDENCE_FIELDS)
    assert all(body[field] is False for field in NO_AUTHORITY_FIELDS)
    _assert_explicit_projection(receipt, manifest, registry)

    _assert_schema_rejects(
        schema, receipt, "scientific_authority", True,
        "reminted scientific authority")
    _assert_schema_rejects(
        schema, receipt, "e3_certificate_replayed", True,
        "a false E3 certificate replay claim")
    _assert_schema_rejects(
        schema, receipt, "f_r_category_algebra_recomputed", True,
        "a false F/R category-algebra recomputation claim")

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
        "scalar A1 independent layer-58 receipt: PASS "
        "(58 profiles, 951 artifacts, 1905 occurrences, no authority)")


if __name__ == "__main__":
    main()
