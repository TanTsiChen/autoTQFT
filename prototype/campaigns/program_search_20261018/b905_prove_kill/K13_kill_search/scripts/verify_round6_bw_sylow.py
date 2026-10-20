"""Independent reconstruction of the BW Sylow/frame and phase certificates."""
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

ROOT = Path(__file__).resolve().parents[1]


def pack(row):
    return sum((int(x) % 2) << i for i, x in enumerate(row))


def binary_rank(rows):
    pivots = {}
    for word in rows:
        while word:
            pivot = word.bit_length()-1
            if pivot in pivots:
                word ^= pivots[pivot]
            else:
                pivots[pivot] = word
                break
    return len(pivots)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    data = json.loads((ROOT/'results/round6_bw_sylow.json').read_text())
    for file, digest in data['sources_sha256'].items():
        assert hashlib.sha256((ROOT/file).read_bytes()).hexdigest() == digest
    witness = json.loads((ROOT/'results/bw32_witness.json').read_text())
    B = sp.Matrix(witness['B'])
    G = B*B.T/8
    F = sp.Matrix(data['BW32_frame']['frame_basis'])
    assert F*F.T/8 == 4*sp.eye(32)
    coordinates = F*B.inv()
    assert all(x.q == 1 for x in coordinates)
    diag = smith_normal_form(coordinates, domain=sp.ZZ)
    assert [sum(abs(diag[i, i]) == d for i in range(32)) for d in (1, 2, 4)] == [6, 20, 6]
    for record in data['BW32_sylow_generators']:
        A = sp.zeros(32)
        if record['type'] == 'quadratic_sign':
            for i in range(32):
                A[i, i] = 1-2*((record['mask'] >> i) & 1)
        else:
            for i, j in enumerate(record['mapping']):
                A[i, j] = 1
        S = B*A*B.inv()
        assert all(x.q == 1 for x in S)
        assert S*G*S.T == G
        action = F*A*F.inv()
        for i, entry in enumerate(record['frame_signed_permutation']):
            assert action[i, abs(entry)-1] == (1 if entry > 0 else -1)
            assert sum(abs(action[i, j]) for j in range(32)) == 1
    K = data['BW32_frame']['pointwise_frame_toral_basis']
    assert binary_rank(K) == 16
    A = np.array([[(word >> i) & 1 for i in range(32)] for word in K], dtype=np.int64)
    AG = A@np.array(G, dtype=np.int64)@A.T
    words = ((np.arange(65536, dtype=np.int64)[:, None] >> np.arange(16)) & 1)
    norms = np.einsum('ij,ij->i', words@AG, words)
    assert np.all(norms % 4 == 0)
    assert np.all((A@np.array(G, dtype=np.int64)@np.array(coordinates.T, dtype=np.int64)) % 2 == 0)
    # Reconstruct every phase equation independently, using direct
    # bilinear cocycle matrices rather than the producer's cached formula.
    masks = data['forbidden_lattice_image']['frame_sign_basis_excluding_negation']
    assert binary_rank(masks+[(1 << 32)-1]) == 9
    S = [B*F.inv()*sp.diag(*[1-2*((m >> i) & 1) for i in range(32)])*F*B.inv()
         for m in masks]
    C = sp.Matrix(32, 32, lambda i, j: G[i, j] if i > j else G[i, i]/2 if i == j else 0)
    Q = [C-T*C*T.T for T in S]
    def cocycle(i, x):
        return sum(int(Q[i][a, b]*x[a]*x[b]) for a, b in combinations(range(32), 2)) % 2
    eq = set()
    I = sp.eye(32)
    for i, T in enumerate(S):
        for k in range(32):
            eq.add((pack((I+T)[k, :]) << (32*i), cocycle(i, T[k, :])))
        for j in range(i):
            U = S[j]
            assert T*U == U*T
            for k in range(32):
                row = (pack((I+U)[k, :]) << (32*i)) ^ (pack((I+T)[k, :]) << (32*j))
                eq.add((row, cocycle(i, U[k, :]) ^ cocycle(j, T[k, :])))
    lhs = rhs = 0
    saved = data['forbidden_lattice_image']['contradiction_equations']
    for a, b in saved:
        assert (int(a), b) in eq
        lhs ^= int(a)
        rhs ^= b
    assert lhs == 0 and rhs == 1
    out = {'status': 'PASS', 'scope': 'Full Sylow/frame arithmetic and one forbidden image; not a full anomaly-free maximum.',
           'BW_generators_checked': len(data['BW32_sylow_generators']),
           'pointwise_frame_toral_words': len(norms),
           'phase_equations_reconstructed': len(eq), 'contradiction_equations': len(saved),
           'contradiction_XOR': [lhs, rhs],
           'results_sha256': hashlib.sha256((ROOT/'results/round6_bw_sylow.json').read_bytes()).hexdigest()}
    (ROOT/'results/round6_bw_sylow_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(json.dumps(out, indent=2))


if __name__ == '__main__':
    main()
