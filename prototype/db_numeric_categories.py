"""Numerical-source diagnostics and exact F/R candidate proposal.

Self-checks cover the complete selected corpus and every S block. Verlinde
reconstruction, modular-data checks and finite-precision recognition remain
proposal/diagnostic operations, not exact certificates for external values.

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
import cmath
import functools
import math
import numbers
import os

import mpmath
import numpy as np

import db_anyonwiki as AW
from autotqft.verification import based_ring as BR

mpmath.mp.dps = 50


def _rows(path):
    with open(path) as fh:
        return [ln.split() for ln in fh if ln.strip()]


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

    The DB gives ~63-digit values. The retired low-precision proposer and
    printing-only whole-ring consumer use qualified source bab96eed. PSLQ runs at full available precision with a tight absolute residual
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


TOL = 1e-9


def _check(results, name, ok, detail=""):
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    return ok


def selfcheck(record):
    """Per-entry mechanical consistency.  Returns {'id', 'checks':[...], 'ok':bool, 'c_by_struct':[...]}.
    Covers: FP-dim homomorphism, our-verifier based-ring verdict (exact), and for every modular
    structure: S symmetric/unitary, S^2 = charge conjugation, S_{1i}=d_i/sqrt(FPdim), the Verlinde
    formula reproducing N, and two independent central charges (Gauss sum vs the (ST)^3 relation)."""
    res = []
    r = record["rank"]
    dims = np.array(record["dims"], dtype=float)
    fpdim = record["fpdim"]

    # --- fusion-ring level (exact where it counts) ---
    _check(res, "fpdim=sum d^2", abs(fpdim - float(np.sum(dims ** 2))) < 1e-6)
    _check(res, "d_1=1", abs(dims[0] - 1.0) < 1e-6)
    # FP-dim is the Perron homomorphism: d_i d_j = sum_k N^k_{ij} d_k
    fp_ok = all(abs(dims[i] * dims[j] - sum(record["N"].get((i, j, k), 0) * dims[k]
                                            for k in range(r))) < 1e-6
                for i in range(r) for j in range(r))
    _check(res, "FP-dim homomorphism", fp_ok)

    # DB <-> our verifier: the integer tensor must be an EXACT valid based ring
    br = BR.check(AW.to_based_ring_spec(record))
    _check(res, "our verify_based_ring", br["outcome"] == BR.PROVED, br["outcome"])

    # --- modular data level (numeric, per structure) ---
    c_by_struct = []
    for t, S in enumerate(record["smatrices"]):
        S = np.array(S, dtype=complex)
        tag = "S[%d]" % t
        finite = bool(np.all(np.isfinite(S)))
        _check(res, tag + " symmetric", finite and np.allclose(S, S.T, rtol=0, atol=TOL))
        _check(res, tag + " unitary", np.allclose(S.conj().T @ S, np.eye(r), rtol=0, atol=1e-7))
        # S^2 = charge conjugation permutation C_{ij} = delta_{j, i*} = N^1_{ij}
        C = np.array([[record["N"].get((i, j, 0), 0) for j in range(r)] for i in range(r)], dtype=float)
        S2 = S @ S
        _check(res, tag + " S^2=C", np.allclose(S2, C, rtol=0, atol=1e-7))
        # first row / column fixes the normalization: S_{1i} = d_i / sqrt(FPdim)
        _check(res, tag + " S_1i=d_i/D", np.allclose(S[0, :].real, dims / math.sqrt(fpdim), rtol=0, atol=1e-6)
               and np.allclose(S[0, :].imag, 0, rtol=0, atol=1e-6))
        # Verlinde: N^k_{ij} = sum_a S_ia S_ja conj(S_ka) / S_1a  -- S reproduces the DB's own fusion
        S1 = S[0, :]
        verl_ok = finite and bool(np.all(S1 != 0))
        if verl_ok:
            for i in range(r):
                for j in range(r):
                    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
                        col = np.sum(S[i, :] * S[j, :] * S.conj() / S1, axis=1)
                    if not np.all(np.isfinite(col)):
                        verl_ok = False
                    for k in range(r):
                        if abs(col[k].real - record["N"].get((i, j, k), 0)) > 1e-6 or abs(col[k].imag) > 1e-6:
                            verl_ok = False
        _check(res, tag + " Verlinde reproduces N", verl_ok)

        # central charge from each compatible twist row, two independent ways
        for row in record["twist_blocks"][t] if t < len(record["twist_blocks"]) else []:
            if row is None:
                continue
            theta = np.array([cmath.exp(2j * math.pi * float(h)) for h in row])
            # (a) Gauss sum anomaly: p_+ = sum d_a^2 theta_a ; |p_+| = D ; arg -> c mod 8
            p_plus = np.sum(dims ** 2 * theta)
            gauss_D_ok = abs(abs(p_plus) - math.sqrt(fpdim)) < 1e-6
            c_gauss = (cmath.phase(p_plus) * 8 / (2 * math.pi)) % 8
            # (b) with the TOPOLOGICAL T=diag(theta) (no -c/24 shift), (ST)^3 = e^{2 pi i c/8} S^2
            # (the CFT c/24 in eta is absorbed into topological theta); scalar phase = pi c/4 -> c mod 8
            T = np.diag(theta)
            ST3 = np.linalg.matrix_power(S @ T, 3)
            scal = ST3[np.abs(S2) > 1e-6] / S2[np.abs(S2) > 1e-6]
            # Ratios on the nonzero support only propose the common scalar.
            # The relation must hold in EVERY entry, including zeroes of S^2.
            st3_scalar_ok = (scal.size > 0 and np.all(np.isfinite(scal))
                and np.allclose(scal, scal[0], rtol=0, atol=1e-6)
                and np.all(np.isfinite(ST3)) and np.all(np.isfinite(S2))
                and np.allclose(ST3, scal[0] * S2, rtol=0, atol=1e-6))
            c_st3 = (cmath.phase(scal[0]) * 8 / (2 * math.pi)) % 8 if st3_scalar_ok else None
            c_consistent = c_st3 is not None and (abs((c_gauss - c_st3) % 8) < 1e-4
                                                  or abs((c_gauss - c_st3) % 8 - 8) < 1e-4)
            _check(res, tag + " Gauss |p+|=D", gauss_D_ok)
            _check(res, tag + " (ST)^3 scalar*S^2", st3_scalar_ok)
            _check(res, tag + " c(Gauss)=c((ST)^3) mod 8", c_consistent,
                   "c=%.4f vs %s" % (c_gauss, ("%.4f" % c_st3) if c_st3 is not None else "n/a"))
            c_by_struct.append({"twists_h": [str(h) for h in row], "c_mod8": round(c_gauss, 6)})

    ok = all(c["ok"] for c in res)
    return {
        "id": record["id"],
        "rank": r,
        "checks": res,
        "ok": ok,
        "c_by_struct": c_by_struct,
        "twist_source_rows": record.get("n_twist_rows", 0),
        "twist_candidates_admitted": record.get("n_twist_candidates", 0),
        "twist_candidate_errors": record.get("twist_candidate_errors", []),
    }


def run_corpus(root=None):
    """Mechanical self-check over the whole corpus; returns a machine report (no LLM in the loop)."""
    reports, parse_errors, check_errors = [], [], []
    n_source_records = 0
    for rec in AW.iter_corpus(root):
        n_source_records += 1
        if "error" in rec:
            parse_errors.append(rec)
            continue
        try:
            reports.append(selfcheck(rec))
        except Exception as exc:                            # noqa: BLE001
            check_errors.append({
                "id": rec.get("id"),
                "error": "%s: %s" % (type(exc).__name__, exc),
            })
    source_projection_complete = (
        n_source_records > 0 and not parse_errors and not check_errors)
    return {
        "schema": "anyonwiki-selfcheck@v2",
        "source_records": n_source_records,
        "reports": reports,
        "parse_errors": parse_errors,
        "check_errors": check_errors,
        "source_projection_complete": source_projection_complete,
        "scientific_pass": (
            source_projection_complete and
            all(report["ok"] for report in reports)),
    }


def _unit_row(S, tol):
    cands = [u for u in range(len(S)) if all(z.real > tol and abs(z.imag) <= tol for z in S[u])]
    return cands[0] if len(cands) == 1 else None


def verlinde_N(S, tol=1e-6):
    """S: list of rows of complex.  Returns (N dict on 0-based labels, unit_row) or (None, reason)."""
    if (isinstance(tol, bool) or not isinstance(tol, numbers.Real) or
            not math.isfinite(tol) or tol < 0):
        return None, "tolerance must be a finite nonnegative real"
    r = len(S)
    if any(len(row) != r for row in S):
        return None, "S not square"
    if any(not (math.isfinite(z.real) and math.isfinite(z.imag))
           for row in S for z in row):
        return None, "nonfinite S entry"
    u = _unit_row(S, tol)
    if u is None:
        return None, "no unique all-positive unit row"
    N = {}
    for a in range(r):
        for b in range(a, r):                              # symmetry N_ab^c = N_ba^c checked implicitly
            for c in range(r):
                z = sum(S[a][x] * S[b][x] * S[c][x].conjugate() / S[u][x] for x in range(r))
                if not (math.isfinite(z.real) and math.isfinite(z.imag)):
                    return None, "nonfinite Verlinde arithmetic at (%d,%d,%d)" % (a, b, c)
                n = round(z.real)
                if abs(z.imag) > tol or abs(z.real - n) > tol or n < 0:
                    return None, ("non-integer Verlinde N[%d,%d,%d] = %.6g%+.2gi"
                                  % (a, b, c, z.real, z.imag))
                if n:
                    N[(a, b, c)] = N[(b, a, c)] = int(n)
    return N, u
