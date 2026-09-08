#!/usr/bin/env python3
"""Run one bounded V4 proposal request under one explicit contract.

Development uses a source-blind local Codex CLI invocation whose event stream
must contain zero tool calls.  Release uses one tool-free OpenAI-compatible
request.  Both validate the same four matrix codes and write the same portable
``agent-run@v1`` envelope.  Construction, verification, identity, comparison,
and scientific authority remain elsewhere.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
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
RELEASE_BACKEND = "openai-compat"
DEVELOPMENT_BACKEND_PREFIX = "codex-cli-local/"
BACKEND = RELEASE_BACKEND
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
_LOCAL_CODEX_CONFIG = _REPOSITORY / ".autotqft" / "local-codex-commands"
_RESPONSE_SCHEMA = (
    _PROTOTYPE / "schemas" /
    "theory_symmetry_pointed_bicharacter_proposal_response_v1_candidate."
    "schema.json")
_SYSTEM_PROMPT_TEXT = """\
You are an untrusted experimental finite-symmetry parameter proposer. You
receive one exact bounded prompt and emit only the requested JSON document.
For the current S1 calibration, select exactly four matrix codes from the
supplied finite V4 stratum. You may not use tools and receive no feedback
round, external database answer key, prior product catalogue, or verifier
result.

Do not emit N, F, or R coordinates and do not propose a fusion tensor outside
the supplied stratum. Do not claim category validity, existence, completeness,
equivalence, novelty, admission, release, or a permanent proposer role. The
repository's deterministic constructor and exact verifier decide all
mathematical outcomes after your response freezes. Output exactly the JSON
document requested by the task, with no surrounding prose.
"""
_LOCAL_CODEX_TOOLS = (
    "codex-cli-runtime-tools-not-enumerated-zero-use-required",
)
# These are invocation-only limits, not edits to the user's Codex home. An
# empty working directory alone does not suppress global instructions/memory.
# The minimum positive skill-catalog budget omits local skill descriptions;
# ordinary Codex runtime instructions remain, unlike a bare API request.
_LOCAL_CODEX_CONTEXT_CONFIG = (
    "project_doc_max_bytes=0",
    "memories.use_memories=false",
    "memories.generate_memories=false",
    "skills.max_context_tokens=1",
    "features.plugins=false",
    "features.hooks=false",
    "agents.enabled=false",
    'web_search="disabled"',
)
_LOCAL_CODEX_ENVIRONMENT_KEYS = frozenset({
    "CODEX_HOME", "HOME", "LANG", "LC_ALL", "LC_CTYPE", "NO_PROXY",
    "PATH", "SHELL", "SSL_CERT_DIR", "SSL_CERT_FILE", "TERM", "TMPDIR",
    "http_proxy", "https_proxy", "no_proxy", "HTTP_PROXY", "HTTPS_PROXY",
})
_CODEX_VERSION = re.compile(r"^codex-cli ([0-9]+(?:\.[0-9]+)+(?:[-+][0-9A-Za-z.-]+)?)$")
_CODEX_COMMAND = re.compile(r"^[0-9A-Za-z._-]+$")
_LOCAL_BACKEND = re.compile(
    r"^codex-cli-local/[0-9A-Za-z._-]+@"
    r"[0-9]+(?:\.[0-9]+)+(?:[-+][0-9A-Za-z.-]+)?$")
_CREDIT_FAILURE_MARKERS = (
    b"credit balance", b"credits exhausted", b"insufficient_quota",
    b"quota exceeded", b"usage limit",
)
_FAILURE_CLASSES = (
    ("authentication", (b"unauthorized", b"authentication", b"log in")),
    ("schema", (b"schema", b"structured output")),
    ("model", (b"model", b"unsupported")),
    ("configuration", (
        b"unexpected argument", b"invalid value", b"unrecognized")),
    ("network", (b"connection", b"network", b"timed out", b"websocket")),
)
_CODEX_EVENT_TYPES = frozenset({
    "thread.started", "turn.started", "item.started", "item.completed",
    "turn.completed",
})
_CODEX_ITEM_TYPES = frozenset({"reasoning", "agent_message"})
_OMITTED_SKILLS_WARNING = re.compile(
    r"Exceeded skills context budget\. All skill descriptions were removed and "
    r"[0-9]+ additional skills were not included in the model-visible skills list\.")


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
        "comparison answers are unavailable. Tool use and feedback are",
        "forbidden.",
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


def _generation(usage, max_output_tokens, configured_tools=()):
    normalized = _normalized_usage(usage)
    tools = list(configured_tools)
    return {
        "protocol": AGENT_RUN.GENERATION_PROTOCOL,
        "configured_wall_time_budget_seconds": WALL_TIME_BUDGET_SECONDS,
        "configured_max_output_tokens": max_output_tokens,
        "configured_tools": tools,
        "configured_tool_count": len(tools),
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


def _local_prompt():
    return "\n".join([
        "LOCAL DEVELOPMENT S1 SYSTEM INSTRUCTIONS",
        system_prompt(),
        "LOCAL DEVELOPMENT S1 TASK",
        task_prompt(),
    ])


def _codex_output_schema(schema_path=_RESPONSE_SCHEMA):
    """Return the canonical response schema in the supported strict subset."""
    try:
        canonical = json.loads(_read_regular_text(
            schema_path, "symmetry proposal response schema"))
    except ValueError as exc:
        raise PointedBicharacterProposerRejected(
            "symmetry proposal response schema is invalid") from exc

    def compatible(value):
        if type(value) is list:
            return [compatible(item) for item in value]
        if type(value) is not dict:
            return value
        result = {
            key: compatible(item) for key, item in value.items()
            if key not in {"$schema", "$id", "const"}
        }
        if "const" in value:
            fixed = value["const"]
            fixed_type = (
                "boolean" if type(fixed) is bool else
                "integer" if type(fixed) is int else
                "number" if type(fixed) is float else
                "string" if type(fixed) is str else
                "null" if fixed is None else None)
            if fixed_type is None:
                _reject("response schema const type is unsupported")
            result["type"] = fixed_type
            result["enum"] = [fixed]
        return result

    return compatible(canonical)


def _local_environment(environment):
    source = os.environ if environment is None else environment
    if type(source) is not dict and source is not os.environ:
        _reject("local Codex environment is invalid")
    return {
        key: source[key] for key in _LOCAL_CODEX_ENVIRONMENT_KEYS
        if key in source and type(source[key]) is str
    }


def _codex_commands(commands, environment):
    source = os.environ if environment is None else environment
    if type(source) is not dict and source is not os.environ:
        _reject("local Codex environment is invalid")
    selected = commands
    if selected is None:
        configured = source.get("AUTOTQFT_LOCAL_CODEX_COMMANDS")
        if type(configured) is str and configured.strip():
            selected = configured.split(os.pathsep)
        elif _LOCAL_CODEX_CONFIG.is_file():
            try:
                selected = _LOCAL_CODEX_CONFIG.read_text(
                    encoding="utf-8").splitlines()
            except (OSError, UnicodeError) as exc:
                raise PointedBicharacterProposerRejected(
                    "local Codex command configuration is unavailable") from exc
        else:
            selected = ("codex",)
    if type(selected) not in {tuple, list}:
        _reject("local Codex command candidates are invalid")
    if any(type(name) is not str for name in selected):
        _reject("local Codex command candidates are invalid")
    normalized = tuple(name.strip() for name in selected if name.strip())
    if (
            not normalized or len(normalized) != len(set(normalized)) or
            any(_CODEX_COMMAND.fullmatch(name) is None for name in normalized)):
        _reject("local Codex command candidates are invalid")
    return normalized


def _codex_version(codex, runner, environment):
    try:
        result = runner(
            [codex, "--version"], input=None, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, timeout=30, check=False,
            env=environment)
    except FileNotFoundError:
        return None
    except (OSError, subprocess.SubprocessError) as exc:
        raise PointedBicharacterProposerRejected(
            "local Codex version probe failed") from exc
    try:
        version = result.stdout.decode("utf-8").strip()
    except (AttributeError, UnicodeError) as exc:
        raise PointedBicharacterProposerRejected(
            "local Codex version is invalid") from exc
    match = _CODEX_VERSION.fullmatch(version)
    if result.returncode != 0 or match is None:
        _reject("local Codex version is invalid")
    return match.group(1)


def _credit_failure(result):
    try:
        detail = (result.stdout + b"\n" + result.stderr).lower()
    except (AttributeError, TypeError):
        return False
    return any(marker in detail for marker in _CREDIT_FAILURE_MARKERS)


def _failure_class(result):
    try:
        detail = (result.stdout + b"\n" + result.stderr).lower()
    except (AttributeError, TypeError):
        return "unclassified"
    for label, markers in _FAILURE_CLASSES:
        if any(marker in detail for marker in markers):
            return label
    return "unclassified"


def _local_notice(message):
    try:
        print(
            "pointed_bicharacter_proposer: " + message,
            file=sys.stderr, flush=True)
    except Exception:
        return


def validate_local_codex_events(raw, final_text):
    """Check one complete zero-tool trace, without executing or accepting a proposal.

    The invocation's deliberate skill-catalog omission can emit a nonfatal
    error item. Only that exact pre-message warning is allowed; other errors,
    unknown items, incomplete turns and attempted tools still fail closed.
    This pure check also applies to an immutable captured generation.
    """
    try:
        lines = raw.decode("utf-8").splitlines()
    except (AttributeError, UnicodeError) as exc:
        raise PointedBicharacterProposerRejected(
            "local Codex event stream is invalid") from exc
    if not lines:
        _reject("local Codex event stream is absent")
    counts = {name: 0 for name in _CODEX_EVENT_TYPES}
    completed_messages = []
    omitted_skills_warning = False
    for line in lines:
        try:
            event = json.loads(line)
        except (TypeError, ValueError) as exc:
            raise PointedBicharacterProposerRejected(
                "local Codex event stream is not JSONL") from exc
        event_type = event.get("type") if type(event) is dict else None
        if event_type not in _CODEX_EVENT_TYPES:
            _reject("local Codex emitted a non-generation event")
        counts[event_type] += 1
        if event_type in {"item.started", "item.completed"}:
            item = event.get("item")
            item_type = item.get("type") if type(item) is dict else None
            if item_type == "error":
                message = item.get("message")
                if (event_type != "item.completed" or omitted_skills_warning or
                        completed_messages or counts["turn.started"] != 1 or
                        set(item) != {"id", "type", "message"} or
                        type(message) is not str or
                        _OMITTED_SKILLS_WARNING.fullmatch(message) is None):
                    _reject("local Codex emitted an error item")
                omitted_skills_warning = True
                continue
            if item_type not in _CODEX_ITEM_TYPES:
                _reject("local Codex used or attempted a tool")
            if event_type == "item.completed" and item_type == "agent_message":
                text = item.get("text")
                if type(text) is not str or not text:
                    _reject("local Codex completed message is absent")
                completed_messages.append(text)
    if (
            counts["thread.started"] != 1 or
            counts["turn.started"] != 1 or
            counts["turn.completed"] != 1 or
            len(completed_messages) != 1 or
            completed_messages[0].strip() != final_text.strip()):
        _reject("local Codex generation lifecycle changed")


def _accepted_response(text, validator=RESPONSE.validate):
    try:
        document = json.loads(text)
        validated = validator(document)
    except (TypeError, ValueError) as exc:
        raise PointedBicharacterProposerRejected(
            "model output is not exactly one valid response document") from exc
    return validated, AGENT_RUN.artifact_bytes(validated)


def validate_local_run_manifest(
        manifest_raw, response_raw, *, task_id, profile, adjudicator,
        artifact_path):
    """Validate the portable manifest shared by local proposal experiments."""
    try:
        candidate = json.loads(manifest_raw.decode("utf-8"))
        backend = candidate.get("backend") if type(candidate) is dict else None
    except (AttributeError, TypeError, UnicodeError, ValueError) as exc:
        raise PointedBicharacterProposerRejected(
            "local Codex run manifest is invalid") from exc
    if type(backend) is not str or _LOCAL_BACKEND.fullmatch(backend) is None:
        _reject("local Codex run manifest backend changed")
    try:
        manifest = AGENT_RUN.validate(
            manifest_raw, response_raw, kind=KIND, profile=profile,
            backend=backend, adjudicator=adjudicator,
            artifact_prefix="proposals/theory/",
            wall_time_budget_seconds=WALL_TIME_BUDGET_SECONDS,
            max_output_tokens=None, configured_tools=_LOCAL_CODEX_TOOLS)
    except AGENT_RUN.TheoryAgentRunManifestRejected as exc:
        raise PointedBicharacterProposerRejected(
            "local Codex run manifest changed") from exc
    if (
            manifest["task"] != task_id or
            manifest["artifact"] != artifact_path):
        _reject("local Codex run manifest crossed its proposal task")
    return manifest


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


def _publish(
        target, raw_output, *, backend, model, prompt_raw, usage,
        max_output_tokens, configured_tools, started_float, clock,
        response_validator=RESPONSE.validate, task_id=TASK_ID,
        profile=PROFILE, adjudicator=ADJUDICATOR,
        artifact_path=ARTIFACT_PATH):
    try:
        text = raw_output.decode("utf-8")
    except (AttributeError, UnicodeError) as exc:
        raise PointedBicharacterProposerRejected(
            "model output is not UTF-8") from exc
    document, artifact_raw = _accepted_response(text, response_validator)
    finished = clock()
    if type(finished) not in {int, float} or finished < started_float:
        _reject("proposal elapsed time is invalid")
    started = int(started_float)
    manifest = {
        "schema": AGENT_RUN.SCHEMA,
        "run": "%s-%d-%s" % (
            task_id, started, AGENT_RUN.sha256(artifact_raw)[:12]),
        "task": task_id,
        "kind": KIND,
        "profile": profile,
        "backend": backend,
        "model": model,
        "started": started,
        "seconds": round(finished - started_float, 2),
        "verdict": "ACCEPTED",
        "adjudicator": adjudicator,
        "artifact": artifact_path,
        "prompt_sha256": AGENT_RUN.sha256(prompt_raw),
        "output_sha256": AGENT_RUN.sha256(raw_output),
        "artifact_sha256": AGENT_RUN.sha256(artifact_raw),
        "generation": _generation(
            usage, max_output_tokens, configured_tools),
    }
    manifest_raw = AGENT_RUN.artifact_bytes(manifest)
    AGENT_RUN.validate(
        manifest_raw, artifact_raw, kind=KIND, profile=profile,
        backend=backend, adjudicator=adjudicator,
        artifact_prefix="proposals/theory/",
        wall_time_budget_seconds=WALL_TIME_BUDGET_SECONDS,
        max_output_tokens=max_output_tokens,
        configured_tools=configured_tools)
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
    raw_output = text.encode("utf-8")
    return _publish(
        target, raw_output, backend=RELEASE_BACKEND, model=model,
        prompt_raw=(system + "\n" + task).encode("utf-8"), usage=usage,
        max_output_tokens=MAX_OUTPUT_TOKENS, configured_tools=(),
        started_float=started_float, clock=_clock)


def run_local_contract(
        output_directory, *, model, prompt, response_schema_path,
        response_validator, task_id, profile, adjudicator, artifact_path,
        codex_commands=None, environment=None, _runner=subprocess.run,
        _clock=time.time):
    """Run one bounded zero-tool local Codex proposal contract."""
    target = _output_target(output_directory)
    if (
            type(model) is not str or not model.strip() or
            type(prompt) is not str or not prompt or
            not callable(response_validator) or
            any(type(value) is not str or not value for value in (
                task_id, profile, adjudicator, artifact_path)) or
            not artifact_path.startswith("proposals/theory/")):
        _reject("local Codex configuration is invalid")
    model = model.strip()
    candidates = _codex_commands(codex_commands, environment)
    runtime = _local_environment(environment)
    started_float = _clock()
    if type(started_float) not in {int, float} or started_float < 0:
        _reject("proposal start time is invalid")
    try:
        with tempfile.TemporaryDirectory(
                prefix="autotqft-local-codex-proposal-") as temporary:
            scratch = Path(temporary)
            workspace = scratch / "empty-workspace"
            workspace.mkdir()
            output_schema = scratch / "output-schema.json"
            output_schema.write_bytes(
                AGENT_RUN.artifact_bytes(_codex_output_schema(
                    response_schema_path)))
            accepted = None
            for ordinal, codex in enumerate(candidates):
                _local_notice("probing local command " + codex)
                version = _codex_version(codex, _runner, runtime)
                if version is None:
                    _local_notice("skipping absent local command " + codex)
                    continue
                final_path = scratch / ("last-message-%d.json" % ordinal)
                arguments = [
                    codex, "exec", "--strict-config", "--ephemeral",
                    "--ignore-user-config",
                    "--ignore-rules", "--skip-git-repo-check", "--sandbox",
                    "read-only", "--color", "never", "--json",
                    "--output-schema", os.fspath(output_schema),
                    "--output-last-message", os.fspath(final_path),
                    "--model", model, "--cd", os.fspath(workspace),
                    *[argument for setting in _LOCAL_CODEX_CONTEXT_CONFIG
                      for argument in ("-c", setting)], "-",
                ]
                _local_notice("starting bounded local request with " + codex)
                result = _runner(
                    arguments, input=prompt.encode("utf-8"),
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    timeout=WALL_TIME_BUDGET_SECONDS, check=False,
                    env=runtime)
                if result.returncode != 0 and _credit_failure(result):
                    if final_path.exists() or b'"item"' in result.stdout:
                        _reject(
                            "local Codex failed after generation had started")
                    _local_notice(
                        "skipping credit-limited local command " + codex)
                    continue
                if result.returncode != 0:
                    stage = (
                        "after-generation-start" if b'"item"' in result.stdout
                        else "before-generation-item")
                    _reject(
                        "local Codex request failed (%s; class=%s; exit=%d)" %
                        (stage, _failure_class(result), result.returncode))
                if not final_path.is_file():
                    _reject("local Codex returned without a final message")
                raw_output = final_path.read_bytes()
                try:
                    final_text = raw_output.decode("utf-8")
                except UnicodeError as exc:
                    raise PointedBicharacterProposerRejected(
                        "local Codex output is not UTF-8") from exc
                validate_local_codex_events(result.stdout, final_text)
                _local_notice("accepted zero-tool response from " + codex)
                accepted = codex, version, raw_output
                break
            if accepted is None:
                _reject("local Codex command candidates are exhausted")
            codex, version, raw_output = accepted
    except PointedBicharacterProposerRejected:
        raise
    except (OSError, subprocess.SubprocessError) as exc:
        raise PointedBicharacterProposerRejected(
            "local Codex request failed") from exc
    backend = "%s%s@%s" % (DEVELOPMENT_BACKEND_PREFIX, codex, version)
    return _publish(
        target, raw_output, backend=backend, model=model,
        prompt_raw=prompt.encode("utf-8"), usage=None,
        max_output_tokens=None, configured_tools=_LOCAL_CODEX_TOOLS,
        started_float=started_float, clock=_clock,
        response_validator=response_validator, task_id=task_id,
        profile=profile, adjudicator=adjudicator,
        artifact_path=artifact_path)


def run_local_codex(
        output_directory, *, model, codex_commands=None, environment=None,
        _runner=subprocess.run, _clock=time.time):
    """Run one source-blind development S1 request through local Codex."""
    return run_local_contract(
        output_directory, model=model, prompt=_local_prompt(),
        response_schema_path=_RESPONSE_SCHEMA,
        response_validator=RESPONSE.validate, task_id=TASK_ID,
        profile=PROFILE, adjudicator=ADJUDICATOR,
        artifact_path=ARTIFACT_PATH, codex_commands=codex_commands,
        environment=environment, _runner=_runner, _clock=_clock)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="run one bounded tool-free V4 proposal request")
    parser.add_argument("--output", required=True)
    parser.add_argument(
        "--contract", required=True,
        choices=("development-local", "release-api"))
    parser.add_argument("--endpoint")
    parser.add_argument("--model")
    arguments = parser.parse_args(argv)
    if arguments.contract == "development-local":
        result = run_local_codex(arguments.output, model=arguments.model)
    else:
        result = run(
            arguments.output, endpoint=arguments.endpoint,
            model=arguments.model)
    print(
        "pointed_bicharacter_proposer: ACCEPTED response_sha256=%s "
        "manifest=%s" % (
            result["manifest"]["artifact_sha256"],
            result["manifest"]["run"]),
        flush=True)


if __name__ == "__main__":
    main()
