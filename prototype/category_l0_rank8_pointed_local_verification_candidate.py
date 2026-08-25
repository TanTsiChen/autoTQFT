#!/usr/bin/env python3
"""Durable local-verification closure for rank-eight pointed candidates.

The construction lane supplies exactly three complete N/F/R presentations.
This adapter runs the existing shared exact verifier once, retains every byte
owned by its three process-local executions, and publishes one root through
the existing closed-artifact archive.  Physical reopen revalidates the exact
construction, verifier implementation/source closure, runtime record, shared
batch, per-item kernels, and positive receipts without rerunning Julia.

This is local validity evidence only.  Independent C6/C7, category identity,
equivalence, external comparison, novelty, admission, release, and product
activation remain separate gates.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
from typing import Any

import jsonschema

import canonical_identity as CI
import category_l0_rank8_pointed_construction_candidate as CONSTRUCTION
import closed_artifact_archive as ARCHIVE
import closed_artifact_closure as CLOSURE
import db_schema as DBS
import exact_runtime_attestation as RUNTIME
import solver_verifier_contract as CONTRACT
import solver_verifier_local_verification_batch as BATCH
import solver_verifier_object_executor as OBJECT


SCHEMA = "category-l0-rank8-pointed-local-verification@v1-candidate"
ID_PREFIX = "category-l0-rank8-pointed-local-verification-sha256-"
IMPLEMENTATION_PREFIX = (
    "category-l0-rank8-pointed-local-verification-implementation-sha256-")
PROFILE = "braided_fusion_category"
SUBJECT_SCHEMA = "complete-exact-nfr-presentation@v1"

_HERE = Path(__file__).resolve().parent
_ROOT = _HERE.parent
_SCHEMA_PATH = (
    _HERE / "schemas" /
    "category_l0_rank8_pointed_local_verification_v1_candidate.schema.json")
_SOURCE_PATHS = (
    "prototype/category_l0_rank8_pointed_local_verification_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_local_verification_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_construction_candidate.py",
    "prototype/schemas/category_l0_rank8_pointed_construction_v1_candidate.schema.json",
    "prototype/category_l0_rank8_pointed_construction_v1_candidate.json",
    "prototype/closed_artifact_archive.py",
    "prototype/closed_artifact_closure.py",
    "prototype/solver_verifier_local_verification_batch.py",
    "prototype/solver_verifier_object_executor.py",
    "prototype/solver_verifier_contract.py",
    "prototype/exact_runtime_attestation.py",
    "prototype/canonical_identity.py",
    "prototype/db_schema.py",
    "requirements.txt",
)
_CHILD_PROFILES = {
    CONSTRUCTION.SCHEMA: "application/json",
    SUBJECT_SCHEMA: "application/json",
    RUNTIME.SCHEMA: "application/json",
    "implementation-source@v1": "text/plain",
    "json-document-source@v1": "application/json",
    "json-schema-source@v1": "application/json",
    "julia-source@v1": "text/plain",
    "python-source@v1": "text/plain",
    OBJECT.KERNEL_SCHEMA: "application/json",
    BATCH.IMPLEMENTATION_SCHEMA: "application/json",
    BATCH.BATCH_SCHEMA: "application/json",
    CONTRACT.RECEIPT_SCHEMA: "application/json",
}
_OPAQUE_SOURCE_SCHEMAS = {
    "json-document-source@v1",
    "json-schema-source@v1",
}
_FALSE_AUTHORITIES = {
    "scientific_authority": False,
    "construction_authority": False,
    "categorifiability_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "independent_c6_authority": False,
    "independent_c7_authority": False,
    "equivalence_authority": False,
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


class Rank8PointedLocalVerificationRejected(ValueError):
    """The local-verification archive or an exact join failed closed."""


class Rank8PointedLocalVerificationUnavailable(RuntimeError):
    """The exact Julia verifier runtime was unavailable or nonterminal."""


def _reject(message: str) -> None:
    raise Rank8PointedLocalVerificationRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value: object):
    return CI.loads_exact_json(CI.canonical_json(value))


def _binding(relative: str) -> dict[str, Any]:
    raw = (_ROOT / relative).read_bytes()
    return {"path": relative, "byte_count": len(raw), "sha256": _sha256(raw)}


def _implementation_reference() -> dict[str, Any]:
    bindings = [_binding(relative) for relative in _SOURCE_PATHS]
    return {
        "implementation_id": IMPLEMENTATION_PREFIX + _sha256(
            CI.canonical_bytes(bindings)),
        "source_bindings": bindings,
    }


@functools.lru_cache(maxsize=1)
def _schema_validator():
    schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def _parse_json(raw: bytes, label: str):
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (UnicodeDecodeError, TypeError, ValueError) as exc:
        raise Rank8PointedLocalVerificationRejected(
            label + " is not exact JSON") from exc
    if CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _reference(identity: str, schema: str, raw: bytes):
    return CONTRACT.artifact_reference(identity, schema, raw)


def _root_reference(document):
    raw = CI.canonical_bytes(document)
    return _reference(document["verification_id"], SCHEMA, raw)


def _collect_references(value, target: dict[str, dict[str, Any]]) -> None:
    if isinstance(value, dict):
        if value.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
            artifact_id = value["artifact_id"]
            prior = target.get(artifact_id)
            if prior is not None and prior != value:
                _reject("one artifact identity has unequal references")
            target[artifact_id] = _copy_exact(value)
        for item in value.values():
            _collect_references(item, target)
    elif isinstance(value, list):
        for item in value:
            _collect_references(item, target)


def _root_document(body):
    exact = _copy_exact(body)
    document = {
        "schema": SCHEMA,
        "verification_id": ID_PREFIX + _sha256(CI.canonical_bytes(exact)),
        "body": exact,
    }
    return _validate_root(document)


def _validate_root(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise Rank8PointedLocalVerificationRejected(
            "rank-eight pointed verification root fails its strict schema") \
            from exc
    body = document["body"]
    if document["verification_id"] != ID_PREFIX + _sha256(
            CI.canonical_bytes(body)):
        _reject("rank-eight pointed verification identity is stale")
    artifact_ids = [row["artifact_id"] for row in body["artifact_index"]]
    if artifact_ids != sorted(artifact_ids) or len(artifact_ids) != len(
            set(artifact_ids)):
        _reject("rank-eight pointed verification artifact index changed")
    return document


def _root_occurrences(document):
    return tuple(
        CLOSURE.DependencyOccurrence(
            role="verification_artifact",
            occurrence="artifact-%08d" % ordinal,
            reference=reference)
        for ordinal, reference in enumerate(
            document["body"]["artifact_index"], 1))


def _root_loader(raw):
    return _validate_root(_parse_json(raw, "pointed verification root"))


def _construction_loader(raw):
    document = _parse_json(raw, "pointed construction")
    return CONSTRUCTION.validate_construction(document)


def _subject_loader(raw):
    document = _parse_json(raw, "pointed verification subject")
    try:
        DBS.validate_spec_v3(document)
    except (jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise Rank8PointedLocalVerificationRejected(
            "pointed verification subject is not an exact scalar spec") from exc
    return document


def _runtime_loader(raw):
    document = _parse_json(raw, "pointed verification runtime")
    return RUNTIME.validate_recorded(document, repo=str(_ROOT))


def _receipt_loader(raw):
    return CONTRACT.loads_exact_document(raw)


def _canonical_json_loader(raw):
    return _parse_json(raw, "pointed verification evidence")


def _opaque_loader(raw):
    if not isinstance(raw, bytes):
        _reject("pointed verification source is not exact bytes")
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
            "rank8-pointed-local-verification-root-content-address@candidate-v1"),
        dependency_extraction_profile=(
            "complete-rank8-pointed-verification-artifact-index@v1"),
        dependency_rules=(("verification_artifact", targets),),
        validator=_root_loader,
        dependency_extractor=_root_occurrences,
    )]
    for schema, media_type in sorted(_CHILD_PROFILES.items()):
        if schema == CONSTRUCTION.SCHEMA:
            loader = _construction_loader
        elif schema == SUBJECT_SCHEMA:
            loader = _subject_loader
        elif schema == RUNTIME.SCHEMA:
            loader = _runtime_loader
        elif schema == CONTRACT.RECEIPT_SCHEMA:
            loader = _receipt_loader
        elif schema in _OPAQUE_SOURCE_SCHEMAS:
            loader = _opaque_loader
        elif media_type == "application/json":
            loader = _canonical_json_loader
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
                "rank8-pointed-verification-child-content-address@candidate-v1"),
            dependency_extraction_profile="no-dependencies@v1",
            dependency_rules=(),
            validator=loader,
            dependency_extractor=_no_dependencies,
        ))
    return CLOSURE.compile_candidate_profile_registry(tuple(profiles))


def _execution_state(construction, executions):
    rows = construction["body"]["rows"]
    if not isinstance(executions, tuple) or len(executions) != len(rows):
        _reject("pointed verification execution denominator changed")
    references = {}
    resolver = {}
    verification_rows = []
    batch_reference = None
    for construction_row, execution in zip(rows, executions):
        if not isinstance(execution, OBJECT.ClosedObjectExecution):
            _reject("pointed verifier returned an unknown execution type")
        receipt = execution.receipt
        receipt_reference = CONTRACT.document_reference(receipt)
        receipt_raw = CI.canonical_bytes(receipt)
        _collect_references(receipt, references)
        references[receipt_reference["artifact_id"]] = receipt_reference
        for artifact_id in execution.artifact_ids:
            raw = execution.artifact_bytes(artifact_id)
            prior = resolver.get(artifact_id)
            if prior is not None and prior != raw:
                _reject("pointed verifier artifact collision changed bytes")
            resolver[artifact_id] = raw
        spec = construction_row["construction"]["spec"]
        spec_raw = CI.canonical_bytes(spec)
        subject = receipt["body"]["subject"]
        if (
                receipt["body"]["outcome"] != "PROVED" or
                receipt["body"]["verification_scope"] !=
                    "one_closed_presentation" or
                subject["artifact_schema"] != SUBJECT_SCHEMA or
                resolver.get(subject["artifact_id"]) != spec_raw):
            _reject("pointed verifier did not prove its exact constructed subject")
        evidence = {}
        _collect_references(receipt["body"]["execution_trace"], evidence)
        batch_values = [
            value for value in evidence.values()
            if value["artifact_schema"] == BATCH.BATCH_SCHEMA]
        if len(batch_values) != 1:
            _reject("pointed verifier receipt lacks one shared batch")
        if batch_reference is None:
            batch_reference = batch_values[0]
        elif batch_reference != batch_values[0]:
            _reject("pointed verifier receipts name different batches")
        verification_rows.append({
            "workload_ordinal": construction_row["workload_ordinal"],
            "ring_ordinal": construction_row["ring_ordinal"],
            "subject": _copy_exact(subject),
            "receipt": _copy_exact(receipt_reference),
            "outcome": "PROVED",
            "contract_outcome": "PROVED",
            "fusion_outcome": "PROVED",
            "braided_outcome": "PROVED",
        })
    if set(resolver) != set(references):
        _reject("pointed verifier reference and byte closures differ")
    if batch_reference is None:
        _reject("pointed verifier did not retain a shared batch")
    return verification_rows, references, resolver, batch_reference


def _deep_validate(resolved):
    if not isinstance(resolved, CLOSURE.ResolvedArtifactClosure):
        _reject("pointed verification reopen is not a resolved closure")
    if len(resolved.root_ids) != 1:
        _reject("pointed verification closure has the wrong root count")
    root_id = resolved.root_ids[0]
    root = _root_loader(resolved.artifact_bytes(root_id))
    if root["verification_id"] != root_id:
        _reject("pointed verification root identity changed")
    body = root["body"]
    if body["implementation"] != _implementation_reference():
        _reject("pointed verification adapter source closure changed")
    indexed = {row["artifact_id"]: row for row in body["artifact_index"]}
    closure_children = set(resolved.artifact_ids) - {
        root_id, resolved.manifest["body"]["profile_registry"]["artifact_id"]}
    if set(indexed) != closure_children:
        _reject("pointed verification root index differs from physical closure")
    construction_ref = body["construction"]
    construction_raw = resolved.artifact_bytes(construction_ref["artifact_id"])
    construction = _construction_loader(construction_raw)
    if CONTRACT.artifact_reference(
            construction["construction_id"], CONSTRUCTION.SCHEMA,
            construction_raw) != construction_ref:
        _reject("pointed verification construction reference changed")
    construction_rows = construction["body"]["rows"]
    items = []
    receipts = []
    recursively_referenced = {construction_ref["artifact_id"]: construction_ref}
    for expected, row in zip(construction_rows, body["rows"]):
        if (
                row["workload_ordinal"] != expected["workload_ordinal"] or
                row["ring_ordinal"] != expected["ring_ordinal"]):
            _reject("pointed verification row order changed")
        spec_raw = CI.canonical_bytes(expected["construction"]["spec"])
        if resolved.artifact_bytes(row["subject"]["artifact_id"]) != spec_raw:
            _reject("pointed verification subject bytes changed")
        expected_subject = CONTRACT.artifact_reference(
            row["subject"]["artifact_id"], SUBJECT_SCHEMA, spec_raw)
        if row["subject"] != expected_subject:
            _reject("pointed verification subject reference changed")
        receipt_raw = resolved.artifact_bytes(row["receipt"]["artifact_id"])
        receipt = _receipt_loader(receipt_raw)
        if (
                CONTRACT.document_reference(receipt) != row["receipt"] or
                receipt["body"]["subject"] != row["subject"] or
                receipt["body"]["outcome"] != "PROVED" or
                [trace["predicate_id"] for trace in receipt["body"][
                    "execution_trace"]] != [
                        "contract", "fusion_coherence", "braided_coherence"] or
                any(trace["outcome"] != "PROVED" for trace in receipt[
                    "body"]["execution_trace"])):
            _reject("pointed verification receipt changed its positive trace")
        _collect_references(receipt, recursively_referenced)
        recursively_referenced[row["receipt"]["artifact_id"]] = row["receipt"]
        items.append((row["subject"], spec_raw))
        receipts.append(receipt)
    batch_ref = body["shared_batch"]
    batch_raw = resolved.artifact_bytes(batch_ref["artifact_id"])
    batch = _canonical_json_loader(batch_raw)
    normalized_batch = BATCH._validate_batch(
        batch, "primary", tuple(items), PROFILE)
    if CI.canonical_bytes(normalized_batch) != batch_raw:
        _reject("pointed verification shared batch normalization changed")
    implementation, implementation_raw, implementation_ref, closure, sources = (
        BATCH._implementation_snapshot("primary"))
    if any(receipt["body"]["implementation"] != implementation_ref
           for receipt in receipts):
        _reject("pointed verification receipt implementation changed")
    if any(receipt["body"]["component_closure"] != closure
           for receipt in receipts):
        _reject("pointed verification component closure changed")
    if resolved.artifact_bytes(implementation_ref["artifact_id"]) != \
            implementation_raw:
        _reject("pointed verification implementation bytes changed")
    for component in implementation["body"]["components"]:
        reference = component["artifact"]
        if resolved.artifact_bytes(reference["artifact_id"]) != sources[
                component["logical_name"]]:
            _reject("pointed verification component source bytes changed")
    for receipt in receipts:
        evidence = {}
        _collect_references(receipt["body"]["execution_trace"], evidence)
        kernels = [
            reference for reference in evidence.values()
            if reference["artifact_schema"] == OBJECT.KERNEL_SCHEMA]
        batches = [
            reference for reference in evidence.values()
            if reference["artifact_schema"] == BATCH.BATCH_SCHEMA]
        if len(kernels) != 1 or batches != [batch_ref]:
            _reject("pointed verification receipt evidence topology changed")
        kernel = _canonical_json_loader(
            resolved.artifact_bytes(kernels[0]["artifact_id"]))
        OBJECT.validate_closed_object_kernel(kernel, PROFILE)
        if (
                kernel["outcome"] != "PROVED" or
                kernel["fusion"]["outcome"] != "PROVED" or
                kernel["braided"]["outcome"] != "PROVED"):
            _reject("pointed verification kernel is not fully positive")
    if set(recursively_referenced) != set(indexed):
        _reject("pointed verification root retained an extra or missing object")
    for artifact_id, reference in recursively_referenced.items():
        if indexed.get(artifact_id) != reference:
            _reject("pointed verification root reference changed")
    return {
        "verification_id": root["verification_id"],
        "manifest_id": resolved.manifest_id,
        "construction_id": construction["construction_id"],
        "proved_member_count": len(receipts),
        "workload_ordinals": [row["workload_ordinal"] for row in body["rows"]],
        "ring_ordinals": [row["ring_ordinal"] for row in body["rows"]],
        "receipt_ids": [receipt["receipt_id"] for receipt in receipts],
        "all_contract_fusion_braided_outcomes_proved": True,
        "public_durable_reopen_passed": True,
        **dict(_FALSE_AUTHORITIES),
    }


def run_real(output_directory: Path | str, *, environment=None):
    output = Path(output_directory).absolute()
    if output.exists() or output.is_symlink() or not output.parent.is_dir():
        _reject("pointed verification output must be one fresh directory")
    construction = CONSTRUCTION.build_construction()
    construction_raw = CI.canonical_bytes(construction)
    construction_ref = CONTRACT.artifact_reference(
        construction["construction_id"], CONSTRUCTION.SCHEMA,
        construction_raw)
    items = []
    for row in construction["body"]["rows"]:
        raw = CI.canonical_bytes(row["construction"]["spec"])
        identity = "rank8-pointed-workload-%02d-%s" % (
            row["workload_ordinal"], row["construction"]["spec_sha256"])
        items.append((CONTRACT.artifact_reference(
            identity, SUBJECT_SCHEMA, raw), raw))
    try:
        executions = BATCH.execute_primary_batch(
            items, PROFILE, environment=environment)
    except (BATCH.LocalVerificationBatchRejected,
            BATCH.LocalVerificationBatchUnavailable) as exc:
        raise Rank8PointedLocalVerificationUnavailable(
            "rank-eight pointed exact verifier did not close") from exc
    rows, references, resolver, batch_ref = _execution_state(
        construction, executions)
    references[construction_ref["artifact_id"]] = construction_ref
    resolver[construction_ref["artifact_id"]] = construction_raw
    body = {
        "implementation": _implementation_reference(),
        "construction": construction_ref,
        "verification_profile": PROFILE,
        "shared_batch": batch_ref,
        "rows": rows,
        "artifact_index": sorted(
            references.values(), key=lambda row: row["artifact_id"]),
        "input_work_item_count": 45,
        "constructed_member_count": 3,
        "proved_member_count": 3,
        "remaining_general_realization_work_item_count": 42,
        "one_shared_verifier_process": True,
        "every_constructed_member_contract_fusion_braided_proved": True,
        "solver_invoked": False,
        "independent_c6_executed": False,
        "independent_c7_executed": False,
        **dict(_FALSE_AUTHORITIES),
    }
    root = _root_document(body)
    root_raw = CI.canonical_bytes(root)
    root_ref = _root_reference(root)
    assignments = [
        (references[artifact_id], resolver[artifact_id])
        for artifact_id in sorted(references)]
    assignments.append((root_ref, root_raw))
    registry = _profile_registry()
    resolved, _canonical = CLOSURE.build_and_resolve_closure(
        [root_ref], assignments, registry)
    archive = ARCHIVE.open_archive_session(registry)
    result = archive.archive(resolved, str(output))
    reopened = archive.load(str(output), result["manifest_id"])
    return _deep_validate(reopened)


def reopen(output_directory: Path | str, manifest_id: str):
    archive = ARCHIVE.open_archive_session(_profile_registry())
    try:
        resolved = archive.load(str(Path(output_directory).absolute()), manifest_id)
    except (ARCHIVE.DurableArchiveRejected, CLOSURE.ArtifactClosureRejected,
            CLOSURE.ArtifactClosureUnresolved, OSError, ValueError) as exc:
        raise Rank8PointedLocalVerificationRejected(
            "rank-eight pointed verification archive did not reopen") from exc
    return _deep_validate(resolved)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-real", action="store_true")
    parser.add_argument("--output-dir")
    parser.add_argument("--reopen-manifest-id")
    arguments = parser.parse_args(argv)
    if not arguments.run_real:
        print("rank8 pointed local verification: UNRUN (explicit --run-real required)")
        return 0
    if not arguments.output_dir:
        parser.error("--run-real requires --output-dir")
    if arguments.reopen_manifest_id:
        result = reopen(arguments.output_dir, arguments.reopen_manifest_id)
    else:
        result = run_real(arguments.output_dir, environment=os.environ.copy())
    print(CI.canonical_json(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
