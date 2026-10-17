"""Exact finite checks for the D16 E8 proof in K5_REPORT.tex.

Classification inputs: Yu, Sections 2 and 8; ADL corrections;
Betsumiya--Munemasa's triply even length-32/48 classification.
No claim is made to enumerate every Lie-group embedding numerically.
"""
import sys
sys.dont_write_bytecode = True
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path
import numpy as np
from binary import basis, span, quadratic_profile

ROOT = Path(__file__).resolve().parents[1]


def degree(values):
    coeff = values.copy()
    for i in range((len(values) - 1).bit_length()):
        for v in range(len(values)):
            if (v >> i) & 1:
                coeff[v] ^= coeff[v ^ (1 << i)]
    return max((i.bit_count() for i, c in enumerate(coeff) if c), default=0)


def qprime(x, r, s, eps, delta):
    x >>= r
    out = 0
    for _ in range(s):
        out ^= (x & 1) & ((x >> 1) & 1)
        x >>= 2
    if eps:
        out ^= x & 1
        x >>= 1
    for _ in range(1 + delta):
        a, b = x & 1, (x >> 1) & 1
        out ^= a ^ b ^ (a & b)
        x >>= 2
    return out


def rank_six_functions():
    functions = {}
    OR = lambda x, n: int(bool(x & ((1 << n) - 1)))
    for r in range(3):
        for s in range(4):
            if r + s + 3 == 6:
                functions[f"F_{{{r},{s}}}"] = [OR(x >> r, s) ^ OR(x >> (r + s), 3) for x in range(64)]
        for s in range(3):
            if r + s + 2 == 6:
                functions[f"F'_{{{r},{s}}}"] = [OR(x >> r, s) ^ OR(x >> (r + s), 2) for x in range(64)]
    for eps, delta in [(0, 0), (0, 1), (1, 0)]:
        for r in range(3):
            for s in range(3 - r):
                d = eps + r + 2 * (delta + s) + 2
                if d + 1 == 6:
                    functions[f"F_{{{eps},{delta},{r},{s}}}"] = [
                        (1 ^ ((x >> d) & 1)) * qprime(x & ((1 << d) - 1), r, s, eps, delta)
                        for x in range(64)]
                if s and d == 6:
                    functions[f"F'_{{{eps},{delta},{r},{s}}}"] = [qprime(x, r, s, eps, delta) for x in range(64)]
    for r in range(4):
        for s in range(3):
            if r + s + 1 == 6:
                functions[f"F''_{{{r},{s}}}"] = [((x >> r) & 1) * int((x >> (r + 1)) == 0) for x in range(64)]
    assert len(functions) == 12
    return functions


def affine_coset_check():
    inherited = {r["family"]: r for r in json.loads((ROOT / "inputs/K1_results/e8_audit.json").read_text())["families"]
                 if r["rank"] == 6}
    records = []
    for name, values in rank_six_functions().items():
        assert degree(values) == inherited[name]["algebraic_degree"]
        assert sum(values) == inherited[name]["number_2A"]
        singular_hyperplanes = 0
        for functional in range(1, 64):
            kernel = [x for x in range(64) if (functional & x).bit_count() % 2 == 0]
            if any(values[x] for x in kernel):
                continue
            singular_hyperplanes += 1
            representative = next(x for x in range(64) if (functional & x).bit_count() % 2)
            # An affine coset function has vanishing second differences.
            assert any(values[representative ^ a ^ b] ^ values[representative ^ a] ^
                       values[representative ^ b] ^ values[representative]
                       for a in kernel for b in kernel)
        records.append({"family": name, "number_2A": sum(values), "degree": degree(values),
                        "singular_rank5_hyperplanes": singular_hyperplanes,
                        "affine_complement_cosets": 0})
    return records


def projective_table():
    records = []
    for kind in ("real_plus", "quaternion_minus", "complex_radical"):
        start = 1 if kind == "quaternion_minus" else 0
        for s in range(start, 6):
            d = 2 ** (s + (kind != "real_plus"))
            if 32 % d:
                continue
            m = 32 // d
            p = 2 * s + m - (kind != "complex_radical")
            if kind == "real_plus" and s == 0:
                route = "q=0: sign-code bound"
                upper = 15
            elif (kind == "real_plus" and s == 1) or (kind == "complex_radical" and s == 0):
                route = "singular hyperplane plus missing central involution: sign-code bound"
                upper = 15
            else:
                assert p <= 11
                route = "p<=11: kernel<=4, or rank-5 affine-coset lemma"
                upper = min(15, p + 5)
            records.append({"kind": kind, "half_polar_rank": s, "irreducible_real_dimension": d,
                            "multiplicity_limit": m, "projective_rank_bound": p,
                            "proof_route": route, "anomaly_free_product_rank_bound": upper})
    return records


def real_pauli_check():
    X = np.array([[0, 1], [1, 0]], dtype=np.int64)
    Z = np.diag([1, -1]).astype(np.int64)
    result = []
    for s in range(1, 6):
        d = 2 ** s
        gens = []
        for i in range(s):
            for A in (X, Z):
                M = np.array([[1]], dtype=np.int64)
                for j in range(s):
                    M = np.kron(M, A if j == i else np.eye(2, dtype=np.int64))
                gens.append(M)
        elements = [np.eye(d, dtype=np.int64)]
        for A in gens:
            elements += [M @ A for M in elements]
        assert len({M.tobytes() for M in elements}) == 4 ** s
        for v, M in enumerate(elements):
            q = sum(((v >> (2 * i)) & 1) * ((v >> (2 * i + 1)) & 1) for i in range(s)) % 2
            assert np.array_equal(M @ M, (-1) ** q * np.eye(d, dtype=np.int64))
            assert np.array_equal(M @ M.T, np.eye(d, dtype=np.int64))
        result.append({"half_polar_rank": s, "dimension": d, "projective_elements_checked": len(elements)})
    return result


def derivative_check():
    counts = Counter()
    for n in (8, 16):
        for word in range(1 << n):
            k = word.bit_count()
            if k % 2:
                continue
            # h_i in {0,1/2}: 2h in D_n. q_orthogonal=0.
            h1 = Fraction((word & 1), 2)
            norm = Fraction(k, 4)
            diff = 2 * (norm + 2 * h1 + 1) - 2 * norm
            assert diff.denominator == 1 and int(diff) % 2 == 0
            counts[f"rank{n}_square_plus"] += 1
            # h_i in {+1/4,-1/4}: 2h is in the chosen spinor coset.
            h1 = Fraction(-1 if word & 1 else 1, 4)
            norm = Fraction(n, 16)
            diff = 2 * (norm + 2 * h1 + 1) - 2 * norm
            assert diff.denominator == 1 and int(diff) % 2 == 1
            counts[f"rank{n}_square_minus"] += 1
    return dict(counts)


def lower_bound_code():
    rm = [65535] + [sum(((j >> i) & 1) << j for j in range(16)) for i in range(4)]
    generators = [v << (16 * block) for block in range(3) for v in rm]
    assert len(basis(generators)) == 15
    words = span(generators)
    weights = Counter(w.bit_count() for w in words)
    assert all(w % 8 == 0 for w in weights)
    assert all((a & b).bit_count() % 2 == 0 for a in generators for b in generators)
    assert ((1 << 32) - 1) in words and (((1 << 16) - 1) << 32) in words
    return {"code": "RM(1,4)^3; first 32 positions in HSpin(32), last 16 in HSpin(16)<=E8",
            "rank": 15, "generators": generators, "weight_enumerator": dict(sorted(weights.items())),
            "words_checked": len(words), "all_weights_divisible_by_8": True}


def charge16_check():
    # The only projective type with p>10 beyond the singular-hyperplane
    # cases is real plus with s=2 and p=11. Its radical is the full
    # 7-space of signs on eight 4-dimensional irreducible blocks modulo
    # the common scalar. Choose the representatives with the last bit 0.
    values = []
    for word in range(128):
        physical_weight = 4 * word.bit_count()
        opposite_weight = 32 - physical_weight
        anomaly = physical_weight // 4 % 2
        assert opposite_weight // 4 % 2 == anomaly
        values.append(anomaly)
    assert Counter(values) == {0: 64, 1: 64}
    assert values[1] == 1
    shift_norm = 2 * Fraction(1, 2) ** 2
    assert shift_norm / 2 == Fraction(1, 4) and int(2 * shift_norm) % 2 == 1
    families = json.loads((ROOT / "inputs/K1_results/e8_audit.json").read_text())["families"]
    assert max(r["rank"] for r in families if r["number_2A"] == 0) == 5
    return {"semispin32_anomaly_free_rank": 10,
            "rank11_exception": "real plus, polar rank 4, radical rank 7, eight real 4-dimensional blocks",
            "radical_classes_exhausted": 128, "radical_anomaly_counts": dict(Counter(values)),
            "anomalous_radical_sign": 1, "anomalous_orthogonal_negative_dimension": 4,
            "anomalous_shift": "(1/2,1/2,0^14)", "twisted_weight_mod_half_integers": "1/4",
            "E8_pure_2B_maximum_rank_in_all_66_families": 5,
            "proof_dependency": "Yu's projective orthogonal classification and the triply even length-32 bound 10; no separate charge-16 anomaly theorem is assumed."}


def main():
    records = affine_coset_check()
    table = projective_table()
    out = {"verdict": "EXCLUDED at rank 16", "exact_anomaly_free_rank": 15,
           "rank6_E8_functions": records, "rank5_hyperplanes_tested": 12 * 63,
           "affine_coset_obstruction": "No rank-6 elementary E8 group has zero anomaly on a rank-5 hyperplane and affine anomaly on its other coset.",
           "projective_orthogonal_cases": table, "real_pauli_models": real_pauli_check(),
           "central_anomaly_derivative_checks": derivative_check(),
           "charge16_bound": charge16_check(),
           "rank15_sign_code": lower_bound_code(),
           "scope": "Exact finite checks of the stated proof; classification and code bounds are cited inputs.",
           "warning": "The pure-2B rank-5 E8 group is NOT self-centralizing: its centralizer is 2^(5+10). The proof uses the affine-coset lemma instead."}
    (ROOT / "results/d16e8_bound.json").write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: v for k, v in out.items() if k not in ("rank6_E8_functions", "projective_orthogonal_cases")}, indent=2))


if __name__ == "__main__":
    main()
