#!/usr/bin/env python3
"""Freeze the source-blind finite A1 levels-5-through-13 family A0.

This candidate manifest selects exactly nine internal symmetry coordinates and
derives every compact-gauge N/F/R key denominator from the A1 fusion channel
rule used by the existing exact generator and independent replay.  It reads no
external database, product, search result, execution result, history, model
output, or literature-selection output, and it runs no constructor or Julia
verifier.

The artifact is deliberately zero-authority.  It is neither a family release
nor a category result.  A successor must completely construct and independently
replay every listed member before it can make any validity, coverage, identity,
comparison, admission, release, writer, or product claim.
"""

from __future__ import annotations

from functools import lru_cache
import argparse
import hashlib
from pathlib import Path
from typing import Any, Iterable

import jsonschema

import canonical_identity as CI


SCHEMA = "symmetry-a1-levels-5-13-family-manifest@v1-candidate"
MANIFEST_VERSION = "autotqft-symmetry-a1-levels-5-13-family@candidate-1"
MANIFEST_PREFIX = "symmetry-a1-levels-5-13-family-manifest-sha256:"
LEVELS = tuple(range(5, 14))
MEMBER_COUNT = 9

AUTHORITY = (
    "source_blind_a1_levels_5_13_parameter_and_exact_key_denominators_"
    "only_no_execution_or_scientific_lifecycle_authority")

_EXPECTED_COUNT_ROWS = (
    (5, 56, 633, 45),
    (6, 84, 1448, 71),
    (7, 120, 2975, 105),
    (8, 165, 5636, 148),
    (9, 220, 10017, 201),
    (10, 286, 16906, 265),
    (11, 364, 27335, 341),
    (12, 455, 42626, 430),
    (13, 560, 64441, 533),
)
_EXPECTED_TOTAL_ROW = (9, 2310, 172017, 2139)

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
MANIFEST_PATH = _HERE.joinpath(
    "campaigns", "symmetry_a1_levels_5_13_family_manifest_v1.json")
SCHEMA_PATH = _HERE.joinpath(
    "schemas", "symmetry_a1_levels_5_13_family_manifest_v1_candidate.schema.json")
_FROZEN_REPO = REPO.resolve()
_FROZEN_MANIFEST_PATH = MANIFEST_PATH.resolve()
_FROZEN_SCHEMA_PATH = SCHEMA_PATH.resolve()

_IMPLEMENTATION_FILES = (
    "prototype/symmetry_a1_s1.py",
    "prototype/jl/src/A1WZW.jl",
    "prototype/jl/symmetry_a1_s1_generate.jl",
    "prototype/jl/symmetry_a1_s1_replay.jl",
)

_FALSE_AUTHORITIES = (
    "construction_execution_authority",
    "local_validity_authority",
    "family_manifest_release_authority",
    "family_parameter_coverage_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "own_canon_authority",
    "three_database_comparison_authority",
    "three_database_unmatched_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "current_view_authority",
    "writer_authority",
    "product_authority",
    "census_authority",
    "genesis_authority",
)


class A1Levels5Through13FamilyManifestRejected(ValueError):
    """The finite source-blind A0 or one of its exact bindings changed."""


def _reject(message: str) -> None:
    raise A1Levels5Through13FamilyManifestRejected(message)


def _copy_exact(value: Any) -> Any:
    try:
        return _PRODUCTION_CI_LOADS(_PRODUCTION_CI_CANONICAL_JSON(value))
    except (TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyManifestRejected(
            "A1 levels-5-13 manifest value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _manifest_id(body: dict[str, Any]) -> str:
    return _PRODUCTION_MANIFEST_PREFIX + _PRODUCTION_SHA256(
        _PRODUCTION_CI_CANONICAL_BYTES(body))


def _repo_file(repo: str | Path, relative: str) -> Path:
    root = Path(repo).resolve()
    direct = root.joinpath(*relative.split("/"))
    resolved = direct.resolve()
    if (
            direct != resolved or root not in resolved.parents or
            resolved.is_symlink() or not resolved.is_file()):
        _reject(
            "A1 levels-5-13 implementation file is unavailable: " + relative)
    return resolved


def _file_binding(repo: str | Path, relative: str) -> dict[str, Any]:
    path = _PRODUCTION_REPO_FILE(repo, relative)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise A1Levels5Through13FamilyManifestRejected(
            "A1 levels-5-13 implementation file cannot be read") from exc
    return {
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _PRODUCTION_SHA256(raw),
    }


def _fusion_outputs(level: int, left: int, right: int) -> tuple[int, ...]:
    if (
            type(level) is not int or level < 1 or
            type(left) is not int or type(right) is not int or
            not 0 <= left <= level or not 0 <= right <= level):
        _reject("A1 fusion coordinate is outside the selected level")
    top = min(left + right, 2 * level - left - right)
    return tuple(range(abs(left - right), top + 1, 2))


def _derive_key_counts(level: int) -> dict[str, int]:
    """Count the exact generator key loops without materializing coefficients."""
    if type(level) is not int or level < 1:
        _reject("A1 family level must be a positive integer")
    outputs = {
        (left, right): _PRODUCTION_FUSION_OUTPUTS(level, left, right)
        for left in range(level + 1)
        for right in range(level + 1)
    }
    fusion_count = sum(len(row) for row in outputs.values())
    fusion_closed_form = (level + 1) * (level + 2) * (level + 3) // 6
    r_count = sum(
        len(outputs[(left, right)])
        for left in range(1, level + 1)
        for right in range(1, level + 1)
    )
    r_closed_form = fusion_closed_form - (2 * level + 1)
    f_count = 0
    for a in range(1, level + 1):
        for b in range(1, level + 1):
            for c in range(1, level + 1):
                for e in outputs[(a, b)]:
                    for f in outputs[(b, c)]:
                        f_count += sum(
                            d in outputs[(a, f)]
                            for d in outputs[(e, c)])
    if fusion_count != fusion_closed_form or r_count != r_closed_form:
        _reject("A1 channel enumeration disagrees with its closed count formula")
    return {
        "fusion_nonzero_row_count": fusion_count,
        "all_nonunit_f_key_count": f_count,
        "all_nonunit_r_key_count": r_count,
    }


def _member_denominator(level: int) -> dict[str, Any]:
    counts = _PRODUCTION_DERIVE_KEY_COUNTS(level)
    return {
        "level": level,
        "categorical_rank": level + 1,
        "label_count": level + 1,
        "fusion_multiplicity": 1,
        "primitive_root_order": 8 * (level + 2),
        "qfactorial_index_max": 2 * level + 1,
        **counts,
        "counts_derived_from_complete_channel_enumeration": True,
        "ambient_six_dimensional_scan_used": False,
        "subset_or_key_cap_applied": False,
        "resource_stop_changes_denominator": False,
    }


def _derive_denominators(levels: tuple[int, ...]) -> list[dict[str, Any]]:
    if (
            type(levels) is not tuple or not levels or
            any(type(level) is not int or level < 1 for level in levels) or
            tuple(sorted(set(levels))) != levels):
        _reject("A1 family levels must be a sorted finite exact tuple")
    return [_PRODUCTION_MEMBER_DENOMINATOR(level) for level in levels]


def _body(repo: str | Path) -> dict[str, Any]:
    denominators = _PRODUCTION_DERIVE_DENOMINATORS(_PRODUCTION_LEVELS)
    observed_rows = tuple(
        (row["level"], row["fusion_nonzero_row_count"],
         row["all_nonunit_f_key_count"], row["all_nonunit_r_key_count"])
        for row in denominators)
    if observed_rows != _PRODUCTION_EXPECTED_COUNT_ROWS:
        _reject("A1 levels-5-13 exact key denominators changed")
    aggregate = {
        "member_count": len(denominators),
        "fusion_nonzero_row_count": sum(
            row["fusion_nonzero_row_count"] for row in denominators),
        "all_nonunit_f_key_count": sum(
            row["all_nonunit_f_key_count"] for row in denominators),
        "all_nonunit_r_key_count": sum(
            row["all_nonunit_r_key_count"] for row in denominators),
    }
    if tuple(aggregate.values()) != _PRODUCTION_EXPECTED_TOTAL_ROW:
        _reject("A1 levels-5-13 family aggregate changed")
    return {
        "authority": _PRODUCTION_AUTHORITY,
        "artifact_role": {
            "a0_parameter_and_denominator_freeze_only": True,
            "construction_result": False,
            "local_validity_result": False,
            "family_coverage_result": False,
            "released_family_manifest": False,
        },
        "selection_contract": {
            "coordinate_lane": "symmetry_coordinates",
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "parameter_points": [
                {"level": level} for level in _PRODUCTION_LEVELS],
            "selection_rule": "explicit_finite_internal_levels_5_through_13",
            "source_blind": True,
            "external_database_used_for_selection": False,
            "external_database_available_to_future_constructor": False,
            "prior_product_used_for_selection": False,
            "category_search_result_used_for_selection": False,
            "prior_family_execution_result_used_for_selection": False,
            "historical_solver_outcome_used_for_selection": False,
            "literature_used_for_parameter_selection": False,
            "model_output_used_for_selection": False,
            "adjacent_family_artifact_result_used_for_selection": False,
            "largest_listed_level_is_capability_boundary": False,
            "unlisted_levels_claimed": False,
            "other_root_data_claimed": False,
            "other_global_forms_claimed": False,
        },
        "exact_denominators": denominators,
        "family_aggregate": aggregate,
        "count_derivation_contract": {
            "channel_set_formula": (
                "C_k(a,b)=range(abs(a-b),min(a+b,2*k-a-b)+1,step=2)"),
            "fusion_count_formula": (
                "sum_{a=0..k,b=0..k}|C_k(a,b)|="
                "(k+1)*(k+2)*(k+3)/6"),
            "all_nonunit_r_count_formula": (
                "sum_{a=1..k,b=1..k}|C_k(a,b)|="
                "N(k)-(2*k+1)"),
            "all_nonunit_f_count_formula": (
                "sum_{a,b,c=1..k}sum_{e in C_k(a,b)}"
                "sum_{f in C_k(b,c)}|C_k(e,c) intersect C_k(a,f)|"),
            "f_key_coordinates": "F[a|b|c|d|e|f]",
            "r_key_coordinates": "R[a|b|c]",
            "every_allowed_compact_key_counted_exactly_once": True,
            "counts_depend_on_coefficient_values": False,
        },
        # scientific-ref:Bonderson_SU2k_q6j_FR@caltech_thesis_2007
        "formula_contract": {
            "construction_ruleset": "a1-wzw-q6j-fr@v1",
            "data_profile": "COMPLETE_EXACT_N_F_R",
            "label_convention": "doubled_spins_0_through_level",
            "root_convention": "zeta=exp(2*pi*i/(8*(level+2)));q=zeta^4",
            "f_gauge": (
                "positive_real_quantum_racah_with_positive_triangle_square_roots"),
            "r_orientation": "positive_standard_zeta",
            "formula_reference_id": (
                "Bonderson_SU2k_q6j_FR@caltech_thesis_2007"),
            "reference_is_formula_source_not_parameter_selection_or_verifier_authority": True,
        },
        "implementation_bindings": [
            _PRODUCTION_FILE_BINDING(repo, relative)
            for relative in _PRODUCTION_IMPLEMENTATION_FILES
        ],
        "execution_status": {
            "python_constructor_run": False,
            "julia_constructor_run": False,
            "independent_formula_replay_run": False,
            "general_pentagon_or_hexagon_verifier_run": False,
            "any_member_materialized": False,
            "family_cover_replayed": False,
        },
        "future_execution_contract": {
            "separate_explicit_opt_in_runner_required": True,
            "fresh_external_output_required": True,
            "clean_exact_commit_required": True,
            "source_blind_environment_required": True,
            "every_listed_member_required": True,
            "primary_full_materialization_count_per_member": 1,
            "independent_full_formula_reconstruction_count_per_member": 1,
            "general_pentagon_and_both_hexagons_required_per_member": True,
            "complete_key_universe_and_exact_values_required": True,
            "atomic_complete_family_result_publication_required": True,
            "failure_or_resource_stop_disposition": "INCOMPLETE_OPERATIONAL",
            "partial_member_or_family_scientific_authority": False,
            "external_comparison_before_internal_freeze_permitted": False,
        },
        "authority_boundaries": {
            field: False for field in _PRODUCTION_FALSE_AUTHORITIES
        },
    }


@lru_cache(maxsize=1)
def _schema_validator() -> jsonschema.Draft202012Validator:
    try:
        schema = _PRODUCTION_CI_LOADS(
            _PRODUCTION_SCHEMA_PATH.read_text(encoding="utf-8"))
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise A1Levels5Through13FamilyManifestRejected(
            "A1 levels-5-13 schema is unavailable or invalid") from exc
    return _PRODUCTION_JSONSCHEMA_VALIDATOR(schema)


def _validate_document_core(
        document: dict[str, Any], expected: dict[str, Any]) -> dict[str, Any]:
    exact = _PRODUCTION_COPY_EXACT(document)
    try:
        _PRODUCTION_SCHEMA_VALIDATOR().validate(exact)
    except jsonschema.ValidationError as exc:
        raise A1Levels5Through13FamilyManifestRejected(
            "A1 levels-5-13 manifest fails its strict schema") from exc
    if exact != expected:
        _reject(
            "A1 levels-5-13 manifest differs from its source-blind derivation")
    return exact


def _load_exact_json(path: str | Path) -> dict[str, Any]:
    try:
        direct = Path(path)
        if direct.is_symlink() or not direct.is_file():
            _reject("A1 levels-5-13 manifest path is unavailable")
        raw = direct.read_bytes()
        document = _PRODUCTION_CI_LOADS(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise A1Levels5Through13FamilyManifestRejected(
            "A1 levels-5-13 manifest cannot be loaded exactly") from exc
    if _PRODUCTION_CI_CANONICAL_BYTES(document) + b"\n" != raw:
        _reject("A1 levels-5-13 manifest is not canonical exact JSON")
    return document


_PRODUCTION_CI_LOADS = CI.loads_exact_json
_PRODUCTION_CI_CANONICAL_JSON = CI.canonical_json
_PRODUCTION_CI_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_SHA256 = _sha256
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_MANIFEST_ID = _manifest_id
_PRODUCTION_REPO_FILE = _repo_file
_PRODUCTION_FILE_BINDING = _file_binding
_PRODUCTION_FUSION_OUTPUTS = _fusion_outputs
_PRODUCTION_DERIVE_KEY_COUNTS = _derive_key_counts
_PRODUCTION_MEMBER_DENOMINATOR = _member_denominator
_PRODUCTION_DERIVE_DENOMINATORS = _derive_denominators
_PRODUCTION_BODY = _body
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_DOCUMENT_CORE = _validate_document_core
_PRODUCTION_LOAD_EXACT_JSON = _load_exact_json
_PRODUCTION_REPOSITORY = _FROZEN_REPO
_PRODUCTION_MANIFEST_PATH = _FROZEN_MANIFEST_PATH
_PRODUCTION_SCHEMA_PATH = _FROZEN_SCHEMA_PATH
_PRODUCTION_SCHEMA_NAME = SCHEMA
_PRODUCTION_MANIFEST_VERSION = MANIFEST_VERSION
_PRODUCTION_MANIFEST_PREFIX = MANIFEST_PREFIX
_PRODUCTION_LEVELS = LEVELS
_PRODUCTION_AUTHORITY = AUTHORITY
_PRODUCTION_EXPECTED_COUNT_ROWS = _EXPECTED_COUNT_ROWS
_PRODUCTION_EXPECTED_TOTAL_ROW = _EXPECTED_TOTAL_ROW
_PRODUCTION_IMPLEMENTATION_FILES = _IMPLEMENTATION_FILES
_PRODUCTION_FALSE_AUTHORITIES = _FALSE_AUTHORITIES

_INTERNAL_EXPECTED = (
    _reject, _sha256, _copy_exact, _manifest_id, _repo_file, _file_binding,
    _fusion_outputs, _derive_key_counts, _member_denominator,
    _derive_denominators, _body, _schema_validator, _validate_document_core,
    _load_exact_json,
)
_EXTERNAL_EXPECTED = (
    CI.loads_exact_json, CI.canonical_json, CI.canonical_bytes,
    jsonschema.Draft202012Validator,
)


def _make_guard(
        internal_expected: tuple[Any, ...], external_expected: tuple[Any, ...],
        repository: Path, manifest_path: Path, schema_path: Path,
        schema_name: str, manifest_version: str, manifest_prefix: str,
        levels: tuple[int, ...], authority: str,
        expected_count_rows: tuple[tuple[int, ...], ...],
        expected_total_row: tuple[int, ...],
        implementation_files: tuple[str, ...],
        false_authorities: tuple[str, ...]):
    frozen_internal = tuple(internal_expected)
    frozen_external = tuple(external_expected)
    frozen_repository = repository
    frozen_manifest_path = manifest_path
    frozen_schema_path = schema_path
    frozen_constants = (
        schema_name, manifest_version, manifest_prefix, levels, authority,
        expected_count_rows, expected_total_row, implementation_files,
        false_authorities)
    frozen_reject = _reject

    def guard(_self=None) -> None:
        if _self is not guard:
            frozen_reject("A1 levels-5-13 guard is not self-bound")
        direct_internal = (
            _reject, _sha256, _copy_exact, _manifest_id, _repo_file,
            _file_binding, _fusion_outputs, _derive_key_counts,
            _member_denominator, _derive_denominators, _body,
            _schema_validator, _validate_document_core, _load_exact_json,
        )
        alias_internal = (
            _reject, _PRODUCTION_SHA256, _PRODUCTION_COPY_EXACT,
            _PRODUCTION_MANIFEST_ID, _PRODUCTION_REPO_FILE,
            _PRODUCTION_FILE_BINDING, _PRODUCTION_FUSION_OUTPUTS,
            _PRODUCTION_DERIVE_KEY_COUNTS, _PRODUCTION_MEMBER_DENOMINATOR,
            _PRODUCTION_DERIVE_DENOMINATORS, _PRODUCTION_BODY,
            _PRODUCTION_SCHEMA_VALIDATOR,
            _PRODUCTION_VALIDATE_DOCUMENT_CORE, _PRODUCTION_LOAD_EXACT_JSON,
        )
        direct_external = (
            CI.loads_exact_json, CI.canonical_json, CI.canonical_bytes,
            jsonschema.Draft202012Validator,
        )
        alias_external = (
            _PRODUCTION_CI_LOADS, _PRODUCTION_CI_CANONICAL_JSON,
            _PRODUCTION_CI_CANONICAL_BYTES, _PRODUCTION_JSONSCHEMA_VALIDATOR,
        )
        if (
                any(current is not expected for current, expected in zip(
                    direct_internal, frozen_internal)) or
                any(current is not expected for current, expected in zip(
                    alias_internal, frozen_internal)) or
                any(current is not expected for current, expected in zip(
                    direct_external, frozen_external)) or
                any(current is not expected for current, expected in zip(
                    alias_external, frozen_external)) or
                REPO.resolve() != frozen_repository or
                MANIFEST_PATH.resolve() != frozen_manifest_path or
                SCHEMA_PATH.resolve() != frozen_schema_path or
                _PRODUCTION_REPOSITORY != frozen_repository or
                _PRODUCTION_MANIFEST_PATH != frozen_manifest_path or
                _PRODUCTION_SCHEMA_PATH != frozen_schema_path or
                (
                    SCHEMA, MANIFEST_VERSION, MANIFEST_PREFIX, LEVELS,
                    AUTHORITY, _EXPECTED_COUNT_ROWS, _EXPECTED_TOTAL_ROW,
                    _IMPLEMENTATION_FILES, _FALSE_AUTHORITIES) !=
                frozen_constants or
                (
                    _PRODUCTION_SCHEMA_NAME,
                    _PRODUCTION_MANIFEST_VERSION,
                    _PRODUCTION_MANIFEST_PREFIX, _PRODUCTION_LEVELS,
                    _PRODUCTION_AUTHORITY, _PRODUCTION_EXPECTED_COUNT_ROWS,
                    _PRODUCTION_EXPECTED_TOTAL_ROW,
                    _PRODUCTION_IMPLEMENTATION_FILES,
                    _PRODUCTION_FALSE_AUTHORITIES) != frozen_constants):
            frozen_reject("A1 levels-5-13 production binding changed")

    return guard


_PUBLIC_GUARD = _make_guard(
    _INTERNAL_EXPECTED, _EXTERNAL_EXPECTED, _FROZEN_REPO,
    _FROZEN_MANIFEST_PATH, _FROZEN_SCHEMA_PATH, SCHEMA, MANIFEST_VERSION,
    MANIFEST_PREFIX, LEVELS, AUTHORITY, _EXPECTED_COUNT_ROWS,
    _EXPECTED_TOTAL_ROW, _IMPLEMENTATION_FILES, _FALSE_AUTHORITIES)
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD


def _require_production_callpoints(_guard=_PUBLIC_GUARD) -> None:
    if (
            _guard is not _PUBLIC_GUARD or
            _PRODUCTION_PUBLIC_GUARD is not _PUBLIC_GUARD):
        _reject("A1 levels-5-13 public guard changed")
    _guard(_guard)


_PRODUCTION_REQUIRE_CALLPOINTS = _require_production_callpoints


def _bind_public_routes(
        guard, body_builder, id_builder, validator, loader,
        repository, manifest_path, schema_name, manifest_version):
    def expected_document(repo: str | Path | None = None) -> dict[str, Any]:
        guard()
        body = body_builder(repository if repo is None else repo)
        return {
            "schema": schema_name,
            "manifest_version": manifest_version,
            "manifest_id": id_builder(body),
            "body": body,
        }

    def validate_document(
            document: dict[str, Any],
            repo: str | Path | None = None) -> dict[str, Any]:
        guard()
        body = body_builder(repository if repo is None else repo)
        expected = {
            "schema": schema_name,
            "manifest_version": manifest_version,
            "manifest_id": id_builder(body),
            "body": body,
        }
        return validator(document, expected)

    def load_manifest(
            path: str | Path | None = None,
            repo: str | Path | None = None) -> dict[str, Any]:
        guard()
        document = loader(manifest_path if path is None else path)
        body = body_builder(repository if repo is None else repo)
        expected = {
            "schema": schema_name,
            "manifest_version": manifest_version,
            "manifest_id": id_builder(body),
            "body": body,
        }
        return validator(document, expected)

    return expected_document, validate_document, load_manifest


expected_document, validate_document, load_manifest = _bind_public_routes(
    _PRODUCTION_REQUIRE_CALLPOINTS, _PRODUCTION_BODY,
    _PRODUCTION_MANIFEST_ID, _PRODUCTION_VALIDATE_DOCUMENT_CORE,
    _PRODUCTION_LOAD_EXACT_JSON, _PRODUCTION_REPOSITORY,
    _PRODUCTION_MANIFEST_PATH, _PRODUCTION_SCHEMA_NAME,
    _PRODUCTION_MANIFEST_VERSION)
del _bind_public_routes

_PRODUCTION_EXPECTED_DOCUMENT = expected_document
_PRODUCTION_VALIDATE_DOCUMENT = validate_document
_PRODUCTION_LOAD_MANIFEST = load_manifest


def _main_core(
        argv: Iterable[str] | None, guard, load,
        parser_class=argparse.ArgumentParser) -> int:
    guard()
    parser = parser_class(
        description="validate the source-blind A1 levels-5-13 family A0")
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--manifest", default=str(_PRODUCTION_MANIFEST_PATH))
    arguments = parser.parse_args(argv)
    document = load(arguments.manifest)
    print(
        "symmetry_a1_levels_5_13_family_manifest=PASS "
        "levels=5-13 members=9 N=2310 F=172017 R=2139 "
        "real_construction=not_run authorities=false id=" +
        document["manifest_id"])
    return 0


_PRODUCTION_MAIN_CORE = _main_core


def _bind_public_main(guard, load, core):
    def main(argv: Iterable[str] | None = None) -> int:
        if (
                guard is not _PRODUCTION_REQUIRE_CALLPOINTS or
                load is not _PRODUCTION_LOAD_MANIFEST or
                core is not _PRODUCTION_MAIN_CORE or
                load_manifest is not _PRODUCTION_LOAD_MANIFEST or
                _main_core is not _PRODUCTION_MAIN_CORE):
            _reject("A1 levels-5-13 public main binding changed")
        return core(argv, guard, load)

    return main


main = _bind_public_main(
    _PRODUCTION_REQUIRE_CALLPOINTS, _PRODUCTION_LOAD_MANIFEST,
    _PRODUCTION_MAIN_CORE)
del _bind_public_main
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_MAIN())
