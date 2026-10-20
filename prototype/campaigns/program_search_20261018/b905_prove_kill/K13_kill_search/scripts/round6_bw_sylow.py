"""Full BW32 Sylow/frame reduction and an explicit residual obstruction.

No claim that preservation of an Ising frame implies a grading-code bound.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from algebra import bits, echelon, nullspace, pack, rank, reduce, span
from lattices import Lattice, d_graph

ROOT = Path(__file__).resolve().parents[1]


def signed_permutation(A):
    out = []
    for i in range(A.rows):
        indices = [j for j in range(A.cols) if A[i, j]]
        assert len(indices) == 1
        j = indices[0]
        assert A[i, j] in (-1, 1)
        out.append(int(A[i, j])*(j+1))
    assert len({abs(x) for x in out}) == A.rows
    return out


def toral_frame_certificate(L, F):
    Q = F*L.Binv
    assert all(x.q == 1 for x in Q)
    assert L.scale*F*F.T == 4*sp.eye(L.n)
    D = smith_normal_form(Q, domain=sp.ZZ)
    invariants = Counter(abs(int(D[i, i])) for i in range(L.n))
    C = 4*L.B*F.inv()
    assert all(x.q == 1 for x in C)
    C1 = echelon(pack(row) for row in C.tolist())
    Jbar = echelon(pack(row) for row in Q.tolist())
    polar = [pack(row) for row in L.G.tolist()]
    diagonal = [(int(L.G[i, i])//2) % 2 for i in range(L.n)]
    def q(v):
        old = ans = 0
        while v:
            bit = v & -v
            i = bit.bit_length()-1
            ans ^= diagonal[i] ^ ((polar[i] & old).bit_count() % 2)
            old ^= bit
            v ^= bit
        return ans
    K = list(Jbar)
    assert all(q(v) == 0 for v in span(K))
    while len(K) < L.n//2:
        equations = []
        for v in K:
            eq = 0
            for i in range(L.n):
                if v >> i & 1:
                    eq ^= polar[i]
            equations.append(eq)
        orthogonal = nullspace(equations, L.n)
        found = None
        for size in (1, 2, 3):
            for parts in combinations(orthogonal, size):
                v = 0
                for x in parts:
                    v ^= x
                if reduce(v, K) and not q(v):
                    found = v
                    break
            if found is not None:
                break
        assert found is not None
        K = echelon(K+[found])
    A = sp.Matrix([bits(x, L.n) for x in K])
    AG = A*L.G*A.T
    assert all(x % 2 == 0 for x in AG)
    assert all(AG[i, i] % 4 == 0 for i in range(A.rows))
    assert all(x % 2 == 0 for x in A*L.G*Q.T)
    assert all(q(v) == 0 for v in span(K))
    return {
        'rank': L.n, 'frame_basis': [[str(x) for x in row] for row in F.tolist()],
        'smith_invariants': {str(k): v for k, v in invariants.items()},
        'Z4_type': {'four_power': invariants.get(4, 0), 'two_power': invariants.get(2, 0)},
        'residue_code_basis': C1, 'residue_code_dimension': len(C1),
        'residue_code_weights': {str(k): v for k, v in Counter(x.bit_count() for x in span(C1)).items()},
        'Ising_frame_length': 2*L.n, 'Ising_structure_code_dimension': len(C1),
        'Ising_structure_code_rule': 'Duplicate every coordinate of the binary Z4 residue code.',
        'pointwise_frame_toral_basis': K, 'pointwise_frame_anomaly_free_rank': len(K),
        'all_toral_words_checked': 1 << len(K),
    }


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    w = json.loads((ROOT/'results/bw32_witness.json').read_text())
    L = Lattice('BW32', sp.Matrix(w['B']), sp.Rational(w['scale']))
    F = sp.diag(*[sp.Matrix([[4, 4], [4, -4]]) for _ in range(16)])
    signs = [(1 << 32)-1]
    signs += [sum(((x >> i) & 1) << x for x in range(32)) for i in range(5)]
    signs += [sum((((x >> i) & 1)*((x >> j) & 1)) << x for x in range(32))
              for i, j in combinations(range(5), 2)]
    assert rank(signs) == 16
    generators = []
    for mask in signs:
        A = sp.diag(*[1-2*((mask >> i) & 1) for i in range(32)])
        S = L.B*A*L.Binv
        assert all(x.q == 1 for x in S) and S*L.G*S.T == L.G
        generators.append({'type': 'quadratic_sign', 'mask': mask,
                           'frame_signed_permutation': signed_permutation(F*A*F.inv())})
    affine = [('translation', [x ^ (1 << i) for x in range(32)]) for i in range(5)]
    affine += [('unitriangular_shear', [x ^ (((x >> source) & 1) << target) for x in range(32)])
               for source in range(5) for target in range(source)]
    for kind, mapping in affine:
        assert all(mapping[x ^ 1] == (mapping[x] ^ 1) for x in range(32))
        A = sp.zeros(32)
        for i, j in enumerate(mapping):
            A[i, j] = 1
        S = L.permutation(mapping)
        assert S is not None and S*L.G*S.T == L.G
        generators.append({'type': kind, 'mapping': mapping,
                           'frame_signed_permutation': signed_permutation(F*A*F.inv())})
    assert len(generators) == 31
    BW_frame = toral_frame_certificate(L, F)
    assert BW_frame['Z4_type'] == {'four_power': 6, 'two_power': 20}
    assert BW_frame['residue_code_weights'] == {'0': 1, '16': 62, '32': 1}
    E = d_graph('E8_D8plus', [8], [[0]])
    EF = 2*sp.eye(8)
    E_frame = toral_frame_certificate(E, EF)
    assert E_frame['Ising_structure_code_dimension'] == 1
    E_generators = []
    for i in range(1, 8):
        mask = 1 | (1 << i)
        A = sp.diag(*[1-2*((mask >> j) & 1) for j in range(8)])
        assert all(x.q == 1 for x in E.B*A*E.Binv)
        E_generators.append(signed_permutation(A))
    for level in range(3):
        half = 1 << level
        for start in range(0, 8, 2*half):
            mapping = [i ^ half if start <= i < start+2*half else i for i in range(8)]
            assert E.permutation(mapping) is not None
            E_generators.append([j+1 for j in mapping])
    assert len(E_generators) == 14
    # An exact forbidden image in the pointwise-frame sign group.
    C1 = BW_frame['residue_code_basis']
    frame_signs = nullspace([x & y for x in C1 for y in C1], 32)
    assert len(frame_signs) == 16
    negation = (1 << 32)-1
    complement = []
    for x in frame_signs:
        if rank([negation]+complement+[x]) > 1+len(complement):
            complement.append(x)
    forbidden = complement[:8]
    matrices = [L.B*F.inv()*sp.diag(*[1-2*((mask >> i) & 1) for i in range(32)])*F*L.Binv
                for mask in forbidden]
    assert rank([negation]+forbidden) == 9
    assert all(all(x.q == 1 for x in S) and S*L.G*S.T == L.G for S in matrices)
    phase = L.phase_system(matrices, certificate_data=True)
    assert not phase['consistent']
    equations = phase['contradiction']
    lhs = rhs = 0
    for a, b in equations:
        lhs ^= int(a)
        rhs ^= b
    assert lhs == 0 and rhs == 1
    out = {
        'status': 'PASS_FULL_SYLOW_REDUCTION_ONLY',
        'scope': 'Every elementary action on the original BW32 and BW32+E8, after conjugation; no full anomaly-free maximum inferred.',
        'BW32_full_group_shape': '2_+^(1+10).Omega+(10,2)',
        'BW32_full_group_two_part': 2**31,
        'BW32_monomial_Sylow_shape': 'RM(2,5) semidirect (F2^5 semidirect UT5(2))',
        'BW32_monomial_Sylow_order': 2**31,
        'BW32_sylow_generators': generators, 'BW32_frame': BW_frame,
        'E8_full_group_two_part': 2**14, 'E8_frame_sylow_order': 2**14,
        'E8_frame_sylow_generators': E_generators, 'E8_frame': E_frame,
        'charge40_frame': {'Ising_axes': 80, 'structure_code_dimension': 7,
                           'pointwise_frame_anomaly_free_toral_rank': 20,
                           'full_anomaly_free_rank': None},
        'forbidden_lattice_image': {'rank_including_negation': 9,
                                    'frame_sign_basis_excluding_negation': forbidden,
                                    'normalized_phase_variables': phase['variable_count'],
                                    'contradiction_equations': equations,
                                    'certificate': 'XOR is 0=1; normalization at a negation lift covers arbitrary initial phases.'},
        'remaining_obstruction': 'Frame preservation, even pointwise, does not identify a subgroup with the 1/16-support grading group. A full elementary subgroup and anomaly calculation remains necessary.',
        'sources_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in [Path(__file__), ROOT/'results/bw32_witness.json']},
    }
    (ROOT/'results/round6_bw_sylow.json').write_text(json.dumps(out, indent=2)+'\n')
    print('BW Sylow order', 2**31, 'frame code dimension', 6, 'pointwise toral rank', 16)
    print('c40 frame code dimension', 7, 'pointwise toral rank', 20)
    print('Forbidden rank-nine lattice image:', len(equations), 'equations XOR to 0=1')


if __name__ == '__main__':
    main()
