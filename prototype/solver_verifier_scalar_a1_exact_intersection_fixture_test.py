#!/usr/bin/env python3
"""Focused controls for the real scalar/A1 exact-presentation intersection."""

import hashlib

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import solver_verifier_proposal_adapters as PROPOSAL
import solver_verifier_scalar_a1_exact_intersection_fixture as INTERSECTION


def rejects(action, label):
    try:
        action()
    except (KeyError, TypeError, ValueError, RuntimeError):
        return
    raise AssertionError("exact-intersection fixture accepted " + label)


def clone_batch(batch, artifacts):
    return PROPOSAL.ResolvedProposalBatch(
        CI.canonical_bytes(batch.request), CI.canonical_bytes(batch.bundle),
        artifacts, batch.detail)


def artifacts(batch):
    return {
        artifact_id: batch.artifact_bytes(artifact_id)
        for artifact_id in batch.artifact_ids
    }


def validate_fusion(batch, expected_raw):
    return INTERSECTION.select_unique_exact(
        batch, expected_raw, expected_count=2,
        expected_lane="category_coordinates",
        expected_route="scalar-pentagon-normal-return-batch@v1",
        expected_profile=PROPOSAL.FUSION_PRESENTATION_PROFILE)


def validate_braiding(batch, expected_raw):
    return INTERSECTION.select_unique_exact(
        batch, expected_raw, expected_count=2,
        expected_lane="category_coordinates",
        expected_route="scalar-hexagon-normal-return-batch@v1",
        expected_profile=PROPOSAL.BRAIDED_PRESENTATION_PROFILE)


def selected_origin_id(batch, selection):
    selected_id = selection["selected_reference"]["artifact_id"]
    for proposal in batch.bundle["body"]["proposals"]:
        if proposal["proposal_artifact"]["artifact_id"] == selected_id:
            assert proposal["origin_ids"]
            return proposal["origin_ids"][0]
    raise AssertionError("selected proposal has no exact origin")


def assert_complete_selection(batch, selection):
    assert len(selection["proposal_references"]) == 2
    assert len(selection["proposal_raws"]) == 2
    assert len(selection["siblings"]) == 1
    retained_ids = set(batch.artifact_ids)
    assert {
        reference["artifact_id"]
        for reference in selection["proposal_references"]
    }.issubset(retained_ids)
    sibling_reference, _sibling_raw = selection["siblings"][0]
    assert sibling_reference["artifact_id"] in batch.proposal_ids
    assert selection["selected_reference"]["artifact_id"] in batch.proposal_ids


def assert_no_authority(boundary):
    assert boundary["exact_byte_intersection_observed"] is True
    assert boundary["c6_independent_replay_completed"] is False
    assert boundary["c7_equivalence_completed"] is False
    assert boundary["adr0042_blocker_closed"] is False
    assert boundary["heavy_vertical_replaced"] is False
    for field in (
            "scientific_authority", "category_identity_authority",
            "equivalence_authority", "admission_authority",
            "current_view_authority", "released_authority",
            "writer_authority", "product_authority"):
        assert boundary[field] is False, field


def main():
    result = INTERSECTION.build_real_exact_intersection()
    assert len(result["a1_raw"]) == INTERSECTION.A1_NFR_BYTE_COUNT == 377
    assert hashlib.sha256(result["a1_raw"]).hexdigest() == (
        INTERSECTION.A1_NFR_SHA256)
    assert len(result["nf_raw"]) == INTERSECTION.A1_NF_BYTE_COUNT == 298
    assert hashlib.sha256(result["nf_raw"]).hexdigest() == (
        INTERSECTION.A1_NF_SHA256)
    assert_complete_selection(
        result["fusion_batch"], result["fusion_selection"])
    assert_complete_selection(
        result["braiding_batch"], result["braiding_selection"])

    fusion_selection = result["fusion_selection"]
    braiding_selection = result["braiding_selection"]
    fusion_sibling = fusion_selection["siblings"][0][0]
    braiding_sibling = braiding_selection["siblings"][0][0]
    rejects(
        lambda: INTERSECTION._require_snapshot_selected_proposal(
            fusion_selection, fusion_sibling["artifact_id"]),
        "the other retained F proposal as the A1 NF match")
    rejects(
        lambda: INTERSECTION._require_snapshot_selected_proposal(
            braiding_selection, braiding_sibling["artifact_id"]),
        "the other retained R proposal as the A1 NFR match")

    # Removing an unselected proposal is forbidden even though the selected
    # exact match is still present: complete normal-return retention precedes
    # selection.
    changed = artifacts(result["fusion_batch"])
    del changed[fusion_sibling["artifact_id"]]
    rejects(
        lambda: validate_fusion(
            clone_batch(result["fusion_batch"], changed), result["nf_raw"]),
        "a batch with its unselected F presentation deleted")

    changed = artifacts(result["braiding_batch"])
    del changed[braiding_sibling["artifact_id"]]
    rejects(
        lambda: validate_braiding(
            clone_batch(result["braiding_batch"], changed), result["a1_raw"]),
        "a batch with its unselected R presentation deleted")

    changed = artifacts(result["fusion_batch"])
    del changed[selected_origin_id(
        result["fusion_batch"], fusion_selection)]
    rejects(
        lambda: validate_fusion(
            clone_batch(result["fusion_batch"], changed), result["nf_raw"]),
        "a batch with a selected F origin deleted")

    # Cross two content-bound origins without changing their artifact
    # addresses.  Canonical parsing alone is insufficient; owner identity and
    # exact bytes must still fail closed.
    origin_ids = fusion_selection["origin_ids"]
    assert len(origin_ids) == 2
    changed = artifacts(result["fusion_batch"])
    changed[origin_ids[0]] = changed[origin_ids[1]]
    rejects(
        lambda: validate_fusion(
            clone_batch(result["fusion_batch"], changed), result["nf_raw"]),
        "cross-assigned proposal-origin bytes")

    changed = artifacts(result["fusion_batch"])
    selected_id = fusion_selection["selected_reference"]["artifact_id"]
    changed[selected_id] = changed[selected_id] + b"\n"
    rejects(
        lambda: validate_fusion(
            clone_batch(result["fusion_batch"], changed), result["nf_raw"]),
        "mutated selected F bytes under the frozen artifact identity")

    changed = artifacts(result["braiding_batch"])
    r_selected_id = braiding_selection["selected_reference"]["artifact_id"]
    changed[r_selected_id] = changed[r_selected_id][:-1] + b" "
    rejects(
        lambda: validate_braiding(
            clone_batch(result["braiding_batch"], changed), result["a1_raw"]),
        "mutated selected R bytes under the frozen artifact identity")

    a1_reference = result["a1_snapshot"]["proposal_references"][0]
    assert braiding_selection["selected_reference"] == a1_reference
    assert braiding_selection["selected_raw"] == result["a1_raw"]
    assert result["scalar_root_id"] != result["a1_root_id"]
    assert set(result["scalar_origin_ids"]).isdisjoint(
        result["a1_origin_ids"])
    assert not (
        (set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | {"KB_DIR"}) &
        set(result["clean_environment"]))

    scalar_records = result["scalar_records"]
    a1_records = result["a1_records"]
    assert len(scalar_records) == len(a1_records) == 2
    for scalar, a1 in zip(scalar_records, a1_records):
        assert scalar["canonical_identity"]["payload"][
            "logical_coordinates"] == a1["canonical_identity"]["payload"][
                "logical_coordinates"]
    assert set(result["logical_identity_bytes"]) == {
        "F/N", "F/F", "R/N", "R/F", "R/R"}
    assert_no_authority(result["authority_boundary"])

    print(
        "solver_verifier_scalar_a1_exact_intersection_fixture_test: real "
        "source-blind A1-L1 and scalar N->F->R routes intersect at the "
        "frozen 298-byte NF and 377-byte NFR presentations; both complete "
        "two-proposal scalar batches retain their unselected siblings, the "
        "selected presentations verify and close through distinct real CR-1 "
        "roots/origins, logical identity bytes and typed references agree, "
        "mutation/deletion/cross-origin controls fail closed, and no C6/C7/"
        "identity/release/admission/writer authority is claimed")


if __name__ == "__main__":
    main()
