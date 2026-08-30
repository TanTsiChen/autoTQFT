#!/usr/bin/env python3
"""Default-unrun, no-authority R4_005 profiled-presolve experiment.

This module measures one operational question: whether the already reviewed
exact presolve environment improves the fifth rank-four fusion proposal.  It
does not enter the production campaign, archive an ATTEMPT, invoke a verifier,
assemble identity/SP2, or grant a scientific verdict.  All output is retained
as diagnostic evidence for deciding whether a separate proposer-v2 contract is
worth qualifying.
"""

from __future__ import annotations

import argparse
import builtins
import hashlib
import importlib.metadata
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time
import tomllib
from typing import Any, Callable

import jsonschema

import canonical_identity as CI
import causal_discovery_bounded_rank4_manifest as RANK4_MANIFEST
import db_schema as DBS
import production_specs as PRODUCTION
import solver_verifier_causal_proposal_profile_v2_candidate as PROFILE
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


PLAN_SCHEMA = (
    "causal-discovery-rank4-r4-005-profiled-presolve-experiment-plan@v1-candidate")
RESULT_SCHEMA = (
    "causal-discovery-rank4-r4-005-profiled-presolve-experiment-result@v1-candidate")
COMPLETE_SCHEMA = (
    "causal-discovery-rank4-r4-005-profiled-presolve-experiment-complete@v1-candidate")
FAILURE_SCHEMA = (
    "causal-discovery-rank4-r4-005-profiled-presolve-experiment-failure@v1-candidate")
CHILD_PROFILE_SCHEMA = (
    "scientific-scalar-category-profiled-proposal-driver-profile@v1-candidate")
STARTUP_SCHEMA = (
    "scientific-scalar-category-profiled-proposal-startup-attestation@v1-candidate")
COMMAND_SCHEMA = (
    "scientific-scalar-category-proposal-campaign-command@v1-candidate")
AUTHORITY = (
    "single_ring_profiled_presolve_diagnostic_only_no_scientific_verdict_no_"
    "campaign_identity_or_product_authority")

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
SCHEMA_PATH = _HERE / "schemas" / (
    "causal_discovery_rank4_r4_005_profiled_presolve_experiment_v1_candidate."
    "schema.json")
DRIVER_PATH = _HERE / "jl" / (
    "scientific_scalar_category_profiled_proposal_campaign_driver.jl")
_COMMIT = re.compile(r"^[0-9a-f]{40}$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")

_FALSE_AUTHORITY_FIELDS = (
    "scientific_authority",
    "categorifiability_authority",
    "category_validity_authority",
    "candidate_search_completeness_authority",
    "solution_family_exhaustion_authority",
    "category_equivalence_authority",
    "category_identity_authority",
    "own_canon_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)

_SOURCE_FILES = (
    "requirements.txt",
    "prototype/causal_discovery_rank4_r4_005_profiled_presolve_experiment.py",
    "prototype/jl/scientific_scalar_category_profiled_proposal_campaign_driver.jl",
    "prototype/schemas/causal_discovery_rank4_r4_005_profiled_presolve_experiment_v1_candidate.schema.json",
    "prototype/solver_verifier_causal_proposal_profile_v2_candidate.py",
    "prototype/causal_discovery_bounded_rank4_manifest.py",
    "prototype/campaigns/causal_discovery_bounded_rank4_manifest_v1.json",
    "prototype/schemas/causal_discovery_bounded_rank4_manifest_v1_candidate.schema.json",
    "prototype/solver_verifier_proposal_adapters_v2_candidate.py",
    "prototype/autotqft/__init__.py",
    "prototype/autotqft/backends/__init__.py",
    "prototype/autotqft/backends/julia_process.py",
    "prototype/solver_verifier_proposal_adapters.py",
    "prototype/solver_verifier_contract.py",
    "prototype/db_schema.py",
    "prototype/canonical_identity.py",
    "prototype/theory_boundary_registry.json",
    "prototype/production_specs.py",
    "prototype/braided_campaign.py",
    "prototype/discovery_campaign.py",
    "prototype/jl/scientific_scalar_category_proposal_campaign_driver.jl",
    "prototype/jl/scientific_scalar_category_proposal_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SparsePoly.jl",
    "prototype/jl/src/Presolve.jl",
    "prototype/jl/src/MSolveEngine.jl",
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
    "prototype/jl/src/Solve.jl",
)

_FROZEN_SCRUB_KEYS = tuple(PROFILE._SCRUB_KEYS)
_FROZEN_THREAD_ITEMS = tuple(sorted(PRODUCTION.THREAD_ENVIRONMENT.items()))
_PRODUCTION_RANK4_LOAD_COHORT = RANK4_MANIFEST.load_cohort
_PRODUCTION_VALIDATE_SPEC = DBS.validate_spec_v3
_PRODUCTION_ARTIFACT_REFERENCE = CONTRACT.artifact_reference
_PRODUCTION_PROFILE_DOCUMENT = PROFILE.profile_document
_PRODUCTION_BUILD_PROFILED_ENVIRONMENT = PROFILE.build_profiled_environment
_PRODUCTION_VALIDATE_PROFILED_ENVIRONMENT = PROFILE.validate_profiled_environment
_PRODUCTION_ADAPTER_PREPARE = ADAPTER._prepare_scalar_fusion_children
_PRODUCTION_ADAPTER_COMMAND = ADAPTER._category_driver_command
_PRODUCTION_ADAPTER_VALIDATE_OUTPUT = ADAPTER._validate_category_output
_PRODUCTION_ADAPTER_COMPLETE = ADAPTER._complete_scalar_category_children


class ProfiledPresolveExperimentRejected(ValueError):
    """The frozen diagnostic experiment contract or bytes changed."""


class ProfiledPresolveExperimentUnavailable(RuntimeError):
    """The explicitly requested diagnostic worker could not run."""


def _reject(message: str) -> None:
    raise ProfiledPresolveExperimentRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve value is not exact JSON") from exc


def _authorities() -> dict[str, bool]:
    return {field: False for field in _FALSE_AUTHORITY_FIELDS}


def _sync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _sync_file(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_new(path: Path, raw: bytes) -> None:
    if type(raw) is not bytes:
        _reject("profiled presolve durable leaf is not exact bytes")
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags, 0o600)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    finally:
        os.close(descriptor)
    _sync_directory(path.parent)


def _atomic_json(path: Path, document: dict[str, Any]) -> bytes:
    raw = CI.canonical_bytes(document)
    temporary = path.with_name(path.name + ".tmp")
    _write_new(temporary, raw)
    try:
        if path.exists() or path.is_symlink():
            _reject("profiled presolve durable leaf already exists")
        os.replace(temporary, path)
        _sync_directory(path.parent)
    except BaseException:
        if temporary.exists() and not temporary.is_symlink():
            temporary.unlink()
        raise
    return raw


def _load_canonical(path: Path, label: str) -> tuple[dict[str, Any], bytes]:
    try:
        if path.is_symlink() or not path.is_file():
            raise OSError(label + " is absent or indirect")
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise ProfiledPresolveExperimentRejected(
            label + " is unavailable or not exact JSON") from exc
    if type(document) is not dict or CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical JSON")
    return document, raw


def _file_row(repo: Path, relative: str) -> dict[str, Any]:
    root = repo.resolve()
    path = root.joinpath(*relative.split("/"))
    try:
        if path.is_symlink() or path.resolve() != path.absolute() or not path.is_file():
            raise OSError(relative)
        raw = path.read_bytes()
    except OSError as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve source is absent or indirect: " + relative) from exc
    return {"logical_name": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _git(repo: Path, *arguments: str) -> str:
    try:
        completed = subprocess.run(
            ["git", "-C", str(repo), *arguments], stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    except OSError as exc:
        raise ProfiledPresolveExperimentUnavailable(
            "git is unavailable for exact experiment binding") from exc
    if completed.returncode != 0:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve repository state is unavailable")
    try:
        return completed.stdout.decode("utf-8").strip()
    except UnicodeDecodeError as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve repository state is not UTF-8") from exc


def _require_repository(repo: str | os.PathLike[str], expected_commit: str) -> Path:
    root = Path(repo).resolve()
    if root != REPO.resolve() or not _COMMIT.fullmatch(expected_commit):
        _reject("profiled presolve repository or expected commit is malformed")
    if _git(root, "rev-parse", "HEAD") != expected_commit:
        _reject("profiled presolve repository is not at the expected commit")
    # A real experiment requires a selected clean detached checkout.
    symbolic = subprocess.run(
        ["git", "-C", str(root), "symbolic-ref", "-q", "HEAD"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL, check=False)
    if symbolic.returncode == 0:
        _reject("profiled presolve experiment requires a detached checkout")
    if _git(root, "status", "--porcelain=v1", "--untracked-files=all"):
        _reject("profiled presolve experiment requires an exact clean checkout")
    return root


def _ring_spec(ring_id: str, record: dict[str, Any]) -> dict[str, Any]:
    rows = [
        [str(left), str(right), str(output), int(multiplicity)]
        for left, right, output, multiplicity in record["N"]
    ]
    labels = sorted({label for row in rows for label in row[:3]}, key=int)
    document = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": ring_id,
        "cat": "",
        "labels": labels,
        "unit": "1",
        "N": rows,
        "F": {},
        "R": {},
        "unrecognised": [],
        "multiplicity_free": all(row[3] <= 1 for row in rows),
    }
    try:
        _PRODUCTION_VALIDATE_SPEC(document)
    except jsonschema.ValidationError as exc:
        raise ProfiledPresolveExperimentRejected(
            "R4_005 source record is not a scalar N-only spec") from exc
    if labels != ["1", "2", "3", "4"] or document["multiplicity_free"] is not True:
        _reject("R4_005 source record changed rank or multiplicity scope")
    return document


def _child_profile() -> dict[str, Any]:
    profile = _PRODUCTION_PROFILE_DOCUMENT()
    document = {
        "schema": CHILD_PROFILE_SCHEMA,
        "profile": profile["profile"],
        "profile_environment": _copy_exact(profile["solver_environment"]),
        "profile_sha256": profile["solver_environment_sha256"],
        "registry_sha256": profile["theory_boundary_registry_sha256"],
        "scrub_keys": list(_FROZEN_SCRUB_KEYS),
        "thread_environment": dict(_FROZEN_THREAD_ITEMS),
        "source_blind": True,
        "diagnostic_only": True,
        "solver_executed": False,
        "verifier_executed": False,
        "scientific_authority": False,
        "coverage_authority": False,
        "identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    if document["scrub_keys"] != sorted(document["scrub_keys"]):
        _reject("profiled presolve scrub-key inventory changed order")
    return document


def _runtime_binding(repo: Path, environment: dict[str, str]) -> dict[str, Any]:
    try:
        julia_token = environment["JULIA_BIN"].strip()
        project = Path(environment["JULIA_VERIFY_PROJECT"]).resolve()
        julia = shutil.which(julia_token, path=environment.get("PATH"))
        depot_value = environment["JULIA_DEPOT_PATH"]
    except (KeyError, TypeError, ValueError) as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve Julia runtime controls are absent") from exc
    expected_project = repo / "prototype" / "jl"
    depots = depot_value.split(os.pathsep)
    if (
            not julia or not os.path.isabs(julia) or
            Path(julia).is_symlink() or not os.access(julia, os.X_OK) or
            project != expected_project.resolve() or
            len(depots) != 1 or not depots[0] or
            not Path(depots[0]).is_absolute() or
            not Path(depots[0]).is_dir()):
        _reject("profiled presolve Julia runtime is not one exact project/depot")
    executable = Path(julia)
    raw = executable.read_bytes()
    requirements = repo / "requirements.txt"
    requirement_names = []
    for line in requirements.read_text(encoding="utf-8").splitlines():
        value = line.strip()
        if not value or value.startswith("#"):
            continue
        name, separator, expected_version = value.partition("==")
        if not separator or not name or not expected_version:
            _reject("profiled presolve Python requirement is not exactly pinned")
        requirement_names.append((name, expected_version))
    if len(requirement_names) != 9 or len({row[0] for row in requirement_names}) != 9:
        _reject("profiled presolve Python requirement denominator changed")
    try:
        packages = {name: importlib.metadata.version(name)
                    for name, _version in requirement_names}
    except importlib.metadata.PackageNotFoundError as exc:
        raise ProfiledPresolveExperimentUnavailable(
            "profiled presolve exact Python environment is incomplete") from exc
    if any(packages[name] != version for name, version in requirement_names):
        _reject("profiled presolve Python package versions differ from requirements")
    python_executable = Path(sys.executable).resolve()
    python_raw = python_executable.read_bytes()
    try:
        manifest = tomllib.loads(
            (repo / "prototype" / "jl" / "Manifest.toml").read_text(
                encoding="utf-8"))
        dependencies = manifest["deps"]
        manifest_packages = {
            name: dependencies[name][0]["version"]
            for name in ("Hecke", "Nemo", "Singular", "Singular_jll")
        }
    except (KeyError, OSError, TypeError, UnicodeError, ValueError,
            tomllib.TOMLDecodeError) as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve Julia Manifest runtime pins changed") from exc
    if "Oscar" in dependencies:
        _reject("profiled presolve package-minimal Julia environment changed")
    return {
        "julia_executable": {
            "logical_name": "configured-julia-executable",
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        },
        "project_toml": _file_row(repo, "prototype/jl/Project.toml"),
        "manifest_toml": _file_row(repo, "prototype/jl/Manifest.toml"),
        "julia_manifest_environment": {
            "julia_version": manifest["julia_version"],
            "package_versions": manifest_packages,
            "oscar_in_manifest": False,
        },
        "python_executable": {
            "logical_name": "configured-python-executable",
            "byte_count": len(python_raw),
            "sha256": _sha256(python_raw),
        },
        "python_implementation": platform.python_implementation(),
        "python_version": platform.python_version(),
        "python_requirements": _file_row(repo, "requirements.txt"),
        "python_packages": packages,
        "depot_count": 1,
        "thread_environment": dict(_FROZEN_THREAD_ITEMS),
        "runtime_attestation_required_before_dispatch": True,
        "physical_paths_persisted": False,
    }


def _prepare_context(
        repo: Path, expected_commit: str, environment: dict[str, str]) -> dict[str, Any]:
    if (
            type(environment) is not dict or
            any(type(key) is not str or type(value) is not str
                for key, value in environment.items())):
        _reject("profiled presolve environment is not an exact string mapping")
    loaded = _PRODUCTION_RANK4_LOAD_COHORT(repo=repo)
    manifest = loaded["manifest"]
    records = loaded["records"]
    if (
            len(records) != 10 or
            manifest["body"]["cohort"]["totals"]["nonzero_n_row_count"] != 214 or
            [row["cohort_ordinal"] for row in records] != list(range(1, 11)) or
            [row["ring_id"] for row in records] != list(RANK4_MANIFEST.COHORT_IDS)):
        _reject("profiled presolve full rank-4 denominator changed")
    selected = records[4]
    if selected["cohort_ordinal"] != 5 or selected["ring_id"] != "R4_005":
        _reject("profiled presolve diagnostic selection changed")
    input_document = _ring_spec(selected["ring_id"], selected["source_record"])
    input_raw = CI.canonical_bytes(input_document)
    input_reference = _PRODUCTION_ARTIFACT_REFERENCE(
        "profiled-r4-005-n-input-sha256-" + _sha256(input_raw),
        "spec@v3", input_raw)
    prepared = _PRODUCTION_ADAPTER_PREPARE(
        input_reference, input_raw, environment=environment,
        source_mode="source_blind_discovery")
    profiled_environment = _PRODUCTION_BUILD_PROFILED_ENVIRONMENT(
        prepared["environment"])
    profiled_environment.update(dict(_FROZEN_THREAD_ITEMS))
    profiled_environment.pop("JULIA_SYSIMAGE", None)
    _PRODUCTION_VALIDATE_PROFILED_ENVIRONMENT(profiled_environment)
    prepared = dict(prepared)
    prepared["environment"] = profiled_environment
    child_profile = _child_profile()
    runtime = _runtime_binding(repo, profiled_environment)
    sources = [_file_row(repo, relative) for relative in _SOURCE_FILES]
    manifest_raw = CI.canonical_bytes(manifest)
    body = {
        "authority": AUTHORITY,
        "campaign_binding": {
            "commit": expected_commit,
            "rank4_manifest_id": manifest["manifest_id"],
            "rank4_manifest_sha256": _sha256(manifest_raw),
            "rank4_record_count": 10,
            "rank4_nonzero_n_row_count": 214,
            "diagnostic_cohort_ordinal": 5,
            "diagnostic_ring_id": "R4_005",
            "categorical_rank": 4,
            "selection_is_operational_diagnostic_only": True,
            "selection_may_claim_rank4_completion": False,
        },
        "input_artifact": input_reference,
        "profile": child_profile,
        "runtime": runtime,
        "source_closure": sources,
        "execution_contract": {
            "persistent_worker_count": 1,
            "fusion_request_count": 1,
            "braiding_request_count": 0,
            "verifier_request_count": 0,
            "identity_request_count": 0,
            "sp2_request_count": 0,
            "timeout_or_candidate_cap_applied": False,
            "default_unrun": True,
            "resume_supported": False,
            "startup_attestation_before_dispatch": True,
            "raw_stdout_stderr_and_result_retained": True,
            "diagnostic_complete_published_last": True,
            "complete_transitive_source_closure_claimed": False,
        },
        "authority_boundaries": _authorities(),
    }
    experiment_id = (
        "r4-005-profiled-presolve-experiment-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-r4-005-profiled-presolve-experiment@v1", body])))
    plan = {"schema": PLAN_SCHEMA, "experiment_id": experiment_id, "body": body}
    CI.canonical_bytes(plan)
    try:
        _schema_validator().validate(plan)
    except jsonschema.ValidationError as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve plan violates its strict schema") from exc
    return {
        "repo": repo,
        "expected_commit": expected_commit,
        "environment": profiled_environment,
        "protected_roots": (
            repo.resolve(),
            Path(profiled_environment["JULIA_VERIFY_PROJECT"]).resolve(),
            Path(profiled_environment["JULIA_DEPOT_PATH"]).resolve(),
        ),
        "prepared": prepared,
        "input_raw": input_raw,
        "child_profile": child_profile,
        "plan": plan,
    }


def _validate_startup_attestation(
        document: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    required = {
        "schema", "profile", "profile_sha256", "registry_sha256",
        "profile_environment", "thread_environment", "runtime",
        "source_blind", "diagnostic_only", "scientific_authority",
        "coverage_authority", "identity_authority", "admission_authority",
        "release_authority", "writer_authority", "product_authority",
    }
    profile = context["child_profile"]
    if (
            type(document) is not dict or set(document) != required or
            document.get("schema") != STARTUP_SCHEMA or
            document.get("profile") != profile["profile"] or
            document.get("profile_sha256") != profile["profile_sha256"] or
            document.get("registry_sha256") != profile["registry_sha256"] or
            document.get("profile_environment") != profile["profile_environment"] or
            document.get("thread_environment") != profile["thread_environment"] or
            document.get("source_blind") is not True or
            document.get("diagnostic_only") is not True or
            any(document.get(field) is not False for field in (
                "scientific_authority", "coverage_authority", "identity_authority",
                "admission_authority", "release_authority", "writer_authority",
                "product_authority"))):
        _reject("profiled proposal startup attestation changed contract")
    runtime = document["runtime"]
    try:
        if set(runtime) != {
                "julia_runtime", "oscar_environment", "singular_runtime",
                "platform", "thread_environment"}:
            raise KeyError("runtime fields")
        julia_runtime = runtime["julia_runtime"]
        project = runtime["oscar_environment"]
        threads = runtime["thread_environment"]
        platform = runtime["platform"]
        singular = runtime["singular_runtime"]
        pinned = context["plan"]["body"]["runtime"][
            "julia_manifest_environment"]
        packages = project["package_versions"]
        if (
                set(julia_runtime) != {"implementation", "version"} or
                julia_runtime["implementation"] != "Julia" or
                julia_runtime["version"] != pinned["julia_version"] or
                set(project) != {
                    "project_identity", "project_toml_sha256",
                    "manifest_toml_sha256", "manifest_julia_version",
                    "package_versions"} or
                project["project_identity"] !=
                    "prototype/jl/Project.toml+Manifest.toml" or
                project["project_toml_sha256"] !=
                    context["plan"]["body"]["runtime"]["project_toml"]["sha256"] or
                project["manifest_toml_sha256"] !=
                    context["plan"]["body"]["runtime"]["manifest_toml"]["sha256"] or
                project["manifest_julia_version"] != pinned["julia_version"] or
                set(packages) != {"Hecke", "Nemo", "Singular", "Oscar"} or
                any(
                    set(packages[name]) != {"manifest", "runtime"} or
                    packages[name]["manifest"] !=
                        pinned["package_versions"][name] or
                    packages[name]["runtime"] !=
                        pinned["package_versions"][name]
                    for name in ("Hecke", "Nemo", "Singular")) or
                packages["Oscar"] != {
                    "manifest": "NOT_IN_PINNED_MANIFEST",
                    "runtime": "NOT_IN_PINNED_PROJECT"} or
                set(singular) != {
                    "julia_package_version", "singular_jll_manifest_version"} or
                singular["julia_package_version"] !=
                    pinned["package_versions"]["Singular"] or
                singular["singular_jll_manifest_version"] !=
                    pinned["package_versions"]["Singular_jll"] or
                set(threads) != {"julia_threads", "variables"} or
                threads["julia_threads"] != 1 or
                threads["variables"] != profile["thread_environment"] or
                set(platform) != {
                    "kernel", "architecture", "word_size_bits"} or
                type(platform["word_size_bits"]) is not int or
                not isinstance(platform["kernel"], str) or
                not isinstance(platform["architecture"], str)):
            raise KeyError("runtime")
    except (KeyError, TypeError) as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled proposal runtime attestation changed") from exc
    return _copy_exact(document)


def _paths_overlap(left: Path, right: Path) -> bool:
    first = left.resolve(strict=False)
    second = right.resolve(strict=False)
    return first == second or first in second.parents or second in first.parents


def _require_output_disjoint(context: dict[str, Any], output: Path) -> Path:
    try:
        protected = tuple(context["protected_roots"])
    except (KeyError, TypeError) as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve protected-root inventory is absent") from exc
    expected = (
        context["repo"].resolve(),
        Path(context["environment"]["JULIA_VERIFY_PROJECT"]).resolve(),
        Path(context["environment"]["JULIA_DEPOT_PATH"]).resolve(),
    )
    if (
            len(protected) != 3 or protected != expected or
            any(not isinstance(path, Path) for path in protected) or
            any(_paths_overlap(output, path) for path in protected)):
        _reject("profiled presolve output overlaps a protected input/runtime root")
    return output


def _integrity_snapshot(context: dict[str, Any]) -> dict[str, Any]:
    repo = _PRODUCTION_REQUIRE_REPOSITORY(
        context["repo"], context["expected_commit"])
    plan = context["plan"]
    runtime = _runtime_binding(repo, context["environment"])
    sources = [_file_row(repo, relative) for relative in _SOURCE_FILES]
    loaded = _PRODUCTION_RANK4_LOAD_COHORT(repo=repo)
    manifest = loaded["manifest"]
    selected = loaded["records"][4]
    input_document = _ring_spec(selected["ring_id"], selected["source_record"])
    input_raw = CI.canonical_bytes(input_document)
    input_reference = _PRODUCTION_ARTIFACT_REFERENCE(
        "profiled-r4-005-n-input-sha256-" + _sha256(input_raw),
        "spec@v3", input_raw)
    _PRODUCTION_VALIDATE_PROFILED_ENVIRONMENT(context["environment"])
    return {
        "commit": context["expected_commit"],
        "runtime": runtime,
        "source_closure": sources,
        "rank4_manifest_id": manifest["manifest_id"],
        "rank4_manifest_sha256": _sha256(CI.canonical_bytes(manifest)),
        "input_artifact": input_reference,
        "input_sha256": _sha256(input_raw),
        "profile": _child_profile(),
        "prepared_environment": _copy_exact(context["prepared"]["environment"]),
    }


def _expected_integrity_snapshot(context: dict[str, Any]) -> dict[str, Any]:
    body = context["plan"]["body"]
    return {
        "commit": body["campaign_binding"]["commit"],
        "runtime": _copy_exact(body["runtime"]),
        "source_closure": _copy_exact(body["source_closure"]),
        "rank4_manifest_id": body["campaign_binding"]["rank4_manifest_id"],
        "rank4_manifest_sha256": body["campaign_binding"][
            "rank4_manifest_sha256"],
        "input_artifact": _copy_exact(body["input_artifact"]),
        "input_sha256": _sha256(context["input_raw"]),
        "profile": _copy_exact(context["child_profile"]),
        "prepared_environment": _copy_exact(context["environment"]),
    }


def _require_integrity_match(
        actual: dict[str, Any], expected: dict[str, Any], phase: str) -> None:
    if phase not in {
            "prepare", "ready_before_dispatch", "postworker_prepublish",
            "precomplete"}:
        _reject("profiled presolve integrity phase is unsupported")
    if actual != expected:
        _reject("profiled presolve source/runtime integrity drifted at " + phase)


def _revalidate_context(context: dict[str, Any], phase: str) -> None:
    _require_integrity_match(
        _integrity_snapshot(context), _expected_integrity_snapshot(context), phase)


def _launch_worker(context: dict[str, Any], root: Path):
    environment = context["environment"]
    julia = shutil.which(environment["JULIA_BIN"], path=environment.get("PATH"))
    if julia is None:
        raise ProfiledPresolveExperimentUnavailable(
            "profiled presolve Julia executable disappeared before launch")
    command = _PRODUCTION_ADAPTER_COMMAND(
        environment, julia, environment["JULIA_VERIFY_PROJECT"],
        str(DRIVER_PATH), str(root))
    stderr_handle = open(root / "worker.stderr.log", "xb", buffering=0)
    try:
        process = subprocess.Popen(
            command, cwd=context["repo"], env=environment,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=stderr_handle, bufsize=0)
    except BaseException:
        stderr_handle.close()
        raise
    return process, stderr_handle


def _read_marker(process, protocol_handle, expected: bytes) -> None:
    if process.stdout is None:
        raise ProfiledPresolveExperimentUnavailable(
            "profiled proposal worker has no stdout channel")
    while True:
        line = process.stdout.readline()
        if line == b"":
            raise ProfiledPresolveExperimentUnavailable(
                "profiled proposal worker ended before a protocol marker")
        if type(line) is not bytes:
            _reject("profiled proposal worker protocol is not bytes")
        protocol_handle.write(line)
        protocol_handle.flush()
        if line.rstrip(b"\r\n") == expected:
            return


def _send_command(process, command_handle, command: dict[str, Any]) -> None:
    if process.stdin is None:
        raise ProfiledPresolveExperimentUnavailable(
            "profiled proposal worker has no command channel")
    raw = CI.canonical_bytes(command) + b"\n"
    command_handle.write(raw)
    command_handle.flush()
    process.stdin.write(raw)
    process.stdin.flush()


def _worker_protocol(
        context: dict[str, Any], root: Path, process, stderr_handle,
        integrity_revalidator: Callable[[dict[str, Any], str], None]) \
        -> dict[str, Any]:
    profile = context["child_profile"]
    ready = (
        "AUTOTQFT_PROFILED_PROPOSAL_CAMPAIGN_READY " +
        profile["profile_sha256"] + " " + profile["registry_sha256"]
    ).encode("ascii")
    protocol_path = root / "worker.stdout.log"
    input_path = root / "input.spec.json"
    output_path = root / "proposal-result.raw.json"
    attestation_path = root / "startup-attestation.json"
    started = time.perf_counter_ns()
    try:
        with (
                open(protocol_path, "xb", buffering=0) as protocol,
                open(root / "worker.commands.jsonl", "xb", buffering=0)
                as commands):
            _read_marker(process, protocol, ready)
            _sync_file(attestation_path)
            _sync_directory(root)
            attestation, _raw = _load_canonical(
                attestation_path, "profiled proposal startup attestation")
            _validate_startup_attestation(attestation, context)
            integrity_revalidator(context, "ready_before_dispatch")
            command = {
                "schema": COMMAND_SCHEMA,
                "command": "propose",
                "request_id": "request-000001",
                "mode": "fusion",
                "input_path": str(input_path),
                "output_path": str(output_path),
            }
            _send_command(process, commands, command)
            _read_marker(
                process, protocol,
                b"AUTOTQFT_PROPOSAL_CAMPAIGN_RESULT request-000001")
            _sync_file(output_path)
            _sync_directory(root)
            output, output_raw = _load_canonical(
                output_path, "profiled proposal raw output")
            _PRODUCTION_ADAPTER_VALIDATE_OUTPUT(
                output, "fusion", context["prepared"]["input_document"])
            close = {
                "schema": COMMAND_SCHEMA,
                "command": "close",
                "request_id": "close-000002",
                "mode": None,
                "input_path": None,
                "output_path": None,
            }
            _send_command(process, commands, close)
            _read_marker(
                process, protocol,
                b"AUTOTQFT_PROPOSAL_CAMPAIGN_CLOSED close-000002")
        if process.wait() != 0:
            raise ProfiledPresolveExperimentUnavailable(
                "profiled proposal worker did not close normally")
        _sync_file(protocol_path)
        _sync_file(root / "worker.commands.jsonl")
        stderr_handle.close()
        _sync_file(root / "worker.stderr.log")
        return {
            "output": output,
            "output_raw": output_raw,
            "startup_attestation": attestation,
            "elapsed_ns": time.perf_counter_ns() - started,
        }
    except BaseException:
        if process.poll() is None:
            process.kill()
            process.wait()
        if not stderr_handle.closed:
            stderr_handle.close()
        raise


def _persist_batch(root: Path, batch) -> list[dict[str, Any]]:
    directory = root / "adapter-artifacts"
    directory.mkdir(mode=0o700)
    _sync_directory(root)
    rows = []
    for ordinal, artifact_id in enumerate(batch.artifact_ids, 1):
        raw = batch.artifact_bytes(artifact_id)
        filename = "artifact-%06d-%s.json" % (ordinal, _sha256(artifact_id.encode())[:16])
        _write_new(directory / filename, raw)
        rows.append({
            "artifact_id": artifact_id,
            "file": "adapter-artifacts/" + filename,
            "byte_count": len(raw),
            "sha256": _sha256(raw),
        })
    _sync_directory(directory)
    return rows


def _diagnostic_file_rows(root: Path) -> list[dict[str, Any]]:
    rows = []
    for filename in (
            "proposal-result.raw.json", "startup-attestation.json",
            "worker.commands.jsonl", "worker.stderr.log", "worker.stdout.log"):
        path = root / filename
        if path.is_symlink() or not path.is_file():
            _reject("profiled presolve diagnostic leaf is absent or indirect")
        raw = path.read_bytes()
        rows.append({"file": filename, "byte_count": len(raw), "sha256": _sha256(raw)})
    return rows


def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        if SCHEMA_PATH.is_symlink() or not SCHEMA_PATH.is_file():
            raise OSError("profiled presolve schema is absent or indirect")
        schema = CI.loads_exact_json(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise ProfiledPresolveExperimentRejected(
            "profiled presolve schema is malformed") from exc
    return jsonschema.Draft202012Validator(schema)


def _run_prepared(
        context: dict[str, Any], output_directory: str | os.PathLike[str], *,
        launcher: Callable[[dict[str, Any], Path], Any] = _launch_worker,
        completer: Callable[[dict[str, Any], dict[str, Any]], Any] =
            _PRODUCTION_ADAPTER_COMPLETE,
        integrity_revalidator: Callable[[dict[str, Any], str], None] =
            _revalidate_context,
        fault_after: str | None = None) -> dict[str, Any]:
    declared_output = Path(output_directory)
    if not declared_output.is_absolute():
        _reject("profiled presolve output path is not absolute")
    output = declared_output.resolve(strict=False)
    _require_output_disjoint(context, output)
    parent = output.parent.resolve()
    if (
            output.exists() or output.is_symlink() or
            not parent.is_dir() or parent.is_symlink()):
        _reject("profiled presolve output must be a fresh external directory")
    output.mkdir(mode=0o700)
    _sync_directory(parent)
    try:
        plan_raw = _atomic_json(output / "plan.json", context["plan"])
        _atomic_json(output / "child-profile.json", context["child_profile"])
        _write_new(output / "input.spec.json", context["input_raw"])
        if fault_after == "prepared":
            raise RuntimeError("injected failure after durable preparation")
        process, stderr_handle = launcher(context, output)
        worker = _worker_protocol(
            context, output, process, stderr_handle, integrity_revalidator)
        if fault_after == "worker":
            raise RuntimeError("injected failure after worker return")
        integrity_revalidator(context, "postworker_prepublish")
        batch = completer(context["prepared"], worker["output"])
        artifacts = _persist_batch(output, batch)
        diagnostic_files = _diagnostic_file_rows(output)
        if fault_after == "adapter":
            raise RuntimeError("injected failure after adapter materialization")
        result = {
            "schema": RESULT_SCHEMA,
            "authority": AUTHORITY,
            "experiment_id": context["plan"]["experiment_id"],
            "plan_sha256": _sha256(plan_raw),
            "ring_id": "R4_005",
            "cohort_ordinal": 5,
            "categorical_rank": 4,
            "execution_outcome": worker["output"]["execution_outcome"],
            "raw_engine_candidates_seen": worker["output"][
                "raw_engine_candidates_seen"],
            "materialized_proposal_count": len(batch.proposal_ids),
            "adapter_artifact_count": len(artifacts),
            "adapter_artifacts": artifacts,
            "diagnostic_files": diagnostic_files,
            "worker_elapsed_ns": worker["elapsed_ns"],
            "solver_executed": True,
            "verifier_executed": False,
            "profiled_presolve_observation_only": True,
            "authority_boundaries": _authorities(),
        }
        _schema_validator().validate(result)
        result_raw = _atomic_json(output / "result.json", result)
        if fault_after == "result":
            raise RuntimeError("injected failure after result")
        reopened_plan, reopened_plan_raw = _load_canonical(
            output / "plan.json", "profiled presolve durable plan")
        reopened_profile, reopened_profile_raw = _load_canonical(
            output / "child-profile.json", "profiled presolve durable profile")
        reopened_input = (output / "input.spec.json").read_bytes()
        reopened_result, reopened_result_raw = _load_canonical(
            output / "result.json", "profiled presolve durable result")
        if (
                reopened_plan != context["plan"] or reopened_plan_raw != plan_raw or
                reopened_profile != context["child_profile"] or
                reopened_profile_raw != CI.canonical_bytes(context["child_profile"]) or
                reopened_input != context["input_raw"] or
                reopened_result != result or reopened_result_raw != result_raw):
            _reject("profiled presolve durable core closure changed on reopen")
        _schema_validator().validate(reopened_plan)
        _schema_validator().validate(reopened_result)
        for row in artifacts:
            artifact_path = output.joinpath(*row["file"].split("/"))
            if artifact_path.is_symlink() or not artifact_path.is_file():
                _reject("profiled presolve adapter artifact disappeared on reopen")
            artifact_raw = artifact_path.read_bytes()
            if (
                    len(artifact_raw) != row["byte_count"] or
                    _sha256(artifact_raw) != row["sha256"]):
                _reject("profiled presolve adapter artifact changed on reopen")
        if _diagnostic_file_rows(output) != diagnostic_files:
            _reject("profiled presolve diagnostic file closure changed on reopen")
        integrity_revalidator(context, "precomplete")
        complete = {
            "schema": COMPLETE_SCHEMA,
            "authority": AUTHORITY,
            "experiment_id": context["plan"]["experiment_id"],
            "plan_sha256": _sha256(plan_raw),
            "result_sha256": _sha256(result_raw),
            "ring_id": "R4_005",
            "cohort_ordinal": 5,
            "diagnostic_complete": True,
            "rank4_campaign_complete": False,
            "production_proposer_v2_qualified": False,
            "authority_boundaries": _authorities(),
        }
        _schema_validator().validate(complete)
        _atomic_json(output / "DIAGNOSTIC_COMPLETE.json", complete)
        return _copy_exact(complete)
    except BaseException as exc:
        complete_path = output / "DIAGNOSTIC_COMPLETE.json"
        if complete_path.exists() or complete_path.is_symlink():
            raise
        failure = {
            "schema": FAILURE_SCHEMA,
            "authority": AUTHORITY,
            "experiment_id": context["plan"]["experiment_id"],
            "failure_class": type(exc).__name__,
            "diagnostic_complete": False,
            "rank4_campaign_complete": False,
            "authority_boundaries": _authorities(),
        }
        _schema_validator().validate(failure)
        _atomic_json(output / "FAILURE.json", failure)
        raise


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run-r4-005-profiled-presolve-experiment", action="store_true",
        help="explicitly opt in to the real no-authority Julia diagnostic")
    parser.add_argument("--repo")
    parser.add_argument("--expected-commit")
    parser.add_argument("--output")
    return parser


def _run_real_core(
        repo: str | os.PathLike[str], expected_commit: str,
        output_directory: str | os.PathLike[str],
        environment: dict[str, str] | None) -> dict[str, Any]:
    root = _PRODUCTION_REQUIRE_REPOSITORY(repo, expected_commit)
    ambient = dict(os.environ if environment is None else environment)
    context = _PRODUCTION_PREPARE_CONTEXT(root, expected_commit, ambient)
    _PRODUCTION_REVALIDATE_CONTEXT(context, "prepare")
    return _PRODUCTION_RUN_PREPARED(
        context, output_directory, launcher=_PRODUCTION_LAUNCH_WORKER,
        completer=_PRODUCTION_COMPLETER,
        integrity_revalidator=_PRODUCTION_REVALIDATE_CONTEXT)


def _main_core(argv: list[str] | None, public_run) -> int:
    arguments = _parser().parse_args(argv)
    if not arguments.run_r4_005_profiled_presolve_experiment:
        print("UNRUN: real R4_005 profiled-presolve experiment requires explicit opt-in")
        return 2
    if not arguments.repo or not arguments.expected_commit or not arguments.output:
        raise SystemExit("explicit real diagnostic requires --repo, --expected-commit, and --output")
    public_run(arguments.repo, arguments.expected_commit, arguments.output)
    return 0


_PRODUCTION_REQUIRE_REPOSITORY = _require_repository
_PRODUCTION_PREPARE_CONTEXT = _prepare_context
_PRODUCTION_RUN_PREPARED = _run_prepared
_PRODUCTION_LAUNCH_WORKER = _launch_worker
_PRODUCTION_COMPLETER = _PRODUCTION_ADAPTER_COMPLETE
_PRODUCTION_REVALIDATE_CONTEXT = _revalidate_context
_PRODUCTION_RUN_REAL_CORE = _run_real_core
_PRODUCTION_MAIN_CORE = _main_core


def _default_state(functions):
    return tuple(
        (
            function,
            function.__defaults__,
            tuple(sorted((function.__kwdefaults__ or {}).items())),
        )
        for function in functions)


_INTERNAL_EXPECTED = (
    _reject, _sha256, _copy_exact, _authorities, _sync_directory, _sync_file,
    _write_new, _atomic_json, _load_canonical, _file_row, _git,
    _require_repository, _ring_spec, _child_profile, _runtime_binding,
    _prepare_context, _validate_startup_attestation, _paths_overlap,
    _require_output_disjoint, _integrity_snapshot,
    _expected_integrity_snapshot, _require_integrity_match,
    _revalidate_context, _launch_worker,
    _read_marker, _send_command, _worker_protocol, _persist_batch,
    _diagnostic_file_rows, _schema_validator, _run_prepared, _parser,
    _run_real_core, _main_core, _default_state,
)
_PRODUCTION_INTERNAL_CALLPOINTS = _INTERNAL_EXPECTED

_EXTERNAL_EXPECTED = (
    CI.canonical_bytes, CI.canonical_json, CI.loads_exact_json,
    hashlib.sha256, importlib.metadata.version, argparse.ArgumentParser,
    jsonschema.Draft202012Validator,
    jsonschema.Draft202012Validator.check_schema.__func__,
    jsonschema.Draft202012Validator.validate,
    os.open, os.fsync, os.close, os.fdopen, os.replace, os.access,
    os.path.isabs, shutil.which, subprocess.run, subprocess.Popen,
    time.perf_counter_ns, tomllib.loads, platform.python_implementation,
    platform.python_version, builtins.open, Path, Path.resolve, Path.absolute,
    Path.with_name, Path.joinpath, Path.read_bytes, Path.read_text, Path.mkdir,
    Path.unlink, Path.exists, Path.is_symlink, Path.is_file, Path.is_dir,
    Path.write_bytes, RANK4_MANIFEST.load_cohort,
    DBS.validate_spec_v3, CONTRACT.artifact_reference,
    PROFILE.profile_document, PROFILE.build_profiled_environment,
    PROFILE.validate_profiled_environment,
    ADAPTER._prepare_scalar_fusion_children, ADAPTER._category_driver_command,
    ADAPTER._validate_category_output,
    ADAPTER._complete_scalar_category_children,
)
_PRODUCTION_EXTERNAL_CALLPOINTS = _EXTERNAL_EXPECTED


_EXTERNAL_DEFAULT_FUNCTIONS = (
    CI.canonical_bytes, CI.canonical_json, CI.loads_exact_json,
    RANK4_MANIFEST.load_cohort, DBS.validate_spec_v3,
    CONTRACT.artifact_reference, PROFILE.profile_document,
    PROFILE.build_profiled_environment, PROFILE.validate_profiled_environment,
    ADAPTER._prepare_scalar_fusion_children, ADAPTER._category_driver_command,
    ADAPTER._validate_category_output,
    ADAPTER._complete_scalar_category_children,
)
_DEFAULT_EXPECTED = _default_state(
    _INTERNAL_EXPECTED + _EXTERNAL_DEFAULT_FUNCTIONS)

_CONSTANT_EXPECTED = (
    PLAN_SCHEMA, RESULT_SCHEMA, COMPLETE_SCHEMA, FAILURE_SCHEMA,
    CHILD_PROFILE_SCHEMA, STARTUP_SCHEMA, COMMAND_SCHEMA, AUTHORITY,
    _FALSE_AUTHORITY_FIELDS, _SOURCE_FILES, _FROZEN_SCRUB_KEYS,
    _FROZEN_THREAD_ITEMS, REPO.resolve(), SCHEMA_PATH.resolve(),
    DRIVER_PATH.resolve(), _COMMIT, _SHA256,
    os.O_RDONLY, os.O_WRONLY, os.O_CREAT, os.O_EXCL,
    getattr(os, "O_NOFOLLOW", 0), getattr(os, "O_DIRECTORY", 0),
    os.pathsep, subprocess.DEVNULL, subprocess.PIPE, sys.executable,
)


def _make_guard(
        internal_expected, external_expected, defaults_expected,
        constants_expected):
    frozen_internal = tuple(internal_expected)
    frozen_external = tuple(external_expected)
    frozen_defaults = tuple(defaults_expected)
    frozen_constants = tuple(constants_expected)
    frozen_reject = _reject
    frozen_default_state = _default_state

    def guard(_self=None):
        if _self is not guard:
            frozen_reject("profiled presolve guard is not self-bound")
        direct_internal = (
            _reject, _sha256, _copy_exact, _authorities, _sync_directory,
            _sync_file, _write_new, _atomic_json, _load_canonical, _file_row,
            _git, _require_repository, _ring_spec, _child_profile,
            _runtime_binding, _prepare_context, _validate_startup_attestation,
            _paths_overlap, _require_output_disjoint, _integrity_snapshot,
            _expected_integrity_snapshot, _require_integrity_match,
            _revalidate_context, _launch_worker,
            _read_marker, _send_command, _worker_protocol, _persist_batch,
            _diagnostic_file_rows, _schema_validator, _run_prepared, _parser,
            _run_real_core, _main_core, _default_state,
        )
        direct_external = (
            CI.canonical_bytes, CI.canonical_json, CI.loads_exact_json,
            hashlib.sha256, importlib.metadata.version,
            argparse.ArgumentParser, jsonschema.Draft202012Validator,
            jsonschema.Draft202012Validator.check_schema.__func__,
            jsonschema.Draft202012Validator.validate,
            os.open, os.fsync, os.close,
            os.fdopen, os.replace, os.access, os.path.isabs, shutil.which,
            subprocess.run, subprocess.Popen, time.perf_counter_ns,
            tomllib.loads, platform.python_implementation,
            platform.python_version, builtins.open, Path, Path.resolve,
            Path.absolute, Path.with_name, Path.joinpath, Path.read_bytes,
            Path.read_text, Path.mkdir, Path.unlink, Path.exists,
            Path.is_symlink, Path.is_file, Path.is_dir, Path.write_bytes,
            RANK4_MANIFEST.load_cohort, DBS.validate_spec_v3,
            CONTRACT.artifact_reference, PROFILE.profile_document,
            PROFILE.build_profiled_environment,
            PROFILE.validate_profiled_environment,
            ADAPTER._prepare_scalar_fusion_children,
            ADAPTER._category_driver_command,
            ADAPTER._validate_category_output,
            ADAPTER._complete_scalar_category_children,
        )
        named_internal_aliases = (
            _PRODUCTION_REQUIRE_REPOSITORY, _PRODUCTION_PREPARE_CONTEXT,
            _PRODUCTION_RUN_PREPARED, _PRODUCTION_LAUNCH_WORKER,
            _PRODUCTION_REVALIDATE_CONTEXT, _PRODUCTION_RUN_REAL_CORE,
            _PRODUCTION_MAIN_CORE,
        )
        expected_named_internal = (
            _require_repository, _prepare_context, _run_prepared,
            _launch_worker, _revalidate_context, _run_real_core, _main_core,
        )
        named_external_aliases = (
            _PRODUCTION_RANK4_LOAD_COHORT, _PRODUCTION_VALIDATE_SPEC,
            _PRODUCTION_ARTIFACT_REFERENCE, _PRODUCTION_PROFILE_DOCUMENT,
            _PRODUCTION_BUILD_PROFILED_ENVIRONMENT,
            _PRODUCTION_VALIDATE_PROFILED_ENVIRONMENT,
            _PRODUCTION_ADAPTER_PREPARE, _PRODUCTION_ADAPTER_COMMAND,
            _PRODUCTION_ADAPTER_VALIDATE_OUTPUT, _PRODUCTION_ADAPTER_COMPLETE,
            _PRODUCTION_COMPLETER,
        )
        expected_named_external = (
            RANK4_MANIFEST.load_cohort, DBS.validate_spec_v3,
            CONTRACT.artifact_reference, PROFILE.profile_document,
            PROFILE.build_profiled_environment,
            PROFILE.validate_profiled_environment,
            ADAPTER._prepare_scalar_fusion_children,
            ADAPTER._category_driver_command, ADAPTER._validate_category_output,
            ADAPTER._complete_scalar_category_children,
            ADAPTER._complete_scalar_category_children,
        )
        constants = (
            PLAN_SCHEMA, RESULT_SCHEMA, COMPLETE_SCHEMA, FAILURE_SCHEMA,
            CHILD_PROFILE_SCHEMA, STARTUP_SCHEMA, COMMAND_SCHEMA, AUTHORITY,
            _FALSE_AUTHORITY_FIELDS, _SOURCE_FILES,
            tuple(PROFILE._SCRUB_KEYS),
            tuple(sorted(PRODUCTION.THREAD_ENVIRONMENT.items())),
            REPO.resolve(), SCHEMA_PATH.resolve(), DRIVER_PATH.resolve(),
            _COMMIT, _SHA256, os.O_RDONLY, os.O_WRONLY,
            os.O_CREAT, os.O_EXCL, getattr(os, "O_NOFOLLOW", 0),
            getattr(os, "O_DIRECTORY", 0), os.pathsep, subprocess.DEVNULL,
            subprocess.PIPE, sys.executable,
        )
        if (
                len(direct_internal) != len(frozen_internal) or
                len(_PRODUCTION_INTERNAL_CALLPOINTS) != len(frozen_internal) or
                len(direct_external) != len(frozen_external) or
                len(_PRODUCTION_EXTERNAL_CALLPOINTS) != len(frozen_external) or
                any(actual is not expected for actual, expected in zip(
                    direct_internal, frozen_internal)) or
                any(actual is not expected for actual, expected in zip(
                    _PRODUCTION_INTERNAL_CALLPOINTS, frozen_internal)) or
                any(actual is not expected for actual, expected in zip(
                    direct_external, frozen_external)) or
                any(actual is not expected for actual, expected in zip(
                    _PRODUCTION_EXTERNAL_CALLPOINTS, frozen_external)) or
                any(actual is not expected for actual, expected in zip(
                    named_internal_aliases, expected_named_internal)) or
                any(actual is not expected for actual, expected in zip(
                    named_external_aliases, expected_named_external)) or
                frozen_default_state(
                    direct_internal + (
                        CI.canonical_bytes, CI.canonical_json,
                        CI.loads_exact_json, RANK4_MANIFEST.load_cohort,
                        DBS.validate_spec_v3, CONTRACT.artifact_reference,
                        PROFILE.profile_document,
                        PROFILE.build_profiled_environment,
                        PROFILE.validate_profiled_environment,
                        ADAPTER._prepare_scalar_fusion_children,
                        ADAPTER._category_driver_command,
                        ADAPTER._validate_category_output,
                        ADAPTER._complete_scalar_category_children,
                    )) != frozen_defaults or
                constants != frozen_constants):
            frozen_reject("profiled presolve production binding changed")

    return guard


_PUBLIC_GUARD = _make_guard(
    _INTERNAL_EXPECTED, _EXTERNAL_EXPECTED, _DEFAULT_EXPECTED,
    _CONSTANT_EXPECTED)
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD


def _bind_public_guard(inner):
    def public_guard():
        if (
                _require_callpoints is not public_guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not public_guard or
                _PUBLIC_GUARD is not inner or
                _PRODUCTION_PUBLIC_GUARD is not inner):
            raise ProfiledPresolveExperimentRejected(
                "profiled presolve public guard binding changed")
        inner(inner)
    return public_guard


_require_callpoints = _bind_public_guard(_PUBLIC_GUARD)
_PRODUCTION_REQUIRE_CALLPOINTS = _require_callpoints


def _make_public_run(core, guard):
    def public(
            repo: str | os.PathLike[str], expected_commit: str,
            output_directory: str | os.PathLike[str], *,
            environment: dict[str, str] | None = None) -> dict[str, Any]:
        if (
                public.__defaults__ is not None or
                public.__kwdefaults__ != {"environment": None} or
                run_real is not public or _PRODUCTION_PUBLIC_RUN is not public or
                _run_real_core is not core or
                _PRODUCTION_RUN_REAL_CORE is not core or
                _require_callpoints is not guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not guard):
            raise ProfiledPresolveExperimentRejected(
                "profiled presolve public run binding changed")
        guard()
        return core(repo, expected_commit, output_directory, environment)
    return public


run_real = _make_public_run(_PRODUCTION_RUN_REAL_CORE, _PRODUCTION_REQUIRE_CALLPOINTS)
run_real.__name__ = "run_real"
_PRODUCTION_PUBLIC_RUN = run_real


def _make_public_main(core, guard, public_run):
    def public(argv: list[str] | None = None) -> int:
        if (
                public.__defaults__ != (None,) or
                public.__kwdefaults__ is not None or
                main is not public or _PRODUCTION_PUBLIC_MAIN is not public or
                _main_core is not core or _PRODUCTION_MAIN_CORE is not core or
                _require_callpoints is not guard or
                _PRODUCTION_REQUIRE_CALLPOINTS is not guard or
                run_real is not public_run or
                _PRODUCTION_PUBLIC_RUN is not public_run):
            raise ProfiledPresolveExperimentRejected(
                "profiled presolve public main binding changed")
        guard()
        return core(argv, public_run)
    return public


main = _make_public_main(
    _PRODUCTION_MAIN_CORE, _PRODUCTION_REQUIRE_CALLPOINTS,
    _PRODUCTION_PUBLIC_RUN)
main.__name__ = "main"
_PRODUCTION_PUBLIC_MAIN = main

del _make_guard, _bind_public_guard, _make_public_run, _make_public_main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_PUBLIC_MAIN())
