"""Claim-scoped toric modular and AKLT string-order controls.

The toric code is the same known bosonic order in seven explicit encodings,
not seven inferred phases or a general modular-data extractor. Fermion logical
qubits use even pairs. S/T have supplied microscopic representatives and a
declared charge/flux basis. No fitted phase, repaired matrix or inferred vacuum
enters the comparison. QuSpin is optional and never a production dependency.
"""

import argparse
from copy import deepcopy
from functools import partial
from itertools import product
import json
import hashlib
from pathlib import Path
import time
import traceback
import warnings
from types import SimpleNamespace

import numpy as np
import scipy
import quspin
from scipy.sparse import coo_matrix, eye
from scipy.sparse.linalg import lobpcg
from quspin.operators import hamiltonian
from threadpoolctl import threadpool_limits

from autotqft.lattice.expressions import load
from autotqft.lattice.operators import standard_local_space
from autotqft.realization import dense_reference as dense, low_energy, matrix_free, observables
from autotqft.realization.ed_qualification import assess_eigenpairs
from autotqft.realization.quspin_local_spaces import (
    FAMILIES, basis_for, basis_coordinates, primitive, document, external, term)
from autotqft.realization.quspin_qualification import scalar, check, error, qualify_isolated

ROOT = Path(__file__).resolve().parents[3]
MEMORY = 4*2**30


def event(phase, **values):
    print(json.dumps({'phase': phase, **values}), flush=True)


def solver_progress():
    last_action = time.monotonic()

    def observe(record):
        nonlocal last_action
        phase = record.get('phase', '')
        if phase in ('eigensolve_start', 'eigensolve_return', 'eigensolve_failure', 'solver_fallback',
                     'native_solver_progress', 'window_expand'):
            event(phase, **{k: v for k, v in record.items() if k != 'phase'})
        elif phase == 'matrix_free_action_return' and time.monotonic()-last_action >= 10:
            last_action = time.monotonic()
            event(phase, **{k: record[k] for k in ('call', 'columns', 'elapsed_seconds', 'action_threads') if k in record})

    return observe


def quspin_partial(matrix, basis, out, seed):
    """Independent QuSpin Hamiltonian with retained scalar and block solves.

    Initialization can force vectors into range(H), erasing an exact nullspace.
    H-(||H||_infinity+1)I is negative definite for this Hermitian input. No
    factorization or shift-invert is used; physical eigenvalues are restored,
    and physical residuals are checked separately. This does not certify
    multiplicities. A standard SciPy block solve supplies the compared frame;
    both original frames survive. Analytic ground spaces remain an independent
    check, and small cases have a complete QuSpin dense comparison.
    """
    shift = float(np.max(np.asarray(abs(matrix).sum(axis=1))))+1.
    transformed = hamiltonian([matrix-shift*eye(matrix.shape[0], dtype=np.float64)], [], basis=basis, dtype=np.float64)
    event('reference_start', method='QuSpin_ARPACK_shifted', dimension=matrix.shape[0])
    raw, states = transformed.eigsh(k=12, which='SA', ncv=64, tol=1e-12, maxiter=4000,
                                   v0=np.random.default_rng(seed).normal(size=matrix.shape[0]))
    order = np.argsort(raw); raw, states = raw[order], states[:, order]
    np.savez(out/'quspin-native.npz', shifted_energies=raw, states=states, energy_origin_shift=np.array(shift))
    residuals = np.linalg.norm(matrix @ states-states*(raw+shift), axis=0)
    checks = {}
    check(checks, 'physical_residual', residuals, np.zeros(len(raw)), 2e-7)
    check(checks, 'gram', states.conj().T @ states, np.eye(len(raw)), 2e-8)
    (out/'quspin-native.json').write_text(json.dumps({'shift': shift, 'checks': checks,
        'method': 'QuSpin.eigsh, ARPACK Hermitian, ordinary energy-origin shift; no shift-invert'}, indent=2)+'\n')
    event('reference_return', method='QuSpin_ARPACK_shifted', returned=len(raw))
    native = hamiltonian([matrix], [], basis=basis, dtype=np.float64)
    vectors = np.random.default_rng(seed+1).normal(size=(matrix.shape[0], 24))
    attempts, block_checks = [], {}
    try:
        # A standard native continuation can recover from finite-precision
        # stagnation. It is bounded, retains both frames, and is not credited
        # as an independent start or a multiplicity certificate.
        for attempt in range(2):
            event('reference_start', method='QuSpin_SciPy_LOBPCG', dimension=matrix.shape[0], block_count=24, attempt=attempt)
            started = time.monotonic()
            with warnings.catch_warnings(record=True) as notices:
                warnings.simplefilter('always')
                values, vectors, history = lobpcg(native.aslinearoperator(), vectors,
                    largest=False, tol=1e-10, maxiter=600, retResidualNormsHistory=True)
            filename = 'quspin-block.npz' if attempt == 0 else 'quspin-block-continuation.npz'
            np.savez(out/filename, energies=values, states=vectors, residual_history=np.asarray(history))
            residuals = np.linalg.norm(matrix @ vectors[:, :12]-vectors[:, :12]*values[:12], axis=0)
            attempts.append({'frame': filename, 'iterations': len(history)-2,
                'elapsed_seconds': time.monotonic()-started, 'physical_residuals': residuals.tolist(),
                'warnings': [str(n.message) for n in notices]})
            event('reference_native_return', method='QuSpin_SciPy_LOBPCG', attempt=attempt,
                  maximum_compared_residual=float(np.max(residuals)))
            if np.max(residuals) <= 1e-9:
                break
        check(block_checks, 'physical_residual', residuals, np.zeros(12), 2e-7)
        check(block_checks, 'gram', vectors[:, :12].conj().T @ vectors[:, :12], np.eye(12), 2e-8)
        scalar_difference = float(np.max(abs(raw+shift-values[:12])))
        if matrix.shape[0] <= 729:
            dense_values, dense_vectors = native.eigh()
            np.savez(out/'quspin-complete.npz', energies=dense_values, states=dense_vectors)
            comparison = dict(requested_count=12, energy_tolerance=2e-7,
                              subspace_tolerance=2e-7, cluster_tolerance=1e-8)
            scalar_check = assess_eigenpairs(raw+shift, states, dense_values, dense_vectors, **comparison)
            block_check = assess_eigenpairs(values[:12], vectors[:, :12], dense_values, dense_vectors, **comparison)
            (out/'quspin-lowest-k.json').write_text(json.dumps({
                'arpack': scalar_check, 'lobpcg': block_check,
                'scope': 'complete-reference check of every requested energy and resolved eigenspace'}, indent=2)+'\n')
            block_checks['complete_eigenpair_comparison'] = block_check
            if block_check['status'] != 'passed':
                raise AssertionError('The block reference failed the complete lowest-k comparison')
            check(block_checks, 'complete_low_energies', values[:12], dense_values[:12], 2e-7)
        block_checks.update(arpack_first12_max_difference=scalar_difference,
                            arpack_first12_agrees=scalar_difference <= 2e-7)
    finally:
        (out/'quspin-block.json').write_text(json.dumps({'checks': block_checks,
            'method': 'SciPy.lobpcg on independently constructed QuSpin Hamiltonian',
            'block_count': 24, 'compared_count': 12, 'attempts': attempts}, indent=2)+'\n')
    event('reference_return', method='QuSpin_SciPy_LOBPCG', returned=len(values),
          arpack_first12_agrees=scalar_difference <= 2e-7)
    return values[:12], vectors[:, :12]


def edge(x, y, orientation, length=2):
    return 2*((x % length)+length*(y % length))+orientation


def toric_supports(length):
    stars, faces = [], []
    for y in range(length):
        for x in range(length):
            stars.append([edge(x, y, 0, length), edge(x-1, y, 0, length),
                          edge(x, y, 1, length), edge(x, y-1, 1, length)])
            faces.append([edge(x, y, 0, length), edge(x+1, y, 1, length),
                          edge(x, y+1, 0, length), edge(x, y, 1, length)])
    return stars, faces


def fermion_logical_word(name, site):
    a, b = 2*site, 2*site+1
    return {'X': [(1, [('ad', a), ('ad', b)]), (1, [('a', b), ('a', a)])],
            'Z': [(1, [('I', a)]), (-1, [('n', a)]), (-1, [('n', b)])],
            'K': [(1, [('n', a)]), (1, [('n', b)]), (-2, [('n', a), ('n', b)])]}[name]


def encoded_document(family, length=2, axes=(1, 0)):
    """Local isometric embeddings; positive penalties retain every other state."""
    doc = load(ROOT/'harness/contracts/examples/lattice-v2/edge-qubits.json')
    doc.pop('source_map', None)
    doc['id'] = 'encoded_toric_control'
    doc['instance']['shape'] = [length, length]
    doc['reference_order'] = {'axes': list(axes), 'basis': ['h', 'v']}
    definition = standard_local_space(family, **({'cutoff': 2} if family == 'boson' else {}))
    d = len(definition['basis']['states'])
    definition['operators']['I'] = {'matrix': np.eye(d, dtype=int).tolist()}
    doc['local_spaces']['Q'] = definition
    if family != 'spinless_fermion':
        low = (0, 3) if family == 'spinful_fermion' else (0, 1)
        x, z, k = np.zeros((d, d), dtype=int), np.zeros((d, d), dtype=int), np.eye(d, dtype=int)
        x[low[0], low[1]] = x[low[1], low[0]] = 1
        z[low[0], low[0]], z[low[1], low[1]] = 1, -1
        k[low[0], low[0]] = k[low[1], low[1]] = 0
        definition['operators'].update({name: {'matrix': m.tolist()} for name, m in [('X', x), ('Z', z), ('K', k)]})
        doc['terms'] = doc['terms'][:2]+[{'id': 'penalty', 'domain': 'edges', 'coefficient': 4,
                                        'operators': [['Q', 'K', 'site']]}]
    else:
        low = (0, 1)
        # Two adjacent spinless modes per edge: |0_L>=|00>, |1_L>=c†0 c†1|0>.
        # Both are even. Expanded ordered products keep the original grading.
        doc['lattice']['basis'] = [{'id': name+str(a), 'position': position}
            for name, position in [('h', [{'rational': [1, 2]}, 0]), ('v', [0, {'rational': [1, 2]}])]
            for a in range(2)]
        names = [b['id'] for b in doc['lattice']['basis']]
        doc['assignment'] = {b: 'Q' for b in names}
        doc['reference_order']['basis'] = names
        doc['domains'], doc['terms'] = {}, []

        def add(coefficient, word):
            number = len(doc['terms']); dom = f'd{number}'; slots = [f'm{i}' for i in range(len(word))]
            members = {}
            for slot, (_, mode) in zip(slots, word):
                e, component = divmod(mode, 2); cell, direction = divmod(e, 2)
                members[slot] = {'cell': [cell % length, cell//length], 'basis': ('h', 'v')[direction]+str(component)}
            doc['domains'][dom] = {'members': slots, 'records': [{'id': 'r', 'members': members}]}
            doc['terms'].append({'id': f't{number}', 'domain': dom, 'coefficient': coefficient,
                                'operators': [['Q', op, slot] for slot, (op, _) in zip(slots, word)]})
        stars, faces = toric_supports(length)
        for name, supports in [('X', stars), ('Z', faces), ('K', [[i] for i in range(2*length*length)])]:
            for support in supports:
                for parts in product(*(fermion_logical_word(name, i) for i in support)):
                    add((4 if name == 'K' else -1)*int(np.prod([p[0] for p in parts])),
                        [op for p in parts for op in p[1]])
    return doc, low


def native_encoded(family, length):
    count = 2*length*length
    b = basis_for(family, 2*count if family == 'spinless_fermion' else count)
    identity = eye(b.Ns, dtype=np.float64, format='csr')
    xs, zs, penalties = [], [], []
    for site in range(count):
        if family in ('spinless_fermion', 'spinful_fermion'):
            if family == 'spinful_fermion':
                u, d = primitive(b, family, 'u', site), primitive(b, family, 'd', site)
            else:
                u, d = primitive(b, family, 'a', 2*site), primitive(b, family, 'a', 2*site+1)
            nu, nd = u.T @ u, d.T @ d
            x, z, k = u.T @ d.T+d @ u, identity-nu-nd, nu+nd-2*nu @ nd
        else:
            spin = family.startswith('spin_')
            dim = {'spin_half': 2, 'spin_one': 3, 'spin_three_half': 4,
                   'hardcore_boson': 2, 'boson': 3}[family]
            labels = [(dim-1)/2-i for i in range(dim)] if spin else list(range(dim))
            number = primitive(b, family, 'z' if spin else 'n', site)
            projectors = []
            for i in (0, 1):
                p = identity
                for j in range(dim):
                    if i != j: p = p @ (number-labels[j]*identity)/(labels[i]-labels[j])
                projectors.append(p)
            q = sum(projectors)
            ladder = primitive(b, family, 'plus' if spin else 'ad', site)
            x = q @ (ladder+ladder.T) @ q/(np.sqrt(dim-1) if spin else 1.)
            z, k = projectors[0]-projectors[1], identity-q
        xs.append(x.tocsr()); zs.append(z.tocsr()); penalties.append(k.tocsr())
    stars, faces = toric_supports(length)
    h = 4*sum(penalties)
    for operators, supports in [(xs, stars), (zs, faces)]:
        for support in supports:
            value = identity
            for i in support: value = value @ operators[i]
            h -= value
    h.eliminate_zeros()
    return b, h, xs, zs, penalties


def logical_permutation(length, kind):
    """Pull back Z2 link fields along a rotation or the shear (x,y)->(x+y,y).

    S: h'(x,y)=v(-y,x), v'(x,y)=h(-y-1,x).
    T: h'(x,y)=h(x+y,y), v'(x,y)=h(x+y,y)+v(x+y+1,y) mod 2.
    T sends (a,b) holonomies to (a,a+b). It permutes plaquette boundaries
    and vertex gauge transformations, so preserves the toric Hamiltonian.
    """
    count = 2*length*length
    sources = []
    for y in range(length):
        for x in range(length):
            sources += ([edge(-y, x, 1, length), edge(-y-1, x, 0, length)] if kind == 'S' else
                        [edge(x+y, y, 0, length), edge(x+y+1, y, 1, length)])
    bits = (np.arange(2**count)[:, None] >> np.arange(count-1, -1, -1)) & 1
    transformed = bits[:, sources].copy()
    if kind == 'T':
        transformed[:, 1::2] ^= transformed[:, 0::2]
    destinations = transformed @ (2**np.arange(count-1, -1, -1))
    if len(set(destinations)) != 2**count:
        raise AssertionError('Microscopic modular action is not a permutation')
    return destinations, sources


def circuit_action(states, sources, kind, xs, zs, penalties):
    """Independent QuSpin logical SWAP/CNOT circuit; identity on unused levels."""
    identity = eye(states.shape[0], dtype=np.float64, format='csr')
    current = list(range(len(xs))); value = states.copy()
    for target in range(len(xs)):
        source = current.index(sources[target])
        if source == target: continue
        qi, qj = identity-penalties[target], identity-penalties[source]
        # Y_i Y_j = -(Z_i X_i)(Z_j X_j), keeping an entirely real action.
        swap = identity + (xs[target] @ xs[source] - zs[target] @ xs[target] @ zs[source] @ xs[source]
                           + zs[target] @ zs[source] - qi @ qj)/2
        value = swap @ value
        current[target], current[source] = current[source], current[target]
    if kind == 'T':
        for c in range(0, len(xs), 2):
            t = c+1
            gate = identity + (identity-penalties[c]-zs[c]) @ (xs[t]-(identity-penalties[t]))/2
            value = gate @ value
    return value


def qualify_toric(family, out, *, length=2, axes=(1, 0)):
    doc, low = encoded_document(family, length, axes)
    (out/'input.json').write_text(json.dumps(doc, indent=2)+'\n')
    event('compile_start', family=family, length=length)
    h = matrix_free.compile_hamiltonian(doc, memory_bytes=MEMORY)
    model, count = h.model, 2*length*length
    # Independent enumeration of the geometry and internal component ordering.
    cells = []
    for ab in product(range(length), repeat=2):
        cell = [0, 0]
        for a, c in zip(axes, ab): cell[a] = c
        cells.append(tuple(cell))
    names = ['h0', 'h1', 'v0', 'v1'] if family == 'spinless_fermion' else ['h', 'v']
    expected = tuple((cell, name) for cell in cells for name in names)
    if model.geometry.factors != expected: raise AssertionError('Encoded geometry order differs')
    order = [((2*edge(*cell, 0 if name[0] == 'h' else 1, length)+int(name[1]))
              if family == 'spinless_fermion' else edge(*cell, 0 if name == 'h' else 1, length))
             for cell, name in expected]
    rows, phases = basis_coordinates(family, tuple(order))
    dimension = model.dimension
    event('compile_return', dimension=dimension, tensor_terms=len(h.terms))
    event('quspin_construct_start', family=family)
    basis, hq, xs, zs, penalties = native_encoded(family, length)
    qs = hamiltonian([hq], [], basis=basis, dtype=np.float64)
    event('quspin_construct_return', dimension=dimension, nonzeros=int(hq.nnz))
    def native(v):
        result = np.empty_like(v); result[rows] = phases[:, None]*v; return result
    def ours(v): return phases[:, None]*v[rows]
    event('solve_start', package='autoTQFT', dimension=dimension)
    if dimension <= 256:
        result = dense.solve(doc, max_dimension=256, tolerance=1e-9)
    else:
        result = low_energy.solve_iterative(doc, initial_count=2, minimum_count=6, max_count=12,
            memory_bytes=MEMORY, tolerance=1e-9, max_iterations=240, independent_starts=2,
            subspace_tolerance=1e-6, solver='default', seed=9121, observer=solver_progress())
        (out/'solver.json').write_text(json.dumps(result.summary(), indent=2)+'\n')
    np.savez(out/'states.npz', energies=result.energies, states=result.states)
    event('solve_return', package='autoTQFT', returned=len(result.energies))
    event('solve_start', package='QuSpin', dimension=dimension)
    if dimension <= 256:
        eq, vq = qs.eigh()
    else:
        eq, vq = quspin_partial(hq, basis, out, 9122)
    np.savez(out/'quspin-states.npz', energies=eq, states=vq, native_rows=rows, native_phases=phases)
    event('solve_return', package='QuSpin', returned=len(eq))
    metrics, arrays = {}, {}
    try:
        check(metrics, 'ground_count_ours', np.count_nonzero(result.energies-result.energies[0] < 1e-7), 4, 0)
        check(metrics, 'ground_count_quspin', np.count_nonzero(eq-eq[0] < 1e-7), 4, 0)
        check(metrics, 'ground_energy', result.energies[:4], np.full(4, -2*length*length), 2e-8)
        check(metrics, 'first_exterior_gap', result.energies[4]-result.energies[0], 4., 2e-7)
        check(metrics, 'energies', result.energies[:min(len(eq), len(result.energies))], eq[:min(len(eq), len(result.energies))], 2e-7)
        g, gq = result.states[:, :4], vq[:, :4]
        check(metrics, 'ground_subspace', np.linalg.svd(native(g).conj().T @ gq, compute_uv=False), np.ones(4), 2e-8)
        rng = np.random.default_rng(9123)
        probes = rng.normal(size=(dimension, 3))+1j*rng.normal(size=(dimension, 3))
        probes /= np.linalg.norm(probes, axis=0)
        check(metrics, 'full_space_action', h @ probes, ours(hq @ native(probes)), 2e-11)
        check(metrics, 'ground_residual', np.linalg.norm(h @ g+2*length*length*g, axis=0), np.zeros(4), 2e-7)
        # Isometry of all logical configurations, specified before using states.
        bits = (np.arange(2**count)[:, None] >> np.arange(count-1, -1, -1)) & 1
        digits = bits[:, [i//2 for i in order]] if family == 'spinless_fermion' else np.asarray(low)[bits[:, order]]
        d = model.spaces['Q'].dimension
        encoded = digits @ (d**np.arange(len(order)-1, -1, -1))
        encoded_native, encoded_phases = rows[encoded], phases[encoded]
        remainder = g.copy(); remainder[encoded] = 0
        check(metrics, 'unused_level_leakage', np.linalg.norm(remainder), 0., 2e-7)
        stars, faces = toric_supports(length)
        flat = np.all(np.array([np.sum(bits[:, face], axis=1) % 2 == 0 for face in faces]), axis=0)
        paths = {'Zx': [edge(x, 0, 0, length) for x in range(length)],
                 'Zy': [edge(0, y, 1, length) for y in range(length)],
                 'Xx': [edge(x, 0, 1, length) for x in range(length)],
                 'Xy': [edge(0, y, 0, length) for y in range(length)]}
        holonomies = [np.sum(bits[:, paths[p]], axis=1) % 2 for p in ('Zx', 'Zy')]
        def mes(frame, indices, signs):
            columns = []
            for a in range(2):
                hol = []
                for b in range(2):
                    seed = np.flatnonzero(flat & (holonomies[0] == a) & (holonomies[1] == b))[0]
                    phi = frame @ (frame[indices[seed]].conj()*signs[seed])
                    phi /= np.linalg.norm(phi)
                    hol.append(phi)
                for k in range(2): columns.append((hol[0]+(-1)**k*hol[1])/np.sqrt(2))
            return np.array(columns).T
        frame, fq = mes(g, encoded, np.ones(len(encoded))), mes(gq, encoded_native, encoded_phases)
        check(metrics, 'fixed_charge_flux_frame', native(frame), fq, 2e-7)
        arrays.update(mes=frame, quspin_mes=fq, encoded_rows=encoded)
        # Full Hilbert-space representatives use identity off the encoded space.
        # The encoded subspace is invariant under H; the extension is explicit.
        matrices = {}
        for kind in ('S', 'T'):
            destinations, sources = logical_permutation(length, kind)
            def geometric(v):
                w = v.copy(); w[encoded[destinations]] = v[encoded]; return w
            def external_action(v):
                inside = np.zeros_like(v); inside[encoded_native] = v[encoded_native]
                moved = circuit_action(inside, sources, kind, xs, zs, penalties)
                w = v.copy(); w[encoded_native] = moved[encoded_native]; return w
            check(metrics, f'{kind}.full_action', geometric(probes), ours(external_action(native(probes))), 2e-11)
            check(metrics, f'{kind}.hamiltonian_commutator', h @ geometric(probes), geometric(h @ probes), 2e-10)
            moved = geometric(frame)
            matrix = frame.conj().T @ moved
            check(metrics, f'{kind}.leakage', np.linalg.norm(moved-frame @ matrix), 0., 2e-7)
            check(metrics, f'{kind}.quspin', matrix, fq.conj().T @ external_action(fq), 2e-7)
            matrices[kind] = matrix; arrays[kind] = matrix
        # Oracles are opened only after raw states, microscopic actions and
        # their independent comparisons have been retained in memory/files.
        expected_s = .5*np.array([[1, 1, 1, 1], [1, 1, -1, -1], [1, -1, 1, -1], [1, -1, -1, 1]], dtype=np.float64)
        expected_t = np.diag([1., 1., 1., -1.])
        check(metrics, 'S.analytic', matrices['S'], expected_s, 2e-7)
        check(metrics, 'T.analytic', matrices['T'], expected_t, 2e-7)
        check(metrics, 'modular_relation', np.linalg.matrix_power(matrices['S'] @ matrices['T'], 3), matrices['S'] @ matrices['S'], 5e-7)
        loops = {}
        measured_frame = SimpleNamespace(model=model, states=g, energies=result.energies[:4], quality={'tolerance': 1e-9})
        native_g = native(g)
        for name, path in paths.items():
            operators = xs if name[0] == 'X' else zs
            value = gq
            for site in reversed(path): value = operators[site] @ value
            projected = gq.conj().T @ value
            check(metrics, f'loop.{name}.leakage', np.linalg.norm(value-gq @ projected), 0., 2e-7)
            loops[name] = projected; arrays['loop_'+name] = projected
            if family == 'spinless_fermion':
                parts = [(int(np.prod([p[0] for p in ps])), [op for p in ps for op in p[1]])
                         for ps in product(*(fermion_logical_word(name[0], i) for i in path))]
            else:
                parts = [(1, [(name[0], i) for i in path])]
            own_loop = np.zeros((4, 4), dtype=np.complex128)
            for coefficient, word in parts:
                operands = [{'factor_index': order.index(site), 'operator': op} for op, site in word]
                measured = observables.product_diagnostics(measured_frame, [4],
                    products=[{'operators': operands}], memory_bytes=MEMORY)
                m = measured['products'][0]['prefixes'][0]['projected_matrix']
                own_loop += coefficient*(np.asarray(m['real'])+1j*np.asarray(m['imaginary']))
            actual = native_g
            for site in reversed(path): actual = operators[site] @ actual
            check(metrics, f'loop.{name}.public_measurement', own_loop, native_g.conj().T @ actual, 2e-7)
        for a, b in [('Zx', 'Xy'), ('Zy', 'Xx')]:
            check(metrics, f'crossing.{a}.{b}', loops[a] @ loops[b]+loops[b] @ loops[a], np.zeros((4, 4)), 2e-7)
        contractible = native_g
        for site in faces[0]: contractible = zs[site] @ contractible
        check(metrics, 'contractible_loop', native_g.conj().T @ contractible, np.eye(4), 2e-7)
        opened = zs[edge(0, 0, 0, length)] @ native_g
        check(metrics, 'open_string_ground_projection', native_g.conj().T @ opened, np.zeros((4, 4)), 2e-7)
        check(metrics, 'open_string_pair_energy', np.diag(opened.conj().T @ hq @ opened),
              np.full(4, -2*length*length+4.), 2e-7)
        local = observables.local_diagnostics(measured_frame, [4], pairs=[])
        check(metrics, 'local_indistinguishability', local['manifolds'][0]['maximum_onsite_scalar_deviation'], 0., 2e-7)
        # Raw solver columns and a fixed physical cylinder cut, including both
        # modes of each encoded fermion edge. No entropy comparison of unrelated
        # degenerate columns from independent diagonalizations.
        region = [i for i, (cell, _) in enumerate(expected) if cell[0] < max(1, length//2)]
        measurement = observables.ordinary_entanglement(measured_frame, [4], regions=[region])
        native_sites = [order[i] for i in region]
        sub = (native_sites, native_sites) if family == 'spinful_fermion' else native_sites
        for i, row in enumerate(measurement['regions'][0]['states']):
            ee = basis.ent_entropy(native(g)[:, i], sub_sys_A=sub, density=False, enforce_pure=True, subsys_ordering=False)
            check(metrics, f'entropy.{i}', row['entropy_nats'], float(ee['Sent_A']), 2e-7)
        (out/'measurements.json').write_text(json.dumps({'entropy': measurement, 'loop_paths': paths,
                                                       'local': local}, indent=2)+'\n')
        return {'family': family, 'length': length, 'dimension': dimension, 'ground_count': 4,
                'gap': float(result.energies[4]-result.energies[0]), 'metrics': metrics,
                'scope': 'same encoded bosonic toric code; supplied rotation/shear, fixed charge-flux basis; no general fermionic modular classification'}
    finally:
        np.savez(out/'measurements.npz', **arrays)
        (out/'comparison.json').write_text(json.dumps(metrics, indent=2)+'\n')


def qualify_aklt(length, periodic, out, *, trivial=False):
    """Compare the Hamiltonian, full ground space, EE and every string length.

    H=sum[Si.Sj+(Si.Sj)^2/3+2/3]=2 sum P(J=2). The finite MPS trace (periodic)
    or four boundary matrix elements (open) supplies a third ground-space
    oracle. Published infinite-chain string order is -4/9 in the convention
    <Sz_i exp(i*pi*sum Sz_k) Sz_j>; finite values are checked against the finite
    MPS, not silently equated to that limit. A large-D product state is the
    trivial control. Neither 1D model has torus modular S/T data.
    """
    terms = []
    bonds = [(i, i+1) for i in range(length-1)] + ([(length-1, 0)] if periodic else [])
    if trivial:
        terms = [term(1, ('z', i), ('z', i)) for i in range(length)]
    else:
        for i, j in bonds:
            for axis in ('x', 'y', 'z'):
                terms.append(term(1, (axis, i), (axis, j)))
                for second in ('x', 'y', 'z'):
                    terms.append(term(1/3, (axis, i), (axis, j), (second, i), (second, j)))
            terms.append(term(2/3, ('I', i)))
    spec = {'family': 'spin_one', 'shape': [length], 'cutoff': 2, 'terms': terms}
    doc = document(spec, [0]); doc['instance']['periodic'] = [periodic]
    doc['local_spaces']['Q']['operators']['I'] = {'matrix': np.eye(3, dtype=int).tolist()}
    (out/'input.json').write_text(json.dumps(doc, indent=2)+'\n')
    action = matrix_free.compile_hamiltonian(doc, memory_bytes=MEMORY)
    b = basis_for('spin_one', length); identity = eye(b.Ns, dtype=np.float64, format='csr')
    qsops = {(axis, i): primitive(b, 'spin_one', axis, i) for axis in ('x', 'y', 'z', 'rz') for i in range(length)}
    if trivial:
        hq = sum(qsops['z', i] @ qsops['z', i] for i in range(length))
    else:
        hq = 0*identity
        for i, j in bonds:
            dot = sum(qsops[axis, i] @ qsops[axis, j] for axis in ('x', 'y', 'z'))
            hq = hq+dot+dot @ dot/3+2*identity/3
    if np.any(hq.data.imag): raise AssertionError('The AKLT Hamiltonian must be represented real')
    hq = hq.real.tocsr(); qs = hamiltonian([hq], [], basis=b, dtype=np.float64)
    event('solve_start', package='autoTQFT', model='trivial' if trivial else 'AKLT', dimension=b.Ns)
    if b.Ns <= 256:
        result = dense.solve(doc, max_dimension=256, tolerance=1e-10)
    else:
        result = low_energy.solve_iterative(doc, initial_count=2, minimum_count=6, max_count=12,
            memory_bytes=MEMORY, tolerance=1e-10, max_iterations=300, independent_starts=2,
            subspace_tolerance=1e-7, solver='default', seed=9221, observer=solver_progress())
        (out/'solver.json').write_text(json.dumps(result.summary(), indent=2)+'\n')
    np.savez(out/'states.npz', energies=result.energies, states=result.states)
    event('solve_return', package='autoTQFT', model='trivial' if trivial else 'AKLT', returned=len(result.energies))
    if b.Ns <= 256:
        eq, vq = qs.eigh()
    else:
        eq, vq = quspin_partial(hq, b, out, 9222)
    np.savez(out/'quspin-states.npz', energies=eq, states=vq)
    # Independent native spin basis labels, rather than an inferred identity.
    rows, signs = basis_coordinates('spin_one', tuple(range(length)))
    def native(states):
        out = np.empty_like(states); out[rows] = signs[:, None]*states; return out
    ground_count = 1 if periodic or trivial else 4
    metrics, arrays, correlations = {}, {}, []
    try:
        check(metrics, 'ground_count', np.count_nonzero(result.energies-result.energies[0] < 1e-8), ground_count, 0)
        check(metrics, 'quspin_ground_count', np.count_nonzero(eq-eq[0] < 1e-8), ground_count, 0)
        check(metrics, 'ground_energy', result.energies[:ground_count], np.zeros(ground_count), 2e-8)
        count = min(len(eq), len(result.energies))
        check(metrics, 'low_energies', result.energies[:count], eq[:count], 2e-7)
        if (out/'quspin-complete.npz').exists():
            with np.load(out/'quspin-complete.npz') as reference:
                comparison = assess_eigenpairs(result.energies, native(result.states),
                    reference['energies'], reference['states'], requested_count=len(result.energies),
                    energy_tolerance=2e-7, subspace_tolerance=2e-7, cluster_tolerance=1e-8)
            (out/'native-lowest-k.json').write_text(json.dumps(comparison, indent=2)+'\n')
            if comparison['status'] != 'passed':
                raise AssertionError('The project solver failed the complete lowest-k comparison')
        ground = result.states[:, :ground_count]
        check(metrics, 'ground_space', np.linalg.svd(native(ground).conj().T @ vq[:, :ground_count], compute_uv=False),
              np.ones(ground_count), 2e-8)
        random = np.random.default_rng(9223).normal(size=(b.Ns, 3))
        check(metrics, 'action', native(action @ random), hq @ native(random), 2e-11)
        if trivial:
            oracle = np.zeros((b.Ns, 1), dtype=np.float64); oracle[(b.Ns-1)//2, 0] = 1
        else:
            tensors = np.array([[[0, np.sqrt(2/3)], [0, 0]],
                                [[-1/np.sqrt(3), 0], [0, 1/np.sqrt(3)]],
                                [[0, 0], [-np.sqrt(2/3), 0]]], dtype=np.float64)
            matrices = np.eye(2, dtype=np.float64)[None]
            for _ in range(length): matrices = np.einsum('aij,sjk->asik', matrices, tensors).reshape(-1, 2, 2)
            raw = np.trace(matrices, axis1=1, axis2=2)[:, None] if periodic else matrices.reshape(-1, 4)
            oracle, _ = np.linalg.qr(raw)
        arrays['analytic_ground_basis'] = oracle
        check(metrics, 'analytic_ground_space', np.linalg.svd(oracle.conj().T @ ground, compute_uv=False), np.ones(ground_count), 2e-8)
        frame = SimpleNamespace(model=action.model, states=ground, energies=result.energies[:ground_count], quality={'tolerance': 1e-10})
        for distance in range(1, length):
            word = [('z', 0), *[('rz', i) for i in range(1, distance)], ('z', distance)]
            probes = [{'operators': [{'factor_index': i, 'operator': op} for op, i in word]},
                      {'operators': [{'factor_index': 0, 'operator': 'z'}, {'factor_index': distance, 'operator': 'z'}]}]
            observed = observables.product_diagnostics(frame, [ground_count], products=probes, memory_bytes=MEMORY)
            joint = identity
            for op, i in word: joint = joint @ qsops[op, i]
            regular = qsops['z', 0] @ qsops['z', distance]
            values = []
            for number, operator in enumerate((joint, regular)):
                value = observed['products'][number]['prefixes'][0]['mean_over_subspace']
                measured = complex(value['real'], value['imaginary'])
                expected = np.trace(native(ground).conj().T @ operator @ native(ground))/ground_count
                exact_finite = np.trace(native(oracle).conj().T @ operator @ native(oracle))/ground_count
                check(metrics, f'correlation.{distance}.{number}.quspin', measured, expected, 2e-8)
                check(metrics, f'correlation.{distance}.{number}.analytic_finite', measured, exact_finite, 2e-8)
                values.append(float(measured.real))
            correlations.append({'distance': distance, 'string': values[0], 'ordinary_zz': values[1]})
        entropy = observables.ordinary_entanglement(frame, [ground_count], regions=[list(range(length//2)), [0, length-1]])
        for ri, region in enumerate(entropy['regions']):
            for i, row in enumerate(region['states']):
                expected = b.ent_entropy(native(ground)[:, i], sub_sys_A=region['factor_indices'], density=False, enforce_pure=True)
                check(metrics, f'entropy.{ri}.{i}', row['entropy_nats'], float(expected['Sent_A']), 2e-8)
        if trivial:
            check(metrics, 'trivial_string', [r['string'] for r in correlations], np.zeros(length-1), 2e-8)
        elif abs(correlations[length//2-1]['string']-correlations[length//2-1]['ordinary_zz']) < .1:
            raise AssertionError('Omitted string factors did not fail the negative control')
        (out/'observations.json').write_text(json.dumps({'correlations': correlations, 'entropy': entropy}, indent=2)+'\n')
        return {'model': 'large_D_product' if trivial else 'AKLT', 'length': length, 'periodic': periodic,
                'dimension': b.Ns, 'ground_count': ground_count, 'metrics': metrics,
                'midpoint': correlations[length//2-1],
                'infinite_string_reference': 0. if trivial else -4/9,
                'modular_data': 'inapplicable_to_this_1D_SPT_control'}
    finally:
        np.savez(out/'analytic.npz', **arrays)
        (out/'comparison.json').write_text(json.dumps(metrics, indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--families', nargs='+', choices=FAMILIES, default=FAMILIES)
    parser.add_argument('--threads', type=int, default=matrix_free.execution_threads())
    parser.add_argument('--controls', nargs='+', choices=['toric', 'aklt'], default=['toric', 'aklt'])
    parser.add_argument('--lengths', nargs='+', type=int, default=[4, 6, 8])
    parser.add_argument('--toric-square-3', action='store_true', help='Also test the 3x3 spin-half torus with the same solver settings.')
    args = parser.parse_args()
    if (args.threads < 1 or len(set(args.families)) != len(args.families) or
            any(n < 4 for n in args.lengths) or len(set(args.lengths)) != len(args.lengths)):
        parser.error('Use positive threads and distinct families.')
    args.output.mkdir(parents=True, exist_ok=False)
    records = []
    cases = [(family, partial(qualify_toric, family)) for family in args.families] if 'toric' in args.controls else []
    if args.toric_square_3:
        cases += [('spin_half_3x3', partial(qualify_toric, 'spin_half', length=3))]
    if 'aklt' in args.controls:
        cases += [(f'aklt-{n}-'+('periodic' if p else 'open'), partial(qualify_aklt, n, p))
                  for n in args.lengths for p in (True, False)]
        cases += [('trivial-6', partial(qualify_aklt, 6, True, trivial=True))]
    with threadpool_limits(args.threads):
        for name, run in cases:
            out = args.output/name; out.mkdir()
            started = time.monotonic(); event('case_start', case=name, completed=len(records), total=len(cases))
            try:
                result = qualify_isolated(run, out, threads=args.threads)
                result['status'] = 'passed'
            except Exception:
                result = {'status': 'failed', 'case': name, 'traceback': traceback.format_exc()}
            result['elapsed_seconds'] = time.monotonic()-started
            (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
            records.append(result)
            event('case_return', case=name, status=result['status'], elapsed_seconds=result['elapsed_seconds'])
    status = 'passed' if all(r['status'] == 'passed' for r in records) else 'failed'
    report = {'status': status, 'cases': records, 'threads': args.threads,
              'versions': {'numpy': np.__version__, 'scipy': scipy.__version__, 'quspin': quspin.__version__},
              'source_sha256': {str(p.relative_to(Path(__file__).parents[1])): hashlib.sha256(p.read_bytes()).hexdigest()
                               for folder in ('lattice', 'realization')
                               for p in sorted((Path(__file__).parents[1]/folder).glob('*.py'))}}
    (args.output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    raise SystemExit(0 if status == 'passed' else 1)


if __name__ == '__main__':
    main()
