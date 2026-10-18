"""Exact elementary-six phase obstructions one image rank below round 13."""
from collections import deque
from itertools import combinations
from math import comb
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
from numba import njit

from lattice_exact import binary_basis, binary_kernel, binary_span, solve_binary
from round9_phase import phase_equations, xor_contradiction

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round14"


@njit
def pair_orbits(transforms, choose):
    """Unordered six-edge multisets under GL(3,2), in colex order."""
    seen = np.zeros(choose[41, 6], dtype=np.uint8)
    reps = []
    sizes = []
    for index in range(len(seen)):
        if seen[index]:
            continue
        left, top = index, 40
        pair_ids = np.zeros(6, dtype=np.int64)
        for k in range(6, 0, -1):
            while choose[top, k] > left:
                top -= 1
            pair_ids[k-1] = top-(k-1)
            left -= choose[top, k]
            top -= 1
        size = 0
        for transform in transforms:
            moved = np.sort(transform[pair_ids])
            rank = 0
            for j in range(6):
                rank += choose[moved[j]+j, j+1]
            if not seen[rank]:
                seen[rank] = 1
                size += 1
        reps.append(pair_ids)
        sizes.append(size)
    return reps, sizes


def d12():
    pairs = [(a, b) for a in range(8) for b in range(a, 8)]
    lookup = {p: i for i, p in enumerate(pairs)}
    transforms = []
    for a, b, c in __import__("itertools").permutations(range(1, 8), 3):
        if len(binary_basis([a, b, c])) != 3:
            continue
        perm = [(a if v & 1 else 0) ^ (b if v & 2 else 0) ^ (c if v & 4 else 0) for v in range(8)]
        transforms.append([lookup[tuple(sorted((perm[x], perm[y])))] for x, y in pairs])
    assert len(transforms) == 168
    choose = np.array([[comb(n, k) if k <= n else 0 for k in range(7)] for n in range(42)], dtype=np.int64)
    reps, sizes = pair_orbits(np.array(transforms), choose)
    assert sum(sizes) == comb(41, 6)
    H = [(1 << i) | ((63 ^ (1 << i)) << 6) for i in range(6)]
    records, feasible = [], []
    for index, (pair_ids, size) in enumerate(zip(reps, sizes)):
        ps = [pairs[int(i)] for i in pair_ids]
        rows = []
        for orientation in range(1 if any(a == b for a, b in ps) else 2):
            oriented = list(ps)
            if orientation:
                oriented[0] = oriented[0][::-1]
            checks = [sum(((a >> bit) & 1) << i | ((b >> bit) & 1) << (6+i)
                          for i, (a, b) in enumerate(oriented)) for bit in range(3)]
            if len(binary_basis(checks)) < 3:
                rows.append({"orientation": orientation, "check_rank": len(binary_basis(checks))})
                continue
            B = binary_kernel(checks, 12)
            eq = phase_equations(B, H, [1 << i for i in range(12)], 4095, 12)
            try:
                solution = solve_binary(eq, 108)
            except ValueError:
                rows.append({"orientation": orientation, "checks": checks, "image_basis": B,
                             "xor_contradiction": xor_contradiction(eq)})
            else:
                rows.append({"orientation": orientation, "checks": checks, "image_basis": B,
                             "phase_solution": hex(solution)})
                feasible.append(index)
        records.append({"pairs": ps, "color_orbit_size": int(size), "models": rows})
        if index % 10000 == 0:
            print(json.dumps({"D12_color_orbits": index, "feasible": len(feasible)}), flush=True)
    result = {"scope": "D12 binary self-dual glue, all nine-dimensional sign images, even with repeated labels",
              "glue_basis": H, "equation_test_vectors": binary_kernel(H, 12),
              "multisets_covered": comb(41, 6), "GL3_color_maps": transforms,
              "records": records, "feasible_models": len(feasible),
              "all_length_one_elementary_d6_b9_excluded": not feasible,
              "all_elementary_d6_excluded": False, "KILL": False}
    (OUT / "elementary_d6_d12_b9.json").write_text(json.dumps(result, separators=(",", ":"))+"\n")
    print(json.dumps({"D12_color_orbits": len(records), "feasible": len(feasible)}), flush=True)


def mixed():
    # Shortening with column multiplicities (3,1,1,1,1,1,1,1).
    columns = [0, 0, 0, *range(1, 8)]
    C = binary_basis([1023, *[sum(((v >> bit) & 1) << j for j, v in enumerate(columns)) for bit in range(3)]])
    extension, quotient = list(C), []
    for v in binary_kernel(C, 10):
        if len(binary_basis([*extension, v])) > len(extension):
            extension.append(v)
            quotient.append(v)
    assert len(quotient) == 2 and (quotient[0] & quotient[1]).bit_count() % 2
    H = binary_basis([*C, quotient[0] | 1024, quotient[1] | 2048])
    ann = binary_kernel(H, 12)
    permutations = []
    for i, j in ((0, 1), (1, 2)):
        p = list(range(11)); p[i], p[j] = p[j], p[i]
        permutations.append(p)
    for transform in ((2, 1, 4), (1, 4, 2), (3, 2, 4)):
        p = list(range(11))
        for j, v in enumerate(columns[3:], 3):
            w = (transform[0] if v & 1 else 0) ^ (transform[1] if v & 2 else 0) ^ (transform[2] if v & 4 else 0)
            p[j] = w+2
        permutations.append(p)
    maps = [[sum(((v >> j) & 1) << p[j] for j in range(11)) for v in range(2048)] for p in permutations]
    for perm in maps:
        assert set(perm[v] for v in binary_span(C)) == set(binary_span(C))
    def key(a, b):
        words = sorted((a, b, a ^ b))
        return (words[0] << 11) | words[1]
    seen = bytearray(1 << 22)
    records = []
    counts = {"total": 0, "repeated_labels": 0, "feasible": 0, "contradictions": 0}
    for a in range(1, 1024):
        for b in range(a+1, 2048):
            if (a ^ b) < b:
                continue
            original = (a << 11) | b
            if seen[original]:
                continue
            seen[original] = 1
            orbit, todo = [original], deque([original])
            while todo:
                x = todo.popleft()
                u, v = x >> 11, x & 2047
                for perm in maps:
                    nxt = key(perm[u], perm[v])
                    if not seen[nxt]:
                        seen[nxt] = 1
                        todo.append(nxt)
                        orbit.append(nxt)
            counts["total"] += len(orbit)
            row = {"checks": [a, b], "orbit_size": len(orbit)}
            if any(v.bit_count() == 2 for v in (a, b, a ^ b)):
                counts["repeated_labels"] += len(orbit)
                row["repeated_labels"] = True
            B = binary_kernel([a, b], 11)
            eq = phase_equations(B, ann, [1 << i for i in range(10)]+[3072], 1023, 12)
            try:
                solution = solve_binary(eq, 108)
            except ValueError:
                row.update(status="INCONSISTENT", image_basis=B, xor_contradiction=xor_contradiction(eq))
                counts["contradictions"] += len(orbit)
            else:
                row.update(status="FEASIBLE_RADICAL_SECTION", image_basis=B, phase_solution=hex(solution))
                counts["feasible"] += len(orbit)
            records.append(row)
    assert counts["total"] == 2047*2046//6
    result = {"scope": "elementary d=6, ten length-one blocks and one alternating length-two block, b=9, no determinant-two glue pairs",
              "shortened_basis": C, "glue_basis": H, "equation_test_vectors": binary_kernel(ann, 12),
              "coordinate_permutation_generators": permutations, "records": records, "counts": counts,
              "all_mixed_b9_excluded": counts["feasible"] == 0, "all_elementary_d6_excluded": False, "KILL": False}
    (OUT / "elementary_d6_mixed_b9.json").write_text(json.dumps(result, separators=(",", ":"))+"\n")
    print(json.dumps({"mixed_b9_orbits": len(records), **counts}), flush=True)


def low_block_count():
    """The remaining ten-block alternating shapes, including supported glue."""
    from lattice_exact import all_subspaces
    def quotient(C, n):
        old, answer = list(C), []
        for v in binary_kernel(C, n):
            if len(binary_basis([*old, v])) > len(old):
                old.append(v)
                answer.append(v)
        return answer
    models = []
    # I1^8 + U2 + U2. Write s=dim(H intersect the two alternating blocks).
    C = binary_basis([255, 15])
    Q = quotient(C, 8)
    words = binary_span(Q)
    for P in all_subspaces(4):
        if len(P) != 2 or not (words[P[0]] & words[P[1]]).bit_count() % 2:
            continue
        perp = binary_kernel([sum(((words[p] & Q[j]).bit_count() % 2) << j for j in range(4)) for p in P], 4)
        H = binary_basis([*C, *[words[p] | (1 << (8+j)) for j, p in enumerate([*P, *perp])]])
        models.append({"shape": "I1^8 U2^2", "alternating_supported_dimension": 0,
                       "shortened_basis": C, "quotient_plane": P, "glue_basis": H,
                       "masks": [1 << i for i in range(8)]+[768, 3072], "parity": 255})
    assert len(models) == 20
    columns = [0, 0, 1, 1, 2, 2, 3, 3]
    C = binary_basis([255, *[sum(((v >> bit) & 1) << j for j, v in enumerate(columns)) for bit in range(2)]])
    Q = quotient(C, 8)
    alt = [256, 2560, 256 ^ 2560]
    for a in alt:
        for b in alt:
            if a == b:
                continue
            H = binary_basis([*C, 1280, Q[0] | a, Q[1] | b])
            models.append({"shape": "I1^8 U2^2", "alternating_supported_dimension": 1,
                           "shortened_basis": C, "glue_basis": H,
                           "masks": [1 << i for i in range(8)]+[768, 3072], "parity": 255})
    C = binary_basis([15, 51, 85, 255])
    models.append({"shape": "I1^8 U2^2", "alternating_supported_dimension": 2,
                   "shortened_basis": C, "glue_basis": binary_basis([*C, 1280, 2560]),
                   "masks": [1 << i for i in range(8)]+[768, 3072], "parity": 255})
    # I1^8 + I2 + U2, with the unique allowed weight-two shortening pair.
    C = binary_basis([3, 1020, *[sum(((v >> bit) & 1) << (j+2) for j, v in enumerate(columns)) for bit in range(2)]])
    Q = quotient(C, 10)
    H = binary_basis([*C, Q[0] | 1024, Q[1] | 2048])
    models.append({"shape": "I1^8 I2 U2, one shortening pair", "shortened_basis": C,
                   "merged_coordinates": [0, 2], "glue_basis": H,
                   "masks": [5, 2]+[1 << i for i in range(3, 10)]+[3072], "parity": 1023})
    feasible = 0
    for index, model in enumerate(models):
        ann = binary_kernel(model["glue_basis"], 12)
        model["equation_test_vectors"] = binary_kernel(ann, 12)
        rows = []
        for check in range(1, 1024):
            B = binary_kernel([check], 10)
            eq = phase_equations(B, ann, model["masks"], model["parity"], 12)
            try:
                solution = solve_binary(eq, 108)
            except ValueError:
                rows.append({"check": check, "image_basis": B, "xor_contradiction": xor_contradiction(eq)})
            else:
                rows.append({"check": check, "image_basis": B, "phase_solution": hex(solution)})
                feasible += 1
        model["phase_models"] = rows
        print(json.dumps({"ten_block_model": index, "feasible": feasible}), flush=True)
    result = {"scope": "remaining elementary d=6 ten-block alternating shapes at b=9; unpaired I2 U2 is covered by the mixed certificate including repeated labels",
              "models": models, "phase_systems": 1023*len(models), "feasible_models": feasible,
              "all_elementary_d6_b9_excluded": feasible == 0,
              "all_elementary_d6_excluded": False, "KILL": False}
    (OUT / "elementary_d6_ten_blocks.json").write_text(json.dumps(result, separators=(",", ":"))+"\n")


def main():
    assert Path(sys.prefix).name == "instrMCPdev"
    OUT.mkdir(exist_ok=True)
    if len(sys.argv) == 1 or "mixed" in sys.argv:
        mixed()
    if len(sys.argv) == 1 or "d12" in sys.argv:
        d12()
    if len(sys.argv) == 1 or "ten" in sys.argv:
        low_block_count()


if __name__ == "__main__":
    main()
