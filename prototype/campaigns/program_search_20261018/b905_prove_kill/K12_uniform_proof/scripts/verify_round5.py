#!/usr/bin/env python
"""Independent finite verification; imports no round-five producer.

Graph orbits are rebuilt using packed 28-edge graphs and lookup tables,
instead of the producer's 8-by-8 matrices. Lattice and binary arithmetic
are checked directly from the saved data. Paper lemmas remain paper lemmas.
"""
import hashlib
import itertools
import json
import os
import sys
from collections import Counter
from pathlib import Path

import numpy as np
import sympy as sp
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/round5"


def rank(rows):
    pivots = {}
    for row in rows:
        while row:
            p = row & -row
            if p not in pivots:
                pivots[p] = row
                break
            row ^= pivots[p]
    return len(pivots)


def span(rows):
    result = {0}
    for r in rows:
        result |= {v ^ r for v in tuple(result)}
    return result


def bits(M):
    return [sum((int(x) % 2) << j for j, x in enumerate(row)) for row in M.tolist()]


def integer(M):
    assert all(x.q == 1 for x in M)
    return np.array(M.tolist(), dtype=np.int64)


@njit
def graph_orbits():
    edges = np.zeros((8, 8), dtype=np.int64)
    free = np.zeros(28, dtype=np.int64)
    n, k = 0, 0
    for i in range(8):
        for j in range(i + 1, 8):
            edges[i, j] = edges[j, i] = 1 << n
            if j < 7:
                free[n] = 1 << k
                k += 1
            n += 1
    lo = np.zeros(1 << 14, dtype=np.int64)
    hi = np.zeros(1 << 14, dtype=np.int64)
    for m in range(1 << 14):
        for j in range(14):
            if m >> j & 1:
                lo[m] |= free[j]
                hi[m] |= free[j + 14]
    packed = np.zeros(1 << 21, dtype=np.int64)
    for m in range(1 << 21):
        g, k = 0, 0
        parity = np.ones(7, dtype=np.int64)
        for i in range(7):
            for j in range(i + 1, 7):
                if m >> k & 1:
                    g |= edges[i, j]
                    parity[i] ^= 1
                    parity[j] ^= 1
                k += 1
        for i in range(7):
            if parity[i]:
                g |= edges[i, 7]
        packed[m] = g
    complement = np.zeros(256, dtype=np.int64)
    swaps = np.zeros((7, 256), dtype=np.int64)
    for m in range(256):
        for i in range(8):
            if m >> i & 1:
                for j in range(i + 1, 8):
                    if m >> j & 1:
                        complement[m] |= edges[i, j]
        for v in range(7):
            for i in range(8):
                if i != v and i != v + 1 and m >> i & 1:
                    swaps[v, m] ^= edges[v, i] ^ edges[v + 1, i]
    labels = np.zeros(1 << 21, dtype=np.int16)
    queue = np.zeros(1 << 21, dtype=np.int32)
    label = 0
    sizes = []
    representatives = []
    for start in range(1 << 21):
        if labels[start]:
            continue
        label += 1
        representatives.append(start)
        labels[start] = label
        queue[0] = start
        head, tail = 0, 1
        while head < tail:
            g = packed[queue[head]]
            head += 1
            neighbours = np.zeros(8, dtype=np.int64)
            for i in range(8):
                for j in range(8):
                    if g & edges[i, j]:
                        neighbours[i] |= 1 << j
            for op in range(15):
                if op < 8:
                    h = g ^ complement[neighbours[op]]
                else:
                    v = op - 8
                    h = g ^ swaps[v, neighbours[v] ^ neighbours[v + 1]]
                key = lo[h & 16383] | hi[h >> 14]
                if labels[key] == 0:
                    labels[key] = label
                    queue[tail] = key
                    tail += 1
        sizes.append(tail)
    return labels, representatives, sizes


def main():
    assert os.environ.get("CONDA_DEFAULT_ENV") == "instrMCPdev"
    graphs = json.loads((OUT / "graph_classification.json").read_text())
    labels, representatives, sizes = graph_orbits()
    assert np.array_equal(labels, np.load(OUT / "graph_orbits.npy"))
    assert representatives == [r["representative"] for r in graphs["orbits"]]
    assert sizes == [r["size"] for r in graphs["orbits"]]
    assert sum(sizes) == 2097152 and len(sizes) == 21
    print("Verified 2,097,152 graphs and 21 orbits.", flush=True)
    data = json.loads((OUT / "d4_screen.json").read_text())
    result = json.loads((OUT / "alternating_exclusion.json").read_text())
    indexed = {(m["graph_representative"], tuple(m["checks"])): m for m in result["models"]}
    counts = Counter()
    models = {}
    for model, diagram in zip(data["models"], graphs["orbits"]):
        rep = model["graph_representative"]
        assert rep == diagram["representative"]
        graph = diagram["adjacency"]
        assert all(sum(row) % 2 == 1 for row in graph)
        H = span([sum(graph[i][j] << (2*j) for j in range(8)) ^ (1 << (2*i+1)) for i in range(8)])
        assert len(H) == 256 and all(sum(bool((h >> (2*j)) & 3) for j in range(8)) % 2 == 0 for h in H)
        E = sp.Matrix(model["euclidean_basis"])
        G = E * E.T
        Gn = integer(G)
        assert G.det() == 1 and E.det() != 0 and all(G[i, i] % 2 == 0 for i in range(32))
        Einv = E.inv()
        # Check the entire original D4^8 and all graph glue generators in L.
        d4 = sp.Matrix([[1,-1,0,0],[0,1,-1,0],[0,0,1,-1],[0,0,1,1]])
        J = sp.diag(*[d4] * 8)
        assert all(x.q == 1 for x in J*Einv)
        dual = (d4*d4.T).inv()*d4
        for i in range(8):
            glue = sp.Matrix.hstack(*[graph[i][j]*dual[0,:] + int(i==j)*dual[3,:] for j in range(8)])
            assert all(x.q == 1 for x in glue*Einv)
        assert abs(J.det()/E.det()) == 256
        singles = []
        for i, saved in enumerate(model["single_block_signs"]):
            S = integer((E*sp.diag(*[1-2*int(j//4==i) for j in range(32)])*Einv).T)
            assert np.array_equal(S, saved) and np.array_equal(S.T@Gn@S, Gn)
            singles.append(S)
        covered = set()
        for trial in model["trials"]:
            B = trial["image_basis"]
            b = trial["b"]
            image = span(B)
            assert rank(B) == b and all(x.bit_count()%2 == 0 for x in image)
            columns = [sum(((x>>i)&1)<<j for j,x in enumerate(B)) for i in range(8)]
            assert len(set(columns)) == 8
            assert all((x & s).bit_count()%2 == 0 for s in trial["checks"] for x in image)
            covered.add(tuple(trial["checks"]))
            F = trial["toral_screen"]["F_basis"]
            equations = []
            for word in B:
                S = np.eye(32, dtype=np.int64)
                for i in range(8):
                    if word >> i & 1:
                        S = S@singles[i]
                equations.extend(bits(S - np.eye(32,dtype=np.int64)))
            assert len(F) == rank(F) == 32-rank(equations)
            assert all((f&e).bit_count()%2 == 0 for f in F for e in equations)
            HB = {h for h in H if all((h & sum(3 << (2*i) for i in range(8) if word>>i&1)) in H for word in B)}
            rec = indexed[(rep,tuple(trial["checks"]))]
            assert HB == set(rec["fixed_glue"]) and len(HB) == 2**rec["tau"]
            assert len(F) == 24+rec["tau"]
            tau = rec["tau"]
            if rec["exclusion"] == "mixed_phase_compression":
                assert tau <= 1
                target = 21-b
                # At the target, the projected toral space is blockwise
                # isotropic by the paper polar lemma, then compression fails.
                assert target-tau-8 > (2 if b==7 or trial["checks"][1].bit_count()%2 else 5)
                assert b > 2*(16-target+tau)
            elif rec["exclusion"] == "D32_plus":
                assert rep == 0
            else:
                assert rec["exclusion"] == "two_D16_plus_partial_signs"
                assert rep == 7 and trial["checks"] == [255,15]
                assert all(any(0 < (w & part).bit_count() < 4 for w in image) for part in (15,240))
            counts[rec["exclusion"]] += 1
        expected = {(255,)} | {(255,s) for s in range(1,128) if s.bit_count() not in (2,6)}
        assert covered == expected and len(covered) == 100
        models[rep] = E
    assert dict(counts) == result["stages"] and sum(counts.values()) == 2100
    # Verify the two exceptional identifications by direct root-and-spin
    # membership; this does not recreate the producer's HNF target bases.
    for splitting in result["exceptional_splittings"]:
        E = models[splitting["graph_representative"]]
        T = sp.Matrix(splitting["orthogonal_triality"])
        assert T*T.T == sp.eye(32)
        inverse = (E*T).inv()
        first = 0
        for n in splitting["factor_ranks"]:
            for i in range(first, first+n-1):
                v = sp.zeros(1,32)
                v[i], v[i+1] = 1, -1
                assert all(x.q == 1 for x in v*inverse)
            v = sp.zeros(1,32)
            v[first+n-2], v[first+n-1] = 1,1
            assert all(x.q == 1 for x in v*inverse)
            v = sp.Matrix(1,32,[sp.Rational(1,2) if first<=i<first+n else 0 for i in range(32)])
            assert all(x.q == 1 for x in v*inverse)
            first += n
        assert first == 32
    # Polynomial lemma: compare coefficient vectors, not truth tables.
    functions = {}
    for x, l in itertools.product(range(16),repeat=2):
        coeff = l ^ (x & l)
        bit = 4
        for i,j in itertools.combinations(range(4),2):
            coeff |= ((((x>>i)&1)*((l>>j)&1) ^ ((x>>j)&1)*((l>>i)&1))) << bit
            bit += 1
        if coeff:
            assert coeff not in functions or functions[coeff] == x
            functions[coeff] = x
    assert len(functions) == 120
    # The zero-radical-phase seven-character branch uses six H8 models.
    words = set()
    for e,x,y,z in itertools.product(range(2), repeat=4):
        word = (15 if e else 0) ^ (51 if x else 0) ^ (85 if y else 0) ^ (255 if z else 0)
        words.add(word)
        assert word.bit_count()%4 == 0
        assert (word.bit_count()//4)%2 == (e ^ ((1^e)&(x^y^(x&y))))
    assert len(words)==16
    assert all(1+(8-a)//2+a//2+15==20 for a in (2,4,6,8))
    e8 = json.loads((OUT / "e8_singular_orbit.json").read_text())
    E = sp.Matrix(e8["basis"])
    G = E*E.T
    assert G.det() == 1 and all(G[i,i]%2==0 for i in range(8))
    roots = [sp.Matrix(1,8,r) for r in e8["roots"]]
    assert len({tuple(r) for r in roots}) == 240 and all((r*G*r.T)[0]==2 for r in roots)
    singular = set()
    for v in range(1,256):
        row = sp.Matrix(1,8,[(v>>i)&1 for i in range(8)])
        if (row*G*row.T)[0] % 4 == 0:
            singular.add(v)
    assert len(singular)==135 and singular==set(e8["singular_residues"])
    tree = e8["reflection_tree"]
    reached={e8["seed"]}
    for v in e8["singular_residues"][1:]:
        parent, i=tree[str(v)]
        assert parent in reached
        row=sp.Matrix(1,8,[(parent>>j)&1 for j in range(8)])
        transformed=row-(row*G*roots[i].T)[0]*roots[i]
        assert v==sum((int(x)%2)<<j for j,x in enumerate(transformed))
        reached.add(v)
    assert reached==singular
    lean=json.loads((OUT / "lean_inputs.json").read_text())
    for entry in lean["declarations"]:
        p=Path(entry["source_path"])
        assert hashlib.sha256(p.read_bytes()).hexdigest()==entry["sha256"]
    assert not result["KILL"] and not result["c32_closed"]
    assert not result["all_fifteen_unrestricted_weighted_tuples_excluded"]
    record={"passed":True,"conda_environment":os.environ["CONDA_DEFAULT_ENV"],"python":sys.executable,
            "graphs":2097152,"graph_orbits":21,"lattice_image_instances":2100,
            "phase_gap_polynomials":120,"H8_code_words":16,"E8_singular_orbit":135,"stages":dict(counts),
            "all_fifteen_unrestricted_weighted_tuples_excluded":False,"c32_closed":False,"KILL":False,
            "certificate_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob("*.json") if p.name!="verification.json"}}
    (OUT/"verification.json").write_text(json.dumps(record,indent=2)+"\n")
    print(json.dumps(record))


if __name__ == "__main__":
    main()
