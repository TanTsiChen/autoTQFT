"""Independent pencil orbit traversal, lift replay, and module calculation.

Imports neither the producer nor GAP nor a modular-equation solver.
"""
from collections import deque
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import kernel, pack, rank, same_space, words

ROOT=Path(__file__).resolve().parents[1]


def lookup(generator):
    result=np.zeros(32768,dtype=np.int32)
    for i,row in enumerate(generator):
        result[1<<i:1<<(i+1)]=result[:1<<i]^row
    return result


def orbit_partition(generators):
    tables=[lookup(g) for g in generators]
    seen=bytearray(32768)
    result={}
    for x in range(32768):
        if seen[x]:continue
        queue=deque([x]);seen[x]=1;size=0
        while queue:
            y=queue.popleft();size+=1
            for table in tables:
                z=int(table[y])
                if not seen[z]:
                    seen[z]=1;queue.append(z)
        result[x]=size
    assert sum(result.values())==32768
    return result


def check_gl_action(dual):
    # Recover the underlying five-variable substitution from the transpose,
    # then evaluate its polynomials on all 32 points, not via congruence code.
    primal=[pack((row>>i)&1 for row in dual) for i in range(15)]
    rows=primal[:5]
    assert all(x<32 for x in rows) and rank(rows)==5
    pairs=list(combinations(range(5),2))
    for x in range(32):
        values=[(x>>i)&1 for i in range(5)]
        values += [values[i]*values[j] for i,j in pairs]
        word=pack(values)
        y=[(x&r).bit_count()%2 for r in rows]
        expected=y+[y[i]*y[j] for i,j in pairs]
        assert [(r&word).bit_count()%2 for r in primal]==expected


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    names=['results/round11_d9_polynomial_orbits.json','results/round11_d9_polynomial_lifts.json',
           'results/round11_d9_hyperplane_kernels.json','results/round8_d9_frame.json',
           'results/round6_bw40_d9.json','results/round9_d9_full_images.json',
           'results/round10_d9_verification.json']
    cover,lifts,hyp,frame,source,full,old=[json.loads((ROOT/n).read_text()) for n in names]
    for artifact in (cover,lifts,hyp):
        for name,digest in artifact['source_sha256'].items():
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    assert lifts['complete'] and lifts['all_tested_images_excluded']
    for g in cover['generators']:check_gl_action(g)
    first_partition=orbit_partition(cover['generators'])
    assert first_partition=={r['representative']:r['orbit_size'] for r in cover['first_form_orbits']}
    expected_cases={}
    mass={0:0,1:0}
    for i,first in enumerate(cover['first_form_orbits']):
        x=first['representative']
        for g in first['stabilizer_generators']:
            check_gl_action(g)
            assert int(lookup(g)[x])==x
        second_partition=orbit_partition(first['stabilizer_generators'])
        assert second_partition=={r['representative']:r['orbit_size'] for r in first['second_form_orbits']}
        for j,second in enumerate(first['second_form_orbits']):
            y=second['representative']
            for c in (0,1):
                dual=[(x<<1)|c,y<<1]
                if rank(dual)!=2:continue
                expected_cases[(i,j,c)]=dual
                mass[c]+=first['orbit_size']*second['orbit_size']
        print('pencil orbit family',i+1,'/',len(cover['first_form_orbits']),'verified',flush=True)
    assert mass[0]%6==0 and mass[1]%2==0
    subspace_counts={0:mass[0]//6,1:mass[1]//2}
    assert sum(subspace_counts.values())==((2**16-1)*(2**16-2))//6
    assert subspace_counts[0]==((2**15-1)*(2**15-2))//6
    labels=frame['coordinate_labels_F2_5']
    monomials=[(1<<40)-1]+[pack((x>>i)&1 for x in labels) for i in range(5)]
    monomials += [pack(((x>>i)&1)*((x>>j)&1) for x in labels) for i,j in combinations(range(5),2)]
    assert monomials==lifts['polynomial_sign_basis'] and rank(monomials)==16
    assert rank(monomials+frame['sign_kernel_basis'])==24
    b=sp.Matrix(source['neighbour_basis']);f=sp.Matrix(source['frame_basis'])
    a=b*f.inv()
    z=np.array((4*a).tolist(),dtype=np.int64);qi=np.array(a.inv().tolist(),dtype=np.int64)
    gram=np.array((b*b.T/8).tolist(),dtype=np.int64)
    cocycle=np.tril(gram,-1)+np.diag(np.diag(gram)//2)
    identity=np.eye(40,dtype=np.int64)
    @lru_cache(maxsize=2048)
    def model(mask,permutation=tuple(range(40))):
        signed=z.copy()
        for k in range(40):
            if mask>>k&1:signed[:,k]*=-1
        numerator=signed@qi[list(permutation)]
        assert not np.any(numerator%4)
        s=numerator//4
        assert np.array_equal(s@gram@s.T,gram)
        d=(cocycle-s@cocycle@s.T)%2
        return s,np.triu(d,1)
    def correction(d,row):
        v=row%2
        return int(v@d@v)%2
    seen=set();rows_checked={2:0,8:0}
    for index,rec in enumerate(lifts['records']):
        key=(rec['first_orbit'],rec['second_orbit'],rec['first_constant'])
        assert key in expected_cases and key not in seen;seen.add(key)
        dual=expected_cases[key]
        assert rec['dual_generators']==dual and not rec['consistent']
        basis=rec['polynomial_generators']
        same_space(basis,kernel(dual,16));assert len(basis)==14
        signs=[]
        for row in basis:
            s=0
            for k,m in enumerate(monomials):
                if row>>k&1:s^=m
            signs.append(s)
        assert signs==rec['sign_generators'] and rank(signs)==14
        modulus=rec['phase_modulus']
        assert modulus==(2 if key[2]==0 else 8)
        if modulus==2:
            assert signs[0]==(1<<40)-1;signs=signs[1:]
        md=[model(s) for s in signs]
        lhs=np.zeros(40*len(signs),dtype=np.int64);rhs=0
        assert rec['contradiction']
        for saved in rec['contradiction']:
            origin=saved['origin'];i=origin[1];k=origin[-1];weight=saved['multiplier']
            assert 0<weight<modulus
            s,ds=md[i]
            if origin[0]=='square':
                lhs[40*i:40*(i+1)]+=weight*(identity+s)[k]
                value=correction(ds,s[k])
            else:
                assert origin[0]=='commutator'
                j=origin[2];t,dt=md[j]
                lhs[40*i:40*(i+1)]+=weight*(t-identity)[k]
                lhs[40*j:40*(j+1)]+=weight*(identity-s)[k]
                value=correction(ds,t[k])^correction(dt,s[k])
            rhs+=weight*(modulus//2)*value;rows_checked[modulus]+=1
        assert not np.any(lhs%modulus) and rhs%modulus==modulus//2
        if (index+1)%200==0:print('lift certificates',index+1,'verified',flush=True)
    assert seen==set(expected_cases)
    large=[(r['class_index'],r['section_index']) for r in full['records'] if r['lattice_image_rank']>=22]
    assert large==[(0,0),(19,0),(48,0)]
    rec=next(r for r in full['records'] if (r['class_index'],r['section_index'])==(48,0))
    matrices=[-identity]+[model(g['sign_mask'],tuple(g['permutation']))[0] for g in rec['nonnegation_generators']]
    fixed=kernel([pack(s[:,j])^(1<<j) for s in matrices for j in range(40)],40)
    same_space(fixed,hyp['fixed_torus_basis']);assert len(fixed)==2
    assert {r['fixed_vector'] for r in hyp['rank_one_tensor_spaces']}==set(words(fixed))-{0}
    dual_spaces=[]
    for rec in hyp['rank_one_tensor_spaces']:
        u=rec['fixed_vector']
        constraints=[]
        for v in kernel([u],40):
            vrow=np.array([(v>>i)&1 for i in range(40)],dtype=np.int64)
            constraints += [pack((s-identity)@vrow) for s in matrices]
        domain=kernel(constraints,40)
        same_space(domain,rec['preimage_basis'])
        bit=(u&-u).bit_length()-1
        dual=[pack((v&pack((s-identity)[:,bit])).bit_count()%2 for s in matrices) for v in domain]
        same_space(dual,rec['dual_basis'])
        assert rank(dual)==len(domain)-2
        dual_spaces.append(rec['dual_basis'])
    assert sorted(map(len,dual_spaces))==[0,8,14]
    for i,j in combinations(range(3),2):
        assert rank(dual_spaces[i]+dual_spaces[j])==len(dual_spaces[i])+len(dual_spaces[j])
    f3=sum(2**len(x)-1 for x in dual_spaces)
    assert hyp['hyperplane_counts_by_fixed_dimension']=={'2':2**23-1-f3,'3':f3}
    assert old['containing_images_excluded_at_rank26']==516
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform!='darwin':peak*=1024
    assert peak<3*1024**3
    out=dict(status='PASS_ALL_D9_IMAGE_RANKS_AT_LEAST_22_EXCLUDED_AT_ACTION_RANK26',
             polynomial_rank14_subspaces_excluded=sum(subspace_counts.values()),
             polynomial_rank14_subspaces_containing_negation=subspace_counts[0],
             polynomial_rank14_subspaces_omitting_negation=subspace_counts[1],
             ordered_pencil_representatives_verified=len(seen),
             binary_contradiction_rows_verified=rows_checked[2],
             eighth_root_contradiction_rows_verified=rows_checked[8],
             class48_rank22_hyperplanes_excluded=2**23-1,
             full_branch_closed=False,proper_subimage_enumeration_complete=False,
             remaining_rank26_image_kernel_pairs=[[b,26-b] for b in range(7,22)],
             maximum_resident_set_bytes=peak,
             source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round11_d9_rank22_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['status'],'MiB',round(peak/2**20,1),flush=True)


if __name__=='__main__':main()
