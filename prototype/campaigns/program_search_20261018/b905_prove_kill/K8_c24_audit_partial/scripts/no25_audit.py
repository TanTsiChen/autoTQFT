"""Independent No.25 covering and NEW exact Fourier/LP certificates.

Uses our exact signed-matrix models; neither supplied model arrays nor dual
coefficients are read. Floating-point optimization only proposes a dual;
all inequalities and final bounds are rechecked using fractions.Fraction.
"""
from common import *
from orthogonal_models import all_models
from itertools import product, permutations, combinations_with_replacement
from fractions import Fraction as F
from collections import defaultdict
import numpy as np
from scipy.optimize import linprog

def embed(source,target):
    n=len(source).bit_length()-1
    images=[];image_set={0}
    def search(i):
        nonlocal image_set
        if i==n:return list(images)
        for v,q in enumerate(target):
            if v in image_set or q!=source[1<<i]:continue
            if any(target[v^w]^target[v]^target[w] != source[(1<<i)^(1<<j)]^source[1<<i]^source[1<<j]
                   for j,w in enumerate(images)):continue
            old=image_set;image_set=old|{v^w for w in old};images.append(v)
            found=search(i+1)
            if found is not None:return found
            images.pop();image_set=old
        return None
    return search(0)

def partition(keys):
    buckets=defaultdict(list)
    for i,key in enumerate(keys):buckets[key].append(i)
    return sorted(buckets.values(),key=lambda c:(0 if 0 in c else 1,c[0]))

def scheme(q):
    n=len(q);H=np.array([[1-2*parity(x&y) for y in range(n)] for x in range(n)],dtype=np.int64)
    primal=partition([(x!=0,q[x]) for x in range(n)])
    while True:
        primal_sums=np.array([H[:,c].sum(axis=1) for c in primal]).T
        dual=partition([tuple(row) for row in primal_sums])
        sums=np.array([H[:,c].sum(axis=1) for c in dual]).T
        refined=partition([(x!=0,q[x],tuple(sums[x])) for x in range(n)])
        if refined==primal:break
        primal=refined
    assert all(np.all(sums[c]==sums[c[0]]) for c in primal)
    return {'primal_cells':primal,'dual_cells':dual,'P':sums[[c[0] for c in primal]].tolist(),
            'q':[q[c[0]] for c in primal],'zero':[c==[0] for c in primal]}

def main():
    local=all_models(8)
    R=next(r['q'] for r in local if r['kind']=='R' and r['s']==0)
    T=next(r['q'] for r in local if r['kind']=='R' and r['s']==1)
    models=[[label*x for x in R] for label in [1,2,3]]+[T]
    embeds=[]
    for source in local:
        for perm in permutations([1,2,3]):
            transform=[0]+list(perm);q=[transform[a] for a in source['q']]
            for i,target in enumerate(models):
                if len(q)>len(target):continue
                m=embed(q,target)
                if m is None:continue
                assert len(basis(m))==len(m)
                for x in range(len(q)):
                    y=0
                    for j,v in enumerate(m):
                        if x>>j&1:y^=v
                    assert q[x]==target[y]
                embeds.append({'source':[source['kind'],source['s']],'center_permutation':perm,
                               'target':i,'basis_images':m})
                break
            else:raise AssertionError(('covering failure',source,perm))
    assert len(embeds)==54
    schemes=[scheme(q) for q in models]
    # Even sign code on five coordinates, with the fifth bit the first-four parity.
    Bweight=[x.bit_count()+parity(x) for x in range(16)]
    bs=scheme(Bweight)
    assert len(bs['primal_cells'])==3
    C=set(span([1|(1<<2),2|(2<<2),15<<4,1|(3<<4),2|(5<<4)]))
    assert len(C)==32
    certificates=[]
    for i,j in combinations_with_replacement(range(4),2):
        sc=[schemes[i],schemes[j]]+[bs]*4
        allowed=[]
        for t in product(*(range(len(s['primal_cells'])) for s in sc)):
            q1=sc[0]['q'][t[0]];q2=sc[1]['q'][t[1]]
            weights=[bs['q'][x] for x in t[2:]]
            square=q1|(q2<<2)|sum(((w//2)%2)<<(4+k) for k,w in enumerate(weights))
            if square not in C:continue
            if (4*bool(q1)+4*bool(q2)+sum(weights))%8:continue
            balanced=(q1==q2==0 and not sc[0]['zero'][t[0]] and not sc[1]['zero'][t[1]]
                      and weights==[2]*4)
            if balanced:continue
            allowed.append(t)
        dualtypes=list(product(*(range(len(s['dual_cells'])) for s in sc)))
        Ps=[np.array(s['P'],dtype=np.int64) for s in sc]
        dualarr=np.array(dualtypes,dtype=np.int64)
        A=np.array([np.prod(np.array([P[t[k],dualarr[:,k]] for k,P in enumerate(Ps)]),axis=0)
                    for t in allowed],dtype=np.int64)
        zero=allowed.index((0,)*6);origin=A[zero];nonzero=np.delete(A,zero,axis=0)
        lp=linprog(origin.astype(float),A_ub=nonzero.astype(float),b_ub=-np.ones(len(nonzero)),bounds=(0,None),method='highs')
        assert lp.success,lp.message
        # Preserve the binary float exactly: rounding small coefficients to
        # six-decimal rational denominators can destroy a Fourier inequality.
        proposed=[(k,F.from_float(float(y))) for k,y in enumerate(lp.x) if y>0]
        assert all(y>=0 for k,y in proposed)
        margins=[-sum(int(row[k])*y for k,y in proposed) for row in nonzero]
        minimum=min(margins);assert minimum>0
        exact=[(k,y/minimum) for k,y in proposed]
        vals=[sum(int(row[k])*y for k,y in exact) for row in nonzero]
        assert max(vals)<=-1
        bound=1+sum(int(origin[k])*y for k,y in exact)
        assert bound<2048,bound
        cert={'models':[i,j],'allowed_types':len(allowed),'dual_cells':len(dualtypes),
              'exact_order_bound':str(bound),'optimizer_order_bound':float(1+lp.fun),'projective_rank_bound':10,
              'largest_nonzero_value':str(max(vals)),
              'dual':[{'type':dualtypes[k],'coefficient':str(y)} for k,y in exact]}
        certificates.append(cert)
        print('No25 model pair',i,j,'allowed',len(allowed),'exact bound',float(bound),flush=True)
    # Fixed cocodes of S4; include the extra independent factor-swap C2.
    S4=[tuple(range(4))]+sorted(set(permutations(range(4)))-{tuple(range(4))})
    outer=[]
    for _,gs in elementary_subgroups(S4):
        fixed=[x for x in range(8) if all(permute(x,S4[g])^x in [0,15] for g in gs)]
        k=len(fixed).bit_length()-1;d=len(gs)+1
        assert k+d<=5
        outer.append({'permutation_rank':len(gs),'fixed_center_rank':k,'full_rank_bound':10+k+d})
    save('no25_independent.json',{'matrix_coverings':embeds,'models':models,'schemes':schemes,
         'B2_scheme':bs,'new_dual_certificates':certificates,'allowed_type_checks':sum(c['allowed_types'] for c in certificates),
         'outer_rows':outer,'full_rank_bound':15})
    print('No25: all 54 embeddings and ten newly optimized exact certificates verified.',flush=True)

if __name__=='__main__':main()
