#!/usr/bin/env python
"""Independent finite verification; does not import the round-nine producer."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round9"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bits(x, n):
    return tuple((x >> i) & 1 for i in range(n))


def dot(u, v):
    return sum(a*b for a, b in zip(u, v)) % 2


def rank(rows):
    rows = [list(r) for r in rows]
    k = 0
    for j in range(len(rows[0]) if rows else 0):
        p = next((i for i in range(k, len(rows)) if rows[i][j]), None)
        if p is None:
            continue
        rows[p], rows[k] = rows[k], rows[p]
        for i in range(k+1, len(rows)):
            if rows[i][j]:
                rows[i] = [a ^ b for a, b in zip(rows[i], rows[k])]
        k += 1
    return k


def tree_check(data):
    seen = set()
    for rec in data["cases"]:
        kp, km = rec["kernel_plus"], rec["kernel_minus"]
        assert (kp, km) not in seen
        seen.add((kp, km))
        maps = rec["projection_maps"]
        for basis_rows, kernel in zip(maps, (4, kp, km)):
            assert rank([bits(v, 3) for v in basis_rows]) == len(basis_rows)
            annihilator = [x for x in range(8) if all(dot(bits(v, 3), bits(x, 3)) == 0 for v in basis_rows)]
            assert annihilator == ([0, kernel] if kernel else [0])
        dims = list(map(len, maps))
        offsets = [0, dims[0], dims[0]+dims[1]]
        D = sum(dims)
        # Enumerate Y directly, without using the producer's nullspace routine.
        Y = []
        for y in itertools.product((0, 1), repeat=D):
            total = [0, 0, 0]
            for i in range(3):
                for j, row in enumerate(maps[i]):
                    total = [a ^ (y[offsets[i]+j]*b) for a, b in zip(total, bits(row, 3))]
            if total == [0, 0, 0]:
                Y.append(y)
        assert len(Y) == 2**(D-3)
        ybasis = [bits(v, D) for v in rec["Y_basis"]]
        assert rank(ybasis) == D-3 and all(y in Y for y in ybasis)
        entries = [tuple(v) for v in rec["symmetric_entries"]]
        expected_entries = [(i, j, k) for i in range(3) for j in range(dims[i]) for k in range(j, dims[i])]
        assert entries == expected_entries
        # Rebuild the linear equations from ordinary tuples, then exhaust all
        # possible coefficient vectors. Only 2^15 occur in the largest case.
        equations = []
        for y, z in itertools.product(ybasis, repeat=2):
            equations.append(tuple((y[offsets[i]+j]*z[offsets[i]+k] ^
                (y[offsets[i]+k]*z[offsets[i]+j] if j != k else 0))
                for i, j, k in entries))
        assert [sum(v << i for i, v in enumerate(row)) for row in equations] == rec["equations"]
        solutions = [v for v in range(1 << len(entries))
                     if all(dot(bits(v, len(entries)), row) == 0 for row in equations)]
        assert solutions == rec["solutions"]
        projection = sorted({v % 8 for v in solutions})
        assert projection == rec["P_projection"]
        assert sorted(set(projection) & {0, 3, 4, 7}) == rec["P_norm_projection"]
        if not kp or not km:
            assert len(projection) <= 2
        elif kp ^ km == 4:
            assert len(set(projection) & {0, 3, 4, 7}) <= 2
        else:
            assert kp ^ km in (1, 5)
    assert seen == {(p, m) for p, m in itertools.product((0, 2, 3, 6, 7), repeat=2) if not p or p != m}
    assert len(seen) == 21
    maps = [[1, 2], [1, 4], [3, 6]]
    Y = [v for v in range(64) if all(sum((v >> (2*i+j) & 1) * (maps[i][j] >> k & 1)
                     for i in range(3) for j in range(2)) % 2 == 0 for k in range(3))]
    assert Y == data["canonical_Y"] and maps == data["canonical_maps"]
    allowed = []
    for code in range(512):
        mats = []
        for i in range(3):
            a, b, c = bits(code >> (3*i), 3)
            mats.append(((a, b), (b, c)))
        # Independently check norm preservation Q(Au)=2 u.Au.
        if any(2*dot(A[1], u) != 2*dot(u, tuple(dot(row, u) for row in A))
               for A in mats for u in itertools.product((0, 1), repeat=2)):
            continue
        if any(sum(dot(bits(v >> (2*i), 2), tuple(dot(row, bits(w >> (2*i), 2)) for row in mats[i]))
                   for i in range(3)) % 2 for v, w in itertools.product(Y, repeat=2)):
            continue
        allowed.append(tuple((code >> (3*i)) & 7 for i in range(3)))
    expected = sorted(tuple(v) for v in data["canonical_quotient"])
    assert sorted(allowed) == expected and len(expected) == 8
    assert all({v[i] for v in expected} == {0, 3, 4, 7} for i in range(3))
    assert all(tuple(a ^ b for a, b in zip(v, w)) in expected for v, w in itertools.product(expected, repeat=2))
    return {"kernel_pairs": 21, "canonical_matrix_triples_tested": 512, "canonical_quotient_order": 8}


def column_check(data):
    zero = []
    for selection in itertools.product((0, 1), repeat=7):
        labels = [bits(i+1, 3) for i, s in enumerate(selection) if s]
        if all(sum(v[i]*v[j] for v in labels) % 2 == 0 for i, j in itertools.product(range(3), repeat=2)):
            zero.append(sum(v << i for i, v in enumerate(selection)))
    assert sorted(zero) == data["outer_product_zero_subsets"] == [0, 127]
    affine, six = data["affine_labels"], data["six_labels"]
    assert all(rank([bits(v, 4) for v in sub]) == 3 for sub in itertools.combinations(affine, 3))
    assert all(rank([bits(v, 5) for v in sub]) == 5 for sub in itertools.combinations(six, 5))
    seen = set()
    for rec in data["support_two_cases"]:
        affected = rec["affected"]
        pairs = rec["unaffected_pairs"]
        assert sorted(affected + pairs[0] + pairs[1]) == sorted(six)
        key = (tuple(affected), tuple(pairs[0]), tuple(pairs[1]))
        assert key not in seen
        seen.add(key)
        for pair, plane in zip(pairs, rec["annihilator_planes"]):
            assert sorted([0, pair[0], pair[1], pair[0] ^ pair[1]]) == plane
        U = [bits(v, 5) for pair in pairs for v in pair]
        assert rank(U) == 4 and all(rank(U + [bits(v, 5)]) == 5 for v in affected)
    assert len(seen) == 45
    # Repeated labels in the refined pieces are allowed. Six slots on a
    # 3-space have vanishing outer sum only when nonzero labels occur evenly.
    repeated = 0
    for slots in itertools.product(range(8), repeat=6):
        if all(sum((v >> i & 1)*(v >> j & 1) for v in slots) % 2 == 0
               for i, j in itertools.product(range(3), repeat=2)):
            assert all(slots.count(v) % 2 == 0 for v in range(1, 8))
            repeated += 1
    return {"outer_subsets_tested": 128, "support_two_cases": 45,
            "repeated_label_six_slot_assignments_tested": 8**6,
            "zero_outer_six_slot_assignments": repeated}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    data = json.loads((OUT / "defect_three.json").read_text())
    assert data["proof_sha256"] == sha(ROOT / data["proof_path"])
    a = data["absorption"]
    expected = [[t, v, ((1+t)*(v % 2)) % 2, ((t+v)*(v % 2)) % 2]
                for v in range(16) for t in range(2)]
    assert a["anomaly_values"] == expected
    assert all(row[2] == row[3] for row in expected)
    assert sum(1 if row[2] == 0 else -1 for row in expected) == 16
    assert a["rank_cost"] == 5 and a["c32_rank_bound"] == 20
    counts = tree_check(data["cut_tree"])
    counts.update(column_check(data["columns"]))
    counts["local_anomaly_values"] = 32
    result = {"passed": True, "conda_environment": os.environ["CONDA_DEFAULT_ENV"],
              "proof_sha256": data["proof_sha256"], "certificate_sha256": sha(OUT / "defect_three.json"),
              "verifier_sha256": sha(Path(__file__)), "counts": counts,
              "scope": "Independent finite checks; the universal proof is written, not Lean-compiled.",
              "KILL": False, "new_Lean_formalization": False}
    (OUT / "verification.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
