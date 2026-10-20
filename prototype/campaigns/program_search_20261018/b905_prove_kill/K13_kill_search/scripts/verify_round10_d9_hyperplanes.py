"""Independent hyperplane coverage and binary/mod-eight contradiction replay.

Coverage is checked by the decomposition D^* = F2 + Sym_5(F2) + even(F2^9),
not by importing or rerunning the producer's 24-dimensional orbit traversal.
"""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import pack,rank

ROOT=Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round10_d9_hyperplane_action.json','results/round10_d9_hyperplanes.json',
           'results/round10_d9_eighth_phases.json','results/round8_d9_frame.json','results/round6_bw40_d9.json']
    action,hyper,eighth,frame,source=[json.loads((ROOT/name).read_text()) for name in names]
    for record in (hyper,eighth):
        for name,digest in record['source_sha256'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    assert eighth['all_omitted_negation_orbits_checked'] and len(eighth['records'])==40
    basis=action['sign_basis'];assert rank(basis)==24
    assert rank(basis+frame['sign_kernel_basis'])==24
    # Low-pivot coordinate recovery, independent of the producer's high pivots.
    pivots={}
    for i,row in enumerate(basis):
        coefficient=1<<i
        while row:
            bit=row&-row
            if bit not in pivots:
                pivots[bit]=(row,coefficient);break
            r,c=pivots[bit];row^=r;coefficient^=c
        assert row
    def coordinates(row):
        coefficient=0
        while row:
            bit=row&-row
            assert bit in pivots
            r,c=pivots[bit];row^=r;coefficient^=c
        return coefficient
    labels=frame['coordinate_labels_F2_5'];roots=frame['D9_root_axes']
    monomials=[(1<<40)-1]+[pack((x>>i)&1 for x in labels) for i in range(5)]
    monomials += [pack(((x>>i)&1)*((x>>j)&1) for x in labels) for i,j in combinations(range(5),2)]
    monomials += [(1<<roots[0])^(1<<j) for j in roots[1:]]
    assert len(monomials)==rank(monomials)==24 and rank(monomials+basis)==24
    transform=[coordinates(x) for x in monomials]
    forms=Counter()
    for word in range(1<<15):
        rows=[((word>>i)&1)<<i for i in range(5)]
        for bit,(i,j) in enumerate(combinations(range(5),2),5):
            if word>>bit&1:rows[i]^=1<<j;rows[j]^=1<<i
        forms[(rank(rows),(word&31)==0)]+=1
    assert len(forms)==8 and sum(forms.values())==32768
    expected={(constant,r,alt,weight):number*comb(9,weight)
              for constant in (0,1) for (r,alt),number in forms.items() for weight in (0,2,4,6,8)}
    del expected[(0,0,True,0)]
    assert len(expected)==79 and sum(expected.values())==2**24-1
    seen=set();coverage=[]
    for index,rec in enumerate(hyper['records']):
        functional=rec['representative']
        values=[(functional&x).bit_count()%2 for x in transform]
        constant=values[0];rows=[values[1+i]<<i for i in range(5)]
        for k,(i,j) in enumerate(combinations(range(5),2),6):
            rows[i]|=values[k]<<j;rows[j]|=values[k]<<i
        v0=sum(values[16:])%2
        root_vector=[v0]+[v0^x for x in values[16:]]
        key=(constant,rank(rows),not any(values[1:6]),sum(root_vector))
        assert key not in seen and key in expected
        seen.add(key)
        assert rec['orbit_size']==expected[key]
        assert (rec['status']=='OMITS_NEGATION_REQUIRES_GENERAL_PHASES')==(constant==1)
        coverage.append(dict(orbit_index=index,constant=constant,symmetric_rank=key[1],
                             symmetric_alternating=key[2],root_weight=key[3],orbit_size=expected[key]))
    assert seen==set(expected)
    b=sp.Matrix(source['neighbour_basis']);f=sp.Matrix(source['frame_basis'])
    assert f*f.T/8==4*sp.eye(40)
    a=b*f.inv();z=np.array((4*a).tolist(),dtype=np.int64);q=np.array(a.inv().tolist(),dtype=np.int64)
    gram=np.array((b*b.T/8).tolist(),dtype=np.int64)
    c=np.tril(gram,-1)+np.diag(np.diag(gram)//2);identity=np.eye(40,dtype=np.int64)
    def models(signs):
        result=[]
        for sign in signs:
            numerator=z.copy()
            for j in range(40):
                if sign>>j&1:numerator[:,j]*=-1
            numerator=numerator@q
            assert np.all(numerator%4==0)
            s=numerator//4
            result.append((s,np.triu((c-s@c@s.T)%2,1)))
        return result
    def correction(defect,row):
        row=row%2
        return int(row@defect@row)%2
    binary_equations=eighth_equations=0
    for index,rec in enumerate(hyper['records']):
        if rec['status']=='OMITS_NEGATION_REQUIRES_GENERAL_PHASES':continue
        signs=rec['sign_generators'];assert len(signs)==rank(signs)==23
        assert signs[0]==(1<<40)-1
        assert all((coordinates(s)&rec['representative']).bit_count()%2==0 for s in signs)
        md=models(signs[1:]);coefficient=rhs=0
        for saved in rec['contradiction']:
            origin=saved['origin'];i=origin[1];s,ds=md[i];k=origin[-1]
            if origin[0]=='square':
                row=(pack(s[k])^(1<<k))<<(40*i)
                value=correction(ds,s[k])
            else:
                j=origin[2];t,dt=md[j]
                row=((pack(t[k])^(1<<k))<<(40*i))^((pack(s[k])^(1<<k))<<(40*j))
                value=correction(ds,t[k])^correction(dt,s[k])
            assert row==int(saved['coefficient']) and value==saved['rhs']
            coefficient^=row;rhs^=value;binary_equations+=1
        assert coefficient==0 and rhs==1
    omitted={r['orbit_index']:r for r in eighth['records']}
    assert set(omitted)=={i for i,r in enumerate(hyper['records']) if r['status']=='OMITS_NEGATION_REQUIRES_GENERAL_PHASES'}
    for index,rec in omitted.items():
        assert rec['status']=='NO_EIGHTH_ROOT_ELEMENTARY_LIFT' and not rec['consistent']
        assert rec['representative']==hyper['records'][index]['representative']
        signs=rec['sign_generators'];assert len(signs)==rank(signs)==23
        assert all((coordinates(s)&rec['representative']).bit_count()%2==0 for s in signs)
        md=models(signs);coefficient=np.zeros(40*23,dtype=np.int64);rhs=0
        for saved in rec['contradiction']:
            origin=saved['origin'];i=origin[1];k=origin[-1];s,ds=md[i];weight=saved['multiplier']
            assert 0<weight<8
            if origin[0]=='square':
                coefficient[40*i:40*(i+1)]+=weight*(identity+s)[k]
                value=correction(ds,s[k])
            else:
                assert origin[0]=='commutator';j=origin[2];t,dt=md[j]
                coefficient[40*i:40*(i+1)]+=weight*(t-identity)[k]
                coefficient[40*j:40*(j+1)]+=weight*(identity-s)[k]
                value=correction(ds,t[k])^correction(dt,s[k])
            rhs+=4*weight*value;eighth_equations+=1
        assert not np.any(coefficient%8) and rhs%8==4
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform!='darwin':peak*=1024
    assert peak<3*1024**3
    out=dict(status='PASS_ALL_RANK23_SIGN_IMAGES_HAVE_NO_ELEMENTARY_LIFT',
             hyperplanes_covered=2**24-1,orbits_verified=79,negation_containing_orbits=39,
             negation_omitting_orbits=40,binary_contradiction_rows_verified=binary_equations,
             eighth_root_contradiction_rows_verified=eighth_equations,coverage_invariants=coverage,
             symmetric_matrix_type_counts=[dict(rank=r,alternating=alt,count=count) for (r,alt),count in sorted(forms.items())],
             proper_subimage_enumeration_complete=False,full_branch_closed=False,
             maximum_resident_set_bytes=peak,
             source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names})
    (ROOT/'results/round10_d9_hyperplanes_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],out['hyperplanes_covered'],'hyperplanes','MiB',round(peak/2**20,1))


if __name__=='__main__':main()
