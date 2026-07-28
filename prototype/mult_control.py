"""mult_control: the D3.2 genuine-N=2 positive control -- Rep(A4) as an exact spec@v2.

Rep(A4) is the minimal-effort genuinely-matrix-valued braided fusion category: rank 4
(irreps 1, 1', 1'', 3 of the alternating group A4), with
3 (x) 3 = 1 + 1' + 1'' + 2*3 -- a true N^{33}_3 = 2 channel.  Being Rep of a finite
group, its pentagon holds by theorem and its braiding is the symmetric tensor-factor
flip.  This writer constructs the associator and flip-braiding coordinates numerically
from EXPLICIT representation matrices (deterministic seeded intertwiner bases; 60-digit
mpmath), recognises every entry to an exact algebraic number
(recognize_minpoly_hp), and emits a spec@v2 whose independent matrix pentagon and
hexagon verification is the positive control.  A wrong index contraction on genuinely
matrix-valued data breaks those equations, so PROVED validates checker and construction
against independent representation-theoretic input.

Conventions match the spec@v2 contract exactly: [F^{abc}_d]_{(e,al,be),(f,ga,de)} with
the LEFT tree expanded in the RIGHT tree basis, L_{(e,al,be)} = sum F * R_{(f,ga,de)};
unit-slot blocks are NOT emitted (the checker supplies the identity; canonical scalar
unit intertwiners make that exact, independent of the non-unit gauge choices here).

CLI: python3 mult_control.py <out.spec.json>
"""
import json
import sys

import mpmath
from mpmath import mp, mpc, matrix, sqrt, exp, pi, mpf

import db_numeric_categories as DNC
import db_schema as DBS

mp.dps = 60
W = exp(2j * pi / 3)                                       # omega, the cube root of unity

# ---- A4 via generators r=(123), s=(12)(34) in the four irreps ----
R3 = matrix([[0, 0, 1], [1, 0, 0], [0, 1, 0]])             # cyclic coordinate rotation
S3 = matrix([[1, 0, 0], [0, -1, 0], [0, 0, -1]])           # double transposition
REPS = {
    "1": (matrix([[1]]), matrix([[1]])),
    "1p": (matrix([[W]]), matrix([[1]])),
    "1pp": (matrix([[W ** 2]]), matrix([[1]])),
    "3": (R3, S3),
}
LABELS = ["1", "1p", "1pp", "3"]
DIM = {"1": 1, "1p": 1, "1pp": 1, "3": 3}


def _words():
    """The 12 elements of A4 as generator words, enumerated on the FAITHFUL 3-dim rep
    (so that every rep evaluates the SAME group element list -- the averaging in
    _intertwiners zips across reps and requires synchronized element order)."""
    r, s = REPS["3"]
    def key(m):
        return tuple(mp.nstr(m[i, j], 25) for i in range(3) for j in range(3))
    ident = matrix([[1 if i == j else 0 for j in range(3)] for i in range(3)])
    seen = {key(ident): (ident, ())}
    frontier = [(ident, ())]
    while frontier:
        new = []
        for m, w in frontier:
            for gname, g in (("r", r), ("s", s)):
                p = m * g
                k = key(p)
                if k not in seen:
                    seen[k] = (p, w + (gname,))
                    new.append((p, w + (gname,)))
        frontier = new
    assert len(seen) == 12, len(seen)
    return [w for _, w in seen.values()]


WORDS = _words()


def _images(a):
    r, s = REPS[a]
    ident = matrix([[1 if i == j else 0 for j in range(r.rows)] for i in range(r.rows)])
    out = []
    for w in WORDS:
        m = ident
        for g in w:
            m = m * (r if g == "r" else s)
        out.append(m)
    return out


GROUPS = {a: _images(a) for a in LABELS}


def _kron(A, B):
    m = matrix(A.rows * B.rows, A.cols * B.cols)
    for i in range(A.rows):
        for j in range(A.cols):
            for k in range(B.rows):
                for l in range(B.cols):
                    m[i * B.rows + k, j * B.cols + l] = A[i, j] * B[k, l]
    return m


def _dag(M):
    out = matrix(M.cols, M.rows)
    for i in range(M.rows):
        for j in range(M.cols):
            out[j, i] = mp.conj(M[i, j])
    return out


def _flip(da, db):
    """The canonical V_a tensor V_b -> V_b tensor V_a permutation matrix."""
    out = matrix(db * da, da * db)
    for i in range(da):
        for j in range(db):
            out[j * da + i, i * db + j] = 1
    return out


def _hs(A, B):
    """Hilbert-Schmidt <A,B> = tr(B^dag A)."""
    t = mpc(0)
    for i in range(A.rows):
        for j in range(A.cols):
            t += A[i, j] * mp.conj(B[i, j])
    return t


def _intertwiners(a, b, c, want):
    """Basis of Hom(V_a (x) V_b, V_c): averaged seeded maps, Gram-Schmidt -- EXCEPT the
    unit slots: T^{1a,a} and T^{a1,a} are the CANONICAL scale-1 identity isos (the
    checker's unit-slot-identity convention FIXES their gauge; GS-normalizing them to
    I/sqrt(d) was an illegal gauge that broke every pentagon threading a unit internal)."""
    da, db, dc = DIM[a], DIM[b], DIM[c]
    if a == "1" or b == "1":
        assert c == (b if a == "1" else a) and dc == da * db
        return [_eye(dc)]
    Gab = [_kron(x, y) for x, y in zip(GROUPS[a], GROUPS[b])]
    Gc = GROUPS[c]
    basis = []
    # STRUCTURED seeds (elementary matrices, deterministic order): the averaged
    # intertwiner then has entries in Q(omega); Gram-Schmidt adds at most square roots,
    # keeping every F entry low-degree for the recognizer (random seeds gave a messy
    # high-degree gauge that recognition mostly rejected).
    for seed in range(dc * da * db):
        M0 = matrix(dc, da * db)
        M0[seed // (da * db), seed % (da * db)] = 1
        T = matrix(dc, da * db)
        for gc, gab in zip(Gc, Gab):
            T += _dag(gc) * M0 * gab
        T = T / 12
        for B in basis:                                    # Gram-Schmidt against found ones
            T = T - B * _hs(T, B)
        n = sqrt(_hs(T, T).real)
        if n > mpf("1e-20"):
            basis.append(T / n)
        if len(basis) == want:
            break
    return basis


def _nmult(a, b, c):
    """N^{ab}_c by character inner product."""
    t = mpc(0)
    for ga, gb, gc in zip(GROUPS[a], GROUPS[b], GROUPS[c]):
        cha = sum(ga[i, i] for i in range(ga.rows))
        chb = sum(gb[i, i] for i in range(gb.rows))
        chc = sum(gc[i, i] for i in range(gc.rows))
        t += cha * chb * mp.conj(chc)
    n = t.real / 12
    ni = int(mp.nint(n))
    assert abs(n - ni) < mpf("1e-30")
    return ni


def build():
    N = {}
    for a in LABELS:
        for b in LABELS:
            for c in LABELS:
                n = _nmult(a, b, c)
                if n:
                    N[(a, b, c)] = n
    assert N[("3", "3", "3")] == 2, "the genuine multiplicity channel"
    T = {}                                                 # (a,b,c) -> orthonormal intertwiner list
    for (a, b, c), n in N.items():
        T[(a, b, c)] = _intertwiners(a, b, c, n)
        assert len(T[(a, b, c)]) == n, (a, b, c, n)
    F = {}
    nonunit = [x for x in LABELS if x != "1"]
    unrec = []
    for a in nonunit:
        for b in nonunit:
            for c in nonunit:
                for d in LABELS:
                    # left basis maps V_a (x) V_b (x) V_c -> V_d ; right likewise
                    lefts, rights = [], []
                    for e in LABELS:
                        for al, Te in enumerate(T.get((a, b, e), []), 1):
                            for be, Td in enumerate(T.get((e, c, d), []), 1):
                                lefts.append(((e, al, be), Td * _kron(Te, _eye(DIM[c]))))
                    for f in LABELS:
                        for ga, Tf in enumerate(T.get((b, c, f), []), 1):
                            for de, Td in enumerate(T.get((a, f, d), []), 1):
                                rights.append(((f, ga, de), Td * _kron(_eye(DIM[a]), Tf)))
                    if not lefts:
                        continue
                    assert len(lefts) == len(rights), (a, b, c, d)
                    # F: L = sum_R F * R  with orthonormal-ish rights -> solve via Gram
                    nR = len(rights)
                    G = matrix(nR, nR)
                    for i, (_, Ri) in enumerate(rights):
                        for j, (_, Rj) in enumerate(rights):
                            G[i, j] = _hs(Rj, Ri)
                    for (lk, L) in lefts:
                        rhs = matrix(nR, 1)
                        for i, (_, Ri) in enumerate(rights):
                            rhs[i] = _hs(L, Ri)
                        sol = mpmath.lu_solve(G, rhs)
                        for i, (rk, _) in enumerate(rights):
                            val = sol[i]
                            key = "|".join([a, b, c, d, lk[0], rk[0],
                                            str(lk[1]), str(lk[2]), str(rk[1]), str(rk[2])])
                            # the contract (v1 convention lifted): EVERY in-box entry is
                            # explicit, exact zeros included -- absence means "not
                            # computed", never "zero"
                            if abs(val) < mpf("1e-40"):
                                F[key] = {"rat": [0, 1]}
                                continue
                            rec = DNC.recognize_minpoly_hp(mp.nstr(val.real, 55), mp.nstr(val.imag, 55))
                            if rec is None:
                                unrec.append("F[%s]" % key)
                            else:
                                F[key] = rec

    # Coordinate the independently known symmetric braiding.  With projection
    # intertwiners T^{ab}_{alpha}: V_a tensor V_b -> V_c, the public R
    # convention is
    #
    #   T^{ab}_{alpha}
    #     = sum_beta R^{ab}_c[alpha,beta]
    #         T^{ba}_{beta} compose flip_{a,b}.
    #
    # Hence a basis change T' = U T gives R' = U_ab R U_ba^-1, exactly the
    # spec@v2/source-row--target-column convention.
    R = {}
    Rnum = {}
    for (a, b, c), n in sorted(N.items()):
        if a == "1" or b == "1":
            continue
        assert N[(b, a, c)] == n
        flipped = [
            Tba * _flip(DIM[a], DIM[b])
            for Tba in T[(b, a, c)]]
        G = matrix(n, n)
        for i, Si in enumerate(flipped):
            for j, Sj in enumerate(flipped):
                G[i, j] = _hs(Sj, Si)
        block = matrix(n, n)
        for alpha, Tab in enumerate(T[(a, b, c)]):
            rhs = matrix(n, 1)
            for beta, Sbeta in enumerate(flipped):
                rhs[beta] = _hs(Tab, Sbeta)
            sol = mpmath.lu_solve(G, rhs)
            for beta in range(n):
                val = sol[beta]
                block[alpha, beta] = val
                key = "|".join(
                    [a, b, c, str(alpha + 1), str(beta + 1)])
                if abs(val) < mpf("1e-40"):
                    R[key] = {"rat": [0, 1]}
                    continue
                rec = DNC.recognize_minpoly_hp(
                    mp.nstr(val.real, 55),
                    mp.nstr(val.imag, 55))
                if rec is None:
                    unrec.append("R[%s]" % key)
                else:
                    R[key] = rec
        Rnum[(a, b, c)] = block

    # The construction is symmetric, so double flip is exactly the identity.
    # Check this at the high-precision proposal layer before exact recognition;
    # the Julia hexagon checker remains the authority.
    for (a, b, c), block in Rnum.items():
        double = block * Rnum[(b, a, c)]
        error = max(
            abs(double[i, j] - (1 if i == j else 0))
            for i in range(double.rows)
            for j in range(double.cols))
        assert error < mpf("1e-40"), (a, b, c, error)

    doc = {"schema": DBS.SPEC_V2, "ring": "A4_REP", "cat": "control",
           "labels": LABELS, "unit": "1",
           "N": [[a, b, c, n] for (a, b, c), n in sorted(N.items())],
           "F": F, "R": R, "unrecognised": unrec, "multiplicity_free": False}
    return doc


def _eye(n):
    return matrix([[1 if i == j else 0 for j in range(n)] for i in range(n)])


def main():
    out = sys.argv[1]
    doc = build()
    DBS.validate_spec_v2(doc)                              # producer-authoritative
    json.dump(doc, open(out, "w"), sort_keys=True)
    print(json.dumps({"ring": doc["ring"], "nF": len(doc["F"]),
                      "nR": len(doc["R"]),
                      "unrecognised": len(doc["unrecognised"]),
                      "mult_channels": [r for r in doc["N"] if r[3] > 1]}))


if __name__ == "__main__":
    main()
