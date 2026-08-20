#!/usr/bin/env python3
"""Focused current-path source-blind Vec(Z2) known-match sentinel.

The proposition is deliberately narrow: one source-blind normal-return
candidate is archived, locally verified, assigned its exact scalar SP2
identity, and found equal to one current own-canon occurrence.  The own-canon
reference is opened only after the candidate identity is frozen.  This is not
reference-universe closure or a novelty, admission, release, writer, or
product result.

Python owns source isolation, archive accounting, receipt/parent binding, and
authority validation.  The persistent Julia workers own proposal generation
and exact C4/C5 evaluation; a separate Julia identity kernel owns SP2.  Those
roles are composed here and are not interchangeable.
"""

import copy
import os
import tempfile
import time

import canonical_identity as CI
import causal_discovery_braided_positive as DISCOVER
import causal_discovery_positive_test as FIXTURE
import discovery_campaign as CAMPAIGN
import solver_verifier_causal_survivor_identity as SURVIVOR
import solver_verifier_own_canon_scalar_reference as REFERENCE


def _must_fail(action, expected=(ValueError,)):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract discover sentinel mutation was accepted")


def _remint_discovery(document):
    changed = copy.deepcopy(document)
    changed["result_id"] = DISCOVER._result_id(changed["body"])
    return changed


def _vec_z2_reference_ids(spec):
    """Select the frozen regression oracle from candidate coordinates only."""
    if (
            spec.get("indexing") != "scalar@v1" or
            spec.get("multiplicity_free") is not True or
            len(spec.get("labels", [])) != 2 or
            len(spec.get("F", {})) != 1 or
            len(spec.get("R", {})) != 1):
        raise AssertionError("selected candidate is not the Vec(Z2) sentinel")
    f_value, = spec["F"].values()
    r_value, = spec["R"].values()
    if f_value != {"rat": [1, 1]}:
        raise AssertionError(
            "first current Vec(Z2) F survivor left the rational reference lane")
    child_by_r = {
        (1, 1): "SOLVED:R2_001/1/R1",
        (-1, 1): "SOLVED:R2_001/1/R2",
    }
    try:
        numerator, denominator = r_value["rat"]
        child_id = child_by_r[(numerator, denominator)]
    except (KeyError, TypeError, ValueError) as exc:
        raise AssertionError(
            "first current Vec(Z2) R survivor left the exact reference lane") \
            from exc
    return "SOLVED:R2_001/1", child_id


def _assert_false_authority(document, fields):
    body = document["body"]
    assert all(body[field] is False for field in fields)


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "source_blind_discover_own_canon_known_match_test: exact runtime "
            "unavailable; no scientific verdict")
        return

    started = time.monotonic()
    with tempfile.TemporaryDirectory(
            prefix="autotqft-source-blind-known-match-") as root:
        campaign_path = FIXTURE._campaign(
            root, "vec-z2-known-match", FIXTURE._vec_z2(),
            profile="braided_fusion_category")
        output = os.path.join(root, "output")
        hostile = dict(os.environ)
        forbidden = (
            set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) |
            set(CAMPAIGN.PRIOR_PRODUCT_ENVIRONMENT))
        for name in forbidden:
            hostile[name] = os.path.join(root, "forbidden-source", name)

        session_class = DISCOVER.LOCAL_CAMPAIGN.LocalVerificationCampaignSession
        proposer_class = (
            DISCOVER.PROPOSER_CAMPAIGN.CausalProposalCampaignSession)
        original_enter = session_class.__enter__
        original_primary = session_class.execute_primary_batch
        original_child = session_class.execute_braided_child_batch
        original_verifier_launch = DISCOVER.LOCAL_CAMPAIGN._launch_worker
        original_proposer_launch = DISCOVER.PROPOSER_CAMPAIGN._launch_worker
        original_fusion = DISCOVER.ATTEMPT.supervise_scalar_fusion
        original_braiding = DISCOVER.ATTEMPT.supervise_scalar_braiding
        original_summary = DISCOVER._attempt_summary
        original_validate_verifier_telemetry = (
            DISCOVER._validate_verifier_telemetry)
        original_read_entry = REFERENCE._read_entry
        original_survivor_kernel = SURVIVOR._run_kernel
        original_one_shot_primary = (
            DISCOVER.ATTEMPT.LOCAL_BATCH.execute_primary_batch)
        original_one_shot_child = (
            DISCOVER.ATTEMPT.LOCAL_BATCH.execute_braided_child_batch)
        original_one_shot_proposer = (
            DISCOVER.ATTEMPT.ADAPTER._run_category_driver)

        observations = []
        verifier_launches = []
        proposer_launches = []
        calls = {"C4": 0, "C5": 0}
        live = {
            "verifier": None,
            "clean_environment": None,
            "fusion_rows": None,
            "survivor": None,
            "reference": None,
            "comparison": None,
            "candidate_counts": None,
            "candidate_telemetry": None,
            "post_lookup_counts": None,
        }

        def observed_enter(self):
            entered = original_enter(self)
            assert entered is self
            assert live["verifier"] is None
            live["verifier"] = self
            return entered

        def observed_primary(self, items, categorical_profile="fusion_category"):
            calls["C4"] += 1
            observations.append(("C4", len(items)))
            return original_primary(self, items, categorical_profile)

        def observed_child(self, parent, items):
            calls["C5"] += 1
            observations.append(("C5", len(items)))
            return original_child(self, parent, items)

        def observed_verifier_launch(arguments, *, environment):
            verifier_launches.append(tuple(arguments))
            return original_verifier_launch(arguments, environment=environment)

        def observed_proposer_launch(arguments, *, environment):
            proposer_launches.append(tuple(arguments))
            return original_proposer_launch(arguments, environment=environment)

        def observed_fusion(*arguments, **keywords):
            assert not (forbidden & set(keywords["environment"]))
            live["clean_environment"] = dict(keywords["environment"])
            observations.append("source-blind-fusion-proposal")
            return original_fusion(*arguments, **keywords)

        def observed_braiding(*arguments, **keywords):
            assert not (forbidden & set(keywords["environment"]))
            observations.append("source-blind-braiding-proposal")
            return original_braiding(*arguments, **keywords)

        def observed_read_entry(entry_id):
            # Own-canon is a post-freeze consumer, never proposer input.
            assert live["survivor"] is not None
            observations.append(("post-freeze-own-canon-read", entry_id))
            return original_read_entry(entry_id)

        def observed_survivor_kernel(spec_raw, environment):
            assert environment == live["clean_environment"]
            assert not (forbidden & set(environment))
            observations.append("source-blind-sp2-kernel")
            return original_survivor_kernel(spec_raw, environment)

        def forbidden_one_shot(*_arguments, **_keywords):
            raise AssertionError("sentinel bypassed a persistent worker")

        def observed_summary(attempt, verifications, role):
            raw_by_id, summary = original_summary(attempt, verifications, role)
            if role == "fusion":
                live["fusion_rows"] = tuple(verifications)
                return raw_by_id, summary
            if live["survivor"] is not None:
                raise AssertionError("sentinel opened a later parent after a match")
            fusion = next(
                row for row in live["fusion_rows"]
                if row.receipt["body"]["outcome"] == "PROVED")
            braided = next(
                row for row in verifications
                if row.receipt["body"]["outcome"] == "PROVED")

            live["candidate_counts"] = dict(calls)
            live["candidate_telemetry"] = copy.deepcopy(
                live["verifier"].telemetry)
            survivor = SURVIVOR.resolve_braided_survivor_identity(
                fusion, braided, environment=live["clean_environment"])
            SURVIVOR.validate_immediate_result(survivor)
            assert calls == live["candidate_counts"], (
                "survivor SP2 reran candidate C4/C5")
            live["survivor"] = survivor
            observations.append("candidate-sp2-frozen")

            selected_raw = braided.execution.artifact_bytes(
                braided.proposal_id)
            selected_spec = CI.loads_exact_json(selected_raw.decode("utf-8"))
            parent_id, child_id = _vec_z2_reference_ids(selected_spec)
            reference = REFERENCE.build_reference_identity(
                parent_id, child_id, live["verifier"],
                environment=live["clean_environment"])
            assert calls == {
                "C4": live["candidate_counts"]["C4"] + 1,
                "C5": live["candidate_counts"]["C5"] + 1,
            }, "one exact reference unexpectedly repeated C4/C5"
            comparison = REFERENCE.compare_survivor_to_reference(
                survivor, reference)
            live["post_lookup_counts"] = dict(calls)
            assert comparison["body"]["outcome"] == "EXACT_EQUIVALENT"
            assert comparison["body"]["proof_kind"] == (
                "COMPLETE_SCALAR_SP2_IDENTITY_EQUALITY")
            live["reference"] = reference
            live["comparison"] = comparison
            observations.append(("known-match", child_id))
            return raw_by_id, summary

        def validate_candidate_stage_telemetry(
                _whole_session_telemetry, fusion_attempt,
                braiding_attempts):
            # The source-blind discovery claim owns the pre-reference prefix;
            # the same worker's post-freeze reference calls are counted and
            # checked separately below.
            return original_validate_verifier_telemetry(
                live["candidate_telemetry"], fusion_attempt,
                braiding_attempts)

        session_class.__enter__ = observed_enter
        session_class.execute_primary_batch = observed_primary
        session_class.execute_braided_child_batch = observed_child
        DISCOVER.LOCAL_CAMPAIGN._launch_worker = observed_verifier_launch
        DISCOVER.PROPOSER_CAMPAIGN._launch_worker = observed_proposer_launch
        DISCOVER.ATTEMPT.supervise_scalar_fusion = observed_fusion
        DISCOVER.ATTEMPT.supervise_scalar_braiding = observed_braiding
        DISCOVER._attempt_summary = observed_summary
        DISCOVER._validate_verifier_telemetry = (
            validate_candidate_stage_telemetry)
        REFERENCE._read_entry = observed_read_entry
        SURVIVOR._run_kernel = observed_survivor_kernel
        DISCOVER.ATTEMPT.LOCAL_BATCH.execute_primary_batch = forbidden_one_shot
        DISCOVER.ATTEMPT.LOCAL_BATCH.execute_braided_child_batch = (
            forbidden_one_shot)
        DISCOVER.ATTEMPT.ADAPTER._run_category_driver = forbidden_one_shot
        try:
            result = DISCOVER.run(
                campaign_path, root=root, output_dir=output,
                repo=FIXTURE.REPO, environment=hostile)
        finally:
            session_class.__enter__ = original_enter
            session_class.execute_primary_batch = original_primary
            session_class.execute_braided_child_batch = original_child
            DISCOVER.LOCAL_CAMPAIGN._launch_worker = original_verifier_launch
            DISCOVER.PROPOSER_CAMPAIGN._launch_worker = original_proposer_launch
            DISCOVER.ATTEMPT.supervise_scalar_fusion = original_fusion
            DISCOVER.ATTEMPT.supervise_scalar_braiding = original_braiding
            DISCOVER._attempt_summary = original_summary
            DISCOVER._validate_verifier_telemetry = (
                original_validate_verifier_telemetry)
            REFERENCE._read_entry = original_read_entry
            SURVIVOR._run_kernel = original_survivor_kernel
            DISCOVER.ATTEMPT.LOCAL_BATCH.execute_primary_batch = (
                original_one_shot_primary)
            DISCOVER.ATTEMPT.LOCAL_BATCH.execute_braided_child_batch = (
                original_one_shot_child)
            DISCOVER.ATTEMPT.ADAPTER._run_category_driver = (
                original_one_shot_proposer)

        body = result["body"]
        assert body["outcome"] == "VERIFIED_BRAIDED_POSITIVE"
        assert len(verifier_launches) == 1
        assert len(proposer_launches) == 1
        assert live["candidate_counts"] == {"C4": 1, "C5": 1}
        assert live["post_lookup_counts"] == {"C4": 2, "C5": 2}
        assert calls == live["post_lookup_counts"]
        assert observations.count("source-blind-sp2-kernel") == 2
        fusion_summary = body["fusion_attempt"]
        child_summary = body["braiding_attempts"][0]["attempt"]
        assert fusion_summary["all_archived_proposals_locally_verified"] is True
        assert child_summary["all_archived_proposals_locally_verified"] is True
        assert len(fusion_summary["proposal_ids"]) == len(
            fusion_summary["verification_rows"])
        assert len(child_summary["proposal_ids"]) == len(
            child_summary["verification_rows"])
        assert body["selected"]["parent_receipt_id"] == body[
            "braiding_attempts"][0]["parent_receipt_id"]
        assert body["selected"]["child_receipt_id"] == child_summary[
            "verification_rows"][0]["receipt"]["receipt_id"]
        assert observations.index("candidate-sp2-frozen") < next(
            index for index, row in enumerate(observations)
            if isinstance(row, tuple) and row[0] == "post-freeze-own-canon-read")

        _assert_false_authority(result, DISCOVER._FALSE_AUTHORITIES)
        _assert_false_authority(
            live["survivor"].document, SURVIVOR._FALSE_FIELDS)
        _assert_false_authority(
            live["reference"].document, REFERENCE._FALSE_FIELDS)
        comparison_false = (
            "reference_scope_completeness_authority", "novelty_authority",
            "admission_authority", "release_authority", "writer_authority",
            "product_authority")
        _assert_false_authority(live["comparison"], comparison_false)

        # Complete-batch omission, duplication, and reordering remain fatal.
        omitted = copy.deepcopy(result)
        omitted["body"]["braiding_attempts"][0]["attempt"][
            "verification_rows"].pop()
        _must_fail(lambda: DISCOVER.validate_result(
            _remint_discovery(omitted), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        duplicated = copy.deepcopy(result)
        duplicated["body"]["braiding_attempts"][0]["attempt"][
            "verification_rows"].append(copy.deepcopy(
                duplicated["body"]["braiding_attempts"][0]["attempt"][
                    "verification_rows"][0]))
        _must_fail(lambda: DISCOVER.validate_result(
            _remint_discovery(duplicated), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        reordered = copy.deepcopy(result)
        child_rows = reordered["body"]["braiding_attempts"][0]["attempt"][
            "verification_rows"]
        assert len(child_rows) > 1
        child_rows.reverse()
        _must_fail(lambda: DISCOVER.validate_result(
            _remint_discovery(reordered), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        wrong_parent = copy.deepcopy(result)
        wrong_parent["body"]["braiding_attempts"][0][
            "parent_receipt_id"] = body["selected"]["child_receipt_id"]
        _must_fail(lambda: DISCOVER.validate_result(
            _remint_discovery(wrong_parent), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        escalated = copy.deepcopy(result)
        escalated["body"]["novelty_authority"] = True
        _must_fail(lambda: DISCOVER.validate_result(
            _remint_discovery(escalated), campaign_path, root=root,
            result_root=output, repo=FIXTURE.REPO))

        escalated_survivor = live["survivor"].document
        escalated_survivor["body"]["release_authority"] = True
        escalated_survivor["result_id"] = SURVIVOR._result_id(
            escalated_survivor["body"])
        _must_fail(
            lambda: SURVIVOR._validate_document(escalated_survivor),
            (SURVIVOR.CausalSurvivorIdentityRejected,))

        escalated_comparison = copy.deepcopy(live["comparison"])
        escalated_comparison["body"]["novelty_authority"] = True
        escalated_comparison["comparison_id"] = (
            "survivor-own-canon-comparison-sha256:" + REFERENCE._sha256(
                b"autoTQFT\0survivor-own-canon-pair-comparison@v1\0" +
                REFERENCE._canonical_bytes(escalated_comparison["body"])))
        _must_fail(lambda: REFERENCE._validate_comparison(
            escalated_comparison, live["survivor"], live["reference"]),
            (REFERENCE.OwnCanonReferenceRejected,))

        # A pre-verification proposer stop is operational and opens neither a
        # verifier nor own-canon.  It cannot become a category or known match.
        interrupted_campaign = FIXTURE._campaign(
            root, "vec-z2-known-match-interrupted", FIXTURE._vec_z2(),
            profile="braided_fusion_category")
        interrupted_output = os.path.join(root, "interrupted")
        original_execute = proposer_class.execute

        def interrupted_execute(self, _mode, _raw, *, dispatch_observer=None):
            self._request_ordinal += 1
            dispatch_observer()
            self._poison("synthetic pre-return operational stop")

        proposer_class.execute = interrupted_execute
        try:
            interrupted = DISCOVER.run(
                interrupted_campaign, root=root,
                output_dir=interrupted_output, repo=FIXTURE.REPO,
                environment=hostile)
        finally:
            proposer_class.execute = original_execute
        assert interrupted["body"]["outcome"] == "UNRESOLVED"
        assert interrupted["body"]["reason"] == "FUSION_PRODUCER_NONTERMINAL"
        assert interrupted["body"]["selected"] is None
        assert interrupted["body"]["fusion_attempt"] is None
        assert interrupted["body"]["braiding_attempts"] == []
        _assert_false_authority(interrupted, DISCOVER._FALSE_AUTHORITIES)

    elapsed = time.monotonic() - started
    print(
        "source_blind_discover_own_canon_known_match_test: real N -> one "
        "persistent F/R proposer -> one persistent C4/C5 verifier -> "
        "survivor SP2 -> one exact post-freeze own-canon Vec(Z2) known match "
        "PASS; complete opened batches, exact parent binding, no candidate "
        "C4/C5 replay, operational/source-leak/adversarial controls, and "
        "all-false novelty/admission/release/writer/product authority PASS "
        "(%.2fs)" % elapsed)


if __name__ == "__main__":
    main()
