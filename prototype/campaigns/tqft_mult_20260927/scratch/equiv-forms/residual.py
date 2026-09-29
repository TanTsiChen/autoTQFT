"""Residual configurations after Theorem A, per value of M (exact sign decisions).

A budget violation with maximum multiplicity M forces a rank-one extension K u {X}:
  K integral fusion subcategory with fiber functor (K = Rep(H), dim H = k), X self-dual,
  X X = M X + reg(K), and  slack = (k - rK) + s(k, M) < 0,  s(k,M) = k+1+M d - M^2 - M,
  d = (M + sqrt(M^2+4k))/2.   In particular M >= 2k+1.
Pointed K = G (near-group R(G,M)): if M^2+4n is a square the ring is integral and the budget
holds; otherwise Schopieray (2022) Prop. 3.3 forces n | M.
Known exclusions used: n=1 (Ostrik 2003), G=C2 (Ostrik rank 3 + pseudo-unitarity, as cited by
Schopieray Thm 1.1), G=C3 (Larson, as cited by Schopieray), G elementary abelian 2-group
(Schopieray Thm 1.1).  Nonabelian G: excluded only in the C* setting (Izumi Thm 1.1).
Non-pointed K of FPdim k <= 11: Rep(S3) (6, e=3), Rep(D4)/Rep(Q8)/Rep(KP8) (8, e=3), Rep(D5) (10, e=6),
where e = k - rank K.
"""
import sympy as sp
from math import isqrt

def s(k, M):
    d = (M + sp.sqrt(M*M + 4*k))/2
    return sp.expand(k + 1 + M*d - M*M - M)

def exact_sign(expr):
    expr = sp.expand(expr)
    a = sum(t for t in sp.Add.make_args(expr) if t.is_Rational)
    b = expr - a                         # b = q*sqrt(c) or 0
    if b == 0:
        return sp.sign(a)
    bs = sp.sign(b); b2 = sp.expand(b*b)  # rational
    assert b2.is_Rational, expr
    if a == 0: return bs
    if sp.sign(a) == bs: return bs
    if a*a == b2: return 0
    return bs if b2 > a*a else sp.sign(a)

groups = {1: ['C1'], 2: ['C2'], 3: ['C3'], 4: ['C4', 'C2^2'], 5: ['C5'], 6: ['C6', 'S3'], 7: ['C7'],
          8: ['C8', 'C4xC2', 'C2^3', 'D4', 'Q8'], 9: ['C9', 'C3^2'], 10: ['C10', 'D5'], 11: ['C11'],
          12: ['C12', 'C6xC2', 'A4', 'D6', 'Dic3']}
excluded = {'C1': 'Ostrik rank 2', 'C2': 'Ostrik (rank 3) / Schopieray Thm 1.1', 'C3': 'Larson',
            'C2^2': 'Schopieray Thm 1.1', 'C2^3': 'Schopieray Thm 1.1'}
nonab = {'S3', 'D4', 'Q8', 'A4', 'D5', 'D6', 'Dic3'}
nonpointed = [('Rep(S3)', 6, 3), ('Rep(D4)|Rep(Q8)|Rep(KP8)', 8, 3), ('Rep(D5)', 10, 6)]

def main(Mmax=26):
    # sanity: s(k,M) < 0 <=> M >= 2k+1 for integers 1<=k<=40, 1<=M<=120
    bad = [(k, M) for k in range(1, 41) for M in range(1, 121) if (exact_sign(s(k, M)) < 0) != (M >= 2*k + 1)]
    print('near-group criterion s<0 <=> M>=2k+1 exceptions (k<=40, M<=120):', bad)
    # non-pointed thresholds
    for name, k, e in nonpointed:
        Mv = next(M for M in range(2*k + 1, 400) if exact_sign(s(k, M) + e) < 0)
        print(f'{name}: first M with budget-violating slack = {Mv}  (RE bound M<=2k={2*k})')
    print()
    for M in range(3, Mmax + 1):
        res = []
        for n in range(1, (M - 1)//2 + 1):
            if isqrt(M*M + 4*n)**2 == M*M + 4*n:
                continue          # integral: budget holds
            if M % n:
                continue          # Schopieray Prop 3.3
            for G in groups.get(n, [f'order {n}']):
                if G in excluded:
                    continue
                if G.startswith('C') and G[1:].isdigit() and sp.isprime(int(G[1:])) and int(G[1:]) % 4 == 3 \
                        and (M // n) % 2 == 1 and M // n != 1:
                    continue      # Schopieray Prop 4.4 (p = 3 mod 4: k != 1 forces k even)
                tag = f'R({G},{M})' + (' [C*: excluded, Izumi Thm1.1]' if G in nonab else '')
                res.append(tag)
        for name, k, e in nonpointed:
            if M >= 2*k + 1 and exact_sign(s(k, M) + e) < 0:
                res.append(f'{name}-extension M={M}')
        print(M, 'residual:', res if res else 'NONE (budget proved modulo cited theorems)')

if __name__ == '__main__':
    main()
