"""Optional QuSpin qualification of seven standard local spaces and observations.

Raw QuSpin primitives, ordered creation monomials and native partial traces are
independent of our definitions, geometry, JW code and measurement compiler.
Every dense eigenstate and degenerate eigenspace is checked. Forced iterative
method limitations are retained separately from full-spectrum successes.
Use a fresh output root; failed cases keep the original arrays and traceback.
This is a bounded qualification, not an independent LAPACK implementation or
proof of thermodynamic topological order. QuSpin is never a live dependency.
"""
import argparse
from functools import lru_cache
from itertools import product
import hashlib
import json
import os
from pathlib import Path
import time
import traceback

import numpy as np
import scipy
from scipy.sparse import coo_matrix, eye, csr_matrix
import quspin
from quspin.basis import (spin_basis_1d, boson_basis_1d,
                         spinless_fermion_basis_1d, spinful_fermion_basis_1d)
from quspin.operators import hamiltonian
from threadpoolctl import threadpool_limits, threadpool_info

from autotqft.lattice.model import interpret
from autotqft.lattice.operators import standard_local_space
from autotqft.realization import dense_reference as dense, matrix_free, observables, low_energy
from autotqft.realization.quspin_qualification import scalar, check, error

FAMILIES = ('spinless_fermion', 'spinful_fermion', 'hardcore_boson', 'boson',
            'spin_half', 'spin_one', 'spin_three_half')


def basis_for(family, n, cutoff=2):
    if family == 'spinful_fermion':
        return spinful_fermion_basis_1d(n)
    if family == 'spinless_fermion':
        return spinless_fermion_basis_1d(n)
    if family in ('hardcore_boson', 'boson'):
        return boson_basis_1d(n, sps=2 if family == 'hardcore_boson' else cutoff+1)
    return spin_basis_1d(n, S={'spin_half': '1/2', 'spin_one': '1', 'spin_three_half': '3/2'}[family], pauli=0)


def primitive(basis, family, operator, site):
    def raw(symbol):
        data, row, col = basis.Op(symbol, [site], 1., np.float64)
        return coo_matrix((data, (row, col)), shape=(basis.Ns, basis.Ns)).tocsr()
    if operator in ('p', 'rz'):
        if family == 'spinful_fermion':
            return (eye(basis.Ns)-2*raw('n|')) @ (eye(basis.Ns)-2*raw('|n'))
        diagonal = raw('z' if operator == 'rz' else 'n').diagonal()
        from scipy.sparse import diags
        return diags(np.exp(1j*np.pi*diagonal), format='csr')
    if family == 'spinful_fermion':
        return raw({'u': '-|', 'ud': '+|', 'd': '|-', 'dd': '|+', 'nu': 'n|', 'nd': '|n'}[operator])
    if family in ('spinless_fermion', 'hardcore_boson', 'boson'):
        return raw({'a': '-', 'ad': '+', 'n': 'n'}[operator])
    if operator == 'x':
        return (raw('+')+raw('-'))/2
    if operator == 'y':
        return (raw('+')-raw('-'))/(2j)
    return raw({'plus': '+', 'minus': '-', 'z': 'z'}[operator])


@lru_cache(maxsize=None)
def basis_coordinates(family, order, cutoff=2):
    """Permutation and signs from native creators, with O(Ns) storage.

    Appending each site acts on already-created suffixes. The signs are public
    QuSpin matrix elements, never a second hand-coded JW or fitted phase map.
    """
    n = len(order); b = basis_for(family, n, cutoff)
    dim = {'spinful_fermion': 4, 'spin_half': 2, 'spin_one': 3, 'spin_three_half': 4,
           'spinless_fermion': 2, 'hardcore_boson': 2, 'boson': cutoff+1}[family]
    if sorted(order) != list(range(n)):
        raise ValueError('Use a bijection over every physical site.')
    if family in ('spinless_fermion', 'spinful_fermion'):
        vacuum = b.index('0'*n, '0'*n) if family == 'spinful_fermion' else b.index('0'*n)
        rows, phases = np.array([vacuum], dtype=np.int64), np.ones(1, dtype=np.float64)
        for site in reversed(order):
            def created(operator, indices, signs):
                matrix = primitive(b, family, operator, site).tocsc()
                if np.any(np.diff(matrix.indptr)[indices] != 1):
                    raise AssertionError('Native creation did not give one nonzero transition')
                positions = matrix.indptr[indices]
                return matrix.indices[positions], signs*matrix.data[positions]
            if family == 'spinful_fermion':
                up = created('ud', rows, phases)
                down = created('dd', rows, phases)
                both = created('ud', *down)
                parts = [(rows, phases), up, down, both]
            else:
                parts = [(rows, phases), created('ad', rows, phases)]
            rows = np.concatenate([p[0] for p in parts])
            phases = np.concatenate([p[1] for p in parts])
    else:
        rows = np.empty(dim**n, dtype=np.int64)
        phases = np.ones(dim**n, dtype=np.float64)
        for col, ket in enumerate(product(range(dim), repeat=n)):
            digits = [0]*n
            for site, k in zip(order, ket):
                digits[site] = dim-1-k if family.startswith('spin_') else k
            rows[col] = b.index(''.join(str(k) for k in digits))
    np.testing.assert_array_equal(np.sort(rows), np.arange(dim**n))
    np.testing.assert_array_equal(phases**2, np.ones(dim**n))
    rows.flags.writeable = phases.flags.writeable = False
    return rows, phases


@lru_cache(maxsize=None)
def mapping(family, order, cutoff=2):
    """Dense comparison matrix only for the explicitly small complete controls."""
    rows, phases = basis_coordinates(family, order, cutoff)
    u = np.zeros((len(rows), len(rows)), dtype=np.float64)
    u[rows, np.arange(len(rows))] = phases
    u.flags.writeable = False
    return u


def term(z, *word, hc=False):
    return {'coefficient': [complex(z).real, complex(z).imag], 'word': list(word), 'hc': hc}


def specification(family, shape, variant, seed, cutoff=2):
    n = int(np.prod(shape)); active = n-1 if variant == 'degenerate' else n
    rng = np.random.default_rng(seed)
    complex_case = variant == 'complex'
    edges = [(i, i+1) for i in range(active-1)]
    if active > 2: edges.append((active-1, 0))
    if active == 4: edges.append((0, 2))
    ts = []
    for i in range(active):
        onsite = float(rng.integers(-5, 6))/16
        if family == 'spinful_fermion':
            ts += [term(onsite, ('nu', i)), term(onsite+.09375, ('nd', i)),
                   term(.375, ('nu', i), ('nd', i)),
                   term(.125, ('ud', i), ('d', i), hc=True),
                   term(.09375, ('ud', i), ('dd', i), hc=True)]
        elif family in ('spinless_fermion', 'hardcore_boson', 'boson'):
            ts.append(term(onsite, ('n', i)))
            if family == 'boson':
                ts += [term(.25, ('n', i), ('n', i)), term(-.25, ('n', i))]
        else:
            ts += [term(onsite, ('z', i)), term(.125, ('x', i)), term(.0625, ('z', i), ('z', i))]
    for k, (i, j) in enumerate(edges):
        z = -.25+float(rng.integers(-2, 3))/32 + (1j*(k+1)/32 if complex_case else 0)
        if family == 'spinful_fermion':
            for a, c in [('ud', 'u'), ('dd', 'd')]:
                ts.append(term(z, (a, i), (c, j), hc=True))
            ts += [term(z/3, ('ud', i), ('d', j), hc=True),
                   term(.0625, ('ud', i), ('dd', j), hc=True),
                   term(.125, ('nu', i), ('nd', j))]
        elif family in ('spinless_fermion', 'hardcore_boson', 'boson'):
            ts += [term(z, ('ad', i), ('a', j), hc=True), term(.125, ('n', i), ('n', j)),
                   term(.0625+(1j/32 if complex_case else 0), ('ad', i), ('ad', j), hc=True)]
        else:
            ts += [term(z, ('plus', i), ('minus', j), hc=True), term(.125, ('z', i), ('z', j)),
                   term(.0625, ('y', i), ('y', j))]
    return {'family': family, 'shape': list(shape), 'variant': variant, 'seed': seed, 'cutoff': cutoff, 'terms': ts}


def document(spec, axes, terms=None):
    options = {'cutoff': spec['cutoff']} if spec['family'] == 'boson' else {}
    local = standard_local_space(spec['family'], **options)
    shape = spec['shape']; rank = len(shape)
    doc = {'format': 'lattice-model@v2', 'id': 'seven_space_control',
        'units': {'energy': 'E0', 'length': 'a'},
        'lattice': {'vectors': np.eye(rank, dtype=int).tolist(), 'basis': [{'id': 's', 'position': [0]*rank}]},
        'local_spaces': {'Q': local}, 'assignment': {'s': 'Q'},
        'reference_order': {'axes': list(axes), 'basis': ['s']}, 'domains': {}, 'terms': [],
        'instance': {'shape': shape, 'periodic': [False]*rank, 'parameters': {}}}
    for k, t in enumerate(spec['terms'] if terms is None else terms):
        names = [f'm{j}' for j in range(len(t['word']))]; dom = f'd{k}'
        doc['domains'][dom] = {'members': names, 'records': [{'id': 'r', 'members': {
            name: {'basis': 's', 'cell': [int(x) for x in np.unravel_index(site, shape)]}
            for name, (_, site) in zip(names, t['word'])}}]}
        doc['terms'].append({'id': f't{k}', 'domain': dom, 'coefficient': scalar(complex(*t['coefficient'])),
            'operators': [['Q', op, name] for name, (op, _) in zip(names, t['word'])],
            **({'hc': True} if t['hc'] else {})})
    return doc


def external(spec, terms=None):
    b = basis_for(spec['family'], int(np.prod(spec['shape'])), spec['cutoff'])
    result = csr_matrix((b.Ns, b.Ns), dtype=np.complex128)
    for t in spec['terms'] if terms is None else terms:
        m = eye(b.Ns, dtype=np.float64, format='csr')
        for op, site in t['word']:
            m = m @ primitive(b, spec['family'], op, site)
        m = complex(*t['coefficient'])*m
        result += m + m.conj().T if t['hc'] else m
    result.eliminate_zeros()
    if not np.any(result.data.imag): result = result.real
    return b, result


def exact_action(doc):
    model = interpret(doc)
    matrix = model.matrix(model.full_basis())
    real = all(x.is_real is True for x in matrix)
    return np.asarray(matrix, dtype=np.float64 if real else np.complex128)


def cluster_ranges(energies, tolerance=2e-9):
    start = 0
    for stop in range(1, len(energies)+1):
        if stop == len(energies) or energies[stop]-energies[start] > tolerance:
            yield start, stop
            start = stop


def qualify(spec, axes, out, iterative=False):
    family = spec['family']; n = int(np.prod(spec['shape']))
    doc = document(spec, axes)
    (out/'input.json').write_text(json.dumps(doc, indent=2)+'\n')
    (out/'terms.json').write_text(json.dumps(spec, indent=2)+'\n')
    model = interpret(doc); dim = model.dimension
    # Independent axis enumeration, rather than reading model.geometry to create U.
    cells = []
    for coordinates in product(*(range(spec['shape'][a]) for a in axes)):
        cell = [0]*len(axes)
        for a, c in zip(axes, coordinates): cell[a] = c
        cells.append(tuple(cell))
    expected = tuple((c, 's') for c in cells)
    if model.geometry.factors != expected or model.geometry.index != {f: i for i, f in enumerate(expected)}:
        raise AssertionError('Geometry mapping and inverse differ from independent enumeration')
    order = tuple(int(np.ravel_multi_index(c, spec['shape'])) for c in cells)
    u = mapping(family, order, spec['cutoff'])
    b, hq = external(spec)
    h = hamiltonian([hq], [], basis=b, dtype=hq.dtype, check_herm=True, check_symm=True, check_pcon=False)
    if error(hq.toarray(), hq.conj().T.toarray()) > 1e-13: raise AssertionError('Non-Hermitian oracle')
    e, v = h.eigh()
    np.savez(out/'external.npz', hamiltonian=hq.toarray(), energies=e, states=v, basis_map=u)
    full = dense.solve(doc, max_dimension=dim, tolerance=1e-9)
    np.savez(out/'dense.npz', hamiltonian=full.matrix, energies=full.energies, states=full.states)
    mf = matrix_free.compile_hamiltonian(doc, memory_bytes=2**30)
    hm = mf @ np.eye(dim, dtype=np.float64)
    metrics = {}; arrays = {'matrix_free_hamiltonian': hm}
    partial = None; partial_status = 'not_requested'
    try:
        for a in (e, full.energies):
            if a.dtype != np.float64: raise AssertionError('Non-double energy')
        for a in (hm, full.matrix, full.states, v):
            if a.dtype != hq.dtype: raise AssertionError(f'Real/complex arithmetic differs: {a.dtype} != {hq.dtype}')
        check(metrics, 'matrix', full.matrix, u.T @ hq @ u, 2e-12)
        check(metrics, 'matrix_free', hm, full.matrix, 2e-12)
        check(metrics, 'spectrum', full.energies, e, 2e-11)
        ground_count = next(cluster_ranges(e))[1]
        for start, stop in cluster_ranges(e):
            ours = u @ full.states[:, start:stop]; qs = v[:, start:stop]
            # Complete clustered eigenspaces; no fitted phases or selected columns.
            check(metrics, f'eigenspace.{start}.{stop}', ours @ ours.conj().T, qs @ qs.conj().T, 2e-8)
        check(metrics, 'full_residual', np.linalg.norm(hm @ full.states-full.states*full.energies, axis=0), np.zeros(dim), 2e-11)
        if iterative:
            if 5*low_energy.matrix_free_working_count(2, solver='adaptive') > dim:
                partial_status = 'inapplicable_native_block_size'
            else:
                partial = low_energy.solve_matrix_free(doc, initial_count=2, minimum_count=ground_count+1,
                    max_count=max(6, ground_count+2), memory_bytes=2**30, tolerance=1e-9,
                    max_iterations=200, seed=7000+spec['seed'], independent_starts=2,
                    subspace_tolerance=1e-5, solver='adaptive', subspace_max_basis=dim)
                np.savez(out/'partial.npz', energies=partial.energies, states=partial.states)
                (out/'partial.json').write_text(json.dumps(partial.summary(), indent=2)+'\n')
                partial_status = 'computed'
                if len(partial.energies) < ground_count+1:
                    # A deliberately forced iterative route can reach its
                    # native block ceiling on a tiny space. It must explicitly
                    # remain unresolved. It is not counted as spectral recovery.
                    if (partial.window['status'] != 'unresolved' or
                            partial.window['reason'] != 'matrix_free_method_window_limit' or
                            partial.quality['coverage'] != 'unresolved' or partial.window['allocated_candidates']):
                        raise AssertionError('Missing ground states presented as an accepted manifold')
                    partial_status = 'unresolved_native_window_limit'
                    from autotqft.realization.numerical_program import method_request
                    request = method_request(doc, {'memory_bytes': 2**30, 'quality_tolerance': 1e-9,
                        'low_energy': {'dense_pilot_max_dimension': 256, 'initial_count': 2,
                                       'max_count': 6, 'memory_bytes': 2**30}})
                    if request['method'] != 'complete_dense_reference':
                        raise AssertionError('Ordinary tiny-space selection did not choose the full solver')
                check(metrics, 'partial_spectrum', partial.energies, e[:len(partial.energies)], 2e-7)
                if partial_status == 'computed':
                    p = u @ partial.states[:, :ground_count]; g = v[:, :ground_count]
                    check(metrics, 'partial_ground_leakage', np.linalg.norm(p-g @ (g.conj().T @ p)), 0., 1e-5)
        # All dense columns and deliberate complex parity-resolved/mixed probes.
        rng = np.random.default_rng(8000+spec['seed'])
        probes = rng.normal(size=(dim, 3))+1j*rng.normal(size=(dim, 3))
        graded = family in ('spinless_fermion', 'spinful_fermion')
        if graded:
            odd = np.array([int(k).bit_count() % 2 for k in b.states], dtype=bool)
            probes[odd, 0] = 0; probes[~odd, 1] = 0
        probes /= np.linalg.norm(probes, axis=0)
        frame = np.column_stack([full.states, u.T @ probes]); native = u @ frame
        arrays['probe_states'] = frame
        check(metrics, 'complex_inner_products', frame.conj().T @ frame, native.conj().T @ native)
        if error(frame.T @ frame, frame.conj().T @ frame) < .1: raise AssertionError('Conjugation mutant undetected')
        physical_regions = [[0], [0, n-1], list(range(max(1, n//2)))]
        regions = []
        for physical in physical_regions:
            r = sorted(order.index(i) for i in physical)
            if r not in regions: regions.append(r)
        entropy = observables.ordinary_entanglement(full, [dim], regions=regions)
        (out/'entropy.json').write_text(json.dumps(entropy, indent=2)+'\n')
        for ri, region in enumerate(regions):
            physical = tuple(order[i] for i in region)
            complement = tuple(i for i in order if i not in physical)
            ab = mapping(family, physical+complement, spec['cutoff'])
            da = int(round(dim**(len(region)/n)))
            ua = mapping(family, tuple(range(len(region))), spec['cutoff'])
            c = observables.subsystem_columns(model, frame, region)
            independent = (ab.T @ native).reshape(da, -1, frame.shape[1])
            check(metrics, f'factorization.{ri}', c, independent, 2e-12)
            rho = np.einsum('abk,cbk->kac', c, c.conj())
            arrays[f'rho_{ri}'] = rho
            for col in range(frame.shape[1]):
                # QuSpin orders spinful modes all-up then all-down inside each
                # subsystem; the creation-defined ua includes this convention.
                sub = (list(physical), list(physical)) if family == 'spinful_fermion' else list(physical)
                qs = b.ent_entropy(native[:, col], sub_sys_A=sub, density=False,
                    subsys_ordering=False, enforce_pure=True, return_rdm='A')
                resolved = not graded or np.sqrt(min(np.linalg.norm(native[odd, col])**2,
                                                     np.linalg.norm(native[~odd, col])**2)) <= 1e-9
                if resolved:
                    check(metrics, f'physical_rdm.{ri}.{col}', rho[col], ua.T @ qs['rdm_A'] @ ua, 2e-10)
                if col < dim:
                    row = entropy['regions'][ri]['states'][col]
                    if graded and not resolved:
                        if row['entropy_nats'] is not None: raise AssertionError('Mixed parity physical entropy')
                        row = row['schmidt_diagnostic']
                    p = np.linalg.svd(independent[:, :, col], compute_uv=False)**2; p /= p.sum()
                    positive = p > 0
                    check(metrics, f'schmidt.{ri}.{col}', row['schmidt_probabilities'], p)
                    check(metrics, f'entropy.{ri}.{col}', row['entropy_nats'], -np.dot(p[positive], np.log(p[positive])))
                    if resolved: check(metrics, f'quspin_entropy.{ri}.{col}', row['entropy_nats'], float(qs['Sent_A']))
            g = u @ full.states[:, :ground_count]
            mixed = g @ g.conj().T/ground_count
            sub = (list(physical), list(physical)) if family == 'spinful_fermion' else list(physical)
            qs = b.partial_trace(mixed, sub_sys_A=sub, subsys_ordering=False, return_rdm='A', enforce_pure=False)
            check(metrics, f'ground_mixture_rdm.{ri}', ua.T @ np.asarray(qs).reshape(da, da) @ ua,
                  rho[:ground_count].sum(axis=0)/ground_count)
        # Ordered non-Hermitian words include same-site and crossed-site products.
        if family == 'spinful_fermion':
            words = [[('ud', 0), ('u', n-1)], [('dd', 0), ('d', n-1)],
                     [('ud', 0), ('dd', n-1)], [('ud', 0), ('d', n-1)],
                     [('nu', 0), ('nd', n-1)], [('d', 0), ('u', 0)],
                     [('d', n-1), ('u', 0)]]
            words += [[('ud', 0), *[('p', i) for i in range(1, n-1)], ('d', n-1)]]
        elif family in ('spinless_fermion', 'hardcore_boson', 'boson'):
            words = [[('ad', 0), ('a', n-1)], [('ad', 0), ('ad', n-1)],
                     [('n', 0), ('n', n-1)], [('a', 0), ('ad', 0)]]
            words += [[('ad', 0), *[('p', i) for i in range(1, n-1)], ('a', n-1)]]
        else:
            words = [[('plus', 0), ('minus', n-1)], [('z', 0), ('z', n-1)],
                     [('x', 0), ('y', n-1)], [('plus', 0), ('minus', 0)]]
            words += [[('z', 0), *[('rz', i) for i in range(1, n-1)], ('z', n-1)]]
        small = frame[:, :max(ground_count+1, 3)]; sn = u @ small
        for wi, word in enumerate(words):
            opdoc = document(spec, axes, [term(1, *word)])
            own = exact_action(opdoc)
            _, oq = external(spec, [term(1, *word)])
            check(metrics, f'word_action.{wi}', own, u.T @ oq @ u, 2e-12)
            check(metrics, f'word_transitions.{wi}', small.conj().T @ own @ small, sn.conj().T @ oq @ sn)
            action = matrix_free.compile_operator(opdoc, memory_bytes=2**30)
            check(metrics, f'word_matrix_free.{wi}', action @ small, own @ small)
            check(metrics, f'word_adjoint.{wi}', action.H @ small, own.conj().T @ small)
            left = exact_action(document(spec, axes, [term(1, word[0])]))
            right = exact_action(document(spec, axes, [term(1, *word[1:])]))
            _, lq = external(spec, [term(1, word[0])]); _, rq = external(spec, [term(1, *word[1:])])
            def connected(l, r, w):
                return np.trace(w.conj().T @ l @ r @ w)/w.shape[1] - (
                    np.trace(w.conj().T @ l @ w)*np.trace(w.conj().T @ r @ w)/w.shape[1]**2)
            check(metrics, f'connected.{wi}', connected(left, right, small), connected(lq, rq, sn))
            operands = [{'factor_index': order.index(site), 'operator': op} for op, site in word]
            measured = observables.product_diagnostics(full, [1, ground_count],
                products=[{'operators': operands, 'connected_split': 1}], memory_bytes=2**30)
            for row in measured['products'][0]['prefixes']:
                q = row['q']; g = u @ full.states[:, :q]
                decode = lambda r: np.asarray(r['real'])+1j*np.asarray(r['imaginary'])
                check(metrics, f'public_product.{wi}.{q}', decode(row['projected_matrix']), g.conj().T @ oq @ g)
                check(metrics, f'public_connected.{wi}.{q}', decode(row['connected_over_subspace']), connected(lq, rq, g))
            arrays[f'word_{wi}'] = own
        return {'family': family, 'dimension': dim, 'ground_count': ground_count,
                'complete_state_columns': dim, 'regions': len(regions),
                'partial_status': partial_status, 'metrics': metrics}
    finally:
        np.savez(out/'arrays.npz', **arrays)
        (out/'comparison.json').write_text(json.dumps({'metrics': metrics, 'partial_status': partial_status}, indent=2)+'\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--families', nargs='+', choices=FAMILIES, default=FAMILIES)
    parser.add_argument('--seeds', nargs='+', type=int, default=[0])
    parser.add_argument('--threads', type=int, default=matrix_free.execution_threads())
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--cutoffs', nargs='+', type=int, default=[2, 3])
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    configurations = [([3], [0], 'real')] if args.pilot else [
        ([3], [0], 'real'), ([3], [0], 'complex'), ([3], [0], 'degenerate'),
        ([2, 2], [0, 1], 'real'), ([2, 2], [1, 0], 'real'),
        ([2, 2], [0, 1], 'complex'), ([2, 2], [1, 0], 'complex'),
        ([2, 2], [0, 1], 'degenerate'), ([2, 2], [1, 0], 'degenerate')]
    records = []; started = time.monotonic()
    if args.threads < 1 or any(c < 1 for c in args.cutoffs):
        parser.error('Use positive threads and tested occupation cutoffs.')
    if any(len(v) != len(set(v)) for v in (args.families, args.seeds, args.cutoffs)):
        parser.error('Repeated settings would collide with immutable output names.')
    cases = [(family, seed, cutoff, shape, axes, variant)
             for family in args.families for seed in args.seeds
             for cutoff in (args.cutoffs if family == 'boson' else [2])
             for shape, axes, variant in configurations]
    count = len(cases)
    with threadpool_limits(args.threads):
        pools = threadpool_info()
        for family, seed, cutoff, shape, axes, variant in cases:
            name = f'{family}-c{cutoff}-s{seed}-{len(shape)}d-{variant}-a'+''.join(map(str, axes))
            print(json.dumps({'phase': 'case_start', 'case': name, 'completed': len(records), 'total': count}), flush=True)
            out = args.output/name; out.mkdir()
            begin = time.monotonic()
            try:
                result = qualify(specification(family, shape, variant, seed, cutoff), axes, out,
                                 iterative=not args.pilot)
                result.update(case=name, status='passed')
            except Exception:
                result = {'case': name, 'status': 'failed', 'traceback': traceback.format_exc()}
            result['elapsed_seconds'] = time.monotonic()-begin
            (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
            records.append(result)
            print(json.dumps({'phase': 'case_return', 'case': name, 'status': result['status'],
                              'elapsed_seconds': result['elapsed_seconds'], 'completed': len(records), 'total': count}), flush=True)
    report = {'status': 'passed' if all(r['status'] == 'passed' for r in records) else 'failed',
              'cases': records, 'elapsed_seconds': time.monotonic()-started, 'threads': args.threads,
              'threadpools': pools, 'versions': {'numpy': np.__version__, 'scipy': scipy.__version__, 'quspin': quspin.__version__},
              'driver_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'standardized': True,
              'complete_spectrum_cases': sum(r['status'] == 'passed' for r in records),
              'iterative_ground_recoveries': sum(r.get('partial_status') == 'computed' for r in records),
              'unresolved_iterative_windows': sum(r.get('partial_status') == 'unresolved_native_window_limit' for r in records),
              'native_initial_size_inapplicable': sum(r.get('partial_status') == 'inapplicable_native_block_size' for r in records),
              'source_sha256': {str(p.relative_to(Path(__file__).parents[1])): hashlib.sha256(p.read_bytes()).hexdigest()
                               for folder in ('lattice', 'realization')
                               for p in sorted((Path(__file__).parents[1]/folder).glob('*.py'))}}

    (args.output/'report.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps({k: v for k, v in report.items() if k not in ('cases', 'source_sha256', 'threadpools')}), flush=True)
    raise SystemExit(0 if report['status'] == 'passed' else 1)


if __name__ == '__main__':
    main()
