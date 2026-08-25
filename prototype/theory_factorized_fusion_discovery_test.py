#!/usr/bin/env python3
"""Cheap controls for the thin structured-ansatz fusion composition."""

import contextlib
import io
import os
import subprocess
import tempfile

import canonical_identity as CI
import theory_candidate as CANDIDATE
import theory_factorized_fusion_discovery as PIPELINE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _reject(action, label):
    try:
        action()
    except (ValueError, RuntimeError):
        return
    raise AssertionError("factorized fusion composition accepted " + label)


def _snapshot():
    def git(*arguments):
        return subprocess.check_output(
            ["git", *arguments], cwd=REPO, text=True).strip()
    return {
        "commit_sha": git("rev-parse", "HEAD"),
        "tree_sha": git("rev-parse", "HEAD^{tree}"),
        "worktree_state": "clean",
    }


def _z3_ansatz():
    labels = ["1", "a", "b"]
    product = {
        ("1", "1"): "1", ("1", "a"): "a", ("1", "b"): "b",
        ("a", "1"): "a", ("a", "a"): "b", ("a", "b"): "1",
        ("b", "1"): "b", ("b", "a"): "1", ("b", "b"): "a",
    }
    return {
        "schema": "structured-based-ring-ansatz@v1-candidate",
        "ansatz_key": "z3-factorized-fusion-control",
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": 3,
            "labels": labels,
            "unit_label": "1",
            "coefficients": [
                [left, right, product[left, right], 1]
                for left in labels for right in labels
            ],
            "zero_coefficients_implicit": True,
        },
    }


def _source(root, *, blocking_profile="fusion_category"):
    os.makedirs(os.path.join(root, "payloads"))
    payload_file = "payloads/source.json"
    with open(os.path.join(root, payload_file), "wb") as handle:
        handle.write(CI.canonical_bytes(_z3_ansatz()))
    source = CANDIDATE.build_envelope(
        root, payload_file, "structured_ansatz", "application/json",
        "structured-based-ring-ansatz@v1-candidate",
        "category_coordinate", "main_agent",
        "factorized-structured-ansatz-proposal@v1", "scalar@v1",
        blocking_profile, ["object_existence"])
    source_file = "source-candidate.json"
    with open(os.path.join(root, source_file), "wb") as handle:
        handle.write(CI.canonical_bytes(source))
    return source_file


def _without_runtime_unresolved(root, source_file, output):
    original_snapshot = PIPELINE.CAMPAIGN.current_code_snapshot
    original_supported = PIPELINE.POSITIVE._supported
    PIPELINE.CAMPAIGN.current_code_snapshot = lambda *_args, **_kw: _snapshot()
    PIPELINE.POSITIVE._supported = lambda _context: False
    try:
        return PIPELINE.run(
            source_file, root=root, output_dir=output, repo=REPO,
            environment={})
    finally:
        PIPELINE.CAMPAIGN.current_code_snapshot = original_snapshot
        PIPELINE.POSITIVE._supported = original_supported


def _fake_positive(root, source_file, output, *, replay_outcome="PROVED"):
    original_snapshot = PIPELINE.CAMPAIGN.current_code_snapshot
    original_positive_run = PIPELINE.POSITIVE.run
    original_positive_validate = (
        PIPELINE.POSITIVE.validate_immediate_run_output)
    original_replay = PIPELINE.REPLAY.replay
    original_replay_validate = (
        PIPELINE.REPLAY.validate_immediate_builder_output)
    calls = []

    def positive_run(_campaign, *, output_dir, **_keywords):
        calls.append("causal")
        os.makedirs(output_dir)
        document = {
            "schema": "synthetic-causal-result@testing-only",
            "result_id": "synthetic-causal-result",
            "body": {
                "outcome": "VERIFIED_POSITIVE",
                "attempt": {"batch_verifier_process_count": 1},
            },
        }
        with open(os.path.join(
                output_dir, PIPELINE.POSITIVE.RESULT_FILE), "wb") as handle:
            handle.write(CI.canonical_bytes(document))
        return document

    def replay(_source, _campaign, *, output_path, **_keywords):
        calls.append("independent-replay")
        document = {
            "schema": "synthetic-independent-replay@testing-only",
            "replay_id": "synthetic-independent-replay",
            "body": {"math_result": {"outcome": replay_outcome}},
        }
        with open(output_path, "wb") as handle:
            handle.write(CI.canonical_bytes(document))
        return document

    PIPELINE.CAMPAIGN.current_code_snapshot = lambda *_args, **_kw: _snapshot()
    PIPELINE.POSITIVE.run = positive_run
    PIPELINE.POSITIVE.validate_immediate_run_output = (
        lambda *_args, **_keywords: None)
    PIPELINE.REPLAY.replay = replay
    PIPELINE.REPLAY.validate_immediate_builder_output = (
        lambda *_args, **_keywords: None)
    try:
        result = PIPELINE.run(
            source_file, root=root, output_dir=output, repo=REPO,
            environment={})
    finally:
        PIPELINE.CAMPAIGN.current_code_snapshot = original_snapshot
        PIPELINE.POSITIVE.run = original_positive_run
        PIPELINE.POSITIVE.validate_immediate_run_output = (
            original_positive_validate)
        PIPELINE.REPLAY.replay = original_replay
        PIPELINE.REPLAY.validate_immediate_builder_output = (
            original_replay_validate)
    return result, calls


def main():
    stream = io.StringIO()
    with contextlib.redirect_stdout(stream):
        assert PIPELINE.main([]) == 0
    assert stream.getvalue() == (
        "factorized fusion discovery: UNRUN "
        "(explicit run command required)\n")

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-fusion-") as root:
        source_file = _source(root)
        unresolved_output = os.path.join(root, "unresolved")
        unresolved = _without_runtime_unresolved(
            root, source_file, unresolved_output)
        assert unresolved["stage"] == "CAUSAL_FUSION_UNRESOLVED"
        assert unresolved["causal_result"]["outcome"] == "UNRESOLVED"
        assert unresolved["independent_replay"] is None
        assert unresolved["execution_accounting"] == {
            "ansatz_exactifier_invocation_count": 1,
            "campaign_builder_invocation_count": 1,
            "causal_discovery_invocation_count": 1,
            "causal_completed_attempt_count": 0,
            "causal_batch_verifier_process_count": 0,
            "independent_replay_invocation_count": 0,
        }
        assert os.path.isfile(os.path.join(
            unresolved_output, "exactified-n-only-spec.json"))
        assert os.path.isfile(os.path.join(
            unresolved_output, "exactification-observation.json"))
        assert os.path.isfile(os.path.join(
            unresolved_output, "exactified-candidate.json"))
        assert os.path.isfile(os.path.join(
            unresolved_output, "discovery-campaign.json"))
        assert not os.path.lexists(os.path.join(
            unresolved_output, "independent-replay.json"))
        _reject(
            lambda: _without_runtime_unresolved(
                root, source_file, unresolved_output),
            "an existing output root")

        positive_output = os.path.join(root, "positive")
        positive, calls = _fake_positive(
            root, source_file, positive_output)
        assert calls == ["causal", "independent-replay"]
        assert positive["stage"] == "INDEPENDENT_FUSION_REPLAY_RETURNED"
        assert positive["causal_result"]["outcome"] == "VERIFIED_POSITIVE"
        assert positive["independent_replay"]["artifact_id"] == (
            "synthetic-independent-replay")
        assert positive["execution_accounting"] == {
            "ansatz_exactifier_invocation_count": 1,
            "campaign_builder_invocation_count": 1,
            "causal_discovery_invocation_count": 1,
            "causal_completed_attempt_count": 1,
            "causal_batch_verifier_process_count": 1,
            "independent_replay_invocation_count": 1,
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

        bad_replay_output = os.path.join(root, "bad-replay")
        _reject(
            lambda: _fake_positive(
                root, source_file, bad_replay_output,
                replay_outcome="DISPROVED"),
            "a non-PROVED independent replay")
        assert not os.path.lexists(os.path.join(
            bad_replay_output, "result.json"))
        assert not os.path.lexists(os.path.join(
            bad_replay_output, "COMPLETE.json"))

    with tempfile.TemporaryDirectory(
            prefix="autotqft-factorized-braided-reject-") as root:
        source_file = _source(root, blocking_profile="braided_fusion_category")
        _reject(
            lambda: PIPELINE.run(
                source_file, root=root,
                output_dir=os.path.join(root, "output"), repo=REPO,
                environment={}),
            "a braided claim on the fusion-only route")
        assert not os.path.lexists(os.path.join(root, "output"))

    source_text = open(PIPELINE.__file__, encoding="utf-8").read()
    for forbidden in (
            "subprocess", "supervise_scalar_fusion", "verify_many",
            "AtlasFIndependent", "execute_search_phase"):
        assert forbidden not in source_text
    assert source_text.count("POSITIVE.run(") == 1
    assert source_text.count("REPLAY.replay(") == 1
    assert "COMPLETE.json" not in source_text

    print(
        "theory_factorized_fusion_discovery_test=PASS "
        "exactifier=1 campaign=1 causal=1 replay=0-or-1 "
        "aggregate_persistence=false authority=false")


if __name__ == "__main__":
    main()
