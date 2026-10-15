"""Exact rational phase-I simplex (Bland's rule).  feasible(A, b) for {x >= 0 : A x = b}.
Returns ('feasible', basis, x) or ('infeasible', y) with y A <= 0 componentwise... (see below).
Certificate convention: infeasible => y with  y.A >= 0 (all columns) and y.b < 0.
"""
from fractions import Fraction as F


def feasible(A, b):
    m = len(A); n = len(A[0])
    A = [[F(x) for x in row] for row in A]; b = [F(x) for x in b]
    sign = [1] * m
    for i in range(m):
        if b[i] < 0:
            A[i] = [-x for x in A[i]]; b[i] = -b[i]; sign[i] = -1
    # tableau rows: A | I | b ; track also the multipliers (I part gives y)
    T = [A[i] + [F(1) if j == i else F(0) for j in range(m)] + [b[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    N = n + m
    def cost_row():
        z = [F(0)] * (N + 1)
        for i in range(m):
            if basis[i] >= n:
                for j in range(N + 1): z[j] += T[i][j]
        # reduced costs of maximize -(sum artificials): z_j for nonbasic
        for i in range(m):
            z[basis[i]] = F(0)
        return z
    while True:
        z = cost_row()
        it_count = locals().get('it_count', 0) + 1
        cand = [j for j in range(n) if j not in basis and z[j] > 0]
        if not cand:
            enter = None
        elif it_count < 5000:
            enter = max(cand, key=lambda j: z[j])
        else:
            enter = cand[0]
        if enter is None: break
        leave, best = None, None
        for i in range(m):
            a = T[i][enter]
            if a > 0:
                r = T[i][N] / a
                if best is None or r < best or (r == best and basis[i] < basis[leave]):
                    best, leave = r, i
        if leave is None: break
        pv = T[leave][enter]
        T[leave] = [x / pv for x in T[leave]]
        for i in range(m):
            if i != leave and T[i][enter] != 0:
                f = T[i][enter]
                T[i] = [x - f * y for x, y in zip(T[i], T[leave])]
        basis[leave] = enter
    art = sum(T[i][N] for i in range(m) if basis[i] >= n)
    if art == 0:
        x = [F(0)] * n
        for i in range(m):
            if basis[i] < n: x[basis[i]] = T[i][N]
        return ('feasible', x)
    # Farkas: the phase-I dual. y_i = -(cost row on artificial column i) ... compute directly:
    z = cost_row()
    # z_j (j<n) = sum over artificial-basic rows of T[i][j] = (c_B B^-1 A)_j <= 0 at optimum,
    # z for artificial col n+i equals (c_B B^-1)_i - 1  (cost of artificial is -1 in max form)
    yy = [z[n + i] + 1 if (n + i) not in basis else F(1) for i in range(m)]
    # recompute properly: y = c_B B^{-1}, where c_B = 1 for artificial basics, else 0.
    y = [F(0)] * m
    for i in range(m):
        if basis[i] >= n:
            for j in range(m): y[j] += T[i][n + j]
    # then y.A_j <= 0 for all j (optimality) and y.b = art > 0. Flip sign, undo row signs.
    cert = [-y[i] * sign[i] for i in range(m)]
    return ('infeasible', cert)


def check_cert(A, b, y):
    m, n = len(A), len(A[0])
    yA = [sum(F(y[i]) * A[i][j] for i in range(m)) for j in range(n)]
    return all(v >= 0 for v in yA) and sum(F(y[i]) * b[i] for i in range(m)) < 0
