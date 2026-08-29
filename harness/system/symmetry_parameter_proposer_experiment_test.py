#!/usr/bin/env python3
"""Hermetic controls for the tool-free V4 symmetry-parameter proposer."""

from __future__ import annotations

import copy
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1] / "prototype"))

from agent_system import AgentSystem, BACKENDS  # noqa: E402
from agent_system_test import build_root, fake_output, ledger  # noqa: E402
import theory_symmetry_pointed_bicharacter_proposal_response as RESPONSE  # noqa: E402


def _copy_surface(root, relative):
    source = _HERE.parents[1] / relative
    target = Path(root) / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(source, target)


def _rejects(action, label):
    try:
        action()
    except (TypeError, ValueError):
        return
    raise AssertionError("symmetry parameter proposer accepted " + label)


def main():
    with tempfile.TemporaryDirectory() as temporary:
        root = build_root(temporary)
        work = os.path.join(temporary, "work")
        os.makedirs(work)
        for relative in (
            "harness/profiles/theory-proposer-experiment.json",
            "harness/profiles/theory-proposer-experiment.md",
            "harness/generated/theory-proposer-experiment.system.md",
            "prototype/schemas/"
            "theory_symmetry_pointed_bicharacter_proposal_response_v1_"
            "candidate.schema.json",
        ):
            _copy_surface(root, relative)

        directive_text = (
            'exec: {"kind":"experimental-propose-symmetry-parameter",'
            '"params":{"arm":"llm_guided"}}')
        ledger(root, "add", "P-V4", "V4 symmetry parameter proposal",
               "--note", directive_text)
        system = AgentSystem(root=root, work=work)
        task = system._fold_ledger()["P-V4"]
        directive = {
            "kind": "experimental-propose-symmetry-parameter",
            "params": {"arm": "llm_guided"},
        }
        kind = system.kinds[directive["kind"]]
        prompt = system._prompt_symmetry_parameter_experiment(
            task, directive, kind)
        assert RESPONSE.EXPERIMENT_KEY in prompt
        assert RESPONSE.PRODUCER_RULESET in prompt
        assert "Repeated codes" in prompt and "are permitted" in prompt
        assert "Do not emit N, F, or R coordinates" in prompt
        assert "Exact" in prompt and "external-database rows" in prompt
        assert "prior product entries" in prompt
        assert "no tools or feedback" in prompt
        assert all(code in prompt for code in (
            "0010", "0011", "0100", "0101",
            "1010", "1011", "1100", "1101"))
        assert kind["tools"] == ()
        assert kind["allowed_backends"] == ("openai-compat", "fake")
        assert kind["budget_s"] == 1800
        assert kind["generation"] == {
            "max_output_tokens": 4096,
            "feedback_round_count": 0,
        }
        assert system._ready_symmetry_parameter_experiment(
            task, directive) == (True, "")
        bad_ready = system._ready_symmetry_parameter_experiment(
            task, {"params": {"arm": "deterministic_control"}})
        assert bad_ready[0] is False and bad_ready[1].startswith("BAD_DIRECTIVE:")

        response = RESPONSE.build(["1101", "1011", "1101", "0010"])
        assert response["matrix_codes"].count("1101") == 2
        changed = copy.deepcopy(response)
        changed["matrix_codes"][0] = "1111"
        _rejects(lambda: RESPONSE.validate(changed), "an off-stratum code")
        changed = copy.deepcopy(response)
        changed["authority_boundaries"]["scientific_authority"] = True
        _rejects(lambda: RESPONSE.validate(changed), "scientific authority")
        changed = copy.deepcopy(response)
        changed["complete_nfr"] = True
        _rejects(lambda: RESPONSE.validate(changed), "a category-data field")

        _rejects(
            lambda: system.step(backend="claude-cli", task_id="P-V4"),
            "an unobserved tool-capable backend")
        assert system._fold_ledger()["P-V4"]["state"] == "queued"

        original_fake = BACKENDS["fake"]

        def bounded_fake(system_prompt, task_prompt, budget_s, tools=(),
                         cwd=None, sandbox=None, max_output_tokens=None):
            del system_prompt, task_prompt, cwd
            assert budget_s == 1800
            assert tools == () and sandbox is None
            assert max_output_tokens == 4096
            return {
                "text": Path(
                    os.environ["AUTOTQFT_AGENT_FAKE_OUTPUT"]).read_text(),
                "model": "fake-v4-proposer-model",
                "usage": {
                    "prompt_tokens": 600,
                    "completion_tokens": 80,
                    "total_tokens": 680,
                },
            }

        BACKENDS["fake"] = bounded_fake
        try:
            fake_output(temporary, "v4-response.json", json.dumps(response))
            run = system.step(backend="fake", task_id="P-V4")
        finally:
            BACKENDS["fake"] = original_fake
        assert run["verdict"] == "ACCEPTED"
        artifact = json.loads((Path(root) / run["artifact"]).read_text())
        assert RESPONSE.validate(artifact) == response
        manifest = json.loads((Path(root) / run["manifest"]).read_text())
        assert manifest["kind"] == directive["kind"]
        assert manifest["backend"] == "fake"
        assert manifest["model"] == "fake-v4-proposer-model"
        assert manifest["generation"]["configured_tools"] == []
        assert manifest["generation"]["reported_usage"] == {
            "input_tokens": 600,
            "output_tokens": 80,
            "total_tokens": 680,
        }
        assert manifest["generation"][
            "actual_hidden_compute_equality_attested"] is False
        assert manifest["generation"]["scientific_authority"] is False
        assert manifest["generation"]["execution_authority"] is False
        assert manifest["generation"][
            "permanent_proposer_role_authority"] is False

    print(
        "symmetry_parameter_proposer_experiment_test: PASS slots=4 "
        "duplicates_retained=true tools=0 wall_budget_s=1800 "
        "max_output_tokens=4096 fake_transport_only=true authority=false")


if __name__ == "__main__":
    main()
