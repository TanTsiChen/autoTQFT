"""Independent matrix/discriminant verifier; imports no round-6 producer."""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import os

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    record = json.loads((ROOT/'results/round6_bw40.json').read_text())
    for file, digest in record['sources_sha256'].items():
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest() == digest
    bw = json.loads((ROOT/'results/bw32_witness.json').read_text())
    ee = json.loads((ROOT/'results/e8_witness.json').read_text())
    B = sp.Matrix(bw['B'])
    G = B*B.T/8
    E = sp.Matrix(ee['B'])
    Ei = E.inv()
    den = sp.ilcm(*[x.q for x in Ei])
    Ei_int = np.array(Ei*den, dtype=np.int64)
    shells, cosets = {2: 0, 4: 0}, {2: Counter(), 4: Counter()}
    for x in product(range(-2, 3), repeat=8):
        norm = sum(a*a for a in x)
        if norm not in (4, 8):
            continue
        coords = np.array(x, dtype=np.int64)@Ei_int
        if np.any(coords % int(den)):
            continue
        shells[norm//2] += 1
        cosets[norm//2][tuple((coords//int(den)) % 2)] += 1
    assert shells == {2: 240, 4: 2160}
    assert Counter(cosets[2].values()) == {2: 120}
    assert Counter(cosets[4].values()) == {16: 135}
    enhanced = []
    for model in record['enhanced_models']:
        N = sp.Matrix(model['neighbour_basis'])
        NG = N*N.T/8
        assert NG.det() == 1
        assert all(x.q == 1 for x in NG)
        assert all(NG[i, i] % 2 == 0 for i in range(40))
        R = sp.Matrix(model['root_basis_in_neighbour'])
        C = sp.Matrix(model['commutant_basis_in_BW'])
        b = sp.Matrix(model['BW_vector'])
        d = model['BW_norm']
        assert (b*b.T)[0]/8 == d
        assert R.rank() == 9 and C.rank() == 31
        assert (R*NG*R.T).det() == (C*G*C.T).det() == d
        assert not any(C*B*b.T)
        # Smith unit invariant factors prove both inclusions primitive.
        for matrix in (R, C):
            D = smith_normal_form(matrix, domain=sp.ZZ)
            assert all(abs(D[i, i]) == 1 for i in range(matrix.rows))
        Ca = (C*B).row_join(sp.zeros(31, 8))
        Cn = Ca*N.inv()
        assert all(x.q == 1 for x in Cn)
        assert not any(R*NG*Cn.T)
        assert abs(R.col_join(Cn).det()) == d
        # Check the actual representative's surviving E8 roots and new roots.
        ev = sp.Matrix([model['E8_vector']])
        ep = tuple(int(x) % 2 for x in ev*Ei)
        new_count = 2*cosets[4 if d == 4 else 2][ep]
        assert new_count == model['new_roots']
        assert model['inherited_roots'] == (112 if d == 4 else 128)
        enhanced.append({'name': model['name'], 'primitive_commutant_determinant': d,
                         'new_roots': new_count, 'status': 'PASS'})
    reflection = record['norm_four_reflection']
    b = sp.Matrix(reflection['BW_vector'])
    H = sp.eye(32)-2*b.T*b/(b*b.T)[0]
    assert H*H.T == sp.eye(32)
    transition = sp.Matrix(reflection['change_to_neighbour'])
    assert abs(transition.det()) == 1
    assert all(x.q == 1 for x in transition)
    # Its new basis is even unimodular and intersects BW in index two.
    NB = transition.inv()*B*H
    NG = NB*NB.T/8
    assert NG.det() == 1 and all(x.q == 1 for x in NG)
    assert all(NG[i, i] % 2 == 0 for i in range(32))
    quotient_denominators = sp.ilcm(*[x.q for x in NB*B.inv()])
    assert quotient_denominators == 2
    disc = []
    for b in (B.row(0), B.row(0)-B.row(31), B.row(1), B.row(1)-B.row(31)):
        bc = b*B.inv()
        pair = bc*G
        pivot = next(i for i in range(32) if pair[i] % 2)
        K = sp.eye(32)
        K[pivot, pivot] = 2
        for i in range(32):
            if i != pivot and pair[i] % 2:
                K[i, pivot] = 1
        KG = K*G*K.T
        assert KG.det() == 4
        u = sp.eye(32).row(pivot)
        v = bc/2
        representatives = [sp.zeros(1, 32), u, v, u+v]
        classes = [tuple(x % 1 for x in w*K.inv()) for w in representatives]
        assert len(set(classes)) == 4
        assert all(all(x.q == 1 for x in 2*w*K.inv()) for w in representatives)
        four_q = [int((2*w*G*w.T)[0]) % 4 for w in representatives]
        norm_mod8 = int((bc*G*bc.T)[0]) % 8
        target = next(x for x in record['index_two_commutant_discriminants'] if x['b_norm_mod_8'] == norm_mod8)
        assert target['four_q'] == four_q
        disc.append({'norm_mod8': norm_mod8, 'four_q': four_q})
    # Independently form E4 and Delta coefficients using divisor sums
    # and the product q product_(n>=1)(1-q^n)^24.
    def mul(a, b):
        out = [0]*5
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                if i+j < 5:
                    out[i+j] += x*y
        return out
    e4 = [1]+[240*sum(d**3 for d in range(1, n+1) if n % d == 0) for n in range(1, 5)]
    delta = [0, 1, 0, 0, 0]
    for n in range(1, 5):
        factor = [int(i == 0)-int(i == n) for i in range(5)]
        for _ in range(24):
            delta = mul(delta, factor)
    e4four = mul(mul(e4, e4), mul(e4, e4))
    e4delta = mul(e4, delta)
    theta = [x-960*y for x, y in zip(e4four, e4delta)]
    assert {str(2*i): theta[i] for i in range(1, 5)} == record['theta_shells']
    assert sum(x['residues'] for x in record['root_branches']) == 2**39+2**19-1
    out = {'status': 'PASS', 'scope': 'Independent exact verification of structural certificates; no full anomaly-free upper bound.',
           'enhanced_models': enhanced, 'discriminant_models': disc,
           'E8_norm2_residues': len(cosets[2]), 'E8_norm4_residues': len(cosets[4]),
           'theta_coefficients': theta, 'results_sha256': hashlib.sha256((ROOT/'results/round6_bw40.json').read_bytes()).hexdigest()}
    (ROOT/'results/round6_bw40_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
