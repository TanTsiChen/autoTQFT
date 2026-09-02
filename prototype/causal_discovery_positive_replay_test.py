"""Focused scientific and adversarial checks for causal independent F replay."""

import copy
import json
import os
import tempfile

import causal_discovery_positive as POSITIVE
import causal_discovery_positive_replay as REPLAY
import causal_discovery_positive_test as FIXTURE
import discovery_campaign as CAMPAIGN


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def _remint(document):
    changed = copy.deepcopy(document)
    changed["replay_id"] = REPLAY._result_id(changed["body"])
    return changed


def _must_reject(action):
    try:
        action()
    except (REPLAY.CausalDiscoveryReplayRejected, ValueError):
        return
    raise AssertionError("off-contract independent replay was accepted")


def _must_be_operational(action):
    try:
        action()
    except REPLAY.CausalDiscoveryReplayUnavailable as exc:
        assert type(exc) is REPLAY.CausalDiscoveryReplayUnavailable
        assert not isinstance(exc, REPLAY.CausalDiscoveryReplayRejected)
        return
    raise AssertionError("operational replay failure was not distinguished")


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "causal_discovery_positive_replay_test: runtime unavailable; "
            "no scientific verdict")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-independent-replay-") as root:
        campaign_path = FIXTURE._campaign(
            root, "vec-z2-independent", FIXTURE._vec_z2())
        primary_root = os.path.join(root, "primary")
        hostile = dict(os.environ)
        for name in CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT:
            hostile[name] = os.path.join(root, "external-answer-key", name)
        primary = POSITIVE.run(
            campaign_path, root=root, output_dir=primary_root, repo=REPO,
            environment=hostile)
        assert primary["body"]["outcome"] == "VERIFIED_POSITIVE"
        source_path = os.path.join(primary_root, POSITIVE.RESULT_FILE)

        execute_calls = []
        original_execute_once = REPLAY._execute_once

        def counted_execute_once(*args, **kwargs):
            execute_calls.append("independent-math")
            return original_execute_once(*args, **kwargs)

        REPLAY._execute_once = counted_execute_once
        try:
            replay = REPLAY.build_replay(
                source_path, campaign_path, root=root, repo=REPO,
                environment=hostile)
            assert execute_calls == ["independent-math"]
            REPLAY.validate_immediate_builder_output(
                replay, source_path, campaign_path, root=root, repo=REPO)
            assert execute_calls == ["independent-math"]
            REPLAY.validate_replay(
                replay, source_path, campaign_path, root=root, repo=REPO,
                environment=hostile)
            assert execute_calls == [
                "independent-math", "independent-math"]
        finally:
            REPLAY._execute_once = original_execute_once
        body = replay["body"]
        receipt = body["independent_receipt"]["body"]
        assert receipt["verifier_role"] == "independent_exact_replay"
        assert receipt["independent_from_parent"] is True
        assert receipt["fresh_process"] is True
        assert receipt["parent_receipt_ids"] == [
            body["primary_receipt"]["receipt_id"]]
        assert receipt["parent_implementation_ids"] == [
            body["primary_receipt"]["body"]["implementation"][
                "artifact_id"]]
        assert receipt["subject"] == body["selected_proposal"]
        assert receipt["outcome"] == "PROVED"
        assert body["math_result"]["outcome"] == "PROVED"
        component_names = {
            row["logical_name"]
            for row in body["implementation"]["body"]["components"]}
        assert "prototype/jl/src/AtlasFIndependent.jl" in component_names
        assert "prototype/jl/src/AtlasRIndependent.jl" in component_names
        assert set(REPLAY.INDEPENDENT_C6._COMPONENT_FILES) <= component_names
        assert "prototype/jl/src/Verify.jl" not in component_names
        assert "prototype/jl/verify_local_batch.jl" not in component_names
        assert all(body[field] is False for field in REPLAY._FALSE_AUTHORITIES)

        selected_spec = json.load(open(os.path.join(
            primary_root, POSITIVE.OUTPUT_SPEC_FILE)))
        explicit_unit_key = "1|x|x|1|x|1"
        selected_spec["F"][explicit_unit_key] = {"rat": [1, 1]}
        unit_transport = REPLAY._matrix_f_transport(selected_spec)
        assert unit_transport["F"][
            "o0|o1|o1|o0|o1|o0|1|1|1|1"] == {"rat": [1, 1]}
        contradictory_unit = copy.deepcopy(selected_spec)
        contradictory_unit["F"][explicit_unit_key] = {"rat": [0, 1]}
        contradictory_raw = REPLAY.CI.canonical_bytes(
            REPLAY._matrix_f_transport(contradictory_unit))
        _doc, _raw, _ref, _closure, sources = (
            REPLAY._implementation_snapshot(REPO))
        campaign = REPLAY.CI.loads_exact_json(
            open(campaign_path, encoding="utf-8").read())
        CAMPAIGN.validate_campaign(campaign, root=root, repo=REPO)
        clean = CAMPAIGN.source_blind_environment(
            campaign, hostile, root=root, repo=REPO)
        incomplete_sources = dict(sources)
        del incomplete_sources[
            "prototype/jl/scientific_exact_verifier_progress.jl"]
        unavailable = REPLAY.INDEPENDENT_C6._run_math(
            contradictory_raw, "fusion_category", body["runtime"],
            implementation_snapshot=incomplete_sources, environment=clean)
        assert unavailable["outcome"] == "IMPLEMENTATION_FAILURE"
        assert unavailable["detail"] == (
            "the independent C6 source snapshot is incomplete")
        contradicted = REPLAY.INDEPENDENT_C6._run_math(
            contradictory_raw, "fusion_category", body["runtime"],
            implementation_snapshot=sources, environment=clean)
        REPLAY.INDEPENDENT_C6.validate_math_result(
            contradicted, "fusion_category")
        assert contradicted["outcome"] == "INPUT_INVALID"

        escalated = copy.deepcopy(replay)
        escalated["body"]["novelty_authority"] = True
        _must_reject(lambda: REPLAY.validate_replay(
            _remint(escalated), source_path, campaign_path, root=root,
            repo=REPO, environment=hostile))

        implementation = copy.deepcopy(replay)
        implementation["body"]["implementation"]["body"]["components"][
            0]["artifact"]["byte_count"] += 1
        _must_reject(lambda: REPLAY.validate_replay(
            _remint(implementation), source_path, campaign_path, root=root,
            repo=REPO, environment=hostile))

        receipt_parent = copy.deepcopy(replay)
        receipt_parent["body"]["independent_receipt"]["body"][
            "parent_receipt_ids"] = ["verification-receipt-sha256-" + "0" * 64]
        _must_reject(lambda: REPLAY.validate_replay(
            _remint(receipt_parent), source_path, campaign_path, root=root,
            repo=REPO, environment=hostile))

        primary_raw = open(source_path, "rb").read()
        primary_doc = json.loads(primary_raw)
        primary_doc["body"]["candidate_record_id"] = (
            "theory-candidate-sha256:" + "0" * 64)
        with open(source_path, "wb") as handle:
            handle.write(FIXTURE._canonical_bytes(primary_doc))
        try:
            _must_reject(lambda: REPLAY.validate_replay(
                replay, source_path, campaign_path, root=root, repo=REPO,
                environment=hostile))
        finally:
            with open(source_path, "wb") as handle:
                handle.write(primary_raw)

        selected_path = os.path.join(
            primary_root, POSITIVE.OUTPUT_SPEC_FILE)
        selected_raw = open(selected_path, "rb").read()
        with open(selected_path, "wb") as handle:
            handle.write(selected_raw + b"\n")
        try:
            _must_reject(lambda: REPLAY.validate_replay(
                replay, source_path, campaign_path, root=root, repo=REPO,
                environment=hostile))
        finally:
            with open(selected_path, "wb") as handle:
                handle.write(selected_raw)

        original_run_math = REPLAY.INDEPENDENT_C6._run_math
        REPLAY.INDEPENDENT_C6._run_math = lambda *args, **kwargs: (
            REPLAY.INDEPENDENT_C6._implementation_failure(
                "fusion_category", "test process unavailable"))
        try:
            _must_be_operational(lambda: REPLAY.build_replay(
                source_path, campaign_path, root=root, repo=REPO,
                environment=hostile))
        finally:
            REPLAY.INDEPENDENT_C6._run_math = original_run_math

        symlink_root = os.path.join(root, "candidate-root-link")
        os.symlink(root, symlink_root)
        _must_reject(lambda: REPLAY.build_replay(
            source_path, campaign_path, root=symlink_root, repo=REPO,
            environment=hostile))

    print(
        "causal_discovery_positive_replay_test: fresh AtlasFIndependent "
        "process and independent receipt PASS; identity, equivalence, "
        "novelty, admission, release, writer, and product remain false")


if __name__ == "__main__":
    main()
