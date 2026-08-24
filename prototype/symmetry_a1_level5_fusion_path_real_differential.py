#!/usr/bin/env python3
"""Default-unrun real level-5 dense-versus-path differential successor.

The harness consumes one exact, already completed singleton construction,
extracts its nested exact scalar specification, and launches the committed
differential driver once.  That worker invokes the dense verifier once and the
unactivated path candidate once.  Only matching full positive proofs are
durably closed by receipt/result/COMPLETE; mismatches and identical early
rejections are retained as explicit observations without success documents.

No document produced here qualifies or activates the candidate, mints a
capability, resumes work, changes a database, or carries scientific authority.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import resource
import subprocess
import sys
import time
from typing import Any, Callable, Mapping

import jsonschema
from referencing import Registry, Resource

import canonical_identity as CI
import symmetry_a1_level5_construction_freeze as SINGLE


LEVEL = 5
MODE = "LEVEL5_SINGLE_WORKER_DENSE_PATH_EXACT_DIFFERENTIAL"
CONSTRUCTION_COMMIT = "00d0d3d90246af90f6fbd45610300705391f018f"
CONSTRUCTION_PRIMARY_SHA256 = (
    "93fe6b7662eb496e8a8c65b7c15083cb518528eadb1a4bab49253e66a524a46d")
CONSTRUCTION_RECEIPT_ID = (
    "symmetry-a1-level5-construction-receipt-sha256:"
    "5b4dc472c3f4f60cb599f493e059f2b67a9aa0f1b7d551468bc85fb6af4c3ee5")
CONSTRUCTION_RESULT_ID = (
    "symmetry-a1-level5-construction-result-sha256:"
    "c2104aaa2f4e49f1fd3b30c8ae586bebf323b432975ce102de74c85d1d39741e")
CONSTRUCTION_COMPLETE_ID = (
    "symmetry-a1-level5-construction-complete-sha256:"
    "b91264154b7fd1221edfbcbec2172c41d600497e2741715deff294cfbe5b61bf")
UPSTREAM_MODULAR_CLASS = "MTC_pseudounitary"
CONSTRUCTION_REPLAY_FILE = "independent-replay.json"
CONSTRUCTION_REPLAY_SCHEMA = (
    "symmetry-a1-levels-5-13-member-independent-replay@v1")

ATTEMPT_SCHEMA = (
    "symmetry-a1-level5-fusion-path-real-differential-attempt@v1-candidate")
RECEIPT_SCHEMA = (
    "symmetry-a1-level5-fusion-path-real-differential-receipt@v1-candidate")
RESULT_SCHEMA = (
    "symmetry-a1-level5-fusion-path-real-differential-result@v1-candidate")
MISMATCH_SCHEMA = (
    "symmetry-a1-level5-fusion-path-real-differential-mismatch@v1-candidate")
FAILURE_SCHEMA = "symmetry-a1-level5-fusion-path-real-differential-failure@v1"
COMPLETE_SCHEMA = (
    "symmetry-a1-level5-fusion-path-real-differential-complete@v1-candidate")

RAW_STDOUT_FILE = "differential-stdout.raw.json"
STDERR_FILE = "differential-stderr.log"
DIFFERENTIAL_FILE = "differential.json"
SCALAR_SPEC_FILE = "exact-scalar-spec.json"
ATTEMPT_FILE = "attempt.json"
RECEIPT_FILE = "receipt.json"
RESULT_FILE = "result.json"
MISMATCH_FILE = "MISMATCH.json"
FAILURE_FILE = "failure.json"
COMPLETE_FILE = "COMPLETE.json"

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent.resolve()
PROJECT = SINGLE.PROJECT.resolve()
DRIVER = (_HERE / "jl" /
          "symmetry_a1_fusion_path_verifier_candidate_differential.jl").resolve()
SCHEMA_PATH = (_HERE / "schemas" /
               "symmetry_a1_level5_fusion_path_real_differential_v1_"
               "candidate.schema.json").resolve()
CANDIDATE_SCHEMA_PATH = (_HERE / "schemas" /
                         "symmetry_a1_fusion_path_verifier_differential_v1_"
                         "candidate.schema.json").resolve()

_SOURCE_FILES = tuple(dict.fromkeys((
    "prototype/symmetry_a1_level5_fusion_path_real_differential.py",
    "prototype/schemas/"
    "symmetry_a1_level5_fusion_path_real_differential_v1_candidate.schema.json",
    "prototype/schemas/"
    "symmetry_a1_fusion_path_verifier_differential_v1_candidate.schema.json",
    "prototype/jl/"
    "symmetry_a1_fusion_path_verifier_candidate_differential.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/SymmetryA1FusionPathVerifierCandidate.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/campaigns/"
    "symmetry_a1_fusion_path_scheduler_qualification_v1.json",
    *SINGLE._SOURCE_FILES,
)))

_ARTIFACT_FILES = (
    SCALAR_SPEC_FILE, RAW_STDOUT_FILE, STDERR_FILE, DIFFERENTIAL_FILE)
_PRE_RECEIPT_FILES = frozenset((*_ARTIFACT_FILES, ATTEMPT_FILE))
_PRE_COMPLETE_FILES = frozenset((
    *_ARTIFACT_FILES, ATTEMPT_FILE, RECEIPT_FILE, RESULT_FILE))
_FINAL_FILES = frozenset((*_PRE_COMPLETE_FILES, COMPLETE_FILE))
_MISMATCH_FILES = frozenset((*_ARTIFACT_FILES, ATTEMPT_FILE, MISMATCH_FILE))
_FALSE_AUTHORITIES = (
    "differential_execution_authority",
    "path_differential_qualification_authority",
    "production_verifier_change_authority",
    "construction_execution_authority",
    "local_validity_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "external_database_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "product_authority",
)
_STAGES = (
    "OUTPUT_CREATE",
    "ATTEMPT_OUTPUT_CREATED",
    "INPUT_PREFLIGHT",
    "WORKER_LAUNCH",
    "RAW_PUBLISH",
    "DIFFERENTIAL_PUBLISH",
    "FINISH_CONTEXT",
    "RECEIPT_PUBLISH",
    "RESULT_PUBLISH",
    "COMPLETE_PUBLISH",
)

_CONSTRUCTION_INPUT = {
    "construction_commit": CONSTRUCTION_COMMIT,
    "level": 5,
    "canonical_primary": {
        "relative_name": "primary-output.json",
        "byte_count": 51346,
        "sha256": CONSTRUCTION_PRIMARY_SHA256,
    },
    "receipt": {
        "relative_name": "receipt.json",
        "byte_count": 2212,
        "sha256": (
            "747e14b478d7827e5ce7a0e6871da27014e1adf171520d08129490849811ca5a"),
        "document_id": CONSTRUCTION_RECEIPT_ID,
    },
    "result": {
        "relative_name": "result.json",
        "byte_count": 7091,
        "sha256": (
            "6ae537c3d37b9584a2986e84f76173b553de3cdf84004d861597368139532050"),
        "document_id": CONSTRUCTION_RESULT_ID,
    },
    "complete": {
        "relative_name": "COMPLETE.json",
        "byte_count": 894,
        "sha256": (
            "c5d34e94008d83534f112944f7f61d7d26e15310e0201b99a6f670890ae07b3c"),
        "document_id": CONSTRUCTION_COMPLETE_ID,
    },
    "canonical_scalar_spec": {
        "relative_name": SCALAR_SPEC_FILE,
        "byte_count": 50685,
        "sha256": (
            "657adc8bf372b6b9dbb05c958e838463ec8fc3a6e895f89eec5c4136f22302e7"),
    },
    "scalar_spec_source": "primary-output.json#/spec",
    "upstream_modular_class": UPSTREAM_MODULAR_CLASS,
    "public_durable_reopen_passed": True,
    "path_differential_qualified": False,
    "serialized_authority": False,
}


class A1Level5FusionPathDifferentialRejected(RuntimeError):
    """The exact successor boundary or durable closure was violated."""


class A1Level5FusionPathDifferentialMismatch(
        A1Level5FusionPathDifferentialRejected):
    """A schema-valid dense/path mismatch was retained without COMPLETE."""


def _reject(message: str) -> None:
    raise A1Level5FusionPathDifferentialRejected(message)


def _copy_exact(value: Any) -> Any:
    return _PRODUCTION_LOADS_EXACT_JSON(
        _PRODUCTION_CANONICAL_BYTES(value).decode("utf-8"))


def _document_id(prefix: str, domain: bytes, body: Mapping[str, Any]) -> str:
    return prefix + _PRODUCTION_SHA256(
        domain + _PRODUCTION_CANONICAL_BYTES(body))


def _validators() -> tuple[
        jsonschema.Draft202012Validator,
        jsonschema.Draft202012Validator]:
    try:
        envelope = _PRODUCTION_LOADS_EXACT_JSON(
            _PRODUCTION_PATH_READ_TEXT(
                _PRODUCTION_SCHEMA_PATH, encoding="utf-8"))
        candidate = _PRODUCTION_LOADS_EXACT_JSON(
            _PRODUCTION_PATH_READ_TEXT(
                _PRODUCTION_CANDIDATE_SCHEMA_PATH, encoding="utf-8"))
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(envelope)
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(candidate)
        resource = _PRODUCTION_RESOURCE_FROM_CONTENTS(candidate)
        registry = _PRODUCTION_REGISTRY().with_resource(
            candidate["$id"], resource)
        return (
            _PRODUCTION_JSONSCHEMA_VALIDATOR(envelope, registry=registry),
            _PRODUCTION_JSONSCHEMA_VALIDATOR(candidate),
        )
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise A1Level5FusionPathDifferentialRejected(
            "level-5 differential schemas are unavailable or invalid") from exc


def _validate_envelope(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _PRODUCTION_VALIDATORS()[0].validate(exact)
    except jsonschema.ValidationError as exc:
        raise A1Level5FusionPathDifferentialRejected(
            "level-5 differential envelope fails its strict schema") from exc
    return exact


def _validate_candidate(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _PRODUCTION_VALIDATORS()[1].validate(exact)
    except jsonschema.ValidationError as exc:
        raise A1Level5FusionPathDifferentialRejected(
            "dense/path worker output fails the existing candidate schema") from exc
    return exact


def _artifact_reference(path: Path) -> dict[str, Any]:
    byte_count, digest = _PRODUCTION_FILE_DIGEST(path)
    return {
        "relative_name": path.name,
        "byte_count": byte_count,
        "sha256": digest,
    }


def _document_reference(
        path: Path, document_id: str) -> dict[str, Any]:
    return {**_PRODUCTION_ARTIFACT_REFERENCE(path),
            "document_id": document_id}


def _extract_construction_scalar_spec(primary: Path) -> dict[str, Any]:
    wrapper = _PRODUCTION_LOAD_JSON(primary, canonical=True)
    if (
            wrapper.get("schema") != "symmetry-a1-s1-primary-output@v1" or
            wrapper.get("level") != _PRODUCTION_LEVEL or
            wrapper.get("qfactorial_index_max") != 11 or
            wrapper.get("coverage") != {
                "emitted_all_nonunit_F_key_count": 633,
                "emitted_all_nonunit_R_key_count": 45,
                "fusion_nonzero_row_count": 56,
                "required_all_nonunit_F_key_count": 633,
                "required_all_nonunit_R_key_count": 45,
            } or
            wrapper.get("producer_checks") != {
                "complete_allowed_nonunit_F_key_universe": True,
                "complete_allowed_nonunit_R_key_universe": True,
                "exact_level_fusion_rule": True,
                "pentagon_or_hexagon_authority_claimed": False,
                "positive_qfactorials_fix_square_root_gauge": True,
            }):
        _reject("construction canonical primary scalar wrapper changed")
    spec = wrapper.get("spec")
    if (
            not isinstance(spec, Mapping) or
            spec.get("schema") != "spec@v3" or
            spec.get("indexing") != "scalar@v1" or
            spec.get("multiplicity_free") is not True or
            spec.get("cat") != "A1-level-5-positive-q6j-gauge" or
            spec.get("unit") != "0" or
            spec.get("unrecognised") != [] or
            not isinstance(spec.get("labels"), list) or
            len(spec["labels"]) != 6 or
            not isinstance(spec.get("N"), list) or
            len(spec["N"]) != 56 or
            not isinstance(spec.get("F"), Mapping) or
            len(spec["F"]) != 633 or
            not isinstance(spec.get("R"), Mapping) or
            len(spec["R"]) != 45):
        _reject("construction nested exact scalar specification changed")
    exact = _PRODUCTION_COPY_EXACT(spec)
    payload = _PRODUCTION_CANONICAL_BYTES(exact) + b"\n"
    scalar_reference = {
        "relative_name": _PRODUCTION_SCALAR_SPEC_FILE,
        "byte_count": len(payload),
        "sha256": _PRODUCTION_SHA256(payload),
    }
    if scalar_reference != _PRODUCTION_CONSTRUCTION_INPUT[
            "canonical_scalar_spec"]:
        _reject("construction nested scalar exact-byte identity changed")

    replay_path = _PRODUCTION_REQUIRE_CONTAINED_FILE(
        primary.parent, _PRODUCTION_CONSTRUCTION_REPLAY_FILE,
        "level-5 differential construction replay")
    replay = _PRODUCTION_LOAD_JSON(replay_path, canonical=True)
    if replay != {
            "all_nonunit_F_key_count": 633,
            "all_nonunit_R_key_count": 45,
            "both_hexagons_passed": True,
            "categorical_rank": 6,
            "family_member_identity_constructed": False,
            "fusion_nonzero_row_count": 56,
            "general_closed_object_verifier_invocation_count": 1,
            "independent_formula_reconstruction_passed": True,
            "level": 5,
            "modular_class": _PRODUCTION_UPSTREAM_MODULAR_CLASS,
            "pentagon_passed": True,
            "primary_full_table_compared": True,
            "release_identity_consumed": False,
            "schema": _PRODUCTION_CONSTRUCTION_REPLAY_SCHEMA,
            "serialized_result_product_authority": False,
            "serialized_result_release_authority": False,
            "serialized_result_scientific_authority": False,
            }:
        _reject("construction independent replay modular result changed")
    return exact


def _validate_scalar_spec_artifact(
        path: Path, expected_spec: Mapping[str, Any],
        expected_reference: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_LOAD_JSON(path, canonical=True)
    if (
            exact != expected_spec or
            _PRODUCTION_CANONICAL_BYTES(exact) + b"\n" !=
                _PRODUCTION_PATH_READ_BYTES(path) or
            _PRODUCTION_ARTIFACT_REFERENCE(path) != expected_reference):
        _reject("persisted exact scalar specification changed")
    return exact


def _exact_equality_observed(differential: Mapping[str, Any]) -> bool:
    return (
        differential["dense_and_path_verdicts_exactly_equal"] is True and
        differential["first_failure_coordinate_and_message_equal"] is True and
        differential["dense"] == differential["path_candidate"] and
        differential["dense_first_equation_failure"] ==
            differential["path_first_equation_failure"])


def _positive_success_gate(
        differential: Mapping[str, Any], upstream_modular_class: str) -> bool:
    if (
            upstream_modular_class != _PRODUCTION_UPSTREAM_MODULAR_CLASS or
            not _PRODUCTION_EXACT_EQUALITY_OBSERVED(differential) or
            differential["dense_first_equation_failure"] is not None or
            differential["path_first_equation_failure"] is not None):
        return False
    dense = differential["dense"]
    path = differential["path_candidate"]
    return (
        dense["fusion"]["status"] == "PROVED" and
        path["fusion"]["status"] == "PROVED" and
        isinstance(dense["braided"], Mapping) and
        dense["braided"].get("status") == "PROVED" and
        isinstance(path["braided"], Mapping) and
        path["braided"].get("status") == "PROVED" and
        isinstance(dense["classification"], Mapping) and
        dense["classification"].get("status") == upstream_modular_class and
        isinstance(path["classification"], Mapping) and
        path["classification"].get("status") == upstream_modular_class)


def _validate_construction_input(
        construction_output_dir: str | Path
        ) -> tuple[Path, dict[str, Any], dict[str, Any]]:
    reopened = _PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT(
        construction_output_dir)
    expected_public = {
        "level": _PRODUCTION_LEVEL,
        "canonical_primary_sha256": _PRODUCTION_CONSTRUCTION_PRIMARY_SHA256,
        "receipt_id": _PRODUCTION_CONSTRUCTION_RECEIPT_ID,
        "result_id": _PRODUCTION_CONSTRUCTION_RESULT_ID,
        "complete_id": _PRODUCTION_CONSTRUCTION_COMPLETE_ID,
        "construction_artifact_prerequisite_only": True,
        "path_differential_qualified": False,
        "serialized_authority": False,
    }
    if (
            not isinstance(reopened, Mapping) or
            {key: reopened.get(key) for key in expected_public} !=
                expected_public):
        _reject("construction public durable reopen identity changed")
    primary = reopened.get("canonical_primary_path")
    if not isinstance(primary, Path):
        _reject("construction reopen did not return its canonical primary")
    construction = primary.parent
    names = {
        "canonical_primary": "primary-output.json",
        "receipt": "receipt.json",
        "result": "result.json",
        "complete": "COMPLETE.json",
    }
    actual: dict[str, dict[str, Any]] = {}
    for role, name in names.items():
        path = _PRODUCTION_REQUIRE_CONTAINED_FILE(
            construction, name, "level-5 differential construction input")
        actual[role] = _PRODUCTION_ARTIFACT_REFERENCE(path)
    for role in ("receipt", "result", "complete"):
        key = role + "_id"
        document = _PRODUCTION_LOAD_JSON(
            construction / names[role], canonical=True)
        id_field = role + "_id"
        if document.get(id_field) != reopened[key]:
            _reject("construction durable document identity changed")
        actual[role]["document_id"] = document[id_field]
    binding = _PRODUCTION_COPY_EXACT(_PRODUCTION_CONSTRUCTION_INPUT)
    for role in names:
        if actual[role] != binding[role]:
            _reject("construction exact-byte binding changed")
    if primary != construction / names["canonical_primary"]:
        _reject("construction canonical primary route changed")
    scalar_spec = _PRODUCTION_EXTRACT_CONSTRUCTION_SCALAR_SPEC(primary)
    return primary, binding, scalar_spec


def _prepare_context(
        *, repo: str | Path, expected_commit: str,
        construction_output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    env = dict(_PRODUCTION_OS_ENVIRON if environment is None else environment)
    root, _ = _PRODUCTION_FAMILY_REQUIRE_COMMIT(repo, expected_commit)
    if root != _PRODUCTION_REPOSITORY:
        _reject("differential repository binding changed")
    bindings = [
        _PRODUCTION_FAMILY_FILE_BINDING(root, expected_commit, relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]
    runtime = _PRODUCTION_RUNTIME_BINDING(env, root)
    dependencies = _PRODUCTION_PYTHON_DEPENDENCIES_BINDING()
    runtime["_python_dependencies"] = dependencies
    observed = _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root)
    runtime["_effective_julia"] = observed
    primary, construction_input, scalar_spec = (
        _PRODUCTION_VALIDATE_CONSTRUCTION_INPUT(construction_output_dir))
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
        "construction_output_argument": construction_output_dir,
        "construction_primary": primary,
        "construction_input": construction_input,
        "construction_scalar_spec": scalar_spec,
    }


def _finish_context(context: Mapping[str, Any]) -> None:
    root = context["root"]
    runtime = context["runtime"]
    _PRODUCTION_REQUIRE_SAME_RUNTIME(
        runtime, context["environment"], root)
    if (_PRODUCTION_PYTHON_DEPENDENCIES_BINDING() !=
            context["python_dependencies_before"]):
        _reject("differential Python dependency runtime changed")
    if (_PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root) !=
            context["runtime_before"]):
        _reject("differential live Julia runtime changed")
    end_root, _ = _PRODUCTION_FAMILY_REQUIRE_COMMIT(
        context["repo_argument"], context["expected_commit"])
    end_bindings = [
        _PRODUCTION_FAMILY_FILE_BINDING(
            end_root, context["expected_commit"], relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]
    if end_root != root or end_bindings != context["source_bindings"]:
        _reject("differential source closure changed during execution")
    primary, construction_input, scalar_spec = (
        _PRODUCTION_VALIDATE_CONSTRUCTION_INPUT(
            context["construction_output_argument"]))
    if (
            primary != context["construction_primary"] or
            construction_input != context["construction_input"] or
            scalar_spec != context["construction_scalar_spec"]):
        _reject("construction input changed during differential execution")
    if _PRODUCTION_RUNTIME_PROFILE(runtime) != context["runtime_profile"]:
        _reject("differential runtime profile changed during execution")


def _run_worker(
        command: list[str], stdout_path: Path, stderr_path: Path,
        environment: Mapping[str, str]) -> dict[str, int]:
    started_wall = _PRODUCTION_PERF_COUNTER_NS()
    started_cpu = _PRODUCTION_GETRUSAGE(_PRODUCTION_RUSAGE_CHILDREN)
    try:
        stdout_descriptor = _PRODUCTION_OS_OPEN(
            stdout_path, _PRODUCTION_OS_O_WRONLY | _PRODUCTION_OS_O_CREAT |
            _PRODUCTION_OS_O_EXCL, 0o600)
        stderr_descriptor = _PRODUCTION_OS_OPEN(
            stderr_path, _PRODUCTION_OS_O_WRONLY | _PRODUCTION_OS_O_CREAT |
            _PRODUCTION_OS_O_EXCL, 0o600)
        with (
                _PRODUCTION_OS_FDOPEN(stdout_descriptor, "wb") as stdout,
                _PRODUCTION_OS_FDOPEN(stderr_descriptor, "wb") as stderr):
            completed = _PRODUCTION_SUBPROCESS_RUN(
                command, cwd=_PRODUCTION_REPOSITORY,
                env=dict(environment), stdin=_PRODUCTION_DEVNULL,
                stdout=stdout, stderr=stderr, check=False)
    except OSError as exc:
        raise A1Level5FusionPathDifferentialRejected(
            "level-5 differential worker could not be launched") from exc
    ended_cpu = _PRODUCTION_GETRUSAGE(_PRODUCTION_RUSAGE_CHILDREN)
    return {
        "wall_nanoseconds": _PRODUCTION_PERF_COUNTER_NS() - started_wall,
        "user_cpu_microseconds": int(
            (ended_cpu.ru_utime - started_cpu.ru_utime) * 1_000_000),
        "system_cpu_microseconds": int(
            (ended_cpu.ru_stime - started_cpu.ru_stime) * 1_000_000),
        "max_rss_native_units_after": int(ended_cpu.ru_maxrss),
        "returncode": completed.returncode,
    }


def _validate_observation(
        output: Path, paths: Mapping[str, Path], *,
        expected_scalar_spec: Mapping[str, Any],
        expected_scalar_reference: Mapping[str, Any]
        ) -> tuple[dict[str, Any], dict[str, dict[str, Any]]]:
    del output
    _PRODUCTION_VALIDATE_SCALAR_SPEC_ARTIFACT(
        paths[_PRODUCTION_SCALAR_SPEC_FILE], expected_scalar_spec,
        expected_scalar_reference)
    raw = _PRODUCTION_LOAD_JSON(paths[_PRODUCTION_RAW_STDOUT_FILE],
                                canonical=False)
    candidate = _PRODUCTION_VALIDATE_CANDIDATE(raw)
    canonical = _PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_DIFFERENTIAL_FILE], canonical=True)
    if (
            canonical != candidate or
            _PRODUCTION_CANONICAL_BYTES(candidate) + b"\n" !=
                _PRODUCTION_PATH_READ_BYTES(
                    paths[_PRODUCTION_DIFFERENTIAL_FILE])):
        _reject("raw worker output does not equal canonical differential")
    artifacts = {
        name: _PRODUCTION_ARTIFACT_REFERENCE(paths[name])
        for name in _PRODUCTION_ARTIFACT_FILES
    }
    return candidate, artifacts


def _execution() -> dict[str, Any]:
    return {
        "differential_worker_process_count": 1,
        "dense_full_verifier_invocation_count": 1,
        "path_candidate_invocation_count": 1,
        "live_runtime_observation_count": 2,
        "live_runtime_pre_post_equal": True,
        "source_closure_pre_post_equal": True,
        "construction_input_pre_post_equal": True,
        "canonical_scalar_spec_extracted": True,
        "worker_consumed_scalar_spec_artifact": True,
        "positive_success_gate_evaluated": True,
        "upstream_modular_class_observed": _PRODUCTION_UPSTREAM_MODULAR_CLASS,
        "resource_or_key_cap_applied": False,
        "timeout_applied": False,
        "candidate_activated": False,
        "path_differential_qualified": False,
        "serialized_result_can_qualify_or_activate": False,
    }


def _authorities() -> dict[str, bool]:
    return {field: False for field in _PRODUCTION_FALSE_AUTHORITIES}


def _attempt_document(*, commit: str, stage: str) -> dict[str, Any]:
    return _PRODUCTION_VALIDATE_ENVELOPE({
        "schema": _PRODUCTION_ATTEMPT_SCHEMA,
        "mode": _PRODUCTION_MODE,
        "exact_commit": commit,
        "construction_complete_id": _PRODUCTION_CONSTRUCTION_COMPLETE_ID,
        "stage": stage,
        "final_complete_published": False,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    })


def _receipt_document(
        *, context: Mapping[str, Any], artifacts: Mapping[str, Any],
        telemetry: Mapping[str, Any]) -> dict[str, Any]:
    body = {
        "exact_commit": context["expected_commit"],
        "level": _PRODUCTION_LEVEL,
        "construction_input": _PRODUCTION_COPY_EXACT(
            context["construction_input"]),
        "artifacts": _PRODUCTION_COPY_EXACT(artifacts),
        "telemetry": _PRODUCTION_COPY_EXACT(telemetry),
        "execution": _PRODUCTION_EXECUTION(),
        "exact_equality_observed": True,
        "positive_success_gate_passed": True,
        "upstream_modular_class_observed": _PRODUCTION_UPSTREAM_MODULAR_CLASS,
        "authority_boundaries": _PRODUCTION_AUTHORITIES(),
    }
    return _PRODUCTION_VALIDATE_ENVELOPE({
        "schema": _PRODUCTION_RECEIPT_SCHEMA,
        "receipt_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-level5-fusion-path-real-differential-"
            "receipt-sha256:",
            b"autoTQFT\0symmetry-a1-level5-fusion-path-real-"
            b"differential-receipt@v1\0", body),
        "body": body,
    })


def _result_document(
        *, context: Mapping[str, Any], receipt_path: Path,
        receipt: Mapping[str, Any], differential: Mapping[str, Any],
        differential_path: Path) -> dict[str, Any]:
    body = {
        "mode": _PRODUCTION_MODE,
        "exact_commit": context["expected_commit"],
        "level": _PRODUCTION_LEVEL,
        "construction_input": _PRODUCTION_COPY_EXACT(
            context["construction_input"]),
        "receipt": _PRODUCTION_DOCUMENT_REFERENCE(
            receipt_path, receipt["receipt_id"]),
        "differential_artifact": _PRODUCTION_ARTIFACT_REFERENCE(
            differential_path),
        "scalar_spec_artifact": _PRODUCTION_COPY_EXACT(
            context["construction_input"]["canonical_scalar_spec"]),
        "observed_differential": _PRODUCTION_COPY_EXACT(differential),
        "execution_binding": {
            "source_files": _PRODUCTION_COPY_EXACT(
                context["source_bindings"]),
            "runtime": _PRODUCTION_COPY_EXACT(context["runtime_profile"]),
        },
        "execution": _PRODUCTION_EXECUTION(),
        "exact_equality_observed": True,
        "positive_success_gate_passed": True,
        "upstream_modular_class_observed": _PRODUCTION_UPSTREAM_MODULAR_CLASS,
        "candidate_activated": False,
        "path_differential_qualified": False,
        "authority_boundaries": _PRODUCTION_AUTHORITIES(),
    }
    return _PRODUCTION_VALIDATE_ENVELOPE({
        "schema": _PRODUCTION_RESULT_SCHEMA,
        "result_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-level5-fusion-path-real-differential-result-sha256:",
            b"autoTQFT\0symmetry-a1-level5-fusion-path-real-"
            b"differential-result@v1\0", body),
        "body": body,
    })


def _mismatch_document(
        *, context: Mapping[str, Any], artifacts: Mapping[str, Any],
        differential: Mapping[str, Any], telemetry: Mapping[str, Any]
        ) -> dict[str, Any]:
    body = {
        "mode": _PRODUCTION_MODE,
        "exact_commit": context["expected_commit"],
        "level": _PRODUCTION_LEVEL,
        "construction_input": _PRODUCTION_COPY_EXACT(
            context["construction_input"]),
        "artifacts": _PRODUCTION_COPY_EXACT(artifacts),
        "observed_differential": _PRODUCTION_COPY_EXACT(differential),
        "telemetry": _PRODUCTION_COPY_EXACT(telemetry),
        "execution": _PRODUCTION_EXECUTION(),
        "disposition": "RETAINED_NONQUALIFYING_MISMATCH_OR_INVALID",
        "exact_equality_observed": _PRODUCTION_EXACT_EQUALITY_OBSERVED(
            differential),
        "positive_success_gate_passed": False,
        "upstream_modular_class_observed": _PRODUCTION_UPSTREAM_MODULAR_CLASS,
        "candidate_activated": False,
        "path_differential_qualified": False,
        "final_complete_published": False,
        "authority_boundaries": _PRODUCTION_AUTHORITIES(),
    }
    return _PRODUCTION_VALIDATE_ENVELOPE({
        "schema": _PRODUCTION_MISMATCH_SCHEMA,
        "mismatch_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-level5-fusion-path-real-differential-"
            "mismatch-sha256:",
            b"autoTQFT\0symmetry-a1-level5-fusion-path-real-"
            b"differential-mismatch@v1\0", body),
        "body": body,
    })


def _complete_document(
        *, context: Mapping[str, Any], receipt_path: Path,
        receipt: Mapping[str, Any], result_path: Path,
        result: Mapping[str, Any]) -> dict[str, Any]:
    body = {
        "level": _PRODUCTION_LEVEL,
        "construction_input": _PRODUCTION_COPY_EXACT(
            context["construction_input"]),
        "receipt": _PRODUCTION_DOCUMENT_REFERENCE(
            receipt_path, receipt["receipt_id"]),
        "result": _PRODUCTION_DOCUMENT_REFERENCE(
            result_path, result["result_id"]),
        "root_complete_published_last": True,
        "exact_equality_observed": True,
        "positive_success_gate_passed": True,
        "upstream_modular_class_observed": _PRODUCTION_UPSTREAM_MODULAR_CLASS,
        "public_durable_reopen_required": True,
        "candidate_activated": False,
        "path_differential_qualified": False,
        "serialized_authority": False,
    }
    return _PRODUCTION_VALIDATE_ENVELOPE({
        "schema": _PRODUCTION_COMPLETE_SCHEMA,
        "complete_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-level5-fusion-path-real-differential-"
            "complete-sha256:",
            b"autoTQFT\0symmetry-a1-level5-fusion-path-real-"
            b"differential-complete@v1\0", body),
        "body": body,
    })


def _failure_document(
        *, commit: str, stage: str, output: Path,
        error: BaseException) -> dict[str, Any]:
    return _PRODUCTION_VALIDATE_ENVELOPE({
        "schema": _PRODUCTION_FAILURE_SCHEMA,
        "mode": _PRODUCTION_MODE,
        "exact_commit": commit,
        "construction_complete_id": _PRODUCTION_CONSTRUCTION_COMPLETE_ID,
        "stage": stage,
        "error_class": type(error).__name__,
        "error_message": (
            "level-5 differential stage failed; inspect retained local "
            "diagnostics"),
        "disposition": "INCOMPLETE_OPERATIONAL",
        "partial_files_retained": True,
        "receipt_published": _PRODUCTION_PATH_IS_FILE(
            output / _PRODUCTION_RECEIPT_FILE),
        "result_published": _PRODUCTION_PATH_IS_FILE(
            output / _PRODUCTION_RESULT_FILE),
        "final_complete_published": False,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    })


def _validate_document_id(
        document: Mapping[str, Any], id_field: str, prefix: str,
        domain: bytes) -> None:
    if document[id_field] != _PRODUCTION_DOCUMENT_ID(
            prefix, domain, document["body"]):
        _reject("differential durable document identity changed")


def _validate_success_closure(
        output: Path, *, expected_context: Mapping[str, Any] | None,
        expected_scalar_spec: Mapping[str, Any], include_complete: bool
        ) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any] | None]:
    paths = _PRODUCTION_REQUIRE_EXACT_TOPOLOGY(
        output,
        _PRODUCTION_FINAL_FILES if include_complete else
        _PRODUCTION_PRE_COMPLETE_FILES,
        "final" if include_complete else "pre-complete")
    expected_construction_input = (
        _PRODUCTION_CONSTRUCTION_INPUT if expected_context is None else
        expected_context["construction_input"])
    differential, artifacts = _PRODUCTION_VALIDATE_OBSERVATION(
        output, paths, expected_scalar_spec=expected_scalar_spec,
        expected_scalar_reference=expected_construction_input[
            "canonical_scalar_spec"])
    if not _PRODUCTION_POSITIVE_SUCCESS_GATE(
            differential,
            expected_construction_input["upstream_modular_class"]):
        _reject("nonpositive observation cannot enter success durable closure")
    attempt = _PRODUCTION_VALIDATE_ENVELOPE(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_ATTEMPT_FILE], canonical=True))
    if attempt["stage"] != "RESULT_COMPLETE":
        _reject("differential attempt is not result-complete")
    receipt = _PRODUCTION_VALIDATE_ENVELOPE(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_RECEIPT_FILE], canonical=True))
    _PRODUCTION_VALIDATE_DOCUMENT_ID(
        receipt, "receipt_id",
        "symmetry-a1-level5-fusion-path-real-differential-receipt-sha256:",
        b"autoTQFT\0symmetry-a1-level5-fusion-path-real-"
        b"differential-receipt@v1\0")
    if (
            receipt["body"]["artifacts"] != artifacts or
            receipt["body"]["construction_input"] !=
                expected_construction_input or
            receipt["body"]["telemetry"]["returncode"] != 0):
        _reject("differential durable receipt join changed")
    result = _PRODUCTION_VALIDATE_ENVELOPE(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_RESULT_FILE], canonical=True))
    _PRODUCTION_VALIDATE_DOCUMENT_ID(
        result, "result_id",
        "symmetry-a1-level5-fusion-path-real-differential-result-sha256:",
        b"autoTQFT\0symmetry-a1-level5-fusion-path-real-"
        b"differential-result@v1\0")
    if (
            result["body"]["receipt"] !=
                _PRODUCTION_DOCUMENT_REFERENCE(
                    paths[_PRODUCTION_RECEIPT_FILE], receipt["receipt_id"]) or
            result["body"]["differential_artifact"] !=
                artifacts[_PRODUCTION_DIFFERENTIAL_FILE] or
            result["body"]["scalar_spec_artifact"] !=
                artifacts[_PRODUCTION_SCALAR_SPEC_FILE] or
            result["body"]["observed_differential"] != differential or
            result["body"]["construction_input"] !=
                expected_construction_input or
            tuple(row["relative_path"] for row in
                  result["body"]["execution_binding"]["source_files"]) !=
                _PRODUCTION_SOURCE_FILES):
        _reject("differential durable result join changed")
    if expected_context is not None and (
            result["body"]["exact_commit"] !=
                expected_context["expected_commit"] or
            result["body"]["execution_binding"]["source_files"] !=
                expected_context["source_bindings"] or
            result["body"]["execution_binding"]["runtime"] !=
                expected_context["runtime_profile"] or
            result["body"]["construction_input"] !=
                expected_context["construction_input"]):
        _reject("differential execution binding changed")
    complete = None
    if include_complete:
        complete = _PRODUCTION_VALIDATE_ENVELOPE(_PRODUCTION_LOAD_JSON(
            paths[_PRODUCTION_COMPLETE_FILE], canonical=True))
        _PRODUCTION_VALIDATE_DOCUMENT_ID(
            complete, "complete_id",
            "symmetry-a1-level5-fusion-path-real-differential-"
            "complete-sha256:",
            b"autoTQFT\0symmetry-a1-level5-fusion-path-real-"
            b"differential-complete@v1\0")
        if (
                complete["body"]["receipt"] !=
                    _PRODUCTION_DOCUMENT_REFERENCE(
                        paths[_PRODUCTION_RECEIPT_FILE],
                        receipt["receipt_id"]) or
                complete["body"]["result"] !=
                    _PRODUCTION_DOCUMENT_REFERENCE(
                        paths[_PRODUCTION_RESULT_FILE], result["result_id"]) or
                complete["body"]["construction_input"] !=
                    expected_construction_input):
            _reject("differential COMPLETE join changed")
    return receipt, result, complete


def _noop_stage(_stage: str) -> None:
    return None


def _execute_prepared(
        *, context: Mapping[str, Any], output: Path,
        run_worker: Callable[..., Mapping[str, int]],
        finish_context: Callable[[Mapping[str, Any]], None],
        stage_hook: Callable[[str], None]) -> dict[str, Any]:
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
                commit=context["expected_commit"], stage="OUTPUT_CREATED"))

        stage = _PRODUCTION_STAGES[2]
        stage_hook(stage)
        if (
                context["construction_input"] !=
                    _PRODUCTION_CONSTRUCTION_INPUT or
                not _PRODUCTION_PATH_IS_FILE(context["construction_primary"])):
            _reject("prepared construction input is not exact")
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_SCALAR_SPEC_FILE,
            context["construction_scalar_spec"])
        _PRODUCTION_VALIDATE_SCALAR_SPEC_ARTIFACT(
            output / _PRODUCTION_SCALAR_SPEC_FILE,
            context["construction_scalar_spec"],
            context["construction_input"]["canonical_scalar_spec"])
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"],
                stage="INPUT_PREFLIGHT_COMPLETE"))

        runtime = context["runtime"]
        raw_temporary = output / (
            "." + _PRODUCTION_RAW_STDOUT_FILE + ".incomplete")
        stage = _PRODUCTION_STAGES[3]
        stage_hook(stage)
        telemetry = run_worker(
            [runtime["_julia_locator"], "--startup-file=no",
             "--history-file=no", "--project=" + str(_PRODUCTION_PROJECT),
             str(_PRODUCTION_DRIVER), str(_PRODUCTION_LEVEL),
             str(output / _PRODUCTION_SCALAR_SPEC_FILE)],
            raw_temporary, output / _PRODUCTION_STDERR_FILE,
            runtime["_scientific_environment"])
        candidate = _PRODUCTION_VALIDATE_CANDIDATE(
            _PRODUCTION_LOAD_JSON(raw_temporary, canonical=False))
        positive = _PRODUCTION_POSITIVE_SUCCESS_GATE(
            candidate,
            context["construction_input"]["upstream_modular_class"])
        returncode = telemetry.get("returncode")
        if (
                type(returncode) is not int or
                not ((positive and returncode == 0) or
                     (not positive and returncode == 2))):
            _reject("differential worker status contradicts its observation")
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"], stage="WORKER_COMPLETE"))

        stage = _PRODUCTION_STAGES[4]
        stage_hook(stage)
        _PRODUCTION_PUBLISH_EXISTING_FILE(
            raw_temporary, output / _PRODUCTION_RAW_STDOUT_FILE)
        _PRODUCTION_SYNC_REGULAR_FILE(output / _PRODUCTION_STDERR_FILE)

        stage = _PRODUCTION_STAGES[5]
        stage_hook(stage)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_DIFFERENTIAL_FILE, candidate)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"],
                stage="DIFFERENTIAL_COMPLETE"))
        for name in _PRODUCTION_ARTIFACT_FILES:
            _PRODUCTION_SYNC_REGULAR_FILE(output / name)
        _PRODUCTION_FSYNC_DIRECTORY(output)
        paths = _PRODUCTION_REQUIRE_EXACT_TOPOLOGY(
            output, _PRODUCTION_PRE_RECEIPT_FILES, "pre-receipt")
        durable_candidate, artifacts = _PRODUCTION_VALIDATE_OBSERVATION(
            output, paths,
            expected_scalar_spec=context["construction_scalar_spec"],
            expected_scalar_reference=context["construction_input"]
                ["canonical_scalar_spec"])

        stage = _PRODUCTION_STAGES[6]
        stage_hook(stage)
        finish_context(context)
        durable_candidate_after, artifacts_after = (
            _PRODUCTION_VALIDATE_OBSERVATION(
                output, paths,
                expected_scalar_spec=context["construction_scalar_spec"],
                expected_scalar_reference=context["construction_input"]
                    ["canonical_scalar_spec"]))
        if (
                durable_candidate_after != durable_candidate or
                artifacts_after != artifacts):
            _reject("differential observation changed during finish checks")

        if not positive:
            mismatch = _PRODUCTION_MISMATCH_DOCUMENT(
                context=context, artifacts=artifacts,
                differential=durable_candidate, telemetry=telemetry)
            _PRODUCTION_ATOMIC_JSON(
                output / _PRODUCTION_ATTEMPT_FILE,
                _PRODUCTION_ATTEMPT_DOCUMENT(
                    commit=context["expected_commit"],
                    stage="MISMATCH_RETAINED"))
            _PRODUCTION_ATOMIC_JSON(
                output / _PRODUCTION_MISMATCH_FILE, mismatch)
            mismatch_paths = _PRODUCTION_REQUIRE_EXACT_TOPOLOGY(
                output, _PRODUCTION_MISMATCH_FILES, "mismatch")
            reopened = _PRODUCTION_VALIDATE_ENVELOPE(_PRODUCTION_LOAD_JSON(
                mismatch_paths[_PRODUCTION_MISMATCH_FILE], canonical=True))
            if reopened != mismatch:
                _reject("durable mismatch observation changed")
            raise A1Level5FusionPathDifferentialMismatch(
                "dense/path nonpositive observation retained without "
                "qualification or COMPLETE")

        stage = _PRODUCTION_STAGES[7]
        stage_hook(stage)
        receipt = _PRODUCTION_RECEIPT_DOCUMENT(
            context=context, artifacts=artifacts, telemetry=telemetry)
        receipt_path = output / _PRODUCTION_RECEIPT_FILE
        _PRODUCTION_ATOMIC_JSON(receipt_path, receipt)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"], stage="RECEIPT_COMPLETE"))

        stage = _PRODUCTION_STAGES[8]
        stage_hook(stage)
        result = _PRODUCTION_RESULT_DOCUMENT(
            context=context, receipt_path=receipt_path, receipt=receipt,
            differential=durable_candidate,
            differential_path=output / _PRODUCTION_DIFFERENTIAL_FILE)
        result_path = output / _PRODUCTION_RESULT_FILE
        _PRODUCTION_ATOMIC_JSON(result_path, result)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                commit=context["expected_commit"], stage="RESULT_COMPLETE"))

        stage = _PRODUCTION_STAGES[9]
        stage_hook(stage)
        reopened_receipt, reopened_result, _ = (
            _PRODUCTION_VALIDATE_SUCCESS_CLOSURE(
                output, expected_context=context,
                expected_scalar_spec=context["construction_scalar_spec"],
                include_complete=False))
        complete = _PRODUCTION_COMPLETE_DOCUMENT(
            context=context, receipt_path=receipt_path,
            receipt=reopened_receipt, result_path=result_path,
            result=reopened_result)
        _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_COMPLETE_FILE, complete)
        final_receipt, final_result, final_complete = (
            _PRODUCTION_VALIDATE_SUCCESS_CLOSURE(
                output, expected_context=context,
                expected_scalar_spec=context["construction_scalar_spec"],
                include_complete=True))
        if (
                final_receipt != reopened_receipt or
                final_result != reopened_result or
                final_complete != complete):
            _reject("final differential durable closure changed")
        return final_result
    except A1Level5FusionPathDifferentialMismatch:
        raise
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
        construction_output_dir: str | Path, output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit,
        construction_output_dir=construction_output_dir,
        environment=environment)
    output = _PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT(
        output_dir, context["root"])
    _PRODUCTION_FAMILY_REQUIRE_DISJOINT(
        output, context["construction_primary"].parent, context["runtime"])
    result = _PRODUCTION_EXECUTE_PREPARED(
        context=context, output=output,
        run_worker=_PRODUCTION_RUN_WORKER,
        finish_context=_PRODUCTION_FINISH_CONTEXT,
        stage_hook=_PRODUCTION_NOOP_STAGE)
    reopened = _PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT(
        output, construction_output_dir)
    if (
            reopened["result_id"] != result["result_id"] or
            reopened["construction_complete_id"] !=
                _PRODUCTION_CONSTRUCTION_COMPLETE_ID or
            reopened["exact_equality_observed"] is not True or
            reopened["positive_success_gate_passed"] is not True or
            reopened["upstream_modular_class_observed"] !=
                _PRODUCTION_UPSTREAM_MODULAR_CLASS or
            reopened["public_durable_reopen_passed"] is not True):
        _reject("public durable differential reopen changed")
    return result


def _reopen_differential_artifact_core(
        output_dir: str | Path,
        construction_output_dir: str | Path) -> dict[str, Any]:
    output = _PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT(
        output_dir, _PRODUCTION_REPOSITORY)
    primary, construction_input, scalar_spec = (
        _PRODUCTION_VALIDATE_CONSTRUCTION_INPUT(construction_output_dir))
    del primary
    receipt, result, complete = _PRODUCTION_VALIDATE_SUCCESS_CLOSURE(
        output, expected_context=None, expected_scalar_spec=scalar_spec,
        include_complete=True)
    current_bindings = [
        _PRODUCTION_FAMILY_FILE_BINDING(
            _PRODUCTION_REPOSITORY, result["body"]["exact_commit"], relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]
    if (
            current_bindings !=
                result["body"]["execution_binding"]["source_files"] or
            construction_input != result["body"]["construction_input"]):
        _reject("differential durable source/input binding is not current")
    return {
        "level": _PRODUCTION_LEVEL,
        "construction_complete_id": _PRODUCTION_CONSTRUCTION_COMPLETE_ID,
        "differential_sha256": receipt["body"]["artifacts"]
            [_PRODUCTION_DIFFERENTIAL_FILE]["sha256"],
        "receipt_id": receipt["receipt_id"],
        "result_id": result["result_id"],
        "complete_id": complete["complete_id"],
        "exact_equality_observed": True,
        "positive_success_gate_passed": True,
        "upstream_modular_class_observed": _PRODUCTION_UPSTREAM_MODULAR_CLASS,
        "public_durable_reopen_passed": True,
        "candidate_activated": False,
        "path_differential_qualified": False,
        "serialized_authority": False,
    }


def _argument_parser() -> argparse.ArgumentParser:
    parser = _PRODUCTION_ARGPARSE_ARGUMENT_PARSER(description=__doc__)
    parser.add_argument(
        "--run-real-a1-level5-fusion-path-differential",
        action="store_true")
    parser.add_argument("--repo", default=str(_PRODUCTION_REPOSITORY))
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--construction-output-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    return parser


_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_SHA256 = SINGLE.FAMILY._PRODUCTION_SHA256
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_REGISTRY = Registry
_PRODUCTION_RESOURCE_FROM_CONTENTS = Resource.from_contents
_PRODUCTION_ARGPARSE_ARGUMENT_PARSER = argparse.ArgumentParser
_PRODUCTION_PATH_READ_TEXT = Path.read_text
_PRODUCTION_PATH_READ_BYTES = Path.read_bytes
_PRODUCTION_OS_ENVIRON = os.environ
_PRODUCTION_OS_OPEN = os.open
_PRODUCTION_OS_FDOPEN = os.fdopen
_PRODUCTION_OS_O_WRONLY = os.O_WRONLY
_PRODUCTION_OS_O_CREAT = os.O_CREAT
_PRODUCTION_OS_O_EXCL = os.O_EXCL
_PRODUCTION_SUBPROCESS_RUN = SINGLE.BASE._PRODUCTION_SUBPROCESS_RUN
_PRODUCTION_DEVNULL = subprocess.DEVNULL
_PRODUCTION_PERF_COUNTER_NS = time.perf_counter_ns
_PRODUCTION_GETRUSAGE = resource.getrusage
_PRODUCTION_RUSAGE_CHILDREN = resource.RUSAGE_CHILDREN

_PRODUCTION_FAMILY_REQUIRE_COMMIT = SINGLE._PRODUCTION_FAMILY_REQUIRE_COMMIT
_PRODUCTION_FAMILY_FILE_BINDING = SINGLE._PRODUCTION_FILE_BINDING
_PRODUCTION_RUNTIME_BINDING = SINGLE._PRODUCTION_RUNTIME_BINDING
_PRODUCTION_PYTHON_DEPENDENCIES_BINDING = (
    SINGLE._PRODUCTION_PYTHON_DEPENDENCIES_BINDING)
_PRODUCTION_OBSERVE_LIVE_JULIA = SINGLE._PRODUCTION_OBSERVE_LIVE_JULIA
_PRODUCTION_REQUIRE_SAME_RUNTIME = SINGLE._PRODUCTION_REQUIRE_SAME_RUNTIME
_PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT = (
    SINGLE._PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT)
_PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT = (
    SINGLE._PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT)
_PRODUCTION_FAMILY_REQUIRE_DISJOINT = (
    SINGLE._PRODUCTION_FAMILY_REQUIRE_DISJOINT)
_PRODUCTION_FILE_DIGEST = SINGLE._PRODUCTION_FILE_DIGEST
_PRODUCTION_FSYNC_DIRECTORY = SINGLE._PRODUCTION_FSYNC_DIRECTORY
_PRODUCTION_ATOMIC_JSON = SINGLE._PRODUCTION_ATOMIC_JSON
_PRODUCTION_PUBLISH_EXISTING_FILE = SINGLE._PRODUCTION_PUBLISH_EXISTING_FILE
_PRODUCTION_SYNC_REGULAR_FILE = SINGLE._PRODUCTION_SYNC_REGULAR_FILE
_PRODUCTION_LOAD_JSON = SINGLE._PRODUCTION_LOAD_JSON
_PRODUCTION_REQUIRE_CONTAINED_FILE = SINGLE._PRODUCTION_REQUIRE_CONTAINED_FILE
_PRODUCTION_PATH_MKDIR = SINGLE._PRODUCTION_PATH_MKDIR
_PRODUCTION_PATH_IS_FILE = SINGLE._PRODUCTION_PATH_IS_FILE
_PRODUCTION_PATH_IS_DIR = SINGLE._PRODUCTION_PATH_IS_DIR
_PRODUCTION_OS_PATH_LEXISTS = SINGLE._PRODUCTION_OS_PATH_LEXISTS
_PRODUCTION_SINGLE_PUBLIC_GUARD = SINGLE._PRODUCTION_PUBLIC_GUARD
_PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT = SINGLE.reopen_construction_artifact

_PRODUCTION_LEVEL = LEVEL
_PRODUCTION_MODE = MODE
_PRODUCTION_CONSTRUCTION_COMMIT = CONSTRUCTION_COMMIT
_PRODUCTION_CONSTRUCTION_PRIMARY_SHA256 = CONSTRUCTION_PRIMARY_SHA256
_PRODUCTION_CONSTRUCTION_RECEIPT_ID = CONSTRUCTION_RECEIPT_ID
_PRODUCTION_CONSTRUCTION_RESULT_ID = CONSTRUCTION_RESULT_ID
_PRODUCTION_CONSTRUCTION_COMPLETE_ID = CONSTRUCTION_COMPLETE_ID
_PRODUCTION_UPSTREAM_MODULAR_CLASS = UPSTREAM_MODULAR_CLASS
_PRODUCTION_CONSTRUCTION_REPLAY_FILE = CONSTRUCTION_REPLAY_FILE
_PRODUCTION_CONSTRUCTION_REPLAY_SCHEMA = CONSTRUCTION_REPLAY_SCHEMA
_PRODUCTION_ATTEMPT_SCHEMA = ATTEMPT_SCHEMA
_PRODUCTION_RECEIPT_SCHEMA = RECEIPT_SCHEMA
_PRODUCTION_RESULT_SCHEMA = RESULT_SCHEMA
_PRODUCTION_MISMATCH_SCHEMA = MISMATCH_SCHEMA
_PRODUCTION_FAILURE_SCHEMA = FAILURE_SCHEMA
_PRODUCTION_COMPLETE_SCHEMA = COMPLETE_SCHEMA
_PRODUCTION_RAW_STDOUT_FILE = RAW_STDOUT_FILE
_PRODUCTION_STDERR_FILE = STDERR_FILE
_PRODUCTION_DIFFERENTIAL_FILE = DIFFERENTIAL_FILE
_PRODUCTION_SCALAR_SPEC_FILE = SCALAR_SPEC_FILE
_PRODUCTION_ATTEMPT_FILE = ATTEMPT_FILE
_PRODUCTION_RECEIPT_FILE = RECEIPT_FILE
_PRODUCTION_RESULT_FILE = RESULT_FILE
_PRODUCTION_MISMATCH_FILE = MISMATCH_FILE
_PRODUCTION_FAILURE_FILE = FAILURE_FILE
_PRODUCTION_COMPLETE_FILE = COMPLETE_FILE
_PRODUCTION_SOURCE_FILES = _SOURCE_FILES
_PRODUCTION_ARTIFACT_FILES = _ARTIFACT_FILES
_PRODUCTION_PRE_RECEIPT_FILES = _PRE_RECEIPT_FILES
_PRODUCTION_PRE_COMPLETE_FILES = _PRE_COMPLETE_FILES
_PRODUCTION_FINAL_FILES = _FINAL_FILES
_PRODUCTION_MISMATCH_FILES = _MISMATCH_FILES
_PRODUCTION_FALSE_AUTHORITIES = _FALSE_AUTHORITIES
_PRODUCTION_STAGES = _STAGES
_PRODUCTION_CONSTRUCTION_INPUT = _CONSTRUCTION_INPUT
_PRODUCTION_REPOSITORY = REPO
_PRODUCTION_PROJECT = PROJECT
_PRODUCTION_DRIVER = DRIVER
_PRODUCTION_SCHEMA_PATH = SCHEMA_PATH
_PRODUCTION_CANDIDATE_SCHEMA_PATH = CANDIDATE_SCHEMA_PATH

_PRODUCTION_REJECT = _reject
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_DOCUMENT_ID = _document_id
_PRODUCTION_VALIDATORS = _validators
_PRODUCTION_VALIDATE_ENVELOPE = _validate_envelope
_PRODUCTION_VALIDATE_CANDIDATE = _validate_candidate
_PRODUCTION_RUNTIME_PROFILE = SINGLE._PRODUCTION_RUNTIME_PROFILE
_PRODUCTION_ARTIFACT_REFERENCE = _artifact_reference
_PRODUCTION_DOCUMENT_REFERENCE = _document_reference
_PRODUCTION_EXTRACT_CONSTRUCTION_SCALAR_SPEC = (
    _extract_construction_scalar_spec)
_PRODUCTION_VALIDATE_SCALAR_SPEC_ARTIFACT = _validate_scalar_spec_artifact
_PRODUCTION_EXACT_EQUALITY_OBSERVED = _exact_equality_observed
_PRODUCTION_POSITIVE_SUCCESS_GATE = _positive_success_gate
_PRODUCTION_VALIDATE_CONSTRUCTION_INPUT = _validate_construction_input
_PRODUCTION_PREPARE_CONTEXT = _prepare_context
_PRODUCTION_FINISH_CONTEXT = _finish_context
_PRODUCTION_RUN_WORKER = _run_worker
_PRODUCTION_REQUIRE_EXACT_TOPOLOGY = (
    SINGLE._PRODUCTION_REQUIRE_EXACT_TOPOLOGY)
_PRODUCTION_VALIDATE_OBSERVATION = _validate_observation
_PRODUCTION_EXECUTION = _execution
_PRODUCTION_AUTHORITIES = _authorities
_PRODUCTION_ATTEMPT_DOCUMENT = _attempt_document
_PRODUCTION_RECEIPT_DOCUMENT = _receipt_document
_PRODUCTION_RESULT_DOCUMENT = _result_document
_PRODUCTION_MISMATCH_DOCUMENT = _mismatch_document
_PRODUCTION_COMPLETE_DOCUMENT = _complete_document
_PRODUCTION_FAILURE_DOCUMENT = _failure_document
_PRODUCTION_VALIDATE_DOCUMENT_ID = _validate_document_id
_PRODUCTION_VALIDATE_SUCCESS_CLOSURE = _validate_success_closure
_PRODUCTION_NOOP_STAGE = _noop_stage
_PRODUCTION_EXECUTE_PREPARED = _execute_prepared
_PRODUCTION_EXECUTE_REAL_CORE = _execute_real_core
_PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT_CORE = (
    _reopen_differential_artifact_core)
_PRODUCTION_ARGUMENT_PARSER = _argument_parser

_LOCAL_CALLPOINT_PAIRS = (
    ("_reject", "_PRODUCTION_REJECT"),
    ("_noop_stage", "_PRODUCTION_NOOP_STAGE"),
    ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
    ("_document_id", "_PRODUCTION_DOCUMENT_ID"),
    ("_validators", "_PRODUCTION_VALIDATORS"),
    ("_validate_envelope", "_PRODUCTION_VALIDATE_ENVELOPE"),
    ("_validate_candidate", "_PRODUCTION_VALIDATE_CANDIDATE"),
    ("_artifact_reference", "_PRODUCTION_ARTIFACT_REFERENCE"),
    ("_document_reference", "_PRODUCTION_DOCUMENT_REFERENCE"),
    ("_extract_construction_scalar_spec",
     "_PRODUCTION_EXTRACT_CONSTRUCTION_SCALAR_SPEC"),
    ("_validate_scalar_spec_artifact",
     "_PRODUCTION_VALIDATE_SCALAR_SPEC_ARTIFACT"),
    ("_exact_equality_observed",
     "_PRODUCTION_EXACT_EQUALITY_OBSERVED"),
    ("_positive_success_gate", "_PRODUCTION_POSITIVE_SUCCESS_GATE"),
    ("_validate_construction_input",
     "_PRODUCTION_VALIDATE_CONSTRUCTION_INPUT"),
    ("_prepare_context", "_PRODUCTION_PREPARE_CONTEXT"),
    ("_finish_context", "_PRODUCTION_FINISH_CONTEXT"),
    ("_run_worker", "_PRODUCTION_RUN_WORKER"),
    ("_validate_observation", "_PRODUCTION_VALIDATE_OBSERVATION"),
    ("_execution", "_PRODUCTION_EXECUTION"),
    ("_authorities", "_PRODUCTION_AUTHORITIES"),
    ("_attempt_document", "_PRODUCTION_ATTEMPT_DOCUMENT"),
    ("_receipt_document", "_PRODUCTION_RECEIPT_DOCUMENT"),
    ("_result_document", "_PRODUCTION_RESULT_DOCUMENT"),
    ("_mismatch_document", "_PRODUCTION_MISMATCH_DOCUMENT"),
    ("_complete_document", "_PRODUCTION_COMPLETE_DOCUMENT"),
    ("_failure_document", "_PRODUCTION_FAILURE_DOCUMENT"),
    ("_validate_document_id", "_PRODUCTION_VALIDATE_DOCUMENT_ID"),
    ("_validate_success_closure",
     "_PRODUCTION_VALIDATE_SUCCESS_CLOSURE"),
    ("_execute_prepared", "_PRODUCTION_EXECUTE_PREPARED"),
    ("_execute_real_core", "_PRODUCTION_EXECUTE_REAL_CORE"),
    ("_reopen_differential_artifact_core",
     "_PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT_CORE"),
    ("_argument_parser", "_PRODUCTION_ARGUMENT_PARSER"),
)

_DEPENDENCY_PAIRS = (
    (SINGLE.FAMILY, "_PRODUCTION_SHA256", "_PRODUCTION_SHA256"),
    (SINGLE, "_PRODUCTION_PUBLIC_GUARD", "_PRODUCTION_SINGLE_PUBLIC_GUARD"),
    (SINGLE, "reopen_construction_artifact",
     "_PRODUCTION_REOPEN_CONSTRUCTION_ARTIFACT"),
    (SINGLE, "_PRODUCTION_FAMILY_REQUIRE_COMMIT",
     "_PRODUCTION_FAMILY_REQUIRE_COMMIT"),
    (SINGLE, "_PRODUCTION_FILE_BINDING",
     "_PRODUCTION_FAMILY_FILE_BINDING"),
    (SINGLE, "_PRODUCTION_ATOMIC_JSON", "_PRODUCTION_ATOMIC_JSON"),
    (SINGLE, "_PRODUCTION_RUNTIME_BINDING", "_PRODUCTION_RUNTIME_BINDING"),
    (SINGLE, "_PRODUCTION_RUNTIME_PROFILE", "_PRODUCTION_RUNTIME_PROFILE"),
    (SINGLE, "_PRODUCTION_PYTHON_DEPENDENCIES_BINDING",
     "_PRODUCTION_PYTHON_DEPENDENCIES_BINDING"),
    (SINGLE, "_PRODUCTION_REQUIRE_EXACT_TOPOLOGY",
     "_PRODUCTION_REQUIRE_EXACT_TOPOLOGY"),
    (SINGLE, "_PRODUCTION_OBSERVE_LIVE_JULIA",
     "_PRODUCTION_OBSERVE_LIVE_JULIA"),
    (SINGLE, "_PRODUCTION_REQUIRE_SAME_RUNTIME",
     "_PRODUCTION_REQUIRE_SAME_RUNTIME"),
    (SINGLE, "_PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT",
     "_PRODUCTION_FAMILY_REQUIRE_FRESH_OUTPUT"),
    (SINGLE, "_PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT",
     "_PRODUCTION_FAMILY_REQUIRE_EXISTING_OUTPUT"),
    (SINGLE, "_PRODUCTION_FAMILY_REQUIRE_DISJOINT",
     "_PRODUCTION_FAMILY_REQUIRE_DISJOINT"),
    (SINGLE, "_PRODUCTION_FILE_DIGEST", "_PRODUCTION_FILE_DIGEST"),
    (SINGLE, "_PRODUCTION_FSYNC_DIRECTORY",
     "_PRODUCTION_FSYNC_DIRECTORY"),
    (SINGLE, "_PRODUCTION_PUBLISH_EXISTING_FILE",
     "_PRODUCTION_PUBLISH_EXISTING_FILE"),
    (SINGLE, "_PRODUCTION_SYNC_REGULAR_FILE",
     "_PRODUCTION_SYNC_REGULAR_FILE"),
    (SINGLE, "_PRODUCTION_LOAD_JSON", "_PRODUCTION_LOAD_JSON"),
    (SINGLE, "_PRODUCTION_REQUIRE_CONTAINED_FILE",
     "_PRODUCTION_REQUIRE_CONTAINED_FILE"),
    (SINGLE, "_PRODUCTION_PATH_MKDIR", "_PRODUCTION_PATH_MKDIR"),
    (SINGLE, "_PRODUCTION_PATH_IS_FILE", "_PRODUCTION_PATH_IS_FILE"),
    (SINGLE, "_PRODUCTION_PATH_IS_DIR", "_PRODUCTION_PATH_IS_DIR"),
    (SINGLE, "_PRODUCTION_OS_PATH_LEXISTS",
     "_PRODUCTION_OS_PATH_LEXISTS"),
    (SINGLE.BASE, "_PRODUCTION_SUBPROCESS_RUN",
     "_PRODUCTION_SUBPROCESS_RUN"),
)

_EXTERNAL_PAIRS = (
    (CI, "canonical_bytes", "_PRODUCTION_CANONICAL_BYTES"),
    (CI, "loads_exact_json", "_PRODUCTION_LOADS_EXACT_JSON"),
    (jsonschema, "Draft202012Validator",
     "_PRODUCTION_JSONSCHEMA_VALIDATOR"),
    (argparse, "ArgumentParser", "_PRODUCTION_ARGPARSE_ARGUMENT_PARSER"),
    (Path, "read_text", "_PRODUCTION_PATH_READ_TEXT"),
    (Path, "read_bytes", "_PRODUCTION_PATH_READ_BYTES"),
    (os, "open", "_PRODUCTION_OS_OPEN"),
    (os, "fdopen", "_PRODUCTION_OS_FDOPEN"),
    (time, "perf_counter_ns", "_PRODUCTION_PERF_COUNTER_NS"),
    (resource, "getrusage", "_PRODUCTION_GETRUSAGE"),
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
            direct for _, _, direct, _ in frozen_locals))
    frozen_dependencies = tuple(
        (owner, direct, alias, getattr(owner, direct), globals()[alias])
        for owner, direct, alias in _DEPENDENCY_PAIRS)
    frozen_externals = tuple(
        (owner, direct, alias, getattr(owner, direct), globals()[alias])
        for owner, direct, alias in _EXTERNAL_PAIRS)

    def protocol_snapshot():
        return (
            LEVEL, MODE, CONSTRUCTION_COMMIT, CONSTRUCTION_PRIMARY_SHA256,
            CONSTRUCTION_RECEIPT_ID, CONSTRUCTION_RESULT_ID,
            CONSTRUCTION_COMPLETE_ID, UPSTREAM_MODULAR_CLASS,
            CONSTRUCTION_REPLAY_FILE, CONSTRUCTION_REPLAY_SCHEMA,
            ATTEMPT_SCHEMA, RECEIPT_SCHEMA,
            RESULT_SCHEMA, MISMATCH_SCHEMA, FAILURE_SCHEMA, COMPLETE_SCHEMA,
            RAW_STDOUT_FILE, STDERR_FILE, DIFFERENTIAL_FILE,
            SCALAR_SPEC_FILE, ATTEMPT_FILE,
            RECEIPT_FILE, RESULT_FILE, MISMATCH_FILE, FAILURE_FILE,
            COMPLETE_FILE, tuple(_SOURCE_FILES), tuple(_ARTIFACT_FILES),
            frozenset(_PRE_RECEIPT_FILES), frozenset(_PRE_COMPLETE_FILES),
            frozenset(_FINAL_FILES), frozenset(_MISMATCH_FILES),
            tuple(_FALSE_AUTHORITIES), tuple(_STAGES),
            _PRODUCTION_CANONICAL_BYTES(_CONSTRUCTION_INPUT),
            REPO, PROJECT, DRIVER, SCHEMA_PATH, CANDIDATE_SCHEMA_PATH,
            _PRODUCTION_LEVEL, _PRODUCTION_MODE,
            _PRODUCTION_CONSTRUCTION_COMMIT,
            _PRODUCTION_CONSTRUCTION_PRIMARY_SHA256,
            _PRODUCTION_CONSTRUCTION_RECEIPT_ID,
            _PRODUCTION_CONSTRUCTION_RESULT_ID,
            _PRODUCTION_CONSTRUCTION_COMPLETE_ID,
            _PRODUCTION_UPSTREAM_MODULAR_CLASS,
            _PRODUCTION_CONSTRUCTION_REPLAY_FILE,
            _PRODUCTION_CONSTRUCTION_REPLAY_SCHEMA,
            _PRODUCTION_ATTEMPT_SCHEMA, _PRODUCTION_RECEIPT_SCHEMA,
            _PRODUCTION_RESULT_SCHEMA, _PRODUCTION_MISMATCH_SCHEMA,
            _PRODUCTION_FAILURE_SCHEMA, _PRODUCTION_COMPLETE_SCHEMA,
            _PRODUCTION_RAW_STDOUT_FILE, _PRODUCTION_STDERR_FILE,
            _PRODUCTION_DIFFERENTIAL_FILE, _PRODUCTION_SCALAR_SPEC_FILE,
            _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_RECEIPT_FILE, _PRODUCTION_RESULT_FILE,
            _PRODUCTION_MISMATCH_FILE, _PRODUCTION_FAILURE_FILE,
            _PRODUCTION_COMPLETE_FILE, tuple(_PRODUCTION_SOURCE_FILES),
            tuple(_PRODUCTION_ARTIFACT_FILES),
            frozenset(_PRODUCTION_PRE_RECEIPT_FILES),
            frozenset(_PRODUCTION_PRE_COMPLETE_FILES),
            frozenset(_PRODUCTION_FINAL_FILES),
            frozenset(_PRODUCTION_MISMATCH_FILES),
            tuple(_PRODUCTION_FALSE_AUTHORITIES), tuple(_PRODUCTION_STAGES),
            _PRODUCTION_CANONICAL_BYTES(_PRODUCTION_CONSTRUCTION_INPUT),
            _PRODUCTION_REPOSITORY, _PRODUCTION_PROJECT, _PRODUCTION_DRIVER,
            _PRODUCTION_SCHEMA_PATH, _PRODUCTION_CANDIDATE_SCHEMA_PATH,
            Registry, _PRODUCTION_REGISTRY, Resource,
            _PRODUCTION_RESOURCE_FROM_CONTENTS,
            subprocess.DEVNULL, _PRODUCTION_DEVNULL,
            resource.RUSAGE_CHILDREN, _PRODUCTION_RUSAGE_CHILDREN,
            os.O_WRONLY, _PRODUCTION_OS_O_WRONLY,
            os.O_CREAT, _PRODUCTION_OS_O_CREAT,
            os.O_EXCL, _PRODUCTION_OS_O_EXCL,
        )

    frozen_protocol = protocol_snapshot()
    frozen_single_guard = SINGLE._PRODUCTION_PUBLIC_GUARD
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
            frozen_reject("differential active Python process changed")
        for direct, alias, expected_direct, expected_alias in frozen_locals:
            if (
                    globals().get(direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("differential production callpoint changed")
        for function, defaults, kwdefaults, kwitems in frozen_defaults:
            if (
                    function.__defaults__ is not defaults or
                    function.__kwdefaults__ is not kwdefaults or
                    (() if function.__kwdefaults__ is None else tuple(sorted(
                        function.__kwdefaults__.items()))) != kwitems):
                frozen_reject("differential production defaults changed")
        for owner, direct, alias, expected_direct, expected_alias in (
                frozen_dependencies):
            if (
                    getattr(owner, direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("differential dependency callpoint changed")
        for owner, direct, alias, expected_direct, expected_alias in (
                frozen_externals):
            if (
                    getattr(owner, direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("differential external callpoint changed")
        frozen_single_guard()
        if protocol_snapshot() != frozen_protocol:
            frozen_reject("differential production protocol changed")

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
            reject("differential public guard route changed")
    return require_callpoints


_require_callpoints = _bind_require_callpoints(_PUBLIC_GUARD, _reject)
del _bind_require_callpoints
_PRODUCTION_REQUIRE_CALLPOINTS = _require_callpoints


def _bind_public_routes(guard, reject, execute_core, reopen_core):
    def guarded_execute_real(**arguments):
        guard()
        if (
                globals().get("execute_real") is not guarded_execute_real or
                globals().get("_PRODUCTION_EXECUTE_REAL") is not
                    guarded_execute_real or
                globals().get("reopen_differential_artifact") is not
                    guarded_reopen_differential_artifact or
                globals().get("_PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT") is
                    not guarded_reopen_differential_artifact):
            reject("differential public execute route changed")
        return execute_core(**arguments)

    def guarded_reopen_differential_artifact(
            output_dir, construction_output_dir):
        guard()
        if (
                globals().get("reopen_differential_artifact") is not
                    guarded_reopen_differential_artifact or
                globals().get("_PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT") is
                    not guarded_reopen_differential_artifact):
            reject("differential public reopen route changed")
        return reopen_core(output_dir, construction_output_dir)

    return guarded_execute_real, guarded_reopen_differential_artifact


execute_real, reopen_differential_artifact = _bind_public_routes(
    _PUBLIC_GUARD, _reject, _PRODUCTION_EXECUTE_REAL_CORE,
    _PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT_CORE)
del _bind_public_routes
_PRODUCTION_EXECUTE_REAL = execute_real
_PRODUCTION_REOPEN_DIFFERENTIAL_ARTIFACT = reopen_differential_artifact


def _bind_public_main(guard, reject, parser_factory, execute_route):
    def guarded_main(*arguments) -> int:
        guard()
        if (
                globals().get("main") is not guarded_main or
                globals().get("_PRODUCTION_MAIN") is not guarded_main):
            reject("differential public CLI route changed")
        if len(arguments) > 1:
            raise TypeError("main accepts at most one argv argument")
        parser = parser_factory()
        parsed = parser.parse_args(None if not arguments else arguments[0])
        if not parsed.run_real_a1_level5_fusion_path_differential:
            parser.error("level-5 dense/path real differential is default-unrun")
        result = execute_route(
            repo=parsed.repo, expected_commit=parsed.expected_commit,
            construction_output_dir=parsed.construction_output_dir,
            output_dir=parsed.output_dir)
        print(
            "symmetry_a1_level5_fusion_path_real_differential=PASS "
            "level=5 worker=1 dense=1 path=1 exact_equal=true "
            "full_positive=true upstream_class=MTC_pseudounitary "
            "candidate_activated=false path_differential_qualified=false "
            "authority=false result_id=%s" % result["result_id"])
        return 0
    return guarded_main


main = _bind_public_main(
    _PUBLIC_GUARD, _reject, _PRODUCTION_ARGUMENT_PARSER, execute_real)
del _bind_public_main
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    main()
