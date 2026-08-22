#!/usr/bin/env python3
"""Default-unrun singleton A1 level-5 construction freeze harness.

This is a construction-lane prerequisite for a later path-scheduler runtime
differential.  It invokes the committed exact primary materializer once and
the committed independent formula/general pentagon/both-hexagon replay once.
It does not invoke, qualify, activate, or modify the path verifier candidate.

Every persisted document has zero scientific and lifecycle authority.  A
successful run records exact construction bytes and their replay closure; it
does not mint a category identity, equivalence, family-coverage, admission,
release, product, or production-verifier claim.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import sys
from typing import Any, Callable, Mapping

import jsonschema

import canonical_identity as CI
import symmetry_a1_levels_5_13_family_real_integration as BASE
import symmetry_a1_levels_5_13_family_same_campaign_resume as FAMILY


LEVEL = 5
EXPECTED_COUNTS = {
    "fusion_nonzero_row_count": 56,
    "all_nonunit_F_key_count": 633,
    "all_nonunit_R_key_count": 45,
}
RESULT_SCHEMA = "symmetry-a1-level5-construction-freeze-result@v1-candidate"
RECEIPT_SCHEMA = "symmetry-a1-level5-construction-freeze-receipt@v1-candidate"
COMPLETE_SCHEMA = "symmetry-a1-level5-construction-freeze-complete@v1-candidate"
ATTEMPT_SCHEMA = "symmetry-a1-level5-construction-freeze-attempt@v1-candidate"
FAILURE_SCHEMA = "symmetry-a1-level5-construction-freeze-failure@v1"
MODE = "SINGLETON_LEVEL5_PRIMARY_AND_INDEPENDENT_REPLAY"

PRIMARY_RAW_FILE = BASE.PRIMARY_RAW_FILE
PRIMARY_FILE = BASE.PRIMARY_FILE
PRIMARY_STDERR_FILE = BASE.PRIMARY_STDERR_FILE
REPLAY_FILE = BASE.REPLAY_FILE
REPLAY_STDERR_FILE = BASE.REPLAY_STDERR_FILE
RECEIPT_FILE = "receipt.json"
RESULT_FILE = "result.json"
ATTEMPT_FILE = "attempt.json"
FAILURE_FILE = "failure.json"
COMPLETE_FILE = "COMPLETE.json"

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent.resolve()
SCHEMA_PATH = (_HERE / "schemas" /
               "symmetry_a1_level5_construction_freeze_v1_candidate."
               "schema.json").resolve()
PRIMARY_SCRIPT = BASE.PRIMARY_SCRIPT.resolve()
REPLAY_ADAPTER = BASE.REPLAY_ADAPTER.resolve()
PROJECT = BASE.PROJECT.resolve()
_HEX40 = re.compile(r"^[0-9a-f]{40}$")

_SOURCE_FILES = tuple(dict.fromkeys((
    "prototype/symmetry_a1_level5_construction_freeze.py",
    "prototype/schemas/"
    "symmetry_a1_level5_construction_freeze_v1_candidate.schema.json",
    *FAMILY._SOURCE_FILES,
)))

_ARTIFACT_FILES = (
    PRIMARY_RAW_FILE,
    PRIMARY_FILE,
    PRIMARY_STDERR_FILE,
    REPLAY_FILE,
    REPLAY_STDERR_FILE,
)

_PRE_RECEIPT_FILES = frozenset((*_ARTIFACT_FILES, ATTEMPT_FILE))
_PRE_COMPLETE_FILES = frozenset((
    *_ARTIFACT_FILES, ATTEMPT_FILE, RECEIPT_FILE, RESULT_FILE,
))
_FINAL_FILES = frozenset((*_PRE_COMPLETE_FILES, COMPLETE_FILE))

_FALSE_AUTHORITIES = (
    "construction_execution_authority",
    "local_validity_authority",
    "path_differential_qualification_authority",
    "production_verifier_change_authority",
    "family_parameter_coverage_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "own_canon_authority",
    "three_database_comparison_authority",
    "three_database_unmatched_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "census_authority",
    "genesis_authority",
)

_STAGES = (
    "OUTPUT_CREATE",
    "ATTEMPT_OUTPUT_CREATED",
    "PRIMARY_LAUNCH",
    "PRIMARY_RAW_PUBLISH",
    "PRIMARY_CANONICAL_PUBLISH",
    "REPLAY_LAUNCH",
    "REPLAY_PUBLISH",
    "FINISH_CONTEXT",
    "RECEIPT_PUBLISH",
    "RESULT_PUBLISH",
    "COMPLETE_PUBLISH",
)


class A1Level5ConstructionFreezeRejected(RuntimeError):
    """The singleton construction freeze crossed its exact boundary."""


def _reject(message: str) -> None:
    raise A1Level5ConstructionFreezeRejected(message)


def _copy_exact(value: Any) -> Any:
    return _PRODUCTION_LOADS_EXACT_JSON(
        _PRODUCTION_CANONICAL_BYTES(value).decode("utf-8"))


def _document_id(prefix: str, domain: bytes, body: Mapping[str, Any]) -> str:
    return prefix + _PRODUCTION_SHA256(
        domain + _PRODUCTION_CANONICAL_BYTES(body))


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        schema = _PRODUCTION_LOADS_EXACT_JSON(
            _PRODUCTION_PATH_READ_TEXT(
                _PRODUCTION_SCHEMA_PATH, encoding="utf-8"))
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise A1Level5ConstructionFreezeRejected(
            "singleton level-5 schema is unavailable or invalid") from exc
    return _PRODUCTION_JSONSCHEMA_VALIDATOR(schema)


def _validate_schema(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise A1Level5ConstructionFreezeRejected(
            "singleton level-5 document fails its strict schema") from exc
    return exact


def _file_binding(repo: Path, commit: str, relative: str) -> dict[str, Any]:
    return _PRODUCTION_FAMILY_FILE_BINDING(repo, commit, relative)


def _require_clean_detached_commit(
        repo: str | Path, expected_commit: str
        ) -> tuple[Path, list[dict[str, Any]]]:
    root, _ = _PRODUCTION_FAMILY_REQUIRE_COMMIT(repo, expected_commit)
    if (
            root != _PRODUCTION_REPOSITORY or
            type(expected_commit) is not str or
            _PRODUCTION_HEX40.fullmatch(expected_commit) is None):
        _reject("singleton level-5 repository/commit binding is invalid")
    bindings = [
        _PRODUCTION_FILE_BINDING(root, expected_commit, relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]
    return root, bindings


def _runtime_profile(runtime: Mapping[str, Any]) -> dict[str, Any]:
    public = _PRODUCTION_FAMILY_PUBLIC_RUNTIME(runtime)
    python = public["python"]
    python_dependencies = public["python_dependencies"]
    julia = public["julia"]
    effective = public["effective_julia"]
    body = {
        "python": {
            "configured_locator_sha256": python[
                "configured_locator_sha256"],
            "resolved_locator_sha256": python["resolved_locator_sha256"],
            "executable_sha256": python["executable_sha256"],
            "version": python["version"],
            "implementation": python["implementation"],
            "optimize": python["optimize"],
            "dependency_distribution_count": len(
                python_dependencies["distributions"]),
            "dependency_fingerprint_sha256": python_dependencies[
                "effective_fingerprint_sha256"],
            "dependency_fingerprint_covers_complete_distribution_trees": True,
        },
        "julia": {
            "configured_locator_sha256": julia[
                "configured_locator_sha256"],
            "resolved_locator_sha256": julia["resolved_locator_sha256"],
            "executable_sha256": julia["executable_sha256"],
            "project_relative_path": julia["project_relative_path"],
            "depot_locator_sha256": julia["depot_locator_sha256"],
            "scientific_environment_sha256": julia[
                "scientific_environment_sha256"],
            "version": effective["version"],
            "kernel": effective["kernel"],
            "architecture": effective["architecture"],
            "thread_count": effective["thread_count"],
            "manifest_sha256": effective["manifest_sha256"],
            "package_versions": _PRODUCTION_COPY_EXACT(
                effective["package_versions"]),
            "effective_fingerprint_sha256": effective[
                "effective_fingerprint_sha256"],
        },
    }
    return {
        **body,
        "complete_runtime_binding_sha256": _PRODUCTION_SHA256(
            _PRODUCTION_CANONICAL_BYTES(public)),
        "complete_runtime_binding_observed_pre_and_post": True,
    }


def _prepare_context(
        *, repo: str | Path, expected_commit: str,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    env = dict(_PRODUCTION_OS_ENVIRON if environment is None else environment)
    root, bindings = _PRODUCTION_REQUIRE_COMMIT(repo, expected_commit)
    runtime = _PRODUCTION_RUNTIME_BINDING(env, root)
    dependencies = _PRODUCTION_PYTHON_DEPENDENCIES_BINDING()
    runtime["_python_dependencies"] = dependencies
    observed = _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root)
    runtime["_effective_julia"] = observed
    return {
        "repo_argument": repo,
        "root": root,
        "expected_commit": expected_commit,
        "source_bindings": bindings,
        "runtime": runtime,
        "runtime_before": observed,
        "python_dependencies_before": dependencies,
        "runtime_profile": _PRODUCTION_RUNTIME_PROFILE(runtime),
        "environment": env,
    }


def _finish_context(context: Mapping[str, Any]) -> None:
    root = context["root"]
    runtime = context["runtime"]
    _PRODUCTION_REQUIRE_SAME_RUNTIME(
        runtime, context["environment"], root)
    if (_PRODUCTION_PYTHON_DEPENDENCIES_BINDING() !=
            context["python_dependencies_before"]):
        _reject("singleton level-5 Python dependency runtime changed")
    if (_PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root) !=
            context["runtime_before"]):
        _reject("singleton level-5 live Julia runtime changed")
    end_root, end_bindings = _PRODUCTION_REQUIRE_COMMIT(
        context["repo_argument"], context["expected_commit"])
    if end_root != root or end_bindings != context["source_bindings"]:
        _reject("singleton level-5 source closure changed during execution")
    if _PRODUCTION_RUNTIME_PROFILE(runtime) != context["runtime_profile"]:
        _reject("singleton level-5 runtime profile changed during execution")


def _require_fresh_output(path: str | Path, repo: Path) -> Path:
    return _PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT(path, repo)


def _artifact_reference(path: Path) -> dict[str, Any]:
    byte_count, digest = _PRODUCTION_FILE_DIGEST(path)
    return {
        "relative_name": path.name,
        "byte_count": byte_count,
        "sha256": digest,
    }


def _require_exact_topology(
        output: Path, expected_names: frozenset[str], label: str
        ) -> dict[str, Path]:
    try:
        actual_names = frozenset(_PRODUCTION_OS_LISTDIR(output))
    except OSError as exc:
        raise A1Level5ConstructionFreezeRejected(
            "singleton level-5 output cannot be listed") from exc
    if actual_names != expected_names:
        _reject("singleton level-5 %s topology changed" % label)
    return {
        name: _PRODUCTION_REQUIRE_CONTAINED_FILE(
            output, name, "singleton level-5 " + label + " component")
        for name in expected_names
    }


def _validate_primary_and_replay(
        paths: Mapping[str, Path],
        canonicalize_primary: Callable[[Mapping[str, Any], int], dict[str, Any]],
        validate_replay: Callable[[Mapping[str, Any], int], dict[str, Any]],
        ) -> dict[str, dict[str, Any]]:
    raw = _PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_PRIMARY_RAW_FILE], canonical=False)
    canonicalized = canonicalize_primary(raw, _PRODUCTION_LEVEL)
    canonical = _PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_PRIMARY_FILE], canonical=True)
    if (
            canonical != canonicalized or
            _PRODUCTION_CANONICAL_BYTES(canonicalized) + b"\n" !=
                _PRODUCTION_PATH_READ_BYTES(
                    paths[_PRODUCTION_PRIMARY_FILE])):
        _reject("singleton raw primary does not equal its canonical primary")
    validate_replay(
        _PRODUCTION_LOAD_JSON(
            paths[_PRODUCTION_REPLAY_FILE], canonical=True),
        _PRODUCTION_LEVEL)
    return {
        name: _PRODUCTION_ARTIFACT_REFERENCE(paths[name])
        for name in _PRODUCTION_ARTIFACT_FILES
    }


def _validate_durable_artifacts(
        output: Path,
        canonicalize_primary: Callable[[Mapping[str, Any], int], dict[str, Any]],
        validate_replay: Callable[[Mapping[str, Any], int], dict[str, Any]],
        ) -> None:
    paths = _PRODUCTION_REQUIRE_EXACT_TOPOLOGY(
        output, _PRODUCTION_PRE_RECEIPT_FILES, "pre-receipt")
    _PRODUCTION_VALIDATE_PRIMARY_AND_REPLAY(
        paths, canonicalize_primary, validate_replay)


def _document_reference(
        path: Path, id_field: str, document_id: str) -> dict[str, Any]:
    reference = _PRODUCTION_ARTIFACT_REFERENCE(path)
    reference[id_field] = document_id
    return reference


def _validate_document_id(
        document: Mapping[str, Any], id_field: str, prefix: str,
        domain: bytes) -> None:
    expected = _PRODUCTION_DOCUMENT_ID(prefix, domain, document["body"])
    if document[id_field] != expected:
        _reject("singleton level-5 durable document identity changed")


def _validate_durable_closure(
        output: Path,
        canonicalize_primary: Callable[[Mapping[str, Any], int], dict[str, Any]],
        validate_replay: Callable[[Mapping[str, Any], int], dict[str, Any]],
        *, expected_context: Mapping[str, Any] | None,
        include_complete: bool,
        ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    expected_names = (
        _PRODUCTION_FINAL_FILES if include_complete else
        _PRODUCTION_PRE_COMPLETE_FILES)
    label = "final" if include_complete else "pre-complete"
    paths = _PRODUCTION_REQUIRE_EXACT_TOPOLOGY(
        output, expected_names, label)
    artifacts = _PRODUCTION_VALIDATE_PRIMARY_AND_REPLAY(
        paths, canonicalize_primary, validate_replay)
    attempt = _PRODUCTION_VALIDATE_SCHEMA(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_ATTEMPT_FILE], canonical=True))
    if attempt["stage"] != "RESULT_COMPLETE":
        _reject("singleton level-5 durable attempt is not result-complete")

    receipt = _PRODUCTION_VALIDATE_SCHEMA(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_RECEIPT_FILE], canonical=True))
    _PRODUCTION_VALIDATE_DOCUMENT_ID(
        receipt, "receipt_id",
        "symmetry-a1-level5-construction-receipt-sha256:",
        b"autoTQFT\0symmetry-a1-level5-construction-receipt@v1\0")
    primary_sha = artifacts[_PRODUCTION_PRIMARY_FILE]["sha256"]
    if (
            receipt["body"]["artifacts"] != artifacts or
            receipt["body"]["raw_primary_canonicalizes_to_sha256"] !=
                primary_sha or
            receipt["body"]["replay_input_primary_sha256"] != primary_sha):
        _reject("singleton level-5 durable receipt artifact join changed")

    result = _PRODUCTION_VALIDATE_SCHEMA(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_RESULT_FILE], canonical=True))
    _PRODUCTION_VALIDATE_DOCUMENT_ID(
        result, "result_id",
        "symmetry-a1-level5-construction-result-sha256:",
        b"autoTQFT\0symmetry-a1-level5-construction-result@v1\0")
    expected_receipt_reference = _PRODUCTION_DOCUMENT_REFERENCE(
        paths[_PRODUCTION_RECEIPT_FILE], "receipt_id",
        receipt["receipt_id"])
    if (
            result["body"]["receipt"] != expected_receipt_reference or
            result["body"]["exact_commit"] !=
                receipt["body"]["exact_commit"] or
            result["body"]["exact_commit"] != attempt["exact_commit"] or
            tuple(row["relative_path"] for row in
                  result["body"]["execution_binding"]["source_files"]) !=
                _PRODUCTION_SOURCE_FILES):
        _reject("singleton level-5 durable result join changed")
    if expected_context is not None and (
            result["body"]["exact_commit"] !=
                expected_context["expected_commit"] or
            result["body"]["execution_binding"]["source_files"] !=
                expected_context["source_bindings"] or
            result["body"]["execution_binding"]["runtime"] !=
                expected_context["runtime_profile"]):
        _reject("singleton level-5 durable execution binding changed")

    complete = None
    if include_complete:
        complete = _PRODUCTION_VALIDATE_SCHEMA(_PRODUCTION_LOAD_JSON(
            paths[_PRODUCTION_COMPLETE_FILE], canonical=True))
        _PRODUCTION_VALIDATE_DOCUMENT_ID(
            complete, "complete_id",
            "symmetry-a1-level5-construction-complete-sha256:",
            b"autoTQFT\0symmetry-a1-level5-construction-complete@v1\0")
        if complete["body"]["receipt"] != expected_receipt_reference:
            _reject("singleton level-5 final receipt reference changed")
        expected_result_reference = _PRODUCTION_DOCUMENT_REFERENCE(
            paths[_PRODUCTION_RESULT_FILE], "result_id", result["result_id"])
        if complete["body"]["result"] != expected_result_reference:
            _reject("singleton level-5 final result reference changed")
    return receipt, result, complete


def _attempt_document(*, commit: str, stage: str) -> dict[str, Any]:
    document = {
        "schema": _PRODUCTION_ATTEMPT_SCHEMA,
        "mode": _PRODUCTION_MODE,
        "exact_commit": commit,
        "stage": stage,
        "final_complete_published": False,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
    return _PRODUCTION_VALIDATE_SCHEMA(document)


def _receipt_document(
        *, context: Mapping[str, Any], output: Path,
        primary_telemetry: Mapping[str, Any],
        replay_telemetry: Mapping[str, Any]) -> dict[str, Any]:
    artifacts = {
        name: _PRODUCTION_ARTIFACT_REFERENCE(output / name)
        for name in _PRODUCTION_ARTIFACT_FILES
    }
    primary_sha = artifacts[_PRODUCTION_PRIMARY_FILE]["sha256"]
    body = {
        "exact_commit": context["expected_commit"],
        "level": _PRODUCTION_LEVEL,
        "categorical_rank": 6,
        **_PRODUCTION_EXPECTED_COUNTS,
        "artifacts": artifacts,
        "raw_primary_canonicalizes_to_sha256": primary_sha,
        "replay_input_primary_sha256": primary_sha,
        "execution": {
            "primary_full_materialization_count": 1,
            "independent_full_formula_reconstruction_count": 1,
            "general_closed_object_verifier_invocation_count": 1,
            "complete_primary_N_F_R_compared": True,
            "pentagon_passed": True,
            "both_hexagons_passed": True,
            "resource_or_key_cap_applied": False,
            "timeout_applied": False,
        },
        "telemetry": {
            "primary": _PRODUCTION_COPY_EXACT(primary_telemetry),
            "independent_replay": _PRODUCTION_COPY_EXACT(replay_telemetry),
            "telemetry_verdict_inert": True,
        },
        "construction_artifact_prerequisite_only": True,
        "path_candidate_invoked": False,
        "path_differential_qualified": False,
        "serialized_authority": False,
    }
    document = {
        "schema": _PRODUCTION_RECEIPT_SCHEMA,
        "receipt_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-level5-construction-receipt-sha256:",
            b"autoTQFT\0symmetry-a1-level5-construction-receipt@v1\0",
            body),
        "body": body,
    }
    return _PRODUCTION_VALIDATE_SCHEMA(document)


def _result_document(
        *, context: Mapping[str, Any], receipt: Mapping[str, Any]
        ) -> dict[str, Any]:
    body = {
        "mode": _PRODUCTION_MODE,
        "exact_commit": context["expected_commit"],
        "level": _PRODUCTION_LEVEL,
        "categorical_rank": 6,
        **_PRODUCTION_EXPECTED_COUNTS,
        "construction_artifact_role": {
            "singleton_level5_construction_prerequisite": True,
            "path_differential_input_candidate": True,
            "path_candidate_invoked": False,
            "path_differential_qualified": False,
            "family_parameter_coverage_claimed": False,
        },
        "execution_binding": {
            "source_files": _PRODUCTION_COPY_EXACT(
                context["source_bindings"]),
            "runtime": _PRODUCTION_COPY_EXACT(context["runtime_profile"]),
        },
        "receipt": {
            "relative_name": _PRODUCTION_RECEIPT_FILE,
            "receipt_id": receipt["receipt_id"],
            "byte_count": len(_PRODUCTION_CANONICAL_BYTES(receipt)) + 1,
            "sha256": _PRODUCTION_SHA256(
                _PRODUCTION_CANONICAL_BYTES(receipt) + b"\n"),
        },
        "execution": {
            "live_runtime_observation_count": 2,
            "live_runtime_pre_post_equal": True,
            "source_closure_pre_post_equal": True,
            "primary_full_materialization_count": 1,
            "independent_full_formula_reconstruction_count": 1,
            "general_closed_object_verifier_invocation_count": 1,
            "complete_primary_N_F_R_compared": True,
            "resource_or_key_cap_applied": False,
            "timeout_applied": False,
            "serialized_result_can_mint_capability": False,
        },
        "authority_boundaries": {
            field: False for field in _PRODUCTION_FALSE_AUTHORITIES
        },
    }
    document = {
        "schema": _PRODUCTION_RESULT_SCHEMA,
        "result_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-level5-construction-result-sha256:",
            b"autoTQFT\0symmetry-a1-level5-construction-result@v1\0",
            body),
        "body": body,
    }
    return _PRODUCTION_VALIDATE_SCHEMA(document)


def _complete_document(
        *, result_path: Path, result: Mapping[str, Any],
        receipt_path: Path, receipt: Mapping[str, Any]) -> dict[str, Any]:
    body = {
        "level": _PRODUCTION_LEVEL,
        "result": {
            "relative_name": _PRODUCTION_RESULT_FILE,
            **dict(zip(
                ("byte_count", "sha256"),
                _PRODUCTION_FILE_DIGEST(result_path))),
            "result_id": result["result_id"],
        },
        "receipt": {
            "relative_name": _PRODUCTION_RECEIPT_FILE,
            **dict(zip(
                ("byte_count", "sha256"),
                _PRODUCTION_FILE_DIGEST(receipt_path))),
            "receipt_id": receipt["receipt_id"],
        },
        "root_complete_published_last": True,
        "construction_artifact_prerequisite_only": True,
        "path_differential_qualified": False,
        "serialized_authority": False,
    }
    document = {
        "schema": _PRODUCTION_COMPLETE_SCHEMA,
        "complete_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-level5-construction-complete-sha256:",
            b"autoTQFT\0symmetry-a1-level5-construction-complete@v1\0",
            body),
        "body": body,
    }
    return _PRODUCTION_VALIDATE_SCHEMA(document)


def _failure_document(
        *, commit: str, stage: str, output: Path,
        error: BaseException) -> dict[str, Any]:
    document = {
        "schema": _PRODUCTION_FAILURE_SCHEMA,
        "mode": _PRODUCTION_MODE,
        "exact_commit": commit,
        "stage": stage,
        "error_class": type(error).__name__,
        "error_message": (
            "singleton level-5 construction stage failed; "
            "inspect retained local diagnostics"),
        "disposition": "INCOMPLETE_OPERATIONAL",
        "partial_files_retained": True,
        "result_published": _PRODUCTION_PATH_IS_FILE(
            output / _PRODUCTION_RESULT_FILE),
        "final_complete_published": False,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
    return _PRODUCTION_VALIDATE_SCHEMA(document)


def _noop_stage(_stage: str) -> None:
    return None


def _execute_prepared(
        *, context: Mapping[str, Any], output: Path,
        run_julia: Callable[..., Mapping[str, int]],
        canonicalize_primary: Callable[[Mapping[str, Any], int], dict[str, Any]],
        validate_replay: Callable[[Mapping[str, Any], int], dict[str, Any]],
        finish_context: Callable[[Mapping[str, Any]], None],
        stage_hook: Callable[[str], None]
        ) -> dict[str, Any]:
    stage = _PRODUCTION_STAGES[0]
    try:
        stage_hook(stage)
        _PRODUCTION_PATH_MKDIR(output, mode=0o700)
        _PRODUCTION_FSYNC_DIRECTORY(output.parent)

        stage = _PRODUCTION_STAGES[1]
        stage_hook(stage)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"],
                stage="OUTPUT_CREATED"))

        runtime = context["runtime"]
        primary_temporary = output / (
            "." + _PRODUCTION_PRIMARY_RAW_FILE + ".incomplete")
        replay_temporary = output / (
            "." + _PRODUCTION_REPLAY_FILE + ".incomplete")

        stage = _PRODUCTION_STAGES[2]
        stage_hook(stage)
        primary_telemetry = run_julia(
            [runtime["_julia_locator"], "--startup-file=no",
             "--history-file=no", "--project=" + str(_PRODUCTION_PROJECT),
             str(_PRODUCTION_PRIMARY_SCRIPT), str(_PRODUCTION_LEVEL)],
            primary_temporary, output / _PRODUCTION_PRIMARY_STDERR_FILE,
            runtime["_scientific_environment"])
        primary = canonicalize_primary(
            _PRODUCTION_LOAD_JSON(primary_temporary, canonical=False),
            _PRODUCTION_LEVEL)

        stage = _PRODUCTION_STAGES[3]
        stage_hook(stage)
        _PRODUCTION_PUBLISH_EXISTING_FILE(
            primary_temporary, output / _PRODUCTION_PRIMARY_RAW_FILE)

        stage = _PRODUCTION_STAGES[4]
        stage_hook(stage)
        _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_PRIMARY_FILE, primary)
        del primary
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"],
                stage="PRIMARY_COMPLETE"))

        stage = _PRODUCTION_STAGES[5]
        stage_hook(stage)
        replay_telemetry = run_julia(
            _PRODUCTION_REPLAY_COMMAND(
                runtime, _PRODUCTION_LEVEL,
                output / _PRODUCTION_PRIMARY_FILE),
            replay_temporary, output / _PRODUCTION_REPLAY_STDERR_FILE,
            runtime["_scientific_environment"])
        replay = validate_replay(
            _PRODUCTION_LOAD_JSON(replay_temporary, canonical=False),
            _PRODUCTION_LEVEL)

        stage = _PRODUCTION_STAGES[6]
        stage_hook(stage)
        _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_REPLAY_FILE, replay)
        _PRODUCTION_PATH_UNLINK(replay_temporary)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"],
                stage="REPLAY_COMPLETE"))

        for name in _PRODUCTION_ARTIFACT_FILES:
            _PRODUCTION_SYNC_REGULAR_FILE(output / name)
        _PRODUCTION_FSYNC_DIRECTORY(output)
        _PRODUCTION_VALIDATE_DURABLE_ARTIFACTS(
            output, canonicalize_primary, validate_replay)

        stage = _PRODUCTION_STAGES[7]
        stage_hook(stage)
        finish_context(context)

        stage = _PRODUCTION_STAGES[8]
        stage_hook(stage)
        receipt = _PRODUCTION_RECEIPT_DOCUMENT(
            context=context, output=output,
            primary_telemetry=primary_telemetry,
            replay_telemetry=replay_telemetry)
        receipt_path = output / _PRODUCTION_RECEIPT_FILE
        _PRODUCTION_ATOMIC_JSON(receipt_path, receipt)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"],
                stage="RECEIPT_COMPLETE"))

        stage = _PRODUCTION_STAGES[9]
        stage_hook(stage)
        result = _PRODUCTION_RESULT_DOCUMENT(
            context=context, receipt=receipt)
        result_path = output / _PRODUCTION_RESULT_FILE
        _PRODUCTION_ATOMIC_JSON(result_path, result)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"],
                stage="RESULT_COMPLETE"))

        stage = _PRODUCTION_STAGES[10]
        stage_hook(stage)
        reopened_receipt, reopened_result, _ = (
            _PRODUCTION_VALIDATE_DURABLE_CLOSURE(
                output, canonicalize_primary, validate_replay,
                expected_context=context, include_complete=False))
        complete = _PRODUCTION_COMPLETE_DOCUMENT(
            result_path=result_path, result=reopened_result,
            receipt_path=receipt_path, receipt=reopened_receipt)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_COMPLETE_FILE, complete)
        final_receipt, final_result, final_complete = (
            _PRODUCTION_VALIDATE_DURABLE_CLOSURE(
                output, canonicalize_primary, validate_replay,
                expected_context=context, include_complete=True))
        if (
                final_receipt != reopened_receipt or
                final_result != reopened_result or
                final_complete != complete):
            _reject("singleton level-5 final durable closure changed")
        return final_result
    except BaseException as exc:
        if (
                _PRODUCTION_PATH_IS_DIR(output) and
                not _PRODUCTION_OS_PATH_LEXISTS(
                    output / _PRODUCTION_COMPLETE_FILE)):
            try:
                _PRODUCTION_ATOMIC_JSON(
                    output / _PRODUCTION_FAILURE_FILE,
                    _PRODUCTION_FAILURE_DOCUMENT(
                        commit=context["expected_commit"], stage=stage,
                        output=output, error=exc))
            except BaseException:
                pass
        raise


def _execute_real_core(
        *, repo: str | Path, expected_commit: str,
        output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit,
        environment=environment)
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(
        output_dir, context["root"])
    _PRODUCTION_FAMILY_REQUIRE_DISJOINT(
        output, None, context["runtime"])
    return _PRODUCTION_EXECUTE_PREPARED(
        context=context, output=output,
        run_julia=_PRODUCTION_RUN_JULIA,
        canonicalize_primary=_PRODUCTION_CANONICALIZE_PRIMARY,
        validate_replay=_PRODUCTION_VALIDATE_REPLAY,
        finish_context=_PRODUCTION_FINISH_CONTEXT,
        stage_hook=_PRODUCTION_NOOP_STAGE)


def _reopen_construction_artifact_core(
        output_dir: str | Path) -> dict[str, Any]:
    output = _PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT(
        output_dir, _PRODUCTION_REPOSITORY)
    receipt, result, complete = _PRODUCTION_VALIDATE_DURABLE_CLOSURE(
        output, _PRODUCTION_CANONICALIZE_PRIMARY,
        _PRODUCTION_VALIDATE_REPLAY, expected_context=None,
        include_complete=True)
    current_bindings = [
        _PRODUCTION_FILE_BINDING(
            _PRODUCTION_REPOSITORY, result["body"]["exact_commit"], relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]
    if current_bindings != result["body"]["execution_binding"]["source_files"]:
        _reject("singleton level-5 durable source binding is not current")
    return {
        "level": _PRODUCTION_LEVEL,
        "canonical_primary_path": output / _PRODUCTION_PRIMARY_FILE,
        "canonical_primary_sha256": receipt["body"]["artifacts"]
            [_PRODUCTION_PRIMARY_FILE]["sha256"],
        "receipt_id": receipt["receipt_id"],
        "result_id": result["result_id"],
        "complete_id": complete["complete_id"],
        "construction_artifact_prerequisite_only": True,
        "path_differential_qualified": False,
        "serialized_authority": False,
    }


def _argument_parser() -> argparse.ArgumentParser:
    parser = _PRODUCTION_ARGPARSE_ARGUMENT_PARSER(description=__doc__)
    parser.add_argument(
        "--run-real-a1-level5-construction-freeze", action="store_true")
    parser.add_argument("--repo", default=str(_PRODUCTION_REPOSITORY))
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser


_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_SHA256 = FAMILY._PRODUCTION_SHA256
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_ARGPARSE_ARGUMENT_PARSER = argparse.ArgumentParser
_PRODUCTION_PATH_READ_TEXT = Path.read_text
_PRODUCTION_PATH_READ_BYTES = Path.read_bytes
_PRODUCTION_PATH_MKDIR = FAMILY._PRODUCTION_PATH_MKDIR
_PRODUCTION_PATH_UNLINK = FAMILY._PRODUCTION_PATH_UNLINK
_PRODUCTION_PATH_IS_FILE = FAMILY._PRODUCTION_PATH_IS_FILE
_PRODUCTION_PATH_IS_DIR = FAMILY._PRODUCTION_PATH_IS_DIR
_PRODUCTION_OS_PATH_LEXISTS = FAMILY._PRODUCTION_OS_PATH_LEXISTS
_PRODUCTION_OS_ENVIRON = os.environ

_PRODUCTION_FAMILY_REQUIRE_CALLPOINTS = FAMILY._PRODUCTION_PUBLIC_GUARD
_PRODUCTION_FAMILY_FILE_BINDING = FAMILY._PRODUCTION_FILE_BINDING
_PRODUCTION_FAMILY_REQUIRE_COMMIT = FAMILY._PRODUCTION_REQUIRE_COMMIT
_PRODUCTION_RUNTIME_BINDING = FAMILY._PRODUCTION_RUNTIME_BINDING
_PRODUCTION_PYTHON_DEPENDENCIES_BINDING = (
    FAMILY._PRODUCTION_PYTHON_DEPENDENCIES_BINDING)
_PRODUCTION_OBSERVE_LIVE_JULIA = FAMILY._PRODUCTION_OBSERVE_LIVE_JULIA
_PRODUCTION_REQUIRE_SAME_RUNTIME = FAMILY._PRODUCTION_REQUIRE_SAME_RUNTIME
_PRODUCTION_FAMILY_PUBLIC_RUNTIME = FAMILY._PRODUCTION_PUBLIC_RUNTIME
_PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT = (
    FAMILY._PRODUCTION_REQUIRE_FRESH_OUTPUT)
_PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT = (
    FAMILY._PRODUCTION_REQUIRE_EXISTING_OUTPUT)
_PRODUCTION_FAMILY_REQUIRE_DISJOINT = FAMILY._PRODUCTION_REQUIRE_DISJOINT
_PRODUCTION_RUN_JULIA = FAMILY._PRODUCTION_RUN_JULIA
_PRODUCTION_CANONICALIZE_PRIMARY = FAMILY._PRODUCTION_CANONICALIZE_PRIMARY
_PRODUCTION_VALIDATE_REPLAY = FAMILY._PRODUCTION_VALIDATE_REPLAY
_PRODUCTION_REPLAY_COMMAND = FAMILY._PRODUCTION_REPLAY_COMMAND
_PRODUCTION_FILE_DIGEST = FAMILY._PRODUCTION_FILE_DIGEST
_PRODUCTION_FSYNC_DIRECTORY = FAMILY._PRODUCTION_FSYNC_DIRECTORY
_PRODUCTION_ATOMIC_JSON = FAMILY._PRODUCTION_ATOMIC_JSON
_PRODUCTION_PUBLISH_EXISTING_FILE = FAMILY._PRODUCTION_PUBLISH_EXISTING_FILE
_PRODUCTION_SYNC_REGULAR_FILE = FAMILY._PRODUCTION_SYNC_REGULAR_FILE
_PRODUCTION_LOAD_JSON = FAMILY._PRODUCTION_LOAD_JSON
_PRODUCTION_OS_LISTDIR = FAMILY._PRODUCTION_OS_LISTDIR
_PRODUCTION_REQUIRE_CONTAINED_FILE = FAMILY._PRODUCTION_REQUIRE_CONTAINED_FILE

_PRODUCTION_LEVEL = LEVEL
_PRODUCTION_EXPECTED_COUNTS = EXPECTED_COUNTS
_PRODUCTION_RESULT_SCHEMA = RESULT_SCHEMA
_PRODUCTION_RECEIPT_SCHEMA = RECEIPT_SCHEMA
_PRODUCTION_COMPLETE_SCHEMA = COMPLETE_SCHEMA
_PRODUCTION_ATTEMPT_SCHEMA = ATTEMPT_SCHEMA
_PRODUCTION_FAILURE_SCHEMA = FAILURE_SCHEMA
_PRODUCTION_MODE = MODE
_PRODUCTION_PRIMARY_RAW_FILE = PRIMARY_RAW_FILE
_PRODUCTION_PRIMARY_FILE = PRIMARY_FILE
_PRODUCTION_PRIMARY_STDERR_FILE = PRIMARY_STDERR_FILE
_PRODUCTION_REPLAY_FILE = REPLAY_FILE
_PRODUCTION_REPLAY_STDERR_FILE = REPLAY_STDERR_FILE
_PRODUCTION_RECEIPT_FILE = RECEIPT_FILE
_PRODUCTION_RESULT_FILE = RESULT_FILE
_PRODUCTION_ATTEMPT_FILE = ATTEMPT_FILE
_PRODUCTION_FAILURE_FILE = FAILURE_FILE
_PRODUCTION_COMPLETE_FILE = COMPLETE_FILE
_PRODUCTION_ARTIFACT_FILES = _ARTIFACT_FILES
_PRODUCTION_PRE_RECEIPT_FILES = _PRE_RECEIPT_FILES
_PRODUCTION_PRE_COMPLETE_FILES = _PRE_COMPLETE_FILES
_PRODUCTION_FINAL_FILES = _FINAL_FILES
_PRODUCTION_FALSE_AUTHORITIES = _FALSE_AUTHORITIES
_PRODUCTION_STAGES = _STAGES
_PRODUCTION_REPOSITORY = REPO
_PRODUCTION_SCHEMA_PATH = SCHEMA_PATH
_PRODUCTION_PRIMARY_SCRIPT = PRIMARY_SCRIPT
_PRODUCTION_REPLAY_ADAPTER = REPLAY_ADAPTER
_PRODUCTION_PROJECT = PROJECT
_PRODUCTION_SOURCE_FILES = _SOURCE_FILES
_PRODUCTION_HEX40 = _HEX40

_PRODUCTION_REJECT = _reject
_PRODUCTION_NOOP_STAGE = _noop_stage
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_DOCUMENT_ID = _document_id
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_SCHEMA = _validate_schema
_PRODUCTION_FILE_BINDING = _file_binding
_PRODUCTION_REQUIRE_COMMIT = _require_clean_detached_commit
_PRODUCTION_RUNTIME_PROFILE = _runtime_profile
_PRODUCTION_PREPARE_CONTEXT = _prepare_context
_PRODUCTION_FINISH_CONTEXT = _finish_context
_PRODUCTION_REQUIRE_FRESH_OUTPUT = _require_fresh_output
_PRODUCTION_ARTIFACT_REFERENCE = _artifact_reference
_PRODUCTION_REQUIRE_EXACT_TOPOLOGY = _require_exact_topology
_PRODUCTION_VALIDATE_PRIMARY_AND_REPLAY = _validate_primary_and_replay
_PRODUCTION_VALIDATE_DURABLE_ARTIFACTS = _validate_durable_artifacts
_PRODUCTION_DOCUMENT_REFERENCE = _document_reference
_PRODUCTION_VALIDATE_DOCUMENT_ID = _validate_document_id
_PRODUCTION_VALIDATE_DURABLE_CLOSURE = _validate_durable_closure
_PRODUCTION_ATTEMPT_DOCUMENT = _attempt_document
_PRODUCTION_RECEIPT_DOCUMENT = _receipt_document
_PRODUCTION_RESULT_DOCUMENT = _result_document
_PRODUCTION_COMPLETE_DOCUMENT = _complete_document
_PRODUCTION_FAILURE_DOCUMENT = _failure_document
_PRODUCTION_EXECUTE_PREPARED = _execute_prepared
_PRODUCTION_EXECUTE_REAL_CORE = _execute_real_core
_PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT_CORE = (
    _reopen_construction_artifact_core)
_PRODUCTION_ARGUMENT_PARSER = _argument_parser


_LOCAL_CALLPOINT_PAIRS = (
    ("_reject", "_PRODUCTION_REJECT"),
    ("_noop_stage", "_PRODUCTION_NOOP_STAGE"),
    ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
    ("_document_id", "_PRODUCTION_DOCUMENT_ID"),
    ("_schema_validator", "_PRODUCTION_SCHEMA_VALIDATOR"),
    ("_validate_schema", "_PRODUCTION_VALIDATE_SCHEMA"),
    ("_file_binding", "_PRODUCTION_FILE_BINDING"),
    ("_require_clean_detached_commit", "_PRODUCTION_REQUIRE_COMMIT"),
    ("_runtime_profile", "_PRODUCTION_RUNTIME_PROFILE"),
    ("_prepare_context", "_PRODUCTION_PREPARE_CONTEXT"),
    ("_finish_context", "_PRODUCTION_FINISH_CONTEXT"),
    ("_require_fresh_output", "_PRODUCTION_REQUIRE_FRESH_OUTPUT"),
    ("_artifact_reference", "_PRODUCTION_ARTIFACT_REFERENCE"),
    ("_require_exact_topology", "_PRODUCTION_REQUIRE_EXACT_TOPOLOGY"),
    ("_validate_primary_and_replay",
     "_PRODUCTION_VALIDATE_PRIMARY_AND_REPLAY"),
    ("_validate_durable_artifacts",
     "_PRODUCTION_VALIDATE_DURABLE_ARTIFACTS"),
    ("_document_reference", "_PRODUCTION_DOCUMENT_REFERENCE"),
    ("_validate_document_id", "_PRODUCTION_VALIDATE_DOCUMENT_ID"),
    ("_validate_durable_closure",
     "_PRODUCTION_VALIDATE_DURABLE_CLOSURE"),
    ("_attempt_document", "_PRODUCTION_ATTEMPT_DOCUMENT"),
    ("_receipt_document", "_PRODUCTION_RECEIPT_DOCUMENT"),
    ("_result_document", "_PRODUCTION_RESULT_DOCUMENT"),
    ("_complete_document", "_PRODUCTION_COMPLETE_DOCUMENT"),
    ("_failure_document", "_PRODUCTION_FAILURE_DOCUMENT"),
    ("_execute_prepared", "_PRODUCTION_EXECUTE_PREPARED"),
    ("_execute_real_core", "_PRODUCTION_EXECUTE_REAL_CORE"),
    ("_reopen_construction_artifact_core",
     "_PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT_CORE"),
    ("_argument_parser", "_PRODUCTION_ARGUMENT_PARSER"),
)

_FAMILY_ALIAS_PAIRS = (
    ("_PRODUCTION_PUBLIC_GUARD",
     "_PRODUCTION_FAMILY_REQUIRE_CALLPOINTS"),
    ("_PRODUCTION_SHA256", "_PRODUCTION_SHA256"),
    ("_PRODUCTION_FILE_BINDING", "_PRODUCTION_FAMILY_FILE_BINDING"),
    ("_PRODUCTION_REQUIRE_COMMIT", "_PRODUCTION_FAMILY_REQUIRE_COMMIT"),
    ("_PRODUCTION_RUNTIME_BINDING", "_PRODUCTION_RUNTIME_BINDING"),
    ("_PRODUCTION_PYTHON_DEPENDENCIES_BINDING",
     "_PRODUCTION_PYTHON_DEPENDENCIES_BINDING"),
    ("_PRODUCTION_OBSERVE_LIVE_JULIA", "_PRODUCTION_OBSERVE_LIVE_JULIA"),
    ("_PRODUCTION_REQUIRE_SAME_RUNTIME", "_PRODUCTION_REQUIRE_SAME_RUNTIME"),
    ("_PRODUCTION_PUBLIC_RUNTIME", "_PRODUCTION_FAMILY_PUBLIC_RUNTIME"),
    ("_PRODUCTION_REQUIRE_FRESH_OUTPUT",
     "_PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT"),
    ("_PRODUCTION_REQUIRE_EXISTING_OUTPUT",
     "_PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT"),
    ("_PRODUCTION_REQUIRE_DISJOINT",
     "_PRODUCTION_FAMILY_REQUIRE_DISJOINT"),
    ("_PRODUCTION_RUN_JULIA", "_PRODUCTION_RUN_JULIA"),
    ("_PRODUCTION_CANONICALIZE_PRIMARY",
     "_PRODUCTION_CANONICALIZE_PRIMARY"),
    ("_PRODUCTION_VALIDATE_REPLAY", "_PRODUCTION_VALIDATE_REPLAY"),
    ("_PRODUCTION_REPLAY_COMMAND", "_PRODUCTION_REPLAY_COMMAND"),
    ("_PRODUCTION_FILE_DIGEST", "_PRODUCTION_FILE_DIGEST"),
    ("_PRODUCTION_FSYNC_DIRECTORY", "_PRODUCTION_FSYNC_DIRECTORY"),
    ("_PRODUCTION_ATOMIC_JSON", "_PRODUCTION_ATOMIC_JSON"),
    ("_PRODUCTION_PUBLISH_EXISTING_FILE",
     "_PRODUCTION_PUBLISH_EXISTING_FILE"),
    ("_PRODUCTION_SYNC_REGULAR_FILE",
     "_PRODUCTION_SYNC_REGULAR_FILE"),
    ("_PRODUCTION_LOAD_JSON", "_PRODUCTION_LOAD_JSON"),
    ("_PRODUCTION_PATH_MKDIR", "_PRODUCTION_PATH_MKDIR"),
    ("_PRODUCTION_PATH_UNLINK", "_PRODUCTION_PATH_UNLINK"),
    ("_PRODUCTION_PATH_IS_FILE", "_PRODUCTION_PATH_IS_FILE"),
    ("_PRODUCTION_PATH_IS_DIR", "_PRODUCTION_PATH_IS_DIR"),
    ("_PRODUCTION_OS_PATH_LEXISTS", "_PRODUCTION_OS_PATH_LEXISTS"),
    ("_PRODUCTION_OS_LISTDIR", "_PRODUCTION_OS_LISTDIR"),
    ("_PRODUCTION_REQUIRE_CONTAINED_FILE",
     "_PRODUCTION_REQUIRE_CONTAINED_FILE"),
)


def _make_public_guard():
    frozen_locals = tuple(
        (direct, alias, globals()[direct], globals()[alias])
        for direct, alias in _LOCAL_CALLPOINT_PAIRS)
    frozen_defaults = tuple(
        (function, function.__defaults__, function.__kwdefaults__,
         () if function.__kwdefaults__ is None else tuple(sorted(
             function.__kwdefaults__.items())))
        for function in dict.fromkeys(
            expected_direct for _, _, expected_direct, _ in frozen_locals))
    frozen_family_aliases = tuple(
        (direct, alias, getattr(FAMILY, direct), globals()[alias])
        for direct, alias in _FAMILY_ALIAS_PAIRS)
    frozen_externals = (
        (CI, "canonical_bytes", CI.canonical_bytes,
         "_PRODUCTION_CANONICAL_BYTES", _PRODUCTION_CANONICAL_BYTES),
        (CI, "loads_exact_json", CI.loads_exact_json,
         "_PRODUCTION_LOADS_EXACT_JSON", _PRODUCTION_LOADS_EXACT_JSON),
        (jsonschema, "Draft202012Validator",
         jsonschema.Draft202012Validator,
         "_PRODUCTION_JSONSCHEMA_VALIDATOR",
         _PRODUCTION_JSONSCHEMA_VALIDATOR),
        (argparse, "ArgumentParser", argparse.ArgumentParser,
         "_PRODUCTION_ARGPARSE_ARGUMENT_PARSER",
         _PRODUCTION_ARGPARSE_ARGUMENT_PARSER),
        (Path, "read_text", Path.read_text,
         "_PRODUCTION_PATH_READ_TEXT", _PRODUCTION_PATH_READ_TEXT),
        (Path, "read_bytes", Path.read_bytes,
         "_PRODUCTION_PATH_READ_BYTES", _PRODUCTION_PATH_READ_BYTES),
    )
    frozen_protocol = (
        LEVEL, tuple(sorted(EXPECTED_COUNTS.items())),
        RESULT_SCHEMA, RECEIPT_SCHEMA, COMPLETE_SCHEMA,
        ATTEMPT_SCHEMA, FAILURE_SCHEMA, MODE,
        PRIMARY_RAW_FILE, PRIMARY_FILE, PRIMARY_STDERR_FILE,
        REPLAY_FILE, REPLAY_STDERR_FILE, RECEIPT_FILE, RESULT_FILE,
        ATTEMPT_FILE, FAILURE_FILE, COMPLETE_FILE,
        tuple(_SOURCE_FILES), tuple(_ARTIFACT_FILES),
        frozenset(_PRE_RECEIPT_FILES), frozenset(_PRE_COMPLETE_FILES),
        frozenset(_FINAL_FILES), tuple(_FAMILY_ALIAS_PAIRS),
        tuple(_FALSE_AUTHORITIES), tuple(_STAGES),
        REPO, SCHEMA_PATH, PRIMARY_SCRIPT, REPLAY_ADAPTER, PROJECT,
        _HEX40, _PRODUCTION_HEX40,
        _PRODUCTION_LEVEL, tuple(sorted(_PRODUCTION_EXPECTED_COUNTS.items())),
        _PRODUCTION_RESULT_SCHEMA, _PRODUCTION_RECEIPT_SCHEMA,
        _PRODUCTION_COMPLETE_SCHEMA, _PRODUCTION_ATTEMPT_SCHEMA,
        _PRODUCTION_FAILURE_SCHEMA, _PRODUCTION_MODE,
        _PRODUCTION_PRIMARY_RAW_FILE, _PRODUCTION_PRIMARY_FILE,
        _PRODUCTION_PRIMARY_STDERR_FILE, _PRODUCTION_REPLAY_FILE,
        _PRODUCTION_REPLAY_STDERR_FILE, _PRODUCTION_RECEIPT_FILE,
        _PRODUCTION_RESULT_FILE, _PRODUCTION_ATTEMPT_FILE,
        _PRODUCTION_FAILURE_FILE, _PRODUCTION_COMPLETE_FILE,
        tuple(_PRODUCTION_SOURCE_FILES), tuple(_PRODUCTION_ARTIFACT_FILES),
        frozenset(_PRODUCTION_PRE_RECEIPT_FILES),
        frozenset(_PRODUCTION_PRE_COMPLETE_FILES),
        frozenset(_PRODUCTION_FINAL_FILES),
        tuple(_PRODUCTION_FALSE_AUTHORITIES), tuple(_PRODUCTION_STAGES),
        _PRODUCTION_REPOSITORY, _PRODUCTION_SCHEMA_PATH,
        _PRODUCTION_PRIMARY_SCRIPT, _PRODUCTION_REPLAY_ADAPTER,
        _PRODUCTION_PROJECT,
    )
    frozen_family_guard = _PRODUCTION_FAMILY_REQUIRE_CALLPOINTS
    frozen_reject = _reject
    frozen_sys_executable = str(sys.executable)
    frozen_sys_path = tuple(sys.path)
    frozen_environ = os.environ

    def guard() -> None:
        if (
                str(sys.executable) != frozen_sys_executable or
                tuple(sys.path) != frozen_sys_path or
                os.environ is not frozen_environ or
                _PRODUCTION_OS_ENVIRON is not frozen_environ):
            frozen_reject("singleton level-5 active Python process changed")
        for direct, alias, expected_direct, expected_alias in frozen_locals:
            if (
                    globals().get(direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("singleton level-5 production callpoint changed")
        for function, defaults, kwdefaults, kwitems in frozen_defaults:
            if (
                    function.__defaults__ is not defaults or
                    function.__kwdefaults__ is not kwdefaults or
                    (() if function.__kwdefaults__ is None else tuple(sorted(
                        function.__kwdefaults__.items()))) != kwitems):
                frozen_reject(
                    "singleton level-5 production defaults changed")
        for direct, alias, expected_direct, expected_alias in (
                frozen_family_aliases):
            if (
                    getattr(FAMILY, direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject(
                    "singleton level-5 family callpoint changed")
        for owner, direct, expected_direct, alias, expected_alias in (
                frozen_externals):
            if (
                    getattr(owner, direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("singleton level-5 external callpoint changed")
        frozen_family_guard()
        current_protocol = (
            LEVEL, tuple(sorted(EXPECTED_COUNTS.items())),
            RESULT_SCHEMA, RECEIPT_SCHEMA, COMPLETE_SCHEMA,
            ATTEMPT_SCHEMA, FAILURE_SCHEMA, MODE,
            PRIMARY_RAW_FILE, PRIMARY_FILE, PRIMARY_STDERR_FILE,
            REPLAY_FILE, REPLAY_STDERR_FILE, RECEIPT_FILE, RESULT_FILE,
            ATTEMPT_FILE, FAILURE_FILE, COMPLETE_FILE,
            tuple(_SOURCE_FILES), tuple(_ARTIFACT_FILES),
            frozenset(_PRE_RECEIPT_FILES),
            frozenset(_PRE_COMPLETE_FILES), frozenset(_FINAL_FILES),
            tuple(_FAMILY_ALIAS_PAIRS),
            tuple(_FALSE_AUTHORITIES), tuple(_STAGES),
            REPO, SCHEMA_PATH, PRIMARY_SCRIPT, REPLAY_ADAPTER, PROJECT,
            _HEX40, _PRODUCTION_HEX40,
            _PRODUCTION_LEVEL,
            tuple(sorted(_PRODUCTION_EXPECTED_COUNTS.items())),
            _PRODUCTION_RESULT_SCHEMA, _PRODUCTION_RECEIPT_SCHEMA,
            _PRODUCTION_COMPLETE_SCHEMA, _PRODUCTION_ATTEMPT_SCHEMA,
            _PRODUCTION_FAILURE_SCHEMA, _PRODUCTION_MODE,
            _PRODUCTION_PRIMARY_RAW_FILE, _PRODUCTION_PRIMARY_FILE,
            _PRODUCTION_PRIMARY_STDERR_FILE, _PRODUCTION_REPLAY_FILE,
            _PRODUCTION_REPLAY_STDERR_FILE, _PRODUCTION_RECEIPT_FILE,
            _PRODUCTION_RESULT_FILE, _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_FAILURE_FILE, _PRODUCTION_COMPLETE_FILE,
            tuple(_PRODUCTION_SOURCE_FILES),
            tuple(_PRODUCTION_ARTIFACT_FILES),
            frozenset(_PRODUCTION_PRE_RECEIPT_FILES),
            frozenset(_PRODUCTION_PRE_COMPLETE_FILES),
            frozenset(_PRODUCTION_FINAL_FILES),
            tuple(_PRODUCTION_FALSE_AUTHORITIES),
            tuple(_PRODUCTION_STAGES), _PRODUCTION_REPOSITORY,
            _PRODUCTION_SCHEMA_PATH, _PRODUCTION_PRIMARY_SCRIPT,
            _PRODUCTION_REPLAY_ADAPTER, _PRODUCTION_PROJECT,
        )
        if current_protocol != frozen_protocol:
            frozen_reject("singleton level-5 production protocol changed")

    return guard


_PUBLIC_GUARD = _make_public_guard()
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD


def _bind_require_callpoints(guard, reject):
    def require_callpoints() -> None:
        guard()
        if (
                globals().get("_PUBLIC_GUARD") is not guard or
                globals().get("_PRODUCTION_PUBLIC_GUARD") is not guard or
                globals().get("_require_callpoints") is not
                    require_callpoints or
                globals().get("_PRODUCTION_REQUIRE_CALLPOINTS") is not
                    require_callpoints):
            reject("singleton level-5 public guard route changed")

    return require_callpoints


_require_callpoints = _bind_require_callpoints(_PUBLIC_GUARD, _reject)
del _bind_require_callpoints
_PRODUCTION_REQUIRE_CALLPOINTS = _require_callpoints


def _bind_public_routes(guard, reject, execute_core, reopen_core):
    def guarded_execute_real(**arguments):
        guard()
        if (
                globals().get("_PUBLIC_GUARD") is not guard or
                globals().get("_PRODUCTION_PUBLIC_GUARD") is not guard or
                globals().get("execute_real") is not guarded_execute_real or
                globals().get("_PRODUCTION_EXECUTE_REAL") is not
                    guarded_execute_real):
            reject("singleton level-5 public execute route changed")
        return execute_core(**arguments)

    def guarded_reopen_construction_artifact(output_dir):
        guard()
        if (
                globals().get("_PUBLIC_GUARD") is not guard or
                globals().get("_PRODUCTION_PUBLIC_GUARD") is not guard or
                globals().get("reopen_construction_artifact") is not
                    guarded_reopen_construction_artifact or
                globals().get(
                    "_PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT") is not
                    guarded_reopen_construction_artifact):
            reject("singleton level-5 public reopen route changed")
        return reopen_core(output_dir)

    return guarded_execute_real, guarded_reopen_construction_artifact


execute_real, reopen_construction_artifact = _bind_public_routes(
    _PUBLIC_GUARD, _reject, _PRODUCTION_EXECUTE_REAL_CORE,
    _PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT_CORE)
del _bind_public_routes
_PRODUCTION_EXECUTE_REAL = execute_real
_PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT = reopen_construction_artifact


def _bind_public_main(guard, reject, parser_factory, execute_route):
    def guarded_main(*arguments) -> int:
        guard()
        if (
                globals().get("_PUBLIC_GUARD") is not guard or
                globals().get("_PRODUCTION_PUBLIC_GUARD") is not guard or
                globals().get("main") is not guarded_main or
                globals().get("_PRODUCTION_MAIN") is not guarded_main):
            reject("singleton level-5 public CLI route changed")
        if len(arguments) > 1:
            raise TypeError("main accepts at most one argv argument")
        argv = None if not arguments else arguments[0]
        parser = parser_factory()
        parsed = parser.parse_args(argv)
        if not parsed.run_real_a1_level5_construction_freeze:
            parser.error(
                "singleton level-5 construction freeze is default-unrun")
        result = execute_route(
            repo=parsed.repo, expected_commit=parsed.expected_commit,
            output_dir=parsed.output_dir)
        print(
            "symmetry_a1_level5_construction_freeze=PASS "
            "level=5 N=56 F=633 R=45 primary=1 replay=1 verifier=1 "
            "construction_prerequisite=true "
            "path_differential_qualified=false "
            "serialized_authority=false result_id=%s" %
            result["result_id"])
        return 0

    return guarded_main


main = _bind_public_main(
    _PUBLIC_GUARD, _reject, _PRODUCTION_ARGUMENT_PARSER, execute_real)
del _bind_public_main
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    main()
