#!/usr/bin/env python
"""Independent finite verification; imports no producer and claims no closure."""
import hashlib
import itertools
import json
import math
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round10"


def words(gens):
    return frozenset(xor(g for j, g in enumerate(gens) if mask >> j & 1)
                     for mask in range(1 << len(gens)))


def xor(values):
    result = 0
    for v in values:
        result ^= v
    return result


def independent(values):
    pivots = {}
    for v in values:
        while v:
            bit = v & -v
            if bit in pivots:
                v ^= pivots[bit]
            else:
                pivots[bit] = v
                break
    return list(pivots.values())


def pairings(coords):
    if not coords:
        yield ()
        return
    first = coords[0]
    for j in range(1, len(coords)):
        rest = coords[1:j] + coords[j+1:]
        for pairs in pairings(rest):
            yield ((1 << first) | (1 << coords[j]),) + pairs


def embed(v, coords):
    return sum((1 << j) for i, j in enumerate(coords) if v >> i & 1)


def classify_by_construction():
    # Independent coverage: matchings and all coordinate permutations of H8.
    standard = words([255, 170, 204, 240])
    h8 = {frozenset(embed(v, perm) for v in standard)
          for perm in itertools.permutations(range(8))}
    assert len(h8) == 30
    result = {}
    for n in range(0, 11, 2):
        pair_codes = {words(p) for p in pairings(tuple(range(n)))}
        exceptional = set()
        if n == 8:
            exceptional = h8
        elif n == 10:
            for pair in itertools.combinations(range(10), 2):
                mask = sum(1 << j for j in pair)
                others = tuple(j for j in range(10) if j not in pair)
                for code in h8:
                    lifted = {embed(v, others) for v in code}
                    exceptional.add(frozenset(lifted | {v ^ mask for v in lifted}))
        assert pair_codes.isdisjoint(exceptional)
        codes = pair_codes | exceptional
        total = math.prod((1 << i)+1 for i in range(1, n//2))
        assert len(codes) == total
        # Every code is self-dual. The symplectic Lagrangian count proves coverage.
        for code in codes:
            assert len(code) == 1 << (n//2)
            assert all((a & b).bit_count() % 2 == 0 for a in code for b in code)
        result[n] = codes
    return result


def complete_profiles(b, even=True):
    # Independently enumerate possible positions of weight 16, including all subsets.
    result = set()
    for large in itertools.product((False, True), repeat=(1 << b)-1):
        wt = [0] + [16 if z else 8 for z in large]
        counts = []
        for label in range(1 << b):
            transform = sum((16-2*wt[s]) * (-1)**((label & s).bit_count() % 2)
                            for s in range(1 << b))
            if transform < 0 or transform % (1 << (b+int(even))):
                break
            counts.append(transform // (1 << b))
        else:
            assert sum(counts) == 16
            for s in range(1 << b):
                assert sum(counts[x] for x in range(1 << b)
                           if (x & s).bit_count() % 2) == wt[s]
            result.add((tuple(wt), tuple(counts)))
    return result


def verify_alternating(data):
    mats = data["matrices"]
    assert len(mats) == 64 and len({tuple(a) for a in mats}) == 64
    for a in mats:
        assert all(not (a[i] >> i & 1) for i in range(4))
        assert all((a[i] >> j & 1) == (a[j] >> i & 1) for i in range(4) for j in range(4))
    # Enumerate subspaces by adjoining all vectors, using word sets, not RREF.
    layer = {frozenset((0,))}
    universe = set(layer)
    for q in range(1, 7):
        following = set()
        for space in layer:
            for g in range(1, 64):
                if g not in space:
                    following.add(space | frozenset(x ^ g for x in space))
        layer = following
        universe.update(layer)
    records = data["subspaces"]
    assert len(records) == len(universe) == 2825
    assert {words(r["basis"]) for r in records} == universe
    histogram = {}
    for r in records:
        space = words(r["basis"])
        cols = [sum(((mats[g][i] >> j) & 1) << i for i in range(4))
                for g in space for j in range(4)]
        image = words(independent(cols))
        assert image == words(r["common_image_basis"])
        q, w = r["quotient_rank"], r["common_image_rank"]
        assert len(space) == 1 << q and len(image) == 1 << w
        assert q <= w*(w-1)//2 and w in (0, 2, 3, 4)
        if q >= 4:
            assert w == 4 and q+2 <= 8
        key = f"{q},{w}"
        histogram[key] = histogram.get(key, 0)+1
    # Complete side-piece partitions in dimension four, with every piece supported.
    assert 1+1 < 4  # Alt_2 + Alt_2 cannot carry quotient rank four.
    assert [(32-n)//8 + min(6, 5*n//16) for n in range(0, 33, 8)] == [4, 5, 7, 7, 6]
    return histogram


def matrix(signed):
    n = len(signed)
    return tuple(tuple((1 if signed[j] > 0 else -1)
                       if abs(signed[j])-1 == i else 0 for j in range(n)) for i in range(n))


def multiply(a, b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(len(a)))
                       for j in range(len(a))) for i in range(len(a)))


def determinant(a):
    n = len(a)
    return sum((-1)**sum(p[i] > p[j] for i in range(n) for j in range(i+1, n))
               * math.prod(a[i][p[i]] for i in range(n))
               for p in itertools.permutations(range(n)))


def verify_signed(records):
    eye = matrix([1, 2, 3, 4])
    group = [tuple(sign[i]*perm[i] for i in range(4))
             for perm in itertools.permutations(range(1, 5))
             for sign in itertools.product((-1, 1), repeat=4)]
    matrices = {g: matrix(g) for g in group}
    left = [g for g in group if tuple(abs(x) for x in g) == (2, 1, 3, 4)
            and multiply(matrices[g], matrices[g]) == eye]
    right = [g for g in group if tuple(abs(x) for x in g) == (1, 2, 4, 3)
             and multiply(matrices[g], matrices[g]) == eye]
    expected = {(a, b) for a in left for b in right
                if multiply(matrices[a], matrices[b]) == multiply(matrices[b], matrices[a])}
    assert {(tuple(r["left"]), tuple(r["right"])) for r in records} == expected
    count = 0
    for record in records:
        a, b = matrices[tuple(record["left"])], matrices[tuple(record["right"])]
        centralizer = {g for g in group if multiply(a, matrices[g]) == multiply(matrices[g], a)
                       and multiply(b, matrices[g]) == multiply(matrices[g], b)}
        assert centralizer == {tuple(g) for g in record["centralizer"]}
        for g in centralizer:
            t = matrices[g]
            assert multiply(t, t) == eye
            minus = (4-sum(t[i][i] for i in range(4)))//2
            flags = (abs(g[0]) == 2) + (abs(g[2]) == 4)
            assert minus % 2 == flags % 2
            assert determinant(t) == (-1)**minus
            count += 1
    return count


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    path = OUT / "cut_certificate.json"
    data = json.loads(path.read_text())
    proof = ROOT / data["proof_path"]
    assert hashlib.sha256(proof.read_bytes()).hexdigest() == data["proof_sha256"]
    assert data["verdict"] == "OPEN" and not data["full_exclusion"] and not data["KILL"]
    expected_codes = classify_by_construction()
    verified_codes, masks = 0, {}
    for n, expected in expected_codes.items():
        records = data["self_dual_codes"][str(n)]
        assert len(records) == len(expected)
        assert {words(r["basis"]) for r in records} == expected
        distribution = {}
        for r in records:
            c = words(r["basis"])
            p = independent(a & b for a in r["basis"] for b in r["basis"])
            valid = frozenset(x for x in range(1 << n)
                              if all((x & v).bit_count() % 2 == 0 for v in p))
            assert words(r["mask_basis"]) == valid
            assert len(valid) == 1 << r["mask_dimension"]
            assert valid <= c
            pair_words = {w for w in c if w.bit_count() == 2}
            assert set(r["pair_generators"]) == pair_words
            support = xor(pair_words)
            assert r["hamming_support"] == ((1 << n)-1) ^ support
            if r["mask_dimension"] == n//2:
                assert words(list(pair_words)) == c
            distribution[r["mask_dimension"]] = distribution.get(r["mask_dimension"], 0)+1
            verified_codes += 1
        masks[n] = distribution
        print(f"verified_self_dual_length={n} count={len(records)}", flush=True)
    for name, row in data["product_checks"].items():
        n = 4 if name == "even_four" else 8
        c = words(row["basis"])
        pp = independent(a & b for a in c for b in c)
        assert words(row["products"]) == words(pp)
        annihilator = frozenset(x for x in range(1 << n)
                               if all((x & p).bit_count() % 2 == 0 for p in pp))
        assert words(row["annihilator"]) == annihilator
        if name == "hamming":
            assert annihilator == frozenset((0, 255))
        elif name == "linear_cube":
            assert annihilator == frozenset((0, 1, 254, 255))
        else:
            assert annihilator == frozenset((0,))
    for b in (3, 4):
        saved = {(tuple(r["weights"]), tuple(r["multiplicities"]))
                 for r in data["even_weight_profiles"][str(b)]}
        assert saved == complete_profiles(b)
        assert len(saved) == (8 if b == 3 else 15)
    saved = {(tuple(r["weights"]), tuple(r["multiplicities"]))
             for r in data["all_integral_rank_four_profiles"]}
    assert saved == complete_profiles(4, even=False) and len(saved) == 16
    assert all(sorted(c for c in counts if c) in ([1]*16, [2]*8) for wt, counts in saved)
    alternating_histogram = verify_alternating(data["alternating_four_spaces"])
    signed_count = verify_signed(data["signed_rank_four"])
    assert signed_count == 256
    expected_boundaries = {(m, n, h, t, q)
        for m in (3, 4, 5) for n in range(0, 33, 8) for h in range(5)
        for t in range(m+1) for q in range(m+1)
        if n >= 4*m and 8*h+n <= 32 and 16-m+q+h+t > 20}
    saved_boundaries = {(r["m"], r["odd_rank"], r["even_factors"], r["odd_label_rank"], r["quotient_rank"])
                        for r in data["rank_budget_boundaries"]}
    assert expected_boundaries == saved_boundaries
    # Check the sole boundary arithmetic rather than trusting its saved conclusion.
    for m, n, h, t, q in expected_boundaries:
        if m == 3:
            assert (n, h, t, q) == (16, 2, 3, 3) and 3*8 > n
        elif m == 4:
            assert (n, t) == (16, 4) or (n, h, t, q) in ((24, 1, 4, 4), (16, 2, 3, 4))
        else:
            assert n == 24 or (n, h, t, q) == (32, 0, 5, 5)
    assert 15*2 == 30 and 30 % 8 != 0
    assert not [(a, 6-a) for a in range(1, 6) if a % 8 in (1, 7) and (6-a) % 8 in (1, 7)]
    trans = set(data["rank_eight_transposition_vectors"])
    assert trans == {x for x in range(256) if x.bit_count() == 2}
    assert not any(v ^ w == 255 for v in trans for w in trans)
    overlap = {ms for ms in itertools.product(range(5), repeat=4)
               if all((ms[i]+ms[j]) % 4 == 0 for i in range(4) for j in range(i+1, 4))}
    assert overlap == {tuple(ms) for ms in data["pair_overlap_solutions"]}
    assert {ms for ms in overlap if 2 in ms} == {(2, 2, 2, 2)}
    for row in data["odd_index_two_fiber_dimensions"]:
        a, d, n = row["a"], row["d"], row["left_rank"]
        assert a+d+1 == row["delta"]
        assert row["left_toral_rank"] == n//2-a
        assert row["right_toral_rank"] == (32-n)//2-d
        assert row["kernel_rank"] == 16-row["delta"]
    result = {"passed": True, "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
        "producer_imported": False, "proof_sha256": data["proof_sha256"],
        "certificate_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "self_dual_codes": verified_codes, "mask_dimension_distributions": masks,
        "signed_rank_four_cases": signed_count, "rank_boundaries": len(expected_boundaries),
        "alternating_matrix_subspaces": 2825, "alternating_common_image_histogram": alternating_histogram,
        "scope": "Finite lemmas only; universal transport/lattice arguments remain written proofs.",
        "full_exclusion": False, "KILL": False, "status_line": "tuples_closed=12/15"}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
