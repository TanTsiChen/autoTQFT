#!/usr/bin/env python3
"""Explicit real Kac rank-15 eleven-record canonicalization checkpoint.

This non-routine integration harness opens the existing pinned primary and
independent Kac source sessions, then calls the public zero-fibre checkpoint
exactly once.  It never calls the 121-fibre full-cohort entrypoint.  The
compact checkpoint is not persisted; stdout contains its canonical digest and
verdict-inert operational telemetry only.

Run only from a clean exact committed checkout with the configured CPython
3.12 runtime and external-validation source roots.  The explicit
``--run-real-checkpoint`` flag prevents an accidental default execution.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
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
import source_universe_kac as SOURCE_UNIVERSE


HERE = Path(__file__).resolve().parent
IMPORTED_REPO = HERE.parent
SOURCE_REGISTRY_PATH = IMPORTED_REPO.joinpath("sources", "manifest.json")

EXPECTED_RECORD_COUNT = 11
EXPECTED_FIBRE_ROW_COUNT = 0
EXPECTED_FIBRE_CALL_COUNT = 0
RUNTIME_ENVIRONMENT_KEY = "AUTOTQFT_PYTHON"
SOURCE_ENVIRONMENT_KEYS = (
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
)
OBSERVATION_AUTHORITY = (
    "verdict_inert_operational_observation_only_no_durable_replay_"
    "execution_provenance_reproduction_full_benchmark_category_"
    "equivalence_or_scientific_authority")

_LOCAL_MODULE_PATHS = (
    (CI, "prototype/canonical_identity.py"),
    (SOURCE_PRIMARY,
     "prototype/external_record_native_claim_profile_kac.py"),
    (SOURCE_INDEPENDENT,
     "prototype/external_record_native_claim_profile_kac_independent.py"),
    (FEEDBACK, "prototype/kac_rank15_external_feedback.py"),
    (SOURCE_UNIVERSE, "prototype/source_universe_kac.py"),
)

# These exact code objects are observed without replacing any production
# function or captured alias.  CPython local monitoring adds no event to the
# canonicalization path unless one of these forbidden functions is entered.
_FORBIDDEN_CALLPOINTS = (
    ("public_full_cohort", FEEDBACK.run_full_cohort),
    ("full_cohort_core", FEEDBACK._execute_core),
    ("complete_fibre_core", FEEDBACK._execute_fibre_core),
    ("kac_fibre_adapter", FEEDBACK._run_fibre),
    ("complete_fibre_enumerator", FEEDBACK.FIBRE.enumerate_complete_fibre),
)

_PRODUCTION_RUN_CANONICALIZATION_CHECKPOINT = (
    FEEDBACK.run_canonicalization_checkpoint)
_PRODUCTION_VALIDATE_CANONICALIZATION_CHECKPOINT = (
    FEEDBACK.validate_canonicalization_checkpoint)
_PRODUCTION_LOAD_MANIFEST = FEEDBACK.load_manifest


class KacRank15CanonicalizationIntegrationRejected(RuntimeError):
    """The real checkpoint harness crossed its exact operational boundary."""


def _reject(message: str) -> None:
    raise KacRank15CanonicalizationIntegrationRejected(message)


def _require_feedback_callpoint_bindings() -> None:
    if (
            FEEDBACK.run_canonicalization_checkpoint is not
                _PRODUCTION_RUN_CANONICALIZATION_CHECKPOINT or
            FEEDBACK.validate_canonicalization_checkpoint is not
                _PRODUCTION_VALIDATE_CANONICALIZATION_CHECKPOINT or
            FEEDBACK.load_manifest is not _PRODUCTION_LOAD_MANIFEST):
        _reject("Kac rank-15 checkpoint production callpoint binding changed")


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


def _exact_external_file(
        path: str, environment: Mapping[str, str], key: str,
        repo: str) -> str:
    if type(path) is not str or not path:
        _reject("Kac rank-15 source path is absent for " + key)
    direct = os.path.abspath(path)
    resolved = os.path.realpath(path)
    configured = environment.get(key, "")
    if (
            not os.path.isfile(resolved) or
            type(configured) is not str or not configured or
            not _same_file(direct, resolved) or
            not _same_file(resolved, configured) or
            _within(repo, direct) or _within(repo, resolved)):
        _reject("Kac rank-15 external source root is not exact for " + key)
    return resolved


def _runtime_fingerprint(executable: str) -> str:
    try:
        raw = Path(executable).read_bytes()
    except OSError as exc:
        raise KacRank15CanonicalizationIntegrationRejected(
            "configured Python runtime bytes are unavailable") from exc
    body = {
        "implementation": sys.implementation.name,
        "cache_tag": sys.implementation.cache_tag,
        "version": list(sys.version_info[:5]),
        "executable_sha256": hashlib.sha256(raw).hexdigest(),
    }
    return hashlib.sha256(CI.canonical_bytes(body)).hexdigest()


def _require_execution_binding(
        *, repo: str, source_capture: str, validation_derived: str,
        environment: Mapping[str, str]) -> dict[str, str]:
    requested_repo = os.path.realpath(repo)
    imported_repo = os.path.realpath(IMPORTED_REPO)
    if (
            type(repo) is not str or not repo or
            requested_repo != imported_repo or
            os.path.realpath(os.getcwd()) != imported_repo):
        _reject("Kac rank-15 requested and imported repository roots disagree")
    for module, relative in _LOCAL_MODULE_PATHS:
        observed = os.path.realpath(module.__file__)
        expected = os.path.realpath(os.path.join(imported_repo, relative))
        if observed != expected:
            _reject("Kac rank-15 imported module escaped the exact repository")
    if os.path.realpath(SOURCE_REGISTRY_PATH) != os.path.realpath(
            os.path.join(imported_repo, "sources", "manifest.json")):
        _reject("Kac rank-15 source registry escaped the exact repository")

    configured_python = environment.get(RUNTIME_ENVIRONMENT_KEY, "")
    if (
            sys.implementation.name != "cpython" or
            sys.version_info[:2] != (3, 12) or
            sys.flags.optimize != 0 or
            type(configured_python) is not str or not configured_python or
            not _same_file(configured_python, sys.executable)):
        _reject("Kac rank-15 configured CPython runtime is not exact")
    runtime_executable = os.path.realpath(sys.executable)
    capture = _exact_external_file(
        source_capture, environment, SOURCE_ENVIRONMENT_KEYS[0],
        imported_repo)
    derived = _exact_external_file(
        validation_derived, environment, SOURCE_ENVIRONMENT_KEYS[1],
        imported_repo)
    return {
        "repo": imported_repo,
        "source_capture": capture,
        "validation_derived": derived,
        "runtime_fingerprint_sha256": _runtime_fingerprint(
            runtime_executable),
    }


def _git(arguments: list[str], repo: str) -> str:
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, check=False,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if completed.returncode:
        raise KacRank15CanonicalizationIntegrationRejected(
            "Kac rank-15 harness could not inspect exact Git state")
    return completed.stdout.strip()


def _require_clean_exact_commit(repo: str) -> str:
    porcelain = _git(
        ["status", "--porcelain=v2", "--branch", "--untracked-files=all"],
        repo)
    rows = porcelain.splitlines()
    oid_rows = [
        row.removeprefix("# branch.oid ")
        for row in rows if row.startswith("# branch.oid ")]
    dirty_rows = [row for row in rows if not row.startswith("# ")]
    if (
            len(oid_rows) != 1 or len(oid_rows[0]) != 40 or
            dirty_rows or _git(["rev-parse", "HEAD"], repo) != oid_rows[0]):
        _reject("Kac rank-15 harness requires a clean exact committed copy")
    return oid_rows[0]


def _require_same_clean_commit(repo: str, expected_commit: str) -> str:
    observed = _require_clean_exact_commit(repo)
    if observed != expected_commit:
        _reject("Kac rank-15 checkout changed during the real checkpoint")
    return observed


def _load_source_registry() -> dict[str, Any]:
    try:
        raw = SOURCE_REGISTRY_PATH.read_text(encoding="utf-8")
        document = CI.loads_exact_json(raw)
    except (OSError, UnicodeError, ValueError) as exc:
        raise KacRank15CanonicalizationIntegrationRejected(
            "Kac rank-15 source registry is unavailable or non-exact") \
            from exc
    if not isinstance(document, dict):
        _reject("Kac rank-15 source registry is not an exact object")
    return document


@contextmanager
def _live_sessions(
        binding: Mapping[str, str]) -> Iterator[
            tuple[SOURCE_PRIMARY.KacNativeClaimSession,
                  SOURCE_INDEPENDENT.KacNativeClaimReplaySession]]:
    repo = binding["repo"]
    with tempfile.TemporaryDirectory(
            prefix="autotqft-kac-rank15-canonicalization-") as temporary:
        artifact_root = os.path.realpath(temporary)
        if _within(repo, artifact_root):
            _reject("Kac rank-15 scratch root entered the repository")
        registry = _load_source_registry()
        universe = SOURCE_UNIVERSE.generate(
            binding["source_capture"], binding["validation_derived"],
            artifact_root, registry)
        primary = SOURCE_PRIMARY.KacNativeClaimSession(
            universe, capture_path=binding["source_capture"],
            artifact_root=artifact_root, source_registry=registry)
        independent = SOURCE_INDEPENDENT.KacNativeClaimReplaySession(
            universe, capture_path=binding["source_capture"],
            artifact_root=artifact_root, source_registry=registry)
        yield primary, independent


class _ForbiddenFibreCallpoints:
    """Fail immediately on a forbidden Python call without replacing it."""

    def __init__(self) -> None:
        self._entered: list[str] = []
        self._enabled_codes: list[Any] = []
        self._tool_id = None
        self._owns_tool_id = False
        self._labels = {
            function.__code__: label
            for label, function in _FORBIDDEN_CALLPOINTS
        }

    @property
    def entered(self) -> tuple[str, ...]:
        return tuple(self._entered)

    def _on_start(self, code, _instruction_offset):
        label = self._labels.get(code, "unknown_fibre_callpoint")
        self._entered.append(label)
        _reject("Kac rank-15 checkpoint entered forbidden " + label)

    def __enter__(self):
        monitoring = getattr(sys, "monitoring", None)
        if monitoring is None:
            _reject("Kac rank-15 fibre guard requires configured CPython 3.12")
        self._tool_id = monitoring.PROFILER_ID
        try:
            monitoring.use_tool_id(
                self._tool_id, "autotqft-kac-rank15-zero-fibre-guard")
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


def _strict_checkpoint(result: Any) -> dict[str, Any]:
    _require_feedback_callpoint_bindings()
    checkpoint = _PRODUCTION_VALIDATE_CANONICALIZATION_CHECKPOINT(result)
    manifest = _PRODUCTION_LOAD_MANIFEST()
    body = checkpoint["body"]
    records = body["record_results"]
    expected_ids = [
        row["record_id"]
        for row in manifest["body"]["cohort"]["records"]]
    fibre_stage = [
        row for row in body["telemetry"]["stages"]
        if row["stage"] == "COMPLETE_FIBRE_ALL_PAIRS"]
    if (
            len(records) != EXPECTED_RECORD_COUNT or
            [row["record_id"] for row in records] != expected_ids or
            [row["record_ordinal"] for row in records] !=
                list(range(1, EXPECTED_RECORD_COUNT + 1)) or
            any(row["canonicalization_proposal_only"] is not True or
                row["category_equivalence_authority"] is not False
                for row in records) or
            body["ordered_pair_results"] != [] or
            body["counters"] != {
                "record_build_count": 11,
                "independent_replay_count": 11,
                "exact_n_count": 11,
                "canonicalization_count": 11,
                "ordered_pair_comparison_count": 0,
                "complete_fibre_call_count": 0,
            } or
            body["scope_execution"] != {
                "full_frozen_eleven_record_selection_accounted_process_local":
                    True,
                "all_eleven_record_canonicalizations_accounted_process_local":
                    True,
                "complete_fibre_all_pairs_executed_process_local": False,
                "scientific_benchmark_completion_authority": False,
            } or
            body["source_pin_join_evidence_persisted"] is not False or
            body["durable_replay_authority"] is not False or
            body["execution_provenance_authority"] is not False or
            any(body["authority_boundaries"].values()) or
            len(fibre_stage) != 1 or
            fibre_stage[0] != {
                "stage": "COMPLETE_FIBRE_ALL_PAIRS",
                "call_count": 0,
                "wall_nanoseconds_observed": 0,
                "cpu_nanoseconds_observed": 0,
                "process_peak_rss_native_units_before": None,
                "process_peak_rss_native_units_after_max": None,
            }):
        _reject("Kac rank-15 checkpoint crossed its eleven-record zero-fibre boundary")
    return checkpoint


def _run_checkpoint_once(
        primary_session: SOURCE_PRIMARY.KacNativeClaimSession,
        independent_session: SOURCE_INDEPENDENT.KacNativeClaimReplaySession,
        *, guard_factory=_ForbiddenFibreCallpoints) -> tuple[
            dict[str, Any], tuple[str, ...]]:
    _require_feedback_callpoint_bindings()
    guard = guard_factory()
    with guard:
        result = _PRODUCTION_RUN_CANONICALIZATION_CHECKPOINT(
            primary_session=primary_session,
            independent_session=independent_session)
    if guard.entered:
        _reject("Kac rank-15 checkpoint recorded a forbidden fibre entry")
    return _strict_checkpoint(result), guard.entered


def _canonical_result_digest(result: Any) -> str:
    return hashlib.sha256(CI.canonical_bytes(result)).hexdigest()


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "run the explicit real Kac rank-15 eleven-record, zero-fibre "
            "canonicalization checkpoint"))
    parser.add_argument("--repo", required=True)
    parser.add_argument("--source-capture", required=True)
    parser.add_argument("--validation-derived", required=True)
    parser.add_argument(
        "--run-real-checkpoint", action="store_true",
        help="explicitly authorize this non-routine 11-record real run")
    return parser


def main(argv=None) -> None:
    parser = _argument_parser()
    arguments = parser.parse_args(argv)
    if not arguments.run_real_checkpoint:
        parser.error("--run-real-checkpoint is required; default is no run")

    binding = _require_execution_binding(
        repo=arguments.repo, source_capture=arguments.source_capture,
        validation_derived=arguments.validation_derived,
        environment=os.environ)
    commit = _require_clean_exact_commit(binding["repo"])
    usage_before = resource.getrusage(resource.RUSAGE_SELF)
    wall_started = time.perf_counter_ns()
    cpu_started = time.process_time_ns()
    with _live_sessions(binding) as (primary, independent):
        result, fibre_entries = _run_checkpoint_once(primary, independent)
    _require_same_clean_commit(binding["repo"], commit)
    wall_elapsed = time.perf_counter_ns() - wall_started
    cpu_elapsed = time.process_time_ns() - cpu_started
    usage_after = resource.getrusage(resource.RUSAGE_SELF)

    print(
        "kac_rank15_canonicalization_checkpoint_real_integration=PASS "
        "commit=%s checkpoint_id=%s canonical_result_sha256=%s records=%d "
        "fibre_rows=%d fibre_calls=%d fibre_callpoint_entries=%d "
        "wall_nanoseconds_observed=%d cpu_nanoseconds_observed=%d "
        "process_peak_rss_native_units_before=%d "
        "process_peak_rss_native_units_after=%d rss_native_unit=%s "
        "runtime_fingerprint_sha256=%s verdict_inert_telemetry=true "
        "result_persisted=false source_pin_join_evidence_persisted=false "
        "durable_replay_authority=false execution_provenance_authority=false "
        "reproduction_authority=false full_benchmark_completion_authority=false "
        "category_equivalence_authority=false scientific_authority=false "
        "authority=%s" % (
            commit, result["checkpoint_id"],
            _canonical_result_digest(result), EXPECTED_RECORD_COUNT,
            EXPECTED_FIBRE_ROW_COUNT, EXPECTED_FIBRE_CALL_COUNT,
            len(fibre_entries), wall_elapsed, cpu_elapsed,
            int(usage_before.ru_maxrss), int(usage_after.ru_maxrss),
            ("bytes_on_darwin_kibibytes_on_linux_"
             "platform_defined_elsewhere"),
            binding["runtime_fingerprint_sha256"], OBSERVATION_AUTHORITY))


if __name__ == "__main__":
    main()
