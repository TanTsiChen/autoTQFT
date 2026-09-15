"""Numerical Gannon-Hoehn S-datum diagnostic helpers.

The fixed 85-pair report producer is retired; its original report and producing
source remain historical evidence. These helpers retain numerical Mathematica
parsing, KB field reconstruction, pseudo-unitary S derivation and uncapped
invariant-preserving comparison. They do not establish exact source identity,
category equivalence, a convention-complete mismatch or an external error.

Values are evaluated at 50 significant digits with explicit symbolic/decimal
tolerances. Modular derivation uses canonical spherical dimensions only on the
pseudo-unitary branch; other inputs require a separate pivotal/ribbon witness.
The historical S-sign/conjugation diagnostics are not a general categorical
equivalence algorithm. Current exact modular comparisons have their own owner.
"""
import glob
import hashlib
import json
import os
import re

import mpmath as mp
import sympy
from sympy.parsing.mathematica import parse_mathematica

DPS = 50                              # stated working precision (significant digits)
mp.mp.dps = DPS + 10                  # working headroom; every comparison states its tolerance
TOL_SYM = mp.mpf("1e-30")             # symbolic GH data vs our 50-digit derivation
TOL_DEC = mp.mpf("1e-9")              # 15-digit decimal literals (km* qdims) -- honest downgrade
H_TOL = 1e-8                          # twist h mod 1 matching window (GH h are exact rationals)


# ---------------------------------------------------------------------------- Mathematica values --
def _split_depth0(s):
    """Split a comma-separated Mathematica list at bracket depth 0 (Root[a,b,c] stays one token)."""
    toks, depth, cur = [], 0, []
    for ch in s:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        if ch == "," and depth == 0:
            toks.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    if "".join(cur).strip():
        toks.append("".join(cur))
    return [t.strip() for t in toks if t.strip()]


def _sympy_to_mpc(x):
    """A sympy NUMBER -> mp.mpc at full working precision (never through a Python float)."""
    re_, im_ = x.as_real_imag()

    def cv(t):
        if t.is_Integer:
            return mp.mpf(int(t))
        if t.is_Rational:
            return mp.mpf(int(t.p)) / mp.mpf(int(t.q))
        return mp.mpf(sympy.Float(t, DPS + 10)._mpf_)

    return mp.mpc(cv(re_), cv(im_))


_X = sympy.Symbol("x")


def _int_poly_roots(coeffs_desc):
    """All DISTINCT complex roots of a Q-coefficient poly at working precision.  Factored over Q
    first: mp.polyroots is Durand-Kerner and never converges on repeated roots, and charpolys of
    fusion matrices with group-like simples (Ising's psi, any Z_n sector) are non-squarefree."""
    p = sympy.Poly([sympy.Rational(c) for c in coeffs_desc], _X)
    rts = []
    for fac, _m in p.factor_list()[1]:
        fc = [_sympy_to_mpc(c) for c in sympy.Poly(fac, _X).all_coeffs()]
        if len(fc) > 1:
            rts += list(mp.polyroots(fc, maxsteps=400, extraprec=300))
    return rts


def _mathematica_roots_order(rts):
    """Mathematica Root[] canonical order: real roots ascending, then complex sorted by
    (Re, |Im|) with the negative-imaginary member of each conjugate pair first."""
    reals = sorted([r for r in rts if abs(mp.im(r)) < mp.mpf("1e-40")], key=lambda r: mp.re(r))
    cplx = sorted([r for r in rts if abs(mp.im(r)) >= mp.mpf("1e-40")],
                  key=lambda r: (mp.re(r), abs(mp.im(r)), mp.im(r)))
    return reals + cplx


_ROOT_RE = re.compile(r"^Root\[(.+?)&\s*,\s*(\d+)\s*(?:,\s*\d+\s*)?\]$")


def parse_mm(tok):
    """One Mathematica scalar -> (mp.mpc, is_decimal).  Handles the corpus grammar exactly:
    rationals, decimals, Sqrt/Cos/Sin/Pi arithmetic, and bare Root[poly&, k(, prec)]."""
    tok = tok.strip()
    m = _ROOT_RE.match(tok)
    if m:
        body, k = m.group(1).replace("#1", "x"), int(m.group(2))
        poly = sympy.Poly(parse_mathematica(body), _X)
        ordered = _mathematica_roots_order(_int_poly_roots(poly.all_coeffs()))
        if not (1 <= k <= len(ordered)):
            raise ValueError("Root index %d out of range for %s" % (k, tok))
        return ordered[k - 1], False
    if "Root[" in tok:
        raise ValueError("nested Root[] not supported: %s" % tok)
    expr = parse_mathematica(tok)
    is_dec = bool(expr.atoms(sympy.Float))
    return _sympy_to_mpc(sympy.N(expr, DPS + 10)), is_dec


# ------------------------------------------------------------------------------------- KB side --
class KB:
    """Loader for kb/objects entries; resolves a braided child's parent F via
    provenance.parent_payload_sha256 (sha256 of the parent's canonical object.F JSON dump)."""

    def __init__(self, kb_dir):
        self.dir = kb_dir
        self._by_id = None
        self._by_fsha = None

    def _scan(self):
        if self._by_id is not None:
            return
        self._by_id, self._by_fsha = {}, {}
        for p in sorted(glob.glob(os.path.join(self.dir, "objects", "*.json"))):
            try:
                e = json.load(open(p))
            except Exception as exc:                                     # noqa: BLE001
                raise ValueError(
                    "KB object %s is unparseable: %s: %s"
                    % (os.path.basename(p), type(exc).__name__, exc))
            self._by_id[e.get("id")] = e
            F = (e.get("object") or {}).get("F")
            if F is not None:
                sha = hashlib.sha256(json.dumps(F, sort_keys=True).encode()).hexdigest()
                self._by_fsha.setdefault(sha, e)

    def entry(self, kbid):
        cand = os.path.join(self.dir, "objects",
                            kbid.replace("AW:", "").replace(":", "__").replace("/", "__") + ".json")
        if os.path.exists(cand):
            e = json.load(open(cand))
            if e.get("id") == kbid:
                return e
        self._scan()
        return self._by_id.get(kbid)

    def resolve_F(self, entry):
        obj = entry["object"]
        if "F" in obj:
            return obj["F"]
        sha = (entry.get("provenance") or {}).get("parent_payload_sha256")
        if not sha:
            raise ValueError("no F and no parent_payload_sha256")
        self._scan()
        parent = self._by_fsha.get(sha)
        if parent is None:
            raise ValueError("parent with payload sha %s... not found" % sha[:12])
        return parent["object"]["F"]


def rebuild_val(x):
    """A KB value ({'rat':[p,q]} | {'coeffs':minpoly ascending,'re':..,'im':..}) -> mp.mpc,
    refined to working precision (minpoly roots at 50 digits; the stored approx picks the root)."""
    if "rat" in x:
        return mp.mpc(mp.mpf(x["rat"][0]) / mp.mpf(x["rat"][1]))
    rts = _int_poly_roots(list(reversed(x["coeffs"])))                   # coeffs stored ascending
    target = mp.mpc(x["re"], x["im"])
    best = sorted(rts, key=lambda r: abs(r - target))
    if len(best) > 1 and abs(best[1] - target) < mp.mpf("1e-6"):
        raise ValueError("ambiguous root selection near %s" % target)
    return best[0]


def derive_S(entry, kb):
    """Re-derive (d, theta, h, S, D^2, pseudo_unitary) from the KB object's exact N/F/R, mirroring
    jl/src/Verify.jl verify_modular.  Returns a dict; raises ValueError on structural failure."""
    obj = entry["object"]
    labels, unit = [str(x) for x in obj["labels"]], str(obj["unit"])
    n = len(labels)
    Nd = {(str(a), str(b), str(c)): int(v) for a, b, c, v in obj["N"]}
    F = {tuple(k.split("|")): rebuild_val(v) for k, v in kb.resolve_F(entry).items()}
    R = {tuple(k.split("|")): rebuild_val(v) for k, v in (obj.get("R") or {}).items()}
    Nv = lambda a, b, c: Nd.get((a, b, c), 0)                            # noqa: E731
    dual = {}
    for a in labels:
        st = [b for b in labels if Nv(a, b, unit) == 1]
        if len(st) != 1:
            raise ValueError("dual of %s not unique" % a)
        dual[a] = st[0]

    # Perron dims: largest real root of the EXACT integer charpoly of N_a, at working precision.
    dFP = {}
    for a in labels:
        Na = sympy.Matrix(n, n, lambda i, j: Nv(a, labels[i], labels[j]))
        rts = _int_poly_roots([int(c) for c in Na.charpoly().all_coeffs()])
        reals = [mp.re(r) for r in rts if abs(mp.im(r)) < mp.mpf("1e-35")]
        if not reals:
            raise ValueError("no real Perron root for %s" % a)
        dFP[a] = max(reals)
    if abs(dFP[unit] - 1) > TOL_SYM:
        raise ValueError("d_FP(unit) != 1")

    def FK(a, b, c, d, e, f):                                            # unit-closed F lookup
        if not (Nv(a, b, e) and Nv(e, c, d) and Nv(b, c, f) and Nv(a, f, d)):
            return mp.mpc(0)
        if a == unit:
            return mp.mpc(1) if (e == b and f == d) else mp.mpc(0)
        if b == unit:
            return mp.mpc(1) if (e == a and f == c) else mp.mpc(0)
        if c == unit:
            return mp.mpc(1) if (e == d and f == b) else mp.mpc(0)
        return F.get((a, b, c, d, e, f), mp.mpc(0))

    bub = {a: FK(a, dual[a], a, a, unit, unit) for a in labels}
    if any(abs(bub[a]) < mp.mpf("1e-40") for a in labels):
        raise ValueError("degenerate F-bubble")
    # The individual reciprocal bubble is gauge-covariant for a non-self-dual
    # object.  The intrinsic squared norm is the reciprocal a/a* product, and
    # pseudo-unitarity is the GLOBAL equality dim(C)=FPdim(C).
    norm2 = {a: 1 / (bub[a] * bub[dual[a]]) for a in labels}
    if any(abs(mp.im(norm2[a])) >= TOL_SYM or mp.re(norm2[a]) <= 0 for a in labels):
        raise ValueError("simple-object squared norm is not certified positive real")
    global_dim = sum(norm2.values())
    fp_global_dim = sum(dFP[a] ** 2 for a in labels)
    pseudo_unitary = abs(global_dim - fp_global_dim) < TOL_SYM
    if not pseudo_unitary:
        raise ValueError(
            "non-pseudo-unitary N/F/R data carry no pivotal/spherical/ribbon witness; "
            "refusing to reconstruct modular S from a gauge-covariant bubble")
    d = dFP

    def Rv(a, b, c):                                                     # unit-closed R lookup
        if not Nv(a, b, c):
            return mp.mpc(0)
        if a == unit or b == unit:
            return mp.mpc(1)
        if (a, b, c) not in R:
            raise ValueError("missing R-symbol (%s|%s|%s)" % (a, b, c))
        return R[(a, b, c)]

    theta = {a: sum(Nv(a, a, c) * d[c] * Rv(a, a, c) for c in labels) / d[a] for a in labels}
    D2 = sum(d[a] ** 2 for a in labels)
    if abs(D2) < mp.mpf("1e-40"):
        raise ValueError("D^2 = 0")
    D = mp.sqrt(D2)                                                      # principal branch (= QQBar)
    S = mp.matrix(n, n)
    for i, a in enumerate(labels):
        for j, b in enumerate(labels):
            S[i, j] = sum(Nv(dual[a], b, c) * theta[c] / (theta[a] * theta[b]) * d[c]
                          for c in labels) / D
    h = [float(mp.arg(theta[a]) / (2 * mp.pi)) % 1.0 for a in labels]

    # internal derivation sanity (porting-bug guards, magnitudes reported honestly in the row)
    C = mp.matrix(n, n)
    for i, a in enumerate(labels):
        C[i, labels.index(dual[a])] = 1
    r_sym = max(abs(S[i, j] - S[j, i]) for i in range(n) for j in range(n))
    SS = S * S
    r_s2c = max(abs(SS[i, j] - C[i, j]) for i in range(n) for j in range(n))
    kb_tw = (entry.get("derived") or {}).get("twist_h")
    tw_ok = (kb_tw is None or
             sorted(round(x % 1, 5) for x in kb_tw) == sorted(round(x, 5) for x in h))
    return {"labels": labels, "unit_idx": labels.index(unit), "d": [d[a] for a in labels],
            "D2": D2, "D": D, "h": h, "S": S, "pseudo_unitary": pseudo_unitary,
            "sanity": {"S_symmetric_resid": float(r_sym), "S2_minus_C_resid": float(r_s2c),
                       "twist_matches_kb_derived": bool(tw_ok)}}


# ----------------------------------------------------------------------------------- comparison --
def _h_close(a, b):
    dh = abs(a - b) % 1.0
    return min(dh, 1.0 - dh) < H_TOL


def matchings(gh_h, our_h, gh_d=None, our_d=None, d_tol=None):
    """Yield every bijection preserving the (h mod 1[, d]) invariants.

    Candidate classes restrict the exact backtracking search before enumeration.
    The iterator is deliberately uncapped: a finite prefix cannot support a
    mismatch verdict.  Streaming avoids materializing the full permutation set
    without changing which bijections are examined.
    """
    n = len(gh_h)
    cand = []
    for i in range(n):
        ok = [j for j in range(n) if _h_close(gh_h[i], our_h[j]) and
              (gh_d is None or abs(gh_d[i] - our_d[j]) < d_tol)]
        cand.append(ok)
    order = sorted(range(n), key=lambda i: len(cand[i]))
    used = [False] * n
    perm = [None] * n

    def rec(k):
        if k == n:
            yield list(perm)
            return
        i = order[k]
        for j in cand[i]:
            if not used[j]:
                used[j] = True
                perm[i] = j
                yield from rec(k + 1)
                perm[i] = None
                used[j] = False

    yield from rec(0)


def compare_full_S(S_gh, gh_h, ours, tol):
    """Best transform (perm within invariant classes, conj, sign) making S_gh == our S.
    Returns (ok, detail)."""
    n = len(gh_h)
    perms = matchings(gh_h, ours["h"])
    best = None
    n_perms = 0
    for perm in perms:
        n_perms += 1
        for conj in (False, True):
            for sign in (1, -1):
                dmax = mp.mpf(0)
                for i in range(n):
                    for j in range(n):
                        g = S_gh[i][j]
                        if conj:
                            g = mp.conj(g)
                        dmax = max(dmax, abs(sign * g - ours["S"][perm[i], perm[j]]))
                        if best is not None and dmax >= best[0] and dmax >= tol:
                            break
                    if best is not None and dmax >= best[0] and dmax >= tol:
                        break
                cur = (dmax, perm, conj, sign)
                if best is None or dmax < best[0]:
                    best = cur
                if dmax < tol:
                    return True, {"perm_gh_to_ours": perm, "conjugated": conj, "sign": sign,
                                  "max_abs_diff": float(dmax), "n_perms_tried": n_perms}
    if n_perms == 0:
        return False, {"reason": "no invariant-preserving relabeling (h classes disjoint)",
                       "n_perms_tried": 0}
    return False, {"best_max_abs_diff": float(best[0]), "best_perm": best[1],
                   "best_conjugated": best[2], "best_sign": best[3],
                   "n_perms_tried": n_perms}


def compare_row0(qd_vals, disc_val, gh_h, ours, tol):
    """ROW0 lane: GH claims S[vac,i] = qdim_i / sqrt(disc); our row = d/D.  The bijection must
    respect the JOINT (h_i, qdim_i) pairing GH publishes (stronger than a bare dim multiset)."""
    n = len(qd_vals)
    if len(ours["d"]) != n:
        return False, {"reason": "rank mismatch"}
    sq = mp.sqrt(disc_val)
    gh_row = [q / sq for q in qd_vals]
    our_row = [ours["S"][ours["unit_idx"], j] for j in range(n)]
    perms = matchings(gh_h, ours["h"], gh_d=[mp.re(g) for g in gh_row],
                      our_d=[mp.re(x) for x in our_row], d_tol=max(tol * 100, mp.mpf("1e-6")))
    note = None
    best = None
    n_perms = 0
    for perm in perms:
        n_perms += 1
        for sign in (1, -1):
            dmax = max(abs(sign * gh_row[i] - our_row[perm[i]]) for i in range(n))
            if best is None or dmax < best[0]:
                best = (dmax, perm, sign)
            if dmax < tol and note is None:
                return True, {"sign": sign, "max_abs_diff": float(dmax),
                              "n_perms_tried": n_perms}
    if n_perms == 0:                  # disjoint invariants already prove mismatch
        note = "no (h,d)-class-preserving bijection; identity diagnostic"
        perm = list(range(n))
        for sign in (1, -1):
            dmax = max(abs(sign * gh_row[i] - our_row[perm[i]]) for i in range(n))
            if best is None or dmax < best[0]:
                best = (dmax, perm, sign)
    out = {"best_max_abs_diff": float(best[0]), "best_sign": best[2],
           "n_perms_tried": n_perms}
    if note:
        out["note"] = note
    return False, out
