"""Focused scientific-window regressions for the legacy exact L0 enumerator."""

import fusion_rings as FR
import identity as ID
from itertools import permutations


def _canonical_keys(result):
    return {
        ID.canonical_form(spec)[1]
        for spec in result["rings"]
    }


def _expect_value_error(**kwargs):
    try:
        FR.enumerate_fusion_rings(**kwargs)
    except ValueError:
        return
    raise AssertionError("invalid scientific window was accepted: %r" % kwargs)


def main():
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
    for bound, counts in ((1, (1, 2, 4, 10, 16)), (2, (1, 3, 7, 27))):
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
