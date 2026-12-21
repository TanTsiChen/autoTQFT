"""Main-workflow check of D14 (D/FLAGSHIP_D.md, D/MODEL.md) from the literal contact file.

Independent of D's scripts: reads only D/results/contacts.json (the physical matrices M of
FLAGSHIP_D §2), the ratio list of D/results/cell.json, and B's H3 F-symbols
(B/results/r2/h3.json).  For a fixed exterior basis word (exterior contacts must be diagonal)
the physical data unitary through clock level t is U_t = V_t ... V_1, V_t = M_control + M_target.

Checks
  0. h3.json: unitarity of every F^{abc}_z, full pentagon.
  1. contact file: one control + one target per controlled transition, V_t unitary, exterior
     contacts diagonal and never targets, failures Hermitian projectors.
  2. first corner: K U_25^† M_25 U_25 K = K (1 - Q_0) on the six wires it touches, every
     exterior digit pair (16 physical states).
  3. main identity (MODEL eq. (3)): with S the product of the six level-450 successes and
     Pi the projector on clean admissible boundary words, Pi U^† S U Pi = P_net Pi, P_net from
     MODEL eq. (1) in logical labels.  Since U^†SU is a projector this gives R Pi = P_net.
     Also trace P_net = dim Hom(1, (x) logical a_j) from the fusion rules alone.
  4. optional (--full N): for N exterior words, all 46,656 clean boundary inputs: R maps clean
     to clean ([K,R]=0) and K R K has range inside Q_5.

Label conventions (MODEL §1): digit = 3*flag + colour on a clean (c,f) pair; exterior decoding
c=3 -> 0, f mod 2.  Logical b_j = dual(physical) for even j, logical a_j = dual(physical) for
odd j (option --no-dual uses the physical labels directly, to test the stated convention).
"""
import argparse
import itertools
import json
import resource
import sys
import time
from fractions import Fraction
from pathlib import Path

import numpy as np
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parent.parent
r13 = np.sqrt(13.0)
dq = (3 + r13) / 2
vq = 1 / np.sqrt(dq)
wq = np.sqrt(6 * (1 + r13))
BASIS = [r13 ** (m & 1) * vq ** ((m >> 1) & 1) * wq ** ((m >> 2) & 1) for m in range(8)]
DIM = [1.0, 1.0, 1.0, dq, dq, dq]
D2 = 3 + 3 * dq * dq


def num(coords):
    return sum(float(Fraction(c)) * BASIS[m] for m, c in enumerate(coords) if c != "0")


def dual(a):
    A, c = divmod(a, 3)
    return 3 * A + ((-c) % 3 if A == 0 else c)


# ---------------------------------------------------------------- H3 data
H = json.load(open(ROOT / "B/results/r2/h3.json"))
N = np.zeros((6, 6, 6), dtype=int)
for a, b, c in H["N"]:
    N[a, b, c] = 1
F = np.zeros((6,) * 6)
for key, coords in H["F"].items():
    a, b, c, z, e, f = map(int, key)
    F[a, b, c, z, e, f] = num(coords)


def check_h3():
    worst_u = 0.0
    for a, b, c, z in itertools.product(range(6), repeat=4):
        es = [e for e in range(6) if N[a, b, e] and N[e, c, z]]
        fs = [f for f in range(6) if N[b, c, f] and N[a, f, z]]
        assert len(es) == len(fs)
        if not es:
            continue
        M = F[a, b, c, z][np.ix_(es, fs)]
        worst_u = max(worst_u, np.abs(M @ M.T - np.eye(len(es))).max())
        # zero outside the admissible block
        mask = np.ones((6, 6), bool)
        mask[np.ix_(es, fs)] = False
        assert np.abs(F[a, b, c, z][mask]).max() == 0
    # pentagon: F^{fcd}_e[g,l] F^{abl}_e[f,k] = sum_h F^{abc}_g[f,h] F^{ahd}_e[g,k] F^{bcd}_k[h,l]
    worst_p, count = 0.0, 0
    for a, b, c, d_, e in itertools.product(range(6), repeat=5):
        for f, g, k, l in itertools.product(range(6), repeat=4):
            if not (N[a, b, f] and N[f, c, g] and N[g, d_, e] and N[c, d_, l] and N[b, l, k] and N[a, k, e]):
                continue
            lhs = F[f, c, d_, e, g, l] * F[a, b, l, e, f, k]
            rhs = sum(F[a, b, c, g, f, h] * F[a, h, d_, e, g, k] * F[b, c, d_, k, h, l] for h in range(6))
            worst_p = max(worst_p, abs(lhs - rhs))
            count += 1
    return worst_u, worst_p, count


# ---------------------------------------------------------------- contacts
CON = json.load(open(ROOT / "D/results/contacts.json"))
CELL = json.load(open(ROOT / "D/results/cell.json"))
BW = [f"b{j}{x}" for j in range(6) for x in "cf"]  # interior wires, index 2j (colour), 2j+1 (flag)
AW = [f"a{j}{x}" for j in range(6) for x in "cf"]
WI = {w: i for i, w in enumerate(BW)}
EI = {w: i for i, w in enumerate(AW)}


def mat(M):
    out = np.zeros((4, 4), dtype=np.complex128)
    for i in range(4):
        for j in range(4):
            out[i, j] = num(M[i][j][:8]) + 1j * num(M[i][j][8:])
    return out


def load_contacts():
    by_t = {}
    for t, wire, kind, M in CON:
        by_t.setdefault(t, []).append((wire, kind, mat(M)))
    gates, tests, issues = [], {}, []
    for t in sorted(by_t):
        recs = by_t[t]
        ctl = [x for x in recs if x[1] == "control"]
        tgt = [x for x in recs if x[1] == "target"]
        fl = [x for x in recs if x[1] == "failure"]
        if ctl or tgt:
            if len(ctl) != 1 or len(tgt) != 1:
                issues.append(f"t={t}: {len(ctl)} controls {len(tgt)} targets")
                continue
            (cw, _, Mc), (kw, _, Mk) = ctl[0], tgt[0]
            if kw not in WI:
                issues.append(f"t={t}: target on non-boundary wire {kw}")
            if cw == kw:
                issues.append(f"t={t}: control == target")
            V = np.kron(Mc, np.eye(4)) + np.kron(np.eye(4), Mk)
            uerr = np.abs(V.conj().T @ V - np.eye(16)).max()
            if uerr > 1e-12:
                issues.append(f"t={t}: V not unitary {uerr:.2e}")
            if cw in EI and np.abs(Mc - np.diag(np.diag(Mc))).max() > 1e-14:
                issues.append(f"t={t}: exterior control {cw} not diagonal")
            gates.append((t, cw, Mc, kw, Mk))
        for wire, _, M in fl:
            if wire not in WI:
                issues.append(f"t={t}: failure on {wire}")
            if np.abs(M - M.conj().T).max() > 1e-13 or np.abs(M @ M - M).max() > 1e-13:
                issues.append(f"t={t}: failure on {wire} not a projector")
            tests.setdefault(t, []).append((wire, M))
    # path consistency with cell.json
    ctl_path = sorted(e[1] for e in CELL["path"] if e[0] == "controlled")
    if ctl_path != [g[0] for g in gates]:
        issues.append("controlled positions differ between cell.json and contacts.json")
    return gates, tests, issues


# ---------------------------------------------------------------- sparse propagation
SH = np.array([2 * k for k in range(12)], dtype=np.int64)


def apply_one(idx, col, amp, k, M):
    """(I x M on interior wire k) applied to sparse columns."""
    dig = (idx >> SH[k]) & 3
    base = idx - (dig << SH[k])
    oi, oc, oa = [], [], []
    for o in range(4):
        coef = M[o, dig]
        nz = coef != 0
        if nz.any():
            oi.append(base[nz] + (o << SH[k]))
            oc.append(col[nz])
            oa.append(amp[nz] * coef[nz])
    if not oi:
        return idx[:0], col[:0], amp[:0]
    return np.concatenate(oi), np.concatenate(oc), np.concatenate(oa)


def coalesce(idx, col, amp, tol=1e-14):
    key = col.astype(np.int64) * (1 << 24) + idx
    u, inv = np.unique(key, return_inverse=True)
    a = np.zeros(len(u), dtype=np.complex128)
    np.add.at(a, inv, amp)
    keep = np.abs(a) > tol
    u, a = u[keep], a[keep]
    return u & ((1 << 24) - 1), (u >> 24).astype(np.int64), a


def apply_gate(state, g, ext):
    idx, col, amp = state
    t, cw, Mc, kw, Mk = g
    parts = [apply_one(idx, col, amp, WI[kw], Mk)]
    if cw in EI:
        e = ext[EI[cw]]
        parts.append((idx, col, amp * Mc[e, e]))
    else:
        parts.append(apply_one(idx, col, amp, WI[cw], Mc))
    return coalesce(*(np.concatenate([p[i] for p in parts]) for i in range(3)))


def propagate(state, gates, ext, upto, reverse=False):
    seq = [g for g in gates if g[0] <= upto]
    if reverse:
        seq = [(t, cw, Mc.conj().T, kw, Mk.conj().T) for (t, cw, Mc, kw, Mk) in reversed(seq)]
    for g in seq:
        state = apply_gate(state, g, ext)
    return state


# ---------------------------------------------------------------- frame-tracked logical circuit
def polar(Y):
    u, _, vh = np.linalg.svd(Y)
    return u @ vh


def infer_frames(gates, drop_tol=1e-8):
    """Choose one-site frames Y_j (data independent) so that the represented gates stay sparse.

    For a controlled transition with current frames Yc, Yk:  m_c = Yc^† M_c Yc should be
    q(I - 2P) with P a diagonal 0/1 projector, m_k = Yk^† M_k Yk = i q B.  New frames
    Yc <- Yc (I - P + iP), Yk <- Yk q (I + iB).  The represented gate
    g = (Yc' x Yk')^† V (Yc x Yk) is computed exactly from the physical V, so the
    representation phi = Y^† psi is exact whatever frames are chosen; only sparsity depends on
    the choice (frames are re-unitarized by polar decomposition).  Exterior controls keep the identity frame and give target-only gates g(e).
    Entries below drop_tol (pure round-off of 0) are zeroed and their maximum is reported."""
    q = (1 - 1j) / 2
    Y = [np.eye(4, dtype=np.complex128) for _ in range(12)]
    out, dropped, nondiag = [], 0.0, 0
    for (t, cw, Mc, kw, Mk) in gates:
        k = WI[kw]
        Yk = Y[k]
        mk = Yk.conj().T @ Mk @ Yk
        Bm = mk / (1j * q)
        Yk_new = polar(Yk @ (q * (np.eye(4) + 1j * Bm)))
        if cw in EI:
            gs = []
            for e in range(4):
                g = Yk_new.conj().T @ (Mc[e, e] * np.eye(4) + Mk) @ Yk
                dropped = max(dropped, np.abs(g[np.abs(g) < drop_tol]).max(initial=0.0))
                g[np.abs(g) < drop_tol] = 0
                gs.append(g)
            out.append((t, "ext", EI[cw], k, gs))
        else:
            c = WI[cw]
            Yc = Y[c]
            mc = Yc.conj().T @ Mc @ Yc
            off = np.abs(mc - np.diag(np.diag(mc))).max()
            if off > 1e-10:
                nondiag += 1
                Yc_new = Yc
            else:
                Pd = np.real(np.diag(mc) / q)
                Pm = np.diag((1 - np.round(Pd)) / 2)
                Yc_new = polar(Yc @ (np.eye(4) - Pm + 1j * Pm))
            V = np.kron(Mc, np.eye(4)) + np.kron(np.eye(4), Mk)  # index (control, target)
            g = np.kron(Yc_new, Yk_new).conj().T @ V @ np.kron(Yc, Yk)
            dropped = max(dropped, np.abs(g[np.abs(g) < drop_tol]).max(initial=0.0))
            g[np.abs(g) < drop_tol] = 0
            out.append((t, "int", c, k, g))
            Y[c] = Yc_new
        Y[k] = Yk_new
    return out, Y, dropped, nondiag


def apply_two(idx, col, amp, c, k, g):
    dc = (idx >> SH[c]) & 3
    dk = (idx >> SH[k]) & 3
    din = 4 * dc + dk
    base = idx - (dc << SH[c]) - (dk << SH[k])
    oi, oc, oa = [], [], []
    for o in range(16):
        coef = g[o, din]
        nz = coef != 0
        if nz.any():
            oc_, ok_ = divmod(o, 4)
            oi.append(base[nz] + (oc_ << SH[c]) + (ok_ << SH[k]))
            oc.append(col[nz])
            oa.append(amp[nz] * coef[nz])
    if not oi:
        return idx[:0], col[:0], amp[:0]
    return coalesce(np.concatenate(oi), np.concatenate(oc), np.concatenate(oa))


def run_logical(state, lg, ext, reverse=False):
    seq = reversed(lg) if reverse else lg
    for (t, typ, c, k, g) in seq:
        if typ == "ext":
            m = g[ext[c]]
            if reverse:
                m = m.conj().T
            state = coalesce(*apply_one(*state, k, m))
        else:
            m = g.conj().T if reverse else g
            state = apply_two(*state, c, k, m)
    return state


def tip_success(tests, Y):
    """success projectors at level 450 in the final frame: Y^† (I - M) Y."""
    return [(WI[w], Y[WI[w]].conj().T @ (np.eye(4) - M) @ Y[WI[w]]) for (w, M) in tests[450]]


def decode_ext(ext):
    """physical exterior digits (12) -> physical labels a_0..a_5."""
    return [3 * (ext[2 * j + 1] % 2) + (0 if ext[2 * j] == 3 else ext[2 * j]) for j in range(6)]


def logical(bphys, aphys, use_dual):
    if not use_dual:
        return list(bphys), list(aphys)
    b = [dual(x) if j % 2 == 0 else x for j, x in enumerate(bphys)]
    a = [dual(x) if j % 2 == 1 else x for j, x in enumerate(aphys)]
    return b, a


def enc(bphys):
    idx = 0
    for j, lab in enumerate(bphys):
        f, c = divmod(lab, 3)
        idx += (c << SH[2 * j]) + (f << SH[2 * j + 1])
    return idx


def admissible(b, a):
    return all(N[b[j - 1], a[j], b[j]] for j in range(6))


def pnet(blist, a):
    """P_net block (MODEL eq. (1)) on the given admissible logical boundary words."""
    B = np.array(blist)
    n = len(B)
    X = np.zeros((n, n))
    for s in range(6):
        prod = np.ones((n, n))
        for j in range(6):
            # F^{s b_{j-1} a_j}_{b'_j}[b'_{j-1}, b_j], rows b', columns b
            prod *= F[s, B[None, :, j - 1], a[j], B[:, None, j], B[:, None, j - 1], B[None, :, j]]
        X += DIM[s] * prod
    return X / D2


def hom_dim(a):
    v = np.zeros(6)
    v[0] = 1
    for x in a:
        v = np.einsum("i,ij->j", v, N[:, x, :].astype(float))
    return int(round(v[0]))


def success_op(tests, t):
    return [(WI[w], np.eye(4) - M) for (w, M) in tests[t]]


def main_identity(ext, lg, Sfin, use_dual):
    aphys = decode_ext(ext)
    allb = list(itertools.product(range(6), repeat=6))
    adm_phys, adm_log = [], []
    for bp in allb:
        bl, al = logical(bp, aphys, use_dual)
        if admissible(bl, al):
            adm_phys.append(bp)
            adm_log.append(bl)
    _, al = logical([0] * 6, aphys, use_dual)
    n = len(adm_phys)
    hd = hom_dim(al)
    if n == 0:
        return dict(n=0, rank=0, hom=hd, err=0.0)
    P = pnet(adm_log, al)
    perr = max(np.abs(P - P.T).max(), np.abs(P @ P - P).max())
    idx = np.array([enc(bp) for bp in adm_phys], dtype=np.int64)
    col = np.arange(n, dtype=np.int64)
    st = (idx, col, np.ones(n, dtype=np.complex128))
    st = run_logical(st, lg, ext)
    for k, Sk in Sfin:
        st = coalesce(*apply_one(*st, k, Sk))
    i2, c2, a2 = st
    uq, row = np.unique(i2, return_inverse=True)
    A = sp.csr_matrix((a2, (row, c2)), shape=(len(uq), n))
    G = (A.conj().T @ A).toarray()
    err = np.abs(G - P).max()
    return dict(n=n, rank=round(np.trace(P)), hom=hd, err=err, perr=perr, support=len(i2))


def corner_check(gates, tests, use_dual):
    """six wires b0c b0f b5c b5f (interior) + a0 exterior; failure at 25 on clean words."""
    worst = 0.0
    for e0, e1 in itertools.product(range(4), repeat=2):
        ext = [0] * 12
        ext[0], ext[1] = e0, e1
        aphys = decode_ext(ext)
        cols, labs = [], []
        for b0, b5 in itertools.product(range(6), repeat=2):
            bp = [b0, 0, 0, 0, 0, b5]
            cols.append(enc(bp))
            bl, al = logical(bp, aphys, use_dual)
            labs.append(1 - N[bl[5], al[0], bl[0]])
        n = len(cols)
        st = (np.array(cols, dtype=np.int64), np.arange(n, dtype=np.int64), np.ones(n, dtype=np.complex128))
        st = propagate(st, gates, ext, 25)
        (k, Mfail), = [(WI[w], M) for (w, M) in tests[25]]
        st = coalesce(*apply_one(*st, k, Mfail))
        st = propagate(st, gates, ext, 25, reverse=True)
        i2, c2, a2 = st
        # project onto clean inputs (the 36 columns' own basis set)
        pos = {c: p for p, c in enumerate(cols)}
        Gm = np.zeros((n, n), dtype=np.complex128)
        for ii, cc, aa in zip(i2, c2, a2):
            if ii in pos:
                Gm[pos[ii], cc] += aa
        worst = max(worst, np.abs(Gm - np.diag(labs)).max())
    return worst


def full_clean(ext, lg, Sfin, use_dual):
    """all clean boundary inputs: dirty leakage of R K and violation of Q_5 in range(K R K)."""
    aphys = decode_ext(ext)
    allb = list(itertools.product(range(6), repeat=6))
    cleanset = {enc(bp): bp for bp in allb}
    idx = np.array(list(cleanset), dtype=np.int64)
    n = len(idx)
    q5ok = np.array([bool(N[logical(cleanset[int(i)], aphys, use_dual)[0][4],
                            logical(cleanset[int(i)], aphys, use_dual)[1][5],
                            logical(cleanset[int(i)], aphys, use_dual)[0][5]]) for i in idx])
    okset = set(idx[q5ok].tolist())
    leak, q5bad, total = 0.0, 0.0, 0
    chunk = 2048
    for s0 in range(0, n, chunk):
        sub = idx[s0:s0 + chunk]
        m = len(sub)
        st = (sub, np.arange(m, dtype=np.int64), np.ones(m, dtype=np.complex128))
        st = run_logical(st, lg, ext)
        for k, Sk in Sfin:
            st = coalesce(*apply_one(*st, k, Sk))
        st = run_logical(st, lg, ext, reverse=True)
        i2, c2, a2 = st
        total += len(i2)
        isclean = np.isin(i2, idx)
        if (~isclean).any():
            leak = max(leak, np.abs(a2[~isclean]).max())
        inq5 = np.isin(i2, np.fromiter(okset, dtype=np.int64))
        bad = isclean & ~inq5
        if bad.any():
            q5bad = max(q5bad, np.abs(a2[bad]).max())
        print(f"  full-clean chunk {s0 // chunk + 1}/{(n + chunk - 1) // chunk}: leak {leak:.1e} q5 {q5bad:.1e}",
              flush=True)
    return leak, q5bad, total


def sample_words(nrand, seed):
    rng = np.random.default_rng(seed)
    words = []
    # all-noninvertible exteriors (the dense sector), physical colour 0..2 and flag 1
    for cs in itertools.product(range(3), repeat=6):
        ext = []
        for c in cs:
            ext += [c, 1]
        words.append(("nonInv", ext))
    for _ in range(nrand):
        labs = rng.integers(0, 6, 6)
        ext = []
        for x in labs:
            f, c = divmod(int(x), 3)
            ext += [c, f]
        words.append(("rand", ext))
    for _ in range(max(1, nrand // 10)):  # dirty exterior spares: c=3 or f in {2,3}
        ext = [int(x) for x in rng.integers(0, 4, 12)]
        words.append(("dirty", ext))
    return words


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nrand", type=int, default=300)
    ap.add_argument("--seed", type=int, default=20261221)
    ap.add_argument("--full", type=int, default=2)
    ap.add_argument("--no-dual", action="store_true")
    ap.add_argument("--adverse", choices=["none", "drop", "perturb"], default="none")
    ap.add_argument("--skip-h3", action="store_true")
    ap.add_argument("--max-words", type=int, default=0)
    args = ap.parse_args()
    use_dual = not args.no_dual
    t0 = time.time()
    if not args.skip_h3:
        wu, wp, cnt = check_h3()
        print(f"h3: unitarity {wu:.2e}; pentagon {cnt} equations, max residual {wp:.2e}", flush=True)
    gates, tests, issues = load_contacts()
    print(f"contacts: {len(gates)} controlled transitions, tests at {sorted(tests)} "
          f"({sum(len(v) for v in tests.values())}), issues: {issues or 'none'}", flush=True)
    if args.adverse == "drop":
        tdrop = gates[200][0]
        gates = [g for g in gates if g[0] != tdrop]
        print(f"ADVERSE: dropped the controlled transition at t={tdrop} (gate index 200)")
    elif args.adverse == "perturb":
        th = 0.05
        rot = np.array([[np.cos(th), -np.sin(th), 0, 0], [np.sin(th), np.cos(th), 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]])
        tpert = gates[140][0]
        gates = [(t, cw, Mc, kw, (rot @ Mk @ rot.T) if t == tpert else Mk) for (t, cw, Mc, kw, Mk) in gates]
        print(f"ADVERSE: rotated the target matrix at t={tpert} (gate index 140) by 0.05 rad")
    cerr = corner_check(gates, tests, use_dual)
    print(f"first corner: max |K U25^† M U25 K - K(1-Q0)| = {cerr:.2e}", flush=True)
    lg, Yfin, dropped, nondiag = infer_frames(gates)
    Sfin = tip_success(tests, Yfin)
    nnz = sum(int((np.abs(g[0] if isinstance(g, list) else g) > 0).sum()) for (_, _, _, _, g) in lg)
    print(f"frames: {nondiag} controls not diagonal in the inferred frame; max dropped round-off {dropped:.1e}; "
          f"represented-gate nonzeros {nnz}", flush=True)
    words = sample_words(args.nrand, args.seed)
    if args.max_words:
        words = words[: args.max_words]
    worst, worst_p, ranks, mism = 0.0, 0.0, {}, 0
    for i, (kind, ext) in enumerate(words):
        res = main_identity(ext, lg, Sfin, use_dual)
        worst = max(worst, res["err"])
        worst_p = max(worst_p, res.get("perr", 0.0))
        ranks[res["rank"]] = ranks.get(res["rank"], 0) + 1
        if res["rank"] != res["hom"]:
            mism += 1
        if (i + 1) % 50 == 0 or i == len(words) - 1:
            rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 30
            print(f"[{i + 1}/{len(words)}] worst |Pi R Pi - P_net| = {worst:.2e}; P_net projector {worst_p:.2e}; "
                  f"rank != Hom: {mism}; ranks {dict(sorted(ranks.items()))}; {time.time() - t0:.0f}s; rss {rss:.2f} GB",
                  flush=True)
    for kind, ext in words[: args.full]:
        leak, q5, sz = full_clean(ext, lg, Sfin, use_dual)
        print(f"full clean ({kind} {ext}): dirty leakage of R K {leak:.2e}; Q5 violation {q5:.2e}; support {sz}",
              flush=True)
    print(f"done {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    sys.exit(main())
