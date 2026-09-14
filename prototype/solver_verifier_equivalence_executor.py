"""Parent-receipt-consuming exact C7 pair-equivalence candidate executor.

The executor accepts only two members of one resolved frozen parent family.
Their positive one-object receipts are consumed as exact dependencies rather
than replaying C1--C5 for every comparison.  The Julia kernel still parses and
rebuilds both frozen presentations and performs the complete C7 relabel/gauge
decision.  The resulting receipt proves or disproves one pair proposition
only: it has no solution-family, global-quotient, category-identity,
admission, writer, or product authority.

This is candidate wiring for ADR 0039.  Parent receipt admission and an
independent/release implementation remain separate later gates.
"""

import functools
import hashlib
import os
import subprocess
import tempfile

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.verification import environment as VERIFY_ENVIRONMENT
from autotqft.backends import exact_runtime as RUNTIME
from autotqft.verification.receipt import ReceiptEvidence
import solver_verifier_contract as CONTRACT
from autotqft.verification import receipt as RECEIPT
import solver_verifier_frozen_family as FAMILY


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
    "prototype/schemas/scientific_exact_presentation_pair_v1_candidate.schema.json",
    "prototype/solver_verifier_frozen_family.py",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/solver_verifier_contract.py",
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


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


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
        CONTRACT.validate_artifact_reference(body["frozen_parent_family"])
        for row in body["members"]:
            CONTRACT.validate_artifact_reference(row["subject"])
            CONTRACT.validate_artifact_reference(row["parent_receipt"])
    except (TypeError, ValueError, KeyError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair artifact binding is invalid") from exc
    family_reference = body["frozen_parent_family"]
    if family_reference["artifact_schema"] != FAMILY.SCHEMA:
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
                CONTRACT.RECEIPT_SCHEMA):
            raise PairEquivalenceRejected(
                "pair parent-receipt reference differs from its identity")
    profile = body["categorical_profile"]
    if body["member_proposition_profile"] not in (
            _ACCEPTED_PARENT_PROFILES[profile]):
        raise PairEquivalenceRejected(
            "parent proposition is weaker than the requested pair profile")
    return document


def loads_exact_presentation_pair(raw_bytes):
    if not isinstance(raw_bytes, bytes):
        raise PairEquivalenceRejected(
            "exact presentation-pair input requires frozen bytes")
    try:
        document = CI.loads_exact_json(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise PairEquivalenceRejected(
            "exact presentation-pair bytes are invalid") from exc
    if CI.canonical_bytes(document) != raw_bytes:
        raise PairEquivalenceRejected(
            "persisted exact presentation-pair bytes are not canonical")
    return validate_exact_presentation_pair(document)


def build_exact_presentation_pair(
        resolved_family, left_artifact_id, right_artifact_id,
        categorical_profile):
    """Select one canonical unordered pair from one resolved family."""
    if not isinstance(resolved_family, FAMILY.ResolvedFrozenParentFamily):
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
        _copy_exact(row) for row in family["body"]["members"]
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
    with tempfile.TemporaryDirectory(
            prefix="autotqft-candidate-equivalence-") as temporary:
        candidate_snapshot = os.path.join(temporary, "candidate.spec.json")
        reference_snapshot = os.path.join(temporary, "reference.spec.json")
        for path, raw in (
                (candidate_snapshot, candidate_raw),
                (reference_snapshot, reference_raw)):
            if not isinstance(raw, bytes):
                raise ValueError(
                    "candidate-equivalence kernel requires frozen raw bytes")
            with open(path, "xb") as handle:
                handle.write(raw)
        if set(_JULIA_SNAPSHOT_FILES) - set(implementation_snapshot):
            raise ValueError(
                "candidate-equivalence Julia implementation snapshot is "
                "incomplete")
        snapshot_root = os.path.join(temporary, "jl")
        for relative in _JULIA_SNAPSHOT_FILES:
            suffix = relative.removeprefix("prototype/jl/")
            target = os.path.join(snapshot_root, *suffix.split("/"))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "xb") as handle:
                handle.write(implementation_snapshot[relative])
        snapshot_driver = os.path.join(
            snapshot_root, "candidate_equivalence_driver.jl")
        output = os.path.join(temporary, "kernel.json")
        runtime_request = os.path.join(temporary, "runtime-attestation.json")
        with open(runtime_request, "wb") as handle:
            handle.write(CI.canonical_bytes(runtime_attestation))
        parent_pair = None
        if proved_parent_pair_raw is not None:
            if not isinstance(proved_parent_pair_raw, bytes):
                raise ValueError(
                    "proved-parent pair context requires frozen exact bytes")
            parent_pair = os.path.join(
                temporary, "proved-parent-pair.json")
            with open(parent_pair, "xb") as handle:
                handle.write(proved_parent_pair_raw)
        command = [
            julia,
            "--startup-file=no",
            "--history-file=no",
            "--project=" + project,
            snapshot_driver,
            candidate_snapshot,
            reference_snapshot,
            profile,
            runtime_request,
            output,
        ]
        if parent_pair is not None:
            command.append(parent_pair)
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


def _implementation_snapshot():
    raw_by_file = {}
    rows = []
    for relative in _COMPONENT_FILES:
        raw = open(os.path.join(_REPO, relative), "rb").read()
        raw_by_file[relative] = raw
        rows.append({
            "logical_name": relative,
            "artifact": CONTRACT.source_component_reference(relative, raw, profile="pair-equivalence"),
        })
    rows.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "proved-parent-scalar-character-lattice-pair@v1"),
        "components": rows,
        "object_receipt_consumption": (
            "exact_positive_parent_dependencies_skip_repeated_c1_to_c5"),
        "pair_execution": (
            "exact_c0_pair_binding_then_complete_c7_decision"),
        "global_quotient_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    implementation_id = (
        "pair-equivalence-implementation-sha256-" +
        _sha256(CI.canonical_bytes([
            "autotqft-pair-equivalence-implementation@v1", body])))
    document = {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": PAIR_CANONICALIZER,
        "digest_algorithm": PAIR_DIGEST_ALGORITHM,
        "implementation_id": implementation_id,
        "body": body,
    }
    raw = CI.canonical_bytes(document)
    reference = CONTRACT.artifact_reference(
        implementation_id, IMPLEMENTATION_SCHEMA, raw)
    component_closure = sorted(
        [row["artifact"] for row in rows],
        key=lambda reference: reference["artifact_id"])
    return document, raw, reference, component_closure, raw_by_file


def _runtime_reference(attestation):
    raw = CI.canonical_bytes(attestation)
    return CONTRACT.artifact_reference(
        attestation["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kernel):
    raw = CI.canonical_bytes(kernel)
    reference = CONTRACT.artifact_reference(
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
    pair_reference = CONTRACT.artifact_reference(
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
        CONTRACT.validate_artifact_reference(reference)
        if CONTRACT.artifact_reference(
                reference["artifact_id"], reference["artifact_schema"], raw,
                media_type=reference["media_type"]) != reference:
            raise PairEquivalenceRejected(
                "pair evidence bytes differ from their reference")
    return ReceiptEvidence(
        receipt, ((ref["artifact_id"], raw) for ref, raw in bindings))
