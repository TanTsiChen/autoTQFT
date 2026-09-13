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
from autotqft.backends import exact_algebraic as NF

PROFILE = "FusionCategoryProfile@v1-draft"
CHECKER = "prototype-pentagon-checker@v0"

PROVED = "PROVED"
DISPROVED = "DISPROVED"
INPUT_INVALID = "INPUT_INVALID"
INPUT_INCOMPLETE = "INPUT_INCOMPLETE"
UNSUPPORTED = "UNSUPPORTED"
UNRESOLVED = "UNRESOLVED"

_SYMS = {"GoldenRatio": sympy.GoldenRatio}


def as_fusion_spec(spec):
    """Return a presentation envelope for an N+F fusion-category table.

    Adding F-symbols changes the scientific contract of a based-ring
    presentation.  Candidate generators must make that transition explicit
    instead of leaving a based-ring schema label on a richer object.
    """
    out = dict(spec)
    out["schema_version"] = "FusionCategoryPresentationSpec@v1-draft"
    out["convention_version"] = "autotqft-fusioncat-conventions@v0-draft"
    return out


def _res(outcome, predicate, detail):
    return {"outcome": outcome, "profile": PROFILE, "checker": CHECKER,
            "predicate": predicate, "detail": detail}


def _singular_over_K(rows, K):
    """Is the square matrix `rows` (K-domain entries) singular? Exact Gaussian
    elimination; K is a field so every nonzero pivot inverts."""
    n = len(rows)
    rows = [list(r) for r in rows]
    for col in range(n):
        piv = next((r for r in range(col, n) if rows[r][col] != K.zero), None)
        if piv is None:
            return True
        rows[col], rows[piv] = rows[piv], rows[col]
        inv = K.one / rows[col][col]
        for r in range(col + 1, n):
            fac = rows[r][col] * inv
            if fac != K.zero:
                rows[r] = [rows[r][cc] - fac * rows[col][cc] for cc in range(n)]
    return False


def _noninvertible_F(labels, unit, Nc, FK, K):
    """The associator of a fusion category is an ISOMORPHISM, so every F-matrix
    [F^{abc}_d]_{ef} (a,b,c non-unit) must be invertible -- a necessary condition the
    pentagon equations alone do not force (degenerate pentagon solutions exist on lower
    strata). Returns the first (a,b,c,d) whose F-block is non-square or singular (an
    exact test over K), or None if all associator blocks are invertible."""
    non = [x for x in labels if x != unit]
    for a in non:
        for b in non:
            for c in non:
                for d in labels:
                    es = [e for e in labels if Nc(a, b, e) and Nc(e, c, d)]
                    fs = [f for f in labels if Nc(b, c, f) and Nc(a, f, d)]
                    if not es:
                        continue
                    if len(es) != len(fs):
                        return (a, b, c, d)                # non-square: cannot be an iso
                    if _singular_over_K([[FK(a, b, c, d, e, f) for f in fs] for e in es], K):
                        return (a, b, c, d)
    return None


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
    if spec["schema_version"] not in (
            "FusionCategoryPresentationSpec@v1-draft",
            "BraidedFusionCategoryPresentationSpec@v1-draft"):
        return _res(
            INPUT_INVALID, "version",
            "fusion-category checking requires the registered fusion or braided "
            "presentation schema")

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
    if not isinstance(spec["f_symbols"], dict):
        return _res(INPUT_INVALID, "f_symbols", "f_symbols must be an object")
    Ftab = {}
    for key, v in spec["f_symbols"].items():
        if not isinstance(key, str):
            return _res(INPUT_INVALID, "f_symbols", "every F-symbol key must be a string")
        if isinstance(v, bool) or not isinstance(v, (str, int)):
            return _res(
                INPUT_INVALID, "f_symbols",
                "F-symbol %s must be an exact expression string or integer" % key)
        parts = key.split("|")
        if len(parts) != 6 or any(p not in labels for p in parts):
            return _res(INPUT_INVALID, "f_symbols",
                        "bad F-symbol key %r (want a|b|c|d|e|f over basis)" % key)
        try:
            value = _val(v)
        except Exception as exc:                       # noqa: BLE001
            return _res(INPUT_INVALID, "f_symbols", "unparseable value %r: %s" % (v, exc))
        if getattr(value, "free_symbols", set()):
            return _res(INPUT_INVALID, "f_symbols",
                        "F-symbol %s contains free symbol(s); a concrete exact algebraic "
                        "value is required" % key)
        if value.atoms(sympy.Float):
            return _res(INPUT_INVALID, "f_symbols",
                        "F-symbol %s contains floating-point data; use an exact algebraic "
                        "expression instead" % key)
        Ftab[tuple(parts)] = value

    def allowed(a, b, c, d, e, f):
        return Nc(a, b, e) and Nc(e, c, d) and Nc(b, c, f) and Nc(a, f, d)

    # The compact presentation may omit unit-leg and fusion-forbidden entries because
    # their values are fixed by convention. If it supplies one redundantly, however,
    # it must agree exactly with that convention. Silently ignoring a contradictory
    # entry would certify a different table from the table the input actually states.
    for key, value in Ftab.items():
        a, b, c, d, e, f = key
        expected = None
        if not allowed(a, b, c, d, e, f):
            expected = sympy.Integer(0)
        elif a == unit:
            expected = sympy.Integer(1) if (e == b and f == d) else sympy.Integer(0)
        elif b == unit:
            expected = sympy.Integer(1) if (e == a and f == c) else sympy.Integer(0)
        elif c == unit:
            expected = sympy.Integer(1) if (e == d and f == b) else sympy.Integer(0)
        if expected is None:                            # a genuine all-nonunit datum
            continue
        status = NF.zero_status(value - expected)
        rendered = "|".join(key)
        if status == "unknown":
            return _res(UNRESOLVED, "f_symbols",
                        "could not decide exactly whether redundant F-symbol %s agrees "
                        "with its canonical value %s" % (rendered, expected))
        if status == "nonzero":
            return _res(INPUT_INVALID, "f_symbols",
                        "redundant F-symbol %s contradicts its canonical value %s"
                        % (rendered, expected))

    # ---- coverage: every all-non-unit allowed F-channel must be provided ----
    # A missing key would silently default to 0 (an unspecified associator entry), so
    # PROVED would certify a table the input never fully gave. Require them all present.
    non = [x for x in labels if x != unit]
    missing = next(((a, b, c, d, e, f) for a in non for b in non for c in non
                    for d in labels for e in labels for f in labels
                    if allowed(a, b, c, d, e, f) and (a, b, c, d, e, f) not in Ftab), None)
    if missing is not None:
        return _res(INPUT_INCOMPLETE, "f_symbols",
                    "missing F-symbol for the allowed channel %s|%s|%s|%s|%s|%s (it would "
                    "silently default to 0, an unspecified associator entry)" % missing)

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
    try:
        K = NF.Field(list(Ftab.values()))
        # Match the hexagon owner: coerce each structurally identical atom once
        # in this field, while preserving every original F occurrence below.
        atoms = {v: K(v) for v in dict.fromkeys(Ftab.values())}
        FtabK = {key: atoms[v] for key, v in Ftab.items()}
    except (NF.FieldConstructionError, ValueError, TypeError) as exc:
        return _res(UNRESOLVED, "number_field",
                    "could not construct/coerce into one exact F-symbol field: %s" % exc)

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

    # ---- rigidity / duality-bubble nondegeneracy ----
    # Pentagon and invertibility of the full associator blocks do not by
    # themselves make the reconstructed semisimple monoidal category rigid.
    # Under this skeletal convention, the simple dual selected by the based
    # ring is realised iff [F^{a,a*,a}_a]_{1,1} is nonzero.
    dual = spec["dual"]
    for a in non:
        if FK(a, dual[a], a, a, unit, unit) == K.zero:
            return _res(DISPROVED, "rigidity",
                        "F-bubble [F^{%s,%s,%s}_%s]_{1,1}=0; the supplied "
                        "pentagon solution is not a rigid fusion-category "
                        "presentation" % (a, dual[a], a, a))

    # ---- pentagon ----
    # A source/target basis path requires N(a,b,f), N(f,c,g), N(g,d,e),
    # N(c,d,l), N(b,l,k), N(a,k,e). Each missing factor makes both sides
    # identically zero by the already checked F support, not by a fitted value.
    # The intermediate path additionally requires N(b,c,h), N(a,h,g),
    # N(h,d,k); omitted summands are exactly zero. Keep label order so even
    # the first-failure coordinates and full symbolic residue are unchanged.
    for a in labels:
        for b in labels:
            for c in labels:
                for d in labels:
                    for e in labels:
                        for f in labels:
                            if not Nc(a, b, f):
                                continue
                            for g in labels:
                                if not Nc(g, d, e) or not Nc(f, c, g):
                                    continue
                                for k in labels:
                                    if not Nc(a, k, e):
                                        continue
                                    for l in labels:
                                        if not Nc(c, d, l) or not Nc(b, l, k):
                                            continue
                                        lhs = FK(f, c, d, e, g, l) * FK(a, b, l, e, f, k)
                                        rhs = K.zero
                                        for h in labels:
                                            if not (Nc(b, c, h) and Nc(a, h, g) and Nc(h, d, k)):
                                                continue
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

    # ---- associator invertibility (a fusion-category axiom beyond the pentagon) ----
    bad = _noninvertible_F(labels, unit, Nc, FK, K)
    if bad is not None:
        return _res(DISPROVED, "associator_invertible",
                    "the F-matrix [F^{%s%s%s}_%s] is singular: the associator is not an "
                    "isomorphism (a degenerate pentagon solution, not a fusion category)" % bad)

    return _res(PROVED, None,
                "all pentagon equations hold, every associator F-matrix is invertible, "
                "and every simple duality bubble is nonzero")
