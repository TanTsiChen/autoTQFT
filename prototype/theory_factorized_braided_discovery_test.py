#!/usr/bin/env python3
"""Cheap controls for the thin structured-ansatz braided composition."""

import contextlib
import io
import os
import tempfile

import canonical_identity as CI
import theory_factorized_braided_discovery as PIPELINE
import theory_factorized_fusion_discovery_test as FIXTURE


REPO = FIXTURE.REPO


def _reject(action, label):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("factorized braided composition accepted " + label)


def _without_runtime_unresolved(root, source_file, output):
    original_snapshot = PIPELINE.BASE.CAMPAIGN.current_code_snapshot
    original_supported = PIPELINE.IDENTITY.BRAIDED._supported
    PIPELINE.BASE.CAMPAIGN.current_code_snapshot = (
        lambda *_args, **_keywords: FIXTURE._snapshot())
    PIPELINE.IDENTITY.BRAIDED._supported = lambda _context: False
    try:
        return PIPELINE.run(
            source_file, root=root, output_dir=output, repo=REPO,
            environment={})
    finally:
        PIPELINE.BASE.CAMPAIGN.current_code_snapshot = original_snapshot
        PIPELINE.IDENTITY.BRAIDED._supported = original_supported


def _fake_positive(root, source_file, output):
    original_snapshot = PIPELINE.BASE.CAMPAIGN.current_code_snapshot
    original_run = PIPELINE.IDENTITY.run
    original_validate = PIPELINE.IDENTITY.validate_immediate_run_output
    calls = []

    def identity_run(_campaign, *, output_dir, **_keywords):
        calls.append("braided-discovery-plus-sp2")
        os.makedirs(output_dir)
        parent = {
            "schema": "synthetic-braided-result@testing-only",
            "result_id": "synthetic-braided-result",
            "body": {
                "outcome": "VERIFIED_BRAIDED_POSITIVE",
                "fusion_attempt": {},
                "braiding_attempts": [{
                    "status": "COMPLETED", "attempt": {},
                }],
            },
        }
        with open(os.path.join(
                output_dir, PIPELINE.IDENTITY.BRAIDED.RESULT_FILE),
                "wb") as handle:
            handle.write(CI.canonical_bytes(parent))
        return {
            "schema": "synthetic-braided-identity@testing-only",
            "result_id": "synthetic-braided-identity",
            "body": {"outcome": "EXACT_IDENTITY_ESTABLISHED"},
        }

    PIPELINE.BASE.CAMPAIGN.current_code_snapshot = (
        lambda *_args, **_keywords: FIXTURE._snapshot())
    PIPELINE.IDENTITY.run = identity_run
    PIPELINE.IDENTITY.validate_immediate_run_output = (
        lambda *_args, **_keywords: None)
    try:
        result = PIPELINE.run(
            source_file, root=root, output_dir=output, repo=REPO,
            environment={})
    finally:
        PIPELINE.BASE.CAMPAIGN.current_code_snapshot = original_snapshot
        PIPELINE.IDENTITY.run = original_run
        PIPELINE.IDENTITY.validate_immediate_run_output = original_validate
    return result, calls


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert PIPELINE.main([]) == 0
    assert stream.getvalue() == (
        "factorized braided discovery: UNRUN "
        "(explicit run command required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-") as root:
        source_file = FIXTURE._source(
            root, blocking_profile="braided_fusion_category")
        unresolved_output = os.path.join(root, "unresolved")
        unresolved = _without_runtime_unresolved(
            root, source_file, unresolved_output)
        assert unresolved["stage"] == "CAUSAL_BRAIDED_UNRESOLVED"
        assert unresolved["braided_result"]["outcome"] == "UNRESOLVED"
        assert unresolved["identity_result"]["outcome"] == "UNRESOLVED"
        assert unresolved["execution_accounting"] == {
            "ansatz_exactifier_invocation_count": 1,
            "campaign_builder_invocation_count": 1,
            "braided_discovery_invocation_count": 1,
            "fusion_completed_attempt_count": 0,
            "braiding_completed_attempt_count": 0,
            "sp2_identity_invocation_count": 0,
            "independent_c7_invocation_count": 0,
        }
        assert PIPELINE.reopen(
            source_file, root=root, output_dir=unresolved_output,
            repo=REPO) == unresolved

        identity_path = os.path.join(
            unresolved_output, PIPELINE._BRAIDED_DIRECTORY,
            PIPELINE.IDENTITY.RESULT_FILE)
        identity_raw = open(identity_path, "rb").read()
        with open(identity_path, "ab") as handle:
            handle.write(b" ")
        _reject(
            lambda: PIPELINE.reopen(
                source_file, root=root, output_dir=unresolved_output,
                repo=REPO),
            "a changed durable identity result")
        with open(identity_path, "wb") as handle:
            handle.write(identity_raw)
        assert PIPELINE.reopen(
            source_file, root=root, output_dir=unresolved_output,
            repo=REPO) == unresolved

        positive_output = os.path.join(root, "positive")
        positive, calls = _fake_positive(root, source_file, positive_output)
        assert calls == ["braided-discovery-plus-sp2"]
        assert positive["stage"] == "EXACT_BRAIDED_IDENTITY_RETURNED"
        assert positive["braided_result"]["outcome"] == (
            "VERIFIED_BRAIDED_POSITIVE")
        assert positive["identity_result"]["outcome"] == (
            "EXACT_IDENTITY_ESTABLISHED")
        assert positive["execution_accounting"] == {
            "ansatz_exactifier_invocation_count": 1,
            "campaign_builder_invocation_count": 1,
            "braided_discovery_invocation_count": 1,
            "fusion_completed_attempt_count": 1,
            "braiding_completed_attempt_count": 1,
            "sp2_identity_invocation_count": 1,
            "independent_c7_invocation_count": 0,
        }
        assert all(
            positive[field] is False for field in (
                "scientific_authority", "execution_authority",
                "resume_authority", "standalone_evidence_authority",
                "category_validity_authority",
                "category_existence_authority",
                "category_identity_authority", "equivalence_authority",
                "novelty_authority", "admission_authority",
                "release_authority", "writer_authority",
                "product_authority"))
        assert not os.path.lexists(os.path.join(
            positive_output, "result.json"))
        assert not os.path.lexists(os.path.join(
            positive_output, "COMPLETE.json"))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-fusion-reject-") as root:
        source_file = FIXTURE._source(root)
        _reject(
            lambda: PIPELINE.run(
                source_file, root=root,
                output_dir=os.path.join(root, "output"), repo=REPO,
                environment={}),
            "a fusion-only claim on the braided route")
        assert not os.path.lexists(os.path.join(root, "output"))

    source_text = open(PIPELINE.__file__, encoding="utf-8").read()
    for forbidden in (
            "subprocess", "supervise_scalar_fusion",
            "supervise_scalar_braiding", "verify_many", "_run_kernel"):
        assert forbidden not in source_text
    assert source_text.count("IDENTITY.run(") == 1
    assert "COMPLETE.json" not in source_text
    print(
        "theory_factorized_braided_discovery_test=PASS "
        "shared_prepare=1 braided_owner=1 sp2=0-or-1 "
        "independent_c7=0 aggregate_persistence=false authority=false")


if __name__ == "__main__":
    main()
