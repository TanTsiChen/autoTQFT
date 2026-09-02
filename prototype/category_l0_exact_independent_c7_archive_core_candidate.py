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
import os
from functools import lru_cache

import jsonschema

import atlas_fr_independent_c7 as C7
import canonical_identity as CI
import solver_verifier_causal_survivor_identity as SP2
import solver_verifier_contract as CONTRACT


SUBJECT_SCHEMA = "complete-exact-nfr-presentation@v1"
IMPLEMENTATION_SCHEMA = (
    "scientific-cr1-independent-c7-implementation@v1-candidate")
_IMPLEMENTATION_AUTHORITY = (
    "complete_independent_c7_math_candidate_no_release_no_writer")
_IMPLEMENTATION_PREFIX = "cr1-independent-c7-implementation-sha256-"
_IMPLEMENTATION_TAG = "autotqft-cr1-independent-c7-implementation@v1"
_COMPONENT_PREFIX = "cr1-independent-c7-component-sha256-"
_COMPONENT_TAG = "autotqft-cr1-independent-c7-component@v1"
_REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_MATH_COMPONENT_FILES = (
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/atlas_n_based_ring_independent.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/atlas_subject_artifact_current_candidate.json",
    "prototype/atlas_subject_artifact_current_candidate.py",
    "prototype/canonical_gauge_lattice.py",
    "prototype/canonical_gauge_lattice_incremental_candidate.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/exact_runtime_attestation_v3.py",
    "prototype/identity_domain_registry.py",
    "prototype/identity_domain_registry_current_candidate.json",
    "prototype/identity_domain_registry_current_candidate.py",
    "prototype/identity_domain_registry_proposal.json",
    "prototype/jl/Manifest.toml",
    "prototype/jl/Project.toml",
    "prototype/jl/atlas_f_primary_artifact_driver.jl",
    "prototype/jl/atlas_r_primary_artifact_driver.jl",
    "prototype/jl/exact_runtime_probe.jl",
    "prototype/jl/scientific_cr1_independent_c7_invariant_driver.jl",
    "prototype/jl/scientific_exact_verifier_progress.jl",
    "prototype/jl/src/AtlasFIndependent.jl",
    "prototype/jl/src/AtlasRIndependent.jl",
    "prototype/jl/src/CanonicalIdentity.jl",
    "prototype/jl/src/Exact.jl",
    "prototype/jl/src/Verify.jl",
    "prototype/kb_identity_v2.py",
    "prototype/schemas/atlas_f_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_n_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/atlas_r_coordinate_blob_v1_candidate.schema.json",
    "prototype/schemas/exact_runtime_attestation_v1.schema.json",
    "prototype/schemas/exact_runtime_attestation_v3.schema.json",
    "prototype/schemas/scientific_solver_proposal_bundle_v1_candidate.schema.json",
    "prototype/schemas/scientific_solver_request_v1_candidate.schema.json",
    "prototype/schemas/scientific_verification_receipt_v1_candidate.schema.json",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/solver_verifier_contract.py",
    "prototype/spine_origin.py",
    "prototype/verify_based_ring.py",
    "requirements.txt",
)
_PROHIBITED_MATH_IMPORTS = (
    "include(joinpath(@__DIR__, \"src\", \"Spine.jl\"))",
    "include(joinpath(@__DIR__, \"src\", \"GaugeClasses.jl\"))",
    "include(joinpath(@__DIR__, \"src\", \"CanonicalGaugeLattice.jl\"))",
    "atlas_fr_receipt_backed_subject_driver.jl",
)


class ExactIndependentC7ArchiveCoreRejected(ValueError):
    """An exact subject, SP2 kernel, C7 replay, or byte join changed."""


class ExactIndependentC7ArchiveCoreUnavailable(RuntimeError):
    """The fresh independent C7 evaluator did not return normally."""


def _reject(message):
    raise ExactIndependentC7ArchiveCoreRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix, tag, body):
    return prefix + _sha256(CI.canonical_bytes([tag, body]))


def _component_profile(relative):
    suffix = relative.rsplit(".", 1)[-1]
    if suffix == "jl":
        return "julia-source@v1", "text/plain"
    if suffix == "py":
        return "python-source@v1", "text/plain"
    if suffix == "json" and (
            "/schemas/" in relative or relative.endswith(".schema.json")):
        return "json-schema-source@v1", "application/json"
    if suffix == "json":
        return "json-document-source@v1", "application/json"
    return "implementation-source@v1", "text/plain"


def _component_reference(relative, raw):
    schema, media_type = _component_profile(relative)
    artifact_id = _COMPONENT_PREFIX + _sha256(CI.canonical_bytes([
        _COMPONENT_TAG, relative, _sha256(raw)]))
    return CONTRACT.artifact_reference(
        artifact_id, schema, raw, media_type=media_type)


@lru_cache(maxsize=1)
def implementation_document(repo=None):
    """Bind the selected independent C7 mathematics without CR-1 state."""
    source_repo = _REPO if repo is None else os.fspath(repo)
    components = []
    for relative in _MATH_COMPONENT_FILES:
        with open(os.path.join(source_repo, relative), "rb") as handle:
            raw = handle.read()
        if any(token.encode("utf-8") in raw
               for token in _PROHIBITED_MATH_IMPORTS):
            _reject("independent C7 mathematical closure imports primary C7")
        components.append({
            "logical_name": relative,
            "artifact": _component_reference(relative, raw),
        })
    components.sort(key=lambda row: row["logical_name"])
    body = {
        "authority": _IMPLEMENTATION_AUTHORITY,
        "implementation_profile": (
            "complete-minimizer-fibre-sympy-lattice-isolated-exact-"
            "monomials@v1"),
        "components": components,
        "primary_c7_orbit_implementation_imported": False,
        "shared_exact_value_identity_and_logical_schema_substrate_only": True,
        "canonical_n_recomputed": True,
        "complete_minimizer_fibre_recomputed": True,
        "complete_f_character_matrix_recomputed": True,
        "complete_joint_fr_character_matrix_recomputed": True,
        "saturated_lattice_recomputed_with_distinct_backend": True,
        "complete_invariant_vector_recomputed": True,
        "complete_sp2_envelope_reminted": True,
        "category_algebra_recomputed": False,
        "unknown_coordinates_selected": False,
        "solver_invoked": False,
        "solution_family_exhaustion_authority": False,
        "global_quotient_authority": False,
        "c8_authority": False,
        "admission_authority": False,
        "released_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }
    return {
        "schema": IMPLEMENTATION_SCHEMA,
        "canonicalizer": CONTRACT.CANONICALIZER,
        "digest_algorithm": CONTRACT.DIGEST_ALGORITHM,
        "implementation_id": _content_id(
            _IMPLEMENTATION_PREFIX, _IMPLEMENTATION_TAG, body),
        "body": body,
    }


def validate_implementation(document, repo=None):
    if document != implementation_document(repo):
        _reject("independent C7 implementation document changed")
    return document


def loads_implementation(raw, repo=None):
    return validate_implementation(
        parse_json(raw, "independent C7 implementation"), repo)


def implementation_reference(document=None, repo=None):
    document = implementation_document(repo) if document is None else document
    validate_implementation(document, repo)
    return CONTRACT.artifact_reference(
        document["implementation_id"], IMPLEMENTATION_SCHEMA,
        CI.canonical_bytes(document))


def implementation_assignments(document=None, repo=None):
    source_repo = _REPO if repo is None else os.fspath(repo)
    expected = implementation_document(source_repo)
    if document is None:
        document = expected
    validate_implementation(document, source_repo)
    rows = []
    for component in document["body"]["components"]:
        relative = component["logical_name"]
        with open(os.path.join(source_repo, relative), "rb") as handle:
            raw = handle.read()
        if _component_reference(relative, raw) != component["artifact"]:
            _reject("independent C7 mathematical source bytes changed")
        rows.append((component["artifact"], raw))
    rows.append((
        implementation_reference(document, source_repo),
        CI.canonical_bytes(document)))
    return tuple(rows)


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
        IMPLEMENTATION_SCHEMA: "application/json",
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
            logical = SP2._logical_coordinates(spec, include_r=True)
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
    if (
            not isinstance(document, dict) or
            document.get("schema") != C7.MATH_SCHEMA or
            not isinstance(document.get("body"), dict)):
        _reject("independent C7 math is invalid")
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
            body["level"] != level or
            body["scope"] !=
                "one-complete-multiplicity-free-presentation-full-sp2-replay" or
            body["algorithm"] !=
                "complete-canonical-label-minimizer-fibre-plus-sympy-"
                "saturated-lattice-plus-isolated-exact-monomials@v1" or
            body["equivalence_ruleset"] != C7.R_EQUIVALENCE_RULESET or
            body["based_ring_automorphism_order"] != order or
            body["canonical_based_ring_payload"] !=
                expected_subject["payload"]["based_ring_identity"]["payload"] or
            body["logical_presentation"] != logical or
            body["primary_semantic_subject"] != expected_subject or
            body["independent_semantic_subject"] != expected_subject or
            body["independent_fusion_parent"] != expected_f_parent or
            body["complete_minimizer_fibre"] is not True or
            body["complete_sp2_envelope_agreement"] is not True or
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
                (level == "R") or
            body["category_algebra_recomputed"] is not False or
            body["unknown_coordinates_selected"] is not False or
            body["solver_invoked"] is not False or
            body["solution_family_exhaustion_computed"] is not False or
            body["solution_set_orbit_partition_computed"] is not False or
            body["global_braiding_enumeration_computed"] is not False or
            body["c8_computed"] is not False or
            any(body[field] is not False for field in (
                "admission_authority", "current_view_authority",
                "released_authority", "writer_authority",
                "product_authority"))):
        _reject("independent C7 accounting changed")
    if level == "R" and body["canonical_joint_fr_orbit_signature"] != min(
            row["signature"] for row in r_rows):
        _reject("independent joint C7 signature changed")
    try:
        C7.EXECUTION_RUNTIME.validate_recorded(
            body["exact_runtime_attestation"], repo=C7._REPO)
    except (KeyError, TypeError, ValueError) as exc:
        raise ExactIndependentC7ArchiveCoreRejected(
            "independent C7 math lacks a valid runtime attestation") from exc
    return document


def execute(rows, *, math_prefix, progress=None):
    validated = validate_source_rows(rows)
    implementation = implementation_document()
    assignments = implementation_assignments(implementation)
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
        "implementation_reference": implementation_reference(implementation),
        "rows": output_rows,
        "artifacts": artifacts,
    }


def validate_reopened(
        resolved, body_rows, source_rows, *, math_prefix,
        implementation_repo=None):
    validated = validate_source_rows(source_rows)
    implementation = implementation_document(implementation_repo)
    expected_implementation_reference = implementation_reference(
        implementation, implementation_repo)
    referenced = {}
    for reference, raw in implementation_assignments(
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
    return expected_implementation_reference, tuple(orders), referenced
