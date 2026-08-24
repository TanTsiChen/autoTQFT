#!/usr/bin/env python3
"""Regression tests for completeness claims at legacy Python boundaries."""

import itertools
import json
import os
import copy

import sympy

import braid as B
import braid_completeness as BC
import characterize as CH
import completeness as C
import coverage_audit as CA
import discover as D
import gh_s_level as GH
import identity as ID
import numberfield as NF
import obstructions as OB
import oracle as OR
import verify_braided as BRD
import verify_fusion_category as FC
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


def main():
    assert C._completion_gaps(True, True, True) == []
    assert len(C._completion_gaps(False, True, True)) == 1
    assert len(C._completion_gaps(True, False, True)) == 1
    assert len(C._completion_gaps(True, True, False)) == 1

    assert BC._count_completion_gap(True) is None
    assert "not certified" in BC._count_completion_gap(False)

    assert D._enumeration_closed(
        {"outcome": "COMPLETE", "count_certified": True}, "COMPLETE", "NONE")
    assert not D._enumeration_closed(
        {"outcome": "COMPLETE", "count_certified": False}, "COMPLETE", "NONE")
    assert not D._enumeration_closed(
        {"outcome": "UNRESOLVED", "count_certified": True}, "COMPLETE", "NONE")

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

    # The former implementation silently stopped after 20,000 relabelings.  The
    # streaming exact iterator must continue beyond that historical boundary.
    invariant = [0.0] * 9
    prefix = list(itertools.islice(GH.matchings(invariant, invariant), 20001))
    assert len(prefix) == 20001
    assert len({tuple(p) for p in prefix}) == 20001
    assert not hasattr(GH, "MAX_MATCHINGS")

    # An undecidable exact nonzero test cannot establish braiding
    # invertibility. It is operationally unresolved, never silently treated as
    # nonzero.
    original_zero_status = BRD.NF.zero_status
    calls = [0]

    def first_unknown_then_exact(x):
        calls[0] += 1
        return "unknown" if calls[0] == 1 else original_zero_status(x)

    BRD.NF.zero_status = first_unknown_then_exact
    try:
        assert BRD.check(_fixture("semion"))["outcome"] == BRD.UNRESOLVED
    finally:
        BRD.NF.zero_status = original_zero_status

    # The legacy FP-dimensional modular oracle must fail closed when its
    # unitary-profile exact test is undecidable, and must classify a proved
    # profile failure rather than calling a valid braided object inconsistent.
    original_braided_check = MOD.BR.check
    original_mod_zero_status = MOD.NF.zero_status
    MOD.BR.check = lambda _spec: {"outcome": MOD.BR.PROVED}
    try:
        MOD.NF.zero_status = lambda _x: "unknown"
        assert MOD.check(_fixture("semion"))["outcome"] == MOD.UNRESOLVED
        MOD.NF.zero_status = lambda _x: "nonzero"
        assert MOD.check(_fixture("semion"))["outcome"] == MOD.NOT_UNITARY
    finally:
        MOD.BR.check = original_braided_check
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
    original_modular_braided_check = MOD.BR.check

    def fail_field(_generators):
        raise FC.NF.FieldConstructionError("forced field miss")

    FC.NF.Field = fail_field
    try:
        assert FC.check(_fixture("semion"))["outcome"] == FC.UNRESOLVED
        MOD.BR.check = lambda _spec: {"outcome": MOD.BR.PROVED}
        assert MOD.check(_fixture("semion"))["outcome"] == MOD.UNRESOLVED
    finally:
        FC.NF.Field = original_field
        MOD.BR.check = original_modular_braided_check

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
    assert BRD.check(bad_unit_r)["outcome"] == BRD.INPUT_INVALID
    bad_forbidden_r = copy.deepcopy(_fixture("semion"))
    bad_forbidden_r["r_symbols"]["s|s|s"] = "1"
    assert BRD.check(bad_forbidden_r)["outcome"] == BRD.INPUT_INVALID

    # Exact-table checkers reject symbolic placeholders and floating-point
    # approximations at the input boundary.
    symbolic_f = copy.deepcopy(_fixture("semion"))
    symbolic_f["f_symbols"]["s|s|s|s|1|1"] = "x"
    assert FC.check(symbolic_f)["outcome"] == FC.INPUT_INVALID
    floating_r = copy.deepcopy(_fixture("semion"))
    floating_r["r_symbols"]["s|s|1"] = 1.0
    assert BRD.check(floating_r)["outcome"] == BRD.INPUT_INVALID

    # A proposer cannot continue through an unresolved lower-rung certificate,
    # and an unresolved modular classifier must stay three-valued in a witness.
    original_braid_fc_check = B.FC.check
    B.FC.check = lambda _spec: {"outcome": B.FC.UNRESOLVED, "detail": "forced"}
    try:
        assert B.solve(_fixture("semion"))["outcome"] == B.UNRESOLVED
    finally:
        B.FC.check = original_braid_fc_check

    original_witness_mod_check = B.MOD.check
    B.MOD.check = lambda _spec: {
        "outcome": B.MOD.UNRESOLVED, "detail": "forced", "data": {}}
    try:
        witness = B._witness({}, _fixture("semion"))
        assert witness["modular"] is None
        assert witness["modular_outcome"] == B.MOD.UNRESOLVED
    finally:
        B.MOD.check = original_witness_mod_check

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
