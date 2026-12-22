"""Two-boundary checks in native coordinates before any half-space relabeling.
Exact determinants of integer matrices at rational frequencies, never eigenvalues."""
import budget
from itertools import product
from flint import fmpz_mat
L=8
sites=list(product(range(L),repeat=2))
def shift(p,d):
    return tuple((v+(j==d))%L for j,v in enumerate(p))
links=[(p,d) for p in sites for d in (0,1)]
def turn(p,d,h):
    return tuple((2*h-1-v)%L if j==d else v for j,v in enumerate(p))
def generate(mode,n):
    m={p:n for p in sites}
    u={a:1 for a in links}
    if mode=='inhomogeneous':
        vals=[2*n,-n,0,n]
        m={p:vals[(p[0]+2*p[1]+p[0]*p[1])%4] for p in sites}
    else:m={p:2*n for p in sites}
    for p,d in links:
        x,y=p
        if mode=='marked':u[p,d]=-1 if d==1 and y%2==0 and x%4 in [1,2] else 1
        elif mode=='twisted':u[p,d]=-1 if p[d]==L-1 else 1
        else:u[p,d]=-1 if (x*y+3*x+d+2*y*y)%7<3 else 1
    return m,u
def canonical(u,d,h):
    g={p:1 for p in sites}
    for p in sites:
        z=(p[d]-h)%L
        if z==L//2-1:g[shift(p,d)]=u[p,d]
        if z==L-1:g[p]=-u[p,d]
    return {(p,a):g[p]*g[shift(p,a)]*s for (p,a),s in u.items()}
def copy(m,u,d,h,side):
    def fold(p):
        return p if int((p[d]-h)%L>=L//2)==side else turn(p,d,h)
    w={}
    for p,a in links:
        q=shift(p,a)
        if fold(p)==fold(q):
            assert a==d
            w[p,a]=u[p,a]
        elif shift(fold(p),a)==fold(q):w[p,a]=u[fold(p),a]
        else:
            assert shift(fold(q),a)==fold(p)
            w[p,a]=u[fold(q),a]
    return {p:m[fold(p)] for p in sites},w
def checks(m,u,n):
    flux={p for p in sites if u[p,0]*u[shift(p,0),1]*u[shift(p,1),0]*u[p,1]<0}
    clean={p for p in flux if all(m[q]==2*n for q in [p,shift(p,0),shift(p,1),shift(shift(p,1),0)])}
    return flux,sum(v!=2*n for v in m.values()),sum(x%2==y%2==0 for x,y in clean)
def det(m,u,s):
    # 16(sI+K), m is given in sixteenths, s in sixteenths.
    M=fmpz_mat(2*L*L,2*L*L)
    def base(p):return 2*(p[0]*L+p[1])
    def put(i,j,a):
        M[i,j]=a;M[j,i]=-a
    for p in sites:
        i=base(p)
        M[i,i]=M[i+1,i+1]=s
        put(i,i+1,m[p])
        put(i,base(shift(p,0))+1,16*u[p,0])
        for b,c in product(range(2),repeat=2):
            put(i+b,base(shift(p,1))+c,8*u[p,1]*(-1)**b)
    z=M.det()
    assert z>0
    return z
count=strict=marks=0
for mode in ['twisted','marked','inhomogeneous','curved']:
    for n,s in [(5,9),(11,24)]:
        m,u=generate(mode,n);z=det(m,u,s)
        neg,mixed,g=checks(m,u,n)
        for d,h in product([0,1],range(L//2)):
            a=canonical(u,d,h)
            assert det(m,a,s)==z and checks(m,a,n)==(neg,mixed,g)
            cut={p for p in sites if (p[d]+1-h)%(L//2)==0}
            doubles=[copy(m,a,d,h,k) for k in (0,1)]
            (fl,ml,gl),(fr,mr,gr)=[checks(*v,n) for v in doubles]
            assert (fl|fr).isdisjoint(cut) and len(fl)+len(fr)==2*len(neg-cut)
            assert ml+mr==2*mixed
            if h%2==0:
                assert gl+gr==2*g
                marks+=1
            zz=det(*doubles[0],s)*det(*doubles[1],s)
            assert z*z<=zz
            count+=1;strict+=int(z*z<zz)
assert strict>0
print('8 by 8. Both seam signs and both normal directions, exact determinant comparisons',count,
      'strict',strict,'with marked reward',marks)
