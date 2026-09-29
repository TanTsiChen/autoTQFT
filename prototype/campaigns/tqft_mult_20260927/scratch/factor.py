"""Enumerate component structures of unresolved blocks (exact).

Blocks B_1..B_t (independent class representatives, Gram H invertible) are genuine modules
orthogonal to all known simples; every unknown simple c lies in their span's orthogonal complement...
more precisely c is orthogonal to the known simples and its projection onto span{F} is
P(c) = sum_i alpha_i B_i with H alpha = x, x_i = <c, B_i> (a nonneg integer vector).
Necessary conditions on x:  x^T H^{-1} x <= 1 (projection of a unit vector),
content(c) = content(P(c)) is a nonneg integer vector, FPdim(c) = dim(P(c)) >= 1.
A structure is a multiset of such x with sum x x^T = H (block decomposition), and
sum_c d_c^2 = D(C_A) - sum_known d_s^2 must hold (checked with rational bounds).
If H alpha = x has x^T H^{-1} x = 1 then c = P(c) lies in the span (then it would be a norm-one
vector in the span; kept, it only tightens the structure).
"""
import sys, itertools, math, pickle
from fractions import Fraction as Fr
import sympy
from camod import ip
import blocks2


def run(nm, pref, max_structs=50):
    blocks2.analyse(nm, pref)
    st = blocks2.analyse.last
    G, S, vecs, H, dimb, r = st['G'], st['S'], st['vecs'], st['H'], st['dimb'], st['r']
    t = len(vecs)
    Hm = sympy.Matrix(H)
    if Hm.det() == 0:
        print('   H singular; skip')
        return
    Hi = Hm.inv()
    conts = [dimb(B)[2] for B in vecs]
    dB = [dimb(B) for B in vecs]
    known_sq_lo = sum(dimb(s)[0] ** 2 for s in S)
    known_sq_hi = sum(dimb(s)[1] ** 2 for s in S)
    rec = pickle.load(open(f'qg_out/{nm}.pkl', 'rb'))
    Lr = pickle.load(open(f'ca_out/{nm}.pkl', 'rb'))
    res = [x for x in Lr if x['algebra'].startswith(pref)][0]
    D_lo, D_hi = Fr(res['D_lo']), Fr(res['D_hi'])
    rem_lo, rem_hi = D_lo - known_sq_hi, D_hi - known_sq_lo
    box = [int(math.isqrt(H[i][i])) for i in range(t)]
    cands = []
    for x in itertools.product(*[range(b + 1) for b in box]):
        if not any(x):
            continue
        xv = sympy.Matrix(x)
        q = (xv.T * Hi * xv)[0]
        if q > 1:
            continue
        al = Hi * xv
        cont = {}
        okc = True
        for lam in range(r):
            v = sum(sympy.Rational(al[i]) * conts[i].get(lam, 0) for i in range(t))
            if v != 0:
                if v < 0 or v.q != 1:
                    okc = False
                    break
                cont[lam] = int(v)
        if not okc:
            continue
        dlo = sum(Fr(int(sympy.fraction(al[i])[0]), int(sympy.fraction(al[i])[1])) * (dB[i][0] if al[i] > 0 else dB[i][1]) for i in range(t))
        dhi = sum(Fr(int(sympy.fraction(al[i])[0]), int(sympy.fraction(al[i])[1])) * (dB[i][1] if al[i] > 0 else dB[i][0]) for i in range(t))
        if dhi < 1 - Fr(1, 10 ** 6):
            continue
        cands.append((x, dlo, dhi, q))
    print(f'   {len(cands)} candidate component signatures x (box {box})')
    cands.sort(key=lambda c: c[0], reverse=True)
    structs = []

    def rec_search(R, start, chosen):
        if len(structs) >= max_structs:
            return
        if all(R[i][j] == 0 for i in range(t) for j in range(t)):
            sq_lo = sum(c[1] ** 2 for c in chosen)
            sq_hi = sum(c[2] ** 2 for c in chosen)
            key = sorted(c[0] for c in chosen)
            if sq_hi >= rem_lo and sq_lo <= rem_hi and key not in [sorted(c[0] for c in s) for s in structs]:
                structs.append(list(chosen))
            return
        # pick first i with R_ii > 0: some chosen component must cover it
        pos = [i for i in range(t) if R[i][i] > 0]
        if not pos:
            return
        i0 = pos[0]
        for ci in range(len(cands)):
            x = cands[ci][0]
            if x[i0] == 0:
                continue
            ok = True
            for i in range(t):
                for j in range(t):
                    if R[i][j] - x[i] * x[j] < 0:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                continue
            R2 = [[R[i][j] - x[i] * x[j] for j in range(t)] for i in range(t)]
            chosen.append(cands[ci])
            rec_search(R2, ci, chosen)
            chosen.pop()

    rec_search([row[:] for row in H], 0, [])
    print(f'   {len(structs)} consistent component structures (D-sum checked)')
    for s in structs[:max_structs]:
        print('    structure:', [(c[0], round(float(c[1]), 4)) for c in s])
    return structs


if __name__ == '__main__':
    for arg in sys.argv[1:]:
        nm, pref = arg.split(':')
        run(nm, pref)
