"""Real frozen-main-agent integration for causal F-to-R discovery.

Run only from a clean committed repository tip.  The main-agent kernel freezes
the exact adapter bytes, scrubs external-source inputs, executes the registered
persistent-verifier F-to-dependent-R action, checks only its action-local
result in the parent, and records a machine-local operational artifact.
"""

import json
import os
import sys
import tempfile

import causal_discovery_braided_positive as BRAIDED
import causal_discovery_positive_test as FIXTURE


HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SYSTEM = os.path.join(REPO, "harness", "system")
if SYSTEM not in sys.path:
    sys.path.insert(0, SYSTEM)
from agent_system import AgentSystem  # noqa: E402


def main():
    if not (
            os.environ.get("JULIA_BIN") and
            os.environ.get("JULIA_VERIFY_PROJECT")):
        print(
            "causal_discovery_braided_positive_agent_integration_test: "
            "runtime unavailable; no scientific result")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-braided-agent-integration-") as temporary:
        candidate_root = os.path.join(temporary, "candidate")
        os.makedirs(candidate_root)
        campaign_path = FIXTURE._campaign(
            candidate_root, "vec-z2-braided-agent", FIXTURE._vec_z2(),
            profile="braided_fusion_category")
        work = os.path.join(temporary, "agent-work")
        os.makedirs(work)
        registry = {
            "campaigns": {
                "causal-braided-agent-real": {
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
                "campaign": "causal-braided-agent-real",
                "adapter": "causal-category-braided-positive@v1-candidate",
            },
        }
        task = {
            "task": "CAUSAL-BRAIDED-AGENT-INTEGRATION",
            "title": "Frozen causal braided positive integration",
        }
        original_full_validate = BRAIDED.validate_result
        original_immediate_validate = BRAIDED.validate_immediate_run_output
        immediate_checks = []

        def forbidden_parent_full_validate(*_arguments, **_keywords):
            raise AssertionError(
                "main-agent parent repeated persisted archive validation")

        def observed_immediate_validate(*arguments, **keywords):
            immediate_checks.append(arguments[0]["result_id"])
            return original_immediate_validate(*arguments, **keywords)

        BRAIDED.validate_result = forbidden_parent_full_validate
        BRAIDED.validate_immediate_run_output = observed_immediate_validate
        try:
            receipt, adjudicator = system._exec_discovery_action(
                task, directive, 0)
        finally:
            BRAIDED.validate_result = original_full_validate
            BRAIDED.validate_immediate_run_output = original_immediate_validate
        result = receipt["adapter_result"]
        assert adjudicator == (
            "causal_discovery_braided_positive."
            "validate_immediate_run_output")
        assert immediate_checks == [result["result_id"]]
        assert receipt["schema"] == "main-agent-discovery-action-receipt@v1"
        assert receipt["adapter"]["id"] == (
            "causal-category-braided-positive@v1-candidate")
        assert result["schema"] == BRAIDED.SCHEMA
        body = result["body"]
        assert body["outcome"] == "VERIFIED_BRAIDED_POSITIVE"
        assert body["fusion_attempt"][
            "all_archived_proposals_locally_verified"] is True
        assert body["braiding_attempts"]
        assert all(
            row["status"] != "COMPLETED" or
            row["attempt"]["all_archived_proposals_locally_verified"] is True
            for row in body["braiding_attempts"])
        assert "telemetry" not in BRAIDED.CI.canonical_json(result)
        assert body["independent_replay_required_before_admission"] is False
        assert body["independent_replay_requirement_is_claim_selected"] is True
        assert body["independent_replay_carried_by_this_result"] is False
        assert all(body[field] is False for field in BRAIDED._FALSE_AUTHORITIES)
        recorded = json.load(open(os.path.join(work, "campaigns.json")))
        result_path = recorded["campaigns"]["causal-braided-agent-real"][
            "artifacts"]["causal_discovery_braided_positive_result"]
        assert os.path.isfile(result_path)
        assert os.path.commonpath([
            os.path.realpath(work), os.path.realpath(result_path)]) == (
                os.path.realpath(work))

    print(
        "causal_discovery_braided_positive_agent_integration_test: exact "
        "committed main-agent freeze, source firewall, complete F-to-dependent-R "
        "archives, persistent canonical verification, and action-local parent "
        "checking PASS; independent replay, identity, novelty, admission, "
        "release, writer, and product authority remain false")


if __name__ == "__main__":
    main()
