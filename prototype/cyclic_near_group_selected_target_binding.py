"""Read-only Python binding for the selected frozen Z14 equation target.

The Julia owner remains responsible for exact source-blind branch derivation.
This module performs only duplicate-free canonical JSON, schema, content-ID,
finite-denominator, source-firewall, and selected-file binding checks.  It
does not launch a backend, reconstruct algebraic numbers, authorize the Z14
opening gate, persist state, or assign a scientific verdict.
"""

from __future__ import annotations

from dataclasses import dataclass
import functools
import hashlib
import math
from pathlib import Path
from typing import Any

import jsonschema

import canonical_identity as CI
import solver_verifier_contract as CONTRACT


class SelectedTargetRejected(ValueError):
    """The target bytes or their declared finite structure changed."""


class SelectedTargetUnavailable(RuntimeError):
    """The selected target or its structural schema could not be read."""


_REPO = Path(__file__).resolve().parents[1]
DEFAULT_TARGET = (
    _REPO / "prototype" / "campaigns" /
    "cyclic_near_group_z14_blind_discovery_target_v1.json")
_SCHEMA_PATH = (
    _REPO / "prototype" / "schemas" /
    "cyclic_near_group_equation_target_v1_candidate.schema.json")

TARGET_SCHEMA = "cyclic-near-group-equation-target@v1-candidate"
TARGET_ID_PREFIX = "cyclic-near-group-equation-target-sha256-"
_TARGET_DOMAIN = b"autoTQFT\0cyclic-near-group-equation-target@v1\0"

SELECTED_ARTIFACT_ID = (
    "cyclic-near-group-equation-target-sha256-"
    "4a53ae33fa979b62cdc425f84df8ca9173c92a63460fabd51a8ce4c13883763e")
SELECTED_FILE_SHA256 = (
    "8ae2dc12c0bd954da897ed0c36be398dc02df24b909002a3f94da90ae69cc074")
SELECTED_FILE_BYTE_COUNT = 125205
SELECTED_TARGET_ROLE = "blind_discovery"
SELECTED_TARGET_KEY = "z14-plus-14-source-blind-discovery-v1"
SELECTED_ORDER = 14
SELECTED_PAIRING_PARAMETERS = (1, 3, 5, 9, 11, 13)
SELECTED_BASE_BRANCH_COUNT = 36
SELECTED_PER_BRANCH_RESIDUAL_COUNT = 239
SELECTED_ALL_BRANCH_RESIDUAL_SLOT_COUNT = 8604


@dataclass(frozen=True)
class SelectedTargetBinding:
    """Path-free exact bytes and structural observations with no authority."""

    document: dict[str, Any]
    raw: bytes
    reference: dict[str, Any]
    validation_profile: str = (
        "python-canonical-schema-content-id-finite-denominator@v1")
    exact_source_blind_rederivation_executed: bool = False
    backend_executed: bool = False
    scientific_authority: bool = False
    execution_authority: bool = False
    resume_authority: bool = False
    standalone_authority: bool = False
    category_validity_authority: bool = False
    category_existence_authority: bool = False
    category_identity_authority: bool = False
    candidate_search_completeness_authority: bool = False
    negative_authority: bool = False
    proposal_method_authority: bool = False
    migration_authority: bool = False
    release_authority: bool = False
    writer_authority: bool = False
    product_authority: bool = False


def _reject(message: str) -> None:
    raise SelectedTargetRejected(message)


def _target_artifact_id(body: dict[str, Any]) -> str:
    return TARGET_ID_PREFIX + hashlib.sha256(
        _TARGET_DOMAIN + CI.canonical_bytes(body)).hexdigest()


@functools.lru_cache(maxsize=1)
def _target_schema() -> dict[str, Any]:
    try:
        raw = _SCHEMA_PATH.read_bytes()
        schema = CI.loads_exact_json(raw.decode("utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, UnicodeDecodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise SelectedTargetUnavailable(
            "the cyclic near-group target schema is unavailable") from exc
    return schema


def _exact_copy(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise SelectedTargetRejected(
            "equation target is not exact JSON") from exc


def validate_equation_target_structure(document: Any) -> dict[str, Any]:
    """Validate the declared finite structure without re-deriving its roots."""

    exact = _exact_copy(document)
    try:
        jsonschema.Draft202012Validator(_target_schema()).validate(exact)
    except jsonschema.ValidationError as exc:
        raise SelectedTargetRejected(
            "equation target schema validation failed") from exc
    body = exact["body"]
    if exact["artifact_id"] != _target_artifact_id(body):
        _reject("equation target artifact ID does not bind its exact body")

    order = body["order"]
    if body["multiplicity"] != order:
        _reject("equation target multiplicity differs from its order")

    pairings = body["pairings"]
    for pairing in pairings:
        matrix = pairing["matrix"]
        if len(matrix) != order or any(len(row) != order for row in matrix):
            _reject("equation target pairing matrix dimensions changed")

    branches = body["branches"]
    if len(branches) != body["base_branch_count"]:
        _reject("equation target base-branch denominator changed")
    branch_keys = [row["branch_key"] for row in branches]
    if len(branch_keys) != len(set(branch_keys)):
        _reject("equation target repeats one base branch key")
    if any(len(row["a"]) != order for row in branches):
        _reject("equation target branch changed its a-coordinate denominator")

    expected_parameters = (
        [0] if order == 1 else
        [value for value in range(1, order) if math.gcd(value, order) == 1])
    if body["pairing_parameters"] != expected_parameters:
        _reject("equation target pairing-parameter denominator changed")
    if [row["pairing_parameter"] for row in pairings] != expected_parameters:
        _reject("equation target pairing matrices changed their denominator")
    if set(row["pairing_parameter"] for row in branches) != set(
            expected_parameters):
        _reject("equation target branches changed pairing coverage")

    denominator = body["equation_denominator"]
    expected_families = [
        {"equation": "B_ZERO", "predicate_count": 1},
        {"equation": "FOURIER", "predicate_count": order},
        {"equation": "CONJUGATION", "predicate_count": order},
        {"equation": "AUTOCORRELATION", "predicate_count": order},
        {"equation": "CUBIC", "predicate_count": order * order},
    ]
    per_branch = 1 + 3 * order + order * order
    if (
            body["b_coordinate_count_per_branch"] != order or
            denominator["families"] != expected_families or
            denominator["per_branch_residual_count"] != per_branch or
            denominator["all_branch_residual_slot_count"] !=
                len(branches) * per_branch):
        _reject("equation target residual denominator changed")
    return exact


def _read_canonical_target(path: Path | str) -> tuple[dict[str, Any], bytes]:
    requested = Path(path).absolute()
    if requested.is_symlink():
        _reject("equation target path is not a direct file")
    try:
        selected = requested.resolve(strict=True)
    except OSError as exc:
        raise SelectedTargetUnavailable(
            "equation target path is unavailable") from exc
    if not selected.is_file():
        raise SelectedTargetUnavailable(
            "equation target path is not a regular file")
    try:
        raw = selected.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except OSError as exc:
        raise SelectedTargetUnavailable(
            "equation target bytes are unavailable") from exc
    except (UnicodeDecodeError, ValueError) as exc:
        raise SelectedTargetRejected(
            "equation target is not duplicate-free exact JSON") from exc
    if not isinstance(document, dict) or CI.canonical_bytes(document) != raw:
        _reject("equation target is not canonical exact JSON")
    return document, raw


def reopen_equation_target_structure(
        path: Path | str) -> tuple[dict[str, Any], bytes]:
    """Read one direct canonical target file and validate structural claims."""

    document, raw = _read_canonical_target(path)
    return validate_equation_target_structure(document), raw


def reopen_selected_z14_target(
        path: Path | str = DEFAULT_TARGET) -> SelectedTargetBinding:
    """Bind the preselected frozen Z14 bytes without authorizing execution."""

    document, raw = _read_canonical_target(path)
    if (
            len(raw) != SELECTED_FILE_BYTE_COUNT or
            hashlib.sha256(raw).hexdigest() != SELECTED_FILE_SHA256):
        _reject("selected frozen Z14 target bytes changed")
    document = validate_equation_target_structure(document)
    body = document["body"]
    if (
            document["schema"] != TARGET_SCHEMA or
            document["artifact_id"] != SELECTED_ARTIFACT_ID or
            body["target_role"] != SELECTED_TARGET_ROLE or
            body["target_key"] != SELECTED_TARGET_KEY or
            body["order"] != SELECTED_ORDER or
            body["multiplicity"] != SELECTED_ORDER or
            tuple(body["pairing_parameters"]) !=
                SELECTED_PAIRING_PARAMETERS or
            body["base_branch_count"] != SELECTED_BASE_BRANCH_COUNT or
            body["b_coordinate_count_per_branch"] != SELECTED_ORDER or
            body["equation_denominator"][
                "per_branch_residual_count"] !=
                SELECTED_PER_BRANCH_RESIDUAL_COUNT or
            body["equation_denominator"][
                "all_branch_residual_slot_count"] !=
                SELECTED_ALL_BRANCH_RESIDUAL_SLOT_COUNT):
        _reject("selected frozen Z14 target structure changed")
    reference = CONTRACT.artifact_reference(
        document["artifact_id"], document["schema"], raw)
    return SelectedTargetBinding(
        document=document, raw=raw, reference=reference)
