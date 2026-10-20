"""Independent quadratic and discriminant audit for the round-six proof.

Imports no producer. Quadratic indices are obtained both by explicit Witt
elimination and by binomial value counts, rather than the producer's Arf table.
"""
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path
import hashlib
import json
import os

ROOT=Path(__file__).resolve().parents[1]


def qblock(m,d):
    dimension=m-1 if d==2 else m
    def evaluate(x):
        if d==2:
            weight=x.bit_count()+(x.bit_count()%2)
            return (weight//2)%2
        return (x.bit_count()%2) if d==4 else 0
    if d==2:
        zero=sum(comb(m,w) for w in range(0,m+1,4))
        one=sum(comb(m,w) for w in range(2,m+1,4))
    elif d==4:
        zero=one=2**(m-1)
    else:
        zero,one=2**m,0
    assert zero+one==2**dimension
    return dimension,evaluate,zero,one


def witt(dimension,q):
    vectors=[1<<i for i in range(dimension)]
    pairs=arf=0
    def polar(x,y):return q(x^y)^q(x)^q(y)
    while True:
        found=next(((i,j) for i in range(len(vectors))
                    for j in range(i) if polar(vectors[i],vectors[j])),None)
        if found is None:break
        i,j=found
        e,f=vectors[i],vectors[j]
        remaining=[v for k,v in enumerate(vectors) if k not in (i,j)]
        vectors=[v^(e if polar(v,f) else 0)^(f if polar(v,e) else 0) for v in remaining]
        pairs+=1
        arf^=q(e)&q(f)
    defective=any(q(v) for v in vectors)
    return dimension-pairs-(1 if defective else arf),pairs,len(vectors),defective,arf


def combined(N1,d1,N2,d2):
    n1,f,z1,o1=qblock(N1//d1,d1)
    n2,g,z2,o2=qblock(N2//d2,d2)
    mask=(1<<n1)-1
    q=lambda x:f(x&mask)^g(x>>n1)
    index,pairs,rad,defect,arf=witt(n1+n2,q)
    zero=z1*z2+o1*o2
    one=z1*o2+o1*z2
    gauss=zero-one
    assert zero+one==2**(n1+n2)
    if defect:assert gauss==0
    else:assert gauss==(-1 if arf else 1)*2**(n1+n2-pairs)
    index_from_counts=(n1+n2)-pairs-(1 if gauss<=0 else 0)
    assert index==index_from_counts
    return index


def main():
    assert Path(os.environ.get('CONDA_PREFIX','')).name=='instrMCPdev'
    p=ROOT/'results/semispin_round6.json'
    data=json.loads(p.read_text())
    for name,digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    old=json.loads((ROOT/'results/neighbours_round5.json').read_text())
    expected={(r['c'],r['support']) for r in old['D_inner_classes'] if r['status']!='excluded'}
    actual={(r['c'],int(r['class_id'].split(':k')[1])) for r in data['records']}
    assert actual==expected and len(actual)==22
    quadratic_cases=0
    for row in data['crossed_profiles']:
        A,B,T=row['N1'],row['N2'],5*row['c']//8
        for rec in row['profiles']:
            case=rec['case']
            if case in ('independent','equal_nonzero'):
                da,db=rec['d1'],rec['d2']
                w=combined(A,da,B,db)
                assert w==rec['index']
                quadratic_cases+=1
                cost=2*((da.bit_length()-1)+(db.bit_length()-1)) if case=='independent' else 2*(da.bit_length()-1)
                center_subtraction=2 if case=='independent' else 1
                bound=cost+w-center_subtraction
            else:
                X,Y=(A,B) if case=='first_only' else (B,A)
                d=rec['d']
                if d==2: bound=X//4+2+5*Y//16
                elif d==4:
                    # Codimension four, parity kernel m-1, two scalar words,
                    # at most one center; master bound on the full projection.
                    bound=4+(X//4-1)+5*Y//16-2+1
                else: bound=6+X//8+5*Y//16-2+1
            assert bound==rec['bound'] and bound<=T
        if A==B:
            exchange=max(A//2+2,max(x['bound']+1 for x in row['profiles'] if x['case']=='equal_nonzero'))
            assert exchange==row['exchange_bound'] and exchange<=T
        assert row['full_rank_upper']==T
    product_cases=0
    for N,rows in data['product_profiles'].items():
        N=int(N)
        for row in rows:
            s,eps,d=row['s'],row['epsilon'],row['d']
            assert d==2**(s+eps) and N%d==0
            if d==2:
                m=N//2
                n,f,z,o=qblock(m,2)
                w,pairs,rad,defect,arf=witt(n,f)
                assert m%8==0 and not defect and arf==0 and rad==1
                cost=2*s+eps+w-1
            else:
                cost=2*s+eps+N//d-1
                if N==32 and d==4:cost-=1
            assert cost==row['rank_cost'] and cost<=5*N//16
            product_cases+=1
    # Recompute the discriminant group with exact D_n representative pairings.
    vectors={0:[Fraction(0)]*12,1:[Fraction(1)]+[Fraction(0)]*11,
             2:[Fraction(1,2)]*12,3:[Fraction(-1,2)]+[Fraction(1,2)]*11}
    pairing={(a,b):sum(x*y for x,y in zip(vectors[a],vectors[b]))%1
             for a,b in product(range(4),repeat=2)}
    H={tuple(x) for x in data['discriminant']['glue']}
    annihilator={(a,b) for a,b in product(range(4),repeat=2)
                 if all((pairing[a,x]+pairing[b,y])%1==0 for x,y in H)}
    assert annihilator==H=={tuple(x) for x in data['discriminant']['annihilator']}
    for r in data['records']:assert r['full_rank_exact']==r['base_rank']==5*r['c']//8
    out=dict(status='PASS',environment=os.environ['CONDA_PREFIX'],new_exact_classes=22,
             split_classes=12,crossed_classes=10,quadratic_cases_checked_by_two_methods=quadratic_cases,
             projective_product_profiles_checked=product_cases,
             discriminant_check='exact coordinate pairings independent of producer bit model',
             artifact_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
             scope='Finite certificates checked; inherited master bound and full VOA/group proof in round6_semispin.tex')
    (ROOT/'results/semispin_round6_verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))


if __name__=='__main__':main()
