#!/usr/bin/env python3
"""Durable SP2 identity for the independently verified R4_005 object."""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import sys

import jsonschema

import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate as C6_CORE
import category_l0_exact_sp2_identity_archive_core_candidate as CORE
import category_l0_rank4_a1_level7_even_independent_c6_candidate as C6
import category_l0_rank4_a1_level7_even_local_verification_candidate as PRIMARY
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v3 as RUNTIME
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT


SCHEMA = "category-l0-rank4-a1-level7-even-category-identity@v1-candidate"
ID_PREFIX = "category-l0-rank4-a1-level7-even-category-identity-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank4-a1-level7-even-category-identity-implementation-"
    "sha256-")
KERNEL_PREFIX = "category-l0-rank4-a1-level7-even-sp2-kernel-sha256-"
OCCURRENCE_ID = "rank4-r4-005-a1-level7-even-000005"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank4_a1_level7_even_category_identity_v1_candidate."
    "schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank4_a1_level7_even_category_identity_candidate.py",
    "prototype/schemas/category_l0_rank4_a1_level7_even_category_identity_v1_candidate.schema.json",
    "prototype/category_l0_exact_sp2_identity_archive_core_candidate.py",
    "prototype/category_l0_rank4_a1_level7_even_local_verification_candidate.py",
    "prototype/category_l0_rank4_a1_level7_even_independent_c6_candidate.py",
    "prototype/category_l0_exact_independent_c6_archive_core_candidate.py",
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/atlas_f_primary_artifact.py",
    "prototype/atlas_n_primary_artifact.py",
    "prototype/atlas_r_primary_artifact.py",
    "prototype/atlas_r_scalar_subject.py",
    "prototype/canonical_gauge_lattice.py",
    "prototype/kb_identity_v2.py",
    "prototype/exact_runtime_attestation_v3.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/canonical_identity.py",
    "prototype/solver_verifier_contract.py",
    "requirements.txt",
)
_CHILD_SCHEMAS = (
    PRIMARY.SCHEMA,
    C6.SCHEMA,
    PRIMARY.SUBJECT_SCHEMA,
    CONTRACT.RECEIPT_SCHEMA,
    RUNTIME.SCHEMA,
    IDENTITY.KERNEL_SCHEMA,
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "search_coverage_authority": False,
    "general_solver_skip_authority": False,
    "categorification_exhaustion_authority": False,
    "equivalence_authority": False,
    "own_canon_authority": False,
    "external_comparison_authority": False,
    "novelty_authority": False,
    "r4_search_disposition_authority": False,
    "background_process_control_authority": False,
    "activation_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
    "resume_authority": False,
    "standalone_authority": False,
}
_PROGRESS_PREFIX = "AUTOTQFT_PROGRESS "
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_PHASES = ("INPUT_REOPEN", "SP2_BATCH", "PHYSICAL_ARCHIVE")


class Rank4A1Level7EvenCategoryIdentityRejected(ValueError):
    """An input archive, SP2 kernel, or durable identity changed."""


class Rank4A1Level7EvenCategoryIdentityUnavailable(RuntimeError):
    """The exact runtime or one-process SP2 batch was unavailable."""


def _reject(message):
    raise Rank4A1Level7EvenCategoryIdentityRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactSP2IdentityArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(str(exc)) from exc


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
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(
            "R4_005 category-identity schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(
            "R4_005 category-identity root fails its strict schema") from exc
    body = document["body"]
    if document["identity_id"] != ID_PREFIX + _sha256(CI.canonical_bytes(body)):
        _reject("R4_005 category-identity root address changed")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("R4_005 category-identity artifact index changed")
    if any(body[field] is not False for field in _FALSE_AUTHORITIES):
        _reject("R4_005 category-identity root acquired authority")
    return document


def _root_document(body):
    exact = _copy_exact(body)
    return _validate_root({
        "schema": SCHEMA,
        "identity_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    })


def _root_reference(document):
    raw = CI.canonical_bytes(document)
    return CONTRACT.artifact_reference(document["identity_id"], SCHEMA, raw)


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "R4_005 category-identity root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="identity_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _canonical_loader(raw):
    return _parse_json(raw, "R4_005 category-identity child")


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    profiles = [CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank4-a1-level7-even-category-identity-root@candidate-v1"),
        dependency_extraction_profile="root-artifact-index@v1",
        dependency_rules=(("identity_artifact", tuple(_CHILD_SCHEMAS)),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )]
    for schema in _CHILD_SCHEMAS:
        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "rank4-a1-level7-even-category-identity-child-%s@candidate-v1" %
                schema),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_canonical_loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def _emit_progress(phase, state):
    try:
        if phase not in _PROGRESS_PHASES or state not in {"STARTED", "RETURNED"}:
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "category_l0_rank4_a1_level7_even_category_identity",
            "context": "RUN",
            "phase": phase,
            "unit_kind": "campaign_phase",
            "unit_id": phase,
            "unit_ordinal": _PROGRESS_PHASES.index(phase) + 1,
            "unit_count": len(_PROGRESS_PHASES),
            "state": state,
            "message": "best-effort operational progress only",
            "scientific_authority": False,
            "execution_authority": False,
            "resume_authority": False,
            "standalone_authority": False,
        }
        sys.stderr.write(_PROGRESS_PREFIX + CI.canonical_json(event) + "\n")
        sys.stderr.flush()
    except Exception:
        return


def _open_inputs(primary_directory, primary_manifest_id,
                 c6_directory, c6_manifest_id):
    try:
        primary_summary, primary_resolved, primary_root, primary_raw = (
            C6._open_primary(primary_directory, primary_manifest_id))
        c6_summary = C6.reopen(
            primary_directory, primary_manifest_id,
            c6_directory, c6_manifest_id)
        c6_archive = ARCHIVE.open_archive_session(C6._profile_registry())
        c6_resolved = c6_archive.load(
            str(Path(c6_directory).absolute()), c6_manifest_id)
        if C6._deep_validate(
                c6_resolved, primary_directory, primary_manifest_id) != c6_summary:
            _reject("R4_005 identity C6 input changed between reopens")
        c6_raw = c6_resolved.artifact_bytes(c6_resolved.root_ids[0])
        c6_root = C6._root_loader(c6_raw)
    except (
            PRIMARY.Rank4A1Level7EvenLocalVerificationRejected,
            C6.Rank4A1Level7EvenIndependentC6Rejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(
            "R4_005 identity inputs did not deeply reopen") from exc
    if (
            primary_summary["ring_id"] != "R4_005" or
            primary_summary["cohort_ordinal"] != 5 or
            c6_summary["member_count"] != 1 or
            c6_summary["ring_id"] != "R4_005" or
            c6_root["body"]["source_verification_manifest_id"] !=
                primary_manifest_id):
        _reject("R4_005 identity input denominator changed")
    _fusion, _braided, source_rows = C6_CORE.source_inventory(
        primary_resolved, primary_root["body"]["rows"])
    c6_rows = c6_root["body"]["rows"]
    if len(source_rows) != 1 or len(c6_rows) != 1:
        _reject("R4_005 identity row denominator changed")
    source = source_rows[0]
    independent = c6_rows[0]
    if (
            independent["coordinates"] != source["coordinates"] or
            independent["subject"] != source["subject"] or
            independent["primary_receipt"] !=
                source["primary_receipt_reference"] or
            independent["outcome"] != "PROVED"):
        _reject("R4_005 primary/C6 row join changed")
    independent_raw = c6_resolved.artifact_bytes(
        independent["independent_receipt"]["artifact_id"])
    row = {
        "coordinates": _copy_exact(source["coordinates"]),
        "occurrence_id": OCCURRENCE_ID,
        "subject": _copy_exact(source["subject"]),
        "subject_raw": source["subject_raw"],
        "primary_receipt": _copy_exact(source["primary_receipt_reference"]),
        "primary_receipt_raw": source["primary_receipt_raw"],
        "independent_receipt": _copy_exact(independent["independent_receipt"]),
        "independent_receipt_raw": independent_raw,
    }
    return {
        "primary_summary": primary_summary,
        "primary_root": primary_root,
        "primary_raw": primary_raw,
        "c6_summary": c6_summary,
        "c6_root": c6_root,
        "c6_raw": c6_raw,
        "source_rows": (row,),
    }


def _execute(inputs, environment):
    try:
        execution = CORE.execute(
            inputs["source_rows"], environment, kernel_prefix=KERNEL_PREFIX)
    except CORE.ExactSP2IdentityArchiveCoreUnavailable as exc:
        raise Rank4A1Level7EvenCategoryIdentityUnavailable(str(exc)) from exc
    except CORE.ExactSP2IdentityArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(str(exc)) from exc
    primary_reference = CONTRACT.artifact_reference(
        inputs["primary_root"]["verification_id"], PRIMARY.SCHEMA,
        inputs["primary_raw"])
    c6_reference = CONTRACT.artifact_reference(
        inputs["c6_root"]["assurance_id"], C6.SCHEMA, inputs["c6_raw"])
    for reference, raw in (
            (primary_reference, inputs["primary_raw"]),
            (c6_reference, inputs["c6_raw"])):
        CORE.put_artifact(execution["artifacts"], reference, raw)
    execution["primary_reference"] = primary_reference
    execution["c6_reference"] = c6_reference
    return execution


def _body(primary_manifest_id, c6_manifest_id, execution):
    rows = execution["rows"]
    if len(rows) != 1:
        _reject("R4_005 SP2 row denominator changed")
    row = rows[0]
    return {
        "implementation": _implementation_reference(),
        "identity_implementation": IDENTITY._implementation_binding(),
        "source_verification_manifest_id": primary_manifest_id,
        "source_verification": execution["primary_reference"],
        "source_independent_c6_manifest_id": c6_manifest_id,
        "source_independent_c6": execution["c6_reference"],
        "runtime_contract": execution["runtime_reference"],
        "rows": rows,
        "artifact_index": sorted(
            [reference for reference, _raw in execution["artifacts"].values()],
            key=lambda item: item["artifact_id"]),
        "member_count": 1,
        "exact_n_domain_count": execution["diagnostics"]["n_domain_count"],
        "kernel_process_launch_count": 1,
        "braided_identity_evaluation_count": execution["diagnostics"][
            "braided_identity_evaluation_count"],
        "based_ring_identity_id": row["based_ring_identity_id"],
        "braided_category_identity_id": row["braided_category_identity_id"],
        "single_identity_observed": True,
        "all_input_archives_deep_reopened_before_execution": True,
        "all_primary_and_independent_c6_receipts_proved": True,
        "one_sp2_identity_computed": True,
        "one_shared_sp2_batch_process": True,
        "local_category_algebra_recomputed": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, primary_directory, primary_manifest_id,
                   c6_directory, c6_manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("R4_005 identity reopen is not resolved")
    if len(resolved.root_ids) != 1:
        _reject("R4_005 identity root count changed")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["identity_id"] != root_id:
        _reject("R4_005 identity root address changed")
    body = root["body"]
    if (
            body["implementation"] != _implementation_reference() or
            body["identity_implementation"] != IDENTITY._implementation_binding()):
        _reject("R4_005 identity implementation changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != physical:
        _reject("R4_005 identity physical closure changed")
    inputs = _open_inputs(
        primary_directory, primary_manifest_id, c6_directory, c6_manifest_id)
    expected_primary = CONTRACT.artifact_reference(
        inputs["primary_root"]["verification_id"], PRIMARY.SCHEMA,
        inputs["primary_raw"])
    expected_c6 = CONTRACT.artifact_reference(
        inputs["c6_root"]["assurance_id"], C6.SCHEMA, inputs["c6_raw"])
    if (
            body["source_verification_manifest_id"] != primary_manifest_id or
            body["source_independent_c6_manifest_id"] != c6_manifest_id or
            body["source_verification"] != expected_primary or
            body["source_independent_c6"] != expected_c6):
        _reject("R4_005 identity upstream join changed")
    referenced = {
        expected_primary["artifact_id"]: expected_primary,
        expected_c6["artifact_id"]: expected_c6,
    }
    for reference, raw in (
            (expected_primary, inputs["primary_raw"]),
            (expected_c6, inputs["c6_raw"])):
        if resolved.artifact_bytes(reference["artifact_id"]) != raw:
            _reject("R4_005 copied upstream root changed")
    try:
        kernels, children = CORE.validate_reopened(
            resolved, body["rows"], inputs["source_rows"],
            body["runtime_contract"], kernel_prefix=KERNEL_PREFIX)
    except CORE.ExactSP2IdentityArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(str(exc)) from exc
    for identity, reference in children.items():
        prior = referenced.get(identity)
        if prior is not None and prior != reference:
            _reject("R4_005 identity reference collided")
        referenced[identity] = reference
    row = body["rows"][0]
    if (
            body["member_count"] != 1 or len(kernels) != 1 or
            body["exact_n_domain_count"] != 1 or
            CORE.exact_n_domain_count(inputs["source_rows"]) != 1 or
            body["kernel_process_launch_count"] != 1 or
            body["braided_identity_evaluation_count"] != 1 or
            body["based_ring_identity_id"] != row["based_ring_identity_id"] or
            body["braided_category_identity_id"] !=
                row["braided_category_identity_id"] or
            not body["single_identity_observed"] or
            not body["all_input_archives_deep_reopened_before_execution"] or
            not body["all_primary_and_independent_c6_receipts_proved"] or
            not body["one_sp2_identity_computed"] or
            not body["one_shared_sp2_batch_process"] or
            body["local_category_algebra_recomputed"] or
            body["independent_c7_executed"]):
        _reject("R4_005 identity accounting changed")
    if set(referenced) != set(indexed):
        _reject("R4_005 identity retained extra artifacts")
    if any(indexed[key] != reference for key, reference in referenced.items()):
        _reject("R4_005 identity references changed")
    coordinates = row["coordinates"]
    if coordinates != PRIMARY._coordinates():
        _reject("R4_005 identity coordinates changed")
    return {
        "identity_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_verification_id": inputs["primary_summary"]["verification_id"],
        "source_independent_c6_id": inputs["c6_summary"]["assurance_id"],
        "member_count": 1,
        "source": coordinates["source"],
        "ring_id": coordinates["ring_id"],
        "cohort_ordinal": coordinates["cohort_ordinal"],
        "exact_n_domain_count": 1,
        "based_ring_identity_id": row["based_ring_identity_id"],
        "fusion_category_identity_id": row["fusion_category_identity_id"],
        "braided_category_identity_id": row["braided_category_identity_id"],
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _require_output(output, primary_directory, c6_directory, environment):
    try:
        target = PRIMARY._require_fresh_output(output, environment)
        sources = tuple(Path(os.path.realpath(Path(value).absolute()))
                        for value in (primary_directory, c6_directory))
    except (
            PRIMARY.Rank4A1Level7EvenLocalVerificationRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(
            "R4_005 identity output isolation failed") from exc
    if any(PRIMARY._contains(source, target) or
           PRIMARY._contains(target, source) for source in sources):
        _reject("R4_005 identity output overlaps an input")
    return target


def run_real(primary_directory, primary_manifest_id,
             c6_directory, c6_manifest_id, output_directory, *, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    output = _require_output(
        Path(output_directory).absolute(), primary_directory, c6_directory,
        configured)
    _emit_progress("INPUT_REOPEN", "STARTED")
    inputs = _open_inputs(
        primary_directory, primary_manifest_id, c6_directory, c6_manifest_id)
    _emit_progress("INPUT_REOPEN", "RETURNED")
    _emit_progress("SP2_BATCH", "STARTED")
    execution = _execute(inputs, configured)
    _emit_progress("SP2_BATCH", "RETURNED")
    root = _root_document(_body(primary_manifest_id, c6_manifest_id, execution))
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = list(execution["artifacts"].values())
    assignments.append((root_reference, root_raw))
    try:
        registry = _profile_registry()
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [root_reference], assignments, registry)
        _emit_progress("PHYSICAL_ARCHIVE", "STARTED")
        archive = ARCHIVE.open_archive_session(registry)
        archived = archive.archive(resolved, str(output))
        reopened = archive.load(str(output), archived["manifest_id"])
        result = _deep_validate(
            reopened, primary_directory, primary_manifest_id,
            c6_directory, c6_manifest_id)
        _emit_progress("PHYSICAL_ARCHIVE", "RETURNED")
        return result
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(
            "R4_005 identity archive did not close") from exc


def reopen(primary_directory, primary_manifest_id,
           c6_directory, c6_manifest_id, output_directory, manifest_id):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(str(Path(output_directory).absolute()), manifest_id)
        return _deep_validate(
            resolved, primary_directory, primary_manifest_id,
            c6_directory, c6_manifest_id)
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            CORE.ExactSP2IdentityArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenCategoryIdentityRejected(
            "R4_005 identity archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--primary-archive")
    parser.add_argument("--primary-manifest")
    parser.add_argument("--c6-archive")
    parser.add_argument("--c6-manifest")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest")
    args = parser.parse_args(argv)
    if not args.run_real:
        print(
            "rank4 A1 level7 even category identity: UNRUN "
            "(explicit --run-real required)")
        return 0
    required = (
        args.primary_archive, args.primary_manifest,
        args.c6_archive, args.c6_manifest, args.output_dir)
    if not all(required):
        parser.error("--run-real requires both input archives/manifests and output")
    if args.reopen_manifest:
        result = reopen(
            args.primary_archive, args.primary_manifest,
            args.c6_archive, args.c6_manifest,
            args.output_dir, args.reopen_manifest)
    else:
        result = run_real(
            args.primary_archive, args.primary_manifest,
            args.c6_archive, args.c6_manifest,
            args.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
