"""Shared exact independent-C7 replay and durable-byte mechanics.

Claim-specific lanes own their source identity archive, its required public
deep reopen, row coordinates, root schema, and authority boundary.  This module
checks the reopened exact scalar N/F/R and SP2 envelope bytes without repeating
the expensive upstream lattice theorem, runs the existing complete
minimizer-fibre replay, retains the independent implementation closure, and
validates the same bytes after a physical archive reopen.
"""

from __future__ import annotations

import hashlib

import jsonschema

import atlas_fr_independent_c7 as C7
import canonical_identity as CI
import solver_verifier_causal_survivor_identity as SP2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c7 as C7_RECORD
import solver_verifier_cr1_successor_adapter as COORDINATES


SUBJECT_SCHEMA = "complete-exact-nfr-presentation@v1"


class ExactIndependentC7ArchiveCoreRejected(ValueError):
    """An exact subject, SP2 kernel, C7 replay, or byte join changed."""


class ExactIndependentC7ArchiveCoreUnavailable(RuntimeError):
    """The fresh independent C7 evaluator did not return normally."""


def _reject(message):
    raise ExactIndependentC7ArchiveCoreRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def parse_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise ExactIndependentC7ArchiveCoreRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _require_reference_bytes(reference, raw, schema, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (
            CONTRACT.ExecutionContractRejected,
            jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC7ArchiveCoreRejected(
            label + " reference is invalid") from exc
    if (
            reference["artifact_schema"] != schema or
            reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        _reject(label + " reference changed its exact bytes")


def put_artifact(store, reference, raw):
    _require_reference_bytes(
        reference, raw,
        reference.get("artifact_schema") if isinstance(reference, dict) else None,
        "independent C7 artifact")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        _reject("independent C7 artifact address collided")
    store[reference["artifact_id"]] = (copy_exact(reference), raw)


def common_child_profiles():
    return {
        SUBJECT_SCHEMA: "application/json",
        SP2.KERNEL_SCHEMA: "application/json",
        C7.MATH_SCHEMA: "application/json",
        C7_RECORD.IMPLEMENTATION_SCHEMA: "application/json",
        "implementation-source@v1": "text/plain",
        "json-document-source@v1": "application/json",
        "json-schema-source@v1": "application/json",
        "julia-source@v1": "text/plain",
        "python-source@v1": "text/plain",
    }


def _observe(callback, *arguments):
    if callback is None:
        return
    try:
        callback(*arguments)
    except Exception:
        return


def validate_source_rows(rows):
    required = {
        "coordinates", "occurrence_id", "subject", "subject_raw",
        "sp2_kernel", "kernel_raw",
    }
    if not isinstance(rows, tuple) or not rows:
        _reject("independent C7 source denominator is empty")
    validated = []
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != required:
            _reject("independent C7 source row shape changed")
        occurrence_id = row["occurrence_id"]
        if (
                type(occurrence_id) is not str or not occurrence_id or
                occurrence_id in seen):
            _reject("independent C7 occurrence identity changed")
        seen.add(occurrence_id)
        _require_reference_bytes(
            row["subject"], row["subject_raw"], SUBJECT_SCHEMA,
            "independent C7 subject")
        _require_reference_bytes(
            row["sp2_kernel"], row["kernel_raw"], SP2.KERNEL_SCHEMA,
            "independent C7 SP2 kernel")
        spec = parse_json(row["subject_raw"], "independent C7 subject")
        kernel = parse_json(row["kernel_raw"], "independent C7 SP2 kernel")
        try:
            logical = COORDINATES._logical_coordinates(spec, include_r=True)
            subject = kernel["semantic_subject"]
            fusion_parent = kernel["fusion_semantic_parent"]
        except (KeyError, TypeError, ValueError) as exc:
            raise ExactIndependentC7ArchiveCoreRejected(
                "independent C7 source lacks an exact SP2 envelope") from exc
        if (
                type(kernel) is not dict or set(kernel) != SP2._KERNEL_FIELDS or
                kernel["schema"] != SP2.KERNEL_SCHEMA or
                kernel["profile_outcome"] != "PROVED" or
                type(subject) is not dict or type(fusion_parent) is not dict or
                type(subject.get("id")) is not str or
                type(fusion_parent.get("id")) is not str or
                kernel["upstream_validity_receipts_consumed_by_python"] is
                    not True or
                kernel["local_category_algebra_recomputed"] is not False or
                kernel["solver_invoked"] is not False):
            _reject("independent C7 source SP2 envelope changed")
        validated.append({**row, "logical": logical, "kernel": kernel})
    return tuple(validated)


def math_reference(document, *, math_prefix):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        math_prefix + _sha256(raw), C7.MATH_SCHEMA, raw)


def validate_math(document, logical, expected_subject, *, level="R"):
    try:
        C7_RECORD._validate_math(document, level, logical, expected_subject)
    except (
            C7_RECORD.IndependentC7RecordRejected,
            KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC7ArchiveCoreRejected(
            "independent C7 math is invalid") from exc
    body = document["body"]
    required = {
        "level", "scope", "algorithm", "equivalence_ruleset",
        "logical_presentation", "primary_semantic_subject",
        "independent_semantic_subject", "independent_fusion_parent",
        "canonical_based_ring_payload", "canonical_to_source_minimizers",
        "complete_minimizer_fibre", "based_ring_automorphism_order",
        "scalar_f_coordinate_count", "scalar_r_coordinate_count",
        "scalar_gauge_vertex_count", "f_character_matrix_sha256",
        "joint_character_matrix_sha256", "invariant_evaluation_input",
        "invariant_evaluation_output", "exact_runtime_attestation",
        "all_f_signature_candidates", "all_joint_fr_signature_candidates",
        "canonical_f_orbit_signature", "canonical_joint_fr_orbit_signature",
        "complete_sp2_envelope_agreement", "category_algebra_recomputed",
        "unknown_coordinates_selected", "solver_invoked",
        "solution_family_exhaustion_computed",
        "solution_set_orbit_partition_computed",
        "global_braiding_enumeration_computed", "c8_computed",
        "admission_authority", "current_view_authority",
        "released_authority", "writer_authority", "product_authority",
    }
    if set(body) != required:
        _reject("independent C7 math field set changed")
    order = expected_subject["payload"]["based_ring_identity"]["payload"][
        "automorphism_order"]
    minimizers = body["canonical_to_source_minimizers"]
    f_rows = body["all_f_signature_candidates"]
    r_rows = body["all_joint_fr_signature_candidates"]
    evaluator_input = body["invariant_evaluation_input"]
    evaluator_output = body["invariant_evaluation_output"]
    expected_f_parent = C7.K2.expected_f_parent_identity(expected_subject)
    expected_candidate_count = order if level == "F" else 2 * order
    expected_ids = ["F-%08d" % index for index in range(order)]
    if level == "R":
        expected_ids.extend("R-%08d" % index for index in range(order))
        expected_ids.sort()
    if (
            body["scope"] !=
                "one-complete-multiplicity-free-presentation-full-sp2-replay" or
            body["algorithm"] !=
                "complete-canonical-label-minimizer-fibre-plus-sympy-"
                "saturated-lattice-plus-isolated-exact-monomials@v1" or
            body["equivalence_ruleset"] != C7.R_EQUIVALENCE_RULESET or
            body["based_ring_automorphism_order"] != order or
            body["canonical_based_ring_payload"] !=
                expected_subject["payload"]["based_ring_identity"]["payload"] or
            body["independent_fusion_parent"] != expected_f_parent or
            len(minimizers) != order or
            len({tuple(row) for row in minimizers}) != order or
            len(f_rows) != order or
            len(r_rows) != (0 if level == "F" else order) or
            evaluator_output["candidate_count"] != expected_candidate_count or
            evaluator_input.get("schema") != C7.EVALUATOR_INPUT_SCHEMA or
            evaluator_output.get("schema") != C7.EVALUATOR_OUTPUT_SCHEMA or
            evaluator_output.get("input_sha256") != C7._sha256(
                CI.canonical_bytes(evaluator_input)) or
            evaluator_output.get("exact_algebraic_arithmetic") is not True or
            any(evaluator_output.get(field) is not False for field in (
                "primary_c7_orbit_implementation_imported",
                "category_identity_minted", "category_verdict_issued",
                "released_authority", "product_authority")) or
            [row["candidate_id"] for row in evaluator_input["candidates"]] !=
                expected_ids or
            [row["candidate_id"] for row in evaluator_output["results"]] !=
                expected_ids or
            body["canonical_f_orbit_signature"] != min(
                row["signature"] for row in f_rows) or
            (body["canonical_joint_fr_orbit_signature"] is not None) !=
                (level == "R")):
        _reject("independent C7 accounting changed")
    if level == "R" and body["canonical_joint_fr_orbit_signature"] != min(
            row["signature"] for row in r_rows):
        _reject("independent joint C7 signature changed")
    return document


def execute(rows, *, math_prefix, progress=None):
    validated = validate_source_rows(rows)
    implementation = C7_RECORD.implementation_document()
    assignments = C7_RECORD.implementation_assignments(implementation)
    artifacts = {}
    for reference, raw in assignments:
        put_artifact(artifacts, reference, raw)
    output_rows = []
    total = len(validated)
    for ordinal, row in enumerate(validated, 1):
        _observe(
            progress, "STARTED", row["occurrence_id"], ordinal, total)
        try:
            document = C7.replay_category_identity(
                row["logical"]["R"], row["kernel"]["semantic_subject"],
                level="R")
        except (C7.IndependentC7Rejected, C7.IndependentC7Disagreement) as exc:
            raise ExactIndependentC7ArchiveCoreRejected(
                "independent C7 disagreed with the SP2 identity") from exc
        except C7.IndependentC7Unavailable as exc:
            raise ExactIndependentC7ArchiveCoreUnavailable(
                "independent C7 evaluator did not return normally") from exc
        validate_math(
            document, row["logical"]["R"],
            row["kernel"]["semantic_subject"], level="R")
        raw = CI.canonical_bytes(document)
        reference = math_reference(document, math_prefix=math_prefix)
        for child_reference, child_raw in (
                (row["subject"], row["subject_raw"]),
                (row["sp2_kernel"], row["kernel_raw"]),
                (reference, raw)):
            put_artifact(artifacts, child_reference, child_raw)
        order = row["kernel"]["based_ring_automorphism_order"]
        output_rows.append({
            "coordinates": copy_exact(row["coordinates"]),
            "occurrence_id": row["occurrence_id"],
            "subject": copy_exact(row["subject"]),
            "sp2_kernel": copy_exact(row["sp2_kernel"]),
            "joint_c7_math": reference,
            "fusion_category_identity_id": row["kernel"][
                "fusion_semantic_parent"]["id"],
            "braided_category_identity_id": row["kernel"][
                "semantic_subject"]["id"],
            "based_ring_automorphism_order": order,
            "joint_candidate_count": 2 * order,
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
        })
        _observe(
            progress, "RETURNED", row["occurrence_id"], ordinal, total)
    return {
        "implementation_reference": C7_RECORD.implementation_reference(
            implementation),
        "rows": output_rows,
        "artifacts": artifacts,
    }


def validate_reopened(
        resolved, body_rows, source_rows, *, math_prefix,
        implementation_repo=None):
    validated = validate_source_rows(source_rows)
    implementation = C7_RECORD.implementation_document(implementation_repo)
    implementation_reference = C7_RECORD.implementation_reference(implementation)
    referenced = {}
    for reference, raw in C7_RECORD.implementation_assignments(
            implementation, implementation_repo):
        if resolved.artifact_bytes(reference["artifact_id"]) != raw:
            _reject("independent C7 implementation source bytes changed")
        referenced[reference["artifact_id"]] = reference
    if len(body_rows) != len(validated):
        _reject("independent C7 durable row denominator changed")
    orders = []
    for source, row in zip(validated, body_rows):
        if (
                row["coordinates"] != source["coordinates"] or
                row["occurrence_id"] != source["occurrence_id"] or
                row["subject"] != source["subject"] or
                row["sp2_kernel"] != source["sp2_kernel"]):
            _reject("independent C7 durable source join changed")
        for reference, raw in (
                (row["subject"], source["subject_raw"]),
                (row["sp2_kernel"], source["kernel_raw"])):
            if resolved.artifact_bytes(reference["artifact_id"]) != raw:
                _reject("independent C7 copied source bytes changed")
            referenced[reference["artifact_id"]] = reference
        raw = resolved.artifact_bytes(row["joint_c7_math"]["artifact_id"])
        document = validate_math(
            parse_json(raw, "independent joint C7 math"),
            source["logical"]["R"], source["kernel"]["semantic_subject"],
            level="R")
        expected_reference = math_reference(
            document, math_prefix=math_prefix)
        order = source["kernel"]["based_ring_automorphism_order"]
        if (
                row["joint_c7_math"] != expected_reference or
                row["fusion_category_identity_id"] !=
                    source["kernel"]["fusion_semantic_parent"]["id"] or
                row["braided_category_identity_id"] !=
                    source["kernel"]["semantic_subject"]["id"] or
                row["based_ring_automorphism_order"] != order or
                row["joint_candidate_count"] != 2 * order or
                row["fusion_outcome"] != "PROVED" or
                row["braided_outcome"] != "PROVED"):
            _reject("independent C7 durable row summary changed")
        referenced[expected_reference["artifact_id"]] = expected_reference
        orders.append(order)
    return implementation_reference, tuple(orders), referenced
