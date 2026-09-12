"""Verified diagonal-charge sectors in the one physical product ordering.

Sector restriction is an ordinary sparse Hamiltonian representation. It does
not choose a physical filling, omit other sectors from a global claim, or add
an eigensolver. Callers use the existing qualified Hermitian libraries.
"""

from itertools import product
import math

import numpy as np
from scipy import sparse

from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.numerical_precision import double_array


def select(operator, charges, label, *, memory_bytes):
    """Enumerate one requested additive-charge/parity sector directly.

    Exact suffix charge counts prune incompatible product prefixes. Memory
    follows the selected sector and the charge-count tables, not the full
    product dimension. No other sector is solved or implicitly discarded from
    a global ground-state claim. The returned indices retain the original order.
    """
    if not isinstance(charges, list) or not charges or len(label) != len(charges) or any(type(v) is not int for v in label):
        raise ValueError('Supply explicit charges and one exact target label per charge.')
    n, dimensions = operator.shape[0], operator.dimensions
    if n-1 > np.iinfo(np.int64).max:
        raise ReferenceUnavailable('Physical product indices exceed the int64 representation.')
    evidence = []
    for charge in charges:
        if not isinstance(charge, dict) or set(charge) != {'kind', 'local_values'}:
            raise ValueError('Each charge needs kind and local_values.')
        proof = operator.check_diagonal_charge(**charge)
        if charge['kind'] == 'product' and any(v not in (-1, 1) for local in charge['local_values'] for v in local):
            raise ReferenceUnavailable('Direct sector generation supports additive integer charges and product parity gradings.')
        evidence.append(proof)
    neutral = tuple(0 if c['kind'] == 'sum' else 1 for c in charges)
    tables = [None]*len(dimensions)+[{neutral: 1}]
    entries, estimate = 1, 128*2**20
    for axis in reversed(range(len(dimensions))):
        table = {}
        for digit in range(dimensions[axis]):
            local = [c['local_values'][axis][digit] for c in charges]
            for suffix, count in tables[axis+1].items():
                key = tuple(a+b if c['kind'] == 'sum' else a*b for a, b, c in zip(local, suffix, charges))
                table[key] = table.get(key, 0)+count
            estimate = 128*2**20 + (entries+len(table))*512*(1+len(charges))
            if estimate > memory_bytes:
                raise ReferenceUnavailable('Exact charge-count tables exceed the sector memory allocation.')
        tables[axis] = table
        entries += len(table)
    label = tuple(label)
    selected = tables[0].get(label, 0)
    estimate += 8*selected
    if estimate > memory_bytes:
        raise ReferenceUnavailable('Selected physical indices exceed the sector memory allocation.')
    if not selected:
        raise ValueError('The requested charge sector is empty.')
    rows = np.empty(selected, np.int64)
    written = 0
    def visit(axis, needed, prefix):
        nonlocal written
        if axis == len(dimensions):
            rows[written] = prefix
            written += 1
            return
        for digit in range(dimensions[axis]):
            local = [c['local_values'][axis][digit] for c in charges]
            remaining = tuple(a-b if c['kind'] == 'sum' else a*b for a, b, c in zip(needed, local, charges))
            if tables[axis+1].get(remaining, 0):
                visit(axis+1, remaining, prefix+digit*operator.strides[axis])
    visit(0, label, 0)
    if written != selected or sum(tables[0].values()) != n:
        raise AssertionError('Exact sector generation did not preserve complete dimension accounting.')
    rows.flags.writeable = False
    return {'sectors': {label: rows}, 'charges': evidence, 'full_dimension': n,
            'accounted_dimension': selected, 'sector_dimensions': tables[0],
            'estimated_peak_bytes': estimate, 'generation_method': 'exact_suffix_charge_counts',
            'basis': 'unchanged geometry-owned product indices',
            'scope': 'one explicitly requested sector; all charge dimensions counted, other sectors unsolved'}


def partition(operator, charges, *, memory_bytes):
    """Account for every physical index under mutually diagonal exact charges."""
    if not isinstance(charges, list) or not charges:
        raise ValueError('Declare at least one diagonal charge.')
    n = operator.shape[0]
    estimate = 128*2**20+n*(64+32*len(charges))
    if estimate > memory_bytes:
        raise ReferenceUnavailable('Complete sector-index accounting exceeds its memory allocation.')
    evidence, columns = [], []
    rows = np.arange(n, dtype=np.int64)
    for charge in charges:
        if not isinstance(charge, dict) or set(charge) != {'kind', 'local_values'}:
            raise ValueError('Each charge needs kind and local_values.')
        proof = operator.check_diagonal_charge(**charge)
        maxima = [max(abs(v) for v in values) for values in charge['local_values']]
        bound = sum(maxima) if charge['kind'] == 'sum' else math.prod(max(1, value) for value in maxima)
        if bound > np.iinfo(np.int64).max or any(v > np.iinfo(np.int64).max for v in maxima):
            raise ReferenceUnavailable('Exact charge labels exceed the int64 indexing implementation.')
        values = np.zeros(n, np.int64) if charge['kind'] == 'sum' else np.ones(n, np.int64)
        for stride, dimension, local in zip(operator.strides, operator.dimensions, charge['local_values']):
            selected = np.asarray(local, np.int64)[rows//stride % dimension]
            if charge['kind'] == 'sum':
                values += selected
            else:
                values *= selected
        evidence.append(proof)
        columns.append(values)
    labels, inverse = np.unique(np.column_stack(columns), axis=0, return_inverse=True)
    # Group once; repeated N-element scans for many charge labels are avoidable.
    order = np.argsort(inverse, kind='stable')
    boundaries = np.r_[0, np.flatnonzero(np.diff(inverse[order]))+1, n]
    sectors = {}
    for label, first, last in zip(labels, boundaries[:-1], boundaries[1:]):
        indices = np.sort(order[first:last]).astype(np.int64, copy=False)
        indices.flags.writeable = False
        sectors[tuple(int(v) for v in label)] = indices
    return {'sectors': sectors, 'charges': evidence, 'full_dimension': n,
            'accounted_dimension': sum(len(indices) for indices in sectors.values()),
            'estimated_peak_bytes': estimate, 'basis': 'unchanged geometry-owned product indices'}


def sparse_block(operator, partitioned, label, *, memory_bytes):
    """Build one complete invariant block from compiled local products.

    Numeric products already contain the exact compiler's JW strings and
    Hermitian conversion. A sorted gather map avoids a full N-by-N projector
    or an N-element inverse map. The exact charge proof justifies restriction.
    """
    if partitioned['full_dimension'] != operator.shape[0]:
        raise ValueError('Sector partition has a different physical dimension.')
    # Recheck the actual H, not just a same-dimensional partition receipt.
    for charge in partitioned['charges']:
        operator.check_diagonal_charge(charge['local_values'], kind=charge['kind'])
    rows = partitioned['sectors'][tuple(label)]
    m = len(rows)
    transitions = []
    bound = 0
    for coefficient, factors, _ in operator.terms:
        tables = []
        for axis, matrix in factors:
            width = int(np.max(np.count_nonzero(matrix, axis=1)))
            columns = np.zeros((matrix.shape[0], width), np.int64)
            elements = np.zeros(columns.shape, dtype=operator.dtype)
            for i in range(matrix.shape[0]):
                nonzero = np.flatnonzero(matrix[i])
                columns[i, :len(nonzero)] = nonzero
                elements[i, :len(nonzero)] = matrix[i, nonzero]
            tables.append((axis, columns, elements))
        bound += m*math.prod(table[1].shape[1] for table in tables)
        transitions.append((coefficient, tables))
    estimate = 128*2**20 + rows.nbytes + 96*bound + 64*m
    if estimate > memory_bytes:
        raise ReferenceUnavailable('Sparse sector assembly upper estimate exceeds its memory allocation.')
    out_rows, out_columns, out_values = [], [], []
    for coefficient, tables in transitions:
        for choices in product(*(range(table[1].shape[1]) for table in tables)):
            source = rows.copy()
            amplitudes = np.full(m, coefficient, dtype=operator.dtype)
            for (axis, columns, elements), choice in zip(tables, choices):
                local = rows//operator.strides[axis] % operator.dimensions[axis]
                source += (columns[local, choice]-local)*operator.strides[axis]
                amplitudes *= elements[local, choice]
            destination = np.searchsorted(rows, source)
            inside = destination < m
            inside[inside] &= rows[destination[inside]] == source[inside]
            inside &= amplitudes != 0
            selected = np.flatnonzero(inside)
            out_rows.append(selected)
            out_columns.append(destination[selected])
            out_values.append(amplitudes[selected])
    if not out_values:
        block = sparse.csr_array((m, m), dtype=operator.dtype)
    else:
        block = sparse.coo_array((np.concatenate(out_values),
            (np.concatenate(out_rows), np.concatenate(out_columns))), shape=(m, m)).tocsr()
        block.sum_duplicates()
        block.eliminate_zeros()
    return block, {'sector_label': list(label), 'sector_dimension': m,
        'full_dimension': operator.shape[0], 'nnz': block.nnz, 'scalar_dtype': block.dtype.name,
        'estimated_peak_bytes': estimate,
        'global_coverage': 'other sectors remain required for an unrestricted lowest-k claim'}


def lift(states, indices, dimension):
    """Embed sector columns for existing physical measurements, without reordering."""
    states = double_array(states, 'Sector states')
    indices = np.asarray(indices)
    if (indices.dtype.kind not in 'iu' or indices.ndim != 1 or
            states.ndim != 2 or states.shape[0] != len(indices) or
            not np.all(np.isfinite(states)) or not len(indices) or
            np.any(indices < 0) or np.any(indices >= dimension) or np.any(indices[1:] <= indices[:-1])):
        raise ValueError('Use finite sector columns and sorted unique physical product indices.')
    full = np.zeros((dimension, states.shape[1]), dtype=states.dtype)
    full[indices] = states
    return full
