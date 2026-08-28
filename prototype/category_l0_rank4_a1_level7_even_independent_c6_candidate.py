#!/usr/bin/env python3
"""Independent C6 assurance for the verified R4_005 A1-even object.

Lane-specific code owns only the frozen R4 coordinates, primary-root join,
durable root, and authority boundary.  The shared independent-C6 archive core
owns the separate Julia implementation, F/R execution, receipt construction,
source/runtime closure, and public physical replay.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import sys

import jsonschema

import canonical_identity as CI
import category_l0_exact_independent_c6_archive_core_candidate as CORE
import category_l0_rank4_a1_level7_even_local_verification_candidate as PRIMARY
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT


SCHEMA = "category-l0-rank4-a1-level7-even-independent-c6@v1-candidate"
ID_PREFIX = "category-l0-rank4-a1-level7-even-independent-c6-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank4-a1-level7-even-independent-c6-implementation-sha256-")
CONTRACT_PROPOSITION = "rank4-a1-level7-even-primary-archive-binding@v1"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank4_a1_level7_even_independent_c6_v1_candidate."
    "schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank4_a1_level7_even_independent_c6_candidate.py",
    "prototype/schemas/category_l0_rank4_a1_level7_even_independent_c6_v1_candidate.schema.json",
    "prototype/category_l0_exact_independent_c6_archive_core_candidate.py",
    "prototype/category_l0_rank4_a1_level7_even_local_verification_candidate.py",
    "prototype/schemas/category_l0_rank4_a1_level7_even_local_verification_v1_candidate.schema.json",
    "prototype/solver_verifier_causal_family_independent_c6.py",
    "prototype/solver_verifier_contract.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/exact_runtime_attestation_v2.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/db_schema.py",
    "prototype/canonical_identity.py",
    "requirements.txt",
)
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "search_coverage_authority": False,
    "general_solver_skip_authority": False,
    "categorification_exhaustion_authority": False,
    "equivalence_authority": False,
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
_PROGRESS_PHASES = ("SOURCE_REOPEN", "INDEPENDENT_C6", "PHYSICAL_ARCHIVE")


class Rank4A1Level7EvenIndependentC6Rejected(ValueError):
    """The primary archive, independent kernel, or durable join changed."""


class Rank4A1Level7EvenIndependentC6Unavailable(RuntimeError):
    """The fresh independent Julia C6 process did not return normally."""


def _reject(message):
    raise Rank4A1Level7EvenIndependentC6Rejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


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
        raise Rank4A1Level7EvenIndependentC6Rejected(
            "R4_005 independent-C6 schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(str(exc)) from exc


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(
            "R4_005 independent-C6 root fails its strict schema") from exc
    body = document["body"]
    if document["assurance_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("R4_005 independent-C6 identity is stale")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("R4_005 independent-C6 artifact index changed")
    if any(body[name] is not False for name in _FALSE_AUTHORITIES):
        _reject("R4_005 independent-C6 root acquired authority")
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
    return CONTRACT.artifact_reference(document["assurance_id"], SCHEMA, raw)


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "R4_005 independent-C6 root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="assurance_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    targets = tuple(sorted(
        set(CORE.common_artifact_schemas()) | {PRIMARY.SCHEMA}))
    root_profile = CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank4-a1-level7-even-independent-c6-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-rank4-a1-level7-even-independent-c6-index@v1"),
        dependency_rules=(("assurance_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )
    primary_profile = CLOSURE.ArtifactProfile(
        artifact_schema=PRIMARY.SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank4-a1-level7-even-primary-root-content-address@candidate-v1"),
        dependency_extraction_profile="no-dependencies@v1",
        dependency_rules=(),
        validator=PRIMARY._root_loader,
        dependency_extractor=_no_dependencies,
    )
    try:
        return CORE.compile_profile_registry((root_profile, primary_profile))
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(str(exc)) from exc


def _emit_progress(phase, state):
    try:
        if phase not in _PROGRESS_PHASES or state not in {"STARTED", "RETURNED"}:
            return
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "category_l0_rank4_a1_level7_even_independent_c6",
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


def _open_primary(archive_directory, manifest_id):
    try:
        summary = PRIMARY.reopen(archive_directory, manifest_id)
        archive = PRIMARY.ARCHIVE.open_archive_session(PRIMARY._profile_registry())
        resolved = archive.load(
            str(Path(archive_directory).absolute()), manifest_id)
        if PRIMARY._deep_validate(resolved) != summary:
            _reject("R4_005 C6 source changed between public reopens")
        root_id = resolved.root_ids[0]
        root_raw = resolved.artifact_bytes(root_id)
        root = PRIMARY._root_loader(root_raw)
    except (
            PRIMARY.Rank4A1Level7EvenLocalVerificationRejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(
            "R4_005 C6 source did not deeply reopen") from exc
    if (
            summary["ring_id"] != PRIMARY.ROUTE.RING_ID or
            summary["cohort_ordinal"] != PRIMARY.ROUTE.COHORT_ORDINAL or
            summary["source"] != "A1_LEVEL_7_EVEN_FULL_SUBCATEGORY" or
            len(summary["receipt_ids"]) != 1):
        _reject("R4_005 C6 source denominator changed")
    return summary, resolved, root, root_raw


def _body(source_manifest_id, execution):
    all_proved = all(row["outcome"] == "PROVED" for row in execution["rows"])
    return {
        "implementation": _implementation_reference(),
        "source_verification_manifest_id": source_manifest_id,
        "source_verification": execution["source_reference"],
        "independent_implementation": execution["implementation_reference"],
        "runtime_contract": execution["runtime_reference"],
        "kernel_input": execution["input_reference"],
        "kernel_result": execution["kernel_reference"],
        "rows": execution["rows"],
        "artifact_index": sorted(
            [reference for reference, _raw in execution["artifacts"].values()],
            key=lambda row: row["artifact_id"]),
        "member_count": 1,
        "fusion_execution_count": execution["kernel"]["fusion_execution_count"],
        "braided_execution_count": execution["kernel"][
            "braided_kernel_execution_count"],
        "one_fresh_independent_process": True,
        "primary_implementation_excluded_from_independent_kernel": True,
        "every_primary_and_independent_outcome_proved": all_proved,
        "independent_c6_assurance_established": all_proved,
        "solver_invoked": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, source_directory, source_manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("R4_005 C6 reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("R4_005 C6 closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["assurance_id"] != root_id:
        _reject("R4_005 C6 root identity changed")
    body = root["body"]
    if (
            body["implementation"] != _implementation_reference() or
            body["source_verification_manifest_id"] != source_manifest_id):
        _reject("R4_005 C6 source binding changed")
    source_summary, source_resolved, source_root, source_raw = _open_primary(
        source_directory, source_manifest_id)
    _fusion, _braided, source_rows = CORE.source_inventory(
        source_resolved, source_root["body"]["rows"])
    try:
        receipt_ids, kernel = CORE.validate_reopened(
            resolved, root_id, body["artifact_index"],
            source_root["verification_id"], PRIMARY.SCHEMA, source_raw,
            source_rows, body, contract_proposition=CONTRACT_PROPOSITION)
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(str(exc)) from exc
    if (
            body["member_count"] != 1 or
            body["fusion_execution_count"] != 1 or
            body["braided_execution_count"] != 1 or
            kernel["fusion_execution_count"] != 1 or
            kernel["braided_kernel_execution_count"] != 1 or
            not body["every_primary_and_independent_outcome_proved"] or
            not body["independent_c6_assurance_established"] or
            len(receipt_ids) != 1):
        _reject("R4_005 C6 positive accounting changed")
    coordinates = body["rows"][0]["coordinates"]
    if coordinates != PRIMARY._coordinates():
        _reject("R4_005 C6 coordinates changed")
    return {
        "assurance_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_verification_id": source_summary["verification_id"],
        "source_verification_manifest_id": source_manifest_id,
        "member_count": 1,
        "source": coordinates["source"],
        "ring_id": coordinates["ring_id"],
        "cohort_ordinal": coordinates["cohort_ordinal"],
        "source_to_target": _copy_exact(coordinates["source_to_target"]),
        "coordinate_counts": _copy_exact(coordinates["coordinate_counts"]),
        "independent_receipt_ids": list(receipt_ids),
        "fusion_execution_count": 1,
        "braided_execution_count": 1,
        "every_primary_and_independent_outcome_proved": True,
        "independent_c6_assurance_established": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _require_output(output, source_directory, environment):
    try:
        target = PRIMARY._require_fresh_output(output, environment)
        source = Path(os.path.realpath(Path(source_directory).absolute()))
    except (
            PRIMARY.Rank4A1Level7EvenLocalVerificationRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(
            "R4_005 C6 output isolation failed") from exc
    if PRIMARY._contains(source, target) or PRIMARY._contains(target, source):
        _reject("R4_005 C6 output overlaps its source archive")
    return target


def run_real(source_directory, source_manifest_id, output_directory, *,
             environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    output = _require_output(
        Path(output_directory).absolute(), source_directory, configured)
    _emit_progress("SOURCE_REOPEN", "STARTED")
    source_summary, source_resolved, source_root, source_raw = _open_primary(
        source_directory, source_manifest_id)
    fusion, braided, rows = CORE.source_inventory(
        source_resolved, source_root["body"]["rows"])
    _emit_progress("SOURCE_REOPEN", "RETURNED")
    _emit_progress("INDEPENDENT_C6", "STARTED")
    try:
        execution = CORE.execute(
            source_summary["verification_id"], PRIMARY.SCHEMA, source_raw,
            fusion, braided, rows, configured,
            contract_proposition=CONTRACT_PROPOSITION)
    except CORE.ExactIndependentC6ArchiveCoreUnavailable as exc:
        raise Rank4A1Level7EvenIndependentC6Unavailable(str(exc)) from exc
    except CORE.ExactIndependentC6ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(str(exc)) from exc
    _emit_progress("INDEPENDENT_C6", "RETURNED")
    if len(execution["rows"]) != 1 or execution["rows"][0]["outcome"] != "PROVED":
        _reject("R4_005 independent C6 was not positive")
    root = _root_document(_body(source_manifest_id, execution))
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
            reopened, source_directory, source_manifest_id)
        _emit_progress("PHYSICAL_ARCHIVE", "RETURNED")
        return result
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(
            "R4_005 independent-C6 archive did not close") from exc


def reopen(source_directory, source_manifest_id,
           assurance_directory, assurance_manifest_id):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(assurance_directory).absolute()), assurance_manifest_id)
        return _deep_validate(resolved, source_directory, source_manifest_id)
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            CORE.ExactIndependentC6ArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC6Rejected(
            "R4_005 independent-C6 archive did not reopen") from exc


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--source-archive")
    parser.add_argument("--source-manifest-id")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest-id")
    args = parser.parse_args(argv)
    if not args.run_real:
        print(
            "rank4 A1 level7 even independent C6: UNRUN "
            "(explicit --run-real required)")
        return 0
    for field in ("source_archive", "source_manifest_id", "output_dir"):
        if not getattr(args, field):
            parser.error("--run-real requires --" + field.replace("_", "-"))
    if args.reopen_manifest_id:
        result = reopen(
            args.source_archive, args.source_manifest_id,
            args.output_dir, args.reopen_manifest_id)
    else:
        result = run_real(
            args.source_archive, args.source_manifest_id,
            args.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
