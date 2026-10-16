"""New electric searches at specified stabilizers; reuse completed bulk data.

Run with python inside <local-python-env>. Existing result files are not recomputed.
"""
from __future__ import annotations

import argparse
import itertools
import json

import numpy as np

from group_search import Group, BundleRing, OUT, check_condensation, permutation_group, save


def restore_bulk(g):
    path = OUT / f"{g.name}_bulk.json"
    if path.exists():
        data = json.loads(path.read_text())
        assert data["splitting_prime"] == g.p
        assert np.array_equal(data["multiplication"], g.mul)
        for tab in data["character_tables"]:
            table = {k: v for k, v in tab.items() if k != "subgroup"}
            table["chars"] = [
                {x: values[i] for i, cl in enumerate(table["classes"]) for x in cl}
                for values in table["values"]]
            g.character_cache[frozenset(tab["subgroup"])] = table
        c = BundleRing(g, g.all)
        assert c.labels == [tuple(x) for x in data["bulk"]["labels"]]
        n = np.zeros((c.rank,) * 3, dtype=np.int64)
        for i, j, k, value in data["bulk"]["fusion"]:
            n[i, j, k] = value
        c.__dict__["fusion"] = n
        c.dual = data["bulk"]["dual"]
        return c
    return BundleRing(g, g.all)


def save_bulk(g, c):
    if (OUT / f"{g.name}_bulk.json").exists():
        return
    tables = [{"subgroup": sorted(h), **{k: v for k, v in tab.items() if k != "chars"}}
              for h, tab in g.character_cache.items()]
    save(f"{g.name}_bulk.json", {"group": g.name, "elements": g.elements,
         "multiplication": g.mul.tolist(), "unit": g.unit, "splitting_prime": g.p,
         "bulk": c.data(), "character_tables": tables})


def psl2(q):
    assert q > 3
    def canonical(g):
        return min(g, tuple(-x % q for x in g))
    elems = sorted({canonical((a, b, c, d))
                    for a, b, c, d in itertools.product(range(q), repeat=4)
                    if (a * d - b * c) % q == 1})
    def mul(g, h):
        a, b, c, d = g
        e, f, j, k = h
        return canonical(((a * e + b * j) % q, (a * f + b * k) % q,
                          (c * e + d * j) % q, (c * f + d * k) % q))
    g = Group(f"PSL2_{q}", elems, mul)
    h = frozenset(i for i, x in enumerate(elems) if x[2] == 0)
    assert len(h) * (q + 1) == g.order
    return g, h


def agl1(q):
    elems = list(itertools.product(range(1, q), range(q)))
    g = Group(f"AGL1_{q}", elems,
              lambda x, y: (x[0] * y[0] % q, (x[0] * y[1] + x[1]) % q))
    return g, frozenset(i for i, x in enumerate(elems) if x[1] == 0)


def construct(name):
    if name.startswith("PSL2_"):
        return psl2(int(name.split("_")[1]))
    if name.startswith("AGL1_"):
        return agl1(int(name.split("_")[1]))
    n = int(name[1:])
    g = permutation_group(name, n, even=name.startswith("A"))
    return g, frozenset(i for i, x in enumerate(g.elements) if x[0] == 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--groups", nargs="+", default=["S5", "PSL2_7", "A6", "AGL1_7"])
    ap.add_argument("--full", action="store_true")
    args = ap.parse_args()
    for name in args.groups:
        path = OUT / f"{name}_point_stabilizer.json"
        if path.exists():
            print(name, "already saved; skipped", flush=True)
            continue
        g, h = construct(name)
        print(name, "order", g.order, "H", len(h), "prime", g.p, flush=True)
        c = restore_bulk(g)
        print("bulk", c.rank, "M", int(c.fusion.max()), flush=True)
        m = BundleRing(g, h)
        print("wall", m.rank, "M", int(m.fusion.max()), flush=True)
        f = c.restriction(m)
        checks = check_condensation(c, m, f, full=args.full)
        a = f[:, 0]
        assert sum(a) == 2
        row = {"group": name, "group_order": g.order, "H": sorted(h), "H_order": len(h),
               "algebra_dimension": g.order // len(h), "algebra_length": int(sum(a)),
               "a": a.tolist(), "M_bulk": int(c.fusion.max()), "M_wall": int(m.fusion.max()),
               "wall": m.data(), "F": f.tolist(), "checks": checks}
        row["violation"] = row["M_wall"] > row["algebra_length"] * row["M_bulk"]
        save(path.name, row)
        save_bulk(g, c)
        print(name, "L", row["algebra_length"], "M bulk/wall", row["M_bulk"],
              row["M_wall"], "VIOLATION", row["violation"], flush=True)


if __name__ == "__main__":
    main()
