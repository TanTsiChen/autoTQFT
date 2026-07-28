"""Propose exact algebraic F/R candidates from the DB's finite-precision data.

Rationale (ADR 0010 D2 + the reordered P2 plan): most KNOWN objects come WITH their F/R symbols
(AnyonWiki's `NumericCategories/` gives the pentagon/hexagon solutions numerically for 62 rings).
VERIFYING a given (N,F,R) -- plug the symbols into the pentagon/hexagon/modular checkers -- is a
polynomial evaluation, vastly cheaper than SOLVING them from N, so it is the workhorse that reaches
past the solver's rank frontier. The bridge is proposal-only: the DB prints
finite decimals, from which no exact algebraic source value is uniquely
recoverable without an independent height/degree promise. Integer-relation and
cyclotomic searches select an exact candidate under a declared window, and the
exact verifier then proves or refutes that candidate table. A positive result
therefore proves the exact reconstructed category; its identity with the
external decimal source remains a separately graded numerical/provenance claim.
A value with no admissible candidate is flagged, never rounded into a fake
exact value.

Format (`data/NumericCategories/FR_*/`):
  FR_*_structconst.txt   rows `a b c` (1-indexed) = the nonzero fusion coefficients N^c_{ab}
  cat_<i>_<j>_<k>/<i>_<j>_<k>_pentsol.txt   rows `a b c d e f  Re  Im` = [F^{abc}_d]_{ef}
                        _hexsol.txt          rows `a b c  Re  Im`       = R^{ab}_c
"""
import functools
import glob
import os
from collections import Counter

import mpmath
import sympy

mpmath.mp.dps = 50
_X = sympy.Symbol("_rec_x")


def recognize(re_s, im_s, maxdeg=8, tol=None):
    """Legacy low-precision exact-candidate proposer.

    Returns a small-degree algebraic expression numerically compatible with the
    supplied decimal, or None. It does not prove that the decimal source
    denotes that exact value.
    """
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
    proposing an exact candidate for every F/R value. Returns (spec,
    unrecognised), where `unrecognised` lists values with no admitted candidate
    (the incomplete spec is retained only for an explicit INPUT_INCOMPLETE
    verdict).
    """
    rid = os.path.basename(ring_dir.rstrip("/"))
    sc = _rows(os.path.join(ring_dir, rid + "_structconst.txt"))
    labels = sorted({int(t) for row in sc for t in row[:3]})
    labstr = [str(a) for a in labels]
    N = Counter((int(a), int(b), int(c)) for a, b, c in (row[:3] for row in sc))
    dual = {}
    for a in labels:
        stars = [b for b in labels if N.get((a, b, 1), 0) == 1]
        dual[str(a)] = str(stars[0]) if len(stars) == 1 else str(a)

    cid = os.path.basename(cat_dir.rstrip("/")).replace("cat_", "")
    unrec = []
    fsyms = {}
    seen = Counter()
    for row_index, row in enumerate(
            _rows(os.path.join(cat_dir, cid + "_pentsol.txt")), 1):
        if len(row) != 8:
            unrec.append(
                "MALFORMED_F_ROW[%d]: expected 8 tokens, got %d"
                % (row_index, len(row)))
            continue
        val = recognize(row[6], row[7])
        key = "|".join(row[:6])
        seen[("F", key)] += 1
        if seen[("F", key)] > 1:
            fsyms.pop(key, None)
            unrec.append(
                "DUPLICATE_OR_MATRIX_F[%s] at source row %d"
                % (key, row_index))
            continue
        if val is None:
            unrec.append("F[%s]" % key)
        else:
            fsyms[key] = str(val)
    rsyms = {}
    hpath = os.path.join(cat_dir, cid + "_hexsol.txt")
    if os.path.exists(hpath):
        for row_index, row in enumerate(_rows(hpath), 1):
            if len(row) != 5:
                unrec.append(
                    "MALFORMED_R_ROW[%d]: expected 5 tokens, got %d"
                    % (row_index, len(row)))
                continue
            val = recognize(row[3], row[4])
            key = "|".join(row[:3])
            seen[("R", key)] += 1
            if seen[("R", key)] > 1:
                rsyms.pop(key, None)
                unrec.append(
                    "DUPLICATE_OR_MATRIX_R[%s] at source row %d"
                    % (key, row_index))
                continue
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


# Degree ladder for recognize_minpoly_hp: (deg_lo, deg_hi, dps, maxcoeff, maxsteps).  The first
# rung IS the historical window (deg <= 8, dps 70, height <= 1e12) and runs first, so everything
# it already recognised takes the identical fast path; only on failure does the search escalate.
# The escalation rungs are jointly sized to the ~63 significant digits the DB prints:
#   SELECTIVITY the accept gate (below) requires the ABSOLUTE residual |sum c_k z^k| < 1e-50; for
#               a random 63-digit value, integer polys of degree d and height H generically reach
#               residuals ~H^-d, so each rung caps H (= PSLQ maxcoeff) at d*log10(H) <= ~40, i.e.
#               ten orders of heuristic separation above the gate (deg 10: 1e4, deg 12: 2e3,
#               deg 16: 300). A stable intended relation typically lands at the input floor (observed:
#               1e-64..1e-63 on the 11th-root ring), far inside the gate.
#   DETECTION   PSLQ needs ~n*log2(maxcoeff) bits both to find a relation and to certify the
#               no-relation exit (norm bound >= maxcoeff); dps 100 covers n = 17, H = 1e4 with
#               a wide margin (the complex weighting M = 1e30 spends ~30 of those digits), and
#               keeps the exclusion path fast -- which is what a still-unrecognised value pays.
#   HONEST LIMIT with 63-digit input the gate cannot be tightened below ~1e-55, so candidate
#               search covers only degree <= 16 and minpoly height under the rung caps
#               (and |z| <~ 4, where the
#               truncation-induced residual H*d*|z|^(d-1)*1e-63 still clears the gate).  True
#               values of higher degree stay None -- flagged, never rounded.  (Observed:
#               FR_6_1_0_4's four R-values are primitive 80th roots of unity to the full data
#               precision, degree phi(80) = 32 > 16; closing those needs the NEXT window, not a
#               looser gate.)
_HP_LADDER = (
    (1, 8, 70, 10 ** 12, 10 ** 5),
    (9, 10, 100, 10 ** 4, 3 * 10 ** 4),
    (11, 12, 100, 2 * 10 ** 3, 3 * 10 ** 4),
    (13, 16, 100, 3 * 10 ** 2, 3 * 10 ** 4),
)


def _try_root_of_unity(re_s, im_s):
    """Pure-cyclotomic candidate rung in the declared q <= 1000 window.

    Propose the exact root of unity whose decimal expansion agrees with the
    supplied finite-precision value at the declared gates. The Julia consumer
    reconstructs and exactly checks the proposed root; this function does not
    prove that the external source intended that exact value.

    The PSLQ
    ladder is degree-capped at 16, but the corpus carries primitive roots of orders up to 80 --
    phi(80) = 32).  Sound at the 63-digit input floor WITHOUT a degree cap:
      |z| must equal 1 to < 1e-55;  the phase fraction theta = arg(z)/2pi must be within 1e-55 of
      p/q for some q <= 1000 (scanned ascending, so the hit is the MINIMAL q -> the conductor);
      and the reconstructed e^{2pi i p/q} must match z to < 1e-50 (absolute confirm, PSLQ's gate).
    very tight phase/value gates make accidental admission unlikely, while
    corpus candidates observed to be cyclotomic land near the input floor.
    Returns the ascending cyclotomic polynomial Phi_n plus a root selector, or
    None; never treats the tolerance match itself as a theorem.
    """
    old = mpmath.mp.dps
    try:
        mpmath.mp.dps = 100
        z = mpmath.mpc(mpmath.mpf(re_s), mpmath.mpf(im_s))
        gate55 = mpmath.mpf(10) ** -55
        if abs(abs(z) - 1) > gate55:
            return None
        theta = (mpmath.arg(z) / (2 * mpmath.pi)) % 1
        for q in range(1, 1001):
            p = int(mpmath.nint(theta * q))
            if abs(theta - mpmath.mpf(p) / q) < gate55:
                import math
                n = q // math.gcd(p if p else q, q)
                if n <= 1:
                    return None                            # z = 1: the rational path owns it
                zeta = mpmath.e ** (2j * mpmath.pi * mpmath.mpf(p) / q)
                if abs(z - zeta) >= mpmath.mpf(10) ** -50:
                    return None                            # phase matched but the value does not: refuse
                from sympy import Poly, cyclotomic_poly, symbols
                x = symbols("x")
                asc = [int(c) for c in reversed(Poly(cyclotomic_poly(n, x), x).all_coeffs())]
                return {"coeffs": asc, "re": float(z.real), "im": float(z.imag)}
        return None
    finally:
        mpmath.mp.dps = old


def _unique_irreducible_factor_near(ascending_coeffs, z, tol):
    """Return the unique irreducible Q-factor that itself vanishes at ``z`` to ``tol``.

    PSLQ can find a reducible multiple whose small residual is merely the
    product of several moderately small factors. Such a polynomial does not
    identify an algebraic value and is unsafe root-selection metadata. Factor
    the proposed relation exactly and retain it only when one irreducible
    factor independently clears the full-precision residual gate.
    """
    from sympy import Poly, factor_list, symbols
    x = symbols("x")
    poly = Poly(list(reversed(ascending_coeffs)), x, domain="ZZ")
    hits = []
    for factor, _multiplicity in factor_list(poly)[1]:
        asc = [int(c) for c in reversed(factor.all_coeffs())]
        residual = abs(sum(mpmath.mpf(asc[k]) * z ** k for k in range(len(asc))))
        if residual < tol:
            hits.append(asc)
    return hits[0] if len(hits) == 1 else None


def recognize_minpoly_hp(re_s, im_s, maxdeg=16, dps=None):
    """High-precision exact-candidate proposal for the Julia bridge.

    The DB gives ~63-digit values; the loose `recognize` (tol 1e-22, double-precision confirm)
    accepts a FIT integer polynomial (large height) whose exact root violates the axioms by ~1e-30.
    Here PSLQ runs at full available precision with a tight absolute residual
    gate, exact factorization, and a unique-root selector. This sharply limits
    spurious proposals but cannot turn a finite decimal into a proof of its
    source value. Degree-laddered via _HP_LADDER (8 -> 10 -> 12 -> 16, see the table's
    precision/soundness sizing): the historical deg <= 8 window runs unchanged first; escalation
    (11th/13th roots of unity live at deg 10/12, phi(11) = 10) only triggers on its failure.
    `maxdeg` truncates the ladder; `dps` (testing override) forces one working precision on every
    rung.  Results are memoised on the argument strings -- the corpus repeats the same decimals
    thousands of times, and a hopeless value pays the full ladder only once per process.
    Returns {"rat":[p,q]} for a rational candidate,
    {"coeffs":[ascending integers of an exact defining polynomial],
    "re":float, "im":float} otherwise, or None (unrecognised -> explicit
    incomplete input, never rounded). The Julia consumer separately requires
    this selector to isolate a unique exact root and then checks the complete
    category exactly.
    """
    r = _recognize_minpoly_hp_cached(re_s, im_s, maxdeg, dps)
    # hand out copies: the cached dict must survive callers that mutate their spec values
    return None if r is None else {k: (list(v) if isinstance(v, list) else v) for k, v in r.items()}


@functools.lru_cache(maxsize=None)
def _recognize_minpoly_hp_cached(re_s, im_s, maxdeg, dps):
    old = mpmath.mp.dps
    try:
        for deg_lo, deg_hi, rung_dps, maxcoeff, maxsteps in _HP_LADDER:
            if deg_lo > maxdeg:
                break
            mpmath.mp.dps = dps or rung_dps
            re, im = mpmath.mpf(re_s), mpmath.mpf(im_s)   # re-parse at the rung's precision
            z = mpmath.mpc(re, im)
            tol = mpmath.mpf(10) ** -50   # ABSOLUTE confirm gate, matched to ~63-digit DB precision
            if abs(z) < tol:
                return {"rat": [0, 1]}                        # exact zero
            is_real = abs(im) < tol
            if is_real:
                # Values produced by high-precision real constructions often
                # carry roundoff imaginary parts at the input floor. Feeding
                # M*Im(z^k) into the simultaneous PSLQ encoding after already
                # declaring the value real can destroy the genuine low-degree
                # relation and produce a reducible near-relation instead.
                z = mpmath.mpc(re, 0)
            # integer relation among the powers 1, z, ..., z^deg. A complex algebraic number has a REAL
            # integer minimal polynomial, i.e. sum c_k z^k = 0 needs Re AND Im to vanish together; feeding
            # PSLQ the weighted x_k = Re(z^k) + M*Im(z^k) (M huge) forces both. Reduces to plain real PSLQ
            # when Im = 0, so this one path recognises real AND complex values at full precision.
            M = mpmath.mpf(10) ** 30
            for deg in range(deg_lo, min(deg_hi, maxdeg) + 1):
                powers = [z ** k for k in range(deg + 1)]
                xs = [p.real + M * p.imag for p in powers]
                if any(abs(x) < mpmath.mpf(10) ** -55 for x in xs):
                    continue                                  # a (near-)zero coordinate breaks PSLQ
                try:
                    c = mpmath.pslq(xs, maxcoeff=maxcoeff, maxsteps=maxsteps, tol=mpmath.mpf(10) ** -40)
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
                asc = _unique_irreducible_factor_near(asc, z, tol)
                if asc is None:
                    continue                                  # reducible/ambiguous near-relation
                if len(asc) == 2 and is_real:                 # a1*x + a0 = 0  ->  x = -a0/a1 rational
                    return {"rat": [-asc[0], asc[1]]}
                return {"coeffs": asc, "re": float(re), "im": (0.0 if is_real else float(im))}
            if deg_lo == 1:
                # after the historical deg <= 8 window fails, try the pure-cyclotomic rung BEFORE
                # the expensive 9-16 PSLQ rungs: roots of unity in the declared q <= 1000
                # proposal window are caught cheaply (deg <= 8 RUs were already caught
                # above, so rung-1 outputs are unchanged)
                ru = _try_root_of_unity(re_s, im_s)
                if ru is not None:
                    return ru
        return None
    finally:
        mpmath.mp.dps = old
