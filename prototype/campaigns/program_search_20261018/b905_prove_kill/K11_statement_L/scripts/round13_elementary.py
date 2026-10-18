"""Mixed elementary-six gluing audit; exact binary certificates."""
from collections import Counter
from itertools import permutations
from pathlib import Path
import hashlib
import json
import sys

from lattice_exact import all_subspaces, binary_basis, binary_kernel, binary_span, solve_binary
from round9_phase import phase_equations, xor_contradiction
from round11_glue import selfdual_codes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round13"


def affine_permutations():
    for a, b, c in permutations(range(1, 8), 3):
        if len(binary_basis([a, b, c])) != 3:
            continue
        for t in range(8):
            yield tuple(t ^ (a if x & 1 else 0) ^ (b if x & 2 else 0) ^
                        (c if x & 4 else 0) for x in range(8))


def classify_shortened():
    codes, _ = selfdual_codes(10)
    shortened = set()
    for H in codes:
        for check in range(1, 32):
            C = binary_basis(binary_span(H)[v] for v in range(32)
                             if not (v & check).bit_count() % 2)
            if 1023 in binary_span(C):
                shortened.add(C)
    assert len(shortened) == 11475
    affine = list(affine_permutations())
    assert len(affine) == 1344
    memo, classes, counts = {}, {}, Counter()
    paired = 0
    for C in sorted(shortened):
        words = binary_span(C)
        if any(w.bit_count() == 2 for w in words):
            paired += 1
            continue
        basis = [1023]
        for w in C:
            if len(binary_basis([*basis, w])) > len(basis):
                basis.append(w)
        multiplicities = tuple(sum(sum(((basis[j+1] >> i) & 1) << j for j in range(3)) == x
                                   for i in range(10)) for x in range(8))
        if multiplicities not in memo:
            orbit = {tuple(multiplicities[p[x]] for x in range(8)) for p in affine}
            canonical = min(orbit)
            for v in orbit:
                memo[v] = canonical
        canonical = memo[multiplicities]
        classes.setdefault(canonical, C)
        counts[canonical] += 1
    return shortened, paired, [(key, classes[key], counts[key]) for key in sorted(classes)]


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    shortened, paired, classes = classify_shortened()
    print(json.dumps({"shortened": len(shortened), "paired": paired,
                      "unpaired_classes": [(x, n) for x, _, n in classes]}), flush=True)
    records = []
    for multiplicities, C, orbit in classes:
        extended = list(C)
        quotient = []
        for v in binary_kernel(C, 10):
            if len(binary_basis([*extended, v])) > len(extended):
                extended.append(v)
                quotient.append(v)
        assert len(quotient) == 2
        assert (quotient[0] & quotient[1]).bit_count() % 2
        H = binary_basis([*C, quotient[0] | (1 << 10), quotient[1] | (1 << 11)])
        ann = binary_kernel(H, 12)
        masks = [1 << i for i in range(10)]+[3072]
        models = []
        for check in range(1, 2048):
            if check.bit_count() == 2:  # equal character labels, not eleven blocks
                continue
            B = binary_kernel([check], 11)
            eq = phase_equations(B, ann, masks, 1023, 12)
            try:
                assignment = solve_binary(eq, 120)
            except ValueError:
                models.append({"check": check, "image_basis": B, "xor_contradiction": xor_contradiction(eq)})
            else:
                models.append({"check": check, "image_basis": B, "assignment": hex(assignment)})
        feasible = sum("assignment" in row for row in models)
        print(json.dumps({"multiplicities": multiplicities, "orbit": orbit,
                          "models": len(models), "feasible_sections": feasible}), flush=True)
        records.append({"column_multiplicities": multiplicities, "shortened_basis": C,
            "labelled_orbit_size": orbit, "glue_basis": H,
            "equation_test_vectors": binary_kernel(ann, 12),
            "models": models, "radical_feasible_models": feasible})
    data = {"scope": "elementary d=6: ten length-one blocks and one alternating length-two block, b>=10",
        "shortened_codes": len(shortened), "with_forbidden_pair": paired,
        "shortened_digest": hashlib.sha256(json.dumps(sorted(shortened), separators=(",", ":")).encode()).hexdigest(),
        "unpaired_classes": records, "all_mixed_shapes_excluded": all(not r["radical_feasible_models"] for r in records),
        "all_elementary_d6_excluded": False, "KILL": False}
    (OUT / "elementary_d6_mixed.json").write_text(json.dumps(data, indent=2)+"\n")


if __name__ == "__main__":
    main()
