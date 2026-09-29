"""Deep W-test given the complete list of simple dimensions of a fusion category (with counts).

For a self-dual simple Y with N_YY^Y = m >= 3 to produce a violating <Y> we need (lemma in wtest.py)
  Y (x) Y = sum_{g in G_Y} g + m Y + sum_{Z noninv, Z != Y} N^Z Z,  N^Z in [1, m],
  E_Y >= sum_{distinct such Z} (d_Z^2 - 1)  and  E_Y < m - 2.
So there must exist g in [1, #invertibles] and a set of distinct noninvertible objects Z (drawn from
the available simples other than Y) with sum (d_Z^2-1) < m-2 and multiplicities N^Z in [1,m] such
that sum N^Z d_Z = d_Y^2 - g - m d_Y exactly.  We decide 'no solution' with interval arithmetic:
every candidate equation is rejected only if |lhs-rhs| > 1e-6 while dims are known to < 1e-9.
"""
import itertools


def deep_test(dY, others, n_inv, tol=1e-6):
    """dY float (accurate), others: list of dims of all OTHER simples.
    Returns list of (m, g, config) that are NOT excluded (pruned recursive search)."""
    nonin = sorted(d for d in others if d > 1.0 + 1e-9)
    bad = []
    mmax = int(dY - 1.0 / dY + 1e-12)
    for m in range(3, mmax + 1):
        budget = m - 2
        pool = [d for d in nonin if d * d - 1 < budget - 1e-12]
        for g in range(1, n_inv + 1):
            W = dY * dY - g - m * dY
            if W < -tol:
                continue
            if abs(W) <= tol:
                bad.append((m, g, ()))
                continue

            def rec(start, used, rem, cfg):
                # choose distinct objects (by index in pool) with multiplicities in [1,m]
                if abs(rem) <= tol and cfg:
                    bad.append((m, g, tuple(cfg)))
                    return
                if rem < -tol:
                    return
                for j in range(start, len(pool)):
                    d = pool[j]
                    if used + d * d - 1 >= budget - 1e-12:
                        continue
                    for n in range(1, m + 1):
                        if n * d > rem + tol:
                            break
                        cfg.append((n, d))
                        rec(j + 1, used + d * d - 1, rem - n * d, cfg)
                        cfg.pop()
            rec(0, 0.0, W, [])
    return bad
