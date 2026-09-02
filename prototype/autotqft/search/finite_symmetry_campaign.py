#!/usr/bin/env python3
"""Run one frozen finite-symmetry stratum to retained SP2 classes.

Every member delegates parameter materialization, ordinary verification,
fresh replay, logical replay, SP2 identity, atomic publication, and public
reopen to the existing finite-symmetry bridge.  This owner adds only a frozen
constructor denominator, conservative completed-member continuation, and the
terminal partition by the existing complete scalar SP2 key.  Family formulas,
verification, identity, and evidence remain in their existing owners.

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
import subprocess
import sys
import tempfile
import time
from types import MappingProxyType

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as EVIDENCE_FILES
from autotqft.evidence import reference as REFERENCE
from autotqft.identity import spine as SPINE
from autotqft.search import candidate as CANDIDATE
from . import braided_ty_v4 as BRAIDED_TY
from . import pointed_quadratic as POINTED_QUADRATIC
from autotqft.evidence import finite_symmetry as BRIDGE


SCHEMA = "finite-symmetry-terminal-campaign@v1-candidate"
PLAN_PREFIX = "finite-symmetry-terminal-plan-sha256-"
COMPLETE_PREFIX = "finite-symmetry-terminal-complete-sha256-"
_DOMAIN = b"autoTQFT\0finite-symmetry-terminal-campaign@v1\0"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "finite_symmetry_terminal_campaign_v1_candidate.schema.json")
_PLAN_FILE = "PLAN.json"
_COMPLETE_FILE = "COMPLETE.json"
_INPUTS = "inputs"
_MEMBERS = "members"
_ORPHANS = "orphans"
_PARAMETER_FILE = "PARAMETER.json"
_CANDIDATE_FILE = "CANDIDATE.json"
_MEMBER_PREFIX = "point-"
_BRIDGE_STAGING_PREFIX = ".autotqft-finite-symmetry-v2-"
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


def _pointed_quadratic_key(parameter):
    return parameter["body"]["parameter_code"]


def _braided_ty_key(parameter):
    return "ty-%04d" % parameter["body"]["point_ordinal"]


_FAMILIES = MappingProxyType({
    "pointed-quadratic-v4": MappingProxyType({
        "constructor": POINTED_QUADRATIC.V4,
        "parameter_key": _pointed_quadratic_key,
        "producer_ruleset": "v4-quadratic-form-lexicographic@v1",
        "coordinate_counts": (16, 27, 9),
    }),
    "braided-ty-v4": MappingProxyType({
        "constructor": BRAIDED_TY,
        "parameter_key": _braided_ty_key,
        "producer_ruleset": "braided-ty-v4-stratum-order@v1",
        "coordinate_counts": (28, 106, 19),
    }),
})


def _family(family_key):
    try:
        return _FAMILIES[family_key]
    except (KeyError, TypeError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign family is unsupported") from exc


def _member_count(family):
    count = len(family["constructor"].all_parameters())
    if type(count) is not int or count <= 0:
        _reject("terminal campaign family has no finite denominator")
    return count


class FiniteSymmetryTerminalCampaignRejected(ValueError):
    """The denominator, completed member, partition, or topology changed."""


def _reject(message: str) -> None:
    raise FiniteSymmetryTerminalCampaignRejected(message)


def _copy_exact(value: object):
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix: str, kind: str, body: object) -> str:
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document, id_field, schema, raw=None):
    frozen = CI.canonical_bytes(document) if raw is None else raw
    return REFERENCE.build(
        document[id_field], schema, frozen)


def _emit_progress(family_key, member_count, phase, state, ordinal, message, *,
                   unit_kind="FINITE_SYMMETRY_PARAMETER", unit_id=None,
                   unit_count=None):
    try:
        total = member_count if unit_count is None else unit_count
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "finite_symmetry_terminal_campaign",
            "context": (
                "FROZEN_%d_MEMBER_%s_RETAINED_OUTCOME_AND_SP2_PARTITION" %
                (member_count, family_key.upper().replace("-", "_"))),
            "phase": phase,
            "unit_kind": unit_kind,
            "unit_id": (
                "point-%04d" % ordinal if unit_id is None else unit_id),
            "unit_ordinal": ordinal,
            "unit_count": total,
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
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_document(document):
    exact = _copy_exact(document)
    try:
        _schema_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign document fails its strict schema") from exc
    kind = exact["document_kind"]
    field, prefix = {
        "PLAN": ("plan_id", PLAN_PREFIX),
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
    except FiniteSymmetryTerminalCampaignRejected:
        raise
    except OSError as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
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
        raise FiniteSymmetryTerminalCampaignRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document, raw


def _write_document(path: Path, document) -> bytes:
    exact = _validate_document(document)
    try:
        return EVIDENCE_FILES.write_bytes_new(
            path, CI.canonical_bytes(exact))
    except (OSError, TypeError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign document could not be written") from exc


def _candidate_document(input_root: Path, parameter_raw: bytes, family):
    if _read_regular(
            input_root / _PARAMETER_FILE,
            "terminal campaign parameter") != parameter_raw:
        _reject("terminal campaign parameter changed before candidate build")
    return CANDIDATE.build_parameter_candidate(
        os.fspath(input_root), _PARAMETER_FILE,
        family["constructor"].PARAMETER_SCHEMA,
        "symmetry_coordinate", "deterministic_enumerator",
        family["producer_ruleset"])


def _input_row(input_root: Path, ordinal: int, parameter, family):
    constructor = family["constructor"]
    parameter = constructor.validate_parameter(parameter)
    parameter_raw = CI.canonical_bytes(parameter)
    candidate, candidate_raw = _read_exact(
        input_root / _CANDIDATE_FILE,
        "terminal campaign source candidate")
    expected_candidate = _candidate_document(
        input_root, parameter_raw, family)
    if candidate != expected_candidate:
        _reject("terminal campaign source candidate changed")
    try:
        CANDIDATE.validate_parameter_candidate(
            candidate, root=os.fspath(input_root))
    except (OSError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign source candidate is invalid") from exc
    return {
        "member_ordinal": ordinal,
        "parameter_key": family["parameter_key"](parameter),
        "input_directory": "%s/point-%04d" % (_INPUTS, ordinal),
        "parameter": _reference(
            parameter, "parameter_id", constructor.PARAMETER_SCHEMA,
            parameter_raw),
        "source_candidate": _reference(
            candidate, "candidate_record_id", CANDIDATE.SCHEMA,
            candidate_raw),
    }


def _create_inputs(root: Path, family):
    inputs = root / _INPUTS
    inputs.mkdir()
    rows = []
    for ordinal, parameter in enumerate(
            family["constructor"].all_parameters(), 1):
        member = inputs / ("point-%04d" % ordinal)
        member.mkdir()
        parameter_raw = EVIDENCE_FILES.write_bytes_new(
            member / _PARAMETER_FILE, CI.canonical_bytes(parameter))
        candidate = _candidate_document(member, parameter_raw, family)
        EVIDENCE_FILES.write_bytes_new(
            member / _CANDIDATE_FILE, CI.canonical_bytes(candidate))
        rows.append(_input_row(member, ordinal, parameter, family))
        EVIDENCE_FILES.fsync_directory(member)
    EVIDENCE_FILES.fsync_directory(inputs)
    return rows


def _open_inputs(root: Path, family):
    inputs = root / _INPUTS
    if inputs.is_symlink() or not inputs.is_dir():
        _reject("terminal campaign input snapshot is unavailable")
    count = _member_count(family)
    expected_names = {
        "point-%04d" % ordinal for ordinal in range(1, count + 1)}
    if {path.name for path in inputs.iterdir()} != expected_names:
        _reject("terminal campaign input denominator changed")
    rows = []
    parameters = family["constructor"].all_parameters()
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
        rows.append(_input_row(member, ordinal, parameter, family))
    return rows


def _plan_document(snapshot, rows, family_key, family):
    constructor = family["constructor"]
    count = _member_count(family)
    if (
            len(rows) != count or
            [row.get("member_ordinal") for row in rows] !=
                list(range(1, count + 1)) or
            len({row.get("parameter_key") for row in rows}) != count):
        _reject("terminal campaign plan denominator changed")
    stratum_reference, _stratum_raw = constructor.stratum_reference()
    ruleset_reference, _ruleset_raw = constructor.ruleset_reference()
    body = {
        "authority": (
            "frozen_finite_symmetry_terminal_campaign_plan_complete_bridge_"
            "member_reuse_only_no_verdict"),
        "family_key": family_key,
        "family": constructor.FAMILY,
        "parameter_schema": constructor.PARAMETER_SCHEMA,
        "constructor_route": constructor.CONSTRUCTOR_ROUTE,
        "coordinate_counts": {
            "n": family["coordinate_counts"][0],
            "f": family["coordinate_counts"][1],
            "r": family["coordinate_counts"][2],
        },
        "producer_ruleset": family["producer_ruleset"],
        "code_snapshot": _copy_exact(snapshot),
        "stratum": stratum_reference,
        "ruleset": ruleset_reference,
        "member_count": count,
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
    direct, resolved = EVIDENCE_FILES.resolve_output_path(
        path, repo, "finite-symmetry terminal campaign output")
    repo_resolved = os.path.realpath(repo)
    try:
        inside = os.path.commonpath([repo_resolved, resolved]) == repo_resolved
    except ValueError:
        inside = False
    if inside:
        _reject("terminal campaign output must be outside the repository")
    return Path(direct)


def _code_snapshot(repo):
    """Bind conservative member reuse to one exact clean Git commit."""
    def git(*arguments):
        return subprocess.check_output(
            ["git", *arguments], cwd=repo, text=True).strip()

    if git("status", "--porcelain=v1"):
        _reject("terminal campaign requires a clean code snapshot")
    return {
        "commit_sha": git("rev-parse", "HEAD"),
        "tree_sha": git("rev-parse", "HEAD^{tree}"),
        "worktree_state": "clean",
    }


def _initialize(output: Path, repo, operations, family_key, family):
    if os.path.lexists(os.fspath(output)):
        _reject("fresh terminal campaign output already exists")
    parent = output.parent
    if parent.is_symlink() or not parent.is_dir():
        _reject("terminal campaign output parent is unavailable")
    staging = Path(operations["mkdtemp"](
        prefix=".autotqft-finite-symmetry-terminal-",
        dir=os.fspath(parent)))
    try:
        rows = _create_inputs(staging, family)
        (staging / _MEMBERS).mkdir()
        (staging / _ORPHANS).mkdir()
        snapshot = operations["snapshot"](repo)
        plan = _plan_document(snapshot, rows, family_key, family)
        _write_document(staging / _PLAN_FILE, plan)
        EVIDENCE_FILES.fsync_directory(staging)
        operations["replace"](os.fspath(staging), os.fspath(output))
        EVIDENCE_FILES.fsync_directory(parent)
        return plan, rows
    finally:
        if staging.exists():
            operations["rmtree"](os.fspath(staging), ignore_errors=True)


def _root_directories(output: Path):
    for name in (_INPUTS, _MEMBERS, _ORPHANS):
        path = output / name
        if path.is_symlink() or not path.is_dir():
            _reject("terminal campaign %s directory is unavailable" % name)


def _open_plan(output: Path, repo, operations, expected_family_key=None):
    if output.is_symlink() or not output.is_dir():
        _reject("terminal campaign root is unavailable")
    _root_directories(output)
    plan, _plan_raw = _read_exact(
        output / _PLAN_FILE, "terminal campaign plan")
    plan = _validate_document(plan)
    try:
        family_key = plan["body"]["family_key"]
    except (KeyError, TypeError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign plan has no family") from exc
    if (expected_family_key is not None and
            family_key != expected_family_key):
        _reject("terminal campaign output belongs to a different family")
    family = _family(family_key)
    rows = _open_inputs(output, family)
    snapshot = operations["snapshot"](repo)
    expected = _plan_document(snapshot, rows, family_key, family)
    if plan != expected:
        _reject("terminal campaign plan, commit, or inputs changed")
    return plan, rows, family, _plan_raw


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
        EVIDENCE_FILES.fsync_directory(members)
        EVIDENCE_FILES.fsync_directory(orphans)


def _production_member_run(input_root, member, repo, environment):
    return BRIDGE.run_real(
        _CANDIDATE_FILE,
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
    try:
        retained = BRIDGE.inspect_retained_result(member, summary)
    except (KeyError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal member retained evidence is invalid") from exc
    if (
            retained["source_parameter_raw"] != parameter_raw or
            retained["source_candidate_raw"] != candidate_raw):
        _reject("terminal member changed its exact source input")
    parameter_reference = retained["parameter_reference"]
    candidate_reference = retained["candidate_reference"]
    result = retained["result"]
    bridge_reference = retained["complete_presentation_reference"]
    outcome_reference = retained["result_reference"]
    identity = result["body"]["braided_category_identity"]
    if (
            parameter_reference != plan_row["parameter"] or
            candidate_reference != plan_row["source_candidate"] or
            summary.get("public_durable_reopen_passed") is not True or
            summary.get("proposal_artifact_id") !=
                bridge_reference["artifact_id"] or
            summary.get("result_id") != result["result_id"] or
            result["body"]["artifacts"]["source_parameter"] !=
                parameter_reference or
            result["body"]["artifacts"]["source_candidate"] !=
                candidate_reference or
            result["body"]["artifacts"]["complete_presentation"] !=
                bridge_reference or
            outcome_reference["artifact_id"] != result["result_id"] or
            summary.get("disposition") !=
                "TERMINAL_COMPLETE_VERIFIED_IDENTITY" or
            not isinstance(identity, dict) or
            identity.get("id") != summary.get(
                "braided_category_identity_id")):
        _reject("terminal member public reopen crossed its plan binding")
    try:
        SPINE.validate_spine_identity(identity, expected_level="R")
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal member SP2 identity is invalid") from exc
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
            evidence["disposition"] !=
                "TERMINAL_COMPLETE_VERIFIED_IDENTITY" or
            identity is None):
        _reject("terminal campaign member evidence changed")
    try:
        CI.validate_identity(identity, expected_namespace="SP")
    except (KeyError, TypeError, ValueError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign member identity is malformed") from exc
    return {
        "member_ordinal": plan_row["member_ordinal"],
        "parameter_key": plan_row["parameter_key"],
        "parameter": _copy_exact(evidence["parameter"]),
        "source_candidate": _copy_exact(evidence["source_candidate"]),
        "bridge": _copy_exact(evidence["bridge"]),
        "outcome": _copy_exact(evidence["outcome"]),
        "disposition": evidence["disposition"],
        "braided_category_identity_id": identity["id"],
    }


def _complete_document(plan, plan_raw, result_members, evidences):
    count = plan["body"]["member_count"]
    if (
            len(result_members) != count or
            len(evidences) != count or
            [row["member_ordinal"] for row in result_members] !=
                list(range(1, count + 1)) or
            [row["parameter_key"] for row in result_members] != [
                row["parameter_key"] for row in plan["body"]["members"]]):
        _reject("terminal campaign complete denominator changed")
    classes_by_raw = {}
    identities_by_id = {}
    for result_row, evidence in zip(result_members, evidences):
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
                "parameter_keys": [],
            }
            classes_by_raw[raw] = group
        group["member_ordinals"].append(result_row["member_ordinal"])
        group["parameter_keys"].append(result_row["parameter_key"])
    classes = []
    for group in classes_by_raw.values():
        group = _copy_exact(group)
        group["member_count"] = len(group["member_ordinals"])
        classes.append(group)
    covered = [
        ordinal for group in classes for ordinal in group["member_ordinals"]]
    if (sorted(covered) != list(range(1, count + 1)) or
            len(covered) != count):
        _reject("terminal SP2 partition does not cover every member once")
    plan_reference = _reference(plan, "plan_id", SCHEMA, plan_raw)
    body = {
        "authority": (
            "terminal_finite_symmetry_denominator_and_sp2_partition_"
            "no_resume_census_or_lifecycle_authority"),
        "plan": plan_reference,
        "family_key": plan["body"]["family_key"],
        "member_count": count,
        "ordered_members": _copy_exact(result_members),
        "equivalence_ruleset": "equivalence@v1-joint-fr-gauge@2",
        "equivalence_class_count": len(classes),
        "duplicate_presentation_count": count - len(classes),
        "identity_classes": classes,
        "all_members_publicly_reopened": True,
        "all_terminal_sp2_identities_consumed": True,
        "sp2_is_complete_supported_scalar_equivalence_class_key": True,
        "selected_parameter_cover_equivalence_partition_established": True,
        "distinct_sp2_keys_interpreted_as_inequivalent_in_ruleset": True,
        "all_members_partitioned_exactly_once": True,
        "automorphism_and_gauge_action_included_by_sp2": True,
        "selected_parameter_cover_is_not_global_family_census": True,
        "external_comparison_performed": False,
        "reuse_provenance_is_scientifically_inert": True,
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


def _check_member_names(output, member_count, *, complete):
    members = output / _MEMBERS
    allowed = {"%s%04d" % (_MEMBER_PREFIX, ordinal)
               for ordinal in range(1, member_count + 1)}
    names = {path.name for path in members.iterdir()}
    if any(name not in allowed for name in names):
        _reject("terminal campaign member directory has an extra entry")
    if complete and names != allowed:
        _reject("terminal campaign completed member denominator changed")
    for child in members.iterdir():
        if child.is_symlink() or not child.is_dir():
            _reject("terminal campaign member changed type")


def _open_members(output, plan, operations, repo, *, require_all):
    _check_member_names(
        output, plan["body"]["member_count"], complete=require_all)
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
    observed_plan, plan_raw = _read_exact(
        output / _PLAN_FILE, "terminal campaign plan")
    if _validate_document(observed_plan) != plan:
        _reject("terminal campaign plan changed before finalization")
    complete = _complete_document(
        plan, plan_raw, result_members, evidences)
    _publish_or_validate(output / _COMPLETE_FILE, complete)
    EVIDENCE_FILES.fsync_directory(output)
    return complete


def _topology(output):
    expected = {
        _PLAN_FILE, _COMPLETE_FILE, _INPUTS, _MEMBERS, _ORPHANS,
    }
    if {path.name for path in output.iterdir()} != expected:
        _reject("terminal campaign root topology changed")


def _summary(plan, complete, *, reused, fresh):
    body = complete["body"]
    return {
        "family_key": plan["body"]["family_key"],
        "plan_id": plan["plan_id"],
        "complete_id": complete["complete_id"],
        "member_count": plan["body"]["member_count"],
        "terminal_identity_member_count": body["member_count"],
        "equivalence_class_count": body["equivalence_class_count"],
        "duplicate_presentation_count": body[
            "duplicate_presentation_count"],
        "selected_stratum_sp2_partition_established": True,
        "campaign_complete": True,
        "review_boundary_reached": False,
        "campaign_terminal": True,
        "complete_published": True,
        "completed_member_reused_count": reused,
        "completed_member_fresh_count": fresh,
        "public_durable_reopen_passed": True,
        "terminal_campaign_is_resume_input": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _reopen_core(output, repo, operations, *, reused=0, fresh=0):
    plan, _rows, _family_config, plan_raw = _open_plan(
        output, repo, operations)
    result_members, evidences = _open_members(
        output, plan, operations, repo, require_all=True)
    complete, _complete_raw = _read_exact(
        output / _COMPLETE_FILE, "terminal campaign complete join")
    complete = _validate_document(complete)
    if complete != _complete_document(
            plan, plan_raw, result_members, evidences):
        _reject("terminal campaign COMPLETE join changed")
    _topology(output)
    return _summary(plan, complete, reused=reused, fresh=fresh)


def _execute(family_key, output_directory, repo, environment, operations,
             review_after_fresh_members=None, *, _test_token=None):
    if (_test_token is not _TEST_TOKEN and
            operations is not _PRODUCTION_OPERATIONS):
        _reject("terminal campaign operations are not production")
    if (
            review_after_fresh_members is not None and
            (type(review_after_fresh_members) is not int or
             review_after_fresh_members <= 0)):
        _reject("terminal campaign review boundary is invalid")
    family = _family(family_key)
    count = _member_count(family)
    output = _external_output(output_directory, repo)
    if output.exists() and os.path.lexists(
            os.fspath(output / _COMPLETE_FILE)):
        _reject("terminal campaign root is complete and not resume eligible")
    if output.exists():
        plan, _rows, family, _plan_raw = _open_plan(
            output, repo, operations, family_key)
    else:
        plan, _rows = _initialize(
            output, repo, operations, family_key, family)
    _move_orphan_staging(output, operations)
    _check_member_names(output, count, complete=False)

    evidences = []
    result_members = []
    reused = 0
    fresh = 0
    for plan_row in plan["body"]["members"]:
        ordinal = plan_row["member_ordinal"]
        input_root = output / plan_row["input_directory"]
        member = _member_directory(output, ordinal)
        coordinate_counts = plan["body"]["coordinate_counts"]
        _emit_progress(
            family_key, count,
            "RETAINED_MEMBER", "STARTED", ordinal,
            "parameter=%s; expected_nfr_coordinates=%d/%d/%d; complete "
            "bridge reuse not yet determined" % (
                plan_row["parameter_key"], coordinate_counts["n"],
                coordinate_counts["f"], coordinate_counts["r"]))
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
                    returned.get("proposal_artifact_id") !=
                        evidence["bridge"]["artifact_id"] or
                    returned.get("result_id") !=
                        evidence["outcome"]["artifact_id"]):
                _reject("terminal member run and public reopen disagree")
            fresh += 1
        evidences.append(evidence)
        result_members.append(_result_member(plan_row, evidence))
        _emit_progress(
            family_key, count,
            "RETAINED_MEMBER", "RETURNED", ordinal,
            "parameter=%s; disposition=%s; complete bridge durably "
            "reopened; reused=%s; elapsed_seconds=%.3f" %
            (plan_row["parameter_key"],
             evidence["disposition"],
             "true" if was_reused else "false",
             time.monotonic() - member_started))
        if (
                review_after_fresh_members is not None and
                fresh >= review_after_fresh_members and ordinal < count):
            _emit_progress(
                family_key, count,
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
                "complete_published": False,
                "completed_member_count": len(result_members),
                "next_member_ordinal": ordinal + 1,
                "completed_member_reused_count": reused,
                "completed_member_fresh_count": fresh,
                **dict(_FALSE_AUTHORITIES),
            }

    current_plan, _current_rows, _current_family, _current_plan_raw = _open_plan(
        output, repo, operations, family_key)
    if current_plan != plan:
        _reject("terminal campaign plan changed during execution")
    _emit_progress(
        family_key, count,
        "CAMPAIGN_FINALIZATION", "STARTED", 1,
        "publishing one root-last COMPLETE with the full SP2 partition after "
        "all members reopened",
        unit_kind="CAMPAIGN_FINALIZATION", unit_id="terminal-result",
        unit_count=1)
    complete = _finalize(
        output, plan, result_members, evidences)
    reopened = _reopen_core(
        output, repo, operations, reused=reused, fresh=fresh)
    if reopened["complete_id"] != complete["complete_id"]:
        _reject("terminal campaign public reopen changed its COMPLETE join")
    _emit_progress(
        family_key, count,
        "CAMPAIGN_FINALIZATION", "RETURNED", 1,
        "terminal campaign durably reopened",
        unit_kind="CAMPAIGN_FINALIZATION", unit_id="terminal-result",
        unit_count=1)
    return reopened


_PRODUCTION_OPERATIONS = MappingProxyType({
    "snapshot": _code_snapshot,
    "member_run": _production_member_run,
    "member_accept": _production_member_accept,
    "member_open": _production_member_open,
    "mkdtemp": tempfile.mkdtemp,
    "replace": os.replace,
    "rmtree": shutil.rmtree,
})


def run_real(family_key, output_directory, *, repo=BRIDGE.DEFAULT_REPO,
             environment=None, review_after_fresh_members=None):
    try:
        configured = (
            os.environ.copy() if environment is None else dict(environment))
        if configured != dict(os.environ):
            _reject("terminal campaign requires the current environment")
        return _execute(
            family_key, output_directory, repo, configured,
            _PRODUCTION_OPERATIONS,
            review_after_fresh_members=review_after_fresh_members)
    except FiniteSymmetryTerminalCampaignRejected:
        raise
    except (KeyError, OSError, RuntimeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign execution failed closed") from exc


def reopen(output_directory, *, repo=BRIDGE.DEFAULT_REPO):
    try:
        output = _external_output(output_directory, repo)
        return _reopen_core(output, repo, _PRODUCTION_OPERATIONS)
    except FiniteSymmetryTerminalCampaignRejected:
        raise
    except (KeyError, OSError, RuntimeError, TypeError, ValueError,
            jsonschema.ValidationError) as exc:
        raise FiniteSymmetryTerminalCampaignRejected(
            "terminal campaign public reopen failed closed") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="frozen finite-symmetry retained-outcome/SP2 campaign")
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--family", choices=sorted(_FAMILIES))
    parser.add_argument("--output")
    parser.add_argument("--repo", default=BRIDGE.DEFAULT_REPO)
    parser.add_argument("--review-after-fresh-members", type=int)
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print(
            "finite-symmetry terminal campaign: UNRUN "
            "(explicit --run-real required)")
        return 0
    if not arguments.family or not arguments.output:
        parser.error("--family and --output are required with --run-real")
    print(CI.canonical_json(run_real(
        arguments.family, arguments.output, repo=arguments.repo,
        review_after_fresh_members=
            arguments.review_after_fresh_members)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
