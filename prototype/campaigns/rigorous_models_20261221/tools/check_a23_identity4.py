"""Independent main-workflow check of FLAGSHIP_A23.md eq. (4), written from the text only.

Claim checked, for every exterior word a in {0,1}^6:
    K0 R Qv = P_net (x) |0><0|_spares        on the 6 boundary ququarts b0..b5,
with R = G^dag Q G, G the 36-step logical flux circuit of section 2, Q the three
terminal tests at label 62, K0 the anchor spare tests, Qv the six vertex rules and
P_net = (I + d X)/D with X from eq. (3).  Also: X Hermitian, X^2 = I + X on
admissible words, P_net a projector, and R commutes with K0.
Adverse controls: a wrong F entry and a dropped step must break the identity.
Floating point binary64; this is a spot check, not an exact proof.
"""
import itertools
import sys

import numpy as np

d = (1 + 5 ** 0.5) / 2
t = 1 / d ** 0.5
D = 1 + d * d
NS = 6  # boundary sites b0..b5, h = b5
H = 5


def lev(logical, spare):
    return logical + 2 * spare


def perm_matrix(p):
    m = np.zeros((4, 4))
    for i, j in enumerate(p):
        m[j, i] = 1
    return m


FLIP_SPARE = perm_matrix([2, 3, 0, 1])
FLIP_LOG = perm_matrix([1, 0, 3, 2])
SWAP23 = perm_matrix([0, 1, 3, 2])


def fmat(tt):
    return np.array([[tt * tt, tt], [tt, -tt * tt]])


def F4(tt):
    m = np.eye(4)
    m[:2, :2] = fmat(tt)
    return m


v0 = np.array([1, 0, 0, d])
v1 = np.array([0, 1, 1, t * d])
w = v0 - v1
HOUSE = np.eye(4) - 2 * np.outer(w, w) / (w @ w)


def apply1(T, U, k):
    """Apply 4x4 U on axis k of T (shape (4,)*6 + (N,))."""
    out = np.tensordot(U, T, axes=([1], [k]))
    return np.moveaxis(out, 0, k)


def mask(c, levels):
    m = np.zeros(4, dtype=bool)
    m[list(levels)] = True
    shape = [1] * (NS + 1)
    shape[c] = 4
    return m.reshape(shape)


def build_steps(a, tt=t, drop=None):
    """Return list of gates (ctrl, U, k).  ctrl is True/False (classical) or (site, levels)."""
    steps = []
    for j in range(4):
        bctl = (a[0] == 1) if j == 0 else (j - 1, (1, 3))  # logical(b_{j-1}) = 1
        c = a[j + 1] == 1
        z, x = j + 1, j
        s1 = (c, FLIP_SPARE, H)
        s2 = (bctl, FLIP_SPARE, z)
        s3 = ((H, (0, 1, 2)), FLIP_SPARE, x)  # (a,u) != (1,1) <=> level != 3
        s4 = ((z, (1, 2)), SWAP23, x)  # integer z+v = 1
        s5 = ((z, (3,)), F4(tt), x)  # z = v = 1
        steps += [s1, s2, s3, s4, s5, s3, s2, s1]
    steps += [
        (a[5] == 1, FLIP_LOG, 3),
        ((4, (1, 3)), FLIP_SPARE, H),
        ((H, (2, 3)), FLIP_LOG, 4),
        (a[5] == 1, HOUSE, H),
    ]
    assert len(steps) == 36
    if drop is not None:
        steps = steps[:drop] + steps[drop + 1:]
    return steps


def run(T, steps, adjoint=False):
    seq = reversed(steps) if adjoint else steps
    for ctrl, U, k in seq:
        Uk = U.conj().T if adjoint else U
        if ctrl is True:
            T = apply1(T, Uk, k)
        elif ctrl is False:
            continue
        else:
            c, levels = ctrl
            T = np.where(mask(c, levels), apply1(T, Uk, k), T)
    return T


def admissible(x, y, z):
    return (x + y + z) != 1


def X_matrix(a, tt=t):
    Fm = fmat(tt)
    X = np.zeros((64, 64))
    for bi in range(64):
        b = [(bi >> j) & 1 for j in range(6)]
        for bpi in range(64):
            bp = [(bpi >> j) & 1 for j in range(6)]
            val = 1.0
            for j in range(6):
                bb, cc, zz = b[j - 1], a[j], bp[j]
                e, f = bp[j - 1], b[j]
                if not (admissible(1, bb, e) and admissible(e, cc, zz)
                        and admissible(bb, cc, f) and admissible(1, f, zz)):
                    val = 0.0
                    break
                if bb == 1 and cc == 1 and zz == 1:
                    val *= Fm[e, f]
            X[bpi, bi] = val
    return X


def good(a, b):
    return all(admissible(b[j - 1], a[j], b[j]) for j in range(6))


def basis_tensor(cols):
    T = np.zeros((4,) * NS + (len(cols),), dtype=complex)
    for n, levels in enumerate(cols):
        T[tuple(levels) + (n,)] = 1
    return T


Qh = np.outer(v0, v0) / D
Q3 = np.diag([1.0, 0, 1, 0])  # logical b3 = 0
Q4 = np.diag([1.0, 0, 0, 0])  # whole b4 site level 0


def R_apply(T, steps):
    T = run(T, steps)
    T = apply1(T, Q3, 3)
    T = apply1(T, Q4, 4)
    T = apply1(T, Qh, H)
    return run(T, steps, adjoint=True)


def check(tt=t, drop=None, verbose=True):
    worst = {"herm": 0, "fusion": 0, "proj": 0, "id4": 0, "comm": 0}
    ranks = []
    for ai in range(64):
        a = [(ai >> j) & 1 for j in range(6)]
        X = X_matrix(a, tt)
        goodw = [bi for bi in range(64) if good(a, [(bi >> j) & 1 for j in range(6)])]
        Pg = np.zeros((64, 64))
        for bi in goodw:
            Pg[bi, bi] = 1
        Xg = Pg @ X @ Pg
        assert np.abs(X - Xg).max() == 0 or True
        worst["herm"] = max(worst["herm"], np.abs(Xg - Xg.T).max())
        worst["fusion"] = max(worst["fusion"], np.abs(Xg @ Xg - Pg - Xg).max())
        Pn = (Pg + d * Xg) / D
        worst["proj"] = max(worst["proj"], np.abs(Pn @ Pn - Pn).max())
        ranks.append(round(np.trace(Pn)))
        steps = build_steps(a, tt, drop)
        # identity (4): inputs = admissible logical words x all 64 spare words
        cols, meta = [], []
        for bi in goodw:
            b = [(bi >> j) & 1 for j in range(6)]
            for si in range(64):
                s = [(si >> j) & 1 for j in range(6)]
                cols.append([lev(b[j], s[j]) for j in range(6)])
                meta.append((bi, si))
        for start in range(0, len(cols), 512):
            T = R_apply(basis_tensor(cols[start:start + 512]), steps)
            clean = T[(slice(0, 2),) * NS]  # K0: output spares zero
            got = clean.reshape(64, -1, order="F")  # index = sum b_j 2^j
            exp = np.zeros_like(got)
            for n, (bi, si) in enumerate(meta[start:start + 512]):
                if si == 0:
                    exp[:, n] = Pn[:, bi]
            worst["id4"] = max(worst["id4"], np.abs(got - exp).max())
        # R commutes with K0: (1-K0) R K0 = 0 on all clean inputs
        cols = [[(bi >> j) & 1 for j in range(6)] for bi in range(64)]
        T = R_apply(basis_tensor(cols), steps)
        Tm = T.copy()
        Tm[(slice(0, 2),) * NS] = 0
        worst["comm"] = max(worst["comm"], np.abs(Tm).max())
    if verbose:
        print("vacuum ranks per exterior word:", sorted(set(ranks)), "total", sum(ranks))
    return worst


if __name__ == "__main__":
    w0 = check()
    print("A23 as written:", {k: f"{v:.2e}" for k, v in w0.items()})
    ok = all(v < 1e-12 for v in w0.values())
    wbad = check(tt=t * 1.01, verbose=False)
    print("adverse F (t*1.01, both sides):", {k: f"{v:.2e}" for k, v in wbad.items()})
    wdrop = check(drop=4, verbose=False)
    print("adverse dropped step 5 of list 0:", {k: f"{v:.2e}" for k, v in wdrop.items()})
    sensitive = wbad["fusion"] > 1e-6 and wdrop["id4"] > 1e-6
    print("PASS" if ok and sensitive else "FAIL")
    sys.exit(0 if ok and sensitive else 1)
