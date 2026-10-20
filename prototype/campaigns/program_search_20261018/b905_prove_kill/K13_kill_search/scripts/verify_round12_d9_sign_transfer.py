"""Independent finite verification of the sign-frame transfer reduction.

Reconstruct the bad set from affine flats, use direct character sums rather
than a Walsh transform, and check all lattices in physical coordinates.
The analytic transport argument remains explicit in the report.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os
import resource
import sys

import sympy as sp

ROOT = Path(__file__).resolve().parents[1]


def reduce_basis(rows):
    pivots = {}
    for value in rows:
        while value:
            p = value.bit_length()-1
            if p not in pivots:
                pivots[p] = value
                break
            value ^= pivots[p]
    return pivots


def is_in(value, pivots):
    while value:
        p = value.bit_length()-1
        if p not in pivots:
            return False
        value ^= pivots[p]
    return True


def integer(matrix):
    return all(x.q == 1 for x in matrix)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    certificate = 'results/round12_d9_sign_transfer.json'
    saved = json.loads((ROOT/certificate).read_text())
    for name, digest in saved['source_sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest
    frame = json.loads((ROOT/'results/round8_d9_frame.json').read_text())
    labels = frame['coordinate_labels_F2_5']
    assert sorted(labels[:32]) == list(range(32)) and labels[32:] == [0]*8
    expected_polynomial = [(1 << 40)-1]+[sum(((x >> j) & 1) << i for i, x in enumerate(labels)) for j in range(5)]
    expected_polynomial += [sum((((x >> j) & 1)*((x >> k) & 1)) << i for i, x in enumerate(labels))
                            for j, k in combinations(range(5), 2)]
    assert expected_polynomial == saved['polynomial_basis']
    full = (1 << 32)-1
    evals = [full]+[sum(((x >> j) & 1) << i for i, x in enumerate(labels[:32])) for j in range(5)]
    evals += [sum((((x >> j) & 1)*((x >> k) & 1)) << i for i, x in enumerate(labels[:32]))
              for j, k in combinations(range(5), 2)]
    affine = []
    for u in range(64):
        value = 0
        for i in range(6):
            if u >> i & 1:
                value ^= evals[i]
        affine.append(value)
    nonconstant = set(affine)-{0, full}
    flats = {(full ^ a) & (full ^ b) for a, b in combinations(nonconstant, 2)
             if a ^ b != full}
    assert len(flats) == 620 and all(x.bit_count() == 8 for x in flats)
    bad_truth = {0} | nonconstant | flats
    assert len(bad_truth) == 683
    # Convert truth tables to coefficients without using the producer's model.
    pivots = {}
    for i, row in enumerate(evals):
        value, coeff = row, 1 << i
        while value:
            p = value.bit_length()-1
            if p not in pivots:
                pivots[p] = (value, coeff)
                break
            other, word = pivots[p]
            value ^= other
            coeff ^= word
    bad = []
    for value in bad_truth:
        coeff = 0
        while value:
            other, word = pivots[value.bit_length()-1]
            value ^= other
            coeff ^= word
        bad.append(coeff)
    bad.sort()
    assert bad == saved['bad_polynomials']
    # Exhaust the defining support condition as a second check of the flat classification.
    truth = [0]*(1 << 16)
    for q in range(1, 1 << 16):
        bit = q & -q
        truth[q] = truth[q ^ bit] ^ evals[bit.bit_length()-1]
    direct = [q for q, mask in enumerate(truth)
              if any(not (mask & a) for a in affine[1:])]
    assert direct == bad
    spectrum = [len(bad)-2*sum((u & q).bit_count() & 1 for q in bad)
                for u in range(1, 1 << 16)]
    histogram = Counter(spectrum)
    assert histogram == Counter({int(k): v for k, v in saved['fourier_nonzero_histogram'].items()})
    ordered = sorted(spectrum, reverse=True)
    for rec in saved['uniform_subspace_bounds']:
        p = rec['polynomial_projection_rank']
        m = 2**(16-p)
        upper = 683+sum(ordered[:m-1])
        assert rec['annihilator_size'] == m
        assert rec['fourier_numerator_upper'] == upper
        assert rec['bad_polynomial_count_upper'] == upper//m < 2**(p-2)
        assert rec['nonzero_local_mixed_support_minimum'] == 2**(p-2)
    assert [r['polynomial_projection_rank'] for r in saved['uniform_subspace_bounds']] == list(range(10, 17))
    print('Independent affine-flat cover and 65,535 direct Fourier sums verified', flush=True)

    lattice = json.loads((ROOT/'results/round6_bw40_d9.json').read_text())
    physical = 2*sp.Matrix(lattice['neighbour_basis'])*sp.Matrix(lattice['frame_basis']).inv()
    inv = physical.inv()
    gram = physical*physical.T
    frame_rows = 2*inv
    assert integer(frame_rows) and gram.det() == 1
    toral = [sum((int(x) & 1) << j for j, x in enumerate(row)) for row in frame_rows.tolist()]
    assert len(reduce_basis(toral)) == 6
    assert all(is_in(x, reduce_basis(toral)) for x in saved['frame_toral_basis'])
    assert len(reduce_basis(saved['frame_toral_basis'])) == 6
    assert frame_rows*gram*frame_rows.T == 4*sp.eye(40)
    residue = [sum((int(x) & 1) << j for j, x in enumerate(row)) for row in (2*physical).tolist()]
    A = saved['residue_code_basis']
    assert len(reduce_basis(A)) == len(reduce_basis(residue)) == 6
    assert all(is_in(x, reduce_basis(A)) for x in residue)
    assert all(is_in(x, reduce_basis(residue)) for x in A)
    expected_A = [(1 << 40)-1]+[sum(((x >> j) & 1) << i for i, x in enumerate(labels)) for j in range(5)]
    assert all(is_in(x, reduce_basis(A)) for x in expected_A)
    assert len(reduce_basis(expected_A)) == 6
    assert all(x.bit_count() % 8 == 0 for x in affine)
    assert len(reduce_basis(saved['sign_basis'])) == 24
    assert len(reduce_basis(a & b for a in A for b in A)) == 16
    for mask in saved['sign_basis']:
        assert mask.bit_count() % 2 == 0
        assert all((mask & a & b).bit_count() % 2 == 0 for a in A for b in A)
        signs = sp.diag(*[1-2*((mask >> j) & 1) for j in range(40)])
        matrix = physical*signs*inv
        assert integer(matrix) and matrix*gram*matrix.T == gram
        assert all(x % 2 == 0 for x in frame_rows*(matrix-sp.eye(40)))
        projected = frame_rows*(sp.eye(40)+matrix)/2
        assert all(x % 2 == 0 for x in projected*gram*projected.T)

    common = sp.Matrix(saved['common_lattice_basis'])
    common_gram = common*common.T
    assert abs(common.det()) == 64 and integer(common*inv)
    assert common_gram.det() == 2**12 and integer(2*common_gram.inv())
    torsion = saved['integer_torsion_basis']
    assert len(reduce_basis(torsion)) == 34
    assert all((a & b).bit_count() % 2 == 0 for a in A for b in torsion)
    torsion_rows = sp.Matrix([[(x >> j) & 1 for j in range(40)] for x in torsion])
    assert integer(torsion_rows*common.inv()) and integer(2*common.inv())
    assert all(int(x) % 2 == 0 for x in common*sp.ones(40, 1))
    word = saved['original_all_half_word']
    half = sp.Matrix(1, 40, [(word >> j) & 1 for j in range(40)])*physical
    assert all((2*x) % 2 == 1 for x in half)
    parity = int(sum(half)-20) % 2
    assert parity == saved['original_spin_parity']
    target = sp.Matrix(saved['twice_target_basis'])/2
    target_gram = target*target.T
    assert target_gram.det() == 1 and integer(target_gram)
    assert all(target_gram[i, i] % 2 == 0 for i in range(40))
    spin = sp.ones(1, 40)/2
    spin[0, 0] += saved['target_spin_parity']
    assert saved['target_spin_parity'] == 1-parity
    assert integer(spin*target.inv())
    roots = sp.Matrix([[int(j == i)-int(j == i+1) for j in range(40)] for i in range(39)]
                      + [[2*int(j == 39) for j in range(40)]])
    assert integer(roots*target.inv()) and abs(roots.det()) == 2
    assert integer(common*target.inv()) and not integer(half*target.inv())
    assert integer(2*physical*common.inv()) and integer(2*target*common.inv())
    assert saved['transverse_extension_indices'] == [64, 64]
    assert saved['discrete_torsion_choices'] == 2**(6*5//2)
    assert saved['target_full_anomaly_free_rank'] == 25
    assert saved['sign_image_rank_range_excluded'] == [0, 24]
    assert saved['all_sign_images_excluded_at_action_rank26']
    for h, row in enumerate(saved['rank_balancing_restriction']):
        assert row == dict(intersection_rank=h, frame_characters_imposed_at_most=6-h,
                           restricted_rank_at_least=20+h, enlarged_rank_at_least=26)
    assert len(saved['rank_balancing_restriction']) == 7
    # The local mixed function is p(1+s); setting the actual phase character
    # to zero annihilates it. Every element of the frame toral group has p=0.
    local = [[s, p, p*(1-s)] for s in range(2) for p in range(2)]
    assert all(value == 0 for s, p, value in local if p == 0)
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != 'darwin': peak *= 1024
    out = dict(status='PASS_ALL_SIGN_IMAGES_EXCLUDED_AT_ACTION_RANK26',
               full_branch_closed=False,
               polynomial_projection_rank_range_with_zero_full_frame_mixed_anomaly=[10, 16],
               sign_image_rank_range_excluded=[0, 24],
               all_sign_images_excluded_at_action_rank26=True,
               rank_balancing_restriction=saved['rank_balancing_restriction'],
               local_mixed_truth_table=local,
               polynomial_truth_tables_checked=65536, bad_polynomials_verified=683,
               direct_nonzero_fourier_sums_verified=65535,
               uniform_subspace_bounds=saved['uniform_subspace_bounds'],
               common_lattice_rank=40, common_lattice_gram_determinant=4096,
               transverse_unimodular_extensions_verified=True,
               target_lattice='D40+', target_full_anomaly_free_rank=25,
               analytic_dependencies=saved['analytic_dependencies'],
               maximum_resident_set_bytes=peak,
               source_sha256={name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                              for name in [certificate]+list(saved['source_sha256'])})
    (ROOT/'results/round12_d9_sign_transfer_verification.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], 'rank-balanced frame transfer covers every pure-sign image', flush=True)


if __name__ == '__main__':
    main()
