"""Exact simply connected WZW dimensions/twists from root data.

Cyclotomic arithmetic is in Q[z]/Phi_L(z), using FLINT. Arb intervals select
the positive embedding and certify strict comparisons between unequal dims.
Existence is the standard integrable affine Lie algebra construction; this
does not reconstruct associators or assert the global form SO vs Spin.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json, math, pathlib
import sympy as sp
from flint import fmpq_poly as Poly, arb, ctx

ROOT=pathlib.Path(__file__).resolve().parents[1]
ctx.prec=192

def roots(kind,n):
    if kind=='G':
        gram=sp.Matrix([[sp.Rational(2,3),-1],[-1,2]])
    else:
        m=n+1 if kind=='A' else (8 if kind=='E' else n)
        if kind=='F': m=4
        e=[sp.eye(m).row(i) for i in range(m)]
        if kind=='A': simple=[e[i]-e[i+1] for i in range(n)]
        elif kind in ['B','C']:
            simple=[e[i]-e[i+1] for i in range(n-1)]+[e[-1]*(2 if kind=='C' else 1)]
        elif kind=='D': simple=[e[i]-e[i+1] for i in range(n-1)]+[e[-2]+e[-1]]
        elif kind=='F': simple=[e[1]-e[2],e[2]-e[3],e[3],(e[0]-e[1]-e[2]-e[3])/2]
        elif kind=='E':
            simple=[(e[0]+e[7]-sum(e[1:7],sp.zeros(1,8)))/2,e[0]+e[1],e[1]-e[0]]
            simple += [e[i]-e[i-1] for i in range(2,7)]
            simple=simple[:n]
        mat=sp.Matrix.vstack(*simple)
        gram=mat*mat.T/(2 if kind=='C' else 1)
    n=gram.rows
    gram=[[F(gram[i,j]) for j in range(n)] for i in range(n)]
    basis=[tuple(int(i==j) for j in range(n)) for i in range(n)]
    seen=set(basis); todo=basis[:]
    while todo:
        a=todo.pop()
        for i in range(n):
            c=2*sum(a[j]*gram[j][i] for j in range(n))/gram[i][i]
            assert c.denominator==1
            b=list(a); b[i]-=int(c); b=tuple(b)
            if b not in seen: seen.add(b); todo.append(b)
    positive=sorted(a for a in seen if min(a)>=0)
    theta=max(positive,key=lambda a:sum(a))
    comarks=[int(theta[i]*gram[i][i]/2) for i in range(n)]
    assert all(comarks)
    sm=sp.Matrix(gram); d=sp.diag(*[sp.Rational(gram[i][i]/2) for i in range(n)])
    wg=d*sm.inv()*d
    wg=[[F(wg[i,j]) for j in range(n)] for i in range(n)]
    return positive,gram,wg,comarks

class Cyclo:
    def __init__(self,L):
        self.L=L; x=sp.Symbol('x')
        self.mod=Poly([int(v) for v in reversed(sp.Poly(sp.cyclotomic_poly(L,x),x).all_coeffs())])
        self.powers=[Poly([1])]
        for j in range(1,L): self.powers.append(self.powers[-1]*Poly([0,1])%self.mod)
    def mul(self,a,b): return a*b%self.mod
    def inv(self,a):
        g,s,t=a.xgcd(self.mod)
        assert g==1
        return s%self.mod
    def power(self,a,n):
        if n<0: return self.power(self.inv(a),-n)
        result=Poly([1])
        while n:
            if n&1: result=self.mul(result,a)
            n//=2
            if n: a=self.mul(a,a)
        return result
    def diff(self,t): return self.powers[t%self.L]-self.powers[-t%self.L]

def enc(poly): return [str(x) for x in poly.coeffs()]
def aF(f): return arb(f.numerator)/f.denominator

def make(kind,n,k):
    pos,gram,wg,marks=roots(kind,n)
    h=1+sum(marks); kap=k+h
    weights=[a for a in product(*[range(k//v+1) for v in marks]) if sum(x*v for x,v in zip(a,marks))<=k]
    def dotroot(a,r): return sum((a[i]+1)*r[i]*gram[i][i]/2 for i in range(n))
    denargs=[dotroot([0]*n,r)/kap for r in pos]
    numerargs=[[dotroot(a,r)/kap for r in pos] for a in weights]
    L=math.lcm(4,*[2*x.denominator for x in denargs],*[2*x.denominator for row in numerargs for x in row])
    field=Cyclo(L); denom=Poly([1])
    for x in denargs: denom=field.mul(denom,field.diff(int(L*x/2)))
    dinv=field.inv(denom)
    dims=[]; balls=[]; twists=[]
    for a,args in zip(weights,numerargs):
        poly=Poly([1]); val=arb(1)
        for x,y in zip(args,denargs):
            poly=field.mul(poly,field.diff(int(L*x/2)))
            val*= (arb.pi()*aF(x)).sin()/(arb.pi()*aF(y)).sin()
        dims.append(field.mul(poly,dinv)); balls.append(val)
        conformal=sum(F(a[i])*(a[j]+2)*wg[i][j] for i in range(n) for j in range(n))/(2*kap)
        twists.append(conformal%1)
    assert dims[0]==1
    delta=sum((field.mul(d,d) for d in dims),Poly([]))
    dball=sum((v*v for v in balls),arb(0))
    imax=max(range(len(dims)),key=lambda i:float(balls[i]))
    for i,d in enumerate(dims):
        assert d==dims[imax] or balls[imax]>balls[i], (kind,n,k,i,'uncertified maximum')
    inv=sum(d==1 for d in dims)
    genus=[]
    for genus_no in [2,3]:
        ans=sum((field.power(field.mul(delta,field.inv(field.mul(d,d))),genus_no-1) for d in dims),Poly([]))
        assert ans.degree()==0 and ans[0].denominator==1, (kind,n,k,genus_no,ans)
        genus.append(int(ans[0]))
    num_roots=2*len(pos); c=F(k*(num_roots+n),kap)%8
    N=math.lcm(*[t.denominator for t in twists])
    row=dict(id=f'WZW_{kind}{n}_{k}', family='WZW', realization='integrable affine Lie algebra, simply connected form',
             lie_type=f'{kind}{n}',level=k,rank=len(weights),invertibles=inv,twist_order=N,fs_exponent=N,
             dimension_field_presentation={'conductor_containing_field':L,'generator':'z=exp(2*pi*i/L)','modulus':'Phi_L(z)'},
             dimensions=[enc(d) for d in dims],weights=weights,twists=[str(t) for t in twists],
             global_dimension=enc(delta),dmax=enc(dims[imax]),dmax_weight=weights[imax],
             global_dimension_ball=str(dball),dmax_ball=str(balls[imax]),
             global_dimension_approx=float(dball),dmax_approx=float(balls[imax]),
             central_charge_mod8=str(c),adjoint_dimension=enc(delta/inv),universal_grading_order=inv,
             invertible_exponent=(2 if kind=='D' and n%2==0 and inv==4 else inv),modular=True,
             z_genus={'1':len(weights),'2':genus[0],'3':genus[1]},
             boundary_count=None,fusion_subcategory_count=None,galois_orbits=None,max_fusion_multiplicity=None,
             linear_T_conductor=math.lcm(*[(t-F(k*(num_roots+n),kap)/24).denominator for t in twists]),
             exactness='cyclotomic polynomial arithmetic; Arb-certified positive maximum',
             higher_central_charges={'formula':'xi_m=tau_m/abs(tau_m), tau_m=sum_i d_i^2 exp(2*pi*i*m*twists_i); undefined if tau_m=0'},
             lens_spaces={'convention':'RT(S3)=Delta^(-1/2); for p>0, RT(L(p,1))=exp(-2*pi*i*c/8)*tau_p/Delta','parameters':[1,2,3,4,5,6]})
    if kind=='A' and n==1:
        m=k+2; units=[a for a in range(1,4*m) if math.gcd(a,4*m)==1]
        remaining=set(range(1,m)); count=0
        while remaining:
            x=min(remaining); orbit={min(a*x%(2*m),(-a*x)%(2*m)) for a in units}
            remaining-=orbit; count+=1
        row['galois_orbits']=count
        row['max_fusion_multiplicity']=1
        row['fusion_subcategory_count']=2 if k==1 else (3 if k==2 else 4)
    return row

def main():
    configs=[]
    for n in range(1,7): configs += [('A',n,k) for k in range(1,13 if n==1 else 6)]
    for n in range(2,5): configs += [('B',n,k) for k in range(1,5)]
    for n in range(2,5): configs += [('C',n,k) for k in range(1,5)]
    for n in range(4,7): configs += [('D',n,k) for k in range(1,4)]
    configs += [('G',2,k) for k in range(1,7)]
    configs += [('F',4,k) for k in range(1,5)]
    configs += [('E',n,k) for n in range(6,9) for k in range(1,4)]
    dest=ROOT/'results'/'wzw.jsonl'
    done=set()
    if dest.exists(): done={json.loads(x)['id'] for x in dest.read_text().splitlines()}
    for kind,n,k in configs:
        if f'WZW_{kind}{n}_{k}' in done: continue
        row=make(kind,n,k)
        with dest.open('a') as f: f.write(json.dumps(row)+'\n')
        print(row['id'],row['rank'],row['global_dimension_approx'],flush=True)

if __name__=='__main__': main()
