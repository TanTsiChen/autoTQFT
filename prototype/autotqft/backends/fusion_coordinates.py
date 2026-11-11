"""Coordinate view of a supplied spec@v3, not a fusion-category verdict.

Complete coherence remains with verification.category. This view preserves its
strict-unit and one-based vertex conventions for centre tensor calculations.
"""
from functools import lru_cache
from fractions import Fraction
from sympy import Rational

from autotqft.backends.cyclotomic import Cyclotomic
from autotqft.backends import exact_algebraic as EXACT


def require(condition,reason):
    if not condition:raise ValueError(reason)


class FusionCoordinates:
    def __init__(self,spec,conductor):
        self.k=Cyclotomic(conductor)
        self.labels=tuple(spec['labels']);self.unit=spec['unit']
        require(spec['schema']=='spec@v3','exact complete-spec input required')
        require(spec['indexing'] in ('multiplicity@v2','scalar@v1'),'unsupported fusion indexing')
        generator=spec.get('coefficient_field')
        if generator is not None:
            require(generator['coeffs']==list(map(int,self.k.mod)),'coefficient polynomial differs from declared cyclotomic field')
            record=EXACT.root_of_unity_data(EXACT.decode(generator))
            require(record is not None and record[1]==Rational(1,conductor)%1,
                    'parent physical cyclotomic embedding differs')
        self.N={}
        for a,b,c,n in spec['N']:
            require(type(n) is int and n>=0 and (a,b,c) not in self.N,'invalid or repeated fusion coefficient')
            self.N[a,b,c]=n
        self.values={key:self.scalar(value) for key,value in spec['F'].items()}
        self.scalar_index=spec['indexing']=='scalar@v1'
        self.block=lru_cache(maxsize=None)(self.block)
        self.inverse=lru_cache(maxsize=None)(self.inverse)

    def scalar(self,value):
        if set(value)=={'rat'}:pairs=[value['rat']]
        elif set(value)=={'coordinates'}:pairs=value['coordinates']
        else:raise ValueError('this coordinate view requires rational or common-field coordinates')
        require(all(isinstance(v,list) and len(v)==2 and all(type(x) is int for x in v)
                    and v[1]>0 for v in pairs),'exact rational coordinate pairs required')
        return self.k.decode([str(Fraction(*v)) for v in pairs])

    def n(self,a,b,c):return self.N.get((a,b,c),0)

    def block(self,a,b,c,d):
        k,u=self.k,self.unit
        left=[(e,i,j) for e in self.labels for i in range(1,self.n(a,b,e)+1)
              for j in range(1,self.n(e,c,d)+1)]
        right=[(e,i,j) for e in self.labels for i in range(1,self.n(b,c,e)+1)
               for j in range(1,self.n(a,e,d)+1)]
        require(len(left)==len(right),'parent fusion-tree dimensions disagree')
        def entry(e,i,j,f,h,l):
            if a==u:value=e==b and f==d and j==h
            elif b==u:value=e==a and f==c and j==l
            elif c==u:value=e==d and f==b and i==l
            else:
                labels=(a,b,c,d,e,f)
                indices=() if self.scalar_index else (i,j,h,l)
                return self.values['|'.join(map(str,labels+indices))]
            return k.one if value else k.zero
        return left,right,[[entry(e,i,j,f,h,l) for f,h,l in right] for e,i,j in left]

    def inverse(self,a,b,c,d):
        matrix=self.block(a,b,c,d)[2]
        return self.k.inverse(matrix) if matrix else []
