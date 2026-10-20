"""Complete modulo-eight phases and exact cyclic anomaly equations.

Anomaly values factor through the binary quotient of the homogeneous
solution group: doubling a phase variation leaves every fixed character
unchanged. No binary normalization of the image is assumed.
"""
from itertools import combinations
from math import lcm
from pathlib import Path
import hashlib
import json
import os
import time

import numpy as np
import sympy as sp
from sympy.matrices.normalforms import hermite_normal_form
from pysat.solvers import Glucose4

from algebra import bits, echelon, nullspace, pack, rank, reduce
from round10_d9_mixed import Engine, ROOT, peak_bytes
from round10_d9_sat import encode


def system(e, rec):
    ms = [e.matrix(g) for g in rec['generators']]; n = 40*len(ms)
    v = np.array([bits(x, 40) for x in rec['fixed_basis']], dtype=np.int64)
    blocks = []; origins = []
    for i, s in enumerate(ms):
        block = np.zeros((40, n+1), dtype=np.int16)
        block[:, 40*i:40*(i+1)] = e.identity+s; block[:, -1] = 4*e.correction(s, s)
        blocks.append(block); origins.extend(['square', i, k] for k in range(40))
        for j, t in enumerate(ms[:i]):
            block = np.zeros((40, n+1), dtype=np.int16)
            block[:, 40*i:40*(i+1)] = t-e.identity
            block[:, 40*j:40*(j+1)] = e.identity-s
            block[:, -1] = 4*(e.correction(s, t)^e.correction(t, s))
            blocks.append(block); origins.extend(['commutator', i, j, k] for k in range(40))
    assert not np.any((v @ e.gram @ v.T) % 2) and not np.any(np.diag(v @ e.gram @ v.T) % 4)
    for degree in (1, 2):
        for inds in combinations(range(len(ms)), degree):
            i = inds[0]; phase = np.zeros((40, n), dtype=np.int64)
            phase[:, 40*i:40*(i+1)] = e.identity
            constant = np.zeros(40, dtype=np.int64); s = ms[i]
            if degree == 2:
                j = inds[1]; phase[:, 40*j:40*(j+1)] = s
                constant = 4*e.correction(ms[j], s); s = s @ ms[j]
            numerator = v @ (e.identity+s); assert not np.any(numerator % 2)
            w = numerator//2; gram = w @ e.gram @ w.T; assert not np.any(gram % 2)
            block = np.zeros((len(v), n+1), dtype=np.int64)
            block[:, :-1] = w @ phase
            block[:, -1] = 4*(np.diag(gram)//2+e.correction(s, w))-w @ constant
            blocks.append(block); origins.extend(['mixed', list(inds), k] for k in range(len(v)))
    return np.concatenate(blocks) % 8, origins, ms


def solve8(matrix):
    a = matrix.copy().astype(np.int16); m, nc = a.shape; n = nc-1
    v = np.eye(n, dtype=np.int16); diagonal = []; pivot = 0
    while pivot < min(m, n):
        chosen = None
        for divisor in (1, 2, 4):
            good = np.argwhere((a[pivot:, pivot:n] % (2*divisor)) == divisor)
            if len(good):
                chosen = (pivot+int(good[0, 0]), pivot+int(good[0, 1])); break
        if chosen is None:
            break
        i, j = chosen
        if i != pivot:
            a[[i, pivot]] = a[[pivot, i]]
        if j != pivot:
            a[:, [j, pivot]] = a[:, [pivot, j]]; v[:, [j, pivot]] = v[:, [pivot, j]]
        inverse = pow(int(a[pivot, pivot])//divisor, -1, 8)
        a[pivot] = (a[pivot]*inverse) % 8
        assert a[pivot, pivot] == divisor
        below = np.flatnonzero(a[pivot+1:, pivot])+pivot+1
        if len(below):
            factors = a[below, pivot]//divisor
            a[below] = (a[below]-factors[:, None]*a[pivot]) % 8
        columns = np.flatnonzero(a[pivot, pivot+1:n])+pivot+1
        if len(columns):
            factors = a[pivot, columns]//divisor
            a[:, columns] = (a[:, columns]-a[:, pivot, None]*factors) % 8
            v[:, columns] = (v[:, columns]-v[:, pivot, None]*factors) % 8
        diagonal.append(divisor); pivot += 1
    assert not np.any(a[pivot:, :n]) and not np.any(a[pivot:, -1])
    parameters = np.zeros(n, dtype=np.int64)
    for i, d in enumerate(diagonal):
        assert int(a[i, -1]) % d == 0
        parameters[i] = int(a[i, -1])//d
    particular = np.asarray(v, dtype=np.int64) @ parameters % 8
    generators = []; orders = []; columns = []
    for j in range(n):
        d = diagonal[j] if j < len(diagonal) else 8
        if d > 1:
            generators.append((np.asarray(v[:, j], dtype=np.int64)*(8//d) % 8).tolist())
            orders.append(d); columns.append(j)
    h = np.array(generators, dtype=np.int64)
    assert not np.any((matrix[:, :-1] @ particular-matrix[:, -1]) % 8)
    assert not np.any(matrix[:, :-1] @ h.T % 8)
    assert rank([pack(row) for row in v]) == n
    return dict(particular=particular.tolist(), homogeneous_generators=generators, generator_orders=orders,
                generator_columns=columns, column_transform=v.tolist(), diagonal=diagonal,
                homogeneous_group_log2_order=sum(d.bit_length()-1 for d in orders))


def inverse8(matrix):
    n = len(matrix)
    aug = np.concatenate([np.asarray(matrix, dtype=np.int16), np.eye(n, dtype=np.int16)], axis=1)
    for j in range(n):
        i = j+int(np.flatnonzero(aug[j:, j] & 1)[0])
        if i != j:
            aug[[i, j]] = aug[[j, i]]
        aug[j] = aug[j]*pow(int(aug[j, j]), -1, 8) % 8
        rows = np.flatnonzero(aug[:, j]); rows = rows[rows != j]
        aug[rows] = (aug[rows]-aug[rows, j, None]*aug[j]) % 8
    assert np.array_equal(aug[:, :n], np.eye(n))
    return np.asarray(aug[:, n:], dtype=np.int64)


def main():
    assert Path(os.environ.get('CONDA_PREFIX', '')).name == 'instrMCPdev'
    source_name = 'results/round12_d9_parent58_extensions.json'
    rec = json.loads((ROOT/source_name).read_text())['records'][164]
    assert rec['status'] == 'EIGHTH_LIFT_SURVIVOR' and len(rec['fixed_basis']) == 7
    e = Engine(); matrix, origins, ms = system(e, rec); started = time.monotonic()
    solution = solve8(matrix); q = len(solution['homogeneous_generators'])
    print('module generators', q, 'log order', solution['homogeneous_group_log2_order'], flush=True)
    inv = inverse8(solution['column_transform'])
    vv = np.array([bits(x, 40) for x in rec['fixed_basis']], dtype=np.int64)
    characters = 4*(vv @ e.gram % 2)
    translations = []
    for i in range(19):
        for char in characters:
            vector = np.zeros(760, dtype=np.int64); vector[40*i:40*(i+1)] = char
            coordinates = inv @ vector % 8
            indices = solution['generator_columns']; orders = solution['generator_orders']
            assert not any(coordinates[j] for j in range(760) if j not in indices)
            coefficients = []
            for j, order in zip(indices, orders):
                step = 8//order; assert coordinates[j] % step == 0
                coefficients.append(int(coordinates[j])//step)
            translations.append(pack(coefficients))
    translations = echelon(translations)
    solution['toral_translation_parameter_basis'] = [str(x) for x in translations]
    print('type-radical translation dimension', len(translations), flush=True)
    all_phases = np.array([solution['particular']]+solution['homogeneous_generators'], dtype=np.int64).reshape(q+1, 19, 40)
    models = []; character_rows = []; equations = []; selected = []; proof = None; model = None
    def polynomial(saved, pivots):
        denominator = saved['denominator']; inv = np.array(saved['inverse'], dtype=np.int64)
        chars = np.array(saved['characters'], dtype=np.int64)
        c = chars[0]; changes = chars[1+np.array(pivots, dtype=np.int64)]
        const = (40-len(c))*denominator+2*int(c @ inv @ c)
        assert const % (4*denominator) == 0
        result = (const//(4*denominator)) % 2
        quadratic = changes @ inv @ changes.T
        lin = 2*(changes @ inv @ c)+np.diag(quadratic)
        assert not np.any(lin % (2*denominator)) and not np.any(quadratic % denominator)
        for i, x in enumerate(lin//(2*denominator) % 2):
            result |= int(x) << (i+1)
        for k, (i, j) in enumerate(combinations(range(len(pivots)), 2), 1+len(pivots)):
            result |= int(quadratic[i, j]//denominator % 2) << k
        return int(result)
    expected = sum(1 for d in (1, 2, 3) for _ in combinations(range(19), d))
    for degree in (1, 2, 3):
        for inds in combinations(range(19), degree):
            s = e.identity.copy(); phases = np.zeros((q+1, 40), dtype=np.int64)
            for i in inds:
                phases += all_phases[:, i, :] @ s.T
                phases[0] += 4*e.correction(ms[i], s)
                phases %= 8; s = s @ ms[i]
            projection = hermite_normal_form(sp.Matrix(s+e.identity).T).T/2
            if projection.rows:
                pg = projection*sp.Matrix(e.gram)*projection.T
                u = pg.inv()*projection; assert all(x.q == 1 for x in u)
                u = hermite_normal_form(sp.Matrix(u.rows, u.cols, [int(x) for x in u]).T).T
                inv = (u*sp.Matrix(e.gram)*u.T).inv(); den = lcm(*[int(x.q) for x in inv])
                inverse = np.array((den*inv).tolist(), dtype=np.int64)
                ui = np.array(u.tolist(), dtype=np.int64)
                numerators = phases @ ui.T; numerators[0] += 4*e.correction(s, ui)
                assert not np.any(numerators % 4)
                chars = numerators//4
            else:
                den = 1; inverse = np.zeros((0, 0), dtype=np.int64); ui = np.zeros((0, 40), dtype=np.int64)
                chars = np.zeros((q+1, 0), dtype=np.int64)
            word = sum(1 << i for i in inds)
            models.append(dict(image_word=word, fixed_basis=ui.tolist(), denominator=den,
                               inverse=inverse.tolist(), characters=chars.tolist()))
            character_rows = echelon(character_rows+[pack(row) for row in chars[1:].T])
            if len(models) % 40 and len(models) != expected:
                continue
            discarded = echelon(translations+nullspace(character_rows, q)); pivots = []
            for j in range(q):
                if reduce(1 << j, discarded):
                    pivots.append(j); discarded = echelon(discarded+[1 << j])
            assert len(discarded) == q
            polynomials = [polynomial(saved, pivots) for saved in models]
            independent = []; selected = []
            for i, p in enumerate(polynomials):
                if reduce(p, independent):
                    independent = echelon(independent+[p]); selected.append(i)
            variables, clauses = encode(len(pivots), [polynomials[i] for i in selected])
            with Glucose4(bootstrap_with=clauses, with_proof=True) as solver:
                satisfiable = solver.solve(); proof = None if satisfiable else solver.get_proof()
                model = solver.get_model() if satisfiable else None
            print('words', len(models), 'character dimension', len(pivots), 'equations', len(selected),
                  'SAT', satisfiable, 'seconds', round(time.monotonic()-started, 1), flush=True)
            if not satisfiable:
                break
        if proof is not None:
            break
    prefix = ROOT/'results/round12_d9_general_phase'
    cnf = prefix.with_suffix('.cnf')
    cnf.write_text(f'p cnf {variables} {len(clauses)}\n'+''.join(' '.join(map(str, c))+' 0\n' for c in clauses))
    if proof is not None:
        if not proof or proof[-1].strip() != '0':
            proof.append('0')
        prefix.with_suffix('.rup').write_text('\n'.join(proof)+'\n')
    out = dict(status='UNSAT_PENDING_INDEPENDENT_REPLAY' if proof is not None else 'SAT_REQUIRES_ALL_INVOLUTIONS',
               extension_index=164, solution=solution, selected_phase_generator_indices=pivots,
               models=[models[i] for i in selected], polynomials=[str(polynomials[i]) for i in selected],
               image_words_evaluated=len(models), all_cubic_coefficients_covered=len(models) == expected,
               proof_lines=len(proof) if proof is not None else None, maximum_resident_set_bytes=peak_bytes(),
               phase_point=sum(1 << (i-1) for i in model if 0 < i <= len(pivots)) if model else None,
               source_sha256={n: hashlib.sha256((ROOT/n).read_bytes()).hexdigest()
                              for n in [source_name, 'results/round6_bw40_d9.json', str(cnf.relative_to(ROOT))]+
                              ([str(prefix.with_suffix('.rup').relative_to(ROOT))] if proof is not None else [])})
    prefix.with_suffix('.json').write_text(json.dumps(out, indent=2)+'\n')
    print(out['status'], flush=True)


if __name__ == '__main__':
    main()
