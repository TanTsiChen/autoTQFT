#!/usr/bin/env python3
"""Fresh, single-F profiled proposer session for the R4_005 differential.

This process-local session reuses the existing proposer transport and output
validation.  Its immutable snapshot additionally binds one profile from a
small, versioned, fixed profile family and the child's pre-dispatch runtime
attestation.  It owns no scientific, execution, coverage, identity, or
lifecycle authority.
"""

from __future__ import annotations

import hashlib
import os
import re
import subprocess
import tempfile
import time
import tomllib

import canonical_identity as CI
import production_specs as PRODUCTION
import solver_verifier_causal_proposal_campaign as BASE
import solver_verifier_causal_proposal_exact_gb_profile_v4_candidate as EXACT_PROFILE
import solver_verifier_causal_proposal_profile_v3_candidate as PROFILE
import solver_verifier_causal_proposal_toric_profile_v5_candidate as TORIC_PROFILE
import solver_verifier_contract as CONTRACT
import solver_verifier_proposal_adapters_v2_candidate as ADAPTER


SNAPSHOT_SCHEMA = (
    "scientific-causal-profiled-proposal-campaign-snapshot@v2-candidate")
SESSION_PROFILE = (
    "persistent-untrusted-profiled-single-scalar-f-proposer@v2-candidate")
CHILD_PROFILE_SCHEMA = (
    "scientific-scalar-category-profiled-proposal-driver-profile@v2-candidate")
STARTUP_SCHEMA = (
    "scientific-scalar-category-profiled-proposal-startup-attestation@v2-candidate")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER_RELATIVE = (
    "prototype/jl/scientific_scalar_category_profiled_proposal_campaign_"
    "driver_v2_candidate.jl")
_JULIA_FILES = (
    _DRIVER_RELATIVE,
    "prototype/jl/scientific_scalar_category_profiled_proposal_campaign_driver.jl",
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
_CONTROLLER_FILES = (
    "prototype/solver_verifier_causal_profiled_proposal_campaign_v2_candidate.py",
    "prototype/solver_verifier_causal_proposal_campaign.py",
    "prototype/solver_verifier_causal_proposal_exact_gb_profile_v4_candidate.py",
    "prototype/solver_verifier_causal_proposal_toric_profile_v5_candidate.py",
    "prototype/solver_verifier_causal_proposal_profile_v3_candidate.py",
    "prototype/solver_verifier_causal_proposal_profile_v2_candidate.py",
    "prototype/solver_verifier_proposal_adapters_v2_candidate.py",
    "prototype/backends/__init__.py",
    "prototype/backends/julia_process.py",
    "prototype/solver_verifier_proposal_adapters.py",
    "prototype/solver_verifier_contract.py",
    "prototype/production_specs.py",
    "prototype/theory_boundary_registry.json",
)
_SESSION_COMPONENT_FILES = _CONTROLLER_FILES + _JULIA_FILES
_OPAQUE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:-]*$")
_THREAD_ITEMS = tuple(sorted(PRODUCTION.THREAD_ENVIRONMENT.items()))
_RUNTIME_KEYS = frozenset({
    "julia_runtime", "oscar_environment", "singular_runtime", "platform",
    "thread_environment",
})


class ProfiledProposalCampaignRejected(BASE.CausalProposalCampaignRejected):
    """A profiled session, arm, or snapshot changed exact contract."""


class ProfiledProposalCampaignUnavailable(BASE.CausalProposalCampaignUnavailable):
    """The fresh profiled proposer worker is operationally unavailable."""

    def __init__(self, detail, *, startup_failure=None, worker_exit=None):
        super().__init__(detail, worker_exit=worker_exit)
        self.startup_failure = (
            None if startup_failure is None else {
                **startup_failure,
                "stderr_raw": bytes(startup_failure["stderr_raw"]),
            })


def _profile_contract(arm: str):
    if type(arm) is str and arm in PROFILE.ARMS:
        return PROFILE
    if type(arm) is str and arm in EXACT_PROFILE.ARMS:
        return EXACT_PROFILE
    if type(arm) is str and arm in TORIC_PROFILE.ARMS:
        return TORIC_PROFILE
    raise ProfiledProposalCampaignRejected(
        "profiled proposer session selector is invalid")


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _reference(artifact_id: str, schema: str, raw: bytes):
    return CONTRACT.artifact_reference(artifact_id, schema, raw)


def _snapshot_sources():
    sources = {}
    rows = []
    for relative in _SESSION_COMPONENT_FILES:
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise ProfiledProposalCampaignUnavailable(
                "profiled proposer component is unavailable") from exc
        if relative in _JULIA_FILES:
            sources[relative] = raw
        rows.append([relative, len(raw), _sha256(raw)])
    digest = _sha256(CI.canonical_bytes([
        "autotqft-profiled-proposer-snapshot-components@v2", rows]))
    return sources, rows, digest


def _runtime_expectation(sources: dict[str, bytes]) -> dict:
    """Derive the exact child-runtime contract from snapshotted Julia bytes."""
    try:
        project_raw = sources["prototype/jl/Project.toml"]
        manifest_raw = sources["prototype/jl/Manifest.toml"]
        manifest = tomllib.loads(manifest_raw.decode("utf-8"))
        dependencies = manifest["deps"]
        package_versions = {
            name: dependencies[name][0]["version"]
            for name in ("Hecke", "Nemo", "Singular", "Singular_jll")
        }
    except (KeyError, IndexError, TypeError, UnicodeError, ValueError,
            tomllib.TOMLDecodeError) as exc:
        raise ProfiledProposalCampaignRejected(
            "profiled proposer Julia runtime pins changed") from exc
    if "Oscar" in dependencies:
        raise ProfiledProposalCampaignRejected(
            "profiled proposer package-minimal Julia environment changed")
    return {
        "julia_version": manifest["julia_version"],
        "project_toml_sha256": _sha256(project_raw),
        "manifest_toml_sha256": _sha256(manifest_raw),
        "package_versions": package_versions,
        "thread_environment": dict(_THREAD_ITEMS),
    }


def _child_profile(arm: str) -> dict:
    contract = _profile_contract(arm)
    profile = contract.profile_document(arm)
    return {
        "schema": CHILD_PROFILE_SCHEMA,
        "profile": profile["profile"],
        "arm": arm,
        "experimental_control": profile["experimental_control"],
        "profile_environment": _copy_exact(profile["solver_environment"]),
        "profile_sha256": profile["solver_environment_sha256"],
        "profile_document": _copy_exact(profile),
        "profile_reference": contract.profile_reference(arm),
        "registry_sha256": profile["theory_boundary_registry_sha256"],
        "scrub_keys": list(PROFILE.SCRUB_KEYS),
        "thread_environment": dict(_THREAD_ITEMS),
        "source_blind": True,
        "diagnostic_only": False,
        "solver_executed": False,
        "verifier_executed": False,
        "scientific_authority": False,
        "execution_authority": False,
        "coverage_authority": False,
        "identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "standalone_authority": False,
    }


def _parse_canonical(raw: bytes, label: str):
    if not isinstance(raw, bytes):
        raise ProfiledProposalCampaignRejected(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise ProfiledProposalCampaignRejected(label + " is not exact JSON") \
            from exc
    if CI.canonical_bytes(document) != raw:
        raise ProfiledProposalCampaignRejected(label + " is not canonical")
    return document


def _validate_runtime(runtime: dict, child: dict, expected: dict) -> dict:
    try:
        if type(runtime) is not dict or set(runtime) != _RUNTIME_KEYS:
            raise KeyError("runtime fields")
        julia = runtime["julia_runtime"]
        project = runtime["oscar_environment"]
        singular = runtime["singular_runtime"]
        platform = runtime["platform"]
        threads = runtime["thread_environment"]
        packages = project["package_versions"]
        pinned = expected["package_versions"]
        if (
                type(julia) is not dict or
                set(julia) != {"implementation", "version"} or
                julia["implementation"] != "Julia" or
                julia["version"] != expected["julia_version"] or
                type(project) is not dict or
                set(project) != {
                    "project_identity", "project_toml_sha256",
                    "manifest_toml_sha256", "manifest_julia_version",
                    "package_versions"} or
                project["project_identity"] !=
                    "prototype/jl/Project.toml+Manifest.toml" or
                project["project_toml_sha256"] !=
                    expected["project_toml_sha256"] or
                project["manifest_toml_sha256"] !=
                    expected["manifest_toml_sha256"] or
                project["manifest_julia_version"] !=
                    expected["julia_version"] or
                type(packages) is not dict or
                set(packages) != {"Hecke", "Nemo", "Singular", "Oscar"} or
                any(
                    type(packages[name]) is not dict or
                    set(packages[name]) != {"manifest", "runtime"} or
                    packages[name]["manifest"] != pinned[name] or
                    packages[name]["runtime"] != pinned[name]
                    for name in ("Hecke", "Nemo", "Singular")) or
                packages["Oscar"] != {
                    "manifest": "NOT_IN_PINNED_MANIFEST",
                    "runtime": "NOT_IN_PINNED_PROJECT"} or
                type(singular) is not dict or
                set(singular) != {
                    "julia_package_version", "singular_jll_manifest_version"} or
                singular["julia_package_version"] != pinned["Singular"] or
                singular["singular_jll_manifest_version"] !=
                    pinned["Singular_jll"] or
                type(threads) is not dict or
                set(threads) != {"julia_threads", "variables"} or
                type(threads["julia_threads"]) is not int or
                threads["julia_threads"] != 1 or
                threads["variables"] != child["thread_environment"] or
                type(platform) is not dict or
                set(platform) != {"kernel", "architecture", "word_size_bits"} or
                type(platform["kernel"]) is not str or
                not platform["kernel"] or
                type(platform["architecture"]) is not str or
                not platform["architecture"] or
                type(platform["word_size_bits"]) is not int or
                isinstance(platform["word_size_bits"], bool) or
                platform["word_size_bits"] not in {32, 64}):
            raise KeyError("runtime")
    except (KeyError, TypeError) as exc:
        raise ProfiledProposalCampaignRejected(
            "profiled proposer runtime attestation changed") from exc
    return _copy_exact(runtime)


def _validate_startup(
        document: dict, child: dict, runtime_expectation: dict) -> dict:
    required = {
        "schema", "profile", "arm", "profile_sha256", "registry_sha256",
        "profile_environment", "thread_environment", "runtime",
        "source_blind", "diagnostic_only", "scientific_authority",
        "execution_authority", "coverage_authority", "identity_authority",
        "admission_authority", "release_authority", "writer_authority",
        "product_authority", "standalone_authority",
    }
    if (
            type(document) is not dict or set(document) != required or
            document.get("schema") != STARTUP_SCHEMA or
            document.get("profile") != child["profile"] or
            document.get("arm") != child["arm"] or
            document.get("profile_sha256") != child["profile_sha256"] or
            document.get("registry_sha256") != child["registry_sha256"] or
            document.get("profile_environment") !=
                child["profile_environment"] or
            document.get("thread_environment") !=
                child["thread_environment"] or
            document.get("source_blind") is not True or
            document.get("diagnostic_only") is not False or
            any(document.get(field) is not False for field in (
                "scientific_authority", "execution_authority",
                "coverage_authority", "identity_authority",
                "admission_authority", "release_authority",
                "writer_authority", "product_authority",
                "standalone_authority"))):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer startup attestation changed contract")
    _validate_runtime(document.get("runtime"), child, runtime_expectation)
    return _copy_exact(document)


def _manifest_body(
        session_nonce: str, arm: str, component_digest: str,
        components: list, child: dict, startup: dict,
        runtime_expectation: dict) -> dict:
    contract = _profile_contract(arm)
    profile_document = contract.profile_document(arm)
    startup_raw = CI.canonical_bytes(startup)
    return {
        "session_profile": SESSION_PROFILE,
        "session_nonce": session_nonce,
        "arm": arm,
        "implementation_snapshot_sha256": component_digest,
        "components": [
            {"logical_name": row[0], "byte_count": row[1], "sha256": row[2]}
            for row in components],
        "solver_profile": profile_document,
        "solver_profile_reference": contract.profile_reference(arm),
        "child_profile": _copy_exact(child),
        "startup_attestation": _copy_exact(startup),
        "startup_attestation_reference": _reference(
            "profiled-proposer-startup-sha256-" + _sha256(startup_raw),
            STARTUP_SCHEMA, startup_raw),
        "runtime_expectation": _copy_exact(runtime_expectation),
        "source_blind": True,
        "request_count": 0,
        "scientific_authority": False,
        "execution_authority": False,
        "coverage_authority": False,
        "identity_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
        "standalone_authority": False,
    }


def validate_snapshot_manifest(document: dict) -> dict:
    if (
            type(document) is not dict or
            set(document) != {"schema", "session_id", "body"} or
            document.get("schema") != SNAPSHOT_SCHEMA or
            type(document.get("body")) is not dict):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer snapshot changed outer shape")
    body = document["body"]
    required = {
        "session_profile", "session_nonce", "arm",
        "implementation_snapshot_sha256", "components", "solver_profile",
        "solver_profile_reference", "child_profile", "startup_attestation",
        "startup_attestation_reference", "runtime_expectation",
        "source_blind", "request_count",
        "scientific_authority", "execution_authority", "coverage_authority",
        "identity_authority", "admission_authority", "release_authority",
        "writer_authority", "product_authority", "standalone_authority",
    }
    if (
            set(body) != required or
            body.get("session_profile") != SESSION_PROFILE or
            not isinstance(body.get("session_nonce"), str) or
            not _OPAQUE.fullmatch(body["session_nonce"]) or
            body.get("arm") not in (
                PROFILE.ARMS + EXACT_PROFILE.ARMS + TORIC_PROFILE.ARMS) or
            body.get("source_blind") is not True or
            body.get("request_count") != 0 or
            any(body.get(field) is not False for field in (
                "scientific_authority", "execution_authority",
                "coverage_authority", "identity_authority",
                "admission_authority", "release_authority",
                "writer_authority", "product_authority",
                "standalone_authority"))):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer snapshot changed authority or identity")
    arm = body["arm"]
    contract = _profile_contract(arm)
    contract.validate_profile_document(body["solver_profile"], arm)
    profile_raw = CI.canonical_bytes(body["solver_profile"])
    if body["solver_profile_reference"] != contract.profile_reference(arm):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer snapshot changed solver profile binding")
    child = _child_profile(arm)
    if body["child_profile"] != child:
        raise ProfiledProposalCampaignRejected(
            "profiled proposer snapshot changed child profile")
    runtime_expectation = body["runtime_expectation"]
    if (
            type(runtime_expectation) is not dict or
            set(runtime_expectation) != {
                "julia_version", "project_toml_sha256",
                "manifest_toml_sha256", "package_versions",
                "thread_environment"} or
            type(runtime_expectation.get("package_versions")) is not dict or
            set(runtime_expectation["package_versions"]) != {
                "Hecke", "Nemo", "Singular", "Singular_jll"}):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer runtime expectation changed shape")
    _validate_startup(
        body["startup_attestation"], child, runtime_expectation)
    startup_raw = CI.canonical_bytes(body["startup_attestation"])
    if body["startup_attestation_reference"] != _reference(
            "profiled-proposer-startup-sha256-" + _sha256(startup_raw),
            STARTUP_SCHEMA, startup_raw):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer startup reference is stale")
    rows = []
    for row in body["components"]:
        if (
                type(row) is not dict or
                set(row) != {"logical_name", "byte_count", "sha256"} or
                row.get("logical_name") not in _SESSION_COMPONENT_FILES or
                isinstance(row.get("byte_count"), bool) or
                not isinstance(row.get("byte_count"), int) or
                row["byte_count"] < 0 or
                not isinstance(row.get("sha256"), str) or
                not re.fullmatch(r"[0-9a-f]{64}", row["sha256"])):
            raise ProfiledProposalCampaignRejected(
                "profiled proposer component row is malformed")
        rows.append([row["logical_name"], row["byte_count"], row["sha256"]])
    if [row[0] for row in rows] != list(_SESSION_COMPONENT_FILES):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer component inventory changed")
    digest = _sha256(CI.canonical_bytes([
        "autotqft-profiled-proposer-snapshot-components@v2", rows]))
    if body["implementation_snapshot_sha256"] != digest:
        raise ProfiledProposalCampaignRejected(
            "profiled proposer component digest is stale")
    expected_id = "causal-proposal-campaign-session-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-profiled-proposer-campaign-session@v2", body]))
    if document["session_id"] != expected_id:
        raise ProfiledProposalCampaignRejected(
            "profiled proposer session identity is stale")
    # The explicit reference check above also proves these exact bytes.
    if profile_raw != CI.canonical_bytes(contract.profile_document(arm)):
        raise ProfiledProposalCampaignRejected(
            "profiled proposer profile bytes changed")
    return document


def loads_snapshot_manifest(raw: bytes) -> dict:
    return validate_snapshot_manifest(_parse_canonical(
        raw, "profiled proposer snapshot"))


class ProfiledCausalProposalCampaignSession(BASE.CausalProposalCampaignSession):
    """One fresh, exactly profiled, single scalar-F proposer worker."""

    def _startup_failure_observation(self):
        """Capture exact pre-session worker failure before temp cleanup."""
        process = self._process
        stderr_path = getattr(self, "_stderr_path", None)
        if process is None or stderr_path is None:
            return None
        returncode = process.poll()
        if returncode is None:
            try:
                returncode = process.wait(timeout=0.05)
            except subprocess.TimeoutExpired:
                returncode = None
        try:
            with open(stderr_path, "rb") as handle:
                stderr_raw = handle.read()
        except OSError:
            return None
        if returncode is None:
            wait_status_kind = "UNKNOWN"
            exit_code = None
            signal_number = None
        elif returncode < 0:
            wait_status_kind = "SIGNAL"
            exit_code = None
            signal_number = -returncode
        else:
            wait_status_kind = "EXIT_CODE"
            exit_code = returncode
            signal_number = None
        return {
            "wait_status_kind": wait_status_kind,
            "process_returncode": returncode,
            "exit_code": exit_code,
            "signal_number": signal_number,
            "stderr_raw": stderr_raw,
        }

    def __init__(self, *, session_nonce: str, arm: str, environment=None):
        self._process = None
        self._temporary = None
        self._closed = False
        self._poisoned = False
        self._request_ordinal = 0
        self._telemetry = {
            "session_profile": SESSION_PROFILE,
            "arm": arm,
            "implementation_snapshot_sha256": None,
            "implementation_snapshot_count": 0,
            "implementation_snapshot_file_count": 0,
            "implementation_snapshot_byte_count": 0,
            "worker_process_launch_attempt_count": 0,
            "worker_process_started_count": 0,
            "worker_restart_count": 0,
            "request_count": 0,
            "sealed_request_count": 0,
            "last_sealed_request_ordinal": 0,
            "fusion_request_count": 0,
            "braiding_request_count": 0,
            "raw_engine_candidates_seen": 0,
            "temporary_input_file_write_count": 0,
            "temporary_input_byte_count": 0,
            "temporary_output_file_read_count": 0,
            "temporary_output_byte_count": 0,
            "request_directory_cleanup_count": 0,
            "worker_protocol_log_line_count": 0,
            "worker_progress_event_count": 0,
            "worker_progress_observer_failure_count": 0,
            "worker_poison_count": 0,
            "snapshot_elapsed_ns": 0,
            "worker_startup_elapsed_ns": 0,
            "request_transport_write_elapsed_ns": 0,
            "proposal_roundtrip_elapsed_ns": 0,
            "result_transport_read_elapsed_ns": 0,
            "request_cleanup_elapsed_ns": 0,
            "explicit_fsync_count": 0,
        }
        try:
            if (
                    not isinstance(session_nonce, str) or
                    not _OPAQUE.fullmatch(session_nonce) or
                    arm not in (
                        PROFILE.ARMS + EXACT_PROFILE.ARMS +
                        TORIC_PROFILE.ARMS)):
                raise ProfiledProposalCampaignRejected(
                    "profiled proposer session selector is invalid")
            started = time.perf_counter_ns()
            self._sources, component_rows, component_digest = _snapshot_sources()
            runtime_expectation = _runtime_expectation(self._sources)
            self._telemetry["snapshot_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            self._telemetry["implementation_snapshot_sha256"] = component_digest
            self._telemetry["implementation_snapshot_count"] = 1
            self._telemetry["implementation_snapshot_file_count"] = len(
                component_rows)
            self._telemetry["implementation_snapshot_byte_count"] = sum(
                row[1] for row in component_rows)
            clean = ADAPTER._scrubbed_environment(environment)
            contract = _profile_contract(arm)
            self._environment = contract.build_profiled_environment(clean, arm)
            self._environment.update(dict(_THREAD_ITEMS))
            self._environment.pop("JULIA_SYSIMAGE", None)
            contract.validate_profiled_environment(self._environment, arm)
            julia, project = ADAPTER._julia_runtime(self._environment)
            self._temporary = tempfile.TemporaryDirectory(
                prefix="autotqft-profiled-proposal-campaign-")
            self._root = os.path.realpath(self._temporary.name)
            self._stderr_path = os.path.join(self._root, "worker.stderr.log")
            snapshot_root = os.path.join(self._root, "jl")
            BASE._write_snapshot(snapshot_root, self._sources)
            child = _child_profile(arm)
            child_path = os.path.join(self._root, "child-profile.json")
            with open(child_path, "xb") as handle:
                handle.write(CI.canonical_bytes(child))
            registry_path = os.path.join(
                self._root, "theory-boundary-registry.json")
            with open(os.path.join(
                    _REPO, "prototype", "theory_boundary_registry.json"),
                    "rb") as source:
                registry_raw = source.read()
            if _sha256(registry_raw) != child["registry_sha256"]:
                raise ProfiledProposalCampaignRejected(
                    "profiled proposer registry changed after snapshot")
            with open(registry_path, "xb") as handle:
                handle.write(registry_raw)
            driver = os.path.join(
                snapshot_root,
                _DRIVER_RELATIVE.removeprefix("prototype/jl/"))
            self._telemetry["worker_process_launch_attempt_count"] = 1
            started = time.perf_counter_ns()
            self._process = BASE._launch_worker(
                ADAPTER._category_driver_command(
                    self._environment, julia, project, driver, self._root),
                environment=self._environment)
            self._telemetry["worker_process_started_count"] = 1
            ready = (
                "AUTOTQFT_PROFILED_PROPOSAL_CAMPAIGN_V2_READY " +
                child["profile_sha256"] + " " + child["registry_sha256"])
            self._read_marker(ready)
            startup_path = os.path.join(self._root, "startup-attestation.json")
            with open(startup_path, "rb") as handle:
                startup_raw = handle.read()
            startup = _validate_startup(
                _parse_canonical(startup_raw, "profiled proposer startup"),
                child, runtime_expectation)
            body = _manifest_body(
                session_nonce, arm, component_digest, component_rows,
                child, startup, runtime_expectation)
            self._session_id = (
                "causal-proposal-campaign-session-sha256-" +
                _sha256(CI.canonical_bytes([
                    "autotqft-profiled-proposer-campaign-session@v2", body])))
            self._snapshot_manifest = {
                "schema": SNAPSHOT_SCHEMA,
                "session_id": self._session_id,
                "body": body,
            }
            validate_snapshot_manifest(self._snapshot_manifest)
            self._snapshot_manifest_raw = CI.canonical_bytes(
                self._snapshot_manifest)
            self._telemetry["worker_startup_elapsed_ns"] = (
                time.perf_counter_ns() - started)
        except (ProfiledProposalCampaignRejected,
                ProfiledProposalCampaignUnavailable):
            self._abort()
            raise
        except BASE.CausalProposalCampaignUnavailable as exc:
            startup_failure = self._startup_failure_observation()
            self._abort()
            raise ProfiledProposalCampaignUnavailable(
                "profiled proposer worker ended during startup",
                startup_failure=startup_failure) from exc
        except (OSError, TypeError, ValueError) as exc:
            self._abort()
            raise ProfiledProposalCampaignUnavailable(
                "profiled proposer worker could not be initialized") from exc

    @property
    def arm(self):
        return self._snapshot_manifest["body"]["arm"]

    @property
    def startup_attestation(self):
        return _copy_exact(
            self._snapshot_manifest["body"]["startup_attestation"])

    def execute(
            self, mode, input_raw, *, dispatch_observer=None,
            progress_observer=None):
        if mode != "fusion" or self._request_ordinal != 0:
            raise ProfiledProposalCampaignRejected(
                "profiled differential session accepts exactly one F request")
        return super().execute(
            mode, input_raw, dispatch_observer=dispatch_observer,
            progress_observer=progress_observer)

    def close(self):
        try:
            return super().close()
        except BASE.CausalProposalCampaignUnavailable as exc:
            raise ProfiledProposalCampaignUnavailable(
                "profiled proposer worker did not close cleanly") from exc
