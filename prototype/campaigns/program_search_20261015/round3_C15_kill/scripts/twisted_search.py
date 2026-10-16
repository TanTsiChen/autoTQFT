"""Exact C(G,1,H,psi) fusion and full-center branching for sign cocycles.

These are Lagrangian full-center algebras, NOT electric Fun(G/H).
The character formula averages the balancing projector on X tensor Y.
All arithmetic is in a splitting prime field with an integer lifting bound.
Existing completed electric and bulk computations are reused.
"""
from __future__ import annotations

import argparse
import itertools
import json
from functools import cached_property

import numpy as np

from group_search import Group, BundleRing, OUT, check_condensation, permutation_group, save, sl2_3
from targeted_groups import restore_bulk, save_bulk


def insert_binary(basis, row):
    while row:
        i = row.bit_length() - 1
        if i not in basis:
            basis[i] = row
            return True
        row ^= basis[i]
    return False


def sign_cocycles(g, h):
    """Represent H^2(H,F_2), not H^2(H,U(1)); some outputs are C-coboundaries."""
    h = sorted(h)
    pairs = [(a, b) for a in h for b in h if a != g.unit and b != g.unit]
    ix = {pair: i for i, pair in enumerate(pairs)}
    equations = {}
    for a, b, c in itertools.product(h, repeat=3):
        row = 0
        for pair in [(a, b), (int(g.mul[a, b]), c), (b, c), (a, int(g.mul[b, c]))]:
            if pair in ix:
                row ^= 1 << ix[pair]
        insert_binary(equations, row)
    free = [i for i in range(len(pairs)) if i not in equations]
    cocycle_basis = []
    for i in free:
        v = 1 << i
        for j in sorted(equations):
            if (equations[j] & v).bit_count() % 2:
                v ^= 1 << j
        cocycle_basis.append(v)
    quotient = {}
    for c in h:
        if c == g.unit:
            continue
        v = sum(1 << i for i, (a, b) in enumerate(pairs)
                if (int(a == c) + int(b == c) + int(g.mul[a, b] == c)) % 2)
        insert_binary(quotient, v)
    representatives = []
    for v in cocycle_basis:
        if insert_binary(quotient, v):
            representatives.append(v)
    out = []
    for mask in range(1 << len(representatives)):
        v = 0
        for i, w in enumerate(representatives):
            if mask >> i & 1:
                v ^= w
        beta = np.zeros((g.order, g.order), dtype=np.int8)
        for i, (a, b) in enumerate(pairs):
            beta[a, b] = v >> i & 1
        # Verify the actual cocycle, separately from linear-algebra construction.
        for a, b, c in itertools.product(h, repeat=3):
            assert (int(beta[a, b]) + int(beta[g.mul[a, b], c]) -
                    int(beta[b, c]) - int(beta[a, g.mul[b, c]])) % 2 == 0
        out.append(beta)
    return out


def projective_characters(g, k, theta):
    if not any(theta(a, b) for a in k for b in k):
        return g.characters(k)
    elems = list(itertools.product((0, 1), sorted(k)))
    ext = Group("central_extension", elems,
                lambda x, y: ((x[0] + y[0] + theta(x[1], y[1])) % 2,
                              int(g.mul[x[1], y[1]])))
    ext.p = g.p
    tab = ext.characters(ext.all)
    ix = {x: i for i, x in enumerate(elems)}
    z = ix[(1, g.unit)]
    selected = [i for i, d in enumerate(tab["dimensions"])
                if tab["chars"][i][z] == -d % g.p]
    dims = [tab["dimensions"][i] for i in selected]
    chars = [{a: tab["chars"][i][ix[(0, a)]] for a in k} for i in selected]
    assert sum(d * d for d in dims) == len(k)
    return {"dimensions": dims, "chars": chars}


class BimoduleRing:
    def __init__(self, g, h, beta):
        self.g, self.h, self.beta = g, frozenset(h), beta
        hs = sorted(h)
        self.hix = {a: i for i, a in enumerate(hs)}
        remaining = set(g.all)
        self.blocks, self.labels, dims = [], [], []
        while remaining:
            z = g.unit if g.unit in remaining else min(remaining)
            trans = {}
            for a, b in itertools.product(hs, repeat=2):
                x = int(g.mul[g.mul[a, z], g.inv[b]])
                trans.setdefault(x, (a, b))
            remaining.difference_update(trans)
            k = frozenset(a for a in h if g.conj[g.inv[z], a] in h)
            def theta(a, b):
                return int(beta[a, b] ^ beta[g.conj[g.inv[z], a], g.conj[g.inv[z], b]])
            table = projective_characters(g, k, theta)
            block = []
            for j, d in enumerate(table["dimensions"]):
                block.append(len(self.labels))
                self.labels.append((z, j))
                dims.append(len(h) // len(k) * d)
            self.blocks.append((z, trans, k, table, block))
        self.rank = len(self.labels)
        self.dims = np.array(dims, dtype=np.int64)
        assert sum(d * d for d in dims) == g.order
        self.ch = np.zeros((len(h), g.order, self.rank), dtype=np.int64)
        for z, trans, k, table, block in self.blocks:
            for x, (u, v) in trans.items():
                for a in hs:
                    b = int(g.conj[g.inv[x], a])
                    if b not in h:
                        continue
                    aa, bb = int(g.conj[g.inv[u], a]), int(g.conj[g.inv[v], b])
                    assert aa in k and bb == g.conj[g.inv[z], aa]
                    sign = (-1) ** int(beta[a, u] ^ beta[b, v] ^ beta[u, aa] ^ beta[v, bb])
                    for j, col in enumerate(block):
                        self.ch[self.hix[a], x, col] = sign * table["chars"][j][aa] % g.p

    def inverse_character(self, z, a, chi):
        g, beta = self.g, self.beta
        b = int(g.conj[g.inv[z], a])
        sign = (-1) ** int(beta[a, g.inv[a]] ^ beta[b, g.inv[b]])
        return sign * chi[int(g.inv[a])] % g.p

    @cached_property
    def fusion(self):
        g, p = self.g, self.g.p
        n = np.zeros((self.rank,) * 3, dtype=np.int64)
        for z, trans, k, table, block in self.blocks:
            for a in k:
                xs = [x for x in g.all if g.conj[g.inv[x], a] in self.h]
                bs = [self.hix[int(g.conj[g.inv[x], a])] for x in xs]
                ys = [int(g.mul[g.inv[x], z]) for x in xs]
                conv = self.ch[self.hix[a], xs, :].T @ self.ch[bs, ys, :] % p
                for j, col in enumerate(block):
                    n[:, :, col] += conv * self.inverse_character(z, a, table["chars"][j])
                    n[:, :, col] %= p
            scale = pow(len(self.h) * len(k), -1, p)
            for col in block:
                n[:, :, col] = n[:, :, col] * scale % p
        assert np.all(n <= np.minimum(self.dims[:, None, None], self.dims[None, :, None]))
        assert np.array_equal(np.einsum("ijk,k->ij", n, self.dims), self.dims[:, None] * self.dims[None, :])
        assert np.array_equal(n[0], np.eye(self.rank, dtype=np.int64))
        assert np.array_equal(n[:, 0, :], np.eye(self.rank, dtype=np.int64))
        self.dual = [int(np.flatnonzero(n[i, :, 0])[0]) for i in range(self.rank)]
        for i, j, k in itertools.product(range(self.rank), repeat=3):
            assert n[i, j, k] == n[k, self.dual[j], i] == n[self.dual[i], k, j]
        assert all(sum(n[i, :, 0]) == 1 and self.dual[self.dual[i]] == i for i in range(self.rank))
        return n

    def central_functor(self, bulk):
        g, p, beta = self.g, self.g.p, self.beta
        f = np.zeros((bulk.rank, self.rank), dtype=np.int64)
        for z, trans, k, table, block in self.blocks:
            for a in k:
                c = int(g.conj[g.inv[z], a])
                char = np.zeros(bulk.rank, dtype=np.int64)
                for h in self.h:
                    if g.mul[a, h] == g.mul[h, c]:
                        sign = (-1) ** int(beta[a, h] ^ beta[h, c])
                        char += sign * bulk.ch[a, g.mul[z, g.inv[h]], :]
                char %= p
                for j, col in enumerate(block):
                    f[:, col] += char * self.inverse_character(z, a, table["chars"][j])
                    f[:, col] %= p
            for col in block:
                f[:, col] = f[:, col] * pow(len(k), -1, p) % p
        assert np.array_equal(f @ self.dims, bulk.dims)
        return f

    data = BundleRing.data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--groups", nargs="+", default=["S3", "A4", "S4", "A5", "SL2_3"])
    args = ap.parse_args()
    aggregate = OUT / "twisted_search.json"
    rows = json.loads(aggregate.read_text())["cases"] if aggregate.exists() else []
    for name in args.groups:
        if name == "SL2_3":
            g = sl2_3()
        else:
            g = permutation_group(name, int(name[1:]), name.startswith("A"))
        bulk = restore_bulk(g)
        subgroups = json.loads((OUT / f"{name}_search.json").read_text())["subgroups"]
        for subgroup in subgroups:
            no, h = subgroup["subgroup_index"], frozenset(subgroup["H"])
            betas = sign_cocycles(g, h)
            print(name, "H", no, "order", len(h), "F2 classes", len(betas), flush=True)
            for j, beta in enumerate(betas):
                filename = f"{name}_lagrangian_H{no}_coc{j}.json"
                if (OUT / filename).exists():
                    continue
                wall = BimoduleRing(g, h, beta)
                f = wall.central_functor(bulk)
                checks = check_condensation(bulk, wall, f, full=True)
                a = f[:, 0]
                assert int(a @ bulk.dims) == g.order
                row = {"group": name, "subgroup_index": no, "H_order": len(h), "cocycle_index": j,
                       "cohomology_coefficients": "F2", "algebra_dimension": g.order,
                       "algebra_length": int(sum(a)), "wall_rank": wall.rank,
                       "M_bulk": int(bulk.fusion.max()), "M_wall": int(wall.fusion.max()),
                       "checks": checks, "result_file": filename}
                row["violation"] = row["M_wall"] > row["algebra_length"] * row["M_bulk"]
                print("  coc", j, "L", row["algebra_length"], "M", row["M_wall"],
                      "rank", wall.rank, "VIOLATION", row["violation"], flush=True)
                save(filename, {**row, "H": sorted(h), "beta": beta[np.ix_(sorted(h), sorted(h))].tolist(),
                                "a": a.tolist(), "F": f.tolist(), "wall": wall.data()})
                rows.append(row)
                save(aggregate.name, {"scope": "C(G,1,H,(-1)^beta), all F2 classes for each saved subgroup",
                                      "cases": rows})


if __name__ == "__main__":
    main()
