# Exact re-check of Schopieray arXiv:2208.07319 Prop 4.5 / Example 4.6 for p = 7.
# Level l = k*p with k = 1 or k even (Prop 4.4). x = squarefree part of k^2 p + 4 (= squarefree part of m^2 p + 1 when k = 2m).
# Prop 4.5 necessary condition (k = 2m even): phi(x)/sqrt(x) <= ((p+1)/(p-1)) * sqrt(p + 1/m^2)
# Compare squares exactly with Fractions.
from fractions import Fraction
from sympy import factorint, totient
p = 7
def sqfree(n):
    f = factorint(n); r = 1
    for q, e in f.items():
        if e % 2: r *= q
    return r
passing = []
for k in range(2, 4001, 2):
    m = k // 2
    x = sqfree(m*m*p + 1)
    assert x == sqfree(k*k*p + 4)
    lhs = Fraction(int(totient(x))**2, x)
    rhs = Fraction((p+1)**2, (p-1)**2) * (p + Fraction(1, m*m))
    if lhs <= rhs:
        passing.append((k, x))
print("even k<=4000 passing Prop 4.5 for p=7:", passing)
