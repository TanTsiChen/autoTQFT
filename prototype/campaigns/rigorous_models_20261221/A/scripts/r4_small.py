"""Small 14-site assisted hopping model. Reconstruct every transition matrix,
readout and activated support. Compare the entire clean-space digon test with
the original formula. Arithmetic in Q(i)[t]/(t^4+t^2-1)."""
import measure
measure.begin()
from r3_terms import *
from r3_a23 import F,U2,line,x,bare,clean,valid,symbol,d,D,apply,dims
from r4_lock import gates,verify,density
from r4_gap import cost,Q
from types import SimpleNamespace

parent=list(range(-1,32))
parent[6]=4
bounds={}
for e in [(3,3,3,1),(3,3,2,1),(4,4,1,1),(4,3,Q(3,2),1)]:
    weights=[Q(1)]
    for inv in e:weights.append(weights[-1]/inv)
    weights+=[weights[-1]]*28
    b=cost(parent,weights,[4,32,5],1,[[0,1],[2]])
    print('stem inverse',e,'bound',b['bound'],'beta',b['beta'])
    bounds[str(e)]=b
Path('results/r4_small_gap.json').write_text(json.dumps(bounds,indent=2,default=str)+'\n')

clock=[list(range(3*j,3*j+3)) for j in range(11)]
sites=[('c'+str(j),v) for j,v in enumerate(clock)]
rows=[density(1)]+[density(-1,[i]) for i in sites]+[density(2,r) for r in combinations(sites,2)]
blocked=gates()
verify(blocked)
rows+=blocked
rows.append(entry0:=dict(kind='transfer',joint=[[2,-1],[-1,3]],support=['c0','c1'],ratio='1/2'))
M=ident(4)
first=diag([0,1,0,1])
second=diag([0,0,1,1])
both=diag([0,0,0,1])
diff=diag([0,1,1,0])
low=perm([1,0,3,2])
high=perm([2,3,0,1])
upper=perm([0,1,3,2])
g=SimpleNamespace(labels={})
def frames():
    return {s:(M,1) for s in dims}
def contact(u,v,wires,matrix):
    names=['c'+str(u//3)]+(['c'+str(v//3)] if u//3!=v//3 else [])
    assert len(names+wires)<=3
    rows.append(dict(kind='forward',support=names+wires,uv=[u,v],matrix=raw(matrix)))
def test(v,wires,failure):
    assert adj(failure)==failure and mul(failure,failure)==failure
    rows.append(dict(kind='test',support=['c'+str(v//3)]+wires,location=v,failure=raw(failure)))
def hop(v,c,P,k,B,sgn=1):
    u=parent[v]
    clocks=['c'+str(u//3)]+(['c'+str(v//3)] if u//3!=v//3 else [])
    rows.append(dict(kind='ends',support=clocks,levels=[u,v]))
    W,n=w[k]
    b=conjugate(W,B,n)
    phase=(-1-sgn*ii)/2
    if c=='pair':
        # literal A=-I+2 |11><11| on logical h and the exterior a_{j+1}
        assert len(clocks)==1
        assert w['b5']==(M,1) and w[e]==(M,1)
        P=plus(ident(16),scale(kron(first,first),-1))
        A=plus(ident(16),scale(P,-2))
        contact(u,v,['b5',e],scale(A,phase))
        # h and e are untouched between these two contacts
        assert k=='b'+str(j)
    else:
        C,m=w[c]
        A=conjugate(C,plus(M,scale(P,-2)),m)
        contact(u,v,[c],scale(A,phase))
        w[c]=(mul(C,plus(M,scale(P,sgn*ii-1))),m)
    contact(u,v,[k],scale(b,phase*ii*sgn))
    assert mul(A,A)==ident(len(A)) and mul(b,b)==M and adj(A)==A and adj(b)==b
    w[k]=(mul(W,plus(M,scale(B,sgn*ii))),n*2)
    if c=='pair':
        # For each (a,c) use the scalar eigenvalue of A to recover the logical gate.
        for a in range(16):
            value=int(a//4%2==1 and a%2==1)
            assert A[a][a]==2*value-1
            Tgt=plus(scale(M,A[a][a]),scale(b,sgn*ii))
            target=scale(mul(adj(w[k][0]),mul(Tgt,W)),Z(1)/(2*n))
            assert target==(M if value else scale(B,sgn*ii))
        g.labels[v]=(e,k,'pair',None)
    else:
        gate=plus(kron(plus(M,scale(P,-1)),M),kron(P,B))
        assert mul(gate,gate)==ident(16)
        Tgt=plus(kron(A,M),kron(M,scale(b,ii*sgn)))
        logical=scale(mul(adj(kron(w[c][0],w[k][0])),mul(Tgt,kron(C,W))),Z(1)/(2*m*n))
        assert logical==gate
        g.labels[v]=(c,k,4,table(gate))

for wire in list(dims)[:6]:
    test(4,[wire],second)
w=frames()
hop(5,'a0',first,'b5',high)
guard=diag([int(h%2+h//2+b%2==1) for h,b in product(range(4),repeat=2)])
W,n=w['b5']
test(5,['b5','b0'],conjugate(kron(W,M),guard,n))
for a,h,b in product(range(2),repeat=3):
    t=(b,0,0,0,0,h,a,0,0,0,0,0)
    out=apply(g,[5],{t:poly(1)})
    assert out=={t[:5]+(h+2*a,)+t[6:]:poly(1)}
    pos=(h+2*a)*4+b
    assert guard[pos][pos]==int(h+a+b==1)
w=frames()
for j in range(4):
    b='a0' if not j else 'b'+str(j-1)
    k='b'+str(j)
    z='b'+str(j+1)
    e='a'+str(j+1)
    l=6+6*j
    hop(l,b,first,z,high)
    hop(l+1,'pair',None,k,high)
    hop(l+2,z,diff,k,upper)
    hop(l+3,z,both,k,F)
    hop(l+4,'pair',None,k,high,-1)
    if j<3:hop(l+5,b,first,z,high)
for v,r in enumerate([('a5',first,'b3',low),('b4',first,'b5',high),('b5',second,'b4',low),('a5',first,'b5',U2)],29):
    hop(v,*r)
for k,R in [('b3',bare),('b4',bare),('b5',line(x))]:
    W,n=w[k]
    test(32,[k],conjugate(W,plus(M,scale(R,-1)),n))

def move(v,vec):
    e,k,r,L=g.labels[v]
    if r!='pair':return apply(g,[v],vec)
    a=list(dims).index(e)
    j=list(dims).index(k)
    return {u[:j]+(u[j]^(0 if u[5]%2 and u[a]%2 else 2),)+u[j+1:]:c for u,c in vec.items()}

def back(a):
    ans=defaultdict(dict)
    for b in product(range(2),repeat=3):
        state=b+(0,2*b[-1],0)+a
        vec={state[:5]+(h,)+a:poly(coef) for h,coef in enumerate(x) if coef!=0}
        for v in range(32,5,-1):vec=move(v,vec)
        assert all(all(k<2 for k in u) and u[6:]==a for u in vec)
        assert (sum(q*q for q in vec.values())-D)%mod==0
        for u,s in vec.items():
            for l,z in vec.items():
                p0,p1=u[:6],l[:6]
                ans[p0][p1]=(ans[p0].get(p1,0)+s*z)%mod
    return {b:{l:v for l,v in t.items() if v} for b,t in ans.items()}
from r3_eliminate import rows as independent
words=list(product(range(2),repeat=6))
counts=Counter()
for a in words:
    pull=back(a)
    ref=independent(a,True)
    buckets=defaultdict(list)
    for b,values in ref.items():
        for i,s in enumerate(values):
            if s:buckets[i].append((b,s))
    gram=defaultdict(lambda:defaultdict(Poly))
    for block in buckets.values():
        for b,r in block:
            for l,v in block:gram[b][l]+=r*v
    for b in words:
        f=pull.get(b,{})
        assert f=={l:v%mod for l,v in gram[b].items() if v%mod}
        counts['all']+=1
        if not valid(a,b):
            if f:counts['invalid nonzero']+=1
            continue
        counts['legal']+=1
        target={}
        for l in words:
            if not valid(a,l):continue
            q=d
            for j in range(6):
                q=q*symbol(1,b[j-1],a[j],l[j],l[j-1],b[j])%mod
            if b==l:q+=1
            if q:target[l]=q
        assert f==target
        counts['elements']+=len(f)
print('all pulled-back columns including unguarded illegal',counts)
assert counts=={'all':4096,'legal':322,'elements':1836,'invalid nonzero':1221}
counts=Counter((r['kind'],len(r['support'])) for r in rows)
assert max(n for k,n in counts)==3
print('contact counts',counts)
spec=dict(dimensions=dims,clock=clock,triangle_offsets=[[0,0],[1,0],[0,1]],entries=rows,
    convention='A60, A44 with conjugate phase for inverse routes. The clock part of ends, forward or test uses the joint clock states of (1), including vacancies on intersite hops. Matrices include the forward minus. R0,R1,R2 are translated clock cells. blocked_hop = factor times (1) with V=I times remaining level projectors.')
Path('results/r4_fib14.json').write_text(json.dumps(spec,separators=(',',':'))+'\n')
