"""Independent checks of the full-group six-A proof, without producer imports.

The compact-group classification, cyclic orbifold identities, and the supplied
code master bound remain theorem inputs.  The checks here certify the finite
glue, square-function, permutation, and rank arithmetic used with those inputs.
"""

from collections import Counter, deque
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import hashlib
import json
import os


ROOT = Path(__file__).resolve().parents[1]


def basis(vectors):
    pivots = {}
    for x in vectors:
        while x:
            p = x.bit_length() - 1
            if p in pivots:
                x ^= pivots[p]
            else:
                pivots[p] = x
                break
    return tuple(pivots[p] for p in sorted(pivots, reverse=True))


def span(vectors):
    out = {0}
    for x in basis(vectors):
        out |= {x ^ y for y in tuple(out)}
    return out


def rank(vectors):
    return len(basis(vectors))


def parity(x):
    return x.bit_count() % 2


def glue_checks():
    # Reconstruct support from integral local conformal weights, rather than M.
    code = set()
    for x in range(64):
        for twisted in (False, True):
            if not twisted and parity(x):
                continue  # the untwisted fixed sector has even A-character.
            y = x ^ (63 if twisted else 0)
            weight = Fraction(3 * x.bit_count() + y.bit_count(), 4)
            if weight.denominator == 1:
                code.add((x, y))
    assert len(code) == 64
    assert all(y == (x ^ (63 if parity(x) else 0)) for x, y in code)
    for x, y in code:
        assert (y ^ (63 if parity(y) else 0)) == x  # M^2 = I
    generators = [(1 << i, (1 << i) ^ 63) for i in range(6)]
    annihilator = set()
    for x in range(64):
        for y in range(64):
            if all(Fraction((x & a).bit_count() + (y & b).bit_count(), 2)
                   .denominator == 1 for a, b in generators):
                annihilator.add((x, y))
    assert annihilator == code
    assert all(Fraction(3 * x.bit_count() + y.bit_count(), 4).denominator == 1
               for x, y in code)
    assert {(x, y) for x, y in code if y == 0} == {(0, 0)}
    assert min(Fraction(3 * x.bit_count() + y.bit_count(), 4)
               for x, y in code if x or y) == 2

    def permute(x, p):
        return sum(((x >> i) & 1) << p[i] for i in range(6))

    relative_allowed = []
    for p in permutations(range(6)):
        if {(x, permute(y, p)) for x, y in code} == code:
            relative_allowed.append(p)
    assert relative_allowed == [tuple(range(6))]
    assert all({(permute(x, p), permute(y, p)) for x, y in code} == code
               for p in permutations(range(6)))
    return {"glue_words": 64, "rational_annihilator_words": len(annihilator),
            "relative_permutations_tested": 720, "relative_permutations_allowed": 1,
            "minimum_nonroot_glue_weight": 2}


def square_function_checks():
    n = 5
    size = 1 << n
    one = (1 << size) - 1
    linear = {a: sum(parity(a & x) << x for x in range(size))
              for a in range(size)}
    functions = {0: ()}
    for a in range(1, size):
        functions[linear[a]] = (a,)
    for a in range(1, size):
        for b in range(a + 1, size):
            functions[linear[a] | linear[b]] = basis((a, b))
    assert len(functions) == 1 + 31 + 155
    pairs = {}
    for f in functions:
        for g in functions:
            if f != g:
                pairs.setdefault(f ^ g, set()).add(f)

    def value(f, x):
        return (f >> x) & 1

    def polar_rows(f):
        return tuple(sum((value(f, (1 << i) ^ (1 << j))
                          ^ value(f, 1 << i) ^ value(f, 1 << j)) << j
                         for j in range(n)) for i in range(n))

    categories = Counter()
    maximum_family = Counter()
    for lam, family in pairs.items():
        rows = polar_rows(lam)
        pr = rank(rows)
        radical = [x for x in range(size) if all(not parity(x & r) for r in rows)]
        defective = any(value(lam, x) for x in radical)
        if pr == 0:
            category = "nonzero_linear"
            assert all(len(functions[f]) <= 1 for f in family)
            # For any subfamily, supports lie in <lambda, linear parts of D>.
        elif pr == 4:
            category = "polar_rank_four"
            assert not defective
            w = span(rows)
            assert all(set(functions[f]) <= w for f in family)
            # A singleton has h <= 2; two distinct affine derivatives are
            # independent.  Thus every subfamily has h - d <= 2.
        else:
            assert pr == 2
            if defective:
                category = "rank_two_defective"
                assert len(family) == 2
                assert sorted(len(functions[f]) for f in family) == [1, 2]
                assert rank(v for f in family for v in functions[f]) == 3
            elif sum(value(lam, x) for x in range(size)) == 3 * size // 4:
                category = "rank_two_anisotropic"
                assert family == {0, lam}
            else:
                category = "rank_two_hyperbolic"
                assert sum(value(lam, x) for x in range(size)) == size // 4
                linear_members = [f for f in family if len(functions[f]) == 1]
                assert len(linear_members) == 1
                k = functions[linear_members[0]][0]
                choices_l = [l for l in range(size)
                             if (one ^ linear[k]) & linear[l] == lam]
                assert len(choices_l) == 2
                l = choices_l[0]
                expected = {linear[k] | linear[v] for v in range(size)}
                assert family == expected
                for f in family:
                    d = one ^ f ^ lam
                    pivot = k.bit_length() - 1
                    restriction = sum(
                        (value(d, (1 << i) ^ (((k >> i) & 1) << pivot))
                         ^ value(d, 0)) << i
                        for i in range(n) if i != pivot)
                    # D restricted to ker(k) is 1+v+l.  This is a linear
                    # map of D into the covectors modulo <k>, independently
                    # of the chosen coordinates or boolean ANF reduction.
                    assert set(functions[f]) <= span((k, l, restriction))
        categories[category] += 1
        maximum_family[category] = max(maximum_family[category], len(family))

    assert set(categories) == {"nonzero_linear", "polar_rank_four",
                              "rank_two_defective", "rank_two_anisotropic",
                              "rank_two_hyperbolic"}
    # Every hyperbolic lambda is linearly equivalent to this one.  Check all
    # subfamilies, including those larger than the six actually needed.
    representative = (one ^ linear[1]) & linear[2]
    family = sorted(pairs[representative])
    assert len(family) == 16
    support_bases = [()] * (1 << len(family))
    derivative_bases = [()] * (1 << len(family))
    maximum = -100
    histogram = Counter()
    for subset in range(1, 1 << len(family)):
        low = subset & -subset
        i = low.bit_length() - 1
        previous = subset ^ low
        f = family[i]
        support_bases[subset] = basis((*support_bases[previous], *functions[f]))
        derivative_bases[subset] = basis((*derivative_bases[previous], one ^ f ^ representative))
        gap = len(support_bases[subset]) - len(derivative_bases[subset])
        maximum = max(maximum, gap)
        histogram[str(gap)] += 1
    assert maximum <= 2
    return {"ambient_dimension": n, "OR_functions": len(functions),
            "nonzero_pair_differences": len(pairs), "difference_types": dict(categories),
            "largest_compatible_family_by_type": dict(maximum_family),
            "hyperbolic_subfamilies_checked": (1 << len(family)) - 1,
            "maximum_h_minus_d": maximum, "gap_histogram": dict(histogram)}


def permutation_checks():
    identity = tuple(range(6))

    def multiply(a, b):
        return tuple(a[b[i]] for i in range(6))

    involutions = [p for p in permutations(range(6)) if multiply(p, p) == identity]
    groups = {frozenset((identity,))}
    todo = deque(groups)
    while todo:
        group = todo.popleft()
        for p in involutions:
            if p in group or any(multiply(p, q) != multiply(q, p) for q in group):
                continue
            enlarged = group | {multiply(p, q) for q in group}
            if enlarged not in groups:
                groups.add(enlarged)
                todo.append(enlarged)
    profiles = Counter()
    maximum_nonzero_on_kernel = maximum_zero_on_kernel = 0
    for group in groups:
        remaining = set(range(6))
        sizes = []
        while remaining:
            x = min(remaining)
            orbit = {p[x] for p in group}
            remaining -= orbit
            sizes.append(len(orbit))
        sizes.sort()
        p = len(group).bit_length() - 1
        assert len(group) == 1 << p
        assert all(s & (s - 1) == 0 for s in sizes)
        assert p <= sum(s.bit_length() - 1 for s in sizes)
        f = sizes.count(1)
        q = len(sizes) - f
        profiles[(tuple(sizes), p)] += 1
        if f == 0:
            continue  # full lambda is forced zero, so inverse transport applies.
        nonzero_on_kernel = 2 + 9 * f // 2 + 8 * q + p
        zero_on_kernel = 2 + 9 * f // 2 + 9 * q + p
        if f == 2:
            zero_on_kernel = 9 * f // 2 + 9 * q + p
        assert nonzero_on_kernel <= 30
        assert zero_on_kernel <= 30
        maximum_nonzero_on_kernel = max(maximum_nonzero_on_kernel, nonzero_on_kernel)
        maximum_zero_on_kernel = max(maximum_zero_on_kernel, zero_on_kernel)
    expected = {(1, 1, 1, 1, 1, 1), (1, 1, 1, 1, 2), (1, 1, 2, 2),
                (1, 1, 4), (2, 2, 2), (2, 4)}
    assert {sizes for sizes, p in profiles} == expected
    return {"elementary_subgroups_of_S6": len(groups),
            "orbit_profiles": [{"sizes": list(sizes), "permutation_rank": p,
                                "groups": count}
                               for (sizes, p), count in sorted(profiles.items())],
            "maximum_bound_lambda_nonzero_on_kernel": maximum_nonzero_on_kernel,
            "maximum_bound_lambda_zero_on_kernel": maximum_zero_on_kernel}


def capacity_checks():
    # The rank-five Spin(8) model has RM(1,3) signs and one spin-center bit.
    model = []
    for a in range(8):
        for b in range(2):
            signs = sum((parity(a & x) ^ b) << x for x in range(8))
            assert signs.bit_count() % 4 == 0
            assert signs.bit_count() // 4 % 2 == bool(a)
            model.append(signs)
    assert rank(model) == 4
    checks = []
    for f in range(7):
        for t in range(f + 1):
            n = f - t
            bound = 3 * t + 7 * n // 2
            assert bound <= 7 * f // 2
            checks.append({"fixed_E7_factors": f, "T_models": t,
                           "N_models": n, "quotient_bound": bound})
    assert all(9 + s <= 5 * 2 ** s for s in range(1, 8))
    return {"Spin8_sign_code_rank": 4, "Spin8_anomaly": "OR_3 with two free bits",
            "mixed_model_capacity_checks": checks,
            "spectator_orbit_inequality_checked_s": list(range(1, 8))}


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    result = {"status": "PASS", "new_exact_classes": 3,
              "exact_ranks": {"48": 30, "56": 35, "64": 40},
              "glue": glue_checks(), "square_functions": square_function_checks(),
              "permutations": permutation_checks(), "capacities": capacity_checks(),
              "proof_review": {
                  "full_group": "PASS: central kernel injects to SU2 centers; simultaneous S6 is complete",
                  "exact_orbit_conjugacy": "PASS: the commutator has trivial SU2 coordinates, hence no C ambiguity",
                  "central_derivatives": "PASS: 1+q'_i on fixed factors; nonfixed orbit centers have zero derivative",
                  "simultaneous_permutations": "PASS: full-E derivatives retained, including lambda|E0=0",
                  "spectator_permutations": "PASS: first take their permutation kernel, then use 9+s <= 5*2^s",
                  "limitations": "Finite arithmetic does not replace the explicitly retained compact-group, orbifold, and master-bound theorems"}}
    paths = ["round6_e8_purea.tex", "scripts/verify_round6_e8_purea.py"]
    artifact = ROOT / "results/round6_e8_purea.json"
    data = json.loads(artifact.read_text())
    expected_rows = {(f"E8(t={t};p=0,a=6,b=0,i={t-6})", 8*t, 5*t)
                     for t in (6, 7, 8)}
    assert {(r["class_id"], r["c"], r["full_rank_exact"]) for r in data["records"]} == expected_rows
    assert all(r["gain_bound"] == 0 and r["base_rank"] == r["full_rank_exact"]
               for r in data["records"])
    assert {tuple(v) for v in data["glue"]["glue"]} == {
        (x, x ^ (63 if parity(x) else 0)) for x in range(64)}
    assert data["glue"]["residual_support_preserving_permutations"] == [list(range(6))]
    expected_profiles = {tuple(row["sizes"]) for row in result["permutations"]["orbit_profiles"]}
    assert {tuple(sorted(row["orbit_sizes"])) for row in data["permutation_profiles"]} == expected_profiles
    for row in data["permutation_profiles"]:
        sizes = row["orbit_sizes"]
        f = sizes.count(1)
        q = len(sizes) - f
        p = sum(s.bit_length() - 1 for s in sizes)
        assert (row["f"], row["q"], row["permutation_rank_upper"]) == (f, q, p)
        assert row["full_rank_upper"] == 30
        if f:
            assert row["nonzero_restricted_square_bound"] == 2 + 9*f//2 + 8*q + p
            if p:
                expected = (0 if f == 2 else 2) + 9*f//2 + 9*q + p
                assert row["zero_restricted_nonzero_global_square_bound"] == expected
    for row in data["exceptional_quotient_capacities"]:
        f, t, n = (row[k] for k in ("fixed_factors", "T_models", "N_models"))
        assert f == t + n
        assert row["quotient_linear_capacity"] == 3*t + 7*n//2
    # Independent counting of the n=4 producer inventories from the five
    # classified types: 15 lines, 35 planes, and 280 rank-four functions.
    assert data["or_pairs"]["or_forms"] == 1 + 15 + 35
    assert data["or_pairs"]["difference_types"] == {
        "linear": 15, "rank2_anisotropic": 35, "rank2_hyperbolic": 105,
        "rank2_defective": 420, "rank4_hyperbolic": 280}
    assert data["or_pairs"]["all_nonempty_subfamilies_checked"] == (
        15 * (2**16-1) + 105 * (2**8-1) + 735 * 3)
    for path, digest in data["source_sha256"].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest() == digest
    result["artifact_sha256"] = hashlib.sha256(artifact.read_bytes()).hexdigest()
    paths.append("scripts/round6_e8_purea.py")
    result["dependency_sha256"] = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
                                   for p in paths}
    target = ROOT / "results/round6_e8_purea_verification.json"
    target.write_text(json.dumps(result, indent=2) + "\n")
    print("PASS: three six-A ranks; F2^5 square-function classification; all 65,535 hyperbolic subfamilies; "
          f"all {result['permutations']['elementary_subgroups_of_S6']} elementary S6 groups")


if __name__ == "__main__":
    main()
