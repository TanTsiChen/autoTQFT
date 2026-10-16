"""Build the family corpus and the electric/magnetic and wall checks."""
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path
import hashlib
import json
import sys

from exact_groups import (family_corpus, double_data, symmetric, dihedral,
                          dicyclic, sl2, affine, wall_data)

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results'
OUT.mkdir(exist_ok=True)


def save(name, data):
    target = OUT / name
    tmp = target.with_suffix(target.suffix + '.tmp')
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')
    tmp.replace(target)


def input_manifest():
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((ROOT/'inputs').rglob('*')) if p.is_file()}


def groups():
    save('input_hashes_before.json', input_manifest())
    data = []
    with (OUT/'group_progress.jsonl').open('w') as stream:
        for g, family in family_corpus():
            if g.n <= 60:
                g.check_associativity()
            row = double_data(g)
            row['family'] = family
            row['table_associativity'] = ('all_triples' if g.n <= 60
                                          else 'known_group_constructor')
            data.append(row)
            stream.write(json.dumps(row, sort_keys=True)+'\n')
            stream.flush()
            if len(data) % 25 == 0 or family in ['matrix','symmetric']:
                print(len(data), g.name, g.n, row['rank_double'], flush=True)
    save('group_corpus.json', {'coverage': 'Families with repeated isomorphism types; NOT all groups <=60',
                              'families': dict(Counter(r['family'] for r in data)),
                              'presentations': len(data), 'records': data})
    return data


def operations():
    chosen = [symmetric(3), symmetric(4), symmetric(4, True), symmetric(5, True),
              sl2(3), dihedral(4), dihedral(6), dihedral(20), dicyclic(2),
              affine(5), affine(7), affine(8)]
    rows, walls = [], []
    for g in chosen:
        subs = g.subgroups()
        normals = [h for h in subs if g.is_normal(h)]
        for h in subs:
            walls.append(wall_data(g, h))
            for n in normals:
                intersection = h & n
                hn = {int(g.T[x,y]) for x in h for y in n}
                assert len(hn)*len(intersection) == len(h)*len(n)
                e_then_m = (g.n // len(h))*len(intersection)
                m_then_e = len(n)*(g.n // len(hn))
                assert e_then_m == m_then_e
                child_order = len(h) // len(intersection)
                assert g.n*g.n == e_then_m**2 * child_order**2
                rows.append({'G':g.name, 'H_elements':sorted(h), 'N_elements':sorted(n),
                             'H_order':len(h), 'N_order':len(n),
                             'intersection_order':len(intersection), 'HN_order':len(hn),
                             'child_group_order':child_order, 'total_algebra_dimension':e_then_m})
        print('operations',g.name,'subgroups',len(subs),'normals',len(normals),flush=True)
    # Doubly transitive permutation actions: no inference from permutation rank.
    for n in [3,4,5,6]:
        g = symmetric(n)
        h = [i for i,p in enumerate(g.elements) if p[-1] == n-1]
        w = wall_data(g,h)
        w['action'] = 'natural doubly transitive action on '+str(n)+' points'
        walls.append(w)
        if n == 6:
            def cycle_type(p):
                left, sizes = set(range(n)), []
                while left:
                    x = min(left)
                    orbit = set()
                    while x not in orbit:
                        orbit.add(x)
                        x = p[x]
                    left -= orbit
                    sizes.append(len(orbit))
                return sorted(sizes)
            six = [i for i,p in enumerate(g.elements) if cycle_type(p) == [6]]
            target = list(range(6))
            cycle = [0,1,2,3,5]
            for a,b in zip(cycle,cycle[1:]+cycle[:1]):
                target[a] = b
            y = g.index[tuple(target)]
            count = sum(int(g.T[g.inv[x],y]) in six for x in six)
            assert count == 40
            assert len(g.centralizer(six[0], h)) == len(g.centralizer(y,h)) == 1
            save('s6_wall_control.json', {'six_cycle_count':len(six), 'coefficient':count,
                 'stabilizer_orders':[1,1], 'M_bulk_13':'from input refutation, not recomputed here'})
    save('sequential_condensations.json', rows)
    save('wall_corpus.json', walls)


if __name__ == '__main__':
    if len(sys.argv) == 1 or sys.argv[1] == 'groups':
        groups()
    if len(sys.argv) == 1 or sys.argv[1] == 'operations':
        operations()
