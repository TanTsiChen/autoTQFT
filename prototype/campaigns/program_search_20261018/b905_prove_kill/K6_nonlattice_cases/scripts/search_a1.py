"""Bounded, deterministic extension search in the No. 5 Pauli subgroup.

A failure to find rank 16 is explicitly NOT an exclusion. Candidate spaces
are checked on every element, not just their generators.
"""
from collections import Counter
import json
from pathlib import Path
import random
from a1_rank15 import RM1, RM2, FULL, reduce_center
from check_bounds import rank, span

ROOT = Path(__file__).resolve().parents[1]


def nullspace(rows, n=32):
    pivots = {}
    for v in rows:
        while v:
            p = v.bit_length() - 1
            if p in pivots:
                v ^= pivots[p]
            else:
                pivots[p] = v
                break
    result = []
    for j in range(n):
        if j in pivots:
            continue
        v = 1 << j
        for p in sorted(pivots):
            if (v & pivots[p]).bit_count() & 1:
                v ^= 1 << p
        result.append(v)
    assert all((v & r).bit_count() % 2 == 0 for v in result for r in rows)
    return result


def commutant(basis):
    rows = []
    for v in basis:
        a, b = v & FULL, v >> 16
        rows += [(b & h) | ((a & h) << 16) for h in RM1]
    return nullspace(rows)


def admissible(v):
    a, b = v & FULL, v >> 16
    return reduce_center(a | b) == 0 and (a | b).bit_count() % 4 == 0


def main():
    rng = random.Random(905006)
    witness = RM1 + [x << 16 for x in RM1]
    centralizer = commutant(witness)
    assert len(centralizer) == 10
    assert rank(witness + centralizer) == 10
    best = witness[:]
    hist = Counter()
    trials = 160
    for trial in range(trials):
        if trial == 0:
            basis = witness[:]
        elif trial % 3 == 0:
            basis = rng.sample(witness, rng.randrange(3, 8))
        else:
            basis = []
        vectors = span(basis)
        while len(basis) < 11:
            cb = commutant(basis)
            # Enumerate the quotient of the commutant by the existing space.
            extra = []
            for v in cb:
                if rank(basis + extra + [v]) > len(basis) + len(extra):
                    extra.append(v)
            if len(extra) <= 14:
                candidates = span(extra)[1:]
                rng.shuffle(candidates)
            else:
                candidates = []
                for _ in range(1600):
                    mask = rng.getrandbits(len(extra))
                    v = 0
                    for j, x in enumerate(extra):
                        if (mask >> j) & 1:
                            v ^= x
                    candidates.append(v)
            extension = next((v for v in candidates if v and
                              all(admissible(v ^ w) for w in vectors)), None)
            if extension is None:
                break
            basis.append(extension)
            vectors += [w ^ extension for w in vectors]
        assert all(admissible(w) for w in vectors)
        assert rank(basis) == len(basis)
        hist[len(basis) + 5] += 1
        if len(basis) > len(best):
            best = basis[:]
        if len(best) >= 11:
            break
    payload = dict(status="KILL CANDIDATE REQUIRES INDEPENDENT VERIFICATION" if len(best) >= 11
                   else "BOUNDED SEARCH ONLY; RANK 16 NOT EXCLUDED",
                   seed=905006, attempted_trials=sum(hist.values()),
                   ranks_reached=dict(sorted(hist.items())), best_rank=len(best) + 5,
                   best_pauli_basis=best, rank15_witness_inner_centralizer_rank=15,
                   rank15_witness_self_centralizing=True)
    (ROOT / "results/a1_search.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
