"""Certify signs in the physical real embedding by rational root isolation."""
from functools import lru_cache
import sympy as s
from exact import x
t=s.Symbol('t')

@lru_cache(None)
def real_poly(n):
    if n==1:return s.Poly(t-2,t)
    if n==2:return s.Poly(t+2,t)
    res=s.resultant(s.cyclotomic_poly(n,x),x*x-t*x+1,x)
    return s.Poly(res,t).sqf_part().monic()

class OrderedReal:
    def __init__(self,F):
        self.F=F;self.p=real_poly(F.n);self.cache={};self.bits=12
        self.interval=self.p.intervals(eps=s.Rational(1,2**self.bits))[-1][0]
    def sign(self,a):
        F=self.F
        if a==F.K.zero:return 0
        key=tuple(a.to_list())
        if key in self.cache:return self.cache[key]
        if len(key)==1:return 1 if key[0]>0 else -1
        assert F.conjugate(a)==a,'Non-real input to ordered cyclotomic field'
        deg=len(key)-1
        q=s.Poly(sum(s.Rational(c.numerator,c.denominator)*s.chebyshevt(deg-i,t/2)
                     for i,c in enumerate(key)),t).rem(self.p)
        assert not q.is_zero
        while True:
            lo,hi=self.interval;L=U=s.Rational(0)
            for c in q.all_coeffs():
                vals=(L*lo,L*hi,U*lo,U*hi)
                L=min(vals)+c;U=max(vals)+c
            if L>0 or U<0:
                ans=1 if L>0 else -1;self.cache[key]=ans;return ans
            self.bits*=2
            assert self.bits<=768,'Sign isolation needs unexpected precision'
            if lo==hi:raise AssertionError('Zero value inconsistent with cyclotomic nonzero')
            self.interval=self.p.refine_root(lo,hi,eps=s.Rational(1,2**self.bits))
