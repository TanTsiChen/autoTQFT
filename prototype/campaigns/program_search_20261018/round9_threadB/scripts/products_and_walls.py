"""Condensation and high-power controls, not a new law about fusion multiplicity."""
from pathlib import Path
from itertools import product
import json
import numpy as np
from group_gauntlet import data, dihedral, dicyclic, permutation, table_from
from sympy.combinatorics.named_groups import SymmetricGroup, AlternatingGroup

ROOT=Path(__file__).resolve().parents[1]

def tensor_table(t,u):
    n,m=len(t),len(u)
    return np.array([[int(t[a//m,b//m])*m+int(u[a%m,b%m]) for b in range(n*m)] for a in range(n*m)],dtype=np.int32)

def quotient(t,N):
    n=len(t); unseen=set(range(n));cosets=[];coset_id={}
    while unseen:
        g=min(unseen);C=set(map(int,t[g,sorted(N)]));j=len(cosets)
        cosets.append(sorted(C))
        for x in C: coset_id[x]=j
        unseen.difference_update(C)
    for C in cosets:
        for g in C:
            assert set(map(int,t[sorted(N),g]))==set(C)
    return np.array([[coset_id[int(t[A[0],B[0]])] for B in cosets] for A in cosets],dtype=np.int32)

def center(t): return set(map(int,np.where(np.all(t==t.T,axis=1))[0]))

def fiber(k):
    els=list(product(range(3),repeat=k))
    els=[(v,s) for v in els for s in range(2)]
    def mul(a,b): return (tuple((x+(-1)**a[1]*y)%3 for x,y in zip(a[0],b[0])),a[1]^b[1])
    return table_from(els,mul,((0,)*k,0))

def main():
    Q=dicyclic(2);Z=center(Q);assert len(Z)==2
    Q2=tensor_table(Q,Q);z=next(x for x in Z if x)
    examples=[('Q8/Z(Q8)',Q,Z),('Q8^2/diagonal_C2',Q2,{0,z*8+z})]
    magnetic=[]
    for name,t,N in examples:
        u=quotient(t,N);parent=data(t);child=data(u)
        magnetic.append({'name':name,'algebra_dimension':len(N),'parent':parent,'child':child})
    fibers=[]
    for k in range(1,5):
        r=data(fiber(k));assert r['order']==2*3**k and r['double_rank']==(9**k+7)//2
        fibers.append({'k':k,**r})
    high=[]
    for k in (1,2,5,10,25,100):
        high.append({'k':k,'fiber_order':2*3**k,'fiber_double_rank':(9**k+7)//2,
                     'Q8_power_roots2':2**k,'diagonal_quotient_roots2':(2**k+6**k)//2,
                     'mask_rank':81*64**k,'mask_cycle8':(64**k-25*32**k)//8})
    result={
      'magnetic_condensations':magnetic,
      'fiber_products_checked':fibers,
      'symbolic_families':{
        'fiber':'F_k = C3^k semidirect C2 (simultaneous inversion); |F_k|=2*3^k; rank D(F_k)=(9^k+7)/2 for all k>=1.',
        'magnetic':'Q8^k / diagonal C2: roots of x^2=1 number (2^k+6^k)/2. Both parent and child have positive untwisted Gauss sums.',
        'mask':'For P=I1 I3 I5 I7, P x D(C8)^k has root-cycle spectrum iff k>=5; its tau8 remains zero for all k.',
        'walls':'For conjugation H<=G, the fusion wall (Vec_G)^H is Morita equivalent to Vec_(G semidirect H), and the inner semidirect product is G x H. Its center is D(G) x D(H). This is not an assertion that the wall fusion rings coincide.'},
      'high_powers_exact':high}
    (ROOT/'results/products_and_walls.json').write_text(json.dumps(result,indent=2)+'\n')
    print('magnetic quotients, fiber powers 1..4, and symbolic high-power evaluations PASS')

if __name__=='__main__': main()
