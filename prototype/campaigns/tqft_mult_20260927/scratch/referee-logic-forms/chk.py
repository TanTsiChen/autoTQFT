import sympy as sp
n,m,k,rK,e,M,d=sp.symbols('n m k r_K e M d',positive=True)
# NG identity
dd=(m+sp.sqrt(m**2+4*n))/2
s1=n+1+m*dd-m**2-m; s2=2*n+1-m-(n/dd)**2
print('NG identity', sp.simplify(sp.radsimp(s1-s2)))
# D+Dsigma
dp=(m-sp.sqrt(m**2+4*n))/2
print('D+Ds', sp.simplify(sp.expand((n+dd**2)+(n+dp**2))))
# squared criterion
lhs=m**2*(m**2+4*n)-(m**2+2*m-2*n-2)**2
print('sq', sp.factor(sp.expand(lhs - 4*(m**2*(2*n+1-m)-(m-n-1)**2))))
# counterexample to k-form for non-integer k: n=10,m=1
nn,mm=10,1
print('n=10,m=1: slack',sp.nsimplify(nn+1+mm*(mm+sp.sqrt(mm**2+4*nn))/2-mm**2-mm), 'poly-form holds?', mm**2*(2*nn+1-mm)>=(mm-nn-1)**2)
# THM-A(B) identity with d^2=Md+k
dk=(M+sp.sqrt(M**2+4*k))/2
sB=(k-rK)+dk**2-1+2-M**2-M
print('B identity', sp.simplify(sp.radsimp(sB-((3*k-rK+1-M)-(k/dk)**2))))
# EXTREMAL M=2 formula
d2=1+sp.sqrt(1+k)
print('M=2 k/d', sp.simplify(sp.radsimp(k/d2-(sp.sqrt(1+k)-1))))
print('M=2 slack', sp.simplify(sp.expand((e+2*k+1-2-(sp.sqrt(1+k)-1)**2)-(e+k-3+2*sp.sqrt(k+1)))))
# E6 cubic
Mm=sp.symbols('Mm')
print('E6 cubic values',[ (x**3-2*x**2-4*x+4) for x in range(1,6)])
# near-group m=2n family decreasing & >3/4
vals=[sp.nsimplify(2*i*sp.sqrt(i*i+i)-2*i*i-i+1) for i in range(1,13)]
print([sp.N(v,8) for v in vals])
print('all >3/4 exact:', all(sp.simplify(v-sp.Rational(3,4))>0 for v in vals))
# GAP-EQUIV threshold 21-12sqrt3 vs (n/d)^2
for i in range(1,8):
    di=i+sp.sqrt(i*i+i); q=sp.radsimp((i/di)**2); print(i, sp.N(q,10), sp.N(21-12*sp.sqrt(3),10))
