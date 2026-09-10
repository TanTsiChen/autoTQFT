"""Conditional finite-size extrapolation of reopened per-prefix gap evidence.

The caller declares one comparable geometric family, its length coordinate,
inverse-power models and remainder bounds. No model is selected from a target,
and no finite data can establish those asymptotic assumptions. Exact rational
polytope bounds remove fitting-roundoff ambiguity, not uncertainty in the
input spectral estimates or in the physical scaling model.
"""

from copy import deepcopy
from fractions import Fraction
from itertools import combinations
import math


def _rational(value):
    if isinstance(value, dict) and set(value) == {'rational'}:
        pair = value['rational']
        if (not isinstance(pair, list) or len(pair) != 2 or any(type(x) is not int for x in pair)
                or pair[1] <= 0):
            raise ValueError('A rational coordinate needs integers and a positive denominator.')
        return Fraction(*pair)
    if type(value) is int:
        return Fraction(value)
    if type(value) is float and math.isfinite(value):
        return Fraction.from_float(value)
    if isinstance(value, Fraction):
        return value
    raise ValueError('A finite real scalar or exact rational is required.')


def _encoded(value):
    return {'rational': [value.numerator, value.denominator]}


def _solve(rows, rhs):
    """Complete rational elimination of one square vertex proposal."""
    n = len(rows)
    matrix = [list(row)+[value] for row, value in zip(rows, rhs)]
    for column in range(n):
        pivot = next((i for i in range(column, n) if matrix[i][column]), None)
        if pivot is None:
            return None
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        factor = matrix[column][column]
        matrix[column] = [x/factor for x in matrix[column]]
        for i in range(n):
            if i != column:
                factor = matrix[i][column]
                matrix[i] = [x-factor*y for x, y in zip(matrix[i], matrix[column])]
    return tuple(row[-1] for row in matrix)


def fit_intervals(points, *, powers, remainder_amplitude, remainder_power,
                  minimum_points=4, max_vertices=100000):
    """Bound a0 in gap(L)=a0+sum a_p/L**p+r(L), |r|<=B/L**rpower.

    All inequalities and every potential vertex are checked. Distinct positive
    lengths make the generalized Vandermonde full rank; finite observation
    intervals therefore bound the coefficient polytope. A nonempty bounded
    polytope has a vertex even if its affine dimension is smaller. No relaxed
    feasibility tolerance, least-squares error estimate or selected sample is
    used. The explicit allocation can refuse the complete enumeration.
    """
    powers = tuple(powers)
    if (len(powers) > 2 or any(type(p) is not int or p < 1 for p in powers) or
            list(powers) != sorted(set(powers))):
        raise ValueError('Declare at most two distinct increasing positive powers.')
    if type(remainder_power) is not int or remainder_power < 1:
        raise ValueError('Declare a positive integer remainder power.')
    amplitude = _rational(remainder_amplitude)
    if amplitude < 0 or (amplitude and remainder_power <= max(powers, default=0)):
        raise ValueError('The nonnegative remainder must decay beyond the fitted powers.')
    dimension = len(powers)+1
    if type(minimum_points) is not int or minimum_points < dimension+1:
        raise ValueError('Require more observations than fitted coefficients.')
    if type(max_vertices) is not int or max_vertices < 0:
        raise ValueError('Declare a nonnegative complete-vertex allocation.')
    parsed = []
    for point in points:
        length = _rational(point['length'])
        interval = point['interval']
        if not isinstance(interval, (tuple, list)) or len(interval) != 2:
            raise ValueError('A finite two-sided interval is required.')
        lower, upper = map(_rational, interval)
        if length <= 0 or upper < max(lower, 0):
            raise ValueError('Lengths must be positive and gap intervals nonempty.')
        parsed.append((length, max(lower, Fraction()), upper))
    if len({p[0] for p in parsed}) != len(parsed):
        raise ValueError('Repeated lengths need a separately justified combination.')
    parsed.sort()
    result = {'status': 'insufficient_points', 'point_count': len(parsed),
        'minimum_points': minimum_points, 'powers': list(powers),
        'remainder_amplitude': _encoded(amplitude), 'remainder_power': remainder_power,
        'max_vertices': max_vertices, 'planned_vertices': 0, 'checked_vertices': 0,
        'limit_interval': None, 'zero_limit_compatible': None,
        'arithmetic': 'exact rational constraints; input floating estimates retain their original assurance',
        'scope': 'conditional on the declared asymptotic model and remainder bound'}
    if len(parsed) < minimum_points:
        return result
    rows, bounds = [], []
    for length, lower, upper in parsed:
        row = (Fraction(1), *(1/length**p for p in powers))
        remainder = amplitude/length**remainder_power
        rows += [row, tuple(-x for x in row)]
        bounds += [upper+remainder, remainder-lower]
    # Ordered finite gaps have a nonnegative limit when this model holds.
    rows.append((Fraction(-1), *(Fraction() for _ in powers)))
    bounds.append(Fraction())
    planned = math.comb(len(rows), dimension)
    result['planned_vertices'] = planned
    if planned > max_vertices:
        result['status'] = 'resource_limit'
        return result
    lower = upper = None
    feasible = 0
    for indices in combinations(range(len(rows)), dimension):
        candidate = _solve([rows[i] for i in indices], [bounds[i] for i in indices])
        result['checked_vertices'] += 1
        if candidate is None or any(sum(a*b for a, b in zip(row, candidate)) > bound
                                    for row, bound in zip(rows, bounds)):
            continue
        feasible += 1
        value = candidate[0]
        lower = value if lower is None else min(lower, value)
        upper = value if upper is None else max(upper, value)
    result['feasible_vertex_proposals'] = feasible
    result['status'] = 'compatible' if feasible else 'incompatible_with_intervals'
    if feasible:
        result.update(limit_interval=[_encoded(lower), _encoded(upper)],
                      zero_limit_compatible=lower == 0)
    return result


def assess(comparison, *, coordinates, models, drop_smallest=(0, 1), minimum_points=4,
           max_vertices=100000):
    """Assess every retained q of one explicitly declared comparable family.

    ``comparison`` is the existing first-round size comparison, supplied after
    its ordinary source/archive checks. Coordinates are ``shape``/``length``
    records. This function verifies neither geometric compatibility nor the
    provenance of arbitrary dictionaries. Missing or unsupported observations,
    failed fits and every requested range remain visible. No physical GSD or
    unconditional thermodynamic gap is selected.
    """
    coordinates, models, drops = list(coordinates), list(models), tuple(drop_smallest)
    if (not coordinates or not models or not drops or
            any(type(d) is not int or d < 0 for d in drops) or
            list(drops) != sorted(set(drops)) or drops[0] != 0):
        raise ValueError('Declare a family, models and unique range checks including the full range.')
    if type(max_vertices) is not int or max_vertices < 0:
        raise ValueError('Declare a nonnegative total vertex allocation.')
    declared = []
    for row in coordinates:
        shape, length = tuple(row['shape']), _rational(row['length'])
        if not shape or any(type(x) is not int or x < 1 for x in shape) or length <= 0:
            raise ValueError('A coordinate needs a positive shape and length.')
        declared.append((length, shape))
    if (len({s for _, s in declared}) != len(declared) or
            len({l for l, _ in declared}) != len(declared)):
        raise ValueError('Shapes and lengths must be unique within a declared family.')
    if len({len(s) for _, s in declared}) != 1:
        raise ValueError('A declared geometric family must have a fixed spatial dimension.')
    declared.sort()
    names = [model['id'] for model in models]
    if any(not isinstance(name, str) or not name for name in names) or len(set(names)) != len(names):
        raise ValueError('Every declared model needs a distinct name.')
    # Validate assumptions even when every physical observation is missing.
    for model in models:
        fit_intervals([], powers=model['powers'], remainder_amplitude=model['remainder_amplitude'],
                      remainder_power=model['remainder_power'], minimum_points=minimum_points,
                      max_vertices=max_vertices)
    output = {'method': 'conditional_inverse_power_interval_assessment',
        'coordinates': [{'shape': list(s), 'length': _encoded(l)} for l, s in declared],
        'models': [{**deepcopy(model), 'powers': list(model['powers']),
                    'remainder_amplitude': _encoded(_rational(model['remainder_amplitude']))} for model in models],
        'drop_smallest': list(drops), 'minimum_points': minimum_points,
        'max_vertices': max_vertices, 'checked_vertices': 0, 'series': [],
        'selected_q': None, 'bulk_gap': None, 'geometry_compatibility': 'caller_declared_not_verified',
        'scope': 'conditional model/range sensitivity of finite gap estimates; no physical GSD or universal asymptotic claim'}
    seen_q = set()
    for series in comparison['series']:
        q = series['q']
        if type(q) is not int or q < 1 or q in seen_q:
            raise ValueError('Candidate dimensions must be positive and unique.')
        seen_q.add(q)
        by_shape = {}
        for point in series['points']:
            shape = tuple(point['shape'])
            if shape in by_shape:
                raise ValueError('Repeated physical observations need explicit reconciliation.')
            by_shape[shape] = point
        evidence, fits = [], []
        for length, shape in declared:
            point = by_shape.get(shape)
            gap = point.get('gap_assessment') if point else None
            if gap is not None and gap.get('q') != q:
                raise ValueError('The retained gap belongs to a different prefix.')
            interval = gap.get('gap_interval_estimate') if gap else None
            supported = bool(gap and gap.get('spectral_prefix_supported') is True and interval is not None)
            evidence.append({'shape': list(shape), 'length': _encoded(length),
                'interval': deepcopy(interval) if supported else None,
                'status': 'usable_finite_estimate' if supported else 'missing_spectrum' if point is None else
                          'unsupported_or_one_sided_gap',
                'subspace_supported': gap.get('subspace_supported', False) if gap else False})
        for drop in drops:
            selected = evidence[drop:]
            usable = [point for point in selected if point['interval'] is not None]
            complete = bool(selected) and len(usable) == len(selected)
            for model in models:
                fit = fit_intervals(usable, powers=model['powers'],
                    remainder_amplitude=model['remainder_amplitude'], remainder_power=model['remainder_power'],
                    minimum_points=minimum_points, max_vertices=max_vertices-output['checked_vertices'])
                output['checked_vertices'] += fit['checked_vertices']
                fit.update(model=model['id'], drop_smallest=drop, complete_declared_range=complete,
                           excluded_shapes=[point['shape'] for point in evidence[:drop]],
                           missing_shapes=[point['shape'] for point in selected if point['interval'] is None])
                fits.append(fit)
        intervals = [tuple(_rational(x) for x in fit['limit_interval']) for fit in fits if fit['limit_interval'] is not None]
        complete = all(fit['status'] == 'compatible' and fit['complete_declared_range'] for fit in fits)
        envelope = [min(x[0] for x in intervals), max(x[1] for x in intervals)] if intervals else None
        status = ('positive_within_declared_checks' if envelope[0] > 0 else 'zero_limit_compatible') if complete else 'unresolved_model_range_or_coverage'
        output['series'].append({'q': q, 'points': evidence, 'fits': fits, 'status': status,
            'compatible_limit_envelope': [_encoded(x) for x in envelope] if envelope else None,
            'all_requested_checks_compatible_and_complete': complete})
    return output
