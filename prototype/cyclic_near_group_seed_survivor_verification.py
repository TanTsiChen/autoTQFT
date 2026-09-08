#!/usr/bin/env python3
"""Verify one complete Z5 survivor with the existing exact matrix kernel.

The compiler output is an immutable pipeline input, not resume state.  A
fresh current-checker replay first binds it to the complete mechanical
inventory.  The ADR 0039 closed-object executor then owns the only category
validity verdict.  This adapter merely joins and persists those exact bytes:
artifacts are written first and the bundle root is written last.

An interruption leaves an incomplete fresh output root.  A retry uses a new
root and never consumes partial verifier state.  The bundle grants no
identity, equivalence, negative, novelty, admission, release, writer, or
product authority.
"""

from __future__ import annotations

import argparse
import functools
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys
from typing import Any

import jsonschema
from referencing import Registry, Resource

import canonical_identity as CI
import db_schema
import solver_verifier_contract as CONTRACT
from autotqft.verification import closed_object as OBJECT


SCHEMA = (
    "cyclic-near-group-seed-survivor-verification@v1-candidate")
REPLAY_SCHEMA = (
    "cyclic-near-group-seed-survivor-compilation-replay@v1-candidate")
INVENTORY_SCHEMA = (
    "cyclic-near-group-seed-survivor-inventory@v1-candidate")
COMPILATION_SCHEMA = (
    "cyclic-near-group-seed-survivor-compilation@v1-candidate")
SUBJECT_SCHEMA = "complete-exact-nf-presentation@v1"
ROOT_FILE = "verification.json"
ARTIFACT_DIRECTORY = "artifacts"

_AUTHORITY = (
    "resolved_complete_compilation_and_scoped_receipt_no_identity_or_release")
_ID_PREFIX = "cyclic-near-group-seed-survivor-verification-sha256-"
_ID_TAG = "autotqft-cyclic-near-group-seed-survivor-verification@v1"
_REPLAY_ID_PREFIX = (
    "cyclic-near-group-seed-survivor-compilation-replay-sha256-")
_SUBJECT_ID_PREFIX = "cyclic-near-group-complete-nf-sha256-"
_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parent
_SCHEMA_DIRECTORY = _HERE / "schemas"
_SCHEMA_PATH = _SCHEMA_DIRECTORY / (
    "cyclic_near_group_seed_survivor_verification_v1_candidate.schema.json")
_REPLAY_DRIVER = (
    _HERE / "jl" /
    "cyclic_near_group_seed_survivor_compilation_replay.jl")
_SOURCE_SCHEMA_FILES = (
    "cyclic_near_group_seed_evaluation_run_v1_candidate.schema.json",
    "cyclic_near_group_exact_invariants_v1_candidate.schema.json",
    "cyclic_near_group_seed_survivor_inventory_v1_candidate.schema.json",
    "cyclic_near_group_seed_survivor_compilation_v1_candidate.schema.json",
)
_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_existence_authority",
    "category_identity_authority",
    "solution_family_exhaustion_authority",
    "negative_authority",
    "equivalence_authority",
    "external_comparison_authority",
    "novelty_authority",
    "proposal_method_advantage_authority",
    "permanent_proposer_share_authority",
    "admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
)
_REPLAY_FIELDS = {
    "schema", "compilation_id", "inventory_id", "survivor_ordinal",
    "exact_invariant_coordinate_key", "spec_byte_count", "spec_sha256",
    "fusion_nonzero_row_count", "F_coordinate_count", "R_coordinate_count",
    "current_exact_survivor_replay", "complete_fusion_table_replayed",
    "complete_F_coordinate_coverage_replayed",
    "general_matrix_pentagon_verification_executed",
    "category_validity_authority", "category_identity_authority",
    "resume_authority", "scientific_authority",
}


class SurvivorVerificationRejected(ValueError):
    """The source, verifier closure, or persisted join changed."""


class SurvivorVerificationUnavailable(RuntimeError):
    """A required exact process could not produce a terminal result."""


def _reject(message: str) -> None:
    raise SurvivorVerificationRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            "survivor verification value is not exact JSON") from exc


def _parse_canonical(raw: bytes, label: str) -> dict[str, Any]:
    if not isinstance(raw, bytes):
        _reject(label + " is not exact bytes")
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            label + " is not exact JSON") from exc
    if not isinstance(document, dict) or CI.canonical_bytes(document) != raw:
        _reject(label + " is not canonical exact JSON")
    return document


def _parse_schema(raw: bytes, label: str) -> dict[str, Any]:
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            label + " is not an exact JSON schema") from exc
    if not isinstance(document, dict):
        _reject(label + " is not a JSON object")
    return document


def _read_regular(path: Path, label: str) -> bytes:
    try:
        metadata = path.lstat()
    except OSError as exc:
        raise SurvivorVerificationRejected(label + " is unavailable") from exc
    if not stat.S_ISREG(metadata.st_mode):
        _reject(label + " is not a regular file")
    return path.read_bytes()


@functools.lru_cache(maxsize=1)
def _bundle_schema_validator():
    schema = _parse_schema(
        _read_regular(_SCHEMA_PATH, "verification schema"),
        "verification schema")
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


@functools.lru_cache(maxsize=1)
def _source_schema_validators():
    registry = Registry()
    schemas = {}
    for filename in _SOURCE_SCHEMA_FILES:
        path = _SCHEMA_DIRECTORY / filename
        schema = _parse_schema(
            _read_regular(path, "source schema"), "source schema")
        jsonschema.Draft202012Validator.check_schema(schema)
        registry = registry.with_resource(
            schema["$id"], Resource.from_contents(schema))
        schemas[filename] = schema
    return {
        filename: jsonschema.Draft202012Validator(
            schema, registry=registry)
        for filename, schema in schemas.items()
    }


def _validate_schema(document: dict[str, Any], filename: str, label: str):
    try:
        _source_schema_validators()[filename].validate(document)
    except (jsonschema.ValidationError, jsonschema.SchemaError) as exc:
        raise SurvivorVerificationRejected(
            label + " failed its JSON schema") from exc


def _reference_matches(reference: dict[str, Any], raw: bytes, label: str):
    try:
        CONTRACT._validate_artifact_reference(reference)
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            label + " reference is invalid") from exc
    if (reference["byte_count"] != len(raw) or
            reference["sha256"] != _sha256(raw)):
        _reject(label + " bytes differ from their reference")


def _artifact_references(value: Any) -> dict[str, dict[str, Any]]:
    references: dict[str, dict[str, Any]] = {}

    def visit(item: Any) -> None:
        if type(item) is dict:
            if item.get("schema") == CONTRACT.ARTIFACT_REFERENCE_SCHEMA:
                try:
                    CONTRACT._validate_artifact_reference(item)
                except (KeyError, TypeError, ValueError) as exc:
                    raise SurvivorVerificationRejected(
                        "verification closure has an invalid reference") \
                        from exc
                artifact_id = item["artifact_id"]
                prior = references.get(artifact_id)
                if prior is not None and prior != item:
                    _reject(
                        "verification closure has unequal repeated references")
                references[artifact_id] = _copy_exact(item)
                return
            for key in sorted(item):
                visit(item[key])
        elif type(item) is list:
            for child in item:
                visit(child)

    visit(value)
    return references


def _false_authorities() -> dict[str, bool]:
    return {field: False for field in _FALSE_AUTHORITIES}


def _run_replay(
        compilation_root: Path, inventory_path: Path, survivor_ordinal: int,
        environment: dict[str, str]) -> bytes:
    julia = environment.get("JULIA_BIN", "").strip()
    project = environment.get("JULIA_VERIFY_PROJECT", "").strip()
    if not julia or not project:
        raise SurvivorVerificationUnavailable(
            "JULIA_BIN and JULIA_VERIFY_PROJECT are required")
    try:
        completed = subprocess.run(
            [
                julia,
                "--startup-file=no",
                "--history-file=no",
                "--project=" + project,
                str(_REPLAY_DRIVER),
                str(compilation_root),
                str(inventory_path),
                str(survivor_ordinal),
            ],
            cwd=_REPO,
            env=environment,
            check=False,
            stdout=subprocess.PIPE,
            stderr=None,
        )
    except OSError as exc:
        raise SurvivorVerificationUnavailable(
            "the current-checker compilation replay could not start") from exc
    if completed.returncode != 0:
        raise SurvivorVerificationUnavailable(
            "the current-checker compilation replay did not return normally")
    if not completed.stdout.endswith(b"\n") or completed.stdout.count(b"\n") != 1:
        _reject("the compilation replay stdout protocol changed")
    raw = completed.stdout[:-1]
    _parse_canonical(raw, "compilation replay")
    return raw


def _selected_survivor(
        inventory: dict[str, Any], survivor_ordinal: int) -> dict[str, Any]:
    rows = inventory["body"]["survivors"]
    selected = [
        row for row in rows
        if row["survivor_ordinal"] == survivor_ordinal]
    if len(selected) != 1:
        _reject("inventory does not contain exactly one selected survivor")
    return selected[0]


def _validate_replay_bindings(
        replay: dict[str, Any], inventory: dict[str, Any],
        compilation: dict[str, Any], spec_raw: bytes,
        spec: dict[str, Any], survivor_ordinal: int) -> None:
    if set(replay) != _REPLAY_FIELDS or replay["schema"] != REPLAY_SCHEMA:
        _reject("compilation replay shape changed")
    body = compilation["body"]
    selected = _selected_survivor(inventory, survivor_ordinal)
    expected = {
        "compilation_id": compilation["compilation_id"],
        "inventory_id": inventory["inventory_id"],
        "survivor_ordinal": survivor_ordinal,
        "exact_invariant_coordinate_key":
            selected["exact_invariant_coordinate_key"],
        "spec_byte_count": len(spec_raw),
        "spec_sha256": _sha256(spec_raw),
        "fusion_nonzero_row_count": len(spec["N"]),
        "F_coordinate_count": len(spec["F"]),
        "R_coordinate_count": len(spec["R"]),
    }
    for field, value in expected.items():
        if replay[field] != value:
            _reject("compilation replay binding changed at " + field)
    for field, value in expected.items():
        if field == "compilation_id":
            continue
        if body.get(field) != value:
            _reject("compilation receipt binding changed at " + field)
    required_true = (
        "current_exact_survivor_replay",
        "complete_fusion_table_replayed",
        "complete_F_coordinate_coverage_replayed",
    )
    required_false = (
        "general_matrix_pentagon_verification_executed",
        "category_validity_authority", "category_identity_authority",
        "resume_authority", "scientific_authority",
    )
    if (any(replay[field] is not True for field in required_true) or
            any(replay[field] is not False for field in required_false)):
        _reject("compilation replay crossed its authority")


def _load_validated_source(
        compilation_root: Path, inventory_path: Path, survivor_ordinal: int,
        replay_raw: bytes, repository_commit: str) -> dict[str, Any]:
    compilation_root = compilation_root.resolve(strict=True)
    inventory_path = inventory_path.resolve(strict=True)
    if not compilation_root.is_dir() or compilation_root.is_symlink():
        _reject("compilation root is not a real directory")
    if {path.name for path in compilation_root.iterdir()} != {
            "spec.json", "compilation.json"}:
        _reject("compilation root is incomplete or contains extra files")
    inventory_raw = _read_regular(inventory_path, "survivor inventory")
    compilation_raw = _read_regular(
        compilation_root / "compilation.json", "compilation receipt")
    spec_raw = _read_regular(compilation_root / "spec.json", "compiled spec")
    inventory = _parse_canonical(inventory_raw, "survivor inventory")
    compilation = _parse_canonical(compilation_raw, "compilation receipt")
    spec = _parse_canonical(spec_raw, "compiled spec")
    replay = _parse_canonical(replay_raw, "compilation replay")
    _validate_schema(
        inventory,
        "cyclic_near_group_seed_survivor_inventory_v1_candidate.schema.json",
        "survivor inventory")
    _validate_schema(
        compilation,
        "cyclic_near_group_seed_survivor_compilation_v1_candidate.schema.json",
        "compilation receipt")
    try:
        db_schema.validate_spec_v3(spec)
    except (jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            "compiled subject is not valid spec@v3") from exc
    multiplicities = [row[3] for row in spec["N"]]
    if (
            spec["indexing"] != "multiplicity@v2" or
            spec["multiplicity_free"] is not False or
            spec["unrecognised"] != [] or spec["R"] != {} or
            len(spec["labels"]) != 6 or len(spec["N"]) != 41 or
            len(spec["F"]) != 1497 or not multiplicities or
            max(multiplicities) != 5):
        _reject("compiled subject left the complete Z5 fusion-only contract")
    _validate_replay_bindings(
        replay, inventory, compilation, spec_raw, spec, survivor_ordinal)

    inventory_reference = CONTRACT.artifact_reference(
        inventory["inventory_id"], INVENTORY_SCHEMA, inventory_raw)
    compilation_reference = CONTRACT.artifact_reference(
        compilation["compilation_id"], COMPILATION_SCHEMA, compilation_raw)
    replay_reference = CONTRACT.artifact_reference(
        _REPLAY_ID_PREFIX + _sha256(replay_raw), REPLAY_SCHEMA, replay_raw)
    subject_reference = CONTRACT.artifact_reference(
        _SUBJECT_ID_PREFIX + _sha256(spec_raw), SUBJECT_SCHEMA, spec_raw)
    return {
        "repository_commit": repository_commit,
        "survivor_ordinal": survivor_ordinal,
        "exact_invariant_coordinate_key":
            compilation["body"]["exact_invariant_coordinate_key"],
        "inventory": inventory_reference,
        "inventory_raw": inventory_raw,
        "compilation": compilation_reference,
        "compilation_raw": compilation_raw,
        "compilation_replay": replay_reference,
        "compilation_replay_raw": replay_raw,
        "subject": subject_reference,
        "subject_raw": spec_raw,
        "spec_byte_count": len(spec_raw),
        "spec_sha256": _sha256(spec_raw),
        "fusion_nonzero_row_count": len(spec["N"]),
        "F_coordinate_count": len(spec["F"]),
        "R_coordinate_count": len(spec["R"]),
        "maximum_fusion_multiplicity": max(multiplicities),
    }


def _put_artifact(
        references: dict[str, dict[str, Any]], raws: dict[str, bytes],
        reference: dict[str, Any], raw: bytes) -> None:
    _reference_matches(reference, raw, "verification artifact")
    artifact_id = reference["artifact_id"]
    prior_reference = references.get(artifact_id)
    prior_raw = raws.get(artifact_id)
    if prior_reference is not None and (
            prior_reference != reference or prior_raw != raw):
        _reject("equal verification artifact identity has unequal bytes")
    references[artifact_id] = _copy_exact(reference)
    raws[artifact_id] = raw


def _predicate_outcome(receipt: dict[str, Any], predicate_id: str):
    rows = [
        row for row in receipt["body"]["execution_trace"]
        if row["predicate_id"] == predicate_id]
    return rows[0]["outcome"] if len(rows) == 1 else None


def _verification_id(body: dict[str, Any]) -> str:
    return _ID_PREFIX + _sha256(CI.canonical_bytes([_ID_TAG, body]))


def _build_verification_bundle(source, execution):
    if not isinstance(execution, OBJECT.ClosedObjectExecution):
        _reject("closed-object executor returned an unknown capability")
    receipt = execution.receipt
    try:
        CONTRACT.validate_verification_receipt(receipt)
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            "closed-object executor returned an invalid receipt") from exc
    receipt_body = receipt["body"]
    if (
            receipt_body["subject"] != source["subject"] or
            receipt_body["verifier_role"] != "primary_exact" or
            receipt_body["verification_scope"] !=
                "one_closed_presentation" or
            receipt_body["proposition_profile"] !=
                "fusion-category-validity@v1" or
            receipt_body["verification_route_profile"] !=
                "exact-matrix-closed-object@v1" or
            receipt_body["unknown_coordinates_selected"] is not False or
            receipt_body["solver_invoked"] is not False):
        _reject("closed-object receipt left the exact matrix object scope")

    receipt_reference = CONTRACT.document_reference(receipt)
    receipt_references = _artifact_references(receipt)
    receipt_references[receipt_reference["artifact_id"]] = receipt_reference
    if set(receipt_references) != set(execution.artifact_ids):
        _reject("closed-object execution is not its exact receipt closure")

    references: dict[str, dict[str, Any]] = {}
    raws: dict[str, bytes] = {}
    for artifact_id in execution.artifact_ids:
        _put_artifact(
            references, raws, receipt_references[artifact_id],
            execution.artifact_bytes(artifact_id))
    for field in ("inventory", "compilation", "compilation_replay"):
        _put_artifact(
            references, raws, source[field], source[field + "_raw"])

    rows = []
    for ordinal, artifact_id in enumerate(sorted(references), 1):
        rows.append({
            "reference": references[artifact_id],
            "file": "%s/artifact-%06d.bin" % (
                ARTIFACT_DIRECTORY, ordinal),
        })
    fusion_outcome = _predicate_outcome(receipt, "fusion_coherence")
    body = {
        "authority": _AUTHORITY,
        "repository_commit": source["repository_commit"],
        "clean_repository_observed": True,
        "inventory": _copy_exact(source["inventory"]),
        "compilation": _copy_exact(source["compilation"]),
        "compilation_replay": _copy_exact(source["compilation_replay"]),
        "survivor_ordinal": source["survivor_ordinal"],
        "exact_invariant_coordinate_key":
            source["exact_invariant_coordinate_key"],
        "subject": _copy_exact(source["subject"]),
        "spec_byte_count": source["spec_byte_count"],
        "spec_sha256": source["spec_sha256"],
        "fusion_nonzero_row_count": source["fusion_nonzero_row_count"],
        "F_coordinate_count": source["F_coordinate_count"],
        "R_coordinate_count": source["R_coordinate_count"],
        "maximum_fusion_multiplicity":
            source["maximum_fusion_multiplicity"],
        "verification_receipt": receipt_reference,
        "receipt": _copy_exact(receipt),
        "verification_outcome": receipt_body["outcome"],
        "fusion_coherence_outcome": fusion_outcome,
        "general_matrix_verifier_executed": True,
        "general_matrix_pentagon_predicate_executed":
            fusion_outcome is not None,
        "unknown_coordinates_selected": False,
        "general_solver_invoked": False,
        "complete_receipt_artifact_closure_retained": True,
        "artifact_index": rows,
        "interruption_recovery": {
            "scope": "none_fresh_output_root_per_verification",
            "completed_compilation_consumed_as_immutable_pipeline_input": True,
            "partial_verifier_state_persisted": False,
            "partial_verifier_state_used_as_resume_input": False,
            "interrupted_root_action":
                "retain_incomplete_and_rerun_at_fresh_root",
            "verification_root_written_last": True,
        },
        "terminal_result_semantics": (
            "typed_receipt_outcome_only_no_negative_existence_or_search_"
            "completeness_inference"),
        "authorities": _false_authorities(),
    }
    document = {
        "schema": SCHEMA,
        "verification_id": _verification_id(body),
        "body": body,
    }
    _validate_bundle_document(document)
    return document, raws


def _validate_bundle_document(document: dict[str, Any]):
    try:
        _bundle_schema_validator().validate(document)
    except (jsonschema.ValidationError, jsonschema.SchemaError) as exc:
        raise SurvivorVerificationRejected(
            "survivor verification bundle failed its JSON schema") from exc
    body = document["body"]
    if document["verification_id"] != _verification_id(body):
        _reject("survivor verification identity is stale")
    expected_profiles = {
        "inventory": INVENTORY_SCHEMA,
        "compilation": COMPILATION_SCHEMA,
        "compilation_replay": REPLAY_SCHEMA,
        "subject": SUBJECT_SCHEMA,
        "verification_receipt": CONTRACT.RECEIPT_SCHEMA,
    }
    for field, profile in expected_profiles.items():
        reference = body[field]
        if (reference["artifact_schema"] != profile or
                reference["media_type"] != "application/json"):
            _reject("survivor verification changed its " + field + " profile")
    if (
            body["subject"]["artifact_id"] !=
                _SUBJECT_ID_PREFIX + body["spec_sha256"] or
            body["subject"]["sha256"] != body["spec_sha256"] or
            body["subject"]["byte_count"] != body["spec_byte_count"]):
        _reject("survivor verification subject binding changed")
    try:
        CONTRACT.validate_verification_receipt(body["receipt"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            "persisted verification receipt is invalid") from exc
    receipt = body["receipt"]
    if (
            CONTRACT.document_reference(receipt) !=
                body["verification_receipt"] or
            receipt["body"]["subject"] != body["subject"] or
            receipt["body"]["outcome"] != body["verification_outcome"] or
            receipt["body"]["verification_route_profile"] !=
                "exact-matrix-closed-object@v1" or
            _predicate_outcome(receipt, "fusion_coherence") !=
                body["fusion_coherence_outcome"] or
            body["general_matrix_pentagon_predicate_executed"] !=
                (body["fusion_coherence_outcome"] is not None)):
        _reject("survivor verification receipt join changed")
    rows = body["artifact_index"]
    ids = [row["reference"]["artifact_id"] for row in rows]
    if (
            ids != sorted(ids) or len(ids) != len(set(ids)) or
            [row["file"] for row in rows] != [
                "%s/artifact-%06d.bin" % (ARTIFACT_DIRECTORY, ordinal)
                for ordinal in range(1, len(rows) + 1)]):
        _reject("survivor verification artifact index is not canonical")
    indexed = {row["reference"]["artifact_id"]: row["reference"]
               for row in rows}
    direct = {
        body[field]["artifact_id"]
        for field in (
            "inventory", "compilation", "compilation_replay",
            "subject", "verification_receipt")}
    if not direct.issubset(indexed):
        _reject("survivor verification omitted a direct artifact")
    receipt_references = _artifact_references(receipt)
    receipt_references[body["verification_receipt"]["artifact_id"]] = body[
        "verification_receipt"]
    provenance_ids = {
        body[field]["artifact_id"]
        for field in ("inventory", "compilation", "compilation_replay")}
    if set(indexed) != set(receipt_references) | provenance_ids:
        _reject("survivor verification artifact closure changed")
    for artifact_id, reference in receipt_references.items():
        if indexed[artifact_id] != reference:
            _reject("survivor verification receipt reference changed")
    return document


def _sync_directory(path: Path) -> None:
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _write_new(path: Path, raw: bytes) -> None:
    with path.open("xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())


def _paths_overlap(first: Path, second: Path) -> bool:
    first = first.resolve(strict=False)
    second = second.resolve(strict=False)
    return first == second or first in second.parents or second in first.parents


def _fresh_output_root(path: Path) -> Path:
    output = path.absolute()
    if output.exists() or output.is_symlink():
        _reject("verification output root already exists")
    requested_parent = output.parent
    if requested_parent.is_symlink():
        _reject("verification output parent is not a direct directory")
    parent = requested_parent.resolve(strict=True)
    if not parent.is_dir():
        _reject("verification output parent is not a real directory")
    output = parent / output.name
    if _paths_overlap(output, _REPO):
        _reject("verification output overlaps the source repository")
    output.mkdir(mode=0o700)
    _sync_directory(parent)
    return output


def _persist_bundle(
        output_root: Path, document: dict[str, Any],
        raws: dict[str, bytes]):
    if output_root.is_symlink() or not output_root.is_dir():
        _reject("verification output root is not a real directory")
    if any(output_root.iterdir()):
        _reject("verification output root is not fresh and empty")
    artifacts = output_root / ARTIFACT_DIRECTORY
    artifacts.mkdir(mode=0o700)
    _sync_directory(output_root)
    by_id = {
        row["reference"]["artifact_id"]: row
        for row in document["body"]["artifact_index"]}
    if set(by_id) != set(raws):
        _reject("verification artifact bytes differ from the index")
    for artifact_id in sorted(by_id):
        row = by_id[artifact_id]
        raw = raws[artifact_id]
        _reference_matches(row["reference"], raw, "verification artifact")
        path = output_root.joinpath(*row["file"].split("/"))
        _write_new(path, raw)
    _sync_directory(artifacts)
    _write_new(output_root / ROOT_FILE, CI.canonical_bytes(document))
    _sync_directory(output_root)
    reopened = reopen_verification(output_root)
    if reopened != document:
        _reject("verification bundle changed after root publication")
    return reopened


def _validate_persisted_source_bindings(
        body: dict[str, Any], raw_by_id: dict[str, bytes]) -> None:
    inventory = _parse_canonical(
        raw_by_id[body["inventory"]["artifact_id"]],
        "persisted survivor inventory")
    compilation = _parse_canonical(
        raw_by_id[body["compilation"]["artifact_id"]],
        "persisted compilation receipt")
    replay = _parse_canonical(
        raw_by_id[body["compilation_replay"]["artifact_id"]],
        "persisted compilation replay")
    if (
            inventory.get("inventory_id") !=
                body["inventory"]["artifact_id"] or
            compilation.get("compilation_id") !=
                body["compilation"]["artifact_id"] or
            replay.get("schema") != REPLAY_SCHEMA or
            replay.get("compilation_id") !=
                compilation.get("compilation_id") or
            replay.get("inventory_id") != inventory.get("inventory_id") or
            replay.get("survivor_ordinal") != body["survivor_ordinal"] or
            replay.get("exact_invariant_coordinate_key") !=
                body["exact_invariant_coordinate_key"] or
            replay.get("spec_byte_count") != body["spec_byte_count"] or
            replay.get("spec_sha256") != body["spec_sha256"] or
            replay.get("fusion_nonzero_row_count") !=
                body["fusion_nonzero_row_count"] or
            replay.get("F_coordinate_count") != body["F_coordinate_count"] or
            replay.get("R_coordinate_count") != body["R_coordinate_count"]):
        _reject("persisted compilation provenance join changed")


def _reopen_verification_bytes(output_root: Path | str):
    """Reopen one complete bundle and retain its exact artifact bytes."""
    requested = Path(output_root).absolute()
    if requested.is_symlink():
        _reject("verification root is not a direct directory")
    output = requested.resolve(strict=True)
    if not output.is_dir():
        _reject("verification root is not a real directory")
    root_raw = _read_regular(output / ROOT_FILE, "verification root")
    document = _parse_canonical(root_raw, "verification root")
    _validate_bundle_document(document)
    rows = document["body"]["artifact_index"]
    expected_root_entries = {ROOT_FILE, ARTIFACT_DIRECTORY}
    if {path.name for path in output.iterdir()} != expected_root_entries:
        _reject("verification root has extra or missing entries")
    artifacts = output / ARTIFACT_DIRECTORY
    if artifacts.is_symlink() or not artifacts.is_dir():
        _reject("verification artifact directory is unavailable")
    expected_files = {Path(row["file"]).name for row in rows}
    if {path.name for path in artifacts.iterdir()} != expected_files:
        _reject("verification artifact directory has extra or missing files")
    raw_by_id = {}
    for row in rows:
        path = output.joinpath(*row["file"].split("/"))
        raw = _read_regular(path, "verification artifact")
        _reference_matches(row["reference"], raw, "verification artifact")
        raw_by_id[row["reference"]["artifact_id"]] = raw
    receipt = document["body"]["receipt"]
    receipt_raw = raw_by_id[
        document["body"]["verification_receipt"]["artifact_id"]]
    if _parse_canonical(receipt_raw, "persisted verification receipt") != receipt:
        _reject("persisted verification receipt bytes changed")
    subject_raw = raw_by_id[document["body"]["subject"]["artifact_id"]]
    if (
            len(subject_raw) != document["body"]["spec_byte_count"] or
            _sha256(subject_raw) != document["body"]["spec_sha256"]):
        _reject("persisted complete subject bytes changed")
    _validate_persisted_source_bindings(document["body"], raw_by_id)
    return document, raw_by_id


def reopen_verification(output_root: Path | str):
    """Reopen one complete verification bundle without exporting authority."""
    document, _raw_by_id = _reopen_verification_bytes(output_root)
    return document


def _proved_parent_member(document, raw_by_id):
    body = document["body"]
    if (
            body["verification_outcome"] != "PROVED" or
            body["fusion_coherence_outcome"] != "PROVED" or
            body["receipt"]["body"]["outcome"] != "PROVED" or
            body["receipt"]["body"]["proposition_profile"] !=
                "fusion-category-validity@v1"):
        _reject("only a proved fusion survivor can become a C7 parent")
    subject = body["subject"]
    receipt_reference = body["verification_receipt"]
    subject_raw = raw_by_id[subject["artifact_id"]]
    receipt_raw = raw_by_id[receipt_reference["artifact_id"]]
    receipt = _parse_canonical(receipt_raw, "proved parent receipt")
    if receipt != body["receipt"]:
        _reject("proved parent receipt differs from the verified bundle")
    return {
        "subject_reference": _copy_exact(subject),
        "subject_bytes": subject_raw,
        "receipt": receipt,
    }


def reopen_proved_parent_member(output_root: Path | str):
    """Export one exact proved-parent row for the existing C7 family gate.

    The returned row is only an input to ``solver_verifier_frozen_family``;
    that owner freshly validates the subject bytes and positive receipt.  This
    bridge does not assign category identity, equivalence, or set authority.
    """
    document, raw_by_id = _reopen_verification_bytes(output_root)
    return _proved_parent_member(document, raw_by_id)


def _git_observation() -> str:
    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=_REPO, check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE).stdout.decode(
                "ascii").strip()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=_REPO, check=True, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE).stdout
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError) as exc:
        raise SurvivorVerificationUnavailable(
            "the source checkout could not be observed") from exc
    if len(commit) != 40 or any(character not in "0123456789abcdef"
                                for character in commit):
        _reject("repository commit is malformed")
    if dirty:
        _reject("survivor verification requires a clean checkout")
    return commit


def run_verification(
        compilation_root: Path | str, inventory_path: Path | str,
        survivor_ordinal: int, output_root: Path | str,
        *, environment: dict[str, str] | None = None):
    if (isinstance(survivor_ordinal, bool) or
            not isinstance(survivor_ordinal, int) or survivor_ordinal < 1):
        _reject("survivor ordinal must be a positive integer")
    environment = dict(os.environ if environment is None else environment)
    output = _fresh_output_root(Path(output_root))
    commit = _git_observation()
    compilation = Path(compilation_root).resolve(strict=True)
    inventory = Path(inventory_path).resolve(strict=True)
    replay_raw = _run_replay(
        compilation, inventory, survivor_ordinal, environment)
    source = _load_validated_source(
        compilation, inventory, survivor_ordinal, replay_raw, commit)
    execution = OBJECT.execute_closed_presentation(
        source["subject"], source["subject_raw"], "fusion_category",
        environment=environment)
    document, raws = _build_verification_bundle(source, execution)
    return _persist_bundle(output, document, raws)


def _summary(document: dict[str, Any]) -> dict[str, Any]:
    body = document["body"]
    return {
        "schema": (
            "cyclic-near-group-seed-survivor-verification-summary@v1-"
            "candidate"),
        "verification_id": document["verification_id"],
        "inventory_id": body["inventory"]["artifact_id"],
        "compilation_id": body["compilation"]["artifact_id"],
        "survivor_ordinal": body["survivor_ordinal"],
        "exact_invariant_coordinate_key":
            body["exact_invariant_coordinate_key"],
        "spec_byte_count": body["spec_byte_count"],
        "spec_sha256": body["spec_sha256"],
        "F_coordinate_count": body["F_coordinate_count"],
        "verification_receipt_id": body["receipt"]["receipt_id"],
        "verification_outcome": body["verification_outcome"],
        "fusion_coherence_outcome": body["fusion_coherence_outcome"],
        "general_matrix_pentagon_predicate_executed":
            body["general_matrix_pentagon_predicate_executed"],
        "complete_receipt_artifact_closure_retained": True,
        "category_identity_authority": False,
        "equivalence_authority": False,
        "novelty_authority": False,
        "admission_authority": False,
        "release_authority": False,
        "writer_authority": False,
        "product_authority": False,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compilation_root")
    parser.add_argument("inventory")
    parser.add_argument("survivor_ordinal", type=int)
    parser.add_argument("fresh_output_root")
    args = parser.parse_args(argv)
    document = run_verification(
        args.compilation_root, args.inventory, args.survivor_ordinal,
        args.fresh_output_root)
    print(CI.canonical_json(_summary(document)))
    return 0 if document["body"]["verification_outcome"] == "PROVED" else 2


if __name__ == "__main__":
    sys.exit(main())
