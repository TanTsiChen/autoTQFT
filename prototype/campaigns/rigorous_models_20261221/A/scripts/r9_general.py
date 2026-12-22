"""Independent tree counts, symbolic query coefficient test and volume-independent
gap arithmetic for the general family. No large Hilbert spaces formed."""
import json,measure
from pathlib import Path
from math import isqrt,ceil
from fractions import Fraction as Q
from itertools import product
measure.begin()
def tree_count(s,t):
    ans=(2+2*t)*2**s-2
    assert ans==sum(2**k for k in range(1,s+1))+sum(2*2**s for _ in range(t))
    return ans
def angle_test():
    # Unnormalized Hadamard bras. Every input has amplitude +1 at all plus.
    # Track products of all partial projectors on 3 targets and two controls.
    for x in range(32):
        prefix=[1]
        for j in range(5):
            prefix=[a*int(b==((x>>(4-j))&1)) for a in prefix for b in (0,1)]
        assert sum(prefix)==1 and prefix[x]==1
        active={x:Q(1)}
        cost=5
        for j in range(3):
            other={}
            for bit in (1,-1):
                new={}
                for y,a in active.items():
                    for z,h in [(y,1),(y^(1<<j),bit)]:new[z]=new.get(z,0)+a*h/2
                other[bit]=new
            cost+=sum(h*h for row in other.values() for h in row.values())
            active=other[1]
        assert active=={(x&24)+k:Q(1,8) for k in range(8)}
        assert cost==5+2*(1-Q(1,8))
    # Exact Gaussian integer test on the non-real monomial gate in (18).
    # Erase the target of every basis ket with the unnormalized plus bra.
    # Verify that the physical rows vanish on the intended output and
    # that the homogeneous exit map has full rank.
    def prod(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
    def total(values):
        z=list(values)
        return (sum(a for a,b in z),sum(b for a,b in z))
    def conj(z):return (z[0],-z[1])
    zero,one=(0,0),(1,0)
    for u in range(4):
        a,b=divmod(u,2)
        V=[[((0,1) if b and i else (-1,0) if a else one) if i==(j^a) else zero for j in range(2)] for i in range(2)]
        for i,j in product(range(2),repeat=2):
            assert total(prod(conj(V[h][i]),V[h][j]) for h in range(2))==(int(i==j),0)
            inp=[(int(i==x),0) for x in range(2)]
            expected=(0,1) if b and (i^a) else (-1,0) if a else one
            out=expected if j==(i^a) else zero
            assert total(prod(V[j][x],inp[x]) for x in range(2))==out
    print('complex gate, four control settings and both columns verified in Gaussian integers')
    print('two controls and three erased targets, 32 input columns, common vector and norm passed')
angle_test()
def family(e,m):
    H=6*e+4*m
    s2=Q(1,(isqrt(2*H-1)+1)**2)
    assert s2*H<=Q(1,2)
    k=s2/(2**(2*e+2*m+1)*(1+6*H))
    ry=Q(1,6*H**2)
    assert k<=ry
    # Center of a private position can be omitted from the tree counts.
    # Store (parent, squared amplitude, inverse incoming rate).
    T=[(-1,Q(1),0)]
    def push(p,f,c):T.append((p,T[p][1]*f,1/c));return len(T)-1
    u=0;cut=[]
    for _ in range(6):
        push(u,Q(17,26)**2,Q(1,9));push(u,Q(7,26)**2,Q(1,9))
        u=push(u,Q(9,14)**2,Q(1,12));cut.append(u)
    gates=[(3*e+m,m)]*6+[(5*e+2*m,e+2*m)]*4
    main=[u]
    def rate(s,t):return s2/(2**(t+1)*(1+6*(s+t)))
    for s,t in gates:main.append(push(main[-1],Q(1),rate(s,t)))
    arms=[(main[0],3*e+m,0)]*6
    for j,(s,t) in enumerate(gates):
        arms.extend((q,s,t) for q in main[j:j+2])
    arms.append((main[-1],4*e+2*m,2*e+2*m))
    count=29+3*e+2*m
    for p,s,t in arms:
        assert s+t<=H and rate(s,t)>=k
        count+=tree_count(s,t)
        push(p,s2*(s+2*(1-Q(1,2**t))),Q(1,6*(s+t)**2))
    assert len(T)==56
    assert count==29+3*e+2*m+6*tree_count(3*e+m,0)+12*tree_count(3*e+m,m)+8*tree_count(5*e+2*m,e+2*m)+tree_count(4*e+2*m,2*e+2*m)
    z=[v for p,v,k0 in T]
    tot=sum(z);b=sum(sum(z[i:]) for i in cut)/tot
    assert sum(z[18:])<=Q(49,2)*z[18] and b<Q(945,1000)
    assert tot<3 and min(z)>=z[18]*s2
    def anc(x):
        w=set()
        while x:w.add(x);x=T[x][0]
        return w
    def pin(x,pen):
        return sum(m*(sum(T[h][2]/z[h] for h in anc(i)^anc(x))+pen/z[x]) for i,m in enumerate(z))
    c=pin(0,0)
    G=c/(1-b)
    ds=[pin(18,1/rate(3*e+m,0)),pin(main[-1],1/rate(4*e+2*m,2*e+2*m))]
    inv=ceil(max(G,Q(281,100)*(max(ds)+c/(1-Q(342,1000))),120*H*H,1/ry))
    coarse=ceil(1020/(k*z[18]*s2))
    assert inv<=coarse
    return dict(edge_bits=e,mult_bits=m,sites=count,H=H,initial_squared=s2,tot=tot,beta=b,c=c,G=G,pin=ds,
                min_spine=k,coarse_denominator=coarse,denominator=inv)
out={}
for name,e,m in [('Fib_uniform',1,0),('A4_multiplicity',2,1),('H3',3,0)]:
    p=family(e,m)
    out[name]=p
    print(name,'sites',p['sites'],'denominator',p['denominator'],'coarse',p['coarse_denominator'])
Path('results/r9_general.json').write_text(json.dumps(out,default=str,indent=1)+'\n')
