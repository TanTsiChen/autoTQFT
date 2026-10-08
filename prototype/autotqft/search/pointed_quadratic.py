"""Finite pointed proposal domains using independent exact constructions."""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import product
from typing import Any

from autotqft.completion import pointed as MATH
from autotqft.evidence import exact_json as CI
from autotqft.search.candidate import ParameterRejected, parameter_body
from autotqft.identity.spine import abelian_automorphisms

@dataclass(frozen=True)
class _Profile:
    key: str
    label: str
    parameter_schema: str
    stratum_schema: str
    construction_schema: str
    family: str
    route: str
    mathematics: MATH.Quadratic | MATH.Bicharacter
    stratum_key: str
    intended_use: str
    producer_ruleset: str
    development_controls: tuple[str, ...] = ()


class _PointedConstructor:
    """Research selection and packaging, not mathematical ownership."""

    def __init__(self, profile):
        self._profile = profile
        self.math = profile.mathematics
        self.PARAMETER_SCHEMA = profile.parameter_schema
        self.STRATUM_SCHEMA = profile.stratum_schema
        self.CONSTRUCTION_SCHEMA = profile.construction_schema
        self.FAMILY = profile.family
        self.CONSTRUCTOR_ROUTE = profile.route
        self.PRODUCER_RULESET = profile.producer_ruleset

    def _reject(self, message):
        raise ValueError(self._profile.label + " " + message)

    def stratum_document(self):
        return {"schema": self.STRATUM_SCHEMA, "stratum_id": self.FAMILY,
                "body": self._stratum_body()}

    def construct(self, parameter):
        body = self.validate_parameter(parameter)["body"]
        if isinstance(self.math, MATH.Quadratic):
            constructed = self.math.construct(body["p_parameters"], body["q01_parameter"])
            constructed["parameter_point_count"] = len(self._parameter_points())
        else:
            constructed = self.math.construct(body["matrix"])
        return {"schema": self.CONSTRUCTION_SCHEMA,
                "body": {"constructor_route": self.CONSTRUCTOR_ROUTE, **constructed}}


class PointedQuadraticConstructor(_PointedConstructor):
    SCIENTIFIC_REFERENCE_ID = MATH.SCIENTIFIC_REFERENCE_ID

    def _parameter_points(self) -> list[dict[str, Any]]:
        points = []
        for p0, p1, q01 in product(
                range(self.math.p_moduli[0]), range(self.math.p_moduli[1]),
                range(self.math.q_modulus)):
            parameters = [p0, p1]
            points.append({
                "ordinal": len(points) + 1,
                "parameter_code": self.math.parameter_code(parameters, q01),
                "p_parameters": parameters,
                "q01_parameter": q01,
                "nontrivial_associator": self.math.has_nontrivial_associator(
                    parameters),
            })
        expected = (
            self.math.p_moduli[0] * self.math.p_moduli[1] * self.math.q_modulus)
        if len(points) != expected:
            self._reject("stratum denominator changed")
        return points

    def parameter_orbits(self) -> dict[str, Any]:
        """Complete quadratic-trace parameter orbits, not verified categories.

        Use the existing exact group action and Braunling's trace formula.
        Representatives are source ordinals: the frozen parameter stratum is
        unchanged, and every proposed representative still needs full N/F/R
        construction, ordinary verification and SP2 identity.
        """
        # scientific-ref:Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1
        orders = self.math.moduli
        coordinates = [tuple(reversed(x)) for x in product(
            *(range(q) for q in reversed(orders)))]
        labels = [self.math.label_by_coordinate[x] for x in coordinates]
        permutations = tuple(abelian_automorphisms(orders))
        groups = {}
        points = self._parameter_points()
        for point in points:
            trace = tuple(self.math.r_exponent(
                point["p_parameters"], point["q01_parameter"], label, label)
                for label in labels)
            canonical = min(tuple(trace[i] for i in p) for p in permutations)
            groups.setdefault(canonical, []).append(point["ordinal"])
        return {
            "scope": "complete-quadratic-trace-parameter-orbits-only",
            "group_orders": list(orders),
            "trace_root_order": self.math.root_order,
            "source_parameter_count": len(points),
            "automorphism_count": len(permutations),
            "orbit_count": len(groups),
            "orbits": [
                {"orbit_ordinal": i, "representative_point_ordinal": members[0],
                 "member_point_ordinals": members}
                for i, members in enumerate(groups.values(), 1)],
            "complete_parameter_partition": True,
            "category_validity_established": False,
            "sp2_identity_partition_computed": False,
            "scientific_reference_id": self.SCIENTIFIC_REFERENCE_ID,
        }

    def _stratum_body(self) -> dict[str, Any]:
        points = self._parameter_points()
        body = {
            "authority": (
                "finite_source_parameter_cover_only_no_category_or_family_"
                "verdict"),
            "stratum_key": self._profile.stratum_key,
            "family": self.FAMILY,
            "group_decomposition": [
                "Z/%d" % value for value in self.math.moduli],
            "coordinate_order": ["e1", "e2"],
            "parameter_points": points,
            "parameter_count": len(points),
            "nontrivial_associator_parameter_count": sum(
                row["nontrivial_associator"] for row in points),
            "source_parameter_domain_exactly_enumerated": True,
            "automorphism_quotient_computed": False,
            "sp2_identity_partition_computed": False,
            "external_novelty_computed": False,
            "intended_use": self._profile.intended_use,
        }
        if self._profile.key == "v4":
            body["parameter_ranges"] = {
                "p_parameters": [0, 1, 2, 3],
                "q01_parameter": list(range(self.math.q_modulus)),
            }
        else:
            body["parameter_ranges"] = {
                "p_parameters_by_coordinate": [
                    list(range(modulus)) for modulus in self.math.p_moduli],
                "q01_parameter": list(range(self.math.q_modulus)),
            }
            body["label_coordinates"] = [
                {"label": label, "coordinate": list(coordinate)}
                for label, coordinate in zip(
                    self.math.labels, self.math.coordinates,
                    strict=True)
            ]
            body["development_control_parameter_codes"] = list(
                self._profile.development_controls)
            body["source_blind_search_opened"] = False
        return body

    def build_parameter(
            self, p_parameters: object,
            q01_parameter: object) -> dict[str, Any]:
        exact_p = CI.copy_exact(p_parameters)
        exact_q = CI.copy_exact(q01_parameter)
        code = self.math.parameter_code(exact_p, exact_q)
        body = {
            "family": self.FAMILY,
            "group_decomposition": [
                "Z/%d" % value for value in self.math.moduli],
            "coordinate_order": ["e1", "e2"],
            "point_ordinal": 1 + (exact_p[0] * self.math.p_moduli[1] + exact_p[1]) * self.math.q_modulus + exact_q,
            "parameter_code": code,
            "p_parameters": exact_p,
            "q01_parameter": exact_q,
            "requested_output": "complete-exact-nfr-presentation@v1",
        }
        return {
            "schema": self.PARAMETER_SCHEMA,
            "body": body,
        }

    def validate_parameter(self, document):
        body = parameter_body(document, self.PARAMETER_SCHEMA, self.FAMILY)
        try:
            expected = self.build_parameter(body["p_parameters"], body["q01_parameter"])["body"]
            if any(type(body.get(k)) is not type(v) or body[k] != v for k, v in expected.items()):
                self._reject("parameter differs from its mathematical coordinates")
        except (KeyError, TypeError, ValueError) as exc:
            raise ParameterRejected("invalid pointed quadratic parameter") from exc
        return document

    def all_parameters(self) -> tuple[dict[str, Any], ...]:
        return tuple(self.build_parameter(
            row["p_parameters"], row["q01_parameter"])
            for row in self.stratum_document()["body"]["parameter_points"])


class _BicharacterConstructor(_PointedConstructor):
    def _stratum_body(self):
        points = []
        for bits in product((0, 1), repeat=4):
            if bits[1] == bits[2]:
                continue
            points.append({"ordinal": len(points) + 1,
                "matrix_code": "".join(map(str, bits)),
                "matrix": [list(bits[:2]), list(bits[2:])]})
        return {
            "authority": "finite_binary_matrix_stratum_only_no_category_or_family_verdict",
            "stratum_key": self._profile.stratum_key,
            "family": self.FAMILY,
            "vector_space_dimension": 2,
            "matrix_entry_order": ["m00", "m01", "m10", "m11"],
            "parameter_points": points,
            "parameter_count": len(points),
            "finite_matrix_domain_exactly_enumerated": True,
            "selection_scope": "all-two-by-two-binary-matrices-with-nonsingular-symmetrization",
            "intended_use": self._profile.intended_use,
        }

    def build_parameter(self, matrix):
        matrix = CI.copy_exact(matrix)
        code = self.math.matrix_code(matrix)
        body = {
            "family": self.FAMILY,
            "vector_space_dimension": 2,
            "matrix_entry_order": ["m00", "m01", "m10", "m11"],
            "matrix_code": code,
            "matrix": matrix,
            "requested_output": "complete-exact-nfr-presentation@v1",
        }
        return {"schema": self.PARAMETER_SCHEMA,
                "body": body}

    def validate_parameter(self, document):
        body = parameter_body(document, self.PARAMETER_SCHEMA, self.FAMILY)
        try:
            expected = self.build_parameter(body["matrix"])["body"]
            if any(type(body.get(k)) is not type(v) or body[k] != v for k, v in expected.items()):
                self._reject("parameter differs from its mathematical coordinates")
        except (KeyError, TypeError, ValueError) as exc:
            raise ParameterRejected("invalid bicharacter parameter") from exc
        return document

    def all_parameters(self):
        return tuple(self.build_parameter(row["matrix"])
                     for row in self.stratum_document()["body"]["parameter_points"])


V4 = PointedQuadraticConstructor(_Profile(
    key="v4",
    label="pointed quadratic V4",
    parameter_schema=(
        "symmetry-pointed-quadratic-form-v4-parameter@v1-candidate"),
    stratum_schema=(
        "symmetry-pointed-quadratic-form-v4-stratum@v1-candidate"),
    construction_schema=(
        "symmetry-pointed-quadratic-form-v4-construction@v1-candidate"),
    family="pointed-braided-v4-abelian-quadratic-form@v1",
    route="pointed-v4-quadratic-form-constructor@v1",
    mathematics=MATH.V4,
    stratum_key="v4-abelian-quadratic-form-32-point-calibration@v1",
    intended_use="bounded-complete-category-compiler-and-dedup-calibration",
    producer_ruleset="v4-quadratic-form-lexicographic@v1",
))

BICHARACTER = _BicharacterConstructor(replace(
    V4._profile,
    key="bicharacter-v4", label="pointed V4 sign bicharacter",
    parameter_schema="symmetry-pointed-bicharacter-parameter@v1-candidate",
    stratum_schema="symmetry-pointed-bicharacter-stratum@v1-candidate",
    construction_schema="symmetry-pointed-bicharacter-construction@v1-candidate",
    family="strict-pointed-v4-trivial-associator-sign-bicharacter@v1",
    route="pointed-v4-sign-bicharacter-constructor@v1",
    stratum_key="v4-nondegenerate-sign-bicharacter-calibration@v1",
    intended_use="fast-matched-proposal-method-calibration-not-discovery-claim",
    mathematics=MATH.BICHARACTER,
    producer_ruleset="deterministic-v4-bicharacter-enumeration@v1",
))


Z2_Z4 = PointedQuadraticConstructor(_Profile(
    key="z2-z4",
    label="pointed quadratic Z2 x Z4",
    parameter_schema=(
        "symmetry-pointed-quadratic-form-z2-z4-parameter@v1-candidate"),
    stratum_schema=(
        "symmetry-pointed-quadratic-form-z2-z4-stratum@v1-candidate"),
    construction_schema=(
        "symmetry-pointed-quadratic-form-z2-z4-construction@v1-candidate"),
    family="pointed-braided-z2-z4-abelian-quadratic-form@v1",
    route="pointed-z2-z4-quadratic-form-constructor@v1",
    mathematics=MATH.Z2_Z4,
    stratum_key=(
        "z2-z4-abelian-quadratic-form-64-point-pre-s2-domain@v1"),
    intended_use=(
        "pre-s2-complete-category-constructor-domain-not-opened-search"),
    producer_ruleset="z2-z4-quadratic-form-lexicographic@v1",
    development_controls=("p11-q1",),
))


Z3_Z3 = PointedQuadraticConstructor(_Profile(
    key="z3-z3",
    label="pointed quadratic Z3 x Z3",
    parameter_schema=(
        "symmetry-pointed-quadratic-form-z3-z3-parameter@v1-candidate"),
    stratum_schema=(
        "symmetry-pointed-quadratic-form-z3-z3-stratum@v1-candidate"),
    construction_schema=(
        "symmetry-pointed-quadratic-form-z3-z3-construction@v1-candidate"),
    family="pointed-braided-z3-z3-abelian-quadratic-form@v1",
    route="pointed-z3-z3-quadratic-form-constructor@v1",
    mathematics=MATH.Z3_Z3,
    stratum_key="z3-z3-abelian-quadratic-form-27-point-pre-s3-domain@v1",
    intended_use="pre-s3-complete-category-feasibility-not-opened-search",
    producer_ruleset="z3-z3-quadratic-form-lexicographic@v1",
    development_controls=("p11-q0",),
))


if __name__ == "__main__":
    print(CI.canonical_json({
        "v4": V4.stratum_document(),
        "z2_z4": Z2_Z4.stratum_document(),
    }))
