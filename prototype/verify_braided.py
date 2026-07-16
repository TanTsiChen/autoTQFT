"""Exact hexagon checker for a multiplicity-free braided fusion category (prototype).

Stage-3 verifier. Given a fusion category (checked by the pentagon verifier) plus
its R-symbols, check the two hexagon equations exactly. Builds ON the pentagon
checker: a fusion category is a necessary condition, run first.

R-symbol convention: `R[a|b|c]` = R^{ab}_c, the braiding eigenvalue of a over b in
the fusion channel c (c in a*b), a scalar (multiplicity-free). R with a unit leg
is 1. Missing/forbidden R is 0.

Hexagon (multiplicity-free), for all a,b,c,d and internal e,g (sum over f):
  R^{ca}_e [F^{acb}_d]_{eg} R^{cb}_g       = sum_f [F^{cab}_d]_{ef} R^{cf}_d      [F^{abc}_d]_{fg}
  (R^{ac}_e)^-1 [F^{acb}_d]_{eg} (R^{bc}_g)^-1 = sum_f [F^{cab}_d]_{ef} (R^{fc}_d)^-1 [F^{abc}_d]_{fg}
"""
import sympy

import verify_fusion_category as FC

PROFILE = "BraidedFusionCategoryProfile@v1-draft"
CHECKER = "prototype-hexagon-checker@v0"

PROVED = "PROVED"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"
UNRESOLVED = "UNRESOLVED"


def _res(outcome, predicate, detail):
    return {"outcome": outcome, "profile": PROFILE, "checker": CHECKER,
            "predicate": predicate, "detail": detail}


def _fusion_and_F(spec):
    """(labels, unit, Nc, F) for a spec already validated as a fusion category."""
    labels = spec["basis_labels"]
    unit = spec["unit_label"]
    N = {(e["a"], e["b"], e["c"]): e["n"] for e in spec["fusion_coefficients"]}

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    Ftab = {tuple(k.split("|")): FC._val(v) for k, v in spec["f_symbols"].items()}

    def allowed(a, b, c, d, e, f):
        return Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)

    def F(a, b, c, d, e, f):
        if not allowed(a, b, c, d, e, f):
            return sympy.Integer(0)
        if a == unit:
            return sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        if b == unit:
            return sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        if c == unit:
            return sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        return Ftab.get((a, b, c, d, e, f), sympy.Integer(0))

    return labels, unit, Nc, F


def check(spec):
    # ---- necessary condition: a valid fusion category (pentagon) ----
    fc = FC.check(spec)
    if fc["outcome"] in (FC.INPUT_INVALID, FC.INPUT_INCOMPLETE, FC.UNSUPPORTED):
        return _res(fc["outcome"], "fusion_category:%s" % fc["predicate"], fc["detail"])
    if fc["outcome"] == FC.DISPROVED:
        return _res(DISPROVED, "fusion_category:%s" % fc["predicate"],
                    "fails the fusion-category necessary condition: " + fc["detail"])
    if fc["outcome"] == FC.UNRESOLVED:
        return _res(UNRESOLVED, "fusion_category", fc["detail"])

    labels, unit, Nc, F = _fusion_and_F(spec)

    # ---- R-symbols ----
    if "r_symbols" not in spec:
        return _res(INPUT_INCOMPLETE, "r_symbols", "missing required field: r_symbols")
    Rtab = {}
    for key, v in spec["r_symbols"].items():
        parts = key.split("|")
        if len(parts) != 3 or any(p not in labels for p in parts):
            return _res(INPUT_INVALID, "r_symbols", "bad R-symbol key %r (want a|b|c)" % key)
        try:
            Rtab[tuple(parts)] = FC._val(v)
        except Exception as exc:                       # noqa: BLE001
            return _res(INPUT_INVALID, "r_symbols", "unparseable value %r: %s" % (v, exc))

    def R(a, b, c):
        if not Nc(a, b, c):
            return sympy.Integer(0)
        if a == unit or b == unit:
            return sympy.Integer(1)
        return Rtab.get((a, b, c), sympy.Integer(0))

    def Rinv(a, b, c):
        val = R(a, b, c)
        return sympy.Integer(0) if val == 0 else 1 / val

    # ---- hexagon equations ----
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        for g in labels:
                            lhs1 = R(c, a, e) * F(a, c, b, d, e, g) * R(c, b, g)
                            rhs1 = sum((F(c, a, b, d, e, f) * R(c, f, d) * F(a, b, c, d, f, g)
                                        for f in labels), sympy.Integer(0))
                            lhs2 = Rinv(a, c, e) * F(a, c, b, d, e, g) * Rinv(b, c, g)
                            rhs2 = sum((F(c, a, b, d, e, f) * Rinv(f, c, d) * F(a, b, c, d, f, g)
                                        for f in labels), sympy.Integer(0))
                            for tag, lhs, rhs in (("hexR", lhs1, rhs1), ("hexRinv", lhs2, rhs2)):
                                diff = sympy.expand(lhs - rhs)
                                if diff == 0:
                                    continue
                                # robust zero test: `.equals` combines high-precision
                                # numerics with symbolic reasoning, so it decides nested
                                # algebraic numbers (e.g. sqrt(GoldenRatio) with roots of
                                # unity) that `simplify` alone leaves unreduced.
                                verdict = diff.equals(0)
                                if verdict is True:
                                    continue
                                where = ",".join([a, b, c, d, e, g])
                                if verdict is None:
                                    return _res(UNRESOLVED, tag,
                                                "could not decide at (a,b,c,d,e,g)=(%s)" % where)
                                return _res(DISPROVED, tag,
                                            "(a,b,c,d,e,g)=(%s): residue=%s"
                                            % (where, sympy.nsimplify(diff)))

    return _res(PROVED, None, "both hexagon equations hold in the given field")
