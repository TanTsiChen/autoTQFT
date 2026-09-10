"""Focused real/adversarial post-freeze braided identity checks."""

import copy
import os
import tempfile

import causal_discovery_braided_identity as IDENTITY
import causal_discovery_braided_positive as BRAIDED
import causal_discovery_positive_test as FIXTURE
import discovery_campaign as CAMPAIGN


def _remint(document):
    changed = copy.deepcopy(document)
    changed["result_id"] = IDENTITY._result_id(changed["body"])
    return changed


def _must_fail(action, expected=(ValueError,)):
    try:
        action()
    except expected:
        return
    raise AssertionError("off-contract post-freeze identity was accepted")


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "causal_discovery_braided_identity_test: runtime unavailable; "
            "no scientific verdict")
        return

    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-braided-identity-") as root:
        campaign = FIXTURE._campaign(
            root, "vec-z2-post-freeze-identity", FIXTURE._vec_z2(),
            profile="braided_fusion_category")
        output = os.path.join(root, "output")
        hostile = dict(os.environ)
        forbidden = (
            set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) |
            set(CAMPAIGN.PRIOR_PRODUCT_ENVIRONMENT))
        for name in forbidden:
            hostile[name] = os.path.join(root, "forbidden-source", name)

        _must_fail(lambda: BRAIDED.run(
            campaign, root=root, output_dir=output, repo=FIXTURE.REPO,
            environment=hostile, _post_freeze_consumer=lambda *_args: None))
        assert not os.path.exists(output)

        session = BRAIDED.LOCAL_CAMPAIGN.LocalVerificationCampaignSession
        original_primary = session.execute_primary_batch
        original_child = session.execute_braided_child_batch
        original_kernel = IDENTITY.SURVIVOR._run_kernel_batch
        original_parent_validate = BRAIDED.validate_result
        counts = {"C4": 0, "C5": 0, "SP2": 0}
        parent_validations = []

        def observed_primary(self, items, categorical_profile="fusion_category"):
            counts["C4"] += 1
            return original_primary(self, items, categorical_profile)

        def observed_child(self, parent, items):
            counts["C5"] += 1
            return original_child(self, parent, items)

        def observed_kernel(spec_raw, environment):
            counts["SP2"] += 1
            assert not (forbidden & set(environment))
            assert os.path.isfile(os.path.join(output, BRAIDED.RESULT_FILE))
            assert len(parent_validations) == 1
            return original_kernel(spec_raw, environment)

        def observed_parent_validate(*arguments, **keywords):
            validated = original_parent_validate(*arguments, **keywords)
            parent_validations.append(validated["result_id"])
            return validated

        session.execute_primary_batch = observed_primary
        session.execute_braided_child_batch = observed_child
        IDENTITY.SURVIVOR._run_kernel_batch = observed_kernel
        BRAIDED.validate_result = observed_parent_validate
        try:
            result = IDENTITY.run(
                campaign, root=root, output_dir=output, repo=FIXTURE.REPO,
                environment=hostile)
        finally:
            session.execute_primary_batch = original_primary
            session.execute_braided_child_batch = original_child
            IDENTITY.SURVIVOR._run_kernel_batch = original_kernel
            BRAIDED.validate_result = original_parent_validate

        body = result["body"]
        assert counts == {"C4": 1, "C5": 1, "SP2": 1}
        assert parent_validations == [
            body["parent_discovery_result"]["artifact_id"]]
        assert body["outcome"] == "EXACT_IDENTITY_ESTABLISHED"
        assert body["one_presentation_orbit_identity_established"] is True
        assert body["local_category_algebra_recomputed"] is False
        assert body["persistent_artifact_emitted"] is True
        assert body["standalone_durable_identity_authority"] is False
        assert body["runtime_attestation_bound"] is False
        assert body["operational_retry_requires_new_output_root"] is True
        assert body["own_canon_status"] == "NOT_EVALUATED"
        assert body["three_database_status"] == "NOT_EVALUATED"
        assert all(body[field] is False for field in IDENTITY._FALSE_AUTHORITIES)
        survivor = body["survivor_identity_result"]
        assert survivor["body"]["one_presentation_orbit_identity_established"] \
            is True
        assert survivor["body"]["semantic_subject"]["payload"]["level"] == \
            "R"

        original_reopen = BRAIDED.ATTEMPT._open_completed_attempt_state

        def forbidden_reopen(*_arguments, **_keywords):
            raise AssertionError("immediate identity validation reopened archive")

        BRAIDED.ATTEMPT._open_completed_attempt_state = forbidden_reopen
        try:
            IDENTITY.validate_immediate_run_output(
                result, campaign, root=root, result_root=output,
                repo=FIXTURE.REPO)
        finally:
            BRAIDED.ATTEMPT._open_completed_attempt_state = original_reopen

        def forbidden_algebra(*_arguments, **_keywords):
            raise AssertionError("persisted identity validation reran algebra")

        session.execute_primary_batch = forbidden_algebra
        session.execute_braided_child_batch = forbidden_algebra
        IDENTITY.SURVIVOR._run_kernel_batch = forbidden_algebra
        try:
            IDENTITY.validate_result(
                result, campaign, root=root, result_root=output,
                repo=FIXTURE.REPO)
        finally:
            session.execute_primary_batch = original_primary
            session.execute_braided_child_batch = original_child
            IDENTITY.SURVIVOR._run_kernel_batch = original_kernel

        parent_drift = copy.deepcopy(result)
        parent_drift["body"]["parent_discovery_result"]["sha256"] = "0" * 64
        _must_fail(lambda: IDENTITY.validate_result(
            _remint(parent_drift), campaign, root=root, result_root=output,
            repo=FIXTURE.REPO))

        archive_drift = copy.deepcopy(result)
        evidence = archive_drift["body"]["survivor_identity_result"]["body"]
        evidence["braided_archive_binding"] = copy.deepcopy(
            evidence["fusion_archive_binding"])
        evidence_document = archive_drift["body"]["survivor_identity_result"]
        evidence_document["result_id"] = IDENTITY.SURVIVOR._result_id(evidence)
        _must_fail(lambda: IDENTITY.validate_result(
            _remint(archive_drift), campaign, root=root, result_root=output,
            repo=FIXTURE.REPO))

        authority = copy.deepcopy(result)
        authority["body"]["own_canon_reference_authority"] = True
        _must_fail(lambda: IDENTITY.validate_result(
            _remint(authority), campaign, root=root, result_root=output,
            repo=FIXTURE.REPO))

        false_status = copy.deepcopy(result)
        false_status["body"]["own_canon_status"] = "MATCHED"
        _must_fail(lambda: IDENTITY.validate_result(
            _remint(false_status), campaign, root=root, result_root=output,
            repo=FIXTURE.REPO))

        extra = copy.deepcopy(result)
        extra["body"]["absolute_novelty"] = False
        _must_fail(lambda: IDENTITY.validate_result(
            _remint(extra), campaign, root=root, result_root=output,
            repo=FIXTURE.REPO))

    print(
        "causal_discovery_braided_identity_test: frozen source-blind braided "
        "positive -> one exact SP2 identity PASS; zero C4/C5 replay, no "
        "reference lookup, exact archive joins, persisted non-reexecution, "
        "and all-false external-status/admission/release/product authority PASS")


if __name__ == "__main__":
    main()
