"""Small exact cyclotomic field implementation over SymPy polynomial domains.

Elements are polynomials modulo Phi_n; no floating point is used for equality.
Real inequalities use SymPy's exact algebraic-number isolation when required.
"""
from functools import lru_cache
import sympy as s

x = s.Symbol('z')

@lru_cache(None)
def field(n):
    return s.QQ.alg_field_from_poly(s.Poly(s.cyclotomic_poly(n, x), x), alias='z')

class Cyclo:
    def __init__(self, n):
        self.n = n
        self.K = field(n)
        self.z = self.K.unit
    def root(self, exponent):
        return self.z ** (int(exponent) % self.n)
    def qint(self, j, denominator):
        assert self.n % (2 * denominator) == 0
        u = self.root(self.n // (2 * denominator))
        return (u**j - u**(-j)) / (u - u**(-1))
    def text(self, a):
        # Coefficients are a reproducible exact representation, independent of
        # which complex embedding SymPy assigns its abstract root.
        if a == self.K.zero:
            return '0'
        coeff = a.to_list()
        degree = len(coeff) - 1
        return str(s.Add(*[s.Rational(c.numerator,c.denominator)*x**(degree-i)
                          for i,c in enumerate(coeff)]))
    def conjugate(self, a):
        out = self.K.zero
        for c in a.to_list():
            out = out * self.root(-1) + self.K.convert(c)
        return out
    def galois(self, a, p):
        assert s.gcd(p,self.n) == 1
        out = self.K.zero
        for c in a.to_list():
            out = out * self.root(p) + self.K.convert(c)
        return out
    def integer(self, a):
        q = a.to_list()
        if not q:
            return 0
        assert len(q) == 1 and q[0].denominator == 1, (self.n, self.text(a))
        return int(q[0])
    def parse(self, expression):
        p=s.Poly(s.sympify(expression),x)
        out=self.K.zero
        for (k,),c in p.terms():
            out+=self.K.convert(c)*self.root(k)
        return out

def exact_sign(expr):
    expr = s.simplify(expr)
    if expr == 0:
        return 0
    if expr.is_positive is True:
        return 1
    if expr.is_negative is True:
        return -1
    return int(s.sign(s.polys.numberfields.to_number_field(expr)))

def su2(k, genus_max=5):
    F = Cyclo(4*(k+2))
    dims = [F.qint(j+1,k+2) for j in range(k+1)]
    squares = [d*d for d in dims]
    D = sum(squares,F.K.zero)
    spins = [F.root(j*(j+2)) for j in range(k+1)]
    assert sum((squares[j]*spins[j] for j in range(k+1)),F.K.zero) * sum(
        (squares[j]*F.conjugate(spins[j]) for j in range(k+1)),F.K.zero) == D
    gsd = [F.integer(D**(g-1)*sum((v**(1-g) for v in squares),F.K.zero))
           for g in range(1,genus_max+1)]
    return F,dims,spins,D,gsd

def su3(k, genus_max=4):
    # h_(a,b)=(a²+b²+ab+3a+3b)/(3(k+3)).
    F = Cyclo(6*(k+3))
    labels = [(a,b) for a in range(k+1) for b in range(k+1-a)]
    dims = [F.qint(a+1,k+3)*F.qint(b+1,k+3)*F.qint(a+b+2,k+3)
            /F.qint(2,k+3) for a,b in labels]
    squares = [d*d for d in dims]
    D = sum(squares,F.K.zero)
    spins = [F.root(2*(a*a+b*b+a*b+3*a+3*b)) for a,b in labels]
    assert sum((v*t for v,t in zip(squares,spins)),F.K.zero) * sum(
        (v*F.conjugate(t) for v,t in zip(squares,spins)),F.K.zero) == D
    gsd = [F.integer(D**(g-1)*sum((v**(1-g) for v in squares),F.K.zero))
           for g in range(1,genus_max+1)]
    return F,labels,dims,spins,D,gsd
