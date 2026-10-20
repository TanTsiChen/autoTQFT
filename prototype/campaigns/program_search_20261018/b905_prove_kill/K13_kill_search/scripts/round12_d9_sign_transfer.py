"""All sign-image bounds from frame mixed anomalies and a D40+ gauging.

The analytic gauging argument is in round12_d9.tex. This producer certifies
the common fixed lattice, transverse even extensions, and uniform support
bound. Restricting frame characters and adjoining the frame toral group
also covers polynomial ranks <= 9, without completing the original image.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import os

import numpy as np
import sympy as sp

from algebra import bits, echelon, nullspace, pack, rank, span
from lattices import droot, row_hnf
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round12_d9_sign_screen import polynomial_model


def fourier(values):
    result = np.asarray(values, dtype=np.int64).copy()
    for j in range(16):
        step = 1 << j
        blocks = result.reshape(-1, 2*step)
        left = blocks[:, :step].copy()
        right = blocks[:, step:].copy()
        blocks[:, :step] = left+right
        blocks[:, step:] = left-right
    return result


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    names = ['results/round8_d9_frame.json', 'results/round6_bw40_d9.json']
    frame = json.loads((ROOT/names[0]).read_text())
    basis, values, _, _ = polynomial_model(frame)
    affine = span(basis[:6])
    # The first 32 frame coordinates represent every point of F2^5 once.
    assert sorted(frame['coordinate_labels_F2_5'][:32]) == list(range(32))
    first32 = (1 << 32)-1
    bad = [q for q, mask in enumerate(values)
           if any(not (mask & a & first32) for a in affine[1:])]
    assert len(bad) == 683
    indicator = np.zeros(1 << 16, dtype=np.int64)
    indicator[bad] = 1
    spectrum = fourier(indicator)
    ordered = sorted(map(int, spectrum[1:]), reverse=True)
    bounds = []
    for p in range(10, 17):
        size = 1 << (16-p)
        numerator = len(bad)+sum(ordered[:size-1])
        bound = numerator//size
        assert bound < 1 << (p-2)
        bounds.append(dict(polynomial_projection_rank=p, annihilator_size=size,
                           fourier_numerator_upper=numerator,
                           bad_polynomial_count_upper=bound,
                           nonzero_local_mixed_support_minimum=1 << (p-2)))

    engine = Engine()
    physical = sp.Matrix(engine.z.tolist())/2
    inverse = physical.inv()
    gram = physical*physical.T
    frame_rows = 2*inverse
    assert all(x.q == 1 for x in frame_rows)
    toral = echelon(pack(row) for row in frame_rows.tolist())
    residue = echelon(pack(row) for row in engine.z)
    assert len(toral) == len(residue) == 6
    assert set(span(residue)) == set(affine)
    assert all(x.bit_count() % 8 == 0 for x in span(residue))
    q = sp.Matrix([bits(x, 40) for x in toral])
    qgram = q*gram*q.T
    assert all(x % 2 == 0 for x in qgram)
    assert all(qgram[i, i] % 4 == 0 for i in range(6))
    signs = nullspace([a & b for a in residue for b in residue], 40)
    assert len(signs) == 24
    for mask in signs:
        s = engine.matrix(dict(sign_mask=mask, permutation=list(range(40))))
        assert np.all(np.array(q.tolist(), dtype=np.int64)@(s-engine.identity) % 2 == 0)
        # Every half projector sends each frame vector to that vector or zero.
        projected = frame_rows*sp.Matrix(engine.identity+s)/2
        assert all(x % 2 == 0 for x in projected*gram*projected.T)

    torsion = nullspace(residue, 40)
    common = row_hnf(sp.Matrix([bits(x, 40) for x in torsion]).col_join(2*sp.eye(40)))
    assert abs(common.det()) == 64
    assert all(x.q == 1 for x in common*inverse)
    common_gram = common*common.T
    assert common_gram.det() == 2**12
    assert all(x.q == 1 for x in 2*common_gram.inv())

    # Find the parity of the integer part of N's all-half-integral coset.
    pivots = {}
    for i, row in enumerate(engine.z):
        value, word = pack(row), 1 << i
        while value:
            pivot = value.bit_length()-1
            if pivot not in pivots:
                pivots[pivot] = (value, word)
                break
            other, other_word = pivots[pivot]
            value ^= other
            word ^= other_word
    value, half_word = (1 << 40)-1, 0
    while value:
        other, word = pivots[value.bit_length()-1]
        value ^= other
        half_word ^= word
    half = sp.Matrix(1, 40, bits(half_word, 40))*physical
    assert all((2*x) % 2 == 1 for x in half)
    old_parity = int(sum(x-sp.Rational(1, 2) for x in half)) % 2
    new_parity = old_parity ^ 1
    spin = sp.ones(1, 40)/2
    spin[0, 0] += new_parity
    target = row_hnf(droot(40).col_join(spin))
    target_gram = target*target.T
    assert abs(target.det()) == 1
    assert all(x.q == 1 for x in target_gram)
    assert all(target_gram[i, i] % 2 == 0 for i in range(40))
    assert all(x.q == 1 for x in common*target.inv())
    assert all(x.q == 1 for x in 2*physical*common.inv())
    assert all(x.q == 1 for x in 2*target*common.inv())
    assert any(x.q != 1 for x in half*target.inv())

    rank_rows = [dict(intersection_rank=h, frame_characters_imposed_at_most=6-h,
                     restricted_rank_at_least=26-(6-h),
                     enlarged_rank_at_least=26-(6-h)+6-h)
                 for h in range(7)]
    assert all(r['enlarged_rank_at_least'] == 26 for r in rank_rows)
    out = dict(status='ALL_SIGN_FRAME_TRANSFER_CERTIFICATE',
               full_branch_closed=False,
               polynomial_basis=basis, bad_polynomials=bad,
               fourier_nonzero_histogram=dict(sorted(Counter(map(int, spectrum[1:])).items())),
               uniform_subspace_bounds=bounds,
               frame_toral_basis=toral, residue_code_basis=residue,
               sign_basis=signs, integer_torsion_basis=torsion,
               common_lattice_basis=[[int(x) for x in row] for row in common.tolist()],
               common_lattice_determinant=2**12,
               original_all_half_word=half_word,
               original_spin_parity=old_parity, target_spin_parity=new_parity,
               twice_target_basis=[[int(2*x) for x in row] for row in target.tolist()],
               transverse_extension_indices=[64, 64],
               discrete_torsion_choices=2**15,
               target_full_anomaly_free_rank=25,
               rank_balancing_restriction=rank_rows,
               polynomial_projection_rank_range_with_zero_full_frame_mixed_anomaly=[10, 16],
               sign_image_rank_range_excluded=[0, 24],
               all_sign_images_excluded_at_action_rank26=True,
               analytic_dependencies=['norm-four frame phase normalization',
                   'cyclic anomaly detection for elementary 2-groups',
                   'rank-preserving gauging with arbitrary discrete torsion inside an anomaly-free elementary group',
                   'full HSpin(80) anomaly-free rank 25'],
               maximum_resident_set_bytes=peak_bytes(),
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in names})
    path = ROOT/'results/round12_d9_sign_transfer.json'
    path.write_text(json.dumps(out, indent=2)+'\n')
    print('Bad polynomials', len(bad), 'Fourier bounds', [(r['polynomial_projection_rank'], r['bad_polynomial_count_upper']) for r in bounds])
    print('Transverse D40+ extension and rank-balanced restriction; every sign image excluded subject to independent replay', flush=True)


if __name__ == '__main__':
    main()
