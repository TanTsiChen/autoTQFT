#!/usr/bin/env python3
"""Durable SP2 identities for the three proved rank-eight pointed objects.

This claim-specific successor consumes two separately durable inputs: the
primary local-verification archive and its independent-C6 assurance archive.
It transports the three exact scalar N/F/R specifications into the existing
survivor SP2 batch kernel, evaluates all three identities in one Julia
process, and archives the exact kernels and joins.  Every durable reopen also
deep-reopens both input archives; copied input bytes never replace them.

The result establishes one exact presentation-orbit identity per row and
pairwise separation of these three rows.  It is not an own-canon catalogue,
an external-database comparison, a novelty verdict, or a release authority.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_independent_c6_candidate as C6
import category_l0_rank8_pointed_local_verification_candidate as PRIMARY
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import exact_runtime_attestation_v3 as RUNTIME
import solver_verifier_causal_survivor_identity as IDENTITY
import solver_verifier_contract as CONTRACT
import solver_verifier_cr1_successor_adapter as COORDINATES


SCHEMA = "category-l0-rank8-pointed-category-identity@v1-candidate"
ID_PREFIX = "category-l0-rank8-pointed-category-identity-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-pointed-category-identity-implementation-sha256-")
KERNEL_PREFIX = "category-l0-rank8-pointed-sp2-kernel-sha256-"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_pointed_category_identity_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_pointed_category_identity_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_category_identity_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_local_verification_candidate.py",
    "prototype/category_l0_rank8_pointed_independent_c6_candidate.py",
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


class Rank8PointedCategoryIdentityRejected(ValueError):
    """An input archive, SP2 kernel, or durable identity join changed."""


class Rank8PointedCategoryIdentityUnavailable(RuntimeError):
    """The exact runtime or SP2 batch did not return normally."""


def _reject(message):
    raise Rank8PointedCategoryIdentityRejected(message)


def _sha256(raw):
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value):
    return CI.loads_exact_json(CI.canonical_json(value))


def _parse_json(raw, label):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise Rank8PointedCategoryIdentityRejected(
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
        raise Rank8PointedCategoryIdentityRejected(
            "pointed identity schema is unavailable") from exc
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedCategoryIdentityRejected(
            "pointed identity root fails its strict schema") from exc
    body = document["body"]
    if document["identity_id"] != ID_PREFIX + _sha256(CI.canonical_bytes(body)):
        _reject("pointed identity root address changed")
    ids = [row["artifact_id"] for row in body["artifact_index"]]
    if ids != sorted(ids) or len(ids) != len(set(ids)):
        _reject("pointed identity artifact index changed")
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


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="identity_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "pointed identity root"))


def _canonical_loader(raw):
    return _parse_json(raw, "pointed identity child")


def _no_dependencies(_value):
    return ()


@functools.lru_cache(maxsize=1)
def _profile_registry():
    profiles = [CLOSURE.ArtifactProfile(
        artifact_schema=SCHEMA,
        media_type="application/json",
        byte_validation_profile="autotqft-exact-json@v1",
        identity_validation_profile=(
            "rank8-pointed-category-identity-root@candidate-v1"),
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
                "rank8-pointed-category-identity-child-%s@candidate-v1" %
                schema),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=_canonical_loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def _put(store, reference, raw):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (
            CONTRACT.ExecutionContractRejected,
            TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise Rank8PointedCategoryIdentityRejected(
            "pointed identity artifact reference is invalid") from exc
    if (
            reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        _reject("pointed identity artifact reference changed bytes")
    prior = store.get(reference["artifact_id"])
    if prior is not None and prior != (reference, raw):
        _reject("pointed identity artifact address collided")
    store[reference["artifact_id"]] = (_copy_exact(reference), raw)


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
            _reject("pointed C6 input changed between reopens")
        c6_raw = c6_resolved.artifact_bytes(c6_resolved.root_ids[0])
        c6_root = C6._root_loader(c6_raw)
    except (
            PRIMARY.Rank8PointedLocalVerificationRejected,
            C6.Rank8PointedIndependentC6Rejected,
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedCategoryIdentityRejected(
            "pointed identity inputs did not deeply reopen") from exc
    if (
            primary_summary["proved_member_count"] != 3 or
            c6_summary["member_count"] != 3 or
            c6_root["body"]["source_verification_manifest_id"] !=
                primary_manifest_id):
        _reject("pointed identity input denominator changed")
    fusion, braided, source_rows = C6._source_inventory(
        primary_resolved, primary_root)
    return {
        "primary_summary": primary_summary,
        "primary_resolved": primary_resolved,
        "primary_root": primary_root,
        "primary_raw": primary_raw,
        "c6_summary": c6_summary,
        "c6_resolved": c6_resolved,
        "c6_root": c6_root,
        "c6_raw": c6_raw,
        "source_rows": source_rows,
        "fusion": fusion,
        "braided": braided,
    }


def _execute(inputs, environment):
    prepared = []
    coordinates = []
    for row in inputs["source_rows"]:
        state = COORDINATES._logical_coordinates(
            C6._subject_loader(row["subject_raw"]), include_r=True)
        occurrence_id = "rank8-pointed-ring-%06d" % row["ring_ordinal"]
        prepared.append({
            "occurrence_id": occurrence_id,
            "braided_raw": row["subject_raw"],
            "coordinates": state,
        })
        coordinates.append(state)
    try:
        runtime = RUNTIME.observe(
            environment, operational_timeout_seconds=None, repo=str(_ROOT))
        kernels, diagnostics = IDENTITY._run_kernel_batch(
            prepared, environment)
    except (
            IDENTITY.CausalSurvivorIdentityRejected,
            IDENTITY.CausalSurvivorIdentityDisagreement,
            IDENTITY.CausalSurvivorIdentityUnavailable,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedCategoryIdentityUnavailable(
            "pointed SP2 batch did not close") from exc
    if len(kernels) != 3:
        _reject("pointed SP2 result denominator changed")

    artifacts = {}
    primary_reference = CONTRACT.artifact_reference(
        inputs["primary_root"]["verification_id"], PRIMARY.SCHEMA,
        inputs["primary_raw"])
    c6_reference = CONTRACT.artifact_reference(
        inputs["c6_root"]["assurance_id"], C6.SCHEMA, inputs["c6_raw"])
    runtime_raw = CI.canonical_bytes(runtime)
    runtime_reference = CONTRACT.artifact_reference(
        runtime["attestation_id"], RUNTIME.SCHEMA, runtime_raw)
    _put(artifacts, primary_reference, inputs["primary_raw"])
    _put(artifacts, c6_reference, inputs["c6_raw"])
    _put(artifacts, runtime_reference, runtime_raw)

    rows = []
    c6_rows = inputs["c6_root"]["body"]["rows"]
    for source_row, c6_row, kernel in zip(
            inputs["source_rows"], c6_rows, kernels):
        kernel_raw = CI.canonical_bytes(kernel)
        kernel_reference = CONTRACT.artifact_reference(
            KERNEL_PREFIX + _sha256(kernel_raw),
            IDENTITY.KERNEL_SCHEMA, kernel_raw)
        independent_raw = inputs["c6_resolved"].artifact_bytes(
            c6_row["independent_receipt"]["artifact_id"])
        for reference, raw in (
                (source_row["subject"], source_row["subject_raw"]),
                (source_row["primary_receipt_reference"],
                 source_row["primary_receipt_raw"]),
                (c6_row["independent_receipt"], independent_raw),
                (kernel_reference, kernel_raw)):
            _put(artifacts, reference, raw)
        rows.append({
            "workload_ordinal": source_row["workload_ordinal"],
            "ring_ordinal": source_row["ring_ordinal"],
            "subject": _copy_exact(source_row["subject"]),
            "primary_receipt": _copy_exact(
                source_row["primary_receipt_reference"]),
            "independent_c6_receipt": _copy_exact(
                c6_row["independent_receipt"]),
            "sp2_kernel": kernel_reference,
            "fusion_category_identity_id": kernel[
                "fusion_semantic_parent"]["id"],
            "braided_category_identity_id": kernel["semantic_subject"]["id"],
            "based_ring_identity_id": kernel["semantic_subject"]["payload"][
                "based_ring_identity"]["id"],
            "based_ring_automorphism_order": kernel[
                "based_ring_automorphism_order"],
            "identity_outcome": "PROVED",
        })
    return {
        "primary_reference": primary_reference,
        "c6_reference": c6_reference,
        "runtime_reference": runtime_reference,
        "diagnostics": diagnostics,
        "rows": rows,
        "artifacts": artifacts,
    }


def _body(primary_manifest_id, c6_manifest_id, execution):
    rows = execution["rows"]
    subject_ids = [row["braided_category_identity_id"] for row in rows]
    based_ring_ids = [row["based_ring_identity_id"] for row in rows]
    pairwise_distinct = (
        len(set(subject_ids)) == len(rows) and
        len(set(based_ring_ids)) == len(rows))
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
        "exact_n_domain_count": execution["diagnostics"]["n_domain_count"],
        "kernel_process_launch_count": 1,
        "braided_identity_evaluation_count": execution["diagnostics"][
            "braided_identity_evaluation_count"],
        "all_input_archives_deep_reopened_before_execution": True,
        "all_primary_and_independent_c6_receipts_proved": True,
        "all_three_sp2_identities_computed": True,
        "pairwise_distinct_based_rings": pairwise_distinct,
        "pairwise_distinct_braided_category_identities": pairwise_distinct,
        "one_shared_sp2_batch_process": True,
        "local_category_algebra_recomputed": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }


def _deep_validate(resolved, primary_directory, primary_manifest_id,
                   c6_directory, c6_manifest_id):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("pointed identity reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("pointed identity closure root count changed")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["identity_id"] != root_id:
        _reject("pointed identity closure root address changed")
    body = root["body"]
    if (
            body["implementation"] != _implementation_reference() or
            body["identity_implementation"] !=
                IDENTITY._implementation_binding()):
        _reject("pointed identity implementation bytes changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    physical = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != physical:
        _reject("pointed identity index differs from physical closure")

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
        _reject("pointed identity upstream root join changed")
    recursively_referenced = {
        expected_primary["artifact_id"]: expected_primary,
        expected_c6["artifact_id"]: expected_c6,
    }
    for reference, raw in (
            (expected_primary, inputs["primary_raw"]),
            (expected_c6, inputs["c6_raw"])):
        if resolved.artifact_bytes(reference["artifact_id"]) != raw:
            _reject("pointed identity copied upstream root changed")

    runtime_raw = resolved.artifact_bytes(body["runtime_contract"]["artifact_id"])
    runtime = RUNTIME.validate_recorded(
        _parse_json(runtime_raw, "pointed identity runtime"), repo=str(_ROOT))
    if CONTRACT.artifact_reference(
            runtime["attestation_id"], RUNTIME.SCHEMA,
            runtime_raw) != body["runtime_contract"]:
        _reject("pointed identity runtime reference changed")
    recursively_referenced[body["runtime_contract"]["artifact_id"]] = body[
        "runtime_contract"]

    c6_rows = inputs["c6_root"]["body"]["rows"]
    subject_ids = []
    based_ring_ids = []
    for source_row, c6_row, row in zip(
            inputs["source_rows"], c6_rows, body["rows"]):
        if (
                row["workload_ordinal"] != source_row["workload_ordinal"] or
                row["ring_ordinal"] != source_row["ring_ordinal"] or
                row["subject"] != source_row["subject"] or
                row["primary_receipt"] !=
                    source_row["primary_receipt_reference"] or
                row["independent_c6_receipt"] !=
                    c6_row["independent_receipt"] or
                row["identity_outcome"] != "PROVED"):
            _reject("pointed identity row changed its input join")
        independent_raw = inputs["c6_resolved"].artifact_bytes(
            c6_row["independent_receipt"]["artifact_id"])
        for reference, raw in (
                (row["subject"], source_row["subject_raw"]),
                (row["primary_receipt"], source_row["primary_receipt_raw"]),
                (row["independent_c6_receipt"], independent_raw)):
            if resolved.artifact_bytes(reference["artifact_id"]) != raw:
                _reject("pointed identity copied input evidence changed")
            recursively_referenced[reference["artifact_id"]] = reference
        state = COORDINATES._logical_coordinates(
            C6._subject_loader(source_row["subject_raw"]), include_r=True)
        kernel_raw = resolved.artifact_bytes(row["sp2_kernel"]["artifact_id"])
        kernel = _parse_json(kernel_raw, "pointed SP2 kernel")
        IDENTITY._validate_kernel(kernel, state["R"])
        expected_kernel = CONTRACT.artifact_reference(
            KERNEL_PREFIX + _sha256(kernel_raw),
            IDENTITY.KERNEL_SCHEMA, kernel_raw)
        if row["sp2_kernel"] != expected_kernel:
            _reject("pointed SP2 kernel reference changed")
        recursively_referenced[expected_kernel["artifact_id"]] = expected_kernel
        subject = kernel["semantic_subject"]
        if (
                row["fusion_category_identity_id"] !=
                    kernel["fusion_semantic_parent"]["id"] or
                row["braided_category_identity_id"] != subject["id"] or
                row["based_ring_identity_id"] !=
                    subject["payload"]["based_ring_identity"]["id"] or
                row["based_ring_automorphism_order"] !=
                    kernel["based_ring_automorphism_order"]):
            _reject("pointed SP2 identity summary changed")
        subject_ids.append(subject["id"])
        based_ring_ids.append(subject["payload"]["based_ring_identity"]["id"])
    if (
            body["member_count"] != 3 or
            body["exact_n_domain_count"] != 3 or
            body["kernel_process_launch_count"] != 1 or
            body["braided_identity_evaluation_count"] != 3 or
            len(set(subject_ids)) != 3 or len(set(based_ring_ids)) != 3 or
            not body["all_input_archives_deep_reopened_before_execution"] or
            not body["all_primary_and_independent_c6_receipts_proved"] or
            not body["all_three_sp2_identities_computed"] or
            not body["pairwise_distinct_based_rings"] or
            not body["pairwise_distinct_braided_category_identities"] or
            not body["one_shared_sp2_batch_process"] or
            body["local_category_algebra_recomputed"] or
            body["independent_c7_executed"] or
            any(body[field] is not False for field in _FALSE_AUTHORITIES)):
        _reject("pointed identity accounting or authority boundary changed")
    if set(recursively_referenced) != set(indexed):
        _reject("pointed identity retained an extra or missing artifact")
    if any(indexed[key] != value
           for key, value in recursively_referenced.items()):
        _reject("pointed identity artifact index reference changed")
    return {
        "identity_id": root["identity_id"],
        "manifest_id": resolved.manifest_id,
        "source_verification_id": inputs["primary_summary"]["verification_id"],
        "source_independent_c6_id": inputs["c6_summary"]["assurance_id"],
        "member_count": 3,
        "workload_ordinals": [row["workload_ordinal"] for row in body["rows"]],
        "ring_ordinals": [row["ring_ordinal"] for row in body["rows"]],
        "braided_category_identity_ids": subject_ids,
        "based_ring_automorphism_orders": [
            row["based_ring_automorphism_order"] for row in body["rows"]],
        "pairwise_distinct_braided_category_identities": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(primary_directory, primary_manifest_id,
             c6_directory, c6_manifest_id, output_directory, *, environment=None):
    output = Path(output_directory).absolute()
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("pointed identity output must be one fresh directory")
    inputs = _open_inputs(
        primary_directory, primary_manifest_id, c6_directory, c6_manifest_id)
    execution = _execute(
        inputs, os.environ.copy() if environment is None else dict(environment))
    body = _body(primary_manifest_id, c6_manifest_id, execution)
    root = _root_document(body)
    root_raw = CI.canonical_bytes(root)
    root_reference = _root_reference(root)
    assignments = list(execution["artifacts"].values())
    assignments.append((root_reference, root_raw))
    registry = _profile_registry()
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        [root_reference], assignments, registry)
    archive = ARCHIVE.open_archive_session(registry)
    result = archive.archive(resolved, str(output))
    reopened = archive.load(str(output), result["manifest_id"])
    return _deep_validate(
        reopened, primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id)


def reopen(primary_directory, primary_manifest_id,
           c6_directory, c6_manifest_id,
           output_directory, manifest_id):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(str(Path(output_directory).absolute()), manifest_id)
    except (
            ARCHIVE.DurableArchiveRejected,
            CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved,
            OSError, TypeError, ValueError) as exc:
        raise Rank8PointedCategoryIdentityRejected(
            "pointed identity archive did not reopen") from exc
    return _deep_validate(
        resolved, primary_directory, primary_manifest_id,
        c6_directory, c6_manifest_id)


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
        print("rank8 pointed category identity: UNRUN (explicit --run-real required)")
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
