#!/usr/bin/env python3
"""Bounded pointed Z3 x Z3 quadratic-form constructor profile.

The established two-factor constructor owns the Braunling formula and exact
structural checks. This adapter supplies one odd-order profile and the only
new scalar representation it needs: primitive third roots. It does not modify
the source-bound V4/Z2 x Z4 owner or open a campaign.
"""

from math import gcd, lcm

from . import pointed_quadratic as CORE


class _Z3Z3Constructor(CORE.PointedQuadraticConstructor):
    """Reuse the existing formula without changing its frozen even profiles."""

    def __init__(self, profile):
        self._profile = profile
        self.PARAMETER_SCHEMA = profile.parameter_schema
        self.STRATUM_SCHEMA = profile.stratum_schema
        self.RULESET_SCHEMA = profile.ruleset_schema
        self.CONSTRUCTION_SCHEMA = profile.construction_schema
        self.FAMILY = profile.family
        self.CONSTRUCTOR_ROUTE = profile.route
        self.PRODUCER_RULESET = profile.producer_ruleset
        self.SCIENTIFIC_REFERENCE_ID = CORE.SCIENTIFIC_REFERENCE_ID
        self._FALSE_AUTHORITIES = CORE._FALSE_AUTHORITIES
        self._coordinate_by_label = dict(zip(
            profile.labels, profile.coordinates, strict=True))
        self._label_by_coordinate = dict(zip(
            profile.coordinates, profile.labels, strict=True))
        if (
                len(self._coordinate_by_label) != len(profile.labels) or
                len(self._label_by_coordinate) != len(profile.coordinates) or
                profile.coordinates[0] != (0, 0) or
                len(profile.labels) != profile.moduli[0] * profile.moduli[1]):
            raise CORE.PointedQuadraticRejected(
                profile.label + " group labels do not form the declared group")
        self._p_moduli = tuple(gcd(n * n, 2 * n) for n in profile.moduli)
        self._q_modulus = gcd(*profile.moduli)
        self._root_order = lcm(*self._p_moduli, self._q_modulus)
        if self._root_order != 3:
            raise CORE.PointedQuadraticRejected(
                profile.label + " exact root order changed")

    def _root(self, exponent):
        selected = exponent % 3
        if selected == 0:
            return {"rat": [1, 1]}
        return {
            "coeffs": [1, 1, 1],
            "root_order": "real_imag_lex_exact@v1",
            "root_index": {1: 2, 2: 1}[selected],
        }

    def _implementation_files(self):
        return (
            "prototype/autotqft/search/pointed_quadratic_z3_z3.py",
            "prototype/autotqft/search/pointed_quadratic.py",
            "prototype/schemas/" + self._profile.schema_file,
            "prototype/autotqft/verification/scalar_spec.py",
            "prototype/schemas/spec_v3.schema.json",
            "prototype/autotqft/evidence/exact_json.py",
            "prototype/autotqft/evidence/reference.py",
        )


CONSTRUCTOR = _Z3Z3Constructor(CORE._Profile(
    key="z3-z3",
    label="pointed quadratic Z3 x Z3",
    parameter_schema=(
        "symmetry-pointed-quadratic-form-z3-z3-parameter@v1-candidate"),
    stratum_schema=(
        "symmetry-pointed-quadratic-form-z3-z3-stratum@v1-candidate"),
    ruleset_schema=(
        "symmetry-pointed-quadratic-form-z3-z3-ruleset@v1-candidate"),
    construction_schema=(
        "symmetry-pointed-quadratic-form-z3-z3-construction@v1-candidate"),
    parameter_prefix=(
        "symmetry-pointed-quadratic-form-z3-z3-parameter-sha256-"),
    stratum_prefix=(
        "symmetry-pointed-quadratic-form-z3-z3-stratum-sha256-"),
    ruleset_prefix=(
        "symmetry-pointed-quadratic-form-z3-z3-ruleset-sha256-"),
    construction_prefix=(
        "symmetry-pointed-quadratic-form-z3-z3-construction-sha256-"),
    component_prefix="pointed-quadratic-z3-z3-component",
    domain=b"autoTQFT\0symmetry-pointed-quadratic-form-z3-z3@v1\0",
    family="pointed-braided-z3-z3-abelian-quadratic-form@v1",
    route="pointed-z3-z3-quadratic-form-constructor@v1",
    schema_file=(
        "symmetry_pointed_quadratic_form_z3_z3_parameter_v1_candidate."
        "schema.json"),
    moduli=(3, 3),
    labels=(
        "0", "e1", "2e1", "e2", "2e2", "e1+e2", "e1+2e2",
        "2e1+e2", "2e1+2e2"),
    coordinates=(
        (0, 0), (1, 0), (2, 0), (0, 1), (0, 2), (1, 1), (1, 2),
        (2, 1), (2, 2)),
    stratum_key="z3-z3-abelian-quadratic-form-27-point-pre-s3-domain@v1",
    intended_use="pre-s3-complete-category-feasibility-not-opened-search",
    ring="pointed-z3-z3-group-law",
    category_prefix="pointed-z3-z3-quadratic-form-",
    producer_ruleset="z3-z3-quadratic-form-lexicographic@v1",
    development_controls=("p11-q0",),
))
