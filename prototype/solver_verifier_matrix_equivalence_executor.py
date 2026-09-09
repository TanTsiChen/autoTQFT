"""Parent-receipt-consuming exact matrix C7 pair executor.

Two complete matrix presentations must first be members of one resolved
frozen parent family through positive local-validity receipts.  This executor
then reconstructs both exact presentations and runs the complete unit-fixing
based-ring relabelling/full-gauge decision without replaying endpoint
based-ring, pentagon, or hexagon predicates.  The result proves or disproves
one pair proposition only.  It carries no solution-family, quotient, category
identity, admission, writer, or product authority.

The historical standalone matrix path remains the full-verification
differential oracle.  Independent matrix assurance and stable general matrix
category identity remain separate later obligations.
"""

import functools
import hashlib
import os
import subprocess
import tempfile

import canonical_identity as CI
import candidate_equivalence as CANDIDATE_EQUIVALENCE
from autotqft.backends import exact_runtime as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR_CONTRACT


KERNEL_SCHEMA = "matrix-equivalence-pair@proposal-v3"
KERNEL_RULESET = (
    "equivalence@v2-candidate-pair-orbit-decision@proposal-v2")
KERNEL_SCOPE = (
    "one_frozen_candidate_one_frozen_reference_only_"
    "no_global_quotient_no_census_no_rule_release")

IMPLEMENTATION_SCHEMA = (
    "scientific-matrix-pair-equivalence-executor-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_matrix_pair_executor_no_release_no_admission_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_DRIVER = "prototype/jl/matrix_equivalence_parent_receipt_driver.jl"
_JULIA_SNAPSHOT_FILES = (
    _DRIVER,
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/GaugeClasses.jl",
    "prototype/jl/src/MatrixGaugeWitnessDualBasis.jl",
    "prototype/jl/src/MatrixEquivalence.jl",
    "prototype/jl/src/SparsePoly.jl",
    "prototype/jl/src/Presolve.jl",
    "prototype/jl/src/MSolveEngine.jl",
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
    "prototype/jl/src/Solve.jl",
)
_ADDITIONAL_COMPONENT_FILES = (
    "prototype/solver_verifier_matrix_equivalence_executor.py",
    "prototype/solver_verifier_equivalence_executor.py",
    "prototype/schemas/scientific_exact_presentation_pair_v1_candidate.schema.json",
    "prototype/solver_verifier_frozen_family.py",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/solver_verifier_contract.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/canonical_identity.py",
    "prototype/candidate_equivalence.py",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/discovery_campaign.py",
    "prototype/theory_boundary_registry.json",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
)
_COMPONENT_FILES = tuple(sorted(set(
    _JULIA_SNAPSHOT_FILES + _ADDITIONAL_COMPONENT_FILES)))

_TERMINAL_PROOFS = {
    "EQUIVALENT": {"EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"},
    "DISTINCT": {
        "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION",
    },
}
_OUTCOMES = set(_TERMINAL_PROOFS) | {
    "INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"}
_PAIR_PROPOSITIONS = {
    "fusion_category": (
        "exact-fusion-category-presentation-equivalence@v2-matrix-candidate"),
    "braided_fusion_category": (
        "exact-braided-fusion-category-presentation-equivalence@v2-matrix-candidate"),
}
RELATIVE_COEFFICIENT_HOME_EXPERIMENT = (
    "embedded_relative_candidate@v1")
_COEFFICIENT_HOME_EXPERIMENTS = {
    RELATIVE_COEFFICIENT_HOME_EXPERIMENT}
_COEFFICIENT_HOME_EVIDENCE_FIELDS = {
    "nondefault_coefficient_home_experiment",
    "coefficient_home_construction_requested",
    "coefficient_home_construction_observed",
    "default_coefficient_home_route_changed",
}
_INFER_COEFFICIENT_HOME_EXPERIMENT = object()


class MatrixPairEquivalenceRejected(ValueError):
    """A matrix pair dependency or exact kernel result was inconsistent."""


class MatrixPairEquivalenceUnavailable(RuntimeError):
    """The pinned exact matrix execution environment was unavailable."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _component_reference(relative, raw):
    logical_digest = _sha256(CI.canonical_bytes([
        "autotqft-matrix-pair-equivalence-component@v1",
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
        "matrix-pair-equivalence-component-sha256-" + logical_digest,
        artifact_schema, raw, media_type=media_type)


@functools.lru_cache(maxsize=1)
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
            "proved-parent-matrix-full-gauge-pair@v1"),
        "components": rows,
        "object_receipt_consumption": (
            "exact_positive_parent_dependencies_skip_repeated_c1_to_c5"),
        "pair_execution": (
            "exact_c0_pair_binding_then_complete_matrix_c7_decision"),
        "standalone_full_verification_oracle_retained": True,
        "independent_matrix_assurance_claimed": False,
        "global_quotient_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "matrix-pair-equivalence-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-matrix-pair-equivalence-implementation@v1", body])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": PAIR_CONTRACT.PAIR_CANONICALIZER,
        "digest_algorithm": PAIR_CONTRACT.PAIR_DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    component_closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda item: item["artifact_id"])
    return (
        document, raw, reference, component_closure, raw_by_file)


def _scientific_environment(implementation_snapshot):
    return CANDIDATE_EQUIVALENCE._scrubbed_environment(
        implementation_snapshot)


def _runtime_reference(attestation):
    raw = CI.canonical_bytes(attestation)
    return CONTRACT.artifact_reference(
        attestation["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return CONTRACT.artifact_reference(
        "matrix-pair-equivalence-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw), raw


def _expected_subject_binding(raw, role):
    return {
        "schema": "exact-input-byte-binding@proposal-v1",
        "role": role,
        "media_type": "application/json",
        "byte_count": len(raw),
        "digest_algorithm": "sha256",
        "sha256": _sha256(raw),
    }


def _expected_parent_evidence(pair):
    expected = PAIR_CONTRACT._expected_parent_evidence(pair)
    expected.update({
        "scientific_process_runtime_attested": True,
        "runtime_observation_context": (
            "candidate_equivalence_parent_receipt_process"),
    })
    return expected


def _coefficient_home_evidence(coefficient_home_experiment):
    if coefficient_home_experiment is None:
        return {}
    if coefficient_home_experiment not in _COEFFICIENT_HOME_EXPERIMENTS:
        raise MatrixPairEquivalenceRejected(
            "unsupported matrix coefficient-home experiment")
    return {
        "nondefault_coefficient_home_experiment": True,
        "coefficient_home_construction_requested":
            coefficient_home_experiment,
        "coefficient_home_construction_observed": "NOT_REACHED",
        "default_coefficient_home_route_changed": False,
    }


def _nonterminal_kernel(
        candidate_raw, reference_raw, profile, proof_kind, detail,
        *, coefficient_home_experiment=None):
    return {
        "schema": KERNEL_SCHEMA,
        "ruleset": KERNEL_RULESET,
        "claim_scope": KERNEL_SCOPE,
        "outcome": "INDETERMINATE",
        "categorical_profile": profile,
        "proof_kind": proof_kind,
        "detail": detail,
        "evidence": _coefficient_home_evidence(
            coefficient_home_experiment),
        "subjects": {
            "schema": "matrix-equivalence-subject-pair@proposal-v1",
            "candidate": _expected_subject_binding(
                candidate_raw, "candidate"),
            "reference": _expected_subject_binding(
                reference_raw, "reference"),
        },
    }


def _validate_kernel(
        kernel, pair, candidate_raw, reference_raw,
        *, coefficient_home_experiment=
        _INFER_COEFFICIENT_HOME_EXPERIMENT):
    required = {
        "schema", "ruleset", "claim_scope", "outcome",
        "categorical_profile", "proof_kind", "detail", "evidence",
        "subjects",
    }
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise MatrixPairEquivalenceRejected(
            "matrix pair kernel fields changed")
    profile = pair["body"]["categorical_profile"]
    if (
            kernel["schema"] != KERNEL_SCHEMA or
            kernel["ruleset"] != KERNEL_RULESET or
            kernel["claim_scope"] != KERNEL_SCOPE or
            kernel["categorical_profile"] != profile or
            kernel["outcome"] not in _OUTCOMES or
            not isinstance(kernel["proof_kind"], str) or
            not isinstance(kernel["detail"], str) or
            not isinstance(kernel["evidence"], dict)):
        raise MatrixPairEquivalenceRejected(
            "matrix pair kernel envelope changed")
    outcome = kernel["outcome"]
    proof = kernel["proof_kind"]
    if outcome in _TERMINAL_PROOFS:
        if proof not in _TERMINAL_PROOFS[outcome]:
            raise MatrixPairEquivalenceRejected(
                "terminal matrix pair lacks an exact proof")
    elif proof in set().union(*_TERMINAL_PROOFS.values()):
        raise MatrixPairEquivalenceRejected(
            "nonterminal matrix pair carries a terminal proof")
    subjects = kernel["subjects"]
    if (
            not isinstance(subjects, dict) or
            set(subjects) != {"schema", "candidate", "reference"} or
            subjects["schema"] !=
                "matrix-equivalence-subject-pair@proposal-v1" or
            subjects["candidate"] !=
                _expected_subject_binding(candidate_raw, "candidate") or
            subjects["reference"] !=
                _expected_subject_binding(reference_raw, "reference")):
        raise MatrixPairEquivalenceRejected(
            "matrix pair kernel subject binding changed")
    evidence = kernel["evidence"]
    present_experiment_fields = (
        _COEFFICIENT_HOME_EVIDENCE_FIELDS & set(evidence))
    if present_experiment_fields:
        if present_experiment_fields != _COEFFICIENT_HOME_EVIDENCE_FIELDS:
            raise MatrixPairEquivalenceRejected(
                "matrix coefficient-home experiment evidence is partial")
        requested = evidence[
            "coefficient_home_construction_requested"]
        if (
                requested not in _COEFFICIENT_HOME_EXPERIMENTS or
                evidence["nondefault_coefficient_home_experiment"] is not
                True or
                evidence["default_coefficient_home_route_changed"] is not
                False or
                evidence["coefficient_home_construction_observed"] not in {
                    requested, "QQ", "NOT_REACHED"}):
            raise MatrixPairEquivalenceRejected(
                "matrix coefficient-home experiment evidence changed")
        if (
                coefficient_home_experiment is None or
                (coefficient_home_experiment is not
                 _INFER_COEFFICIENT_HOME_EXPERIMENT and
                 requested != coefficient_home_experiment)):
            raise MatrixPairEquivalenceRejected(
                "matrix coefficient-home experiment request changed")
    elif coefficient_home_experiment not in (
            None, _INFER_COEFFICIENT_HOME_EXPERIMENT):
        raise MatrixPairEquivalenceRejected(
            "matrix coefficient-home experiment evidence is absent")
    expected_evidence = _expected_parent_evidence(pair)
    for key, value in expected_evidence.items():
        if evidence.get(key) != value:
            if proof in {
                    "IMPLEMENTATION_FAILURE", "RUNTIME_UNAVAILABLE",
                    "RUNTIME_FAILURE",
                    "MISSING_KERNEL_ARTIFACT"}:
                return kernel
            raise MatrixPairEquivalenceRejected(
                "matrix pair kernel did not bind its proved parents")
    return kernel


def _run_kernel(
        candidate_raw, reference_raw, profile, runtime_attestation,
        pair_raw, *, implementation_snapshot, environment,
        coefficient_home_experiment=None):
    _coefficient_home_evidence(coefficient_home_experiment)
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _nonterminal_kernel(
            candidate_raw, reference_raw, profile,
            "RUNTIME_UNAVAILABLE",
            "the pinned Julia matrix runtime is unavailable",
            coefficient_home_experiment=coefficient_home_experiment)
    missing = set(_JULIA_SNAPSHOT_FILES) - set(implementation_snapshot)
    if missing:
        raise MatrixPairEquivalenceRejected(
            "matrix pair Julia implementation snapshot is incomplete")
    with tempfile.TemporaryDirectory(
            prefix="autotqft-matrix-parent-pair-") as temporary:
        candidate_path = os.path.join(temporary, "candidate.spec.json")
        reference_path = os.path.join(temporary, "reference.spec.json")
        runtime_path = os.path.join(temporary, "runtime.json")
        pair_path = os.path.join(temporary, "proved-parent-pair.json")
        output_path = os.path.join(temporary, "kernel.json")
        for path, raw in (
                (candidate_path, candidate_raw),
                (reference_path, reference_raw),
                (runtime_path, CI.canonical_bytes(runtime_attestation)),
                (pair_path, pair_raw)):
            if not isinstance(raw, bytes):
                raise MatrixPairEquivalenceRejected(
                    "matrix pair kernel requires frozen exact bytes")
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
            snapshot_root,
            _DRIVER.removeprefix("prototype/jl/"))
        command = [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                driver,
                candidate_path,
                reference_path,
                profile,
                runtime_path,
                output_path,
                pair_path,
            ]
        if coefficient_home_experiment is not None:
            command.append(coefficient_home_experiment)
        completed = subprocess.run(
            command,
            cwd=temporary,
            env=environment,
            check=False,
            stdout=subprocess.DEVNULL,
            # The output-file protocol owns the scientific result.  Keep
            # stdout isolated, but let verdict-inert structured progress and
            # libSingular's native protocol reach the caller's transcript.
            stderr=None,
        )
        if completed.returncode != 0:
            return _nonterminal_kernel(
                candidate_raw, reference_raw, profile,
                "RUNTIME_FAILURE",
                "the exact matrix pair process did not complete",
                coefficient_home_experiment=coefficient_home_experiment)
        try:
            raw = open(output_path, "rb").read()
        except OSError:
            return _nonterminal_kernel(
                candidate_raw, reference_raw, profile,
                "MISSING_KERNEL_ARTIFACT",
                "the exact matrix pair process emitted no kernel",
                coefficient_home_experiment=coefficient_home_experiment)
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return _nonterminal_kernel(
            candidate_raw, reference_raw, profile,
            "IMPLEMENTATION_FAILURE",
            "the exact matrix pair process emitted invalid JSON",
            coefficient_home_experiment=coefficient_home_experiment)


def _receipt_outcome(kernel):
    if kernel["outcome"] == "EQUIVALENT":
        return "PROVED"
    if kernel["outcome"] == "DISTINCT":
        return "DISPROVED"
    if kernel["outcome"] == "UNSUPPORTED":
        return "UNSUPPORTED"
    return "UNRESOLVED"


def execute_exact_matrix_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile, *, environment=None,
        coefficient_home_experiment=None):
    """Execute one complete matrix C7 proposition over proved parents."""
    _coefficient_home_evidence(coefficient_home_experiment)
    pair = PAIR_CONTRACT.build_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile)
    pair_raw = CI.canonical_bytes(pair)
    ordered_ids = [
        row["subject"]["artifact_id"]
        for row in pair["body"]["members"]]
    candidate_raw = resolved_family.subject_bytes(ordered_ids[0])
    reference_raw = resolved_family.subject_bytes(ordered_ids[1])

    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = (
        _scientific_environment(implementation_snapshot)
        if environment is None else dict(environment))
    try:
        runtime_attestation = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "candidate_equivalence_parent_receipt_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise MatrixPairEquivalenceUnavailable(
            "the pinned exact matrix runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime_attestation)
    kernel = _run_kernel(
        candidate_raw, reference_raw, categorical_profile,
        runtime_attestation, pair_raw,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment,
        coefficient_home_experiment=coefficient_home_experiment)
    _validate_kernel(
        kernel, pair, candidate_raw, reference_raw,
        coefficient_home_experiment=coefficient_home_experiment)
    kernel_reference, kernel_raw = _kernel_reference(kernel)
    outcome = _receipt_outcome(kernel)

    family_reference = resolved_family.manifest_reference()
    parent_references = [
        row["parent_receipt"] for row in pair["body"]["members"]]
    pair_reference = CONTRACT.artifact_reference(
        pair["pair_id"], PAIR_CONTRACT.PAIR_SCHEMA, pair_raw)
    binding_evidence = sorted(
        [pair_reference, family_reference, *parent_references],
        key=lambda item: item["artifact_id"])
    predicate_plan = [
        {
            "predicate_id": "frozen_parent_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-frozen-pair-and-positive-parent-binding@v1"),
        },
        {
            "predicate_id": "exact_matrix_pair_equivalence",
            "cost_class": "C7_identity_equivalence",
            "depends_on": ["frozen_parent_binding"],
            "proposition": _PAIR_PROPOSITIONS[categorical_profile],
        },
    ]
    execution_trace = [
        {
            "predicate_id": "frozen_parent_binding",
            "outcome": "PROVED",
            "evidence_artifacts": binding_evidence,
        },
        {
            "predicate_id": "exact_matrix_pair_equivalence",
            "outcome": outcome,
            "evidence_artifacts": [kernel_reference],
        },
    ]
    parent_receipt_ids = sorted(
        row["parent_receipt_id"] for row in pair["body"]["members"])
    receipt = CONTRACT.build_equivalence_certificate_receipt(
        verification_scope="exact_presentation_pair",
        subject=pair_reference,
        proposition_profile=_PAIR_PROPOSITIONS[categorical_profile],
        verification_route_profile=(
            "exact-proved-parent-matrix-full-gauge-pair@v1"),
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=True)

    artifacts = {}
    PAIR_CONTRACT._add_artifact(artifacts, pair_reference, pair_raw)
    family_raw = CI.canonical_bytes(resolved_family.manifest_document())
    PAIR_CONTRACT._add_artifact(
        artifacts, family_reference, family_raw)
    for row in pair["body"]["members"]:
        subject_id = row["subject"]["artifact_id"]
        PAIR_CONTRACT._add_artifact(
            artifacts, row["subject"],
            resolved_family.subject_bytes(subject_id))
        parent = resolved_family.parent_receipt(subject_id)
        PAIR_CONTRACT._add_artifact(
            artifacts, row["parent_receipt"], CI.canonical_bytes(parent))
    PAIR_CONTRACT._add_artifact(
        artifacts, runtime_reference, runtime_raw)
    PAIR_CONTRACT._add_artifact(
        artifacts, implementation_reference, implementation_raw)
    for row in implementation["body"]["components"]:
        PAIR_CONTRACT._add_artifact(
            artifacts, row["artifact"],
            implementation_snapshot[row["logical_name"]])
    PAIR_CONTRACT._add_artifact(
        artifacts, kernel_reference, kernel_raw)
    receipt_raw = CI.canonical_bytes(receipt)
    PAIR_CONTRACT._add_artifact(
        artifacts, CONTRACT.document_reference(receipt), receipt_raw)
    return PAIR_CONTRACT.PairEquivalenceExecution(receipt_raw, artifacts)
