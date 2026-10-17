"""Exact ingredients for the No. 39 exclusion, not a machine proof of it.

The report supplies the compact-group classification and the passage from an
arbitrary elementary subgroup to these matrix and sign-code profiles.
"""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

from check_bounds import rank, span, subspaces

ROOT = Path(__file__).resolve().parents[1]


def central_kernels():
    rows = []
    # Center coordinates (v,s,p,a,b) for Spin(12), Sp(4), Spin(7)^2.
    # Even cocharacter norm requires s+a+b=0. The kernel has rank three.
    for basis in subspaces(4):
        if len(basis) != 3:
            continue
        c = []
        for x in span(basis):
            v, s, p, a = [(x >> i) & 1 for i in range(4)]
            c.append(v + 2*s + 4*p + 8*a + 16*(s ^ a))

        def pairing(x, y):
            v, s, p, a, b = [(x >> i) & 1 for i in range(5)]
            V, S, P, A, B = [(y >> i) & 1 for i in range(5)]
            return (v*S + s*V + s*S + p*P + a*A + b*B) & 1

        dual = [y for y in range(32) if all(pairing(x, y) == 0 for x in c)]
        norms = [(0, Fraction(1), Fraction(3, 2), Fraction(3, 2))[y & 3]
                 + ((y >> 2) & 1)
                 + Fraction(3, 2)*(((y >> 3) & 1) + ((y >> 4) & 1))
                 for y in dual]
        even = all(n % 2 == 0 for n in norms)
        new_roots = any(y and n == 2 for y, n in zip(dual, norms))
        rows.append(dict(kernel=sorted(c), dual_glue=dual,
                         minimum_U_coset_norms=[str(n) for n in norms],
                         U_even=even, new_norm2_roots=new_roots,
                         accepted=even and not new_roots))
    accepted = [r for r in rows if r["accepted"]]
    assert len(rows) == 15 and len(accepted) == 2
    assert all(5 in r["kernel"] and 25 in r["kernel"] for r in accepted)
    assert sorted(span([5, 25, 18])) in [r["kernel"] for r in accepted]
    # The B-factor swap, accompanied by the D6 diagram involution, preserves C.
    c = set(span([5, 25, 18]))
    def outer(x):
        v, s, p, a, b = [(x >> i) & 1 for i in range(5)]
        return (v ^ s) + 2*s + 4*p + 8*b + 16*a
    assert {outer(x) for x in c} == c
    # Z(G) has dimension two; its fixed subspace has dimension one.
    differences = [x ^ outer(x) for x in (1, 2, 4, 8, 16)]
    fixed_center = 2 - (rank([5, 25, 18] + differences) - 3)
    assert fixed_center == 1
    return dict(candidates=rows, outer_fixed_center_rank=fixed_center)


def linear_OR_subspaces():
    """Maximum rank where OR(x)+OR(y) is linear, for 0 <= p <= 3."""
    rows = []
    for p in range(4):
        mask = (1 << p) - 1
        def f(z):
            return int(bool(z & mask)) ^ int(bool(z >> p))
        best, count = 0, 0
        for basis in subspaces(2*p):
            values = {0: 0}
            for x in basis:
                values.update({y ^ x: fy ^ f(x) for y, fy in list(values.items())})
            if all(f(x) == v for x, v in values.items()):
                count += 1
                best = max(best, len(basis))
        rows.append(dict(p=p, maximum_linear_restriction_rank=best,
                         subspaces_with_linear_restriction=count))
    assert [r["maximum_linear_restriction_rank"] for r in rows] == [0, 2, 2, 3]
    return rows


def coupled_kernel_profiles():
    # T=(Sp(4) x Spin(7)^2)/<(-I,-1,-1)> has two central bits.
    # s is half the common commutator rank. The B sign space is plus
    # dimension six. p bounds the q=0 radical in either B projection.
    M = {0: 0, 1: 2, 2: 2, 3: 3}
    rows = []
    for kind, s, t, p, odd_sign in (
            ("real", 0, 3, 3, 1),
            ("real", 1, 1, 2, 0),
            ("quaternionic", 1, 3, 1, 1),
            ("real", 2, 0, 1, 0),
            ("quaternionic", 2, 1, 0, 0)):
        bound = 2 + 2*s + t - odd_sign + M[p]
        rows.append(dict(type=kind, s=s, q_nonzero_on_radical=False,
                         Sp_radical_bound=t, B_singular_radical_bound=p,
                         sign_anomaly_loss=odd_sign, bound=bound,
                         bound_with_fixed_center=bound-1))
    for s in range(3):
        t0, p = 4//(2**s)-1, 2-s
        odd_sign = int(s == 0)
        bound = 2 + 2*s + 1 + t0 - odd_sign + M[p]
        rows.append(dict(type="complex", s=s, q_nonzero_on_radical=True,
                         Sp_q_zero_radical_bound=t0,
                         B_singular_radical_bound=p,
                         sign_anomaly_loss=odd_sign, bound=bound,
                         bound_with_fixed_center=bound-1))
    assert max(r["bound"] for r in rows) == 8
    assert max(r["bound_with_fixed_center"] for r in rows) == 7
    return rows


def main():
    d = [(x.bit_count()//2) & 1 for x in range(1 << 12)
         if x.bit_count() % 2 == 0]
    b = [(x.bit_count()//2) & 1 for x in range(1 << 7)
         if x.bit_count() % 2 == 0]
    assert Counter(d) == {0: 992, 1: 1056}
    assert Counter(b) == {0: 36, 1: 28}
    assert sum(1-2*x for x in d) * sum(1-2*x for x in b) == -512
    real_q = dict(dimension=17, polar_rank=16, radical_dimension=1,
                  gauss_sum=-512, witt_index=8)
    # The sign-code square conditions for the kernel over PSp(4).
    checked = 0
    for w in range(0, 13, 2):
        for a in range(0, 8, 2):
            for b in range(0, 8, 2):
                if len({(w//2) & 1, (a//2) & 1, (b//2) & 1}) != 1:
                    continue
                anomaly = Fraction(2*w+a+b, 4)
                assert anomaly.denominator == 1
                assert (anomaly % 2 == 0) == (a == b)
                checked += 1
    # All non-real projective orthogonal profiles in dimension twelve.
    nonreal = []
    for s in range(4):
        if 12 % (2**s) == 0 and s:
            nonreal.append(dict(type="real", s=s, rank_bound=2*s+12//(2**s)-1))
        if 12 % (2**(s+1)) == 0 and s:
            nonreal.append(dict(type="quaternionic", s=s,
                                rank_bound=2*s+12//(2**(s+1))-1))
        if 6 % (2**s) == 0:
            nonreal.append(dict(type="complex", s=s, rank_bound=2*s+6//(2**s)))
    assert max(r["rank_bound"] for r in nonreal) == 7
    result = dict(status="PASS: No. 39 finite supporting calculations",
                  central_quotient=central_kernels(),
                  real_kernel_quadratic_space=real_q,
                  checked_sign_weight_triples=checked,
                  OR_linear_restriction_bounds=linear_OR_subspaces(),
                  coupled_kernel_profiles=coupled_kernel_profiles(),
                  PSO12_nonreal_profiles=nonreal,
                  inner_real_bound=9+6, inner_nonreal_bound=8+7,
                  outer_real_bound=8+6+1, outer_nonreal_bound=7+7+1,
                  final_upper_bound=15,
                  limitation="Representation-theoretic completeness is proved in K6_REPORT.tex.")
    (ROOT / "results/no39_checks.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("status", "final_upper_bound", "limitation")}, indent=2))


if __name__ == "__main__":
    main()
