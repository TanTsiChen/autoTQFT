"""Focused adversarial controls for exact AnyonWiki FP dimensions."""
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

import sympy

sys.path.insert(0, os.path.dirname(__file__))

import anyonwiki_fp_dimensions as FP


RING = "FR_2_1_0_2"
MULTTAB = (
    b"1,1,1,1\n"
    b"1,2,2,1\n"
    b"2,1,2,1\n"
    b"2,2,1,1\n"
    b"2,2,2,1\n")
QDIMS = b"1.000000000000000, 1.618033988749895, 3.618033988749895"
PAGE = br"""# Fusion Rules

$$
\begin{array}{|ll|}
\hline
\mathbf{1} & \mathbf{2}\\
\mathbf{2} & \mathbf{1}+\mathbf{2}\\
\hline
\end{array}
$$

# Frobenius-Perron Dimensions

| Particle | Numeric | Symbolic |
| :------ | :------ | :------ |
| $$ \mathbf{1} $$ | $$ 1. $$ | $$ 1 $$ |
| $$ \mathbf{2} $$ | $$ 1.61803 $$ | $$ \phi $$ |
| $$ \mathcal{D}_{FP}^2 $$ | $$ 3.61803 $$ | $$ 2 + \phi $$ |

The Frobenius-Perron dimension of the non-trivial element equals the golden ratio $$\phi = \frac{1+\sqrt{5}}{2}$$ and appears in a lot of the formulas. To save space we will keep using the abbreviation $$\phi$$ in what follows.

# Characters

unused
"""


def _must_fail(action):
    try:
        action()
    except FP.AnyonWikiFPDimensionRejected:
        return
    raise AssertionError("malformed FP input was accepted")


def main():
    # Unknown symbolic grammar is still unsupported, but the parser must not
    # replace or reject text merely for its Unicode normalization form.
    assert FP._RestrictedFPTeX('e\u0301').text == 'e\u0301'
    _must_fail(lambda: FP.parse_symbolic('e\u0301'))
    result = FP.validate_record(PAGE, MULTTAB, QDIMS, RING)
    assert result["symbolic_object_equalities_proved"] == 2
    assert result["symbolic_total_equality_proved"] is True
    assert result["scientific_residuals"] == []
    assert result["golden_ratio_definition_proved"] is True
    assert result["page_decimal_places"] == {0: 1, 5: 2}
    assert result["csv_decimal_places"] == {15: 3}
    assert all(
        result[key] is False for key in (
            "decimal_values_are_exact_claims",
            "source_correctness_authority_granted",
            "record_disposition_granted",
            "external_error_claimed",
            "external_reproduction_authority_granted",
            "release_authority_granted",
            "writer_authority_granted",
            "product_authority_granted",
        ))

    # A mathematically different but well-formed source assertion is retained
    # as a candidate residual; it is not collapsed into malformed input and is
    # never promoted directly to an external-error verdict.
    changed_symbolic = PAGE.replace(
        br"| $$ \mathbf{2} $$ | $$ 1.61803 $$ | $$ \phi $$ |",
        br"| $$ \mathbf{2} $$ | $$ 1.61803 $$ | $$ 1 $$ |")
    changed = FP.validate_record(changed_symbolic, MULTTAB, QDIMS, RING)
    assert changed["symbolic_object_equalities_proved"] == 1
    assert changed["symbolic_total_equality_proved"] is True
    assert [row["kind"] for row in changed["scientific_residuals"]] == [
        "SOURCE_SYMBOLIC_OBJECT_FP_CONFLICT_CANDIDATE"]
    assert changed["external_error_claimed"] is False

    changed_total = PAGE.replace(
        br"$$ 2 + \phi $$", br"$$ 2 + \sqrt{5} $$")
    changed = FP.validate_record(changed_total, MULTTAB, QDIMS, RING)
    assert changed["symbolic_total_equality_proved"] is False
    assert changed["scientific_residuals"][0]["kind"] == (
        "SOURCE_SYMBOLIC_TOTAL_FP_CONFLICT_CANDIDATE")

    # Decimal validation is an exact strict open half-ULP test.  A source
    # value on the tie boundary is unresolved/rejected because the source has
    # not declared a tie-breaking convention.
    _must_fail(lambda: FP._nearest_decimal(sympy.Rational(3, 2), "1."))
    _must_fail(lambda: FP.validate_record(
        PAGE.replace(b"1.61803", b"1.70000"), MULTTAB, QDIMS, RING))
    _must_fail(lambda: FP.validate_record(
        PAGE, MULTTAB,
        b"1.000000000000000, 1.7, 3.618033988749895", RING))

    # The parser is closed: exact registered algebraic/trigonometric forms
    # work, while unknown commands, ambiguous roots, or prose drift fail.
    assert FP._same_real_algebraic(
        FP.parse_symbolic(r"\frac{\sin(3\pi/7)}{\sin(\pi/7)}"),
        sympy.sin(3 * sympy.pi / 7) / sympy.sin(sympy.pi / 7))
    assert FP._same_real_algebraic(
        FP.parse_symbolic(
            r"\text{Root}\left[x^3-x^2-2 x+1,3\right]"),
        max(sympy.real_roots(sympy.Poly(
            sympy.Symbol("x") ** 3 - sympy.Symbol("x") ** 2 -
            2 * sympy.Symbol("x") + 1, sympy.Symbol("x")))))
    _must_fail(lambda: FP.parse_symbolic(r"\cos(\pi/7)"))
    _must_fail(lambda: FP.parse_symbolic(
        r"\text{Root}[x^2+1,1]"))
    _must_fail(lambda: FP.validate_record(
        PAGE.replace(b"golden ratio", b"silver ratio", 1),
        MULTTAB, QDIMS, RING))

    malformed_n = MULTTAB.replace(b"2,2,2,1", b"2,2,2,2")
    _must_fail(lambda: FP.validate_record(PAGE, malformed_n, QDIMS, RING))
    _must_fail(lambda: FP.validate_record(PAGE, MULTTAB, QDIMS + b"\n", RING))

    # Exact identities use primitive integer minpolys and exact root order;
    # no decimal selector or finite search radius enters the witness.
    identity = FP._real_root_identity((1 + sympy.sqrt(5)) / 2)
    assert identity == {
        "minimal_polynomial_coefficients": [1, -1, -1],
        "root_index": 2,
        "root_order": "ascending_real_roots_exact@v1",
    }

    # The retired S+h alias envelope added no FP mathematics. Keep its unit
    # and nontrivial exact-N/root obligations at the actual derivation owner.
    unit = FP.SOURCE.fusion_tensor_from_multtab(b"1,1,1,1", "FR_1_1_0_1")
    dimensions, _ = FP.derive_exact_dimensions(unit)
    assert dimensions == {"1": 1}
    assert FP._real_root_identity(dimensions["1"]) == {
        "minimal_polynomial_coefficients": [1, -1], "root_index": 1,
        "root_order": "ascending_real_roots_exact@v1",
    }
    fusion = FP.SOURCE.fusion_tensor_from_multtab(MULTTAB, RING)
    assert fusion == FP.SOURCE.fusion_tensor_from_page(PAGE, RING)
    dimensions, _ = FP.derive_exact_dimensions(fusion)
    assert FP._real_root_identity(dimensions["2"]) == identity
    assert FP._real_root_identity(sum(value ** 2 for value in dimensions.values())) == {
        "minimal_polynomial_coefficients": [1, -5, 5], "root_index": 2,
        "root_order": "ascending_real_roots_exact@v1",
    }
    for multiplicity in (2, True):
        malformed = {**unit, "coefficients": [["1", "1", "1", multiplicity]]}
        _must_fail(lambda: FP.derive_exact_dimensions(malformed))
    _must_fail(lambda: FP.derive_exact_dimensions(
        {**unit, "coefficients": unit["coefficients"] * 2}))
    with patch.object(FP.VBR, "check", side_effect=MemoryError):
        try:
            FP.derive_exact_dimensions(unit)
        except MemoryError:
            pass
        else:
            raise AssertionError("resource exhaustion became a scientific verdict")

    # The selection is explicit, checked before arithmetic, and never a cap.
    # The default full result keeps its original shape and mathematical data.
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        pages = root / "pages" / "FRPages"
        pages.mkdir(parents=True)
        listing = root / "pages" / "Lists" / "losmffr.md"
        listing.parent.mkdir()
        listing.write_text("{% link pages/FRPages/" + RING + ".md %}")
        (pages / (RING + ".md")).write_bytes(PAGE)
        data = root / "data" / "FusionRings" / RING
        data.mkdir(parents=True)
        (data / "multtab.csv").write_bytes(MULTTAB)
        (data / "qdims.csv").write_bytes(QDIMS)
        full = FP.validate_pinned_corpus(directory)
        events = []
        selected = FP.validate_pinned_corpus(
            directory, selected_rings=[RING],
            progress=lambda *event: events.append(event))
        assert selected.pop("selected_records") == [RING]
        assert selected == full
        assert events == [(0, 1, RING), (1, 1, None)]

        def broken_observer(*_):
            raise OSError("deliberate observation failure")

        assert FP.validate_pinned_corpus(
            directory, progress=broken_observer) == full
        for invalid in ([], [RING, RING], ["FR_2_1_0_999"], ["../outside"]):
            _must_fail(lambda: FP.validate_pinned_corpus(
                directory, selected_rings=invalid))
    print(
        "anyonwiki_fp_dimensions_test=PASS exact_symbolic_decimal "
        "strict_half_ulp residual_not_verdict closed_grammar "
        "explicit_selection observer_inert")


if __name__ == "__main__":
    main()
