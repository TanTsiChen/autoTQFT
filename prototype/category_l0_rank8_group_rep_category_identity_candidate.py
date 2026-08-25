#!/usr/bin/env python3
"""Durable SP2 identity partition for three proved rank-eight group objects.

The claim-specific lane deep-reopens the primary C4/C5 archive and its fresh
independent-C6 assurance, then transports their three exact scalar N/F/R
presentations into one existing SP2 batch process.  The durable result reports
the observed based-ring and braided-category identity partitions; it never
assumes that the three named representation categories are pairwise distinct.

This is exact local identity evidence only.  It is not an external comparison,
novelty claim, exhaustive categorification result, activation, or release.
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
import category_l0_exact_independent_c6_archive_core_candidate as C6_CORE
import category_l0_exact_sp2_identity_archive_core_candidate as CORE
import category_l0_rank8_group_rep_independent_c6_candidate as C6
import category_l0_rank8_group_rep_receipt_campaign_candidate as PRIMARY
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v3 as RUNTIME
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT


SCHEMA = "category-l0-rank8-group-rep-category-identity@v1-candidate"
ID_PREFIX = "category-l0-rank8-group-rep-category-identity-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-group-rep-category-identity-implementation-sha256-")
KERNEL_PREFIX = "category-l0-rank8-group-rep-sp2-kernel-sha256-"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_group_rep_category_identity_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_group_rep_category_identity_candidate.py",
    "prototype/schemas/category_l0_rank8_group_rep_category_identity_v1_candidate.schema.json",
    "prototype/category_l0_exact_sp2_identity_archive_core_candidate.py",
    "prototype/category_l0_rank8_group_rep_receipt_campaign_candidate.py",
    "prototype/category_l0_rank8_group_rep_independent_c6_candidate.py",
    "prototype/category_l0_exact_independent_c6_archive_core_candidate.py",
    "prototype/solver_verifier_causal_survivor_identity.py",
    "prototype/solver_verifier_cr1_successor_adapter.py",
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
    "categorification_exhaustion_authority": False,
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
_PROGRESS_SCHEMA = "scientific-operational-progress-event@v1-candidate"
_PROGRESS_PHASES = ("INPUT_REOPEN", "SP2_BATCH", "PHYSICAL_ARCHIVE")


class Rank8GroupRepCategoryIdentityRejected(ValueError):
    """An input archive, SP2 kernel, or durable partition changed."""


class Rank8GroupRepCategoryIdentityUnavailable(RuntimeError):
    """The exact runtime or one-process SP2 batch was unavailable."""


def _reject(message):
    raise Rank8GroupRepCategoryIdentityRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _parse_json(raw, label):
    try:
        return CORE.parse_json(raw, label)
    except CORE.ExactSP2IdentityArchiveCoreRejected as exc:
        raise Rank8GroupRepCategoryIdentityRejected(str(exc)) from exc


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
        raise Rank8GroupRepCategoryIdentityRejected(
            "rank-eight group identity schema is unavailable") from exc
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8GroupRepCategoryIdentityRejected(
            "rank-eight group identity root fails its strict schema") from exc
    body = document["body"]
    if document["identity_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("rank-eight group identity root address changed")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("rank-eight group identity artifact index changed")
    if any(body[field] is not False for field in _FALSE_AUTHORITIES):
        _reject("rank-eight group identity root acquired authority")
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
    return CONTRACT.artifact_reference(
        document["identity_id"], SCHEMA, raw)


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "rank-eight group identity root"))


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="identity_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _canonical_loader(raw):
    return _parse_json(raw, "rank-eight group identity child")


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    profiles = [CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank8-group-rep-category-identity-root@candidate-v1"),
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
                "rank8-group-rep-category-identity-child-%s@candidate-v1" %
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
        ordinal = _PROGRESS_PHASES.index(phase) + 1
        event = {
            "schema": _PROGRESS_SCHEMA,
            "lane": "category_l0_rank8_group_rep_category_identity",
            "context": "RUN",
            "phase": phase,
            "unit_kind": "campaign_phase",
            "unit_id": phase,
            "unit_ordinal": ordinal,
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
            _reject("rank-eight group C6 input changed between reopens")
        c6_raw = c6_resolved.artifact_bytes(c6_resolved.root_ids[0])
        c6_root = C6._root_loader(c6_raw)
    except (
            PRIMARY.Rank8GroupRepReceiptCampaignRejected,
            C6.Rank8GroupRepIndependentC6Rejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8GroupRepCategoryIdentityRejected(
            "rank-eight group identity inputs did not deeply reopen") from exc
    if (
            primary_summary["proved_member_count"] != 3 or
            c6_summary["member_count"] != 3 or
            c6_root["body"]["source_verification_manifest_id"] !=
                primary_manifest_id):
        _reject("rank-eight group identity input denominator changed")
    _fusion, _braided, source_rows = C6_CORE.source_inventory(
        primary_resolved, primary_root["body"]["rows"])
    c6_rows = c6_root["body"]["rows"]
    if len(source_rows) != 3 or len(c6_rows) != 3:
        _reject("rank-eight group identity row denominator changed")
    rows = []
    for source, independent in zip(source_rows, c6_rows):
        if (
                independent["coordinates"] != source["coordinates"] or
                independent["subject"] != source["subject"] or
                independent["primary_receipt"] !=
                    source["primary_receipt_reference"] or
                independent["outcome"] != "PROVED"):
            _reject("rank-eight group primary/C6 row join changed")
        independent_raw = c6_resolved.artifact_bytes(
            independent["independent_receipt"]["artifact_id"])
        rows.append({
            "coordinates": _copy_exact(source["coordinates"]),
            "occurrence_id": "rank8-group-rep-%06d" % source[
                "coordinates"]["workload_ordinal"],
            "subject": _copy_exact(source["subject"]),
            "subject_raw": source["subject_raw"],
            "primary_receipt": _copy_exact(
                source["primary_receipt_reference"]),
            "primary_receipt_raw": source["primary_receipt_raw"],
            "independent_receipt": _copy_exact(
                independent["independent_receipt"]),
            "independent_receipt_raw": independent_raw,
        })
    return {
        "primary_summary": primary_summary,
        "primary_resolved": primary_resolved,
        "primary_root": primary_root,
        "primary_raw": primary_raw,
        "c6_summary": c6_summary,
        "c6_resolved": c6_resolved,
        "c6_root": c6_root,
        "c6_raw": c6_raw,
        "source_rows": tuple(rows),
    }


def _partition(rows, identity_field):
    grouped = {}
    for row in rows:
        grouped.setdefault(row[identity_field], []).append(
            row["coordinates"]["category_family"])
    return [{
        "identity_id": identity,
        "category_families": grouped[identity],
    } for identity in sorted(grouped)]


def _execute(inputs, environment):
    try:
        execution = CORE.execute(
            inputs["source_rows"], environment, kernel_prefix=KERNEL_PREFIX)
    except CORE.ExactSP2IdentityArchiveCoreUnavailable as exc:
        raise Rank8GroupRepCategoryIdentityUnavailable(str(exc)) from exc
    except CORE.ExactSP2IdentityArchiveCoreRejected as exc:
        raise Rank8GroupRepCategoryIdentityRejected(str(exc)) from exc
    primary_reference = CONTRACT.artifact_reference(
        inputs["primary_root"]["verification_id"], PRIMARY.SCHEMA,
        inputs["primary_raw"])
    c6_reference = CONTRACT.artifact_reference(
        inputs["c6_root"]["assurance_id"], C6.SCHEMA,
        inputs["c6_raw"])
    for reference, raw in (
            (primary_reference, inputs["primary_raw"]),
            (c6_reference, inputs["c6_raw"])):
        CORE.put_artifact(execution["artifacts"], reference, raw)
    execution["primary_reference"] = primary_reference
    execution["c6_reference"] = c6_reference
    return execution


def _body(primary_manifest_id, c6_manifest_id, execution):
    rows = execution["rows"]
    based_partition = _partition(rows, "based_ring_identity_id")
    braided_partition = _partition(rows, "braided_category_identity_id")
    n_domains = execution["diagnostics"]["n_domain_count"]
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
            key=lambda row: row["artifact_id"]),
        "member_count": 3,
        "exact_n_domain_count": n_domains,
        "kernel_process_launch_count": 1,
        "braided_identity_evaluation_count": execution["diagnostics"][
            "braided_identity_evaluation_count"],
        "distinct_based_ring_identity_count": len(based_partition),
        "distinct_braided_category_identity_count": len(braided_partition),
        "based_ring_partition": based_partition,
        "braided_identity_partition": braided_partition,
        "cohort_identity_partition_observed": True,
        "all_input_archives_deep_reopened_before_execution": True,
        "all_primary_and_independent_c6_receipts_proved": True,
        "all_three_sp2_identities_computed": True,
        "one_shared_sp2_batch_process": True,
        "local_category_algebra_recomputed": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, primary_directory, primary_manifest_id,
                   c6_directory, c6_manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("rank-eight group identity reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("rank-eight group identity closure root count changed")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["identity_id"] != root_id:
        _reject("rank-eight group identity root address changed")
    body = root["body"]
    if (
            body["implementation"] != _implementation_reference() or
            body["identity_implementation"] !=
                IDENTITY._implementation_binding()):
        _reject("rank-eight group identity implementation changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != physical:
        _reject("rank-eight group identity physical closure changed")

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
        _reject("rank-eight group identity upstream root join changed")
    referenced = {
        expected_primary["artifact_id"]: expected_primary,
        expected_c6["artifact_id"]: expected_c6,
    }
    for reference, raw in (
            (expected_primary, inputs["primary_raw"]),
            (expected_c6, inputs["c6_raw"])):
        if resolved.artifact_bytes(reference["artifact_id"]) != raw:
            _reject("rank-eight group copied upstream root changed")
    try:
        kernels, children = CORE.validate_reopened(
            resolved, body["rows"], inputs["source_rows"],
            body["runtime_contract"], kernel_prefix=KERNEL_PREFIX)
    except CORE.ExactSP2IdentityArchiveCoreRejected as exc:
        raise Rank8GroupRepCategoryIdentityRejected(str(exc)) from exc
    for identity, reference in children.items():
        prior = referenced.get(identity)
        if prior is not None and prior != reference:
            _reject("rank-eight group recursive identity reference collided")
        referenced[identity] = reference

    based_partition = _partition(body["rows"], "based_ring_identity_id")
    braided_partition = _partition(
        body["rows"], "braided_category_identity_id")
    exact_n_domains = CORE.exact_n_domain_count(inputs["source_rows"])
    if (
            body["member_count"] != 3 or len(kernels) != 3 or
            body["exact_n_domain_count"] != exact_n_domains or
            body["kernel_process_launch_count"] != 1 or
            body["braided_identity_evaluation_count"] != 3 or
            body["distinct_based_ring_identity_count"] !=
                len(based_partition) or
            body["distinct_braided_category_identity_count"] !=
                len(braided_partition) or
            body["based_ring_partition"] != based_partition or
            body["braided_identity_partition"] != braided_partition or
            not body["cohort_identity_partition_observed"] or
            not body["all_input_archives_deep_reopened_before_execution"] or
            not body["all_primary_and_independent_c6_receipts_proved"] or
            not body["all_three_sp2_identities_computed"] or
            not body["one_shared_sp2_batch_process"] or
            body["local_category_algebra_recomputed"] or
            body["independent_c7_executed"]):
        _reject("rank-eight group identity accounting changed")
    if set(referenced) != set(indexed):
        _reject("rank-eight group identity retained an extra or missing artifact")
    if any(indexed[identity] != reference
           for identity, reference in referenced.items()):
        _reject("rank-eight group identity artifact index reference changed")
    return {
        "identity_id": root_id,
        "manifest_id": resolved.manifest_id,
        "source_verification_id": inputs["primary_summary"]["verification_id"],
        "source_independent_c6_id": inputs["c6_summary"]["assurance_id"],
        "member_count": 3,
        "category_families": [
            row["coordinates"]["category_family"] for row in body["rows"]],
        "workload_ordinals": [
            row["coordinates"]["workload_ordinal"] for row in body["rows"]],
        "ring_ordinals": [
            row["coordinates"]["ring_ordinal"] for row in body["rows"]],
        "exact_n_domain_count": body["exact_n_domain_count"],
        "distinct_based_ring_identity_count":
            body["distinct_based_ring_identity_count"],
        "distinct_braided_category_identity_count":
            body["distinct_braided_category_identity_count"],
        "based_ring_partition": _copy_exact(based_partition),
        "braided_identity_partition": _copy_exact(braided_partition),
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def _require_output(output, primary_directory, c6_directory, environment):
    try:
        target = PRIMARY._require_fresh_output(output, environment)
        sources = tuple(Path(os.path.realpath(Path(value).absolute()))
                        for value in (primary_directory, c6_directory))
    except (
            PRIMARY.Rank8GroupRepReceiptCampaignRejected,
            OSError, TypeError, ValueError) as exc:
        raise Rank8GroupRepCategoryIdentityRejected(
            "rank-eight group identity output isolation failed") from exc
    if any(PRIMARY._contains(source, target) or
           PRIMARY._contains(target, source) for source in sources):
        _reject("rank-eight group identity output overlaps an input archive")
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
    registry = _profile_registry()
    try:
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
        raise Rank8GroupRepCategoryIdentityRejected(
            "rank-eight group identity archive did not close") from exc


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
        raise Rank8GroupRepCategoryIdentityRejected(
            "rank-eight group identity archive did not reopen") from exc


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
        print("rank8 group category identity: UNRUN (explicit --run-real required)")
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
