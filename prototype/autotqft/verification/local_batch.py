"""Exact one-shot and persistent local C1/C4/C5 verification.

Both modes share frozen-source/input transport and ordinary receipt assembly.
They retain distinct protocols, runtime accounting and failure policies. Only
complete exact N-domain C1 work is reused within a batch; no verdict is reused
across batches. Independent C6/C7 and release readers do not use this worker.
The archive-facing interfaces remain claim-scoped, not a new live search API.
"""

import hashlib
import os
import subprocess
import tempfile
import shutil
import time
from pathlib import Path

from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_runtime as RUNTIME
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification.closed_object import (
    BATCH_SCHEMA, BATCH_SCOPE, CAMPAIGN_BATCH_SCHEMA, CAMPAIGN_BATCH_SCOPE,
    BATCH_PRIMARY_ROUTES as PRIMARY_ROUTE,
    SCIENTIFIC_COUNTER_FIELDS,
    BATCH_FALSE_FIELDS as _FALSE_BATCH_FIELDS,
    BATCH_DIAGNOSTIC_FIELDS as _DIAGNOSTIC_FIELDS,
    CAMPAIGN_BOOLEAN_DIAGNOSTICS as _CAMPAIGN_BOOLEAN_DIAGNOSTICS,
    BATCH_EVALUATION_FIELDS as _EVALUATION_FIELDS,
)


REQUEST_SCHEMA = (
    "scientific-local-verification-batch-request@v1-candidate")

PRIMARY_CONTEXT = "archived_proposal_batch_primary_process"
CHILD_CONTEXT = "archived_proposal_batch_braided_child_process"
CHILD_ROUTE = (
    "shared-process-local-batch-parent-dependent-scalar-or-matrix-hexagon@v1")

_REPO = os.fspath(Path(__file__).resolve().parents[3])
_DRIVER_RELATIVE = (
    "prototype/jl/scientific_local_verification_driver.jl")

_COMPONENT_FILES = (
    "prototype/autotqft/verification/local_batch.py",
    "prototype/autotqft/verification/closed_object.py",
    "prototype/autotqft/verification/receipt.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/autotqft/evidence/files.py",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    _DRIVER_RELATIVE,
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
_JULIA_SNAPSHOT_FILES = (
    _DRIVER_RELATIVE,
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
CAMPAIGN_COMMAND_SCHEMA = (
    "scientific-local-verification-campaign-command@v1-candidate")


CAMPAIGN_IMPLEMENTATION_SCHEMA = (
    "scientific-local-verification-campaign-implementation@v1-candidate")


CAMPAIGN_IMPLEMENTATION_AUTHORITY = (
    "candidate_persistent_process_local_exact_batch_worker_no_independence_"
    "no_set_no_identity_no_writer")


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
    *["scientific_" + field for field in SCIENTIFIC_COUNTER_FIELDS],
}


class LocalVerificationBatchRejected(ValueError):
    """The immutable batch, output accounting, or receipt binding failed."""


class LocalVerificationBatchUnavailable(RuntimeError):
    """The pinned exact runtime could not be observed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _implementation_snapshot(mode=None):
    if mode not in {None, "primary", "braided_child"}:
        raise LocalVerificationBatchRejected("local-verification implementation mode is invalid")
    sources, rows = {}, []
    for relative in _COMPONENT_FILES:
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            if mode is not None:
                raise
            raise LocalVerificationCampaignUnavailable(
                "persistent local-verification component is unavailable") from exc
        sources[relative] = raw
        reference = (OBJECT.component_reference(relative, raw, batch=True)
                     if mode is not None else CONTRACT.source_component_reference(
                         relative, raw, profile="local-verification-campaign"))
        rows.append({"logical_name": relative, "artifact": reference})
    if mode is not None:
        return (*OBJECT.batch_implementation(rows, mode), sources)
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": CAMPAIGN_IMPLEMENTATION_AUTHORITY,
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
        "schema": CAMPAIGN_IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        implementation_id, CAMPAIGN_IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda item: item["artifact_id"])
    return document, raw, reference, closure, sources


def _validate_subject(reference, raw, label):
    if not isinstance(raw, bytes):
        raise LocalVerificationBatchRejected(label + " bytes are not frozen")
    try:
        CONTRACT.validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise LocalVerificationBatchRejected(
            label + " reference is invalid") from exc
    if expected != reference:
        raise LocalVerificationBatchRejected(
            label + " bytes differ from their reference")


def _normalize_items(items, *, require_canonical_json=False):
    if not isinstance(items, (tuple, list)) or not items:
        raise LocalVerificationBatchRejected(
            "local-verification batch requires a nonempty exact item list")
    normalized = []
    seen = set()
    for ordinal, item in enumerate(items):
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise LocalVerificationBatchRejected(
                "local-verification batch item is not reference plus bytes")
        reference, raw = item
        _validate_subject(
            reference, raw,
            "local-verification batch item %d" % ordinal)
        if require_canonical_json:
            try:
                document = CI.loads_exact_json(raw.decode("utf-8"))
            except (UnicodeDecodeError, TypeError, ValueError) as exc:
                raise LocalVerificationBatchRejected(
                    "braided-child batch item is not exact JSON") from exc
            if CI.canonical_bytes(document) != raw:
                raise LocalVerificationBatchRejected(
                    "persisted braided-child batch bytes are not canonical "
                    "exact JSON")
        artifact_id = reference["artifact_id"]
        if artifact_id in seen:
            raise LocalVerificationBatchRejected(
                "local-verification batch repeats a subject identity")
        seen.add(artifact_id)
        normalized.append((_copy_exact(reference), raw))
    return tuple(normalized)


def _implementation_failure_kernel(mode, profile, detail):
    if mode == "primary":
        return OBJECT.implementation_failure(profile, detail)
    return CHILD._implementation_failure(detail)


def _failure_batch(
        mode, items, profile, detail, *,
        parent_raw=None, parent_receipt_raw=None,
        kernel_launch_attempt_count=0, kernel_process_started_count=0):
    results = [{
        "item_id": reference["artifact_id"],
        "subject_sha256": _sha256(raw),
        "evaluation": {field: False for field in _EVALUATION_FIELDS},
        "kernel": _implementation_failure_kernel(
            mode, profile, detail),
    } for reference, raw in items]
    return {
        "schema": BATCH_SCHEMA,
        "scope": BATCH_SCOPE,
        "mode": mode,
        "item_ids": [row["item_id"] for row in results],
        "item_count": len(results),
        "result_count": len(results),
        "results": results,
        "parent_sha256": (
            None if parent_raw is None else _sha256(parent_raw)),
        "parent_receipt_sha256": (
            None if parent_receipt_raw is None else
            _sha256(parent_receipt_raw)),
        "diagnostics": {
            "kernel_process_launch_attempt_count":
                kernel_launch_attempt_count,
            "kernel_process_started_count": kernel_process_started_count,
            "runtime_attestation_observation_count": 1,
            "kernel_runtime_binding_validation_count": 0,
            "exact_n_domain_count": 0,
            "based_ring_evaluation_count": 0,
            "fusion_presentation_evaluation_count": 0,
            "braided_presentation_evaluation_count": 0,
            "parent_load_count": 0,
            "shared_process_local_batch": True,
            "fresh_process_per_item": False,
            "independent_replay_shared": False,
            "validated_kernel_result_completed": False,
        },
        **{field: False for field in _FALSE_BATCH_FIELDS},
    }


def _write_snapshot(snapshot_root, sources):
    for relative in _JULIA_SNAPSHOT_FILES:
        suffix = relative.removeprefix("prototype/jl/")
        target = os.path.join(snapshot_root, *suffix.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "xb") as handle:
            handle.write(sources[relative])


def _launch_kernel_process(arguments, *, environment):
    """One instrumentable launch point for the snapshotted batch kernel."""
    return subprocess.run(
        arguments,
        cwd=_REPO, env=environment, check=False,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=None)


def _write_request_files(root, mode, items, categorical_profile, *,
                         parent_raw=None, parent_receipt_raw=None, telemetry=None):
    """Write the same complete request for either process-lifetime contract."""
    item_rows = []
    for ordinal, (reference, raw) in enumerate(items):
        path = os.path.join(root, "subject-%06d.spec.json" % ordinal)
        with open(path, "xb") as handle:
            handle.write(raw)
        if telemetry is not None:
            telemetry["temporary_subject_file_write_count"] += 1
            telemetry["temporary_subject_byte_count"] += len(raw)
        row = {"item_id": reference["artifact_id"], "subject_path": path}
        if mode == "primary":
            row["categorical_profile"] = categorical_profile
        item_rows.append(row)
    parent_path = parent_receipt_path = None
    if mode == "braided_child":
        parent_path = os.path.join(root, "fusion-parent.spec.json")
        parent_receipt_path = os.path.join(root, "fusion-parent-receipt.json")
        with open(parent_path, "xb") as handle:
            handle.write(parent_raw)
        with open(parent_receipt_path, "xb") as handle:
            handle.write(parent_receipt_raw)
        if telemetry is not None:
            telemetry["temporary_parent_file_write_count"] += 2
            telemetry["temporary_parent_byte_count"] += len(parent_raw) + len(parent_receipt_raw)
    raw = CI.canonical_bytes({"schema": REQUEST_SCHEMA, "mode": mode,
                              "items": item_rows, "parent_path": parent_path,
                              "parent_receipt_path": parent_receipt_path})
    path = os.path.join(root, "batch-request.json")
    with open(path, "xb") as handle:
        handle.write(raw)
    if telemetry is not None:
        telemetry["temporary_request_file_write_count"] += 1
        telemetry["temporary_request_byte_count"] += len(raw)
    return path


def _run_kernel(
        mode, items, categorical_profile, runtime, sources, environment,
        *, parent_raw=None, parent_receipt_raw=None):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _failure_batch(
            mode, items, categorical_profile,
            "the pinned exact local-verification batch runtime is unavailable",
            parent_raw=parent_raw,
            parent_receipt_raw=parent_receipt_raw,
            kernel_launch_attempt_count=0,
            kernel_process_started_count=0)
    with tempfile.TemporaryDirectory(
            prefix="autotqft-local-verification-batch-") as temporary:
        request_path = _write_request_files(
            temporary, mode, items, categorical_profile,
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "batch-kernel.json")
        with open(runtime_path, "xb") as handle:
            handle.write(CI.canonical_bytes(runtime))
        snapshot_root = os.path.join(temporary, "jl")
        _write_snapshot(snapshot_root, sources)
        driver = os.path.join(
            snapshot_root, "scientific_local_verification_driver.jl")
        try:
            completed = _launch_kernel_process(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, driver, "batch",
                    request_path, runtime_path, output_path,
                ],
                environment=environment)
        except OSError:
            return _failure_batch(
                mode, items, categorical_profile,
                "the exact local-verification batch process could not start",
                parent_raw=parent_raw,
                parent_receipt_raw=parent_receipt_raw,
                kernel_launch_attempt_count=1,
                kernel_process_started_count=0)
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _failure_batch(
                mode, items, categorical_profile,
                "the exact local-verification batch process did not emit a result",
                parent_raw=parent_raw,
                parent_receipt_raw=parent_receipt_raw,
                kernel_launch_attempt_count=1,
                kernel_process_started_count=1)
        with open(output_path, "rb") as handle:
            raw = handle.read()
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return _failure_batch(
            mode, items, categorical_profile,
            "the exact local-verification batch result was not exact JSON",
            parent_raw=parent_raw,
            parent_receipt_raw=parent_receipt_raw,
            kernel_launch_attempt_count=1,
            kernel_process_started_count=1)
    try:
        # This means an accepted protocol completion, not merely that the OS
        # process exited.  A zero-exit process with malformed output remains
        # false after whole-batch poisoning below.
        document["diagnostics"]["validated_kernel_result_completed"] = True
        document["diagnostics"][
            "runtime_attestation_observation_count"] = 1
    except (KeyError, TypeError):
        return _failure_batch(
            mode, items, categorical_profile,
            "the exact local-verification batch result was malformed",
            parent_raw=parent_raw,
            parent_receipt_raw=parent_receipt_raw,
            kernel_launch_attempt_count=1,
            kernel_process_started_count=1)
    return document


def validate_kernel_batch(
        document, mode, items, categorical_profile, *,
        parent_raw=None, parent_receipt_raw=None, persistent_worker=False):
    """Bind actual inputs and apply the shared whole-batch poison policy."""
    try:
        return OBJECT.validate_kernel_batch(
            document, mode,
            tuple((ref["artifact_id"], _sha256(raw)) for ref, raw in items),
            categorical_profile,
            parent_sha256=None if parent_raw is None else _sha256(parent_raw),
            parent_receipt_sha256=(None if parent_receipt_raw is None else
                                   _sha256(parent_receipt_raw)),
            persistent_worker=persistent_worker,
            child_validator=CHILD.validate_braided_child_kernel)
    except OBJECT.BatchProtocolRejected as exc:
        if persistent_worker:
            raise LocalVerificationBatchRejected(str(exc)) from exc
        diagnostics = document["diagnostics"]
        return _failure_batch(
            mode, items, categorical_profile, str(exc),
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw,
            kernel_launch_attempt_count=diagnostics["kernel_process_launch_attempt_count"],
            kernel_process_started_count=diagnostics["kernel_process_started_count"])
    except OBJECT.ClosedObjectRejected as exc:
        raise LocalVerificationBatchRejected(str(exc)) from exc


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _batch_reference(batch):
    raw = CI.canonical_bytes(batch)
    return CONTRACT.artifact_reference(
        "local-verification-batch-kernel-sha256-" + _sha256(raw),
        BATCH_SCHEMA, raw), raw


def _put_artifact(store, reference, raw):
    _validate_subject(reference, raw, "local-verification batch evidence")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != raw:
        raise LocalVerificationBatchRejected(
            "local-verification batch artifact collision has unequal bytes")
    store[reference["artifact_id"]] = raw


def _common_execution_state(
        mode, items, categorical_profile, environment, *, parent=None):
    (implementation, implementation_raw, implementation_reference,
     component_closure, sources) = _implementation_snapshot(mode)
    clean = VERIFY_ENVIRONMENT.scrub_source_blind(
        environment, registry_raw=sources["prototype/theory_boundary_registry.json"])
    context = PRIMARY_CONTEXT if mode == "primary" else CHILD_CONTEXT
    try:
        runtime = RUNTIME.observe(
            clean, observation_context=context,
            operational_timeout_seconds=None, repo=_REPO)
    except (OSError, ValueError) as exc:
        raise LocalVerificationBatchUnavailable(
            "the pinned exact local-verification batch runtime could not be "
            "attested") from exc
    parent_raw = None
    parent_receipt_raw = None
    if parent is not None:
        parent_raw = parent["raw"]
        parent_receipt_raw = parent["receipt_raw"]
    emitted = _run_kernel(
        mode, items, categorical_profile, runtime, sources, clean,
        parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
    batch = validate_kernel_batch(
        emitted, mode, items, categorical_profile,
        parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    batch_reference, batch_raw = _batch_reference(batch)
    return {
        "implementation": implementation,
        "implementation_raw": implementation_raw,
        "implementation_reference": implementation_reference,
        "component_closure": component_closure,
        "sources": sources,
        "runtime_reference": runtime_reference,
        "runtime_raw": runtime_raw,
        "batch": batch,
        "batch_reference": batch_reference,
        "batch_raw": batch_raw,
    }


def _primary_executions_from_state(normalized, categorical_profile, state):
    """Assemble item receipts using the same ordinary closed-object owner."""
    return tuple(OBJECT.ClosedObjectExecution.from_validated_kernel(
        subject, row["kernel"],
        runtime=(state["runtime_reference"], state["runtime_raw"]),
        implementation=(state["implementation"], state["implementation_raw"],
                        state["implementation_reference"], state["component_closure"],
                        state["sources"]),
        batch_evidence=(state["batch_reference"], state["batch_raw"]))
        for subject, row in zip(normalized, state["batch"]["results"]))


def _braided_executions_from_state(parent_execution, parent_state, normalized, state):
    """Assemble each dependent receipt without changing its parent or mode."""
    return tuple(CHILD.BraidedChildExecution.from_validated_kernel(
        parent_execution, parent_state, subject, row["kernel"],
        runtime=(state["runtime_reference"], state["runtime_raw"]),
        implementation=(state["implementation"], state["implementation_raw"],
                        state["implementation_reference"],
                        state["component_closure"], state["sources"]),
        verification_route_profile=CHILD_ROUTE, fresh_process=False,
        batch_evidence=(state["batch_reference"], state["batch_raw"]))
        for subject, row in zip(normalized, state["batch"]["results"]))


def execute_primary_batch(
        items, categorical_profile="fusion_category", *, environment=None):
    """Verify every supplied closed presentation in one shared Julia process."""
    if categorical_profile not in OBJECT.PROPOSITION_PROFILES:
        raise LocalVerificationBatchRejected(
            "unsupported primary local-verification batch profile")
    normalized = _normalize_items(items)
    state = _common_execution_state(
        "primary", normalized, categorical_profile, environment)
    return _primary_executions_from_state(
        normalized, categorical_profile, state)


def execute_braided_child_batch(
        parent_execution, items, *, environment=None):
    """Verify all R children in one process after one exact parent reopen."""
    parent_state = CHILD._validate_parent_execution(parent_execution)
    parent_receipt_raw = parent_state[2]
    parent_raw = parent_state[4]
    normalized = _normalize_items(items, require_canonical_json=True)
    state = _common_execution_state(
        "braided_child", normalized, "fusion_category", environment,
        parent={"raw": parent_raw, "receipt_raw": parent_receipt_raw})
    return _braided_executions_from_state(
        parent_execution, parent_state, normalized, state)


class LocalVerificationCampaignRejected(ValueError):
    """A request, worker response, or exact binding is malformed."""


class LocalVerificationCampaignUnavailable(RuntimeError):
    """The configured persistent exact worker is operationally unavailable."""


def _launch_worker(arguments, *, environment):
    """One instrumentable process launch point for the persistent worker."""
    return subprocess.Popen(
        arguments, cwd=_REPO, env=environment,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=None,
        text=True, encoding="utf-8", bufsize=1)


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
                outcome: 0 for outcome in sorted(RECEIPT.OUTCOMES)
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
                self._environment, observation_context=PRIMARY_CONTEXT,
                operational_timeout_seconds=None, repo=_REPO)
            self._telemetry["runtime_observation_count"] = 1
            self._telemetry["runtime_attestation_process_launch_count"] = 1
            for runtime_mode, context in (
                    ("primary", PRIMARY_CONTEXT),
                    ("braided_child", CHILD_CONTEXT)):
                runtime = RUNTIME.bind_observation(observed["body"], context)
                RUNTIME.validate_live(runtime, repo=_REPO, expected_context=context)
                reference, raw = _runtime_reference(runtime)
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
                _JULIA_SNAPSHOT_FILES)
            self._telemetry["snapshot_byte_count"] = sum(
                len(self._sources[relative])
                for relative in _JULIA_SNAPSHOT_FILES)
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
                "--project=" + project, driver, "campaign",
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
        request_path = _write_request_files(
            request_directory, mode, items, categorical_profile,
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw,
            telemetry=self._telemetry)
        output_path = os.path.join(request_directory, "batch-result.json")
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
            batch = validate_kernel_batch(
                emitted, mode, items, categorical_profile,
                parent_raw=parent_raw,
                parent_receipt_raw=parent_receipt_raw, persistent_worker=True)
        except (KeyError, TypeError, ValueError) as exc:
            self._poison(
                "persistent exact worker emitted an invalid batch", exc)
        batch_raw = CI.canonical_bytes(batch)
        batch_reference = CONTRACT.artifact_reference(
            "local-verification-campaign-batch-sha256-" +
            _sha256(batch_raw), CAMPAIGN_BATCH_SCHEMA, batch_raw)
        diagnostics = batch["diagnostics"]
        for field in SCIENTIFIC_COUNTER_FIELDS:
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
        normalized = _normalize_items(items)
        state = self._state("primary", normalized, categorical_profile)
        return _primary_executions_from_state(
            normalized, categorical_profile, state)

    def execute_braided_child_batch(self, parent_execution, items):
        parent_state = CHILD._validate_parent_execution(parent_execution)
        parent_receipt_raw = parent_state[2]
        parent_raw = parent_state[4]
        normalized = _normalize_items(
            items, require_canonical_json=True)
        state = self._state(
            "braided_child", normalized, "fusion_category",
            parent_raw=parent_raw,
            parent_receipt_raw=parent_receipt_raw)
        return _braided_executions_from_state(
            parent_execution, parent_state, normalized, state)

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
