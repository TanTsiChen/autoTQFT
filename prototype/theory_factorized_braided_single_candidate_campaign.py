#!/usr/bin/env python3
"""Run one untrusted structured ansatz to one durable common-member archive.

This is a thin claim-specific orchestration boundary.  It validates exactly
one existing candidate envelope, runs the already-owned factorized discovery,
two-path C6, independent C7, and lane-neutral archive implementations, and
atomically publishes only the final registered archive.  Intermediate roots
live in a sibling staging directory and are not resume units.  An interrupted
candidate is recomputed from its beginning; no partial output is imported.
"""

from __future__ import annotations

import argparse
import builtins
import hashlib
import os
from pathlib import Path
import shutil
import tempfile
from types import MappingProxyType

import canonical_identity as CI
import theory_factorized_braided_discovery as DISCOVERY
import theory_factorized_braided_independent_c7_archive as C7
import theory_factorized_braided_lane_neutral_archive as LANE_ARCHIVE
import theory_factorized_braided_source_reopen as SOURCE
import theory_factorized_braided_two_path_c6_archive as C6
import theory_structured_ansatz_candidate_batch as BATCH


class FactorizedBraidedSingleCandidateCampaignRejected(ValueError):
    """The exact input, execution chain, or final archive failed closed."""


_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
}

_SOURCE_PATH = __file__
_TEST_TOKEN = object()
_PRODUCTION_OPEN = builtins.open
_PRODUCTION_SHA256 = hashlib.sha256
_PRODUCTION_BATCH_BUILD = BATCH.build
_PRODUCTION_REQUIRE_OUTPUT = SOURCE.require_fresh_output
_PRODUCTION_DISCOVERY_RUN = DISCOVERY.run
_PRODUCTION_C6_RUN = C6.run_real
_PRODUCTION_C7_RUN = C7.run_real
_PRODUCTION_ARCHIVE_RUN = LANE_ARCHIVE.run_real
_PRODUCTION_ARCHIVE_REOPEN = LANE_ARCHIVE.reopen
_PRODUCTION_MKDTEMP = tempfile.mkdtemp
_PRODUCTION_REPLACE = os.replace
_PRODUCTION_OPEN_FD = os.open
_PRODUCTION_FSYNC = os.fsync
_PRODUCTION_CLOSE = os.close
_PRODUCTION_RMTREE = shutil.rmtree
with _PRODUCTION_OPEN(_SOURCE_PATH, "rb") as _handle:
    _SOURCE_RAW = _handle.read()
_SOURCE_SHA256 = _PRODUCTION_SHA256(_SOURCE_RAW).hexdigest()

_PRODUCTION_BINDINGS = (
    (BATCH, "build", _PRODUCTION_BATCH_BUILD),
    (SOURCE, "require_fresh_output", _PRODUCTION_REQUIRE_OUTPUT),
    (DISCOVERY, "run", _PRODUCTION_DISCOVERY_RUN),
    (C6, "run_real", _PRODUCTION_C6_RUN),
    (C7, "run_real", _PRODUCTION_C7_RUN),
    (LANE_ARCHIVE, "run_real", _PRODUCTION_ARCHIVE_RUN),
    (LANE_ARCHIVE, "reopen", _PRODUCTION_ARCHIVE_REOPEN),
    (tempfile, "mkdtemp", _PRODUCTION_MKDTEMP),
    (os, "replace", _PRODUCTION_REPLACE),
    (os, "open", _PRODUCTION_OPEN_FD),
    (os, "fsync", _PRODUCTION_FSYNC),
    (os, "close", _PRODUCTION_CLOSE),
    (shutil, "rmtree", _PRODUCTION_RMTREE),
    (builtins, "open", _PRODUCTION_OPEN),
    (hashlib, "sha256", _PRODUCTION_SHA256),
)


def _reject(message):
    raise FactorizedBraidedSingleCandidateCampaignRejected(message)


def _require_callpoints():
    if any(getattr(owner, name, None) is not expected
           for owner, name, expected in _PRODUCTION_BINDINGS):
        _reject("single-candidate campaign callpoints changed")
    try:
        with _PRODUCTION_OPEN(_SOURCE_PATH, "rb") as handle:
            current = handle.read()
    except OSError as exc:
        raise FactorizedBraidedSingleCandidateCampaignRejected(
            "single-candidate campaign source is unavailable") from exc
    if (current != _SOURCE_RAW or
            _PRODUCTION_SHA256(current).hexdigest() != _SOURCE_SHA256):
        _reject("single-candidate campaign source changed after import")


def _fsync_directory(path, operations):
    descriptor = operations["open_fd"](
        str(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        operations["fsync"](descriptor)
    finally:
        operations["close"](descriptor)


def _write_new(path, raw, operations):
    with operations["open_file"](path, "xb", buffering=0) as handle:
        offset = 0
        while offset < len(raw):
            written = handle.write(raw[offset:])
            if not written:
                _reject("single-candidate input copy made no progress")
            offset += written
        operations["fsync"](handle.fileno())
    _fsync_directory(path.parent, operations)


def _stage_candidate_input(batch, source_root, staged_root, operations):
    """Copy one envelope and payload into a private discovery input root."""
    row = batch["body"]["candidates"][0]
    staged_root.mkdir()
    for relative in (row["payload_file"], row["envelope_file"]):
        source = Path(source_root) / relative
        target = staged_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            raw = source.read_bytes()
        except OSError as exc:
            raise FactorizedBraidedSingleCandidateCampaignRejected(
                "single-candidate source bytes are unavailable") from exc
        _write_new(target, raw, operations)
    for directory in sorted(
            {staged_root, *(path.parent for path in staged_root.rglob("*"))},
            key=lambda path: len(path.parts), reverse=True):
        if directory.is_dir():
            _fsync_directory(directory, operations)
    rebuilt = operations["batch_build"](
        str(staged_root), [row["envelope_file"]],
        blocking_profile="braided_fusion_category")
    if rebuilt != batch:
        _reject("single-candidate private input snapshot changed")
    return row["envelope_file"]


def _summary(batch, archived):
    row = batch["body"]["candidates"][0]
    if (archived.get("source_route") != "category_factorized_v1" or
            archived.get("root_count") != 1 or
            archived.get("registered_factorized_closure_replayed") is not True or
            archived.get("c6_receipt_dependencies_resolved") is not True or
            archived.get("category_algebra_recomputed") is not False or
            archived.get("public_durable_reopen_passed") is not True):
        _reject("single-candidate archive closure changed")
    if any(archived.get(field) is not False for field in (
            "scientific_authority", "category_identity_authority",
            "equivalence_authority", "external_comparison_authority",
            "novelty_authority", "activation_authority",
            "admission_authority", "release_authority",
            "writer_authority", "product_authority",
            "resume_authority", "standalone_authority")):
        _reject("single-candidate archive acquired authority")
    return {
        "candidate_batch_id": batch["batch_id"],
        "candidate_record_id": row["candidate_record_id"],
        "candidate_ordinal": 1,
        "lane_neutral_archive_manifest_id": archived["manifest_id"],
        "verified_category_member": archived["verified_category_member"],
        "artifact_count": archived["artifact_count"],
        "source_route": archived["source_route"],
        "candidate_count": 1,
        "completed_candidate_count": 1,
        "incomplete_candidate_count": 0,
        "intermediate_roots_retained": False,
        "candidate_boundary_resume_supported": False,
        "interrupted_candidate_recomputed_from_start": True,
        "category_algebra_recomputed_by_archive": False,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _run_core(root, candidate_file, output_directory, repo, environment,
              operations, *, _test_token=None):
    if _test_token is not _TEST_TOKEN and operations is not _PRODUCTION_OPERATIONS:
        _reject("single-candidate campaign operations are not production")
    batch = operations["batch_build"](
        root, [candidate_file], blocking_profile="braided_fusion_category")
    output = operations["require_output"](
        output_directory, root, environment, repo=repo)
    staging = Path(operations["mkdtemp"](
        prefix=".autotqft-factorized-single-candidate-",
        dir=str(output.parent)))
    staged_root = staging / "input"
    discovery_directory = staged_root / "discovery"
    c6_directory = staging / "two-path-c6"
    c7_directory = staging / "independent-c7"
    archive_directory = staging / "lane-neutral-archive"
    try:
        staged_candidate = _stage_candidate_input(
            batch, root, staged_root, operations)
        discovery = operations["discovery_run"](
            staged_candidate, root=str(staged_root),
            output_dir=str(discovery_directory), repo=repo,
            environment=environment)
        input_row = batch["body"]["candidates"][0]
        expected_source = {
            "schema": "theory-candidate@v1",
            "artifact_id": input_row["candidate_record_id"],
            "byte_count": input_row["envelope_byte_count"],
            "sha256": input_row["envelope_sha256"],
        }
        if (discovery.get("stage") != "EXACT_BRAIDED_IDENTITY_RETURNED" or
                discovery.get("source_candidate") != expected_source):
            _reject("single candidate did not reach exact braided identity")
        c6 = operations["c6_run"](
            discovery_directory, str(staged_root), c6_directory, repo=repo,
            environment=environment)
        c7 = operations["c7_run"](
            discovery_directory, str(staged_root), c7_directory, repo=repo,
            environment=environment)
        if (c6.get("all_six_receipts_proved") is not True or
                c6.get("public_durable_reopen_passed") is not True or
                c7.get("public_durable_reopen_passed") is not True):
            _reject("single candidate assurance roots did not close")
        if operations["batch_build"](
                root, [candidate_file],
                blocking_profile="braided_fusion_category") != batch:
            _reject("single-candidate input changed during execution")
        if operations["batch_build"](
                str(staged_root), [staged_candidate],
                blocking_profile="braided_fusion_category") != batch:
            _reject("single-candidate private input changed during execution")
        archived = operations["archive_run"](
            discovery_directory, str(staged_root),
            c6_directory, c6["manifest_id"],
            c7_directory, c7["manifest_id"], archive_directory, repo=repo)
        if operations["archive_reopen"](
                archive_directory, archived["manifest_id"]) != archived:
            _reject("single-candidate staging archive did not reopen")
        operations["replace"](str(archive_directory), str(output))
        _fsync_directory(output.parent, operations)
        reopened = operations["archive_reopen"](
            output, archived["manifest_id"])
        if reopened != archived:
            _reject("published single-candidate archive did not reopen")
        return _summary(batch, reopened)
    except FactorizedBraidedSingleCandidateCampaignRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedSingleCandidateCampaignRejected(
            "single-candidate campaign did not close") from exc
    finally:
        operations["rmtree"](str(staging), ignore_errors=True)


_PRODUCTION_OPERATIONS = MappingProxyType({
    "batch_build": _PRODUCTION_BATCH_BUILD,
    "require_output": _PRODUCTION_REQUIRE_OUTPUT,
    "discovery_run": _PRODUCTION_DISCOVERY_RUN,
    "c6_run": _PRODUCTION_C6_RUN,
    "c7_run": _PRODUCTION_C7_RUN,
    "archive_run": _PRODUCTION_ARCHIVE_RUN,
    "archive_reopen": _PRODUCTION_ARCHIVE_REOPEN,
    "mkdtemp": _PRODUCTION_MKDTEMP,
    "replace": _PRODUCTION_REPLACE,
    "open_fd": _PRODUCTION_OPEN_FD,
    "fsync": _PRODUCTION_FSYNC,
    "close": _PRODUCTION_CLOSE,
    "rmtree": _PRODUCTION_RMTREE,
    "open_file": _PRODUCTION_OPEN,
})


def _bind_public_run(guard, core, operations):
    """Keep production orchestration inputs outside mutable module globals."""
    def public_run(
            root, candidate_file, output_directory, *, repo=DISCOVERY.REPO,
            environment=None):
        guard()
        configured = (
            os.environ.copy() if environment is None else dict(environment))
        if configured != dict(os.environ):
            _reject(
                "single-candidate campaign requires current exact environment")
        return core(
            root, candidate_file, output_directory, repo, configured,
            operations)
    return public_run


run_real = _bind_public_run(
    _require_callpoints, _run_core, _PRODUCTION_OPERATIONS)
run_real.__doc__ = (
    "Run and durably retain one exact candidate using existing owners.")


def reopen(archive_directory, manifest_id):
    """Deep-reopen the final archive without any intermediate source root."""
    _require_callpoints()
    archived = _PRODUCTION_ARCHIVE_REOPEN(archive_directory, manifest_id)
    if archived.get("public_durable_reopen_passed") is not True:
        _reject("single-candidate final archive did not deeply reopen")
    return archived


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--root")
    parser.add_argument("--candidate")
    parser.add_argument("--output-directory")
    parser.add_argument("--repo", default=DISCOVERY.REPO)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "factorized braided single-candidate campaign: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not all((arguments.root, arguments.candidate,
                arguments.output_directory)):
        parser.error("--run-real requires root, candidate, and output")
    print(CI.canonical_json(run_real(
        arguments.root, arguments.candidate, arguments.output_directory,
        repo=arguments.repo)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
