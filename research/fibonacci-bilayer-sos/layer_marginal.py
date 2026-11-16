"""Exact cancellation of the layer-strip marginal multipliers in the 3 by 3 SOS."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product

from bilayer import clean, moved, transform
from overlap import shape as shared_row_shape


def move_pairs(term,shift,angle):
    i,j,k,l=map(lambda v:transform(v,shift,angle),term)
    a=tuple(sorted((i,j)));b=tuple(sorted((k,l)))
    return tuple(x for pair in sorted((a,b)) for x in pair)


@lru_cache
def pair_orbits():
    # Two disjoint exchanges on a physical square, including diagonal factors.
    result=[]
    for layer in (0,1):
        sites=[2*i+layer for i in (0,1,3,4)]
        for p in ((0,1,2,3),(0,2,1,3),(0,3,1,2)):
            t=tuple(sites[j] for j in p)
            local=Counter()
            for dx in range(3):
                local[move_pairs(t,(dx,0),0)]+=1
                local[move_pairs(t,(dx,1),2)]+=1
            local={k:F(v,min(local.values())) for k,v in local.items()}
            whole=Counter()
            for dx,dy,rot in product(range(3),range(3),range(4)):
                for k,c in local.items():
                    j=move_pairs(k,(dx,dy),rot)
                    whole[tuple(i//2 for i in j)]-=c/4
            result.append((layer,tuple(sorted(local.items())),tuple(sorted(whole.items()))))
    return tuple(result)


@lru_cache
def multiplier_orbits():
    """Same-layer cyclic and half-turn orbits of exchanges, chiralities and pair products."""
    result=[]
    for layer in (0,1):
        support=range(layer,12,2)
        seen=set()
        for order in (2,3):
            for sites in combinations(support,order):
                coeff=Counter()
                for dx in range(3):
                    for x in (moved({sites:F(1)},(dx,0)),moved({sites:F(1)},(dx,1),2)):
                        coeff.update(x)
                terms=clean(coeff)
                if not terms: continue
                first=terms[min(terms)]
                orbit=tuple(sorted((k,v/first) for k,v in terms.items()))
                if orbit in seen: continue
                seen.add(orbit)
                averaged=Counter()
                for dx,dy,rot in product(range(3),range(3),range(4)):
                    for k,c in moved(dict(orbit),(dx,dy),rot).items():
                        averaged[tuple(j//2 for j in k)]-=c/4
                result.append((layer,orbit,tuple(sorted(clean(averaged).items()))))
    return tuple(result)+pair_orbits()


def shape(weights):
    """h_T += Y_L and H_L -= (1/4) sum_{t,r} U_{t,r} Y_L U*_{t,r}."""
    forms=multiplier_orbits()
    if len(weights)==16+len(forms)-len(pair_orbits()):
        forms=forms[:-len(pair_orbits())]
    if len(weights)!=16+len(forms) or any(not isinstance(v,F) for v in weights):
        raise ValueError('incomplete layer-strip multiplier specification')
    parts,offset=shared_row_shape(weights[:16])
    terms=[Counter(t) for _,t,_ in parts]
    for (l,strip,whole),q in zip(forms,weights[16:]):
        if not q: continue
        for k,c in strip: terms[2][k]+=q*c
        for k,c in whole: terms[l][k]+=q*c
    return [(dims,clean(h),n) for (dims,_,n),h in zip(parts,terms)],offset
