#!/usr/bin/env python
"""Produce exact finite lemmas for the written defect-three exclusion."""
import hashlib
import itertools
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round9"


def span(rows):
    out = {0}
    for row in rows:
        out |= {x ^ row for x in tuple(out)}
    return out


def basis(rows):
    out, seen = [], {0}
    for row in sorted(set(rows)):
        if row not in seen:
            out.append(row)
            seen |= {x ^ row for x in tuple(seen)}
    return out


def nullspace(equations, n):
    pivots = {}
    for row in equations:
        while row:
            p = row.bit_length() - 1
            if p not in pivots:
                pivots[p] = row
                break
            row ^= pivots[p]
    out = []
    for free in range(n):
        if free in pivots:
            continue
        v = 1 << free
        for p in sorted(pivots):
            if (pivots[p] & v).bit_count() % 2:
                v ^= 1 << p
        out.append(v)
    return out


def dual(k):
    return basis(v for v in range(8) if (k & v).bit_count() % 2 == 0)


def cut_system(kp, km):
    maps = [[1, 2], dual(kp), dual(km)]
    dims = list(map(len, maps))
    offsets = [0, dims[0], dims[0] + dims[1]]
    sums = [sum(((row >> j) & 1) << (offsets[i] + z)
                for i in range(3) for z, row in enumerate(maps[i]))
            for j in range(3)]
    y_basis = nullspace(sums, sum(dims))
    entries = [(i, z, w) for i in range(3) for z in range(dims[i])
               for w in range(z, dims[i])]
    equations = []
    for u, v in itertools.product(y_basis, repeat=2):
        row = 0
        for bit, (i, z, w) in enumerate(entries):
            z, w = z + offsets[i], w + offsets[i]
            val = (u >> z & 1) * (v >> w & 1)
            if z != w:
                val ^= (u >> w & 1) * (v >> z & 1)
            row |= val << bit
        equations.append(row)
    solutions = sorted(span(nullspace(equations, len(entries))))
    projections = sorted({v & 7 for v in solutions})
    norm_projections = sorted(set(projections) & {0, 3, 4, 7})
    if not kp or not km:
        assert len(projections) <= 2
    else:
        assert len(projections) == 4
        assert (len(norm_projections) == 4) == (kp ^ km in (1, 5))
    return {"kernel_plus": kp, "kernel_minus": km, "projection_maps": maps,
            "symmetric_entries": entries, "Y_basis": y_basis,
            "equations": equations, "solutions": solutions,
            "P_projection": projections, "P_norm_projection": norm_projections}


def cut_tree():
    cases = [cut_system(kp, km) for kp, km in itertools.product((0, 2, 3, 6, 7), repeat=2)
             if not kp or kp != km]
    assert len(cases) == 21
    # Canonical quotient maps on the three local two-dimensional images.
    maps = [[1, 2], [1, 4], [3, 6]]
    Y = [v for v in range(64) if all(sum((v >> (2*i+j) & 1) * (maps[i][j] >> k & 1)
                 for i in range(3) for j in range(2)) % 2 == 0 for k in range(3))]
    mats = [((m & 1, m >> 1 & 1), (m >> 1 & 1, m >> 2 & 1)) for m in range(8)]
    triples = []
    for ms in itertools.product((0, 3, 4, 7), repeat=3):
        if all(sum((v >> (2*i+j) & 1) * mats[ms[i]][j][k] * (w >> (2*i+k) & 1)
                   for i in range(3) for j in range(2) for k in range(2)) % 2 == 0
               for v, w in itertools.product(Y, repeat=2)):
            triples.append(ms)
    assert len(triples) == 8
    assert all({m[i] for m in triples} == {0, 3, 4, 7} for i in range(3))
    return {"cases": cases, "canonical_maps": maps, "canonical_Y": Y,
            "canonical_quotient": triples}


def outer(x, n=3):
    return sum(((x >> i & 1) * (x >> j & 1)) << (n*i+j)
               for i in range(n) for j in range(n))


def columns():
    zero = []
    for mask in range(128):
        total = 0
        for x in range(1, 8):
            if mask >> (x-1) & 1:
                total ^= outer(x)
        if total == 0:
            zero.append(mask)
    assert zero == [0, 127]
    affine = list(range(8, 16))
    six = [1, 2, 4, 8, 16, 31]
    assert all(len(span(xs)) == 8 for xs in itertools.combinations(affine, 3))
    assert all(len(span(xs)) == 32 for xs in itertools.combinations(six, 5))
    records = []
    for affected in itertools.combinations(six, 2):
        unaffected = [v for v in six if v not in affected]
        for j in range(1, 4):
            pair1 = [unaffected[0], unaffected[j]]
            pair2 = [v for v in unaffected if v not in pair1]
            planes = [sorted(span(pair1)), sorted(span(pair2))]
            joined = span(pair1 + pair2)
            assert len(joined) == 16 and all(v not in joined for v in affected)
            records.append({"affected": affected, "unaffected_pairs": [pair1, pair2],
                            "annihilator_planes": planes})
    return {"outer_product_zero_subsets": zero, "affine_labels": affine,
            "six_labels": six, "support_two_cases": records}


def absorption():
    rows = []
    for v in range(16):
        z = v & 1
        for t in range(2):
            old = (1 ^ t) * z
            new = (t ^ z) * z
            assert old == new
            rows.append([t, v, old, new])
    return {"rank_eight_local_subgroup_rank": 5,
            "zero_radical_dimension": 3, "hyperbolic_plane_dimension": 2,
            "anomaly_values": rows, "rank_cost": 1 + 3 + 1,
            "c32_rank_bound": 1 + 3 + 1 + 15}


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    proof = OUT / "defect_three_certificate.tex"
    data = {"scope": "Finite lemmas accompanying the written universal lattice proof.",
            "theorem": "c=32, k=13, weighted complete action implies b<=7",
            "verdict": "INFEASIBLE", "KILL": False, "new_Lean_formalization": False,
            "dependencies": ["round-six/round-seven/round-eight written cut and phase lemmas",
                             "actual toral transport", "lattice bounds through charge 24"],
            "proof_path": str(proof.relative_to(ROOT)),
            "proof_sha256": hashlib.sha256(proof.read_bytes()).hexdigest(),
            "absorption": absorption(), "cut_tree": cut_tree(), "columns": columns()}
    (OUT / "defect_three.json").write_text(json.dumps(data, indent=2) + "\n")
    print(json.dumps({"kernel_pairs": 21, "canonical_quotient_order": 8,
                      "support_cases": 45, "absorption_rank_bound": 20}))


if __name__ == "__main__":
    main()
