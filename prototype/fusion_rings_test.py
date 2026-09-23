"""Focused scientific-window regressions for the legacy exact L0 enumerator."""

import fusion_rings as FR
from autotqft.evidence import exact_json as CI
from autotqft.identity import spine as SPINE
from itertools import permutations, product
from functools import reduce
import random


def _canonical_keys(result):
    return {
        CI.canonical_bytes(SPINE.canonical_based_ring(
            spec["basis_labels"], spec["unit_label"],
            [[row[k] for k in ("a", "b", "c", "n")]
             for row in spec["fusion_coefficients"]]))
        for spec in result["rings"]
    }


def _expect_value_error(**kwargs):
    try:
        FR.enumerate_fusion_rings(**kwargs)
    except ValueError:
        return
    raise AssertionError("invalid scientific window was accepted: %r" % kwargs)


def _polynomial_controls():
    rng = random.Random(7315)
    comparisons = 0
    for rank, bound in product(range(1, 5), (1, 2, 3)):
        labels = list(map(str, range(rank)))
        non = labels[1:]
        for inv in FR._dual_representatives(non):
            dual = {'0': '0', **inv}
            orbits = FR._frobenius_orbits(non, dual)
            orbit_of = {t: i for i, orb in enumerate(orbits) for t in orb}
            equations = list(FR._associativity_polynomials(labels, dual, orbit_of, bound))
            # Exhaust all assignments through rank three, with additional
            # deterministic rank-four probes at each multiplicity bound.
            assignments = (product(range(bound + 1), repeat=len(orbits)) if rank <= 3 else
                           (tuple(rng.randrange(bound + 1) for _ in orbits) for _ in range(64)))
            for values in assignments:
                tensor = {}
                for a, b, c in product(labels, repeat=3):
                    if a == '0':
                        value = int(b == c)
                    elif b == '0':
                        value = int(a == c)
                    elif c == '0':
                        value = int(b == dual[a])
                    else:
                        value = values[orbit_of[a, b, c]]
                    tensor[a, b, c] = value
                for (a, b, c, d), polynomial in equations:
                    literal = sum(tensor[a, b, e] * tensor[e, c, d]
                                  - tensor[b, c, e] * tensor[a, e, d] for e in labels)
                    normalized = sum(k * reduce(lambda x, i: x * values[i], m, 1)
                                     for m, k in polynomial)
                    assert (literal == 0) == (normalized == 0), (rank, bound, dual, (a, b, c, d), values)
                    comparisons += 1
    assert comparisons == 129393
    print('fusion-ring polynomial zero-predicate controls: PASS', comparisons)


def main():
    _polynomial_controls()
    # An independent permutation oracle exhausts all labelled involutions;
    # exhibit a conjugating bijection, including the old first representative.
    for size in range(9):
        selected = list(FR._dual_representatives(range(size)))
        first = {}
        for images in permutations(range(size)):
            if not all(images[images[a]] == a for a in range(size)):
                continue
            fixed = [a for a in range(size) if images[a] == a]
            pairs = [(a, images[a]) for a in range(size) if a < images[a]]
            first.setdefault(len(pairs), dict(enumerate(images)))
            order = fixed + [a for pair in pairs for a in pair]
            rename = dict(zip(order, range(size)))
            assert all(rename[images[a]] == selected[len(pairs)][rename[a]] for a in range(size))
        assert selected == [first[k] for k in sorted(first)]
    for bound, counts in ((1, (1, 2, 4, 10, 16, 39)), (2, (1, 3, 7, 27))):
        for rank, count in enumerate(counts, 1):
            result = FR.enumerate_fusion_rings(rank, bound)
            assert result['outcome'] == FR.COMPLETE
            assert len(_canonical_keys(result)) == result['n_fusion_rings'] == count
    for rank in (0, -1, True, 1.5):
        _expect_value_error(
            rank=rank, fusion_multiplicity_upper_bound=1)
    for bound in (0, -1, True, 1.5):
        _expect_value_error(
            rank=1, fusion_multiplicity_upper_bound=bound)

    window_one = FR.enumerate_fusion_rings(
        rank=2, fusion_multiplicity_upper_bound=1)
    window_two = FR.enumerate_fusion_rings(
        rank=2, fusion_multiplicity_upper_bound=2)

    assert window_one["outcome"] == FR.COMPLETE
    assert window_two["outcome"] == FR.COMPLETE
    assert window_one["fusion_multiplicity_upper_bound"] == 1
    assert window_two["fusion_multiplicity_upper_bound"] == 2
    assert window_one["n_fusion_rings"] == 2
    assert window_two["n_fusion_rings"] == 3
    assert _canonical_keys(window_one) < _canonical_keys(window_two)

    print("fusion-ring scientific-window semantics: PASS")


if __name__ == "__main__":
    main()
