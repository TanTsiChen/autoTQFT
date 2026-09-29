from sympy import sqrt, Rational as Q, nsimplify, real_roots, symbols, Poly, simplify, sign
m=symbols('m')
def P(n,mm): return mm**3-2*n*mm**2-2*(n+1)*mm+(n+1)**2
def slack_ng(n,mm):
    d=(mm+sqrt(mm**2+4*n))/2
    return n+mm*d+1-mm**2-mm
# (1) equivalence set of P_n<=0 vs budget formula, integer m, n=50
n=50
bad=[]
for mm in range(0,3*n):
    b = (slack_ng(n,mm)>=0) if mm>=1 else True
    p = P(n,mm)<=0
    if b!=p: bad.append(mm)
print("n=50 integer m where P<=0 and budget disagree:", bad[:20], "... count", len(bad))
print("(n+1)/2 =", Q(n+1,2), " middle root ~", [r.evalf(8) for r in real_roots(Poly(P(n,m),m))])
print("P_50(10)=",P(50,10)," slack(50,10)>0:", slack_ng(50,10).evalf())
# (2) Lemma G with non-integer t
def f(t,u,k):
    d=(k+sqrt(k**2+4*t))/2
    return k**2+k-1-u-k*d
for (t,u,k) in [(Q(1,2),0,1),(Q(19,10),0,2),(Q(5,2),1,4)]:
    val=f(t,u,k)
    print("t,u,k=",t,u,k," f=",val.evalf(10)," f<=0:",bool(val<=0)," k<=t+u:",k<=t+u)
# (3) Ising: n=2,m=0 near-group, d=sqrt2 irrational, FPdim=4
print("Ising d=",sqrt(2)," FPdim=",2*2+0)
