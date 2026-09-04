#!/usr/bin/env python3
"""Run the one bounded tool-free V4 proposal request.

This is deliberately not an agent scheduler.  It sends one frozen prompt to
one OpenAI-compatible chat endpoint, validates the returned four matrix codes
with the existing response contract, and writes the accepted response plus a
portable ``agent-run@v1`` manifest.  Construction, verification, identity,
comparison, retry policy, and scientific authority remain elsewhere.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import time
import urllib.request

from autotqft.evidence import files as EVIDENCE_FILES
from . import pointed_bicharacter as CONSTRUCTOR
from . import pointed_bicharacter_response as RESPONSE
import theory_agent_run_manifest as AGENT_RUN


TASK_ID = "T-AI-PROPOSE-V4-S1"
TASK_TITLE = "Real clean-context pointed-V4 S1 calibration proposal"
KIND = "experimental-propose-symmetry-parameter"
PROFILE = "finite-symmetry-pointed-v4-s1"
BACKEND = "openai-compat"
ADJUDICATOR = "autotqft.search.pointed_bicharacter_response.validate"
ARTIFACT_PATH = "proposals/theory/T-AI-PROPOSE-V4-S1__llm_guided.json"
WALL_TIME_BUDGET_SECONDS = 1800
MAX_OUTPUT_TOKENS = 4096
RESPONSE_FILE = "response.json"
RAW_OUTPUT_FILE = "model-output.txt"
MANIFEST_FILE = "agent-run.json"

_HERE = Path(__file__).resolve().parent
_PROTOTYPE = _HERE.parents[1]
_REPOSITORY = _PROTOTYPE.parent
_RESPONSE_SCHEMA = (
    _PROTOTYPE / "schemas" /
    "theory_symmetry_pointed_bicharacter_proposal_response_v1_candidate."
    "schema.json")
_SYSTEM_PROMPT_TEXT = """\
You are an untrusted experimental finite-symmetry parameter proposer. You
receive one exact bounded prompt and emit only the requested JSON document.
For the current S1 calibration, select exactly four matrix codes from the
supplied finite V4 stratum. You have no tools, feedback round, external
database answer key, prior product catalogue, or verifier result.

Do not emit N, F, or R coordinates and do not propose a fusion tensor outside
the supplied stratum. Do not claim category validity, existence, completeness,
equivalence, novelty, admission, release, or a permanent proposer role. The
repository's deterministic constructor and exact verifier decide all
mathematical outcomes after your response freezes. Output exactly the JSON
document requested by the task, with no surrounding prose.
"""


class PointedBicharacterProposerRejected(ValueError):
    """The configured request or returned proposal crossed its boundary."""


def _reject(message):
    raise PointedBicharacterProposerRejected(message)


def _read_regular_text(path, label):
    try:
        raw = Path(path).read_bytes()
    except OSError as exc:
        raise PointedBicharacterProposerRejected(
            label + " is unavailable") from exc
    try:
        return raw.decode("utf-8")
    except UnicodeError as exc:
        raise PointedBicharacterProposerRejected(
            label + " is not UTF-8") from exc


def system_prompt():
    return _SYSTEM_PROMPT_TEXT


def task_prompt(task_id=TASK_ID, title=TASK_TITLE):
    """Return the complete source-blind prompt for the fixed four-slot arm."""
    if (
            type(task_id) is not str or not task_id or
            type(title) is not str or not title):
        _reject("proposal task identity is invalid")
    response_schema = _read_regular_text(
        _RESPONSE_SCHEMA, "symmetry proposal response schema")
    stratum = CONSTRUCTOR.stratum_document()
    return "\n".join([
        "TASK %s: %s" % (task_id, title),
        "",
        "BOUNDED SOURCE-BLIND V4 SYMMETRY-PARAMETER EXPERIMENT",
        "Experiment key: " + RESPONSE.EXPERIMENT_KEY,
        "Arm: " + RESPONSE.ARM,
        "Producer ruleset: " + RESPONSE.PRODUCER_RULESET,
        "",
        "Select exactly four proposal slots from the frozen finite stratum",
        "below. A matrix code lists m00,m01,m10,m11 for a two-by-two",
        "matrix M over F2. The deterministic downstream constructor uses",
        "R(a,b)=(-1)^(a^T M b) and the trivial associator. Repeated codes",
        "are permitted but remain repeated proposal slots in the measured",
        "denominator. Choose parameters that you hypothesize will maximize",
        "distinct complete braided-category identities per four slots.",
        "",
        "Do not emit N, F, or R coordinates. Do not claim category validity,",
        "equivalence, novelty, family coverage, or completeness. Exact",
        "external-database rows, prior product entries, and post-freeze",
        "comparison answers are unavailable. You have no tools or feedback.",
        "",
        "Frozen constructor stratum:",
        json.dumps(stratum, indent=1, sort_keys=True),
        "",
        "Response schema:",
        response_schema,
        "",
        "Output exactly one JSON document and no surrounding prose.",
    ])


def _normalized_usage(usage):
    if usage is None:
        return None
    if not isinstance(usage, dict):
        _reject("provider token usage is not an object")
    aliases = {
        "input_tokens": ("input_tokens", "prompt_tokens"),
        "output_tokens": ("output_tokens", "completion_tokens"),
        "total_tokens": ("total_tokens",),
    }
    normalized = {}
    for target, names in aliases.items():
        values = [usage[name] for name in names if name in usage]
        if len(values) != 1 or type(values[0]) is not int or values[0] < 0:
            _reject("provider token usage is incomplete")
        normalized[target] = values[0]
    if normalized["total_tokens"] != (
            normalized["input_tokens"] + normalized["output_tokens"]):
        _reject("provider token accounting differs")
    return normalized


def _generation(usage):
    normalized = _normalized_usage(usage)
    return {
        "protocol": AGENT_RUN.GENERATION_PROTOCOL,
        "configured_wall_time_budget_seconds": WALL_TIME_BUDGET_SECONDS,
        "configured_max_output_tokens": MAX_OUTPUT_TOKENS,
        "configured_tools": [],
        "configured_tool_count": 0,
        "feedback_round_count": 0,
        "reported_usage": normalized,
        "reported_usage_complete": normalized is not None,
        "actual_hidden_compute_equality_attested": False,
        "scientific_authority": False,
        "execution_authority": False,
        "permanent_proposer_role_authority": False,
    }


def _request(endpoint, model, api_key, system, task, opener):
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": task},
        ],
        "max_tokens": MAX_OUTPUT_TOKENS,
    }).encode("utf-8")
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/chat/completions", data=body,
        headers={"Content-Type": "application/json"})
    if api_key:
        request.add_header("Authorization", "Bearer " + api_key)
    try:
        with opener(request, timeout=WALL_TIME_BUDGET_SECONDS) as response:
            envelope = json.load(response)
    except Exception as exc:  # the provider failure remains operational only
        raise PointedBicharacterProposerRejected(
            "OpenAI-compatible request failed: " +
            type(exc).__name__) from exc
    try:
        text = envelope["choices"][0]["message"]["content"]
        usage = envelope.get("usage")
    except (AttributeError, IndexError, KeyError, TypeError) as exc:
        raise PointedBicharacterProposerRejected(
            "OpenAI-compatible response shape changed") from exc
    if type(text) is not str or not text:
        _reject("OpenAI-compatible response text is absent")
    return text, usage


def _accepted_response(text):
    try:
        document = json.loads(text)
        validated = RESPONSE.validate(document)
    except (TypeError, ValueError) as exc:
        raise PointedBicharacterProposerRejected(
            "model output is not exactly one valid response document") from exc
    return validated, AGENT_RUN.artifact_bytes(validated)


def _output_target(path):
    selected = Path(path).absolute()
    parent = selected.parent
    try:
        inside = os.path.commonpath([
            os.path.realpath(_REPOSITORY), os.path.realpath(selected),
        ]) == os.path.realpath(_REPOSITORY)
    except (OSError, TypeError, ValueError) as exc:
        raise PointedBicharacterProposerRejected(
            "proposal output path is invalid") from exc
    if (
            inside or os.path.lexists(selected) or parent.is_symlink() or
            not parent.is_dir()):
        _reject("proposal output must be one fresh path outside the repository")
    return selected


def _write_new(path, raw):
    try:
        EVIDENCE_FILES.write_bytes_new(path, raw)
    except (OSError, TypeError) as exc:
        raise PointedBicharacterProposerRejected(
            "proposal output could not be written exclusively") from exc


def run(
        output_directory, *, endpoint=None, model=None, api_key=None,
        _opener=urllib.request.urlopen, _clock=time.time):
    """Execute one configured request and publish its manifest last."""
    target = _output_target(output_directory)
    endpoint = endpoint or os.environ.get("AUTOTQFT_AGENT_ENDPOINT")
    model = model or os.environ.get("AUTOTQFT_AGENT_MODEL")
    if api_key is None:
        api_key = os.getenv("AUTOTQFT_AGENT_API_KEY")
    if (
            type(endpoint) is not str or not endpoint.strip() or
            type(model) is not str or not model.strip() or
            api_key is not None and type(api_key) is not str):
        _reject("OpenAI-compatible endpoint configuration is invalid")
    endpoint = endpoint.strip()
    model = model.strip()
    system = system_prompt()
    task = task_prompt()
    started_float = _clock()
    if type(started_float) not in {int, float} or started_float < 0:
        _reject("proposal start time is invalid")
    text, usage = _request(
        endpoint, model, api_key, system, task, _opener)
    document, artifact_raw = _accepted_response(text)
    raw_output = text.encode("utf-8")
    finished = _clock()
    if type(finished) not in {int, float} or finished < started_float:
        _reject("proposal elapsed time is invalid")
    started = int(started_float)
    seconds = round(finished - started_float, 2)
    manifest = {
        "schema": AGENT_RUN.SCHEMA,
        "run": "%s-%d-%s" % (
            TASK_ID, started, AGENT_RUN.sha256(artifact_raw)[:12]),
        "task": TASK_ID,
        "kind": KIND,
        "profile": PROFILE,
        "backend": BACKEND,
        "model": model,
        "started": started,
        "seconds": seconds,
        "verdict": "ACCEPTED",
        "adjudicator": ADJUDICATOR,
        "artifact": ARTIFACT_PATH,
        "prompt_sha256": AGENT_RUN.sha256(
            (system + "\n" + task).encode("utf-8")),
        "output_sha256": AGENT_RUN.sha256(raw_output),
        "artifact_sha256": AGENT_RUN.sha256(artifact_raw),
        "generation": _generation(usage),
    }
    manifest_raw = AGENT_RUN.artifact_bytes(manifest)
    AGENT_RUN.validate(
        manifest_raw, artifact_raw, kind=KIND, profile=PROFILE,
        backend=BACKEND, adjudicator=ADJUDICATOR,
        artifact_prefix="proposals/theory/",
        wall_time_budget_seconds=WALL_TIME_BUDGET_SECONDS,
        max_output_tokens=MAX_OUTPUT_TOKENS)
    try:
        target.mkdir()
    except OSError as exc:
        raise PointedBicharacterProposerRejected(
            "proposal output directory could not be created") from exc
    _write_new(target / RESPONSE_FILE, artifact_raw)
    _write_new(target / RAW_OUTPUT_FILE, raw_output)
    _write_new(target / MANIFEST_FILE, manifest_raw)
    try:
        EVIDENCE_FILES.fsync_directory(target)
        EVIDENCE_FILES.fsync_directory(target.parent)
    except OSError as exc:
        raise PointedBicharacterProposerRejected(
            "proposal output directory could not be flushed") from exc
    return {
        "response": document,
        "manifest": manifest,
        "response_path": target / RESPONSE_FILE,
        "raw_output_path": target / RAW_OUTPUT_FILE,
        "manifest_path": target / MANIFEST_FILE,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run one bounded tool-free V4 proposal request")
    parser.add_argument("--output", required=True)
    parser.add_argument("--endpoint")
    parser.add_argument("--model")
    arguments = parser.parse_args(argv)
    result = run(
        arguments.output, endpoint=arguments.endpoint, model=arguments.model)
    print(
        "pointed_bicharacter_proposer: ACCEPTED response_sha256=%s "
        "manifest=%s" % (
            result["manifest"]["artifact_sha256"],
            result["manifest"]["run"]),
        flush=True)


if __name__ == "__main__":
    main()
