"""Independent local-weight and forbidden-image checks for quantum centrality."""
from itertools import product, permutations
from fractions import Fraction as F
from math import factorial
from pathlib import Path
from collections import Counter
import hashlib
import json
import os

ROOT = Path(__file__).resolve().parents[1]


def freeze(v):
    return tuple(tuple(x) for x in v)


def independently_reconstructed(p, a, b, twisted):
    if twisted:
        swap = [(0, 1, F(1, 2), 0), (1, 0, F(3, 2), 0), (2, 2, F(1), 0)]
        exceptional = [(0, 1, F(1, 4), 0), (1, 0, F(3, 4), 0)]
        spin = [(1, F(1, 2), 0), (3, F(1), 0)]
    else:
        swap = [(0, 0, F(0), 0), (1, 1, F(2), 0), (2, 2, F(1), 1)]
        exceptional = [(0, 0, F(0), 0), (1, 1, F(1), 1)]
        spin = [(0, F(0), 0), (2, F(1), 1)]
    factors = [swap]*p+[exceptional]*a+[spin]*b
    result = set()
    for word in product(*factors):
        u = word[:p]
        ex = word[p:p+a]
        ds = word[p+a:]
        weight = sum(x[2] for x in u)+sum(x[2] for x in ex)+sum(x[1] for x in ds)
        sign = sum(x[3] for x in u)+sum(x[3] for x in ex)+sum(x[2] for x in ds)
        if (twisted and weight.denominator != 1) or (not twisted and sign % 2):
            continue
        result.add((tuple(x[0] for x in u), tuple(x[1] for x in u),
                    tuple(x[0] for x in ex), tuple(x[1] for x in ex),
                    tuple(x[0] for x in ds)))
    return result


def transform(module, perm, flip):
    u, coset, e7, a1, d8 = module
    replacement = {0: 0, 1: 1, 2: 3, 3: 2}
    return (u, coset, e7, tuple(a1[j] for j in perm),
            tuple(replacement[x] if bit else x for x, bit in zip(d8, flip)))


def main():
    assert Path(os.environ.get("CONDA_PREFIX", "")).name == "instrMCPdev"
    artifact = ROOT/"results/round6_e8_quantum.json"
    data = json.loads(artifact.read_text())
    assert data["producer_sha256"] == hashlib.sha256((ROOT/"scripts/round6_e8_quantum.py").read_bytes()).hexdigest()
    action_total = rejected = 0
    enlarged_actions = enlarged_allowed = 0
    audited = set()
    for row in data["audits"]:
        p, a, b = row["p"], row["a"], row["b"]
        audited.add((p, a, b))
        fixed = independently_reconstructed(p, a, b, False)
        twisted = independently_reconstructed(p, a, b, True)
        assert fixed.isdisjoint(twisted)
        assert len(fixed) == row["fixed_module_count"]
        assert len(twisted) == row["twisted_module_count"]
        total = fixed | twisted
        covered = set()
        for witness in row["forbidden_actions_with_witnesses"]:
            perm, flip = tuple(witness["A1_permutation"]), tuple(witness["D8_flips"])
            source = freeze(witness["source"])
            target = freeze(witness["forbidden_image"])
            assert source in total
            assert target == transform(source, perm, flip)
            assert target not in total
            covered.add((perm, flip))
            rejected += 1
        for allowed in row["allowed_diagram_actions"]:
            perm, flip = tuple(allowed["A1_permutation"]), tuple(allowed["D8_flips"])
            assert {transform(m, perm, flip) for m in total} == total
            assert {transform(m, perm, flip) for m in fixed} == fixed
            covered.add((perm, flip))
        expected = set(product(permutations(range(a)), product(range(2), repeat=b)))
        assert covered == expected
        assert len(covered) == factorial(a)*2**b == row["candidate_diagram_actions"]
        assert len(row["allowed_diagram_actions"]) == 1
        action_total += len(covered)
        # Also audit relative Ising permutations, which the proof removes
        # analytically using the distinguished affine U_psi multiplicities.
        for relative_ising in permutations(range(p)):
            for perm, flip in expected:
                enlarged_actions += 1
                def enlarged_image(module):
                    target = transform(module, perm, flip)
                    return (target[0], tuple(target[1][j] for j in relative_ising), *target[2:])
                if all(enlarged_image(module) in total for module in total):
                    enlarged_allowed += 1
                    assert relative_ising == tuple(range(p))
                    assert perm == tuple(range(a)) and not any(flip)

    old = json.loads((ROOT/"results/neighbours_round5.json").read_text())
    expected_records = set()
    for row in old["E8_all_involution_classes"]:
        c, p, a, b, i = (row[k] for k in ("c", "swaps", "A_type_one", "B_type_zero", "identity_factors"))
        if p >= 1 and a+b and F(row["minimum_twisted_weight"]) > 1:
            assert (p, a, b) in audited
            expected_records.add((c, p, a, b, i))
    actual_records = {(r["c"], r["swaps"], r["A_type_one"], r["B_type_zero"], r["identity_factors"])
                      for r in data["records"]}
    assert actual_records == expected_records
    assert len(actual_records) == 52
    assert all(r["full_rank_exact"] == r["base_rank"] == 5*r["c"]//8 for r in data["records"])

    paths = ["scripts/round6_e8_quantum.py", "round6_e8_quantum.tex",
             "inputs/K7_REPORT.tex", "results/neighbours_round5.json"]
    out = {"status": "PASS", "new_exact_classes": 52, "support_types": len(audited),
           "residual_actions_checked": action_total, "forbidden_image_witnesses_checked": rejected,
           "including_relative_Ising_actions_checked": enlarged_actions,
           "including_relative_Ising_actions_allowed": enlarged_allowed,
           "artifact_sha256": hashlib.sha256(artifact.read_bytes()).hexdigest(),
           "dependency_sha256": {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths},
           "scope": "Independent arithmetic certificate; cyclic-duality and module branching remain explicit theorem inputs"}
    (ROOT/"results/round6_e8_quantum_verification.json").write_text(json.dumps(out, indent=2)+"\n")
    print(f"PASS: 52 exact classes; {len(audited)} support types; {action_total} residual actions, {rejected} forbidden witnesses; {enlarged_actions} with relative Ising permutations")


if __name__ == "__main__":
    main()
