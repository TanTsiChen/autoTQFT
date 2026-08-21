#!/usr/bin/env python3
"""Freeze the source-blind A1 level-14 symmetry performance denominator.

This is a symmetry-coordinate A0 artifact.  It selects one internal family
parameter point without reading an external database, prior product, search
result, or model output, and derives the complete compact-gauge N/F/R key
counts from the A1 fusion rule.  It runs no constructor or verifier.

The artifact is deliberately authority-free.  A later opt-in runner must
materialize and independently replay every listed key before any category,
family-coverage, identity, comparison, or lifecycle claim can exist.
"""

from __future__ import annotations

from functools import lru_cache
import argparse
import hashlib
from pathlib import Path
from typing import Any, Iterable

import jsonschema

import canonical_identity as CI


SCHEMA = "symmetry-a1-level14-performance-manifest@v1-candidate"
MANIFEST_VERSION = "autotqft-symmetry-a1-level14-performance@candidate-1"
MANIFEST_PREFIX = "symmetry-a1-level14-performance-manifest-sha256:"
LEVEL = 14
CATEGORICAL_RANK = 15
PRIMITIVE_ROOT_ORDER = 128
QFACTORIAL_INDEX_MAX = 29
FUSION_NONZERO_ROW_COUNT = 680
ALL_NONUNIT_F_KEY_COUNT = 94836
ALL_NONUNIT_R_KEY_COUNT = 651

AUTHORITY = (
    "frozen_source_blind_a1_level14_symmetry_parameter_and_exact_key_"
    "denominator_only_no_execution_category_or_downstream_authority")

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
MANIFEST_PATH = _HERE.joinpath(
    "campaigns", "symmetry_a1_level14_performance_manifest_v1.json")
SCHEMA_PATH = _HERE.joinpath(
    "schemas", "symmetry_a1_level14_performance_manifest_v1_candidate.schema.json")

_IMPLEMENTATION_FILES = (
    "prototype/symmetry_a1_s1.py",
    "prototype/jl/src/A1WZW.jl",
    "prototype/jl/symmetry_a1_s1_generate.jl",
    "prototype/jl/symmetry_a1_s1_replay.jl",
)

_FALSE_AUTHORITIES = (
    "construction_execution_authority",
    "local_validity_authority",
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


class A1Level14PerformanceManifestRejected(ValueError):
    """The frozen source-blind denominator or a binding changed."""


def _reject(message: str) -> None:
    raise A1Level14PerformanceManifestRejected(message)


def _copy_exact(
        value: Any,
        _loads=CI.loads_exact_json,
        _canonical_json=CI.canonical_json) -> Any:
    try:
        return _loads(_canonical_json(value))
    except (TypeError, ValueError) as exc:
        raise A1Level14PerformanceManifestRejected(
            "A1 level-14 manifest value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _manifest_id(
        body: dict[str, Any],
        _canonical=CI.canonical_bytes,
        _sha=_sha256) -> str:
    return MANIFEST_PREFIX + _sha(_canonical(body))


def _repo_file(repo: str | Path, relative: str) -> Path:
    root = Path(repo).resolve()
    direct = root.joinpath(*relative.split("/"))
    resolved = direct.resolve()
    if (
            direct != resolved or
            root not in resolved.parents or
            resolved.is_symlink() or
            not resolved.is_file()):
        _reject("A1 level-14 implementation file is unavailable: " + relative)
    return resolved


def _file_binding(
        repo: str | Path, relative: str,
        _resolve=_repo_file,
        _sha=_sha256) -> dict[str, Any]:
    path = _resolve(repo, relative)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise A1Level14PerformanceManifestRejected(
            "A1 level-14 implementation file cannot be read") from exc
    return {
        "relative_path": relative,
        "byte_count": len(raw),
        "sha256": _sha(raw),
    }


def _fusion_outputs(level: int, left: int, right: int) -> tuple[int, ...]:
    if (
            type(level) is not int or level < 1 or
            type(left) is not int or type(right) is not int or
            not 0 <= left <= level or not 0 <= right <= level):
        _reject("A1 fusion coordinate is outside the selected level")
    top = min(left + right, 2 * level - left - right)
    return tuple(range(abs(left - right), top + 1, 2))


def _derive_key_counts(
        level: int,
        _outputs=_fusion_outputs) -> dict[str, int]:
    if type(level) is not int or level < 1:
        _reject("A1 performance level must be a positive integer")
    outputs = {
        (left, right): _outputs(level, left, right)
        for left in range(level + 1)
        for right in range(level + 1)
    }
    fusion_count = sum(len(row) for row in outputs.values())
    r_count = sum(
        len(outputs[(left, right)])
        for left in range(1, level + 1)
        for right in range(1, level + 1)
    )
    f_count = 0
    for a in range(1, level + 1):
        for b in range(1, level + 1):
            for c in range(1, level + 1):
                for e in outputs[(a, b)]:
                    for d in outputs[(e, c)]:
                        for f in outputs[(b, c)]:
                            if d in outputs[(a, f)]:
                                f_count += 1
    return {
        "fusion_nonzero_row_count": fusion_count,
        "all_nonunit_f_key_count": f_count,
        "all_nonunit_r_key_count": r_count,
    }


def _body(
        repo: str | Path,
        _derive=_derive_key_counts,
        _binding=_file_binding) -> dict[str, Any]:
    counts = _derive(LEVEL)
    if counts != {
            "fusion_nonzero_row_count": FUSION_NONZERO_ROW_COUNT,
            "all_nonunit_f_key_count": ALL_NONUNIT_F_KEY_COUNT,
            "all_nonunit_r_key_count": ALL_NONUNIT_R_KEY_COUNT}:
        _reject("A1 level-14 exact key denominator changed")
    return {
        "authority": AUTHORITY,
        "selection_contract": {
            "coordinate_lane": "symmetry_coordinates",
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "parameter_points": [{"level": LEVEL}],
            "selection_rule": (
                "explicit_single_internal_family_parameter_performance_window"),
            "source_blind": True,
            "external_database_used_for_selection": False,
            "external_database_available_to_constructor": False,
            "prior_product_used_for_selection": False,
            "category_search_result_used_for_selection": False,
            "historical_solver_outcome_used_for_selection": False,
            "literature_or_model_output_used_for_selection": False,
            "largest_listed_level_is_capability_boundary": False,
            "unlisted_levels_claimed": False,
            "other_root_data_claimed": False,
            "other_global_forms_claimed": False,
        },
        "exact_denominator": {
            "level": LEVEL,
            "categorical_rank": CATEGORICAL_RANK,
            "label_count": CATEGORICAL_RANK,
            "fusion_multiplicity": 1,
            "primitive_root_order": PRIMITIVE_ROOT_ORDER,
            "qfactorial_index_max": QFACTORIAL_INDEX_MAX,
            **counts,
            "counts_derived_from_complete_channel_enumeration": True,
            "ambient_six_dimensional_scan_used": False,
            "subset_or_key_cap_applied": False,
            "resource_stop_changes_denominator": False,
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
            "reference_is_formula_source_not_verifier_authority": True,
        },
        "implementation_bindings": [
            _binding(repo, relative)
            for relative in _IMPLEMENTATION_FILES
        ],
        "future_execution_contract": {
            "explicit_opt_in_required": True,
            "fresh_external_output_required": True,
            "clean_exact_commit_required": True,
            "source_blind_environment_required": True,
            "primary_full_materialization_count": 1,
            "independent_full_formula_reconstruction_count": 1,
            "general_pentagon_and_both_hexagons_required": True,
            "complete_key_order_and_bytes_required": True,
            "atomic_result_publication_required": True,
            "failure_or_resource_stop_disposition": "INCOMPLETE_OPERATIONAL",
            "partial_artifact_scientific_authority": False,
            "external_comparison_before_internal_freeze_permitted": False,
        },
        "authority_boundaries": {
            field: False for field in _FALSE_AUTHORITIES
        },
    }


@lru_cache(maxsize=1)
def _schema_validator(
        _loads=CI.loads_exact_json,
        _validator_class=jsonschema.Draft202012Validator
        ) -> jsonschema.Draft202012Validator:
    try:
        schema = _loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        _validator_class.check_schema(schema)
    except (OSError, UnicodeError, TypeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise A1Level14PerformanceManifestRejected(
            "A1 level-14 manifest schema is unavailable or invalid") from exc
    return _validator_class(schema)


def _validate_document_core(
        document: dict[str, Any], expected: dict[str, Any],
        _copy=_copy_exact,
        _validator=_schema_validator) -> dict[str, Any]:
    exact = _copy(document)
    try:
        _validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise A1Level14PerformanceManifestRejected(
            "A1 level-14 manifest fails its strict schema") from exc
    if exact != expected:
        _reject("A1 level-14 manifest differs from the exact source-blind derivation")
    return exact


def _load_exact_json(
        path: str | Path,
        _loads=CI.loads_exact_json,
        _canonical=CI.canonical_bytes) -> dict[str, Any]:
    try:
        direct = Path(path)
        if direct.is_symlink() or not direct.is_file():
            _reject("A1 level-14 manifest path is unavailable")
        raw = direct.read_bytes()
        document = _loads(raw.decode("utf-8"))
    except (OSError, UnicodeError, TypeError, ValueError) as exc:
        raise A1Level14PerformanceManifestRejected(
            "A1 level-14 manifest cannot be loaded exactly") from exc
    if _canonical(document) + b"\n" != raw:
        _reject("A1 level-14 manifest is not canonical exact JSON")
    return document


_PRODUCTION_FUSION_OUTPUTS = _fusion_outputs
_PRODUCTION_COPY_EXACT = _copy_exact
_PRODUCTION_DERIVE_KEY_COUNTS = _derive_key_counts
_PRODUCTION_REPO_FILE = _repo_file
_PRODUCTION_FILE_BINDING = _file_binding
_PRODUCTION_BODY = _body
_PRODUCTION_MANIFEST_ID = _manifest_id
_PRODUCTION_SCHEMA_VALIDATOR = _schema_validator
_PRODUCTION_VALIDATE_DOCUMENT_CORE = _validate_document_core
_PRODUCTION_LOAD_EXACT_JSON = _load_exact_json
_PRODUCTION_CALLPOINTS = (
    _PRODUCTION_FUSION_OUTPUTS,
    _PRODUCTION_COPY_EXACT,
    _PRODUCTION_DERIVE_KEY_COUNTS,
    _PRODUCTION_REPO_FILE,
    _PRODUCTION_FILE_BINDING,
    _PRODUCTION_BODY,
    _PRODUCTION_MANIFEST_ID,
    _PRODUCTION_SCHEMA_VALIDATOR,
    _PRODUCTION_VALIDATE_DOCUMENT_CORE,
    _PRODUCTION_LOAD_EXACT_JSON,
)


def _require_production_callpoints(_expected=_PRODUCTION_CALLPOINTS) -> None:
    current = (
        _fusion_outputs,
        _copy_exact,
        _derive_key_counts,
        _repo_file,
        _file_binding,
        _body,
        _manifest_id,
        _schema_validator,
        _validate_document_core,
        _load_exact_json,
    )
    aliases = (
        _PRODUCTION_FUSION_OUTPUTS,
        _PRODUCTION_COPY_EXACT,
        _PRODUCTION_DERIVE_KEY_COUNTS,
        _PRODUCTION_REPO_FILE,
        _PRODUCTION_FILE_BINDING,
        _PRODUCTION_BODY,
        _PRODUCTION_MANIFEST_ID,
        _PRODUCTION_SCHEMA_VALIDATOR,
        _PRODUCTION_VALIDATE_DOCUMENT_CORE,
        _PRODUCTION_LOAD_EXACT_JSON,
    )
    if (
            len(current) != len(_expected) or
            len(aliases) != len(_expected) or
            any(actual is not expected for actual, expected in zip(
                current, _expected)) or
            any(alias is not expected for alias, expected in zip(
                aliases, _expected))):
        _reject("A1 level-14 production callpoint binding changed")


def _bind_public_routes(
        frozen_guard, frozen_body, frozen_id, frozen_validate, frozen_load):
    def require_frozen_callpoints() -> None:
        if _require_production_callpoints is not frozen_guard:
            _reject("A1 level-14 production callpoint guard changed")
        frozen_guard()

    def expected_document(repo: str | Path = REPO) -> dict[str, Any]:
        require_frozen_callpoints()
        body = frozen_body(repo)
        return {
            "schema": SCHEMA,
            "manifest_version": MANIFEST_VERSION,
            "manifest_id": frozen_id(body),
            "body": body,
        }

    def validate_document(
            document: dict[str, Any],
            repo: str | Path = REPO) -> dict[str, Any]:
        require_frozen_callpoints()
        body = frozen_body(repo)
        expected = {
            "schema": SCHEMA,
            "manifest_version": MANIFEST_VERSION,
            "manifest_id": frozen_id(body),
            "body": body,
        }
        return frozen_validate(document, expected)

    def load_manifest(
            path: str | Path = MANIFEST_PATH,
            repo: str | Path = REPO) -> dict[str, Any]:
        require_frozen_callpoints()
        document = frozen_load(path)
        body = frozen_body(repo)
        expected = {
            "schema": SCHEMA,
            "manifest_version": MANIFEST_VERSION,
            "manifest_id": frozen_id(body),
            "body": body,
        }
        return frozen_validate(document, expected)

    return expected_document, validate_document, load_manifest


expected_document, validate_document, load_manifest = _bind_public_routes(
    _require_production_callpoints,
    _PRODUCTION_BODY,
    _PRODUCTION_MANIFEST_ID,
    _PRODUCTION_VALIDATE_DOCUMENT_CORE,
    _PRODUCTION_LOAD_EXACT_JSON,
)


def _main_core(
        argv: Iterable[str] | None,
        frozen_guard,
        frozen_load,
        _parser_class=argparse.ArgumentParser) -> int:
    frozen_guard()
    parser = _parser_class(
        description="validate the source-blind A1 level-14 A0 manifest")
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--manifest", default=str(MANIFEST_PATH))
    args = parser.parse_args(argv)
    document = frozen_load(args.manifest)
    body = document["body"]
    print(
        "symmetry_a1_level14_performance_manifest=PASS "
        "level=14 rank=15 N=680 F=94836 R=651 "
        "real_construction=not_run authorities=false id=" +
        document["manifest_id"])
    assert all(value is False for value in body["authority_boundaries"].values())
    return 0


def _bind_public_main(frozen_guard, frozen_load, frozen_core):
    def main(argv: Iterable[str] | None = None) -> int:
        if (
                _require_production_callpoints is not frozen_guard or
                load_manifest is not frozen_load or
                _main_core is not frozen_core):
            _reject("A1 level-14 public main binding changed")
        return frozen_core(argv, frozen_guard, frozen_load)

    return main


main = _bind_public_main(
    _require_production_callpoints,
    load_manifest,
    _main_core,
)
_PRODUCTION_MAIN = main


if __name__ == "__main__":
    raise SystemExit(_PRODUCTION_MAIN())
