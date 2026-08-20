#!/usr/bin/env python3
"""Focused known-match E2E for the current own-canon reference lane."""

import copy
import os
import tempfile

import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_category_attempt_test as FIXTURE
import solver_verifier_causal_proposal_campaign as PROPOSER
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as VERIFIER
import solver_verifier_own_canon_scalar_reference as REFERENCE
import canonical_identity as CI


def _must_fail(action, expected=REFERENCE.OwnCanonReferenceRejected):
    try:
        action()
    except expected as exc:
        if type(exc) is expected:
            return
        raise AssertionError("reference lane collapsed an error subtype")
    raise AssertionError("reference lane accepted an off-contract input")


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_own_canon_scalar_reference_test: runtime "
            "unavailable; no scientific verdict")
        return

    # Classification changes are intentionally irrelevant.  Current C4/C5,
    # not a historical label, supplies the local-validity evidence.
    _f_filename, _f_raw, f_entry = REFERENCE._read_entry(
        "SOLVED:R1_001/1")
    _r_filename, _r_raw, r_entry = REFERENCE._read_entry(
        "SOLVED:R1_001/1/R1")
    changed_classification = copy.deepcopy(f_entry)
    changed_classification["classification"] = {
        "type": "UNRESOLVED", "profile": "metadata-only-test"}
    baseline_specs = REFERENCE._specs_from_entries(f_entry, r_entry)
    assert REFERENCE._specs_from_entries(
        changed_classification, r_entry) == baseline_specs

    changed_parent = copy.deepcopy(r_entry)
    changed_parent["parent_payload_sha256"] = "0" * 64
    _must_fail(lambda: REFERENCE._specs_from_entries(
        f_entry, changed_parent))

    approximate_root = copy.deepcopy(f_entry)
    approximate_root["payload"]["object"]["F"] = {
        "1|1|1|1|1|1": {
            "coeffs": [1, 0, 1], "re": 0.0, "im": 1.0}}
    _must_fail(
        lambda: REFERENCE._specs_from_entries(approximate_root, r_entry),
        REFERENCE.OwnCanonReferenceUnresolved)

    n_document = FIXTURE.rank_one_n("own-canon-known-match")
    n_raw = CI.canonical_bytes(n_document)
    n_reference = CONTRACT.artifact_reference(
        "own-canon-known-match-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-own-canon-known-match-") as temporary:
        proposer = PROPOSER.CausalProposalCampaignSession(
            session_nonce="own-canon-known-match")
        try:
            with VERIFIER.LocalVerificationCampaignSession() as verifier:
                rank_one_reference = REFERENCE.build_reference_identity(
                    "SOLVED:R1_001/1", "SOLVED:R1_001/1/R1", verifier)
                rank_two_reference = REFERENCE.build_reference_identity(
                    "SOLVED:R2_001/1", "SOLVED:R2_001/1/R1", verifier)

                fusion_attempt = ATTEMPT.supervise_scalar_fusion(
                    n_reference, n_raw, base_directory=temporary,
                    attempt_nonce="own-canon-known-match-fusion-0001",
                    invocation_ordinal=1, proposal_session=proposer,
                    source_mode="synthetic_regression")
                fusion_rows = fusion_attempt.verify_many(
                    verifier_session=verifier)
                assert len(fusion_rows) == 1
                fusion = fusion_rows[0]
                assert fusion.receipt["body"]["outcome"] == "PROVED"

                braided_attempt = ATTEMPT.supervise_scalar_braiding(
                    fusion, base_directory=temporary,
                    attempt_nonce="own-canon-known-match-braiding-0002",
                    invocation_ordinal=2, proposal_session=proposer,
                    source_mode="synthetic_regression")
                braided_rows = braided_attempt.verify_many(
                    parent_verification=fusion, verifier_session=verifier)
                assert len(braided_rows) == 1
                braided = braided_rows[0]
                assert braided.receipt["body"]["outcome"] == "PROVED"

            survivor = SURVIVOR.resolve_braided_survivor_identity(
                fusion, braided)
            known = REFERENCE.compare_survivor_to_reference(
                survivor, rank_one_reference)
            assert known["body"]["outcome"] == "EXACT_EQUIVALENT"
            assert known["body"]["proof_kind"] == (
                "COMPLETE_SCALAR_SP2_IDENTITY_EQUALITY")
            assert known["body"][
                "pairwise_reference_disposition_established"] is True
            assert known["body"]["novelty_authority"] is False
            assert known["body"]["release_authority"] is False

            distinct = REFERENCE.compare_survivor_to_reference(
                survivor, rank_two_reference)
            assert distinct["body"]["outcome"] == "EXACT_DISTINCT"
            assert distinct["body"]["proof_kind"] == (
                "COMPLETE_SCALAR_SP2_IDENTITY_SEPARATION")
            assert distinct["body"]["reference_scope_completeness_authority"] \
                is False
            assert distinct["body"]["novelty_authority"] is False

            forged_source = rank_one_reference.document
            forged_source["body"]["source_f_entry"]["sha256"] = "0" * 64
            forged_source["result_id"] = REFERENCE._result_id(
                forged_source["body"])
            _must_fail(lambda: REFERENCE._validate_document(forged_source))

            crossed_receipts = rank_one_reference.document
            crossed_receipts["body"]["fusion_receipt"] = copy.deepcopy(
                crossed_receipts["body"]["braided_receipt"])
            crossed_receipts["result_id"] = REFERENCE._result_id(
                crossed_receipts["body"])
            _must_fail(lambda: REFERENCE._validate_document(crossed_receipts))

            forged_outcome = copy.deepcopy(known)
            forged_outcome["body"]["outcome"] = "EXACT_DISTINCT"
            forged_outcome["body"]["proof_kind"] = (
                "COMPLETE_SCALAR_SP2_IDENTITY_SEPARATION")
            forged_outcome["comparison_id"] = (
                "survivor-own-canon-comparison-sha256:" +
                REFERENCE._sha256(
                    b"autoTQFT\0survivor-own-canon-pair-comparison@v1\0" +
                    REFERENCE._canonical_bytes(forged_outcome["body"])))
            _must_fail(lambda: REFERENCE._validate_comparison(
                forged_outcome, survivor, rank_one_reference))

            forged_authority = copy.deepcopy(known)
            forged_authority["body"]["authority"] = (
                "one_pair_disposition_with_escalated_scope")
            forged_authority["comparison_id"] = (
                "survivor-own-canon-comparison-sha256:" +
                REFERENCE._sha256(
                    b"autoTQFT\0survivor-own-canon-pair-comparison@v1\0" +
                    REFERENCE._canonical_bytes(forged_authority["body"])))
            _must_fail(lambda: REFERENCE._validate_comparison(
                forged_authority, survivor, rank_one_reference))

            forged_release = copy.deepcopy(known)
            forged_release["body"]["release_authority"] = True
            forged_release["comparison_id"] = (
                "survivor-own-canon-comparison-sha256:" +
                REFERENCE._sha256(
                    b"autoTQFT\0survivor-own-canon-pair-comparison@v1\0" +
                    REFERENCE._canonical_bytes(forged_release["body"])))
            _must_fail(lambda: REFERENCE._validate_comparison(
                forged_release, survivor, rank_one_reference))

            forged_extra = copy.deepcopy(known)
            forged_extra["body"]["census_authority"] = False
            forged_extra["comparison_id"] = (
                "survivor-own-canon-comparison-sha256:" +
                REFERENCE._sha256(
                    b"autoTQFT\0survivor-own-canon-pair-comparison@v1\0" +
                    REFERENCE._canonical_bytes(forged_extra["body"])))
            _must_fail(lambda: REFERENCE._validate_comparison(
                forged_extra, survivor, rank_one_reference))

            _must_fail(lambda: REFERENCE.compare_survivor_to_reference(
                rank_one_reference, survivor))
            try:
                copy.copy(rank_one_reference)
            except TypeError:
                pass
            else:
                raise AssertionError("process-local reference result was copied")
        finally:
            proposer.close()

    print(
        "solver_verifier_own_canon_scalar_reference_test: current C4/C5 "
        "reverified two real rational own-canon F/R pairs; the source-blind "
        "rank-one survivor matched the rank-one reference and was exactly "
        "distinct from rank two through the shared SP2 identity, while "
        "classification, approximate-root, reference-scope, novelty, "
        "admission, release, writer, and product authority stayed outside "
        "the lane")


if __name__ == "__main__":
    main()
