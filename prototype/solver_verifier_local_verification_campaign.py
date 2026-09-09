"""Persistent exact C1/C4/C5 worker for source-blind discovery campaigns.

The worker is a process-local execution optimization, not another verifier.
It binds one implementation and both verifier runtime contexts, then evaluates
several separately validated immutable batches.  It never shares an untrusted
proposer process, an item verdict, independent evidence, equivalence, or
release state.
"""

import hashlib
import os
import shutil
import subprocess
import tempfile
import time

import canonical_identity as CI
from autotqft.backends import exact_runtime as RUNTIME
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as LOCAL
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import environment as VERIFY_ENVIRONMENT


CAMPAIGN_COMMAND_SCHEMA = (
    "scientific-local-verification-campaign-command@v1-candidate")
CAMPAIGN_BATCH_SCHEMA = (
    "scientific-local-verification-campaign-batch@v1-candidate")
CAMPAIGN_BATCH_SCOPE = (
    "one_immutable_batch_in_one_bound_persistent_exact_worker")
IMPLEMENTATION_SCHEMA = (
    "scientific-local-verification-campaign-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_persistent_process_local_exact_batch_worker_no_independence_"
    "no_set_no_identity_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_MODULE_RELATIVE = (
    "prototype/solver_verifier_local_verification_campaign.py")
_DRIVER_RELATIVE = (
    "prototype/jl/scientific_local_verification_campaign_driver.jl")
_COMPONENT_FILES = tuple(dict.fromkeys((
    *LOCAL._COMPONENT_FILES, _MODULE_RELATIVE, _DRIVER_RELATIVE,
)))
_SNAPSHOT_FILES = tuple(dict.fromkeys((
    *LOCAL._JULIA_SNAPSHOT_FILES, _DRIVER_RELATIVE,
)))
_DIAGNOSTIC_FIELDS = {
    "exact_n_domain_count", "based_ring_evaluation_count",
    "fusion_presentation_evaluation_count",
    "braided_presentation_evaluation_count", "parent_load_count",
    "worker_runtime_binding_consumed", "shared_process_campaign_worker",
    "fresh_process_per_batch", "independent_replay_shared",
    "validated_campaign_result_completed",
}
_BOOLEAN_DIAGNOSTIC_FIELDS = {
    "worker_runtime_binding_consumed", "shared_process_campaign_worker",
    "fresh_process_per_batch", "independent_replay_shared",
    "validated_campaign_result_completed",
}
_SCIENTIFIC_COUNTER_FIELDS = (
    "exact_n_domain_count", "based_ring_evaluation_count",
    "fusion_presentation_evaluation_count",
    "braided_presentation_evaluation_count", "parent_load_count",
)
_TELEMETRY_INTEGER_FIELDS = {
    "implementation_snapshot_count",
    "implementation_snapshot_elapsed_ns",
    "snapshot_file_write_count",
    "snapshot_byte_count",
    "snapshot_write_elapsed_ns",
    "runtime_observation_count",
    "runtime_observation_elapsed_ns",
    "runtime_attestation_process_launch_count",
    "runtime_attestation_file_write_count",
    "runtime_attestation_byte_count",
    "worker_process_launch_attempt_count",
    "worker_process_started_count",
    "worker_startup_elapsed_ns",
    "worker_restart_count",
    "batch_request_count",
    "sealed_batch_count",
    "last_sealed_batch_ordinal",
    "item_request_count",
    "primary_batch_count",
    "braided_child_batch_count",
    "temporary_subject_file_write_count",
    "temporary_subject_byte_count",
    "temporary_parent_file_write_count",
    "temporary_parent_byte_count",
    "temporary_request_file_write_count",
    "temporary_request_byte_count",
    "temporary_result_file_read_count",
    "temporary_result_byte_count",
    "temporary_request_directory_cleanup_count",
    "request_transport_write_elapsed_ns",
    "batch_roundtrip_elapsed_ns",
    "result_transport_read_elapsed_ns",
    "request_cleanup_elapsed_ns",
    "explicit_fsync_count",
    "worker_protocol_log_line_count",
    "worker_poison_count",
    *["scientific_" + field for field in _SCIENTIFIC_COUNTER_FIELDS],
}


class LocalVerificationCampaignRejected(ValueError):
    """A request, worker response, or exact binding is malformed."""


class LocalVerificationCampaignUnavailable(RuntimeError):
    """The configured persistent exact worker is operationally unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-local-verification-campaign-component@v1",
        relative, _sha256(raw),
    ]))
    suffix = relative.rsplit(".", 1)[-1]
    artifact_schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and (
                "/schemas/" in relative or
                relative.endswith(".schema.json"))) else
        "json-document-source@v1" if suffix == "json" else
        "python-source@v1" if suffix == "py" else
        "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    return CONTRACT.artifact_reference(
        "local-verification-campaign-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


def _implementation_snapshot():
    sources = {}
    rows = []
    for relative in _COMPONENT_FILES:
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            raise LocalVerificationCampaignUnavailable(
                "persistent local-verification component is unavailable") from exc
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "exact-local-c1-c4-c5-persistent-worker@v1"),
        "execution_modes": ["primary", "braided_child"],
        "worker_protocol": CAMPAIGN_COMMAND_SCHEMA,
        "components": rows,
        "one_implementation_snapshot_per_worker": True,
        "runtime_observations_per_worker": 1,
        "one_runtime_observation_per_verifier_context": False,
        "one_julia_process_per_worker": True,
        "multiple_separately_bound_immutable_batches": True,
        "fresh_process_per_batch": False,
        "exact_n_domain_reuse_across_batches": False,
        "complete_f_coordinates_checked_per_eligible_presentation": True,
        "all_pentagons_checked_per_eligible_presentation": True,
        "parent_nf_binding_checked_per_child": True,
        "complete_r_and_both_hexagons_checked_per_eligible_child": True,
        "unexpected_backend_failure_poisons_worker": True,
        "untrusted_proposer_process_shared": False,
        "independent_replay_shared": False,
        "equivalence_shared": False,
        "admission_shared": False,
        "release_shared": False,
        "writer_shared": False,
        "product_shared": False,
    }
    implementation_id = (
        "local-verification-campaign-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-local-verification-campaign-implementation@v1",
            body,
        ])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda item: item["artifact_id"])
    return document, raw, reference, closure, sources


def _write_snapshot(root, sources):
    for relative in _SNAPSHOT_FILES:
        suffix = relative.removeprefix("prototype/jl/")
        target = os.path.join(root, *suffix.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "xb") as handle:
            handle.write(sources[relative])


def _launch_worker(arguments, *, environment):
    """One instrumentable process launch point for the persistent worker."""
    return subprocess.Popen(
        arguments, cwd=_REPO, env=environment,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=None,
        text=True, encoding="utf-8", bufsize=1)


def _adapt_for_existing_scientific_validator(document):
    legacy = _copy_exact(document)
    diagnostics = legacy["diagnostics"]
    legacy["schema"] = LOCAL.BATCH_SCHEMA
    legacy["scope"] = LOCAL.BATCH_SCOPE
    legacy["diagnostics"] = {
        "kernel_process_launch_attempt_count": 1,
        "kernel_process_started_count": 1,
        "runtime_attestation_observation_count": 1,
        "kernel_runtime_binding_validation_count": 1,
        "exact_n_domain_count": diagnostics["exact_n_domain_count"],
        "based_ring_evaluation_count":
            diagnostics["based_ring_evaluation_count"],
        "fusion_presentation_evaluation_count":
            diagnostics["fusion_presentation_evaluation_count"],
        "braided_presentation_evaluation_count":
            diagnostics["braided_presentation_evaluation_count"],
        "parent_load_count": diagnostics["parent_load_count"],
        "shared_process_local_batch": True,
        "fresh_process_per_item": False,
        "independent_replay_shared": False,
        "validated_kernel_result_completed": True,
    }
    return legacy


def _validate_campaign_batch(
        document, mode, items, categorical_profile, *,
        parent_raw=None, parent_receipt_raw=None):
    required = {
        "schema", "scope", "mode", "item_ids", "item_count",
        "result_count", "results", "parent_sha256",
        "parent_receipt_sha256", "diagnostics", *LOCAL._FALSE_BATCH_FIELDS,
    }
    if not isinstance(document, dict) or set(document) != required:
        raise LocalVerificationCampaignRejected(
            "persistent worker batch fields changed")
    diagnostics = document["diagnostics"]
    if (
            document["schema"] != CAMPAIGN_BATCH_SCHEMA or
            document["scope"] != CAMPAIGN_BATCH_SCOPE or
            not isinstance(diagnostics, dict) or
            set(diagnostics) != _DIAGNOSTIC_FIELDS or
            diagnostics["worker_runtime_binding_consumed"] is not True or
            diagnostics["shared_process_campaign_worker"] is not True or
            diagnostics["fresh_process_per_batch"] is not False or
            diagnostics["independent_replay_shared"] is not False or
            diagnostics["validated_campaign_result_completed"] is not True):
        raise LocalVerificationCampaignRejected(
            "persistent worker batch scope or topology changed")
    integer_fields = _DIAGNOSTIC_FIELDS - _BOOLEAN_DIAGNOSTIC_FIELDS
    if any(
            type(diagnostics[field]) is not int or diagnostics[field] < 0
            for field in integer_fields):
        raise LocalVerificationCampaignRejected(
            "persistent worker batch count is invalid")
    legacy = _adapt_for_existing_scientific_validator(document)
    try:
        validated = LOCAL._validate_batch(
            legacy, mode, items, categorical_profile,
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
    except (KeyError, TypeError, ValueError) as exc:
        raise LocalVerificationCampaignRejected(
            "persistent worker batch failed exact scientific validation") from exc
    if not validated["diagnostics"]["validated_kernel_result_completed"]:
        raise LocalVerificationCampaignRejected(
            "persistent worker emitted a poisoned shared-process result")
    normalized = _copy_exact(document)
    normalized["results"] = validated["results"]
    return normalized


class LocalVerificationCampaignSession:
    """One content-bound persistent exact C1/C4/C5 verifier worker."""

    def __init__(self, *, environment=None):
        self._process = None
        self._temporary = None
        self._poisoned = False
        self._closed = False
        self._request_ordinal = 0
        self._telemetry = {
            **{field: 0 for field in _TELEMETRY_INTEGER_FIELDS},
            "result_outcome_counts": {
                outcome: 0 for outcome in sorted(CONTRACT.RECEIPT_OUTCOMES)
            },
        }
        try:
            started = time.perf_counter_ns()
            (
                self._implementation, self._implementation_raw,
                self._implementation_reference, self._component_closure,
                self._sources,
            ) = _implementation_snapshot()
            self._telemetry["implementation_snapshot_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            self._telemetry["implementation_snapshot_count"] = 1
            self._environment = VERIFY_ENVIRONMENT.scrub_source_blind(
                environment, registry_raw=self._sources["prototype/theory_boundary_registry.json"])
            self._runtime_references = {}
            self._runtime_raws = {}
            started = time.perf_counter_ns()
            observed = RUNTIME.observe(
                self._environment, observation_context=LOCAL.PRIMARY_CONTEXT,
                operational_timeout_seconds=None, repo=_REPO)
            self._telemetry["runtime_observation_count"] = 1
            self._telemetry["runtime_attestation_process_launch_count"] = 1
            for runtime_mode, context in (
                    ("primary", LOCAL.PRIMARY_CONTEXT),
                    ("braided_child", LOCAL.CHILD_CONTEXT)):
                runtime = RUNTIME.bind_observation(observed["body"], context)
                RUNTIME.validate_live(runtime, repo=_REPO, expected_context=context)
                reference, raw = LOCAL._runtime_reference(runtime)
                self._runtime_references[runtime_mode] = reference
                self._runtime_raws[runtime_mode] = raw
            self._telemetry["runtime_observation_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            self._temporary = tempfile.TemporaryDirectory(
                prefix="autotqft-local-verification-campaign-")
            self._root = os.path.realpath(self._temporary.name)
            snapshot_root = os.path.join(self._root, "jl")
            started = time.perf_counter_ns()
            _write_snapshot(snapshot_root, self._sources)
            self._telemetry["snapshot_write_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            self._telemetry["snapshot_file_write_count"] = len(
                _SNAPSHOT_FILES)
            self._telemetry["snapshot_byte_count"] = sum(
                len(self._sources[relative])
                for relative in _SNAPSHOT_FILES)
            runtime_paths = {}
            for runtime_mode in ("primary", "braided_child"):
                runtime_path = os.path.join(
                    self._root,
                    "runtime-attestation-" + runtime_mode + ".json")
                with open(runtime_path, "xb") as handle:
                    handle.write(self._runtime_raws[runtime_mode])
                runtime_paths[runtime_mode] = runtime_path
                self._telemetry[
                    "runtime_attestation_file_write_count"] += 1
                self._telemetry["runtime_attestation_byte_count"] += len(
                    self._runtime_raws[runtime_mode])
            driver = os.path.join(
                snapshot_root,
                _DRIVER_RELATIVE.removeprefix("prototype/jl/"))
            julia = self._environment.get("JULIA_BIN", "").strip()
            project = self._environment.get(
                "JULIA_VERIFY_PROJECT", "").strip()
            if not julia or not project:
                raise LocalVerificationCampaignUnavailable(
                    "persistent exact worker runtime is not configured")
            self._telemetry["worker_process_launch_attempt_count"] = 1
            started = time.perf_counter_ns()
            self._process = _launch_worker([
                julia, "--startup-file=no", "--history-file=no",
                "--project=" + project, driver,
                runtime_paths["primary"],
                runtime_paths["braided_child"], self._root,
            ], environment=self._environment)
            self._telemetry["worker_process_started_count"] = 1
            self._read_marker("AUTOTQFT_CAMPAIGN_READY canonical")
            self._telemetry["worker_startup_elapsed_ns"] = (
                time.perf_counter_ns() - started)
        except LocalVerificationCampaignUnavailable:
            self._abort()
            raise
        except (OSError, TypeError, ValueError) as exc:
            self._abort()
            raise LocalVerificationCampaignUnavailable(
                "persistent exact worker could not be initialized") from exc

    def __reduce__(self):
        raise TypeError("persistent local-verification sessions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("persistent local-verification sessions are process-local")

    @property
    def mode(self):
        return "canonical"

    @property
    def telemetry(self):
        return _copy_exact(self._telemetry)

    def _read_marker(self, expected):
        if self._process is None or self._process.stdout is None:
            raise LocalVerificationCampaignUnavailable(
                "persistent exact worker has no response channel")
        while True:
            line = self._process.stdout.readline()
            if line == "":
                raise LocalVerificationCampaignUnavailable(
                    "persistent exact worker ended before its response")
            value = line.rstrip("\n")
            if value == expected:
                return
            self._telemetry["worker_protocol_log_line_count"] += 1

    def _abort(self):
        process = self._process
        self._process = None
        if process is not None and process.poll() is None:
            try:
                process.kill()
                process.wait()
            except OSError:
                pass
        if self._temporary is not None:
            self._temporary.cleanup()
            self._temporary = None

    def _poison(self, detail, exc=None):
        if not self._poisoned:
            self._poisoned = True
            self._telemetry["worker_poison_count"] += 1
        self._abort()
        error = LocalVerificationCampaignUnavailable(detail)
        if exc is None:
            raise error
        raise error from exc

    def _require_live(self):
        if self._closed:
            raise LocalVerificationCampaignRejected(
                "persistent exact worker is already closed")
        if self._poisoned or self._process is None:
            raise LocalVerificationCampaignUnavailable(
                "persistent exact worker is poisoned or unavailable")

    def _write_request(
            self, mode, items, categorical_profile, *,
            parent_raw=None, parent_receipt_raw=None):
        self._require_live()
        self._request_ordinal += 1
        request_id = "request-%06d" % self._request_ordinal
        request_directory = os.path.join(self._root, request_id)
        transport_started = time.perf_counter_ns()
        os.mkdir(request_directory)
        item_rows = []
        for ordinal, (reference, raw) in enumerate(items):
            path = os.path.join(
                request_directory, "subject-%06d.spec.json" % ordinal)
            with open(path, "xb") as handle:
                handle.write(raw)
            self._telemetry["temporary_subject_file_write_count"] += 1
            self._telemetry["temporary_subject_byte_count"] += len(raw)
            row = {
                "item_id": reference["artifact_id"],
                "subject_path": path,
            }
            if mode == "primary":
                row["categorical_profile"] = categorical_profile
            item_rows.append(row)
        parent_path = None
        parent_receipt_path = None
        if mode == "braided_child":
            parent_path = os.path.join(
                request_directory, "fusion-parent.spec.json")
            parent_receipt_path = os.path.join(
                request_directory, "fusion-parent-receipt.json")
            with open(parent_path, "xb") as handle:
                handle.write(parent_raw)
            with open(parent_receipt_path, "xb") as handle:
                handle.write(parent_receipt_raw)
            self._telemetry["temporary_parent_file_write_count"] += 2
            self._telemetry["temporary_parent_byte_count"] += (
                len(parent_raw) + len(parent_receipt_raw))
        request = {
            "schema": LOCAL.REQUEST_SCHEMA,
            "mode": mode,
            "items": item_rows,
            "parent_path": parent_path,
            "parent_receipt_path": parent_receipt_path,
        }
        request_path = os.path.join(request_directory, "batch-request.json")
        output_path = os.path.join(request_directory, "batch-result.json")
        request_raw = CI.canonical_bytes(request)
        with open(request_path, "xb") as handle:
            handle.write(request_raw)
        self._telemetry["temporary_request_file_write_count"] += 1
        self._telemetry["temporary_request_byte_count"] += len(request_raw)
        self._telemetry["request_transport_write_elapsed_ns"] += (
            time.perf_counter_ns() - transport_started)
        command = {
            "schema": CAMPAIGN_COMMAND_SCHEMA,
            "command": "verify",
            "request_id": request_id,
            "request_path": request_path,
            "output_path": output_path,
        }
        roundtrip_started = time.perf_counter_ns()
        try:
            self._process.stdin.write(CI.canonical_json(command) + "\n")
            self._process.stdin.flush()
            self._read_marker("AUTOTQFT_CAMPAIGN_RESULT " + request_id)
            read_started = time.perf_counter_ns()
            with open(output_path, "rb") as handle:
                raw = handle.read()
            self._telemetry["result_transport_read_elapsed_ns"] += (
                time.perf_counter_ns() - read_started)
            self._telemetry["temporary_result_file_read_count"] += 1
            self._telemetry["temporary_result_byte_count"] += len(raw)
            self._telemetry["batch_roundtrip_elapsed_ns"] += (
                time.perf_counter_ns() - roundtrip_started)
        except (
                AttributeError, BrokenPipeError, OSError, ValueError,
                LocalVerificationCampaignUnavailable) as exc:
            self._poison(
                "persistent exact worker failed during one batch", exc)
        finally:
            cleanup_started = time.perf_counter_ns()
            if os.path.isdir(request_directory):
                shutil.rmtree(request_directory)
                self._telemetry[
                    "temporary_request_directory_cleanup_count"] += 1
            self._telemetry["request_cleanup_elapsed_ns"] += (
                time.perf_counter_ns() - cleanup_started)
        try:
            document = CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            self._poison(
                "persistent exact worker result is not exact JSON", exc)
        self._telemetry["batch_request_count"] += 1
        self._telemetry["item_request_count"] += len(items)
        self._telemetry[
            "primary_batch_count" if mode == "primary" else
            "braided_child_batch_count"] += 1
        return document

    def _state(
            self, mode, items, categorical_profile, *,
            parent_raw=None, parent_receipt_raw=None):
        emitted = self._write_request(
            mode, items, categorical_profile,
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
        try:
            batch = _validate_campaign_batch(
                emitted, mode, items, categorical_profile,
                parent_raw=parent_raw,
                parent_receipt_raw=parent_receipt_raw)
        except LocalVerificationCampaignRejected as exc:
            self._poison(
                "persistent exact worker emitted an invalid batch", exc)
        batch_raw = CI.canonical_bytes(batch)
        batch_reference = CONTRACT.artifact_reference(
            "local-verification-campaign-batch-sha256-" +
            _sha256(batch_raw), CAMPAIGN_BATCH_SCHEMA, batch_raw)
        diagnostics = batch["diagnostics"]
        for field in _SCIENTIFIC_COUNTER_FIELDS:
            self._telemetry["scientific_" + field] += diagnostics[field]
        for row in batch["results"]:
            self._telemetry["result_outcome_counts"][
                row["kernel"]["outcome"]] += 1
        self._telemetry["sealed_batch_count"] += 1
        self._telemetry["last_sealed_batch_ordinal"] = self._request_ordinal
        return {
            "implementation": self._implementation,
            "implementation_raw": self._implementation_raw,
            "implementation_reference": self._implementation_reference,
            "component_closure": self._component_closure,
            "sources": self._sources,
            "runtime_reference": self._runtime_references[mode],
            "runtime_raw": self._runtime_raws[mode],
            "batch": batch,
            "batch_reference": batch_reference,
            "batch_raw": batch_raw,
        }

    def execute_primary_batch(
            self, items, categorical_profile="fusion_category"):
        if categorical_profile not in OBJECT.PROPOSITION_PROFILES:
            raise LocalVerificationCampaignRejected(
                "unsupported persistent primary profile")
        normalized = LOCAL._normalize_items(items)
        state = self._state("primary", normalized, categorical_profile)
        return LOCAL._primary_executions_from_state(
            normalized, categorical_profile, state)

    def execute_braided_child_batch(self, parent_execution, items):
        parent_state = CHILD._validate_parent_execution(parent_execution)
        parent_receipt_raw = parent_state[2]
        parent_raw = parent_state[4]
        normalized = LOCAL._normalize_items(
            items, require_canonical_json=True)
        state = self._state(
            "braided_child", normalized, "fusion_category",
            parent_raw=parent_raw,
            parent_receipt_raw=parent_receipt_raw)
        return LOCAL._braided_child_executions_from_state(
            parent_execution, normalized, state, parent_state)

    def close(self):
        if self._closed:
            return
        self._closed = True
        if self._poisoned or self._process is None:
            self._abort()
            return
        request_id = "close-%06d" % (self._request_ordinal + 1)
        command = {
            "schema": CAMPAIGN_COMMAND_SCHEMA,
            "command": "close",
            "request_id": request_id,
            "request_path": None,
            "output_path": None,
        }
        try:
            self._process.stdin.write(CI.canonical_json(command) + "\n")
            self._process.stdin.flush()
            self._read_marker("AUTOTQFT_CAMPAIGN_CLOSED " + request_id)
            returncode = self._process.wait()
            if returncode != 0:
                raise LocalVerificationCampaignUnavailable(
                    "persistent exact worker did not close cleanly")
        except (AttributeError, BrokenPipeError, OSError, ValueError) as exc:
            self._poison(
                "persistent exact worker could not close cleanly", exc)
        finally:
            self._abort()

    def __enter__(self):
        self._require_live()
        return self

    def __exit__(self, exc_type, _exc, _traceback):
        if exc_type is not None:
            self._abort()
            self._closed = True
            return False
        self.close()
        return False
