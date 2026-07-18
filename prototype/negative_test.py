"""Negative / rejection testing of the verifier (dimension 4): systematically PERTURB known-good
objects so a defining equation is broken, and assert the verifier REJECTS (never PROVED).  A
perturbation that sneaks through as PROVED is a false-negative -- a hole in a checker -- which
positive fixtures can never reveal.

Perturbations (each breaks one axiom at one symbol; scaling by 2 is a non-phase change that cannot
be a gauge/relabelling and reliably violates the polynomial constraints):
  F-symbol x2  -> verify_fusion_category must DISPROVE (pentagon broken)
  R-symbol x2  -> verify_braided must DISPROVE          (hexagon broken)
  N-coeff  +1  -> verify_based_ring must DISPROVE        (associativity / Frobenius broken)

We accept any non-PROVED verdict (DISPROVED / INPUT_*) as a correct rejection; only a PROVED on a
broken input is a finding.  (Scaling by 2 is chosen precisely because a phase change could land on
another valid solution -- a magnitude change breaks the equations outright.)
"""
import copy
import json
import os

import sympy

import verify_based_ring as BR
import verify_fusion_category as FC
import verify_braided as BRD

_HERE = os.path.dirname(os.path.abspath(__file__))
GOOD = ["semion", "fibonacci", "ising", "toric_code"]


def _load(name):
    with open(os.path.join(_HERE, "fixtures", "braided", name + ".json")) as fh:
        return json.load(fh)


def _x2(v):
    return str(sympy.simplify(2 * sympy.sympify(v)))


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


_LEVEL = {"based_ring": BR, "fusion_category": FC, "braided": BRD}


def _is_associative(spec):
    """Independent associativity check on the (possibly perturbed) fusion tensor -- so an N-
    perturbation that happens to land on ANOTHER valid fusion ring (e.g. tau^2=1+2tau) is not
    mistaken for a checker hole."""
    labels = spec["basis_labels"]
    N = {}
    for fc in spec["fusion_coefficients"]:
        N[(fc["a"], fc["b"], fc["c"])] = fc["n"]

    def Nc(a, b, c):
        return N.get((a, b, c), 0)
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    lhs = sum(Nc(a, b, e) * Nc(e, c, d) for e in labels)
                    rhs = sum(Nc(b, c, e) * Nc(a, e, d) for e in labels)
                    if lhs != rhs:
                        return False
    return True


def test_object(name):
    spec = _load(name)
    results = []
    for label, level, broken in perturbations(spec):
        out = _LEVEL[level].check(broken)["outcome"]
        # an N-perturbation that stays associative is a VALID alternative ring, not a broken input;
        # PROVED there is correct, not a hole.
        valid_alt = level == "based_ring" and out == "PROVED" and _is_associative(broken)
        rejected = out != "PROVED"
        results.append({"perturbation": label, "level": level, "outcome": out,
                        "rejected": rejected, "valid_alternative": valid_alt})
    sneak = [r for r in results if not r["rejected"] and not r["valid_alternative"]]
    valid_alts = [r for r in results if r["valid_alternative"]]
    return {"object": name, "n": len(results), "n_rejected": sum(r["rejected"] for r in results),
            "valid_alternatives": valid_alts, "sneak_through": sneak, "results": results}


if __name__ == "__main__":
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
    out = os.path.join(_HERE, "fixtures", "negative_report.json")
    with open(out, "w") as fh:
        json.dump({"schema": "NegativeReport@v0", "reports": reports}, fh, indent=2)
    print("\n%s (%d perturbations, %d correctly rejected, %d sneak-through)"
          % ("ALL BROKEN INPUTS REJECTED" if not sneaks else "SNEAK-THROUGHS PRESENT (checker holes)",
             total, total_rej, len(sneaks)))
