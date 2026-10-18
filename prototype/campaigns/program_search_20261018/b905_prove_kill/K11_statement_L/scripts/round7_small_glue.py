"""Finite audit for four-generated non-elementary signed glue.

The report proves exponent <=4 before using this audit. For each possible
character pattern of four eigen-generators, enumerate every relation space
among their doubles. Deletion of any coordinate eigensubgroup must still
generate the head T/2T. Only dim(2T)=1 can pass.
"""
from collections import Counter
from pathlib import Path
import json
import sys

from lattice_exact import all_subspaces, binary_basis

ROOT = Path(__file__).resolve().parents[1]
LABELS = [(0, 0, 1, 2), (0, 1, 2, 3), (0, 1, 2, 4)]


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    records = []
    counts = Counter()
    for labels in LABELS:
        a = max(labels).bit_length()
        for relations in all_subspaces(4):
            e = 4-len(relations)
            if not e:
                continue
            def reduce(value):
                for row in relations:
                    if value >> (row.bit_length()-1) & 1:
                        value ^= row
                return value
            # Last label represents every character outside the affine span.
            spaces = {}
            for chi in range(2**a+1):
                masks = [sum(1 << j for j in range(4) if (labels[j]^chi) >> bit & 1)
                         for bit in range(a+1)]
                spaces[chi] = [v for v in range(16) if all(reduce(v & mask) == 0 for mask in masks)]
            failures = []
            for target in sorted(set(labels)):
                remaining = binary_basis(v for chi, values in spaces.items() if chi != target for v in values)
                if len(remaining) != 4:
                    annihilator = next(w for w in range(1, 16)
                                       if all((w & v).bit_count() % 2 == 0 for v in remaining))
                    failures.append({"deleted_character": target, "remaining_head_rank": len(remaining),
                                     "annihilating_functional": annihilator})
            passed = not failures
            assert not passed or e == 1
            counts[(e, passed)] += 1
            records.append({"generator_characters_after_twist": list(labels),
                "relation_basis": list(relations), "double_rank": e,
                "double_images": [reduce(1 << j) for j in range(4)],
                "full_eigensubgroup_heads": spaces, "deletion_condition_passes": passed,
                "failures": failures})
    assert len(records) == 198 and sum(x["deletion_condition_passes"] for x in records) == 13
    result = {"status": "passed", "python": sys.executable,
              "scope": "all nonzero double quotients for the three possible generating-character patterns at d=4",
              "cases": len(records), "deletion_survivors": 13,
              "maximum_surviving_double_rank": 1,
              "histogram": [{"double_rank": e, "deletion_passes": ok, "count": value}
                            for (e, ok), value in sorted(counts.items())],
              "conclusion": "T = Z/4 + (Z/2)^3; g=5; without unimodular character components, b<=5",
              "rank32_non_elementary_d4_excluded": True,
              "rank32_elementary_d4_excluded": False,
              "records": records}
    (ROOT / "results/round7_small_glue.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, indent=2))


if __name__ == "__main__":
    main()
