"""Independent exact local calculations. Run from REF19 with the prescribed Python -B."""
from fractions import Fraction as F
from itertools import product
from collections import Counter
import json

def dot(a,b):
    return sum(x*y for x,y in zip(a,b))

def solve(M,b,shift=0):
    # Every use below has positive definite real M+shift. Eliminate without pivoting.
    A=[[F(x)+(shift if i==j else 0) for j,x in enumerate(r)]+[F(b[i])] for i,r in enumerate(M)]
    for i,r in enumerate(A):
        assert r[i]>0
        r[:]=[v/r[i] for v in r]
        for j,s in enumerate(A):
            if i!=j and s[i]:
                s[:]=[x-s[i]*y for x,y in zip(s,r)]
    return [r[-1] for r in A]

def edge(x,y,w):
    return (min(x,y),max(x,y),w)

def moves(h,wrong=False):
    # h is the version with the extra coherent level. Capital letters are frozen
    # wrong orientations. Construct transitions from one end, with all spectators.
    alph=['0ae','0cf','0roh' if h else '0r']
    if wrong:
        alph=['0aeA','0cfC', '0roh' if h else '0rR']
    states=[''.join(p) for p in product(*alph)]
    arrows=[]
    for s in states:
        for i,arm in enumerate(('ae','c','ro' if h else 'r')):
            if s[i]=='0':
                for a in arm:
                    arrows.append(edge(s,s[:i]+a+s[i+1:],'w'))
        if s[1:]=='f0':
            arrows.append(edge(s,s[0]+('0h' if h else '0r'),'h'))
        if h and s[2]=='r':
            arrows.append(edge(s,s[:2]+'h','h'))
        if s[:2]=='ac':
            arrows.append(edge(s,'ef'+s[2],'p'))
    return states,arrows

def ht(s):
    return len(s)-s.count('0')

def matrix(states,edges,D,x,k,w=1):
    a=[[F(D*ht(u) if u==v else 0) for v in states] for u in states]
    for u,v,t in edges:
        if u in states and v in states:
            i,j=states.index(u),states.index(v)
            a[i][j]=a[j][i]=-{'w':x,'v':x,'h':1,'p':k*w}[t]
    return a

def source(states,edges,x):
    return [F(x)*sum((s==u and ht(v)==0) or (s==v and ht(u)==0) for u,v,t in edges) for s in states]

def textvec(vec):
    return ','.join(map(str,vec))

with open('../C/results/r23/cell.json') as file:
    cell=json.load(file)
assert cell['atoms']==dict(T=3,S=4,F=4,A=4,B=4,C=3)
assert cell['selectors']==dict(A='a',B='c',C='ab')
assert cell['arms']==dict(a='Z0^a',e='X1^-1',c='Z2^-c',r='X3^ab')
assert cell['vertex']==[['x','0','L'],['y','0','N'],['z','x','H'],['z','y','K']]
fe=[edge('0','x','v'),edge('0','y','v'),edge('x','z','v'),edge('y','z','v')]
assert sorted(fe)==sorted(edge(*a) for a in cell['edges_G'])
assert sorted(moves(False)[1])==sorted(edge(*a) for a in cell['edges_W'])
assert cell['center_edges_per_cell']=={'WW':2,'WG':4,'GG':2}
print('cell edges agree')
def onecenter(h,k):
    d=3 if h else 2
    states,edges=moves(h)
    a=[s for s in states if ht(s)==1]
    b=[s for s in states if ht(s)==2]
    v=source(a,edges,1)
    z=solve(matrix(a,edges,d,0,k),v)
    al,be=dot(z,v),dot(z,z)
    source2=[]
    for u in b:
        source2.append(sum(zz for s,zz in zip(a,z) if edge(u,s,'w') in edges))
    gain=lambda w:dot(source2,solve(matrix(b,edges,d,0,k,w),source2))
    # In the phase-carrying tree the oriented dependence is affine in w+w*.
    tau=(gain(1)-gain(-1))/4
    good=al*be-gain(1)
    ag,bg=F(2,d),F(2,d*d)
    pairs=(2*al*be,al*bg+ag*be,2*ag*bg)
    total=good+dot(pairs,(2,4,2))
    print('D k',d,k, 'count w/h/p', [sum(t==r for i,j,t in edges) for r in 'whp'])
    print('M^-1 u',a,textvec(z),'sources',b,textvec(source2))
    print('alpha beta gain_const tau good bad',textvec((al,be,gain(1)-2*tau,tau,good,3*tau)))
    print('pairs, total, noGG, Vbad',textvec(pairs),total,total-2*pairs[2],F(4,d**3))
    if h:
        assert (al,be,good,tau,total)==(F(12,7),F(30,49),F(170453,449442),F(136,74907),F(183372997,22022658))
    else:
        assert (al,be,good,tau)==(F(13,6),F(47,36),F(6945-540*k-616*k*k,432*(15-k*k)),F(5*k,8*(15-k*k)))
        assert total-good==F(20587-827,864)
    # Independent fold with F states 0, x, y, z. Change sign on yz for charge -1.
    for g in [-1,1]:
        p=solve([[d,0],[0,d]],[1,1])
        assert sum(p)*dot(p,p)-dot(p,(1,g))**2/d==F(2*(1-g),d**3)
onecenter(False,F(1))
onecenter(False,F(1,2))
onecenter(True,F(1))
A=B=0
for i,j,k,l in product(range(3),repeat=4):
    for a,b,c in product((1,-1),repeat=3):
        if (a*i+j-c*k-a*b*l)%3==0:
            S=(0,1,-1)
            P=(2,-1,-1)
            A+=P[i]*S[j]*S[k]*P[l]*c
            B+=S[i]*S[j]*S[k]*S[l]*b*c
assert (A,B)==(144,48)
print('degree witnesses',A,B)

def ceil100k(q):
    return -(-q*100000//1)

def minimum_rows(M):
    return min(map(sum,M))

def scalar(h):
    d=3 if h else 2
    x=F(1,4 if h else 5)
    s,e=moves(h)
    t,u=moves(h,True)
    illegal=[v for v in t if v not in s]
    print('illegal count per sign, min',len(illegal),minimum_rows(matrix(illegal,u,d,x,1)))
    assert minimum_rows(matrix(illegal,u,d,x,1))==(F(2) if h else F(7,5))
    ms=[]
    for st,ed in [(s[1:],e),(['x','y','z'],fe)]:
        M=matrix(st,ed,d,x,1)
        v=source(st,ed,x)
        print('occupied min',minimum_rows(M))
        assert minimum_rows(M)==((F(1,4),F(5,2)) if h else (F(2,5),F(8,5)))[ed==fe]
        entries=[]
        for shift in (F(-1,40),F(0)):
            a=solve(M,v,shift)
            b=solve(M,a,shift)
            entries.extend([dot(v,a),dot(a,a),2*dot(a,b)])
            assert min(a)>0
            if shift==0 and not h and ed==e:
                rs=[a[st.index(w)]/x**2 for w in ('ac0','ef0','acr','efr')]
                ints=list(map(ceil100k,rs))
                assert ints==[32604,26560,3579,1788]
                upper=lambda r:6*(r[0]*r[1]+r[2]*r[3])
                print('upper q ceil',ints,'upper exact',upper(rs),'upper ceil/1e8',-(-upper(rs)*10**8//1))
                print('rounded upper',upper([F(i,10**5) for i in ints]),'slack',F(21,40)-upper([F(i,10**5) for i in ints]))
                assert upper(rs)<upper([F(i,10**5) for i in ints])<F(21,40)
        ms.append(entries)
        print('ceilings M012, then untilted',list(map(ceil100k,entries)))
    odds=[m[4] for m in ms]
    print('M1 ceil',list(map(ceil100k,odds)))
    assert list(map(ceil100k,odds))==([4084,1449] if h else [5771,2125])
    for p,q in [odds,[F(ceil100k(v),10**5) for v in odds]]:
        vac=(1+p)**-8*(1+q)**-6
        print('vacancy floor/1e8',vac*10**8//1)
        assert vac>(F(33,50) if h else F(11,20))
    ds=(10,9)
    for i,n in enumerate(((5,4),(4,5))):
        b=[sum(F(n[r]*ds[r],ds[i])*ms[r][j] for r in (0,1)) for j in range(3)]
        lam=dot([m[3] for m in ms],n)
        res=[b[0]+b[1],b[1]+b[2],lam]
        print('b01,b12,lam ceil',list(map(ceil100k,res)),'ceil/1e8',[-(-a*10**8//1) for a in res])
        assert list(map(ceil100k,res))==([[96920,46694,71825],[96475,46017,65066]] if h else [[98344,92010,61232],[98787,89937,56333]])[i]
    # Also check the vacancy thresholds and square-root rounding by squaring.
    if h:
        assert 40*x**4/4000==F(1,160**2)
        assert F(33,50)*(1-F(1,160**2))>F(81,100)**2
        assert (F(81,100)-F(1,160))**2>F(3,5)
    else:
        assert 40*x**4/160==F(1,2500)
        assert F(11,20)*(1-F(1,2500))>F(74,100)**2
        assert (F(74,100)-F(1,50))**2>F(1,2)

def conductance(edges):
    internal=sorted(set(u for e in edges for u in e[:2])-{'0','1'})
    nodes=['0','1']+internal
    A=[[F(0) for a in nodes] for b in nodes]
    for a,b,g in edges:
        i,j=nodes.index(a),nodes.index(b)
        A[i][i]+=g
        A[j][j]+=g
        A[i][j]-=g
        A[j][i]-=g
    potential=[F(0),F(1)]+solve([r[2:] for r in A[2:]],[-r[1] for r in A[2:]])
    assert all(dot(r,potential)==0 for r in A[2:])
    return dot(A[1],potential)

def local(h,k):
    d,shift,x=(3,F(3,4),F(1,4)) if h else (2,F(5,8),F(1,5))
    states,edges=moves(h)
    a=[s for s in states if ht(s)==1]
    b=[s for s in states if ht(s)==2]
    v=source(a,edges,1)
    z=solve(matrix(a,edges,d,0,k),v,shift)
    u=[sum(zz for s,zz in zip(a,z) if edge(p,s,'w') in edges) for p in b]
    w=solve(matrix(b,edges,d,0,k),u,shift)
    r={**dict(zip(a,z)),**dict(zip(b,w))}
    chain=['ac0','ef0']+(['e0h'] if h else [])+['e0r']
    circuit=[]
    for vacuum,arms,end in [('0',['a00','0c0'],chain[0]),('1',['00r','e00'],chain[-1])]:
        for arm in arms:
            assert edge(arm,end,'w') in edges
            circuit.extend([(vacuum,arm,r[arm]/x**2),(arm,end,r[arm]*r[end])])
    for i,j in zip(chain,chain[1:]):
        assert edge(i,j,'p' if i=='ac0' else 'h') in edges
        # The common kappa has been extracted for an entire interval of kappa.
        circuit.append((i,j,r[i]*r[j]))
    cw=conductance(circuit)
    y=1/(d+shift)
    cg=conductance([('0','x',y/x**2),('x','z',2*y**3),('z','y',2*y**3),('y','1',y/x**2)])
    print('D,k',d,k,'r',r['00r'],'chain',textvec([r[j] for j in chain]))
    print('W (after common factor), G',cw,cg)
    if h:
        assert cw==F(25271147730558976,73514971891948001095)>F(1,3000)
        assert cg==F(64,3405)>F(1,60)
    else:
        assert cg==F(12800,234213)>F(1,20)
        if k==1:
            assert cw==F(1005158400,95892310339)>F(1,100)
            bridge_fraction=cw*(1/(r['ac0']*r['ef0'])+1/(r['ef0']*r['e0r']))
            assert F(86,100)<bridge_fraction<F(87,100)
            print('fraction of resistance on strong links',bridge_fraction)
        if k==F(1,2):
            assert cw==F(81314634137600,9900110405468241)>F(1,125)
        if k==0:
            assert cw==F(3685580800,573683103693)>F(4,625)
for coherent in [False,True]:
    scalar(coherent)
    local(coherent,F(1))
local(False,F(1,2))
local(False,F(0))

# Distinguish the scalar path criterion from mere rounding in the gap constants.
def compare_at(x):
    s,e=moves(False)
    B=[]
    for st,ed in ((s[1:],e),(['x','y','z'],fe)):
        M=matrix(st,ed,2,x,1)
        v=source(st,ed,x)
        a=solve(M,v,F(-1,40))
        b=solve(M,a,F(-1,40))
        q=solve(M,v)
        B.append((dot(v,a)+dot(a,a),dot(a,a)+2*dot(a,b),dot(v,q),dot(q,q)))
        if ed==e:
            p,r,y,z=[q[st.index(w)]/x**2 for w in ('ac0','ef0','acr','efr')]
            upper=6*(p*r+y*z)
    W,G=B
    assert W[2]>G[2]
    test=[5*W[0]+F(18,5)*G[0],5*G[0]+F(40,9)*W[0],
          5*W[1]+F(18,5)*G[1],5*G[1]+F(40,9)*W[1],5*W[2]+4*G[2],
          (1+W[3])**-8*(1+G[3])**-6,upper]
    print('comparison at',x,'floors/1e8', [v*10**8//1 for v in test])
    return test

ceiling=compare_at(F(1,5))
assert 98786733 < 10**8*ceiling[1] < 98786734 and 10**8*ceiling[-1] < 52340237
stress=F(503,2500)
w,g,w0,g0,shift,vac,upper=compare_at(stress)
assert w*10**8<99596305 and g*10**8>100042434
assert max(w0,g0)<F(94,100) and shift<F(62,100) and vac>F(55,100)
assert upper*10**8<52411525 and stress**2/2<F(21,1000)
assert F(1005158400,95892310339)*F(500,503)**2>F(1,100)
assert F(12800,234213)*F(500,503)**2>F(1,20)

# Exact S3 products, using permutations of three points (left composition).
def elem(t,s):
    return tuple((t+s*i)%3 for i in range(3))

def mul(x,y):
    return tuple(x[i] for i in y)

def inverse(x):
    return tuple(x.index(i) for i in range(3))

def parity(x):
    return 1 if (x[1]-x[0])%3==1 else -1

group={elem(t,s) for t,s in product(range(3),(1,-1))}
identity=elem(0,1)
pairs={(x,y) for x,y in product(group,repeat=2) if mul(x,y)==mul(y,x)}
assert len(pairs)==18
def conjugate(x,h):
    return mul(mul(h,x),inverse(h))

classes={min((conjugate(x,h),conjugate(y,h)) for h in group) for x,y in pairs}
counts=Counter((parity(x),parity(y)) for x,y in classes)
assert counts=={(1,1):5,(1,-1):1,(-1,1):1,(-1,-1):1}
for u,s,h in product(range(3),(1,-1),(1,-1)):
    x=elem(s*u,s*h)
    assert x==elem(-s*(-u),(-s)*(-h))
    assert elem(-s*u,-s*h)==mul(elem(0,-1),x)
    assert elem(s*u,-s*h)==mul(x,elem(0,-1))
    assert elem(s*(u+s),s*h)==mul(elem(1,1),x)
    assert elem(s*(u-h),s*h)==mul(x,elem(-1,1))
n=0
for spokes in product((1,-1),repeat=8):
    # Initial, final spokes of each of the four oriented edges.
    s,h=spokes[::2],spokes[1::2]
    a,b,c,d=h[0]*s[1],s[3]*s[0],h[1]*h[2],s[2]*h[3]
    for u in product(range(3),repeat=4):
        e=[elem(S*U,S*H) for S,U,H in zip(s,u,h)]
        y=mul(mul(e[0],e[1]),mul(inverse(e[2]),inverse(e[3])))
        assert y==elem(s[0]*(u[0]+a*u[1]-a*c*u[2]-a*c*d*u[3]),a*b*c*d)
        assert (y==identity)==(a*b*c*d==1 and (a*u[0]+u[1]-c*u[2]-a*b*u[3])%3==0)
        n+=1
assert n==20736
print('S3 exact checks',n,'face words,',len(pairs),'commuting pairs, classes by period',counts)
