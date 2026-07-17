"""Exact pentagon checker for a multiplicity-free fusion category (prototype).

Stage-2 verifier. Given a based-ring-consistent presentation plus its F-symbols
(exact algebraic numbers), it checks the pentagon equations exactly, in a chosen
number field, via sympy. It builds ON the based-ring checker: a based ring is a
necessary condition, so the fusion input is first run through
`verify_based_ring` and only then the pentagon.

F-symbol convention (multiplicity-free): `[F^{abc}_d]_{ef}` is the associator
matrix element for reassociating `(ab)c -> d` through `e in a*b` into
`a(bc) -> d` through `f in b*c`. F-symbols with a unit external leg take the
standard gauge value (a Kronecker delta), so a fixture only lists the all-nonunit
symbols. Missing or fusion-forbidden symbols are 0.

Pentagon (summed over h):
  [F^{fcd}_e]_{gl} [F^{abl}_e]_{fk}
     = sum_h [F^{abc}_g]_{fh} [F^{ahd}_e]_{gk} [F^{bcd}_k]_{hl}

Outcomes:
  PROVED / DISPROVED         -- exact scientific outcome
  INPUT_INVALID / INPUT_INCOMPLETE -- input failures, not refutations
  UNSUPPORTED                -- out of v1 scope (e.g. multiplicity N>1)
  UNRESOLVED                 -- an equation sympy could not exactly decide
"""
import sympy

import verify_based_ring as VBR
import numberfield as NF

PROFILE = "FusionCategoryProfile@v1-draft"
CHECKER = "prototype-pentagon-checker@v0"

PROVED = "PROVED"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"
UNRESOLVED = "UNRESOLVED"

_SYMS = {"GoldenRatio": sympy.GoldenRatio}


def _res(outcome, predicate, detail):
    return {"outcome": outcome, "profile": PROFILE, "checker": CHECKER,
            "predicate": predicate, "detail": detail}


def _val(s):
    return sympy.sympify(s, locals=_SYMS)


def check(spec):
    # ---- necessary condition: a valid based ring ----
    br = VBR.check(spec)
    if br["outcome"] in (VBR.INPUT_INVALID, VBR.INPUT_INCOMPLETE):
        return _res(br["outcome"], "based_ring:" + br["predicate"], br["detail"])
    if br["outcome"] == VBR.DISPROVED:
        return _res(DISPROVED, "based_ring:" + br["predicate"],
                    "fails the based-ring necessary condition: " + br["detail"])

    labels = spec["basis_labels"]
    unit = spec["unit_label"]

    # ---- multiplicity-free scope ----
    N = {}
    for e in spec["fusion_coefficients"]:
        N[(e["a"], e["b"], e["c"])] = e["n"]
        if e["n"] > 1:
            return _res(UNSUPPORTED, "multiplicity",
                        "N[%s,%s,%s]=%d; v1 pentagon is multiplicity-free"
                        % (e["a"], e["b"], e["c"], e["n"]))

    def Nc(a, b, c):
        return N.get((a, b, c), 0)

    # ---- F-symbols ----
    if "f_symbols" not in spec:
        return _res(INPUT_INCOMPLETE, "f_symbols", "missing required field: f_symbols")
    Ftab = {}
    for key, v in spec["f_symbols"].items():
        parts = key.split("|")
        if len(parts) != 6 or any(p not in labels for p in parts):
            return _res(INPUT_INVALID, "f_symbols",
                        "bad F-symbol key %r (want a|b|c|d|e|f over basis)" % key)
        try:
            Ftab[tuple(parts)] = _val(v)
        except Exception as exc:                       # noqa: BLE001
            return _res(INPUT_INVALID, "f_symbols", "unparseable value %r: %s" % (v, exc))

    def allowed(a, b, c, d, e, f):
        return Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)

    def F(a, b, c, d, e, f):                       # sympy, for the (rare) failure message
        if not allowed(a, b, c, d, e, f):
            return sympy.Integer(0)
        if a == unit:
            return sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        if b == unit:
            return sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        if c == unit:
            return sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        return Ftab.get((a, b, c, d, e, f), sympy.Integer(0))

    # Exact, fast domain arithmetic in the F-symbols' number field: `==` is a
    # coefficient-vector comparison, so the pentagon loop never builds a sympy
    # expression or calls minimal_polynomial per equation.
    K = NF.Field(list(Ftab.values()))
    FtabK = {key: K(v) for key, v in Ftab.items()}

    def FK(a, b, c, d, e, f):
        if not allowed(a, b, c, d, e, f):
            return K.zero
        if a == unit:
            return K.one if (e == b and f == d) else K.zero
        if b == unit:
            return K.one if (e == a and f == c) else K.zero
        if c == unit:
            return K.one if (e == d and f == b) else K.zero
        return FtabK.get((a, b, c, d, e, f), K.zero)

    # ---- pentagon ----
    # Both sides vanish unless N(a,b,f), N(g,d,e), N(a,k,e) and N(c,d,l) are all
    # nonzero -- each appears in an F-symbol on *both* sides -- so the (dominant)
    # trivial equations are pruned early; the survivors are decided exactly in K.
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        for f in labels:
                            if not Nc(a, b, f):
                                continue
                            for g in labels:
                                if not Nc(g, d, e):
                                    continue
                                for k in labels:
                                    if not Nc(a, k, e):
                                        continue
                                    for l in labels:
                                        if not Nc(c, d, l):
                                            continue
                                        lhs = FK(f, c, d, e, g, l) * FK(a, b, l, e, f, k)
                                        rhs = K.zero
                                        for h in labels:
                                            rhs = rhs + (FK(a, b, c, g, f, h)
                                                         * FK(a, h, d, e, g, k)
                                                         * FK(b, c, d, k, h, l))
                                        if lhs == rhs:
                                            continue
                                        diff = sympy.expand(
                                            F(f, c, d, e, g, l) * F(a, b, l, e, f, k)
                                            - sum((F(a, b, c, g, f, h) * F(a, h, d, e, g, k)
                                                   * F(b, c, d, k, h, l) for h in labels),
                                                  sympy.Integer(0)))
                                        where = ",".join([a, b, c, d, e, f, g, k, l])
                                        return _res(DISPROVED, "pentagon",
                                                    "(a,b,c,d,e,f,g,k,l)=(%s): residue=%s"
                                                    % (where, sympy.nsimplify(diff)))

    return _res(PROVED, None, "all pentagon equations hold in the given field")
