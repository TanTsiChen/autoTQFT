"""Exact F-family and joint F/R quotients with distinct coverage premises.

F consumes one complete positive scalar-F C8 family. Joint F/R consumes every
declared per-F R cover and every dependent braided child. Only native exact
Aut(N)/gauge quotient replay and portable accounting are shared; neither route
rechecks object validity, claims category identity or supplies missing coverage.
This remains a claim-selected consumer, not the ordinary live search verifier.
"""

import functools
import hashlib
import os
from pathlib import Path
import subprocess

import jsonschema
from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_runtime as RUNTIME, julia_process as PROCESS
from autotqft.verification import environment as VERIFY_ENVIRONMENT, receipt as RECEIPT
from autotqft.verification.receipt import ReceiptEvidence
from autotqft.completion import contract as COMPLETION
from autotqft.evidence import reference as REFERENCE
from autotqft.verification.scalar_coverage import FUSION as F_COVERAGE
from autotqft.verification.scalar_coverage import BRAIDING as R_COVERAGE
import solver_verifier_solution_domain as DOMAIN

_REPO = os.fspath(Path(__file__).resolve().parents[3])
CANDIDATE_CANONICALIZER = "autotqft-exact-json@v1"
CANDIDATE_DIGEST_ALGORITHM = "sha256"
EQUIVALENCE_PROFILE = "joint-fr-equivalence@v1"
_OUTCOMES = {"PROVED", "UNRESOLVED", "IMPLEMENTATION_FAILURE"}

CANDIDATE_SCHEMAS = {
    "fusion": "scientific-scalar-fusion-quotient-candidate@v1-candidate",
    "braiding": "scientific-scalar-braiding-quotient-candidate@v1-candidate",
}
CANDIDATE_AUTHORITIES = {
    "fusion": "untrusted_scalar_fusion_global_quotient_candidate_no_verdict_no_identity_no_writer",
    "braiding": "untrusted_scalar_braiding_global_joint_quotient_candidate_no_verdict_no_identity_no_writer",
}
QUOTIENT_RULESETS = {
    "fusion": "equivalence@v1:Aut(N)_semidirect_Gauge",
    "braiding": "equivalence@v1:Aut(N)_semidirect_Gauge_on_F_and_R",
}
KERNEL_SCHEMAS = {
    "fusion": "scientific-scalar-fusion-global-quotient-kernel@v1-candidate",
    "braiding": "scientific-scalar-braiding-global-quotient-kernel@v1-candidate",
}
KERNEL_SCOPES = {
    "fusion": "covered_scalar_fusion_family_global_presentation_quotient_only_no_identity_no_writer",
    "braiding": "covered_scalar_fr_family_global_joint_presentation_quotient_no_identity_no_writer",
}
IMPLEMENTATION_SCHEMAS = {
    "fusion": "scientific-scalar-fusion-global-quotient-implementation@v1-candidate",
    "braiding": "scientific-scalar-braiding-global-quotient-implementation@v1-candidate",
}
IMPLEMENTATION_AUTHORITIES = {
    "fusion": "candidate_exact_scalar_fusion_global_quotient_no_identity_no_writer",
    "braiding": "candidate_exact_scalar_braiding_global_joint_quotient_no_identity_no_writer",
}
PROPOSITION_PROFILES = {
    "fusion": "exact-scalar-fusion-global-presentation-quotient@v1",
    "braiding": "exact-scalar-braiding-global-joint-presentation-quotient@v1",
}
VERIFICATION_ROUTE_PROFILES = {
    "fusion": "fresh-exact-scalar-autn-gauge-global-quotient-replay@v1",
    "braiding": "fresh-exact-scalar-joint-autn-gauge-global-quotient-replay@v1",
}

_COMMON_COMPONENT_FILES = (
    "prototype/autotqft/verification/environment.py",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/identity/scalar_quotient.py",
    "prototype/autotqft/backends/julia_process.py",
    "prototype/solver_verifier_solution_domain.py",
    "prototype/schemas/scientific_solution_domain_family_input_v1_candidate.schema.json",
    "prototype/schemas/scientific_frozen_parent_family_v1_candidate.schema.json",
    "prototype/autotqft/completion/contract.py",
    "prototype/autotqft/verification/receipt.py",
    "prototype/autotqft/evidence/reference.py",
    "prototype/schemas/scientific_solver_request_v1_candidate.schema.json",
    "prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/theory_boundary_registry.json",
    "prototype/autotqft/backends/exact_runtime.py",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/jl/scientific_scalar_quotient_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/Project.toml",
    "prototype/jl/Manifest.toml",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/jl/src/ClosedScalar.jl",
    "prototype/jl/src/SpecIO.jl",
    "prototype/jl/src/CoefficientFields.jl",
    "prototype/jl/src/GaugeClasses.jl",
)

_JULIA_SNAPSHOT_FILES = tuple(
    path for path in _COMMON_COMPONENT_FILES if path.startswith("prototype/jl/")
    and path not in {"prototype/jl/Project.toml", "prototype/jl/Manifest.toml"})


class ScalarQuotientRejected(ValueError):
    """The selected quotient's exact premises or replay are invalid."""


class ScalarQuotientUnavailable(RuntimeError):
    """The configured exact quotient runtime is unavailable."""


def component_files(kind):
    if kind not in CANDIDATE_SCHEMAS:
        raise ScalarQuotientRejected("unknown scalar quotient kind")
    return _COMMON_COMPONENT_FILES + (
        "prototype/schemas/scientific_scalar_" + kind + "_quotient_candidate_v1_candidate.schema.json",
        "prototype/autotqft/verification/scalar_coverage.py",
        "prototype/schemas/scientific_scalar_" + kind + "_coverage_candidate_v1_candidate.schema.json",
    ) + (("prototype/autotqft/verification/local_batch.py",) if kind == "braiding" else ())


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=2)
def _schema_validator(kind):
    component_files(kind)
    path = Path(_REPO) / "prototype/schemas" / (
        "scientific_scalar_" + kind + "_quotient_candidate_v1_candidate.schema.json")
    schema = CI.loads_exact_json(path.read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def candidate_id(kind, body):
    schema = CANDIDATE_SCHEMAS[kind]
    return "scalar-" + kind + "-quotient-candidate-sha256-" + _sha256(
        CI.canonical_bytes(["autotqft-scientific-scalar-" + kind + "-quotient-candidate@v1", schema, body]))


def _input_reference(resolved_input):
    document = resolved_input.document
    DOMAIN.validate_solution_domain_family_input(document)
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(
        document["input_id"], DOMAIN.SCHEMA, raw), raw


def _artifact_bytes_match(reference, raw, label):
    if not isinstance(raw, bytes):
        raise ScalarQuotientRejected(label + " bytes are not frozen")
    try:
        expected = REFERENCE.build(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarQuotientRejected(
            label + " reference is invalid") from exc
    if reference != expected:
        raise ScalarQuotientRejected(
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
            raise ScalarQuotientRejected(
                "coverage receipt has an unequal artifact identity collision")
        unique[artifact_id] = reference
    return tuple(unique.values())


def validate_fusion_coverage_dependency(resolved_input, coverage_execution):
    if not isinstance(
            coverage_execution, ReceiptEvidence):
        raise ScalarQuotientRejected(
            "global quotient requires a scalar-F C8 execution capability")
    receipt = coverage_execution.receipt
    try:
        RECEIPT.validate_scoped(receipt)
    except (TypeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            "global quotient coverage receipt is invalid") from exc
    input_reference, _input_raw = _input_reference(resolved_input)
    body = receipt["body"]
    expected_parents = sorted(
        row["object_receipt_id"]
        for row in resolved_input.document["body"]["proposal_dispositions"])
    if (
            body["verification_scope"] != "declared_solution_family" or
            body["proposition_profile"] != F_COVERAGE.PROPOSITION_PROFILE or
            body["subject"] != input_reference or
            body["outcome"] != "PROVED" or
            body["parent_receipt_ids"] != expected_parents):
        raise ScalarQuotientRejected(
            "global quotient requires the exact positive C8 parent receipt")
    receipt_raw = CI.canonical_bytes(receipt)
    receipt_reference = RECEIPT.document_reference(receipt, primary_only=False)
    _artifact_bytes_match(
        receipt_reference,
        coverage_execution.artifact_bytes(receipt_reference["artifact_id"]),
        "coverage receipt")
    for reference in _receipt_references(receipt):
        try:
            raw = coverage_execution.artifact_bytes(reference["artifact_id"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarQuotientRejected(
                "coverage execution omits receipt evidence") from exc
        _artifact_bytes_match(reference, raw, "coverage receipt evidence")
    candidate_ref = resolved_input.document["body"]["coverage_certificate_candidate"]
    candidate = F_COVERAGE.loads_candidate(
        resolved_input.artifact_bytes(candidate_ref["artifact_id"]))
    F_COVERAGE.validate_kernel(
        RECEIPT.recorded_kernel(receipt, coverage_execution.artifact_bytes,
            schema=F_COVERAGE.KERNEL_SCHEMA), candidate["body"]["coverage_route"])
    return receipt, receipt_reference, receipt_raw


def _validate_braiding_coverage_group(group, group_index):
    if not isinstance(group, dict) or set(group) != {
            "resolved_input", "coverage_execution"}:
        raise ScalarQuotientRejected(
            "joint quotient coverage group has the wrong capability fields")
    resolved_input = group["resolved_input"]
    execution = group["coverage_execution"]
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainInput):
        raise ScalarQuotientRejected(
            "joint quotient group lacks a resolved R-family input")
    if not isinstance(execution, ReceiptEvidence):
        raise ScalarQuotientRejected(
            "joint quotient group lacks a scalar-braiding C8 capability")
    receipt = execution.receipt
    try:
        RECEIPT.validate_scoped(receipt)
    except (TypeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            "joint quotient coverage receipt is invalid") from exc
    input_reference, _input_raw = _input_reference(resolved_input)
    receipt_body = receipt["body"]
    if (
            receipt_body["verification_scope"] !=
            "declared_solution_family" or
            receipt_body["proposition_profile"] !=
            R_COVERAGE.PROPOSITION_PROFILE or
            receipt_body["subject"] != input_reference or
            receipt_body["outcome"] != "PROVED"):
        raise ScalarQuotientRejected(
            "joint quotient requires the exact positive per-F R-family C8 receipt")
    receipt_reference = RECEIPT.document_reference(receipt, primary_only=False)
    receipt_raw = execution.artifact_bytes(receipt["receipt_id"])
    _artifact_bytes_match(
        receipt_reference, receipt_raw, "R-family coverage receipt")
    for reference in _receipt_references(receipt):
        try:
            raw = execution.artifact_bytes(reference["artifact_id"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarQuotientRejected(
                "coverage execution omits receipt evidence") from exc
        _artifact_bytes_match(
            reference, raw, "R-family coverage receipt evidence")

    input_body = resolved_input.document["body"]
    candidate_ref = input_body["coverage_certificate_candidate"]
    candidate_raw = resolved_input.artifact_bytes(candidate_ref["artifact_id"])
    coverage_candidate = (
        R_COVERAGE.loads_candidate(candidate_raw))
    candidate_body = coverage_candidate["body"]
    R_COVERAGE.validate_kernel(
        RECEIPT.recorded_kernel(receipt, execution.artifact_bytes,
            schema=R_COVERAGE.KERNEL_SCHEMA), candidate_body["coverage_route"])
    parent_subject = candidate_body["fusion_parent_subject"]
    parent_receipt = candidate_body["fusion_parent_receipt"]
    dispositions = {
        row["proposal_artifact"]["artifact_id"]: row
        for row in input_body["proposal_dispositions"]}
    pairs = []
    member_ids = []
    for local_index, row in enumerate(
            candidate_body["proposal_bindings"], 1):
        proposal = row["proposal_artifact"]
        disposition = dispositions.get(proposal["artifact_id"])
        if (
                disposition is None or
                disposition["proposal_artifact"] != proposal or
                disposition["outcome"] != "PROVED"):
            raise ScalarQuotientRejected(
                "R-family coverage group differs from its child dispositions")
        pairs.append({
            "group_index": group_index,
            "local_solver_index": local_index,
            "fusion_parent_subject": CI.copy_exact(parent_subject),
            "proposal_artifact": CI.copy_exact(proposal),
            "child_receipt": CI.copy_exact(disposition["object_receipt"]),
        })
        member_ids.append(proposal["artifact_id"])
    expected_parents = sorted({
        parent_receipt["artifact_id"],
        *[row["child_receipt"]["artifact_id"] for row in pairs],
    })
    if receipt_body["parent_receipt_ids"] != expected_parents:
        raise ScalarQuotientRejected(
            "R-family coverage receipt dependency closure changed")
    portable = {
        "group_index": group_index,
        "fusion_parent_subject": CI.copy_exact(parent_subject),
        "fusion_parent_receipt": CI.copy_exact(parent_receipt),
        "solution_domain_input": input_reference,
        "coverage_receipt": receipt_reference,
        "member_subject_ids": member_ids,
    }
    return portable, pairs, resolved_input, execution


def validate_braiding_coverage_groups(coverage_groups):
    if not isinstance(coverage_groups, (list, tuple)) or not coverage_groups:
        raise ScalarQuotientRejected(
            "joint quotient requires every per-F coverage capability")
    portable_groups = []
    pairs = []
    resolved = []
    parent_ids = set()
    member_ids = set()
    for index, group in enumerate(coverage_groups, 1):
        portable, local_pairs, resolved_input, execution = (
            _validate_braiding_coverage_group(group, index))
        parent_id = portable["fusion_parent_subject"]["artifact_id"]
        if parent_id in parent_ids:
            raise ScalarQuotientRejected(
                "one fusion parent has more than one R-family coverage group")
        parent_ids.add(parent_id)
        overlap = member_ids & set(portable["member_subject_ids"])
        if overlap:
            raise ScalarQuotientRejected(
                "one F/R pair belongs to more than one coverage group")
        member_ids.update(portable["member_subject_ids"])
        portable_groups.append(portable)
        pairs.extend(local_pairs)
        resolved.append((resolved_input, execution))
    for pair_index, pair in enumerate(pairs, 1):
        pair["pair_index"] = pair_index
    return portable_groups, pairs, resolved


def _validate_partition(rows, proposal_count, label):
    if any(row != sorted(row) for row in rows):
        raise ScalarQuotientRejected(label + " members are not ordered")
    if rows != sorted(rows, key=lambda row: row[0]):
        raise ScalarQuotientRejected(label + " rows are not canonical")
    flattened = [member for row in rows for member in row]
    if sorted(flattened) != list(range(1, proposal_count + 1)):
        raise ScalarQuotientRejected(
            label + " does not partition every selected presentation exactly once")


def _validate_fusion_bindings(body):
    try:
        REFERENCE.validate(body["solution_domain_input"])
        REFERENCE.validate(body["coverage_receipt"])
        for row in body["proposal_bindings"]:
            REFERENCE.validate(row["proposal_artifact"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarQuotientRejected(
            "scalar fusion quotient candidate artifact reference is invalid") from exc
    if (
            body["solution_domain_input"]["artifact_schema"] != DOMAIN.SCHEMA or
            body["coverage_receipt"]["artifact_schema"] !=
            RECEIPT.SCHEMA or
            body["quotient_ruleset"] != QUOTIENT_RULESETS["fusion"]):
        raise ScalarQuotientRejected(
            "scalar fusion quotient candidate binds another proposition")
    proposals = body["proposal_bindings"]
    if [row["solver_index"] for row in proposals] != list(
            range(1, len(proposals) + 1)):
        raise ScalarQuotientRejected(
            "scalar fusion quotient proposal indices are not consecutive")
    proposal_ids = [
        row["proposal_artifact"]["artifact_id"] for row in proposals]
    if len(proposal_ids) != len(set(proposal_ids)):
        raise ScalarQuotientRejected(
            "scalar fusion quotient candidate repeats a proposal")
    if any(
            row["proposal_artifact"]["artifact_schema"] !=
            body["presentation_profile"] for row in proposals):
        raise ScalarQuotientRejected(
            "scalar fusion quotient proposal profile changed")


def _validate_braiding_bindings(body):
    try:
        REFERENCE.validate(body["braided_family"])
        for group in body["coverage_groups"]:
            for field in (
                    "fusion_parent_subject", "fusion_parent_receipt",
                    "solution_domain_input", "coverage_receipt"):
                REFERENCE.validate(group[field])
        for pair in body["pair_bindings"]:
            for field in (
                    "fusion_parent_subject", "proposal_artifact",
                    "child_receipt"):
                REFERENCE.validate(pair[field])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarQuotientRejected(
            "scalar braiding quotient has an invalid artifact reference") from exc
    if (
            body["braided_family"]["artifact_schema"] != DOMAIN.FAMILY_SCHEMA or
            body["member_proposition_profile"] !=
            R_COVERAGE.MEMBER_PROPOSITION_PROFILE or
            body["equivalence_profile"] != EQUIVALENCE_PROFILE or
            body["quotient_ruleset"] != QUOTIENT_RULESETS["braiding"]):
        raise ScalarQuotientRejected(
            "scalar braiding quotient binds another proposition")
    groups = body["coverage_groups"]
    if [row["group_index"] for row in groups] != list(
            range(1, len(groups) + 1)):
        raise ScalarQuotientRejected(
            "coverage group indices are not consecutive")
    if len({
            row["fusion_parent_subject"]["artifact_id"]
            for row in groups}) != len(groups):
        raise ScalarQuotientRejected(
            "one fusion parent is repeated across coverage groups")
    pairs = body["pair_bindings"]
    if [row["pair_index"] for row in pairs] != list(
            range(1, len(pairs) + 1)):
        raise ScalarQuotientRejected(
            "joint pair indices are not consecutive")
    pair_ids = [row["proposal_artifact"]["artifact_id"] for row in pairs]
    if len(pair_ids) != len(set(pair_ids)):
        raise ScalarQuotientRejected(
            "joint quotient repeats an F/R presentation")
    by_group = {row["group_index"]: row for row in groups}
    observed_members = {index: [] for index in by_group}
    for pair in pairs:
        group = by_group.get(pair["group_index"])
        if group is None:
            raise ScalarQuotientRejected(
                "joint pair names an absent coverage group")
        observed_members[pair["group_index"]].append(
            pair["proposal_artifact"]["artifact_id"])
        if pair["fusion_parent_subject"] != group[
                "fusion_parent_subject"]:
            raise ScalarQuotientRejected(
                "joint pair names the wrong fusion parent")
    for group_index, group in by_group.items():
        local = [
            pair for pair in pairs if pair["group_index"] == group_index]
        if (
                [pair["local_solver_index"] for pair in local] !=
                list(range(1, len(local) + 1)) or
                observed_members[group_index] != group["member_subject_ids"]):
            raise ScalarQuotientRejected(
                "coverage group member order differs from pair bindings")


def _validate_quotient_claim(claim, proposal_count):
    classes = claim["gauge_classes"]
    orbits = claim["orbits"]
    _validate_partition(classes, proposal_count, "gauge-class partition")
    _validate_partition(orbits, proposal_count, "orbit partition")
    orbit_of = {
        member: orbit_index
        for orbit_index, orbit in enumerate(orbits, 1)
        for member in orbit}
    if any(len({orbit_of[member] for member in row}) != 1 for row in classes):
        raise ScalarQuotientRejected(
            "one gauge class crosses claimed Aut(N) orbits")
    automorphisms = claim["automorphisms"]
    label_counts = {len(row) for row in automorphisms}
    if len(label_counts) != 1:
        raise ScalarQuotientRejected(
            "claimed automorphisms use different label bases")
    edges = claim["membership_witnesses"]
    expected_pairs = [
        (class_index, automorphism_index)
        for class_index in range(1, len(classes) + 1)
        for automorphism_index in range(1, len(automorphisms) + 1)]
    actual_pairs = [
        (row["source_class"], row["automorphism"]) for row in edges]
    if actual_pairs != expected_pairs:
        raise ScalarQuotientRejected(
            "membership witnesses do not account for every class action once")
    for row in edges:
        source_class = row["source_class"]
        target_class = row["target_class"]
        if not 1 <= target_class <= len(classes):
            raise ScalarQuotientRejected(
                "membership witness target class is out of range")
        if (
                row["source"] != classes[source_class - 1][0] or
                row["target"] != classes[target_class - 1][0]):
            raise ScalarQuotientRejected(
                "membership witness does not name canonical class representatives")
    if claim["route"] == "trivial" and (
            proposal_count != 1 or classes != [[1]] or orbits != [[1]]):
        raise ScalarQuotientRejected(
            "trivial quotient claim is not the one-member partition")


def validate_candidate(kind, document):
    """Validate one explicit F or joint F/R candidate, never infer its authority."""
    try:
        CI.canonical_bytes(document)
        _schema_validator(kind).validate(document)
    except (TypeError, ValueError, jsonschema.ValidationError, jsonschema.SchemaError) as exc:
        raise ScalarQuotientRejected("scalar quotient candidate structural contract failed") from exc
    body = document["body"]
    if (document["candidate_id"] != candidate_id(kind, body) or
            body["authority"] != CANDIDATE_AUTHORITIES[kind]):
        raise ScalarQuotientRejected("scalar quotient candidate identity or authority changed")
    if kind == "fusion":
        _validate_fusion_bindings(body)
        count = len(body["proposal_bindings"])
    else:
        _validate_braiding_bindings(body)
        count = len(body["pair_bindings"])
    _validate_quotient_claim(body["quotient_claim"], count)
    return document


def loads_candidate(kind, raw):
    return validate_candidate(kind, CI.loads_canonical_document(raw, "scalar quotient candidate"))


def _candidate_reference(candidate):
    raw = CI.canonical_bytes(candidate)
    return REFERENCE.build(candidate["candidate_id"], candidate["schema"], raw)


def build_scalar_fusion_quotient_candidate(
        resolved_input, coverage_execution, quotient_claim):
    """Freeze one no-verdict quotient proposal over an exact positive C8 parent."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainInput):
        raise ScalarQuotientRejected(
            "quotient candidate requires a resolved solution-domain input")
    if resolved_input.c8_replay_readiness != DOMAIN.READY:
        raise ScalarQuotientRejected(
            "quotient candidate cannot use nonterminal proposal dispositions")
    _coverage_receipt, coverage_reference, _coverage_raw = (
        validate_fusion_coverage_dependency(resolved_input, coverage_execution))
    input_reference, _input_raw = _input_reference(resolved_input)
    input_body = resolved_input.document["body"]
    request_raw = resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"])
    try:
        request = COMPLETION.loads_exact_document(request_raw)
    except (TypeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            "quotient candidate solver request is invalid") from exc
    if request["body"]["equivalence_profile"] != "fusion-equivalence@v1":
        raise ScalarQuotientRejected(
            "quotient candidate requires the scalar fusion equivalence profile")
    coverage_raw = resolved_input.artifact_bytes(
        input_body["coverage_certificate_candidate"]["artifact_id"])
    coverage_candidate = (
        F_COVERAGE.loads_candidate(coverage_raw))
    proposal_bindings = CI.copy_exact(
        coverage_candidate["body"]["proposal_bindings"])
    if any(
            row["outcome"] != "PROVED"
            for row in input_body["proposal_dispositions"]):
        raise ScalarQuotientRejected(
            "scalar fusion quotient requires every covered proposal positive")
    if not isinstance(quotient_claim, dict) or (
            quotient_claim.get("certified") is not True or
            quotient_claim.get("equivalence") != QUOTIENT_RULESETS["fusion"]):
        raise ScalarQuotientRejected(
            "quotient producer did not assert the selected exact ruleset")
    required = {
        "route", "gauge_classes", "orbits", "automorphisms",
        "membership_witnesses",
    }
    if not required.issubset(quotient_claim):
        raise ScalarQuotientRejected(
            "quotient producer omitted exact partition evidence")
    core_claim = {
        key: CI.copy_exact(quotient_claim[key]) for key in sorted(required)}
    body = {
        "authority": CANDIDATE_AUTHORITIES["fusion"],
        "solution_domain_input": input_reference,
        "coverage_receipt": coverage_reference,
        "presentation_profile": request["body"]["presentation_profile"],
        "member_proposition_profile": input_body[
            "member_proposition_profile"],
        "equivalence_profile": request["body"]["equivalence_profile"],
        "quotient_ruleset": QUOTIENT_RULESETS["fusion"],
        "proposal_bindings": proposal_bindings,
        "quotient_claim": core_claim,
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
        "schema": CANDIDATE_SCHEMAS["fusion"],
        "canonicalizer": CANDIDATE_CANONICALIZER,
        "digest_algorithm": CANDIDATE_DIGEST_ALGORITHM,
        "candidate_id": candidate_id("fusion", body),
        "body": body,
    }
    return validate_candidate("fusion", document)


def build_scalar_braiding_quotient_candidate(
        resolved_braided_family, coverage_groups, quotient_claim):
    """Freeze one untrusted joint quotient over complete per-F R covers."""
    if not isinstance(
            resolved_braided_family, DOMAIN.ResolvedFrozenParentFamily):
        raise ScalarQuotientRejected(
            "joint quotient requires a resolved positive braided family")
    if resolved_braided_family.member_proposition_profile != (
            R_COVERAGE.MEMBER_PROPOSITION_PROFILE):
        raise ScalarQuotientRejected(
            "joint quotient family has another object proposition")
    portable_groups, pair_bindings, _resolved = validate_braiding_coverage_groups(
        coverage_groups)
    family_ids = set(resolved_braided_family.member_ids)
    pair_ids = {
        row["proposal_artifact"]["artifact_id"] for row in pair_bindings}
    if family_ids != pair_ids:
        raise ScalarQuotientRejected(
            "global braided family differs from the union of per-F covers")
    presentation_profiles = {
        row["proposal_artifact"]["artifact_schema"] for row in pair_bindings}
    if len(presentation_profiles) != 1:
        raise ScalarQuotientRejected(
            "joint quotient pairs use multiple presentation profiles")
    if not isinstance(quotient_claim, dict) or (
            quotient_claim.get("certified") is not True or
            quotient_claim.get("equivalence") != QUOTIENT_RULESETS["braiding"] or
            quotient_claim.get("gauge_action_ruleset") !=
            "equivalence@v1-joint-fr-gauge@2"):
        raise ScalarQuotientRejected(
            "joint quotient producer did not assert the selected exact ruleset")
    required = {
        "route", "gauge_classes", "orbits", "automorphisms",
        "membership_witnesses",
    }
    if not required.issubset(quotient_claim):
        raise ScalarQuotientRejected(
            "joint quotient producer omitted exact partition evidence")
    core_claim = {
        key: CI.copy_exact(quotient_claim[key]) for key in sorted(required)}
    body = {
        "authority": CANDIDATE_AUTHORITIES["braiding"],
        "braided_family": resolved_braided_family.manifest_reference(),
        "presentation_profile": next(iter(presentation_profiles)),
        "member_proposition_profile": R_COVERAGE.MEMBER_PROPOSITION_PROFILE,
        "equivalence_profile": EQUIVALENCE_PROFILE,
        "quotient_ruleset": QUOTIENT_RULESETS["braiding"],
        "coverage_groups": portable_groups,
        "pair_bindings": pair_bindings,
        "quotient_claim": core_claim,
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
        "schema": CANDIDATE_SCHEMAS["braiding"],
        "canonicalizer": CANDIDATE_CANONICALIZER,
        "digest_algorithm": CANDIDATE_DIGEST_ALGORITHM,
        "candidate_id": candidate_id("braiding", body),
        "body": body,
    }
    return validate_candidate("braiding", document)


def snapshot_implementation(kind):
    sources = {path: (Path(_REPO) / path).read_bytes() for path in component_files(kind)}
    component_profile = ("scalar-fusion-global-quotient" if kind == "fusion" else "scalar-braiding-quotient")
    rows = [dict(logical_name=path, artifact=REFERENCE.source_component_reference(
        path, raw, profile=component_profile)) for path, raw in sorted(sources.items())]
    body = {
        "authority": IMPLEMENTATION_AUTHORITIES[kind],
        "implementation_profile": (
            "covered-parent-scalar-character-lattice-global-quotient@v1" if kind == "fusion" else
            "fresh-exact-scalar-joint-fr-global-quotient@v1"),
        "components": rows,
        "unknown_coordinates_selected": False, "solver_invoked": False,
        "exact_global_quotient_authority": True, "object_validity_recomputed": False,
        "category_identity_authority": False, "admission_authority": False,
        "writer_authority": False, "product_authority": False,
    }
    if kind == "fusion":
        body.update(parent_object_receipts_consumed=True, parent_c8_coverage_receipt_consumed=True,
                    solution_family_coverage_recomputed=False)
    else:
        body.update(fusion_parent_receipts_consumed=True, braided_child_receipts_consumed=True,
                    per_parent_coverage_receipts_consumed=True, per_parent_coverage_recomputed=False,
                    pairwise_object_verification_invoked=False)
    identifier = "scalar-" + kind + "-global-quotient-implementation-sha256-" + _sha256(
        CI.canonical_bytes(["autotqft-scalar-" + kind + "-global-quotient-implementation@v1", body]))
    document = dict(schema=IMPLEMENTATION_SCHEMAS[kind], canonicalizer=CANDIDATE_CANONICALIZER,
                    digest_algorithm=CANDIDATE_DIGEST_ALGORITHM, implementation_id=identifier, body=body)
    raw = CI.canonical_bytes(document)
    reference = REFERENCE.build(identifier, document["schema"], raw)
    closure = sorted((row["artifact"] for row in rows), key=lambda ref: ref["artifact_id"])
    return document, raw, reference, closure, sources


_NOT_RECOMPUTED = {
    "fusion": ("object_validity_recomputed", "solution_family_coverage_recomputed"),
    "braiding": ("fusion_validity_recomputed", "braided_child_validity_recomputed", "per_parent_coverage_recomputed"),
}
_FALSE_KERNEL_FLAGS = (
    "unknown_coordinates_selected", "solver_invoked", "heuristic_pruning_used",
    "pairwise_object_verification_invoked", "category_identity_computed", "writer_invoked")


def _implementation_failure(kind, detail):
    return dict(schema=KERNEL_SCHEMAS[kind], scope=KERNEL_SCOPES[kind],
                outcome="IMPLEMENTATION_FAILURE", detail=detail,
                checks={"process_result_available": False}, quotient=None,
                exact_equivalence_relation_replayed=False, global_quotient_replayed=False,
                **dict.fromkeys(_FALSE_KERNEL_FLAGS + _NOT_RECOMPUTED[kind], False))


def _run_kernel(kind, candidate_raw, presentation_raws, runtime_attestation, *,
                implementation_snapshot, environment, domain_raw=None):
    try:
        resolved = PROCESS.resolve_configured_julia_process(environment, repo=_REPO)
    except PROCESS.ExactBackendProcessConfigurationError:
        return _implementation_failure(kind, "the configured exact quotient runtime is unavailable")
    folder, stem = ("proposals", "proposal") if kind == "fusion" else ("pairs", "pair")
    files = {
        "quotient-candidate.json": candidate_raw,
        "runtime-attestation.json": CI.canonical_bytes(runtime_attestation),
        **{folder + "/" + stem + "-%06d.json" % index: raw
           for index, raw in enumerate(presentation_raws, 1)},
        **{"jl/" + path.removeprefix("prototype/jl/"): implementation_snapshot[path]
           for path in _JULIA_SNAPSHOT_FILES},
    }
    if kind == "fusion":
        files["coordinate-domain.spec.json"] = domain_raw
    with PROCESS.staged_julia_inputs(files, prefix="autotqft-scalar-quotient-") as root:
        root = Path(root)
        # Empty R groups are represented by their C8 accounting, never lost by
        # an absent transport directory. The native quotient keeps its domain.
        (root / folder).mkdir(exist_ok=True)
        output = root / "quotient-kernel.json"
        arguments = ([root / "coordinate-domain.spec.json"] if kind == "fusion" else []) + [
            root / "quotient-candidate.json", root / folder,
            root / "runtime-attestation.json", output]
        try:
            completed = subprocess.run(
                resolved.command(root / "jl/scientific_scalar_quotient_driver.jl", kind, *arguments),
                cwd=_REPO, env=environment, check=False,
                stdout=subprocess.DEVNULL, stderr=None)
        except OSError:
            return _implementation_failure(kind, "the exact quotient process could not start")
        if completed.returncode != 0 or not output.is_file():
            return _implementation_failure(kind, "the exact quotient process did not emit a result")
        try:
            return CI.loads_exact_json(output.read_bytes().decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return _implementation_failure(kind, "the exact quotient result was not exact JSON")


def validate_kernel(kind, kernel, expected_claim=None):
    false_flags = _FALSE_KERNEL_FLAGS + _NOT_RECOMPUTED[kind]
    required = {"schema", "scope", "outcome", "detail", "checks", "quotient",
                "exact_equivalence_relation_replayed", "global_quotient_replayed", *false_flags}
    if not isinstance(kernel, dict) or set(kernel) != required:
        raise ScalarQuotientRejected("scalar quotient kernel fields changed")
    if kernel["schema"] != KERNEL_SCHEMAS[kind] or kernel["scope"] != KERNEL_SCOPES[kind]:
        raise ScalarQuotientRejected("scalar quotient kernel scope changed")
    if kernel["outcome"] not in _OUTCOMES:
        raise ScalarQuotientRejected("scalar quotient kernel outcome is unknown")
    if not isinstance(kernel["detail"], str) or not kernel["detail"]:
        raise ScalarQuotientRejected("scalar quotient kernel detail is absent")
    checks = kernel["checks"]
    if (not isinstance(checks, dict) or not checks or
            any(not isinstance(k, str) or not isinstance(v, bool) for k, v in checks.items())):
        raise ScalarQuotientRejected("scalar quotient checks are not exact booleans")
    if any(kernel[field] is not False for field in false_flags):
        raise ScalarQuotientRejected("scalar quotient crossed authority")
    if kernel["outcome"] == "PROVED":
        if (kernel["quotient"] is None or not all(checks.values()) or
                kernel["exact_equivalence_relation_replayed"] is not True or
                kernel["global_quotient_replayed"] is not True):
            raise ScalarQuotientRejected("positive quotient lacks complete exact replay")
    elif (kernel["exact_equivalence_relation_replayed"] is not False or
          kernel["global_quotient_replayed"] is not False):
        raise ScalarQuotientRejected("non-positive quotient claims exact closure")
    if kind == "fusion" and (
            expected_claim is None or
            (kernel["quotient"] is not None and kernel["quotient"] != expected_claim)):
        raise ScalarQuotientRejected("scalar fusion quotient differs from the expected complete claim")
    return kernel


def _runtime_reference(runtime):
    raw = CI.canonical_bytes(runtime)
    return REFERENCE.build(
        runtime["attestation_id"], RUNTIME.SCHEMA, raw), raw


def _kernel_reference(kind, kernel):
    raw = CI.canonical_bytes(kernel)
    return REFERENCE.build(
        "scalar-" + kind + "-global-quotient-kernel-sha256-" + _sha256(raw), KERNEL_SCHEMAS[kind], raw), raw


def _deduplicate_references(references):
    unique = {}
    for reference in references:
        artifact_id = reference["artifact_id"]
        prior = unique.get(artifact_id)
        if prior is not None and prior != reference:
            raise ScalarQuotientRejected(
                "global quotient evidence has an unequal identity collision")
        unique[artifact_id] = reference
    return sorted(
        unique.values(), key=lambda reference: reference["artifact_id"])


def _execute_quotient(kind, candidate, presentation_raws, *, subject, bindings,
                      coverage_references, parent_receipt_ids, artifacts,
                      environment, domain_raw=None):
    """Execute one fully bound quotient; F and joint F/R keep distinct premises."""
    candidate_raw = CI.canonical_bytes(candidate)
    candidate_ref = _candidate_reference(candidate)
    (implementation, implementation_raw, implementation_reference,
     component_closure, implementation_snapshot) = snapshot_implementation(kind)
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(
        environment, registry_raw=implementation_snapshot[
            "prototype/theory_boundary_registry.json"])
    context = ("scalar_fusion_global_quotient_replay_process" if kind == "fusion" else
               "scalar_braiding_global_joint_quotient_replay_process")
    try:
        runtime = RUNTIME.observe(
            scientific_environment, observation_context=context,
            operational_timeout_seconds=None, repo=_REPO)
    except (OSError, ValueError) as exc:
        raise ScalarQuotientUnavailable(
            "the exact scalar quotient runtime could not be attested") from exc
    runtime_reference, runtime_raw = _runtime_reference(runtime)
    kernel = _run_kernel(
        kind, candidate_raw, presentation_raws, runtime, domain_raw=domain_raw,
        implementation_snapshot=implementation_snapshot, environment=scientific_environment)
    validate_kernel(kind, kernel, candidate["body"]["quotient_claim"])
    kernel_reference, kernel_raw = _kernel_reference(kind, kernel)
    if kind == "fusion":
        predicate_ids = ("covered_family_and_quotient_binding", "global_equivalence_relation",
                         "solution_family_coverage_dependency")
        propositions = ("exact-covered-family-quotient-candidate-binding@v1",
                        "exact-scalar-autn-gauge-presentation-partition@v1",
                        F_COVERAGE.PROPOSITION_PROFILE)
    else:
        predicate_ids = ("covered_joint_family_binding", "joint_equivalence_relation",
                         "global_joint_quotient")
        propositions = ("exact-covered-f-parent-r-family-and-pair-binding@v1",
                        PROPOSITION_PROFILES[kind], PROPOSITION_PROFILES[kind])
    predicate_plan = [dict(
        predicate_id=predicate_id, cost_class=cost, proposition=proposition,
        depends_on=[] if i == 0 else [predicate_ids[i - 1]])
        for i, (predicate_id, cost, proposition) in enumerate(zip(
            predicate_ids, ("C0_contract_bytes", "C7_identity_equivalence", "C8_set_claims"),
            propositions))]
    execution_trace = [
        dict(predicate_id=predicate_ids[0], outcome="PROVED",
             evidence_artifacts=_deduplicate_references(bindings)),
        dict(predicate_id=predicate_ids[1], outcome=kernel["outcome"],
             evidence_artifacts=[kernel_reference])]
    if kernel["outcome"] == "PROVED":
        execution_trace.append(dict(
            predicate_id=predicate_ids[2], outcome="PROVED",
            evidence_artifacts=sorted(coverage_references,
                                     key=lambda reference: reference["artifact_id"])))
    receipt = RECEIPT.build_equivalence_certificate_receipt(
        verification_scope="global_presentation_quotient", subject=subject,
        proposition_profile=PROPOSITION_PROFILES[kind],
        verification_route_profile=VERIFICATION_ROUTE_PROFILES[kind],
        runtime_contract=runtime_reference, implementation=implementation_reference,
        component_closure=component_closure, parent_receipt_ids=sorted(parent_receipt_ids),
        predicate_plan=predicate_plan, execution_trace=execution_trace,
        outcome=kernel["outcome"], fresh_process=True)
    return ReceiptEvidence(
        receipt, *artifacts,
        [(candidate_ref["artifact_id"], candidate_raw),
         (runtime_reference["artifact_id"], runtime_raw),
         (implementation_reference["artifact_id"], implementation_raw),
         (kernel_reference["artifact_id"], kernel_raw)],
        ((row["artifact"]["artifact_id"], implementation_snapshot[row["logical_name"]])
         for row in implementation["body"]["components"]))


def execute_scalar_fusion_global_quotient(
        resolved_input, coverage_execution, quotient_candidate, *,
        environment=None):
    """Replay C7 globally and consume, rather than recompute, positive C8."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainInput):
        raise ScalarQuotientRejected(
            "global quotient requires a resolved solution-domain input")
    if resolved_input.c8_replay_readiness != DOMAIN.READY:
        raise ScalarQuotientRejected(
            "global quotient cannot use nonterminal proposal dispositions")
    input_document = resolved_input.document
    input_body = input_document["body"]
    if any(
            row["outcome"] != "PROVED"
            for row in input_body["proposal_dispositions"]):
        raise ScalarQuotientRejected(
            "scalar fusion global quotient requires every proposal positive")
    coverage_receipt, coverage_reference, coverage_raw = (
        validate_fusion_coverage_dependency(resolved_input, coverage_execution))
    candidate = validate_candidate("fusion", quotient_candidate)
    candidate_ref = _candidate_reference(candidate)
    input_reference, input_raw = _input_reference(resolved_input)
    candidate_body = candidate["body"]
    if (
            candidate_body["solution_domain_input"] != input_reference or
            candidate_body["coverage_receipt"] != coverage_reference or
            candidate_body["member_proposition_profile"] !=
            input_body["member_proposition_profile"]):
        raise ScalarQuotientRejected(
            "global quotient candidate differs from its exact C8 parent chain")

    request_raw = resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"])
    try:
        request = COMPLETION.loads_exact_document(request_raw)
    except (TypeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            "global quotient request bytes are invalid") from exc
    request_body = request["body"]
    if (
            request_body["presentation_profile"] !=
            candidate_body["presentation_profile"] or
            request_body["equivalence_profile"] !=
            candidate_body["equivalence_profile"]):
        raise ScalarQuotientRejected(
            "global quotient candidate changed the solver profiles")
    coverage_candidate_raw = resolved_input.artifact_bytes(
        input_body["coverage_certificate_candidate"]["artifact_id"])
    coverage_candidate = (
        F_COVERAGE.loads_candidate(
            coverage_candidate_raw))
    if candidate_body["proposal_bindings"] != coverage_candidate[
            "body"]["proposal_bindings"]:
        raise ScalarQuotientRejected(
            "global quotient family order differs from the C8 family")

    domain_reference = request_body["exact_coordinate_domain"]
    domain_raw = resolved_input.artifact_bytes(domain_reference["artifact_id"])
    proposal_raw_in_order = [
        resolved_input.artifact_bytes(
            row["proposal_artifact"]["artifact_id"])
        for row in candidate_body["proposal_bindings"]]
    c0_evidence = [
        candidate_ref,
        input_reference,
        coverage_reference,
        input_body["solver_request"],
        input_body["solver_proposal_bundle"],
        input_body["frozen_positive_family"],
        domain_reference,
        *[row["proposal_artifact"]
          for row in input_body["proposal_dispositions"]],
        *[row["object_receipt"]
          for row in input_body["proposal_dispositions"]],
    ]
    parent_receipt_ids = {
        coverage_receipt["receipt_id"],
        *[
            row["object_receipt_id"]
            for row in input_body["proposal_dispositions"]
        ],
    }
    return _execute_quotient(
        "fusion", candidate, proposal_raw_in_order, domain_raw=domain_raw,
        subject=candidate_ref, bindings=c0_evidence, coverage_references=[coverage_reference],
        parent_receipt_ids=parent_receipt_ids, environment=environment,
        artifacts=(
            ((key, source.artifact_bytes(key))
             for source in (resolved_input, coverage_execution) for key in source.artifact_ids),
            [(input_reference["artifact_id"], input_raw),
             (coverage_reference["artifact_id"], coverage_raw)]))


def _validated_execution_receipt(execution, expected_type, label):
    if not isinstance(execution, expected_type):
        raise ScalarQuotientRejected(
            label + " lacks its process-local execution capability")
    receipt = execution.receipt
    try:
        RECEIPT.validate_scoped(receipt)
    except (TypeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            label + " receipt is invalid") from exc
    receipt_reference = RECEIPT.document_reference(receipt, primary_only=False)
    try:
        receipt_raw = execution.artifact_bytes(receipt["receipt_id"])
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarQuotientRejected(
            label + " execution omits its receipt bytes") from exc
    _artifact_bytes_match(receipt_reference, receipt_raw, label + " receipt")
    for reference in _receipt_references(receipt):
        try:
            raw = execution.artifact_bytes(reference["artifact_id"])
        except (TypeError, ValueError, KeyError) as exc:
            raise ScalarQuotientRejected(
                label + " execution omits receipt evidence") from exc
        _artifact_bytes_match(reference, raw, label + " receipt evidence")
    return receipt, receipt_reference


def _empty_terminal(execution):
    receipt, receipt_reference = _validated_execution_receipt(
        execution, ReceiptEvidence,
        "empty R-locus")
    receipt_body = receipt["body"]
    if (
            receipt_body["verification_scope"] != "declared_empty_locus" or
            receipt_body["proposition_profile"] !=
            R_COVERAGE.EMPTY_PROPOSITION_PROFILE or
            receipt_body["outcome"] != "PROVED" or
            len(receipt_body["parent_receipt_ids"]) != 1):
        raise ScalarQuotientRejected(
            "empty terminal is not a positive exact R-locus receipt")
    R_COVERAGE.validate_kernel(
        RECEIPT.recorded_kernel(receipt, execution.artifact_bytes,
            schema=R_COVERAGE.KERNEL_SCHEMA), "replayed_hexagon_empty_witness")
    bundle_reference = receipt_body["subject"]
    subject_raw = execution.artifact_bytes(bundle_reference["artifact_id"])
    try:
        subject = CI.loads_exact_json(subject_raw.decode("utf-8"))
        if subject.get("schema") == DOMAIN.EMPTY_SCHEMA:
            empty_input = DOMAIN.loads_exact_empty_solution_domain_input(
                subject_raw)
            empty_body = empty_input["body"]
            request_reference = empty_body["solver_request"]
            bundle_reference = empty_body["solver_proposal_bundle"]
            candidate_reference = empty_body[
                "coverage_certificate_candidate"]
            expected_parent_subject = empty_body["fusion_parent_subject"]
            expected_parent_receipt = empty_body["fusion_parent_receipt"]
            post_archive = True
        else:
            empty_input = None
            request_reference = subject["body"]["request_reference"]
            candidate_reference = None
            expected_parent_subject = None
            expected_parent_receipt = None
            post_archive = False
        request_raw = execution.artifact_bytes(request_reference["artifact_id"])
        bundle_raw = execution.artifact_bytes(bundle_reference["artifact_id"])
        request = COMPLETION.loads_exact_document(request_raw)
        bundle = COMPLETION.loads_exact_document(
            bundle_raw, request=request)
    except (UnicodeDecodeError, TypeError, ValueError, KeyError) as exc:
        raise ScalarQuotientRejected(
            "empty terminal request or bundle is not exactly resolved") from exc
    certificates = bundle["body"]["certificate_candidates"]
    if post_archive:
        if (
                certificates or empty_body["coverage_candidate_binding"] !=
                    DOMAIN.POST_ARCHIVE_CANDIDATE):
            raise ScalarQuotientRejected(
                "post-archive empty terminal changed candidate provenance")
    else:
        if len(certificates) != 1 or certificates[0][
                "certificate_kind"] != "empty_locus":
            raise ScalarQuotientRejected(
                "empty terminal bundle does not select exactly one empty claim")
        candidate_reference = certificates[0]["artifact"]
    candidate_raw = execution.artifact_bytes(
        candidate_reference["artifact_id"])
    candidate = R_COVERAGE.loads_candidate(
        candidate_raw)
    candidate_body = candidate["body"]
    if (
            R_COVERAGE.candidate_reference(candidate) != candidate_reference or
            candidate_body["solver_request"] != request_reference or
            candidate_body["coverage_route"] !=
            "replayed_hexagon_empty_witness" or
            candidate_body["proposal_bindings"] or
            receipt_body["parent_receipt_ids"] != [
                candidate_body["fusion_parent_receipt"]["artifact_id"]] or
            (post_archive and (
                candidate_body["fusion_parent_subject"] !=
                    expected_parent_subject or
                candidate_body["fusion_parent_receipt"] !=
                    expected_parent_receipt))):
        raise ScalarQuotientRejected(
            "empty terminal is detached from its exact F parent")
    return {
        "fusion_parent_subject": CI.copy_exact(
            candidate_body["fusion_parent_subject"]),
        "fusion_parent_receipt": CI.copy_exact(
            candidate_body["fusion_parent_receipt"]),
        "terminal_kind": "empty_locus",
        "terminal_receipt": receipt_reference,
    }, execution


def _positive_terminals(coverage_groups):
    if not isinstance(coverage_groups, (list, tuple)):
        raise ScalarQuotientRejected(
            "positive R-domain groups are not an exact list")
    if not coverage_groups:
        return [], [], [], []
    try:
        portable_groups, pairs, resolved = validate_braiding_coverage_groups(
            coverage_groups)
    except (TypeError, ValueError, KeyError) as exc:
        raise ScalarQuotientRejected(
            "positive R-domain groups failed their exact receipt contract") from exc
    terminals = [{
        "fusion_parent_subject": CI.copy_exact(
            group["fusion_parent_subject"]),
        "fusion_parent_receipt": CI.copy_exact(
            group["fusion_parent_receipt"]),
        "terminal_kind": "nonempty_solution_family",
        "terminal_receipt": CI.copy_exact(group["coverage_receipt"]),
    } for group in portable_groups]
    return terminals, portable_groups, pairs, resolved


def _validated_positive_quotient(joint_quotient_execution, groups, pairs):
    if not groups:
        if joint_quotient_execution is not None:
            raise ScalarQuotientRejected(
                "an all-empty R-domain family cannot carry a positive quotient")
        return None, None, None
    receipt, receipt_reference = _validated_execution_receipt(
        joint_quotient_execution, ReceiptEvidence,
        "global joint F/R quotient")
    body = receipt["body"]
    if (
            body["verification_scope"] != "global_presentation_quotient" or
            body["proposition_profile"] != PROPOSITION_PROFILES["braiding"] or
            body["outcome"] != "PROVED"):
        raise ScalarQuotientRejected(
            "positive pairs lack a proved global joint F/R quotient")
    validate_kernel("braiding",
        RECEIPT.recorded_kernel(receipt, joint_quotient_execution.artifact_bytes,
            schema=KERNEL_SCHEMAS["braiding"]))
    family_reference = body["subject"]
    family_raw = joint_quotient_execution.artifact_bytes(
        family_reference["artifact_id"])
    family = DOMAIN.loads_exact_frozen_parent_family(family_raw)
    if (
            family_reference != REFERENCE.build(
                family["manifest_id"], DOMAIN.FAMILY_SCHEMA, family_raw) or
            family["body"]["member_proposition_profile"] !=
            R_COVERAGE.MEMBER_PROPOSITION_PROFILE or
            {row["subject"]["artifact_id"] for row in
             family["body"]["members"]} != {
                 pair["proposal_artifact"]["artifact_id"] for pair in pairs}):
        raise ScalarQuotientRejected(
            "global quotient subject differs from the positive F/R pair union")
    expected_parent_ids = sorted({
        *[group["fusion_parent_receipt"]["artifact_id"] for group in groups],
        *[group["coverage_receipt"]["artifact_id"] for group in groups],
        *[pair["child_receipt"]["artifact_id"] for pair in pairs],
    })
    if body["parent_receipt_ids"] != expected_parent_ids:
        raise ScalarQuotientRejected(
            "global quotient dependency closure differs from the positive pairs")
    return family_reference, receipt_reference, joint_quotient_execution


def terminal_braiding_partition(
        resolved_fusion_family, positive_coverage_groups,
        empty_domain_executions, joint_quotient_execution=None):
    """Check every supplied F parent's terminal R domain and positive quotient.

    This is exact receipt/evidence and finite-set accounting, not algebra or
    another proof execution. Return the complete checked partition directly;
    no runtime probe, re-attestation, new receipt or product authority follows.
    The supplied F family need not exhaust any ambient completion problem.
    """
    if not isinstance(
            resolved_fusion_family, DOMAIN.ResolvedFrozenParentFamily):
        raise ScalarQuotientRejected(
            "braiding-domain accounting requires a resolved F-parent family")
    if resolved_fusion_family.member_proposition_profile != (
            R_COVERAGE.PARENT_PROPOSITION_PROFILE):
        raise ScalarQuotientRejected(
            "braiding-domain accounting requires fusion-category parents")
    manifest = resolved_fusion_family.manifest_document()
    family_reference = resolved_fusion_family.manifest_reference()
    members = CI.copy_exact(manifest["body"]["members"])
    member_by_subject = {
        row["subject"]["artifact_id"]: row for row in members}

    positive, groups, pairs, _ = _positive_terminals(
        positive_coverage_groups)
    if not isinstance(empty_domain_executions, (list, tuple)):
        raise ScalarQuotientRejected(
            "empty R-domain executions are not an exact list")
    empty = []
    for execution in empty_domain_executions:
        row, _ = _empty_terminal(execution)
        empty.append(row)
    terminals = positive + empty
    terminals.sort(key=lambda row: row["fusion_parent_subject"]["artifact_id"])
    if len({row["terminal_receipt"]["artifact_id"] for row in terminals}) != len(
            terminals):
        raise ScalarQuotientRejected(
            "one terminal receipt was assigned to more than one F parent")
    if len({row["fusion_parent_subject"]["artifact_id"] for row in terminals}) != len(terminals):
        raise ScalarQuotientRejected("more than one terminal R domain names the same F parent")
    for terminal in terminals:
        subject_id = terminal["fusion_parent_subject"]["artifact_id"]
        member = member_by_subject.get(subject_id)
        if member is None or (
                terminal["fusion_parent_subject"] != member["subject"] or
                terminal["fusion_parent_receipt"] != member["parent_receipt"]):
            raise ScalarQuotientRejected(
                "one terminal receipt is outside the frozen F family")
    if {row["fusion_parent_subject"]["artifact_id"] for row in terminals} != set(
            member_by_subject):
        raise ScalarQuotientRejected(
            "terminal receipts do not partition every frozen F parent")
    positive_family, quotient_receipt, _ = (
        _validated_positive_quotient(
            joint_quotient_execution, groups, pairs))
    return {
        "authority": (
            "frozen_f_family_terminal_r_domain_accounting_input_no_algebra_no_identity_no_writer"),
        "fusion_parent_family": family_reference,
        "fusion_parent_members": members,
        "terminal_domains": terminals,
        "positive_braided_family": positive_family,
        "global_joint_quotient_receipt": quotient_receipt,
        "accounting_semantics": (
            "exactly_one_terminal_r_domain_receipt_per_supplied_f_parent_"
            "positive_pairs_quotiented_once"),
        "scientific_verdict": "NONE",
        "solution_family_exhaustion_authority": False,
        "exact_equivalence_authority": False,
        "category_identity_authority": False,
        "admission_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def validate_recorded_braiding_partition(execution, checked_partition):
    """Bind a historical accounting receipt to a separately checked partition.

    Original R4 archives retain their input envelope and receipt. Reconstruct
    only that immutable wire form for comparison; do not execute its producer,
    re-attest its runtime, rewrite the archive or infer missing algebra.
    ``checked_partition`` comes from ``terminal_braiding_partition`` over the
    actual complete parent/coverage/quotient evidence, not a summary count.
    """
    receipt, _ = _validated_execution_receipt(
        execution, ReceiptEvidence, "recorded terminal R-domain accounting")
    schema = "scientific-braiding-domain-accounting-input@v1-candidate"
    input_id = "braiding-domain-accounting-input-sha256-" + _sha256(
        CI.canonical_bytes([
            "autotqft-scientific-braiding-domain-accounting-input@v1",
            schema, checked_partition]))
    raw = CI.canonical_bytes({
        "schema": schema,
        "canonicalizer": "autotqft-exact-json@v1",
        "digest_algorithm": "sha256",
        "input_id": input_id,
        "body": checked_partition,
    })
    reference = REFERENCE.build(input_id, schema, raw)
    parents = {row["parent_receipt_id"]
               for row in checked_partition["fusion_parent_members"]}
    parents.update(row["terminal_receipt"]["artifact_id"]
                   for row in checked_partition["terminal_domains"])
    quotient = checked_partition["global_joint_quotient_receipt"]
    if quotient is not None:
        parents.add(quotient["artifact_id"])
    body = receipt["body"]
    if (body["outcome"] != "PROVED" or
            body["verification_scope"] != "family_materialization_accounting" or
            body["proposition_profile"] !=
                "exact-terminal-braiding-domain-accounting-over-frozen-f-family@v1" or
            body["subject"] != reference or
            body["parent_receipt_ids"] != sorted(parents) or
            execution.artifact_bytes(reference["artifact_id"]) != raw):
        raise ScalarQuotientRejected(
            "recorded accounting differs from the checked complete R-domain partition")
    return checked_partition


def execute_scalar_braiding_global_quotient(
        resolved_braided_family, coverage_groups, quotient_candidate, *,
        environment=None):
    """Freshly replay the joint quotient without object or C8 recomputation."""
    if not isinstance(
            resolved_braided_family, DOMAIN.ResolvedFrozenParentFamily):
        raise ScalarQuotientRejected(
            "joint quotient requires a resolved positive braided family")
    candidate = validate_candidate("braiding", quotient_candidate)
    portable_groups, pair_bindings, resolved_groups = validate_braiding_coverage_groups(
        coverage_groups)
    body = candidate["body"]
    if (
            body["braided_family"] !=
            resolved_braided_family.manifest_reference() or
            body["coverage_groups"] != portable_groups or
            body["pair_bindings"] != pair_bindings or
            set(resolved_braided_family.member_ids) != {
                row["proposal_artifact"]["artifact_id"]
                for row in pair_bindings}):
        raise ScalarQuotientRejected(
            "joint quotient candidate differs from its resolved dependencies")
    candidate_ref = _candidate_reference(candidate)
    pair_raw_in_order = []
    for row in pair_bindings:
        group_input, _execution = resolved_groups[row["group_index"] - 1]
        raw = group_input.artifact_bytes(
            row["proposal_artifact"]["artifact_id"])
        _artifact_bytes_match(
            row["proposal_artifact"], raw, "joint quotient F/R pair")
        pair_raw_in_order.append(raw)

    family_reference = resolved_braided_family.manifest_reference()
    binding_evidence = [
        family_reference, candidate_ref,
        *[group["fusion_parent_subject"] for group in portable_groups],
        *[group["fusion_parent_receipt"] for group in portable_groups],
        *[group["solution_domain_input"] for group in portable_groups],
        *[group["coverage_receipt"] for group in portable_groups],
        *[pair["proposal_artifact"] for pair in pair_bindings],
        *[pair["child_receipt"] for pair in pair_bindings],
    ]
    parent_receipt_ids = set()
    for group in portable_groups:
        parent_receipt_ids.add(group["fusion_parent_receipt"]["artifact_id"])
        parent_receipt_ids.add(group["coverage_receipt"]["artifact_id"])
    parent_receipt_ids.update(
        pair["child_receipt"]["artifact_id"] for pair in pair_bindings)
    family_raw = CI.canonical_bytes(
        resolved_braided_family.manifest_document())
    return _execute_quotient(
        "braiding", candidate, pair_raw_in_order, subject=family_reference,
        bindings=binding_evidence,
        coverage_references=[group["coverage_receipt"] for group in portable_groups],
        parent_receipt_ids=parent_receipt_ids, environment=environment,
        artifacts=(
            ((key, resolved_braided_family.subject_bytes(key))
             for key in resolved_braided_family.member_ids),
            ((member["receipt_id"], CI.canonical_bytes(member)) for member in (
                resolved_braided_family.parent_receipt(key)
                for key in resolved_braided_family.member_ids)),
            ((key, execution.artifact_bytes(key))
             for _, execution in resolved_groups for key in execution.artifact_ids),
            [(family_reference["artifact_id"], family_raw)]))


# Proposal-only classification of already covered scalar families. The separate
# quotient executors still verify every claimed relation; persistence uses the
# ordinary closed-artifact archive, not a second proposal-handle protocol.
_QUOTIENT_DRIVER = os.path.join(
    _REPO, "prototype", "jl", "scientific_scalar_quotient_driver.jl")
_QUOTIENT_OUTPUT_FIELDS = {
    "schema", "authority", "execution_outcome", "quotient_claim",
    "scientific_verdict", "exact_equivalence_authority",
    "global_quotient_authority", "category_identity_authority",
    "writer_authority", "product_authority",
}
_QUOTIENT_OUTPUT_PROFILES = {
    "fusion": (
        "scientific-scalar-fusion-quotient-proposal-output@v1-candidate",
        "untrusted_exact_partition_proposal_no_verdict_no_identity_no_writer"),
    "braiding": (
        "scientific-scalar-braiding-quotient-proposal-output@v1-candidate",
        "untrusted_exact_joint_partition_proposal_no_verdict_no_identity_no_writer"),
}


def _run_quotient(kind, presentation_raws, environment, *, domain_raw=None):
    scientific_environment = VERIFY_ENVIRONMENT.scrub_source_blind(environment)
    if kind not in _QUOTIENT_OUTPUT_PROFILES:
        raise ScalarQuotientRejected("unknown scalar quotient profile")
    folder, stem = ("proposals", "proposal") if kind == "fusion" else ("pairs", "pair")
    files = {folder + "/" + stem + "-%06d.json" % index: raw
             for index, raw in enumerate(presentation_raws, 1)}
    if kind == "fusion":
        files["domain.json"] = domain_raw
    with PROCESS.staged_julia_inputs(files, prefix="autotqft-quotient-proposal-") as root:
        root = Path(root)
        (root / folder).mkdir(exist_ok=True)
        output_path = root / "output.json"
        arguments = ([root / "domain.json"] if kind == "fusion" else []) + [
            root / folder, str(len(presentation_raws))]
        try:
            completed = subprocess.run(
                PROCESS.configured_julia_command(
                    scientific_environment, _QUOTIENT_DRIVER, "propose", kind, *arguments, output_path,
                    repo=_REPO),
                cwd=_REPO, env=scientific_environment,
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                stderr=None,
                check=False)
        except (
                PROCESS.ExactBackendProcessConfigurationError,
                OSError) as exc:
            raise ScalarQuotientRejected(
                "quotient proposer process could not start") from exc
        if completed.returncode != 0 or not output_path.is_file():
            raise ScalarQuotientRejected(
                "quotient proposer process did not emit one closed result")
        raw = output_path.read_bytes()
    try:
        output = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            "quotient proposer output is not exact JSON") from exc
    schema, authority = _QUOTIENT_OUTPUT_PROFILES[kind]
    if (
            not isinstance(output, dict) or set(output) != _QUOTIENT_OUTPUT_FIELDS or
            output["schema"] != schema or output["authority"] != authority or
            output["execution_outcome"] != "COMPLETED" or
            output["quotient_claim"] is None or
            output["scientific_verdict"] != "NONE" or
            any(output[field] is not False for field in (
                "exact_equivalence_authority", "global_quotient_authority",
                "category_identity_authority", "writer_authority",
                "product_authority"))):
        raise ScalarQuotientRejected(
            "quotient proposer did not return an authority-free exact partition")
    return output["quotient_claim"]


def propose_scalar_fusion_quotient_candidate(
        resolved_input, coverage_execution, *, environment=None):
    """Propose, but do not prove, the quotient of one frozen covered F family."""
    if not isinstance(resolved_input, DOMAIN.ResolvedSolutionDomainInput):
        raise ScalarQuotientRejected(
            "fusion quotient proposer requires a resolved domain input")
    # This validates the exact positive C8 parent and all receipt evidence
    # before any proposer process is launched.
    validate_fusion_coverage_dependency(
        resolved_input, coverage_execution)
    input_body = resolved_input.document["body"]
    request = COMPLETION.loads_exact_document(resolved_input.artifact_bytes(
        input_body["solver_request"]["artifact_id"]))
    if request["body"]["equivalence_profile"] != "fusion-equivalence@v1":
        raise ScalarQuotientRejected(
            "fusion quotient was not predeclared by the enumeration request")
    coverage = F_COVERAGE.loads_candidate(
        resolved_input.artifact_bytes(
            input_body["coverage_certificate_candidate"]["artifact_id"]))
    rows = coverage["body"]["proposal_bindings"]
    domain_reference = request["body"]["exact_coordinate_domain"]
    domain_raw = resolved_input.artifact_bytes(domain_reference["artifact_id"])
    presentations = []
    for row in rows:
        reference = row["proposal_artifact"]
        raw = resolved_input.artifact_bytes(reference["artifact_id"])
        _artifact_bytes_match(reference, raw, "frozen F proposal")
        presentations.append(raw)
    claim = _run_quotient("fusion", presentations, environment, domain_raw=domain_raw)
    try:
        return build_scalar_fusion_quotient_candidate(
            resolved_input, coverage_execution, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            "fusion quotient proposal did not satisfy its exact contract") from exc


def propose_scalar_braiding_quotient_candidate(
        resolved_braided_family, coverage_groups, *, environment=None):
    """Propose, but do not prove, the joint quotient of all covered F/R pairs."""
    if not isinstance(
            resolved_braided_family, DOMAIN.ResolvedFrozenParentFamily):
        raise ScalarQuotientRejected(
            "joint quotient proposer requires a resolved braided family")
    portable, pairs, resolved_groups = validate_braiding_coverage_groups(
        coverage_groups)
    del portable
    if set(resolved_braided_family.member_ids) != {
            row["proposal_artifact"]["artifact_id"] for row in pairs}:
        raise ScalarQuotientRejected(
            "joint quotient family differs from the covered F/R pair union")
    for resolved_input, _execution in resolved_groups:
        input_body = resolved_input.document["body"]
        request = COMPLETION.loads_exact_document(resolved_input.artifact_bytes(
            input_body["solver_request"]["artifact_id"]))
        if request["body"]["equivalence_profile"] != (
                EQUIVALENCE_PROFILE):
            raise ScalarQuotientRejected(
                "joint quotient was not predeclared by one R-family request")
    presentations = []
    for row in pairs:
        resolved_input, _execution = resolved_groups[row["group_index"] - 1]
        reference = row["proposal_artifact"]
        raw = resolved_input.artifact_bytes(reference["artifact_id"])
        _artifact_bytes_match(reference, raw, "frozen F/R pair")
        presentations.append(raw)
    claim = _run_quotient("braiding", presentations, environment)
    try:
        return build_scalar_braiding_quotient_candidate(
            resolved_braided_family, coverage_groups, claim)
    except (KeyError, TypeError, ValueError) as exc:
        raise ScalarQuotientRejected(
            "joint quotient proposal did not satisfy its exact contract") from exc
