"""Negative / rejection testing of the verifier (dimension 4): systematically PERTURB known-good
objects so a defining equation is broken, and assert the verifier REJECTS (never PROVED).  A
perturbation that sneaks through as PROVED is a false acceptance -- a hole in a checker -- which
positive fixtures can never reveal.

Perturbations (each breaks one axiom at one symbol; scaling by 2 is a non-phase change that cannot
be a gauge/relabelling and reliably violates the polynomial constraints):
  F-symbol x2  -> verify_fusion_category must DISPROVE (pentagon broken)
  R-symbol x2  -> check_braided must DISPROVE          (hexagon broken)
  N-coeff  +1  -> verify_based_ring must DISPROVE        (associativity / Frobenius broken)

We accept any non-PROVED verdict (DISPROVED / INPUT_*) as a correct rejection; only a PROVED on a
broken input is a finding.  (Scaling by 2 is chosen precisely because a phase change could land on
another valid solution -- a magnitude change breaks the equations outright.)
"""
import argparse
import copy
import json
import os
from itertools import permutations, product

import sympy

from autotqft.verification import based_ring as BR
from autotqft.verification import independent_based_ring as INDEPENDENT_N
from autotqft.verification import scalar as FC

_HERE = os.path.dirname(os.path.abspath(__file__))
GOOD = ["semion", "fibonacci", "ising", "toric_code"]


def _load(name):
    with open(os.path.join(_HERE, "fixtures", "braided", name + ".json")) as fh:
        return json.load(fh)


def _x2(v):
    return str(sympy.simplify(2 * sympy.sympify(v)))


def _support_controls(spec):
    """Omitted hexagons are formal zero polynomials, not numerical cancellations."""
    labels, _unit, Nc, _F = FC.fusion_data(spec)
    for order in (labels, list(reversed(labels))):
        products, right_inputs = FC._fusion_supports(order, Nc)
        for a, b in product(order, repeat=2):
            assert products[a, b] == tuple(c for c in order if Nc(a, b, c))
            assert right_inputs[a, b] == tuple(c for c in order if Nc(a, c, b))
    def support(a, b, c, d, e, f):
        return Nc(a,b,e) and Nc(e,c,d) and Nc(b,c,f) and Nc(a,f,d)
    assert all(Nc(a,b,c) == Nc(b,a,c) for a,b,c in product(labels, repeat=3))
    for a,b,c,d,e,g in product(labels, repeat=6):
        if not (Nc(e,b,d) and Nc(a,g,d)) or (Nc(c,a,e) and Nc(c,b,g)):
            continue
        # The same support applies to both R and inverse-R orientations.
        assert not (Nc(c,a,e) and support(a,c,b,d,e,g) and Nc(c,b,g))
        assert all(not (support(c,a,b,d,e,f) and support(a,b,c,d,f,g)
                        and Nc(c,f,d)) for f in labels)


def perturbations(spec):
    """Yield (label, level, broken_spec): one broken variant per symbol/coefficient."""
    # F x2 -> pentagon
    for k in spec.get("f_symbols", {}):
        s = copy.deepcopy(spec)
        s["f_symbols"][k] = _x2(s["f_symbols"][k])
        yield ("F[%s]x2" % k, "fusion_category", s)
    # R x2 -> hexagon
    for k in spec.get("r_symbols", {}):
        s = copy.deepcopy(spec)
        s["r_symbols"][k] = _x2(s["r_symbols"][k])
        yield ("R[%s]x2" % k, "braided", s)
    # N + 1 -> associativity / Frobenius (pick vertices that already carry a fusion outcome)
    for idx, fc in enumerate(spec["fusion_coefficients"]):
        if fc["a"] == spec["unit_label"] or fc["b"] == spec["unit_label"]:
            continue                                    # unit rows are forced; perturbing = INPUT error
        s = copy.deepcopy(spec)
        s["fusion_coefficients"][idx] = dict(fc, n=fc["n"] + 1)
        yield ("N[%s,%s->%s]+1" % (fc["a"], fc["b"], fc["c"]), "based_ring", s)


def _is_based_ring(spec):
    """Check every based-ring axiom with the existing independent dense oracle."""
    labels = spec["basis_labels"]
    coefficients = {(row["a"], row["b"], row["c"]): row["n"]
                    for row in spec["fusion_coefficients"]}
    return INDEPENDENT_N.replay(labels, spec["unit_label"], [spec["dual"][a] for a in labels],
        [coefficients.get((a,b,c),0) for a in labels for b in labels for c in labels])["outcome"] == "PROVED"


def check_based_ring_replay():
    """Qualify the independent mathematics, not a second artifact protocol."""
    def compare(labels, unit, dual, coefficients):
        coordinates = (labels, unit, dual, coefficients)
        original = copy.deepcopy(coordinates)
        independent = INDEPENDENT_N.replay(*coordinates)
        spec = dict(schema_version="BasedRingPresentationSpec@v1",
            convention_version="autotqft-basedring-conventions@v0-draft",
            basis_labels=labels, unit_label=unit, dual=dict(zip(labels, dual)),
            fusion_coefficients=[dict(a=a, b=b, c=c, n=n)
                for (a,b,c),n in zip(product(labels, repeat=3), coefficients) if n])
        assert BR.check(spec)["outcome"] == independent["outcome"]
        assert coordinates == original
        return independent["outcome"]

    for coefficients in product(range(3), repeat=8):
        compare(["1", "x"], "1", ["1", "x"], list(coefficients))
    for multiplicity in (0, 1, 2 ** 100):
        assert compare(["1", "x"], "1", ["1", "x"],
                       [1, 0, 0, 1, 0, 1, 1, multiplicity]) == "PROVED"
    assert compare(["1", "x"], "1", ["x", "1"],
                   [1, 0, 0, 1, 0, 1, 1, 1]) == "DISPROVED"

    # Independent labels are not delimiter-encoded F/R keys.
    assert INDEPENDENT_N.replay(["unit|label"], "unit|label", ["unit|label"], [1])["outcome"] == "PROVED"
    # Noncommutative S3 multiplication, including a nonfirst unit and a
    # different basis order. The dense matrix oracle must keep handedness.
    group = list(permutations(range(3)))
    for elements in (group, list(reversed(group))):
        labels = ["g%d" % i for i in range(len(elements))]
        dual = [labels[elements.index(tuple(p.index(i) for i in range(3)))] for p in elements]
        coefficients = [int(tuple(p[q[i]] for i in range(3)) == r)
                        for p,q,r in product(elements, repeat=3)]
        assert compare(labels, labels[elements.index((0, 1, 2))], dual, coefficients) == "PROVED"

    valid = (["1", "x"], "1", ["1", "x"], [1, 0, 0, 1, 0, 1, 1, 1])
    for position, values in (
            (0, ([], ["1", "1"], ["1", ""], ["1", 2], ("1", "x"))),
            (1, ("outside",)), (2, (["1"], ["1", "outside"], ("1", "x"))),
            (3, ([1], tuple(valid[3]), [True] + valid[3][1:],
                 [-1] + valid[3][1:], [1.0] + valid[3][1:]))):
        for value in values:
            changed = list(valid)
            changed[position] = value
            try:
                INDEPENDENT_N.replay(*changed)
            except ValueError:
                pass
            else:
                raise AssertionError("incomplete/inexact N coordinates were admitted")
    print("Independent N: 6561 complete rank-two comparisons, large integers, "
          "explicit duals, noncommutative/relabelled rings and malformed-domain controls pass")


def test_object(name):
    spec = _load(name)
    _support_controls(spec)
    assert FC.check_braided(spec)["outcome"] == "PROVED"
    results = []
    for label, level, broken in perturbations(spec):
        check = {"based_ring": BR.check, "fusion_category": FC.check,
                 "braided": FC.check_braided}[level]
        out = check(broken)["outcome"]
        # an N-perturbation satisfying every based-ring axiom is a valid alternative;
        # PROVED there is correct, not a hole.
        valid_alt = level == "based_ring" and out == "PROVED" and _is_based_ring(broken)
        rejected = out != "PROVED"
        results.append({"perturbation": label, "level": level, "outcome": out,
                        "rejected": rejected, "valid_alternative": valid_alt})
    sneak = [r for r in results if not r["rejected"] and not r["valid_alternative"]]
    valid_alts = [r for r in results if r["valid_alternative"]]
    return {"object": name, "n": len(results), "n_rejected": sum(r["rejected"] for r in results),
            "valid_alternatives": valid_alts, "sneak_through": sneak, "results": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", help="Optional new diagnostic JSON file; never overwrite an existing report.")
    args = parser.parse_args(argv)
    check_based_ring_replay()
    reports = [test_object(n) for n in GOOD]
    print("Negative / rejection tests (break one equation, expect the verifier to REJECT):")
    total, total_rej, sneaks = 0, 0, []
    for r in reports:
        total += r["n"]; total_rej += r["n_rejected"]
        va = r.get("valid_alternatives", [])
        print("  %-11s %d/%d rejected%s" % (r["object"], r["n_rejected"], r["n"],
              ("  (+%d valid alternative ring(s), correctly PROVED: %s)"
               % (len(va), ", ".join(x["perturbation"] for x in va))) if va else ""))
        for s in r["sneak_through"]:
            sneaks.append((r["object"], s))
            print("     SNEAK-THROUGH (PROVED on broken input!): %s [%s]" % (s["perturbation"], s["level"]))
    if args.output:
        with open(args.output, "x", encoding="utf-8") as fh:
            json.dump({"schema": "NegativeReport@v0", "reports": reports}, fh, indent=2)
    print("\n%s (%d perturbations, %d correctly rejected, %d sneak-through)"
          % ("ALL BROKEN INPUTS REJECTED" if not sneaks else "SNEAK-THROUGHS PRESENT (checker holes)",
             total, total_rej, len(sneaks)))
    return 1 if sneaks else 0


if __name__ == "__main__":
    raise SystemExit(main())
