"""One parent-receipt C7 owner for scalar and matrix pair propositions.

The executor accepts only two members of one resolved frozen parent family.
Their positive one-object receipts are consumed as exact dependencies rather
than replaying C1--C5 for every comparison.  The Julia kernel still parses and
rebuilds both frozen presentations and performs the complete C7 relabel/gauge
decision.  The resulting receipt proves or disproves one pair proposition
only: it has no solution-family, global-quotient, category-identity,
admission, writer, or product authority.

Scalar character-lattice and matrix full-gauge kernels retain distinct
mathematics, failure meanings and proof domains. Their Python pair contract,
source snapshot and receipt assembly share this owner. The standalone native
oracle and persisted matrix certificate replayer remain separate; this is
not general independent matrix assurance or a released identity algorithm.
"""

import functools
import hashlib
import os
import subprocess

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.backends import julia_process as PROCESS
from autotqft.verification.receipt import ReceiptEvidence
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import receipt as RECEIPT
from autotqft.verification import closed_object as OBJECT
from autotqft.identity import selected_partition as PARTITION
import solver_verifier_solution_domain as DOMAIN


PAIR_SCHEMA = "scientific-exact-presentation-pair@v1-candidate"
PAIR_AUTHORITY = (
    "frozen_proved_parent_pair_no_equivalence_verdict_no_quotient_no_writer")
PAIR_CANONICALIZER = "autotqft-exact-json@v1"
PAIR_DIGEST_ALGORITHM = "sha256"

IMPLEMENTATION_SCHEMA = (
    "scientific-pair-equivalence-executor-implementation@v1-candidate")
IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_pair_executor_no_release_no_admission_no_writer")

_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(_HERE)
_PAIR_SCHEMA_PATH = os.path.join(
    _HERE, "schemas",
    "scientific_exact_presentation_pair_v1_candidate.schema.json")

_ACCEPTED_PARENT_PROFILES = {
    "fusion_category": {
        "fusion-category-validity@v1",
        "braided-fusion-category-validity@v1",
    },
    "braided_fusion_category": {
        "braided-fusion-category-validity@v1",
    },
}
_PAIR_PROPOSITIONS = {
    "fusion_category": (
        "exact-fusion-category-presentation-equivalence@v1"),
    "braided_fusion_category": (
        "exact-braided-fusion-category-presentation-equivalence@v1"),
}
KERNEL_SCHEMA = "candidate-equivalence-kernel@v1"
_TERMINAL_OUTCOMES = {"EQUIVALENT", "DISTINCT"}
_OUTCOMES = _TERMINAL_OUTCOMES | {"INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"}
_JULIA_SNAPSHOT_FILES = (
    'prototype/jl/candidate_equivalence_driver.jl',
    'prototype/jl/scientific_exact_verifier_progress.jl',
    'prototype/jl/exact_runtime_probe.jl',
    'prototype/jl/src/Exact.jl',
    'prototype/jl/src/CanonicalIdentity.jl',
    'prototype/jl/src/Verify.jl',
    'prototype/jl/src/ClosedScalar.jl',
    'prototype/jl/src/SpecIO.jl',
    'prototype/jl/src/CoefficientFields.jl',
    'prototype/jl/src/GaugeClasses.jl',
)
_KERNEL_COMPONENT_FILES = (
    'prototype/db_schema.py',
    'prototype/schemas/spec_v3.schema.json',
    "prototype/autotqft/verification/environment.py",
    'prototype/theory_boundary_registry.json',
    'prototype/autotqft/backends/exact_runtime.py',
    'prototype/autotqft/evidence/exact_json.py',
    'prototype/schemas/exact_runtime_attestation_v1.schema.json',
    'prototype/jl/candidate_equivalence_driver.jl',
    'prototype/jl/scientific_exact_verifier_progress.jl',
    'prototype/jl/exact_runtime_probe.jl',
    'prototype/jl/Project.toml',
    'prototype/jl/Manifest.toml',
    'prototype/jl/src/Exact.jl',
    'prototype/jl/src/CanonicalIdentity.jl',
    'prototype/jl/src/Verify.jl',
    'prototype/jl/src/ClosedScalar.jl',
    'prototype/jl/src/SpecIO.jl',
    'prototype/jl/src/CoefficientFields.jl',
    'prototype/jl/src/GaugeClasses.jl',
)


_ADDITIONAL_COMPONENT_FILES = (
    "prototype/solver_verifier_equivalence_executor.py",
    "prototype/autotqft/backends/julia_process.py",
    "prototype/schemas/scientific_exact_presentation_pair_v1_candidate.schema.json",
    "prototype/solver_verifier_solution_domain.py",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/autotqft/completion/contract.py",
    "prototype/autotqft/verification/receipt.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
)
_COMPONENT_FILES = tuple(sorted(set(
    _KERNEL_COMPONENT_FILES + _ADDITIONAL_COMPONENT_FILES)))


class PairEquivalenceRejected(ValueError):
    """A pair, parent binding, or exact kernel result was inconsistent."""


class PairEquivalenceUnavailable(RuntimeError):
    """The pinned exact execution environment could not be attested."""


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _pair_schema_validator():
    with open(_PAIR_SCHEMA_PATH, encoding="utf-8") as handle:
        schema = CI.loads_exact_json(handle.read())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _pair_id(body):
    return "exact-presentation-pair-sha256-" + _sha256(CI.canonical_bytes([
        "autotqft-scientific-exact-presentation-pair@v1",
        PAIR_SCHEMA,
        body,
    ]))


def validate_exact_presentation_pair(document):
    """Validate the portable no-verdict pair document."""
    try:
        CI.canonical_bytes(document)
        _pair_schema_validator().validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError,
            jsonschema.SchemaError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair structural contract failed") from exc
    if document["pair_id"] != _pair_id(document["body"]):
        raise PairEquivalenceRejected(
            "exact presentation-pair identity does not bind its body")
    body = document["body"]
    if body["authority"] != PAIR_AUTHORITY:
        raise PairEquivalenceRejected(
            "exact presentation-pair authority changed")
    try:
        REFERENCE.validate(body["frozen_parent_family"])
        for row in body["members"]:
            REFERENCE.validate(row["subject"])
            REFERENCE.validate(row["parent_receipt"])
    except (TypeError, ValueError, KeyError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair artifact binding is invalid") from exc
    family_reference = body["frozen_parent_family"]
    if family_reference["artifact_schema"] != DOMAIN.FAMILY_SCHEMA:
        raise PairEquivalenceRejected(
            "exact presentation pair does not bind a frozen parent family")
    members = body["members"]
    expected = sorted(
        members,
        key=lambda row: (
            row["subject"]["artifact_id"], row["parent_receipt_id"]))
    if members != expected:
        raise PairEquivalenceRejected(
            "exact presentation-pair members are not canonical")
    subject_ids = [row["subject"]["artifact_id"] for row in members]
    parent_ids = [row["parent_receipt_id"] for row in members]
    if len(set(subject_ids)) != 2 or len(set(parent_ids)) != 2:
        raise PairEquivalenceRejected(
            "exact presentation pair repeats a subject or parent receipt")
    for row in members:
        if (
                row["parent_receipt"]["artifact_id"] !=
                row["parent_receipt_id"] or
                row["parent_receipt"]["artifact_schema"] !=
                RECEIPT.SCHEMA):
            raise PairEquivalenceRejected(
                "pair parent-receipt reference differs from its identity")
    profile = body["categorical_profile"]
    if body["member_proposition_profile"] not in (
            _ACCEPTED_PARENT_PROFILES[profile]):
        raise PairEquivalenceRejected(
            "parent proposition is weaker than the requested pair profile")
    return document


def loads_exact_presentation_pair(raw_bytes):
    try:
        document = CI.loads_canonical_document(raw_bytes, "exact presentation-pair")
    except (UnicodeDecodeError, ValueError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair is not a canonical exact JSON object") from exc
    return validate_exact_presentation_pair(document)


def build_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile):
    """Select one canonical unordered pair from one resolved family."""
    if not isinstance(resolved_family, DOMAIN.ResolvedFrozenParentFamily):
        raise PairEquivalenceRejected(
            "pair selection requires a resolved frozen parent family")
    if categorical_profile not in _ACCEPTED_PARENT_PROFILES:
        raise PairEquivalenceRejected("unsupported categorical pair profile")
    # This call checks both member identities and rejects a self-pair while
    # retaining the exact subject/receipt byte capability inside the process.
    resolved_family.pair(left_artifact_id, right_artifact_id)
    family = resolved_family.manifest_document()
    member_profile = family["body"]["member_proposition_profile"]
    if member_profile not in _ACCEPTED_PARENT_PROFILES[
            categorical_profile]:
        raise PairEquivalenceRejected(
            "frozen parents do not prove the requested categorical profile")
    selected_ids = {left_artifact_id, right_artifact_id}
    rows = [
        CI.copy_exact(row) for row in family["body"]["members"]
        if row["subject"]["artifact_id"] in selected_ids
    ]
    if len(rows) != 2:
        raise PairEquivalenceRejected(
            "requested pair differs from the frozen family membership")
    rows.sort(key=lambda row: (
        row["subject"]["artifact_id"], row["parent_receipt_id"]))
    body = {
        "authority": PAIR_AUTHORITY,
        "frozen_parent_family": resolved_family.manifest_reference(),
        "categorical_profile": categorical_profile,
        "member_proposition_profile": member_profile,
        "members": rows,
        "pair_semantics": (
            "one_unordered_pair_from_one_supplied_frozen_parent_family"),
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "global_quotient_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    document = {
        "schema": PAIR_SCHEMA,
        "canonicalizer": PAIR_CANONICALIZER,
        "digest_algorithm": PAIR_DIGEST_ALGORITHM,
        "pair_id": _pair_id(body),
        "body": body,
    }
    return validate_exact_presentation_pair(document)




def pair_environment(implementation_snapshot=None):
    """Use the existing pair-kernel firewall, shared with the matrix consumer."""
    environment = dict(os.environ)
    relative = "prototype/theory_boundary_registry.json"
    if implementation_snapshot is None:
        raw = open(os.path.join(_REPO, relative), "rb").read()
    else:
        raw = implementation_snapshot[relative]
    registry = CI.loads_exact_json(raw.decode("utf-8"))
    theory_controls = {
        control
        for entry in registry["entries"]
        for control in entry["controls"]
    }
    for key in VERIFY_ENVIRONMENT.EXTERNAL_SOURCE_ENVIRONMENT | theory_controls:
        environment.pop(key, None)
    return environment


def _run_kernel(
        candidate_raw, reference_raw, profile, runtime_attestation, *,
        implementation_snapshot, environment=None,
        proved_parent_pair_raw=None):
    environment = (
        pair_environment(implementation_snapshot)
        if environment is None else
        dict(environment))
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return {
            "schema": KERNEL_SCHEMA,
            "scope": (
                "one_frozen_candidate_one_frozen_reference_only_"
                "no_global_quotient"),
            "outcome": "INDETERMINATE",
            "categorical_profile": profile,
            "proof_kind": "RUNTIME_UNAVAILABLE",
            "detail": "the pinned Julia exact runtime is unavailable",
            "evidence": {},
        }
    if runtime_attestation is None:
        return {
            "schema": KERNEL_SCHEMA,
            "scope": (
                "one_frozen_candidate_one_frozen_reference_only_"
                "no_global_quotient"),
            "outcome": "INDETERMINATE",
            "categorical_profile": profile,
            "proof_kind": "RUNTIME_ATTESTATION_UNAVAILABLE",
            "detail": (
                "the scientific process has no runtime request to verify"),
            "evidence": {},
        }
    if not all(isinstance(raw, bytes) for raw in (candidate_raw, reference_raw)):
        raise ValueError("candidate-equivalence kernel requires frozen raw bytes")
    if set(_JULIA_SNAPSHOT_FILES) - set(implementation_snapshot):
        raise ValueError("candidate-equivalence Julia implementation snapshot is incomplete")
    inputs = {"candidate.spec.json": candidate_raw, "reference.spec.json": reference_raw,
              "runtime-attestation.json": CI.canonical_bytes(runtime_attestation),
              **{path.removeprefix("prototype/"): implementation_snapshot[path]
                 for path in _JULIA_SNAPSHOT_FILES}}
    if proved_parent_pair_raw is not None:
        if not isinstance(proved_parent_pair_raw, bytes):
            raise ValueError("proved-parent pair context requires frozen exact bytes")
        inputs["proved-parent-pair.json"] = proved_parent_pair_raw
    with PROCESS.staged_julia_inputs(inputs, prefix="autotqft-candidate-equivalence-") as temporary:
        path = lambda name: os.path.join(temporary, name)
        output = path("kernel.json")
        command = PROCESS.JuliaProcessRuntime(julia, project).command(
            path("jl/candidate_equivalence_driver.jl"), path("candidate.spec.json"),
            path("reference.spec.json"), profile, path("runtime-attestation.json"), output)
        if proved_parent_pair_raw is not None:
            command.append(path("proved-parent-pair.json"))
        try:
            subprocess.run(
                command,
                cwd=_REPO,
                env=environment,
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=None,
            )
        except (OSError, subprocess.SubprocessError):
            return {
                "schema": KERNEL_SCHEMA,
                "scope": (
                    "one_frozen_candidate_one_frozen_reference_only_"
                    "no_global_quotient"),
                "outcome": "INDETERMINATE",
                "categorical_profile": profile,
                "proof_kind": "RUNTIME_FAILURE",
                "detail": "the exact candidate-equivalence process did not close",
                "evidence": {},
            }
        if not os.path.isfile(output):
            return {
                "schema": KERNEL_SCHEMA,
                "scope": (
                    "one_frozen_candidate_one_frozen_reference_only_"
                    "no_global_quotient"),
                "outcome": "INDETERMINATE",
                "categorical_profile": profile,
                "proof_kind": "MISSING_KERNEL_ARTIFACT",
                "detail": "the exact process emitted no result artifact",
                "evidence": {},
            }
        raw = open(output, "rb").read()
        return CI.loads_exact_json(raw.decode("utf-8"))


def _validate_kernel(kernel, profile):
    if kernel.get("schema") != KERNEL_SCHEMA:
        raise ValueError("candidate-equivalence kernel schema is stale")
    if kernel.get("categorical_profile") != profile:
        raise ValueError("candidate-equivalence kernel profile is stale")
    outcome = kernel.get("outcome")
    if outcome not in _OUTCOMES:
        raise ValueError("candidate-equivalence kernel outcome is invalid")
    proof = kernel.get("proof_kind")
    if outcome == "EQUIVALENT" and proof != (
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_MATCH"):
        raise ValueError("equivalence lacks the released exact orbit proof")
    if outcome == "DISTINCT" and proof not in {
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_SEPARATION",
            }:
        raise ValueError("distinctness lacks a complete exact invariant proof")
    if outcome not in _TERMINAL_OUTCOMES and proof in {
            "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_SEPARATION",
            "EXACT_COMPLETE_CHARACTER_LATTICE_ORBIT_MATCH",
            }:
        raise ValueError("nonterminal outcome carries a terminal proof kind")


def _implementation_snapshot(*, matrix=False):
    profile = "matrix-pair-equivalence" if matrix else "pair-equivalence"
    raw_by_file = {}
    rows = []
    for relative in (_MATRIX_COMPONENT_FILES if matrix else _COMPONENT_FILES):
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": REFERENCE.source_component_reference(relative, raw, profile=profile),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": MATRIX_IMPLEMENTATION_AUTHORITY if matrix else IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "proved-parent-matrix-full-gauge-pair@v1" if matrix else
            "proved-parent-scalar-character-lattice-pair@v1"),
        "components": rows,
        "object_receipt_consumption": (
            "exact_positive_parent_dependencies_skip_repeated_c1_to_c5"),
        "pair_execution": (
            "exact_c0_pair_binding_then_complete_matrix_c7_decision" if matrix else
            "exact_c0_pair_binding_then_complete_c7_decision"),
        "global_quotient_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    if matrix:
        body.update(standalone_full_verification_oracle_retained=True,
                    independent_matrix_assurance_claimed=False)
    implementation_id = (
        profile + "-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-" + profile + "-implementation@v1", body])))
    document = {
        "schema": MATRIX_IMPLEMENTATION_SCHEMA if matrix else IMPLEMENTATION_SCHEMA,
        "canonicalizer": PAIR_CANONICALIZER,
        "digest_algorithm": PAIR_DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build(
        implementation_id, document["schema"], raw)
    component_closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, component_closure, raw_by_file


def _runtime_reference(attestation):
    raw = CI.canonical_bytes(attestation)
    return REFERENCE.build(
        attestation["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    reference = REFERENCE.build(
        "candidate-equivalence-parent-kernel-sha256-" + _sha256(raw),
        KERNEL_SCHEMA, raw)
    return reference, raw


def _expected_parent_evidence(pair):
    body = pair["body"]
    return {
        "proved_parent_receipt_mode": True,
        "frozen_pair_id": pair["pair_id"],
        "frozen_pair_sha256": _sha256(CI.canonical_bytes(pair)),
        "frozen_parent_family_id": body[
            "frozen_parent_family"]["artifact_id"],
        "parent_receipt_ids": sorted(
            row["parent_receipt_id"] for row in body["members"]),
        "closed_object_proposition_consumed_from_parent_receipts":
            body["member_proposition_profile"],
        "repeated_object_verification_skipped": True,
        "global_quotient_claimed": False,
    }


def _validate_parent_kernel(kernel, pair):
    try:
        _validate_kernel(
            kernel, pair["body"]["categorical_profile"])
    except (TypeError, ValueError) as exc:
        raise PairEquivalenceRejected(
            "parent-receipt pair kernel contract failed") from exc
    if set(kernel) != {
            "schema", "scope", "outcome", "categorical_profile",
            "proof_kind", "detail", "evidence"}:
        raise PairEquivalenceRejected(
            "parent-receipt pair kernel fields changed")
    expected = _expected_parent_evidence(pair)
    evidence = kernel["evidence"]
    for key, value in expected.items():
        if evidence.get(key) != value:
            if kernel["proof_kind"] in {
                    "RUNTIME_FAILURE", "MISSING_KERNEL_ARTIFACT",
                    "IMPLEMENTATION_FAILURE", "EXACT_INPUT_CONTRACT_FAILURE"}:
                return kernel
            raise PairEquivalenceRejected(
                "pair kernel did not bind its proved-parent context")
    if kernel["outcome"] in {"EQUIVALENT", "DISTINCT"} and any(
            evidence.get(key) != value for key, value in expected.items()):
        raise PairEquivalenceRejected(
            "terminal pair result lacks complete parent evidence")
    return kernel


def _receipt_outcome(kernel):
    outcome = kernel["outcome"]
    if outcome == "EQUIVALENT":
        return "PROVED"
    if outcome == "DISTINCT":
        return "DISPROVED"
    if outcome == "UNSUPPORTED":
        return "UNSUPPORTED"
    if outcome == "INPUT_INVALID" or kernel["proof_kind"] in {
            "RUNTIME_FAILURE", "MISSING_KERNEL_ARTIFACT",
            "IMPLEMENTATION_FAILURE", "EXACT_INPUT_CONTRACT_FAILURE"}:
        # Both exact subjects already have positive parent receipts.  A later
        # parse/input contradiction is therefore an implementation-chain
        # failure, never a refutation of the equivalence proposition.
        return "IMPLEMENTATION_FAILURE"
    return "UNRESOLVED"


def execute_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile, *, environment=None):
    """Execute one C7 pair proposition without replaying parent C1--C5."""
    pair = build_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile)
    pair_raw = CI.canonical_bytes(pair)
    ordered_ids = [
        row["subject"]["artifact_id"] for row in pair["body"]["members"]]
    candidate_raw = resolved_family.subject_bytes(ordered_ids[0])
    reference_raw = resolved_family.subject_bytes(ordered_ids[1])

    (_implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _implementation_snapshot()
    scientific_environment = (
        pair_environment(implementation_snapshot)
        if environment is None else dict(environment))
    try:
        runtime_attestation = RUNTIME.observe(
            scientific_environment,
            observation_context=(
                "candidate_equivalence_parent_receipt_process"),
            operational_timeout_seconds=None,
            repo=_REPO)
    except (OSError, ValueError) as exc:
        raise PairEquivalenceUnavailable(
            "the pinned exact pair runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime_attestation)
    kernel = _run_kernel(
        candidate_raw, reference_raw, categorical_profile,
        runtime_attestation,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment,
        proved_parent_pair_raw=pair_raw)
    _validate_parent_kernel(kernel, pair)
    return assemble_pair_evidence(
        resolved_family, pair,
        kernel_artifact=_kernel_reference(kernel),
        runtime=(runtime_reference, runtime_raw),
        implementation=(_implementation, implementation_raw,
                        implementation_reference, component_closure,
                        implementation_snapshot),
        predicate_id="exact_pair_equivalence",
        proposition_profile=_PAIR_PROPOSITIONS[categorical_profile],
        verification_route_profile="exact-proved-parent-character-lattice-pair@v1",
        outcome=_receipt_outcome(kernel))


def assemble_pair_evidence(
        resolved_family, pair, *, kernel_artifact, runtime, implementation,
        predicate_id, proposition_profile, verification_route_profile, outcome):
    """Collect one complete C7 result after its caller validates the kernel.

    Scalar and matrix callers retain their own exact decision, outcome mapping,
    runtime and implementation profiles. The shared container is frozen
    evidence, not a verifier capability or authority to use its contents.
    """
    pair_raw = CI.canonical_bytes(pair)
    kernel_reference, kernel_raw = kernel_artifact
    runtime_reference, runtime_raw = runtime
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = implementation
    family_reference = resolved_family.manifest_reference()
    parent_references = [
        row["parent_receipt"] for row in pair["body"]["members"]]
    pair_reference = REFERENCE.build(
        pair["pair_id"], PAIR_SCHEMA, pair_raw)
    binding_evidence = sorted(
        [
            pair_reference,
            family_reference,
            *parent_references,
        ],
        key=lambda reference: reference["artifact_id"])
    predicate_plan = [
        {
            "predicate_id": "frozen_parent_binding",
            "cost_class": "C0_contract_bytes",
            "depends_on": [],
            "proposition": (
                "exact-frozen-pair-and-positive-parent-binding@v1"),
        },
        {
            "predicate_id": predicate_id,
            "cost_class": "C7_identity_equivalence",
            "depends_on": ["frozen_parent_binding"],
            "proposition": proposition_profile,
        },
    ]
    execution_trace = [
        {
            "predicate_id": "frozen_parent_binding",
            "outcome": "PROVED",
            "evidence_artifacts": binding_evidence,
        },
        {
            "predicate_id": predicate_id,
            "outcome": outcome,
            "evidence_artifacts": [kernel_reference],
        },
    ]
    parent_receipt_ids = sorted(
        row["parent_receipt_id"] for row in pair["body"]["members"])
    receipt = RECEIPT.build_equivalence_certificate_receipt(
        verification_scope="exact_presentation_pair",
        subject=pair_reference,
        proposition_profile=proposition_profile,
        verification_route_profile=verification_route_profile,
        runtime_contract=runtime_reference,
        implementation=implementation_reference,
        component_closure=component_closure,
        parent_receipt_ids=parent_receipt_ids,
        predicate_plan=predicate_plan,
        execution_trace=execution_trace,
        outcome=outcome,
        fresh_process=True)

    bindings = [
        (pair_reference, pair_raw),
        (family_reference, CI.canonical_bytes(resolved_family.manifest_document())),
        (runtime_reference, runtime_raw),
        (implementation_reference, implementation_raw),
        (kernel_reference, kernel_raw),
    ]
    for row in pair["body"]["members"]:
        subject_id = row["subject"]["artifact_id"]
        bindings.extend((
            (row["subject"], resolved_family.subject_bytes(subject_id)),
            (row["parent_receipt"],
             CI.canonical_bytes(resolved_family.parent_receipt(subject_id))),
        ))
    bindings.extend(
        (row["artifact"], implementation_snapshot[row["logical_name"]])
        for row in implementation["body"]["components"])
    for reference, raw in bindings:
        REFERENCE.validate(reference)
        if REFERENCE.build(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            raise PairEquivalenceRejected(
                "pair evidence bytes differ from their reference")
    return ReceiptEvidence(
        receipt, ((ref["artifact_id"], raw) for ref, raw in bindings))


# Matrix full-gauge decisions and their persisted certificate replay.
MATRIX_KERNEL_SCHEMA = "matrix-equivalence-pair@proposal-v3"
MATRIX_KERNEL_RULESET = (
    "equivalence@v2-candidate-pair-orbit-decision@proposal-v2")
MATRIX_KERNEL_SCOPE = (
    "one_frozen_candidate_one_frozen_reference_only_"
    "no_global_quotient_no_census_no_rule_release")

MATRIX_IMPLEMENTATION_SCHEMA = (
    "scientific-matrix-pair-equivalence-executor-implementation@v1-candidate")
MATRIX_IMPLEMENTATION_AUTHORITY = (
    "candidate_exact_matrix_pair_executor_no_release_no_admission_no_writer")

_MATRIX_DRIVER = "prototype/jl/matrix_equivalence_parent_receipt_driver.jl"
_MATRIX_JULIA_SNAPSHOT_FILES = (
    _MATRIX_DRIVER,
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
    "prototype/jl/src/Toric.jl",
    "prototype/jl/src/Witness.jl",
    "prototype/jl/src/ChildCharts.jl",
    "prototype/jl/src/Solve.jl",
)
_MATRIX_ADDITIONAL_COMPONENT_FILES = (
    "prototype/solver_verifier_equivalence_executor.py",
    "prototype/autotqft/backends/julia_process.py",
    "prototype/schemas/scientific_exact_presentation_pair_v1_candidate.schema.json",
    "prototype/solver_verifier_solution_domain.py",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/autotqft/completion/contract.py",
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
_MATRIX_COMPONENT_FILES = tuple(sorted(set(
    _MATRIX_JULIA_SNAPSHOT_FILES + _MATRIX_ADDITIONAL_COMPONENT_FILES)))

_MATRIX_TERMINAL_PROOFS = {
    "EQUIVALENT": {"EXACT_MATRIX_GAUGE_WITNESS_ORBIT_MATCH"},
    "DISTINCT": {
        "EXHAUSTIVE_BASED_RING_NECESSARY_INVARIANT_EXCLUSION",
        "EXACT_ALL_ISOMORPHISM_UNIT_IDEAL_ORBIT_EXCLUSION",
    },
}
_MATRIX_OUTCOMES = set(_MATRIX_TERMINAL_PROOFS) | {
    "INDETERMINATE", "UNSUPPORTED", "INPUT_INVALID"}
_MATRIX_PAIR_PROPOSITIONS = {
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







@functools.lru_cache(maxsize=1)
def _matrix_implementation_snapshot():
    # Preserve the matrix owner's existing process-local snapshot lifetime.
    return _implementation_snapshot(matrix=True)








def _matrix_kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "matrix-pair-equivalence-kernel-sha256-" + _sha256(raw),
        MATRIX_KERNEL_SCHEMA, raw), raw


def _expected_subject_binding(raw, role):
    return {
        "schema": "exact-input-byte-binding@proposal-v1",
        "role": role,
        "media_type": "application/json",
        "byte_count": len(raw),
        "digest_algorithm": "sha256",
        "sha256": _sha256(raw),
    }


def matrix_parent_evidence(pair):
    expected = _expected_parent_evidence(pair)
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


def _matrix_nonterminal_kernel(
        candidate_raw, reference_raw, profile, proof_kind, detail,
        *, coefficient_home_experiment=None):
    return {
        "schema": MATRIX_KERNEL_SCHEMA,
        "ruleset": MATRIX_KERNEL_RULESET,
        "claim_scope": MATRIX_KERNEL_SCOPE,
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


def validate_matrix_kernel(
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
            kernel["schema"] != MATRIX_KERNEL_SCHEMA or
            kernel["ruleset"] != MATRIX_KERNEL_RULESET or
            kernel["claim_scope"] != MATRIX_KERNEL_SCOPE or
            kernel["categorical_profile"] != profile or
            kernel["outcome"] not in _MATRIX_OUTCOMES or
            not isinstance(kernel["proof_kind"], str) or
            not isinstance(kernel["detail"], str) or
            not isinstance(kernel["evidence"], dict)):
        raise MatrixPairEquivalenceRejected(
            "matrix pair kernel envelope changed")
    outcome = kernel["outcome"]
    proof = kernel["proof_kind"]
    if outcome in _MATRIX_TERMINAL_PROOFS:
        if proof not in _MATRIX_TERMINAL_PROOFS[outcome]:
            raise MatrixPairEquivalenceRejected(
                "terminal matrix pair lacks an exact proof")
    elif proof in set().union(*_MATRIX_TERMINAL_PROOFS.values()):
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
    expected_evidence = matrix_parent_evidence(pair)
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


def _matrix_run_kernel(
        candidate_raw, reference_raw, profile, runtime_attestation,
        pair_raw, *, implementation_snapshot, environment,
        coefficient_home_experiment=None):
    _coefficient_home_evidence(coefficient_home_experiment)
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        return _matrix_nonterminal_kernel(
            candidate_raw, reference_raw, profile,
            "RUNTIME_UNAVAILABLE",
            "the pinned Julia matrix runtime is unavailable",
            coefficient_home_experiment=coefficient_home_experiment)
    missing = set(_MATRIX_JULIA_SNAPSHOT_FILES) - set(implementation_snapshot)
    if missing:
        raise MatrixPairEquivalenceRejected(
            "matrix pair Julia implementation snapshot is incomplete")
    inputs = {"candidate.spec.json": candidate_raw, "reference.spec.json": reference_raw,
              "runtime.json": CI.canonical_bytes(runtime_attestation), "proved-parent-pair.json": pair_raw}
    if not all(isinstance(raw, bytes) for raw in inputs.values()):
        raise MatrixPairEquivalenceRejected("matrix pair kernel requires frozen exact bytes")
    inputs.update({path.removeprefix("prototype/"): implementation_snapshot[path]
                   for path in _MATRIX_JULIA_SNAPSHOT_FILES})
    with PROCESS.staged_julia_inputs(inputs, prefix="autotqft-matrix-parent-pair-") as temporary:
        path = lambda name: os.path.join(temporary, name)
        output_path = path("kernel.json")
        command = PROCESS.JuliaProcessRuntime(julia, project).command(
            path(_MATRIX_DRIVER.removeprefix("prototype/")), path("candidate.spec.json"),
            path("reference.spec.json"), profile, path("runtime.json"), output_path,
            path("proved-parent-pair.json"))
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
            return _matrix_nonterminal_kernel(
                candidate_raw, reference_raw, profile,
                "RUNTIME_FAILURE",
                "the exact matrix pair process did not complete",
                coefficient_home_experiment=coefficient_home_experiment)
        try:
            raw = open(output_path, "rb").read()
        except OSError:
            return _matrix_nonterminal_kernel(
                candidate_raw, reference_raw, profile,
                "MISSING_KERNEL_ARTIFACT",
                "the exact matrix pair process emitted no kernel",
                coefficient_home_experiment=coefficient_home_experiment)
    try:
        return CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return _matrix_nonterminal_kernel(
            candidate_raw, reference_raw, profile,
            "IMPLEMENTATION_FAILURE",
            "the exact matrix pair process emitted invalid JSON",
            coefficient_home_experiment=coefficient_home_experiment)


def matrix_receipt_outcome(kernel):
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
    pair = build_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile)
    pair_raw = CI.canonical_bytes(pair)
    ordered_ids = [
        row["subject"]["artifact_id"]
        for row in pair["body"]["members"]]
    candidate_raw = resolved_family.subject_bytes(ordered_ids[0])
    reference_raw = resolved_family.subject_bytes(ordered_ids[1])

    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = _matrix_implementation_snapshot()
    scientific_environment = (
        pair_environment(implementation_snapshot)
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
    kernel = _matrix_run_kernel(
        candidate_raw, reference_raw, categorical_profile,
        runtime_attestation, pair_raw,
        implementation_snapshot=implementation_snapshot,
        environment=scientific_environment,
        coefficient_home_experiment=coefficient_home_experiment)
    validate_matrix_kernel(
        kernel, pair, candidate_raw, reference_raw,
        coefficient_home_experiment=coefficient_home_experiment)
    return assemble_pair_evidence(
        resolved_family, pair,
        kernel_artifact=_matrix_kernel_reference(kernel),
        runtime=(runtime_reference, runtime_raw),
        implementation=(implementation, implementation_raw,
                        implementation_reference, component_closure,
                        implementation_snapshot),
        predicate_id="exact_matrix_pair_equivalence",
        proposition_profile=_MATRIX_PAIR_PROPOSITIONS[categorical_profile],
        verification_route_profile="exact-proved-parent-matrix-full-gauge-pair@v1",
        outcome=matrix_receipt_outcome(kernel))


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
    REFERENCE.validate({
        "schema": REFERENCE.SCHEMA,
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
            document["schema"] != MATRIX_KERNEL_SCHEMA or document["ruleset"] != MATRIX_KERNEL_RULESET or
            document["claim_scope"] != MATRIX_KERNEL_SCOPE or
            document["categorical_profile"] not in _MATRIX_PAIR_PROPOSITIONS or
            not isinstance(document["outcome"], str) or document["outcome"] not in _MATRIX_OUTCOMES or
            not isinstance(document["proof_kind"], str) or not isinstance(document["detail"], str) or
            not isinstance(document["evidence"], dict)):
        raise MatrixPairEquivalenceRejected("matrix pair result changed its exact envelope")
    if document["outcome"] in _MATRIX_TERMINAL_PROOFS and (
            document["proof_kind"] not in _MATRIX_TERMINAL_PROOFS[document["outcome"]] or "subjects" not in document):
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
            "expected_proved_parent_pair_schema"} or bindings["requested_profile"] not in _MATRIX_PAIR_PROPOSITIONS or
            bindings["expected_pair_schema"] != MATRIX_KERNEL_SCHEMA or bindings["expected_pair_ruleset"] != MATRIX_KERNEL_RULESET or
            bindings["expected_pair_claim_scope"] != MATRIX_KERNEL_SCOPE or
            bindings["expected_proved_parent_pair_schema"] != PAIR_SCHEMA):
        raise MatrixPairEquivalenceRejected("matrix replay changed its bound proposition")
    for name, role in (("candidate", "candidate"), ("reference", "reference"),
                       ("serialized_result", "serialized_pair_result"), ("proved_parent_pair", "proved_parent_pair")):
        _checked_replay_binding(bindings[name], role)
    outcome, kind, proof = receipt["replayed_pair_outcome"], receipt["replayed_pair_proof_kind"], receipt["proof_replay"]
    if (not isinstance(outcome, str) or not isinstance(kind, str) or
            kind not in _MATRIX_TERMINAL_PROOFS.get(outcome, ()) or not isinstance(proof, dict)):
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


def validate_recorded_replay_join(pair, result, receipt, *, pair_reference, result_reference):
    """Join already validated pair/result/replay records at one read boundary.

    The caller resolves exact references and complete positive parents. This
    checks their recorded proposition, not current source or fresh mathematics.
    It also serves the native return path; no digest is recomputed here.
    """
    body = pair["body"]
    references = {"candidate": body["members"][0]["subject"],
                  "reference": body["members"][1]["subject"],
                  "serialized_result": result_reference, "proved_parent_pair": pair_reference}
    if (pair_reference["artifact_id"] != pair["pair_id"] or
            pair_reference["artifact_schema"] != PAIR_SCHEMA or
            result_reference["artifact_schema"] != MATRIX_KERNEL_SCHEMA or
            result["outcome"] not in _MATRIX_TERMINAL_PROOFS or
            result["categorical_profile"] != body["categorical_profile"] or
            any(result["subjects"][role] != _replay_binding(references[role], role)
                for role in ("candidate", "reference")) or
            receipt["bindings"]["requested_profile"] != body["categorical_profile"] or
            receipt["replayed_pair_outcome"] != result["outcome"] or
            receipt["replayed_pair_proof_kind"] != result["proof_kind"] or
            receipt["proof_replay"]["closed_object_proposition_consumed_from_parent_receipts"] != body["member_proposition_profile"] or
            any(receipt["bindings"][key] != _replay_binding(reference,
                    "serialized_pair_result" if key == "serialized_result" else key)
                for key, reference in references.items())):
        raise MatrixPairEquivalenceRejected("recorded replay proves a different exact pair proposition")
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
    pair = loads_exact_presentation_pair(pair_raw)
    body = pair["body"]
    if len(subject_raws) != 2 or len(parent_receipt_raws) != 2:
        raise MatrixPairEquivalenceRejected("matrix replay requires both complete subjects and parents")
    profile = body["categorical_profile"]
    parents = []
    for member, raw, parent_raw in zip(body["members"], subject_raws, parent_receipt_raws):
        reference = member["subject"]
        if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"], raw) != reference:
            raise MatrixPairEquivalenceRejected("matrix replay subject differs from its exact pair")
        parent = RECEIPT.loads_exact_document(parent_raw, primary_only=False)
        parent_reference = RECEIPT.document_reference(parent, primary_only=False)
        if (parent_reference != member["parent_receipt"] or parent["body"]["subject"] != reference or
                parent["body"]["outcome"] != "PROVED" or
                parent["body"]["verification_scope"] != "one_closed_presentation" or
                parent["body"]["proposition_profile"] != body["member_proposition_profile"] or
                body["member_proposition_profile"] not in _PARENT_PROFILES[profile]):
            raise MatrixPairEquivalenceRejected("matrix replay parent does not prove its exact pair subject")
        parents.append((parent_reference, parent_raw))
    result = loads_pair_result_artifact(result_raw)
    if result["outcome"] not in _MATRIX_TERMINAL_PROOFS:
        raise MatrixPairEquivalenceUnavailable("matrix result has no certificate to replay")
    if (result["categorical_profile"] != profile or any(
            result["subjects"][role] != _replay_binding(member["subject"], role)
            for role, member in zip(("candidate", "reference"), body["members"]))):
        raise MatrixPairEquivalenceRejected("matrix certificate changed its exact pair subjects")
    pair_reference = REFERENCE.build(pair["pair_id"], PAIR_SCHEMA, pair_raw)
    result_reference = REFERENCE.build("matrix-pair-result-sha256-" + _sha256(result_raw), MATRIX_KERNEL_SCHEMA, result_raw)
    inputs = {name + ".json": raw for name, raw in
              zip(("candidate", "reference", "result", "pair"), (*subject_raws, result_raw, pair_raw))}
    with PROCESS.staged_julia_inputs(inputs, prefix="autotqft-matrix-proved-pair-replay-") as temporary:
        paths = [os.path.join(temporary, name + ".json") for name in ("candidate", "reference", "result", "pair", "receipt")]
        completed = subprocess.run(
            PROCESS.JuliaProcessRuntime(julia_bin, julia_project).command(
                _REPLAY_DRIVER, paths[0], paths[1], profile, paths[2], paths[3], paths[4]),
            cwd=os.path.join(_HERE, "jl"), env=VERIFY_ENVIRONMENT.scrub_source_blind(),
            check=False, stdout=subprocess.PIPE, stderr=None, text=True)
        if completed.returncode != 0:
            raise MatrixPairEquivalenceUnavailable("native matrix certificate replay did not complete")
        try:
            with open(paths[4], "rb") as handle:
                receipt_raw = handle.read()
        except OSError as exc:
            raise MatrixPairEquivalenceUnavailable("native matrix replay emitted no receipt") from exc
    receipt = loads_proved_parent_replay_receipt_artifact(receipt_raw)
    validate_recorded_replay_join(pair, result, receipt,
        pair_reference=pair_reference, result_reference=result_reference)
    receipt_reference = REFERENCE.build(
        "matrix-equivalence-proved-parent-persisted-replay-sha256-" + _sha256(receipt_raw),
        PROVED_PARENT_REPLAY_SCHEMA, receipt_raw)
    return {"receipt": receipt, "replay_receipt_assignment": (receipt_reference, receipt_raw),
            "positive_parent_receipt_assignments": tuple(sorted(parents, key=lambda row: row[0]["artifact_id"]))}


def _read_pair_artifact(reference, artifacts):
    REFERENCE.validate(reference)
    try:
        raw = artifacts[reference["artifact_id"]]
    except KeyError as exc:
        raise MatrixPairEquivalenceRejected("matrix pair lacks a complete evidence dependency") from exc
    if REFERENCE.build(reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"]) != reference:
        raise MatrixPairEquivalenceRejected("matrix pair dependency changed its exact bytes")
    return raw


def _resolve_matrix_parent(member, artifacts):
    if member["subject"]["artifact_schema"] not in {"complete-exact-nf-presentation@v1", "spec@v3"}:
        raise MatrixPairEquivalenceRejected("matrix selection requires its qualified complete v3 subject domain")
    parent = OBJECT.resolve_recorded_execution(
        _read_pair_artifact(member["parent_receipt"], artifacts),
        lambda ref: _read_pair_artifact(ref, artifacts))
    receipt = parent.receipt
    if (RECEIPT.document_reference(receipt) != member["parent_receipt"] or
            receipt["body"]["subject"] != member["subject"] or
            receipt["body"]["outcome"] != "PROVED" or
            receipt["body"]["proposition_profile"] != "fusion-category-validity@v1" or
            receipt["body"]["verification_route_profile"] != "exact-matrix-closed-object@v1"):
        raise MatrixPairEquivalenceRejected("matrix parent proves another complete proposition")
    loads_matrix_presentation_artifact(parent.artifact_bytes(member["subject"]["artifact_id"]), "spec@v3")
    return parent


def _resolve_matrix_pair_parents(pair, artifacts, checked=None):
    """Resolve the frozen family and both full original positive proofs."""
    body = pair["body"]
    if body["categorical_profile"] != "fusion_category":
        raise MatrixPairEquivalenceRejected("selected matrix evidence requires the qualified fusion-pair route")
    family_ref = body["frozen_parent_family"]
    family = DOMAIN.loads_exact_frozen_parent_family(_read_pair_artifact(family_ref, artifacts))
    if (family_ref["artifact_id"] != family["manifest_id"] or
            family_ref["artifact_schema"] != DOMAIN.FAMILY_SCHEMA or
            family["body"]["member_proposition_profile"] != body["member_proposition_profile"] or
            any(member not in family["body"]["members"] for member in body["members"])):
        raise MatrixPairEquivalenceRejected("matrix pair differs from its frozen family membership")
    parents = []
    for member in body["members"]:
        if checked is None:
            parent = _resolve_matrix_parent(member, artifacts)
        else:
            parent = checked.get(member["subject"]["artifact_id"])
            if (parent is None or parent.receipt["body"]["subject"] != member["subject"] or
                    RECEIPT.document_reference(parent.receipt) != member["parent_receipt"]):
                raise MatrixPairEquivalenceRejected("matrix pair changed an already checked selected parent")
        parents.append(parent)
    return tuple(parents)


def _read_matrix_pair_evidence(record, artifacts, checked=None):
    if type(record) is not dict or set(record) != {"pair", "result", "replay"}:
        raise MatrixPairEquivalenceRejected("matrix pair evidence needs its pair, result and replay")
    pair = loads_exact_presentation_pair(_read_pair_artifact(record["pair"], artifacts))
    _resolve_matrix_pair_parents(pair, artifacts, checked)
    if record["replay"]["artifact_schema"] != PROVED_PARENT_REPLAY_SCHEMA:
        raise MatrixPairEquivalenceRejected("matrix pair evidence changed its replay profile")
    result = loads_pair_result_artifact(_read_pair_artifact(record["result"], artifacts))
    replay = loads_proved_parent_replay_receipt_artifact(_read_pair_artifact(record["replay"], artifacts))
    validate_recorded_replay_join(pair, result, replay,
        pair_reference=record["pair"], result_reference=record["result"])
    return dict(pair=pair, result=result, replay=replay)


def read_matrix_pair_evidence(record, artifacts):
    """Read a retained exact pair/result/replay against complete original parents.

    ``record`` contains their three original artifact references. ``artifacts``
    supplies original bytes, not current implementation files. This reader
    checks recorded scientific joins; it neither authenticates arbitrary input
    nor reruns category algebra. No second pair-disposition or category identity
    envelope is needed.
    """
    return _read_matrix_pair_evidence(record, dict(artifacts))


def replay_matrix_pair_execution(execution, parent_artifacts, *, julia_bin, julia_project):
    """Retain one complete C7 proof through its existing persisted replayer.

    Return the three original scientific references and required original bytes.
    Callers may retain them through their evidence owner; no category-v2
    registry, selected-partition archive or permanent identity is minted here.
    """
    if not isinstance(execution, ReceiptEvidence):
        raise MatrixPairEquivalenceRejected("matrix pair needs its exact execution artifacts")
    receipt = execution.receipt
    RECEIPT.validate_scoped(receipt)
    body = receipt["body"]
    if (body["verification_scope"] != "exact_presentation_pair" or
            body["verifier_role"] != "equivalence_certificate_exact_replay" or
            body["proposition_profile"] != "exact-fusion-category-presentation-equivalence@v2-matrix-candidate" or
            body["verification_route_profile"] != "exact-proved-parent-matrix-full-gauge-pair@v1"):
        raise MatrixPairEquivalenceRejected("matrix execution left the qualified fusion-pair route")
    artifacts = dict(parent_artifacts)
    for key in execution.artifact_ids:
        raw = execution.artifact_bytes(key)
        if artifacts.setdefault(key, raw) != raw:
            raise MatrixPairEquivalenceRejected("matrix pair and parent evidence disagree on an artifact")
    pair_ref = body["subject"]
    pair_raw = _read_pair_artifact(pair_ref, artifacts)
    pair = loads_exact_presentation_pair(pair_raw)
    if pair_ref != REFERENCE.build(pair["pair_id"], PAIR_SCHEMA, pair_raw):
        raise MatrixPairEquivalenceRejected("matrix execution changed its exact pair reference")
    parents = _resolve_matrix_pair_parents(pair, artifacts)
    kernels = [ref for row in body["execution_trace"]
        if row["predicate_id"] == "exact_matrix_pair_equivalence"
        for ref in row["evidence_artifacts"] if ref["artifact_schema"] == MATRIX_KERNEL_SCHEMA]
    if len(kernels) != 1:
        raise MatrixPairEquivalenceRejected("matrix pair has no unique exact result")
    kernel = CI.loads_canonical_document(_read_pair_artifact(kernels[0], artifacts))
    subjects = tuple(parent.artifact_bytes(member["subject"]["artifact_id"])
        for parent, member in zip(parents, pair["body"]["members"]))
    validate_matrix_kernel(kernel, pair, *subjects)
    if (kernel["outcome"] not in _MATRIX_TERMINAL_PROOFS or
            body["outcome"] != matrix_receipt_outcome(kernel)):
        raise MatrixPairEquivalenceRejected("matrix pair has no consistent terminal proof")
    projected = CI.copy_exact(kernel)
    for key in matrix_parent_evidence(pair):
        projected["evidence"].pop(key)
    result_raw = CI.canonical_bytes(projected)
    result_ref = REFERENCE.build("matrix-pair-result-sha256-" + _sha256(result_raw),
        MATRIX_KERNEL_SCHEMA, result_raw)
    replay = replay_proved_pair(pair_raw, subjects, result_raw,
        tuple(CI.canonical_bytes(parent.receipt) for parent in parents),
        julia_bin=julia_bin, julia_project=julia_project)
    replay_ref, replay_raw = replay["replay_receipt_assignment"]
    if replay["receipt"]["replayed_pair_outcome"] != kernel["outcome"]:
        raise MatrixPairEquivalenceRejected("matrix replay contradicts its source result")
    for ref, raw in ((result_ref, result_raw), (replay_ref, replay_raw)):
        if artifacts.setdefault(ref["artifact_id"], raw) != raw:
            raise MatrixPairEquivalenceRejected("matrix replay changed retained artifact bytes")
    return dict(pair=pair_ref, result=result_ref, replay=replay_ref), artifacts


def plan_matrix_partition(selected_subjects, pair_records, artifacts):
    """Plan a finite fusion partition from complete recorded parents and C7.

    Each selected subject names its original ``subject`` and ``parent_receipt``
    references. Every supplied terminal pair is read and joined to that entire
    selection before graph planning, including redundant and contradictory
    pairs. The return is a scientific view, not a new persistent category ID or
    archive format. Original parent/result/replay artifacts remain the evidence.
    """
    artifacts = dict(artifacts)
    members, checked = {}, {}
    for member in selected_subjects:
        if type(member) is not dict or set(member) != {"subject", "parent_receipt"}:
            raise MatrixPairEquivalenceRejected("partition selection changed its subject/parent shape")
        key = member["subject"]["artifact_id"]
        if key in members:
            raise MatrixPairEquivalenceRejected("partition selection repeats a presentation")
        checked[key] = _resolve_matrix_parent(member, artifacts)
        members[key] = CI.copy_exact(member)
    edges, records = [], {}
    for record in pair_records:
        opened = _read_matrix_pair_evidence(record, artifacts, checked)
        pair_members = opened["pair"]["body"]["members"]
        keys = tuple(sorted(row["subject"]["artifact_id"] for row in pair_members))
        for row in pair_members:
            if members.get(row["subject"]["artifact_id"]) != {
                    "subject": row["subject"], "parent_receipt": row["parent_receipt"]}:
                raise MatrixPairEquivalenceRejected("partition pair differs from its selected complete subjects")
        edges.append((*keys, opened["result"]["outcome"]))
        records[keys] = CI.copy_exact(record)
    planned = PARTITION.plan(members, edges)
    return dict(selected_subjects=[members[key] for key in sorted(members)],
        mathematical_ruleset="equivalence@v2", categorical_profile="fusion_category",
        plan=planned, pair_evidence=[records[key] for key in sorted(records)],
        selected_scope_only=True)
