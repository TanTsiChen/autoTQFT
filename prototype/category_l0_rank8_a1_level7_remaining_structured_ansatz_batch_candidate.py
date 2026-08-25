#!/usr/bin/env python3
"""Materialize the 38 unresolved rank-eight rows after the A1 level-7 join.

All payload/envelope construction and filesystem primitives are reused from
the 6+39 predecessor.  This successor owns only the new accounting validator,
38-row denominator, manifest identity, and durable reopen join.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import tempfile

import jsonschema

import canonical_identity as CI
import category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate as ACCOUNT
import category_l0_rank8_remaining_structured_ansatz_batch_candidate as BASE


SCHEMA = (
    "category-l0-rank8-a1-level7-remaining-structured-ansatz-batch@v1-"
    "candidate")
ID_PREFIX = (
    "category-l0-rank8-a1-level7-remaining-structured-ansatz-batch-sha256-")
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-a1-level7-remaining-structured-ansatz-batch-"
    "implementation-sha256-")
_DOMAIN = b"autoTQFT\0rank8-a1-level7-remaining-ansatz-batch@v1\0"
_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_a1_level7_remaining_structured_ansatz_batch_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_a1_level7_remaining_structured_ansatz_batch_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_remaining_structured_ansatz_batch_v1_candidate.schema.json",
    "prototype/category_l0_rank8_a1_level7_verified_positive_workload_accounting_candidate.py",
    "prototype/schemas/category_l0_rank8_a1_level7_verified_positive_workload_accounting_v1_candidate.schema.json",
    "prototype/category_l0_rank8_remaining_structured_ansatz_batch_candidate.py",
    "prototype/schemas/category_l0_rank8_remaining_structured_ansatz_batch_v1_candidate.schema.json",
    "prototype/category_l0_rank8_verified_positive_workload_accounting_candidate.py",
    "prototype/category_l0_rank8_realization_workload_v1_candidate.json",
    "prototype/theory_structured_ansatz_candidate_batch.py",
    "prototype/canonical_identity.py",
)
_FALSE_AUTHORITIES = dict(BASE._FALSE_AUTHORITIES)


class Rank8A1Level7RemainingAnsatzBatchRejected(ValueError):
    """The 7+38 accounting, candidate input, or durable package changed."""


def _reject(message):
    raise Rank8A1Level7RemainingAnsatzBatchRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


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


def _validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank8A1Level7RemainingAnsatzBatchRejected(
            "rank-eight 38-row ansatz schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _rows(accounting, pointed, group, a1):
    try:
        ACCOUNT.validate(accounting, pointed, group, a1)
        workload, workload_raw = ACCOUNT.BASE._workload()
    except (ACCOUNT.Rank8A1Level7WorkloadAccountingRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8A1Level7RemainingAnsatzBatchRejected(
            "rank-eight 7+38 accounting is invalid") from exc
    by_ordinal = {
        row["workload_ordinal"]: row for row in workload["body"]["rows"]}
    remaining = accounting["body"]["remaining_rows"]
    expected = [
        ordinal for ordinal in range(1, 46)
        if ordinal not in {1, 2, 3, 11, 12, 17, 31}]
    if (
            len(by_ordinal) != 45 or len(remaining) != 38 or
            [row["workload_ordinal"] for row in remaining] != expected):
        _reject("rank-eight 38-row partition changed")
    selected = []
    for projection in remaining:
        row = by_ordinal.get(projection["workload_ordinal"])
        if row is None or {
                key: row[key] for key in (
                    "workload_ordinal", "ring_ordinal", "ring_sha256",
                    "solver_spec_sha256")} != projection:
            _reject("rank-eight unresolved workload row changed")
        if _sha256(CI.canonical_bytes(row["solver_spec"])) != row[
                "solver_spec_sha256"]:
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
            BASE._PAYLOADS, workload_row["workload_ordinal"])
        envelope_file = "%s/workload-%08d.json" % (
            BASE._ENVELOPES, workload_row["workload_ordinal"])
        if (
                batch_row["candidate_ordinal"] != ordinal or
                batch_row["payload_file"] != ansatz_file or
                batch_row["envelope_file"] != envelope_file):
            _reject("rank-eight 38-row ansatz order changed")
        candidates.append({
            "candidate_ordinal": ordinal,
            "workload_ordinal": workload_row["workload_ordinal"],
            "ring_ordinal": workload_row["ring_ordinal"],
            "ring_sha256": workload_row["ring_sha256"],
            "solver_spec_sha256": workload_row["solver_spec_sha256"],
            "exactified_spec_sha256": _sha256(CI.canonical_bytes(
                BASE.EXACTIFIER._compile_spec(BASE._ansatz(workload_row)))),
            "n_tensor_transport_exact": True,
            "ansatz_file": ansatz_file,
            "ansatz_sha256": batch_row["payload_sha256"],
            "envelope_file": envelope_file,
            "candidate_record_id": batch_row["candidate_record_id"],
        })
    accounting_raw = CI.canonical_bytes(accounting)
    body = {
        "authority": BASE.AUTHORITY,
        "implementation": _implementation(),
        "accounting": BASE._reference(
            accounting["accounting_id"], accounting["schema"], accounting_raw),
        "input_workload": BASE._reference(
            workload["workload_id"], workload["schema"], workload_raw),
        "candidate_batch": BASE._reference(
            batch["batch_id"], batch["schema"], batch_raw),
        "candidates": candidates,
        "input_work_item_count": 45,
        "excluded_verified_positive_count": 7,
        "candidate_count": 38,
        "all_candidates_untrusted": True,
        "category_solver_invoked": False,
        "category_verifier_invoked": False,
        "verified_yield_measured": False,
        "category_equivalence_computed": False,
        "package_atomically_published_as_one_directory": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    document = {"schema": SCHEMA, "package_id": _package_id(body), "body": body}
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8A1Level7RemainingAnsatzBatchRejected(
            "rank-eight 38-row ansatz package fails its strict schema") from exc
    return document


def _reopen(root, accounting, pointed, group, a1):
    if root.is_symlink() or not root.is_dir():
        _reject("rank-eight 38-row package root is not one real directory")
    workload, workload_raw, rows = _rows(accounting, pointed, group, a1)
    try:
        BASE._topology(root, rows)
    except BASE.Rank8RemainingStructuredAnsatzBatchRejected as exc:
        raise Rank8A1Level7RemainingAnsatzBatchRejected(str(exc)) from exc
    envelope_files = []
    for row in rows:
        ordinal = row["workload_ordinal"]
        payload_relative = "%s/workload-%08d.json" % (BASE._PAYLOADS, ordinal)
        envelope_relative = "%s/workload-%08d.json" % (BASE._ENVELOPES, ordinal)
        try:
            payload, payload_raw = BASE._load_exact(root / payload_relative)
            envelope, envelope_raw = BASE._load_exact(root / envelope_relative)
        except BASE.Rank8RemainingStructuredAnsatzBatchRejected as exc:
            raise Rank8A1Level7RemainingAnsatzBatchRejected(str(exc)) from exc
        if payload != BASE._ansatz(row):
            _reject("rank-eight 38-row ansatz payload changed")
        exactified = BASE.EXACTIFIER._compile_spec(payload)
        source_spec = row["solver_spec"]
        if (
                exactified["labels"] != source_spec["labels"] or
                exactified["unit"] != source_spec["unit"] or
                exactified["N"] != source_spec["N"] or
                exactified["F"] != source_spec["F"] or
                exactified["R"] != source_spec["R"] or
                exactified["multiplicity_free"] is not True or
                exactified["unrecognised"] != []):
            _reject("rank-eight 38-row ansatz did not preserve exact N")
        expected = BASE.CANDIDATE.build_envelope(
            str(root), payload_relative, "structured_ansatz",
            "application/json", BASE.EXACTIFIER.ANSATZ_SCHEMA,
            "category_coordinate", "deterministic_enumerator", BASE.RULESET,
            "scalar@v1", "braided_fusion_category", ["object_existence"])
        if (
                envelope != expected or
                _sha256(payload_raw) != envelope["body"]["payload"]["sha256"] or
                len(payload_raw) != envelope["body"]["payload"]["byte_length"] or
                CI.canonical_bytes(envelope) != envelope_raw):
            _reject("rank-eight 38-row payload/envelope join changed")
        envelope_files.append(envelope_relative)
    try:
        batch_document, batch_raw = BASE._load_exact(root / BASE._BATCH_FILE)
        batch = BASE.BATCH.loads(batch_raw, root=str(root))
    except (BASE.Rank8RemainingStructuredAnsatzBatchRejected,
            BASE.BATCH.StructuredAnsatzCandidateBatchRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8A1Level7RemainingAnsatzBatchRejected(
            "rank-eight 38-row candidate batch did not reopen") from exc
    if (
            batch != batch_document or
            batch != BASE.BATCH.build(
                str(root), envelope_files,
                blocking_profile="braided_fusion_category")):
        _reject("rank-eight 38-row candidate batch changed")
    try:
        package, package_raw = BASE._load_exact(root / BASE._PACKAGE_FILE)
    except BASE.Rank8RemainingStructuredAnsatzBatchRejected as exc:
        raise Rank8A1Level7RemainingAnsatzBatchRejected(str(exc)) from exc
    expected_package = _manifest(
        accounting, workload, workload_raw, batch, batch_raw, rows)
    if package != expected_package or CI.canonical_bytes(package) != package_raw:
        _reject("rank-eight 38-row package manifest changed")
    return {
        "package_id": package["package_id"],
        "batch_id": batch["batch_id"],
        "candidate_count": 38,
        "workload_ordinals": [row["workload_ordinal"] for row in rows],
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run(accounting, pointed, group, a1, output_directory):
    workload, workload_raw, rows = _rows(accounting, pointed, group, a1)
    output = Path(output_directory).absolute()
    target = Path(os.path.realpath(output.parent)) / output.name
    repository = Path(os.path.realpath(_ROOT))
    try:
        if (
                output.is_symlink() or output.exists() or
                not output.parent.is_dir() or output.parent.is_symlink() or
                os.path.commonpath((str(repository), str(target))) ==
                    str(repository)):
            _reject("rank-eight 38-row output is not fresh and external")
    except ValueError as exc:
        raise Rank8A1Level7RemainingAnsatzBatchRejected(
            "rank-eight 38-row output boundary is invalid") from exc
    staging = Path(tempfile.mkdtemp(
        prefix=".autotqft-rank8-a1-ansatz-package-", dir=str(output.parent)))
    try:
        (staging / BASE._PAYLOADS).mkdir()
        (staging / BASE._ENVELOPES).mkdir()
        envelope_files = []
        for row in rows:
            ordinal = row["workload_ordinal"]
            payload_relative = "%s/workload-%08d.json" % (
                BASE._PAYLOADS, ordinal)
            envelope_relative = "%s/workload-%08d.json" % (
                BASE._ENVELOPES, ordinal)
            BASE._write_new(
                staging / payload_relative,
                CI.canonical_bytes(BASE._ansatz(row)))
            envelope = BASE.CANDIDATE.build_envelope(
                str(staging), payload_relative, "structured_ansatz",
                "application/json", BASE.EXACTIFIER.ANSATZ_SCHEMA,
                "category_coordinate", "deterministic_enumerator", BASE.RULESET,
                "scalar@v1", "braided_fusion_category", ["object_existence"])
            BASE._write_new(
                staging / envelope_relative, CI.canonical_bytes(envelope))
            envelope_files.append(envelope_relative)
        batch = BASE.BATCH.build(
            str(staging), envelope_files,
            blocking_profile="braided_fusion_category")
        batch_raw = CI.canonical_bytes(batch)
        BASE._write_new(staging / BASE._BATCH_FILE, batch_raw)
        package = _manifest(
            accounting, workload, workload_raw, batch, batch_raw, rows)
        BASE._write_new(
            staging / BASE._PACKAGE_FILE, CI.canonical_bytes(package))
        BASE._fsync_directory(staging / BASE._PAYLOADS)
        BASE._fsync_directory(staging / BASE._ENVELOPES)
        BASE._fsync_directory(staging)
        _reopen(staging, accounting, pointed, group, a1)
        os.replace(staging, target)
        BASE._fsync_directory(target.parent)
        return _reopen(target, accounting, pointed, group, a1)
    finally:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)


def reopen(output_directory, accounting, pointed, group, a1):
    return _reopen(
        Path(output_directory).absolute(), accounting, pointed, group, a1)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.parse_args(argv)
    print("rank8 A1 level7 remaining ansatz batch: UNRUN (Python API only)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
