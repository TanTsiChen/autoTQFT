"""Verified diagonal-charge sectors in the one physical product ordering.

Sector restriction is an ordinary sparse Hamiltonian representation. It does
not choose a physical filling, omit other sectors from a global claim, or add
an eigensolver. Callers use the existing qualified Hermitian libraries.
"""

import math
import time

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import LinearOperator

from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.numerical_precision import double_array


def _charge_tables(dimensions, charges, memory_bytes):
    """Exact suffix cardinalities; no Hamiltonian or physical-index allocation."""
    if (not dimensions or any(type(d) is not int or d < 1 for d in dimensions) or
            not isinstance(charges, list) or not charges):
        raise ValueError('Declare finite local dimensions and diagonal charges.')
    for charge in charges:
        if (not isinstance(charge, dict) or set(charge) != {'kind', 'local_values'} or
                charge['kind'] not in {'sum', 'product'} or
                len(charge['local_values']) != len(dimensions) or
                any(len(local) != d or any(type(v) is not int for v in local)
                    for d, local in zip(dimensions, charge['local_values']))):
            raise ValueError('Supply one exact integer charge per local basis state.')
        if charge['kind'] == 'product' and any(v not in (-1, 1) for local in charge['local_values'] for v in local):
            raise ReferenceUnavailable('Direct sector generation supports additive integer charges and product parity gradings.')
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
    if sum(tables[0].values()) != math.prod(dimensions):
        raise AssertionError('Exact charge counts changed the physical denominator.')
    return tables, estimate


def select(operator, charges, label, *, memory_bytes, enumerate_indices=True):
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
        evidence.append(proof)
    tables, estimate = _charge_tables(dimensions, charges, memory_bytes)
    label = tuple(label)
    selected = tables[0].get(label, 0)
    estimate += 8*selected
    if estimate > memory_bytes:
        raise ReferenceUnavailable('Selected physical indices exceed the sector memory allocation.')
    if not selected:
        raise ValueError('The requested charge sector is empty.')
    if not enumerate_indices:
        return {'charges': evidence, 'full_dimension': n, 'selected_dimension': selected,
                'sector_dimensions': tables[0], 'estimated_peak_bytes': estimate,
                'generation_method': 'exact_suffix_charge_counts'}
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


def combine_spectra(dimensions, charges, entries, *, qs, memory_bytes, subspace_tolerance):
    """Join validated retained summaries of one common physical Hamiltonian.

    The public caller binds the identical physical model and original source
    records. Exact charge cardinalities establish a disjoint complete partition;
    a complete source spectrum is still required in every nonempty sector for
    unrestricted lowest-index claims. No solver, vector loading or band choice
    occurs here. Partial and failed sectors remain explicit missing evidence.
    """
    from autotqft.realization import spectral_window
    n = math.prod(dimensions)
    if (not isinstance(entries, list) or not entries or not isinstance(qs, list) or not qs or
            any(type(q) is not int or not 1 <= q <= n for q in qs) or len(set(qs)) != len(qs) or
            not math.isfinite(subspace_tolerance) or not 0 < subspace_tolerance < 1):
        raise ValueError('Declare source sectors and distinct finite prefix counts.')
    tables, table_bytes = _charge_tables(dimensions, charges, memory_bytes)
    cardinalities = tables[0]
    supplied, identities = {}, set()
    for entry in entries:
        label = entry['label']
        if (not isinstance(label, list) or len(label) != len(charges) or
                any(type(v) is not int for v in label) or tuple(label) not in cardinalities or
                tuple(label) in supplied or not isinstance(entry['id'], str) or entry['id'] in identities):
            raise ValueError('Source sectors must have distinct nonempty charge labels and identities.')
        supplied[tuple(label)] = entry
        identities.add(entry['id'])
    returned = sum(len(e['summary']['energies']) for e in entries if e.get('summary') is not None)
    estimate = table_bytes + 512*returned + 4096*(max(qs)+1) + 2048*len(cardinalities)
    if estimate > memory_bytes:
        raise ReferenceUnavailable('Retained spectrum union exceeds its memory allocation.')
    items, accounting, grams, conversions = [], [], [], []
    complete_dimension, observed_dimension = 0, 0
    for label, dimension in sorted(cardinalities.items()):
        entry = supplied.get(label)
        summary = entry.get('summary') if entry else None
        row = {'label': list(label), 'dimension': dimension, 'source': entry['id'] if entry else None,
               'status': entry.get('source_status', 'not_computed') if entry else 'not_supplied', 'returned_count': 0,
               'complete_spectrum': False}
        if summary is not None:
            sector = summary.get('basis', {}).get('sector', {})
            selection = {'charges': charges, 'label': list(label)}
            proofs = sector.get('invariance', [])
            if (sector.get('selection') != selection or sector.get('full_dimension') != n or
                    sector.get('dimension') != dimension or summary['dimension'] != dimension or
                    summary['basis']['local_dimensions'] != list(dimensions) or
                    len(proofs) != len(charges) or any(p.get('status') != 'exact' or
                        p.get('kind') != c['kind'] or p.get('local_values') != c['local_values']
                        for p, c in zip(proofs, charges))):
                raise ValueError('Retained sector evidence differs from exact charge and dimension accounting.')
            quality = summary['quality']
            row['returned_count'] = len(summary['energies'])
            row['status'] = quality['status']
            if quality['status'] == 'passed_returned_pair_checks':
                values = double_array(summary['energies'], 'Retained sector energies', real=True)
                residuals = double_array(quality['residuals'], 'Retained sector residuals', real=True)
                gram = quality['orthonormality_frobenius_error']
                conversion = summary['costs']['operator']['conversion_operator_norm_error_estimate']
                if (values.ndim != 1 or residuals.shape != values.shape or not 1 <= len(values) <= dimension or
                        not np.all(np.isfinite(values)) or not np.all(np.isfinite(residuals)) or
                        np.any(np.diff(values) < 0) or np.any(residuals < 0) or
                        not math.isfinite(gram) or not 0 <= gram < 1 or
                        not math.isfinite(conversion) or conversion < 0):
                    raise ValueError('Invalid retained sector uncertainty evidence.')
                # A checked full-rank frame with exactly dim(sector) columns
                # spans this whole block, independently of the solver label.
                complete = len(values) == dimension
                row['complete_spectrum'] = complete
                row['coverage_evidence'] = 'full_rank_complete_sector_frame' if complete else 'partial_retained_frame'
                complete_dimension += dimension if complete else 0
                observed_dimension += dimension
                grams.append(gram); conversions.append(conversion)
                items.extend((float(value), entry['id'], i+1, list(label), float(residual))
                             for i, (value, residual) in enumerate(zip(values, residuals)))
        accounting.append(row)
    items.sort(key=lambda item: item[:3])
    complete = complete_dimension == n
    values, residuals = [r[0] for r in items], [r[4] for r in items]
    available = [q for q in qs if q <= len(values)]
    # Different exact charge sectors are orthogonal. The global Gram operator
    # norm is bounded by the largest sector bound, not their sum.
    gram, conversion = max(grams, default=0.), max(conversions, default=0.)
    gaps = spectral_window.gap_intervals(values, residuals, conversion=conversion, orthogonality=gram,
        indexed_count=len(values) if complete else 0, qs=available) if available else []
    prefixes = []
    for q in qs:
        row = next((g for g in gaps if g['q'] == q), None)
        if row is None:
            prefixes.append({'q': q, 'status': 'insufficient_returned_levels', 'subspace_supported': False})
            continue
        leakage = (0. if q == n else spectral_window.subspace_leakage_estimate(
            residuals[:q], conversion=conversion, orthogonality=gram, gap=row['gap_lower_estimate'])) if complete else None
        supported = leakage is not None and leakage <= subspace_tolerance
        prefixes.append({**row, 'status': 'complete_partition' if complete else 'global_coverage_unresolved',
            'subspace_leakage_estimate': leakage, 'subspace_supported': supported})
    return {'status': 'complete_finite_spectrum' if complete else 'global_coverage_unresolved',
        'full_dimension': n, 'sector_count': len(cardinalities), 'sectors': accounting,
        'complete_spectrum_dimension': complete_dimension, 'unresolved_dimension': n-complete_dimension,
        'observed_sector_dimension': observed_dimension, 'total_returned_count': len(items),
        'lowest_indices_checked': complete,
        'levels': [{'energy': e, 'source': source, 'sector_index': i, 'label': label, 'residual': residual}
                   for e, source, i, label, residual in items[:max(qs)+1]],
        'level_scope': 'sorted supplied levels through the requested prefixes and one exterior; missing sectors can change their global ranks',
        'prefixes': prefixes, 'subspace_tolerance': subspace_tolerance,
        'orthogonality_operator_norm_upper_estimate': gram, 'conversion_operator_norm_error_estimate': conversion,
        'resource_estimate': {'estimated_peak_bytes': estimate, 'loaded_state_columns': 0},
        'selected_manifold_count': None, 'bulk_gap': None, 'floating_point_certified': False,
        'scope': 'union of retained spectra for one physical Hamiltonian; complete sector accounting is separate from precision and phase'}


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
    block, cost = operator.sparse_matrix(rows, memory_bytes=memory_bytes)
    return block, {**cost, 'sector_label': list(label),
        'global_coverage': 'other sectors remain required for an unrestricted lowest-k claim'}



def prepare(operator, selection, *, memory_bytes):
    """Prepare one explicit conserved sector in the original physical basis."""
    if not isinstance(selection, dict) or set(selection) != {'charges', 'label'}:
        raise ValueError('A sector selection needs exactly charges and label.')
    partitioned = select(operator, selection['charges'], selection['label'], memory_bytes=memory_bytes)
    matrix, cost = sparse_block(operator, partitioned, selection['label'], memory_bytes=memory_bytes)
    indices = partitioned['sectors'][tuple(selection['label'])]
    from copy import deepcopy
    evidence = {'selection': deepcopy(selection), 'invariance': partitioned['charges'],
        'dimension': len(indices), 'full_dimension': operator.shape[0],
        'accounted_charge_dimension': sum(partitioned['sector_dimensions'].values()),
        'scope': 'explicitly selected conserved sector; other sectors are unsolved'}
    return SectorOperator(operator, matrix, indices, evidence, cost)


class SectorOperator(LinearOperator):
    """Ordinary sparse block action for the shared standard eigensolvers."""

    def __init__(self, parent, matrix, indices, evidence, cost):
        self.parent, self.matrix, self.physical_indices = parent, matrix, indices
        self.model, self.sector = parent.model, evidence
        self.hermiticity = {'status': 'exact', 'method': 'restriction_to_exact_invariant_sector',
                            'parent': parent.hermiticity}
        self.conversion_error = parent.conversion_error+cost.get('pairing_correction_frobenius', 0.)
        self.norm_bound = float(np.max(np.asarray(abs(matrix).sum(axis=1)))) + self.conversion_error
        self.local_matrix_bytes = (parent.local_matrix_bytes + matrix.data.nbytes +
                                  matrix.indices.nbytes + matrix.indptr.nbytes + indices.nbytes)
        self.memory_bytes, self.chunk_rows = parent.memory_bytes, min(parent.chunk_rows, len(indices))
        self.calls = self.columns = self.maximum_columns = 0
        self.action_seconds, self.assembly_cost = 0., cost
        super().__init__(dtype=matrix.dtype, shape=matrix.shape)

    def _matmat(self, vectors):
        vectors = double_array(vectors, 'Sector action input')
        started = time.monotonic()
        result = self.matrix @ vectors
        self.action_seconds += time.monotonic()-started
        self.calls += 1
        width = 1 if vectors.ndim == 1 else vectors.shape[1]
        self.columns += width
        self.maximum_columns = max(self.maximum_columns, width)
        return result

    def _matvec(self, vector):
        return self._matmat(vector)

    def _adjoint(self):
        return self

    def diagonal(self):
        return self.matrix.diagonal().real.copy()

    def energy_origin(self):
        return float(np.mean(self.diagonal()))

    def centered(self):
        # Use the parent's exact local subtraction before constructing the
        # restricted block. Never change the selected physical coordinates.
        centered, origin = self.parent.centered()
        if not hasattr(self, '_centered_action'):
            block, cost = centered.sparse_matrix(self.physical_indices, memory_bytes=self.memory_bytes)
            self._centered_action = SectorOperator(centered, block, self.physical_indices, self.sector, cost)
        return self._centered_action, origin

    def statistics(self):
        return {'representation': 'sparse_verified_sector', 'global_matrix_materialized': False,
            'sector_matrix_materialized': True, 'sector': self.sector,
            'scalar_dtype': self.dtype.name, 'local_matrix_bytes': self.local_matrix_bytes,
            'action_calls': self.calls, 'action_columns': self.columns,
            'maximum_block_columns': self.maximum_columns, 'action_seconds': self.action_seconds,
            'operator_norm_upper_estimate': self.norm_bound,
            'conversion_operator_norm_error_estimate': self.conversion_error,
            'hermiticity': self.hermiticity, 'assembly': self.assembly_cost}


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
