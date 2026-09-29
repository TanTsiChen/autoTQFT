import sympy as sp
m,n,k,t,u,K,x=sp.symbols('m n k t u kappa x')
# NG identities
P = m**3-2*n*m**2-2*(n+1)*m+(n+1)**2
L = m**2+2*m-2*n-2
print('L^2-m^2 s^2 - 4P =', sp.expand(L**2-m**2*(m**2+4*n)-4*P))
print('P alt =', sp.expand(P-(m**2*(m-2*n-1)+(m-n-1)**2)))
lhs = 4*k**2*n**3*(k-2); rhs = 8*k*n**2+8*k*n-4*n**2-8*n-4
print('4P(kn) - (lhs-rhs) =', sp.expand(4*P.subs(m,k*n)-(lhs-rhs)), ' rhs factor:', sp.factor(rhs))
# Lemma G counterexamples for non-integer t
def slackG(tv,uv,kv):
    d=(kv+sp.sqrt(kv**2+4*tv))/2
    return sp.nsimplify(kv*d-(kv**2+kv-1-uv))
for tv,uv,kv in [(sp.Rational(1,2),0,1),(sp.Rational(3,2),0,2),(sp.Rational(5,2),1,4)]:
    s=sp.radsimp(slackG(tv,uv,kv)); print('LemmaG t,u,kappa=',tv,uv,kv,' kappa*d-(k^2+k-1-u)=',s,'sign',sp.sign(s),' kappa<=t+u?',kv<=tv+uv)
# F0/NG-KN "exactly on m>=(n+1)/2": find integer m < (n+1)/2 with P<=0 (equivalence holds there)
ex=[]
for nv in range(1,40):
    for mv in range(1,(nv+1)//2+1):
        if 2*mv < nv+1 and P.subs({m:mv,n:nv})<=0:
            ex.append((nv,mv,P.subs({m:mv,n:nv}))); break
print('first (n,m,P) with m<(n+1)/2 and P<=0:', ex[:6])
nv,mv=10,3
d=(mv+sp.sqrt(mv**2+4*nv))/2
print('n=10,m=3 slack', sp.nsimplify(sp.expand(d**2+1-mv**2-mv)), float(d**2+1-mv**2-mv), 'P=',P.subs({m:mv,n:nv}))
# slacks
def ngslack(nv,mv):
    d=(mv+sp.sqrt(mv**2+4*nv))/2
    return sp.radsimp(sp.expand(d**2+1-mv**2-mv))
for nv,mv in [(2,1),(2,2),(3,2),(3,3),(3,6),(4,4),(5,5),(1,3),(2,4),(1,2)]:
    s=ngslack(nv,mv); print((nv,mv),s,float(s))
# Ising (TY, n=2, m=0): d irrational, m=0
print('Ising d =', sp.sqrt(2), ' m=0 not in {n,2n}')
