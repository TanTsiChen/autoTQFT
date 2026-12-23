"""Finite-drive rational certificates in both 27 and 63 occupied spaces."""
from phys17_gas import core,cross,square,positive,moments,electric,M,Q,L,R

def trial(q,ix,hops,x0,d):
    k,v,l,r=core(d,0)
    b=k.inv()
    h={}
    for w,i in ix.items():
        a1,a2,c=w
        h[w]=Q(0)
        if (a1>0)!=(a2>0):
            j=4*((a1 or a2)-1+3*(a2!=0))+c
            # core() orders B-only first, then A-only.
            j=(j+12)%24
            h[w]=b[j,r if a1 else l]/(b[j,l]+b[j,r])
    assert all(0<=a<=1 for a in h.values())
    energy=q[ix[L],0]*h[L]**2+q[ix[R],0]*h[R]**2
    for w,u,op,g in hops:
        diff=1-h[w]-h[u] if op=='transfer' else h[w]-h[u]
        if op!='transfer' and h[w]*h[u]!=0:
            assert (w[0]>0)==(u[0]>0)
        energy+=g*q[ix[w],0]*q[ix[u],0]*diff**2
    return energy

def certificate(release,d=2,x0=Q(1,5)):
    m=Q(1,40)
    s,u,ix,edges=square(x0,d,release)
    print('A,B independent',release,'dimension',len(ix),'edges',len(edges))
    pow10=10**6
    def ceil(z): return (z*pow10).ceil()
    print('max row sum of shifted inverse < in millionths',ceil(positive(s,m)))
    W=moments(s,u,0)
    G=electric(Q(0))
    A=moments(s,u,m)
    B=electric(m)
    print('tilted moments, upper millionths',list(map(ceil,A)),list(map(ceil,B)))
    print('untilted r,h',list(map(ceil,W[:2])),list(map(ceil,G[:2])))
    for i,j in ((5,4),(4,1)):
        c=[x0*x0*(i*(A[a]+A[a+1])+j*(B[a]+B[a+1])) for a in (0,1)]
        print('counts',i,j,'continuation upper millionths',list(map(ceil,c)))
        assert max(c)<Q(71,100)
    assert W[0]<Q(664,1000) and W[1]<Q(336,1000)
    assert G[:2]==[Q(6,5),Q(26,25)]
    assert x0**2*(5*W[0]+4*G[0])<Q(13,40)
    assert x0**2*(4*W[0]+G[0])<Q(13,40)
    assert positive(s,m)<Q(5,2)
    z=Q(13,40)
    print('lambda cap',z,'cross at cap',cross(d,z))
    assert cross(d,z)>Q(1,4000)
    assert 2/((3+z)*((3+z)**2-4))>Q(1,4000)
    p=(1+x0**2*Q(336,1000))**(-11)*(1+x0**2*G[1])**(-8)
    print('vacancy floor in millionths',(p*pow10).floor())
    print('ratio floor for variance test',(p*(1-Q(1,2500))*pow10).floor())
    assert p*(1-Q(1,2500))>Q(787,1000)**2
    assert Q(767,1000)**2*Q(13,8)/4000>Q(1,4200)
    assert 9-2*Q(13,8)>0 and (9-2*Q(13,8))**2>33
    assert 0<9-2*Q(163,100) and (9-2*Q(163,100))**2<33
    q=s.solve(u)
    price=trial(q,ix,edges,x0,d)
    print('trial price upper millionths',ceil(price))
    print('gap upper millionths',ceil(Q(163,100)*price/(1-3*x0*x0*W[1])))
    k,v,l,r=core(d,0)
    s0,u0,ix0,ed0=square(Q(0),d,release)
    assert trial(s0.solve(u0),ix0,ed0,Q(0),d)==k.inv()[l,r]
    print('zero source trial cost exactly',k.inv()[l,r])
if __name__=='__main__':
    for release in (True,False): certificate(release)
