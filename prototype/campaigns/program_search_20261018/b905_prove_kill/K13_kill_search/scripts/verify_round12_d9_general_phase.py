"""Independent complete modulo-eight solution and inverse-Gram/RUP replay."""
from itertools import combinations
from math import lcm
from pathlib import Path
import hashlib
import json
import os
import resource
import subprocess
import sys

import numpy as np
import sympy as sp

from verify_round9_d9 import kernel, lowbasis, pack, rank, same_space
from verify_round10_d9 import primitive_fixed, check_cnf

ROOT = Path(__file__).resolve().parents[1]


def module_counts(matrix):
    """Row-only unit elimination and division, independent of diagonalization."""
    a = matrix.copy().astype(np.int16); pivot = 0; counts = []
    for modulus in (8, 4, 2):
        start = pivot
        for column in range(a.shape[1]):
            choices = np.flatnonzero(a[pivot:, column] & 1)
            if not len(choices):
                continue
            i = pivot+int(choices[0]); a[[pivot, i]] = a[[i, pivot]]
            a[pivot] = a[pivot]*pow(int(a[pivot, column]), -1, modulus) % modulus
            rows = np.flatnonzero(a[pivot+1:, column])+pivot+1
            a[rows] = (a[rows]-a[rows, column, None]*a[pivot]) % modulus
            pivot += 1
        counts.append(pivot-start)
        assert not np.any(a[pivot:] & 1); a[pivot:] //= 2
    return counts


def binary_inverse(a):
    n = len(a); rows = [pack(row) | (1 << (n+i)) for i, row in enumerate(a)]
    for j in range(n):
        i = next(i for i in range(j, n) if rows[i] >> j & 1)
        rows[j], rows[i] = rows[i], rows[j]
        for k in range(n):
            if k != j and rows[k] >> j & 1:
                rows[k] ^= rows[j]
    assert all((row & ((1 << n)-1)) == 1 << i for i, row in enumerate(rows))
    return np.array([[(row >> (n+j)) & 1 for j in range(n)] for row in rows], dtype=np.int64)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round12_d9_general_phase.json', 'results/round12_d9_parent58_extensions.json',
             'results/round6_bw40_d9.json']
    data, extensions, source = [json.loads((ROOT/n).read_text()) for n in names]
    assert data['status'] == 'UNSAT_PENDING_INDEPENDENT_REPLAY'
    for n, digest in data['source_sha256'].items():
        assert hashlib.sha256((ROOT/n).read_bytes()).hexdigest() == digest
    rec = extensions['records'][164]
    b = sp.Matrix(source['neighbour_basis']); exact_gram = b*b.T/8
    gram = np.array(exact_gram.tolist(), dtype=np.int64); a = b*sp.Matrix(source['frame_basis']).inv()
    z = np.array((4*a).tolist(), dtype=np.int64); qi = np.array(a.inv().tolist(), dtype=np.int64)
    identity = np.eye(40, dtype=np.int64); cocycle = np.tril(gram, -1)+np.diag(np.diag(gram)//2)
    ms = []
    for g in rec['generators']:
        numerator = z.copy()
        for j in range(40):
            if g['sign_mask'] >> j & 1: numerator[:, j] *= -1
        numerator = numerator @ qi[g['permutation']]; assert not np.any(numerator % 4)
        s = numerator//4; assert np.array_equal(s @ s, identity) and np.array_equal(s @ gram @ s.T, gram)
        assert all(np.array_equal(s @ t, t @ s) for t in ms); ms.append(s)
    def correction(s, rows):
        d = (cocycle-s @ cocycle @ s.T) % 2; out = np.zeros(len(rows), dtype=np.int64)
        for i in range(40):
            for j in range(i+1, 40):
                if d[i, j]: out ^= (rows[:, i] & rows[:, j]) & 1
        return out
    fixed = kernel([pack(s[:, j]) ^ (1 << j) for s in ms for j in range(40)], 40)
    same_space(fixed, rec['fixed_basis']); assert len(fixed) == 7
    v = np.array([[(x >> j) & 1 for j in range(40)] for x in fixed], dtype=np.int64)
    assert not np.any((v @ gram @ v.T) % 2) and not np.any(np.diag(v @ gram @ v.T) % 4)
    n = 760; blocks = []
    for i, s in enumerate(ms):
        block = np.zeros((40, n+1), dtype=np.int64)
        block[:, 40*i:40*(i+1)] = identity+s; block[:, -1] = 4*correction(s, s); blocks.append(block)
        for j, t in enumerate(ms[:i]):
            block = np.zeros((40, n+1), dtype=np.int64)
            block[:, 40*i:40*(i+1)] = t-identity; block[:, 40*j:40*(j+1)] = identity-s
            block[:, -1] = 4*(correction(s, t)^correction(t, s)); blocks.append(block)
    # Reverse composition and a different basis of the full fixed torus.
    for degree in (1, 2):
        for inds in combinations(range(19), degree):
            s = identity.copy(); phase = np.zeros((40, n), dtype=np.int64); const = np.zeros(40, dtype=np.int64)
            for i in inds:
                gen = ms[i]
                phase = gen @ phase; phase[:, 40*i:40*(i+1)] += identity
                const = gen @ const+4*correction(s, gen); s = gen @ s
            projected = v @ (identity+s); assert not np.any(projected % 2); projected //= 2
            # Polar form from the self-adjoint projection, not Gram of projections.
            polar = v @ (identity+s) @ gram @ v.T
            assert not np.any(polar % 4)
            block = np.zeros((7, n+1), dtype=np.int64)
            block[:, :-1] = projected @ phase
            block[:, -1] = 4*(np.diag(polar)//4+correction(s, projected))-projected @ const
            blocks.append(block)
    system = np.concatenate(blocks) % 8; solution = data['solution']
    particular = np.array(solution['particular'], dtype=np.int64)
    homogeneous = np.array(solution['homogeneous_generators'], dtype=np.int64)
    assert not np.any((system[:, :-1] @ particular-system[:, -1]) % 8)
    assert not np.any(system[:, :-1] @ homogeneous.T % 8)
    counts = module_counts(system[:, :-1]); diagonal = solution['diagonal']
    assert counts == [diagonal.count(d) for d in (1, 2, 4)]
    exponent = 3*n-3*counts[0]-2*counts[1]-counts[2]
    assert exponent == solution['homogeneous_group_log2_order'] == 248
    transform = np.array(solution['column_transform'], dtype=np.int64)
    inv2 = binary_inverse(transform); indices = solution['generator_columns']; orders = solution['generator_orders']
    assert indices == [j for j in range(n) if j >= len(diagonal) or diagonal[j] > 1]
    assert orders == [diagonal[j] if j < len(diagonal) else 8 for j in indices]
    assert np.array_equal(homogeneous, np.array([transform[:, j]*(8//order) % 8 for j, order in zip(indices, orders)]))
    assert sum(order.bit_length()-1 for order in orders) == exponent
    # Reconstruct toral section translations in the parameter group by binary
    # inversion followed by two Hensel lifts, rather than inversion modulo eight.
    translations = []
    saved_v = np.array([[(x >> j) & 1 for j in range(40)] for x in rec['fixed_basis']], dtype=np.int64)
    chars = 4*(saved_v @ gram % 2)
    for i in range(19):
        for char in chars:
            vec = np.zeros(n, dtype=np.int64); vec[40*i:40*(i+1)] = char; translations.append(vec)
    target = np.array(translations, dtype=np.int64).T
    coordinates = np.zeros_like(target)
    for bit in range(3):
        residual = target-transform @ coordinates
        assert not np.any(residual % (1 << bit))
        coordinates += (1 << bit)*(inv2 @ (residual//(1 << bit)) % 2)
    assert not np.any((transform @ coordinates-target) % 8)
    values = []
    for column in coordinates.T:
        assert all(column[j] % 8 == 0 for j in range(n) if j not in indices)
        coefficients = []
        for j, order in zip(indices, orders):
            step = 8//order; assert column[j] % step == 0; coefficients.append(column[j]//step)
        values.append(pack(coefficients))
    saved_translations = list(map(int, solution['toral_translation_parameter_basis']))
    same_space(values, saved_translations)
    q = len(homogeneous); selected = data['selected_phase_generator_indices']; d = len(selected)
    phases = np.array([particular.tolist()]+homogeneous.tolist(), dtype=np.int64).reshape(q+1, 19, 40)
    character_rows = []; polynomials = []; evaluations = 0
    for saved, expected_polynomial in zip(data['models'], data['polynomials']):
        word = saved['image_word']; s = identity.copy(); t = np.zeros((q+1, 40), dtype=np.int64)
        for i in reversed(range(19)):
            if word >> i & 1:
                gen = ms[i]; new = phases[:, i]+t @ gen.T
                new[0] += 4*correction(s, gen); t = new % 8; s = gen @ s
        u = primitive_fixed(s); ui = np.array(u.tolist(), dtype=np.int64).reshape(-1, 40)
        inv = (u*exact_gram*u.T).inv(); den = lcm(*[int(x.q) for x in inv])
        numerator = np.array((den*inv).tolist(), dtype=np.int64)
        linear_characters = t[1:] @ ui.T; assert not np.any(linear_characters % 4)
        character_rows.extend(pack(row) for row in (linear_characters//4).T)
        changes = t[1+np.array(selected, dtype=np.int64)]
        sample = [t[0]]+[t[0]+row for row in changes]
        pairs = list(combinations(range(d), 2)); sample += [t[0]+changes[i]+changes[j] for i, j in pairs]
        sample = np.array(sample, dtype=np.int64) % 8
        cs = sample @ ui.T+4*correction(s, ui); assert not np.any(cs % 4); cs = cs//4 % 2
        nums = (40-len(ui))*den+2*np.sum((cs @ numerator)*cs, axis=1)
        assert not np.any(nums % (4*den)); types = nums//(4*den) % 2
        polynomial = int(types[0])
        for i in range(d): polynomial |= int(types[1+i] ^ types[0]) << (1+i)
        for k, (i, j) in enumerate(pairs, 1+d):
            polynomial |= int(types[k] ^ types[1+i] ^ types[1+j] ^ types[0]) << k
        assert polynomial == int(expected_polynomial); polynomials.append(polynomial); evaluations += len(types)
    # The quotient need only cover the equations actually used for UNSAT.
    assert rank(saved_translations+kernel(character_rows, q)+[1 << j for j in selected]) == q
    cnf = ROOT/'results/round12_d9_general_phase.cnf'; proof = cnf.with_suffix('.rup')
    check_cnf(cnf, d, polynomials)
    completed = subprocess.run([str(ROOT/'results/round10_check_rup'), str(cnf), str(proof)],
                               check=True, capture_output=True, text=True)
    peak = max(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss, resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
    if sys.platform != 'darwin': peak *= 1024
    assert peak < 3*1024**3
    names += [str(cnf.relative_to(ROOT)), str(proof.relative_to(ROOT)), 'scripts/check_rup.cpp']
    out = dict(status='PASS_GENERAL_EIGHTH_PHASE_FULL_KERNEL_EXCLUSION', extension_index=164,
               complete_phase_module_log2_order=exponent, homogeneous_generators=q,
               toral_translation_parameter_rank=rank(saved_translations), effective_parameters=d,
               polynomials_verified=len(polynomials), inverse_gram_evaluations=evaluations,
               proof=json.loads(completed.stdout), action_rank_upper=25, full_branch_closed=False,
               maximum_resident_set_bytes=peak,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    (ROOT/'results/round12_d9_general_phase_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], 'polynomials', len(polynomials), 'evaluations', evaluations, flush=True)


if __name__ == '__main__':
    main()
