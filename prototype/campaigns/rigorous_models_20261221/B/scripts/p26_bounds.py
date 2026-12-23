"""Certify the positive comparison for all three occupied graphs, including the
maximal graph at zero A-B repulsion, x=1/5. Exact symbolic inequalities only.
"""
import limits
from sympy import Rational as R, Matrix, symbols, eye, factor
from p26_probe import atom, e, block
from p26_vacancy import floor

x,m=R(1,5),R(1,10)
z=symbols('z')
G=e(3)
S,gl,gr=G
g=block(G,x,m)
assert g[:2]==[R(6,125),R(26,625)]
def checkpiv(A):
    p=(A-eye(A.rows)/2).LDLdecomposition(hermitian=False)[1].diagonal()
    assert all(j>0 for j in p)
    return list(p)
def units(T):
    S,l,r=T
    return eye(S.rows)[:,l]+eye(S.rows)[:,r]
print('G pivots',checkpiv(S),'G ratios',g.T)
assert factor((S+z*eye(3)).inv()[gl,gr])==2/((z+1)*(z+3)*(z+5))
for case in [449,450,451]:
    direct=case==449
    core=atom(3,1,direct)
    W=atom(3,1,direct,case==451,x)
    T,l,r=core
    A=W[0]
    u=units(core)
    p=checkpiv(A)
    print('B'+str(case),'dimension',A.rows,'min pivot after 1/2 shift',min(p))
    sh=factor((T+z*eye(T.rows)).inv()[l,r])
    print('symbolic conductance',sh,'unshifted',sh.subs(z,0))
    print('r, beta (at zero drive)',(u.T*T.inv()*u)[0],(u.T*T**-2*u)[0])
    assert sh.subs(z,0)==(R(49,7344) if direct else R(1,91))
    if not direct:
        assert factor((2*z+7)/sh)==z**6+20*z**5+160*z**4+652*z**3+1416*z**2+1535*z+637
    w=block(W,x,m)
    rho=R(1,80) if direct else R(3,200)
    assert w[1]<rho
    C=R(1,320 if direct else 175)
    for nw,ng in [(5,4),(4,5),(4,1)]:
        a,b,h,k=nw*w+ng*g
        assert max(h,k)<R(49,50)
        test=sh.subs(z,a) if nw==5 else 2/((1+a)*(3+a)*(5+a))
        assert test>C
        print('closed',nw,ng,'ceilings in millionths: shift, sum rho, two continuation ratios',
              *[int(j*10**6)+1 for j in (a,b,h,k)],'c lower millionths',int(test*10**6))
        if nw==5:assert a<(R(8,25) if direct else R(42,125))
        else:assert a<R(9,25)
    u=A.inv()*units(W)
    c_up=u[1]*u[5]
    b_up=R(1,38 if direct else 22)
    assert c_up*R(153,100)<b_up
    print('constant trial vector, u_1 u_5 (zero based)',c_up,'physical gap upper factor',b_up)
    p3=R(127,200) if direct else R(31,50)
    for n in (1,2,3):assert floor(n,rho,g[1])>p3
    assert 1/((1+rho)**4*(1+g[1])**5)>p3
    gap=R(1,360 if direct else 200)
    assert gap*x**2/m<=R(1,500)
    a,b,q=(R(796,1000),R(28,1000),R(589,1000)) if direct else (R(786,1000),R(28,1000),R(574,1000))
    assert p3*R(499,500)>a**2 and (1-p3)/500<b**2 and (a-b)**2>q
    delta=R(1527,1000)
    assert (6-delta)**2>20 and (6-R(153,100))**2<20
    assert 2*(4-R(283,100))>delta and R(283,100)**2>8
    assert q*delta*C>gap
    print('p >',p3,'mass >',q,'margin',q*delta*C-gap,'gap >',gap,'x^2, endpoint',gap*x*x)
print('PASS scalar gas, local weighted bounds, physical interval and uniform margins')
