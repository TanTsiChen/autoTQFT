"""Exact and adversarial controls for the repository-byte envelope."""

import copy

import canonical_identity as CI
import scalar_a1_release_repository_byte_envelope as ENVELOPE
import scalar_a1_release_repository_byte_envelope_independent as INDEPENDENT


def _expect_rejected(function, label):
    try:
        function()
    except (TypeError, ValueError):
        return
    raise AssertionError(label)


def main():
    document, raw = ENVELOPE.load_envelope()
    body = document["body"]
    independent = INDEPENDENT.replay(raw, repo=ENVELOPE.REPO)

    assert body["file_count"] == len(body["files"]) == 200
    assert body["total_byte_count"] == 5027028
    partitions = body["projection_partitions"]
    assert partitions["registered_only_count"] == 70
    assert partitions["mechanical_reference_only_count"] == 48
    assert partitions["registered_and_mechanical_reference_count"] == 82
    execution = body["execution_evidence_partitions"]
    assert execution["selected_fixed_read_path_count"] == 24
    assert execution["callback_fixed_path_name_vocabulary_count"] == 69
    assert execution[
        "callback_path_names_without_fixed_read_evidence_count"] == 63
    assert execution["old_projection_path_name_only_omission_count"] == 19
    assert execution["separate_script_fixed_read_path_count"] == 14
    assert execution[
        "outside_selected_fixed_read_and_path_vocabulary_count"] == 23
    assert execution["separate_script_only_residual_path_count"] == 13
    assert execution[
        "neither_selected_nor_script_fixed_read_path_count"] == 10
    assert body[
        "every_current_registered_or_mechanical_path_exact_byte_bound"] is True
    assert body["all_old_unclassified_reference_bytes_retained"] is True
    assert body["repository_byte_envelope_is_execution_allowlist"] is False
    assert body["co_present_bytes_grant_authority"] is False
    assert body["independent_inventory_reconstruction_scope"] == (
        "fixed_registered_dependency_plus_mechanical_existing_path_"
        "repository_universe_only")
    assert body["independent_inventory_reconstruction_complete"] is True
    assert body["exact_source_byte_closure_complete"] is False
    assert independent == {
        "envelope_id": document["envelope_id"],
        "file_count": 200,
        "total_byte_count": 5027028,
        "exact_named_bytes_replayed": True,
        "partition_accounting_replayed": True,
        "independent_inventory_reconstruction_complete": True,
        "release_authority": False,
    }
    assert {
        "prototype/jl/l0_exhaustion_campaign.jl",
        "prototype/jl/scientific_scalar_category_proposal_driver.jl",
        "prototype/jl/symmetry_a1_s1_generate.jl",
        "prototype/jl/symmetry_a1_s1_replay.jl",
        "prototype/jl/symmetry_a1_s1_spine_identity.jl",
        "prototype/scalar_a1_release_profile_callback_binding_v1_candidate.json",
        "prototype/scalar_a1_release_profile_registry_v1_candidate.json",
        "prototype/schemas/scalar_a1_release_current_profile_callback_binding_v1_candidate.schema.json",
        "prototype/schemas/scalar_a1_release_profile_callback_binding_v1_candidate.schema.json",
        "prototype/schemas/spine_origin_v1_proposal.schema.json",
    } == set(execution[
        "neither_selected_nor_script_fixed_read_paths"])

    changed = copy.deepcopy(document)
    changed["body"]["files"][0]["sha256"] = "0" * 64
    _expect_rejected(
        lambda: INDEPENDENT.replay(
            CI.canonical_bytes(changed), repo=ENVELOPE.REPO),
        "independent replay accepted changed repository bytes")

    changed = copy.deepcopy(document)
    changed["body"]["files"].pop()
    _expect_rejected(
        lambda: ENVELOPE.validate_document(changed),
        "repository envelope accepted a missing file")

    changed = copy.deepcopy(document)
    changed["body"]["scientific_authority"] = True
    _expect_rejected(
        lambda: ENVELOPE.validate_document(changed),
        "repository envelope accepted scientific authority")

    _expect_rejected(
        lambda: ENVELOPE.load_envelope(require_released=True),
        "repository envelope acquired released authority")

    print(
        "scalar_a1_release_repository_byte_envelope_test: the mechanical "
        "registered/path-reference union binds 200 exact repository files "
        "and retains all 48 reference-only paths. Independent replay "
        "reconstructs the same fixed repository universe and checks every "
        "named byte and partition without claiming execution completeness, "
        "external runtime closure, or authority")


if __name__ == "__main__":
    main()
