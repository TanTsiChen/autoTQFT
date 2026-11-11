"""Exact positive diagonal vertex metrics in one positive-root extension.

This is a sufficient supplied-witness check, conditional on complete fusion
coherence. Existing general property tools retain their broader metric format.
"""
from itertools import product

from autotqft.backends.fusion_coordinates import require


def verify(parent,witness,progress=None):
    k=parent.k;p=witness['positive_root_power']
    require(type(p) is int and p>0,'positive integer root power required')
    A=k.decode(witness['positive_root_value'])
    require(k.positive(A),'positive real root-power value required')
    grams={}
    for item in witness['vertex_grams']:
        key=tuple(item['objects']);entries=item['diagonal']
        require(len(key)==3 and all(x in parent.labels for x in key) and key not in grams,
                'invalid or repeated vertex metric')
        require(len(entries)==parent.n(*key)>0,'vertex metric dimension disagrees with N')
        diagonal=[]
        for entry in entries:
            coefficient=k.decode(entry['coefficient']);exponent=entry['exponent']
            require(type(exponent) is int and k.positive(coefficient),'positive exact vertex weight required')
            q,r=divmod(exponent,p)
            diagonal.append((k.mul(coefficient,k.power(A,q)),r))
        grams[key]=diagonal
    require(set(grams)=={key for key,n in parent.N.items() if n},'incomplete positive vertex metric domain')
    for a in parent.labels:
        require(grams[parent.unit,a,a]==grams[a,parent.unit,a]==[(k.one,0)],'unit metric normalization fails')
    def multiply(x,y):
        q,r=divmod(x[1]+y[1],p)
        return k.mul(k.mul(x[0],y[0]),k.power(A,q)),r
    blocks=coordinates=0
    for a,b,c,d in product(parent.labels,repeat=4):
        left,right,F=parent.block(a,b,c,d)
        if not F:continue
        hl=[multiply(grams[a,b,e][i-1],grams[e,c,d][j-1]) for e,i,j in left]
        hr=[multiply(grams[b,c,e][i-1],grams[a,e,d][j-1]) for e,i,j in right]
        for j in range(len(right)):
            for l in range(len(right)):
                residual=[k.zero]*p
                for i,(coefficient,exponent) in enumerate(hl):
                    if F[i][j] and F[i][l]:
                        residual[exponent]+=k.mul(k.mul(k.conj(F[i][j]),coefficient),F[i][l])
                if j==l:
                    coefficient,exponent=hr[j];residual[exponent]-=coefficient
                require(not any(residual),'F fails the supplied positive metric identity')
        blocks+=1;coordinates+=len(left)**2
    if progress:progress({'stage':'parent_positive_metric','blocks':blocks,'coordinates':coordinates})
    return {'vertex_metrics':len(grams),'associator_isometry_blocks':blocks,'isometry_coordinates':coordinates,
            'positive_root_power':p,'claim':'compatible positive fusion-space metrics'}
