"""End-to-end controls for the fresh all-sibling scalar/A1 campaign."""

import copy
import os
import tempfile

import scalar_a1_fresh_campaign_durable_checkpoint as CHECKPOINT
import scalar_a1_fresh_source_blind_campaign_closure as CAMPAIGN_CLOSURE
import scalar_a1_fresh_source_blind_proposal_campaign as CAMPAIGN


def _expect_rejected(operation, label):
    try:
        operation()
    except CAMPAIGN_CLOSURE.ScalarA1FreshSourceBlindCampaignClosureRejected:
        return
    raise AssertionError(label + " was not rejected")


def main():
    campaign = CAMPAIGN.build_fresh_source_blind_campaign()
    assert len(campaign["fusion_executions"]) == CAMPAIGN.FUSION_COUNT
    assert len(campaign["braiding_executions"]) == CAMPAIGN.JOINT_FR_COUNT
    assert campaign["all_f_sibling_receipts_proved"] is True
    assert campaign["all_joint_fr_sibling_receipts_proved"] is True
    assert campaign["fresh_c8_solution_family_coverage"] is False
    assert campaign["fresh_global_joint_fr_quotient"] is False
    assert campaign["durable_campaign_closure_established"] is False

    closed = CAMPAIGN_CLOSURE.close_fresh_source_blind_campaign(campaign)
    resolved = closed.fresh_resolve()
    assert len(closed.root_ids) == CAMPAIGN_CLOSURE.ROOT_COUNT
    assert resolved.root_ids == closed.root_ids
    assert closed.category_algebra_evaluations_during_closure == 0
    assert closed.scientific_authority is False
    assert closed.equivalence_authority is False

    receipt_ids = {
        execution.receipt["receipt_id"]
        for execution in campaign["braiding_executions"].values()}
    assert len(receipt_ids) == CAMPAIGN.JOINT_FR_COUNT
    assert receipt_ids.issubset(set(resolved.artifact_ids))
    assert all(
        resolved.artifact_bytes(receipt_id) ==
        next(
            execution.artifact_bytes(receipt_id)
            for execution in campaign["braiding_executions"].values()
            if execution.receipt["receipt_id"] == receipt_id)
        for receipt_id in receipt_ids)

    selected_scalar = campaign["scalar_closure"].fresh_resolve()
    selected_a1 = campaign["a1_closure"].fresh_resolve()
    with tempfile.TemporaryDirectory() as temporary:
        archive_directory = os.path.join(temporary, "fresh-checkpoint")
        checkpoint = CHECKPOINT.archive_checkpoint(
            resolved, selected_scalar, selected_a1, archive_directory)
        loaded = CHECKPOINT.load_checkpoint(
            archive_directory, checkpoint["checkpoint_id"])
        assert loaded["campaign_resolved"].manifest == resolved.manifest
        assert loaded["scalar_route"].manifest == (
            campaign["scalar_closure"].manifest)
        assert loaded["a1_route"].manifest == campaign["a1_closure"].manifest
        assert checkpoint["category_algebra_recomputed"] is False
        assert loaded["category_algebra_recomputed"] is False

    omitted = copy.copy(campaign)
    omitted["braiding_executions"] = dict(
        list(campaign["braiding_executions"].items())[:-1])
    _expect_rejected(
        lambda: CAMPAIGN_CLOSURE.close_fresh_source_blind_campaign(omitted),
        "campaign with one omitted joint F/R sibling")

    print(
        "scalar_a1_fresh_source_blind_campaign_test: a fresh N-only input "
        "retained and proved the entire normally returned two-F/four-joint-"
        "FR batch before A1 construction; all four braided receipts and "
        "the independent A1 receipt survive one exact five-root CR-1 "
        "closure and fresh resolution with zero closure-time category "
        "algebra; its root-last durable checkpoint reopens both selected "
        "typed routes without algebra, while C8/global quotient and every "
        "scientific/product authority remain absent")


if __name__ == "__main__":
    main()
