"""Focused real and adversarial checks for causal braided discovery v1."""

import copy
import os
import tempfile

import causal_discovery_braided_positive as BRAIDED
from solver_verifier_contract_test import mint_document_body
from autotqft.verification import receipt as RECEIPT
import causal_discovery_positive_test as FIXTURE
import discovery_campaign as CAMPAIGN


def _remint(document):
    changed = copy.deepcopy(document)
    changed["result_id"] = BRAIDED._result_id(changed["body"])
    return changed


def _must_fail(action, expected=(
        BRAIDED.CausalDiscoveryBraidedPositiveRejected, ValueError)):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract braided discovery result was accepted")


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "causal_discovery_braided_positive_test: runtime unavailable; "
            "no scientific verdict")
        return

    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-discovery-braided-") as root:
        campaign_path = FIXTURE._campaign(
            root, "vec-z2-braided", FIXTURE._vec_z2(),
            profile="braided_fusion_category")
        output = os.path.join(root, "output")
        hostile = dict(os.environ)
        forbidden = CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT
        for name in forbidden:
            hostile[name] = os.path.join(root, "external-answer-key", name)

        original_fusion = BRAIDED.ATTEMPT.supervise_scalar_fusion
        original_braiding = BRAIDED.ATTEMPT.supervise_scalar_braiding
        session_class = BRAIDED.LOCAL_CAMPAIGN.LocalVerificationCampaignSession
        original_primary = session_class.execute_primary_batch
        original_child = session_class.execute_braided_child_batch
        original_one_shot_primary = (
            BRAIDED.ATTEMPT.LOCAL_BATCH.execute_primary_batch)
        original_one_shot_child = (
            BRAIDED.ATTEMPT.LOCAL_BATCH.execute_braided_child_batch)
        original_verify_one = (
            BRAIDED.ATTEMPT.CompletedCausalCategoryAttempt.verify_one)
        original_launch = BRAIDED.LOCAL_CAMPAIGN._launch_worker
        original_proposer_launch = BRAIDED.PROPOSER_CAMPAIGN._launch_worker
        original_one_shot_proposer = (
            BRAIDED.ATTEMPT.ADAPTER._run_category_driver)
        completed_handles = []
        observations = []
        worker_launches = []
        proposer_launches = []

        def observed_fusion(*arguments, **keywords):
            assert not (forbidden & set(keywords["environment"]))
            observations.append("fusion-producer")
            handle = original_fusion(*arguments, **keywords)
            completed_handles.append(handle)
            return handle

        def observed_braiding(*arguments, **keywords):
            assert not (forbidden & set(keywords["environment"]))
            observations.append("braiding-producer")
            handle = original_braiding(*arguments, **keywords)
            completed_handles.append(handle)
            return handle

        def observed_primary(self, items, categorical_profile="fusion_category"):
            observations.append(("persistent-primary", len(items)))
            return original_primary(self, items, categorical_profile)

        def observed_child(self, parent, items):
            observations.append(("persistent-child", len(items)))
            return original_child(self, parent, items)

        def forbidden_one_shot(*_arguments, **_keywords):
            raise AssertionError("causal braided route launched a one-shot verifier")

        def forbidden_verify_one(*_arguments, **_keywords):
            raise AssertionError("causal braided route used per-proposal verifier")

        def observed_launch(arguments, *, environment):
            worker_launches.append(tuple(arguments))
            return original_launch(arguments, environment=environment)

        def observed_proposer_launch(arguments, *, environment):
            proposer_launches.append(tuple(arguments))
            return original_proposer_launch(arguments, environment=environment)

        def forbidden_one_shot_proposer(*_arguments, **_keywords):
            raise AssertionError(
                "ordinary discover launched the differential one-shot proposer")

        BRAIDED.ATTEMPT.supervise_scalar_fusion = observed_fusion
        BRAIDED.ATTEMPT.supervise_scalar_braiding = observed_braiding
        session_class.execute_primary_batch = observed_primary
        session_class.execute_braided_child_batch = observed_child
        BRAIDED.ATTEMPT.LOCAL_BATCH.execute_primary_batch = forbidden_one_shot
        BRAIDED.ATTEMPT.LOCAL_BATCH.execute_braided_child_batch = forbidden_one_shot
        BRAIDED.ATTEMPT.CompletedCausalCategoryAttempt.verify_one = (
            forbidden_verify_one)
        BRAIDED.LOCAL_CAMPAIGN._launch_worker = observed_launch
        BRAIDED.PROPOSER_CAMPAIGN._launch_worker = observed_proposer_launch
        BRAIDED.ATTEMPT.ADAPTER._run_category_driver = forbidden_one_shot_proposer
        try:
            result = BRAIDED.run(
                campaign_path, root=root, output_dir=output,
                repo=FIXTURE.REPO, environment=hostile)
        finally:
            BRAIDED.ATTEMPT.supervise_scalar_fusion = original_fusion
            BRAIDED.ATTEMPT.supervise_scalar_braiding = original_braiding
            session_class.execute_primary_batch = original_primary
            session_class.execute_braided_child_batch = original_child
            BRAIDED.ATTEMPT.LOCAL_BATCH.execute_primary_batch = (
                original_one_shot_primary)
            BRAIDED.ATTEMPT.LOCAL_BATCH.execute_braided_child_batch = (
                original_one_shot_child)
            BRAIDED.ATTEMPT.CompletedCausalCategoryAttempt.verify_one = (
                original_verify_one)
            BRAIDED.LOCAL_CAMPAIGN._launch_worker = original_launch
            BRAIDED.PROPOSER_CAMPAIGN._launch_worker = original_proposer_launch
            BRAIDED.ATTEMPT.ADAPTER._run_category_driver = (
                original_one_shot_proposer)

        assert observations == [
            "fusion-producer",
            ("persistent-primary", len(
                result["body"]["fusion_attempt"]["verification_rows"])),
            "braiding-producer",
            ("persistent-child", len(
                result["body"]["braiding_attempts"][0]["attempt"][
                    "verification_rows"])),
        ], observations
        assert len(completed_handles) == 2
        assert len(worker_launches) == 1
        assert len(proposer_launches) == 1
        body = result["body"]
        assert body["outcome"] == "VERIFIED_BRAIDED_POSITIVE"
        assert body["reason"] is None
        assert body["fusion_attempt"]["role"] == "fusion"
        assert body["fusion_attempt"]["verification_rows"]
        assert len(body["braiding_attempts"]) == 1
        child_attempt = body["braiding_attempts"][0]
        assert child_attempt["status"] == "COMPLETED"
        assert child_attempt["attempt"]["role"] == "braiding"
        assert child_attempt["attempt"]["verification_rows"]
        assert body["selected"]["parent_verification_ordinal"] == (
            child_attempt["parent_verification_ordinal"])
        assert body["selected"]["braiding_attempt_ordinal"] == 1
        assert body["selected"]["child_verification_ordinal"] >= 1
        assert "canonical_verifier_observation" not in body
        assert "telemetry" not in BRAIDED.CI.canonical_json(result)
        assert body["independent_replay_required_before_admission"] is False
        assert body["independent_replay_requirement_is_claim_selected"] is True
        assert body["independent_replay_carried_by_this_result"] is False
        assert all(body[field] is False for field in BRAIDED._FALSE_AUTHORITIES)

        # A caller cannot replace the exact persistent verifier capability with
        # a duck-typed object, even before archive work is repeated.
        _must_fail(
            lambda: completed_handles[0].verify_many(verifier_session=object()),
            (BRAIDED.ATTEMPT.CausalCategoryAttemptRejected,))

        original_open = BRAIDED.ATTEMPT._open_completed_attempt_state

        def forbidden_reopen(*_arguments, **_keywords):
            raise AssertionError("immediate result checker reopened an archive")

        BRAIDED.ATTEMPT._open_completed_attempt_state = forbidden_reopen
        try:
            BRAIDED.validate_immediate_run_output(
                result, campaign_path, root=root,
                result_root=output, repo=FIXTURE.REPO)
        finally:
            BRAIDED.ATTEMPT._open_completed_attempt_state = original_open

        reopens = []

        def observed_reopen(*arguments, **keywords):
            reopens.append(arguments[1:])
            return original_open(*arguments, **keywords)

        BRAIDED.ATTEMPT._open_completed_attempt_state = observed_reopen
        try:
            BRAIDED.validate_result(
                result, campaign_path, root=root,
                result_root=output, repo=FIXTURE.REPO)
        finally:
            BRAIDED.ATTEMPT._open_completed_attempt_state = original_open
        assert len(reopens) == 2

        reordered = copy.deepcopy(result)
        reordered["body"]["braiding_attempts"][0]["attempt"][
            "verification_rows"] = list(reversed(
                reordered["body"]["braiding_attempts"][0]["attempt"][
                    "verification_rows"]))
        assert len(reordered["body"]["braiding_attempts"][0]["attempt"][
            "verification_rows"]) > 1
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(reordered), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        missing_child = copy.deepcopy(result)
        missing_child["body"]["braiding_attempts"][0]["attempt"][
            "verification_rows"].pop()
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(missing_child), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        duplicated = copy.deepcopy(result)
        duplicated["body"]["braiding_attempts"].append(copy.deepcopy(
            duplicated["body"]["braiding_attempts"][0]))
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(duplicated), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        omitted = copy.deepcopy(result)
        omitted["body"]["braiding_attempts"] = []
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(omitted), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        parent_drift = copy.deepcopy(result)
        parent_drift["body"]["braiding_attempts"][0][
            "parent_receipt_id"] = result["body"]["selected"]["child_receipt_id"]
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(parent_drift), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        valid_receipt_drift = copy.deepcopy(result)
        child_receipt = valid_receipt_drift["body"]["braiding_attempts"][0][
            "attempt"]["verification_rows"][0]["receipt"]
        child_body = copy.deepcopy(child_receipt["body"])
        child_body["parent_receipt_ids"] = [child_receipt["receipt_id"]]
        child_body["reuse_key"] = RECEIPT.reuse_key(
            child_body)
        reminted_receipt = mint_document_body(
            BRAIDED.CONTRACT.RECEIPT_SCHEMA, child_body)
        valid_receipt_drift["body"]["braiding_attempts"][0]["attempt"][
            "verification_rows"][0]["receipt"] = reminted_receipt
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(valid_receipt_drift), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        selected_drift = copy.deepcopy(result)
        selected_drift["body"]["selected"]["child_verification_ordinal"] = 2
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(selected_drift), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        escalated = copy.deepcopy(result)
        escalated["body"]["novelty_authority"] = True
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(escalated), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        spec_path = os.path.join(output, BRAIDED.OUTPUT_SPEC_FILE)
        original_spec = open(spec_path, "rb").read()
        changed_spec = original_spec + b"\n"
        changed_output = copy.deepcopy(result)
        changed_output["body"]["selected"]["output_spec"][
            "byte_length"] = len(changed_spec)
        changed_output["body"]["selected"]["output_spec"][
            "file_sha256"] = BRAIDED._sha256(changed_spec)
        with open(spec_path, "wb") as handle:
            handle.write(changed_spec)
        try:
            _must_fail(lambda: BRAIDED.validate_result(
                _remint(changed_output), campaign_path, root=root,
                result_root=output, repo=FIXTURE.REPO))
        finally:
            with open(spec_path, "wb") as handle:
                handle.write(original_spec)

        # A producer interruption above a proved F parent remains nonterminal.
        interrupted_campaign = FIXTURE._campaign(
            root, "vec-z2-braided-interrupted", FIXTURE._vec_z2(),
            profile="braided_fusion_category")
        interrupted_output = os.path.join(root, "interrupted")
        original_proposer_execute = (
            BRAIDED.PROPOSER_CAMPAIGN.CausalProposalCampaignSession.execute)
        interruption_count = [0]

        def interrupted_execute(
                self, mode, raw, *, dispatch_observer=None,
                progress_observer=None):
            if mode == "fusion":
                return original_proposer_execute(
                    self, mode, raw, dispatch_observer=dispatch_observer,
                    progress_observer=progress_observer)
            interruption_count[0] += 1
            del progress_observer
            self._request_ordinal += 1
            dispatch_observer()
            self._poison("synthetic R worker interruption after intent")

        BRAIDED.PROPOSER_CAMPAIGN.CausalProposalCampaignSession.execute = (
            interrupted_execute)
        try:
            interrupted = BRAIDED.run(
                interrupted_campaign, root=root,
                output_dir=interrupted_output, repo=FIXTURE.REPO,
                environment=hostile)
        finally:
            BRAIDED.PROPOSER_CAMPAIGN.CausalProposalCampaignSession.execute = (
                original_proposer_execute)
        interrupted_body = interrupted["body"]
        assert interrupted_body["outcome"] == "UNRESOLVED"
        assert interrupted_body["reason"] == (
            "PROPOSER_OPERATIONALLY_UNAVAILABLE")
        assert interrupted_body["braiding_attempts"]
        assert all(
            row["status"] == "NONTERMINAL"
            for row in interrupted_body["braiding_attempts"])
        assert len({
            row["nonterminal_attempt"]["attempt_id"]
            for row in interrupted_body["braiding_attempts"]
        }) == len(interrupted_body["braiding_attempts"])
        assert "canonical_verifier_observation" not in interrupted_body
        assert not os.path.exists(os.path.join(
            interrupted_output, BRAIDED.OUTPUT_SPEC_FILE))
        false_reason = copy.deepcopy(interrupted)
        false_reason["body"]["reason"] = "NO_EXACT_FUSION_PARENT"
        _must_fail(lambda: BRAIDED.validate_result(
            _remint(false_reason), interrupted_campaign, root=root,
            result_root=interrupted_output, repo=FIXTURE.REPO))

        if len(interrupted_body["braiding_attempts"]) > 1:
            reused_nonterminal = copy.deepcopy(interrupted)
            reused_nonterminal["body"]["braiding_attempts"][1][
                "nonterminal_attempt"] = copy.deepcopy(
                    reused_nonterminal["body"]["braiding_attempts"][0][
                        "nonterminal_attempt"])
            _must_fail(lambda: BRAIDED.validate_result(
                _remint(reused_nonterminal), interrupted_campaign, root=root,
                result_root=interrupted_output, repo=FIXTURE.REPO))

    print(
        "causal_discovery_braided_positive_test: one source-blind F batch and "
        "each opened parent-bound R batch are archived and verified completely "
        "through one persistent canonical worker; first braided positive "
        "selection, exact parent joins, operational nonterminal separation, "
        "and all-false independent/identity/novelty/admission/release/writer/"
        "product authority PASS")


if __name__ == "__main__":
    main()
