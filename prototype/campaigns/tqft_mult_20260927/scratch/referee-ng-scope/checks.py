from sympy import sqrt, Rational, nsimplify, simplify, symbols, real_roots, Poly, S
# Lemma G counterexamples (real t)
def lemmaG(t,u,k):
    d=(k+sqrt(k**2+4*t))/2
    lhs=k**2+k-1-u
    diff=simplify(k*d-lhs)
    return diff, diff.is_nonnegative, k<=t+u
for (t,u,k) in [(Rational(5,2),0,3),(Rational(1,2),0,1),(Rational(7,2),1,5)]:
    print('LemmaG t,u,k=',t,u,k, lemmaG(t,u,k))
# NG-KN(iii)/F0(4): equivalence set for real m, n=5
m=symbols('m')
for n in [3,5,10]:
    P=m**3-2*n*m**2-2*(n+1)*m+(n+1)**2
    rr=real_roots(Poly(P,m))
    mid=rr[1]
    print('n',n,'mid root ~',float(mid.evalf()),'(n+1)/2=',(n+1)/2)
    mm=Rational(n+1,2)-Rational(1,4)
    d=(mm+sqrt(mm**2+4*n))/2
    budget=simplify(n+mm*d+1-mm**2-mm)
    print('  at m=',mm,' P=',P.subs(m,mm),' budget slack sign',budget.is_nonnegative)
# FAMILIES-C(iv) m=0: pointed, slack
for n in [2,3]:
    D=2*n; r=2*n; M=1
    print('HI m=0 n',n,'slack',D-r+2-M**2-M)
# C7 k=2: 7k^2+4 and x
for k in [1,2,6,10]:
    v=7*k*k+4
    print('k',k,'7k^2+4=',v)
