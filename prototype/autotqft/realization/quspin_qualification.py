"""Optional, bounded cross-package qualification; never a production dependency.

QuSpin constructs operators from physical terms and the basis map from ordered
creation monomials, independently of our matrix/column/JW implementations.
Both dense solvers use LAPACK: this qualifies construction and measurements,
not an independent eigensolver or general adaptive-coverage theorem.

Run explicitly with requirements-quspin.txt installed. Each fresh output keeps
inputs, both packages' arrays, numerical errors and every failed case. Missing
dependencies and unexpected refusals never pass. There are no fitted basis
phases, hidden projections or overwritten results.
"""

import argparse
from contextlib import redirect_stdout
from fractions import Fraction
from functools import lru_cache
import hashlib
import io
from itertools import combinations, product
import json
import os
from pathlib import Path
import time
import traceback

import numpy as np
import quspin
from quspin.basis import boson_basis_1d, spin_basis_1d, spinless_fermion_basis_1d
from quspin.operators import hamiltonian
import scipy
from scipy.sparse import coo_matrix
from threadpoolctl import threadpool_info, threadpool_limits

from autotqft.lattice.model import interpret
from autotqft.realization import dense_reference as dense, low_energy, matrix_free, observables


def elementary(basis, op, site):
    """Public QuSpin single-mode action, including non-Hermitian c and c†."""
    data, row, col = basis.Op(op, [site], 1., np.float64)
    return coo_matrix((data, (row, col)), shape=(basis.Ns, basis.Ns)).tocsr()


@lru_cache(maxsize=None)
def fock_map(order):
    """Columns are (c†_order[0])^n0 ... (c†_order[-1])^n[-1] |vac>.

    Only QuSpin operators and vacuum enter this map, never our Hamiltonian,
    eigenvectors or parity-string code. Rightmost creation acts first.
    """
    n = len(order)
    basis = spinless_fermion_basis_1d(n)
    creators = [elementary(basis, '+', i) for i in range(n)]
    u = np.zeros((basis.Ns, 2**n), dtype=np.float64)
    for column in range(2**n):
        v = np.zeros(basis.Ns, dtype=np.float64)
        v[basis.index('0'*n)] = 1
        for p in reversed(range(n)):
            if (column >> (n-1-p)) & 1:
                v = creators[order[p]] @ v
        u[:, column] = v
    np.testing.assert_array_equal(u.T @ u, np.eye(2**n))
    u.flags.writeable = False
    return u


def external_operator(basis, terms, *, spin_one=False):
    """QuSpin input uses physical site indices and raw symbolic products."""
    strings = {}
    for term in terms:
        z, op, sites = complex(*term['coefficient']), term['op'], term['sites']
        if spin_one and op == 'xx':
            for ladder in ('++', '+-', '-+', '--'):
                strings.setdefault(ladder, []).append([z/4, *sites])
            continue
        strings.setdefault(op, []).append([z, *sites])
        if term['hc']:
            adjoint = ''.join({'+': '-', '-': '+', 'n': 'n'}[x] for x in reversed(op))
            strings.setdefault(adjoint, []).append([z.conjugate(), *reversed(sites)])
    real = all(c[0].imag == 0 for values in strings.values() for c in values)
    static = [[op, [[float(c[0].real) if real else c[0], *c[1:]] for c in values]]
              for op, values in strings.items()]
    with redirect_stdout(io.StringIO()):
        return hamiltonian(static, [], basis=basis, dtype=np.float64 if real else np.complex128,
                           check_herm=True, check_symm=True, check_pcon=False)


def term(z, op, sites, hc=False):
    return {'coefficient': [float(complex(z).real), float(complex(z).imag)],
            'op': op, 'sites': list(sites), 'hc': hc}


def scalar(value):
    # Preserve the supplied binary64 coefficient exactly as a rational, rather
    # than rounding model parameters to fit a chosen denominator.
    def rational(x):
        r = Fraction(float(x))
        return {'rational': [r.numerator, r.denominator]}
    return {'complex': [rational(complex(value).real), rational(complex(value).imag)]}


def fermion_spec(family, boundary, n, seed):
    complex_case, pairing = family.startswith('complex'), 'pairing' in family
    active = n-2 if 'zero_modes' in family else n
    terms = [term((i-2)/8, 'n', [i]) for i in range(active)]
    edges = [(i, i+1) for i in range(active-1)]
    if boundary != 'open':
        edges.append((active-1, 0))
    if active == n:
        edges.append((0, 3))  # Nonlocal in the forward chain too.
    for e, (i, j) in enumerate(edges):
        phase = -1 if boundary == 'antiperiodic' and (i, j) == (active-1, 0) else 1
        terms.append(term(phase*(-(e % 3+2)/8 + (1j*(e % 2+1)/8 if complex_case else 0)), '+-', [i, j], True))
        if pairing:
            terms.extend([term(phase*((e % 2+1)/8 + (1j/8 if complex_case else 0)), '++', [i, j], True),
                          term((e % 3+1)/8, 'nn', [i, j])])
    # Seed zero retains the original audit's physical models. Other seeds vary
    # the Hamiltonian itself, not just an iterative solver's initial vector.
    if seed:
        rng = np.random.default_rng(seed)
        for t in terms:
            t['coefficient'][0] += float(rng.integers(-3, 4))/64
            if complex_case and t['hc']:
                t['coefficient'][1] += float(rng.integers(-3, 4))/64
    return {'family': family, 'boundary': boundary, 'n': n, 'seed': seed, 'terms': terms}


def fermion_document(spec, order, terms=None):
    n = spec['n']
    names = [f's{i}' for i in range(n)]
    ops = {'-': [[0, 1], [0, 0]], '+': [[0, 0], [1, 0]], 'n': [[0, 0], [0, 1]]}
    labels = {'-': 'c', '+': 'cd', 'n': 'n'}
    return {'format': 'lattice-model@v2', 'id': 'fermion_external_control',
            'units': {'energy': 'E0', 'length': 'a'},
            'lattice': {'vectors': [[1]], 'basis': [{'id': s, 'position': [{'rational': [i, n]}]}
                                                  for i, s in enumerate(names)]},
            'local_spaces': {'F': {'basis': {'states': [0, 1]}, 'parity': [1, -1],
                                  'operators': {labels[k]: {'matrix': v} for k, v in ops.items()}}},
            'assignment': {s: 'F' for s in names},
            'reference_order': {'axes': [0], 'basis': [names[i] for i in order]},
            'domains': {'cell': {'members': names, 'patterns': [{'id': 'r', 'members': {
                s: {'basis': s, 'offset': [0]} for s in names}}]}},
            'terms': [{'id': f't{i}', 'domain': 'cell', 'coefficient': scalar(complex(*t['coefficient'])),
                       'operators': [['F', labels[op], names[site]] for op, site in zip(t['op'], t['sites'])],
                       **({'hc': True} if t['hc'] else {})}
                      for i, t in enumerate(spec['terms'] if terms is None else terms)],
            'instance': {'shape': [1], 'periodic': [False], 'parameters': {}}}


def error(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if a.shape != b.shape:
        raise AssertionError(f'Shape mismatch: {a.shape} != {b.shape}')
    return float(np.max(np.abs(a-b))) if a.size else 0.


def check(metrics, name, a, b, tolerance=2e-10):
    value = error(a, b)
    metrics[name] = value
    if not np.isfinite(value) or value > tolerance:
        raise AssertionError(f'{name}: {value} > {tolerance}')


def qualify_fermion(spec, order, out):
    n, dimension = spec['n'], 2**spec['n']
    document = fermion_document(spec, order)
    (out/'input.json').write_text(json.dumps(document, indent=2)+'\n')
    (out/'physical-terms.json').write_text(json.dumps(spec, indent=2)+'\n')
    full = dense.solve(document, max_dimension=dimension, tolerance=1e-9)
    np.savez(out/'dense.npz', hamiltonian=full.matrix, energies=full.energies, states=full.states)
    action = matrix_free.compile_hamiltonian(document, memory_bytes=2**30)
    hmf = action @ np.eye(dimension, dtype=np.float64)
    # This explicitly forced partial-method control has a native applicability
    # condition. A small dense pilot still receives every complete-spectrum
    # and measurement check; its expected partial refusal is not a solve pass.
    dense_pilot = 5*low_energy.matrix_free_working_count(2, solver='adaptive') > dimension
    partial = None
    try:
        partial = low_energy.solve_matrix_free(document, initial_count=2, minimum_count=4, max_count=6,
            memory_bytes=2**30, tolerance=1e-9, max_iterations=160, seed=2400+spec['seed'],
            independent_starts=2, subspace_tolerance=1e-5, solver='adaptive', subspace_max_basis=dimension)
    except dense.ReferenceUnavailable as exc:
        if not dense_pilot or str(exc) != "Requested initial block requires SciPy's dense fallback.":
            raise
        partial_record = {'status': 'expected_method_refusal', 'reason': str(exc),
                          'iterative_solve_performed': False, 'complete_spectrum_available': True}
    else:
        if dense_pilot:
            raise AssertionError('Forced matrix-free method silently accepted its dense fallback')
        partial_record = partial.summary()
        np.savez(out/'partial.npz', energies=partial.energies, states=partial.states)
    basis = spinless_fermion_basis_1d(n)
    u = fock_map(tuple(order))
    external = external_operator(basis, spec['terms'])
    hq = external.toarray()
    e, v = external.eigh()
    np.savez(out/'external.npz', hamiltonian=hq, energies=e, states=v, basis_map=u)
    hm, vm = u.T @ hq @ u, u.T @ v
    q = int(np.count_nonzero(e-e[0] < 1e-10))
    count = max(3, q)
    # Probe vectors are explicitly separate from solver columns. The fixed
    # native probes are the same physical states for every chain ordering.
    rng = np.random.default_rng(2500+spec['seed'])
    probes = rng.normal(size=(dimension, 3)) + 1j*rng.normal(size=(dimension, 3))
    odd = np.array([int(i).bit_count() % 2 for i in basis.states], dtype=bool)
    probes[odd, 0] = 0
    probes[~odd, 1] = 0
    probes /= np.linalg.norm(probes, axis=0)
    vectors = np.column_stack([full.states[:, :count], u.T @ probes])
    native = u @ vectors
    regions = [sorted(order.index(i) for i in sites) for sites in ([0, 1], [0, n-1], list(range(0, n, 2)))]
    entropy = observables.ordinary_entanglement(full, [count], regions=regions)
    local = observables.local_diagnostics(full, sorted({1, q}), factor_indices=list(range(n)),
                                         pairs=list(combinations(range(n), 2)))
    (out/'measurements.json').write_text(json.dumps({'entanglement': entropy, 'local': local,
        'extra_probe_columns': ['even_random', 'odd_random', 'parity_mixed_random'],
        'partial': partial_record}, indent=2)+'\n')
    arrays = {'hamiltonian': full.matrix, 'matrix_free_hamiltonian': hmf,
              'energies': full.energies, 'states': full.states, 'basis_map': u, 'quspin_hamiltonian': hq,
              'quspin_energies': e, 'quspin_states': v, 'probe_states': vectors}
    if partial is not None:
        arrays.update(partial_energies=partial.energies, partial_states=partial.states)
    metrics, mixed_differences = {}, []
    try:
        if hq.dtype not in (np.dtype('float64'), np.dtype('complex128')):
            raise AssertionError('External Hamiltonian must use double precision')
        for array in (full.matrix, full.states, hmf, hq, v, *(() if partial is None else (partial.states,))):
            if array.dtype != hq.dtype:
                raise AssertionError(f'Represented Hamiltonian dtype changed: {array.dtype} != {hq.dtype}')
        check(metrics, 'matrix', hm, full.matrix, 2e-12)
        check(metrics, 'matrix_free', hm, hmf, 2e-12)
        check(metrics, 'complete_spectrum', e, full.energies, 2e-11)
        check(metrics, 'ground_count', q, np.count_nonzero(full.energies-full.energies[0] < 1e-10), 0)
        ground = full.states[:, :q]
        check(metrics, 'ground_projector', ground @ ground.conj().T, vm[:, :q] @ vm[:, :q].conj().T)
        if partial is not None:
            if len(partial.energies) < q+1:
                raise AssertionError('Ground manifold plus an exterior state was not recovered in this bounded control')
            check(metrics, 'partial_energies', partial.energies, e[:len(partial.energies)], 2e-7)
            check(metrics, 'partial_residual', np.linalg.norm(hm @ partial.states-partial.states*partial.energies, axis=0),
                  np.zeros(len(partial.energies)), 2e-7)
            p = partial.states[:, :q]
            check(metrics, 'partial_ground_leakage', np.linalg.norm(p-vm[:, :q] @ (vm[:, :q].conj().T @ p)), 0., 1e-5)
        check(metrics, 'inner_products', native.conj().T @ native, vectors.conj().T @ vectors, 2e-12)
        if error(vectors.T @ vectors, vectors.conj().T @ vectors) < .1:
            raise AssertionError('Complex overlap control did not detect omitted conjugation')
        operators = [term(1, '+-', [0, n-1], True), term(1j, '+-', [0, n-1], True),
                     term(1, '++', [0, 3], True), term(1j, '++', [0, 3], True), term(1, 'nn', [0, n-1])]
        for i, probe in enumerate(operators):
            op = matrix_free.compile_hamiltonian(fermion_document(spec, order, [probe]), memory_bytes=2**30)
            oq = external_operator(basis, [probe])
            projected = vectors.conj().T @ (op @ vectors)
            check(metrics, f'operator.{i}', op @ np.eye(dimension), u.T @ oq.toarray() @ u, 2e-12)
            check(metrics, f'transitions.{i}', projected, native.conj().T @ oq.dot(native))
            check(metrics, f'expectations.{i}', np.diag(projected), oq.expt_value(native, enforce_pure=True))
            arrays[f'projected_operator_{i}'] = projected
        for manifold in local['manifolds']:
            nq, means = manifold['q'], {}
            frame = u @ full.states[:, :nq]
            for item in manifold['onsite']:
                pos, oi = item['factor_index'], item['operator_index']
                number = elementary(basis, 'n', order[pos]).toarray()
                op = number if oi else np.eye(dimension)-number
                projected = frame.conj().T @ op @ frame
                means[pos, oi] = np.trace(projected)/nq
                saved = item['projected_matrix']
                check(metrics, f'onsite.{nq}.{pos}.{oi}', projected,
                      np.asarray(saved['real'])+1j*np.asarray(saved['imaginary']))
            for i, item in enumerate(manifold['connected_correlations']):
                operators = []
                for pos, oi in zip(item['factor_indices'], item['operator_indices']):
                    number = elementary(basis, 'n', order[pos]).toarray()
                    operators.append(number if oi else np.eye(dimension)-number)
                mean_product = np.prod([means[p, o] for p, o in zip(item['factor_indices'], item['operator_indices'])])
                value = np.trace(frame.conj().T @ operators[0] @ operators[1] @ frame)/nq-mean_product
                check(metrics, f'connected.{nq}.{i}', value, item['connected'])
        for ri, region in enumerate(regions):
            logical = [order[p] for p in region]
            complement = [i for i in order if i not in logical]
            ab = fock_map(tuple(logical+complement))
            ua = fock_map(tuple(range(len(region))))
            coefficients = (ab.T @ native).reshape(2**len(region), -1, vectors.shape[1])
            ours = observables.subsystem_columns(full.model, vectors, region)
            check(metrics, f'creation_factorization.{ri}', ours, coefficients, 2e-12)
            rho = np.einsum('abk,cbk->kac', ours, ours.conj())
            arrays[f'rho_{ri}'] = rho
            for col in range(vectors.shape[1]):
                # Directly summed sectors are independent of our local-space
                # parity implementation. Random probes are not labelled eigenstates.
                weights = [float(np.linalg.norm(native[mask, col])**2) for mask in (~odd, odd)]
                resolved = np.sqrt(min(weights)) <= full.quality['tolerance']
                ee = basis.ent_entropy(native[:, col], sub_sys_A=logical, subsys_ordering=False,
                    density=False, enforce_pure=True, return_rdm='A')
                native_rho = ua.T @ ee['rdm_A'] @ ua
                if resolved:
                    check(metrics, f'physical_rdm.{ri}.{col}', rho[col], native_rho)
                else:
                    mixed_differences.append({'region': ri, 'column': col+1, 'native_rdm_error': error(rho[col], native_rho)})
                if col < count:
                    row = entropy['regions'][ri]['states'][col]
                    check(metrics, f'parity_weights.{ri}.{col}', [row['parity']['even_weight'], row['parity']['odd_weight']], weights)
                    if resolved != (row['parity']['status'] == 'resolved'):
                        raise AssertionError('Parity applicability differs from external sector weights')
                    if not resolved:
                        if any(row[k] is not None for k in ('entropy_nats', 'schmidt_probabilities', 'entanglement_energies')):
                            raise AssertionError('Parity-mixed column exposes unqualified physical entropy')
                        row = row['schmidt_diagnostic']
                    else:
                        check(metrics, f'physical_entropy.{ri}.{col}', row['entropy_nats'], float(ee['Sent_A']))
                    # Independent creation factorization also checks every raw
                    # mixed column; we do not remove it from the denominator.
                    singular = np.linalg.svd(coefficients[:, :, col], compute_uv=False)
                    probabilities = singular**2
                    probabilities /= np.sum(probabilities)
                    positive = probabilities > 0
                    check(metrics, f'schmidt.{ri}.{col}', row['schmidt_probabilities'], probabilities)
                    check(metrics, f'schmidt_entropy.{ri}.{col}', row['entropy_nats'],
                          -np.dot(probabilities[positive], np.log(probabilities[positive])))
            ground_native = u @ ground
            mixed = ground_native @ ground_native.conj().T/q
            native_rho = basis.partial_trace(mixed, sub_sys_A=logical, subsys_ordering=False,
                                            return_rdm='A', enforce_pure=False)
            native_rho = np.asarray(native_rho).reshape(2**len(region), 2**len(region))
            c = observables.subsystem_columns(full.model, ground, region)
            check(metrics, f'ground_mixture_rdm.{ri}', ua.T @ native_rho @ ua,
                  np.einsum('abk,cbk->ac', c, c.conj())/q)
        if spec['family'] == 'real_hopping' and spec['boundary'] == 'open':
            annihilators = []
            for site in range(n):
                for op in ('-', '+', 'n'):
                    model = interpret(fermion_document(spec, order, [term(1, op, [site])]))
                    own = np.asarray(model.matrix(model.full_basis()), dtype=np.float64)
                    check(metrics, f'primitive.{site}.{op}', own, u.T @ elementary(basis, op, site).toarray() @ u, 0.)
                    if op == '-':
                        annihilators.append(own)
            for i, a in enumerate(annihilators):
                for j, b in enumerate(annihilators):
                    check(metrics, f'CAR.aa.{i}.{j}', a @ b+b @ a, np.zeros_like(a), 0.)
                    check(metrics, f'CAR.ac.{i}.{j}', a @ b.T+b.T @ a, np.eye(dimension) if i == j else np.zeros_like(a), 0.)
            mutant = fermion_document(spec, order)
            del mutant['local_spaces']['F']['parity']
            wrong = matrix_free.compile_hamiltonian(mutant, memory_bytes=2**30) @ np.eye(dimension)
            if error(wrong, hm) < .1:
                raise AssertionError('Missing-JW negative control did not fail')
    finally:
        # Numerical arrays survive failed assertions as well as successes.
        np.savez(out/'arrays.npz', **arrays)
        (out/'comparison.json').write_text(json.dumps({'metrics': metrics, 'mixed_native_convention_differences': mixed_differences}, indent=2)+'\n')
    return {'ground_count': q, 'partial_count': len(partial.energies) if partial is not None else None,
            'partial_assessment': 'computed' if partial is not None else 'expected_method_refusal', 'metrics': metrics,
            'parity_mixed_solver_columns': entropy['parity_mixed_state_indices']}


def qualify_square(kind, axes, out):
    """Independently enumerate a 2x2 lattice and fixed physical cut [0, 2]."""
    d = 2 if kind == 'spin_half' else 3
    root = {'sqrt': {'rational': [1, 2]}}
    if kind == 'spin_half':
        ops = {'x': [[0, 1], [1, 0]], 'z': [[1, 0], [0, -1]]}
        basis, subbasis = spin_basis_1d(4, pauli=1), spin_basis_1d(2, pauli=1)
    elif kind == 'spin_one':
        ops = {'x': [[0, root, 0], [root, 0, root], [0, root, 0]], 'z': [[1, 0, 0], [0, 0, 0], [0, 0, -1]]}
        basis, subbasis = spin_basis_1d(4, S='1', pauli=0), spin_basis_1d(2, S='1', pauli=0)
    else:
        ops = {'+': [[0, 0, 0], [1, 0, 0], [0, {'sqrt': 2}, 0]],
               '-': [[0, 1, 0], [0, 0, {'sqrt': 2}], [0, 0, 0]], 'n': [[0, 0, 0], [0, 1, 0], [0, 0, 2]]}
        basis, subbasis = boson_basis_1d(4, sps=3), boson_basis_1d(2, sps=3)
    terms = [term((i+1)/8, 'n' if kind == 'boson_three' else 'z', [i]) for i in range(4)]
    for i, j in [(0, 1), (0, 2), (1, 3), (2, 3)]:
        terms.extend([term((-2+1j)/8, '+-', [i, j], True), term(.125, 'nn', [i, j])]
                     if kind == 'boson_three' else [term(-.25, 'xx', [i, j]), term(.125, 'zz', [i, j])])
    external = external_operator(basis, terms, spin_one=kind == 'spin_one')
    e, v = external.eigh()
    labels = {'+': 'create', '-': 'annihilate'}
    document = {'format': 'lattice-model@v2', 'id': 'external_geometry_control',
        'units': {'energy': 'E0', 'length': 'a'},
        'lattice': {'vectors': [[1, 0], [0, 1]], 'basis': [{'id': 's', 'position': [0, 0]}]},
        'local_spaces': {'Q': {'basis': {'states': list(range(d))}, 'operators': {
            labels.get(k, k): {'matrix': value} for k, value in ops.items()}}}, 'assignment': {'s': 'Q'},
        'reference_order': {'axes': axes, 'basis': ['s']}, 'domains': {}, 'terms': [],
        'instance': {'shape': [2, 2], 'periodic': [False, False], 'parameters': {}}}
    for i, t in enumerate(terms):
        names, domain = [f'm{k}' for k in range(len(t['sites']))], f'd{i}'
        document['domains'][domain] = {'members': names, 'records': [{'id': 'r', 'members': {
            name: {'basis': 's', 'cell': [site//2, site % 2]} for name, site in zip(names, t['sites'])}}]}
        document['terms'].append({'id': f't{i}', 'domain': domain, 'coefficient': scalar(complex(*t['coefficient'])),
            'operators': [['Q', labels.get(op, op), name] for op, name in zip(t['op'], names)],
            **({'hc': True} if t['hc'] else {})})
    (out/'input.json').write_text(json.dumps(document, indent=2)+'\n')
    full = dense.solve(document, max_dimension=d**4, tolerance=1e-9)
    np.savez(out/'dense.npz', hamiltonian=full.matrix, energies=full.energies, states=full.states)
    np.savez(out/'external.npz', hamiltonian=external.toarray(), energies=e, states=v)
    expected = []
    for a, b in product(range(2), repeat=2):
        cell = [0, 0]
        cell[axes[0]], cell[axes[1]] = a, b
        expected.append((tuple(cell), 's'))
    if full.model.geometry.factors != tuple(expected) or full.model.geometry.index != {f: i for i, f in enumerate(expected)}:
        raise AssertionError('Geometry does not give the independently enumerated chain and inverse')
    order = [cell[0]*2+cell[1] for cell, _ in expected]

    def mapping(qbasis, positions):
        u = np.zeros((d**len(positions), d**len(positions)), dtype=np.float64)
        for col, ket in enumerate(product(range(d), repeat=len(positions))):
            digits = [0]*len(positions)
            for p, site in enumerate(positions):
                digits[site] = ket[p] if kind == 'boson_three' else d-1-ket[p]
            u[qbasis.index(''.join(map(str, digits))), col] = 1
        return u

    u = mapping(basis, order)
    mf = matrix_free.compile_hamiltonian(document, memory_bytes=2**30) @ np.eye(d**4)
    rng = np.random.default_rng(2510)
    native = rng.normal(size=d**4)+1j*rng.normal(size=d**4)
    native /= np.linalg.norm(native)
    region = sorted(order.index(i) for i in [0, 2])
    c = observables.subsystem_columns(full.model, (u.T @ native)[:, None], region)[:, :, 0]
    rho = c @ c.conj().T
    ee = basis.ent_entropy(native, sub_sys_A=[order[p] for p in region], subsys_ordering=False,
                           density=False, enforce_pure=True, return_rdm='A')
    ua = mapping(subbasis, [0, 1])
    np.savez(out/'arrays.npz', hamiltonian=full.matrix, matrix_free=mf, energies=full.energies, states=full.states,
             quspin_hamiltonian=external.toarray(), quspin_energies=e, quspin_states=v, basis_map=u, rho=rho,
             quspin_rho=ee['rdm_A'])
    metrics = {}
    check(metrics, 'matrix', full.matrix, u.T @ external.toarray() @ u, 2e-12)
    check(metrics, 'matrix_free', mf, full.matrix, 2e-12)
    check(metrics, 'complete_spectrum', full.energies, e, 2e-11)
    check(metrics, 'physical_rdm', rho, ua.T @ ee['rdm_A'] @ ua)
    return {'kind': kind, 'axes': axes, 'physical_region': [0, 2], 'chain_region': region, 'metrics': metrics}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--sites', type=int, choices=(4, 6, 8), default=6, help='Declared small full-spectrum qualification size')
    parser.add_argument('--seed', type=int, default=0, help='Zero repeats original physical terms; other seeds perturb couplings')
    parser.add_argument('--threads', type=int, default=matrix_free.execution_threads())
    args = parser.parse_args()
    if args.seed < 0 or args.threads < 1:
        parser.error('seed must be nonnegative and threads must be positive')
    os.environ['AUTOTQFT_EXECUTION_THREADS'] = str(args.threads)
    args.output.mkdir(parents=True, exist_ok=False)
    cases = []
    orders = [list(range(args.sites)), list(reversed(range(args.sites))),
              list(range(0, args.sites, 2))+list(range(1, args.sites, 2))]
    for family in ('real_hopping', 'complex_hopping', 'real_pairing', 'complex_pairing', 'real_zero_modes', 'complex_zero_modes'):
        for boundary in (('open',) if 'zero_modes' in family else ('open', 'periodic', 'antiperiodic')):
            spec = fermion_spec(family, boundary, args.sites, args.seed)
            for i, order in enumerate(orders):
                cases.append((f'{family}-{boundary}-order{i}', qualify_fermion, (spec, order)))
    for kind in ('spin_half', 'spin_one', 'boson_three'):
        for axes in ([0, 1], [1, 0]):
            cases.append((f'{kind}-axes{axes[0]}', qualify_square, (kind, axes)))
    source = Path(__file__).resolve().parents[1]
    source_hashes = {str(p.relative_to(source)): hashlib.sha256(p.read_bytes()).hexdigest()
                     for folder in ('lattice', 'realization') for p in sorted((source/folder).glob('*.py'))}
    report = {'quspin': quspin.__version__, 'numpy': np.__version__, 'scipy': scipy.__version__,
              'sites': args.sites, 'seed': args.seed, 'threads': args.threads, 'source_sha256': source_hashes,
              'thread_environment': {k: os.environ.get(k) for k in ('AUTOTQFT_EXECUTION_THREADS', 'OMP_NUM_THREADS',
                  'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS')},
              'planned_cases': len(cases), 'physical_fermion_models': 14, 'physical_square_models': 3, 'cases': [],
              'scope': 'full finite matrices, ground manifolds, bounded adaptive solves, overlaps and local/entanglement measurements',
              'nonclaims': ['independent eigensolver', 'general adaptive coverage', 'infinite bosonic space', 'bulk phase or GSD']}
    started = time.monotonic()
    with threadpool_limits(limits=args.threads):
        report['threadpools'] = [{k: v for k, v in pool.items() if k != 'filepath'} for pool in threadpool_info()]
        for i, (name, function, inputs) in enumerate(cases):
            out = args.output/name
            out.mkdir()
            tick = time.monotonic()
            print(json.dumps({'phase': 'case_start', 'case': name, 'completed': i, 'total': len(cases)}), flush=True)
            try:
                result = {'name': name, 'passed': True, **function(*inputs, out)}
            except Exception as exc:
                (out/'failure.txt').write_text(traceback.format_exc())
                result = {'name': name, 'passed': False, 'failure': type(exc).__name__+': '+str(exc)}
            result['seconds'] = time.monotonic()-tick
            (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
            report['cases'].append(result)
            print(json.dumps({'phase': 'case_return', 'case': name, 'completed': i+1, 'total': len(cases),
                              'passed': result['passed'], 'seconds': result['seconds']}), flush=True)
    report['seconds'] = time.monotonic()-started
    report['iterative_solve_comparisons'] = sum(c.get('partial_assessment') == 'computed' for c in report['cases'])
    report['expected_partial_refusals'] = sum(c.get('partial_assessment') == 'expected_method_refusal' for c in report['cases'])
    report['passed'] = len(report['cases']) == report['planned_cases'] and all(c['passed'] for c in report['cases'])
    (args.output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({'passed': report['passed'], 'cases': len(cases), 'seconds': report['seconds']}), flush=True)
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
