"""Small dense phase-I simplex in floating point (screening only; exact checks use Fractions)."""


def feasible(A, b, tol=1e-9, maxit=20000):
    m, n = len(A), len(A[0])
    A = [list(map(float, r)) for r in A]
    b = list(map(float, b))
    for i in range(m):
        if b[i] < 0:
            A[i] = [-v for v in A[i]]
            b[i] = -b[i]
    tab = [A[i] + [1.0 if j == i else 0.0 for j in range(m)] + [b[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    ncol = n + m
    # cost row for phase I: minimize sum artificials  -> maximize -sum
    z = [0.0] * (ncol + 1)
    for i in range(m):
        for j in range(ncol + 1):
            z[j] += tab[i][j]
    for j in range(n, ncol):
        z[j] = 0.0
    it = 0
    while it < maxit:
        it += 1
        enter, best = None, tol
        for j in range(ncol):
            if z[j] > best and j not in basis:
                best, enter = z[j], j
        if enter is None:
            break
        leave, br = None, None
        for i in range(m):
            a = tab[i][enter]
            if a > tol:
                r = tab[i][ncol] / a
                if br is None or r < br - 1e-12:
                    br, leave = r, i
        if leave is None:
            break
        piv = tab[leave][enter]
        rowl = [v / piv for v in tab[leave]]
        tab[leave] = rowl
        for i in range(m):
            if i != leave:
                f = tab[i][enter]
                if f != 0.0:
                    ri = tab[i]
                    tab[i] = [a - f * c for a, c in zip(ri, rowl)]
        f = z[enter]
        z = [a - f * c for a, c in zip(z, rowl)]
        basis[leave] = enter
    return z[ncol] < 1e-6 * max(1.0, sum(abs(x) for x in b))
