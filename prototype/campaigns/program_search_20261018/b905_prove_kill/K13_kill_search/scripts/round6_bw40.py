"""Exact charge-40 Barnes--Wall neighbour structure and honest full-group scope.

This verifies root commutants and discriminant reductions. It does not
replace full automorphism groups by the fixed canonical transport action.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import os

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import smith_normal_form

from algebra import bits, pack
from lattices import Lattice, even_neighbor, integer_kernel, row_hnf

ROOT = Path(__file__).resolve().parents[1]


def sphere(n, norm):
    if n == 0:
        if norm == 0:
            yield []
        return
    for x in range(-int(norm**0.5), int(norm**0.5)+1):
        for tail in sphere(n-1, norm-x*x):
            yield [x]+tail


def mat_json(M):
    return [[str(x) for x in row] for row in M.tolist()]


def shell(E, norm):
    assert E.scale == sp.Rational(1, 2)
    den = sp.ilcm(*[x.q for x in E.Binv])
    numerator = np.array(E.Binv*den, dtype=np.int64)
    return [v for v in sphere(8, 2*norm)
            if np.all((np.array(v, dtype=np.int64)@numerator) % int(den) == 0)]


def root_components(roots, scale):
    den = sp.ilcm(*[sp.Rational(x).q for row in roots for x in row])
    A = np.array([[int(x*den) for x in row] for row in roots], dtype=np.int64)
    gram = A@A.T
    unseen = set(range(len(roots)))
    answer = []
    while unseen:
        seed = min(unseen)
        component = {seed}
        stack = [seed]
        unseen.remove(seed)
        while stack:
            j = stack.pop()
            connected = {i for i in unseen if gram[i, j]}
            unseen -= connected
            component |= connected
            stack.extend(connected)
        sub = sp.Matrix([roots[i] for i in component])
        answer.append({'rank': sub.rank(), 'roots': len(component)})
    return sorted(answer, key=lambda x: x['rank'])


def enhanced(BW, E, bnorm, eambient, roots2, roots4):
    # Use metric 1/8 on both factors.
    L = Lattice('round6_BW32_E8', sp.diag(BW.B, 2*E.B), sp.Rational(1, 8))
    b = BW.B.row(1) if bnorm == 4 else BW.B.row(1)-BW.B.row(31)
    e = sp.Matrix([eambient])
    assert BW.scale*(b*b.T)[0] == bnorm
    assert E.scale*(e*e.T)[0] == 8-bnorm
    v = b.row_join(2*e)
    vc = v*L.Binv
    assert all(x.q == 1 for x in vc)
    residue = pack(vc)
    N, change = even_neighbor(L, residue)
    inherited = []
    for r in roots2:
        er = sp.Matrix([r])
        if (E.scale*(er*e.T)[0]) % 2 == 0:
            inherited.append([0]*32+[2*x for x in r])
    chosen = roots4 if bnorm == 4 else roots2
    eclass = [r for r in chosen
              if all(x.q == 1 and x % 2 == 0
                     for x in (sp.Matrix([r])-e)*E.Binv)]
    new = []
    for sign, er in product((-1, 1), eclass):
        r = [sign*x/2 for x in list(b)]+er
        new.append(r)
    roots = inherited+new
    for r in roots:
        row = sp.Matrix([r])
        assert N.scale*(row*row.T)[0] == 2
        assert all(x.q == 1 for x in row*N.Binv)
    R = row_hnf(sp.Matrix(roots)*N.Binv)
    C = integer_kernel(R*N.G).T
    RG, CG = R*N.G*R.T, C*N.G*C.T
    orthogonal = R*N.G*C.T
    assert not any(orthogonal)
    assert R.rows == 9 and C.rows == 31
    assert RG.det() == CG.det() == bnorm
    assert abs(R.col_join(C).det()) == bnorm
    assert all(x == 0 for x in (C*N.B)[:, 32:])
    BC = (C*N.B)[:, :32]*BW.Binv
    assert all(x.q == 1 for x in BC)
    expected = integer_kernel(b*BW.scale*BW.B.T).T
    # Inclusion in b-perp and equal determinant prove full equality.
    assert not any(BC*BW.G*(b*BW.Binv).T)
    assert (expected*BW.G*expected.T).det() == bnorm
    D = smith_normal_form(CG, domain=sp.ZZ)
    discriminant = [abs(int(D[i, i])) for i in range(31) if abs(D[i, i]) != 1]
    assert discriminant == [bnorm]
    label = 'D9' if bnorm == 4 else 'E7_A2'
    return {
        'name': label, 'c': 40, 'BW_norm': bnorm, 'E8_norm': 8-bnorm,
        'residue': residue, 'inherited_roots': len(inherited), 'new_roots': len(new),
        'root_components': root_components(roots, N.scale),
        'root_rank': R.rows, 'root_determinant': int(RG.det()),
        'commutant_rank': C.rows, 'commutant_determinant': int(CG.det()),
        'commutant_discriminant': discriminant,
        'glue_index': abs(int(R.col_join(C).det())),
        'BW_vector': mat_json(b), 'E8_vector': eambient,
        'root_basis_in_neighbour': mat_json(R),
        'commutant_basis_in_BW': mat_json(BC),
        'neighbour_basis': mat_json(N.B), 'scale': str(N.scale),
        'full_outer_group': f'O(BW32)_{{+-b}}, b^2={bnorm}',
        'full_anomaly_free_rank': None,
    }


def reflection_check(BW):
    b = BW.B.row(1)
    v = b*BW.Binv
    N, _ = even_neighbor(BW, pack(v))
    reflection = sp.eye(32)-2*b.T*b/(b*b.T)[0]
    transition = BW.B*reflection*N.Binv
    assert all(x.q == 1 for x in transition)
    assert abs(transition.det()) == 1
    assert reflection*reflection == sp.eye(32)
    return {'BW_vector': mat_json(b), 'change_to_neighbour': mat_json(transition),
            'determinant': int(transition.det()),
            'statement': 'Every nonzero norm-four residue gives an isometric even 2-neighbour.'}


def modular_shells():
    # Theta_BW32 = E4^4 - 960 E4 Delta, through q^4.
    z = sp.Symbol('z')
    E4 = 1+240*z+2160*z**2+6720*z**3+17520*z**4
    Delta = z-24*z**2+252*z**3-1472*z**4
    theta = sp.Poly(sp.expand(E4**4-960*E4*Delta), z)
    counts = {str(2*i): int(theta.coeff_monomial(z**i)) for i in range(1, 5)}
    assert counts == {'2': 0, '4': 146880, '6': 64757760, '8': 4844836800}
    return counts


def discriminant_models():
    records = []
    for t in range(4):
        # Values are 4q in Z/4. u is the original BW32 extension.
        q = [0, 0, t, (t+2) % 4]
        autos = []
        for permutation in __import__('itertools').permutations((1, 2, 3)):
            if all(q[x] == q[permutation[x-1]] for x in (1, 2, 3)):
                autos.append([0]+list(permutation))
        isotropic = [x for x in (1, 2, 3) if q[x] == 0]
        assert len(isotropic) == (2 if t % 2 == 0 else 1)
        assert len(autos) == (2 if t % 2 == 0 else 1)
        records.append({'b_norm_mod_8': 2*t, 'four_q': q,
                        'isotropic_lines': isotropic,
                        'discriminant_automorphisms': autos,
                        'BW_extension_stabilizer_index_upper': len(isotropic)})
    return records


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    loaded = {}
    for name, file in [('BW32', 'bw32_witness.json'), ('E8', 'e8_witness.json')]:
        w = json.loads((ROOT/'results'/file).read_text())
        loaded[name] = Lattice(name, sp.Matrix(w['B']), sp.Rational(w['scale']))
    BW, E = loaded['BW32'], loaded['E8']
    e2, e4 = shell(E, 2), shell(E, 4)
    assert len(e2) == 240 and len(e4) == 2160
    models = [enhanced(BW, E, 4, [2, 2, 0, 0, 0, 0, 0, 0], e2, e4),
              enhanced(BW, E, 6, [2, 0, 0, 0, 0, 0, 0, 0], e2, e4)]
    assert models[0]['root_components'] == [{'rank': 9, 'roots': 144}]
    assert models[1]['root_components'] == [{'rank': 2, 'roots': 6}, {'rank': 7, 'roots': 126}]
    shell_counts = modular_shells()
    singular = 2**31+2**15
    nonsingular = 2**31-2**15
    n4, n6 = shell_counts['4']//2, shell_counts['6']//2
    classes = [
        ('e=0, b norm-four', n4, 'E8', 'BW32+E8 (self-neighbour)'),
        ('e=0, other nonzero singular b', singular-1-n4, 'E8+A1^j', 'N_BW+E8'),
        ('e nonzero singular, b=0', 135, 'E8', 'BW32+E8 (self-neighbour)'),
        ('e nonzero singular, b norm-four', 135*n4, 'D9', 'O(BW32)_{+-b}, b^2=4'),
        ('e nonzero singular, other nonzero singular b', 135*(singular-1-n4), 'D8', 'O(BW32_b), index <=2 over residue stabilizer'),
        ('e nonsingular, b norm-six', 120*n6, 'E7+A2', 'O(BW32)_{+-b}, b^2=6'),
        ('e nonsingular, other nonsingular b', 120*(nonsingular-n6), 'E7+A1', 'O(BW32_b)=O(BW32)_b'),
    ]
    assert sum(row[1] for row in classes) == 2**39+2**19-1
    out = {
        'status': 'PASS_STRUCTURAL_REDUCTION_ONLY', 'c': 40,
        'scope': 'All inner residues: exact cardinalities and full outer-group reductions for crossed branches; no asserted full anomaly-free upper bound.',
        'full_rank_interval_proved': [25, None],
        'canonical_rank_histogram': next(x['retained_rank_histogram'] for x in json.loads((ROOT/'results/transport_round5.json').read_text())['records'] if x['name'] == 'BW32_E8^1'),
        'theta_shells': shell_counts, 'E8_shells': {'2': len(e2), '4': len(e4)},
        'all_nonzero_singular_residues': sum(row[1] for row in classes),
        'norm_four_self_neighbour_residues': n4+135,
        'root_branches': [{'class': cl, 'residues': count, 'roots': roots, 'full_group_reduction': group,
                           'full_anomaly_free_rank': None} for cl, count, roots, group in classes],
        'enhanced_models': models, 'norm_four_reflection': reflection_check(BW),
        'index_two_commutant_discriminants': discriminant_models(),
        'full_group_quantum_orbit_bounds': [
            {'roots': 'D8', 'log2_orbit_upper': 1, 'inner_conjugation_needed': False,
             'certificate': 'Two isotropic discriminant lines; full outer-group reduction.'},
            {'roots': 'E7+A1', 'log2_orbit_upper': 0, 'inner_conjugation_needed': False,
             'certificate': 'Unique isotropic discriminant line; full outer-group reduction.'},
            {'roots': 'D9', 'log2_orbit_upper': 1, 'inner_conjugation_needed': True,
             'certificate': 'Projective real elementary representations in dimension18 have an invariant two-plane; only two central lifts are involutions.'},
            {'roots': 'E7+A2', 'log2_orbit_upper': 0, 'inner_conjugation_needed': True,
             'certificate': 'Elementary2 subgroups of PSU3 extended by conjugation preserve a line; central E7 component is fixed.'},
        ],
        'unresolved_obligations': [
            'Full anomaly-free maximum for the original BW32 factor is unproved in the supplied input.',
            'Classify elementary subgroups of the resulting full outer groups, their lifts and mixed anomalies with the connected inner group.',
            'For e=0, determine arbitrary full groups of all BW32 inner neighbours; root systems alone do not suffice.',
        ],
        'sources_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in [Path(__file__), ROOT/'results/bw32_witness.json', ROOT/'results/e8_witness.json']},
    }
    # Every individual neighbour only has its own canonical rank lower bound;
    # 25 above is attained in this family and is not claimed on every member.
    out['full_rank_interval_proved_scope'] = 'Maximum over the family; not every individual neighbour.'
    (ROOT/'results/round6_bw40.json').write_text(json.dumps(out, indent=2)+'\n')
    for row in classes:
        print(row, flush=True)
    print('Exact enhanced commutants:', [(x['name'], x['commutant_determinant']) for x in models])


if __name__ == '__main__':
    main()
