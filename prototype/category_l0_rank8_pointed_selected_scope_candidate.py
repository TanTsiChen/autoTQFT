#!/usr/bin/env python3
"""Selected-scope partition for the three proved rank-eight pointed objects.

The exact construction scan selected three and only three trivial pointed
objects from the 45-item rank-eight realization workload.  This successor
consumes their durable category identities and independent C7 assurance,
classifies the underlying abelian groups, and records the exact singleton
partition of that selected construction scope.

The scope is deliberately local: it is not the complete rank-eight category
universe, an external-database comparison, a novelty result, or a release.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
from pathlib import Path
import sys

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_construction_candidate as CONSTRUCTION
import category_l0_rank8_pointed_independent_c7_candidate as C7_ASSURANCE
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import solver_verifier_contract as CONTRACT


ROOT_SCHEMA = "category-l0-rank8-pointed-selected-scope@v1-candidate"
MEMBER_SCHEMA = (
    "category-l0-rank8-pointed-selected-scope-member@v1-candidate")
ROOT_PREFIX = "category-l0-rank8-pointed-selected-scope-sha256-"
MEMBER_PREFIX = "category-l0-rank8-pointed-selected-member-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-pointed-selected-scope-implementation-sha256-")

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_pointed_selected_scope_v1_candidate.schema.json")
_CONSTRUCTION_PATH = (
    _HERE / "category_l0_rank8_pointed_construction_v1_candidate.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_pointed_selected_scope_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_selected_scope_v1_candidate.schema.json",
)
_GROUPS = {
    7: {
        "group_isomorphism_type": "C2xC2xC2",
        "element_order_histogram": {"1": 1, "2": 7},
        "group_exponent": 2,
    },
    71: {
        "group_isomorphism_type": "C4xC2",
        "element_order_histogram": {"1": 1, "2": 3, "4": 4},
        "group_exponent": 4,
    },
    89: {
        "group_isomorphism_type": "C8",
        "element_order_histogram": {
            "1": 1, "2": 1, "4": 2, "8": 4},
        "group_exponent": 8,
    },
}
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "global_own_canon_universe_authority": False,
    "rank8_category_universe_completeness_authority": False,
    "external_comparison_authority": False,
    "three_database_unmatched_authority": False,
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


class Rank8PointedSelectedScopeRejected(ValueError):
    """An input closure, selected member, or exact partition changed."""


def _reject(message):
    raise Rank8PointedSelectedScopeRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _emit_progress(phase, state):
    """Best-effort phase visibility; never an input to the partition."""
    try:
        event = {
            "schema": "scientific-operational-progress-event@v1-candidate",
            "lane": "rank8_pointed_selected_scope",
            "context": "SELECTED_SCOPE_PARTITION",
            "phase": phase,
            "unit_kind": phase,
            "unit_id": "rank8-pointed-selected-scope",
            "unit_ordinal": 1,
            "unit_count": 1,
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
        raise Rank8PointedSelectedScopeRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    except (OSError, TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8PointedSelectedScopeRejected(
            "selected-scope schema is unavailable") from exc
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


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


def _content_document(schema, prefix, body):
    exact = _copy_exact(body)
    key = "scope_id" if schema == ROOT_SCHEMA else "member_id"
    document = {
        "schema": schema,
        key: prefix + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    }
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedSelectedScopeRejected(
            "selected-scope document fails its strict schema") from exc
    return document


def _root_document(body):
    return _content_document(ROOT_SCHEMA, ROOT_PREFIX, body)


def _member_document(body):
    return _content_document(MEMBER_SCHEMA, MEMBER_PREFIX, body)


def _validate_content(document, schema, prefix, key):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedSelectedScopeRejected(
            "selected-scope document fails its strict schema") from exc
    if (
            document.get("schema") != schema or
            document.get(key) != prefix + _sha256(
                CI.canonical_bytes(document.get("body")))):
        _reject("selected-scope content address changed")
    return document


def _root_loader(raw):
    return _validate_content(
        _parse_json(raw, "selected-scope root"),
        ROOT_SCHEMA, ROOT_PREFIX, "scope_id")


def _member_loader(raw):
    return _validate_content(
        _parse_json(raw, "selected-scope member"),
        MEMBER_SCHEMA, MEMBER_PREFIX, "member_id")


def _construction_loader(raw):
    document = _parse_json(raw, "pointed construction")
    try:
        CONSTRUCTION.validate_construction(document)
    except CONSTRUCTION.Rank8PointedConstructionRejected as exc:
        raise Rank8PointedSelectedScopeRejected(
            "pointed construction changed") from exc
    return document


def _source_loader(raw):
    if not isinstance(raw, bytes):
        _reject("selected-scope implementation source is not exact bytes")
    return raw


def _no_dependencies(_value):
    return ()


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="selected_scope_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


@functools.lru_cache(maxsize=1)
def _profile_registry():
    profiles = (
        CLOSURE.ArtifactProfile(
            artifact_schema=ROOT_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "rank8-pointed-selected-scope-root@candidate-v1"),
            dependency_extraction_profile="root-artifact-index@v1",
            dependency_rules=(("selected_scope_artifact", (
                MEMBER_SCHEMA, CONSTRUCTION.SCHEMA, C7_ASSURANCE.SCHEMA,
                "python-source@v1", "json-schema-source@v1")),),
            validator=_root_loader,
            dependency_extractor=_root_occurrences),
        CLOSURE.ArtifactProfile(
            artifact_schema=MEMBER_SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "rank8-pointed-selected-member@candidate-v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(), validator=_member_loader,
            dependency_extractor=_no_dependencies),
        CLOSURE.ArtifactProfile(
            artifact_schema=CONSTRUCTION.SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "rank8-pointed-construction-current-source@candidate-v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(), validator=_construction_loader,
            dependency_extractor=_no_dependencies),
        CLOSURE.ArtifactProfile(
            artifact_schema=C7_ASSURANCE.SCHEMA,
            media_type="application/json",
            byte_validation_profile="autotqft-exact-json@v1",
            identity_validation_profile=(
                "rank8-pointed-c7-root-join@candidate-v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(), validator=C7_ASSURANCE._root_loader,
            dependency_extractor=_no_dependencies),
        CLOSURE.ArtifactProfile(
            artifact_schema="python-source@v1",
            media_type="text/plain",
            byte_validation_profile="opaque-bytes@v1",
            identity_validation_profile="content-sha256@v1",
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(), validator=_source_loader,
            dependency_extractor=_no_dependencies),
        CLOSURE.ArtifactProfile(
            artifact_schema="json-schema-source@v1",
            media_type="application/json",
            byte_validation_profile="opaque-bytes@v1",
            identity_validation_profile="content-sha256@v1",
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(), validator=_source_loader,
            dependency_extractor=_no_dependencies),
    )
    return CLOSURE.compile_candidate_profile_registry(profiles)


def _reference(
        artifact_id, artifact_schema, raw, media_type="application/json"):
    return CONTRACT.artifact_reference(
        artifact_id, artifact_schema, raw, media_type)


def _put(artifacts, reference, raw):
    prior = artifacts.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        _reject("selected-scope artifact identity collided")
    artifacts[reference["artifact_id"]] = (reference, raw)


def _read_construction():
    try:
        raw = _CONSTRUCTION_PATH.read_bytes()
    except OSError as exc:
        raise Rank8PointedSelectedScopeRejected(
            "pointed construction is unavailable") from exc
    return _construction_loader(raw), raw


def _open_c7(primary_directory, primary_manifest_id,
             c6_directory, c6_manifest_id,
             identity_directory, identity_manifest_id,
             c7_directory, c7_manifest_id):
    summary = C7_ASSURANCE.reopen(
        primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id,
        c7_directory, c7_manifest_id)
    archive = ARCHIVE.open_archive_session(C7_ASSURANCE._profile_registry())
    try:
        resolved = archive.load(str(Path(c7_directory).absolute()), c7_manifest_id)
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedSelectedScopeRejected(
            "pointed C7 archive did not physically reopen") from exc
    if len(resolved.root_ids) != 1:
        _reject("pointed C7 archive root count changed")
    raw = resolved.artifact_bytes(resolved.root_ids[0])
    root = C7_ASSURANCE._root_loader(raw)
    if (
            root["assurance_id"] != summary["assurance_id"] or
            summary["manifest_id"] != c7_manifest_id or
            summary["member_count"] != 3 or
            summary["joint_replay_count"] != 3 or
            summary["invariant_candidate_count"] != 360 or
            summary["public_durable_reopen_passed"] is not True):
        _reject("pointed C7 public and physical reopens disagreed")
    return root, raw


def _member_body(construction_row, c7_row):
    ring = construction_row["ring_ordinal"]
    group = _GROUPS.get(ring)
    proof = construction_row["structural_proof"]
    if (
            group is None or
            construction_row["workload_ordinal"] != c7_row["workload_ordinal"] or
            ring != c7_row["ring_ordinal"] or
            proof["element_order_histogram"] != group[
                "element_order_histogram"] or
            proof["group_exponent"] != group["group_exponent"] or
            construction_row["construction"]["profile"] != (
                "strict-skeletal-pointed-abelian-trivial-associator-"
                "and-braiding@v1") or
            construction_row["construction"][
                "every_constructed_coordinate_is_exact_one"] is not True or
            c7_row["fusion_outcome"] != "PROVED" or
            c7_row["braided_outcome"] != "PROVED"):
        _reject("selected pointed member changed its exact classification")
    return {
        "workload_ordinal": construction_row["workload_ordinal"],
        "ring_ordinal": ring,
        "group_isomorphism_type": group["group_isomorphism_type"],
        "element_order_histogram": _copy_exact(
            group["element_order_histogram"]),
        "group_exponent": group["group_exponent"],
        "construction_profile": construction_row["construction"]["profile"],
        "construction_spec_sha256": construction_row[
            "construction"]["spec_sha256"],
        "fusion_category_identity_id": c7_row[
            "fusion_category_identity_id"],
        "braided_category_identity_id": c7_row[
            "braided_category_identity_id"],
        "joint_c7_math": _copy_exact(c7_row["joint_c7_math"]),
        "selected_scope_occurrence_count": 1,
        "selected_scope_class_is_singleton": True,
        "exact_internal_construction_family_member": True,
        "external_database_lookup_performed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _derive(c7_manifest_id, c7_root, c7_raw, construction, construction_raw):
    construction_rows = construction["body"]["rows"]
    c7_rows = c7_root["body"]["rows"]
    if (
            construction["body"]["selection"]["input_count"] != 45 or
            construction["body"]["selection"]["selected_count"] != 3 or
            construction["body"]["selection"][
                "nonpointed_or_nonabelian_count"] != 42 or
            [row["ring_ordinal"] for row in construction_rows] != [7, 71, 89] or
            [row["ring_ordinal"] for row in c7_rows] != [7, 71, 89]):
        _reject("selected pointed denominator changed")

    artifacts = {}
    construction_reference = _reference(
        construction["construction_id"], CONSTRUCTION.SCHEMA,
        construction_raw)
    c7_reference = _reference(
        c7_root["assurance_id"], C7_ASSURANCE.SCHEMA, c7_raw)
    _put(artifacts, construction_reference, construction_raw)
    _put(artifacts, c7_reference, c7_raw)
    for relative in _SOURCE_PATHS:
        raw = (_ROOT / relative).read_bytes()
        schema = (
            "json-schema-source@v1" if relative.endswith(".json") else
            "python-source@v1")
        reference = _reference(
            "selected-scope-source-sha256-" + _sha256(raw), schema, raw,
            "application/json" if schema == "json-schema-source@v1" else
            "text/plain")
        _put(artifacts, reference, raw)

    rows = []
    member_documents = []
    for construction_row, c7_row in zip(construction_rows, c7_rows):
        member = _member_document(_member_body(construction_row, c7_row))
        raw = CI.canonical_bytes(member)
        reference = _reference(member["member_id"], MEMBER_SCHEMA, raw)
        _put(artifacts, reference, raw)
        member_documents.append(member)
        rows.append({
            "workload_ordinal": construction_row["workload_ordinal"],
            "ring_ordinal": construction_row["ring_ordinal"],
            "selected_scope_member": reference,
            "selected_scope_class_id": member["member_id"],
            "group_isomorphism_type": member["body"][
                "group_isomorphism_type"],
            "fusion_category_identity_id": member["body"][
                "fusion_category_identity_id"],
            "braided_category_identity_id": member["body"][
                "braided_category_identity_id"],
        })

    pairs = []
    for left in range(len(member_documents)):
        for right in range(left + 1, len(member_documents)):
            left_body = member_documents[left]["body"]
            right_body = member_documents[right]["body"]
            if (
                    left_body["fusion_category_identity_id"] ==
                        right_body["fusion_category_identity_id"] or
                    left_body["braided_category_identity_id"] ==
                        right_body["braided_category_identity_id"] or
                    left_body["group_isomorphism_type"] ==
                        right_body["group_isomorphism_type"]):
                _reject("selected pointed classes were not exactly separated")
            pairs.append({
                "left_class_id": member_documents[left]["member_id"],
                "right_class_id": member_documents[right]["member_id"],
                "fusion_category_identity_equal": False,
                "braided_category_identity_equal": False,
                "group_isomorphism_type_equal": False,
                "exact_category_separation_established": True,
            })

    body = {
        "implementation": _implementation_reference(),
        "source_construction": construction_reference,
        "source_c7_manifest_id": c7_manifest_id,
        "source_c7_assurance": c7_reference,
        "rows": rows,
        "pairwise_separations": pairs,
        "artifact_index": sorted(
            [reference for reference, _raw in artifacts.values()],
            key=lambda reference: reference["artifact_id"]),
        "input_realization_work_item_count": 45,
        "selected_construction_occurrence_count": 3,
        "selected_scope_class_count": 3,
        "outside_selected_scope_work_item_count": 42,
        "selected_scope_definition": (
            "all_exact_rank8_workload_rows_with_finite_abelian_group_law_"
            "and_trivial_F_R_construction@v1"),
        "selected_scope_denominator_complete": True,
        "selected_scope_partition_established": True,
        "all_selected_occurrences_retained": True,
        "all_selected_classes_singleton": True,
        "all_pairwise_category_separations_established": True,
        "independent_c7_assurance_consumed": True,
        "remaining_general_realization_work_item_count": 42,
        "external_database_lookup_performed": False,
        "empty_external_lookup_interpreted_as_novelty": False,
        **dict(_FALSE_AUTHORITIES),
    }
    return _root_document(body), artifacts


def _deep_validate(resolved,
                   primary_directory, primary_manifest_id,
                   c6_directory, c6_manifest_id,
                   identity_directory, identity_manifest_id,
                   c7_directory, c7_manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("selected-scope reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("selected-scope root count changed")
    root_raw = resolved.artifact_bytes(resolved.root_ids[0])
    root = _root_loader(root_raw)
    if root["scope_id"] != resolved.root_ids[0]:
        _reject("selected-scope root address changed")
    c7_root, c7_raw = _open_c7(
        primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id,
        c7_directory, c7_manifest_id)
    construction, construction_raw = _read_construction()
    expected_root, expected_artifacts = _derive(
        c7_manifest_id, c7_root, c7_raw, construction, construction_raw)
    if root != expected_root:
        _reject("selected-scope root differs from exact inputs")
    expected_ids = set(expected_artifacts)
    physical_ids = set(resolved.artifact_ids) - {
        resolved.root_ids[0],
        resolved.manifest["body"]["profile_registry"]["artifact_id"],
    }
    if physical_ids != expected_ids:
        _reject("selected-scope physical closure changed")
    for artifact_id, (reference, raw) in expected_artifacts.items():
        if (
                resolved.artifact_bytes(artifact_id) != raw or
                reference not in root["body"]["artifact_index"]):
            _reject("selected-scope retained artifact changed")
    return {
        "scope_id": root["scope_id"],
        "manifest_id": resolved.manifest_id,
        "ring_ordinals": [7, 71, 89],
        "group_isomorphism_types": ["C2xC2xC2", "C4xC2", "C8"],
        "selected_scope_class_count": 3,
        "remaining_general_realization_work_item_count": 42,
        "selected_scope_partition_established": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(primary_directory, primary_manifest_id,
             c6_directory, c6_manifest_id,
             identity_directory, identity_manifest_id,
             c7_directory, c7_manifest_id, output_directory):
    output = Path(output_directory).absolute()
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("selected-scope output must be one fresh directory")
    _emit_progress("SOURCE_C7_REOPEN", "STARTED")
    c7_root, c7_raw = _open_c7(
        primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id,
        c7_directory, c7_manifest_id)
    _emit_progress("SOURCE_C7_REOPEN", "RETURNED")
    construction, construction_raw = _read_construction()
    root, artifacts = _derive(
        c7_manifest_id, c7_root, c7_raw, construction, construction_raw)
    root_raw = CI.canonical_bytes(root)
    root_reference = _reference(root["scope_id"], ROOT_SCHEMA, root_raw)
    assignments = list(artifacts.values()) + [(root_reference, root_raw)]
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        [root_reference], assignments, _profile_registry())
    archive = ARCHIVE.open_archive_session(_profile_registry())
    _emit_progress("DURABLE_ARCHIVE", "STARTED")
    result = archive.archive(resolved, str(output))
    reopened = archive.load(str(output), result["manifest_id"])
    _emit_progress("DURABLE_ARCHIVE", "RETURNED")
    _emit_progress("DURABLE_REOPEN", "STARTED")
    summary = _deep_validate(
        reopened, primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id,
        c7_directory, c7_manifest_id)
    _emit_progress("DURABLE_REOPEN", "RETURNED")
    return summary


def reopen(primary_directory, primary_manifest_id,
           c6_directory, c6_manifest_id,
           identity_directory, identity_manifest_id,
           c7_directory, c7_manifest_id,
           scope_directory, scope_manifest_id):
    _emit_progress("DURABLE_REOPEN", "STARTED")
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(
            str(Path(scope_directory).absolute()), scope_manifest_id)
    except (ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedSelectedScopeRejected(
            "selected-scope archive did not reopen") from exc
    summary = _deep_validate(
        resolved, primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id,
        identity_directory, identity_manifest_id,
        c7_directory, c7_manifest_id)
    _emit_progress("DURABLE_REOPEN", "RETURNED")
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--primary-archive")
    parser.add_argument("--primary-manifest")
    parser.add_argument("--c6-archive")
    parser.add_argument("--c6-manifest")
    parser.add_argument("--identity-archive")
    parser.add_argument("--identity-manifest")
    parser.add_argument("--c7-archive")
    parser.add_argument("--c7-manifest")
    parser.add_argument("--output-dir")
    args = parser.parse_args(argv)
    if not args.run_real:
        print(
            "rank8 pointed selected scope: UNRUN "
            "(explicit --run-real required)")
        return 0
    values = (
        args.primary_archive, args.primary_manifest,
        args.c6_archive, args.c6_manifest,
        args.identity_archive, args.identity_manifest,
        args.c7_archive, args.c7_manifest, args.output_dir)
    if not all(values):
        parser.error("--run-real requires every input and --output-dir")
    print(CI.canonical_json(run_real(*values)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
