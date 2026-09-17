#!/usr/bin/env python3
"""Shared strict reader for bounded ``agent-run@v1`` manifests.

One bounded proposer execution writes one accepted response plus one manifest.
Downstream proposal bridges consume those bytes as untrusted provenance.  This
module validates only the portable execution envelope and its content hashes;
it grants no scientific, execution, resume, proposer-role, or lifecycle
authority.
"""

from __future__ import annotations

import hashlib
import json
import math


SCHEMA = "agent-run@v1"
GENERATION_PROTOCOL = "bounded-agent-generation-observation@v1-candidate"
_HEX = frozenset("0123456789abcdef")
_MANIFEST_FIELDS = frozenset({
    "schema", "run", "task", "kind", "profile", "backend", "model",
    "started", "seconds", "verdict", "adjudicator", "artifact",
    "prompt_sha256", "output_sha256", "artifact_sha256", "generation",
})
_GENERATION_FIELDS = frozenset({
    "protocol", "configured_wall_time_budget_seconds",
    "configured_max_output_tokens", "configured_tools",
    "configured_tool_count", "feedback_round_count", "reported_usage",
    "reported_usage_complete", "actual_hidden_compute_equality_attested",
    "scientific_authority", "execution_authority",
    "permanent_proposer_role_authority",
})


class TheoryAgentRunManifestRejected(ValueError):
    """An accepted-response manifest changed or crossed its authority."""


def _reject(message):
    raise TheoryAgentRunManifestRejected(message)


def sha256(raw):
    if not isinstance(raw, bytes):
        _reject("agent-run hashed content is not bytes")
    return hashlib.sha256(raw).hexdigest()


def artifact_bytes(document):
    """Serialize one portable accepted response or manifest."""
    try:
        return (json.dumps(document, indent=1, sort_keys=True) + "\n").encode(
            "utf-8")
    except (TypeError, UnicodeError, ValueError) as exc:
        raise TheoryAgentRunManifestRejected(
            "agent-run artifact is not serializable JSON") from exc


def _is_digest(value):
    return (
        type(value) is str and len(value) == 64 and
        all(character in _HEX for character in value))


def _portable_artifact_path(value, prefix):
    return (
        type(value) is str and value and
        not value.startswith("/") and "\\" not in value and
        all(part not in ("", ".", "..") for part in value.split("/")) and
        value.startswith(prefix) and value.endswith(".json"))


def _validate_usage(generation):
    usage = generation["reported_usage"]
    if usage is None:
        if generation["reported_usage_complete"] is not False:
            _reject("agent-run provider usage completeness changed")
        return
    if (
            generation["reported_usage_complete"] is not True or
            type(usage) is not dict or
            set(usage) != {"input_tokens", "output_tokens", "total_tokens"} or
            any(type(usage[name]) is not int or usage[name] < 0
                for name in usage) or
            usage["total_tokens"] !=
                usage["input_tokens"] + usage["output_tokens"]):
        _reject("agent-run provider usage changed")


def validate(
        raw, artifact_raw, *, kind, profile, backend, adjudicator,
        artifact_prefix, wall_time_budget_seconds, max_output_tokens,
        configured_tools=()):
    """Validate one accepted single-response generation record."""
    if (
            not isinstance(raw, bytes) or not raw or
            not isinstance(artifact_raw, bytes) or not artifact_raw or
            type(kind) is not str or not kind or
            type(profile) is not str or not profile or
            type(backend) is not str or not backend or
            type(adjudicator) is not str or not adjudicator or
            type(artifact_prefix) is not str or not artifact_prefix or
            type(wall_time_budget_seconds) is not int or
            wall_time_budget_seconds <= 0 or
            (max_output_tokens is not None and (
                type(max_output_tokens) is not int or
                max_output_tokens <= 0)) or
            type(configured_tools) not in {tuple, list} or
            any(type(name) is not str or not name for name in configured_tools)):
        _reject("agent-run validator arguments are invalid")
    expected_tools = list(configured_tools)
    try:
        manifest = json.loads(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise TheoryAgentRunManifestRejected(
            "agent-run manifest is invalid JSON") from exc
    try:
        canonical = (
            json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode(
                "utf-8")
    except (TypeError, UnicodeError, ValueError) as exc:
        raise TheoryAgentRunManifestRejected(
            "agent-run manifest cannot be serialized") from exc
    if (
            type(manifest) is not dict or raw != canonical or
            set(manifest) != _MANIFEST_FIELDS or
            manifest["schema"] != SCHEMA or manifest["kind"] != kind or
            manifest["profile"] != profile or
            manifest["backend"] != backend or
            manifest["verdict"] != "ACCEPTED" or
            manifest["adjudicator"] != adjudicator or
            type(manifest["model"]) is not str or not manifest["model"] or
            type(manifest["run"]) is not str or not manifest["run"] or
            type(manifest["task"]) is not str or not manifest["task"] or
            type(manifest["started"]) is not int or manifest["started"] < 0 or
            type(manifest["seconds"]) not in {int, float} or
            not math.isfinite(manifest["seconds"]) or
            manifest["seconds"] < 0 or
            not _portable_artifact_path(
                manifest["artifact"], artifact_prefix) or
            any(not _is_digest(manifest[name]) for name in (
                "prompt_sha256", "output_sha256", "artifact_sha256")) or
            manifest["artifact_sha256"] != sha256(artifact_raw)):
        _reject("agent-run manifest boundary changed")

    generation = manifest["generation"]
    if (
            type(generation) is not dict or
            set(generation) != _GENERATION_FIELDS or
            generation["protocol"] != GENERATION_PROTOCOL or
            generation["configured_wall_time_budget_seconds"] !=
                wall_time_budget_seconds or
            generation["configured_max_output_tokens"] != max_output_tokens or
            generation["configured_tools"] != expected_tools or
            generation["configured_tool_count"] != len(expected_tools) or
            generation["feedback_round_count"] != 0 or
            generation["actual_hidden_compute_equality_attested"] is not False or
            generation["scientific_authority"] is not False or
            generation["execution_authority"] is not False or
            generation["permanent_proposer_role_authority"] is not False):
        _reject("agent-run generation boundary changed")
    _validate_usage(generation)
    return manifest


def validate_matched_generation(left, right):
    """Require two distinct runs with one backend/model/configured envelope."""
    if (
            type(left) is not dict or type(right) is not dict or
            left.get("model") != right.get("model") or
            left.get("backend") != right.get("backend") or
            left.get("run") == right.get("run") or
            left.get("task") == right.get("task")):
        _reject("agent runs are not one matched distinct pair")
    omitted = {"reported_usage", "reported_usage_complete"}
    left_generation = {
        key: value for key, value in left["generation"].items()
        if key not in omitted}
    right_generation = {
        key: value for key, value in right["generation"].items()
        if key not in omitted}
    if left_generation != right_generation:
        _reject("agent runs changed their configured generation envelope")
    return left, right


def main():
    raise SystemExit("library-only agent-run manifest boundary")


if __name__ == "__main__":
    main()
