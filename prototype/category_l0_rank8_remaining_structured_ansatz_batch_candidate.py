#!/usr/bin/env python3
"""Materialize the unresolved rank-eight workload as untrusted ansatz inputs.

The package is a deterministic transport only.  It excludes the six rows in
the current verified-positive accounting candidate and converts each of the
remaining 39 exact N-only rows into the existing structured-ansatz envelope.
It invokes neither the category solver nor a verifier.  The existing bounded
candidate batch and candidate-local resume owners remain responsible for any
later execution.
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
import category_l0_rank8_verified_positive_workload_accounting_candidate as ACCOUNT
import theory_based_ring_ansatz_exactifier as EXACTIFIER
import theory_candidate as CANDIDATE
import theory_structured_ansatz_candidate_batch as BATCH


SCHEMA = (
    "category-l0-rank8-remaining-structured-ansatz-batch@v1-candidate")
ID_PREFIX = (
    "category-l0-rank8-remaining-structured-ansatz-batch-sha256-")
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-remaining-structured-ansatz-batch-"
    "implementation-sha256-")
AUTHORITY = (
    "deterministic_rank8_n_to_finite_untrusted_structured_ansatz_"
    "input_no_verdict")
RULESET = "rank8-l0-unresolved-n-to-structured-ansatz@v1"
_DOMAIN = b"autoTQFT\0rank8-remaining-structured-ansatz-batch@v1\0"
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_remaining_structured_ansatz_batch_v1_candidate.schema.json")
_PACKAGE_FILE = "PACKAGE.json"
_BATCH_FILE = "BATCH.json"
_PAYLOADS = "payloads"
_ENVELOPES = "envelopes"
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_remaining_structured_ansatz_batch_candidate.py",
    "prototype/schemas/category_l0_rank8_remaining_structured_ansatz_batch_v1_candidate.schema.json",
    "prototype/category_l0_rank8_verified_positive_workload_accounting_candidate.py",
    "prototype/schemas/category_l0_rank8_verified_positive_workload_accounting_v1_candidate.schema.json",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/theory_structured_ansatz_candidate_batch.py",
    "prototype/schemas/theory_structured_ansatz_candidate_batch_v1_candidate.schema.json",
    "prototype/theory_based_ring_ansatz_exactifier.py",
    "prototype/schemas/structured_based_ring_ansatz_v1_candidate.schema.json",
    "prototype/theory_candidate.py",
    "prototype/schemas/theory_candidate_v1.schema.json",
    "prototype/canonical_identity.py",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "execution_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
    "category_validity_authority": False,
    "category_existence_authority": False,
    "category_identity_authority": False,
    "solution_family_exhaustion_authority": False,
    "equivalence_authority": False,
    "own_canon_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
}


class Rank8RemainingStructuredAnsatzBatchRejected(ValueError):
    """The accounting, workload, candidate input, or package changed."""


def _reject(message):
    raise Rank8RemainingStructuredAnsatzBatchRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _read_regular(path):
    try:
        before = path.lstat()
        if (path.is_symlink() or not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject("rank-eight ansatz package leaf is not one regular file")
        raw = path.read_bytes()
        after = path.lstat()
    except OSError as exc:
        raise Rank8RemainingStructuredAnsatzBatchRejected(
            "rank-eight ansatz package leaf is unavailable") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject("rank-eight ansatz package leaf changed while read")
    return raw


def _load_exact(path):
    raw = _read_regular(path)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise Rank8RemainingStructuredAnsatzBatchRejected(
            "rank-eight ansatz package leaf is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject("rank-eight ansatz package leaf is not canonical JSON")
    return document, raw


def _write_new(path, raw):
    with open(path, "xb", buffering=0) as handle:
        offset = 0
        while offset < len(raw):
            written = handle.write(raw[offset:])
            if not written:
                _reject("rank-eight ansatz package write made no progress")
            offset += written
        os.fsync(handle.fileno())
    _fsync_directory(path.parent)


def _fsync_directory(path):
    descriptor = os.open(
        str(path), os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation():
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
        "complete_transitive_source_closure_claimed": False,
    }


def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank8RemainingStructuredAnsatzBatchRejected(
            "rank-eight ansatz package schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _reference(artifact_id, artifact_schema, raw):
    return {
        "artifact_id": artifact_id,
        "artifact_schema": artifact_schema,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _ansatz(row):
    spec = row["solver_spec"]
    return {
        "schema": EXACTIFIER.ANSATZ_SCHEMA,
        "ansatz_key": "l0-rank8-workload-%03d" % row["workload_ordinal"],
        "coefficient_ring": "Z",
        "fusion_tensor": {
            "rank": 8,
            "labels": list(spec["labels"]),
            "unit_label": spec["unit"],
            "coefficients": [list(value) for value in spec["N"]],
            "zero_coefficients_implicit": True,
        },
    }


def _rows(accounting, pointed, group):
    try:
        ACCOUNT.validate(accounting, pointed, group)
        workload, workload_raw = ACCOUNT._workload()
    except (ACCOUNT.Rank8VerifiedPositiveWorkloadAccountingRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8RemainingStructuredAnsatzBatchRejected(
            "rank-eight verified-positive accounting is invalid") from exc
    by_ordinal = {
        row["workload_ordinal"]: row for row in workload["body"]["rows"]}
    remaining = accounting["body"]["remaining_rows"]
    if (len(by_ordinal) != 45 or len(remaining) != 39 or
            [row["workload_ordinal"] for row in remaining] != sorted(
                row["workload_ordinal"] for row in remaining)):
        _reject("rank-eight unresolved workload partition changed")
    selected = []
    for projection in remaining:
        row = by_ordinal.get(projection["workload_ordinal"])
        if row is None or {
                key: row[key] for key in (
                    "workload_ordinal", "ring_ordinal", "ring_sha256",
                    "solver_spec_sha256")} != projection:
            _reject("rank-eight unresolved workload row changed")
        spec_raw = CI.canonical_bytes(row["solver_spec"])
        if _sha256(spec_raw) != row["solver_spec_sha256"]:
            _reject("rank-eight workload solver spec binding changed")
        selected.append(row)
    return workload, workload_raw, selected


def _package_id(body):
    return ID_PREFIX + _sha256(_DOMAIN + CI.canonical_bytes(body))


def _manifest(accounting, workload, workload_raw, batch, batch_raw, rows):
    candidates = []
    for ordinal, (workload_row, batch_row) in enumerate(
            zip(rows, batch["body"]["candidates"], strict=True), 1):
        ansatz_file = "%s/workload-%08d.json" % (
            _PAYLOADS, workload_row["workload_ordinal"])
        envelope_file = "%s/workload-%08d.json" % (
            _ENVELOPES, workload_row["workload_ordinal"])
        if (batch_row["candidate_ordinal"] != ordinal or
                batch_row["payload_file"] != ansatz_file or
                batch_row["envelope_file"] != envelope_file):
            _reject("rank-eight ansatz batch order changed")
        candidates.append({
            "candidate_ordinal": ordinal,
            "workload_ordinal": workload_row["workload_ordinal"],
            "ring_ordinal": workload_row["ring_ordinal"],
            "ring_sha256": workload_row["ring_sha256"],
            "solver_spec_sha256": workload_row["solver_spec_sha256"],
            "exactified_spec_sha256": _sha256(CI.canonical_bytes(
                EXACTIFIER._compile_spec(_ansatz(workload_row)))),
            "n_tensor_transport_exact": True,
            "ansatz_file": ansatz_file,
            "ansatz_sha256": batch_row["payload_sha256"],
            "envelope_file": envelope_file,
            "candidate_record_id": batch_row["candidate_record_id"],
        })
    accounting_raw = CI.canonical_bytes(accounting)
    body = {
        "authority": AUTHORITY,
        "implementation": _implementation(),
        "accounting": _reference(
            accounting["accounting_id"], accounting["schema"], accounting_raw),
        "input_workload": _reference(
            workload["workload_id"], workload["schema"], workload_raw),
        "candidate_batch": _reference(
            batch["batch_id"], batch["schema"], batch_raw),
        "candidates": candidates,
        "input_work_item_count": 45,
        "excluded_verified_positive_count": 6,
        "candidate_count": 39,
        "all_candidates_untrusted": True,
        "category_solver_invoked": False,
        "category_verifier_invoked": False,
        "verified_yield_measured": False,
        "category_equivalence_computed": False,
        "package_atomically_published_as_one_directory": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {
        "schema": SCHEMA,
        "package_id": _package_id(body),
        "body": body,
    }
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8RemainingStructuredAnsatzBatchRejected(
            "rank-eight ansatz package fails its strict schema") from exc
    return document


def _topology(root, rows):
    expected_files = {_PACKAGE_FILE, _BATCH_FILE}
    expected_files.update(
        "%s/workload-%08d.json" % (directory, row["workload_ordinal"])
        for directory in (_PAYLOADS, _ENVELOPES) for row in rows)
    expected_directories = {_PAYLOADS, _ENVELOPES}
    observed_files = set()
    observed_directories = set()
    for path in root.rglob("*"):
        if path.is_symlink():
            _reject("rank-eight ansatz package contains a symlink")
        relative = str(path.relative_to(root))
        info = path.lstat()
        if stat.S_ISREG(info.st_mode):
            if info.st_nlink != 1:
                _reject("rank-eight ansatz package contains a hard link")
            observed_files.add(relative)
        elif stat.S_ISDIR(info.st_mode):
            observed_directories.add(relative)
        else:
            _reject("rank-eight ansatz package contains a special file")
    if (observed_files != expected_files or
            observed_directories != expected_directories):
        _reject("rank-eight ansatz package topology changed")


def _reopen(root, accounting, pointed, group):
    if root.is_symlink() or not root.is_dir():
        _reject("rank-eight ansatz package root is not one real directory")
    workload, workload_raw, rows = _rows(accounting, pointed, group)
    _topology(root, rows)
    envelope_files = []
    for row in rows:
        ordinal = row["workload_ordinal"]
        payload_relative = "%s/workload-%08d.json" % (_PAYLOADS, ordinal)
        envelope_relative = "%s/workload-%08d.json" % (_ENVELOPES, ordinal)
        payload, payload_raw = _load_exact(root / payload_relative)
        if payload != _ansatz(row):
            _reject("rank-eight ansatz payload changed")
        exactified = EXACTIFIER._compile_spec(payload)
        source_spec = row["solver_spec"]
        if (
                exactified["labels"] != source_spec["labels"] or
                exactified["unit"] != source_spec["unit"] or
                exactified["N"] != source_spec["N"] or
                exactified["F"] != source_spec["F"] or
                exactified["R"] != source_spec["R"] or
                exactified["multiplicity_free"] is not True or
                exactified["unrecognised"] != []):
            _reject("rank-eight ansatz did not preserve the exact N tensor")
        envelope, envelope_raw = _load_exact(root / envelope_relative)
        expected = CANDIDATE.build_envelope(
            str(root), payload_relative, "structured_ansatz",
            "application/json", EXACTIFIER.ANSATZ_SCHEMA,
            "category_coordinate", "deterministic_enumerator", RULESET,
            "scalar@v1", "braided_fusion_category", ["object_existence"])
        if envelope != expected:
            _reject("rank-eight ansatz envelope changed")
        if (_sha256(payload_raw) != envelope["body"]["payload"]["sha256"] or
                len(payload_raw) != envelope["body"]["payload"]["byte_length"] or
                CI.canonical_bytes(envelope) != envelope_raw):
            _reject("rank-eight ansatz payload/envelope join changed")
        envelope_files.append(envelope_relative)
    batch_document, batch_raw = _load_exact(root / _BATCH_FILE)
    try:
        batch = BATCH.loads(batch_raw, root=str(root))
    except (BATCH.StructuredAnsatzCandidateBatchRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8RemainingStructuredAnsatzBatchRejected(
            "rank-eight ansatz candidate batch did not reopen") from exc
    if (batch != batch_document or
            batch != BATCH.build(
                str(root), envelope_files,
                blocking_profile="braided_fusion_category")):
        _reject("rank-eight ansatz candidate batch changed")
    package, package_raw = _load_exact(root / _PACKAGE_FILE)
    expected_package = _manifest(
        accounting, workload, workload_raw, batch, batch_raw, rows)
    if package != expected_package or CI.canonical_bytes(package) != package_raw:
        _reject("rank-eight ansatz package manifest changed")
    return {
        "package_id": package["package_id"],
        "batch_id": batch["batch_id"],
        "candidate_count": 39,
        "workload_ordinals": [row["workload_ordinal"] for row in rows],
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run(accounting, pointed, group, output_directory):
    workload, workload_raw, rows = _rows(accounting, pointed, group)
    output = Path(output_directory).absolute()
    target = Path(os.path.realpath(output.parent)) / output.name
    repository = Path(os.path.realpath(_ROOT))
    try:
        if (output.is_symlink() or output.exists() or
                not output.parent.is_dir() or output.parent.is_symlink() or
                os.path.commonpath((str(repository), str(target))) ==
                    str(repository)):
            _reject("rank-eight ansatz package output is not fresh and external")
    except ValueError as exc:
        raise Rank8RemainingStructuredAnsatzBatchRejected(
            "rank-eight ansatz package output boundary is invalid") from exc
    staging = Path(tempfile.mkdtemp(
        prefix=".autotqft-rank8-ansatz-package-", dir=str(output.parent)))
    try:
        (staging / _PAYLOADS).mkdir()
        (staging / _ENVELOPES).mkdir()
        envelope_files = []
        for row in rows:
            ordinal = row["workload_ordinal"]
            payload_relative = "%s/workload-%08d.json" % (
                _PAYLOADS, ordinal)
            envelope_relative = "%s/workload-%08d.json" % (
                _ENVELOPES, ordinal)
            _write_new(staging / payload_relative, CI.canonical_bytes(_ansatz(row)))
            envelope = CANDIDATE.build_envelope(
                str(staging), payload_relative, "structured_ansatz",
                "application/json", EXACTIFIER.ANSATZ_SCHEMA,
                "category_coordinate", "deterministic_enumerator", RULESET,
                "scalar@v1", "braided_fusion_category", ["object_existence"])
            _write_new(staging / envelope_relative, CI.canonical_bytes(envelope))
            envelope_files.append(envelope_relative)
        batch = BATCH.build(
            str(staging), envelope_files,
            blocking_profile="braided_fusion_category")
        batch_raw = CI.canonical_bytes(batch)
        _write_new(staging / _BATCH_FILE, batch_raw)
        package = _manifest(
            accounting, workload, workload_raw, batch, batch_raw, rows)
        _write_new(staging / _PACKAGE_FILE, CI.canonical_bytes(package))
        _fsync_directory(staging / _PAYLOADS)
        _fsync_directory(staging / _ENVELOPES)
        _fsync_directory(staging)
        _reopen(staging, accounting, pointed, group)
        os.replace(staging, target)
        _fsync_directory(target.parent)
        return _reopen(target, accounting, pointed, group)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


def reopen(output_directory, accounting, pointed, group):
    return _reopen(Path(output_directory).absolute(), accounting, pointed, group)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.parse_args(argv)
    print("rank8 remaining structured-ansatz batch: UNRUN (Python API only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
