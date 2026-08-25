#!/usr/bin/env python3
"""Independent C7 assurance for the three pointed rank-eight identities.

The input is the committed, durable SP2 identity archive.  This successor
reconstructs the complete F and joint F/R orbit signatures with the existing
independent C7 implementation, compares the independently minted SP2
envelopes to the primary identities, and archives three joint F/R replays
together with the exact independent implementation closure.

The result is assurance for these three presentations only.  It is not an
own-canon catalogue, external comparison, novelty, admission, or release.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import sys

import jsonschema

import atlas_fr_independent_c7 as C7
import canonical_identity as CI
import category_l0_rank8_pointed_category_identity_candidate as IDENTITY_ROOT
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_causal_survivor_identity as SP2
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_independent_c7 as C7_RECORD
import solver_verifier_cr1_successor_adapter as COORDINATES


SCHEMA = "category-l0-rank8-pointed-independent-c7@v1-candidate"
ID_PREFIX = "category-l0-rank8-pointed-independent-c7-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-pointed-independent-c7-implementation-sha256-")
MATH_PREFIX = "category-l0-rank8-pointed-independent-c7-math-sha256-"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_pointed_independent_c7_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_pointed_independent_c7_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_independent_c7_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_category_identity_candidate.py",
    "prototype/solver_verifier_cr1_independent_c7.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/canonical_identity.py",
    "prototype/solver_verifier_contract.py",
    "requirements.txt",
)
_CHILD_PROFILES = {
    IDENTITY_ROOT.SCHEMA: "application/json",
    IDENTITY_ROOT.PRIMARY.SUBJECT_SCHEMA: "application/json",
    SP2.KERNEL_SCHEMA: "application/json",
    C7.MATH_SCHEMA: "application/json",
    C7_RECORD.IMPLEMENTATION_SCHEMA: "application/json",
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
}
_OPAQUE_SOURCE_SCHEMAS = {
    "json-document-source@v1",
    "json-schema-source@v1",
}
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "own_canon_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "


class Rank8PointedIndependentC7Rejected(ValueError):
    """The identity archive, C7 replay, or durable join changed."""


class Rank8PointedIndependentC7Unavailable(RuntimeError):
    """The fresh independent C7 evaluator did not return normally."""


def _reject(message):
    raise Rank8PointedIndependentC7Rejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _emit_progress(phase, state, *, unit_id, unit_ordinal, unit_count):
    """Best-effort operational visibility; never a scientific input."""
    try:
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "rank8_pointed_independent_c7",
            "context": "CATEGORY_IDENTITY_ASSURANCE",
            "phase": phase,
            "unit_kind": "JOINT_F_R_REPLAY" if phase == "JOINT_C7" else phase,
            "unit_id": unit_id,
            "unit_ordinal": unit_ordinal,
            "unit_count": unit_count,
            "state": state,
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _parse_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8PointedIndependentC7Rejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _binding(relative):
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference():
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
        "complete_transitive_source_closure_claimed": False,
    }


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    except (OSError, TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8PointedIndependentC7Rejected(
            "pointed C7 schema is unavailable") from exc
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedIndependentC7Rejected(
            "pointed C7 root fails its strict schema") from exc
    body = document["body"]
    if document["assurance_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("pointed C7 root address changed")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("pointed C7 artifact index changed")
    return document


def _root_document(body):
    exact = _copy_exact(body)
    return _validate_root({
        "schema": SCHEMA,
        "assurance_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    })


def _root_reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        document["assurance_id"], SCHEMA, raw)


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="assurance_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "pointed C7 root"))


def _identity_root_loader(raw):
    return IDENTITY_ROOT._root_loader(raw)


def _implementation_loader(raw):
    try:
        return C7_RECORD.loads_implementation(raw)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank8PointedIndependentC7Rejected(
            "pointed C7 implementation is invalid") from exc


def _canonical_loader(raw):
    return _parse_json(raw, "pointed C7 evidence")


def _opaque_loader(raw):
    if not isinstance(raw, bytes):
        _reject("pointed C7 source is not exact bytes")
    return raw


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    targets = tuple(sorted(_CHILD_PROFILES))
    profiles = [CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank8-pointed-independent-c7-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-rank8-pointed-independent-c7-index@v1"),
        dependency_rules=(("assurance_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )]
    for schema, media_type in sorted(_CHILD_PROFILES.items()):
        if schema == IDENTITY_ROOT.SCHEMA:
            loader = _identity_root_loader
        elif schema == C7_RECORD.IMPLEMENTATION_SCHEMA:
            loader = _implementation_loader
        elif schema in _OPAQUE_SOURCE_SCHEMAS:
            loader = _opaque_loader
        elif media_type == "application/json":
            loader = _canonical_loader
        else:
            loader = _opaque_loader
        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type=media_type,
            byte_validation_profile=(
                "exact-byte-sequence@v1"
                if schema in _OPAQUE_SOURCE_SCHEMAS or
                   media_type != "application/json"
                else "autotqft-exact-json@v1"),
            identity_validation_profile=(
                "rank8-pointed-independent-c7-child-content-address@candidate-v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def _put(store, reference, raw):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (CONTRACT.ExecutionContractRejected, KeyError, TypeError,
            ValueError, jsonschema.ValidationError) as exc:
        raise Rank8PointedIndependentC7Rejected(
            "pointed C7 artifact reference is invalid") from exc
    if reference["byte_count"] != len(raw) or reference["sha256"] != _sha256(raw):
        _reject("pointed C7 artifact reference changed bytes")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != (_copy_exact(reference), raw):
        _reject("pointed C7 artifact address collided")
    store[reference["artifact_id"]] = (_copy_exact(reference), raw)


def _open_identity(primary_directory, primary_manifest_id,
                   c6_directory, c6_manifest_id,
                   identity_directory, identity_manifest_id):
    try:
        summary = IDENTITY_ROOT.reopen(
            primary_directory, primary_manifest_id,
            c6_directory, c6_manifest_id,
            identity_directory, identity_manifest_id)
        archive = ARCHIVE.open_archive_session(IDENTITY_ROOT._profile_registry())
        resolved = archive.load(
            str(Path(identity_directory).absolute()), identity_manifest_id)
        root_raw = resolved.artifact_bytes(resolved.root_ids[0])
        root = IDENTITY_ROOT._root_loader(root_raw)
    except (IDENTITY_ROOT.Rank8PointedCategoryIdentityRejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedIndependentC7Rejected(
            "pointed identity input did not deeply reopen") from exc
    if (
            summary["member_count"] != 3 or
            root["identity_id"] != summary["identity_id"] or
            resolved.manifest_id != summary["manifest_id"]):
        _reject("pointed C7 input denominator changed")
    return summary, resolved, root, root_raw


def _source_rows(resolved, root):
    rows = []
    for row in root["body"]["rows"]:
        subject_raw = resolved.artifact_bytes(row["subject"]["artifact_id"])
        spec = IDENTITY_ROOT.C6._subject_loader(subject_raw)
        coordinates = COORDINATES._logical_coordinates(spec, include_r=True)
        kernel_raw = resolved.artifact_bytes(row["sp2_kernel"]["artifact_id"])
        kernel = _parse_json(kernel_raw, "pointed C7 source SP2 kernel")
        # _open_identity has just completed the upstream public deep reopen,
        # including the expensive SP2 lattice validation for these exact
        # content-addressed bytes.  Repeating it here would recompute the same
        # theorem input without strengthening this successor's join.
        if (
                row["fusion_category_identity_id"] !=
                    kernel["fusion_semantic_parent"]["id"] or
                row["braided_category_identity_id"] !=
                    kernel["semantic_subject"]["id"]):
            _reject("pointed C7 source identity summary changed")
        rows.append({
            "workload_ordinal": row["workload_ordinal"],
            "ring_ordinal": row["ring_ordinal"],
            "subject": _copy_exact(row["subject"]),
            "subject_raw": subject_raw,
            "sp2_kernel": _copy_exact(row["sp2_kernel"]),
            "kernel_raw": kernel_raw,
            "kernel": kernel,
            "coordinates": coordinates,
        })
    return rows


def _math_reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(
        MATH_PREFIX + _sha256(raw), C7.MATH_SCHEMA, raw)


def _validate_math(document, logical, expected_subject, *, level):
    try:
        C7_RECORD._validate_math(document, level, logical, expected_subject)
    except (C7_RECORD.IndependentC7RecordRejected,
            KeyError, TypeError, ValueError) as exc:
        raise Rank8PointedIndependentC7Rejected(
            "pointed independent C7 math is invalid") from exc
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
        _reject("pointed independent C7 math field set changed")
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
            len(minimizers) != order or len({tuple(row) for row in minimizers}) != order or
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
        _reject("pointed independent C7 accounting changed")
    if level == "R" and body["canonical_joint_fr_orbit_signature"] != min(
            row["signature"] for row in r_rows):
        _reject("pointed independent joint C7 signature changed")
    return document


def _execute(identity_root, identity_root_raw, rows):
    implementation = C7_RECORD.implementation_document()
    implementation_assignments = C7_RECORD.implementation_assignments(
        implementation)
    artifacts = {}
    identity_reference = CONTRACT.artifact_reference(
        identity_root["identity_id"], IDENTITY_ROOT.SCHEMA, identity_root_raw)
    _put(artifacts, identity_reference, identity_root_raw)
    for reference, raw in implementation_assignments:
        _put(artifacts, reference, raw)
    output_rows = []
    for ordinal, row in enumerate(rows, 1):
        unit_id = "rank8-pointed-ring-%06d" % row["ring_ordinal"]
        _emit_progress(
            "JOINT_C7", "STARTED", unit_id=unit_id,
            unit_ordinal=ordinal, unit_count=len(rows))
        try:
            joint_math = C7.replay_category_identity(
                row["coordinates"]["R"],
                row["kernel"]["semantic_subject"], level="R")
        except (C7.IndependentC7Rejected, C7.IndependentC7Disagreement) as exc:
            raise Rank8PointedIndependentC7Rejected(
                "pointed independent C7 disagreed with the primary identity") from exc
        except C7.IndependentC7Unavailable as exc:
            raise Rank8PointedIndependentC7Unavailable(
                "pointed independent C7 evaluator did not close") from exc
        _validate_math(
            joint_math, row["coordinates"]["R"],
            row["kernel"]["semantic_subject"], level="R")
        joint_raw = CI.canonical_bytes(joint_math)
        joint_reference = _math_reference(joint_math)
        for reference, raw in (
                (row["subject"], row["subject_raw"]),
                (row["sp2_kernel"], row["kernel_raw"]),
                (joint_reference, joint_raw)):
            _put(artifacts, reference, raw)
        order = row["kernel"]["based_ring_automorphism_order"]
        output_rows.append({
            "workload_ordinal": row["workload_ordinal"],
            "ring_ordinal": row["ring_ordinal"],
            "subject": row["subject"],
            "sp2_kernel": row["sp2_kernel"],
            "joint_c7_math": joint_reference,
            "fusion_category_identity_id": row["kernel"][
                "fusion_semantic_parent"]["id"],
            "braided_category_identity_id": row["kernel"][
                "semantic_subject"]["id"],
            "based_ring_automorphism_order": order,
            "joint_candidate_count": 2 * order,
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
        })
        _emit_progress(
            "JOINT_C7", "RETURNED", unit_id=unit_id,
            unit_ordinal=ordinal, unit_count=len(rows))
    return {
        "identity_reference": identity_reference,
        "implementation_reference": C7_RECORD.implementation_reference(
            implementation),
        "rows": output_rows,
        "artifacts": artifacts,
    }


def _body(identity_manifest_id, execution):
    rows = execution["rows"]
    return {
        "implementation": _implementation_reference(),
        "source_identity_manifest_id": identity_manifest_id,
        "source_identity": execution["identity_reference"],
        "independent_c7_implementation": execution[
            "implementation_reference"],
        "rows": rows,
        "artifact_index": sorted(
            [reference for reference, _raw in execution["artifacts"].values()],
            key=lambda row: row["artifact_id"]),
        "member_count": 3,
        "joint_replay_count": 3,
        "evaluator_launch_count": 3,
        "based_ring_minimizer_count": sum(
            row["based_ring_automorphism_order"] for row in rows),
        "invariant_candidate_count": sum(
            row["joint_candidate_count"] for row in rows),
        "all_source_identities_deep_reopened": True,
        "all_complete_minimizer_fibres_consumed": True,
        "all_independent_sp2_envelopes_agreed": True,
        "complete_independent_implementation_closure_retained": True,
        "independent_c7_assurance_established": True,
        "primary_c7_implementation_imported": False,
        "category_algebra_recomputed": False,
        "durable_reopen_reexecutes_c7": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, primary_directory, primary_manifest_id,
                   c6_directory, c6_manifest_id,
                   identity_directory, identity_manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("pointed C7 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("pointed C7 closure root count changed")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["assurance_id"] != root_id:
        _reject("pointed C7 closure root address changed")
    body = root["body"]
    if body["implementation"] != _implementation_reference():
        _reject("pointed C7 implementation bytes changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != physical:
        _reject("pointed C7 index differs from physical closure")

    _summary, source_resolved, source_root, source_root_raw = _open_identity(
        primary_directory, primary_manifest_id, c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id)
    source_reference = CONTRACT.artifact_reference(
        source_root["identity_id"], IDENTITY_ROOT.SCHEMA, source_root_raw)
    if (
            body["source_identity_manifest_id"] != identity_manifest_id or
            body["source_identity"] != source_reference or
            resolved.artifact_bytes(source_reference["artifact_id"]) !=
                source_root_raw):
        _reject("pointed C7 source identity join changed")
    recursively_referenced = {source_reference["artifact_id"]: source_reference}

    implementation = C7_RECORD.implementation_document()
    implementation_reference = C7_RECORD.implementation_reference(implementation)
    if body["independent_c7_implementation"] != implementation_reference:
        _reject("pointed C7 independent implementation changed")
    for reference, raw in C7_RECORD.implementation_assignments(implementation):
        if resolved.artifact_bytes(reference["artifact_id"]) != raw:
            _reject("pointed C7 independent source bytes changed")
        recursively_referenced[reference["artifact_id"]] = reference

    source_rows = _source_rows(source_resolved, source_root)
    orders = []
    candidate_count = 0
    for source_row, row in zip(source_rows, body["rows"]):
        if (
                row["workload_ordinal"] != source_row["workload_ordinal"] or
                row["ring_ordinal"] != source_row["ring_ordinal"] or
                row["subject"] != source_row["subject"] or
                row["sp2_kernel"] != source_row["sp2_kernel"]):
            _reject("pointed C7 row changed its source join")
        for reference, raw in (
                (row["subject"], source_row["subject_raw"]),
                (row["sp2_kernel"], source_row["kernel_raw"])):
            if resolved.artifact_bytes(reference["artifact_id"]) != raw:
                _reject("pointed C7 copied identity bytes changed")
            recursively_referenced[reference["artifact_id"]] = reference
        joint_raw = resolved.artifact_bytes(row["joint_c7_math"]["artifact_id"])
        joint_math = _validate_math(
            _parse_json(joint_raw, "pointed joint C7 math"),
            source_row["coordinates"]["R"],
            source_row["kernel"]["semantic_subject"], level="R")
        if (
                row["joint_c7_math"] != _math_reference(joint_math) or
                row["fusion_category_identity_id"] !=
                    source_row["kernel"]["fusion_semantic_parent"]["id"] or
                row["braided_category_identity_id"] !=
                    source_row["kernel"]["semantic_subject"]["id"] or
                row["fusion_outcome"] != "PROVED" or
                row["braided_outcome"] != "PROVED"):
            _reject("pointed C7 row summary changed")
        order = source_row["kernel"]["based_ring_automorphism_order"]
        if (
                row["based_ring_automorphism_order"] != order or
                row["joint_candidate_count"] != 2 * order):
            _reject("pointed C7 row denominator changed")
        recursively_referenced[row["joint_c7_math"]["artifact_id"]] = row[
            "joint_c7_math"]
        orders.append(order)
        candidate_count += 2 * order
    if (
            orders != [168, 8, 4] or
            body["member_count"] != 3 or
            body["joint_replay_count"] != 3 or
            body["evaluator_launch_count"] != 3 or
            body["based_ring_minimizer_count"] != 180 or
            body["invariant_candidate_count"] != candidate_count or
            candidate_count != 360 or
            not body["all_source_identities_deep_reopened"] or
            not body["all_complete_minimizer_fibres_consumed"] or
            not body["all_independent_sp2_envelopes_agreed"] or
            not body["complete_independent_implementation_closure_retained"] or
            not body["independent_c7_assurance_established"] or
            body["primary_c7_implementation_imported"] or
            body["category_algebra_recomputed"] or
            body["durable_reopen_reexecutes_c7"] or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        _reject("pointed C7 accounting or authority boundary changed")
    if set(recursively_referenced) != set(indexed):
        _reject("pointed C7 retained an extra or missing artifact")
    if any(indexed[key] != value
           for key, value in recursively_referenced.items()):
        _reject("pointed C7 artifact reference changed")
    return {
        "assurance_id": root["assurance_id"],
        "manifest_id": resolved.manifest_id,
        "source_identity_id": source_root["identity_id"],
        "member_count": 3,
        "ring_ordinals": [row["ring_ordinal"] for row in body["rows"]],
        "based_ring_automorphism_orders": orders,
        "joint_replay_count": 3,
        "invariant_candidate_count": 360,
        "all_independent_sp2_envelopes_agreed": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(primary_directory, primary_manifest_id,
             c6_directory, c6_manifest_id,
             identity_directory, identity_manifest_id,
             output_directory):
    output = Path(output_directory).absolute()
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("pointed C7 output must be one fresh directory")
    _emit_progress(
        "INPUT_IDENTITY_REOPEN", "STARTED", unit_id="rank8-pointed-identity",
        unit_ordinal=1, unit_count=1)
    _summary, source_resolved, source_root, source_root_raw = _open_identity(
        primary_directory, primary_manifest_id, c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id)
    _emit_progress(
        "INPUT_IDENTITY_REOPEN", "RETURNED", unit_id="rank8-pointed-identity",
        unit_ordinal=1, unit_count=1)
    execution = _execute(
        source_root, source_root_raw, _source_rows(source_resolved, source_root))
    root = _root_document(_body(identity_manifest_id, execution))
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = list(execution["artifacts"].values())
    assignments.append((root_reference, root_raw))
    registry = _profile_registry()
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        [root_reference], assignments, registry)
    archive = ARCHIVE.open_archive_session(registry)
    _emit_progress(
        "DURABLE_ARCHIVE", "STARTED", unit_id="rank8-pointed-c7-archive",
        unit_ordinal=1, unit_count=1)
    result = archive.archive(resolved, str(output))
    reopened = archive.load(str(output), result["manifest_id"])
    _emit_progress(
        "DURABLE_ARCHIVE", "RETURNED", unit_id="rank8-pointed-c7-archive",
        unit_ordinal=1, unit_count=1)
    _emit_progress(
        "DURABLE_REOPEN", "STARTED", unit_id="rank8-pointed-c7-archive",
        unit_ordinal=1, unit_count=1)
    summary = _deep_validate(
        reopened, primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id)
    _emit_progress(
        "DURABLE_REOPEN", "RETURNED", unit_id="rank8-pointed-c7-archive",
        unit_ordinal=1, unit_count=1)
    return summary


def reopen(primary_directory, primary_manifest_id,
           c6_directory, c6_manifest_id,
           identity_directory, identity_manifest_id,
           assurance_directory, assurance_manifest_id):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(assurance_directory).absolute()), assurance_manifest_id)
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedIndependentC7Rejected(
            "pointed C7 archive did not reopen") from exc
    return _deep_validate(
        resolved, primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id)


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--primary-archive")
    parser.add_argument("--primary-manifest")
    parser.add_argument("--c6-archive")
    parser.add_argument("--c6-manifest")
    parser.add_argument("--identity-archive")
    parser.add_argument("--identity-manifest")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print("rank8 pointed independent C7: UNRUN (explicit --run-real required)")
        return 0
    required = (
        arguments.primary_archive, arguments.primary_manifest,
        arguments.c6_archive, arguments.c6_manifest,
        arguments.identity_archive, arguments.identity_manifest,
        arguments.output_dir)
    if not all(required):
        parser.error("--run-real requires all input archives/manifests and output")
    if arguments.reopen_manifest:
        result = reopen(
            arguments.primary_archive, arguments.primary_manifest,
            arguments.c6_archive, arguments.c6_manifest,
            arguments.identity_archive, arguments.identity_manifest,
            arguments.output_dir, arguments.reopen_manifest)
    else:
        result = run_real(
            arguments.primary_archive, arguments.primary_manifest,
            arguments.c6_archive, arguments.c6_manifest,
            arguments.identity_archive, arguments.identity_manifest,
            arguments.output_dir)
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
