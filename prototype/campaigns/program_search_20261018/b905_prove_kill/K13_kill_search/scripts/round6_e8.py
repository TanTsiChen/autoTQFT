"""Arithmetic certificates for new full E8 orbifold bounds in round six.

The VOA branching and automorphism arguments are in round6_e8.tex.
This producer checks their finite module bookkeeping, not the VOA inputs.
"""
from fractions import Fraction
from itertools import product, permutations
from pathlib import Path
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]
U = (Fraction(0), Fraction(3, 2), Fraction(15, 16))
I = (Fraction(0), Fraction(1, 2), Fraction(1, 16))
NAMES = ("0", "psi", "sigma")


def branching(p):
    out = []
    for twisted in (0, 1):
        for labels in product(range(3), repeat=p):
            sigma = sum(x == 2 for x in labels)
            if sigma % 2 != (twisted*p) % 2:
                continue
            partners = tuple(1-x if twisted and x < 2 else x for x in labels)
            weight = sum(U[x] + I[y] for x, y in zip(labels, partners))
            assert weight.denominator == 1
            out.append({"sector": "twisted" if twisted else "untwisted",
                        "U": [NAMES[x] for x in labels],
                        "Ising": [NAMES[y] for y in partners],
                        "top_weight": str(weight)})
    return out


def compose(a, b):
    return tuple(a[b[i]] for i in range(len(a)))


def elementary_permutation_subgroups(p):
    identity = tuple(range(p))
    involutions = [g for g in permutations(range(p)) if compose(g, g) == identity]
    groups = {frozenset([identity])}
    todo = list(groups)
    while todo:
        H = todo.pop()
        for g in involutions:
            if g in H or any(compose(g, h) != compose(h, g) for h in H):
                continue
            K = H | {compose(g, h) for h in H}
            if K not in groups:
                groups.add(K)
                todo.append(K)
    rows = []
    for H in groups:
        unseen = set(range(p))
        sizes = []
        while unseen:
            i = min(unseen)
            orbit = {g[i] for g in H}
            sizes.append(len(orbit))
            unseen -= orbit
        rank = len(H).bit_length()-1
        o = len(sizes)
        bound = p + 9*o + rank
        assert rank <= p-o
        assert bound <= 10*p
        rows.append({"permutation_rank": rank, "orbit_sizes": sorted(sizes),
                     "ordinary_rank_bound": bound})
    return sorted(rows, key=lambda x: (x["permutation_rank"], x["orbit_sizes"]))


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    old = json.loads((ROOT/"results/neighbours_round5.json").read_text())
    records = []
    for row in old["E8_all_involution_classes"]:
        p, a, b = row["swaps"], row["A_type_one"], row["B_type_zero"]
        family = None
        if p in (3, 4) and a == b == 0:
            family = "pure swaps"
        elif (p, a, b) == (0, 0, 2):
            family = "D16 plus E8 spectators"
        elif (p, a, b) == (1, 2, 0) and row["identity_factors"] >= 2:
            family = "swap/two-A enhancement"
        elif (p, a, b) == (0, 2, 1):
            family = "D10 E7 squared plus E8 spectators"
        if family is None:
            continue
        c = row["c"]
        u = row["identity_factors"]
        records.append({"class": f"E8(t={c//8};p={p},a={a},b={b},i={u})",
                        "c": c, "base_rank": 5*c//8,
                        "swaps": p, "A_type_one": a, "B_type_zero": b,
                        "identity_factors": u, "family": family,
                        "gain_bound": 0, "full_rank_exact": 5*c//8,
                        "core_ordinary_rank_upper": 10*p if family == "pure swaps" else None,
                        "verdict": "excluded: exact anomaly-free rank 5c/8",
                        "certificate": "round6_e8.tex, " + family,
                        "dependencies": ["regular orbifold transport",
                            "E8_2 / Ising branching and fusion",
                            "ordinary E8 rank nine", "full E8 spectator tensor bound",
                            "binary master bound, COMBINATORIAL_CORE.md section W",
                            "K7 E7 models and D10 E7 squared glue proof"]})
    assert len(records) == 15
    records.sort(key=lambda x: (-x["c"], x["class"]))
    cores = []
    for p in (3, 4):
        rows = branching(p)
        commutant = [r for r in rows if set(r["U"]) == {"0"}]
        assert len(commutant) == (1 if p == 3 else 2)
        assert min(Fraction(r["top_weight"]) for r in rows
                   if r["sector"] == "twisted") >= 2
        distinguished = []
        for i in range(p):
            labels = ["0"]*p
            labels[i] = "psi"
            summands = [r for r in rows if r["U"] == labels]
            cs = sorted(sum(I[NAMES.index(x)] for x in r["Ising"]) for r in summands)
            assert cs == ([Fraction(1, 2)] if p == 3 else [Fraction(1, 2), Fraction(3, 2)])
            distinguished.append({"factor": i, "coset_top_weights": list(map(str, cs))})
        cores.append({"p": p, "c": 16*p, "branching": rows,
                      "commutant_branching": commutant,
                      "distinguished_psi_multiplicities": distinguished,
                      "frame_fixing_scalar_kernel_rank_upper": p,
                      "elementary_permutation_groups": elementary_permutation_subgroups(p)})
    affine_bounds = []
    for u in range(7):
        affine_bounds.append({"E8_spectators": u,
            "E8_linear_capacity": 5*u,
            "D16_joint_bound": 10+5*u,
            "E7_pair_NN_code_length": 16*u+16,
            "E7_pair_NN_code_bound": 5*(16*u+16)//16,
            "E7_pair_NN_sign_kernel": u+3,
            "E7_pair_NN_cover_rank": u,
            "E7_pair_bound": 8+5*u,
            "swap_AA_bound": 20+5*u,
            "Spin20_zero_code_length": 16*u+20,
            "Spin20_zero_code_bound": (5*(16*u+20)-8)//16,
            "Spin20_zero_bound": 6+5*u,
            "Spin20_linear_bound": 7+5*u,
            "Spin20_E7_pair_NN_code_length": 16*u+36,
            "Spin20_E7_pair_NN_linear_code_bound": 5*(16*u+36)//16,
            "Spin20_E7_pair_NN_sign_kernel": u+4,
            "D10_E7_pair_bound": 15+5*u})
    d16_projective = []
    for s in range(6):
        for eps in (0, 1):
            d = 2**(s+eps)
            if d == 1 or 32 % d:
                continue
            restricted = 7 if d == 2 else 6 if d == 4 else 32//d-1
            bound = 2*s+eps+restricted
            assert bound <= 10
            d16_projective.append({"s": s, "epsilon": eps, "d": d,
                                   "restricted_cost": restricted, "total_cost": bound})
    out = {"status": "PASS finite arithmetic; VOA inputs stated in the proof",
           "newly_closed_classes": len(records), "records": records, "cores": cores,
           "affine_spectator_bounds": affine_bounds,
           "D16_projective_parameters": d16_projective,
           "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (ROOT/"results/round6_e8.json").write_text(json.dumps(out, indent=2)+"\n")
    print("PASS: fifteen newly closed E8 classes; affine spectator and full pure-swap bounds")


if __name__ == "__main__":
    main()
