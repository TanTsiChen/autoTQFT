"""Complete integer rank-multiset overenumeration; NOT feasible lattice actions.

Rational character labels, discriminant forms, glue and phases are essential
additional data. No triply-even filter is applied or justified.
"""
from collections import Counter
from math import prod
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]


def partitions(total, minimum=1):
    if total == 0:
        yield ()
    for first in range(minimum, total+1):
        for rest in partitions(total-first, first):
            yield (first, *rest)


def gaussian(n, k):
    return prod(2**(n-i)-1 for i in range(k)) // prod(2**(k-i)-1 for i in range(k))


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    all_patterns = list(partitions(32))
    patterns = [p for p in all_patterns if len(p) >= 6]
    assert len(all_patterns) == 8349
    counts = Counter(len(p) for p in patterns)
    # Independent generating-function coefficient for partitions with h parts.
    dynamic = [[0]*33 for _ in range(33)]
    dynamic[0][0] = 1
    for part in range(1, 33):
        for total in range(part, 33):
            for number in range(1, 33):
                dynamic[total][number] += dynamic[total-part][number-1]
    assert dict(counts) == {h: dynamic[32][h] for h in range(6, 33)}
    result = {"status": "finite necessary overenumeration; compatibility classification UNRESOLVED",
        "python": sys.executable, "c": 32, "rank_21_restriction_suffices": True,
        "possible_b_after_restriction": list(range(6, 22)), "k_after_restriction": "21-b",
        "all_integer_partitions_of_32": 8349,
        "rank_multisets_with_at_least_six_characters": len(patterns),
        "rank_multiset_counts_by_character_number": dict(sorted(counts.items())),
        "rank_multisets": [list(p) for p in patterns],
        "labelled_code_counts_by_b": {b: gaussian(32, b) for b in range(6, 22)},
        "labelled_code_count": sum(gaussian(32, b) for b in range(6, 22)),
        "code_equivalence": "coordinate permutation; row operations already absorbed in the subspace",
        "required_missing_annotations": ["positive even character Gram matrices",
            "discriminant forms and a sign-invariant maximal isotropic glue subgroup",
            "actual integral image matrices", "compatible order-two commuting lift phases",
            "all type-zero congruences and toral translates"],
        "component_discriminant_exponent_divides": "2^b",
        "component_determinant_bound": "det(L_chi) <= 2^(b*n_chi)",
        "glue_log_order_bound": "g <= 16*b <= 336 after rank-21 restriction",
        "no_triply_even_filter": True, "all_compatible_patterns_enumerated": False,
        "first_open_lattice_rank": 32, "universal_L": "OPEN; no KILL"}
    (ROOT/"results/round6_patterns.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps({k: v for k, v in result.items() if k != "rank_multisets"}, indent=2))


if __name__ == "__main__":
    main()
