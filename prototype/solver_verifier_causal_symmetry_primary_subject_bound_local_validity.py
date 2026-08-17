"""Subject-bound primary local validity for symmetry-generated presentations.

This additive executor closes the evidence-binding gap in the generic
one-object receipts without changing those frozen executors.  Its F process
checks exactly one complete N/F ``spec@v3`` subject.  Its dependent R process
accepts only a positive F receipt whose every predicate cites the new typed F
kernel, binds the exact parent N/F, child N/F/R, F kernel, and parent-receipt
bytes, and then checks only R completeness/nondegeneracy and both hexagons.
Pentagon is never replayed in the R process.

The generic receipt schema is retained as a transport contract, but a receipt
from this module is valid here only when its execution trace carries the exact
new typed kernel.  Neither endpoint has solver, family, equivalence, quotient,
identity, admission, writer, product, census, or release authority.
"""

import functools
import hashlib
import os
import subprocess
import tempfile

import jsonschema

import canonical_identity as CI
import discovery_campaign as CAMPAIGN
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT
import theory_candidate as CANDIDATE


F_KERNEL_SCHEMA = (
    "scientific-symmetry-primary-subject-bound-f-kernel@v1-candidate")
R_KERNEL_SCHEMA = (
    "scientific-symmetry-primary-subject-bound-r-kernel@v1-candidate")
F_KERNEL_SCOPE = (
    "one_exact_symmetry_primary_nf_subject_fusion_validity_"
    "no_solver_no_set_claim")
R_KERNEL_SCOPE = (
    "one_exact_symmetry_primary_nfr_child_bound_to_subject_bound_f_parent_"
    "no_fusion_replay")
IMPLEMENTATION_SCHEMA = (
    "scientific-symmetry-primary-subject-bound-local-validity-"
    "implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "subject_bound_symmetry_primary_f_then_parent_dependent_r_local_"
    "validity_no_solver_no_set_no_identity_no_writer")
F_PROPOSITION_PROFILE = "fusion-category-validity@v1"
R_PROPOSITION_PROFILE = "braided-fusion-category-validity@v1"
F_VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-symmetry-primary-subject-bound-scalar-or-matrix-fusion@v1")
R_VERIFICATION_ROUTE_PROFILE = (
    "fresh-exact-symmetry-primary-subject-bound-parent-dependent-"
    "scalar-or-matrix-hexagon@v1")

_OUTCOMES = {
    "PROVED", "DISPROVED", "INPUT_INVALID", "INPUT_INCOMPLETE",
    "UNRESOLVED", "UNSUPPORTED", "IMPLEMENTATION_FAILURE",
}
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER_RELATIVE = (
    "prototype/jl/"
    "scientific_symmetry_primary_subject_bound_local_validity_driver.jl")
_F_SCHEMA_RELATIVE = (
    "prototype/schemas/"
    "scientific_symmetry_primary_subject_bound_f_kernel_v1_candidate."
    "schema.json")
_R_SCHEMA_RELATIVE = (
    "prototype/schemas/"
    "scientific_symmetry_primary_subject_bound_r_kernel_v1_candidate."
    "schema.json")

_COMPONENT_FILES = (
    "prototype/solver_verifier_causal_symmetry_primary_subject_bound_"
    "local_validity.py",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate."
    "schema.json",
    "prototype/canonical_identity.py",
    "prototype/discovery_campaign.py",
    "prototype/theory_candidate.py",
    "prototype/theory_boundary_registry.json",
    "prototype/exact_runtime_attestation.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    _F_SCHEMA_RELATIVE,
    _R_SCHEMA_RELATIVE,
    _DRIVER_RELATIVE,
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
)
_JULIA_SNAPSHOT_FILES = tuple(
    relative for relative in _COMPONENT_FILES
    if relative.startswith("prototype/jl/") and relative not in {
        "prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})

_F_PLAN = (
    {
        "predicate_id": "contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": (
            "exact-subject-bound-nf-spec-v3-contract-and-indexing@v1"),
    },
    {
        "predicate_id": "fusion_coherence",
        "cost_class": "C4_global_coherence",
        "depends_on": ["contract"],
        "proposition": "exact-fusion-category-validity@v1",
    },
)
_R_PLAN = (
    {
        "predicate_id": "parent_receipt_contract",
        "cost_class": "C0_contract_bytes",
        "depends_on": [],
        "proposition": (
            "exact-subject-bound-positive-f-parent-receipt-kernel-and-"
            "child-bytes@v1"),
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
            "exact-braided-fusion-category-child-validity-no-pentagon-"
            "replay@v1"),
    },
)
_CAPABILITY_TOKEN = object()


class SymmetryPrimaryLocalValidityRejected(ValueError):
    """One exact byte, typed kernel, receipt, or authority check failed."""


class SymmetryPrimaryLocalValidityUnavailable(RuntimeError):
    """The pinned exact local-validity process could not be observed."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _byte_binding(raw):
    if not isinstance(raw, bytes):
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound evidence requires exact bytes")
    return {"byte_count": len(raw), "sha256": _sha256(raw)}


def _reference_matches_raw(reference, raw, label):
    if not isinstance(raw, bytes):
        raise SymmetryPrimaryLocalValidityRejected(
            label + " bytes are not frozen")
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " reference is invalid") from exc
    if expected != reference:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " bytes differ from their artifact reference")


def _exact_spec(reference, raw, label, *, require_empty_r=False):
    _reference_matches_raw(reference, raw, label)
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " is not canonical exact JSON")
    if document.get("schema") != "spec@v3":
        raise SymmetryPrimaryLocalValidityRejected(
            label + " is not spec@v3")
    if require_empty_r and document.get("R") != {}:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " must be an exact N/F parent with empty R data")
    return document


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-symmetry-subject-bound-local-validity-component@v1",
        relative,
        _sha256(raw),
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
        "symmetry-subject-bound-local-validity-component-sha256-" +
        logical_digest,
        artifact_schema,
        raw,
        media_type=media_type)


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
            "exact-subject-bound-symmetry-primary-f-then-r-local-validity@v1"),
        "components": rows,
        "f_subject_sha256_and_byte_count_emitted": True,
        "r_parent_nf_sha256_and_byte_count_emitted": True,
        "r_child_nfr_sha256_and_byte_count_emitted": True,
        "r_parent_receipt_sha256_and_byte_count_emitted": True,
        "runtime_and_implementation_sha256_and_byte_count_emitted": True,
        "positive_f_typed_kernel_required_by_r": True,
        "fusion_validity_recomputed_by_r": False,
        "pentagon_replayed_by_r": False,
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
        "symmetry-subject-bound-local-validity-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-symmetry-subject-bound-local-validity-"
            "implementation@v1",
            body,
        ])))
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
        key=lambda item: item["artifact_id"])
    return document, raw, reference, closure, raw_by_file


def _scrubbed_environment(environment, implementation_snapshot):
    clean = dict(os.environ if environment is None else environment)
    registry = CANDIDATE._load_json_bytes(
        implementation_snapshot["prototype/theory_boundary_registry.json"],
        "theory boundary registry",
        allow_float=False)
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in set(CAMPAIGN.EXTERNAL_SOURCE_ENVIRONMENT) | theory_controls:
        clean.pop(key, None)
    return clean


@functools.lru_cache(maxsize=2)
def _schema_validator(schema_name):
    relative = (
        _F_SCHEMA_RELATIVE if schema_name == F_KERNEL_SCHEMA else
        _R_SCHEMA_RELATIVE if schema_name == R_KERNEL_SCHEMA else None)
    if relative is None:
        raise SymmetryPrimaryLocalValidityRejected(
            "unknown subject-bound kernel schema")
    schema = CI.loads_exact_json(
        open(os.path.join(_REPO, relative), encoding="utf-8").read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_schema(kernel, schema_name):
    try:
        CI.canonical_bytes(kernel)
        _schema_validator(schema_name).validate(kernel)
    except (ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            schema_name + " structural contract failed") from exc


def _validate_stage(stage, label):
    if not isinstance(stage, dict) or set(stage) != {"outcome", "detail"}:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " kernel stage is malformed")
    if stage["outcome"] not in _OUTCOMES:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " kernel outcome is unknown")
    if not isinstance(stage["detail"], str) or not stage["detail"]:
        raise SymmetryPrimaryLocalValidityRejected(
            label + " kernel detail is absent")


def _validate_binding(actual, raw, label):
    if actual != _byte_binding(raw):
        raise SymmetryPrimaryLocalValidityRejected(
            label + " kernel byte binding changed")


def _validate_authority_flags(kernel):
    for field in (
            "unknown_coordinates_selected", "solver_invoked",
            "heuristic_pruning_used", "solution_family_exhaustion_computed",
            "equivalence_computed", "global_quotient_computed",
            "category_identity_computed", "writer_invoked"):
        if kernel[field] is not False:
            raise SymmetryPrimaryLocalValidityRejected(
                "subject-bound kernel crossed authority at " + field)


def validate_fusion_kernel(
        kernel, *, subject_reference, subject_raw,
        runtime_reference, runtime_raw,
        implementation_reference, implementation_raw):
    """Validate one F kernel against every exact byte input it claims."""
    subject = _exact_spec(
        subject_reference, subject_raw, "F subject", require_empty_r=True)
    _reference_matches_raw(
        runtime_reference, runtime_raw, "F runtime attestation")
    _reference_matches_raw(
        implementation_reference, implementation_raw,
        "F implementation snapshot")
    _validate_schema(kernel, F_KERNEL_SCHEMA)
    if kernel["scope"] != F_KERNEL_SCOPE:
        raise SymmetryPrimaryLocalValidityRejected("F kernel scope changed")
    _validate_binding(kernel["subject_binding"], subject_raw, "F subject")
    _validate_binding(kernel["runtime_binding"], runtime_raw, "F runtime")
    _validate_binding(
        kernel["implementation_binding"], implementation_raw,
        "F implementation")
    _validate_authority_flags(kernel)
    _validate_stage(kernel["contract"], "F contract")
    if kernel["contract"]["outcome"] != "PROVED":
        if (
                kernel["fusion"] is not None or
                kernel["fusion_predicate_evaluated"] is not False or
                kernel["outcome"] != kernel["contract"]["outcome"]):
            raise SymmetryPrimaryLocalValidityRejected(
                "F kernel continued after contract failure")
        return kernel
    if kernel["indexing"] != subject.get("indexing"):
        raise SymmetryPrimaryLocalValidityRejected(
            "F kernel indexing differs from its exact subject")
    if (
            kernel["fusion"] is None or
            kernel["fusion_predicate_evaluated"] is not True):
        raise SymmetryPrimaryLocalValidityRejected(
            "F kernel omitted its fusion predicate")
    _validate_stage(kernel["fusion"], "F fusion")
    if kernel["outcome"] != kernel["fusion"]["outcome"]:
        raise SymmetryPrimaryLocalValidityRejected(
            "F outcome differs from its fusion predicate")
    return kernel


def validate_braided_kernel(
        kernel, *, parent_reference, parent_raw,
        child_reference, child_raw,
        parent_receipt_reference, parent_receipt_raw,
        parent_kernel_reference, parent_kernel_raw,
        runtime_reference, runtime_raw,
        implementation_reference, implementation_raw):
    """Validate one R kernel against its F parent and every exact byte input."""
    parent = _exact_spec(
        parent_reference, parent_raw, "R parent NF", require_empty_r=True)
    child = _exact_spec(child_reference, child_raw, "R child NFR")
    for reference, raw, label in (
            (parent_receipt_reference, parent_receipt_raw,
             "R parent receipt"),
            (parent_kernel_reference, parent_kernel_raw,
             "R parent F kernel"),
            (runtime_reference, runtime_raw, "R runtime attestation"),
            (implementation_reference, implementation_raw,
             "R implementation snapshot")):
        _reference_matches_raw(reference, raw, label)
    _validate_schema(kernel, R_KERNEL_SCHEMA)
    if kernel["scope"] != R_KERNEL_SCOPE:
        raise SymmetryPrimaryLocalValidityRejected("R kernel scope changed")
    for field, raw, label in (
            ("parent_nf_binding", parent_raw, "R parent NF"),
            ("child_nfr_binding", child_raw, "R child NFR"),
            ("parent_receipt_binding", parent_receipt_raw,
             "R parent receipt"),
            ("parent_f_kernel_binding", parent_kernel_raw,
             "R parent F kernel"),
            ("runtime_binding", runtime_raw, "R runtime"),
            ("implementation_binding", implementation_raw,
             "R implementation")):
        _validate_binding(kernel[field], raw, label)
    _validate_authority_flags(kernel)
    if (
            kernel["fusion_validity_recomputed"] is not False or
            kernel["pentagon_replayed"] is not False):
        raise SymmetryPrimaryLocalValidityRejected(
            "R kernel replayed its proved fusion parent")
    _validate_stage(kernel["contract"], "R contract")
    if kernel["contract"]["outcome"] != "PROVED":
        if (
                kernel["parent_binding"] is not None or
                kernel["braided"] is not None or
                kernel["parent_fusion_receipt_consumed"] is not False or
                kernel["parent_fusion_kernel_consumed"] is not False or
                kernel["braided_child_predicate_evaluated"] is not False or
                kernel["outcome"] != kernel["contract"]["outcome"]):
            raise SymmetryPrimaryLocalValidityRejected(
                "R kernel continued after contract failure")
        return kernel
    if (
            kernel["parent_binding"] is None or
            kernel["parent_fusion_receipt_consumed"] is not True or
            kernel["parent_fusion_kernel_consumed"] is not True):
        raise SymmetryPrimaryLocalValidityRejected(
            "R kernel omitted its exact typed F parent")
    _validate_stage(kernel["parent_binding"], "R parent binding")
    if kernel["parent_binding"]["outcome"] != "PROVED":
        if (
                kernel["braided"] is not None or
                kernel["braided_child_predicate_evaluated"] is not False or
                kernel["outcome"] != kernel["parent_binding"]["outcome"]):
            raise SymmetryPrimaryLocalValidityRejected(
                "R kernel continued after parent-binding failure")
        return kernel
    if kernel["indexing"] != parent.get("indexing") or kernel[
            "indexing"] != child.get("indexing"):
        raise SymmetryPrimaryLocalValidityRejected(
            "R kernel indexing differs from its exact parent or child")
    if (
            kernel["braided"] is None or
            kernel["braided_child_predicate_evaluated"] is not True):
        raise SymmetryPrimaryLocalValidityRejected(
            "R kernel omitted its braided-child predicate")
    _validate_stage(kernel["braided"], "R braided")
    if kernel["outcome"] != kernel["braided"]["outcome"]:
        raise SymmetryPrimaryLocalValidityRejected(
            "R outcome differs from its braided predicate")
    return kernel


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel, schema, prefix):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        prefix + _sha256(raw), schema, raw), raw


def _run_kernel(
        mode, input_files, runtime, implementation_raw, *,
        implementation_snapshot, environment):
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise SymmetryPrimaryLocalValidityUnavailable(
            "the pinned exact subject-bound runtime is unavailable")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-symmetry-subject-bound-local-validity-") as temp:
        paths = {}
        for logical_name, raw in input_files.items():
            path = os.path.join(temp, logical_name)
            with open(path, "xb") as handle:
                handle.write(raw)
            paths[logical_name] = path
        runtime_path = os.path.join(temp, "runtime-attestation.json")
        with open(runtime_path, "xb") as handle:
            handle.write(CI.canonical_bytes(runtime))
        implementation_path = os.path.join(temp, "implementation.json")
        with open(implementation_path, "xb") as handle:
            handle.write(implementation_raw)
        output_path = os.path.join(temp, "kernel.json")
        snapshot_root = os.path.join(temp, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        driver = os.path.join(
            snapshot_root,
            "scientific_symmetry_primary_subject_bound_local_validity_"
            "driver.jl")
        if mode == "F":
            arguments = [
                "F", paths["subject.spec.json"], runtime_path,
                implementation_path, output_path,
            ]
        elif mode == "R":
            arguments = [
                "R", paths["parent.spec.json"], paths["child.spec.json"],
                paths["parent-receipt.json"], paths["parent-f-kernel.json"],
                runtime_path, implementation_path, output_path,
            ]
        else:
            raise SymmetryPrimaryLocalValidityRejected(
                "unknown subject-bound local-validity mode")
        try:
            completed = subprocess.run(
                [
                    julia,
                    "--startup-file=no",
                    "--history-file=no",
                    "--project=" + project,
                    driver,
                    *arguments,
                ],
                cwd=_REPO,
                env=environment,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=(
                    None if environment.get(
                        "AUTOTQFT_REPLAY_DEBUG", "0") == "1"
                    else subprocess.DEVNULL),
            )
        except OSError as exc:
            raise SymmetryPrimaryLocalValidityUnavailable(
                "the exact subject-bound process could not start") from exc
        if completed.returncode != 0 or not os.path.isfile(output_path):
            raise SymmetryPrimaryLocalValidityUnavailable(
                "the exact subject-bound process did not emit a result")
        raw = open(output_path, "rb").read()
        try:
            return CI.loads_exact_json(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise SymmetryPrimaryLocalValidityUnavailable(
                "the exact subject-bound result was not exact JSON") from exc


def _put_artifact(store, reference, raw):
    _reference_matches_raw(reference, raw, "local-validity artifact")
    artifact_id = reference["artifact_id"]
    prior = store.get(artifact_id)
    if prior is not None and prior != raw:
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity artifact identity collision has unequal bytes")
    store[artifact_id] = raw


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
            raise SymmetryPrimaryLocalValidityRejected(
                "receipt has an unequal artifact-reference collision")
        unique[artifact_id] = reference
    return tuple(unique.values())


def _one_typed_kernel_reference(receipt, schema):
    references = []
    allowed_kernel_schemas = {schema}
    if schema == R_KERNEL_SCHEMA:
        # The first R predicate must also carry its consumed typed F parent.
        allowed_kernel_schemas.add(F_KERNEL_SCHEMA)
    for row in receipt["body"]["execution_trace"]:
        foreign_kernels = [
            reference for reference in row["evidence_artifacts"]
            if "kernel@" in reference["artifact_schema"] and
            reference["artifact_schema"] not in allowed_kernel_schemas]
        if foreign_kernels:
            raise SymmetryPrimaryLocalValidityRejected(
                "local-validity predicate mixed typed kernel schemas")
        matches = [
            reference for reference in row["evidence_artifacts"]
            if reference["artifact_schema"] == schema]
        if len(matches) != 1:
            raise SymmetryPrimaryLocalValidityRejected(
                "every local-validity predicate must cite one typed kernel")
        references.append(matches[0])
    if not references or any(
            reference != references[0] for reference in references[1:]):
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity predicates cite different typed kernels")
    return references[0]


def validate_fusion_receipt_evidence(
        receipt, *, subject_reference, runtime_reference,
        implementation_reference, kernel_reference):
    """Lock the generic F envelope to its one exact typed-kernel evidence set."""
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound F receipt is invalid") from exc
    body = receipt["body"]
    if (
            body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["subject"] != subject_reference or
            body["proposition_profile"] != F_PROPOSITION_PROFILE or
            body["verification_route_profile"] !=
                F_VERIFICATION_ROUTE_PROFILE or
            body["runtime_contract"] != runtime_reference or
            body["implementation"] != implementation_reference or
            body["parent_receipt_ids"] != [] or
            body["predicate_plan"] != [
                _copy_exact(row) for row in _F_PLAN]):
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound primary F receipt changed scope or inputs")
    if _one_typed_kernel_reference(
            receipt, F_KERNEL_SCHEMA) != kernel_reference:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound F receipt names another typed kernel")
    expected = [sorted(
        [
            subject_reference, runtime_reference,
            implementation_reference, kernel_reference,
        ],
        key=lambda item: item["artifact_id"])]
    if len(body["execution_trace"]) == 2:
        expected.append([kernel_reference])
    if [row["evidence_artifacts"] for row in body[
            "execution_trace"]] != expected:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound F receipt changed an exact predicate evidence set")
    return receipt


def validate_braided_receipt_evidence(
        receipt, *, child_reference, parent_receipt_id,
        parent_reference, parent_receipt_reference,
        parent_kernel_reference, runtime_reference,
        implementation_reference, kernel_reference):
    """Lock the generic R envelope to its exact typed child/parent evidence."""
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R receipt is invalid") from exc
    body = receipt["body"]
    if (
            body["verifier_role"] != "dependent_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["subject"] != child_reference or
            body["proposition_profile"] != R_PROPOSITION_PROFILE or
            body["verification_route_profile"] !=
                R_VERIFICATION_ROUTE_PROFILE or
            body["runtime_contract"] != runtime_reference or
            body["implementation"] != implementation_reference or
            body["parent_receipt_ids"] != [parent_receipt_id] or
            body["fresh_process"] is not True or
            body["predicate_plan"] != [
                _copy_exact(row) for row in _R_PLAN] or
            any(row["cost_class"] == "C4_global_coherence"
                for row in body["predicate_plan"])):
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R receipt changed scope, inputs, or plan")
    if _one_typed_kernel_reference(
            receipt, R_KERNEL_SCHEMA) != kernel_reference:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R receipt names another typed kernel")
    expected = [sorted(
        [
            parent_reference, child_reference,
            parent_receipt_reference, parent_kernel_reference,
            runtime_reference, implementation_reference,
            kernel_reference,
        ],
        key=lambda item: item["artifact_id"])]
    if len(body["execution_trace"]) >= 2:
        expected.append([kernel_reference])
    if len(body["execution_trace"]) == 3:
        expected.append([kernel_reference])
    if [row["evidence_artifacts"] for row in body[
            "execution_trace"]] != expected:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R receipt changed an exact predicate evidence set")
    return receipt


class SymmetryPrimaryLocalValidityExecution:
    """Process-local exact receipt plus its complete evidence closure."""

    __slots__ = ("_phase", "_receipt_raw", "_artifact_bytes")

    def __init__(self, phase, receipt_raw, artifact_bytes, *, _token=None):
        if _token is not _CAPABILITY_TOKEN:
            raise TypeError(
                "local-validity executions can only be minted by the executor")
        if phase not in {"F", "R"}:
            raise SymmetryPrimaryLocalValidityRejected(
                "local-validity execution phase is invalid")
        self._phase = phase
        self._receipt_raw = receipt_raw
        self._artifact_bytes = artifact_bytes

    def __reduce__(self):
        raise TypeError("subject-bound local-validity executions are process-local")

    def __reduce_ex__(self, _protocol):
        raise TypeError("subject-bound local-validity executions are process-local")

    def __copy__(self):
        raise TypeError("subject-bound local-validity executions cannot be copied")

    def __deepcopy__(self, _memo):
        raise TypeError("subject-bound local-validity executions cannot be copied")

    @property
    def phase(self):
        return self._phase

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
            raise SymmetryPrimaryLocalValidityRejected(
                "artifact is outside this local-validity execution") from exc


def _validate_fusion_execution(execution, *, require_positive=True):
    if (
            not isinstance(execution, SymmetryPrimaryLocalValidityExecution) or
            execution.phase != "F"):
        raise SymmetryPrimaryLocalValidityRejected(
            "R child requires a process-local subject-bound F execution")
    receipt = execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound F receipt is invalid") from exc
    body = receipt["body"]
    if (
            body["verifier_role"] != "primary_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["proposition_profile"] != F_PROPOSITION_PROFILE or
            body["verification_route_profile"] !=
                F_VERIFICATION_ROUTE_PROFILE or
            body["parent_receipt_ids"] != []):
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound primary F receipt changed scope")
    if require_positive and body["outcome"] != "PROVED":
        raise SymmetryPrimaryLocalValidityRejected(
            "R child requires one positive subject-bound primary F receipt")
    if body["predicate_plan"] != [
            _copy_exact(row) for row in _F_PLAN]:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound F predicate plan changed")
    receipt_reference = CONTRACT.document_reference(receipt)
    receipt_raw = execution.artifact_bytes(receipt["receipt_id"])
    _reference_matches_raw(
        receipt_reference, receipt_raw, "subject-bound F receipt")
    for reference in _receipt_references(receipt):
        raw = execution.artifact_bytes(reference["artifact_id"])
        _reference_matches_raw(
            reference, raw, "subject-bound F receipt evidence")
    subject_reference = body["subject"]
    subject_raw = execution.artifact_bytes(subject_reference["artifact_id"])
    _exact_spec(
        subject_reference, subject_raw, "subject-bound F parent",
        require_empty_r=True)
    runtime_reference = body["runtime_contract"]
    runtime_raw = execution.artifact_bytes(runtime_reference["artifact_id"])
    implementation_reference = body["implementation"]
    implementation_raw = execution.artifact_bytes(
        implementation_reference["artifact_id"])
    kernel_reference = _one_typed_kernel_reference(
        receipt, F_KERNEL_SCHEMA)
    kernel_raw = execution.artifact_bytes(kernel_reference["artifact_id"])
    validate_fusion_receipt_evidence(
        receipt,
        subject_reference=subject_reference,
        runtime_reference=runtime_reference,
        implementation_reference=implementation_reference,
        kernel_reference=kernel_reference)
    try:
        kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound F kernel is not exact JSON") from exc
    validate_fusion_kernel(
        kernel,
        subject_reference=subject_reference,
        subject_raw=subject_raw,
        runtime_reference=runtime_reference,
        runtime_raw=runtime_raw,
        implementation_reference=implementation_reference,
        implementation_raw=implementation_raw)
    _validate_environment_evidence(receipt, execution)
    return {
        "receipt": receipt,
        "receipt_reference": receipt_reference,
        "receipt_raw": receipt_raw,
        "subject_reference": subject_reference,
        "subject_raw": subject_raw,
        "kernel": kernel,
        "kernel_reference": kernel_reference,
        "kernel_raw": kernel_raw,
    }


def _validate_environment_evidence(receipt, execution):
    body = receipt["body"]
    expected_context = ({
        F_VERIFICATION_ROUTE_PROFILE:
            "single_closed_presentation_primary_process",
        R_VERIFICATION_ROUTE_PROFILE:
            "braided_child_from_fusion_parent_process",
    }).get(body["verification_route_profile"])
    if expected_context is None:
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity route has no exact runtime context")
    runtime_reference = body["runtime_contract"]
    runtime_raw = execution.artifact_bytes(runtime_reference["artifact_id"])
    try:
        runtime = CI.loads_exact_json(runtime_raw.decode("utf-8"))
        if CI.canonical_bytes(runtime) != runtime_raw:
            raise ValueError("runtime bytes are not canonical")
        RUNTIME.validate_recorded(runtime, repo=_REPO)
    except (UnicodeDecodeError, ValueError, jsonschema.ValidationError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity runtime evidence is invalid") from exc
    if runtime["observation_context"] != expected_context:
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity runtime observation context changed")

    implementation_reference = body["implementation"]
    implementation_raw = execution.artifact_bytes(
        implementation_reference["artifact_id"])
    try:
        implementation = CI.loads_exact_json(
            implementation_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity implementation is not exact JSON") from exc
    if (
            CI.canonical_bytes(implementation) != implementation_raw or
            not isinstance(implementation, dict) or
            set(implementation) != {
                "schema", "canonicalizer", "digest_algorithm",
                "implementation_id", "body"} or
            implementation["schema"] != IMPLEMENTATION_SCHEMA or
            implementation["canonicalizer"] !=
                "autotqft-exact-json@v1" or
            implementation["digest_algorithm"] != "sha256" or
            implementation["implementation_id"] !=
                implementation_reference["artifact_id"]):
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity implementation envelope changed")
    implementation_body = implementation["body"]
    expected_id = (
        "symmetry-subject-bound-local-validity-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-symmetry-subject-bound-local-validity-"
            "implementation@v1",
            implementation_body,
        ])))
    rows = implementation_body.get("components") \
        if isinstance(implementation_body, dict) else None
    fixed_implementation = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "exact-subject-bound-symmetry-primary-f-then-r-local-validity@v1"),
        "f_subject_sha256_and_byte_count_emitted": True,
        "r_parent_nf_sha256_and_byte_count_emitted": True,
        "r_child_nfr_sha256_and_byte_count_emitted": True,
        "r_parent_receipt_sha256_and_byte_count_emitted": True,
        "runtime_and_implementation_sha256_and_byte_count_emitted": True,
        "positive_f_typed_kernel_required_by_r": True,
        "fusion_validity_recomputed_by_r": False,
        "pentagon_replayed_by_r": False,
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
    if (
            implementation["implementation_id"] != expected_id or
            not isinstance(rows, list) or
            {key: value for key, value in implementation_body.items()
             if key != "components"} != fixed_implementation or
            [row.get("logical_name") for row in rows] !=
                sorted(_COMPONENT_FILES) or
            any(not isinstance(row, dict) or set(row) != {
                "logical_name", "artifact"} for row in rows) or
            sorted(
                [row["artifact"] for row in rows],
                key=lambda item: item["artifact_id"]) !=
                body["component_closure"]):
        raise SymmetryPrimaryLocalValidityRejected(
            "local-validity implementation closure changed")
    for row in rows:
        raw = execution.artifact_bytes(row["artifact"]["artifact_id"])
        _reference_matches_raw(
            row["artifact"], raw,
            "local-validity implementation component")


def execute_fusion_parent(subject_reference, subject_raw, *, environment=None):
    """Check one exact N/F symmetry subject and mint typed F evidence."""
    _exact_spec(
        subject_reference, subject_raw, "symmetry-primary F subject",
        require_empty_r=True)
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    clean = _scrubbed_environment(environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            clean,
            observation_context="single_closed_presentation_primary_process",
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityUnavailable(
            "the pinned exact subject-bound F runtime could not be attested") \
            from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        "F", {"subject.spec.json": subject_raw}, runtime,
        implementation_raw,
        implementation_snapshot=implementation_snapshot,
        environment=clean)
    validate_fusion_kernel(
        kernel,
        subject_reference=subject_reference,
        subject_raw=subject_raw,
        runtime_reference=runtime_reference,
        runtime_raw=runtime_raw,
        implementation_reference=implementation_reference,
        implementation_raw=implementation_raw)
    kernel_reference, kernel_raw = _kernel_reference(
        kernel,
        F_KERNEL_SCHEMA,
        "symmetry-subject-bound-f-kernel-sha256-")
    plan = [_copy_exact(row) for row in _F_PLAN]
    trace = [{
        "predicate_id": "contract",
        "outcome": kernel["contract"]["outcome"],
        "evidence_artifacts": sorted(
            [
                subject_reference, runtime_reference,
                implementation_reference, kernel_reference,
            ],
            key=lambda item: item["artifact_id"]),
    }]
    if kernel["contract"]["outcome"] == "PROVED":
        trace.append({
            "predicate_id": "fusion_coherence",
            "outcome": kernel["fusion"]["outcome"],
            "evidence_artifacts": [kernel_reference],
        })
    receipt = CONTRACT.build_primary_object_receipt(
        subject=subject_reference,
        proposition_profile=F_PROPOSITION_PROFILE,
        verification_route_profile=F_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        predicate_plan=plan,
        execution_trace=trace,
        outcome=kernel["outcome"])

    artifacts = {}
    _put_artifact(artifacts, subject_reference, subject_raw)
    _put_artifact(artifacts, runtime_reference, runtime_raw)
    _put_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"],
            implementation_snapshot[row["logical_name"]])
    _put_artifact(artifacts, kernel_reference, kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    _put_artifact(
        artifacts, CONTRACT.document_reference(receipt), receipt_raw)
    execution = SymmetryPrimaryLocalValidityExecution(
        "F", receipt_raw, artifacts, _token=_CAPABILITY_TOKEN)
    if receipt["body"]["outcome"] == "PROVED":
        _validate_fusion_execution(execution)
    return execution


def execute_braided_child(
        parent_execution, child_reference, child_raw, *, environment=None):
    """Consume typed F evidence and check only one exact R child."""
    parent = _validate_fusion_execution(parent_execution)
    _exact_spec(child_reference, child_raw, "symmetry-primary R child")
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    clean = _scrubbed_environment(environment, implementation_snapshot)
    try:
        runtime = RUNTIME.observe(
            clean,
            observation_context="braided_child_from_fusion_parent_process",
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityUnavailable(
            "the pinned exact subject-bound R runtime could not be attested") \
            from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        "R",
        {
            "parent.spec.json": parent["subject_raw"],
            "child.spec.json": child_raw,
            "parent-receipt.json": parent["receipt_raw"],
            "parent-f-kernel.json": parent["kernel_raw"],
        },
        runtime,
        implementation_raw,
        implementation_snapshot=implementation_snapshot,
        environment=clean)
    validate_braided_kernel(
        kernel,
        parent_reference=parent["subject_reference"],
        parent_raw=parent["subject_raw"],
        child_reference=child_reference,
        child_raw=child_raw,
        parent_receipt_reference=parent["receipt_reference"],
        parent_receipt_raw=parent["receipt_raw"],
        parent_kernel_reference=parent["kernel_reference"],
        parent_kernel_raw=parent["kernel_raw"],
        runtime_reference=runtime_reference,
        runtime_raw=runtime_raw,
        implementation_reference=implementation_reference,
        implementation_raw=implementation_raw)
    kernel_reference, kernel_raw = _kernel_reference(
        kernel,
        R_KERNEL_SCHEMA,
        "symmetry-subject-bound-r-kernel-sha256-")
    plan = [_copy_exact(row) for row in _R_PLAN]
    trace = [{
        "predicate_id": "parent_receipt_contract",
        "outcome": kernel["contract"]["outcome"],
        "evidence_artifacts": sorted(
            [
                parent["subject_reference"], child_reference,
                parent["receipt_reference"], parent["kernel_reference"],
                runtime_reference, implementation_reference,
                kernel_reference,
            ],
            key=lambda item: item["artifact_id"]),
    }]
    if kernel["contract"]["outcome"] == "PROVED":
        trace.append({
            "predicate_id": "parent_nf_binding",
            "outcome": kernel["parent_binding"]["outcome"],
            "evidence_artifacts": [kernel_reference],
        })
    if (
            kernel["parent_binding"] is not None and
            kernel["parent_binding"]["outcome"] == "PROVED"):
        trace.append({
            "predicate_id": "braided_coherence",
            "outcome": kernel["braided"]["outcome"],
            "evidence_artifacts": [kernel_reference],
        })
    receipt = CONTRACT.build_dependent_object_receipt(
        subject=child_reference,
        proposition_profile=R_PROPOSITION_PROFILE,
        verification_route_profile=R_VERIFICATION_ROUTE_PROFILE,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        parent_receipt_ids=[parent["receipt"]["receipt_id"]],
        predicate_plan=plan,
        execution_trace=trace,
        outcome=kernel["outcome"],
        fresh_process=True)

    artifacts = {}
    for artifact_id in parent_execution.artifact_ids:
        raw = parent_execution.artifact_bytes(artifact_id)
        reference = next(
            (item for item in _receipt_references(parent["receipt"])
             if item["artifact_id"] == artifact_id),
            None)
        if artifact_id == parent["receipt"]["receipt_id"]:
            reference = parent["receipt_reference"]
        if reference is None:
            # The parent execution deliberately contains only its receipt and
            # exact closure, so an unreferenced artifact is a contract breach.
            raise SymmetryPrimaryLocalValidityRejected(
                "subject-bound F execution contains an unreferenced artifact")
        _put_artifact(artifacts, reference, raw)
    _put_artifact(artifacts, child_reference, child_raw)
    _put_artifact(artifacts, runtime_reference, runtime_raw)
    _put_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        _put_artifact(
            artifacts, row["artifact"],
            implementation_snapshot[row["logical_name"]])
    _put_artifact(artifacts, kernel_reference, kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    _put_artifact(
        artifacts, CONTRACT.document_reference(receipt), receipt_raw)
    return SymmetryPrimaryLocalValidityExecution(
        "R", receipt_raw, artifacts, _token=_CAPABILITY_TOKEN)


def typed_kernel(execution):
    """Resolve and validate the typed kernel carried by one execution."""
    if not isinstance(execution, SymmetryPrimaryLocalValidityExecution):
        raise SymmetryPrimaryLocalValidityRejected(
            "typed-kernel resolution requires a local execution")
    receipt = execution.receipt
    schema = F_KERNEL_SCHEMA if execution.phase == "F" else R_KERNEL_SCHEMA
    reference = _one_typed_kernel_reference(receipt, schema)
    raw = execution.artifact_bytes(reference["artifact_id"])
    _reference_matches_raw(reference, raw, "typed local-validity kernel")
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "typed local-validity kernel is not exact JSON") from exc


def validate_execution(execution):
    """Validate a complete F or R execution closure and return its evidence."""
    if not isinstance(execution, SymmetryPrimaryLocalValidityExecution):
        raise SymmetryPrimaryLocalValidityRejected(
            "execution validation requires a local capability")
    if execution.phase == "F":
        return _validate_fusion_execution(
            execution, require_positive=False)

    receipt = execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (TypeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R receipt is invalid") from exc
    body = receipt["body"]
    if (
            body["verifier_role"] != "dependent_exact" or
            body["verification_scope"] != "one_closed_presentation" or
            body["proposition_profile"] != R_PROPOSITION_PROFILE or
            body["verification_route_profile"] !=
                R_VERIFICATION_ROUTE_PROFILE or
            len(body["parent_receipt_ids"]) != 1 or
            body["fresh_process"] is not True or
            body["predicate_plan"] != [
                _copy_exact(row) for row in _R_PLAN] or
            any(row["cost_class"] == "C4_global_coherence"
                for row in body["predicate_plan"])):
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R receipt changed scope, parent count, or plan")
    receipt_reference = CONTRACT.document_reference(receipt)
    receipt_raw = execution.artifact_bytes(receipt["receipt_id"])
    _reference_matches_raw(
        receipt_reference, receipt_raw, "subject-bound R receipt")
    for reference in _receipt_references(receipt):
        raw = execution.artifact_bytes(reference["artifact_id"])
        _reference_matches_raw(
            reference, raw, "subject-bound R receipt evidence")
    _validate_environment_evidence(receipt, execution)

    child_reference = body["subject"]
    child_raw = execution.artifact_bytes(child_reference["artifact_id"])
    _exact_spec(child_reference, child_raw, "subject-bound R child")
    parent_receipt_id = body["parent_receipt_ids"][0]
    parent_receipt_raw = execution.artifact_bytes(parent_receipt_id)
    try:
        parent_receipt = CONTRACT.loads_exact_document(parent_receipt_raw)
    except (TypeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R parent receipt is invalid") from exc
    if (
            parent_receipt["receipt_id"] != parent_receipt_id or
            parent_receipt["body"]["verifier_role"] != "primary_exact" or
            parent_receipt["body"]["proposition_profile"] !=
                F_PROPOSITION_PROFILE or
            parent_receipt["body"]["verification_route_profile"] !=
                F_VERIFICATION_ROUTE_PROFILE or
            parent_receipt["body"]["outcome"] != "PROVED" or
            parent_receipt["body"]["predicate_plan"] != [
                _copy_exact(row) for row in _F_PLAN]):
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R execution names the wrong F parent receipt")
    parent_receipt_reference = CONTRACT.document_reference(parent_receipt)
    _reference_matches_raw(
        parent_receipt_reference, parent_receipt_raw,
        "subject-bound R parent receipt")
    parent_reference = parent_receipt["body"]["subject"]
    parent_raw = execution.artifact_bytes(parent_reference["artifact_id"])
    _exact_spec(
        parent_reference, parent_raw, "subject-bound R parent NF",
        require_empty_r=True)
    parent_kernel_reference = _one_typed_kernel_reference(
        parent_receipt, F_KERNEL_SCHEMA)
    parent_kernel_raw = execution.artifact_bytes(
        parent_kernel_reference["artifact_id"])
    try:
        parent_kernel = CI.loads_exact_json(
            parent_kernel_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R parent F kernel is not exact JSON") from exc
    parent_runtime_reference = parent_receipt["body"]["runtime_contract"]
    parent_runtime_raw = execution.artifact_bytes(
        parent_runtime_reference["artifact_id"])
    parent_implementation_reference = parent_receipt["body"][
        "implementation"]
    parent_implementation_raw = execution.artifact_bytes(
        parent_implementation_reference["artifact_id"])
    validate_fusion_receipt_evidence(
        parent_receipt,
        subject_reference=parent_reference,
        runtime_reference=parent_runtime_reference,
        implementation_reference=parent_implementation_reference,
        kernel_reference=parent_kernel_reference)
    _validate_environment_evidence(parent_receipt, execution)
    validate_fusion_kernel(
        parent_kernel,
        subject_reference=parent_reference,
        subject_raw=parent_raw,
        runtime_reference=parent_runtime_reference,
        runtime_raw=parent_runtime_raw,
        implementation_reference=parent_implementation_reference,
        implementation_raw=parent_implementation_raw)

    kernel_reference = _one_typed_kernel_reference(
        receipt, R_KERNEL_SCHEMA)
    kernel_raw = execution.artifact_bytes(kernel_reference["artifact_id"])
    runtime_reference = body["runtime_contract"]
    runtime_raw = execution.artifact_bytes(runtime_reference["artifact_id"])
    implementation_reference = body["implementation"]
    implementation_raw = execution.artifact_bytes(
        implementation_reference["artifact_id"])
    validate_braided_receipt_evidence(
        receipt,
        child_reference=child_reference,
        parent_receipt_id=parent_receipt_id,
        parent_reference=parent_reference,
        parent_receipt_reference=parent_receipt_reference,
        parent_kernel_reference=parent_kernel_reference,
        runtime_reference=runtime_reference,
        implementation_reference=implementation_reference,
        kernel_reference=kernel_reference)
    try:
        kernel = CI.loads_exact_json(kernel_raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise SymmetryPrimaryLocalValidityRejected(
            "subject-bound R kernel is not exact JSON") from exc
    validate_braided_kernel(
        kernel,
        parent_reference=parent_reference,
        parent_raw=parent_raw,
        child_reference=child_reference,
        child_raw=child_raw,
        parent_receipt_reference=parent_receipt_reference,
        parent_receipt_raw=parent_receipt_raw,
        parent_kernel_reference=parent_kernel_reference,
        parent_kernel_raw=parent_kernel_raw,
        runtime_reference=runtime_reference,
        runtime_raw=runtime_raw,
        implementation_reference=implementation_reference,
        implementation_raw=implementation_raw)
    return {
        "receipt": receipt,
        "receipt_reference": receipt_reference,
        "receipt_raw": receipt_raw,
        "subject_reference": child_reference,
        "subject_raw": child_raw,
        "kernel": kernel,
        "kernel_reference": kernel_reference,
        "kernel_raw": kernel_raw,
        "parent_receipt": parent_receipt,
        "parent_receipt_reference": parent_receipt_reference,
        "parent_receipt_raw": parent_receipt_raw,
        "parent_reference": parent_reference,
        "parent_raw": parent_raw,
        "parent_kernel": parent_kernel,
        "parent_kernel_reference": parent_kernel_reference,
        "parent_kernel_raw": parent_kernel_raw,
    }
