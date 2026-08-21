#!/usr/bin/env python3
"""Freeze and replay the complete released-L0 categorical-rank-five input.

This A0 module derives all sixteen records, in canonical source order, from
the released multiplicity-free L0 rank-five document.  No prior product,
external database, historical result, literature, or model output
participates in the selection.  It runs no proposer, verifier, identity,
reference, or writer.

The manifest fixes only the input denominator and obligations of a future
bounded rank-five execution.  It grants no execution or downstream
scientific authority.
"""

from __future__ import annotations

from functools import lru_cache
import hashlib
from pathlib import Path
from typing import Any

import jsonschema

import canonical_identity as CI
import category_l0_canon as L0_CANON


MANIFEST_SCHEMA = "causal-discovery-bounded-rank5-manifest@v1-candidate"
MANIFEST_VERSION = "autotqft-causal-discovery-bounded-rank5@candidate-1"
MANIFEST_PREFIX = "causal-discovery-bounded-rank5-manifest-sha256:"
# Filled after the canonical document below is derived from the exact source
# pins.  Validation also re-derives the complete document from the live canon.
FROZEN_MANIFEST_ID = (
    MANIFEST_PREFIX +
    "88a0b760e74244d626ad20d62ae59cddaad541f46a20f2ed28c1e3382b33f0dd")

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
MANIFEST_PATH = _HERE.joinpath(
    "campaigns", "causal_discovery_bounded_rank5_manifest_v1.json")
SCHEMA_PATH = _HERE.joinpath(
    "schemas",
    "causal_discovery_bounded_rank5_manifest_v1_candidate.schema.json")

RANK = 5
RANK_FILE = L0_CANON.RANK_FILE_TEMPLATE % RANK
COHORT_IDS = tuple("R5_%03d" % ordinal for ordinal in range(1, 17))
RECORD_COUNT = 16
NONZERO_N_ROWS = (28, 29, 35, 39, 45, 43, 48, 37,
                  55, 53, 28, 48, 35, 43, 29, 25)
NONZERO_N_ROW_COUNT = 620
MAXIMUM_FUSION_MULTIPLICITY = 1

RELEASE_WINDOW_SHA256 = (
    "daf01d52c3caf7fc4ec7b044f334760c19ef019570285ea6da5a2acf35affa38")
CANON_MANIFEST_SHA256 = (
    "045e3d1b1721425fabea3dfbd2d5895bd3e394bb85c52f49e6fbfe21580f70b4")
RANK_FILE_SHA256 = (
    "e63e9bc28eac90c58cbfb66b6bc16a97876845d7c38db6c0ad8ccf2b13109af7")
RELEASE_PLAN_ID = (
    "L0P-sha256-f023498a5169a464285d8d0223399fffffadaf9cbba9098e3bdb12fdcbceaaaa")
RELEASE_PLAN_SHA256 = (
    "f023498a5169a464285d8d0223399fffffadaf9cbba9098e3bdb12fdcbceaaaa")
ACCEPTED_RING_LIST_SHA256 = (
    "669b30ba4ad326d2b8be40d4b9f68a80076fdf14fe0af09b1d054c4d20546559")
BASED_RING_IDENTITY_LIST_SHA256 = (
    "c44fc920f0772b5587b7674d7027279f6495e51587fa392929ce47f367d532e7")

AUTHORITY = (
    "frozen_complete_released_l0_rank5_source_blind_input_cohort_only_no_"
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


class BoundedRank5ManifestRejected(ValueError):
    """The frozen input denominator or its released source binding changed."""


def _reject(message: str) -> None:
    raise BoundedRank5ManifestRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return CI.loads_exact_json(CI.canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise BoundedRank5ManifestRejected(
            "bounded rank-5 manifest value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def manifest_identity(body: dict[str, Any]) -> str:
    return MANIFEST_PREFIX + _sha256(CI.canonical_bytes(body))


def _load_exact_json(path: Path, label: str) -> Any:
    try:
        return CI.loads_exact_json(path.read_bytes().decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise BoundedRank5ManifestRejected(
            label + " is unavailable or is not strict exact JSON") from exc


@lru_cache(maxsize=1)
def _schema_validator() -> jsonschema.Draft202012Validator:
    schema = _load_exact_json(SCHEMA_PATH, "bounded rank-5 manifest schema")
    try:
        jsonschema.Draft202012Validator.check_schema(schema)
    except jsonschema.SchemaError as exc:
        raise BoundedRank5ManifestRejected(
            "bounded rank-5 manifest schema is malformed") from exc
    return jsonschema.Draft202012Validator(schema)


def _repo_file(repo: Path, relative: str) -> Path:
    root = repo.resolve()
    path = root.joinpath(*relative.split("/")).resolve()
    try:
        inside = path.is_relative_to(root)
    except AttributeError:  # pragma: no cover - pinned Python supports it
        inside = root in path.parents
    if not inside:
        _reject("bounded rank-5 source path escapes the repository")
    if not path.is_file():
        _reject("bounded rank-5 source file is unavailable: " + relative)
    return path


def _source_file_binding(repo: Path, relative: str, schema: str) -> dict[str, Any]:
    path = _repo_file(repo, relative)
    try:
        raw = path.read_bytes()
        document = CI.loads_exact_json(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise BoundedRank5ManifestRejected(
            "bounded rank-5 source file is not exact JSON: " + relative) \
            from exc
    if CI.canonical_bytes(document) != raw or document.get("schema") != schema:
        _reject("bounded rank-5 source file bytes or schema changed: " + relative)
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
        _reject("released rank-5 source record has the wrong exact shape")
    multiplicities = []
    for row in record["N"]:
        if (
                not isinstance(row, list) or len(row) != 4 or
                type(row[3]) is not int or row[3] < 1):
            _reject("released rank-5 source record has an invalid nonzero N row")
        multiplicities.append(row[3])
    return {
        "cohort_ordinal": position,
        "ring_id": "R5_%03d" % position,
        "categorical_rank": RANK,
        "canon_position": position,
        "source_record_schema": "l0-accepted-ring@v1",
        "source_record_sha256": _sha256(CI.canonical_bytes(record)),
        "nonzero_n_row_count": len(record["N"]),
        "n_multiplicity_sum": sum(multiplicities),
        "maximum_fusion_multiplicity": max(multiplicities),
    }


_PRODUCTION_L0_LOAD_CANON = L0_CANON.load_canon


def _derive(
        repo: str | Path,
        _load_canon=_PRODUCTION_L0_LOAD_CANON,
) -> tuple[dict[str, Any], tuple[dict[str, Any], ...]]:
    root = Path(repo).resolve()
    try:
        canon_manifest, documents = _load_canon(str(root))
    except (KeyError, OSError, TypeError, ValueError) as exc:
        raise BoundedRank5ManifestRejected(
            "released category L0 canon failed exact replay") from exc
    rank_rows = [
        row for row in canon_manifest["rank_files"]
        if row["categorical_rank"] == RANK
    ]
    rank_document = documents.get(RANK)
    if len(rank_rows) != 1 or not isinstance(rank_document, dict):
        _reject("released category L0 canon lacks one rank-5 document")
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
        _reject("released rank-5 source denominator changed")

    record_rows = tuple(
        _record_row(record, position)
        for position, record in enumerate(records, 1))
    if (
            tuple(row["ring_id"] for row in record_rows) != COHORT_IDS or
            tuple(row["nonzero_n_row_count"] for row in record_rows) !=
                NONZERO_N_ROWS or
            tuple(row["n_multiplicity_sum"] for row in record_rows) !=
                NONZERO_N_ROWS or
            sum(NONZERO_N_ROWS) != NONZERO_N_ROW_COUNT or
            max(row["maximum_fusion_multiplicity"] for row in record_rows) !=
                MAXIMUM_FUSION_MULTIPLICITY):
        _reject("released rank-5 record order or 16/620 denominator changed")

    release_binding = rank_document.get("release_binding", {})
    source_binding = {
        "coordinate_system": "category_coordinates",
        "released_window": _source_file_binding(
            root, L0_CANON.RELEASE_RELATIVE,
            "category-coordinate-window-release@v1"),
        "canon_manifest": _source_file_binding(
            root, L0_CANON.MANIFEST_RELATIVE, L0_CANON.CANON_SCHEMA),
        "rank_file": _source_file_binding(
            root, RANK_FILE, L0_CANON.RANK_SCHEMA),
        "categorical_rank": RANK,
        "fusion_multiplicity_window_max": MAXIMUM_FUSION_MULTIPLICITY,
        "release_claim_grade": release_binding.get("claim_grade"),
        "release_plan_id": release_binding.get("plan_id"),
        "release_plan_sha256": release_binding.get("plan_sha256"),
        "accepted_ring_list_sha256":
            release_binding.get("accepted_ring_list_sha256"),
        "based_ring_identity_list_sha256":
            release_binding.get("based_ring_identity_list_sha256"),
    }
    if (
            source_binding["released_window"]["sha256"] !=
                RELEASE_WINDOW_SHA256 or
            source_binding["canon_manifest"]["sha256"] !=
                CANON_MANIFEST_SHA256 or
            source_binding["rank_file"]["sha256"] != RANK_FILE_SHA256 or
            source_binding["release_plan_id"] != RELEASE_PLAN_ID or
            source_binding["release_plan_sha256"] != RELEASE_PLAN_SHA256 or
            source_binding["accepted_ring_list_sha256"] !=
                ACCEPTED_RING_LIST_SHA256 or
            source_binding["based_ring_identity_list_sha256"] !=
                BASED_RING_IDENTITY_LIST_SHA256):
        _reject("released rank-5 source or release pin changed")

    body = {
        "authority": AUTHORITY,
        "source_binding": source_binding,
        "selection_contract": {
            "selection_rule":
                "all_released_l0_canonical_records_at_categorical_rank_5",
            "selection_derivation":
                "rings_rank5_replay_rings_in_committed_canonical_position_order",
            "released_rank5_denominator_replayed": True,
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
                "complete-released-l0-canonical-categorical-rank5@v1",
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


def _validate_document(
        document: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
    try:
        _schema_validator().validate(document)
    except jsonschema.ValidationError as exc:
        raise BoundedRank5ManifestRejected(
            "bounded rank-5 manifest violates its strict schema: " +
            exc.message) from exc
    if document["manifest_id"] != manifest_identity(document["body"]):
        _reject("bounded rank-5 manifest ID does not bind its body")
    if document["manifest_id"] != FROZEN_MANIFEST_ID:
        _reject("bounded rank-5 manifest is not the frozen v1 selection")
    if document != expected:
        _reject("bounded rank-5 manifest differs from live released L0 sources")
    records = document["body"]["cohort"]["records"]
    totals = document["body"]["cohort"]["totals"]
    ordinals = list(range(1, RECORD_COUNT + 1))
    if (
            [row["cohort_ordinal"] for row in records] != ordinals or
            [row["canon_position"] for row in records] != ordinals or
            tuple(row["ring_id"] for row in records) != COHORT_IDS or
            tuple(row["nonzero_n_row_count"] for row in records) !=
                NONZERO_N_ROWS or
            tuple(row["n_multiplicity_sum"] for row in records) !=
                NONZERO_N_ROWS or
            len({row["source_record_sha256"] for row in records}) !=
                RECORD_COUNT or
            totals["record_count"] != len(records) or
            totals["nonzero_n_row_count"] != sum(NONZERO_N_ROWS) or
            totals["n_multiplicity_sum"] != sum(NONZERO_N_ROWS) or
            totals["maximum_fusion_multiplicity"] != max(
                row["maximum_fusion_multiplicity"] for row in records)):
        _reject("bounded rank-5 manifest denominator accounting changed")
    if any(document["body"]["authority_boundaries"].values()):
        _reject("bounded rank-5 manifest crossed an authority boundary")
    return _copy_exact(document)


_PRODUCTION_LOAD_EXACT_JSON = _load_exact_json
_PRODUCTION_DERIVE = _derive
_PRODUCTION_VALIDATE_DOCUMENT = _validate_document
_PRODUCTION_DIRECT_CALLPOINTS = (
    _PRODUCTION_L0_LOAD_CANON,
    _PRODUCTION_LOAD_EXACT_JSON,
    _PRODUCTION_DERIVE,
    _PRODUCTION_VALIDATE_DOCUMENT,
)


def _require_production_callpoints(
        _expected=_PRODUCTION_DIRECT_CALLPOINTS) -> None:
    current = (
        L0_CANON.load_canon,
        _load_exact_json,
        _derive,
        _validate_document,
    )
    aliases = (
        _PRODUCTION_L0_LOAD_CANON,
        _PRODUCTION_LOAD_EXACT_JSON,
        _PRODUCTION_DERIVE,
        _PRODUCTION_VALIDATE_DOCUMENT,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        _reject("bounded rank-5 production callpoint binding changed")


def _bind_public_routes(
        frozen_guard, frozen_load, frozen_derive, frozen_validate):
    """Close every public I/O route over the module-init callpoints."""

    def require_frozen_callpoints() -> None:
        if _require_production_callpoints is not frozen_guard:
            _reject("bounded rank-5 production callpoint guard changed")
        frozen_guard()

    def expected_document(repo: str | Path = REPO) -> dict[str, Any]:
        """Derive the immutable document from released L0 sources only."""
        require_frozen_callpoints()
        document, _records = frozen_derive(repo)
        return _copy_exact(document)

    def validate_manifest(
            document: dict[str, Any], *,
            repo: str | Path = REPO) -> dict[str, Any]:
        """Validate one document against the exact released-L0 sources."""
        require_frozen_callpoints()
        expected, _records = frozen_derive(repo)
        return frozen_validate(_copy_exact(document), expected)

    def load_manifest(
            path: str | Path = MANIFEST_PATH, *,
            repo: str | Path = REPO) -> dict[str, Any]:
        """Load the only frozen full rank-5 input; no subset API exists."""
        require_frozen_callpoints()
        document = frozen_load(Path(path), "bounded rank-5 manifest")
        expected, _records = frozen_derive(repo)
        return frozen_validate(_copy_exact(document), expected)

    def load_cohort(
            path: str | Path = MANIFEST_PATH, *,
            repo: str | Path = REPO) -> dict[str, Any]:
        """Return the frozen manifest and all sixteen records in order."""
        require_frozen_callpoints()
        document = frozen_load(Path(path), "bounded rank-5 manifest")
        expected, source_records = frozen_derive(repo)
        manifest = frozen_validate(_copy_exact(document), expected)
        rows = []
        for manifest_row, source_record in zip(
                manifest["body"]["cohort"]["records"], source_records):
            if manifest_row["source_record_sha256"] != _sha256(
                    CI.canonical_bytes(source_record)):
                _reject("bounded rank-5 cohort source record join changed")
            rows.append({
                "cohort_ordinal": manifest_row["cohort_ordinal"],
                "ring_id": manifest_row["ring_id"],
                "source_record": _copy_exact(source_record),
            })
        return {"manifest": manifest, "records": rows}

    return expected_document, validate_manifest, load_manifest, load_cohort


(
    expected_document,
    validate_manifest,
    load_manifest,
    load_cohort,
) = _bind_public_routes(
    _require_production_callpoints,
    _PRODUCTION_LOAD_EXACT_JSON,
    _PRODUCTION_DERIVE,
    _PRODUCTION_VALIDATE_DOCUMENT,
)
