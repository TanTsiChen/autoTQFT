#!/usr/bin/env python3
"""Focused controls for the one-request V4 proposer boundary."""

from __future__ import annotations

import io
import json
from pathlib import Path
import tempfile

from . import pointed_bicharacter_calibration as CALIBRATION
from . import pointed_bicharacter_proposer as PROPOSER
from . import pointed_bicharacter_response as RESPONSE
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
    except (OSError, TypeError, ValueError):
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
        "pointed_bicharacter_proposer_test: matched V4 system/task prompts, "
        "one tool-free request, strict response validation, provider usage, "
        "portable manifest, raw-output hash, fresh external publication, "
        "and malformed/existing/repository-local rejection passed")


_REPOSITORY_CHILD = PROPOSER._REPOSITORY / ".proposer-test-output"


if __name__ == "__main__":
    main()
