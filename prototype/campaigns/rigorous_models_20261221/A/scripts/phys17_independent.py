"""Independent check using bare ion lines over the Eisenstein integers.

No imports from the derivation scripts. The gauge is discovered via a spanning
tree avoiding one family of bonds. The zero-source inverse is checked directly
on every physical column. The resolvent for the scalar estimates is instead
computed by rational elimination on the full space in a different ordering.
"""
import measure
measure.begin()
from itertools import product
from collections import Counter,deque
from sympy import I,Matrix,simplify,Rational
from flint import fmpq as Q,fmpq_mat as M

# ω^k = q0 + q1 ω
roots=((1,0),(0,1),(-1,-1))
def times(a,b):
    u,v=a;x,y=b
    return (u*x-v*y,u*y+v*x-v*y)
def bar(a): return (a[0]-a[1],-a[1])
def mag(a,x): return (a[0]*x,a[1]*x)
def plus(a,b): return (a[0]+b[0],a[1]+b[1])
def z(i):return roots[i%3]
one=z(0);zero=(0,0)
def link(s,k,line):
    # Each contribution is a pair force of strength 2 in a definite direction.
    e=1 if (line==1 and k%3!=2) or (line==2 and k%3==1) else -1
    y=plus(z(e),one if s==1 else zero)
    assert times(y,bar(y))==one
    return y

states=list(product(range(4),repeat=3))
states.sort(key=lambda v:(sum(bool(a) for a in v),v[::-1]))
empty=(0,0,0)
left=(1,0,0);right=(0,3,3)
def occupied(v):return sum(i!=0 for i in v)
def transitions():
    # Generate unordered matrix elements by comparing every pair of words.
    arrows=[]
    for u,v in product(states,repeat=2):
        change=[i for i in range(3) if u[i]!=v[i]]
        if len(change)==1:
            i=change[0]
            if v[i]-u[i]!=1:continue
            if u[i]>0: arrows.append((u,v,('M',i,u[i]),2))
            elif i==0: arrows.append((u,v,'a',0))
            elif i==2 and occupied(u)>0:arrows.append((u,v,'C',occupied(u)))
        elif change==[0,1] and u[0:2]==(3,0) and v[0:2]==(0,1):
            arrows.append((u,v,'T',1))
        elif change==[1,2] and u[1:]==(0,0) and v[1:]==(3,3):
            arrows.append((u,v,'b',0))
    return arrows
arrows=transitions()
assert len(arrows)==135
print('Bare contact counts incl. sources',Counter(t if isinstance(t,str) else 'M' for u,v,t,h in arrows))

def scalar(words,x,tilt=Q(0)):
    n=len(words);t=M(n,n);b=M(n,1)
    ix={w:i for i,w in enumerate(words)}
    for i,w in enumerate(words):
        t[i,i]=4*occupied(w)-tilt
        if w in (left,right):b[i,0]=1
    for u,v,k,h in arrows:
        if u in ix and v in ix: t[ix[v],ix[u]]=t[ix[u],ix[v]]=-(h or x)
    return t,b,ix

core=[w for w in states if (w[0]>0)!=(w[1]>0)]
A,u,num=scalar(core,Q(0));l,r=num[left],num[right]
assert len(core)==24
adj=A.inv()*A.det()
assert adj[l,r]==3980856487051264
assert A.det()==1134927410069241856
assert (A*adj)==A.det()*M([[int(i==j) for i in range(24)] for j in range(24)])
print('matrix tree adjugate terminal block',adj[l,l],adj[l,r],adj[r,r],'det',A.det())
# Count the paths and verify the induced graph is a product on the strong component.
dist={left:0};count={left:1};queue=deque([left])
while queue:
    a=queue.popleft()
    for b in core:
        if A[num[a],num[b]]>=0:continue
        if b not in dist:
            queue.append(b);dist[b]=dist[a]+1;count[b]=0
        if dist[b]==dist[a]+1:count[b]+=count[a]
assert (len(dist),dist[right],count[right])==(24,8,56)
print('Strong distance, path count',dist[right],count[right])

def raw_result(data):
    a,b,c,k0,k1,k2,k3=data
    spins=(a,c,a*b); allk=(k0,-k2,-k3)
    def phase(key):
        if key=='a':return z(k1)
        if isinstance(key,str):return one
        _,p,n=key
        return link(spins[p],allk[p],n)
    graph={w:[] for w in states}
    for i,j,key,h in arrows:
        if key=='T':continue
        g=phase(key)
        graph[i].append((j,g));graph[j].append((i,bar(g)))
    frame={empty:one};queue=deque([empty])
    while queue:
        i=queue.popleft()
        for j,g in graph[i]:
            f=times(g,frame[i])
            if j not in frame:
                frame[j]=f;queue.append(j)
            assert f==frame[j]
    assert len(frame)==64
    e=(a*k0+k1-c*k2-a*b*k3)%3
    for i,j,key,h in arrows:
        if key=='T':assert times(frame[i],bar(frame[j]))==z(e)
    # To compute the inverse, instead transport from the left *including*
    # the transfer, with no weak lines in the operator.
    y={}
    for i in core:
        t=frame[i] if i[0] else times(z(e),frame[i])
        y[i]=times(t,plus((int(adj[num[i],l]),0),mag(z(-e),int(adj[num[i],r]))))
    residual={i:mag(y[i],4*occupied(i)) for i in core}
    for i,j,key,h in arrows:
        if h and i in y:
            assert j in y
            g=phase(key)
            residual[j]=plus(residual[j],mag(times(g,y[i]),-h))
            residual[i]=plus(residual[i],mag(times(bar(g),y[j]),-h))
    assert residual.pop(left)==mag(z(k1),int(A.det()))
    assert residual.pop(right)==(int(A.det()),0)
    assert set(residual.values())=={zero}
    ans=plus(y[right],times(z(-k1),y[left]))
    assert ans==(adj[l,l]+adj[r,r]+(2 if not e else -1)*adj[l,r],0)
    if e:
        assert Q(ans[0],A.det())==Q(2643498741069,4329404487874)-3*Q(7592881178,2164702243937)
    return e
print('Exact bare inverse residual and four transfers at every input',sorted(Counter(raw_result(x) for x in product(*([(-1,1)]*3+[range(3)]*4))).items()))
for L,N,H,K in product((-1,1),repeat=4):
    a=H+I*K
    S=Matrix([[4,-a.conjugate(),0],[-a,4,-a.conjugate()],[0,-a,4]])
    b=Matrix([L,0,I*N])
    assert S.det()==48
    assert simplify((b.H*S.inv()*b)[0])==Rational(2,3)-Rational(1-L*N*H*K,12)
print('All 16 electric responses, det 48, correct 2/3, incorrect 1/2')

def audit(release):
    xx=Q(1,4)
    words=[w for w in states[1:] if release or not (w[0] and w[1])]
    sm,y,ix=scalar(words,xx,Q(1,40))
    # Exact LDL test without a spectral calculation.
    n=len(words)
    pivots=[]
    for i in range(n):
        a=sm[i,i];pivots.append(a);assert a>0
        support=[j for j in range(i+1,n) if sm[i,j]]
        for j,k in product(support,repeat=2):
            sm[j,k]-=sm[i,j]*sm[i,k]/a
    print('LDL positive',n,'pivots, floor of 10^4 times min', (min(pivots)*10000).floor())
    for m in (Q(0),Q(1,40)):
        t,y,ix=scalar(words,xx,m)
        iv=t.inv();q=iv*y
        assert min(iv.entries())>=0
        a,b,c=[(y.transpose()*iv**j*y)[0,0] for j in range(1,4)]
        p1,p2=1/(2-m),1/(6-m)
        if m:
            for k,g in ((4,1),(5,4)):
                i0=k*a+g*(p1+p2)
                i1=k*b+g*(p1**2+p2**2)
                i2=2*(k*c+g*(p1**3+p2**3))
                assert max(i0+i1,i1+i2)*xx**2<Q(85,100)
        else:
            assert a<Q(617,1000) and b<Q(51,100)
            assert (5*a+4*(p1+p2))*xx**2<Q(9,25)
            assert n==63 or n==27
            cap={w:q[ix[w],0] for w in words}
            cap[empty]=Q(4)
            r_g=p1+p2
            h_g=p1**2+p2**2
            z_w=(5*a+4*r_g)*xx**2
            z_g=(4*a+r_g)*xx**2
            vacancy=(1+xx**2*b)**(-11)*(1+xx**2*h_g)**(-8)
    # Upper trial as linear polynomials in the word, exponents -1,0,+1.
    def profile(w):
        if w not in core:return {0:Q(1)}
        i=num[w]
        c=adj[i,l]+adj[i,r]
        return {0:adj[i,l]/c,-1:adj[i,r]/c} if w[0] else {0:adj[i,r]/c,1:adj[i,l]/c}
    total=Q(0)
    for i,j,key,h in arrows:
        if i not in cap or j not in cap:continue
        delta=Counter(profile(j))
        for e,c in profile(i).items():delta[e+(key=='T')]-=c
        vals=[v for v in delta.values() if v]
        if not vals:continue
        assert len(vals)==2 and vals[0]+vals[1]==0
        assert abs(sum(e*(v!=0) for e,v in delta.items()))==1
        total+=vals[0]**2*cap[i]*cap[j]*(h or xx)
    assert total<Q(4261,10**6)
    print('trial via Laurent polynomials, upper millionths',(10**6*total).ceil())
    # Close both comparisons with the computed matrix elements, without
    # borrowing any rounded constant from the main window calculation.
    # For delta use the smaller root of d^2 - 9d + 12.
    low,high=Q(1627,1000),Q(1628,1000)
    assert low**2-9*low+12>0>high**2-9*high+12
    upper=total*high/(1-xx**2*b*high/4)
    assert upper<Q(1,140)
    var=xx**2*40/1000
    # The conditional norm is bounded below by sqrt(lhs)-sqrt(rhs).
    lhs=vacancy*(1-var)
    rhs=(1-vacancy)*var
    mass=Q(9,16)
    assert lhs-rhs-mass>0 and (lhs-rhs-mass)**2>4*mass*rhs
    conduct_w=scalar(core,0,-z_w)[0].inv()[l,r]
    conduct_g=2/((4+z_g)*(2+z_g)*(6+z_g))
    assert 2*(3-Q(7,4))>high and Q(7,4)**2>3
    lower=mass*min(low*conduct_w,4*conduct_g)
    assert lower>Q(1,1000)
    print('millionths of t^2/J, contradiction at assumed 1000 and trial upper',
          (10**6*lower).floor(),(10**6*upper).ceil())
for release in (False,True):audit(release)
assert scalar(core,0,Q(-9,25))[0].inv()[l,r]>Q(11,10000)
print('independent checks passed')
