"""Gannon-Hoehn cross-check at S-MATRIX level (task #37 tail; upgrades the twist-fingerprint match).

WHAT GH PROVIDES AT S LEVEL (mechanical corpus survey, 476 .std records):
  * full `%modular/%%S`: 7 records only (trivial, lee_yang, ising1..4, ising1-), symbolic Mathematica
    entries; rows/columns follow the `%%weights` listing order.  The matrix is the UNITARY S (rows of
    norm 1, S S^dagger = 1), so row 0 = d_i / sqrt(disc) -- EXCEPT lee_yang, which stores the OVERALL
    NEGATIVE of that (its own qdims-free record; S_00 = -Sqrt[(5-Sqrt[5])/10] < 0).  An overall +-1
    sign is therefore a REAL freedom of the GH data, tracked explicitly per match, never absorbed.
  * partial S (row 0 only): `%%qdims` (401 records; symbolic, or 15-digit DECIMAL literals on the km*
    Kac-generated entries) + `%discriminant` = D^2 = sum d_i^2 (472 records; symbolic incl. Root[..]).
    Since the unitary S has S[vac,i] = d_i / D this is genuine S-level data for one row, checked in a
    separate ROW0 lane that never inflates the full-S verdict.

OUR SIDE: for every GH record graded REPRODUCED_BY_OURS (fixtures/gh_one_by_one_grades.json) the
S-matrix is RE-DERIVED from the matched KB object's stored exact data (N, F, R), mirroring
jl/src/Verify.jl verify_modular exactly:
    dual(a)  : unique b with N(a,b,1)=1
    d_FP     : largest real root of charpoly(N_a)          (Perron)
    |a|^2    : 1 / (bubble(a) bubble(a*))                   (gauge-invariant squared norm)
    pseudo-unitary iff sum_a |a|^2 == sum_a d_FP(a)^2
    theta_a  = sum_c N(a,a,c) d_c R(a,a,c) / d_a
    S_ab     = sum_c N(a*,b,c) theta_c/(theta_a theta_b) d_c / D,   D = sqrt(sum d^2)
The last two formulas run here only on the pseudo-unitary branch, where the
canonical spherical structure supplies d=d_FP. A non-pseudo-unitary N/F/R
entry needs an explicit pivotal/spherical/ribbon witness before this tool will
derive modular data; historical such rows therefore become S_UNAVAILABLE
rather than inheriting a gauge-dependent bubble convention.
Values are evaluated NUMERICALLY at 50 significant digits (mpmath) from the exact stored forms
(rationals, or integer minpoly + approx -> 50-digit refined root).  This is the CROSS-CHECK lane,
NOT the trusted exact core (that is the Julia/Oscar QQBar classifier); precision is stated in the
output.  Internal sanity per derivation: |S - S^T|, |S^2 - C|, twist multiset vs the KB derived.twist_h.

COMPARISON is up to the legitimate freedoms ONLY:
  * simple-object relabeling restricted to permutations preserving the (h mod 1, d) invariants
    (bipartite matching by invariant classes -- never a blind n! sweep),
  * overall complex conjugation (charge-conjugation / mirror),
  * overall sign +-1 (the GH lee_yang convention above).
Verdict per record: S_MATCH / S_MISMATCH / S_UNAVAILABLE(reason); plus ROW0_* / DISC_* side lanes.

Usage: python3 gh_s_level.py [--validate]        (env: GANNONHOEHN_DIR, KB_DIR)
Writes fixtures/gh_s_level.json.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys
import time
from fractions import Fraction

import mpmath as mp
import sympy
from sympy.parsing.mathematica import parse_mathematica

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
import db_gannonhoehn as ghdb                                            # noqa: E402
import classification_semantics as CS                                   # noqa: E402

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


# ------------------------------------------------------------------------------------ the sweep --
def run(validate_only=False):
    t0 = time.time()
    root = ghdb.corpus_dir() or os.path.expanduser("~/autoTQFT-data/gannon-hoehn")
    kb_dir = os.environ.get("KB_DIR", os.path.join(os.path.dirname(_HERE), "kb"))
    recs, skipped = ghdb.load_all(root)
    if not recs and not skipped:
        raise RuntimeError(
            "Gannon-Hoehn source enumeration is empty; configure "
            "GANNONHOEHN_DIR")
    grades = json.load(open(os.path.join(_HERE, "fixtures", "gh_one_by_one_grades.json")))
    rep = [r for r in grades["rows"] if r["grade"] == "REPRODUCED_BY_OURS"]
    if validate_only:
        keep = {"trivial", "lee_yang", "ising1", "ising2", "finiteGr-2-4-1", "kmA1_1"}
        rep = [r for r in rep if r["id"] in keep]
    kb = KB(kb_dir)
    derived_cache, rows = {}, []

    for grow in rep:
        rid = grow["id"]
        rec = recs.get(rid)
        row = {"id": rid, "rank": grow["rank"], "matched_ours": grow["matched_ours"],
               "kac_common_mode": grow["kac_common_mode"]}
        if rec is None:
            row.update({
                "verdict": "S_UNAVAILABLE(GH source record missing or unparseable)",
                "row0_check": "ROW0_UNAVAILABLE(GH source record missing or unparseable)",
                "disc_check": "DISC_UNAVAILABLE(GH source record missing or unparseable)",
                "source_status": "UNRESOLVED",
            })
            rows.append(row)
            continue
        if rec.get("simple_note"):
            row["gh_note"] = " ".join(rec["simple_note"])  # GH's own caveat, carried into the verdict row
        gh_h = [float(Fraction(w) % 1) for w in rec["weights"]]

        # --- our side: derive S for every matched KB object (cached) ---
        objs = {}
        for kbid in grow["matched_ours"]:
            if kbid not in derived_cache:
                try:
                    e = kb.entry(kbid)
                    if e is None:
                        raise ValueError("KB entry not found")
                    derived_cache[kbid] = {
                        "ok": True, "ours": derive_S(e, kb),
                        "type": CS.effective_kb_type(e),
                        "asserted_type": e["classification"]["type"],
                    }
                except Exception as exc:                                 # noqa: BLE001
                    derived_cache[kbid] = {"ok": False, "err": str(exc)}
            objs[kbid] = derived_cache[kbid]

        # --- full-S lane ---
        per_obj = {}
        if rec.get("s_raw"):
            try:
                cells = [_split_depth0(line) for line in rec["s_raw"]]
                if len(cells) != rec["rank"] or any(len(cr) != rec["rank"] for cr in cells):
                    raise ValueError("S block shape %s != rank %d"
                                     % ([len(c) for c in cells], rec["rank"]))
                S_gh, s_dec = [], False
                for cr in cells:
                    vals = []
                    for tok in cr:
                        v, isd = parse_mm(tok)
                        s_dec = s_dec or isd
                        vals.append(v)
                    S_gh.append(vals)
                tol = TOL_DEC if s_dec else TOL_SYM
                any_match, any_compared = False, False
                for kbid, o in objs.items():
                    if not o["ok"]:
                        per_obj[kbid] = {"status": "DERIVE_FAIL", "error": o["err"]}
                        continue
                    ok, detail = compare_full_S(S_gh, gh_h, o["ours"], tol)
                    any_compared = True
                    any_match = any_match or ok
                    per_obj[kbid] = {"status": "S_MATCH" if ok else "S_MISMATCH",
                                     "kb_type": o["type"],
                                     "pseudo_unitary": o["ours"]["pseudo_unitary"],
                                     "sanity": o["ours"]["sanity"], **detail}
                row["verdict"] = ("S_MATCH" if any_match else
                                  "S_MISMATCH" if any_compared else
                                  "S_UNAVAILABLE(all matched KB objects failed derivation)")
                row["s_tolerance"] = float(tol)
            except Exception as exc:                                     # noqa: BLE001
                row["verdict"] = "S_UNAVAILABLE(GH S parse: %s)" % exc
        else:
            row["verdict"] = "S_UNAVAILABLE(GH record carries no %modular/%%S block)"

        # --- ROW0 + DISC side lanes (partial S-level data; never inflate the full-S verdict) ---
        disc_val, disc_dec = None, False
        if rec.get("discriminant_raw"):
            try:
                disc_val, disc_dec = parse_mm(" ".join(rec["discriminant_raw"]))
            except Exception as exc:                                     # noqa: BLE001
                row["disc_check"] = "DISC_UNAVAILABLE(parse: %s)" % exc
        qd_vals, qd_dec = None, False
        if rec.get("qdims_raw"):
            try:
                qd_vals = []
                for tok in _split_depth0(",".join(rec["qdims_raw"])):
                    v, isd = parse_mm(tok)
                    qd_dec = qd_dec or isd
                    qd_vals.append(v)
            except Exception as exc:                                     # noqa: BLE001
                row["row0_check"] = "ROW0_UNAVAILABLE(qdims parse: %s)" % exc

        good = {k: o for k, o in objs.items() if o["ok"]}
        if disc_val is not None and good:
            tol = TOL_DEC if disc_dec else TOL_SYM
            hits = {k: abs(o["ours"]["D2"] - disc_val) < tol * max(1, abs(disc_val))
                    for k, o in good.items()}
            row["disc_check"] = "DISC_MATCH" if any(hits.values()) else "DISC_MISMATCH"
            row["disc_detail"] = {k: float(abs(good[k]["ours"]["D2"] - disc_val))
                                  for k in good}
        elif "disc_check" not in row:
            row["disc_check"] = ("DISC_UNAVAILABLE(no %discriminant)" if disc_val is None
                                 else "DISC_UNAVAILABLE(no derivable KB object)")
        if qd_vals is not None and disc_val is not None and good:
            tol = TOL_DEC if (qd_dec or disc_dec) else TOL_SYM
            any_ok, det = False, {}
            for k, o in good.items():
                ok, dd = compare_row0(qd_vals, disc_val, gh_h, o["ours"], tol)
                any_ok = any_ok or ok
                det[k] = {"status": "ROW0_MATCH" if ok else "ROW0_MISMATCH", **dd}
            row["row0_check"] = "ROW0_MATCH" if any_ok else "ROW0_MISMATCH"
            row["row0_detail"] = det
            row["row0_tolerance"] = float(tol)
        elif "row0_check" not in row:
            why = ("no %%qdims" if qd_vals is None else
                   "no %discriminant" if disc_val is None else "no derivable KB object")
            row["row0_check"] = "ROW0_UNAVAILABLE(%s)" % why
        if per_obj:
            row["per_object"] = per_obj
        rows.append(row)

    # ------------------------------------------------------------------------------- aggregate --
    def bucket(v):
        return v.split("(")[0]

    agg = {}
    for r in rows:
        agg[bucket(r["verdict"])] = agg.get(bucket(r["verdict"]), 0) + 1
    agg_row0 = {}
    for r in rows:
        agg_row0[bucket(r["row0_check"])] = agg_row0.get(bucket(r["row0_check"]), 0) + 1
    agg_disc = {}
    for r in rows:
        agg_disc[bucket(r["disc_check"])] = agg_disc.get(bucket(r["disc_check"]), 0) + 1
    sign_flips = [r["id"] for r in rows for po in (r.get("per_object") or {}).values()
                  if po.get("status") == "S_MATCH" and po.get("sign") == -1]
    conj_used = [r["id"] for r in rows for po in (r.get("per_object") or {}).values()
                 if po.get("status") == "S_MATCH" and po.get("conjugated")]
    out = {
        "schema": "GHSLevel@v0",
        "artifact_class": "cross-check (regression oracle lane; GH never a dependency)",
        "run": {
            "corpus": (
                "Gannon-Hoehn local mirror (env GANNONHOEHN_DIR), "
                "%d parsed records and %d skipped source files"
                % (len(recs), len(skipped))),
            "kb": "kb/objects (env KB_DIR)",
            "grades_fixture": "fixtures/gh_one_by_one_grades.json (REPRODUCED_BY_OURS rows)",
            "s_formula": "jl/src/Verify.jl verify_modular: S_ab = sum_c N(a*,b,c) "
                         "theta_c/(theta_a theta_b) d_c / sqrt(sum d^2), categorical dims",
            "precision": {
                "note": "NUMERIC cross-check lane at %d significant digits (mpmath) from the "
                        "exact stored values; NOT the trusted exact core (Julia/Oscar QQBar)." % DPS,
                "dps": DPS, "tol_symbolic": "1e-30", "tol_decimal_literals": "1e-9",
            },
            "freedoms": "relabeling within (h mod 1, d)-invariant classes; overall complex "
                        "conjugation; overall sign +-1 (GH lee_yang stores -S)",
        },
        "source_enumeration": {
            "records_parsed": len(recs),
            "skipped_source_files": [
                {"file": path, "reason": reason}
                for path, reason in skipped
            ],
            "source_projection_complete": not skipped,
            "comparison_scope": (
                "rows historically graded REPRODUCED_BY_OURS; "
                "not a full-corpus object union"),
        },
        "aggregate": {"n_rows": len(rows), "verdict": agg, "row0": agg_row0, "disc": agg_disc,
                      "s_match_needing_sign_flip": sorted(set(sign_flips)),
                      "s_match_needing_conjugation": sorted(set(conj_used))},
        "rows": rows,
    }
    dst = os.path.join(_HERE, "fixtures", "gh_s_level.json")
    if not validate_only:
        json.dump(out, open(dst, "w"), indent=1)

    dt = time.time() - t0
    print("GH S-level cross-check over %d REPRODUCED_BY_OURS records   (%.1fs, %d dps)"
          % (len(rows), dt, DPS))
    print("  full-S verdicts : %s" % agg)
    print("  row0 (qdims/sqrt(disc)) lane: %s" % agg_row0)
    print("  D^2-vs-discriminant lane    : %s" % agg_disc)
    if sign_flips:
        print("  S_MATCH via overall sign -1 : %s" % sorted(set(sign_flips)))
    if conj_used:
        print("  S_MATCH via conjugation     : %s" % sorted(set(conj_used)))
    for r in rows:
        if bucket(r["verdict"]) == "S_MISMATCH" or bucket(r["row0_check"]) == "ROW0_MISMATCH" \
                or bucket(r["disc_check"]) == "DISC_MISMATCH":
            print("  ATTENTION %-16s verdict=%s row0=%s disc=%s"
                  % (r["id"], r["verdict"], r["row0_check"], r["disc_check"]))
    if validate_only:
        for r in rows:
            print("  [validate] %-16s %-40s row0=%-16s disc=%s"
                  % (r["id"], r["verdict"], r["row0_check"], r["disc_check"]))
            for k, po in (r.get("per_object") or {}).items():
                print("      %-28s %s" % (k, {kk: vv for kk, vv in po.items() if kk != "sanity"}))
    else:
        print("wrote fixtures/gh_s_level.json")
    return out


if __name__ == "__main__":
    mp.mp.dps = DPS + 10
    ap = argparse.ArgumentParser()
    ap.add_argument("--validate", action="store_true",
                    help="known-case dry run (trivial/lee_yang/ising1/ising2/...), no fixture write")
    args = ap.parse_args()
    result = run(validate_only=args.validate)
    raise SystemExit(
        0 if result["source_enumeration"]["source_projection_complete"]
        else 1)
