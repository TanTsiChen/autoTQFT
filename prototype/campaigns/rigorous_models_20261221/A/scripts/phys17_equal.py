"""Exact rational occupation graphs and full scalar comparison.

No spectra are sampled. The optional screen reports rational inequalities
for fixed rational endpoints, including ones which fail the sufficient test.
"""
from itertools import product
import sys,measure
measure.begin()
from flint import fmpq as Q, fmpq_mat as M

vac=(0,0,0)
L=(1,0,0)
R=(0,3,3)

def square(x,d,release):
    words=[w for w in product(range(4),repeat=3) if w!=vac and (release or not (w[0] and w[1]))]
    ix={w:i for i,w in enumerate(words)}
    n=len(words)
    s=M(n,n); u=M(n,1)
    u[ix[L],0]=u[ix[R],0]=1
    hops=[]
    def arrow(v,h=1,op='strong'):
        if v not in ix: return
        j=ix[v]
        assert i!=j and not s[i,j]
        s[i,j]=s[j,i]=-h
        hops.append((w,v,op,h))
    for i,w in enumerate(words):
        a,b,c=w
        s[i,i]=d*((a!=0)+(b!=0))+d*(c!=0)
        for k,z in enumerate(w):
            if z in (1,2): arrow(w[:k]+(z+1,)+w[k+1:],2)
        if a==3 and not b: arrow((0,1,c),1,'transfer')
        if not c: arrow((a,b,1),(a!=0)+(b!=0))
        if not a: arrow((1,b,c),x,'single')
        if not b and not c: arrow((a,3,3),x,'pair')
    return s,u,ix,hops

def shift(s,m):
    a=M(s)
    for i in range(s.nrows()): a[i,i]+=m
    return a

def core(d,z):
    # The 24 states with one ion in A,B and any C.
    s,u,ix,_=square(Q(0),d,False)
    ids=[i for w,i in ix.items() if w[0] or w[1]]
    k=shift(M([[s[i,j] for j in ids] for i in ids]),z)
    v=M([[u[i,0]] for i in ids])
    return k,v,ids.index(ix[L]),ids.index(ix[R])

def positive(s,m):
    # A strictly positive vector sent to 1 certifies positivity by scaled row sums.
    t=shift(s,-m)
    w=t.solve(M([[1]]*s.nrows()))
    assert min(w.entries())>0
    assert all(t[i,j]<=0 for i in range(t.nrows()) for j in range(i))
    return max(w.entries())

def moments(s,u,m):
    t=shift(s,-m)
    q=t.solve(u)
    return [(u.transpose()*q)[0,0],(q.transpose()*q)[0,0],2*(q.transpose()*t.solve(q))[0,0]]

def electric(m):
    return [Q(1)/(2-m)+Q(1)/(6-m), Q(1)/(2-m)**2+Q(1)/(6-m)**2, Q(2)/(2-m)**3+Q(2)/(6-m)**3]

def cross(d,z):
    k,v,l,r=core(d,z)
    return k.inv()[l,r]

def bounds(x,d,release,m,screen=False):
    print('x',x,'cost C',d,'internal release',release,'m',m)
    s,u,ix,hops=square(x,d,release)
    print('states',len(ix),'occupied edges',len(hops),'of which weak',sum(k in ('single','pair') for _,_,k,h in hops))
    pos=positive(s,m)
    q=s.solve(u)
    W=moments(s,u,0); G=electric(Q(0))
    WT=moments(s,u,m);GT=electric(m)
    def ceil(v,a=1000000): return (a*v).ceil()
    def floor(v,a=1000000): return (a*v).floor()
    print('upper in millionths,', 'shifted inverse test',ceil(pos),'r,h',list(map(ceil,W[:2])))
    print('tilted moments W,G',list(map(ceil,WT)),list(map(ceil,GT)))
    print('G-test', [ceil(x*x*(4*(WT[j]+WT[j+1])+GT[j]+GT[j+1])) for j in (0,1)])
    print('W-test', [ceil(x*x*(5*(WT[j]+WT[j+1])+4*(GT[j]+GT[j+1]))) for j in (0,1)])
    lam=x*x*(5*W[0]+4*G[0])
    print('lambda',ceil(lam),'triple vacancy loss',ceil(x*x*(11*W[1]+8*G[1])),'two loss',ceil(x*x*(8*W[1]+6*G[1])))
    print('floor c shifted',floor(cross(d,lam),10**9),'in billionths')
    transfer=sum(q[ix[w],0]*q[ix[v],0] for w,v,k,h in hops if k=='transfer')
    print('transfer upper per discrepancy, millionths',ceil(transfer))
    if screen: return
    return s,u,ix,hops

def report(d):
    k,v,l,r=core(d,0); b=k.inv()
    print('cost C',d,'core det',k.det(),'cofactor',b[l,r]*k.det())
    print('self',b[l,l],b[r,r],'cross',b[l,r],'r,h',moments(k,v,0)[:2])
    for z in (Q(1,4),Q(1,3),Q(3,8),Q(2,5),Q(1,2)):
        print('shift',z,'c',cross(d,z),'floor millionths',(10**6*cross(d,z)).floor())

if __name__=='__main__':
    for d in (4,5):
        report(d)
        for release in (True,False):
            bounds(Q(1,4),d,release,Q(1,40),True)
