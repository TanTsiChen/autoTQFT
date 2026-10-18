"""Independent refined-glue checks: polynomial substitution, rational types,
and GAP coefficient/augmented ranks. Does not import the producer modules.
"""
from pathlib import Path
from itertools import combinations
from math import lcm
import json
import os
import random
import subprocess
import numpy as np
import sympy as sp
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_decomp

ROOT=Path(__file__).resolve().parents[1]


def expand_polynomial(poly,basis,n):
    """Substitute linear forms, multiply in F2[x]/(x_i^2-x_i)."""
    linear=[[1<<j for j,v in enumerate(basis) if v>>i&1] for i in range(n)]
    result=set()
    for monomial in poly:
        terms={0}
        for i in range(n):
            if not monomial>>i&1:continue
            new=set()
            for a in terms:
                for b in linear[i]:
                    m=a|b
                    if m in new:new.remove(m)
                    else:new.add(m)
            terms=new
        result.symmetric_difference_update(terms)
    return result


def kernel(M):
    D,S,T=smith_normal_decomp(DomainMatrix.from_Matrix(M).convert_to(sp.ZZ))
    D,T=D.to_Matrix(),T.to_Matrix()
    r=sum(D[i,i]!=0 for i in range(min(D.shape)))
    return T[:,r:].T


def check_case(lattice,record,rng,gap_lines,label):
    n=lattice['n'];B=sp.Matrix([[sp.Rational(x) for x in row] for row in lattice['B']]);Binv=B.inv()
    Q=sp.Matrix(lattice['G']);G=np.array(Q.tolist(),dtype=np.int64)
    C=np.tril(G,-1)+np.diag(np.diag(G)//2)
    den=lcm(*[int(x.q) for x in B]);di=lcm(*[int(x.q) for x in Binv])
    Bn=np.array((B*den).tolist(),dtype=np.int64);Bi=np.array((Binv*di).tolist(),dtype=np.int64)
    def sign(mask):
        raw=(Bn*np.array([1-2*((mask>>j)&1) for j in range(n)],dtype=np.int64))@Bi
        assert np.all(raw%(den*di)==0)
        A=raw//(den*di)
        assert np.array_equal(A@G@A.T,G)
        return A
    masks=record['masks'];phases=[[0]*n]+record['phase_system']['generator_phases']
    gens=[sign(x) for x in masks]
    toral=record['toral_basis'];f=len(toral);b=len(gens);dim=f+b
    V=np.array([[(x>>j)&1 for j in range(n)] for x in toral],dtype=np.int64)
    toralphases=(V@G)%2
    poly=record['anomaly_polynomial'];dec=record['cubic_analysis']
    assert dec['H8_code_model'] and record['phase_system']['section_quotient_dimension']==0
    basis=list(dec['radical_basis'])
    for block in dec['quotient_blocks']:
        for x in block:
            v=0
            for i,w in enumerate(dec['quotient_basis']):
                if x>>i&1:v^=w
            basis.append(v)
    assert len(basis)==dim
    transformed=expand_polynomial(poly,basis,dim)
    expected=set();h=len(dec['radical_basis'])
    for j in range(len(dec['quotient_blocks'])):
        for pattern in range(1,8):expected.add(pattern<<(h+3*j))
    assert transformed==expected
    assert not expand_polynomial(poly,dec['zero_subspace_basis'],dim)
    def corr(A,rows):
        D=np.triu((C-A@C@A.T)%2,1)
        return np.sum((rows%2@D)*(rows%2),axis=1)%2
    def type_value(word):
        A=np.eye(n,dtype=np.int64);phase=np.zeros(n,dtype=np.int64)
        iw=word>>f
        for j,T in enumerate(gens):
            if iw>>j&1:
                phase=(np.array(phases[j])+T@phase+corr(A,T))%2;A=T@A
        for j in range(f):
            if word>>j&1:phase^=toralphases[j]
        U=kernel(sp.Matrix((A-np.eye(n,dtype=np.int64)).T.tolist()))
        if U.rows:
            H=U*Q*U.T;Hi=H.inv();d=lcm(*[int(x.q) for x in Hi])
            u=np.array(U.tolist(),dtype=np.int64)
            char=(u@phase+corr(A,u))%2
            hv=np.array((Hi*d).tolist(),dtype=np.int64)
            num=(n-U.rows)*d+2*int(char@hv@char)
        else:d=1;num=n
        assert num%(4*d)==0
        return num//(4*d)%2
    # High-weight words probe identities beyond the producer's degree <=3 inputs.
    checks=[]
    for _ in range(24):
        word=rng.getrandbits(dim)
        value=type_value(word)
        assert value==sum((word&m)==m for m in poly)%2
        checks.append([word,value])
    for _ in range(8):
        word=0
        for x in dec['zero_subspace_basis']:
            if rng.getrandbits(1):word^=x
        assert type_value(word)==0
        checks.append([word,0])
    # Rebuild square and commutator equations by dense integer products.
    equations=[];mat=gens[1:];I=np.eye(n,dtype=np.int64)
    for i,A in enumerate(mat):
        sq=corr(A,A)
        for k in range(n):
            indices=[i*n+j+1 for j in range(n) if (I[k,j]+A[k,j])%2]
            equations.append((indices,int(sq[k])))
        for j,T in enumerate(mat[:i]):
            rhs=(corr(A,T)+corr(T,A))%2
            for k in range(n):
                indices=[i*n+l+1 for l in range(n) if (I[k,l]+T[k,l])%2]
                indices += [j*n+l+1 for l in range(n) if (I[k,l]+A[k,l])%2]
                equations.append((indices,int(rhs[k])))
    variables=n*(b-1)
    particular=sum((int(phases[i+1][j])<<(i*n+j)) for i in range(b-1) for j in range(n))
    assert all((sum((particular>>(j-1))&1 for j in inds)%2)==rhs for inds,rhs in equations)
    rows=[inds for inds,rhs in equations]
    aug=[inds+([variables+1] if rhs else []) for inds,rhs in equations]
    expected_rank=record['phase_system']['rank']
    gap_lines += [f'M:=List({rows}, x->ToGF2(x,{variables}));;',f'A:=List({aug}, x->ToGF2(x,{variables+1}));;',
                  f'r:=RankMat(M);; s:=RankMat(A);; if r<>{expected_rank} or s<>r then Error("rank mismatch {label}"); fi;',
                  f'Print("{label} ",r," ",s," PASS\\n");']
    image_rank=None
    # Binary rank computed independently by GAP for the attained zero space.
    zero=dec['zero_subspace_basis'];image_rows=[[i+1 for i in range(b) if (x>>(f+i))&1] for x in zero]
    gap_lines += [f'EqImage:=List({image_rows},x->ToGF2(x,{b}));;',f'Print("{label} equality_image_rank ",RankMat(EqImage),"\\n");']
    return {'c':n,'d':record['d'],'polynomial_change_of_basis':'PASS','random_high_weight_exact_types':len(checks),
            'sample_values':checks,'maximal_group_variables':dim,'rank_bound':dec['all_subgroup_rank_upper'],
            'equality_rank':dec['attained_rank'],'normalized_phase_rank_expected':expected_rank}


def main():
    rng=random.Random(130905)
    gap_lines=['ToGF2:=function(indices,n) local v,j; v:=ListWithIdenticalEntries(n,0*Z(2)); for j in indices do v[j]:=Z(2)^0; od; ConvertToVectorRep(v,2); return v; end;;']
    records=[]
    for n in [32,40]:
        data=json.loads((ROOT/'results'/f'refined_glue_c{n}.json').read_text())
        assert len(data['records'])==({32:8,40:6}[n]), 'Producer still running or incomplete'
        for rec in data['records']:
            label=f'c{n}_d{rec["d"]}'
            records.append(check_case(data['lattice'],rec,rng,gap_lines,label))
            print(label,'independent polynomial and rational types PASS',flush=True)
    gap_lines.append('QUIT;')
    gap_file=ROOT/'results/verify_phase_ranks.g';gap_file.write_text('\n'.join(gap_lines)+'\n')
    env=os.environ.copy();prefix=env['CONDA_PREFIX']
    env['DYLD_LIBRARY_PATH']=prefix+'/lib:'+prefix+'/lib/python3.11/site-packages/symengine.dylibs'
    run=subprocess.run([str(ROOT.parent/'K1/gap/bin/gap'),'-A','-l',str(ROOT.parent/'K1/gap/share/gap'),'-q',str(gap_file)],capture_output=True,text=True,env=env,timeout=180)
    (ROOT/'results/verify_phase_ranks.log').write_text(run.stdout+run.stderr)
    assert run.returncode==0 and 'Error' not in run.stdout+run.stderr
    assert run.stdout.count(' PASS')==len(records)
    out={'status':'PASS','cases':len(records),'records':records,'GAP_version':'4.14.0','GAP_log':'verify_phase_ranks.log'}
    (ROOT/'results/refined_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Independent verification and GAP phase ranks PASS',flush=True)


if __name__=='__main__':main()
