#!/usr/bin/env python3
"""Regression tests for retained scientific completeness boundaries."""

import itertools
import json
import os
import copy
import io
import tempfile
from contextlib import redirect_stdout
from collections import Counter
from unittest.mock import patch

import sympy

import characterize as CH
import coverage_audit as CA
import solver_verifier_exact_modular_datum_comparison as MODULAR_COMPARISON
import identity as ID
from autotqft.backends import exact_algebraic as NF
import obstructions as OB
import oracle as OR
import negative_test as NEGATIVE
from autotqft.verification import scalar as FC
import verify_modular as MOD


_HERE = os.path.dirname(os.path.abspath(__file__))


def _assert_raises(exception_type, action):
    try:
        action()
    except exception_type:
        return
    raise AssertionError("expected %s" % exception_type.__name__)


def _fixture(name):
    with open(os.path.join(_HERE, "fixtures", "braided", name + ".json")) as fh:
        return json.load(fh)


def rank_three_ring_controls():
    """All 625 self-dual rank-three tables in the declared coefficient box.

    Directly multiplying a*a*b and a*b*b leaves the single condition
    1+p*r+q*s=q*q+r*r. No category existence follows from ring associativity.
    """
    for p,q,r,s in itertools.product(range(5), repeat=4):
        products = {
            ("a","a"): {"1":1,"a":p,"b":q},
            ("a","b"): {"a":q,"b":r},
            ("b","a"): {"a":q,"b":r},
            ("b","b"): {"1":1,"a":r,"b":s},
        }
        for a in ("1","a","b"):
            products["1",a] = products[a,"1"] = {a:1}
        spec = dict(schema_version="BasedRingPresentationSpec@v1",
            convention_version="autotqft-basedring-conventions@v0-draft",
            basis_labels=["1","a","b"], unit_label="1",
            dual={a:a for a in ("1","a","b")},
            fusion_coefficients=[dict(a=a,b=b,c=c,n=n) for (a,b),values in products.items()
                                 for c,n in values.items() if n])
        yield spec, 1+p*r+q*s == q*q+r*r


def negative_cli_controls():
    # Increasing s*s -> 1 to 2 remains associative but breaks simple-unit
    # pairing. A falsely accepting primary must not be excused as a valid ring.
    with patch.object(NEGATIVE.BR, "check", return_value={"outcome": "PROVED"}), \
            patch.object(NEGATIVE, "GOOD", ["semion"]), redirect_stdout(io.StringIO()):
        report = NEGATIVE.test_object("semion")
        assert [row["perturbation"] for row in report["sneak_through"]] == ["N[s,s->1]+1"]
        assert not report["valid_alternatives"]
        assert NEGATIVE.main([]) == 1
    good = dict(object="synthetic", n=1, n_rejected=1, valid_alternatives=[],
                sneak_through=[], results=[])
    bad = dict(good, n_rejected=0, sneak_through=[dict(perturbation="broken", level="fusion_category")])
    with patch.object(NEGATIVE, "GOOD", ["synthetic"]), redirect_stdout(io.StringIO()):
        with patch.object(NEGATIVE, "test_object", return_value=good), \
                patch.object(NEGATIVE, "open", create=True, side_effect=AssertionError("default CLI wrote a file")):
            assert NEGATIVE.main([]) == 0
        with patch.object(NEGATIVE, "test_object", return_value=bad):
            assert NEGATIVE.main([]) == 1
        with tempfile.TemporaryDirectory(prefix="negative-report-control-") as temporary, \
                patch.object(NEGATIVE, "test_object", return_value=good):
            output = os.path.join(temporary, "report.json")
            assert NEGATIVE.main(["--output", output]) == 0
            with open(output, encoding="utf-8") as handle:
                assert json.load(handle) == {"schema": "NegativeReport@v0", "reports": [good]}
            _assert_raises(FileExistsError, lambda: NEGATIVE.main(["--output", output]))


def unit_coherence_controls(spec):
    """Every unit-sector polynomial, with arbitrary independent nonunit F/R.

    None is zero and () is one. A monomial is a sorted tuple of formal
    factors; Counter comparison checks polynomials without numeric examples
    or using the category's actual associator/braiding solutions.
    """
    labels, unit, Nc, _ = FC.fusion_data(spec)
    def F(a, b, c, d, e, f):
        if not (Nc(a,b,e) and Nc(e,c,d) and Nc(b,c,f) and Nc(a,f,d)):
            return None
        return () if unit in (a,b,c) else (("F",a,b,c,d,e,f),)
    def R(a, b, c, inverse):
        if not Nc(a,b,c):
            return None
        return () if unit in (a,b) else (("Rinv" if inverse else "R",a,b,c),)
    def mul(*factors):
        return (None if None in factors else
                tuple(sorted(itertools.chain.from_iterable(factors))))
    def polynomial(terms):
        return Counter(term for term in terms if term is not None)
    counts = [0, 0]
    for a,b,c,d in itertools.product(labels, repeat=4):
        if unit not in (a,b,c,d):
            continue
        for e,f,g,k,l in itertools.product(labels, repeat=5):
            lhs = mul(F(f,c,d,e,g,l), F(a,b,l,e,f,k))
            rhs = [mul(F(a,b,c,g,f,h), F(a,h,d,e,g,k), F(b,c,d,k,h,l)) for h in labels]
            assert polynomial([lhs]) == polynomial(rhs), (a,b,c,d,e,f,g,k,l)
            counts[0] += 1
    for a,b,c,d,e,g in itertools.product(labels, repeat=6):
        if unit not in (a,b,c):
            continue
        for inverse in (False, True):
            lhs = mul(R(a,c,e,True), F(a,c,b,d,e,g), R(b,c,g,True)) if inverse else \
                  mul(R(c,a,e,False), F(a,c,b,d,e,g), R(c,b,g,False))
            rhs = [mul(F(c,a,b,d,e,f), F(a,b,c,d,f,g),
                       R(f,c,d,True) if inverse else R(c,f,d,False)) for f in labels]
            assert polynomial([lhs]) == polynomial(rhs), (a,b,c,d,e,g,inverse)
            counts[1] += 1
    n = len(labels)
    assert counts == [(n**4 - (n-1)**4)*n**5, 2*(n**3 - (n-1)**3)*n**3]


def main():
    negative_cli_controls()
    # Canonical exact decoders hand off values, not expression strings to
    # reparse. Both profiles retain their whole legacy outcome and evidence.
    for name in NEGATIVE.GOOD:
        spec = _fixture(name)
        unit_coherence_controls(spec)
        expected = (FC.check(spec), FC.check_braided(spec))
        for table in ("f_symbols", "r_symbols"):
            spec[table] = {key: FC.exact_value(value) for key, value in spec[table].items()}
        def decoded_only(value):
            assert isinstance(value, sympy.Expr), "decoded value became a legacy string"
            return value
        with patch.object(FC, "exact_value", side_effect=decoded_only):
            assert (FC.check(spec), FC.check_braided(spec)) == expected
    for spec, associative in rank_three_ring_controls():
        result = OB.VBR.check(spec)
        assert result["outcome"] == ("PROVED" if associative else "DISPROVED")
        assert result["predicate"] == (None if associative else "associativity")
    # An engine-side radical count is valuable exact evidence, but it cannot
    # enter the release-facing completeness lane before an independent replay.
    assert not CA._hex_admitted(
        {"certified": True, "trust": "engine"})
    assert CA._hex_admitted(
        {"certified": True, "trust": "theorem"})
    assert CA._hex_admitted(
        {"certified": True, "trust": "witnessed",
         "replay": {"replayed": True}})
    assert not CA._hex_admitted(
        {"certified": True, "trust": "witnessed",
         "replay": {"replayed": False}})

    # Historical NOCAT schema/grade validity is not an independent replay of
    # the certificate content and therefore cannot close current coverage.
    assert not CA._nocat_admitted({}, {})
    assert not CA._nocat_admitted(
        {"classification": {"type": "no_categorification"}},
        {"NOCAT:forged": {"evidence_validity": "VALID"}})

    # Exhaustive accounting is necessary but not sufficient for scientific
    # closure: a named timeout/capability wall remains an open obligation.
    accounting_only = CA._summary([
        {"unaccounted": 0, "deferred": 1},
    ])
    assert accounting_only["accounting_green"]
    assert not accounting_only["audited_scope_complete"]
    fully_closed = CA._summary([
        {"unaccounted": 0, "deferred": 0},
    ])
    assert fully_closed["audited_scope_complete"]

    # Prose cannot certify a ring or change the evidence denominator. Missing
    # per-ring bindings are explicitly deferred, without rewriting the ledger.
    for verdict in ("353/353 DEFINITIVE", "999999/353", "not a count", None):
        rings = CA._union_ring_coverage({"count": 353, "verdict": verdict})
        assert (rings["total"], rings["definitive"], rings["deferred"],
                rings["unaccounted"]) == (353, 0, 353, 0)
        assert CA._summary([rings])["accounting_green"]
        assert not CA._summary([rings])["audited_scope_complete"]
    assert CA._union_ring_coverage({"count": 353}) == rings
    for invalid_count in (-1, True, "353"):
        _assert_raises(ValueError, lambda: CA._union_ring_coverage(
            {"count": invalid_count, "verdict": "353/353"}))

    # A historical R-spine minted under the inverted relative R character is a
    # named remint obligation, never current equivalence or coverage evidence.
    # An entry also covered by a current F/R spine remains definitive.
    entry_ids = {
        "SOLVED:FR_2_1/current-f",
        "SOLVED:FR_2_1/current-r",
        "SOLVED:FR_2_1/stale-r",
        "SOLVED:FR_2_1/both",
        "SOLVED:FR_8_1_0_1/tail",
        "SOLVED:FR_2_1/leak",
    }
    spines = [
        {"level": "F", "members": [
            "SOLVED:FR_2_1/current-f",
            "SOLVED:FR_2_1/both",
        ]},
        {"level": "R",
         "equivalence_ruleset": CA.JOINT_GAUGE_RULESET,
         "members": ["SOLVED:FR_2_1/current-r"]},
        {"level": "R", "equivalence_ruleset": "equivalence@v1",
         "members": [
             "SOLVED:FR_2_1/stale-r",
             "SOLVED:FR_2_1/both",
         ]},
    ]
    spine_coverage = CA._spine_coverage(entry_ids, spines)
    assert spine_coverage["n_current"] == 2
    assert spine_coverage["n_stale_r"] == 1
    assert spine_coverage["covered"] == {
        "SOLVED:FR_2_1/current-f",
        "SOLVED:FR_2_1/current-r",
        "SOLVED:FR_2_1/both",
    }
    assert spine_coverage["stale_r"] == {
        "SOLVED:FR_2_1/stale-r"}
    assert spine_coverage["rank8_tail"] == {
        "SOLVED:FR_8_1_0_1/tail"}
    assert spine_coverage["unaccounted"] == {
        "SOLVED:FR_2_1/leak"}

    # The retired GH diagnostic once stopped after 20,000 relabelings.
    # Exercise both CURRENT exact comparison kernels through all 8! supplied
    # unit-preserving bijections, with the only match last. These synthetic
    # S/h arrays test matching, not modular validity or a based-ring fibre;
    # those are independently checked at the public comparison boundary.
    labels = [str(i) for i in range(9)]
    mappings = [{"images": [{"source_label": a, "product_label": b}
                 for a, b in zip(labels, [labels[0], *permutation]) ]}
                for permutation in itertools.permutations(labels[1:])]
    phases = {a: [int(value.p), int(value.q)] for a, value in
              zip(labels, (sympy.Rational(i, 9) for i in range(9)))}
    datum = {"labels": labels, "twist_phases_mod_1": phases,
             "anyonwiki_convention_s": [
                 {"row_label": a, "column_label": b, "exact_value": {"rat": [0, 1]}}
                 for a in labels for b in labels]}
    source = {**datum, "twist_phases_mod_1": {
        row["source_label"]: phases[row["product_label"]]
        for row in mappings[-1]["images"]}}
    primary = MODULAR_COMPARISON._primary_evaluate(source, datum, mappings)
    independent = MODULAR_COMPARISON.INDEPENDENT._evaluate_validated(source, datum, mappings)
    assert primary == independent and len(primary) == 40320
    assert [i for i, row in enumerate(primary) if row["state"] == "EXACT_MATCH"] == [40319]
    assert all(row["s_coordinate_comparison_count"] == 81 and
               row["h_coordinate_comparison_count"] == 9 for row in primary)

    # An undecidable exact nonzero test cannot establish braiding
    # invertibility. It is operationally unresolved, never silently treated as
    # nonzero.
    original_zero_status = FC.NF.zero_status
    calls = [0]

    def first_unknown_then_exact(x):
        calls[0] += 1
        return "unknown" if calls[0] == 1 else original_zero_status(x)

    FC.NF.zero_status = first_unknown_then_exact
    try:
        assert FC.check_braided(_fixture("semion"))["outcome"] == FC.UNRESOLVED
    finally:
        FC.NF.zero_status = original_zero_status

    # Common-field hexagons and the complete symbolic fallback must keep
    # all positive/first-failure bytes, including every original N/F/R
    # perturbation. The fallback cannot skip the necessary full F check.
    original_field = FC.NF.Field
    redundant_zero = _fixture("semion")
    redundant_zero["r_symbols"]["s|s|s"] = "CRootOf(x**2-2,1)-sqrt(2)"
    redundant_zero["r_symbols"]["1|s|s"] = "1+CRootOf(x**2-2,1)-sqrt(2)"
    assert FC.check_braided(redundant_zero)["outcome"] == FC.PROVED
    for name in NEGATIVE.GOOD:
        good = _fixture(name)
        cases = [good] + [spec for _label, _level, spec in NEGATIVE.perturbations(good)]
        for spec in cases:
            field_result = FC.check_braided(spec)
            calls = [0]

            def without_fr_field(generators):
                calls[0] += 1
                if calls[0] == 2:
                    raise NF.FieldConstructionError("forced F/R field unavailable")
                return original_field(generators)

            FC.NF.Field = without_fr_field
            try:
                assert FC.check_braided(spec) == field_result
                assert calls[0] <= 2
                if spec is good:
                    assert calls[0] == 2 and field_result["outcome"] == FC.PROVED
            finally:
                FC.NF.Field = original_field

    # The legacy FP-dimensional modular oracle must fail closed when its
    # unitary-profile exact test is undecidable, and must classify a proved
    # profile failure rather than calling a valid braided object inconsistent.
    original_braided_check = FC.check_braided
    original_mod_zero_status = MOD.NF.zero_status
    FC.check_braided = lambda _spec: {"outcome": FC.PROVED}
    try:
        MOD.NF.zero_status = lambda _x: "unknown"
        assert MOD.check(_fixture("semion"))["outcome"] == MOD.UNRESOLVED
        MOD.NF.zero_status = lambda _x: "nonzero"
        assert MOD.check(_fixture("semion"))["outcome"] == MOD.NOT_UNITARY
    finally:
        FC.check_braided = original_braided_check
        MOD.NF.zero_status = original_mod_zero_status

    # An undecided exact modular-data comparison cannot prove distinctness.
    semion = _fixture("semion")
    semion_modular = MOD.check(semion)
    original_identity_mod_check = ID.MOD.check
    original_identity_zero_status = ID.NF.zero_status
    ID.MOD.check = lambda _spec: semion_modular
    ID.NF.zero_status = lambda _x: "unknown"
    try:
        assert ID.modular_equivalent(semion, semion)["outcome"] == ID.INDETERMINATE
    finally:
        ID.MOD.check = original_identity_mod_check
        ID.NF.zero_status = original_identity_zero_status

    # Unknown determinant equality cannot certify Deligne primality.
    original_characterize_zero_status = CH.NF.zero_status
    CH.NF.zero_status = lambda _x: "unknown"
    try:
        labels = ["1", "a", "b"]
        dual = {label: label for label in labels}
        fusion = {("1", x, x): 1 for x in labels}
        fusion.update({(x, "1", x): 1 for x in labels})
        fusion.update({("a", "a", "1"): 1, ("b", "b", "1"): 1})
        Nc = lambda a, b, c: fusion.get((a, b, c), 0)
        S = {(a, b): 1 if a == b else 0 for a in labels for b in labels}
        assert CH._factorization(labels, "1", Nc, dual, S)["prime"] is None
    finally:
        CH.NF.zero_status = original_characterize_zero_status

    # Number-field torsion is theorem-bounded by the tower law and complete
    # inverse-totient enumeration, not by a guessed maximum order.
    assert MOD._root_of_unity_torsion_exponent(1) == 2
    assert MOD._root_of_unity_torsion_exponent(2) == 12
    assert MOD._root_of_unity_torsion_exponent(4) == 120
    exact_large_order = CH._exact_root_of_unity_order(
        sympy.exp(2 * sympy.pi * sympy.I / 841))
    assert exact_large_order == (841, None)

    # A secondary-oracle equality miss that is exact-decision-unknown is not a
    # scientific disagreement or novelty claim.
    original_oracle_zero_status = OR.NF.zero_status
    OR.NF.zero_status = lambda _x: "unknown"
    try:
        assert OR._exact_multiset_match([1], [1]) == "unknown"
    finally:
        OR.NF.zero_status = original_oracle_zero_status

    # A failed exact minimal-polynomial computation is an unresolved obstruction,
    # never permission to substitute a heuristic algebraic reconstruction.
    original_minpoly = OB.sympy.minimal_polynomial
    original_nsimplify = OB.sympy.nsimplify
    nsimplify_called = [False]

    def fail_minpoly(*_args, **_kwargs):
        raise NotImplementedError("forced exact minpoly miss")

    def record_nsimplify(*args, **kwargs):
        nsimplify_called[0] = True
        return original_nsimplify(*args, **kwargs)

    OB.sympy.minimal_polynomial = fail_minpoly
    OB.sympy.nsimplify = record_nsimplify
    try:
        assert OB._is_d_number(2) is None
        assert not nsimplify_called[0]
    finally:
        OB.sympy.minimal_polynomial = original_minpoly
        OB.sympy.nsimplify = original_nsimplify

    # One central-element polynomial replaces the composite sum of individual
    # Perron roots. Check the actual integer matrix against sum N_a N_a^T,
    # including a reducible noncommutative group-ring operator. No assumption
    # of simple spectrum, irreducibility or braiding may enter this reduction.
    original_real_roots = OB.sympy.real_roots
    from category_l0_release import based_ring_spec_from_l0_leaf
    ring_specs = []
    for rank in range(1, 8):
        with open(os.path.join(_HERE, "..", "rings", "rings_rank%d.json" % rank)) as handle:
            ring_specs.extend(based_ring_spec_from_l0_leaf(leaf)
                for leaf in json.load(handle)["replay"]["rings"])
    with open(os.path.join(_HERE, "fixtures", "vec_s3.json")) as handle:
        ring_specs.append(json.load(handle))
    # Reuse the original noncommutative N fixture. Fusion-path pruning must
    # not commute factors or accept a changed associator.
    noncommutative = FC.as_fusion_spec(ring_specs[-1])
    multiply = {(r["a"], r["b"]): r["c"] for r in noncommutative["fusion_coefficients"]}
    assert any(multiply[a, b] != multiply[b, a] for a, b in multiply)
    nonunit = [a for a in noncommutative["basis_labels"] if a != noncommutative["unit_label"]]
    noncommutative["f_symbols"] = {
        "|".join((a, b, c, multiply[multiply[a, b], c], multiply[a, b], multiply[b, c])): "1"
        for a, b, c in itertools.product(nonunit, repeat=3)}
    assert len(noncommutative["f_symbols"]) == 125
    assert FC.check(noncommutative)["outcome"] == FC.PROVED
    broken = copy.deepcopy(noncommutative)
    broken["f_symbols"][next(iter(broken["f_symbols"]))] = "2"
    assert FC.check(broken)["outcome"] == FC.DISPROVED
    for spec in ring_specs:
        labels = spec["basis_labels"]
        fusion = {(r["a"], r["b"], r["c"]): r["n"] for r in spec["fusion_coefficients"]}
        expected = sympy.zeros(len(labels))
        for a in labels:
            matrix = sympy.Matrix([[fusion.get((a, b, c), 0) for c in labels] for b in labels])
            expected += matrix * matrix.T
        polynomials = []
        def recorded_roots(polynomial):
            polynomials.append(polynomial)
            return original_real_roots(polynomial)
        OB.sympy.real_roots = recorded_roots
        try:
            result = OB.frobenius_perron_global_dimension(spec)
        finally:
            OB.sympy.real_roots = original_real_roots
        assert result > 0 and len(polynomials) == 1
        polynomial = polynomials[0]
        assert polynomial == sympy.Poly(expected.charpoly(polynomial.gen).as_expr(), polynomial.gen)
    assert result == 6  # Vec(S3), not Rep(S3); every simple dimension is one.
    for replacement in (lambda _p: [], fail_minpoly):
        OB.sympy.real_roots = replacement
        try:
            assert OB.check(ring_specs[0], target="fusion")["outcome"] == OB.UNRESOLVED
            invalid = copy.deepcopy(ring_specs[0]); invalid["unit_label"] = "absent"
            assert OB.check(invalid, target="fusion")["outcome"] == OB.INPUT_INVALID
        finally:
            OB.sympy.real_roots = original_real_roots

    # Ostrik Lemma 2.7(v)'s minimal-polynomial coefficient criterion is exact
    # and agrees with the former Lemma 2.7(ii) quotient-of-conjugates route on
    # small independently tractable algebraic integers.  The coefficient route
    # avoids a fresh minimal-polynomial factorization for every quotient.
    def quotient_of_conjugates_reference(value):
        t = sympy.Symbol("t")
        conjugates = sympy.Poly(
            sympy.minimal_polynomial(value, t), t).all_roots()
        undecided = False
        for conjugate in conjugates:
            integral = OB._is_algebraic_integer(
                sympy.simplify(value / conjugate))
            if integral is False:
                return False
            undecided = undecided or integral is None
        return None if undecided else True

    d_number_examples = (
        sympy.Integer(2),
        sympy.sqrt(2),
        2 + sympy.sqrt(2),
        (1 + sympy.sqrt(13)) / 2,
        sympy.CRootOf(
            sympy.Symbol("x") ** 3 - 26 * sympy.Symbol("x") ** 2
            + 148 * sympy.Symbol("x") - 148,
            2),
    )
    for example in d_number_examples:
        assert OB._is_d_number(example) == quotient_of_conjugates_reference(
            example)
    assert OB._is_d_number(2 + sympy.sqrt(2)) is True
    assert OB._is_d_number((1 + sympy.sqrt(13)) / 2) is False
    # Ostrik's Example 1.6 uses this polynomial and Lemma 2.7(v) to rule out
    # categorification; every root has the same minimal polynomial.
    assert OB._is_d_number(d_number_examples[-1]) is False
    paper_decision, paper_certificate = OB._d_number_decision(
        d_number_examples[-1])
    assert paper_decision is False
    assert paper_certificate == {
        "criterion": "Ostrik-arXiv-0810.3242v2-Lemma-2.7(v)",
        "degree": 3,
        "minimal_polynomial_coefficients": [1, -26, 148, -148],
        "coefficient_divisibility_checks": [
            {"index": 1, "coefficient": -26,
             "coefficient_power": -17576, "constant_power": 148,
             "divisible": False},
            {"index": 2, "coefficient": 148,
             "coefficient_power": 3241792, "constant_power": 21904,
             "divisible": True},
            {"index": 3, "coefficient": -148,
             "coefficient_power": -3241792, "constant_power": 3241792,
             "divisible": True},
        ],
    }
    assert OB.validate_d_number_certificate(
        d_number_examples[-1], paper_certificate) is False
    changed_coefficient = copy.deepcopy(paper_certificate)
    changed_coefficient["minimal_polynomial_coefficients"][1] = -25
    _assert_raises(
        ValueError,
        lambda: OB.validate_d_number_certificate(
            d_number_examples[-1], changed_coefficient))
    changed_check = copy.deepcopy(paper_certificate)
    changed_check["coefficient_divisibility_checks"][0]["divisible"] = True
    _assert_raises(
        ValueError,
        lambda: OB.validate_d_number_certificate(
            d_number_examples[-1], changed_check))
    bool_degree = copy.deepcopy(paper_certificate)
    bool_degree["degree"] = True
    _assert_raises(
        ValueError,
        lambda: OB.validate_d_number_certificate(
            d_number_examples[-1], bool_degree))
    # Without a monic integral minimal polynomial the theorem premise has not
    # been established; this remains unresolved rather than becoming a false
    # obstruction.
    assert OB._d_number_decision(sympy.Rational(1, 2)) == (None, None)
    original_obstruction_minpoly = OB._minpoly
    obstruction_minpoly_calls = []

    def counted_obstruction_minpoly(*args, **kwargs):
        obstruction_minpoly_calls.append((args, kwargs))
        return original_obstruction_minpoly(*args, **kwargs)

    OB._minpoly = counted_obstruction_minpoly
    try:
        assert OB._is_d_number(d_number_examples[-1]) is False
        assert len(obstruction_minpoly_calls) == 1
    finally:
        OB._minpoly = original_obstruction_minpoly

    # Common-field construction failure is a typed unresolved scientific state,
    # not a silent fallback to QQ and not an uncaught checker crash.
    original_field = FC.NF.Field
    original_modular_braided_check = FC.check_braided

    def fail_field(_generators):
        raise FC.NF.FieldConstructionError("forced field miss")

    FC.NF.Field = fail_field
    try:
        assert FC.check(_fixture("semion"))["outcome"] == FC.UNRESOLVED
        FC.check_braided = lambda _spec: {"outcome": FC.PROVED}
        assert MOD.check(_fixture("semion"))["outcome"] == MOD.UNRESOLVED
    finally:
        FC.NF.Field = original_field
        FC.check_braided = original_modular_braided_check

    # Repeated F occurrences share only their exact local field conversion.
    # Every check constructs a fresh field; no input or domain value is mutated.
    fields = []

    class CountedField(original_field):
        def __init__(self, generators):
            super().__init__(generators)
            self.coerced = []
            fields.append(self)

        def __call__(self, value):
            self.coerced.append(value)
            return super().__call__(value)

    for name in NEGATIVE.GOOD:
        spec = _fixture(name)
        unchanged = copy.deepcopy(spec)
        expected = FC.check(spec)
        for _ in range(2):
            with patch.object(NF, "Field", CountedField):
                assert FC.check(spec) == expected
            assert fields[-1].coerced == list(dict.fromkeys(
                FC.exact_value(value) for value in spec["f_symbols"].values()))
            assert spec == unchanged
        assert fields[-1] is not fields[-2]

    # Compact F/R tables may omit convention-fixed entries, but a supplied
    # redundant entry must not be silently overwritten by the accessor.
    bad_unit_f = copy.deepcopy(_fixture("semion"))
    bad_unit_f["f_symbols"]["1|s|s|1|s|1"] = "2"
    assert FC.check(bad_unit_f)["outcome"] == FC.INPUT_INVALID
    bad_forbidden_f = copy.deepcopy(_fixture("semion"))
    bad_forbidden_f["f_symbols"]["s|s|s|s|s|s"] = "1"
    assert FC.check(bad_forbidden_f)["outcome"] == FC.INPUT_INVALID
    bad_unit_r = copy.deepcopy(_fixture("semion"))
    bad_unit_r["r_symbols"]["1|s|s"] = "2"
    assert FC.check_braided(bad_unit_r)["outcome"] == FC.INPUT_INVALID
    bad_forbidden_r = copy.deepcopy(_fixture("semion"))
    bad_forbidden_r["r_symbols"]["s|s|s"] = "1"
    assert FC.check_braided(bad_forbidden_r)["outcome"] == FC.INPUT_INVALID

    # Exact-table checkers reject symbolic placeholders and floating-point
    # approximations at the input boundary.
    symbolic_f = copy.deepcopy(_fixture("semion"))
    symbolic_f["f_symbols"]["s|s|s|s|1|1"] = "x"
    assert FC.check(symbolic_f)["outcome"] == FC.INPUT_INVALID
    floating_r = copy.deepcopy(_fixture("semion"))
    floating_r["r_symbols"]["s|s|1"] = 1.0
    assert FC.check_braided(floating_r)["outcome"] == FC.INPUT_INVALID

    # A legacy Boolean helper must not collapse an undecidable or approximate
    # equality into False; callers either consume the three-valued result or
    # receive a typed exception.
    assert NF.zero_status(0.1) == "unknown"
    try:
        NF.is_zero(0.1)
    except NF.ExactDecisionUnknown:
        pass
    else:
        raise AssertionError("is_zero collapsed an unknown exact decision")

    print("completeness semantic-boundary regressions: PASS")


if __name__ == "__main__":
    main()
