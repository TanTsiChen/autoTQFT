"""Window certificate for uniform anisotropy 4J."""
from phys17_equal import square,core,positive,shift,moments,electric,cross,M,Q,L,R
from itertools import product
from collections import Counter
def vacancy():
    # columns of length three, count independent subsets of the closed union
    p={(0,j) for j in range(3)}
    w={(a+i,b+j) for a,b in p for i,j in ((0,0),(1,0),(0,1),(-1,0),(0,-1))}
    v={(a+i,b+j) for a,b in p for i,j in product(range(2),repeat=2)}
    assert len(w)==11 and len(v)==8
    h,g=Q(51,1600),Q(5,288)
    Z=Q(0); counts=Counter()
    for mask in product((0,1),repeat=len(w)):
        picked={y for x,y in zip(mask,sorted(w)) if x}
        if any((i+1,j) in picked or (i,j+1) in picked for i,j in picked): continue
        avail=len(v-{(i+u,j+t) for i,j in picked for u,t in product(range(2),repeat=2)})
        counts[len(picked),avail]+=1
        Z+=h**len(picked)*(1+g)**avail
    print('triple W count by W occupied, free G',sorted(counts.items()))
    print('triple vacancy floor',1/Z, (10**6/Z).floor())
    return 1/Z

def trial(q,ix,hops,d):
    k,v,l,r=core(d,0)
    b=k.inv()
    h={}
    for w,i in ix.items():
        a1,a2,c=w
        h[w]=Q(0)
        if (a1>0)!=(a2>0):
            j=4*((a1 or a2)-1+3*(a1!=0))+c
            h[w]=b[j,r if a1 else l]/(b[j,l]+b[j,r])
    assert all(0<=a<=1 for a in h.values())
    energy=q[ix[L],0]*h[L]**2+q[ix[R],0]*h[R]**2
    for w,u,op,g in hops:
        diff=1-h[w]-h[u] if op=='transfer' else h[w]-h[u]
        if op!='transfer' and h[w]*h[u]!=0:
            assert (w[0]>0)==(u[0]>0)
        energy+=g*q[ix[w],0]*q[ix[u],0]*diff**2
    return energy

def uniform(release):
    x=Q(1,4); d=4; m=Q(1,40)
    s,u,ix,edges=square(x,d,release)
    positive(s,m)
    print('release',release,'states',len(ix),'occupied edges',len(edges))
    k,v,l,r=core(d,0)
    b=k.inv()
    print('det',k.det(),'self',b[l,l],b[r,r],'cross',b[l,r],'r',moments(k,v,0)[0])
    W=moments(s,u,0);G=electric(Q(0))
    A=moments(s,u,m);B=electric(m)
    def ceil(q): return (q*10**6).ceil()
    print('upper millionths',[(list(map(ceil,c))) for c in (W,G,A,B)])
    assert W[0]<Q(617,1000) and W[1]<Q(51,100)
    assert G[:2]==[Q(2,3),Q(5,18)]
    for i,j in ((5,4),(4,1)):
        t=[x*x*(i*(A[a]+A[a+1])+j*(B[a]+B[a+1])) for a in (0,1)]
        print('counts',i,j,'continuation upper millionths',list(map(ceil,t)))
        assert max(t)<Q(85,100)
        assert (i*W[0]+j*G[0])*x**2<Q(9,25)
    z=Q(9,25)
    print('cross at cap',cross(d,z), 'lower millionths',(10**6*cross(d,z)).floor())
    assert cross(d,z)>Q(11,10000)
    assert 2/((4+z)*((4+z)**2-4))>Q(11,10000)
    q=s.solve(u)
    price=trial(q,ix,edges,d)
    # Bound the trial normalization using the summed discrepancy of the
    # coincident pins, as in (16), including the contraction factor 1/4.
    gap_cap=Q(163,100)*price/(1-x*x*W[1]*Q(163,400))
    print('trial price upper millionths',ceil(price),'gap upper millionths',ceil(gap_cap))
    assert gap_cap<Q(1,140)
    assert price < Q(4261,10**6)
    s0,u0,ix0,ed0=square(Q(0),d,release)
    assert trial(s0.solve(u0),ix0,ed0,d)==b[l,r]
    print('zero source trial cost exactly',b[l,r])
if __name__=='__main__':
    p=vacancy()
    uniform(True)
    uniform(False)
    prod=(1+Q(51,1600))**(-11)*(1+Q(5,288))**(-8)
    print('coarser unrestricted vacancy floor',prod,'millionths',(10**6*prod).floor())
    assert p>prod>Q(616,1000)
    assert prod*Q(399,400)>Q(783,1000)**2
    assert (1-prod)/400 < Q(32,1000)**2
    assert Q(3,4)**2 * Q(13,8) * Q(11,10000)>Q(1,1000)
    assert Q(163,100)*Q(4261,10**6)/(1-Q(51,1600)*Q(163,400))<Q(1,140)
    for c,sgn in ((Q(13,8),1),(Q(163,100),-1)):
        assert (9-2*c)>0 and sgn*((9-2*c)**2-33)>0
