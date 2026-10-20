"""Exact GF(2) arithmetic. Integers encode rows, low bit = coordinate 0."""
from itertools import combinations


def parity(x):
    return x.bit_count() & 1


def bits(x, n):
    return [(x >> j) & 1 for j in range(n)]


def pack(row):
    return sum((int(x) & 1) << j for j, x in enumerate(row))


def echelon(rows):
    piv = {}
    for x in rows:
        x = int(x)
        while x:
            j = x.bit_length() - 1
            if j in piv:
                x ^= piv[j]
            else:
                piv[j] = x
                break
    return [piv[j] for j in sorted(piv)]


def rank(rows):
    return len(echelon(rows))


def reduce(x, basis):
    for v in reversed(basis):
        if x >> (v.bit_length() - 1) & 1:
            x ^= v
    return x


def span(basis):
    out = [0]
    for v in basis:
        out += [x ^ v for x in out]
    return out


def nullspace(rows, n):
    eq = echelon(rows)
    piv = {v.bit_length() - 1 for v in eq}
    out = []
    for j in range(n):
        if j in piv:
            continue
        v = 1 << j
        for row in eq:
            if parity(v & row):
                v ^= 1 << (row.bit_length() - 1)
        out.append(v)
    return out


def affine_solve(equations, n, certificate=False):
    """Equations are (coefficient mask, RHS). Return exact affine solution."""
    piv = {}
    for i, (row, rhs) in enumerate(equations):
        row, rhs = int(row), int(rhs)
        trace = (1 << i) if certificate else 0
        while row:
            j = row.bit_length() - 1
            if j not in piv:
                piv[j] = (row, rhs, trace)
                break
            a, b, tr = piv[j]
            row ^= a
            rhs ^= b
            trace ^= tr
        if not row and rhs:
            return {"consistent": False, "coefficient_rank_so_far": len(piv),
                    "contradiction_rows": [j for j in range(i + 1) if trace >> j & 1]}
    particular = 0
    for j in sorted(piv):
        row, rhs, _ = piv[j]
        if parity(row & particular) != rhs:
            particular ^= 1 << j
    ker = nullspace([piv[j][0] for j in sorted(piv)], n)
    return {"consistent": True, "rank": len(piv), "dimension": len(ker),
            "particular": particular, "kernel": ker}


def quadratic_index(gram):
    """Witt index of q(x)=x G x^T/2 mod 2 on an arbitrary integral even Gram.

    Symplectic elimination and the Arf invariant, including an odd radical.
    """
    n = len(gram)
    polar = [pack(row) for row in gram]
    qdiag = [(int(gram[i][i]) // 2) & 1 for i in range(n)]
    def bil(x, y):
        ans = 0
        while x:
            lsb = x & -x
            ans ^= parity(polar[lsb.bit_length() - 1] & y)
            x ^= lsb
        return ans
    def q(x):
        ans, old = 0, 0
        while x:
            lsb = x & -x
            i = lsb.bit_length() - 1
            ans ^= qdiag[i] ^ parity(polar[i] & old)
            old ^= lsb
            x ^= lsb
        return ans
    basis = [1 << i for i in range(n)]
    arf, planes = 0, 0
    while True:
        pair = next(((i, j) for i, j in combinations(range(len(basis)), 2)
                     if bil(basis[i], basis[j])), None)
        if pair is None:
            break
        i, j = pair
        x, y = basis[i], basis[j]
        arf ^= q(x) & q(y)
        planes += 1
        basis = [v ^ (x if bil(v, y) else 0) ^ (y if bil(v, x) else 0)
                 for h, v in enumerate(basis) if h not in pair]
    odd = any(q(x) for x in basis)
    witt = planes + len(basis) - 1 if odd else planes + len(basis) - arf
    return {"dimension": n, "polar_rank": 2 * planes, "radical_dimension": len(basis),
            "radical_odd": odd, "arf": None if odd else arf, "witt_index": witt}
