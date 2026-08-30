"""Path-free runtime attestation for exact Julia scientific actions.

The observation binds the repository-pinned ``prototype/jl`` Project and
Manifest bytes, exact-package versions, safe platform/thread facts, and typed
operational resource controls.  It deliberately persists no executable,
depot, user, host, or machine-local project path.
"""

import hashlib
import json
import math
import os
import platform as python_platform
import subprocess
import sys
import tomllib
from decimal import Decimal, InvalidOperation

import jsonschema

import canonical_identity as CI


SCHEMA = "exact-runtime-attestation@v1"
REQUIRED_KEYS = (
    "python_runtime",
    "julia_runtime",
    "oscar_environment",
    "singular_runtime",
    "platform",
    "thread_environment",
    "resource_controls",
)
OBSERVATION_CONTEXTS = frozenset({
    "first_positive_solver_process",
    "first_positive_fresh_replay_process",
    "candidate_equivalence_solver_process",
    "candidate_equivalence_fresh_replay_process",
    "candidate_equivalence_parent_receipt_process",
    "single_closed_presentation_primary_process",
    "braided_child_from_fusion_parent_process",
    "archived_proposal_batch_primary_process",
    "archived_proposal_batch_braided_child_process",
    "scalar_fusion_solution_family_coverage_replay_process",
    "scalar_braiding_solution_family_coverage_replay_process",
    "scalar_fusion_global_quotient_replay_process",
    "scalar_braiding_global_joint_quotient_replay_process",
    "braiding_domain_accounting_process",
})

_HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(_HERE)
SCHEMA_PATH = os.path.join(
    _HERE, "schemas", "exact_runtime_attestation_v1.schema.json")
PROBE = os.path.join(_HERE, "jl", "exact_runtime_probe.jl")
PROJECT_IDENTITY = "prototype/jl/Project.toml+Manifest.toml"


def _canonical_bytes(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False).encode("utf-8")


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _attestation_id(context, body):
    payload = {
        "observation_context": context,
        "body": body,
    }
    return "exact-runtime-attestation-sha256:" + _sha256(
        b"autoTQFT\0exact-runtime-attestation@v1\0" +
        _canonical_bytes(payload))


def _pinned_files(repo):
    project = os.path.join(repo, "prototype", "jl", "Project.toml")
    manifest = os.path.join(repo, "prototype", "jl", "Manifest.toml")
    if not os.path.isfile(project) or not os.path.isfile(manifest):
        raise ValueError("repository-pinned exact Julia environment is absent")
    return project, manifest


def _same_environment(configured_project, repo):
    expected_project, expected_manifest = _pinned_files(repo)
    configured = os.path.realpath(configured_project)
    project = os.path.join(configured, "Project.toml")
    manifest = os.path.join(configured, "Manifest.toml")
    if not os.path.isfile(project) or not os.path.isfile(manifest):
        raise ValueError("configured exact Julia environment is incomplete")
    if (
            open(project, "rb").read() != open(expected_project, "rb").read() or
            open(manifest, "rb").read() !=
            open(expected_manifest, "rb").read()):
        raise ValueError(
            "configured Julia Project/Manifest bytes differ from this "
            "checkout's pinned exact environment")
    return configured


def _resource_controls(operational_timeout_seconds):
    if operational_timeout_seconds is None:
        wall_time = "DISABLED"
    else:
        if (
                isinstance(operational_timeout_seconds, bool) or
                not isinstance(operational_timeout_seconds, (int, float)) or
                not math.isfinite(operational_timeout_seconds) or
                operational_timeout_seconds <= 0):
            raise ValueError(
                "operational timeout must be a finite positive number or absent")
        wall_time = format(operational_timeout_seconds, ".17g")
    return {
        "wall_time_seconds": wall_time,
        "memory_limit": "NOT_INSTALLED",
        "semantics": "operational_only_nonterminal_on_exhaustion",
    }


def _load_schema():
    with open(SCHEMA_PATH, encoding="utf-8") as handle:
        return json.load(handle)


def _manifest_version(manifest, name):
    entry = manifest.get("deps", {}).get(name)
    if entry is None:
        return None
    if isinstance(entry, list):
        if len(entry) != 1:
            raise ValueError("ambiguous %s entries in pinned Manifest" % name)
        entry = entry[0]
    version = entry.get("version")
    if not isinstance(version, str):
        raise ValueError("%s version is absent from pinned Manifest" % name)
    return version


def observe(
        environment, *, observation_context,
        operational_timeout_seconds=None, repo=REPO):
    """Observe one exact runtime using the supplied already-scrubbed env."""
    if observation_context not in OBSERVATION_CONTEXTS:
        raise ValueError("unsupported exact-runtime observation context")
    julia = environment.get("JULIA_BIN", "").strip()
    configured_project = environment.get(
        "JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not configured_project:
        raise ValueError(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required for attestation")
    project = _same_environment(configured_project, repo)
    resource_controls = _resource_controls(operational_timeout_seconds)
    completed = subprocess.run(
        [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            PROBE,
        ],
        cwd=repo,
        env=environment,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise ValueError("exact Julia runtime probe failed")
    try:
        julia_observation = CI.loads_exact_json(completed.stdout)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "exact Julia runtime probe did not emit exact JSON") from exc
    if set(julia_observation) != set(REQUIRED_KEYS) - {
            "python_runtime", "resource_controls"}:
        raise ValueError("exact Julia runtime probe fields changed")
    body = {
        "python_runtime": {
            "implementation": "CPython",
            "version": python_platform.python_version(),
        },
        **julia_observation,
        "resource_controls": resource_controls,
    }
    attestation = {
        "schema": SCHEMA,
        "attestation_id": _attestation_id(observation_context, body),
        "observation_context": observation_context,
        "body": body,
    }
    validate_live(
        attestation,
        required_keys=REQUIRED_KEYS,
        repo=repo)
    return attestation


def _validate(
        attestation, *, required_keys=REQUIRED_KEYS, repo=REPO,
        require_current_python=False):
    jsonschema.Draft202012Validator(_load_schema()).validate(attestation)
    if attestation["schema"] != SCHEMA:
        raise ValueError("unsupported exact-runtime attestation schema")
    if (
            len(required_keys) != len(REQUIRED_KEYS) or
            set(required_keys) != set(REQUIRED_KEYS)):
        raise ValueError("runtime-attestation required-key contract changed")
    body = attestation["body"]
    if set(body) != set(required_keys):
        raise ValueError("runtime attestation does not cover every required key")
    if attestation["attestation_id"] != _attestation_id(
            attestation["observation_context"], body):
        raise ValueError("exact-runtime attestation identity is stale")

    project, manifest = _pinned_files(repo)
    project_raw = open(project, "rb").read()
    manifest_raw = open(manifest, "rb").read()
    manifest_document = tomllib.loads(manifest_raw.decode("utf-8"))
    environment = body["oscar_environment"]
    if environment["project_identity"] != PROJECT_IDENTITY:
        raise ValueError("exact-runtime project identity changed")
    if environment["project_toml_sha256"] != _sha256(
            project_raw):
        raise ValueError("exact-runtime Project.toml binding is stale")
    if environment["manifest_toml_sha256"] != _sha256(
            manifest_raw):
        raise ValueError("exact-runtime Manifest.toml binding is stale")
    actual_julia_version = manifest_document.get("julia_version")
    if (
            body["julia_runtime"]["version"] != environment[
                "manifest_julia_version"] or
            environment["manifest_julia_version"] != actual_julia_version):
        raise ValueError("Julia runtime does not match the pinned manifest")
    for name in ("Hecke", "Nemo", "Singular"):
        row = environment["package_versions"][name]
        if (
                row["manifest"] != row["runtime"] or
                row["manifest"] != _manifest_version(
                    manifest_document, name)):
            raise ValueError("%s runtime differs from its manifest pin" % name)
    oscar = environment["package_versions"]["Oscar"]
    actual_oscar = _manifest_version(manifest_document, "Oscar")
    if actual_oscar is None:
        if oscar != {
                "manifest": "NOT_IN_PINNED_MANIFEST",
                "runtime": "NOT_IN_PINNED_PROJECT",
        }:
            raise ValueError("Oscar absence differs from the pinned manifest")
    elif oscar != {"manifest": actual_oscar, "runtime": actual_oscar}:
        raise ValueError("Oscar runtime differs from its manifest pin")
    singular = body["singular_runtime"]
    if singular["julia_package_version"] != environment[
            "package_versions"]["Singular"]["runtime"]:
        raise ValueError("Singular runtime observations disagree")
    if singular["singular_jll_manifest_version"] != _manifest_version(
            manifest_document, "Singular_jll"):
        raise ValueError("Singular_jll observation differs from its manifest pin")
    wall_time = body["resource_controls"]["wall_time_seconds"]
    if wall_time != "DISABLED":
        try:
            parsed_wall_time = Decimal(wall_time)
        except InvalidOperation as exc:
            raise ValueError("recorded operational timeout is invalid") from exc
        if not parsed_wall_time.is_finite() or parsed_wall_time <= 0:
            raise ValueError("recorded operational timeout is not positive")
    if sys.implementation.name != "cpython":
        raise ValueError("exact runtime requires CPython")
    if require_current_python and body["python_runtime"] != {
            "implementation": "CPython",
            "version": python_platform.python_version(),
    }:
        raise ValueError(
            "recorded Python runtime differs from the validating process")
    return attestation


def validate_recorded(
        attestation, *, required_keys=REQUIRED_KEYS, repo=REPO):
    """Validate portable recorded evidence and pinned-kernel consistency.

    A frozen artifact may be read on a different host or CPython patch
    release.  Platform, thread, and Python observations therefore remain
    content-bound evidence rather than current-host requirements.
    """
    return _validate(
        attestation, required_keys=required_keys, repo=repo,
        require_current_python=False)


def validate_live(
        attestation, *, required_keys=REQUIRED_KEYS, repo=REPO):
    """Validate a newly observed attestation against its producing Python."""
    return _validate(
        attestation, required_keys=required_keys, repo=repo,
        require_current_python=True)


def validate(attestation, *, required_keys=REQUIRED_KEYS, repo=REPO):
    """Compatibility alias for portable recorded-artifact validation."""
    return validate_recorded(
        attestation, required_keys=required_keys, repo=repo)


def canonical_digest(attestation):
    """Full canonical-byte digest for embedding in action receipts."""
    return _sha256(_canonical_bytes(attestation))
