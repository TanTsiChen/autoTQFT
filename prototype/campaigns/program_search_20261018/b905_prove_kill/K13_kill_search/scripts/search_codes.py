"""Finite, explicitly scoped code-lattice/2-neighbour image search.

All rejections use necessary conditions valid for arbitrary lift phases.
Survivors are recorded as unresolved, never promoted to constructions.
"""
from pathlib import Path
import argparse
from collections import Counter
import json
from math import lcm
import random
import re
import time
import numpy as np
import sympy as sp
from algebra import bits, pack, rank, nullspace, echelon, reduce, quadratic_index
from lattices import construction_a, even_neighbor, integer_kernel
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]
SEED = 905130018


def read_codes(n):
    filename = "32-II.magma" if n == 32 else "40-II8.magma"
    data = (ROOT / "results" / "sources" / filename).read_text()
    codes = []
    for item in re.finditer(r"LinearCode<GF\(2\)," + str(n) + r"\|(.+?)>", data, re.S):
        rows = re.findall(r"\[([\s01,]+)\]", item.group(1))
        C = [pack([int(x) for x in re.findall('[01]', row)]) for row in rows]
        assert len(C) == n // 2 and rank(C) == n // 2
        assert all(x.bit_count() % 4 == 0 for x in C)
        assert all((x & y).bit_count() % 2 == 0 for x in C for y in C)
        codes.append(C)
    return codes


class FastLattice:
    def __init__(self, L):
        self.L, self.n = L, L.n
        den = lcm(*[int(x.q) for x in L.B])
        invden = lcm(*[int(x.q) for x in L.Binv])
        self.A = np.array((L.B * den).tolist(), dtype=np.int64)
        self.Ainv = np.array((L.Binv * invden).tolist(), dtype=np.int64)
        self.den = den * invden
        self.G = np.array(L.G.tolist(), dtype=np.int64)
        self.I = np.eye(L.n, dtype=np.int64)
        self.cache = {}

    def sign(self, mask):
        if mask not in self.cache:
            sig = np.array([1 - 2 * ((mask >> j) & 1) for j in range(self.n)], dtype=np.int64)
            S = (self.A * sig) @ self.Ainv
            assert np.all(S % self.den == 0)
            S //= self.den
            assert np.array_equal(S @ self.G @ S.T, self.G)
            self.cache[mask] = S
        return self.cache[mask]

    def screen(self, masks):
        S = [self.sign(x) for x in masks]
        return self.screen_matrices(S)

    def screen_matrices(self, S):
        n, b = self.n, len(S)
        F = nullspace([pack(col) for A in S for col in (A-self.I).T], n)
        W = np.array([bits(x, n) for x in F], dtype=np.int64).reshape(len(F), n)
        gram = W @ self.G @ W.T
        qi = quadratic_index(gram.tolist())
        k = min(n // 2, qi["witt_index"])
        if b > n // 8:
            k = min(k, n // 2 - 1)
        tested = []
        # Products supply further phase-independent polar forms.
        candidates = S + [S[i] @ S[j] for i in range(b) for j in range(i)]
        for i, A in enumerate(candidates):
            if b + k <= 5 * n // 8:
                break
            Wp = W @ (self.I + A)
            assert np.all(Wp % 2 == 0)
            Wp //= 2
            polar = Wp @ self.G @ Wp.T
            rr = rank(pack(row) for row in polar)
            assert rr % 2 == 0
            k = min(k, len(F) - rr // 2)
            tested.append({"word_index": i, "polar_rank": rr})
        return {"b": b, "fixed_dimension": len(F), "quadratic": qi,
                "mixed_polar_tests": tested, "k_upper": k, "r_upper": b + k,
                "excluded": b + k <= 5 * n // 8}


def character_blocks(masks, n):
    groups = {}
    for j in range(n):
        label = sum(((m >> j) & 1) << i for i, m in enumerate(masks))
        groups.setdefault(label, []).append(j)
    return list(groups.values())


def code_glue(C, masks, n):
    blocks = character_blocks(masks, n)
    dims = [len(C) - rank(x & ~sum(1 << j for j in block) for x in C) for block in blocks]
    d = len(C) - sum(dims)
    return {"d": d, "log2_order": d, "elementary": True,
            "character_ranks": sorted(map(len, blocks)), "shortened_dimensions": dims}


def exact_glue(L, masks):
    rows = []
    for block in character_blocks(masks, L.n):
        outside = [j for j in range(L.n) if j not in block]
        U = integer_kernel(L.B[:, outside].T).T
        rows += U.tolist()
    J = sp.Matrix(rows)
    assert J.rows == L.n
    D = smith_normal_form(J, domain=sp.ZZ)
    invariants = [abs(int(D[i, i])) for i in range(L.n) if abs(D[i, i]) != 1]
    assert all(x > 1 and x & (x-1) == 0 for x in invariants)
    return {"d": len(invariants), "log2_order": sum(x.bit_length()-1 for x in invariants),
            "elementary": all(x == 2 for x in invariants), "smith_nonunits": invariants,
            "character_ranks": sorted(map(len, character_blocks(masks, L.n)))}


def random_image(C, n, b, rng):
    chosen = [(1 << n) - 1]
    while len(chosen) < b:
        x = 0
        for c in C:
            if rng.getrandbits(1):
                x ^= c
        if rank(chosen + [x]) > len(chosen):
            chosen.append(x)
    return chosen


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--samples', type=int, default=2)
    parser.add_argument('--codes40', type=int, default=17)
    args = parser.parse_args()
    rng = random.Random(SEED)
    dest = ROOT / "results"
    records, lattice_records = [], []
    t0 = time.time()
    source_counts = {}
    for n in [32, 40]:
        codes = read_codes(n)
        source_counts[str(n)] = len(codes)
        indices = list(range(len(codes))) if n == 32 else sorted(set(
            i * (len(codes)-1) // (args.codes40-1) for i in range(args.codes40)))
        for idx in indices:
            C = codes[idx]
            L = construction_a(f"A{n}_code{idx+1}", C, n)
            # All-one ambient vector belongs to A(C); choose the even neighbour.
            coord = sp.ones(1, n) * L.Binv
            assert all(x.q == 1 for x in coord)
            residue = pack(coord)
            N, trans = even_neighbor(L, residue)
            for kind, model in [('A', L), ('neighbor', N)]:
                fast = FastLattice(model)
                model_id = len(lattice_records)
                lattice_records.append({**model.serialize(), "code_index_one_based": idx+1,
                                        "code": C, "kind": kind, "neighbor_residue": residue})
                for b in range(n//8 + 2, min(16, len(C)) + 1):
                    for sample in range(args.samples):
                        masks = random_image(C, n, b, rng)
                        record = {"model": model_id, "masks": masks, "sample": sample,
                                  **fast.screen(masks)}
                        if kind == 'A':
                            record["glue"] = code_glue(C, masks, n)
                        # Full phase solve is especially useful when the necessary bound survives.
                        if not record['excluded']:
                            sol = model.phase_system([sp.Matrix(fast.sign(x).tolist()) for x in masks[1:]])
                            record['phase_system'] = sol
                            if not sol['consistent']:
                                record['excluded'] = True
                                record['reason'] = 'No elementary lift section'
                        records.append(record)
                # Full code image is a distinguished large 2-group, even at dimension 40.
                masks = [(1 << n)-1]
                for v in C:
                    if rank(masks + [v]) > len(masks):
                        masks.append(v)
                record = {"model": model_id, "masks": masks, "sample": "full_code",
                          **fast.screen(masks)}
                record['glue'] = code_glue(C, masks, n) if kind == 'A' else exact_glue(model, masks)
                if not record['excluded']:
                    sol = model.phase_system([sp.Matrix(fast.sign(x).tolist()) for x in masks[1:]])
                    record['phase_system'] = sol
                    if not sol['consistent']:
                        record['excluded'] = True
                        record['reason'] = 'No elementary lift section'
                records.append(record)
            print(f"c={n} code={idx+1}/{len(codes)} images={len(records)} unresolved={sum(not r['excluded'] for r in records)} seconds={time.time()-t0:.1f}", flush=True)
            (dest / "code_search_progress.json").write_text(json.dumps({"completed_code": idx+1, "c": n,
                    "images": len(records), "unresolved": sum(not r['excluded'] for r in records)}))
    (dest / "code_lattices.json").write_text(json.dumps(lattice_records) + '\n')
    out = {"seed": SEED, "source_code_counts": source_counts, "settings": vars(args),
           "lattice_models": len(lattice_records), "image_trials": len(records),
           "excluded": sum(r['excluded'] for r in records),
           "unresolved": sum(not r['excluded'] for r in records), "records": records}
    (dest / "code_search.json").write_text(json.dumps(out, indent=2) + '\n')
    print({k:v for k,v in out.items() if k != 'records'}, flush=True)


if __name__ == '__main__':
    main()
