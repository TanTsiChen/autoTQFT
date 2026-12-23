"""Independent exact checks for A §§1, 3, 5–7. Run in REF22 with the specified environment."""
from fractions import Fraction as F
from itertools import product, combinations
from math import prod

x0, m = F(1,4), F(1,40)
l, r = (1,0,0), (0,3,3)

# One undirected weight, including possible source edges
def hop(u, v, x):
    i, j, k = u
    a, b, c = v
    if k == c and {(i,j), (a,b)} == {(3,0), (0,1)}:
        return 1
    if i == a and {(j,k), (b,c)} == {(0,0),(3,3)}:
        return x
    changes = [h for h in range(3) if u[h] != v[h]]
    if len(changes) != 1:
        return 0
    h, = changes
    low, high = sorted((u[h],v[h]))
    if high != low+1:
        return 0
    if low:
        return 2
    return (x, 0, int(bool(i))+int(bool(j)))[h]

def square(words, x):
    return [[F(4*sum(map(bool,u)) if u == v else -hop(u,v,x))
             for v in words] for u in words]

def col(n,k):
    return [F(i==k) for i in range(n)]

def add(a,b):
    return [x+y for x,y in zip(a,b)]

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def factor(A, shift=0):
    # Symmetric elimination. Test each pivot, not just the determinant.
    n = len(A)
    L = [[F(0)]*n for _ in A]
    d = []
    for i in range(n):
        for j in range(i):
            L[i][j] = (A[i][j]-sum(L[i][k]*d[k]*L[j][k] for k in range(j)
                                     if L[i][k] and L[j][k]))/d[j]
        d.append(A[i][i]+shift-sum(L[i][k]**2*d[k] for k in range(i)))
        assert d[-1]>0
    def solve(u):
        y=[]
        for i in range(n):
            y.append(u[i]-dot(L[i][:i],y))
        v = [F(0)]*n
        for i in reversed(range(n)):
            v[i]=y[i]/d[i]-sum(L[j][i]*v[j] for j in range(i+1,n))
        assert [dot(row,v)+shift*z for row,z in zip(A,v)] == u
        return v
    return prod(d),solve

pairs = [(a,0) for a in (1,2,3)]+[(0,b) for b in (1,2,3)]
single = [(a,b,c) for a,b in pairs for c in range(4)]
K = square(single, 0)
for i,row in enumerate(K):
    for j,w in enumerate(row):
        z,s = divmod(i,4)
        y,t = divmod(j,4)
        expected = 4+4*int(s!=0) if i==j else 0
        if abs(z-y)==1 and s==t:
            expected = -(2,2,1,2,2)[min(z,y)]
        if z==y and abs(s-t)==1:
            expected = -(1,2,2)[min(s,t)]
        assert w == expected
det, inv = factor(K)
L,R = col(24,0),col(24,23)
fl, fr = inv(L),inv(R)
adj = [det*v for v in (fl[0],fl[-1],fr[-1])]
c0,r0 = fr[0],dot(add(L,R),add(fl,fr))
print("K0",det, *adj, "c", c0,"r",r0)
assert [det,*adj] == [1134927410069241856,514481177451823104,3980856487051264,170534443552866304]
assert (c0,r0)==(F(7592881178,2164702243937),F(2643498741069,4329404487874))
def cw(z):
    return factor(K,z)[1](L)[-1]

def cg(z):
    return F(2)/((4+z)*((4+z)**2-4))
cz = cw(F(9,25))
print("c(9/25)",cz)
assert cz == F(1097612905160301097746009281890819549560546875,
               990383680914965156539620603521155804401865270502)
assert min(cz,cg(F(9,25))) > F(11,10000)
relax = {w:(fr[i] if w[0] else fl[i])/(fl[i]+fr[i]) for i,w in enumerate(single)}
def penalty(words,x):
    A = square(words,x)
    k,j = words.index(l),words.index(r)
    a = factor(A)[1](add(col(len(A),k),col(len(A),j)))
    penalty = a[k]*relax[l]**2 + a[j]*relax[r]**2
    for i,h in combinations(range(len(A)),2):
        if not A[i][h]:
            continue
        u,v = words[i],words[h]
        p,q = relax.get(u,0),relax.get(v,0)
        transfer = A[i][h] == -1 and u[:2]!=v[:2]
        if p*q and not transfer:
            assert bool(u[0])==bool(v[0])
        b = 1-p-q if transfer else p-q
        penalty -= A[i][h]*a[i]*a[h]*b*b
    return penalty

def stats(A,src):
    go = factor(A)[1]
    tilt = factor(A,-m)[1]
    assert min(tilt([F(1)]*len(A)))>0
    a,b = go(src), tilt(src)
    return [dot(src,a),dot(a,a),dot(src,b),dot(b,b),2*dot(b,tilt(b))]

def ceiling(f,scale=10**6):
    return -((-f*scale)//1)
def table(t):
    return [ceiling(f) for f in t]
electric = [sum(F(1,e)**k for e in (2,6)) for k in (1,2)] + [
    (2 if k==3 else 1)*sum(1/(e-m)**k for e in (2,6)) for k in (1,2,3)]
print("G",table(electric))
assert table(electric)==[666667,277778,673694,284380,268991]
lo, hi = F(1627718,10**6),F(1627719,10**6)
assert F(13,8)<lo<hi<F(163,100) and (9-2*hi)**2<33<(9-2*lo)**2
assert c0*lo>F(1,180) and c0*hi<F(1,6)
assert (3-F(7,4))*c0>F(1,250)
for restrict in (False,True):
    model = "A469" if restrict else "A470"
    words=[w for w in product(range(4),repeat=3) if any(w) and not (restrict and w[0]*w[1])]
    for u in words:
        assert hop((0,0,0),u,x0) == (x0 if u in (l,r) else 0)
    A = square(words,x0)
    edges=[-A[i][j] for i,j in combinations(range(len(A)),2) if A[i][j]]
    assert (len(A),len(edges),edges.count(x0))==((27,43,3) if restrict else (63,133,18))
    src= [F(int(w in (l,r))) for w in words]
    t=stats(A,src)
    print(model, "dimension, occupied edges, weak",len(A),len(edges),edges.count(x0),"table",table(t))
    assert table(t)==([610993,492854,623773,530358,1600640] if restrict else
                       [616387,509643,629618,549731,1714789])
    # Bound continuation coefficients with even the rounded-up table.
    for nw,ng in [(5,4),(4,1)]:
        mix = [x0**2*(nw*w+ng*g)/10**6 for w,g in zip(table(t),table(electric))]
        b = [mix[3]+mix[4],mix[2]+mix[3]]
        print("neighborhood",nw,ng, "constant, linear and tilt (millionths, up)",table(b+[mix[0]]))
        assert max(b)<F(17,20) and mix[0]<F(9,25)
    P=penalty(words,x0)
    assert penalty(words,0)==c0 and P<F(3517 if restrict else 4261,10**6)
    mu=x0**2*(5*t[0]+4*electric[0])
    p=(1+x0**2*t[1])**-11*(1+x0**2*electric[1])**-8
    # Lower bound on squared norm from Cauchy-Schwarz using a rational test.
    nu=F(1,400)
    test=F(1016,10**6)/(lo*cw(mu))
    a,b = p*(1-nu),(1-p)*nu
    assert a-b-test>0 and (a-b-test)**2 > 4*b*test
    cost = hi*P/(1-x0**2*t[1]*hi/4)
    assert cost<F(5797 if restrict else 7027,10**6)
    print("P and trial (millionths, up)",table([P,cost]),"vacancy (millionths, down)",(10**6*p)//1)
p = (1+F(51,1600))**-11*(1+F(5,288))**-8
assert p>F(616,1000)
assert F(616,1000)*(1-nu)>F(783,1000)**2 and F(384,1000)*nu<F(32,1000)**2
assert F(11,10000)*F(13,8)*F(3,4)**2>F(1,1000)
assert F(163,100)*F(4261,10**6)/(1-F(51,1600)*F(163,400)) < F(1,140)

# Check all scalar phases in (7) against the original lines.
# Phase unit pi/3. Index a complex pair by its real and i*sqrt(3)
# coefficients after multiplying the unit phase by two.
phases=[(2,0),(1,1),(-1,1),(-2,0),(-1,-1),(1,-1)]
def lines(k,s):
    f=phases.index((s,1-2*int(k%3==2)))
    g=phases.index((s,2*int(k%3==1)-1))
    assert (f+g-2*k*s)%6==0
    return f,g

for a,b,c in product([-1,1],repeat=3):
    for k,u,j,v in product(range(3),repeat=4):
        f=lines(k,a)
        g=lines(-j,c)
        h=lines(-v,a*b)
        A=(0,2*u,2*u+f[0],2*(a*k+u))
        B=(0,2*(j*c+v*a*b),2*(j*c+v*a*b)+g[0],2*v*a*b)
        C=(0,0,h[0],-2*v*a*b)
        for frame,line in zip((A,B,C),(f,g,h)):
            for i in (1,2):
                assert (frame[i]+line[i-1]-frame[i+1])%6==0
        assert (A[1]-2*u)%6==(B[3]+C[3])%6==C[1]==0
        assert (A[3]-B[1]-2*(a*k+u-c*j-a*b*v))%6==0
print("648 character inputs checked")

# Check (17) using four directed edge labels, with the last two inverted.
def mul(g,h):
    j,s=g
    k,t=h
    return ((j+s*k)%3,s*t)
def invert(g):
    j,s=g
    return ((-s*j)%3,s)
counts={}
for l0,h0,l1,h1,l2,h2,l3,h3 in product([1,-1],repeat=8):
    a,c,d,b=h0*l1,h1*h2,l2*h3,l3*l0
    for i,j,k,z in product(range(3),repeat=4):
        hol=(0,1)
        for ix,(u,lx,hx) in enumerate(((i,l0,h0),(j,l1,h1),(k,l2,h2),(z,l3,h3))):
            g=(lx*u%3,lx*hx)
            hol=mul(hol,g if ix<2 else invert(g))
        assert hol==(l0*(i+a*j-a*c*k-a*c*d*z)%3,a*b*c*d)
        assert (hol==(0,1))==(a*b*c*d==1 and (a*i+j-c*k-a*b*z)%3==0)
        counts[hol]=counts.get(hol,0)+1
assert len(counts)==6 and set(counts.values())=={3456}
G=list(counts)
pairs=[(g,h) for g,h in product(G,repeat=2) if mul(g,h)==mul(h,g)]
def conjugate(g,h):
    return mul(mul(g,h),invert(g))
reps={min((conjugate(t,g),conjugate(t,h)) for t in G) for g,h in pairs}
assert len(pairs)==18 and len(reps)==8
assert sorted(sum((g[1],h[1])==s for g,h in reps) for s in product([1,-1],repeat=2))==[1,1,1,5]
print("20,736 face inputs, 18 commuting pairs and 8 orbits checked")
print("All exact tests passed")
