#!/usr/bin/env python3
"""Focused real E2E for one archive-qualified braided survivor identity."""

import copy
import os
import tempfile
import types

import atlas_r_scalar_subject as DIFFERENTIAL
import canonical_identity as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_category_attempt_test as FIXTURE
import solver_verifier_causal_proposal_campaign as PROPOSER
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as VERIFIER
import solver_verifier_object_executor as OBJECT
import solver_verifier_braided_child_executor as CHILD


def _must_fail(action, expected=(
        IDENTITY.CausalSurvivorIdentityRejected,
        IDENTITY.CausalSurvivorIdentityDisagreement,
        ValueError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract survivor identity was accepted")


def _must_raise_exact(action, expected):
    try:
        action()
    except expected as exc:
        if type(exc) is expected:
            return
        raise AssertionError("survivor identity raised a collapsed subtype")
    raise AssertionError("survivor identity did not raise " + expected.__name__)


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "solver_verifier_causal_survivor_identity_test: runtime "
            "unavailable; no scientific verdict")
        return

    n_document = FIXTURE.rank_one_n("causal-survivor-identity")
    n_raw = CI.canonical_bytes(n_document)
    n_reference = CONTRACT.artifact_reference(
        "causal-survivor-identity-rank-one-n",
        "complete-exact-n-presentation@v1", n_raw)

    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-survivor-identity-") as temporary:
        proposer = PROPOSER.CausalProposalCampaignSession(
            session_nonce="causal-survivor-identity")
        try:
            fusion_attempt = ATTEMPT.supervise_scalar_fusion(
                n_reference, n_raw, base_directory=temporary,
                attempt_nonce="survivor-identity-fusion-0001",
                invocation_ordinal=1, proposal_session=proposer,
                source_mode="synthetic_regression")
            with VERIFIER.LocalVerificationCampaignSession() as verifier:
                fusion_rows = fusion_attempt.verify_many(
                    verifier_session=verifier)
                assert len(fusion_rows) == 1
                fusion = fusion_rows[0]
                assert fusion.receipt["body"]["outcome"] == "PROVED"
                braided_attempt = ATTEMPT.supervise_scalar_braiding(
                    fusion, base_directory=temporary,
                    attempt_nonce="survivor-identity-braiding-0002",
                    invocation_ordinal=2, proposal_session=proposer,
                    source_mode="synthetic_regression")
                braided_rows = braided_attempt.verify_many(
                    parent_verification=fusion, verifier_session=verifier)
                assert len(braided_rows) == 1
                braided = braided_rows[0]
                assert braided.receipt["body"]["outcome"] == "PROVED"

            original_object = OBJECT.execute_closed_presentation
            original_child = CHILD.execute_braided_child_presentation

            def forbidden_algebra(*_arguments, **_keywords):
                raise AssertionError(
                    "survivor identity reran local category algebra")

            OBJECT.execute_closed_presentation = forbidden_algebra
            CHILD.execute_braided_child_presentation = forbidden_algebra
            try:
                result = IDENTITY.resolve_braided_survivor_identity(
                    fusion, braided)
                IDENTITY.validate_immediate_result(result)
            finally:
                OBJECT.execute_closed_presentation = original_object
                CHILD.execute_braided_child_presentation = original_child

            document = result.document
            body = document["body"]
            assert result.one_presentation_orbit_identity_established
            assert result.novelty_authority is False
            assert result.admission_authority is False
            assert result.product_authority is False
            assert body["kernel"]["local_category_algebra_recomputed"] is False
            assert body["kernel"]["reference_catalogue_loaded"] is False
            assert body["kernel"][
                "pairwise_reference_comparison_computed"] is False
            assert body["persistent_artifact_emitted"] is False
            assert body["semantic_subject"]["payload"]["level"] == "R"
            assert body["fusion_semantic_parent"]["payload"]["level"] == "F"

            # Development assurance only: the older standalone route reruns
            # local validity before applying the same shared orbit core.  Its
            # identical SP2 output qualifies the new no-algebra hot path; the
            # production path above does not execute this differential.
            differential = DIFFERENTIAL._run_kernel(body["logical_r"])
            assert differential["semantic_subject"] == body[
                "semantic_subject"]
            assert differential["fusion_semantic_parent"] == body[
                "fusion_semantic_parent"]

            _must_fail(lambda: IDENTITY.validate_immediate_result(object()))
            _must_fail(lambda: IDENTITY.resolve_braided_survivor_identity(
                braided, fusion))

            escalated = copy.deepcopy(document)
            escalated["body"]["novelty_authority"] = True
            escalated["result_id"] = IDENTITY._result_id(escalated["body"])
            _must_fail(lambda: IDENTITY._validate_document(escalated))

            changed_subject = copy.deepcopy(document)
            changed_subject["body"]["semantic_subject"] = copy.deepcopy(
                changed_subject["body"]["fusion_semantic_parent"])
            changed_subject["result_id"] = IDENTITY._result_id(
                changed_subject["body"])
            _must_fail(lambda: IDENTITY._validate_document(changed_subject))

            changed_lineage = copy.deepcopy(document)
            changed_lineage["body"]["logical_f"] = copy.deepcopy(
                changed_lineage["body"]["logical_n"])
            changed_lineage["result_id"] = IDENTITY._result_id(
                changed_lineage["body"])
            _must_fail(lambda: IDENTITY._validate_document(changed_lineage))

            original_run = IDENTITY.subprocess.run
            try:
                IDENTITY.subprocess.run = lambda *_args, **_kwargs: (
                    types.SimpleNamespace(
                        returncode=7, stdout="", stderr="worker stopped"))
                _must_raise_exact(
                    lambda: IDENTITY._run_kernel(
                        b"{}", dict(os.environ)),
                    IDENTITY.CausalSurvivorIdentityUnavailable)
            finally:
                IDENTITY.subprocess.run = original_run

            original_reopen = (
                ATTEMPT._reopen_archive_qualified_verification)

            def unavailable_archive(_verification):
                raise OSError("archive unavailable")

            try:
                ATTEMPT._reopen_archive_qualified_verification = (
                    unavailable_archive)
                _must_raise_exact(
                    lambda: IDENTITY.resolve_braided_survivor_identity(
                        fusion, braided),
                    IDENTITY.CausalSurvivorIdentityUnavailable)
            finally:
                ATTEMPT._reopen_archive_qualified_verification = (
                    original_reopen)

            try:
                copy.copy(result)
            except TypeError:
                pass
            else:
                raise AssertionError("process-local identity result was copied")
        finally:
            proposer.close()

    driver = open(IDENTITY.JULIA_DRIVER, encoding="utf-8").read()
    assert "_certify_scalar_fusion_loaded" not in driver
    assert "_certify_scalar_braided_loaded" not in driver
    assert "ScalarOrbitIdentity.braided_orbit_fields" in driver
    print(
        "solver_verifier_causal_survivor_identity_test: one archive-qualified "
        "F-to-R survivor produced one exact scalar SP2 identity without "
        "rerunning C4/C5; the older validity-replaying route agreed as a "
        "development differential, and novelty/admission/release/product "
        "authority remained false")


if __name__ == "__main__":
    main()
