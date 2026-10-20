"""Independent replay of one complete proper-image phase family."""
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import os
import resource
import subprocess
import sys

import numpy as np

from verify_round9_d9 import check_affine, kernel, pack, rank, same_space
from verify_round10_d9 import Replay, check_cnf

ROOT=Path(__file__).resolve().parents[1]


def combine(word,basis):
    result=0
    for i,x in enumerate(basis):
        if word>>i&1:result^=x
    return result


def verify(candidate,anomaly_path=None):
    rec=candidate['lift'];b=rec['lattice_image_rank'];n=40*(b-1)
    discarded=list(map(int,candidate['discarded_phase_basis']))
    quotient=list(map(int,candidate['effective_phase_basis']))
    replay=Replay(rec,dict(phase_quotient_basis=[str(x) for x in discarded+quotient]))
    equations=[];identity=replay.identity
    actual_fixed=kernel([pack(s[:,j])^(1<<j) for s in replay.matrices for j in range(40)],40)
    same_space(actual_fixed,rec['fixed_torus_basis'])
    assert len(actual_fixed)==26-b
    toral_gram=replay.fixed @ replay.gram @ replay.fixed.T
    if np.any(toral_gram%2) or np.any(np.diag(toral_gram)%4):
        return dict(lattice_image_rank=b,full_fixed_torus_rank=len(actual_fixed),
                    status='PASS_NO_ANOMALY_FREE_LIFT_WITH_REQUIRED_FULL_KERNEL',
                    method='nonzero toral quadratic form on the required full kernel',
                    toral_gram=toral_gram.tolist(),action_rank_upper=25)
    for i,s in enumerate(replay.matrices[1:]):
        square=replay.correction(s,s)
        equations += [((pack(row)^(1<<k))<<(40*i),int(square[k])) for k,row in enumerate(s)]
        for j,t in enumerate(replay.matrices[1:i+1]):
            rhs=replay.correction(s,t)^replay.correction(t,s)
            equations += [(((pack(t[k])^(1<<k))<<(40*i))^((pack(s[k])^(1<<k))<<(40*j)),int(rhs[k])) for k in range(40)]
    homogeneous=list(map(int,rec['homogeneous_basis']))
    check_affine(equations,n,int(rec['particular']),homogeneous)
    translations=[char<<(40*i) for i in range(b-1) for char in replay.characters]
    conjugations=[sum(pack(s[:,j]+identity[:,j])<<(40*i) for i,s in enumerate(replay.matrices[1:])) for j in range(40)]
    same_space(discarded,translations+conjugations)
    assert rank(discarded+quotient)==len(discarded)+len(quotient)
    same_space(discarded+quotient,homogeneous)
    gram=replay.fixed @ replay.gram @ replay.fixed.T
    assert not np.any(gram%2) and not np.any(np.diag(gram)%4)
    mixed_words=[sum(1<<i for i in inds) for d in (1,2) for inds in combinations(range(b),d)]
    mixed_equations=[];origins=[]
    for word in mixed_words:
        s,t=replay.word(word);num=replay.fixed @ (identity+s);assert not np.any(num%2)
        w=num//2;gram=w @ replay.gram @ w.T;assert not np.any(gram%2)
        constant=(np.diag(gram)//2+replay.correction(s,w)+w @ t[0])%2
        coefficients=w @ t[1:].T%2
        assert not np.any(coefficients[:,:len(discarded)])
        mixed_equations += [(pack(row[len(discarded):]),int(rhs)) for row,rhs in zip(coefficients,constant)]
        origins += [(word,k) for k in range(len(replay.fixed))]
    common=dict(lattice_image_rank=b,full_fixed_torus_rank=len(replay.fixed),
                complete_effective_elementary_phase_dimension=len(quotient))
    if not candidate['mixed_consistent']:
        check=Replay(rec,dict(phase_quotient_basis=candidate['effective_phase_basis']))
        actual=dict(zip(origins,mixed_equations));coefficient=rhs=0
        for saved in candidate['mixed_contradiction']:
            word,k=saved['origin'];row,value=actual[word,k]
            assert row==int(saved['coefficient']) and value==saved['rhs']
            _,t=check.word(word);phase=pack(t[0]);changes=[pack(v) for v in t[1:]]
            points=[phase]+[phase^v for v in changes]
            difference=check.values(word,points)^check.values(word,[p^check.characters[k] for p in points])
            assert value==int(difference[0]) and row==pack(difference[1:]^difference[0])
            coefficient^=row;rhs^=value
        assert coefficient==0 and rhs==1
        return dict(**common,status='PASS_NO_ANOMALY_FREE_LIFT_WITH_REQUIRED_FULL_KERNEL',
                    method='inverse-Gram mixed contradiction',inverse_gram_evaluations=check.type_evaluations,
                    contradiction_rows=len(candidate['mixed_contradiction']))
    assert anomaly_path is not None
    anomaly=json.loads(anomaly_path.read_text())
    for name,digest in anomaly['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    assert anomaly['status']=='UNSAT_PENDING_INDEPENDENT_REPLAY'
    solution=candidate['mixed_solution']
    check_affine(mixed_equations,len(quotient),solution['particular'],solution['kernel'])
    restricted=anomaly['restricted_lift']
    assert int(restricted['particular'])==int(rec['particular'])^combine(solution['particular'],quotient)
    reduced=[combine(v,quotient) for v in solution['kernel']]
    assert list(map(int,anomaly['phase_quotient_basis']))==reduced
    same_space(list(map(int,restricted['homogeneous_basis'])),discarded+reduced)
    check=Replay(restricted,dict(phase_quotient_basis=anomaly['phase_quotient_basis']))
    for index,word in enumerate(mixed_words):
        _,t=check.word(word);phase=pack(t[0]);changes=[pack(row) for row in t[1:]]
        points=[phase]+[phase^v for v in changes];baseline=check.values(word,points)
        for character in check.characters:
            assert np.array_equal(check.values(word,[p^character for p in points]),baseline)
        assert np.all(check.values(word,[phase^a^b for a,b in combinations(check.characters,2)])==baseline[0])
        if (index+1)%100==0:print('mixed image words',index+1,'verified',flush=True)
    polynomials=[]
    for record_index in anomaly['selected_polynomial_record_indices']:
        record=anomaly['records'][record_index]
        polynomial,_,_=check.polynomial(record['image_word'])
        assert polynomial==int(record['polynomial']);polynomials.append(polynomial)
    cnf=anomaly_path.with_suffix('.cnf');proof=anomaly_path.with_suffix('.rup')
    check_cnf(cnf,len(reduced),polynomials)
    completed=subprocess.run([str(ROOT/'results/round10_check_rup'),str(cnf),str(proof)],capture_output=True,text=True,check=True)
    return dict(**common,status='PASS_NO_ANOMALY_FREE_LIFT_WITH_REQUIRED_FULL_KERNEL',
                method='inverse-Gram cubic polynomials and independent RUP',
                mixed_phase_dimension=len(reduced),mixed_words_verified=len(mixed_words),
                polynomials_verified=len(polynomials),inverse_gram_evaluations=check.type_evaluations,
                proof=json.loads(completed.stdout))


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    parser=argparse.ArgumentParser();parser.add_argument('--index',type=int,required=True);args=parser.parse_args()
    source=ROOT/'results/round11_d9_rank20.json';data=json.loads(source.read_text());c=data['orbits'][args.index]
    anomaly_path=ROOT/'results'/f'round11_d9_rank20_anomaly_{args.index}.json'
    result=verify(c,anomaly_path if c['mixed_consistent'] else None)
    paths=[source,ROOT/'results/round6_bw40_d9.json']
    if c['mixed_consistent']:paths += [anomaly_path,anomaly_path.with_suffix('.cnf'),anomaly_path.with_suffix('.rup'),ROOT/'scripts/check_rup.cpp']
    peak=max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    if sys.platform!='darwin':peak*=1024
    assert peak<3*1024**3
    result.update(orbit_index=args.index,orbit_size=c['orbit_size'],maximum_resident_set_bytes=peak,
                  source_sha256={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    path=ROOT/'results'/f'round11_d9_rank20_verification_{args.index}.json'
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(args.index,result['status'],flush=True)


if __name__=='__main__':main()
