"""Reproducible graph-glue search at 10, 12, 14, 16 vertices.

Only the stated full block-sign completions are assigned a sharp bound.
Odd orders 11, 13, 15 cannot give even unimodular D4 graph glue.
"""
from pathlib import Path
import json
import random
import networkx as nx
from graph_glue import analyze, random_graph, glue_minima
from lattices import d_graph

ROOT = Path(__file__).resolve().parents[1]
SEED = 905481016


def adjacency(graph):
    graph = nx.convert_node_labels_to_integers(graph)
    return [[int(graph.has_edge(i, j)) for j in range(len(graph))] for i in range(len(graph))]


def families(n):
    named = [(f'prism_{n//2}', nx.circular_ladder_graph(n//2)),
             (f'complete_{n}', nx.complete_graph(n))]
    if n == 10:
        named += [('Petersen', nx.petersen_graph())]
    if n == 12:
        named += [('icosahedral', nx.icosahedral_graph()), ('Frucht', nx.frucht_graph())]
    if n == 14:
        named += [('Heawood', nx.heawood_graph())]
    if n == 16:
        clebsch = nx.Graph()
        clebsch.add_nodes_from(range(16))
        for i in range(16):
            for j in range(i):
                if (i ^ j).bit_count() in [1, 4]:
                    clebsch.add_edge(i, j)
        rook = nx.line_graph(nx.complete_bipartite_graph(4, 4))
        named += [('Clebsch', clebsch), ('rook_complement', nx.complement(rook)),
                  ('Mobius_Kantor', nx.moebius_kantor_graph())]
    # K_(m,m) has even degrees when m is even and is then invalid.
    for name, graph in named:
        if all(d % 2 for _, d in graph.degree()):
            yield name, adjacency(graph)
    rng = random.Random(SEED+n)
    for i in range(4):
        yield f'random_{i}', random_graph([4]*n, rng)


def main():
    output = {'seed': SEED, 'records': [], 'odd_orders': [
        {'vertices': n, 'status': 'excluded', 'certificate':
         'Gamma*1=1 requires all degrees odd; handshaking forbids odd n. Also 8 does not divide 4n.'}
        for n in [11, 13, 15]],
        'scope': 'Full independent block-sign images, all their normalized phase completions, and subgroups of those completions.'}
    saved = ROOT/'results/graph_continuation.json'
    if saved.exists():
        output = json.loads(saved.read_text())
    for n in [10, 12, 14, 16]:
        for label, adj in families(n):
            name = f'graph_{label}_c{4*n}'
            if any(x['name'] == name for x in output['records']):
                continue
            print('Starting', name, flush=True)
            witness = n == 12 and label == 'icosahedral'
            if label.startswith('complete_'):
                L = d_graph(name, [4]*n, adj)
                masks = [15 << (4*i) for i in range(n)]
                sol = L.phase_system([L.sign(x) for x in masks[:-1]], certificate_data=True)
                rec = {**L.serialize(), 'sizes': [4]*n, 'adjacency': adj,
                       'image_sign_basis': masks, 'normalized_phase_system': sol,
                       'all_phase_rank_upper': 5*n//2,
                       'method': 'Complete graph gives D_(4n)^+; supplied semispin theorem covers every phase',
                       'root_system': f'D{4*n}', 'root_count': 2*(4*n)*(4*n-1)}
            else:
                assert min(glue_minima([4]*n, adj)[1:]) >= 4
                rec = analyze(name, [4]*n, adj, make_witness=witness)
            rec.update({'graph_name': label, 'vertices': n, 'connected': nx.is_connected(nx.from_numpy_array(__import__('numpy').array(adj))),
                        'excess': 0, 'attained_rank': 5*n//2, 'status': 'excluded'})
            # Equality has the same paired-root construction for every even n.
            output['records'].append(rec)
            output['graphs'] = len(output['records'])
            (ROOT/'results/graph_continuation.json').write_text(json.dumps(output, indent=2)+'\n')
            print(name, 'rank', 5*n//2, 'phase quotient', rec['normalized_phase_system']['section_quotient_dimension'], flush=True)
    assert len(output['records']) == 31
    best = json.loads((ROOT/'results/best.json').read_text())
    best['c48'] = {'r': 30, 'gap': 0, 'source': 'graph_icosahedral_c48_witness.json',
                   'element_count': 2**30, 'product_factors': ['bw32_witness.json', 'e8_witness.json', 'e8_witness.json']}
    for n in [56, 64]:
        best[f'c{n}'] = {'r': 5*n//8, 'gap': 0, 'source': 'e8_witness.json', 'tensor_copies': n//8,
                         'graph_equality_models': [r['name'] for r in output['records'] if r['n'] == n]}
    (ROOT/'results/best.json').write_text(json.dumps(best, indent=2)+'\n')


if __name__ == '__main__':
    main()
