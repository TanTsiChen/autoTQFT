#!/usr/bin/env python3
"""Explicit real Kac rank-15 prepared-cohort 121-pair fibre run.

The default path does not run science.  The opt-in path accepts only an
already completed prepared-record v2 root, fully reopens its eleven records in
fresh primary and independent source sessions, and then calls the public
fibre-only successor once.  All 121 ordered record pairs, including the
diagonal, are required.  The resulting diagnostic root is fully reopened
without rerunning the pair mathematics.

This module adds no migration, subset, timeout, resume, or authority surface.
The prepared root is immutable input, the fibre root must be fresh and
disjoint, and every persisted fibre document remains authority-false.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import re
import time
from typing import Any, Mapping

import canonical_identity as CI
import kac_rank15_prepared_record_bundle_v2 as RECORD
import kac_rank15_prepared_record_bundle_v2_real_integration as PREPARED_REAL
import kac_rank15_prepared_record_fibre_only_v2 as FIBRE_ONLY


HERE = Path(__file__).resolve().parent
IMPORTED_REPO = str(HERE.parent)
EXPECTED_RECORD_COUNT = 11
EXPECTED_PAIR_COUNT = 121
_HEX40 = re.compile(r"^[0-9a-f]{40}$")


class KacRank15FibreOnlyRealIntegrationRejected(RuntimeError):
    """The explicit 121-pair real harness crossed its fixed contract."""


def _reject(message: str) -> None:
    raise KacRank15FibreOnlyRealIntegrationRejected(message)


def _within(base: str, candidate: str) -> bool:
    try:
        return os.path.commonpath([base, candidate]) == base
    except ValueError:
        return False


def _require_prepared_root(
        path: str, binding: Mapping[str, str]) -> tuple[str, str]:
    if type(path) is not str or not path:
        _PRODUCTION_REJECT("Kac prepared fibre input root is absent")
    direct = os.path.abspath(path)
    resolved = os.path.realpath(direct)
    source_roots = {
        os.path.realpath(os.path.dirname(binding["source_capture"])),
        os.path.realpath(os.path.dirname(binding["validation_derived"])),
    }
    if (
            direct != resolved or os.path.islink(direct) or
            not os.path.isdir(resolved) or
            _PRODUCTION_WITHIN(binding["repo"], resolved) or
            any(_PRODUCTION_WITHIN(root, resolved) for root in source_roots)):
        _PRODUCTION_REJECT(
            "Kac prepared fibre input root is not exact and external")
    bundle = os.path.join(resolved, _FROZEN_BUNDLE_FILE)
    if os.path.islink(bundle) or not os.path.isfile(bundle):
        _PRODUCTION_REJECT("Kac prepared fibre input bundle is unavailable")
    return resolved, bundle


def _require_fresh_output(
        path: str, binding: Mapping[str, str], prepared_root: str) -> str:
    output = _PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT(
        path, binding["repo"], binding["source_capture"],
        binding["validation_derived"])
    if (
            _PRODUCTION_WITHIN(prepared_root, output) or
            _PRODUCTION_WITHIN(output, prepared_root)):
        _PRODUCTION_REJECT(
            "Kac prepared and fibre output roots must be disjoint")
    return output


def _expected_output_files() -> tuple[str, ...]:
    return tuple(
        "pairs/pair_%03d.json" % ordinal
        for ordinal in range(1, EXPECTED_PAIR_COUNT + 1)
    ) + (_FROZEN_RUN_FILE,)


def _require_exact_output_topology(output_root: str) -> None:
    root = os.path.realpath(output_root)
    observed_files = []
    observed_directories = []
    for directory, directories, files in os.walk(root, followlinks=False):
        relative_directory = os.path.relpath(directory, root)
        if relative_directory == ".":
            relative_directory = ""
        for name in directories:
            path = os.path.join(directory, name)
            if os.path.islink(path):
                _PRODUCTION_REJECT(
                    "Kac fibre output contains a directory symlink")
            observed_directories.append(
                "/".join(part for part in (relative_directory, name)
                         if part))
        for name in files:
            path = os.path.join(directory, name)
            if os.path.islink(path) or not os.path.isfile(path):
                _PRODUCTION_REJECT(
                    "Kac fibre output contains a non-regular file")
            observed_files.append(
                "/".join(part for part in (relative_directory, name)
                         if part))
    if (
            tuple(sorted(observed_directories)) != ("pairs",) or
            tuple(sorted(observed_files)) !=
                tuple(sorted(_FROZEN_EXPECTED_OUTPUT_FILES))):
        _PRODUCTION_REJECT("Kac fibre output topology changed")


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "fully reopen one real Kac prepared cohort and run all 121 "
            "ordered complete-N fibres"))
    parser.add_argument("--repo", required=True)
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--source-capture", required=True)
    parser.add_argument("--validation-derived", required=True)
    parser.add_argument("--prepared-output-root", required=True)
    parser.add_argument("--output-root", required=True)
    parser.add_argument(
        "--run-real-prepared-fibres", action="store_true",
        help="explicitly authorize this non-routine 121-pair real run")
    return parser


_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_SHA256 = hashlib.sha256
_PRODUCTION_PREPARED_GUARD = PREPARED_REAL._require_callpoints
_PRODUCTION_REQUIRE_EXECUTION_BINDING = (
    PREPARED_REAL._require_execution_binding)
_PRODUCTION_REQUIRE_SAME_EXECUTION_FILES = (
    PREPARED_REAL._require_same_execution_files)
_PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT = (
    PREPARED_REAL._require_clean_detached_exact_commit)
_PRODUCTION_REQUIRE_SAME_CLEAN_DETACHED_COMMIT = (
    PREPARED_REAL._require_same_clean_detached_commit)
_PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT = (
    PREPARED_REAL._require_fresh_external_output)
_PRODUCTION_LOAD_CANONICAL_BUNDLE = PREPARED_REAL._load_canonical_bundle
_PRODUCTION_ASSERT_COMPLETE_BUNDLE = PREPARED_REAL._assert_complete_bundle
_PRODUCTION_LIVE_SESSIONS = PREPARED_REAL._live_sessions
_PRODUCTION_RECORD_REOPEN = RECORD.reopen_prepared_record_bundle
_PRODUCTION_REQUIRE_PREPARED = RECORD.require_prepared_cohort
_PRODUCTION_RECORD_GUARD = RECORD._require_production_callpoints
_PRODUCTION_FIBRE_RUN = FIBRE_ONLY.run_fibre_only
_PRODUCTION_FIBRE_VALIDATE = FIBRE_ONLY.validate_run_result
_PRODUCTION_FIBRE_GUARD = FIBRE_ONLY._require_production_callpoints
_PRODUCTION_MONOTONIC = time.monotonic
_PRODUCTION_REJECT = _reject
_PRODUCTION_WITHIN = _within
_PRODUCTION_REQUIRE_PREPARED_ROOT = _require_prepared_root
_PRODUCTION_REQUIRE_FRESH_OUTPUT = _require_fresh_output
_PRODUCTION_EXPECTED_OUTPUT_FILES = _expected_output_files
_PRODUCTION_REQUIRE_EXACT_OUTPUT_TOPOLOGY = _require_exact_output_topology
_PRODUCTION_ARGUMENT_PARSER = _argument_parser

_FROZEN_BUNDLE_FILE = RECORD.BUNDLE_FILE
_FROZEN_RUN_FILE = FIBRE_ONLY.RUN_FILE
_FROZEN_EXPECTED_OUTPUT_FILES = _expected_output_files()
_FROZEN_IMPORTED_REPO = IMPORTED_REPO
_FROZEN_HEX40 = _HEX40

_FROZEN_CALLPOINTS = (
    CI.canonical_bytes,
    hashlib.sha256,
    PREPARED_REAL._require_callpoints,
    PREPARED_REAL._require_execution_binding,
    PREPARED_REAL._require_same_execution_files,
    PREPARED_REAL._require_clean_detached_exact_commit,
    PREPARED_REAL._require_same_clean_detached_commit,
    PREPARED_REAL._require_fresh_external_output,
    PREPARED_REAL._load_canonical_bundle,
    PREPARED_REAL._assert_complete_bundle,
    PREPARED_REAL._live_sessions,
    RECORD.reopen_prepared_record_bundle,
    RECORD.require_prepared_cohort,
    RECORD._require_production_callpoints,
    FIBRE_ONLY.run_fibre_only,
    FIBRE_ONLY.validate_run_result,
    FIBRE_ONLY._require_production_callpoints,
    time.monotonic,
    _reject,
    _within,
    _require_prepared_root,
    _require_fresh_output,
    _expected_output_files,
    _require_exact_output_topology,
    _argument_parser,
)


def _require_callpoints_core(_expected=_FROZEN_CALLPOINTS) -> None:
    definitions = (
        CI.canonical_bytes,
        hashlib.sha256,
        PREPARED_REAL._require_callpoints,
        PREPARED_REAL._require_execution_binding,
        PREPARED_REAL._require_same_execution_files,
        PREPARED_REAL._require_clean_detached_exact_commit,
        PREPARED_REAL._require_same_clean_detached_commit,
        PREPARED_REAL._require_fresh_external_output,
        PREPARED_REAL._load_canonical_bundle,
        PREPARED_REAL._assert_complete_bundle,
        PREPARED_REAL._live_sessions,
        RECORD.reopen_prepared_record_bundle,
        RECORD.require_prepared_cohort,
        RECORD._require_production_callpoints,
        FIBRE_ONLY.run_fibre_only,
        FIBRE_ONLY.validate_run_result,
        FIBRE_ONLY._require_production_callpoints,
        time.monotonic,
        _reject,
        _within,
        _require_prepared_root,
        _require_fresh_output,
        _expected_output_files,
        _require_exact_output_topology,
        _argument_parser,
    )
    aliases = (
        _PRODUCTION_CANONICAL_BYTES,
        _PRODUCTION_SHA256,
        _PRODUCTION_PREPARED_GUARD,
        _PRODUCTION_REQUIRE_EXECUTION_BINDING,
        _PRODUCTION_REQUIRE_SAME_EXECUTION_FILES,
        _PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT,
        _PRODUCTION_REQUIRE_SAME_CLEAN_DETACHED_COMMIT,
        _PRODUCTION_REQUIRE_FRESH_EXTERNAL_OUTPUT,
        _PRODUCTION_LOAD_CANONICAL_BUNDLE,
        _PRODUCTION_ASSERT_COMPLETE_BUNDLE,
        _PRODUCTION_LIVE_SESSIONS,
        _PRODUCTION_RECORD_REOPEN,
        _PRODUCTION_REQUIRE_PREPARED,
        _PRODUCTION_RECORD_GUARD,
        _PRODUCTION_FIBRE_RUN,
        _PRODUCTION_FIBRE_VALIDATE,
        _PRODUCTION_FIBRE_GUARD,
        _PRODUCTION_MONOTONIC,
        _PRODUCTION_REJECT,
        _PRODUCTION_WITHIN,
        _PRODUCTION_REQUIRE_PREPARED_ROOT,
        _PRODUCTION_REQUIRE_FRESH_OUTPUT,
        _PRODUCTION_EXPECTED_OUTPUT_FILES,
        _PRODUCTION_REQUIRE_EXACT_OUTPUT_TOPOLOGY,
        _PRODUCTION_ARGUMENT_PARSER,
    )
    if (
            len(definitions) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                definitions, _expected)) or
            any(actual is not expected for actual, expected in zip(
                aliases, _expected)) or
            IMPORTED_REPO != _FROZEN_IMPORTED_REPO or
            _HEX40 is not _FROZEN_HEX40 or
            RECORD.BUNDLE_FILE != _FROZEN_BUNDLE_FILE or
            FIBRE_ONLY.RUN_FILE != _FROZEN_RUN_FILE or
            RECORD.RECORD_COUNT != EXPECTED_RECORD_COUNT or
            FIBRE_ONLY.RECORD_COUNT != EXPECTED_RECORD_COUNT or
            FIBRE_ONLY.PAIR_COUNT != EXPECTED_PAIR_COUNT or
            _expected_output_files() != _FROZEN_EXPECTED_OUTPUT_FILES):
        _PRODUCTION_REJECT(
            "Kac fibre real harness production callpoint changed")
    _PRODUCTION_PREPARED_GUARD()
    _PRODUCTION_RECORD_GUARD()
    _PRODUCTION_FIBRE_GUARD()


def _seal_guard(core):
    def guard() -> None:
        if (
                _require_callpoints is not guard or
                _PRODUCTION_GUARD is not guard or
                _require_callpoints_core is not core):
            _reject("Kac fibre real harness guard binding changed")
        core()
    return guard


_require_callpoints = _seal_guard(_require_callpoints_core)
_PRODUCTION_GUARD = _require_callpoints


def _main_core(argv) -> int:
    parser = _PRODUCTION_ARGUMENT_PARSER()
    arguments = parser.parse_args(argv)
    if not arguments.run_real_prepared_fibres:
        parser.error(
            "--run-real-prepared-fibres is required; default is no run")

    binding = _PRODUCTION_REQUIRE_EXECUTION_BINDING(
        repo=arguments.repo, source_capture=arguments.source_capture,
        validation_derived=arguments.validation_derived,
        environment=os.environ)
    repo, commit = _PRODUCTION_REQUIRE_CLEAN_DETACHED_COMMIT(
        binding["repo"], arguments.expected_commit)
    if _HEX40.fullmatch(commit) is None:
        _PRODUCTION_REJECT("Kac fibre real commit is malformed")
    prepared_root, bundle_path = _PRODUCTION_REQUIRE_PREPARED_ROOT(
        arguments.prepared_output_root, binding)
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(
        arguments.output_root, binding, prepared_root)

    prepared_document, prepared_raw = _PRODUCTION_LOAD_CANONICAL_BUNDLE(
        bundle_path)
    _PRODUCTION_ASSERT_COMPLETE_BUNDLE(prepared_document)
    started = _PRODUCTION_MONOTONIC()
    with _PRODUCTION_LIVE_SESSIONS(binding) as (primary, independent):
        capability = _PRODUCTION_RECORD_REOPEN(
            bundle_path=bundle_path, artifact_root=prepared_root,
            primary_session=primary, independent_session=independent,
            repo=repo)
    prepared = _PRODUCTION_REQUIRE_PREPARED(capability)
    if (
            prepared.get("bundle_id") != prepared_document["bundle_id"] or
            len(prepared.get("records", [])) != EXPECTED_RECORD_COUNT):
        _PRODUCTION_REJECT("Kac prepared fibre capability join changed")

    result = _PRODUCTION_FIBRE_RUN(
        capability=capability, output_root=output, repo=repo)
    _PRODUCTION_REQUIRE_EXACT_OUTPUT_TOPOLOGY(output)
    reopened = _PRODUCTION_FIBRE_VALIDATE(
        result, output_root=output, capability=capability, repo=repo)
    if _PRODUCTION_CANONICAL_BYTES(reopened) != _PRODUCTION_CANONICAL_BYTES(
            result):
        _PRODUCTION_REJECT("Kac fibre durable reopen changed result bytes")

    _PRODUCTION_REQUIRE_SAME_EXECUTION_FILES(binding)
    _PRODUCTION_REQUIRE_SAME_CLEAN_DETACHED_COMMIT(repo, commit)
    prepared_after, prepared_raw_after = _PRODUCTION_LOAD_CANONICAL_BUNDLE(
        bundle_path)
    if (
            prepared_after != prepared_document or
            prepared_raw_after != prepared_raw):
        _PRODUCTION_REJECT("Kac prepared fibre input changed during the run")

    elapsed = _PRODUCTION_MONOTONIC() - started
    result_raw = _PRODUCTION_CANONICAL_BYTES(reopened)
    print(
        "kac_rank15_prepared_record_fibre_only_v2_real_integration=PASS "
        "prepared_bundle_id=%s fibre_run_id=%s "
        "fibre_run_sha256=%s ordered_pairs=121 wall_seconds_observed=%.6f "
        "telemetry_verdict_inert=true serialized_scientific_authority=false "
        "complete_fibre_authority=false category_equivalence_authority=false "
        "full_benchmark_completion_authority=false" % (
            prepared_document["bundle_id"], reopened["run_id"],
            _PRODUCTION_SHA256(result_raw).hexdigest(), elapsed))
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
            _reject("Kac fibre real harness public main binding changed")
        guard()
        return core(argv)
    return public


main = _make_public_main(_PRODUCTION_MAIN_CORE, _PRODUCTION_GUARD)
main.__name__ = "main"
_PRODUCTION_PUBLIC_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_PUBLIC_MAIN())
