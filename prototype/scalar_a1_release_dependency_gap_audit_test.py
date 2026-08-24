"""Adversarial controls for the ADR-0043 dependency-gap audit."""

import copy

import scalar_a1_release_dependency_gap_audit as AUDIT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document = AUDIT.expected_document()
    AUDIT.validate_document(document)
    body = document["body"]

    static = body["static_seed_projection"]
    assert static["module_count"] == 75
    assert static["dynamic_import_site_count"] == 1
    assert static["dynamic_resolver_modules"] == [
        "atlas_validator_component_current_runtime"]

    dynamic = body["registered_dynamic_resolution"]
    assert len(dynamic["registry_files"]) == 4
    assert dynamic["declared_entrypoint_roots"] == [
        "atlas_fr_context_subject",
        "based_ring_canonical_release_candidate",
        "solver_verifier_cr1_adapter",
    ]
    assert dynamic["expanded_module_count"] == 75
    current = [
        row for row in dynamic["entrypoint_declarations"]
        if row["registry_document"] == AUDIT._CURRENT_COMPONENT_REGISTRY]
    assert len(current) == 10
    assert len({(row["role"], row["scope"]) for row in current}) == 10
    assert {
        row["selection_document"] for row in current} == set(
            AUDIT._CURRENT_RUNTIME_SELECTION_DOCUMENTS)
    assert dynamic["every_dynamic_site_has_registry_and_validator"] is True
    assert dynamic["every_declared_entrypoint_is_repository_local"] is True
    assert dynamic["dynamic_call_reachability_classified"] is False

    registered = body["registered_dependency_projection"]
    assert registered["file_count"] == len(registered["files"])
    assert registered["file_count"] == 152
    assert registered["total_byte_count"] == sum(
        row["byte_count"] for row in registered["files"])
    assert registered[
        "registered_projection_complete_as_release_source_closure"] is False

    source = body["mechanical_source_path_projection"]
    assert source["existing_file_reference_count"] == len(
        source["existing_file_references"])
    assert source["unclassified_reference_count"] == len(
        source["unclassified_references"])
    assert source["unclassified_reference_count"] > 0
    unclassified = {
        row["logical_path"] for row in source["unclassified_references"]}
    assert {
        "prototype/identity_domain_registry_current_candidate.json",
        "prototype/atlas_subject_artifact_current_candidate.json",
        "prototype/schemas/scientific_category_v2_release_origin_support_v1_candidate.schema.json",
    } <= unclassified
    assert source[
        "all_references_classified_execution_influential_or_dormant"] is False

    assert body["forbidden_broad_bootstrap_modules_reached"] == []
    assert body["forbidden_broad_bootstrap_paths_reached"] == []
    assert body[
        "registered_projection_is_exact_execution_influence_closure"] is False
    assert body[
        "registered_projection_is_exact_release_source_byte_closure"] is False
    assert body["direct_common_engine_bootstrap_established"] is True
    for field in AUDIT._FALSE_AUTHORITY_FIELDS:
        assert body[field] is False

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "dependency-gap audit accepted scientific authority")

    changed = copy.deepcopy(document)
    changed["body"]["registered_dynamic_resolution"][
        "declared_entrypoint_roots"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "dependency-gap audit accepted a missing dynamic entrypoint")

    changed = copy.deepcopy(document)
    changed["body"]["mechanical_source_path_projection"][
        "unclassified_references"].pop()
    _expect_rejected(
        lambda: AUDIT.validate_document(changed),
        "dependency-gap audit accepted a hidden unclassified path")

    _expect_rejected(
        lambda: AUDIT.validate_document(document, require_released=True),
        "dependency-gap audit acquired released authority")

    print(
        "scalar_a1_release_dependency_gap_audit_test: one selected dynamic "
        "resolver site and ten exact current Runtime role/scope selections "
        "remain inside the direct current-88 compiler's 75-module graph "
        "without the historical compiler, matrix, or Runtime-v10-v12; the "
        "152-file registered "
        "projection remained explicitly incomplete because mechanically "
        "referenced paths still require exact call-reachability classification")


if __name__ == "__main__":
    main()
