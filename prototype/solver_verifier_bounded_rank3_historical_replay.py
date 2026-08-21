#!/usr/bin/env python3
"""Exact historical replay bridge for the frozen ``1508504`` rank-3 result.

The registered result predates the bounded multi-rank core extraction.  Its
five-file implementation envelope must therefore be validated by the exact
clean detached historical checkout, not by widening the current six-file
schema and not by reminting the result.  The isolated child performs the old
public persisted validation, including a full archive reopen and one Python
identity validation per occurrence.  A successful parent rechecks every
content binding and mints only a nonserializable process-local candidate-batch
capability.
"""

from __future__ import annotations

import copy
import hashlib
import os
import subprocess
import sys
from typing import Any

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank3_runner as CURRENT_RANK3
import solver_verifier_bounded_candidate_batch as CURRENT_BATCH
import solver_verifier_complete_based_ring_isomorphism as FIBRE


LEGACY_PROFILE = (
    "bounded-rank3-result-1508504-historical-replay@v1-candidate")
RECEIPT_SCHEMA = (
    "bounded-rank3-1508504-historical-replay-receipt@v1-candidate")
RECEIPT_AUTHORITY = (
    "historical_rank3_persisted_validation_observation_only_no_standalone_"
    "candidate_action_comparison_or_higher_authority")
LEGACY_COMMIT = "1508504339bb44e4e4e0319eb43a4f08b4f6ca00"
EXPECTED_RESULT_ID = CURRENT_BATCH.EXPECTED_RESULT_ID
EXPECTED_RESULT_SHA256 = CURRENT_BATCH.EXPECTED_RESULT_SHA256
EXPECTED_VALIDITY_SHA256 = (
    "2a6ca6f68ad3e25df9f725297dd55b7dbc665a4bc9d48c3a94730e31cde8c780")
EXPECTED_OCCURRENCE_COUNT = 31
EXPECTED_GROUP_MULTIPLICITIES = (16, 6, 6, 3)

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "bounded_rank3_1508504_historical_replay_receipt_v1_candidate."
    "schema.json")
CHILD_PATH = os.path.join(
    _HERE, "solver_verifier_bounded_rank3_historical_replay_child.py")
RUNTIME_ENVIRONMENT_KEY = "AUTOTQFT_PYTHON"
_FROZEN_CHILD_PATH = os.path.realpath(CHILD_PATH)
_FROZEN_RUNTIME_LAUNCHER = os.path.abspath(sys.executable)
_FROZEN_RUNTIME_EXECUTABLE = os.path.realpath(sys.executable)
_FROZEN_REPOSITORY_ROOT = os.path.realpath(REPO)
_PRODUCTION_SEAL = object()
_NONPRODUCTION_SEAL = object()
_NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN = object()

_LEGACY_IMPLEMENTATION_FILES = (
    ("prototype/causal_discovery_bounded_rank3_runner.py", 57755,
     "f8fdff27eac194c74eec2d22496ec038c148a80c5643c78aba44993f84985958"),
    ("prototype/schemas/"
     "causal_discovery_bounded_rank3_runner_v1_candidate.schema.json", 21902,
     "b2dad413d3d179b6b58b25d2a6a9038309cf02671cdc0ea3a98127492760e291"),
    ("prototype/causal_discovery_bounded_rank2_pilot.py", 61549,
     "fd9a2bdd4597301519311e6ff04a21ffa840f2e42abac9ae758e0f730afe8a46"),
    ("prototype/causal_discovery_bounded_scientific_projection.py", 3963,
     "a99190843bf251f81bd3ea6c3731bfe3f1f379f9108881feaef8b396d5a48b1e"),
    ("prototype/causal_discovery_bounded_rank3_manifest.py", 15678,
     "3118314dc4d608aca82b18fa8140cc35a4cc4ada9c851e00715686e6a1726ae8"),
)
_BRIDGE_IMPLEMENTATION_FILES = (
    "prototype/solver_verifier_bounded_rank3_historical_replay.py",
    "prototype/solver_verifier_bounded_rank3_historical_replay_child.py",
    "prototype/schemas/"
    "bounded_rank3_1508504_historical_replay_receipt_v1_candidate.schema.json",
    "prototype/solver_verifier_bounded_candidate_batch.py",
    "prototype/causal_discovery_bounded_rank3_runner.py",
    "prototype/causal_discovery_bounded_scientific_projection.py",
)
_FALSE_RECEIPT_AUTHORITIES = (
    "serialized_scientific_authority", "candidate_batch_authority",
    "three_database_action_authority", "exact_positive_authority",
    "category_equivalence_authority", "three_database_unmatched_authority",
    "novelty_authority", "admission_authority", "release_authority",
    "writer_authority", "product_authority",
)


class HistoricalRank3ReplayRejected(ValueError):
    """A runtime, result, receipt, or exact join is malformed."""


class HistoricalRank3ReplayUnavailable(RuntimeError):
    """The exact historical checkout or child runtime is unavailable."""


class HistoricalRank3ReplayDisagreement(RuntimeError):
    """Individually valid historical/current components disagree."""


def _canonical_bytes(value: Any) -> bytes:
    try:
        return CI.canonical_bytes(value)
    except (TypeError, ValueError) as exc:
        raise HistoricalRank3ReplayRejected(
            "historical replay value is not exact JSON") from exc


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise HistoricalRank3ReplayRejected(
            "historical replay value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _runtime_binding() -> dict[str, Any]:
    configured = os.environ.get(RUNTIME_ENVIRONMENT_KEY, "")
    launcher = os.path.abspath(configured) if type(configured) is str else ""
    runtime = os.path.realpath(launcher)
    venv_config = os.path.join(
        os.path.dirname(os.path.dirname(launcher)), "pyvenv.cfg")
    try:
        same_runtime = os.path.samefile(launcher, sys.executable)
        with open(runtime, "rb") as handle:
            executable_raw = handle.read()
        if os.path.islink(launcher):
            launcher_kind = "symbolic-link"
            launcher_control_raw = os.readlink(launcher).encode("utf-8")
        else:
            launcher_kind = "regular-file"
            with open(launcher, "rb") as handle:
                launcher_control_raw = handle.read()
        with open(venv_config, "rb") as handle:
            pyvenv_raw = handle.read()
    except (OSError, TypeError, ValueError) as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay configured CPython runtime is unavailable") \
            from exc
    if (
            sys.implementation.name != "cpython" or
            sys.version_info[:2] != (3, 12) or
            sys.flags.optimize != 0 or
            type(configured) is not str or not configured or
            configured != launcher or
            launcher != _FROZEN_RUNTIME_LAUNCHER or
            os.path.abspath(sys.executable) != _FROZEN_RUNTIME_LAUNCHER or
            not same_runtime or runtime != _FROZEN_RUNTIME_EXECUTABLE or
            not os.path.isfile(venv_config) or os.path.islink(venv_config)):
        raise HistoricalRank3ReplayRejected(
            "historical replay requires the configured exact CPython 3.12")
    core = {
        "implementation": sys.implementation.name,
        "cache_tag": sys.implementation.cache_tag,
        "version": list(sys.version_info[:5]),
        "executable_sha256": _sha256(executable_raw),
        "launcher_kind": launcher_kind,
        "launcher_control_byte_count": len(launcher_control_raw),
        "launcher_control_sha256": _sha256(launcher_control_raw),
        "pyvenv_cfg_byte_count": len(pyvenv_raw),
        "pyvenv_cfg_sha256": _sha256(pyvenv_raw),
    }
    return {
        "launcher": launcher,
        "receipt": {
            **core,
            "runtime_fingerprint_sha256": _sha256(_canonical_bytes(core)),
            "isolated_mode": True,
            "bytecode_writes_disabled": True,
        },
    }


def _file_binding(root: str, relative: str) -> dict[str, Any]:
    path = os.path.join(root, relative)
    if os.path.islink(path) or not os.path.isfile(path):
        raise HistoricalRank3ReplayUnavailable(
            "historical replay implementation file is unavailable")
    try:
        with open(path, "rb") as handle:
            raw = handle.read()
    except OSError as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay implementation file is unavailable") from exc
    return {
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _bridge_implementation_binding(root: str) -> list[dict[str, Any]]:
    return [_file_binding(root, relative)
            for relative in _BRIDGE_IMPLEMENTATION_FILES]


def _legacy_implementation() -> dict[str, Any]:
    return {
        "profile": "causal-discovery-bounded-rank3-runner@candidate-v1",
        "files": [{
            "relative_path": relative,
            "byte_count": byte_count,
            "sha256": sha256,
        } for relative, byte_count, sha256 in _LEGACY_IMPLEMENTATION_FILES],
        "complete_transitive_component_closure_claimed": False,
    }


def _reference(artifact_id: str, artifact_schema: str, raw: bytes):
    return {
        "schema": "scientific-artifact-reference@v1",
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "media_type": "application/json",
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _receipt_id(body: dict[str, Any]) -> str:
    return "bounded-rank3-1508504-replay-sha256-" + _sha256(
        b"autoTQFT\0bounded-rank3-1508504-replay@v1\0" +
        _canonical_bytes(body))


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        with open(SCHEMA_PATH, "rb") as handle:
            schema = CI.loads_exact_json(handle.read().decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay receipt schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def validate_receipt(document: dict[str, Any]) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise HistoricalRank3ReplayRejected(
            "historical replay receipt schema rejected the document") \
            from exc
    if (
            exact["receipt_id"] != _receipt_id(exact["body"]) or
            exact["body"]["authority"] != RECEIPT_AUTHORITY or
            exact["body"]["historical_implementation"] !=
                _legacy_implementation() or
            any(exact["body"][field] is not False
                for field in _FALSE_RECEIPT_AUTHORITIES)):
        raise HistoricalRank3ReplayRejected(
            "historical replay receipt crossed its zero-authority boundary")
    return exact


def _require_current_repository(repo: str) -> str:
    try:
        root = os.path.realpath(os.fspath(repo))
    except (TypeError, ValueError) as exc:
        raise HistoricalRank3ReplayRejected(
            "current historical-bridge repository is malformed") from exc
    if (
            root != _FROZEN_REPOSITORY_ROOT or
            os.path.realpath(CURRENT_RANK3.REPO) != root or
            os.path.realpath(CURRENT_BATCH.REPO) != root):
        raise HistoricalRank3ReplayRejected(
            "historical bridge modules do not share the current repository")
    return root


def _git_status(repo: str) -> str:
    try:
        completed = _PRODUCTION_SUBPROCESS_RUN(
            ["git", "status", "--porcelain=v2", "--branch",
             "--untracked-files=all"], cwd=repo, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    except OSError as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay could not inspect the legacy checkout") \
            from exc
    if completed.returncode != 0 or completed.stderr:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay could not inspect the legacy checkout")
    return completed.stdout


def _git_toplevel(repo: str) -> str:
    try:
        completed = _PRODUCTION_SUBPROCESS_RUN(
            ["git", "rev-parse", "--show-toplevel"], cwd=repo,
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True)
    except OSError as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay could not resolve the legacy checkout") \
            from exc
    if completed.returncode != 0 or completed.stderr:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay could not resolve the legacy checkout")
    return os.path.realpath(completed.stdout.strip())


def _git_ignored_prototype(repo: str) -> tuple[str, ...]:
    try:
        completed = _PRODUCTION_SUBPROCESS_RUN(
            ["git", "ls-files", "--others", "--ignored",
             "--exclude-standard", "-z", "--", "prototype"], cwd=repo,
            check=False, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay could not inspect ignored import bytes") \
            from exc
    if completed.returncode != 0 or completed.stderr:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay could not inspect ignored import bytes")
    try:
        return tuple(
            row.decode("utf-8") for row in completed.stdout.split(b"\0")
            if row)
    except UnicodeError as exc:
        raise HistoricalRank3ReplayRejected(
            "historical replay found a malformed ignored import path") \
            from exc


def _require_legacy_repository(repo: str) -> str:
    try:
        direct = os.path.abspath(os.fspath(repo))
        root = os.path.realpath(direct)
    except (TypeError, ValueError) as exc:
        raise HistoricalRank3ReplayRejected(
            "historical validator repository is malformed") from exc
    if direct != root or os.path.islink(direct) or not os.path.isdir(root):
        raise HistoricalRank3ReplayRejected(
            "historical validator repository must be a real directory")
    rows = _PRODUCTION_GIT_STATUS(root).splitlines()
    oid = [row.removeprefix("# branch.oid ")
           for row in rows if row.startswith("# branch.oid ")]
    head = [row.removeprefix("# branch.head ")
            for row in rows if row.startswith("# branch.head ")]
    dirty = [row for row in rows if not row.startswith("# ")]
    if (
            _PRODUCTION_GIT_TOPLEVEL(root) != root or
            oid != [LEGACY_COMMIT] or head != ["(detached)"] or dirty or
            _PRODUCTION_GIT_IGNORED_PROTOTYPE(root)):
        raise HistoricalRank3ReplayRejected(
            "historical validator must be the exact clean detached 1508504 "
            "root without ignored prototype import bytes")
    for relative, byte_count, sha256 in _LEGACY_IMPLEMENTATION_FILES:
        binding = _file_binding(root, relative)
        if binding != {
                "relative_path": relative,
                "byte_count": byte_count,
                "sha256": sha256}:
            raise HistoricalRank3ReplayDisagreement(
                "historical validator implementation bytes drifted")
    return root


def _within(base: str, path: str) -> bool:
    try:
        return os.path.commonpath([base, path]) == base
    except ValueError:
        return False


def _require_result_root(result_path: str, result_root: str,
                         current_repo: str, legacy_repo: str):
    try:
        root_direct = os.path.abspath(os.fspath(result_root))
        root = os.path.realpath(root_direct)
        path_direct = os.path.abspath(os.fspath(result_path))
        path = os.path.realpath(path_direct)
    except (TypeError, ValueError) as exc:
        raise HistoricalRank3ReplayRejected(
            "historical rank-three result path is malformed") from exc
    expected = os.path.join(root, CURRENT_RANK3.RESULT_FILE)
    if (
            root_direct != root or path_direct != path or
            os.path.islink(root_direct) or os.path.islink(path_direct) or
            not os.path.isdir(root) or not os.path.isfile(path) or
            path != expected):
        raise HistoricalRank3ReplayRejected(
            "historical rank-three result/root binding is invalid")
    if any(_within(protected, root) or _within(root, protected)
           for protected in (current_repo, legacy_repo)):
        raise HistoricalRank3ReplayRejected(
            "historical result root must be isolated from both code roots")
    return path, root


def _snapshot_tree(root: str) -> tuple[tuple[str, int, str], ...]:
    rows = []
    try:
        for directory, names, files in os.walk(root, followlinks=False):
            names.sort()
            files.sort()
            if any(os.path.islink(os.path.join(directory, name))
                   for name in names):
                raise HistoricalRank3ReplayRejected(
                    "historical result tree contains a linked directory")
            for name in files:
                path = os.path.join(directory, name)
                if os.path.islink(path) or not os.path.isfile(path):
                    raise HistoricalRank3ReplayRejected(
                        "historical result tree contains a non-regular file")
                with open(path, "rb") as handle:
                    raw = handle.read()
                rows.append((
                    os.path.relpath(path, root), len(raw), _sha256(raw)))
    except HistoricalRank3ReplayRejected:
        raise
    except OSError as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical result tree is unavailable") from exc
    return tuple(rows)


def _load_exact(path: str, label: str):
    try:
        return _PRODUCTION_CURRENT_LOAD_EXACT(path, label)
    except CURRENT_BATCH.BoundedCandidateBatchUnavailable as exc:
        raise HistoricalRank3ReplayUnavailable(str(exc)) from exc
    except CURRENT_BATCH.BoundedCandidateBatchRejected as exc:
        raise HistoricalRank3ReplayRejected(str(exc)) from exc


def _run_child(
        legacy_repo: str, result_path: str,
        runtime_binding: dict[str, Any]) -> bytes:
    environment = dict(os.environ)
    for key in tuple(environment):
        if (
                key == "PYTHONHOME" or key == "PYTHONPATH" or
                key.startswith("AUTOTQFT_EXTERNAL_") or
                key.startswith("AUTOTQFT_REFERENCE_") or
                key.startswith("AUTOTQFT_KB_")):
            environment.pop(key, None)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    try:
        completed = _PRODUCTION_SUBPROCESS_RUN(
            [runtime_binding["launcher"], "-I", "-B",
             _PRODUCTION_CHILD_PATH, legacy_repo, result_path],
            cwd=legacy_repo, env=environment, check=False,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except OSError as exc:
        raise HistoricalRank3ReplayUnavailable(
            "historical replay child could not start") from exc
    if completed.returncode != 0:
        raise HistoricalRank3ReplayRejected(
            "historical persisted validator rejected or failed")
    if completed.stderr:
        raise HistoricalRank3ReplayRejected(
            "historical replay child emitted unexpected diagnostics")
    return completed.stdout


def _parse_child_receipt(raw: bytes) -> dict[str, Any]:
    try:
        document = CI.loads_exact_json(raw.decode("ascii"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise HistoricalRank3ReplayRejected(
            "historical replay child receipt is not exact JSON") from exc
    if _canonical_bytes(document) != raw:
        raise HistoricalRank3ReplayRejected(
            "historical replay child receipt is not canonical")
    return validate_receipt(document)


def _expected_receipt(document, result_raw, validity, validity_raw,
                      projection_raw, runtime_receipt):
    body = {
        "authority": RECEIPT_AUTHORITY,
        "legacy_commit": LEGACY_COMMIT,
        "result": _reference(
            document["result_id"], document["schema"], result_raw),
        "validity": _reference(
            validity["validity_freeze_id"], validity["schema"], validity_raw),
        "historical_implementation": _legacy_implementation(),
        "historical_scientific_projection": {
            "byte_count": len(projection_raw),
            "sha256": _sha256(projection_raw),
        },
        "historical_replay_runtime": _copy_exact(runtime_receipt),
        "identity_occurrence_count": EXPECTED_OCCURRENCE_COUNT,
        "identity_occurrence_order_preserved": True,
        "execution_topology": {
            "persisted_validator_execution_count": 1,
            "full_archive_reopen_count": 1,
            "python_identity_validation_replay_count": 31,
            "candidate_c4_execution_count": 0,
            "candidate_c5_execution_count": 0,
            "candidate_julia_sp2_execution_count": 0,
            "complete_n_fibre_execution_count": 0,
        },
        **{field: False for field in _FALSE_RECEIPT_AUTHORITIES},
    }
    return {
        "schema": RECEIPT_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "receipt_id": _receipt_id(body),
        "body": body,
    }


class HistoricalRank3CandidateBatch:
    """Sealed process-local result of one full historical persisted replay."""

    __slots__ = ("_prepared", "_seal")

    def __init__(
            self, prepared, *, _token=None,
            _production_token=_PRODUCTION_SEAL,
            _nonproduction_token=_NONPRODUCTION_SEAL):
        if (
                _production_token is _nonproduction_token or
                _PRODUCTION_SEAL is not _production_token or
                _NONPRODUCTION_SEAL is not _nonproduction_token or
                globals().get("_PRODUCTION_CAPABILITY_SEAL") is not
                    _production_token or
                globals().get("_NONPRODUCTION_CAPABILITY_SEAL") is not
                    _nonproduction_token or
                (_token is not _production_token and
                 _token is not _nonproduction_token)):
            raise HistoricalRank3ReplayRejected(
                "historical candidate capability cannot be minted directly")
        self._prepared = prepared
        self._seal = _token

    def __reduce__(self):
        raise TypeError("historical candidate capability is process-local")

    @property
    def profile(self):
        return LEGACY_PROFILE

    @property
    def result_id(self):
        return self._prepared["result_id"]


_PRODUCTION_CAPABILITY_TYPE = HistoricalRank3CandidateBatch
_PRODUCTION_CAPABILITY_SEAL = _PRODUCTION_SEAL
_NONPRODUCTION_CAPABILITY_SEAL = _NONPRODUCTION_SEAL


def _require_candidate_batch_core(
        capability, *, capability_type, production_token):
    if (
            type(capability) is not capability_type or
            capability._seal is not production_token or
            capability._prepared.get("candidate_validation_profile") !=
                LEGACY_PROFILE):
        raise HistoricalRank3ReplayRejected(
            "production historical candidate capability is absent")
    return capability._prepared


def _require_nonproduction_candidate_batch(
        capability, *, _token=None,
        _capability_type=HistoricalRank3CandidateBatch,
        _production_token=_PRODUCTION_SEAL,
        _nonproduction_token=_NONPRODUCTION_SEAL):
    if (
            _production_token is _nonproduction_token or
            HistoricalRank3CandidateBatch is not _capability_type or
            _PRODUCTION_CAPABILITY_TYPE is not _capability_type or
            _PRODUCTION_SEAL is not _production_token or
            _PRODUCTION_CAPABILITY_SEAL is not _production_token or
            _NONPRODUCTION_SEAL is not _nonproduction_token or
            _NONPRODUCTION_CAPABILITY_SEAL is not _nonproduction_token or
            _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN or
            type(capability) is not _capability_type or
            capability._seal is not _nonproduction_token):
        raise HistoricalRank3ReplayRejected(
            "nonproduction historical candidate capability is absent")
    return capability._prepared


def _derive_prepared_without_fibre(document, result_raw):
    counts = {
        "enumerate_complete_fibre": 0,
        "validate_complete_fibre": 0,
        "replay_complete_fibre": 0,
    }
    originals = (
        FIBRE.enumerate_complete_fibre,
        FIBRE.validate_result,
        FIBRE.replay_result,
    )

    def forbidden_enumerate(*_args, **_kwargs):
        counts["enumerate_complete_fibre"] += 1
        raise HistoricalRank3ReplayRejected(
            "historical candidate derivation entered complete-N fibre")

    def forbidden_validate(*_args, **_kwargs):
        counts["validate_complete_fibre"] += 1
        raise HistoricalRank3ReplayRejected(
            "historical candidate derivation validated complete-N fibre")

    def forbidden_replay(*_args, **_kwargs):
        counts["replay_complete_fibre"] += 1
        raise HistoricalRank3ReplayRejected(
            "historical candidate derivation replayed complete-N fibre")

    FIBRE.enumerate_complete_fibre = forbidden_enumerate
    FIBRE.validate_result = forbidden_validate
    FIBRE.replay_result = forbidden_replay
    try:
        prepared = _PRODUCTION_CURRENT_DERIVE_PREPARED(document, result_raw)
    finally:
        (FIBRE.enumerate_complete_fibre, FIBRE.validate_result,
         FIBRE.replay_result) = originals
    if any(counts.values()):
        raise HistoricalRank3ReplayRejected(
            "historical candidate derivation entered complete-N fibre")
    return prepared, counts


_PRODUCTION_SUBPROCESS_RUN = subprocess.run
_PRODUCTION_GIT_STATUS = _git_status
_PRODUCTION_GIT_TOPLEVEL = _git_toplevel
_PRODUCTION_GIT_IGNORED_PROTOTYPE = _git_ignored_prototype
_PRODUCTION_RUNTIME_BINDING = _runtime_binding
_PRODUCTION_CHILD_PATH = _FROZEN_CHILD_PATH
_PRODUCTION_REQUIRE_CURRENT_REPOSITORY = _require_current_repository
_PRODUCTION_REQUIRE_LEGACY_REPOSITORY = _require_legacy_repository
_PRODUCTION_REQUIRE_RESULT_ROOT = _require_result_root
_PRODUCTION_SNAPSHOT_TREE = _snapshot_tree
_PRODUCTION_CURRENT_LOAD_EXACT = CURRENT_BATCH._load_exact
_PRODUCTION_CURRENT_PROJECTION = CURRENT_RANK3.scientific_projection
_PRODUCTION_CURRENT_DERIVE_PREPARED = CURRENT_BATCH._derive_prepared
_PRODUCTION_CURRENT_BATCH_GUARD = CURRENT_BATCH._require_production_callpoints
_PRODUCTION_FIBRE_ENUMERATE = FIBRE.enumerate_complete_fibre
_PRODUCTION_FIBRE_VALIDATE = FIBRE.validate_result
_PRODUCTION_FIBRE_REPLAY = FIBRE.replay_result
_PRODUCTION_RUN_CHILD = _run_child
_PRODUCTION_PARSE_CHILD_RECEIPT = _parse_child_receipt
_PRODUCTION_DERIVE_WITHOUT_FIBRE = _derive_prepared_without_fibre
_PRODUCTION_REQUIRE_CANDIDATE_CORE = _require_candidate_batch_core
_PRODUCTION_INTERNAL_CALLPOINTS = (
    _PRODUCTION_GIT_STATUS,
    _PRODUCTION_GIT_TOPLEVEL,
    _PRODUCTION_GIT_IGNORED_PROTOTYPE,
    _PRODUCTION_RUNTIME_BINDING,
    _PRODUCTION_REQUIRE_CURRENT_REPOSITORY,
    _PRODUCTION_REQUIRE_LEGACY_REPOSITORY,
    _PRODUCTION_REQUIRE_RESULT_ROOT,
    _PRODUCTION_SNAPSHOT_TREE,
    _PRODUCTION_RUN_CHILD,
    _PRODUCTION_PARSE_CHILD_RECEIPT,
    _PRODUCTION_DERIVE_WITHOUT_FIBRE,
    _PRODUCTION_REQUIRE_CANDIDATE_CORE,
)
_PRODUCTION_EXTERNAL_CALLPOINTS = (
    _PRODUCTION_SUBPROCESS_RUN,
    _PRODUCTION_CURRENT_LOAD_EXACT,
    _PRODUCTION_CURRENT_PROJECTION,
    _PRODUCTION_CURRENT_DERIVE_PREPARED,
    _PRODUCTION_CURRENT_BATCH_GUARD,
    _PRODUCTION_FIBRE_ENUMERATE,
    _PRODUCTION_FIBRE_VALIDATE,
    _PRODUCTION_FIBRE_REPLAY,
)


def _require_callpoints_core(
        _internal_expected=_PRODUCTION_INTERNAL_CALLPOINTS,
        _external_expected=_PRODUCTION_EXTERNAL_CALLPOINTS,
        _child_expected=_FROZEN_CHILD_PATH,
        _launcher_expected=_FROZEN_RUNTIME_LAUNCHER,
        _runtime_expected=_FROZEN_RUNTIME_EXECUTABLE,
        _runtime_key_expected=RUNTIME_ENVIRONMENT_KEY,
        _capability_type_expected=HistoricalRank3CandidateBatch,
        _production_seal_expected=_PRODUCTION_SEAL,
        _nonproduction_seal_expected=_NONPRODUCTION_SEAL):
    internal_current = (
        _git_status, _git_toplevel, _git_ignored_prototype,
        _runtime_binding, _require_current_repository,
        _require_legacy_repository,
        _require_result_root, _snapshot_tree, _run_child,
        _parse_child_receipt, _derive_prepared_without_fibre,
        _require_candidate_batch_core)
    internal_aliases = (
        _PRODUCTION_GIT_STATUS, _PRODUCTION_GIT_TOPLEVEL,
        _PRODUCTION_GIT_IGNORED_PROTOTYPE, _PRODUCTION_RUNTIME_BINDING,
        _PRODUCTION_REQUIRE_CURRENT_REPOSITORY,
        _PRODUCTION_REQUIRE_LEGACY_REPOSITORY,
        _PRODUCTION_REQUIRE_RESULT_ROOT, _PRODUCTION_SNAPSHOT_TREE,
        _PRODUCTION_RUN_CHILD, _PRODUCTION_PARSE_CHILD_RECEIPT,
        _PRODUCTION_DERIVE_WITHOUT_FIBRE,
        _PRODUCTION_REQUIRE_CANDIDATE_CORE)
    external_current = (
        subprocess.run, CURRENT_BATCH._load_exact,
        CURRENT_RANK3.scientific_projection, CURRENT_BATCH._derive_prepared,
        CURRENT_BATCH._require_production_callpoints,
        FIBRE.enumerate_complete_fibre, FIBRE.validate_result,
        FIBRE.replay_result)
    external_aliases = (
        _PRODUCTION_SUBPROCESS_RUN, _PRODUCTION_CURRENT_LOAD_EXACT,
        _PRODUCTION_CURRENT_PROJECTION, _PRODUCTION_CURRENT_DERIVE_PREPARED,
        _PRODUCTION_CURRENT_BATCH_GUARD, _PRODUCTION_FIBRE_ENUMERATE,
        _PRODUCTION_FIBRE_VALIDATE, _PRODUCTION_FIBRE_REPLAY)
    if (
            CHILD_PATH != _child_expected or
            _PRODUCTION_CHILD_PATH != _child_expected or
            _FROZEN_CHILD_PATH != _child_expected or
            RUNTIME_ENVIRONMENT_KEY != _runtime_key_expected or
            _FROZEN_RUNTIME_LAUNCHER != _launcher_expected or
            os.path.abspath(sys.executable) != _launcher_expected or
            _FROZEN_RUNTIME_EXECUTABLE != _runtime_expected or
            os.path.realpath(sys.executable) != _runtime_expected or
            _production_seal_expected is _nonproduction_seal_expected or
            _PRODUCTION_SEAL is not _production_seal_expected or
            _PRODUCTION_CAPABILITY_SEAL is not _production_seal_expected or
            _NONPRODUCTION_SEAL is not _nonproduction_seal_expected or
            _NONPRODUCTION_CAPABILITY_SEAL is not
                _nonproduction_seal_expected or
            HistoricalRank3CandidateBatch is not _capability_type_expected or
            _PRODUCTION_CAPABILITY_TYPE is not _capability_type_expected or
            len(internal_current) != len(_internal_expected) or
            len(internal_aliases) != len(_internal_expected) or
            len(external_current) != len(_external_expected) or
            len(external_aliases) != len(_external_expected) or
            any(actual is not expected for actual, expected in zip(
                internal_current, _internal_expected)) or
            any(alias is not expected for alias, expected in zip(
                internal_aliases, _internal_expected)) or
            any(actual is not expected for actual, expected in zip(
                external_current, _external_expected)) or
            any(alias is not expected for alias, expected in zip(
                external_aliases, _external_expected))):
        raise HistoricalRank3ReplayRejected(
            "historical replay production callpoint binding changed")
    try:
        _PRODUCTION_CURRENT_BATCH_GUARD()
    except (CURRENT_BATCH.BoundedCandidateBatchRejected,
            CURRENT_BATCH.BoundedCandidateBatchUnavailable,
            CURRENT_BATCH.BoundedCandidateBatchDisagreement) as exc:
        raise HistoricalRank3ReplayRejected(str(exc)) from exc


def _seal_guard(core):
    def guard():
        if (
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise HistoricalRank3ReplayRejected(
                "historical replay guard binding changed")
        core()
    return guard


_require_production_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_production_callpoints


def _make_public_require(
        core, guard, capability_type, production_token,
        nonproduction_token):
    def public(capability):
        if (
                require_candidate_batch is not public or
                _PRODUCTION_PUBLIC_REQUIRE is not public or
                _require_candidate_batch_core is not core or
                _PRODUCTION_REQUIRE_CANDIDATE_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                production_token is nonproduction_token or
                _PRODUCTION_SEAL is not production_token or
                _PRODUCTION_CAPABILITY_SEAL is not production_token or
                _NONPRODUCTION_SEAL is not nonproduction_token or
                _NONPRODUCTION_CAPABILITY_SEAL is not nonproduction_token or
                HistoricalRank3CandidateBatch is not capability_type or
                _PRODUCTION_CAPABILITY_TYPE is not capability_type):
            raise HistoricalRank3ReplayRejected(
                "historical candidate public capability binding changed")
        guard()
        return core(
            capability, capability_type=capability_type,
            production_token=production_token)
    return public


require_candidate_batch = _make_public_require(
    _PRODUCTION_REQUIRE_CANDIDATE_CORE, _PRODUCTION_GUARD,
    _PRODUCTION_CAPABILITY_TYPE, _PRODUCTION_CAPABILITY_SEAL,
    _NONPRODUCTION_CAPABILITY_SEAL)
_PRODUCTION_PUBLIC_REQUIRE = require_candidate_batch


def _reopen_candidate_batch_core(
        *, result_path: str, result_root: str, legacy_repo: str,
        repo: str = REPO) -> HistoricalRank3CandidateBatch:
    root = _PRODUCTION_REQUIRE_CURRENT_REPOSITORY(repo)
    historical_root = _PRODUCTION_REQUIRE_LEGACY_REPOSITORY(legacy_repo)
    path, candidate_root = _PRODUCTION_REQUIRE_RESULT_ROOT(
        result_path, result_root, root, historical_root)
    implementation_before = _bridge_implementation_binding(root)
    runtime_before = _PRODUCTION_RUNTIME_BINDING()
    tree_before = _PRODUCTION_SNAPSHOT_TREE(candidate_root)
    document, result_raw = _load_exact(path, "historical rank-three result")
    validity_path = os.path.join(candidate_root, CURRENT_RANK3.VALIDITY_FILE)
    validity, validity_raw = _load_exact(
        validity_path, "historical rank-three validity freeze")
    if (
            _sha256(result_raw) != EXPECTED_RESULT_SHA256 or
            document.get("result_id") != EXPECTED_RESULT_ID or
            _sha256(validity_raw) != EXPECTED_VALIDITY_SHA256 or
            document.get("body", {}).get("validity_freeze", {}).get(
                "sha256") != EXPECTED_VALIDITY_SHA256 or
            document.get("body", {}).get("implementation") !=
                _legacy_implementation() or
            validity.get("body", {}).get("implementation") !=
                _legacy_implementation()):
        raise HistoricalRank3ReplayDisagreement(
            "historical rank-three result differs from the exact registration")

    child_raw = _PRODUCTION_RUN_CHILD(
        historical_root, path, runtime_before)
    child_receipt = _PRODUCTION_PARSE_CHILD_RECEIPT(child_raw)

    # Reopen every moving boundary before minting the process-local capability.
    historical_after = _PRODUCTION_REQUIRE_LEGACY_REPOSITORY(historical_root)
    runtime_after = _PRODUCTION_RUNTIME_BINDING()
    document_after, result_raw_after = _load_exact(
        path, "historical rank-three result after replay")
    validity_after, validity_raw_after = _load_exact(
        validity_path, "historical rank-three validity after replay")
    if (
            historical_after != historical_root or
            runtime_after != runtime_before or
            _bridge_implementation_binding(root) != implementation_before or
            _PRODUCTION_SNAPSHOT_TREE(candidate_root) != tree_before or
            document_after != document or result_raw_after != result_raw or
            validity_after != validity or validity_raw_after != validity_raw):
        raise HistoricalRank3ReplayDisagreement(
            "historical replay inputs drifted during validation")

    try:
        current_projection = _PRODUCTION_CURRENT_PROJECTION(
            document, validity)
    except Exception as exc:
        raise HistoricalRank3ReplayRejected(
            "current rank-three scientific projection is unavailable") \
            from exc
    projection_raw = _canonical_bytes(current_projection)
    expected_receipt = _expected_receipt(
        document, result_raw, validity, validity_raw, projection_raw,
        runtime_before["receipt"])
    if child_receipt != expected_receipt:
        raise HistoricalRank3ReplayDisagreement(
            "historical and current scientific projections or replay joins "
            "disagree")

    try:
        prepared, fibre_counts = _PRODUCTION_DERIVE_WITHOUT_FIBRE(
            document, result_raw)
    except (CURRENT_BATCH.BoundedCandidateBatchRejected,
            CURRENT_BATCH.BoundedCandidateBatchUnavailable) as exc:
        raise HistoricalRank3ReplayRejected(str(exc)) from exc
    except CURRENT_BATCH.BoundedCandidateBatchDisagreement as exc:
        raise HistoricalRank3ReplayDisagreement(str(exc)) from exc
    multiplicities = tuple(
        len(group["candidate_occurrence_ordinals"])
        for group in prepared["groups"])
    if (
            any(fibre_counts.values()) or
            prepared["occurrence_count"] != EXPECTED_OCCURRENCE_COUNT or
            multiplicities != EXPECTED_GROUP_MULTIPLICITIES):
        raise HistoricalRank3ReplayDisagreement(
            "historical rank-three occurrence projection changed")
    prepared["candidate_validation_profile"] = LEGACY_PROFILE
    prepared["historical_replay_receipt"] = child_receipt
    prepared["historical_replay_implementation"] = implementation_before
    return _PRODUCTION_CAPABILITY_TYPE(
        prepared, _token=_PRODUCTION_CAPABILITY_SEAL)


_PRODUCTION_REOPEN_CORE = _reopen_candidate_batch_core


def _make_public_reopen(core, guard):
    def public(
            *, result_path: str, result_root: str, legacy_repo: str,
            repo: str = REPO) -> HistoricalRank3CandidateBatch:
        """Run the exact historical persisted validator once and seal."""
        if (
                reopen_candidate_batch is not public or
                _PRODUCTION_PUBLIC_REOPEN is not public or
                _reopen_candidate_batch_core is not core or
                _PRODUCTION_REOPEN_CORE is not core or
                _require_production_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise HistoricalRank3ReplayRejected(
                "historical replay public reopen binding changed")
        guard()
        return core(
            result_path=result_path, result_root=result_root,
            legacy_repo=legacy_repo, repo=repo)
    return public


reopen_candidate_batch = _make_public_reopen(
    _PRODUCTION_REOPEN_CORE, _PRODUCTION_GUARD)
_PRODUCTION_PUBLIC_REOPEN = reopen_candidate_batch


def _nonproduction_seal_prevalidated(
        prepared: dict[str, Any], receipt: dict[str, Any], *, _token=None):
    if _token is not _NONPRODUCTION_INJECTED_TEST_SEAM_TOKEN:
        raise HistoricalRank3ReplayRejected(
            "synthetic historical batch lacks its private test capability")
    exact = copy.deepcopy(prepared)
    exact["candidate_validation_profile"] = LEGACY_PROFILE
    exact["historical_replay_receipt"] = _copy_exact(receipt)
    exact["historical_replay_implementation"] = []
    return _PRODUCTION_CAPABILITY_TYPE(
        exact, _token=_NONPRODUCTION_CAPABILITY_SEAL)
