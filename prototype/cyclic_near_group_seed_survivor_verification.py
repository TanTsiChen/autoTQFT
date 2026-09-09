#!/usr/bin/env python3
"""Read historical complete Z5 verification bundles and positive C7 parents.

Fresh source-to-N/F verification uses autotqft.evidence.cyclic_near_group.
This reader preserves recorded source/receipt bindings without regenerating
an old bundle, rerunning algebra, or applying current-code resume rules.
"""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI, files as FILES, reference as REFERENCE
import solver_verifier_category_v2_candidate as CATEGORY_V2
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
_SCHEMA_DIRECTORY = _HERE / "schemas"
_SCHEMA_PATH = _SCHEMA_DIRECTORY / (
    "cyclic_near_group_seed_survivor_verification_v1_candidate.schema.json")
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


class SurvivorVerificationRejected(ValueError):
    """The source, verifier closure, or persisted join changed."""


def _reject(message: str) -> None:
    raise SurvivorVerificationRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _parse_schema(raw: bytes, label: str) -> dict[str, Any]:
    try:
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (TypeError, UnicodeDecodeError, ValueError) as exc:
        raise SurvivorVerificationRejected(
            label + " is not an exact JSON schema") from exc
    if not isinstance(document, dict):
        _reject(label + " is not a JSON object")
    return document


@functools.lru_cache(maxsize=1)
def _bundle_schema_validator():
    schema = _parse_schema(
        FILES.read_regular(_SCHEMA_PATH, "verification schema"),
        "verification schema")
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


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
                references[artifact_id] = REFERENCE.copy_exact(item)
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


def _predicate_outcome(receipt: dict[str, Any], predicate_id: str):
    rows = [
        row for row in receipt["body"]["execution_trace"]
        if row["predicate_id"] == predicate_id]
    return rows[0]["outcome"] if len(rows) == 1 else None


def _verification_id(body: dict[str, Any]) -> str:
    return _ID_PREFIX + _sha256(CI.canonical_bytes([_ID_TAG, body]))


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


def _validate_persisted_source_bindings(
        body: dict[str, Any], raw_by_id: dict[str, bytes]) -> None:
    inventory = CI.loads_canonical_document(
        raw_by_id[body["inventory"]["artifact_id"]],
        "persisted survivor inventory")
    compilation = CI.loads_canonical_document(
        raw_by_id[body["compilation"]["artifact_id"]],
        "persisted compilation receipt")
    replay = CI.loads_canonical_document(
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
    root_raw = FILES.read_regular(output / ROOT_FILE, "verification root")
    document = CI.loads_canonical_document(root_raw, "verification root")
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
        raw = FILES.read_regular(path, "verification artifact")
        _reference_matches(row["reference"], raw, "verification artifact")
        raw_by_id[row["reference"]["artifact_id"]] = raw
    receipt = document["body"]["receipt"]
    receipt_raw = raw_by_id[
        document["body"]["verification_receipt"]["artifact_id"]]
    if CI.loads_canonical_document(receipt_raw, "persisted verification receipt") != receipt:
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
    receipt = CI.loads_canonical_document(receipt_raw, "proved parent receipt")
    if receipt != body["receipt"]:
        _reject("proved parent receipt differs from the verified bundle")
    kernels = [row["reference"] for row in body["artifact_index"]
               if row["reference"]["artifact_schema"] == OBJECT.KERNEL_SCHEMA]
    if len(kernels) != 1:
        _reject("proved parent must bind one complete exact kernel result")
    OBJECT.validate_proof(
        receipt_raw, raw_by_id[kernels[0]["artifact_id"]], "fusion_category")
    return {
        "subject_reference": REFERENCE.copy_exact(subject),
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


def reopen_complete_inventory(output_roots):
    """Require one proved complete N/F root per frozen inventory survivor.

    Preserve recorded bytes, exact coordinates and the full denominator before
    passing comparison subjects to the generic category-v2 partition planner.
    This read-only boundary performs no new algebra or category identification.
    """
    roots = tuple(output_roots)
    if not roots:
        _reject("selected inventory has no verification roots")
    common_reference, common_raw, observed = None, None, {}
    for root in roots:
        document, raws = _reopen_verification_bytes(root)
        _proved_parent_member(document, raws)
        body = document["body"]
        reference = body["inventory"]
        raw = raws[reference["artifact_id"]]
        ordinal = body["survivor_ordinal"]
        coordinate = body["exact_invariant_coordinate_key"]
        if type(ordinal) is not int or ordinal <= 0 or ordinal in observed:
            _reject("selected inventory has an invalid or repeated root ordinal")
        if not isinstance(coordinate, str) or not coordinate:
            _reject("selected inventory root has no exact coordinate key")
        if common_reference is None:
            common_reference, common_raw = reference, raw
        elif reference != common_reference or raw != common_raw:
            _reject("selected verification roots bind different inventories")
        observed[ordinal] = {
            "survivor_ordinal": ordinal,
            "exact_invariant_coordinate_key": coordinate,
            "subject": CATEGORY_V2.unclassified_comparison_subject(
                category_level="F", categorical_profile="fusion_category",
                mathematical_ruleset="equivalence@v2",
                presentation=body["subject"],
                local_validity_evidence=body["verification_receipt"]),
            "verification_id": document["verification_id"],
        }
    try:
        inventory = CI.loads_canonical_document(common_raw, "selected survivor inventory")
        rows = inventory["body"]["survivors"]
        count = inventory["body"]["distinct_exact_invariant_coordinate_key_count"]
        if not isinstance(rows, list) or not rows:
            _reject("selected inventory has no survivors")
        if type(count) is not int or count != len(rows):
            _reject("selected inventory survivor denominator changed")
        expected = {}
        for row in rows:
            ordinal = row["survivor_ordinal"]
            coordinate = row["exact_invariant_coordinate_key"]
            if (type(ordinal) is not int or ordinal <= 0 or ordinal in expected
                    or not isinstance(coordinate, str) or not coordinate):
                _reject("selected inventory survivor row is invalid or repeated")
            expected[ordinal] = coordinate
    except (KeyError, TypeError) as exc:
        raise SurvivorVerificationRejected("selected inventory document is invalid") from exc
    if set(expected) != set(range(1, len(expected) + 1)):
        _reject("selected inventory survivor ordinals are not contiguous")
    if len(set(expected.values())) != len(expected):
        _reject("selected inventory repeats one exact coordinate key")
    if set(observed) != set(expected):
        _reject("selected positive roots do not cover the frozen inventory")
    if any(observed[i]["exact_invariant_coordinate_key"] != coordinate
           for i, coordinate in expected.items()):
        _reject("selected positive root changed its inventory coordinate")
    records = tuple(observed[i] for i in sorted(observed))
    subjects = tuple(row["subject"] for row in records)
    if len({subject["subject_key"] for subject in subjects}) != len(subjects):
        _reject("selected inventory roots repeat one comparison subject")
    return {"inventory": dict(common_reference), "records": records, "subjects": subjects}


if __name__ == "__main__":
    raise SystemExit("Historical reader only; fresh complete runs use "
                     "python -m autotqft.evidence.cyclic_near_group run.")
