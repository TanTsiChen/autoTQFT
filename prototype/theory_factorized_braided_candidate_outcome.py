#!/usr/bin/env python3
"""Publish one normal-return structured-ansatz candidate outcome atomically.

An unresolved causal search is retained as an operationally complete outcome,
never as evidence of nonexistence.  A positive discovery continues through
the existing two-path C6, independent C7, and lane-neutral archive owners.
An interruption publishes no OUTCOME and therefore remains recomputable from
the beginning of this candidate.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tempfile
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import theory_factorized_braided_discovery as DISCOVERY
import theory_factorized_braided_independent_c7_archive as C7
import theory_factorized_braided_lane_neutral_archive as LANE
import theory_factorized_braided_single_candidate_campaign as SINGLE
import theory_factorized_braided_two_path_c6_archive as C6
import theory_structured_ansatz_candidate_batch as BATCH


SCHEMA = "theory-factorized-braided-candidate-outcome@v1-candidate"
ID_PREFIX = "theory-factorized-braided-candidate-outcome-sha256-"
SUMMARY_PREFIX = "theory-factorized-braided-discovery-summary-sha256-"
SUMMARY_SCHEMA = "theory-factorized-braided-discovery-summary@v1-candidate"
AUTHORITY = (
    "one_normal_return_structured_ansatz_candidate_outcome_"
    "no_completeness_or_lifecycle_authority")
_DOMAIN = b"autoTQFT\0factorized-braided-candidate-outcome@v1\0"
_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_factorized_braided_candidate_outcome_v1_candidate.schema.json")
_INPUT = "input"
_DISCOVERY = "discovery"
_C6 = "c6"
_C7 = "c7"
_ARCHIVE = "archive"
_SUMMARY_FILE = "DISCOVERY_SUMMARY.json"
_OUTCOME_FILE = "OUTCOME.json"
_TEST_TOKEN = object()
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})


class FactorizedBraidedCandidateOutcomeRejected(ValueError):
    """The candidate, normal-return disposition, or durable join changed."""


def _reject(message):
    raise FactorizedBraidedCandidateOutcomeRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(body):
    return ID_PREFIX + _sha256(_DOMAIN + CI.canonical_bytes(body))


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise FactorizedBraidedCandidateOutcomeRejected(
            "factorized candidate outcome schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_document(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise FactorizedBraidedCandidateOutcomeRejected(
            "factorized candidate outcome fails its strict schema") from exc
    body = document["body"]
    if (document["outcome_id"] != _content_id(body) or
            body["authority"] != AUTHORITY or
            any(body["authorities"].get(name) is not value
                for name, value in _FALSE_AUTHORITIES.items())):
        _reject("factorized candidate outcome identity or authority changed")
    positive = body["disposition"] == "VERIFIED_POSITIVE_ARCHIVED"
    optional = (
        body["c6_manifest_id"], body["c7_manifest_id"],
        body["lane_neutral_archive_manifest_id"],
        body["verified_category_member"])
    if positive != all(value is not None for value in optional):
        _reject("factorized candidate outcome positive closure is incomplete")
    if not positive and any(value is not None for value in optional):
        _reject("factorized unresolved outcome acquired positive evidence")
    return document


def _read_exact(path):
    try:
        before = path.lstat()
        if (path.is_symlink() or not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject("factorized candidate outcome leaf is not regular")
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
        after = path.lstat()
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise FactorizedBraidedCandidateOutcomeRejected(
            "factorized candidate outcome leaf is unavailable") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size or CI.canonical_bytes(document) != raw):
        _reject("factorized candidate outcome leaf changed")
    return document, raw


def _fsync_directory(path):
    descriptor = os.open(
        str(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_new(path, raw):
    with open(path, "xb", buffering=0) as handle:
        offset = 0
        while offset < len(raw):
            written = handle.write(raw[offset:])
            if not written:
                _reject("factorized candidate outcome write made no progress")
            offset += written
        os.fsync(handle.fileno())
    _fsync_directory(path.parent)


def _candidate(root, candidate_file, batch_build):
    try:
        batch = batch_build(
            root, [candidate_file],
            blocking_profile="braided_fusion_category")
    except (BATCH.StructuredAnsatzCandidateBatchRejected,
            OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedCandidateOutcomeRejected(
            "factorized candidate outcome input is invalid") from exc
    return batch, batch["body"]["candidates"][0]


def _document(batch, row, discovery, discovery_raw,
              c6=None, c7=None, archived=None):
    expected_source = {
        "schema": "theory-candidate@v1",
        "artifact_id": row["candidate_record_id"],
        "byte_count": row["envelope_byte_count"],
        "sha256": row["envelope_sha256"],
    }
    if (discovery.get("profile") != DISCOVERY.PROFILE or
            discovery.get("source_candidate") != expected_source):
        _reject("factorized discovery returned the wrong candidate")
    positive = discovery["stage"] == "EXACT_BRAIDED_IDENTITY_RETURNED"
    if discovery["stage"] not in {
            "EXACT_BRAIDED_IDENTITY_RETURNED", "CAUSAL_BRAIDED_UNRESOLVED"}:
        _reject("factorized candidate discovery disposition changed")
    if positive != all(value is not None for value in (c6, c7, archived)):
        _reject("factorized candidate positive assurance join changed")
    body = {
        "authority": AUTHORITY,
        "candidate_batch_id": batch["batch_id"],
        "candidate_record_id": row["candidate_record_id"],
        "candidate_ordinal": 1,
        "disposition": (
            "VERIFIED_POSITIVE_ARCHIVED" if positive else
            "UNRESOLVED_NORMAL_RETURN"),
        "discovery_summary": {
            "artifact_id": SUMMARY_PREFIX + _sha256(discovery_raw),
            "artifact_schema": SUMMARY_SCHEMA,
            "byte_count": len(discovery_raw),
            "sha256": _sha256(discovery_raw),
        },
        "c6_manifest_id": None if c6 is None else c6["manifest_id"],
        "c7_manifest_id": None if c7 is None else c7["manifest_id"],
        "lane_neutral_archive_manifest_id": (
            None if archived is None else archived["manifest_id"]),
        "verified_category_member": (
            None if archived is None else archived["verified_category_member"]),
        "normal_return_observed": True,
        "unresolved_is_not_nonexistence": True,
        "candidate_is_complete_resume_unit": True,
        "partial_candidate_reusable": False,
        "published_last_inside_atomic_member": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "outcome_id": _content_id(body),
        "body": body,
    })


def _topology(output, positive):
    expected = {_INPUT, _SUMMARY_FILE, _OUTCOME_FILE}
    if positive:
        expected.update({_C6, _C7, _ARCHIVE})
    observed = {path.name for path in output.iterdir()}
    if observed != expected:
        _reject("factorized candidate outcome topology changed")
    for name in expected:
        path = output / name
        info = path.lstat()
        if name in {_SUMMARY_FILE, _OUTCOME_FILE}:
            valid = stat.S_ISREG(info.st_mode) and info.st_nlink == 1
        else:
            valid = stat.S_ISDIR(info.st_mode)
        if path.is_symlink() or not valid:
            _reject("factorized candidate outcome entry changed type")


def _input_topology(root, row):
    expected_files = {Path(row["payload_file"]), Path(row["envelope_file"])}
    expected_directories = {
        parent for relative in expected_files for parent in relative.parents
        if parent != Path(".")}
    observed_files = set()
    observed_directories = set()
    discovery = root / _DISCOVERY
    for path in root.rglob("*"):
        if path.is_symlink():
            _reject("factorized candidate private input contains a symlink")
        info = path.lstat()
        try:
            inside_discovery = os.path.commonpath((
                str(discovery), str(path))) == str(discovery)
        except ValueError:
            inside_discovery = False
        if inside_discovery:
            if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
                _reject("factorized discovery contains a special file")
            continue
        relative = path.relative_to(root)
        if stat.S_ISREG(info.st_mode):
            if info.st_nlink != 1:
                _reject("factorized candidate private input has a hard link")
            observed_files.add(relative)
        elif stat.S_ISDIR(info.st_mode):
            observed_directories.add(relative)
        else:
            _reject("factorized candidate private input has a special file")
    if (observed_files != expected_files or
            observed_directories != expected_directories):
        _reject("factorized candidate private input topology changed")


def _reopen_core(root, candidate_file, output, repo, operations):
    if output.is_symlink() or not output.is_dir():
        _reject("factorized candidate outcome root is unavailable")
    batch, row = _candidate(root, candidate_file, operations["batch_build"])
    staged_root = output / _INPUT
    staged_batch, staged_row = _candidate(
        str(staged_root), row["envelope_file"], operations["batch_build"])
    if staged_batch != batch or staged_row != row:
        _reject("factorized candidate private input snapshot changed")
    _input_topology(staged_root, row)
    summary, summary_raw = _read_exact(output / _SUMMARY_FILE)
    discovery = operations["discovery_reopen"](
        staged_row["envelope_file"], root=str(staged_root),
        output_dir=str(staged_root / _DISCOVERY), repo=repo)
    if summary != discovery:
        _reject("factorized candidate discovery summary changed")
    positive = discovery["stage"] == "EXACT_BRAIDED_IDENTITY_RETURNED"
    _topology(output, positive)
    c6 = c7 = archived = None
    outcome, _outcome_raw = _read_exact(output / _OUTCOME_FILE)
    body = outcome["body"]
    if positive:
        c6 = operations["c6_reopen"](
            staged_root / _DISCOVERY, str(staged_root), output / _C6,
            body["c6_manifest_id"], repo=repo)
        c7 = operations["c7_reopen"](
            staged_root / _DISCOVERY, str(staged_root), output / _C7,
            body["c7_manifest_id"], repo=repo)
        archived = operations["archive_reopen"](
            output / _ARCHIVE,
            body["lane_neutral_archive_manifest_id"])
    expected = _document(
        batch, row, discovery, summary_raw, c6, c7, archived)
    if outcome != expected:
        _reject("factorized candidate outcome join changed")
    return {
        "outcome_id": outcome["outcome_id"],
        "candidate_batch_id": batch["batch_id"],
        "candidate_record_id": row["candidate_record_id"],
        "disposition": body["disposition"],
        "verified_category_member": body["verified_category_member"],
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _execute(root, candidate_file, output_directory, repo, environment,
             operations, *, _test_token=None):
    if _test_token is not _TEST_TOKEN and operations is not _PRODUCTION_OPERATIONS:
        _reject("factorized candidate outcome operations are not production")
    batch, row = _candidate(root, candidate_file, operations["batch_build"])
    output = operations["require_output"](
        output_directory, root, environment, repo=repo)
    staging = Path(operations["mkdtemp"](
        prefix=".autotqft-factorized-candidate-outcome-",
        dir=str(output.parent)))
    try:
        staged_root = staging / _INPUT
        staged_candidate = operations["stage_input"](
            batch, root, staged_root, operations)
        discovery = operations["discovery_run"](
            staged_candidate, root=str(staged_root),
            output_dir=str(staged_root / _DISCOVERY), repo=repo,
            environment=environment)
        discovery_raw = CI.canonical_bytes(discovery)
        _write_new(staging / _SUMMARY_FILE, discovery_raw)
        c6 = c7 = archived = None
        if discovery.get("stage") == "EXACT_BRAIDED_IDENTITY_RETURNED":
            c6 = operations["c6_run"](
                staged_root / _DISCOVERY, str(staged_root), staging / _C6,
                repo=repo, environment=environment)
            c7 = operations["c7_run"](
                staged_root / _DISCOVERY, str(staged_root), staging / _C7,
                repo=repo, environment=environment)
            if (c6.get("public_durable_reopen_passed") is not True or
                    c7.get("public_durable_reopen_passed") is not True):
                _reject("factorized candidate assurances did not close")
            archived = operations["archive_run"](
                staged_root / _DISCOVERY, str(staged_root),
                staging / _C6, c6["manifest_id"],
                staging / _C7, c7["manifest_id"],
                staging / _ARCHIVE, repo=repo)
            if archived.get("public_durable_reopen_passed") is not True:
                _reject("factorized candidate archive did not close")
        outcome = _document(
            batch, row, discovery, discovery_raw, c6, c7, archived)
        if operations["batch_build"](
                root, [candidate_file],
                blocking_profile="braided_fusion_category") != batch:
            _reject("factorized candidate source input changed during execution")
        _write_new(staging / _OUTCOME_FILE, CI.canonical_bytes(outcome))
        _fsync_directory(staging)
        _reopen_core(Path(root), candidate_file, staging, repo, operations)
        operations["replace"](str(staging), str(output))
        _fsync_directory(output.parent)
        return _reopen_core(
            Path(root), candidate_file, output, repo, operations)
    except FactorizedBraidedCandidateOutcomeRejected:
        raise
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise FactorizedBraidedCandidateOutcomeRejected(
            "factorized candidate did not reach one normal-return outcome") \
            from exc
    finally:
        if staging.exists():
            operations["rmtree"](str(staging), ignore_errors=True)


_PRODUCTION_OPERATIONS = MappingProxyType({
    "batch_build": BATCH.build,
    "stage_input": SINGLE._stage_candidate_input,
    "require_output": SINGLE.SOURCE.require_fresh_output,
    "discovery_run": DISCOVERY.run,
    "discovery_reopen": DISCOVERY.reopen,
    "c6_run": C6.run_real,
    "c6_reopen": C6.reopen,
    "c7_run": C7.run_real,
    "c7_reopen": C7.reopen,
    "archive_run": LANE.run_real,
    "archive_reopen": LANE.reopen,
    "mkdtemp": tempfile.mkdtemp,
    "replace": os.replace,
    "rmtree": shutil.rmtree,
    "open_file": SINGLE._PRODUCTION_OPEN,
    "open_fd": SINGLE._PRODUCTION_OPEN_FD,
    "fsync": SINGLE._PRODUCTION_FSYNC,
    "close": SINGLE._PRODUCTION_CLOSE,
})


def run_real(root, candidate_file, output_directory, *,
             repo=DISCOVERY.REPO, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    if configured != dict(os.environ):
        _reject("factorized candidate outcome requires current environment")
    return _execute(
        root, candidate_file, output_directory, repo, configured,
        _PRODUCTION_OPERATIONS)


def reopen(root, candidate_file, output_directory, *, repo=DISCOVERY.REPO):
    return _reopen_core(
        Path(root), candidate_file, Path(output_directory).absolute(), repo,
        _PRODUCTION_OPERATIONS)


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
            "factorized braided candidate outcome: UNRUN "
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
