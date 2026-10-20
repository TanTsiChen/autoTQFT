"""Complete high-rank non-sign coverage, including all class-1 hyperplanes."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import kernel, lowbasis, pack, rank, same_space, words
from verify_round10_d9 import Replay
from verify_round11_d9_class58 import verify_normalizers

ROOT=Path(__file__).resolve().parents[1]


def move(word,rows):
    value=0
    for i,r in enumerate(rows):
        if word>>i&1:value^=r
    return value


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round11_d9_rank20.json','results/round9_d9_full_images.json',
           'results/round6_bw40_d9.json','results/round11_d9_rank22_verification.json',
           'results/round11_d9_filtration_verification.json','results/round11_d9_class58_verification.json',
           'results/round10_d9_verification.json']
    data,full,source,rank22,filtration,class58,old=[json.loads((ROOT/n).read_text()) for n in names]
    for artifact in (data,rank22,filtration,class58,old):
        for name,digest in artifact['source_sha256'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    parent=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(1,0))
    replay,matrix,word,actions=verify_normalizers(parent,data,source)
    fixed=kernel([pack(s[:,j])^(1<<j) for s in replay.matrices for j in range(40)],40)
    module=data['modules']['1'];same_space(fixed,module['fixed_torus_basis']);assert len(fixed)==5
    tensor_spaces=[]
    assert {r['fixed_vector'] for r in module['tensor_spaces']}==set(words(fixed))-{0}
    for rec in module['tensor_spaces']:
        u=rec['fixed_vector'];equations=[]
        for v in kernel([u],40):
            row=np.array([(v>>i)&1 for i in range(40)],dtype=np.int64)
            equations += [pack((s-replay.identity)@row) for s in replay.matrices]
        domain=kernel(equations,40);same_space(domain,rec['preimage_basis'])
        j=(u&-u).bit_length()-1
        dual=[pack((v&pack((s-replay.identity)[:,j])).bit_count()%2 for s in replay.matrices) for v in domain]
        same_space(dual,rec['dual_basis']);assert rank(dual)==len(domain)-5
        tensor_spaces.append(rec['dual_basis'])
    assert sorted(len(x) for x in tensor_spaces if x)==[7,8]
    assert all(rank(a+b)==len(a)+len(b) for a,b in combinations(tensor_spaces,2))
    candidates=set().union(*(set(words(x))-{0} for x in tensor_spaces));assert len(candidates)==382
    covered=set();phase_results=[]
    for rec in data['orbits']:
        i=rec['orbit_index'];rep=rec['representative'];basis=rec['image_word_basis']
        same_space(basis,kernel([rep],21));assert len(basis)==20 and basis[0]==1
        sub=Replay(rec['lift'],dict(phase_quotient_basis=[]))
        for w,s in zip(basis,sub.matrices):assert np.array_equal(word(w),s)
        actual=kernel([pack(s[:,j])^(1<<j) for s in sub.matrices for j in range(40)],40)
        same_space(actual,rec['lift']['fixed_torus_basis']);assert len(actual)==6
        assert len(rec['paths'])==rec['orbit_size']
        for target,path in rec['paths'].items():
            target=int(target);assert target in candidates and target not in covered
            moved=basis
            for g in path:moved=[move(v,actions[g]) for v in moved]
            same_space(moved,kernel([target],21));covered.add(target)
        name=f'results/round11_d9_rank20_verification_{i}.json';check=json.loads((ROOT/name).read_text());names.append(name)
        assert check['status']=='PASS_NO_ANOMALY_FREE_LIFT_WITH_REQUIRED_FULL_KERNEL'
        assert check['orbit_index']==i and check['orbit_size']==rec['orbit_size']
        for path,digest in check['source_sha256'].items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest
        phase_results.append(check)
    assert len(phase_results)==11 and covered==candidates
    # Verify the actual lattice-image inclusions (4,0), (19,0) <= (48,0).
    p48=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(48,0))
    r48=Replay(p48,dict(phase_quotient_basis=[]));original=[dict(sign_mask=(1<<40)-1,permutation=list(range(40)))]+p48['nonnegation_generators']
    sign_indices=[i for i,g in enumerate(original) if g['permutation']==list(range(40))]
    perm_indices=[i for i in range(23) if i not in sign_indices]
    pivots={}
    for i in sign_indices:
        value=original[i]['sign_mask'];coefficient=1<<i
        while value:
            bit=value&-value
            if bit not in pivots:pivots[bit]=(value,coefficient);break
            v,w=pivots[bit];value^=v;coefficient^=w
        assert value
    def word48(w):
        result=r48.identity.copy()
        for i in reversed(range(23)):
            if w>>i&1:result=r48.matrices[i]@result
        return result
    permutation_words=[sum(((w>>j)&1)<<i for j,i in enumerate(perm_indices)) for w in range(16)]
    a=sp.Matrix(source['neighbour_basis'])*sp.Matrix(source['frame_basis']).inv()
    q=np.array(a.inv().tolist(),dtype=np.int64);z=np.array((4*a).tolist(),dtype=np.int64)
    inclusions=[]
    for index in (4,19):
        parent_small=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(index,0))
        small=Replay(parent_small,dict(phase_quotient_basis=[]));image=[]
        for s in small.matrices:
            coefficient=None
            for w in permutation_words:
                numerator=q@s@word48(w)@z
                if np.any(numerator-np.diag(np.diag(numerator))):continue
                assert set(np.diag(numerator))<={-4,4}
                mask=pack(x<0 for x in np.diag(numerator));coefficient=w
                while mask:
                    bit=mask&-mask;assert bit in pivots
                    value,c=pivots[bit];mask^=value;coefficient^=c
                assert np.array_equal(s,word48(coefficient));break
            assert coefficient is not None;image.append(coefficient)
        assert rank(image)==len(small.matrices)
        inclusions.append(dict(class_index=index,section_index=0,image_words_in_48_0=image))
    large=[(r['class_index'],r['section_index']) for r in full['records'] if r['lattice_image_rank']>=21]
    assert large==[(0,0),(1,0),(4,0),(19,0),(48,0),(58,0)]
    assert rank22['status']=='PASS_ALL_D9_IMAGE_RANKS_AT_LEAST_22_EXCLUDED_AT_ACTION_RANK26'
    assert filtration['image_rank_range_closed']==[18,23]
    assert class58['hyperplanes_excluded']==2**21-1 and old['containing_images_excluded_at_rank26']==516
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform!='darwin':peak*=1024
    assert peak<3*1024**3
    out=dict(status='PASS_ALL_NON_SIGN_D9_IMAGES_OF_RANK_AT_LEAST_20_EXCLUDED_AT_ACTION_RANK26',
             class1_hyperplanes_covered=2**21-1,class1_hyperplanes_requiring_extra_checks=382,
             class1_candidate_orbits=11,class1_toral_quadratic_exclusions=120,
             class1_cubic_anomaly_exclusions=262,class4_and_class19_inclusions=inclusions,
             full_branch_closed=False,proper_subimage_enumeration_complete=False,
             remaining_pure_sign_image_ranks=list(range(7,22)),remaining_non_sign_image_ranks=list(range(7,20)),
             maximum_resident_set_bytes=peak,
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round11_d9_rank20_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],'MiB',round(peak/2**20,1),flush=True)


if __name__=='__main__':main()
