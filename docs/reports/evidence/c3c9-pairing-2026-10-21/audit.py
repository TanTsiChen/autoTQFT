"""Finite C3 x C9 pairing coverage and formal TPE transport, not a solver.

Run with ordinary Python; stdout is the compact receipt. No original research
is imported or rewritten. TPE equations are Definition 2.1 of arXiv:2610.11652v1,
cleared by 27*d. Relabelling and coefficient automorphisms are checked as exact
formal polynomial identities, not sampled evaluations or categorical identity.
"""

import json
import time
from collections import Counter
from itertools import product

G = tuple(product(range(3), range(9)))
INDEX = {g: i for i, g in enumerate(G)}
E1, E2 = (1, 0), (0, 1)
UNITS = (1, 2, 4, 5, 7, 8)
D, C = 27, 28  # Formal variable indices after the 27 beta coordinates.


def add(g, h):
    return ((g[0] + h[0]) % 3, (g[1] + h[1]) % 9)


def neg(g):
    return ((-g[0]) % 3, (-g[1]) % 9)


def exponent(form, g, h):
    a, b, c = form
    return (3 * a * g[0] * h[0] + 3 * b * (g[0] * h[1] + g[1] * h[0])
            + c * g[1] * h[1]) % 9


def homomorphisms():
    # Every map is determined by images p,q of generators; only 3*p=0 is
    # restrictive. Bijectivity is checked without a determinant criterion.
    for p in G:
        if add(add(p, p), p) != (0, 0):
            continue
        for q in G:
            action = tuple(((x * p[0] + y * q[0]) % 3,
                            (x * p[1] + y * q[1]) % 9) for x, y in G)
            yield p, q, action


def pullback(form, p, q, u=1):
    e11, e12 = exponent(form, p, p), exponent(form, p, q)
    assert e11 % 3 == e12 % 3 == 0
    return (u * (e11 // 3) % 3, u * (e12 // 3) % 3,
            u * exponent(form, q, q) % 9)


def partition(forms, actions, units):
    remaining = set(forms)
    answer = []
    while remaining:
        representative = min(remaining)
        witnesses = {}
        for p, q, action in actions:
            for u in units:
                target = pullback(representative, p, q, u)
                witnesses.setdefault(target, (p, q, action, u))
        assert set(witnesses) <= remaining
        remaining.difference_update(witnesses)
        answer.append((representative, witnesses))
    return answer


def polynomial(terms, action=G, u=1):
    """Compare integer coefficients of beta/c/d monomials and z^j, j mod 9.

    Equality here is stronger than equality modulo Phi_9. No primitive-root
    or Gauss nonvanishing inference is drawn from this group-ring encoding.
    """
    mapping = tuple(INDEX[g] for g in action) + (D, C)
    result = Counter()
    for coefficient, power, variables in terms:
        key = (u * power % 9, tuple(sorted(mapping[v] for v in variables)))
        result[key] += coefficient
    return {key: value for key, value in result.items() if value}


def equations(form):
    a = {g: 4 * exponent(form, g, g) % 9 for g in G}  # -1/2 mod 9
    rows = {
        ("dimension",): [(1, 0, (D, D)), (-27, 0, (D,)), (-27, 0, ())],
        ("beta0",): [(1, 0, (0, D)), (1, 0, ())],
        ("gauss",): [(27, a[g], (C, C, C)) for g in G] + [(-1, 0, ())],
    }
    for g in G:
        i, ni = INDEX[g], INDEX[neg(g)]
        rows["fourier", g] = [
            (1, exponent(form, g, k) - a[k], (INDEX[k],)) for k in G
        ] + [(-27, 0, (C, i))]
        rows["norm", g] = [(27, 0, (D, i, ni)), (-1, a[g], (D,))]
        if g == (0, 0):
            rows["norm", g].append((27, 0, ()))
        for h in G:
            hg = add(h, neg(g))
            rows["cubic", g, h] = [
                (1, a[hg] - exponent(form, h, k) - a[k],
                 (D, INDEX[add(g, neg(k))], INDEX[k])) for k in G
            ] + [(-27, 0, (D, INDEX[neg(h)], i, INDEX[hg]))]
            if g == h == (0, 0):
                rows["cubic", g, h].append((-27, 0, ()))
    return rows


def verify_transport(source, target, action, u):
    assert u in UNITS and set(action) == set(G)
    source_rows = equations(source)
    target_rows = equations(target)
    for label, row in target_rows.items():
        source_label = (label[0],) + tuple(action[INDEX[g]] for g in label[1:])
        assert polynomial(row, action) == polynomial(source_rows[source_label], u=u), label
    return len(target_rows)


def must_reject(operation):
    try:
        operation()
    except AssertionError:
        return
    raise AssertionError("adverse control was accepted")


def main():
    started = time.monotonic()
    forms = tuple(product(range(3), range(3), range(9)))
    nondegenerate = []
    for form in forms:
        radical = [g for g in G if all(exponent(form, g, h) == 0 for h in G)]
        if radical == [(0, 0)]:
            nondegenerate.append(form)
        # Generator orders exhaust the 3*3*9 possible symmetric pairings.
        for g, h in product(G, repeat=2):
            assert exponent(form, g, h) == exponent(form, h, g)
            for k in (E1, E2):
                assert (exponent(form, add(g, k), h)
                        - exponent(form, g, h) - exponent(form, k, h)) % 9 == 0
            ag, ah = 4 * exponent(form, g, g), 4 * exponent(form, h, h)
            assert (4 * exponent(form, add(g, h), add(g, h))
                    + exponent(form, g, h) - ag - ah) % 9 == 0
        assert all(exponent(form, neg(g), neg(g)) == exponent(form, g, g) for g in G)
    homs = tuple(homomorphisms())
    autos = tuple(t for t in homs if len(set(t[2])) == len(G))
    assert len(forms) == 81 and len(nondegenerate) == 36
    assert len(homs) == 243 and len(autos) == 108
    for _, _, action in autos:
        for g, h in product(G, repeat=2):
            assert action[INDEX[add(g, h)]] == add(action[INDEX[g]], action[INDEX[h]])
    isometry = partition(nondegenerate, autos, (1,))
    semilinear = partition(nondegenerate, autos, UNITS)
    assert [(r, len(w)) for r, w in isometry] == [
        ((1, 0, 1), 9), ((1, 0, 2), 9), ((2, 0, 1), 9), ((2, 0, 2), 9)]
    assert [(r, len(w)) for r, w in semilinear] == [((1, 0, 1), 18), ((1, 0, 2), 18)]
    # Recompute the isometry partition using all table entries, without the
    # basis-only pullback or its orbit builder. Character rows also check
    # nondegeneracy independently of the radical test above.
    tables = {f: tuple(tuple(exponent(f, g, h) for h in G) for g in G) for f in forms}
    assert len(set(tables.values())) == 81
    assert {f for f, t in tables.items() if len(set(t)) == 27} == set(nondegenerate)
    dense_orbits, unseen = [], set(nondegenerate)
    while unseen:
        f = min(unseen)
        orbit = {target for target in nondegenerate if any(
            all(tables[target][i][j] == tables[f][INDEX[action[i]]][INDEX[action[j]]]
                for i in range(27) for j in range(27)) for _, _, action in autos)}
        assert orbit <= unseen
        unseen.difference_update(orbit)
        dense_orbits.append(orbit)
    assert dense_orbits == [set(w) for _, w in isometry]
    assert {pow(2, j, 9) for j in range(6)} == set(UNITS)
    transported, records = 0, []
    for representative, witnesses in semilinear:
        members = []
        for target, (p, q, action, u) in sorted(witnesses.items()):
            for g, h in product(G, repeat=2):
                assert exponent(target, g, h) == u * exponent(
                    representative, action[INDEX[g]], action[INDEX[h]]) % 9
            transported += verify_transport(representative, target, action, u)
            members.append({"form": target, "generator_images": [p, q], "galois": u})
        records.append({"representative": representative, "members": members})
    # Independent invariant separates the two orbits for every allowed map.
    for form in nondegenerate:
        invariant = 3 * form[0] * form[2] % 9
        for p, q, _ in autos:
            for u in UNITS:
                a, _, c = pullback(form, p, q, u)
                assert 3 * a * c % 9 == invariant
    # RW Proposition 10: gamma=[[28,3],[9,1]], with row lattice generated by
    # (27,3),(9,0), equivalently (9,0),(0,3). Swap coordinates to C3 x C9.
    gamma = ((28, 3), (9, 1))
    assert gamma[0][0] * gamma[1][1] - gamma[0][1] * gamma[1][0] == 1
    assert gamma[0][0] + gamma[1][1] == 29
    rw_form = (1, 0, 8)
    for (x, y), (v, w) in product(G, repeat=2):
        original_numerator = (27 * y + 9 * x) * v - 3 * y * w
        assert original_numerator % 27 == 3 * exponent(rw_form, (x, y), (v, w)) % 27
    assert rw_form in semilinear[1][1] and rw_form not in semilinear[0][1]
    # Mutations must not turn a distinct, degenerate or wrongly transported
    # sector into an exclusion. Also exercise the cubic expression itself.
    must_reject(lambda: verify_transport((1, 0, 1), (1, 0, 2), G, 1))
    must_reject(lambda: verify_transport((1, 0, 1), (0, 0, 1), G, 1))
    must_reject(lambda: verify_transport((1, 0, 1), (2, 0, 2), G, 1))
    verify_transport((1, 0, 1), (2, 0, 2), G, 2)
    def corrupted_cubic():
        row = equations((1, 0, 1))["cubic", E1, E2]
        bad = list(row)
        coefficient, power, variables = bad[-1]
        bad[-1] = (coefficient + 1, power, variables)
        assert polynomial(bad) == polynomial(row)
    must_reject(corrupted_cubic)
    print(json.dumps({
        "status": "checked", "symmetric_forms": len(forms),
        "nondegenerate_forms": len(nondegenerate), "automorphisms": len(autos),
        "dense_table_partition_agrees": True, "ninth_root_frobenius_orbit": list(UNITS),
        "isometry_classes": [{"representative": r, "size": len(w)} for r, w in isometry],
        "automorphism_galois_orbits": records, "formal_equation_transports": transported,
        "adverse_controls": 4, "rw_gamma": gamma, "rw_pairing": rw_form,
        "scope": "Exact finite pairing coverage and formal algebraic TPE covariance only. "
                 "Not category equivalence, a new TPE solution, unitarity, novelty, "
                 "or unrestricted ring nonexistence. Exclusion needs the separate retained census/bridge.",
        "elapsed_seconds": time.monotonic() - started,
    }, indent=2))


if __name__ == "__main__":
    main()
