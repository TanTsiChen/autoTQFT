"""Exact dependent and batched C1/C4/C5 verification.

Selected Python calls return ordinary item receipts without a native batch
envelope. All native calls use the canonical worker; a disposable call closes
it after one request. Complete exact N-domain C1 work is reused only within one
batch. Unexpected failures poison the operation without a successful prefix.
No verdict is reused across batches. A fresh single-input primary call retains
its ordinary proof, including optional matrix coefficient coordinates. Shared
batches retain their whole-batch evidence. Independent C6/C7 do not use this
worker. Archive-facing interfaces remain claim-scoped, not a new search API.
"""

import hashlib
import os
import subprocess
import tempfile
import shutil
import sys
import time
from pathlib import Path

from autotqft.evidence import exact_json as CI
from autotqft.completion import contract as COMPLETION
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.backends import julia_process as PROCESS
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import closed_object as OBJECT
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import scalar as SCALAR
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification.closed_object import (
    CAMPAIGN_BATCH_SCHEMA, CAMPAIGN_BATCH_SCOPE,
    CAMPAIGN_COMMAND_SCHEMA, CAMPAIGN_IMPLEMENTATION_SCHEMA,
    BATCH_PRIMARY_ROUTES as PRIMARY_ROUTE,
    SCIENTIFIC_COUNTER_FIELDS,
    BATCH_FALSE_FIELDS as _FALSE_BATCH_FIELDS,
    CAMPAIGN_BOOLEAN_DIAGNOSTICS as _CAMPAIGN_BOOLEAN_DIAGNOSTICS,
)


REQUEST_SCHEMA = (
    "scientific-local-verification-batch-request@v1-candidate")

PRIMARY_CONTEXT = "archived_proposal_batch_primary_process"
CHILD_CONTEXT = "archived_proposal_batch_braided_child_process"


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
    "prototype/autotqft/backends/julia_process.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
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


class BraidedChildUnavailable(RuntimeError):
    """The pinned exact runtime needed by the child checker is unavailable."""


def _python_child_kernel(parent_raw, child_raw, python_inputs):
    parent, child = python_inputs
    # Preserve the native loaded-data join, including explicit zero N
    # coordinates. The positive parent receipt was checked by this owner.
    parent_n = {tuple(row[:3]): row[3] for row in CI.loads_exact_json(parent_raw.decode())["N"]}
    child_n = {tuple(row[:3]): row[3] for row in CI.loads_exact_json(child_raw.decode())["N"]}
    same = (parent["basis_labels"] == child["basis_labels"]
            and parent["unit_label"] == child["unit_label"]
            and parent_n == child_n and parent["f_symbols"] == child["f_symbols"])
    result = OBJECT.child_implementation_failure("parent binding not evaluated")
    result.update(indexing="scalar@v1", parent_fusion_receipt_consumed=True,
        contract={"outcome": "PROVED", "detail":
            "exact parent receipt and complete parent/child spec@v3 bytes loaded"})
    if not same:
        result.update(outcome="INPUT_INVALID", detail=
            "braided child N/F coordinates do not exactly match its proved fusion parent",
            parent_binding={"outcome": "INPUT_INVALID", "detail":
                "child labels, unit, N, or complete F data differ from the parent"})
        return result
    try:
        verdict = SCALAR.check_braiding_after_fusion(child)
    except MemoryError:
        raise
    except Exception:
        return OBJECT.child_implementation_failure("the Python scalar child predicates did not close")
    detail = "both hexagon equations hold" if verdict["outcome"] == "PROVED" else verdict["detail"]
    result.update(outcome=verdict["outcome"], detail=detail,
        parent_binding={"outcome": "PROVED", "detail":
            "child labels, unit, N, indexing, and complete F data exactly match the proved parent"},
        braided={"outcome": verdict["outcome"], "detail": detail},
        braided_child_predicate_evaluated=True)
    return result


def execute_braided_child_presentation(
        parent_execution, child_reference, child_raw, *, environment=None,
        request_inputs=None):
    """Check one complete R child while consuming, not replaying, its F parent."""
    parent_state = OBJECT.validate_fusion_parent(parent_execution, request_inputs=request_inputs)
    _, _, parent_receipt_raw, _, parent_raw = parent_state
    if not isinstance(child_raw, bytes):
        raise OBJECT.BraidedChildRejected("braided-child subject bytes are not frozen")
    try:
        REFERENCE.validate(child_reference)
        expected_child = REFERENCE.build(
            child_reference["artifact_id"],
            child_reference["artifact_schema"], child_raw,
            media_type=child_reference["media_type"])
        child_document = CI.loads_exact_json(child_raw.decode("utf-8"))
    except (TypeError, ValueError, KeyError, UnicodeDecodeError) as exc:
        raise OBJECT.BraidedChildRejected(
            "braided-child subject reference or exact JSON is invalid") from exc
    if expected_child != child_reference:
        raise OBJECT.BraidedChildRejected(
            "braided-child subject bytes differ from their reference")
    if CI.canonical_bytes(child_document) != child_raw:
        raise OBJECT.BraidedChildRejected(
            "persisted braided-child bytes are not canonical exact JSON")

    python_inputs = (SCALAR.selected_presentation(parent_raw, braided=False),
                     SCALAR.selected_presentation(child_raw))
    if any(value is None for value in python_inputs):
        items = ((child_reference, child_raw),)
        with LocalVerificationCampaignSession(environment=environment) as session:
            state = session._state(
                "braided_child", items, "fusion_category",
                parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
        return _braided_executions_from_state(parent_execution, parent_state, items, state)[0]
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = snapshot_implementation(
         "standalone_child", python_exact=True)
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
        environment, registry_raw=implementation_snapshot["prototype/theory_boundary_registry.json"])
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "braided_child_from_fusion_parent_process"),
            operational_timeout_seconds=None,
            repo=_REPO, python_exact=True)
    except (OSError, ValueError) as exc:
        raise BraidedChildUnavailable(
            "the pinned exact braided-child runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _python_child_kernel(parent_raw, child_raw, python_inputs)
    OBJECT.validate_braided_child_kernel(kernel)
    return OBJECT.BraidedChildExecution.from_validated_kernel(
        parent_execution, parent_state, (child_reference, child_raw), kernel,
        runtime=(runtime_reference, runtime_raw),
        implementation=(implementation, implementation_raw,
                        implementation_reference, component_closure,
                        implementation_snapshot),
        verification_route_profile=OBJECT.CHILD_VERIFICATION_ROUTE_PROFILE,
        fresh_process=False)


def snapshot_implementation(mode=None, *, python_exact=False):
    if mode not in {None, "standalone_child"}:
        raise LocalVerificationBatchRejected("local-verification implementation mode is invalid")
    sources, rows = {}, []
    for relative in (*_COMPONENT_FILES, *(OBJECT.SCALAR_PYTHON_FILES if python_exact else ())):
        try:
            with open(os.path.join(_REPO, relative), "rb") as handle:
                raw = handle.read()
        except OSError as exc:
            if mode is not None:
                raise
            raise LocalVerificationCampaignUnavailable(
                "persistent local-verification component is unavailable") from exc
        sources[relative] = raw
        reference = REFERENCE.source_component_reference(
            relative, raw, profile=("braided-child" if mode == "standalone_child"
                                    else "local-verification-campaign"))
        rows.append({"logical_name": relative, "artifact": reference})
    profile = ("exact-parent-bound-scalar-or-matrix-braided-child@v1" if mode == "standalone_child"
               else "exact-local-c1-c4-c5-persistent-worker@v1")
    return (*OBJECT.implementation_document(rows, profile), sources)


def _validate_subject(reference, raw, label, *, error_type=LocalVerificationBatchRejected):
    if not isinstance(raw, bytes):
        raise error_type(label + " bytes are not frozen")
    try:
        REFERENCE.validate(reference)
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise error_type(
            label + " reference is invalid") from exc
    if expected != reference:
        raise error_type(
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
        normalized.append((CI.copy_exact(reference), raw))
    return tuple(normalized)


def _write_snapshot(snapshot_root, sources):
    for relative in _JULIA_SNAPSHOT_FILES:
        suffix = relative.removeprefix("prototype/jl/")
        target = os.path.join(snapshot_root, *suffix.split("/"))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "xb") as handle:
            handle.write(sources[relative])


def _write_request_files(root, mode, items, categorical_profile, *,
                         parent_raw=None, parent_receipt_raw=None, telemetry=None,
                         coefficient_evidence=None, splitting_evidence=None):
    """Write one complete immutable request for the canonical worker."""
    item_rows = []
    auxiliary_paths = {}
    for key, evidence in (("coefficient_path", coefficient_evidence), ("splitting_path", splitting_evidence)):
        if evidence is None:
            continue
        path = os.path.join(root, key + ".json")
        with open(path, "xb") as handle:
            handle.write(evidence[1])
        auxiliary_paths[key] = path
        if telemetry is not None:
            telemetry["temporary_request_file_write_count"] += 1
            telemetry["temporary_request_byte_count"] += len(evidence[1])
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
            row.update(auxiliary_paths)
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


def validate_kernel_batch(
        document, mode, items, categorical_profile, *,
        parent_raw=None, parent_receipt_raw=None, persistent_worker=True,
        coefficient_evidence=None, splitting_evidence=None):
    """Bind actual inputs and apply the shared whole-batch poison policy."""
    try:
        checked = OBJECT.validate_kernel_batch(
            document, mode,
            tuple((ref["artifact_id"], _sha256(raw)) for ref, raw in items),
            categorical_profile,
            parent_sha256=None if parent_raw is None else _sha256(parent_raw),
            parent_receipt_sha256=(None if parent_receipt_raw is None else
                                   _sha256(parent_receipt_raw)),
            persistent_worker=persistent_worker,
            child_validator=OBJECT.validate_braided_child_kernel)
        for key, evidence in (("coefficient_home_sha256", coefficient_evidence),
                               ("splitting_basis_sha256", splitting_evidence)):
            expected = None if evidence is None else evidence[0]["sha256"]
            if any(row.get(key) != expected for row in checked["results"]):
                raise OBJECT.ClosedObjectRejected("worker changed an auxiliary input")
        return checked
    except OBJECT.ClosedObjectRejected as exc:
        raise LocalVerificationBatchRejected(str(exc)) from exc


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return REFERENCE.build(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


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
    return tuple(OBJECT.BraidedChildExecution.from_validated_kernel(
        parent_execution, parent_state, subject, row["kernel"],
        runtime=(state["runtime_reference"], state["runtime_raw"]),
        implementation=(state["implementation"], state["implementation_raw"],
                        state["implementation_reference"],
                        state["component_closure"], state["sources"]),
        verification_route_profile=OBJECT.CHILD_ROUTE, fresh_process=False,
        batch_evidence=(state["batch_reference"], state["batch_raw"]))
        for subject, row in zip(normalized, state["batch"]["results"]))


def verify_one_proposal(
        batch, proposal_id, *, parent_execution=None, environment=None):
    """Dispatch exactly one archived proposal to its route-scoped verifier.

    The immutable proposal bundle remains ``NOT_YET_VERIFIED``; the returned
    process-local execution capability carries the separate scoped receipt.
    No set, quotient, category-identity, admission, or writer operation is
    scheduled here.
    """
    if not isinstance(batch, COMPLETION.MaterializedProposalBatch):
        raise LocalVerificationBatchRejected(
            "proposal verification requires a resolved proposal batch")
    request = batch.request
    batch.bundle  # Validate the complete proposal accounting at this boundary.
    reference, raw = batch.proposal(proposal_id)
    body = request["body"]
    route = body["solver_route_profile"]
    if route in COMPLETION.DIRECT_REQUEST_FIELDS:
        try:
            COMPLETION.validate_direct_request(request)
        except COMPLETION.CompletionContractRejected as exc:
            raise LocalVerificationBatchRejected("proposal has the wrong direct verifier binding") from exc
    if route in {
            "scalar-pentagon-normal-return-batch@v1",
            "scalar-pentagon-main-slice-normal-return-batch@v1",
            "scalar-pentagon-full-ideal-atlas-normal-return-batch@v1",
            "scalar-pentagon-global-empty-locus@v1"}:
        if parent_execution is not None:
            raise LocalVerificationBatchRejected("scalar F proposal has the wrong verifier dispatch binding")
        return OBJECT.execute_closed_presentation(
            reference, raw, "fusion_category", environment=environment)
    if route in {
            "scalar-hexagon-normal-return-batch@v1",
            "scalar-hexagon-enumeration-normal-return-batch@v1"}:
        if parent_execution is None:
            raise LocalVerificationBatchRejected(
                "scalar R proposal has the wrong verifier dispatch binding")
        return execute_braided_child_presentation(
            parent_execution, reference, raw, environment=environment,
            request_inputs=body["input_artifacts"])
    raise LocalVerificationBatchRejected(
        "proposal batch has no registered one-object verifier dispatch")


def _matrix_auxiliary_evidence(items, raw, schema, prefix, *, scalar_only=False):
    if raw is None:
        return None
    if scalar_only or not isinstance(raw, bytes):
        raise LocalVerificationBatchRejected("auxiliary inputs require matrix subjects and frozen bytes")
    try:
        for _, subject_raw in items:
            document = CI.loads_exact_json(subject_raw.decode("utf-8"))
            if not isinstance(document, dict) or document.get("indexing") != "multiplicity@v2":
                raise ValueError("not a matrix input")
    except (UnicodeError, ValueError) as exc:
        raise LocalVerificationBatchRejected("auxiliary inputs require exact matrix subjects") from exc
    return REFERENCE.build(prefix + "-sha256-" + _sha256(raw), schema, raw), raw


def execute_native_presentation(reference, raw, categorical_profile, *, environment=None,
                                scalar_only=False, coefficient_home_raw=None, splitting_basis_raw=None):
    """One fresh worker, one complete input, the ordinary single-object proof.

    This executes a fresh singleton request; it cannot convert an existing
    shared batch or session into fresh evidence. Operational failure after the
    runtime observation retains a non-proof, as the single-object API requires.
    """
    if (categorical_profile not in OBJECT.PROPOSITION_PROFILES or type(scalar_only) is not bool or
            scalar_only and categorical_profile != "braided_fusion_category"):
        raise LocalVerificationBatchRejected("unsupported single-object domain")
    items = _normalize_items(((reference, raw),))
    coefficients = _matrix_auxiliary_evidence(items, coefficient_home_raw,
        OBJECT.COEFFICIENT_COORDINATES_SCHEMA, "coefficient-home", scalar_only=scalar_only)
    splittings = _matrix_auxiliary_evidence(items, splitting_basis_raw,
        OBJECT.SPLITTING_BASIS_SCHEMA, "splitting-basis", scalar_only=scalar_only)
    with LocalVerificationCampaignSession(environment=environment, scalar_only=scalar_only) as session:
        try:
            state = session._state("primary", items, categorical_profile,
                coefficient_evidence=coefficients, splitting_evidence=splittings)
            kernel = state["batch"]["results"][0]["kernel"]
            OBJECT.validate_closed_object_kernel(kernel, categorical_profile, scalar_only=scalar_only)
        except LocalVerificationCampaignUnavailable:
            kernel = OBJECT.implementation_failure(categorical_profile, "the exact closed-object process did not close")
        sources = session._sources
        rows = [{"logical_name": name, "artifact": OBJECT.component_reference(name, data)}
                for name, data in sources.items()]
        implementation = (*OBJECT.implementation_document(rows, OBJECT._IMPLEMENTATION_PROFILES[scalar_only]), sources)
        return OBJECT.ClosedObjectExecution.from_validated_kernel(items[0], kernel,
            runtime=(session._runtime_references["primary"], session._runtime_raws["primary"]),
            implementation=implementation, scalar_only=scalar_only,
            coefficient_evidence=coefficients, splitting_evidence=splittings)


def execute_primary_batch(
        items, categorical_profile="fusion_category", *, environment=None):
    """Full ordinary Python receipts, or one request in a disposable worker.

    Operational failure raises without returning a successful prefix. A native
    result records its actual worker protocol, not a historical one-shot batch.
    """
    if categorical_profile not in OBJECT.PROPOSITION_PROFILES:
        raise LocalVerificationBatchRejected(
            "unsupported primary local-verification batch profile")
    normalized = _normalize_items(items)
    if categorical_profile == "fusion_category" and all(
            SCALAR.selected_presentation(raw, braided=False) is not None
            for _reference, raw in normalized):
        return _python_batch(normalized, "F", lambda item:
            OBJECT.execute_closed_presentation(*item, categorical_profile,
                                              environment=environment))
    with LocalVerificationCampaignSession(environment=environment) as session:
        state = session._state("primary", normalized, categorical_profile)
    return _primary_executions_from_state(
        normalized, categorical_profile, state)


def execute_braided_child_batch(
        parent_execution, items, *, environment=None):
    """Full parent-bound Python receipts, or one complete native R batch."""
    parent_state = OBJECT.validate_fusion_parent(parent_execution)
    parent_receipt_raw = parent_state[2]
    parent_raw = parent_state[4]
    normalized = _normalize_items(items, require_canonical_json=True)
    if SCALAR.selected_presentation(parent_raw, braided=False) is not None and all(
            SCALAR.selected_presentation(raw) is not None for _reference, raw in normalized):
        return _python_batch(normalized, "R", lambda item:
            execute_braided_child_presentation(parent_execution, *item,
                                              environment=environment))
    with LocalVerificationCampaignSession(environment=environment) as session:
        state = session._state(
            "braided_child", normalized, "fusion_category",
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw)
    return _braided_executions_from_state(
        parent_execution, parent_state, normalized, state)


def _python_batch(items, mode, verify):
    """Return the whole ordinary result tuple or fail; no partial publication."""
    started = last = time.monotonic_ns()
    interval = 60_000_000_000
    results = []

    def report(state):
        try:
            print("PYTHON_LOCAL_VERIFICATION", mode, state,
                  "completed=%d/%d" % (len(results), len(items)),
                  "elapsed_ns=%d" % (time.monotonic_ns() - started),
                  file=sys.stderr, flush=True)
        except Exception:
            pass  # Observation cannot change a predicate or an outcome.

    report("STARTED")
    try:
        for item in items:
            execution = verify(item)
            if execution.receipt["body"]["outcome"] == "IMPLEMENTATION_FAILURE":
                raise LocalVerificationBatchUnavailable("Python local verification did not close the whole batch")
            results.append(execution)
            now = time.monotonic_ns()
            if now - last >= interval:
                report("PROGRESS")
                last, interval = now, min(interval * 2, 1_800_000_000_000)
    except BaseException:
        report("FAILED")
        raise
    report("RETURNED")
    return tuple(results)


class LocalVerificationCampaignRejected(ValueError):
    """A request, worker response, or exact binding is malformed."""


class LocalVerificationCampaignUnavailable(LocalVerificationBatchUnavailable):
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

    def __init__(self, *, environment=None, scalar_only=False):
        if type(scalar_only) is not bool:
            raise LocalVerificationCampaignRejected("scalar-only worker selection must be Boolean")
        self._scalar_only = scalar_only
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
            ) = snapshot_implementation()
            self._telemetry["implementation_snapshot_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            self._telemetry["implementation_snapshot_count"] = 1
            self._environment = VERIFY_ENVIRONMENT.scrub_source_blind(
                environment, registry_raw=self._sources["prototype/theory_boundary_registry.json"])
            self._runtime_references = {}
            self._runtime_raws = {}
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
            driver = os.path.join(
                snapshot_root,
                _DRIVER_RELATIVE.removeprefix("prototype/jl/"))
            resolved = PROCESS.resolve_configured_julia_process(
                self._environment, repo=_REPO)
            self._telemetry["worker_process_launch_attempt_count"] = 1
            started = time.perf_counter_ns()
            self._process = _launch_worker(
                resolved.command(driver, "scalar-campaign" if scalar_only else "campaign", self._root),
                environment=self._environment)
            self._telemetry["worker_process_started_count"] = 1
            self._read_marker("AUTOTQFT_CAMPAIGN_READY canonical")
            self._telemetry["worker_startup_elapsed_ns"] = (
                time.perf_counter_ns() - started)
            started = time.perf_counter_ns()
            observed = RUNTIME.observe(self._environment, observation_context=PRIMARY_CONTEXT,
                repo=_REPO, native_observation=CI.loads_exact_json(
                    (Path(self._root) / "runtime-observation.json").read_text(encoding="utf-8")))
            self._telemetry["runtime_observation_count"] = 1
            for runtime_mode, context in (("primary", PRIMARY_CONTEXT), ("braided_child", CHILD_CONTEXT)):
                runtime = RUNTIME.bind_observation(observed["body"], context)
                reference, raw = _runtime_reference(runtime)
                self._runtime_references[runtime_mode] = reference
                self._runtime_raws[runtime_mode] = raw
            self._telemetry["runtime_observation_elapsed_ns"] = time.perf_counter_ns() - started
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
        return CI.copy_exact(self._telemetry)

    def _read_marker(self, expected):
        if self._process is None or self._process.stdout is None:
            raise LocalVerificationCampaignUnavailable(
                "persistent exact worker has no response channel")
        # The native driver reserves stdout for one control line per command;
        # scientific progress belongs to stderr. A later matching line cannot
        # repair an out-of-order, truncated or oversized response.
        if self._process.stdout.readline(1024) != expected + "\n":
            raise LocalVerificationCampaignUnavailable(
                "persistent exact worker control response is absent, truncated, or unexpected")

    def _abort(self):
        process = self._process
        self._process = None
        if process is not None:
            try:
                with process:
                    if process.poll() is None:
                        process.kill()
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
            parent_raw=None, parent_receipt_raw=None, coefficient_evidence=None, splitting_evidence=None):
        self._require_live()
        self._request_ordinal += 1
        request_id = "request-%06d" % self._request_ordinal
        request_directory = os.path.join(self._root, request_id)
        transport_started = time.perf_counter_ns()
        os.mkdir(request_directory)
        request_path = _write_request_files(
            request_directory, mode, items, categorical_profile,
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw,
            telemetry=self._telemetry, coefficient_evidence=coefficient_evidence, splitting_evidence=splitting_evidence)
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
            parent_raw=None, parent_receipt_raw=None, coefficient_evidence=None, splitting_evidence=None):
        emitted = self._write_request(
            mode, items, categorical_profile,
            parent_raw=parent_raw, parent_receipt_raw=parent_receipt_raw,
            coefficient_evidence=coefficient_evidence, splitting_evidence=splitting_evidence)
        try:
            batch = validate_kernel_batch(
                emitted, mode, items, categorical_profile,
                parent_raw=parent_raw,
                parent_receipt_raw=parent_receipt_raw, persistent_worker=True,
                coefficient_evidence=coefficient_evidence, splitting_evidence=splitting_evidence)
        except (KeyError, TypeError, ValueError) as exc:
            self._poison(
                "persistent exact worker emitted an invalid batch", exc)
        batch_raw = CI.canonical_bytes(batch)
        batch_reference = REFERENCE.build(
            "local-verification-campaign-batch-sha256-" +
            _sha256(batch_raw), CAMPAIGN_BATCH_SCHEMA, batch_raw)
        diagnostics = batch.get("diagnostics", {})
        for field in SCIENTIFIC_COUNTER_FIELDS:
            key = "scientific_" + field
            count = diagnostics.get(field) if isinstance(diagnostics, dict) else None
            previous = self._telemetry[key]
            # Missing observations are unknown, not zero and not a reason to
            # discard a separately checked complete mathematical result.
            self._telemetry[key] = (previous + count if type(previous) is int and
                                   type(count) is int and count >= 0 else None)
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
        parent_state = OBJECT.validate_fusion_parent(parent_execution)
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
