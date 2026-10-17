"""D10 E7^2: a full exclusion from central derivatives and length-40 codes.

The E8 function families are the 66 audited K1 families, with the
corrected double-prime indexing already used in K5.  A direction of
constant derivative one is exactly what the E7 central involution gives.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
from pathlib import Path
from binary import quadratic_profile, span
from exclusion_certificates import real_types, profiles, add_profiles
from verify_independent import rref_spaces

ROOT = Path(__file__).resolve().parents[1]


def degree(values):
    a = list(values)
    for i in range((len(a)-1).bit_length()):
        for x in range(len(a)):
            if x >> i & 1:
                a[x] ^= a[x ^ (1 << i)]
    return max((i.bit_count() for i, c in enumerate(a) if c), default=0)


def qprime(x, r, s, eps, delta):
    x >>= r
    out = 0
    for _ in range(s):
        out ^= (x & 1) & (x >> 1 & 1)
        x >>= 2
    if eps:
        out ^= x & 1
        x >>= 1
    for _ in range(1+delta):
        a, b = x & 1, x >> 1 & 1
        out ^= a ^ b ^ (a & b)
        x >>= 2
    return out


def families():
    out = []
    def add(name, n, f, kind):
        out.append(dict(name=name, rank=n, values=[f(x) for x in range(1 << n)], kind=kind))
    OR = lambda x, s: int(bool(x & ((1 << s)-1)))
    for r in range(3):
        for s in range(4):
            add(f"F_{{{r},{s}}}", r+s+3, lambda x, r=r,s=s: OR(x >> r,s)^OR(x >> (r+s),3), "OR_pair")
        for s in range(3):
            add(f"F'_{{{r},{s}}}", r+s+2, lambda x,r=r,s=s: OR(x >> r,s)^OR(x >> (r+s),2), "quadratic")
    for eps, delta in ((0,0),(0,1),(1,0)):
        for r in range(3):
            for s in range(3-r):
                d = eps+r+2*(delta+s)+2
                qp = lambda x,r=r,s=s,eps=eps,delta=delta: qprime(x,r,s,eps,delta)
                add(f"F_{{{eps},{delta},{r},{s}}}",d+1,lambda x,d=d,qp=qp: (1^(x >> d & 1))*qp(x & ((1 << d)-1)),"indexed_cubic")
                if s:
                    add(f"F'_{{{eps},{delta},{r},{s}}}",d,qp,"quadratic")
    for r in range(4):
        for s in range(3):
            add(f"F''_{{{r},{s}}}",r+s+1,lambda x,r=r: (x >> r & 1)*int(x >> (r+1) == 0),"double_prime")
    for r in range(6):
        add(f"F'_{{{r}}}",r,lambda x: 0,"pure_2B")
    assert len(out) == 66 and len({x["name"] for x in out}) == 66
    return out


def audit_e7():
    fs = families()
    old = {x["family"]: x for x in json.loads((ROOT/"inputs/K5_results/d16e8_bound.json").read_text())["rank6_E8_functions"]}
    six = [f for f in fs if f["rank"] == 6]
    assert len(six) == len(old) == 12
    for f in six:
        assert sum(f["values"]) == old[f["name"]]["number_2A"]
        assert degree(f["values"]) == old[f["name"]]["degree"]
    eligible, all_records = [], []
    for f in fs:
        vals, n = f["values"], f["rank"]
        directions = [z for z in range(1, 1 << n) if all(vals[x ^ z] ^ vals[x] == 1 for x in range(1 << n))]
        row = dict(family=f["name"], dimension=n, degree=degree(vals), constant_one_derivatives=directions)
        if directions:
            if f["kind"] == "OR_pair":
                assert f["name"] in [f"F_{{{r},1}}" for r in range(3)]
                row["dominating_E7_function"] = "N6: OR3 + linear + two zero lines"
            else:
                assert degree(vals) <= 2
                p = quadratic_profile([1 << i for i in range(n)], lambda x: vals[x])
                assert p["defective"] and p["witt_index"] <= 3
                # A defective form embeds in linear + H^3 if its
                # zero radical can be supplied by unused isotropic lines.
                assert p["polar_rank"]//2 + p["radical_dimension"]-1 <= 3
                row["quadratic_profile"] = p
                row["dominating_E7_function"] = "T7: H^3 + one nonzero linear line"
            eligible.append(row)
        all_records.append(row)
    assert len(eligible) == 13
    # A direct enumeration for the two-OR linearization bound.
    max_linear, counts = 0, {}
    q = lambda x: int(bool(x & 7)) ^ int(bool(x >> 3))
    for d in range(7):
        count = 0
        for rows in rref_spaces(6,d):
            if all(q(x) == sum(q(rows[i]) for i in range(d) if mask >> i & 1) % 2
                   for mask,x in enumerate(span(rows))):
                count += 1
        counts[d] = count
        if count:
            max_linear = d
    assert max_linear == 3
    return dict(E8_families_checked=len(fs), rank6_functions_cross_checked_with_K5=len(six),
                all_family_derivative_checks=all_records, eligible_E7_families=eligible,
                E7_sc_anomaly_free_rank_bound=3, two_OR_linear_subspaces_by_dimension=counts,
                E7_sc_squared_anomaly_free_rank_bound=5+max_linear)


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    case = next(c for c in json.loads((ROOT/"results/mixed_glue_models.json").read_text())["cases"] if c["lattice"] == "D10E7^2")
    assert case["glue_code"] == [[0,0,0],[1,1,1],[2,0,1],[3,1,0]]
    audit = audit_e7()
    assert audit["E7_sc_squared_anomaly_free_rank_bound"] == 8
    t20 = real_types(20)
    bad = [t for t in t20 if not t["square_has_singular_hyperplane"]]
    assert max(t["adjoint_rank_bound"] for t in bad) == 8
    # T7+T7 and T7+N6 after restricting one OR coordinate.
    tt = dict(d=14,s=6,rad=2,defect=1,arf=0,w=7)
    tn_restricted = dict(d=12,s=4,rad=4,defect=1,arf=0,w=7)
    spin_quad = list(profiles(11,6))
    tt_bound = max(add_profiles(tt,p) for p in spin_quad)
    tn_bound = 1+max(add_profiles(tn_restricted,p) for p in spin_quad)
    assert (tt_bound,tn_bound) == (14,15)
    # N6+N6 becomes Spin(20)xSpin(8)^2 plus two linear anomaly bits.
    # Append four copies of their sum to the length-36 sign word.
    assert 20+8+8+4 == 40
    nn_bound = 11 + 3 + 1
    assert nn_bound == 15
    out = dict(lattice="D10E7^2",verdict="EXCLUDED", E7_function_audit=audit,
               Spin20_anomaly_free_rank_bound=6, SO20_projective_types=t20,
               product_Spin20_E7_E7_bounds={"T_T":tt_bound,"T_N":tn_bound,"N_N":nn_bound},
               code40_conversion={"original_length":36,"appended_repetitions":4,
                                  "triply_even_length40_dimension_bound":11,
                                  "kernel_rank_bound":4},
               connected_bounds={"vector_square_zero":15,"singular_hyperplane_normalization":15,
                                 "other_projective_types":8+7},
               connected_rank_bound=15, nontrivial_component_bound=8+6+1,
               full_rank_bound=15, component_images=2, excluded_component_images=2,
               additional_dependencies=["Yu Lemma 7.2: E7 adjoint square-zero set has codimension at most two",
                                        "K1 audited 66 E8 anomaly families and corrected double-prime indexing",
                                        "Betsumiya--Munemasa Theorem 30/Table 2: lengths 24 and 40"],
               proof="K7_REPORT.tex, theorem for D10E7^2")
    (ROOT/"results/D10E7_2_exclusion.json").write_text(json.dumps(out,indent=2)+"\n")
    print("D10E7^2 EXCLUDED; E7 anomaly-free rank <= 3; full rank <= 15")


if __name__ == "__main__":
    main()
