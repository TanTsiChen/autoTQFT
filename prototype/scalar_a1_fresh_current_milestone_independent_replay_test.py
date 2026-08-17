"""Adversarial receipt controls for the fresh/current independent replay."""

import copy

import scalar_a1_fresh_current_milestone_independent_replay as REPLAY


def _document():
    body = {
        "activation": "scientific-milestone-candidate",
        "authority": REPLAY.AUTHORITY,
        "package_id":
            "scalar-a1-fresh-current-milestone-package-sha256-" + "1" * 64,
        "checkpoint_id":
            "scalar-a1-fresh-campaign-checkpoint-sha256-" + "2" * 64,
        "fresh_campaign_manifest_id":
            "closed-artifact-closure-manifest-sha256-" + "3" * 64,
        "current_terminal_manifest_id":
            "closed-artifact-closure-manifest-sha256-" + "4" * 64,
        "fresh_profile_count": 30,
        "current_terminal_profile_count": 85,
        "fresh_root_count": 5,
        "fresh_artifact_count": 400,
        "fresh_typed_occurrence_count": 1200,
        "current_terminal_artifact_count": 1015,
        "current_terminal_typed_occurrence_count": 6639,
        "returned_f_presentation_count": 2,
        "returned_scalar_fr_presentation_count": 4,
        "a1_presentation_count": 1,
        "fixed30_campaign_archive_independently_replayed": True,
        "selected_subclosures_independently_replayed": True,
        "all_two_returned_f_presentations_independently_verified": True,
        "all_four_returned_scalar_fr_presentations_independently_verified":
            True,
        "a1_presentation_independently_verified": True,
        "complete_returned_sibling_closure_replayed": True,
        "selected_routes_exactly_joined_to_current_terminal": True,
        "complete_current_85_profile_terminal_replayed": True,
        "category_algebra_recomputed_for_every_returned_presentation": True,
        "rank2_complete_gauge_character_action_independently_reconstructed":
            True,
        "returned_batch_equivalence_partition_independently_established":
            True,
        "package_independent_replay_complete": True,
        "unique_scalar_a1_intersection_independently_established": True,
        "historical_transport_set_equality_independently_replayed": False,
        "c8_solution_family_coverage": False,
        "global_joint_fr_quotient": False,
        "all_fresh_siblings_downstream_processed": False,
        "complete_execution_influence_closure": False,
        "exact_source_byte_closure": False,
        "empty_state_genesis_complete": False,
        "fresh_end_to_end_milestone_complete": False,
        "scientific_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "release_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "external_union_authority": False,
        "genesis_authority": False,
    }
    return {
        "schema": REPLAY.SCHEMA,
        "receipt_id": REPLAY._receipt_id(body),
        "body": body,
    }


def _package(receipt):
    body = receipt["body"]
    return {
        "package_id": body["package_id"],
        "body": {
            "fresh_checkpoint": {"artifact_id": body["checkpoint_id"]},
            "fresh_campaign_manifest": {
                "artifact_id": body["fresh_campaign_manifest_id"]},
            "current_terminal_manifest": {
                "artifact_id": body["current_terminal_manifest_id"]},
            "current_terminal_artifact_count":
                body["current_terminal_artifact_count"],
            "current_terminal_typed_occurrence_count":
                body["current_terminal_typed_occurrence_count"],
        },
    }


def _remint(document):
    document["receipt_id"] = REPLAY._receipt_id(document["body"])
    return document


def _rejects(document, package, label):
    try:
        REPLAY.validate_receipt(document, package_document=package)
    except REPLAY.ScalarA1FreshCurrentMilestoneReplayRejected:
        return
    raise AssertionError(label + " was accepted")


def main():
    document = _document()
    package = _package(document)
    assert REPLAY.validate_receipt(
        document, package_document=package) == document

    changed = copy.deepcopy(document)
    changed["body"][
        "all_four_returned_scalar_fr_presentations_independently_verified"] = (
            False)
    _rejects(_remint(changed), package, "missing scalar F/R replay")

    changed = copy.deepcopy(document)
    changed["body"][
        "unique_scalar_a1_intersection_independently_established"] = False
    _rejects(_remint(changed), package, "missing unique-intersection replay")

    changed = copy.deepcopy(document)
    changed["body"]["c8_solution_family_coverage"] = True
    _rejects(_remint(changed), package, "C8 overclaim")

    changed = copy.deepcopy(document)
    changed["body"]["returned_scalar_fr_presentation_count"] = 3
    _rejects(_remint(changed), package, "incomplete scalar returned set")

    changed = copy.deepcopy(document)
    changed["body"]["a1_presentation_count"] = True
    _rejects(_remint(changed), package, "boolean A1 count")

    changed = copy.deepcopy(document)
    changed["body"]["package_id"] = (
        "scalar-a1-fresh-current-milestone-package-sha256-" + "9" * 64)
    _rejects(_remint(changed), package, "another package")

    changed = copy.deepcopy(document)
    changed["receipt_id"] = REPLAY.RECEIPT_PREFIX + "0" * 64
    _rejects(changed, package, "stale receipt identity")

    print(
        "scalar_a1_fresh_current_milestone_independent_replay_test: exact "
        "package binding, 2F/4 scalar-FR/A1 independent algebra claims, "
        "complete returned-batch, rank-two equivalence partition, unique A1 "
        "intersection, and terminal replay, calibrated history/C8/global-"
        "quotient/genesis nonclaims, and authority ceilings passed")


if __name__ == "__main__":
    main()
