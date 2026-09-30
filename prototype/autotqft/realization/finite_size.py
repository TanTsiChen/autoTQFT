"""Geometry and conditional size analysis of retained numerical evidence.

The caller declares one comparable geometric family, its length coordinate,
inverse-power models and remainder bounds. No model is selected from a target,
and no finite data can establish those asymptotic assumptions. Exact rational
polytope bounds remove fitting-roundoff ambiguity, not uncertainty in the
input spectral estimates or in the physical scaling model.
Entropy area-law fits instead report empirical intercepts and range sensitivity;
they do not supply a remainder bound or identify an intercept with TEE.
"""

from copy import deepcopy
from fractions import Fraction
from itertools import combinations
import math

import sympy as sp
from autotqft.lattice.expressions import constant


AREA_LAW_SCHEMA = {'type': 'object', 'additionalProperties': False,
    'required': ['boundary_lengths', 'assumptions'], 'properties': {
        'boundary_lengths': {'type': 'array', 'minItems': 2, 'uniqueItems': True,
            'items': {'type': 'number', 'exclusiveMinimum': 0}},
        'assumptions': {'type': 'string', 'minLength': 1},
        'drop_smallest': {'type': 'array', 'minItems': 1, 'uniqueItems': True,
            'items': {'type': 'integer', 'minimum': 0}}}}


def entropy_area_law(points, *, boundary_lengths, assumptions, drop_smallest=(0, 1)):
    """Fit S(l)=alpha*l+c with standard double-precision least squares.

    Lengths follow the selected points; geometry/state correspondence belongs
    to the caller and the public comparison owner. All requested ranges remain,
    including missing points and underdetermined fits. Numerical state-error
    propagation is conditional on the supplied allowances, not a fit-model bound.
    """
    import numpy as np
    from scipy.linalg import pinv

    if (len(boundary_lengths) != len(points) or
            any(type(v) not in (int, float) for v in boundary_lengths)):
        raise ValueError('Declare one distinct finite positive boundary length per entropy sample.')
    try:
        lengths = np.asarray(boundary_lengths, dtype=np.float64)
    except (ValueError, OverflowError) as exc:
        raise ValueError('Boundary lengths must be representable finite doubles.') from exc
    if (not np.all(np.isfinite(lengths)) or np.any(lengths <= 0) or
            len(set(lengths)) != len(lengths)):
        raise ValueError('Declare one distinct finite positive boundary length per entropy sample.')
    if not isinstance(assumptions, str) or not assumptions.strip():
        raise ValueError('Declare the boundary length, cut/sector conventions and area-law regime.')
    if (not drop_smallest or any(type(v) is not int or v < 0 for v in drop_smallest) or
            len(set(drop_smallest)) != len(drop_smallest)):
        raise ValueError('Select distinct nonnegative exclusions of the smallest lengths.')
    order = np.argsort(lengths).tolist()
    fits = []
    for drop in drop_smallest:
        indices = order[drop:]
        row = {'drop_smallest': drop, 'point_indices': indices, 'status': 'insufficient_points'}
        fits.append(row)
        missing = [i for i in indices if points[i]['value_nats'] is None]
        if missing:
            row.update(status='missing_values', missing_point_indices=missing)
            continue
        # Two-point intercepts are useful finite diagnostics. Their exactly
        # determined line supplies no residual test of the area-law assumption.
        if len(indices) < 2:
            continue
        values = np.asarray([points[i]['value_nats'] for i in indices], dtype=np.float64)
        if not np.all(np.isfinite(values)):
            raise ValueError('Area-law fitting needs finite retained entropy values.')
        scale = float(max(lengths[indices]))
        design = np.column_stack((lengths[indices]/scale, np.ones(len(indices), dtype=np.float64)))
        inverse, rank = pinv(design, return_rank=True)
        if rank != 2:
            row.update(status='rank_deficient')
            continue
        coefficients = inverse @ values
        fitted = design @ coefficients
        residuals = values-fitted
        errors = [points[i].get('state_error_allowance_nats') for i in indices]
        known_errors = all(type(e) in (float, int) and math.isfinite(e) and e >= 0 for e in errors)
        allowance = float(np.abs(inverse[1]) @ np.asarray(errors, dtype=np.float64)) if known_errors else None
        row.update(status='fitted', boundary_lengths=lengths[indices].tolist(),
            residual_degrees_of_freedom=len(indices)-2,
            residual_tests_model=len(indices)>2,
            slope_nats_per_length=float(coefficients[0]/scale), constant_term_nats=float(coefficients[1]),
            fitted_entropy_nats=fitted.tolist(), residuals_nats=residuals.tolist(),
            maximum_absolute_residual_nats=float(np.max(np.abs(residuals))),
            constant_state_error_allowance_nats=allowance,
            constant_weights=inverse[1].tolist(),
            scaled_design_condition_number=float(np.linalg.norm(design, 2)*np.linalg.norm(inverse, 2)))
    constants = [row['constant_term_nats'] for row in fits if row['status'] == 'fitted']
    complete = all(row['status'] == 'fitted' for row in fits)
    return {'status': 'empirical_area_law_fit' if complete else 'incomplete_area_law_fit',
        'model': 'S(length) = alpha * length + constant', 'assumptions': assumptions,
        'boundary_lengths': boundary_lengths, 'fits': fits, 'complete_requested_ranges': complete,
        'constant_range_nats': [min(constants), max(constants)] if constants else None,
        'constant_range_spread_nats': max(constants)-min(constants) if len(constants) > 1 else None,
        'thermodynamic_gamma': None, 'floating_point_certified': False,
        'scope': 'Empirical entropy intercept and range sensitivity only. State-error allowances omit fitting roundoff, fit-model and finite-size bias; absent allowances remain unknown. A two-point line has no residual test of the model. A stable intercept does not establish TEE, a vacuum sector, ground selection or scale separation.'}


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
           max_vertices=100000, quantity="exterior_gap"):
    """Assess every retained q of one explicitly declared comparable family.

    ``comparison`` is the retained finite-size comparison, supplied after
    its ordinary source/archive checks. Coordinates are ``shape``/``length``
    records. This function verifies neither geometric compatibility nor the
    provenance of arbitrary dictionaries. Missing or unsupported observations,
    failed fits and every requested range remain visible. No physical GSD or
    unconditional thermodynamic gap is selected.
    """
    if quantity not in {"exterior_gap", "internal_splitting"}:
        raise ValueError("Fit the exterior gap or internal splitting explicitly.")
    interval_key = "gap_interval_estimate" if quantity == "exterior_gap" else "splitting_interval_estimate"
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
    output = {'method': 'conditional_inverse_power_interval_assessment', 'quantity': quantity,
        'coordinates': [{'shape': list(s), 'length': _encoded(l)} for l, s in declared],
        'models': [{**deepcopy(model), 'powers': list(model['powers']),
                    'remainder_amplitude': _encoded(_rational(model['remainder_amplitude']))} for model in models],
        'drop_smallest': list(drops), 'minimum_points': minimum_points,
        'max_vertices': max_vertices, 'checked_vertices': 0, 'series': [],
        'selected_q': None, 'bulk_gap': None, 'geometry_compatibility': 'caller_declared_not_verified',
        'scope': 'conditional model/range sensitivity of finite gap estimates; no physical GSD or universal asymptotic claim'}
    if any(point.get('sector') for series in comparison['series'] for point in series['points']):
        output['sector_scope'] = 'selected charge sectors or compared unions remain explicit at each size; common filling and full-space coverage are separate checks'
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
            interval = gap.get(interval_key) if gap else None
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


FINITE_SIZE_SCALAR = {"oneOf": [{"type": "number"}, {
    "type": "object", "additionalProperties": False, "required": ["rational"],
    "properties": {"rational": {"type": "array", "minItems": 2, "maxItems": 2,
        "prefixItems": [{"type": "integer"}, {"type": "integer", "minimum": 1}]}}}]}


FINITE_SIZE_SCHEMA = {"type": "object", "additionalProperties": False,
    "required": ["coordinates", "models"], "properties": {
        "quantity": {"type": "string", "enum": ["exterior_gap", "internal_splitting"]},
        "coordinates": {"type": "array", "minItems": 1, "items": {
            "type": "object", "additionalProperties": False, "required": ["shape", "length"],
            "properties": {"shape": {"type": "array", "minItems": 1,
                "items": {"type": "integer", "minimum": 1}}, "length": FINITE_SIZE_SCALAR}}},
        "models": {"type": "array", "minItems": 1, "items": {
            "type": "object", "additionalProperties": False,
            "required": ["id", "powers", "remainder_amplitude", "remainder_power"],
            "properties": {"id": {"type": "string", "minLength": 1},
                "powers": {"type": "array", "maxItems": 2, "uniqueItems": True,
                    "items": {"type": "integer", "minimum": 1}},
                "remainder_amplitude": FINITE_SIZE_SCALAR,
                "remainder_power": {"type": "integer", "minimum": 1}}}},
        "drop_smallest": {"type": "array", "minItems": 1,
            "items": {"type": "integer", "minimum": 0}},
        "minimum_points": {"type": "integer", "minimum": 2},
        "max_vertices": {"type": "integer", "minimum": 0}}}


def physical_cycles(vectors, shape, periodic):
    """Physical metric and shortest periodic cycle in rank one or two.

    Gauss reduction uses exact scalar expressions and integer windings. Only
    reported lengths/Gram entries are converted to binary64. In higher rank
    no shortest-vector search is claimed. Open axes are not winding cycles.
    """
    cycles = [sp.Matrix(v)*n for v, n in zip(vectors, shape)]
    gram = [[float(a.dot(b)) for b in cycles] for a in cycles]
    axes = [i for i, enabled in enumerate(periodic) if enabled]
    result = {"cell_domain_gram": gram, "shortest_periodic_cycle": None}
    if not 1 <= len(axes) <= 2:
        result["periodic_cycle_assessment"] = "no_periodic_axis" if not axes else "rank_above_two_not_assessed"
        return result
    a = cycles[axes[0]]
    winding = [int(i == axes[0]) for i in range(len(shape))]
    if len(axes) == 2:
        b = cycles[axes[1]]
        other = [int(i == axes[1]) for i in range(len(shape))]
        while True:
            if a.dot(a) > b.dot(b):
                a, b, winding, other = b, a, other, winding
            multiple = int(sp.floor(a.dot(b)/a.dot(a) + sp.Rational(1, 2)))
            if multiple == 0:
                break
            b = b-multiple*a
            other = [y-multiple*x for x, y in zip(winding, other)]
    result.update(periodic_cycle_assessment="exact_integer_winding_reduction",
                  shortest_periodic_cycle={"length": float(sp.sqrt(a.dot(a))), "winding": winding})
    return result


def geometry_comparison(document, schedule, computed_shapes, *, observation="spectrum"):
    """Describe oriented shape families without assuming a Hamiltonian symmetry.

    Cell-domain spans use L_i a_i; on an open axis they are not the diameter
    of the finite site set. Periodic entries are lengths of the declared
    generating cycles, not a shortest winding cycle or correlation length.
    """
    if observation not in {"spectrum", "measurement"}:
        raise ValueError("Name the retained observation represented by the geometry points.")
    vectors = [[constant(x) for x in v] for v in document["lattice"]["vectors"]]
    lengths = [sp.sqrt(sum(x*x for x in v)) for v in vectors]
    points, families, strips, cell_counts = [], {}, {}, {}
    for row in schedule:
        if row["size_role"] != observation:
            continue
        shape = tuple(row["instance"]["shape"])
        scale = math.gcd(*shape)
        ratio = tuple(n // scale for n in shape)
        parity = tuple(n % 2 for n in shape)
        # A failed geometric conversion cannot invalidate an existing spectrum.
        try:
            spans = [float(n * length) for n, length in zip(shape, lengths)]
            spans = spans if all(math.isfinite(x) and x > 0 for x in spans) else None
            metric = physical_cycles(vectors, shape, document["instance"]["periodic"])
            if not all(math.isfinite(x) for row in metric["cell_domain_gram"] for x in row):
                raise ValueError("Physical metric exceeds floating reporting range.")
        except (OverflowError, TypeError, ValueError):
            spans = None
            metric = {"periodic_cycle_assessment": "unavailable", "shortest_periodic_cycle": None}
        points.append({"shape": list(shape), "cell_shape_ratio": list(ratio),
                       "uniform_cell_scale": scale, "parity": list(parity),
                       "cell_domain_axis_spans": spans,
                       **metric,
                       "computed_" + observation: shape in computed_shapes,
                       "preflight_availability": row["availability"]})
        family = families.setdefault(ratio, {"cell_shape_ratio": list(ratio),
            "requested_shapes": [], "computed_shapes": [], "computed_scales": [],
            "computed_parities": []})
        family["requested_shapes"].append(list(shape))
        if shape in computed_shapes:
            family["computed_shapes"].append(list(shape))
            family["computed_scales"].append(scale)
            if list(parity) not in family["computed_parities"]:
                family["computed_parities"].append(list(parity))
        if len(shape) > 1:
            contrast = cell_counts.setdefault(math.prod(shape), {
                "cell_count": math.prod(shape), "requested_shapes": [], "computed_shapes": []})
            contrast["requested_shapes"].append(list(shape))
            if shape in computed_shapes:
                contrast["computed_shapes"].append(list(shape))
            for axis in range(len(shape)):
                key = (axis, tuple(n for i, n in enumerate(shape) if i != axis))
                strip = strips.setdefault(key, {"varying_axis": axis,
                    "fixed_extents": [{"axis": i, "cells": n} for i, n in enumerate(shape) if i != axis],
                    "requested_shapes": [], "computed_shapes": []})
                strip["requested_shapes"].append(list(shape))
                if shape in computed_shapes:
                    strip["computed_shapes"].append(list(shape))
    return {"spatial_dimension": len(vectors), "periodic_axes": document["instance"]["periodic"],
            "length_unit": document["units"]["length"], "points": points,
            "uniform_growth_families": list(families.values()),
            "fixed_transverse_extent_families": [s for s in strips.values() if len(s["requested_shapes"]) > 1],
            "equal_cell_count_families": [s for s in cell_counts.values() if len(s["requested_shapes"]) > 1],
            "hamiltonian_symmetry_assessment": "not_performed",
            "commensurability_assessment": "not_performed",
            "correlation_length_separation": "not_assessed",
            "scope": "oriented geometric grouping only; equal cell count compares shape, not growth; fixed-width growth is not an all-direction bulk limit; parity is recorded, not a proof of compatibility"}


def manifold_changes(series, geometry):
    """Compare both finite scales within each oriented geometric sequence.

    No change label proves a plateau, gapless limit, correlation length or
    ground-state multiplicity. Missing or unsupported endpoints remain visible.
    Equal-cell-count families compare every distinct shape pair, not growth;
    their deterministic ordering only defines the sign of each difference.
    """
    from autotqft.realization.spectral_window import interval_change
    output = []
    for kind in ("uniform_growth_families", "fixed_transverse_extent_families", "equal_cell_count_families"):
        for family in geometry.get(kind, []):
            contrast = kind == "equal_cell_count_families"
            shapes = sorted(family["requested_shapes"], key=lambda s: (math.prod(s), tuple(s)))
            if len(shapes) < 2:
                continue
            # No growth direction exists at equal cell count. Retain every
            # distinct shape pair; lexical order only fixes the sign convention.
            pairs = list(combinations(shapes, 2)) if contrast else list(zip(shapes, shapes[1:]))
            changes = []
            for row in series:
                points = {tuple(p["shape"]): p for p in row["points"]}
                def interval(shape, name):
                    assessment = points.get(tuple(shape), {}).get("gap_assessment", {})
                    return assessment.get(name) if assessment.get("spectral_prefix_supported") else None
                changes.append({"q": row["q"], "steps": [
                    {"from_shape": before, "to_shape": after,
                     "internal_splitting": interval_change(interval(before, "splitting_interval_estimate"),
                                                          interval(after, "splitting_interval_estimate")),
                     "exterior_gap": interval_change(interval(before, "gap_interval_estimate"),
                                                     interval(after, "gap_interval_estimate"))}
                    for before, after in pairs]})
            output.append({"geometry_kind": kind, "requested_shapes": shapes, "series": changes,
                           **({"comparison_kind": "shape_contrast", "cell_count": family["cell_count"]} if contrast else {}),
                           "scope": ("fixed-cell-count shape contrasts, not size growth or a scaling fit; " if contrast else
                                     "sampled finite differences; ") +
                                    "geometric grouping does not verify physical comparability"})
    return output


def size_comparison(attempts, schedule, document=None, *, finite_size=None, candidates=None):
    """Keep smoke data out of scientific series; completing sizes is not scaling."""
    computed = [item for item in attempts if item.get("screen") is not None and
                item["status"] == "computed" and item["size_role"] == "spectrum"]
    requested = [row for row in schedule if row["size_role"] == "spectrum"]
    qs = sorted({q for item in computed for q in
                 [*(item["screen"].get("candidate_q") or []), *item["screen"].get("stable_subspace_q", []),
                  *[row["q"] for row in item["screen"]["prefixes"]
                    if row.get("gap_assessment", {}).get("spectral_prefix_supported", False)]]})
    if candidates is not None:
        qs = sorted(set(candidates))
    def missing_reason(shape, q):
        item = next((a for a in computed if a['shape'] == shape), None)
        if item is None:
            return 'spectrum_not_computed'
        return ('prefix_assessment_not_retained' if any(p['q'] >= q for p in item['screen']['prefixes']) else
                'returned_window_does_not_reach_prefix')
    result = {"status": "raw_series_available" if len(computed) > 1 else "insufficient_spectrum_sizes",
            "requested_spectrum_sizes": len(requested), "computed_spectrum_sizes": len(computed),
            "size_coverage": ("not_requested" if not requested else "declared_sizes_completed"
                              if len(computed) == len(requested) else "incomplete"),
            "excluded_smoke_plans": [item["plan"] for item in attempts if item["size_role"] == "smoke"],
            "scaling_assessment": "not_performed",
            **({"geometry": geometry_comparison(document, schedule,
                 {tuple(item["shape"]) for item in computed})} if document is not None else {}),
            "series": [{"q": q, "points": [
                {"plan": item["plan"], "shape": item["shape"],
                 "candidate_at_this_size": (q in item["screen"]["candidate_q"]
                                            if item["screen"].get("candidate_q") is not None else None),
                 "coverage": item["screen"].get("coverage"),
                 **({'sector': deepcopy(item['screen']['sector'])} if item['screen'].get('sector') else {}),
                 "prefix_basis": item["screen"].get("prefix_basis"),
                 **({"spectral_scope": item["screen"]["scope"]} if "scope" in item["screen"] else {}),
                 "window_status": item["screen"].get("window", {}).get("status"),
                 **{key: prefix[key]
                    for key in ("splitting", "exterior_gap", "splitting_gap_ratio_with_error",
                                "splitting_plus_error", "exterior_gap_minus_error", "exterior_covered",
                                "splitting_gap_ratio_with_margin", "residual_conversion_margin", "probe_allocation",
                                "evidence", "gap_assessment")
                    if key in prefix}}
                for item in computed for prefix in item["screen"]["prefixes"] if prefix['q'] == q],
                "missing_points": [{"shape": row["instance"]["shape"],
                    "reason": missing_reason(row['instance']['shape'], q), "preflight_availability": row["availability"]}
                    for row in requested if not any(item["shape"] == row["instance"]["shape"] and
                        any(p['q'] == q for p in item["screen"]["prefixes"]) for item in computed)]} for q in qs],
            "bulk_gap": None, "topological_GSD": None,
            "limitations": ["a spectrum role or completed size count does not establish scaling adequacy",
                            "physical cycle lengths, correlation-length separation and shape/commensurability families need assessment",
                            "parity and aspect ratio can change under cell growth",
                            "no controlled thermodynamic extrapolation or perturbation scan",
                            "failed and unaffordable sizes remain nonresults"]}
    if finite_size is not None:
        from autotqft.realization.finite_size import assess
        result["finite_size_assessment"] = assess(result, **finite_size)
        result["scaling_assessment"] = "conditional_on_declared_models_and_geometry"
    if "geometry" in result:
        result["manifold_changes"] = manifold_changes(result["series"], result["geometry"])
    return result
