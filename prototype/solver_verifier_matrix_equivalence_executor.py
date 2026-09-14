"""Parent-receipt-consuming exact matrix C7 pair executor.

Two complete matrix presentations must first be members of one resolved
frozen parent family through positive local-validity receipts.  This executor
then reconstructs both exact presentations and runs the complete unit-fixing
based-ring relabelling/full-gauge decision without replaying endpoint
based-ring, pentagon, or hexagon predicates.  The result proves or disproves
one pair proposition only.  It carries no solution-family, quotient, category
identity, admission, writer, or product authority.

The standalone native matrix path remains the full-verification differential
oracle. This owner also replays the resulting witness or exclusion certificate
through the separate persisted native checker before a selected partition uses
it. Engine-separated replay is not implementation independence or a stable
general matrix category identity.
"""

import functools
import hashlib
import os
import subprocess
import tempfile

from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.verification.environment import scrub_source_blind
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
    "prototype/jl/src/ClosedScalar.jl",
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
    "prototype/autotqft/verification/receipt.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/autotqft/verification/environment.py",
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




@functools.lru_cache(maxsize=1)
def _implementation_snapshot():
    raw_by_file = {}
    rows = []
    for relative in _COMPONENT_FILES:
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": CONTRACT.source_component_reference(relative, raw, profile="matrix-pair-equivalence"),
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
    return PAIR_CONTRACT.pair_environment(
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
    return PAIR_CONTRACT.assemble_pair_evidence(
        resolved_family, pair,
        kernel_artifact=_kernel_reference(kernel),
        runtime=(runtime_reference, runtime_raw),
        implementation=(implementation, implementation_raw,
                        implementation_reference, component_closure,
                        implementation_snapshot),
        predicate_id="exact_matrix_pair_equivalence",
        proposition_profile=_PAIR_PROPOSITIONS[categorical_profile],
        verification_route_profile="exact-proved-parent-matrix-full-gauge-pair@v1",
        outcome=_receipt_outcome(kernel))


# Persisted C7 is a separate certificate check, not another decision algorithm.
PROVED_PARENT_REPLAY_SCHEMA = "matrix-equivalence-proved-parent-persisted-replay@proposal-v1"
_REPLAY_RULESET = "equivalence@v2-proved-parent-pair-persisted-replay@proposal-v1"
_REPLAY_SCOPE = (
    "one_serialized_candidate_pair_result_with_two_exact_positive_parents_"
    "proposal_replay_no_rule_release_no_admission_no_identity_"
    "no_global_quotient_no_census_no_writer_no_product")
_REPLAY_DRIVER = os.path.join(_HERE, "jl", "matrix_equivalence_replay_driver.jl")
_PARENT_PROFILES = {
    "fusion_category": {"fusion-category-validity@v1", "braided-fusion-category-validity@v1"},
    "braided_fusion_category": {"braided-fusion-category-validity@v1"},
}
_REPLAY_KINDS = {
    "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH": "DUAL_LABEL_BASIS_EXACT_MATRIX_GAUGE_WITNESS",
    "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION": "FRESH_EXHAUSTIVE_UNIT_FIXING_BASED_RING_EXCLUSION",
    "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION": "ALL_MAPS_EXACT_UNIT_IDEAL_ENGINE_FREE_REPLAY",
}


def _replay_binding(reference, role):
    return {"schema": "exact-input-byte-binding@proposal-v1", "role": role,
            "media_type": "application/json", "byte_count": reference["byte_count"],
            "digest_algorithm": "sha256", "sha256": reference["sha256"]}


def _checked_replay_binding(binding, role):
    if (not isinstance(binding, dict) or set(binding) != {
            "schema", "role", "media_type", "byte_count", "digest_algorithm", "sha256"} or
            binding["schema"] != "exact-input-byte-binding@proposal-v1" or
            binding["role"] != role or binding["media_type"] != "application/json" or
            binding["digest_algorithm"] != "sha256"):
        raise MatrixPairEquivalenceRejected("matrix replay changed an exact input binding")
    CONTRACT.validate_artifact_reference({
        "schema": CONTRACT.ARTIFACT_REFERENCE_SCHEMA,
        "artifact_id": "matrix-replay-" + role,
        "artifact_schema": "matrix-replay-input@v1",
        "media_type": binding["media_type"], "byte_count": binding["byte_count"],
        "sha256": binding["sha256"]})


def loads_matrix_presentation_artifact(raw, expected_schema):
    """Structural historical read; complete parent validity is a separate join."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix presentation requires exact bytes")
    document = CI.loads_source_json(raw, "matrix presentation", allow_float=True)
    if (expected_schema not in {"spec@v2", "spec@v3"} or not isinstance(document, dict) or
            document.get("schema") != expected_schema):
        raise MatrixPairEquivalenceRejected("matrix presentation changed its profile")
    return document


def loads_pair_result_artifact(raw):
    """Read recorded proposal bytes without promoting their declared result."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix pair result requires exact bytes")
    document = CI.loads_source_json(raw, "matrix pair result", allow_float=True)
    required = {"schema", "ruleset", "claim_scope", "outcome", "categorical_profile",
                "proof_kind", "detail", "evidence"}
    if (not isinstance(document, dict) or set(document) not in (required, required | {"subjects"}) or
            document["schema"] != KERNEL_SCHEMA or document["ruleset"] != KERNEL_RULESET or
            document["claim_scope"] != KERNEL_SCOPE or
            document["categorical_profile"] not in _PAIR_PROPOSITIONS or
            not isinstance(document["outcome"], str) or document["outcome"] not in _OUTCOMES or
            not isinstance(document["proof_kind"], str) or not isinstance(document["detail"], str) or
            not isinstance(document["evidence"], dict)):
        raise MatrixPairEquivalenceRejected("matrix pair result changed its exact envelope")
    if document["outcome"] in _TERMINAL_PROOFS and (
            document["proof_kind"] not in _TERMINAL_PROOFS[document["outcome"]] or "subjects" not in document):
        raise MatrixPairEquivalenceRejected("terminal matrix result lacks its proof or subjects")
    if "subjects" in document:
        subjects = document["subjects"]
        if (not isinstance(subjects, dict) or set(subjects) != {"schema", "candidate", "reference"} or
                subjects["schema"] != "matrix-equivalence-subject-pair@proposal-v1"):
            raise MatrixPairEquivalenceRejected("matrix result subject envelope changed")
        for role in ("candidate", "reference"):
            _checked_replay_binding(subjects[role], role)
    return document


def loads_proved_parent_replay_receipt_artifact(raw):
    """Check the complete recorded replay contract, not current source or a new run."""
    if not isinstance(raw, bytes):
        raise MatrixPairEquivalenceRejected("matrix replay receipt requires exact bytes")
    receipt = CI.loads_source_json(raw, "matrix replay receipt", allow_float=True)
    required = {"schema", "ruleset", "claim_scope", "replay_state", "detail", "proposal_terminal_replay_valid",
                "replayed_pair_outcome", "replayed_pair_proof_kind", "proof_replay", "bindings", "authority"}
    if (not isinstance(receipt, dict) or set(receipt) != required or
            receipt["schema"] != PROVED_PARENT_REPLAY_SCHEMA or receipt["ruleset"] != _REPLAY_RULESET or
            receipt["claim_scope"] != _REPLAY_SCOPE or receipt["replay_state"] != "EXACT_TERMINAL_REPLAY_VALID" or
            receipt["proposal_terminal_replay_valid"] is not True or not isinstance(receipt["detail"], str)):
        raise MatrixPairEquivalenceRejected("matrix replay has no complete terminal receipt")
    authority = receipt["authority"]
    if (not isinstance(authority, dict) or set(authority) != {
            "released_scientific_verdict", "rule_release", "candidate_admission", "category_identity",
            "global_quotient", "census", "writer", "product_database"} or
            any(value is not False for value in authority.values())):
        raise MatrixPairEquivalenceRejected("matrix replay acquired an unrelated authority")
    bindings = receipt["bindings"]
    if (not isinstance(bindings, dict) or set(bindings) != {
            "candidate", "reference", "serialized_result", "proved_parent_pair", "requested_profile",
            "expected_pair_schema", "expected_pair_ruleset", "expected_pair_claim_scope",
            "expected_proved_parent_pair_schema"} or bindings["requested_profile"] not in _PAIR_PROPOSITIONS or
            bindings["expected_pair_schema"] != KERNEL_SCHEMA or bindings["expected_pair_ruleset"] != KERNEL_RULESET or
            bindings["expected_pair_claim_scope"] != KERNEL_SCOPE or
            bindings["expected_proved_parent_pair_schema"] != PAIR_CONTRACT.PAIR_SCHEMA):
        raise MatrixPairEquivalenceRejected("matrix replay changed its bound proposition")
    for name, role in (("candidate", "candidate"), ("reference", "reference"),
                       ("serialized_result", "serialized_pair_result"), ("proved_parent_pair", "proved_parent_pair")):
        _checked_replay_binding(bindings[name], role)
    outcome, kind, proof = receipt["replayed_pair_outcome"], receipt["replayed_pair_proof_kind"], receipt["proof_replay"]
    if (not isinstance(outcome, str) or not isinstance(kind, str) or
            kind not in _TERMINAL_PROOFS.get(outcome, ()) or not isinstance(proof, dict)):
        raise MatrixPairEquivalenceRejected("matrix replay changed its terminal proof")
    count = proof.get("unit_fixing_based_ring_isomorphism_count_recomputed")
    proposition = proof.get("closed_object_proposition_consumed_from_parent_receipts")
    if type(count) is not int or count < 0 or proposition not in _PARENT_PROFILES[bindings["requested_profile"]]:
        raise MatrixPairEquivalenceRejected("matrix replay has invalid parent or map accounting")
    expected = {"proof_replay_kind": _REPLAY_KINDS[kind],
                "unit_fixing_based_ring_isomorphism_count_recomputed": count,
                "implementation_independent": False, "proved_parent_receipt_mode": True,
                "repeated_object_verification_skipped": True, "proved_parent_pair_validation_independent": False,
                "closed_object_proposition_consumed_from_parent_receipts": proposition}
    if kind == "EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH":
        if count < 1:
            raise MatrixPairEquivalenceRejected("matrix witness has no admissible label map")
        expected["witness_checker_ruleset"] = "equivalence@v2-matrix-gauge-witness-dual-basis@proposal-v1"
    elif kind == "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION":
        if count != 0:
            raise MatrixPairEquivalenceRejected("based-ring exclusion retained admissible maps")
        expected.update(enumerator_implementation_separate_from_producer=True, parent_loader_independent=False)
    else:
        if count < 1:
            raise MatrixPairEquivalenceRejected("unit-ideal exclusion has no finite map denominator")
        expected.update(unit_ideal_certificates_replayed=count, groebner_engine_independent=True,
                        categorical_proposition_compiler_independent=False)
    if proof != expected or any(type(proof[key]) is not type(value) for key, value in expected.items()):
        raise MatrixPairEquivalenceRejected("matrix replay changed its complete assurance boundary")
    return receipt


def replay_proved_pair(pair_raw, subject_raws, result_raw, parent_receipt_raws, *, julia_bin, julia_project):
    """Replay one certificate against its exact pair and two positive parent receipts.

    The caller must resolve complete parent evidence before partition admission.
    This mathematical replay consumes those receipts; it does not reprove F/R or
    establish process-independent parent assurance. Inputs are immutable bytes,
    not caller-owned mutable files or a serialized replay verdict.
    """
    if not all(isinstance(value, str) and value for value in (julia_bin, julia_project)):
        raise MatrixPairEquivalenceRejected("matrix replay requires its selected Julia runtime")
    pair = PAIR_CONTRACT.loads_exact_presentation_pair(pair_raw)
    body = pair["body"]
    if len(subject_raws) != 2 or len(parent_receipt_raws) != 2:
        raise MatrixPairEquivalenceRejected("matrix replay requires both complete subjects and parents")
    profile = body["categorical_profile"]
    parents = []
    for member, raw, parent_raw in zip(body["members"], subject_raws, parent_receipt_raws):
        reference = member["subject"]
        if CONTRACT.artifact_reference(reference["artifact_id"], reference["artifact_schema"], raw) != reference:
            raise MatrixPairEquivalenceRejected("matrix replay subject differs from its exact pair")
        parent = CONTRACT.loads_exact_document(parent_raw)
        parent_reference = CONTRACT.document_reference(parent)
        if (parent_reference != member["parent_receipt"] or parent["body"]["subject"] != reference or
                parent["body"]["outcome"] != "PROVED" or
                parent["body"]["verification_scope"] != "one_closed_presentation" or
                parent["body"]["proposition_profile"] != body["member_proposition_profile"] or
                body["member_proposition_profile"] not in _PARENT_PROFILES[profile]):
            raise MatrixPairEquivalenceRejected("matrix replay parent does not prove its exact pair subject")
        parents.append((parent_reference, parent_raw))
    result = loads_pair_result_artifact(result_raw)
    if result["outcome"] not in _TERMINAL_PROOFS:
        raise MatrixPairEquivalenceUnavailable("matrix result has no certificate to replay")
    if (result["categorical_profile"] != profile or any(
            result["subjects"][role] != _replay_binding(member["subject"], role)
            for role, member in zip(("candidate", "reference"), body["members"]))):
        raise MatrixPairEquivalenceRejected("matrix certificate changed its exact pair subjects")
    pair_reference = CONTRACT.artifact_reference(pair["pair_id"], PAIR_CONTRACT.PAIR_SCHEMA, pair_raw)
    result_reference = CONTRACT.artifact_reference("matrix-pair-result-sha256-" + _sha256(result_raw), KERNEL_SCHEMA, result_raw)
    with tempfile.TemporaryDirectory(prefix="autotqft-matrix-proved-pair-replay-") as temporary:
        paths = [os.path.join(temporary, name + ".json") for name in ("candidate", "reference", "result", "pair", "receipt")]
        for path, raw in zip(paths, (*subject_raws, result_raw, pair_raw)):
            with open(path, "xb") as handle:
                handle.write(raw)
        completed = subprocess.run(
            [julia_bin, "--startup-file=no", "--history-file=no", "--project=" + julia_project,
             _REPLAY_DRIVER, paths[0], paths[1], profile, paths[2], paths[3], paths[4]],
            cwd=os.path.join(_HERE, "jl"), env=scrub_source_blind(),
            check=False, stdout=subprocess.PIPE, stderr=None, text=True)
        if completed.returncode != 0:
            raise MatrixPairEquivalenceUnavailable("native matrix certificate replay did not complete")
        try:
            with open(paths[4], "rb") as handle:
                receipt_raw = handle.read()
        except OSError as exc:
            raise MatrixPairEquivalenceUnavailable("native matrix replay emitted no receipt") from exc
    receipt = loads_proved_parent_replay_receipt_artifact(receipt_raw)
    references = {"candidate": body["members"][0]["subject"], "reference": body["members"][1]["subject"],
                  "serialized_result": result_reference, "proved_parent_pair": pair_reference}
    if (receipt["bindings"]["requested_profile"] != profile or
            receipt["replayed_pair_outcome"] != result["outcome"] or
            receipt["replayed_pair_proof_kind"] != result["proof_kind"] or
            receipt["proof_replay"]["closed_object_proposition_consumed_from_parent_receipts"] != body["member_proposition_profile"] or
            any(receipt["bindings"][key] != _replay_binding(reference,
                    "serialized_pair_result" if key == "serialized_result" else key)
                for key, reference in references.items())):
        raise MatrixPairEquivalenceRejected("native replay returned a different exact pair proposition")
    receipt_reference = CONTRACT.artifact_reference(
        "matrix-equivalence-proved-parent-persisted-replay-sha256-" + _sha256(receipt_raw),
        PROVED_PARENT_REPLAY_SCHEMA, receipt_raw)
    return {"receipt": receipt, "replay_receipt_assignment": (receipt_reference, receipt_raw),
            "positive_parent_receipt_assignments": tuple(sorted(parents, key=lambda row: row[0]["artifact_id"]))}
