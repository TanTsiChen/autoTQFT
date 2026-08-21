#!/usr/bin/env python3
"""Explicit real Kac rank-15 prepared-record build and full reopen.

The default path never runs science.  ``--run-real-prepared-records`` is
required, together with a clean detached exact commit, the configured CPython
runtime, both pinned external Kac inputs, and a fresh output directory outside
the repository and source roots.

The real path calls the public v2 builder once, persists its canonical bundle,
then opens fresh primary and independent source sessions and calls the public
full-reopen route once.  The fixed denominator is all eleven records and all
four proof blobs per record.  There is no subset, timeout, memory, record-count,
or fibre parameter, and Python monitoring rejects any entry into the existing
complete-fibre routes.

Failed runs leave any already-created output bytes in place as diagnostics;
they mint no harness result and carry no final authority.  Successful stdout is
limited to the canonical bundle digest, verdict-inert process telemetry, and
explicit authority ceilings.  The durable bundle has no downstream authority;
the successful build and reopen capabilities are nonpersisted and process-local.
Neither one establishes category equivalence or benchmark completion.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import re
import resource
import subprocess
import sys
import tempfile
import time
from typing import Any, Iterator, Mapping

import canonical_identity as CI
import external_record_native_claim_profile_kac as SOURCE_PRIMARY
import external_record_native_claim_profile_kac_independent as SOURCE_INDEPENDENT
import kac_rank15_external_feedback as FEEDBACK
import kac_rank15_prepared_record_bundle_v2 as RECORD
import source_universe_kac as SOURCE_UNIVERSE


HERE = Path(__file__).resolve().parent
IMPORTED_REPO = str(HERE.parent)
SOURCE_REGISTRY_PATH = HERE.parent / "sources" / "manifest.json"

EXPECTED_RECORD_COUNT = 11
EXPECTED_PHYSICAL_BLOB_COUNT = 44
EXPECTED_FIBRE_CALL_COUNT = 0
RUNTIME_ENVIRONMENT_KEY = "AUTOTQFT_PYTHON"
SOURCE_ENVIRONMENT_KEYS = (
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
)
_HEX40 = re.compile(r"^[0-9a-f]{40}$")

_LOCAL_MODULE_PATHS = (
    (CI, "prototype/canonical_identity.py"),
    (SOURCE_PRIMARY, "prototype/external_record_native_claim_profile_kac.py"),
    (SOURCE_INDEPENDENT,
     "prototype/external_record_native_claim_profile_kac_independent.py"),
    (FEEDBACK, "prototype/kac_rank15_external_feedback.py"),
    (RECORD, "prototype/kac_rank15_prepared_record_bundle_v2.py"),
    (SOURCE_UNIVERSE, "prototype/source_universe_kac.py"),
)

_FORBIDDEN_FIBRE_CALLPOINTS = (
    ("public_full_cohort", FEEDBACK.run_full_cohort),
    ("full_cohort_core", FEEDBACK._execute_core),
    ("complete_fibre_core", FEEDBACK._execute_fibre_core),
    ("kac_fibre_adapter", FEEDBACK._run_fibre),
    ("complete_fibre_enumerator", FEEDBACK.FIBRE.enumerate_complete_fibre),
)


class KacRank15PreparedRecordRealIntegrationRejected(RuntimeError):
    """The explicit real prepared-record harness crossed its contract."""


def _reject(message: str) -> None:
    raise KacRank15PreparedRecordRealIntegrationRejected(message)


def _within(base: str, candidate: str) -> bool:
    try:
        return os.path.commonpath([base, candidate]) == base
    except ValueError:
        return False


def _same_file(left: str, right: str) -> bool:
    try:
        return os.path.samefile(left, right)
    except (OSError, TypeError, ValueError):
        return False


def _read_bytes(path: str, label: str) -> bytes:
    try:
        return Path(path).read_bytes()
    except OSError as exc:
        raise KacRank15PreparedRecordRealIntegrationRejected(
            label + " bytes are unavailable") from exc


def _file_sha256(path: str, label: str) -> str:
    return hashlib.sha256(_PRODUCTION_READ_BYTES(path, label)).hexdigest()


def _runtime_fingerprint(executable: str) -> str:
    body = {
        "implementation": sys.implementation.name,
        "cache_tag": sys.implementation.cache_tag,
        "version": list(sys.version_info[:5]),
        "executable_sha256": _PRODUCTION_FILE_SHA256(
            executable, "configured Python runtime"),
    }
    return _PRODUCTION_SHA256(
        _PRODUCTION_CANONICAL_BYTES(body)).hexdigest()


def _exact_external_file(
        path: str, environment: Mapping[str, str], key: str,
        repo: str) -> str:
    if type(path) is not str or not path:
        _PRODUCTION_REJECT("Kac prepared-record source path is absent for " + key)
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    configured = environment.get(key, "")
    if (
            type(configured) is not str or not configured or
            direct != resolved or os.path.islink(direct) or
            not os.path.isfile(resolved) or
            not _PRODUCTION_SAME_FILE(resolved, configured) or
            _PRODUCTION_WITHIN(repo, resolved)):
        _PRODUCTION_REJECT(
            "Kac prepared-record external source binding is not exact for " +
            key)
    return resolved


def _require_execution_binding(
        *, repo: str, source_capture: str, validation_derived: str,
        environment: Mapping[str, str]) -> dict[str, str]:
    if type(repo) is not str or not repo:
        _PRODUCTION_REJECT("Kac prepared-record repository root is absent")
    requested_repo = os.path.realpath(os.path.abspath(repo))
    imported_repo = os.path.realpath(IMPORTED_REPO)
    if (
            requested_repo != imported_repo or
            os.path.realpath(os.getcwd()) != imported_repo or
            _PRODUCTION_RECORD_REQUIRE_REPOSITORY(requested_repo) !=
                imported_repo):
        _PRODUCTION_REJECT(
            "Kac prepared-record requested, imported, and working roots differ")
    for module, relative in _FROZEN_LOCAL_MODULE_PATHS:
        if os.path.realpath(module.__file__) != os.path.realpath(
                os.path.join(imported_repo, *relative.split("/"))):
            _PRODUCTION_REJECT(
                "Kac prepared-record imported module escaped the repository")
    if (
            os.path.realpath(SOURCE_REGISTRY_PATH) != os.path.realpath(
                os.path.join(imported_repo, "sources", "manifest.json")) or
            os.path.realpath(FEEDBACK.SOURCE_REGISTRY_PATH) !=
                os.path.realpath(SOURCE_REGISTRY_PATH)):
        _PRODUCTION_REJECT(
            "Kac prepared-record source registry escaped the repository")

    configured_python = environment.get(RUNTIME_ENVIRONMENT_KEY, "")
    if (
            sys.implementation.name != "cpython" or
            sys.version_info[:2] != (3, 12) or
            sys.flags.optimize != 0 or
            type(configured_python) is not str or not configured_python or
            not _PRODUCTION_SAME_FILE(configured_python, sys.executable)):
        _PRODUCTION_REJECT(
            "Kac prepared-record configured CPython runtime is not exact")
    runtime = os.path.realpath(sys.executable)
    capture = _PRODUCTION_EXACT_EXTERNAL_FILE(
        source_capture, environment, SOURCE_ENVIRONMENT_KEYS[0], imported_repo)
    derived = _PRODUCTION_EXACT_EXTERNAL_FILE(
        validation_derived, environment, SOURCE_ENVIRONMENT_KEYS[1],
        imported_repo)
    if _PRODUCTION_SAME_FILE(capture, derived):
        _PRODUCTION_REJECT(
            "Kac prepared-record capture and derived inputs are not distinct")
    return {
        "repo": imported_repo,
        "source_capture": capture,
        "source_capture_sha256": _PRODUCTION_FILE_SHA256(
            capture, "Kac source capture"),
        "validation_derived": derived,
        "validation_derived_sha256": _PRODUCTION_FILE_SHA256(
            derived, "Kac validation-derived input"),
        "runtime": runtime,
        "runtime_fingerprint_sha256": _PRODUCTION_RUNTIME_FINGERPRINT(runtime),
    }


def _require_same_execution_files(binding: Mapping[str, str]) -> None:
    if (
            _PRODUCTION_FILE_SHA256(
                binding["source_capture"], "Kac source capture") !=
                binding["source_capture_sha256"] or
            _PRODUCTION_FILE_SHA256(
                binding["validation_derived"],
                "Kac validation-derived input") !=
                binding["validation_derived_sha256"] or
            _PRODUCTION_RUNTIME_FINGERPRINT(binding["runtime"]) !=
                binding["runtime_fingerprint_sha256"]):
        _PRODUCTION_REJECT(
            "Kac prepared-record source or runtime bytes changed during the run")


def _git(arguments: list[str], repo: str) -> tuple[int, bytes, bytes]:
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    return completed.returncode, completed.stdout, completed.stderr


def _require_clean_detached_exact_commit(
        repo: str, expected_commit: str) -> tuple[str, str]:
    root = os.path.realpath(os.path.abspath(repo))
    if type(expected_commit) is not str or _HEX40.fullmatch(
            expected_commit) is None:
        _PRODUCTION_REJECT("Kac prepared-record expected commit is malformed")
    status, raw_top, _ = _PRODUCTION_GIT(
        ["rev-parse", "--show-toplevel"], root)
    status_head, raw_head, _ = _PRODUCTION_GIT(
        ["rev-parse", "HEAD"], root)
    status_symbolic, raw_symbolic, _ = _PRODUCTION_GIT(
        ["symbolic-ref", "--quiet", "HEAD"], root)
    status_dirty, raw_dirty, _ = _PRODUCTION_GIT(
        ["status", "--porcelain=v1", "-z", "--untracked-files=all"], root)
    try:
        top = os.path.realpath(raw_top.decode("utf-8").strip())
        commit = raw_head.decode("ascii").strip()
    except UnicodeError as exc:
        raise KacRank15PreparedRecordRealIntegrationRejected(
            "Kac prepared-record Git state is not exact text") from exc
    if (
            status != 0 or status_head != 0 or status_symbolic != 1 or
            status_dirty != 0 or raw_symbolic or raw_dirty or
            top != root or commit != expected_commit or
            _HEX40.fullmatch(commit) is None):
        _PRODUCTION_REJECT(
            "Kac prepared-record real run requires the clean detached exact commit")
    return root, commit


def _require_same_clean_detached_commit(
        repo: str, expected_commit: str) -> None:
    end_repo, end_commit = _PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT(
        repo, expected_commit)
    if end_repo != repo or end_commit != expected_commit:
        _PRODUCTION_REJECT(
            "Kac prepared-record checkout changed during the real run")


def _require_fresh_external_output(
        path: str, repo: str, source_capture: str,
        validation_derived: str) -> str:
    if type(path) is not str or not path:
        _PRODUCTION_REJECT("Kac prepared-record real output path is absent")
    direct = os.path.abspath(path)
    parent = os.path.dirname(direct)
    resolved = os.path.join(os.path.realpath(parent), os.path.basename(direct))
    source_roots = {
        os.path.realpath(os.path.dirname(source_capture)),
        os.path.realpath(os.path.dirname(validation_derived)),
    }
    if (
            direct != resolved or os.path.lexists(direct) or
            not os.path.isdir(parent) or os.path.islink(parent) or
            _PRODUCTION_WITHIN(os.path.realpath(repo), resolved) or
            any(_PRODUCTION_WITHIN(root, resolved) for root in source_roots)):
        _PRODUCTION_REJECT(
            "Kac prepared-record output must be fresh and outside repo/source roots")
    return resolved


def _load_source_registry() -> dict[str, Any]:
    try:
        raw = _PRODUCTION_READ_BYTES(
            str(SOURCE_REGISTRY_PATH), "Kac source registry")
        document = _PRODUCTION_LOADS_EXACT_JSON(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRealIntegrationRejected(
            "Kac source registry is not strict exact JSON") from exc
    if not isinstance(document, dict):
        _PRODUCTION_REJECT("Kac source registry is not an exact object")
    return document


@contextmanager
def _live_sessions(binding: Mapping[str, str]) -> Iterator[tuple[Any, Any]]:
    with tempfile.TemporaryDirectory(
            prefix="autotqft-kac-rank15-prepared-v2-") as temporary:
        scratch = os.path.realpath(temporary)
        source_roots = {
            os.path.realpath(os.path.dirname(binding["source_capture"])),
            os.path.realpath(os.path.dirname(binding["validation_derived"])),
        }
        if (
                _PRODUCTION_WITHIN(binding["repo"], scratch) or
                any(_PRODUCTION_WITHIN(root, scratch)
                    for root in source_roots)):
            _PRODUCTION_REJECT(
                "Kac prepared-record scratch entered repo/source roots")
        registry = _PRODUCTION_LOAD_SOURCE_REGISTRY()
        universe = _PRODUCTION_GENERATE_SOURCE_UNIVERSE(
            binding["source_capture"], binding["validation_derived"],
            scratch, registry)
        primary = _PRODUCTION_PRIMARY_SESSION_TYPE(
            universe, capture_path=binding["source_capture"],
            artifact_root=scratch, source_registry=registry)
        independent = _PRODUCTION_INDEPENDENT_SESSION_TYPE(
            universe, capture_path=binding["source_capture"],
            artifact_root=scratch, source_registry=registry)
        yield primary, independent


class _ForbiddenFibreCallpoints:
    """Observe and reject fibre-route entry without replacing production."""

    def __init__(self) -> None:
        self._entered: list[str] = []
        self._enabled_codes: list[Any] = []
        self._tool_id = None
        self._owns_tool_id = False
        self._labels = {
            function.__code__: label
            for label, function in _FROZEN_FORBIDDEN_FIBRE_CALLPOINTS
        }

    @property
    def entered(self) -> tuple[str, ...]:
        return tuple(self._entered)

    def _on_start(self, code, _instruction_offset):
        label = self._labels.get(code, "unknown_fibre_callpoint")
        self._entered.append(label)
        _PRODUCTION_REJECT(
            "Kac prepared-record real run entered forbidden " + label)

    def __enter__(self):
        monitoring = getattr(sys, "monitoring", None)
        if monitoring is None:
            _PRODUCTION_REJECT(
                "Kac prepared-record fibre guard requires CPython 3.12")
        self._tool_id = monitoring.PROFILER_ID
        try:
            monitoring.use_tool_id(
                self._tool_id, "autotqft-kac-rank15-prepared-zero-fibre")
            self._owns_tool_id = True
            monitoring.register_callback(
                self._tool_id, monitoring.events.PY_START, self._on_start)
            for code in self._labels:
                monitoring.set_local_events(
                    self._tool_id, code, monitoring.events.PY_START)
                self._enabled_codes.append(code)
        except BaseException:
            self._release()
            raise
        return self

    def _release(self) -> None:
        monitoring = getattr(sys, "monitoring", None)
        if (
                monitoring is None or self._tool_id is None or
                not self._owns_tool_id):
            self._tool_id = None
            return
        for code in self._enabled_codes:
            monitoring.set_local_events(
                self._tool_id, code, monitoring.events.NO_EVENTS)
        self._enabled_codes.clear()
        monitoring.register_callback(
            self._tool_id, monitoring.events.PY_START, None)
        try:
            monitoring.free_tool_id(self._tool_id)
        finally:
            self._tool_id = None
            self._owns_tool_id = False

    def __exit__(self, _exception_type, _exception, _traceback):
        self._release()
        return False


def _load_canonical_bundle(path: str) -> tuple[dict[str, Any], bytes]:
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    if (
            direct != resolved or os.path.islink(direct) or
            not os.path.isfile(resolved) or
            os.path.basename(direct) != _FROZEN_BUNDLE_FILE):
        _PRODUCTION_REJECT(
            "Kac prepared-record canonical bundle is unavailable")
    raw = _PRODUCTION_READ_BYTES(resolved, "Kac prepared-record bundle")
    try:
        document = _PRODUCTION_LOADS_EXACT_JSON(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise KacRank15PreparedRecordRealIntegrationRejected(
            "Kac prepared-record bundle is not strict exact JSON") from exc
    if raw != _PRODUCTION_CANONICAL_BYTES(document):
        _PRODUCTION_REJECT(
            "Kac prepared-record bundle is not canonical JSON")
    return document, raw


def _assert_complete_bundle(document: Any) -> dict[str, Any]:
    if not isinstance(document, dict) or set(document) != {
            "schema", "canonicalizer", "digest_algorithm", "bundle_id",
            "body"}:
        _PRODUCTION_REJECT(
            "Kac prepared-record canonical envelope changed")
    body = document["body"]
    if not isinstance(body, dict) or set(body) != {
            "authority", "manifest", "source_registry", "record_count",
            "ordered_record_ids", "records", "counters", "execution_scope",
            "authority_boundaries"}:
        _PRODUCTION_REJECT(
            "Kac prepared-record canonical body changed")
    manifest = _PRODUCTION_LOAD_MANIFEST()
    expected_ids = [
        row["record_id"] for row in manifest["body"]["cohort"]["records"]]
    rows = body["records"]
    expected_counters = {
        "source_profile_build_count": EXPECTED_RECORD_COUNT,
        "independent_source_replay_count": EXPECTED_RECORD_COUNT,
        "exact_n_derivation_count": EXPECTED_RECORD_COUNT,
        "n_validity_replay_count": EXPECTED_RECORD_COUNT,
        "canonical_proposal_count": EXPECTED_RECORD_COUNT,
        "canonical_validator_count": EXPECTED_RECORD_COUNT,
        "canonical_physical_blob_count": EXPECTED_PHYSICAL_BLOB_COUNT,
        "complete_fibre_call_count": EXPECTED_FIBRE_CALL_COUNT,
    }
    expected_scope = {
        "complete_frozen_eleven_record_denominator": True,
        "source_order_and_occurrence_retained": True,
        "cross_process_reopen_replays_source_n_and_canonical_validator": True,
        "cross_process_reopen_calls_canonical_proposer": False,
        "sealed_process_local_capability_required": True,
        "prepared_subject_cache_profile": "UNACTIVATED_INTERFACE_ONLY",
    }
    if (
            document["schema"] != _FROZEN_RECORD_SCHEMA or
            document["canonicalizer"] != "autotqft-exact-json@v1" or
            document["digest_algorithm"] != "sha256" or
            type(document["bundle_id"]) is not str or
            not document["bundle_id"].startswith(_FROZEN_BUNDLE_PREFIX) or
            body["authority"] != _FROZEN_SERIALIZED_AUTHORITY or
            body["record_count"] != EXPECTED_RECORD_COUNT or
            body["ordered_record_ids"] != expected_ids or
            not isinstance(rows, list) or len(rows) != EXPECTED_RECORD_COUNT or
            [row.get("record_id") for row in rows] != expected_ids or
            [row.get("record_ordinal") for row in rows] !=
                list(range(1, EXPECTED_RECORD_COUNT + 1)) or
            sum(len(row.get("canonical_blobs", {})) for row in rows) !=
                EXPECTED_PHYSICAL_BLOB_COUNT or
            any(set(row.get("canonical_blobs", {})) !=
                set(_FROZEN_PHYSICAL_BLOB_NAMES) for row in rows) or
            body["counters"] != expected_counters or
            body["execution_scope"] != expected_scope or
            body["authority_boundaries"] != {
                field: False for field in _FROZEN_FALSE_AUTHORITIES}):
        _PRODUCTION_REJECT(
            "Kac prepared-record 11-record/44-blob zero-fibre boundary changed")
    return document


def _assert_capability_alignment(
        document: Mapping[str, Any], build_capability: Any,
        reopen_capability: Any) -> None:
    built = _PRODUCTION_REQUIRE_PREPARED(build_capability)
    reopened = _PRODUCTION_REQUIRE_PREPARED(reopen_capability)
    expected_ids = document["body"]["ordered_record_ids"]
    if (
            built != reopened or
            built.get("bundle_id") != document["bundle_id"] or
            [row.get("record_id") for row in built.get("records", [])] !=
                expected_ids or
            len(built.get("records", [])) != EXPECTED_RECORD_COUNT):
        _PRODUCTION_REJECT(
            "Kac prepared-record build and full-reopen capabilities disagree")


def _usage_snapshot():
    return (
        resource.getrusage(resource.RUSAGE_SELF),
        resource.getrusage(resource.RUSAGE_CHILDREN),
    )


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "build and fully reopen the real Kac rank-15 prepared-record "
            "bundle over all eleven records and zero fibres"))
    parser.add_argument("--repo", required=True)
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--source-capture", required=True)
    parser.add_argument("--validation-derived", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument(
        "--run-real-prepared-records", action="store_true",
        help="explicitly authorize this non-routine 11-record real run")
    return parser


# Freeze every direct orchestration dependency before the public CLI exists.
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_SHA256 = hashlib.sha256
_PRODUCTION_BUILD = RECORD.build_prepared_record_bundle
_PRODUCTION_REOPEN = RECORD.reopen_prepared_record_bundle
_PRODUCTION_REQUIRE_PREPARED = RECORD.require_prepared_cohort
_PRODUCTION_RECORD_REQUIRE_REPOSITORY = RECORD._require_repository
_PRODUCTION_RECORD_GUARD_DEFINITION = RECORD._require_production_callpoints
_PRODUCTION_RECORD_GUARD_ALIAS = RECORD._PRODUCTION_GUARD
_PRODUCTION_LOAD_MANIFEST = FEEDBACK.load_manifest
_PRODUCTION_GENERATE_SOURCE_UNIVERSE = SOURCE_UNIVERSE.generate
_PRODUCTION_PRIMARY_SESSION_TYPE = SOURCE_PRIMARY.KacNativeClaimSession
_PRODUCTION_INDEPENDENT_SESSION_TYPE = (
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession)
_PRODUCTION_PRIMARY_SESSION_INIT = SOURCE_PRIMARY.KacNativeClaimSession.__init__
_PRODUCTION_INDEPENDENT_SESSION_INIT = (
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession.__init__)
_PRODUCTION_REJECT = _reject
_PRODUCTION_WITHIN = _within
_PRODUCTION_SAME_FILE = _same_file
_PRODUCTION_READ_BYTES = _read_bytes
_PRODUCTION_FILE_SHA256 = _file_sha256
_PRODUCTION_RUNTIME_FINGERPRINT = _runtime_fingerprint
_PRODUCTION_EXACT_EXTERNAL_FILE = _exact_external_file
_PRODUCTION_REQUIRE_EXECUTION_BINDING = _require_execution_binding
_PRODUCTION_REQUIRE_SAME_EXECUTION_FILES = _require_same_execution_files
_PRODUCTION_GIT = _git
_PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT = (
    _require_clean_detached_exact_commit)
_PRODUCTION_REQUIRE_SAME_CLEAN_DETACHED_COMMIT = (
    _require_same_clean_detached_commit)
_PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT = _require_fresh_external_output
_PRODUCTION_LOAD_SOURCE_REGISTRY = _load_source_registry
_PRODUCTION_LIVE_SESSIONS = _live_sessions
_PRODUCTION_FIBRE_GUARD_TYPE = _ForbiddenFibreCallpoints
_PRODUCTION_FIBRE_GUARD_INIT = _ForbiddenFibreCallpoints.__init__
_PRODUCTION_FIBRE_GUARD_ENTER = _ForbiddenFibreCallpoints.__enter__
_PRODUCTION_FIBRE_GUARD_EXIT = _ForbiddenFibreCallpoints.__exit__
_PRODUCTION_FIBRE_GUARD_ON_START = _ForbiddenFibreCallpoints._on_start
_PRODUCTION_FIBRE_GUARD_RELEASE = _ForbiddenFibreCallpoints._release
_PRODUCTION_FIBRE_GUARD_ENTERED = _ForbiddenFibreCallpoints.entered.fget
_PRODUCTION_LOAD_CANONICAL_BUNDLE = _load_canonical_bundle
_PRODUCTION_ASSERT_COMPLETE_BUNDLE = _assert_complete_bundle
_PRODUCTION_ASSERT_CAPABILITY_ALIGNMENT = _assert_capability_alignment
_PRODUCTION_USAGE_SNAPSHOT = _usage_snapshot
_PRODUCTION_ARGUMENT_PARSER = _argument_parser

_FROZEN_LOCAL_MODULE_PATHS = _LOCAL_MODULE_PATHS
_FROZEN_FORBIDDEN_FIBRE_CALLPOINTS = _FORBIDDEN_FIBRE_CALLPOINTS
_FROZEN_RECORD_PUBLIC_BUILD = RECORD._PRODUCTION_PUBLIC_BUILD
_FROZEN_RECORD_PUBLIC_REOPEN = RECORD._PRODUCTION_PUBLIC_REOPEN
_FROZEN_RECORD_GUARD_DEFINITION = RECORD._require_production_callpoints
_FROZEN_RECORD_GUARD_ALIAS = RECORD._PRODUCTION_GUARD
_FROZEN_RECORD_SCHEMA = RECORD.SCHEMA
_FROZEN_BUNDLE_PREFIX = RECORD.BUNDLE_PREFIX
_FROZEN_BUNDLE_FILE = RECORD.BUNDLE_FILE
_FROZEN_PHYSICAL_BLOB_NAMES = RECORD.PHYSICAL_BLOB_NAMES
_FROZEN_SERIALIZED_AUTHORITY = RECORD.SERIALIZED_AUTHORITY
_FROZEN_FALSE_AUTHORITIES = RECORD._FALSE_AUTHORITIES
_FROZEN_RECORD_REPO = RECORD.REPO
_FROZEN_IMPORTED_REPO = IMPORTED_REPO
_FROZEN_SOURCE_REGISTRY_PATH = SOURCE_REGISTRY_PATH
_FROZEN_HEX40 = _HEX40
_FROZEN_RUNTIME_ENVIRONMENT_KEY = RUNTIME_ENVIRONMENT_KEY
_FROZEN_SOURCE_ENVIRONMENT_KEYS = SOURCE_ENVIRONMENT_KEYS

_FROZEN_CALLPOINTS = (
    CI.canonical_bytes,
    CI.loads_exact_json,
    hashlib.sha256,
    RECORD.build_prepared_record_bundle,
    RECORD.reopen_prepared_record_bundle,
    RECORD.require_prepared_cohort,
    RECORD._require_repository,
    RECORD._require_production_callpoints,
    RECORD._PRODUCTION_GUARD,
    FEEDBACK.load_manifest,
    SOURCE_UNIVERSE.generate,
    SOURCE_PRIMARY.KacNativeClaimSession,
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
    SOURCE_PRIMARY.KacNativeClaimSession.__init__,
    SOURCE_INDEPENDENT.KacNativeClaimReplaySession.__init__,
    _reject,
    _within,
    _same_file,
    _read_bytes,
    _file_sha256,
    _runtime_fingerprint,
    _exact_external_file,
    _require_execution_binding,
    _require_same_execution_files,
    _git,
    _require_clean_detached_exact_commit,
    _require_same_clean_detached_commit,
    _require_fresh_external_output,
    _load_source_registry,
    _live_sessions,
    _ForbiddenFibreCallpoints,
    _ForbiddenFibreCallpoints.__init__,
    _ForbiddenFibreCallpoints.__enter__,
    _ForbiddenFibreCallpoints.__exit__,
    _ForbiddenFibreCallpoints._on_start,
    _ForbiddenFibreCallpoints._release,
    _ForbiddenFibreCallpoints.entered.fget,
    _load_canonical_bundle,
    _assert_complete_bundle,
    _assert_capability_alignment,
    _usage_snapshot,
    _argument_parser,
)


def _require_callpoints_core(_expected=_FROZEN_CALLPOINTS) -> None:
    definitions = (
        CI.canonical_bytes,
        CI.loads_exact_json,
        hashlib.sha256,
        RECORD.build_prepared_record_bundle,
        RECORD.reopen_prepared_record_bundle,
        RECORD.require_prepared_cohort,
        RECORD._require_repository,
        RECORD._require_production_callpoints,
        RECORD._PRODUCTION_GUARD,
        FEEDBACK.load_manifest,
        SOURCE_UNIVERSE.generate,
        SOURCE_PRIMARY.KacNativeClaimSession,
        SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
        SOURCE_PRIMARY.KacNativeClaimSession.__init__,
        SOURCE_INDEPENDENT.KacNativeClaimReplaySession.__init__,
        _reject,
        _within,
        _same_file,
        _read_bytes,
        _file_sha256,
        _runtime_fingerprint,
        _exact_external_file,
        _require_execution_binding,
        _require_same_execution_files,
        _git,
        _require_clean_detached_exact_commit,
        _require_same_clean_detached_commit,
        _require_fresh_external_output,
        _load_source_registry,
        _live_sessions,
        _ForbiddenFibreCallpoints,
        _ForbiddenFibreCallpoints.__init__,
        _ForbiddenFibreCallpoints.__enter__,
        _ForbiddenFibreCallpoints.__exit__,
        _ForbiddenFibreCallpoints._on_start,
        _ForbiddenFibreCallpoints._release,
        _ForbiddenFibreCallpoints.entered.fget,
        _load_canonical_bundle,
        _assert_complete_bundle,
        _assert_capability_alignment,
        _usage_snapshot,
        _argument_parser,
    )
    aliases = (
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_LOADS_EXACT_JSON,
        _PRODUCTION_SHA256,
        _PRODUCTION_BUILD,
        _PRODUCTION_REOPEN,
        _PRODUCTION_REQUIRE_PREPARED,
        _PRODUCTION_RECORD_REQUIRE_REPOSITORY,
        _PRODUCTION_RECORD_GUARD_DEFINITION,
        _PRODUCTION_RECORD_GUARD_ALIAS,
        _PRODUCTION_LOAD_MANIFEST,
        _PRODUCTION_GENERATE_SOURCE_UNIVERSE,
        _PRODUCTION_PRIMARY_SESSION_TYPE,
        _PRODUCTION_INDEPENDENT_SESSION_TYPE,
        _PRODUCTION_PRIMARY_SESSION_INIT,
        _PRODUCTION_INDEPENDENT_SESSION_INIT,
        _PRODUCTION_REJECT,
        _PRODUCTION_WITHIN,
        _PRODUCTION_SAME_FILE,
        _PRODUCTION_READ_BYTES,
        _PRODUCTION_FILE_SHA256,
        _PRODUCTION_RUNTIME_FINGERPRINT,
        _PRODUCTION_EXACT_EXTERNAL_FILE,
        _PRODUCTION_REQUIRE_EXECUTION_BINDING,
        _PRODUCTION_REQUIRE_SAME_EXECUTION_FILES,
        _PRODUCTION_GIT,
        _PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT,
        _PRODUCTION_REQUIRE_SAME_CLEAN_DETACHED_COMMIT,
        _PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT,
        _PRODUCTION_LOAD_SOURCE_REGISTRY,
        _PRODUCTION_LIVE_SESSIONS,
        _PRODUCTION_FIBRE_GUARD_TYPE,
        _PRODUCTION_FIBRE_GUARD_INIT,
        _PRODUCTION_FIBRE_GUARD_ENTER,
        _PRODUCTION_FIBRE_GUARD_EXIT,
        _PRODUCTION_FIBRE_GUARD_ON_START,
        _PRODUCTION_FIBRE_GUARD_RELEASE,
        _PRODUCTION_FIBRE_GUARD_ENTERED,
        _PRODUCTION_LOAD_CANONICAL_BUNDLE,
        _PRODUCTION_ASSERT_COMPLETE_BUNDLE,
        _PRODUCTION_ASSERT_CAPABILITY_ALIGNMENT,
        _PRODUCTION_USAGE_SNAPSHOT,
        _PRODUCTION_ARGUMENT_PARSER,
    )
    if (
            len(definitions) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                definitions, _expected)) or
            any(actual is not expected for actual, expected in zip(
                aliases, _expected)) or
            RECORD._PRODUCTION_PUBLIC_BUILD is not _FROZEN_RECORD_PUBLIC_BUILD or
            RECORD._PRODUCTION_PUBLIC_REOPEN is not
                _FROZEN_RECORD_PUBLIC_REOPEN or
            RECORD._require_production_callpoints is not
                _FROZEN_RECORD_GUARD_DEFINITION or
            RECORD._PRODUCTION_GUARD is not _FROZEN_RECORD_GUARD_ALIAS or
            RECORD.SCHEMA != _FROZEN_RECORD_SCHEMA or
            RECORD.BUNDLE_PREFIX != _FROZEN_BUNDLE_PREFIX or
            RECORD.BUNDLE_FILE != _FROZEN_BUNDLE_FILE or
            RECORD.PHYSICAL_BLOB_NAMES != _FROZEN_PHYSICAL_BLOB_NAMES or
            RECORD.SERIALIZED_AUTHORITY != _FROZEN_SERIALIZED_AUTHORITY or
            RECORD._FALSE_AUTHORITIES != _FROZEN_FALSE_AUTHORITIES or
            RECORD.RECORD_COUNT != EXPECTED_RECORD_COUNT or
            RECORD.REPO != _FROZEN_RECORD_REPO or
            IMPORTED_REPO != _FROZEN_IMPORTED_REPO or
            SOURCE_REGISTRY_PATH != _FROZEN_SOURCE_REGISTRY_PATH or
            _HEX40 is not _FROZEN_HEX40 or
            RUNTIME_ENVIRONMENT_KEY != _FROZEN_RUNTIME_ENVIRONMENT_KEY or
            SOURCE_ENVIRONMENT_KEYS != _FROZEN_SOURCE_ENVIRONMENT_KEYS or
            _LOCAL_MODULE_PATHS is not _FROZEN_LOCAL_MODULE_PATHS or
            _FORBIDDEN_FIBRE_CALLPOINTS is not
                _FROZEN_FORBIDDEN_FIBRE_CALLPOINTS or
            any(
                getattr(owner, name) is not function
                for (label, function), (owner, name) in zip(
                    _FROZEN_FORBIDDEN_FIBRE_CALLPOINTS,
                    (
                        (FEEDBACK, "run_full_cohort"),
                        (FEEDBACK, "_execute_core"),
                        (FEEDBACK, "_execute_fibre_core"),
                        (FEEDBACK, "_run_fibre"),
                        (FEEDBACK.FIBRE, "enumerate_complete_fibre"),
                    )))):
        _PRODUCTION_REJECT(
            "Kac prepared-record real harness production callpoint changed")


def _seal_guard(core):
    def guard() -> None:
        if (
                _require_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            raise KacRank15PreparedRecordRealIntegrationRejected(
                "Kac prepared-record real harness guard binding changed")
        core()
    return guard


_require_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_callpoints


def _main_core(argv) -> int:
    parser = _PRODUCTION_ARGUMENT_PARSER()
    arguments = parser.parse_args(argv)
    if not arguments.run_real_prepared_records:
        parser.error(
            "--run-real-prepared-records is required; default is no run")

    binding = _PRODUCTION_REQUIRE_EXECUTION_BINDING(
        repo=arguments.repo, source_capture=arguments.source_capture,
        validation_derived=arguments.validation_derived,
        environment=os.environ)
    repo, commit = _PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT(
        binding["repo"], arguments.expected_commit)
    output = _PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT(
        arguments.output_root, repo, binding["source_capture"],
        binding["validation_derived"])

    before_self, before_children = _PRODUCTION_USAGE_SNAPSHOT()
    started = time.monotonic()
    fibre_guard = _PRODUCTION_FIBRE_GUARD_TYPE()
    with fibre_guard:
        with _PRODUCTION_LIVE_SESSIONS(binding) as (primary, independent):
            document, build_capability = _PRODUCTION_BUILD(
                primary_session=primary,
                independent_session=independent,
                output_root=output,
                repo=repo)
        bundle_path = os.path.join(output, _FROZEN_BUNDLE_FILE)
        persisted_before, raw_before = _PRODUCTION_LOAD_CANONICAL_BUNDLE(
            bundle_path)
        if (
                persisted_before != document or
                raw_before != _PRODUCTION_CANONICAL_BYTES(document)):
            _PRODUCTION_REJECT(
                "Kac prepared-record publication changed canonical bytes")
        _PRODUCTION_ASSERT_COMPLETE_BUNDLE(persisted_before)

        with _PRODUCTION_LIVE_SESSIONS(binding) as (primary, independent):
            reopen_capability = _PRODUCTION_REOPEN(
                bundle_path=bundle_path,
                artifact_root=output,
                primary_session=primary,
                independent_session=independent,
                repo=repo)
        persisted_after, raw_after = _PRODUCTION_LOAD_CANONICAL_BUNDLE(
            bundle_path)
        if persisted_after != persisted_before or raw_after != raw_before:
            _PRODUCTION_REJECT(
                "Kac prepared-record full reopen changed durable bytes")
        _PRODUCTION_ASSERT_COMPLETE_BUNDLE(persisted_after)
        _PRODUCTION_ASSERT_CAPABILITY_ALIGNMENT(
            persisted_after, build_capability, reopen_capability)
    if fibre_guard.entered:
        _PRODUCTION_REJECT(
            "Kac prepared-record real run recorded a forbidden fibre entry")

    _PRODUCTION_REQUIRE_SAME_EXECUTION_FILES(binding)
    _PRODUCTION_REQUIRE_SAME_CLEAN_DETACHED_COMMIT(repo, commit)
    wall_seconds = time.monotonic() - started
    after_self, after_children = _PRODUCTION_USAGE_SNAPSHOT()

    print(
        "kac_rank15_prepared_record_bundle_v2_real_integration=PASS "
        "canonical_bundle_sha256=%s wall_seconds_observed=%.6f "
        "user_cpu_seconds_observed=%.6f system_cpu_seconds_observed=%.6f "
        "process_peak_rss_platform_units_observed=%d swaps_observed=%d "
        "telemetry_verdict_inert=true serialized_bundle_authority=false "
        "capability_process_local_nonpersisted=true "
        "category_equivalence_authority=false "
        "full_benchmark_completion_authority=false" % (
            _PRODUCTION_SHA256(raw_after).hexdigest(), wall_seconds,
            (after_self.ru_utime + after_children.ru_utime -
             before_self.ru_utime - before_children.ru_utime),
            (after_self.ru_stime + after_children.ru_stime -
             before_self.ru_stime - before_children.ru_stime),
            max(after_self.ru_maxrss, after_children.ru_maxrss),
            (after_self.ru_nswap + after_children.ru_nswap -
             before_self.ru_nswap - before_children.ru_nswap)))
    return 0


_PRODUCTION_MAIN_CORE = _main_core


def _make_public_main(core, guard):
    def public(argv=None):
        if (
                main is not public or
                _PRODUCTION_PUBLIC_MAIN is not public or
                _main_core is not core or
                _PRODUCTION_MAIN_CORE is not core or
                _require_callpoints is not guard or
                _PRODUCTION_GUARD is not guard):
            raise KacRank15PreparedRecordRealIntegrationRejected(
                "Kac prepared-record real harness public main binding changed")
        guard()
        return core(argv)
    return public


main = _make_public_main(_PRODUCTION_MAIN_CORE, _PRODUCTION_GUARD)
main.__name__ = "main"
_PRODUCTION_PUBLIC_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_PUBLIC_MAIN())
