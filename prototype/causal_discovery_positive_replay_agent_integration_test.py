"""Committed-tip main-agent integration for causal discovery F replay.

Run only on the exact clean commit containing this test.  It asks the main
agent first to produce the causal F-positive result and then to dispatch the
separately registered fresh AtlasFIndependent replay.  This is a local
validity evidence path, not category identity, novelty, or admission.
"""

import json
import os
import sys
import tempfile

import causal_discovery_positive_replay as REPLAY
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
            "causal_discovery_positive_replay_agent_integration_test: "
            "runtime unavailable; no scientific result")
        return
    with tempfile.TemporaryDirectory(
            prefix="autotqft-causal-replay-agent-") as temporary:
        candidate_root = os.path.join(temporary, "candidate")
        os.makedirs(candidate_root)
        campaign_path = FIXTURE._campaign(
            candidate_root, "vec-z2-agent-replay", FIXTURE._vec_z2())
        work = os.path.join(temporary, "agent-work")
        os.makedirs(work)
        registry_path = os.path.join(work, "campaigns.json")
        with open(registry_path, "w") as handle:
            json.dump({
                "campaigns": {
                    "causal-agent-replay": {
                        "kind": "discovery",
                        "campaign_file": campaign_path,
                        "candidate_root": candidate_root,
                    },
                },
            }, handle, indent=1, sort_keys=True)
            handle.write("\n")

        system = AgentSystem(root=REPO, work=work)
        discovery_commands = []
        original_run_discovery_command = system._run_discovery_command

        def recorded_discovery_command(argv, budget_s, environment):
            if os.path.basename(argv[1]) in {
                    "causal_discovery_positive.py",
                    "causal_discovery_positive_replay.py"}:
                discovery_commands.append(
                    (os.path.basename(argv[1]), argv[2]))
            return original_run_discovery_command(
                argv, budget_s, environment)

        system._run_discovery_command = recorded_discovery_command
        task = {
            "task": "CAUSAL-AGENT-INDEPENDENT-REPLAY",
            "title": "Frozen causal category independent F replay",
        }
        proposal_directive = {
            "kind": "discovery-theory-proposal",
            "params": {
                "campaign": "causal-agent-replay",
                "adapter": "causal-category-positive@v1-candidate",
            },
        }
        proposal_receipt, proposal_adjudicator = (
            system._exec_discovery_action(task, proposal_directive, 0))
        assert proposal_adjudicator == (
            "causal_discovery_positive.validate_immediate_run_output")
        assert proposal_receipt["adapter_result"]["body"]["outcome"] == (
            "VERIFIED_POSITIVE")

        replay_directive = {
            "kind": "discovery-candidate-replay",
            "params": {
                "campaign": "causal-agent-replay",
                "adapter":
                    "causal-category-positive-replay@v1-candidate",
            },
        }
        original_execute_once = REPLAY._execute_once
        REPLAY._execute_once = lambda *args, **kwargs: (_ for _ in ()).throw(
            AssertionError(
                "agent parent repeated the independent mathematical replay"))
        try:
            replay_receipt, replay_adjudicator = system._exec_discovery_action(
                task, replay_directive, 0)
        finally:
            REPLAY._execute_once = original_execute_once
        result = replay_receipt["adapter_result"]
        assert replay_adjudicator == (
            "causal_discovery_positive_replay."
            "validate_immediate_builder_output")
        assert discovery_commands == [
            ("causal_discovery_positive.py", "run"),
            ("causal_discovery_positive_replay.py", "replay"),
        ]
        assert replay_receipt["schema"] == (
            "main-agent-discovery-action-receipt@v1")
        assert replay_receipt["adapter"]["id"] == (
            "causal-category-positive-replay@v1-candidate")
        assert result["schema"] == REPLAY.SCHEMA
        assert result["body"]["math_result"]["outcome"] == "PROVED"
        independent = result["body"]["independent_receipt"]["body"]
        assert independent["verifier_role"] == "independent_exact_replay"
        assert independent["independent_from_parent"] is True
        assert independent["fresh_process"] is True
        assert all(
            result["body"][field] is False
            for field in REPLAY._FALSE_AUTHORITIES)

        recorded = json.load(open(registry_path))
        artifacts = recorded["campaigns"]["causal-agent-replay"][
            "artifacts"]
        assert os.path.isfile(artifacts[
            "causal_discovery_positive_result"])
        assert os.path.isfile(artifacts[
            "causal_discovery_positive_independent_replay"])
        assert all(
            os.path.commonpath([
                os.path.realpath(work), os.path.realpath(path)]) ==
            os.path.realpath(work)
            for path in artifacts.values())

    print(
        "causal_discovery_positive_replay_agent_integration_test: exact "
        "committed main-agent proposal-to-independent-AtlasF replay PASS; "
        "identity, novelty, and admission remain false")


if __name__ == "__main__":
    main()
