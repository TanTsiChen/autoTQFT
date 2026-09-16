#!/usr/bin/env python3
"""Exact pointed-braided constructors for two-factor finite abelian groups.

The three quadratic profiles specialize Braunling's exponential abelian
3-cocycle formula: ``V4`` (32 parameters), ``Z2_Z4`` (64), and ``Z3_Z3`` (27).
These bounded domains do not open a search campaign. A compact parameter
deterministically materializes every exact
``N/F/R`` coordinate; validity, identity, novelty, and product authority stay
in their existing downstream owners. The eight strict V4 sign-bicharacter
matrices retain their distinct parameter description and original gauge;
they share only the exact pointed presentation and document machinery.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
import functools
import hashlib
from itertools import product
from math import gcd, lcm
from pathlib import Path
from types import MappingProxyType
from typing import Any

import jsonschema

from autotqft.evidence import exact_json as CI
from autotqft.evidence import reference as REFERENCE
from autotqft.identity.spine import abelian_automorphisms
from autotqft.verification import scalar_spec as SPEC


SCIENTIFIC_REFERENCE_ID = (
    "Braunling_pointed_braided_quadratic_cocycle@arxiv_2005_05243v1")
_PROTOTYPE = Path(__file__).resolve().parents[2]
_ROOT = _PROTOTYPE.parent
_ONE = {"rat": [1, 1]}
_MINUS_ONE = {"rat": [-1, 1]}
_I = {
    "coeffs": [1, 0, 1],
    "root_order": "real_imag_lex_exact@v1",
    "root_index": 2,
}
_MINUS_I = {**_I, "root_index": 1}
_ZETA8_ROOT_INDEX = {5: 1, 3: 2, 7: 3, 1: 4}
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


class PointedConstructionRejected(ValueError):
    """A parameter, formula, construction, or exact output changed."""


def _copy_exact(value: object):
    try:
        return CI.loads_exact_json(CI.canonical_bytes(value).decode("utf-8"))
    except (TypeError, UnicodeError, ValueError) as exc:
        raise PointedConstructionRejected(
            "pointed quadratic value is not exact JSON") from exc


def _sha256(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class _Profile:
    key: str
    label: str
    parameter_schema: str
    stratum_schema: str
    ruleset_schema: str
    construction_schema: str
    parameter_prefix: str
    stratum_prefix: str
    ruleset_prefix: str
    construction_prefix: str
    component_prefix: str
    domain: bytes
    family: str
    route: str
    schema_file: str
    moduli: tuple[int, int]
    labels: tuple[str, ...]
    coordinates: tuple[tuple[int, int], ...]
    stratum_key: str
    intended_use: str
    ring: str
    category_prefix: str
    producer_ruleset: str
    development_controls: tuple[str, ...] = ()
    parameter_code_field: str = "parameter_code"
    component_tag: str | None = None


class _PointedConstructor:
    """Shared exact pointed presentation and proposal-document ownership."""

    def __init__(self, profile: _Profile):
        self._profile = profile
        self.PARAMETER_SCHEMA = profile.parameter_schema
        self.STRATUM_SCHEMA = profile.stratum_schema
        self.RULESET_SCHEMA = profile.ruleset_schema
        self.CONSTRUCTION_SCHEMA = profile.construction_schema
        self.FAMILY = profile.family
        self.CONSTRUCTOR_ROUTE = profile.route
        self.PRODUCER_RULESET = profile.producer_ruleset
        self._FALSE_AUTHORITIES = _FALSE_AUTHORITIES
        self._coordinate_by_label = dict(zip(
            profile.labels, profile.coordinates, strict=True))
        self._label_by_coordinate = dict(zip(
            profile.coordinates, profile.labels, strict=True))
        if (
                len(self._coordinate_by_label) != len(profile.labels) or
                len(self._label_by_coordinate) != len(profile.coordinates) or
                profile.coordinates[0] != (0, 0) or
                len(profile.labels) != profile.moduli[0] * profile.moduli[1]):
            raise PointedConstructionRejected(
                profile.label + " group labels do not form the declared group")

    def _reject(self, message: str) -> None:
        raise PointedConstructionRejected(self._profile.label + " " + message)

    def _content_id(self, prefix: str, kind: str, body: object) -> str:
        return prefix + _sha256(
            self._profile.domain + kind.encode("ascii") + b"\0" +
            CI.canonical_bytes(body))

    @staticmethod
    def _reference(document: dict[str, Any], id_field: str, schema: str):
        raw = CI.canonical_bytes(document)
        return REFERENCE.build(document[id_field], schema, raw), raw

    def stratum_document(self) -> dict[str, Any]:
        body = self._stratum_body()
        return {
            "schema": self.STRATUM_SCHEMA,
            "stratum_id": self._content_id(
                self._profile.stratum_prefix, "STRATUM", body),
            "body": body,
        }

    def validate_stratum(self, document: object) -> dict[str, Any]:
        exact = _copy_exact(document)
        if (
                type(exact) is not dict or
                set(exact) != {"schema", "stratum_id", "body"} or
                exact.get("schema") != self.STRATUM_SCHEMA or
                exact.get("body") != self._stratum_body() or
                exact.get("stratum_id") != self._content_id(
                    self._profile.stratum_prefix, "STRATUM",
                    exact.get("body"))):
            self._reject("stratum changed")
        return exact

    def _component_reference(self, relative: str):
        try:
            raw = (_ROOT / relative).read_bytes()
        except OSError as exc:
            raise PointedConstructionRejected(
                self._profile.label +
                " implementation component is unavailable") from exc
        suffix = relative.rsplit(".", 1)[-1]
        schema = (
            "json-schema-source@v1" if suffix == "json" else
            "python-source@v1")
        media_type = "application/json" if suffix == "json" else "text/plain"
        digest = _sha256(CI.canonical_bytes([
            self._profile.component_tag or self._profile.component_prefix,
            relative, len(raw), _sha256(raw),
        ]))
        return REFERENCE.build(
            self._profile.component_prefix + "-sha256-" + digest,
            schema, raw, media_type=media_type), raw

    def _implementation_files(self) -> tuple[str, ...]:
        return (
            "prototype/autotqft/search/pointed_quadratic.py",
            "prototype/schemas/" + self._profile.schema_file,
            "prototype/autotqft/verification/scalar_spec.py",
            "prototype/schemas/spec_v3.schema.json",
            "prototype/autotqft/evidence/exact_json.py",
            "prototype/autotqft/evidence/reference.py",
        )

    def _ruleset_body(self) -> dict[str, Any]:
        components = []
        for relative in self._implementation_files():
            reference, _raw = self._component_reference(relative)
            components.append({"logical_name": relative, "artifact": reference})
        components.sort(key=lambda row: row["logical_name"])
        return {
            "authority": "deterministic_coordinate_constructor_no_validity_or_writer",
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            "family": self.FAMILY,
            "parameter_schema": self.PARAMETER_SCHEMA,
            "output_profile": "complete-exact-nfr-presentation@v1",
            **self._formula_description(),
            "components": components,
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }

    def ruleset_document(self) -> dict[str, Any]:
        body = self._ruleset_body()
        return {
            "schema": self.RULESET_SCHEMA,
            "ruleset_id": self._content_id(
                self._profile.ruleset_prefix, "RULESET", body),
            "body": body,
        }

    def validate_ruleset(self, document: object) -> dict[str, Any]:
        exact = _copy_exact(document)
        if (
                type(exact) is not dict or
                set(exact) != {"schema", "ruleset_id", "body"} or
                exact.get("schema") != self.RULESET_SCHEMA or
                exact.get("body") != self._ruleset_body() or
                exact.get("ruleset_id") != self._content_id(
                    self._profile.ruleset_prefix, "RULESET",
                    exact.get("body"))):
            self._reject("ruleset changed")
        return exact

    @functools.cached_property
    def _parameter_validator(self):
        try:
            schema = CI.loads_exact_json(
                (_PROTOTYPE / "schemas" /
                 self._profile.schema_file).read_text(encoding="utf-8"))
            jsonschema.Draft202012Validator.check_schema(schema)
        except (OSError, TypeError, UnicodeError, ValueError,
                jsonschema.SchemaError) as exc:
            raise PointedConstructionRejected(
                self._profile.label +
                " parameter schema is unavailable") from exc
        return jsonschema.Draft202012Validator(schema)

    def _add(self, left: str, right: str) -> str:
        x = self._coordinate_by_label[left]
        y = self._coordinate_by_label[right]
        result = tuple(
            (a + b) % modulus for a, b, modulus in zip(
                x, y, self._profile.moduli, strict=True))
        return self._label_by_coordinate[result]

    def _constructed_spec(self, parameter: dict[str, Any]) -> dict[str, Any]:
        body = parameter["body"]
        group = self._profile.labels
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
            "ring": self._profile.ring,
            "cat": self._profile.category_prefix + body[self._profile.parameter_code_field],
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
                self._profile.label +
                " constructor emitted invalid spec@v3") from exc
        counts = (len(group) ** 2, (len(group) - 1) ** 3,
                  (len(group) - 1) ** 2)
        if (len(spec["N"]), len(spec["F"]), len(spec["R"])) != counts:
            self._reject("coordinate denominator changed")
        return spec

    def _construction_document(
            self, parameter: dict[str, Any]) -> dict[str, Any]:
        spec = self._constructed_spec(parameter)
        stratum = self.stratum_document()
        ruleset = self.ruleset_document()
        parameter_reference, _ = self._reference(
            parameter, "parameter_id", self.PARAMETER_SCHEMA)
        stratum_reference, _ = self._reference(
            stratum, "stratum_id", self.STRATUM_SCHEMA)
        ruleset_reference, _ = self._reference(
            ruleset, "ruleset_id", self.RULESET_SCHEMA)
        body = {
            "authority": (
                "deterministic_complete_coordinate_materialization_no_verdict"),
            "parameter": parameter_reference,
            "stratum": stratum_reference,
            "ruleset": ruleset_reference,
            "constructor_route": self.CONSTRUCTOR_ROUTE,
            **{key: value for key, value in ruleset["body"].items()
               if key == "scientific_sources"},
            "structural_checks": self._structural_checks(parameter, spec),
            "spec": spec,
            "coordinate_closure": "complete-exact-nfr-materialized-unverified",
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }
        return {
            "schema": self.CONSTRUCTION_SCHEMA,
            "construction_id": self._content_id(
                self._profile.construction_prefix, "CONSTRUCTION", body),
            "body": body,
        }

    def construct(self, parameter: object) -> dict[str, Any]:
        exact = self.validate_parameter(parameter)
        return self._construction_document(exact)

    def validate_construction(
            self, document: object, *,
            parameter: object | None = None) -> dict[str, Any]:
        exact = _copy_exact(document)
        if (
                type(exact) is not dict or
                set(exact) != {"schema", "construction_id", "body"} or
                exact.get("schema") != self.CONSTRUCTION_SCHEMA or
                exact.get("construction_id") != self._content_id(
                    self._profile.construction_prefix, "CONSTRUCTION",
                    exact.get("body"))):
            self._reject("construction identity changed")
        if parameter is None:
            self._reject("construction validation requires its exact parameter")
        exact_parameter = self.validate_parameter(parameter)
        if exact != self._construction_document(exact_parameter):
            self._reject("construction changed")
        return exact

    def parameter_reference(self, parameter: object):
        exact = self.validate_parameter(parameter)
        return self._reference(exact, "parameter_id", self.PARAMETER_SCHEMA)

    def stratum_reference(self):
        return self._reference(
            self.stratum_document(), "stratum_id", self.STRATUM_SCHEMA)

    def ruleset_reference(self):
        return self._reference(
            self.ruleset_document(), "ruleset_id", self.RULESET_SCHEMA)

    def construction_reference(self, construction: object, *, parameter: object):
        exact = self.validate_construction(construction, parameter=parameter)
        return self._reference(
            exact, "construction_id", self.CONSTRUCTION_SCHEMA)


class PointedQuadraticConstructor(_PointedConstructor):
    """Braunling quadratic parameters with their explicit associator and braiding."""

    def __init__(self, profile: _Profile):
        super().__init__(profile)
        self.SCIENTIFIC_REFERENCE_ID = SCIENTIFIC_REFERENCE_ID
        self._p_moduli = tuple(gcd(n * n, 2 * n) for n in profile.moduli)
        self._q_modulus = gcd(*profile.moduli)
        self._root_order = lcm(*self._p_moduli, self._q_modulus)
        if self._root_order not in (3, 4, 8):
            raise PointedConstructionRejected(
                profile.label + " exact root order is unsupported")

    def _parameter_code(self, p_parameters: object, q01_parameter: object):
        if (
                type(p_parameters) is not list or len(p_parameters) != 2 or
                any(type(value) is not int or not 0 <= value < modulus
                    for value, modulus in zip(
                        p_parameters, self._p_moduli, strict=True)) or
                type(q01_parameter) is not int or
                not 0 <= q01_parameter < self._q_modulus):
            self._reject("parameters are outside their finite ranges")
        return "p%d%d-q%d" % (
            p_parameters[0], p_parameters[1], q01_parameter)

    def _has_nontrivial_associator(self, p_parameters: list[int]) -> bool:
        for index, modulus in enumerate(self._profile.moduli):
            exponent = (
                p_parameters[index] * modulus * self._root_order //
                self._p_moduli[index])
            if exponent % self._root_order:
                return True
        return False

    def _parameter_points(self) -> list[dict[str, Any]]:
        points = []
        for p0, p1, q01 in product(
                range(self._p_moduli[0]), range(self._p_moduli[1]),
                range(self._q_modulus)):
            parameters = [p0, p1]
            points.append({
                "ordinal": len(points) + 1,
                "parameter_code": self._parameter_code(parameters, q01),
                "p_parameters": parameters,
                "q01_parameter": q01,
                "nontrivial_associator": self._has_nontrivial_associator(
                    parameters),
            })
        expected = (
            self._p_moduli[0] * self._p_moduli[1] * self._q_modulus)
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
        orders = self._profile.moduli
        coordinates = [tuple(reversed(x)) for x in product(
            *(range(q) for q in reversed(orders)))]
        labels = [self._label_by_coordinate[x] for x in coordinates]
        permutations = tuple(abelian_automorphisms(orders))
        groups = {}
        points = self._parameter_points()
        for point in points:
            trace = tuple(self._r_exponent(
                point["p_parameters"], point["q01_parameter"], label, label)
                for label in labels)
            canonical = min(tuple(trace[i] for i in p) for p in permutations)
            groups.setdefault(canonical, []).append(point["ordinal"])
        return {
            "scope": "complete-quadratic-trace-parameter-orbits-only",
            "group_orders": list(orders),
            "trace_root_order": self._root_order,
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
                "Z/%d" % value for value in self._profile.moduli],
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
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }
        if self._profile.key == "v4":
            body["parameter_ranges"] = {
                "p_parameters": [0, 1, 2, 3],
                "q01_parameter": list(range(self._q_modulus)),
            }
        else:
            body["parameter_ranges"] = {
                "p_parameters_by_coordinate": [
                    list(range(modulus)) for modulus in self._p_moduli],
                "q01_parameter": list(range(self._q_modulus)),
            }
            body["label_coordinates"] = [
                {"label": label, "coordinate": list(coordinate)}
                for label, coordinate in zip(
                    self._profile.labels, self._profile.coordinates,
                    strict=True)
            ]
            body["development_control_parameter_codes"] = list(
                self._profile.development_controls)
            body["source_blind_search_opened"] = False
        return body

    def _scientific_sources(self) -> list[dict[str, Any]]:
        group = "G=" + " x ".join(
            "Z/%d" % value for value in self._profile.moduli)
        applicability = (
            group + ", p coordinates range over Z/" +
            " and Z/".join(str(value) for value in self._p_moduli) +
            (", q01 ranges over Z/%d, and group coordinates use least "
             "nonnegative representatives" % self._q_modulus))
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

    def _formula_description(self) -> dict[str, Any]:
        d0, d1 = self._p_moduli
        return {
            "group_law": "componentwise-addition-over-z%d-z%d" % (
                self._profile.moduli[0], self._profile.moduli[1]),
            "parameter_point_count": len(self._parameter_points()),
            "associator_formula": (
                "F(x,y,z)=product_i exp(2*pi*i*p_i*x_i*"
                "(y_i+z_i-[y_i+z_i]_n_i)/d_i), d=(%d,%d)" %
                (d0, d1)),
            "braiding_formula": (
                "R(x,y)=exp(2*pi*i*(sum_i p_i*x_i*y_i/d_i+"
                "q01*x_0*y_1/%d))" % self._q_modulus),
            "scientific_sources": self._scientific_sources(),
        }

    def build_parameter(
            self, p_parameters: object,
            q01_parameter: object) -> dict[str, Any]:
        exact_p = _copy_exact(p_parameters)
        exact_q = _copy_exact(q01_parameter)
        code = self._parameter_code(exact_p, exact_q)
        stratum = self.stratum_document()
        row = next((point for point in stratum["body"]["parameter_points"]
                    if point["parameter_code"] == code), None)
        if row is None:
            self._reject("parameter is outside the stratum")
        body = {
            "authority": (
                "untrusted_symmetry_parameter_only_no_verdict_no_writer"),
            "stratum_id": stratum["stratum_id"],
            "family": self.FAMILY,
            "group_decomposition": [
                "Z/%d" % value for value in self._profile.moduli],
            "coordinate_order": ["e1", "e2"],
            "point_ordinal": row["ordinal"],
            "parameter_code": code,
            "p_parameters": exact_p,
            "q01_parameter": exact_q,
            "requested_output": "complete-exact-nfr-presentation@v1",
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }
        return {
            "schema": self.PARAMETER_SCHEMA,
            "parameter_id": self._content_id(
                self._profile.parameter_prefix, "PARAMETER", body),
            "body": body,
        }

    def validate_parameter(self, document: object) -> dict[str, Any]:
        exact = _copy_exact(document)
        try:
            self._parameter_validator.validate(exact)
        except jsonschema.ValidationError as exc:
            raise PointedConstructionRejected(
                self._profile.label +
                " parameter fails its strict schema") from exc
        body = exact["body"]
        code = self._parameter_code(
            body["p_parameters"], body["q01_parameter"])
        stratum = self.stratum_document()
        allowed = {
            row["parameter_code"]: row
            for row in stratum["body"]["parameter_points"]
        }
        row = allowed.get(code)
        if (
                exact["parameter_id"] != self._content_id(
                    self._profile.parameter_prefix, "PARAMETER", body) or
                body["stratum_id"] != stratum["stratum_id"] or
                body["family"] != self.FAMILY or
                body["parameter_code"] != code or row is None or
                body["point_ordinal"] != row["ordinal"] or
                body["p_parameters"] != row["p_parameters"] or
                body["q01_parameter"] != row["q01_parameter"] or
                body["authorities"] != dict(_FALSE_AUTHORITIES)):
            self._reject("parameter is outside the frozen stratum")
        return exact

    def _root(self, exponent: int) -> dict[str, Any]:
        selected = exponent % self._root_order
        if selected == 0:
            return _copy_exact(_ONE)
        if self._root_order == 3:
            return {
                "coeffs": [1, 1, 1],
                "root_order": "real_imag_lex_exact@v1",
                "root_index": {1: 2, 2: 1}[selected],
            }
        if selected == self._root_order // 2:
            return _copy_exact(_MINUS_ONE)
        if self._root_order == 4:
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
        x_coordinate = self._coordinate_by_label[x]
        y_coordinate = self._coordinate_by_label[y]
        z_coordinate = self._coordinate_by_label[z]
        exponent = 0
        for index, modulus in enumerate(self._profile.moduli):
            unreduced = y_coordinate[index] + z_coordinate[index]
            carry = unreduced - (unreduced % modulus)
            exponent += (
                p_parameters[index] * x_coordinate[index] * carry *
                self._root_order // self._p_moduli[index])
        return exponent % self._root_order

    def _r_exponent(
            self, p_parameters: list[int], q01_parameter: int,
            x: str, y: str) -> int:
        xc = self._coordinate_by_label[x]
        yc = self._coordinate_by_label[y]
        exponent = sum(
            p_parameters[index] * xc[index] * yc[index] *
            self._root_order // self._p_moduli[index]
            for index in range(2))
        exponent += (
            q01_parameter * xc[0] * yc[1] * self._root_order //
            self._q_modulus)
        return exponent % self._root_order

    def _structural_checks(
            self, parameter: dict[str, Any],
            spec: dict[str, Any]) -> dict[str, Any]:
        body = parameter["body"]
        p_parameters = body["p_parameters"]
        q01_parameter = body["q01_parameter"]
        group = self._profile.labels
        nonunit = group[1:]
        counts = {
            "group_product_checks": 0,
            "associativity_checks": 0,
            "normalized_cocycle_checks": 0,
            "normalized_braiding_checks": 0,
            "pentagon_cocycle_checks": 0,
            "left_hexagon_checks": 0,
            "right_hexagon_checks": 0,
        }
        unit = group[0]
        for a in group:
            for b in group:
                product_label = self._add(a, b)
                if [a, b, product_label, 1] not in spec["N"]:
                    self._reject("fusion table changed")
                counts["group_product_checks"] += 1
                if (
                        self._r_exponent(
                            p_parameters, q01_parameter, unit, a) or
                        self._r_exponent(
                            p_parameters, q01_parameter, a, unit)):
                    self._reject("braiding lost normalization")
                counts["normalized_braiding_checks"] += 2
                for c in group:
                    if self._add(product_label, c) != self._add(
                            a, self._add(b, c)):
                        self._reject("group law lost associativity")
                    counts["associativity_checks"] += 1
                    if any((
                            self._f_exponent(p_parameters, unit, b, c),
                            self._f_exponent(p_parameters, a, unit, c),
                            self._f_exponent(p_parameters, a, b, unit))):
                        self._reject("cocycle lost normalization")
                    counts["normalized_cocycle_checks"] += 3
                    left = (
                        self._r_exponent(
                            p_parameters, q01_parameter,
                            self._add(a, b), c) -
                        self._r_exponent(
                            p_parameters, q01_parameter, a, c) -
                        self._r_exponent(
                            p_parameters, q01_parameter, b, c) +
                        self._f_exponent(p_parameters, a, c, b) -
                        self._f_exponent(p_parameters, a, b, c) -
                        self._f_exponent(p_parameters, c, a, b)
                    ) % self._root_order
                    if left:
                        self._reject("left hexagon formula changed")
                    counts["left_hexagon_checks"] += 1
                    right = (
                        self._r_exponent(
                            p_parameters, q01_parameter,
                            a, self._add(b, c)) -
                        self._r_exponent(
                            p_parameters, q01_parameter, a, b) -
                        self._r_exponent(
                            p_parameters, q01_parameter, a, c) +
                        self._f_exponent(p_parameters, a, b, c) +
                        self._f_exponent(p_parameters, b, c, a) -
                        self._f_exponent(p_parameters, b, a, c)
                    ) % self._root_order
                    if right:
                        self._reject("right hexagon formula changed")
                    counts["right_hexagon_checks"] += 1
                    for d in group:
                        cocycle = (
                            self._f_exponent(p_parameters, b, c, d) +
                            self._f_exponent(
                                p_parameters, a, self._add(b, c), d) +
                            self._f_exponent(p_parameters, a, b, c) -
                            self._f_exponent(
                                p_parameters, self._add(a, b), c, d) -
                            self._f_exponent(
                                p_parameters, a, b, self._add(c, d))
                        ) % self._root_order
                        if cocycle:
                            self._reject("cocycle pentagon changed")
                        counts["pentagon_cocycle_checks"] += 1
        for a in nonunit:
            for b in nonunit:
                for c in nonunit:
                    key = "|".join((
                        a, b, c, self._add(self._add(a, b), c),
                        self._add(a, b), self._add(b, c)))
                    if spec["F"][key] != self._root(
                            self._f_exponent(p_parameters, a, b, c)):
                        self._reject("F materialization changed")
                r_key = "|".join((a, b, self._add(a, b)))
                if spec["R"][r_key] != self._root(
                        self._r_exponent(
                            p_parameters, q01_parameter, a, b)):
                    self._reject("R materialization changed")
        nontrivial_f = sum(value != _ONE for value in spec["F"].values())
        expected_nontrivial = self._has_nontrivial_associator(p_parameters)
        if (nontrivial_f > 0) != expected_nontrivial:
            self._reject("associator profile changed")
        trace_key = "quadratic_trace_zeta%d_exponents" % self._root_order
        return {
            "group_order": len(group),
            **counts,
            trace_key: [
                self._r_exponent(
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

    def all_parameters(self) -> tuple[dict[str, Any], ...]:
        return tuple(self.build_parameter(
            row["p_parameters"], row["q01_parameter"])
            for row in self.stratum_document()["body"]["parameter_points"])

    def _f_value(self, body, a, b, c):
        return self._root(self._f_exponent(body["p_parameters"], a, b, c))

    def _r_value(self, body, a, b):
        return self._root(self._r_exponent(body["p_parameters"], body["q01_parameter"], a, b))


class _BicharacterConstructor(_PointedConstructor):
    """The eight original V4 sign matrices, without changing their gauge."""

    def _matrix_code(self, matrix):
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
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }

    def _formula_description(self):
        return {"group_law": "componentwise-addition-over-f2",
                "associator_formula": "F(a,b,c)=1",
                "braiding_formula": "R(a,b)=(-1)^(a-transpose-M-b)"}

    def build_parameter(self, matrix):
        matrix = _copy_exact(matrix)
        code = self._matrix_code(matrix)
        body = {
            "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
            "stratum_id": self.stratum_document()["stratum_id"],
            "family": self.FAMILY,
            "vector_space_dimension": 2,
            "matrix_entry_order": ["m00", "m01", "m10", "m11"],
            "matrix_code": code,
            "matrix": matrix,
            "requested_output": "complete-exact-nfr-presentation@v1",
            "scientific_verdict": "NONE",
            "authorities": dict(_FALSE_AUTHORITIES),
        }
        return {"schema": self.PARAMETER_SCHEMA,
                "parameter_id": self._content_id(self._profile.parameter_prefix, "PARAMETER", body),
                "body": body}

    def validate_parameter(self, document):
        exact = _copy_exact(document)
        try:
            self._parameter_validator.validate(exact)
        except jsonschema.ValidationError as exc:
            raise PointedConstructionRejected("bicharacter parameter fails its strict schema") from exc
        if exact != self.build_parameter(exact["body"]["matrix"]):
            self._reject("parameter is outside the frozen stratum")
        return exact

    def _sign(self, matrix, left, right):
        a, b = self._coordinate_by_label[left], self._coordinate_by_label[right]
        exponent = sum(a[i] * matrix[i][j] * b[j] for i in range(2) for j in range(2))
        return -1 if exponent % 2 else 1

    def _f_value(self, body, a, b, c):
        return {"rat": [1, 1]}

    def _r_value(self, body, a, b):
        return {"rat": [self._sign(body["matrix"], a, b), 1]}

    def _structural_checks(self, parameter, spec):
        matrix = parameter["body"]["matrix"]
        group_product_checks = associativity_checks = left_checks = right_checks = 0
        for a in self._profile.labels:
            for b in self._profile.labels:
                ab = self._add(a, b)
                if [a, b, ab, 1] not in spec["N"]:
                    self._reject("fusion table changed its V4 group law")
                group_product_checks += 1
                for c in self._profile.labels:
                    if self._add(ab, c) != self._add(a, self._add(b, c)):
                        self._reject("V4 group law lost associativity")
                    associativity_checks += 1
                    if self._sign(matrix, ab, c) != self._sign(matrix, a, c) * self._sign(matrix, b, c):
                        self._reject("sign table is not multiplicative in its first input")
                    left_checks += 1
                    if self._sign(matrix, a, self._add(b, c)) != self._sign(matrix, a, b) * self._sign(matrix, a, c):
                        self._reject("sign table is not multiplicative in its second input")
                    right_checks += 1
        symmetrized = [[matrix[i][j] ^ matrix[j][i] for j in range(2)] for i in range(2)]
        # For this 2x2 alternating matrix, no general row reduction is needed.
        rank = 2 if symmetrized[0][1] else 0
        if rank != 2:
            self._reject("nonsingular stratum acquired a singular monodromy form")
        return {
            "group_order": 4,
            "group_product_checks": group_product_checks,
            "associativity_checks": associativity_checks,
            "left_bicharacter_checks": left_checks,
            "right_bicharacter_checks": right_checks,
            "symmetrized_matrix": symmetrized,
            "symmetrized_rank_over_f2": rank,
            "n_coordinate_count": len(spec["N"]),
            "f_nonunit_coordinate_count": len(spec["F"]),
            "r_nonunit_coordinate_count": len(spec["R"]),
            "all_coordinates_exact_rational": True,
            "solver_invoked": False,
            "verifier_invoked": False,
        }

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
    ruleset_schema=(
        "symmetry-pointed-quadratic-form-v4-ruleset@v1-candidate"),
    construction_schema=(
        "symmetry-pointed-quadratic-form-v4-construction@v1-candidate"),
    parameter_prefix="symmetry-pointed-quadratic-form-v4-parameter-sha256-",
    stratum_prefix="symmetry-pointed-quadratic-form-v4-stratum-sha256-",
    ruleset_prefix="symmetry-pointed-quadratic-form-v4-ruleset-sha256-",
    construction_prefix=(
        "symmetry-pointed-quadratic-form-v4-construction-sha256-"),
    component_prefix="pointed-quadratic-v4-component",
    domain=b"autoTQFT\0symmetry-pointed-quadratic-form-v4@v1\0",
    family="pointed-braided-v4-abelian-quadratic-form@v1",
    route="pointed-v4-quadratic-form-constructor@v1",
    schema_file=(
        "symmetry_pointed_quadratic_form_v4_parameter_v1_candidate.schema.json"),
    moduli=(2, 2),
    labels=("0", "e1", "e2", "e12"),
    coordinates=((0, 0), (1, 0), (0, 1), (1, 1)),
    stratum_key="v4-abelian-quadratic-form-32-point-calibration@v1",
    intended_use="bounded-complete-category-compiler-and-dedup-calibration",
    ring="pointed-v4-group-law",
    category_prefix="pointed-v4-quadratic-form-",
    producer_ruleset="v4-quadratic-form-lexicographic@v1",
))

BICHARACTER = _BicharacterConstructor(replace(
    V4._profile,
    key="bicharacter-v4", label="pointed V4 sign bicharacter",
    parameter_schema="symmetry-pointed-bicharacter-parameter@v1-candidate",
    stratum_schema="symmetry-pointed-bicharacter-stratum@v1-candidate",
    ruleset_schema="symmetry-pointed-bicharacter-ruleset@v1-candidate",
    construction_schema="symmetry-pointed-bicharacter-construction@v1-candidate",
    parameter_prefix="symmetry-pointed-bicharacter-parameter-sha256-",
    stratum_prefix="symmetry-pointed-bicharacter-stratum-sha256-",
    ruleset_prefix="symmetry-pointed-bicharacter-ruleset-sha256-",
    construction_prefix="symmetry-pointed-bicharacter-construction-sha256-",
    component_prefix="pointed-bicharacter-component",
    component_tag="autotqft-pointed-bicharacter-component@v1",
    domain=b"autoTQFT\0symmetry-pointed-bicharacter@v1\0",
    family="strict-pointed-v4-trivial-associator-sign-bicharacter@v1",
    route="pointed-v4-sign-bicharacter-constructor@v1",
    schema_file="symmetry_pointed_bicharacter_parameter_v1_candidate.schema.json",
    stratum_key="v4-nondegenerate-sign-bicharacter-calibration@v1",
    intended_use="fast-matched-proposal-method-calibration-not-discovery-claim",
    category_prefix="pointed-v4-sign-bicharacter-",
    producer_ruleset="deterministic-v4-bicharacter-enumeration@v1",
    parameter_code_field="matrix_code",
))


Z2_Z4 = PointedQuadraticConstructor(_Profile(
    key="z2-z4",
    label="pointed quadratic Z2 x Z4",
    parameter_schema=(
        "symmetry-pointed-quadratic-form-z2-z4-parameter@v1-candidate"),
    stratum_schema=(
        "symmetry-pointed-quadratic-form-z2-z4-stratum@v1-candidate"),
    ruleset_schema=(
        "symmetry-pointed-quadratic-form-z2-z4-ruleset@v1-candidate"),
    construction_schema=(
        "symmetry-pointed-quadratic-form-z2-z4-construction@v1-candidate"),
    parameter_prefix=(
        "symmetry-pointed-quadratic-form-z2-z4-parameter-sha256-"),
    stratum_prefix=(
        "symmetry-pointed-quadratic-form-z2-z4-stratum-sha256-"),
    ruleset_prefix=(
        "symmetry-pointed-quadratic-form-z2-z4-ruleset-sha256-"),
    construction_prefix=(
        "symmetry-pointed-quadratic-form-z2-z4-construction-sha256-"),
    component_prefix="pointed-quadratic-z2-z4-component",
    domain=b"autoTQFT\0symmetry-pointed-quadratic-form-z2-z4@v1\0",
    family="pointed-braided-z2-z4-abelian-quadratic-form@v1",
    route="pointed-z2-z4-quadratic-form-constructor@v1",
    schema_file=(
        "symmetry_pointed_quadratic_form_z2_z4_parameter_v1_candidate.schema.json"),
    moduli=(2, 4),
    labels=(
        "0", "e1", "e2", "2e2", "3e2", "e1+e2", "e1+2e2",
        "e1+3e2"),
    coordinates=(
        (0, 0), (1, 0), (0, 1), (0, 2), (0, 3), (1, 1), (1, 2),
        (1, 3)),
    stratum_key=(
        "z2-z4-abelian-quadratic-form-64-point-pre-s2-domain@v1"),
    intended_use=(
        "pre-s2-complete-category-constructor-domain-not-opened-search"),
    ring="pointed-z2-z4-group-law",
    category_prefix="pointed-z2-z4-quadratic-form-",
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


if __name__ == "__main__":
    print(CI.canonical_json({
        "v4": V4.stratum_document(),
        "z2_z4": Z2_Z4.stratum_document(),
    }))
