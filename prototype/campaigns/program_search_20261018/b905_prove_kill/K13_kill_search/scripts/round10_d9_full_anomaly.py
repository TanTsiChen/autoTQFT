"""Produce exact degree-at-most-two phase equations for cyclic anomalies.

Image words through weight three determine the entire cubic restriction.
Every equation is expressed on the complete normalized phase space modulo
fixed-torus section changes and binary-torus conjugation.  If a linear
combination of these polynomial equations is 1, its saved XOR certificate
excludes every phase assignment without a quadraticity assumption on the
group variables.
"""
from itertools import combinations
from math import lcm
from pathlib import Path
import argparse
import hashlib
import json
import os
import time

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form

from algebra import bits, pack
from round10_d9_mixed import Engine, N, ONE, ROOT, peak_bytes


class PolynomialEngine(Engine):
    def __init__(self):
        super().__init__()
        inverse = sp.Matrix(self.gram).inv()
        assert all(x.q == 1 for x in inverse)
        self.gram_inverse = np.array(inverse.tolist(), dtype=np.int64)

    def anomaly_model(self, s, phase):
        projection = hermite_normal_form(sp.Matrix(s+self.identity).T).T/2
        if not projection.rows:
            return 0, dict(fixed_basis=[], inverse_denominator=1, inverse_numerator=[],
                           fixed_character=[], type_numerator=[40, 1])
        # Unimodularity identifies the dual of the projected lattice with
        # the primitive fixed lattice.  HNF sees only bounded 40x40 inputs.
        projected_gram = projection*sp.Matrix(self.gram)*projection.T
        u = projected_gram.inv()*projection
        assert all(x.q == 1 for x in u)
        u = hermite_normal_form(sp.Matrix(u.rows, u.cols, [int(x) for x in u]).T).T
        ui = np.array(u.tolist(), dtype=np.int64)
        inverse = (u*sp.Matrix(self.gram)*u.T).inv()
        denominator = lcm(*[int(x.q) for x in inverse])
        numerator = np.array((denominator*inverse).tolist(), dtype=np.int64)
        character = (ui @ phase+self.correction(s, ui)) % 2
        value_numerator = int((N-u.rows)*denominator+2*(character @ numerator @ character))
        assert value_numerator % (4*denominator) == 0
        value = (value_numerator//(4*denominator)) % 2
        return value, dict(fixed_basis=ui.tolist(), inverse_denominator=denominator,
                          inverse_numerator=numerator.tolist(), fixed_character=character.tolist(),
                          type_numerator=[value_numerator, denominator])

    def polynomial(self, s, phases):
        constant, model = self.anomaly_model(s, phases[0])
        residues = (phases[1:] @ self.gram_inverse) % 2
        numerator = residues @ (self.identity+s)
        assert np.all(numerator % 2 == 0)
        projected = numerator//2
        gram = projected @ self.gram @ projected.T
        linear = (np.diag(gram)//2+self.correction(s, projected)+projected @ phases[0]) % 2
        polynomial = int(constant)
        dimension = len(phases)-1
        for i in range(dimension):
            polynomial |= int(linear[i]) << (1+i)
        for index, (i, j) in enumerate(combinations(range(dimension), 2)):
            polynomial |= int(gram[i, j] % 2) << (1+dimension+index)
        return polynomial, model

    def words(self, rec, quotient):
        matrices = [-self.identity]+[self.matrix(g) for g in rec['nonnegation_generators']]
        phase_words = [int(rec['particular'])]+quotient
        phases = [np.zeros((len(phase_words), N), dtype=np.int64)]
        phases += [np.array([bits((word >> (N*i)) & ONE, N) for word in phase_words], dtype=np.int64)
                   for i in range(len(matrices)-1)]
        for degree in (1, 2, 3):
            for inds in combinations(range(len(matrices)), degree):
                s = self.identity.copy()
                t = np.zeros_like(phases[0])
                for i in inds:
                    updated = (t+phases[i] @ s.T) % 2
                    updated[0] ^= self.correction(matrices[i], s)
                    s = s @ matrices[i]
                    t = updated
                yield sum(1 << i for i in inds), s, t


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    parser = argparse.ArgumentParser()
    parser.add_argument('--class-index', type=int, required=True)
    parser.add_argument('--stop-at-xor-contradiction', action='store_true')
    parser.add_argument('--limit', type=int)
    args = parser.parse_args()
    source = json.loads((ROOT/'results/round9_d9_full_images.json').read_text())
    rec = next(r for r in source['records'] if r['class_index'] == args.class_index and r['section_index'] == 0)
    mixed_path = ROOT/'results'/f'round10_d9_mixed_{args.class_index}_0.json'
    mixed = json.loads(mixed_path.read_text())
    assert not mixed['toral_pair_polar_obstructions']
    assert all(coef == rhs == 0 for coef, rhs in mixed['mixed_equations']), 'section changes would affect anomalies'
    engine = PolynomialEngine()
    quotient = list(map(int, mixed['phase_quotient_basis']))
    records = []
    pivots = {}
    contradiction = None
    started = time.monotonic()
    for word, s, phases in engine.words(rec, quotient):
        polynomial, model = engine.polynomial(s, phases)
        saved = dict(image_word=word, polynomial=str(polynomial), constant=polynomial & 1,
                     phase_particular=pack(phases[0]), phase_variations=[pack(x) for x in phases[1:]])
        records.append(saved)
        row = polynomial
        trace = 1 << (len(records)-1)
        while row > 1:
            pivot = row.bit_length()-1
            if pivot not in pivots:
                pivots[pivot] = (row, trace)
                break
            other, old_trace = pivots[pivot]
            row ^= other
            trace ^= old_trace
        if row == 1:
            contradiction = [i for i in range(len(records)) if trace >> i & 1]
            print('XOR CONTRADICTION', args.class_index, 'after', len(records), 'words',
                  'certificate length', len(contradiction), flush=True)
            if args.stop_at_xor_contradiction:
                break
        if len(records) % 20 == 0:
            print(args.class_index, 'words', len(records), 'polynomial rank', len(pivots),
                  'seconds', round(time.monotonic()-started, 1), 'MiB', round(peak_bytes()/2**20, 1), flush=True)
        assert peak_bytes() < 3*1024**3
        if args.limit and len(records) >= args.limit:
            break
    expected = sum(1 for degree in (1, 2, 3) for _ in combinations(range(rec['lattice_image_rank']), degree))
    output = dict(class_index=args.class_index, section_index=0,
                  status='NO_ANOMALY_FREE_FULL_IMAGE_LIFT' if contradiction is not None else 'PHASE_POLYNOMIAL_SYSTEM',
                  phase_quotient_dimension=len(quotient), full_cubic_image_word_count=expected,
                  image_words_evaluated=len(records), all_cubic_coefficients_covered=len(records) == expected,
                  polynomial_encoding='bit 0 constant; bits 1..d linear; remaining bits lexicographic pairs',
                  records=records, xor_contradiction_record_indices=contradiction,
                  maximum_resident_set_bytes=peak_bytes(), elapsed_seconds=time.monotonic()-started,
                  source_sha256={str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in [mixed_path, ROOT/'results/round9_d9_full_images.json', ROOT/'results/round6_bw40_d9.json']})
    outpath = ROOT/'results'/f'round10_d9_anomaly_{args.class_index}_0.json'
    outpath.write_text(json.dumps(output, indent=2)+'\n')
    print(output['status'], args.class_index, len(records), flush=True)


if __name__ == '__main__':
    main()
