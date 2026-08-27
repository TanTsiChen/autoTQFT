#!/usr/bin/env python3
"""Cheap exact qualification for a future A1 scalar fusion-path scheduler.

The source-bound Julia verifier retains its scientific traversal and verdict
contract while exposing verdict-inert operational progress callbacks.  This
module proves, at the level of fusion support, which dense scalar
pentagon/hexagon rows and summands are structural zeros.  It preserves the
Julia traversal order and exact failure messages for every row that can fail.
No numerical F/R values, Julia process, sample, cap, timeout, database, or
release identity enters this qualification.
"""

from __future__ import annotations

from functools import lru_cache
import hashlib
from pathlib import Path
from typing import Any, Iterable, Iterator, Mapping, Sequence

import jsonschema

import canonical_identity as CI


QUALIFICATION_SCHEMA = (
    "symmetry-a1-fusion-path-scheduler-qualification@v1-candidate")
LEVELS = tuple(range(5, 15))
VERIFY_SHA256 = (
    "d6cc331b90a8495826a2568ace80f012166170a8109512ff299863b4a63a6be2")

_HERE = Path(__file__).resolve().parent
REPO = _HERE.parent
VERIFY_PATH = _HERE / "jl" / "src" / "Verify.jl"
MODULE_PATH = Path(__file__).resolve()
SCHEMA_PATH = _HERE / "schemas" / (
    "symmetry_a1_fusion_path_scheduler_qualification_v1_candidate."
    "schema.json")
QUALIFICATION_PATH = _HERE / "campaigns" / (
    "symmetry_a1_fusion_path_scheduler_qualification_v1.json")
_SOURCE_BINDING_SPECS = (
    (
        "builder_and_exact_a1_fusion_rule",
        "prototype/symmetry_a1_fusion_path_scheduler_qualification.py",
        MODULE_PATH,
    ),
    (
        "strict_qualification_schema",
        "prototype/schemas/"
        "symmetry_a1_fusion_path_scheduler_qualification_v1_candidate."
        "schema.json",
        SCHEMA_PATH,
    ),
    ("dense_scalar_verifier", "prototype/jl/src/Verify.jl", VERIFY_PATH),
)

_FALSE_AUTHORITIES = (
    "production_verifier_change_authority",
    "construction_execution_authority",
    "local_validity_authority",
    "category_identity_authority",
    "category_equivalence_authority",
    "external_database_comparison_authority",
    "novelty_authority",
    "admission_authority",
    "release_authority",
    "product_authority",
)


class A1FusionPathSchedulerQualificationRejected(ValueError):
    """The candidate qualification changed its exact support boundary."""


def _reject(message: str) -> None:
    raise A1FusionPathSchedulerQualificationRejected(message)


def _sha256(raw: bytes) -> str:
    return _PRODUCTION_HASHLIB_SHA256(raw).hexdigest()


def _exact_level(level: int) -> int:
    if type(level) is not int or level < 1:
        _reject("A1 level must be one positive integer")
    return level


@lru_cache(maxsize=None)
def fusion_outputs(level: int, left: int, right: int) -> tuple[int, ...]:
    """The source-derived SU(2)_level multiplicity-free fusion support."""
    level = _exact_level(level)
    if (
            type(left) is not int or type(right) is not int or
            not 0 <= left <= level or not 0 <= right <= level):
        _reject("A1 fusion label is outside the exact level")
    return tuple(range(
        abs(left - right), min(left + right, 2 * level - left - right) + 1,
        2))


def fusion(level: int, left: int, right: int, target: int) -> bool:
    level = _exact_level(level)
    if type(target) is not int or not 0 <= target <= level:
        _reject("A1 fusion target is outside the exact level")
    return target in fusion_outputs(level, left, right)


def f_support(
        level: int, a: int, b: int, c: int, d: int, e: int, f: int
        ) -> bool:
    """Structural support of Verify.fk_closure's scalar F(a,b,c,d,e,f)."""
    return (
        fusion(level, a, b, e) and fusion(level, e, c, d) and
        fusion(level, b, c, f) and fusion(level, a, f, d)
    )


def pentagon_dense_rows(
        level: int, labels: Sequence[int] | None = None
        ) -> Iterator[tuple[int, ...]]:
    """Exact coordinate order of Verify._verify_fusion_category_loaded."""
    level = _exact_level(level)
    ordered = _labels(level, labels)
    for a in ordered:
        for b in ordered:
            for c in ordered:
                for d in ordered:
                    for e in ordered:
                        for f in ordered:
                            if not fusion(level, a, b, f):
                                continue
                            for g in ordered:
                                if not fusion(level, g, d, e):
                                    continue
                                for k in ordered:
                                    if not fusion(level, a, k, e):
                                        continue
                                    for l in ordered:
                                        if fusion(level, c, d, l):
                                            yield (a, b, c, d, e, f, g, k, l)


def pentagon_row_is_path(level: int, row: Sequence[int]) -> bool:
    a, b, c, _d, _e, f, g, k, l = row
    return fusion(level, f, c, g) and fusion(level, b, l, k)


def pentagon_lhs_support(level: int, row: Sequence[int]) -> bool:
    a, b, c, d, e, f, g, k, l = row
    return (
        f_support(level, f, c, d, e, g, l) and
        f_support(level, a, b, l, e, f, k)
    )


def pentagon_rhs_term_support(
        level: int, row: Sequence[int], h: int) -> bool:
    a, b, c, d, e, f, g, k, l = row
    return (
        f_support(level, a, b, c, g, f, h) and
        f_support(level, a, h, d, e, g, k) and
        f_support(level, b, c, d, k, h, l)
    )


def pentagon_path_h(
        level: int, row: Sequence[int], labels: Sequence[int] | None = None
        ) -> tuple[int, ...]:
    ordered = _labels(level, labels)
    if not pentagon_row_is_path(level, row):
        return ()
    a, b, c, d, _e, _f, g, k, _l = row
    return tuple(
        h for h in ordered
        if (fusion(level, b, c, h) and fusion(level, a, h, g) and
            fusion(level, h, d, k)))


def pentagon_path_rows(
        level: int, labels: Sequence[int] | None = None
        ) -> Iterator[tuple[tuple[int, ...], tuple[int, ...]]]:
    ordered = _labels(level, labels)
    for row in pentagon_dense_rows(level, ordered):
        if pentagon_row_is_path(level, row):
            yield row, pentagon_path_h(level, row, ordered)


def pentagon_failure_message(row: Sequence[int]) -> str:
    a, b, c, d, e, f, g, k, l = row
    return f"pentagon ({a},{b},{c},{d},{e},{f} | {g},{k},{l})"


def hexagon_dense_rows(
        level: int, labels: Sequence[int] | None = None
        ) -> Iterator[tuple[int, ...]]:
    """Exact coordinate order of Verify._verify_braided_after_fusion_loaded."""
    level = _exact_level(level)
    ordered = _labels(level, labels)
    for a in ordered:
        for b in ordered:
            for c in ordered:
                for d in ordered:
                    for e in ordered:
                        if not fusion(level, e, b, d):
                            continue
                        for g in ordered:
                            if fusion(level, a, g, d):
                                yield (a, b, c, d, e, g)


def hexagon_row_is_path(level: int, row: Sequence[int]) -> bool:
    a, b, c, _d, e, g = row
    return fusion(level, a, c, e) and fusion(level, c, b, g)


def hexagon_lhs_f_support(level: int, row: Sequence[int]) -> bool:
    a, b, c, d, e, g = row
    return f_support(level, a, c, b, d, e, g)


def hexagon_rhs_term_support(
        level: int, row: Sequence[int], f: int) -> bool:
    a, b, c, d, e, g = row
    return (
        f_support(level, c, a, b, d, e, f) and
        f_support(level, a, b, c, d, f, g)
    )


def hexagon_path_f(
        level: int, row: Sequence[int], labels: Sequence[int] | None = None
        ) -> tuple[int, ...]:
    ordered = _labels(level, labels)
    if not hexagon_row_is_path(level, row):
        return ()
    a, b, c, d, _e, _g = row
    return tuple(
        f for f in ordered
        if fusion(level, a, b, f) and fusion(level, f, c, d))


def hexagon_path_rows(
        level: int, labels: Sequence[int] | None = None
        ) -> Iterator[tuple[tuple[int, ...], tuple[int, ...]]]:
    ordered = _labels(level, labels)
    for row in hexagon_dense_rows(level, ordered):
        if hexagon_row_is_path(level, row):
            yield row, hexagon_path_f(level, row, ordered)


def hexagon_failure_messages(row: Sequence[int]) -> tuple[str, str]:
    a, b, c, d, e, g = row
    suffix = f"({a},{b},{c},{d},{e},{g})"
    return "hexR " + suffix, "hexRinv " + suffix


def _labels(level: int, labels: Sequence[int] | None) -> tuple[int, ...]:
    level = _exact_level(level)
    expected = set(range(level + 1))
    ordered = tuple(range(level + 1) if labels is None else labels)
    if len(ordered) != level + 1 or set(ordered) != expected:
        _reject("scheduler label order is not one permutation of the basis")
    return ordered


def _masks(level: int) -> dict[tuple[int, int], int]:
    return {
        (a, b): sum(1 << target for target in fusion_outputs(level, a, b))
        for a in range(level + 1) for b in range(level + 1)
    }


def _dense_pentagon_row_count(level: int) -> int:
    n = level + 1
    total = 0
    for a in range(n):
        ab = sum(len(fusion_outputs(level, a, b)) for b in range(n))
        for d in range(n):
            cd = sum(len(fusion_outputs(level, c, d)) for c in range(n))
            for e in range(n):
                ge = sum(fusion(level, g, d, e) for g in range(n))
                ke = sum(fusion(level, a, k, e) for k in range(n))
                total += ab * cd * ge * ke
    return total


def scheduler_counts(level: int) -> dict[str, int]:
    """Exact counts without materializing dense row or summand universes."""
    level = _exact_level(level)
    n = level + 1
    masks = _masks(level)
    dense_pentagon_rows = _dense_pentagon_row_count(level)
    path_pentagon_rows = 0
    path_pentagon_terms = 0
    for a in range(n):
        for b in range(n):
            mask_ab = masks[(a, b)]
            for c in range(n):
                mask_bc = masks[(b, c)]
                for d in range(n):
                    mask_cd = masks[(c, d)]
                    for g in range(n):
                        f_count = (mask_ab & masks[(c, g)]).bit_count()
                        if not f_count:
                            continue
                        mask_ag = masks[(a, g)]
                        for k in range(n):
                            e_count = (
                                masks[(g, d)] & masks[(a, k)]).bit_count()
                            if not e_count:
                                continue
                            l_count = (
                                mask_cd & masks[(b, k)]).bit_count()
                            if not l_count:
                                continue
                            base = f_count * e_count * l_count
                            path_pentagon_rows += base
                            h_count = (
                                mask_bc & mask_ag & masks[(d, k)]).bit_count()
                            path_pentagon_terms += base * h_count

    dense_hexagon_rows = n * sum(
        sum(
            fusion(level, e, b, d)
            for e in range(n) for b in range(n)) ** 2
        for d in range(n))
    path_hexagon_rows = 0
    path_hexagon_terms = 0
    for a in range(n):
        for b in range(n):
            mask_ab = masks[(a, b)]
            for c in range(n):
                mask_cb = masks[(c, b)]
                for d in range(n):
                    e_count = (masks[(a, c)] & masks[(b, d)]).bit_count()
                    g_count = (mask_cb & masks[(a, d)]).bit_count()
                    base = e_count * g_count
                    path_hexagon_rows += base
                    path_hexagon_terms += (
                        base * (mask_ab & masks[(c, d)]).bit_count())
    return {
        "dense_pentagon_row_count": dense_pentagon_rows,
        "dense_pentagon_h_slot_count": dense_pentagon_rows * n,
        "path_pentagon_row_count": path_pentagon_rows,
        "path_pentagon_nonzero_h_term_count": path_pentagon_terms,
        "dense_hexagon_row_count": dense_hexagon_rows,
        "dense_hexagon_f_slot_count": dense_hexagon_rows * n,
        "path_hexagon_row_count": path_hexagon_rows,
        "path_hexagon_nonzero_f_term_count": path_hexagon_terms,
        "both_hexagon_predicate_count": 2 * path_hexagon_rows,
    }


def _aggregate(rows: Iterable[Mapping[str, int]]) -> dict[str, int]:
    total: dict[str, int] = {}
    for row in rows:
        for key, value in row.items():
            total[key] = total.get(key, 0) + value
    return total


def _source_bindings() -> list[dict[str, Any]]:
    bindings = []
    for role, relative_path, path in _PRODUCTION_SOURCE_BINDING_SPECS:
        raw = _PRODUCTION_PATH_READ_BYTES(path)
        digest = _PRODUCTION_SHA256(raw)
        if role == "dense_scalar_verifier" and digest != _PRODUCTION_VERIFY_SHA256:
            _reject("Verify.jl differs from the exact audited source")
        bindings.append({
            "role": role,
            "relative_path": relative_path,
            "byte_count": len(raw),
            "sha256": digest,
        })
    return bindings


def _build_qualification_core() -> dict[str, Any]:
    source_bindings = _PRODUCTION_SOURCE_BINDINGS()
    if source_bindings[-1]["sha256"] != _PRODUCTION_VERIFY_SHA256:
        _reject("Verify.jl differs from the exact audited source")
    rows = [
        {"level": level, **_PRODUCTION_SCHEDULER_COUNTS(level)}
        for level in _PRODUCTION_LEVELS
    ]
    body = {
        "source_bindings": source_bindings,
        "levels": list(_PRODUCTION_LEVELS),
        "scope": {
            "scalar_multiplicity_free_only": True,
            "pentagon_function": "_verify_fusion_category_loaded",
            "hexagon_function": "_verify_braided_after_fusion_loaded",
            "hexagon_requires_prior_braided_commutativity": True,
            "matrix_multiplicity_lane_qualified": False,
        },
        "scheduler": {
            "pentagon_added_outer_constraints": [
                "N(f,c,g)", "N(b,l,k)"],
            "pentagon_h_constraints": [
                "N(b,c,h)", "N(a,h,g)", "N(h,d,k)"],
            "hexagon_added_outer_constraints": [
                "N(a,c,e)", "N(c,b,g)"],
            "hexagon_f_constraints": ["N(a,b,f)", "N(f,c,d)"],
            "preserves_dense_label_traversal_order": True,
            "preserves_first_failure_coordinate_and_message": True,
            "dropped_outer_rows_are_structural_zero_equalities": True,
            "dropped_summands_are_structural_zero_terms": True,
        },
        "counts": rows,
        "aggregate": _PRODUCTION_AGGREGATE(
            {key: value for key, value in row.items() if key != "level"}
            for row in rows),
        "qualification": {
            "exact_support_rewrite_qualified": True,
            "synthetic_differential_only": True,
            "julia_or_real_execution_performed": False,
            "production_verifier_modified": False,
            "sample_or_cap_used": False,
            "timeout_used": False,
            "may_mint_scientific_capability": False,
        },
        "authority_boundaries": {
            field: False for field in _PRODUCTION_FALSE_AUTHORITIES
        },
    }
    return {
        "schema": _PRODUCTION_QUALIFICATION_SCHEMA,
        "qualification_id": (
            "symmetry-a1-fusion-path-scheduler-qualification-sha256:" +
            _PRODUCTION_SHA256(
                b"autoTQFT\0symmetry-a1-fusion-path-scheduler@v1\0" +
                _PRODUCTION_CANONICAL_BYTES(body))),
        "body": body,
    }


def _load_qualification_core(
        path: str | Path = QUALIFICATION_PATH) -> dict[str, Any]:
    schema = _PRODUCTION_LOADS_EXACT_JSON(
        _PRODUCTION_PATH_READ_TEXT(
            _PRODUCTION_SCHEMA_PATH, encoding="utf-8"))
    try:
        _PRODUCTION_JSONSCHEMA_VALIDATOR.check_schema(schema)
    except jsonschema.SchemaError as exc:
        raise A1FusionPathSchedulerQualificationRejected(
            "scheduler qualification schema is invalid") from exc
    raw = _PRODUCTION_PATH_READ_BYTES(Path(path))
    try:
        document = _PRODUCTION_LOADS_EXACT_JSON(raw.decode("utf-8"))
    except (UnicodeError, TypeError, ValueError) as exc:
        raise A1FusionPathSchedulerQualificationRejected(
            "scheduler qualification JSON is malformed") from exc
    if raw != _PRODUCTION_CANONICAL_BYTES(document) + b"\n":
        _reject("scheduler qualification JSON is not canonical")
    try:
        _PRODUCTION_JSONSCHEMA_VALIDATOR(schema).validate(document)
    except jsonschema.ValidationError as exc:
        raise A1FusionPathSchedulerQualificationRejected(
            "scheduler qualification fails its strict schema") from exc
    expected = _PRODUCTION_BUILD_CORE()
    if document != expected:
        _reject("scheduler qualification differs from its exact derivation")
    return document


_PRODUCTION_HASHLIB_SHA256 = hashlib.sha256
_PRODUCTION_CANONICAL_BYTES = CI.canonical_bytes
_PRODUCTION_LOADS_EXACT_JSON = CI.loads_exact_json
_PRODUCTION_JSONSCHEMA_VALIDATOR = jsonschema.Draft202012Validator
_PRODUCTION_PATH_READ_BYTES = Path.read_bytes
_PRODUCTION_PATH_READ_TEXT = Path.read_text

_PRODUCTION_REJECT = _reject
_PRODUCTION_SHA256 = _sha256
_PRODUCTION_EXACT_LEVEL = _exact_level
_PRODUCTION_FUSION_OUTPUTS = fusion_outputs
_PRODUCTION_FUSION = fusion
_PRODUCTION_F_SUPPORT = f_support
_PRODUCTION_PENTAGON_DENSE_ROWS = pentagon_dense_rows
_PRODUCTION_PENTAGON_ROW_IS_PATH = pentagon_row_is_path
_PRODUCTION_PENTAGON_LHS_SUPPORT = pentagon_lhs_support
_PRODUCTION_PENTAGON_RHS_TERM_SUPPORT = pentagon_rhs_term_support
_PRODUCTION_PENTAGON_PATH_H = pentagon_path_h
_PRODUCTION_PENTAGON_PATH_ROWS = pentagon_path_rows
_PRODUCTION_PENTAGON_FAILURE_MESSAGE = pentagon_failure_message
_PRODUCTION_HEXAGON_DENSE_ROWS = hexagon_dense_rows
_PRODUCTION_HEXAGON_ROW_IS_PATH = hexagon_row_is_path
_PRODUCTION_HEXAGON_LHS_F_SUPPORT = hexagon_lhs_f_support
_PRODUCTION_HEXAGON_RHS_TERM_SUPPORT = hexagon_rhs_term_support
_PRODUCTION_HEXAGON_PATH_F = hexagon_path_f
_PRODUCTION_HEXAGON_PATH_ROWS = hexagon_path_rows
_PRODUCTION_HEXAGON_FAILURE_MESSAGES = hexagon_failure_messages
_PRODUCTION_LABELS = _labels
_PRODUCTION_MASKS = _masks
_PRODUCTION_DENSE_PENTAGON_ROW_COUNT = _dense_pentagon_row_count
_PRODUCTION_SCHEDULER_COUNTS = scheduler_counts
_PRODUCTION_AGGREGATE = _aggregate
_PRODUCTION_SOURCE_BINDINGS = _source_bindings
_PRODUCTION_BUILD_CORE = _build_qualification_core
_PRODUCTION_LOAD_CORE = _load_qualification_core

_PRODUCTION_QUALIFICATION_SCHEMA = QUALIFICATION_SCHEMA
_PRODUCTION_LEVELS = LEVELS
_PRODUCTION_VERIFY_SHA256 = VERIFY_SHA256
_PRODUCTION_REPOSITORY = REPO
_PRODUCTION_VERIFY_PATH = VERIFY_PATH
_PRODUCTION_MODULE_PATH = MODULE_PATH
_PRODUCTION_SCHEMA_PATH = SCHEMA_PATH
_PRODUCTION_QUALIFICATION_PATH = QUALIFICATION_PATH
_PRODUCTION_SOURCE_BINDING_SPECS = _SOURCE_BINDING_SPECS
_PRODUCTION_FALSE_AUTHORITIES = _FALSE_AUTHORITIES

_LOCAL_CALLPOINT_PAIRS = (
    ("_reject", "_PRODUCTION_REJECT"),
    ("_sha256", "_PRODUCTION_SHA256"),
    ("_exact_level", "_PRODUCTION_EXACT_LEVEL"),
    ("fusion_outputs", "_PRODUCTION_FUSION_OUTPUTS"),
    ("fusion", "_PRODUCTION_FUSION"),
    ("f_support", "_PRODUCTION_F_SUPPORT"),
    ("pentagon_dense_rows", "_PRODUCTION_PENTAGON_DENSE_ROWS"),
    ("pentagon_row_is_path", "_PRODUCTION_PENTAGON_ROW_IS_PATH"),
    ("pentagon_lhs_support", "_PRODUCTION_PENTAGON_LHS_SUPPORT"),
    ("pentagon_rhs_term_support", "_PRODUCTION_PENTAGON_RHS_TERM_SUPPORT"),
    ("pentagon_path_h", "_PRODUCTION_PENTAGON_PATH_H"),
    ("pentagon_path_rows", "_PRODUCTION_PENTAGON_PATH_ROWS"),
    ("pentagon_failure_message", "_PRODUCTION_PENTAGON_FAILURE_MESSAGE"),
    ("hexagon_dense_rows", "_PRODUCTION_HEXAGON_DENSE_ROWS"),
    ("hexagon_row_is_path", "_PRODUCTION_HEXAGON_ROW_IS_PATH"),
    ("hexagon_lhs_f_support", "_PRODUCTION_HEXAGON_LHS_F_SUPPORT"),
    ("hexagon_rhs_term_support", "_PRODUCTION_HEXAGON_RHS_TERM_SUPPORT"),
    ("hexagon_path_f", "_PRODUCTION_HEXAGON_PATH_F"),
    ("hexagon_path_rows", "_PRODUCTION_HEXAGON_PATH_ROWS"),
    ("hexagon_failure_messages", "_PRODUCTION_HEXAGON_FAILURE_MESSAGES"),
    ("_labels", "_PRODUCTION_LABELS"),
    ("_masks", "_PRODUCTION_MASKS"),
    ("_dense_pentagon_row_count",
     "_PRODUCTION_DENSE_PENTAGON_ROW_COUNT"),
    ("scheduler_counts", "_PRODUCTION_SCHEDULER_COUNTS"),
    ("_aggregate", "_PRODUCTION_AGGREGATE"),
    ("_source_bindings", "_PRODUCTION_SOURCE_BINDINGS"),
    ("_build_qualification_core", "_PRODUCTION_BUILD_CORE"),
    ("_load_qualification_core", "_PRODUCTION_LOAD_CORE"),
)


def _make_public_guard():
    frozen_locals = tuple(
        (direct, alias, globals()[direct], globals()[alias])
        for direct, alias in _LOCAL_CALLPOINT_PAIRS)
    frozen_externals = (
        (hashlib, "sha256", hashlib.sha256,
         "_PRODUCTION_HASHLIB_SHA256", _PRODUCTION_HASHLIB_SHA256),
        (CI, "canonical_bytes", CI.canonical_bytes,
         "_PRODUCTION_CANONICAL_BYTES", _PRODUCTION_CANONICAL_BYTES),
        (CI, "loads_exact_json", CI.loads_exact_json,
         "_PRODUCTION_LOADS_EXACT_JSON", _PRODUCTION_LOADS_EXACT_JSON),
        (jsonschema, "Draft202012Validator", jsonschema.Draft202012Validator,
         "_PRODUCTION_JSONSCHEMA_VALIDATOR",
         _PRODUCTION_JSONSCHEMA_VALIDATOR),
        (Path, "read_bytes", Path.read_bytes,
         "_PRODUCTION_PATH_READ_BYTES", _PRODUCTION_PATH_READ_BYTES),
        (Path, "read_text", Path.read_text,
         "_PRODUCTION_PATH_READ_TEXT", _PRODUCTION_PATH_READ_TEXT),
    )
    frozen_protocol = (
        QUALIFICATION_SCHEMA, tuple(LEVELS), VERIFY_SHA256, Path,
        REPO, VERIFY_PATH, MODULE_PATH, SCHEMA_PATH, QUALIFICATION_PATH,
        tuple(_SOURCE_BINDING_SPECS), tuple(_FALSE_AUTHORITIES),
        _PRODUCTION_QUALIFICATION_SCHEMA, tuple(_PRODUCTION_LEVELS),
        _PRODUCTION_VERIFY_SHA256, _PRODUCTION_REPOSITORY,
        _PRODUCTION_VERIFY_PATH, _PRODUCTION_MODULE_PATH,
        _PRODUCTION_SCHEMA_PATH, _PRODUCTION_QUALIFICATION_PATH,
        tuple(_PRODUCTION_SOURCE_BINDING_SPECS),
        tuple(_PRODUCTION_FALSE_AUTHORITIES),
    )
    frozen_reject = _reject
    frozen_read_bytes = Path.read_bytes
    frozen_hashlib_sha256 = hashlib.sha256
    frozen_source_fingerprints = tuple(
        (
            path,
            len(raw := frozen_read_bytes(path)),
            frozen_hashlib_sha256(raw).hexdigest(),
        )
        for _role, _relative_path, path in _SOURCE_BINDING_SPECS)

    def guard() -> None:
        for direct, alias, expected_direct, expected_alias in frozen_locals:
            if (
                    globals().get(direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject("scheduler qualification callpoint changed")
        for owner, direct, expected_direct, alias, expected_alias in (
                frozen_externals):
            if (
                    getattr(owner, direct) is not expected_direct or
                    globals().get(alias) is not expected_alias or
                    expected_direct is not expected_alias):
                frozen_reject(
                    "scheduler qualification external callpoint changed")
        for path, byte_count, digest in frozen_source_fingerprints:
            raw = frozen_read_bytes(path)
            if (
                    len(raw) != byte_count or
                    frozen_hashlib_sha256(raw).hexdigest() != digest):
                frozen_reject(
                    "scheduler qualification bound source bytes changed")
        current_protocol = (
            QUALIFICATION_SCHEMA, tuple(LEVELS), VERIFY_SHA256, Path,
            REPO, VERIFY_PATH, MODULE_PATH, SCHEMA_PATH, QUALIFICATION_PATH,
            tuple(_SOURCE_BINDING_SPECS), tuple(_FALSE_AUTHORITIES),
            _PRODUCTION_QUALIFICATION_SCHEMA, tuple(_PRODUCTION_LEVELS),
            _PRODUCTION_VERIFY_SHA256, _PRODUCTION_REPOSITORY,
            _PRODUCTION_VERIFY_PATH, _PRODUCTION_MODULE_PATH,
            _PRODUCTION_SCHEMA_PATH, _PRODUCTION_QUALIFICATION_PATH,
            tuple(_PRODUCTION_SOURCE_BINDING_SPECS),
            tuple(_PRODUCTION_FALSE_AUTHORITIES),
        )
        if current_protocol != frozen_protocol:
            frozen_reject("scheduler qualification protocol changed")

    return guard


_PUBLIC_GUARD = _make_public_guard()
_PRODUCTION_PUBLIC_GUARD = _PUBLIC_GUARD


def _bind_public_routes(
        guard, build_core, load_core, qualification_path, reject):
    routes: dict[str, Any] = {}

    def require_routes() -> None:
        if (
                globals().get("_PUBLIC_GUARD") is not guard or
                globals().get("_PRODUCTION_PUBLIC_GUARD") is not guard or
                globals().get("build_qualification") is not routes["build"] or
                globals().get("load_qualification") is not routes["load"] or
                globals().get("_PRODUCTION_BUILD_QUALIFICATION") is not
                    routes["build"] or
                globals().get("_PRODUCTION_LOAD_QUALIFICATION") is not
                    routes["load"]):
            reject("scheduler qualification public route changed")
        guard()

    def guarded_build_qualification() -> dict[str, Any]:
        require_routes()
        return build_core()

    def guarded_load_qualification(
            path: str | Path = qualification_path) -> dict[str, Any]:
        require_routes()
        return load_core(path)

    routes["build"] = guarded_build_qualification
    routes["load"] = guarded_load_qualification
    return guarded_build_qualification, guarded_load_qualification


build_qualification, load_qualification = _bind_public_routes(
    _PUBLIC_GUARD, _PRODUCTION_BUILD_CORE, _PRODUCTION_LOAD_CORE,
    _PRODUCTION_QUALIFICATION_PATH, _PRODUCTION_REJECT)
del _bind_public_routes
_PRODUCTION_BUILD_QUALIFICATION = build_qualification
_PRODUCTION_LOAD_QUALIFICATION = load_qualification


if __name__ == "__main__":
    qualification = load_qualification()
    print(qualification["qualification_id"])
