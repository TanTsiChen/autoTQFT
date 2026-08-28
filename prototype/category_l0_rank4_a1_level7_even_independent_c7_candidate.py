#!/usr/bin/env python3
"""Independent C7 assurance for the verified R4_005 A1 level-7 object.

This lane owns the exact R4 joins, singleton denominator, durable root, and
authority boundary.  The complete minimizer-fibre replay remains in the shared
exact C7 archive core used by the other category-identity lanes.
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
import category_l0_exact_independent_c7_archive_core_candidate as CORE
import category_l0_rank4_a1_level7_even_category_identity_candidate as IDENTITY_ROOT
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT


SCHEMA = "category-l0-rank4-a1-level7-even-independent-c7@v1-candidate"
ID_PREFIX = "category-l0-rank4-a1-level7-even-independent-c7-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank4-a1-level7-even-independent-c7-implementation-"
    "sha256-")
MATH_PREFIX = (
    "category-l0-rank4-a1-level7-even-independent-c7-math-sha256-")

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank4_a1_level7_even_independent_c7_v1_candidate."
    "schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank4_a1_level7_even_independent_c7_candidate.py",
    "prototype/schemas/category_l0_rank4_a1_level7_even_independent_c7_v1_candidate.schema.json",
    "prototype/category_l0_exact_independent_c7_archive_core_candidate.py",
    "prototype/category_l0_rank4_a1_level7_even_category_identity_candidate.py",
    "prototype/solver_verifier_cr1_independent_c7.py",
    "prototype/atlas_fr_independent_c7.py",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/canonical_identity.py",
    "prototype/solver_verifier_contract.py",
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


class Rank4A1Level7EvenIndependentC7Rejected(ValueError):
    """The R4 identity archive, C7 replay, or durable join changed."""


class Rank4A1Level7EvenIndependentC7Unavailable(RuntimeError):
    """The fresh independent C7 evaluator did not return normally."""


def _reject(message):
    raise Rank4A1Level7EvenIndependentC7Rejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactIndependentC7ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(str(exc)) from exc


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
        raise Rank4A1Level7EvenIndependentC7Rejected(
            "R4_005 C7 schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(
            "R4_005 C7 root fails its strict schema") from exc
    body = document["body"]
    if document["assurance_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("R4_005 C7 root address changed")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("R4_005 C7 artifact index changed")
    if any(body[field] is not False for field in _FALSE_AUTHORITIES):
        _reject("R4_005 C7 root acquired authority")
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
    return _validate_root(_parse_json(raw, "R4_005 C7 root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="assurance_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _implementation_loader(raw):
    try:
        return CORE.C7_RECORD.loads_implementation(raw)
    except (KeyError, TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(
            "R4_005 C7 implementation is invalid") from exc


def _canonical_loader(raw):
    return _parse_json(raw, "R4_005 C7 evidence")


def _opaque_loader(raw):
    if not isinstance(raw, bytes):
        _reject("R4_005 C7 source is not exact bytes")
    return raw


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    common = CORE.common_child_profiles()
    child_profiles = {IDENTITY_ROOT.SCHEMA: "application/json", **common}
    targets = tuple(sorted(child_profiles))
    profiles = [CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank4-a1-level7-even-independent-c7-root@candidate-v1"),
        dependency_extraction_profile="complete-root-artifact-index@v1",
        dependency_rules=(("assurance_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )]
    opaque = {"json-document-source@v1", "json-schema-source@v1"}
    for schema, media_type in sorted(child_profiles.items()):
        if schema == IDENTITY_ROOT.SCHEMA:
            loader = IDENTITY_ROOT._root_loader
        elif schema == CORE.C7_RECORD.IMPLEMENTATION_SCHEMA:
            loader = _implementation_loader
        elif schema in opaque or media_type != "application/json":
            loader = _opaque_loader
        else:
            loader = _canonical_loader
        profiles.append(CLOSURE.ArtifactProfile(
            artifact_schema=schema,
            media_type=media_type,
            byte_validation_profile=(
                "exact-byte-sequence@v1"
                if schema in opaque or media_type != "application/json"
                else "autotqft-exact-json@v1"),
            identity_validation_profile=(
                "rank4-a1-level7-even-independent-c7-child-%s@candidate-v1" %
                schema),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def _emit_progress(phase, state, *, unit_id, unit_ordinal, unit_count):
    try:
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "rank4_a1_level7_even_independent_c7",
            "context": "CATEGORY_IDENTITY_ASSURANCE",
            "phase": phase,
            "unit_kind": "JOINT_F_R_REPLAY" if phase == "JOINT_C7" else phase,
            "unit_id": unit_id,
            "unit_ordinal": unit_ordinal,
            "unit_count": unit_count,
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


def _require_live_evaluator_runtime(environment):
    for key in ("JULIA_BIN", "JULIA_VERIFY_PROJECT"):
        value = environment.get(key, "")
        live = os.environ.get(key, "")
        if (
                not isinstance(value, str) or not value.strip() or
                not isinstance(live, str) or live.strip() != value.strip()):
            raise Rank4A1Level7EvenIndependentC7Unavailable(
                "R4_005 C7 requires %s in its live process environment" % key)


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
    except (
            IDENTITY_ROOT.Rank4A1Level7EvenCategoryIdentityRejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(
            "R4_005 identity did not deeply reopen") from exc
    if (
            summary["member_count"] != 1 or
            summary["ring_id"] != "R4_005" or
            summary["cohort_ordinal"] != 5 or
            root["identity_id"] != summary["identity_id"] or
            resolved.manifest_id != summary["manifest_id"]):
        _reject("R4_005 C7 source denominator changed")
    return summary, resolved, root, root_raw


def _source_rows(resolved, root):
    if len(root["body"]["rows"]) != 1:
        _reject("R4_005 C7 identity row count changed")
    rows = []
    for row in root["body"]["rows"]:
        subject_raw = resolved.artifact_bytes(row["subject"]["artifact_id"])
        kernel_raw = resolved.artifact_bytes(row["sp2_kernel"]["artifact_id"])
        kernel = _parse_json(kernel_raw, "R4_005 SP2 kernel")
        if (
                row["coordinates"] != IDENTITY_ROOT.PRIMARY._coordinates() or
                row["occurrence_id"] != IDENTITY_ROOT.OCCURRENCE_ID or
                row["fusion_category_identity_id"] !=
                    kernel["fusion_semantic_parent"]["id"] or
                row["braided_category_identity_id"] !=
                    kernel["semantic_subject"]["id"] or
                row["identity_outcome"] != "PROVED"):
            _reject("R4_005 C7 source identity changed")
        rows.append({
            "coordinates": _copy_exact(row["coordinates"]),
            "occurrence_id": row["occurrence_id"],
            "subject": _copy_exact(row["subject"]),
            "subject_raw": subject_raw,
            "sp2_kernel": _copy_exact(row["sp2_kernel"]),
            "kernel_raw": kernel_raw,
        })
    try:
        return CORE.validate_source_rows(tuple(rows))
    except CORE.ExactIndependentC7ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(str(exc)) from exc


def _execute(identity_root, identity_root_raw, rows):
    try:
        execution = CORE.execute(
            tuple({key: row[key] for key in (
                "coordinates", "occurrence_id", "subject", "subject_raw",
                "sp2_kernel", "kernel_raw")}
                for row in rows),
            math_prefix=MATH_PREFIX,
            progress=lambda state, unit_id, ordinal, total: _emit_progress(
                "JOINT_C7", state, unit_id=unit_id,
                unit_ordinal=ordinal, unit_count=total))
    except CORE.ExactIndependentC7ArchiveCoreUnavailable as exc:
        raise Rank4A1Level7EvenIndependentC7Unavailable(str(exc)) from exc
    except CORE.ExactIndependentC7ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(str(exc)) from exc
    identity_reference = CONTRACT.artifact_reference(
        identity_root["identity_id"], IDENTITY_ROOT.SCHEMA, identity_root_raw)
    CORE.put_artifact(
        execution["artifacts"], identity_reference, identity_root_raw)
    execution["identity_reference"] = identity_reference
    return execution


def _body(identity_manifest_id, execution):
    rows = execution["rows"]
    if len(rows) != 1:
        _reject("R4_005 C7 result denominator changed")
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
        "member_count": 1,
        "joint_replay_count": 1,
        "evaluator_launch_count": 1,
        "based_ring_minimizer_count": rows[0][
            "based_ring_automorphism_order"],
        "invariant_candidate_count": rows[0]["joint_candidate_count"],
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
        _reject("R4_005 C7 reopen is not resolved")
    if len(resolved.root_ids) != 1:
        _reject("R4_005 C7 root count changed")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["assurance_id"] != root_id:
        _reject("R4_005 C7 root address changed")
    body = root["body"]
    if body["implementation"] != _implementation_reference():
        _reject("R4_005 C7 implementation changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != physical:
        _reject("R4_005 C7 physical closure changed")

    summary, source_resolved, source_root, source_raw = _open_identity(
        primary_directory, primary_manifest_id, c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id)
    source_reference = CONTRACT.artifact_reference(
        source_root["identity_id"], IDENTITY_ROOT.SCHEMA, source_raw)
    if (
            body["source_identity_manifest_id"] != identity_manifest_id or
            body["source_identity"] != source_reference or
            resolved.artifact_bytes(source_reference["artifact_id"]) !=
                source_raw):
        _reject("R4_005 C7 source identity join changed")
    referenced = {source_reference["artifact_id"]: source_reference}
    source_rows = _source_rows(source_resolved, source_root)
    plain_rows = tuple({key: row[key] for key in (
        "coordinates", "occurrence_id", "subject", "subject_raw",
        "sp2_kernel", "kernel_raw")}
        for row in source_rows)
    try:
        implementation_reference, orders, children = CORE.validate_reopened(
            resolved, body["rows"], plain_rows, math_prefix=MATH_PREFIX)
    except CORE.ExactIndependentC7ArchiveCoreRejected as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(str(exc)) from exc
    if body["independent_c7_implementation"] != implementation_reference:
        _reject("R4_005 C7 implementation reference changed")
    for identity, reference in children.items():
        prior = referenced.get(identity)
        if prior is not None and prior != reference:
            _reject("R4_005 C7 recursive reference collided")
        referenced[identity] = reference
    candidate_count = sum(2 * order for order in orders)
    if (
            len(orders) != 1 or
            body["member_count"] != 1 or
            body["joint_replay_count"] != 1 or
            body["evaluator_launch_count"] != 1 or
            body["based_ring_minimizer_count"] != orders[0] or
            body["invariant_candidate_count"] != candidate_count or
            not body["all_source_identities_deep_reopened"] or
            not body["all_complete_minimizer_fibres_consumed"] or
            not body["all_independent_sp2_envelopes_agreed"] or
            not body["complete_independent_implementation_closure_retained"] or
            not body["independent_c7_assurance_established"] or
            body["primary_c7_implementation_imported"] or
            body["category_algebra_recomputed"] or
            body["durable_reopen_reexecutes_c7"]):
        _reject("R4_005 C7 accounting changed")
    if set(referenced) != set(indexed):
        _reject("R4_005 C7 retained extra artifacts")
    if any(indexed[identity] != reference
           for identity, reference in referenced.items()):
        _reject("R4_005 C7 reference changed")
    coordinates = body["rows"][0]["coordinates"]
    if coordinates != IDENTITY_ROOT.PRIMARY._coordinates():
        _reject("R4_005 C7 coordinates changed")
    return {
        "assurance_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_identity_id": summary["identity_id"],
        "member_count": 1,
        "source": coordinates["source"],
        "ring_id": coordinates["ring_id"],
        "cohort_ordinal": coordinates["cohort_ordinal"],
        "based_ring_automorphism_order": orders[0],
        "joint_replay_count": 1,
        "invariant_candidate_count": candidate_count,
        "all_independent_sp2_envelopes_agreed": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _require_output(output, primary_directory, c6_directory,
                    identity_directory, environment):
    try:
        target = IDENTITY_ROOT._require_output(
            output, primary_directory, c6_directory, environment)
        identity = Path(os.path.realpath(Path(identity_directory).absolute()))
    except (
            IDENTITY_ROOT.Rank4A1Level7EvenCategoryIdentityRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(
            "R4_005 C7 output isolation failed") from exc
    if (
            IDENTITY_ROOT.PRIMARY._contains(identity, target) or
            IDENTITY_ROOT.PRIMARY._contains(target, identity)):
        _reject("R4_005 C7 output overlaps its identity archive")
    return target


def run_real(primary_directory, primary_manifest_id,
             c6_directory, c6_manifest_id,
             identity_directory, identity_manifest_id,
             output_directory, *, environment=None):
    configured = os.environ.copy() if environment is None else dict(environment)
    output = _require_output(
        Path(output_directory).absolute(), primary_directory, c6_directory,
        identity_directory, configured)
    _require_live_evaluator_runtime(configured)
    _emit_progress(
        "INPUT_IDENTITY_REOPEN", "STARTED", unit_id="r4-005-identity",
        unit_ordinal=1, unit_count=1)
    _summary, source_resolved, source_root, source_raw = _open_identity(
        primary_directory, primary_manifest_id, c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id)
    source_rows = _source_rows(source_resolved, source_root)
    _emit_progress(
        "INPUT_IDENTITY_REOPEN", "RETURNED", unit_id="r4-005-identity",
        unit_ordinal=1, unit_count=1)
    execution = _execute(source_root, source_raw, source_rows)
    root = _root_document(_body(identity_manifest_id, execution))
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = list(execution["artifacts"].values())
    assignments.append((root_reference, root_raw))
    registry = _profile_registry()
    try:
        resolved, _canonical = CLOSURE.build_and_resolve_closure(
            [root_reference], assignments, registry)
        _emit_progress(
            "DURABLE_ARCHIVE", "STARTED", unit_id="r4-005-c7",
            unit_ordinal=1, unit_count=1)
        archive = ARCHIVE.open_archive_session(registry)
        archived = archive.archive(resolved, str(output))
        reopened = archive.load(str(output), archived["manifest_id"])
        _emit_progress(
            "DURABLE_ARCHIVE", "RETURNED", unit_id="r4-005-c7",
            unit_ordinal=1, unit_count=1)
        _emit_progress(
            "DURABLE_REOPEN", "STARTED", unit_id="r4-005-c7",
            unit_ordinal=1, unit_count=1)
        result = _deep_validate(
            reopened, primary_directory, primary_manifest_id,
            c6_directory, c6_manifest_id,
            identity_directory, identity_manifest_id)
        _emit_progress(
            "DURABLE_REOPEN", "RETURNED", unit_id="r4-005-c7",
            unit_ordinal=1, unit_count=1)
        return result
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(
            "R4_005 C7 archive did not close") from exc


def reopen(primary_directory, primary_manifest_id,
           c6_directory, c6_manifest_id,
           identity_directory, identity_manifest_id,
           assurance_directory, assurance_manifest_id):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(assurance_directory).absolute()), assurance_manifest_id)
        return _deep_validate(
            resolved, primary_directory, primary_manifest_id,
            c6_directory, c6_manifest_id,
            identity_directory, identity_manifest_id)
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            CORE.ExactIndependentC7ArchiveCoreRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank4A1Level7EvenIndependentC7Rejected(
            "R4_005 C7 archive did not reopen") from exc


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
    args = parser.parse_args(argv)
    if not args.run_real:
        print(
            "rank4 R4_005 A1 level7 even independent C7: UNRUN "
            "(explicit --run-real required)")
        return 0
    required = (
        args.primary_archive, args.primary_manifest,
        args.c6_archive, args.c6_manifest,
        args.identity_archive, args.identity_manifest, args.output_dir)
    if not all(required):
        parser.error("--run-real requires all input archives/manifests and output")
    if args.reopen_manifest:
        result = reopen(
            args.primary_archive, args.primary_manifest,
            args.c6_archive, args.c6_manifest,
            args.identity_archive, args.identity_manifest,
            args.output_dir, args.reopen_manifest)
    else:
        result = run_real(
            args.primary_archive, args.primary_manifest,
            args.c6_archive, args.c6_manifest,
            args.identity_archive, args.identity_manifest,
            args.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
