"""Exact one-R-child verifier consuming one proved fusion-parent receipt.

The child is a complete immutable ``spec@v3`` presentation.  Its labels,
unit, fusion coefficients, indexing, and complete F coordinates are bound
exactly to the subject of one positive fusion-category receipt.  A fresh Julia
process then checks only complete/nondegenerate R data and both hexagons.
Pentagon and the other fusion predicates are not recomputed, and this endpoint
has no family, quotient, identity, admission, writer, or product authority.
"""

import hashlib
import os
import subprocess
import tempfile

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
from autotqft.backends import exact_runtime as RUNTIME
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as OBJECT
import theory_candidate as CANDIDATE


KERNEL_SCHEMA = "scientific-braided-child-kernel@v1-candidate"
KERNEL_SCOPE = (
    "one_complete_r_child_bound_to_one_proved_fusion_parent_no_fusion_replay")
IMPLEMENTATION_SCHEMA = (
    "scientific-braided-child-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_parent_dependent_exact_braided_child_no_solver_no_writer")
PARENT_PROPOSITION_PROFILE = "fusion-category-validity@v1"
PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-parent-dependent-scalar-or-matrix-hexagon@v1")

_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
}
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)

_COMPONENT_FILES = (
    "prototype/solver_verifier_braided_child_executor.py",
    "prototype/autotqft/verification/closed_object.py",
    "prototype/autotqft/verification/receipt.py",
    "prototype/autotqft/verification/environment.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/autotqft/evidence/files.py",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_braided_child_driver.jl",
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
_JULIA_SNAPSHOT_FILES = tuple(
    relative for relative in _COMPONENT_FILES
    if relative.startswith("prototype/jl/") and
    relative not in {
        "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})


class BraidedChildRejected(ValueError):
    """The child, parent receipt, runtime, or typed kernel is invalid."""


class BraidedChildUnavailable(RuntimeError):
    """The pinned exact runtime needed by the child checker is unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise BraidedChildRejected(label + " bytes are not frozen")
    try:
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise BraidedChildRejected(label + " reference is invalid") from exc
    if reference != expected:
        raise BraidedChildRejected(
            label + " bytes differ from their artifact reference")


def _receipt_references(receipt):
    body = receipt["body"]
    references = [
        body["subject"], body["runtime_contract"], body["implementation"],
        *body["component_closure"],
    ]
    for row in body["execution_trace"]:
        references.extend(row["evidence_artifacts"])
    unique = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise BraidedChildRejected(
                "fusion-parent receipt has an unequal artifact collision")
        unique[artifact_id] = reference
    return tuple(unique.values())


def _validate_parent_execution(parent_execution):
    if not isinstance(parent_execution, OBJECT.ClosedObjectExecution):
        raise BraidedChildRejected(
            "braided child requires a process-local fusion-parent execution")
    receipt = parent_execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise BraidedChildRejected(
            "braided-child fusion-parent receipt is invalid") from exc
    body = receipt["body"]
    if (
            body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["proposition_profile"] != PARENT_PROPOSITION_PROFILE or
            body["outcome"] != "PROVED"):
        raise BraidedChildRejected(
            "braided child requires one exact positive fusion-category parent")
    receipt_reference = CONTRACT.document_reference(receipt)
    receipt_raw = parent_execution.artifact_bytes(receipt["receipt_id"])
    _artifact_bytes_match(
        receipt_reference, receipt_raw, "fusion-parent receipt")
    for reference in _receipt_references(receipt):
        try:
            raw = parent_execution.artifact_bytes(reference["artifact_id"])
        except (TypeError, ValueError, KeyError) as exc:
            raise BraidedChildRejected(
                "fusion-parent execution omits receipt evidence") from exc
        _artifact_bytes_match(
            reference, raw, "fusion-parent receipt evidence")
    parent_reference = body["subject"]
    parent_raw = parent_execution.artifact_bytes(
        parent_reference["artifact_id"])
    try:
        parent_document = CI.loads_exact_json(parent_raw.decode("utf-8"))
    except (TypeError, ValueError, UnicodeDecodeError) as exc:
        raise BraidedChildRejected(
            "braided child parent is not exact JSON") from exc
    if parent_document.get("R"):
        raise BraidedChildRejected(
            "braided child NF parent contains supplied R coordinates")
    return (
        receipt, receipt_reference, receipt_raw,
        parent_reference, parent_raw)


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-braided-child-component@v1", relative, _sha256(raw)]))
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
        "braided-child-component-sha256-" + logical_digest,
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
            "exact-parent-bound-scalar-or-matrix-braided-child@v1"),
        "components": rows,
        "positive_fusion_parent_receipt_consumed": True,
        "fusion_validity_recomputed": False,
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
        "braided-child-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-braided-child-implementation@v1", body])))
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


def _implementation_failure(detail):
    return {
        "schema": KERNEL_SCHEMA,
        "scope": KERNEL_SCOPE,
        "indexing": "UNKNOWN",
        "contract": {
            "outcome": "IMPLEMENTATION_FAILURE", "detail": detail},
        "parent_binding": None,
        "braided": None,
        "outcome": "IMPLEMENTATION_FAILURE",
        "detail": detail,
        "parent_fusion_receipt_consumed": False,
        "fusion_validity_recomputed": False,
        "braided_child_predicate_evaluated": False,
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
        parent_raw, child_raw, parent_receipt_raw, runtime_attestation, *,
        implementation_snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _implementation_failure(
            "the pinned exact braided-child runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-braided-child-") as temporary:
        parent_path = os.path.join(temporary, "fusion-parent.spec.json")
        child_path = os.path.join(temporary, "braided-child.spec.json")
        receipt_path = os.path.join(temporary, "fusion-parent-receipt.json")
        runtime_path = os.path.join(temporary, "runtime-attestation.json")
        output_path = os.path.join(temporary, "braided-child-kernel.json")
        for path, raw in (
                (parent_path, parent_raw),
                (child_path, child_raw),
                (receipt_path, parent_receipt_raw),
                (runtime_path, CI.canonical_bytes(runtime_attestation))):
            with open(path, "xb") as handle:
                handle.write(raw)
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root, "scientific_braided_child_driver.jl")
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    driver,
                    parent_path,
                    child_path,
                    receipt_path,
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
                "the exact braided-child process could not start")
        if completed.returncode != 0 or not os.path.isfile(output_path):
            return _implementation_failure(
                "the exact braided-child process did not emit a result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(
                "the exact braided-child result was not exact JSON")


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise BraidedChildRejected(label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise BraidedChildRejected(label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise BraidedChildRejected(label + " kernel detail is absent")


def validate_braided_child_kernel(kernel):
    required = {
        "schema", "scope", "indexing", "contract", "parent_binding",
        "braided", "outcome", "detail",
        "parent_fusion_receipt_consumed", "fusion_validity_recomputed",
        "braided_child_predicate_evaluated", "unknown_coordinates_selected",
        "solver_invoked", "heuristic_pruning_used",
        "solution_family_exhaustion_computed", "equivalence_computed",
        "global_quotient_computed", "category_identity_computed",
        "writer_invoked",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise BraidedChildRejected("braided-child kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMA or kernel["scope"] != KERNEL_SCOPE:
        raise BraidedChildRejected("braided-child kernel scope changed")
    if kernel["indexing"] not in {
            "scalar@v1", "multiplicity@v2", "UNKNOWN"}:
        raise BraidedChildRejected("braided-child kernel indexing changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise BraidedChildRejected("braided-child kernel outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise BraidedChildRejected("braided-child kernel detail is absent")
    for field in (
            "fusion_validity_recomputed", "unknown_coordinates_selected",
            "solver_invoked", "heuristic_pruning_used",
            "solution_family_exhaustion_computed", "equivalence_computed",
            "global_quotient_computed", "category_identity_computed",
            "writer_invoked"):
        if kernel[field] is not False:
            raise BraidedChildRejected(
                "braided-child kernel crossed authority at " + field)
    _validate_stage(kernel["contract"], "contract")
    if kernel["contract"]["outcome"] != "PROVED":
        if (
                kernel["parent_binding"] is not None or
                kernel["braided"] is not None or
                kernel["outcome"] != kernel["contract"]["outcome"] or
                kernel["parent_fusion_receipt_consumed"] is not False or
                kernel["braided_child_predicate_evaluated"] is not False):
            raise BraidedChildRejected(
                "braided-child kernel continued after contract failure")
        return kernel
    if kernel["parent_binding"] is None:
        raise BraidedChildRejected(
            "braided-child kernel omitted parent binding")
    _validate_stage(kernel["parent_binding"], "parent binding")
    if kernel["parent_fusion_receipt_consumed"] is not True:
        raise BraidedChildRejected(
            "braided-child kernel did not consume its parent receipt")
    if kernel["parent_binding"]["outcome"] != "PROVED":
        if (
                kernel["braided"] is not None or
                kernel["outcome"] != kernel["parent_binding"]["outcome"] or
                kernel["braided_child_predicate_evaluated"] is not False):
            raise BraidedChildRejected(
                "braided-child kernel continued after parent-binding failure")
        return kernel
    if kernel["braided"] is None:
        raise BraidedChildRejected("braided-child kernel omitted hexagon result")
    _validate_stage(kernel["braided"], "braided")
    if (
            kernel["outcome"] != kernel["braided"]["outcome"] or
            kernel["braided_child_predicate_evaluated"] is not True):
        raise BraidedChildRejected(
            "braided-child outcome differs from its evaluated predicate")
    return kernel


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        "braided-child-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _put_artifact(store, artifact_id, raw):
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise BraidedChildRejected(
            "braided-child execution artifact collision has unequal bytes")
    store[artifact_id] = raw


class BraidedChildExecution:
    """Process-local dependent child receipt and exact evidence closure."""

    __slots__ = ("_receipt_raw", "_artifact_bytes")

    def __init__(self, receipt_raw, artifact_bytes):
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("braided-child executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("braided-child executions are process-local")

    def __copy__(self):
        raise TypeError("braided-child executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("braided-child executions cannot be copied")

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
            raise BraidedChildRejected(
                "artifact is outside this braided-child execution") from exc

    @classmethod
    def from_validated_kernel(
            cls, parent_execution, parent_state, subject, kernel, *,
            runtime, implementation, verification_route_profile,
            fresh_process, batch_evidence=None):
        """Assemble one dependent result after its caller validates the kernel.

        Standalone, one-shot batch and persistent callers retain their own
        validation, runtime and source-snapshot boundaries. Only dependent-R
        receipt/evidence assembly is shared; a batch never becomes fresh or
        independent, and no parent fusion predicate is recomputed here.
        """
        (parent_receipt, parent_receipt_reference, _,
         parent_reference, _) = parent_state
        child_reference, child_raw = subject
        runtime_reference, runtime_raw = runtime
        (implementation, implementation_raw, implementation_reference,
         component_closure, implementation_snapshot) = implementation
        kernel_reference, kernel_raw = _kernel_reference(kernel)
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
                "proposition": "exact-braided-fusion-category-child-validity@v1",
            },
        ]
        contract_evidence = [
            child_reference, parent_reference, parent_receipt_reference,
            kernel_reference,
        ]
        kernel_evidence = [kernel_reference]
        if batch_evidence is not None:
            batch_reference, batch_raw = batch_evidence
            contract_evidence.append(batch_reference)
            kernel_evidence.append(batch_reference)
        for references in (contract_evidence, kernel_evidence):
            references.sort(key=lambda reference: reference["artifact_id"])
            if len({ref["artifact_id"] for ref in references}) != len(references):
                raise BraidedChildRejected(
                    "braided-child evidence identity repeated")
        execution_trace = [{
            "predicate_id": "parent_receipt_contract",
            "outcome": kernel["contract"]["outcome"],
            "evidence_artifacts": contract_evidence,
        }]
        if kernel["contract"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "parent_nf_binding",
                "outcome": kernel["parent_binding"]["outcome"],
                "evidence_artifacts": kernel_evidence,
            })
        if kernel["parent_binding"] is not None and kernel[
                "parent_binding"]["outcome"] == "PROVED":
            execution_trace.append({
                "predicate_id": "braided_coherence",
                "outcome": kernel["braided"]["outcome"],
                "evidence_artifacts": kernel_evidence,
            })
        receipt = CONTRACT.build_dependent_object_receipt(
            subject=child_reference,
            proposition_profile=PROPOSITION_PROFILE,
            verification_route_profile=verification_route_profile,
            runtime_contract=runtime_reference,
            implementation=implementation_reference,
            component_closure=component_closure,
            parent_receipt_ids=[parent_receipt["receipt_id"]],
            predicate_plan=predicate_plan,
            execution_trace=execution_trace,
            outcome=kernel["outcome"],
            fresh_process=fresh_process)

        artifacts = {}
        for artifact_id in parent_execution.artifact_ids:
            _put_artifact(
                artifacts, artifact_id,
                parent_execution.artifact_bytes(artifact_id))
        bindings = [
            (parent_reference,
             artifacts[parent_reference["artifact_id"]]),
            (parent_receipt_reference,
             artifacts[parent_receipt_reference["artifact_id"]]),
            (child_reference, child_raw),
            (runtime_reference, runtime_raw),
            (implementation_reference, implementation_raw),
            (kernel_reference, kernel_raw),
            *((row["artifact"], implementation_snapshot[row["logical_name"]])
              for row in implementation["body"]["components"]),
        ]
        if batch_evidence is not None:
            bindings.append(batch_evidence)
        for reference, raw in bindings:
            CONTRACT.validate_artifact_reference(reference)
            if CONTRACT.artifact_reference(
                    reference["artifact_id"], reference["artifact_schema"],
                    raw, media_type=reference["media_type"]) != reference:
                raise BraidedChildRejected(
                    "braided-child evidence bytes differ from their reference")
            _put_artifact(artifacts, reference["artifact_id"], raw)
        receipt_raw = CI.canonical_bytes(receipt)
        receipt_reference = CONTRACT.document_reference(receipt)
        _put_artifact(artifacts, receipt_reference["artifact_id"], receipt_raw)
        return cls(receipt_raw, artifacts)


def execute_braided_child_presentation(
        parent_execution, child_reference, child_raw, *, environment=None):
    """Check one complete R child while consuming, not replaying, its F parent."""
    parent_state = _validate_parent_execution(parent_execution)
    _, _, parent_receipt_raw, _, parent_raw = parent_state
    if not isinstance(child_raw, bytes):
        raise BraidedChildRejected("braided-child subject bytes are not frozen")
    try:
        CONTRACT._validate_artifact_reference(child_reference)
        expected_child = CONTRACT.artifact_reference(
            child_reference["artifact_id"],
            child_reference["artifact_schema"], child_raw,
            media_type=child_reference["media_type"])
        child_document = CI.loads_exact_json(child_raw.decode("utf-8"))
    except (TypeError, ValueError, KeyError, UnicodeDecodeError) as exc:
        raise BraidedChildRejected(
            "braided-child subject reference or exact JSON is invalid") from exc
    if expected_child != child_reference:
        raise BraidedChildRejected(
            "braided-child subject bytes differ from their reference")
    if CI.canonical_bytes(child_document) != child_raw:
        raise BraidedChildRejected(
            "persisted braided-child bytes are not canonical exact JSON")

    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = _scrubbed_environment(
        environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "braided_child_from_fusion_parent_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise BraidedChildUnavailable(
            "the pinned exact braided-child runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        parent_raw, child_raw, parent_receipt_raw, runtime,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment)
    validate_braided_child_kernel(kernel)
    return BraidedChildExecution.from_validated_kernel(
        parent_execution, parent_state, (child_reference, child_raw), kernel,
        runtime=(runtime_reference, runtime_raw),
        implementation=(implementation, implementation_raw,
                        implementation_reference, component_closure,
                        implementation_snapshot),
        verification_route_profile=VERIFICATION_ROUTE_PROFILE,
        fresh_process=True)
