#!/usr/bin/env python3
"""Focused controls for the one-request V4 proposer boundary."""

from __future__ import annotations

import io
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile

import jsonschema

from autotqft.evidence import reference as REFERENCE
from . import pointed_bicharacter_calibration as CALIBRATION
from . import pointed_bicharacter_proposer as PROPOSER
from . import pointed_bicharacter_response as RESPONSE
from . import pointed_quadratic_s2 as S2
import theory_agent_run_manifest as AGENT_RUN


class _HTTPResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *_arguments):
        self.close()
        return False


class _Opener:
    def __init__(self, envelope):
        self.envelope = envelope
        self.requests = []

    def __call__(self, request, timeout):
        self.requests.append((request, timeout))
        return _HTTPResponse(json.dumps(self.envelope).encode("utf-8"))


class _CodexRunner:
    def __init__(self, document, *, exhausted=(), tool_event=False,
                 failure=None, exhausted_after_item=(), skill_warning=None):
        self.document = document
        self.exhausted = frozenset(exhausted)
        self.tool_event = tool_event
        self.failure = failure
        self.exhausted_after_item = frozenset(exhausted_after_item)
        self.calls = []
        self.output_schemas = []
        self.skill_warning = skill_warning

    def __call__(self, arguments, **options):
        self.calls.append((list(arguments), dict(options)))
        command = arguments[0]
        if arguments[1:] == ["--version"]:
            return subprocess.CompletedProcess(
                arguments, 0, b"codex-cli 0.153.2\n", b"")
        if command in self.exhausted:
            return subprocess.CompletedProcess(
                arguments, 1, b"", b"usage limit reached")
        if command in self.exhausted_after_item:
            return subprocess.CompletedProcess(
                arguments, 1,
                b'{"type":"item.completed","item":{"type":"reasoning"}}\n',
                b"usage limit reached")
        if self.failure is not None:
            return subprocess.CompletedProcess(
                arguments, self.failure, b"", b"operational failure")
        schema_path = Path(arguments[arguments.index("--output-schema") + 1])
        self.output_schemas.append(json.loads(schema_path.read_text()))
        output = Path(arguments[arguments.index("--output-last-message") + 1])
        text = json.dumps(self.document, sort_keys=True)
        output.write_text(text, encoding="utf-8")
        item_type = "command_execution" if self.tool_event else "reasoning"
        events = [
            {"type": "thread.started", "thread_id": "test-only"},
            {"type": "turn.started"},
            {"type": "item.completed", "item": {
                "id": "item-1", "type": item_type, "text": "test"}},
            {"type": "item.completed", "item": {
                "id": "item-2", "type": "agent_message", "text": text}},
            {"type": "turn.completed", "usage": {}},
        ]
        if self.skill_warning is not None:
            events.insert(2, {"type": "item.completed", "item": {
                "id": "warning-1", "type": "error", "message": self.skill_warning}})
        stdout = b"\n".join(
            json.dumps(event).encode("utf-8") for event in events) + b"\n"
        self.events = stdout
        return subprocess.CompletedProcess(arguments, 0, stdout, b"")


def _clock(*values):
    iterator = iter(values)
    return lambda: next(iterator)


def _envelope(document, usage=None):
    result = {
        "choices": [{
            "message": {"content": json.dumps(document, sort_keys=True)},
        }],
    }
    if usage is not None:
        result["usage"] = usage
    return result


def _rejects(operation, label):
    try:
        operation()
    except (OSError, TypeError, ValueError, jsonschema.ValidationError):
        return
    raise AssertionError("invalid one-request proposal accepted: " + label)


def main():
    response = RESPONSE.build(["0010", "0011", "0010", "1101"])
    usage = {"prompt_tokens": 700, "completion_tokens": 90,
             "total_tokens": 790}
    opener = _Opener(_envelope(response, usage))
    with tempfile.TemporaryDirectory(
            prefix="autotqft-v4-proposer-test-") as temporary:
        output = Path(temporary) / "accepted"
        result = PROPOSER.run(
            output, endpoint=" https://model.invalid/v1 ",
            model=" fixed-model ",
            api_key="TEST_ONLY",
            _opener=opener,
            _clock=_clock(1000.25, 1001.5))
        assert result["response"] == response
        assert output.is_dir()
        assert set(path.name for path in output.iterdir()) == {
            PROPOSER.RESPONSE_FILE,
            PROPOSER.RAW_OUTPUT_FILE,
            PROPOSER.MANIFEST_FILE,
        }
        artifact_raw = result["response_path"].read_bytes()
        raw_output = result["raw_output_path"].read_bytes()
        manifest_raw = result["manifest_path"].read_bytes()
        assert artifact_raw == AGENT_RUN.artifact_bytes(response)
        assert json.loads(raw_output) == response
        manifest = AGENT_RUN.validate(
            manifest_raw, artifact_raw,
            kind=PROPOSER.KIND, profile=PROPOSER.PROFILE,
            backend=PROPOSER.BACKEND,
            adjudicator=PROPOSER.ADJUDICATOR,
            artifact_prefix="proposals/theory/",
            wall_time_budget_seconds=PROPOSER.WALL_TIME_BUDGET_SECONDS,
            max_output_tokens=PROPOSER.MAX_OUTPUT_TOKENS)
        assert manifest == result["manifest"]
        assert CALIBRATION._response_from_raw(artifact_raw) == response
        assert CALIBRATION._manifest_from_raw(
            manifest_raw, artifact_raw) == manifest
        assert manifest["seconds"] == 1.25
        assert manifest["generation"]["reported_usage"] == {
            "input_tokens": 700,
            "output_tokens": 90,
            "total_tokens": 790,
        }
        assert manifest["output_sha256"] == AGENT_RUN.sha256(raw_output)
        assert len(opener.requests) == 1
        request, timeout = opener.requests[0]
        assert request.full_url == (
            "https://model.invalid/v1/chat/completions")
        assert timeout == PROPOSER.WALL_TIME_BUDGET_SECONDS
        request_body = json.loads(request.data)
        assert request_body["model"] == "fixed-model"
        assert request_body["max_tokens"] == PROPOSER.MAX_OUTPUT_TOKENS
        assert [row["role"] for row in request_body["messages"]] == [
            "system", "user"]
        system = request_body["messages"][0]["content"]
        task = request_body["messages"][1]["content"]
        assert system == PROPOSER.system_prompt()
        assert task == PROPOSER.task_prompt()
        assert "exactly four matrix codes" in system.lower()
        assert "finite v4 stratum" in system.lower()
        assert "rank-four/rank-five structured fusion" not in system.lower()
        assert "Select exactly four proposal slots" in task
        assert "Do not emit N, F, or R coordinates" in task
        assert request.get_header("Authorization") == (
            "Bearer TEST_ONLY")
        assert b"TEST_ONLY" not in artifact_raw + raw_output + manifest_raw

        local_output = Path(temporary) / "local-accepted"
        local_runner = _CodexRunner(response, exhausted=("codex-primary",))
        local_result = PROPOSER.run_local_codex(
            local_output, model=" local-model ",
            codex_commands=("codex-primary", "codex-secondary"),
            environment={
                "PATH": os.environ.get("PATH", ""),
                "HOME": "/test-only-home",
                "AUTOTQFT_AGENT_API_KEY": "TEST_ONLY",
            },
            _runner=local_runner, _clock=_clock(2000.0, 2002.5))
        local_artifact_raw = local_result["response_path"].read_bytes()
        local_manifest_raw = local_result["manifest_path"].read_bytes()
        local_manifest = local_result["manifest"]
        assert local_manifest["backend"] == (
            "codex-cli-local/codex-secondary@0.153.2")
        assert local_manifest["model"] == "local-model"
        assert local_manifest["generation"]["configured_tools"] == list(
            PROPOSER._LOCAL_CODEX_TOOLS)
        assert local_manifest["generation"]["configured_max_output_tokens"] is None
        assert local_manifest["generation"]["reported_usage"] is None
        assert CALIBRATION._manifest_from_raw(
            local_manifest_raw, local_artifact_raw) == local_manifest
        execution_calls = [
            call for call in local_runner.calls if "exec" in call[0]]
        assert [call[0][0] for call in execution_calls] == [
            "codex-primary", "codex-secondary"]
        selected_arguments, selected_options = execution_calls[-1]
        for required in (
                "--strict-config", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                "--skip-git-repo-check", "--output-schema", "--json"):
            assert required in selected_arguments
        assert selected_arguments[selected_arguments.index("--sandbox") + 1] == (
            "read-only")
        assert selected_arguments[selected_arguments.index("--model") + 1] == (
            "local-model")
        context_settings = [
            selected_arguments[i + 1] for i, value in
            enumerate(selected_arguments[:-1]) if value == "-c"]
        assert context_settings == [
            "project_doc_max_bytes=0", "memories.use_memories=false",
            "memories.generate_memories=false", "skills.max_context_tokens=1",
            "features.plugins=false", "features.hooks=false",
            "agents.enabled=false", 'web_search="disabled"',
        ]
        assert "AUTOTQFT_AGENT_API_KEY" not in selected_options["env"]
        local_schema = local_runner.output_schemas[-1]
        assert "$schema" not in local_schema and "$id" not in local_schema
        encoded_local_schema = json.dumps(local_schema)
        assert '"const"' not in encoded_local_schema
        assert local_schema["properties"]["proposal_count"] == {
            "type": "integer", "enum": [4]}
        assert local_schema["properties"]["authority_boundaries"][
            "properties"]["scientific_authority"] == {
                "type": "boolean", "enum": [False]}
        jsonschema.validate(response, local_schema)
        invalid_local_response = dict(response)
        invalid_local_response["proposal_count"] = 3
        _rejects(
            lambda: jsonschema.validate(invalid_local_response, local_schema),
            "Codex transport schema widened a canonical const")

        tool_output = Path(temporary) / "local-tool-rejected"
        _rejects(
            lambda: PROPOSER.run_local_codex(
                tool_output, model="local-model",
                codex_commands=("codex-primary",), environment={},
                _runner=_CodexRunner(response, tool_event=True),
                _clock=_clock(3000.0)),
            "local Codex tool call")
        assert not tool_output.exists()

        warning = (
            "Exceeded skills context budget. All skill descriptions were removed and "
            "7 additional skills were not included in the model-visible skills list.")
        warning_runner = _CodexRunner(response, skill_warning=warning)
        warning_result = PROPOSER.run_local_codex(
            Path(temporary) / "local-omitted-skills", model="local-model",
            codex_commands=("codex-primary", "codex-secondary"), environment={},
            _runner=warning_runner, _clock=_clock(3500.0, 3501.0))
        assert warning_result["response_path"].read_bytes() == local_artifact_raw
        assert len([call for call in warning_runner.calls if "exec" in call[0]]) == 1
        final_text = json.dumps(response, sort_keys=True)
        PROPOSER.validate_local_codex_events(warning_runner.events, final_text)
        original_events = [json.loads(line) for line in warning_runner.events.splitlines()]
        changed_streams = []
        for message in ("unrelated runtime error", warning + " Additional context retained.",
                        warning.replace("All skill descriptions were removed", "Some skills were retained"), None):
            changed = copy.deepcopy(original_events)
            changed[2]["item"]["message"] = message
            changed_streams.append(changed)
        for kind in ("command_execution", "mcp_tool_call", "web_search", "file_change", "todo_list"):
            changed = copy.deepcopy(original_events)
            changed[2]["item"]["type"] = kind
            changed_streams.append(changed)
        changed = copy.deepcopy(original_events); changed.insert(3, copy.deepcopy(changed[2]))
        changed_streams.append(changed)
        changed = copy.deepcopy(original_events); changed[2]["type"] = "item.started"
        changed_streams.append(changed)
        changed = copy.deepcopy(original_events); changed[2]["item"]["command"] = "test-only"
        changed_streams.append(changed)
        changed = copy.deepcopy(original_events); changed.insert(-1, changed.pop(2))
        changed_streams.append(changed)
        changed = copy.deepcopy(original_events); changed.insert(1, changed.pop(2))
        changed_streams.append(changed)
        changed_streams.append(original_events[:-1])
        for changed in changed_streams:
            raw = b"\n".join(json.dumps(event).encode() for event in changed)
            _rejects(lambda: PROPOSER.validate_local_codex_events(raw, final_text),
                     "warning allowance widened zero-tool or complete-turn contract")
        _rejects(lambda: PROPOSER.validate_local_codex_events(warning_runner.events, "changed"),
                 "captured final response changed")

        failure_output = Path(temporary) / "local-failure"
        failed_runner = _CodexRunner(response, failure=9)
        _rejects(
            lambda: PROPOSER.run_local_codex(
                failure_output, model="local-model",
                codex_commands=("codex-primary", "codex-secondary"),
                environment={},
                _runner=failed_runner, _clock=_clock(4000.0)),
            "non-credit failure does not fail over")
        assert len([call for call in failed_runner.calls if "exec" in call[0]]) == 1
        assert not failure_output.exists()

        partial_output = Path(temporary) / "local-partial"
        partial_runner = _CodexRunner(
            response, exhausted_after_item=("codex-primary",))
        _rejects(
            lambda: PROPOSER.run_local_codex(
                partial_output, model="local-model",
                codex_commands=("codex-primary", "codex-secondary"),
                environment={},
                _runner=partial_runner, _clock=_clock(5000.0)),
            "quota failure after generation does not fail over")
        assert len([
            call for call in partial_runner.calls if "exec" in call[0]]) == 1
        assert not partial_output.exists()

        s2_response = S2.build_response([
            "p00-q1", "p24-q1", "p32-q1", "p00-q1"])
        s2_output = Path(temporary) / "s2-local-accepted"
        s2_runner = _CodexRunner(s2_response)
        s2_result = S2.run_local_codex(
            s2_output, model="local-model",
            codex_commands=("codex-primary",), environment={},
            _runner=s2_runner, _clock=_clock(6000.0, 6003.0))
        assert s2_result["response"] == s2_response
        s2_manifest = s2_result["manifest"]
        assert s2_manifest["task"] == S2.TASK_ID
        assert s2_manifest["profile"] == S2.PROFILE
        assert s2_manifest["adjudicator"] == S2.ADJUDICATOR
        assert s2_manifest["artifact"] == S2.ARTIFACT_PATH
        AGENT_RUN.validate(
            s2_result["manifest_path"].read_bytes(),
            s2_result["response_path"].read_bytes(),
            kind=PROPOSER.KIND, profile=S2.PROFILE,
            backend=s2_manifest["backend"], adjudicator=S2.ADJUDICATOR,
            artifact_prefix="proposals/theory/",
            wall_time_budget_seconds=PROPOSER.WALL_TIME_BUDGET_SECONDS,
            max_output_tokens=None,
            configured_tools=PROPOSER._LOCAL_CODEX_TOOLS)
        s2_schema = s2_runner.output_schemas[-1]
        jsonschema.validate(s2_response, s2_schema)
        allowed = S2.build_plan()["body"]["proposal_methods"][
            "llm_guided"]["allowed_parameter_codes"]
        assert s2_schema["properties"]["parameter_codes"]["items"][
            "enum"] == allowed
        s2_prompt = S2.proposal_prompt()
        assert S2.build_plan()["plan_id"] in s2_prompt
        assert "p00-q1" in s2_prompt
        assert '"member_codes"' not in s2_prompt
        assert '"parameter_code"' in s2_prompt
        for withheld in ("p11-q1", "p17-q0", "p31-q0", "p37-q1"):
            assert withheld not in s2_prompt
        _rejects(
            lambda: S2.build_response([
                "p11-q1", "p24-q1", "p32-q1", "p00-q1"]),
            "S2 response containing a reserved control-orbit member")

        stored = {}
        original_run_real = S2.BRIDGE.run_real
        original_reopen = S2.BRIDGE.reopen
        original_inspect = S2.BRIDGE.inspect_retained_result

        def fake_run_real(
                source_candidate_file, *, source_root, output_directory,
                repo, environment):
            del repo, environment
            member = Path(output_directory).absolute()
            member.mkdir()
            candidate_raw = Path(
                source_root, source_candidate_file).read_bytes()
            parameter_raw = Path(source_root, "parameter.json").read_bytes()
            candidate = json.loads(candidate_raw.decode("utf-8"))
            parameter = json.loads(parameter_raw.decode("utf-8"))
            code = parameter["body"]["parameter_code"]
            result_raw = AGENT_RUN.artifact_bytes({
                "candidate": candidate["candidate_record_id"], "code": code})
            result_id = "fake-result-sha256-" + AGENT_RUN.sha256(result_raw)
            result_reference = REFERENCE.build(
                result_id, S2.BRIDGE.SCHEMA, result_raw)
            summary = {
                "source_candidate_record_id": candidate["candidate_record_id"],
                "proposal_method_origin": candidate["body"]["origin"],
                "disposition": "TERMINAL_COMPLETE_VERIFIED_IDENTITY",
                "complete_exact_nfr_materialized": True,
                "public_durable_reopen_passed": True,
                "braided_category_identity_id": "fake-sp2-" + code,
            }
            retained = {
                "source_parameter_raw": parameter_raw,
                "source_candidate_raw": candidate_raw,
                "result_reference": result_reference,
            }
            stored[os.fspath(member)] = (summary, retained)
            return summary

        def fake_reopen(output_directory, *, repo):
            del repo
            return stored[os.fspath(Path(output_directory).absolute())][0]

        def fake_inspect(output_directory, reopened):
            summary, retained = stored[
                os.fspath(Path(output_directory).absolute())]
            assert reopened == summary
            return retained

        try:
            S2.BRIDGE.run_real = fake_run_real
            S2.BRIDGE.reopen = fake_reopen
            S2.BRIDGE.inspect_retained_result = fake_inspect
            s2_trial_output = Path(temporary) / "s2-terminal-trial"
            s2_trial = S2.run_trial(
                s2_output, output_directory=s2_trial_output,
                environment=dict(os.environ))
            assert S2.reopen_trial(s2_trial_output) == s2_trial

            def fail_third_slot(*arguments, **options):
                if options["output_directory"].endswith("deterministic-03"):
                    raise ValueError("test-only interrupted slot")
                return fake_run_real(*arguments, **options)

            S2.BRIDGE.run_real = fail_third_slot
            interrupted_output = Path(temporary) / "s2-interrupted-trial"
            _rejects(
                lambda: S2.run_trial(
                    s2_output, output_directory=interrupted_output,
                    environment=dict(os.environ)),
                "interrupted S2 trial acquired a terminal root")
            assert not (interrupted_output / S2.TRIAL_FILE).exists()
            assert not (interrupted_output / S2._PENDING_TRIAL_FILE).exists()
        finally:
            S2.BRIDGE.run_real = original_run_real
            S2.BRIDGE.reopen = original_reopen
            S2.BRIDGE.inspect_retained_result = original_inspect
        assert s2_trial["body"]["comparison"] == {
            "terminal_slots_per_arm": {
                "deterministic_control": 4, "llm_guided": 4},
            "repeated_parameter_slots_per_arm": {
                "deterministic_control": 0, "llm_guided": 1},
            "distinct_identity_count_per_arm": {
                "deterministic_control": 4, "llm_guided": 3},
            "shared_identity_count": 1,
            "deterministic_only_identity_count": 3,
            "llm_only_identity_count": 2,
            "method_advantage_claimed": False,
            "external_novelty_computed": False,
            "permanent_method_share_selected": False,
        }
        changed_trial = json.loads(json.dumps(s2_trial))
        changed_trial["body"]["slots"][0][
            "braided_category_identity_id"] = "forged"
        _rejects(
            lambda: S2.validate_trial(changed_trial),
            "S2 terminal identity mutation")

        _rejects(
            lambda: PROPOSER.run(
                output, endpoint="https://model.invalid/v1",
                model="fixed-model", _opener=opener),
            "existing output root")

        malformed_output = Path(temporary) / "malformed"
        malformed = _Opener({"choices": [{
            "message": {"content": "not one JSON document"},
        }]})
        _rejects(
            lambda: PROPOSER.run(
                malformed_output, endpoint="https://model.invalid/v1",
                model="fixed-model", _opener=malformed,
                _clock=_clock(2.0)),
            "malformed model output")
        assert not malformed_output.exists()

        bad_usage_output = Path(temporary) / "bad-usage"
        bad_usage = _Opener(_envelope(
            response, {"prompt_tokens": 1, "completion_tokens": 1,
                       "total_tokens": 3}))
        _rejects(
            lambda: PROPOSER.run(
                bad_usage_output, endpoint="https://model.invalid/v1",
                model="fixed-model", _opener=bad_usage,
                _clock=_clock(3.0, 4.0)),
            "inconsistent provider usage")
        assert not bad_usage_output.exists()

    _rejects(
        lambda: PROPOSER.run(
            _REPOSITORY_CHILD, endpoint="https://model.invalid/v1",
            model="fixed-model", _opener=opener),
        "repository-local output")
    print(
        "pointed_bicharacter_proposer_test: release API and development-local "
        "Codex contracts, quota-only ordered failover, zero-tool event audit, "
        "strict S1/S2 response validation, portable manifest, auth-environment "
        "isolation, held-out S2 firewall, terminal eight-slot root/reopen, and "
        "malformed/failure/path rejection passed")


_REPOSITORY_CHILD = PROPOSER._REPOSITORY / ".proposer-test-output"


if __name__ == "__main__":
    main()
