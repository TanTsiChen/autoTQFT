"""Receive the rank-26 research matrices through the generic exact kernels.

This is a claim-scoped qualification caller, not a live mathematical dependency.
It does not import or execute the original research's checker implementation.
It replays local density and joint Lie rank, not the whole register theorem.
"""
import argparse
import hashlib
import json
from pathlib import Path

from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.search.braid_capability import explore
from autotqft.verification.braid_capability import triple_from_fusion_data, verify
from autotqft.verification.joint_control import joint_lie_span


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--research-data', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    def read(name):
        return json.loads((args.research_data/name).read_bytes())
    inputs = ['rank26-universality-small-sectors-20261109.json',
              'rank26-fusion-readout-20261109.json',
              'rank26-uniform-qutrit-interaction-20261109.json',
              'rank26-category-data-20261108/bosonic-fusion-data.json']
    small, readout, joint, fusion = map(read, inputs)
    k = Cyclotomic(24)
    def scalar(raw):
        if k.decode(raw[1]):
            raise ValueError('selected replay requires base cyclotomic coordinates')
        return raw[0]
    sector = next(s for s in small['sectors'] if s['anyon'] == 5 and s['total'] == 22)
    ids, n = fusion['object_ids'], fusion['N']
    matrix_a = [[scalar(x) for x in row] for row in sector['A']]
    data = {'conductor': 24, 'labels': ids, 'anyon': 5, 'total': 22,
            'N': [[a,b,c,n[i][j][l]] for i,a in enumerate(ids) for j,b in enumerate(ids)
                  for l,c in enumerate(ids) if n[i][j][l]],
            'F': {'left_basis': sector['left_basis'], 'right_basis': sector['right_basis'],
                  'matrix': [[scalar(x) for x in row] for row in sector['F']]},
            'R': [{'outcome': e, 'matrix': [[matrix_a[i][i]]]} for i,(e,mu,nu) in enumerate(sector['left_basis'])],
            'gram': [[readout['physical_gram_diagonal'][i] if i==j else [] for j in range(3)] for i in range(3)]}
    if any(n[ids.index(5)][ids.index(5)][ids.index(e)] != 1 for e,_,_ in sector['left_basis']):
        raise ValueError('selected R extraction is qualified only for these multiplicity-one vertices')
    rep = triple_from_fusion_data(data)
    proposal = explore(rep)
    checked = verify(rep, proposal['certificate']).document
    if checked['status'] != 'proved' or checked['connected_closure'] != 'SU(3)':
        raise ValueError('local generic verification failed')
    (args.output/'local-certificate.json').write_text(json.dumps({'representation':rep,'certificate':proposal['certificate']},indent=2)+'\n')

    c = ids.index(22)
    coverage = {t:n[c][c][j] for j,t in enumerate(ids) if n[c][c][j]}
    records = joint['records']
    if [(r['total'],r['multiplicity']) for r in records] != list(coverage.items()):
        raise ValueError('pair-charge records do not exhaust c tensor c')
    local = []
    for i in range(3):
        for j in range(3):
            if i != j:
                local.append([[k.one if (x,y)==(i,j) else k.zero for y in range(3)] for x in range(3)])
    for i in (0,1):
        local.append([[k.one if x==y==i else -k.one if x==y==i+1 else k.zero for y in range(3)] for x in range(3)])
    seeds = []
    for side in (0,1):
        for g in local:
            blocks = []
            for r in records:
                m = r['multiplicity']
                basis = [(i,j,mu) for i in range(3) for j in range(3) for mu in range(m)]
                h = [[g[x[side]][y[side]] if x[1-side]==y[1-side] and x[2]==y[2] else k.zero
                      for y in basis] for x in basis]
                blocks.append(k.encode_matrix(h))
            seeds.append(blocks)
    interactions = [[[scalar(x) for x in row] for row in r['compressed_interaction']] for r in records]
    lie_data = {'conductor':24,'block_dimensions':[r['code_dimension'] for r in records],
                'seeds':seeds,'adjoint_actions':seeds+[interactions]}
    (args.output/'joint-input.json').write_text(json.dumps(lie_data,separators=(',',':'))+'\n')
    results = []
    for prime in (241,433):
        root = next(x for x in range(2,prime) if pow(x,24,prime)==1 and pow(x,12,prime)!=1 and pow(x,8,prime)!=1)
        result = joint_lie_span(lie_data,prime=prime,root=root,
            progress=lambda event:print(json.dumps(event),flush=True))
        if result['status'] != 'proved' or result['rank_lower_bound'] != 1689:
            raise ValueError('uniform joint rank did not reproduce')
        results.append(result)
    summary = {'local':checked,'pair_charge_coverage':coverage,'joint':results,
               'input_sha256':{name:hashlib.sha256((args.research_data/name).read_bytes()).hexdigest() for name in inputs},
               'scope':'generic-kernel reproduction of local density, c*c coverage and joint Lie span; not automatic acceptance of the full categorical register theorem'}
    (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({'local':checked['connected_closure'],'joint_ranks':[r['rank_lower_bound'] for r in results]}),flush=True)


if __name__=='__main__':
    main()
