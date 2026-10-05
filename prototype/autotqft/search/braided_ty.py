"""Finite braided TY proposal domains; the mathematical owner is completion."""

from __future__ import annotations

import functools
from typing import Any

from autotqft.completion import tambara_yamagami as MATH
from autotqft.evidence import exact_json as CI
from autotqft.search.candidate import ParameterRejected, parameter_body
from autotqft.identity.spine import abelian_automorphisms


def _reject(message):
    raise ValueError(message)


def _parameter_points_for(geometry: MATH.ElementaryTwoGroup) -> list[dict[str, Any]]:
    matrices = []
    width = geometry.dimension * geometry.dimension
    for value in range(1 << width):
        code = format(value, "0%db" % width)
        matrix = [
            list(map(int, code[start:start + geometry.dimension]))
            for start in range(0, width, geometry.dimension)]
        if MATH.symmetric_nonsingular(geometry, matrix):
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
                        "matrix": CI.copy_exact(matrix),
                        "tau_sign": tau_sign,
                        "generator_delta_signs": deltas,
                        "epsilon_sign": epsilon_sign,
                    })
    expected_count = expected_matrix_count * 2 * (
        1 << geometry.dimension) * 2
    if len(points) != expected_count:
        _reject("braided TY elementary-2 parameter denominator changed")
    return points


class _Elementary2TYContract:
    """Contract shell around the single dimension-general TY math owner."""

    def __init__(self, geometry: MATH.ElementaryTwoGroup):
        self.geometry = geometry
        token = geometry.name.lower()
        self.PARAMETER_SCHEMA = (
            "symmetry-braided-ty-%s-parameter@v1-candidate" % token)
        self.STRATUM_SCHEMA = (
            "symmetry-braided-ty-%s-stratum@v1-candidate" % token)
        self.CONSTRUCTION_SCHEMA = (
            "symmetry-braided-ty-%s-construction@v1-candidate" % token)
        self.FAMILY = (
            "braided-tambara-yamagami-%s-normal-basis@v1" % token)
        self.CONSTRUCTOR_ROUTE = (
            "braided-ty-%s-normal-basis-constructor@v1" % token)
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
            "parameter_points": CI.copy_exact(self._parameter_points()),
            "parameter_count": parameter_count,
            "symmetric_nondegenerate_bicharacter_count": matrix_count,
            "tau_sign_count": 2,
            "generator_delta_tuple_count": 1 << self.geometry.dimension,
            "epsilon_sign_count": 2,
            "normal_form_parameter_domain_exactly_enumerated": True,
            "category_equivalence_quotient_computed": False,
        }

    def stratum_document(self):
        body = self._stratum_body()
        return {
            "schema": self.STRATUM_SCHEMA,
            "stratum_id": self.FAMILY,
            "body": body,
        }

    def build_parameter(
            self, matrix, tau_sign, generator_delta_signs, epsilon_sign):
        exact_matrix = CI.copy_exact(matrix)
        exact_deltas = CI.copy_exact(generator_delta_signs)
        code = MATH.bicharacter_code(self.geometry, exact_matrix)
        if (
                type(tau_sign) is not int or tau_sign not in (-1, 1) or
                type(epsilon_sign) is not int or epsilon_sign not in (-1, 1) or
                type(exact_deltas) is not list or
                len(exact_deltas) != self.geometry.dimension or
                any(type(value) is not int or value not in (-1, 1)
                    for value in exact_deltas)):
            _reject("braided TY sign parameter is invalid")
        selected = [
            point for point in self._parameter_points()
            if point["matrix_code"] == code and
            point["tau_sign"] == tau_sign and
            point["generator_delta_signs"] == exact_deltas and
            point["epsilon_sign"] == epsilon_sign]
        if len(selected) != 1 or selected[0]["matrix"] != exact_matrix:
            _reject("braided TY parameter is outside the frozen stratum")
        return self._parameter_document(selected[0])

    def _parameter_document(self, point):
        """Encode one already-selected point, without rebuilding its whole domain."""
        body = {
            "point_ordinal": point["ordinal"],
            "family": self.FAMILY,
            "matrix_code": point["matrix_code"],
            "matrix": CI.copy_exact(point["matrix"]),
            "tau_sign": point["tau_sign"],
            "generator_delta_signs": CI.copy_exact(point["generator_delta_signs"]),
            "epsilon_sign": point["epsilon_sign"],
            "requested_output": "complete-exact-nfr-presentation@v1",
        }
        return {
            "schema": self.PARAMETER_SCHEMA,
            "body": body,
        }

    def validate_parameter(self, document):
        body = parameter_body(document, self.PARAMETER_SCHEMA, self.FAMILY)
        try:
            expected = self.build_parameter(body["matrix"], body["tau_sign"],
                                            body["generator_delta_signs"], body["epsilon_sign"])["body"]
            if any(type(body.get(k)) is not type(v) or body[k] != v for k, v in expected.items()):
                _reject("braided TY parameter differs from its mathematical coordinates")
        except (KeyError, TypeError, ValueError) as exc:
            raise ParameterRejected("invalid braided TY parameter") from exc
        return document

    def construct(self, parameter):
        coordinates = self.validate_parameter(parameter)["body"]
        body = MATH.braided_elementary_two(
            self.geometry, coordinates["matrix"], coordinates["tau_sign"],
            coordinates["generator_delta_signs"], coordinates["epsilon_sign"])
        if self.geometry is MATH.V4:
            # Existing research presentation naming, not a mathematical premise.
            checks = body["structural_checks"]
            checks["sigma3_zeta8_exponents"] = checks.pop("sigma3_root_exponents")
            checks.pop("sigma3_root_modulus")
        return {"schema": self.CONSTRUCTION_SCHEMA,
                "body": {"constructor_route": self.CONSTRUCTOR_ROUTE, **body}}

    def all_parameters(self):
        return tuple(self._parameter_document(point) for point in self._parameter_points())

    def parameter_orbits(self):
        """All parameter orbits under Aut(A), not a category/SP2 verdict.

        The full quadratic refinement determines chi by polarization.
        Pullback preserves its Gauss sum, tau and the final square-root sign,
        hence transports the complete normal-form N/F/R, not just R(a,a).
        Every selected representative still follows ordinary verification and
        identity; no claim of exhaustiveness beyond this parameter domain.
        """
        # scientific-ref:Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
        geometry = self.geometry
        orders = [2] * geometry.dimension
        labels = [geometry.label_by_bits[tuple(
            (index >> bit) & 1 for bit in range(geometry.dimension))]
            for index in range(len(geometry.group))]
        actions = tuple(abelian_automorphisms(orders))
        groups = {}
        points = self._parameter_points()
        for point in points:
            sigma = MATH.refinement_exponents(geometry, point["matrix"], point["generator_delta_signs"])
            trace = tuple(sigma[label] for label in labels)
            key = (point["tau_sign"], point["epsilon_sign"],
                   min(tuple(trace[i] for i in action) for action in actions))
            groups.setdefault(key, []).append(point["ordinal"])
        return {
            "scope": "complete-braided-ty-parameter-automorphism-orbits-only",
            "group_orders": orders, "quadratic_root_order": 8,
            "source_parameter_count": len(points),
            "automorphism_count": len(actions), "orbit_count": len(groups),
            "orbits": [{
                "orbit_ordinal": ordinal, "representative_point_ordinal": members[0],
                "member_point_ordinals": members,
            } for ordinal, members in enumerate(groups.values(), 1)],
            "complete_parameter_partition": True,
            "category_validity_established": False,
            "sp2_identity_partition_computed": False,
            "scientific_reference_id":
                "Siehler_braided_neargroup_formulas@arxiv_math_0011037v1",
        }

V4 = _Elementary2TYContract(MATH.V4)
E3 = _Elementary2TYContract(MATH.E3)


if __name__ == "__main__":
    print(CI.canonical_json(V4.stratum_document()))
