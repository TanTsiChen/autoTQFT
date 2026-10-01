"""Verified diagonal-charge sectors in the one physical product ordering.

Sector restriction is an ordinary sparse Hamiltonian representation. It does
not choose a physical filling, omit other sectors from a global claim, or add
an eigensolver. Callers use the existing qualified Hermitian libraries.
"""

import math
import random
import time
from copy import deepcopy
from fractions import Fraction

import numpy as np
from scipy import sparse
from scipy.sparse.linalg import LinearOperator

from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.numerical_precision import double_array
from autotqft.realization import product_indices


# Optional estimate tightening only; exact scientific counting has no cutoff.
SCHMIDT_COUNT_CROSSOVER = 65536


def validate_charge(dimensions, *, kind, local_values):
    """Check charge coordinates; conservation and supported sector kinds are separate."""
    if kind not in {'sum', 'product'}:
        raise ValueError('Charge kind must be sum or product.')
    if len(local_values) != len(dimensions):
        raise ValueError(f'Charge local_values has {len(local_values)} rows; the instantiated geometry '
                         f'has {len(dimensions)} physical factors. Supply one row per factor in chain order.')
    for index, (values, dimension) in enumerate(zip(local_values, dimensions)):
        if len(values) != dimension or any(type(v) is not int for v in values):
            raise ValueError(f'Charge local_values[{index}] needs {dimension} exact integer values, '
                             f'one per local basis state; received {len(values)} values.')


def _validate_charges(dimensions, charges):
    if (not dimensions or any(type(d) is not int or d < 1 for d in dimensions) or
            not isinstance(charges, list) or not charges):
        raise ValueError('Declare finite local dimensions and diagonal charges.')
    for charge in charges:
        if not isinstance(charge, dict) or set(charge) != {'kind', 'local_values'}:
            raise ValueError('Each charge needs kind and local_values.')
        validate_charge(dimensions, **charge)
        if charge['kind'] == 'product' and any(v not in (-1, 1) for local in charge['local_values'] for v in local):
            raise ReferenceUnavailable('Direct sector generation supports additive integer charges and product parity gradings.')


def charge_table_size_bound(dimensions, charges):
    """Cheap upper bound on counter entries for any subset and factor order.

    Each additive charge lies in an integer interval on its common charge
    spacing; parity has at most two values. Their Cartesian product bounds
    joint labels, even for sparse or dependent charges. This enumerates no
    charge labels or physical states and is invariant under additive offsets
    and nonzero integer rescaling of an additive charge.
    """
    _validate_charges(dimensions, charges)
    counts = []
    for charge in charges:
        if charge['kind'] == 'product':
            counts.append(2)
        else:
            local = charge['local_values']
            spacing = math.gcd(*(v-row[0] for row in local for v in row))
            counts.append(1+sum(max(row)-min(row) for row in local)//spacing if spacing else 1)
    labels = math.prod(counts)
    return (len(dimensions)+1)*min(math.prod(dimensions), labels)


def _charge_tables(dimensions, charges, memory_bytes):
    """Exact suffix cardinalities; no Hamiltonian or physical-index allocation."""
    _validate_charges(dimensions, charges)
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
    evidence = []
    for charge in charges:
        if not isinstance(charge, dict) or set(charge) != {'kind', 'local_values'}:
            raise ValueError('Each charge needs kind and local_values.')
        proof = operator.check_diagonal_charge(**charge)
        evidence.append(proof)
    tables, estimate = _charge_tables(dimensions, charges, memory_bytes)
    label = tuple(label)
    selected = tables[0].get(label, 0)
    estimate += product_indices.storage_bytes(n, selected)
    if not selected:
        raise ValueError('The requested charge sector is empty.')
    if not enumerate_indices:
        return {'charges': evidence, 'full_dimension': n, 'selected_dimension': selected,
                'sector_dimensions': tables[0], 'estimated_peak_bytes': estimate,
                'generation_method': 'exact_suffix_charge_counts'}
    if selected > np.iinfo(np.intp).max:
        raise ReferenceUnavailable('Selected sector exceeds native array indexing.')
    rows = np.empty(selected, product_indices.dtype(n))
    written = 0
    started = time.monotonic()
    def emit(phase):
        observer = getattr(operator, 'observer', None)
        if observer is not None:
            try:
                observer({'phase': phase, 'completed': written, 'total': selected,
                          'elapsed_seconds': time.monotonic()-started})
            except Exception:
                pass
    emit('sector_indices_start')
    def visit(axis, needed, prefix):
        nonlocal written
        if axis == len(dimensions):
            rows[written] = prefix
            written += 1
            if written % 65536 == 0:
                emit('sector_indices_progress')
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
    emit('sector_indices_return')
    return {'sectors': {label: rows}, 'charges': evidence, 'full_dimension': n,
            'accounted_dimension': selected, 'sector_dimensions': tables[0],
            'estimated_peak_bytes': estimate, 'generation_method': 'exact_suffix_charge_counts',
            'basis': 'unchanged geometry-owned product indices',
            'scope': 'one explicitly requested sector; all charge dimensions counted, other sectors unsolved'}


def product_state(dimensions, selection, *, memory_bytes, seed=0):
    """Choose one basis product in an explicit sector, without enumerating it.

    Reuse the exact suffix counts and sample an integer rank uniformly. Integer
    arithmetic also handles full dimensions beyond addressable ED vectors.
    This selects an initialization; it neither checks H nor establishes that
    a later optimization preserves the charge.
    """
    if (not isinstance(selection, dict) or set(selection) != {'charges', 'label'} or
            not isinstance(selection['charges'], list) or not selection['charges'] or
            not isinstance(selection['label'], (list, tuple)) or
            len(selection['label']) != len(selection['charges']) or
            any(type(v) is not int for v in selection['label']) or type(seed) is not int):
        raise ValueError('Supply explicit charges, integer target labels and an integer seed.')
    charges, label = selection['charges'], tuple(selection['label'])
    tables, estimate = _charge_tables(dimensions, charges, memory_bytes)
    count = tables[0].get(label, 0)
    if not count:
        raise ValueError('The requested charge sector is empty.')
    rank = random.Random(seed).randrange(count)
    needed, digits = label, []
    for axis, dimension in enumerate(dimensions):
        for digit in range(dimension):
            local = [c['local_values'][axis][digit] for c in charges]
            remaining = tuple(a-b if c['kind'] == 'sum' else a*b
                              for a, b, c in zip(needed, local, charges))
            completions = tables[axis+1].get(remaining, 0)
            if rank < completions:
                digits.append(digit)
                needed = remaining
                break
            rank -= completions
        else:
            raise AssertionError('Exact product-state rank was not accounted for.')
    return {'basis_indices': digits, 'selected_dimension': count,
            'estimated_peak_bytes': estimate, 'seed': seed,
            'method': 'uniform_integer_rank_in_exact_suffix_charge_counts'}


def transition_count(operator, selection, *, memory_bytes):
    """Count tensor-product nonzeros on charge-selected output rows exactly.

    Each local basis state is weighted by its local matrix row's nonzero
    count. Integer charge convolution then counts transitions before product
    cancellation or restriction of the input column. This is a structural
    upper bound for CSR assembly, not an eigenvalue or physical-sector choice.
    Equal counting profiles share their scalar count; no physical rows or
    global matrices are enumerated.
    """
    if not isinstance(selection, dict) or set(selection) != {'charges', 'label'}:
        raise ValueError('A transition count needs explicit diagonal charges and a label.')
    charges, label = selection['charges'], selection['label']
    selected = select(operator, charges, label, memory_bytes=memory_bytes, enumerate_indices=False)
    neutral = tuple(0 if c['kind'] == 'sum' else 1 for c in charges)
    labels = [tuple(zip(*(c['local_values'][axis] for c in charges)))
              for axis in range(len(operator.dimensions))]
    cache, total, peak = {}, 0, selected['estimated_peak_bytes']
    for _, factors, _ in operator.terms:
        weights = {axis: tuple(int(x) for x in np.count_nonzero(matrix, axis=1)) for axis, matrix in factors}
        # Counting integer sums/products is independent of factor order.
        # This shares equivalent uniform-charge profiles without changing
        # the geometry/JW order used to assemble or apply the Hamiltonian.
        profile = tuple(sorted((local, weights.get(axis, (1,)*len(local))) for axis, local in enumerate(labels)))
        if profile not in cache:
            table = {neutral: 1}
            descriptors = 512*(1+len(charges))*sum(operator.dimensions)*(len(cache)+1)
            for local, row_weights in profile:
                updated = {}
                for contribution, weight in zip(local, row_weights):
                    if not weight:
                        continue
                    for previous, count in table.items():
                        key = tuple(a+b if c['kind'] == 'sum' else a*b
                                    for a, b, c in zip(previous, contribution, charges))
                        updated[key] = updated.get(key, 0)+weight*count
                    estimate = 128*2**20 + descriptors + 512*(1+len(charges))*(len(table)+len(updated))
                    peak = max(peak, estimate)
                table = updated
            cache[profile] = table.get(tuple(label), 0)
        total += cache[profile]
    return {'dimension': selected['selected_dimension'], 'transition_entries_upper_bound': total,
        'method': 'exact_diagonal_charge_weighted_rows', 'tensor_terms': len(operator.terms),
        'distinct_weight_profiles': len(cache), 'estimated_counter_peak_bytes': peak,
        'scope': 'pre-cancellation transitions on exactly charge-selected output rows; input restriction can only reduce the count'}


def check_rows(operator, selection, rows):
    """Check charge membership of supplied unique rows without enumerating a basis."""
    for charge, target in zip(selection['charges'], selection['label']):
        values = np.zeros(len(rows), np.int64) if charge['kind'] == 'sum' else np.ones(len(rows), np.int64)
        bound = sum(max(abs(v) for v in local) for local in charge['local_values'])
        if bound > np.iinfo(np.int64).max:
            raise ReferenceUnavailable('Row charge validation exceeds int64 arithmetic.')
        for stride, dimension, local in zip(operator.strides, operator.dimensions, charge['local_values']):
            contribution = np.asarray(local, np.int64)[product_indices.digits(rows, stride, dimension)]
            if charge['kind'] == 'sum':
                values += contribution
            else:
                values *= contribution
        if np.any(values != target):
            raise ValueError('Physical rows do not belong to the counted charge sector.')


def schmidt_dimensions(dimensions, selection, region, *, memory_bytes):
    """Exact coefficient-block dimensions for a fixed diagonal-charge sector.

    Each subsystem charge fixes the complementary charge. Every corresponding
    pair of product states belongs to the sector, independently of amplitudes,
    so these rectangular block sizes bound Schmidt and MES allocations.
    """
    if (not isinstance(selection, dict) or set(selection) != {'charges', 'label'} or
            not region or len(region) >= len(dimensions) or sorted(set(region)) != list(region) or
            any(type(i) is not int or not 0 <= i < len(dimensions) for i in region)):
        raise ValueError('Supply explicit charges and a proper ordered physical cut.')
    charges, label = selection['charges'], selection['label']
    if len(charges) != len(label) or any(type(v) is not int for v in label):
        raise ValueError('Supply one exact target label per charge.')
    # Validate the complete local charge definition before selecting its cuts.
    full, full_cost = _charge_tables(dimensions, charges, memory_bytes)
    tables, counter_peak = [], full_cost
    for axes in (list(region), [i for i in range(len(dimensions)) if i not in region]):
        part = [{'kind': c['kind'], 'local_values': [c['local_values'][i] for i in axes]} for c in charges]
        table, cost = _charge_tables([dimensions[i] for i in axes], part, memory_bytes)
        tables.append(table[0])
        counter_peak += cost-128*2**20
    blocks = []
    for key, left in sorted(tables[0].items()):
        other = tuple(a-b if c['kind'] == 'sum' else a*b for a, b, c in zip(label, key, charges))
        right = tables[1].get(other, 0)
        if right:
            blocks.append({'left_charge': list(key), 'left_dimension': left, 'right_dimension': right})
    elements = sum(b['left_dimension']*b['right_dimension'] for b in blocks)
    if elements != full[0].get(tuple(label), 0) or not elements:
        raise ValueError('The requested charge sector is empty or its Schmidt accounting is inconsistent.')
    return {'blocks': blocks, 'coefficient_elements': elements,
        'schmidt_rank_upper_bound': sum(min(b['left_dimension'], b['right_dimension']) for b in blocks),
        'schmidt_square_elements': sum(min(b['left_dimension'], b['right_dimension'])**2 for b in blocks),
        'estimated_counter_peak_bytes': counter_peak,
        'scope': 'complete selected diagonal-charge product basis; rectangular coefficient blocks, before any amplitude zeros'}


def _prefix_coverage(summary, radius):
    """Reuse existing index/count and empirical evidence at its original scope.

    Each envelope covers a prefix and bounds energies outside that prefix.
    A solver name, a small residual or the last returned energy alone supplies
    neither piece of evidence. Complete frames need no exterior bound.
    """
    from autotqft.realization import spectral_window
    values, quality = summary['energies'], summary['quality']
    count = len(values)
    empty = {'count': 0, 'outside_lower_estimate': None, 'evidence': 'unresolved'}
    counts = quality.get('interval_count_evidence', {})
    if counts.get('frame_conflict', False):
        failure = dict(empty, evidence='interval_count_conflict')
        return failure, failure.copy()
    if count == summary['dimension']:
        complete = {'count': count, 'outside_lower_estimate': None,
                    'evidence': 'full_rank_complete_sector_frame'}
        return complete, complete.copy()
    indexed = empty.copy()
    guard = quality.get('index_guard', {})
    if guard.get('status') == 'failed':
        failure = dict(empty, evidence='lowest_k_spectrum_error')
        return failure, failure.copy()
    if (guard.get('status') == 'passed' and guard.get('checked_indices') == list(range(count))):
        error = guard.get('ordered_energy_error_estimate')
        reference = guard.get('reference_energies', [])
        if (type(error) not in (float, int) or not math.isfinite(error) or error < 0 or
                len(reference) not in (count, count+1) or
                any(type(e) not in (float, int) or not math.isfinite(e) for e in reference) or
                any(b < a for a, b in zip(reference, reference[1:])) or
                any(abs(a-b) > error for a, b in zip(values, reference))):
            raise ValueError('Invalid retained sector index-check evidence.')
        indexed = {'count': count, 'outside_lower_estimate': reference[-1]-error-radius,
                   'evidence': 'numerically_checked_lowest_prefix'}
    intervals = {r['count']: r for r in counts.get('intervals', [])}
    for check in counts.get('frame_checks', []):
        q = check['count']
        if check['status'] != 'counted_subspace_numerically_checked':
            continue
        if type(q) is not int or not 1 <= q <= count or q not in intervals:
            raise ValueError('Invalid retained sector interval-count evidence.')
        exterior = float(Fraction(*intervals[q]['outside_lower_bound']['rational']))
        if not math.isfinite(exterior):
            raise ValueError('Invalid retained sector interval exterior.')
        if q >= indexed['count']:
            indexed = {'count': q, 'outside_lower_estimate': exterior,
                       'evidence': 'counted_subspace_numerically_checked'}
    empirical = indexed.copy()
    assessment = summary.get('window', {}).get('search_assessment', {})
    complement = assessment.get('complement_search') or {}
    if (assessment.get('status') in {'empirically_checked', 'partially_checked'} and
            complement.get('method') == spectral_window.POLYNOMIAL_METHOD and
            complement.get('status') == 'checked_no_missing_state_observed'):
        # The original whole-window checks include independent starts,
        # expansion and a complement challenge. Keep their empirical scope.
        for row in spectral_window.gap_report(summary)['prefixes']:
            q = row['q']
            if (q <= assessment.get('checked_prefix_count', 0) and
                    row['spectral_prefix_supported'] and row['subspace_supported'] and
                    row['gap_lower_estimate'] is not None and row['gap_lower_estimate'] > 0 and
                    q > empirical['count']):
                empirical = {'count': q,
                    'outside_lower_estimate': values[q-1]-radius+row['gap_lower_estimate'],
                    'evidence': 'empirical_window_and_complement'}
    return indexed, empirical


def spectral_screen(comparison):
    """Pass an already bound sector union to the ordinary finite-size owner.

    Keep the exact same gap intervals and prefix limitations. In particular,
    the selected q values need not be contiguous or physically ground states.
    """
    rows = []
    for original in comparison['prefixes']:
        assessment = deepcopy(original)
        assessment['spectral_prefix_supported'] = bool(original.get('lowest_indices_checked', False) or
                                                        original.get('empirical_prefix_supported', False))
        rows.append({'q': original['q'], 'splitting': original.get('returned_splitting'),
            'exterior_gap': original.get('returned_exterior_gap'), 'gap_assessment': assessment,
            'evidence': original['status']})
    return {'status': 'computed', 'prefixes': rows, 'candidate_q': None,
        'stable_subspace_q': [r['q'] for r in comparison['prefixes'] if r['subspace_supported']],
        'coverage': comparison['status'], 'prefix_basis': 'compared_sector_union',
        'lowest_indices_checked': comparison['lowest_indices_checked'],
        'sector': {'charge_label': comparison.get('charge_label'),
            'comparison_scope': comparison.get('comparison_scope', 'full_physical_space'),
            'physical_full_dimension': comparison.get('physical_full_dimension', comparison['full_dimension']),
            'scoped_dimension': comparison['full_dimension'],
            'unresolved_dimension': comparison['unresolved_dimension']},
        'ground_state_degeneracy': None, 'scope': comparison['scope']}


def combine_spectra(dimensions, charges, entries, *, qs, memory_bytes, subspace_tolerance,
                    model=None, translation_axes=None, charge_label=None):
    """Join validated retained summaries of one common physical Hamiltonian.

    The public caller binds the identical physical model and original source
    records. Exact charge cardinalities establish a disjoint complete partition;
    qualified partial prefixes suffice below every sector's exterior bound.
    Independent index/count evidence and empirical window evidence retain
    distinct scopes. No solver, vector loading or band choice occurs here.
    Follow-up requests identify only sectors limiting a requested prefix.
    """
    from autotqft.realization import spectral_window
    n = physical_dimension = math.prod(dimensions)
    if (not isinstance(entries, list) or not entries or not isinstance(qs, list) or not qs or
            any(type(q) is not int or not 1 <= q <= n for q in qs) or len(set(qs)) != len(qs) or
            not math.isfinite(subspace_tolerance) or not 0 < subspace_tolerance < 1):
        raise ValueError('Declare source sectors and distinct finite prefix counts.')
    count_charges = charges or [{'kind': 'sum', 'local_values': [[0]*d for d in dimensions]}]
    tables, table_bytes = _charge_tables(dimensions, count_charges, memory_bytes)
    cardinalities = tables[0] if charges else {(): n}
    label_width = len(charges)
    if translation_axes is not None:
        from autotqft.realization import matrix_free, translation_sectors
        if model is None:
            raise ValueError('Joint spectrum accounting requires the identical physical model.')
        operator = matrix_free.compile_hamiltonian(model, memory_bytes=memory_bytes)
        if operator.dimensions != tuple(dimensions):
            raise ValueError('Joint spectrum model has different physical dimensions.')
        if charge_label is not None:
            if (not isinstance(charge_label, list) or any(type(v) is not int for v in charge_label) or
                    tuple(charge_label) not in cardinalities):
                raise ValueError('Declare a nonempty fixed-charge comparison scope.')
            n = cardinalities[tuple(charge_label)]
            cardinalities = {tuple(charge_label): n}
        combined = {}
        for label in cardinalities:
            selection = {'charges': charges, 'label': list(label),
                         'translation': {'axes': translation_axes, 'momenta': [0]*len(translation_axes)}}
            counted = translation_sectors.count(operator, selection)
            for k, d in counted['momentum_dimensions'].items():
                combined[label+k] = d
        cardinalities = combined
        label_width += len(translation_axes)
    elif charge_label is not None:
        raise ValueError('A fixed-charge spectrum union currently requires explicit translation sectors.')
    if any(q > n for q in qs):
        raise ValueError('A requested prefix exceeds the explicitly compared physical space.')
    supplied, identities = {}, set()
    for entry in entries:
        label = entry['label']
        if (not isinstance(label, list) or len(label) != label_width or
                any(type(v) is not int for v in label) or
                tuple(label) in supplied or not isinstance(entry['id'], str) or entry['id'] in identities):
            raise ValueError('Source sectors must have distinct charge labels and identities.')
        supplied[tuple(label)] = entry
        identities.add(entry['id'])
    returned = sum(len(e['summary']['energies']) for e in entries if e.get('summary') is not None)
    estimate = table_bytes + 512*returned + 4096*(max(qs)+1) + 2048*len(cardinalities)
    items, accounting, grams, conversions, index_errors = [], [], [], [], []
    envelopes = {}
    complete_dimension, observed_dimension = 0, 0
    for label in sorted(cardinalities.keys() | supplied.keys()):
        dimension = cardinalities.get(label, 0)
        entry = supplied.get(label)
        summary = entry.get('summary') if entry else None
        row = {'label': list(label), 'dimension': dimension, 'source': entry['id'] if entry else None,
               'status': entry.get('source_status', 'not_computed') if entry else 'not_supplied', 'returned_count': 0,
               'complete_spectrum': False}
        empty = {'count': 0, 'outside_lower_estimate': None, 'evidence': 'unresolved'}
        row['indexed_prefix'], row['empirical_prefix'] = empty.copy(), empty.copy()
        if dimension == 0:
            if summary is not None:
                raise ValueError('An empty charge sector cannot supply a spectrum.')
            row.update(status='empty_sector', complete_spectrum=True)
            accounting.append(row)
            continue
        if summary is not None:
            sector = summary.get('basis', {}).get('sector', {})
            selection = {'charges': charges, 'label': list(label[:len(charges)])}
            if translation_axes is not None:
                selection['translation'] = {'axes': translation_axes, 'momenta': list(label[len(charges):])}
            proofs = sector.get('invariance', [])
            if (sector.get('selection') != selection or sector.get('full_dimension') != physical_dimension or
                    sector.get('dimension') != dimension or summary['dimension'] != dimension or
                    summary['basis']['local_dimensions'] != list(dimensions) or
                    len(proofs) != len(charges) or any(p.get('status') != 'exact' or
                        p.get('kind') != c['kind'] or p.get('local_values') != c['local_values']
                        for p, c in zip(proofs, charges))):
                raise ValueError('Retained sector evidence differs from exact charge and dimension accounting.')
            quality = summary['quality']
            row['returned_count'] = len(summary['energies'])
            row['status'] = quality['status']
            if quality['status'] in {'passed_returned_pair_checks', 'passed_low_energy_checks'}:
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
                radius = spectral_window.gap_intervals(values.tolist(), residuals.tolist(),
                    conversion=conversion, orthogonality=gram, qs=[1])[0]['collective_residual_radius_estimate']
                indexed, empirical = _prefix_coverage(summary, radius)
                row.update(indexed_prefix=indexed, empirical_prefix=empirical,
                           coverage_evidence=indexed['evidence'])
                guard = quality.get('index_guard', {})
                if not complete and guard.get('status') == 'passed' and indexed['count']:
                    index_errors.append(guard['ordered_energy_error_estimate'])
                complete_dimension += dimension if complete else 0
                observed_dimension += dimension
                grams.append(gram); conversions.append(conversion)
                items.extend((float(value), entry['id'], i+1, list(label), float(residual))
                             for i, (value, residual) in enumerate(zip(values, residuals)))
        accounting.append(row)
        envelopes[label] = row
    items.sort(key=lambda item: item[:3])
    complete = complete_dimension == n
    values, residuals = [r[0] for r in items], [r[4] for r in items]
    available = [q for q in qs if q <= len(values)]
    # Different exact charge sectors are orthogonal. The global Gram operator
    # norm is bounded by the largest sector bound, not their sum.
    gram, conversion = max(grams, default=0.), max(conversions, default=0.)
    index_error = max(index_errors, default=0.)
    # The indexed comparison has its own numerical resolution. Retain that
    # uncertainty when separating nearby levels, even if Ritz residuals are
    # much smaller and the reference energies agree within their allowance.
    interval_error = conversion+index_error
    gaps = spectral_window.gap_intervals(values, residuals, conversion=interval_error, orthogonality=gram,
        qs=available) if available else []
    radius = gaps[0]['collective_residual_radius_estimate'] if gaps else 0.
    rounding = 16*np.finfo(float).eps*max(map(abs, values), default=0.)
    margin = radius+rounding

    def covered(kind):
        rows = [r[kind] for r in envelopes.values()]
        if any(r['count'] == 0 for r in rows):
            return 0, None
        floor = min((r['outside_lower_estimate'] for r in rows
                     if r['outside_lower_estimate'] is not None), default=None)
        count = 0
        for energy, _, index, label, _ in items:
            if (index > envelopes[tuple(label)][kind]['count'] or
                    floor is not None and energy+margin >= floor):
                break
            count += 1
        return count, floor

    indexed_count, indexed_floor = covered('indexed_prefix')
    empirical_count, empirical_floor = covered('empirical_prefix')
    if empirical_count < indexed_count:
        empirical_count, empirical_floor = indexed_count, indexed_floor
    # All complete source frames cover the whole spectrum, including a final
    # degeneracy. Partial envelopes close only strictly separated boundaries.
    if complete and all(r['indexed_prefix']['count'] for r in envelopes.values()):
        indexed_count = empirical_count = len(values)

    def followups(q, kind):
        target = values[q-1]+margin if q <= len(values) else None
        requests = []
        for label, source in sorted(envelopes.items()):
            evidence = source[kind]
            if source['complete_spectrum'] and evidence['count']:
                continue
            floor = evidence['outside_lower_estimate']
            needed = evidence['count'] == 0 or target is None or floor is None or floor <= target
            if not needed:
                continue
            returned = source['returned_count']
            reason = (evidence['evidence'] if evidence['evidence'] in
                      {'interval_count_conflict', 'lowest_k_spectrum_error'} else
                      source['status'] if source['status'] not in
                      {'passed_returned_pair_checks', 'passed_low_energy_checks'} else
                      'qualify_lowest_prefix' if evidence['count'] == 0 else 'extend_sector_window')
            requests.append({'label': list(label), 'source': source['source'], 'reason': reason,
                'target_energy_upper_estimate': target,
                'next_requested_count': (min(source['dimension'], max(returned+1, 2*returned, q+1))
                                         if reason == 'extend_sector_window' else None)})
        return requests

    prefixes = []
    for q in qs:
        row = next((g for g in gaps if g['q'] == q), None)
        if row is None:
            prefixes.append({'q': q, 'status': 'insufficient_returned_levels', 'subspace_supported': False,
                             'required_sectors': followups(q, 'empirical_prefix')})
            continue
        checked, empirical = q <= indexed_count, q <= empirical_count
        coverage_count, floor = ((indexed_count, indexed_floor) if checked else (empirical_count, empirical_floor))
        exteriors = ({q: min(floor, values[q]-radius) if q < len(values) else floor}
                     if floor is not None and q == coverage_count else {})
        if checked or empirical:
            row = spectral_window.gap_intervals(values, residuals, conversion=interval_error, orthogonality=gram,
                indexed_count=coverage_count, counted_exteriors=exteriors, qs=[q])[0]
        leakage = (0. if q == n else spectral_window.subspace_leakage_estimate(
            residuals[:q], conversion=conversion, orthogonality=gram, gap=row['gap_lower_estimate'])) if checked or empirical else None
        supported = leakage is not None and leakage <= subspace_tolerance
        prefixes.append({**row, 'status': ('complete_partition' if complete and checked else
            'checked_lowest_prefix' if checked else 'empirical_lowest_prefix' if empirical else 'global_coverage_unresolved'),
            'lowest_indices_checked': checked, 'empirical_prefix_supported': empirical,
            'subspace_leakage_estimate': leakage, 'subspace_supported': supported,
            'required_sectors': followups(q, 'empirical_prefix') if not (checked or empirical) else [],
            'exterior_required_sectors': followups(q+1, 'empirical_prefix') if not row['gap_lower_estimate'] > 0 and q < n else []})
    return {'status': ('complete_finite_spectrum' if complete and indexed_count == n else
        'checked_lowest_prefix' if max(qs) <= indexed_count else
        'empirical_lowest_prefix' if max(qs) <= empirical_count else 'global_coverage_unresolved'),
        'full_dimension': n, 'sector_count': len(cardinalities), 'sectors': accounting,
        **({'physical_full_dimension': physical_dimension, 'charge_label': charge_label,
            'translation_axes': translation_axes, 'label_components': 'charge values followed by integer momenta',
            'comparison_scope': 'explicit fixed charges; other charge sectors excluded from this claim' if charge_label is not None else
                     'all diagonal charges and all momenta'} if translation_axes is not None else {}),
        'complete_spectrum_dimension': complete_dimension, 'unresolved_dimension': n-complete_dimension,
        'unresolved_dimension_scope': 'dimension of sectors without complete spectra; not a count of missing low-energy states',
        'observed_sector_dimension': observed_dimension, 'total_returned_count': len(items),
        'lowest_indices_checked': max(qs) <= indexed_count,
        'lowest_indices_checked_through_count': indexed_count,
        'empirically_supported_through_count': empirical_count,
        'unobserved_energy_lower_estimate': indexed_floor,
        'empirical_unobserved_energy_lower_estimate': empirical_floor,
        'levels': [{'energy': e, 'source': source, 'sector_index': i, 'label': label, 'residual': residual}
                   for e, source, i, label, residual in items[:max(qs)+1]],
        'level_scope': 'sorted supplied levels; global ranks are supported only through the separately reported coverage counts',
        'prefixes': prefixes, 'subspace_tolerance': subspace_tolerance,
        'orthogonality_operator_norm_upper_estimate': gram, 'conversion_operator_norm_error_estimate': conversion,
        'ordered_index_error_allowance': index_error,
        'resource_estimate': {'estimated_peak_bytes': estimate, 'loaded_state_columns': 0},
        'selected_manifold_count': None, 'bulk_gap': None, 'floating_point_certified': False,
        'scope': 'union of retained spectra for one physical Hamiltonian; complete sector accounting is separate from precision and phase'}


def partition(operator, charges, *, memory_bytes):
    """Account for every physical index under mutually diagonal exact charges."""
    if not isinstance(charges, list) or not charges:
        raise ValueError('Declare at least one diagonal charge.')
    n = operator.shape[0]
    if n > np.iinfo(np.intp).max:
        raise ReferenceUnavailable('A full partition exceeds native array indexing; select one sector directly.')
    estimate = 128*2**20+n*(64+32*len(charges))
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
    selection = {'charges': [{k: c[k] for k in ('kind', 'local_values')} for c in partitioned['charges']],
                 'label': list(label)}
    block, cost = operator.sparse_matrix(rows, memory_bytes=memory_bytes, sector=selection)
    return block, {**cost, 'sector_label': list(label),
        'global_coverage': 'other sectors remain required for an unrestricted lowest-k claim'}



def prepare(operator, selection, *, memory_bytes):
    """Prepare one explicit conserved sector in the original physical basis."""
    if isinstance(selection, dict) and 'translation' in selection:
        from autotqft.realization import translation_sectors
        return translation_sectors.prepare(operator, selection, memory_bytes=memory_bytes)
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
        self.conversion_error = (parent.conversion_error+cost.get('pairing_correction_frobenius', 0.)+
                                 cost.get('projection_roundoff_operator_norm_estimate', 0.))
        self.norm_bound = float(np.max(np.asarray(abs(matrix).sum(axis=1)))) + self.conversion_error
        self.local_matrix_bytes = (parent.local_matrix_bytes + matrix.data.nbytes +
                                  matrix.indices.nbytes + matrix.indptr.nbytes +
                                  product_indices.storage_bytes(parent.shape[0], len(indices)))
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

    def physical_states(self, states):
        return states

    def solver_states(self, states):
        return states

    def diagonal(self):
        return self.matrix.diagonal().real.copy()

    def energy_origin(self):
        return float(np.mean(self.diagonal()))

    def centered(self):
        # Use the parent's exact local subtraction before constructing the
        # restricted block. Never change the selected physical coordinates.
        centered, origin = self.parent.centered()
        if not hasattr(self, '_centered_action'):
            block, cost = centered.sparse_matrix(self.physical_indices, memory_bytes=self.memory_bytes,
                                                sector=self.sector['selection'])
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
    if dimension > np.iinfo(np.intp).max:
        raise ReferenceUnavailable('A full ket exceeds native array indexing; use compressed physical measurements.')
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
