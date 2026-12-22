"""From re-marking of signed periods to normalized torus matrices. No seed S, T as input."""
import budget
from collections import deque,Counter
from itertools import permutations,product,combinations_with_replacement
from functools import lru_cache
import json
from pathlib import Path
from flint import fmpq_poly as P
out=Path('results/r9')
x=P([0,1]);mod=x**96-x**48+1
@lru_cache(None)
def z(i):return x**(i%288)%mod
def adj(v):return sum((q*z(-i) for i,q in enumerate(v.coeffs()) if q),P(0))
def mul(*args):
    p=P(1)
    for a in args:p=p*a%mod
    return p
def pack(v):return [[j,int(q.p),int(q.q)] for j,q in enumerate(v.coeffs()) if q]
r2=z(36)+z(-36);r3=z(24)+z(-24)
def root(n):return {1:P(1),2:r2,3:r3,6:mul(r2,r3)}[n]
E=(0,1,2);R=(1,2,0);I=range(3);allg=list(permutations(E))
def inv(a):return tuple(a.index(j) for j in I)
def compose(a,b):return tuple(a[j] for j in b)
def power(a,n):return E if n%6==0 else compose(a,power(a,n%6-1))
def order(a):return next(n for n in [1,2,3] if power(a,n)==E)
def times(A,B):
    a,b,c,d=A;e,f,g,h=B
    return a*e+b*g,a*f+b*h,c*e+d*g,c*f+d*h
def inverse(A):
    a,b,c,d=A
    assert a*d-b*c==1
    return d,-b,-c,a
base=(1,0,0,1)
# Matrices in direct lattice coordinates, applied in word order.
gen={'S':(0,-1,1,0),'T':(1,1,0,1),'t':(1,-1,0,1)}
@lru_cache(None)
def word(A):
    todo=deque([(base,'')]);seen={base}
    while todo:
        m,s=todo.popleft()
        if m==A:return s
        assert len(s)<=12
        for k,v in gen.items():
            n=times(v,m)
            if n not in seen:seen.add(n);todo.append((n,s+k))
def components(g,h):
    assert compose(g,h)==compose(h,g)
    pieces={}
    for i in I:
        orbit=tuple(sorted({power(g,a)[power(h,b)[i]] for a,b in product(I,repeat=2)}))
        n=next(j for j in (1,2,3) if power(g,j)[i]==i)
        m=len(orbit)//n
        k=next(j for j in range(n) if power(g,j)[power(h,m)[i]]==i)
        pieces[orbit]=(n,k,0,m)
    return dict(sorted(pieces.items()))
spin=((1,1),(1,0),(0,1))
def action(A,s):
    a,b=s;phase=0
    for letter in word(A):
        if letter=='S':a,b=b,a
        else:
            # pi*B_2(alpha)/2 in multiples of 2pi/288
            phase+=(1 if letter=='T' else -1)*(12 if a==0 else -6)
            b=(b-a)%2
    l,k,m,n=A
    assert (a,b)==((n*s[0]-m*s[1])%2,(-k*s[0]+l*s[1])%2)
    return (a,b),phase%288
def move(s,letter):
    g,h,u=s
    G,H=(inv(h),g) if letter=='S' else (g,compose(inv(g),h))
    old=components(g,h);new=components(G,H)
    assert list(old)==list(new)
    v=[];t=0
    for (o,B),a in zip(old.items(),u):
        n,k,_,m=new[o]
        raw=times((m,-k,0,n),times(gen[letter],B))
        assert all(j%(m*n)==0 for j in raw)
        A=tuple(j//(m*n) for j in raw)
        assert times(new[o],A)==times(gen[letter],B)
        b,q=action(A,a);v.append(b);t+=q
    return (G,H,tuple(v)),t%288
def rotate(s,l):
    g,h,u=s;C=components(g,h)
    D={tuple(sorted(l[i] for i in o)):v for o,v in zip(C,u)}
    G,H=[compose(l,compose(b,inv(l))) for b in (g,h)]
    return G,H,tuple(D[o] for o in components(G,H))
def check(h):
    G=[E,R,inv(R)] if h==3 else allg
    raw=[(g,t,u) for g,t in product(G,repeat=2) if compose(g,t)==compose(t,g)
         for u in product(spin,repeat=len(components(g,t)))]
    ids={s:i for i,s in enumerate(raw)}
    orbits={min(rotate(s,k) for k in G) for s in raw}
    def transport(letter):
        return [(ids[r],t) for r,t in [move(s,letter) for s in raw]]
    S,T=transport('S'),transport('T')
    for i in range(len(raw)):
        def walk(w):
            j=i;q=0
            for a in w:
                j,p=a[j];q+=p
            return j,q%288
        assert walk([S]*4)==(i,0) and walk([S,T]*3)==walk([S]*2)
    print('order, raw states, invariant states',h,len(raw),len(orbits),'S4 and (TS)^3 ok')
    # Diagonalize horizontal antiperiodic sign doublet. The only periodic state stands alone.
    J='Ips'
    def mix(i,s):
        if i==2:return P(int(s==(0,1)))
        return (r2/2)*((1 if s[1] else (-1)**i) if s[0] else 0)
    w=[-6,138,12] # diagonalizing the two-cycle of T and its fixed point
    for i,s in product(I,spin):
        u,t=action(gen['T'],s)
        assert mul(z(t),mix(i,s))==mul(z(w[i]),mix(i,u))
    U={};tw={}
    def put(name,t,vector):
        assert name not in U
        U[name]={i:a for i,a in vector.items() if a}
        tw[name]=(t+18)%288
    for triple in product(I,repeat=3):
        orbit={tuple(triple[g[j]] for j in I) for g in G}
        if triple!=min(orbit):continue
        d=h//len(orbit)
        for k in range({1:1,2:2,3:3,6:3}[d]):
            def char(g):
                if d==3:return z(96*k*g[0])
                if d==6 and k==2:return P({1:2,2:0,3:-1}[order(g)])
                return P(-1 if k and order(g)==2 else 1)
            name=('O'+''.join(J[i] for i in triple) if d==1 else 'D0'+J[triple[0]]+str(k)) if h==3 else (
                 'U'+''.join(J[i] for i in triple)+'+-v'[k])
            v={}
            for a in orbit:
                for r,(g,b,u) in enumerate(raw):
                    if g!=E or tuple(a[b[j]] for j in I)!=a:continue
                    # If h in the stabilizer, the label is constant on each h orbit.
                    v[r]=v.get(r,P(0))+mul(root(h)/h,char(b),*(mix(a[o[0]],s) for o,s in zip(components(g,b),u)))
            put(name,sum(w[i] for i in triple),v)
    for anchor in ([R,inv(R)] if h==3 else [(1,0,2),R]):
        n=order(anchor);conj={compose(b,compose(anchor,inv(b))) for b in G}
        for i,j,k in product(I,I if n==2 else [0],range(n)):
            y=(w[i]+288*k*anchor[0])//n if h==3 else (w[i]+288*k)//n
            name=('D'+str(anchor[0])+J[i]+str(k)) if h==3 else (
                 ('T'+J[i]+J[j] if n==2 else 'C'+J[i])+str(k))
            v={}
            for r,(g,b,u) in enumerate(raw):
                if g not in conj:continue
                l=next(q for q in range(n) if b==power(g,-q))
                v[r]=mul(root(h)/h,z(-y*l),*(mix(i if len(o)>1 else j,s)
                      for o,s in zip(components(g,b),u)))
            put(name,y+(w[j] if n==2 else 0),v)
    names=list(U)
    assert len(names)==len(orbits)
    for a,v in U.items():
        assert all(v.get(r,P(0))==v.get(ids[rotate(s,l)],P(0)) for r,s in enumerate(raw) for l in G)
        assert all(mul(v[r],z(p))==mul(v.get(u,P(0)),z(tw[a]-18)) for r,(u,p) in enumerate(T) if r in v)
    def dot(v,w):
        return sum((mul(adj(v[i]),w[i]) for i in v.keys()&w.keys()),P(0))
    assert all(dot(U[a],U[b])==int(a==b) for a,b in product(names,repeat=2))
    A={b:{S[r][0]:mul(z(S[r][1]),q) for r,q in U[b].items()} for b in U}
    mat={(a,b):dot(U[a],A[b]) for a,b in product(names,repeat=2)}
    assert all(mat[a,b]==mat[b,a] for a,b in mat)
    assert mat[names[0],names[0]]==P(1)/(8*h)
    print('exact invariant isometry, diagonal twists, symmetric S, total D',8*h)
    # Only here open any historical inputs.
    if h==3:
        ref=json.loads(Path('results/r6/c83_modular.json').read_bytes())
        def decode(v):return sum((z(2*i)*p/q for i,(p,q) in enumerate(v)),P(0))
        SS=[[decode(v) for v in row] for row in ref['S_z144']]
        TT=[2*i for i in ref['twist_z144']]
    else:
        ref=json.loads(Path('results/r8/c113_cover.json').read_bytes())
        SS=[[sum((z(i)*p/q for i,p,q in v),P(0)) for v in row] for row in ref['S']]
        TT=ref['twist']
    labels=ref['labels']
    assert set(labels)==set(names),(set(labels)-set(names),set(names)-set(labels))
    assert TT==[tw[a] for a in labels]
    for i,a in enumerate(labels):
        for j,b in enumerate(labels):
            assert SS[i][j]==mat[a,b],(a,b,SS[i][j],mat[a,b])
    print('matches every labelled S and twist entry',len(labels)**2,len(TT))
    data=dict(order=288,raw=raw,S_action=S,T_action=T,framing=18,labels=labels,
              basis=[[[i,pack(a)] for i,a in U[n].items()] for n in labels],
              S=[[pack(mat[a,b]) for b in labels] for a in labels],twist=[tw[a] for a in labels])
    (out/('c98_torus.json' if h==3 else 'c113_torus.json')).write_text(json.dumps(data,separators=(',',':'))+'\n')
check(3)
check(6)
