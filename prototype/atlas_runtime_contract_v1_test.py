"""Adversarial controls for the ADR 0038 explicit RuntimeContract."""

import copy

import jsonschema

import atlas_runtime_contract_v1 as RUNTIME
import atlas_validator_component_effective_v13 as COMPONENTS
import canonical_identity as CI


def rejects(document, label):
    try:
        RUNTIME.validate_registry(document)
    except (ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid runtime contract accepted: " + label)


def main():
    document, raw = RUNTIME.load_registry(
        expected_semantic_sha256=RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert RUNTIME.registry_semantic_sha256() == (
        RUNTIME.REGISTRY_SEMANTIC_SHA256)
    assert raw.rstrip(b"\n") == CI.canonical_bytes(document)
    assert document["product_authority"] is False
    assert document["legacy_claim_contract"] == {
        "binding": document["legacy_claim_contract"]["binding"],
        "role": "byte_exact_differential_target_only",
        "accepted_by_successor": False,
        "automatic_upgrade": False,
    }
    assert [row["id"] for row in document["supported_record_families"]] == [
        "scientific_artifact_relation_record",
        "scientific_claim_record",
        "scientific_subject_resolution_record",
        "scientific_subject_resolution_record_v2",
    ]
    assert all(
        row["admission_status"] == (
            "content_bound_candidate_not_released") and
        row["writer_authority"] is False
        for row in document["supported_record_families"])
    assert document["successor_admission_schema"]["path"] == (
        "prototype/schemas/atlas_successor_admission_v1_candidate.schema.json")
    assert document["successor_admission_validator"]["path"] == (
        "prototype/atlas_successor_admission_v1.py")
    assert document["support_record_v2_schema"]["path"] == (
        "prototype/schemas/atlas_support_records_v2_candidate.schema.json")
    assert document["support_record_v2_validator"]["path"] == (
        "prototype/atlas_support_record_v2.py")
    assert document["successor_admission_v2_schema"]["path"] == (
        "prototype/schemas/atlas_successor_admission_v2_candidate.schema.json")
    assert document["successor_admission_v2_validator"]["path"] == (
        "prototype/atlas_successor_admission_v2.py")
    assert document["successor_claim_schema"]["path"] == (
        "prototype/schemas/atlas_successor_claim_v1_candidate.schema.json")
    assert document["successor_claim_validator"]["path"] == (
        "prototype/atlas_successor_claim_v1.py")
    assert document["successor_admission_v3_schema"]["path"] == (
        "prototype/schemas/atlas_successor_admission_v3_candidate.schema.json")
    assert document["successor_admission_v3_validator"]["path"] == (
        "prototype/atlas_successor_admission_v3.py")
    assert document["record_engine"]["path"] == (
        "prototype/atlas_record_engine.py")
    assert document["record_state_engine"]["path"] == (
        "prototype/atlas_record_state_engine.py")
    assert document["record_assembly_engine"]["path"] == (
        "prototype/atlas_record_assembly_engine.py")
    assert document["physical_dag_codec"]["path"] == (
        "prototype/atlas_claim_bundle.py")
    assert document["successor_state_validator"]["path"] == (
        "prototype/atlas_successor_state_v1.py")
    assert document["successor_assembly_validator"]["path"] == (
        "prototype/atlas_successor_assembly_v1.py")
    assert document["validation_session"]["path"] == (
        "prototype/atlas_validation_session.py")
    assert len(document["required_component_scopes"]) == 9
    component_registry, _raw = COMPONENTS.load_registry(
        expected_semantic_sha256=COMPONENTS.REGISTRY_SEMANTIC_SHA256)
    for row in document["required_component_scopes"]:
        COMPONENTS.validate_component_binding(
            row["component"], row["role"], scope=row["scope"],
            registry=component_registry)

    policy = document["engine_policy"]
    assert policy[
        "static_source_bytes_reread_and_rehashed_once_per_outer_operation"] is True
    assert policy[
        "scientific_instances_evaluated_once_per_exact_transaction_binding"
    ] is True
    assert policy[
        "fresh_independent_replay_requires_new_transaction"] is True
    assert policy[
        "runtime_validation_reuse_requires_full_envelope_equality"] is True
    assert policy["validation_session_serializable"] is False
    assert policy["local_shape_checked_before_dependency_replay"] is True
    assert policy["state_and_assembly_invoke_category_algebra"] is False
    assert policy["resource_thresholds_select_scientific_scope"] is False
    assert policy["time_for_space_substitution"] is False
    assert policy["single_guarded_writer_required"] is True
    assert policy["support_records_have_writer_authority"] is False
    assert policy["claim_records_have_writer_authority"] is False
    assert policy[
        "assurance_and_admission_have_writer_authority"] is False
    assert policy["state_and_assembly_have_writer_authority"] is False
    assert policy["physical_dag_codec_has_scientific_authority"] is False
    assert policy["physical_dag_streaming_changes_logical_bytes"] is False
    assert policy["baseline_state_event_semantics_complete"] is False
    assert policy["direct_support_duplicates_transitive_e3"] is False
    assert policy["typed_dependency_roles_preserved"] is True
    assert policy["claim_keys_bind_runtime_implementation"] is False
    adapter = document["adapter_policy"]
    assert adapter["shared_engine_status"] == (
        "version_neutral_dependency_admission_engine_extracted")
    assert adapter["legacy_adapter_status"] == (
        "byte_exact_dependency_graph_differential_passed_state_unchanged")
    assert adapter["successor_adapter_status"] == (
        "v1_v2_support_v3_claim_baseline_state_assembly_and_transaction_"
        "local_reuse_candidate_events_deferred")
    assert adapter["legacy_bytes_must_match"] is True
    assert adapter["cross_version_record_reinterpretation"] is False
    assert adapter["ambient_registry_mutation"] is False
    assert adapter["automatic_successor_fallback"] is False

    identity = RUNTIME.runtime_contract_identity(document)
    assert RUNTIME.validate_runtime_contract_identity(identity) == document
    assert identity["payload"]["released_authority"] is False
    assert identity["payload"]["product_authority"] is False

    try:
        RUNTIME.validate_registry(document, require_released=True)
    except ValueError:
        pass
    else:
        raise AssertionError("runtime contract acquired released authority")

    def mutated(change):
        value = copy.deepcopy(document)
        change(value)
        return value

    rejects(mutated(
        lambda value: value.__setitem__("product_authority", True)),
        "product authority")
    rejects(mutated(
        lambda value: value["legacy_claim_contract"].__setitem__(
            "accepted_by_successor", True)), "legacy reinterpretation")
    rejects(mutated(
        lambda value: value["support_record_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound support validator")
    rejects(mutated(
        lambda value: value["successor_admission_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound admission validator")
    rejects(mutated(
        lambda value: value["support_record_v2_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound support-v2 validator")
    rejects(mutated(
        lambda value: value["successor_admission_v2_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound admission-v2 validator")
    rejects(mutated(
        lambda value: value["successor_claim_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound claim validator")
    rejects(mutated(
        lambda value: value["successor_admission_v3_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound admission-v3 validator")
    rejects(mutated(
        lambda value: value["record_state_engine"].__setitem__(
            "sha256", "0" * 64)), "unbound record-state engine")
    rejects(mutated(
        lambda value: value["physical_dag_codec"].__setitem__(
            "sha256", "0" * 64)), "unbound physical DAG codec")
    rejects(mutated(
        lambda value: value["successor_state_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound successor state validator")
    rejects(mutated(
        lambda value: value["successor_assembly_validator"].__setitem__(
            "sha256", "0" * 64)), "unbound successor assembly validator")
    rejects(mutated(
        lambda value: value["required_component_scopes"][0].__setitem__(
            "scope", "based_ring_subject_from_validity_and_canonical")),
        "component scope substitution")
    rejects(mutated(
        lambda value: value["engine_policy"].__setitem__(
            "resource_thresholds_select_scientific_scope", True)),
        "resource-selected science")
    rejects(mutated(
        lambda value: value["adapter_policy"].__setitem__(
            "automatic_successor_fallback", True)),
        "automatic successor fallback")
    rejects(mutated(
        lambda value: value["release_blockers"].pop()),
        "hidden release blocker")

    print(
        "atlas_runtime_contract_v1_test: exact registries, nine scoped "
        "components, v1/v2 support, v3 claim/admission, common engines, "
        "physical DAG, and baseline state/assembly blobs, disjoint "
        "adapters, "
        "science-first policy, identity "
        "roundtrip, and no-authority controls passed")


if __name__ == "__main__":
    main()
