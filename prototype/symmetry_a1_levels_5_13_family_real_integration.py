#!/usr/bin/env python3
"""Default-unrun exact A1 levels-5-13 family construction harness.

The real ``run`` route launches the frozen primary materializer exactly once
for each of the nine explicit levels, persists every complete raw output plus
its deterministic canonical presentation, and launches the release-neutral
independent formula/general-verifier adapter exactly once per level.  The
``reopen`` route trusts no serialized positive claim: it revalidates the
complete durable family envelope and executes one fresh complete independent
formula and general pentagon/both-hexagon replay for every level.

Neither route fabricates a family release identity.  Every persisted document
has all scientific and lifecycle authorities false.  A narrow positive result
exists only in the nonserializable process-local capability returned by the
Python API; the CLI intentionally discards it.  There is no timeout, memory
limit, key cap, sampled equation set, or partial-success result.
"""

from __future__ import annotations

import argparse
import copy
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path
import pickle
import re
import resource
import stat
import subprocess
import sys
import time
import tomllib
from typing import Any, Mapping
import weakref

import jsonschema

import canonical_identity as CI
import symmetry_a1_levels_5_13_family_manifest as A0
import symmetry_a1_s1 as A1


RESULT_SCHEMA = "symmetry-a1-levels-5-13-family-real-result@v1-candidate"
FAILURE_SCHEMA = "symmetry-a1-levels-5-13-family-failure@v1"
REPLAY_SCHEMA = "symmetry-a1-levels-5-13-member-independent-replay@v1"
ATTEMPT_SCHEMA = "symmetry-a1-levels-5-13-family-attempt@v1"
CAPABILITY_SCHEMA = (
    "symmetry-a1-levels-5-13-family-process-local-capability@v1")
CAPABILITY_CONTROLS_SCHEMA = (
    "symmetry-a1-levels-5-13-family-capability-adversarial-controls@v1")
RUN_MODE = "PRIMARY_AND_INDEPENDENT_REPLAY"
REOPEN_MODE = "DURABLE_FULL_REOPEN"
LEVELS = tuple(range(5, 14))
EXPECTED_COUNTS = {
    5: {"fusion_nonzero_row_count": 56,
        "all_nonunit_F_key_count": 633, "all_nonunit_R_key_count": 45},
    6: {"fusion_nonzero_row_count": 84,
        "all_nonunit_F_key_count": 1448, "all_nonunit_R_key_count": 71},
    7: {"fusion_nonzero_row_count": 120,
        "all_nonunit_F_key_count": 2975, "all_nonunit_R_key_count": 105},
    8: {"fusion_nonzero_row_count": 165,
        "all_nonunit_F_key_count": 5636, "all_nonunit_R_key_count": 148},
    9: {"fusion_nonzero_row_count": 220,
        "all_nonunit_F_key_count": 10017, "all_nonunit_R_key_count": 201},
    10: {"fusion_nonzero_row_count": 286,
         "all_nonunit_F_key_count": 16906, "all_nonunit_R_key_count": 265},
    11: {"fusion_nonzero_row_count": 364,
         "all_nonunit_F_key_count": 27335, "all_nonunit_R_key_count": 341},
    12: {"fusion_nonzero_row_count": 455,
         "all_nonunit_F_key_count": 42626, "all_nonunit_R_key_count": 430},
    13: {"fusion_nonzero_row_count": 560,
         "all_nonunit_F_key_count": 64441, "all_nonunit_R_key_count": 533},
}
AGGREGATE_COUNTS = {
    "fusion_nonzero_row_count": 2310,
    "all_nonunit_F_key_count": 172017,
    "all_nonunit_R_key_count": 2139,
}
MEMBERS_DIR = "members"
PRIMARY_FILE = "primary-output.json"
PRIMARY_RAW_FILE = "primary-output.raw.json"
PRIMARY_STDERR_FILE = "primary-stderr.log"
REPLAY_FILE = "independent-replay.json"
REPLAY_STDERR_FILE = "independent-replay-stderr.log"
RESULT_FILE = "result.json"
ATTEMPT_FILE = "attempt.json"
FAILURE_FILE = "failure.json"

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
SCHEMA_PATH = _HERE / "schemas" / (
    "symmetry_a1_levels_5_13_family_real_result_v1_candidate.schema.json")
PRIMARY_SCRIPT = _HERE / "jl" / "symmetry_a1_s1_generate.jl"
REPLAY_ADAPTER = _HERE / "jl" / (
    "symmetry_a1_levels_5_13_family_replay.jl")
PROJECT = _HERE / "jl"
_FROZEN_SCHEMA_PATH = SCHEMA_PATH.resolve()
_FROZEN_PRIMARY_SCRIPT = PRIMARY_SCRIPT.resolve()
_FROZEN_REPLAY_ADAPTER = REPLAY_ADAPTER.resolve()
_FROZEN_PROJECT = PROJECT.resolve()
_HEX40 = re.compile(r"^[0-9a-f]{40}$")

_SOURCE_FILES = (
    "prototype/symmetry_a1_levels_5_13_family_real_integration.py",
    "prototype/schemas/"
    "symmetry_a1_levels_5_13_family_real_result_v1_candidate.schema.json",
    "prototype/symmetry_a1_levels_5_13_family_manifest.py",
    "prototype/schemas/"
    "symmetry_a1_levels_5_13_family_manifest_v1_candidate.schema.json",
    "prototype/campaigns/symmetry_a1_levels_5_13_family_manifest_v1.json",
    "prototype/symmetry_a1_s1.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/jl/symmetry_a1_s1_generate.jl",
    "prototype/jl/symmetry_a1_s1_replay.jl",
    "prototype/jl/symmetry_a1_levels_5_13_family_replay.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/A1WZW.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "requirements.txt",
)

_FORBIDDEN_SOURCE_ENVIRONMENT = frozenset({
    "AUTOTQFT_EXTERNAL_DB_ROOT",
    "ANYONWIKI_DIR",
    "GANNONHOEHN_DIR",
    "KAC_ARCHIVE",
    "KAC_BIN",
    "KAC_SOURCE_CAPTURE",
    "KAC_VALIDATION_DERIVED",
    "KB_DIR",
})

_FALSE_AUTHORITIES = (
    "construction_execution_authority",
    "local_validity_authority",
    "family_manifest_release_authority",
    "family_parameter_coverage_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "own_canon_authority",
    "three_database_comparison_authority",
    "three_database_unmatched_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "census_authority",
    "genesis_authority",
)


class A1Levels5Through13FamilyRealRejected(RuntimeError):
    """The levels-5-13 real execution crossed its frozen boundary."""


def _reject(message: str) -> None:
    raise A1Levels5Through13FamilyRealRejected(message)


def _sha256(raw: bytes) -> str:
    return _PRODUCTION_HASHLIB_SHA256(raw).hexdigest()


def _file_digest(path: Path) -> tuple[int, str]:
    digest = _PRODUCTION_HASHLIB_SHA256()
    byte_count = 0
    try:
        with path.open("rb") as stream:
            while True:
                block = stream.read(1024 * 1024)
                if not block:
                    break
                byte_count += len(block)
                digest.update(block)
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 output bytes cannot be hashed") from exc
    return byte_count, digest.hexdigest()


def _fsync_directory(path: Path) -> None:
    try:
        descriptor = os.open(path, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 output directory cannot be synchronized") from exc


def _require_contained_directory(
        parent: Path, name: str, label: str) -> Path:
    try:
        direct = parent / name
        metadata = os.lstat(direct)
        resolved_parent = parent.resolve(strict=True)
        resolved = direct.resolve(strict=True)
        flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0)
        nofollow = getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(direct, flags | nofollow)
        try:
            opened = os.fstat(descriptor)
        finally:
            os.close(descriptor)
    except (OSError, RuntimeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyRealRejected(
            label + " is unavailable") from exc
    if (
            type(name) is not str or not name or "/" in name or
            name in {".", ".."} or direct.is_symlink() or
            not stat.S_ISDIR(metadata.st_mode) or
            not stat.S_ISDIR(opened.st_mode) or
            (metadata.st_dev, metadata.st_ino) !=
                (opened.st_dev, opened.st_ino) or
            resolved != direct.absolute() or resolved.parent != resolved_parent):
        _reject(label + " escaped its exact parent")
    return resolved


def _require_contained_regular_file(
        parent: Path, name: str, label: str) -> Path:
    try:
        direct = parent / name
        metadata = os.lstat(direct)
        resolved_parent = parent.resolve(strict=True)
        resolved = direct.resolve(strict=True)
        nofollow = getattr(os, "O_NOFOLLOW", 0)
        descriptor = os.open(direct, os.O_RDONLY | nofollow)
        try:
            opened = os.fstat(descriptor)
        finally:
            os.close(descriptor)
    except (OSError, RuntimeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyRealRejected(
            label + " is unavailable") from exc
    if (
            type(name) is not str or not name or "/" in name or
            name in {".", ".."} or direct.is_symlink() or
            not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1 or
            not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1 or
            (metadata.st_dev, metadata.st_ino) !=
                (opened.st_dev, opened.st_ino) or
            resolved != direct.absolute() or resolved.parent != resolved_parent):
        _reject(label + " escaped its exact parent")
    return resolved


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 performance value is not exact JSON") from exc


def _write_new(path: Path, raw: bytes) -> None:
    try:
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 performance output cannot be created") from exc


def _atomic_json(path: Path, value: Mapping[str, Any]) -> None:
    raw = CI.canonical_bytes(value) + b"\n"
    temporary = path.with_name(".%s.tmp-%d" % (path.name, os.getpid()))
    try:
        _write_new(temporary, raw)
        os.replace(temporary, path)
        descriptor = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 performance state cannot be published") from exc
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def _publish_existing_file(temporary: Path, destination: Path) -> None:
    try:
        if (
                temporary.is_symlink() or not temporary.is_file() or
                destination.exists() or destination.is_symlink()):
            _reject("levels-5-13 staged output cannot be published")
        descriptor = os.open(temporary, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
        os.replace(temporary, destination)
        descriptor = os.open(destination.parent, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 staged output publication failed") from exc


def _load_json(path: Path, *, canonical: bool) -> dict[str, Any]:
    try:
        if path.is_symlink() or not path.is_file():
            _reject("levels-5-13 performance JSON path is unavailable")
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 performance JSON is malformed") from exc
    if not isinstance(document, dict):
        _reject("levels-5-13 performance JSON is not an object")
    if canonical and raw != CI.canonical_bytes(document) + b"\n":
        _reject("levels-5-13 performance JSON is not canonical")
    return document


def _git(repo: Path, *arguments: str) -> bytes:
    completed = _PRODUCTION_SUBPROCESS_RUN(
        ["git", "-C", str(repo), *arguments],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False)
    if completed.returncode != 0:
        _reject("levels-5-13 performance Git query failed")
    return completed.stdout


def _file_binding(repo: Path, commit: str, relative: str) -> dict[str, Any]:
    direct = repo.joinpath(*relative.split("/"))
    resolved = direct.resolve()
    if (
            direct != resolved or direct.is_symlink() or
            repo not in resolved.parents or not resolved.is_file()):
        _reject("levels-5-13 performance source file escaped the repository")
    raw = resolved.read_bytes()
    committed = _PRODUCTION_GIT(repo, "show", "%s:%s" % (commit, relative))
    if raw != committed:
        _reject("levels-5-13 performance source differs from the exact commit")
    return {
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _PRODUCTION_SHA256(raw),
    }


def _require_clean_detached_commit(
        repo: str | Path, expected_commit: str) -> tuple[Path, list[dict[str, Any]]]:
    root = Path(repo).resolve()
    if (
            root != REPO.resolve() or not root.is_dir() or
            type(expected_commit) is not str or
            _PRODUCTION_HEX40.fullmatch(expected_commit) is None):
        _reject("levels-5-13 performance repository/commit binding is invalid")
    top = Path(_PRODUCTION_GIT(root, "rev-parse", "--show-toplevel").decode(
        "utf-8").strip()).resolve()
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
        _reject(
            "levels-5-13 real run requires its clean detached exact commit")
    bindings = [
        _PRODUCTION_FILE_BINDING(root, expected_commit, relative)
        for relative in _PRODUCTION_SOURCE_FILES
    ]
    return root, bindings


def _path_identity(path: str, label: str) -> tuple[str, str]:
    if type(path) is not str or not path or not os.path.isabs(path):
        _reject(label + " must be an absolute path")
    direct = os.path.abspath(path)
    resolved = os.path.realpath(direct)
    if not os.path.isfile(resolved):
        _reject(label + " is unavailable")
    return direct, resolved


def _runtime_binding(environment: Mapping[str, str], repo: Path) -> dict[str, Any]:
    configured_python, python_resolved = _PRODUCTION_PATH_IDENTITY(
        environment.get("AUTOTQFT_PYTHON", ""), "configured CPython")
    if (
            sys.implementation.name != "cpython" or
            sys.version_info[:3] != (3, 12, 13) or sys.flags.optimize != 0 or
            not os.path.samefile(configured_python, sys.executable)):
        _reject("configured CPython is not the active exact 3.12 runtime")
    julia_locator, julia_resolved = _PRODUCTION_PATH_IDENTITY(
        environment.get("JULIA_BIN", ""), "configured Julia")

    project_text = environment.get("JULIA_VERIFY_PROJECT", "")
    depot_text = environment.get("JULIA_DEPOT_PATH", "")
    if (
            type(project_text) is not str or not project_text or
            not os.path.isabs(project_text) or
            Path(project_text).resolve() != _PRODUCTION_PROJECT or
            type(depot_text) is not str or not depot_text or
            os.pathsep in depot_text or not os.path.isabs(depot_text)):
        _reject("Julia project/depot binding is not exact")
    depot = Path(depot_text)
    if (
            depot.is_symlink() or not depot.is_dir() or
            os.path.commonpath([str(repo), str(depot.resolve())]) == str(repo)):
        _reject("Julia depot must be one nonsymlink directory outside the repo")

    scientific_environment = {
        "JULIA_DEPOT_PATH": str(depot.resolve()),
        "JULIA_PROJECT": str(_PRODUCTION_PROJECT),
        "JULIA_LOAD_PATH": "@:@stdlib",
        "JULIA_NUM_THREADS": "1",
        "LANG": "C",
        "LC_ALL": "C",
    }
    if set(scientific_environment).intersection(
            _PRODUCTION_FORBIDDEN_SOURCE_ENVIRONMENT):
        _reject("source-blind Julia environment retained a forbidden input")
    return {
        "python": {
            "configured_locator_sha256": _PRODUCTION_SHA256(
                configured_python.encode("utf-8")),
            "resolved_locator_sha256": _PRODUCTION_SHA256(
                python_resolved.encode("utf-8")),
            "executable_sha256": _PRODUCTION_SHA256(
                Path(python_resolved).read_bytes()),
            "version": list(sys.version_info[:3]),
            "implementation": sys.implementation.name,
            "optimize": sys.flags.optimize,
        },
        "julia": {
            "configured_locator_sha256": _PRODUCTION_SHA256(
                julia_locator.encode("utf-8")),
            "resolved_locator_sha256": _PRODUCTION_SHA256(
                julia_resolved.encode("utf-8")),
            "executable_sha256": _PRODUCTION_SHA256(
                Path(julia_resolved).read_bytes()),
            "project_relative_path": "prototype/jl",
            "depot_locator_sha256": _PRODUCTION_SHA256(
                str(depot.resolve()).encode("utf-8")),
            "scientific_environment_sha256": _PRODUCTION_SHA256(
                CI.canonical_bytes(sorted(scientific_environment.items()))),
        },
        "_julia_locator": julia_locator,
        "_scientific_environment": scientific_environment,
    }


def _public_runtime(binding: Mapping[str, Any]) -> dict[str, Any]:
    public = {
        "python": _copy_exact(binding["python"]),
        "julia": _copy_exact(binding["julia"]),
    }
    if "_effective_julia" in binding:
        public["effective_julia"] = _copy_exact(binding["_effective_julia"])
    return public


def _manifest_package_version(manifest: Mapping[str, Any], name: str) -> str:
    entry = manifest.get("deps", {}).get(name)
    if isinstance(entry, list):
        if len(entry) != 1:
            _reject("Julia manifest package entry is ambiguous")
        entry = entry[0]
    if not isinstance(entry, dict) or not isinstance(entry.get("version"), str):
        _reject("Julia manifest package version is absent")
    return entry["version"]


def _observe_live_julia(
        runtime: Mapping[str, Any], repo: Path) -> dict[str, Any]:
    manifest_path = _PRODUCTION_PROJECT / "Manifest.toml"
    try:
        manifest_raw = manifest_path.read_bytes()
        manifest = _PRODUCTION_TOML_LOADS(manifest_raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "pinned Julia manifest cannot be observed") from exc
    package_names = ("Nemo", "Hecke", "JSON")
    script = (
        "using Nemo, Hecke, JSON; "
        'println("version\\t" * string(VERSION)); '
        'println("kernel\\t" * string(Sys.KERNEL)); '
        'println("architecture\\t" * string(Sys.ARCH)); '
        'println("thread_count\\t" * string(Threads.nthreads())); '
        'println("executable\\t" * realpath(joinpath(Sys.BINDIR, Base.julia_exename()))); '
        'println("project\\t" * realpath(string(Base.active_project()))); '
        'println("depots\\t" * join(realpath.(DEPOT_PATH), "|")); '
        'println("Nemo\\t" * string(Base.pkgversion(Nemo))); '
        'println("Hecke\\t" * string(Base.pkgversion(Hecke))); '
        'println("JSON\\t" * string(Base.pkgversion(JSON)))')
    completed = _PRODUCTION_SUBPROCESS_RUN(
        [
            runtime["_julia_locator"], "--startup-file=no",
            "--history-file=no", "--project=" + str(_PRODUCTION_PROJECT),
            "-e", script,
        ],
        cwd=repo, env=dict(runtime["_scientific_environment"]),
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False)
    if completed.returncode != 0:
        _reject("live Julia runtime observation failed")
    try:
        lines = completed.stdout.decode("utf-8").splitlines()
    except UnicodeError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "live Julia runtime observation is not UTF-8") from exc
    rows: dict[str, str] = {}
    for line in lines:
        key, separator, value = line.partition("\t")
        if not separator or key in rows:
            _reject("live Julia runtime observation changed shape")
        rows[key] = value
    if set(rows) != {
            "version", "kernel", "architecture", "executable", "project",
            "thread_count", "depots", *package_names}:
        _reject("live Julia runtime observation fields changed")
    configured_executable = os.path.realpath(runtime["_julia_locator"])
    configured_depot = runtime["_scientific_environment"]["JULIA_DEPOT_PATH"]
    if (
            os.path.realpath(rows["executable"]) != configured_executable or
            os.path.realpath(rows["project"]) !=
                os.path.realpath(_PRODUCTION_PROJECT / "Project.toml") or
            rows["depots"].split("|") != [os.path.realpath(configured_depot)] or
            rows["thread_count"] != "1" or
            rows["version"] != manifest.get("julia_version")):
        _reject("live Julia selected a different executable/project/depot")
    packages = {
        name: {
            "manifest": _PRODUCTION_MANIFEST_PACKAGE_VERSION(manifest, name),
            "runtime": rows[name],
        }
        for name in package_names
    }
    if any(row["manifest"] != row["runtime"] for row in packages.values()):
        _reject("live Julia package version differs from Manifest.toml")
    body = {
        "version": rows["version"],
        "kernel": rows["kernel"],
        "architecture": rows["architecture"],
        "thread_count": 1,
        "configured_executable_selected": True,
        "pinned_project_selected": True,
        "single_configured_depot_selected": True,
        "executable_locator_sha256": _PRODUCTION_SHA256(
            configured_executable.encode("utf-8")),
        "depot_locator_sha256": _PRODUCTION_SHA256(
            os.path.realpath(configured_depot).encode("utf-8")),
        "manifest_sha256": _PRODUCTION_SHA256(manifest_raw),
        "package_versions": packages,
    }
    return {
        **body,
        "effective_fingerprint_sha256": _PRODUCTION_SHA256(
            CI.canonical_bytes(body)),
    }


def _require_same_runtime(
        original: Mapping[str, Any], environment: Mapping[str, str],
        repo: Path) -> None:
    current = _PRODUCTION_RUNTIME_BINDING(environment, repo)
    if "_effective_julia" in original:
        current["_effective_julia"] = original["_effective_julia"]
    if _PRODUCTION_PUBLIC_RUNTIME(current) != _PRODUCTION_PUBLIC_RUNTIME(original):
        _reject("levels-5-13 runtime/project/depot binding changed during execution")


def _require_fresh_external_output(path: str | Path, repo: Path) -> Path:
    try:
        direct = Path(path).absolute()
        parent = direct.parent
        resolved = parent.resolve() / direct.name
    except (OSError, TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 output path is malformed") from exc
    if (
            direct != resolved or direct.exists() or direct.is_symlink() or
            parent.is_symlink() or not parent.is_dir() or
            os.path.commonpath([str(repo), str(resolved)]) == str(repo)):
        _reject("levels-5-13 output must be fresh, external, and nonsymlinked")
    return resolved


def _require_existing_external_output(path: str | Path, repo: Path) -> Path:
    direct = Path(path).absolute()
    resolved = direct.resolve()
    if (
            direct != resolved or direct.is_symlink() or not direct.is_dir() or
            os.path.commonpath([str(repo), str(resolved)]) == str(repo)):
        _reject("durable levels-5-13 output is unavailable or inside the repo")
    return resolved


def _require_output_disjoint(
        output: Path, runtime: Mapping[str, Any],
        prior: Path | None = None) -> None:
    depot = Path(runtime["_scientific_environment"]["JULIA_DEPOT_PATH"])
    if os.path.commonpath([str(depot), str(output)]) == str(depot):
        _reject("levels-5-13 output must be outside the Julia runtime depot")
    if prior is not None and (
            os.path.commonpath([str(prior), str(output)]) == str(prior) or
            os.path.commonpath([str(output), str(prior)]) == str(output)):
        _reject("durable reopen output must be disjoint from its prior output")


def _run_julia(
        command: list[str], stdout_path: Path, stderr_path: Path,
        environment: Mapping[str, str]) -> dict[str, int]:
    started_wall = time.perf_counter_ns()
    started_cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
    try:
        stdout_descriptor = os.open(
            stdout_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        stderr_descriptor = os.open(
            stderr_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with (
                os.fdopen(stdout_descriptor, "wb") as stdout,
                os.fdopen(stderr_descriptor, "wb") as stderr):
            completed = _PRODUCTION_SUBPROCESS_RUN(
                command, cwd=_PRODUCTION_REPOSITORY, env=dict(environment),
                stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                check=False)
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 Julia stage could not be launched") from exc
    ended_cpu = resource.getrusage(resource.RUSAGE_CHILDREN)
    if completed.returncode != 0:
        _reject("levels-5-13 Julia stage exited nonzero; diagnostics retained")
    return {
        "wall_nanoseconds": time.perf_counter_ns() - started_wall,
        "user_cpu_microseconds": int(
            (ended_cpu.ru_utime - started_cpu.ru_utime) * 1_000_000),
        "system_cpu_microseconds": int(
            (ended_cpu.ru_stime - started_cpu.ru_stime) * 1_000_000),
        "max_rss_native_units_after": int(ended_cpu.ru_maxrss),
    }


@lru_cache(maxsize=9)
def _expected_key_universes(level: int) -> tuple[
        frozenset[tuple[str, str, str, int]],
        frozenset[str], frozenset[str]]:
    if type(level) is not int or level not in _PRODUCTION_LEVELS:
        _reject("level is outside the frozen A1 family A0")
    outputs = {
        (left, right): _PRODUCTION_A0_FUSION_OUTPUTS(level, left, right)
        for left in range(level + 1)
        for right in range(level + 1)
    }
    n_keys = frozenset(
        (str(left), str(right), str(target), 1)
        for left in range(level + 1)
        for right in range(level + 1)
        for target in outputs[(left, right)])
    r_keys = frozenset(
        "%d|%d|%d" % (left, right, target)
        for left in range(1, level + 1)
        for right in range(1, level + 1)
        for target in outputs[(left, right)])
    f_keys = set()
    for a in range(1, level + 1):
        for b in range(1, level + 1):
            for c in range(1, level + 1):
                for e in outputs[(a, b)]:
                    for d in outputs[(e, c)]:
                        for f in outputs[(b, c)]:
                            if d in outputs[(a, f)]:
                                f_keys.add("%d|%d|%d|%d|%d|%d" % (
                                    a, b, c, d, e, f))
    counts = _PRODUCTION_EXPECTED_COUNTS[level]
    if (
            len(n_keys) != counts["fusion_nonzero_row_count"] or
            len(f_keys) != counts["all_nonunit_F_key_count"] or
            len(r_keys) != counts["all_nonunit_R_key_count"]):
        _reject("levels-5-13 complete key universe derivation changed")
    return n_keys, frozenset(f_keys), r_keys


def _validate_primary(document: dict[str, Any], level: int) -> dict[str, Any]:
    if type(level) is not int or level not in _PRODUCTION_LEVELS:
        _reject("primary level is outside the frozen family")
    try:
        _PRODUCTION_A1_VALIDATE_PRIMARY(document, expected_level=level)
    except (TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 primary output failed exact validation") from exc
    coverage = document["coverage"]
    spec = document["spec"]
    expected_n, expected_f, expected_r = _PRODUCTION_EXPECTED_KEY_UNIVERSES(
        level)
    counts = _PRODUCTION_EXPECTED_COUNTS[level]
    actual_n = [tuple(row) for row in spec["N"]]
    if coverage != {
            "fusion_nonzero_row_count": counts["fusion_nonzero_row_count"],
            "required_all_nonunit_F_key_count":
                counts["all_nonunit_F_key_count"],
            "emitted_all_nonunit_F_key_count":
                counts["all_nonunit_F_key_count"],
            "required_all_nonunit_R_key_count":
                counts["all_nonunit_R_key_count"],
            "emitted_all_nonunit_R_key_count":
                counts["all_nonunit_R_key_count"]} or (
            len(actual_n) != counts["fusion_nonzero_row_count"] or
            frozenset(actual_n) != expected_n or
            len(spec["F"]) != counts["all_nonunit_F_key_count"] or
            frozenset(spec["F"]) != expected_f or
            len(spec["R"]) != counts["all_nonunit_R_key_count"] or
            frozenset(spec["R"]) != expected_r):
        _reject("levels-5-13 primary output changed the complete denominator")
    return document


def _canonicalize_primary(
        document: dict[str, Any], level: int) -> dict[str, Any]:
    validated = _PRODUCTION_VALIDATE_PRIMARY(document, level)
    validated["spec"]["N"] = sorted(
        validated["spec"]["N"],
        key=lambda row: (int(row[0]), int(row[1]), int(row[2]), row[3]))
    return validated


def _validate_replay(
        document: dict[str, Any], level: int) -> dict[str, Any]:
    if type(level) is not int or level not in _PRODUCTION_LEVELS:
        _reject("replay level is outside the frozen family")
    expected = {
        "schema": _PRODUCTION_REPLAY_SCHEMA,
        "level": level,
        "categorical_rank": level + 1,
        **_PRODUCTION_EXPECTED_COUNTS[level],
        "primary_full_table_compared": True,
        "independent_formula_reconstruction_passed": True,
        "general_closed_object_verifier_invocation_count": 1,
        "pentagon_passed": True,
        "both_hexagons_passed": True,
        "modular_class": "MTC_pseudounitary",
        "release_identity_consumed": False,
        "family_member_identity_constructed": False,
        "serialized_result_scientific_authority": False,
        "serialized_result_release_authority": False,
        "serialized_result_product_authority": False,
    }
    if document != expected:
        _reject("levels-5-13 independent replay output changed")
    return document


def _schema_validator() -> jsonschema.Draft202012Validator:
    schema = _PRODUCTION_LOAD_JSON(_PRODUCTION_SCHEMA_PATH, canonical=False)
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
    except jsonschema.SchemaError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 result schema is invalid") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_result_core(document: dict[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "levels-5-13 result fails its strict schema") from exc
    if (
            exact["manifest_id"] != _PRODUCTION_A0_LOAD()["manifest_id"] or
            exact["levels"] != list(_PRODUCTION_LEVELS) or
            exact["family_aggregate"] != _PRODUCTION_AGGREGATE_COUNTS or
            [row["relative_path"] for row in
             exact["execution_binding"]["source_files"]] !=
                list(_PRODUCTION_SOURCE_FILES) or
            any(value is not False for value in
                exact["authority_boundaries"].values()) or
            exact["execution"]["listed_level_count"] !=
                len(_PRODUCTION_LEVELS) or
            exact["execution"]["independent_full_formula_reconstruction_count"] !=
                len(_PRODUCTION_LEVELS) or
            exact["execution"]["general_closed_object_verifier_invocation_count"] !=
                len(_PRODUCTION_LEVELS) or
            exact["execution"]["live_runtime_observation_count"] != 2 or
            exact["execution"]["live_runtime_pre_post_equal"] is not True or
            exact["execution"]["resource_or_key_cap_applied"] is not False or
            exact["execution"]["full_replay_performed"] is not True or
            exact["execution"]["hashes_are_integrity_only_not_proof"] is not True):
        _reject("levels-5-13 result changed its exact scientific boundary")
    expected_primary = (
        len(_PRODUCTION_LEVELS)
        if exact["mode"] == _PRODUCTION_RUN_MODE else 0)
    if exact["execution"]["primary_full_materialization_count"] != expected_primary:
        _reject("levels-5-13 result changed the primary execution count")
    if [member["level"] for member in exact["members"]] != list(
            _PRODUCTION_LEVELS):
        _reject("levels-5-13 result changed the ordered member denominator")
    for member in exact["members"]:
        level = member["level"]
        if (
                member["categorical_rank"] != level + 1 or
                any(member[key] != value for key, value in
                    _PRODUCTION_EXPECTED_COUNTS[level].items()) or
                member["primary_full_materialization_count"] !=
                    (1 if expected_primary else 0) or
                member["independent_full_formula_reconstruction_count"] != 1 or
                member["general_closed_object_verifier_invocation_count"] != 1 or
                (member["telemetry"]["primary"] is None) !=
                    (expected_primary == 0)):
            _reject("levels-5-13 member result changed its exact boundary")
    return exact


def _attempt_document(
        *, mode: str, commit: str, stage: str,
        final_result_published: bool) -> dict[str, Any]:
    return {
        "schema": _PRODUCTION_ATTEMPT_SCHEMA,
        "mode": mode,
        "expected_commit": commit,
        "stage": stage,
        "final_result_published": final_result_published,
        "failure_or_resource_stop_disposition": (
            "INCOMPLETE_OPERATIONAL" if not final_result_published else None),
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }


def _validate_attempt(
        document: dict[str, Any], *, mode: str, commit: str,
        result_exists: bool) -> dict[str, Any]:
    expected = _PRODUCTION_ATTEMPT_DOCUMENT(
        mode=mode, commit=commit,
        stage="COMPLETE" if result_exists else document.get("stage", ""),
        final_result_published=result_exists)
    if result_exists:
        if document != expected:
            _reject("levels-5-13 complete attempt envelope changed")
    elif (
            document.get("schema") != expected["schema"] or
            document.get("mode") != mode or
            document.get("expected_commit") != commit or
            document.get("final_result_published") is not False or
            document.get("failure_or_resource_stop_disposition") !=
                "INCOMPLETE_OPERATIONAL"):
        _reject("levels-5-13 incomplete attempt envelope changed")
    return document


def _publish_attempt(
        output: Path, *, mode: str, commit: str, stage: str,
        final_result_published: bool) -> None:
    result_exists = (output / _PRODUCTION_RESULT_FILE).is_file()
    if final_result_published is not result_exists:
        _reject("levels-5-13 attempt completion flag differs from result existence")
    _PRODUCTION_ATOMIC_JSON(
        output / _PRODUCTION_ATTEMPT_FILE,
        _PRODUCTION_ATTEMPT_DOCUMENT(
            mode=mode, commit=commit, stage=stage,
            final_result_published=final_result_published))


def _failure(output: Path, *, mode: str, stage: str, error: BaseException) -> None:
    result_exists = (output / _PRODUCTION_RESULT_FILE).is_file()
    document = {
        "schema": _PRODUCTION_FAILURE_SCHEMA,
        "mode": mode,
        "stage": stage,
        "error_class": type(error).__name__,
        "error_message": str(error),
        "disposition": "INCOMPLETE_OPERATIONAL",
        "partial_files_retained": True,
        "final_result_published": result_exists,
        "scientific_authority": False,
        "release_authority": False,
        "product_authority": False,
    }
    try:
        _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_FAILURE_FILE, document)
    except Exception:
        pass


def _result_body(
        *, mode: str, commit: str, source_bindings: list[dict[str, Any]],
        runtime: Mapping[str, Any], primary_root: Path, replay_root: Path,
        telemetry: Mapping[int, Mapping[str, Any]],
        prior_result_sha256: str | None) -> dict[str, Any]:
    members = []
    for level in _PRODUCTION_LEVELS:
        primary_member = primary_root / _PRODUCTION_MEMBERS_DIR / (
            "level-%04d" % level)
        replay_member = replay_root / _PRODUCTION_MEMBERS_DIR / (
            "level-%04d" % level)
        primary_raw_byte_count, primary_raw_sha256 = _PRODUCTION_FILE_DIGEST(
            primary_member / _PRODUCTION_PRIMARY_RAW_FILE)
        primary_byte_count, primary_sha256 = _PRODUCTION_FILE_DIGEST(
            primary_member / _PRODUCTION_PRIMARY_FILE)
        replay_byte_count, replay_sha256 = _PRODUCTION_FILE_DIGEST(
            replay_member / _PRODUCTION_REPLAY_FILE)
        member_telemetry = telemetry[level]
        members.append({
            "level": level,
            "categorical_rank": level + 1,
            **_PRODUCTION_EXPECTED_COUNTS[level],
            "artifacts": {
                "primary_raw_output_sha256": primary_raw_sha256,
                "primary_raw_output_byte_count": primary_raw_byte_count,
                "primary_output_sha256": primary_sha256,
                "primary_output_byte_count": primary_byte_count,
                "independent_replay_sha256": replay_sha256,
                "independent_replay_byte_count": replay_byte_count,
            },
            "primary_full_materialization_count": (
                1 if mode == _PRODUCTION_RUN_MODE else 0),
            "independent_full_formula_reconstruction_count": 1,
            "general_closed_object_verifier_invocation_count": 1,
            "telemetry": {
                "primary": _copy_exact(member_telemetry.get("primary")),
                "independent_replay": _copy_exact(
                    member_telemetry["independent_replay"]),
                "telemetry_verdict_inert": True,
            },
        })
    return {
        "schema": _PRODUCTION_RESULT_SCHEMA,
        "mode": mode,
        "manifest_id": _PRODUCTION_A0_LOAD()["manifest_id"],
        "exact_commit": commit,
        "levels": list(_PRODUCTION_LEVELS),
        "family_aggregate": _copy_exact(_PRODUCTION_AGGREGATE_COUNTS),
        "prior_result_sha256": prior_result_sha256,
        "members": members,
        "execution_binding": {
            "source_files": _copy_exact(source_bindings),
            "runtime": _PRODUCTION_PUBLIC_RUNTIME(runtime),
        },
        "execution": {
            "source_blind_environment": True,
            "external_database_available_to_process": False,
            "listed_level_count": len(_PRODUCTION_LEVELS),
            "primary_full_materialization_count": (
                len(_PRODUCTION_LEVELS)
                if mode == _PRODUCTION_RUN_MODE else 0),
            "independent_full_formula_reconstruction_count":
                len(_PRODUCTION_LEVELS),
            "general_closed_object_verifier_invocation_count":
                len(_PRODUCTION_LEVELS),
            "live_runtime_observation_count": 2,
            "live_runtime_pre_post_equal": True,
            "complete_primary_N_F_R_compared": True,
            "full_replay_performed": True,
            "resource_or_key_cap_applied": False,
            "timeout_applied": False,
            "partial_success_permitted": False,
            "release_identity_consumed": False,
            "family_member_identity_constructed": False,
            "hashes_are_integrity_only_not_proof": True,
            "serialized_result_can_mint_capability": False,
            "serialized_result_records_capability_mint": False,
            "sealed_process_local_capability_required_for_positive_use": True,
        },
        "authority_boundaries": {
            field: False for field in _PRODUCTION_FALSE_AUTHORITIES
        },
    }


def _replay_command(
        runtime: Mapping[str, Any], level: int, primary: Path) -> list[str]:
    return [
        runtime["_julia_locator"], "--startup-file=no", "--history-file=no",
        "--project=" + str(_PRODUCTION_PROJECT),
        str(_PRODUCTION_REPLAY_ADAPTER), str(level), str(primary),
    ]


def _execute_real_core(
        *, repo: str | Path, expected_commit: str, output_dir: str | Path,
        environment: Mapping[str, str] | None = None
        ) -> dict[str, Any]:
    environment = dict(os.environ if environment is None else environment)
    root, bindings = _PRODUCTION_REQUIRE_COMMIT(repo, expected_commit)
    runtime = _PRODUCTION_RUNTIME_BINDING(environment, root)
    manifest = _PRODUCTION_A0_LOAD()
    if [point["level"] for point in
            manifest["body"]["selection_contract"]["parameter_points"]] != list(
                _PRODUCTION_LEVELS):
        _reject("levels-5-13 A0 parameter denominator changed")
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(output_dir, root)
    _PRODUCTION_REQUIRE_OUTPUT_DISJOINT(output, runtime)
    output.mkdir(mode=0o700)
    _PRODUCTION_FSYNC_DIRECTORY(output.parent)
    stage = "OUTPUT_CREATED"
    _PRODUCTION_PUBLISH_ATTEMPT(
        output, mode=_PRODUCTION_RUN_MODE,
        commit=expected_commit, stage=stage, final_result_published=False)
    try:
        runtime_before = _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root)
        runtime["_effective_julia"] = runtime_before
        stage = "LIVE_RUNTIME_PREOBSERVED"
        members_root = output / _PRODUCTION_MEMBERS_DIR
        members_root.mkdir(mode=0o700)
        _PRODUCTION_FSYNC_DIRECTORY(output)
        telemetry: dict[int, dict[str, Any]] = {}
        for level in _PRODUCTION_LEVELS:
            member = members_root / ("level-%04d" % level)
            member.mkdir(mode=0o700)
            _PRODUCTION_FSYNC_DIRECTORY(members_root)
            primary_temporary = member / (
                "." + _PRODUCTION_PRIMARY_RAW_FILE + ".incomplete")
            primary_raw_path = member / _PRODUCTION_PRIMARY_RAW_FILE
            primary_path = member / _PRODUCTION_PRIMARY_FILE
            replay_temporary = member / (
                "." + _PRODUCTION_REPLAY_FILE + ".incomplete")
            replay_path = member / _PRODUCTION_REPLAY_FILE
            stage = "LEVEL_%04d_PRIMARY_RUNNING" % level
            primary_telemetry = _PRODUCTION_RUN_JULIA(
                [
                    runtime["_julia_locator"], "--startup-file=no",
                    "--history-file=no", "--project=" + str(_PRODUCTION_PROJECT),
                    str(_PRODUCTION_PRIMARY_SCRIPT), str(level),
                ],
                primary_temporary, member / _PRODUCTION_PRIMARY_STDERR_FILE,
                runtime["_scientific_environment"])
            primary = _PRODUCTION_CANONICALIZE_PRIMARY(
                _PRODUCTION_LOAD_JSON(primary_temporary, canonical=False), level)
            _PRODUCTION_PUBLISH_EXISTING_FILE(primary_temporary, primary_raw_path)
            _PRODUCTION_ATOMIC_JSON(primary_path, primary)
            del primary
            stage = "LEVEL_%04d_REPLAY_RUNNING" % level
            replay_telemetry = _PRODUCTION_RUN_JULIA(
                _PRODUCTION_REPLAY_COMMAND(runtime, level, primary_path),
                replay_temporary, member / _PRODUCTION_REPLAY_STDERR_FILE,
                runtime["_scientific_environment"])
            replay = _PRODUCTION_VALIDATE_REPLAY(
                _PRODUCTION_LOAD_JSON(replay_temporary, canonical=False), level)
            _PRODUCTION_ATOMIC_JSON(replay_path, replay)
            replay_temporary.unlink()
            telemetry[level] = {
                "primary": primary_telemetry,
                "independent_replay": replay_telemetry,
            }
            stage = "LEVEL_%04d_COMPLETE" % level
            _PRODUCTION_PUBLISH_ATTEMPT(
                output, mode=_PRODUCTION_RUN_MODE,
                commit=expected_commit, stage=stage,
                final_result_published=False)
        stage = "ALL_MEMBERS_INDEPENDENTLY_REPLAYED"
        _PRODUCTION_REQUIRE_SAME_RUNTIME(runtime, environment, root)
        runtime_after = _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root)
        if runtime_after != runtime_before:
            _reject("live Julia runtime changed between pre/post observations")
        end_root, end_bindings = _PRODUCTION_REQUIRE_COMMIT(
            repo, expected_commit)
        if end_root != root or end_bindings != bindings:
            _reject("levels-5-13 exact checkout changed during execution")
        result = _PRODUCTION_RESULT_BODY(
            mode=_PRODUCTION_RUN_MODE, commit=expected_commit,
            source_bindings=bindings, runtime=runtime,
            primary_root=output, replay_root=output, telemetry=telemetry,
            prior_result_sha256=None)
        _PRODUCTION_VALIDATE_RESULT_CORE(result)
        _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_RESULT_FILE, result)
        _PRODUCTION_PUBLISH_ATTEMPT(
            output, mode=_PRODUCTION_RUN_MODE,
            commit=expected_commit, stage="COMPLETE",
            final_result_published=True)
        return result
    except BaseException as exc:
        _PRODUCTION_FAILURE(
            output, mode=_PRODUCTION_RUN_MODE,
            stage=stage, error=exc)
        raise


def _reopen_full_core(
        *, repo: str | Path, expected_commit: str,
        prior_output_dir: str | Path, output_dir: str | Path,
        environment: Mapping[str, str] | None = None
        ) -> dict[str, Any]:
    environment = dict(os.environ if environment is None else environment)
    root, bindings = _PRODUCTION_REQUIRE_COMMIT(repo, expected_commit)
    runtime = _PRODUCTION_RUNTIME_BINDING(environment, root)
    prior = _PRODUCTION_REQUIRE_EXISTING_OUTPUT(prior_output_dir, root)
    output = _PRODUCTION_REQUIRE_FRESH_OUTPUT(output_dir, root)
    _PRODUCTION_REQUIRE_OUTPUT_DISJOINT(output, runtime, prior)
    expected_prior_entries = {
        _PRODUCTION_MEMBERS_DIR, _PRODUCTION_ATTEMPT_FILE,
        _PRODUCTION_RESULT_FILE,
    }
    try:
        prior_entries = set(os.listdir(prior))
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "durable levels-5-13 prior output cannot be listed") from exc
    if prior_entries != expected_prior_entries:
        _reject("durable levels-5-13 prior output topology changed")
    members_root = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
        prior, _PRODUCTION_MEMBERS_DIR,
        "durable levels-5-13 member root")
    expected_member_names = {
        "level-%04d" % level for level in _PRODUCTION_LEVELS}
    try:
        actual_member_names = set(os.listdir(members_root))
    except OSError as exc:
        raise A1Levels5Through13FamilyRealRejected(
            "durable levels-5-13 member root cannot be listed") from exc
    if actual_member_names != expected_member_names:
        _reject("durable levels-5-13 member directory set changed")
    prior_result_path = _PRODUCTION_REQUIRE_CONTAINED_REGULAR_FILE(
        prior, _PRODUCTION_RESULT_FILE, "durable levels-5-13 result")
    prior_attempt_path = _PRODUCTION_REQUIRE_CONTAINED_REGULAR_FILE(
        prior, _PRODUCTION_ATTEMPT_FILE, "durable levels-5-13 attempt")
    if os.path.lexists(prior / _PRODUCTION_FAILURE_FILE):
        _reject("durable levels-5-13 prior output contains a failure record")
    prior_attempt = _PRODUCTION_VALIDATE_ATTEMPT(
        _PRODUCTION_LOAD_JSON(prior_attempt_path, canonical=True),
        mode=_PRODUCTION_RUN_MODE, commit=expected_commit,
        result_exists=prior_result_path.is_file())
    prior_result = _PRODUCTION_VALIDATE_RESULT_CORE(
        _PRODUCTION_LOAD_JSON(prior_result_path, canonical=True))
    if (
            prior_result["mode"] != _PRODUCTION_RUN_MODE or
            prior_result["exact_commit"] != expected_commit or
            prior_result["execution_binding"]["source_files"] != bindings):
        _reject("durable levels-5-13 prior result binding changed")
    if (
            prior_attempt["stage"] != "COMPLETE" or
            prior_attempt["final_result_published"] is not True):
        _reject("durable levels-5-13 prior attempt is not complete")
    primary_paths: dict[int, Path] = {}
    for member_result in prior_result["members"]:
        level = member_result["level"]
        member = _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY(
            members_root, "level-%04d" % level,
            "durable levels-5-13 member directory")
        expected_components = {
            _PRODUCTION_PRIMARY_RAW_FILE, _PRODUCTION_PRIMARY_FILE,
            _PRODUCTION_PRIMARY_STDERR_FILE, _PRODUCTION_REPLAY_FILE,
            _PRODUCTION_REPLAY_STDERR_FILE,
        }
        try:
            actual_components = set(os.listdir(member))
        except OSError as exc:
            raise A1Levels5Through13FamilyRealRejected(
                "durable levels-5-13 member cannot be listed") from exc
        if actual_components != expected_components:
            _reject("durable levels-5-13 member components changed")
        components = {
            name: _PRODUCTION_REQUIRE_CONTAINED_REGULAR_FILE(
                member, name, "durable levels-5-13 member component")
            for name in expected_components
        }
        primary_raw_path = components[_PRODUCTION_PRIMARY_RAW_FILE]
        primary_path = components[_PRODUCTION_PRIMARY_FILE]
        prior_replay_path = components[_PRODUCTION_REPLAY_FILE]
        primary_paths[level] = primary_path
        raw_byte_count, raw_sha256 = _PRODUCTION_FILE_DIGEST(primary_raw_path)
        primary_byte_count, primary_sha256 = _PRODUCTION_FILE_DIGEST(primary_path)
        replay_byte_count, replay_sha256 = _PRODUCTION_FILE_DIGEST(
            prior_replay_path)
        artifacts = member_result["artifacts"]
        if (
                raw_sha256 != artifacts["primary_raw_output_sha256"] or
                raw_byte_count != artifacts["primary_raw_output_byte_count"] or
                primary_sha256 != artifacts["primary_output_sha256"] or
                primary_byte_count != artifacts["primary_output_byte_count"] or
                replay_sha256 != artifacts["independent_replay_sha256"] or
                replay_byte_count != artifacts["independent_replay_byte_count"]):
            _reject("durable levels-5-13 member artifact bytes changed")
        raw_primary = _PRODUCTION_CANONICALIZE_PRIMARY(
            _PRODUCTION_LOAD_JSON(primary_raw_path, canonical=False), level)
        if _PRODUCTION_SHA256(
                _PRODUCTION_CI_CANONICAL_BYTES(raw_primary) + b"\n") != primary_sha256:
            _reject("durable raw primary does not canonicalize to durable primary")
        del raw_primary
        _PRODUCTION_VALIDATE_PRIMARY(
            _PRODUCTION_LOAD_JSON(primary_path, canonical=True), level)
        _PRODUCTION_VALIDATE_REPLAY(
            _PRODUCTION_LOAD_JSON(prior_replay_path, canonical=True), level)

    output.mkdir(mode=0o700)
    _PRODUCTION_FSYNC_DIRECTORY(output.parent)
    stage = "PRIOR_DURABLE_ENVELOPE_VALIDATED"
    _PRODUCTION_PUBLISH_ATTEMPT(
        output, mode=_PRODUCTION_REOPEN_MODE, commit=expected_commit,
        stage=stage, final_result_published=False)
    try:
        runtime_before = _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root)
        runtime["_effective_julia"] = runtime_before
        if (
                prior_result["execution_binding"]["runtime"] !=
                _PRODUCTION_PUBLIC_RUNTIME(runtime)):
            _reject("durable live Julia runtime differs from prior execution")
        stage = "LIVE_RUNTIME_PREOBSERVED"
        output_members_root = output / _PRODUCTION_MEMBERS_DIR
        output_members_root.mkdir(mode=0o700)
        _PRODUCTION_FSYNC_DIRECTORY(output)
        telemetry = {}
        for level in _PRODUCTION_LEVELS:
            member = output_members_root / ("level-%04d" % level)
            member.mkdir(mode=0o700)
            _PRODUCTION_FSYNC_DIRECTORY(output_members_root)
            primary_path = primary_paths[level]
            replay_temporary = member / (
                "." + _PRODUCTION_REPLAY_FILE + ".incomplete")
            replay_path = member / _PRODUCTION_REPLAY_FILE
            stage = "LEVEL_%04d_FRESH_REPLAY_RUNNING" % level
            replay_telemetry = _PRODUCTION_RUN_JULIA(
                _PRODUCTION_REPLAY_COMMAND(runtime, level, primary_path),
                replay_temporary, member / _PRODUCTION_REPLAY_STDERR_FILE,
                runtime["_scientific_environment"])
            replay = _PRODUCTION_VALIDATE_REPLAY(
                _PRODUCTION_LOAD_JSON(replay_temporary, canonical=False), level)
            _PRODUCTION_ATOMIC_JSON(replay_path, replay)
            replay_temporary.unlink()
            telemetry[level] = {"independent_replay": replay_telemetry}
            stage = "LEVEL_%04d_FRESH_REPLAY_COMPLETE" % level
            _PRODUCTION_PUBLISH_ATTEMPT(
                output, mode=_PRODUCTION_REOPEN_MODE, commit=expected_commit,
                stage=stage, final_result_published=False)
        stage = "ALL_MEMBERS_FRESHLY_REPLAYED"
        _PRODUCTION_REQUIRE_SAME_RUNTIME(runtime, environment, root)
        runtime_after = _PRODUCTION_OBSERVE_LIVE_JULIA(runtime, root)
        if runtime_after != runtime_before:
            _reject("live Julia runtime changed during durable reopen")
        _, end_bindings = _PRODUCTION_REQUIRE_COMMIT(repo, expected_commit)
        if end_bindings != bindings:
            _reject("levels-5-13 exact checkout changed during durable reopen")
        result = _PRODUCTION_RESULT_BODY(
            mode=_PRODUCTION_REOPEN_MODE, commit=expected_commit,
            source_bindings=bindings, runtime=runtime,
            primary_root=prior, replay_root=output, telemetry=telemetry,
            prior_result_sha256=_PRODUCTION_SHA256(
                prior_result_path.read_bytes()))
        _PRODUCTION_VALIDATE_RESULT_CORE(result)
        _PRODUCTION_ATOMIC_JSON(output / _PRODUCTION_RESULT_FILE, result)
        _PRODUCTION_PUBLISH_ATTEMPT(
            output, mode=_PRODUCTION_REOPEN_MODE, commit=expected_commit,
            stage="COMPLETE", final_result_published=True)
        return result
    except BaseException as exc:
        _PRODUCTION_FAILURE(
            output, mode=_PRODUCTION_REOPEN_MODE, stage=stage, error=exc)
        raise


def _argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=str(REPO))
    parser.add_argument("--expected-commit", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument(
        "--run-real-a1-levels-5-13", action="store_true",
        help="explicitly authorize the complete exact levels-5-13 execution")
    subparsers = parser.add_subparsers(dest="mode", required=True)
    subparsers.add_parser("run")
    reopen = subparsers.add_parser("reopen")
    reopen.add_argument("--prior-output-dir", required=True)
    return parser


_PRODUCTION_SHA256 = _sha256
_PRODUCTION_FILE_DIGEST = _file_digest
_PRODUCTION_FSYNC_DIRECTORY = _fsync_directory
_PRODUCTION_REQUIRE_CONTAINED_DIRECTORY = _require_contained_directory
_PRODUCTION_REQUIRE_CONTAINED_REGULAR_FILE = _require_contained_regular_file
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_WRITE_NEW = _write_new
_PRODUCTION_ATOMIC_JSON = _atomic_json
_PRODUCTION_PUBLISH_EXISTING_FILE = _publish_existing_file
_PRODUCTION_LOAD_JSON = _load_json
_PRODUCTION_GIT = _git
_PRODUCTION_FILE_BINDING = _file_binding
_PRODUCTION_REQUIRE_COMMIT = _require_clean_detached_commit
_PRODUCTION_PATH_IDENTITY = _path_identity
_PRODUCTION_RUNTIME_BINDING = _runtime_binding
_PRODUCTION_PUBLIC_RUNTIME = _public_runtime
_PRODUCTION_MANIFEST_PACKAGE_VERSION = _manifest_package_version
_PRODUCTION_OBSERVE_LIVE_JULIA = _observe_live_julia
_PRODUCTION_REQUIRE_SAME_RUNTIME = _require_same_runtime
_PRODUCTION_REQUIRE_FRESH_OUTPUT = _require_fresh_external_output
_PRODUCTION_REQUIRE_EXISTING_OUTPUT = _require_existing_external_output
_PRODUCTION_REQUIRE_OUTPUT_DISJOINT = _require_output_disjoint
_PRODUCTION_RUN_JULIA = _run_julia
_PRODUCTION_EXPECTED_KEY_UNIVERSES = _expected_key_universes
_PRODUCTION_A1_VALIDATE_PRIMARY = A1.validate_primary_output
_PRODUCTION_VALIDATE_PRIMARY = _validate_primary
_PRODUCTION_CANONICALIZE_PRIMARY = _canonicalize_primary
_PRODUCTION_VALIDATE_REPLAY = _validate_replay
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_RESULT_CORE = _validate_result_core
_PRODUCTION_ATTEMPT_DOCUMENT = _attempt_document
_PRODUCTION_VALIDATE_ATTEMPT = _validate_attempt
_PRODUCTION_PUBLISH_ATTEMPT = _publish_attempt
_PRODUCTION_FAILURE = _failure
_PRODUCTION_RESULT_BODY = _result_body
_PRODUCTION_REPLAY_COMMAND = _replay_command
_PRODUCTION_EXECUTE_REAL_CORE = _execute_real_core
_PRODUCTION_REOPEN_FULL_CORE = _reopen_full_core
_PRODUCTION_ARGUMENT_PARSER = _argument_parser
_PRODUCTION_HASHLIB_SHA256 = hashlib.sha256
_PRODUCTION_SUBPROCESS_RUN = subprocess.run
_PRODUCTION_GETPID = os.getpid
_PRODUCTION_TOML_LOADS = tomllib.loads
_PRODUCTION_COPY_COPY = copy.copy
_PRODUCTION_COPY_DEEPCOPY = copy.deepcopy
_PRODUCTION_PICKLE_DUMPS = pickle.dumps
_PRODUCTION_FORK = os.fork
_PRODUCTION_WAITPID = os.waitpid
_PRODUCTION_PROCESS_EXIT = os._exit
_PRODUCTION_WIFEXITED = os.WIFEXITED
_PRODUCTION_WEXITSTATUS = os.WEXITSTATUS
_PRODUCTION_A0_LOAD = A0.load_manifest
_PRODUCTION_A0_FUSION_OUTPUTS = A0._fusion_outputs
_PRODUCTION_CI_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_CI_CANONICAL_JSON = CI.canonical_json
_PRODUCTION_CI_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_SCHEMA_PATH = _FROZEN_SCHEMA_PATH
_PRODUCTION_PRIMARY_SCRIPT = _FROZEN_PRIMARY_SCRIPT
_PRODUCTION_REPLAY_ADAPTER = _FROZEN_REPLAY_ADAPTER
_PRODUCTION_PROJECT = _FROZEN_PROJECT
_PRODUCTION_REPOSITORY = REPO.resolve()
_PRODUCTION_HEX40 = _HEX40
_PRODUCTION_LEVELS = LEVELS
_PRODUCTION_EXPECTED_COUNTS = EXPECTED_COUNTS
_PRODUCTION_AGGREGATE_COUNTS = AGGREGATE_COUNTS
_PRODUCTION_MEMBERS_DIR = MEMBERS_DIR
_PRODUCTION_RESULT_SCHEMA = RESULT_SCHEMA
_PRODUCTION_FAILURE_SCHEMA = FAILURE_SCHEMA
_PRODUCTION_REPLAY_SCHEMA = REPLAY_SCHEMA
_PRODUCTION_ATTEMPT_SCHEMA = ATTEMPT_SCHEMA
_PRODUCTION_CAPABILITY_SCHEMA = CAPABILITY_SCHEMA
_PRODUCTION_CAPABILITY_CONTROLS_SCHEMA = CAPABILITY_CONTROLS_SCHEMA
_PRODUCTION_RUN_MODE = RUN_MODE
_PRODUCTION_REOPEN_MODE = REOPEN_MODE
_PRODUCTION_PRIMARY_FILE = PRIMARY_FILE
_PRODUCTION_PRIMARY_RAW_FILE = PRIMARY_RAW_FILE
_PRODUCTION_PRIMARY_STDERR_FILE = PRIMARY_STDERR_FILE
_PRODUCTION_REPLAY_FILE = REPLAY_FILE
_PRODUCTION_REPLAY_STDERR_FILE = REPLAY_STDERR_FILE
_PRODUCTION_RESULT_FILE = RESULT_FILE
_PRODUCTION_ATTEMPT_FILE = ATTEMPT_FILE
_PRODUCTION_FAILURE_FILE = FAILURE_FILE
_PRODUCTION_SOURCE_FILES = _SOURCE_FILES
_PRODUCTION_FORBIDDEN_SOURCE_ENVIRONMENT = _FORBIDDEN_SOURCE_ENVIRONMENT
_PRODUCTION_FALSE_AUTHORITIES = _FALSE_AUTHORITIES

_PROTOCOL_VALUES = (
    RESULT_SCHEMA, FAILURE_SCHEMA, REPLAY_SCHEMA, ATTEMPT_SCHEMA,
    CAPABILITY_SCHEMA, CAPABILITY_CONTROLS_SCHEMA, RUN_MODE, REOPEN_MODE,
    PRIMARY_FILE, PRIMARY_RAW_FILE, PRIMARY_STDERR_FILE, REPLAY_FILE,
    REPLAY_STDERR_FILE, RESULT_FILE, ATTEMPT_FILE, FAILURE_FILE,
    tuple(_SOURCE_FILES), tuple(sorted(_FORBIDDEN_SOURCE_ENVIRONMENT)),
    tuple(_FALSE_AUTHORITIES), _HEX40.pattern, _HEX40.flags,
)

_INTERNAL_EXPECTED = (
    _reject, _sha256, _file_digest, _fsync_directory,
    _require_contained_directory, _require_contained_regular_file,
    _copy_exact, _write_new, _atomic_json,
    _publish_existing_file, _load_json, _git, _file_binding,
    _require_clean_detached_commit, _path_identity, _runtime_binding,
    _public_runtime, _manifest_package_version, _observe_live_julia,
    _require_same_runtime,
    _require_fresh_external_output, _require_existing_external_output,
    _require_output_disjoint, _run_julia, _expected_key_universes,
    _validate_primary, _canonicalize_primary, _validate_replay, _schema_validator,
    _validate_result_core, _attempt_document, _validate_attempt,
    _publish_attempt, _failure, _result_body, _replay_command,
    _execute_real_core, _reopen_full_core, _argument_parser,
)
_EXTERNAL_EXPECTED = (
    A0.load_manifest, A0._fusion_outputs, A1.validate_primary_output,
    CI.canonical_bytes, CI.canonical_json, CI.loads_exact_json,
    jsonschema.Draft202012Validator, hashlib.sha256, subprocess.run,
    os.getpid, tomllib.loads,
    copy.copy, copy.deepcopy, pickle.dumps, os.fork, os.waitpid, os._exit,
    os.WIFEXITED, os.WEXITSTATUS,
)


def _make_guard(
        internal_expected: tuple[Any, ...], external_expected: tuple[Any, ...],
        source_files: tuple[str, ...], repository: Path,
        schema_path: Path, primary_script: Path,
        replay_adapter: Path, project: Path, levels: tuple[int, ...],
        expected_counts: Mapping[int, Mapping[str, int]],
        aggregate_counts: Mapping[str, int], members_dir: str,
        protocol_values: tuple[Any, ...]):
    frozen_internal = tuple(internal_expected)
    frozen_external = tuple(external_expected)
    frozen_source_files = tuple(source_files)
    frozen_repository = repository.resolve()
    frozen_schema_path = schema_path
    frozen_primary_script = primary_script
    frozen_replay_adapter = replay_adapter
    frozen_project = project
    frozen_levels = tuple(levels)
    frozen_expected_counts = tuple(
        (level, tuple(expected_counts[level].items())) for level in levels)
    frozen_aggregate_counts = tuple(aggregate_counts.items())
    frozen_members_dir = members_dir
    frozen_protocol_values = tuple(protocol_values)
    frozen_reject = _reject

    def guard(_self=None):
        if _self is not guard:
            frozen_reject("levels-5-13 performance guard is not self-bound")
        try:
            current_expected_counts = tuple(
                (level, tuple(counts.items()))
                for level, counts in EXPECTED_COUNTS.items())
            current_production_expected_counts = tuple(
                (level, tuple(counts.items()))
                for level, counts in _PRODUCTION_EXPECTED_COUNTS.items())
            current_aggregate_counts = tuple(AGGREGATE_COUNTS.items())
            current_production_aggregate_counts = tuple(
                _PRODUCTION_AGGREGATE_COUNTS.items())
        except (AttributeError, TypeError, ValueError):
            frozen_reject(
                "levels-5-13 performance count binding is malformed")
        direct_internal = (
            _reject, _sha256, _file_digest, _fsync_directory,
            _require_contained_directory, _require_contained_regular_file,
            _copy_exact, _write_new,
            _atomic_json, _publish_existing_file, _load_json, _git,
            _file_binding, _require_clean_detached_commit, _path_identity,
            _runtime_binding, _public_runtime, _manifest_package_version,
            _observe_live_julia,
            _require_same_runtime, _require_fresh_external_output,
            _require_existing_external_output, _require_output_disjoint,
            _run_julia, _expected_key_universes, _validate_primary,
            _canonicalize_primary,
            _validate_replay, _schema_validator, _validate_result_core,
            _attempt_document, _validate_attempt, _publish_attempt, _failure,
            _result_body, _replay_command,
            _execute_real_core, _reopen_full_core, _argument_parser,
        )
        alias_internal = (
            _reject, _PRODUCTION_SHA256, _PRODUCTION_FILE_DIGEST,
            _PRODUCTION_FSYNC_DIRECTORY,
            _PRODUCTION_REQUIRE_CONTAINED_DIRECTORY,
            _PRODUCTION_REQUIRE_CONTAINED_REGULAR_FILE,
            _PRODUCTION_COPY_EXACT,
            _PRODUCTION_WRITE_NEW, _PRODUCTION_ATOMIC_JSON,
            _PRODUCTION_PUBLISH_EXISTING_FILE, _PRODUCTION_LOAD_JSON,
            _PRODUCTION_GIT,
            _PRODUCTION_FILE_BINDING, _PRODUCTION_REQUIRE_COMMIT,
            _PRODUCTION_PATH_IDENTITY, _PRODUCTION_RUNTIME_BINDING,
            _PRODUCTION_PUBLIC_RUNTIME, _PRODUCTION_MANIFEST_PACKAGE_VERSION,
            _PRODUCTION_OBSERVE_LIVE_JULIA,
            _PRODUCTION_REQUIRE_SAME_RUNTIME,
            _PRODUCTION_REQUIRE_FRESH_OUTPUT,
            _PRODUCTION_REQUIRE_EXISTING_OUTPUT,
            _PRODUCTION_REQUIRE_OUTPUT_DISJOINT, _PRODUCTION_RUN_JULIA,
            _PRODUCTION_EXPECTED_KEY_UNIVERSES,
            _PRODUCTION_VALIDATE_PRIMARY, _PRODUCTION_CANONICALIZE_PRIMARY,
            _PRODUCTION_VALIDATE_REPLAY,
            _PRODUCTION_SCHEMA_VALIDATOR, _PRODUCTION_VALIDATE_RESULT_CORE,
            _PRODUCTION_ATTEMPT_DOCUMENT, _PRODUCTION_VALIDATE_ATTEMPT,
            _PRODUCTION_PUBLISH_ATTEMPT,
            _PRODUCTION_FAILURE, _PRODUCTION_RESULT_BODY,
            _PRODUCTION_REPLAY_COMMAND, _PRODUCTION_EXECUTE_REAL_CORE,
            _PRODUCTION_REOPEN_FULL_CORE, _PRODUCTION_ARGUMENT_PARSER,
        )
        direct_external = (
            A0.load_manifest, A0._fusion_outputs, A1.validate_primary_output,
            CI.canonical_bytes, CI.canonical_json, CI.loads_exact_json,
            jsonschema.Draft202012Validator, hashlib.sha256, subprocess.run,
            os.getpid, tomllib.loads, copy.copy, copy.deepcopy, pickle.dumps,
            os.fork, os.waitpid, os._exit, os.WIFEXITED, os.WEXITSTATUS,
        )
        alias_external = (
            _PRODUCTION_A0_LOAD, _PRODUCTION_A0_FUSION_OUTPUTS,
            _PRODUCTION_A1_VALIDATE_PRIMARY,
            _PRODUCTION_CI_CANONICAL_BYTES, _PRODUCTION_CI_CANONICAL_JSON,
            _PRODUCTION_CI_LOADS_EXACT_JSON,
            _PRODUCTION_JSONSCHEMA_VALIDATOR, _PRODUCTION_HASHLIB_SHA256,
            _PRODUCTION_SUBPROCESS_RUN,
            _PRODUCTION_GETPID, _PRODUCTION_TOML_LOADS,
            _PRODUCTION_COPY_COPY, _PRODUCTION_COPY_DEEPCOPY,
            _PRODUCTION_PICKLE_DUMPS, _PRODUCTION_FORK,
            _PRODUCTION_WAITPID, _PRODUCTION_PROCESS_EXIT,
            _PRODUCTION_WIFEXITED, _PRODUCTION_WEXITSTATUS,
        )
        direct_protocol_values = (
            RESULT_SCHEMA, FAILURE_SCHEMA, REPLAY_SCHEMA, ATTEMPT_SCHEMA,
            CAPABILITY_SCHEMA, CAPABILITY_CONTROLS_SCHEMA, RUN_MODE,
            REOPEN_MODE, PRIMARY_FILE, PRIMARY_RAW_FILE,
            PRIMARY_STDERR_FILE, REPLAY_FILE, REPLAY_STDERR_FILE, RESULT_FILE,
            ATTEMPT_FILE, FAILURE_FILE, tuple(_SOURCE_FILES),
            tuple(sorted(_FORBIDDEN_SOURCE_ENVIRONMENT)),
            tuple(_FALSE_AUTHORITIES), _HEX40.pattern, _HEX40.flags,
        )
        alias_protocol_values = (
            _PRODUCTION_RESULT_SCHEMA, _PRODUCTION_FAILURE_SCHEMA,
            _PRODUCTION_REPLAY_SCHEMA, _PRODUCTION_ATTEMPT_SCHEMA,
            _PRODUCTION_CAPABILITY_SCHEMA,
            _PRODUCTION_CAPABILITY_CONTROLS_SCHEMA,
            _PRODUCTION_RUN_MODE, _PRODUCTION_REOPEN_MODE,
            _PRODUCTION_PRIMARY_FILE, _PRODUCTION_PRIMARY_RAW_FILE,
            _PRODUCTION_PRIMARY_STDERR_FILE, _PRODUCTION_REPLAY_FILE,
            _PRODUCTION_REPLAY_STDERR_FILE, _PRODUCTION_RESULT_FILE,
            _PRODUCTION_ATTEMPT_FILE, _PRODUCTION_FAILURE_FILE,
            tuple(_PRODUCTION_SOURCE_FILES),
            tuple(sorted(_PRODUCTION_FORBIDDEN_SOURCE_ENVIRONMENT)),
            tuple(_PRODUCTION_FALSE_AUTHORITIES),
            _PRODUCTION_HEX40.pattern, _PRODUCTION_HEX40.flags,
        )
        if (
                any(current is not expected for current, expected in zip(
                    direct_internal, frozen_internal)) or
                any(current is not expected for current, expected in zip(
                    alias_internal, frozen_internal)) or
                any(current is not expected for current, expected in zip(
                    direct_external, frozen_external)) or
                any(current is not expected for current, expected in zip(
                    alias_external, frozen_external)) or
                direct_protocol_values != frozen_protocol_values or
                alias_protocol_values != frozen_protocol_values or
                _SOURCE_FILES != frozen_source_files or
                REPO.resolve() != frozen_repository or
                SCHEMA_PATH.resolve() != frozen_schema_path or
                PRIMARY_SCRIPT.resolve() != frozen_primary_script or
                REPLAY_ADAPTER.resolve() != frozen_replay_adapter or
                PROJECT.resolve() != frozen_project or
                _PRODUCTION_SCHEMA_PATH != frozen_schema_path or
                _PRODUCTION_PRIMARY_SCRIPT != frozen_primary_script or
                _PRODUCTION_REPLAY_ADAPTER != frozen_replay_adapter or
                _PRODUCTION_PROJECT != frozen_project or
                _PRODUCTION_REPOSITORY != frozen_repository or
                LEVELS != frozen_levels or _PRODUCTION_LEVELS != frozen_levels or
                current_expected_counts != frozen_expected_counts or
                current_production_expected_counts != frozen_expected_counts or
                current_aggregate_counts != frozen_aggregate_counts or
                current_production_aggregate_counts != frozen_aggregate_counts or
                MEMBERS_DIR != frozen_members_dir or
                _PRODUCTION_MEMBERS_DIR != frozen_members_dir):
            frozen_reject("levels-5-13 performance production binding changed")

    return guard


_PUBLIC_GUARD = _make_guard(
    _INTERNAL_EXPECTED, _EXTERNAL_EXPECTED, _SOURCE_FILES, REPO,
    _FROZEN_SCHEMA_PATH, _FROZEN_PRIMARY_SCRIPT,
    _FROZEN_REPLAY_ADAPTER, _FROZEN_PROJECT, LEVELS, EXPECTED_COUNTS,
    AGGREGATE_COUNTS, MEMBERS_DIR, _PROTOCOL_VALUES)
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD


def _require_callpoints(_guard=_PUBLIC_GUARD) -> None:
    if (
            _guard is not _PUBLIC_GUARD or
            _PRODUCTION_PUBLIC_GUARD is not _PUBLIC_GUARD):
        _reject("levels-5-13 performance public guard changed")
    _guard(_guard)


_PRODUCTION_REQUIRE_CALLPOINTS = _require_callpoints


def _bind_public_routes(
        guard, validate_core, execute_core, reopen_core,
        canonical_bytes, loads_exact_json, copy_exact, sha256,
        getpid, shallow_copy, deep_copy, pickle_dumps,
        fork, waitpid, process_exit, wifexited, wexitstatus, reject,
        levels, aggregate_counts, capability_schema,
        capability_controls_schema):
    creation_token = object()
    adversarial_execute_token = object()
    frozen_levels = tuple(levels)
    frozen_aggregate_counts = copy_exact(aggregate_counts)
    frozen_capability_schema = capability_schema
    frozen_capability_controls_schema = capability_controls_schema
    registry: weakref.WeakKeyDictionary[Any, tuple[Any, ...]] = (
        weakref.WeakKeyDictionary())

    class Capability:
        __slots__ = ("_raw", "_digest", "_creator_pid", "__weakref__")

        def __new__(cls, token=None, raw=None, digest=None, creator_pid=None):
            if token is not creation_token:
                reject("levels-5-13 capability type has no public constructor")
            return object.__new__(cls)

        def __init__(self, token, raw, digest, creator_pid):
            object.__setattr__(self, "_raw", raw)
            object.__setattr__(self, "_digest", digest)
            object.__setattr__(self, "_creator_pid", creator_pid)

        def __setattr__(self, _name, _value):
            raise TypeError("levels-5-13 capabilities are immutable")

        def __copy__(self):
            raise TypeError("levels-5-13 capabilities are process-local")

        def __deepcopy__(self, _memo):
            raise TypeError("levels-5-13 capabilities are process-local")

        def __reduce__(self):
            raise TypeError("levels-5-13 capabilities are process-local")

        def __reduce_ex__(self, _protocol):
            raise TypeError("levels-5-13 capabilities are process-local")

    frozen_capability_type = Capability

    def register(result):
        validated = validate_core(result)
        result_raw = canonical_bytes(validated)
        creator_pid = getpid()
        state = {
            "schema": frozen_capability_schema,
            "creator_pid": creator_pid,
            "result": validated,
            "result_sha256": sha256(result_raw),
            "mode": validated["mode"],
            "levels": list(frozen_levels),
            "family_aggregate": copy_exact(frozen_aggregate_counts),
            "member_count": len(frozen_levels),
            "complete_primary_raw_and_canonical_bytes_bound": True,
            "independent_formula_reconstruction_passed": True,
            "general_pentagon_and_both_hexagons_passed": True,
            "construction_and_local_braided_validity_process_local": True,
            "category_identity_authority": False,
            "category_equivalence_authority": False,
            "release_authority": False,
            "product_authority": False,
        }
        raw = canonical_bytes(state)
        digest = sha256(raw)
        capability = Capability(creation_token, raw, digest, creator_pid)
        registry[capability] = (
            creator_pid, raw, digest, result_raw, frozen_capability_type)
        return capability

    def validate_result(document):
        guard()
        return validate_core(document)

    def require_capability(capability):
        guard()
        if type(capability) is not frozen_capability_type:
            reject("a registered process-local levels-5-13 capability is required")
        try:
            creator_pid = object.__getattribute__(capability, "_creator_pid")
            raw = object.__getattribute__(capability, "_raw")
            digest = object.__getattribute__(capability, "_digest")
        except AttributeError as exc:
            raise A1Levels5Through13FamilyRealRejected(
                "levels-5-13 capability is not registered") from exc
        current_pid = getpid()
        if creator_pid != current_pid:
            reject("levels-5-13 capability cannot cross a process fork")
        record = registry.get(capability)
        if (
                record is None or record != (
                    current_pid, raw, digest, record[3], frozen_capability_type) or
                type(raw) is not bytes or type(digest) is not str or
                sha256(raw) != digest):
            reject("levels-5-13 capability is absent, mutated, or unregistered")
        try:
            state = loads_exact_json(raw.decode("utf-8"))
        except (UnicodeError, TypeError, ValueError) as exc:
            raise A1Levels5Through13FamilyRealRejected(
                "levels-5-13 capability state is malformed") from exc
        if canonical_bytes(state) != raw:
            reject("levels-5-13 capability state is not canonical")
        result = validate_core(state.get("result"))
        result_raw = canonical_bytes(result)
        expected_state = {
            "schema": frozen_capability_schema,
            "creator_pid": current_pid,
            "result": result,
            "result_sha256": sha256(result_raw),
            "mode": result["mode"],
            "levels": list(frozen_levels),
            "family_aggregate": copy_exact(frozen_aggregate_counts),
            "member_count": len(frozen_levels),
            "complete_primary_raw_and_canonical_bytes_bound": True,
            "independent_formula_reconstruction_passed": True,
            "general_pentagon_and_both_hexagons_passed": True,
            "construction_and_local_braided_validity_process_local": True,
            "category_identity_authority": False,
            "category_equivalence_authority": False,
            "release_authority": False,
            "product_authority": False,
        }
        if (
                state != expected_state or record[3] != result_raw or
                record[4] is not frozen_capability_type):
            reject("levels-5-13 capability causal state changed")
        return copy_exact(state)

    def execute_real(
            *, repo: str | Path, expected_commit: str,
            output_dir: str | Path,
            environment: Mapping[str, str] | None = None,
            _adversarial_token=None, _adversarial_result=None):
        guard()
        if _adversarial_token is adversarial_execute_token:
            result = validate_core(_adversarial_result)
        else:
            if _adversarial_token is not None or _adversarial_result is not None:
                reject("levels-5-13 adversarial execution token is sealed")
            result = execute_core(
                repo=repo, expected_commit=expected_commit,
                output_dir=output_dir, environment=environment)
        return result, register(result)

    def reopen_full(
            *, repo: str | Path, expected_commit: str,
            prior_output_dir: str | Path, output_dir: str | Path,
            environment: Mapping[str, str] | None = None):
        guard()
        result = reopen_core(
            repo=repo, expected_commit=expected_commit,
            prior_output_dir=prior_output_dir, output_dir=output_dir,
            environment=environment)
        return result, register(result)

    def capability_adversarial_controls(result):
        """Exercise the private capability boundary without exporting a cap."""
        guard()
        _validated, capability = execute_real(
            repo="", expected_commit="", output_dir="",
            _adversarial_token=adversarial_execute_token,
            _adversarial_result=result)
        state = require_capability(capability)
        if state["result"] != validate_core(result):
            reject("levels-5-13 capability self-test lost its causal result")
        rejected = 0
        for action in (
                lambda: type(capability)(),
                lambda: require_capability(copy_exact(result)),
                lambda: require_capability(
                    object.__new__(type(capability))),
                lambda: shallow_copy(capability),
                lambda: deep_copy(capability),
                lambda: pickle_dumps(capability)):
            try:
                action()
            except (A1Levels5Through13FamilyRealRejected, TypeError):
                rejected += 1
            else:
                reject("levels-5-13 capability adversarial action was accepted")
        original_raw = object.__getattribute__(capability, "_raw")
        object.__setattr__(capability, "_raw", b"{}")
        try:
            require_capability(capability)
        except A1Levels5Through13FamilyRealRejected:
            rejected += 1
        else:
            reject("mutated levels-5-13 capability was accepted")
        object.__setattr__(capability, "_raw", original_raw)
        require_capability(capability)

        child = fork()
        if child == 0:
            try:
                require_capability(capability)
            except A1Levels5Through13FamilyRealRejected:
                process_exit(0)
            process_exit(1)
        waited, status = waitpid(child, 0)
        if waited != child or not wifexited(status) or wexitstatus(status) != 0:
            reject("forked process accepted a parent capability")
        rejected += 1
        return {
            "schema": frozen_capability_controls_schema,
            "rejected_control_count": rejected,
            "capability_escaped": False,
            "direct_constructor_rejected": True,
            "serialized_result_and_unregistered_remint_rejected": True,
            "copy_deepcopy_pickle_rejected": True,
            "mutation_rejected": True,
            "fork_rejected": True,
            "canonical_state_bytes_and_digest_rechecked": True,
            "full_causal_result_rechecked": True,
        }

    return (
        validate_result, require_capability, execute_real, reopen_full,
        capability_adversarial_controls)


(validate_result, require_capability, execute_real, reopen_full,
 _capability_adversarial_controls) = (
    _bind_public_routes(
        _require_callpoints, _PRODUCTION_VALIDATE_RESULT_CORE,
        _PRODUCTION_EXECUTE_REAL_CORE, _PRODUCTION_REOPEN_FULL_CORE,
        _PRODUCTION_CI_CANONICAL_BYTES, _PRODUCTION_CI_LOADS_EXACT_JSON,
        _PRODUCTION_COPY_EXACT, _PRODUCTION_SHA256,
        _PRODUCTION_GETPID, _PRODUCTION_COPY_COPY,
        _PRODUCTION_COPY_DEEPCOPY, _PRODUCTION_PICKLE_DUMPS,
        _PRODUCTION_FORK, _PRODUCTION_WAITPID, _PRODUCTION_PROCESS_EXIT,
        _PRODUCTION_WIFEXITED, _PRODUCTION_WEXITSTATUS, _reject,
        _PRODUCTION_LEVELS, _PRODUCTION_AGGREGATE_COUNTS,
        _PRODUCTION_CAPABILITY_SCHEMA,
        _PRODUCTION_CAPABILITY_CONTROLS_SCHEMA))
del _bind_public_routes

_PRODUCTION_VALIDATE_RESULT = validate_result
_PRODUCTION_REQUIRE_CAPABILITY = require_capability
_PRODUCTION_EXECUTE_REAL = execute_real
_PRODUCTION_REOPEN_FULL = reopen_full


def main(
        argv: list[str] | None = None,
        _guard=_require_callpoints,
        _execute=execute_real,
        _reopen=reopen_full,
        _consume=require_capability) -> int:
    if _guard is not _PRODUCTION_REQUIRE_CALLPOINTS:
        _reject("levels-5-13 CLI guard changed")
    _guard()
    if (
            _execute is not execute_real or
            _execute is not _PRODUCTION_EXECUTE_REAL or
            _reopen is not reopen_full or
            _reopen is not _PRODUCTION_REOPEN_FULL or
            _consume is not require_capability or
            _consume is not _PRODUCTION_REQUIRE_CAPABILITY):
        _reject("levels-5-13 CLI public route changed")
    parser = _PRODUCTION_ARGUMENT_PARSER()
    arguments = parser.parse_args(argv)
    if not arguments.run_real_a1_levels_5_13:
        parser.error(
            "--run-real-a1-levels-5-13 is required; default is no run")
    if arguments.mode == "run":
        result, capability = _execute(
            repo=arguments.repo, expected_commit=arguments.expected_commit,
            output_dir=arguments.output_dir)
    else:
        result, capability = _reopen(
            repo=arguments.repo, expected_commit=arguments.expected_commit,
            prior_output_dir=arguments.prior_output_dir,
            output_dir=arguments.output_dir)
    _ = _PRODUCTION_SHA256(CI.canonical_bytes(
        _consume(capability)))
    print(
        "symmetry_a1_levels_5_13_family_real_integration=PASS "
        "mode=%s levels=5-13 members=9 N=2310 F=172017 R=2139 "
        "primary_materialization_count=%d independent_full_replay_count=9 "
        "general_closed_object_verifier_count=9 source_blind=true caps=false "
        "release_identity_consumed=false "
        "capability_process_local_nonpersisted=true "
        "serialized_scientific_authority=false "
        "category_identity_authority=false release_authority=false "
        "product_authority=false result_sha256=%s" % (
            result["mode"],
            result["execution"]["primary_full_materialization_count"],
            _PRODUCTION_SHA256(CI.canonical_bytes(result))))
    return 0


if __name__ == "__main__":
    main()
