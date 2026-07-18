"""Feed the DB's NUMERIC categorical data (F/R symbols) to our EXACT verifier by recognising each
high-precision float as its exact algebraic value first -- the "verify given F/R" path.

Rationale (ADR 0010 D2 + the reordered P2 plan): most KNOWN objects come WITH their F/R symbols
(AnyonWiki's `NumericCategories/` gives the pentagon/hexagon solutions numerically for 62 rings).
VERIFYING a given (N,F,R) -- plug the symbols into the pentagon/hexagon/modular checkers -- is a
polynomial evaluation, vastly cheaper than SOLVING them from N, so it is the workhorse that reaches
past the solver's rank frontier.  The one bridge needed is numeric -> exact: the DB prints ~60-digit
floats; we recover the exact algebraic number (rational / radical / root of unity / magnitude x
root-of-unity) by integer-relation (PSLQ via mpmath.findpoly) with a numeric confirmation, and hand
the EXACT symbols to the verifier, which infers the number field from the values themselves
(`verify_fusion_category` does `K = NF.Field(F-values)`).  A value we cannot cleanly recognise is
flagged, never rounded into a fake exact value.

Format (`data/NumericCategories/FR_*/`):
  FR_*_structconst.txt   rows `a b c` (1-indexed) = the nonzero fusion coefficients N^c_{ab}
  cat_<i>_<j>_<k>/<i>_<j>_<k>_pentsol.txt   rows `a b c d e f  Re  Im` = [F^{abc}_d]_{ef}
                        _hexsol.txt          rows `a b c  Re  Im`       = R^{ab}_c
"""
import glob
import os

import mpmath
import sympy

mpmath.mp.dps = 50
_X = sympy.Symbol("_rec_x")


def recognize(re_s, im_s, maxdeg=8, tol=None):
    """Exact algebraic value of the complex number (re_s, im_s) given as high-precision strings, or
    None if it is not a clean small-degree algebraic number.  Prefers radical / root-of-unity forms
    (which the verifier's `NF.Field` primitive-element construction handles), CRootOf as last resort."""
    tol = tol or mpmath.mpf(10) ** -22
    re, im = mpmath.mpf(re_s), mpmath.mpf(im_s)
    z = mpmath.mpc(re, im)
    from fractions import Fraction

    def _match(expr):
        try:
            return abs(complex(sympy.N(expr, 30)) - complex(z)) < 1e-12
        except (TypeError, ValueError):
            return False

    if abs(z) < tol:
        return sympy.Integer(0)

    def _roots_of(reval, deg):
        """The exact roots of the minimal integer polynomial of the real value `reval` (radicals for
        degree <= 4, else CRootOf), as sympy expressions."""
        p = mpmath.findpoly(reval, deg, maxcoeff=10 ** 7, tol=tol)
        if not p:
            return None
        poly = sum(int(c) * _X ** (len(p) - 1 - i) for i, c in enumerate(p))
        pol = sympy.Poly(poly, _X)
        if pol.degree() <= 4:
            rts = list(sympy.roots(pol).keys()) or pol.all_roots()
        else:
            rts = pol.all_roots()
        return rts

    # (a) real algebraic
    if abs(im) < tol:
        for n in range(1, maxdeg + 1):
            rts = _roots_of(re, n)
            if rts:
                best = min(rts, key=lambda r: abs(complex(sympy.N(r, 30)) - float(re)))
                if _match(best):
                    return sympy.nsimplify(best) if best.is_number else best

    # (b) root of unity: |z| = 1, phase a small rational
    if abs(abs(z) - 1) < tol:
        fr = Fraction(float(mpmath.arg(z) / (2 * mpmath.pi))).limit_denominator(2520)
        cand = sympy.exp(2 * sympy.I * sympy.pi * sympy.Rational(fr.numerator, fr.denominator))
        if _match(cand):
            return cand

    # (c) general: (real-algebraic magnitude) x (root-of-unity phase)
    fr = Fraction(float(mpmath.arg(z) / (2 * mpmath.pi))).limit_denominator(2520)
    for n in range(1, maxdeg + 1):
        rts = _roots_of(abs(z), n)
        if rts:
            mag = min(rts, key=lambda r: abs(complex(sympy.N(r, 30)) - float(abs(z))))
            cand = mag * sympy.exp(2 * sympy.I * sympy.pi * sympy.Rational(fr.numerator, fr.denominator))
            if _match(cand):
                return cand
    return None


def _rows(path):
    with open(path) as fh:
        return [ln.split() for ln in fh if ln.strip()]


def parse_category(ring_dir, cat_dir):
    """Build a verifier spec (labels, dual, N, F, R) from one NumericCategories categorification,
    recognising every F/R value exactly.  Returns (spec, unrecognised) where `unrecognised` lists any
    symbol whose value could not be recognised (spec is still returned, missing those keys)."""
    rid = os.path.basename(ring_dir.rstrip("/"))
    sc = _rows(os.path.join(ring_dir, rid + "_structconst.txt"))
    labels = sorted({int(t) for row in sc for t in row[:3]})
    labstr = [str(a) for a in labels]
    N = {(int(a), int(b), int(c)): 1 for a, b, c in (row[:3] for row in sc)}
    dual = {}
    for a in labels:
        stars = [b for b in labels if N.get((a, b, 1), 0) == 1]
        dual[str(a)] = str(stars[0]) if len(stars) == 1 else str(a)

    cid = os.path.basename(cat_dir.rstrip("/")).replace("cat_", "")
    unrec = []
    fsyms = {}
    for row in _rows(os.path.join(cat_dir, cid + "_pentsol.txt")):
        if len(row) >= 8:
            val = recognize(row[6], row[7])
            key = "|".join(row[:6])
            if val is None:
                unrec.append("F[%s]" % key)
            else:
                fsyms[key] = str(val)
    rsyms = {}
    hpath = os.path.join(cat_dir, cid + "_hexsol.txt")
    if os.path.exists(hpath):
        for row in _rows(hpath):
            if len(row) >= 5:
                val = recognize(row[3], row[4])
                key = "|".join(row[:3])
                if val is None:
                    unrec.append("R[%s]" % key)
                else:
                    rsyms[key] = str(val)

    spec = {
        "schema_version": "BraidedFusionCategoryPresentationSpec@v1-draft",
        "convention_version": "autotqft-braided-conventions@v0-draft",
        "number_field": "inferred-from-values (AnyonWiki NumericCategories %s/%s)" % (rid, cid),
        "basis_labels": labstr, "unit_label": "1", "dual": dual,
        "fusion_coefficients": [{"a": str(a), "b": str(b), "c": str(c), "n": n}
                                for (a, b, c), n in sorted(N.items())],
        "f_symbols": fsyms, "r_symbols": rsyms,
    }
    return spec, unrec


if __name__ == "__main__":
    import sys
    import verify_fusion_category as FC
    import verify_braided as BRD
    import verify_modular as MOD

    root = os.environ.get("ANYONWIKI_DIR")
    nc = os.path.join(root, "data", "NumericCategories") if root else None
    if not nc or not os.path.isdir(nc):
        print("ANYONWIKI_DIR/data/NumericCategories not found (local third-party input).")
        raise SystemExit(0)
    ring = sys.argv[1] if len(sys.argv) > 1 else "FR_2_1_0_2"       # Fibonacci by default
    rdir = os.path.join(nc, ring)
    cats = sorted(glob.glob(os.path.join(rdir, "cat_*")))
    print("Verifying DB-given F/R (NumericCategories) for %s: %d categorification(s)" % (ring, len(cats)))
    for cdir in cats:
        spec, unrec = parse_category(rdir, cdir)
        if unrec:
            print("  %-10s UNRECOGNISED %s" % (os.path.basename(cdir), unrec[:3]))
            continue
        fc = FC.check(spec)["outcome"]
        br = BRD.check(spec)["outcome"] if fc == "PROVED" else "-"
        md = MOD.check(spec) if br == "PROVED" else None
        c = ""
        if md and md["outcome"] == "PROVED":
            c = "  c_gauss=%s" % md["data"]["central_charge_gauss"]
        print("  %-10s pentagon=%s hexagon=%s modular=%s%s"
              % (os.path.basename(cdir), fc, br, md["outcome"] if md else "-", c))


def recognize_minpoly_hp(re_s, im_s, maxdeg=8, dps=70):
    """High-precision recognition to a (minimal polynomial, value) pair -- the Julia bridge form.

    The DB gives ~63-digit values; the loose `recognize` (tol 1e-22, double-precision confirm)
    accepts a FIT integer polynomial (large height) whose exact root violates the axioms by ~1e-30.
    Here findpoly runs at the FULL precision with a TIGHT tolerance, so only the TRUE minimal
    polynomial (small height) fits.  Returns {"rat":[p,q]} for a rational, {"coeffs":[ascending ints],
    "re":float, "im":0.0} for a real algebraic, or None (complex / unrecognised -> honest skip)."""
    old = mpmath.mp.dps
    mpmath.mp.dps = dps
    try:
        re, im = mpmath.mpf(re_s), mpmath.mpf(im_s)
        z = mpmath.mpc(re, im)
        tol = mpmath.mpf(10) ** -50   # matched to ~63-digit DB precision
        if abs(z) < tol:
            return {"rat": [0, 1]}                        # exact zero
        is_real = abs(im) < tol
        # integer relation among the powers 1, z, ..., z^deg. A complex algebraic number has a REAL
        # integer minimal polynomial, i.e. sum c_k z^k = 0 needs Re AND Im to vanish together; feeding
        # PSLQ the weighted x_k = Re(z^k) + M*Im(z^k) (M huge) forces both. Reduces to plain real PSLQ
        # when Im = 0, so this one path recognises real AND complex values at full precision.
        M = mpmath.mpf(10) ** 30
        for deg in range(1, maxdeg + 1):
            powers = [z ** k for k in range(deg + 1)]
            xs = [p.real + M * p.imag for p in powers]
            if any(abs(x) < mpmath.mpf(10) ** -55 for x in xs):
                continue                                  # a (near-)zero coordinate breaks PSLQ
            try:
                c = mpmath.pslq(xs, maxcoeff=10 ** 12, maxsteps=10 ** 5, tol=mpmath.mpf(10) ** -40)
            except (ValueError, ZeroDivisionError):
                continue
            if not c or not any(c):
                continue
            resid = abs(sum(mpmath.mpf(c[k]) * powers[k] for k in range(len(c))))
            if resid >= tol:
                continue
            asc = [int(x) for x in c]                     # ascending integer minpoly
            while len(asc) > 1 and asc[-1] == 0:
                asc = asc[:-1]
            if len(asc) == 2 and is_real:                 # a1*x + a0 = 0  ->  x = -a0/a1 rational
                return {"rat": [-asc[0], asc[1]]}
            return {"coeffs": asc, "re": float(re), "im": (0.0 if is_real else float(im))}
        return None
    finally:
        mpmath.mp.dps = old
