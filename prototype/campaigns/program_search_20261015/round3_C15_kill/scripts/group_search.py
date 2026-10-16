"""Exact fusion of H-equivariant G-graded vector spaces, in a splitting field.

No floating-point arithmetic is used.  A prime p > |G| containing all
|G|-th roots of unity suffices.  Ordinary simple dimensions and fusion
coefficients are < p, so their residues recover the integers uniquely.
See the report for the lifting justification.  Run inside <local-python-env>.
"""
from __future__ import annotations

import argparse
import itertools
import json
import os
from functools import cached_property
from math import isqrt
from pathlib import Path

import numpy as np
# SymPy 1.14 + python-flint in <local-python-env> cannot sort modular factors.
# Its pure-Python exact ground domain avoids that upstream interoperability bug.
os.environ["SYMPY_GROUND_TYPES"] = "python"
import sympy as sp

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def nullspace_mod(matrix, p):
    a = [[int(x) % p for x in row] for row in matrix]
    nr, nc = len(a), len(a[0])
    pivots = []
    for c in range(nc):
        pivot = next((r for r in range(len(pivots), nr) if a[r][c]), None)
        if pivot is None:
            continue
        r = len(pivots)
        a[r], a[pivot] = a[pivot], a[r]
        scale = pow(a[r][c], -1, p)
        a[r] = [(x * scale) % p for x in a[r]]
        for s in range(nr):
            if s != r and a[s][c]:
                fac = a[s][c]
                a[s] = [(x - fac * y) % p for x, y in zip(a[s], a[r])]
        pivots.append(c)
        if len(pivots) == nr:
            break
    basis = []
    for c in range(nc):
        if c in pivots:
            continue
        v = [0] * nc
        v[c] = 1
        for r, j in enumerate(pivots):
            v[j] = -a[r][c] % p
        basis.append(v)
    return basis


class Group:
    def __init__(self, name, elements, multiply):
        self.name = name
        self.elements = list(elements)
        self.order = len(self.elements)
        ix = {g: i for i, g in enumerate(self.elements)}
        self.mul = np.array([[ix[multiply(g, h)] for h in self.elements]
                             for g in self.elements], dtype=np.int64)
        self.unit = next(i for i in range(self.order)
                         if list(self.mul[i]) == list(range(self.order)))
        self.inv = np.array([next(j for j in range(self.order)
                                 if self.mul[i, j] == self.unit)
                             for i in range(self.order)], dtype=np.int64)
        self.conj = self.mul[self.mul, self.inv[:, None]]
        self.all = frozenset(range(self.order))
        # Keep products of rank-sized character matrices well within int64.
        self.p = next(self.order * t + 1 for t in range(2, 10000)
                      if sp.isprime(self.order * t + 1))
        assert self.p > self.order
        self.character_cache = {}

    def closure(self, generators):
        found = {self.unit}
        todo = [self.unit]
        generators = tuple(generators)
        while todo:
            x = todo.pop()
            for g in generators:
                y = int(self.mul[x, g])
                if y not in found:
                    found.add(y)
                    todo.append(y)
        return frozenset(found)

    def subgroup_representatives(self):
        seen = {frozenset([self.unit])}
        todo = list(seen)
        while todo:
            h = todo.pop()
            for x in sorted(self.all - h):
                k = self.closure(list(h) + [x])
                if k not in seen:
                    seen.add(k)
                    todo.append(k)
        reps = []
        while seen:
            h = min(seen, key=lambda s: (len(s), sorted(s)))
            reps.append(h)
            for g in self.all:
                seen.discard(frozenset(int(self.conj[g, x]) for x in h))
        return reps

    def orbits(self, h, domain=None):
        remaining = set(self.all if domain is None else domain)
        result = []
        while remaining:
            g = self.unit if self.unit in remaining else min(remaining)
            transport = {}
            for x in sorted(h):
                transport.setdefault(int(self.conj[x, g]), x)
            result.append((g, transport))
            remaining.difference_update(transport)
        return result

    def characters(self, h):
        h = frozenset(h)
        if h in self.character_cache:
            return self.character_cache[h]
        classes = self.orbits(h, h)
        sizes = [len(c) for _, c in classes]
        reps = [g for g, _ in classes]
        class_of = {x: i for i, (_, c) in enumerate(classes) for x in c}
        r, p = len(classes), self.p
        cm = np.zeros((r, r, r), dtype=np.int64)
        for i, (_, ci) in enumerate(classes):
            for j, (_, cj) in enumerate(classes):
                for x, y in itertools.product(ci, cj):
                    cm[i, class_of[int(self.mul[x, y])], j] += 1
                for k in range(r):
                    assert cm[i, k, j] % sizes[k] == 0
                    cm[i, k, j] //= sizes[k]
        # Simultaneously diagonalize the commuting class-sum operators.
        # A deterministic separating combination is found by exact factoring.
        z = sp.Symbol("z")
        vectors = None
        rng = np.random.default_rng(1701)
        for attempt in range(100):
            coeffs = rng.integers(0, p, size=r, dtype=np.int64)
            matrix = sum(int(c) * cm[i].T for i, c in enumerate(coeffs)) % p
            cp = sp.Matrix(matrix.tolist()).charpoly(z).as_expr()
            _, factors = sp.factor_list(cp, z, modulus=p)
            if len(factors) != r or any(sp.degree(f, z) != 1 or e != 1
                                        for f, e in factors):
                continue
            vectors = []
            for f, _ in factors:
                pol = sp.Poly(f, z, modulus=p)
                eigenvalue = -int(pol.nth(0)) * pow(int(pol.nth(1)), -1, p) % p
                basis = nullspace_mod(matrix - eigenvalue * np.eye(r, dtype=np.int64), p)
                assert len(basis) == 1 and basis[0][0] != 0
                v = np.array(basis[0], dtype=np.int64)
                v = v * pow(int(v[0]), -1, p) % p
                assert all(np.array_equal(cm[i].T @ v % p, int(v[i]) * v % p)
                           for i in range(r))
                vectors.append(v)
            break
        assert vectors is not None
        inv_class = [class_of[int(self.inv[g])] for g in reps]
        rows = []
        for v in vectors:
            normalized = [int(v[i]) * pow(sizes[i], -1, p) % p for i in range(r)]
            norm = sum(sizes[i] * normalized[i] * normalized[inv_class[i]]
                       for i in range(r)) % p
            d2 = len(h) * pow(norm, -1, p) % p
            ds = [d for d in range(1, isqrt(len(h)) + 1) if d * d == d2]
            assert len(ds) == 1
            d = ds[0]
            vals = tuple(d * v % p for v in normalized)
            rows.append((d, vals))
        rows.sort(key=lambda item: (item[1] != (1,) * r, item[0], item[1]))
        assert sum(d * d for d, _ in rows) == len(h)
        chars = [{x: row[class_of[x]] for x in h} for d, row in rows]
        for i in range(r):
            for j in range(r):
                inner = sum(chars[i][x] * chars[j][int(self.inv[x])] for x in h) % p
                assert inner == (len(h) if i == j else 0)
        result = {"classes": [sorted(c) for g, c in classes],
                  "representatives": reps, "dimensions": [d for d, row in rows],
                  "values": [list(row) for d, row in rows], "chars": chars}
        self.character_cache[h] = result
        return result


def permutation_group(name, n, even=False):
    elements = list(itertools.permutations(range(n)))
    if even:
        elements = [g for g in elements if sum(g[i] > g[j] for i in range(n)
                    for j in range(i + 1, n)) % 2 == 0]
    return Group(name, elements, lambda g, h: tuple(g[h[i]] for i in range(n)))


def sl2_3():
    elements = [(a, b, c, d) for a, b, c, d in itertools.product(range(3), repeat=4)
                if (a * d - b * c) % 3 == 1]
    def mul(g, h):
        a, b, c, d = g
        e, f, j, k = h
        return ((a * e + b * j) % 3, (a * f + b * k) % 3,
                (c * e + d * j) % 3, (c * f + d * k) % 3)
    return Group("SL2_3", elements, mul)


class BundleRing:
    def __init__(self, g, h):
        self.g, self.h = g, frozenset(h)
        self.orbits = g.orbits(self.h)
        self.labels, self.dims, self.blocks = [], [], []
        for rep, transport in self.orbits:
            centralizer = frozenset(x for x in self.h if g.conj[x, rep] == rep)
            table = g.characters(centralizer)
            block = []
            for j, d in enumerate(table["dimensions"]):
                block.append(len(self.labels))
                self.labels.append((rep, j))
                self.dims.append(len(transport) * d)
            self.blocks.append((rep, transport, centralizer, table, block))
        self.rank = len(self.labels)
        self.dims = np.array(self.dims, dtype=np.int64)
        self.ch = np.zeros((g.order, g.order, self.rank), dtype=np.int64)
        for rep, transport, centralizer, table, block in self.blocks:
            for x, t in transport.items():
                for h0 in self.h:
                    if g.conj[h0, x] != x:
                        continue
                    h1 = int(g.conj[g.inv[t], h0])
                    for j, col in enumerate(block):
                        self.ch[h0, x, col] = table["chars"][j][h1]
        assert sum(int(d) ** 2 for d in self.dims) == g.order * len(self.h)

    @cached_property
    def fusion(self):
        g, p, r = self.g, self.g.p, self.rank
        n = np.zeros((r, r, r), dtype=np.int64)
        for rep, transport, centralizer, table, block in self.blocks:
            for h in centralizer:
                xs = [x for x in g.all if g.conj[h, x] == x]
                ys = [int(g.mul[g.inv[x], rep]) for x in xs]
                conv = self.ch[h, xs, :].T @ self.ch[h, ys, :] % p
                for j, k in enumerate(block):
                    n[:, :, k] += conv * table["chars"][j][int(g.inv[h])]
                    n[:, :, k] %= p
            invz = pow(len(centralizer), -1, p)
            for k in block:
                n[:, :, k] = n[:, :, k] * invz % p
        # Dimension bounds (< p) turn each residue into a certified integer.
        assert max(self.dims) < p
        assert np.all(n <= np.minimum(self.dims[:, None, None], self.dims[None, :, None]))
        assert np.array_equal(np.einsum("ijk,k->ij", n, self.dims),
                              self.dims[:, None] * self.dims[None, :])
        assert np.array_equal(n[0], np.eye(r, dtype=np.int64))
        assert np.array_equal(n[:, 0, :], np.eye(r, dtype=np.int64))
        self.dual = [int(np.flatnonzero(n[i, :, 0])[0]) for i in range(r)]
        for i in range(r):
            assert sum(n[i, :, 0]) == 1 and self.dual[self.dual[i]] == i
            for j in range(r):
                for k in range(r):
                    assert n[i, j, k] == n[k, self.dual[j], i] == n[self.dual[i], k, j]
        return n

    def restriction(self, target):
        g, p = self.g, self.g.p
        f = np.zeros((self.rank, target.rank), dtype=np.int64)
        for rep, transport, centralizer, table, block in target.blocks:
            for h in centralizer:
                for j, k in enumerate(block):
                    f[:, k] += self.ch[h, rep, :] * table["chars"][j][int(g.inv[h])]
                    f[:, k] %= p
            for k in block:
                f[:, k] = f[:, k] * pow(len(centralizer), -1, p) % p
        assert np.array_equal(f @ target.dims, self.dims)
        assert np.all(f.sum(axis=0) > 0)
        return f

    def data(self):
        n = self.fusion
        return {"labels": [list(x) for x in self.labels], "rank": self.rank,
                "dimensions": self.dims.tolist(), "dual": self.dual,
                "fusion": [[int(i), int(j), int(k), int(n[i, j, k])]
                           for i, j, k in zip(*np.nonzero(n))],
                "max_multiplicity": int(n.max())}


def check_condensation(c, m, f, full=False):
    n, q = c.fusion, m.fusion
    a = f[:, 0]
    assert a[0] == 1 and np.array_equal(a, a[c.dual])
    assert np.array_equal(f[0], np.eye(m.rank, dtype=np.int64)[0])
    assert np.array_equal(f @ f.T, np.einsum("k,jki->ij", a, n))
    assert np.array_equal(np.einsum("ia,jb,abc->ijc", f, f, q, optimize=True),
                          np.einsum("ijk,kc->ijc", n, f, optimize=True))
    assert np.array_equal(np.einsum("iv,vmr,kr->imk", f, q, f, optimize=True),
                          np.einsum("jm,ijk->imk", f, n, optimize=True))
    if full:
        for ring in (c, m):
            t = ring.fusion
            for i in range(ring.rank):
                for j in range(ring.rank):
                    assert np.array_equal(t[j] @ t[i], np.einsum("k,kab->ab", t[i, j], t))
    return {"a_unit": True, "a_dual": True, "F_unit": True,
            "F_hom": True, "F_mult": True, "F_module": True,
            "F_dominant": True, "full_associativity": full}


def save(name, data):
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--groups", nargs="+", default=["S3", "A4", "S4", "A5", "SL2_3"])
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    constructors = {"S3": lambda: permutation_group("S3", 3),
                    "A4": lambda: permutation_group("A4", 4, True),
                    "S4": lambda: permutation_group("S4", 4),
                    "A5": lambda: permutation_group("A5", 5, True),
                    "S5": lambda: permutation_group("S5", 5), "SL2_3": sl2_3}
    for name in args.groups:
        g = constructors[name]()
        print(name, "order", g.order, "splitting prime", g.p, flush=True)
        c = BundleRing(g, g.all)
        print("bulk", c.rank, "M", int(c.fusion.max()), flush=True)
        subgroups = g.subgroup_representatives()
        rows = []
        for no, h in enumerate(subgroups):
            m = BundleRing(g, h)
            f = c.restriction(m)
            checks = check_condensation(c, m, f, args.full)
            row = {"subgroup_index": no, "H": sorted(h), "H_order": len(h),
                   "algebra_dimension": g.order // len(h),
                   "a": f[:, 0].tolist(), "algebra_length": int(sum(f[:, 0])),
                   "rank_wall": m.rank, "M_wall": int(m.fusion.max()),
                   "M_bulk": int(c.fusion.max()), "checks": checks}
            row["violation"] = row["M_wall"] > row["algebra_length"] * row["M_bulk"]
            print("H", no, "order", len(h), "L", row["algebra_length"],
                  "rank", m.rank, "M", row["M_wall"], "KILL", row["violation"], flush=True)
            if row["algebra_length"] <= 2 or row["violation"]:
                save(f"{name}_H{no}_data.json", {"wall": m.data(), "F": f.tolist(), **row})
            rows.append(row)
            save(f"{name}_search.json", {"group": name, "order": g.order, "p": g.p,
                                        "M_bulk": int(c.fusion.max()), "subgroups": rows})
        tables = [{"subgroup": sorted(h), **{k: v for k, v in tab.items() if k != "chars"}}
                  for h, tab in g.character_cache.items()]
        save(f"{name}_bulk.json", {"group": name, "elements": g.elements,
                                   "multiplication": g.mul.tolist(), "unit": g.unit,
                                   "splitting_prime": g.p, "bulk": c.data(),
                                   "character_tables": tables})


if __name__ == "__main__":
    main()
