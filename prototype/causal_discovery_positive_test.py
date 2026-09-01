"""Focused real and adversarial checks for causal discovery positive v1."""

import copy
import json
import os
import subprocess
import tempfile

import causal_discovery_positive as POSITIVE
import discovery_campaign as CAMPAIGN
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


def _remint(document):
    changed = copy.deepcopy(document)
    changed["result_id"] = POSITIVE._result_id(changed["body"])
    return changed


def _must_fail(action):
    try:
        action()
    except (POSITIVE.CausalDiscoveryPositiveRejected, ValueError):
        return
    raise AssertionError("off-contract causal discovery result was accepted")


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "causal_discovery_positive_test: runtime unavailable; "
            "no scientific verdict")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-discovery-positive-") as root:
        campaign_path = _campaign(root, "vec-z2", _vec_z2())
        output = os.path.join(root, "output")
        hostile = dict(os.environ)
        forbidden = CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT
        for name in forbidden:
            hostile[name] = os.path.join(root, "external-answer-key", name)

        original_supervise = POSITIVE.ATTEMPT.supervise_scalar_fusion
        original_verify_one = (
            POSITIVE.ATTEMPT.CompletedCausalCategoryAttempt.verify_one)
        original_batch = POSITIVE.ATTEMPT.LOCAL_BATCH.execute_primary_batch
        original_open_state = POSITIVE.ATTEMPT._open_completed_attempt_state
        observations = []
        complete_archive_reopens = []

        def observed_supervise(*arguments, **keywords):
            assert not (forbidden & set(keywords["environment"]))
            observations.append("supervise")
            return original_supervise(*arguments, **keywords)

        def forbidden_verify_one(*_arguments, **_keywords):
            raise AssertionError("agent causal route used per-proposal verifier")

        def observed_batch(*arguments, **keywords):
            observations.append(("batch", len(arguments[0])))
            return original_batch(*arguments, **keywords)

        def observed_open_state(*arguments, **keywords):
            complete_archive_reopens.append(arguments[1:])
            return original_open_state(*arguments, **keywords)

        POSITIVE.ATTEMPT.supervise_scalar_fusion = observed_supervise
        POSITIVE.ATTEMPT.CompletedCausalCategoryAttempt.verify_one = (
            forbidden_verify_one)
        POSITIVE.ATTEMPT.LOCAL_BATCH.execute_primary_batch = observed_batch
        POSITIVE.ATTEMPT._open_completed_attempt_state = observed_open_state
        try:
            result = POSITIVE.run(
                campaign_path, root=root, output_dir=output, repo=REPO,
                environment=hostile)
        finally:
            POSITIVE.ATTEMPT.supervise_scalar_fusion = original_supervise
            POSITIVE.ATTEMPT.CompletedCausalCategoryAttempt.verify_one = (
                original_verify_one)
            POSITIVE.ATTEMPT.LOCAL_BATCH.execute_primary_batch = original_batch
            POSITIVE.ATTEMPT._open_completed_attempt_state = original_open_state
        assert observations[0] == "supervise"
        assert observations[1:] == [("batch", len(
            result["body"]["attempt"]["proposal_ids"]))]
        # Supervision returns one freshly reopened complete state.  The batch
        # verifier consumes that process-local state once; persisted result
        # validation performs the second independent physical reopen.
        assert len(complete_archive_reopens) == 2
        assert result["body"]["outcome"] == "VERIFIED_POSITIVE"
        attempt = result["body"]["attempt"]
        assert attempt["proposal_ids"]
        assert len(attempt["verification_rows"]) == len(
            attempt["proposal_ids"])
        assert attempt["batch_verifier_process_count"] == 1
        assert all(
            row["receipt"]["body"]["verification_route_profile"] ==
                "shared-process-local-batch-exact-scalar-closed-object@v1"
            for row in attempt["verification_rows"])
        assert all(
            row["receipt"]["body"]["solver_invoked"] is False
            for row in attempt["verification_rows"])
        assert result["body"][
            "independent_replay_carried_by_this_result"] is False
        assert all(result["body"][field] is False
                   for field in POSITIVE._FALSE_AUTHORITIES)
        archive_reopens = []

        def forbidden_immediate_reopen(*_arguments, **_keywords):
            raise AssertionError(
                "immediate result checking reopened the completed archive")

        POSITIVE.ATTEMPT._open_completed_attempt_state = (
            forbidden_immediate_reopen)
        try:
            POSITIVE.validate_immediate_run_output(
                result, campaign_path, root=root,
                result_root=output, repo=REPO)
        finally:
            POSITIVE.ATTEMPT._open_completed_attempt_state = original_open_state

        def observed_persisted_reopen(*arguments, **keywords):
            archive_reopens.append(arguments[1:])
            return original_open_state(*arguments, **keywords)

        POSITIVE.ATTEMPT._open_completed_attempt_state = (
            observed_persisted_reopen)
        try:
            POSITIVE.validate_result(
                result, campaign_path, root=root,
                result_root=output, repo=REPO)
        finally:
            POSITIVE.ATTEMPT._open_completed_attempt_state = original_open_state
        assert len(archive_reopens) == 1

        swapped = copy.deepcopy(result)
        swapped["body"]["attempt"]["verification_rows"] = list(reversed(
            swapped["body"]["attempt"]["verification_rows"]))
        _must_fail(lambda: POSITIVE.validate_result(
            _remint(swapped), campaign_path, root=root,
            result_root=output, repo=REPO))

        omitted = copy.deepcopy(result)
        omitted["body"]["attempt"]["verification_rows"].pop()
        _must_fail(lambda: POSITIVE.validate_result(
            _remint(omitted), campaign_path, root=root,
            result_root=output, repo=REPO))

        escalated = copy.deepcopy(result)
        escalated["body"]["novelty_authority"] = True
        _must_fail(lambda: POSITIVE.validate_result(
            _remint(escalated), campaign_path, root=root,
            result_root=output, repo=REPO))

        selected = copy.deepcopy(result)
        selected["body"]["selected"]["verification_ordinal"] = len(
            selected["body"]["attempt"]["verification_rows"])
        _must_fail(lambda: POSITIVE.validate_result(
            _remint(selected), campaign_path, root=root,
            result_root=output, repo=REPO))

        spec_path = os.path.join(output, POSITIVE.OUTPUT_SPEC_FILE)
        raw = open(spec_path, "rb").read()
        with open(spec_path, "wb") as handle:
            handle.write(raw + b"\n")
        try:
            _must_fail(lambda: POSITIVE.validate_result(
                result, campaign_path, root=root,
                result_root=output, repo=REPO))
        finally:
            with open(spec_path, "wb") as handle:
                handle.write(raw)

        unsupported_path = _campaign(
            root, "claimed", _vec_z2(), kind="claimed_exact_presentation")
        unsupported_output = os.path.join(root, "unsupported")
        unsupported = POSITIVE.run(
            unsupported_path, root=root, output_dir=unsupported_output,
            repo=REPO, environment=hostile)
        assert unsupported["body"]["outcome"] == "UNRESOLVED"
        assert unsupported["body"]["attempt"] is None
        assert not os.path.exists(os.path.join(
            unsupported_output, POSITIVE.ATTEMPT_DIRECTORY))

    print(
        "causal_discovery_positive_test: source-blind complete-batch archive "
        "and one-process local verification with exactly two complete "
        "archive reopens plus action-local/no-reopen "
        "checking PASS; independent replay, "
        "identity, novelty, admission, release, writer, and product authority "
        "remain false")


if __name__ == "__main__":
    main()
