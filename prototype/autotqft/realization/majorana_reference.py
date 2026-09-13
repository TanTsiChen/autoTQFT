"""Complete low-prefix counts for connected cubic Pauli bond references.

Every vertex has three distinct local Pauli axes. All gauge characters and
their physical fermion parity are included. Other physical terms enter an
exact operator-norm bound; no term is removed from the physical eigensolver.
Floating single-particle eigenvectors are untrusted coordinate proposals.
See docs/design/majorana-reference-counts.md for the complete denominator,
conventions, interval proof and order-statistic accounting.
"""

from fractions import Fraction
import heapq
import math
import time

import numpy as np
from scipy import linalg

from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.matrix_free import exact_local_products, RUNTIME_ALLOWANCE_BYTES
from autotqft.realization.numerical_input import prepare_numerical_input
from autotqft.realization.pauli_block_counts import congruence_rows
from autotqft.realization.pauli_count import rational_pauli_terms


METHOD = "cubic_pauli_majorana_complete_parity_and_exact_intervals"
VERIFICATION = "integer_congruence_cluster_bounds_and_complete_parity_order_statistics"


def _multiply(a, b):
    x, z = a[0] ^ b[0], a[1] ^ b[1]
    phase = ((a[0] & a[1]).bit_count() + (b[0] & b[1]).bit_count()
             + 2*(a[1] & b[0]).bit_count() - (x & z).bit_count()) % 4
    return (x, z), phase


def _majorana(v):
    j = v//2
    return 1 << j, (1 << j)-1 | ((v % 2) << j)


def reference_plan(terms, n):
    """Recognize the declared domain, including its exact global relation.

The reference consists of every two-site term. A loop, parallel edge, missing
axis, disconnected graph or noncubic degree declines this reduction. Identity
is a common shift; all remaining terms contribute their absolute coefficient
to the perturbation bound.
    """
    # scientific-ref:Pedrocchi_physical_Majorana_parity@arxiv_1105_4573v2
    # The local graph-algebra proof derives the input-specific parity sign;
    # no torus-labeling formula or preferred flux sector is assumed.
    if type(n) is not int or n < 4 or n % 2:
        raise ReferenceUnavailable("The cubic reference requires an even number of at least four qubits.")
    incident, edges, pairs = [[] for _ in range(n)], [], set()
    delta, shift = Fraction(), Fraction()
    for pauli, c in sorted(terms.items()):
        x, z = pauli
        if (type(x) is not int or type(z) is not int or min(x, z) < 0 or
                (x | z) >= 1 << n or not isinstance(c, (int, Fraction))):
            raise ReferenceUnavailable("The cubic reference requires exact rational Hermitian Paulis.")
        c = Fraction(c)
        if not c:
            continue
        sites = [v for v in range(n) if ((x | z) >> v) & 1]
        if not sites:
            shift += c
        elif len(sites) != 2:
            delta += abs(c)
        else:
            u, v = sites
            if (u, v) in pairs:
                raise ReferenceUnavailable("Parallel Pauli bonds are outside the cubic reference domain.")
            pairs.add((u, v))
            edges.append((u, v, pauli, c))
            for w in sites:
                incident[w].append(((x >> w) & 1, (z >> w) & 1))
    if any(sorted(axes) != [(0, 1), (1, 0), (1, 1)] for axes in incident):
        raise ReferenceUnavailable("Every reference vertex must have exactly three distinct Pauli axes.")
    # A deterministic spanning tree fixes only gauge redundancy. Every chord
    # sign remains enumerated; no flux sector is selected by an energy guess.
    parent = list(range(n))
    def root(v):
        while parent[v] != v:
            v = parent[v]
        return v
    chords = []
    for i, (u, v, _, _) in enumerate(edges):
        a, b = root(u), root(v)
        if a == b:
            chords.append(i)
        else:
            parent[a] = b
    if len({root(v) for v in range(n)}) != 1:
        raise ReferenceUnavailable("Disconnected cubic references require separate component accounting.")
    physical, abstract, pp, ap = (0, 0), (0, 0), 0, 0
    for u, v, pauli, _ in edges:
        physical, phase = _multiply(physical, pauli)
        pp = (pp + phase) % 4
        bond, phase = _multiply(_majorana(u), _majorana(v))
        ap = (ap + 1 + phase) % 4  # i gamma_u gamma_v, u < v
        abstract, phase = _multiply(abstract, bond)
        ap = (ap + phase) % 4
    m, g = n//2, len(chords)
    if physical != (0, 0) or abstract != (0, (1 << m)-1) or pp % 2 or ap % 2 or g != m+1:
        raise ValueError("The recognized bond algebra lost its global Pauli relation.")
    return {'n':n, 'modes':m, 'edges':edges, 'chords':chords,
            'parity_sign':1 if pp == ap else -1,
            'reference_rank':g, 'total_sectors':1 << g,
            'sector_multiplicity':1 << (m-1), 'dimension':1 << n,
            'perturbation_norm':delta, 'shift':shift}


def sector_matrix(plan, sector):
    """Integer A and positive denominator for H0 = (i/2) gamma.T A gamma."""
    if type(sector) is not int or not 0 <= sector < plan['total_sectors']:
        raise ValueError("Invalid gauge character.")
    denominator = math.lcm(*(c.denominator for _, _, _, c in plan['edges']))
    a = np.zeros((plan['n'], plan['n']), dtype=np.int64)
    signs = {edge: -1 if (sector >> j) & 1 else 1 for j, edge in enumerate(plan['chords'])}
    weights = [int(c*denominator)*signs.get(i, 1) for i, (_, _, _, c) in enumerate(plan['edges'])]
    if sum(abs(v) for v in weights) >= 2**40:
        raise ReferenceUnavailable("The rational single-particle matrix exceeds its exact arithmetic allocation.")
    for (u, v, _, _), weight in zip(plan['edges'], weights):
        a[u, v], a[v, u] = weight, -weight
    parity = plan['parity_sign'] * (-1 if sector.bit_count() % 2 else 1)
    return a, denominator, parity


def pfaffian_rank(matrix):
    """Exact integer Pfaffian and rank by fraction-free skew elimination."""
    a = [[int(v) for v in row] for row in matrix]
    n = len(a)
    if n % 2 or any(len(row) != n for row in a) or any(a[i][j] != -a[j][i] for i in range(n) for j in range(n)):
        raise ValueError("Pfaffian input must be an even square skew matrix.")
    previous, sign = 1, 1
    for k in range(0, n, 2):
        pair = next(((i, j) for i in range(k, n) for j in range(i+1, n) if a[i][j]), None)
        if pair is None:
            return 0, k
        for target, origin in zip((k, k+1), pair):
            if target != origin:
                a[target], a[origin] = a[origin], a[target]
                for row in a:
                    row[target], row[origin] = row[origin], row[target]
                sign = -sign
        pivot = a[k][k+1]
        for i in range(k+2, n):
            for j in range(i+1, n):
                numerator = pivot*a[i][j] - a[k][i]*a[k+1][j] + a[k][j]*a[k+1][i]
                value, remainder = divmod(numerator, previous)
                if remainder:
                    raise ValueError("Fraction-free Pfaffian elimination lost exact divisibility.")
                a[i][j], a[j][i] = value, -value
        previous = pivot
    return sign*previous, n


def eigenvalue_intervals(matrix, coordinates):
    """Ordered exact intervals for every eigenvalue of i times integer A.

Generalized Gershgorin discs retain cluster multiplicities along the positive
Gram-matrix homotopy. Coordinates may be inaccurate or nonunitary: the exact
Gram and congruence checks, not the floating eigensolver, establish the bounds.
    """
    # scientific-ref:Higham_Gershgorin_inertia@2022_11_22
    # The design supplies the local generalized-Gram homotopy proof.
    rows = congruence_rows(np.zeros_like(matrix), matrix, coordinates)
    norm = max(sum(abs(int(v)) for v in row) for row in matrix)
    discs = []
    for gd, go, cd, co in zip(*rows):
        radius = int(co) + norm*int(go)
        discs.append((Fraction(int(cd)-radius, int(gd)), Fraction(int(cd)+radius, int(gd))))
    clusters = []
    for lower, upper in sorted(discs):
        if clusters and lower <= clusters[-1][1]:
            lo, hi, count = clusters.pop()
            clusters.append((lo, max(hi, upper), count+1))
        else:
            clusters.append((lower, upper, 1))
    return [(lo, hi) for lo, hi, count in clusters for _ in range(count)]


def _half_sums(weights):
    even, odd = [0], []
    for weight in weights:
        even, odd = even + [v+weight for v in odd], odd + [v+weight for v in even]
    return sorted(even), sorted(odd)


def parity_prefix(weights, parity, count):
    """Exact first count subset sums in one parity, retaining multiplicity.

Every row of each sorted Cartesian sum is represented in the heap. Therefore
unvisited states cannot precede the returned order statistics. This is a
complete prefix calculation, not a sampled reference spectrum.
    """
    if (parity not in (0, 1) or type(count) is not int or count < 1 or
            not weights or any(type(w) is not int or w < 0 for w in weights)):
        raise ValueError("Invalid parity order-statistic request.")
    a, b = _half_sums(weights[:len(weights)//2]), _half_sums(weights[len(weights)//2:])
    pairs = [(a[p], b[p ^ parity]) for p in (0, 1)]
    heap = [(x+right[0], p, i, 0) for p, (left, right) in enumerate(pairs)
            if right for i, x in enumerate(left)]
    heapq.heapify(heap)
    out = []
    while heap and len(out) < count:
        value, p, i, j = heapq.heappop(heap)
        out.append(value)
        left, right = pairs[p]
        if j+1 < len(right):
            heapq.heappush(heap, (left[i]+right[j+1], p, i, j+1))
    return out


def _rational(value):
    return {'rational':[value.numerator, value.denominator]}


def count_plan(plan, *, requested_count, max_sectors, memory_bytes, observer=None):
    """Count q <= requested_count across every physical reference sector."""
    dimension, total, n, m = (plan[k] for k in ('dimension', 'total_sectors', 'n', 'modes'))
    if (type(requested_count) is not int or not 1 <= requested_count <= dimension or
            type(max_sectors) is not int or max_sectors < 1 or type(memory_bytes) is not int or memory_bytes < 1):
        raise ValueError("Invalid complete Majorana count allocation.")
    started = time.monotonic()
    result = {'method':METHOD, 'verification':VERIFICATION, 'status':'unavailable', 'intervals':[],
              'dimension':dimension, 'reference_rank':plan['reference_rank'], 'total_sectors':total,
              'sector_multiplicity':plan['sector_multiplicity'], 'counted_sectors':0,
              'max_sectors':max_sectors, 'requested_count':requested_count,
              'eigensolver_data_consumed':True, 'physical_eigensolver_data_consumed':False,
              'scope':'exact interval counts for q <= requested_count; no exact GSD, bulk gap or phase inference',
              'parity_projection':'global_bond_relation_and_exact_pfaffian',
              'single_particle_dimension':n, 'rounding_bits':40}
    def emit(phase, **values):
        if observer is not None:
            try:
                observer({'phase':phase, **values})
            except Exception:
                pass
    emit('majorana_count_start', total=total, single_particle_dimension=n)
    try:
        k = min(requested_count+1, dimension)
        estimate = RUNTIME_ALLOWANCE_BYTES + 2048*n*n + 1024*((1 << ((m+1)//2))+k)
        result['estimated_workspace_bytes'] = estimate
        if total > max_sectors or total*plan['sector_multiplicity'] != dimension or estimate > memory_bytes:
            raise ReferenceUnavailable("The complete gauge/parity denominator exceeds its declared allocation.")
        scale, lower_prefix, upper_prefix = 1 << 40, [], []
        zero_sectors = 0
        for sector in range(total):
            a, denominator, physical_parity = sector_matrix(plan, sector)
            pf, rank = pfaffian_rank(a)
            _, coordinates = linalg.eigh(1j*a, check_finite=True, driver='evd')
            intervals = eigenvalue_intervals(a, coordinates)[m:]
            zeros = m-rank//2
            zero_sectors += zeros > 0
            # Exact rank fixes the zero modes, including accidentally singular
            # gauges. Their occupation pairs make both parities isospectral.
            intervals[:zeros] = [(Fraction(), Fraction())]*zeros
            if any(hi < 0 for _, hi in intervals):
                raise ReferenceUnavailable("Single-particle intervals contradict spectral symmetry.")
            lo = [max(0, (left*scale/denominator).__floor__()) for left, _ in intervals]
            hi = [(right*scale/denominator).__ceil__() for _, right in intervals]
            excitation_parity = 0 if zeros else int(physical_parity*(1 if pf > 0 else -1) < 0)
            sums = parity_prefix([x+y for x, y in zip(lo, hi)], excitation_parity, k)
            if len(sums) != min(k, plan['sector_multiplicity']):
                raise ValueError("Parity order statistics lost physical states.")
            sector_lower, sector_upper = [v-sum(hi) for v in sums], [v-sum(lo) for v in sums]
            lower_prefix = list(heapq.merge(lower_prefix, sector_lower))[:k]
            upper_prefix = list(heapq.merge(upper_prefix, sector_upper))[:k]
            if (sector+1) % 16 == 0 or sector+1 == total:
                emit('majorana_count_sectors', completed=sector+1, total=total)
        if len(lower_prefix) != k or len(upper_prefix) != k:
            raise ValueError("Complete prefix calculation lost its exterior state.")
        shift, delta = plan['shift'], plan['perturbation_norm']
        for q in range(1, k):
            # scientific-ref:Li_Hermitian_perturbation@LAWN84_1996
            inside = Fraction(upper_prefix[q-1], scale)+shift+delta
            outside = Fraction(lower_prefix[q], scale)+shift-delta
            if inside < outside:
                result['intervals'].append({'count':q, 'status':'exact_interval_count',
                    'threshold':_rational((inside+outside)/2), 'inside_upper_bound':_rational(inside),
                    'outside_lower_bound':_rational(outside), 'gap_lower_bound':_rational(outside-inside)})
        result.update(status='counted_reference', counted_sectors=total, counted_physical_states=dimension,
                      zero_mode_sectors=zero_sectors, perturbation_norm_upper_bound=_rational(delta),
                      order_statistics=k, reason='isolated_intervals_found' if result['intervals'] else 'bounds_do_not_separate_a_requested_interval')
    except (ReferenceUnavailable, linalg.LinAlgError) as exc:
        result.update(reason=str(exc), intervals=[], counted_sectors=0)
    except Exception:
        emit('majorana_count_failure', elapsed_seconds=time.monotonic()-started)
        raise
    result['seconds'] = time.monotonic()-started
    emit('majorana_count_return', status=result['status'], counted_sectors=result['counted_sectors'], elapsed_seconds=result['seconds'])
    return result


def interval_counts(document, *, memory_bytes, max_sectors, requested_count, observer=None):
    """Compile the complete physical input, then try the qualified bond domain."""
    if (type(requested_count) is not int or requested_count < 1 or
            type(max_sectors) is not int or max_sectors < 1 or
            type(memory_bytes) is not int or memory_bytes <= RUNTIME_ALLOWANCE_BYTES):
        raise ValueError("Invalid complete Majorana count allocation.")
    try:
        model, products = exact_local_products(prepare_numerical_input(document), memory_bytes=memory_bytes,
                                               observer=observer)
        if any(model.spaces[s].dimension != 2 for s in model.assignment):
            raise ReferenceUnavailable("The cubic reference requires a complete qubit product space.")
        plan = reference_plan(rational_pauli_terms(products), len(model.assignment))
    except ReferenceUnavailable as exc:
        return {'method':METHOD, 'verification':VERIFICATION, 'status':'unavailable', 'reason':str(exc),
                'intervals':[], 'counted_sectors':0, 'max_sectors':max_sectors,
                'requested_count':requested_count, 'eigensolver_data_consumed':True,
                'physical_eigensolver_data_consumed':False}
    return count_plan(plan, requested_count=requested_count, max_sectors=max_sectors,
                      memory_bytes=memory_bytes, observer=observer)
