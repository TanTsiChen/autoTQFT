"""Exact K[v]/(v^2-delta) coordinates over a cyclotomic field.

Only units of the quotient are inverted. Identities checked here therefore
hold at either complex root; no root selection or irreducibility assumption
is hidden in a nonzero test. This adapter does not assert positivity.
"""
from autotqft.backends.cyclotomic import Cyclotomic, UndecidedArithmetic


class _Element:
    __slots__=('field','a','b')
    def __init__(self,field,a,b):self.field,self.a,self.b=field,a,b
    def __bool__(self):return bool(self.a or self.b)
    def __eq__(self,other):
        if isinstance(other,_Element):
            return self.field is other.field and self.a==other.a and self.b==other.b
        return not self.b and self.a==other
    def __neg__(self):return self.field.element(-self.a,-self.b)
    def __add__(self,other):
        a,b=self.field.parts(other)
        return self.field.element(self.a+a,self.b+b)
    __radd__=__add__
    def __sub__(self,other):return self+-other
    def __rsub__(self,other):return -self+other


class QuadraticCoordinates(Cyclotomic):
    def __init__(self,conductor,delta):
        super().__init__(conductor)
        self.delta=super().decode(delta)
        if not self.delta:raise ValueError('nonzero quadratic parameter required')

    def element(self,a,b):return _Element(self,a,b) if b else a

    def parts(self,x):
        if isinstance(x,_Element):
            if x.field is not self:raise ValueError('mixed quadratic coordinate algebras')
            return x.a,x.b
        return x,self.zero

    def decode(self,raw):
        if not isinstance(raw,list) or len(raw)!=2:
            raise ValueError('two exact cyclotomic coefficient vectors required')
        return self.element(super().decode(raw[0]),super().decode(raw[1]))

    def encode(self,x):
        a,b=self.parts(x)
        return [super().encode(a),super().encode(b)]

    def base(self,x):
        a,b=self.parts(x)
        if b:raise ValueError('coordinate is not in the declared cyclotomic subfield')
        return a

    def _base_mul(self,a,b):
        if not a or not b:return self.zero
        if a==self.one:return b
        if b==self.one:return a
        return super().mul(a,b)

    def mul(self,x,y):
        # Most transported coordinates already lie in K. Avoid manufacturing
        # four zero products for each such scalar multiplication.
        if not isinstance(x,_Element):
            if not isinstance(y,_Element):return self._base_mul(x,y)
            return self.element(self._base_mul(x,y.a),self._base_mul(x,y.b))
        if not isinstance(y,_Element):
            return self.element(self._base_mul(x.a,y),self._base_mul(x.b,y))
        a,b=self.parts(x);c,d=self.parts(y);m=self._base_mul
        return self.element(m(a,c)+m(self.delta,m(b,d)),m(a,d)+m(b,c))

    def inv(self,x):
        a,b=self.parts(x)
        norm=self._base_mul(a,a)-self._base_mul(self.delta,self._base_mul(b,b))
        if not norm:raise UndecidedArithmetic('pivot is not a unit of the quadratic coordinate algebra')
        inverse=super().inv(norm)
        return self.element(self._base_mul(a,inverse),-self._base_mul(b,inverse))

    def mm(self,a,b):
        if not a or not b or len(a[0])!=len(b):raise ValueError('matrix dimensions disagree')
        out=[[self.zero for _ in b[0]] for _ in a]
        support=[[(j,v) for j,v in enumerate(row) if v] for row in b]
        for i,row in enumerate(a):
            for h,x in enumerate(row):
                if x:
                    for j,y in support[h]:out[i][j]+=self.mul(x,y)
        return out

    def conj(self,x):
        # This is intentionally not a choice of physical embedding for v.
        return super().conj(self.base(x))
