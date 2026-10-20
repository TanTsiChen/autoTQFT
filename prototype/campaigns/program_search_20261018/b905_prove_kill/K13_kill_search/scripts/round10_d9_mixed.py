"""Exact affine mixed-anomaly tensors for the thirteen round-9 images.

For a fixed toral residue v, put w=(v+vS)/2 in the fixed lattice.
The cyclic anomaly difference is q(w)+F_S(w)+t(w).  This formula
uses the full cubic anomaly: both image generators and image pairs
are retained.  It does not assert that the global anomaly is quadratic.
"""
from itertools import combinations
from pathlib import Path
import argparse
import hashlib
import json
import os
import resource
import sys

import numpy as np
import sympy as sp

from algebra import affine_solve, bits, echelon, pack, parity, rank, reduce

ROOT = Path(__file__).resolve().parents[1]
N = 40
ONE = (1 << N)-1


def peak_bytes():
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak if sys.platform == "darwin" else 1024*peak


class Engine:
    def __init__(self):
        source = json.loads((ROOT/'results/round6_bw40_d9.json').read_text())
        self.basis = sp.Matrix(source['neighbour_basis'])
        self.frame = sp.Matrix(source['frame_basis'])
        a = self.basis*self.frame.inv()
        self.z = np.array((4*a).tolist(), dtype=np.int64)
        self.inverse = np.array(a.inv().tolist(), dtype=np.int64)
        self.gram = np.array((self.basis*self.basis.T/8).tolist(), dtype=np.int64)
        self.cocycle = np.tril(self.gram, -1) + np.diag(np.diag(self.gram)//2)
        self.identity = np.eye(N, dtype=np.int64)

    def matrix(self, g):
        signs = np.array([1-2*((g['sign_mask'] >> j) & 1) for j in range(N)], dtype=np.int64)
        numerator = (self.z*signs) @ self.inverse[g['permutation'], :]
        assert np.all(numerator % 4 == 0)
        return numerator//4

    def correction(self, s, vectors):
        defect = np.triu((self.cocycle-s @ self.cocycle @ s.T) % 2, 1)
        v = vectors % 2
        return np.sum((v @ defect)*v, axis=1) % 2

    def prepare(self, rec):
        matrices = [self.matrix(g) for g in rec['nonnegation_generators']]
        v = np.array([bits(x, N) for x in rec['fixed_torus_basis']], dtype=np.int64)
        characters = [pack(row) for row in v @ self.gram]
        translations = [c << (N*i) for i in range(len(matrices)) for c in characters]
        conjugations = [sum(pack(s[:, j]+self.identity[:, j]) << (N*i)
                            for i, s in enumerate(matrices)) for j in range(N)]
        full = echelon(map(int, rec['homogeneous_basis']))
        discarded = echelon(translations+conjugations)
        assert all(reduce(x, full) == 0 for x in discarded)
        basis = list(discarded)
        quotient = []
        for row in full:
            if reduce(row, basis):
                quotient.append(row)
                basis = echelon(basis+[row])
        assert len(basis) == len(full)
        phase_words = [int(rec['particular'])]+quotient
        phases = [np.array([bits((word >> (N*i)) & ONE, N) for word in phase_words], dtype=np.int64)
                  for i in range(len(matrices))]
        equations = []
        origins = []
        projections = []
        polar_nonzero = []
        # Include -I as the first image generator. Its mixed derivative is zero.
        all_matrices = [-self.identity]+matrices
        all_phases = [np.zeros((len(phase_words), N), dtype=np.int64)]+phases
        for degree in (1, 2):
            for inds in combinations(range(len(all_matrices)), degree):
                if degree == 1:
                    s = all_matrices[inds[0]]
                    t = all_phases[inds[0]]
                else:
                    i, j = inds
                    left, right = all_matrices[i], all_matrices[j]
                    s = left @ right
                    t = (all_phases[i]+all_phases[j] @ left.T) % 2
                    t[0] ^= self.correction(right, left)
                numerator = v @ (self.identity+s)
                assert np.all(numerator % 2 == 0)
                w = numerator//2
                assert np.array_equal(w @ s, w)
                gram = w @ self.gram @ w.T
                polar = [pack(row) for row in gram]
                if any(polar):
                    polar_nonzero.append([list(inds), polar])
                constant = ((np.diag(gram)//2)+self.correction(s, w)+(w @ t[0])) % 2
                coefficients = (w @ t[1:].T) % 2
                for k in range(len(v)):
                    equations.append((pack(coefficients[k]), int(constant[k])))
                    origins.append([sum(1 << i for i in inds), k])
                projections.append([sum(1 << i for i in inds), [pack(row) for row in w]])
        return dict(matrices=matrices, v=v, quotient=quotient, discarded=discarded,
                    equations=equations, origins=origins, projections=projections,
                    polar_nonzero=polar_nonzero)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('--class-index', type=int)
    args = parser.parse_args()
    engine = Engine()
    inputs = json.loads((ROOT/'results/round9_d9_full_images.json').read_text())
    for rec in inputs['records']:
        if rec.get('anomaly_free_rank_upper_from_toral_form', 0) <= 25:
            continue
        if args.class_index is not None and rec['class_index'] != args.class_index:
            continue
        prep = engine.prepare(rec)
        equations = prep['equations']
        dim = len(prep['quotient'])
        sol = affine_solve(equations, dim, certificate=True)
        f = len(prep['v'])
        # Phase-independent rows already impose a lower bound on mixed rank.
        constant_rows = []
        for start in range(0, len(equations), f):
            block = equations[start:start+f]
            if all(row == 0 for row, rhs in block):
                constant_rows.append(pack(rhs for row, rhs in block))
        out = dict(class_index=rec['class_index'], section_index=rec['section_index'],
                   lattice_image_rank=rec['lattice_image_rank'], toral_dimension=f,
                   phase_quotient_dimension=dim,
                   phase_quotient_basis=[str(x) for x in prep['quotient']],
                   discarded_phase_basis=[str(x) for x in prep['discarded']],
                   mixed_equations=equations, mixed_origins=prep['origins'],
                   toral_pair_polar_obstructions=prep['polar_nonzero'],
                   full_kernel_mixed_solution=sol,
                   constant_mixed_rank=rank(constant_rows),
                   constant_mixed_rows=constant_rows,
                   source_sha256={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
                                  for name in ['results/round9_d9_full_images.json', 'results/round6_bw40_d9.json']},
                   maximum_resident_set_bytes=peak_bytes())
        path = ROOT/'results'/f"round10_d9_mixed_{rec['class_index']}_{rec['section_index']}.json"
        path.write_text(json.dumps(out, indent=2)+'\n')
        print(rec['class_index'], 'b', rec['lattice_image_rank'], 'f', f, 'phases', dim,
              'full kernel', sol['consistent'], 'constant rank', rank(constant_rows),
              'toral polar obstructions', len(prep['polar_nonzero']), flush=True)
        assert peak_bytes() < 3*1024**3


if __name__ == '__main__':
    main()
