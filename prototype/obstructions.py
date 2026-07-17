"""Cheap obstructions to a braided/modular categorification (prototype).

Phase-1 cheap tier of the certificate cascade (ADR 0006): rigorous NECESSARY
conditions that rule out a braided (hence modular) categorification of a fusion
ring WITHOUT the expensive pentagon/hexagon solve. A failed condition is a cheap
non-existence certificate; passing every condition is NOT existence -- only the
absence of a cheap obstruction.

Each condition records its trust basis (the theorem it rests on), per ADR 0006 §3:
a structural condition we prove directly is more self-contained than one resting
on a cited theorem.

Outcomes:
  OBSTRUCTED           -- a necessary condition fails: no braided/modular
                          categorification exists (cheap certificate).
  NO_CHEAP_OBSTRUCTION -- every cheap condition passes (not a proof of existence).
  UNRESOLVED           -- a condition could not be decided within budget.
  INPUT_INVALID / INPUT_INCOMPLETE -- not a valid based ring.
"""
import sympy

import verify_based_ring as VBR
import numberfield as NF

PROFILE = "CheapObstructions@v0-draft"

OBSTRUCTED = "OBSTRUCTED"
NO_CHEAP_OBSTRUCTION = "NO_CHEAP_OBSTRUCTION"
UNRESOLVED = "UNRESOLVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"


def _res(outcome, detail, conditions):
    return {"outcome": outcome, "profile": PROFILE, "detail": detail,
            "conditions": conditions}


def _quantum_dims(labels, unit, Nc):
    """Frobenius-Perron dimensions: the positive common eigenvector of the fusion
    matrices, normalised d_unit = 1."""
    n = len(labels)
    Nsum = sympy.zeros(n, n)
    for a in labels:
        for j, b in enumerate(labels):
            for k, c in enumerate(labels):
                Nsum[j, k] += Nc(a, b, c)
    for _val, _mult, vecs in Nsum.eigenvects():
        for v in vecs:
            ent = [sympy.simplify(x) for x in v]
            if any(e.is_real is False for e in ent):     # the Perron eigenvector is real
                continue
            try:
                signs = [NF.exact_sign(e) for e in ent]  # exact sign, not a float threshold
            except (TypeError, ValueError):
                continue
            if 0 in signs:
                continue
            if all(s > 0 for s in signs) or all(s < 0 for s in signs):
                u = ent[labels.index(unit)]
                return {lab: sympy.simplify(ent[i] / u) for i, lab in enumerate(labels)}
    return None


def _minpoly(x, t):
    """minimal_polynomial(x) exactly; sympy.nsimplify only as a FALLBACK when the raw
    (already-exact) value defeats minimal_polynomial -- so an exact algebraic input is
    never silently replaced by a heuristic guess."""
    try:
        return sympy.minimal_polynomial(x, t)
    except (sympy.PolynomialError, NotImplementedError, ValueError, TypeError):
        return sympy.minimal_polynomial(sympy.nsimplify(x), t)


def _is_algebraic_integer(x):
    """True iff x is an algebraic integer (monic integer minimal polynomial)."""
    t = sympy.Symbol("t")
    cs = sympy.Poly(_minpoly(x, t), t).all_coeffs()
    return cs[0] == 1 and all(c.is_integer for c in cs)


def _is_d_number(x):
    """A totally-positive algebraic integer x is a d-number iff x / sigma(x) is an
    algebraic integer for every Galois conjugate sigma(x). FPdim(C) of a fusion
    category is a d-number (Etingof-Nikshych-Ostrik). Returns True/False/None."""
    try:
        t = sympy.Symbol("t")
        conj = sympy.Poly(_minpoly(x, t), t).all_roots()
        for r in conj:
            if not _is_algebraic_integer(sympy.simplify(x / r)):
                return False
        return True
    except Exception:                                  # noqa: BLE001
        return None


def check(spec):
    br = VBR.check(spec)
    if br["outcome"] in (VBR.INPUT_INVALID, VBR.INPUT_INCOMPLETE):
        return _res(br["outcome"], "not a valid based ring: " + br["detail"], [])
    if br["outcome"] == VBR.DISPROVED:
        return _res(INPUT_INVALID, "not a valid based ring: " + br["detail"], [])

    labels = spec["basis_labels"]
    unit = spec["unit_label"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    conditions = []

    # (1) commutative fusion -- structural, proved directly (self-contained).
    #     A braided category has a commutative Grothendieck ring: a⊗b ≅ b⊗a.
    witness = None
    for a in labels:
        for b in labels:
            for c in labels:
                if Nc(a, b, c) != Nc(b, a, c):
                    witness = "N[%s,%s,%s]=%d != N[%s,%s,%s]=%d" % (
                        a, b, c, Nc(a, b, c), b, a, c, Nc(b, a, c))
                    break
            if witness:
                break
    conditions.append({
        "name": "commutative_fusion",
        "passed": witness is None,
        "necessary_for": "braided/modular categorification",
        "trust_basis": "direct (braided => commutative Grothendieck ring)",
        "witness": witness,
    })

    # (2) FPdim(C) is a d-number -- number-theoretic, rests on ENO's theorem.
    d = _quantum_dims(labels, unit, Nc)
    if d is None:
        conditions.append({"name": "fpdim_is_d_number", "passed": None,
                           "necessary_for": "any categorification",
                           "trust_basis": "Etingof-Nikshych-Ostrik (FPdim is a d-number)",
                           "witness": "no positive Perron eigenvector"})
    else:
        FPdim = sympy.simplify(sum((d[a] ** 2 for a in labels), sympy.Integer(0)))
        dn = _is_d_number(FPdim)
        conditions.append({"name": "fpdim_is_d_number", "passed": dn,
                           "necessary_for": "any categorification",
                           "trust_basis": "Etingof-Nikshych-Ostrik (FPdim is a d-number)",
                           "witness": None if dn is not False else "FPdim=%s is not a d-number" % FPdim,
                           "fpdim": str(FPdim)})

    failed = [c for c in conditions if c["passed"] is False]
    if failed:
        return _res(OBSTRUCTED,
                    "no braided/modular categorification: " + failed[0]["name"] + " fails",
                    conditions)
    if any(c["passed"] is None for c in conditions):
        return _res(UNRESOLVED, "a cheap condition could not be decided", conditions)
    return _res(NO_CHEAP_OBSTRUCTION, "no cheap obstruction found (not a proof of existence)",
                conditions)
