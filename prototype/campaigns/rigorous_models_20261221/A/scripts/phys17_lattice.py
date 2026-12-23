"""Check support, sign rules, seams, three-plaquette cost and reference spokes."""
import measure
measure.begin()
from itertools import product,combinations
from collections import Counter
from flint import nmod_mat
from sympy import Matrix,ones,eye,diag,sqrt,simplify
S=(-1,1)
count=0
for bits in product(S,repeat=4):
    a,b,c,d=bits
    for eta in S:
        t=[eta,eta*a,eta*a*c,eta*a*c*d]
        assert (t[0]*t[1],t[3]*t[0]*a*b*c*d,t[1]*t[2],t[2]*t[3])==bits
        if a*b*c*d==1:
            assert [t[1]*h for h in t]==[a,1,c,a*b]
        for r in range(4):
            u=t[:];u[r]*=-1
            if r==0:u=[-i for i in u]
            g=[u[0]*u[1],u[3]*u[0]*a*b*c*d,u[1]*u[2],u[2]*u[3]]
            assert g==[(-1 if r in pair else 1)*k for k,pair in zip(bits,((0,1),(0,3),(1,2),(2,3)))]
            count+=1
print('reference and nonreference spoke lifts',count)

def check(m,n):
    sites=list(product(range(m),range(n)))
    def sh(i,x=0,y=0):return ((i[0]+x)%m,(i[1]+y)%n)
    def corners(i):return [i,sh(i,1),sh(i,1,1),sh(i,0,1)]
    def signs(i):return [(i,0),(i,1),(sh(i,1),1),(sh(i,0,1),0)]
    def parity(i):return sum(i)%2
    def word(i,v):
        a,b,c,d=(v[j] for j in signs(i))
        return dict(zip(corners(i),[(a,0),(0,1),(-c,0),(0,-a*b)]))
    def flux(i,v):
        a,b,c,d=(v[j] for j in signs(i))
        return a*b*c*d
    def comm(w,z):return sum(w[i][0]*z[i][1]-w[i][1]*z[i][0] for i in w.keys()&z.keys())%3
    def targets(e):return (e[0],sh(e[0],1-e[1],e[1]))
    tests=0
    for p in sites:
        for r,q in enumerate(corners(p)):
            for vals in product(S,repeat=4):
                t=dict(zip(signs(p),vals));u=word(p,t)
                w=word(p,{e:(-v if q in targets(e) else v) for e,v in t.items()})
                assert all(w[j]==tuple((-1 if (r==1)^(q==j) else 1)*h for h in u[j]) for j in w)
        for step in ((1,0),(0,1),(1,1),(-1,1)):
            q=sh(p,*step);edges=sorted(set(signs(q)+signs(p)))
            for vals in product(S,repeat=len(edges)):
                t=dict(zip(edges,vals));rho=comm(word(p,t),word(q,t))
                assert (rho!=0)==(step==(0,1) and flux(p,t)<0)
                tests+=1
        above=sh(p,0,1);triple=[p,above,sh(p,0,2)]
        w=set(triple)
        for q in triple:w.update(sh(q,*b) for b in ((1,0),(0,1),(-1,0),(0,-1)))
        g={r for q in triple for r in corners(q)}
        assert (len(w),len(g))==(11,8)
    print('torus',m,n,'all overlap tests',tests,'including seams')
    for hx,hy in product(S,repeat=2):
        t={(i,u):((hx,hy)[u] if i[u]==(m,n)[u]-1 else 1) for i in sites for u in range(2)}
        assert all(flux(i,t)==1 for i in sites)
        A=[]
        for i in sites:
            w=word(i,t)
            row=[]
            for j in sites:
                z,x=w.get(j,(0,0))
                if parity(j):z,x=x,-z
                assert (z if parity(i) else x)==0
                row.append((x if parity(i) else z)%3)
            A.append(row)
        rank=sum(nmod_mat([row for row,i in zip(A,sites) if parity(i)==h],3).rank() for h in (0,1))
        assert rank==m*n-2*(hx==hy==1)
        print('flat seam',hx,hy,'trit rank',rank,'states before common inversion',3**(m*n-rank))
    for p in sites:
        if parity(p):continue
        q=sh(p,0,1);r=sh(p,0,2)
        t={(i,u):(-1 if (i,u)==(q,0) else 1) for i in sites for u in range(2)}
        assert {i for i in sites if flux(i,t)<0}=={p,q}
        assert {frozenset((i,j)) for i,j in combinations(sites,2) if comm(word(i,t),word(j,t))}=={frozenset((p,q)),frozenset((q,r))}
    print('single negative edge constructions',m*n//2)
for m,n in ((6,6),(8,6),(8,10)): check(m,n)
delta=(9-sqrt(33))/2
M=ones(3)/3
e=eye(3)
cases=Counter()
for a,b in product((1,2),repeat=2):
    for f,g in product(range(3),repeat=2):
        A=diag(*[int((f+i*a)%3==0) for i in range(3)])
        B=diag(*[int((g+i*b)%3==0) for i in range(3)])
        h=3*(3*e-A-B-M)
        if A==B:
            j=list(A.diagonal()).index(1)
            t=ones(3,1);t[j]=7-delta
            assert (h*t-delta*t).applyfunc(simplify)==Matrix.zeros(3,1)
            assert h.charpoly().all_coeffs()==[1,-18,93,-108]
            cases['coincident']+=1
        else:
            assert (h-3*e).is_positive_semidefinite
            cases['distinct']+=1
print('three-square minimum verified',delta,sorted(cases.items()))
