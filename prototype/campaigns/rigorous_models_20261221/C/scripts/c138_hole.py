"""Cross-check the cap overlap around a physical 18-mark hexagon.
Trace powers use only small transfer tables for classical height columns."""
import budget
from functools import lru_cache
from itertools import product
from collections import Counter
from c138_read import zero,one,plus,times,minus,ff,lega,column,T,Q
bits=(0,1)
d=(0,0,1,0)
def intval(n):return (n,0,0,0)
def summ(xs):
    s=zero
    for x in xs:s=plus(s,x)
    return s
def mult(xs):
    s=one
    for x in xs:s=times(s,x)
    return s
def cup(m,a,b,n,z):
    return times(ff(1,m,z,b,a,n),ff(1,1,n,n,0,b))
def arc(m,z,n,a,b):return ff(1,m,z,b,a,n)
# Pair flip through an opposite mark under edge reversal, and vacuum
# resolution over the two different intervening choices at a corner.
count=0
for m,n,z in product(bits,repeat=3):
    length=summ(times(cup(m,a,b,n,z),cup(m,a,b,n,z)) for a,b in product(bits,repeat=2))
    assert length==(one if lega(m,z,n) else zero)
    for a,b in product(bits,repeat=2):
        v=cup(m,a,b,n,z)
        assert v==cup(n,b,a,m,z)
        f=arc(m,z,n,a,b)
        if f==zero:
            assert arc(a,z,b,m,n)==zero
            continue
        # Odd cap contributes the inverse gauge of the preceding even cap.
        assert v==times((one,T,Q)[1+n-b],f)
        assert cup(a,m,n,b,z)==times((one,T,Q)[1+a-m],f)
        count+=1
for c,m,n,r,y,a,b in product(bits,repeat=7):
    f=column((m,a,r,b,n),c)[y]
    g=summ(times(ff(a,c,1,b,r,z),times(ff(a,c,1,b,l,z),column((m,a,l,b,n),c)[y]))
           for z in bits for l in bits)
    assert f==g
print('arc identities on all nonzero five-label tiles',count)
@lru_cache(None)
def trans(k,z):
    out=[]
    rows=list(product(bits,repeat=max(1,k)))
    for a in rows:
        vals=[]
        for b in rows:
            if k:
                w=mult(arc(a[i],z,b[i],a[(i+1)%k],b[(i+1)%k]) for i in range(k))
            else:
                w=one if lega(a[0],z,b[0]) else zero
            if w!=zero:vals.append((rows.index(b),w))
        out.append(vals)
    return out
def trace(k,zs):
    Z=zero
    for j in range(1<<max(k,1)):
        v={j:one}
        for z in zs:
            nxt={}
            for i,x in v.items():
                for l,w in trans(k,z)[i]:
                    nxt[l]=plus(nxt.get(l,zero),times(x,w))
            v={i:x for i,x in nxt.items() if x!=zero}
        Z=plus(Z,v.get(j,zero))
    return Z
# Each corner z is fusion of c and the opposite mark. Internal gaps
# all have z=1. Runs of z=0 induce identity transfer for every k.
for k in range(5):
    assert all(row==[(j,one)] for j,row in enumerate(trans(k,0)) if row)
# Important: k>=2 imposes cyclic admissibility also vertically. On
# forbidden columns z=0 is zero, so deleting a zero uses T1*T0=T1.
for k in range(5):
    assert all(trans(k,0)[l]==[(l,one)] for row in trans(k,1) for l,w in row)
@lru_cache(None)
def rank(n):
    z=[1]*n
    U=[trace(k,z) for k in range(5)]
    # X is real symmetric by the two cap identities around the circle.
    # Test tr((X^2-X-I)^2) via tr X^4 -2 tr X^3 -tr X^2 +2 tr X +tr I
    assert summ(times(intval(a),x) for a,x in zip([1,2,-1,-2,1],U))==zero
    # tr B = (tr I + d tr X)/(1+d^2)
    val=plus(U[0],times(d,U[1]))
    assert val==times(intval(val[2]),plus(one,times(d,d))) and val[2]>0
    return U[0][0],U[1][0],val[2]
table=Counter()
for exterior in product(bits,repeat=6):
    for corners in product(*[bits if c else (1,) for c in exterior]):
        n=12+sum(corners)
        table[n]+=1
# Independent direct checks with zero gaps interspersed
for n in sorted(table):
    z=[int(i>=18-n) if i<6 else 1 for i in range(6)]
    z=[s for c in z for s in [1,1,c]]
    for k in range(5):assert trace(k,z)==trace(k,[1]*n)
    print('exterior nonunits, resolutions, dim, tr X, rank B',n,table[n],*rank(n))
assert sum(table.values())==3**6
print('64 external words, 729 spectator resolutions, squared loop residuals vanish')
