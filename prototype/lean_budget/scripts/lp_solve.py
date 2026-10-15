from fractions import Fraction as Fr

def simplex_solve(A, b):
    """Exact phase-I simplex: is {x >= 0 : A x = b} nonempty?  (Bland's rule)"""
    m, n = len(A), len(A[0])
    A = [row[:] for row in A]
    b = b[:]
    for i in range(m):
        if b[i] < 0:
            A[i] = [-v for v in A[i]]
            b[i] = -b[i]
    # tableau with artificials
    tab = [A[i] + [Fr(1) if j == i else Fr(0) for j in range(m)] + [b[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    ncol = n + m
    # objective: minimize sum of artificials -> reduced costs
    def obj_row():
        r = [Fr(0)] * (ncol + 1)
        for i in range(m):
            if basis[i] >= n:
                for j in range(ncol + 1):
                    r[j] += tab[i][j]
        for j in range(n, ncol):
            if j in basis:
                r[j] = Fr(0)
        return r
    while True:
        z = obj_row()
        enter = None
        for j in range(n):
            if j not in basis and z[j] > 0:
                enter = j
                break
        if enter is None:
            return (z[ncol] == 0, {basis[i]: tab[i][ncol] for i in range(m) if basis[i] < n})
        best, leave = None, None
        for i in range(m):
            if tab[i][enter] > 0:
                ratio = tab[i][ncol] / tab[i][enter]
                if best is None or ratio < best or (ratio == best and basis[i] < basis[leave]):
                    best, leave = ratio, i
        if leave is None:
            return (z[ncol] == 0, {basis[i]: tab[i][ncol] for i in range(m) if basis[i] < n})
        piv = tab[leave][enter]
        tab[leave] = [v / piv for v in tab[leave]]
        for i in range(m):
            if i != leave and tab[i][enter] != 0:
                f = tab[i][enter]
                tab[i] = [a - f * c for a, c in zip(tab[i], tab[leave])]
        basis[leave] = enter


