#!/usr/bin/env python3
"""Default-unrun, same-campaign resume for the frozen A1 levels 5--13 lane.

This is deliberately lane-specific.  A completed work item is one level's
raw primary, canonical primary, and independent replay closure.  Durable
receipts and every serialized result have zero scientific or lifecycle
authority.  This module does not provide a process-local validity capability.
The terminal public reopen route is validation-only: once result/COMPLETE
exists, the root is never accepted as a resume source.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import importlib.util
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from typing import Any, Callable, Mapping

import jsonschema

import canonical_identity as CI
import symmetry_a1_levels_5_13_family_real_integration as BASE


CAMPAIGN_SCHEMA = "symmetry-a1-levels-5-13-resume-campaign@v1-candidate"
RECEIPT_SCHEMA = "symmetry-a1-levels-5-13-resume-member-complete@v1-candidate"
RESULT_SCHEMA = "symmetry-a1-levels-5-13-resume-result@v1-candidate"
ROOT_COMPLETE_SCHEMA = (
    "symmetry-a1-levels-5-13-resume-root-complete@v1-candidate")
ATTEMPT_SCHEMA = "symmetry-a1-levels-5-13-resume-attempt@v1-candidate"
FAILURE_SCHEMA = "symmetry-a1-levels-5-13-resume-failure@v1-candidate"

FRESH_MODE = "FRESH_PRIMARY_AND_INDEPENDENT_REPLAY"
RESUME_MODE = "RESUMED_SAME_CAMPAIGN"
LEVELS = tuple(range(5, 14))
EXPECTED_COUNTS = {
    level: dict(BASE.EXPECTED_COUNTS[level]) for level in LEVELS}
AGGREGATE_COUNTS = dict(BASE.AGGREGATE_COUNTS)

CAMPAIGN_FILE = "campaign.json"
MEMBERS_DIR = "members"
PRIMARY_RAW_FILE = BASE.PRIMARY_RAW_FILE
PRIMARY_FILE = BASE.PRIMARY_FILE
PRIMARY_STDERR_FILE = BASE.PRIMARY_STDERR_FILE
REPLAY_FILE = BASE.REPLAY_FILE
REPLAY_STDERR_FILE = BASE.REPLAY_STDERR_FILE
MEMBER_COMPLETE_FILE = "COMPLETE.json"
ATTEMPT_FILE = "attempt.json"
FAILURE_FILE = "failure.json"
RESULT_FILE = "result.json"
ROOT_COMPLETE_FILE = "COMPLETE.json"

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
SCHEMA_PATH = _HERE / "schemas" / (
    "symmetry_a1_levels_5_13_family_same_campaign_resume_v1_candidate."
    "schema.json")
PRIMARY_SCRIPT = BASE.PRIMARY_SCRIPT.resolve()
REPLAY_ADAPTER = BASE.REPLAY_ADAPTER.resolve()
PROJECT = BASE.PROJECT.resolve()
_HEX40 = re.compile(r"^[0-9a-f]{40}$")

_SOURCE_FILES = tuple(dict.fromkeys((
    "prototype/symmetry_a1_levels_5_13_family_same_campaign_resume.py",
    "prototype/schemas/"
    "symmetry_a1_levels_5_13_family_same_campaign_resume_v1_candidate."
    "schema.json",
    *("requirements.txt" if relative == "requirements.lock" else relative
      for relative in BASE._SOURCE_FILES),
)))

_FALSE_AUTHORITIES = tuple(BASE._FALSE_AUTHORITIES)
_PYTHON_DISTRIBUTIONS = (
    ("attrs", "attrs", "26.1.0"),
    ("jsonschema", "jsonschema", "4.26.0"),
    ("jsonschema-specifications", "jsonschema_specifications", "2025.9.1"),
    ("mpmath", "mpmath", "1.3.0"),
    ("numpy", "numpy", "2.5.1"),
    ("referencing", "referencing", "0.37.0"),
    ("rpds-py", "rpds", "2026.6.3"),
    ("sympy", "sympy", "1.14.0"),
    ("typing_extensions", "typing_extensions", "4.16.0"),
)
_SCIENTIFIC_ARTIFACTS = (
    PRIMARY_RAW_FILE, PRIMARY_FILE, REPLAY_FILE)
_OPERATIONAL_ARTIFACTS = (
    PRIMARY_STDERR_FILE, REPLAY_STDERR_FILE)
_COMPLETE_MEMBER_COMPONENTS = frozenset({
    *_SCIENTIFIC_ARTIFACTS, *_OPERATIONAL_ARTIFACTS,
    MEMBER_COMPLETE_FILE,
})
_INCOMPLETE_MEMBER_COMPONENTS = frozenset({
    *_COMPLETE_MEMBER_COMPONENTS,
    "." + PRIMARY_RAW_FILE + ".incomplete",
    "." + REPLAY_FILE + ".incomplete",
})


class A1Levels5Through13ResumeRejected(RuntimeError):
    """The lane-specific resume successor rejected an execution."""


class A1Levels5Through13ResumeIncompatible(
        A1Levels5Through13ResumeRejected):
    """The prior output is not the exact same resumable campaign."""


def _reject(message: str) -> None:
    raise A1Levels5Through13ResumeRejected(message)


def _incompatible(message: str) -> None:
    raise A1Levels5Through13ResumeIncompatible(
        "RESUME_INCOMPATIBLE: " + message + "; start a new run")


def _sha256(raw: bytes) -> str:
    return _PRODUCTION_HASHLIB_SHA256(raw).hexdigest()


def _python_distribution_binding(
        distribution_name: str, module_name: str,
        expected_version: str) -> dict[str, Any]:
    try:
        distribution = _PRODUCTION_IMPORTLIB_DISTRIBUTION(distribution_name)
        files = distribution.files
        specification = _PRODUCTION_IMPORTLIB_FIND_SPEC(module_name)
        if files is None or specification is None or specification.origin is None:
            _reject("resume Python dependency distribution is incomplete")
        if distribution.version != expected_version:
            _reject("resume Python dependency version differs from requirements")
        root = _PRODUCTION_PATH_RESOLVE(
            Path(distribution.locate_file("")), strict=True)
        origin = _PRODUCTION_PATH_RESOLVE(
            Path(specification.origin), strict=True)
        rows = []
        resolved_rows = []
        total_bytes = 0
        for entry in sorted(files, key=str):
            relative = str(entry)
            path = _PRODUCTION_PATH_RESOLVE(
                Path(distribution.locate_file(entry)), strict=True)
            if (
                    _PRODUCTION_PATH_IS_SYMLINK(path) or
                    not _PRODUCTION_PATH_IS_FILE(path)):
                _reject("resume Python dependency file is not regular")
            raw = _PRODUCTION_PATH_READ_BYTES(path)
            total_bytes += len(raw)
            row = {
                "relative_path": relative,
                "byte_count": len(raw),
                "sha256": _PRODUCTION_SHA256(raw),
            }
            rows.append(row)
            resolved_rows.append((path, row))
        origin_matches = [
            row for path, row in resolved_rows if path == origin]
        if root not in origin.parents or len(origin_matches) != 1:
            _reject(
                "resume loaded module origin is outside its distribution tree")
        origin_row = origin_matches[0]
    except (OSError, TypeError, ValueError,
            importlib.metadata.PackageNotFoundError) as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume Python dependency cannot be fingerprinted") from exc
    body = {
        "distribution_name": distribution_name,
        "module_name": module_name,
        "version": distribution.version,
        "distribution_root_locator_sha256": _PRODUCTION_SHA256(
            str(root).encode("utf-8")),
        "module_origin_locator_sha256": _PRODUCTION_SHA256(
            str(origin).encode("utf-8")),
        "module_origin_relative_path": origin_row["relative_path"],
        "module_origin_byte_count": origin_row["byte_count"],
        "module_origin_sha256": origin_row["sha256"],
        "module_origin_covered_by_content_tree": True,
        "content_file_count": len(rows),
        "content_byte_count": total_bytes,
        "content_tree_sha256": _PRODUCTION_SHA256(
            _PRODUCTION_CANONICAL_BYTES(rows)),
    }
    return body


def _python_dependencies_binding() -> dict[str, Any]:
    if (
            str(sys.executable) != _PRODUCTION_SYS_EXECUTABLE or
            tuple(sys.path) != _PRODUCTION_SYS_PATH):
        _reject("resume active Python executable/site path changed")
    executable = _PRODUCTION_PATH_RESOLVE(
        Path(_PRODUCTION_SYS_EXECUTABLE), strict=True)
    search_paths = [
        str(_PRODUCTION_PATH_RESOLVE(
            Path(entry if entry else _PRODUCTION_OS_GETCWD()), strict=False))
        for entry in _PRODUCTION_SYS_PATH
    ]
    distributions = {
        distribution_name: _PRODUCTION_PYTHON_DISTRIBUTION_BINDING(
            distribution_name, module_name, expected_version)
        for distribution_name, module_name, expected_version in
        _PRODUCTION_PYTHON_DISTRIBUTIONS
    }
    body = {
        "executable_locator_sha256": _PRODUCTION_SHA256(
            str(executable).encode("utf-8")),
        "import_search_path_sha256": _PRODUCTION_SHA256(
            _PRODUCTION_CANONICAL_BYTES(search_paths)),
        "distributions": distributions,
    }
    return {
        **body,
        "effective_fingerprint_sha256": _PRODUCTION_SHA256(
            _PRODUCTION_CANONICAL_BYTES(body)),
    }


def _document_id(prefix: str, domain: bytes, body: Mapping[str, Any]) -> str:
    return prefix + _PRODUCTION_SHA256(
        domain + _PRODUCTION_CANONICAL_BYTES(body))


def _file_digest(path: Path) -> tuple[int, str]:
    digest = _PRODUCTION_HASHLIB_SHA256()
    count = 0
    try:
        descriptor = _PRODUCTION_OS_OPEN(
            path, _PRODUCTION_OS_O_RDONLY | _PRODUCTION_OS_O_NOFOLLOW)
        with _PRODUCTION_OS_FDOPEN(descriptor, "rb") as stream:
            opened = _PRODUCTION_OS_FSTAT(stream.fileno())
            if not _PRODUCTION_STAT_ISREG(opened.st_mode) or opened.st_nlink != 1:
                _reject("resume artifact is not one exact regular file")
            while True:
                block = stream.read(1024 * 1024)
                if not block:
                    break
                count += len(block)
                digest.update(block)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume artifact cannot be hashed") from exc
    return count, digest.hexdigest()


def _fsync_directory(path: Path) -> None:
    try:
        descriptor = _PRODUCTION_OS_OPEN(
            path, _PRODUCTION_OS_O_RDONLY | _PRODUCTION_OS_O_DIRECTORY |
            _PRODUCTION_OS_O_NOFOLLOW)
        try:
            _PRODUCTION_OS_FSYNC(descriptor)
        finally:
            _PRODUCTION_OS_CLOSE(descriptor)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume directory cannot be synchronized") from exc


def _write_new(path: Path, raw: bytes) -> None:
    try:
        descriptor = _PRODUCTION_OS_OPEN(
            path, _PRODUCTION_OS_O_WRONLY | _PRODUCTION_OS_O_CREAT |
            _PRODUCTION_OS_O_EXCL, 0o600)
        with _PRODUCTION_OS_FDOPEN(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            _PRODUCTION_OS_FSYNC(stream.fileno())
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume output cannot be created") from exc


def _atomic_json(path: Path, value: Mapping[str, Any]) -> None:
    raw = _PRODUCTION_CANONICAL_BYTES(value) + b"\n"
    temporary = _PRODUCTION_PATH_WITH_NAME(path,
        ".%s.tmp-%d" % (path.name, _PRODUCTION_GETPID()))
    try:
        _PRODUCTION_WRITE_NEW(temporary, raw)
        _PRODUCTION_OS_REPLACE(temporary, path)
        _PRODUCTION_FSYNC_DIRECTORY(path.parent)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume state cannot be published atomically") from exc
    finally:
        try:
            _PRODUCTION_PATH_UNLINK(temporary)
        except FileNotFoundError:
            pass


def _publish_existing_file(temporary: Path, destination: Path) -> None:
    try:
        if (
                _PRODUCTION_PATH_IS_SYMLINK(temporary) or
                not _PRODUCTION_PATH_IS_FILE(temporary) or
                _PRODUCTION_OS_PATH_LEXISTS(destination)):
            _reject("resume staged artifact cannot be published")
        descriptor = _PRODUCTION_OS_OPEN(
            temporary, _PRODUCTION_OS_O_RDONLY |
            _PRODUCTION_OS_O_NOFOLLOW)
        try:
            _PRODUCTION_OS_FSYNC(descriptor)
        finally:
            _PRODUCTION_OS_CLOSE(descriptor)
        _PRODUCTION_OS_REPLACE(temporary, destination)
        _PRODUCTION_FSYNC_DIRECTORY(destination.parent)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume staged artifact publication failed") from exc


def _sync_regular_file(path: Path) -> None:
    try:
        descriptor = _PRODUCTION_OS_OPEN(
            path, _PRODUCTION_OS_O_RDONLY | _PRODUCTION_OS_O_NOFOLLOW)
        try:
            opened = _PRODUCTION_OS_FSTAT(descriptor)
            if not _PRODUCTION_STAT_ISREG(opened.st_mode) or opened.st_nlink != 1:
                _reject("resume durable artifact is not one regular file")
            _PRODUCTION_OS_FSYNC(descriptor)
        finally:
            _PRODUCTION_OS_CLOSE(descriptor)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume artifact cannot be synchronized") from exc


def _load_json(path: Path, *, canonical: bool) -> dict[str, Any]:
    try:
        descriptor = _PRODUCTION_OS_OPEN(
            path, _PRODUCTION_OS_O_RDONLY | _PRODUCTION_OS_O_NOFOLLOW)
        with _PRODUCTION_OS_FDOPEN(descriptor, "rb") as stream:
            opened = _PRODUCTION_OS_FSTAT(stream.fileno())
            if not _PRODUCTION_STAT_ISREG(opened.st_mode) or opened.st_nlink != 1:
                _reject("resume JSON is not one exact regular file")
            raw = stream.read()
        document = _PRODUCTION_LOADS_EXACT_JSON(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume JSON is malformed") from exc
    if not isinstance(document, dict):
        _reject("resume JSON must be an object")
    if canonical and raw != _PRODUCTION_CANONICAL_BYTES(document) + b"\n":
        _reject("resume JSON is not canonical")
    return document


def _require_contained_directory(parent: Path, name: str, label: str) -> Path:
    try:
        direct = parent / name
        metadata = _PRODUCTION_OS_LSTAT(direct)
        resolved_parent = _PRODUCTION_PATH_RESOLVE(parent, strict=True)
        resolved = _PRODUCTION_PATH_RESOLVE(direct, strict=True)
        descriptor = _PRODUCTION_OS_OPEN(
            direct, _PRODUCTION_OS_O_RDONLY | _PRODUCTION_OS_O_DIRECTORY |
            _PRODUCTION_OS_O_NOFOLLOW)
        try:
            opened = _PRODUCTION_OS_FSTAT(descriptor)
        finally:
            _PRODUCTION_OS_CLOSE(descriptor)
    except (OSError, RuntimeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13ResumeRejected(label + " is unavailable") \
            from exc
    if (
            type(name) is not str or not name or "/" in name or
            name in {".", ".."} or
            _PRODUCTION_STAT_ISLNK(metadata.st_mode) or
            not _PRODUCTION_STAT_ISDIR(metadata.st_mode) or
            not _PRODUCTION_STAT_ISDIR(opened.st_mode) or
            (metadata.st_dev, metadata.st_ino) !=
                (opened.st_dev, opened.st_ino) or
            resolved != direct.absolute() or resolved.parent != resolved_parent):
        _reject(label + " escaped its exact parent")
    return resolved


def _require_contained_file(parent: Path, name: str, label: str) -> Path:
    try:
        direct = parent / name
        metadata = _PRODUCTION_OS_LSTAT(direct)
        resolved_parent = _PRODUCTION_PATH_RESOLVE(parent, strict=True)
        resolved = _PRODUCTION_PATH_RESOLVE(direct, strict=True)
        descriptor = _PRODUCTION_OS_OPEN(
            direct, _PRODUCTION_OS_O_RDONLY | _PRODUCTION_OS_O_NOFOLLOW)
        try:
            opened = _PRODUCTION_OS_FSTAT(descriptor)
        finally:
            _PRODUCTION_OS_CLOSE(descriptor)
    except (OSError, RuntimeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13ResumeRejected(label + " is unavailable") \
            from exc
    if (
            type(name) is not str or not name or "/" in name or
            name in {".", ".."} or
            _PRODUCTION_STAT_ISLNK(metadata.st_mode) or
            not _PRODUCTION_STAT_ISREG(metadata.st_mode) or
            metadata.st_nlink != 1 or
            not _PRODUCTION_STAT_ISREG(opened.st_mode) or
            opened.st_nlink != 1 or
            (metadata.st_dev, metadata.st_ino) !=
                (opened.st_dev, opened.st_ino) or
            resolved != direct.absolute() or resolved.parent != resolved_parent):
        _reject(label + " escaped its exact parent")
    return resolved


def _schema_validator() -> jsonschema.Draft202012Validator:
    schema = _PRODUCTION_LOAD_JSON(_PRODUCTION_SCHEMA_PATH, canonical=False)
    try:
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(schema)
    except jsonschema.SchemaError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume schema is invalid") from exc
    return _PRODUCTION_JSONSCHEMA_VALIDATOR(schema)


def _validate_schema(document: Mapping[str, Any]) -> None:
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(document)
    except jsonschema.ValidationError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume document fails its strict schema") from exc


def _git(repo: Path, *arguments: str) -> bytes:
    completed = _PRODUCTION_SUBPROCESS_RUN(
        ["git", "-C", str(repo), *arguments], stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if completed.returncode != 0:
        _reject("resume Git query failed")
    return completed.stdout


def _file_binding(repo: Path, commit: str, relative: str) -> dict[str, Any]:
    direct = _PRODUCTION_PATH_JOINPATH(repo, *relative.split("/"))
    try:
        resolved = _PRODUCTION_PATH_RESOLVE(direct, strict=True)
        raw = _PRODUCTION_PATH_READ_BYTES(resolved)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume source file is unavailable") from exc
    if (
            direct != resolved or _PRODUCTION_PATH_IS_SYMLINK(direct) or
            repo not in resolved.parents or
            not _PRODUCTION_PATH_IS_FILE(resolved)):
        _reject("resume source file escaped the repository")
    if raw != _PRODUCTION_GIT(repo, "show", "%s:%s" % (commit, relative)):
        _reject("resume source differs from the exact commit")
    return {
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _PRODUCTION_SHA256(raw),
    }


def _require_clean_detached_commit(
        repo: str | Path, expected_commit: str
        ) -> tuple[Path, list[dict[str, Any]]]:
    root = _PRODUCTION_PATH_RESOLVE(Path(repo))
    if (
            root != _PRODUCTION_REPOSITORY or
            not _PRODUCTION_PATH_IS_DIR(root) or
            type(expected_commit) is not str or
            _PRODUCTION_HEX40.fullmatch(expected_commit) is None):
        _reject("resume repository/commit binding is invalid")
    top = _PRODUCTION_PATH_RESOLVE(Path(_PRODUCTION_GIT(
        root, "rev-parse", "--show-toplevel").decode("utf-8").strip()))
    head = _PRODUCTION_GIT(root, "rev-parse", "HEAD").decode("ascii").strip()
    symbolic = _PRODUCTION_SUBPROCESS_RUN(
        ["git", "-C", str(root), "symbolic-ref", "--quiet", "HEAD"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False)
    dirty = _PRODUCTION_GIT(
        root, "status", "--porcelain=v1", "-z", "--untracked-files=all")
    if (
            top != root or head != expected_commit or symbolic.returncode != 1 or
            symbolic.stdout or dirty):
        _reject("resume run requires its clean detached exact commit")
    return root, [
        _PRODUCTION_FILE_BINDING(root, expected_commit, relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]


def _campaign_document(
        *, commit: str, source_bindings: list[dict[str, Any]],
        public_runtime: Mapping[str, Any]) -> dict[str, Any]:
    points = [
        {"level": level, "categorical_rank": level + 1,
         **_PRODUCTION_EXPECTED_COUNTS[level]}
        for level in _PRODUCTION_LEVELS
    ]
    body = {
        "exact_commit": commit,
        "manifest_id": _PRODUCTION_A0_LOAD()["manifest_id"],
        "ordered_parameter_points": points,
        "family_aggregate": dict(_PRODUCTION_AGGREGATE_COUNTS),
        "execution_binding": {
            "source_files": source_bindings,
            "runtime": _PRODUCTION_COPY_EXACT(public_runtime),
        },
        "source_blind": True,
        "resource_or_key_cap_applied": False,
        "timeout_applied": False,
        "serialized_authority": False,
    }
    document = {
        "schema": _PRODUCTION_CAMPAIGN_SCHEMA,
        "campaign_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-levels-5-13-resume-campaign-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-resume-campaign@v1\0",
            body),
        "body": body,
    }
    _PRODUCTION_VALIDATE_SCHEMA(document)
    return document


def _validate_campaign(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    _PRODUCTION_VALIDATE_SCHEMA(exact)
    if exact.get("schema") != _PRODUCTION_CAMPAIGN_SCHEMA:
        _reject("resume campaign schema changed")
    body = exact["body"]
    expected_id = _PRODUCTION_DOCUMENT_ID(
        "symmetry-a1-levels-5-13-resume-campaign-sha256:",
        b"autoTQFT\0symmetry-a1-levels-5-13-resume-campaign@v1\0", body)
    expected_points = [
        {"level": level, "categorical_rank": level + 1,
         **_PRODUCTION_EXPECTED_COUNTS[level]}
        for level in _PRODUCTION_LEVELS
    ]
    if (
            exact["campaign_id"] != expected_id or
            body["manifest_id"] != _PRODUCTION_A0_LOAD()["manifest_id"] or
            body["ordered_parameter_points"] != expected_points or
            body["family_aggregate"] != _PRODUCTION_AGGREGATE_COUNTS or
            [row["relative_path"] for row in
             body["execution_binding"]["source_files"]] !=
                list(_PRODUCTION_SOURCE_FILES)):
        _reject("resume campaign changed its exact denominator or binding")
    return exact


def _public_runtime(binding: Mapping[str, Any]) -> dict[str, Any]:
    public = _PRODUCTION_BASE_PUBLIC_RUNTIME(binding)
    public["python_dependencies"] = _PRODUCTION_COPY_EXACT(
        binding["_python_dependencies"])
    return public


def _prepare_context(
        *, repo: str | Path, expected_commit: str,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    env = dict(_PRODUCTION_OS_ENVIRON if environment is None else environment)
    root, bindings = _PRODUCTION_REQUIRE_COMMIT(repo, expected_commit)
    runtime = _PRODUCTION_RUNTIME_BINDING(env, root)
    python_dependencies = _PRODUCTION_PYTHON_DEPENDENCIES_BINDING()
    runtime["_python_dependencies"] = python_dependencies
    observed = _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root)
    runtime["_effective_julia"] = observed
    campaign = _PRODUCTION_CAMPAIGN_DOCUMENT(
        commit=expected_commit, source_bindings=bindings,
        public_runtime=_PRODUCTION_PUBLIC_RUNTIME(runtime))
    return {
        "repo_argument": repo,
        "root": root,
        "expected_commit": expected_commit,
        "source_bindings": bindings,
        "runtime": runtime,
        "runtime_before": observed,
        "python_dependencies_before": python_dependencies,
        "environment": env,
        "campaign": campaign,
    }


def _finish_context(context: Mapping[str, Any]) -> None:
    root = context["root"]
    runtime = context["runtime"]
    _PRODUCTION_REQUIRE_SAME_RUNTIME(
        runtime, context["environment"], root)
    if (
            _PRODUCTION_PYTHON_DEPENDENCIES_BINDING() !=
            context["python_dependencies_before"]):
        _reject("resume Python dependency runtime changed during execution")
    if _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root) != context["runtime_before"]:
        _reject("resume live Julia runtime changed during execution")
    end_root, end_bindings = _PRODUCTION_REQUIRE_COMMIT(
        context["repo_argument"], context["expected_commit"])
    if end_root != root or end_bindings != context["source_bindings"]:
        _reject("resume source closure changed during execution")


def _require_fresh_output(path: str | Path, repo: Path) -> Path:
    try:
        direct = _PRODUCTION_PATH_ABSOLUTE(Path(path))
        resolved = _PRODUCTION_PATH_RESOLVE(
            direct.parent, strict=True) / direct.name
    except (KeyError, IndexError, OSError, TypeError, ValueError) as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume output path is malformed") from exc
    if (
            direct != resolved or _PRODUCTION_OS_PATH_LEXISTS(direct) or
            _PRODUCTION_PATH_IS_SYMLINK(direct.parent) or
            _PRODUCTION_OS_PATH_COMMONPATH(
                [str(repo), str(resolved)]) == str(repo)):
        _reject("resume output must be fresh, external, and nonsymlinked")
    return resolved


def _require_existing_output(path: str | Path, repo: Path) -> Path:
    try:
        direct = _PRODUCTION_PATH_ABSOLUTE(Path(path))
        resolved = _PRODUCTION_PATH_RESOLVE(direct, strict=True)
    except (OSError, TypeError, ValueError) as exc:
        raise A1Levels5Through13ResumeRejected(
            "prior resume output is unavailable") from exc
    if (
            direct != resolved or _PRODUCTION_PATH_IS_SYMLINK(direct) or
            not _PRODUCTION_PATH_IS_DIR(direct) or
            _PRODUCTION_OS_PATH_COMMONPATH(
                [str(repo), str(resolved)]) == str(repo)):
        _reject("prior resume output must be external and nonsymlinked")
    return resolved


def _require_disjoint(output: Path, prior: Path | None, runtime: Mapping[str, Any]) -> None:
    depot = Path(runtime["_scientific_environment"]["JULIA_DEPOT_PATH"])
    if _PRODUCTION_OS_PATH_COMMONPATH(
            [str(depot), str(output)]) == str(depot):
        _reject("resume output must be outside the Julia depot")
    if prior is not None and (
            _PRODUCTION_OS_PATH_COMMONPATH(
                [str(prior), str(output)]) == str(prior) or
            _PRODUCTION_OS_PATH_COMMONPATH(
                [str(output), str(prior)]) == str(output)):
        _reject("resume output and prior output must be disjoint")


def _attempt_document(*, campaign_id: str, mode: str, stage: str) -> dict[str, Any]:
    document = {
        "schema": _PRODUCTION_ATTEMPT_SCHEMA,
        "campaign_id": campaign_id,
        "mode": mode,
        "stage": stage,
        "final_result_published": False,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
    _PRODUCTION_VALIDATE_SCHEMA(document)
    return document


def _failure_document(
        *, campaign_id: str, mode: str, stage: str, error: BaseException
        ) -> dict[str, Any]:
    document = {
        "schema": _PRODUCTION_FAILURE_SCHEMA,
        "campaign_id": campaign_id,
        "mode": mode,
        "stage": stage,
        "error_class": type(error).__name__,
        "error_message": str(error),
        "disposition": "INCOMPLETE_OPERATIONAL",
        "partial_files_retained": True,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
    _PRODUCTION_VALIDATE_SCHEMA(document)
    return document


def _initialize_output(output: Path, campaign: Mapping[str, Any], mode: str) -> Path:
    try:
        _PRODUCTION_PATH_MKDIR(output, mode=0o700)
        _PRODUCTION_FSYNC_DIRECTORY(output.parent)
        _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_CAMPAIGN_FILE, campaign)
        members = output / _PRODUCTION_MEMBERS_DIR
        _PRODUCTION_PATH_MKDIR(members, mode=0o700)
        _PRODUCTION_FSYNC_DIRECTORY(output)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                campaign_id=campaign["campaign_id"], mode=mode,
                stage="OUTPUT_CREATED"))
        return members
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume output topology cannot be initialized") from exc


def _artifact_reference(path: Path) -> dict[str, Any]:
    byte_count, digest = _PRODUCTION_FILE_DIGEST(path)
    return {
        "relative_name": path.name,
        "byte_count": byte_count,
        "sha256": digest,
    }


def _receipt_document(
        *, campaign_id: str, level: int, member: Path,
        primary_telemetry: Mapping[str, Any], replay_telemetry: Mapping[str, Any]
        ) -> dict[str, Any]:
    primary_sha = _PRODUCTION_FILE_DIGEST(member / _PRODUCTION_PRIMARY_FILE)[1]
    artifacts = {
        name: _PRODUCTION_ARTIFACT_REFERENCE(member / name)
        for name in (*_PRODUCTION_SCIENTIFIC_ARTIFACTS,
                     *_PRODUCTION_OPERATIONAL_ARTIFACTS)
    }
    body = {
        "campaign_id": campaign_id,
        "level": level,
        "ordinal": level - _PRODUCTION_LEVELS[0],
        "categorical_rank": level + 1,
        **_PRODUCTION_EXPECTED_COUNTS[level],
        "artifacts": artifacts,
        "raw_primary_canonicalizes_to_sha256": primary_sha,
        "replay_input_primary_sha256": primary_sha,
        "execution": {
            "primary_full_materialization_count": 1,
            "independent_full_formula_reconstruction_count": 1,
            "general_closed_object_verifier_invocation_count": 1,
            "complete_primary_N_F_R_compared": True,
            "pentagon_passed": True,
            "both_hexagons_passed": True,
            "resource_or_key_cap_applied": False,
            "timeout_applied": False,
        },
        "telemetry": {
            "primary": _PRODUCTION_COPY_EXACT(primary_telemetry),
            "independent_replay": _PRODUCTION_COPY_EXACT(replay_telemetry),
            "telemetry_verdict_inert": True,
        },
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": _PRODUCTION_RECEIPT_SCHEMA,
        "receipt_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-levels-5-13-resume-member-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-resume-member@v1\0",
            body),
        "body": body,
    }
    _PRODUCTION_VALIDATE_SCHEMA(document)
    return document


def _run_member(
        *, members_root: Path, campaign_id: str, level: int,
        runtime: Mapping[str, Any]) -> dict[str, Any]:
    member = members_root / ("level-%04d" % level)
    try:
        _PRODUCTION_PATH_MKDIR(member, mode=0o700)
        _PRODUCTION_FSYNC_DIRECTORY(members_root)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume member directory cannot be created") from exc

    primary_temporary = member / ("." + _PRODUCTION_PRIMARY_RAW_FILE + ".incomplete")
    primary_raw = member / _PRODUCTION_PRIMARY_RAW_FILE
    primary = member / _PRODUCTION_PRIMARY_FILE
    replay_temporary = member / ("." + _PRODUCTION_REPLAY_FILE + ".incomplete")
    replay = member / _PRODUCTION_REPLAY_FILE

    primary_telemetry = _PRODUCTION_RUN_JULIA(
        [runtime["_julia_locator"], "--startup-file=no", "--history-file=no",
         "--project=" + str(_PRODUCTION_PROJECT),
         str(_PRODUCTION_PRIMARY_SCRIPT), str(level)],
        primary_temporary, member / _PRODUCTION_PRIMARY_STDERR_FILE,
        runtime["_scientific_environment"])
    canonical_primary = _PRODUCTION_CANONICALIZE_PRIMARY(
        _PRODUCTION_LOAD_JSON(primary_temporary, canonical=False), level)
    _PRODUCTION_PUBLISH_EXISTING_FILE(primary_temporary, primary_raw)
    _PRODUCTION_ATOMIC_JSON(primary, canonical_primary)
    del canonical_primary

    replay_telemetry = _PRODUCTION_RUN_JULIA(
        _PRODUCTION_REPLAY_COMMAND(runtime, level, primary),
        replay_temporary, member / _PRODUCTION_REPLAY_STDERR_FILE,
        runtime["_scientific_environment"])
    replay_document = _PRODUCTION_VALIDATE_REPLAY(
        _PRODUCTION_LOAD_JSON(replay_temporary, canonical=False), level)
    _PRODUCTION_ATOMIC_JSON(replay, replay_document)
    _PRODUCTION_PATH_UNLINK(replay_temporary)

    for name in (*_PRODUCTION_SCIENTIFIC_ARTIFACTS,
                 *_PRODUCTION_OPERATIONAL_ARTIFACTS):
        _PRODUCTION_SYNC_REGULAR_FILE(member / name)
    _PRODUCTION_FSYNC_DIRECTORY(member)
    receipt = _PRODUCTION_RECEIPT_DOCUMENT(
        campaign_id=campaign_id, level=level, member=member,
        primary_telemetry=primary_telemetry,
        replay_telemetry=replay_telemetry)
    _PRODUCTION_ATOMIC_JSON(member / _PRODUCTION_MEMBER_COMPLETE_FILE, receipt)
    return receipt


def _validate_receipt(
        *, member: Path, campaign_id: str, level: int
        ) -> dict[str, Any]:
    try:
        components = set(_PRODUCTION_OS_LISTDIR(member))
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume completed member cannot be listed") from exc
    if components != _PRODUCTION_COMPLETE_MEMBER_COMPONENTS:
        _reject("resume completed member topology changed")
    paths = {
        name: _PRODUCTION_REQUIRE_CONTAINED_FILE(
            member, name, "resume completed member component")
        for name in components
    }
    receipt = _PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_MEMBER_COMPLETE_FILE], canonical=True)
    _PRODUCTION_VALIDATE_SCHEMA(receipt)
    if receipt.get("schema") != _PRODUCTION_RECEIPT_SCHEMA:
        _reject("resume member receipt schema changed")
    body = receipt["body"]
    expected_id = _PRODUCTION_DOCUMENT_ID(
        "symmetry-a1-levels-5-13-resume-member-sha256:",
        b"autoTQFT\0symmetry-a1-levels-5-13-resume-member@v1\0", body)
    if (
            receipt["receipt_id"] != expected_id or
            body["campaign_id"] != campaign_id or body["level"] != level or
            body["ordinal"] != level - _PRODUCTION_LEVELS[0] or
            body["categorical_rank"] != level + 1 or
            any(body[key] != value for key, value in
                _PRODUCTION_EXPECTED_COUNTS[level].items()) or
            body["scientific_authority"] is not False or
            body["release_authority"] is not False or
            body["product_authority"] is not False):
        _reject("resume member receipt changed its exact closure")
    for name in (*_PRODUCTION_SCIENTIFIC_ARTIFACTS,
                 *_PRODUCTION_OPERATIONAL_ARTIFACTS):
        reference = body["artifacts"][name]
        if (
                reference["relative_name"] != name or
                _PRODUCTION_FILE_DIGEST(paths[name]) !=
                    (reference["byte_count"], reference["sha256"])):
            _reject("resume member artifact bytes changed")

    raw_document = _PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_PRIMARY_RAW_FILE], canonical=False)
    canonicalized = _PRODUCTION_CANONICALIZE_PRIMARY(raw_document, level)
    canonical_document = _PRODUCTION_LOAD_JSON(
        paths[_PRODUCTION_PRIMARY_FILE], canonical=True)
    canonical_bytes = _PRODUCTION_CANONICAL_BYTES(canonicalized) + b"\n"
    canonical_count, canonical_sha = _PRODUCTION_FILE_DIGEST(
        paths[_PRODUCTION_PRIMARY_FILE])
    if (
            canonical_document != canonicalized or
            canonical_sha != body["raw_primary_canonicalizes_to_sha256"] or
            canonical_sha != body["replay_input_primary_sha256"] or
            canonical_count != len(canonical_bytes)):
        _reject("resume raw/canonical/replay-input relation changed")
    _PRODUCTION_VALIDATE_PRIMARY(canonical_document, level)
    _PRODUCTION_VALIDATE_REPLAY(
        _PRODUCTION_LOAD_JSON(paths[_PRODUCTION_REPLAY_FILE], canonical=True),
        level)
    return receipt


def _validate_incomplete_member(member: Path) -> None:
    try:
        names = set(_PRODUCTION_OS_LISTDIR(member))
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume incomplete member cannot be listed") from exc
    if not names.issubset(_PRODUCTION_INCOMPLETE_MEMBER_COMPONENTS):
        _reject("resume incomplete member contains an extra component")
    for name in names:
        _PRODUCTION_REQUIRE_CONTAINED_FILE(
            member, name, "resume incomplete member component")


def _validate_attempt_or_failure(
        document: Mapping[str, Any], *, campaign_id: str,
        allowed_schemas: tuple[str, ...]) -> None:
    _PRODUCTION_VALIDATE_SCHEMA(document)
    if (
            document.get("schema") not in allowed_schemas or
            document.get("campaign_id") != campaign_id or
            document.get("scientific_authority") is not False or
            document.get("release_authority") is not False or
            document.get("product_authority") is not False):
        _reject("resume operational envelope changed")


def _scan_prior(
        prior: Path, current_campaign: Mapping[str, Any]
        ) -> dict[int, tuple[Path, dict[str, Any]]]:
    try:
        entries = set(_PRODUCTION_OS_LISTDIR(prior))
    except OSError as exc:
        raise A1Levels5Through13ResumeIncompatible(
            "RESUME_INCOMPATIBLE: prior output cannot be listed; start a new run") \
            from exc
    required = {
        _PRODUCTION_CAMPAIGN_FILE, _PRODUCTION_MEMBERS_DIR,
        _PRODUCTION_ATTEMPT_FILE,
    }
    terminal = {
        _PRODUCTION_RESULT_FILE, _PRODUCTION_ROOT_COMPLETE_FILE,
    }
    if entries.intersection(terminal):
        _incompatible("prior output already entered final publication")
    allowed = required | {_PRODUCTION_FAILURE_FILE}
    if not required.issubset(entries) or not entries.issubset(allowed):
        _incompatible("prior root topology changed or is already complete")
    try:
        campaign_path = _PRODUCTION_REQUIRE_CONTAINED_FILE(
            prior, _PRODUCTION_CAMPAIGN_FILE, "prior campaign")
        campaign = _PRODUCTION_VALIDATE_CAMPAIGN(
            _PRODUCTION_LOAD_JSON(campaign_path, canonical=True))
        if campaign != current_campaign:
            _incompatible("campaign_id or exact campaign inputs drifted")
        campaign_id = campaign["campaign_id"]
        attempt = _PRODUCTION_LOAD_JSON(
            _PRODUCTION_REQUIRE_CONTAINED_FILE(
                prior, _PRODUCTION_ATTEMPT_FILE, "prior attempt"),
            canonical=True)
        _PRODUCTION_VALIDATE_OPERATIONAL(
            attempt, campaign_id=campaign_id,
            allowed_schemas=(_PRODUCTION_ATTEMPT_SCHEMA,))
        if _PRODUCTION_FAILURE_FILE in entries:
            failure = _PRODUCTION_LOAD_JSON(
                _PRODUCTION_REQUIRE_CONTAINED_FILE(
                    prior, _PRODUCTION_FAILURE_FILE, "prior failure"),
                canonical=True)
            _PRODUCTION_VALIDATE_OPERATIONAL(
                failure, campaign_id=campaign_id,
                allowed_schemas=(_PRODUCTION_FAILURE_SCHEMA,))

        members_root = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
            prior, _PRODUCTION_MEMBERS_DIR, "prior member root")
        names = set(_PRODUCTION_OS_LISTDIR(members_root))
        expected_names = {"level-%04d" % level for level in _PRODUCTION_LEVELS}
        if not names.issubset(expected_names):
            _incompatible("prior member denominator contains an extra member")
        completed: dict[int, tuple[Path, dict[str, Any]]] = {}
        for name in sorted(names):
            level = int(name.removeprefix("level-"))
            member = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
                members_root, name, "prior member")
            if _PRODUCTION_OS_PATH_LEXISTS(
                    member / _PRODUCTION_MEMBER_COMPLETE_FILE):
                receipt = _PRODUCTION_VALIDATE_RECEIPT(
                    member=member, campaign_id=campaign_id, level=level)
                if level in completed:
                    _incompatible("prior member receipt is duplicated")
                completed[level] = (member, receipt)
            else:
                _PRODUCTION_VALIDATE_INCOMPLETE_MEMBER(member)
        return completed
    except A1Levels5Through13ResumeIncompatible:
        raise
    except Exception as exc:
        _incompatible("prior receipt or artifact validation failed: %s" % exc)
    raise AssertionError("unreachable")


def _copy_bound_file(source: Path, destination: Path, reference: Mapping[str, Any]) -> None:
    try:
        source_descriptor = _PRODUCTION_OS_OPEN(
            source, _PRODUCTION_OS_O_RDONLY | _PRODUCTION_OS_O_NOFOLLOW)
        destination_descriptor = _PRODUCTION_OS_OPEN(
            destination, _PRODUCTION_OS_O_WRONLY | _PRODUCTION_OS_O_CREAT |
            _PRODUCTION_OS_O_EXCL, 0o600)
        digest = _PRODUCTION_HASHLIB_SHA256()
        count = 0
        with (
                _PRODUCTION_OS_FDOPEN(source_descriptor, "rb") as incoming,
                _PRODUCTION_OS_FDOPEN(destination_descriptor, "wb") as outgoing):
            while True:
                block = incoming.read(1024 * 1024)
                if not block:
                    break
                count += len(block)
                digest.update(block)
                outgoing.write(block)
            outgoing.flush()
            _PRODUCTION_OS_FSYNC(outgoing.fileno())
        if (
                count != reference["byte_count"] or
                digest.hexdigest() != reference["sha256"]):
            _reject("resume import bytes changed during copy")
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume member import failed") from exc


def _import_member(
        *, source: Path, destination_root: Path,
        receipt: Mapping[str, Any]) -> None:
    level = receipt["body"]["level"]
    destination = destination_root / ("level-%04d" % level)
    try:
        _PRODUCTION_PATH_MKDIR(destination, mode=0o700)
        _PRODUCTION_FSYNC_DIRECTORY(destination_root)
    except OSError as exc:
        raise A1Levels5Through13ResumeRejected(
            "resume imported member directory cannot be created") from exc
    artifacts = receipt["body"]["artifacts"]
    for name in (*_PRODUCTION_SCIENTIFIC_ARTIFACTS,
                 *_PRODUCTION_OPERATIONAL_ARTIFACTS):
        _PRODUCTION_COPY_BOUND_FILE(source / name, destination / name,
                                    artifacts[name])
    _PRODUCTION_FSYNC_DIRECTORY(destination)
    receipt_raw = _PRODUCTION_CANONICAL_BYTES(receipt) + b"\n"
    complete_reference = {
        "byte_count": len(receipt_raw),
        "sha256": _PRODUCTION_SHA256(receipt_raw),
    }
    _PRODUCTION_COPY_BOUND_FILE(
        source / _PRODUCTION_MEMBER_COMPLETE_FILE,
        destination / _PRODUCTION_MEMBER_COMPLETE_FILE,
        complete_reference)
    _PRODUCTION_FSYNC_DIRECTORY(destination)


def _member_result(
        receipt: Mapping[str, Any], *, origin: str) -> dict[str, Any]:
    body = receipt["body"]
    return {
        "level": body["level"],
        "ordinal": body["ordinal"],
        "categorical_rank": body["categorical_rank"],
        **{key: body[key] for key in _PRODUCTION_EXPECTED_COUNTS[body["level"]]},
        "origin": origin,
        "receipt_id": receipt["receipt_id"],
        "artifacts": _PRODUCTION_COPY_EXACT(body["artifacts"]),
        "telemetry": _PRODUCTION_COPY_EXACT(body["telemetry"]),
    }


def _result_document(
        *, campaign: Mapping[str, Any], receipts: Mapping[int, Mapping[str, Any]],
        reused_levels: set[int], mode: str) -> dict[str, Any]:
    members = [
        _PRODUCTION_MEMBER_RESULT(
            receipts[level],
            origin=("REUSED_COMPLETE" if level in reused_levels
                    else "EXECUTED_CURRENT"))
        for level in _PRODUCTION_LEVELS
    ]
    current_count = len(_PRODUCTION_LEVELS) - len(reused_levels)
    document = {
        "schema": _PRODUCTION_RESULT_SCHEMA,
        "mode": mode,
        "campaign_id": campaign["campaign_id"],
        "exact_commit": campaign["body"]["exact_commit"],
        "manifest_id": campaign["body"]["manifest_id"],
        "levels": list(_PRODUCTION_LEVELS),
        "family_aggregate": dict(_PRODUCTION_AGGREGATE_COUNTS),
        "members": members,
        "execution": {
            "accepted_complete_member_count": len(_PRODUCTION_LEVELS),
            "reused_complete_member_count": len(reused_levels),
            "current_invocation_primary_full_materialization_count":
                current_count,
            "current_invocation_independent_full_replay_count": current_count,
            "accepted_primary_full_materialization_count": len(_PRODUCTION_LEVELS),
            "accepted_independent_full_replay_count": len(_PRODUCTION_LEVELS),
            "accepted_general_closed_object_verifier_count":
                len(_PRODUCTION_LEVELS),
            "resource_or_key_cap_applied": False,
            "timeout_applied": False,
            "partial_success_permitted": False,
            "same_campaign_only": True,
            "prior_complete_receipts_deep_validated_once":
                bool(reused_levels),
            "full_durable_replay_of_reused_members_current_process": False,
            "process_local_validity_capability_emitted": False,
            "serialized_result_can_mint_capability": False,
        },
        "authority_boundaries": {
            field: False for field in _PRODUCTION_FALSE_AUTHORITIES
        },
    }
    _PRODUCTION_VALIDATE_RESULT(document)
    return document


def _validate_result(document: Mapping[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    _PRODUCTION_VALIDATE_SCHEMA(exact)
    if exact.get("schema") != _PRODUCTION_RESULT_SCHEMA:
        _reject("resume result schema changed")
    if (
            exact["levels"] != list(_PRODUCTION_LEVELS) or
            exact["family_aggregate"] != _PRODUCTION_AGGREGATE_COUNTS or
            [member["level"] for member in exact["members"]] !=
                list(_PRODUCTION_LEVELS) or
            [member["ordinal"] for member in exact["members"]] !=
                list(range(len(_PRODUCTION_LEVELS))) or
            any(exact["authority_boundaries"].values())):
        _reject("resume result changed its exact family denominator")
    reused = sum(
        member["origin"] == "REUSED_COMPLETE" for member in exact["members"])
    for member in exact["members"]:
        level = member["level"]
        if (
                member["categorical_rank"] != level + 1 or
                any(member[key] != value for key, value in
                    _PRODUCTION_EXPECTED_COUNTS[level].items())):
            _reject("resume result changed a member denominator")
    execution = exact["execution"]
    if (
            execution["accepted_complete_member_count"] != 9 or
            execution["reused_complete_member_count"] != reused or
            execution["current_invocation_primary_full_materialization_count"] !=
                9 - reused or
            execution["current_invocation_independent_full_replay_count"] !=
                9 - reused or
            execution["prior_complete_receipts_deep_validated_once"] is not
                bool(reused) or
            (exact["mode"] == _PRODUCTION_FRESH_MODE and reused != 0)):
        _reject("resume result changed its exact execution accounting")
    return exact


def _root_complete_document(
        *, campaign_id: str, result_path: Path,
        receipts: Mapping[int, Mapping[str, Any]]) -> dict[str, Any]:
    result_count, result_sha = _PRODUCTION_FILE_DIGEST(result_path)
    body = {
        "campaign_id": campaign_id,
        "result": {
            "relative_name": _PRODUCTION_RESULT_FILE,
            "byte_count": result_count,
            "sha256": result_sha,
        },
        "ordered_member_receipt_ids": [
            receipts[level]["receipt_id"] for level in _PRODUCTION_LEVELS],
        "complete_member_count": len(_PRODUCTION_LEVELS),
        "root_complete_published_last": True,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": _PRODUCTION_ROOT_COMPLETE_SCHEMA,
        "complete_id": _PRODUCTION_DOCUMENT_ID(
            "symmetry-a1-levels-5-13-resume-complete-sha256:",
            b"autoTQFT\0symmetry-a1-levels-5-13-resume-complete@v1\0",
            body),
        "body": body,
    }
    _PRODUCTION_VALIDATE_SCHEMA(document)
    return document


def _reopen_completed_family_prepared(
        *, context: Mapping[str, Any], output: Path,
        finish_check: Callable[[Mapping[str, Any]], None]
        ) -> dict[str, Any]:
    campaign = _PRODUCTION_VALIDATE_CAMPAIGN(context["campaign"])
    campaign_id = campaign["campaign_id"]
    expected_root_components = {
        _PRODUCTION_CAMPAIGN_FILE,
        _PRODUCTION_MEMBERS_DIR,
        _PRODUCTION_ATTEMPT_FILE,
        _PRODUCTION_RESULT_FILE,
        _PRODUCTION_ROOT_COMPLETE_FILE,
    }
    try:
        if set(_PRODUCTION_OS_LISTDIR(output)) != expected_root_components:
            _reject("completed family root topology changed")
        paths = {
            name: _PRODUCTION_REQUIRE_CONTAINED_FILE(
                output, name, "completed family root component")
            for name in expected_root_components
            if name != _PRODUCTION_MEMBERS_DIR
        }
        members_root = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
            output, _PRODUCTION_MEMBERS_DIR, "completed family member root")
        expected_member_names = {
            "level-%04d" % level for level in _PRODUCTION_LEVELS}
        if set(_PRODUCTION_OS_LISTDIR(members_root)) != expected_member_names:
            _reject("completed family member denominator changed")

        stored_campaign = _PRODUCTION_VALIDATE_CAMPAIGN(
            _PRODUCTION_LOAD_JSON(
                paths[_PRODUCTION_CAMPAIGN_FILE], canonical=True))
        if stored_campaign != campaign:
            _reject("completed family campaign binding changed")

        receipts: dict[int, dict[str, Any]] = {}
        primary_paths: dict[int, Path] = {}
        for level in _PRODUCTION_LEVELS:
            member = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
                members_root, "level-%04d" % level,
                "completed family member")
            receipts[level] = _PRODUCTION_VALIDATE_RECEIPT(
                member=member, campaign_id=campaign_id, level=level)
            primary_paths[level] = _PRODUCTION_REQUIRE_CONTAINED_FILE(
                member, _PRODUCTION_PRIMARY_FILE,
                "completed family canonical primary")

        result = _PRODUCTION_VALIDATE_RESULT(_PRODUCTION_LOAD_JSON(
            paths[_PRODUCTION_RESULT_FILE], canonical=True))
        if (
                result["campaign_id"] != campaign_id or
                result["exact_commit"] != campaign["body"]["exact_commit"] or
                result["manifest_id"] != campaign["body"]["manifest_id"]):
            _reject("completed family result binding changed")
        reused_levels = {
            member["level"] for member in result["members"]
            if member["origin"] == "REUSED_COMPLETE"}
        expected_result = _PRODUCTION_RESULT_DOCUMENT(
            campaign=campaign, receipts=receipts,
            reused_levels=reused_levels, mode=result["mode"])
        if result != expected_result:
            _reject("completed family result/member join changed")

        attempt = _PRODUCTION_LOAD_JSON(
            paths[_PRODUCTION_ATTEMPT_FILE], canonical=True)
        _PRODUCTION_VALIDATE_OPERATIONAL(
            attempt, campaign_id=campaign_id,
            allowed_schemas=(_PRODUCTION_ATTEMPT_SCHEMA,))
        expected_attempt = _PRODUCTION_ATTEMPT_DOCUMENT(
            campaign_id=campaign_id, mode=result["mode"],
            stage="FINALIZING_EXACT_9_OF_9")
        if attempt != expected_attempt:
            _reject("completed family final attempt changed")

        complete = _PRODUCTION_LOAD_JSON(
            paths[_PRODUCTION_ROOT_COMPLETE_FILE], canonical=True)
        expected_complete = _PRODUCTION_ROOT_COMPLETE_DOCUMENT(
            campaign_id=campaign_id,
            result_path=paths[_PRODUCTION_RESULT_FILE], receipts=receipts)
        if complete != expected_complete:
            _reject("completed family root COMPLETE join changed")

        finish_check(context)
        return {
            "campaign_id": campaign_id,
            "complete_id": complete["complete_id"],
            "campaign": _PRODUCTION_COPY_EXACT(campaign),
            "result": _PRODUCTION_COPY_EXACT(result),
            "canonical_primary_paths": dict(primary_paths),
            "public_durable_reopen_passed": True,
            "scientific_authority": False,
            "release_authority": False,
            "product_authority": False,
        }
    except A1Levels5Through13ResumeRejected:
        raise
    except (OSError, TypeError, ValueError) as exc:
        raise A1Levels5Through13ResumeRejected(
            "completed family durable reopen failed") from exc


def _run_prepared(
        *, context: Mapping[str, Any], output: Path,
        prior: Path | None = None,
        member_runner: Callable[..., dict[str, Any]] | None = None,
        finish_check: Callable[[Mapping[str, Any]], None] | None = None
        ) -> dict[str, Any]:
    campaign = _PRODUCTION_VALIDATE_CAMPAIGN(context["campaign"])
    campaign_id = campaign["campaign_id"]
    mode = _PRODUCTION_FRESH_MODE if prior is None else _PRODUCTION_RESUME_MODE
    runner = _PRODUCTION_RUN_MEMBER if member_runner is None else member_runner
    finisher = _PRODUCTION_FINISH_CONTEXT if finish_check is None else finish_check
    completed = {} if prior is None else _PRODUCTION_SCAN_PRIOR(prior, campaign)
    members_root = _PRODUCTION_INITIALIZE_OUTPUT(output, campaign, mode)
    receipts: dict[int, dict[str, Any]] = {}
    reused_levels = set(completed)
    stage = "OUTPUT_CREATED"
    try:
        for level in _PRODUCTION_LEVELS:
            if level in completed:
                source, receipt = completed[level]
                _PRODUCTION_IMPORT_MEMBER(
                    source=source, destination_root=members_root,
                    receipt=receipt)
                receipts[level] = receipt
                stage = "LEVEL_%04d_IMPORTED_COMPLETE" % level
            else:
                stage = "LEVEL_%04d_RUNNING" % level
                receipts[level] = runner(
                    members_root=members_root, campaign_id=campaign_id,
                    level=level, runtime=context["runtime"])
                stage = "LEVEL_%04d_COMPLETE" % level
            _PRODUCTION_ATOMIC_JSON(
                output / _PRODUCTION_ATTEMPT_FILE,
                _PRODUCTION_ATTEMPT_DOCUMENT(
                    campaign_id=campaign_id, mode=mode, stage=stage))
        finisher(context)
        stage = "FINALIZING_EXACT_9_OF_9"
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ATTEMPT_FILE,
            _PRODUCTION_ATTEMPT_DOCUMENT(
                campaign_id=campaign_id, mode=mode, stage=stage))
        result = _PRODUCTION_RESULT_DOCUMENT(
            campaign=campaign, receipts=receipts,
            reused_levels=reused_levels, mode=mode)
        result_path = output / _PRODUCTION_RESULT_FILE
        _PRODUCTION_ATOMIC_JSON(result_path, result)
        complete = _PRODUCTION_ROOT_COMPLETE_DOCUMENT(
            campaign_id=campaign_id, result_path=result_path,
            receipts=receipts)
        _PRODUCTION_ATOMIC_JSON(
            output / _PRODUCTION_ROOT_COMPLETE_FILE, complete)
        return result
    except BaseException as exc:
        failure = _PRODUCTION_FAILURE_DOCUMENT(
            campaign_id=campaign_id, mode=mode, stage=stage, error=exc)
        try:
            _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_FAILURE_FILE, failure)
        except Exception:
            pass
        raise


def execute_real(
        *, repo: str | Path, expected_commit: str, output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit, environment=environment)
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(output_dir, context["root"])
    _PRODUCTION_REQUIRE_DISJOINT(output, None, context["runtime"])
    return _PRODUCTION_RUN_PREPARED(context=context, output=output)


def resume_real(
        *, repo: str | Path, expected_commit: str,
        prior_output_dir: str | Path, output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit, environment=environment)
    prior = _PRODUCTION_REQUIRE_EXISTING_OUTPUT(
        prior_output_dir, context["root"])
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(output_dir, context["root"])
    _PRODUCTION_REQUIRE_DISJOINT(output, prior, context["runtime"])
    return _PRODUCTION_RUN_PREPARED(
        context=context, output=output, prior=prior)


def reopen_completed_family(
        *, repo: str | Path, expected_commit: str,
        output_dir: str | Path,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    context = _PRODUCTION_PREPARE_CONTEXT(
        repo=repo, expected_commit=expected_commit, environment=environment)
    output = _PRODUCTION_REQUIRE_EXISTING_OUTPUT(
        output_dir, context["root"])
    _PRODUCTION_REQUIRE_DISJOINT(output, None, context["runtime"])
    return _PRODUCTION_REOPEN_COMPLETED_FAMILY_PREPARED(
        context=context, output=output,
        finish_check=_PRODUCTION_FINISH_CONTEXT)


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="default-unrun exact A1 levels5-13 same-campaign resume")
    parser.add_argument(
        "--run-real-a1-levels-5-13-same-campaign-resume",
        action="store_true")
    parser.add_argument("--repo", default=str(_PRODUCTION_REPOSITORY))
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--output-dir", required=True)
    subparsers = parser.add_subparsers(dest="mode", required=True)
    subparsers.add_parser("run")
    resume = subparsers.add_parser("resume")
    resume.add_argument("--prior-output-dir", required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = _PRODUCTION_ARGUMENT_PARSER().parse_args(argv)
    if not arguments.run_real_a1_levels_5_13_same_campaign_resume:
        _PRODUCTION_ARGUMENT_PARSER().error(
            "real A1 levels5-13 same-campaign resume is default-unrun")
    if arguments.mode == "run":
        result = _PRODUCTION_EXECUTE_REAL(
            repo=arguments.repo, expected_commit=arguments.expected_commit,
            output_dir=arguments.output_dir)
    else:
        result = _PRODUCTION_RESUME_REAL(
            repo=arguments.repo, expected_commit=arguments.expected_commit,
            prior_output_dir=arguments.prior_output_dir,
            output_dir=arguments.output_dir)
    print(
        "symmetry_a1_levels_5_13_same_campaign_resume=PASS "
        "mode=%s reused=%d current=%d authority=false result_sha256=%s" % (
            result["mode"],
            result["execution"]["reused_complete_member_count"],
            result["execution"][
                "current_invocation_primary_full_materialization_count"],
            _PRODUCTION_SHA256(_PRODUCTION_CANONICAL_BYTES(result))))
    return 0


_PRODUCTION_HASHLIB_SHA256 = hashlib.sha256
_PRODUCTION_IMPORTLIB_DISTRIBUTION = importlib.metadata.distribution
_PRODUCTION_IMPORTLIB_FIND_SPEC = importlib.util.find_spec
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_COPY_EXACT = BASE._PRODUCTION_COPY_EXACT
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_SUBPROCESS_RUN = subprocess.run
_PRODUCTION_GETPID = os.getpid
_PRODUCTION_OS_OPEN = os.open
_PRODUCTION_OS_FDOPEN = os.fdopen
_PRODUCTION_OS_FSTAT = os.fstat
_PRODUCTION_OS_FSYNC = os.fsync
_PRODUCTION_OS_CLOSE = os.close
_PRODUCTION_OS_REPLACE = os.replace
_PRODUCTION_OS_LISTDIR = os.listdir
_PRODUCTION_OS_LSTAT = os.lstat
_PRODUCTION_OS_GETCWD = os.getcwd
_PRODUCTION_OS_ENVIRON = os.environ
_PRODUCTION_OS_O_RDONLY = os.O_RDONLY
_PRODUCTION_OS_O_WRONLY = os.O_WRONLY
_PRODUCTION_OS_O_CREAT = os.O_CREAT
_PRODUCTION_OS_O_EXCL = os.O_EXCL
_PRODUCTION_OS_O_NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
_PRODUCTION_OS_O_DIRECTORY = getattr(os, "O_DIRECTORY", 0)
_PRODUCTION_OS_PATH_LEXISTS = os.path.lexists
_PRODUCTION_OS_PATH_COMMONPATH = os.path.commonpath
_PRODUCTION_STAT_ISREG = stat.S_ISREG
_PRODUCTION_STAT_ISDIR = stat.S_ISDIR
_PRODUCTION_STAT_ISLNK = stat.S_ISLNK
_PRODUCTION_PATH_RESOLVE = Path.resolve
_PRODUCTION_PATH_ABSOLUTE = Path.absolute
_PRODUCTION_PATH_WITH_NAME = Path.with_name
_PRODUCTION_PATH_JOINPATH = Path.joinpath
_PRODUCTION_PATH_READ_BYTES = Path.read_bytes
_PRODUCTION_PATH_IS_SYMLINK = Path.is_symlink
_PRODUCTION_PATH_IS_FILE = Path.is_file
_PRODUCTION_PATH_IS_DIR = Path.is_dir
_PRODUCTION_PATH_MKDIR = Path.mkdir
_PRODUCTION_PATH_UNLINK = Path.unlink
_PRODUCTION_SYS_EXECUTABLE = str(sys.executable)
_PRODUCTION_SYS_PATH = tuple(sys.path)
_PRODUCTION_SHA256 = _sha256
_PRODUCTION_PYTHON_DISTRIBUTION_BINDING = _python_distribution_binding
_PRODUCTION_PYTHON_DEPENDENCIES_BINDING = _python_dependencies_binding
_PRODUCTION_DOCUMENT_ID = _document_id
_PRODUCTION_FILE_DIGEST = _file_digest
_PRODUCTION_FSYNC_DIRECTORY = _fsync_directory
_PRODUCTION_WRITE_NEW = _write_new
_PRODUCTION_ATOMIC_JSON = _atomic_json
_PRODUCTION_PUBLISH_EXISTING_FILE = _publish_existing_file
_PRODUCTION_SYNC_REGULAR_FILE = _sync_regular_file
_PRODUCTION_LOAD_JSON = _load_json
_PRODUCTION_REQUIRE_CONTAINED_DIRECTORY = _require_contained_directory
_PRODUCTION_REQUIRE_CONTAINED_FILE = _require_contained_file
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_SCHEMA = _validate_schema
_PRODUCTION_GIT = _git
_PRODUCTION_FILE_BINDING = _file_binding
_PRODUCTION_REQUIRE_COMMIT = _require_clean_detached_commit
_PRODUCTION_CAMPAIGN_DOCUMENT = _campaign_document
_PRODUCTION_VALIDATE_CAMPAIGN = _validate_campaign
_PRODUCTION_PUBLIC_RUNTIME = _public_runtime
_PRODUCTION_PREPARE_CONTEXT = _prepare_context
_PRODUCTION_FINISH_CONTEXT = _finish_context
_PRODUCTION_REQUIRE_FRESH_OUTPUT = _require_fresh_output
_PRODUCTION_REQUIRE_EXISTING_OUTPUT = _require_existing_output
_PRODUCTION_REQUIRE_DISJOINT = _require_disjoint
_PRODUCTION_ATTEMPT_DOCUMENT = _attempt_document
_PRODUCTION_FAILURE_DOCUMENT = _failure_document
_PRODUCTION_INITIALIZE_OUTPUT = _initialize_output
_PRODUCTION_ARTIFACT_REFERENCE = _artifact_reference
_PRODUCTION_RECEIPT_DOCUMENT = _receipt_document
_PRODUCTION_RUN_MEMBER = _run_member
_PRODUCTION_VALIDATE_RECEIPT = _validate_receipt
_PRODUCTION_VALIDATE_INCOMPLETE_MEMBER = _validate_incomplete_member
_PRODUCTION_VALIDATE_OPERATIONAL = _validate_attempt_or_failure
_PRODUCTION_SCAN_PRIOR = _scan_prior
_PRODUCTION_COPY_BOUND_FILE = _copy_bound_file
_PRODUCTION_IMPORT_MEMBER = _import_member
_PRODUCTION_MEMBER_RESULT = _member_result
_PRODUCTION_RESULT_DOCUMENT = _result_document
_PRODUCTION_VALIDATE_RESULT = _validate_result
_PRODUCTION_ROOT_COMPLETE_DOCUMENT = _root_complete_document
_PRODUCTION_REOPEN_COMPLETED_FAMILY_PREPARED = (
    _reopen_completed_family_prepared)
_PRODUCTION_RUN_PREPARED = _run_prepared
_PRODUCTION_EXECUTE_REAL = execute_real
_PRODUCTION_RESUME_REAL = resume_real
_PRODUCTION_ARGUMENT_PARSER = _argument_parser

_PRODUCTION_RUNTIME_BINDING = BASE._PRODUCTION_RUNTIME_BINDING
_PRODUCTION_BASE_PUBLIC_RUNTIME = BASE._PRODUCTION_PUBLIC_RUNTIME
_PRODUCTION_BASE_REQUIRE_CALLPOINTS = BASE._PRODUCTION_REQUIRE_CALLPOINTS
_PRODUCTION_OBSERVE_LIVE_JULIA = BASE._PRODUCTION_OBSERVE_LIVE_JULIA
_PRODUCTION_REQUIRE_SAME_RUNTIME = BASE._PRODUCTION_REQUIRE_SAME_RUNTIME
_PRODUCTION_RUN_JULIA = BASE._PRODUCTION_RUN_JULIA
_PRODUCTION_CANONICALIZE_PRIMARY = BASE._PRODUCTION_CANONICALIZE_PRIMARY
_PRODUCTION_VALIDATE_PRIMARY = BASE._PRODUCTION_VALIDATE_PRIMARY
_PRODUCTION_VALIDATE_REPLAY = BASE._PRODUCTION_VALIDATE_REPLAY
_PRODUCTION_REPLAY_COMMAND = BASE._PRODUCTION_REPLAY_COMMAND
_PRODUCTION_A0_LOAD = BASE._PRODUCTION_A0_LOAD

_PRODUCTION_REPOSITORY = REPO.resolve()
_PRODUCTION_SCHEMA_PATH = SCHEMA_PATH.resolve()
_PRODUCTION_PRIMARY_SCRIPT = PRIMARY_SCRIPT
_PRODUCTION_REPLAY_ADAPTER = REPLAY_ADAPTER
_PRODUCTION_PROJECT = PROJECT
_PRODUCTION_HEX40 = _HEX40
_PRODUCTION_SOURCE_FILES = _SOURCE_FILES
_PRODUCTION_LEVELS = LEVELS
_PRODUCTION_EXPECTED_COUNTS = EXPECTED_COUNTS
_PRODUCTION_AGGREGATE_COUNTS = AGGREGATE_COUNTS
_PRODUCTION_FALSE_AUTHORITIES = _FALSE_AUTHORITIES
_PRODUCTION_PYTHON_DISTRIBUTIONS = _PYTHON_DISTRIBUTIONS
_PRODUCTION_SCIENTIFIC_ARTIFACTS = _SCIENTIFIC_ARTIFACTS
_PRODUCTION_OPERATIONAL_ARTIFACTS = _OPERATIONAL_ARTIFACTS
_PRODUCTION_COMPLETE_MEMBER_COMPONENTS = _COMPLETE_MEMBER_COMPONENTS
_PRODUCTION_INCOMPLETE_MEMBER_COMPONENTS = _INCOMPLETE_MEMBER_COMPONENTS

_PRODUCTION_CAMPAIGN_SCHEMA = CAMPAIGN_SCHEMA
_PRODUCTION_RECEIPT_SCHEMA = RECEIPT_SCHEMA
_PRODUCTION_RESULT_SCHEMA = RESULT_SCHEMA
_PRODUCTION_ROOT_COMPLETE_SCHEMA = ROOT_COMPLETE_SCHEMA
_PRODUCTION_ATTEMPT_SCHEMA = ATTEMPT_SCHEMA
_PRODUCTION_FAILURE_SCHEMA = FAILURE_SCHEMA
_PRODUCTION_FRESH_MODE = FRESH_MODE
_PRODUCTION_RESUME_MODE = RESUME_MODE
_PRODUCTION_CAMPAIGN_FILE = CAMPAIGN_FILE
_PRODUCTION_MEMBERS_DIR = MEMBERS_DIR
_PRODUCTION_PRIMARY_RAW_FILE = PRIMARY_RAW_FILE
_PRODUCTION_PRIMARY_FILE = PRIMARY_FILE
_PRODUCTION_PRIMARY_STDERR_FILE = PRIMARY_STDERR_FILE
_PRODUCTION_REPLAY_FILE = REPLAY_FILE
_PRODUCTION_REPLAY_STDERR_FILE = REPLAY_STDERR_FILE
_PRODUCTION_MEMBER_COMPLETE_FILE = MEMBER_COMPLETE_FILE
_PRODUCTION_ATTEMPT_FILE = ATTEMPT_FILE
_PRODUCTION_FAILURE_FILE = FAILURE_FILE
_PRODUCTION_RESULT_FILE = RESULT_FILE
_PRODUCTION_ROOT_COMPLETE_FILE = ROOT_COMPLETE_FILE


_LOCAL_CALLPOINT_PAIRS = (
    ("_sha256", "_PRODUCTION_SHA256"),
    ("_python_distribution_binding",
     "_PRODUCTION_PYTHON_DISTRIBUTION_BINDING"),
    ("_python_dependencies_binding",
     "_PRODUCTION_PYTHON_DEPENDENCIES_BINDING"),
    ("_document_id", "_PRODUCTION_DOCUMENT_ID"),
    ("_file_digest", "_PRODUCTION_FILE_DIGEST"),
    ("_fsync_directory", "_PRODUCTION_FSYNC_DIRECTORY"),
    ("_write_new", "_PRODUCTION_WRITE_NEW"),
    ("_atomic_json", "_PRODUCTION_ATOMIC_JSON"),
    ("_publish_existing_file", "_PRODUCTION_PUBLISH_EXISTING_FILE"),
    ("_sync_regular_file", "_PRODUCTION_SYNC_REGULAR_FILE"),
    ("_load_json", "_PRODUCTION_LOAD_JSON"),
    ("_require_contained_directory",
     "_PRODUCTION_REQUIRE_CONTAINED_DIRECTORY"),
    ("_require_contained_file", "_PRODUCTION_REQUIRE_CONTAINED_FILE"),
    ("_schema_validator", "_PRODUCTION_SCHEMA_VALIDATOR"),
    ("_validate_schema", "_PRODUCTION_VALIDATE_SCHEMA"),
    ("_git", "_PRODUCTION_GIT"),
    ("_file_binding", "_PRODUCTION_FILE_BINDING"),
    ("_require_clean_detached_commit", "_PRODUCTION_REQUIRE_COMMIT"),
    ("_campaign_document", "_PRODUCTION_CAMPAIGN_DOCUMENT"),
    ("_validate_campaign", "_PRODUCTION_VALIDATE_CAMPAIGN"),
    ("_public_runtime", "_PRODUCTION_PUBLIC_RUNTIME"),
    ("_prepare_context", "_PRODUCTION_PREPARE_CONTEXT"),
    ("_finish_context", "_PRODUCTION_FINISH_CONTEXT"),
    ("_require_fresh_output", "_PRODUCTION_REQUIRE_FRESH_OUTPUT"),
    ("_require_existing_output", "_PRODUCTION_REQUIRE_EXISTING_OUTPUT"),
    ("_require_disjoint", "_PRODUCTION_REQUIRE_DISJOINT"),
    ("_attempt_document", "_PRODUCTION_ATTEMPT_DOCUMENT"),
    ("_failure_document", "_PRODUCTION_FAILURE_DOCUMENT"),
    ("_initialize_output", "_PRODUCTION_INITIALIZE_OUTPUT"),
    ("_artifact_reference", "_PRODUCTION_ARTIFACT_REFERENCE"),
    ("_receipt_document", "_PRODUCTION_RECEIPT_DOCUMENT"),
    ("_run_member", "_PRODUCTION_RUN_MEMBER"),
    ("_validate_receipt", "_PRODUCTION_VALIDATE_RECEIPT"),
    ("_validate_incomplete_member",
     "_PRODUCTION_VALIDATE_INCOMPLETE_MEMBER"),
    ("_validate_attempt_or_failure", "_PRODUCTION_VALIDATE_OPERATIONAL"),
    ("_scan_prior", "_PRODUCTION_SCAN_PRIOR"),
    ("_copy_bound_file", "_PRODUCTION_COPY_BOUND_FILE"),
    ("_import_member", "_PRODUCTION_IMPORT_MEMBER"),
    ("_member_result", "_PRODUCTION_MEMBER_RESULT"),
    ("_result_document", "_PRODUCTION_RESULT_DOCUMENT"),
    ("_validate_result", "_PRODUCTION_VALIDATE_RESULT"),
    ("_root_complete_document", "_PRODUCTION_ROOT_COMPLETE_DOCUMENT"),
    ("_reopen_completed_family_prepared",
     "_PRODUCTION_REOPEN_COMPLETED_FAMILY_PREPARED"),
    ("_run_prepared", "_PRODUCTION_RUN_PREPARED"),
    ("_argument_parser", "_PRODUCTION_ARGUMENT_PARSER"),
)


def _make_public_guard():
    frozen_locals = tuple(
        (direct, alias, globals()[direct], globals()[alias])
        for direct, alias in _LOCAL_CALLPOINT_PAIRS)
    frozen_externals = (
        (CI, "canonical_bytes", CI.canonical_bytes,
         "_PRODUCTION_CANONICAL_BYTES", _PRODUCTION_CANONICAL_BYTES),
        (CI, "loads_exact_json", CI.loads_exact_json,
         "_PRODUCTION_LOADS_EXACT_JSON", _PRODUCTION_LOADS_EXACT_JSON),
        (hashlib, "sha256", hashlib.sha256,
         "_PRODUCTION_HASHLIB_SHA256", _PRODUCTION_HASHLIB_SHA256),
        (importlib.metadata, "distribution", importlib.metadata.distribution,
         "_PRODUCTION_IMPORTLIB_DISTRIBUTION",
         _PRODUCTION_IMPORTLIB_DISTRIBUTION),
        (importlib.util, "find_spec", importlib.util.find_spec,
         "_PRODUCTION_IMPORTLIB_FIND_SPEC", _PRODUCTION_IMPORTLIB_FIND_SPEC),
        (jsonschema, "Draft202012Validator", jsonschema.Draft202012Validator,
         "_PRODUCTION_JSONSCHEMA_VALIDATOR",
         _PRODUCTION_JSONSCHEMA_VALIDATOR),
        (subprocess, "run", subprocess.run,
         "_PRODUCTION_SUBPROCESS_RUN", _PRODUCTION_SUBPROCESS_RUN),
        (os, "getpid", os.getpid,
         "_PRODUCTION_GETPID", _PRODUCTION_GETPID),
        (os, "open", os.open, "_PRODUCTION_OS_OPEN", _PRODUCTION_OS_OPEN),
        (os, "fdopen", os.fdopen,
         "_PRODUCTION_OS_FDOPEN", _PRODUCTION_OS_FDOPEN),
        (os, "fstat", os.fstat,
         "_PRODUCTION_OS_FSTAT", _PRODUCTION_OS_FSTAT),
        (os, "fsync", os.fsync,
         "_PRODUCTION_OS_FSYNC", _PRODUCTION_OS_FSYNC),
        (os, "close", os.close,
         "_PRODUCTION_OS_CLOSE", _PRODUCTION_OS_CLOSE),
        (os, "replace", os.replace,
         "_PRODUCTION_OS_REPLACE", _PRODUCTION_OS_REPLACE),
        (os, "listdir", os.listdir,
         "_PRODUCTION_OS_LISTDIR", _PRODUCTION_OS_LISTDIR),
        (os, "lstat", os.lstat,
         "_PRODUCTION_OS_LSTAT", _PRODUCTION_OS_LSTAT),
        (os, "getcwd", os.getcwd,
         "_PRODUCTION_OS_GETCWD", _PRODUCTION_OS_GETCWD),
        (os.path, "lexists", os.path.lexists,
         "_PRODUCTION_OS_PATH_LEXISTS", _PRODUCTION_OS_PATH_LEXISTS),
        (os.path, "commonpath", os.path.commonpath,
         "_PRODUCTION_OS_PATH_COMMONPATH", _PRODUCTION_OS_PATH_COMMONPATH),
        (stat, "S_ISREG", stat.S_ISREG,
         "_PRODUCTION_STAT_ISREG", _PRODUCTION_STAT_ISREG),
        (stat, "S_ISDIR", stat.S_ISDIR,
         "_PRODUCTION_STAT_ISDIR", _PRODUCTION_STAT_ISDIR),
        (stat, "S_ISLNK", stat.S_ISLNK,
         "_PRODUCTION_STAT_ISLNK", _PRODUCTION_STAT_ISLNK),
        (Path, "resolve", Path.resolve,
         "_PRODUCTION_PATH_RESOLVE", _PRODUCTION_PATH_RESOLVE),
        (Path, "absolute", Path.absolute,
         "_PRODUCTION_PATH_ABSOLUTE", _PRODUCTION_PATH_ABSOLUTE),
        (Path, "with_name", Path.with_name,
         "_PRODUCTION_PATH_WITH_NAME", _PRODUCTION_PATH_WITH_NAME),
        (Path, "joinpath", Path.joinpath,
         "_PRODUCTION_PATH_JOINPATH", _PRODUCTION_PATH_JOINPATH),
        (Path, "read_bytes", Path.read_bytes,
         "_PRODUCTION_PATH_READ_BYTES", _PRODUCTION_PATH_READ_BYTES),
        (Path, "is_symlink", Path.is_symlink,
         "_PRODUCTION_PATH_IS_SYMLINK", _PRODUCTION_PATH_IS_SYMLINK),
        (Path, "is_file", Path.is_file,
         "_PRODUCTION_PATH_IS_FILE", _PRODUCTION_PATH_IS_FILE),
        (Path, "is_dir", Path.is_dir,
         "_PRODUCTION_PATH_IS_DIR", _PRODUCTION_PATH_IS_DIR),
        (Path, "mkdir", Path.mkdir,
         "_PRODUCTION_PATH_MKDIR", _PRODUCTION_PATH_MKDIR),
        (Path, "unlink", Path.unlink,
         "_PRODUCTION_PATH_UNLINK", _PRODUCTION_PATH_UNLINK),
        (BASE, "_runtime_binding", BASE._runtime_binding,
         "_PRODUCTION_RUNTIME_BINDING", _PRODUCTION_RUNTIME_BINDING),
        (BASE, "_PRODUCTION_RUNTIME_BINDING",
         BASE._PRODUCTION_RUNTIME_BINDING,
         "_PRODUCTION_RUNTIME_BINDING", _PRODUCTION_RUNTIME_BINDING),
        (BASE, "_public_runtime", BASE._public_runtime,
         "_PRODUCTION_BASE_PUBLIC_RUNTIME", _PRODUCTION_BASE_PUBLIC_RUNTIME),
        (BASE, "_PRODUCTION_PUBLIC_RUNTIME", BASE._PRODUCTION_PUBLIC_RUNTIME,
         "_PRODUCTION_BASE_PUBLIC_RUNTIME", _PRODUCTION_BASE_PUBLIC_RUNTIME),
        (BASE, "_require_callpoints", BASE._require_callpoints,
         "_PRODUCTION_BASE_REQUIRE_CALLPOINTS",
         _PRODUCTION_BASE_REQUIRE_CALLPOINTS),
        (BASE, "_PRODUCTION_REQUIRE_CALLPOINTS",
         BASE._PRODUCTION_REQUIRE_CALLPOINTS,
         "_PRODUCTION_BASE_REQUIRE_CALLPOINTS",
         _PRODUCTION_BASE_REQUIRE_CALLPOINTS),
        (BASE, "_observe_live_julia", BASE._observe_live_julia,
         "_PRODUCTION_OBSERVE_LIVE_JULIA", _PRODUCTION_OBSERVE_LIVE_JULIA),
        (BASE, "_PRODUCTION_OBSERVE_LIVE_JULIA",
         BASE._PRODUCTION_OBSERVE_LIVE_JULIA,
         "_PRODUCTION_OBSERVE_LIVE_JULIA", _PRODUCTION_OBSERVE_LIVE_JULIA),
        (BASE, "_require_same_runtime", BASE._require_same_runtime,
         "_PRODUCTION_REQUIRE_SAME_RUNTIME", _PRODUCTION_REQUIRE_SAME_RUNTIME),
        (BASE, "_PRODUCTION_REQUIRE_SAME_RUNTIME",
         BASE._PRODUCTION_REQUIRE_SAME_RUNTIME,
         "_PRODUCTION_REQUIRE_SAME_RUNTIME", _PRODUCTION_REQUIRE_SAME_RUNTIME),
        (BASE, "_run_julia", BASE._run_julia,
         "_PRODUCTION_RUN_JULIA", _PRODUCTION_RUN_JULIA),
        (BASE, "_PRODUCTION_RUN_JULIA", BASE._PRODUCTION_RUN_JULIA,
         "_PRODUCTION_RUN_JULIA", _PRODUCTION_RUN_JULIA),
        (BASE, "_canonicalize_primary", BASE._canonicalize_primary,
         "_PRODUCTION_CANONICALIZE_PRIMARY",
         _PRODUCTION_CANONICALIZE_PRIMARY),
        (BASE, "_PRODUCTION_CANONICALIZE_PRIMARY",
         BASE._PRODUCTION_CANONICALIZE_PRIMARY,
         "_PRODUCTION_CANONICALIZE_PRIMARY",
         _PRODUCTION_CANONICALIZE_PRIMARY),
        (BASE, "_validate_primary", BASE._validate_primary,
         "_PRODUCTION_VALIDATE_PRIMARY", _PRODUCTION_VALIDATE_PRIMARY),
        (BASE, "_PRODUCTION_VALIDATE_PRIMARY",
         BASE._PRODUCTION_VALIDATE_PRIMARY,
         "_PRODUCTION_VALIDATE_PRIMARY", _PRODUCTION_VALIDATE_PRIMARY),
        (BASE, "_validate_replay", BASE._validate_replay,
         "_PRODUCTION_VALIDATE_REPLAY", _PRODUCTION_VALIDATE_REPLAY),
        (BASE, "_PRODUCTION_VALIDATE_REPLAY",
         BASE._PRODUCTION_VALIDATE_REPLAY,
         "_PRODUCTION_VALIDATE_REPLAY", _PRODUCTION_VALIDATE_REPLAY),
        (BASE, "_replay_command", BASE._replay_command,
         "_PRODUCTION_REPLAY_COMMAND", _PRODUCTION_REPLAY_COMMAND),
        (BASE, "_PRODUCTION_REPLAY_COMMAND",
         BASE._PRODUCTION_REPLAY_COMMAND,
         "_PRODUCTION_REPLAY_COMMAND", _PRODUCTION_REPLAY_COMMAND),
        (BASE.A0, "load_manifest", BASE.A0.load_manifest,
         "_PRODUCTION_A0_LOAD", _PRODUCTION_A0_LOAD),
        (BASE, "_PRODUCTION_A0_LOAD", BASE._PRODUCTION_A0_LOAD,
         "_PRODUCTION_A0_LOAD", _PRODUCTION_A0_LOAD),
        (BASE, "_copy_exact", BASE._copy_exact,
         "_PRODUCTION_COPY_EXACT", _PRODUCTION_COPY_EXACT),
        (BASE, "_PRODUCTION_COPY_EXACT", BASE._PRODUCTION_COPY_EXACT,
         "_PRODUCTION_COPY_EXACT", _PRODUCTION_COPY_EXACT),
    )
    frozen_protocol = (
        CAMPAIGN_SCHEMA, RECEIPT_SCHEMA, RESULT_SCHEMA,
        ROOT_COMPLETE_SCHEMA, ATTEMPT_SCHEMA, FAILURE_SCHEMA,
        FRESH_MODE, RESUME_MODE, LEVELS, tuple(_PYTHON_DISTRIBUTIONS), Path,
        (os.O_RDONLY, os.O_WRONLY, os.O_CREAT, os.O_EXCL,
         getattr(os, "O_NOFOLLOW", 0), getattr(os, "O_DIRECTORY", 0)),
        tuple((level, tuple(sorted(EXPECTED_COUNTS[level].items())))
              for level in LEVELS),
        _PRODUCTION_COPY_EXACT(AGGREGATE_COUNTS),
        CAMPAIGN_FILE, MEMBERS_DIR, PRIMARY_RAW_FILE, PRIMARY_FILE,
        PRIMARY_STDERR_FILE, REPLAY_FILE, REPLAY_STDERR_FILE,
        MEMBER_COMPLETE_FILE, ATTEMPT_FILE, FAILURE_FILE, RESULT_FILE,
        ROOT_COMPLETE_FILE, tuple(_SOURCE_FILES), tuple(_FALSE_AUTHORITIES),
        tuple(_SCIENTIFIC_ARTIFACTS), tuple(_OPERATIONAL_ARTIFACTS),
        frozenset(_COMPLETE_MEMBER_COMPONENTS),
        frozenset(_INCOMPLETE_MEMBER_COMPONENTS),
        REPO.resolve(), SCHEMA_PATH.resolve(), PRIMARY_SCRIPT,
        REPLAY_ADAPTER, PROJECT,
        _PRODUCTION_CAMPAIGN_SCHEMA, _PRODUCTION_RECEIPT_SCHEMA,
        _PRODUCTION_RESULT_SCHEMA, _PRODUCTION_ROOT_COMPLETE_SCHEMA,
        _PRODUCTION_ATTEMPT_SCHEMA, _PRODUCTION_FAILURE_SCHEMA,
        _PRODUCTION_FRESH_MODE, _PRODUCTION_RESUME_MODE,
        _PRODUCTION_LEVELS,
        tuple((level, tuple(sorted(
            _PRODUCTION_EXPECTED_COUNTS[level].items())))
            for level in _PRODUCTION_LEVELS),
        _PRODUCTION_AGGREGATE_COUNTS,
        _PRODUCTION_CAMPAIGN_FILE, _PRODUCTION_MEMBERS_DIR,
        _PRODUCTION_PRIMARY_RAW_FILE, _PRODUCTION_PRIMARY_FILE,
        _PRODUCTION_PRIMARY_STDERR_FILE, _PRODUCTION_REPLAY_FILE,
        _PRODUCTION_REPLAY_STDERR_FILE, _PRODUCTION_MEMBER_COMPLETE_FILE,
        _PRODUCTION_ATTEMPT_FILE, _PRODUCTION_FAILURE_FILE,
        _PRODUCTION_RESULT_FILE, _PRODUCTION_ROOT_COMPLETE_FILE,
        tuple(_PRODUCTION_SOURCE_FILES),
        tuple(_PRODUCTION_FALSE_AUTHORITIES),
        tuple(_PRODUCTION_SCIENTIFIC_ARTIFACTS),
        tuple(_PRODUCTION_OPERATIONAL_ARTIFACTS),
        frozenset(_PRODUCTION_COMPLETE_MEMBER_COMPONENTS),
        frozenset(_PRODUCTION_INCOMPLETE_MEMBER_COMPONENTS),
        _PRODUCTION_REPOSITORY, _PRODUCTION_SCHEMA_PATH,
        _PRODUCTION_PRIMARY_SCRIPT, _PRODUCTION_REPLAY_ADAPTER,
        _PRODUCTION_PROJECT, tuple(_PRODUCTION_PYTHON_DISTRIBUTIONS),
        _PRODUCTION_SYS_EXECUTABLE, tuple(_PRODUCTION_SYS_PATH),
        (_PRODUCTION_OS_O_RDONLY, _PRODUCTION_OS_O_WRONLY,
         _PRODUCTION_OS_O_CREAT, _PRODUCTION_OS_O_EXCL,
         _PRODUCTION_OS_O_NOFOLLOW, _PRODUCTION_OS_O_DIRECTORY),
    )
    frozen_reject = _reject
    frozen_base_require_callpoints = _PRODUCTION_BASE_REQUIRE_CALLPOINTS
    frozen_sys_executable = str(sys.executable)
    frozen_sys_path = tuple(sys.path)
    frozen_environ = os.environ

    def guard() -> None:
        if (
                str(sys.executable) != frozen_sys_executable or
                tuple(sys.path) != frozen_sys_path or
                os.environ is not frozen_environ or
                _PRODUCTION_OS_ENVIRON is not frozen_environ):
            frozen_reject("resume active Python process binding changed")
        for direct, alias, expected_direct, expected_alias in frozen_locals:
            if (
                    globals().get(direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("resume production callpoint changed")
        for owner, direct, expected_direct, alias, expected_alias in (
                frozen_externals):
            if (
                    getattr(owner, direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("resume external production callpoint changed")
        frozen_base_require_callpoints()
        current_protocol = (
            CAMPAIGN_SCHEMA, RECEIPT_SCHEMA, RESULT_SCHEMA,
            ROOT_COMPLETE_SCHEMA, ATTEMPT_SCHEMA, FAILURE_SCHEMA,
            FRESH_MODE, RESUME_MODE, LEVELS, tuple(_PYTHON_DISTRIBUTIONS),
            Path,
            (os.O_RDONLY, os.O_WRONLY, os.O_CREAT, os.O_EXCL,
             getattr(os, "O_NOFOLLOW", 0), getattr(os, "O_DIRECTORY", 0)),
            tuple((level, tuple(sorted(EXPECTED_COUNTS[level].items())))
                  for level in LEVELS),
            _PRODUCTION_COPY_EXACT(AGGREGATE_COUNTS),
            CAMPAIGN_FILE, MEMBERS_DIR, PRIMARY_RAW_FILE, PRIMARY_FILE,
            PRIMARY_STDERR_FILE, REPLAY_FILE, REPLAY_STDERR_FILE,
            MEMBER_COMPLETE_FILE, ATTEMPT_FILE, FAILURE_FILE, RESULT_FILE,
            ROOT_COMPLETE_FILE, tuple(_SOURCE_FILES), tuple(_FALSE_AUTHORITIES),
            tuple(_SCIENTIFIC_ARTIFACTS), tuple(_OPERATIONAL_ARTIFACTS),
            frozenset(_COMPLETE_MEMBER_COMPONENTS),
            frozenset(_INCOMPLETE_MEMBER_COMPONENTS),
            REPO.resolve(), SCHEMA_PATH.resolve(), PRIMARY_SCRIPT,
            REPLAY_ADAPTER, PROJECT,
            _PRODUCTION_CAMPAIGN_SCHEMA, _PRODUCTION_RECEIPT_SCHEMA,
            _PRODUCTION_RESULT_SCHEMA, _PRODUCTION_ROOT_COMPLETE_SCHEMA,
            _PRODUCTION_ATTEMPT_SCHEMA, _PRODUCTION_FAILURE_SCHEMA,
            _PRODUCTION_FRESH_MODE, _PRODUCTION_RESUME_MODE,
            _PRODUCTION_LEVELS,
            tuple((level, tuple(sorted(
                _PRODUCTION_EXPECTED_COUNTS[level].items())))
                for level in _PRODUCTION_LEVELS),
            _PRODUCTION_AGGREGATE_COUNTS,
            _PRODUCTION_CAMPAIGN_FILE, _PRODUCTION_MEMBERS_DIR,
            _PRODUCTION_PRIMARY_RAW_FILE, _PRODUCTION_PRIMARY_FILE,
            _PRODUCTION_PRIMARY_STDERR_FILE, _PRODUCTION_REPLAY_FILE,
            _PRODUCTION_REPLAY_STDERR_FILE,
            _PRODUCTION_MEMBER_COMPLETE_FILE,
            _PRODUCTION_ATTEMPT_FILE, _PRODUCTION_FAILURE_FILE,
            _PRODUCTION_RESULT_FILE, _PRODUCTION_ROOT_COMPLETE_FILE,
            tuple(_PRODUCTION_SOURCE_FILES),
            tuple(_PRODUCTION_FALSE_AUTHORITIES),
            tuple(_PRODUCTION_SCIENTIFIC_ARTIFACTS),
            tuple(_PRODUCTION_OPERATIONAL_ARTIFACTS),
            frozenset(_PRODUCTION_COMPLETE_MEMBER_COMPONENTS),
            frozenset(_PRODUCTION_INCOMPLETE_MEMBER_COMPONENTS),
            _PRODUCTION_REPOSITORY, _PRODUCTION_SCHEMA_PATH,
            _PRODUCTION_PRIMARY_SCRIPT, _PRODUCTION_REPLAY_ADAPTER,
            _PRODUCTION_PROJECT, tuple(_PRODUCTION_PYTHON_DISTRIBUTIONS),
            _PRODUCTION_SYS_EXECUTABLE, tuple(_PRODUCTION_SYS_PATH),
            (_PRODUCTION_OS_O_RDONLY, _PRODUCTION_OS_O_WRONLY,
             _PRODUCTION_OS_O_CREAT, _PRODUCTION_OS_O_EXCL,
             _PRODUCTION_OS_O_NOFOLLOW, _PRODUCTION_OS_O_DIRECTORY),
        )
        if current_protocol != frozen_protocol:
            frozen_reject("resume production protocol changed")

    return guard


_PUBLIC_GUARD = _make_public_guard()
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD
_EXECUTE_REAL_CORE = execute_real
_RESUME_REAL_CORE = resume_real
_REOPEN_COMPLETED_FAMILY_CORE = reopen_completed_family
_MAIN_CORE = main


def _bind_public_routes(guard, execute_core, resume_core, reopen_core):
    def guarded_execute_real(**arguments):
        if globals().get("execute_real") is not guarded_execute_real:
            _reject("resume public execute route changed")
        guard()
        return execute_core(**arguments)

    def guarded_resume_real(**arguments):
        if globals().get("resume_real") is not guarded_resume_real:
            _reject("resume public resume route changed")
        guard()
        return resume_core(**arguments)

    def guarded_reopen_completed_family(**arguments):
        if (globals().get("reopen_completed_family") is not
                guarded_reopen_completed_family):
            _reject("resume public reopen route changed")
        guard()
        return reopen_core(**arguments)

    return (guarded_execute_real, guarded_resume_real,
            guarded_reopen_completed_family)


execute_real, resume_real, reopen_completed_family = _bind_public_routes(
    _PUBLIC_GUARD, _EXECUTE_REAL_CORE, _RESUME_REAL_CORE,
    _REOPEN_COMPLETED_FAMILY_CORE)
del _bind_public_routes
_PRODUCTION_EXECUTE_REAL = execute_real
_PRODUCTION_RESUME_REAL = resume_real
_PRODUCTION_REOPEN_COMPLETED_FAMILY = reopen_completed_family


def main(
        argv: list[str] | None = None, _guard=_PUBLIC_GUARD,
        _main_core=_MAIN_CORE) -> int:
    if (
            _guard is not _PUBLIC_GUARD or
            _guard is not _PRODUCTION_PUBLIC_GUARD or
            _main_core is not _MAIN_CORE):
        _reject("resume public route guard changed")
    _guard()
    return _main_core(argv)


if __name__ == "__main__":
    main()
