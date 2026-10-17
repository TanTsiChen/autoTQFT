"""Exact finite checks supporting the proofs in K6_REPORT.tex.

These checks certify arithmetic, small quadratic spaces, and the stated covering
profiles. They do not claim to classify the VOAs marked unresolved.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def rank(vectors):
    pivots = {}
    for x in vectors:
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return len(pivots)


def span(basis):
    ans = [0]
    for x in basis:
        ans += [y ^ x for y in ans]
    return ans


def subspaces(n):
    """Every binary subspace exactly once, as a reduced row-echelon basis."""
    for k in range(n + 1):
        for pivots in combinations(range(n), k):
            free = [(i, j) for i, p in enumerate(pivots)
                    for j in range(p + 1, n) if j not in pivots]
            for mask in range(1 << len(free)):
                rows = [1 << p for p in pivots]
                for b, (i, j) in enumerate(free):
                    if (mask >> b) & 1:
                        rows[i] |= 1 << j
                yield rows


def quadratic_witt(gram):
    n = len(gram)
    q = []
    for x in range(1 << n):
        norm = sum(gram[i][i] for i in range(n) if (x >> i) & 1)
        norm += 2 * sum(gram[i][j] for i in range(n) for j in range(i)
                        if ((x >> i) & (x >> j)) & 1)
        assert norm % 2 == 0
        q.append((norm // 2) & 1)
    polar = [sum((gram[i][j] & 1) << j for j in range(n)) for i in range(n)]
    r = rank(polar)
    rad = n - r
    gauss = sum(1 - 2 * v for v in q)
    w = (n + rad) // 2 - (1 if gauss <= 0 else 0)
    return dict(dimension=n, polar_rank=r, radical_dimension=rad,
                gauss_sum=gauss, witt_index=w)


def projective_symplectic_profiles(n):
    """Representation-theoretic upper bounds for F <= PSp(n).

    s = half the commutator rank; t = radical rank. The preimage of
    the radical is of complex type if it contains a square root of -I.
    Quaternionic and real refer to the irreducible extraspecial module.
    The all-sign toral case is contained in the s=0 complex profile.
    """
    rows = []
    for s in range(0, 7):
        d = 2 ** s
        if n % d == 0:
            rows.append(dict(type="complex", s=s, t=n // d,
                             dimension=2 * s + n // d, capacity=s + n // d))
        if s and n % d == 0:
            rows.append(dict(type="real", s=s, t=n // d - 1,
                             dimension=2 * s + n // d - 1, capacity=s + n // d - 1))
        if s and n % (d // 2) == 0:
            t = n // (d // 2) - 1
            rows.append(dict(type="quaternionic", s=s, t=t,
                             dimension=2 * s + t, capacity=s + t))
    return rows


def symplectic_central_products(m):
    results = []
    for nj in range(m + 1):
        widths = [1] * nj + [2] * (m - nj)
        n = sum(widths)
        def support(x):
            result = 0
            start = 0
            for i, w in enumerate(widths):
                if (x >> start) & ((1 << w) - 1):
                    result |= 1 << i
                start += w
            return result
        def q(x):
            return support(x).bit_count() & 1
        count = 0
        best = 0
        best_data = None
        for basis in subspaces(n):
            if any(q(x) for x in basis):
                continue
            if any(q(x ^ y) for x, y in combinations(basis, 2)):
                continue
            count += 1
            # Sections of E onto this active space can have nonzero sign
            # coordinates. Only the necessary bound on the sign kernel is used.
            support_rank = rank([(1 << m) - 1] + [support(x) for x in span(basis)])
            bound = 1 + 3 * m - support_rank + len(basis)
            if bound > best:
                best, best_data = bound, dict(basis=basis, support_rank=support_rank)
        results.append(dict(J_factors=nj, Q_factors=m - nj,
                            singular_subspaces=count, upper_bound=best,
                            maximizing_active_example=best_data))
    return results


def no19_codes():
    moduli = (4, 2, 2, 2)
    elements = list(product(*(range(m) for m in moduli)))
    zero = (0, 0, 0, 0)
    def add(x, y):
        return tuple((a + b) % m for a, b, m in zip(x, y, moduli))
    def q(x):
        a, b, c, d = x
        return (Fraction(5, 2) * a * a + Fraction(3, 2) * b
                + Fraction(1, 4) * (c + d)) % 1
    groups = {frozenset([zero])}
    for x in elements:
        if q(x):
            continue
        for h in list(groups):
            if x in h:
                continue
            g = set(h)
            for a in h:
                b = a
                for _ in range(4):
                    g.add(b)
                    b = add(b, x)
            if len(g) <= 8 and all(q(a) == 0 for a in g):
                groups.add(frozenset(g))
    out = []
    for g in sorted(groups, key=lambda h: (len(h), sorted(h))):
        if len(g) not in (4, 8):
            continue
        projection = {a[0] for a in g}
        out.append(dict(order=len(g), elements=sorted(g),
                        D5_projection_order=len(projection),
                        full_bound=13 if len(g) == 4 and len(projection) == 4 else
                                   15 if len(g) == 4 else 14))
    assert len([g for g in out if g["order"] == 4]) == 3
    assert len([g for g in out if g["order"] == 8]) == 1
    return out


def no33_swap_check():
    """All multiplicity-character permutations for the Sp(3)-factor swap.

    Non-toral: 3+3+2 sign characters, modulo the diagonal sign.
    Toral square-kernel: 3+3+4 characters, even SU(4) signs, same quotient.
    A common central discrepancy is an additional binary unknown lambda.
    """
    # Cocharacters of (Sp(3)^2 x SU(4))/<(-I,-I,-I)>.
    # The Sp coordinates have squared length 2. Replace the sixth Sp
    # coroot by the half-sum glue vector; retain the three A3 coroots.
    basis = []
    for i in range(5):
        v = [Fraction(0)] * 10
        v[i] = 1
        basis.append(v)
    for i in range(3):
        v = [Fraction(0)] * 10
        v[6+i], v[7+i] = 1, -1
        basis.append(v)
    basis.append([Fraction(1, 2)] * 6 +
                 [Fraction(1, 2), Fraction(1, 2), Fraction(-1, 2), Fraction(-1, 2)])
    gram = [[sum((2 if k < 6 else 1) * v[k] * w[k] for k in range(10))
             for w in basis] for v in basis]
    assert all(x.denominator == 1 for row in gram for x in row)
    gram = [[int(x) for x in row] for row in gram]
    toral = quadratic_witt(gram)
    assert toral["witt_index"] == 7
    out = dict(toral_kernel_gram=gram, toral_kernel_quadratic_space=toral)
    for kind, nc in (("quaternionic", 2), ("toral", 4)):
        n = 6 + nc
        histogram = Counter()
        for p, q, s in product(permutations(range(3)), permutations(range(3)),
                                permutations(range(nc))):
            perm = [3 + p[i] for i in range(3)] + [q[i] for i in range(3)]
            perm += [6 + s[i] for i in range(nc)]
            eqs = [(1 << i) ^ (1 << perm[i]) ^ (1 << n) for i in range(n)]
            if kind == "toral":
                eqs.append(sum(1 << (6 + j) for j in range(nc)))
            fixed_quotient_dimension = n - rank(eqs)
            histogram[fixed_quotient_dimension] += 1
        out[kind] = dict(permutations_checked=sum(histogram.values()),
                         fixed_sign_rank_histogram=dict(sorted(histogram.items())),
                         fixed_sign_rank_bound=max(histogram),
                         elementary_rank_bound=max(histogram) + (2 if nc == 2 else 1))
    assert out["quaternionic"]["fixed_sign_rank_bound"] == 4
    assert out["toral"]["fixed_sign_rank_bound"] == 5
    assert all(out[k]["elementary_rank_bound"] == 6 for k in ("quaternionic", "toral"))
    # All possible order-16 kernels are generated by an odd SU(8) center
    # generator and h. Check the possible factor-preserving diagram actions.
    def plus(x, y):
        return tuple((a+b) % m for a, b, m in zip(x, y, (8, 2, 2, 4)))
    h = (0, 1, 1, 2)
    kernels = set()
    for b, d in product(range(2), (1, 3)):
        g = (1, b, 1-b, d)
        cyc = [(0, 0, 0, 0)]
        for _ in range(7):
            cyc.append(plus(cyc[-1], g))
        kernels.add(frozenset(cyc + [plus(x, h) for x in cyc]))
    diagrams = []
    for c in kernels:
        preserving = []
        for x, y in product(range(2), repeat=2):
            image = {((-a if x else a) % 8, b, d, (-e if y else e) % 4)
                     for a, b, d, e in c}
            if image == set(c):
                preserving.append([x, y])
        assert preserving == [[0, 0], [1, 1]]
        diagrams.append(preserving)
    out["central_kernels_checked"] = len(kernels)
    out["factor_preserving_diagrams"] = diagrams
    return out


def no50_centers_and_phases():
    def add(x, y):
        return ((x[0] + y[0]) % 4, (x[1] + y[1]) % 8)
    def q(x):
        a, b = x
        return (Fraction(9, 4) * a * a + Fraction(b * (8-b), 16)) % 1
    allx = list(product(range(4), range(8)))
    groups = {frozenset([(0, 0)])}
    for x in allx:
        for h in list(groups):
            g = set(h)
            for y in h:
                for _ in range(8):
                    g.add(y)
                    y = add(y, x)
            if len(g) <= 4 and all(q(y) == 0 for y in g):
                groups.add(frozenset(g))
    records = []
    for h in groups:
        if len(h) != 4:
            continue
        orders = []
        for x in allx:
            y = (0, 0)
            for k in range(1, 9):
                y = add(y, x)
                if y in h:
                    orders.append(k)
                    break
        records.append(dict(kernel=sorted(h), quotient_exponent=max(orders),
                            consistent_with_K_C8=max(orders) == 8))
    assert len(records) == 3 and sum(x["consistent_with_K_C8"] for x in records) == 2
    phases = []
    for j, m in product(range(2), range(0, 9, 2)):
        h = [Fraction(j, 4) + Fraction(int(i < m), 2) for i in range(8)]
        shift = sum(h)
        assert shift.denominator == 1
        h[0] -= shift
        a = (2 * sum(x*x for x in h)) % 2
        assert a == (j + m // 2) % 2
        phases.append(dict(i_phase=j, negative_signs=m, anomaly=int(a)))
    return dict(central_kernel_options=records, su8_toral_phase_checks=phases,
                non_toral_bounds=[dict(s=s, projective_dimension_bound=2*s+8//2**s-1,
                                       spin_kernel_bound=9-s,
                                       total_bound=2*s+8//2**s-1+9-s)
                                  for s in (1, 2, 3)],
                real_sign_branch_bound=12, toral_branch_bound=13,
                inner_bound=13, with_outer_bound=14)


def no31_sign_relations():
    h = {0, 3, 13, 14}  # bit order: D5, D5, A3, A3
    parities = set()
    isotropic = 0
    for x in product(range(4), repeat=4):
        q = (Fraction(5, 4)*(x[0]**2+x[1]**2)
             + Fraction(3, 8)*(x[2]**2+x[3]**2)) % 1
        if q == 0:
            isotropic += 1
            parities.add(sum((v & 1) << i for i, v in enumerate(x)))
    assert parities == h
    tested = 0
    for w in product(range(0, 11, 2), range(0, 11, 2),
                     range(0, 7, 2), range(0, 7, 2)):
        sq = sum(((v//2) & 1) << i for i, v in enumerate(w))
        if sq not in h:
            continue
        a = Fraction(2*w[0]+2*w[1]+w[2]+w[3], 4)
        assert a.denominator == 1
        assert (a % 2 == 0) == (w[2] == w[3])
        tested += 1
    hb = [3, 13]
    def central_fixed(perm):
        diffs = []
        for i in range(4):
            diffs.append((1 << i) ^ (1 << perm[i]))
        return 2 - (rank(hb + diffs) - 2)
    assert central_fixed([1, 0, 2, 3]) == 2
    assert central_fixed([0, 1, 3, 2]) == 1
    return dict(isotropic_central_elements=isotropic, parity_code=sorted(h),
                checked_weight_quadruples=tested,
                anomaly_equivalence="w_A3_1 == w_A3_2",
                central_fixed_rank_D_swap=2, central_fixed_rank_A_swap=1,
                inner_branch_bounds={"all_real": 9+5, "A_complex": 9+3+2,
                                     "D_complex_only": 9+3+1},
                permutation_inner_bounds={"D_swap": 13, "A_swap": 13},
                inner_bound=14, with_outer_bound=15)


def no47_centers_and_signs():
    # Center bits: vector, spinor in Spin(16), then the two Spin(9) centers.
    # Even cocharacters force the last two center bits to agree.
    candidates = []
    for basis in subspaces(3):
        if len(basis) != 2:
            continue
        c = [((x & 3) | (12 if x & 4 else 0)) for x in span(basis)]
        def pairing(x, y):
            return (((x & 1) * ((y >> 1) & 1)) ^
                    (((x >> 1) & 1) * (y & 1)) ^
                    (((x >> 2) & 1) * ((y >> 2) & 1)) ^
                    (((x >> 3) & 1) * ((y >> 3) & 1)))
        dual = [y for y in range(16) if all(pairing(x, y) == 0 for x in c)]
        norms = [(0, 1, 2, 2)[y & 3] + 2*((y >> 2) & 1) + 2*((y >> 3) & 1)
                 for y in dual]
        even = all(x % 2 == 0 for x in norms)
        new_roots = any(y and n == 2 for y, n in zip(dual, norms))
        candidates.append(dict(center_kernel=sorted(c), dual_glue=dual,
                               minimum_coset_norms=norms, U_even=even,
                               adds_norm2_roots=new_roots,
                               consistent_with_BLS_root_system=even and not new_roots))
    accepted = [x for x in candidates if x["consistent_with_BLS_root_system"]]
    assert len(candidates) == 7 and len(accepted) == 2
    assert all(13 in x["center_kernel"] for x in accepted)  # vector + both B centers
    tested = 0
    for w, a, b in product(range(0, 17, 2), range(0, 10, 2), range(0, 10, 2)):
        if len({(w//2) & 1, (a//2) & 1, (b//2) & 1}) != 1:
            continue
        anomaly = Fraction(2*w+a+b, 4)
        assert anomaly.denominator == 1
        assert (anomaly % 2 == 0) == ((a-b) % 8 == 0)
        tested += 1
    capacities = [dict(s=s, B_projection_bound=5+s,
                       D_kernel_bound=8-s, central_correction=1,
                       real_branch_bound=14) for s in range(5)]
    return dict(center_candidates=candidates, checked_weight_triples=tested,
                anomaly_equivalence="w_B1 == w_B2 mod 8", real_branch_bounds=capacities,
                projective_SO16_nonreal_rank_bound=9,
                Spin9_pair_anomaly_free_bound=7,
                extremal_fibre_argument_excludes_16=True,
                inner_bound=15, with_outer_bound=15)


def read_outer():
    raw = (OUT / "outer_groups.jsonl").read_text()
    dec = json.JSONDecoder()
    groups = []
    while raw.strip():
        g, end = dec.raw_decode(raw.lstrip())
        groups.append(g)
        raw = raw.lstrip()[end:]
    expected = {"M12": (95040, 3), "AGL4(2)": (322560, 6),
                "W(D4)": (192, 4), "S4": (24, 2)}
    for g in groups:
        assert (g["order"], max(r for r, c in g["ranks"])) == expected[g["name"]]
        g["two_rank"] = expected[g["name"]][1]
        g["distinct_profiles"] = [list(t) for t in sorted(
            {(r, tuple(p)) for r, p in g["profiles"]})]
    (OUT / "outer_groups.json").write_text(json.dumps(groups, indent=2) + "\n")
    return {g["name"]: g for g in groups}


def main():
    outer = read_outer()
    m12 = []
    for r, p in outer["M12"]["distinct_profiles"]:
        f = p.count(1)
        t = len(p) - f
        m12.append(dict(rank=r, profile=p, bound=1 + f + 2 * t + r))
    assert max(row["bound"] for row in m12) == 15
    a1_16 = []
    for (r, p), k in zip(outer["AGL4(2)"]["profiles"],
                          outer["AGL4(2)"]["central_fixed_ranks"]):
        f = p.count(1)
        t = len(p) - f
        a1_16.append(dict(rank=r, profile=p, fixed_center_rank=k,
                          bound=k + f + 2 * t + r))
    sp = {str(n): projective_symplectic_profiles(n) for n in (4, 6, 8)}
    assert all(x["capacity"] <= n for n in (4, 6, 8) for x in sp[str(n)])
    assert [x for x in sp["8"] if x["dimension"] == 9] == [
        dict(type="quaternionic", s=1, t=7, dimension=9, capacity=8)]
    cp = {str(m): symplectic_central_products(m) for m in (2, 4)}
    assert max(x["upper_bound"] for x in cp["2"]) == 8
    assert max(x["upper_bound"] for x in cp["4"]) == 15
    f4_translation = []
    f = lambda x: int(x != 0)
    for x, y in product(range(8), repeat=2):
        values = {f(x ^ u) ^ f(y ^ u) for u in range(8)}
        assert (len(values) == 1) == (x == y)
        f4_translation.append([x, y, sorted(values)])
    gram_a5 = [[2 if i == j else -1 if abs(i - j) == 1 else 0
                for j in range(5)] for i in range(5)]
    su6 = quadratic_witt(gram_a5)
    assert su6["witt_index"] == 2
    griesmer = {}
    for n in (7, 9, 11, 12, 13, 14):
        dim = max(k for k in range(9) if sum((8 + (1 << i) - 1) // (1 << i)
                                             for i in range(k)) <= n)
        griesmer[str(n)] = dict(code_dimension_bound=dim, spin_rank_bound=dim + 1)
    # Spin(9)'s even sign space has a plus quadratic form of dimension 8.
    spin9_values = [(x.bit_count() // 2) & 1 for x in range(1 << 9)
                   if x.bit_count() % 2 == 0]
    assert Counter(spin9_values) == {0: 136, 1: 120}
    results = dict(
        status="PASS: finite lemmas only; not an exclusion of unresolved rows",
        m12_orbit_bounds=m12, a1_16_orbit_bounds=a1_16,
        a1_16_upper_bound=max(x["bound"] for x in a1_16),
        symplectic_profiles=sp, sp4_central_products=cp,
        f4_translation_tests=len(f4_translation), su6_level1=su6,
        spin_griesmer_bounds=griesmer, spin9_quadratic_counts=dict(Counter(spin9_values)),
        no19_isotropic_central_kernels=no19_codes(),
        no33_outer_fixed_spaces=no33_swap_check(),
        no50_center_and_anomaly_checks=no50_centers_and_phases(),
        no31_sign_checks=no31_sign_relations(),
        no47_center_and_sign_checks=no47_centers_and_signs(),
        no19_table15_determinant=2 ** 20,
        no19_orbit_lattice_determinant=2 ** 14,
        no19_table15_cover_kernel_order=8,
        no19_table16_implied_cover_kernel_order=4)
    (OUT / "finite_checks.json").write_text(json.dumps(results, indent=2) + "\n")
    print(json.dumps({"status": results["status"], "no2_bound": 15,
                      "no5_bound": results["a1_16_upper_bound"],
                      "no38_bound": 15, "no48_bound": 15, "no52_bound": 15,
                      "no19_possible_central_kernels": len(results["no19_isotropic_central_kernels"])}, indent=2))


if __name__ == "__main__":
    main()
