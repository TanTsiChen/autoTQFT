"""Occupied matrices in (5)-(6) and a finite-density order check."""
import limits
from sympy import Matrix, Rational as R, eye, diag, sqrt, kronecker_product as kron

def atom(D, d, two=False, full=False, x=0, shift=0):
    """Rows are indexed from zero in this file. Left and right sources are returned."""
    A=Matrix([[D,-1,-1,0],[-1,D,0,-1],[-1,0,D+d,-1],[0,-1,-1,D+d]])
    B=A if two else A[:2,:2]
    W=diag(A,B)
    W[1,5]=W[5,1]=-1
    if full:
        assert not two
        W=diag(W,kron(A,eye(2))+kron(eye(4),B)+shift*eye(8))
        for i in range(4):
            W[i,6+2*i]=W[6+2*i,i]=-x
        for i in range(2):
            W[4+i,10+i]=W[10+i,4+i]=-x
    return W,2,6 if two else 4

def block(T,x,m):
    S,l,r=T
    u=eye(S.rows)[:,l]+eye(S.rows)[:,r]
    q=(S-m*eye(S.rows)).inv()
    N=S.inv()
    a,b,c=[(u.T*q**k*u)[0] for k in [1,2,3]]
    return x**2*Matrix([(u.T*N*u)[0],(u.T*N*N*u)[0],b+2*c,a+b])

def e(D):
    return Matrix([[D,-sqrt(2),0],[-sqrt(2),D,-sqrt(2)],[0,-sqrt(2),D]]),0,2

if __name__=='__main__':
    # B452. Check the finite example against the two bounding matrices
    # at all shifts used for interval moments and the worst local estimate.
    base,_,_=atom(3,1)
    x=R(1,5)
    high,_,_=atom(3,1,False,True,x)
    finite,_,_=atom(3,1,False,True,x,2)
    assert finite-high==diag(*([0]*6+[2]*8))
    for z in [-R(1,10),0,R(72603229199650681,216409315866614875)]:
        large=(high+z*eye(14)).inv()
        mid=(finite+z*eye(14)).inv()
        low=diag((base+z*eye(6)).inv(),0,0,0,0,0,0,0,0)
        for k in range(1,4):
            assert all(t>=0 for t in low**k)
            assert all(t>=0 for t in large**k-mid**k)
            assert all(t>=0 for t in mid**k-low**k)
        assert large-mid==large*(finite-high)*mid
        print('shift',z,'ordered powers through three, 14 x 14')
    for v0 in [0,2]:
        unperturbed,l,r=atom(3,1,False,True,0,v0)
        assert unperturbed.inv()[:6,:6]==base.inv()
        assert unperturbed.inv()[l,r]==R(1,91)
    print('PASS finite V=2J resolvent inequalities and the unperturbed inverse')
