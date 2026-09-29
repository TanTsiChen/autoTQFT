import sympy as sp
def sqf(v):
    f=sp.factorint(v); return sp.prod([p for p,e in f.items() if e%2])
out=[]
for mm in range(1,20001):
    x=sqf(7*mm*mm+1)
    lhs=sp.totient(x)/sp.sqrt(x); rhs=sp.Rational(8,6)*sp.sqrt(7+sp.Rational(1,mm*mm))
    if (lhs**2 <= rhs**2):
        out.append((2*mm,x))
print(out)
print('7k^2+4 at k=2:',7*4+4, sp.factorint(32))
