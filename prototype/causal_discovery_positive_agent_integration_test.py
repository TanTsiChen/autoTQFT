"""Real frozen-main-agent integration for the causal F-positive candidate.

Run only from a clean committed repository tip.  The main-agent kernel must
freeze the adapter at that exact Git snapshot, scrub external-source inputs,
execute the causal archive-qualified batch route, revalidate its result, and
record only a machine-local operational artifact.  Passing this integration
does not supply independent replay, identity, novelty, or admission authority.
"""

import json
import os
import sys
import tempfile

import causal_discovery_positive as POSITIVE
import causal_discovery_positive_test as FIXTURE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SYSTEM = os.path.join(REPO, "harness", "system")
if SYSTEM not in sys.path:
    sys.path.insert(0, SYSTEM)
from agent_system import AgentSystem  # noqa: E402


def main():
    if not (os.environ.get("JULIA_BIN") and os.environ.get(
            "JULIA_VERIFY_PROJECT")):
        print(
            "causal_discovery_positive_agent_integration_test: runtime "
            "unavailable; no scientific result")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-agent-integration-") as temporary:
        candidate_root = os.path.join(temporary, "candidate")
        os.makedirs(candidate_root)
        campaign_path = FIXTURE._campaign(
            candidate_root, "vec-z2-agent", FIXTURE._vec_z2())
        work = os.path.join(temporary, "agent-work")
        os.makedirs(work)
        registry = {
            "campaigns": {
                "causal-agent-real": {
                    "kind": "discovery",
                    "campaign_file": campaign_path,
                    "candidate_root": candidate_root,
                }
            }
        }
        with open(os.path.join(work, "campaigns.json"), "w") as handle:
            json.dump(registry, handle, indent=1, sort_keys=True)
            handle.write("\n")

        system = AgentSystem(root=REPO, work=work)
        directive = {
            "kind": "discovery-theory-proposal",
            "params": {
                "campaign": "causal-agent-real",
                "adapter": "causal-category-positive@v1-candidate",
            },
        }
        task = {
            "task": "CAUSAL-AGENT-INTEGRATION",
            "title": "Frozen causal category positive integration",
        }
        original_full_validate = POSITIVE.validate_result
        original_immediate_validate = POSITIVE.validate_immediate_run_output
        immediate_checks = []

        def forbidden_parent_full_validate(*_arguments, **_keywords):
            raise AssertionError(
                "main-agent parent repeated persisted archive validation")

        def observed_immediate_validate(*arguments, **keywords):
            immediate_checks.append(arguments[0]["result_id"])
            return original_immediate_validate(*arguments, **keywords)

        POSITIVE.validate_result = forbidden_parent_full_validate
        POSITIVE.validate_immediate_run_output = observed_immediate_validate
        try:
            receipt, adjudicator = system._exec_discovery_action(
                task, directive, 0)
        finally:
            POSITIVE.validate_result = original_full_validate
            POSITIVE.validate_immediate_run_output = original_immediate_validate
        result = receipt["adapter_result"]
        assert adjudicator == (
            "causal_discovery_positive.validate_immediate_run_output")
        assert immediate_checks == [result["result_id"]]
        assert receipt["schema"] == "main-agent-discovery-action-receipt@v1"
        assert receipt["adapter"]["id"] == (
            "causal-category-positive@v1-candidate")
        assert result["schema"] == POSITIVE.SCHEMA
        assert result["body"]["outcome"] == "VERIFIED_POSITIVE"
        assert result["body"]["attempt"][
            "all_archived_proposals_locally_verified"] is True
        assert result["body"]["attempt"][
            "batch_verifier_process_count"] == 1
        assert result["body"][
            "independent_replay_carried_by_this_result"] is False
        assert all(result["body"][field] is False
                   for field in POSITIVE._FALSE_AUTHORITIES)
        recorded = json.load(open(os.path.join(work, "campaigns.json")))
        result_path = recorded["campaigns"]["causal-agent-real"][
            "artifacts"]["causal_discovery_positive_result"]
        assert os.path.isfile(result_path)
        assert os.path.commonpath([
            os.path.realpath(work), os.path.realpath(result_path)]) == (
                os.path.realpath(work))

    print(
        "causal_discovery_positive_agent_integration_test: exact committed "
        "main-agent freeze, source-blind causal batch, and action-local result "
        "checking without a duplicate archive reopen "
        "PASS; independent replay and admission remain false")


if __name__ == "__main__":
    main()
