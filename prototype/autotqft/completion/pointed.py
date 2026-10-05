"""Exact pointed N/F/R formulas, independent of proposal protocols.

Materialization and structural checks do not establish category validity.
The ordinary complete verifier owns pentagon and hexagon verdicts.
"""

from __future__ import annotations

from itertools import product
from math import gcd, lcm
from typing import Any

import jsonschema

from autotqft.completion import ConstructionUnsupported
from autotqft.evidence import exact_json as CI
from autotqft.verification import scalar_spec as SPEC


SCIENTIFIC_REFERENCE_ID = (
    "Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1")
_ONE = {"rat": [1, 1]}
_MINUS_ONE = {"rat": [-1, 1]}
_I = {
    "coeffs": [1, 0, 1],
    "root_order": "real_imag_lex_exact@v1",
    "root_index": 2,
}
_MINUS_I = {**_I, "root_index": 1}
_ZETA8_ROOT_INDEX = {5: 1, 3: 2, 7: 3, 1: 4}


class PointedConstructionRejected(ValueError):
    """A parameter, formula, construction, or exact output changed."""


def _copy_exact(value: object):
    try:
        return CI.copy_exact(value)
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedConstructionRejected(
            "pointed quadratic value is not exact JSON") from exc


class _PointedGroup:
    """Finite coordinates and complete pointed N/F/R materialization."""

    def __init__(self, moduli, labels, coordinates, ring, category_prefix):
        self.moduli, self.labels, self.coordinates = moduli, labels, coordinates
        self.ring, self.category_prefix = ring, category_prefix
        self.coordinate_by_label = dict(zip(labels, coordinates, strict=True))
        self.label_by_coordinate = dict(zip(coordinates, labels, strict=True))
        if (len(moduli) != 2 or any(type(n) is not int or n < 1 for n in moduli) or
                len(self.coordinate_by_label) != len(labels) or
                set(coordinates) != set(product(*(range(n) for n in moduli))) or
                coordinates[0] != (0, 0)):
            self._reject("group labels do not form the declared group")

    def _reject(self, message):
        raise PointedConstructionRejected(self.ring + " " + message)

    def _add(self, left: str, right: str) -> str:
        x = self.coordinate_by_label[left]
        y = self.coordinate_by_label[right]
        result = tuple(
            (a + b) % modulus for a, b, modulus in zip(
                x, y, self.moduli, strict=True))
        return self.label_by_coordinate[result]

    def _constructed_spec(self, body: dict[str, Any], code: str) -> dict[str, Any]:
        group = self.labels
        nonunit = group[1:]
        fusion = [
            [left, right, self._add(left, right), 1]
            for left in group for right in group
        ]
        f_table = {}
        for a in nonunit:
            for b in nonunit:
                for c in nonunit:
                    e = self._add(a, b)
                    f = self._add(b, c)
                    d = self._add(e, c)
                    if d != self._add(a, f):
                        self._reject("group law lost associativity")
                    f_table["|".join((a, b, c, d, e, f))] = self._f_value(body, a, b, c)
        r_table = {
            "|".join((a, b, self._add(a, b))): self._r_value(body, a, b)
            for a in nonunit for b in nonunit
        }
        spec = {
            "schema": "spec@v3",
            "indexing": "scalar@v1",
            "ring": self.ring,
            "cat": self.category_prefix + code,
            "labels": list(group),
            "unit": group[0],
            "N": fusion,
            "F": f_table,
            "R": r_table,
            "unrecognised": [],
            "multiplicity_free": True,
        }
        try:
            SPEC.validate_complete(spec)
        except (TypeError, ValueError, jsonschema.ValidationError) as exc:
            raise PointedConstructionRejected(
                self.ring +
                " constructor emitted invalid spec@v3") from exc
        counts = (len(group) ** 2, (len(group) - 1) ** 3,
                  (len(group) - 1) ** 2)
        if (len(spec["N"]), len(spec["F"]), len(spec["R"])) != counts:
            self._reject("coordinate denominator changed")
        return spec

    def _construction(self, body, code):
        spec = self._constructed_spec(body, code)
        return {
            "group_decomposition": ["Z/%d" % n for n in self.moduli],
            "label_coordinates": [{"label": label, "coordinate": list(coordinates)}
                                  for label, coordinates in self.coordinate_by_label.items()],
            **self.formula_description(),
            "structural_checks": self._structural_checks(body, spec),
            "spec": spec,
        }

class Quadratic(_PointedGroup):
    """Braunling's exact two-factor abelian cocycle and braiding."""

    def __init__(self, moduli, labels, coordinates, ring, category_prefix):
        super().__init__(moduli, labels, coordinates, ring, category_prefix)
        self.p_moduli = tuple(gcd(n * n, 2 * n) for n in moduli)
        self.q_modulus = gcd(*moduli)
        self.root_order = lcm(*self.p_moduli, self.q_modulus)
        if self.root_order not in (3, 4, 8):
            raise ConstructionUnsupported(self.ring + " exact root order is not implemented")

    def construct(self, p_parameters, q01_parameter):
        p_parameters, q01_parameter = _copy_exact(p_parameters), _copy_exact(q01_parameter)
        code = self.parameter_code(p_parameters, q01_parameter)
        return self._construction({"p_parameters": p_parameters, "q01_parameter": q01_parameter}, code)

    def parameter_code(self, p_parameters: object, q01_parameter: object):
        if (
                type(p_parameters) is not list or len(p_parameters) != 2 or
                any(type(value) is not int or not 0 <= value < modulus
                    for value, modulus in zip(
                        p_parameters, self.p_moduli, strict=True)) or
                type(q01_parameter) is not int or
                not 0 <= q01_parameter < self.q_modulus):
            self._reject("parameters are outside their finite ranges")
        return "p%d%d-q%d" % (
            p_parameters[0], p_parameters[1], q01_parameter)

    def has_nontrivial_associator(self, p_parameters: list[int]) -> bool:
        for index, modulus in enumerate(self.moduli):
            exponent = (
                p_parameters[index] * modulus * self.root_order //
                self.p_moduli[index])
            if exponent % self.root_order:
                return True
        return False

    def _scientific_sources(self) -> list[dict[str, Any]]:
        group = "G=" + " x ".join(
            "Z/%d" % value for value in self.moduli)
        applicability = (
            group + ", p coordinates range over Z/" +
            " and Z/".join(str(value) for value in self.p_moduli) +
            (", q01 ranges over Z/%d, and group coordinates use least "
             "nonnegative representatives" % self.q_modulus))
        return [{
            "reference_id": SCIENTIFIC_REFERENCE_ID,
            "source": (
                "O. Braunling, Quinn's formula and abelian 3-cocycles for "
                "quadratic forms"),
            "pin": "arXiv:2005.05243v1",
            "locator": "Theorem 2.4; Theorem 8.1 and equations (8.1)--(8.2)",
            "role": (
                "finite-abelian quadratic-form parameters and explicit "
                "complete pointed braided associator/braiding "
                "representatives"),
            "applicability": applicability,
            "convention_translation": (
                "the source multiplicative h is repository scalar F and "
                "the source c is repository scalar R; exact roots use the "
                "real-imaginary lexicographic polynomial-root contract"),
            "independent_checks": (
                "the constructor enumerates the normalized cocycle and both "
                "abelian hexagon identities exactly; the ordinary verifier "
                "still checks every complete pentagon and both complete "
                "hexagons, and SP2 separately owns category identity/"
                "equivalence"),
        }]

    def formula_description(self) -> dict[str, Any]:
        d0, d1 = self.p_moduli
        return {
            "group_law": "componentwise-addition-over-z%d-z%d" % (
                self.moduli[0], self.moduli[1]),
            "associator_formula": (
                "F(x,y,z)=product_i exp(2*pi*i*p_i*x_i*"
                "(y_i+z_i-[y_i+z_i]_n_i)/d_i), d=(%d,%d)" %
                (d0, d1)),
            "braiding_formula": (
                "R(x,y)=exp(2*pi*i*(sum_i p_i*x_i*y_i/d_i+"
                "q01*x_0*y_1/%d))" % self.q_modulus),
            "scientific_sources": self._scientific_sources(),
        }

    def _root(self, exponent: int) -> dict[str, Any]:
        selected = exponent % self.root_order
        if selected == 0:
            return _copy_exact(_ONE)
        if self.root_order == 3:
            return {
                "coeffs": [1, 1, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": {1: 2, 2: 1}[selected],
            }
        if selected == self.root_order // 2:
            return _copy_exact(_MINUS_ONE)
        if self.root_order == 4:
            return _copy_exact((_ONE, _I, _MINUS_ONE, _MINUS_I)[selected])
        if selected in (2, 6):
            return _copy_exact(_I if selected == 2 else _MINUS_I)
        if selected not in _ZETA8_ROOT_INDEX:
            self._reject("root-of-unity exponent is not representable")
        return {
            "coeffs": [1, 0, 0, 0, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": _ZETA8_ROOT_INDEX[selected],
        }

    # scientific-ref:Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1
    def _f_exponent(
            self, p_parameters: list[int], x: str, y: str, z: str) -> int:
        x_coordinate = self.coordinate_by_label[x]
        y_coordinate = self.coordinate_by_label[y]
        z_coordinate = self.coordinate_by_label[z]
        exponent = 0
        for index, modulus in enumerate(self.moduli):
            unreduced = y_coordinate[index] + z_coordinate[index]
            carry = unreduced - (unreduced % modulus)
            exponent += (
                p_parameters[index] * x_coordinate[index] * carry *
                self.root_order // self.p_moduli[index])
        return exponent % self.root_order

    def r_exponent(
            self, p_parameters: list[int], q01_parameter: int,
            x: str, y: str) -> int:
        xc = self.coordinate_by_label[x]
        yc = self.coordinate_by_label[y]
        exponent = sum(
            p_parameters[index] * xc[index] * yc[index] *
            self.root_order // self.p_moduli[index]
            for index in range(2))
        exponent += (
            q01_parameter * xc[0] * yc[1] * self.root_order //
            self.q_modulus)
        return exponent % self.root_order

    def _structural_checks(
            self, body: dict[str, Any],
            spec: dict[str, Any]) -> dict[str, Any]:
        # Construction reports coordinates, not a second category verdict.
        # The finite formulas are qualified in pointed_quadratic_test; every
        # accepted presentation still passes the ordinary complete verifier.
        p_parameters = body["p_parameters"]
        q01_parameter = body["q01_parameter"]
        group = self.labels
        nontrivial_f = sum(value != _ONE for value in spec["F"].values())
        expected_nontrivial = self.has_nontrivial_associator(p_parameters)
        if (nontrivial_f > 0) != expected_nontrivial:
            self._reject("associator profile changed")
        trace_key = "quadratic_trace_zeta%d_exponents" % self.root_order
        return {
            "group_order": len(group),
            trace_key: [
                self.r_exponent(
                    p_parameters, q01_parameter, label, label)
                for label in group
            ],
            "nontrivial_associator": expected_nontrivial,
            "nontrivial_f_coordinate_count": nontrivial_f,
            "nonrational_r_coordinate_count": sum(
                set(value) == {"coeffs", "root_order", "root_index"}
                for value in spec["R"].values()),
            "n_coordinate_count": len(spec["N"]),
            "f_nonunit_coordinate_count": len(spec["F"]),
            "r_nonunit_coordinate_count": len(spec["R"]),
            "all_coordinates_exact": True,
            "solver_invoked": False,
            "ordinary_category_verifier_invoked": False,
        }

    def _f_value(self, body, a, b, c):
        return self._root(self._f_exponent(body["p_parameters"], a, b, c))

    def _r_value(self, body, a, b):
        return self._root(self.r_exponent(body["p_parameters"], body["q01_parameter"], a, b))


class Bicharacter(_PointedGroup):
    """Strict V4 sign-bicharacters with nonsingular monodromy."""

    def construct(self, matrix):
        matrix = _copy_exact(matrix)
        return self._construction({"matrix": matrix}, self.matrix_code(matrix))

    def matrix_code(self, matrix):
        if (type(matrix) is not list or len(matrix) != 2 or
                any(type(row) is not list or len(row) != 2 for row in matrix) or
                any(type(value) is not int or value not in (0, 1)
                    for row in matrix for value in row)):
            self._reject("matrix must be an exact two-by-two bit array")
        # M+M^t has zero diagonal and equal off-diagonal entries over F2.
        # Its determinant is one exactly when those entries are one.
        if matrix[0][1] == matrix[1][0]:
            self._reject("parameter is outside the nonsingular stratum")
        return "".join(str(value) for row in matrix for value in row)

    def formula_description(self):
        return {"group_law": "componentwise-addition-over-f2",
                "associator_formula": "F(a,b,c)=1",
                "braiding_formula": "R(a,b)=(-1)^(a-transpose-M-b)"}

    def _sign(self, matrix, left, right):
        a, b = self.coordinate_by_label[left], self.coordinate_by_label[right]
        exponent = sum(a[i] * matrix[i][j] * b[j] for i in range(2) for j in range(2))
        return -1 if exponent % 2 else 1

    def _f_value(self, body, a, b, c):
        return {"rat": [1, 1]}

    def _r_value(self, body, a, b):
        return {"rat": [self._sign(body["matrix"], a, b), 1]}

    def _structural_checks(self, body, spec):
        matrix = body["matrix"]
        symmetrized = [[matrix[i][j] ^ matrix[j][i] for j in range(2)] for i in range(2)]
        # For this 2x2 alternating matrix, no general row reduction is needed.
        rank = 2 if symmetrized[0][1] else 0
        if rank != 2:
            self._reject("nonsingular stratum acquired a singular monodromy form")
        return {
            "group_order": 4,
            "symmetrized_matrix": symmetrized,
            "symmetrized_rank_over_f2": rank,
            "n_coordinate_count": len(spec["N"]),
            "f_nonunit_coordinate_count": len(spec["F"]),
            "r_nonunit_coordinate_count": len(spec["R"]),
            "all_coordinates_exact_rational": True,
            "solver_invoked": False,
            "verifier_invoked": False,
        }


V4 = Quadratic(
    (2, 2), ("0", "e1", "e2", "e12"), ((0, 0), (1, 0), (0, 1), (1, 1)),
    "pointed-v4-group-law", "pointed-v4-quadratic-form-")
BICHARACTER = Bicharacter(
    V4.moduli, V4.labels, V4.coordinates, V4.ring, "pointed-v4-sign-bicharacter-")
Z2_Z4 = Quadratic(
    (2, 4), ("0", "e1", "e2", "2e2", "3e2", "e1+e2", "e1+2e2", "e1+3e2"),
    ((0, 0), (1, 0), (0, 1), (0, 2), (0, 3), (1, 1), (1, 2), (1, 3)),
    "pointed-z2-z4-group-law", "pointed-z2-z4-quadratic-form-")
Z3_Z3 = Quadratic(
    (3, 3), ("0", "e1", "2e1", "e2", "2e2", "e1+e2", "e1+2e2", "2e1+e2", "2e1+2e2"),
    ((0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 1), (2, 2)),
    "pointed-z3-z3-group-law", "pointed-z3-z3-quadratic-form-")
