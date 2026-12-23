"""Independent rational verification using Taylor coefficients of scalar Schur functions.
No imports from any model calculation. The coefficients are at negative real shifts.
"""
import limits
from fractions import Fraction as R
# 2-jets in x with factorial-free coefficients
class Jet:
    def __init__(self,a,b=0,c=0):self.f=(R(a),R(b),R(c))
    @staticmethod
    def jet(a):return a if isinstance(a,Jet) else Jet(a)
    def __add__(self,k):
        return Jet(*(a+b for a,b in zip(self.f,self.jet(k).f)))
    __radd__=__add__
    def __neg__(self):return Jet(*(-i for i in self.f))
    def __sub__(self,k):return self+-self.jet(k)
    def __rsub__(self,k):return -self+k
    def __mul__(self,k):
        a,b,c=self.f; d,e,f=self.jet(k).f
        return Jet(a*d,a*e+b*d,a*f+b*e+c*d)
    __rmul__=__mul__
    def inv(self):
        a,b,c=self.f
        return Jet(1/a,-b/a**2,b*b/a**3-c/a**2)
    def __truediv__(self,k):return self*self.jet(k).inv()
    def __rtruediv__(self,k):return self.inv()*k
def electric(z):return 1/(1+z)+1/(5+z)
def dipole(z,s):
    # Eliminate rows 1 and 4 of a square. Remaining two have a common self energy.
    a=3+z;b=4+z
    h=1/a+1/b
    return 1/(b-h-h*h/(a+s-h))
def W(z):return 2*dipole(z,-1)
def legacy(z):
    r=1/(1+z);k=1/(2+z);t=1/(3+z);q=1/(5+z)
    base=r+2*t+q
    bright=(r-2*t+q)/8
    y=base/32
    den=1-y*(r+k)
    return (2*base+4*r+4*y*r*r/den+4*bright*bright*(r+k)/den,
            4*(r-k)/den,4*bright*bright*(r+k)/den)
def obs(F):
    a,b,_=F(Jet(0,-1)).f
    r,s,t=F(Jet(-R(1,40),-1)).f
    return a,b,s+2*t,r+s
w=obs(W);g=obs(electric)
assert w[:2]==(R(17,27),R(73,243)) and g[:2]==(R(6,5),R(26,25))
for i,j in [(5,4),(4,1),(4,5)]:
    z,n,r,s=((i*a+j*b)/25 for a,b in zip(w,g))
    if i==5:
        C=(dipole(z,-1)-dipole(z,1))/2
    else:C=(electric(z)-2/(3+z))/4
    assert n<R(7,20) and max(r,s)<R(9,10)
    assert C>R(1,320)
    print('closed centers',i,j,'ratio ceilings per thousand',1+int(r*1000),1+int(s*1000),
          'conductance minus 1/320 per billion, floor',int((C-R(1,320))*10**9))
z,n,r,s=(13*a/400 for a in obs(lambda z:legacy(z)[0]))
assert n<R(1,4) and z<R(4,15) and max(r,s)<R(9,10)
val,A,B=legacy(R(4,15))
assert R(3,4)*min(A,B)>R(1,128)
print('satellite comparison, margin after subtracting 1/128',R(3,4)*min(A,B)-R(1,128))
# Check the block conservation of energy on the two-terminal networks,
# explicitly eliminating interior vertices for nine distinct positive shifts.
def eliminate(A):
    while len(A)>2:
        a=A[-1][-1]
        assert a>0
        A=[[v-u[-1]*w[-1]/a for v,w in zip(u[:-1],A[:-1])] for u in A[:-1]]
    return A
for z in (R(k,16) for k in range(9)):
    a,b=3+z,4+z
    # Two boundaries, then each square in cyclic order from the source.
    edges=[(0,2),(1,6),(4,8)]
    for i in [2,6]:edges.extend([(i+j,i+(j+1)%4) for j in range(4)])
    M=[[R(0)]*10 for _ in range(10)]
    for i,t in enumerate([0,0,b,a,a,b,b,a,a,b]):M[i][i]=R(t)
    for i,j in edges:M[i][j]=M[j][i]=R(-1)
    # Compute q using Cramer's two-terminal row sums (interior solve).
    T=[row[2:]+[-row[0]-row[1]] for row in M[2:]]
    for i in range(8):
        T[i]=[v/T[i][i] for v in T[i]]
        for j in range(8):
            if i!=j:T[j]=[x-T[j][i]*y for x,y in zip(T[j],T[i])]
    q=[R(1),R(1)]+[r[-1] for r in T]
    Lap=[[R(0)]*10 for _ in range(10)]
    for i,j in edges:
        c=q[i]*q[j]
        Lap[i][i]+=c;Lap[j][j]+=c;Lap[i][j]-=c;Lap[j][i]-=c
    c=(dipole(z,-1)-dipole(z,1))/2
    assert eliminate(Lap)==[[c,-c],[-c,c]]
print('nine shifted weighted Dirichlet reductions passed')
