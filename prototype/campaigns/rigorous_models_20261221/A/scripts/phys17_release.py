"""Bound the proof constants without constructing the very large auxiliary radii.
Also test vacuum-column elimination in a noncommuting two-center algebra.
"""
import measure
measure.begin()
from fractions import Fraction as Q
from sympy import Matrix,eye,zeros,kronecker_product as kron,diag
from math import factorial
# Logs below are integer upper bounds on decimal exponents, with no floats.
d=1; s=0
for j in range(1,19):
    d=6+3*d
    s+=18+4*(d+1)
print('upper exponents on R, 1/sigma',d,s)
assert 60+10*(d+1)+20*s<10**12
assert 1000*2**18<10**9
assert 2*9*80*10**9*Q(1,10**18)<Q(1,100)
# 24-state determinant and the data gap margin. Use lower 13/8 on delta.
cc=Q(7592881178,2164702243937)
assert cc*Q(13,8)>Q(1,180)
assert cc*Q(5,4)>Q(1,250)
assert (3-Q(5,4))**2>3
assert Q(9,10)*Q(1,180)-2*Q(1,10**5)>Q(1,250)
# Accepted filter power estimates: |t|^j moments <= 4 (64/w)^j.
big=10**60
for k in range(9):
    moment=4*(64000**(k+1))
    assert 3**k*(2+2*factorial(k)*2**(k+1))*moment<big**4
    assert 5+10*k<=85
assert 2*81*16*big**85<big**86
assert 17-2*8==1 and 87<1000
assert 2*81*3*big**6<big**7
assert 2**5*9*8*big**46<big**60
assert 9*250*20*64**4*4*big**60 < big**70
assert 2*big**70<big**1000//10
print('filter, flow, ball-size, dyadic and min-max margins pass')
# Toy check of the local rotations with a one-qubit data space.
X=Matrix([[0,1],[1,0]]); Z=diag(1,-1)
p=diag(1,0);n=eye(2)-p;I=eye(2)
P=kron(p,p,I)
fa=kron(n,I,4*I+X);fb=kron(I,n,4*I+Z)
H=fa+fb
assert fa*fb != fb*fa
V=kron(X,I,Z)+kron(I,X,X)
def comm(A,B):return A*B-B*A
def gen(F,T,projector):
    inv=(F+projector).inv()-projector
    b=inv*T*projector
    return b.T-b
# Exact rotation suppresses the empty column to first order even using the
# smaller, one-center inverses and noncommuting fast terms.
r1=gen(fa,kron(X,I,Z),kron(p,I,I))+gen(fb,kron(I,X,X),kron(I,p,I))
assert (V+comm(H,r1))*P==zeros(8)
sec=comm(V,r1)+comm(comm(H,r1),r1)/2
ref=-P*V*((H+P).inv()-P)*V*P
assert P*sec*P==ref
r2=gen(H,sec,P)
assert (sec+comm(H,r2))*P==ref
print('two noncommuting centers, single-center inverses, second coefficient',ref[:2,:2])
# After restricting to one occupied center the graph interpolation disappears.
for occupied_neighbor in (0,1):
    for j in (0,1,2):
        for rho in (0,Q(1,2),1):
            activation=j*(1-occupied_neighbor*(1-rho))
            assert 0<=activation<=j
            if not occupied_neighbor:assert activation==j
print('C activation bounded under release, unchanged on an isolated occupied square')

# Optional finite J density on square/square and square/vertex edges.
from itertools import product
N=lambda u:sum(j!=0 for j in u)
for width in (1,3):
    z0=z1=0
    for u in product(range(4),repeat=3):
        for v in product(range(4),repeat=width):
            e=sum(int(i!=0 and j!=0) for i in u for j in v)
            assert e==N(u)*N(v)
            assert (e==0)==(not N(u) or not N(v))
            if e:z1+=1
            else:z0+=1
    print('neighbor width',width,'zero / positive energies',z0,z1)
assert 2*3*3+4*3==30
# Crude norm per primitive cell in J units, using both hopping directions
# and the twelve decomposed triplet lines of strength 2.
norm=16+30+2*(12*2+11)
print('norm sum upper bound per cell with density and |x|<=1',norm)
assert norm<=1000
