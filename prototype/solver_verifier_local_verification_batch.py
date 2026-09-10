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


REQUEST_SCHEMA = (
    "scientific-local-verification-batch-request@v1-candidate")
BATCH_SCHEMA = (
    "scientific-local-verification-batch-kernel@v1-candidate")
BATCH_SCOPE = (
    "one_immutable_batch_one_process_item_scoped_exact_local_verification")
CAMPAIGN_BATCH_SCHEMA = (
    "scientific-local-verification-campaign-batch@v1-candidate")
CAMPAIGN_BATCH_SCOPE = (
    "one_immutable_batch_in_one_bound_persistent_exact_worker")
IMPLEMENTATION_SCHEMA = (
    "scientific-local-verification-batch-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_shared_process_local_batch_c1_exact_n_reuse_only_no_"
    "independence_no_set_no_writer")

PRIMARY_CONTEXT = "archived_proposal_batch_primary_process"
CHILD_CONTEXT = "archived_proposal_batch_braided_child_process"
PRIMARY_ROUTE = {
    "scalar@v1": (
        "shared-process-local-batch-exact-scalar-closed-object@v1"),
    "multiplicity@v2": (
        "shared-process-local-batch-exact-matrix-closed-object@v1"),
    "UNKNOWN": (
        "shared-process-local-batch-exact-closed-object-input-contract@v1"),
}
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
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
_FALSE_BATCH_FIELDS = (
    "unknown_coordinates_selected", "solver_invoked",
    "heuristic_pruning_used", "solution_family_exhaustion_computed",
    "equivalence_computed", "category_identity_computed", "writer_invoked",
)
_DIAGNOSTIC_FIELDS = {
    "kernel_process_launch_attempt_count", "kernel_process_started_count",
    "runtime_attestation_observation_count",
    "kernel_runtime_binding_validation_count",
    "exact_n_domain_count", "based_ring_evaluation_count",
    "fusion_presentation_evaluation_count",
    "braided_presentation_evaluation_count", "parent_load_count",
    "shared_process_local_batch", "fresh_process_per_item",
    "independent_replay_shared", "validated_kernel_result_completed",
}
SCIENTIFIC_COUNTER_FIELDS = (
    "exact_n_domain_count", "based_ring_evaluation_count",
    "fusion_presentation_evaluation_count",
    "braided_presentation_evaluation_count", "parent_load_count",
)
_CAMPAIGN_BOOLEAN_DIAGNOSTICS = {
    "worker_runtime_binding_consumed": True,
    "shared_process_campaign_worker": True,
    "fresh_process_per_batch": False,
    "independent_replay_shared": False,
    "validated_campaign_result_completed": True,
}
_EVALUATION_FIELDS = {
    "based_ring_c1_evaluated", "fusion_c4_evaluated",
    "braided_c5_evaluated",
}


class LocalVerificationBatchRejected(ValueError):
    """The immutable batch, output accounting, or receipt binding failed."""


class LocalVerificationBatchUnavailable(RuntimeError):
    """The pinned exact runtime could not be observed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-local-verification-batch-component@v1",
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
        "local-verification-batch-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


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
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "exact-local-primary-batch@v1" if mode == "primary" else
            "exact-local-parent-dependent-braided-batch@v1"),
        "execution_mode": mode,
        "components": rows,
        "one_implementation_snapshot_per_batch": True,
        "one_runtime_observation_per_batch": True,
        "one_julia_kernel_process_per_batch": True,
        "shared_process_local_batch": True,
        "fresh_process_per_item": False,
        "exact_n_domain_based_ring_reuse_only": mode == "primary",
        "complete_f_coordinates_checked_per_c1_positive_presentation": (
            mode == "primary"),
        "rigidity_checked_per_coordinate_complete_presentation": (
            mode == "primary"),
        "all_associator_determinants_checked_per_rigid_presentation": (
            mode == "primary"),
        "all_pentagons_checked_after_positive_earlier_predicates": (
            mode == "primary"),
        "parent_nf_binding_checked_per_contract_eligible_child": (
            mode == "braided_child"),
        "complete_r_and_nondegeneracy_checked_per_parent_bound_child": (
            mode == "braided_child"),
        "all_hexagons_checked_after_positive_earlier_predicates": (
            mode == "braided_child"),
        "independent_replay_shared": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "local-verification-batch-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-local-verification-batch-implementation@v1", body])))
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


def _validate_subject(reference, raw, label):
    if not isinstance(raw, bytes):
        raise LocalVerificationBatchRejected(label + " bytes are not frozen")
    try:
        CONTRACT._validate_artifact_reference(reference)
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
    """Check the actual one-shot or persistent output without converting it.

    The caller selects the transport contract; the returned document retains
    that contract and its original process diagnostics. A poisoned one-shot
    batch yields only implementation failures. A persistent protocol violation
    raises so its session can poison the worker before any sibling is retained.
    """
    if (type(persistent_worker) is not bool or
            mode not in {"primary", "braided_child"}):
        raise LocalVerificationBatchRejected(
            "local-verification batch transport or mode is invalid")
    required = {
        "schema", "scope", "mode", "item_ids", "item_count",
        "result_count", "results", "parent_sha256",
        "parent_receipt_sha256", "diagnostics", *_FALSE_BATCH_FIELDS,
    }
    if not isinstance(document, dict) or set(document) != required:
        raise LocalVerificationBatchRejected(
            "local-verification batch kernel fields changed")
    expected_ids = [reference["artifact_id"] for reference, _raw in items]
    if (
            document["schema"] != (
                CAMPAIGN_BATCH_SCHEMA if persistent_worker else BATCH_SCHEMA) or
            document["scope"] != (
                CAMPAIGN_BATCH_SCOPE if persistent_worker else BATCH_SCOPE) or
            document["mode"] != mode or
            document["item_ids"] != expected_ids or
            type(document["item_count"]) is not int or
            type(document["result_count"]) is not int or
            document["item_count"] != len(items) or
            document["result_count"] != len(items) or
            not isinstance(document["results"], list) or
            len(document["results"]) != len(items) or
            any(document[field] is not False
                for field in _FALSE_BATCH_FIELDS)):
        raise LocalVerificationBatchRejected(
            "local-verification batch accounting or authority changed")
    diagnostics = document["diagnostics"]
    if persistent_worker:
        if (
                not isinstance(diagnostics, dict) or
                set(diagnostics) != set(SCIENTIFIC_COUNTER_FIELDS) | set(
                    _CAMPAIGN_BOOLEAN_DIAGNOSTICS) or
                any(diagnostics[field] is not expected
                    for field, expected in _CAMPAIGN_BOOLEAN_DIAGNOSTICS.items())):
            raise LocalVerificationBatchRejected(
                "persistent worker batch scope or topology changed")
        integer_fields = SCIENTIFIC_COUNTER_FIELDS
        completed = True
    else:
        integer_fields = _DIAGNOSTIC_FIELDS - {
            "shared_process_local_batch", "fresh_process_per_item",
            "independent_replay_shared", "validated_kernel_result_completed",
        }
        if (
                not isinstance(diagnostics, dict) or
                set(diagnostics) != _DIAGNOSTIC_FIELDS or
                diagnostics["kernel_process_launch_attempt_count"] not in {0, 1} or
                diagnostics["kernel_process_started_count"] not in {0, 1} or
                diagnostics["kernel_process_started_count"] >
                    diagnostics["kernel_process_launch_attempt_count"] or
                diagnostics["runtime_attestation_observation_count"] != 1 or
                diagnostics["shared_process_local_batch"] is not True or
                diagnostics["fresh_process_per_item"] is not False or
                diagnostics["independent_replay_shared"] is not False or
                not isinstance(
                    diagnostics["validated_kernel_result_completed"], bool)):
            raise LocalVerificationBatchRejected(
                "local-verification batch execution diagnostics changed")
        completed = diagnostics["validated_kernel_result_completed"]
        if completed:
            if (
                    diagnostics["kernel_process_launch_attempt_count"] != 1 or
                    diagnostics["kernel_process_started_count"] != 1 or
                    diagnostics["kernel_runtime_binding_validation_count"] != 1):
                raise LocalVerificationBatchRejected(
                    "completed local batch did not validate runtime exactly once")
        elif diagnostics["kernel_runtime_binding_validation_count"] != 0:
            raise LocalVerificationBatchRejected(
                "failed local batch claimed an authenticated kernel runtime binding")
    if any(
            type(diagnostics[field]) is not int or diagnostics[field] < 0
            for field in integer_fields):
        raise LocalVerificationBatchRejected(
            "local-verification batch diagnostic count is invalid")
    if mode == "primary":
        if (
                document["parent_sha256"] is not None or
                document["parent_receipt_sha256"] is not None or
                diagnostics["parent_load_count"] != 0 or
                diagnostics["exact_n_domain_count"] !=
                    diagnostics["based_ring_evaluation_count"] or
                diagnostics["based_ring_evaluation_count"] > len(items) or
                diagnostics["fusion_presentation_evaluation_count"] >
                    len(items) or
                diagnostics["braided_presentation_evaluation_count"] >
                    len(items)):
            raise LocalVerificationBatchRejected(
                "primary local batch C1/C4/C5 accounting changed")
    elif (
            document["parent_sha256"] != _sha256(parent_raw) or
            document["parent_receipt_sha256"] !=
                _sha256(parent_receipt_raw) or
            diagnostics["parent_load_count"] != (1 if completed else 0) or
            diagnostics["exact_n_domain_count"] != 0 or
            diagnostics["based_ring_evaluation_count"] != 0 or
            diagnostics["fusion_presentation_evaluation_count"] != 0 or
            diagnostics["braided_presentation_evaluation_count"] >
                len(items)):
        raise LocalVerificationBatchRejected(
            "braided-child local batch parent/C5 accounting changed")

    def poisoned_protocol(detail):
        if persistent_worker:
            raise LocalVerificationBatchRejected(detail)
        return _failure_batch(
            mode, items, categorical_profile, detail,
            parent_raw=parent_raw,
            parent_receipt_raw=parent_receipt_raw,
            kernel_launch_attempt_count=diagnostics[
                "kernel_process_launch_attempt_count"],
            kernel_process_started_count=diagnostics[
                "kernel_process_started_count"])

    normalized_results = []
    evaluation_counts = {field: 0 for field in _EVALUATION_FIELDS}
    for (reference, raw), row in zip(items, document["results"]):
        if (
                not isinstance(row, dict) or
                set(row) != {
                    "item_id", "subject_sha256", "evaluation", "kernel"} or
                row["item_id"] != reference["artifact_id"] or
                row["subject_sha256"] != _sha256(raw)):
            raise LocalVerificationBatchRejected(
                "local-verification batch changed an item binding")
        evaluation = row["evaluation"]
        if (
                not isinstance(evaluation, dict) or
                set(evaluation) != _EVALUATION_FIELDS or
                any(not isinstance(value, bool)
                    for value in evaluation.values())):
            return poisoned_protocol(
                "the shared kernel emitted invalid per-item evaluation "
                "accounting")
        kernel = row["kernel"]
        try:
            if mode == "primary":
                OBJECT.validate_closed_object_kernel(
                    kernel, categorical_profile)
            else:
                CHILD.validate_braided_child_kernel(kernel)
        except (KeyError, TypeError, ValueError):
            # One malformed row violates a protocol invariant of the shared
            # kernel process.  Its exception-safety and state locality are not
            # established, so no sibling PROVED result from that process is
            # retained.
            return poisoned_protocol(
                "the shared kernel emitted an invalid item result")
        if mode == "primary":
            c4 = evaluation["fusion_c4_evaluated"]
            c5 = evaluation["braided_c5_evaluated"]
            flags_match_kernel = (
                (not c4 or (
                    kernel["contract"]["outcome"] == "PROVED" and
                    kernel["fusion"] is not None)) and
                (kernel["fusion"] is None or
                 kernel["fusion"]["outcome"] != "PROVED" or c4) and
                (not c5 or (
                    categorical_profile == "braided_fusion_category" and
                    c4 and kernel["fusion"]["outcome"] == "PROVED" and
                    kernel["braided"] is not None)) and
                ((kernel["braided"] is not None) == c5))
        else:
            c5 = evaluation["braided_c5_evaluated"]
            flags_match_kernel = (
                evaluation["based_ring_c1_evaluated"] is False and
                evaluation["fusion_c4_evaluated"] is False and
                kernel["braided_child_predicate_evaluated"] == c5 and
                ((kernel["braided"] is not None) == c5) and
                (not c5 or (
                    kernel["contract"]["outcome"] == "PROVED" and
                    kernel["parent_binding"]["outcome"] == "PROVED")))
        if not flags_match_kernel:
            return poisoned_protocol(
                "the shared kernel item result and evaluation accounting "
                "disagree")
        for field, value in evaluation.items():
            evaluation_counts[field] += int(value)
        normalized_results.append({
            "item_id": row["item_id"],
            "subject_sha256": row["subject_sha256"],
            "evaluation": _copy_exact(evaluation),
            "kernel": kernel,
        })
    if (
            evaluation_counts["based_ring_c1_evaluated"] !=
                diagnostics["based_ring_evaluation_count"] or
            evaluation_counts["fusion_c4_evaluated"] !=
                diagnostics["fusion_presentation_evaluation_count"] or
            evaluation_counts["braided_c5_evaluated"] !=
                diagnostics["braided_presentation_evaluation_count"]):
        return poisoned_protocol(
            "the shared kernel aggregate and per-item evaluation counts "
            "disagree")
    normalized = _copy_exact(document)
    normalized["results"] = normalized_results
    return normalized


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


def _evidence_with_batch(references, batch_reference):
    values = [*references, batch_reference]
    unique = {value["artifact_id"]: value for value in values}
    if len(unique) != len(values):
        raise LocalVerificationBatchRejected(
            "local-verification batch evidence identity repeated")
    return sorted(values, key=lambda value: value["artifact_id"])


def _primary_executions_from_state(
        normalized, categorical_profile, state):
    """Mint ordinary item receipts from one already validated batch state."""
    executions = []
    for (reference, raw), row in zip(
            normalized, state["batch"]["results"]):
        kernel = row["kernel"]
        kernel_reference, kernel_raw = OBJECT.kernel_reference(kernel)
        plan, trace = OBJECT.plan_and_trace(kernel, kernel_reference)
        for trace_row in trace:
            trace_row["evidence_artifacts"] = _evidence_with_batch(
                trace_row["evidence_artifacts"],
                state["batch_reference"])
        receipt = CONTRACT.build_primary_object_receipt(
            subject=reference,
            proposition_profile=(
                OBJECT.PROPOSITION_PROFILES[categorical_profile]),
            verification_route_profile=PRIMARY_ROUTE[kernel["indexing"]],
            runtime_contract=state["runtime_reference"],
            implementation=state["implementation_reference"],
            component_closure=state["component_closure"],
            predicate_plan=plan,
            execution_trace=trace,
            outcome=kernel["outcome"])
        artifacts = {}
        _put_artifact(artifacts, reference, raw)
        _put_artifact(
            artifacts, state["runtime_reference"], state["runtime_raw"])
        _put_artifact(
            artifacts, state["implementation_reference"],
            state["implementation_raw"])
        for component in state["implementation"]["body"]["components"]:
            _put_artifact(
                artifacts, component["artifact"],
                state["sources"][component["logical_name"]])
        _put_artifact(artifacts, kernel_reference, kernel_raw)
        _put_artifact(
            artifacts, state["batch_reference"], state["batch_raw"])
        receipt_raw = CI.canonical_bytes(receipt)
        _put_artifact(
            artifacts, CONTRACT.document_reference(receipt), receipt_raw)
        executions.append(OBJECT.ClosedObjectExecution(
            receipt_raw, artifacts))
    return tuple(executions)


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


def _braided_child_executions_from_state(
        parent_execution, normalized, state, parent_state):
    """Mint dependent receipts from one already validated child-batch state."""
    (
        parent_receipt, parent_receipt_reference, parent_receipt_raw,
        parent_reference, parent_raw,
    ) = parent_state
    executions = []
    for (reference, raw), row in zip(
            normalized, state["batch"]["results"]):
        kernel = row["kernel"]
        kernel_reference, kernel_raw = CHILD._kernel_reference(kernel)
        predicate_plan = [
            {
                "predicate_id": "parent_receipt_contract",
                "cost_class": "C0_contract_bytes",
                "depends_on": [],
                "proposition": (
                    "exact-positive-fusion-parent-receipt-and-child-bytes@v1"),
            },
            {
                "predicate_id": "parent_nf_binding",
                "cost_class": "C0_contract_bytes",
                "depends_on": ["parent_receipt_contract"],
                "proposition": "exact-child-to-parent-nf-coordinate-binding@v1",
            },
            {
                "predicate_id": "braided_coherence",
                "cost_class": "C5_child_profile",
                "depends_on": ["parent_nf_binding"],
                "proposition": (
                    "exact-braided-fusion-category-child-validity@v1"),
            },
        ]
        contract_evidence = _evidence_with_batch(
            [
                reference, parent_reference, parent_receipt_reference,
                kernel_reference,
            ], state["batch_reference"])
        execution_trace = [{
            "predicate_id": "parent_receipt_contract",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": contract_evidence,
        }]
        if kernel["contract"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "parent_nf_binding",
                "outcome": kernel["parent_binding"]["outcome"],
                "evidence_artifacts": _evidence_with_batch(
                    [kernel_reference], state["batch_reference"]),
            })
        if (
                kernel["parent_binding"] is not None and
                kernel["parent_binding"]["outcome"] == "PROVED"):
            execution_trace.append({
                "predicate_id": "braided_coherence",
                "outcome": kernel["braided"]["outcome"],
                "evidence_artifacts": _evidence_with_batch(
                    [kernel_reference], state["batch_reference"]),
            })
        receipt = CONTRACT.build_dependent_object_receipt(
            subject=reference,
            proposition_profile=CHILD.PROPOSITION_PROFILE,
            verification_route_profile=CHILD_ROUTE,
            runtime_contract=state["runtime_reference"],
            implementation=state["implementation_reference"],
            component_closure=state["component_closure"],
            parent_receipt_ids=[parent_receipt["receipt_id"]],
            predicate_plan=predicate_plan,
            execution_trace=execution_trace,
            outcome=kernel["outcome"],
            fresh_process=False)
        artifacts = {}
        for artifact_id in parent_execution.artifact_ids:
            raw_parent_artifact = parent_execution.artifact_bytes(artifact_id)
            if artifact_id == parent_reference["artifact_id"]:
                parent_artifact_reference = parent_reference
            elif artifact_id == parent_receipt_reference["artifact_id"]:
                parent_artifact_reference = parent_receipt_reference
            else:
                # The exact reference is recoverable from the validated parent
                # receipt/component closure and is already checked by
                # _validate_parent_execution.  Preserve bytes under the same
                # collision-safe address without reminting a role.
                artifacts[artifact_id] = raw_parent_artifact
                continue
            _put_artifact(
                artifacts, parent_artifact_reference, raw_parent_artifact)
        _put_artifact(artifacts, reference, raw)
        _put_artifact(
            artifacts, state["runtime_reference"], state["runtime_raw"])
        _put_artifact(
            artifacts, state["implementation_reference"],
            state["implementation_raw"])
        for component in state["implementation"]["body"]["components"]:
            _put_artifact(
                artifacts, component["artifact"],
                state["sources"][component["logical_name"]])
        _put_artifact(artifacts, kernel_reference, kernel_raw)
        _put_artifact(
            artifacts, state["batch_reference"], state["batch_raw"])
        receipt_raw = CI.canonical_bytes(receipt)
        _put_artifact(
            artifacts, CONTRACT.document_reference(receipt), receipt_raw)
        executions.append(CHILD.BraidedChildExecution(
            receipt_raw, artifacts))
    return tuple(executions)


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
    return _braided_child_executions_from_state(
        parent_execution, normalized, state, parent_state)
