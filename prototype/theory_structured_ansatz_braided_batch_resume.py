#!/usr/bin/env python3
"""Candidate-local conservative resume for one finite structured-ansatz batch.

Only a fully published, deeply reopened single-candidate archive is reusable.
An interrupted candidate is recomputed from its beginning in a fresh sibling
staging directory.  The input envelopes and payloads are copied byte-exactly
into the campaign root before work starts.  A terminal RESULT/COMPLETE root is
never a resume root.  This operational batch grants no scientific authority;
each retained category closure remains owned by its existing public archive.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import tempfile

import jsonschema

import canonical_identity as CI
import theory_factorized_braided_single_candidate_campaign as SINGLE
import theory_structured_ansatz_candidate_batch as BATCH


SCHEMA = "structured-ansatz-braided-batch-resume@v1-candidate"
PLAN_PREFIX = "structured-ansatz-braided-batch-plan-sha256-"
RECEIPT_PREFIX = "structured-ansatz-braided-batch-member-receipt-sha256-"
RESULT_PREFIX = "structured-ansatz-braided-batch-result-sha256-"
COMPLETE_PREFIX = "structured-ansatz-braided-batch-complete-sha256-"
_DOMAIN = b"autoTQFT\0structured-ansatz-braided-batch-resume@v1\0"
_PLAN_FILE = "PLAN.json"
_BATCH_FILE = "BATCH.json"
_RESULT_FILE = "RESULT.json"
_COMPLETE_FILE = "COMPLETE.json"
_INPUTS_DIRECTORY = "inputs"
_MEMBERS_DIRECTORY = "members"
_RECEIPT_FILE = "RECEIPT.json"
_ARCHIVE_DIRECTORY = "archive"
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

_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_structured_ansatz_braided_batch_resume_v1_candidate.schema.json")
_IMPLEMENTATION_PATHS = (
    ("batch_resume_runner", Path(__file__)),
    ("batch_resume_schema", _SCHEMA_PATH),
    ("single_candidate_campaign", Path(SINGLE.__file__)),
    ("candidate_batch", Path(BATCH.__file__)),
    ("candidate_batch_schema", BATCH._SCHEMA_PATH),
)
_TEST_TOKEN = object()
_PRODUCTION_SINGLE_RUN = SINGLE.run_real
_PRODUCTION_SINGLE_REOPEN = SINGLE.reopen


class StructuredAnsatzBraidedBatchResumeRejected(ValueError):
    """The campaign, completed candidate, or terminal join failed closed."""


def _reject(message):
    raise StructuredAnsatzBraidedBatchResumeRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, kind, body):
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise StructuredAnsatzBraidedBatchResumeRejected(
            "batch-resume schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_document(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise StructuredAnsatzBraidedBatchResumeRejected(
            "batch-resume document fails its strict schema") from exc
    kind = document["document_kind"]
    field, prefix = {
        "PLAN": ("plan_id", PLAN_PREFIX),
        "MEMBER_RECEIPT": ("receipt_id", RECEIPT_PREFIX),
        "RESULT": ("result_id", RESULT_PREFIX),
        "COMPLETE": ("complete_id", COMPLETE_PREFIX),
    }[kind]
    if (document["schema"] != SCHEMA or
            document[field] != _content_id(prefix, kind, document["body"]) or
            any(document["body"]["authorities"].get(name) is not value
                for name, value in _FALSE_AUTHORITIES.items())):
        _reject("batch-resume document crossed its authority or identity")
    return document


def _load_document(path):
    try:
        raw = _read_regular(path)
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise StructuredAnsatzBraidedBatchResumeRejected(
            "batch-resume document is unavailable") from exc
    if CI.canonical_bytes(document) != raw:
        _reject("batch-resume document is not canonical exact JSON")
    return _validate_document(document), raw


def _read_regular(path):
    try:
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or path.is_symlink():
            _reject("batch-resume artifact is not one regular file")
        raw = path.read_bytes()
        after = path.lstat()
    except OSError as exc:
        raise StructuredAnsatzBraidedBatchResumeRejected(
            "batch-resume artifact is unavailable") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject("batch-resume artifact changed while it was read")
    return raw


def _validate_batch(document, root):
    try:
        return BATCH.validate(document, root=root)
    except (BATCH.StructuredAnsatzCandidateBatchRejected,
            OSError, TypeError, ValueError) as exc:
        raise StructuredAnsatzBraidedBatchResumeRejected(
            "batch-resume input candidate set is invalid") from exc


def _load_batch(raw, root):
    try:
        return BATCH.loads(raw, root=root)
    except (BATCH.StructuredAnsatzCandidateBatchRejected,
            OSError, TypeError, ValueError) as exc:
        raise StructuredAnsatzBraidedBatchResumeRejected(
            "batch-resume frozen candidate set is invalid") from exc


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
                _reject("batch-resume write made no progress")
            offset += written
        os.fsync(handle.fileno())
    _fsync_directory(path.parent)


def _write_document(path, document):
    _validate_document(document)
    raw = CI.canonical_bytes(document)
    _write_new(path, raw)
    return raw


def _bindings():
    rows = []
    for logical_name, path in _IMPLEMENTATION_PATHS:
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise StructuredAnsatzBraidedBatchResumeRejected(
                "batch-resume implementation source is unavailable") from exc
        rows.append({
            "logical_name": logical_name,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return rows


_FROZEN_BINDINGS = tuple(
    (row["logical_name"], row["byte_count"], row["sha256"])
    for row in _bindings())


def _current_bindings():
    rows = _bindings()
    observed = tuple(
        (row["logical_name"], row["byte_count"], row["sha256"])
        for row in rows)
    if observed != _FROZEN_BINDINGS:
        _reject("batch-resume implementation changed after import")
    return rows


def _plan_document(batch, batch_raw):
    body = {
        "authority": (
            "finite_untrusted_candidate_plan_local_complete_member_resume_"
            "no_scientific_authority"),
        "batch_id": batch["batch_id"],
        "batch_byte_count": len(batch_raw),
        "batch_sha256": _sha256(batch_raw),
        "candidate_count": batch["body"]["candidate_count"],
        "implementation_bindings": _current_bindings(),
        "immutable_input_snapshot": True,
        "candidate_is_resume_unit": True,
        "incomplete_candidate_restarts_from_beginning": True,
        "cross_version_reuse_allowed": False,
        "final_result_is_resume_root": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "document_kind": "PLAN",
        "plan_id": _content_id(PLAN_PREFIX, "PLAN", body),
        "body": body,
    })


def _receipt_document(plan, batch, row, archived):
    body = {
        "authority": (
            "one_deep_reopened_candidate_archive_operational_receipt_"
            "no_scientific_authority"),
        "plan_id": plan["plan_id"],
        "batch_id": batch["batch_id"],
        "candidate_ordinal": row["candidate_ordinal"],
        "candidate_record_id": row["candidate_record_id"],
        "archive_manifest_id": archived["manifest_id"],
        "verified_category_member": archived["verified_category_member"],
        "artifact_count": archived["artifact_count"],
        "public_durable_reopen_passed": True,
        "complete_candidate_reusable": True,
        "partial_candidate_reusable": False,
        "category_algebra_recomputed_by_receipt": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "document_kind": "MEMBER_RECEIPT",
        "receipt_id": _content_id(
            RECEIPT_PREFIX, "MEMBER_RECEIPT", body),
        "body": body,
    })


def _result_document(plan, batch, receipts):
    body = {
        "authority": (
            "complete_ordered_candidate_archive_accounting_"
            "no_scientific_authority"),
        "plan_id": plan["plan_id"],
        "batch_id": batch["batch_id"],
        "candidate_count": len(receipts),
        "completed_candidate_count": len(receipts),
        "receipt_ids": [row["receipt_id"] for row in receipts],
        "all_candidate_archives_deep_reopened": True,
        "candidate_reuse_provenance_scientifically_inert": True,
        "category_algebra_recomputed_by_result": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "document_kind": "RESULT",
        "result_id": _content_id(RESULT_PREFIX, "RESULT", body),
        "body": body,
    })


def _complete_document(plan, batch, result, result_raw):
    body = {
        "authority": "terminal_batch_observation_root_no_scientific_authority",
        "plan_id": plan["plan_id"],
        "batch_id": batch["batch_id"],
        "result_id": result["result_id"],
        "result_byte_count": len(result_raw),
        "result_sha256": _sha256(result_raw),
        "terminal_root_not_resume_eligible": True,
        "published_last": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "document_kind": "COMPLETE",
        "complete_id": _content_id(COMPLETE_PREFIX, "COMPLETE", body),
        "body": body,
    })


def _copy_inputs(batch, source_root, snapshot_root):
    snapshot_root.mkdir()
    paths = sorted({
        row[field]
        for row in batch["body"]["candidates"]
        for field in ("envelope_file", "payload_file")
    })
    for relative in paths:
        source = Path(source_root) / relative
        target = snapshot_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = source.read_bytes()
        _write_new(target, raw)
    for directory in sorted(
            {snapshot_root, *(path.parent for path in snapshot_root.rglob("*"))},
            key=lambda path: len(path.parts), reverse=True):
        if directory.is_dir():
            _fsync_directory(directory)


def _initialize(batch, source_root, output):
    batch_raw = CI.canonical_bytes(batch)
    plan = _plan_document(batch, batch_raw)
    staging = Path(tempfile.mkdtemp(
        prefix=".autotqft-structured-ansatz-batch-init-",
        dir=str(output.parent)))
    try:
        _copy_inputs(batch, source_root, staging / _INPUTS_DIRECTORY)
        if _load_batch(
                batch_raw, str(staging / _INPUTS_DIRECTORY)) != batch:
            _reject("batch-resume copied input snapshot changed")
        _write_new(staging / _BATCH_FILE, batch_raw)
        _write_document(staging / _PLAN_FILE, plan)
        (staging / _MEMBERS_DIRECTORY).mkdir()
        _fsync_directory(staging / _MEMBERS_DIRECTORY)
        _fsync_directory(staging)
        os.replace(staging, output)
        _fsync_directory(output.parent)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
    return plan


def _open_plan(batch, output):
    if output.is_symlink() or not output.is_dir():
        _reject("batch-resume root is not one real directory")
    if (output / _COMPLETE_FILE).exists():
        _reject("terminal batch root is not resume eligible")
    stored_raw = _read_regular(output / _BATCH_FILE)
    if stored_raw != CI.canonical_bytes(batch):
        _reject("batch-resume input differs from its frozen batch")
    _load_batch(stored_raw, str(output / _INPUTS_DIRECTORY))
    plan, _raw = _load_document(output / _PLAN_FILE)
    if plan != _plan_document(batch, stored_raw):
        _reject("batch-resume plan or implementation binding changed")
    return plan


def _member_directory(output, ordinal):
    return output / _MEMBERS_DIRECTORY / ("member-%08d" % ordinal)


def _open_receipt(plan, batch, row, directory, single_reopen):
    if directory.is_symlink() or not directory.is_dir():
        _reject("completed candidate directory is not one real directory")
    if {path.name for path in directory.iterdir()} != {
            _ARCHIVE_DIRECTORY, _RECEIPT_FILE}:
        _reject("completed candidate directory has unexpected content")
    archive = directory / _ARCHIVE_DIRECTORY
    if archive.is_symlink() or not archive.is_dir():
        _reject("completed candidate archive is not one real directory")
    receipt, _raw = _load_document(directory / _RECEIPT_FILE)
    body = receipt["body"]
    archived = single_reopen(
        archive, body["archive_manifest_id"])
    expected = _receipt_document(plan, batch, row, archived)
    if receipt != expected:
        _reject("completed candidate receipt or archive changed")
    return receipt


def _run_member(plan, batch, row, snapshot_root, output, single_run,
                single_reopen):
    final = _member_directory(output, row["candidate_ordinal"])
    if final.exists() or final.is_symlink():
        return _open_receipt(
            plan, batch, row, final, single_reopen), True
    staging = Path(tempfile.mkdtemp(
        prefix=".autotqft-structured-ansatz-member-",
        dir=str(output.parent)))
    try:
        summary = single_run(
            str(snapshot_root), row["envelope_file"],
            staging / _ARCHIVE_DIRECTORY)
        if (summary.get("candidate_record_id") !=
                row["candidate_record_id"] or
                summary.get("candidate_count") != 1 or
                summary.get("completed_candidate_count") != 1 or
                summary.get("incomplete_candidate_count") != 0 or
                summary.get("public_durable_reopen_passed") is not True):
            _reject("single-candidate campaign returned the wrong work unit")
        archived = single_reopen(
            staging / _ARCHIVE_DIRECTORY,
            summary["lane_neutral_archive_manifest_id"])
        receipt = _receipt_document(plan, batch, row, archived)
        _write_document(staging / _RECEIPT_FILE, receipt)
        _fsync_directory(staging)
        os.replace(staging, final)
        _fsync_directory(final.parent)
        return _open_receipt(
            plan, batch, row, final, single_reopen), False
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


def _input_topology(batch, root):
    expected_files = {
        Path(row[field])
        for row in batch["body"]["candidates"]
        for field in ("envelope_file", "payload_file")
    }
    expected_directories = {
        parent
        for relative in expected_files
        for parent in relative.parents
        if parent != Path(".")
    }
    observed_files = set()
    observed_directories = set()
    for path in root.rglob("*"):
        if path.is_symlink():
            _reject("batch-resume input snapshot contains a symlink")
        relative = path.relative_to(root)
        try:
            metadata = path.lstat()
        except OSError as exc:
            raise StructuredAnsatzBraidedBatchResumeRejected(
                "batch-resume input snapshot is unavailable") from exc
        if stat.S_ISREG(metadata.st_mode):
            observed_files.add(relative)
        elif stat.S_ISDIR(metadata.st_mode):
            observed_directories.add(relative)
        else:
            _reject("batch-resume input snapshot has a special file")
    if (observed_files != expected_files or
            observed_directories != expected_directories):
        _reject("batch-resume input snapshot topology changed")


def _topology(output, batch):
    allowed = {_BATCH_FILE, _PLAN_FILE, _INPUTS_DIRECTORY, _MEMBERS_DIRECTORY,
               _RESULT_FILE, _COMPLETE_FILE}
    if any(path.name not in allowed for path in output.iterdir()):
        _reject("batch-resume root contains an unexpected entry")
    for name in (_INPUTS_DIRECTORY, _MEMBERS_DIRECTORY):
        directory = output / name
        try:
            metadata = directory.lstat()
        except OSError as exc:
            raise StructuredAnsatzBraidedBatchResumeRejected(
                "batch-resume required directory is unavailable") from exc
        if (directory.is_symlink() or
                not stat.S_ISDIR(metadata.st_mode) or
                Path(os.path.realpath(directory)).parent !=
                    Path(os.path.realpath(output))):
            _reject("batch-resume required directory escaped its root")
    members = output / _MEMBERS_DIRECTORY
    _input_topology(batch, output / _INPUTS_DIRECTORY)
    allowed_members = {
        "member-%08d" % ordinal
        for ordinal in range(1, batch["body"]["candidate_count"] + 1)}
    for path in members.iterdir():
        try:
            metadata = path.lstat()
        except OSError as exc:
            raise StructuredAnsatzBraidedBatchResumeRejected(
                "batch-resume member topology is unavailable") from exc
        if (path.name not in allowed_members or path.is_symlink() or
                not stat.S_ISDIR(metadata.st_mode) or
                Path(os.path.realpath(path)).parent !=
                    Path(os.path.realpath(members))):
            _reject("batch-resume member topology changed")


def _contains(parent, child):
    try:
        return os.path.commonpath((str(parent), str(child))) == str(parent)
    except ValueError:
        return False


def _require_output_boundary(output, source_root):
    target = Path(os.path.realpath(output.parent)) / output.name
    protected = (
        Path(os.path.realpath(Path(source_root).absolute())),
        Path(os.path.realpath(SINGLE.DISCOVERY.REPO)),
    )
    if any(_contains(path, target) or _contains(target, path)
           for path in protected):
        _reject("batch-resume output overlaps an input or repository")
    return target


def _reopen_core(output, single_reopen):
    if output.is_symlink() or not output.is_dir():
        _reject("terminal batch root is not one real directory")
    batch_raw = _read_regular(output / _BATCH_FILE)
    batch = _load_batch(batch_raw, str(output / _INPUTS_DIRECTORY))
    plan, _plan_raw = _load_document(output / _PLAN_FILE)
    if plan != _plan_document(batch, batch_raw):
        _reject("terminal batch plan changed")
    _topology(output, batch)
    receipts = [
        _open_receipt(
            plan, batch, row,
            _member_directory(output, row["candidate_ordinal"]),
            single_reopen)
        for row in batch["body"]["candidates"]]
    result, result_raw = _load_document(output / _RESULT_FILE)
    if result != _result_document(plan, batch, receipts):
        _reject("terminal batch result changed")
    complete, _complete_raw = _load_document(output / _COMPLETE_FILE)
    if complete != _complete_document(plan, batch, result, result_raw):
        _reject("terminal batch COMPLETE join changed")
    return {
        "plan_id": plan["plan_id"],
        "batch_id": batch["batch_id"],
        "result_id": result["result_id"],
        "complete_id": complete["complete_id"],
        "candidate_count": len(receipts),
        "all_candidate_archives_deep_reopened": True,
        "terminal_root_not_resume_eligible": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _execute(batch, source_root, output_directory, single_run, single_reopen,
             *, _test_token=None):
    if _test_token is not _TEST_TOKEN and (
            single_run is not SINGLE.run_real or
            single_reopen is not SINGLE.reopen):
        _reject("batch-resume execution is not the production route")
    _validate_batch(batch, source_root)
    output = Path(output_directory).absolute()
    source_path = Path(source_root).absolute()
    if source_path.is_symlink() or not source_path.is_dir():
        _reject("batch-resume source root is not one real directory")
    if (output.is_symlink() or not output.parent.is_dir() or
            output.parent.is_symlink()):
        _reject("batch-resume output parent is invalid")
    output = _require_output_boundary(output, source_root)
    plan = (
        _initialize(batch, source_root, output)
        if not output.exists() else _open_plan(batch, output))
    _topology(output, batch)
    if (output / _RESULT_FILE).exists():
        receipts = [
            _open_receipt(
                plan, batch, row,
                _member_directory(output, row["candidate_ordinal"]),
                single_reopen)
            for row in batch["body"]["candidates"]]
        result, result_raw = _load_document(output / _RESULT_FILE)
        if result != _result_document(plan, batch, receipts):
            _reject("result-only batch root changed")
        complete = _complete_document(plan, batch, result, result_raw)
        _write_document(output / _COMPLETE_FILE, complete)
        reopened = _reopen_core(output, single_reopen)
        return {
            **reopened,
            "candidate_archive_reused_count": len(receipts),
            "candidate_archive_fresh_count": 0,
        }
    receipts = []
    reused = 0
    snapshot = output / _INPUTS_DIRECTORY
    for row in batch["body"]["candidates"]:
        receipt, was_reused = _run_member(
            plan, batch, row, snapshot, output, single_run, single_reopen)
        receipts.append(receipt)
        reused += int(was_reused)
    result = _result_document(plan, batch, receipts)
    result_raw = _write_document(output / _RESULT_FILE, result)
    complete = _complete_document(plan, batch, result, result_raw)
    _write_document(output / _COMPLETE_FILE, complete)
    reopened = _reopen_core(output, single_reopen)
    return {
        **reopened,
        "candidate_archive_reused_count": reused,
        "candidate_archive_fresh_count": len(receipts) - reused,
    }


def run(batch, *, source_root, output_directory):
    """Run or conservatively resume one exact finite candidate batch."""
    return _execute(
        batch, source_root, output_directory,
        _PRODUCTION_SINGLE_RUN, _PRODUCTION_SINGLE_REOPEN)


def reopen(output_directory):
    """Deep-reopen a terminal batch and every standalone candidate archive."""
    return _reopen_core(
        Path(output_directory).absolute(), _PRODUCTION_SINGLE_REOPEN)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--batch-manifest")
    parser.add_argument("--source-root")
    parser.add_argument("--output-directory")
    arguments = parser.parse_args(argv)
    if not arguments.run:
        print(
            "structured-ansatz braided batch resume: UNRUN "
            "(explicit --run required)")
        return 0
    if not all((arguments.batch_manifest, arguments.source_root,
                arguments.output_directory)):
        parser.error("--run requires batch manifest, source root, and output")
    raw = Path(arguments.batch_manifest).read_bytes()
    batch = BATCH.loads(raw, root=arguments.source_root)
    print(CI.canonical_json(run(
        batch, source_root=arguments.source_root,
        output_directory=arguments.output_directory)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
