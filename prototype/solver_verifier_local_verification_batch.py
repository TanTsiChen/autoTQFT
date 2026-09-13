"""Single-process local C4/C5 verification for one immutable proposal batch.

This is a process-local execution adapter, not a new mathematical verifier.
After the separately counted runtime-attestation probe, it launches one
snapshotted Julia *kernel* process for a nonempty homogeneous batch, reuses
only C1 under the complete exact N-domain key, and emits one ordinary
subject-bound receipt per presentation.  Independent C6/C7 and release replay
do not import this adapter or its process-local cache.
"""

import hashlib
import os
import subprocess
import tempfile

import canonical_identity as CI
from autotqft.backends import exact_runtime as RUNTIME
import solver_verifier_braided_child_executor as CHILD
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as OBJECT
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
IMPLEMENTATION_SCHEMA = (
    "scientific-local-verification-batch-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_shared_process_local_batch_c1_exact_n_reuse_only_no_"
    "independence_no_set_no_writer")

PRIMARY_CONTEXT = "archived_proposal_batch_primary_process"
CHILD_CONTEXT = "archived_proposal_batch_braided_child_process"
CHILD_ROUTE = (
    "shared-process-local-batch-parent-dependent-scalar-or-matrix-hexagon@v1")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER_RELATIVE = (
    "prototype/jl/scientific_local_verification_batch_driver.jl")

_COMPONENT_FILES = (
    "prototype/solver_verifier_local_verification_batch.py",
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
    "prototype/canonical_identity.py",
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
class LocalVerificationBatchRejected(ValueError):
    """The immutable batch, output accounting, or receipt binding failed."""


class LocalVerificationBatchUnavailable(RuntimeError):
    """The pinned exact runtime could not be observed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _implementation_snapshot(mode):
    if mode not in {"primary", "braided_child"}:
        raise LocalVerificationBatchRejected(
            "local-verification batch implementation mode is invalid")
    sources = {}
    rows = []
    for relative in _COMPONENT_FILES:
        with open(os.path.join(_REPO, relative), "rb") as handle:
            raw = handle.read()
        sources[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": OBJECT.component_reference(relative, raw, batch=True),
        })
    return (*OBJECT.batch_implementation(rows, mode), sources)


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
        item_rows = []
        for ordinal, (reference, raw) in enumerate(items):
            path = os.path.join(temporary, "subject-%06d.spec.json" % ordinal)
            with open(path, "xb") as handle:
                handle.write(raw)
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
            parent_path = os.path.join(temporary, "fusion-parent.spec.json")
            parent_receipt_path = os.path.join(
                temporary, "fusion-parent-receipt.json")
            with open(parent_path, "xb") as handle:
                handle.write(parent_raw)
            with open(parent_receipt_path, "xb") as handle:
                handle.write(parent_receipt_raw)
        request = {
            "schema": REQUEST_SCHEMA,
            "mode": mode,
            "items": item_rows,
            "parent_path": parent_path,
            "parent_receipt_path": parent_receipt_path,
        }
        request_path = os.path.join(temporary, "batch-request.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "batch-kernel.json")
        with open(request_path, "xb") as handle:
            handle.write(CI.canonical_bytes(request))
        with open(runtime_path, "xb") as handle:
            handle.write(CI.canonical_bytes(runtime))
        snapshot_root = os.path.join(temporary, "jl")
        _write_snapshot(snapshot_root, sources)
        driver = os.path.join(
            snapshot_root, "scientific_local_verification_batch_driver.jl")
        try:
            completed = _launch_kernel_process(
                [
                    julia, "--startup-file=no", "--history-file=no",
                    "--project=" + project, driver,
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
    return tuple(CHILD.BraidedChildExecution.from_validated_kernel(
        parent_execution, parent_state, subject, row["kernel"],
        runtime=(state["runtime_reference"], state["runtime_raw"]),
        implementation=(state["implementation"], state["implementation_raw"],
                        state["implementation_reference"],
                        state["component_closure"], state["sources"]),
        verification_route_profile=CHILD_ROUTE, fresh_process=False,
        batch_evidence=(state["batch_reference"], state["batch_raw"]))
        for subject, row in zip(normalized, state["batch"]["results"]))
