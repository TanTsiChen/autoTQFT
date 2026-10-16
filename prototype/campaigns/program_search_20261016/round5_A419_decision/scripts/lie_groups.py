"""Small Lie-type and affine semilinear groups, by exact permutation actions."""
from itertools import product
from math import gcd
import sys
import sympy as sp
from common import save, group_row
from groups import closure, conjugacy


class Field:
    def __init__(self,q):
        self.q=q;p,e=next(iter(sp.factorint(q).items()));self.p,self.e=int(p),int(e)
        self.digits=[tuple((a//p**i)%p for i in range(e)) for a in range(q)]
        self.add=[[sum(((x+y)%p)*p**i for i,(x,y) in enumerate(zip(self.digits[a],self.digits[b]))) for b in range(q)] for a in range(q)]
        self.neg=[sum((-x%p)*p**i for i,x in enumerate(v)) for v in self.digits]
        x=sp.Symbol('x')
        if e==1:poly=[0,1]
        else:
            poly=next(list(c)+[1] for c in product(range(p),repeat=e) if c[0] and sp.Poly(x**e+sum(c[i]*x**i for i in range(e)),x,modulus=p).is_irreducible)
        self.polynomial=poly
        def multiply(a,b):
            c=[0]*(2*e-1)
            for i,u in enumerate(self.digits[a]):
                for j,v in enumerate(self.digits[b]):c[i+j]=(c[i+j]+u*v)%p
            for k in range(2*e-2,e-1,-1):
                for j in range(e):c[k-e+j]=(c[k-e+j]-c[k]*poly[j])%p
            return sum(c[i]*p**i for i in range(e))
        self.mul=[[multiply(a,b) for b in range(q)] for a in range(q)]
        self.inv=[0]+[self.pow(a,q-2) for a in range(1,q)]
        primes=list(sp.factorint(q-1))
        self.primitive=next(a for a in range(1,q) if all(self.pow(a,(q-1)//r)!=1 for r in primes))
        assert all(self.mul[a][self.inv[a]]==1 for a in range(1,q))

    def pow(self,a,n):
        b=1
        while n:
            if n&1:b=self.mul[b][a]
            a=self.mul[a][a];n//=2
        return b

    def sum(self,xs):
        out=0
        for x in xs:out=self.add[out][x]
        return out

    def canon(self,v):
        a=next(x for x in v if x)
        return tuple(self.mul[x][self.inv[a]] for x in v)

    def projective(self,n):
        return [(0,)*i+(1,)+v for i in range(n) for v in product(range(self.q),repeat=n-i-1)]

    def matvec(self,A,v):
        return tuple(self.sum(self.mul[a][b] for a,b in zip(row,v)) for row in A)


def count(name,gs,expected):
    els=closure(gs);assert len(els)==expected,(name,len(els),expected)
    k,sizes=conjugacy(els,gs)
    row=group_row(name,expected,k,'EXACT_COMPUTED_PERMUTATION_ORBITS',
                  generators=[list(g) for g in gs],class_sizes=sizes)
    print(name,expected,k,flush=True)
    return row


def linear_groups():
    rows=[]
    for q in [2,3,4,5,7,8,9,11,13,16,17,19,23,25,27,32,49]:
        f=Field(q);points=list(range(q+1))
        gs=[bytes([f.add[x][a] for x in range(q)]+[q]) for a in [f.p**i for i in range(f.e)]]
        gs.append(bytes([q]+[f.neg[f.inv[x]] for x in range(1,q)]+[0]))
        row=count(f'PSL(2,{q})',gs,q*(q*q-1)//gcd(2,q-1));rows.append(row)
        assert row['classes']==(q+1 if q%2==0 else (q+5)//2)
        if f.e>1:
            gs2=gs+[bytes([f.pow(x,f.p) for x in range(q)]+[q])]
            rows.append(count(f'PSL(2,{q}):{f.e} field',gs2,row['order']*f.e))
        if q%2:
            gs3=gs+[bytes([f.mul[x][f.primitive] for x in range(q)]+[q])]
            rows.append(count(f'PGL(2,{q})',gs3,q*(q*q-1)))
    for q in [2,3,4,5]:
        f=Field(q);points=f.projective(3);idx={v:i for i,v in enumerate(points)};gs=[]
        for i,j in [(0,1),(1,2),(2,0)]:
            for t in [f.p**a for a in range(f.e)]:
                A=[[int(a==b) for b in range(3)] for a in range(3)];A[i][j]=t
                gs.append(bytes(idx[f.canon(f.matvec(A,v))] for v in points))
        rows.append(count(f'PSL(3,{q})',gs,q**3*(q**3-1)*(q*q-1)//gcd(3,q-1)))
    save('lie_linear.json',rows)
    return rows


def unitary_groups():
    rows=[]
    for q in [3,4,5]:
        f=Field(q*q)
        def herm(v,w):return f.sum(f.mul[f.pow(a,q)][b] for a,b in zip(v,w))
        points=[v for v in f.projective(3) if herm(v,v)==0];assert len(points)==q**3+1
        idx={v:i for i,v in enumerate(points)}
        alpha=next(a for a in range(1,q*q) if f.add[a][f.pow(a,q)]==0)
        target=q**3*(q**3+1)*(q*q-1)//gcd(3,q+1)
        gs=[];els=[bytes(range(len(points)))];seen=set(els)
        for w in points:
            g=[]
            for v in points:
                a=f.mul[alpha][herm(w,v)]
                y=tuple(f.add[x][f.mul[a][b]] for x,b in zip(v,w))
                g.append(idx[f.canon(y)])
            g=bytes(g)
            if g not in seen:
                gs.append(g);els=closure(gs);seen=set(els)
                if len(els)==target:break
        rows.append(count(f'PSU(3,{q})',gs,target))
    save('lie_unitary.json',rows);return rows


def suzuki8():
    f=Field(8);theta=4;c=f.primitive
    def U(a,b):
        at=f.pow(a,theta);at1=f.mul[a][at]
        return [[1,0,0,0],[a,1,0,0],[f.add[at1][b],at,1,0],
                [f.sum([f.mul[a][at1],f.mul[a][b],f.pow(b,theta)]),b,a,1]]
    W=[[int(i+j==3) for j in range(4)] for i in range(4)]
    ds=[f.pow(c,theta+1),c,f.inv[c],f.inv[f.pow(c,theta+1)]]
    D=[[ds[i] if i==j else 0 for j in range(4)] for i in range(4)]
    matrices=[U(1,0),U(0,1),D,W]
    pts=[(1,0,0,0)];idx={pts[0]:0}
    for v in pts:
        for A in matrices:
            w=f.canon(f.matvec(A,v))
            if w not in idx:idx[w]=len(pts);pts.append(w)
    assert len(pts)==65,len(pts)
    gs=[bytes(idx[f.canon(f.matvec(A,v))] for v in pts) for A in matrices]
    row=count('Sz(8)',gs,29120);assert row['classes']==11
    save('suzuki8.json',row);return row


def affine():
    rows=[]
    qs=sorted({p**e for p in sp.primerange(2,65) for e in range(1,7) if p**e<=64})
    for q in qs:
        f=Field(q)
        for m in sp.divisors(q-1):
            for d in sp.divisors(f.e):
                a=f.pow(f.primitive,(q-1)//m)
                gs=[bytes(f.add[x][t] for x in range(q)) for t in [f.p**i for i in range(f.e)]]
                gs += [bytes(f.mul[x][a] for x in range(q)),bytes(f.pow(x,f.p**d) for x in range(q))]
                els=closure(gs);k,sizes=conjugacy(els,gs)
                assert len(els)==q*m*f.e//d
                row=group_row(f'F_{q}:({m}:{f.e//d})',len(els),k,
                       'EXACT_AFFINE_SEMILINEAR_ACTION',field_polynomial=f.polynomial)
                assert row['candidate_pass'];rows.append(row)
    save('affine_semilinear.json',dict(rows=rows,maximum=max(rows,key=lambda r:r['log_ratio'])))
    print('Affine semilinear',len(rows),flush=True)


if __name__=='__main__':
    assert '<local-python-env>' in sys.executable
    affine()
    linear_groups()
    unitary_groups()
    suzuki8()
