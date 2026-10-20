"""Hereditary fixed-torus bounds inside containing image (48,0).

Retains the entire augmentation filtration and every nonzero second tensor.
The remaining codimension-five candidates are actual images, not samples.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import numpy as np

from algebra import affine_solve, bits, echelon, nullspace, pack, parity, rank, reduce
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round11_d9_image import binary_lift, word_generators


def complement(small,large):
    base=echelon(small);result=[]
    for v in large:
        if reduce(v,base):result.append(v);base=echelon(base+[v])
    return result


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round9_d9_full_images.json','results/round11_d9_hyperplane_kernels.json',
           'results/round6_bw40_d9.json']
    allr,hyp,_=[json.loads((ROOT/n).read_text()) for n in names]
    parent=next(r for r in allr['records'] if (r['class_index'],r['section_index'])==(48,0))
    e=Engine();ms=[-e.identity]+[e.matrix(g) for g in parent['nonnegation_generators']]
    aa=[(s-e.identity)%2 for s in ms]
    filtration=[[]]
    for _ in range(4):
        perp=np.array([bits(x,40) for x in nullspace(filtration[-1],40)],dtype=np.int64).reshape(-1,40)
        filtration.append(nullspace([pack(row) for s in aa for row in perp@s.T],40))
    assert list(map(len,filtration))==[0,2,24,39,40]
    fixed=echelon(filtration[1]);top=complement(filtration[2],filtration[3])
    vectors=np.array([bits(v,40) for v in top]);tensors=[[0]*23 for _ in top]
    pairs=list(combinations(range(23),2))
    for i,j in pairs:
        values=vectors@aa[i]@aa[j]%2
        for n,row in enumerate(values):
            word=pack(row)
            for k in reversed(range(2)):
                f=fixed[k]
                if word>>(f.bit_length()-1)&1:
                    word^=f;tensors[n][i]^=1<<(23*k+j);tensors[n][j]^=1<<(23*k+i)
            assert not word
    third_vector=complement(filtration[3],[1<<i for i in range(40)])[0]
    v=np.array(bits(third_vector,40));third_columns=[]
    for j,k in pairs:
        values=np.array([v@aa[i]@aa[j]@aa[k]%2 for i in range(23)])
        for f in fixed:third_columns.append(pack(values[:,f.bit_length()-1]))
    third_support=echelon(third_columns)
    assert len(third_support)==14
    counts=Counter();matrix=[0]*23;previous=0;minimal=[]
    for number in range(1,1<<15):
        word=number^(number>>1);changed=(word^previous).bit_length()-1;previous=word
        matrix=[x^y for x,y in zip(matrix,tensors[changed])]
        r=rank(matrix);counts[r]+=1
        if r==4:
            support=echelon([pack((row>>k)&1 for row in matrix) for k in range(46)])
            minimal.append(dict(top_coordinate=word,support=support))
    assert min(counts)==4 and counts[4]==len(minimal)==35
    assert min(rank(x['support']+y['support']) for x,y in combinations(minimal,2))==7
    u1,u2=[r['dual_basis'] for r in hyp['rank_one_tensor_spaces'][:2]]
    assert (len(u1),len(u2))==(8,14) and rank(u1+u2)==22
    candidates=[]
    for number,rec in enumerate(minimal):
        support=rec['support'];assert rank(support+u2)==14
        radical=nullspace(support,23)
        top_vector=0
        for i,v in enumerate(top):
            if rec['top_coordinate']>>i&1:top_vector^=v
        changes=[]
        for word in radical:
            v=np.array(bits(top_vector,40))
            for i,s in enumerate(ms):
                if word>>i&1:v=v@s%2
            changes.append(pack(v)^top_vector)
        assert all(reduce(x,fixed)==0 for x in changes)
        tau=[pack((x>>(f.bit_length()-1))&1 for x in changes) for f in fixed]
        restricted=[echelon([pack(parity(u&b) for b in radical) for u in us]) for us in (u1,u2)]
        assert list(map(len,restricted))==[8,10]
        assert rank(restricted[0]+restricted[1])==18
        assert reduce(tau[0],restricted[0]) and not reduce(tau[1],restricted[1])
        us=u1+u2
        eq=[(pack(parity(u&b) for u in us),(tau[0]>>i)&1) for i,b in enumerate(radical)]
        sol=affine_solve(eq,len(us));assert sol['consistent']
        phi=0
        for i,u in enumerate(us):
            if i>=len(u1) and sol['particular']>>i&1:phi^=u
        assert rank(support+[phi])==5 and rank(u2+[phi])==14
        basis=nullspace(support+[phi],23)
        lift=binary_lift(e,word_generators(parent,basis))
        assert lift['consistent'] and len(lift['fixed_torus_basis'])==8
        prep=e.prepare(lift)
        mixed=affine_solve(prep['equations'],len(prep['quotient']),certificate=True)
        candidate=dict(candidate_index=number,top_coordinate=rec['top_coordinate'],support=support,
                       top_vector=top_vector,radical_basis=radical,derivative_coordinates=tau,
                       added_dual_vector=phi,image_word_basis=basis,lift=lift,
                       effective_phase_basis=[str(v) for v in prep['quotient']],
                       discarded_phase_basis=[str(v) for v in prep['discarded']],
                       mixed_consistent=mixed['consistent'],
                       projected_polar_obstructions=prep['polar_nonzero'])
        if not mixed['consistent']:
            candidate['mixed_contradiction']=[dict(origin=prep['origins'][i],
                 coefficient=str(prep['equations'][i][0]),rhs=prep['equations'][i][1])
                 for i in mixed['contradiction_rows']]
        else:
            candidate['mixed_solution']=mixed
        candidates.append(candidate)
        print('codimension-five candidate',number+1,'phases',len(prep['quotient']),
              'mixed',mixed['consistent'],'polars',len(prep['polar_nonzero']),flush=True)
    out=dict(status='FILTRATION_AND_CODIMENSION_FIVE_CANDIDATES',class_index=48,section_index=0,
             augmentation_filtration=filtration,fixed_basis=fixed,second_layer_complement=top,
             second_tensor_basis=tensors,second_tensor_rank_histogram={str(k):v for k,v in sorted(counts.items())},
             third_layer_complement=third_vector,third_tensor_support=third_support,
             rank_four_tensor_supports=minimal,codimension_five_candidates=candidates,
             codimensions_at_most_four_total_rank_upper=25,
             codimension_five_candidates_all_excluded=all(not r['mixed_consistent'] or r['projected_polar_obstructions'] for r in candidates),
             full_branch_closed=False,maximum_resident_set_bytes=peak_bytes(),
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round11_d9_filtration.json').write_text(json.dumps(out,indent=2)+'\n')
    assert peak_bytes()<3*1024**3
    print(out['status'],'MiB',round(peak_bytes()/2**20,1),flush=True)


if __name__=='__main__':main()
