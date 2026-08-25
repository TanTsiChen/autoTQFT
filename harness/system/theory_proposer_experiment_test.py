#!/usr/bin/env python3
"""Hermetic paired controls for the tool-free structured proposer kind."""

from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import urllib.request

_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))
sys.path.insert(0, str(_HERE.parents[1] / "prototype"))

import agent_system as AGENT_SYSTEM  # noqa: E402
from agent_system import AgentSystem, BACKENDS  # noqa: E402
from agent_system_test import build_root, fake_output, ledger  # noqa: E402
import theory_structured_ansatz_proposal_response as RESPONSE  # noqa: E402


def _cyclic(order, key):
    labels = [str(value) for value in range(order)]
    return {
        "schema": RESPONSE.ANSATZ_SCHEMA,
        "ansatz_key": key,
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": order,
            "labels": labels,
            "unit_label": "0",
            "coefficients": [
                [left, right, str((int(left) + int(right)) % order), 1]
                for left in labels for right in labels
            ],
            "zero_coefficients_implicit": True,
        },
    }


def _copy_surface(root, relative):
    source = _HERE.parents[1] / relative
    target = Path(root) / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(source, target)


def main():
    with tempfile.TemporaryDirectory() as temporary:
        root = build_root(temporary)
        work = os.path.join(temporary, "work")
        os.makedirs(work)
        for relative in (
            "harness/profiles/theory-proposer-experiment.json",
            "harness/profiles/theory-proposer-experiment.md",
            "harness/generated/theory-proposer-experiment.system.md",
            "prototype/schemas/theory_structured_ansatz_proposal_response_v1_candidate.schema.json",
            "prototype/schemas/structured_based_ring_ansatz_v1_candidate.schema.json",
            "prototype/literature/initial_theory_proposal_context_v1.json",
        ):
            _copy_surface(root, relative)

        context_free_directive = (
            'exec: {"kind":"experimental-propose-structured-ansatz",'
            '"params":{"arm":"context_free"}}')
        literature_directive = (
            'exec: {"kind":"experimental-propose-structured-ansatz",'
            '"params":{"arm":"literature_informed"}}')
        ledger(root, "add", "P-CF", "context-free ansatz proposal",
               "--note", context_free_directive)
        ledger(root, "add", "P-LIT", "literature ansatz proposal",
               "--note", literature_directive)
        system = AgentSystem(root=root, work=work)

        control_task = system._fold_ledger()["P-CF"]
        informed_task = system._fold_ledger()["P-LIT"]
        context_file = Path(root) / (
            "prototype/literature/initial_theory_proposal_context_v1.json")
        context_file.unlink()
        control_prompt = system._prompt_structured_ansatz_experiment(
            control_task,
            {"kind": "experimental-propose-structured-ansatz",
             "params": {"arm": "context_free"}},
            system.kinds["experimental-propose-structured-ansatz"])
        _copy_surface(
            root,
            "prototype/literature/initial_theory_proposal_context_v1.json")
        informed_prompt = system._prompt_structured_ansatz_experiment(
            informed_task,
            {"kind": "experimental-propose-structured-ansatz",
             "params": {"arm": "literature_informed"}},
            system.kinds["experimental-propose-structured-ansatz"])
        assert "NO LITERATURE PROPOSAL CONTEXT PROVIDED" in control_prompt
        assert "a1-q6j-construction" not in control_prompt
        assert "a1-q6j-construction" in informed_prompt
        assert "Exact external-database rows" in informed_prompt

        kind = system.kinds["experimental-propose-structured-ansatz"]
        assert kind["tools"] == ()
        assert kind["allowed_backends"] == ("openai-compat", "fake")
        assert kind["budget_s"] == 1800
        assert kind["generation"] == {
            "max_output_tokens": 4096,
            "feedback_round_count": 0,
        }

        class _HTTPResponse:
            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, traceback):
                del exc_type, exc, traceback

            @staticmethod
            def read():
                return json.dumps({
                    "choices": [{"message": {"content": "{}"}}],
                    "usage": {
                        "prompt_tokens": 17,
                        "completion_tokens": 5,
                        "total_tokens": 22,
                    },
                }).encode("utf-8")

        prior_endpoint = os.environ.get("AUTOTQFT_AGENT_ENDPOINT")
        prior_model = os.environ.get("AUTOTQFT_AGENT_MODEL")
        prior_key = os.environ.pop("AUTOTQFT_AGENT_API_KEY", None)
        original_urlopen = urllib.request.urlopen
        captured_request = {}

        def fake_urlopen(request, timeout):
            captured_request["body"] = json.loads(request.data)
            captured_request["timeout"] = timeout
            return _HTTPResponse()

        os.environ["AUTOTQFT_AGENT_ENDPOINT"] = "https://example.invalid/v1"
        os.environ["AUTOTQFT_AGENT_MODEL"] = "bounded-test-model"
        urllib.request.urlopen = fake_urlopen
        try:
            transport = AGENT_SYSTEM._run_openai_compat(
                "system", "task", 1800, tools=(),
                max_output_tokens=4096)
        finally:
            urllib.request.urlopen = original_urlopen
            if prior_endpoint is None:
                os.environ.pop("AUTOTQFT_AGENT_ENDPOINT", None)
            else:
                os.environ["AUTOTQFT_AGENT_ENDPOINT"] = prior_endpoint
            if prior_model is None:
                os.environ.pop("AUTOTQFT_AGENT_MODEL", None)
            else:
                os.environ["AUTOTQFT_AGENT_MODEL"] = prior_model
            if prior_key is not None:
                os.environ["AUTOTQFT_AGENT_API_KEY"] = prior_key
        assert captured_request["body"]["max_tokens"] == 4096
        assert captured_request["body"]["model"] == "bounded-test-model"
        assert captured_request["timeout"] == 1800
        assert transport["usage"]["total_tokens"] == 22

        try:
            AGENT_SYSTEM._generation_record(
                kind["generation"], 1800, (),
                {"prompt_tokens": 17, "completion_tokens": 5,
                 "total_tokens": 21})
        except AGENT_SYSTEM.RunnerError as exc:
            assert "token accounting differs" in str(exc)
        else:
            raise AssertionError("inconsistent provider usage was accepted")

        control = RESPONSE.build(
            experiment_key="heldout-rank4-rank5-v1",
            arm="context_free",
            producer_ruleset="bounded-tool-free-heldout-rank4-rank5@v1",
            proposals=[
                _cyclic(4, "fake-control-rank4"),
                _cyclic(5, "fake-control-rank5"),
            ])
        informed = RESPONSE.build(
            experiment_key="heldout-rank4-rank5-v1",
            arm="literature_informed",
            producer_ruleset="bounded-tool-free-heldout-rank4-rank5@v1",
            proposals=[
                _cyclic(4, "fake-informed-rank4"),
                _cyclic(5, "fake-informed-rank5"),
            ])

        try:
            system.step(backend="claude-cli", task_id="P-CF")
        except ValueError as exc:
            assert "does not permit backend" in str(exc)
        else:
            raise AssertionError("tool-free experiment accepted an unobserved backend")
        assert system._fold_ledger()["P-CF"]["state"] == "queued"

        original_fake = BACKENDS["fake"]

        def usage_fake(system_prompt, task_prompt, budget_s, tools=(), cwd=None,
                       sandbox=None, max_output_tokens=None):
            del system_prompt, task_prompt, cwd
            assert budget_s == 1800
            assert tools == () and sandbox is None
            assert max_output_tokens == 4096
            return {
                "text": Path(os.environ["AUTOTQFT_AGENT_FAKE_OUTPUT"]).read_text(),
                "model": "fake-matched-model",
                "usage": {
                    "prompt_tokens": 700,
                    "completion_tokens": 300,
                    "total_tokens": 1000,
                },
            }

        BACKENDS["fake"] = usage_fake
        try:
            fake_output(temporary, "control.json", json.dumps(control))
            control_run = system.step(backend="fake", task_id="P-CF")
            assert control_run["verdict"] == "ACCEPTED"
            fake_output(temporary, "informed.json", json.dumps(informed))
            informed_run = system.step(backend="fake", task_id="P-LIT")
            assert informed_run["verdict"] == "ACCEPTED"
        finally:
            BACKENDS["fake"] = original_fake

        manifests = [
            json.loads((Path(root) / run["manifest"]).read_text())
            for run in (control_run, informed_run)
        ]
        generation = [manifest["generation"] for manifest in manifests]
        assert generation[0] == generation[1]
        assert generation[0]["reported_usage"] == {
            "input_tokens": 700,
            "output_tokens": 300,
            "total_tokens": 1000,
        }
        assert generation[0]["configured_tools"] == []
        assert generation[0]["actual_hidden_compute_equality_attested"] is False
        assert all(manifest["model"] == "fake-matched-model" for manifest in manifests)
        for run, arm in (
                (control_run, "context_free"),
                (informed_run, "literature_informed")):
            artifact = json.loads((Path(root) / run["artifact"]).read_text())
            RESPONSE.validate(
                artifact, experiment_key="heldout-rank4-rank5-v1",
                arm=arm,
                producer_ruleset="bounded-tool-free-heldout-rank4-rank5@v1")

    print(
        "theory_proposer_experiment_test: PASS arms=2 tools=0 "
        "wall_budget_s=1800 max_output_tokens=4096 hidden_compute=false")


if __name__ == "__main__":
    main()
