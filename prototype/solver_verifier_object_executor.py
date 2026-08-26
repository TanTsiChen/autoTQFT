"""Typed primary verifier for one frozen closed ``spec@v3`` presentation.

This candidate executor is the real producer for ADR 0039
``one_closed_presentation`` receipts.  It selects no unknown coordinates and
invokes no solver.  Scalar and genuine-multiplicity inputs share the same
contract while the exact Julia kernel selects the appropriate local algebra
from the explicit indexing field.
"""

import hashlib
import os
import subprocess
import tempfile

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT
import theory_candidate as CANDIDATE


KERNEL_SCHEMA = "scientific-closed-object-kernel@v1-candidate"
KERNEL_SCOPE = (
    "one_frozen_closed_presentation_only_no_solver_no_set_claim")
IMPLEMENTATION_SCHEMA = (
    "scientific-closed-object-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_primary_closed_object_no_solver_no_set_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER = os.path.join(
    _HERE, "jl", "scientific_closed_object_driver.jl")

_PROPOSITION_PROFILES = {
    "fusion_category": "fusion-category-validity@v1",
    "braided_fusion_category": "braided-fusion-category-validity@v1",
}
_COMPONENT_FILES = (
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_closed_object_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
)
_JULIA_SNAPSHOT_FILES = (
    "prototype/jl/scientific_closed_object_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
)
_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
}


class ClosedObjectRejected(ValueError):
    """The frozen subject, kernel, or typed receipt contract failed."""


class ClosedObjectUnavailable(RuntimeError):
    """The pinned exact environment could not be observed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-closed-object-component@v1", relative, _sha256(raw)]))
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
    media_type = (
        "application/json" if suffix == "json" else "text/plain")
    return CONTRACT.artifact_reference(
        "closed-object-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


def _implementation_snapshot():
    raw_by_file = {}
    rows = []
    for relative in _COMPONENT_FILES:
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "exact-spec-v3-scalar-or-multiplicity-closed-object@v1"),
        "components": rows,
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
    reference = CONTRACT.artifact_reference(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, closure, raw_by_file


def _scrubbed_environment(environment, implementation_snapshot):
    clean = dict(os.environ if environment is None else environment)
    registry_raw = implementation_snapshot[
        "prototype/theory_boundary_registry.json"]
    registry = CANDIDATE._load_json_bytes(
        registry_raw, "theory boundary registry", allow_float=False)
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | theory_controls:
        clean.pop(key, None)
    return clean


def _implementation_failure(profile, detail):
    return {
        "schema": KERNEL_SCHEMA,
        "scope": KERNEL_SCOPE,
        "categorical_profile": profile,
        "indexing": "UNKNOWN",
        "contract": {
            "outcome": "IMPLEMENTATION_FAILURE",
            "detail": detail,
        },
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


def _run_kernel(
        subject_raw, categorical_profile, runtime_attestation, *,
        implementation_snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _implementation_failure(
            categorical_profile,
            "the pinned exact closed-object runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-closed-object-") as temporary:
        subject_path = os.path.join(temporary, "subject.spec.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "closed-object-kernel.json")
        with open(subject_path, "xb") as handle:
            handle.write(subject_raw)
        with open(runtime_path, "xb") as handle:
            handle.write(CI.canonical_bytes(runtime_attestation))
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root, "scientific_closed_object_driver.jl")
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    driver,
                    subject_path,
                    categorical_profile,
                    runtime_path,
                    output_path,
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                # Science is read only from the exact output-file protocol;
                # structured equation progress stays verdict-inert on the
                # caller's inherited stderr transcript.
                stderr=None,
            )
        except OSError:
            return _implementation_failure(
                categorical_profile,
                "the exact closed-object process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _implementation_failure(
                categorical_profile,
                "the exact closed-object process did not emit a result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(
                categorical_profile,
                "the exact closed-object result was not exact JSON")


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise ClosedObjectRejected(label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise ClosedObjectRejected(label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise ClosedObjectRejected(label + " kernel detail is absent")


def validate_closed_object_kernel(kernel, categorical_profile):
    required = {
        "schema", "scope", "categorical_profile", "indexing", "contract",
        "fusion", "braided", "outcome", "detail",
        "unknown_coordinates_selected", "solver_invoked",
        "heuristic_pruning_used", "solution_family_exhaustion_computed",
        "equivalence_computed", "global_quotient_computed",
        "category_identity_computed", "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ClosedObjectRejected("closed-object kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMA or kernel["scope"] != KERNEL_SCOPE:
        raise ClosedObjectRejected("closed-object kernel scope changed")
    if kernel["categorical_profile"] != categorical_profile:
        raise ClosedObjectRejected("closed-object kernel profile changed")
    if kernel["indexing"] not in {
            "scalar@v1", "multiplicity@v2", "UNKNOWN"}:
        raise ClosedObjectRejected("closed-object kernel indexing changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise ClosedObjectRejected("closed-object kernel outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise ClosedObjectRejected("closed-object kernel detail is absent")
    for key in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "solution_family_exhaustion_computed",
            "equivalence_computed", "global_quotient_computed",
            "category_identity_computed", "writer_invoked"):
        if kernel[key] is not False:
            raise ClosedObjectRejected(
                "closed-object kernel crossed its authority at " + key)
    _validate_stage(kernel["contract"], "contract")
    contract_outcome = kernel["contract"]["outcome"]
    if contract_outcome != "PROVED":
        if (kernel["fusion"] is not None or kernel["braided"] is not None or
                kernel["outcome"] != contract_outcome):
            raise ClosedObjectRejected(
                "closed-object kernel continued after contract failure")
        return kernel
    if kernel["indexing"] == "UNKNOWN" or kernel["fusion"] is None:
        raise ClosedObjectRejected(
            "closed-object kernel omitted its fusion predicate")
    _validate_stage(kernel["fusion"], "fusion")
    fusion_outcome = kernel["fusion"]["outcome"]
    if fusion_outcome != "PROVED":
        if (kernel["braided"] is not None or
                kernel["outcome"] != fusion_outcome):
            raise ClosedObjectRejected(
                "closed-object kernel continued after fusion failure")
        return kernel
    if categorical_profile == "fusion_category":
        if kernel["braided"] is not None or kernel["outcome"] != "PROVED":
            raise ClosedObjectRejected(
                "fusion-only object kernel crossed into braiding")
        return kernel
    if kernel["braided"] is None:
        raise ClosedObjectRejected(
            "braided object kernel omitted its child predicate")
    _validate_stage(kernel["braided"], "braided")
    if kernel["outcome"] != kernel["braided"]["outcome"]:
        raise ClosedObjectRejected(
            "closed-object outcome differs from its braided predicate")
    return kernel


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        "closed-object-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _route(indexing):
    return {
        "scalar@v1": "exact-scalar-closed-object@v1",
        "multiplicity@v2": "exact-matrix-closed-object@v1",
        "UNKNOWN": "exact-closed-object-input-contract@v1",
    }[indexing]


def _plan_and_trace(kernel, kernel_reference):
    plan = [{
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": "exact-spec-v3-contract-and-indexing@v1",
    }]
    if kernel["contract"]["outcome"] != "PROVED":
        return plan, [{
            "predicate_id": "contract",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": [kernel_reference],
        }]
    plan.append({
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "exact-fusion-category-validity@v1",
    })
    if kernel["categorical_profile"] == "braided_fusion_category":
        plan.append({
            "predicate_id": "braided_coherence",
            "cost_class": "C5_child_profile",
            "depends_on": ["fusion_coherence"],
            "proposition": "exact-braided-fusion-category-validity@v1",
        })
    trace = [{
        "predicate_id": "contract",
        "outcome": "PROVED",
        "evidence_artifacts": [kernel_reference],
    }, {
        "predicate_id": "fusion_coherence",
        "outcome": kernel["fusion"]["outcome"],
        "evidence_artifacts": [kernel_reference],
    }]
    if kernel["fusion"]["outcome"] != "PROVED":
        return plan, trace
    if kernel["categorical_profile"] == "braided_fusion_category":
        trace.append({
            "predicate_id": "braided_coherence",
            "outcome": kernel["braided"]["outcome"],
            "evidence_artifacts": [kernel_reference],
        })
    return plan, trace


def _add_artifact(store, reference, raw):
    artifact_id = reference["artifact_id"]
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise ClosedObjectRejected(
            "closed-object artifact identity collision has unequal bytes")
    store[artifact_id] = raw


class ClosedObjectExecution:
    """Process-local receipt and the exact artifacts needed to resolve it."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("closed-object executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("closed-object executions are process-local")

    def __copy__(self):
        raise TypeError("closed-object executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("closed-object executions cannot be copied")

    @property
    def receipt(self):
        return CONTRACT.loads_exact_document(self._receipt_raw)

    @property
    def artifact_ids(self):
        return tuple(sorted(self._artifact_bytes))

    def artifact_bytes(self, artifact_id):
        try:
            return self._artifact_bytes[artifact_id]
        except KeyError as exc:
            raise ClosedObjectRejected(
                "artifact is outside this closed-object execution") from exc


def execute_closed_presentation(
        subject_reference, subject_raw, categorical_profile, *,
        environment=None):
    """Check exactly one complete presentation and mint one scoped receipt."""
    if categorical_profile not in _PROPOSITION_PROFILES:
        raise ClosedObjectRejected("unsupported closed-object profile")
    if not isinstance(subject_raw, bytes):
        raise ClosedObjectRejected("closed-object subject bytes are not frozen")
    try:
        CONTRACT._validate_artifact_reference(subject_reference)
        expected_subject = CONTRACT.artifact_reference(
            subject_reference["artifact_id"],
            subject_reference["artifact_schema"],
            subject_raw,
            media_type=subject_reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ClosedObjectRejected(
            "closed-object subject reference is invalid") from exc
    if expected_subject != subject_reference:
        raise ClosedObjectRejected(
            "closed-object subject bytes differ from their reference")
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = _scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "single_closed_presentation_primary_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ClosedObjectUnavailable(
            "the pinned exact closed-object runtime could not be attested") from exc
    kernel = _run_kernel(
        subject_raw, categorical_profile, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment)
    validate_closed_object_kernel(kernel, categorical_profile)
    kernel_reference, kernel_raw = _kernel_reference(kernel)
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    plan, trace = _plan_and_trace(kernel, kernel_reference)
    receipt = CONTRACT.build_primary_object_receipt(
        subject=subject_reference,
        proposition_profile=_PROPOSITION_PROFILES[categorical_profile],
        verification_route_profile=_route(kernel["indexing"]),
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        predicate_plan=plan,
        execution_trace=trace,
        outcome=kernel["outcome"])

    artifacts = {}
    _add_artifact(artifacts, subject_reference, subject_raw)
    _add_artifact(artifacts, runtime_reference, runtime_raw)
    _add_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _add_artifact(
            artifacts, row["artifact"],
            implementation_snapshot[row["logical_name"]])
    _add_artifact(artifacts, kernel_reference, kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    _add_artifact(
        artifacts, CONTRACT.document_reference(receipt), receipt_raw)
    return ClosedObjectExecution(receipt_raw, artifacts)
