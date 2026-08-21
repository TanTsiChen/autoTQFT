#!/usr/bin/env python3
"""Freeze and replay the complete released-L0 categorical-rank-four input.

This A0 module derives all ten records, in canonical source order, from the
released multiplicity-free L0 rank-four document.  No prior product, external
database, historical result, literature, or model output participates in the
selection.  It runs no proposer, verifier, identity, reference, or writer.

The manifest therefore fixes only the input denominator and the obligations
of a future bounded rank-four execution.  It grants no execution or
downstream scientific authority.
"""

from __future__ import annotations

from functools import lru_cache
import hashlib
from pathlib import Path
from typing import Any

import jsonschema

import canonical_identity as CI
import category_l0_canon as L0_CANON


MANIFEST_SCHEMA = "causal-discovery-bounded-rank4-manifest@v1-candidate"
MANIFEST_VERSION = "autotqft-causal-discovery-bounded-rank4@candidate-1"
MANIFEST_PREFIX = "causal-discovery-bounded-rank4-manifest-sha256:"
# Filled only by the committed canonical manifest below; validation also
# derives and compares the complete document against the live released canon.
FROZEN_MANIFEST_ID = (
    MANIFEST_PREFIX +
    "7b8b685e402f64052d47c025fe2b6a222e84681cf8df124b0824ee1b57d3d2b2")

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
MANIFEST_PATH = _HERE.joinpath(
    "campaigns", "causal_discovery_bounded_rank4_manifest_v1.json")
SCHEMA_PATH = _HERE.joinpath(
    "schemas",
    "causal_discovery_bounded_rank4_manifest_v1_candidate.schema.json")

RANK = 4
RANK_FILE = L0_CANON.RANK_FILE_TEMPLATE % RANK
COHORT_IDS = tuple("R4_%03d" % ordinal for ordinal in range(1, 11))
RECORD_COUNT = 10
NONZERO_N_ROW_COUNT = 214
MAXIMUM_FUSION_MULTIPLICITY = 1

AUTHORITY = (
    "frozen_complete_released_l0_rank4_source_blind_input_cohort_only_no_"
    "search_execution_local_validity_identity_or_downstream_authority")

_FALSE_AUTHORITY_FIELDS = (
    "search_execution_authority",
    "local_validity_authority",
    "category_identity_authority",
    "candidate_search_completeness_authority",
    "solution_family_exhaustion_authority",
    "global_equivalence_quotient_authority",
    "own_canon_reference_authority",
    "three_database_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "scientific_census_authority",
    "genesis_authority",
)


class BoundedRank4ManifestRejected(ValueError):
    """The frozen input denominator or its released source binding changed."""


def _reject(message: str) -> None:
    raise BoundedRank4ManifestRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedRank4ManifestRejected(
            "bounded rank-4 manifest value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def manifest_identity(body: dict[str, Any]) -> str:
    return MANIFEST_PREFIX + _sha256(CI.canonical_bytes(body))


def _load_exact_json(path: Path, label: str) -> Any:
    try:
        return CI.loads_exact_json(path.read_bytes().decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise BoundedRank4ManifestRejected(
            label + " is unavailable or is not strict exact JSON") from exc


@lru_cache(maxsize=1)
def _schema_validator() -> jsonschema.Draft202012Validator:
    schema = _load_exact_json(SCHEMA_PATH, "bounded rank-4 manifest schema")
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
    except jsonschema.SchemaError as exc:
        raise BoundedRank4ManifestRejected(
            "bounded rank-4 manifest schema is malformed") from exc
    return jsonschema.Draft202012Validator(schema)


def _repo_file(repo: Path, relative: str) -> Path:
    root = repo.resolve()
    path = root.joinpath(*relative.split("/")).resolve()
    try:
        inside = path.is_relative_to(root)
    except AttributeError:  # pragma: no cover - pinned Python supports it
        inside = root in path.parents
    if not inside:
        _reject("bounded rank-4 source path escapes the repository")
    if not path.is_file():
        _reject("bounded rank-4 source file is unavailable: " + relative)
    return path


def _source_file_binding(repo: Path, relative: str, schema: str) -> dict[str, Any]:
    path = _repo_file(repo, relative)
    try:
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise BoundedRank4ManifestRejected(
            "bounded rank-4 source file is not exact JSON: " + relative) \
            from exc
    if CI.canonical_bytes(document) != raw or document.get("schema") != schema:
        _reject("bounded rank-4 source file bytes or schema changed: " + relative)
    return {
        "file": relative,
        "schema": schema,
        "sha256": _sha256(raw),
        "byte_count": len(raw),
    }


def _record_row(record: dict[str, Any], position: int) -> dict[str, Any]:
    if (
            not isinstance(record, dict) or
            record.get("schema") != "l0-accepted-ring@v1" or
            record.get("rank") != RANK or
            not isinstance(record.get("N"), list) or
            not record["N"]):
        _reject("released rank-4 source record has the wrong exact shape")
    multiplicities = []
    for row in record["N"]:
        if (
                not isinstance(row, list) or len(row) != 4 or
                type(row[3]) is not int or row[3] < 1):
            _reject("released rank-4 source record has an invalid nonzero N row")
        multiplicities.append(row[3])
    return {
        "cohort_ordinal": position,
        "ring_id": "R4_%03d" % position,
        "categorical_rank": RANK,
        "canon_position": position,
        "source_record_schema": "l0-accepted-ring@v1",
        "source_record_sha256": _sha256(CI.canonical_bytes(record)),
        "nonzero_n_row_count": len(record["N"]),
        "n_multiplicity_sum": sum(multiplicities),
        "maximum_fusion_multiplicity": max(multiplicities),
    }


def _derive(repo: str | Path) -> tuple[dict[str, Any], tuple[dict[str, Any], ...]]:
    root = Path(repo).resolve()
    try:
        canon_manifest, documents = L0_CANON.load_canon(str(root))
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise BoundedRank4ManifestRejected(
            "released category L0 canon failed exact replay") from exc
    rank_rows = [
        row for row in canon_manifest["rank_files"]
        if row["categorical_rank"] == RANK
    ]
    rank_document = documents.get(RANK)
    if len(rank_rows) != 1 or not isinstance(rank_document, dict):
        _reject("released category L0 canon lacks one rank-4 document")
    rank_row = rank_rows[0]
    records = rank_document.get("replay", {}).get("rings")
    if (
            rank_row.get("file") != RANK_FILE or
            rank_document.get("schema") != L0_CANON.RANK_SCHEMA or
            rank_document.get("rank") != RANK or
            rank_document.get("count") != RECORD_COUNT or
            rank_document.get("fusion_multiplicity_window_max") !=
                MAXIMUM_FUSION_MULTIPLICITY or
            not isinstance(records, list) or len(records) != RECORD_COUNT):
        _reject("released rank-4 source denominator changed")

    record_rows = tuple(
        _record_row(record, position)
        for position, record in enumerate(records, 1))
    if (
            tuple(row["ring_id"] for row in record_rows) != COHORT_IDS or
            sum(row["nonzero_n_row_count"] for row in record_rows) !=
                NONZERO_N_ROW_COUNT or
            sum(row["n_multiplicity_sum"] for row in record_rows) !=
                NONZERO_N_ROW_COUNT or
            max(row["maximum_fusion_multiplicity"] for row in record_rows) !=
                MAXIMUM_FUSION_MULTIPLICITY):
        _reject("released rank-4 record order or 10/214 denominator changed")

    release_binding = rank_document.get("release_binding", {})
    body = {
        "authority": AUTHORITY,
        "source_binding": {
            "coordinate_system": "category_coordinates",
            "released_window": _source_file_binding(
                root, L0_CANON.RELEASE_RELATIVE,
                "category-coordinate-window-release@v1"),
            "canon_manifest": _source_file_binding(
                root, L0_CANON.MANIFEST_RELATIVE, L0_CANON.CANON_SCHEMA),
            "rank_file": _source_file_binding(
                root, RANK_FILE, L0_CANON.RANK_SCHEMA),
            "categorical_rank": RANK,
            "fusion_multiplicity_window_max":
                MAXIMUM_FUSION_MULTIPLICITY,
            "release_claim_grade": release_binding.get("claim_grade"),
            "release_plan_id": release_binding.get("plan_id"),
            "release_plan_sha256": release_binding.get("plan_sha256"),
            "accepted_ring_list_sha256":
                release_binding.get("accepted_ring_list_sha256"),
            "based_ring_identity_list_sha256":
                release_binding.get("based_ring_identity_list_sha256"),
        },
        "selection_contract": {
            "selection_rule":
                "all_released_l0_canonical_records_at_categorical_rank_4",
            "selection_derivation":
                "rings_rank4_replay_rings_in_committed_canonical_position_order",
            "released_rank4_denominator_replayed": True,
            "record_order_source_derived": True,
            "historical_ring_list_used_for_selection": False,
            "prior_product_catalogue_used_for_selection": False,
            "external_database_used_for_selection": False,
            "historical_solver_result_used_for_selection": False,
            "proposal_or_verifier_outcome_used_for_selection": False,
            "literature_or_model_output_used_for_selection": False,
        },
        "cohort": {
            "cohort_id":
                "complete-released-l0-canonical-categorical-rank4@v1",
            "records": [_copy_exact(row) for row in record_rows],
            "totals": {
                "record_count": RECORD_COUNT,
                "nonzero_n_row_count": NONZERO_N_ROW_COUNT,
                "n_multiplicity_sum": NONZERO_N_ROW_COUNT,
                "maximum_fusion_multiplicity":
                    MAXIMUM_FUSION_MULTIPLICITY,
            },
        },
        "future_execution_contract": {
            "full_frozen_cohort_required_for_cohort_completion": True,
            "arbitrary_subset_may_claim_cohort_completion": False,
            "first_ordinal_profile_may_claim_cohort_completion": False,
            "one_persistent_untrusted_proposer_for_complete_cohort_required":
                True,
            "one_persistent_exact_verifier_for_complete_cohort_required":
                True,
            "global_request_ordinals_required": True,
            "every_normal_f_return_must_be_preserved": True,
            "every_normal_f_return_must_be_verified": True,
            "every_proved_f_parent_must_open_dependent_r": True,
            "every_normal_r_return_must_be_preserved": True,
            "every_normal_r_return_must_be_verified": True,
            "every_proved_r_occurrence_must_be_retained": True,
            "validity_freeze_and_reopen_before_identity_required": True,
            "one_atomic_exact_sp2_batch_for_all_retained_occurrences_required":
                True,
            "one_exact_sp2_result_per_retained_occurrence_required": True,
            "empty_survivor_set_must_launch_zero_sp2_processes": True,
            "own_canon_result_status_required": "PENDING_NOT_EVALUATED",
            "three_database_result_status_required": "NOT_EVALUATED",
            "external_or_prior_product_data_may_seed_proposals": False,
            "timeout_ram_candidate_count_or_rank_scientific_cap_applied":
                False,
        },
        "authority_boundaries": {
            field: False for field in _FALSE_AUTHORITY_FIELDS
        },
    }
    document = {
        "schema": MANIFEST_SCHEMA,
        "manifest_version": MANIFEST_VERSION,
        "manifest_id": manifest_identity(body),
        "body": body,
    }
    return document, tuple(_copy_exact(record) for record in records)


def expected_document(repo: str | Path = REPO) -> dict[str, Any]:
    """Derive the immutable document from released L0 sources only."""
    document, _records = _derive(repo)
    return _copy_exact(document)


def _validate_document(
        document: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank4ManifestRejected(
            "bounded rank-4 manifest violates its strict schema: " +
            exc.message) from exc
    if document["manifest_id"] != manifest_identity(document["body"]):
        _reject("bounded rank-4 manifest ID does not bind its body")
    if document["manifest_id"] != FROZEN_MANIFEST_ID:
        _reject("bounded rank-4 manifest is not the frozen v1 selection")
    if document != expected:
        _reject("bounded rank-4 manifest differs from live released L0 sources")
    records = document["body"]["cohort"]["records"]
    totals = document["body"]["cohort"]["totals"]
    ordinals = list(range(1, RECORD_COUNT + 1))
    if (
            [row["cohort_ordinal"] for row in records] != ordinals or
            [row["canon_position"] for row in records] != ordinals or
            tuple(row["ring_id"] for row in records) != COHORT_IDS or
            len({row["source_record_sha256"] for row in records}) !=
                RECORD_COUNT or
            totals["record_count"] != len(records) or
            totals["nonzero_n_row_count"] != sum(
                row["nonzero_n_row_count"] for row in records) or
            totals["n_multiplicity_sum"] != sum(
                row["n_multiplicity_sum"] for row in records) or
            totals["maximum_fusion_multiplicity"] != max(
                row["maximum_fusion_multiplicity"] for row in records)):
        _reject("bounded rank-4 manifest denominator accounting changed")
    if any(document["body"]["authority_boundaries"].values()):
        _reject("bounded rank-4 manifest crossed an authority boundary")
    return _copy_exact(document)


def validate_manifest(
        document: dict[str, Any], *, repo: str | Path = REPO) -> dict[str, Any]:
    """Validate one document against the exact live released-L0 sources."""
    expected, _records = _derive(repo)
    return _validate_document(_copy_exact(document), expected)


def load_manifest(
        path: str | Path = MANIFEST_PATH, *,
        repo: str | Path = REPO) -> dict[str, Any]:
    """Load the only frozen full rank-4 input manifest; no subset API exists."""
    document = _load_exact_json(Path(path), "bounded rank-4 manifest")
    return validate_manifest(document, repo=repo)


def load_cohort(
        path: str | Path = MANIFEST_PATH, *,
        repo: str | Path = REPO) -> dict[str, Any]:
    """Return the frozen manifest and all ten exact source records in order."""
    document = _load_exact_json(Path(path), "bounded rank-4 manifest")
    expected, source_records = _derive(repo)
    manifest = _validate_document(_copy_exact(document), expected)
    rows = []
    for manifest_row, source_record in zip(
            manifest["body"]["cohort"]["records"], source_records):
        if manifest_row["source_record_sha256"] != _sha256(
                CI.canonical_bytes(source_record)):
            _reject("bounded rank-4 cohort source record join changed")
        rows.append({
            "cohort_ordinal": manifest_row["cohort_ordinal"],
            "ring_id": manifest_row["ring_id"],
            "source_record": _copy_exact(source_record),
        })
    return {"manifest": manifest, "records": rows}
