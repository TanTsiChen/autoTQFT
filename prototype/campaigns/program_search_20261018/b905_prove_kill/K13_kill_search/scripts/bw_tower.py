"""Four-block sign construction on BW32, BW128, BW512.

Two exact norm computations: lattice-coordinate projectors, and ambient
coordinate sums. Quadratic coefficient identities certify all toral words.
"""
from pathlib import Path
import json
import hashlib
import numpy as np
from algebra import pack,bits,nullspace,span,rank

ROOT=Path(__file__).resolve().parents[1]


def model(m):
    n=1<<m;s=(m+1)//2
    d=[(m-i.bit_count()+1)//2 for i in range(n)]
    B=np.array([[2**d[i] if j&i==j else 0 for j in range(n)] for i in range(n)],dtype=np.int64)
    G=np.array([[2**(d[i]+d[j]+(i&j).bit_count()-s) for j in range(n)] for i in range(n)],dtype=np.int64)
    assert np.array_equal(B@B.T,(1<<s)*G)
    assert 2*sum(d)==s*n and np.all(np.diag(G)%2==0)
    masks=[sum(f(j)<<j for j in range(n)) for f in
           [lambda j:1,lambda j:j&1,lambda j:(j>>1)&1,lambda j:(j&1)*((j>>1)&1)]]
    def sign(mask):
        A=np.zeros((n,n),dtype=np.int64)
        for i in range(n):
            for jl in range(4):
                if jl&(i&3)!=jl:continue
                j=(i&~3)|jl;total=0
                for kl in range(4):
                    k=(i&~3)|kl
                    if kl&(i&3)==kl and kl&jl==jl:
                        total+=(1-2*((mask>>k)&1))*(-1)**((k^j).bit_count())
                e=d[i]-d[j]
                assert e>=0 or total%(1<<(-e))==0
                A[i,j]=total*(1<<e) if e>=0 else total//(1<<(-e))
        return A
    S=[sign(x) for x in masks];I=np.eye(n,dtype=np.int64)
    F=nullspace([pack(col) for A in S for col in (A-I).T],n)
    assert len(F)==n//2
    W=np.array([bits(x,n) for x in F],dtype=np.int64)
    ambient=W@B
    C=np.tril(G,-1)+np.diag(np.diag(G)//2)
    records=[]
    for mask in span(masks):
        A=sign(mask)
        assert np.array_equal(A@G@A.T,G)
        assert np.array_equal(A@A,I)
        assert np.all((C%2-(A%2)@(C%2)@(A.T%2))%2==0)
        P=W@(I+A)
        assert np.all(P%2==0);P//=2
        H=P@G@P.T
        assert np.all(H%2==0) and np.all(np.diag(H)%4==0)
        # Independent coordinate projection: keep precisely positive coordinates.
        plus=[j for j in range(n) if not(mask>>j&1)]
        H2=ambient[:,plus]@ambient[:,plus].T
        assert np.all(H2%(1<<s)==0)
        assert np.array_equal(H2//(1<<s),H)
        assert np.all(np.diag(H2)%(4*(1<<s))==0)
        assert mask.bit_count()%8==0
        records.append({'minus_rank':mask.bit_count(),
                        'projected_gram_sha256':hashlib.sha256(H.astype('<i8').tobytes()).hexdigest(),
                        'diagonal_divisible_by_four':True,'all_pairings_even':True})
    r=len(F)+4
    return {'m':m,'c':n,'basis_definition':'B_ij=2^ceil((m-wt(i))/2) for j subset i; metric scale=2^-ceil(m/2)',
            'determinant_log2':2*sum(d)-s*n,'toral_basis':F,'image_sign_basis':masks,
            'rank':r,'gap_to_5c_over_8':5*n//8-r,'group_elements':str(1<<r),
            'image_cosets':records,'method1':'Integer projectors and integral Gram',
            'method2':'Euclidean coordinate projection and sums of coordinate products',
            'status':'PASS'}


def main():
    records=[]
    for m in [5,7,9]:
        records.append(model(m));print('BW',1<<m,'rank',records[-1]['rank'],'PASS',flush=True)
        (ROOT/'results/bw_tower.json').write_text(json.dumps(records,indent=2)+'\n')


if __name__=='__main__':main()
