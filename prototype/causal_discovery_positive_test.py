"""Complete source-blind F-attempt control and shared campaign fixtures.

The general attempt owner supplies completion, batch verification and physical
reopening directly. The retired F-only discovery envelope is not a current API.
The same attempt owner keeps direct braided existence search with its distinct
positive-parent and whole-opened-batch stopping semantics.
"""

import copy
import hashlib
import json
import os
import subprocess
import tempfile
from unittest.mock import patch

from autotqft.evidence import exact_json as CI
import discovery_candidate_context as DISCOVERY_CONTEXT
import discovery_campaign as CAMPAIGN
import solver_verifier_causal_category_attempt as ATTEMPT
import solver_verifier_contract as CONTRACT
import theory_candidate as CANDIDATE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _write(path, raw):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(raw)


def _snapshot():
    return {
        "commit_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip(),
        "tree_sha": subprocess.check_output(
            ["git", "rev-parse", "HEAD^{tree}"],
            cwd=REPO, text=True).strip(),
        "worktree_state": "clean",
    }


def _vec_z2():
    return {
        "schema": "spec@v3", "indexing": "scalar@v1",
        "ring": "VEC_Z2_CAUSAL_AGENT_POSITIVE", "cat": "",
        "labels": ["1", "x"], "unit": "1",
        "N": [
            ["1", "1", "1", 1], ["1", "x", "x", 1],
            ["x", "1", "x", 1], ["x", "x", "1", 1]],
        "F": {}, "R": {}, "unrecognised": [],
        "multiplicity_free": True,
    }


def _campaign(root, stem, payload, *, profile="fusion_category",
              kind="partial_exact_constraints"):
    payload_name = "payloads/%s.json" % stem
    _write(os.path.join(root, payload_name), _canonical_bytes(payload))
    candidate = CANDIDATE.build_envelope(
        root, payload_name, kind, "application/json", "spec@v3",
        "category_coordinate", "exact_solver",
        "causal-discovery-positive-test@v1", "scalar@v1", profile,
        ["object_existence"])
    candidate_name = stem + "-candidate.json"
    _write(os.path.join(root, candidate_name), _canonical_bytes(candidate))
    campaign = CAMPAIGN.build_campaign(
        root, candidate_name, _snapshot(), repo=REPO)
    path = os.path.join(root, stem + "-campaign.json")
    _write(path, _canonical_bytes(campaign))
    return path


def _must_fail(action):
    try:
        action()
    except ATTEMPT.CausalCategoryAttemptRejected:
        return
    raise AssertionError("off-contract complete F attempt was accepted")


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print("causal_discovery_positive_test: runtime unavailable; no scientific verdict")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-discovery-positive-") as root:
        campaign_path = _campaign(root, "vec-z2", _vec_z2())
        context = DISCOVERY_CONTEXT.load(campaign_path, root=root, repo=REPO)
        hostile = dict(os.environ)
        forbidden = CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT
        for name in forbidden:
            hostile[name] = os.path.join(root, "external-answer-key", name)
        environment = CAMPAIGN.source_blind_environment(
            context["campaign"], hostile, root=root, repo=REPO)
        assert not (forbidden & set(environment))
        raw = context["payload_raw"]
        assert CI.loads_exact_json(raw.decode("utf-8")) == _vec_z2()
        digest = hashlib.sha256(raw).hexdigest()
        reference = CONTRACT.artifact_reference(
            "causal-discovery-input-sha256-" + digest,
            "complete-exact-n-presentation@v1", raw)
        base = os.path.join(root, "output", "causal_attempts")

        def forbidden_verify_one(*_arguments, **_keywords):
            raise AssertionError("complete F control used a per-proposal verifier")

        with patch.object(ATTEMPT.CompletedCausalCategoryAttempt, "verify_one",
                          forbidden_verify_one), \
                patch.object(ATTEMPT.LOCAL_BATCH, "execute_primary_batch",
                             wraps=ATTEMPT.LOCAL_BATCH.execute_primary_batch) as batch, \
                patch.object(ATTEMPT, "_open_completed_attempt_state",
                             wraps=ATTEMPT._open_completed_attempt_state) as opened:
            attempt = ATTEMPT.supervise_scalar_fusion(
                reference, raw, base_directory=base,
                attempt_nonce="agent-causal-fusion-" + digest[:24],
                invocation_ordinal=1, environment=environment,
                source_mode="source_blind_discovery")
            verifications = tuple(attempt.verify_many(environment=environment))
            raw_by_id, summary = ATTEMPT.summarize_verified_attempt(
                attempt, verifications, "fusion")
        assert opened.call_count == 2  # Publication and fresh verification.
        assert batch.call_count == 1
        assert len(batch.call_args.args[0]) == len(verifications) == 2
        assert len(summary["verification_rows"]) == len(attempt.proposal_ids) == 2
        assert all(row.receipt["body"]["outcome"] == "PROVED"
                   for row in verifications)
        assert all(
            row["receipt"]["body"]["verification_route_profile"] ==
                "shared-process-local-batch-exact-scalar-closed-object@v1"
            and row["receipt"]["body"]["solver_invoked"] is False
            for row in summary["verification_rows"])
        assert all(getattr(attempt, field) is False for field in (
            "scientific_authority", "causal_invocation_provenance_authority",
            "release_authority", "writer_authority", "product_authority"))
        specs = [CI.loads_exact_json(raw_by_id[key].decode("utf-8"))
                 for key in attempt.proposal_ids]
        assert all(spec["N"] == _vec_z2()["N"] and not spec["R"]
                   and len(spec["F"]) == 1 for spec in specs)
        assert {tuple(spec["F"]["x|x|x|x|1|1"]["rat"])
                for spec in specs} == {(1, 1), (-1, 1)}

        def forbidden_read_work(*_arguments, **_keywords):
            raise AssertionError("recorded F read ran algebra or accessed current source")

        with patch.object(subprocess, "Popen", forbidden_read_work), \
                patch.object(ATTEMPT, "_producer_components", forbidden_read_work), \
                patch.object(ATTEMPT, "_open_completed_attempt_state",
                             wraps=ATTEMPT._open_completed_attempt_state) as opened:
            state, reopened = ATTEMPT.reopen_recorded_verifications(summary, base, "fusion")
        assert opened.call_count == 1 and reopened == raw_by_id
        assert state["terminal"] == attempt.terminal
        for field, value in (
                ("verification_rows", list(reversed(summary["verification_rows"]))),
                ("verification_rows", summary["verification_rows"][:-1]),
                ("proposal_ids", list(reversed(summary["proposal_ids"]))),
                ("all_archived_proposals_locally_verified", False),
                ("role", "braiding")):
            changed = copy.deepcopy(summary)
            changed[field] = value
            _must_fail(lambda: ATTEMPT.reopen_recorded_verifications(changed, base, "fusion"))
        _must_fail(lambda: ATTEMPT.summarize_verified_attempt(
            attempt, reversed(verifications), "fusion"))
        _must_fail(lambda: ATTEMPT.summarize_verified_attempt(
            attempt, verifications[:-1], "fusion"))

    print(
        "causal_discovery_positive_test: direct source-blind completion of both "
        "Vec(Z2) F presentations, full one-process verification, ordered complete "
        "recording and no-algebra physical reopening PASS; no braiding, census, "
        "independence, identity or novelty claim")


if __name__ == "__main__":
    main()
