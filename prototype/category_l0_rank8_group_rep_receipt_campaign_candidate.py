#!/usr/bin/env python3
"""Durable local-validity receipts for three rank-eight group categories.

This is a narrow orchestration layer over existing primitives.  The group
transport supplies untrusted scalar proposals; the ordinary scalar adapter
forms N -> F -> R batches; the existing C4/C5 executors verify them; and the
existing CR-1 runtime archive persists each receipt chain.  No verifier,
archive format, identity system, or resume mechanism is reimplemented here.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import sys

import jsonschema

import canonical_identity as CI
import category_l0_rank8_group_rep_proposals_candidate as GROUP
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_adapter as CR1
import solver_verifier_cr1_archive as CR1_ARCHIVE
import solver_verifier_cr1_runtime_adapter as CR1_RUNTIME
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER
import solver_verifier_rank8_group_rep_proposal_adapter_candidate as ROUTE


RESULT_SCHEMA = "category-l0-rank8-group-rep-receipt-campaign@v1-candidate"
COMPLETE_SCHEMA = (
    "category-l0-rank8-group-rep-receipt-campaign-complete@v1-candidate")
RESULT_PREFIX = "category-l0-rank8-group-rep-receipt-campaign-sha256-"
COMPLETE_PREFIX = (
    "category-l0-rank8-group-rep-receipt-campaign-complete-sha256-")
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-group-rep-receipt-campaign-implementation-sha256-")

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_group_rep_receipt_campaign_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_group_rep_receipt_campaign_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_receipt_campaign_v1_candidate.schema.json",
    "prototype/category_l0_rank8_group_rep_proposals_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_proposal_v1_candidate.schema.json",
    "prototype/solver_verifier_rank8_group_rep_proposal_adapter_candidate.py",
    "prototype/solver_verifier_proposal_adapters_v2_candidate.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_cr1_runtime_adapter.py",
    "prototype/solver_verifier_cr1_adapter.py",
    "prototype/solver_verifier_cr1_archive.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/solver_verifier_contract.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_SLUGS = {
    "Rep(D20)": "rep-d20",
    "Rep(D26)": "rep-d26",
    "Rep(Dic5)": "rep-dic5",
}
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_PHASES = frozenset({"C4_FUSION", "C5_BRAIDED", "CR1_ARCHIVE"})
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "categorification_exhaustion_authority": False,
    "equivalence_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}


class Rank8GroupRepReceiptCampaignRejected(ValueError):
    """The campaign topology, exact archive, or receipt join changed."""


class Rank8GroupRepReceiptCampaignUnavailable(RuntimeError):
    """The exact C4/C5 runtime did not return a complete positive chain."""


def _reject(message):
    raise Rank8GroupRepReceiptCampaignRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _emit_progress(phase, family, ordinal, state):
    """Best-effort stage reporting with no scientific control role."""
    try:
        if (
                phase not in _PROGRESS_PHASES or
                family not in _SLUGS or
                type(ordinal) is not int or not 1 <= ordinal <= 3 or
                state not in {"STARTED", "RETURNED"}):
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "category_l0_rank8_group_rep_receipt_campaign",
            "context": "LOCAL_VALIDITY",
            "phase": phase,
            "unit_kind": "category_family",
            "unit_id": family,
            "unit_ordinal": ordinal,
            "unit_count": 3,
            "state": state,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(
            _PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference():
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
        "complete_transitive_source_closure_claimed": False,
    }


@functools.lru_cache(maxsize=1)
def _validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
        return jsonschema.Draft202012Validator(schema)
    except (OSError, TypeError, UnicodeDecodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            "rank-eight group receipt campaign schema is unavailable") from exc


def _document(schema, prefix, id_field, body):
    exact = _copy_exact(body)
    document = {
        "schema": schema,
        id_field: prefix + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    }
    return _validate_document(document)


def _validate_document(document):
    try:
        _validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            "rank-eight group receipt document fails its strict schema") from exc
    if document["schema"] == RESULT_SCHEMA:
        field, prefix = "result_id", RESULT_PREFIX
    elif document["schema"] == COMPLETE_SCHEMA:
        field, prefix = "complete_id", COMPLETE_PREFIX
    else:
        _reject("rank-eight group receipt document schema changed")
    if document[field] != prefix + _sha256(CI.canonical_bytes(document["body"])):
        _reject("rank-eight group receipt document content address changed")
    if any(document["body"]["authorities"].values()):
        _reject("rank-eight group receipt document acquired authority")
    return document


def _result_document(members):
    body = {
        "implementation": _implementation_reference(),
        "members": _copy_exact(members),
        "member_count": 3,
        "fusion_receipt_count": 3,
        "braided_receipt_count": 3,
        "physically_reopened_cr1_archive_count": 3,
        "declared_rank8_work_item_count": 45,
        "locally_verified_group_member_count": 3,
        "remaining_without_category_identity_count": 42,
        "all_members_C4_C5_proved": True,
        "all_member_archives_physically_reopened": True,
        "category_identities_minted": False,
        "general_search_denominator_changed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _document(RESULT_SCHEMA, RESULT_PREFIX, "result_id", body)


def _complete_document(result, result_raw):
    reference = CONTRACT.artifact_reference(
        result["result_id"], RESULT_SCHEMA, result_raw)
    body = {
        "result": reference,
        "member_count": 3,
        "all_members_physically_reopened_before_complete": True,
        "complete_published_last": True,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _document(COMPLETE_SCHEMA, COMPLETE_PREFIX, "complete_id", body)


def _publish(path, document):
    raw = CI.canonical_bytes(document) + b"\n"
    temporary = path.with_name(path.name + ".tmp")
    if path.exists() or path.is_symlink() or temporary.exists():
        _reject("rank-eight group receipt publication path is not fresh")
    try:
        with temporary.open("xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise Rank8GroupRepReceiptCampaignUnavailable(
            "rank-eight group receipt document could not be published") from exc
    return raw


def _parse_line(path, label):
    if path.is_symlink() or not path.is_file():
        _reject(label + " is absent or not a regular file")
    raw = path.read_bytes()
    if not raw.endswith(b"\n") or raw.count(b"\n") != 1:
        _reject(label + " is not one canonical JSON line")
    canonical = raw[:-1]
    try:
        document = CI.loads_exact_json(canonical.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8GroupRepReceiptCampaignRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != canonical:
        _reject(label + " is not canonical exact JSON")
    return _validate_document(document), raw


def _one_reference(resolved, schema, label):
    references = [
        resolved.artifact_reference(artifact_id)
        for artifact_id in resolved.artifact_ids
        if resolved.artifact_reference(artifact_id)["artifact_schema"] == schema]
    if len(references) != 1:
        _reject(label + " reference denominator changed")
    return references[0]


def _receipt_references(resolved):
    rows = []
    for artifact_id in resolved.artifact_ids:
        reference = resolved.artifact_reference(artifact_id)
        if reference["artifact_schema"] != CONTRACT.RECEIPT_SCHEMA:
            continue
        raw = resolved.artifact_bytes(artifact_id)
        receipt = CONTRACT.loads_exact_document(raw)
        rows.append((receipt["body"]["proposition_profile"], reference, receipt))
    by_profile = {profile: (reference, receipt)
                  for profile, reference, receipt in rows}
    if len(rows) != 2 or len(by_profile) != 2:
        _reject("CR-1 archive receipt denominator changed")
    return by_profile


def _member_from_resolved(family, source_proposal_id, resolved, manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("CR-1 archive did not return a resolved closure")
    expected = GROUP.build_proposal(dict(GROUP.routed_inputs())[family])
    if expected["proposal_id"] != source_proposal_id:
        _reject(family + " source proposal identity changed")
    full = expected["body"]["proposal"]["spec"]
    fusion = _copy_exact(full)
    fusion["R"] = {}
    fusion_raw = CI.canonical_bytes(fusion)
    braided_raw = CI.canonical_bytes(full)
    fusion_reference = _one_reference(
        resolved, ADAPTER.FUSION_PRESENTATION_PROFILE,
        family + " fusion proposal")
    braided_reference = _one_reference(
        resolved, ADAPTER.BRAIDED_PRESENTATION_PROFILE,
        family + " braided proposal")
    if (
            resolved.artifact_bytes(fusion_reference["artifact_id"]) != fusion_raw or
            resolved.artifact_bytes(braided_reference["artifact_id"]) != braided_raw):
        _reject(family + " archived proposal bytes changed")
    receipts = _receipt_references(resolved)
    fusion_receipt, fusion_document = receipts[
        "fusion-category-validity@v1"]
    braided_receipt, braided_document = receipts[
        "braided-fusion-category-validity@v1"]
    if (
            fusion_document["body"]["subject"] != fusion_reference or
            braided_document["body"]["subject"] != braided_reference or
            fusion_document["body"]["outcome"] != "PROVED" or
            braided_document["body"]["outcome"] != "PROVED" or
            braided_document["body"]["parent_receipt_ids"] != [
                fusion_document["receipt_id"]]):
        _reject(family + " archived C4/C5 receipt chain changed")
    expected_meta = GROUP.CONSTRUCTIONS._EXPECTED[family]
    return {
        "category_family": family,
        "workload_ordinal": expected_meta["workload_ordinal"],
        "ring_ordinal": expected_meta["ring_ordinal"],
        "source_proposal_id": source_proposal_id,
        "archive_relative_path": "archives/" + _SLUGS[family],
        "manifest_id": manifest_id,
        "root_ids": list(resolved.root_ids),
        "fusion_proposal": fusion_reference,
        "fusion_receipt": fusion_receipt,
        "braided_proposal": braided_reference,
        "braided_receipt": braided_receipt,
        "fusion_outcome": "PROVED",
        "braided_outcome": "PROVED",
        "archive_physical_reopen_passed": True,
        "category_identity_minted": False,
    }


def _run_member(family, ordinal, n_raw, archive, archive_path, quarantine_path,
                environment):
    n_reference = CONTRACT.artifact_reference(
        "rank8-group-input-" + GROUP._sha256(n_raw),
        "complete-exact-n-presentation@v1", n_raw)
    source_proposal = GROUP.build_proposal(n_raw)
    fusion_batch = ROUTE.propose_scalar_fusion(
        n_reference, n_raw, environment=environment)
    fusion_id, _fusion_reference, _fusion_raw = ROUTE.proposal_reference(
        fusion_batch)
    try:
        _emit_progress("C4_FUSION", family, ordinal, "STARTED")
        fusion_execution = ADAPTER.verify_one_proposal(
            fusion_batch, fusion_id, environment=environment)
        if fusion_execution.receipt["body"]["outcome"] != "PROVED":
            raise Rank8GroupRepReceiptCampaignUnavailable(
                family + " C4 fusion verification did not prove")
        _emit_progress("C4_FUSION", family, ordinal, "RETURNED")
        braiding_batch = ROUTE.propose_scalar_braiding(
            fusion_execution, environment=environment)
        braided_id, _braided_reference, _braided_raw = ROUTE.proposal_reference(
            braiding_batch)
        _emit_progress("C5_BRAIDED", family, ordinal, "STARTED")
        braided_execution = ADAPTER.verify_one_proposal(
            braiding_batch, braided_id,
            parent_execution=fusion_execution, environment=environment)
        if braided_execution.receipt["body"]["outcome"] != "PROVED":
            raise Rank8GroupRepReceiptCampaignUnavailable(
                family + " C5 braided verification did not prove")
        _emit_progress("C5_BRAIDED", family, ordinal, "RETURNED")
        _emit_progress("CR1_ARCHIVE", family, ordinal, "STARTED")
        closure = CR1_RUNTIME.close_scalar_category_receipt_chain(
            fusion_batch, fusion_execution, braiding_batch, braided_execution)
        resolved = closure.fresh_resolve()
        archived = archive.archive(
            resolved, str(archive_path), str(quarantine_path))
        reopened = archive.load(str(archive_path), archived["manifest_id"])
        _emit_progress("CR1_ARCHIVE", family, ordinal, "RETURNED")
    except (TypeError, ValueError, RuntimeError) as exc:
        if isinstance(exc, Rank8GroupRepReceiptCampaignUnavailable):
            raise
        raise Rank8GroupRepReceiptCampaignUnavailable(
            family + " ordinary verifier/CR-1 chain did not close") from exc
    return _member_from_resolved(
        family, source_proposal["proposal_id"], reopened,
        archived["manifest_id"])


def run_real(output_directory, *, environment=None):
    output = Path(output_directory).absolute()
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("rank-eight group receipt output must be one fresh directory")
    try:
        output.mkdir()
        archives = output / "archives"
        quarantine = output / "quarantine"
        archives.mkdir()
        quarantine.mkdir()
        for directory in (output, archives, quarantine):
            descriptor = os.open(directory.parent, os.O_RDONLY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
    except OSError as exc:
        raise Rank8GroupRepReceiptCampaignUnavailable(
            "rank-eight group receipt output could not be created") from exc
    archive = CR1_ARCHIVE.open_cr1_archive_session()
    scientific_environment = dict(os.environ if environment is None else environment)
    members = []
    for ordinal, (family, n_raw) in enumerate(GROUP.routed_inputs(), 1):
        members.append(_run_member(
            family, ordinal, n_raw, archive,
            archives / _SLUGS[family], quarantine / _SLUGS[family],
            scientific_environment))
    result = _result_document(members)
    result_raw = _publish(output / "RESULT.json", result)
    complete = _complete_document(result, result_raw[:-1])
    _publish(output / "COMPLETE.json", complete)
    return reopen(output)


def reopen(output_directory):
    output = Path(output_directory).absolute()
    if output.is_symlink() or not output.is_dir():
        _reject("rank-eight group receipt output is not a physical directory")
    if {path.name for path in output.iterdir()} != {
            "archives", "quarantine", "RESULT.json", "COMPLETE.json"}:
        _reject("rank-eight group receipt output topology changed")
    result, result_line = _parse_line(output / "RESULT.json", "campaign result")
    complete, _complete_line = _parse_line(
        output / "COMPLETE.json", "campaign COMPLETE")
    if result["schema"] != RESULT_SCHEMA or complete["schema"] != COMPLETE_SCHEMA:
        _reject("rank-eight group receipt result/COMPLETE schema changed")
    result_raw = result_line[:-1]
    if complete != _complete_document(result, result_raw):
        _reject("rank-eight group receipt COMPLETE join changed")
    if result["body"]["implementation"] != _implementation_reference():
        _reject("rank-eight group receipt implementation source changed")
    archive_root = output / "archives"
    quarantine_root = output / "quarantine"
    if (
            archive_root.is_symlink() or not archive_root.is_dir() or
            quarantine_root.is_symlink() or not quarantine_root.is_dir() or
            {path.name for path in archive_root.iterdir()} != set(_SLUGS.values()) or
            {path.name for path in quarantine_root.iterdir()} != set(_SLUGS.values())):
        _reject("rank-eight group receipt member directory topology changed")
    archive = CR1_ARCHIVE.open_cr1_archive_session()
    expected_members = []
    by_family = {row["category_family"]: row for row in result["body"]["members"]}
    if set(by_family) != set(_SLUGS):
        _reject("rank-eight group receipt family set changed")
    for family in GROUP._EXPECTED_ORDER:
        row = by_family[family]
        member_path = archive_root / _SLUGS[family]
        if member_path.is_symlink() or not member_path.is_dir():
            _reject(family + " archive directory is not physical")
        resolved = archive.load(str(member_path), row["manifest_id"])
        expected_members.append(_member_from_resolved(
            family, row["source_proposal_id"], resolved,
            row["manifest_id"]))
    expected_result = _result_document(expected_members)
    if CI.canonical_bytes(result) != CI.canonical_bytes(expected_result):
        _reject("rank-eight group receipt result differs from durable archives")
    return {
        "result_id": result["result_id"],
        "complete_id": complete["complete_id"],
        "member_count": 3,
        "workload_ordinals": [11, 17, 12],
        "ring_ordinals": [1, 34, 56],
        "fusion_receipt_count": 3,
        "braided_receipt_count": 3,
        "all_members_C4_C5_proved": True,
        "public_durable_reopen_passed": True,
        "category_identity_authority": False,
        "general_search_denominator_changed": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--output-dir")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print("rank8 group receipt campaign: UNRUN (explicit --run-real required)")
        return 0
    if not arguments.output_dir:
        parser.error("--run-real requires --output-dir")
    result = run_real(arguments.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
