"""Exact Gamma(2) coefficient system and a genuine full-sector witness.

Verifies the degree-four modular identities symbolically and checks the
c=16,n=10 tensor-square witness by an integer Walsh transform on 2^20
labels. This does not search or exclude n=11.
"""
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

import numpy as np
import sympy as sp

from series import basic_forms, eta_inverse, mul, power

ROOT = Path(__file__).resolve().parents[1]


def slash_matrix(k):
    x, y = sp.symbols("x y")
    d = 2*k
    return sp.Matrix([[sp.expand((x/sp.Integer(2)-y/16)**j * (-12*x-y/2)**(d-j)).coeff(x, i).coeff(y, d-i)
                       for j in range(d+1)] for i in range(d+1)])


def parity(values):
    out = np.zeros_like(values)
    work = values.copy()
    while np.any(work):
        out ^= work & 1
        work >>= 1
    return out


def labels(n):
    z = np.arange(4**n, dtype=np.int64)
    g, h = z & (2**n-1), z >> n
    return g, h, parity(g & h)


def fourier(v, n):
    """Unnormalised symplectic Fourier transform: (-1)^(g.h'+h.g')."""
    a = v.copy().astype(np.int64)
    step = 1
    while step < len(a):
        blocks = a.reshape(-1, 2*step)
        left, right = blocks[:, :step].copy(), blocks[:, step:].copy()
        blocks[:, :step] = left + right
        blocks[:, step:] = left - right
        step *= 2
    z = np.arange(len(a), dtype=np.int64)
    swapped = ((z & (2**n-1)) << n) | (z >> n)
    return a[swapped]


def c16_witness():
    n, N = 10, 1024
    g, h, q = labels(n)
    # Orthogonal direct sum H^5 + H^5. Each c=8 seed has 496 odd labels.
    gl, hl, gr, hr = g & 31, h & 31, g >> 5, h >> 5
    ql, qr = parity(gl & hl), parity(gr & hr)
    zl, zr = (gl == 0) & (hl == 0), (gr == 0) & (hr == 0)
    p = ((ql == 1) & zr).astype(np.int64) + ((qr == 1) & zl).astype(np.int64)
    r = ((ql == 1) & (qr == 1)).astype(np.int64)
    r += 8 * (((ql == 0) & ~zl & zr) | ((qr == 0) & ~zr & zl))
    b2 = r.copy()
    b2[0] = -112
    e0 = np.zeros(4**n, dtype=np.int64)
    e0[0] = 1
    singular = (q == 0).astype(np.int64)
    fp = fourier(p, n)
    rhs = 8*N*e0 + (N//2)*p + (N//16)*b2 - 32*singular
    assert np.array_equal(fp, rhs)
    assert np.all(p[q == 0] == 0) and np.all(r[q == 1] == 0)
    assert int(p.sum()) == N-32
    assert int(r.sum()) == 248*(N+2)
    b3 = (2**(13-n))*(q == 1).astype(np.int64) - 64*p
    b4 = (2**(16-n))*singular - 4096*e0 - 64*b2
    b = [e0, p, b2, b3, b4]
    P = slash_matrix(2)
    scale = 65536
    PP = np.asarray(P*scale, dtype=np.int64)
    # Check EVERY vector coefficient of the complete modular S law.
    for i in range(5):
        lhs = scale * fourier(b[i], n)
        rhs = N * sum((int(PP[i,j])*b[j] for j in range(5)), np.zeros_like(e0))
        assert np.array_equal(lhs, rhs)
    return dict(c=16, n=n, labels_checked=len(p), all_five_modular_coefficients_checked=True,
                vacuum_weight_one=0, half_weight_multiplicity_sum=int(p.sum()),
                nonvacuum_weight_one_sum=int(r.sum()),
                half_weight_distribution={str(int(a)): int(b) for a,b in zip(*np.unique(p, return_counts=True))},
                p_sha256=hashlib.sha256(p.tobytes()).hexdigest(),
                source="Tensor square of V_{sqrt(2)E8}^+, not a new VOA")


def positive_basis_identities():
    m = 64
    C, x = basic_forms(m)
    D = power(x, 2)
    etainv = eta_inverse(16, m)
    c2minus = [a-64*b for a,b in zip(power(C, 2), D)]
    qleft = mul(mul(D, c2minus), etainv)
    # q^(2/3) eta(2tau)^8 / eta(tau)^8 = q prod(1+q^j)^8.
    qright = [1]+[0]*m
    from math import comb
    for j in range(1, m//2+1):
        factor = [0]*(m+1)
        for r in range(min(8,m//(2*j))+1):
            factor[2*j*r] = comb(8,r)
        qright = mul(qright, factor)
    qright = [0,0]+qright[:-2]
    assert qleft == qright
    rleft = mul(mul(mul(x, C), c2minus), etainv)
    rright = [0]+mul(C, eta_inverse(4,m))[:-1]
    assert rleft == rright
    return dict(cutoff_weight=m//2, eta_quotient_identity_checked=True, odd_basis_identity_checked=True)


def orbit_check(n):
    g, h, q = labels(n)
    sizes = [1, (2**n-1)*(2**n+2)//2, 2**n*(2**n-1)//2]
    mask = [(g == 0) & (h == 0), (q == 0) & ((g != 0) | (h != 0)), q == 1]
    reps = [np.flatnonzero(v)[0] for v in mask]
    N = 2**n
    expected = [[1,sizes[1],sizes[2]], [1,N//2-1,-N//2], [1,-N//2-1,N//2]]
    for i,a in enumerate(reps):
        sign = 1-2*parity((g & h[a]) ^ (h & g[a]))
        assert [int(sign[v].sum()) for v in mask] == expected[i]
    return dict(n=n, orbit_sizes=sizes, unnormalised_S=expected)


def main():
    matrices, bounds = [], []
    for k in range(1, 6):
        p = slash_matrix(k)
        t = sp.diag(*[(-1)**j for j in range(2*k+1)])
        assert p*p == sp.eye(2*k+1)
        assert (p*t)**3 == sp.eye(2*k+1)
        assert list(p[0,:]) == [sp.Rational(1,2**(2*k+3*j)) for j in range(2*k+1)]
        matrices.append(dict(c=8*k, S=[[str(z) for z in p.row(i)] for i in range(2*k+1)]))
        bounds.append(dict(c=8*k, largest_odd_cusp_denominator=str(2**(8*k-3)), n_upper=8*k-3))
    out = dict(modular_matrices=matrices, integrality_bounds=bounds,
               orbit_checks=[orbit_check(n) for n in range(1,5)],
               positive_basis_checks=positive_basis_identities(), witness=c16_witness(),
               unresolved="Integer nonnegative Fourier feasibility at c=16,n=11; and the analogous higher-charge systems. No integer search is claimed.")
    (ROOT/"results/full_sector.json").write_text(json.dumps(out,indent=2)+"\n")
    print(json.dumps({"integrality_bounds":bounds,"witness":out["witness"],"positive_basis_checks":out["positive_basis_checks"]},indent=2))


if __name__ == "__main__":
    main()
