# Spectral invariant: multiset over a of the sorted spectrum of the fusion matrix N_a (exact char. polys).
import sys; sys.path.insert(0, '.')
from dpr_regen import double
import sympy as sp
from collections import Counter
x = sp.Symbol('x')
def spec(N):
    r = len(N)
    return Counter(sp.Matrix(r, r, lambda b, c: N[a][b][c]).charpoly(x).as_expr().expand() for a in range(r))
R = {k: double('A4', k) for k in (0, 1, 2)}
comm = {k: all(R[k][0][a][b][c] == R[k][0][b][a][c] for a in range(14) for b in range(14) for c in range(14)) for k in R}
print('commutative', comm)
S = {k: spec(R[k][0]) for k in R}
print('charpoly multiset equal 0~1:', S[0] == S[1], ' 1~2:', S[1] == S[2])
if S[0] != S[1]:
    print('only in w=0:', [sp.factor(p) for p in (S[0] - S[1])])
    print('only in w=1:', [sp.factor(p) for p in (S[1] - S[0])])
