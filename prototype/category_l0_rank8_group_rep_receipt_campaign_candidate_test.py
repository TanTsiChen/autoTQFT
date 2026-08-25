#!/usr/bin/env python3
"""Cheap contract controls for the rank-eight group receipt campaign."""

from __future__ import annotations

import copy
import io
from contextlib import redirect_stderr, redirect_stdout

import canonical_identity as CI
import category_l0_rank8_group_rep_receipt_campaign_candidate as CAMPAIGN
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_runtime_adapter as CR1_RUNTIME
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import solver_verifier_rank8_group_rep_proposal_adapter_candidate as ROUTE


def _must_reject(action, label):
    try:
        action()
    except CAMPAIGN.Rank8GroupRepReceiptCampaignRejected:
        return
    raise AssertionError(label)


def _reference(identity, schema):
    raw = CI.canonical_bytes({"identity": identity, "schema": schema})
    return CONTRACT.artifact_reference(identity, schema, raw)


def _member(family, workload, ring, slug, ordinal):
    return {
        "category_family": family,
        "workload_ordinal": workload,
        "ring_ordinal": ring,
        "source_proposal_id": (
            "category-l0-rank8-group-rep-proposal-sha256-" +
            ("%064x" % ordinal)),
        "archive_relative_path": "archives/" + slug,
        "manifest_id": "focused-manifest-%d" % ordinal,
        "root_ids": ["focused-root-%d" % ordinal],
        "fusion_proposal": _reference(
            "focused-fusion-proposal-%d" % ordinal,
            ADAPTER.FUSION_PRESENTATION_PROFILE),
        "fusion_receipt": _reference(
            "focused-fusion-receipt-%d" % ordinal,
            CONTRACT.RECEIPT_SCHEMA),
        "braided_proposal": _reference(
            "focused-braided-proposal-%d" % ordinal,
            ADAPTER.BRAIDED_PRESENTATION_PROFILE),
        "braided_receipt": _reference(
            "focused-braided-receipt-%d" % ordinal,
            CONTRACT.RECEIPT_SCHEMA),
        "fusion_outcome": "PROVED",
        "braided_outcome": "PROVED",
        "archive_physical_reopen_passed": True,
        "category_identity_minted": False,
    }


def main():
    members = [
        _member("Rep(D20)", 11, 1, "rep-d20", 1),
        _member("Rep(D26)", 17, 34, "rep-d26", 2),
        _member("Rep(Dic5)", 12, 56, "rep-dic5", 3),
    ]
    result = CAMPAIGN._result_document(members)
    CAMPAIGN._validate_document(result)
    result_raw = CI.canonical_bytes(result)
    complete = CAMPAIGN._complete_document(result, result_raw)
    CAMPAIGN._validate_document(complete)
    assert result["body"]["remaining_without_category_identity_count"] == 42
    assert result["body"]["general_search_denominator_changed"] is False
    assert result["body"]["category_identities_minted"] is False
    assert all(value is False for value in result["body"]["authorities"].values())
    assert all(value is False for value in complete["body"]["authorities"].values())
    assert complete["body"]["result"] == CONTRACT.artifact_reference(
        result["result_id"], CAMPAIGN.RESULT_SCHEMA, result_raw)

    progress = io.StringIO()
    with redirect_stderr(progress):
        CAMPAIGN._emit_progress("C4_FUSION", "Rep(D20)", 1, "STARTED")
        CAMPAIGN._emit_progress("C4_FUSION", "Rep(D20)", 1, "RETURNED")
    events = [
        CI.loads_exact_json(line.removeprefix(
            CAMPAIGN._PROGRESS_PREFIX).rstrip("\n"))
        for line in progress.getvalue().splitlines(keepends=True)]
    assert [event["state"] for event in events] == ["STARTED", "RETURNED"]
    assert all(event["unit_count"] == 3 for event in events)
    assert all(not any(event[field] for field in (
        "scientific_authority", "execution_authority",
        "resume_authority", "standalone_authority")) for event in events)

    class BrokenStderr:
        def write(self, _value):
            raise OSError("focused broken stderr")

        def flush(self):
            raise OSError("focused broken stderr")

    before = CI.canonical_bytes(result)
    with redirect_stderr(BrokenStderr()):
        CAMPAIGN._emit_progress("C5_BRAIDED", "Rep(D26)", 2, "STARTED")
    assert CI.canonical_bytes(result) == before

    changed = copy.deepcopy(result)
    changed["body"]["members"][0]["fusion_outcome"] = "DISPROVED"
    _must_reject(
        lambda: CAMPAIGN._validate_document(changed),
        "negative fusion outcome survived")
    changed = copy.deepcopy(result)
    changed["body"]["remaining_without_category_identity_count"] = True
    _must_reject(
        lambda: CAMPAIGN._validate_document(changed),
        "bool-as-int remaining count survived")
    changed = copy.deepcopy(complete)
    changed["body"]["authorities"]["scientific_authority"] = True
    _must_reject(
        lambda: CAMPAIGN._validate_document(changed),
        "scientific authority mutation survived")
    changed = copy.deepcopy(result)
    changed["result_id"] = CAMPAIGN.RESULT_PREFIX + "0" * 64
    _must_reject(
        lambda: CAMPAIGN._validate_document(changed),
        "stale result identity survived")

    assert CAMPAIGN.ROUTE is ROUTE
    assert CAMPAIGN.ADAPTER is ADAPTER
    assert CAMPAIGN.CR1_RUNTIME is CR1_RUNTIME
    assert CAMPAIGN.CR1_ARCHIVE is not None

    output = io.StringIO()
    with redirect_stdout(output):
        assert CAMPAIGN.main([]) == 0
    assert output.getvalue() == (
        "rank8 group receipt campaign: UNRUN (explicit --run-real required)\n")

    print(
        "category_l0_rank8_group_rep_receipt_campaign_candidate_test: PASS "
        "members=3 C4=3 C5=3 CR1=3 default_unrun=true authority=false")


if __name__ == "__main__":
    main()
