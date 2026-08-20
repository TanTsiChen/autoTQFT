"""Real frozen-main-agent integration for post-freeze braided identity.

Run only from a clean committed repository tip.  The main-agent kernel freezes
the exact adapter bytes, executes source-blind proposal and local verification,
then records one exact SP2 identity after the braided result is durable.  The
parent process checks only the action-local result and reruns no algebra.
"""

import json
import os
import sys
import tempfile

import causal_discovery_braided_identity as IDENTITY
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
            "causal_discovery_braided_identity_agent_integration_test: "
            "runtime unavailable; no scientific result")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-identity-agent-") as temporary:
        candidate_root = os.path.join(temporary, "candidate")
        os.makedirs(candidate_root)
        campaign_path = FIXTURE._campaign(
            candidate_root, "vec-z2-identity-agent", FIXTURE._vec_z2(),
            profile="braided_fusion_category")
        work = os.path.join(temporary, "agent-work")
        os.makedirs(work)
        registry = {
            "campaigns": {
                "causal-identity-agent-real": {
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
                "campaign": "causal-identity-agent-real",
                "adapter": "causal-category-braided-identity@v1-candidate",
            },
        }
        task = {
            "task": "CAUSAL-IDENTITY-AGENT-INTEGRATION",
            "title": "Frozen causal braided identity integration",
        }
        original_full_validate = IDENTITY.validate_result
        original_immediate_validate = IDENTITY.validate_immediate_run_output
        immediate_checks = []

        def forbidden_parent_full_validate(*_arguments, **_keywords):
            raise AssertionError(
                "main-agent parent repeated persisted identity validation")

        def observed_immediate_validate(*arguments, **keywords):
            immediate_checks.append(arguments[0]["result_id"])
            return original_immediate_validate(*arguments, **keywords)

        IDENTITY.validate_result = forbidden_parent_full_validate
        IDENTITY.validate_immediate_run_output = observed_immediate_validate
        try:
            receipt, adjudicator = system._exec_discovery_action(
                task, directive, 0)
        finally:
            IDENTITY.validate_result = original_full_validate
            IDENTITY.validate_immediate_run_output = original_immediate_validate

        result = receipt["adapter_result"]
        assert adjudicator == (
            "causal_discovery_braided_identity."
            "validate_immediate_run_output")
        assert immediate_checks == [result["result_id"]]
        assert receipt["schema"] == "main-agent-discovery-action-receipt@v1"
        assert receipt["adapter"]["id"] == (
            "causal-category-braided-identity@v1-candidate")
        assert result["schema"] == IDENTITY.SCHEMA
        body = result["body"]
        assert body["outcome"] == "EXACT_IDENTITY_ESTABLISHED"
        assert body["one_presentation_orbit_identity_established"] is True
        assert body["local_category_algebra_recomputed"] is False
        assert body["persistent_artifact_emitted"] is True
        assert body["standalone_durable_identity_authority"] is False
        assert body["runtime_attestation_bound"] is False
        assert body["own_canon_status"] == "NOT_EVALUATED"
        assert body["three_database_status"] == "NOT_EVALUATED"
        assert all(body[field] is False for field in IDENTITY._FALSE_AUTHORITIES)

        recorded = json.load(open(os.path.join(work, "campaigns.json")))
        result_path = recorded["campaigns"]["causal-identity-agent-real"][
            "artifacts"]["causal_discovery_braided_identity_result"]
        assert os.path.isfile(result_path)
        assert os.path.commonpath([
            os.path.realpath(work), os.path.realpath(result_path)]) == (
                os.path.realpath(work))

    print(
        "causal_discovery_braided_identity_agent_integration_test: exact "
        "committed main-agent freeze, source-blind F/R proposal and local "
        "verification, one post-freeze SP2 identity, and action-local parent "
        "checking PASS; reference status, novelty, admission, release, writer, "
        "and product authority remain false")


if __name__ == "__main__":
    main()
