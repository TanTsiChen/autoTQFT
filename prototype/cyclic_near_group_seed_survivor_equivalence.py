#!/usr/bin/env python3
"""Read immutable historical Z5 survivor-pair bundles.

Fresh pairs use the general exact matrix executor and category-v2 handoff,
without producing this legacy envelope. Reopening checks the full recorded
source, parent, family and pair closure; it never reruns algebra or compares
historical source bytes with today's implementation.
"""

from __future__ import annotations

import functools
import hashlib
from pathlib import Path

import jsonschema

from autotqft.evidence import exact_json as CI, files as FILES
import cyclic_near_group_seed_survivor_verification as SURVIVOR
import solver_verifier_contract as CONTRACT
import solver_verifier_equivalence_executor as PAIR
import solver_verifier_frozen_family as FAMILY
import solver_verifier_matrix_equivalence_executor as MATRIX


SCHEMA = "cyclic-near-group-seed-survivor-equivalence@v1-candidate"
ROOT_FILE = "equivalence.json"
ARTIFACT_DIRECTORY = "artifacts"
_AUTHORITY = (
    "two_proved_survivors_one_exact_matrix_pair_receipt_no_quotient_or_"
    "identity_or_release")
_ID_PREFIX = "cyclic-near-group-seed-survivor-equivalence-sha256-"
_ID_TAG = "autotqft-cyclic-near-group-seed-survivor-equivalence@v1"
_HERE = Path(__file__).resolve().parent
_SCHEMA_PATH = _HERE / "schemas" / (
    "cyclic_near_group_seed_survivor_equivalence_v1_candidate.schema.json")
_FALSE_AUTHORITIES = (
    "scientific_authority",
    "execution_authority",
    "resume_authority",
    "standalone_authority",
    "category_validity_authority",
    "category_identity_authority",
    "solution_family_exhaustion_authority",
    "global_quotient_authority",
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


class SurvivorEquivalenceRejected(ValueError):
    """A source, pair execution, or persisted closure changed."""


class SurvivorEquivalenceUnavailable(RuntimeError):
    """The existing exact pair executor could not run."""


def _reject(message: str) -> None:
    raise SurvivorEquivalenceRejected(message)


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


@functools.lru_cache(maxsize=1)
def _schema_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text())
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise SurvivorEquivalenceUnavailable(
            "survivor equivalence schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def _reference_matches(reference, raw, label):
    try:
        CONTRACT._validate_artifact_reference(reference)
        expected = CONTRACT.artifact_reference(
            reference["artifact_id"], reference["artifact_schema"], raw,
            media_type=reference["media_type"])
    except (KeyError, TypeError, ValueError) as exc:
        raise SurvivorEquivalenceRejected(
            label + " has an invalid artifact reference") from exc
    if expected != reference:
        _reject(label + " bytes differ from their artifact reference")


def _equivalence_id(body):
    return _ID_PREFIX + _sha256(CI.canonical_bytes([_ID_TAG, body]))


def _false_authorities():
    return {field: False for field in _FALSE_AUTHORITIES}


def _validate_document(document):
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise SurvivorEquivalenceRejected(
            "survivor equivalence bundle failed its JSON schema") from exc
    body = document["body"]
    if (
            document["equivalence_id"] != _equivalence_id(body) or
            body["authority"] != _AUTHORITY or
            body["authorities"] != _false_authorities()):
        _reject("survivor equivalence envelope changed its scoped authority")
    source_rows = body["source_verifications"]
    if source_rows != sorted(source_rows, key=lambda row: (
            row["subject"]["artifact_id"],
            row["verification"]["artifact_id"])):
        _reject("survivor equivalence sources are not canonical")
    if len({row["subject"]["artifact_id"] for row in source_rows}) != 2:
        _reject("survivor equivalence repeats one subject")
    expected_profiles = {
        "frozen_parent_family": FAMILY.SCHEMA,
        "exact_presentation_pair": PAIR.PAIR_SCHEMA,
        "pair_verification_receipt": CONTRACT.RECEIPT_SCHEMA,
        "matrix_pair_kernel": MATRIX.KERNEL_SCHEMA,
    }
    for field, profile in expected_profiles.items():
        reference = body[field]
        if reference["artifact_schema"] != profile:
            _reject("survivor equivalence changed " + field + " profile")
    for row in source_rows:
        if (
                row["verification"]["artifact_schema"] != SURVIVOR.SCHEMA or
                row["subject"]["artifact_schema"] !=
                    SURVIVOR.SUBJECT_SCHEMA or
                row["parent_receipt"]["artifact_schema"] !=
                    CONTRACT.RECEIPT_SCHEMA):
            _reject("survivor equivalence source profile changed")
    try:
        CONTRACT.validate_verification_receipt(body["receipt"])
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise SurvivorEquivalenceRejected(
            "persisted pair receipt is invalid") from exc
    receipt = body["receipt"]
    if (
            CONTRACT.document_reference(receipt) !=
                body["pair_verification_receipt"] or
            receipt["body"]["outcome"] != body["pair_receipt_outcome"] or
            receipt["body"]["verification_scope"] !=
                "exact_presentation_pair"):
        _reject("survivor equivalence pair receipt join changed")
    expected_terminal = body["matrix_pair_outcome"] in {
        "EQUIVALENT", "DISTINCT"}
    if body["terminal_pair_decision"] is not expected_terminal:
        _reject("survivor equivalence terminal-state flag changed")
    rows = body["artifact_index"]
    ids = [row["reference"]["artifact_id"] for row in rows]
    if (
            ids != sorted(ids) or len(ids) != len(set(ids)) or
            [row["file"] for row in rows] != [
                "%s/artifact-%06d.bin" % (ARTIFACT_DIRECTORY, ordinal)
                for ordinal in range(1, len(rows) + 1)]):
        _reject("survivor equivalence artifact index is not canonical")
    indexed = {row["reference"]["artifact_id"] for row in rows}
    direct = {
        body[field]["artifact_id"] for field in expected_profiles}
    direct.update(
        row["verification"]["artifact_id"] for row in source_rows)
    if not direct.issubset(indexed):
        _reject("survivor equivalence omitted a direct artifact")
    return document


def _reachable_closure(start_references, reference_by_id, raw_by_id):
    pending = list(start_references)
    reached = set()
    while pending:
        reference = pending.pop()
        artifact_id = reference["artifact_id"]
        if artifact_id in reached:
            if reference_by_id[artifact_id] != reference:
                raise CI.IdentityCollisionError(
                    "reachable closure has unequal repeated references")
            continue
        if reference_by_id.get(artifact_id) != reference:
            _reject("reachable artifact reference differs from the index")
        raw = raw_by_id.get(artifact_id)
        if raw is None:
            _reject("reachable artifact bytes are absent")
        _reference_matches(reference, raw, "reachable artifact")
        reached.add(artifact_id)
        try:
            nested = SURVIVOR._artifact_references(
                CI.loads_canonical_document(raw, "reachable artifact"))
        except ValueError:
            continue
        pending.extend(nested.values())
    return reached


def reopen_equivalence(output_root: Path | str):
    requested = Path(output_root).absolute()
    if requested.is_symlink():
        _reject("equivalence root is not a direct directory")
    output = requested.resolve(strict=True)
    if not output.is_dir():
        _reject("equivalence root is not a real directory")
    root_raw = FILES.read_regular(
        output / ROOT_FILE, "equivalence root")
    document = CI.loads_canonical_document(root_raw, "equivalence root")
    _validate_document(document)
    rows = document["body"]["artifact_index"]
    if {path.name for path in output.iterdir()} != {
            ROOT_FILE, ARTIFACT_DIRECTORY}:
        _reject("equivalence root has extra or missing entries")
    artifacts = output / ARTIFACT_DIRECTORY
    if artifacts.is_symlink() or not artifacts.is_dir():
        _reject("equivalence artifact directory is unavailable")
    expected_files = {Path(row["file"]).name for row in rows}
    if {path.name for path in artifacts.iterdir()} != expected_files:
        _reject("equivalence artifact directory has extra or missing files")
    references = {
        row["reference"]["artifact_id"]: row["reference"] for row in rows}
    raws = {}
    for row in rows:
        path = output.joinpath(*row["file"].split("/"))
        raw = FILES.read_regular(path, "equivalence artifact")
        _reference_matches(row["reference"], raw, "equivalence artifact")
        raws[row["reference"]["artifact_id"]] = raw
    body = document["body"]
    starts = [
        row["verification"] for row in body["source_verifications"]]
    starts.append(body["pair_verification_receipt"])
    if _reachable_closure(starts, references, raws) != set(references):
        _reject("equivalence archive is not its exact reachable closure")

    members = []
    for row in body["source_verifications"]:
        verification_raw = raws[row["verification"]["artifact_id"]]
        verification = CI.loads_canonical_document(
            verification_raw, "source verification root")
        SURVIVOR._validate_bundle_document(verification)
        if (
                verification["verification_id"] !=
                    row["verification"]["artifact_id"] or
                verification["body"]["subject"] != row["subject"] or
                verification["body"]["verification_receipt"] !=
                    row["parent_receipt"] or
                verification["body"]["survivor_ordinal"] !=
                    row["survivor_ordinal"] or
                verification["body"]["exact_invariant_coordinate_key"] !=
                    row["exact_invariant_coordinate_key"]):
            _reject("source verification projection changed")
        source_ids = {
            item["reference"]["artifact_id"]
            for item in verification["body"]["artifact_index"]}
        source_raws = {artifact_id: raws[artifact_id]
                       for artifact_id in source_ids}
        for item in verification["body"]["artifact_index"]:
            _reference_matches(
                item["reference"], source_raws[item["reference"]["artifact_id"]],
                "source verification artifact")
        SURVIVOR._validate_persisted_source_bindings(
            verification["body"], source_raws)
        members.append(SURVIVOR._proved_parent_member(
            verification, source_raws))

    family = FAMILY.build_frozen_parent_family(
        "fusion-category-validity@v1", members)
    resolved = FAMILY.resolve_frozen_parent_family(
        family,
        subject_bytes_by_id={
            member["subject_reference"]["artifact_id"]:
                member["subject_bytes"] for member in members},
        receipt_bytes_by_id={
            member["receipt"]["receipt_id"]:
                CI.canonical_bytes(member["receipt"]) for member in members},
    )
    if CI.canonical_bytes(family) != raws[
            body["frozen_parent_family"]["artifact_id"]]:
        _reject("persisted frozen parent family changed")
    pair = PAIR.build_exact_presentation_pair(
        resolved, *resolved.member_ids, "fusion_category")
    if CI.canonical_bytes(pair) != raws[
            body["exact_presentation_pair"]["artifact_id"]]:
        _reject("persisted exact presentation pair changed")
    receipt_raw = raws[body["pair_verification_receipt"]["artifact_id"]]
    if CI.loads_canonical_document(receipt_raw, "persisted pair receipt") != body[
            "receipt"]:
        _reject("persisted pair receipt bytes changed")
    kernel = CI.loads_canonical_document(
        raws[body["matrix_pair_kernel"]["artifact_id"]],
        "persisted matrix pair kernel")
    ordered_ids = [
        row["subject"]["artifact_id"] for row in pair["body"]["members"]]
    MATRIX._validate_kernel(
        kernel, pair,
        resolved.subject_bytes(ordered_ids[0]),
        resolved.subject_bytes(ordered_ids[1]))
    if (
            kernel["outcome"] != body["matrix_pair_outcome"] or
            kernel["proof_kind"] != body["matrix_pair_proof_kind"] or
            MATRIX._receipt_outcome(kernel) != body["pair_receipt_outcome"]):
        _reject("persisted matrix pair outcome changed")
    return document
