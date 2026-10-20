"""Independent arithmetic verifier for the new pure-swap certificates."""
from fractions import Fraction
from math import comb
from pathlib import Path
from collections import Counter
import hashlib
import json
import os
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def partitions(n, minimum=1):
    if n == 0:
        yield []
    for k in (1, 2, 4):
        if minimum <= k <= n:
            for tail in partitions(n-k, k):
                yield [k]+tail


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    data = json.loads((ROOT/"results/round6_e8.json").read_text())
    assert data["producer_sha256"] == hashlib.sha256((ROOT/"scripts/round6_e8.py").read_bytes()).hexdigest()
    expected_classes = {(48, 3, 0, 0, 0), (56, 3, 0, 0, 1),
                        (64, 3, 0, 0, 2), (64, 4, 0, 0, 0)}
    expected_classes |= {(8*t, 0, 0, 2, t-2) for t in range(5, 9)}
    expected_classes |= {(8*t, 1, 2, 0, t-4) for t in range(6, 9)}
    expected_classes |= {(8*t, 0, 2, 1, t-3) for t in range(5, 9)}
    found = set()
    for row in data["records"]:
        p, a, b, u = (row[k] for k in ("swaps", "A_type_one", "B_type_zero", "identity_factors"))
        assert 2*p+a+b+u == row["c"]//8
        found.add((row["c"], p, a, b, u))
        assert row["full_rank_exact"] == 5*row["c"]//8
        assert row["gain_bound"] == 0
    assert found == expected_classes

    orbit_checks = []
    for core in data["cores"]:
        p = core["p"]
        rows = core["branching"]
        sector_counts = Counter(row["sector"] for row in rows)
        for twisted in (False, True):
            expected = sum(comb(p, s)*2**(p-s) for s in range(p+1)
                           if s % 2 == (p % 2 if twisted else 0))
            assert sector_counts["twisted" if twisted else "untwisted"] == expected
        counts_by_weight = Counter()
        # Count using multinomial U-label multiplicities, without generating
        # the ordered labels used by the producer.
        for twisted in (False, True):
            for ns in range(p+1):
                if ns % 2 != (p % 2 if twisted else 0):
                    continue
                for npsi in range(p-ns+1):
                    nzero = p-ns-npsi
                    weight = Fraction(ns)+(Fraction(nzero, 2)+Fraction(3*npsi, 2)
                                            if twisted else 2*npsi)
                    mult = comb(p, ns)*comb(p-ns, npsi)
                    counts_by_weight[("twisted" if twisted else "untwisted", str(weight))] += mult
        actual = Counter((row["sector"], row["top_weight"]) for row in rows)
        assert actual == counts_by_weight
        for orbit_sizes in partitions(p):
            rank_bound = sum(size.bit_length()-1 for size in orbit_sizes)
            ordinary = p+9*len(orbit_sizes)+rank_bound
            assert ordinary <= 10*p
            orbit_checks.append({"p": p, "orbit_sizes": orbit_sizes,
                                 "permutation_rank_upper": rank_bound,
                                 "ordinary_rank_upper": ordinary})
        # Concrete enumeration records must lie beneath the independently
        # derived bound for their regular orbit decomposition.
        for row in core["elementary_permutation_groups"]:
            assert row["permutation_rank"] <= sum(s.bit_length()-1 for s in row["orbit_sizes"])

    a = sp.symbols("a0:4")
    eps = sp.Symbol("eps")
    equations = [a[i]+a[j] for i in range(4) for j in range(i+1, 4)]
    equations += [a[i]*a[j] for i in range(4) for j in range(i+1, 4)]
    equations += [eps**2-1]
    ideal = sp.groebner(equations, *a, eps)
    assert all(ideal.reduce(x)[1] == 0 for x in a)
    assert ideal.reduce(eps**2-1)[1] == 0
    assert list(ideal) == [*a, eps**2-1]

    # Independent exact quadratic-space check for the exceptional semispin
    # restriction. Representatives of E_16/<1> have their last bit zero.
    words = [w for w in range(1 << 15) if w.bit_count() % 2 == 0]
    qcounts = Counter((w.bit_count()//2) % 2 for w in words)
    assert qcounts == {0: 8256, 1: 8128}
    assert qcounts[0]-qcounts[1] == 128  # plus type, dimension fourteen
    d4counts = Counter(w.bit_count() % 2 for w in range(1 << 7))
    assert d4counts == {0: 64, 1: 64}

    # Polarization independently checks the exact master-bound hypotheses.
    doubly_even = [w for w in range(1 << 8) if w.bit_count() % 4 == 0]
    polar_checks = 0
    for x in doubly_even:
        for y in doubly_even:
            if (x ^ y).bit_count() % 4:
                continue
            is_linear = ((x.bit_count()+y.bit_count()-(x ^ y).bit_count())//4) % 2 == 0
            assert is_linear == ((x & y).bit_count() % 4 == 0)
            polar_checks += 1
    for row in data["affine_spectator_bounds"]:
        u = row["E8_spectators"]
        assert row["E7_pair_NN_code_bound"]+row["E7_pair_NN_sign_kernel"]-u == row["E7_pair_bound"]
        assert row["Spin20_zero_code_bound"]+1 == row["Spin20_zero_bound"]
        assert row["Spin20_E7_pair_NN_linear_code_bound"]+row["Spin20_E7_pair_NN_sign_kernel"]-u == row["D10_E7_pair_bound"]
        assert row["swap_AA_bound"] == 9+3+row["E7_pair_bound"]
    assert all(row["total_cost"] <= 10 for row in data["D16_projective_parameters"])

    dependency_paths = ["scripts/round6_e8.py", "round6_e8.tex",
                        "inputs/COMBINATORIAL_CORE.md", "inputs/K7_REPORT.tex"]
    out = {"status": "PASS", "new_exact_classes": len(found),
           "artifact_sha256": hashlib.sha256((ROOT/"results/round6_e8.json").read_bytes()).hexdigest(),
           "dependency_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in dependency_paths},
           "independent_methods": ["multinomial branch-weight count",
               "regular elementary orbit partitions", "exact Griess-frame Groebner ideal",
               "exact semispin quotient quadratic count", "master-bound polarization identity"],
           "orbit_checks": orbit_checks,
           "frame_ideal": list(map(str, ideal)),
           "D16_d2_quadratic_counts": dict(qcounts),
           "D16_d4_linear_counts": dict(d4counts),
           "master_polarization_pairs_checked": polar_checks,
           "scope": "Finite arithmetic only; representation-theoretic inputs remain explicit in round6_e8.tex"}
    (ROOT/"results/round6_e8_verification.json").write_text(json.dumps(out, indent=2)+"\n")
    print("PASS: fifteen classes; independent branch, orbit, frame, semispin and master checks")


if __name__ == "__main__":
    main()
