"""Proposal-only exact A1 WZW S0 construction.

This is an internal symmetry-coordinate producer.  It uses no external
database input and emits only ``EXACT_N_ST_PRESENT`` evidence.  In particular,
it does not emit F- or R-symbols and is never eligible for a product spine.

Labels are the twice-spin integrable highest weights ``0, ..., k``.  Exact
cyclotomic arithmetic uses the distinguished formal generator
``zeta = exp(2*pi*i/(8*(k+2)))`` and a dense reduced power basis over Q.  The
larger field, compared with the minimal field needed by S and theta alone,
also represents the exact topological anomaly phase selected by the WZW
central-charge lift.

Formula/convention source: scientific-ref:
Bonderson_SU2k_q6j_FR@caltech_thesis_2007, Section 5.4.  This producer uses
doubled spins and independently checks its exact modular identities; the
reference does not grant product or verifier authority.
"""

import functools
from fractions import Fraction
import json
import re

import sympy

import canonical_identity as CI
import kb_identity_v2 as K2
import spine_origin as ORIGIN
import verify_based_ring as VBR


MANIFEST_SCHEMA = "symmetry-family-manifest@proposal-v1"
MEMBER_SCHEMA = "symmetry-family-member@v1"
CANDIDATE_SCHEMA = "symmetry-a1-s0-candidate@proposal-v1"
REPLAY_SCHEMA = "symmetry-construction-replay@v1"
ARTIFACT_SCHEMA = "symmetry-a1-s0-artifact@proposal-v1"
FIELD_SCHEMA = "oriented-cyclotomic-power-basis@v1"
RULESET = "a1-wzw-s0@proposal-v1"
ADMISSION_GRADE = "EXACT_N_ST_PRESENT"

PRESENT_LAYERS = [
    "N",
    "S_tilde",
    "theta",
    "quantum_dimensions",
    "global_dimension",
    "total_quantum_dimension",
    "topological_anomaly_phase",
    "wzw_central_charge_lift",
]
ABSENT_LAYERS = [
    "F",
    "R",
    "categorical_refinement_children",
    "microscopic_realization",
]
CHECK_NAMES = [
    "based_ring",
    "fusion_associativity",
    "fusion_dimension",
    "s_symmetry",
    "s_squared_charge_conjugation",
    "fusion_diagonalization",
    "balancing",
    "modular_st",
    "gauss",
    "wzw_central_charge_gauss_compatibility",
]

_DOI = re.compile(r"^10\.[0-9]{4,9}/[-._;()/:A-Za-z0-9]+$")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


def _reduced_rat(numerator, denominator):
    if (
            not _is_int(numerator) or
            not _is_int(denominator) or
            denominator <= 0):
        raise ValueError("invalid exact rational pair")
    value = Fraction(numerator, denominator)
    pair = [value.numerator, value.denominator]
    if pair != [numerator, denominator]:
        raise ValueError("exact rational pair is not reduced")
    return value


def _rat_pair(value):
    value = Fraction(value)
    return [value.numerator, value.denominator]


class _CyclotomicField:
    """Small exact quotient Q[zeta]/Phi_order for construction replay."""

    def __init__(self, order):
        if not _is_int(order) or order < 3:
            raise ValueError("cyclotomic generator order is invalid")
        variable = sympy.Symbol("z")
        polynomial = sympy.Poly(
            sympy.cyclotomic_poly(order, variable),
            variable,
            domain=sympy.ZZ)
        self.order = order
        self.degree = int(polynomial.degree())
        self.modulus = tuple(
            Fraction(int(coefficient), 1)
            for coefficient in reversed(polynomial.all_coeffs()))
        if (
                len(self.modulus) != self.degree + 1 or
                self.modulus[-1] != 1):
            raise AssertionError(
                "cyclotomic polynomial is not monic")
        self.zero = (Fraction(0),) * self.degree
        self.one = (
            Fraction(1),
            *((Fraction(0),) * (self.degree - 1)),
        )

    def reduce(self, coefficients):
        coefficients = [Fraction(value) for value in coefficients]
        while len(coefficients) > self.degree:
            position = len(coefficients) - 1
            leading = coefficients[position]
            if leading:
                shift = position - self.degree
                for index, modulus_coefficient in enumerate(
                        self.modulus):
                    coefficients[shift + index] -= (
                        leading * modulus_coefficient)
            coefficients.pop()
        coefficients.extend(
            [Fraction(0)] * (self.degree - len(coefficients)))
        return tuple(coefficients)

    def add(self, left, right):
        return tuple(
            a + b for a, b in zip(left, right))

    def negate(self, value):
        return tuple(-coefficient for coefficient in value)

    def subtract(self, left, right):
        return self.add(left, self.negate(right))

    def multiply(self, left, right):
        product = [Fraction(0)] * (2 * self.degree - 1)
        for left_index, left_value in enumerate(left):
            if not left_value:
                continue
            for right_index, right_value in enumerate(right):
                if right_value:
                    product[left_index + right_index] += (
                        left_value * right_value)
        return self.reduce(product)

    def scale(self, value, scalar):
        if not _is_int(scalar):
            raise ValueError("cyclotomic integer scale is invalid")
        return tuple(scalar * coefficient for coefficient in value)

    def sum(self, values):
        result = self.zero
        for value in values:
            result = self.add(result, value)
        return result

    def zeta_power(self, exponent):
        if not _is_int(exponent):
            raise ValueError("cyclotomic exponent is invalid")
        exponent %= self.order
        coefficients = [Fraction(0)] * (exponent + 1)
        coefficients[exponent] = Fraction(1)
        return self.reduce(coefficients)

    def q_integer(self, positive_integer):
        if not _is_int(positive_integer) or positive_integer <= 0:
            raise ValueError("A1 q-integer index must be positive")
        return self.sum(
            self.zeta_power(
                4 * (positive_integer - 1 - 2 * index))
            for index in range(positive_integer))

    def describe(self):
        return {
            "schema": FIELD_SCHEMA,
            "primitive_root_order": self.order,
            "generator_convention":
                "zeta=exp(2*pi*i/primitive_root_order)",
            "basis": "1,zeta,...,zeta^(degree-1)",
            "degree": self.degree,
            "minimal_polynomial_coefficients_ascending": [
                int(coefficient)
                for coefficient in self.modulus
            ],
            "element_encoding":
                "dense_ascending_power_basis_reduced_rational_pairs@v1",
        }

    def serialize(self, value):
        if (
                not isinstance(value, tuple) or
                len(value) != self.degree):
            raise ValueError("cyclotomic field element has wrong degree")
        return [_rat_pair(coefficient) for coefficient in value]

    def deserialize(self, value):
        if (
                not isinstance(value, list) or
                len(value) != self.degree):
            raise ValueError(
                "serialized cyclotomic field element has wrong degree")
        coefficients = []
        for pair in value:
            if not isinstance(pair, list) or len(pair) != 2:
                raise ValueError(
                    "serialized cyclotomic coefficient is malformed")
            coefficients.append(_reduced_rat(pair[0], pair[1]))
        reduced = self.reduce(coefficients)
        if tuple(coefficients) != reduced:
            raise ValueError(
                "cyclotomic field element is not in reduced power basis")
        return reduced


@functools.lru_cache(maxsize=None)
def _field(level):
    if not _is_int(level) or level <= 0:
        raise ValueError("A1 level must be a positive integer")
    return _CyclotomicField(8 * (level + 2))


def _fusion_coefficient(level, left, right, target):
    return int(
        (left + right + target) % 2 == 0 and
        abs(left - right) <= target <=
        min(left + right, 2 * level - left - right))


def _fusion_rows(level):
    labels = [str(label) for label in range(level + 1)]
    return [
        [str(left), str(right), str(target), 1]
        for left in range(level + 1)
        for right in range(level + 1)
        for target in range(level + 1)
        if _fusion_coefficient(level, left, right, target)
    ]


def _matrix_multiply(field, left, right):
    rows = len(left)
    middle = len(right)
    left_columns = len(left[0]) if rows else 0
    if (
            rows == 0 or middle == 0 or left_columns != middle or
            any(len(row) != left_columns for row in left)):
        raise ValueError("left cyclotomic matrix shape is invalid")
    columns = len(right[0])
    if columns == 0 or any(len(row) != columns for row in right):
        raise ValueError("right cyclotomic matrix shape is invalid")
    return [
        [
            field.sum(
                field.multiply(left[row][index], right[index][column])
                for index in range(middle))
            for column in range(columns)
        ]
        for row in range(rows)
    ]


def _verify_fusion(level, rows):
    labels = [str(label) for label in range(level + 1)]
    spec = {
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version":
            "autotqft-basedring-conventions@v0-draft",
        "basis_labels": labels,
        "unit_label": "0",
        "dual": {label: label for label in labels},
        "fusion_coefficients": [
            {"a": row[0], "b": row[1], "c": row[2], "n": row[3]}
            for row in rows
        ],
    }
    verdict = VBR.check(spec)
    if verdict["outcome"] != VBR.PROVED:
        raise ValueError(
            "A1 fusion construction fails exact based-ring replay")
    return True


def _verify_exact_relations(
        level, field, fusion_rows, s_matrix, dimensions, twists,
        wzw_central_charge_lift):
    rank = level + 1
    if (
            len(s_matrix) != rank or
            any(len(row) != rank for row in s_matrix) or
            len(dimensions) != rank or
            len(twists) != rank):
        raise ValueError("A1 exact modular arrays have wrong shape")
    fusion = {
        (int(row[0]), int(row[1]), int(row[2])): row[3]
        for row in fusion_rows
    }
    _verify_fusion(level, fusion_rows)

    for left in range(rank):
        for right in range(rank):
            for target in range(rank):
                if fusion.get((left, right, target), 0) != (
                        _fusion_coefficient(
                            level, left, right, target)):
                    raise ValueError(
                        "A1 fusion table differs from the exact rule")
    # VBR.check above already replays associativity and the other based-ring
    # axioms exactly.  Repeating the same rank^5 loop here would add no
    # independent mathematical check.

    if any(
            s_matrix[left][right] != s_matrix[right][left]
            for left in range(rank)
            for right in range(rank)):
        raise ValueError("A1 S-tilde matrix is not symmetric")

    total_dimension_squared = field.sum(
        field.multiply(dimension, dimension)
        for dimension in dimensions)
    if total_dimension_squared == field.zero:
        raise ValueError("A1 total dimension vanishes")
    s_squared = _matrix_multiply(field, s_matrix, s_matrix)
    for left in range(rank):
        for right in range(rank):
            expected = (
                total_dimension_squared
                if left == right else field.zero)
            if s_squared[left][right] != expected:
                raise ValueError(
                    "A1 S squared fails charge conjugation")

    for left in range(rank):
        for right in range(rank):
            dimension_product = field.multiply(
                dimensions[left], dimensions[right])
            fusion_dimension = field.sum(
                field.scale(
                    dimensions[target],
                    fusion.get((left, right, target), 0))
                for target in range(rank))
            if dimension_product != fusion_dimension:
                raise ValueError(
                    "A1 fusion dimensions are inconsistent")
            for column in range(rank):
                product = field.multiply(
                    s_matrix[left][column],
                    s_matrix[right][column])
                diagonalized = field.multiply(
                    dimensions[column],
                    field.sum(
                        field.scale(
                            s_matrix[target][column],
                            fusion.get((left, right, target), 0))
                        for target in range(rank)))
                if product != diagonalized:
                    raise ValueError(
                        "A1 fusion diagonalization failed")
            balancing_left = field.multiply(
                field.multiply(twists[left], twists[right]),
                s_matrix[left][right])
            balancing_right = field.sum(
                field.scale(
                    field.multiply(
                        twists[target],
                        dimensions[target]),
                    fusion.get((left, right, target), 0))
                for target in range(rank))
            if balancing_left != balancing_right:
                raise ValueError("A1 balancing identity failed")

    s_times_t = [
        [
            field.multiply(s_matrix[row][column], twists[column])
            for column in range(rank)
        ]
        for row in range(rank)
    ]
    st_cubed = _matrix_multiply(
        field,
        _matrix_multiply(field, s_times_t, s_times_t),
        s_times_t)
    gauss_plus = field.sum(
        field.multiply(
            field.multiply(
                dimensions[label], dimensions[label]),
            twists[label])
        for label in range(rank))
    for row in range(rank):
        for column in range(rank):
            if st_cubed[row][column] != field.multiply(
                    gauss_plus, s_squared[row][column]):
                raise ValueError("A1 modular ST identity failed")

    gauss_minus = field.sum(
        field.multiply(
            field.multiply(
                dimensions[label], dimensions[label]),
            field.zeta_power(-2 * label * (label + 2)))
        for label in range(rank))
    if field.multiply(gauss_plus, gauss_minus) != (
            total_dimension_squared):
        raise ValueError("A1 Gauss identity failed")

    expected_charge = Fraction(3 * level, level + 2)
    if wzw_central_charge_lift != expected_charge:
        raise ValueError("A1 WZW central-charge lift is inconsistent")
    phase_exponent = (
        Fraction(field.order, 8) * wzw_central_charge_lift)
    if phase_exponent.denominator != 1:
        raise ValueError(
            "A1 anomaly phase is outside the declared coefficient field")
    anomaly_phase = field.zeta_power(phase_exponent.numerator)
    total_dimension = field.multiply(
        gauss_plus,
        field.zeta_power(-phase_exponent.numerator))
    if (
            field.multiply(
                total_dimension, total_dimension) !=
                total_dimension_squared or
            gauss_plus != field.multiply(
                anomaly_phase, total_dimension) or
            gauss_minus != field.multiply(
                field.zeta_power(-phase_exponent.numerator),
                total_dimension)):
        raise ValueError(
            "A1 WZW central charge disagrees with exact Gauss sums")
    return {
        "checks": {name: True for name in CHECK_NAMES},
        "global_dimension": total_dimension_squared,
        "total_quantum_dimension": total_dimension,
        "topological_anomaly_phase": anomaly_phase,
    }


def validate_manifest(manifest):
    required = {
        "schema", "id", "status", "coordinate_system",
        "construction_ruleset", "admission_grade", "parameter_points",
        "completeness_claim", "scope_role", "coefficient_convention",
        "twist_convention", "external_source_input_used",
        "product_spine_eligible", "absent_layers",
        "mathematical_sources",
    }
    if (
            not isinstance(manifest, dict) or
            set(manifest) != required or
            manifest.get("schema") != MANIFEST_SCHEMA or
            manifest.get("status") != "proposal_only" or
            manifest.get("construction_ruleset") != RULESET or
            manifest.get("admission_grade") != ADMISSION_GRADE or
            manifest.get("scope_role") !=
                "structural_pilot_not_permanent_window" or
            manifest.get("external_source_input_used") is not False or
            manifest.get("product_spine_eligible") is not False or
            manifest.get("absent_layers") != ABSENT_LAYERS or
            not isinstance(manifest.get("id"), str) or
            not manifest["id"] or
            not isinstance(manifest.get("completeness_claim"), str) or
            not manifest["completeness_claim"] or
            not isinstance(manifest.get("coefficient_convention"), str) or
            not isinstance(manifest.get("twist_convention"), str)):
        raise ValueError("invalid A1 S0 family manifest")
    if manifest["coordinate_system"] != {
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "parameter": "positive_integer_level",
    }:
        raise ValueError("A1 S0 coordinate system is not exact")
    points = manifest["parameter_points"]
    if (
            not isinstance(points, list) or
            not points or
            any(
                not isinstance(point, dict) or
                set(point) != {"level"} or
                not _is_int(point["level"]) or
                point["level"] <= 0
                for point in points) or
            [point["level"] for point in points] !=
                sorted({point["level"] for point in points})):
        raise ValueError(
            "A1 S0 parameter manifest is not a finite exact set")
    sources = manifest["mathematical_sources"]
    if (
            not isinstance(sources, list) or
            len(sources) < 2 or
            any(
                not isinstance(source, dict) or
                set(source) != {"role", "citation", "doi"} or
                not isinstance(source["role"], str) or
                not source["role"] or
                not isinstance(source["citation"], str) or
                not source["citation"] or
                not isinstance(source["doi"], str) or
                not _DOI.fullmatch(source["doi"])
                for source in sources) or
            len({source["doi"] for source in sources}) != len(sources)):
        raise ValueError("A1 S0 mathematical source list is invalid")
    CI.canonical_bytes(manifest)
    return manifest


def load_manifest(path):
    with open(path, encoding="utf-8") as handle:
        manifest = json.load(handle)
    return validate_manifest(manifest)


def _member_payload(manifest_identity, manifest, level):
    levels = [
        point["level"] for point in manifest["parameter_points"]]
    if level not in levels:
        raise ValueError("A1 level is outside this family manifest")
    return {
        "schema": MEMBER_SCHEMA,
        "family_manifest_id": manifest_identity["id"],
        "construction_ruleset": RULESET,
        "admission_grade": ADMISSION_GRADE,
        "coverage_ordinal": levels.index(level) + 1,
        "coordinates": {
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "level": level,
        },
    }


def _candidate(member_identity, level):
    field = _field(level)
    rank = level + 1
    labels = [str(label) for label in range(rank)]
    fusion_rows = _fusion_rows(level)
    based_ring_identity = K2.mint_based_ring_identity(
        labels, "0", fusion_rows)
    K2.validate_based_ring_identity(based_ring_identity)
    s_matrix = [
        [
            field.q_integer((left + 1) * (right + 1))
            for right in range(rank)
        ]
        for left in range(rank)
    ]
    dimensions = list(s_matrix[0])
    twists = [
        field.zeta_power(2 * label * (label + 2))
        for label in range(rank)
    ]
    wzw_central_charge_lift = Fraction(
        3 * level, level + 2)
    exact_relations = _verify_exact_relations(
        level,
        field,
        fusion_rows,
        s_matrix,
        dimensions,
        twists,
        wzw_central_charge_lift)
    return {
        "schema": CANDIDATE_SCHEMA,
        "construction_ruleset": RULESET,
        "family_member_id": member_identity["id"],
        "admission_grade": ADMISSION_GRADE,
        "product_spine_eligible": False,
        "coordinates": {
            "root_datum": "A1",
            "global_form": "simply_connected_SU2",
            "chiral_orientation": "positive_standard_zeta",
            "level": level,
        },
        "coefficient_field": field.describe(),
        "simple_objects": labels,
        "unit_label": "0",
        "dual": {label: label for label in labels},
        "fusion_coefficients": fusion_rows,
        "based_ring_identity": based_ring_identity,
        "S_tilde": [
            [field.serialize(value) for value in row]
            for row in s_matrix
        ],
        "quantum_dimensions": [
            field.serialize(value) for value in dimensions
        ],
        "theta": [
            field.serialize(value) for value in twists
        ],
        "global_dimension": field.serialize(
            exact_relations["global_dimension"]),
        "total_quantum_dimension": field.serialize(
            exact_relations["total_quantum_dimension"]),
        "topological_anomaly_phase": field.serialize(
            exact_relations["topological_anomaly_phase"]),
        "wzw_central_charge_lift": {
            "rat": _rat_pair(wzw_central_charge_lift),
        },
        "present_layers": PRESENT_LAYERS,
        "absent_layers": ABSENT_LAYERS,
        "exact_checks": exact_relations["checks"],
    }


def validate_candidate(candidate, expected_member_identity=None):
    required = {
        "schema", "construction_ruleset", "family_member_id",
        "admission_grade", "product_spine_eligible", "coordinates",
        "coefficient_field", "simple_objects", "unit_label", "dual",
        "fusion_coefficients", "based_ring_identity", "S_tilde",
        "quantum_dimensions", "theta", "global_dimension",
        "total_quantum_dimension", "topological_anomaly_phase",
        "wzw_central_charge_lift",
        "present_layers", "absent_layers", "exact_checks",
    }
    if (
            not isinstance(candidate, dict) or
            set(candidate) != required or
            candidate.get("schema") != CANDIDATE_SCHEMA or
            candidate.get("construction_ruleset") != RULESET or
            candidate.get("admission_grade") != ADMISSION_GRADE or
            candidate.get("product_spine_eligible") is not False or
            candidate.get("present_layers") != PRESENT_LAYERS or
            candidate.get("absent_layers") != ABSENT_LAYERS or
            candidate.get("exact_checks") != {
                name: True for name in CHECK_NAMES}):
        raise ValueError("invalid A1 S0 candidate shape or grade")
    if (
            expected_member_identity is not None and
            candidate["family_member_id"] !=
                expected_member_identity["id"]):
        raise ValueError("A1 S0 candidate member binding is stale")
    coordinates = candidate["coordinates"]
    if (
            not isinstance(coordinates, dict) or
            set(coordinates) != {
                "root_datum", "global_form",
                "chiral_orientation", "level"} or
            coordinates.get("root_datum") != "A1" or
            coordinates.get("global_form") !=
                "simply_connected_SU2" or
            coordinates.get("chiral_orientation") !=
                "positive_standard_zeta" or
            not _is_int(coordinates.get("level")) or
            coordinates["level"] <= 0):
        raise ValueError("invalid A1 S0 candidate coordinates")
    level = coordinates["level"]
    field = _field(level)
    if candidate["coefficient_field"] != field.describe():
        raise ValueError("A1 S0 coefficient field is not canonical")
    labels = [str(label) for label in range(level + 1)]
    if (
            candidate["simple_objects"] != labels or
            candidate["unit_label"] != "0" or
            candidate["dual"] != {
                label: label for label in labels} or
            candidate["fusion_coefficients"] !=
                _fusion_rows(level)):
        raise ValueError("A1 S0 fusion presentation is not canonical")
    K2.validate_based_ring_identity(
        candidate["based_ring_identity"])
    expected_based_ring_identity = K2.mint_based_ring_identity(
        labels, "0", candidate["fusion_coefficients"])
    if not CI.compare_identity_for_write(
            expected_based_ring_identity,
            candidate["based_ring_identity"]):
        raise ValueError("A1 S0 based-ring identity is inconsistent")

    rank = level + 1
    if (
            not isinstance(candidate["S_tilde"], list) or
            len(candidate["S_tilde"]) != rank or
            any(
                not isinstance(row, list) or len(row) != rank
                for row in candidate["S_tilde"]) or
            not isinstance(candidate["quantum_dimensions"], list) or
            len(candidate["quantum_dimensions"]) != rank or
            not isinstance(candidate["theta"], list) or
            len(candidate["theta"]) != rank):
        raise ValueError("A1 S0 modular arrays have wrong shape")
    s_matrix = [
        [field.deserialize(value) for value in row]
        for row in candidate["S_tilde"]
    ]
    dimensions = [
        field.deserialize(value)
        for value in candidate["quantum_dimensions"]
    ]
    twists = [
        field.deserialize(value)
        for value in candidate["theta"]
    ]
    expected_s = [
        [
            field.q_integer((left + 1) * (right + 1))
            for right in range(rank)
        ]
        for left in range(rank)
    ]
    expected_twists = [
        field.zeta_power(2 * label * (label + 2))
        for label in range(rank)
    ]
    if (
            s_matrix != expected_s or
            dimensions != expected_s[0] or
            twists != expected_twists):
        raise ValueError("A1 S0 exact formula replay changed")
    central_charge = candidate["wzw_central_charge_lift"]
    expected_charge = Fraction(3 * level, level + 2)
    if (
            not isinstance(central_charge, dict) or
            set(central_charge) != {"rat"} or
            not isinstance(central_charge["rat"], list) or
            len(central_charge["rat"]) != 2 or
            _reduced_rat(
                central_charge["rat"][0],
                central_charge["rat"][1]) != expected_charge):
        raise ValueError(
            "A1 S0 WZW central-charge lift is inconsistent")
    exact_relations = _verify_exact_relations(
        level,
        field,
        candidate["fusion_coefficients"],
        s_matrix,
        dimensions,
        twists,
        expected_charge)
    for field_name in (
            "global_dimension",
            "total_quantum_dimension",
            "topological_anomaly_phase"):
        if field.deserialize(candidate[field_name]) != (
                exact_relations[field_name]):
            raise ValueError(
                "A1 S0 %s is inconsistent" % field_name)
    if exact_relations["checks"] != candidate["exact_checks"]:
        raise ValueError("A1 S0 exact-check record is inconsistent")
    CI.canonical_bytes(candidate)
    return candidate


def build_artifact(manifest, level):
    validate_manifest(manifest)
    manifest_identity = CI.mint_identity(
        ORIGIN.FAMILY_MANIFEST_DOMAIN,
        "FM",
        manifest)
    member_identity = CI.mint_identity(
        ORIGIN.FAMILY_MEMBER_DOMAIN,
        "FPM",
        _member_payload(
            manifest_identity, manifest, level))
    candidate = _candidate(member_identity, level)
    replay_payload = {
        "schema": REPLAY_SCHEMA,
        "construction_ruleset": RULESET,
        "admission_grade": ADMISSION_GRADE,
        "family_manifest_id": manifest_identity["id"],
        "family_member_id": member_identity["id"],
        "candidate": candidate,
    }
    replay_identity = CI.mint_identity(
        ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
        "CR",
        replay_payload)
    artifact = {
        "schema": ARTIFACT_SCHEMA,
        "family_manifest_identity": manifest_identity,
        "family_member_identity": member_identity,
        "construction_replay_identity": replay_identity,
    }
    return validate_artifact(artifact)


def validate_artifact(artifact):
    if (
            not isinstance(artifact, dict) or
            set(artifact) != {
                "schema", "family_manifest_identity",
                "family_member_identity",
                "construction_replay_identity"} or
            artifact.get("schema") != ARTIFACT_SCHEMA):
        raise ValueError("invalid A1 S0 artifact shape")
    manifest_identity = artifact["family_manifest_identity"]
    member_identity = artifact["family_member_identity"]
    replay_identity = artifact["construction_replay_identity"]
    CI.validate_identity(
        manifest_identity,
        expected_domain=ORIGIN.FAMILY_MANIFEST_DOMAIN,
        expected_namespace="FM")
    manifest = validate_manifest(manifest_identity["payload"])
    CI.validate_identity(
        member_identity,
        expected_domain=ORIGIN.FAMILY_MEMBER_DOMAIN,
        expected_namespace="FPM")
    member = member_identity["payload"]
    if (
            not isinstance(member, dict) or
            set(member) != {
                "schema", "family_manifest_id",
                "construction_ruleset", "admission_grade",
                "coverage_ordinal", "coordinates"} or
            member.get("schema") != MEMBER_SCHEMA or
            member.get("family_manifest_id") !=
                manifest_identity["id"]):
        raise ValueError("invalid A1 S0 family-member identity")
    coordinates = member.get("coordinates")
    if not isinstance(coordinates, dict):
        raise ValueError(
            "A1 S0 family-member coordinates are malformed")
    level = coordinates.get("level")
    expected_member = CI.mint_identity(
        ORIGIN.FAMILY_MEMBER_DOMAIN,
        "FPM",
        _member_payload(
            manifest_identity, manifest, level))
    if not CI.compare_identity_for_write(
            expected_member, member_identity):
        raise ValueError("A1 S0 family-member remint differs")

    CI.validate_identity(
        replay_identity,
        expected_domain=ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
        expected_namespace="CR")
    replay = replay_identity["payload"]
    if (
            not isinstance(replay, dict) or
            set(replay) != {
                "schema", "construction_ruleset", "admission_grade",
                "family_manifest_id", "family_member_id", "candidate"} or
            replay.get("schema") != REPLAY_SCHEMA or
            replay.get("construction_ruleset") != RULESET or
            replay.get("admission_grade") != ADMISSION_GRADE or
            replay.get("family_manifest_id") !=
                manifest_identity["id"] or
            replay.get("family_member_id") != member_identity["id"]):
        raise ValueError("invalid A1 S0 construction replay")
    validate_candidate(
        replay["candidate"],
        expected_member_identity=member_identity)
    expected_replay = CI.mint_identity(
        ORIGIN.CONSTRUCTION_REPLAY_DOMAIN,
        "CR",
        replay)
    if not CI.compare_identity_for_write(
            expected_replay, replay_identity):
        raise ValueError("A1 S0 construction-replay remint differs")
    CI.canonical_bytes(artifact)
    return artifact


def proposal_only_origin_adapter(
        *, evidence, artifacts, expected_based_ring_identity):
    """Replay S0 through the origin-validator interface without authority.

    This adapter is a negative-control seam, not a released construction
    validator.  It deliberately returns ``EXACT_N_ST_PRESENT`` so the typed
    product-origin boundary must reject it.  S1 must supply a distinct
    validator that independently replays complete F/R data before any
    ``FULL_CATEGORY_REPLAYED`` result can exist.
    """
    if (
            not isinstance(evidence, dict) or
            evidence.get("construction_ruleset") != RULESET or
            set(artifacts) != {
                "family_manifest", "family_member",
                "construction_replay"}):
        raise ValueError("invalid A1 S0 proposal-origin adapter input")
    artifact = {
        "schema": ARTIFACT_SCHEMA,
        "family_manifest_identity": artifacts["family_manifest"],
        "family_member_identity": artifacts["family_member"],
        "construction_replay_identity":
            artifacts["construction_replay"],
    }
    validate_artifact(artifact)
    candidate = artifacts[
        "construction_replay"]["payload"]["candidate"]
    based_ring_identity = candidate["based_ring_identity"]
    if not CI.compare_identity_for_write(
            expected_based_ring_identity,
            based_ring_identity):
        raise ValueError(
            "A1 S0 proposal resolves to a different based ring")
    return {
        "admission_grade": ADMISSION_GRADE,
        "based_ring_identity": based_ring_identity,
    }


def build_manifest_artifacts(manifest):
    validate_manifest(manifest)
    artifacts = [
        build_artifact(manifest, point["level"])
        for point in manifest["parameter_points"]
    ]
    member_ids = [
        artifact["family_member_identity"]["id"]
        for artifact in artifacts
    ]
    if len(member_ids) != len(set(member_ids)):
        raise ValueError(
            "A1 S0 family manifest repeats a member identity")
    return artifacts
