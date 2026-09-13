"""Exact threshold counts from complete Clifford blocks and rational congruence.

Floating eigenvectors only propose integer coordinates. Strict integer
diagonal-dominance checks prove the inertia; proposed eigenvalues only choose
thresholds. Neither the physical Ritz vectors nor their convergence is used.
"""

from fractions import Fraction
import time

import numpy as np

from autotqft.realization.dense_reference import ReferenceUnavailable
from autotqft.realization.pauli_reference import integer_block
from autotqft.realization.numerical_precision import require_double_dtype


METHOD = "clifford_blocks_exact_integer_congruence_and_norm_bound"
INTEGER_LIMIT = 2**62


def _maximum(a):
    return max(abs(int(np.min(a))), abs(int(np.max(a)))) if a.size else 0


def _sum(a, b, sign=1):
    if _maximum(a)+_maximum(b) >= INTEGER_LIMIT:
        raise ReferenceUnavailable("Integer sum exceeds its verified range.")
    return a+sign*b


def integer_product(a, b):
    """Exact signed integer dot products via range-checked binary64 limbs.

    Every limb product and every possible partial sum is an exactly
    representable integer below 2**52. Ordinary IEEE binary64 multiply/add or
    FMA therefore has no rounding error here. Reconstruction uses checked
    int64 arithmetic; no rounded large dot product is treated as exact.
    """
    if (a.dtype != np.int64 or b.dtype != np.int64 or a.ndim != 2 or b.ndim != 2 or
            a.shape[1] != b.shape[0] or _maximum(a) >= INTEGER_LIMIT or _maximum(b) >= INTEGER_LIMIT):
        raise ReferenceUnavailable("Unsupported exact integer product.")
    n = a.shape[1]
    def dot(x, y):
        if n*_maximum(x)*_maximum(y) >= 2**52:
            raise ReferenceUnavailable("Integer limb dot product exceeds exact binary64 range.")
        return (x.astype(np.float64) @ y.astype(np.float64)).astype(np.int64)
    if n*_maximum(a)*_maximum(b) < 2**52:
        return dot(a, b)
    bits = 13
    ah, al = a >> bits, a & ((1 << bits)-1)
    bh, bl = b >> bits, b & ((1 << bits)-1)
    hh, ll = dot(ah, bh), dot(al, bl)
    cross = _sum(dot(ah, bl), dot(al, bh))
    if (_maximum(hh) << (2*bits))+(_maximum(cross) << bits)+_maximum(ll) >= INTEGER_LIMIT:
        raise ReferenceUnavailable("Integer dot reconstruction exceeds its verified range.")
    return (hh << (2*bits))+(cross << bits)+ll


def congruence_rows(real, imag, coordinates):
    """Exact sufficient inertia data for one complete rational block."""
    require_double_dtype(coordinates.dtype, "Congruence coordinate proposal")
    n = real.shape[0]
    if (real.shape != (n, n) or imag.shape != real.shape or coordinates.shape != real.shape or
            real.dtype != np.int64 or imag.dtype != np.int64 or
            not np.array_equal(real, real.T) or not np.array_equal(imag, -imag.T) or
            not np.all(np.isfinite(coordinates)) or np.max(np.abs(coordinates)) > 2):
        raise ReferenceUnavailable("Invalid complete block coordinates.")
    # Quantization chooses rational coordinates. Its error need not be bounded:
    # all subsequent claims verify the chosen integers themselves.
    if n*(_maximum(real)+_maximum(imag)) >= INTEGER_LIMIT:
        raise ReferenceUnavailable("Exact block row bound exceeds its verified range.")
    norm = int(np.max(np.sum(np.abs(real)+np.abs(imag), axis=1)))
    bits = min(28, (62-norm.bit_length())//2)
    if bits < 8:
        raise ReferenceUnavailable("Integer coordinates exceed their arithmetic allocation.")
    qr = np.rint(coordinates.real*2**bits).astype(np.int64)
    qi = np.rint(coordinates.imag*2**bits).astype(np.int64)
    gr = _sum(integer_product(qr.T, qr), integer_product(qi.T, qi))
    gi = _sum(integer_product(qr.T, qi), integer_product(qi.T, qr), -1)
    ar = _sum(integer_product(real, qr), integer_product(imag, qi), -1)
    ai = _sum(integer_product(imag, qr), integer_product(real, qi))
    cr = _sum(integer_product(qr.T, ar), integer_product(qi.T, ai))
    ci = _sum(integer_product(qr.T, ai), integer_product(qi.T, ar), -1)
    def rows(r, i):
        if not np.array_equal(r, r.T) or not np.array_equal(i, -i.T):
            raise ValueError("Exact congruence lost Hermiticity.")
        diagonal = np.diag(r).copy()
        r = r.copy()
        np.fill_diagonal(r, 0)
        if n*(_maximum(r)+_maximum(i)) >= INTEGER_LIMIT:
            raise ReferenceUnavailable("Exact row radius exceeds its verified range.")
        return diagonal, np.sum(np.abs(r)+np.abs(i), axis=1)
    gd, go = rows(gr, gi)
    cd, co = rows(cr, ci)
    if not np.all(gd > go):
        raise ReferenceUnavailable("Integer coordinates do not prove an invertible change of basis.")
    return gd, go, cd, co


def inertia(rows, threshold):
    """Count negatives, or decline if any exact dominance inequality fails."""
    # scientific-ref:Higham_Gershgorin_inertia@2022_11_22
    # Q*Q > 0 proves Q invertible. For C=Q*(A-theta I)Q, strict
    # diagonal dominance holds throughout diag(C)+t offdiag(C), 0<=t<=1.
    # No eigenvalue crosses zero, so congruence preserves the diagonal inertia.
    p, q = threshold.numerator, threshold.denominator
    count, minimum = 0, None
    for gd, go, cd, co in zip(*rows):
        diagonal = q*int(cd)-p*int(gd)
        radius = q*int(co)+abs(p)*int(go)
        margin = abs(diagonal)-radius
        if margin <= 0:
            return None
        minimum = margin if minimum is None else min(minimum, margin)
        count += diagonal < 0
    return {'negative':count, 'minimum_dominance_numerator':minimum}


def _rational(value):
    return {'rational':[value.numerator, value.denominator]}


def interval_counts(reference, *, requested_count, max_sectors, observer=None):
    """All blocks or no positive interval; reference coordinates are untrusted."""
    started = time.monotonic()
    plan = reference.plan
    total, size, dimension = plan['sectors'], plan['block_dimension'], plan['physical_dimension']
    if (type(requested_count) is not int or not 1 <= requested_count <= dimension or
            type(max_sectors) is not int or max_sectors < 1):
        raise ValueError("Invalid complete-block count allocation.")
    result = {'method':METHOD, 'status':'unavailable', 'intervals':[], 'counted_sectors':0,
        'max_sectors':max_sectors, 'requested_count':requested_count,
        'eigensolver_data_consumed':True, 'physical_eigensolver_data_consumed':False,
        'verification':'exact_integer_congruence_diagonal_dominance',
        'dimension':dimension, 'reference_rank':plan['rank'], 'total_sectors':total,
        'sector_multiplicity':size, 'scope':'exact named interval counts; no exact GSD, bulk gap or phase inference'}
    def emit(phase, **values):
        if observer is not None:
            try:
                observer({'phase':phase, **values})
            except Exception:
                pass
    emit('block_count_start', total=total, block_dimension=size)
    try:
        if total > max_sectors or reference.vectors.shape != (total, size, size) or total*size != dimension:
            raise ReferenceUnavailable("The complete reference block denominator is unavailable.")
        delta = plan['perturbation_norm']
        e = np.sort((reference.shift+reference.offset/reference.weights).reshape(-1))
        if e.shape != (dimension,) or not np.all(np.isfinite(e)):
            raise ReferenceUnavailable("No finite threshold proposal is available.")
        proposals = []
        for q in range(1, dimension):
            left, right = Fraction(float(e[q-1]))+delta, Fraction(float(e[q]))-delta
            if left < right:
                # Midpoints inside a proposed separating interval. Only exact
                # inertia checks below may turn these into physical bounds.
                inside, outside = (3*left+right)/4, (left+3*right)/4
                proposals.append({'count':q, 'inside':inside, 'outside':outside,
                    'totals':[0, 0], 'valid':True, 'minimum_dominance_numerator':None})
            if q >= requested_count and proposals:
                break
        for sector in range(total):
            real, imag, denominator = integer_block(plan, sector)
            rows = congruence_rows(real, imag, reference.vectors[sector])
            for proposal in proposals:
                if not proposal['valid']:
                    continue
                for j, threshold in enumerate((proposal['inside']-delta, proposal['outside']+delta)):
                    check = inertia(rows, threshold*denominator)
                    if check is None:
                        proposal['valid'] = False
                        break
                    proposal['totals'][j] += check['negative']
                    old = proposal['minimum_dominance_numerator']
                    proposal['minimum_dominance_numerator'] = check['minimum_dominance_numerator'] if old is None else min(old, check['minimum_dominance_numerator'])
            if (sector+1) % 16 == 0 or sector+1 == total:
                emit('block_count_blocks', completed=sector+1, total=total)
        for proposal in proposals:
            q = proposal['count']
            if proposal['valid'] and proposal['totals'] == [q, q]:
                inside, outside = proposal['inside'], proposal['outside']
                result['intervals'].append({'count':q, 'threshold':_rational((inside+outside)/2),
                    'inside_upper_bound':_rational(inside), 'outside_lower_bound':_rational(outside),
                    'gap_lower_bound':_rational(outside-inside), 'status':'exact_interval_count',
                    'reference_threshold_counts':proposal['totals'],
                    'minimum_dominance_numerator':proposal['minimum_dominance_numerator']})
        result.update(status='counted_reference', counted_sectors=total,
            perturbation_norm_upper_bound=_rational(delta), proposed_intervals=len(proposals),
            reason='isolated_intervals_found' if result['intervals'] else 'exact_dominance_does_not_separate_an_interval')
    except ReferenceUnavailable as exc:
        result.update(reason=str(exc), intervals=[], counted_sectors=0)
    result['seconds'] = time.monotonic()-started
    emit('block_count_return', counted_sectors=result['counted_sectors'], elapsed_seconds=result['seconds'])
    return result
