"""Independent microscopic reconstruction utilities. Real field Q(t), complex pairs.
Clock labels are global indices within a cell, -1 denotes a vacant site.
No Round 1/2 code, circuit files or verifier data imported."""
from itertools import product, combinations
from collections import defaultdict, Counter
from pathlib import Path
import json
from flint import fmpq_poly as Poly
T=Poly([0,1])
mod=T**4+T**2-1
def poly(x):return x if isinstance(x,Poly) else Poly([x])
def inverse(a):
    g,b,_=a.xgcd(mod)
    assert g==1
    return b%mod
class Z:
    __slots__=('r','i')
    def __init__(self,r=0,i=0):self.r,self.i=poly(r)%mod,poly(i)%mod
    def __add__(s,a):
        if not isinstance(a,Z):a=Z(a)
        return Z(s.r+a.r,s.i+a.i)
    __radd__=__add__
    def __neg__(s):return Z(-s.r,-s.i)
    def __sub__(s,a):return s+(-a)
    def __rsub__(s,a):return -s+a
    def __mul__(s,a):
        if not isinstance(a,Z):return Z(s.r*a,s.i*a)
        return Z(s.r*a.r-s.i*a.i,s.r*a.i+s.i*a.r)
    __rmul__=__mul__
    def __truediv__(s,a):
        if isinstance(a,int):return Z(s.r/a,s.i/a)
        return s*inverse(a)
    def bar(s):return Z(s.r,-s.i)
    def __eq__(s,a):
        if not isinstance(a,Z):a=Z(a)
        return s.r==a.r and s.i==a.i
    def __bool__(s):return bool(s.r or s.i)
    def irrational(s):return max(s.r.degree(),s.i.degree())>0
    def raw(s):return [[str(x) for x in y.coeffs()] for y in (s.r,s.i)]
ii=Z(0,1)
def mat(n,fn):return [[Z()+fn(i,j) for j in range(n)] for i in range(n)]
def ident(n):return mat(n,lambda i,j:int(i==j))
def diag(v):return mat(len(v),lambda i,j:v[i] if i==j else 0)
def perm(v):return mat(len(v),lambda i,j:int(i==v[j]))
def scale(a,x):return [[y*x for y in row] for row in a]
def plus(a,b):return [[x+y for x,y in zip(u,v)] for u,v in zip(a,b)]
def adj(a):return [[x.bar() for x in row] for row in zip(*a)]
def mul(a,b):
    return [[sum((x*y for x,y in zip(u,v) if x and y),Z()) for v in zip(*b)] for u in a]
def kron(a,b):
    return [[x*y for x in u for y in v] for u in a for v in b]
def irr(a):return any(x.irrational() for row in a for x in row)
def raw(a):return {f'{i},{j}':x.raw() for i,row in enumerate(a) for j,x in enumerate(row) if x}
def conjugate(w,a,n):return scale(mul(mul(w,a),adj(w)),Z(1)/n)
def table(a):
    return [[(i,x.r) for i,x in enumerate(col) if x and not x.i] for col in zip(*a)]
class Walk:
    def __init__(self,name,dims,groups,links,lockends):
        self.name=name
        self.dims=dims
        self.groups=groups
        self.index={p:i for i,g in enumerate(groups) for p in g}
        self.terms=[]
        self.count=Counter()
        self.irrat=[]
        self.labels={}
        self.tree=[]
        self.locks=lockends
        m=len(self.index)
        assert m==sum(map(len,groups)) and set(self.index)==set(range(m))
        assert all(0<len(g)<=3 for g in groups)
        self.w={k:ident(n) for k,n in dims.items()}
        self.norm=defaultdict(lambda:1)
        self.parent={}
        # Write out all square contributions as constant, single, and pair terms
        # on sites. Each factor is a binary support projector.
        self.square(-1,[('c'+str(j),list(g),1) for j,g in enumerate(groups)])
        for role,end in enumerate(lockends,1):
            self.square(0,[('t'+str(role),[role],1)]+[
                ('c'+str(j),[k for k in g if k>=end],-1)
                for j,g in enumerate(groups) if max(g)>=end])
        for u,v in links:
            i,j=self.index[u],self.index[v]
            r='1/3' if v<=lockends[-1] else '1'
            if v in lockends:
                assert i==j
                l=lockends.index(v)+1
                self.put('reservation',['c'+str(i),'t'+str(l)],joint=[[u,0],[v,l]],ratio=r)
            else:
                assert i!=j
                self.put('transfer',['c'+str(i),'c'+str(j)],joint=[[u,-1],[-1,v]],ratio=r)
            self.edge(u,v)
    def put(self,kind,support,**kw):
        assert len(support)==len(set(support))<=2
        self.terms.append(dict(kind=kind,support=support,**kw))
        self.count[kind]+=1
    def square(self,c,items):
        if c:self.put('scalar',[],factor=c*c)
        for site,ls,x in items:self.put('density',[site],levels=[ls],factor=x*x+2*c*x)
        for (j,p,x),(k,q,y) in combinations(items,2):
            self.put('density',[j,k],levels=[p,q],factor=2*x*y)
        # Verify the multilinear expansion at zero and on all singletons and pairs.
        for r in range(3):
            for bits in combinations(items,r):
                v=[x for _,_,x in bits]
                assert (c+sum(v))**2==c*c+sum(x*x+2*c*x for x in v)+sum(2*x*y for x,y in combinations(v,2))
    def edge(self,u,v,closing=False):
        # Every edge preserves particle number. Ownership changes only on the
        # one incidence physically incremented by the edge.
        for l in self.locks:assert (v>=l)-(u>=l)==int(v==l and u<l)
        if not closing:
            assert v not in self.parent
            self.parent[v]=u
    def site(self,u,v):
        assert self.index[u]==self.index[v]
        self.edge(u,v)
        return 'c'+str(self.index[u])
    def gate(self,u,v,c,subset,k,b):
        site=self.site(u,v)
        n,m=self.dims[c],self.dims[k]
        assert c!=k and adj(b)==b and mul(b,b)==ident(m)
        P=diag([int(x in subset) for x in range(n)])
        a=plus(ident(n),scale(P,-2))
        wc,wk=self.w[c],self.w[k]
        nc,nk=self.norm[c],self.norm[k]
        A=conjugate(wc,a,nc)
        B=conjugate(wk,b,nk)
        assert mul(A,A)==ident(n) and mul(B,B)==ident(m)
        # The files store numerator matrices of -|v><u| D/sqrt(2)+h.c.
        self.put('ends',[site],levels=[u,v])
        for key,D in ((c,A),(k,scale(B,ii))):
            self.put('hop',[site,key],uv=[u,v],D=raw(D))
            if irr(D):self.irrat.append([u,v,key])
        M=plus(kron(A,ident(m)),kron(ident(n),scale(B,ii)))
        assert mul(adj(M),M)==scale(ident(n*m),2)
        self.w[c]=mul(wc,plus(ident(n),scale(P,ii-1)))
        self.w[k]=mul(wk,plus(ident(m),scale(b,ii)))
        self.norm[k]*=2
        # Recover the logical gate from the *microscopic* bond and new frames.
        C=scale(mul(adj(kron(self.w[c],self.w[k])),mul(M,kron(wc,wk))), Z(1)/(2*nc*nk))
        want=plus(kron(plus(ident(n),scale(P,-1)),ident(m)),kron(P,b))
        assert C==want and mul(C,C)==ident(n*m)
        if c.startswith('a'):
            assert all(not A[i][j] for i,j in product(range(n),repeat=2) if i!=j)
        assert not k.startswith('a')
        self.labels[v]=(c,k,m,table(C))
    def reset(self,u,v,k,b,prev,n):
        # Single-wire undo of the TARGET frame factor, not the logical gate.
        # Actual transition is D/sqrt(2). Both identities include the norm 2.
        D=conjugate(prev,plus(ident(4),scale(b,-ii)),n)
        assert mul(adj(D),D)==scale(ident(4),2)
        assert mul(D,self.w[k])==scale(prev,2)
        self.put('ends',[self.site(u,v)],levels=[u,v])
        self.put('hop',['c'+str(self.index[u]),k],uv=[u,v],D=raw(D))
        if irr(D):self.irrat.append([u,v,k])
        self.w[k],self.norm[k]=prev,n
    def test(self,loc,k,Q):
        n=self.dims[k]
        assert adj(Q)==Q and mul(Q,Q)==Q
        w,h=self.w[k],self.norm[k]
        success=conjugate(w,Q,h)
        D=plus(ident(n),scale(success,-1))
        assert mul(D,D)==D and adj(D)==D
        self.put('test',['c'+str(self.index[loc]),k],level=loc,failure=raw(D))
        if irr(D):self.irrat.append([loc,loc,k])
        recovered=conjugate(adj(w),plus(ident(n),scale(D,-1)),h)
        assert recovered==Q
        return recovered
    def finish(self):
        assert set(self.parent)==set(self.index)-{0}
        for v in self.parent:
            p=v
            for _ in range(len(self.index)):
                if p==0:break
                p=self.parent[p]
            assert p==0
        print(self.name,len(self.groups),'clock sites',len(self.index),'positions',dict(self.count))
        print('Hop and test matrices outside Q(i) after rephasing',len(self.irrat),self.irrat,
              'additional character matrices', self.count['character'])
        path=Path('results/r3_'+self.name+'_terms.json')
        path.write_text(json.dumps(dict(dimensions=self.dims,clock=self.groups,entries=self.terms,
                                        algebraic=self.irrat),separators=(',',':'))+'\n')
