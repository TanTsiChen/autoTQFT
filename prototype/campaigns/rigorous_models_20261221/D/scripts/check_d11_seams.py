"""Two-seam determinant comparisons and actual marked-square dissemination on signed permutations."""
import budget
from itertools import product
from flint import fmpz_mat
L=8
nodes=list(product(range(L),repeat=2))
links=list(product(nodes,range(2)))
G=[(a*(1+r),b*(2-r)) for r in range(2) for a,b in product([1,-1],repeat=2)]
I=(1,2);M=(-1,-2)
def dot(*f):
    g=I
    for t in f:g=tuple(g[abs(x)-1]*(1 if x>0 else -1) for x in t)
    return g
inv={g:next(h for h in G if dot(g,h)==I) for g in G}
def step(v,d):return tuple((x+(d==i))%L for i,x in enumerate(v))
def reflect(v,d,h):return tuple((2*h-1-x)%L if i==d else x for i,x in enumerate(v))
def faces(u):
    return {v:2-(int(g[0]==1)-int(g[0]==-1)+int(g[1]==2)-int(g[1]==-2))
            for v in nodes for g in [dot(u[v,0],u[step(v,0),1],inv[u[step(v,1),0]],inv[u[v,1]])]}
def frame(u,d,h):
    # keep the first half entirely intact
    g={v:I for v in nodes}
    for v in nodes:
        if (v[d]-h)%L==L//2-1:g[step(v,d)]=u[v,d]
        if (v[d]-h)%L==L-1:g[v]=dot(M,inv[u[v,d]])
    return {(v,b):dot(g[v],z,inv[g[step(v,b)]]) for (v,b),z in u.items()}
def copy(u,d,h,side):
    def f(v):
        return v if ((v[d]-h)%L>=L//2)==side else reflect(v,d,h)
    w={}
    for v,b in links:
        a,c=f(v),f(step(v,b))
        if a==c:
            w[v,b]=u[v,b]
            assert w[v,b] in (I,M)
        elif step(a,b)==c:w[v,b]=u[a,b]
        else:
            assert step(c,b)==a
            w[v,b]=inv[u[c,b]]
    return w
def det(u,j,s):
    n=4*L*L
    H=fmpz_mat(n,n)
    for k in range(n):H[k,k]=s
    def put(k,l,c):
        H[k,l]=c;H[l,k]=-c
    def ix(v,a):return 4*(L*v[0]+v[1])+2*a
    for v,a in product(nodes,range(2)):
        k=ix(v,a);put(k,k+1,j)
        for b in range(2):
            t=inv[u[v,b]][a]
            l=ix(step(v,b),abs(t)-1)
            sign=1 if t>0 else -1
            if b==0:put(k,l+1,8*sign)
            else:
                for x,y in product(range(2),repeat=2):put(k+x,l+y,(-1)**x*sign*4)
    y=H.det()
    assert y>0
    return y
t=strict=0
for seed in [2,5]:
    q={(v,b):G[(v[0]*v[1]+seed*(v[0]+1)**2+3*v[1]+(3+v[0])*b+seed)%8] for v,b in links}
    assert set(faces(q).values())=={0,2,4}
    for j,s in ((5,7),(11,19)):
        a=det(q,j,s)
        for d,h in product(range(2),range(0,L//2,2)):
            r=frame(q,d,h)
            assert faces(q)==faces(r) and a==det(r,j,s)
            left,right=[copy(r,d,h,k) for k in [0,1]]
            D=det(left,j,s)*det(right,j,s)
            assert D>=a*a
            strict+=D>a*a;t+=1
            for v in nodes:
                if (v[d]+1-h)%(L//2)==0:assert faces(left)[v]==faces(right)[v]==0
            reward=lambda c:sum(x for p,x in faces(c).items() if p[0]%2==p[1]%2==0)
            assert 2*reward(q)==reward(left)+reward(right)
    for x,y in product(range(0,L,2),repeat=2):
        # repeat two blocks of columns by reflecting, then rows; one seed fills the torus
        a=q
        for d,h in [(0,x),(0,x-2),(1,y),(1,y-2)]:
            a=copy(frame(a,d,h),d,h,0)
        assert all(v==(faces(q)[x,y] if i%2==j%2==0 else 0) for (i,j),v in faces(a).items())
print(t,'exact determinant inequalities on 8x8 signed connections with both cuts;',strict,'strict.')
print('All 32 choices of seed disseminated. Both seam holonomies trivial. Marked price copied in the mean.')
