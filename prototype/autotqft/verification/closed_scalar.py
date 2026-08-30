"""Primary exact verifier for one frozen complete scalar braided spec."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification import receipt as RECEIPT


KERNEL_SCHEMA = "scientific-closed-object-kernel@v1-candidate"
KERNEL_SCOPE = "one_frozen_closed_presentation_only_no_solver_no_set_claim"
IMPLEMENTATION_SCHEMA = "scientific-closed-object-implementation@v1-candidate"
IMPLEMENTATION_AUTHORITY = (
    "candidate_primary_closed_object_no_solver_no_set_no_writer")

_PROTOTYPE = Path(__file__).resolve().parents[2]
_REPO = _PROTOTYPE.parent
_JULIA_FILES = (
    "prototype/jl/scalar_closed_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/ScalarSpec.jl",
    "prototype/jl/src/ClosedScalar.jl",
)
_COMPONENT_FILES = (
    "prototype/autotqft/verification/closed_scalar.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/autotqft/verification/receipt.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/theory_boundary_registry.json",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    *_JULIA_FILES,
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
)
_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
}


class ClosedScalarRejected(ValueError):
    """The frozen subject, kernel, or typed receipt contract failed."""


class ClosedScalarUnavailable(RuntimeError):
    """The pinned exact environment could not be observed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _component_reference(relative, raw):
    digest = _sha256(CI.canonical_bytes([
        "autotqft-closed-object-component@v1", relative, _sha256(raw)]))
    suffix = relative.rsplit(".", 1)[-1]
    artifact_schema = (
        "julia-source@v1" if suffix == "jl" else
        "json-schema-source@v1" if (
            suffix == "json" and (
                "/schemas/" in relative or relative.endswith(".schema.json")))
        else "json-document-source@v1" if suffix == "json"
        else "python-source@v1" if suffix == "py"
        else "implementation-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    return REFERENCE.build(
        "closed-object-component-sha256-" + digest,
        artifact_schema, raw, media_type=media_type)


def _implementation_snapshot():
    raw_by_file = {}
    components = []
    for relative in _COMPONENT_FILES:
        raw = (_REPO / relative).read_bytes()
        raw_by_file[relative] = raw
        components.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    components.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "exact-spec-v3-scalar-braided-closed-object@v1"),
        "components": components,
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
        "closed-object-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-closed-object-implementation@v1", body])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        (row["artifact"] for row in components),
        key=lambda item: item["artifact_id"])
    return document, raw, reference, closure, raw_by_file


def _failure(detail):
    return {
        "schema": KERNEL_SCHEMA,
        "scope": KERNEL_SCOPE,
        "categorical_profile": "braided_fusion_category",
        "indexing": "UNKNOWN",
        "contract": {"outcome": "IMPLEMENTATION_FAILURE", "detail": detail},
        "fusion": None,
        "braided": None,
        "outcome": "IMPLEMENTATION_FAILURE",
        "detail": detail,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "heuristic_pruning_used": False,
        "solution_family_exhaustion_computed": False,
        "equivalence_computed": False,
        "global_quotient_computed": False,
        "category_identity_computed": False,
        "writer_invoked": False,
    }


def _run_kernel(subject_raw, runtime, snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _failure("the pinned exact closed-object runtime is unavailable")
    with tempfile.TemporaryDirectory(prefix="autotqft-closed-scalar-") as temp:
        root = Path(temp)
        subject_path = root / "subject.spec.json"
        runtime_path = root / "runtime-attestation.json"
        output_path = root / "closed-object-kernel.json"
        subject_path.write_bytes(subject_raw)
        runtime_path.write_bytes(CI.canonical_bytes(runtime))
        snapshot_root = root / "jl"
        for relative in _JULIA_FILES:
            target = snapshot_root / relative.removeprefix("prototype/jl/")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(snapshot[relative])
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    os.fspath(snapshot_root /
                               "scalar_closed_driver.jl"),
                    os.fspath(subject_path),
                    "braided_fusion_category",
                    os.fspath(runtime_path),
                    os.fspath(output_path),
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=None)
        except OSError:
            return _failure("the exact closed-object process could not start")
        if completed.returncode != 0 or not output_path.is_file():
            return _failure("the exact closed-object process did not emit a result")
        try:
            return CI.loads_exact_json(output_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError):
            return _failure("the exact closed-object result was not exact JSON")


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise ClosedScalarRejected(label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise ClosedScalarRejected(label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise ClosedScalarRejected(label + " kernel detail is absent")


def validate_kernel(kernel):
    """Validate the exact kernel contract for the current scalar braided lane."""
    required = {
        "schema", "scope", "categorical_profile", "indexing", "contract",
        "fusion", "braided", "outcome", "detail",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "solution_family_exhaustion_computed",
        "equivalence_computed", "global_quotient_computed",
        "category_identity_computed", "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ClosedScalarRejected("closed-scalar kernel fields changed")
    if (
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["scope"] != KERNEL_SCOPE or
            kernel["categorical_profile"] != "braided_fusion_category" or
            kernel["outcome"] not in _OUTCOMES or
            not isinstance(kernel["detail"], str) or not kernel["detail"]):
        raise ClosedScalarRejected("closed-scalar kernel scope changed")
    for field in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "solution_family_exhaustion_computed",
            "equivalence_computed", "global_quotient_computed",
            "category_identity_computed", "writer_invoked"):
        if kernel[field] is not False:
            raise ClosedScalarRejected(
                "closed-scalar kernel crossed its authority at " + field)
    _validate_stage(kernel["contract"], "contract")
    contract_outcome = kernel["contract"]["outcome"]
    if contract_outcome != "PROVED":
        if (
                kernel["indexing"] != "UNKNOWN" or
                kernel["fusion"] is not None or kernel["braided"] is not None or
                kernel["outcome"] != contract_outcome):
            raise ClosedScalarRejected(
                "closed-scalar kernel continued after contract failure")
        return kernel
    if kernel["indexing"] != "scalar@v1" or kernel["fusion"] is None:
        raise ClosedScalarRejected("closed-scalar kernel changed its indexing")
    _validate_stage(kernel["fusion"], "fusion")
    fusion_outcome = kernel["fusion"]["outcome"]
    if fusion_outcome != "PROVED":
        if kernel["braided"] is not None or kernel["outcome"] != fusion_outcome:
            raise ClosedScalarRejected(
                "closed-scalar kernel continued after fusion failure")
        return kernel
    if kernel["braided"] is None:
        raise ClosedScalarRejected("closed-scalar kernel omitted braiding")
    _validate_stage(kernel["braided"], "braided")
    if kernel["outcome"] != kernel["braided"]["outcome"]:
        raise ClosedScalarRejected(
            "closed-scalar outcome differs from its braided predicate")
    return kernel


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "closed-object-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return REFERENCE.build(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _plan_and_trace(kernel, kernel_reference):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-spec-v3-contract-and-indexing@v1",
    }]
    trace = [{
        "predicate_id": "contract",
        "outcome": kernel["contract"]["outcome"],
        "evidence_artifacts": [kernel_reference],
    }]
    if kernel["contract"]["outcome"] != "PROVED":
        return plan, trace
    plan.extend([{
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "exact-fusion-category-validity@v1",
    }, {
        "predicate_id": "braided_coherence",
        "cost_class": "C5_child_profile",
        "depends_on": ["fusion_coherence"],
        "proposition": "exact-braided-fusion-category-validity@v1",
    }])
    trace.append({
        "predicate_id": "fusion_coherence",
        "outcome": kernel["fusion"]["outcome"],
        "evidence_artifacts": [kernel_reference],
    })
    if kernel["fusion"]["outcome"] == "PROVED":
        trace.append({
            "predicate_id": "braided_coherence",
            "outcome": kernel["braided"]["outcome"],
            "evidence_artifacts": [kernel_reference],
        })
    return plan, trace


def _add_artifact(store, reference, raw):
    artifact_id = reference["artifact_id"]
    if artifact_id in store and store[artifact_id] != raw:
        raise ClosedScalarRejected(
            "closed-scalar artifact identity collision has unequal bytes")
    store[artifact_id] = raw


class Execution:
    """Process-local receipt and its exact artifact bytes."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("closed-scalar executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("closed-scalar executions are process-local")

    @property
    def receipt(self):
        return RECEIPT.loads_exact_document(self._receipt_raw)

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ClosedScalarRejected(
                "artifact is outside this closed-scalar execution") from exc


def execute(subject_reference, subject_raw, *, environment=None):
    """Verify one complete scalar braided presentation without solving."""
    if not isinstance(subject_raw, bytes):
        raise ClosedScalarRejected("closed-scalar subject bytes are not frozen")
    try:
        REFERENCE.validate(subject_reference)
        expected = REFERENCE.build(
            subject_reference["artifact_id"],
            subject_reference["artifact_schema"], subject_raw,
            media_type=subject_reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ClosedScalarRejected(
            "closed-scalar subject reference is invalid") from exc
    if expected != subject_reference:
        raise ClosedScalarRejected(
            "closed-scalar subject bytes differ from their reference")
    (implementation, implementation_raw, implementation_reference,
     component_closure, snapshot) = _implementation_snapshot()
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
        environment,
        registry_raw=snapshot["prototype/theory_boundary_registry.json"])
    try:
        runtime = RUNTIME.observe(
            scientific_environment, repo=os.fspath(_REPO))
    except (OSError, ValueError) as exc:
        raise ClosedScalarUnavailable(
            "the pinned exact closed-scalar runtime could not be attested") \
            from exc
    kernel = _run_kernel(
        subject_raw, runtime, snapshot, scientific_environment)
    validate_kernel(kernel)
    kernel_reference, kernel_raw = _kernel_reference(kernel)
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    plan, trace = _plan_and_trace(kernel, kernel_reference)
    receipt = RECEIPT.build_primary(
        subject=subject_reference,
        proposition_profile="braided-fusion-category-validity@v1",
        verification_route_profile="exact-scalar-closed-object@v1",
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        predicate_plan=plan,
        execution_trace=trace,
        outcome=kernel["outcome"])
    artifacts = {}
    _add_artifact(artifacts, subject_reference, subject_raw)
    _add_artifact(artifacts, runtime_reference, runtime_raw)
    _add_artifact(artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _add_artifact(
            artifacts, row["artifact"], snapshot[row["logical_name"]])
    _add_artifact(artifacts, kernel_reference, kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    _add_artifact(
        artifacts, RECEIPT.document_reference(receipt), receipt_raw)
    return Execution(receipt_raw, artifacts)
