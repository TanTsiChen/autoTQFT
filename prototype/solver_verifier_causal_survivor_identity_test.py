#!/usr/bin/env python3
"""Focused real E2E for one archive-qualified braided survivor identity."""

import copy
import os
import tempfile
import types
from unittest.mock import patch

from autotqft.identity import complete_scalar as LIVE_IDENTITY
from autotqft.evidence import exact_json as CI
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_causal_category_attempt_test as FIXTURE
import solver_verifier_causal_proposal_campaign as PROPOSER
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_campaign as VERIFIER
from autotqft.verification import closed_object as OBJECT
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


def _check_shared_character_validation():
    # One exact primitive left kernel, proved without reconstructing a Smith
    # decomposition. These controls also cover the newly shared public seam.
    matrix = [[1, 0], [0, 1], [1, 1]]
    signature = {
        "schema": "scalar-gauge-orbit-signature@v2",
        "lattice_canonicalization": "autotqft-saturated-row-hnf@v1",
        "support_pattern": [1, 1, 1],
        "saturated_kernel_basis": [[1, 1, -1]],
        "invariant_vector": [{"rat": [1, 1]}],
    }
    validate = LIVE_IDENTITY.validate_lattice_signature
    assert validate(CI.canonical_json(signature), 3, matrix) == signature
    for basis in ([[2, 2, -2]], [[1, 1, 1]], [[-1, -1, 1]], []):
        changed = copy.deepcopy(signature)
        changed["saturated_kernel_basis"] = basis
        _must_raise_exact(
            lambda: validate(CI.canonical_json(changed), 3, matrix),
            LIVE_IDENTITY.CompleteScalarIdentityDisagreement)
    for value in ({"rat": [2, 2]}, {"rat": [1, 0]},
                  {"coeffs": [-1, 0, 1], "root_index": 1,
                   "root_order": "real_imag_lex_exact@v1"}):
        changed = copy.deepcopy(signature)
        changed["invariant_vector"] = [value]
        _must_raise_exact(
            lambda: validate(CI.canonical_json(changed), 3, matrix),
            LIVE_IDENTITY.CompleteScalarIdentityDisagreement)
    for count, rows in ((True, matrix), (2, matrix), (3, matrix[:2]),
                        (3, matrix + [[0, 0]])):
        _must_raise_exact(
            lambda: validate(CI.canonical_json(signature), count, rows),
            LIVE_IDENTITY.CompleteScalarIdentityDisagreement)


def _check_complete_kernel_projection(spec_raw, kernel):
    # Reading one complete kernel must validate the R identity and its exact
    # F projection, not parse the same large signatures at every join.
    with patch.object(LIVE_IDENTITY.SPINE, "_canonical_signature",
                      wraps=LIVE_IDENTITY.SPINE._canonical_signature) as signatures:
        assert LIVE_IDENTITY.validate_complete_scalar_braided_identity_kernel(spec_raw, kernel) == kernel
        assert signatures.call_count == 2
    for field in ("semantic_subject", "fusion_semantic_parent"):
        for key, value in (("id", "SP2-sha256-" + "0" * 64),
                           ("namespace", "BR"), ("unexpected", False)):
            changed = copy.deepcopy(kernel)
            changed[field][key] = value
            _must_raise_exact(lambda: LIVE_IDENTITY.validate_complete_scalar_braided_identity_kernel(
                spec_raw, changed), LIVE_IDENTITY.CompleteScalarIdentityDisagreement)
        for key, value in (("level", "F" if field == "semantic_subject" else "R"),
                           ("canonical_f_orbit_signature", "{}"), ("unexpected", False)):
            changed = copy.deepcopy(kernel)
            identity = changed[field]
            payload = {**identity["payload"], key: value}
            changed[field] = CI.mint_identity(identity["domain"], identity["namespace"], payload)
            _must_raise_exact(lambda: LIVE_IDENTITY.validate_complete_scalar_braided_identity_kernel(
                spec_raw, changed), LIVE_IDENTITY.CompleteScalarIdentityDisagreement)


def main():
    _check_shared_character_validation()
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

            # Development differential against the live scalar identity owner.
            # Category validity is established above on the same frozen bytes;
            # neither identity path is an independent coherence verifier.
            differential = LIVE_IDENTITY.compute_complete_scalar_braided_identity_kernel(
                ATTEMPT._reopen_archive_qualified_verification(braided)["proposal_raw"])
            assert differential["semantic_subject"] == body[
                "semantic_subject"]
            assert differential["fusion_semantic_parent"] == body[
                "fusion_semantic_parent"]
            _check_complete_kernel_projection(
                ATTEMPT._reopen_archive_qualified_verification(braided)["proposal_raw"], differential)
            original_kernel = CI.canonical_bytes(body["kernel"])
            with patch.object(LIVE_IDENTITY.SPINE, "_canonical_signature",
                              wraps=LIVE_IDENTITY.SPINE._canonical_signature) as signatures:
                assert IDENTITY._validate_kernel(body["kernel"], body["logical_r"]) == body["kernel"]
                assert signatures.call_count == 2
            assert CI.canonical_bytes(body["kernel"]) == original_kernel
            for invalid in (False, 1, None):
                changed = {**body["kernel"], "upstream_validity_receipts_consumed_by_python": invalid}
                _must_raise_exact(lambda: IDENTITY._validate_kernel(changed, body["logical_r"]),
                                  IDENTITY.CausalSurvivorIdentityDisagreement)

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

            original_binding = IDENTITY._implementation_binding
            def unavailable_source():
                raise IDENTITY.CausalSurvivorIdentityUnavailable("retired source")
            IDENTITY._implementation_binding = unavailable_source
            try:
                assert IDENTITY._validate_document(document) == document
                assert IDENTITY.validate_immediate_result(result) == document
            finally:
                IDENTITY._implementation_binding = original_binding
            for field, value in (("file", "../outside.py"), ("file", "/outside.py"),
                    ("byte_length", True), ("byte_length", -1), ("sha256", "x" * 64)):
                damaged = copy.deepcopy(document)
                damaged["body"]["implementation"]["files"][0][field] = value
                damaged["result_id"] = IDENTITY._result_id(damaged["body"])
                _must_fail(lambda: IDENTITY._validate_document(damaged))

            original_run = IDENTITY.subprocess.run
            try:
                IDENTITY.subprocess.run = lambda *_args, **_kwargs: (
                    types.SimpleNamespace(
                        returncode=7, stdout="", stderr="worker stopped"))
                _must_raise_exact(
                    lambda: IDENTITY.resolve_braided_survivor_identity(
                        fusion, braided, environment=dict(os.environ)),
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
    assert "ScalarIdentity.braided_orbit_batch" in driver
    assert "Spine.jl" not in driver and "Solve.jl" not in driver
    print(
        "solver_verifier_causal_survivor_identity_test: one archive-qualified "
        "F-to-R survivor produced one exact scalar SP2 identity without "
        "rerunning C4/C5; the live scalar identity owner agreed as a "
        "development differential, and novelty/admission/release/product "
        "authority remained false")


if __name__ == "__main__":
    main()
