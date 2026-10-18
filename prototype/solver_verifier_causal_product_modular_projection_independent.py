"""Source-blind SymPy replay of exact modular product data.

The implementation consumes only one canonical scalar ``spec@v3`` document.
It does not import the Julia primary driver, a source parser, an external
database adapter, or a primary projection result.
Its scalar N/F/R predicates are independent of the Julia primary, but shared
with the Python scalar primary. This replay supplies no independent C4/C5
assurance for that Python route; the separate native C6 kernel does that.
"""

import copy
from typing import Any

import jsonschema
import sympy
from sympy.polys.matrices import DomainMatrix

from autotqft.evidence import category_contract as DBS
from autotqft.evidence import exact_json as CI
from autotqft.backends import exact_algebraic as NF
from autotqft.backends import exact_algebraic as EXACT
from autotqft.verification import scalar as SCALAR


SCHEMA = "scientific-causal-product-modular-projection-kernel@v1-candidate"
PROFILE = "pseudo-unitary-modular-data-source-blind-projection@v1"

_FALSE_FIELDS = (
    "source_input_used",
    "external_mapping_used",
    "source_correctness_authority",
    "external_error_authority",
    "record_disposition_authority",
    "category_admission_authority",
    "release_authority",
    "writer_authority",
    "product_authority",
    "external_union_authority",
)

_CHECK_FIELDS = (
    "closed_fusion_replayed",
    "closed_braided_replayed",
    "pseudo_unitarity_replayed",
    "canonical_positive_spherical_structure_used",
    "finite_order_twists_proved",
    "trivial_muger_center_proved",
    "nondegenerate_s_proved",
    "s_symmetric_proved",
    "s_squared_charge_conjugation_proved",
    "modular_st_relation_proved",
    "gauss_unit_phase_proved",
    "positive_first_row_proved",
)


class IndependentProductModularProjectionRejected(ValueError):
    """The product subject or projection violates its exact contract."""


class IndependentProductModularProjectionInapplicable(Exception):
    """The valid subject is outside the pseudo-unitary modular profile."""


class IndependentProductModularProjectionOperationalUnavailable(RuntimeError):
    """The independent exact backend could not complete the replay."""


def _copy_exact(value: Any) -> Any:
    try:
        return copy.deepcopy(value)
    except (TypeError, ValueError) as exc:
        raise IndependentProductModularProjectionRejected(
            "independent projection input is not exact data") from exc


def _zero_status(value: Any, label: str) -> bool:
    try:
        status = NF.zero_status(sympy.expand(value))
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise IndependentProductModularProjectionOperationalUnavailable(
            label + " exact zero test is unavailable") from exc
    if status == "unknown":
        raise IndependentProductModularProjectionOperationalUnavailable(
            label + " exact zero test is unresolved")
    return status == "zero"


def _matrix_rows(labels: tuple[str, ...], values: dict[tuple[str, str], Any]):
    # Exact common-field atoms may recur at many S entries. Serialize each
    # once, retaining every coordinate and independent mutable output objects.
    atoms = {value: EXACT.serialize(value) for value in dict.fromkeys(
        values[(a, b)] for a in labels for b in labels)}
    return [
        {
            "row_label": a,
            "column_label": b,
            "exact_value": copy.deepcopy(atoms[values[(a, b)]]),
        }
        for a in labels for b in labels]


def _perron_dimensions(
        labels: tuple[str, ...], unit: str,
        fusion: dict[tuple[str, str, str], int]) -> dict[str, Any]:
    rank = len(labels)
    variable = sympy.Symbol("_product_fp_lambda")
    dimensions = {}
    for a in labels:
        matrix = sympy.zeros(rank, rank)
        for row, b in enumerate(labels):
            for column, c in enumerate(labels):
                matrix[row, column] = fusion.get((a, b, c), 0)
        try:
            roots = sympy.real_roots(
                sympy.Poly(
                    matrix.charpoly(variable).as_expr(),
                    variable, domain=sympy.ZZ))
        except (NotImplementedError, sympy.PolynomialError, TypeError,
                ValueError) as exc:
            raise IndependentProductModularProjectionOperationalUnavailable(
                "exact Perron-root enumeration is unavailable") from exc
        if not roots:
            raise IndependentProductModularProjectionOperationalUnavailable(
                "exact Perron-root enumeration returned no real root")
        dimension = max(roots)
        sign = NF.exact_sign(dimension)
        if sign is None:
            raise IndependentProductModularProjectionOperationalUnavailable(
                "exact Perron-root sign is unresolved")
        if sign != 1:
            raise IndependentProductModularProjectionInapplicable(
                "fusion matrix lacks a certified positive Perron root")
        dimensions[a] = dimension
    unit_dimension = dimensions[unit]
    dimensions = {
        label: sympy.cancel(dimensions[label] / unit_dimension)
        for label in labels}
    if not _zero_status(dimensions[unit] - 1, "unit FP dimension"):
        raise IndependentProductModularProjectionRejected(
            "unit FP dimension is not one")
    return dimensions


def project(specification: dict[str, Any]) -> dict[str, Any]:
    """Recompute the complete exact modular projection from product bytes."""
    spec = _copy_exact(specification)
    try:
        DBS.validate_spec_v3(spec)
    except (jsonschema.ValidationError, KeyError, TypeError, ValueError) as exc:
        raise IndependentProductModularProjectionRejected(
            "independent projection input is not canonical spec@v3") from exc
    if (
            spec["indexing"] != "scalar@v1" or
            spec["multiplicity_free"] is not True or
            spec["unrecognised"] != []):
        raise IndependentProductModularProjectionInapplicable(
            "independent projection requires complete scalar coordinates")

    labels = tuple(spec["labels"])
    unit = spec["unit"]
    fusion = {}
    for a, b, c, value in spec["N"]:
        fusion[(a, b, c)] = value

    dual = {}
    for a in labels:
        partners = [
            b for b in labels if fusion.get((a, b, unit), 0) == 1]
        if len(partners) != 1:
            raise IndependentProductModularProjectionRejected(
                "complete N does not determine one simple dual")
        dual[a] = partners[0]
    if any(dual.get(dual[a]) != a for a in labels):
        raise IndependentProductModularProjectionRejected(
            "simple duality is not involutive")

    try:
        # Reconstruct each exact scalar once, retaining every F/R position.
        # This local arithmetic table is not a cached category verdict.
        atoms = {CI.canonical_json(value): value
                 for table in ("F", "R") for value in spec[table].values()}
        reader = EXACT.LiteralDecoder(spec.get("coefficient_field"))
        decoded = {key: reader(value) for key, value in atoms.items()}
        f_values = {
            tuple(key.split("|")): decoded[CI.canonical_json(value)]
            for key, value in spec["F"].items()}
        r_values = {
            tuple(key.split("|")): decoded[CI.canonical_json(value)]
            for key, value in spec["R"].items()}
    except (EXACT.ProductExactAlgebraicRejected,
            EXACT.ProductExactAlgebraicOperationalUnavailable) as exc:
        if isinstance(
                exc, EXACT.ProductExactAlgebraicOperationalUnavailable):
            raise IndependentProductModularProjectionOperationalUnavailable(
                "spec@v3 algebraic root reconstruction is unavailable") from exc
        raise IndependentProductModularProjectionRejected(
            "spec@v3 algebraic value is invalid") from exc

    # Modular identities cannot certify the underlying category. In particular,
    # changing an associator can leave every projected S/T entry unchanged.
    # Reuse the Python checker: it checks complete N, all F
    # coordinates, pentagons, invertibility/rigidity and both hexagons.
    # Pass the reconstructed exact values directly; never reparse strings.
    replay = SCALAR.check_braided({
        "schema_version": "BraidedFusionCategoryPresentationSpec@v1-draft",
        "convention_version": "autotqft-braided-conventions@v0-draft",
        "basis_labels": list(labels), "unit_label": unit, "dual": dual,
        "fusion_coefficients": [dict(zip(("a", "b", "c", "n"), row))
                                for row in spec["N"] if row[3]],
        "f_symbols": {"|".join(key): value for key, value in f_values.items()},
        "r_symbols": {"|".join(key): value for key, value in r_values.items()},
    })
    if replay["outcome"] != SCALAR.PROVED:
        detail = "complete braided replay: " + str(replay["predicate"])
        if replay["outcome"] == SCALAR.UNRESOLVED:
            raise IndependentProductModularProjectionOperationalUnavailable(detail)
        if replay["outcome"] == SCALAR.UNSUPPORTED:
            raise IndependentProductModularProjectionInapplicable(detail)
        raise IndependentProductModularProjectionRejected(detail)

    def n(a: str, b: str, c: str) -> int:
        return fusion.get((a, b, c), 0)

    def f(a: str, b: str, c: str, d: str, e: str, g: str):
        allowed = n(a, b, e) and n(e, c, d) and n(b, c, g) and n(a, g, d)
        if not allowed:
            return sympy.Integer(0)
        if a == unit:
            return sympy.Integer(1 if e == b and g == d else 0)
        if b == unit:
            return sympy.Integer(1 if e == a and g == c else 0)
        if c == unit:
            return sympy.Integer(1 if e == d and g == b else 0)
        return f_values.get((a, b, c, d, e, g), sympy.Integer(0))

    def r(a: str, b: str, c: str):
        if not n(a, b, c):
            return sympy.Integer(0)
        if a == unit or b == unit:
            return sympy.Integer(1)
        return r_values.get((a, b, c), sympy.Integer(0))

    dimensions = _perron_dimensions(labels, unit, fusion)
    squared_norms = {
        a: sympy.cancel(
            1 / (f(a, dual[a], a, a, unit, unit) *
                 f(dual[a], a, dual[a], dual[a], unit, unit)))
        for a in labels}
    for value in squared_norms.values():
        sign = NF.exact_sign(value)
        if sign is None:
            raise IndependentProductModularProjectionOperationalUnavailable(
                "simple-object squared-norm sign is unresolved")
        if sign != 1:
            raise IndependentProductModularProjectionInapplicable(
                "simple-object squared norm is not certified positive")
    global_dimension = sum(squared_norms.values(), sympy.Integer(0))
    fp_global_dimension = sum(
        (dimensions[a] ** 2 for a in labels), sympy.Integer(0))
    if not _zero_status(
            global_dimension - fp_global_dimension,
            "pseudo-unitarity dimension equality"):
        raise IndependentProductModularProjectionInapplicable(
            "valid category is outside the pseudo-unitary profile")

    transparency = {}
    for a in labels:
        transparency[a] = all(
            _zero_status(
                r(a, b, c) * r(b, a, c) - 1,
                "double braiding")
            for b in labels for c in labels if n(a, b, c))
    if [a for a in labels if transparency[a]] != [unit]:
        raise IndependentProductModularProjectionInapplicable(
            "valid braided category has nontrivial Müger centre")

    theta = {
        a: sympy.cancel(sum(
            (sympy.Integer(n(a, a, c)) * dimensions[c] * r(a, a, c)
             for c in labels), sympy.Integer(0)) / dimensions[a])
        for a in labels}
    root_data = {}
    for a in labels:
        try:
            datum = NF.root_of_unity_data(theta[a])
        except (NotImplementedError, sympy.PolynomialError, TypeError,
                ValueError) as exc:
            raise IndependentProductModularProjectionOperationalUnavailable(
                "exact twist torsion test is unavailable") from exc
        if datum is None:
            # The helper also returns None when minpoly/root identification
            # cannot finish. Its missing certificate is not a profile exclusion.
            raise IndependentProductModularProjectionOperationalUnavailable(
                "exact twist torsion test returned no certificate")
        root_data[a] = datum
        # The torsion check proves this exact equality already. Keep its
        # canonical phase expression, not an unreduced sum of conjugate roots,
        # throughout S/T arithmetic; the latter repeatedly rediscovers a field.
        theta[a] = datum[0]
    if not _zero_status(theta[unit] - 1, "unit twist"):
        raise IndependentProductModularProjectionRejected(
            "canonical unit twist is not one")
    if any(not _zero_status(
            theta[a] - theta[dual[a]], "dual twist") for a in labels):
        raise IndependentProductModularProjectionRejected(
            "canonical twists are not dual symmetric")

    dimension_squared = sympy.cancel(fp_global_dimension)
    total_dimension = sympy.sqrt(dimension_squared)
    if NF.exact_sign(total_dimension) != 1:
        raise IndependentProductModularProjectionOperationalUnavailable(
            "positive total-dimension root is unavailable")

    # One common field keeps every matrix operation in bounded exact
    # coordinates. Repeated minimal polynomials of expanded S/T expressions
    # otherwise rediscover the same field for each scalar zero predicate.
    conductor = sympy.ilcm(1, *(row[2] for row in root_data.values()))
    try:
        field = NF.Field([sympy.exp(2 * sympy.pi * sympy.I / conductor),
                          total_dimension, *dimensions.values()])
        k = field.K
        d = {a: field(dimensions[a]) for a in labels}
        t = {a: field(theta[a]) for a in labels}
        total = field(total_dimension)
    except (NF.FieldConstructionError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise IndependentProductModularProjectionOperationalUnavailable(
            "exact modular common field is unavailable") from exc
    s = {(a, b): sum((n(a, b, c) * t[c] * d[c] for c in labels), k.zero) /
         (t[a] * t[b]) for a in labels for b in labels}
    normalized = {(a, b): s[(dual[a], b)] / total for a in labels for b in labels}
    size = (len(labels), len(labels))
    matrix_s = DomainMatrix([[normalized[(a, b)] for b in labels] for a in labels], size, k)
    charge = DomainMatrix([[k.one if b == dual[a] else k.zero for b in labels]
                           for a in labels], size, k)
    twist_matrix = DomainMatrix([[t[a] if a == b else k.zero for b in labels]
                                 for a in labels], size, k)
    gauss_value = sum((d[a] ** 2 * t[a] for a in labels), k.zero) / total
    if not (matrix_s - matrix_s.transpose()).is_zero_matrix:
        raise IndependentProductModularProjectionRejected(
            "projected S is not symmetric")
    if not (matrix_s * matrix_s - charge).is_zero_matrix:
        raise IndependentProductModularProjectionRejected(
            "projected S squared is not charge conjugation")
    # C is the involutive duality permutation, hence invertible. S^2=C
    # proves S invertible already; no second determinant computation is needed.
    if not ((matrix_s * twist_matrix) ** 3 -
            (matrix_s * matrix_s).scalarmul(gauss_value)).is_zero_matrix:
        raise IndependentProductModularProjectionRejected(
            "projected S/T data fail the exact modular relation")
    gauss_conjugate = sum((d[a] ** 2 / t[a] for a in labels), k.zero) / total
    if gauss_value * gauss_conjugate != k.one:
        raise IndependentProductModularProjectionRejected(
            "projected Gauss phase is not unit modulus")
    def exact_expression(value):
        # Preserve the common-field coordinates through minpoly/serialization,
        # not an expanded primitive-element sum that rediscovers the field.
        return (sympy.AlgebraicNumber(k.ext, value.to_list())
                if field.theta is not None else k.to_sympy(value))

    gauss = exact_expression(gauss_value)
    try:
        gauss_root = NF.root_of_unity_data(gauss)
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise IndependentProductModularProjectionOperationalUnavailable(
            "exact Gauss torsion test is unavailable") from exc
    if gauss_root is None:
        raise IndependentProductModularProjectionOperationalUnavailable(
            "exact Gauss torsion test returned no certificate")
    gauss = gauss_root[0]
    if any(normalized[(unit, b)] != d[b] / total for b in labels):
        raise IndependentProductModularProjectionRejected(
            "projected S first row differs from positive dimensions")
    s_egno = {key: exact_expression(value) for key, value in s.items()}
    s_aw = {key: exact_expression(value) for key, value in normalized.items()}

    phases = {a: sympy.Rational(root_data[a][1]) for a in labels}
    if phases[unit] != 0 or any(
            phase < 0 or phase >= 1 for phase in phases.values()):
        raise IndependentProductModularProjectionRejected(
            "canonical twist phase is outside Q/Z representative interval")
    gauss_phase = sympy.Rational(gauss_root[1])

    def rational_pair(value: sympy.Rational) -> list[int]:
        value = sympy.Rational(value)
        return [int(value.p), int(value.q)]

    document = {
        "schema": SCHEMA,
        "outcome": "PROVED",
        "profile": PROFILE,
        "labels": list(labels),
        "unit_label": unit,
        "dual_labels": dict(dual),
        "quantum_dimensions": {
            a: EXACT.serialize(dimensions[a]) for a in labels},
        "global_dimension_squared": EXACT.serialize(dimension_squared),
        "total_dimension": EXACT.serialize(total_dimension),
        "canonical_twists": {
            a: EXACT.serialize(theta[a]) for a in labels},
        "twist_phases_mod_1": {
            a: rational_pair(phases[a]) for a in labels},
        "unnormalized_s_egno": _matrix_rows(labels, s_egno),
        "anyonwiki_convention_s": _matrix_rows(labels, s_aw),
        "gauss_phase": EXACT.serialize(gauss),
        "gauss_phase_mod_1": rational_pair(gauss_phase),
        "central_charge_mod_8": rational_pair(8 * gauss_phase),
        "checks": {field: True for field in _CHECK_FIELDS},
        **{field: False for field in _FALSE_FIELDS},
    }
    return validate_kernel(document)


def validate_kernel(document: dict[str, Any]) -> dict[str, Any]:
    exact = _copy_exact(document)
    expected = {
        "schema", "outcome", "profile", "labels", "unit_label",
        "dual_labels", "quantum_dimensions", "global_dimension_squared",
        "total_dimension", "canonical_twists", "twist_phases_mod_1",
        "unnormalized_s_egno", "anyonwiki_convention_s", "gauss_phase",
        "gauss_phase_mod_1", "central_charge_mod_8", "checks",
        *_FALSE_FIELDS,
    }
    if (
            not isinstance(exact, dict) or set(exact) != expected or
            exact["schema"] != SCHEMA or exact["outcome"] != "PROVED" or
            exact["profile"] != PROFILE or
            any(exact[field] is not False for field in _FALSE_FIELDS) or
            not isinstance(exact["checks"], dict) or
            set(exact["checks"]) != set(_CHECK_FIELDS) or
            any(exact["checks"][field] is not True
                for field in _CHECK_FIELDS)):
        raise IndependentProductModularProjectionRejected(
            "modular projection kernel crossed its claim boundary")
    labels = exact["labels"]
    if (
            not isinstance(labels, list) or not labels or
            len(labels) != len(set(labels)) or
            any(not isinstance(label, str) or not label for label in labels) or
            exact["unit_label"] not in labels or
            set(exact["dual_labels"]) != set(labels) or
            set(exact["quantum_dimensions"]) != set(labels) or
            set(exact["canonical_twists"]) != set(labels) or
            set(exact["twist_phases_mod_1"]) != set(labels)):
        raise IndependentProductModularProjectionRejected(
            "modular projection label domain changed")
    for field in (
            "quantum_dimensions", "canonical_twists"):
        for value in exact[field].values():
            EXACT.decode(value)
    for field in (
            "global_dimension_squared", "total_dimension", "gauss_phase"):
        EXACT.decode(exact[field])
    for field in ("unnormalized_s_egno", "anyonwiki_convention_s"):
        rows = exact[field]
        if (
                not isinstance(rows, list) or
                len(rows) != len(labels) ** 2 or
                [(row.get("row_label"), row.get("column_label"))
                 for row in rows] != [(a, b) for a in labels for b in labels] or
                any(set(row) != {
                    "row_label", "column_label", "exact_value"}
                    for row in rows)):
            raise IndependentProductModularProjectionRejected(
                "modular projection matrix domain changed")
        for row in rows:
            EXACT.decode(row["exact_value"])
    for field in (
            "twist_phases_mod_1",):
        for pair in exact[field].values():
            _validate_rational_pair(pair, field)
    _validate_rational_pair(exact["gauss_phase_mod_1"], "Gauss phase")
    _validate_rational_pair(
        exact["central_charge_mod_8"], "central charge")
    return exact


def _validate_rational_pair(pair: Any, label: str) -> None:
    if (
            not isinstance(pair, list) or len(pair) != 2 or
            not all(isinstance(value, int) and not isinstance(value, bool)
                    for value in pair) or pair[1] <= 0 or
            sympy.gcd(abs(pair[0]), pair[1]) != 1):
        raise IndependentProductModularProjectionRejected(
            label + " is not a reduced rational pair")
