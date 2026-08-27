#!/usr/bin/env python3
"""Run the fixed 32-point V4 stratum to retained SP2 equivalence classes.

Every member delegates parameter materialization, ordinary verification,
fresh replay, logical replay, SP2 identity, atomic publication, and public
reopen to the existing finite-symmetry bridge.  This owner adds only the
fixed 32-point denominator, conservative completed-member continuation, and
the terminal partition by the existing complete scalar SP2 key.

Continuation is deliberately local.  A complete bridge root may satisfy one
member of the same incomplete campaign only when the clean Git commit, tree,
stratum, ruleset, parameter bytes, and candidate bytes are unchanged.  An
incomplete bridge staging directory is orphaned and recomputed.  A terminal
campaign, released database, partial coordinates, or changed implementation
is never a continuation input.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
import time
from types import MappingProxyType

import jsonschema

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import kb_identity_v2 as K2
import solver_verifier_contract as CONTRACT
import symmetry_pointed_quadratic_form_v4 as QUADRATIC
import theory_candidate as CANDIDATE
import theory_finite_symmetry_complete_scalar_braided_outcome as BRIDGE


SCHEMA = "pointed-quadratic-v4-terminal-campaign@v1-candidate"
PLAN_PREFIX = "pointed-quadratic-v4-terminal-plan-sha256-"
RESULT_PREFIX = "pointed-quadratic-v4-terminal-result-sha256-"
PARTITION_PREFIX = "pointed-quadratic-v4-terminal-partition-sha256-"
COMPLETE_PREFIX = "pointed-quadratic-v4-terminal-complete-sha256-"
_DOMAIN = b"autoTQFT\0pointed-quadratic-v4-terminal-campaign@v1\0"
_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "symmetry_pointed_quadratic_form_v4_terminal_campaign_v1_candidate."
    "schema.json")
_PLAN_FILE = "PLAN.json"
_RESULT_FILE = "RESULT.json"
_PARTITION_FILE = "PARTITION.json"
_COMPLETE_FILE = "COMPLETE.json"
_INPUTS = "inputs"
_MEMBERS = "members"
_ORPHANS = "orphans"
_PARAMETER_FILE = "PARAMETER.json"
_CANDIDATE_FILE = "CANDIDATE.json"
_MEMBER_PREFIX = "point-"
_BRIDGE_STAGING_PREFIX = ".autotqft-finite-symmetry-outcome-"
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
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
    "global_equivalence_quotient_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})


class PointedQuadraticV4TerminalCampaignRejected(ValueError):
    """The denominator, completed member, partition, or topology changed."""


def _reject(message: str) -> None:
    raise PointedQuadraticV4TerminalCampaignRejected(message)


def _copy_exact(value: object):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            "terminal campaign value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix: str, kind: str, body: object) -> str:
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document, id_field, schema, raw=None):
    frozen = CI.canonical_bytes(document) if raw is None else raw
    return CONTRACT.artifact_reference(
        document[id_field], schema, frozen)


def _emit_progress(phase, state, ordinal, message, *,
                   unit_kind="V4_QUADRATIC_PARAMETER", unit_id=None,
                   unit_count=32):
    try:
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "pointed_quadratic_v4_terminal_campaign",
            "context": "FIXED_32_POINT_RETAINED_OUTCOME_AND_SP2_PARTITION",
            "phase": phase,
            "unit_kind": unit_kind,
            "unit_id": (
                "point-%04d" % ordinal if unit_id is None else unit_id),
            "unit_ordinal": ordinal,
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


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            "terminal campaign schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_document(document):
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            "terminal campaign document fails its strict schema") from exc
    kind = exact["document_kind"]
    field, prefix = {
        "PLAN": ("plan_id", PLAN_PREFIX),
        "RESULT": ("result_id", RESULT_PREFIX),
        "PARTITION": ("partition_id", PARTITION_PREFIX),
        "COMPLETE": ("complete_id", COMPLETE_PREFIX),
    }[kind]
    if (
            exact[field] != _content_id(prefix, kind, exact["body"]) or
            exact["body"]["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("terminal campaign identity or authority boundary changed")
    return exact


def _read_regular(path: Path, label: str) -> bytes:
    try:
        before = path.lstat()
        if (path.is_symlink() or not stat.S_ISREG(before.st_mode) or
                before.st_nlink != 1):
            _reject(label + " is not one regular file")
        raw = path.read_bytes()
        after = path.lstat()
    except PointedQuadraticV4TerminalCampaignRejected:
        raise
    except OSError as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            label + " is unavailable") from exc
    if ((before.st_dev, before.st_ino, before.st_size) !=
            (after.st_dev, after.st_ino, after.st_size) or
            len(raw) != after.st_size):
        _reject(label + " changed while read")
    return raw


def _read_exact(path: Path, label: str):
    raw = _read_regular(path, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _write_document(path: Path, document) -> bytes:
    exact = _validate_document(document)
    return BRIDGE._write_raw_new(
        path, CI.canonical_bytes(exact), "terminal campaign document")


def _candidate_document(input_root: Path, parameter_raw: bytes):
    if _read_regular(
            input_root / _PARAMETER_FILE,
            "terminal campaign parameter") != parameter_raw:
        _reject("terminal campaign parameter changed before candidate build")
    return CANDIDATE.build_envelope(
        os.fspath(input_root), _PARAMETER_FILE, "structured_ansatz",
        "application/json", QUADRATIC.PARAMETER_SCHEMA,
        "symmetry_coordinate", "deterministic_enumerator",
        "v4-quadratic-form-lexicographic@v1", "scalar@v1",
        "braided_fusion_category", ["object_existence"])


def _input_row(input_root: Path, ordinal: int, parameter):
    parameter = QUADRATIC.validate_parameter(parameter)
    parameter_raw = CI.canonical_bytes(parameter)
    candidate, candidate_raw = _read_exact(
        input_root / _CANDIDATE_FILE,
        "terminal campaign source candidate")
    expected_candidate = _candidate_document(input_root, parameter_raw)
    if candidate != expected_candidate:
        _reject("terminal campaign source candidate changed")
    try:
        CANDIDATE.validate_envelope(candidate, root=os.fspath(input_root))
    except (OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            "terminal campaign source candidate is invalid") from exc
    return {
        "member_ordinal": ordinal,
        "parameter_code": parameter["body"]["parameter_code"],
        "input_directory": "%s/point-%04d" % (_INPUTS, ordinal),
        "parameter": _reference(
            parameter, "parameter_id", QUADRATIC.PARAMETER_SCHEMA,
            parameter_raw),
        "source_candidate": _reference(
            candidate, "candidate_record_id", CANDIDATE.SCHEMA,
            candidate_raw),
    }


def _create_inputs(root: Path):
    inputs = root / _INPUTS
    inputs.mkdir()
    rows = []
    for ordinal, parameter in enumerate(QUADRATIC.all_parameters(), 1):
        member = inputs / ("point-%04d" % ordinal)
        member.mkdir()
        parameter_raw = BRIDGE._write_raw_new(
            member / _PARAMETER_FILE, CI.canonical_bytes(parameter),
            "terminal campaign parameter")
        candidate = _candidate_document(member, parameter_raw)
        BRIDGE._write_raw_new(
            member / _CANDIDATE_FILE, CI.canonical_bytes(candidate),
            "terminal campaign source candidate")
        rows.append(_input_row(member, ordinal, parameter))
        BRIDGE._fsync_directory(member)
    BRIDGE._fsync_directory(inputs)
    return rows


def _open_inputs(root: Path):
    inputs = root / _INPUTS
    if inputs.is_symlink() or not inputs.is_dir():
        _reject("terminal campaign input snapshot is unavailable")
    expected_names = {"point-%04d" % ordinal for ordinal in range(1, 33)}
    if {path.name for path in inputs.iterdir()} != expected_names:
        _reject("terminal campaign input denominator changed")
    rows = []
    parameters = QUADRATIC.all_parameters()
    for ordinal, expected_parameter in enumerate(parameters, 1):
        member = inputs / ("point-%04d" % ordinal)
        if member.is_symlink() or not member.is_dir():
            _reject("terminal campaign input member changed type")
        if {path.name for path in member.iterdir()} != {
                _PARAMETER_FILE, _CANDIDATE_FILE}:
            _reject("terminal campaign input member topology changed")
        parameter, parameter_raw = _read_exact(
            member / _PARAMETER_FILE, "terminal campaign parameter")
        if (parameter != expected_parameter or
                parameter_raw != CI.canonical_bytes(expected_parameter)):
            _reject("terminal campaign parameter order or bytes changed")
        rows.append(_input_row(member, ordinal, parameter))
    return rows


def _plan_document(snapshot, rows):
    stratum_reference, _stratum_raw = QUADRATIC.stratum_reference()
    ruleset_reference, _ruleset_raw = QUADRATIC.ruleset_reference()
    body = {
        "authority": (
            "fixed_32_point_terminal_campaign_plan_complete_bridge_"
            "member_reuse_only_no_verdict"),
        "code_snapshot": _copy_exact(snapshot),
        "stratum": stratum_reference,
        "ruleset": ruleset_reference,
        "member_count": 32,
        "members": _copy_exact(rows),
        "member_order": "constructor-stratum-ordinal",
        "complete_bridge_is_campaign_member_unit": True,
        "incomplete_bridge_staging_reusable": False,
        "same_exact_commit_required_for_member_reuse": True,
        "changed_code_or_contract_invalidates_all_reuse": True,
        "terminal_campaign_is_resume_input": False,
        "released_database_is_resume_input": False,
        "partial_scientific_data_is_resume_input": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "document_kind": "PLAN",
        "plan_id": _content_id(PLAN_PREFIX, "PLAN", body),
        "body": body,
    })


def _external_output(path, repo):
    direct, resolved = BRIDGE.OUTCOME.POSITIVE._unguarded_output_path(
        path, repo, "pointed quadratic V4 terminal campaign output")
    repo_resolved = os.path.realpath(repo)
    try:
        inside = os.path.commonpath([repo_resolved, resolved]) == repo_resolved
    except ValueError:
        inside = False
    if inside:
        _reject("terminal campaign output must be outside the repository")
    return Path(direct)


def _initialize(output: Path, repo, operations):
    if os.path.lexists(os.fspath(output)):
        _reject("fresh terminal campaign output already exists")
    parent = output.parent
    if parent.is_symlink() or not parent.is_dir():
        _reject("terminal campaign output parent is unavailable")
    staging = Path(operations["mkdtemp"](
        prefix=".autotqft-pointed-quadratic-v4-terminal-",
        dir=os.fspath(parent)))
    try:
        rows = _create_inputs(staging)
        (staging / _MEMBERS).mkdir()
        (staging / _ORPHANS).mkdir()
        snapshot = operations["snapshot"](repo)
        operations["snapshot_validate"](repo, snapshot)
        plan = _plan_document(snapshot, rows)
        _write_document(staging / _PLAN_FILE, plan)
        BRIDGE._fsync_directory(staging)
        operations["replace"](os.fspath(staging), os.fspath(output))
        BRIDGE._fsync_directory(parent)
        return plan, rows
    finally:
        if staging.exists():
            operations["rmtree"](os.fspath(staging), ignore_errors=True)


def _root_directories(output: Path):
    for name in (_INPUTS, _MEMBERS, _ORPHANS):
        path = output / name
        if path.is_symlink() or not path.is_dir():
            _reject("terminal campaign %s directory is unavailable" % name)


def _open_plan(output: Path, repo, operations):
    if output.is_symlink() or not output.is_dir():
        _reject("terminal campaign root is unavailable")
    _root_directories(output)
    plan, _plan_raw = _read_exact(
        output / _PLAN_FILE, "terminal campaign plan")
    plan = _validate_document(plan)
    rows = _open_inputs(output)
    snapshot = operations["snapshot"](repo)
    operations["snapshot_validate"](repo, snapshot)
    expected = _plan_document(snapshot, rows)
    if plan != expected:
        _reject("terminal campaign plan, commit, or inputs changed")
    return plan, rows


def _move_orphan_staging(output: Path, operations):
    members = output / _MEMBERS
    orphans = output / _ORPHANS
    for child in sorted(members.iterdir(), key=lambda path: path.name):
        if not child.name.startswith(_BRIDGE_STAGING_PREFIX):
            continue
        info = child.lstat()
        if child.is_symlink() or not stat.S_ISDIR(info.st_mode):
            _reject("terminal campaign bridge staging changed type")
        suffix = 1
        destination = orphans / (child.name + "-%04d" % suffix)
        while os.path.lexists(os.fspath(destination)):
            suffix += 1
            destination = orphans / (child.name + "-%04d" % suffix)
        operations["replace"](os.fspath(child), os.fspath(destination))
        BRIDGE._fsync_directory(members)
        BRIDGE._fsync_directory(orphans)


def _production_member_run(input_root, member, repo, environment):
    return BRIDGE.run_real(
        os.fspath(input_root / _CANDIDATE_FILE),
        source_root=os.fspath(input_root),
        output_directory=os.fspath(member), repo=repo,
        environment=environment)


def _production_member_evidence(
        input_root, plan_row, member, summary):
    if not isinstance(summary, dict):
        _reject("terminal member summary is invalid")
    parameter_raw = _read_regular(
        input_root / _PARAMETER_FILE, "terminal input parameter")
    candidate_raw = _read_regular(
        input_root / _CANDIDATE_FILE, "terminal input candidate")
    if (
            _read_regular(
                member / BRIDGE._SOURCE_PARAMETER_FILE,
                "terminal member source parameter") != parameter_raw or
            _read_regular(
                member / BRIDGE._SOURCE_CANDIDATE_FILE,
                "terminal member source candidate") != candidate_raw):
        _reject("terminal member changed its exact source input")
    bridge, bridge_raw = _read_exact(
        member / BRIDGE._BRIDGE_FILE, "terminal member bridge")
    outcome, outcome_raw = _read_exact(
        member / BRIDGE._OUTCOME_DIRECTORY / BRIDGE.OUTCOME._OUTCOME_FILE,
        "terminal member outcome")
    try:
        bridge = BRIDGE._validate_document(bridge)
        outcome = BRIDGE.OUTCOME._validate_document(outcome)
    except (KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            "terminal member joins are invalid") from exc
    parameter, _ = _read_exact(
        input_root / _PARAMETER_FILE, "terminal input parameter")
    candidate, _ = _read_exact(
        input_root / _CANDIDATE_FILE, "terminal input candidate")
    parameter_reference = _reference(
        parameter, "parameter_id", QUADRATIC.PARAMETER_SCHEMA, parameter_raw)
    candidate_reference = _reference(
        candidate, "candidate_record_id", CANDIDATE.SCHEMA, candidate_raw)
    bridge_reference = _reference(
        bridge, "bridge_id", BRIDGE.SCHEMA, bridge_raw)
    outcome_reference = _reference(
        outcome, "outcome_id", BRIDGE.OUTCOME.SCHEMA, outcome_raw)
    if (
            parameter_reference != plan_row["parameter"] or
            candidate_reference != plan_row["source_candidate"] or
            summary.get("public_durable_reopen_passed") is not True or
            summary.get("bridge_id") != bridge["bridge_id"] or
            summary.get("outcome_id") != outcome["outcome_id"] or
            bridge["body"]["artifacts"]["source_parameter"] !=
                parameter_reference or
            bridge["body"]["artifacts"]["source_candidate"] !=
                candidate_reference or
            bridge["body"]["artifacts"]["retained_outcome"] !=
                outcome_reference or
            bridge["body"]["retained_outcome_disposition"] !=
                summary.get("disposition") or
            bridge["body"]["braided_category_identity_id"] !=
                summary.get("braided_category_identity_id")):
        _reject("terminal member public reopen crossed its plan binding")
    identity = outcome["body"]["braided_category_identity"]
    terminal = summary["disposition"] == (
        "TERMINAL_COMPLETE_VERIFIED_IDENTITY")
    if terminal != (identity is not None):
        _reject("terminal member disposition and identity disagree")
    if terminal:
        try:
            K2.validate_spine_identity(identity, expected_level="R")
        except (KeyError, TypeError, ValueError) as exc:
            raise PointedQuadraticV4TerminalCampaignRejected(
                "terminal member SP2 identity is invalid") from exc
        if identity["id"] != summary["braided_category_identity_id"]:
            _reject("terminal member summary changed its SP2 identity")
    elif summary["braided_category_identity_id"] is not None:
        _reject("unresolved terminal member acquired an SP2 identifier")
    return {
        "parameter": parameter_reference,
        "source_candidate": candidate_reference,
        "bridge": bridge_reference,
        "outcome": outcome_reference,
        "disposition": summary["disposition"],
        "identity": _copy_exact(identity),
    }


def _production_member_accept(
        input_root, plan_row, member, _repo, returned):
    """Accept the bridge's already-publicly-reopened same-call return."""
    return _production_member_evidence(
        input_root, plan_row, member, returned)


def _production_member_open(input_root, plan_row, member, repo):
    summary = BRIDGE.reopen(os.fspath(member), repo=repo)
    return _production_member_evidence(
        input_root, plan_row, member, summary)


def _result_member(plan_row, evidence):
    identity = evidence["identity"]
    if (
            evidence["parameter"] != plan_row["parameter"] or
            evidence["source_candidate"] != plan_row["source_candidate"] or
            evidence["disposition"] not in {
                "TERMINAL_COMPLETE_VERIFIED_IDENTITY",
                "UNRESOLVED_NORMAL_RETURN"} or
            (evidence["disposition"] ==
             "TERMINAL_COMPLETE_VERIFIED_IDENTITY") !=
                (identity is not None)):
        _reject("terminal campaign member evidence changed")
    if identity is not None:
        try:
            CI.validate_identity(identity, expected_namespace="SP")
        except (KeyError, TypeError, ValueError) as exc:
            raise PointedQuadraticV4TerminalCampaignRejected(
                "terminal campaign member identity is malformed") from exc
    return {
        "member_ordinal": plan_row["member_ordinal"],
        "parameter_code": plan_row["parameter_code"],
        "parameter": _copy_exact(evidence["parameter"]),
        "source_candidate": _copy_exact(evidence["source_candidate"]),
        "bridge": _copy_exact(evidence["bridge"]),
        "outcome": _copy_exact(evidence["outcome"]),
        "disposition": evidence["disposition"],
        "braided_category_identity_id": (
            None if identity is None else identity["id"]),
    }


def _result_document(plan, result_members):
    if (
            len(result_members) != 32 or
            [row["member_ordinal"] for row in result_members] !=
                list(range(1, 33)) or
            [row["parameter_code"] for row in result_members] != [
                row["parameter_code"] for row in plan["body"]["members"]]):
        _reject("terminal campaign result denominator changed")
    terminal = sum(
        row["disposition"] == "TERMINAL_COMPLETE_VERIFIED_IDENTITY"
        for row in result_members)
    unresolved = 32 - terminal
    body = {
        "authority": (
            "complete_32_point_retained_outcome_accounting_"
            "no_lifecycle_authority"),
        "plan_id": plan["plan_id"],
        "member_count": 32,
        "completed_member_count": 32,
        "terminal_identity_member_count": terminal,
        "unresolved_normal_return_member_count": unresolved,
        "ordered_members": _copy_exact(result_members),
        "all_members_publicly_reopened": True,
        "all_members_accounted": True,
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


def _partition_document(plan, result, evidences):
    if (result["body"]["terminal_identity_member_count"] != 32 or
            len(evidences) != 32):
        return None
    classes_by_raw = {}
    identities_by_id = {}
    for result_row, evidence in zip(result["body"]["ordered_members"],
                                    evidences):
        identity = evidence["identity"]
        if identity is None or identity["id"] != result_row[
                "braided_category_identity_id"]:
            _reject("terminal partition lost one SP2 identity")
        raw = CI.canonical_bytes(identity)
        prior_raw = identities_by_id.setdefault(identity["id"], raw)
        if prior_raw != raw:
            _reject("equal SP2 address retained different identity bytes")
        group = classes_by_raw.get(raw)
        if group is None:
            group = {
                "class_ordinal": len(classes_by_raw) + 1,
                "braided_category_identity_id": identity["id"],
                "braided_category_identity": _copy_exact(identity),
                "first_member_ordinal": result_row["member_ordinal"],
                "member_ordinals": [],
                "parameter_codes": [],
            }
            classes_by_raw[raw] = group
        group["member_ordinals"].append(result_row["member_ordinal"])
        group["parameter_codes"].append(result_row["parameter_code"])
    classes = []
    for group in classes_by_raw.values():
        group = _copy_exact(group)
        group["member_count"] = len(group["member_ordinals"])
        classes.append(group)
    covered = [
        ordinal for group in classes for ordinal in group["member_ordinals"]]
    if sorted(covered) != list(range(1, 33)) or len(covered) != 32:
        _reject("terminal SP2 partition does not cover every member once")
    body = {
        "authority": (
            "selected_32_presentation_exact_sp2_equivalence_partition_"
            "no_global_census_or_lifecycle_authority"),
        "plan_id": plan["plan_id"],
        "result_id": result["result_id"],
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "member_count": 32,
        "equivalence_class_count": len(classes),
        "duplicate_presentation_count": 32 - len(classes),
        "identity_classes": classes,
        "all_32_terminal_sp2_identities_consumed": True,
        "sp2_is_complete_supported_scalar_equivalence_class_key": True,
        "selected_32_presentation_equivalence_partition_established": True,
        "distinct_sp2_keys_interpreted_as_inequivalent_in_ruleset": True,
        "all_members_partitioned_exactly_once": True,
        "automorphism_and_gauge_action_included_by_sp2": True,
        "selected_parameter_cover_is_not_global_family_census": True,
        "external_comparison_performed": False,
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return _validate_document({
        "schema": SCHEMA,
        "document_kind": "PARTITION",
        "partition_id": _content_id(
            PARTITION_PREFIX, "PARTITION", body),
        "body": body,
    })


def _complete_document(plan, result, result_raw,
                       partition, partition_raw):
    result_reference = _reference(
        result, "result_id", SCHEMA, result_raw)
    partition_reference = (
        None if partition is None else
        _reference(partition, "partition_id", SCHEMA, partition_raw))
    terminal = result["body"]["terminal_identity_member_count"]
    unresolved = result["body"]["unresolved_normal_return_member_count"]
    if (partition is not None) != (terminal == 32 and unresolved == 0):
        _reject("terminal campaign partition availability changed")
    body = {
        "authority": (
            "terminal_32_point_campaign_observation_"
            "no_resume_or_lifecycle_authority"),
        "plan_id": plan["plan_id"],
        "result": result_reference,
        "partition": partition_reference,
        "member_count": 32,
        "terminal_identity_member_count": terminal,
        "unresolved_normal_return_member_count": unresolved,
        "selected_stratum_sp2_partition_established": partition is not None,
        "terminal_campaign_is_resume_input": False,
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
    return output / _MEMBERS / ("%s%04d" % (_MEMBER_PREFIX, ordinal))


def _check_member_names(output, *, complete):
    members = output / _MEMBERS
    allowed = {"%s%04d" % (_MEMBER_PREFIX, ordinal)
               for ordinal in range(1, 33)}
    names = {path.name for path in members.iterdir()}
    if any(name not in allowed for name in names):
        _reject("terminal campaign member directory has an extra entry")
    if complete and names != allowed:
        _reject("terminal campaign completed member denominator changed")
    for child in members.iterdir():
        if child.is_symlink() or not child.is_dir():
            _reject("terminal campaign member changed type")


def _open_members(output, plan, operations, repo, *, require_all):
    _check_member_names(output, complete=require_all)
    evidences = []
    result_members = []
    for plan_row in plan["body"]["members"]:
        ordinal = plan_row["member_ordinal"]
        member = _member_directory(output, ordinal)
        if not member.exists():
            if require_all:
                _reject("terminal campaign member is missing")
            break
        input_root = output / plan_row["input_directory"]
        evidence = operations["member_open"](
            input_root, plan_row, member, repo)
        evidences.append(evidence)
        result_members.append(_result_member(plan_row, evidence))
    return result_members, evidences


def _publish_or_validate(path, expected):
    if path.exists() or path.is_symlink():
        observed, raw = _read_exact(path, "terminal campaign final document")
        observed = _validate_document(observed)
        if observed != expected:
            _reject("terminal campaign final document changed")
        return raw
    return _write_document(path, expected)


def _finalize(output, plan, result_members, evidences):
    result = _result_document(plan, result_members)
    result_raw = _publish_or_validate(output / _RESULT_FILE, result)
    partition = _partition_document(plan, result, evidences)
    partition_path = output / _PARTITION_FILE
    if partition is None:
        if partition_path.exists() or partition_path.is_symlink():
            _reject("unresolved campaign acquired an SP2 partition")
        partition_raw = None
    else:
        partition_raw = _publish_or_validate(partition_path, partition)
    complete = _complete_document(
        plan, result, result_raw, partition, partition_raw)
    _publish_or_validate(output / _COMPLETE_FILE, complete)
    BRIDGE._fsync_directory(output)
    return result, partition, complete


def _topology(output, partition_expected):
    expected = {
        _PLAN_FILE, _RESULT_FILE, _COMPLETE_FILE,
        _INPUTS, _MEMBERS, _ORPHANS,
    }
    if partition_expected:
        expected.add(_PARTITION_FILE)
    if {path.name for path in output.iterdir()} != expected:
        _reject("terminal campaign root topology changed")


def _summary(plan, result, partition, complete, *, reused, fresh):
    return {
        "plan_id": plan["plan_id"],
        "result_id": result["result_id"],
        "partition_id": (
            None if partition is None else partition["partition_id"]),
        "complete_id": complete["complete_id"],
        "member_count": 32,
        "terminal_identity_member_count": result["body"][
            "terminal_identity_member_count"],
        "unresolved_normal_return_member_count": result["body"][
            "unresolved_normal_return_member_count"],
        "equivalence_class_count": (
            None if partition is None else partition["body"][
                "equivalence_class_count"]),
        "selected_stratum_sp2_partition_established": partition is not None,
        "campaign_complete": True,
        "review_boundary_reached": False,
        "campaign_terminal": True,
        "result_published": True,
        "partition_published": partition is not None,
        "complete_published": True,
        "completed_member_reused_count": reused,
        "completed_member_fresh_count": fresh,
        "public_durable_reopen_passed": True,
        "terminal_campaign_is_resume_input": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _reopen_core(output, repo, operations, *, reused=0, fresh=0):
    plan, _rows = _open_plan(output, repo, operations)
    result_members, evidences = _open_members(
        output, plan, operations, repo, require_all=True)
    expected_result = _result_document(plan, result_members)
    result, result_raw = _read_exact(
        output / _RESULT_FILE, "terminal campaign result")
    result = _validate_document(result)
    if result != expected_result:
        _reject("terminal campaign result changed after member reopen")
    expected_partition = _partition_document(
        plan, result, evidences)
    if expected_partition is None:
        partition = partition_raw = None
    else:
        partition, partition_raw = _read_exact(
            output / _PARTITION_FILE, "terminal campaign partition")
        partition = _validate_document(partition)
        if partition != expected_partition:
            _reject("terminal campaign SP2 partition changed")
    complete, _complete_raw = _read_exact(
        output / _COMPLETE_FILE, "terminal campaign complete join")
    complete = _validate_document(complete)
    if complete != _complete_document(
            plan, result, result_raw, partition, partition_raw):
        _reject("terminal campaign COMPLETE join changed")
    _topology(output, partition is not None)
    return _summary(
        plan, result, partition, complete, reused=reused, fresh=fresh)


def _execute(output_directory, repo, environment, operations,
             review_after_fresh_members=None, *, _test_token=None):
    if (_test_token is not _TEST_TOKEN and
            operations is not _PRODUCTION_OPERATIONS):
        _reject("terminal campaign operations are not production")
    if (
            review_after_fresh_members is not None and
            (type(review_after_fresh_members) is not int or
             review_after_fresh_members <= 0)):
        _reject("terminal campaign review boundary is invalid")
    output = _external_output(output_directory, repo)
    if output.exists() and os.path.lexists(
            os.fspath(output / _COMPLETE_FILE)):
        _reject("terminal campaign root is complete and not resume eligible")
    if output.exists():
        plan, _rows = _open_plan(output, repo, operations)
    else:
        plan, _rows = _initialize(output, repo, operations)
    _move_orphan_staging(output, operations)
    _check_member_names(output, complete=False)

    evidences = []
    result_members = []
    reused = 0
    fresh = 0
    for plan_row in plan["body"]["members"]:
        ordinal = plan_row["member_ordinal"]
        input_root = output / plan_row["input_directory"]
        member = _member_directory(output, ordinal)
        _emit_progress(
            "RETAINED_MEMBER", "STARTED", ordinal,
            "parameter=%s; expected_nfr_coordinates=16/27/9; complete "
            "bridge reuse not yet determined" % plan_row["parameter_code"])
        member_started = time.monotonic()
        was_reused = member.exists()
        if was_reused:
            evidence = operations["member_open"](
                input_root, plan_row, member, repo)
            reused += 1
        else:
            returned = operations["member_run"](
                input_root, member, repo, environment)
            evidence = operations["member_accept"](
                input_root, plan_row, member, repo, returned)
            if (
                    returned.get("bridge_id") !=
                        evidence["bridge"]["artifact_id"] or
                    returned.get("outcome_id") !=
                        evidence["outcome"]["artifact_id"]):
                _reject("terminal member run and public reopen disagree")
            fresh += 1
        evidences.append(evidence)
        result_members.append(_result_member(plan_row, evidence))
        _emit_progress(
            "RETAINED_MEMBER", "RETURNED", ordinal,
            "parameter=%s; disposition=%s; complete bridge durably "
            "reopened; reused=%s; elapsed_seconds=%.3f" %
            (plan_row["parameter_code"],
             evidence["disposition"],
             "true" if was_reused else "false",
             time.monotonic() - member_started))
        if (
                review_after_fresh_members is not None and
                fresh >= review_after_fresh_members and ordinal < 32):
            _emit_progress(
                "CAMPAIGN_REVIEW_BOUNDARY", "RETURNED", ordinal,
                "operational review boundary reached after fresh complete "
                "bridge members",
                unit_kind="CAMPAIGN_REVIEW_BOUNDARY",
                unit_id="after-point-%04d" % ordinal)
            return {
                "plan_id": plan["plan_id"],
                "campaign_complete": False,
                "review_boundary_reached": True,
                "campaign_terminal": False,
                "result_published": False,
                "partition_published": False,
                "complete_published": False,
                "completed_member_count": len(result_members),
                "next_member_ordinal": ordinal + 1,
                "completed_member_reused_count": reused,
                "completed_member_fresh_count": fresh,
                **dict(_FALSE_AUTHORITIES),
            }

    current_plan, _current_rows = _open_plan(output, repo, operations)
    if current_plan != plan:
        _reject("terminal campaign plan changed during execution")
    _emit_progress(
        "CAMPAIGN_FINALIZATION", "STARTED", 1,
        "publishing result, optional SP2 partition, and COMPLETE after all "
        "members reopened",
        unit_kind="CAMPAIGN_FINALIZATION", unit_id="fixed-32-result",
        unit_count=1)
    result, partition, complete = _finalize(
        output, plan, result_members, evidences)
    reopened = _reopen_core(
        output, repo, operations, reused=reused, fresh=fresh)
    if reopened["complete_id"] != complete["complete_id"]:
        _reject("terminal campaign public reopen changed its COMPLETE join")
    _emit_progress(
        "CAMPAIGN_FINALIZATION", "RETURNED", 1,
        "terminal campaign durably reopened",
        unit_kind="CAMPAIGN_FINALIZATION", unit_id="fixed-32-result",
        unit_count=1)
    return reopened


_PRODUCTION_OPERATIONS = MappingProxyType({
    "snapshot": CAMPAIGN.current_code_snapshot,
    "snapshot_validate": CAMPAIGN._validate_code_snapshot,
    "member_run": _production_member_run,
    "member_accept": _production_member_accept,
    "member_open": _production_member_open,
    "mkdtemp": tempfile.mkdtemp,
    "replace": os.replace,
    "rmtree": shutil.rmtree,
})


def run_real(output_directory, *, repo=BRIDGE.OUTCOME.POSITIVE.REPO,
             environment=None, review_after_fresh_members=None):
    try:
        configured = (
            os.environ.copy() if environment is None else dict(environment))
        if configured != dict(os.environ):
            _reject("terminal campaign requires the current environment")
        return _execute(
            output_directory, repo, configured, _PRODUCTION_OPERATIONS,
            review_after_fresh_members=review_after_fresh_members)
    except PointedQuadraticV4TerminalCampaignRejected:
        raise
    except (KeyError, OSError, RuntimeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            "terminal campaign execution failed closed") from exc


def reopen(output_directory, *, repo=BRIDGE.OUTCOME.POSITIVE.REPO):
    try:
        output = _external_output(output_directory, repo)
        return _reopen_core(output, repo, _PRODUCTION_OPERATIONS)
    except PointedQuadraticV4TerminalCampaignRejected:
        raise
    except (KeyError, OSError, RuntimeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise PointedQuadraticV4TerminalCampaignRejected(
            "terminal campaign public reopen failed closed") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="fixed 32-point V4 retained-outcome/SP2 campaign")
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--output")
    parser.add_argument("--repo", default=BRIDGE.OUTCOME.POSITIVE.REPO)
    parser.add_argument("--review-after-fresh-members", type=int)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "pointed quadratic V4 terminal campaign: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not arguments.output:
        parser.error("--output is required with --run-real")
    print(CI.canonical_json(run_real(
        arguments.output, repo=arguments.repo,
        review_after_fresh_members=
            arguments.review_after_fresh_members)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
