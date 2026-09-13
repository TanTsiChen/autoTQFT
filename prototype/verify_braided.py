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
from autotqft.backends import exact_algebraic as NF

PROFILE = "BraidedFusionCategoryProfile@v1-draft"
CHECKER = "prototype-hexagon-checker@v0"

PROVED = "PROVED"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"
UNRESOLVED = "UNRESOLVED"


def as_braided_spec(spec):
    """Return a presentation envelope for an N+F+R braided-category table."""
    out = dict(spec)
    out["schema_version"] = "BraidedFusionCategoryPresentationSpec@v1-draft"
    out["convention_version"] = "autotqft-braided-conventions@v0-draft"
    return out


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
    if spec["schema_version"] != "BraidedFusionCategoryPresentationSpec@v1-draft":
        return _res(
            INPUT_INVALID, "version",
            "braided checking requires the registered braided presentation schema")

    labels, unit, Nc, F = _fusion_and_F(spec)

    # A braiding c_{a,b}: a⊗b -> b⊗a requires the fusion multiplicities to
    # agree channel by channel. Do not rely on the hexagon equations to expose
    # a non-commutative Grothendieck ring indirectly.
    for a in labels:
        for b in labels:
            for c in labels:
                if Nc(a, b, c) != Nc(b, a, c):
                    return _res(DISPROVED, "braided_commutativity",
                                "N[%s,%s,%s]=%d != N[%s,%s,%s]=%d; a braiding "
                                "cannot exist" % (a, b, c, Nc(a, b, c),
                                                  b, a, c, Nc(b, a, c)))

    # ---- R-symbols ----
    if "r_symbols" not in spec:
        return _res(INPUT_INCOMPLETE, "r_symbols", "missing required field: r_symbols")
    if not isinstance(spec["r_symbols"], dict):
        return _res(INPUT_INVALID, "r_symbols", "r_symbols must be an object")
    Rtab = {}
    for key, v in spec["r_symbols"].items():
        if not isinstance(key, str):
            return _res(INPUT_INVALID, "r_symbols", "every R-symbol key must be a string")
        if isinstance(v, bool) or not isinstance(v, (str, int)):
            return _res(
                INPUT_INVALID, "r_symbols",
                "R-symbol %s must be an exact expression string or integer" % key)
        parts = key.split("|")
        if len(parts) != 3 or any(p not in labels for p in parts):
            return _res(INPUT_INVALID, "r_symbols", "bad R-symbol key %r (want a|b|c)" % key)
        try:
            value = FC._val(v)
        except Exception as exc:                       # noqa: BLE001
            return _res(INPUT_INVALID, "r_symbols", "unparseable value %r: %s" % (v, exc))
        if getattr(value, "free_symbols", set()):
            return _res(INPUT_INVALID, "r_symbols",
                        "R-symbol %s contains free symbol(s); a concrete exact algebraic "
                        "value is required" % key)
        if value.atoms(sympy.Float):
            return _res(INPUT_INVALID, "r_symbols",
                        "R-symbol %s contains floating-point data; use an exact algebraic "
                        "expression instead" % key)
        Rtab[tuple(parts)] = value

    # Unit-leg and fusion-forbidden entries are fixed (1 and 0 respectively) and
    # may be omitted. A redundant supplied entry is part of the stated table, so
    # require exact agreement instead of silently replacing it in the accessor.
    for key, value in Rtab.items():
        a, b, c = key
        expected = None
        if not Nc(a, b, c):
            expected = sympy.Integer(0)
        elif a == unit or b == unit:
            expected = sympy.Integer(1)
        if expected is None:
            continue
        status = NF.zero_status(value - expected)
        rendered = "|".join(key)
        if status == "unknown":
            return _res(UNRESOLVED, "r_symbols",
                        "could not decide exactly whether redundant R-symbol %s agrees "
                        "with its canonical value %s" % (rendered, expected))
        if status == "nonzero":
            return _res(INPUT_INVALID, "r_symbols",
                        "redundant R-symbol %s contradicts its canonical value %s"
                        % (rendered, expected))

    # ---- coverage + non-degeneracy: every all-non-unit allowed R-channel must be
    # provided (a missing key would silently default to 0) and nonzero (a braiding
    # eigenvalue is invertible), else PROVED would certify an under-specified braiding.
    non = [x for x in labels if x != unit]
    for a in non:
        for b in non:
            for c in labels:
                if not Nc(a, b, c):
                    continue
                if (a, b, c) not in Rtab:
                    return _res(INPUT_INCOMPLETE, "r_symbols",
                                "missing R-symbol for the allowed channel %s|%s|%s (it would "
                                "silently default to 0)" % (a, b, c))
                nondegenerate = NF.zero_status(Rtab[(a, b, c)])
                if nondegenerate == "unknown":
                    return _res(UNRESOLVED, "braiding_nondegenerate",
                                "could not decide exactly whether R^{%s%s}_%s is zero; "
                                "invertibility is required before the hexagon check"
                                % (a, b, c))
                if nondegenerate == "zero":
                    return _res(DISPROVED, "braiding_nondegenerate",
                                "R^{%s%s}_%s = 0: a degenerate (non-invertible) braiding "
                                "eigenvalue, not a braiding" % (a, b, c))

    def R(a, b, c):                                     # sympy, for the failure message
        if not Nc(a, b, c):
            return sympy.Integer(0)
        if a == unit or b == unit:
            return sympy.Integer(1)
        return Rtab.get((a, b, c), sympy.Integer(0))

    def Rinv(a, b, c):
        val = R(a, b, c)
        return sympy.Integer(0) if val == 0 else 1 / val

    # All hexagons share the same finite F/R alphabet. Construct its exact
    # field once, instead of a minimal polynomial for every residual. A
    # construction/coercion failure preserves the complete symbolic route;
    # it is neither a category rejection nor permission to skip equations.
    FK, RK, RIK = F, R, Rinv
    field = None
    zero = sympy.Integer(0)
    try:
        values = [zero, sympy.Integer(1),
                  *(FC._val(v) for v in spec["f_symbols"].values()), *Rtab.values()]
        proposed = NF.Field(values)
        atoms = {value: proposed(value) for value in dict.fromkeys(values)}
        inverses = {value: proposed.zero if atoms[value] == proposed.zero else proposed.one / atoms[value]
                    for value in dict.fromkeys([zero, sympy.Integer(1), *Rtab.values()])}
    except (NF.FieldConstructionError, ValueError, TypeError):
        pass
    else:
        field, zero = proposed, proposed.zero
        FK = lambda *args: atoms[F(*args)]
        RK = lambda *args: atoms[R(*args)]
        RIK = lambda *args: inverses[R(*args)]

    # ---- hexagon equations ----
    # Both sides carry the factor F(a,c,b,d,e,g), and the rhs the factors
    # F(c,a,b,d,e,f) / F(a,b,c,d,f,g), so N(e,b,d) and N(a,g,d) are necessary for a
    # non-trivial equation; pruning the rest removes only identically 0 = 0
    # equations. The surviving denominator and first-failure order are unchanged.
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        if not Nc(e, b, d):
                            continue
                        for g in labels:
                            if not Nc(a, g, d):
                                continue
                            F0 = FK(a, c, b, d, e, g)
                            lhs1 = RK(c, a, e) * F0 * RK(c, b, g)
                            lhs2 = RIK(a, c, e) * F0 * RIK(b, c, g)
                            rhs1 = rhs2 = zero
                            for f in labels:
                                fac = FK(c, a, b, d, e, f) * FK(a, b, c, d, f, g)
                                if fac == zero:
                                    continue
                                rhs1 += fac * RK(c, f, d)
                                rhs2 += fac * RIK(f, c, d)
                            for tag, lhs, rhs in (("hexR", lhs1, rhs1), ("hexRinv", lhs2, rhs2)):
                                if field is not None:
                                    if lhs == rhs:
                                        continue
                                    # Preserve the original symbolic first-failure
                                    # evidence, not a field-dependent rendering.
                                    braid = R if tag == "hexR" else Rinv
                                    left = (braid(c, a, e) * F(a, c, b, d, e, g) * braid(c, b, g)
                                            if tag == "hexR" else
                                            braid(a, c, e) * F(a, c, b, d, e, g) * braid(b, c, g))
                                    right = sum((F(c, a, b, d, e, f) * F(a, b, c, d, f, g) *
                                                 (braid(c, f, d) if tag == "hexR" else braid(f, c, d))
                                                 for f in labels), sympy.Integer(0))
                                    resid, status = sympy.expand(left - right), "nonzero"
                                else:
                                    resid = sympy.expand(lhs - rhs)
                                    status = NF.zero_status(resid)
                                if status == "zero":
                                    continue
                                where = ",".join([a, b, c, d, e, g])
                                if status == "unknown":     # exact test inconclusive -> never guess
                                    return _res(UNRESOLVED, tag,
                                                "(a,b,c,d,e,g)=(%s): hexagon residue could not be "
                                                "exactly decided zero or nonzero" % where)
                                return _res(DISPROVED, tag,
                                            "(a,b,c,d,e,g)=(%s): residue=%s"
                                            % (where, sympy.nsimplify(resid)))

    return _res(PROVED, None, "both hexagon equations hold in the given field")
