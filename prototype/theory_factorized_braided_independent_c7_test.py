#!/usr/bin/env python3
"""Cheap controls for the factorized braided independent-C7 composition."""

import contextlib
import io
import os
import tempfile

import canonical_identity as CI
import theory_factorized_braided_independent_c7 as PIPELINE


def _replay(level, logical, subject):
    return {
        "schema": PIPELINE.C7.MATH_SCHEMA,
        "body": {
            "level": level,
            "logical_presentation": logical,
            "primary_semantic_subject": subject,
            "based_ring_automorphism_order": 6,
            "complete_sp2_envelope_agreement": True,
            "category_algebra_recomputed": False,
            "solver_invoked": False,
            "admission_authority": False,
            "released_authority": False,
            "writer_authority": False,
            "product_authority": False,
        },
    }


def _predecessor(stage="EXACT_BRAIDED_IDENTITY_RETURNED"):
    return {
        "profile": "predecessor",
        "stage": stage,
        "execution_accounting": {
            "ansatz_exactifier_invocation_count": 1,
            "campaign_builder_invocation_count": 1,
            "braided_discovery_invocation_count": 1,
            "fusion_completed_attempt_count": 1,
            "braiding_completed_attempt_count": 1,
            "sp2_identity_invocation_count": 1,
            "independent_c7_invocation_count": 0,
        },
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
        "standalone_evidence_authority": False,
        "category_validity_authority": False,
        "category_existence_authority": False,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "novelty_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def _exercise(root, *, unresolved=False):
    output = os.path.join(root, "output")
    result_root = os.path.join(output, PIPELINE.BRAIDED._BRAIDED_DIRECTORY)
    os.makedirs(result_root)
    campaign = os.path.join(output, PIPELINE.BRAIDED.BASE._CAMPAIGN_FILE)
    open(campaign, "wb").close()
    logical_f = {"id": "logical-f"}
    logical_r = {"id": "logical-r"}
    fusion_subject = {"id": "fusion-subject"}
    braided_subject = {"id": "braided-subject"}
    identity = {
        "schema": "synthetic-braided-identity@testing-only",
        "body": {
            "survivor_identity_result": {
                "body": {
                    "logical_f": logical_f,
                    "logical_r": logical_r,
                    "fusion_semantic_parent": fusion_subject,
                    "semantic_subject": braided_subject,
                },
            },
        },
    }
    with open(os.path.join(result_root, PIPELINE.IDENTITY.RESULT_FILE),
              "wb") as handle:
        handle.write(CI.canonical_bytes(identity))

    original_braided = PIPELINE.BRAIDED.run
    original_validate = PIPELINE.IDENTITY.validate_result
    original_replay = PIPELINE.C7.replay_category_identity
    calls = []

    def replay(logical, subject, *, level):
        calls.append((level, logical, subject))
        return _replay(level, logical, subject)

    PIPELINE.BRAIDED.run = lambda *_args, **_keywords: _predecessor(
        "CAUSAL_BRAIDED_UNRESOLVED" if unresolved else
        "EXACT_BRAIDED_IDENTITY_RETURNED")
    PIPELINE.IDENTITY.validate_result = (
        lambda document, *_args, **_keywords: document)
    PIPELINE.C7.replay_category_identity = replay
    try:
        result = PIPELINE.run(
            "source.json", root=root, output_dir=output, repo=root,
            environment=None)
    finally:
        PIPELINE.BRAIDED.run = original_braided
        PIPELINE.IDENTITY.validate_result = original_validate
        PIPELINE.C7.replay_category_identity = original_replay
    return result, calls


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert PIPELINE.main([]) == 0
    assert stream.getvalue() == (
        "factorized braided independent C7: UNRUN "
        "(explicit run command required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-c7-") as root:
        result, calls = _exercise(root)
        assert [row[0] for row in calls] == ["F", "R"]
        assert calls[0][1:] == ({"id": "logical-f"}, {
            "id": "fusion-subject"})
        assert calls[1][1:] == ({"id": "logical-r"}, {
            "id": "braided-subject"})
        assert result["profile"] == PIPELINE.PROFILE
        assert result["stage"] == "INDEPENDENT_BRAIDED_C7_RETURNED"
        assert [row["level"] for row in result[
            "independent_c7_replays"]] == ["F", "R"]
        assert result["execution_accounting"][
            "independent_c7_invocation_count"] == 2
        assert all(
            result[field] is False for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_evidence_authority",
                "category_validity_authority",
                "category_existence_authority",
                "category_identity_authority", "equivalence_authority",
                "novelty_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-c7-unresolved-") as root:
        result, calls = _exercise(root, unresolved=True)
        assert calls == []
        assert result["stage"] == "CAUSAL_BRAIDED_UNRESOLVED"
        assert result["independent_c7_replays"] == []
        assert result["execution_accounting"][
            "independent_c7_invocation_count"] == 0

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-c7-environment-") as root:
        try:
            PIPELINE.run(
                "source.json", root=root, output_dir=os.path.join(root, "out"),
                repo=root, environment={})
        except PIPELINE.FactorizedBraidedIndependentC7Rejected:
            pass
        else:
            raise AssertionError("factorized C7 accepted a split runtime")
        assert not os.path.lexists(os.path.join(root, "out"))

    source = open(PIPELINE.__file__, encoding="utf-8").read()
    for forbidden in (
            "subprocess", "supervise_scalar_fusion",
            "supervise_scalar_braiding", "verify_many", "_run_evaluator",
            "COMPLETE.json"):
        assert forbidden not in source
    assert source.count("C7.replay_category_identity(") == 2
    print(
        "theory_factorized_braided_independent_c7_test=PASS "
        "braided_owner=1 independent_c7=2 aggregate_persistence=false "
        "authority=false")


if __name__ == "__main__":
    main()
