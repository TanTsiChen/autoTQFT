#!/usr/bin/env python3
"""Conservatively resume a finite batch at complete candidate outcomes.

The only reusable work unit is one atomically published candidate OUTCOME.
Normal-return UNRESOLVED is a completed observation, not nonexistence.  A hard
interruption may leave an opaque staging directory; restart moves it aside as
an orphan and recomputes that candidate from its beginning.  Terminal batch
roots and released databases are never resume inputs.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import theory_factorized_braided_candidate_outcome as OUTCOME
import theory_structured_ansatz_braided_batch_resume as BASE
import theory_structured_ansatz_candidate_batch as BATCH


SCHEMA = "structured-ansatz-braided-outcome-batch-resume@v2-candidate"
PLAN_PREFIX = "structured-ansatz-braided-outcome-batch-plan-sha256-"
RESULT_PREFIX = "structured-ansatz-braided-outcome-batch-result-sha256-"
COMPLETE_PREFIX = "structured-ansatz-braided-outcome-batch-complete-sha256-"
_DOMAIN = b"autoTQFT\0structured-ansatz-braided-outcome-batch@v2\0"
_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "theory_structured_ansatz_braided_outcome_batch_resume_v2_candidate.schema.json")
_BATCH_FILE = "BATCH.json"
_PLAN_FILE = "PLAN.json"
_RESULT_FILE = "RESULT.json"
_COMPLETE_FILE = "COMPLETE.json"
_INPUTS = "inputs"
_MEMBERS = "members"
_ORPHANS = "orphans"
_OUTCOME_STAGING_PREFIX = ".autotqft-factorized-candidate-outcome-"
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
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


class StructuredAnsatzBraidedOutcomeBatchRejected(ValueError):
    """The exact campaign, completed outcome, or terminal join changed."""


def _reject(message):
    raise StructuredAnsatzBraidedOutcomeBatchRejected(message)


def _emit_progress(phase, state, *, unit_kind, unit_id,
                   unit_ordinal, unit_count, message):
    """Best-effort batch visibility with no scientific or resume authority."""
    try:
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "structured_ansatz_braided_outcome_batch",
            "context": "FINITE_CANDIDATE_OUTCOME_CAMPAIGN",
            "phase": phase,
            "unit_kind": unit_kind,
            "unit_id": unit_id,
            "unit_ordinal": unit_ordinal,
            "unit_count": unit_count,
            "state": state,
            "message": message,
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


def _emit_member_progress(row, state, ordinal, total, *, reused=None):
    message = "candidate outcome STARTED; reuse not yet determined"
    if reused is not None:
        message = "candidate outcome durably reopened; reused=%s" % (
            "true" if reused else "false")
    _emit_progress(
        "CANDIDATE_OUTCOME", state,
        unit_kind="CANDIDATE_OUTCOME",
        unit_id="candidate-%08d" % row["candidate_ordinal"],
        unit_ordinal=ordinal,
        unit_count=total,
        message=message,
    )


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
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "candidate-outcome batch schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_document(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "candidate-outcome batch document fails its strict schema") from exc
    kind = document["document_kind"]
    field, prefix = {
        "PLAN": ("plan_id", PLAN_PREFIX),
        "RESULT": ("result_id", RESULT_PREFIX),
        "COMPLETE": ("complete_id", COMPLETE_PREFIX),
    }[kind]
    if (document[field] != _content_id(prefix, kind, document["body"]) or
            any(document["body"]["authorities"].get(name) is not value
                for name, value in _FALSE_AUTHORITIES.items())):
        _reject("candidate-outcome batch identity or authority changed")
    return document


def _read_regular(path):
    try:
        before = path.lstat()
        if (path.is_symlink() or not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject("candidate-outcome batch leaf is not one regular file")
        raw = path.read_bytes()
        after = path.lstat()
    except (OSError, TypeError, ValueError) as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "candidate-outcome batch leaf is unavailable") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject("candidate-outcome batch leaf changed while read")
    return raw


def _load_document(path):
    try:
        raw = _read_regular(path)
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, TypeError, UnicodeError, ValueError) as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "candidate-outcome batch document is unavailable") from exc
    if CI.canonical_bytes(document) != raw:
        _reject("candidate-outcome batch document is not canonical")
    return _validate_document(document), raw


def _write_document(path, document):
    _validate_document(document)
    raw = CI.canonical_bytes(document)
    try:
        BASE._write_new(path, raw)
    except (BASE.StructuredAnsatzBraidedBatchResumeRejected, OSError) as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "candidate-outcome batch document could not be published") from exc
    return raw


_IMPLEMENTATION_PATHS = (
    ("outcome_batch_runner", Path(__file__)),
    ("outcome_batch_schema", _SCHEMA_PATH),
    ("candidate_outcome", Path(OUTCOME.__file__)),
    ("candidate_outcome_schema", OUTCOME._SCHEMA_PATH),
    ("batch_resume_primitives", Path(BASE.__file__)),
    ("candidate_batch", Path(BATCH.__file__)),
    ("candidate_batch_schema", BATCH._SCHEMA_PATH),
    ("factorized_discovery", Path(OUTCOME.DISCOVERY.__file__)),
    ("two_path_c6", Path(OUTCOME.C6.__file__)),
    ("independent_c7", Path(OUTCOME.C7.__file__)),
    ("lane_neutral_archive", Path(OUTCOME.LANE.__file__)),
    ("single_candidate_input_owner", Path(OUTCOME.SINGLE.__file__)),
)


def _bindings():
    rows = []
    for logical_name, path in _IMPLEMENTATION_PATHS:
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise StructuredAnsatzBraidedOutcomeBatchRejected(
                "candidate-outcome implementation source is unavailable") from exc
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
    try:
        BASE._current_bindings()
    except BASE.StructuredAnsatzBraidedBatchResumeRejected as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "candidate-outcome batch primitive changed") from exc
    rows = _bindings()
    observed = tuple(
        (row["logical_name"], row["byte_count"], row["sha256"])
        for row in rows)
    if observed != _FROZEN_BINDINGS:
        _reject("candidate-outcome implementation changed after import")
    return rows


def _plan_document(batch, batch_raw):
    body = {
        "authority": (
            "finite_candidate_outcome_plan_local_complete_member_resume_"
            "no_scientific_authority"),
        "batch_id": batch["batch_id"],
        "batch_byte_count": len(batch_raw),
        "batch_sha256": _sha256(batch_raw),
        "candidate_count": batch["body"]["candidate_count"],
        "implementation_bindings": _current_bindings(),
        "immutable_input_snapshot": True,
        "candidate_outcome_is_resume_unit": True,
        "incomplete_candidate_restarts_from_beginning": True,
        "orphan_bytes_preserved_but_never_reused": True,
        "cross_version_reuse_allowed": False,
        "terminal_result_is_resume_root": False,
        "released_database_is_resume_root": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "document_kind": "PLAN",
        "plan_id": _content_id(PLAN_PREFIX, "PLAN", body),
        "body": body,
    })


def _outcome_row(member_batch_id, row, reopened):
    if (reopened.get("public_durable_reopen_passed") is not True or
            reopened.get("candidate_batch_id") != member_batch_id or
            reopened.get("candidate_record_id") != row["candidate_record_id"] or
            reopened.get("disposition") not in {
                "VERIFIED_POSITIVE_ARCHIVED", "UNRESOLVED_NORMAL_RETURN"}):
        _reject("candidate-outcome batch reopened the wrong member")
    if any(reopened.get(name) is not value
           for name, value in _FALSE_AUTHORITIES.items()):
        _reject("candidate-outcome member crossed an authority boundary")
    member = reopened.get("verified_category_member")
    positive = reopened["disposition"] == "VERIFIED_POSITIVE_ARCHIVED"
    if positive != (member is not None):
        _reject("candidate-outcome member disposition changed")
    return {
        "candidate_ordinal": row["candidate_ordinal"],
        "candidate_record_id": row["candidate_record_id"],
        "outcome_id": reopened["outcome_id"],
        "disposition": reopened["disposition"],
        "verified_category_member": member,
    }


def _result_document(plan, batch, outcomes):
    count = batch["body"]["candidate_count"]
    if (len(outcomes) != count or
            [row["candidate_ordinal"] for row in outcomes] !=
                list(range(1, count + 1)) or
            [row["candidate_record_id"] for row in outcomes] != [
                row["candidate_record_id"]
                for row in batch["body"]["candidates"]]):
        _reject("candidate-outcome result coverage changed")
    positive = sum(
        row["disposition"] == "VERIFIED_POSITIVE_ARCHIVED"
        for row in outcomes)
    unresolved = sum(
        row["disposition"] == "UNRESOLVED_NORMAL_RETURN"
        for row in outcomes)
    if positive + unresolved != count:
        _reject("candidate-outcome result disposition partition changed")
    body = {
        "authority": (
            "complete_ordered_candidate_outcome_accounting_"
            "no_scientific_authority"),
        "plan_id": plan["plan_id"],
        "batch_id": batch["batch_id"],
        "candidate_count": count,
        "completed_candidate_count": count,
        "verified_positive_candidate_count": positive,
        "unresolved_normal_return_candidate_count": unresolved,
        "ordered_outcomes": outcomes,
        "all_candidate_outcomes_deep_reopened": True,
        "observed_verified_positive_yield_numerator": positive,
        "observed_verified_positive_yield_denominator": count,
        "yield_is_not_solution_family_exhaustion": True,
        "unresolved_is_not_nonexistence": True,
        "reuse_provenance_is_scientifically_inert": True,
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
        "authority": (
            "terminal_candidate_outcome_batch_observation_"
            "no_scientific_authority"),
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


def _member_directory(output, ordinal):
    return output / _MEMBERS / ("member-%08d" % ordinal)


def _sweep_orphans(output, operations):
    members = output / _MEMBERS
    orphans = output / _ORPHANS
    next_ordinal = len(tuple(orphans.iterdir())) + 1
    for candidate in sorted(members.iterdir(), key=lambda item: item.name):
        if not candidate.name.startswith(_OUTCOME_STAGING_PREFIX):
            continue
        info = candidate.lstat()
        if candidate.is_symlink() or not stat.S_ISDIR(info.st_mode):
            _reject("candidate-outcome orphan is not one real directory")
        destination = orphans / ("orphan-%08d" % next_ordinal)
        while destination.exists() or destination.is_symlink():
            next_ordinal += 1
            destination = orphans / ("orphan-%08d" % next_ordinal)
        operations["replace"](str(candidate), str(destination))
        BASE._fsync_directory(members)
        BASE._fsync_directory(orphans)
        next_ordinal += 1


def _topology(output, batch, *, terminal, result_only=False):
    expected = {
        _BATCH_FILE, _PLAN_FILE, _INPUTS, _MEMBERS, _ORPHANS,
        *({_RESULT_FILE} if result_only or terminal else set()),
        *({_COMPLETE_FILE} if terminal else set()),
    }
    observed = {entry.name for entry in output.iterdir()}
    if observed != expected:
        _reject("candidate-outcome batch root topology changed")
    for name in (_INPUTS, _MEMBERS, _ORPHANS):
        directory = output / name
        info = directory.lstat()
        if (directory.is_symlink() or not stat.S_ISDIR(info.st_mode) or
                Path(os.path.realpath(directory)).parent !=
                    Path(os.path.realpath(output))):
            _reject("candidate-outcome batch directory escaped its root")
    BASE._input_topology(batch, output / _INPUTS)
    allowed = {
        "member-%08d" % row["candidate_ordinal"]
        for row in batch["body"]["candidates"]}
    members = tuple((output / _MEMBERS).iterdir())
    if terminal and {member.name for member in members} != allowed:
        _reject("terminal candidate-outcome member coverage changed")
    for member in members:
        info = member.lstat()
        if (member.name not in allowed or member.is_symlink() or
                not stat.S_ISDIR(info.st_mode)):
            _reject("candidate-outcome member topology changed")
    for orphan in (output / _ORPHANS).iterdir():
        info = orphan.lstat()
        if (not orphan.name.startswith("orphan-") or orphan.is_symlink() or
                not stat.S_ISDIR(info.st_mode)):
            _reject("candidate-outcome orphan topology changed")


def _initialize(batch, source_root, output, operations):
    batch_raw = CI.canonical_bytes(batch)
    plan = _plan_document(batch, batch_raw)
    staging = Path(operations["mkdtemp"](
        prefix=".autotqft-outcome-batch-init-", dir=str(output.parent)))
    try:
        BASE._copy_inputs(batch, source_root, staging / _INPUTS)
        if BASE._load_batch(batch_raw, str(staging / _INPUTS)) != batch:
            _reject("candidate-outcome copied input snapshot changed")
        BASE._write_new(staging / _BATCH_FILE, batch_raw)
        _write_document(staging / _PLAN_FILE, plan)
        (staging / _MEMBERS).mkdir()
        (staging / _ORPHANS).mkdir()
        BASE._fsync_directory(staging / _MEMBERS)
        BASE._fsync_directory(staging / _ORPHANS)
        BASE._fsync_directory(staging)
        operations["replace"](str(staging), str(output))
        BASE._fsync_directory(output.parent)
    finally:
        if staging.exists():
            operations["rmtree"](str(staging), ignore_errors=True)
    return plan


def _open_plan(batch, output):
    if output.is_symlink() or not output.is_dir():
        _reject("candidate-outcome batch root is unavailable")
    stored_raw = _read_regular(output / _BATCH_FILE)
    if stored_raw != CI.canonical_bytes(batch):
        _reject("candidate-outcome batch differs from its frozen input")
    if BASE._load_batch(stored_raw, str(output / _INPUTS)) != batch:
        _reject("candidate-outcome frozen input changed")
    plan, _raw = _load_document(output / _PLAN_FILE)
    if plan != _plan_document(batch, stored_raw):
        _reject("candidate-outcome plan changed")
    return plan


def _open_member(snapshot, row, member, outcome_reopen):
    member_batch = BATCH.build(
        str(snapshot), [row["envelope_file"]],
        blocking_profile="braided_fusion_category")
    reopened = outcome_reopen(
        str(snapshot), row["envelope_file"], member)
    return _outcome_row(member_batch["batch_id"], row, reopened)


def _run_member(snapshot, row, output, operations):
    member = _member_directory(output, row["candidate_ordinal"])
    if member.exists() or member.is_symlink():
        return _open_member(
            snapshot, row, member, operations["outcome_reopen"]), True
    returned = operations["outcome_run"](
        str(snapshot), row["envelope_file"], member)
    reopened = operations["outcome_reopen"](
        str(snapshot), row["envelope_file"], member)
    member_batch = BATCH.build(
        str(snapshot), [row["envelope_file"]],
        blocking_profile="braided_fusion_category")
    expected = _outcome_row(member_batch["batch_id"], row, reopened)
    if _outcome_row(member_batch["batch_id"], row, returned) != expected:
        _reject("candidate-outcome run and durable reopen differ")
    return expected, False


def _reopen_core(output, operations):
    if output.is_symlink() or not output.is_dir():
        _reject("terminal candidate-outcome batch root is unavailable")
    batch_raw = _read_regular(output / _BATCH_FILE)
    batch = BASE._load_batch(batch_raw, str(output / _INPUTS))
    plan, _plan_raw = _load_document(output / _PLAN_FILE)
    if plan != _plan_document(batch, batch_raw):
        _reject("terminal candidate-outcome plan changed")
    _topology(output, batch, terminal=True)
    outcomes = [
        _open_member(
            output / _INPUTS, row,
            _member_directory(output, row["candidate_ordinal"]),
            operations["outcome_reopen"])
        for row in batch["body"]["candidates"]]
    result, result_raw = _load_document(output / _RESULT_FILE)
    if result != _result_document(plan, batch, outcomes):
        _reject("terminal candidate-outcome result changed")
    complete, _complete_raw = _load_document(output / _COMPLETE_FILE)
    if complete != _complete_document(plan, batch, result, result_raw):
        _reject("terminal candidate-outcome COMPLETE join changed")
    return {
        "plan_id": plan["plan_id"],
        "batch_id": batch["batch_id"],
        "result_id": result["result_id"],
        "complete_id": complete["complete_id"],
        "candidate_count": result["body"]["candidate_count"],
        "verified_positive_candidate_count":
            result["body"]["verified_positive_candidate_count"],
        "unresolved_normal_return_candidate_count":
            result["body"]["unresolved_normal_return_candidate_count"],
        "all_candidate_outcomes_deep_reopened": True,
        "terminal_root_not_resume_eligible": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _execute(batch, source_root, output_directory, operations,
             *, review_after_fresh_candidates=None, _test_token=None):
    if _test_token is not _TEST_TOKEN and operations is not _PRODUCTION_OPERATIONS:
        _reject("candidate-outcome batch operations are not production")
    if (
            review_after_fresh_candidates is not None and
            (type(review_after_fresh_candidates) is not int or
             review_after_fresh_candidates <= 0)):
        _reject("candidate-outcome review boundary is invalid")
    BASE._validate_batch(batch, source_root)
    output = Path(output_directory).absolute()
    source = Path(source_root).absolute()
    if source.is_symlink() or not source.is_dir():
        _reject("candidate-outcome source root is unavailable")
    if output.is_symlink() or output.parent.is_symlink() or not output.parent.is_dir():
        _reject("candidate-outcome output parent is invalid")
    output = BASE._require_output_boundary(output, source_root)
    if output.exists() and (output / _COMPLETE_FILE).exists():
        _reject("terminal candidate-outcome batch is not resume eligible")
    plan = (
        _open_plan(batch, output) if output.exists() else
        _initialize(batch, source_root, output, operations))
    _sweep_orphans(output, operations)
    has_result = (output / _RESULT_FILE).exists()
    if (output / _COMPLETE_FILE).exists():
        _reject("candidate-outcome COMPLETE appeared before finalization")
    _topology(output, batch, terminal=False, result_only=has_result)
    snapshot = output / _INPUTS
    if has_result:
        outcomes = []
        total = len(batch["body"]["candidates"])
        for ordinal, row in enumerate(batch["body"]["candidates"], 1):
            _emit_member_progress(row, "STARTED", ordinal, total)
            outcomes.append(_open_member(
                snapshot, row,
                _member_directory(output, row["candidate_ordinal"]),
                operations["outcome_reopen"]))
            _emit_member_progress(
                row, "RETURNED", ordinal, total, reused=True)
        result, result_raw = _load_document(output / _RESULT_FILE)
        if result != _result_document(plan, batch, outcomes):
            _reject("result-only candidate-outcome batch changed")
        _emit_progress(
            "CAMPAIGN_FINALIZATION", "STARTED",
            unit_kind="CAMPAIGN_FINALIZATION",
            unit_id="result-to-complete",
            unit_ordinal=1,
            unit_count=1,
            message="publishing COMPLETE after durable result reopen",
        )
        complete = _complete_document(plan, batch, result, result_raw)
        _write_document(output / _COMPLETE_FILE, complete)
        reopened = _reopen_core(output, operations)
        _emit_progress(
            "CAMPAIGN_FINALIZATION", "RETURNED",
            unit_kind="CAMPAIGN_FINALIZATION",
            unit_id="result-to-complete",
            unit_ordinal=1,
            unit_count=1,
            message="terminal campaign durably reopened",
        )
        return {**reopened, "candidate_outcome_reused_count": len(outcomes),
                "candidate_outcome_fresh_count": 0}
    outcomes = []
    reused = 0
    fresh = 0
    total = len(batch["body"]["candidates"])
    for ordinal, row in enumerate(batch["body"]["candidates"], 1):
        _emit_member_progress(row, "STARTED", ordinal, total)
        outcome, was_reused = _run_member(
            snapshot, row, output, operations)
        outcomes.append(outcome)
        reused += int(was_reused)
        fresh += int(not was_reused)
        _emit_member_progress(
            row, "RETURNED", ordinal, total, reused=was_reused)
        if (
                review_after_fresh_candidates is not None and
                fresh >= review_after_fresh_candidates and
                ordinal < total):
            _emit_progress(
                "CAMPAIGN_REVIEW_BOUNDARY", "RETURNED",
                unit_kind="CAMPAIGN_REVIEW_BOUNDARY",
                unit_id="after-candidate-%08d" % ordinal,
                unit_ordinal=ordinal,
                unit_count=total,
                message=(
                    "operational review boundary reached after one or more "
                    "fresh complete candidate OUTCOMEs"),
            )
            return {
                "plan_id": plan["plan_id"],
                "batch_id": batch["batch_id"],
                "candidate_count": total,
                "completed_candidate_count": len(outcomes),
                "next_candidate_ordinal": ordinal + 1,
                "candidate_outcome_reused_count": reused,
                "candidate_outcome_fresh_count": fresh,
                "review_boundary_reached": True,
                "campaign_terminal": False,
                "result_published": False,
                "complete_published": False,
                **dict(_FALSE_AUTHORITIES),
            }
    if BASE._validate_batch(batch, source_root) != batch:
        _reject("candidate-outcome source batch changed during execution")
    _current_bindings()
    _emit_progress(
        "CAMPAIGN_FINALIZATION", "STARTED",
        unit_kind="CAMPAIGN_FINALIZATION",
        unit_id="result-and-complete",
        unit_ordinal=1,
        unit_count=1,
        message="publishing result and COMPLETE after all outcomes reopened",
    )
    result = _result_document(plan, batch, outcomes)
    result_raw = _write_document(output / _RESULT_FILE, result)
    complete = _complete_document(plan, batch, result, result_raw)
    _write_document(output / _COMPLETE_FILE, complete)
    reopened = _reopen_core(output, operations)
    _emit_progress(
        "CAMPAIGN_FINALIZATION", "RETURNED",
        unit_kind="CAMPAIGN_FINALIZATION",
        unit_id="result-and-complete",
        unit_ordinal=1,
        unit_count=1,
        message="terminal campaign durably reopened",
    )
    return {
        **reopened,
        "candidate_outcome_reused_count": reused,
        "candidate_outcome_fresh_count": len(outcomes) - reused,
    }


_PRODUCTION_OPERATIONS = MappingProxyType({
    "outcome_run": OUTCOME.run_real,
    "outcome_reopen": OUTCOME.reopen,
    "mkdtemp": tempfile.mkdtemp,
    "replace": os.replace,
    "rmtree": shutil.rmtree,
})


def run(batch, *, source_root, output_directory,
        review_after_fresh_candidates=None):
    """Run or conservatively resume one exact finite outcome batch."""
    try:
        return _execute(
            batch, source_root, output_directory, _PRODUCTION_OPERATIONS,
            review_after_fresh_candidates=review_after_fresh_candidates)
    except StructuredAnsatzBraidedOutcomeBatchRejected:
        raise
    except (BASE.StructuredAnsatzBraidedBatchResumeRejected,
            OUTCOME.FactorizedBraidedCandidateOutcomeRejected,
            KeyError, OSError, TypeError, ValueError) as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "candidate-outcome batch execution failed closed") from exc


def reopen(output_directory):
    """Deep-reopen a terminal batch and every complete candidate OUTCOME."""
    try:
        return _reopen_core(
            Path(output_directory).absolute(), _PRODUCTION_OPERATIONS)
    except StructuredAnsatzBraidedOutcomeBatchRejected:
        raise
    except (BASE.StructuredAnsatzBraidedBatchResumeRejected,
            OUTCOME.FactorizedBraidedCandidateOutcomeRejected,
            KeyError, OSError, TypeError, ValueError) as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "terminal candidate-outcome batch failed closed") from exc


def _reopen_result_document_core(output_directory, operations):
    output = Path(output_directory).absolute()
    reopened = _reopen_core(output, operations)
    result, _result_raw = _load_document(output / _RESULT_FILE)
    if (
            result["result_id"] != reopened["result_id"] or
            result["body"]["batch_id"] != reopened["batch_id"] or
            result["body"]["candidate_count"] !=
                reopened["candidate_count"] or
            result["body"]["verified_positive_candidate_count"] !=
                reopened["verified_positive_candidate_count"] or
            result["body"]["unresolved_normal_return_candidate_count"] !=
                reopened["unresolved_normal_return_candidate_count"]):
        _reject("terminal candidate-outcome result observation changed")
    return CI.loads_exact_json(CI.canonical_bytes(result).decode("utf-8"))


def reopen_result_document(output_directory):
    """Deep-reopen a terminal batch, then return its exact result document.

    This is a read-only observation surface for downstream accounting.  It
    deliberately returns no capability and does not make RESULT.json a resume
    root: the terminal COMPLETE join and every member OUTCOME are reopened
    before the result bytes are exposed.
    """
    try:
        return _reopen_result_document_core(
            output_directory, _PRODUCTION_OPERATIONS)
    except StructuredAnsatzBraidedOutcomeBatchRejected:
        raise
    except (BASE.StructuredAnsatzBraidedBatchResumeRejected,
            OUTCOME.FactorizedBraidedCandidateOutcomeRejected,
            KeyError, OSError, TypeError, ValueError) as exc:
        raise StructuredAnsatzBraidedOutcomeBatchRejected(
            "terminal candidate-outcome result failed closed") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--batch-manifest")
    parser.add_argument("--source-root")
    parser.add_argument("--output-directory")
    parser.add_argument("--review-after-fresh-candidates", type=int)
    arguments = parser.parse_args(argv)
    if not arguments.run:
        print(
            "structured-ansatz braided outcome batch: UNRUN "
            "(explicit --run required)")
        return 0
    if not all((arguments.batch_manifest, arguments.source_root,
                arguments.output_directory)):
        parser.error("--run requires batch manifest, source root, and output")
    raw = Path(arguments.batch_manifest).read_bytes()
    batch = BATCH.loads(raw, root=arguments.source_root)
    print(CI.canonical_json(run(
        batch, source_root=arguments.source_root,
        output_directory=arguments.output_directory,
        review_after_fresh_candidates=
            arguments.review_after_fresh_candidates)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
