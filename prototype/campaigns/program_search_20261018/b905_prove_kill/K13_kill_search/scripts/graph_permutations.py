"""Additional graph automorphisms outside the independent block-sign image."""
from pathlib import Path
import json
import networkx as nx
import numpy as np
import sympy as sp
from lattices import Lattice
from search_codes import FastLattice

ROOT = Path(__file__).resolve().parents[1]


def main():
    source = json.loads((ROOT/'results/graph_continuation.json').read_text())
    output = []
    for rec in source['records']:
        if rec['graph_name'] not in ['Petersen', 'icosahedral', 'Heawood', 'Clebsch', 'rook_complement', 'Mobius_Kantor']:
            continue
        adj = np.array(rec['adjacency'])
        graph = nx.from_numpy_array(adj)
        found = 0
        for perm in nx.algorithms.isomorphism.GraphMatcher(graph, graph).isomorphisms_iter():
            h = len(adj)
            if not all(perm[i] != i and perm[perm[i]] == i for i in range(h)):
                continue
            L = Lattice(rec['name'], sp.Matrix(rec['B']), sp.Rational(rec['scale']))
            orbits = [[i, perm[i]] for i in range(h) if i < perm[i]]
            masks = [(1 << L.n)-1]+[sum(15 << (4*j) for j in orbit) for orbit in orbits[:-1]]
            coordinate_perm = [4*perm[i//4]+i%4 for i in range(L.n)]
            P = L.permutation(coordinate_perm)
            assert P is not None
            matrices = [L.sign(x) for x in masks]+[P]
            screen = FastLattice(L).screen_matrices([np.array(M.tolist(), dtype=np.int64) for M in matrices])
            phases = L.phase_system(matrices[1:], certificate_data=True)
            assert screen['excluded']
            output.append({'lattice': rec['name'], 'n': L.n, 'graph_name': rec['graph_name'],
                           'block_permutation': [perm[i] for i in range(h)], 'orbits': orbits,
                           'sign_masks': masks, 'permutation_matrix': [[int(x) for x in row] for row in P.tolist()],
                           'full_phase_system': phases, **screen, 'status': 'excluded'})
            found += 1
            print(rec['graph_name'], found, 'r <=', screen['r_upper'], 'phase consistent', phases['consistent'], flush=True)
            if found == 2:
                break
        if not found:
            print(rec['graph_name'], 'no fixed-point-free involution in the complete graph automorphism enumeration', flush=True)
    (ROOT/'results/graph_permutations.json').write_text(json.dumps({'records': output, 'trials': len(output),
        'excluded': len(output), 'unresolved': 0, 'scope': 'Two deterministic fixed-point-free involutions per indicated graph, when present; signs constant on their orbits.'}, indent=2)+'\n')


if __name__ == '__main__':
    main()
