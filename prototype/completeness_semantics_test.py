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
import solver_verifier_exact_modular_datum_comparison as MODULAR_COMPARISON
from autotqft.backends import exact_algebraic as NF
import obstructions as OB
import negative_test as NEGATIVE
from autotqft.verification import scalar as FC
import solver_verifier_causal_product_modular_projection_independent as MOD
import metamorphic_test as META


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


def exact_decision_failure_controls():
    """Actual consumers must retain an unavailable algebraic zero decision."""
    difference = sympy.sqrt(2)-sympy.sqrt(3)
    cases = []
    for table, key, check in (("f_symbols", "1|s|s|1|s|1", FC.check),
                               ("r_symbols", "1|s|s", FC.check_braided)):
        spec = _fixture("semion")
        spec[table][key] = 1+difference
        assert check(spec)["outcome"] == FC.INPUT_INVALID
        cases.append((spec, check, table))
    good = _fixture("semion")
    assert FC.check_braided(good)["outcome"] == FC.PROVED
    canonical = META.canonical_spec(good)
    cases.append((good, FC.check_braided, "braiding_nondegenerate"))
    with patch.object(NF, "_qqbar_is_zero", return_value=None), \
            patch.object(sympy, "minimal_polynomial", side_effect=NotImplementedError("exact backend unavailable")), \
            patch.object(sympy.Expr, "equals", side_effect=AssertionError("heuristic verdict after backend failure")):
        for spec, check, predicate in cases:
            result = check(spec)
            assert (result["outcome"], result["predicate"]) == (FC.UNRESOLVED, predicate)
        for consumer in (MOD.project, CH.characterize):
            _assert_raises(MOD.IndependentProductModularProjectionOperationalUnavailable,
                           lambda: consumer(canonical))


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
    with patch.object(NEGATIVE.BR, "check", return_value={"outcome": "PROVED"}), redirect_stdout(io.StringIO()):
        report = NEGATIVE.test_object("semion")
        assert [row["perturbation"] for row in report["sneak_through"]] == ["N[s,s->1]+1"]
        assert not report["valid_alternatives"]
    # Restore the verifier before the CLI runs its independent qualification.
    with patch.object(NEGATIVE, "GOOD", ["semion"]), \
            patch.object(NEGATIVE, "test_object", return_value=report), redirect_stdout(io.StringIO()):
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


def characterization_encoding_controls():
    """Full characterization depends on N values, not stored zero rows."""
    cases = [META.canonical_spec(_fixture(name)) for name in META.GOOD]
    with open(os.path.join(_HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")) as handle:
        cases.append(json.load(handle))
    for spec in cases:
        before = copy.deepcopy(spec)
        expected = CH.characterize(spec)
        projected = MOD.project(spec)
        fusion = {tuple(row[:3]): row[3] for row in spec["N"]}
        zeros = [[*key, 0] for key in itertools.product(spec["labels"], repeat=3)
                 if key not in fusion]
        for extra in (zeros[:1], zeros):
            changed = dict(spec, N=list(reversed(spec["N"] + extra)))
            saved = copy.deepcopy(changed)
            assert MOD.project(changed) == projected
            assert CH.characterize(changed) == expected
            assert changed == saved
        assert spec == before
    # Zero filtering must not hide bad coordinates, repeated rows or changed N.
    semion = cases[0]
    zero = ["1", "1", "s", 0]
    malformed = ([zero, zero], [zero, ["1", "1", "s", 1]],
                 [["unknown", "1", "s", 0]], [["1", "1", "s", False]],
                 [["1", "1", "s", 0.0]], [["1", "1", "s", -1]],
                 [["1", "1", "s"]])
    for rows in malformed:
        bad = dict(semion, N=semion["N"] + rows)
        _assert_raises(MOD.IndependentProductModularProjectionRejected,
                       lambda: CH.characterize(bad))
    changed = copy.deepcopy(semion)
    changed["N"][0][3] = 0
    _assert_raises(MOD.IndependentProductModularProjectionRejected,
                   lambda: CH.characterize(changed))
    print("CHARACTERIZATION_N_ENCODING_PASS five complete categories, mixed/dense zeros and malformed controls",
          flush=True)


def factorization_stream_controls():
    """A sufficient factor stops early; prime/unknown require the whole lattice."""
    labels = ["1", "a", "b", "c"]
    position = {a: i for i, a in enumerate(labels)}
    Nc = lambda a, b, c: int(position[a] ^ position[b] == position[c])
    dual = {a: a for a in labels}
    # Exact unnormalized S for semion squared and toric code, respectively.
    dot = lambda i, j: (i & j).bit_count() % 2
    symplectic = lambda i, j: ((i & 1) * (j >> 1) + (i >> 1) * (j & 1)) % 2
    original = CH.SPINE.iter_fusion_subrings
    for pairing, zero_status, expected, count in ((dot, None, False, 3),
                                                  (symplectic, None, True, 5),
                                                  (dot, "unknown", None, 5)):
        visited = []
        def tracked(*args):
            for subset in original(*args):
                visited.append(subset)
                yield subset
        S = {(a, b): (-1) ** pairing(position[a], position[b]) for a in labels for b in labels}
        exact_zero = CH.NF.zero_status
        with patch.object(CH.SPINE, "fusion_subrings", side_effect=AssertionError("eager factor census")), \
                patch.object(CH.SPINE, "iter_fusion_subrings", side_effect=tracked), \
                patch.object(CH.NF, "zero_status", side_effect=lambda value: zero_status or exact_zero(value)):
            result = CH._factorization(labels, "1", Nc, dual, S)
        assert result["prime"] is expected, result
        assert len(visited) == count, visited
        if expected is False:
            assert result["factor_labels"] == ["b"]
        elif expected is None:
            assert {tuple(row) for row in result["undecided_candidate_subcategories"]} == {("a",), ("b",), ("c",)}


def main():
    exact_decision_failure_controls()
    factorization_stream_controls()
    characterization_encoding_controls()
    # Resource stops leave a scientific obligation unresolved, even when a
    # historical campaign requests a bounded proposer before exact fallback.
    with open(os.path.join(_HERE, "campaigns", "c4_nocat_v2.json")) as handle:
        policy = json.load(handle)["execution"]["resource_policy"]
    assert policy["resource_exit"] == "UNRESOLVED"
    assert all(policy[key] is False for key in (
        "time_is_hard_constraint", "memory_is_hard_constraint"))
    assert all(policy[key] is True for key in (
        "retry_may_raise_or_disable_limits", "closure_requires_zero_resource_exits",
        "algorithmic_controls_are_proposer_only", "exact_fallback_required_after_miss"))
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

    # A missing exact proof stays operationally unresolved all the way through
    # characterization; only an actual profile exclusion is NOT_APPLICABLE.
    modular_spec = META.canonical_spec(_fixture("semion"))
    assert CH.characterize(META.canonical_spec(_fixture("rep_z2")))["outcome"] == CH.NOT_APPLICABLE
    _assert_raises(MOD.IndependentProductModularProjectionRejected,
                   lambda: CH.characterize(META.canonical_spec(_fixture("fibonacci_bad_R"))))
    with open(os.path.join(_HERE, "fixtures", "scalar_refinement_z3_parent.spec.json")) as handle:
        nonselfdual = CH.characterize(json.load(handle))
    assert nonselfdual["outcome"] == CH.CHARACTERIZED
    assert nonselfdual["type_flags"]["self_dual"] is False
    assert nonselfdual["relations"]["twist_galois_signature"]["conductor"] == 3
    original_modular_zero = MOD._zero_status
    for status in ("unknown", "nonzero"):
        def controlled_zero(value, label):
            if label == "pseudo-unitarity dimension equality":
                with patch.object(MOD.NF, "zero_status", return_value=status):
                    return original_modular_zero(value, label)
            return original_modular_zero(value, label)

        with patch.object(MOD, "_zero_status", side_effect=controlled_zero):
            error = (MOD.IndependentProductModularProjectionOperationalUnavailable
                     if status == "unknown" else MOD.IndependentProductModularProjectionInapplicable)
            _assert_raises(error, lambda: MOD.project(modular_spec))
            if status == "unknown":
                _assert_raises(error, lambda: CH.characterize(modular_spec))
            else:
                assert CH.characterize(modular_spec)["outcome"] == CH.NOT_APPLICABLE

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
    assert [int(sympy.ilcm(*NF.root_of_unity_orders_in_field_degree(degree)))
            for degree in (1, 2, 4)] == [2, 12, 120]
    assert NF.root_of_unity_data(sympy.exp(2 * sympy.pi * sympy.I / 841))[2] == 841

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
    from autotqft.search.rings import based_ring_spec_from_l0_leaf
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
        _assert_raises(MOD.IndependentProductModularProjectionOperationalUnavailable,
                       lambda: MOD.project(modular_spec))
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

    # Ordinary consumers use the shared three-valued exact decision, not a
    # second Boolean conversion or a numerical fallback.
    assert NF.zero_status(0.1) == "unknown"

    print("completeness semantic-boundary regressions: PASS")


if __name__ == "__main__":
    main()
