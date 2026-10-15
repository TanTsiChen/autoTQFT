"""Exact all-genus checks; physical signs use rational root isolation.

The cyclotomic arithmetic is reused unchanged from round 1. Spectra are
Counters of positive bases with positive integer multiplicities. No decimal
value participates in a certificate.
"""
from pathlib import Path
from collections import Counter
from functools import cmp_to_key
import sys
import sympy as s
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'inputs/round1/scripts'))
from exact import Cyclo
from real_cyclo import OrderedReal


class FastOrderedReal(OrderedReal):
    """Same root-isolation proof, with precomputed reduced cos(k theta)."""
    def __init__(self,F):
        super().__init__(F)
        t=self.p.gen;d=self.p.degree()
        polys=[s.Poly(1,t),s.Poly(t/2,t)]
        for k in range(2,s.totient(F.n)):
            polys.append((s.Poly(t,t)*polys[-1]-polys[-2]).rem(self.p))
        self.cheb=[[s.QQ.convert(p.nth(j)) for j in range(d)] for p in polys]

    def sign(self,a):
        F=self.F
        if a==F.K.zero:return 0
        key=tuple(a.to_list())
        if key in self.cache:return self.cache[key]
        if len(key)==1:return 1 if key[0]>0 else -1
        assert F.conjugate(a)==a
        coeff=[s.QQ.zero]*self.p.degree()
        for k,c in enumerate(reversed(key)):
            if c:
                coeff=[v+c*w for v,w in zip(coeff,self.cheb[k])]
        assert any(coeff)
        while True:
            lo,hi=map(s.QQ.convert,self.interval);L=U=s.QQ.zero
            for c in reversed(coeff):
                vals=(L*lo,L*hi,U*lo,U*hi);L=min(vals)+c;U=max(vals)+c
            if L>0 or U<0:
                ans=1 if L>0 else -1;self.cache[key]=ans;return ans
            self.bits*=2
            assert self.bits<=768
            self.interval=self.p.refine_root(*self.interval,eps=s.Rational(1,2**self.bits))


def spectrum(F, squares):
    total = sum(squares, F.K.zero)
    return Counter(total / q for q in squares)


def product(P, Q):
    out = Counter()
    for p, mp in P.items():
        for q, mq in Q.items():
            out[p*q] += mp*mq
    return out


def power(P, n, F):
    out = Counter({F.K.one: 1})
    for _ in range(n): out = product(out, P)
    return out


def moment(P, t, F):
    return sum((F.K.convert(m)*p**t for p, m in P.items()), F.K.zero)


def serial(P, F):
    return [{'base':F.text(p),'multiplicity':m} for p,m in sorted(P.items(),key=lambda x:F.text(x[0]))]


def certify(P, Q, F, O=None, prefix_limit=1024):
    O = O or FastOrderedReal(F)
    assert all(O.sign(p)>0 and m>0 for p,m in P.items())
    assert all(O.sign(q)>0 and m>0 for q,m in Q.items())
    if P==Q:
        return dict(status='PASS',method='identical moment sequences',tail_T=0,prefix=[],field_order=F.n)
    # Work with the factored exponential polynomial stored as P and Q.
    # The negative sum is computed by a sweep of the ordered supports.
    ps=sorted(P,key=cmp_to_key(lambda a,b:O.sign(a-b)))
    qs=sorted(Q,key=cmp_to_key(lambda a,b:O.sign(a-b)))
    u,v=ps[-1],qs[-1]
    if O.sign(u-v)>0:
        top=u*v;c=P[u]*Q[v]*(u-v)
        j=0;count=sum(Q.values());weight=sum((m*q for q,m in Q.items()),F.K.zero)
        B=F.K.zero;b=None
        for p in ps:
            while j<len(qs) and O.sign(qs[j]-p)<=0:
                q=qs[j];count-=Q[q];weight-=Q[q]*q;j+=1
            if count:
                B+=P[p]*(weight-count*p);b=p*v
        T=0;rhs=B
        if b is not None:
            assert O.sign(top-b)>0
            while O.sign(c-rhs)<0:
                T+=1;rhs*=b/top
                assert T<=prefix_limit
        prefix=[];failure=None
        for t in range(T):
            delta=moment(P,t+1,F)*moment(Q,t,F)-moment(P,t,F)*moment(Q,t+1,F)
            prefix.append(F.text(delta))
            if O.sign(delta)<0 and failure is None:failure=t+1
        return dict(status='FAIL' if failure else 'PASS',method='factored exponential polynomial; exact prefix and dominant-positive-tail',
                    tail_T=T,prefix=prefix,first_failing_g=failure,top=F.text(top),top_coefficient=F.text(c),
                    negative_max=F.text(b) if b is not None else None,negative_sum=F.text(B),tail_residual=F.text(c-rhs),
                    field_order=F.n,sign_polynomial=str(O.p.as_expr()),sign_interval=list(map(str,O.interval)))
    # Uncommon equal/reversed-leading-base case: combine coefficients exactly.
    coefficients={}
    for p,mp in P.items():
        for q,mq in Q.items():
            b=p*q
            coefficients[b]=coefficients.get(b,F.K.zero)+mp*mq*(p-q)
    coefficients={b:c for b,c in coefficients.items() if c!=F.K.zero}
    def max_exact(seq):
        it=iter(seq);value=next(it)
        for v in it:
            if O.sign(v-value)>0:value=v
        return value
    def finish(**kw):
        return dict(**kw, exponential_polynomial=[{'base':F.text(b),'coefficient':F.text(c)} for b,c in coefficients.items()],
                    field_order=F.n, sign_polynomial=str(O.p.as_expr()), sign_interval=list(map(str,O.interval)))
    if not coefficients: return finish(status='PASS',method='identical moment sequences',tail_T=0,prefix=[])
    top=max_exact(coefficients);c=coefficients[top]
    if O.sign(c)<0: return finish(status='FAIL-EVENTUALLY',method='negative leading coefficient')
    negatives=[(b,-c) for b,c in coefficients.items() if O.sign(c)<0]
    if not negatives: return finish(status='PASS',method='nonnegative grouped coefficients',tail_T=0,prefix=[])
    b=max_exact(b for b,c in negatives);B=sum((c for b,c in negatives),F.K.zero)
    T=0;rhs=B
    while O.sign(c-rhs)<0:
        rhs*=b/top;T+=1
        assert T<=prefix_limit,'No certificate within the stated computation bound'
    prefix=[]
    for t in range(T):
        delta=sum((c*b**t for b,c in coefficients.items()),F.K.zero)
        prefix.append(F.text(delta))
        if O.sign(delta)<0:
            return finish(status='FAIL',method='exact negative cross product',first_failing_g=t+1,prefix=prefix,
                          tail_T=T,top=F.text(top),top_coefficient=F.text(c),negative_max=F.text(b),negative_sum=F.text(B))
    return finish(status='PASS',method='finite exact prefix and dominant positive tail',tail_T=T,prefix=prefix,
                  top=F.text(top),top_coefficient=F.text(c),negative_max=F.text(b),negative_sum=F.text(B),tail_residual=F.text(c-rhs))


def record(name, family, P, Q, F, **kwargs):
    result=dict(name=name,family=family,parent_rank=sum(P.values()),child_rank=sum(Q.values()),
                parent_spectrum=serial(P,F),child_spectrum=serial(Q,F),**kwargs)
    result['Z_parent']=[F.text(moment(P,t,F)) for t in range(4)]
    result['Z_child']=[F.text(moment(Q,t,F)) for t in range(4)]
    result['cross_g1_to_g3']=[F.text(moment(P,t+1,F)*moment(Q,t,F)-moment(P,t,F)*moment(Q,t+1,F)) for t in range(3)]
    result['certificate']=certify(P,Q,F)
    return result
