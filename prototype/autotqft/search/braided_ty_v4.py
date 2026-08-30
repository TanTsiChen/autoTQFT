#!/usr/bin/env python3
"""Exact proposal-only braided Tambara--Yamagami constructors over V4.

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
    "prototype/autotqft/search/braided_ty_v4.py",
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


class BraidedTYV4Rejected(ValueError):
    """A V4 braided-TY parameter or construction changed."""


def _reject(message: str) -> None:
    raise BraidedTYV4Rejected(message)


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


def _matrix_code(matrix: object) -> str:
    if (
            type(matrix) is not list or len(matrix) != 2 or
            any(type(row) is not list or len(row) != 2 for row in matrix) or
            any(type(value) is not int or value not in (0, 1)
                for row in matrix for value in row)):
        _reject("TY bicharacter matrix must be one exact two-by-two bit array")
    return "".join(str(value) for row in matrix for value in row)


def _symmetric_nonsingular(matrix: list[list[int]]) -> bool:
    if matrix[0][1] != matrix[1][0]:
        return False
    return (matrix[0][0] * matrix[1][1] ^
            matrix[0][1] * matrix[1][0]) == 1


# scientific-ref:Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
def _parameter_points() -> list[dict[str, Any]]:
    matrices = []
    for value in range(16):
        code = format(value, "04b")
        matrix = [list(map(int, code[:2])), list(map(int, code[2:]))]
        if _symmetric_nonsingular(matrix):
            matrices.append((code, matrix))
    if [code for code, _matrix in matrices] != [
            "0110", "0111", "1001", "1110"]:
        _reject("V4 symmetric bicharacter denominator changed")
    points = []
    for code, matrix in matrices:
        for tau_sign in (-1, 1):
            for delta1 in (-1, 1):
                for delta2 in (-1, 1):
                    for epsilon_sign in (-1, 1):
                        points.append({
                            "ordinal": len(points) + 1,
                            "matrix_code": code,
                            "matrix": _copy_exact(matrix),
                            "tau_sign": tau_sign,
                            "generator_delta_signs": [delta1, delta2],
                            "epsilon_sign": epsilon_sign,
                        })
    if len(points) != 64:
        _reject("braided TY V4 parameter denominator changed")
    return points


def _stratum_body() -> dict[str, Any]:
    return {
        "authority": "finite_normal_form_parameter_stratum_no_category_verdict",
        "stratum_key": "braided-ty-v4-complete-normal-form-parameters@v1",
        "family": FAMILY,
        "group": "V4=(Z/2)^2",
        "parameter_points": _parameter_points(),
        "parameter_count": 64,
        "symmetric_nondegenerate_bicharacter_count": 4,
        "tau_sign_count": 2,
        "generator_delta_tuple_count": 4,
        "epsilon_sign_count": 2,
        "normal_form_parameter_domain_exactly_enumerated": True,
        "category_equivalence_quotient_computed": False,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def stratum_document() -> dict[str, Any]:
    body = _stratum_body()
    return validate_stratum({
        "schema": STRATUM_SCHEMA,
        "stratum_id": _content_id(_STRATUM_PREFIX, "STRATUM", body),
        "body": body,
    })


def validate_stratum(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "stratum_id", "body"} or
            exact.get("schema") != STRATUM_SCHEMA or
            exact.get("body") != _stratum_body() or
            exact.get("stratum_id") != _content_id(
                _STRATUM_PREFIX, "STRATUM", exact.get("body"))):
        _reject("braided TY V4 stratum changed")
    return exact


def _component_reference(relative: str):
    try:
        raw = (_ROOT / relative).read_bytes()
    except OSError as exc:
        raise BraidedTYV4Rejected(
            "braided TY V4 implementation component is unavailable") from exc
    suffix = relative.rsplit(".", 1)[-1]
    schema = (
        "json-schema-source@v1" if suffix == "json" else
        "python-source@v1")
    media_type = "application/json" if suffix == "json" else "text/plain"
    digest = _sha256(CI.canonical_bytes([
        "autotqft-braided-ty-v4-component@v1", relative,
        len(raw), _sha256(raw),
    ]))
    return REFERENCE.build(
        "braided-ty-v4-component-sha256-" + digest,
        schema, raw, media_type=media_type), raw


def _ruleset_body() -> dict[str, Any]:
    components = []
    for relative in _IMPLEMENTATION_FILES:
        reference, _raw = _component_reference(relative)
        components.append({"logical_name": relative, "artifact": reference})
    components.sort(key=lambda row: row["logical_name"])
    return {
        "authority": "deterministic_coordinate_constructor_no_validity_or_writer",
        "constructor_route": CONSTRUCTOR_ROUTE,
        "family": FAMILY,
        "parameter_schema": PARAMETER_SCHEMA,
        "output_profile": "complete-exact-nfr-presentation@v1",
        "group_and_fusion_rule": (
            "V4 group law; g tensor m=m tensor g=m; "
            "m tensor m=direct-sum-over-V4"),
        "tau_normalization": "tau=tau_sign/sqrt(order(V4))=tau_sign/2",
        "associator_formula": "normal-basis Tambara-Yamagami alpha",
        "braiding_formula": "Siehler sigma0/sigma1/sigma2/sigma3",
        "normal_form_parameter_count": 64,
        "scientific_sources": _scientific_sources(),
        "components": components,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }


def ruleset_document() -> dict[str, Any]:
    body = _ruleset_body()
    return validate_ruleset({
        "schema": RULESET_SCHEMA,
        "ruleset_id": _content_id(_RULESET_PREFIX, "RULESET", body),
        "body": body,
    })


def validate_ruleset(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "ruleset_id", "body"} or
            exact.get("schema") != RULESET_SCHEMA or
            exact.get("body") != _ruleset_body() or
            exact.get("ruleset_id") != _content_id(
                _RULESET_PREFIX, "RULESET", exact.get("body"))):
        _reject("braided TY V4 ruleset changed")
    return exact


@functools.lru_cache(maxsize=1)
def _parameter_validator():
    try:
        schema = CI.loads_exact_json(_SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)
    except (OSError, TypeError, UnicodeError, ValueError,
            jsonschema.SchemaError) as exc:
        raise BraidedTYV4Rejected(
            "braided TY V4 parameter schema is unavailable") from exc
    return jsonschema.Draft202012Validator(schema)


def build_parameter(
        matrix: object, tau_sign: int, generator_delta_signs: object,
        epsilon_sign: int) -> dict[str, Any]:
    exact_matrix = _copy_exact(matrix)
    exact_deltas = _copy_exact(generator_delta_signs)
    code = _matrix_code(exact_matrix)
    if (
            type(tau_sign) is not int or tau_sign not in (-1, 1) or
            type(epsilon_sign) is not int or epsilon_sign not in (-1, 1) or
            type(exact_deltas) is not list or len(exact_deltas) != 2 or
            any(type(value) is not int or value not in (-1, 1)
                for value in exact_deltas)):
        _reject("braided TY V4 sign parameter is invalid")
    stratum = stratum_document()
    selected = [
        point for point in stratum["body"]["parameter_points"]
        if (
            point["matrix_code"] == code and
            point["tau_sign"] == tau_sign and
            point["generator_delta_signs"] == exact_deltas and
            point["epsilon_sign"] == epsilon_sign)]
    if len(selected) != 1 or selected[0]["matrix"] != exact_matrix:
        _reject("braided TY V4 parameter is outside the frozen stratum")
    body = {
        "authority": "untrusted_symmetry_parameter_only_no_verdict_no_writer",
        "stratum_id": stratum["stratum_id"],
        "point_ordinal": selected[0]["ordinal"],
        "family": FAMILY,
        "matrix_code": code,
        "matrix": exact_matrix,
        "tau_sign": tau_sign,
        "generator_delta_signs": exact_deltas,
        "epsilon_sign": epsilon_sign,
        "requested_output": "complete-exact-nfr-presentation@v1",
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return validate_parameter({
        "schema": PARAMETER_SCHEMA,
        "parameter_id": _content_id(_PARAMETER_PREFIX, "PARAMETER", body),
        "body": body,
    })


def validate_parameter(document: object) -> dict[str, Any]:
    exact = _copy_exact(document)
    try:
        _parameter_validator().validate(exact)
    except jsonschema.ValidationError as exc:
        raise BraidedTYV4Rejected(
            "braided TY V4 parameter fails its strict schema") from exc
    body = exact.get("body") if type(exact) is dict else None
    expected_fields = {
        "authority", "stratum_id", "point_ordinal", "family",
        "matrix_code", "matrix", "tau_sign", "generator_delta_signs",
        "epsilon_sign", "requested_output", "scientific_verdict",
        "authorities",
    }
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "parameter_id", "body"} or
            exact.get("schema") != PARAMETER_SCHEMA or
            type(body) is not dict or set(body) != expected_fields or
            exact.get("parameter_id") != _content_id(
                _PARAMETER_PREFIX, "PARAMETER", body) or
            body["authority"] !=
                "untrusted_symmetry_parameter_only_no_verdict_no_writer" or
            body["family"] != FAMILY or
            body["requested_output"] !=
                "complete-exact-nfr-presentation@v1" or
            type(body["point_ordinal"]) is not int or
            body["scientific_verdict"] != "NONE" or
            body["authorities"] != dict(_FALSE_AUTHORITIES)):
        _reject("braided TY V4 parameter boundary changed")
    matrix = body["matrix"]
    code = _matrix_code(matrix)
    stratum = stratum_document()
    try:
        point = stratum["body"]["parameter_points"][
            body["point_ordinal"] - 1]
    except (IndexError, TypeError):
        _reject("braided TY V4 parameter ordinal changed")
    selected = {
        "ordinal": body["point_ordinal"],
        "matrix_code": code,
        "matrix": matrix,
        "tau_sign": body["tau_sign"],
        "generator_delta_signs": body["generator_delta_signs"],
        "epsilon_sign": body["epsilon_sign"],
    }
    if (
            body["stratum_id"] != stratum["stratum_id"] or
            body["matrix_code"] != code or point != selected or
            not _symmetric_nonsingular(matrix)):
        _reject("braided TY V4 parameter differs from its frozen point")
    return exact


def _add(left: str, right: str) -> str:
    a = _BITS[left]
    b = _BITS[right]
    return _LABEL_BY_BITS[(a[0] ^ b[0], a[1] ^ b[1])]


def _fusion(left: str, right: str) -> tuple[str, ...]:
    if left != "m" and right != "m":
        return (_add(left, right),)
    if left == right == "m":
        return _GROUP
    return ("m",)


def _chi_bit(matrix: list[list[int]], left: str, right: str) -> int:
    a = _BITS[left]
    b = _BITS[right]
    return sum(
        a[row] * matrix[row][column] * b[column]
        for row in range(2) for column in range(2)) % 2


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


def _sigma1_exponents(parameter: dict[str, Any]) -> dict[str, int]:
    body = parameter["body"]
    matrix = body["matrix"]
    generators = ("e1", "e2")
    generator_exponents = [
        2 * _chi_bit(matrix, generator, generator) +
        (4 if delta == -1 else 0)
        for generator, delta in zip(
            generators, body["generator_delta_signs"])]
    result = {"0": 0}
    for label in _GROUP[1:]:
        bits = _BITS[label]
        result[label] = (
            sum(bits[index] * generator_exponents[index]
                for index in range(2)) +
            4 * bits[0] * bits[1] *
                _chi_bit(matrix, "e1", "e2")) % 8
    return result


def _gaussian_sum_exponent(exponents: list[int]) -> int:
    coordinates = {
        0: (1, 0), 2: (0, 1), 4: (-1, 0), 6: (0, -1)}
    if any(exponent % 2 for exponent in exponents):
        _reject("V4 quadratic Gauss sum left the Gaussian integers")
    real = sum(coordinates[exponent % 8][0] for exponent in exponents)
    imaginary = sum(coordinates[exponent % 8][1] for exponent in exponents)
    try:
        return {(2, 0): 0, (0, 2): 2, (-2, 0): 4, (0, -2): 6}[
            (real, imaginary)]
    except KeyError as exc:
        raise BraidedTYV4Rejected(
            "nondegenerate V4 quadratic Gauss sum changed magnitude") from exc


def _sigma3_exponents(
        parameter: dict[str, Any], sigma1: dict[str, int]) -> dict[str, int]:
    body = parameter["body"]
    matrix = body["matrix"]
    gauss = _gaussian_sum_exponent([sigma1[label] for label in _GROUP])
    tau_gauss = (gauss + (4 if body["tau_sign"] == -1 else 0)) % 8
    if tau_gauss % 2:
        _reject("TY tau-weighted Gauss sum is not an even eighth-root exponent")
    sigma3_zero = (
        tau_gauss // 2 + (4 if body["epsilon_sign"] == -1 else 0)) % 8
    return {
        label: (
            sigma3_zero + sigma1[label] +
            4 * _chi_bit(matrix, label, label)) % 8
        for label in _GROUP
    }


def _sign_value(bit: int, numerator: int = 1, denominator: int = 1):
    return {"rat": [(-1 if bit else 1) * numerator, denominator]}


# scientific-ref:Turaev_Vainerman_TY_associator@arxiv_1009_1798v2
def _f_value(parameter, a, b, c, d, e, f):
    matrix = parameter["body"]["matrix"]
    group_pattern = (a != "m", b != "m", c != "m")
    if group_pattern in {
            (True, True, True), (True, True, False),
            (False, True, True), (True, False, False),
            (False, False, True)}:
        return _copy_exact(_ONE)
    if group_pattern == (True, False, True):
        return _sign_value(_chi_bit(matrix, a, c))
    if group_pattern == (False, True, False):
        return _sign_value(_chi_bit(matrix, b, d))
    if group_pattern == (False, False, False):
        return _sign_value(
            _chi_bit(matrix, e, f),
            numerator=parameter["body"]["tau_sign"], denominator=2)
    _reject("TY associator formula received an unknown object pattern")


# scientific-ref:Siehler_braided_neargroup_formulas@arxiv_math_0011037v1
def _r_value(parameter, sigma1, sigma3, a, b, c):
    matrix = parameter["body"]["matrix"]
    if a != "m" and b != "m":
        return _sign_value(_chi_bit(matrix, a, b))
    if a != "m":
        return _zeta8(sigma1[a])
    if b != "m":
        return _zeta8(sigma1[b])
    return _zeta8(sigma3[c])


def _constructed_spec(parameter: dict[str, Any]) -> dict[str, Any]:
    body = parameter["body"]
    sigma1 = _sigma1_exponents(parameter)
    sigma3 = _sigma3_exponents(parameter, sigma1)
    fusion = [
        [left, right, output, 1]
        for left in _LABELS for right in _LABELS
        for output in _fusion(left, right)]
    nonunit = _LABELS[1:]
    f_table = {}
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                for e in _fusion(a, b):
                    for d in _fusion(e, c):
                        for f in _fusion(b, c):
                            if d not in _fusion(a, f):
                                continue
                            key = "|".join((a, b, c, d, e, f))
                            f_table[key] = _f_value(
                                parameter, a, b, c, d, e, f)
    r_table = {
        "|".join((a, b, c)): _r_value(
            parameter, sigma1, sigma3, a, b, c)
        for a in nonunit for b in nonunit for c in _fusion(a, b)
    }
    spec = {
        "schema": "spec@v3",
        "indexing": "scalar@v1",
        "ring": "tambara-yamagami-v4-fusion-ring",
        "cat": (
            "braided-ty-v4-%s-tau%s-d%s%s-epsilon%s" % (
                body["matrix_code"], body["tau_sign"],
                body["generator_delta_signs"][0],
                body["generator_delta_signs"][1],
                body["epsilon_sign"])),
        "labels": list(_LABELS),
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
            "braided TY V4 constructor emitted invalid spec@v3") from exc
    if (len(fusion), len(f_table), len(r_table)) != (28, 106, 19):
        _reject("braided TY V4 coordinate denominator changed")
    return spec


def _structural_checks(parameter, spec):
    matrix = parameter["body"]["matrix"]
    sigma1 = _sigma1_exponents(parameter)
    sigma3 = _sigma3_exponents(parameter, sigma1)
    fusion_associativity_checks = 0
    for a in _LABELS:
        for b in _LABELS:
            for c in _LABELS:
                left = Counter(
                    d for e in _fusion(a, b) for d in _fusion(e, c))
                right = Counter(
                    d for f in _fusion(b, c) for d in _fusion(a, f))
                if left != right:
                    _reject("TY fusion rule lost associativity")
                fusion_associativity_checks += 1
    left_bicharacter_checks = 0
    right_bicharacter_checks = 0
    for a in _GROUP:
        for b in _GROUP:
            for c in _GROUP:
                if _chi_bit(matrix, _add(a, b), c) != (
                        _chi_bit(matrix, a, c) ^
                        _chi_bit(matrix, b, c)):
                    _reject("TY bicharacter failed in its first input")
                left_bicharacter_checks += 1
                if _chi_bit(matrix, a, _add(b, c)) != (
                        _chi_bit(matrix, a, b) ^
                        _chi_bit(matrix, a, c)):
                    _reject("TY bicharacter failed in its second input")
                right_bicharacter_checks += 1
    if any(
            not any(_chi_bit(matrix, a, b) for b in _GROUP)
            for a in _GROUP[1:]):
        _reject("TY bicharacter became degenerate")
    quadratic_refinement_checks = 0
    reduced_hexagon_checks = 0
    for a in _GROUP:
        if (2 * sigma1[a] - 4 * _chi_bit(matrix, a, a)) % 8:
            _reject("TY quadratic refinement square changed")
        for b in _GROUP:
            if (
                    sigma1[_add(a, b)] - sigma1[a] - sigma1[b] -
                    4 * _chi_bit(matrix, a, b)) % 8:
                _reject("TY quadratic refinement product changed")
            quadratic_refinement_checks += 1
            if (
                    sigma1[a] + sigma3[_add(b, a)] -
                    4 * _chi_bit(matrix, a, b) - sigma3[b]) % 8:
                _reject("TY reduced hexagon sigma1/sigma3 relation changed")
            fourier = _gaussian_sum_exponent([
                (sigma1[c] + 4 * _chi_bit(
                    matrix, _add(a, b), c)) % 8
                for c in _GROUP])
            left_exponent = (
                fourier +
                (4 if parameter["body"]["tau_sign"] == -1 else 0)) % 8
            right_exponent = (
                4 * _chi_bit(matrix, a, b) + sigma3[a] + sigma3[b]) % 8
            if left_exponent != right_exponent:
                _reject("TY reduced Fourier hexagon relation changed")
            reduced_hexagon_checks += 2
    nonrational = sum(
        set(value) != {"rat"}
        for table in (spec["F"], spec["R"])
        for value in table.values())
    return {
        "group_order": 4,
        "fusion_associativity_checks": fusion_associativity_checks,
        "left_bicharacter_checks": left_bicharacter_checks,
        "right_bicharacter_checks": right_bicharacter_checks,
        "nonzero_character_rows_checked": 3,
        "quadratic_refinement_checks": quadratic_refinement_checks,
        "reduced_hexagon_checks": reduced_hexagon_checks,
        "quadratic_gauss_sum_magnitude_squared": 4,
        "sigma1_zeta8_exponents": [sigma1[label] for label in _GROUP],
        "sigma3_zeta8_exponents": [sigma3[label] for label in _GROUP],
        "n_coordinate_count": len(spec["N"]),
        "f_nonunit_coordinate_count": len(spec["F"]),
        "r_nonunit_coordinate_count": len(spec["R"]),
        "nonrational_coordinate_count": nonrational,
        "solver_invoked": False,
        "ordinary_category_verifier_invoked": False,
    }


def _scientific_sources():
    return [
        {
            "reference_id": (
                "Turaev_Vainerman_TY_associator@arxiv_1009_1798v2"),
            "source": (
                "V. Turaev and L. Vainerman, The Tambara-Yamagami "
                "categories and 3-manifold invariants"),
            "pin": "arXiv:1009.1798v2",
            "locator": "Section 1.1, displayed fusion and associator formulas",
            "role": "normal-basis V4 Tambara-Yamagami N/F constructor formula",
            "applicability": (
                "A is the four-element abelian group V4; the selected chi is "
                "a symmetric nondegenerate sign bicharacter; n=4 and "
                "tau=tau_sign/sqrt(n)=tau_sign/2"),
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
                "V4 is elementary abelian of order 2^2; each selected chi is "
                "symmetric and nondegenerate, and each tau sign is retained"),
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


def _construction_document(parameter):
    spec = _constructed_spec(parameter)
    stratum = stratum_document()
    ruleset = ruleset_document()
    parameter_reference, _parameter_raw = _reference(
        parameter, "parameter_id", PARAMETER_SCHEMA)
    stratum_reference, _stratum_raw = _reference(
        stratum, "stratum_id", STRATUM_SCHEMA)
    ruleset_reference, _ruleset_raw = _reference(
        ruleset, "ruleset_id", RULESET_SCHEMA)
    body = {
        "authority": "deterministic_complete_coordinate_materialization_no_verdict",
        "parameter": parameter_reference,
        "stratum": stratum_reference,
        "ruleset": ruleset_reference,
        "constructor_route": CONSTRUCTOR_ROUTE,
        "scientific_sources": _scientific_sources(),
        "structural_checks": _structural_checks(parameter, spec),
        "spec": spec,
        "coordinate_closure": "complete-exact-nfr-materialized-unverified",
        "family_equivalence_quotient_computed": False,
        "scientific_verdict": "NONE",
        "authorities": dict(_FALSE_AUTHORITIES),
    }
    return {
        "schema": CONSTRUCTION_SCHEMA,
        "construction_id": _content_id(
            _CONSTRUCTION_PREFIX, "CONSTRUCTION", body),
        "body": body,
    }


def construct(parameter: object) -> dict[str, Any]:
    exact = validate_parameter(parameter)
    return validate_construction(_construction_document(exact), parameter=exact)


def validate_construction(
        document: object, *, parameter: object | None = None) -> dict[str, Any]:
    exact = _copy_exact(document)
    if (
            type(exact) is not dict or
            set(exact) != {"schema", "construction_id", "body"} or
            exact.get("schema") != CONSTRUCTION_SCHEMA or
            exact.get("construction_id") != _content_id(
                _CONSTRUCTION_PREFIX, "CONSTRUCTION", exact.get("body")) or
            parameter is None):
        _reject("braided TY V4 construction identity changed")
    exact_parameter = validate_parameter(parameter)
    if exact != _construction_document(exact_parameter):
        _reject("braided TY V4 construction changed")
    return exact


def all_parameters() -> tuple[dict[str, Any], ...]:
    return tuple(
        build_parameter(
            point["matrix"], point["tau_sign"],
            point["generator_delta_signs"], point["epsilon_sign"])
        for point in stratum_document()["body"]["parameter_points"])


def parameter_reference(parameter: object):
    exact = validate_parameter(parameter)
    return _reference(exact, "parameter_id", PARAMETER_SCHEMA)


def stratum_reference():
    return _reference(stratum_document(), "stratum_id", STRATUM_SCHEMA)


def ruleset_reference():
    return _reference(ruleset_document(), "ruleset_id", RULESET_SCHEMA)


def construction_reference(construction: object, *, parameter: object):
    exact = validate_construction(construction, parameter=parameter)
    return _reference(exact, "construction_id", CONSTRUCTION_SCHEMA)


if __name__ == "__main__":
    print(CI.canonical_json(stratum_document()))
