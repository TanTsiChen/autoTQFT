"""Independent hereditary coverage, conjugacy, phase, and cubic-proof replay."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import resource
import subprocess
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import check_affine, kernel, lowbasis, pack, rank, same_space, words
from verify_round10_d9 import Replay, check_cnf, vector

ROOT=Path(__file__).resolve().parents[1]


def act(x,rows):
    value=0
    while x:
        bit=x&-x;value^=rows[bit.bit_length()-1];x^=bit
    return value


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round11_d9_filtration.json','results/round11_d9_candidate_orbit.json',
           'results/round11_d9_candidate_anomaly.json','results/round11_d9_hyperplane_kernels.json',
           'results/round9_d9_full_images.json','results/round6_bw40_d9.json']
    data,orbit,anomaly,hyp,full,source=[json.loads((ROOT/n).read_text()) for n in names]
    for artifact in (data,orbit,anomaly,hyp):
        for name,digest in artifact['source_sha256'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    parent=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(48,0))
    parent_replay=Replay(parent,dict(phase_quotient_basis=[]))
    matrices=parent_replay.matrices;identity=parent_replay.identity
    delta=[[pack(row) for row in (s-identity)%2] for s in matrices]
    filtration=[[]]
    for _ in range(4):
        annihilator=kernel(filtration[-1],40)
        equations=[pack((row&v).bit_count()%2 for row in d) for d in delta for v in annihilator]
        filtration.append(kernel(equations,40))
    assert list(map(len,filtration))==[0,2,24,39,40]
    for actual,saved in zip(filtration,data['augmentation_filtration']):same_space(actual,saved)
    fixed=data['fixed_basis'];same_space(fixed,filtration[1])
    assert len(fixed)==2 and fixed[0]==2 and fixed[1]==131624
    top=data['second_layer_complement']
    assert rank(filtration[2]+top)==39 and len(top)==15
    same_space(filtration[2]+top,filtration[3])
    tensors=[[0]*23 for _ in top]
    for n,v in enumerate(top):
        for i,j in combinations(range(23),2):
            value=act(act(v,delta[i]),delta[j]);assert value in words(fixed)
            for k,f in enumerate(fixed):
                if value>>(f.bit_length()-1)&1:
                    tensors[n][i]^=1<<(23*k+j);tensors[n][j]^=1<<(23*k+i)
    assert tensors==data['second_tensor_basis']
    histogram=Counter();minimal={}
    # Binary counter with independent direct summation (producer uses Gray code).
    for word in range(1,1<<15):
        tensor=[0]*23
        for i,g in enumerate(tensors):
            if word>>i&1:tensor=[a^b for a,b in zip(tensor,g)]
        dimension=rank(tensor);histogram[dimension]+=1
        if dimension==4:
            minimal[word]=lowbasis([pack((r>>k)&1 for r in tensor) for k in range(46)])
    assert {str(k):v for k,v in sorted(histogram.items())}==data['second_tensor_rank_histogram']
    assert min(histogram)==4 and len(minimal)==35
    assert {r['top_coordinate'] for r in data['rank_four_tensor_supports']}==set(minimal)
    for r in data['rank_four_tensor_supports']:same_space(minimal[r['top_coordinate']],r['support'])
    assert min(rank(a+b) for a,b in combinations(minimal.values(),2))==7
    v=data['third_layer_complement'];assert rank(filtration[3]+[v])==40
    third=[]
    for j,k in combinations(range(23),2):
        values=[act(act(act(v,delta[i]),delta[j]),delta[k]) for i in range(23)]
        assert all(x in words(fixed) for x in values)
        third += [pack((x>>(f.bit_length()-1))&1 for x in values) for f in fixed]
    same_space(third,data['third_tensor_support']);assert rank(third)==14
    u1,u2=[r['dual_basis'] for r in hyp['rank_one_tensor_spaces'][:2]]
    assert len(u1)==8 and len(u2)==14 and rank(u1+u2)==22
    # These two tensor components exhaust T2/F, not merely a subspace of it.
    assert 2+len(u1)+len(u2)==len(filtration[2])
    candidates=data['codimension_five_candidates'];assert len(candidates)==35
    assert {r['top_coordinate'] for r in candidates}==set(minimal)
    def matrix_word(word):
        result=identity.copy()
        for i in reversed(range(23)):
            if word>>i&1:result=matrices[i] @ result
        return result
    for index,candidate in enumerate(candidates):
        assert candidate['candidate_index']==index
        support=minimal[candidate['top_coordinate']]
        same_space(support,candidate['support']);assert rank(support+u2)==14
        radical=kernel(support,23);same_space(radical,candidate['radical_basis'])
        top_vector=act(candidate['top_coordinate'],top)
        assert top_vector==candidate['top_vector']
        # Use the saved radical basis only to compare coordinate vectors.
        rb=candidate['radical_basis'];changes=[]
        for word in rb:
            row=np.array(vector(top_vector),dtype=np.int64) @ matrix_word(word)
            value=pack(row)^top_vector;assert value in words(fixed);changes.append(value)
        tau=[pack((x>>(f.bit_length()-1))&1 for x in changes) for f in fixed]
        assert tau==candidate['derivative_coordinates']
        restricted=[lowbasis([pack((u&b).bit_count()%2 for b in rb) for u in us]) for us in (u1,u2)]
        assert [len(s) for s in restricted]==[8,10]
        assert rank(restricted[0]+restricted[1])==18
        assert rank(restricted[0]+[tau[0]])==9 and rank(restricted[1]+[tau[1]])==10
        phi=candidate['added_dual_vector']
        assert rank(u2+[phi])==14 and rank(support+[phi])==5
        phi_restricted=pack((phi&b).bit_count()%2 for b in rb)
        assert rank(restricted[0]+[tau[0]^phi_restricted])==8
        basis=candidate['image_word_basis'];same_space(basis,kernel(support+[phi],23))
        assert len(basis)==18 and basis[0]==1
        replay=Replay(candidate['lift'],dict(phase_quotient_basis=[]))
        for word,s in zip(basis,replay.matrices):assert np.array_equal(matrix_word(word),s)
        actual_fixed=kernel([pack(s[:,j])^(1<<j) for s in replay.matrices for j in range(40)],40)
        same_space(actual_fixed,candidate['lift']['fixed_torus_basis']);assert len(actual_fixed)==8
    print('filtration and all 35 codimension-five candidates verified',flush=True)
    # Actual integral conjugators, not quotient normalizer names alone.
    source_basis=sp.Matrix(source['neighbour_basis']);frame_basis=sp.Matrix(source['frame_basis'])
    transform=source_basis*frame_basis.inv();z=np.array((4*transform).tolist(),dtype=np.int64)
    qi=np.array(transform.inv().tolist(),dtype=np.int64)
    actions=[]
    for rec in orbit['normalizers']:
        g=rec['isometry'];signed=z.copy()
        for i in range(40):
            if g['sign_mask']>>i&1:signed[:,i]*=-1
        numerator=signed @ qi[g['permutation']];assert not np.any(numerator%4)
        matrix=numerator//4
        assert np.array_equal(matrix @ parent_replay.gram @ matrix.T,parent_replay.gram)
        inv=sp.Matrix(matrix).inv();assert all(x.q==1 for x in inv)
        inv=np.array(inv.tolist(),dtype=np.int64)
        action=rec['image_action'];assert len(action)==rank(action)==23
        for s,word in zip(matrices,action):assert np.array_equal(inv @ s@matrix,matrix_word(word))
        actions.append(action)
    for i,j,k in orbit['transitions']:
        moved=[act(v,actions[j]) for v in candidates[i]['image_word_basis']]
        same_space(moved,candidates[k]['image_word_basis'])
    assert len(orbit['paths_from_candidate_zero'])==35
    for target,path in orbit['paths_from_candidate_zero'].items():
        moved=candidates[0]['image_word_basis']
        for j in path:moved=[act(v,actions[j]) for v in moved]
        same_space(moved,candidates[int(target)]['image_word_basis'])
    print('35 actual-image conjugacies verified',flush=True)
    c=candidates[0];rec=c['lift'];discarded=list(map(int,c['discarded_phase_basis']))
    quotient=list(map(int,c['effective_phase_basis']))
    replay=Replay(rec,dict(phase_quotient_basis=[str(x) for x in discarded+quotient]))
    equations=[]
    for i,s in enumerate(replay.matrices[1:]):
        square=replay.correction(s,s)
        equations += [((pack(row)^(1<<k))<<(40*i),int(square[k])) for k,row in enumerate(s)]
        for j,t in enumerate(replay.matrices[1:i+1]):
            rhs=replay.correction(s,t)^replay.correction(t,s)
            equations += [(((pack(t[k])^(1<<k))<<(40*i))^((pack(s[k])^(1<<k))<<(40*j)),int(rhs[k])) for k in range(40)]
    homogeneous=list(map(int,rec['homogeneous_basis']))
    check_affine(equations,40*17,int(rec['particular']),homogeneous)
    translations=[char<<(40*i) for i in range(17) for char in replay.characters]
    conjugations=[sum(pack(s[:,j]+identity[:,j])<<(40*i) for i,s in enumerate(replay.matrices[1:])) for j in range(40)]
    same_space(discarded,translations+conjugations)
    assert rank(discarded+quotient)==len(discarded)+len(quotient)
    same_space(discarded+quotient,homogeneous)
    gram=replay.fixed @ replay.gram @ replay.fixed.T
    assert not np.any(gram%2) and not np.any(np.diag(gram)%4)
    mixed_words=[sum(1<<i for i in inds) for d in (1,2) for inds in combinations(range(18),d)]
    mixed_equations=[]
    for word in mixed_words:
        s,t=replay.word(word);num=replay.fixed @ (identity+s);assert not np.any(num%2)
        w=num//2;gram=w @ replay.gram @ w.T;assert not np.any(gram%2)
        constant=(np.diag(gram)//2+replay.correction(s,w)+w @ t[0])%2
        coefficients=w @ t[1:].T%2
        assert not np.any(coefficients[:,:len(discarded)])
        mixed_equations += [(pack(row[len(discarded):]),int(rhs)) for row,rhs in zip(coefficients,constant)]
    solution=c['mixed_solution']
    check_affine(mixed_equations,len(quotient),solution['particular'],solution['kernel'])
    restricted=anomaly['restricted_lift']
    assert int(restricted['particular'])==int(rec['particular'])^act(solution['particular'],quotient)
    reduced_quotient=[act(v,quotient) for v in solution['kernel']]
    assert list(map(int,anomaly['phase_quotient_basis']))==reduced_quotient
    same_space(list(map(int,restricted['homogeneous_basis'])),discarded+reduced_quotient)
    independent=Replay(restricted,dict(phase_quotient_basis=anomaly['phase_quotient_basis']))
    # A different arithmetic method checks the complete mixed radical assertion.
    for index,word in enumerate(mixed_words):
        _,t=independent.word(word);phase=pack(t[0]);changes=[pack(row) for row in t[1:]]
        samples=[phase]+[phase^v for v in changes]
        baseline=independent.values(word,samples)
        for character in independent.characters:
            assert np.array_equal(independent.values(word,[p^character for p in samples]),baseline)
        assert np.all(independent.values(word,[phase^a^b for a,b in combinations(independent.characters,2)])==baseline[0])
        if (index+1)%60==0:print('independent mixed image words',index+1,'verified',flush=True)
    polynomials=[]
    for index,record_index in enumerate(anomaly['selected_polynomial_record_indices']):
        record=anomaly['records'][record_index]
        polynomial,_,_=independent.polynomial(record['image_word'])
        assert polynomial==int(record['polynomial']);polynomials.append(polynomial)
        if (index+1)%30==0:print('independent phase polynomials',index+1,'verified',flush=True)
    cnf=ROOT/'results/round11_d9_candidate_anomaly.cnf';proof=cnf.with_suffix('.rup')
    check_cnf(cnf,len(reduced_quotient),polynomials)
    checked=subprocess.run([str(ROOT/'results/round10_check_rup'),str(cnf),str(proof)],
                           capture_output=True,text=True,check=True)
    proof_result=json.loads(checked.stdout)
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    child_peak=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss
    if sys.platform!='darwin':peak*=1024;child_peak*=1024
    assert max(peak,child_peak)<3*1024**3
    paths=[ROOT/n for n in names]+[cnf,proof,ROOT/'scripts/check_rup.cpp']
    out=dict(status='PASS_ALL_SUBIMAGES_OF_48_0_OF_RANK_AT_LEAST_18_HAVE_ACTION_RANK_AT_MOST25',
             parent_class_index=48,parent_section_index=0,
             image_rank_range_closed=[18,23],codimension_five_images=35,
             image_conjugacy_classes=1,complete_mixed_phase_dimension=len(reduced_quotient),
             second_tensors_independently_enumerated=2**15-1,
             mixed_image_words_independently_verified=len(mixed_words),
             phase_polynomials_independently_verified=len(polynomials),
             inverse_gram_evaluations=independent.type_evaluations,proof=proof_result,
             full_branch_closed=False,proper_subimage_enumeration_complete=False,
             maximum_resident_set_bytes=max(peak,child_peak),
             source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    (ROOT/'results/round11_d9_filtration_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],'MiB',round(max(peak,child_peak)/2**20,1),flush=True)


if __name__=='__main__':main()
