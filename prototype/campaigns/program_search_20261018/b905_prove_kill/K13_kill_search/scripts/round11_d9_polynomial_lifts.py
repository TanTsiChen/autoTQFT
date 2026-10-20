"""All-phase lift certificates for rank-14 polynomial sign subspaces."""
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import os
import time

import numpy as np

from algebra import affine_solve, nullspace, pack, rank
from round10_d9_eighth_phases import eliminate
from round10_d9_mixed import Engine, ROOT, peak_bytes


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name == 'instrMCPdev'
    parser=argparse.ArgumentParser()
    parser.add_argument('--limit',type=int)
    parser.add_argument('--resume',action='store_true')
    args=parser.parse_args()
    names=['results/round11_d9_polynomial_orbits.json','results/round8_d9_frame.json',
           'results/round6_bw40_d9.json']
    cover,frame,_=[json.loads((ROOT/name).read_text()) for name in names]
    labels=frame['coordinate_labels_F2_5']
    monomials=[(1<<40)-1]+[pack((x>>i)&1 for x in labels) for i in range(5)]
    monomials += [pack(((x>>i)&1)*((x>>j)&1) for x in labels) for i,j in combinations(range(5),2)]
    assert rank(monomials)==16
    e=Engine()
    @lru_cache(maxsize=2048)
    def model(mask):
        s=e.matrix(dict(sign_mask=mask,permutation=list(range(40))))
        return s,np.triu((e.cocycle-s @ e.cocycle @ s.T)%2,1)
    def correction(d,rows):
        rows=rows%2
        return np.sum((rows @ d)*rows,axis=1)%2
    path=ROOT/'results/round11_d9_polynomial_lifts.json'
    records=json.loads(path.read_text())['records'] if args.resume and path.exists() else []
    completed={(r['first_orbit'],r['second_orbit'],r['first_constant']) for r in records}
    def save(complete):
        out=dict(status='COMPLETE_POLYNOMIAL_CODIMENSION_TWO_COVER' if complete else 'IN_PROGRESS',
                 complete=complete,records=records,polynomial_sign_basis=monomials,
                 all_tested_images_excluded=all(not r['consistent'] for r in records),
                 full_branch_closed=False,proper_subimage_enumeration_complete=False,
                 maximum_resident_set_bytes=peak_bytes(),
                 source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names})
        path.write_text(json.dumps(out,indent=2)+'\n')
    started=time.monotonic()
    for i,first in enumerate(cover['first_form_orbits']):
        x=first['representative']
        for j,second in enumerate(first['second_form_orbits']):
            y=second['representative']
            for c in (0,1):
                equations_dual=[(x<<1)|c,y<<1]
                if rank(equations_dual)!=2 or (i,j,c) in completed:continue
                basis=nullspace(equations_dual,16)
                assert len(basis)==14
                masks=[]
                for row in basis:
                    mask=0
                    for k,m in enumerate(monomials):
                        if row>>k&1:mask^=m
                    masks.append(mask)
                if c==0:
                    assert basis[0]==1 and masks[0]==(1<<40)-1
                    generators=masks[1:]
                else:generators=masks
                md=[model(m) for m in generators]
                origins=[]
                equations=[]
                blocks=[]
                n=40*len(md)
                for a,(s,ds) in enumerate(md):
                    rhs=correction(ds,s)
                    if c==0:
                        equations.extend(((pack(row)^(1<<k))<<(40*a),int(rhs[k])) for k,row in enumerate(s))
                    else:
                        block=np.zeros((40,n+1),dtype=np.int16)
                        block[:,40*a:40*(a+1)]=e.identity+s
                        block[:,-1]=4*rhs
                        blocks.append(block)
                    origins.extend(['square',a,k] for k in range(40))
                    for b,(t,dt) in enumerate(md[:a]):
                        rhs=correction(ds,t)^correction(dt,s)
                        if c==0:
                            equations.extend((((pack(t[k])^(1<<k))<<(40*a))^((pack(s[k])^(1<<k))<<(40*b)),int(rhs[k])) for k in range(40))
                        else:
                            block=np.zeros((40,n+1),dtype=np.int16)
                            block[:,40*a:40*(a+1)]=t-e.identity
                            block[:,40*b:40*(b+1)]=e.identity-s
                            block[:,-1]=4*rhs
                            blocks.append(block)
                        origins.extend(['commutator',a,b,k] for k in range(40))
                if c==0:
                    sol=affine_solve(equations,n,certificate=True)
                    contradiction=[dict(origin=origins[k],multiplier=1) for k in sol.get('contradiction_rows',[])]
                else:
                    matrix=np.concatenate(blocks,axis=0)%8
                    sol=eliminate(matrix)
                    contradiction=[]
                    if not sol['consistent']:
                        chosen=sol['selected_original_rows']
                        cert=eliminate(matrix[chosen],trace=True)
                        assert not cert['consistent']
                        contradiction=[dict(origin=origins[k],multiplier=int(weight))
                                       for k,weight in zip(chosen,cert['combination']) if weight]
                records.append(dict(first_orbit=i,second_orbit=j,first_constant=c,
                         dual_generators=equations_dual,polynomial_generators=basis,
                         sign_generators=masks,consistent=sol['consistent'],
                         phase_modulus=2 if c==0 else 8,contradiction=contradiction))
                assert peak_bytes()<3*1024**3
                if len(records)%25==0 or sol['consistent']:
                    save(False)
                    print('polynomial images',len(records),'survivors',sum(r['consistent'] for r in records),
                          'seconds',round(time.monotonic()-started,1),'MiB',round(peak_bytes()/2**20,1),flush=True)
                if args.limit and len(records)>=args.limit:
                    save(False);return
    save(True)
    print('COMPLETE',len(records),'survivors',sum(r['consistent'] for r in records),flush=True)


if __name__=='__main__':main()
