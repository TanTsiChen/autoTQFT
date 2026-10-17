"""Independent finite algebra utilities. No audited code is imported."""
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)

def save(name, data):
    (OUT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')

def basis(vectors):
    b = {}
    for v in vectors:
        while v:
            p = v.bit_length() - 1
            if p in b:
                v ^= b[p]
            else:
                b[p] = v
                break
    return tuple(b[p] for p in sorted(b, reverse=True))

def reduce(v, b):
    for w in b:
        v = min(v, v ^ w)
    return v

def span(b):
    s = [0]
    for v in b:
        s += [w ^ v for w in s]
    return s

def parity(x):
    return x.bit_count() & 1

def permute(x, p):
    out = 0
    while x:
        bit = x & -x
        out |= 1 << p[bit.bit_length()-1]
        x ^= bit
    return out

def compose(p, q):
    return tuple(q[i] for i in p)

def permutation_closure(gens, n):
    identity = tuple(range(n))
    seen = {identity}
    todo = [identity]
    for p in todo:
        for q in gens:
            r = compose(p, q)
            if r not in seen:
                seen.add(r)
                todo.append(r)
    return [identity] + sorted(seen - {identity})

def elementary_subgroups(group):
    """All actual elementary subgroups, BFS with canonical full element sets.

    Extending by every commuting involution is exhaustive by induction.
    The generating lists are retained solely to speed up module fixed spaces.
    """
    import numpy as np
    n = len(group)
    index = {p:i for i,p in enumerate(group)}
    invol = [i for i,p in enumerate(group) if compose(p,p) == group[0]]
    products = np.empty((len(invol), n), dtype=np.int32)
    for j, i in enumerate(invol):
        products[j] = [index[compose(group[i], p)] for p in group]
    invpos = {i:j for j,i in enumerate(invol)}
    commutes = {}
    for i in invol:
        commutes[i] = {k for k in invol if products[invpos[i],k] == products[invpos[k],i]}
    found = {frozenset([0]): ()}
    layers = [[frozenset([0])]]
    for layer in layers:
        new = []
        for e in layer:
            gs = found[e]
            candidates = set(invol)
            for g in gs:
                candidates &= commutes[g]
            candidates -= e
            while candidates:
                g = min(candidates)
                coset = {int(products[invpos[g],h]) for h in e}
                candidates -= coset
                f = e | coset
                if f not in found:
                    found[f] = gs + (g,)
                    new.append(f)
        if new:
            layers.append(new)
    return [(sorted(e), found[e]) for layer in layers for e in layer]

def orbits(generators, n):
    rest = set(range(n))
    ans = []
    while rest:
        orbit = {min(rest)}
        todo = list(orbit)
        for a in todo:
            for p in generators:
                if p[a] not in orbit:
                    orbit.add(p[a]); todo.append(p[a])
        rest -= orbit
        ans.append(sorted(orbit))
    return ans
