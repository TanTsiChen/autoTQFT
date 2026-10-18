"""Four cyclic-four and six cyclic-two character blocks, b=6,7.

Enumerate all sign images up to the carrier's coordinate permutations.
Certificates distinguish lift obstructions from feasible local systems.
"""
from collections import Counter, deque
from itertools import combinations, product
from pathlib import Path
import json
import math
import sys
import time

import numpy as np
import sympy as sp

from lattice_exact import binary_basis, binary_kernel, binary_span, mask, matrix_json
from round15_local import carrier, system
from round15_glue import grams, right_sides

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round16"


def subspaces(n, k):
    """Each k-dimensional subspace exactly once, highest-pivot RREF."""
    for pivots in combinations(range(n), k):
        free = [(i, j) for i, p in enumerate(pivots) for j in range(p) if j not in pivots]
        for v in range(1 << len(free)):
            rows = [1 << p for p in pivots]
            for t, (i, j) in enumerate(free):
                if v >> t & 1:
                    rows[i] |= 1 << j
            yield tuple(reversed(rows))


def permutations_for_carrier():
    perms = []
    for i in (0, 1, 2, 4, 6, 8):
        p = list(range(10))
        p[i], p[i+1] = p[i+1], p[i]
        perms.append(p)
    for i in (4, 6):
        p = list(range(10))
        p[i:i+4] = p[i+2:i+4]+p[i:i+2]
        perms.append(p)
    return perms


def packed(checks):
    return sum(v << (10*j) for j, v in enumerate(checks))


def orbit_records(b):
    """Quotient out the mandatory check 15, using its bit-3 pivot."""
    perms = permutations_for_carrier()
    maps = [[sum(((v >> i) & 1) << p[i] for i in range(10)) for v in range(1024)] for p in perms]
    seen = set()
    records = []
    total = 0
    for rows in subspaces(9, 9-b):
        checks = binary_basis([15, *(v & 7 | ((v >> 3) << 4) for v in rows)])
        key = packed(checks)
        if key in seen:
            continue
        seen.add(key)
        todo = deque([checks])
        count = 0
        while todo:
            cur = todo.popleft()
            count += 1
            for p in maps:
                nxt = binary_basis(p[w] for w in cur)
                key1 = packed(nxt)
                if key1 not in seen:
                    seen.add(key1)
                    todo.append(nxt)
        B = binary_kernel(checks, 10)
        labels = [sum(((w >> i) & 1) << j for j, w in enumerate(B)) for i in range(10)]
        records.append({"parity_checks": checks, "orbit_size": count,
                        "image_basis": B, "distinct_character_labels": len(set(labels)) == 10})
        total += count
    expected = int(sp.prod(2**(9-i)-1 for i in range(9-b))/sp.prod(2**(9-b-i)-1 for i in range(9-b)))
    assert total == expected
    return records, total


def local_forms(T):
    units, forms = [], []
    for a in product((1, 3, 5, 7), repeat=4):
        for pair in product((1, 3), repeat=3):
            if (sum(a)+2*sum(pair)) % 8:
                continue
            b = tuple(v for x in pair for v in (x, x))
            units.append({"a": a, "b": b})
            forms.append(np.diag([4*x for x in a]+[2*x for x in b]))
    assert len(units) == 512
    return units, grams(T, forms)


def relations(A):
    """Exact kernel basis over Z localized at 2, cleared by odd denominators.

    Primitive row equations and odd pivots ensure that reduction modulo two
    spans the reduction of the entire integer left kernel. Explicit saved
    contradictions need only the integer identity, not this completeness fact.
    """
    R = [[int(x) for x in A[:, j]] for j in range(A.cols)]
    pivots = []
    k = 0
    while True:
        choices = []
        for i in range(k, len(R)):
            gcd = math.gcd(*R[i])
            if gcd:
                R[i] = [x//gcd for x in R[i]]
                choices.append((sum(bool(x) for x in R[i]), i))
        if not choices:
            break
        _, best = min(choices)
        R[k], R[best] = R[best], R[k]
        p = next(j for j, x in enumerate(R[k]) if x % 2)
        value = R[k][p]
        for i in range(len(R)):
            if i == k or not R[i][p]:
                continue
            scale = R[i][p]
            R[i] = [value*x-scale*y for x, y in zip(R[i], R[k])]
            gcd = math.gcd(*R[i])
            if gcd:
                R[i] = [x//gcd for x in R[i]]
        pivots.append(p)
        k += 1
    assert all(R[i][p] % 2 for i, p in enumerate(pivots))
    denominator = math.lcm(*(abs(R[i][p]) for i, p in enumerate(pivots)))
    assert denominator % 2
    rows = []
    for j in range(A.rows):
        if j in pivots:
            continue
        values = [0]*A.rows
        values[j] = denominator
        for i, p in enumerate(pivots):
            values[p] = -R[i][j]*(denominator//R[i][p])
        gcd = math.gcd(*values)
        assert gcd % 2
        rows.append([x//gcd for x in values])
    W = np.array(rows, dtype=np.int64)
    assert np.all(W @ np.array(A).astype(np.int64) == 0)
    return W


def refine_quadratic(data):
    """Use an odd-norm vector in rad(F), without any phase assumption."""
    T = sp.Matrix([[sp.Rational(x) for x in row] for row in data["carrier_basis"]])
    Ti = T.inv()
    _, G = local_forms(T)
    refined = 0
    for rec in data["records"]:
        if rec["status"] != "UNRESOLVED_LOCAL_PHASE_FORMS":
            continue
        bound = 16+data["b"]-rec["nu"]-1
        if bound > 20:
            continue
        F = rec["fixed_residue_basis"]
        V = np.array([[w >> i & 1 for w in F] for i in range(10)], dtype=np.int64)
        for word in range(1, 64):
            if word.bit_count() % 2 == 0:
                continue
            vector = Ti*sp.Matrix([0]*4+[word >> i & 1 for i in range(6)])
            rho = mask(vector)
            assert rho in binary_span(F)
            v = np.array(vector).astype(np.int64).reshape(10)
            if np.any((v @ G @ V) % 2):
                continue
            norms = (v @ G @ v)//2
            assert np.all(norms % 2 == 1)
            rec.update(status="QUADRATIC_RADICAL_EXCLUSION", odd_determinant_two_coordinate_mask=word,
                       odd_root_residue=rho, quadratic_radical_rank_bound=bound)
            for key in ("integer_relations", "form_certificates", "unexcluded_form_indices"):
                rec.pop(key, None)
            refined += 1
            break
    data["counts"] = dict(Counter({status: sum(r["orbit_size"] for r in data["records"] if r["status"] == status)
                                  for status in dict.fromkeys(r["status"] for r in data["records"])}))
    data["all_ten_block_cases_excluded"] = not data["counts"].get("UNRESOLVED_LOCAL_PHASE_FORMS", 0)
    data["quadratic_radical_exclusion_orbits"] = sum(r["status"] == "QUADRATIC_RADICAL_EXCLUSION" for r in data["records"])
    return refined


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    if sys.argv[1:] == ["refine"]:
        for b in (7, 6):
            path = OUT/f"non_elementary_d6_b{b}_ten_blocks.json"
            data = json.loads(path.read_text())
            refined = refine_quadratic(data)
            path.write_text(json.dumps(data, separators=(",", ":"))+"\n")
            print(json.dumps({"b": b, "refined_orbits": refined, "counts": data["counts"]}), flush=True)
        return
    bs = list(map(int, sys.argv[1:])) or [7, 6]
    T, glue = carrier(4, 3)
    units, G = local_forms(T)
    for b in bs:
        started = time.monotonic()
        records, total = orbit_records(b)
        print(json.dumps({"b": b, "orbits": len(records), "images": total,
                          "enumeration_seconds": time.monotonic()-started}), flush=True)
        counts = Counter()
        for index, rec in enumerate(records):
            size = rec["orbit_size"]
            if not rec["distinct_character_labels"]:
                rec["status"] = "NOT_TEN_DISTINCT_CHARACTER_BLOCKS"
                counts[rec["status"]] += size
                continue
            B = rec["image_basis"]
            signs, A = system(T, B)
            F = binary_kernel([mask((S-sp.eye(10))[i, :]) for S in signs for i in range(10)], 10)
            V = np.array([[w >> i & 1 for w in F] for i in range(10)], dtype=np.int64)
            polars = (V.T @ G @ V) % 2
            polar_ranks = sorted({len(binary_basis(mask(row) for row in P)) for P in polars})
            assert len(polar_ranks) == 1
            nu = 5-len(F)+polar_ranks[0]//2
            words = set(binary_span(B))
            indices = [i for i in range(4, 10) if 1 << i in words]
            rho = [mask(T.inv()[:, i]) for i in indices]
            t = len(binary_basis(rho))
            bound = 16+b-nu-t
            rec.update(fixed_residue_basis=F, fixed_polar_rank=polar_ranks[0], nu=nu,
                       independent_determinant_two_coordinates=indices, determinant_two_residues=rho,
                       additive_rank_bound=bound)
            if bound <= 20:
                rec["status"] = "ADDITIVE_TORAL_EXCLUSION"
            else:
                W = relations(A)
                rhs = right_sides(G, signs)
                sums = W @ rhs.T
                bad = sums % 2 != 0
                excluded = np.any(bad, axis=0)
                used = sorted({int(np.flatnonzero(bad[:, j])[0]) for j in range(512) if excluded[j]})
                lookup = {v: i for i, v in enumerate(used)}
                rec["integer_relations"] = [[[i, int(x)] for i, x in enumerate(W[w]) if x] for w in used]
                rec["form_certificates"] = [{"relation": lookup[int(np.flatnonzero(bad[:, j])[0])],
                                              "rhs_integer_sum": int(sums[int(np.flatnonzero(bad[:, j])[0]), j])}
                                             if excluded[j] else None for j in range(512)]
                rec["status"] = "FULL_PHASE_EXCLUSION" if all(excluded) else "UNRESOLVED_LOCAL_PHASE_FORMS"
                rec["unexcluded_form_indices"] = np.flatnonzero(~excluded).tolist()
            counts[rec["status"]] += size
            if index % 25 == 0:
                print(json.dumps({"b": b, "orbit": index, "counts": counts,
                                  "elapsed_seconds": time.monotonic()-started}), flush=True)
        result = {"scope": "all b-dimensional images on four cyclic-four and six separate cyclic-two character blocks, with coupled pair glue",
                  "b": b, "d": 6, "g": 7, "carrier_basis": matrix_json(T),
                  "glue_generators_times_four": [list(map(int, g)) for g in glue], "forms": units,
                  "permutation_generators": permutations_for_carrier(), "records": records,
                  "total_images": total, "counts": dict(counts),
                  "all_ten_block_cases_excluded": not counts["UNRESOLVED_LOCAL_PHASE_FORMS"],
                  "all_non_elementary_d6_excluded": False, "KILL": False}
        refine_quadratic(result)
        (OUT/f"non_elementary_d6_b{b}_ten_blocks.json").write_text(json.dumps(result, separators=(",", ":"))+"\n")
        print(json.dumps({"b": b, "complete": True, "counts": result["counts"]}), flush=True)


if __name__ == "__main__":
    main()
