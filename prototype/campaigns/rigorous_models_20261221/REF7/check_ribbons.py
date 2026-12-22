"""Audit the small braided table via ribbon trace and generated subrings."""
import json
import sys
from fractions import Fraction
from itertools import product
from pathlib import Path


def add(*args):
    out = {}
    for x in args:
        for k, v in x.items():
            out[k] = out.get(k, 0)+v
    return {k: v for k, v in out.items() if v}


def phase(k, c=1):
    return {k % 32: c*(-1 if (k//32) % 2 else 1)}


def mul(a, b):
    return add(*(phase(j+k, v*w) for j, v in a.items() for k, w in b.items()))


def read(entry):
    v = entry["coordinates"] if "coordinates" in entry else [entry["rat"]]
    return add(*(phase(i, Fraction(*t)) for i, t in enumerate(v) if t[0]))


ORDINARY = "../A/results/phys2_swap.spec.json"


def compare(src, odd):
    base = json.loads(Path(ORDINARY).read_text())
    for k in ("coefficient_field", "labels", "N"):
        assert base[k] == src[k]
    for a, b, c, m in src["N"]:
        assert ((a in odd) ^ (b in odd)) == (c in odd)
    for table, length, shift in [("F", 3, 32), ("R", 2, 16)]:
        assert base[table].keys() == src[table].keys()
        for label, value in base[table].items():
            degree = all(x in odd for x in label.split("|")[:length])
            expected = mul(read(value), phase(shift if degree else 0))
            assert read(src[table][label]) == expected
        print("checked graded change on", len(src[table]), table, "slots")


def check(path):
    src = json.loads(Path(path).read_text())
    assert src["coefficient_field"]["coeffs"] == [1]+[0]*31+[1]
    names = src["labels"]
    assert names == list("IJKL")+["Y"+str(i) for i in range(1, 8)]+list("DEPQ")
    one = phase(0)
    pairs = list(product(names, repeat=2))
    n = {p: set() for p in pairs}
    braiding = {}
    for a, b, c, m in src["N"]:
        assert m == 1 and c not in n[a, b]
        n[a, b].add(c)
        braiding[a, b, c] = (one if "I" in (a, b) else
                             read(src["R"]["|".join([a, b, c])]))
    d = {a: one if a in "IJKL" else phase(0, 2) if a.startswith("Y")
         else add(phase(8, 2), phase(-8, 2)) for a in names}
    for a, b in pairs:
        assert mul(d[a], d[b]) == add(*(d[c] for c in n[a, b]))
        assert ("I" in n[a, b]) == (a == b)
    t = {}
    for a in names:
        tr = add(*(mul(d[c], braiding[a, a, c]) for c in n[a, a]))
        t[a], = [k for k in range(64) if tr == mul(d[a], phase(k))]
    print("twists", t)
    assert add(*(mul(d[a], d[a]) for a in names)) == phase(0, 64)
    assert add(*(mul(mul(d[a], d[a]), phase(t[a])) for a in names)) == phase(8, 8)
    commutes = {}
    for a, b in pairs:
        commutes[a, b] = True
        for c in n[a, b]:
            dbl = mul(braiding[a, b, c], braiding[b, a, c])
            assert dbl == phase(t[c]-t[a]-t[b])
            commutes[a, b] &= dbl == one
    odd = [a for a in names if not commutes["K", a]]
    print("K odd", odd)
    if Path(path).resolve() != Path(ORDINARY).resolve():
        compare(src, set(odd))
    for g in "JKL":
        print(g, "fixes", [x for x in "DEPQ" if x in n[g, x]])
    # Generate the closure lattice by adjoining one simple at a time.
    queue = [frozenset({"I"})]
    for subset in queue:
        center = {a for a in subset if all(commutes[a, b] for b in subset)}
        print(len(subset), sorted(center))
        assert (len(subset) in [1, len(names)]) == (center == {"I"})
        for a in sorted(set(names)-subset):
            sub = subset | {a}
            while True:
                expand = sub.union(*(n[x, y] for x in sub for y in sub))
                if sub == expand:
                    break
                sub = expand
            if sub not in queue:
                queue.append(sub)
    assert len(queue) == 11


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv) > 1 else ORDINARY)
