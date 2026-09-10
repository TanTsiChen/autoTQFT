"""Typed primary verifier for one frozen closed ``spec@v3`` presentation.

Scalar and genuine-multiplicity consumers share execution and retained evidence.
The narrow scalar-only route and general matrix route keep their qualified
native kernels; neither selects unknown coordinates or invokes a solver.
"""

import argparse
import hashlib
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
from autotqft.evidence import files as EVIDENCE_FILES
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.verification import receipt as RECEIPT
from autotqft.backends import exact_runtime as RUNTIME


KERNEL_SCHEMA = "scientific-closed-object-kernel@v1-candidate"
COEFFICIENT_COORDINATES_SCHEMA = "coefficient-home-coordinates@v1"
KERNEL_SCOPE = (
    "one_frozen_closed_presentation_only_no_solver_no_set_claim")
IMPLEMENTATION_SCHEMA = (
    "scientific-closed-object-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_primary_closed_object_no_solver_no_set_no_writer")

_PROTOTYPE = Path(__file__).resolve().parents[2]
_REPO = _PROTOTYPE.parent

PROPOSITION_PROFILES = {
    "fusion_category": "fusion-category-validity@v1",
    "braided_fusion_category": "braided-fusion-category-validity@v1",
}
_COMPONENT_FILES = (
    "prototype/autotqft/verification/closed_object.py",
    "prototype/autotqft/evidence/files.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/autotqft/verification/receipt.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/theory_boundary_registry.json",
    "prototype/autotqft/backends/exact_runtime.py",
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
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
_JULIA_SNAPSHOT_FILES = (
    "prototype/jl/scientific_closed_object_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
)
_SCALAR_JULIA_FILES = (
    "prototype/jl/scalar_closed_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/ClosedScalar.jl",
)
_IMPLEMENTATION_PROFILES = {
    False: "exact-spec-v3-scalar-or-multiplicity-closed-object@v1",
    True: "exact-spec-v3-scalar-braided-closed-object@v1",
}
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


def _component_binding(relative, digest):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-closed-object-component@v1", relative, digest]))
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
    return (
        "closed-object-component-sha256-" + logical_digest,
        artifact_schema, media_type)


def _component_reference(relative, raw):
    identity, schema, media = _component_binding(relative, _sha256(raw))
    return REFERENCE.build(identity, schema, raw, media_type=media)


def _implementation_snapshot(*, scalar_only=False):
    raw_by_file = {}
    rows = []
    files = [path for path in _COMPONENT_FILES if path not in _JULIA_SNAPSHOT_FILES]
    files.extend(_SCALAR_JULIA_FILES if scalar_only else _JULIA_SNAPSHOT_FILES)
    for relative in files:
        raw = (_REPO / relative).read_bytes()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    return (*_implementation_document(rows, scalar_only=scalar_only), raw_by_file)


def _implementation_document(rows, *, scalar_only=False):
    """The same recorded v1 contract serves production and persisted replay."""
    rows = list(rows)
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": _IMPLEMENTATION_PROFILES[scalar_only],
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
    reference = REFERENCE.build(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, closure


def loads_recorded_implementation(raw, *, scalar_only=None):
    """Check the recorded contract, not a fingerprint of today's source files."""
    document = CI.loads_canonical_document(raw, "closed-object implementation")
    body = document.get("body", {})
    if not isinstance(body, dict) or body.get("implementation_profile") not in _IMPLEMENTATION_PROFILES.values():
        raise ClosedObjectRejected("retained implementation profile is unknown")
    observed_scalar = body["implementation_profile"] == _IMPLEMENTATION_PROFILES[True]
    if scalar_only is not None and (type(scalar_only) is not bool or scalar_only != observed_scalar):
        raise ClosedObjectRejected("retained implementation uses a different verifier profile")
    rows = body.get("components")
    if not isinstance(rows, list) or not rows:
        raise ClosedObjectRejected("retained implementation has no component closure")
    names, identities = set(), set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {"logical_name", "artifact"}:
            raise ClosedObjectRejected("retained implementation component is malformed")
        name = row["logical_name"]
        if (not isinstance(name, str) or not name or name in names or
                PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or
                PurePosixPath(name).as_posix() != name or "\\" in name):
            raise ClosedObjectRejected("retained implementation logical name is invalid")
        reference = REFERENCE.validate(row["artifact"])
        if (reference["artifact_id"] in identities or
                (reference["artifact_id"], reference["artifact_schema"], reference["media_type"]) !=
                _component_binding(name, reference["sha256"])):
            raise ClosedObjectRejected("retained implementation component binding changed")
        names.add(name)
        identities.add(reference["artifact_id"])
    if _implementation_document(rows, scalar_only=observed_scalar)[1] != raw:
        raise ClosedObjectRejected("retained implementation contract changed")
    return document


def implementation_failure(profile, detail):
    """An operational failure is a typed kernel non-proof, never a refutation."""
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
        implementation_snapshot, environment, scalar_only=False,
        coefficient_home_raw=None):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return implementation_failure(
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
        for relative in (_SCALAR_JULIA_FILES if scalar_only else _JULIA_SNAPSHOT_FILES):
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root, "scalar_closed_driver.jl" if scalar_only else
            "scientific_closed_object_driver.jl")
        arithmetic_args = []
        if coefficient_home_raw is not None:
            coordinate_path = os.path.join(temporary, "coefficient-coordinates.json")
            with open(coordinate_path, "xb") as handle:
                handle.write(coefficient_home_raw)
            arithmetic_args.append(coordinate_path)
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
                    *arithmetic_args,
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
            return implementation_failure(
                categorical_profile,
                "the exact closed-object process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return implementation_failure(
                categorical_profile,
                "the exact closed-object process did not emit a result")
        try:
            raw = Path(output_path).read_bytes()
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (OSError, UnicodeError, ValueError):
            return implementation_failure(
                categorical_profile,
                "the exact closed-object result was not exact JSON")


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise ClosedObjectRejected(label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise ClosedObjectRejected(label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise ClosedObjectRejected(label + " kernel detail is absent")


def validate_closed_object_kernel(kernel, categorical_profile, *, scalar_only=False):
    """Check the complete stage trace, profile and absence of extra authority."""
    if categorical_profile not in PROPOSITION_PROFILES:
        raise ClosedObjectRejected("unsupported closed-object profile")
    if scalar_only and categorical_profile != "braided_fusion_category":
        raise ClosedObjectRejected("scalar-only kernel requires the braided profile")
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
                kernel["outcome"] != contract_outcome or
                (scalar_only and kernel["indexing"] != "UNKNOWN")):
            raise ClosedObjectRejected(
                "closed-object kernel continued after contract failure")
        return kernel
    if kernel["indexing"] == "UNKNOWN" or kernel["fusion"] is None:
        raise ClosedObjectRejected(
            "closed-object kernel omitted its fusion predicate")
    if scalar_only and kernel["indexing"] != "scalar@v1":
        raise ClosedObjectRejected("scalar-only kernel changed its indexing")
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


def kernel_reference(kernel):
    """Bind the exact native result bytes shared by single and batch consumers."""
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "closed-object-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return REFERENCE.build(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _route(indexing, *, scalar_only=False):
    if scalar_only:
        return "exact-scalar-closed-object@v1"
    return {
        "scalar@v1": "exact-scalar-closed-object@v1",
        "multiplicity@v2": "exact-matrix-closed-object@v1",
        "UNKNOWN": "exact-closed-object-input-contract@v1",
    }[indexing]


def plan_and_trace(kernel, kernel_reference, coefficient_reference=None):
    """Account for every required stage and the first non-proof, without solving."""
    input_evidence = [kernel_reference]
    if coefficient_reference is not None:
        input_evidence.append(coefficient_reference)
        input_evidence.sort(key=lambda ref: ref["artifact_id"])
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
            "evidence_artifacts": input_evidence,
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
        "evidence_artifacts": input_evidence,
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


def validate_proof(receipt_raw, kernel_raw, categorical_profile, *, scalar_only=False):
    """Join a recorded receipt to its complete exact kernel, without new algebra."""
    receipt = RECEIPT.loads_exact_document(receipt_raw)
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    validate_closed_object_kernel(kernel, categorical_profile, scalar_only=scalar_only)
    reference, expected_raw = kernel_reference(kernel)
    if expected_raw != kernel_raw:
        raise ClosedObjectRejected("retained kernel is not canonical exact JSON")
    body = receipt["body"]
    coordinate_refs = [ref for ref in body["execution_trace"][0]["evidence_artifacts"]
                       if ref["artifact_schema"] == COEFFICIENT_COORDINATES_SCHEMA]
    if len(coordinate_refs) > 1 or (coordinate_refs and (
            scalar_only or kernel["indexing"] not in {"multiplicity@v2", "UNKNOWN"})):
        raise ClosedObjectRejected("coefficient proposal changed its matrix-only input scope")
    coefficient_reference = coordinate_refs[0] if coordinate_refs else None
    if coefficient_reference is not None and (
            coefficient_reference["artifact_id"] != "coefficient-home-sha256-" + coefficient_reference["sha256"] or
            coefficient_reference["media_type"] != "application/json"):
        raise ClosedObjectRejected("coefficient proposal reference changed")
    plan, trace = plan_and_trace(kernel, reference, coefficient_reference)
    expected = RECEIPT.build_primary(
        subject=body["subject"], proposition_profile=PROPOSITION_PROFILES[categorical_profile],
        verification_route_profile=_route(kernel["indexing"], scalar_only=scalar_only),
        runtime_contract=body["runtime_contract"], implementation=body["implementation"],
        component_closure=body["component_closure"], predicate_plan=plan,
        execution_trace=trace, outcome=kernel["outcome"])
    if expected != receipt:
        raise ClosedObjectRejected("retained receipt differs from its complete kernel trace")
    return {"receipt": receipt, "receipt_raw": receipt_raw, "kernel": kernel,
            "kernel_raw": kernel_raw, "kernel_reference": reference}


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
        return RECEIPT.loads_exact_document(self._receipt_raw)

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
        environment=None, scalar_only=False, coefficient_home_raw=None):
    """Check one complete presentation, optionally with untrusted field coordinates.

    Coordinates change only matrix arithmetic, not the subject or predicate
    denominator. Their original bytes are retained as input evidence. They are
    neither saved verifier state nor permission to reuse a prior verdict.
    """
    if categorical_profile not in PROPOSITION_PROFILES:
        raise ClosedObjectRejected("unsupported closed-object profile")
    if type(scalar_only) is not bool or (scalar_only and categorical_profile != "braided_fusion_category"):
        raise ClosedObjectRejected("scalar-only execution requires the braided profile")
    if not isinstance(subject_raw, bytes):
        raise ClosedObjectRejected("closed-object subject bytes are not frozen")
    coefficient_reference = None
    if coefficient_home_raw is not None:
        if scalar_only or not isinstance(coefficient_home_raw, bytes):
            raise ClosedObjectRejected("coefficient coordinates require a matrix subject and frozen bytes")
        try:
            document = CI.loads_exact_json(subject_raw.decode("utf-8"))
        except (UnicodeError, ValueError) as exc:
            raise ClosedObjectRejected("coefficient coordinates require an exact matrix subject") from exc
        if not isinstance(document, dict) or document.get("indexing") != "multiplicity@v2":
            raise ClosedObjectRejected("coefficient coordinates require a matrix subject and frozen bytes")
        coefficient_reference = REFERENCE.build(
            "coefficient-home-sha256-" + _sha256(coefficient_home_raw),
            COEFFICIENT_COORDINATES_SCHEMA, coefficient_home_raw)
    try:
        REFERENCE.validate(subject_reference)
        expected_subject = REFERENCE.build(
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
     component_closure, implementation_snapshot) = _implementation_snapshot(scalar_only=scalar_only)
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
        environment, registry_raw=implementation_snapshot["prototype/theory_boundary_registry.json"])
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "single_closed_presentation_primary_process"),
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ClosedObjectUnavailable(
            "the pinned exact closed-object runtime could not be attested") from exc
    kernel = _run_kernel(
        subject_raw, categorical_profile, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment, scalar_only=scalar_only,
        **({"coefficient_home_raw": coefficient_home_raw} if coefficient_reference else {}))
    validate_closed_object_kernel(kernel, categorical_profile, scalar_only=scalar_only)
    kernel_ref, kernel_raw = kernel_reference(kernel)
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    plan, trace = plan_and_trace(kernel, kernel_ref, coefficient_reference)
    receipt = RECEIPT.build_primary(
        subject=subject_reference,
        proposition_profile=PROPOSITION_PROFILES[categorical_profile],
        verification_route_profile=_route(kernel["indexing"], scalar_only=scalar_only),
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        predicate_plan=plan,
        execution_trace=trace,
        outcome=kernel["outcome"])

    artifacts = {}
    _add_artifact(artifacts, subject_reference, subject_raw)
    if coefficient_reference is not None:
        _add_artifact(artifacts, coefficient_reference, coefficient_home_raw)
    _add_artifact(artifacts, runtime_reference, runtime_raw)
    _add_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _add_artifact(
            artifacts, row["artifact"],
            implementation_snapshot[row["logical_name"]])
    _add_artifact(artifacts, kernel_ref, kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    _add_artifact(
        artifacts, RECEIPT.document_reference(receipt), receipt_raw)
    return ClosedObjectExecution(receipt_raw, artifacts)


def _receipt_artifact_references(receipt):
    body = receipt["body"]
    references = {}
    for reference in (
            [body["subject"], body["runtime_contract"], body["implementation"]] +
            body["component_closure"] +
            [reference for row in body["execution_trace"]
             for reference in row["evidence_artifacts"]]):
        identity = reference["artifact_id"]
        if identity in references and references[identity] != reference:
            raise ClosedObjectRejected("receipt assigns unequal references to one identity")
        references[identity] = reference
    return references


def resolve_recorded_execution(receipt_raw, read_artifact):
    """Resolve recorded evidence; do not rerun algebra or grant new authority."""
    receipt = RECEIPT.loads_exact_document(receipt_raw)
    if receipt["schema"] != RECEIPT.SCHEMA:
        raise ClosedObjectRejected("retained root is not a verification receipt")
    body = receipt["body"]
    if body["verifier_role"] != "primary_exact" or body["verification_scope"] != "one_closed_presentation":
        raise ClosedObjectRejected("retained receipt is not one primary closed object")
    references = _receipt_artifact_references(receipt)
    artifacts = {}
    for reference in references.values():
        raw = read_artifact(reference)
        if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"],
                raw, media_type=reference["media_type"]) != reference:
            raise ClosedObjectRejected("retained artifact bytes changed")
        _add_artifact(artifacts, reference, raw)
    kernel_references = [reference for reference in references.values()
                         if reference["artifact_schema"] == KERNEL_SCHEMA]
    if len(kernel_references) != 1:
        raise ClosedObjectRejected("retained receipt must resolve one exact kernel result")
    kernel_ref = kernel_references[0]
    kernel_raw = artifacts[kernel_ref["artifact_id"]]
    kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    implementation_raw = artifacts[body["implementation"]["artifact_id"]]
    implementation = loads_recorded_implementation(implementation_raw)
    implementation_profile = implementation["body"]["implementation_profile"]
    scalar_only = implementation_profile == _IMPLEMENTATION_PROFILES[True]
    validate_proof(receipt_raw, kernel_raw, kernel["categorical_profile"], scalar_only=scalar_only)
    rows = implementation["body"]["components"]
    expected_reference = REFERENCE.build(
        implementation["implementation_id"], IMPLEMENTATION_SCHEMA, implementation_raw)
    expected_closure = sorted([row["artifact"] for row in rows], key=lambda ref: ref["artifact_id"])
    if expected_reference != body["implementation"] or expected_closure != body["component_closure"]:
        raise ClosedObjectRejected("retained implementation closure changed")
    artifacts[receipt["receipt_id"]] = receipt_raw
    return ClosedObjectExecution(receipt_raw, artifacts)


def persist_closed_execution(execution, output_root):
    """Retain an existing receipt and all its bytes, publishing the root last.

    No new manifest/schema or checkpoint is created. Negative and operational
    outcomes remain the recorded outcomes. A partial directory is not resumable.
    """
    receipt_raw = execution.artifact_bytes(execution.receipt["receipt_id"])
    resolved = resolve_recorded_execution(
        receipt_raw, lambda reference: execution.artifact_bytes(reference["artifact_id"]))
    if resolved.artifact_ids != execution.artifact_ids:
        raise ClosedObjectRejected("execution contains unbound extra artifacts")
    _, path = EVIDENCE_FILES.resolve_output_path(output_root, _REPO, "closed-object evidence")
    root = Path(path)
    root.mkdir(parents=False, exist_ok=False)
    for reference in _receipt_artifact_references(resolved.receipt).values():
        target = root / (reference["sha256"] + ".bin")
        raw = resolved.artifact_bytes(reference["artifact_id"])
        if target.exists():
            if target.read_bytes() != raw:
                raise ClosedObjectRejected("retained content digest collision")
        else:
            EVIDENCE_FILES.write_bytes_new(target, raw)
    EVIDENCE_FILES.fsync_directory(root)
    EVIDENCE_FILES.write_bytes_new(root / "RECEIPT.json", receipt_raw)
    EVIDENCE_FILES.fsync_directory(root)
    EVIDENCE_FILES.fsync_directory(root.parent)
    reopened = reopen_closed_execution(root)
    if reopened.receipt != resolved.receipt:
        raise ClosedObjectRejected("retained receipt changed during publication")
    return reopened


def reopen_closed_execution(output_root):
    """Reopen complete recorded bytes without requiring today's source/runtime.

    This is persistence/closure validation, not independent or fresh algebraic
    verification, attempt recovery, category identity, or database activation.
    """
    root = Path(output_root)
    if root.is_symlink() or not root.is_dir():
        raise ClosedObjectRejected("retained root is not one directory")

    def read_leaf(name):
        path = root / name
        before = path.lstat()
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            raise ClosedObjectRejected("retained evidence is not one regular leaf")
        raw = path.read_bytes()
        after = path.lstat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise ClosedObjectRejected("retained leaf changed during read")
        return raw

    execution = resolve_recorded_execution(read_leaf("RECEIPT.json"),
        lambda reference: read_leaf(reference["sha256"] + ".bin"))
    expected = {"RECEIPT.json"} | {
        reference["sha256"] + ".bin"
        for reference in _receipt_artifact_references(execution.receipt).values()}
    if {path.name for path in root.iterdir()} != expected:
        raise ClosedObjectRejected("retained directory has missing or unbound files")
    return execution


def main(argv=None):
    parser = argparse.ArgumentParser(description="Verify or reopen one complete exact presentation")
    commands = parser.add_subparsers(dest="command", required=True)
    verify = commands.add_parser("verify")
    verify.add_argument("spec")
    verify.add_argument("output")
    verify.add_argument("--profile", choices=tuple(PROPOSITION_PROFILES), default="fusion_category")
    verify.add_argument("--coefficient-coordinates", type=Path,
                        help="Optional untrusted exact field/coordinate data for matrix arithmetic; no saved verifier state.")
    reopen = commands.add_parser("reopen")
    reopen.add_argument("output")
    args = parser.parse_args(argv)
    if args.command == "verify":
        if os.path.lexists(args.output):
            raise ClosedObjectRejected("verification output must be fresh")
        source = Path(args.spec)
        if source.is_symlink() or not source.is_file():
            raise ClosedObjectRejected("verification input must be a regular file")
        raw = source.read_bytes()
        reference = REFERENCE.build(
            "closed-presentation-sha256-" + _sha256(raw), "spec@v3", raw)
        coordinates = None
        if args.coefficient_coordinates is not None:
            if args.coefficient_coordinates.is_symlink() or not args.coefficient_coordinates.is_file():
                raise ClosedObjectRejected("coefficient coordinates must be a regular file")
            coordinates = args.coefficient_coordinates.read_bytes()
        execution = persist_closed_execution(execute_closed_presentation(
            reference, raw, args.profile, coefficient_home_raw=coordinates), args.output)
    else:
        execution = reopen_closed_execution(args.output)
    receipt = execution.receipt
    print(CI.canonical_json({
        "receipt_id": receipt["receipt_id"], "outcome": receipt["body"]["outcome"],
        "verification_route_profile": receipt["body"]["verification_route_profile"],
        "recorded_complete_closure_reopened": True,
        "fresh_verification_executed": args.command == "verify",
        "identity_executed": False, "release_authority": False}))
    return 0 if receipt["body"]["outcome"] == "PROVED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
