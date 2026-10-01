"""Ordinary lattice momenta combined with exact diagonal conserved charges.

The finite translation group acts on the geometry-owned product coordinates,
with graded signs. Character projectors count and construct disjoint normalized
orbits. This is a Hamiltonian representation, never an eigensolver or a choice
of physical ground sector. Magnetic translations need their own physical action.
"""

from copy import deepcopy
from itertools import product
import math
import time

import numpy as np
from scipy import sparse
import sympy as sp

from autotqft.realization import conserved_sectors, observables
from autotqft.realization.dense_reference import ReferenceUnavailable, check_numeric_hermiticity
from autotqft.realization.numerical_precision import double_array


def _emit(operator, phase, **values):
    if operator.observer is not None:
        try:
            operator.observer({'phase': phase, **values})
        except Exception:
            pass


def diagonal_selection(selection, dimensions):
    """Physical support of a momentum sector; neutral charge means all states."""
    charges, label = selection['charges'], selection['label']
    return {'charges': charges, 'label': label} if charges else {
        'charges': [{'kind': 'sum', 'local_values': [[0]*d for d in dimensions]}], 'label': [0]}


def _definition(operator, selection):
    if not isinstance(selection, dict) or set(selection) != {'charges', 'label', 'translation'}:
        raise ValueError('Joint sectors need charges, label and translation.')
    t = selection['translation']
    geometry = operator.model.geometry
    if (not isinstance(t, dict) or set(t) != {'axes', 'momenta'} or
            not isinstance(t['axes'], list) or not t['axes'] or
            any(type(a) is not int or not 0 <= a < geometry.dimension for a in t['axes']) or
            sorted(set(t['axes'])) != t['axes'] or
            any(not geometry.periodic[a] for a in t['axes']) or
            not isinstance(t['momenta'], list) or len(t['axes']) != len(t['momenta']) or
            any(type(k) is not int or not 0 <= k < geometry.shape[a] for a, k in zip(t['axes'], t['momenta'])) or
            not isinstance(selection['charges'], list) or not isinstance(selection['label'], list) or
            len(selection['charges']) != len(selection['label'])):
        raise ValueError('Declare distinct periodic axes and integer momenta modulo their periods.')
    periods = tuple(geometry.shape[a] for a in t['axes'])
    elements = list(product(*(range(n) for n in periods)))
    orders = []
    for g in elements:
        shift = dict(zip(t['axes'], g))
        order = [geometry.index[(tuple((x-shift.get(a, 0)) % geometry.shape[a]
                                       for a, x in enumerate(cell)), basis)]
                 for cell, basis in geometry.factors]
        if any(operator.model.assignment[i] != operator.model.assignment[j] for i, j in enumerate(order)):
            raise ValueError('Translation must preserve each declared local space.')
        orders.append(order)
    diagonal = diagonal_selection(selection, operator.dimensions)
    counted = conserved_sectors.select(operator, **diagonal, memory_bytes=operator.memory_bytes,
                                       enumerate_indices=False)
    proofs = []
    for axis, period in enumerate(periods):
        g = tuple(int(a == axis) % p for a, p in enumerate(periods))
        order = orders[elements.index(g)]
        if any(c['local_values'][i] != c['local_values'][j]
               for c in diagonal['charges'] for i, j in enumerate(order)):
            raise ValueError('The selected diagonal charges must commute with translations.')
        proofs.append(operator.check_factor_permutation(order))
    return periods, elements, orders, counted, proofs


def _trace(operator, selection, order):
    """Exact signed character of a graded permutation at fixed charges."""
    charges, label = selection['charges'], tuple(selection['label'])
    neutral = tuple(0 if c['kind'] == 'sum' else 1 for c in charges)
    table, unseen = {neutral: 1}, set(range(len(order)))
    while unseen:
        cycle, i = [], min(unseen)
        while i in unseen:
            unseen.remove(i)
            cycle.append(i)
            i = order[i]
        local = operator.model.spaces[operator.model.assignment[cycle[0]]]
        following = {}
        for digit in range(local.dimension):
            values = tuple(sum(c['local_values'][a][digit] for a in cycle) if c['kind'] == 'sum'
                           else math.prod(c['local_values'][a][digit] for a in cycle) for c in charges)
            sign = local.parities[digit]**(len(cycle)-1)
            for key, count in table.items():
                new = tuple(a+b if c['kind'] == 'sum' else a*b for a, b, c in zip(key, values, charges))
                following[new] = following.get(new, 0)+sign*count
        table = following
    return table.get(label, 0)


def count(operator, selection):
    """Count every momentum at selected charges without enumerating states."""
    periods, elements, orders, counted, proofs = _definition(operator, selection)
    traces = [_trace(operator, selection, order) for order in orders]
    modulus = math.lcm(*periods)
    x = sp.Symbol('x')
    cyclotomic = sp.Poly(sp.cyclotomic_poly(modulus, x), x, domain=sp.ZZ)
    dimensions = {}
    for k in elements:
        coefficients = {}
        for g, trace in zip(elements, traces):
            power = (-sum(a*b*(modulus//p) for a, b, p in zip(k, g, periods))) % modulus
            coefficients[(power,)] = coefficients.get((power,), 0)+trace
        remainder = sp.rem(sp.Poly.from_dict(coefficients, x, domain=sp.ZZ), cyclotomic)
        if remainder.degree() > 0 or int(remainder.nth(0)) % len(elements):
            raise AssertionError('Translation character projector has a nonintegral dimension.')
        dimension = int(remainder.nth(0))//len(elements)
        if dimension < 0:
            raise AssertionError('Translation character projector has negative dimension.')
        dimensions[k] = dimension
    if sum(dimensions.values()) != counted['selected_dimension']:
        raise AssertionError('Momentum dimensions do not cover the complete selected charge space.')
    return {'dimension': dimensions[tuple(selection['translation']['momenta'])],
        'physical_dimension': counted['selected_dimension'], 'momentum_dimensions': dimensions,
        'charge_dimensions': counted['sector_dimensions'], 'invariance': counted['charges'],
        'translation_invariance': proofs, 'periods': periods, 'elements': elements, 'orders': orders,
        'method': 'exact_graded_cycle_characters_and_cyclotomic_integer_projection'}


def representative_transition_bound(operator, selection, counted):
    """Count pre-cancellation row entries on all translation orbits exactly.

    If the integer local row-count function is translation invariant, weighted
    Burnside counting gives its sum over orbit representatives. Every momentum
    uses a subset of these orbits. Otherwise retain the general row-fanout
    bound; no statistical sparsity or division by a typical orbit size is used.
    """
    profiles = {}
    for _, factors, _ in operator.terms:
        coefficient, parts = 1, []
        for axis, matrix in factors:
            weights = tuple(int(v) for v in np.count_nonzero(matrix, axis=1))
            divisor = math.gcd(*weights)
            if not divisor:
                coefficient = 0
                break
            coefficient *= divisor
            weights = tuple(v//divisor for v in weights)
            if any(v != 1 for v in weights):
                parts.append((axis, weights))
        key = tuple(parts)
        profiles[key] = profiles.get(key, 0)+coefficient
    profiles = {k: v for k, v in profiles.items() if v}
    for order in counted['orders']:
        destination = {old: new for new, old in enumerate(order)}
        moved = {tuple(sorted((destination[a], w) for a, w in key)): value for key, value in profiles.items()}
        if moved != profiles:
            return None
    charges, target = selection['charges'], tuple(selection['label'])
    neutral = tuple(0 if c['kind'] == 'sum' else 1 for c in charges)
    total, cache = 0, {}
    for order in counted['orders']:
        cycles, unseen = [], set(range(len(order)))
        while unseen:
            cycle, i = [], min(unseen)
            while i in unseen:
                unseen.remove(i)
                cycle.append(i)
                i = order[i]
            cycles.append(cycle)
        for key, coefficient in profiles.items():
            factors = dict(key)
            descriptors = []
            for cycle in cycles:
                local = []
                for digit in range(operator.dimensions[cycle[0]]):
                    value = tuple(sum(c['local_values'][a][digit] for a in cycle) if c['kind'] == 'sum' else
                                  math.prod(c['local_values'][a][digit] for a in cycle) for c in charges)
                    weight = math.prod(factors[a][digit] for a in cycle if a in factors)
                    local.append((value, weight))
                descriptors.append(tuple(local))
            descriptor = tuple(sorted(descriptors))
            if descriptor not in cache:
                table = {neutral: 1}
                for local in descriptor:
                    following = {}
                    for contribution, weight in local:
                        if not weight:
                            continue
                        for previous, number in table.items():
                            new = tuple(a+b if c['kind'] == 'sum' else a*b
                                        for a, b, c in zip(previous, contribution, charges))
                            following[new] = following.get(new, 0)+weight*number
                    table = following
                cache[descriptor] = table.get(target, 0)
            total += coefficient*cache[descriptor]
    if total % len(counted['orders']):
        raise AssertionError('Invariant weighted Burnside count is not integral.')
    return total//len(counted['orders'])


def storage_estimate(operator, selection, *, counted=None):
    """Structural upper estimate, including physical state reconstruction later."""
    from autotqft.realization import product_indices
    counted = count(operator, selection) if counted is None else counted
    n, d = counted['dimension'], counted['physical_dimension']
    if not n:
        raise ValueError('The requested joint momentum sector is empty.')
    fanout = sum(math.prod(int(np.max(np.count_nonzero(m, axis=1))) for _, m in factors)
                 for _, factors, _ in operator.terms)
    transitions = n*fanout
    weighted = representative_transition_bound(operator, selection, counted) if 'orders' in counted else None
    if weighted is not None:
        transitions = min(transitions, weighted)
    matrix = 24*min(n*n, transitions)+8*(n+1)
    # CSR pieces, their concatenation, conjugate-pair validation, and one
    # separately centered matrix. Bounded COO chunks do not retain all terms.
    basis = 160*d+128*n+6*product_indices.storage_bytes(operator.shape[0], d)
    chunk = min(n, 8192)
    assembly = 128*2**20+operator.local_matrix_bytes+basis+max(6*matrix, 2*matrix+96*chunk*fanout)
    return {'dimension': n, 'physical_dimension': d, 'transition_entries_upper_bound': transitions,
        'matrix_bytes_upper_bound': matrix, 'basis_workspace_bytes': basis,
        'estimated_peak_bytes': assembly, 'reconstruction_bytes_per_state': 32*d,
        'weighted_orbit_transition_bound': weighted,
        'method': 'momentum_representative_rows_bounded_coo_and_physical_support'}


class OrbitBasis:
    def __init__(self, operator, selection, counted, *, memory_bytes):
        started = time.monotonic()
        self.counted = counted
        d = counted['physical_dimension']
        _emit(operator, 'translation_basis_start', physical_dimension=d, dimension=counted['dimension'])
        diagonal = diagonal_selection(selection, operator.dimensions)
        selected = conserved_sectors.select(operator, **diagonal, memory_bytes=memory_bytes)
        self.indices = selected['sectors'][tuple(diagonal['label'])]
        representative = np.arange(d, dtype=np.int64)
        # Repeated minima along every cyclic generator find the full orbit;
        # the generators commute as actual graded physical permutations.
        for a, period in enumerate(counted['periods']):
            g = tuple(int(a == b) % p for b, p in enumerate(counted['periods']))
            order = counted['orders'][counted['elements'].index(g)]
            mapped, _ = observables.factor_permutation_indices(operator.model, self.indices, order, graded=False)
            positions = np.searchsorted(self.indices, mapped)
            if np.any(positions >= d) or not np.array_equal(self.indices[positions], mapped):
                raise AssertionError('Translation left the exact diagonal sector.')
            for _ in range(period-1):
                representative = np.minimum(representative, representative[positions])
            _emit(operator, 'translation_basis_orbits', completed=a+1, total=len(counted['periods']))
        reps, inverse, sizes = np.unique(representative, return_inverse=True, return_counts=True)
        del representative
        modulus = math.lcm(2, *counted['periods'])
        codes = np.full(d, -1, np.int64)
        valid = np.ones(len(reps), np.bool_)
        k = selection['translation']['momenta']
        for ordinal, (g, order) in enumerate(zip(counted['elements'], counted['orders']), 1):
            mapped, signs = observables.factor_permutation_indices(operator.model, self.indices[reps], order)
            positions = np.searchsorted(self.indices, mapped)
            power = -sum(a*b*(modulus//p) for a, b, p in zip(k, g, counted['periods']))
            proposed = (power+(signs == -1)*(modulus//2)) % modulus
            valid &= (codes[positions] == -1) | (codes[positions] == proposed)
            codes[positions] = proposed
            _emit(operator, 'translation_basis_characters', completed=ordinal, total=len(counted['elements']))
        if np.any(codes < 0) or int(valid.sum()) != counted['dimension']:
            raise AssertionError('Orbit construction disagrees with exact character dimensions.')
        lookup = np.full(len(reps), -1, np.int64)
        lookup[valid] = np.arange(int(valid.sum()), dtype=np.int64)
        self.columns = lookup[inverse]
        self.representatives = self.indices[reps[valid]]
        self.sizes = sizes[valid]
        # Exactly real characters retain real arithmetic. Other momenta are
        # an explicitly complex basis change, even when physical H is real.
        real = all((2*a) % p == 0 for a, p in zip(k, counted['periods']))
        roots = np.cos(2*np.pi*np.arange(modulus, dtype=np.float64)/modulus) if real else np.exp(
            2j*np.pi*np.arange(modulus, dtype=np.float64)/modulus)
        if real:
            roots = np.where(np.arange(modulus) == 0, 1., -1.)
        else:
            roots[0], roots[modulus//2] = 1., -1.
            if modulus % 4 == 0:
                roots[modulus//4], roots[3*modulus//4] = 1j, -1j
        self.amplitudes = roots[codes]/np.sqrt(sizes[inverse].astype(np.float64))
        self.amplitudes[self.columns < 0] = 0
        self.real = real
        from autotqft.realization import product_indices
        self.bytes = (sum(a.nbytes for a in (self.columns, self.sizes, self.amplitudes)) +
            product_indices.storage_bytes(operator.shape[0], len(self.indices)+len(self.representatives)))
        _emit(operator, 'translation_basis_return', physical_dimension=d, dimension=len(self.sizes),
              elapsed_seconds=time.monotonic()-started)

    def expand(self, states):
        states = double_array(states, 'Momentum state coordinates')
        if states.ndim != 2 or len(states) != len(self.sizes) or not np.all(np.isfinite(states)):
            raise ValueError('Use finite state columns in the selected momentum basis.')
        result = np.zeros((len(self.indices), states.shape[1]), dtype=np.result_type(states.dtype, self.amplitudes.dtype))
        for first in range(0, len(self.indices), 8192):
            last = min(len(self.indices), first+8192)
            columns = self.columns[first:last]
            valid = columns >= 0
            result[first:last][valid] = self.amplitudes[first:last][valid, None]*states[columns[valid]]
        return result

    def compress(self, states):
        states = double_array(states, 'Physical momentum state coordinates')
        if states.ndim != 2 or len(states) != len(self.indices) or not np.all(np.isfinite(states)):
            raise ValueError('Use finite columns on the original physical support.')
        result = np.zeros((len(self.sizes), states.shape[1]), dtype=np.result_type(states.dtype, self.amplitudes.dtype))
        valid = self.columns >= 0
        for column in range(states.shape[1]):
            np.add.at(result[:, column], self.columns[valid], self.amplitudes[valid].conj()*states[valid, column])
        return result


def _matrix(operator, basis, plan, memory_bytes):
    started = time.monotonic()
    n = len(basis.sizes)
    _emit(operator, 'translation_matrix_start', dimension=n)
    pieces, transitions = [], 0
    max_row_contributions = 0
    for first in range(0, n, 8192):
        last = min(n, first+8192)
        rows, columns, values = [], [], []
        row_contributions = np.zeros(last-first, np.int64)
        for selected, physical, amplitudes in operator.sparse_row_entries(
                basis.representatives[first:last], memory_bytes=memory_bytes):
            positions = np.searchsorted(basis.indices, physical)
            inside = positions < len(basis.indices)
            inside[inside] &= basis.indices[positions[inside]] == physical[inside]
            selected, positions, amplitudes = selected[inside], positions[inside], amplitudes[inside]
            destination = basis.columns[positions]
            valid = destination >= 0
            rows.append(selected[valid])
            np.add.at(row_contributions, selected[valid], 1)
            columns.append(destination[valid])
            # Read H on representative rows. Orbit covariance supplies the
            # remaining rows: sqrt(|orbit_a|) H[rep_a,j] Q[j,b].
            values.append(amplitudes[valid]*np.sqrt(basis.sizes[first+selected[valid]])*
                          basis.amplitudes[positions[valid]])
        transitions += sum(len(v) for v in values)
        max_row_contributions = max(max_row_contributions, int(row_contributions.max(initial=0)))
        block = sparse.coo_array((np.concatenate(values), (np.concatenate(rows), np.concatenate(columns))),
                                  shape=(last-first, n)).tocsr() if values else sparse.csr_array((last-first, n), dtype=operator.dtype)
        block.sum_duplicates()
        block.eliminate_zeros()
        pieces.append(block)
        _emit(operator, 'translation_matrix_rows', completed=last, total=n, transition_entries=transitions)
    matrix = sparse.vstack(pieces, format='csr')
    del pieces
    # A = diag(sqrt(orbit_size)) R H Q. Q has disjoint, normalized
    # columns; the representative-row extraction can amplify its floating
    # phase/normalization and accumulation errors by sqrt(max orbit size).
    # A row's actual addends bound every entry's accumulation length, including
    # several local transitions from one term. Product depth counts only the
    # compiled factors. Keep the sum of local Frobenius-product norm bounds:
    # cancellation in the assembled matrix cannot reduce the rounding scale.
    # scientific-ref:Higham_floating_summation@1993
    max_factor_count = max((len(factors) for _, factors, _ in operator.terms), default=0)
    orbit_amplification = math.sqrt(int(max(basis.sizes)))
    # The parent conversion estimate is added once by SectorOperator; include
    # its possible further amplification by D R here. This remains a numerical
    # sensitivity estimate, not a certified enclosure. Pair averaging is separate.
    projection_roundoff = float(128*np.finfo(np.float64).eps*operator.norm_bound*
        (1+max_row_contributions+max_factor_count)*orbit_amplification +
        (orbit_amplification-1)*operator.conversion_error)
    allowance = math.sqrt(n)*(2*operator.conversion_error+2*projection_roundoff)
    real = basis.real and operator.dtype.kind == 'f'
    checks = check_numeric_hermiticity(matrix, roundoff_allowance=allowance, exact_real=real)
    correction = checks['hermiticity_frobenius_error']/2
    matrix = (matrix+matrix.conj().T)*.5
    if real:
        correction += checks['imaginary_frobenius_norm']
        matrix = matrix.real.astype(np.float64)
    from autotqft.realization.numerical_precision import real_numeric_matrix
    matrix, imaginary_error = real_numeric_matrix(matrix, physical_imaginary=not real)
    correction += imaginary_error
    _emit(operator, 'translation_matrix_return', dimension=n, nnz=matrix.nnz, elapsed_seconds=time.monotonic()-started)
    return matrix.tocsr(), {**plan, 'nnz': matrix.nnz, 'transition_entries': transitions,
        'pairing_correction_frobenius': correction, 'raw_numeric_checks': checks,
        'projection_roundoff_operator_norm_estimate': projection_roundoff,
        'maximum_row_contributions': max_row_contributions,
        'maximum_local_factor_count': max_factor_count}


class TranslationOperator(conserved_sectors.SectorOperator):
    """Sparse Hermitian momentum block; retained states expand to physical rows."""

    def __init__(self, parent, matrix, basis, evidence, cost):
        super().__init__(parent, matrix, basis.indices, evidence, cost)
        self.orbits = basis
        from autotqft.realization import product_indices
        self.local_matrix_bytes += basis.bytes-product_indices.storage_bytes(parent.shape[0], len(basis.indices))

    def centered(self):
        parent, origin = self.parent.centered()
        if parent is self.parent:
            return self, origin
        if not hasattr(self, '_centered_action'):
            plan = storage_estimate(parent, self.sector['selection'], counted=self.orbits.counted)
            matrix, cost = _matrix(parent, self.orbits, plan, self.memory_bytes)
            self._centered_action = TranslationOperator(parent, matrix, self.orbits, self.sector, cost)
        return self._centered_action, origin

    def physical_states(self, states):
        return self.orbits.expand(states)

    def solver_states(self, states):
        return self.orbits.compress(states)


def prepare(operator, selection, *, memory_bytes):
    counted = count(operator, selection)
    plan = storage_estimate(operator, selection, counted=counted)
    try:
        basis = OrbitBasis(operator, selection, counted, memory_bytes=memory_bytes)
        matrix, cost = _matrix(operator, basis, plan, memory_bytes)
    except Exception as exc:
        _emit(operator, 'translation_preparation_failure', reason=str(exc))
        raise
    evidence = {'selection': deepcopy(selection), 'invariance': counted['invariance'] if selection['charges'] else [],
        'translation_invariance': counted['translation_invariance'], 'dimension': counted['dimension'],
        'physical_coordinate_count': counted['physical_dimension'], 'full_dimension': operator.shape[0],
        'accounted_charge_dimension': sum(counted['charge_dimensions'].values()),
        'momentum_dimensions': [{'momenta': list(k), 'dimension': d} for k, d in counted['momentum_dimensions'].items()],
        'basis_convention': 'T_axis eigenvalue exp(+2*pi*i*momentum/period); minimum-index orbit representative has positive amplitude',
        'arithmetic': 'real character in physical real basis' if basis.real and operator.dtype.kind == 'f' else
                      'complex Hermitian action in explicit momentum character basis',
        'scope': 'explicitly selected conserved sector; other sectors are unsolved'}
    return TranslationOperator(operator, matrix, basis, evidence, cost)
