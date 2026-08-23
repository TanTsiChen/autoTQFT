#!/usr/bin/env python3
"""Default-unrun, per-level resumable A1 5--13 dense/path differential.

The only reusable work item is one root-last COMPLETE level differential from
this exact campaign.  The completed construction family is an immutable input,
not a resume root.  Incomplete level directories are never imported, and a
completed differential result cannot be resumed.  Every serialized document
has zero scientific, qualification, activation, lifecycle, or product
authority.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Callable, Mapping

import jsonschema

import canonical_identity as CI
import symmetry_a1_level5_fusion_path_real_differential as DIFF
import symmetry_a1_levels_5_13_family_same_campaign_resume as FAMILY


CAMPAIGN_SCHEMA = (
    "symmetry-a1-levels-5-13-path-differential-campaign@v1-candidate")
RECEIPT_SCHEMA = (
    "symmetry-a1-levels-5-13-path-differential-member@v1-candidate")
RESULT_SCHEMA = (
    "symmetry-a1-levels-5-13-path-differential-result@v1-candidate")
COMPLETE_SCHEMA = (
    "symmetry-a1-levels-5-13-path-differential-complete@v1-candidate")
ATTEMPT_SCHEMA = (
    "symmetry-a1-levels-5-13-path-differential-attempt@v1-candidate")
FAILURE_SCHEMA = (
    "symmetry-a1-levels-5-13-path-differential-failure@v1-candidate")

FRESH_MODE = "FRESH_LEVEL_DIFFERENTIALS"
RESUME_MODE = "RESUMED_SAME_CAMPAIGN_COMPLETE_LEVELS"
LEVELS = tuple(range(5, 14))
EXPECTED_COUNTS = {
    level: dict(FAMILY.EXPECTED_COUNTS[level]) for level in LEVELS}

CAMPAIGN_FILE = "campaign.json"
MEMBERS_DIR = "members"
SCALAR_SPEC_FILE = "exact-scalar-spec.json"
RAW_STDOUT_FILE = "differential-stdout.raw.json"
STDERR_FILE = "differential-stderr.log"
DIFFERENTIAL_FILE = "differential.json"
MEMBER_COMPLETE_FILE = "COMPLETE.json"
ATTEMPT_FILE = "attempt.json"
FAILURE_FILE = "failure.json"
RESULT_FILE = "result.json"
ROOT_COMPLETE_FILE = "COMPLETE.json"

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent.resolve()
PROJECT = FAMILY.PROJECT.resolve()
DRIVER = (_HERE / "jl" /
          "symmetry_a1_fusion_path_verifier_candidate_differential.jl").resolve()
SCHEMA_PATH = (_HERE / "schemas" /
               "symmetry_a1_levels_5_13_fusion_path_same_campaign_"
               "differential_v1_candidate.schema.json").resolve()

_SOURCE_FILES = tuple(dict.fromkeys((
    "prototype/symmetry_a1_levels_5_13_fusion_path_same_campaign_"
    "differential.py",
    "prototype/schemas/"
    "symmetry_a1_levels_5_13_fusion_path_same_campaign_"
    "differential_v1_candidate.schema.json",
    *DIFF._SOURCE_FILES,
    *FAMILY._SOURCE_FILES,
)))
_MEMBER_ARTIFACTS = (
    SCALAR_SPEC_FILE, RAW_STDOUT_FILE, STDERR_FILE, DIFFERENTIAL_FILE)
_COMPLETE_MEMBER_COMPONENTS = frozenset(
    (*_MEMBER_ARTIFACTS, MEMBER_COMPLETE_FILE))
_INCOMPLETE_MEMBER_COMPONENTS = frozenset((
    *_MEMBER_ARTIFACTS, MEMBER_COMPLETE_FILE,
    "." + SCALAR_SPEC_FILE + ".incomplete",
    "." + RAW_STDOUT_FILE + ".incomplete",
    "." + DIFFERENTIAL_FILE + ".incomplete",
))
_FALSE_AUTHORITIES = (
    "differential_execution_authority",
    "path_differential_qualification_authority",
    "production_verifier_change_authority",
    "construction_execution_authority",
    "local_validity_authority",
    "family_parameter_coverage_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "own_canon_authority",
    "external_database_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "census_authority",
    "genesis_authority",
)


class A1Levels5Through13PathDifferentialRejected(RuntimeError):
    """The family dense/path differential crossed its exact boundary."""


class A1Levels5Through13PathDifferentialIncompatible(
        A1Levels5Through13PathDifferentialRejected):
    """The prior differential root is not the exact same campaign."""


def _reject(message: str) -> None:
    raise A1Levels5Through13PathDifferentialRejected(message)


def _incompatible(message: str) -> None:
    raise A1Levels5Through13PathDifferentialIncompatible(
        "RESUME_INCOMPATIBLE: " + message + "; start a new differential")


def _copy_exact(value: Any) -> Any:
    return _PRODUCTION_LOADS_EXACT_JSON(
        _PRODUCTION_CANONICAL_BYTES(value).decode("utf-8"))


def _document_id(prefix: str, domain: bytes, body: Mapping[str, Any]) -> str:
    return prefix + _PRODUCTION_SHA256(
        domain + _PRODUCTION_CANONICAL_BYTES(body))


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        schema = _PRODUCTION_LOADS_EXACT_JSON(
            _PRODUCTION_PATH_READ_TEXT(
                _PRODUCTION_SCHEMA_PATH, encoding="utf-8"))
        family_schema = _PRODUCTION_LOADS_EXACT_JSON(
            _PRODUCTION_PATH_READ_TEXT(
                _PRODUCTION_FAMILY_SCHEMA_PATH, encoding="utf-8"))
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(schema)
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(family_schema)
        registry = _PRODUCTION_REGISTRY().with_resource(
            family_schema["$id"],
            _PRODUCTION_RESOURCE_FROM_CONTENTS(family_schema))
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise A1Levels5Through13PathDifferentialRejected(
            "family differential schema is unavailable or invalid") from exc
    return _PRODUCTION_JSONSCHEMA_VALIDATOR(schema, registry=registry)


def _validate_schema(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise A1Levels5Through13PathDifferentialRejected(
            "family differential document fails its strict schema") from exc
    return exact


def _artifact_reference(path: Path) -> dict[str, Any]:
    byte_count, digest = _PRODUCTION_FILE_DIGEST(path)
    return {
        "relative_name": path.name,
        "byte_count": byte_count,
        "sha256": digest,
    }


def _extract_scalar_spec(primary: Path, level: int) -> dict[str, Any]:
    wrapper = _PRODUCTION_LOAD_JSON(primary, canonical=True)
    counts = _PRODUCTION_EXPECTED_COUNTS[level]
    coverage = wrapper.get("coverage")
    spec = wrapper.get("spec")
    if (
            wrapper.get("schema") != "symmetry-a1-s1-primary-output@v1" or
            wrapper.get("level") != level or
            coverage != {
                "emitted_all_nonunit_F_key_count":
                    counts["all_nonunit_F_key_count"],
                "emitted_all_nonunit_R_key_count":
                    counts["all_nonunit_R_key_count"],
                "fusion_nonzero_row_count":
                    counts["fusion_nonzero_row_count"],
                "required_all_nonunit_F_key_count":
                    counts["all_nonunit_F_key_count"],
                "required_all_nonunit_R_key_count":
                    counts["all_nonunit_R_key_count"],
            } or
            not isinstance(spec, Mapping) or
            spec.get("schema") != "spec@v3" or
            spec.get("indexing") != "scalar@v1" or
            spec.get("multiplicity_free") is not True or
            spec.get("unit") != "0" or
            spec.get("labels") != [str(value) for value in range(level + 1)] or
            not isinstance(spec.get("N"), list) or
            len(spec["N"]) != counts["fusion_nonzero_row_count"] or
            not isinstance(spec.get("F"), Mapping) or
            len(spec["F"]) != counts["all_nonunit_F_key_count"] or
            not isinstance(spec.get("R"), Mapping) or
            len(spec["R"]) != counts["all_nonunit_R_key_count"]):
        _reject("completed family primary is not the exact scalar A1 member")
    return _PRODUCTION_COPY_EXACT(spec)


def _positive_gate(document: Mapping[str, Any]) -> bool:
    return _PRODUCTION_POSITIVE_SUCCESS_GATE(
        document, _PRODUCTION_UPSTREAM_MODULAR_CLASS)


def _source_bindings(repo: Path, commit: str) -> list[dict[str, Any]]:
    return [
        _PRODUCTION_FILE_BINDING(repo, commit, relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]


def _upstream_member_bindings(
        upstream: Mapping[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for level in _PRODUCTION_LEVELS:
        path = upstream["canonical_primary_paths"][level]
        reference = _PRODUCTION_ARTIFACT_REFERENCE(path)
        scalar = _PRODUCTION_EXTRACT_SCALAR_SPEC(path, level)
        scalar_raw = _PRODUCTION_CANONICAL_BYTES(scalar) + b"\n"
        rows.append({
            "level": level,
            "categorical_rank": level + 1,
            **_PRODUCTION_EXPECTED_COUNTS[level],
            "relative_name": reference["relative_name"],
            "byte_count": reference["byte_count"],
            "sha256": reference["sha256"],
            "scalar_spec_byte_count": len(scalar_raw),
            "scalar_spec_sha256": _PRODUCTION_SHA256(scalar_raw),
        })
    return rows


def _campaign_document(
        *, commit: str, source_bindings: list[dict[str, Any]],
        public_runtime: Mapping[str, Any], upstream: Mapping[str, Any]
        ) -> dict[str, Any]:
    body = {
        "exact_commit": commit,
        "levels": list(_PRODUCTION_LEVELS),
        "upstream_family": {
            "campaign_id": upstream["campaign_id"],
            "complete_id": upstream["complete_id"],
            "canonical_primary_members":
                _PRODUCTION_UPSTREAM_MEMBER_BINDINGS(upstream),
            "public_durable_reopen_passed": True,
        },
        "execution_binding": {
            "source_files": _PRODUCTION_COPY_EXACT(source_bindings),
            "runtime": _PRODUCTION_COPY_EXACT(public_runtime),
        },
        "same_campaign_complete_level_resume_only": True,
        "resource_or_key_cap_applied": False,
        "timeout_applied": False,
        "serialized_authority": False,
    }
    return _PRODUCTION_VALIDATE_SCHEMA({
        "schema": _PRODUCTION_CAMPAIGN_SCHEMA,
        "campaign_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-levels-5-13-path-differential-campaign-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-path-differential-campaign@v1\0",
            body),
        "body": body,
    })


def _validate_campaign(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_VALIDATE_SCHEMA(document)
    body = exact["body"]
    expected_id = _PRODUCTION_DOCUMENT_ID(
        "symmetry-a1-levels-5-13-path-differential-campaign-sha256:",
        b"autoTQFT\0symmetry-a1-levels-5-13-path-differential-campaign@v1\0",
        body)
    if (
            exact["schema"] != _PRODUCTION_CAMPAIGN_SCHEMA or
            exact["campaign_id"] != expected_id or
            body["levels"] != list(_PRODUCTION_LEVELS) or
            [row["level"] for row in body["upstream_family"][
                "canonical_primary_members"]] != list(_PRODUCTION_LEVELS) or
            [row["relative_path"] for row in
             body["execution_binding"]["source_files"]] !=
                list(_PRODUCTION_SOURCE_FILES)):
        _reject("family differential campaign binding changed")
    return exact


def _prepare_context(
        *, repo: str | Path, expected_commit: str,
        family_output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    env = dict(
        _PRODUCTION_OS_ENVIRON if environment is None else environment)
    root, _ = _PRODUCTION_REQUIRE_COMMIT(repo, expected_commit)
    bindings = _PRODUCTION_SOURCE_BINDINGS(root, expected_commit)
    upstream = _PRODUCTION_REOPEN_FAMILY(
        repo=repo, expected_commit=expected_commit,
        output_dir=family_output_dir, environment=env)
    runtime = _PRODUCTION_RUNTIME_BINDING(env, root)
    runtime["_python_dependencies"] = (
        _PRODUCTION_PYTHON_DEPENDENCIES_BINDING())
    public_runtime = upstream["campaign"]["body"][
        "execution_binding"]["runtime"]
    runtime["_effective_julia"] = _PRODUCTION_COPY_EXACT(
        public_runtime["effective_julia"])
    if _PRODUCTION_PUBLIC_RUNTIME(runtime) != public_runtime:
        _reject("family differential runtime differs from construction")
    campaign = _PRODUCTION_CAMPAIGN_DOCUMENT(
        commit=expected_commit, source_bindings=bindings,
        public_runtime=public_runtime, upstream=upstream)
    return {
        "repo_argument": repo,
        "root": root,
        "expected_commit": expected_commit,
        "family_output_argument": family_output_dir,
        "environment": env,
        "source_bindings": bindings,
        "runtime": runtime,
        "upstream": upstream,
        "campaign": campaign,
    }


def _finish_context(context: Mapping[str, Any]) -> None:
    root, _ = _PRODUCTION_REQUIRE_COMMIT(
        context["repo_argument"], context["expected_commit"])
    if (
            root != context["root"] or
            _PRODUCTION_SOURCE_BINDINGS(
                root, context["expected_commit"]) !=
                    context["source_bindings"]):
        _reject("family differential source closure changed")
    upstream = _PRODUCTION_REOPEN_FAMILY(
        repo=context["repo_argument"],
        expected_commit=context["expected_commit"],
        output_dir=context["family_output_argument"],
        environment=context["environment"])
    if (
            upstream["campaign_id"] != context["upstream"]["campaign_id"] or
            upstream["complete_id"] != context["upstream"]["complete_id"] or
            _PRODUCTION_UPSTREAM_MEMBER_BINDINGS(upstream) !=
                _PRODUCTION_UPSTREAM_MEMBER_BINDINGS(context["upstream"])):
        _reject("completed construction family changed during differential")


def _attempt_document(
        *, campaign_id: str, mode: str, stage: str) -> dict[str, Any]:
    return _PRODUCTION_VALIDATE_SCHEMA({
        "schema": _PRODUCTION_ATTEMPT_SCHEMA,
        "campaign_id": campaign_id,
        "mode": mode,
        "stage": stage,
        "final_result_published": False,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
    })


def _failure_document(
        *, campaign_id: str, mode: str, stage: str,
        error: BaseException) -> dict[str, Any]:
    return _PRODUCTION_VALIDATE_SCHEMA({
        "schema": _PRODUCTION_FAILURE_SCHEMA,
        "campaign_id": campaign_id,
        "mode": mode,
        "stage": stage,
        "error_class": type(error).__name__,
        "error_message": (
            "family dense/path differential stage failed; "
            "inspect retained local diagnostics"),
        "disposition": "INCOMPLETE_OPERATIONAL",
        "partial_files_retained": True,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
    })


def _validate_operational(
        document: Mapping[str, Any], *, campaign_id: str,
        allowed_schemas: tuple[str, ...]) -> dict[str, Any]:
    exact = _PRODUCTION_VALIDATE_SCHEMA(document)
    if (
            exact["schema"] not in allowed_schemas or
            exact["campaign_id"] != campaign_id or
            exact["scientific_authority"] is not False or
            exact["execution_authority"] is not False or
            exact["resume_authority"] is not False):
        _reject("family differential operational envelope changed")
    return exact


def _receipt_document(
        *, campaign_id: str, level: int, member: Path,
        upstream_reference: Mapping[str, Any],
        telemetry: Mapping[str, Any]) -> dict[str, Any]:
    artifacts = {
        name: _PRODUCTION_ARTIFACT_REFERENCE(member / name)
        for name in _PRODUCTION_MEMBER_ARTIFACTS
    }
    body = {
        "campaign_id": campaign_id,
        "level": level,
        "ordinal": level - _PRODUCTION_LEVELS[0],
        "categorical_rank": level + 1,
        **_PRODUCTION_EXPECTED_COUNTS[level],
        "upstream_primary": _PRODUCTION_COPY_EXACT(upstream_reference),
        "artifacts": artifacts,
        "execution": {
            "differential_worker_process_count": 1,
            "dense_full_verifier_invocation_count": 1,
            "path_candidate_invocation_count": 1,
            "exact_equality_observed": True,
            "positive_success_gate_passed": True,
            "candidate_activated": False,
            "resource_or_key_cap_applied": False,
            "timeout_applied": False,
        },
        "telemetry": _PRODUCTION_COPY_EXACT(telemetry),
        "authority_boundaries": {
            field: False for field in _PRODUCTION_FALSE_AUTHORITIES},
    }
    return _PRODUCTION_VALIDATE_SCHEMA({
        "schema": _PRODUCTION_RECEIPT_SCHEMA,
        "receipt_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-levels-5-13-path-differential-member-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-path-differential-member@v1\0",
            body),
        "body": body,
    })


def _run_member(
        *, members_root: Path, campaign: Mapping[str, Any], level: int,
        upstream_primary: Path, runtime: Mapping[str, Any]
        ) -> dict[str, Any]:
    member = members_root / ("level-%04d" % level)
    _PRODUCTION_PATH_MKDIR(member, mode=0o700)
    _PRODUCTION_FSYNC_DIRECTORY(members_root)
    scalar_spec = _PRODUCTION_EXTRACT_SCALAR_SPEC(upstream_primary, level)
    scalar_path = member / _PRODUCTION_SCALAR_SPEC_FILE
    _PRODUCTION_ATOMIC_JSON(scalar_path, scalar_spec)
    upstream_reference = _PRODUCTION_ARTIFACT_REFERENCE(upstream_primary)
    expected = next(
        row for row in campaign["body"]["upstream_family"][
            "canonical_primary_members"] if row["level"] == level)
    if (
            upstream_reference["byte_count"] != expected["byte_count"] or
            upstream_reference["sha256"] != expected["sha256"] or
            _PRODUCTION_ARTIFACT_REFERENCE(scalar_path) != {
                "relative_name": _PRODUCTION_SCALAR_SPEC_FILE,
                "byte_count": expected["scalar_spec_byte_count"],
                "sha256": expected["scalar_spec_sha256"],
            }):
        _reject("family differential upstream primary changed")

    stdout_path = member / _PRODUCTION_RAW_STDOUT_FILE
    stderr_path = member / _PRODUCTION_STDERR_FILE
    command = [
        runtime["_julia_locator"], "--startup-file=no", "--history-file=no",
        "--project=" + str(_PRODUCTION_PROJECT), str(_PRODUCTION_DRIVER),
        str(level), str(scalar_path),
    ]
    telemetry = _PRODUCTION_RUN_WORKER(
        command, stdout_path, stderr_path,
        runtime["_scientific_environment"])
    raw = _PRODUCTION_LOAD_JSON(stdout_path, canonical=False)
    differential = _PRODUCTION_VALIDATE_CANDIDATE(raw)
    if differential["level"] != level:
        _reject("dense/path worker returned a different A1 level")
    _PRODUCTION_ATOMIC_JSON(
        member / _PRODUCTION_DIFFERENTIAL_FILE, differential)
    if telemetry["returncode"] != 0 or not _PRODUCTION_POSITIVE_GATE(
            differential):
        _reject("dense/path level differential was not exact full-positive")
    for name in _PRODUCTION_MEMBER_ARTIFACTS:
        _PRODUCTION_SYNC_REGULAR_FILE(member / name)
    _PRODUCTION_FSYNC_DIRECTORY(member)
    receipt = _PRODUCTION_RECEIPT_DOCUMENT(
        campaign_id=campaign["campaign_id"], level=level, member=member,
        upstream_reference=upstream_reference, telemetry=telemetry)
    _PRODUCTION_ATOMIC_JSON(
        member / _PRODUCTION_MEMBER_COMPLETE_FILE, receipt)
    return receipt


def _validate_receipt(
        *, member: Path, campaign: Mapping[str, Any], level: int
        ) -> dict[str, Any]:
    if set(_PRODUCTION_OS_LISTDIR(member)) != (
            _PRODUCTION_COMPLETE_MEMBER_COMPONENTS):
        _reject("completed differential member topology changed")
    paths = {
        name: _PRODUCTION_REQUIRE_CONTAINED_FILE(
            member, name, "completed differential member component")
        for name in _PRODUCTION_COMPLETE_MEMBER_COMPONENTS
    }
    receipt = _PRODUCTION_VALIDATE_SCHEMA(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_MEMBER_COMPLETE_FILE], canonical=True))
    body = receipt["body"]
    expected_id = _PRODUCTION_DOCUMENT_ID(
        "symmetry-a1-levels-5-13-path-differential-member-sha256:",
        b"autoTQFT\0symmetry-a1-levels-5-13-path-differential-member@v1\0",
        body)
    expected_upstream = next(
        row for row in campaign["body"]["upstream_family"][
            "canonical_primary_members"] if row["level"] == level)
    if (
            receipt["schema"] != _PRODUCTION_RECEIPT_SCHEMA or
            receipt["receipt_id"] != expected_id or
            body["campaign_id"] != campaign["campaign_id"] or
            body["level"] != level or
            body["ordinal"] != level - _PRODUCTION_LEVELS[0] or
            body["categorical_rank"] != level + 1 or
            any(body[key] != value for key, value in
                _PRODUCTION_EXPECTED_COUNTS[level].items()) or
            body["upstream_primary"]["byte_count"] !=
                expected_upstream["byte_count"] or
            body["upstream_primary"]["sha256"] !=
                expected_upstream["sha256"] or
            any(body["authority_boundaries"].values())):
        _reject("completed differential member receipt changed")
    for name in _PRODUCTION_MEMBER_ARTIFACTS:
        if _PRODUCTION_ARTIFACT_REFERENCE(paths[name]) != (
                body["artifacts"][name]):
            _reject("completed differential member artifact changed")
    scalar = _PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_SCALAR_SPEC_FILE], canonical=True)
    if (
            scalar.get("schema") != "spec@v3" or
            body["artifacts"][_PRODUCTION_SCALAR_SPEC_FILE] != {
                "relative_name": _PRODUCTION_SCALAR_SPEC_FILE,
                "byte_count": expected_upstream["scalar_spec_byte_count"],
                "sha256": expected_upstream["scalar_spec_sha256"],
            }):
        _reject("completed differential scalar transport changed")
    raw = _PRODUCTION_VALIDATE_CANDIDATE(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_RAW_STDOUT_FILE], canonical=False))
    canonical = _PRODUCTION_VALIDATE_CANDIDATE(_PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_DIFFERENTIAL_FILE], canonical=True))
    if (
            raw != canonical or canonical["level"] != level or
            not _PRODUCTION_POSITIVE_GATE(canonical) or
            body["execution"]["positive_success_gate_passed"] is not True):
        _reject("completed differential scientific observation changed")
    return receipt


def _validate_incomplete_member(member: Path) -> None:
    names = set(_PRODUCTION_OS_LISTDIR(member))
    if not names.issubset(_PRODUCTION_INCOMPLETE_MEMBER_COMPONENTS):
        _reject("incomplete differential member has an extra component")
    for name in names:
        _PRODUCTION_REQUIRE_CONTAINED_FILE(
            member, name, "incomplete differential member component")


def _copy_bound_file(
        source: Path, destination: Path,
        reference: Mapping[str, Any]) -> None:
    _PRODUCTION_COPY_EXACT_FILE(source, destination, reference)


def _import_member(
        *, source: Path, destination_root: Path,
        receipt: Mapping[str, Any]) -> None:
    level = receipt["body"]["level"]
    destination = destination_root / ("level-%04d" % level)
    _PRODUCTION_PATH_MKDIR(destination, mode=0o700)
    _PRODUCTION_FSYNC_DIRECTORY(destination_root)
    for name in _PRODUCTION_MEMBER_ARTIFACTS:
        _PRODUCTION_COPY_BOUND_FILE(
            source / name, destination / name,
            receipt["body"]["artifacts"][name])
    receipt_raw = _PRODUCTION_CANONICAL_BYTES(receipt) + b"\n"
    _PRODUCTION_COPY_BOUND_FILE(
        source / _PRODUCTION_MEMBER_COMPLETE_FILE,
        destination / _PRODUCTION_MEMBER_COMPLETE_FILE,
        {"byte_count": len(receipt_raw),
         "sha256": _PRODUCTION_SHA256(receipt_raw)})
    _PRODUCTION_FSYNC_DIRECTORY(destination)


def _scan_prior_exact(
        prior: Path, campaign: Mapping[str, Any]
        ) -> dict[int, tuple[Path, dict[str, Any]]]:
    entries = set(_PRODUCTION_OS_LISTDIR(prior))
    required = {
        _PRODUCTION_CAMPAIGN_FILE, _PRODUCTION_MEMBERS_DIR,
        _PRODUCTION_ATTEMPT_FILE}
    if entries.intersection({
            _PRODUCTION_RESULT_FILE, _PRODUCTION_ROOT_COMPLETE_FILE}):
        _incompatible("prior differential already entered final publication")
    if (
            not required.issubset(entries) or
            not entries.issubset(required | {_PRODUCTION_FAILURE_FILE})):
        _incompatible("prior differential root topology changed")
    stored = _PRODUCTION_VALIDATE_CAMPAIGN(_PRODUCTION_LOAD_JSON(
        _PRODUCTION_REQUIRE_CONTAINED_FILE(
            prior, _PRODUCTION_CAMPAIGN_FILE, "prior differential campaign"),
        canonical=True))
    if stored != campaign:
        _incompatible("prior differential campaign binding drifted")
    attempt = _PRODUCTION_LOAD_JSON(
        _PRODUCTION_REQUIRE_CONTAINED_FILE(
            prior, _PRODUCTION_ATTEMPT_FILE, "prior differential attempt"),
        canonical=True)
    _PRODUCTION_VALIDATE_OPERATIONAL(
        attempt, campaign_id=campaign["campaign_id"],
        allowed_schemas=(_PRODUCTION_ATTEMPT_SCHEMA,))
    if _PRODUCTION_FAILURE_FILE in entries:
        failure = _PRODUCTION_LOAD_JSON(
            _PRODUCTION_REQUIRE_CONTAINED_FILE(
                prior, _PRODUCTION_FAILURE_FILE,
                "prior differential failure"), canonical=True)
        _PRODUCTION_VALIDATE_OPERATIONAL(
            failure, campaign_id=campaign["campaign_id"],
            allowed_schemas=(_PRODUCTION_FAILURE_SCHEMA,))
    members = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
        prior, _PRODUCTION_MEMBERS_DIR, "prior differential member root")
    names = set(_PRODUCTION_OS_LISTDIR(members))
    expected = {"level-%04d" % level for level in _PRODUCTION_LEVELS}
    if not names.issubset(expected):
        _incompatible("prior differential member denominator changed")
    completed = {}
    try:
        for name in sorted(names):
            level = int(name.removeprefix("level-"))
            member = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
                members, name, "prior differential member")
            if _PRODUCTION_OS_PATH_LEXISTS(
                    member / _PRODUCTION_MEMBER_COMPLETE_FILE):
                completed[level] = (
                    member,
                    _PRODUCTION_VALIDATE_RECEIPT(
                        member=member, campaign=campaign, level=level))
            else:
                _PRODUCTION_VALIDATE_INCOMPLETE_MEMBER(member)
        return completed
    except A1Levels5Through13PathDifferentialRejected as exc:
        _incompatible("prior differential member validation failed: %s" % exc)
    raise AssertionError("unreachable")


def _scan_prior(
        prior: Path, campaign: Mapping[str, Any]
        ) -> dict[int, tuple[Path, dict[str, Any]]]:
    try:
        return _PRODUCTION_SCAN_PRIOR_EXACT(prior, campaign)
    except A1Levels5Through13PathDifferentialIncompatible:
        raise
    except Exception as exc:
        _incompatible("prior differential validation failed: %s" % exc)
    raise AssertionError("unreachable")


def _result_document(
        *, campaign: Mapping[str, Any],
        receipts: Mapping[int, Mapping[str, Any]],
        reused_levels: set[int]) -> dict[str, Any]:
    members = [{
        "level": level,
        "ordinal": level - _PRODUCTION_LEVELS[0],
        "origin": ("REUSED_COMPLETE" if level in reused_levels
                   else "EXECUTED_CURRENT"),
        "receipt_id": receipts[level]["receipt_id"],
    } for level in _PRODUCTION_LEVELS]
    current = len(_PRODUCTION_LEVELS) - len(reused_levels)
    effective_mode = (
        _PRODUCTION_RESUME_MODE if reused_levels else _PRODUCTION_FRESH_MODE)
    return _PRODUCTION_VALIDATE_SCHEMA({
        "schema": _PRODUCTION_RESULT_SCHEMA,
        "campaign_id": campaign["campaign_id"],
        "mode": effective_mode,
        "exact_commit": campaign["body"]["exact_commit"],
        "upstream_family_campaign_id": campaign["body"][
            "upstream_family"]["campaign_id"],
        "upstream_family_complete_id": campaign["body"][
            "upstream_family"]["complete_id"],
        "levels": list(_PRODUCTION_LEVELS),
        "members": members,
        "execution": {
            "accepted_complete_level_count": len(_PRODUCTION_LEVELS),
            "reused_complete_level_count": len(reused_levels),
            "current_differential_worker_count": current,
            "accepted_dense_full_verifier_count": len(_PRODUCTION_LEVELS),
            "accepted_path_candidate_count": len(_PRODUCTION_LEVELS),
            "all_exact_equal_and_full_positive": True,
            "candidate_activated": False,
            "same_campaign_complete_level_resume_only": True,
            "incomplete_level_reuse_count": 0,
            "resource_or_key_cap_applied": False,
            "timeout_applied": False,
        },
        "authority_boundaries": {
            field: False for field in _PRODUCTION_FALSE_AUTHORITIES},
    })


def _complete_document(
        *, campaign_id: str, result_path: Path,
        receipts: Mapping[int, Mapping[str, Any]]) -> dict[str, Any]:
    body = {
        "campaign_id": campaign_id,
        "result": _PRODUCTION_ARTIFACT_REFERENCE(result_path),
        "ordered_member_receipt_ids": [
            receipts[level]["receipt_id"] for level in _PRODUCTION_LEVELS],
        "complete_level_count": len(_PRODUCTION_LEVELS),
        "root_complete_published_last": True,
        "scientific_authority": False,
        "execution_authority": False,
        "resume_authority": False,
    }
    return _PRODUCTION_VALIDATE_SCHEMA({
        "schema": _PRODUCTION_COMPLETE_SCHEMA,
        "complete_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-levels-5-13-path-differential-complete-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-path-differential-complete@v1\0",
            body),
        "body": body,
    })


def _initialize_output(
        output: Path, campaign: Mapping[str, Any], mode: str) -> Path:
    _PRODUCTION_PATH_MKDIR(output, mode=0o700)
    _PRODUCTION_FSYNC_DIRECTORY(output.parent)
    _PRODUCTION_ATOMIC_JSON(
        output / _PRODUCTION_CAMPAIGN_FILE, campaign)
    members = output / _PRODUCTION_MEMBERS_DIR
    _PRODUCTION_PATH_MKDIR(members, mode=0o700)
    _PRODUCTION_FSYNC_DIRECTORY(output)
    _PRODUCTION_ATOMIC_JSON(
        output / _PRODUCTION_ATTEMPT_FILE,
        _PRODUCTION_ATTEMPT_DOCUMENT(
            campaign_id=campaign["campaign_id"], mode=mode,
            stage="OUTPUT_CREATED"))
    return members


def _run_prepared(
        *, context: Mapping[str, Any], output: Path,
        prior: Path | None = None,
        member_runner: Callable[..., dict[str, Any]] | None = None,
        finish_check: Callable[[Mapping[str, Any]], None] | None = None
        ) -> dict[str, Any]:
    campaign = _PRODUCTION_VALIDATE_CAMPAIGN(context["campaign"])
    mode = _PRODUCTION_FRESH_MODE if prior is None else _PRODUCTION_RESUME_MODE
    completed = {} if prior is None else _PRODUCTION_SCAN_PRIOR(
        prior, campaign)
    runner = _PRODUCTION_RUN_MEMBER if member_runner is None else member_runner
    finisher = _PRODUCTION_FINISH_CONTEXT if finish_check is None else finish_check
    members = _PRODUCTION_INITIALIZE_OUTPUT(output, campaign, mode)
    receipts = {}
    reused = set(completed)
    stage = "OUTPUT_CREATED"
    try:
        for level in _PRODUCTION_LEVELS:
            if level in completed:
                source, receipt = completed[level]
                _PRODUCTION_IMPORT_MEMBER(
                    source=source, destination_root=members, receipt=receipt)
                receipts[level] = receipt
                stage = "LEVEL_%04d_IMPORTED_COMPLETE" % level
            else:
                stage = "LEVEL_%04d_RUNNING" % level
                receipts[level] = runner(
                    members_root=members, campaign=campaign, level=level,
                    upstream_primary=context["upstream"][
                        "canonical_primary_paths"][level],
                    runtime=context["runtime"])
                stage = "LEVEL_%04d_COMPLETE" % level
            reopened_receipt = _PRODUCTION_VALIDATE_RECEIPT(
                member=members / ("level-%04d" % level),
                campaign=campaign, level=level)
            if reopened_receipt != receipts[level]:
                _reject("persisted differential member receipt changed")
            receipts[level] = reopened_receipt
            _PRODUCTION_ATOMIC_JSON(
                output / _PRODUCTION_ATTEMPT_FILE,
                _PRODUCTION_ATTEMPT_DOCUMENT(
                    campaign_id=campaign["campaign_id"], mode=mode,
                    stage=stage))
        finisher(context)
        stage = "FINALIZING_EXACT_9_OF_9"
        effective_mode = (
            _PRODUCTION_RESUME_MODE if reused else _PRODUCTION_FRESH_MODE)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                campaign_id=campaign["campaign_id"], mode=effective_mode,
                stage=stage))
        result = _PRODUCTION_RESULT_DOCUMENT(
            campaign=campaign, receipts=receipts,
            reused_levels=reused)
        result_path = output / _PRODUCTION_RESULT_FILE
        _PRODUCTION_ATOMIC_JSON(result_path, result)
        complete = _PRODUCTION_COMPLETE_DOCUMENT(
            campaign_id=campaign["campaign_id"], result_path=result_path,
            receipts=receipts)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ROOT_COMPLETE_FILE, complete)
        return result
    except BaseException as exc:
        try:
            _PRODUCTION_ATOMIC_JSON(
                output / _PRODUCTION_FAILURE_FILE,
                _PRODUCTION_FAILURE_DOCUMENT(
                    campaign_id=campaign["campaign_id"], mode=mode,
                    stage=stage, error=exc))
        except Exception:
            pass
        raise


def _reopen_completed_prepared(
        *, context: Mapping[str, Any], output: Path,
        finish_check: Callable[[Mapping[str, Any]], None]
        ) -> dict[str, Any]:
    campaign = _PRODUCTION_VALIDATE_CAMPAIGN(context["campaign"])
    expected_root = {
        _PRODUCTION_CAMPAIGN_FILE, _PRODUCTION_MEMBERS_DIR,
        _PRODUCTION_ATTEMPT_FILE, _PRODUCTION_RESULT_FILE,
        _PRODUCTION_ROOT_COMPLETE_FILE}
    if set(_PRODUCTION_OS_LISTDIR(output)) != expected_root:
        _reject("completed differential root topology changed")
    stored_campaign = _PRODUCTION_VALIDATE_CAMPAIGN(_PRODUCTION_LOAD_JSON(
        _PRODUCTION_REQUIRE_CONTAINED_FILE(
            output, _PRODUCTION_CAMPAIGN_FILE, "completed campaign"),
        canonical=True))
    if stored_campaign != campaign:
        _reject("completed differential campaign changed")
    members = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
        output, _PRODUCTION_MEMBERS_DIR, "completed member root")
    if set(_PRODUCTION_OS_LISTDIR(members)) != {
            "level-%04d" % level for level in _PRODUCTION_LEVELS}:
        _reject("completed differential member denominator changed")
    receipts = {}
    for level in _PRODUCTION_LEVELS:
        member = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
            members, "level-%04d" % level, "completed member")
        receipts[level] = _PRODUCTION_VALIDATE_RECEIPT(
            member=member, campaign=campaign, level=level)
    result_path = _PRODUCTION_REQUIRE_CONTAINED_FILE(
        output, _PRODUCTION_RESULT_FILE, "completed result")
    result = _PRODUCTION_VALIDATE_SCHEMA(_PRODUCTION_LOAD_JSON(
        result_path, canonical=True))
    reused = {
        row["level"] for row in result["members"]
        if row["origin"] == "REUSED_COMPLETE"}
    if result != _PRODUCTION_RESULT_DOCUMENT(
            campaign=campaign, receipts=receipts,
            reused_levels=reused):
        _reject("completed differential result join changed")
    complete = _PRODUCTION_VALIDATE_SCHEMA(_PRODUCTION_LOAD_JSON(
        _PRODUCTION_REQUIRE_CONTAINED_FILE(
            output, _PRODUCTION_ROOT_COMPLETE_FILE, "completed root"),
        canonical=True))
    if complete != _PRODUCTION_COMPLETE_DOCUMENT(
            campaign_id=campaign["campaign_id"], result_path=result_path,
            receipts=receipts):
        _reject("completed differential root join changed")
    attempt = _PRODUCTION_VALIDATE_OPERATIONAL(
        _PRODUCTION_LOAD_JSON(
            _PRODUCTION_REQUIRE_CONTAINED_FILE(
                output, _PRODUCTION_ATTEMPT_FILE, "completed attempt"),
            canonical=True),
        campaign_id=campaign["campaign_id"],
        allowed_schemas=(_PRODUCTION_ATTEMPT_SCHEMA,))
    if attempt != _PRODUCTION_ATTEMPT_DOCUMENT(
            campaign_id=campaign["campaign_id"], mode=result["mode"],
            stage="FINALIZING_EXACT_9_OF_9"):
        _reject("completed differential final attempt changed")
    finish_check(context)
    return {
        "campaign_id": campaign["campaign_id"],
        "complete_id": complete["complete_id"],
        "result": _PRODUCTION_COPY_EXACT(result),
        "public_durable_reopen_passed": True,
        "candidate_activated": False,
        "scientific_authority": False,
        "release_authority": False,
    }


def execute_real(
        *, repo: str | Path, expected_commit: str,
        family_output_dir: str | Path, output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit,
        family_output_dir=family_output_dir, environment=environment)
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(output_dir, context["root"])
    _PRODUCTION_REQUIRE_DISJOINT(
        output, context["upstream"]["canonical_primary_paths"][5].parents[2],
        context["runtime"])
    result = _PRODUCTION_RUN_PREPARED(context=context, output=output)
    reopened = reopen_completed_differential(
        repo=repo, expected_commit=expected_commit,
        family_output_dir=family_output_dir, output_dir=output,
        environment=environment)
    if reopened["result"] != result:
        _reject("fresh differential public durable reopen changed")
    return result


def resume_real(
        *, repo: str | Path, expected_commit: str,
        family_output_dir: str | Path, prior_output_dir: str | Path,
        output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit,
        family_output_dir=family_output_dir, environment=environment)
    prior = _PRODUCTION_REQUIRE_EXISTING_OUTPUT(
        prior_output_dir, context["root"])
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(output_dir, context["root"])
    _PRODUCTION_REQUIRE_DISJOINT(output, prior, context["runtime"])
    _PRODUCTION_REQUIRE_DISJOINT(
        output, context["upstream"]["canonical_primary_paths"][5].parents[2],
        context["runtime"])
    result = _PRODUCTION_RUN_PREPARED(
        context=context, output=output, prior=prior)
    reopened = reopen_completed_differential(
        repo=repo, expected_commit=expected_commit,
        family_output_dir=family_output_dir, output_dir=output,
        environment=environment)
    if reopened["result"] != result:
        _reject("resumed differential public durable reopen changed")
    return result


def reopen_completed_differential(
        *, repo: str | Path, expected_commit: str,
        family_output_dir: str | Path, output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit,
        family_output_dir=family_output_dir, environment=environment)
    output = _PRODUCTION_REQUIRE_EXISTING_OUTPUT(
        output_dir, context["root"])
    return _PRODUCTION_REOPEN_COMPLETED_PREPARED(
        context=context, output=output,
        finish_check=_PRODUCTION_FINISH_CONTEXT)


def _argument_parser() -> argparse.ArgumentParser:
    parser = _PRODUCTION_ARGUMENT_PARSER_CLASS(
        description="default-unrun A1 levels5-13 dense/path differential")
    parser.add_argument(
        "--run-real-a1-levels-5-13-path-differential",
        action="store_true")
    parser.add_argument("--repo", default=str(_PRODUCTION_REPOSITORY))
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--family-output-dir", required=True)
    parser.add_argument("--output-dir", required=True)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("run")
    resume = modes.add_parser("resume")
    resume.add_argument("--prior-output-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = _PRODUCTION_ARGUMENT_PARSER().parse_args(argv)
    if not arguments.run_real_a1_levels_5_13_path_differential:
        _PRODUCTION_ARGUMENT_PARSER().error(
            "real family path differential is default-unrun")
    common = {
        "repo": arguments.repo,
        "expected_commit": arguments.expected_commit,
        "family_output_dir": arguments.family_output_dir,
        "output_dir": arguments.output_dir,
    }
    if arguments.mode == "run":
        result = _PRODUCTION_EXECUTE_REAL(**common)
    else:
        result = _PRODUCTION_RESUME_REAL(
            **common, prior_output_dir=arguments.prior_output_dir)
    print(
        "symmetry_a1_levels_5_13_path_differential=PASS "
        "levels=9 reused=%d current=%d candidate_activated=false "
        "authority=false" % (
            result["execution"]["reused_complete_level_count"],
            result["execution"]["current_differential_worker_count"]))
    return 0


_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_REGISTRY = DIFF._PRODUCTION_REGISTRY
_PRODUCTION_RESOURCE_FROM_CONTENTS = DIFF._PRODUCTION_RESOURCE_FROM_CONTENTS
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_DOCUMENT_ID = _document_id
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_SCHEMA = _validate_schema
_PRODUCTION_ARTIFACT_REFERENCE = _artifact_reference
_PRODUCTION_EXTRACT_SCALAR_SPEC = _extract_scalar_spec
_PRODUCTION_POSITIVE_GATE = _positive_gate
_PRODUCTION_SOURCE_BINDINGS = _source_bindings
_PRODUCTION_UPSTREAM_MEMBER_BINDINGS = _upstream_member_bindings
_PRODUCTION_CAMPAIGN_DOCUMENT = _campaign_document
_PRODUCTION_VALIDATE_CAMPAIGN = _validate_campaign
_PRODUCTION_PREPARE_CONTEXT = _prepare_context
_PRODUCTION_FINISH_CONTEXT = _finish_context
_PRODUCTION_ATTEMPT_DOCUMENT = _attempt_document
_PRODUCTION_FAILURE_DOCUMENT = _failure_document
_PRODUCTION_VALIDATE_OPERATIONAL = _validate_operational
_PRODUCTION_RECEIPT_DOCUMENT = _receipt_document
_PRODUCTION_RUN_MEMBER = _run_member
_PRODUCTION_VALIDATE_RECEIPT = _validate_receipt
_PRODUCTION_VALIDATE_INCOMPLETE_MEMBER = _validate_incomplete_member
_PRODUCTION_COPY_BOUND_FILE = _copy_bound_file
_PRODUCTION_IMPORT_MEMBER = _import_member
_PRODUCTION_SCAN_PRIOR_EXACT = _scan_prior_exact
_PRODUCTION_SCAN_PRIOR = _scan_prior
_PRODUCTION_RESULT_DOCUMENT = _result_document
_PRODUCTION_COMPLETE_DOCUMENT = _complete_document
_PRODUCTION_INITIALIZE_OUTPUT = _initialize_output
_PRODUCTION_RUN_PREPARED = _run_prepared
_PRODUCTION_REOPEN_COMPLETED_PREPARED = _reopen_completed_prepared
_PRODUCTION_ARGUMENT_PARSER = _argument_parser
_PRODUCTION_ARGUMENT_PARSER_CLASS = argparse.ArgumentParser

_PRODUCTION_SHA256 = FAMILY._PRODUCTION_SHA256
_PRODUCTION_FILE_DIGEST = FAMILY._PRODUCTION_FILE_DIGEST
_PRODUCTION_FSYNC_DIRECTORY = FAMILY._PRODUCTION_FSYNC_DIRECTORY
_PRODUCTION_ATOMIC_JSON = FAMILY._PRODUCTION_ATOMIC_JSON
_PRODUCTION_SYNC_REGULAR_FILE = FAMILY._PRODUCTION_SYNC_REGULAR_FILE
_PRODUCTION_LOAD_JSON = FAMILY._PRODUCTION_LOAD_JSON
_PRODUCTION_REQUIRE_CONTAINED_DIRECTORY = (
    FAMILY._PRODUCTION_REQUIRE_CONTAINED_DIRECTORY)
_PRODUCTION_REQUIRE_CONTAINED_FILE = FAMILY._PRODUCTION_REQUIRE_CONTAINED_FILE
_PRODUCTION_FILE_BINDING = FAMILY._PRODUCTION_FILE_BINDING
_PRODUCTION_REQUIRE_COMMIT = FAMILY._PRODUCTION_REQUIRE_COMMIT
_PRODUCTION_RUNTIME_BINDING = FAMILY._PRODUCTION_RUNTIME_BINDING
_PRODUCTION_PYTHON_DEPENDENCIES_BINDING = (
    FAMILY._PRODUCTION_PYTHON_DEPENDENCIES_BINDING)
_PRODUCTION_PUBLIC_RUNTIME = FAMILY._PRODUCTION_PUBLIC_RUNTIME
_PRODUCTION_REQUIRE_FRESH_OUTPUT = FAMILY._PRODUCTION_REQUIRE_FRESH_OUTPUT
_PRODUCTION_REQUIRE_EXISTING_OUTPUT = FAMILY._PRODUCTION_REQUIRE_EXISTING_OUTPUT
_PRODUCTION_REQUIRE_DISJOINT = FAMILY._PRODUCTION_REQUIRE_DISJOINT
_PRODUCTION_COPY_EXACT_FILE = FAMILY._PRODUCTION_COPY_BOUND_FILE
_PRODUCTION_PATH_MKDIR = FAMILY._PRODUCTION_PATH_MKDIR
_PRODUCTION_OS_LISTDIR = FAMILY._PRODUCTION_OS_LISTDIR
_PRODUCTION_OS_PATH_LEXISTS = FAMILY._PRODUCTION_OS_PATH_LEXISTS
_PRODUCTION_OS_ENVIRON = FAMILY._PRODUCTION_OS_ENVIRON
_PRODUCTION_PATH_READ_TEXT = Path.read_text
_PRODUCTION_REOPEN_FAMILY = FAMILY.reopen_completed_family

_PRODUCTION_RUN_WORKER = DIFF._PRODUCTION_RUN_WORKER
_PRODUCTION_VALIDATE_CANDIDATE = DIFF._PRODUCTION_VALIDATE_CANDIDATE
_PRODUCTION_POSITIVE_SUCCESS_GATE = DIFF._PRODUCTION_POSITIVE_SUCCESS_GATE
_PRODUCTION_UPSTREAM_MODULAR_CLASS = DIFF.UPSTREAM_MODULAR_CLASS

_PRODUCTION_REPOSITORY = REPO
_PRODUCTION_PROJECT = PROJECT
_PRODUCTION_DRIVER = DRIVER
_PRODUCTION_SCHEMA_PATH = SCHEMA_PATH
_PRODUCTION_FAMILY_SCHEMA_PATH = FAMILY.SCHEMA_PATH.resolve()
_PRODUCTION_SOURCE_FILES = _SOURCE_FILES
_PRODUCTION_LEVELS = LEVELS
_PRODUCTION_EXPECTED_COUNTS = EXPECTED_COUNTS
_PRODUCTION_FALSE_AUTHORITIES = _FALSE_AUTHORITIES
_PRODUCTION_MEMBER_ARTIFACTS = _MEMBER_ARTIFACTS
_PRODUCTION_COMPLETE_MEMBER_COMPONENTS = _COMPLETE_MEMBER_COMPONENTS
_PRODUCTION_INCOMPLETE_MEMBER_COMPONENTS = _INCOMPLETE_MEMBER_COMPONENTS
_PRODUCTION_CAMPAIGN_SCHEMA = CAMPAIGN_SCHEMA
_PRODUCTION_RECEIPT_SCHEMA = RECEIPT_SCHEMA
_PRODUCTION_RESULT_SCHEMA = RESULT_SCHEMA
_PRODUCTION_COMPLETE_SCHEMA = COMPLETE_SCHEMA
_PRODUCTION_ATTEMPT_SCHEMA = ATTEMPT_SCHEMA
_PRODUCTION_FAILURE_SCHEMA = FAILURE_SCHEMA
_PRODUCTION_FRESH_MODE = FRESH_MODE
_PRODUCTION_RESUME_MODE = RESUME_MODE
_PRODUCTION_CAMPAIGN_FILE = CAMPAIGN_FILE
_PRODUCTION_MEMBERS_DIR = MEMBERS_DIR
_PRODUCTION_SCALAR_SPEC_FILE = SCALAR_SPEC_FILE
_PRODUCTION_RAW_STDOUT_FILE = RAW_STDOUT_FILE
_PRODUCTION_STDERR_FILE = STDERR_FILE
_PRODUCTION_DIFFERENTIAL_FILE = DIFFERENTIAL_FILE
_PRODUCTION_MEMBER_COMPLETE_FILE = MEMBER_COMPLETE_FILE
_PRODUCTION_ATTEMPT_FILE = ATTEMPT_FILE
_PRODUCTION_FAILURE_FILE = FAILURE_FILE
_PRODUCTION_RESULT_FILE = RESULT_FILE
_PRODUCTION_ROOT_COMPLETE_FILE = ROOT_COMPLETE_FILE
_PRODUCTION_EXECUTE_REAL = execute_real
_PRODUCTION_RESUME_REAL = resume_real


_LOCAL_CALLPOINT_PAIRS = (
    ("_copy_exact", "_PRODUCTION_COPY_EXACT"),
    ("_document_id", "_PRODUCTION_DOCUMENT_ID"),
    ("_schema_validator", "_PRODUCTION_SCHEMA_VALIDATOR"),
    ("_validate_schema", "_PRODUCTION_VALIDATE_SCHEMA"),
    ("_artifact_reference", "_PRODUCTION_ARTIFACT_REFERENCE"),
    ("_extract_scalar_spec", "_PRODUCTION_EXTRACT_SCALAR_SPEC"),
    ("_positive_gate", "_PRODUCTION_POSITIVE_GATE"),
    ("_source_bindings", "_PRODUCTION_SOURCE_BINDINGS"),
    ("_upstream_member_bindings", "_PRODUCTION_UPSTREAM_MEMBER_BINDINGS"),
    ("_campaign_document", "_PRODUCTION_CAMPAIGN_DOCUMENT"),
    ("_validate_campaign", "_PRODUCTION_VALIDATE_CAMPAIGN"),
    ("_prepare_context", "_PRODUCTION_PREPARE_CONTEXT"),
    ("_finish_context", "_PRODUCTION_FINISH_CONTEXT"),
    ("_attempt_document", "_PRODUCTION_ATTEMPT_DOCUMENT"),
    ("_failure_document", "_PRODUCTION_FAILURE_DOCUMENT"),
    ("_validate_operational", "_PRODUCTION_VALIDATE_OPERATIONAL"),
    ("_receipt_document", "_PRODUCTION_RECEIPT_DOCUMENT"),
    ("_run_member", "_PRODUCTION_RUN_MEMBER"),
    ("_validate_receipt", "_PRODUCTION_VALIDATE_RECEIPT"),
    ("_validate_incomplete_member",
     "_PRODUCTION_VALIDATE_INCOMPLETE_MEMBER"),
    ("_copy_bound_file", "_PRODUCTION_COPY_BOUND_FILE"),
    ("_import_member", "_PRODUCTION_IMPORT_MEMBER"),
    ("_scan_prior_exact", "_PRODUCTION_SCAN_PRIOR_EXACT"),
    ("_scan_prior", "_PRODUCTION_SCAN_PRIOR"),
    ("_result_document", "_PRODUCTION_RESULT_DOCUMENT"),
    ("_complete_document", "_PRODUCTION_COMPLETE_DOCUMENT"),
    ("_initialize_output", "_PRODUCTION_INITIALIZE_OUTPUT"),
    ("_run_prepared", "_PRODUCTION_RUN_PREPARED"),
    ("_reopen_completed_prepared",
     "_PRODUCTION_REOPEN_COMPLETED_PREPARED"),
    ("_argument_parser", "_PRODUCTION_ARGUMENT_PARSER"),
)


def _make_public_guard():
    frozen_locals = tuple(
        (direct, alias, globals()[direct], globals()[alias])
        for direct, alias in _LOCAL_CALLPOINT_PAIRS)
    frozen_dependencies = (
        (argparse, "ArgumentParser", _PRODUCTION_ARGUMENT_PARSER_CLASS),
        (argparse.ArgumentParser, "add_argument",
         argparse.ArgumentParser.add_argument),
        (argparse.ArgumentParser, "add_subparsers",
         argparse.ArgumentParser.add_subparsers),
        (argparse.ArgumentParser, "parse_args",
         argparse.ArgumentParser.parse_args),
        (FAMILY, "reopen_completed_family", _PRODUCTION_REOPEN_FAMILY),
        (FAMILY, "_PRODUCTION_REQUIRE_COMMIT", _PRODUCTION_REQUIRE_COMMIT),
        (FAMILY, "_PRODUCTION_ATOMIC_JSON", _PRODUCTION_ATOMIC_JSON),
        (FAMILY, "_PRODUCTION_COPY_BOUND_FILE", _PRODUCTION_COPY_EXACT_FILE),
        (DIFF, "_PRODUCTION_RUN_WORKER", _PRODUCTION_RUN_WORKER),
        (DIFF, "_PRODUCTION_VALIDATE_CANDIDATE",
         _PRODUCTION_VALIDATE_CANDIDATE),
        (DIFF, "_PRODUCTION_POSITIVE_SUCCESS_GATE",
         _PRODUCTION_POSITIVE_SUCCESS_GATE),
        (DIFF, "_PRODUCTION_REGISTRY", _PRODUCTION_REGISTRY),
        (DIFF, "_PRODUCTION_RESOURCE_FROM_CONTENTS",
         _PRODUCTION_RESOURCE_FROM_CONTENTS),
    )
    frozen_production_aliases = tuple(
        (name, value) for name, value in globals().items()
        if name.startswith("_PRODUCTION_"))
    contract_functions = tuple(dict.fromkeys((
        *(expected for _direct, _alias, expected, _expected_alias
          in frozen_locals),
        *(expected for _owner, _name, expected in frozen_dependencies),
        execute_real, resume_real, reopen_completed_differential, main,
    )))
    frozen_function_contracts = tuple(
        (function, function.__code__, function.__defaults__,
         None if function.__kwdefaults__ is None else
         dict(function.__kwdefaults__))
        for function in contract_functions if hasattr(function, "__code__"))
    frozen_protocol = (
        CAMPAIGN_SCHEMA, RECEIPT_SCHEMA, RESULT_SCHEMA, COMPLETE_SCHEMA,
        ATTEMPT_SCHEMA, FAILURE_SCHEMA, FRESH_MODE, RESUME_MODE, LEVELS,
        tuple((level, tuple(sorted(EXPECTED_COUNTS[level].items())))
              for level in LEVELS),
        CAMPAIGN_FILE, MEMBERS_DIR, SCALAR_SPEC_FILE, RAW_STDOUT_FILE,
        STDERR_FILE, DIFFERENTIAL_FILE, MEMBER_COMPLETE_FILE, ATTEMPT_FILE,
        FAILURE_FILE, RESULT_FILE, ROOT_COMPLETE_FILE, tuple(_SOURCE_FILES),
        tuple(_FALSE_AUTHORITIES), tuple(_MEMBER_ARTIFACTS),
        frozenset(_COMPLETE_MEMBER_COMPONENTS),
        frozenset(_INCOMPLETE_MEMBER_COMPONENTS), REPO, PROJECT, DRIVER,
        SCHEMA_PATH,
    )
    frozen_reject = _reject
    frozen_incompatible = _incompatible

    def guard() -> None:
        if (
                globals().get("_reject") is not frozen_reject or
                globals().get("_incompatible") is not frozen_incompatible):
            frozen_reject("family differential rejection route changed")
        for direct, alias, expected_direct, expected_alias in frozen_locals:
            if (
                    globals().get(direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("family differential production callpoint changed")
        for owner, name, expected in frozen_dependencies:
            if getattr(owner, name) is not expected:
                frozen_reject("family differential dependency callpoint changed")
        for name, expected in frozen_production_aliases:
            if globals().get(name) is not expected:
                frozen_reject("family differential production alias changed")
        for function, code, defaults, kwdefaults in frozen_function_contracts:
            if (
                    function.__code__ is not code or
                    function.__defaults__ != defaults or
                    function.__kwdefaults__ != kwdefaults):
                frozen_reject("family differential function contract changed")
        if (
                CI.canonical_bytes is not _PRODUCTION_CANONICAL_BYTES or
                CI.loads_exact_json is not _PRODUCTION_LOADS_EXACT_JSON or
                jsonschema.Draft202012Validator is not
                    _PRODUCTION_JSONSCHEMA_VALIDATOR or
                Path.read_text is not _PRODUCTION_PATH_READ_TEXT):
            frozen_reject("family differential external callpoint changed")
        if frozen_protocol != (
                CAMPAIGN_SCHEMA, RECEIPT_SCHEMA, RESULT_SCHEMA,
                COMPLETE_SCHEMA, ATTEMPT_SCHEMA, FAILURE_SCHEMA,
                FRESH_MODE, RESUME_MODE, LEVELS,
                tuple((level, tuple(sorted(EXPECTED_COUNTS[level].items())))
                      for level in LEVELS),
                CAMPAIGN_FILE, MEMBERS_DIR, SCALAR_SPEC_FILE,
                RAW_STDOUT_FILE, STDERR_FILE, DIFFERENTIAL_FILE,
                MEMBER_COMPLETE_FILE, ATTEMPT_FILE, FAILURE_FILE,
                RESULT_FILE, ROOT_COMPLETE_FILE, tuple(_SOURCE_FILES),
                tuple(_FALSE_AUTHORITIES), tuple(_MEMBER_ARTIFACTS),
                frozenset(_COMPLETE_MEMBER_COMPONENTS),
                frozenset(_INCOMPLETE_MEMBER_COMPONENTS),
                REPO, PROJECT, DRIVER, SCHEMA_PATH):
            frozen_reject("family differential protocol changed")
        FAMILY._PRODUCTION_PUBLIC_GUARD()
        DIFF._PRODUCTION_PUBLIC_GUARD()

    return guard


_PUBLIC_GUARD = _make_public_guard()
_EXECUTE_REAL_CORE = execute_real
_RESUME_REAL_CORE = resume_real
_REOPEN_CORE = reopen_completed_differential
_MAIN_CORE = main


def _bind_public_routes(guard, execute_core, resume_core, reopen_core):
    def guarded_execute_real(**arguments):
        if globals().get("execute_real") is not guarded_execute_real:
            _reject("family differential public execute route changed")
        guard()
        return execute_core(**arguments)

    def guarded_resume_real(**arguments):
        if globals().get("resume_real") is not guarded_resume_real:
            _reject("family differential public resume route changed")
        guard()
        return resume_core(**arguments)

    def guarded_reopen_completed_differential(**arguments):
        if (globals().get("reopen_completed_differential") is not
                guarded_reopen_completed_differential):
            _reject("family differential public reopen route changed")
        guard()
        return reopen_core(**arguments)

    return (guarded_execute_real, guarded_resume_real,
            guarded_reopen_completed_differential)


execute_real, resume_real, reopen_completed_differential = (
    _bind_public_routes(
        _PUBLIC_GUARD, _EXECUTE_REAL_CORE, _RESUME_REAL_CORE, _REOPEN_CORE))
del _bind_public_routes


def main(
        argv: list[str] | None = None, _guard=_PUBLIC_GUARD,
        _main_core=_MAIN_CORE) -> int:
    if _guard is not _PUBLIC_GUARD or _main_core is not _MAIN_CORE:
        _reject("family differential public route changed")
    _guard()
    return _main_core(argv)


if __name__ == "__main__":
    main()
