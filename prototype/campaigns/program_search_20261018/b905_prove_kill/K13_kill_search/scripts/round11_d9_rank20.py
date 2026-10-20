"""Hyperplane reductions for the last large non-sign containing images."""
from collections import deque
from pathlib import Path
import hashlib
import json
import os

import numpy as np

from algebra import affine_solve, bits, echelon, nullspace, pack, parity, rank, span
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import binary_lift, word_generators
from round11_d9_normalizer import Normalizer, transvection_normalizer_permutations


def tensors(engine,parent):
    matrices=[-engine.identity]+[engine.matrix(g) for g in parent['nonnegation_generators']]
    fixed=nullspace([pack(s[:,j])^(1<<j) for s in matrices for j in range(40)],40)
    records=[]
    for u in span(fixed)[1:]:
        up=np.array([bits(x,40) for x in nullspace([u],40)],dtype=np.int64)
        domain=nullspace([pack(row) for s in matrices for row in up@(s-engine.identity).T],40)
        j=(u&-u).bit_length()-1
        dual=echelon([pack(parity(pack((s-engine.identity)[:,j])&v) for s in matrices) for v in domain])
        assert len(dual)==len(domain)-len(fixed)
        records.append(dict(fixed_vector=u,preimage_basis=domain,dual_basis=dual))
    return dict(fixed_torus_basis=fixed,tensor_spaces=records)


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round9_d9_full_images.json','results/round8_d9_frame.json','results/round6_bw40_d9.json']
    full,frame,_=[json.loads((ROOT/n).read_text()) for n in names]
    engine=Engine();parents={i:next(r for r in full['records'] if (r['class_index'],r['section_index'])==(i,0)) for i in (1,58)}
    module={i:tensors(engine,p) for i,p in parents.items()}
    for i,data in module.items():
        spaces=[r['dual_basis'] for r in data['tensor_spaces']]
        assert all(rank(a+b)==len(a)+len(b) for j,a in enumerate(spaces) for b in spaces[:j])
        data['all_nonzero_tensor_spaces_pairwise_disjoint']=True
        print('class',i,'fixed',len(data['fixed_torus_basis']),'nonzero tensor dimensions',[len(s) for s in spaces if s],flush=True)
    assert len(module[1]['fixed_torus_basis'])==5
    candidate_functionals=set()
    for r in module[1]['tensor_spaces']:candidate_functionals.update(span(r['dual_basis'])[1:])
    assert len(candidate_functionals)==382
    n=Normalizer(engine,parents[1])
    normalizers=[n.lift(p) for p in transvection_normalizer_permutations(frame,parents[1])]
    def dual_move(phi,action):
        solution=affine_solve([(row,(phi>>i)&1) for i,row in enumerate(action)],21)
        assert solution['consistent'] and not solution['kernel']
        return solution['particular']
    remaining=set(candidate_functionals);orbits=[]
    while remaining:
        representative=min(remaining);queue=deque([representative]);paths={representative:[]}
        while queue:
            phi=queue.popleft()
            for i,g in enumerate(normalizers):
                target=dual_move(phi,g['image_action']);assert target in candidate_functionals
                if target not in paths:paths[target]=paths[phi]+[i];queue.append(target)
        remaining.difference_update(paths)
        basis=nullspace([representative],21);assert basis[0]==1
        lift=binary_lift(engine,word_generators(parents[1],basis));assert lift['consistent']
        prep=engine.prepare(lift);mixed=affine_solve(prep['equations'],len(prep['quotient']),certificate=True)
        out=dict(orbit_index=len(orbits),representative=representative,orbit_size=len(paths),
                 paths={str(k):v for k,v in sorted(paths.items())},image_word_basis=basis,lift=lift,
                 effective_phase_basis=[str(v) for v in prep['quotient']],
                 discarded_phase_basis=[str(v) for v in prep['discarded']],
                 projected_polar_obstructions=prep['polar_nonzero'],mixed_consistent=mixed['consistent'])
        if mixed['consistent']:out['mixed_solution']=mixed
        else:out['mixed_contradiction']=[dict(origin=prep['origins'][i],coefficient=str(prep['equations'][i][0]),rhs=prep['equations'][i][1]) for i in mixed['contradiction_rows']]
        orbits.append(out)
        print('hyperplane orbit',len(orbits),'size',len(paths),'phases',len(prep['quotient']),
              'mixed',mixed['consistent'],'polars',len(prep['polar_nonzero']),flush=True)
    out=dict(status='RANK20_NON_SIGN_HYPERPLANE_REDUCTION',modules={str(k):v for k,v in module.items()},
             normalizers=normalizers,candidate_hyperplanes=382,orbits=orbits,
             full_branch_closed=False,maximum_resident_set_bytes=peak_bytes(),
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round11_d9_rank20.json').write_text(json.dumps(out,indent=2)+'\n')
    assert peak_bytes()<3*1024**3
    print(out['status'],'orbits',len(orbits),flush=True)


if __name__=='__main__':main()
