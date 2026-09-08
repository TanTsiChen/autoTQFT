#!/usr/bin/env python3
"""Exact proposal-only braided Tambara--Yamagami elementary-2 constructors.

The finite stratum contains every normal-form parameter over
``V4 = (Z/2)^2``: four nondegenerate symmetric sign bicharacters, both
Tambara--Yamagami square-root signs, four generator quadratic-refinement
signs, and both final braiding signs.  The resulting 64 points materialize
complete multiplicity-free scalar ``N/F/R`` presentations.

This is a symmetry proposal family, not a validity or family-equivalence
claim.  Formula identities are checked locally, while the ordinary exact
category verifier remains the owner of pentagon and hexagon verdicts.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
import functools
import hashlib
from pathlib import Path
from types import MappingProxyType
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.verification import scalar_spec as SPEC


PARAMETER_SCHEMA = "symmetry-braided-ty-v4-parameter@v1-candidate"
STRATUM_SCHEMA = "symmetry-braided-ty-v4-stratum@v1-candidate"
RULESET_SCHEMA = "symmetry-braided-ty-v4-ruleset@v1-candidate"
CONSTRUCTION_SCHEMA = "symmetry-braided-ty-v4-construction@v1-candidate"
FAMILY = "braided-tambara-yamagami-v4-normal-basis@v1"
CONSTRUCTOR_ROUTE = "braided-ty-v4-normal-basis-constructor@v1"

_PARAMETER_PREFIX = "symmetry-braided-ty-v4-parameter-sha256-"
_STRATUM_PREFIX = "symmetry-braided-ty-v4-stratum-sha256-"
_RULESET_PREFIX = "symmetry-braided-ty-v4-ruleset-sha256-"
_CONSTRUCTION_PREFIX = "symmetry-braided-ty-v4-construction-sha256-"
_DOMAIN = b"autoTQFT\0symmetry-braided-ty-v4@v1\0"
_PROTOTYPE = Path(__file__).resolve().parents[2]
_ROOT = _PROTOTYPE.parent
_SCHEMA_PATH = (
    _PROTOTYPE / "schemas" /
    "symmetry_braided_tambara_yamagami_v4_parameter_v1_candidate.schema.json")
_IMPLEMENTATION_FILES = (
    "prototype/autotqft/search/braided_ty.py",
    "prototype/schemas/"
    "symmetry_braided_tambara_yamagami_v4_parameter_v1_candidate.schema.json",
    "prototype/autotqft/verification/scalar_spec.py",
    "prototype/schemas/spec_v3.schema.json",
    "prototype/autotqft/evidence/exact_json.py",
    "prototype/autotqft/evidence/reference.py",
)
_GROUP = ("0", "e1", "e2", "e12")
_LABELS = _GROUP + ("m",)
_BITS = {
    "0": (0, 0),
    "e1": (1, 0),
    "e2": (0, 1),
    "e12": (1, 1),
}
_LABEL_BY_BITS = {bits: label for label, bits in _BITS.items()}
_ONE = {"rat": [1, 1]}
_MINUS_ONE = {"rat": [-1, 1]}
_I = {
    "coeffs": [1, 0, 1],
    "root_order": "real_imag_lex_exact@v1",
    "root_index": 2,
}
_MINUS_I = {**_I, "root_index": 1}
_ZETA8_ROOT_INDEX = {5: 1, 3: 2, 7: 3, 1: 4}
_ZETA16_ROOT_INDEX = {9: 1, 7: 2, 11: 3, 5: 4, 13: 5, 3: 6, 15: 7, 1: 8}
_FALSE_AUTHORITIES = MappingProxyType({
    "scientific_authority": False,
    "constructor_validity_authority": False,
    "family_exhaustion_authority": False,
    "category_validity_authority": False,
    "category_identity_authority": False,
    "equivalence_authority": False,
    "novelty_authority": False,
    "admission_authority": False,
    "release_authority": False,
    "writer_authority": False,
    "product_authority": False,
})


class BraidedTYRejected(ValueError):
    """An elementary-2 braided-TY parameter or construction changed."""


BraidedTYV4Rejected = BraidedTYRejected


def _reject(message: str) -> None:
    raise BraidedTYRejected(message)


@dataclass(frozen=True)
class _TYGeometry:
    """Finite data that varies with the elementary-2 group dimension."""

    name: str
    dimension: int
    group: tuple[str, ...]
    bits: dict[str, tuple[int, ...]]
    generator_labels: tuple[str, ...]
    ring: str
    cat_prefix: str
    root_modulus: int
    coordinate_counts: tuple[int, int, int]

    @property
    def labels(self) -> tuple[str, ...]:
        return self.group + ("m",)

    @property
    def label_by_bits(self) -> dict[tuple[int, ...], str]:
        return {bits: label for label, bits in self.bits.items()}


_V4_GEOMETRY = _TYGeometry(
    name="V4", dimension=2, group=_GROUP, bits=_BITS,
    generator_labels=("e1", "e2"),
    ring="tambara-yamagami-v4-fusion-ring",
    cat_prefix="braided-ty-v4", root_modulus=8,
    coordinate_counts=(28, 106, 19))
_E3_GROUP = ("0", "e1", "e2", "e3", "e12", "e13", "e23", "e123")
_E3_BITS = {
    "0": (0, 0, 0),
    "e1": (1, 0, 0),
    "e2": (0, 1, 0),
    "e3": (0, 0, 1),
    "e12": (1, 1, 0),
    "e13": (1, 0, 1),
    "e23": (0, 1, 1),
    "e123": (1, 1, 1),
}
_E3_GEOMETRY = _TYGeometry(
    name="E3", dimension=3, group=_E3_GROUP, bits=_E3_BITS,
    generator_labels=("e1", "e2", "e3"),
    ring="tambara-yamagami-e3-fusion-ring",
    cat_prefix="braided-ty-e3", root_modulus=16,
    coordinate_counts=(88, 722, 71))


def _copy_exact(value: object):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise BraidedTYV4Rejected(
            "braided TY V4 value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _content_id(prefix: str, kind: str, body: object) -> str:
    return prefix + _sha256(
        _DOMAIN + kind.encode("ascii") + b"\0" + CI.canonical_bytes(body))


def _reference(document: dict[str, Any], id_field: str, schema: str):
    raw = CI.canonical_bytes(document)
    return REFERENCE.build(document[id_field], schema, raw), raw


def _matrix_code_for(geometry: _TYGeometry, matrix: object) -> str:
    if (
            type(matrix) is not list or len(matrix) != geometry.dimension or
            any(type(row) is not list or len(row) != geometry.dimension
                for row in matrix) or
            any(type(value) is not int or value not in (0, 1)
                for row in matrix for value in row)):
        _reject(
            "TY bicharacter matrix must be one exact square bit array of "
            "the configured dimension")
    return "".join(str(value) for row in matrix for value in row)


def _matrix_code(matrix: object) -> str:
    return _matrix_code_for(_V4_GEOMETRY, matrix)


def _rank_mod2(matrix: list[list[int]]) -> int:
    rows = [sum(value << column for column, value in enumerate(row))
            for row in matrix]
    rank = 0
    for column in range(len(matrix)):
        pivot = next(
            (index for index in range(rank, len(rows))
             if (rows[index] >> column) & 1), None)
        if pivot is None:
            continue
        rows[rank], rows[pivot] = rows[pivot], rows[rank]
        rows = [
            row ^ rows[rank] if index != rank and (row >> column) & 1 else row
            for index, row in enumerate(rows)]
        rank += 1
    return rank


def _symmetric_nonsingular_for(
        geometry: _TYGeometry, matrix: list[list[int]]) -> bool:
    if any(matrix[row][column] != matrix[column][row]
           for row in range(geometry.dimension)
           for column in range(geometry.dimension)):
        return False
    return _rank_mod2(matrix) == geometry.dimension


def _symmetric_nonsingular(matrix: list[list[int]]) -> bool:
    return _symmetric_nonsingular_for(_V4_GEOMETRY, matrix)


def _parameter_points_for(geometry: _TYGeometry) -> list[dict[str, Any]]:
    matrices = []
    width = geometry.dimension * geometry.dimension
    for value in range(1 << width):
        code = format(value, "0%db" % width)
        matrix = [
            list(map(int, code[start:start + geometry.dimension]))
            for start in range(0, width, geometry.dimension)]
        if _symmetric_nonsingular_for(geometry, matrix):
            matrices.append((code, matrix))
    expected_matrix_count = {2: 4, 3: 28}[geometry.dimension]
    if len(matrices) != expected_matrix_count:
        _reject("elementary-2 symmetric bicharacter denominator changed")
    points = []
    for code, matrix in matrices:
        for tau_sign in (-1, 1):
            for delta_code in range(1 << geometry.dimension):
                deltas = [
                    1 if (delta_code >> shift) & 1 else -1
                    for shift in reversed(range(geometry.dimension))]
                for epsilon_sign in (-1, 1):
                    points.append({
                        "ordinal": len(points) + 1,
                        "matrix_code": code,
                        "matrix": _copy_exact(matrix),
                        "tau_sign": tau_sign,
                        "generator_delta_signs": deltas,
                        "epsilon_sign": epsilon_sign,
                    })
    expected_count = expected_matrix_count * 2 * (
        1 << geometry.dimension) * 2
    if len(points) != expected_count:
        _reject("braided TY elementary-2 parameter denominator changed")
    return points


# scientific-ref:Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
def _parameter_points() -> list[dict[str, Any]]:
    points = _parameter_points_for(_V4_GEOMETRY)
    if sorted({point["matrix_code"] for point in points}) != [
            "0110", "0111", "1001", "1110"]:
        _reject("V4 symmetric bicharacter denominator changed")
    if len(points) != 64:
        _reject("braided TY V4 parameter denominator changed")
    return points


def _stratum_body() -> dict[str, Any]:
    return V4._stratum_body()


def stratum_document() -> dict[str, Any]:
    return V4.stratum_document()


def validate_stratum(document: object) -> dict[str, Any]:
    return V4.validate_stratum(document)


def _ruleset_body() -> dict[str, Any]:
    return V4._ruleset_body()


def ruleset_document() -> dict[str, Any]:
    return V4.ruleset_document()


def validate_ruleset(document: object) -> dict[str, Any]:
    return V4.validate_ruleset(document)


@functools.lru_cache(maxsize=1)
def _parameter_validator():
    return _validator_for_schema_path(str(_SCHEMA_PATH))


def build_parameter(
        matrix: object, tau_sign: int, generator_delta_signs: object,
        epsilon_sign: int) -> dict[str, Any]:
    return V4.build_parameter(
        matrix, tau_sign, generator_delta_signs, epsilon_sign)


def validate_parameter(document: object) -> dict[str, Any]:
    return V4.validate_parameter(document)


def _add_for(geometry: _TYGeometry, left: str, right: str) -> str:
    return geometry.label_by_bits[tuple(
        a ^ b for a, b in zip(geometry.bits[left], geometry.bits[right]))]


def _add(left: str, right: str) -> str:
    return _add_for(_V4_GEOMETRY, left, right)


def _fusion_for(
        geometry: _TYGeometry, left: str, right: str) -> tuple[str, ...]:
    if left != "m" and right != "m":
        return (_add_for(geometry, left, right),)
    if left == right == "m":
        return geometry.group
    return ("m",)


def _fusion(left: str, right: str) -> tuple[str, ...]:
    return _fusion_for(_V4_GEOMETRY, left, right)


def _chi_bit_for(
        geometry: _TYGeometry, matrix: list[list[int]],
        left: str, right: str) -> int:
    a = geometry.bits[left]
    b = geometry.bits[right]
    return sum(
        a[row] * matrix[row][column] * b[column]
        for row in range(geometry.dimension)
        for column in range(geometry.dimension)) % 2


def _chi_bit(matrix: list[list[int]], left: str, right: str) -> int:
    return _chi_bit_for(_V4_GEOMETRY, matrix, left, right)


def _zeta8(exponent: int) -> dict[str, Any]:
    selected = exponent % 8
    if selected == 0:
        return _copy_exact(_ONE)
    if selected == 4:
        return _copy_exact(_MINUS_ONE)
    if selected == 2:
        return _copy_exact(_I)
    if selected == 6:
        return _copy_exact(_MINUS_I)
    return {
        "coeffs": [1, 0, 0, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": _ZETA8_ROOT_INDEX[selected],
    }


def _root_of_unity(exponent: int, modulus: int) -> dict[str, Any]:
    if modulus == 8:
        return _zeta8(exponent)
    if modulus != 16:
        _reject("TY root-of-unity modulus is unsupported")
    selected = exponent % 16
    if selected % 2 == 0:
        return _zeta8(selected // 2)
    return {
        "coeffs": [1, 0, 0, 0, 0, 0, 0, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": _ZETA16_ROOT_INDEX[selected],
    }


def _sigma1_exponents_for(
        geometry: _TYGeometry,
        parameter: dict[str, Any]) -> dict[str, int]:
    body = parameter["body"]
    matrix = body["matrix"]
    generator_exponents = [
        2 * _chi_bit_for(geometry, matrix, generator, generator) +
        (4 if delta == -1 else 0)
        for generator, delta in zip(
            geometry.generator_labels, body["generator_delta_signs"])]
    result = {"0": 0}
    for label in geometry.group[1:]:
        bits = geometry.bits[label]
        result[label] = (
            sum(bits[index] * generator_exponents[index]
                for index in range(geometry.dimension)) +
            4 * sum(
                bits[left] * bits[right] * matrix[left][right]
                for left in range(geometry.dimension)
                for right in range(left + 1, geometry.dimension))) % 8
    return result


def _sigma1_exponents(parameter: dict[str, Any]) -> dict[str, int]:
    return _sigma1_exponents_for(_V4_GEOMETRY, parameter)


def _gaussian_sum_exponent_for(
        geometry: _TYGeometry, exponents: list[int]) -> int:
    coordinates = {
        0: (1, 0), 2: (0, 1), 4: (-1, 0), 6: (0, -1)}
    if any(exponent % 2 for exponent in exponents):
        _reject("TY quadratic Gauss sum left the Gaussian integers")
    real = sum(coordinates[exponent % 8][0] for exponent in exponents)
    imaginary = sum(coordinates[exponent % 8][1] for exponent in exponents)
    try:
        exponent = {
            (2, 0): 0, (2, 2): 1, (0, 2): 2, (-2, 2): 3,
            (-2, 0): 4, (-2, -2): 5, (0, -2): 6, (2, -2): 7,
        }[(real, imaginary)]
    except KeyError as exc:
        raise BraidedTYV4Rejected(
            "nondegenerate TY quadratic Gauss sum changed magnitude") from exc
    if real * real + imaginary * imaginary != len(geometry.group):
        _reject("nondegenerate TY quadratic Gauss sum changed magnitude")
    return exponent


def _gaussian_sum_exponent(exponents: list[int]) -> int:
    return _gaussian_sum_exponent_for(_V4_GEOMETRY, exponents)


def _sigma3_exponents_for(
        geometry: _TYGeometry, parameter: dict[str, Any],
        sigma1: dict[str, int]) -> dict[str, int]:
    body = parameter["body"]
    matrix = body["matrix"]
    gauss = _gaussian_sum_exponent_for(
        geometry, [sigma1[label] for label in geometry.group])
    tau_gauss = (gauss + (4 if body["tau_sign"] == -1 else 0)) % 8
    if geometry.root_modulus == 8:
        if tau_gauss % 2:
            _reject(
                "TY tau-weighted Gauss sum is not an even eighth-root exponent")
        sigma3_zero = tau_gauss // 2
    else:
        sigma3_zero = tau_gauss
    if body["epsilon_sign"] == -1:
        sigma3_zero += geometry.root_modulus // 2
    sigma3_zero %= geometry.root_modulus
    scale = geometry.root_modulus // 8
    return {
        label: (
            sigma3_zero + scale * sigma1[label] +
            (geometry.root_modulus // 2) *
                _chi_bit_for(geometry, matrix, label, label)
        ) % geometry.root_modulus
        for label in geometry.group
    }


def _sigma3_exponents(
        parameter: dict[str, Any], sigma1: dict[str, int]) -> dict[str, int]:
    return _sigma3_exponents_for(_V4_GEOMETRY, parameter, sigma1)


def _sign_value(bit: int, numerator: int = 1, denominator: int = 1):
    return {"rat": [(-1 if bit else 1) * numerator, denominator]}


def _inverse_sqrt_value(order: int, sign_bit: int, tau_sign: int):
    sign = (-1 if sign_bit else 1) * tau_sign
    if order == 4:
        return {"rat": [sign, 2]}
    if order == 8:
        return {
            "coeffs": [-1, 0, 8],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": 2 if sign == 1 else 1,
        }
    _reject("TY inverse-square-root exact value is unsupported")


# scientific-ref:Turaev_Vainerman_TY_associator@arxiv_1009_1798v2
def _f_value_for(geometry, parameter, a, b, c, d, e, f):
    matrix = parameter["body"]["matrix"]
    group_pattern = (a != "m", b != "m", c != "m")
    if group_pattern in {
            (True, True, True), (True, True, False),
            (False, True, True), (True, False, False),
            (False, False, True)}:
        return _copy_exact(_ONE)
    if group_pattern == (True, False, True):
        return _sign_value(_chi_bit_for(geometry, matrix, a, c))
    if group_pattern == (False, True, False):
        return _sign_value(_chi_bit_for(geometry, matrix, b, d))
    if group_pattern == (False, False, False):
        return _inverse_sqrt_value(
            len(geometry.group), _chi_bit_for(geometry, matrix, e, f),
            parameter["body"]["tau_sign"])
    _reject("TY associator formula received an unknown object pattern")


def _f_value(parameter, a, b, c, d, e, f):
    return _f_value_for(_V4_GEOMETRY, parameter, a, b, c, d, e, f)


# scientific-ref:Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
def _r_value_for(geometry, parameter, sigma1, sigma3, a, b, c):
    matrix = parameter["body"]["matrix"]
    if a != "m" and b != "m":
        return _sign_value(_chi_bit_for(geometry, matrix, a, b))
    if a != "m":
        return _zeta8(sigma1[a])
    if b != "m":
        return _zeta8(sigma1[b])
    return _root_of_unity(sigma3[c], geometry.root_modulus)


def _r_value(parameter, sigma1, sigma3, a, b, c):
    return _r_value_for(
        _V4_GEOMETRY, parameter, sigma1, sigma3, a, b, c)


def _constructed_spec_for(
        geometry: _TYGeometry,
        parameter: dict[str, Any]) -> dict[str, Any]:
    body = parameter["body"]
    sigma1 = _sigma1_exponents_for(geometry, parameter)
    sigma3 = _sigma3_exponents_for(geometry, parameter, sigma1)
    fusion = [
        [left, right, output, 1]
        for left in geometry.labels for right in geometry.labels
        for output in _fusion_for(geometry, left, right)]
    nonunit = geometry.labels[1:]
    f_table = {}
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                for e in _fusion_for(geometry, a, b):
                    for d in _fusion_for(geometry, e, c):
                        for f in _fusion_for(geometry, b, c):
                            if d not in _fusion_for(geometry, a, f):
                                continue
                            key = "|".join((a, b, c, d, e, f))
                            f_table[key] = _f_value_for(
                                geometry, parameter, a, b, c, d, e, f)
    r_table = {
        "|".join((a, b, c)): _r_value_for(
            geometry, parameter, sigma1, sigma3, a, b, c)
        for a in nonunit for b in nonunit
        for c in _fusion_for(geometry, a, b)
    }
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": geometry.ring,
        "cat": (
            geometry.cat_prefix + "-%s-tau%s-d%s-epsilon%s" % (
                body["matrix_code"], body["tau_sign"],
                "".join(map(str, body["generator_delta_signs"])),
                body["epsilon_sign"])),
        "labels": list(geometry.labels),
        "unit": "0",
        "N": fusion,
        "F": f_table,
        "R": r_table,
        "unrecognised": [],
        "multiplicity_free": True,
    }
    try:
        SPEC.validate_complete(spec)
    except (TypeError, ValueError, jsonschema.ValidationError) as exc:
        raise BraidedTYV4Rejected(
            "braided TY constructor emitted invalid spec@v3") from exc
    if (len(fusion), len(f_table), len(r_table)) != geometry.coordinate_counts:
        _reject("braided TY coordinate denominator changed")
    return spec


def _constructed_spec(parameter: dict[str, Any]) -> dict[str, Any]:
    return _constructed_spec_for(_V4_GEOMETRY, parameter)


def _structural_checks_for(geometry, parameter, spec):
    matrix = parameter["body"]["matrix"]
    sigma1 = _sigma1_exponents_for(geometry, parameter)
    sigma3 = _sigma3_exponents_for(geometry, parameter, sigma1)
    fusion_associativity_checks = 0
    for a in geometry.labels:
        for b in geometry.labels:
            for c in geometry.labels:
                left = Counter(
                    d for e in _fusion_for(geometry, a, b)
                    for d in _fusion_for(geometry, e, c))
                right = Counter(
                    d for f in _fusion_for(geometry, b, c)
                    for d in _fusion_for(geometry, a, f))
                if left != right:
                    _reject("TY fusion rule lost associativity")
                fusion_associativity_checks += 1
    left_bicharacter_checks = 0
    right_bicharacter_checks = 0
    for a in geometry.group:
        for b in geometry.group:
            for c in geometry.group:
                if _chi_bit_for(
                        geometry, matrix, _add_for(geometry, a, b), c) != (
                        _chi_bit_for(geometry, matrix, a, c) ^
                        _chi_bit_for(geometry, matrix, b, c)):
                    _reject("TY bicharacter failed in its first input")
                left_bicharacter_checks += 1
                if _chi_bit_for(
                        geometry, matrix, a, _add_for(geometry, b, c)) != (
                        _chi_bit_for(geometry, matrix, a, b) ^
                        _chi_bit_for(geometry, matrix, a, c)):
                    _reject("TY bicharacter failed in its second input")
                right_bicharacter_checks += 1
    if any(
            not any(_chi_bit_for(geometry, matrix, a, b)
                    for b in geometry.group)
            for a in geometry.group[1:]):
        _reject("TY bicharacter became degenerate")
    quadratic_refinement_checks = 0
    reduced_hexagon_checks = 0
    scale = geometry.root_modulus // 8
    for a in geometry.group:
        if (2 * sigma1[a] - 4 *
                _chi_bit_for(geometry, matrix, a, a)) % 8:
            _reject("TY quadratic refinement square changed")
        for b in geometry.group:
            if (
                    sigma1[_add_for(geometry, a, b)] - sigma1[a] -
                    sigma1[b] - 4 *
                    _chi_bit_for(geometry, matrix, a, b)) % 8:
                _reject("TY quadratic refinement product changed")
            quadratic_refinement_checks += 1
            if (
                    scale * sigma1[a] +
                    sigma3[_add_for(geometry, b, a)] -
                    scale * 4 * _chi_bit_for(geometry, matrix, a, b) -
                    sigma3[b]) % geometry.root_modulus:
                _reject("TY reduced hexagon sigma1/sigma3 relation changed")
            fourier = _gaussian_sum_exponent_for(geometry, [
                (sigma1[c] + 4 * _chi_bit_for(
                    geometry, matrix, _add_for(geometry, a, b), c)) % 8
                for c in geometry.group])
            left_exponent = (
                scale * (fourier +
                    (4 if parameter["body"]["tau_sign"] == -1 else 0))
            ) % geometry.root_modulus
            right_exponent = (
                scale * 4 * _chi_bit_for(geometry, matrix, a, b) +
                sigma3[a] + sigma3[b]) % geometry.root_modulus
            if left_exponent != right_exponent:
                _reject("TY reduced Fourier hexagon relation changed")
            reduced_hexagon_checks += 2
    nonrational = sum(
        set(value) != {"rat"}
        for table in (spec["F"], spec["R"])
        for value in table.values())
    return {
        "group_order": len(geometry.group),
        "fusion_associativity_checks": fusion_associativity_checks,
        "left_bicharacter_checks": left_bicharacter_checks,
        "right_bicharacter_checks": right_bicharacter_checks,
        "nonzero_character_rows_checked": len(geometry.group) - 1,
        "quadratic_refinement_checks": quadratic_refinement_checks,
        "reduced_hexagon_checks": reduced_hexagon_checks,
        "quadratic_gauss_sum_magnitude_squared": len(geometry.group),
        "sigma1_zeta8_exponents": [
            sigma1[label] for label in geometry.group],
        "sigma3_root_modulus": geometry.root_modulus,
        "sigma3_root_exponents": [sigma3[label] for label in geometry.group],
        "n_coordinate_count": len(spec["N"]),
        "f_nonunit_coordinate_count": len(spec["F"]),
        "r_nonunit_coordinate_count": len(spec["R"]),
        "nonrational_coordinate_count": nonrational,
        "solver_invoked": False,
        "ordinary_category_verifier_invoked": False,
    }


def _structural_checks(parameter, spec):
    checks = _structural_checks_for(_V4_GEOMETRY, parameter, spec)
    # Preserve the frozen V4 evidence field name and byte structure.
    checks["sigma3_zeta8_exponents"] = checks.pop("sigma3_root_exponents")
    checks.pop("sigma3_root_modulus")
    return checks


def _scientific_sources_for(geometry: _TYGeometry):
    order = len(geometry.group)
    group_description = "%s=(Z/2)^%d" % (
        geometry.name, geometry.dimension)
    tau_description = (
        "tau=tau_sign/2" if order == 4 else
        "tau=tau_sign/sqrt(8)")
    return [
        {
            "reference_id": (
                "Turaev_Vainerman_TY_associator@arxiv_1009_1798v2"),
            "source": (
                "V. Turaev and L. Vainerman, The Tambara-Yamagami "
                "categories and 3-manifold invariants"),
            "pin": "arXiv:1009.1798v2",
            "locator": "Section 1.1, displayed fusion and associator formulas",
            "role": (
                "normal-basis %s Tambara-Yamagami N/F constructor formula" %
                geometry.name),
            "applicability": (
                "A is the elementary abelian group %s; the selected chi is "
                "a symmetric nondegenerate sign bicharacter; n=%d and %s" %
                (group_description, order, tau_description)),
            "convention_translation": (
                "the source normal basis is written in repository scalar@v1 "
                "path coordinates; chi inverse equals chi for sign values"),
            "independent_checks": (
                "the constructor checks exact fusion associativity and the "
                "ordinary verifier independently checks every pentagon"),
        },
        {
            "reference_id": (
                "Siehler_braided_neargroup_formulas@arxiv_math_0011037v1"),
            "source": "J. Siehler, Braided Near-group Categories",
            "pin": "arXiv:math/0011037v1",
            "locator": "Theorem 1.2 and Sections 2.2--2.3",
            "role": (
                "elementary-2-group braiding criterion and explicit "
                "sigma0/sigma1/sigma2/sigma3 formulas"),
            "applicability": (
                "%s is elementary abelian of order 2^%d; each selected chi "
                "is symmetric and nondegenerate, and each tau sign is "
                "retained" % (geometry.name, geometry.dimension)),
            "convention_translation": (
                "generator square-root choices are delta signs, the final "
                "square-root choice is epsilon, and sigma1=sigma2 in the "
                "repository source/target scalar convention"),
            "independent_checks": (
                "quadratic-refinement and reduced Fourier identities are "
                "checked exactly, while the ordinary verifier independently "
                "checks both complete hexagon families"),
        },
    ]


def _scientific_sources():
    return _scientific_sources_for(_V4_GEOMETRY)


def _construction_document(parameter):
    return V4._construction_document(parameter)


def construct(parameter: object) -> dict[str, Any]:
    return V4.construct(parameter)


def validate_construction(
        document: object, *, parameter: object | None = None) -> dict[str, Any]:
    return V4.validate_construction(document, parameter=parameter)


def all_parameters() -> tuple[dict[str, Any], ...]:
    return V4.all_parameters()


def parameter_reference(parameter: object):
    return V4.parameter_reference(parameter)


def stratum_reference():
    return V4.stratum_reference()


def ruleset_reference():
    return V4.ruleset_reference()


def construction_reference(construction: object, *, parameter: object):
    return V4.construction_reference(construction, parameter=parameter)


@functools.lru_cache(maxsize=None)
def _validator_for_schema_path(path_text: str):
    try:
        schema = CI.loads_exact_json(Path(path_text).read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BraidedTYRejected(
            "braided TY parameter schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


class _Elementary2TYContract:
    """Contract shell around the single dimension-general TY math owner."""

    def __init__(self, geometry: _TYGeometry):
        self.geometry = geometry
        token = geometry.name.lower()
        self.PARAMETER_SCHEMA = (
            "symmetry-braided-ty-%s-parameter@v1-candidate" % token)
        self.STRATUM_SCHEMA = (
            "symmetry-braided-ty-%s-stratum@v1-candidate" % token)
        self.RULESET_SCHEMA = (
            "symmetry-braided-ty-%s-ruleset@v1-candidate" % token)
        self.CONSTRUCTION_SCHEMA = (
            "symmetry-braided-ty-%s-construction@v1-candidate" % token)
        self.FAMILY = (
            "braided-tambara-yamagami-%s-normal-basis@v1" % token)
        self.CONSTRUCTOR_ROUTE = (
            "braided-ty-%s-normal-basis-constructor@v1" % token)
        self._parameter_prefix = (
            "symmetry-braided-ty-%s-parameter-sha256-" % token)
        self._stratum_prefix = (
            "symmetry-braided-ty-%s-stratum-sha256-" % token)
        self._ruleset_prefix = (
            "symmetry-braided-ty-%s-ruleset-sha256-" % token)
        self._construction_prefix = (
            "symmetry-braided-ty-%s-construction-sha256-" % token)
        self._domain = (
            "autoTQFT\0symmetry-braided-ty-%s@v1\0" % token).encode("ascii")
        self._schema_path = (
            _PROTOTYPE / "schemas" /
            ("symmetry_braided_tambara_yamagami_%s_"
             "parameter_v1_candidate.schema.json" % token))
        self._implementation_files = (
            "prototype/autotqft/search/braided_ty.py",
            "prototype/schemas/" + self._schema_path.name,
            "prototype/autotqft/verification/scalar_spec.py",
            "prototype/schemas/spec_v3.schema.json",
            "prototype/autotqft/evidence/exact_json.py",
            "prototype/autotqft/evidence/reference.py",
        )

    def _content_id(self, prefix, kind, body):
        return prefix + _sha256(
            self._domain + kind.encode("ascii") + b"\0" +
            CI.canonical_bytes(body))

    @functools.lru_cache(maxsize=None)
    def _parameter_points(self):
        return tuple(_parameter_points_for(self.geometry))

    def _stratum_body(self):
        matrix_count = {2: 4, 3: 28}[self.geometry.dimension]
        parameter_count = matrix_count * 4 * (
            1 << self.geometry.dimension)
        return {
            "authority": "finite_normal_form_parameter_stratum_no_category_verdict",
            "stratum_key": (
                "braided-ty-%s-complete-normal-form-parameters@v1" %
                self.geometry.name.lower()),
            "family": self.FAMILY,
            "group": "%s=(Z/2)^%d" % (
                self.geometry.name, self.geometry.dimension),
            "parameter_points": _copy_exact(self._parameter_points()),
            "parameter_count": parameter_count,
            "symmetric_nondegenerate_bicharacter_count": matrix_count,
            "tau_sign_count": 2,
            "generator_delta_tuple_count": 1 << self.geometry.dimension,
            "epsilon_sign_count": 2,
            "normal_form_parameter_domain_exactly_enumerated": True,
            "category_equivalence_quotient_computed": False,
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }

    def stratum_document(self):
        body = self._stratum_body()
        return self.validate_stratum({
            "schema": self.STRATUM_SCHEMA,
            "stratum_id": self._content_id(
                self._stratum_prefix, "STRATUM", body),
            "body": body,
        })

    def validate_stratum(self, document):
        exact = _copy_exact(document)
        if (
                type(exact) is not dict or
                set(exact) != {"schema", "stratum_id", "body"} or
                exact.get("schema") != self.STRATUM_SCHEMA or
                exact.get("body") != self._stratum_body() or
                exact.get("stratum_id") != self._content_id(
                    self._stratum_prefix, "STRATUM", exact.get("body"))):
            _reject("braided TY stratum changed")
        return exact

    def _component_reference(self, relative):
        try:
            raw = (_ROOT / relative).read_bytes()
        except OSError as exc:
            raise BraidedTYRejected(
                "braided TY implementation component is unavailable") from exc
        suffix = relative.rsplit(".", 1)[-1]
        schema = "json-schema-source@v1" if suffix == "json" else "python-source@v1"
        media_type = "application/json" if suffix == "json" else "text/plain"
        token = self.geometry.name.lower()
        digest = _sha256(CI.canonical_bytes([
            "autotqft-braided-ty-%s-component@v1" % token,
            relative, len(raw), _sha256(raw),
        ]))
        return REFERENCE.build(
            "braided-ty-%s-component-sha256-%s" % (token, digest),
            schema, raw, media_type=media_type), raw

    def _ruleset_body(self):
        components = []
        for relative in self._implementation_files:
            reference, _raw = self._component_reference(relative)
            components.append({"logical_name": relative, "artifact": reference})
        components.sort(key=lambda row: row["logical_name"])
        order = len(self.geometry.group)
        tau = (
            "tau=tau_sign/sqrt(order(V4))=tau_sign/2"
            if order == 4 else
            "tau=tau_sign/sqrt(order(E3))=tau_sign/sqrt(8)")
        return {
            "authority": "deterministic_coordinate_constructor_no_validity_or_writer",
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "family": self.FAMILY,
            "parameter_schema": self.PARAMETER_SCHEMA,
            "output_profile": "complete-exact-nfr-presentation@v1",
            "group_and_fusion_rule": (
                "%s group law; g tensor m=m tensor g=m; "
                "m tensor m=direct-sum-over-%s" %
                (self.geometry.name, self.geometry.name)),
            "tau_normalization": tau,
            "associator_formula": "normal-basis Tambara-Yamagami alpha",
            "braiding_formula": "Siehler sigma0/sigma1/sigma2/sigma3",
            "normal_form_parameter_count": len(self._parameter_points()),
            "scientific_sources": _scientific_sources_for(self.geometry),
            "components": components,
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }

    def ruleset_document(self):
        body = self._ruleset_body()
        return self.validate_ruleset({
            "schema": self.RULESET_SCHEMA,
            "ruleset_id": self._content_id(
                self._ruleset_prefix, "RULESET", body),
            "body": body,
        })

    def validate_ruleset(self, document):
        exact = _copy_exact(document)
        if (
                type(exact) is not dict or
                set(exact) != {"schema", "ruleset_id", "body"} or
                exact.get("schema") != self.RULESET_SCHEMA or
                exact.get("body") != self._ruleset_body() or
                exact.get("ruleset_id") != self._content_id(
                    self._ruleset_prefix, "RULESET", exact.get("body"))):
            _reject("braided TY ruleset changed")
        return exact

    def build_parameter(
            self, matrix, tau_sign, generator_delta_signs, epsilon_sign):
        exact_matrix = _copy_exact(matrix)
        exact_deltas = _copy_exact(generator_delta_signs)
        code = _matrix_code_for(self.geometry, exact_matrix)
        if (
                type(tau_sign) is not int or tau_sign not in (-1, 1) or
                type(epsilon_sign) is not int or epsilon_sign not in (-1, 1) or
                type(exact_deltas) is not list or
                len(exact_deltas) != self.geometry.dimension or
                any(type(value) is not int or value not in (-1, 1)
                    for value in exact_deltas)):
            _reject("braided TY sign parameter is invalid")
        stratum = self.stratum_document()
        selected = [
            point for point in stratum["body"]["parameter_points"]
            if point["matrix_code"] == code and
            point["tau_sign"] == tau_sign and
            point["generator_delta_signs"] == exact_deltas and
            point["epsilon_sign"] == epsilon_sign]
        if len(selected) != 1 or selected[0]["matrix"] != exact_matrix:
            _reject("braided TY parameter is outside the frozen stratum")
        body = {
            "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
            "stratum_id": stratum["stratum_id"],
            "point_ordinal": selected[0]["ordinal"],
            "family": self.FAMILY,
            "matrix_code": code,
            "matrix": exact_matrix,
            "tau_sign": tau_sign,
            "generator_delta_signs": exact_deltas,
            "epsilon_sign": epsilon_sign,
            "requested_output": "complete-exact-nfr-presentation@v1",
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }
        return self.validate_parameter({
            "schema": self.PARAMETER_SCHEMA,
            "parameter_id": self._content_id(
                self._parameter_prefix, "PARAMETER", body),
            "body": body,
        })

    def validate_parameter(self, document):
        exact = _copy_exact(document)
        try:
            _validator_for_schema_path(str(self._schema_path)).validate(exact)
        except jsonschema.ValidationError as exc:
            raise BraidedTYRejected(
                "braided TY parameter fails its strict schema") from exc
        body = exact["body"]
        code = _matrix_code_for(self.geometry, body["matrix"])
        stratum = self.stratum_document()
        try:
            point = stratum["body"]["parameter_points"][
                body["point_ordinal"] - 1]
        except (IndexError, TypeError):
            _reject("braided TY parameter ordinal changed")
        selected = {
            "ordinal": body["point_ordinal"],
            "matrix_code": code,
            "matrix": body["matrix"],
            "tau_sign": body["tau_sign"],
            "generator_delta_signs": body["generator_delta_signs"],
            "epsilon_sign": body["epsilon_sign"],
        }
        if (
                exact["parameter_id"] != self._content_id(
                    self._parameter_prefix, "PARAMETER", body) or
                body["stratum_id"] != stratum["stratum_id"] or
                body["matrix_code"] != code or point != selected or
                not _symmetric_nonsingular_for(
                    self.geometry, body["matrix"])):
            _reject("braided TY parameter differs from its frozen point")
        return exact

    def _construction_document(self, parameter):
        spec = _constructed_spec_for(self.geometry, parameter)
        stratum = self.stratum_document()
        ruleset = self.ruleset_document()
        parameter_reference, _ = _reference(
            parameter, "parameter_id", self.PARAMETER_SCHEMA)
        stratum_reference, _ = _reference(
            stratum, "stratum_id", self.STRATUM_SCHEMA)
        ruleset_reference, _ = _reference(
            ruleset, "ruleset_id", self.RULESET_SCHEMA)
        body = {
            "authority": "deterministic_complete_coordinate_materialization_no_verdict",
            "parameter": parameter_reference,
            "stratum": stratum_reference,
            "ruleset": ruleset_reference,
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "scientific_sources": _scientific_sources_for(self.geometry),
            "structural_checks": (
                _structural_checks(parameter, spec)
                if self.geometry is _V4_GEOMETRY else
                _structural_checks_for(self.geometry, parameter, spec)),
            "spec": spec,
            "coordinate_closure": "complete-exact-nfr-materialized-unverified",
            "family_equivalence_quotient_computed": False,
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }
        return {
            "schema": self.CONSTRUCTION_SCHEMA,
            "construction_id": self._content_id(
                self._construction_prefix, "CONSTRUCTION", body),
            "body": body,
        }

    def construct(self, parameter):
        exact = self.validate_parameter(parameter)
        return self.validate_construction(
            self._construction_document(exact), parameter=exact)

    def validate_construction(self, document, *, parameter=None):
        exact = _copy_exact(document)
        if (
                type(exact) is not dict or
                set(exact) != {"schema", "construction_id", "body"} or
                exact.get("schema") != self.CONSTRUCTION_SCHEMA or
                exact.get("construction_id") != self._content_id(
                    self._construction_prefix, "CONSTRUCTION",
                    exact.get("body")) or parameter is None):
            _reject("braided TY construction identity changed")
        exact_parameter = self.validate_parameter(parameter)
        if exact != self._construction_document(exact_parameter):
            _reject("braided TY construction changed")
        return exact

    def all_parameters(self):
        return tuple(self.build_parameter(
            point["matrix"], point["tau_sign"],
            point["generator_delta_signs"], point["epsilon_sign"])
            for point in self._parameter_points())

    def parameter_reference(self, parameter):
        exact = self.validate_parameter(parameter)
        return _reference(exact, "parameter_id", self.PARAMETER_SCHEMA)

    def stratum_reference(self):
        return _reference(
            self.stratum_document(), "stratum_id", self.STRATUM_SCHEMA)

    def ruleset_reference(self):
        return _reference(
            self.ruleset_document(), "ruleset_id", self.RULESET_SCHEMA)

    def construction_reference(self, construction, *, parameter):
        exact = self.validate_construction(construction, parameter=parameter)
        return _reference(
            exact, "construction_id", self.CONSTRUCTION_SCHEMA)


V4 = _Elementary2TYContract(_V4_GEOMETRY)
E3 = _Elementary2TYContract(_E3_GEOMETRY)


if __name__ == "__main__":
    print(CI.canonical_json(stratum_document()))
