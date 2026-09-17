"""Exact AnyonWiki Frobenius--Perron-dimension comparison.

The external page is an assertion under test, never an input to the Perron
calculation.  This module reconstructs every integer fusion matrix from a
complete exact ``N`` tensor, selects its exact Perron root, and only then
compares the page's symbolic and decimal columns and ``qdims.csv``.

The TeX reader is intentionally a small fail-closed grammar for the pinned
source language.  It is not a general LaTeX evaluator.  Decimal tokens are
not promoted to exact algebraic values: a token with last-place unit ``u`` is
accepted exactly when the independently derived value lies strictly inside
``(token-u/2, token+u/2)``.  The strict interval leaves an unannounced tie
rule unresolved rather than guessing one.

This is process-local scientific validation evidence.  It grants no source
authentication, record disposition, external-error, reproduction, release,
writer, product, census, or novelty authority.
"""
from collections import Counter
from decimal import Decimal
import os
import re
import unicodedata

import sympy

import anyonwiki_based_ring_scientific_inventory as SOURCE
from autotqft.verification import based_ring as VBR


PROFILE = "anyonwiki-exact-fp-dimensions@candidate-v1"
# scientific-ref: EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3
REFERENCE_ID = (
    "EGNO_frobenius_perron_dimension@tensor_categories_2015_section_3_3")
_X = sympy.Symbol("x")
_K = sympy.Symbol("k", integer=True)
_MINPOLY_VARIABLE = sympy.Symbol("_fp_exact_zero")
_COMPARE_VARIABLE = sympy.Symbol("_fp_compare")
_REGISTERED_PHI_PROSE = {
    "The Frobenius-Perron dimension of the non-trivial element equals the "
    "golden ratio $$\\phi = \\frac{1+\\sqrt{5}}{2}$$ and appears in a lot "
    "of the formulas. To save space we will keep using the abbreviation "
    "$$\\phi$$ in what follows.",
    "Here $$\\phi= \\frac{1}{2} \\left(1+\\sqrt{5}\\right) $$ stands for "
    "the golden ratio.",
    "here $$\\phi = \\frac{1 + \\sqrt{5}}{2}$$ is the golden ratio.",
    "Here $\\phi = \\frac{1 + \\sqrt{5}}{2}$ is the golden ratio.",
    "Here $\\phi = \\frac{1+\\sqrt{5}}{2}$ is the golden ratio.",
}


class AnyonWikiFPDimensionRejected(ValueError):
    """Raised when a source expression or exact comparison fails closed."""


def _exact_zero(value):
    """Decide algebraic zero without a floating reconstruction."""
    value = sympy.cancel(value)
    if value == 0:
        return True
    try:
        polynomial = sympy.Poly(
            sympy.minimal_polynomial(value, _MINPOLY_VARIABLE),
            _MINPOLY_VARIABLE, domain=sympy.QQ)
    except (NotImplementedError, sympy.PolynomialError, ValueError) as exc:
        raise AnyonWikiFPDimensionRejected(
            "exact algebraic zero comparison was undecidable") from exc
    return polynomial.degree() == 1 and polynomial.monic().as_expr() == (
        _MINPOLY_VARIABLE)


def _same_real_algebraic(left, right, polynomial=None):
    """Exact equality through a polynomial plus exact real-root isolation."""
    if sympy.cancel(left - right) == 0:
        return True
    try:
        if polynomial is None:
            polynomial = sympy.Poly(
                sympy.minimal_polynomial(left, _COMPARE_VARIABLE),
                _COMPARE_VARIABLE, domain=sympy.QQ)
        elif not isinstance(polynomial, sympy.Poly):
            polynomial = sympy.Poly(
                polynomial, _COMPARE_VARIABLE, domain=sympy.QQ)
        polynomial = polynomial.sqf_part()
        try:
            return bool(polynomial.same_root(left, right))
        except TypeError:
            # SymPy's root-separation helper can hit a repeated/degenerate
            # charpoly branch even after square-free reduction.  Fall back to
            # the irreducible minimal polynomial of the source expression;
            # this is still an exact root-isolation comparison, not evalf.
            polynomial = sympy.Poly(
                sympy.minimal_polynomial(left, _COMPARE_VARIABLE),
                _COMPARE_VARIABLE, domain=sympy.QQ)
            return bool(polynomial.same_root(left, right))
    except (NotImplementedError, sympy.PolynomialError, TypeError,
            ValueError) as exc:
        raise AnyonWikiFPDimensionRejected(
            "exact algebraic root equality was undecidable") from exc


def _real_root_identity(value):
    """Canonical primitive minpoly and exact one-based real-root index."""
    try:
        rational = sympy.Poly(
            sympy.minimal_polynomial(value, _COMPARE_VARIABLE),
            _COMPARE_VARIABLE, domain=sympy.QQ)
        _denominator, integral = rational.clear_denoms(convert=True)
        _content, primitive = integral.primitive()
        if primitive.LC() < 0:
            primitive = -primitive
        roots = sympy.real_roots(primitive)
        if primitive.degree() == 1:
            matches = [1] if len(roots) == 1 and _exact_zero(
                value - roots[0]) else []
        else:
            matches = [
                index for index, root in enumerate(roots, 1)
                if primitive.same_root(value, root)]
    except (NotImplementedError, sympy.PolynomialError, ValueError) as exc:
        raise AnyonWikiFPDimensionRejected(
            "exact algebraic root identity was undecidable") from exc
    if len(matches) != 1:
        raise AnyonWikiFPDimensionRejected(
            "exact algebraic value lacks one isolated real root")
    return {
        "minimal_polynomial_coefficients": [
            int(coefficient) for coefficient in primitive.all_coeffs()],
        "root_index": matches[0],
        "root_order": "ascending_real_roots_exact@v1",
    }


def _strictly_between(value, lower, upper):
    """Exact open-interval membership for a real algebraic value."""
    left = sympy.simplify(value > lower)
    right = sympy.simplify(value < upper)
    if left is sympy.true and right is sympy.true:
        return True
    if left is sympy.false or right is sympy.false:
        return False
    raise AnyonWikiFPDimensionRejected(
        "exact algebraic interval comparison was undecidable")


class _RestrictedFPTeX:
    """Recursive-descent reader for the mechanically inventoried FP grammar."""

    def __init__(self, text):
        if (
                not isinstance(text, str) or not text or
                unicodedata.normalize("NFC", text) != text or
                any(ord(character) < 32 and character not in "\t\n\r"
                    for character in text)):
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic token is empty, non-NFC, or contains controls")
        self.text = text.replace(r"\left", "").replace(
            r"\right", "").replace(r"\limits", "")
        self.index = 0

    def _skip(self):
        while self.index < len(self.text) and self.text[self.index].isspace():
            self.index += 1

    def _starts(self, token):
        self._skip()
        return self.text.startswith(token, self.index)

    def _take(self, token):
        self._skip()
        if not self.text.startswith(token, self.index):
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic token escaped the expected grammar")
        self.index += len(token)

    def _peek(self):
        self._skip()
        return self.text[self.index:self.index + 1]

    def _atom_starts_here(self):
        self._skip()
        if self.index >= len(self.text):
            return False
        character = self.text[self.index]
        return character.isdigit() or character in "({" or character in "xk" or (
            character == "\\")

    def parse(self):
        value = self._expression(set())
        self._skip()
        if self.index != len(self.text):
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic token has an unconsumed suffix")
        if value.free_symbols - {_X, _K}:
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic token introduced an unknown symbol")
        return value

    def _expression(self, stops):
        self._skip()
        sign = sympy.Integer(1)
        if self._starts("+"):
            self._take("+")
        elif self._starts("-"):
            self._take("-")
            sign = -sign
        value = sign * self._product(stops | {"+", "-"})
        while True:
            self._skip()
            if self.index >= len(self.text) or self._peek() in stops:
                return value
            if self._starts("+"):
                self._take("+")
                value += self._product(stops | {"+", "-"})
            elif self._starts("-"):
                self._take("-")
                value -= self._product(stops | {"+", "-"})
            else:
                return value

    def _product(self, stops):
        value = self._power()
        while True:
            self._skip()
            if self.index >= len(self.text) or self._peek() in stops:
                return value
            if self._starts("/"):
                self._take("/")
                denominator = self._power()
                if _exact_zero(denominator):
                    raise AnyonWikiFPDimensionRejected(
                        "FP symbolic token divides by zero")
                value /= denominator
            elif self._starts("*"):
                self._take("*")
                value *= self._power()
            elif self._atom_starts_here():
                value *= self._power()
            else:
                return value

    def _power(self):
        base = self._atom()
        self._skip()
        if not self._starts("^"):
            return base
        self._take("^")
        if self._starts("{"):
            exponent = self._group("{", "}")
        else:
            exponent = self._atom()
        exponent = sympy.cancel(exponent)
        if not exponent.is_Rational:
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic exponent is not rational")
        if exponent.q != 1:
            positive = sympy.simplify(base > 0)
            if positive is not sympy.true:
                raise AnyonWikiFPDimensionRejected(
                    "fractional FP power lacks an exact positive base")
            return sympy.real_root(base, int(exponent.q)) ** int(exponent.p)
        return base ** int(exponent)

    def _integer(self):
        self._skip()
        start = self.index
        while self.index < len(self.text) and self.text[self.index].isdigit():
            self.index += 1
        if start == self.index:
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic token expected a natural number")
        return sympy.Integer(self.text[start:self.index])

    def _group(self, opening, closing):
        self._take(opening)
        value = self._expression({closing})
        self._take(closing)
        return value

    def _command(self):
        self._take("\\")
        start = self.index
        while self.index < len(self.text) and self.text[self.index].isalpha():
            self.index += 1
        name = self.text[start:self.index]
        if not name:
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic token contains an empty TeX command")
        return name

    def _atom(self):
        self._skip()
        character = self._peek()
        if character.isdigit():
            return self._integer()
        if character == "(":
            return self._group("(", ")")
        if character == "{":
            return self._group("{", "}")
        if character == "x":
            self._take("x")
            return _X
        if character == "k":
            self._take("k")
            return _K
        if character != "\\":
            raise AnyonWikiFPDimensionRejected(
                "FP symbolic atom escaped the registered grammar")
        name = self._command()
        if name == "frac":
            numerator = self._group("{", "}")
            denominator = self._group("{", "}")
            if _exact_zero(denominator):
                raise AnyonWikiFPDimensionRejected(
                    "FP symbolic fraction divides by zero")
            return numerator / denominator
        if name == "sqrt":
            degree = sympy.Integer(2)
            if self._starts("["):
                degree = self._group("[", "]")
            if not degree.is_Integer or degree < 2:
                raise AnyonWikiFPDimensionRejected(
                    "FP radical degree is not an integer at least two")
            radicand = self._group("{", "}")
            positive = sympy.simplify(radicand > 0)
            if positive is not sympy.true:
                raise AnyonWikiFPDimensionRejected(
                    "FP radical lacks an exact positive radicand")
            return sympy.real_root(radicand, int(degree))
        if name == "pi":
            return sympy.pi
        if name == "phi":
            return (sympy.Integer(1) + sympy.sqrt(5)) / 2
        if name == "sin":
            return sympy.sin(self._atom())
        if name == "text":
            self._take("{")
            self._take("Root")
            self._take("}")
            return self._root()
        if name == "sum":
            return self._finite_sum()
        raise AnyonWikiFPDimensionRejected(
            "FP symbolic token uses an unregistered TeX command: " + name)

    def _root(self):
        self._take("[")
        polynomial_expression = self._expression({","})
        self._take(",")
        root_index = self._integer()
        self._take("]")
        if polynomial_expression.free_symbols != {_X}:
            raise AnyonWikiFPDimensionRejected(
                "source Root polynomial does not depend exactly on x")
        try:
            polynomial = sympy.Poly(
                polynomial_expression, _X, domain=sympy.ZZ)
        except sympy.PolynomialError as exc:
            raise AnyonWikiFPDimensionRejected(
                "source Root polynomial is not integral") from exc
        if (
                polynomial.degree() < 1 or polynomial.LC() <= 0 or
                root_index < 1 or root_index > polynomial.degree()):
            raise AnyonWikiFPDimensionRejected(
                "source Root polynomial or index is invalid")
        roots = sympy.real_roots(polynomial)
        if len(roots) != polynomial.degree():
            raise AnyonWikiFPDimensionRejected(
                "source Root escaped the all-real indexed-root profile")
        return roots[int(root_index) - 1]

    def _finite_sum(self):
        self._take("_")
        self._take("{")
        self._take("k")
        self._take("=")
        lower = self._integer()
        self._take("}")
        self._take("^")
        if self._starts("{"):
            upper = self._group("{", "}")
        else:
            upper = self._integer()
        if not upper.is_Integer or lower < 0 or upper < lower:
            raise AnyonWikiFPDimensionRejected(
                "source finite sum has invalid integer bounds")
        summand = self._power()
        return sympy.Add(*[
            summand.subs(_K, value)
            for value in range(int(lower), int(upper) + 1)])


def parse_symbolic(text):
    """Parse one source symbolic token under the closed exact grammar."""
    return _RestrictedFPTeX(text).parse()


def _unwrap_math(cell):
    cell = cell.strip()
    if cell.startswith("$$") and cell.endswith("$$"):
        return cell[2:-2].strip()
    if cell.startswith("$") and cell.endswith("$"):
        return cell[1:-1].strip()
    raise AnyonWikiFPDimensionRejected(
        "FP table cell lacks one registered math wrapper")


def parse_page_section(page_raw, ring):
    """Read exactly rank object rows and one total row from a page."""
    try:
        body = SOURCE._section_body(
            page_raw, "Frobenius-Perron Dimensions").decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiFPDimensionRejected(
            "FP page section is not UTF-8") from exc
    rank = int(SOURCE._portable_ring(ring).split("_")[1])
    rows = []
    prose_lines = []
    for line in body.splitlines():
        if not line.lstrip().startswith("|"):
            if line.strip():
                prose_lines.append(line.strip())
            continue
        cells = [
            value.strip() for value in line.strip().strip("|").split("|")]
        if cells in (["Particle", "Numeric", "Symbolic"],
                     [":------", ":------", ":------"]):
            continue
        if len(cells) != 3:
            raise AnyonWikiFPDimensionRejected(
                "FP table row does not have three cells")
        rows.append(tuple(_unwrap_math(value) for value in cells))
    if len(rows) != rank + 1:
        raise AnyonWikiFPDimensionRejected(
            "FP table does not have rank object rows and one total")
    for index, row in enumerate(rows[:-1], 1):
        if row[0] != r"\mathbf{%d}" % index:
            raise AnyonWikiFPDimensionRejected(
                "FP object rows are not the complete canonical label order")
    if rows[-1][0] != r"\mathcal{D}_{FP}^2":
        raise AnyonWikiFPDimensionRejected(
            "FP table lacks the registered total-dimension row")
    prose = " ".join(prose_lines)
    if prose:
        if prose not in _REGISTERED_PHI_PROSE:
            raise AnyonWikiFPDimensionRejected(
                "FP trailing prose escaped the registered scientific branch")
        math_tokens = re.findall(r"\$\$(.*?)\$\$|\$(.*?)\$", prose)
        tokens = [left or right for left, right in math_tokens]
        equalities = [token for token in tokens if "=" in token]
        if len(equalities) != 1 or any(
                token.strip() != r"\phi" for token in tokens
                if "=" not in token):
            raise AnyonWikiFPDimensionRejected(
                "FP golden-ratio prose has an ambiguous math assertion")
        left, right = equalities[0].split("=", 1)
        if left.strip() != r"\phi" or not _exact_zero(
                parse_symbolic(right.strip()) -
                (sympy.Integer(1) + sympy.sqrt(5)) / 2):
            raise AnyonWikiFPDimensionRejected(
                "FP golden-ratio abbreviation is not exact")
    return rows, bool(prose)


def _parse_decimal(token):
    if not isinstance(token, str) or re.fullmatch(
            r"(?:0|[1-9][0-9]*)\.[0-9]*", token) is None:
        raise AnyonWikiFPDimensionRejected(
            "FP decimal token escaped the finite nonnegative grammar")
    coefficient = int(token.replace(".", "") or "0")
    places = len(token) - token.index(".") - 1
    value = sympy.Rational(coefficient, 10 ** places)
    unit = sympy.Rational(1, 10 ** places)
    return value, unit, places


def _nearest_decimal(exact, token):
    value, unit, places = _parse_decimal(token)
    if not _strictly_between(exact, value - unit / 2, value + unit / 2):
        raise AnyonWikiFPDimensionRejected(
            "FP decimal is not the unique nearest value at its own precision")
    return places


def _fusion_parts(fusion_tensor):
    required = {
        "rank", "labels", "unit_label", "coefficients",
        "zero_coefficients_implicit",
    }
    if not isinstance(fusion_tensor, dict) or set(fusion_tensor) != required:
        raise AnyonWikiFPDimensionRejected(
            "FP input fusion tensor has the wrong exact shape")
    labels = fusion_tensor["labels"]
    rank = fusion_tensor["rank"]
    unit = fusion_tensor["unit_label"]
    if (
            not isinstance(rank, int) or isinstance(rank, bool) or rank < 1 or
            labels != [str(value) for value in range(1, rank + 1)] or
            unit != "1" or
            fusion_tensor["zero_coefficients_implicit"] is not True):
        raise AnyonWikiFPDimensionRejected(
            "FP input labels, rank, unit, or zero convention changed")
    coefficients = {}
    for row in fusion_tensor["coefficients"]:
        if (
                not isinstance(row, list) or len(row) != 4 or
                row[0] not in labels or row[1] not in labels or
                row[2] not in labels or not isinstance(row[3], int) or
                isinstance(row[3], bool) or row[3] < 1 or
                tuple(row[:3]) in coefficients):
            raise AnyonWikiFPDimensionRejected(
                "FP input contains a malformed or repeated coefficient")
        coefficients[tuple(row[:3])] = row[3]
    return labels, unit, coefficients


def derive_exact_dimensions(fusion_tensor):
    """Derive each exact Perron root from ``N`` without source FP data."""
    labels, unit, coefficients = _fusion_parts(fusion_tensor)
    dual = {}
    for a in labels:
        partners = [
            b for b in labels if coefficients.get((a, b, unit), 0) == 1]
        if len(partners) != 1:
            raise AnyonWikiFPDimensionRejected(
                "FP input does not define one exact simple dual")
        dual[a] = partners[0]
    based_ring = VBR.check({
        "schema_version": "BasedRingPresentationSpec@v1",
        "convention_version": "autotqft-basedring-conventions@v0-draft",
        "basis_labels": list(labels),
        "unit_label": unit,
        "dual": dual,
        "fusion_coefficients": [
            {"a": a, "b": b, "c": c, "n": value}
            for (a, b, c), value in sorted(
                coefficients.items(),
                key=lambda row: tuple(labels.index(x) for x in row[0]))
        ],
    })
    if based_ring["outcome"] != VBR.PROVED:
        raise AnyonWikiFPDimensionRejected(
            "FP input is not an exact proved based ring")
    rank = len(labels)
    variable = sympy.Symbol("_fp_lambda")
    dimensions = {}
    characteristic_polynomials = {}
    for a in labels:
        matrix = sympy.zeros(rank, rank)
        for row, b in enumerate(labels):
            for column, c in enumerate(labels):
                matrix[row, column] = coefficients.get((a, b, c), 0)
        polynomial = sympy.Poly(
            matrix.charpoly(variable).as_expr(), variable, domain=sympy.ZZ)
        roots = sympy.real_roots(polynomial)
        if not roots:
            raise AnyonWikiFPDimensionRejected(
                "fusion matrix has no real Perron-root candidate")
        dimension = max(roots)
        if sympy.simplify(dimension > 0) is not sympy.true:
            raise AnyonWikiFPDimensionRejected(
                "fusion matrix has no exact positive Perron root")
        dimensions[a] = dimension
        characteristic_polynomials[a] = tuple(
            int(value) for value in polynomial.all_coeffs())
    if dimensions[unit] != 1:
        raise AnyonWikiFPDimensionRejected(
            "the exact unit fusion matrix does not have dimension one")
    return dimensions, characteristic_polynomials


def validate_record(page_raw, multtab_raw, qdims_raw, ring):
    """Validate one source record against exact data derived only from ``N``."""
    fusion = SOURCE.fusion_tensor_from_multtab(multtab_raw, ring)
    if SOURCE.fusion_tensor_from_page(page_raw, ring) != fusion:
        raise AnyonWikiFPDimensionRejected(
            "FP page fusion table differs from its correlated multtab.csv")
    dimensions, characteristic_polynomials = derive_exact_dimensions(fusion)
    labels = fusion["labels"]
    page_rows, phi_prose = parse_page_section(page_raw, ring)
    try:
        qdim_text = qdims_raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise AnyonWikiFPDimensionRejected("qdims.csv is not UTF-8") from exc
    if qdim_text != qdim_text.strip() or "\n" in qdim_text or "\r" in qdim_text:
        raise AnyonWikiFPDimensionRejected(
            "qdims.csv is not one canonical finite-decimal row")
    csv_tokens = [token.strip() for token in qdim_text.split(",")]
    if len(csv_tokens) != len(labels) + 1:
        raise AnyonWikiFPDimensionRejected(
            "qdims.csv does not contain rank entries and one total")

    page_precision = Counter()
    csv_precision = Counter()
    residuals = []
    symbolic_equalities = 0
    for index, label in enumerate(labels):
        source_expression = parse_symbolic(page_rows[index][2])
        characteristic = sympy.Poly.from_list(
            characteristic_polynomials[label], gens=_COMPARE_VARIABLE,
            domain=sympy.ZZ)
        if _same_real_algebraic(
                source_expression, dimensions[label], characteristic):
            symbolic_equalities += 1
        else:
            residuals.append({
                "kind": "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE",
                "object_label": label,
                "source_token": page_rows[index][2],
                "source_exact_identity": _real_root_identity(
                    source_expression),
                "derived_exact_identity": _real_root_identity(
                    dimensions[label]),
            })
        page_precision[_nearest_decimal(
            dimensions[label], page_rows[index][1])] += 1
        csv_precision[_nearest_decimal(
            dimensions[label], csv_tokens[index])] += 1

    exact_total = sum(
        (dimensions[label] ** 2 for label in labels), sympy.Integer(0))
    source_total = parse_symbolic(page_rows[-1][2])
    total_equal = _same_real_algebraic(source_total, exact_total)
    if not total_equal:
        residuals.append({
            "kind": "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE",
            "source_token": page_rows[-1][2],
            "source_exact_identity": _real_root_identity(source_total),
            "derived_exact_identity": _real_root_identity(exact_total),
        })
    page_precision[_nearest_decimal(exact_total, page_rows[-1][1])] += 1
    csv_precision[_nearest_decimal(exact_total, csv_tokens[-1])] += 1
    return {
        "profile": PROFILE,
        "reference_id": REFERENCE_ID,
        "ring": SOURCE._portable_ring(ring),
        "rank": len(labels),
        "page_csv_exact_N_match": True,
        "object_count": len(labels),
        "symbolic_object_equalities_proved": symbolic_equalities,
        "symbolic_total_equality_proved": total_equal,
        "scientific_residuals": residuals,
        "golden_ratio_definition_proved": phi_prose,
        "page_decimal_unique_nearest_count": len(labels) + 1,
        "csv_decimal_unique_nearest_count": len(labels) + 1,
        "page_decimal_places": dict(sorted(page_precision.items())),
        "csv_decimal_places": dict(sorted(csv_precision.items())),
        "characteristic_polynomials": {
            label: list(characteristic_polynomials[label])
            for label in labels
        },
        "decimal_values_are_exact_claims": False,
        "source_correctness_authority_granted": False,
        "record_disposition_granted": False,
        "external_error_claimed": False,
        "external_reproduction_authority_granted": False,
        "release_authority_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
    }


def validate_pinned_corpus(configured_root, *, selected_rings=None, progress=None):
    """Check all listed pages or an explicit subset; never imply wider coverage.

    ``progress(completed, total, ring)`` observes record boundaries only.
    The default result remains the full-snapshot comparison.
    """
    root = SOURCE._resolve_root(configured_root)
    list_raw = open(
        os.path.join(root, "pages", "Lists", "losmffr.md"), "rb").read()
    rings = [token.decode("ascii") for token in SOURCE.RING_LINK.findall(
        list_raw)]
    if not rings or len(rings) != len(set(rings)):
        raise AnyonWikiFPDimensionRejected(
            "pinned based-ring page list is empty or repeated")
    if selected_rings is not None:
        selected_rings = list(selected_rings)
        if (not selected_rings or
                len(selected_rings) != len(set(selected_rings)) or
                not set(selected_rings).issubset(rings)):
            raise AnyonWikiFPDimensionRejected(
                "selected records must be nonempty, distinct listed rings")
        rings = selected_rings
    rings = sorted(rings)

    def report(completed, ring):
        if progress is not None:
            try:
                progress(completed, len(rings), ring)
            except Exception:
                # Observation cannot change the mathematical comparison.
                pass

    totals = Counter()
    page_places = Counter()
    csv_places = Counter()
    residual_records = []
    record_results = []
    for ring in rings:
        report(totals["records"], ring)
        base = os.path.join(root, "data", "FusionRings", ring)
        result = validate_record(
            open(os.path.join(root, "pages", "FRPages", ring + ".md"),
                 "rb").read(),
            open(os.path.join(base, "multtab.csv"), "rb").read(),
            open(os.path.join(base, "qdims.csv"), "rb").read(),
            ring)
        totals["records"] += 1
        totals["objects"] += result["object_count"]
        totals["symbolic"] += result[
            "symbolic_object_equalities_proved"] + int(
                result["symbolic_total_equality_proved"])
        totals["residuals"] += len(result["scientific_residuals"])
        for residual in result["scientific_residuals"]:
            totals[residual["kind"]] += 1
            residual_records.append({"ring": ring, **residual})
        totals["phi_definitions"] += int(
            result["golden_ratio_definition_proved"])
        totals["page_decimals"] += result[
            "page_decimal_unique_nearest_count"]
        totals["csv_decimals"] += result[
            "csv_decimal_unique_nearest_count"]
        page_places.update(result["page_decimal_places"])
        csv_places.update(result["csv_decimal_places"])
        record_results.append({
            "ring": result["ring"],
            "source_record_id": "anyonwiki:based-ring:" + ring,
            "source_locator": "pages/Lists/losmffr.md#" + ring,
            "rank": result["rank"],
            "object_count": result["object_count"],
            "exact_symbolic_equality_count": (
                result["symbolic_object_equalities_proved"] +
                int(result["symbolic_total_equality_proved"])),
            "golden_ratio_definition_proved": result[
                "golden_ratio_definition_proved"],
            "page_decimal_unique_nearest_count": result[
                "page_decimal_unique_nearest_count"],
            "csv_decimal_unique_nearest_count": result[
                "csv_decimal_unique_nearest_count"],
            "page_decimal_places": {
                str(key): value for key, value in
                result["page_decimal_places"].items()},
            "csv_decimal_places": {
                str(key): value for key, value in
                result["csv_decimal_places"].items()},
            "scientific_residuals": result["scientific_residuals"],
        })
        del result
    report(totals["records"], None)
    output = {
        "profile": PROFILE,
        "pinned_snapshot_record_count": totals["records"],
        "pinned_snapshot_object_count": totals["objects"],
        "exact_symbolic_equality_count": totals["symbolic"],
        "scientific_residual_candidate_count": totals["residuals"],
        "scientific_residual_candidate_kinds": {
            key: totals[key] for key in sorted(totals)
            if key.startswith("SOURCE_")
        },
        "scientific_residual_candidates": residual_records,
        "record_results": record_results,
        "golden_ratio_definition_count": totals["phi_definitions"],
        "page_decimal_unique_nearest_count": totals["page_decimals"],
        "csv_decimal_unique_nearest_count": totals["csv_decimals"],
        "page_decimal_places": dict(sorted(page_places.items())),
        "csv_decimal_places": dict(sorted(csv_places.items())),
        "all_selected_records_processed": True,
        "pinned_counts_are_capability_limits": False,
        "decimal_values_are_exact_claims": False,
        "source_correctness_authority_granted": False,
        "record_disposition_granted": False,
        "external_error_claimed": False,
        "external_reproduction_authority_granted": False,
        "release_authority_granted": False,
        "writer_authority_granted": False,
        "product_authority_granted": False,
    }
    if selected_rings is not None:
        output["selected_records"] = rings
    return output
