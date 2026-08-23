#!/usr/bin/env python3
"""Per-ring resumable G2 observation for the released 115-ring window.

One natural unit is one released based ring.  A unit is reusable only after
the same certificate and four physical proof blobs pass the existing Python
compatibility validator, the watched-only validator, and the existing
independent Julia replay, followed by a root-last ``COMPLETE.json``.  A crash
inside a ring discards only that incomplete ring on the next same-campaign
invocation.  There is no checkpoint inside a proof or validator.

This candidate does not switch the Kac production validator.  Every persisted
document has scientific, execution, resume, switch, and lifecycle authority
false.  Resume eligibility comes only from this exact campaign plan and a
deep content/topology reopen; a completed campaign or a changed commit,
corpus, implementation, or runtime is never a resume root.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import importlib.util
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
from typing import Any, Callable, Mapping

import jsonschema

import based_ring_canonical_sat_watched_released_corpus_qualification as GATE
import canonical_identity as CI


PLAN_SCHEMA = "based-ring-watched-julia-g2-campaign-plan@v1-candidate"
RING_SCHEMA = "based-ring-watched-julia-g2-ring-result@v1-candidate"
RING_COMPLETE_SCHEMA = (
    "based-ring-watched-julia-g2-ring-complete@v1-candidate")
RESULT_SCHEMA = "based-ring-watched-julia-g2-campaign-result@v1-candidate"
COMPLETE_SCHEMA = "based-ring-watched-julia-g2-campaign-complete@v1-candidate"
PLAN_PREFIX = "based-ring-watched-julia-g2-plan-sha256-"
RING_PREFIX = "based-ring-watched-julia-g2-ring-sha256-"
RING_COMPLETE_PREFIX = "based-ring-watched-julia-g2-ring-complete-sha256-"
RESULT_PREFIX = "based-ring-watched-julia-g2-result-sha256-"
COMPLETE_PREFIX = "based-ring-watched-julia-g2-complete-sha256-"
RECORD_COUNT = 115
PLAN_FILE = "CAMPAIGN.json"
RESULT_FILE = "RESULT.json"
COMPLETE_FILE = "COMPLETE.json"
RINGS_DIRECTORY = "rings"
RING_RESULT_FILE = "result.json"
RING_COMPLETE_FILE = "COMPLETE.json"
CERTIFICATE_FILE = "certificate.json"
JULIA_RESULT_FILE = "julia-result.json"
JULIA_STDERR_FILE = "julia.stderr.log"
BLOBS_DIRECTORY = "blobs"

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SCHEMA_PATH = HERE / "schemas" / (
    "based_ring_canonical_sat_watched_julia_g2_campaign_candidate.schema.json")
JULIA_REPLAY_RELATIVE = "prototype/jl/based_ring_canonical_sat_replay.jl"
SOURCE_RELATIVES = (
    "prototype/based_ring_canonical_sat_watched_julia_g2_campaign.py",
    "prototype/schemas/"
    "based_ring_canonical_sat_watched_julia_g2_campaign_candidate.schema.json",
    "prototype/based_ring_canonical_sat_watched_released_corpus_qualification.py",
    "prototype/based_ring_canonical_sat_watched_qualification_test.py",
    "prototype/based_ring_canonical_sat.py",
    "prototype/canonical_identity.py",
    JULIA_REPLAY_RELATIVE,
    "prototype/jl/src/BasedRingCanonicalSAT.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "requirements.txt",
)
FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "production_switch_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "reproduction_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "standalone_authority",
)
PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
PYTHON_DISTRIBUTIONS = (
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


class WatchedJuliaG2Rejected(ValueError):
    """The campaign, checkpoint, runtime, or exact join changed."""


class WatchedJuliaG2Unavailable(RuntimeError):
    """Required source bytes, runtime, or fresh storage are unavailable."""


def _reject(message: str) -> None:
    raise WatchedJuliaG2Rejected(message)


def _canonical_bytes(value: Any) -> bytes:
    return CI.canonical_bytes(value)


def _loads(raw: bytes) -> Any:
    try:
        value = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise WatchedJuliaG2Rejected("campaign JSON is not exact") from exc
    if _canonical_bytes(value) != raw:
        _reject("campaign JSON bytes are not canonical")
    return value


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _identity(prefix: str, tag: str, body: Mapping[str, Any]) -> str:
    return prefix + _sha256(_canonical_bytes([tag, body]))


def _authorities() -> dict[str, bool]:
    return {field: False for field in FALSE_AUTHORITIES}


def _reference(identifier: str, schema: str, raw: bytes) -> dict[str, Any]:
    return {
        "artifact_id": identifier,
        "artifact_schema": schema,
        "media_type": "application/json",
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _file_reference(name: str, raw: bytes) -> dict[str, Any]:
    return {
        "name": name,
        "byte_count": len(raw),
        "sha256": _sha256(raw),
    }


def _direct_regular(path: Path, label: str) -> bytes:
    try:
        observed = path.lstat()
        if not stat.S_ISREG(observed.st_mode) or path.is_symlink():
            _reject(label + " is not a direct regular file")
        resolved = path.resolve(strict=True)
        if resolved != path.absolute():
            _reject(label + " traverses a symlink")
        return path.read_bytes()
    except OSError as exc:
        raise WatchedJuliaG2Unavailable(label + " is unavailable") from exc


def _source_rows(repo: Path) -> list[dict[str, Any]]:
    rows = []
    for relative in SOURCE_RELATIVES:
        raw = _direct_regular(repo.joinpath(*relative.split("/")), relative)
        rows.append({
            "path": relative,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    return rows


def _git(repo: Path, *arguments: str) -> str:
    completed = subprocess.run(
        ["git", *arguments], cwd=repo, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        check=False)
    if completed.returncode:
        _reject("campaign could not inspect Git state")
    return completed.stdout.strip()


def _require_clean_commit(repo: Path, expected_commit: str) -> None:
    if (
            len(expected_commit) != 40 or
            any(character not in "0123456789abcdef"
                for character in expected_commit)):
        _reject("expected commit is not a full lowercase OID")
    if (
            _git(repo, "rev-parse", "HEAD") != expected_commit or
            _git(repo, "status", "--porcelain=v1", "--untracked-files=all")):
        _reject("campaign requires its exact clean detached commit")
    completed = subprocess.run(
        ["git", "symbolic-ref", "--quiet", "HEAD"], cwd=repo,
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, check=False)
    if completed.returncode != 1 or completed.stdout or completed.stderr:
        _reject("campaign requires detached HEAD")


def _direct_directory(path: Path, label: str) -> Path:
    try:
        observed = path.lstat()
        if not stat.S_ISDIR(observed.st_mode) or path.is_symlink():
            _reject(label + " is not a direct directory")
        if path.resolve(strict=True) != path.absolute():
            _reject(label + " traverses a symlink")
    except OSError as exc:
        raise WatchedJuliaG2Unavailable(label + " is unavailable") from exc
    return path


def _python_distribution_binding(
        distribution_name: str, module_name: str,
        expected_version: str) -> dict[str, Any]:
    try:
        distribution = importlib.metadata.distribution(distribution_name)
        specification = importlib.util.find_spec(module_name)
        if (
                distribution.version != expected_version or
                distribution.files is None or specification is None or
                specification.origin is None):
            _reject("installed Python dependency differs from its exact pin")
        origin = Path(specification.origin).resolve(strict=True)
        rows = []
        origin_rows = []
        total_bytes = 0
        seen = set()
        for entry in sorted(distribution.files, key=str):
            relative = str(entry)
            if relative in seen:
                _reject("installed Python dependency repeats a file")
            seen.add(relative)
            path = Path(os.path.abspath(os.fspath(
                distribution.locate_file(entry))))
            raw = _direct_regular(
                path, "installed Python dependency file")
            row = {
                "relative_path": relative,
                "byte_count": len(raw),
                "sha256": _sha256(raw),
            }
            rows.append(row)
            total_bytes += len(raw)
            if path.resolve(strict=True) == origin:
                origin_rows.append(row)
        if len(origin_rows) != 1:
            _reject(
                "loaded Python module is outside its distribution inventory")
    except (OSError, TypeError, ValueError,
            importlib.metadata.PackageNotFoundError) as exc:
        raise WatchedJuliaG2Unavailable(
            "installed Python dependency cannot be fingerprinted") from exc
    origin_row = origin_rows[0]
    body = {
        "distribution": distribution_name,
        "module": module_name,
        "version": expected_version,
        "module_origin_relative_path": origin_row["relative_path"],
        "module_origin_byte_count": origin_row["byte_count"],
        "module_origin_sha256": origin_row["sha256"],
        "content_file_count": len(rows),
        "content_byte_count": total_bytes,
        "content_tree_sha256": _sha256(_canonical_bytes(rows)),
    }
    return body


def _python_dependencies_binding(repo: Path) -> dict[str, Any]:
    rows = [
        _python_distribution_binding(distribution, module, version)
        for distribution, module, version in PYTHON_DISTRIBUTIONS
    ]
    return {
        "requirements_sha256": _sha256(
            _direct_regular(repo / "requirements.txt", "requirements pin")),
        "distributions": rows,
        "content_fingerprint_sha256": _sha256(_canonical_bytes(rows)),
    }


def _runtime_observation(
        repo: Path, environment: Mapping[str, str]) -> dict[str, Any]:
    executable = Path(environment.get("JULIA_BIN", ""))
    project = Path(environment.get("JULIA_VERIFY_PROJECT", ""))
    depot = Path(environment.get("JULIA_DEPOT_PATH", ""))
    executable_raw = _direct_regular(executable, "Julia executable")
    _direct_directory(project, "Julia project")
    _direct_directory(depot, "Julia depot")
    expected_project = repo / "prototype" / "jl"
    if project.absolute() != expected_project.absolute():
        _reject("Julia project differs from the exact checkout")
    completed = subprocess.run(
        [str(executable), "--startup-file=no", "--history-file=no",
         "--version"], cwd=repo, stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        env={
            "JULIA_DEPOT_PATH": str(depot),
            "JULIA_LOAD_PATH": "@:@stdlib",
            "JULIA_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "LANG": "C",
            "LC_ALL": "C",
        })
    if completed.returncode != 0 or completed.stdout.strip() != \
            b"julia version 1.12.6" or completed.stderr:
        _reject("Julia runtime observation changed")
    return {
        "python": GATE._PRODUCTION_REQUIRE_EXECUTION_BINDING(
            str(repo), environment),
        "python_dependencies": _python_dependencies_binding(repo),
        "julia": {
            "version": "1.12.6",
            "executable_sha256": _sha256(executable_raw),
            "project": "prototype/jl",
            "project_sha256": _sha256(
                _direct_regular(project / "Project.toml", "Julia Project")),
            "manifest_sha256": _sha256(
                _direct_regular(project / "Manifest.toml", "Julia Manifest")),
            "single_depot": True,
            "threads": 1,
        },
    }


def _ring_units(corpus: Mapping[str, Any]) -> list[dict[str, Any]]:
    rows = []
    global_ordinal = 0
    for member in corpus["rank_files"]:
        rank = member["rank"]
        for released_ordinal, ring in enumerate(member["rings"], start=1):
            global_ordinal += 1
            payload = GATE._PRODUCTION_RELEASED_PAYLOAD(rank, ring)
            rows.append({
                "record_locator": "R%d_%03d" % (rank, released_ordinal),
                "global_ordinal": global_ordinal,
                "rank": rank,
                "released_ordinal": released_ordinal,
                "released_ring_sha256": _sha256(_canonical_bytes(ring)),
                "canonical_payload_sha256":
                    _sha256(_canonical_bytes(payload)),
                "canonical_automorphism_order": ring["aut_order"],
            })
    if len(rows) != RECORD_COUNT:
        _reject("released G2 unit denominator changed")
    return rows


def _plan(
        expected_commit: str, sources: list[dict[str, Any]],
        runtime: Mapping[str, Any], corpus: Mapping[str, Any],
        execution_mode: str) -> dict[str, Any]:
    body = {
        "execution_mode": execution_mode,
        "expected_commit": expected_commit,
        "source_rows": sources,
        "runtime": runtime,
        "released_set": {
            "release_sha256": GATE.EXPECTED_RELEASE_SHA256,
            "release_manifest_sha256":
                GATE.EXPECTED_RELEASE_MANIFEST_SHA256,
            "rank_counts": list(GATE.EXPECTED_RANK_COUNTS),
            "record_count": RECORD_COUNT,
        },
        "ring_units": _ring_units(corpus),
        "resume_policy": {
            "unit": "one_complete_released_ring",
            "same_campaign_only": True,
            "incomplete_ring_recomputed_from_start": True,
            "result_only_finalization_reopened_without_ring_execution": True,
            "cross_version_reuse": False,
            "completed_campaign_is_resume_root": False,
        },
        "authorities": _authorities(),
    }
    return {
        "schema": PLAN_SCHEMA,
        "plan_id": _identity(
            PLAN_PREFIX, "autotqft-watched-julia-g2-plan@v1", body),
        "body": body,
    }


try:
    _SCHEMA_RAW = _direct_regular(SCHEMA_PATH, "G2 campaign schema")
    _SCHEMA_DOCUMENT = CI.loads_exact_json(_SCHEMA_RAW.decode("utf-8"))
    jsonschema.Draft202012Validator.check_schema(_SCHEMA_DOCUMENT)
    _SCHEMA_VALIDATOR = jsonschema.Draft202012Validator(_SCHEMA_DOCUMENT)
except (UnicodeError, TypeError, ValueError, jsonschema.SchemaError,
        WatchedJuliaG2Rejected, WatchedJuliaG2Unavailable) as exc:
    raise WatchedJuliaG2Unavailable("G2 campaign schema is invalid") from exc


def _validate_schema(document: Any) -> None:
    try:
        _SCHEMA_VALIDATOR.validate(document)
    except jsonschema.ValidationError as exc:
        raise WatchedJuliaG2Rejected(
            "G2 campaign document failed its strict schema") from exc


def _sync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_new(path: Path, raw: bytes) -> None:
    with open(path, "xb", buffering=0) as handle:
        pending = memoryview(raw)
        while pending:
            count = handle.write(pending)
            if count is None or count <= 0:
                raise WatchedJuliaG2Unavailable("artifact write stalled")
            pending = pending[count:]
        os.fsync(handle.fileno())
    _sync_directory(path.parent)


def _write_json(path: Path, document: Mapping[str, Any]) -> bytes:
    _validate_schema(document)
    raw = _canonical_bytes(document)
    _write_new(path, raw)
    return raw


def _discard_incomplete_publication(path: Path) -> None:
    temporary = path.with_name("." + path.name + ".incomplete")
    if not temporary.exists() and not temporary.is_symlink():
        return
    _direct_regular(temporary, "incomplete publication")
    temporary.unlink()
    _sync_directory(temporary.parent)


def _write_json_atomic_new(
        path: Path, document: Mapping[str, Any]) -> bytes:
    _validate_schema(document)
    raw = _canonical_bytes(document)
    temporary = path.with_name("." + path.name + ".incomplete")
    if path.exists() or path.is_symlink():
        _reject("atomic publication target already exists")
    _discard_incomplete_publication(path)
    _write_new(temporary, raw)
    os.replace(temporary, path)
    _sync_directory(path.parent)
    return raw


def _load_json(path: Path) -> tuple[dict[str, Any], bytes]:
    raw = _direct_regular(path, path.name)
    document = _loads(raw)
    _validate_schema(document)
    return document, raw


def _emit_progress(unit: Mapping[str, Any], state: str) -> None:
    try:
        event = {
            "schema": PROGRESS_SCHEMA,
            "lane": "based_ring_watched_julia_g2_campaign",
            "context": "RUN_OR_RESUME",
            "phase": "RING_G2",
            "unit_kind": "RELEASED_RING",
            "unit_id": unit["record_locator"],
            "unit_ordinal": unit["global_ordinal"],
            "unit_count": RECORD_COUNT,
            "state": state,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        pass


def _validate_julia_result(
        document: Any, certificate: Mapping[str, Any],
        unit: Mapping[str, Any]) -> dict[str, Any]:
    expected = {
        "schema": "based-ring-canonicalization-certificate-replay@proposal-v1",
        "certificate_replayed": True,
        "canonical_payload_sha256":
            certificate["canonical_payload_sha256"],
        "lex_minimality_drup_replayed": True,
        "minimizer_completeness_drup_replayed": True,
        "automorphism_order": unit["canonical_automorphism_order"],
    }
    if document != expected:
        _reject("independent Julia replay differs from the exact certificate")
    return expected


def _parse_julia_output(raw: bytes) -> dict[str, Any]:
    if not raw.endswith(b"\n") or raw.count(b"\n") != 1:
        _reject("independent Julia replay output framing changed")
    try:
        value = CI.loads_exact_json(raw[:-1].decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise WatchedJuliaG2Rejected(
            "independent Julia replay output is invalid") from exc
    if not isinstance(value, dict) or _canonical_bytes(value) + b"\n" != raw:
        _reject("independent Julia replay output is not canonical")
    return value


def _run_julia(
        repo: Path, environment: Mapping[str, str], certificate: Path,
        blob_directory: Path) -> tuple[dict[str, Any], bytes]:
    executable = environment["JULIA_BIN"]
    project = environment["JULIA_VERIFY_PROJECT"]
    completed = subprocess.run(
        [executable, "--startup-file=no", "--history-file=no",
         "--project=" + project, str(repo / JULIA_REPLAY_RELATIVE),
         str(certificate), str(blob_directory)],
        cwd=repo, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, check=False,
        env={
            "JULIA_DEPOT_PATH": environment["JULIA_DEPOT_PATH"],
            "JULIA_LOAD_PATH": "@:@stdlib",
            "JULIA_NUM_THREADS": "1",
            "OPENBLAS_NUM_THREADS": "1",
            "LANG": "C",
            "LC_ALL": "C",
        })
    if completed.returncode != 0:
        raise WatchedJuliaG2Unavailable(
            "independent Julia replay did not return normally")
    value = _parse_julia_output(completed.stdout)
    return value, completed.stderr


def _ring_result(
        plan: Mapping[str, Any], unit: Mapping[str, Any],
        certificate_raw: bytes, blobs: Mapping[str, bytes],
        julia_document: Mapping[str, Any], julia_raw: bytes,
        julia_stderr: bytes) -> dict[str, Any]:
    body = {
        "plan_id": plan["plan_id"],
        "unit": dict(unit),
        "certificate": _file_reference(CERTIFICATE_FILE, certificate_raw),
        "blobs": [
            _file_reference(name, blobs[name])
            for name in GATE.EXPECTED_BLOB_NAMES
        ],
        "julia_result": _file_reference(JULIA_RESULT_FILE, julia_raw),
        "julia_stderr": _file_reference(JULIA_STDERR_FILE, julia_stderr),
        "checks": {
            "python_compatibility_exact": True,
            "python_watched_exact": True,
            "released_payload_exact": True,
            "independent_julia_replay_exact": True,
            "same_certificate_and_four_blobs": True,
        },
        "julia_projection": dict(julia_document),
        "authorities": _authorities(),
    }
    return {
        "schema": RING_SCHEMA,
        "ring_result_id": _identity(
            RING_PREFIX, "autotqft-watched-julia-g2-ring@v1", body),
        "body": body,
    }


def _ring_complete(result: Mapping[str, Any], result_raw: bytes) -> dict[str, Any]:
    body = {
        "ring_result": _reference(
            result["ring_result_id"], RING_SCHEMA, result_raw),
        "authorities": _authorities(),
    }
    return {
        "schema": RING_COMPLETE_SCHEMA,
        "ring_complete_id": _identity(
            RING_COMPLETE_PREFIX,
            "autotqft-watched-julia-g2-ring-complete@v1", body),
        "body": body,
    }


def _ring_path(root: Path, locator: str) -> Path:
    return root / RINGS_DIRECTORY / locator


def _require_ring_directory_topology(
        root: Path, plan: Mapping[str, Any], *, complete: bool) -> None:
    directory = _direct_directory(
        root / RINGS_DIRECTORY, "campaign rings directory")
    expected = {
        unit["record_locator"] for unit in plan["body"]["ring_units"]}
    observed = set()
    for entry in directory.iterdir():
        _direct_directory(entry, "campaign ring directory")
        observed.add(entry.name)
    valid = observed == expected if complete else observed <= expected
    if not valid:
        _reject("campaign ring directory topology changed")


def _reopen_ring(
        root: Path, plan: Mapping[str, Any], unit: Mapping[str, Any]) -> dict[str, Any]:
    directory = _direct_directory(
        _ring_path(root, unit["record_locator"]), "completed ring")
    expected_names = {
        CERTIFICATE_FILE, BLOBS_DIRECTORY, JULIA_RESULT_FILE,
        JULIA_STDERR_FILE, RING_RESULT_FILE, RING_COMPLETE_FILE,
    }
    if {entry.name for entry in directory.iterdir()} != expected_names:
        _reject("completed ring topology changed")
    blob_directory = _direct_directory(
        directory / BLOBS_DIRECTORY, "completed ring blob directory")
    if {entry.name for entry in blob_directory.iterdir()} != \
            set(GATE.EXPECTED_BLOB_NAMES):
        _reject("completed ring blob topology changed")
    certificate_raw = _direct_regular(
        directory / CERTIFICATE_FILE, "completed certificate")
    certificate = _loads(certificate_raw)
    blobs = {
        name: _direct_regular(blob_directory / name, "completed proof blob")
        for name in GATE.EXPECTED_BLOB_NAMES
    }
    julia_raw = _direct_regular(
        directory / JULIA_RESULT_FILE, "completed Julia result")
    julia_document = _loads(julia_raw)
    julia_stderr = _direct_regular(
        directory / JULIA_STDERR_FILE, "completed Julia stderr")
    result, result_raw = _load_json(directory / RING_RESULT_FILE)
    complete, _complete_raw = _load_json(directory / RING_COMPLETE_FILE)
    _validate_julia_result(julia_document, certificate, unit)
    expected_result = _ring_result(
        plan, unit, certificate_raw, blobs, julia_document, julia_raw,
        julia_stderr)
    if result != expected_result or complete != _ring_complete(result, result_raw):
        _reject("completed ring content join changed")
    return result


def _clear_incomplete_ring(root: Path, unit: Mapping[str, Any]) -> None:
    directory = _ring_path(root, unit["record_locator"])
    if not directory.exists() and not directory.is_symlink():
        return
    try:
        observed = directory.lstat()
    except OSError as exc:
        raise WatchedJuliaG2Unavailable(
            "incomplete ring could not be inspected") from exc
    if not stat.S_ISDIR(observed.st_mode) or directory.is_symlink():
        _reject("incomplete ring path is not a direct directory")
    if (directory / RING_COMPLETE_FILE).exists():
        _reject("invalid completed ring may not be discarded")
    shutil.rmtree(directory)
    _sync_directory(directory.parent)


def _execute_ring(
        root: Path, repo: Path, environment: Mapping[str, str],
        plan: Mapping[str, Any], unit: Mapping[str, Any], ring: Mapping[str, Any],
        julia_runner: Callable[..., tuple[dict[str, Any], bytes]]) -> dict[str, Any]:
    _clear_incomplete_ring(root, unit)
    directory = _ring_path(root, unit["record_locator"])
    directory.mkdir()
    _sync_directory(directory.parent)
    blob_directory = directory / BLOBS_DIRECTORY
    blob_directory.mkdir()
    _sync_directory(directory)
    _emit_progress(unit, "STARTED")
    payload = GATE._PRODUCTION_RELEASED_PAYLOAD(unit["rank"], ring)
    if (
            _sha256(_canonical_bytes(ring)) !=
                unit["released_ring_sha256"] or
            _sha256(_canonical_bytes(payload)) !=
                unit["canonical_payload_sha256"] or
            ring["aut_order"] != unit["canonical_automorphism_order"]):
        _reject("ring input differs from its immutable campaign unit")
    certificate, blobs = GATE._PRODUCTION_PROPOSE(
        payload["labels"], payload["unit"], ring["N"])
    certificate_raw = _canonical_bytes(certificate)
    blob_snapshot = dict(blobs)
    compatibility = GATE._PRODUCTION_COMPATIBILITY_VALIDATE(certificate, blobs)
    watched = GATE._PRODUCTION_WATCHED_VALIDATE(certificate, blobs)
    if (
            _canonical_bytes(certificate) != certificate_raw or
            blobs != blob_snapshot or
            _canonical_bytes(compatibility) != certificate_raw or
            _canonical_bytes(watched) != certificate_raw or
            _canonical_bytes(certificate["canonical_payload"]) !=
                _canonical_bytes(payload)):
        _reject("Python compatibility/watched/released G2 join changed")
    _write_new(directory / CERTIFICATE_FILE, certificate_raw)
    for name in GATE.EXPECTED_BLOB_NAMES:
        _write_new(blob_directory / name, blobs[name])
    julia_document, julia_stderr = julia_runner(
        repo, environment, directory / CERTIFICATE_FILE, blob_directory)
    julia_document = _validate_julia_result(julia_document, certificate, unit)
    julia_raw = _canonical_bytes(julia_document)
    _write_new(directory / JULIA_RESULT_FILE, julia_raw)
    _write_new(directory / JULIA_STDERR_FILE, julia_stderr)
    result = _ring_result(
        plan, unit, certificate_raw, blobs, julia_document, julia_raw,
        julia_stderr)
    result_raw = _write_json(directory / RING_RESULT_FILE, result)
    _write_json_atomic_new(
        directory / RING_COMPLETE_FILE, _ring_complete(result, result_raw))
    reopened = _reopen_ring(root, plan, unit)
    _emit_progress(unit, "RETURNED")
    return reopened


def _result(plan: Mapping[str, Any], rows: list[Mapping[str, Any]]) -> dict[str, Any]:
    body = {
        "plan_id": plan["plan_id"],
        "record_count": RECORD_COUNT,
        "ring_result_ids": [row["ring_result_id"] for row in rows],
        "all_python_compatibility_exact": True,
        "all_python_watched_exact": True,
        "all_independent_julia_replays_exact": True,
        "production_switch_performed": False,
        "authorities": _authorities(),
    }
    return {
        "schema": RESULT_SCHEMA,
        "result_id": _identity(
            RESULT_PREFIX, "autotqft-watched-julia-g2-result@v1", body),
        "body": body,
    }


def _complete(result: Mapping[str, Any], result_raw: bytes) -> dict[str, Any]:
    body = {
        "result": _reference(result["result_id"], RESULT_SCHEMA, result_raw),
        "authorities": _authorities(),
    }
    return {
        "schema": COMPLETE_SCHEMA,
        "complete_id": _identity(
            COMPLETE_PREFIX, "autotqft-watched-julia-g2-complete@v1", body),
        "body": body,
    }


def _prepare_root(output: Path, plan: Mapping[str, Any]) -> Path:
    if output.exists() or output.is_symlink():
        root = _direct_directory(output, "campaign output")
        if (root / COMPLETE_FILE).exists() or \
                (root / COMPLETE_FILE).is_symlink():
            _reject("completed campaign is not resumable")
        _discard_incomplete_publication(root / RESULT_FILE)
        _discard_incomplete_publication(root / COMPLETE_FILE)
        existing, _raw = _load_json(root / PLAN_FILE)
        if existing != plan:
            _reject("resume campaign plan changed")
        _require_ring_directory_topology(root, plan, complete=False)
        allowed = {PLAN_FILE, RINGS_DIRECTORY}
        if (root / RESULT_FILE).exists():
            allowed.add(RESULT_FILE)
        if {entry.name for entry in root.iterdir()} != allowed:
            _reject("incomplete campaign root topology changed")
        return root
    _direct_directory(output.parent, "campaign output parent")
    output.mkdir()
    _sync_directory(output.parent)
    (output / RINGS_DIRECTORY).mkdir()
    _sync_directory(output)
    _write_json(output / PLAN_FILE, plan)
    return output


def _execute_units(
        root: Path, repo: Path, environment: Mapping[str, str],
        plan: Mapping[str, Any], corpus: Mapping[str, Any],
        julia_runner: Callable[..., tuple[dict[str, Any], bytes]]) -> \
        list[dict[str, Any]]:
    rings = {
        (member["rank"], ordinal): ring
        for member in corpus["rank_files"]
        for ordinal, ring in enumerate(member["rings"], start=1)
    }
    rows = []
    for unit in plan["body"]["ring_units"]:
        path = _ring_path(root, unit["record_locator"])
        if (path / RING_COMPLETE_FILE).is_file() and not \
                (path / RING_COMPLETE_FILE).is_symlink():
            rows.append(_reopen_ring(root, plan, unit))
        else:
            rows.append(_execute_ring(
                root, repo, environment, plan, unit,
                rings[(unit["rank"], unit["released_ordinal"])],
                julia_runner))
    return rows


def _publish_final(
        root: Path, plan: Mapping[str, Any],
    rows: list[Mapping[str, Any]]) -> None:
    result = _result(plan, rows)
    result_path = root / RESULT_FILE
    if result_path.exists() or result_path.is_symlink():
        recorded, result_raw = _load_json(result_path)
        if recorded != result:
            _reject("published campaign result differs from complete rings")
    else:
        result_raw = _write_json_atomic_new(result_path, result)
    _write_json_atomic_new(
        root / COMPLETE_FILE, _complete(result, result_raw))


def _run_core(
        *, repo: Path, expected_commit: str, output: Path,
        environment: Mapping[str, str], runtime: Mapping[str, Any],
        execution_mode: str,
        julia_runner: Callable[..., tuple[dict[str, Any], bytes]],
        runtime_observer: Callable[[], Mapping[str, Any]]) -> dict[str, Any]:
    _require_callpoints_core()
    GATE._require_callpoints()
    _require_clean_commit(repo, expected_commit)
    sources = _source_rows(repo)
    corpus = GATE._PRODUCTION_LOAD_CORPUS()
    plan = _plan(expected_commit, sources, runtime, corpus, execution_mode)
    _validate_schema(plan)
    root = _prepare_root(output, plan)
    rows = _execute_units(
        root, repo, environment, plan, corpus, julia_runner)
    if _source_rows(repo) != sources:
        _reject("campaign source bytes changed during execution")
    _require_clean_commit(repo, expected_commit)
    if dict(runtime_observer()) != runtime:
        _reject("campaign runtime changed before final publication")
    _require_callpoints_core()
    _publish_final(root, plan, rows)
    return _reopen_campaign_impl(
        root, repo=repo, expected_commit=expected_commit)


def _run_real_impl(
        *, repo: str, expected_commit: str, output_dir: str,
        environment: Mapping[str, str] | None = None) -> dict[str, Any]:
    """Run or conservatively resume the exact 115-ring candidate campaign."""
    selected_environment = dict(os.environ if environment is None else environment)
    root = Path(repo).absolute()
    if root != REPO.absolute():
        _reject("campaign imported from a different repository")
    _require_clean_commit(root, expected_commit)
    runtime = _runtime_observation(root, selected_environment)
    output = Path(output_dir).absolute()
    depot = Path(selected_environment["JULIA_DEPOT_PATH"]).absolute()
    python_prefix = _direct_directory(
        Path(sys.prefix).absolute(), "Python runtime prefix")
    julia_executable = Path(selected_environment["JULIA_BIN"]).absolute()
    for protected in (root, depot, python_prefix, julia_executable):
        try:
            overlap = os.path.commonpath([output, protected]) in {
                str(output), str(protected)}
        except ValueError:
            overlap = False
        if overlap:
            _reject("campaign output overlaps a protected input")
    result = _run_core(
        repo=root, expected_commit=expected_commit, output=output,
        environment=selected_environment, runtime=runtime,
        execution_mode="REAL", julia_runner=_run_julia,
        runtime_observer=lambda: _runtime_observation(
            root, selected_environment))
    return result


def _reopen_campaign_impl(
        root_token: str | Path, *, repo: str | Path = REPO,
        expected_commit: str) -> dict[str, Any]:
    root = _direct_directory(Path(root_token).absolute(), "completed campaign")
    selected_repo = Path(repo).absolute()
    _require_clean_commit(selected_repo, expected_commit)
    plan, _plan_raw = _load_json(root / PLAN_FILE)
    result, result_raw = _load_json(root / RESULT_FILE)
    complete, _complete_raw = _load_json(root / COMPLETE_FILE)
    if (
            plan["body"]["expected_commit"] != expected_commit or
            plan["body"]["source_rows"] != _source_rows(selected_repo)):
        _reject("completed campaign source/commit binding changed")
    rows = [
        _reopen_ring(root, plan, unit)
        for unit in plan["body"]["ring_units"]
    ]
    if result != _result(plan, rows) or complete != _complete(result, result_raw):
        _reject("completed campaign final join changed")
    if {entry.name for entry in root.iterdir()} != {
            PLAN_FILE, RINGS_DIRECTORY, RESULT_FILE, COMPLETE_FILE}:
        _reject("completed campaign topology changed")
    _require_ring_directory_topology(root, plan, complete=True)
    return {
        "plan": plan,
        "result": result,
        "complete": complete,
        "public_durable_reopen_passed": True,
        **_authorities(),
    }


_LOCAL_CALLPOINT_NAMES = (
    "_reject", "_canonical_bytes", "_loads", "_sha256", "_identity",
    "_authorities",
    "_reference", "_file_reference", "_direct_regular", "_source_rows",
    "_git", "_require_clean_commit", "_direct_directory",
    "_python_distribution_binding", "_python_dependencies_binding",
    "_runtime_observation", "_ring_units", "_plan", "_validate_schema",
    "_sync_directory", "_write_new", "_write_json", "_load_json",
    "_discard_incomplete_publication", "_write_json_atomic_new",
    "_emit_progress", "_validate_julia_result", "_parse_julia_output",
    "_run_julia", "_ring_result", "_ring_complete", "_ring_path",
    "_require_ring_directory_topology", "_reopen_ring",
    "_clear_incomplete_ring", "_execute_ring", "_result", "_complete",
    "_prepare_root", "_execute_units", "_publish_final", "_run_core",
    "_run_real_impl", "_reopen_campaign_impl", "_callpoint_row",
)


def _callpoint_row(name, function):
    try:
        code = function.__code__
        defaults = function.__defaults__
        keywords = function.__kwdefaults__ or {}
    except AttributeError:
        return name, function, None, None, ()
    return (
        name, function, code, defaults,
        tuple(sorted(
            (key, type(value), value) for key, value in keywords.items())))


_FROZEN_LOCAL_CALLPOINTS = tuple(
    _callpoint_row(name, globals()[name]) for name in _LOCAL_CALLPOINT_NAMES)
_FROZEN_EXTERNAL_CALLPOINTS = (
    (hashlib, "sha256", hashlib.sha256),
    (importlib.metadata, "distribution", importlib.metadata.distribution),
    (importlib.util, "find_spec", importlib.util.find_spec),
    (os, "close", os.close),
    (os, "fsync", os.fsync),
    (os, "open", os.open),
    (os, "replace", os.replace),
    (shutil, "rmtree", shutil.rmtree),
    (subprocess, "run", subprocess.run),
    (CI, "canonical_bytes", CI.canonical_bytes),
    (CI, "canonical_json", CI.canonical_json),
    (CI, "loads_exact_json", CI.loads_exact_json),
    (GATE, "_require_callpoints", GATE._require_callpoints),
    (GATE, "_PRODUCTION_REQUIRE_EXECUTION_BINDING",
     GATE._PRODUCTION_REQUIRE_EXECUTION_BINDING),
    (GATE, "_PRODUCTION_LOAD_CORPUS", GATE._PRODUCTION_LOAD_CORPUS),
    (GATE, "_PRODUCTION_RELEASED_PAYLOAD",
     GATE._PRODUCTION_RELEASED_PAYLOAD),
    (GATE, "_PRODUCTION_PROPOSE", GATE._PRODUCTION_PROPOSE),
    (GATE, "_PRODUCTION_COMPATIBILITY_VALIDATE",
     GATE._PRODUCTION_COMPATIBILITY_VALIDATE),
    (GATE, "_PRODUCTION_WATCHED_VALIDATE",
     GATE._PRODUCTION_WATCHED_VALIDATE),
)
_FROZEN_PROTOCOL = (
    PLAN_SCHEMA, RING_SCHEMA, RING_COMPLETE_SCHEMA, RESULT_SCHEMA,
    COMPLETE_SCHEMA, PLAN_PREFIX, RING_PREFIX, RING_COMPLETE_PREFIX,
    RESULT_PREFIX, COMPLETE_PREFIX, RECORD_COUNT, PLAN_FILE, RESULT_FILE,
    COMPLETE_FILE, RINGS_DIRECTORY, RING_RESULT_FILE, RING_COMPLETE_FILE,
    CERTIFICATE_FILE, JULIA_RESULT_FILE, JULIA_STDERR_FILE, BLOBS_DIRECTORY,
    JULIA_REPLAY_RELATIVE, tuple(SOURCE_RELATIVES), tuple(FALSE_AUTHORITIES),
    PROGRESS_PREFIX, PROGRESS_SCHEMA, tuple(PYTHON_DISTRIBUTIONS),
    str(REPO), str(SCHEMA_PATH), tuple(GATE.EXPECTED_BLOB_NAMES),
    GATE.EXPECTED_RELEASE_SHA256, GATE.EXPECTED_RELEASE_MANIFEST_SHA256,
    tuple(GATE.EXPECTED_RANK_COUNTS),
)
_FROZEN_SCHEMA_STATE = (
    _SCHEMA_RAW, _canonical_bytes(_SCHEMA_DOCUMENT), _SCHEMA_VALIDATOR)


def _make_callpoint_guard(
        expected_locals, expected_externals, expected_protocol,
        expected_schema_state, row_builder, gate_guard, rejected):
    def require_callpoints() -> None:
        if (
                tuple(row_builder(name, globals().get(name))
                      for name, *_ in expected_locals) != expected_locals or
                any(getattr(owner, name, None) is not expected
                    for owner, name, expected in expected_externals) or
                (
                    PLAN_SCHEMA, RING_SCHEMA, RING_COMPLETE_SCHEMA,
                    RESULT_SCHEMA, COMPLETE_SCHEMA, PLAN_PREFIX, RING_PREFIX,
                    RING_COMPLETE_PREFIX, RESULT_PREFIX, COMPLETE_PREFIX,
                    RECORD_COUNT, PLAN_FILE, RESULT_FILE, COMPLETE_FILE,
                    RINGS_DIRECTORY, RING_RESULT_FILE, RING_COMPLETE_FILE,
                    CERTIFICATE_FILE, JULIA_RESULT_FILE, JULIA_STDERR_FILE,
                    BLOBS_DIRECTORY, JULIA_REPLAY_RELATIVE,
                    tuple(SOURCE_RELATIVES), tuple(FALSE_AUTHORITIES),
                    PROGRESS_PREFIX, PROGRESS_SCHEMA,
                    tuple(PYTHON_DISTRIBUTIONS),
                    str(REPO), str(SCHEMA_PATH),
                    tuple(GATE.EXPECTED_BLOB_NAMES),
                    GATE.EXPECTED_RELEASE_SHA256,
                    GATE.EXPECTED_RELEASE_MANIFEST_SHA256,
                    tuple(GATE.EXPECTED_RANK_COUNTS),
                ) != expected_protocol or
                (_SCHEMA_RAW, _canonical_bytes(_SCHEMA_DOCUMENT),
                 _SCHEMA_VALIDATOR) != expected_schema_state):
            raise rejected("campaign production callpoint closure changed")
        gate_guard()
    return require_callpoints


_require_callpoints_core = _make_callpoint_guard(
    _FROZEN_LOCAL_CALLPOINTS, _FROZEN_EXTERNAL_CALLPOINTS,
    _FROZEN_PROTOCOL, _FROZEN_SCHEMA_STATE, _callpoint_row,
    GATE._require_callpoints, WatchedJuliaG2Rejected)


def _bind_public_route(implementation, guard):
    def public(*args, **kwargs):
        guard()
        return implementation(*args, **kwargs)
    return public


run_real = _bind_public_route(_run_real_impl, _require_callpoints_core)
reopen_campaign = _bind_public_route(
    _reopen_campaign_impl, _require_callpoints_core)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--run-full-115-watched-julia-g2", action="store_true")
    parser.add_argument("--repo")
    parser.add_argument("--expected-commit")
    parser.add_argument("--output-dir")
    return parser


def main(argv: list[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    if not arguments.run_full_115_watched_julia_g2:
        print("UNRUN: full 115-ring watched/Julia G2 requires explicit opt-in")
        return 0
    if not all((arguments.repo, arguments.expected_commit, arguments.output_dir)):
        _reject("real campaign requires explicit repo, commit, and output")
    run_real(
        repo=arguments.repo, expected_commit=arguments.expected_commit,
        output_dir=arguments.output_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
