"""Exact affine budgets and necessary Witt obstructions; no existence inference.

DNO, Section 5.5, implies that a positive tensor product of A1 categories
can be Witt trivial only at levels 1,2,3,4,6,8,10,28, with
n_3 + n_28 = 2 n_8. We use only this necessary condition, not a claimed
sufficiency test or a reconstruction of the torsion subgroup.
"""

from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
OUT.mkdir(exist_ok=True)


def charge(family, rank, level):
    if family == "A":
        dim, dual = rank * (rank + 2), rank + 1
    elif family == "C":
        dim, dual = rank * (2 * rank + 1), rank + 1
    elif family == "D":
        dim, dual = rank * (2 * rank - 1), 2 * rank - 2
    else:
        raise ValueError(family)
    return F(level * dim, level + dual)


rows = []
for family, rank, levels, adj_rank in [
    ("A", 1, range(1, 65), 2),
    ("A", 3, range(1, 17), 4),
    ("D", 4, range(1, 17), 6),
] + [("C", n, range(1, 9), 4 if n == 2 else 6 if n == 4 else n + 1)
     for n in range(2, 17)]:
    for level in levels:
        c = charge(family, rank, level)
        rows.append(dict(family=family, rank=rank, level=level, charge=str(c),
                         ordinary_adjoint_rank=adj_rank,
                         optimistic_excess=str(F(adj_rank) - F(5, 8) * c),
                         warning="Adjoint rank is a heuristic ceiling, not an action on a VOA."))

allowed = (1, 2, 3, 4, 6, 8, 10, 28)
homogeneous = []
for c in (32, 40, 48):
    # n = c/3 + 2c/(3k) gives k <= 2c whenever n is integral.
    for k in range(1, 2 * c + 1):
        n = F(c, 1) / charge("A", 1, k)
        if n.denominator != 1:
            continue
        n = int(n)
        witt_obstruction = k not in (1, 2, 4, 6, 10)
        status = "excluded: nonzero infinite-order Witt class" if witt_obstruction else (
            "level-one lattice extension" if k == 1 else "requires non-simple-current extension")
        homogeneous.append(dict(c=c, k=k, n=n, optimistic_adjoint_rank=2*n,
                                threshold=5*c//8, status=status))

# All positive A1 mixtures surviving the independent infinite-order constraints.
units = [int(20 * charge("A", 1, k)) for k in allowed]
assert [F(x, 20) for x in units] == [charge("A", 1, k) for k in allowed]


def enumerate_counts(remaining, index=0, prefix=()):
    if index == len(units) - 1:
        if remaining % units[index] == 0:
            yield prefix + (remaining // units[index],)
        return
    for n in range(remaining // units[index] + 1):
        yield from enumerate_counts(remaining - n * units[index], index + 1, prefix + (n,))


mixtures = []
stats = {}
for c in (32, 40, 48):
    totals = Counter()
    for counts in enumerate_counts(20*c):
        totals["budgets_on_eight_levels"] += 1
        ns = dict(zip(allowed, counts))
        if ns[3] + ns[28] != 2*ns[8]:
            totals["excluded_by_fibonacci_coordinate"] += 1
            continue
        if ns[6] % 2:
            totals["excluded_by_level6_parity_in_sW"] += 1
            continue
        totals["necessary_conditions_only"] += 1
        mixtures.append(dict(c=c, factors={str(k): n for k, n in ns.items() if n},
                             optimistic_adjoint_rank=2*sum(counts),
                             status="Witt-screen survivor; existence and rank NOT certified"))
    stats[str(c)] = dict(totals)

result = dict(scope="Exact necessary screens, not a VOA classification",
              factor_screen=rows, homogeneous_A1=homogeneous,
              mixture_counts=stats, mixture_survivors=mixtures)
(OUT / "affine_screen.json").write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"homogeneous_A1": homogeneous, "mixture_counts": stats}, indent=2))
