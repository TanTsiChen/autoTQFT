"""Exact module-support audit for unenhanced E8 swap/inner orbifolds.

The full-group reduction and split-character argument are in
round6_e8_quantum.tex.  This audit does not assume every permitted
diagram action lifts: excluding more ambient actions is unnecessary.
"""
from itertools import product, permutations
from fractions import Fraction
from pathlib import Path
from collections import Counter
import json
import hashlib
import os

ROOT = Path(__file__).resolve().parents[1]


def support(p, a, b, twisted):
    out = set()
    for u in product(range(3), repeat=p):
        sigma = sum(j == 2 for j in u)
        ising = tuple(1-j if twisted and j < 2 else j for j in u)
        for x in product(range(2), repeat=a):
            y = tuple(1-j if twisted else j for j in x)
            for z in product(range(2), repeat=b):
                if (sigma+sum(x)+sum(z)) % 2 != (p+b+a//2 if twisted else 0) % 2:
                    continue
                # D8 labels: 0=vacuum, 1=vector, 2=spinor, 3=conjugate spinor.
                d = tuple(1+2*j if twisted else 2*j for j in z)
                out.add((u, ising, x, y, d))
    return out


def image(label, permutation, flips):
    u, ising, x, y, d = label
    yp = tuple(y[j] for j in permutation)
    dp = tuple(j ^ f if j >= 2 else j for j, f in zip(d, flips))
    return u, ising, x, yp, dp


def audit(p, a, b):
    fixed = support(p, a, b, False)
    twisted = support(p, a, b, True)
    assert fixed.isdisjoint(twisted)
    total = fixed | twisted
    rows = []
    obstruction_examples = []
    candidate_count = 0
    for perm in permutations(range(a)):
        for flips in product(range(2), repeat=b):
            candidate_count += 1
            outside = next((v for v in total if image(v, perm, flips) not in total), None)
            if outside is not None:
                obstruction_examples.append({"A1_permutation": list(perm), "D8_flips": list(flips),
                    "source": outside, "forbidden_image": image(outside, perm, flips)})
                continue
            preserves = all(image(v, perm, flips) in fixed for v in fixed)
            rows.append({"A1_permutation": list(perm), "D8_flips": list(flips),
                         "preserves_quantum_fixed_sector": preserves})
    assert all(row["preserves_quantum_fixed_sector"] for row in rows)
    return {"p": p, "a": a, "b": b,
            "fixed_module_count": len(fixed), "twisted_module_count": len(twisted),
            "candidate_diagram_actions": candidate_count, "allowed_diagram_actions": rows,
            "forbidden_actions_with_witnesses": obstruction_examples,
            "full_group_preserves_quantum_fixed_sector": True}


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    old = json.loads((ROOT/"results/neighbours_round5.json").read_text())
    additional = json.loads((ROOT/"results/round6_e8.json").read_text())
    closed = {(r["c"], r["swaps"], r["A_type_one"], r["B_type_zero"])
              for r in additional["records"]}
    audits = {}
    records = []
    for row in old["E8_all_involution_classes"]:
        p, a, b, i, c = (row[k] for k in ("swaps", "A_type_one", "B_type_zero", "identity_factors", "c"))
        if p == 0 or a+b == 0 or Fraction(row["minimum_twisted_weight"]) <= 1:
            continue
        key = (p, a, b)
        if key not in audits:
            audits[key] = audit(*key)
        if row["full_rank_upper"] is not None or (c, p, a, b) in closed:
            continue
        records.append({"class": f"E8(t={c//8};p={p},a={a},b={b},i={i})",
            "c": c, "base_rank": 5*c//8, "gain_bound": 0,
            "swaps": p, "A_type_one": a, "B_type_zero": b, "identity_factors": i,
            "full_rank_exact": 5*c//8, "verdict": "excluded: exact anomaly-free rank 5c/8",
            "certificate": "round6_e8_quantum.tex, intrinsic quantum involution and pointwise affine kernel",
            "audit_key": str(key)})
    records.sort(key=lambda r: (-r["c"], -r["swaps"], -r["B_type_zero"], -r["A_type_one"]))
    out = {"status": "PASS full module-support audit; group-theoretic proof in accompanying TeX",
        "newly_closed_classes": len(records), "records": records,
        "audits": list(audits.values()),
        "audit_count": len(audits),
        "scope": "All unenhanced p>=1 with a+b>0 have central quantum involution and full bound via the pointwise affine kernel",
        "producer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (ROOT/"results/round6_e8_quantum.json").write_text(json.dumps(out, indent=2)+"\n")
    print("PASS:", len(audits), "support audits;", len(records), "new exact mixed-swap classes")


if __name__ == "__main__":
    main()
