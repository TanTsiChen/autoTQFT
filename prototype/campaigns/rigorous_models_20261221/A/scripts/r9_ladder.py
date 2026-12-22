"""Exact mod-two support ranks on a honeycomb strip. Zero nullity lifts.
The values parameterize a fixed, two-site cell."""
import measure
from itertools import product
measure.begin()
def bits(mask):
    while mask:
        b=mask & -mask
        yield b.bit_length()-1
        mask^=b
def paritysum(a):
    y=0
    for x in a:y^=x
    return y
def independent(rows,n):
    T=[0]*n
    count=0
    for row in rows:
        while row:
            i=row.bit_length()-1
            if not T[i]:
                T[i]=row
                count+=1
                if count==n:return T
                break
            row^=T[i]
    return T
def kernel(rows,n):
    T=independent(rows,n)
    D=[];k=0
    for i,t in enumerate(T):
        if t:D.append(paritysum(D[j] for j in bits(t^(1<<i))))
        else:D.append(1<<k);k+=1
    return D,k
def outer(a,b,n):
    return paritysum(b<<(j*n) for j in bits(a))
def compose(A,B):
    return [paritysum(B[i] for i in bits(x)) for x in A]
def make_dimer(M):
    # M has one 9-bit mask for each constraint
    return kernel(M,9)
def pair(d,d0,i,j,rows):
    # contract i on first dimer and j on second (0=left,1=right)
    out=[]
    for a,b in product(range(3),repeat=2):
        for R in rows:
            h=0
            for k in bits(R):
                x,y=divmod(k,3)
                h^=outer(d[3*a+x if i else 3*x+a],d[3*b+y if j else 3*y+b],d0)
            out.append(h)
    return out
def horizontal(V,C,h):
    # Column-to-column equations after vertical restrictions. The two
    # horizontal contacts act between corresponding upper and lower dimers.
    for T in h:
        for i in range(C):
            for j in range(C):
                a=b=0
                for k in bits(T):
                    x,y=divmod(k,C)
                    a^=outer(V[C*x+i],V[C*y+j],max(V).bit_length())
                    b^=outer(V[C*i+x],V[C*j+y],max(V).bit_length())
                yield a
                yield b
def nextstep(A,B,d,t,r,Q):
    # A[m,b] maps a prefix of dimension d and its new letter b to a space
    # of dimension t. Impose Q on b,c in the extended basis t*c.
    for a in range(d):
        for row in Q:
            y=0
            for k in bits(row):
                b,c=divmod(k,r)
                y ^= A[a*r+b]<<(c*t)
            yield y
def strip(M,V,H,steps):
    K,d=make_dimer(M)
    assert d==9-len(M)
    E,a=kernel(pair(K,d,0,1,V),d*d)
    T=list(horizontal(E,d,pair(K,d,0,1,H)))
    R=[t for t in independent(T,a*a) if t]
    B,b=kernel(R,a*a)
    hist=[d,a,b]
    j=a
    while b and len(hist)<=steps:
        if a*b>12000:break
        B,u=kernel(nextstep(B,None,j,b,a,R),a*b)
        hist.append(u)
        j,b=b,u
    return hist
if __name__=="__main__":
    # 3 lines, fixed binary matrices
    for M,V,H in [([161,94,311],[273],[174]),([161,94],[273,174],[189]),([161,94,311],[273],[373]),([161,94],[273,311],[373])]:
        print(M,V,H,strip(M,V,H,3),flush=True)
