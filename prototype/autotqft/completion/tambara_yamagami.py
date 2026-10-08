"""Exact normal-basis TY fusion and elementary-two braiding constructions.

The supplied group law, bicharacter and tau/character table are untrusted.
Materialization does not prove a category, braiding, identity or census.
"""

from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from typing import Any

import jsonschema
from sympy import I, Rational

from autotqft.completion import ConstructionUnsupported
from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_algebraic as EXACT
from autotqft.verification import scalar_spec as SPEC


# scientific-ref:Turaev_Vainerman_TY_associator@arxiv_1009_1798v2
def fusion_data(group, products, character, tau_over_character):
    """Return all N and nonunit F coordinates; the first group label is unit.

    Tables are indexed by pairs of group labels. In particular, the final
    table is tau * chi(e,f)**(-1), not tau * chi(e,f). These coincide for
    elementary-2 groups but not in general. Every returned value is owned.
    """
    group = tuple(group)
    if (not group or any(type(a) is not str or not a or "|" in a or a == "m"
                         for a in group) or len(set(group)) != len(group)):
        raise ValueError("TY group labels must be distinct nonempty strings without m or |")
    pairs = {(a, b) for a in group for b in group}
    if (any(set(table) != pairs for table in
            (products, character, tau_over_character)) or
            any(value not in group for value in products.values())):
        raise ValueError("TY group product and character tables must cover every pair")
    labels = (*group, "m")
    fusion = {
        (a, b): (group if a == b == "m" else
                 ("m",) if "m" in (a, b) else (products[a, b],))
        for a in labels for b in labels}
    rows = [[a, b, c, 1] for a in labels for b in labels for c in fusion[a, b]]
    values = {}
    for a in labels[1:]:
        for b in labels[1:]:
            for c in labels[1:]:
                for e in fusion[a, b]:
                    for d in fusion[e, c]:
                        for f in fusion[b, c]:
                            if d not in fusion[a, f]:
                                continue
                            if a != "m" and b == "m" and c != "m":
                                value = character[a, c]
                            elif a == c == "m" and b != "m":
                                value = character[b, d]
                            elif a == b == c == "m":
                                value = tau_over_character[e, f]
                            else:
                                value = {"rat": [1, 1]}
                            values["|".join((a, b, c, d, e, f))] = deepcopy(value)
    return rows, values


def cyclic_four_fusion(pairing_parameter: int, tau_sign: int):
    """Materialize one complete TY(C4) N/F, still requiring exact verification."""
    if (type(pairing_parameter) is not int or pairing_parameter not in (1, 3) or
            type(tau_sign) is not int or tau_sign not in (-1, 1)):
        raise ValueError("TY(C4) requires pairing 1 or 3 and tau sign -1 or 1")
    group = tuple(str(a) for a in range(4))
    roots = [EXACT.serialize(I**e) for e in range(4)]
    scaled = [EXACT.serialize(Rational(tau_sign, 2) * I**e) for e in range(4)]
    phases = {(a, b): pairing_parameter * int(a) * int(b) % 4
              for a in group for b in group}
    rows, values = fusion_data(
        group, {(a, b): str((int(a) + int(b)) % 4) for a, b in phases},
        {key: roots[e] for key, e in phases.items()},
        {key: scaled[-e % 4] for key, e in phases.items()})
    spec = dict(schema="spec@v3", indexing="scalar@v1", ring="TY-C4",
                cat="TY-C4-p%d-sign%d" % (pairing_parameter, tau_sign),
                labels=[*group, "m"], unit="0", N=rows, F=values, R={},
                unrecognised=[], multiplicity_free=True)
    SPEC.validate_complete_fusion(spec)
    return spec


_GROUP = ("0", "e1", "e2", "e12")
_BITS = {
    "0": (0, 0),
    "e1": (1, 0),
    "e2": (0, 1),
    "e12": (1, 1),
}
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
class BraidedTYRejected(ValueError):
    """An elementary-2 braided-TY parameter or construction changed."""


def _reject(message: str) -> None:
    raise BraidedTYRejected(message)


@dataclass(frozen=True)
class ElementaryTwoGroup:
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


V4 = ElementaryTwoGroup(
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
E3 = ElementaryTwoGroup(
    name="E3", dimension=3, group=_E3_GROUP, bits=_E3_BITS,
    generator_labels=("e1", "e2", "e3"),
    ring="tambara-yamagami-e3-fusion-ring",
    cat_prefix="braided-ty-e3", root_modulus=16,
    coordinate_counts=(88, 722, 71))


def _copy_exact(value: object):
    try:
        return CI.copy_exact(value)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise BraidedTYRejected(
            "braided TY V4 value is not exact JSON") from exc


def bicharacter_code(geometry: ElementaryTwoGroup, matrix: object) -> str:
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


def symmetric_nonsingular(
        geometry: ElementaryTwoGroup, matrix: list[list[int]]) -> bool:
    if any(matrix[row][column] != matrix[column][row]
           for row in range(geometry.dimension)
           for column in range(geometry.dimension)):
        return False
    return _rank_mod2(matrix) == geometry.dimension


def _add_for(geometry: ElementaryTwoGroup, left: str, right: str) -> str:
    return geometry.label_by_bits[tuple(
        a ^ b for a, b in zip(geometry.bits[left], geometry.bits[right]))]


def _fusion_for(
        geometry: ElementaryTwoGroup, left: str, right: str) -> tuple[str, ...]:
    if left != "m" and right != "m":
        return (_add_for(geometry, left, right),)
    if left == right == "m":
        return geometry.group
    return ("m",)


def _chi_bit_for(
        geometry: ElementaryTwoGroup, matrix: list[list[int]],
        left: str, right: str) -> int:
    a = geometry.bits[left]
    b = geometry.bits[right]
    return sum(
        a[row] * matrix[row][column] * b[column]
        for row in range(geometry.dimension)
        for column in range(geometry.dimension)) % 2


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
        raise ConstructionUnsupported("TY root-of-unity modulus is not implemented")
    selected = exponent % 16
    if selected % 2 == 0:
        return _zeta8(selected // 2)
    return {
        "coeffs": [1, 0, 0, 0, 0, 0, 0, 0, 1],
        "root_order": "real_imag_lex_exact@v1",
        "root_index": _ZETA16_ROOT_INDEX[selected],
    }


def refinement_exponents(geometry, matrix, generator_delta_signs):
    """Quadratic-refinement exponents in eighth roots for one bicharacter."""
    bicharacter_code(geometry, matrix)
    if (type(generator_delta_signs) is not list or
            len(generator_delta_signs) != geometry.dimension or
            any(type(value) is not int or value not in (-1, 1)
                for value in generator_delta_signs)):
        _reject("braided TY generator signs are invalid")
    generator_exponents = [
        2 * _chi_bit_for(geometry, matrix, generator, generator) +
        (4 if delta == -1 else 0)
        for generator, delta in zip(
            geometry.generator_labels, generator_delta_signs)]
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


def _gaussian_sum_exponent_for(
        geometry: ElementaryTwoGroup, exponents: list[int]) -> int:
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
        raise BraidedTYRejected(
            "nondegenerate TY quadratic Gauss sum changed magnitude") from exc
    if real * real + imaginary * imaginary != len(geometry.group):
        _reject("nondegenerate TY quadratic Gauss sum changed magnitude")
    return exponent


def _sigma3_exponents_for(
        geometry: ElementaryTwoGroup, parameter: dict[str, Any],
        sigma1: dict[str, int]) -> dict[str, int]:
    body = parameter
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
    raise ConstructionUnsupported("TY inverse-square-root exact value is not implemented")


# scientific-ref:Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
def _r_value_for(geometry, parameter, sigma1, sigma3, a, b, c):
    matrix = parameter["matrix"]
    if a != "m" and b != "m":
        return _sign_value(_chi_bit_for(geometry, matrix, a, b))
    if a != "m":
        return _zeta8(sigma1[a])
    if b != "m":
        return _zeta8(sigma1[b])
    return _root_of_unity(sigma3[c], geometry.root_modulus)


def _constructed_spec_for(
        geometry: ElementaryTwoGroup,
        parameter: dict[str, Any]) -> dict[str, Any]:
    body = parameter
    sigma1 = refinement_exponents(geometry, parameter["matrix"], parameter["generator_delta_signs"])
    sigma3 = _sigma3_exponents_for(geometry, parameter, sigma1)
    bits = {(a, b): _chi_bit_for(geometry, body["matrix"], a, b)
            for a in geometry.group for b in geometry.group}
    fusion, f_table = fusion_data(
        geometry.group,
        {(a, b): _add_for(geometry, a, b) for a, b in bits},
        {key: _sign_value(bit) for key, bit in bits.items()},
        {key: _inverse_sqrt_value(len(geometry.group), bit, body["tau_sign"])
         for key, bit in bits.items()})
    nonunit = geometry.labels[1:]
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
        raise BraidedTYRejected(
            "braided TY constructor emitted invalid spec@v3") from exc
    if (len(fusion), len(f_table), len(r_table)) != geometry.coordinate_counts:
        _reject("braided TY coordinate denominator changed")
    return spec


def _structural_checks_for(geometry, parameter, spec):
    matrix = parameter["matrix"]
    sigma1 = refinement_exponents(geometry, parameter["matrix"], parameter["generator_delta_signs"])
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
                    (4 if parameter["tau_sign"] == -1 else 0))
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


def _scientific_sources_for(geometry: ElementaryTwoGroup):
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



def braided_elementary_two(geometry, matrix, tau_sign, generator_delta_signs, epsilon_sign):
    """Complete exact braided TY data on the implemented (Z/2)^2 or (Z/2)^3.

    Accept only mathematical coordinates, not research parameter documents.
    Returned structural witnesses do not replace independent verification.
    """
    if geometry not in (V4, E3):
        raise ConstructionUnsupported("braided TY geometry is not implemented")
    matrix = CI.copy_exact(matrix)
    signs = CI.copy_exact(generator_delta_signs)
    code = bicharacter_code(geometry, matrix)
    if not symmetric_nonsingular(geometry, matrix):
        _reject("braided TY requires a symmetric nondegenerate bicharacter")
    if (type(tau_sign) is not int or tau_sign not in (-1, 1) or
            type(epsilon_sign) is not int or epsilon_sign not in (-1, 1)):
        _reject("braided TY sign parameter is invalid")
    coordinates = dict(matrix=matrix, matrix_code=code, tau_sign=tau_sign,
                       generator_delta_signs=signs, epsilon_sign=epsilon_sign)
    spec = _constructed_spec_for(geometry, coordinates)
    return {"spec": spec, "scientific_sources": _scientific_sources_for(geometry),
            "structural_checks": _structural_checks_for(geometry, coordinates, spec)}
